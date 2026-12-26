"""Maakt de lasersnijversie: de fontein als bouwpakket van triplex dat je in elkaar steekt en daarna schildert.

Gebruik (vanuit de hoofdmap):
  python scripts/lasersnijden.py             alles: vellen (SVG en DXF), controle, PDF en voorbeelden
  python scripts/lasersnijden.py controle    alleen de controle

Nodig: node, en de Python-pakketten numpy, Pillow, PyMuPDF en playwright (Chromium).

Hoe het werkt
  1. Elk onderdeel is een plaatje van DIKTE mm: een omtrek met gaten, en een plek in de ruimte.
  2. De omtrek van de figuren komt uit het 3D-model, net als bij de bouwplaat.
  3. Dezelfde plaatjes worden in de computer in elkaar gezet. Zo is te meten of alles past, en zo
     ontstaat ook het beeld van de gebouwde fontein.
Heeft jouw triplex een andere dikte? Pas DIKTE aan en draai het script opnieuw.
"""
import math,os,re,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import bouwplaat as bp
from bouwplaat import kies,zij,omtrekken,vereenvoudig,oppervlak,_dil,blur,blik,scene,HOOFD,ZUIL,STANDS,KLEUR,dataurl,stijl

DIKTE=3.0                # dikte van het triplex in mm: meet het na met een schuifmaat
KERF=.15                 # breedte van de snede van de laser in mm
SPEL=.1                  # ruimte in de lengte van een gleuf; de dikte krijgt geen ruimte, want die moet klemmen
SCHAAL=15.
VEL=(600.,300.);RAND=3.5;LUCHT=3.4   # LUCHT iets ruimer dan 3 mm, want er wordt op een raster ingedeeld
t=DIKTE;s=12.8/SCHAAL    # s: van mm in het 3D-model naar mm hout
UIT=os.path.join(HOOFD,'lasersnijden');WEB=os.path.join(HOOFD,'site','beelden','lasersnijden')
Zm=lambda z:(z-8)*s+t    # hoogte in het model -> hoogte in hout; de bovenkant van de grondplaat ligt op t
ROOD,GROEN,GOUD,ZINK,DONKER,WIT=(184,64,50),(44,104,82),(214,170,76),(170,180,186),(66,66,72),(236,230,212)

# ---------- vormen ----------
def recht(u0,v0,u1,v1):return np.array([[u0,v0],[u1,v0],[u1,v1],[u0,v1]],float)
def cirkel(r,n=120,u=0,v=0):a=np.linspace(0,2*np.pi,n,endpoint=False);return np.c_[u+r*np.cos(a),v+r*np.sin(a)]
def gedraaid(P,az,c=(0,0)):a=math.radians(az);return np.asarray(P,float)@np.array([[math.cos(a),math.sin(a)],[-math.sin(a),math.cos(a)]])+c
def kruis(w,c=(0,0)):
    """gat waar twee gekruiste profielen van halve breedte w door steken"""
    a,h=w+SPEL,t/2;return np.array([[h,h],[a,h],[a,-h],[h,-h],[h,-a],[-h,-a],[-h,-h],[-a,-h],[-a,h],[-h,h],[-h,a],[h,a]][::-1],float)+c
def gleuf(c,lang,az=0):
    """gleuf van lang x t, met het midden op c; az is de draaiing"""
    return gedraaid(recht(-lang/2-SPEL,-t/2,lang/2+SPEL,t/2),az,c)
def rand_met_lippen(a,b,lippen,uit):
    """punten van a naar b; elke lip (van,tot,diep) steekt uit naar 'uit'"""
    a,b,uit=(np.array(q,float) for q in(a,b,uit));l=np.linalg.norm(b-a);e=(b-a)/l;P=[a]
    for x0,x1,d in sorted(lippen):
        for x,h in((x0,0),(x0,d),(x1,d),(x1,0)):P.append(a+e*x+uit*h)
    P.append(b);Q=[P[0]]
    for p in P[1:]:
        if np.linalg.norm(p-Q[-1])>1e-6:Q.append(p)
    return Q
_font={}
def letters(tk,h,c,az=0,spiegel=False,font='alegreya-sans-latin-700-normal.woff2'):
    """tekst als gesloten vormen; h is de hoogte van een hoofdletter in mm"""
    k=60;f=_font.setdefault((font,k),ImageFont.truetype(os.path.join(HOOFD,'site','fonts',font),k*2));H=f.getbbox('H');hh=H[3]-H[1];b=f.getbbox(tk);im=Image.new('L',(b[2]-b[0]+20,b[3]-b[1]+20));ImageDraw.Draw(im).text((10-b[0],10-b[1]),tk,font=f,fill=255);m=np.asarray(im)>127;q=h/hh;R=[]
    y0=10-b[1]+(H[1]+H[3])/2
    for P in omtrekken(m):
        if abs(oppervlak(P))<12:continue
        P=vereenvoudig(P,.8);P=P[:-1] if np.allclose(P[0],P[-1]) else P;P=np.c_[(P[:,0]-m.shape[1]/2)*q,-(P[:,1]-y0)*q]
        if spiegel:P[:,0]*=-1
        R.append(gedraaid(P,az,c))
    return R

def schoon(P):
    """dubbele punten eruit"""
    P=np.asarray(P,float);return P[np.linalg.norm(P-np.roll(P,1,0),axis=1)>1e-4]
class Deel:
    def __init__(d,nr,naam,om,gaten=(),onder=False,kleur=GOUD):
        d.nr,d.naam=nr,naam;d.om=schoon(om);d.om=d.om if oppervlak(d.om)>0 else d.om[::-1];d.gaten=[np.array(g,float) for g in gaten];d.onder=onder;d.kleur=kleur
        d.lijn=[];d.vlak=[];d.verf=[];d.pose=[];d.lip=[];d.gl=[]      # lip en gl: vakjes (veelhoeken) die straks gecontroleerd worden
    def plaats(d,o,U,V):o,U,V=(np.array(q,float) for q in(o,U,V));d.pose.append((o,U/np.linalg.norm(U),V/np.linalg.norm(V)));return d
    def ligt(d,x,y,z0,az=0):a=math.radians(az);return d.plaats((x,y,z0+t/2),(math.cos(a),math.sin(a),0),(-math.sin(a),math.cos(a),0))
    def staat(d,az,c,afst,z=0,schuif=0):
        """rechtop, gezien vanuit az, met het midden van de dikte op afst van punt c"""
        f,r,_=blik(az);return d.plaats(np.array([*c,0.])-f*afst+r*schuif+[0,0,z],r,(0,0,1))
    def nummer(d,*plek,h=.7*DIKTE,tk=None,az=0):
        for c in plek:d.vlak+=letters(tk or str(d.nr),h,c,az,d.onder)
        return d
    def g(d,P,tk=None,bij=None):
        """gleuf erbij, met het nummer van het deel dat erin komt"""
        d.gaten.append(np.array(P,float));d.gl.append(np.array(P,float))
        if tk:d.vlak+=letters(str(tk),2.6,bij,0,d.onder)
        return d

