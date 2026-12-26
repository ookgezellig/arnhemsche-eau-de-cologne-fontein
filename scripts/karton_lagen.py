"""Maakt het lagenmodel: de fontein in horizontale plakken van karton, die je uitsnijdt en op elkaar plakt.

Gebruik (vanuit de hoofdmap):
  python scripts/karton_lagen.py

Nodig: node, en de Python-pakketten numpy, scipy, scikit-image, Pillow, PyMuPDF, fonttools en brotli.

Hoe het werkt
  1. Het 3D-model wordt in plakken van DIKTE mm gesneden. Per plak wordt op drie hoogtes gekeken waar iets zit.
  2. Wat te dun is om uit te snijden, verdwijnt of groeit vast aan zijn buurman. Zo worden de rode zuiltjes
     rechte strookjes, en de rijen flessen een golvende rand.
  3. Een stukje dat nergens op rust, valt af.
  4. Op elke plak staat de omtrek van de volgende, zodat je weet waar die komt.
  5. De stukken komen op vellen A4 (pdf) en op platen van 600 bij 300 mm voor de lasersnijder (SVG en DXF).
Heeft jouw karton een andere dikte? Pas DIKTE aan en draai het script opnieuw.
"""
import io,json,math,os,sys
import numpy as np
from PIL import Image,ImageChops,ImageDraw
from scipy import ndimage as nd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bouwplaat as bp
from bouwplaat import HOOFD

DIKTE=3.0            # dikte van het karton in mm
BREED=198.           # breedte van de onderste laag: past op A4
s=BREED/270.         # van mm in het 3D-model naar mm karton
Q=4                  # beeldpunten per mm
HOOG=444.1*s;N=math.ceil(HOOG/DIKTE-.35)
MARGE=1.5;X0,Y0=-140*s-MARGE,-147*s-MARGE;MAAT=int((281.5*s+2*MARGE)*Q)
PRIK=1.5             # straal van de satéprikker
ASSEN=[(66*s,75*s)]+[(x*s,y*s) for x,y in((-75,-75),(75,-75),(-75,75))]
MIN=2.6              # smaller dan dit kun je niet netjes snijden, in mm
WEG=('dame','kastfles','kastje','deur','stang','vuldop')

def schijfje(r):q=int(math.ceil(r*Q));y,x=np.mgrid[-q:q+1,-q:q+1];return x*x+y*y<=(r*Q)**2+.5
dik=lambda m,r:nd.distance_transform_edt(~m)<=r*Q if m.any() else m
dun=lambda m,r:nd.distance_transform_edt(np.pad(m,1))[1:-1,1:-1]>r*Q
sluit=lambda m,r:dun(np.pad(dik(np.pad(m,40),r),0),r)[40:-40,40:-40]
open_=lambda m,r:dik(dun(m,r),r)

def plakken():
    """geeft per plak de doorsnede en per punt de kleur die je er van boven ziet"""
    per=3;Z=(np.arange(N*per)+.5)*DIKTE/per;W=np.zeros((N*per+1,MAAT*MAAT),'int8');kl=np.zeros((N,MAAT*MAAT),'uint8');zt=np.full((N,MAAT*MAAT),-1e9,'float32');kleuren=[]
    for m in bp.model():
        V=m['V']
        if not len(V) or m['n'].startswith(WEG):continue
        if m['kleur'] not in kleuren:kleuren.append(m['kleur'])
        ki=kleuren.index(m['kleur']);V=V*s;P=V.copy();P[...,0]=(P[...,0]-X0)*Q+.00713;P[...,1]=(P[...,1]-Y0)*Q+.00377
        vol=np.einsum('ij,ij->i',V[:,0],np.cross(V[:,1],V[:,2])).sum();a,b,c=P[:,0],P[:,1],P[:,2];D=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]);ok=np.abs(D)>1e-9;P=P[ok];D=D[ok];teken=np.sign(D)*(1 if vol>0 else -1)
        lo=np.floor(P[...,:2].min(1)).astype(int);hi=np.floor(P[...,:2].max(1)).astype(int)
        def vul(i,x,y):
            a,b,c=P[i,0],P[i,1],P[i,2];px,py=x+.5,y+.5;u=((b[:,0]-px)*(c[:,1]-py)-(b[:,1]-py)*(c[:,0]-px))/D[i];v=((c[:,0]-px)*(a[:,1]-py)-(c[:,1]-py)*(a[:,0]-px))/D[i];w=1-u-v;g=(u>=0)&(v>=0)&(w>=0)
            if not g.any():return
            z=(u*a[:,2]+v*b[:,2]+w*c[:,2])[g];p=(y*MAAT+x)[g];k=np.searchsorted(Z,z);np.add.at(W,(k,p),teken[i][g].astype('int8'))
            q=np.clip((z/DIKTE).astype(int),0,N-1);boven=teken[i][g]>0;q,p,z=q[boven],p[boven],z[boven];o=np.argsort(z,kind='stable');q,p,z=q[o],p[o],z[o];h=z>zt[q,p];zt[q[h],p[h]]=z[h];kl[q[h],p[h]]=ki+1
        maat=(hi-lo).max(1);klein=np.nonzero(maat<=6)[0]
        for g in range(7):
            i=klein[maat[klein]==g]
            for dx in range(g+1):
                for dy in range(g+1):
                    if len(i):vul(i,lo[i,0]+dx,lo[i,1]+dy)
        for i in np.nonzero(maat>6)[0]:
            y,x=np.mgrid[lo[i,1]:hi[i,1]+1,lo[i,0]:hi[i,0]+1];n=x.size;vul(np.full(n,i),x.ravel(),y.ravel())
    vol_=np.cumsum(W[::-1],0,dtype='int16')[::-1][1:]>0  # W[k]: kruisingen boven hoogte k-1
    vol_=vol_.reshape(N,per,MAAT,MAAT).sum(1)>=1
    return vol_,kl.reshape(N,MAAT,MAAT),kleuren


