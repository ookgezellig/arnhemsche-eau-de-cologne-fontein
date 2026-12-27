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
DUN=2.               # dikte van het karton voor de losse figuren in mm
LOS=('maagd','ridder_','wapen_','leeuw_') # deze figuren zijn eigen stapeltjes, rechtop gesneden
KLEIN=('drakenkop','leeuwenkop') # te klein om te snijden

def schijfje(r):q=int(math.ceil(r*Q));y,x=np.mgrid[-q:q+1,-q:q+1];return x*x+y*y<=(r*Q)**2+.5
dik=lambda m,r:nd.distance_transform_edt(~m)<=r*Q if m.any() else m
dun=lambda m,r:nd.distance_transform_edt(np.pad(m,1))[1:-1,1:-1]>r*Q
sluit=lambda m,r:dun(np.pad(dik(np.pad(m,40),r),0),r)[40:-40,40:-40]
open_=lambda m,r:dik(dun(m,r),r)

def snij(M,B,H,N,dikte,F=1):
    """M: lijst van (driehoeken, kleurnummer), x en y in beeldpunten, z in mm. Geeft per plak de doorsnede, de kleur die
    je er van boven ziet, en de hoogte van het bovenste vlak per punt"""
    per=3;Z=(np.arange(N*per)+.5)*dikte/per;W=np.zeros((N*per+1,B*H),'int8');kl=np.zeros((N,B*H),'uint8');zt=np.full((N,B*H),-1e9,'float32')
    for V,ki in M:
        P=V.copy();P[...,0]+=.00713;P[...,1]+=.00377
        vol=np.einsum('ij,ij->i',V[:,0],np.cross(V[:,1],V[:,2])).sum();a,b,c=P[:,0],P[:,1],P[:,2];D=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]);ok=np.abs(D)>1e-9;P=P[ok];D=D[ok];teken=np.sign(D)*(1 if vol>0 else -1)
        if not len(P):continue
        lo=np.floor(P[...,:2].min(1)).astype(int);hi=np.floor(P[...,:2].max(1)).astype(int)
        def vul(i,x,y):
            a,b,c=P[i,0],P[i,1],P[i,2];px,py=x+.5,y+.5;u=((b[:,0]-px)*(c[:,1]-py)-(b[:,1]-py)*(c[:,0]-px))/D[i];v=((c[:,0]-px)*(a[:,1]-py)-(c[:,1]-py)*(a[:,0]-px))/D[i];w=1-u-v;g=(u>=0)&(v>=0)&(w>=0)
            if not g.any():return
            z=(u*a[:,2]+v*b[:,2]+w*c[:,2])[g];p=(y*B+x)[g];k=np.searchsorted(Z,z);np.add.at(W,(k,p),teken[i][g].astype('int8'))
            q=np.clip((z/dikte).astype(int),0,N-1);boven=teken[i][g]>0;q,p,z=q[boven],p[boven],z[boven];o=np.argsort(z,kind='stable');q,p,z=q[o],p[o],z[o];h=z>zt[q,p];zt[q[h],p[h]]=z[h];kl[q[h],p[h]]=ki+1
        maat=(hi-lo).max(1);klein=np.nonzero(maat<=6)[0]
        for g in range(7):
            i=klein[maat[klein]==g]
            for dx in range(g+1):
                for dy in range(g+1):
                    if len(i):vul(i,lo[i,0]+dx,lo[i,1]+dy)
        for i in np.nonzero(maat>6)[0]:
            y,x=np.mgrid[lo[i,1]:hi[i,1]+1,lo[i,0]:hi[i,0]+1];n=x.size;vul(np.full(n,i),x.ravel(),y.ravel())
    vol_=np.cumsum(W[::-1],0,dtype='int16')[::-1][1:]>0  # W[k]: kruisingen boven hoogte k-1
    return vol_.reshape(N,per,H,B).sum(1)>=1,kl.reshape(N,H,B),zt.reshape(N,H,B)
def plakken():
    """de doorsnede van de fontein per plak, zonder de losse figuren"""
    M,kleuren=[],[]
    for m in bp.model():
        if m['kleur'] not in kleuren and not m['n'].startswith(WEG):kleuren.append(m['kleur'])
        if len(m['V']) and not m['n'].startswith(WEG+LOS+KLEIN):V=m['V']*s;V[...,0]=(V[...,0]-X0)*Q;V[...,1]=(V[...,1]-Y0)*Q;M.append((V,kleuren.index(m['kleur'])))
    return *snij(M,MAAT,MAAT,N,DIKTE)[:2],kleuren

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
                    w=lab==i+1;as_=any((w&rond(x,y,3)).any() for x,y in ASSEN)
                    if op[i]<(9 if as_ else 22) or st[i]<max(5,(.05 if as_ else .18)*op[i]):m=m&~w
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
        if not len(V) or m['n'].startswith(WEG+LOS+KLEIN):continue
        V=V*s;n=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]);A=np.linalg.norm(n,axis=1)/2
        if A.sum()<.01:continue
        i=r.choice(len(V),int(A.sum()*6)+20,p=A/A.sum());u,v=r.random((2,len(i)));w=u+v>1;u[w],v[w]=1-u[w],1-v[w];P.append(V[i,0]+u[:,None]*(V[i,1]-V[i,0])+v[:,None]*(V[i,2]-V[i,0]));C.append(np.full(len(i),kl.index(tuple(int(q) for q in m['kleur']))+1))
    P,C=np.concatenate(P),np.concatenate(C);n=(P[:,2]/DIKTE).astype(int);x,y=((P[:,0]-X0)*Q).astype(int).clip(0,MAAT-1),((P[:,1]-Y0)*Q).astype(int).clip(0,MAAT-1);T=[]
    for i in range(N):
        w=n==i;g=np.zeros((MAAT,MAAT),'uint8');g[y[w],x[w]]=C[w]
        if not w.any():g=T[-1]
        j=nd.distance_transform_edt(g==0,return_distances=False,return_indices=True);zij=g[tuple(j)];T.append(zij)
    B=[np.where(K[i]>0,K[i],T[i]) for i in range(N)];B[1][:]=B[1];return B,T