# ---------- figuren uit het 3D-model ----------
def figuur(nr,naam,M,az,box,lip,bij=(),klem=None,rand=.8,schaal=1.,diep=t,sterk=1.,gat=14.,kleur=GOUD,bodem=None):
    """omtrek van een plat figuur. box in mm model (u0,u1,v0,v1); v0 is de onderkant. lip: [(van,tot)] in mm model."""
    q=s*schaal;V=zij('laser-'+naam,M,az,box,(110,80,34));k=bp.K/q;hit=V.A[...,3]>110;p=60;ver=np.pad(hit,p);R=lambda r:max(1,round(r*k))
    iy=lambda v:round((box[3]-v)*bp.K)+p;ix=lambda u:round((u-box[0])*bp.K)+p
    for u0,u1,v0,v1 in bij:ver[max(0,iy(v1)):iy(v0),max(0,ix(u0)):ix(u1)]=1
    a=_dil(ver,R(rand));a=~_dil(~_dil(a,R(1.)),R(1.))
    if klem:a[:,:max(0,ix(klem[0]))]=0;a[:,ix(klem[1]):]=0
    y0=iy(box[2]);a[y0:]=a[y0-1]                      # onderkant recht houden bij het afronden
    a=~_dil(~a,R(t/2+.05));a=_dil(a,R(t/2+.05))        # alles wat dunner is dan de plaat verdwijnt
    a[y0:]=0;a=np.asarray(Image.fromarray((a*255).astype('uint8')).filter(ImageFilter.GaussianBlur(R(.18))))>127;a[y0:]=0
    L=[(P-p) for P in omtrekken(a)];big=max(L,key=oppervlak);uit=lambda P:np.c_[box[0]*q+P[:,0]/k,(box[3]-box[2])*q-P[:,1]/k]
    sl=lambda P,e:(lambda Q:Q[:-1] if np.allclose(Q[0],Q[-1]) else Q)(vereenvoudig(P,e*k))
    om=uit(sl(big,.06));om[np.abs(om[:,1])<.12,1]=0;gt=[uit(sl(P,.06)) for P in L if oppervlak(P)<-gat*k*k and binnen(big,P[:1])[0]]
    # lippen in de onderrand zetten
    om=om[::-1] if oppervlak(om)<0 else om;N=[];D=Deel(nr,naam,om,gt,kleur=kleur)
    for i in range(len(om)):
        a_,b_=om[i],om[(i+1)%len(om)];N.append(a_)
        if a_[1]==0 and b_[1]==0:
            sg=np.sign(b_[0]-a_[0]);lo,hi=sorted((a_[0],b_[0]))
            for l0,l1 in sorted(lip,key=lambda w:w[0]*sg):
                l0,l1=l0*q,l1*q
                if l0>lo-.01 and l1<hi+.01:
                    x0,x1=(l0,l1) if sg>0 else (l1,l0);N+=[(x0,0),(x0,-diep),(x1,-diep),(x1,0)];D.lip.append(recht(l0,-diep,l1,0))
    assert len(D.lip)==len(lip),(naam,'lip past niet op de onderrand')
    D.om=schoon(N);D.breed=[(l0*q,l1*q) for l0,l1 in lip]
    # tekening: donkere naden en kleurgrenzen van het modelbeeld worden gegraveerde lijntjes
    G=V.A[...,:3]@np.array([.3,.59,.11]);r=k*.16;d=np.clip(blur(G,r*3.2)-blur(G,r*.8),0,None)*sterk;C=V.A[...,:3];kl=sum(np.abs(blur(C[...,i],r)-blur(C[...,i],r*2.6)) for i in range(3))
    m=((d>9)|(kl>62*1.4/sterk))&hit;kern=np.pad(~_dil(~np.pad(hit,4),R(.35)),0)[4:-4,4:-4];m&=kern;m=np.asarray(Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.GaussianBlur(r*.55)))>120
    for P in omtrekken(m):
        o=oppervlak(P)
        if o>0 and (o<.35*k*k or np.ptp(P,0).max()<1.0*k):continue
        if o<0 and o>-.06*k*k:continue
        P=sl(P,.045)
        if len(P)>2:D.vlak.append(uit(P))
    return D
def binnen(P,Q):
    """liggen de punten Q in veelhoek P?"""
    P,Q=np.asarray(P,float),np.asarray(Q,float);r=np.zeros(len(Q),bool);x,y=Q[:,0],Q[:,1]
    for (x0,y0),(x1,y1) in zip(P,np.roll(P,-1,0)):
        if y0!=y1:m=(y0>y)!=(y1>y);r^=m&(x<(x1-x0)*(y-y0)/(y1-y0)+x0)
    return r