HOL=(2,19)           # deze lagen van de kast zijn een ring, dat scheelt karton: het midden is plek voor kleine delen
RAND=16.             # breedte van die ring in mm
VOETJES,KAPJES=(2,3),(20,21) # hier zit elk zuiltje aan de kast vast; ertussen staat een rechtop strookje
kast=122*s
px=lambda x,o:int(round((x-o)*Q))
def vlak(x0,y0,x1,y1):m=np.zeros((MAAT,MAAT),bool);m[px(y0,Y0):px(y1,Y0),px(x0,X0):px(x1,X0)]=True;return m
def rond(x,y,r):q=(np.arange(MAAT)+.5)/Q;return (q[None]+X0-x)**2+(q[:,None]+Y0-y)**2<=r*r

def bewerk(V):
    vast=vlak(-kast,-kast,kast,kast);lab,k=nd.label(V[10]&~dik(vast,2));zuil=[(c[1]/Q+X0,c[0]/Q+Y0) for c,g in((nd.center_of_mass(lab==i),(lab==i).sum()/Q/Q) for i in range(1,k+1)) if g>4]
    L=[]
    for n in range(N):
        m=V[n];z=(n+.5)*DIKTE/s
        m=sluit(m,4 if z<94 else 3 if z<158 else 1.7);m=open_(m,MIN/2);m=nd.gaussian_filter(m.astype(float),.45*Q)>.5
        if 2<=n<=21:
            m=vast.copy()
            if HOL[0]<=n<=HOL[1]:m&=~vlak(-kast+RAND,-kast+RAND,kast-RAND,kast-RAND)
            if n in VOETJES+KAPJES:
                for x,y in zuil:m|=vlak(x-4,y-4,max(x+4,-kast+2) if x<-kast else x+4,max(y+4,-kast+2) if y<-kast else y+4)
        elif n>21 and L:
            lab,k=nd.label(m);onder=L[-1]
            if k:
                op=nd.sum(m,lab,range(1,k+1))/Q/Q;st=nd.sum(m&onder,lab,range(1,k+1))/Q/Q
                for i in range(k):
                    w=lab==i+1;as_=any((w&rond(x,y,1)).any() for x,y in ASSEN)
                    if op[i]<(9 if as_ else 22) or st[i]<max(5,.18*op[i]):m=m&~w
        lab,k=nd.label(~m) # gaten te klein om uit te snijden gaan dicht
        for i,o in enumerate(nd.sum(~m,lab,range(1,k+1))):
            if o/Q/Q<300:m=m|(lab==i+1)
        L.append(m)
    # gaatjes voor de satéprikkers: in de hoeken van de kast en in elke as
    gat=[[] for _ in L];h=kast-RAND/2
    for n in range(2,20):gat[n]=[(a*h,b*h) for a in(-1,1) for b in(-1,1)]
    for x,y in ASSEN:
        for n in range(20,N):
            if not (L[n]|~rond(x,y,4.2)).all():break
            gat[n].append((x,y))
    return L,gat,zuil