FQ=3                 # het plaatje op een figuur is zoveel keer fijner dan de snijlijn
class Figuur:
    """Een figuur als eigen stapeltje: rechtop gesneden, van achter naar voren. d is de kant waar de figuur naartoe kijkt."""
    def __init__(f,naam,tk,groep,d,L,kl,laag=None):
        f.naam,f.tk=naam,tk;M=[m for m in bp.model() if m['n'].startswith(groep) and len(m['V'])];A=np.concatenate([m['V'].reshape(-1,3) for m in M])*s
        d=np.array([*d,0.])/np.hypot(*d);re=np.cross(-d,[0,0,1.]);f.R=np.array([re,[0,0,1.],d]);o=A@f.R.T;f.o=o.min(0)-[2,0,0];f.o[2]-=.01;maat=o.max(0)-f.o
        # waar staat hij op? de bovenste laag die het grootste deel van zijn voet draagt
        voet=A[A[:,2]<A[:,2].min()+3];x,y=((voet[:,:2]-[X0,Y0])*Q).astype(int).clip(0,MAAT-1).T;z0=A[:,2].min();n=min(len(L)-1,int(round(z0/DIKTE))+1)
        while n>0 and L[n][y,x].mean()<.5:n-=1
        f.laag=n;top=(n+1)*DIKTE;f.dz=top-z0 if top<z0 or groep.startswith(('maagd','leeuw')) else 0.
        f.B,f.H=int((maat[0]+2)*Q)+1,int((maat[1]+2)*Q)+1;f.n=int(math.ceil(maat[2]/DUN-.3));zet_=lambda q:[(np.stack([(W[...,0])*q,W[...,1]*q,W[...,2]],-1),i) for W,i in Ms]
        Ms=[((m['V']*s)@f.R.T-f.o,[tuple(int(v) for v in c) for c in kl].index(tuple(int(v) for v in m['kleur']))) for m in M]
        V=snij(zet_(Q),f.B,f.H,f.n,DUN)[0];_,K,Z=snij(zet_(Q*FQ),f.B*FQ,f.H*FQ,1,maat[2]+.1);K,Z=K[0],Z[0]
        # het plaatje: de voorkant van de figuur, met licht van linksboven
        j=nd.distance_transform_edt(K==0,return_distances=False,return_indices=True);Z=nd.gaussian_filter(Z[tuple(j)],1.1)*Q*FQ;gy,gx=np.gradient(Z);n_=1/np.sqrt(gx*gx+gy*gy+1);l=(-gx*-.45-gy*.55+.7)*n_/.995;rand=np.abs(nd.gaussian_laplace(Z,2.));f.foto=(np.asarray(kl,float)[K[tuple(j)]-1]*(.45+.68*l.clip(0,1.1))[...,None]*(1-.35*np.clip(rand/3,0,1))[...,None]).clip(0,255).astype('uint8');f.kleur=np.asarray(kl,float)[np.bincount(K[K>0]).argmax()-1]
        if groep.startswith('ridder'): # twee losse beentjes breken af: onder de rok wordt het in elke plak een blok
            z=np.zeros_like(V[0]);z[:int(17*Q)]=True;been=sluit(V.any(0)&z,3)&z
            for i in range(3,7):V[i]|=been
        # wat al door de grote lagen is gevuld, valt weg
        yy,xx=np.mgrid[:f.H,:f.B];f.m=[]
        for i in range(f.n):
            m=V[i].copy();w=np.zeros_like(m)
            for diep in(.25,.75):
                P=np.stack([(xx+.5)/Q,(yy+.5)/Q,np.full(xx.shape,(i+diep)*DUN)],-1)+f.o;P=P@f.R+[0,0,f.dz];a=((P[...,0]-X0)*Q).astype(int).clip(0,MAAT-1);b=((P[...,1]-Y0)*Q).astype(int).clip(0,MAAT-1);h=np.floor(P[...,2]/DIKTE).astype(int);w|=(L_[h.clip(0,len(L)-1),b,a])&(h<len(L))
            m=sluit(m,.8);m=open_(m,1.);m&=~w;m=open_(m,1.);m=nd.gaussian_filter(m.astype(float),.35*Q)>.5;m&=~w
            lab,k=nd.label(~m)
            for g in range(1,k+1):
                if (lab==g).sum()/Q/Q<14 and not (w&(lab==g)).any():m|=lab==g
            f.m.append(m)
        # een los snippertje valt weg; elk stuk moet aan een buurman vastzitten
        for i in range(f.n):
            lab,k=nd.label(f.m[i])
            for g in range(1,k+1):
                v=lab==g;b=max([(v&f.m[j]).sum() for j in(i-1,i+1) if 0<=j<f.n] or [0])/Q/Q
                if v.sum()/Q/Q<14 or b<5:f.m[i]&=~v
        f.eerste=next(i for i in range(f.n) if f.m[i].any())
    def stukken(f,rand):
        R=[];nr=0
        for i in range(f.n):
            lab,k=nd.label(f.m[i]);op=f.m[i+1] if i+1<f.n else np.zeros_like(f.m[i]);nr+=k>0
            for g in range(1,k+1):R.append(Stuk(1000+i,lab==g,None,op,(),f'{f.tk}{nr}'+(chr(96+g) if k>1 else ''),rand,f.foto))
        return R
    def voet(f):
        """de plek van de figuur op de laag eronder"""
        m=np.zeros((MAAT,MAAT),bool);yy,xx=np.mgrid[:MAAT,:MAAT];P=np.stack([(xx+.5)/Q+X0,(yy+.5)/Q+Y0],-1)@f.R[[0,2],:2].T-f.o[[0,2]];i=np.floor(P[...,1]/DUN).astype(int);u=(P[...,0]*Q).astype(int);ok=(i>=0)&(i<f.n)&(u>=0)&(u<f.B);h=max(0,int(((f.laag+1)*DIKTE-f.o[1]-f.dz+1.)*Q));m[ok]=np.array([a[h] for a in f.m])[i[ok],u[ok]];return m