# ---------- de fontein in onderdelen ----------
def bouw():
    DD=[];W=120*s;HW=Zm(94)-t                     # halve kast; onderkant van het werkblad
    TB=Zm(94);bx=(-140*s,131*s,-146.6*s,127.6*s)   # rechts en achter iets ruimer dan het model, zodat er 3 mm hout naast de gleuven blijft
    X,Y=ZUIL[0]*s,ZUIL[1]*s;az4=(0,180,-90,90)
    nieuw=lambda *a,**k:(DD.append(Deel(*a,**k)),DD[-1])[1]
    grond=nieuw(1,'grondplaat',recht(bx[0],bx[2],bx[1],bx[3]),onder=True,kleur=DONKER).ligt(0,0,0).nummer((20,20),h=5)
    # wanden met vingers op de hoeken
    h=HW-t;n=7;fh=h/n;tw=(-60,0,60)
    def wand(nr,naam,az,voor,tekst):
        b=W if voor else W-t;d=t;lp=lambda w:[(w+u-7,w+u+7,t) for u in tw];b0=W-t
        P=rand_met_lippen((-b0,0),(b0,0),lp(b0),(0,-1))[:-1]
        def zijkant(x,sg,op):
            Q=[]
            for i in (range(n) if op else range(n-1,-1,-1)):
                e=(i%2==0)==voor;x_=sg*(W if e else W-t);a,c=(i*fh,(i+1)*fh) if op else ((i+1)*fh,i*fh);Q+=[(x_,a),(x_,c)]
            return Q
        P=[*P]+zijkant(b,1,1)+[*rand_met_lippen((b0,h),(-b0,h),lp(b0),(0,1))][1:-1]+zijkant(b,-1,0)
        Q=[]
        for p in P:
            if not Q or np.linalg.norm(np.array(p)-Q[-1])>1e-6:Q.append(np.array(p,float))
        D=nieuw(nr,naam,Q,kleur=ROOD);D.lip=[recht(u-7,v,u+7,v+t) for u in tw for v in(-t,h)];D.staat(az,(0,0),W-t/2,t).nummer(*[(u,-t/2) for u in tw])
        z=lambda v:(v-8)*s
        for v in(18.3,25.2):D.lijn.append((np.array([[-W+6,z(v)],[W-6,z(v)]]),0))
        for u in(-109,-41.5,41.5,109):D.lijn.append((np.array([[u*s,z(9.5)],[u*s,z(90)]]),0))
        for u0,u1 in((-105,-77.8),(-72.7,-45.1),(-37.8,-2.5),(2.6,37.9),(45.2,72.7),(77.9,105)):
            p=recht(u0*s,z(29),u1*s,z(75));D.lijn.append((p,1))
            if tekst:
                i=1.6;q=recht(u0*s+i,z(29)+i,u1*s-i,z(75)-i);D.lijn.append((q,1));m=(u0+u1)/2*s;lo,hi=z(29)+i,z(75)-i;w=(u1-u0)*s/2-i;D.verf.append((q,GOUD))
                
                for sg in(-1,1):
                    a=np.linspace(0,np.pi/2,20);q=.8*w                   # twee deurtjes met een grote ronding aan de kant van de naad
                    for e,k in((lo,1),(hi,-1)):D.lijn.append((np.c_[m+sg*(q-q*np.sin(a)+.5),e+k*(q-q*np.cos(a))],0))
                    D.lijn.append((np.array([[m+sg*.5,lo+q],[m+sg*.5,hi-q]]),0))
                    c=cirkel(.8,20,m+sg*1.9,(lo+hi)/2);D.lijn.append((c,1))
        if tekst:
            for c,tk,br in((-75.25,'ARNHEMSCHE',62),(0,'EAU DE COLOGNE',78),(75.25,'FABRIEK',62)):
                p=recht((c-br/2)*s,z(79.6),(c+br/2)*s,z(88.6));D.lijn.append((p,1));D.verf.append((p,GROEN));D.vlak+=letters(tk,4.3,(c*s,z(84.1)))
        return D
    wand(2,'voorwand',0,True,1);wand(3,'achterwand',180,True,0);wand(4,'linkerwand',-90,False,1);wand(5,'rechterwand',90,False,0)
    # kruis van twee schotten in de kast
    lr=W-t-.2;rl=(-75,-30,30,75)
    for nr,az,op in((6,0,1),(7,90,0)):
        lp=[(lr+u-7,lr+u+7,t) for u in rl];keep=[(lr-t/2,lr+t/2,-h/2)]
        P=rand_met_lippen((-lr,0),(lr,0),lp+(keep if not op else []),(0,-1))+rand_met_lippen((lr,h),(-lr,h),lp+(keep if op else []),(0,1))
        D=nieuw(nr,'schot '+('van links naar rechts' if op else 'van voor naar achter'),P,kleur=WIT).staat(az,(0,0),0,t).nummer((20,h/2),h=5);D.lip=[recht(u-7,v,u+7,v+t) for u in rl for v in(-t,h)]
    b=123.9*s;blad=nieuw(8,'werkblad',recht(-b,-b,b,b),onder=True,kleur=ZINK).ligt(0,0,HW).nummer((-20,20),h=5)
    for pl in(grond,blad):
        for az,nr in zip(az4,(2,3,4,5)):
            f,r,_=blik(az);c=-f[:2]*(W-t/2)
            for u in tw:q=c+r[:2]*u;pl.g(gleuf(q,14,az),nr if u else None,q+f[:2]*5)
        for az,nr in((0,6),(90,7)):
            r=blik(az)[1][:2]
            for u in rl:q=r*u;pl.g(gleuf(q,14,az),nr if u==30 else None,q+np.array([-r[1],r[0]])*5)
    # rijen flessen langs de rand van het werkblad
    def flessen(nr,naam,n,pit,hoog,lippen,nek=3.1,kop=None,kleur=WIT,soort=0):
        """strook met n flessen: de buiken zitten aan elkaar, de halzen zijn los"""
        L=n*pit;P=[];sch=hoog*(.55 if soort%2==0 else .62)
        P+=rand_met_lippen((-L/2,0),(L/2,0),[(L/2+a,L/2+c,t) for a,c in lippen],(0,-1))
        for i in range(n-1,-1,-1):
            c=-L/2+(i+.5)*pit;w=nek/2;x=pit/2;P+=[(c+x,sch),(c+w,sch+(x-w)*(1.2 if soort%2==0 else .5)),(c+w,hoog),(c-w,hoog),(c-w,sch+(x-w)*(1.2 if soort%2==0 else .5)),(c-x,sch)]
        Q=[]
        for p in P:
            if not Q or np.linalg.norm(np.array(p)-Q[-1])>1e-6:Q.append(np.array(p,float))
        D=nieuw(nr,naam,Q,kleur=kleur);D.lip=[recht(a,-t,c,0) for a,c in lippen]
        for i in range(n):
            c=-L/2+(i+.5)*pit;x=pit/2
            if i:D.lijn.append((np.array([[c-x,.4],[c-x,sch-.3]]),0))
            e=recht(c-x+1.1,sch*.22,c+x-1.1,sch*.72);D.lijn.append((e,1));D.verf.append((e,GROEN));D.lijn.append((np.array([[c-nek/2,hoog-1.6],[c+nek/2,hoog-1.6]]),0));D.verf.append((recht(c-nek/2,hoog-1.6,c+nek/2,hoog),ROOD))
        return D
    fd=94.5
    for nr,nm,az,n in((9,'flessen voor',0,27),(10,'flessen achter',180,27),(11,'flessen links',-90,26),(12,'flessen rechts',90,26)):
        pit=192/27 if n==27 else 184/26;lu=(-80,-27,27,80) if nr!=10 else (-80,-27,27,80)
        D=flessen(nr,nm,n,pit,16.8,[(u-6,u+6) for u in lu],soort=nr%2).staat(az,(0,0),fd,TB).nummer(*[(u,-t/2) for u in lu]);f,r,_=blik(az)
        for u in lu:q=-f[:2]*fd+r[:2]*u;blad.g(gleuf(q,12,az),nr if abs(u)==27 else None,q+f[:2]*4)
    # profielen: twee dezelfde vormen die kruislings in elkaar schuiven
    def profiel(nr,naam,tr,voetlip,topw,z0,ztop,mid,op,vdiep,kleur=ZINK):
        """tr: [(hoogte tot waar, halve breedte)], van onder naar boven steeds smaller, zodat de schijven er van boven op zakken"""
        Rr=[];zz=z0
        for z,w in tr:Rr+=[(w,zz),(w,z)];zz=z
        if topw:Rr+=[(topw,zz),(topw,ztop)]
        H=ztop-z0;on=[(a-t,b-t) for a,b in voetlip]
        O=[(t/2,z0),(t/2,mid)] if not op else [];O_=[(-t/2,mid),(-t/2,z0)] if not op else []
        rb=[q for a,b in voetlip for q in((a,z0),(a,z0-vdiep),(b,z0-vdiep),(b,z0))]
        R_=O[::-1]+rb+Rr if not op else rb+Rr
        L_=[(-x,y) for x,y in Rr[::-1]]+[(-x,y) for x,y in rb[::-1]]+(O_[::-1] if not op else [])
        T=[(t/2,ztop),(t/2,mid),(-t/2,mid),(-t/2,ztop)] if op else []
        P=R_+T+L_ if op else R_+L_
        D=nieuw(nr,naam,P,kleur=kleur);D.lip=[recht(sg*a if sg>0 else -b,z0-vdiep,b if sg>0 else -a,z0) for a,b in voetlip for sg in(1,-1)];return D
    def schijf(nr,naam,r,w,kleur=ZINK,gat=None):
        D=nieuw(nr,naam,cirkel(r),[gat] if gat is not None else [],onder=True,kleur=kleur)
        if w:D.g(kruis(w))
        return D
    # drie standaards
    st=[(a*s,b_*s) for a,b_ in STANDS.values()];z1,z2,z3=Zm(118),Zm(138),Zm(154.6);zk=Zm(182)
    for nr,op in((13,1),(14,0)):
        D=profiel(nr,'profiel van een standaard '+('A' if op else 'B'),[(z1-t,16),(z2-t,12.5),(z3-t,10),(zk-4*t,8)],[(6.5,13.5)],6.2,TB,zk-t,110.,op,t,ROOD).nummer((10,TB-t/2),(-10,TB-t/2))
        for c in st:D.staat(0 if op else 90,c,0)
        for c in st:
            for sg in(1,-1):q=np.array(c)+blik(0 if op else 90)[1][:2]*10*sg;blad.g(gleuf(q,7,0 if op else 90),nr if sg>0 else None,q+blik(0 if op else 90)[1][:2]*7)
    zes=range(0,360,60);A1,A2=29.,26.
    for nr,nm,r,w,z,A,fn in((15,'onderste schijf',46*s,12.5,z1,A1,18),(16,'middelste schijf',43.2*s,10,z2,A2,19),(17,'bovenste schijf',40.2*s,8,z3,None,0)):
        D=schijf(nr,nm+' van een standaard',r,w,ZINK).nummer((9.5,9.5),h=3)
        for c in st:D.ligt(*c,z-t)
        if A:
            for a in zes:D.g(gleuf(-blik(a+15)[0][:2]*A,11,a+15))
    for nr,nm,A,z,hg,nn,pit in((18,'flessen onderste rij',A1,z1,z2-t-z1-.1,5,6.2),(19,'flessen bovenste rij',A2,z2,z3-t-z2-.1,4,7.)):
        D=flessen(nr,nm,nn,pit,hg,[(-5.5,5.5)],soort=nr%2).nummer((0,-t/2))
        for c in st:
            for a in zes:D.staat(a+15,c,A,z)
    rk=lambda z:np.interp(z,(154.6,167.4,182),(8,24,31))*s
    for i in range(4):
        z=zk-(4-i)*t;zm=(z+t/2-t)/s+8;r=rk(zm)+(0,.3,.6,1)[i]
        if i<3:D=schijf(20+i,f'kom van een standaard, laag {i+1}',r,6.2,GROEN if i else GOUD).nummer((r*.55,r*.3) if i else (6.5,6.5),h=2.6)
        else:D=schijf(23,'rand van een kom',r,0,GOUD,cirkel(r-4.6,90)[::-1]).nummer((0,r-2.3),h=2.2)
        for c in st:D.ligt(*c,z)
    # de middenzuil
    z4,z5,z6,z7,z8,z9=Zm(126),Zm(233),Zm(284.6),Zm(309),Zm(328),Zm(347);nl=6;zb=z5-nl*t;zr=z7-7*t;zd=z7+5*t;v0=TB+t;ztop=z9-t;az2=((24,1,0),(25,0,90))
    for nr,op,az in az2:
        D=profiel(nr,'profiel van de zuil '+('A' if op else 'B'),[(z4-t,27.5),(zb,17.5),(zr,15),(ztop-t,12.5)],[(12,23)],9,v0,ztop,182.,op,2*t).nummer((17.5,v0-t),(-17.5,v0-t),h=3).staat(az,(X,Y),0)
        for sg in(1,-1):q=np.array((X,Y))+blik(az)[1][:2]*17.5*sg;blad.g(gleuf(q,11,az),nr if sg>0 else None,q+np.array([4.5,4.5]))
    D=schijf(26,'onderste schijf van de trommel',28.6,0,ZINK).ligt(X,Y,TB).nummer((0,4),h=3)
    for az in(0,90):
        for sg in(1,-1):D.g(gleuf(blik(az)[1][:2]*17.5*sg,11,az))
    kr=schijf(28,'bovenste schijf van de trommel',36.8*s,17.5,GROEN).ligt(X,Y,z4-t).nummer((21,10.5),h=2.6)
    hr=z4-t-v0;P=rand_met_lippen((7,0),(27,0),[(3.5,10.5,t)],(0,-1))+rand_met_lippen((27,hr),(7,hr),[(9.5,16.5,t)],(0,1));R=nieuw(27,'schotje in de trommel',P,kleur=ZINK).nummer((14,-t/2));R.lip=[recht(10.5,-t,17.5,0),recht(10.5,hr,17.5,hr+t)]
    for a in(45,135,225,315):
        R.staat(a,(X,Y),0,v0)
        for q in(D,kr):q.g(gleuf(blik(a)[1][:2]*14,7,a))
    # vier ridders
    for nr,key,nm in((29,'1','ridder schuin voor'),(30,'2','ridder voor'),(31,'3','ridder links'),(32,'4','ridder achter')):
        m=next(q for q in scene(lambda n:n=='ridder_'+key));v=np.array(m['m'])[:2,3]-ZUIL;az=math.degrees(math.atan2(v[0],-v[1]));r=blik(az)[1][:2];nn=-blik(az)[0][:2];uu=float(np.array(ZUIL)@r)
        def deel(C):w=C[:,:2]-np.array(ZUIL);return ((w@nn)>31)&(np.abs(w@r)<17)
        M=kies('ridder_'+key)+kies('ridderbasis(_blad)?$',deel);M=[dict(q,V=q['V']-[*(uu*r),0]) for q in M]
        F=figuur(nr,nm,M,az,(-20,20,126,216),[(-7.5,7.5)],bij=[(-9,9,126,128)],schaal=.91).nummer((0,-t/2)).staat(az,(X,Y),25.6,z4);DD.append(F);w=F.breed[0];kr.g(gleuf(nn*25.6,w[1]-w[0],az),nr,nn*25.6*.0+r*0+nn*21.2 if 0 else None) if 0 else kr.g(gleuf(nn*25.6,w[1]-w[0],az));F.az=az
    # leeuwenschaal in lagen
    rs=lambda z:np.interp(z,(208,216.4,233),(28,48.6,58.6))*s
    for i in range(nl):
        z=zb+i*t;zm=(z+t/2-t)/s+8;r=rs(zm);D=schijf(33+i,f'leeuwenschaal, laag {i+1}',r if i<nl-1 else 59*s,15,GROEN if i<nl-1 else GOUD).ligt(X,Y,z).nummer((11,11),h=3.4)
    top=D
    for nr,k,nm,az in((39,'nl','wapen van Nederland',-45),(40,'keulen','wapen van Keulen',195),(41,'vs','wapen van de Verenigde Staten',75)):
        r=blik(az)[1][:2];nn=-blik(az)[0][:2];uu=float(np.array(ZUIL)@r);M=[dict(q,V=q['V']-[*(uu*r),0]) for q in kies('wapen_'+k)]
        F=figuur(nr,nm,M,az,(-31,31,233,291),[(-15,15)],schaal=.92,gat=90,bij=[(-20,20,233,236)]).nummer((0,-t/2)).staat(az,(X,Y),31,z5);DD.append(F);w=F.breed[0];top.g(gleuf(nn*31,w[1]-w[0],az))
    for nr,k,az in((42,'1',45),(43,'2',0),(44,'3',90)):
        D0=np.array({'1':(-.7071,-.7071),'2':(-1,0),'3':(0,-1)}[k]);r=blik(az)[1][:2];sg=1 if D0@r>0 else -1;uu=float(np.array(ZUIL)@r);lo,hi=sorted((sg*42,sg*61));c=sg*49.5
        M=[dict(q,V=q['V']-[*(uu*r),0]) for q in kies('drakenkop_'+k)]
        F=figuur(nr,'dierenkop '+k,M,az,(lo,hi,232.8,250),[(c-4.6,c+4.6)],bij=[(c-6,c+6,232.8,237)],rand=.9).nummer((c*s,-t/2)).staat(az,(X,Y),0,z5);DD.append(F);top.g(gleuf(r*c*s,9.2*s,az))
    # reservoir en deksel in lagen
    rr=lambda z:np.interp(z,(284.6,292,309,309.01,328),(27,45.5,55.6,55.6,19))*s
    for i in range(12):
        z=zr+i*t;zm=(z+t/2-t)/s+8;D=schijf(45+i,(f'reservoir, laag {i+1}' if i<7 else f'deksel, laag {i-6}'),rr(zm),12.5,(GOUD if i==5 else GROEN) if i<7 else ZINK).ligt(X,Y,z).nummer((8,8),h=3)
    schijf(57,'plateau, onderste laag',19*s,9).ligt(X,Y,ztop-t).nummer((7.5,7.5),h=2.6)
    P2=schijf(58,'plateau, bovenste laag',20*s,0).ligt(X,Y,ztop).nummer((-6,-6),h=2.6)
    az=-45;r=blik(az)[1][:2];uu=float(np.array(ZUIL)@r);M=[dict(q,V=q['V']-[*(uu*r),0]) for q in kies('maagd')]
    F=figuur(59,'vergulde vrouw met spons',M,az,(-18,18,347,446),[(-8,8)],bij=[(-9.5,9.5,347,350)],sterk=1.1).nummer((0,-t/2)).staat(az,(X,Y),0,z9);DD.append(F);P2.g(gleuf((0,0),16*s,az))
    # zuiltjes met leeuwen en reling
    dv,dl=139*s,132*s
    for nr,q,nm,az,dist in((60,'v','zuiltjes, leeuwen en reling voor',0,dv),(61,'l','zuiltjes, leeuwen en reling links',-90,dl)):
        cs=(-118,-38,42,122) if q=='v' else (-117.9,-37.3,42,121.3);kl=(-(dl-t/2-.05)/s,200) if q=='v' else (-200,(dv+t/2)/s);b=(-133,131,8,120) if q=='v' else (-127,143,8,120)
        bij=[(kl[0]-3 if q=='v' else cs[0],cs[-1] if q=='v' else kl[1]+3,108.8,113)]+[(c-5.4,c+5.4,8,25) for c in cs]+[(c-4,c+4,24,88) for c in cs]
        M=kies(f'(zuil_rood|zuil_goud|leeuw)_{q}\\d$|stang_{q}$');F=figuur(nr,nm,M,az,b,[(c-5,c+5) for c in cs],bij=bij,klem=kl,rand=.45,sterk=.9,kleur=ROOD);F.nummer(*[(c*s,-t/2) for c in cs]).staat(az,(0,0),dist,t);DD.append(F);F.verf.append((recht(b[0]*s,(80-8)*s,b[1]*s,113*s),GOUD))
        f,r_,_=blik(az)
        for c in cs:q_=-f[:2]*dist+r_[:2]*c*s;grond.g(gleuf(q_,10*s,az),nr if c==cs[1] else None,q_+f[:2]*4.6)
    # pasproef: niet nodig voor de fontein
    k=[2.7,2.8,2.9,3.0,3.1,3.2,3.3];k=[q-3+t for q in k];x=5.;P=[(0,0),(7*10+5,0),(7*10+5,20)];gg=[]
    for i,w in list(enumerate(k))[::-1]:c=7.5+i*10;P+=[(c+w/2,20),(c+w/2,10),(c-w/2,10),(c-w/2,20)]
    P+=[(0,20)];D=nieuw('P1','pasproef: kam',P,kleur=WIT)
    for i,w in enumerate(k):D.vlak+=letters(f'{w:.1f}'.replace('.',','),2.6,(7.5+i*10,5))
    D=nieuw('P2','pasproef: plaatje',recht(0,0,25,18),kleur=WIT);D.vlak+=letters('PAS',4,(12.5,9))
    return sorted(DD,key=lambda D:D.nr if isinstance(D.nr,int) else 99)