NAMEN=[((44,44,48),'zwart'),((163,58,48),'rood'),((185,146,63),'goud'),((47,93,76),'donkergroen'),((143,151,155),'grijs'),((239,230,207),'crème'),((75,92,87),'grijsgroen'),((157,191,182),'lichtgroen'),((29,77,102),'blauw')]
noem=lambda c:min(NAMEN,key=lambda q:sum((a-b)**2 for a,b in zip(q[0],c)))[1]
def kleuren_(L,K,kl):
    """per laag de kleur van bovenaf, en de kleur van de zijkant: de dichtstbijzijnde plek op het 3D-model"""
    r=np.random.default_rng(1);P,C=[],[];kl=[tuple(int(v) for v in c) for c in kl]
    for m in bp.model():
        V=m['V']
        if not len(V) or m['n'].startswith(WEG):continue
        V=V*s;n=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]);A=np.linalg.norm(n,axis=1)/2
        if A.sum()<.01:continue
        i=r.choice(len(V),int(A.sum()*6)+20,p=A/A.sum());u,v=r.random((2,len(i)));w=u+v>1;u[w],v[w]=1-u[w],1-v[w];P.append(V[i,0]+u[:,None]*(V[i,1]-V[i,0])+v[:,None]*(V[i,2]-V[i,0]));C.append(np.full(len(i),kl.index(tuple(int(q) for q in m['kleur']))+1))
    P,C=np.concatenate(P),np.concatenate(C);n=(P[:,2]/DIKTE).astype(int);x,y=((P[:,0]-X0)*Q).astype(int).clip(0,MAAT-1),((P[:,1]-Y0)*Q).astype(int).clip(0,MAAT-1);T=[]
    for i in range(N):
        w=n==i;g=np.zeros((MAAT,MAAT),'uint8');g[y[w],x[w]]=C[w]
        if not w.any():g=T[-1]
        j=nd.distance_transform_edt(g==0,return_distances=False,return_indices=True);zij=g[tuple(j)];T.append(zij)
    B=[np.where(K[i]>0,K[i],T[i]) for i in range(N)];B[1][:]=B[1];return B,T

class Stuk:
    def __init__(d,n,m,top=None,wit=None,gat=(),tk=None,rand=''):
        ys,xs=np.nonzero(m);d.y0,d.x0=ys.min()-6,xs.min()-6;sl=lambda a:np.pad(a,8)[d.y0+8:ys.max()+15,d.x0+8:xs.max()+15]
        d.n,d.m=n,sl(m)[::-1];d.top=sl(top)[::-1] if top is not None else np.full(d.m.shape,2,'uint8');d.wit=sl(wit)[::-1] if wit is not None else np.zeros(d.m.shape,bool);d.tk=tk or str(n+1);d.rand=rand
        h=d.m.shape[0];d.om=[P/Q for P in lijn(d.m)];d.lijn=[P/Q for P in lijn(d.wit&dun(np.pad(d.m,2),.3)[2:-2,2:-2])] if d.wit.any() else [];d.gat=[((x-X0)-d.x0/Q,h/Q-((y-Y0)-d.y0/Q)) for x,y in gat]
        # het nummer komt waar het later niet te zien is, anders in het midden
        q=(d.wit&d.m).copy();yy,xx=np.mgrid[:q.shape[0],:q.shape[1]]
        for x,y in d.gat:q&=(xx/Q-x)**2+(yy/Q-y)**2>PRIK**2
        e=nd.distance_transform_edt(q)/Q
        if e.max()<1.3:
            q=d.m.copy()
            for x,y in d.gat:q&=(xx/Q-x)**2+(yy/Q-y)**2>PRIK**2
            e=nd.distance_transform_edt(np.pad(q,1))[1:-1,1:-1]/Q
        d.np=np.array(np.unravel_index(e.argmax(),e.shape))[::-1]/Q+.125;d.nh=min(5.,e.max()*(1.5 if len(d.tk)<2 else 1.15 if len(d.tk)<3 else .85));d.opp=d.m.sum()/Q/Q
def lijn(m):
    from skimage.measure import find_contours,approximate_polygon
    f=nd.gaussian_filter(np.pad(m,4).astype(float),1.);return [approximate_polygon(c[:,::-1]-3.5,.3)[:-1] for c in find_contours(f,.5) if len(c)>12]

def stukken(L,B,T,gat,zuil,kl):
    R=[]
    for n in range(N):
        lab,k=nd.label(L[n]);op=L[n+1] if n+1<N else np.zeros_like(L[n])
        for i in range(1,k+1):
            w=lab==i;rd=w&~nd.binary_erosion(w,iterations=3);q=np.bincount(T[n][rd],minlength=len(kl)+1);R.append(Stuk(n,w,B[n],op,[g for g in gat[n] if w[px(g[1],Y0),px(g[0],X0)]],str(n+1)+(chr(96+i) if k>1 else ''),noem(kl[q.argmax()-1])))
    h=(KAPJES[0]-VOETJES[1]-1)*DIKTE
    for i in range(2*len(zuil)):m=np.zeros((MAAT,MAAT),bool);m[20:20+int(h*Q),20:44]=True;R.append(Stuk(3.5,m,None,None,(),'Z','goud en rood'))
    return R