def figuren(L,kl):
    global L_
    L_=np.array(L);as_=np.array(ASSEN[0]);R=[]
    F=[Figuur('De maagd','M','maagd',(-1,-1),L,kl)]
    for i in range(1,5):
        c=np.concatenate([m['V'].reshape(-1,3) for m in bp.model() if m['n']==f'ridder_{i}'])*s;c=(c.min(0)+c.max(0))[:2]/2-as_;F.append(Figuur(f'Ridder {i}','ABCD'[i-1],f'ridder_{i}',c,L,kl))
    for n,tk,naam in(('nl','N','Wapen van Nederland'),('vs','V','Wapen van de Verenigde Staten'),('keulen','K','Wapen van Keulen')):
        c=np.concatenate([m['V'].reshape(-1,3) for m in bp.model() if m['n'].startswith('wapen_'+n)])*s;c=(c.min(0)+c.max(0))[:2]/2-as_;F.append(Figuur(naam,tk,'wapen_'+n,c,L,kl))
    for kant,d in(('v',(0,-1)),('l',(-1,0))):
        for i in range(1,5):F.append(Figuur('Leeuwtje','L',f'leeuw_{kant}{i}',d,L,kl))
    # alle leeuwtjes krijgen precies dezelfde plakken, dan maakt het niet uit welke L je pakt
    LL=F[8:];b=max(LL,key=lambda f:sum(m.sum() for m in f.m)*f.m[-1].any()+sum(m.any() for m in f.m))
    for f in LL:f.m,f.foto,f.B,f.H,f.n=b.m,b.foto,b.B,b.H,b.n
    # de laag die pas na de figuren mag: de eerste laag die boven hun voeten uitsteekt
    for f in F[1:8]:v=f.voet();f.vor=next(n for n in range(f.laag+5,len(L)) if (L[n]&v).sum()>.02*v.sum())+1
    return F

class Stuk:
    def __init__(d,n,m,top=None,wit=None,gat=(),tk=None,rand='',foto=None,merk=()):
        ys,xs=np.nonzero(m);d.y0,d.x0=ys.min()-6,xs.min()-6;sl=lambda a:np.pad(a,8)[d.y0+8:ys.max()+15,d.x0+8:xs.max()+15]
        d.n,d.m=n,sl(m)[::-1];d.top=sl(top)[::-1] if top is not None else np.full(d.m.shape,2,'uint8');d.wit=sl(wit)[::-1] if wit is not None else np.zeros(d.m.shape,bool);d.tk=tk or str(n+1);d.rand=rand
        h=d.m.shape[0];d.om=[P/Q for P in lijn(d.m)];d.lijn=[P/Q for P in lijn(d.wit&dun(np.pad(d.m,2),.3)[2:-2,2:-2])] if d.wit.any() else [];d.gat=[((x-X0)-d.x0/Q,h/Q-((y-Y0)-d.y0/Q)) for x,y in gat]
        d.foto=np.pad(foto,((8*FQ,)*2,(8*FQ,)*2,(0,0)),'edge')[(d.y0+8)*FQ:(ys.max()+15)*FQ,(d.x0+8)*FQ:(xs.max()+15)*FQ][::-1] if foto is not None else None
        d.merk=[((x-X0)-d.x0/Q,h/Q-((y-Y0)-d.y0/Q),k) for x,y,k in merk]
        # het nummer komt waar het later niet te zien is, anders in het midden
        q=(d.wit&d.m).copy();yy,xx=np.mgrid[:q.shape[0],:q.shape[1]]
        for x,y in d.gat:q&=(xx/Q-x)**2+(yy/Q-y)**2>PRIK**2
        for x,y,_ in d.merk:q&=(xx/Q-x)**2+(yy/Q-y)**2>9
        e=nd.distance_transform_edt(q)/Q
        if e.max()<1.3:
            q=d.m.copy()
            for x,y in d.gat:q&=(xx/Q-x)**2+(yy/Q-y)**2>PRIK**2
            e=nd.distance_transform_edt(np.pad(q,1))[1:-1,1:-1]/Q
        d.np=np.array(np.unravel_index(e.argmax(),e.shape))[::-1]/Q+.125;d.nh=min(5.,e.max()*(1.5 if len(d.tk)<2 else 1.15 if len(d.tk)<3 else .85));d.opp=d.m.sum()/Q/Q