# ---------- vellen indelen ----------
def tekenvlak(D):
    """het deel zoals het op het vel ligt: de kant die gegraveerd wordt boven, y naar beneden"""
    f=(lambda P:np.c_[-np.asarray(P)[:,0],-np.asarray(P)[:,1]]) if D.onder else (lambda P:np.c_[np.asarray(P)[:,0],-np.asarray(P)[:,1]])
    return f
def verschuif(P,d,gat=False):
    """verplaats de rand d naar buiten (gat: naar binnen), zodat het hout na het snijden de juiste maat heeft"""
    P=np.asarray(P,float);sg=np.sign(oppervlak(P))*(-1 if gat else 1);a=np.roll(P,1,0);b=np.roll(P,-1,0);e0=P-a;e1=b-P;e0/=np.linalg.norm(e0,axis=1)[:,None];e1/=np.linalg.norm(e1,axis=1)[:,None]
    n0=np.c_[e0[:,1],-e0[:,0]]*sg;n1=np.c_[e1[:,1],-e1[:,0]]*sg;m=n0+n1;q=np.clip((m*m).sum(1)/2,.35,None);return P+m/q[:,None]*d
Q=2.
def vulmasker(polys,W,H,q,gaten=()):
    im=Image.new('1',(W,H));d=ImageDraw.Draw(im)
    for P in polys:d.polygon([tuple(p) for p in np.asarray(P)*q],fill=1,outline=1)
    for P in gaten:d.polygon([tuple(p) for p in np.asarray(P)*q],fill=0)
    return np.asarray(im)