def indelen(R,W,H,lucht=1.6):
    """leg alles op zo weinig mogelijk vellen, op een raster van 1 mm"""
    def ras(d,h):
        m=np.rot90(dik(np.pad(d.m,8),lucht/2+.3),h);m=np.pad(m,((0,-m.shape[0]%Q),(0,-m.shape[1]%Q)));m=m.reshape(m.shape[0]//Q,Q,-1,Q).any((1,3));y,x=np.nonzero(m);return m[y.min():y.max()+1,x.min():x.max()+1],x.min(),y.min()
    from scipy.signal import fftconvolve
    vel=[];PL=[]
    for d in sorted(R,key=lambda d:-max(d.m.shape)*min(d.m.shape)):
        k=[(h,*ras(d,h)) for h in range(4 if d.opp<9000 else 1)];af=False
        for v in range(len(vel)+1):
            if v==len(vel):vel.append(np.zeros((int(H),int(W)),bool))
            o=vel[v];best=None
            if (~o).sum()<k[0][1].sum():continue
            for h,m,dx,dy in k:
                if m.shape[0]>o.shape[0] or m.shape[1]>o.shape[1]:continue
                c=fftconvolve(o.astype(float),m[::-1,::-1].astype(float),'valid')<.5
                if c.any():
                    y,x=np.nonzero(c);w=y*1.+x*.35+m.shape[0]*.4;i=w.argmin()
                    if best is None or w[i]<best[0]:best=(w[i],h,m,x[i],y[i],dx,dy)
            if best:_,h,m,x,y,dx,dy=best;o[y:y+m.shape[0],x:x+m.shape[1]]|=m;PL.append((d,v,h,x-dx,y-dy));af=True;break
        assert af
    return PL,len(vel)
def zet(d,h,x,y):
    """van mm in het stuk naar mm op het vel"""
    b,a=d.m.shape[1]/Q+16/Q,d.m.shape[0]/Q+16/Q
    def f(P):
        P=np.asarray(P,float).reshape(-1,2)+8/Q
        for i in range(h):P=np.c_[P[:,1],(b if i%2==0 else a)-P[:,0]]
        return P+[x,y]
    return f

# ---------- uitvoer ----------
A4=(202.,289.);PLAAT=(600.,300.)
UIT=os.path.join(HOOFD,'lagenmodel');WEB=os.path.join(HOOFD,'site','beelden','lagenmodel');NAAM='arnhemsche-eau-de-cologne-fontein-lagenmodel'
cirkel=lambda x,y,r=PRIK,n=24:np.c_[x+r*np.cos(np.arange(n)*2*np.pi/n),y+r*np.sin(np.arange(n)*2*np.pi/n)]
def controle(L,R,PL,nv,B):
    """leg de omtrekken op hun vel en meet of niets overlapt of buiten het papier valt; kijk of elke laag steun heeft"""
    q=5;(W,H)=B;vol=[np.zeros((int(H*q),int(W*q)),'uint8') for _ in range(nv)];buiten=0;dubbel=0;opp=[]
    for d,v,h,x,y in PL:
        f=zet(d,h,x,y);im=Image.new('L',(int(W*q),int(H*q)));dr=ImageDraw.Draw(im)
        for P in sorted(d.om,key=lambda P:-abs(bp.oppervlak(P))):
            G=f(P);buiten+=int((G<0).any() or (G>[W,H]).any());dr.polygon([tuple(c) for c in G*q],fill=1 if P is sorted(d.om,key=lambda P:-abs(bp.oppervlak(P)))[0] else 0)
        a=np.asarray(im);opp.append(abs(a.sum()/q/q-d.opp)/d.opp);vol[v]+=a
    dubbel=sum(int((v>1).sum()) for v in vol)/q/q;steun=[]
    for n in range(1,N):
        lab,k=nd.label(L[n]);onder=L[n-1]
        for i in range(1,k+1):
            w=lab==i;cy,cx=nd.center_of_mass(w);steun.append((round(float((w&onder).sum()/w.sum()),2),n+1))
    return {'stukken':len(R),'vellen':nv,'overlap op de vellen (mm2)':round(dubbel,2),'stukken buiten het papier':buiten,'grootste verschil in oppervlak':round(float(max(opp)),3),'minste steun van een stuk (deel, laag)':sorted(steun)[:6],'kleinste stuk (mm2)':round(float(min(d.opp for d in R)))}

def pdf(PL,nv,kl,F):
    import fitz
    from fontTools.ttLib import TTFont
    import tempfile
    mp=tempfile.mkdtemp();lt={}
    for k,f in(('t','alegreya-sans-latin-400-normal.woff2'),('v','alegreya-sans-latin-700-normal.woff2')):
        g=TTFont(os.path.join(HOOFD,'site','fonts',f));g.flavor=None;lt[k]=os.path.join(mp,k+'.ttf');g.save(lt[k])
    mm=72/25.4;D=fitz.open();vet=fitz.Font(fontfile=lt['v']);pal=np.vstack([[255,255,255],kl]).astype('uint8')
    licht=(pal*.86+255*.14).astype('uint8')
    def schrijf(p,x,y,t,g,kl_=(0,0,0),draai=0):
        b=vet.text_length(t,g*mm);w=fitz.TextWriter(p.rect);pt=fitz.Point(x*mm-b/2,y*mm+g*mm*.33);w.append(pt,t,font=vet,fontsize=g*mm);w.write_text(p,color=kl_)
    for v in range(nv):
        p=D.new_page(width=210*mm,height=297*mm);im=np.full((int(297*Q),210*Q,3),255,'uint8');lij=[]
        for d,w,h,x,y in PL:
            if w!=v:continue
            f=zet(d,h,x+(210-A4[0])/2,y+(297-A4[1])/2);m=np.pad(d.m,8);j=nd.distance_transform_edt(~m,return_distances=True,return_indices=True);r=j[0]<=.7*Q # kleur loopt iets door over de snijlijn
            top=np.pad(d.top,8);kleur=licht[top[tuple(j[1])]];kleur[np.pad(d.wit&d.m,8)]=(255,255,255);a=np.rot90(kleur,h);r=np.rot90(r,h)
            ox,oy=(f([[-2,-2]])[0] if h==0 else np.min([f([[-2,-2]])[0],f([[d.m.shape[1]/Q+2,d.m.shape[0]/Q+2]])[0]],0));ix,iy=int(round(ox*Q)),int(round(oy*Q));yy,xx=np.nonzero(r);ok=(yy+iy<im.shape[0])&(xx+ix<im.shape[1])&(yy+iy>=0)&(xx+ix>=0);im[yy[ok]+iy,xx[ok]+ix]=a[yy[ok],xx[ok]];lij.append((d,f))
        b=io.BytesIO();Image.fromarray(im).quantize(64,dither=0).save(b,'PNG',optimize=True);p.insert_image(p.rect,stream=b.getvalue());s_=p.new_shape();pt=lambda P:[fitz.Point(*c) for c in P*mm]
        for d,f in lij:
            for P in d.lijn:s_.draw_polyline(pt(f(P))+pt(f(P))[:1])
        s_.finish(color=(.25,.25,.25),width=.5,dashes='[2 1.5]')
        for d,f in lij:
            for P in d.om:s_.draw_polyline(pt(f(P))+pt(f(P))[:1])
        s_.finish(color=(0,0,0),width=.7)
        for d,f in lij:
            for x,y in d.gat:c=f([[x,y]])[0]*mm;s_.draw_circle(fitz.Point(*c),PRIK*mm);
        s_.finish(color=(.8,0,0),width=.6)
        for d,f in lij:
            for x,y in d.gat:
                c=f([[x,y]])[0]
                for e in((.8,0),(0,.8)):s_.draw_line(fitz.Point(*((c-e)*mm)),fitz.Point(*((c+e)*mm)))
        s_.finish(color=(.8,0,0),width=.5);s_.commit()
        for d,f in lij:
            c=f([d.np])[0];i=(np.array(d.np)*Q).astype(int);t=d.top[min(i[1],d.top.shape[0]-1),min(i[0],d.top.shape[1]-1)];donker=not d.wit[min(i[1],d.wit.shape[0]-1),min(i[0],d.wit.shape[1]-1)] and t and licht[t].astype(int).sum()<420
            schrijf(p,*c,d.tk,d.nh,(1,1,1) if donker else (0,0,0))
        schrijf(p,105,294.6,f'Vel {v+1} van {nv}. Print op 100%. Dit lijntje is 50 mm:',2.9);q=p.new_shape();q.draw_line(fitz.Point(148*mm,294.6*mm),fitz.Point(198*mm,294.6*mm))
        for x in(148,198):q.draw_line(fitz.Point(x*mm,293.4*mm),fitz.Point(x*mm,295.8*mm))
        q.finish(width=.7);q.commit()
    U=fitz.open();css="@font-face{font-family:t;src:url(t.ttf)}@font-face{font-family:t;font-weight:bold;src:url(v.ttf)}*{font-family:t}body{font-size:11.5pt;line-height:1.3}h1{font-size:25pt;margin:0 0 6pt}h2{font-size:15pt;margin:9pt 0 2pt}p{margin:0 0 6pt}td,th{font-size:9pt;line-height:1.1;text-align:left;padding:1pt 6pt 1pt 0}";ar=fitz.Archive(mp)
    for naam,b in F['beeld'].items():b.convert('RGB').save(os.path.join(mp,naam+'.jpg'),quality=90)
    for blz in F['tekst']:
        p=U.new_page(width=210*mm,height=297*mm)
        for x0,y0,x1,y1,h in blz:
            if h.endswith('.jpg'):p.insert_image(fitz.Rect(x0*mm,y0*mm,x1*mm,y1*mm),filename=os.path.join(mp,h))
            else:
                rest,sch=p.insert_htmlbox(fitz.Rect(x0*mm,y0*mm,x1*mm,y1*mm),h,css=css,archive=ar,scale_low=.8);print('tekstvak: ruimte over',round(rest),'schaal',round(sch,2));assert rest>=0
    U.insert_pdf(D);U.set_metadata({'title':'Lagenmodel van de Arnhemsche Eau de Cologne-fontein','author':'','producer':'scripts/karton_lagen.py'});os.makedirs(UIT,exist_ok=True);g=os.path.join(UIT,NAAM+'.pdf');U.subset_fonts();U.save(g,garbage=4,deflate=True);print('pdf',len(U),'bladzijden',round(os.path.getsize(g)/1e6,2),'MB');return U

def punten(P,st=.5):
    a,b=P,np.roll(P,-1,0);return np.concatenate([p+(q-p)*np.linspace(0,1,max(2,int(np.linalg.norm(q-p)/st)))[:,None] for p,q in zip(a,b)])
def op_rand(P,om):
    from scipy.spatial import cKDTree
    return (cKDTree(np.concatenate([punten(o) for o in om])).query(punten(P))[0]<.9).mean()>.95
def laser(PL,nv):
    """dezelfde stukken op platen van 600 bij 300 mm: rood snijden, blauw graveren"""
    import lasersnijden as ls
    os.makedirs(UIT,exist_ok=True)
    for f in os.listdir(UIT):
        if f.startswith('lagen-plaat-'):os.remove(os.path.join(UIT,f))
    ls.VEL=PLAAT;SN=[[] for _ in range(nv)];GR=[[] for _ in range(nv)];cijfer={}
    for d,v,h,x,y in PL:
        f=zet(d,h,x,y);om=sorted(d.om,key=lambda P:abs(bp.oppervlak(P)));SN[v]+=[f(cirkel(*g)) for g in d.gat]+[f(P) for P in om];GR[v]+=[f(P) for P in d.lijn if not op_rand(P,d.om)] # een lijn die op de snede valt, hoeft niet gegraveerd
        for P in ls.letters(d.tk,d.nh*.6,(0,0)):GR[v].append(P*[1,-1]+f([d.np])[0])
    for v in range(nv):
        ls.lagen=lambda PL_,v_:([],[(P,1) for P in GR[v_]],SN[v_])
        t=ls.svg(None,v);t=t[:t.index('<desc>')]+f'<desc>Lagenmodel. Rood: snijden, binnenste vormen eerst. Blauw: lijn graveren, de plek van de volgende laag. Plaat van {DIKTE:g} mm. De snede van de laser is niet verrekend.</desc>'+t[t.index('</desc>')+7:];t=t.replace(f'lasersnijden, vel {v+1}',f'lagenmodel, plaat {v+1} van {nv}')
        open(os.path.join(UIT,f'lagen-plaat-{v+1}.svg'),'w',encoding='utf-8',newline='\n').write(t);open(os.path.join(UIT,f'lagen-plaat-{v+1}.dxf'),'w',encoding='utf-8',newline='\n').write(ls.dxf(None,v))
    print('laserplaten',nv)

def schets(L,B,T,zuil,kl,tot=None,verf=True,k=3.2,hoek=32,van=0):
    """de stapel schuin van voren, laag voor laag getekend"""
    pal=np.vstack([[200,170,125],kl]).astype(float);dp=.42;S_=k/Q;a=math.radians(hoek);W=int(290*k);Hh=int(290*k*dp+N*DIKTE*k+30);im=np.zeros((Hh,W,3));im[:]=(244,239,228);yy,xx=np.mgrid[:int(290*k*dp),:W];wx=(xx-W/2)/k;wy=-(yy/dp-145*k)/k
    mx,my=wx*math.cos(a)+wy*math.sin(a),-wx*math.sin(a)+wy*math.cos(a);ix,iy=((mx-X0)*Q).astype(int),((my-Y0)*Q).astype(int);ok=(ix>=0)&(ix<MAAT)&(iy>=0)&(iy<MAAT);ix[~ok]=0;iy[~ok]=0;st=DIKTE*k*math.sqrt(1-dp*dp);basis=Hh-yy.shape[0]-8
    for n in range(van,tot or N):
        m=L[n].copy()
        if VOETJES[1]<n<KAPJES[0]:
            for x,y in zuil:m|=vlak(x-3,y-3,x+3,y+3)
        g=m[iy,ix]&ok;onder=dik(m,2.5)[iy,ix]&ok&~g;y0=int(round(basis-n*st));y1=int(round(basis-(n+1)*st));r,c=np.nonzero(onder);w=im[r+y0,c].sum(1)<722;im[r[w]+y0,c[w]]*=.9
        r,c=np.nonzero(g);a_,b_=iy[r,c],ix[r,c];licht=np.clip(.72+.5*nd.sobel(nd.gaussian_filter(g.astype(float),2),1)[r,c],.5,.95)[:,None]
        zk=(pal[T[n][a_,b_]] if verf else np.array([[178,146,104.]]))*licht;rand=~np.r_[g[1:],np.zeros((1,W),bool)][r,c]|~np.r_[g[2:],np.zeros((2,W),bool)][r,c];zk=zk[rand]
        for y in range(y0,y1,-1):im[r[rand]+y,c[rand]]=zk*(.8 if y==y0 else 1.)
        im[r+y1,c]=pal[B[n][a_,b_]] if verf else (214,186,142.)
    return Image.fromarray(im.clip(0,255).astype('uint8'))

def tekst(L,R,PL,nv,gat,zuil,C):
    """twee bladzijden uitleg, met beelden van de computer"""
    nl=lambda v,n=1:f'{v:.{n}f}'.replace('.',',');h_=(KAPJES[0]-VOETJES[1]-1)*DIKTE;rij=[];vel={}
    for d,v,*_ in PL:vel.setdefault(d.tk,set()).add(v+1)
    for n in range(N):
        ds=[d for d in R if d.n==n];rij.append(f'<tr><td><b>{n+1}</b></td><td>{len(ds)}</td><td>{", ".join(map(str,sorted({v for d in ds for v in vel[d.tk]})))}</td><td>{", ".join(dict.fromkeys(d.rand for d in ds))}</td></tr>')
    kop='<tr><th>Laag</th><th>Stuks</th><th>Vel</th><th>Kleur van de rand</th></tr>';k=math.ceil(N/3);tab=[f'<table>{kop}{"".join(rij[i*k:(i+1)*k])}</table>' for i in range(3)]
    as_=[max(n for n in range(N) if any(abs(g[0]-x)+abs(g[1]-y)<.1 for g in gat[n]))+1 for x,y in ASSEN]
    een=f"""<h1>De fontein in lagen van karton</h1><p>Dit model bouw je als een hoogtekaart: je snijdt {N} lagen uit karton van {DIKTE:g} mm en plakt ze op elkaar. De fontein wordt {nl(N*DIKTE/10)} cm hoog, op een voet van {nl(BREED/10)} bij {nl(BREED/10)} cm. De echte was ongeveer {round(1000/(s*1000/12.8)):d} keer zo groot. P.J.H. Cuypers ontwierp hem voor de Arnhemsche Eau de Cologne Fabriek. In 1876 stond hij op de wereldtentoonstelling in Philadelphia.</p>
<p><b>Nog niet nagebouwd.</b> De computer heeft alle lagen gestapeld en gemeten. Niemand heeft ze al gesneden. Bouw daarom eerst laag 100 tot en met {N}: dat is het beeldje bovenop.</p>"""
    twee=f"""<h2>Dit heb je nodig</h2><p>{nv} vellen papier en {nv} stukken karton van A4-formaat, precies {DIKTE:g} mm dik. Golfkarton van een doos kan ook, als het maar {DIKTE:g} mm is. Een scherp hobbymes, een snijmat en een metalen liniaal. Een lijmstift, houtlijm, verf en {4+len(ASSEN)} satéprikkers van {2*PRIK:g} mm dik. Kinderen kunnen stapelen, plakken en verven. Het snijden is werk voor een volwassene.</p>
<h2>Zo doe je het</h2><p><b>1. Print</b> alle vellen op 100% en meet het lijntje onderaan na. <b>2. Plak</b> elk vel op karton. <b>3. Snijd</b> langs de zwarte lijnen. Snijd eerst de kleine stukken en de gaten, daarna de grote. Prik de rode rondjes door. <b>4. Leg</b> de stukken op nummer. Bij 24a, 24b en verder hoort alles met een 24 bij dezelfde laag. <b>5. Stapel</b> van laag 1 naar boven, met de gekleurde kant omhoog. De stippellijn laat zien waar de volgende laag komt. Wit papier verdwijnt eronder.</p>
<p><b>6. Satéprikkers.</b> Steek er vier in de hoeken van de kast, door laag {HOL[0]+1} tot en met 20. Vanaf laag 21 steek je er een in elke standaard en een in de grote zuil. Die van de zuil loopt tot laag {as_[0]}, die van de standaards tot laag {min(as_[1:])}. Knip ze af waar de gaatjes ophouden. <b>7. Zuiltjes.</b> Plak de strookjes Z twee aan twee op elkaar. Je krijgt {len(zuil)} zuiltjes van {nl(h_,0)} mm hoog. Zet ze rechtop tussen de uitsteeksels van laag {VOETJES[1]+1} en laag {KAPJES[0]+1}. <b>8. Verf</b> de randen. De tabel op de volgende bladzijde zegt welke kleur.</p>"""
    drie=f"""<h2>Wat klopt en wat is ingevuld</h2><p>De vorm komt uit het 3D-model van dit project. De voorkant en de linkerkant daarvan volgen de foto van 1876. De achterkant en de rechterkant zijn ingevuld, want geen beeld laat ze zien. Ook de kleuren zijn deels ingevuld. Wat te dun is om te snijden, is dikker gemaakt of weggelaten. Zo zijn de flesjes een golvende rand geworden, en ontbreken de leeuwtjes op de zuiltjes, de stang, de deurtjes en de vrouw in het wit. De figuren zijn grof, want een laag is {DIKTE:g} mm dik.</p><p><b>Ander karton?</b> Pas DIKTE aan boven in scripts/karton_lagen.py en maak de vellen opnieuw. Alle bestanden staan op github.com/ookgezellig/arnhemsche-eau-de-cologne-fontein.</p>"""
    return [[(12,10,122,89,een),(126,10,200,82,'geheel.jpg'),(12,90,72,138,'stap1.jpg'),(76,90,136,138,'stap2.jpg'),(140,90,200,138,'stap3.jpg'),(12,139,72,148,f'<p>Laag 1 tot en met {C[0]}</p>'),(76,139,136,148,f'<p>Tot en met laag {C[1]}</p>'),(140,139,200,148,f'<p>Tot en met laag {C[2]}</p>'),(12,150,198,290,twee)],
            [(12,10,198,24,'<h1>Alle lagen</h1>'),(12,24,74,240,tab[0]),(76,24,138,240,tab[1]),(140,24,202,240,tab[2]),(12,241,198,293,drie)]]

def maken(cache=None):
    global N # helemaal bovenaan blijft er te weinig over om te snijden, dus die lagen vallen af
    if cache and os.path.exists(cache):z=np.load(cache);V=np.unpackbits(z['V'])[:np.prod(z['vorm'])].reshape(z['vorm']).astype(bool);K=z['K'];kl=z['kl']
    else:
        V,K,kl=plakken();kl=np.array(kl)
        if cache:np.savez_compressed(cache,V=np.packbits(V),K=K,kl=kl,vorm=V.shape)
    print('gesneden',flush=True);L,gat,zuil=bewerk(V);N=max(n for n in range(N) if L[n].any())+1;L,gat=L[:N],gat[:N];B,T=kleuren_(L,K,kl);R=stukken(L,B,T,gat,zuil,kl);PL,nv=indelen(R,*A4);print(controle(L,R,PL,nv,A4),flush=True)
    T2=[t.copy() for t in T];nr={noem(c):i+1 for i,c in reversed(list(enumerate(kl)))} # op het beeld krijgt elk stuk boven de kast een rand in een kleur, zoals je hem verft
    for n in range(KAPJES[1]+1,N):
        lab,k=nd.label(L[n]);ds=[d for d in R if d.n==n]
        for i,d in enumerate(ds):T2[n][lab==i+1]=nr[d.rand]
    os.makedirs(WEB,exist_ok=True);C=(KAPJES[1]+2,57,85);bij=lambda im,m=12:im.crop((lambda b:(max(0,b[0]-m),max(0,b[1]-m),min(im.width,b[2]+m),min(im.height,b[3]+m)))(ImageChopsBox(im)))
    G=bij(schets(L,B,T2,zuil,kl,k=5.2),40);KA=bij(schets(L,B,T2,zuil,kl,k=5.2,verf=False),40);G.save(os.path.join(WEB,'geverfd.webp'),quality=88,method=6);KA.save(os.path.join(WEB,'karton.webp'),quality=88,method=6);print('beelden',G.size,KA.size,flush=True)
    def pas(im,w,h,bg=(244,239,228)):
        q=im.copy();q.thumbnail((w,h),Image.LANCZOS);o=Image.new('RGB',(w,h),bg);o.paste(q,((w-q.width)//2,(h-q.height)//2));return o
    beeld={'geheel':pas(G,1110,1080),**{f'stap{i+1}':pas(bij(schets(L,B,T2,zuil,kl,tot=c,k=4,verf=i>0)),900,720) for i,c in enumerate(C)}}
    U=pdf(PL,nv,kl,dict(beeld=beeld,tekst=tekst(L,R,PL,nv,gat,zuil,C)))
    for i,naam in((0,'uitleg-1'),(1,'uitleg-2'),(2,'vel-1'),(5,'vel-4')):p=U[i].get_pixmap(dpi=122);Image.frombytes('RGB',(p.width,p.height),p.samples).save(os.path.join(WEB,naam+'.webp'),quality=86,method=6)
    PLa,na=indelen(R,PLAAT[0]-6,PLAAT[1]-6,2.);PLa=[(d,v,h,x+3,y+3) for d,v,h,x,y in PLa];print('platen',controle(L,R,PLa,na,PLAAT),flush=True);laser(PLa,na)
def ImageChopsBox(im):return ImageChops.difference(im,Image.new('RGB',im.size,(244,239,228))).getbbox()
if __name__=='__main__':maken(sys.argv[1] if len(sys.argv)>1 else None)