def lijn(m):
    from skimage.measure import find_contours,approximate_polygon
    f=nd.gaussian_filter(np.pad(m,4).astype(float),1.);return [approximate_polygon(c[:,::-1]-3.5,.3)[:-1] for c in find_contours(f,.5) if len(c)>12]

def stukken(L,B,T,gat,zuil,kl,F=()):
    R=[]
    for n in range(N):
        lab,k=nd.label(L[n]);op=(L[n+1] if n+1<N else np.zeros_like(L[n])).copy();mk=[]
        for f in F:
            if f.laag==n:
                v=f.voet();op|=v;c=nd.center_of_mass(v) if v.any() else None
                if c:mk.append((c[1]/Q+X0,c[0]/Q+Y0,f.tk))
        for i in range(1,k+1):
            w=lab==i;rd=w&~nd.binary_erosion(w,iterations=3);q=np.bincount(T[n][rd],minlength=len(kl)+1);R.append(Stuk(n,w,B[n],op,[g for g in gat[n] if w[px(g[1],Y0),px(g[0],X0)]],str(n+1)+(chr(96+i) if k>1 else ''),noem(kl[q.argmax()-1]),None,[g for g in mk if w[px(g[1],Y0),px(g[0],X0)]]))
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
    steunt=len(L)>0
    q=5;(W,H)=B;vol=[np.zeros((int(H*q),int(W*q)),'uint8') for _ in range(nv)];buiten=0;dubbel=0;opp=[]
    for d,v,h,x,y in PL:
        f=zet(d,h,x,y);im=Image.new('L',(int(W*q),int(H*q)));dr=ImageDraw.Draw(im)
        for P in sorted(d.om,key=lambda P:-abs(bp.oppervlak(P))):
            G=f(P);buiten+=int((G<0).any() or (G>[W,H]).any());dr.polygon([tuple(c) for c in G*q],fill=1 if P is sorted(d.om,key=lambda P:-abs(bp.oppervlak(P)))[0] else 0)
        a=np.asarray(im);opp.append(abs(a.sum()/q/q-d.opp)/d.opp);vol[v]+=a
    dubbel=sum(int((v>1).sum()) for v in vol)/q/q;steun=[]
    for n in range(1,N if steunt else 1):
        lab,k=nd.label(L[n]);onder=L[n-1]
        for i in range(1,k+1):
            w=lab==i;cy,cx=nd.center_of_mass(w);steun.append((round(float((w&onder).sum()/w.sum()),2),n+1))
    return {'stukken':len(R),'vellen':nv,'overlap op de vellen (mm2)':round(dubbel,2),'stukken buiten het papier':buiten,'grootste verschil in oppervlak':round(float(max(opp)),3),'minste steun van een stuk (deel, laag)':sorted(steun)[:6],'kleinste stuk (mm2)':round(float(min(d.opp for d in R)))}