def indelen(DD):
    """eigen indeler: grootste deel eerst, telkens de plek die het dichtst bij linksonder ligt; kleine delen mogen in een gat"""
    W,H=int(VEL[0]*Q),int(VEL[1]*Q);st=[(D,i) for D in DD for i in range(max(1,len(D.pose)))];st.sort(key=lambda x:(x[0].nr not in('P1','P2'),-np.prod(np.ptp(x[0].om,0))))
    vellen=[];r=int(math.ceil(LUCHT/2*Q));cache={}
    def vorm(D,h):
        if (D.nr,h) not in cache:
            f=tekenvlak(D);P=bp.draai(f(D.om),h);o=P.min(0);pad=r+2;P=P-o+pad/Q;G=[bp.draai(f(g),h)-o+pad/Q for g in D.gaten if abs(oppervlak(g))>250];w,h_=np.ceil(np.ptp(P,0)*Q).astype(int)+2*pad
            m=vulmasker([P],w,h_,Q,[verschuif(g,.3,True) for g in G]);cache[D.nr,h]=(_dil(m,r),o,pad)
        return cache[D.nr,h]
    uit=[]
    for D,i in st:
        klaar=False
        for v in range(len(vellen)+1):
            if v==len(vellen):
                b=np.zeros((H,W),bool);vellen.append([b,None])
            bez=vellen[v][0]
            if vellen[v][1] is None:vellen[v][1]=np.fft.rfft2(bez.astype(np.float32),(H*2,W*2))
            best=None
            for h in((0,1) if np.ptp(D.om,0).max()>60 or len(D.om)<8 else (0,)):
                m,o,pad=vorm(D,h);mh,mw=m.shape;rnd_=int(RAND*Q)-pad+0
                if mh-2*pad>H-2*RAND*Q or mw-2*pad>W-2*RAND*Q:continue
                F=np.fft.irfft2(vellen[v][1]*np.conj(np.fft.rfft2(m.astype(np.float32),(H*2,W*2))),(H*2,W*2))
                # plekken met een negatieve start (de ruimte om het deel mag buiten het vel vallen) zitten achteraan door de omslag
                ys=np.arange(rnd_,H-RAND*Q-mh+pad+1).astype(int);xs=np.arange(rnd_,W-RAND*Q-mw+pad+1).astype(int);V=F[np.ix_(ys%(2*H),xs%(2*W))]<.5
                if V.any():
                    yy,xx=np.nonzero(V);sc=(xx+mw)*1.+(yy+mh)*.02 ;j=int(sc.argmin());k=(sc[j],h,xs[xx[j]],ys[yy[j]])
                    if best is None or k[0]<best[0]:best=k
            if best:
                _,h,x,y=best;m,o,pad=vorm(D,h);y0,x0=max(y,0),max(x,0);y1,x1=min(y+m.shape[0],H),min(x+m.shape[1],W);bez[y0:y1,x0:x1]|=m[y0-y:y1-y,x0-x:x1-x];vellen[v][1]=None
                uit.append((D,v,h,np.array([x+pad,y+pad])/Q-o));klaar=True;break
        assert klaar,D.naam
    return uit,len(vellen)
def op_vel(D,h,o):f=tekenvlak(D);return lambda P:bp.draai(f(P),h)+o

# ---------- bestanden ----------
pad=lambda P,z=True:'M'+'L'.join(f'{x:.3f} {y:.3f}' for x,y in P)+('Z' if z else '')
def lagen(PL,v):
    """alles op vel v: graveervlakken, graveerlijnen en sneden (binnenste eerst)"""
    A,B,C=[],[],[]
    for D,w,h,o in PL:
        if w!=v:continue
        f=op_vel(D,h,o)
        if D.vlak:A.append([f(P) for P in D.vlak])
        B+=[(f(P),z) for P,z in D.lijn];C.append((abs(oppervlak(D.om)),verschuif(f(D.om),KERF/2)));C+=[(abs(oppervlak(g)),verschuif(f(g),KERF/2,True)) for g in D.gaten]
    return A,B,[P for _,P in sorted(C,key=lambda q:q[0])]
def svg(PL,v,dik=.1,kaal=False):
    A,B,C=lagen(PL,v);st='fill="none" stroke-width="%g"'%dik
    s_=f'<svg xmlns="http://www.w3.org/2000/svg" width="{VEL[0]:g}mm" height="{VEL[1]:g}mm" viewBox="0 0 {VEL[0]:g} {VEL[1]:g}">'+('' if kaal else f'<title>Arnhemsche Eau de Cologne-fontein, lasersnijden, vel {v+1}</title><desc>Zwart: vlak graveren. Blauw: lijn graveren. Rood: snijden, binnenste vormen eerst. Triplex {DIKTE:g} mm, snede {KERF:g} mm is verrekend.</desc>')
    s_+=f'\n<g id="graveren-vlak" fill="#000000" fill-rule="evenodd" stroke="none">\n'+'\n'.join('<path d="'+''.join(pad(P) for P in a)+'"/>' for a in A)+'\n</g>\n'
    s_+=f'<g id="graveren-lijn" {st} stroke="#0000ff">\n'+'\n'.join(f'<path d="{pad(P,z)}"/>' for P,z in B)+'\n</g>\n'+f'<g id="snijden" {st} stroke="#ff0000">\n'+'\n'.join(f'<path d="{pad(P)}"/>' for P in C)+'\n</g>\n</svg>\n';return s_
def dxf(PL,v):
    """DXF R12 in mm, y naar boven"""
    A,B,C=lagen(PL,v);R=['0','SECTION','2','HEADER','9','$ACADVER','1','AC1009','9','$INSUNITS','70','4','9','$EXTMIN','10','0','20','0','9','$EXTMAX','10',f'{VEL[0]:g}','20',f'{VEL[1]:g}','0','ENDSEC','0','SECTION','2','TABLES','0','TABLE','2','LAYER','70','3']
    for n,c in(('GRAVEREN_VLAK',7),('GRAVEREN_LIJN',5),('SNIJDEN',1)):R+=['0','LAYER','2',n,'70','0','62',str(c),'6','CONTINUOUS']
    R+=['0','ENDTAB','0','ENDSEC','0','SECTION','2','ENTITIES']
    def pl(P,laag,z):
        R.extend(['0','POLYLINE','8',laag,'66','1','70','1' if z else '0'])
        for x,y in P:R.extend(['0','VERTEX','8',laag,'10',f'{x:.4f}','20',f'{VEL[1]-y:.4f}'])
        R.extend(['0','SEQEND'])
    for a in A:
        for P in a:pl(P,'GRAVEREN_VLAK',1)
    for P,z in B:pl(P,'GRAVEREN_LIJN',z)
    for P in C:pl(P,'SNIJDEN',1)
    return '\n'.join(R+['0','ENDSEC','0','EOF'])+'\n'

# ---------- controle ----------
class Raster:
    """hout of geen hout, op 0,1 mm"""
    q=10.
    def __init__(r,D):
        r.o=D.om.min(0)-1;w,h=(np.ptp(D.om,0)+2)*r.q;r.m=vulmasker([D.om-r.o],int(w)+1,int(h)+1,r.q,[g-r.o for g in D.gaten]);r.vol=vulmasker([D.om-r.o],int(w)+1,int(h)+1,r.q)
        er=lambda m,n:np.asarray(Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.MinFilter(2*n+1)))>0
        r.krap=er(r.m,2);r.ruim=np.asarray(Image.fromarray((r.m*255).astype('uint8')).filter(ImageFilter.MaxFilter(5)))>0
    def in_(r,P,m):i=np.floor((P-r.o)*r.q).astype(int);k=(i>=0).all(1)&(i[:,0]<m.shape[1])&(i[:,1]<m.shape[0]);u=np.zeros(len(P),bool);u[k]=m[i[k,1],i[k,0]];return u
def vulling(P,st=.5):
    lo,hi=P.min(0),P.max(0);G=np.stack(np.meshgrid(np.arange(lo[0]+.25,hi[0],st),np.arange(lo[1]+.25,hi[1],st)),-1).reshape(-1,2);return G[binnen(P,G)]
def controle(DD,PL,nv):
    R={};RA={D.nr:Raster(D) for D in DD};IN=[(D,i,*p,np.cross(p[1],p[2])) for D in DD for i,p in enumerate(D.pose)]
    ruimte=lambda o,U,V,P,w:o+P[:,:1]*U+P[:,1:]*V+w*np.cross(U,V)
    box=[]
    for D,i,o,U,V,N in IN:c=np.concatenate([ruimte(o,U,V,D.om,w) for w in(-t/2,t/2)]);box.append((c.min(0),c.max(0)))
    alles=np.array([b[0] for b in box]).min(0),np.array([b[1] for b in box]).max(0)
    def raakt(X,wie,welk):
        """voor elk punt X: zit het in hout van een ander deel? welk: 'krap' (ruim binnen het hout) of 'ruim'"""
        u=np.zeros(len(X),bool);lo,hi=X.min(0),X.max(0)
        for j,(D,i,o,U,V,N) in enumerate(IN):
            if j==wie or (box[j][0]>hi).any() or (box[j][1]<lo).any():continue
            d=X-o;m=np.abs(d@N)<t/2-(.03 if welk=='krap' else -.03);k=np.nonzero(m)[0]
            if len(k):u[k]|=RA[D.nr].in_(np.c_[d[k]@U,d[k]@V],getattr(RA[D.nr],welk))
        return u
    # 1 botsingen
    bots=[];VP={D.nr:vulling(D.om) for D in DD}
    for a,(D,i,o,U,V,N) in enumerate(IN):
        P=VP[D.nr];P=P[RA[D.nr].in_(P,RA[D.nr].krap)];n=0
        for w in(-t/2+.05,-t/4,0,t/4,t/2-.05):n+=int(raakt(ruimte(o,U,V,P,w),a,'krap').sum())
        if n:bots.append((D.nr,i,n))
    R['delen die elkaar raken buiten de verbindingen']=len(bots);R['welke']=bots[:12]
    # 2 elke lip zit in een gleuf, elke gleuf is gevuld
    mis=[];nl_=0;laagst=1.;mg=[];ng=0;lg=1.
    gaten=[]                                        # alle gleuven in de ruimte
    for b,(D,i,o,U,V,N) in enumerate(IN):
        for g in D.gl:gaten.append((b,o,U,V,N,g))
    for a,(D,i,o,U,V,N) in enumerate(IN):
        for L in D.lip:
            nl_+=1;P=vulling(L,.4);X=np.concatenate([ruimte(o,U,V,P,w) for w in(-t/2+.1,0,t/2-.1)]);vol=np.zeros(len(X),bool)
            for b,o2,U2,V2,N2,g in gaten:
                if b==a:continue
                d=X-o2;k=np.nonzero(np.abs(d@N2)<t/2+.01)[0]
                if len(k):vol[k]|=binnen(g,np.c_[d[k]@U2,d[k]@V2])
            f=vol.mean();laagst=min(laagst,f)
            if f<.98:mis.append((D.nr,i,round(float(f),2)))
    for b,o,U,V,N,g in gaten:
        ng+=1;P=vulling(g,.4);X=np.concatenate([ruimte(o,U,V,P,w) for w in(-t/2+.2,0,t/2-.2)]);f=raakt(X,b,'ruim').mean();lg=min(lg,f)
        if f<.9:mg.append((IN[b][0].nr,np.round(g.mean(0),1).tolist(),round(float(f),2)))
    R['lippen gecontroleerd']=nl_;R['laagste deel van een lip dat in een gleuf zit']=round(float(laagst),3);R['lippen zonder gleuf']=mis
    R['gleuven gecontroleerd']=ng;R['minst gevulde gleuf']=round(float(lg),3);R['gleuven die niet gevuld zijn']=mg
    # 3 vingers op de hoeken
    W_=120*s;h=Zm(94)-t;hk=[]
    for sx in(-1,1):
        for sy in(-1,1):
            G=np.stack(np.meshgrid(np.arange(W_-t+.3,W_,.6)*sx,np.arange(W_-t+.3,W_,.6)*sy,np.arange(t+.3,h,.5)),-1).reshape(-1,3);hk.append(raakt(G,-1,'ruim').mean())
    R['hoeken van de kast gevuld (laagste)']=round(float(min(hk)),3)
    # 4 gesloten vormen, dikte van het hout, gravure op het hout
    fout=[];dun=[];gr=[]
    for D in DD:
        for P in [D.om,*D.gaten]:
            if len(P)<3 or not np.isfinite(P).all() or (np.linalg.norm(P-np.roll(P,-1,0),axis=1)<1e-6).any() or kruist(P):fout.append(D.nr)
        r=RA[D.nr];q=r.q;m=np.pad(r.m,25);n=lambda r_:int(r_*q);op=_dil(~_dil(~m,n(1.42)),n(1.42));rest=m&~op;k=~_dil(~rest,3)
        if k.sum()>20:y,x=np.nonzero(k);dun.append((D.nr,int(k.sum()),((np.array([x[0],y[0]])-25)/q+r.o).round(1).tolist()))
        for P in D.vlak+[p for p,z in D.lijn]:
            if not r.in_(np.asarray(P),r.m).all():gr.append(D.nr);break
    brug=(99.,0)
    for D in DD:                                    # hout tussen gaten onderling en tussen gat en rand
        C=[bp.fijn(np.r_[g,g[:1]],.3) for g in [D.om,*D.gaten]]
        for i in range(1,len(C)):
            for j in range(i):
                lo,hi=C[i].min(0)-5,C[i].max(0)+5;b=C[j][((C[j]>=lo)&(C[j]<=hi)).all(1)]
                if len(b):brug=min(brug,(float(np.sqrt(((C[i][:,None]-b[None])**2).sum(-1)).min()),D.nr))
    R['smalste hout naast of tussen gaten (mm, deel)']=(round(brug[0],2),brug[1])
    R['vormen die open zijn of zichzelf kruisen']=fout;R['stukjes hout dunner dan 3 mm (groter dan 0,2 mm2)']=dun;R['gravure die naast het hout valt']=gr
    # 5 afstanden op het vel, langs de sneden
    kl=9.;rnd_=9.;ov=0
    for v in range(nv):
        E=[]
        for D,w,h_,o in PL:
            if w==v:
                f=op_vel(D,h_,o);C=[verschuif(f(D.om),KERF/2)]+[verschuif(f(g),KERF/2,True) for g in D.gaten];E.append((C,np.concatenate([bp.fijn(np.r_[c,c[:1]],.4) for c in C])));rnd_=min(rnd_,E[-1][1].min(),VEL[0]-E[-1][1][:,0].max(),VEL[1]-E[-1][1][:,1].max())
        for i in range(len(E)):
            for j in range(i):
                a,b=E[i][1],E[j][1];lo=np.maximum(a.min(0),b.min(0))-6;hi=np.minimum(a.max(0),b.max(0))+6
                if (lo>hi).any():continue
                a=a[((a>=lo)&(a<=hi)).all(1)];b=b[((b>=lo)&(b<=hi)).all(1)]
                if not len(a) or not len(b):continue
                for k in range(0,len(a),500):kl=min(kl,float(np.sqrt(((a[k:k+500,None]-b[None])**2).sum(-1)).min()))
                for g,h2 in((i,j),(j,i)):
                    P=E[g][1][::7];q=binnen(E[h2][0][0],P)
                    for u in E[h2][0][1:]:q&=~binnen(u,P)
                    ov+=int(q.sum())
    R['kleinste afstand tussen twee sneden van verschillende delen (mm)']=round(kl,2);R['kleinste afstand tot de rand van het vel (mm)']=round(float(rnd_),2);R['punten die over een ander deel vallen']=ov
    m=alles[1]-alles[0];R['maat gebouwd (mm)']=[round(float(x),1) for x in m];R['aantal delen']=len(IN);R['aantal verschillende delen']=len({D.nr for D,*_ in IN});R['aantal vellen']=nv;return R
def kruist(P):
    """snijdt een gesloten vorm zichzelf?"""
    A=np.asarray(P,float);B=np.roll(A,-1,0);n=len(A)
    if n>1500:return False
    kr=lambda p,q,r:(q[...,0]-p[...,0])*(r[...,1]-p[...,1])-(q[...,1]-p[...,1])*(r[...,0]-p[...,0])
    a,b,c,d=A[:,None],B[:,None],A[None],B[None];m=(kr(a,b,c)*kr(a,b,d)<-1e-9)&(kr(c,d,a)*kr(c,d,b)<-1e-9);i=np.arange(n);m[i,i]=m[i,(i+1)%n]=m[(i+1)%n,i]=False;return bool(m.any())