def pdf(PL,nv,kl,F,dik1):
    """dik1: zoveel vellen horen op karton van DIKTE, de rest op karton van DUN"""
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
            if d.foto is not None:lij.append((d,zet(d,h,x+(210-A4[0])/2,y+(297-A4[1])/2)));continue
            f=zet(d,h,x+(210-A4[0])/2,y+(297-A4[1])/2);m=np.pad(d.m,8);j=nd.distance_transform_edt(~m,return_distances=True,return_indices=True);r=j[0]<=.7*Q # kleur loopt iets door over de snijlijn
            top=np.pad(d.top,8);kleur=licht[top[tuple(j[1])]];kleur[np.pad(d.wit&d.m,8)]=(255,255,255);a=np.rot90(kleur,h);r=np.rot90(r,h)
            ox,oy=(f([[-2,-2]])[0] if h==0 else np.min([f([[-2,-2]])[0],f([[d.m.shape[1]/Q+2,d.m.shape[0]/Q+2]])[0]],0));ix,iy=int(round(ox*Q)),int(round(oy*Q));yy,xx=np.nonzero(r);ok=(yy+iy<im.shape[0])&(xx+ix<im.shape[1])&(yy+iy>=0)&(xx+ix>=0);im[yy[ok]+iy,xx[ok]+ix]=a[yy[ok],xx[ok]];lij.append((d,f))
        b=io.BytesIO();Image.fromarray(im).quantize(64,dither=0).save(b,'PNG',optimize=True);p.insert_image(p.rect,stream=b.getvalue())
        for d,w,h,x,y in PL: # de tekening op een figuur, fijner dan de rest
            if w!=v or d.foto is None:continue
            f=zet(d,h,x+(210-A4[0])/2,y+(297-A4[1])/2);m=np.pad(np.kron(d.m,np.ones((FQ,FQ),bool)),8*FQ);wit=np.pad(np.kron(d.wit&d.m,np.ones((FQ,FQ),bool)),8*FQ);a=np.pad(d.foto,((8*FQ,)*2,(8*FQ,)*2,(0,0)),'edge').astype(float)*.9+25;a[wit]=255
            al=nd.distance_transform_edt(~m)<=.6*Q*FQ;q=np.rot90(np.dstack([a.clip(0,255),al*255.]).astype('uint8'),h);e=np.min([f([[-2,-2]])[0],f([[d.m.shape[1]/Q+2,d.m.shape[0]/Q+2]])[0]],0);b=io.BytesIO();Image.fromarray(q).save(b,'PNG',optimize=True);p.insert_image(fitz.Rect(e[0]*mm,e[1]*mm,(e[0]+q.shape[1]/Q/FQ)*mm,(e[1]+q.shape[0]/Q/FQ)*mm),stream=b.getvalue())
        s_=p.new_shape();pt=lambda P:[fitz.Point(*c) for c in P*mm]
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
            c=f([d.np])[0];i=(np.array(d.np)*Q).astype(int);t=0 if d.foto is not None else d.top[min(i[1],d.top.shape[0]-1),min(i[0],d.top.shape[1]-1)];donker=not d.wit[min(i[1],d.wit.shape[0]-1),min(i[0],d.wit.shape[1]-1)] and t and licht[t].astype(int).sum()<420
            schrijf(p,*c,d.tk,d.nh,(1,1,1) if donker else (0,0,0))
            for x,y,k_ in d.merk:schrijf(p,*f([[x,y]])[0],k_,3.4,(.55,0,0))
        schrijf(p,92,294.6,f'Vel {v+1} van {nv}, voor karton van {DIKTE if v<dik1 else DUN:g} mm. Print op 100%. Dit lijntje is 50 mm:',2.9);q=p.new_shape();q.draw_line(fitz.Point(148*mm,294.6*mm),fitz.Point(198*mm,294.6*mm))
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
def laser(PL,nv,naam='lagen',dikte=DIKTE):
    """dezelfde stukken op platen van 600 bij 300 mm: rood snijden, blauw graveren"""
    import lasersnijden as ls
    os.makedirs(UIT,exist_ok=True)
    for f in os.listdir(UIT):
        if f.startswith(naam+'-plaat-'):os.remove(os.path.join(UIT,f))
    ls.VEL=PLAAT;SN=[[] for _ in range(nv)];GR=[[] for _ in range(nv)];cijfer={}
    for d,v,h,x,y in PL:
        f=zet(d,h,x,y);om=sorted(d.om,key=lambda P:abs(bp.oppervlak(P)));SN[v]+=[f(cirkel(*g)) for g in d.gat]+[f(P) for P in om];GR[v]+=[f(P) for P in d.lijn if not op_rand(P,d.om)] # een lijn die op de snede valt, hoeft niet gegraveerd
        for P in ls.letters(d.tk,d.nh*.6,(0,0)):GR[v].append(P*[1,-1]+f([d.np])[0])
        for X,Y,k in d.merk:GR[v]+=[P*[1,-1]+f([[X,Y]])[0] for P in ls.letters(k,2.2,(0,0))]
    for v in range(nv):
        ls.lagen=lambda PL_,v_:([],[(P,1) for P in GR[v_]],SN[v_])
        t=ls.svg(None,v);t=t[:t.index('<desc>')]+f'<desc>Lagenmodel. Rood: snijden, binnenste vormen eerst. Blauw: lijn graveren, de plek van de volgende laag. Plaat van {dikte:g} mm. De snede van de laser is niet verrekend.</desc>'+t[t.index('</desc>')+7:];t=t.replace(f'lasersnijden, vel {v+1}',f'{"lagenmodel" if naam=="lagen" else "figuren van het lagenmodel"}, plaat {v+1} van {nv}')
        open(os.path.join(UIT,f'{naam}-plaat-{v+1}.svg'),'w',encoding='utf-8',newline='\n').write(t);open(os.path.join(UIT,f'{naam}-plaat-{v+1}.dxf'),'w',encoding='utf-8',newline='\n').write(ls.dxf(None,v))
    print('laserplaten',naam,nv)