# ---------- beeld ----------
KT=9.                    # beeldpunten per mm in de textuur
def textuur(D,verf=False,leeg=False):
    o=D.om.min(0)-2;w,h=((np.ptp(D.om,0)+4)*KT).astype(int)+1;rs=np.random.default_rng(abs(hash(str(D.nr)))%999 if 0 else sum(map(ord,str(D.nr)))*7)
    x=np.arange(w)/KT;y=np.arange(h)/KT;ner=np.asarray(Image.fromarray((rs.normal(0,1,(max(4,int(h/KT*2.2)),max(4,int(w/KT/14))))*40+128).clip(0,255).astype('uint8')).resize((w,h),Image.BICUBIC)).astype(float)-128
    C=np.array((222,190,146),float)+ner[...,None]*np.array([.20,.22,.24]);px=lambda P:[tuple(p) for p in (np.asarray(P)-o)*KT]
    if verf:C=C*.12+np.array(D.kleur,float)*.88
    im=Image.fromarray(C.clip(0,255).astype('uint8'));d=ImageDraw.Draw(im)
    if verf:
        for P,k in D.verf:d.polygon(px(P),fill=k)
    br=(96,58,32) if not verf else (46,34,26)
    if D.vlak and not leeg:
        m=np.zeros((h,w),bool)
        for P in D.vlak:q=Image.new('1',(w,h));ImageDraw.Draw(q).polygon(px(P),fill=1);m^=np.asarray(q)
        a=np.asarray(im).copy();a[m]=br if not (verf and D.nr in(2,4)) else GOUD;im=Image.fromarray(a);d=ImageDraw.Draw(im)
    for P,z in D.lijn if not leeg else []:p=px(P);d.line(p+p[:1] if z else p,fill=br,width=3)
    d.rectangle((0,0,12,12),fill=(150,104,62) if not verf else tuple(int(c*.8) for c in D.kleur));return im
def beeldvlakken(DD,alleen=None,schuif=None):
    A=[]
    for k,D in enumerate(DD):
        if alleen and D.nr not in alleen:continue
        o2=D.om.min(0)-2;B=recht(*(D.om.min(0)-.5),*(D.om.max(0)+.5));UV=(B-o2)*KT;E=np.full((3,2),6.)
        for i,(o,U,V) in enumerate(D.pose):
            if alleen and isinstance(alleen,dict) and alleen[D.nr] is not None and i not in alleen[D.nr]:continue
            N=np.cross(U,V);o=o+np.array((schuif or {}).get(D.nr,(0,0,0)),float)
            for sg in(1,-1):
                P=o+B[:,:1]*U+B[:,1:]*V+sg*t/2*N
                for f in((0,1,2),(0,2,3)):A.append((P[list(f)],UV[list(f)],sg*N,k if (sg>0)!=D.onder else k+len(DD),True))
            for g,uit in[(D.om,1)]+[(g,-1) for g in D.gaten]:
                g=np.asarray(g);sgn=np.sign(oppervlak(g))*uit;g1=np.roll(g,-1,0);e=g1-g;e/=np.linalg.norm(e,axis=1)[:,None]
                for a,b,q in zip(g,g1,e):
                    n=(q[1]*U-q[0]*V)*sgn;pa,pb=o+a[0]*U+a[1]*V,o+b[0]*U+b[1]*V;h=t/2*N
                    A+=[(np.array([pa-h,pb-h,pb+h]),E,n,k,False),(np.array([pa-h,pb+h,pa+h]),E,n,k,False)]
    return A
def foto(DD,RS,MK,oog,doel,W_,H_,alleen=None,schuif=None,**k):
    bp.verzamel=lambda *_:beeldvlakken(DD,alleen,schuif);return bp.foto(None,None,RS,MK,oog,doel,0,W_,H_,**k)
def maskers(DD):
    R=[]
    for D in DD:o=D.om.min(0)-2;w,h=((np.ptp(D.om,0)+4)*KT).astype(int)+1;R.append(vulmasker([D.om-o],w,h,KT,[g-o for g in D.gaten]))
    return R

# ---------- uitleg, PDF en voorbeelden ----------
STAPPEN=[('De kast','Schuif de twee schotten (6 en 7) kruislings in elkaar en druk ze in de grondplaat (1). Zet de voorwand (2), de linkerwand (4), de rechterwand (5) en de achterwand (3) eromheen. De vingers op de hoeken vallen in elkaar. De letters komen voor en links.'),
 ('Het werkblad en de flessen','Druk het werkblad (8) op de lippen van de wanden en de schotten. Steek dan de vier rijen flessen (9 tot en met 12) in de gleuven langs de rand.'),
 ('Een standaard','Schuif de profielen 13 en 14 in elkaar. Laat schijf 15 erop zakken en steek er zes strookjes 18 in. Dan komt schijf 16 met zes strookjes 19, en daarna schijf 17. Leg de lagen van de kom (20, 21 en 22) erop. Lijm als laatste de rand (23) vast.'),
 ('Drie standaards','Maak er drie. Druk ze in het werkblad: linksvoor, rechtsvoor en linksachter.'),
 ('De trommel en de ridders','Leg schijf 26 op zijn plek. Schuif de profielen 24 en 25 in elkaar en druk ze door de schijf heen in het werkblad. Zet de vier schotjes (27) schuin ertussen en laat schijf 28 erop zakken. Druk de ridders (29 tot en met 32) in de schijf, met het gezicht naar buiten.'),
 ('De leeuwenschaal en de wapens','Laat de lagen 33 tot en met 38 een voor een over de zuil zakken, de kleinste eerst. Druk dan de wapens (39, 40 en 41) en de dierenkoppen (42, 43 en 44) in de bovenste laag.'),
 ('Het reservoir en de vrouw','Laat de lagen 45 tot en met 56 zakken. Ze lopen eerst op in maat en dan weer af. Zet plateau 57 op de vier lippen van de zuil en lijm plateau 58 erop. Druk de vrouw (59) erin, schuin naar linksvoor.'),
 ('De zuiltjes en de reling','Druk de twee rijen zuiltjes (60 voor en 61 links) in de grondplaat. Doe dit het laatst, want de reling is dun. Op de hoek stoten de relingen tegen elkaar.')]
def stappen(DD,RS,MK,mp):
    F=[];r=lambda a,b:list(range(a,b+1));kast=r(1,7);X,Y=ZUIL[0]*s,ZUIL[1]*s;kijk=np.array((-330,-560,400));a=np.array(STANDS['vl'])*s
    een=lambda ids:{n:([0] if n not in(18,19) else r(0,5)) for n in ids}
    def f(n,oog,doel,alleen,schuif=None):p=os.path.join(mp,f'stap-{n}.jpg');foto(DD,RS,MK,oog,doel,1000,780,alleen,schuif).save(p,quality=88);F.append(p);print('stap',n,flush=True)
    al=lambda ids:{n:None for n in ids}
    f(1,kijk,(0,0,30),al(kast),{2:(0,-45,0),3:(0,45,0),4:(-45,0,0),5:(45,0,0),6:(0,0,42),7:(0,0,42)})
    f(2,kijk,(0,0,60),al(kast+r(8,12)),{8:(0,0,30),**{n:(0,0,52) for n in r(9,12)}})
    f(3,(a[0]-170,a[1]-420,330),(*a,130),een(r(13,23)),{15:(0,0,40),18:(0,0,48),16:(0,0,70),19:(0,0,78),17:(0,0,100),20:(0,0,112),21:(0,0,119),22:(0,0,126),23:(0,0,134)})
    f(4,kijk,(0,0,70),al(kast+r(8,23)))
    f(5,(X-240,Y-520,330),(X,Y,120),al(r(24,32)),{26:(0,0,-8),28:(0,0,0)})
    f(6,(X-240,Y-520,420),(X,Y,180),al(r(24,44)),{**{n:(0,0,(n-33)*4+4) for n in r(33,38)},**{n:(0,0,40) for n in r(39,44)}})
    f(7,(X-240,Y-520,480),(X,Y,280),al([*r(24,25),*r(39,41),38,*r(45,59)]),{**{n:(0,0,(n-45)*3) for n in r(45,56)},57:(0,0,44),58:(0,0,52),59:(0,0,64)})
    f(8,kijk,(0,0,150),al(r(1,61)),{60:(0,-30,0),61:(-30,0,0)});return F