def schets(L,B,T,zuil,kl,tot=None,verf=True,k=3.2,hoek=32,F=()):
    """de stapel schuin van voren, van onder naar boven getekend; de losse figuren gaan in dezelfde stapjes mee"""
    pal=np.vstack([[200,170,125],kl]).astype(float);dp=.42;a=math.radians(hoek);hs=k*math.sqrt(1-dp*dp);tot=tot or N;hoog=max([tot*DIKTE]+[(f.laag+1)*DIKTE+f.H/Q for f in F]);W=int(290*k);Hh=int(290*k*dp+hoog*hs+30);im=np.zeros((Hh,W,3));im[:]=(244,239,228);yy,xx=np.mgrid[:int(290*k*dp),:W];wx=(xx-W/2)/k;wy=-(yy/dp-145*k)/k
    mx,my=wx*math.cos(a)+wy*math.sin(a),-wx*math.sin(a)+wy*math.cos(a);ix,iy=((mx-X0)*Q).astype(int),((my-Y0)*Q).astype(int);ok=(ix>=0)&(ix<MAAT)&(iy>=0)&(iy<MAAT);ix[~ok]=0;iy[~ok]=0;basis=Hh-yy.shape[0]-8;G=[]
    for f in F: # per figuur: welke beeldpunten er boven zijn voet liggen, en waar dat in de figuur is
        P=np.stack([mx,my],-1)@f.R[[0,2],:2].T-f.o[[0,2]];w=(P[...,0]>=0)&(P[...,0]<f.B/Q)&(P[...,1]>=0)&(P[...,1]<f.n*DUN);r_,c_=np.nonzero(w);G.append((f,r_,c_,P[r_,c_,0],P[r_,c_,1],np.array(f.m)))
    zijlicht=lambda g,r,c:np.clip(.72+.5*nd.sobel(nd.gaussian_filter(g.astype(float),2),1)[r,c],.5,.95)[:,None]
    n=-1
    for h in range(int(hoog*hs)+1):
        z=(h+.5)/hs;y=basis-h;nn=int(z/DIKTE)
        if nn!=n and n>=0 and n<tot:r,c=np.nonzero(g);im[r+y+1,c]=pal[B[n][iy[r,c],ix[r,c]]] if verf else (214,186,142.) # de bovenkant van de vorige laag
        if nn!=n:
            n=nn
            if n<tot:
                m=L[n].copy()
                if VOETJES[1]<n<KAPJES[0]:
                    for x,q in zuil:m|=vlak(x-3,q-3,x+3,q+3)
                g=m[iy,ix]&ok;onder=dik(m,2.5)[iy,ix]&ok&~g;r,c=np.nonzero(onder);w=im[r+y,c].sum(1)<722;im[r[w]+y,c[w]]*=.9
                rand=g&(~np.r_[g[1:],np.zeros((1,W),bool)]|~np.r_[g[2:],np.zeros((2,W),bool)]);r,c=np.nonzero(rand);zk=(pal[T[n][iy[r,c],ix[r,c]]] if verf else np.array([[178,146,104.]]))*zijlicht(g,r,c);eerst=True
        if n<tot:im[r+y,c]=zk*(.8 if eerst else 1.);eerst=False
        for f,r_,c_,u,d,M in G:
            v=int((z-f.o[1]-f.dz)*Q)
            if not 0<=v<f.H or z<(f.laag+1)*DIKTE-.01:continue
            i=(d/DUN).astype(int);j=(u*Q).astype(int);w=M[i,v,j]
            if not w.any():continue
            voor=(i+1>=f.n)|~M[np.minimum(i+1,f.n-1),v,j];front=voor&(d-i*DUN>DUN-1.1/(k*dp));foto=f.foto[min(int((z-f.o[1]-f.dz)*Q*FQ),f.foto.shape[0]-1),np.minimum((u*Q*FQ).astype(int),f.foto.shape[1]-1)].astype(float)
            kl_=np.where(front[:,None],foto,(f.kleur if verf else np.array([190,158,114.]))*np.where((d-i*DUN<.35)[:,None],.62,.8));im[r_[w]+y,c_[w]]=kl_[w]
    if n<tot:r,c=np.nonzero(g);im[r+basis-int(hoog*hs)-1,c]=pal[B[n][iy[r,c],ix[r,c]]] if verf else (214,186,142.)
    return Image.fromarray(im.clip(0,255).astype('uint8'))

def tekst(L,R,PL,nv,gat,zuil,C,F,RF,dik1):
    """twee bladzijden uitleg, met beelden van de computer"""
    nl=lambda v,n=1:f'{v:.{n}f}'.replace('.',',');h_=(KAPJES[0]-VOETJES[1]-1)*DIKTE;rij=[];vel={}
    for d,v,*_ in PL:vel.setdefault(d.tk,set()).add(v+1)
    for n in range(N):
        ds=[d for d in R if d.n==n];rij.append(f'<tr><td><b>{n+1}</b></td><td>{len(ds)}</td><td>{", ".join(map(str,sorted({v for d in ds for v in vel[d.tk]})))}</td><td>{", ".join(dict.fromkeys(d.rand for d in ds))}</td></tr>')
    kop='<tr><th>Laag</th><th>Stuks</th><th>Vel</th><th>Kleur van de rand</th></tr>';k=math.ceil(N/3);fg=[]
    for f in {f.naam.rstrip(' 1234'):f for f in F[::-1]}.values():
        g=[q for q in F if q.naam.rstrip(' 1234')==f.naam.rstrip(' 1234')];tk=sorted({q.tk for q in g});ds=[d for d in RF if d.tk[0] in tk];fg.append(f'<tr><td><b>{", ".join(tk)}</b></td><td>{f.naam.rstrip(" 1234")}{", "+str(len(g))+" keer" if len(g)>1 else ""}</td><td>{len(ds)}</td><td>{", ".join(map(str,sorted({v for d in ds for v in vel[d.tk]})))}</td><td>{f.laag+1}</td></tr>')
    fig=f'<table><tr><th>Letter</th><th>Figuur</th><th>Stuks</th><th>Vel</th><th>Staat op laag</th></tr>{"".join(fg[::-1])}</table>'
    tab=[f'<table>{kop}{"".join(rij[i*k:(i+1)*k])}</table>' for i in range(3)]
    as_=[max(n for n in range(N) if any(abs(g[0]-x)+abs(g[1]-y)<.1 for g in gat[n]))+1 for x,y in ASSEN]
    top=max(f.laag*DIKTE+DIKTE+(f.H/Q-2) for f in F)
    een=f"""<h1>De fontein in lagen van karton</h1><p>Dit model bouw je als een hoogtekaart: je snijdt {N} lagen uit karton van {DIKTE:g} mm en plakt ze op elkaar. De figuren zijn losse stapeltjes van dunner karton, die je rechtop zet. De fontein wordt {nl(top/10,0)} cm hoog, op een voet van {nl(BREED/10)} bij {nl(BREED/10)} cm. P.J.H. Cuypers ontwierp hem voor de Arnhemsche Eau de Cologne Fabriek. In 1876 stond hij op de wereldtentoonstelling in Philadelphia.</p>
<p><b>Nog niet nagebouwd.</b> De computer heeft alles gestapeld en gemeten. Niemand heeft het al gesneden. Probeer daarom eerst één leeuwtje: dat zijn maar een paar stukjes.</p>"""
    twee=f"""<h2>Dit heb je nodig</h2><p>{nv} vellen papier. {dik1} stukken karton van A4-formaat, precies {DIKTE:g} mm dik, en {nv-dik1} van {DUN:g} mm. Een scherp hobbymes, een snijmat en een metalen liniaal. Een lijmstift, houtlijm, verf en {4+len(ASSEN)} satéprikkers van {2*PRIK:g} mm dik. Kinderen kunnen stapelen, plakken en verven. Het snijden is werk voor een volwassene.</p>
<h2>Zo doe je het</h2><p><b>1. Print</b> alle vellen op 100% en meet het lijntje onderaan na. <b>2. Plak</b> elk vel op karton. Onderaan staat welke dikte. <b>3. Snijd</b> langs de zwarte lijnen. Snijd eerst de kleine stukken en de gaten, daarna de grote. Prik de rode rondjes door. <b>4. Leg</b> de stukken op nummer. Bij 24a, 24b en verder hoort alles met een 24 bij dezelfde laag. <b>5. Stapel</b> van laag 1 naar boven, met de gekleurde kant omhoog. De stippellijn laat zien waar de volgende laag komt. Wit papier verdwijnt eronder.</p>
<p><b>6. Satéprikkers.</b> Steek er vier in de hoeken van de kast, door laag {HOL[0]+1} tot en met 20. Vanaf laag 21 steek je er een in elke standaard en een in de grote zuil. Die van de zuil loopt tot laag {as_[0]}, die van de standaards tot laag {min(as_[1:])}. Knip ze af waar de gaatjes ophouden. <b>7. Zuiltjes.</b> Plak de strookjes Z twee aan twee op elkaar. Je krijgt {len(zuil)} zuiltjes van {nl(h_,0)} mm hoog. Zet ze rechtop tussen de uitsteeksels van laag {VOETJES[1]+1} en laag {KAPJES[0]+1}.</p>
<p><b>8. Figuren.</b> Plak elke figuur plat op tafel in elkaar, van achter (nummer 1) naar voren. Zet hem daarna rechtop op zijn letter. Zet de ridders neer vóór je laag {F[1].vor} plakt, want de schaal rust op hun hoofd. Zet de drie wapens neer vóór je laag {F[5].vor} plakt. <b>9. Verf</b> de randen. De tabel op de volgende bladzijde zegt welke kleur. De figuren zijn goud.</p>"""
    drie=f"""<h2>Wat klopt en wat is ingevuld</h2><p>De vorm komt uit het 3D-model van dit project. De voorkant en de linkerkant daarvan volgen de foto van 1876. De achterkant en de rechterkant zijn ingevuld, want geen beeld laat ze zien. Ook de kleuren zijn deels ingevuld. Wat te dun is om te snijden, is dikker gemaakt of weggelaten. De flesjes zijn een golvende rand. De benen van de ridders zijn een blokje. De drakenkoppen, de leeuwenkopjes boven, de stang, de deurtjes en de vrouw in het wit ontbreken. Gezichten en plooien zijn op het papier gedrukt, niet uitgesneden.</p><p><b>Ander karton?</b> Pas DIKTE en DUN aan boven in scripts/karton_lagen.py en draai het script opnieuw.</p>"""
    return [[(12,10,122,89,een),(126,10,200,82,'geheel.jpg'),(12,90,72,138,'stap1.jpg'),(76,90,136,138,'stap2.jpg'),(140,90,200,138,'stap3.jpg'),(12,139,72,148,f'<p>Laag 1 tot en met {C[0]}</p>'),(76,139,136,148,f'<p>Tot en met laag {C[1]}</p>'),(140,139,200,148,'<p>Ridder A, van achter naar voren</p>'),(12,150,198,290,twee)],
            [(12,10,198,24,'<h1>Alle lagen</h1>'),(12,24,74,190,tab[0]),(76,24,138,190,tab[1]),(140,24,202,190,tab[2]),(12,191,198,232,fig),(12,234,198,293,drie)]]