def maken(DD,PL,nv,R):
    import fitz,tempfile
    from playwright.sync_api import sync_playwright
    mp=tempfile.mkdtemp();os.makedirs(UIT,exist_ok=True);os.makedirs(WEB,exist_ok=True)
    for d,k in((UIT,'fontein-vel-'),(WEB,'vel-')):
        for f in os.listdir(d):
            if f.startswith(k):os.remove(os.path.join(d,f))
    for v in range(nv):
        for e,g in(('svg',svg),('dxf',dxf)):open(os.path.join(UIT,f'fontein-vel-{v+1}.{e}'),'w',encoding='utf-8',newline='\n').write(g(PL,v))
    RS=[textuur(D,leeg=q) for q in(False,True) for D in DD];MK=maskers(DD)*2;oog,doel=(-420,-720,470),(-4,-4,185)
    foto(DD,RS,MK,oog,doel,1500,1900).save(os.path.join(WEB,'gebouwd.webp'),quality=88,method=6);print('gebouwd',flush=True)
    foto(DD,[textuur(D,True,q) for q in(False,True) for D in DD],MK,oog,doel,1500,1900).save(os.path.join(WEB,'gebouwd-geverfd.webp'),quality=88,method=6);print('geverfd',flush=True)
    F=stappen(DD,RS,MK,mp)
    waar={}
    for D,v,*_ in PL:waar.setdefault(D.nr,{}).setdefault(v+1,0);waar[D.nr][v+1]+=1
    rij=''.join(f'<tr><td>{D.nr}</td><td>{D.naam[0].upper()+D.naam[1:]}</td><td>{max(1,len(D.pose))}</td><td>{", ".join(map(str,sorted(waar[D.nr])))}</td></tr>' for D in DD)
    m=R['maat gebouwd (mm)'];nl=lambda x:f'{x:.1f}'.replace('.',',');n=R['aantal delen'];nw=R['aantal verschillende delen'];blok=lambda q:''.join(f'<div><img src="{dataurl(F[i],"image/jpeg")}"><h2><b class="n">{i+1}</b>{STAPPEN[i][0]}</h2><p>{STAPPEN[i][1]}</p></div>' for i in q)
    vb=[svg(PL,v,.4,True).split('>',1)[1].rsplit('</svg>',1)[0] for v in range(nv)]
    plaat=lambda v:f'<svg viewBox="0 0 {VEL[0]:g} {VEL[1]:g}"><rect width="100%" height="100%" fill="#f3e6cd"/>{vb[v]}</svg>'
    css=stijl()+""".uitleg{height:297mm}.vl{display:grid;grid-template-columns:1fr 1fr;gap:3mm 5mm;margin-top:3mm}.vl svg{position:static;width:100%;height:auto;display:block;border:.2mm solid #b9a88a}.vl b{font-size:3.2mm}table{border-collapse:collapse;font-size:3.1mm;line-height:1.22;width:100%}td,th{text-align:left;padding:.25mm 1.5mm;border-bottom:.1mm solid #cfc4ad}.tw{columns:2;column-gap:7mm}.tw table{break-inside:auto}.leg i{display:inline-block;width:6mm;height:.7mm;vertical-align:middle;margin:0 1mm 0 0}"""
    half=(len(DD)+1)//2;rs_=rij.split('</tr>')[:-1];kop='<tr><th>Nr</th><th>Deel</th><th>Aantal</th><th>Vel</th></tr>';tab=lambda q:f'<table>{kop}{"</tr>".join(q)}</tr></table>'
    html=f"""<!doctype html><html lang="nl"><meta charset="utf-8"><title>De fontein uit hout snijden</title><style>{css}</style><body>
<div class="vel uitleg"><h1>De fontein uit hout snijden</h1>
<p class="in">Met deze bestanden snijdt een laser de fontein van de Arnhemsche Eau de Cologne Fabriek uit triplex. P.J.H. Cuypers ontwierp hem. In 1876 stond hij op de wereldtentoonstelling in Philadelphia. Je steekt de delen in elkaar en schildert ze daarna. Hij wordt {nl(m[0]/10)} cm breed, {nl(m[1]/10)} cm diep en {nl(m[2]/10)} cm hoog. De echte was ongeveer {SCHAAL:g} keer zo groot.</p>
<p><b>Nog niet proefgesneden.</b> De computer heeft de delen in elkaar gezet en gemeten. Niemand heeft ze al echt gesneden. Snijd daarom eerst alleen de pasproef.</p>
<p><b>Dit heb je nodig.</b> {nv} platen triplex van {VEL[0]:g} bij {VEL[1]:g} mm, {DIKTE:g} mm dik. Van het laatste vel gebruik je maar een deel. Een lasersnijder waar die maat in past, bijvoorbeeld in een makerplaats. Houtlijm, fijn schuurpapier, een rubberen hamertje en verf.</p>
<p class="leg"><b>De kleuren in de bestanden.</b> <i style="background:#f00"></i>Rood is snijden. <i style="background:#00f"></i>Blauw is een lijn graveren. <i style="background:#000;height:2mm"></i>Zwart is een vlak graveren. Graveer eerst en snijd daarna. In het bestand staan de binnenste vormen voor de buitenste. Er is een SVG en een DXF van elk vel, allebei in millimeters.</p>
<p><b>Eerst de pasproef.</b> Op vel 1 liggen een kam (P1) en een plaatje (P2). Snijd die eerst. Schuif het plaatje in de gleuven van de kam. Bij de gleuf van {nl(DIKTE)} moet het net klemmen. Klemt een andere gleuf beter, zet dan die maat als DIKTE boven in scripts/lasersnijden.py en maak de bestanden opnieuw. De snede van {str(KERF).replace('.',',')} mm is al verrekend. Triplex is zelden precies {DIKTE:g} mm dik, dus sla deze stap niet over.</p>
<p><b>De nummers.</b> Elk deel heeft een gegraveerd nummer op een plek die je later niet ziet: op een lip, of aan de onderkant van een schijf. Schijven en platen liggen dus met de onderkant naar boven op het vel. Gelijke delen hebben hetzelfde nummer. In totaal zijn het {n} delen met {nw} nummers, en de pasproef.</p>
<p><b>Schilderen.</b> Pas eerst alles zonder lijm. Schilder de delen daarna los, maar houd de lippen en gleuven kaal. Rood voor de wanden en zuiltjes, donkergroen voor de banden, goud voor de figuren en grijs voor het zink.</p>
<div class="vl">{''.join(f'<div><b>Vel {v+1}</b>{plaat(v)}</div>' for v in range(nv))}</div></div>
<div class="vel uitleg"><div class="st">{blok(range(4))}</div></div>
<div class="vel uitleg"><div class="st">{blok(range(4,8))}</div></div>
<div class="vel uitleg"><h1>Alle delen</h1><div style="display:grid;grid-template-columns:1fr 1fr;gap:7mm">{tab(rs_[:half])}{tab(rs_[half:])}</div>
<p style="margin-top:5mm"><b>Wat klopt en wat is ingevuld.</b> De maten en de omtrekken komen uit het 3D-model van dit project. De voorkant en de linkerkant volgen de foto van 1876. De achterkant en de rechterkant zijn ingevuld, want geen beeld laat ze zien. Ook de ridder achter, het wapen van de Verenigde Staten en de kleuren zijn deels ingevuld. De figuren zijn hier plat. De schalen zijn gestapelde schijven en de zuil is een kruis van twee platen. Van de flessen staat alleen de buitenste rij er.</p></div></body></html>"""
    p=os.path.join(mp,'uitleg.html');open(p,'w',encoding='utf-8').write(html);pdf=os.path.join(UIT,'arnhemsche-eau-de-cologne-fontein-lasersnijden.pdf')
    with sync_playwright() as pw:
        b=pw.chromium.launch(args=['--use-angle=d3d11','--ignore-gpu-blocklist']);q=b.new_page(viewport=dict(width=1800,height=900));q.goto('file:///'+p.replace('\\','/'),wait_until='load');q.evaluate('document.fonts.ready')
        over=q.evaluate("[...document.querySelectorAll('.vel')].map(e=>e.scrollHeight-e.clientHeight)");print('tekst die buiten de bladzijde valt (px):',over)
        q.pdf(path=pdf,prefer_css_page_size=True,print_background=True,margin=dict(top='0',right='0',bottom='0',left='0'))
        for v in range(nv):
            q.set_content('<style>body{margin:0}svg{display:block;width:1800px;height:900px}</style>'+plaat(v));g=os.path.join(mp,'v.png');q.screenshot(path=g);Image.open(g).convert('RGB').save(os.path.join(WEB,f'vel-{v+1}.webp'),quality=88,method=6)
        b.close()
    d=fitz.open(pdf);print("pagina's",len(d),'grootte (MB)',round(os.path.getsize(pdf)/1e6,2))
if __name__=='__main__':
    DD=bouw();PL,nv=indelen(DD);R=controle(DD,PL,nv)
    for k,v in R.items():print(k,':',v,flush=True)
    if sys.argv[1:]!=['controle']:maken(DD,PL,nv,R)