def maken(cache=None):
    global N # helemaal bovenaan blijft er te weinig over om te snijden, dus die lagen vallen af
    if cache and os.path.exists(cache):z=np.load(cache);V=np.unpackbits(z['V'])[:np.prod(z['vorm'])].reshape(z['vorm']).astype(bool);K=z['K'];kl=z['kl']
    else:
        V,K,kl=plakken();kl=np.array(kl)
        if cache:np.savez_compressed(cache,V=np.packbits(V),K=K,kl=kl,vorm=V.shape)
    import time;t0=time.time();print('gesneden',flush=True);L,gat,zuil=bewerk(V);N=max(n for n in range(N) if L[n].any())+1;L,gat=L[:N],gat[:N];B,T=kleuren_(L,K,kl);F=figuren(L,kl);R=stukken(L,B,T,gat,zuil,kl,F);PL,nv=indelen(R,*A4);print(controle(L,R,PL,nv,A4),flush=True)
    RF=[];dub={}
    for f in F: # de leeuwtjes lijken zo op elkaar dat elk paar achter elkaar op het vel komt
        i=dub.get(f.tk,0)+1;dub[f.tk]=i;RF+=f.stukken('goud')
    PF,nf=indelen(RF,*A4);print('figuren',controle([],RF,PF,nf,A4),{f.tk:(sum(m.any() for m in f.m),f.laag+1,round(f.voet().sum()/Q/Q)) for f in F},flush=True);assert all(f.voet().sum()/Q/Q>8 for f in F),'een figuur heeft geen voet'
    T2=[t.copy() for t in T];nr={noem(c):i+1 for i,c in reversed(list(enumerate(kl)))} # op het beeld krijgt elk stuk boven de kast een rand in een kleur, zoals je hem verft
    for n in range(KAPJES[1]+1,N):
        lab,k=nd.label(L[n]);ds=[d for d in R if d.n==n]
        for i,d in enumerate(ds):T2[n][lab==i+1]=nr[d.rand]
    os.makedirs(WEB,exist_ok=True);C=(KAPJES[1]+2,N);bij=lambda im,m=12:im.crop((lambda b:(max(0,b[0]-m),max(0,b[1]-m),min(im.width,b[2]+m),min(im.height,b[3]+m)))(ImageChopsBox(im)))
    G=bij(schets(L,B,T2,zuil,kl,k=5.2,F=F),40);KA=bij(schets(L,B,T2,zuil,kl,k=5.2,verf=False,F=F),40);G.save(os.path.join(WEB,'geverfd.webp'),quality=88,method=6);KA.save(os.path.join(WEB,'karton.webp'),quality=88,method=6);print('beelden',G.size,KA.size,round(time.time()-t0),'s; lagen na de figuren:',F[1].vor,F[5].vor,flush=True)
    def pas(im,w,h,bg=(244,239,228)):
        q=im.copy();q.thumbnail((w,h),Image.LANCZOS);o=Image.new('RGB',(w,h),bg);o.paste(q,((w-q.width)//2,(h-q.height)//2));return o
    beeld={'geheel':pas(G,1110,1080),**{f'stap{i+1}':pas(bij(schets(L,B,T2,zuil,kl,tot=c,k=4,verf=i>0)),900,720) for i,c in enumerate(C)},'stap3':pas(waaier(F[1]),900,720)}
    AL=PL+[(d,v+nv,h,x,y) for d,v,h,x,y in PF];waaier(F[0],1500,1000).save(os.path.join(WEB,'figuur.webp'),quality=88,method=6);U=pdf(AL,nv+nf,kl,dict(beeld=beeld,tekst=tekst(L,R,AL,nv+nf,gat,zuil,C,F,RF,nv)),nv)
    for i,naam in((0,'uitleg-1'),(1,'uitleg-2'),(2,'vel-1'),(5,'vel-4'),(2+nv,'vel-figuren')):p=U[i].get_pixmap(dpi=122);Image.frombytes('RGB',(p.width,p.height),p.samples).save(os.path.join(WEB,naam+'.webp'),quality=86,method=6)
    PLa,na=indelen(R,PLAAT[0]-6,PLAAT[1]-6,2.);PLa=[(d,v,h,x+3,y+3) for d,v,h,x,y in PLa];print('platen',controle(L,R,PLa,na,PLAAT),flush=True);laser(PLa,na);PLa,na=indelen(RF,PLAAT[0]-6,PLAAT[1]-6,2.);PLa=[(d,v,h,x+3,y+3) for d,v,h,x,y in PLa];print('platen figuren',controle([],RF,PLa,na,PLAAT),flush=True);laser(PLa,na,'figuren',DUN)
def waaier(f,B=900,H=720):
    """de plakken van een figuur naast elkaar, en rechtsonder het geheel"""
    P=[];hv=np.ones((FQ,FQ),bool)
    for i,m in enumerate(f.m):
        if not m.any():continue
        g=np.kron(m,hv);b=np.full((*g.shape,3),(244,239,228),'uint8');rd=g&~nd.binary_erosion(g,iterations=2);b[g]=f.foto[g];b[rd]=(60,40,20);P.append(b[::-1])
    g=np.zeros_like(np.kron(f.m[0],hv))
    for m in f.m:g|=np.kron(m,hv)
    b=np.full((*g.shape,3),(244,239,228),'uint8');b[g]=f.foto[g];P.append(b[::-1]);kol=math.ceil(len(P)/2);h,w=P[0].shape[:2];V=np.full((h*2+20,w*kol,3),(244,239,228),'uint8')
    for i,b in enumerate(P):r_,c_=divmod(i,kol);V[r_*(h+20):r_*(h+20)+h,c_*w:c_*w+w]=b
    im=Image.fromarray(V);q=min(B/im.width,H/im.height);return im.resize((int(im.width*q),int(im.height*q)),Image.LANCZOS)
def ImageChopsBox(im):return ImageChops.difference(im,Image.new('RGB',im.size,(244,239,228))).getbbox()
if __name__=='__main__':maken(sys.argv[1] if len(sys.argv)>1 else None)
