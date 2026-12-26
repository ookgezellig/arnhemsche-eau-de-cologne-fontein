"""Maakt de bouwplaat: gekleurde A4-vellen waarmee je de fontein van karton bouwt.

Gebruik (vanuit de hoofdmap):
  python scripts/bouwplaat.py             alles: beeld, vellen, controle, PDF en voorbeelden
  python scripts/bouwplaat.py controle    alleen de maatcontrole

Nodig: node, en de Python-pakketten numpy, Pillow, PyMuPDF en playwright (Chromium).
Zet BOUWPLAAT_CACHE op een map om de modelbeelden te bewaren tussen twee keer draaien.

Hoe het werkt
  1. Elk onderdeel is een uitslag: vlakjes in mm op het vel, met vouwlijnen en vouwhoeken.
  2. De kleuren komen uit het 3D-model: recht van voren, van boven, of afgerold om de as.
  3. Dezelfde vlakjes worden in de computer gevouwen. Zo is te controleren of alles past, en
     zo ontstaat ook het beeld van de gebouwde fontein.
"""
import base64,hashlib,io,json,math,os,re,sys,tempfile
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from teken import scene,run,blik,ortho_view,blur,rnd,dik,HOOFD
from exporteren import lees,schrijf

SCHAAL=22.5              # bouwplaat ten opzichte van de echte fontein
S=12.8/SCHAAL            # van mm in het 3D-model (circa 1:12,8) naar mm karton
DPI=300;PX=DPI/25.4      # beeldpunten per mm op het vel
T=.25                    # dikte van het karton
A4=(210,297);RAND=8
TMP=os.environ.get('BOUWPLAAT_CACHE') or os.path.join(tempfile.gettempdir(),'bouwplaat-cache');os.makedirs(TMP,exist_ok=True)
UIT=os.path.join(HOOFD,'bouwplaat');WEB=os.path.join(HOOFD,'site','beelden','bouwplaat')
ZUIL=(66,75);STANDS={'vl':(-75,-75),'vr':(75,-75),'al':(-75,75)}
KLEUR={(185,146,63):(214,170,76),(143,151,155):(170,180,186),(163,58,48):(184,64,50),(47,93,76):(44,104,82),(239,230,207):(250,243,224),
       (44,44,48):(66,66,72),(29,77,102):(34,92,128),(157,191,182):(170,210,200),(75,92,87):(78,104,96),(201,162,74):(224,184,92)}   # iets lichter, want karton drukt donkerder

# ---------- het model als bron van de kleuren ----------
_model=None
def model():
    global _model
    if _model is None:
        _model=[]
        for m in scene(lambda n:not n.startswith(('nop','koppel','afvoer','opvang','aftap','toevoer'))):
            A=np.array(m['m']);V=lees(m['stl'])
            if m['key'] in('ridder_links','ridder_midden','ridder_rechts'):V=zonder_zwaard(V,m['key'])
            W_=V@A[:,:3].T+A[:,3]
            if re.match('(wand|deur)_goud_[vl]',m['naam']):W_=zonder_spits(W_,m['naam'])
            _model.append(dict(n=m['naam'],kleur=tuple(m['kleur']),V=W_))
    return _model
def zonder_zwaard(V,key):
    """De bouwplaat toont geen wapens. De zwaardjes naast de rok van twee ridders worden weggesneden, langs de rand
    van de rok. Bij de rechterridder verdwijnen zo de uiteinden van de tweede gordel, die op een stokje lijken."""
    P=V.reshape(-1,3);v=P[P[:,2]<.3];c=(v.min(0)+v.max(0))/2;C=V.mean(1);x,z=C[:,0]-c[0],C[:,2]-1.9;h=(12,18,28,38,47)
    # de rok is een kegel met een ovale doorsnede: midden en halve breedte per hoogte
    cx=np.interp(z,h,(.19,.36,.63,.91,1.06))*(-1 if key=='ridder_midden' else 1);a=np.interp(z,h,(9.2,8.9,7.8,6.6,5.7))
    if key=='ridder_rechts':weg=(np.abs(z-38.4)<.6)&(np.abs(x-cx)>a+.05)
    else:weg=(z>23.6)&(z<41.3)&(x>cx+a-(.7 if key=='ridder_links' else .1))
    return V[~weg]
def zonder_spits(V,naam):
    """Naast elk paneel zit in het model een gouden stang met een punt, die op een pijl of lans lijkt. Die blijft hier weg."""
    from exporteren import las
    P,F=las(V);p=np.arange(len(P))
    while 1:   # samenhangende stukken zoeken
        q=p.copy();mn=q[F].min(1)
        for i in range(3):np.minimum.at(q,F[:,i],mn)
        q=q[q]
        if (q==p).all():break
        p=q
    voor='_v' in naam;P=P.copy();houd=np.ones(len(F),bool)
    for k in np.unique(p[F[:,0]]):
        m=p==k;u=P[m,0] if voor else -P[m,1];z=P[m,2]
        if np.ptp(u)<4 and np.ptp(z)>40:houd&=p[F[:,0]]!=k
        elif np.ptp(z)<46:
            i=np.nonzero(m)[0];j=i[(u>u.max()-2.9)&(u<u.max()-.05)];as_=1 if voor else 0;P[j,as_]=np.maximum(P[j,as_],-118.);P[i,2]=np.where(np.isin(i,j),np.clip(P[i,2],30.,71.95),P[i,2])
    return P[F[houd]]
def kies(pat,tri=None,niet=None):
    M=[]
    for m in model():
        if not re.match(pat,m['n']) or (niet and re.match(niet,m['n'])):continue
        V=m['V']
        if tri is not None:V=V[tri(V.mean(1))]
        if len(V):M.append(dict(n=m['n'],kleur=m['kleur'],V=V))
    return M
def afrollen(M,as_,R,begin):
    """Rol het model af om een staande as: x wordt de booglengte bij straal R, y wordt min de straal."""
    U=[]
    for m in M:
        V=m['V'];x,y=V[...,0]-as_[0],V[...,1]-as_[1];r=np.hypot(x,y);h=np.arctan2(y,x)-begin
        h=h[:,:1]+(h-h[:,:1]+np.pi)%(2*np.pi)-np.pi;h-=2*np.pi*np.floor(h.mean(1,keepdims=True)/(2*np.pi));W=np.stack([h*R,-r,V[...,2]],-1)[r.min(1)>1]
        L=2*np.pi*R;U.append(dict(m,V=np.concatenate([W,W+[L,0,0],W-[L,0,0]])))
    return U
def beeld(naam,M,view,bg,ver=None):
    """Kleurbeeld met zacht licht van linksboven, donkere naden en geen slagschaduw. Geeft een RGBA-array; alfa is 'geraakt'."""
    h=hashlib.md5(repr((naam,view,bg,ver,[(m['n'],m['V'].shape,round(float(np.abs(m['V']).sum()),1)) for m in M],'v3')).encode()).hexdigest()[:16];f=os.path.join(TMP,h+'.png')
    if os.path.exists(f):return np.asarray(Image.open(f))
    d=tempfile.mkdtemp();job=[]
    for i,m in enumerate(M):p=os.path.join(d,f'{i}.stl');schrijf(p,m['V']);job.append(dict(stl=p,m=np.eye(4)[:3].tolist()))
    z,g,n=run(job,[view])[0]
    import shutil;shutil.rmtree(d,ignore_errors=True)
    hit=g>=0
    if ver is not None:hit&=z<ver
    f_=np.array(view['f']);r=np.array(view['r']);u=np.array(view['u']);n=np.where((n@f_>0)[...,None],-n,n)
    L=-f_*.8-r*.36+u*.48;L/=np.linalg.norm(L);I=.36+.81*np.clip(n@L,0,1);zz=np.where(hit,z,(z[hit].max() if hit.any() else 0));mm=1/view['k'];ao=np.ones(z.shape)
    for s,w in((.8,.45),(2.4,.6)):ao-=np.clip((zz-blur(zz,max(.6,s/mm)))/(s*2),0,.6)*w
    rand=np.clip((rnd(zz)-.45)/1.6,0,1)*.42;rand=np.maximum(rand,(rnd(np.where(hit,g,-1).astype(float))>0)*.24)
    kl=np.array([KLEUR.get(m['kleur'],m['kleur']) for m in M],float);C=kl[np.clip(g,0,None)]*np.clip(I*ao,0,1.22)[...,None]*(1-rand[...,None]);C=np.where(hit[...,None],C,np.array(bg,float))
    A=np.dstack([np.clip(C,0,255),hit*255.]).astype('uint8');I_=Image.fromarray(A,'RGBA');ss=2;A=np.dstack([np.asarray(Image.fromarray(A[...,:3]).resize((A.shape[1]//ss,A.shape[0]//ss),Image.LANCZOS)),np.asarray(Image.fromarray(A[...,3]).resize((A.shape[1]//ss,A.shape[0]//ss),Image.BOX))])
    Image.fromarray(A,'RGBA').save(f);print('beeld',naam,A.shape[:2],flush=True);return A
K=PX*S                   # beeldpunten per mm model
class Plaatje:
    """Beeld met een venster (u0,u1,v0,v1) in mm model; monster(u,v) haalt kleuren op."""
    def __init__(s,A,box):s.A=A.astype(float);s.b=box
    def monster(s,u,v):
        H,W=s.A.shape[:2];x=(u-s.b[0])/(s.b[1]-s.b[0])*W-.5;y=(s.b[3]-v)/(s.b[3]-s.b[2])*H-.5;x=np.clip(x,0,W-1.001);y=np.clip(y,0,H-1.001);i=x.astype(int);j=y.astype(int);a=(x-i)[...,None];b=(y-j)[...,None];A=s.A[...,:3]
        return (A[j,i]*(1-a)+A[j,i+1]*a)*(1-b)+(A[j+1,i]*(1-a)+A[j+1,i+1]*a)*b
def zij(naam,M,az,box,bg=(60,64,64),ver=None,clip=None):return Plaatje(beeld(naam,M,ortho_view(az,box,K,clip=clip),bg,None if ver is None else 1000+ver),box)
def boven(naam,M,box,bg=(60,64,64),onder=False):
    v=ortho_view(0,box,K,top=True)
    if onder:v.update(o=[0,0,-1000.],f=[0,0,1.])
    return Plaatje(beeld(naam,M,v,bg),box)
def rol(naam,M,as_,R,begin,z0,z1,bg=(60,64,64)):
    b=(0,2*np.pi*R,z0,z1);p=Plaatje(beeld(naam,afrollen(M,as_,R,begin),ortho_view(0,(0,2*np.pi*R,z0,z1),K),bg),b);p.R=R;return p

# ---------- onderdelen als uitslag ----------
def as_rot(p,d,h):
    d=d/np.linalg.norm(d);x,y,z=d;c,s=math.cos(h),math.sin(h);R=np.array([[c+x*x*(1-c),x*y*(1-c)-z*s,x*z*(1-c)+y*s],[y*x*(1-c)+z*s,c+y*y*(1-c),y*z*(1-c)-x*s],[z*x*(1-c)-y*s,z*y*(1-c)+x*s,c+z*z*(1-c)]])
    M=np.eye(4);M[:3,:3]=R;M[:3,3]=p-R@p;return M
pl3=lambda q:np.array([q[0],-q[1],0.])
class Deel:
    """vlakken: veelhoeken in mm op papier (y naar beneden); elk vlak hangt met een vouwlijn aan een ander vlak.
    Een positieve hoek vouwt van je af (bergvouw), een negatieve naar je toe (dalvouw)."""
    def __init__(s,nr,naam):s.nr,s.naam=nr,naam;s.vl=[];s.knip=[];s.vouw=[];s.kunst=[];s.plak=[];s.merk=[];s.basis=np.eye(4);s.omtrek=[];s.vast=[];s.info=''
    def vlak(s,P,ouder=None,lijn=None,hoek=0,soort='vlak',doel=None,schuif=0):s.vl.append(dict(P=np.array(P,float),o=ouder,l=lijn,h=hoek,s=soort,doel=doel,schuif=schuif));return len(s.vl)-1
    def plakrand(s,P,ouder,lijn,hoek,doel,tekst=None,teken=True,draai=None):
        i=s.vlak(P,ouder,lijn,hoek,'plak',doel);s.plak.append((np.array(P,float),str(doel) if tekst is None else tekst,lijn,draai))
        if teken and lijn is not None:s.vouw.append((lijn[0],lijn[1],'berg' if hoek>=0 else 'dal'))
        return i
    def standen(s):
        """Vouw: geef per vlak de 4x4-matrix van papier naar de ruimte."""
        M=[]
        for f in s.vl:
            if f['o'] is None:M.append(s.basis@np.eye(4) if not f['schuif'] else s.basis);continue
            a,b=pl3(f['l'][0]),pl3(f['l'][1]);c=pl3(f['P'].mean(0));d=b-a
            if np.cross(d,c-a)[2]>0:d=-d
            R=as_rot(a,d,math.radians(f['h']))
            if f['schuif']:Q=np.eye(4);Q[2,3]=-f['schuif'];R=Q@R
            M.append(M[f['o']]@R)
        return M
def stand(o,x,y):
    """basisstand: papieroorsprong in o, papier-rechts langs x, papier-omhoog langs y; de bedrukte kant kijkt naar x X y"""
    M=np.eye(4);x=np.array(x,float);y=np.array(y,float);M[:3,0]=x;M[:3,1]=y;M[:3,2]=np.cross(x,y);M[:3,3]=o;return M
def rolvorm(nr,naam,as_,r0,z0,r1,z1,begin=90,N=72,binnen=False,naad=5,onder=None,boven_=None,kunst=None):
    """Koker, kegel of afgeknotte kegel. Maten r en z in mm model. onder/boven_: (doel, diepte, aantal, richting (straal,z)) voor plakrandjes."""
    D=Deel(nr,naam);r0,r1,z0,z1=(q*S for q in(r0,r1,z0,z1));dr,dz=r1-r0,z1-z0;L=math.hypot(dr,dz);rond=abs(dr)<1e-6;O=2*math.pi
    if rond:
        g=lambda u,v:np.array([u*O*r0,-v*L]);inv=lambda x,y:(x/(O*r0),-y/L)
    else:
        F=O*abs(dr)/L;q0,q1=r0*L/abs(dr),r1*L/abs(dr);sg=1 if r1<r0 else -1   # sg=1: punt boven
        g=lambda u,v:np.array([(q0+(q1-q0)*v)*math.sin((u-.5)*F),sg*(q0+(q1-q0)*v)*math.cos((u-.5)*F)])
        def inv(x,y):q=np.hypot(x,y);return np.arctan2(x,sg*y)/F+.5,(q-q0)/(q1-q0)
    b=math.radians(begin);rz=-1 if binnen else 1
    def P3(u,v):h=b+rz*O*u;r=r0+dr*v;return np.array([as_[0]*S+r*math.cos(h),as_[1]*S+r*math.sin(h),z0+dz*v])
    pun=r0<1e-6
    def norm(i):
        a,c,d=P3(i/N,1),P3((i+1)/N,1),P3(i/N,0);n=np.cross(c-a,a-d);return n/np.linalg.norm(n)
    # basisstand van vlak 0
    A,B,C=P3(0,1),P3(1/N,1),P3(0,0);a,c=pl3(g(0,1)),pl3(g(0,0));e=(A-C)/np.linalg.norm(A-C);n=norm(0);X=np.stack([e,np.cross(n,e),n],1);e2=(a-c)/np.linalg.norm(a-c);n2=np.array([0,0,1.]);Y=np.stack([e2,np.cross(n2,e2),n2],1);R=X@Y.T;D.basis[:3,:3]=R;D.basis[:3,3]=A-R@a
    h=math.degrees(math.acos(np.clip(norm(0)@norm(1),-1,1)))*(-1 if binnen else 1)
    vier=lambda u0,u1,v0,v1:[g(u0,v0),g(u1,v0),g(u1,v1),g(u0,v1)] if not(pun and v0==0) else [g(u0,0),g(u1,v1),g(u0,v1)]
    for i in range(N):D.vlak(vier(i/N,(i+1)/N,0,1),i-1 if i else None,(g(i/N,0) if not pun else g(i/N,1)*.01,g(i/N,1)) if i else None,h)
    rm=(r0+r1)/2 if not pun else r1*.72;du=naad/(O*rm);nn=max(1,round(du*N));o=N-1;nv=(.07 if not pun else .14,.95)
    for j in range(nn):
        u0,u1=1+j*du/nn,1+(j+1)*du/nn;o=D.vlak(vier(u0,u1,*nv),o,(g(u0,0) if not pun else g(u0,1)*.01,g(u0,1)),h*(1 if j==0 else du/nn*N),'plak',nr)
        if j==0:D.vl[-1]['h']=h*(.5+.5*du/nn*N)
    naadP=[g(1,0)]+[g(1+du*k/6,nv[0]) for k in range(1,7)]+[g(1+du*k/6,nv[1]) for k in range(6,-1,-1)] if not pun else [g(1,nv[0])]+[g(1+du*k/6,nv[0]) for k in range(1,7)]+[g(1+du*k/6,nv[1]) for k in range(6,-1,-1)]
    if not pun:naadP=[g(1,0)]+[g(1+du*(.6+.4*k/6 if k else 0) if k==0 else 1+du*k/6,nv[0]) for k in range(1,7)]+[g(1+du*k/6,nv[1]) for k in range(6,0,-1)]+[g(1,1)]
    else:naadP=[g(1,.1)]+[g(1+du*k/6,nv[0]) for k in range(1,7)]+[g(1+du*k/6,nv[1]) for k in range(6,0,-1)]+[g(1,1)]
    D.plak.append((np.array(naadP),str(nr),(g(1,0),g(1,1)),'langs'));D.vouw.append((g(1,0),g(1,1),'berg' if not binnen else 'dal'))
    nrz=lambda:np.array([dz,-dr])/L*(-1 if binnen else 1)   # normaal van de bedrukte kant in (straal, z)
    def zijde(v,spec):
        """rand op v=0 of 1, van u=0 naar u=1, met of zonder plakrandjes"""
        if spec is None:return [g(i/N,v) for i in range(N+1)] if not(pun and v==0) else [g(0,0)]
        doel,d,m,ri=spec;k=N//m;uit=np.array([dr,dz])/L*(1 if v else -1);ri=np.array(ri,float);ri/=np.linalg.norm(ri);hk=math.degrees(math.acos(np.clip(uit@ri,-1,1)))*(1 if ri@nrz()<=0 else -1);pad=[]
        for t in range(m):
            i=t*k;mid=i+k//2;p,q=g(i/N,v),g((i+k)/N,v);ee=q-p;le=np.linalg.norm(ee);ee/=le;no=np.array([-ee[1],ee[0]]);c0=g((i+k/2)/N,v);cv=g((i+k/2)/N,.5)
            if no@(cv-c0)>0:no=-no
            c=min(.3*le,.25+d*(math.tan(math.pi/m)*1.15+.06));P=[p,q,q+no*d-ee*c,p+no*d+ee*c]
            D.plakrand(P,mid,(g(mid/N,v),g((mid+1)/N,v)),hk,doel,None,teken=False);pad+=[p,P[3],P[2],q]
        D.vouw.append(([g(i/N,v) for i in range(N+1)],None,'berg' if hk>=0 else 'dal'));return pad
    B_,Bo=zijde(0,onder),zijde(1,boven_)
    om=B_+naadP[1:-1]+Bo[::-1];D.omtrek=[np.array(om)];D.vast=[np.array([g(i/N,0) for i in range(N+1)]+[g(i/N,1) for i in range(N,-1,-1)])]
    D.knip=[(B_,onder is not None),([B_[-1]]+naadP[1:-1]+[Bo[-1]],True),(Bo,boven_ is not None),([Bo[0],B_[0]],True)];D.knip=[(np.array(k),1) for k,_ in D.knip]
    D.rolmaat=dict(omtrek_onder=(O*r0,sum(np.linalg.norm(g((i+1)/N,0)-g(i/N,0)) for i in range(N))),omtrek_boven=(O*r1,sum(np.linalg.norm(g((i+1)/N,1)-g(i/N,1)) for i in range(N))));D.N=N;D.g=g
    if kunst:
        def f(x,y):
            u,v=inv(x,y);v=np.clip(v,0,1);h=b+rz*O*u;return kunst(u%1.,v,h,(r0+dr*v)/S,(z0+dz*v)/S)
        D.kunst=[(D.vast[0],f)]
    return D
def schijf(nr,naam,as_,z,r,kunst,N=90):
    D=Deel(nr,naam);R=r*S;P=np.array([[R*math.cos(q),R*math.sin(q)] for q in np.linspace(0,2*math.pi,N,endpoint=False)]);D.vlak(P);D.basis=stand((as_[0]*S,as_[1]*S,z*S),(1,0,0),(0,1,0));D.omtrek=D.vast=[P];D.knip=[(np.r_[P,P[:1]],1)]
    D.kunst=[(P,lambda x,y:kunst(as_[0]+x/S,as_[1]-y/S))];D.plek=lambda X,Y:np.array([(X-as_[0])*S,-(Y-as_[1])*S]);return D

# ---------- figuren: voor- en achterkant aan elkaar, dubbelgevouwen ----------
def omtrekken(m):
    """Volg de randen van een masker. Geeft gesloten veelhoeken in beeldpunten (buiten en gaten)."""
    m=np.pad(m,1);d={}
    for y,x in zip(*np.nonzero(m)):
        if not m[y-1,x]:d.setdefault((x,y),[]).append((x+1,y))
        if not m[y,x+1]:d.setdefault((x+1,y),[]).append((x+1,y+1))
        if not m[y+1,x]:d.setdefault((x+1,y+1),[]).append((x,y+1))
        if not m[y,x-1]:d.setdefault((x,y+1),[]).append((x,y))
    R=[]
    while d:
        s=next(iter(d));L=[s];p=s
        while True:
            q=d[p].pop();
            if not d[p]:del d[p]
            if q==s:break
            L.append(q);p=q
        R.append(np.array(L,float)-1)
    return R
def vereenvoudig(P,e):
    P=np.r_[P,P[:1]]
    def dp(a,b):
        if b<=a+1:return []
        v=P[b]-P[a];l=np.linalg.norm(v);Q=P[a+1:b]-P[a];d=np.abs(v[0]*Q[:,1]-v[1]*Q[:,0])/l if l>1e-9 else np.linalg.norm(Q,axis=1);i=int(d.argmax())
        return dp(a,a+1+i)+[a+1+i]+dp(a+1+i,b) if d[i]>e else []
    h=int(np.linalg.norm(P-P[0],axis=1).argmax());sys.setrecursionlimit(20000);return P[[0]+dp(0,h)+[h]+dp(h,len(P)-1)]
def oppervlak(P):x,y=P[:,0],P[:,1];return .5*np.sum(x*np.roll(y,-1)-y*np.roll(x,-1))
def verzacht(m,r):return np.asarray(Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.GaussianBlur(r)))/255.
def figuur(nr,naam,M,az,as_,d,box,doel,schaal=1,z=None,voet=(4,4),vouw='zij',rand=.55,glad=1.,extra=None,voetdelen=None,vulling=(92,66,30),gat=6.,marge=2.,bij=None):
    """Plat figuur dat rechtop staat. box in mm model, u langs de kijkrichting-rechts. d: afstand van het vlak tot de as, naar de kijker toe."""
    s=S*schaal;naast=vulling=='zuil';vulling=(214,164,78) if naast else vulling;V0=zij(naam+'-voor',M,az,box,vulling);ac=(-box[1],-box[0],box[2],box[3]);V1=zij(naam+'-achter',M,az+180,ac,vulling)
    if naast:V0,V1=(Plaatje(zuilvulling(v.A,v.b),v.b) for v in(V0,V1))
    hit=V0.A[...,3]>110;k=K/s;ppm=PX/schaal   # beeldpunten per mm karton
    hit=np.pad(hit,40)
    if bij:   # extra vormen in mm model: (u0,u1,v0,v1)
        for u0,u1,v0,v1 in bij:hit[max(0,round((box[3]-v1)*K)+40):round((box[3]-v0)*K)+40,max(0,round((u0-box[0])*K)+40):round((u1-box[0])*K)+40]=1
    a=verzacht(hit,1.)>.5;R=lambda r:max(1,round(r*ppm))
    schijfje=lambda m,r:_dil(m,r)
    a=schijfje(a,R(rand+glad));a=~schijfje(~a,R(glad));a=~schijfje(~a,R(glad*.5));a=schijfje(a,R(glad*.5));a=verzacht(a,R(.3))>.5
    y0=round((box[3]-box[2])*K)+40;a[y0:]=0
    L=[]
    for P in omtrekken(a):
        P=(P-40)/ppm;P[:,0]+=0;o=oppervlak(P)
        if o<0 and abs(o)<gat:continue
        if o>0 and o<8:continue
        L.append(vereenvoudig(P,.09))
    W,H=(box[1]-box[0])*s,(box[3]-box[2])*s;D=Deel(nr,naam);buit=[P for P in L if oppervlak(P)>0];gaten=[P for P in L if oppervlak(P)<0]
    alles=np.concatenate(buit);x0,x1=alles[:,0].min()-marge,alles[:,0].max()+marge;y_=alles[:,1].min()-marge
    # voetjes: per stuk van de onderrand
    vd=voetdelen
    if vd is None:q=alles[alles[:,1]>H-.15];vd=[((q[:,0].min()),(q[:,0].max()))]
    else:vd=[((a_-box[0])*s,(b_-box[0])*s) for a_,b_ in vd]
    zv=(z if z is not None else box[2])*S;r=blik(az)[1];n=-blik(az)[0]
    o=np.array([as_[0]*S,as_[1]*S,0])+n*d*S+r*((box[0]-(as_[0]*r[0]+as_[1]*r[1]))*s if bij is None or True else 0)
    if schaal!=1:o=np.array([as_[0]*S,as_[1]*S,0])+n*d*S+r*(box[0]-(as_[0]*r[0]+as_[1]*r[1]))*s
    o[2]=zv+H;D.basis=stand(o+n*T,r,(0,0,1))
    fv=x1 if vouw=='zij' else y_
    spie=(lambda P:np.c_[2*fv-P[:,0],P[:,1]]) if vouw=='zij' else (lambda P:np.c_[P[:,0],2*fv-P[:,1]])
    y1=H+max(voet)+.4
    if vouw=='zij':blad=np.array([[x0,y_],[x1,y_],[2*x1-x0,y_],[2*x1-x0,y1],[x0,y1]]);lijn=((x1,y_),(x1,y1))
    else:blad=np.array([[x0,2*y_-y1],[x1,2*y_-y1],[x1,y1],[x0,y1]]);lijn=((x0,y_),(x1,y_))
    vk=np.array([[x0,y_],[x1,y_],[x1,H],[x0,H]]);v=D.vlak(vk);w=D.vlak(spie(vk),v,lijn,180,schuif=2*T);D.kort=(v,w)
    D.vouw.append((*lijn,'berg'))
    for a_,b_ in vd:
        for i,vt,sp in((v,voet[0],lambda P:P),(w,voet[1],spie)):
            if not vt:continue
            P=sp(np.array([[a_,H],[b_,H],[b_-.5,H+vt],[a_+.5,H+vt]]));D.plakrand(P,i,(P[0],P[1]),-90,doel);D.knip.append((np.array([P[0],P[3],P[2],P[1]]),1))
    D.blad=blad;D.omtrek=[blad];D.vast=buit+[spie(P) for P in buit];D.gaten=gaten+[spie(P) for P in gaten]
    # snijlijn: alleen op de voorkant. De onderrand is een vouw waar een voetje zit.
    for P in L:
        for a_,b_ in zip(P[:-1],P[1:]):
            if a_[1]>H-.12 and b_[1]>H-.12:
                x_=sorted((a_[0],b_[0]));st=[x_[0]]
                for q0,q1 in sorted(vd):st+=[min(max(q0,x_[0]),x_[1]),min(max(q1,x_[0]),x_[1])]
                st.append(x_[1])
                for q0,q1 in zip(st[::2],st[1::2]):
                    if q1-q0>.05:D.knip.append((np.array([[q0,H],[q1,H]]),1))
                continue
            D.knip.append((np.array([a_,b_]),1))
    D.knip.append((np.r_[blad,blad[:1]],0));D.info='dubbel'
    if vouw!='zij':pass
    def f0(x,y):return V0.monster(box[0]+x/s,box[3]-y/s)
    def f1(x,y):
        xy=(2*fv-x,y) if vouw=='zij' else (x,2*fv-y);return V1.monster(-(box[0]+xy[0]/s),box[3]-xy[1]/s)
    D.kunst=[(P,f0) for P in buit]+[(spie(P),f1) for P in buit];D.ruim=.9;D.H=H;D.s=s;D.x=lambda u:(u-box[0])*s;D.spie=spie;D.fv=fv
    return D
def zuilvulling(A,box):
    """achtergrond naast de zuiltjes: rood langs voet en schacht, goud langs leeuw en reling"""
    A=A.copy();z=box[3]-(np.arange(len(A))+.5)/len(A)*(box[3]-box[2]);C=np.where((z<25.5)[:,None],KLEUR[(163,58,48)],np.where((z<80)[:,None],(140,46,36),(196,150,62)));m=1-A[...,3:]/255.
    A[...,:3]=np.where(m>.02,C[:,None],A[...,:3]);return A
def _dil(m,r):
    """vergroot een masker met een rond gereedschap van r beeldpunten"""
    n=np.pad(m.astype(float),r+1);f=np.fft.rfft2(n);yy,xx=np.mgrid[:n.shape[0],:n.shape[1]];yy=np.minimum(yy,n.shape[0]-yy);xx=np.minimum(xx,n.shape[1]-xx);q=np.fft.irfft2(f*np.fft.rfft2((xx*xx+yy*yy<=r*r).astype(float)),n.shape);return (q>.5)[r+1:-r-1,r+1:-r-1]

# ---------- de fontein in onderdelen ----------
B0=(-140,130,-146.6,123.4)         # voetplaat in mm model
W=120;WT=94;LID=123.9              # kastwand, bovenkant toonbank, halve toonbank
VX,LX=-139,-132                    # vlak van de zuiltjes voor en links
def kunst_rol(p):return lambda u,v,h,r,z:p.monster((h%(2*np.pi))*p.R,z)
def kunst_top(p,as_):return lambda u,v,h,r,z:p.monster(as_[0]+r*np.cos(h),as_[1]+r*np.sin(h))
def kunst_ring(p,as_):
    """gemiddelde kleur per straal: rondom gelijk, zonder schaduwkant"""
    H=np.linspace(0,2*np.pi,120,endpoint=False);r_=np.arange(0,60,.05);C=np.median(p.monster(as_[0]+r_[:,None]*np.cos(H),as_[1]+r_[:,None]*np.sin(H)),axis=1)
    return lambda u,v,h,r,z:C[np.clip((r/.05).astype(int),0,len(C)-1)]
def kunst_vlak(p,h0,z0,z1):
    """kleur per hoogte langs een lijn, voor kokers zonder versiering"""
    return lambda u,v,h,r,z:p.monster(np.full(np.shape(z),(math.radians(h0)%(2*np.pi))*p.R),np.clip(z,z0,z1))
def zonder_gat(p,as_,r0):
    def f(X,Y):
        C=p.monster(X,Y);m=np.hypot(X-as_[0],Y-as_[1])<r0;C[m]=p.monster(np.array([as_[0]+r0*.9]),np.array([as_[1]]))[0];return C
    return f
def rechthoek(x0,y0,x1,y1):return np.array([[x0,y0],[x1,y0],[x1,y1],[x0,y1]],float)
def bouw():
    DD=[];donker=(66,66,72)
    # 1 voetplaat
    D=Deel(1,'voetplaat');b=(B0[1]-B0[0])*S;h=8*S;f=5.;D.vlak(rechthoek(0,0,b,b));D.basis=stand((B0[0]*S,B0[3]*S,h),(1,0,0),(0,1,0))
    hoeken=[(0,0),(b,0),(b,b),(0,b)];om=[]
    for i in range(4):
        p,q=np.array(hoeken[i],float),np.array(hoeken[(i+1)%4],float);e=(q-p)/b;n=np.array([e[1],-e[0]])
        r=D.vlak([p,q,q+n*h,p+n*h],0,(p,q),90);D.vouw.append((p,q,'berg'))
        D.plakrand([p+n*h+e*.4,q+n*h-e*.4,q+n*(h+f)-e*(f+.4),p+n*(h+f)+e*(f+.4)],r,(p+n*h,q+n*h),90,1,'')
        if i%2==0:
            for a,sg in((p,-1),(q,1)):D.plakrand([a+n*.2,a+n*(h-.2),a+n*(h-.9)+e*sg*4,a+n*.9+e*sg*4],r,(a,a+n*h),90,1)
            om+=[p,p+n*.2,p+n*.9-e*4,p+n*(h-.9)-e*4,p+n*(h-.2),p+n*h,p+n*(h+f)+e*(f+.4),q+n*(h+f)-e*(f+.4),q+n*h,q+n*(h-.2),q+n*(h-.9)+e*4,q+n*.9+e*4,q+n*.2]
        else:om+=[p,p+n*h,p+n*(h+f)+e*(f+.4),q+n*(h+f)-e*(f+.4),q+n*h]
    D.omtrek=[np.array(om)];D.knip=[(np.array(om+om[:1]),1)];D.vast=[np.array([(-h,-h),(b+h,-h),(b+h,b+h),(-h,b+h)])]
    ruis=np.random.default_rng(1).normal(0,1,(400,400));ruis=np.asarray(Image.fromarray(((blur(ruis,1.2)*60)+128).clip(0,255).astype('uint8')).resize((3200,3200),Image.BICUBIC)).astype(float)-128
    def steen(x,y):
        c=np.array(donker,float)+ruis[(np.abs(y)*8).astype(int)%3200,(np.abs(x)*8).astype(int)%3200][...,None]*.09;z=np.minimum.reduce([np.abs(x),np.abs(y),np.abs(x-b),np.abs(y-b)]);return c+(np.clip(1-z/.5,0,1)*22)[...,None]
    D.kunst=[(D.vast[0],steen)];D.plek=lambda X,Y:np.array([(X-B0[0])*S,(B0[3]-Y)*S]);DD.append(D)
    # 2 en 3 wanden
    def wanden(nr,naam,azs,ander,begin):
        D=Deel(nr,naam);w=2*W*S;h=(WT-8)*S;P=[zij(f'wand{a}',kies('(wand_|deur_|opschrift|hoekstijl|blad_[va])'),a,(-124,124,8,94.5),ver=-104) for a in azs]
        for i in(0,1):
            v=laatste=D.vlak(rechthoek(i*w,0,(i+1)*w,h),0 if i else None,((w,0),(w,h)) if i else None,90)
            D.plakrand([(i*w+.3,0),((i+1)*w-.3,0),((i+1)*w-6,-5),(i*w+6,-5)],v,((i*w,0),((i+1)*w,0)),90,5);D.plakrand([(i*w+.3,h),((i+1)*w-.3,h),((i+1)*w-6,h+5),(i*w+6,h+5)],v,((i*w,h),((i+1)*w,h)),90,1)
            D.kunst.append((rechthoek(i*w,0,(i+1)*w,h),lambda x,y,i=i:P[i].monster(np.clip((x-i*w)/S-W,-117.5,117.5),94-y/S)))
        D.plakrand([(2*w,.3),(2*w,h-.3),(2*w+5.5,h-3),(2*w+5.5,3)],laatste,((2*w,0),(2*w,h)),90,ander);D.vouw.append(((w,0),(w,h),'berg'))
        om=[(0,0),(.3,0),(6,-5),(w-6,-5),(w-.3,0),(w+.3,0),(w+6,-5),(2*w-6,-5),(2*w-.3,0),(2*w,.3),(2*w+5.5,3),(2*w+5.5,h-3),(2*w,h-.3),(2*w-.3,h),(2*w-6,h+5),(w+6,h+5),(w+.3,h),(w-.3,h),(w-6,h+5),(6,h+5),(.3,h),(0,h)]
        D.omtrek=[np.array(om)];D.knip=[(np.array(om+om[:1]),1)];D.vast=[rechthoek(0,0,2*w,h)];a=azs[0];r=blik(a)[1];n=-blik(a)[0];D.basis=stand(n*W*S-r*W*S+[0,0,WT*S],r,(0,0,1));return D
    DD+=[wanden(2,'linkerwand en voorwand',(-90,0),3,0),wanden(3,'rechterwand en achterwand',(90,180),2,0)]
    # 4 steunkoker, niet te zien
    D=Deel(4,'steunkoker');w=48*S;h=(WT-8)*S;om1=[];om2=[]
    for i in range(4):
        v=D.vlak(rechthoek(i*w,0,(i+1)*w,h),i-1 if i else None,((i*w,0),(i*w,h)) if i else None,90)
        if i:D.vouw.append(((i*w,0),(i*w,h),'berg'))
        for y,sg,doel,om in((0,-1,5,om1),(h,1,1,om2)):q=[(i*w+.3,y),((i+1)*w-.3,y),((i+1)*w-5,y+sg*5),(i*w+5,y+sg*5)];D.plakrand(q,v,((i*w,y),((i+1)*w,y)),90,doel);om+=[q[0],q[3],q[2],q[1]]
    D.vl=[x for x in D.vl];last=[i for i,x in enumerate(D.vl) if x['s']=='vlak'][-1];
    ix=[i for i,x in enumerate(D.vl) if x['s']=='vlak']
    for a,c in zip(ix[1:],ix[:-1]):D.vl[a]['o']=c
    D.plakrand([(4*w,.3),(4*w,h-.3),(4*w+5,h-3),(4*w+5,3)],last,((4*w,0),(4*w,h)),90,4);om=[(0,0)]+om1+[(4*w,.3),(4*w+5,3),(4*w+5,h-3),(4*w,h-.3)]+om2[::-1]+[(0,h)]
    D.omtrek=[np.array(om)];D.knip=[(np.array(om+om[:1]),1)];D.vast=[rechthoek(0,0,4*w,h)];D.basis=stand((-24*S,-24*S,WT*S),(1,0,0),(0,0,1));DD.append(D)
    # 5 toonbank
    D=Deel(5,'toonbank');b=2*LID*S;h=5*S;D.vlak(rechthoek(0,0,b,b));D.basis=stand((-LID*S,LID*S,WT*S),(1,0,0),(0,1,0));hoeken=[(0,0),(b,0),(b,b),(0,b)];om=[]
    for i in range(4):
        p,q=np.array(hoeken[i],float),np.array(hoeken[(i+1)%4],float);e=(q-p)/b;n=np.array([e[1],-e[0]]);r=D.vlak([p,q,q+n*h,p+n*h],0,(p,q),90);D.vouw.append((p,q,'berg'))
        if i%2==0:
            for a,sg in((p,-1),(q,1)):D.plakrand([a+n*.15,a+n*(h-.15),a+n*(h-.5)+e*sg*4,a+n*.5+e*sg*4],r,(a,a+n*h),90,5)
            om+=[p,p+n*.5-e*4,p+n*(h-.5)-e*4,p+n*h,q+n*h,q+n*(h-.5)+e*4,q+n*.5+e*4]
        else:om+=[p,p+n*h,q+n*h]
    D.omtrek=[np.array(om)];D.knip=[(np.array(om+om[:1]),1)];D.vast=[np.array([(-h,-h),(b+h,-h),(b+h,b+h),(-h,b+h)])]
    def zink(x,y):
        g=np.minimum.reduce([x,y,b-x,b-y]);rb=np.abs(g);uitst=np.clip(1-rb/.35,0,1)*.30;c=np.array(KLEUR[(143,151,155)],float);k=1.04-uitst-np.where(g<0,.14+.16*(np.abs(np.abs(g)-h*.45)<.22),0);m=np.minimum(np.abs(x-b/2),np.abs(y-b/2));k-=np.clip(1-m/.16,0,1)*.22*(g>0);return c*k[...,None]
    D.kunst=[(D.vast[0],zink)];D.plek=lambda X,Y:np.array([(X+LID)*S,(LID-Y)*S]);DD.append(D)
    # 6-9 blokken met flessen
    def blok(nr,naam,az,u0,u1,uit,diep,top,eind):
        """uit: afstand van de voorkant tot het midden; eind: (links,rechts) kopse kant dicht of niet"""
        r=blik(az)[1];n=-blik(az)[0];D=Deel(nr,naam);L=(u1-u0)*S;d=diep*S;h=(top-94)*S;M=kies('blad_[lr][va]_');bg=(120,124,112)
        inn=lambda C:((C@n)>uit-diep-1)&((C@r)>u0-14)&((C@r)<u1+14)
        M=kies('blad_[lr][va]_',inn);F=zij(f'blok{nr}v',M,az,(u0,u1,94,top+.2),bg);A=zij(f'blok{nr}a',M,az+180,(-u1,-u0,94,top+.2),bg)
        Bv=boven('flesboven',kies('blad_[lr][va]_'),(-123,123,-123,123))
        t=D.vlak(rechthoek(0,0,L,d));v=D.vlak(rechthoek(0,d,L,d+h),t,((0,d),(L,d)),90);a=D.vlak(rechthoek(0,-h,L,0),t,((0,0),(L,0)),90);D.vouw+=[((0,d),(L,d),'berg'),((0,0),(L,0),'berg')]
        D.plakrand([(.3,d+h),(L-.3,d+h),(L-4,d+h+4.5),(4,d+h+4.5)],v,((0,d+h),(L,d+h)),90,5);D.plakrand([(.3,-h),(L-.3,-h),(L-4,-h-4.5),(4,-h-4.5)],a,((0,-h),(L,-h)),90,5)
        re=[(L,0),(L,d)];li=[(0,d),(0,0)];E_=[]
        for zijde_,x,sg in((0,0,-1),(1,L,1)):
            if not eind[zijde_]:continue
            k=D.vlak([(x,0),(x,d),(x+sg*h,d),(x+sg*h,0)],t,((x,0),(x,d)),90);D.vouw.append(((x,0),(x,d),'berg'));q=[]
            for y,s_ in((0,-1),(d,1)):P=[(x+sg*.3,y),(x+sg*(h-.3),y),(x+sg*(h-1.5),y+s_*4),(x+sg*1.5,y+s_*4)];D.plakrand(P,k,((x,y),(x+sg*h,y)),90,nr);q.append(P)
            pad=[q[0][0],q[0][3],q[0][2],q[0][1],(x+sg*h,0),(x+sg*h,d),q[1][1],q[1][2],q[1][3],q[1][0]]
            if zijde_:re=pad
            else:li=pad[::-1]
            uu=(-uit,-(uit-diep)) if zijde_ else (uit-diep,uit);Z=zij(f'blok{nr}k{zijde_}',M,az+(90 if zijde_ else -90),(uu[0],uu[1],94,top+.2),bg)
            # kopse kant: de hoogte loopt van de vouw naar buiten
            D.kunst.append((D.vl[k]['P'],lambda x_,y_,Z=Z,q=(-1 if zijde_ else 1),x0=x:Z.monster(q*(uit-diep+y_/S),top-np.abs(x_-x0)/S)))
        om=[(0,-h),(.3,-h),(4,-h-4.5),(L-4,-h-4.5),(L-.3,-h),(L,-h)]+re+[(L,d+h),(L-.3,d+h),(L-4,d+h+4.5),(4,d+h+4.5),(.3,d+h),(0,d+h)]+li
        D.omtrek=[np.array(om)];D.knip=[(np.array(om+om[:1]),1)];D.vast=[rechthoek(0,-h,L,d+h)]+[D.vl[i]['P'] for i in range(5,len(D.vl)) if D.vl[i]['s']=='vlak']
        def top_(x,y):q=(u0+x/S)[...,None]*r[:2]+(uit-diep+y/S)[...,None]*n[:2];return Bv.monster(q[...,0],q[...,1])
        D.kunst=[(rechthoek(0,d,L,d+h),lambda x,y:F.monster(u0+x/S,top-(y-d)/S)),(rechthoek(0,-h,L,0),(lambda x,y:F.monster(u0+x/S,top+y/S)) if nr in(8,9) else (lambda x,y:A.monster(-(u0+x/S),top+y/S))),(rechthoek(0,0,L,d),top_)]+D.kunst
        D.basis=stand((r*u0+n*(uit-diep))*S+[0,0,top*S],r,-n);D.merkvak=(u0,u1,uit-diep,uit,r,n);return D
    DD+=[blok(6,'flessen voor',0,-122,122,122,25,116,(1,1)),blok(7,'flessen links',-90,-122,97,122,25,116,(1,0)),blok(8,'flessen rechts',90,-97,122,122,19,113.8,(0,1)),blok(9,'flessen achter',180,-102.6,96.6,122,10,113.8,(0,0))]
    # 10-38 de drie standaards
    for i,(q,nm) in enumerate((('vl','linksvoor'),('vr','rechtsvoor'),('al','linksachter'))):
        n=10+10*i;as_=STANDS[q];x,y=as_;nb=lambda r:(x-r,x+r,y-r,y+r);bg=(74,82,80) if i==0 else (104,98,88)
        ring=kies(f'(ring_[ab]_onder|etage_onder).*_{q}$');ringb=kies(f'(ring_[ab]_boven|etage_boven).*_{q}$');kom=kies(f'kom_.*_{q}$')
        DD.append(rolvorm(n,'voet '+nm,as_,17.6,94,20,118,N=36,naad=5,onder=(5,3,12,(-1,0)),boven_=(n+1,3,12,(-1,0)),kunst=kunst_rol(rol(f'voet{q}',kies(f'etagevoet_{q}'),as_,19,0,94,118))))
        DD.append(schijf(n+1,'onderste schijf '+nm,as_,118,46,zonder_gat(boven(f'onder{q}',ring,nb(47)),as_,15)))
        DD.append(rolvorm(n+2,'onderste flessenrand '+nm,as_,44.4,118,42.4,138,naad=6,onder=(n+1,3.2,24,(-1,0)),boven_=(n+3,3.2,24,(-1,0)),kunst=kunst_rol(rol(f'band1{q}',ring,as_,44,0,118,138,bg))))
        DD.append(schijf(n+3,'middelste schijf '+nm,as_,138,43.2,zonder_gat(boven(f'midden{q}',ringb,nb(47)),as_,11)))
        DD.append(rolvorm(n+4,'bovenste flessenrand '+nm,as_,41.2,138,39.4,154.6,naad=6,onder=(n+3,3.2,24,(-1,0)),boven_=(n+5,3.2,24,(-1,0)),kunst=kunst_rol(rol(f'band2{q}',ringb,as_,41,0,138,154.6,bg))))
        DD.append(schijf(n+5,'bovenste schijf '+nm,as_,154.6,40.2,zonder_gat(boven(f'midden{q}',ringb,nb(47)),as_,11)))
        DD.append(rolvorm(n+6,'voet van de kom '+nm,as_,8,154.6,24,167.4,N=54,naad=4,onder=(n+5,2.2,6,(-1,0)),boven_=(n+7,2.6,18,(30.9-24.3,14.6)),kunst=kunst_ring(boven(f'komonder{q}',kies(f'kom_goud_{q}'),nb(32),onder=True),as_)))
        DD.append(rolvorm(n+7,'band van de kom '+nm,as_,24.4,167.4,30.9,182,N=72,naad=5,kunst=kunst_rol(rol(f'komband{q}',kom,as_,28,0,167.4,182))))
        DD.append(rolvorm(n+8,'binnenkant van de kom '+nm,as_,0,168.6,30.4,181.8,N=54,naad=5,binnen=True,boven_=(n+7,2.6,18,(-6.5,-14.6)),kunst=kunst_ring(boven(f'kombin{q}',kom,nb(32)),as_)))
        # het zink van de binnenkant is vlak; geef het een waterkring
    # 40-62 de middenzuil
    Z=ZUIL;nb=lambda r:(Z[0]-r,Z[0]+r,Z[1]-r,Z[1]+r);groen=(44,104,82);zinkk=(150,160,166)
    DD.append(rolvorm(40,'trommel',Z,36.4,94,36.4,126,naad=6,onder=(5,4,24,(-1,0)),boven_=(41,4,24,(-1,0)),kunst=kunst_rol(rol('trommel',kies('(trommel|ridderbasis$|ridderbasis_band|ridderbasis_sier)',lambda C:C[:,2]<126.3),Z,36.4,0,94,126,groen))))
    DD.append(schijf(41,'deksel van de trommel',Z,126,36.8,lambda X,Y:np.array(groen,float)*(1-.25*np.clip((np.hypot(X-Z[0],Y-Z[1])-35.6)/1.2,0,1))[...,None]))
    DD.append(rolvorm(42,'schacht',Z,20.5,126,20.5,208,naad=6,onder=(41,4,12,(-1,0)),boven_=(47,4,12,(1,.28)),N=72,kunst=kunst_vlak(rol('schacht',kies('(ridderbasis_band|schacht)',lambda C:np.hypot(C[:,0]-66,C[:,1]-75)<24),Z,20.5,0,126,208,groen),-20,126.5,202)))
    RZ=126;RH=.957
    for nr,key,nm in((43,'1','ridder schuin voor'),(44,'2','ridder voor'),(45,'3','ridder links'),(46,'4','ridder achter')):
        m=next(q for q in scene(lambda n:n=='ridder_'+key));A=np.array(m['m']);v=A[:2,3]-Z;az=math.degrees(math.atan2(v[0],-v[1]));r=blik(az)[1][:2];nn=-blik(az)[0][:2];uu=float(np.array(Z)@r)
        def deel(C):
            w=C[:,:2]-np.array(Z);return ((w@nn)>31)&(np.abs(w@r)<17)
        M=kies('ridder_'+key)+kies('ridderbasis(_blad)?$',deel);DD.append(figuur(nr,nm,M,az,Z,30,(uu-20,uu+20,RZ,RZ+90),41,schaal=RH,voet=(2.8,5),voetdelen=[(uu-9,uu+9)],bij=[(uu-9,uu+9,RZ,RZ+1.6)],vulling=(74,56,28)));DD[-1].az=az
    DD.append(rolvorm(47,'onderkant van de leeuwenschaal',Z,20.9,208,48.6,216.4,naad=4.6,boven_=(48,3.2,24,(58.6-48.9,16.6)),kunst=kunst_ring(boven('schaalonder',kies('schaal',lambda C:C[:,2]<233),nb(60),onder=True),Z)))
    DD.append(rolvorm(48,'rand van de leeuwenschaal',Z,48.9,216.4,58.6,233,naad=6,boven_=(49,4,24,(-1,0)),kunst=kunst_rol(rol('schaalrand',kies('schaal'),Z,57,0,216.4,233))))
    ps=boven('schaalboven',kies('schaal(_lijst)?$'),nb(60))
    def schaal(X,Y):
        r=np.hypot(X-Z[0],Y-Z[1]);c=np.array(KLEUR[(143,151,155)],float)*(1.02-.10*np.clip((r-46)/8,0,1))[...,None];gd=np.array(KLEUR[(185,146,63)],float)*(1-.35*(np.abs(r-56.6)<.5))[...,None];return np.where((r>54.2)[...,None],gd*np.where(np.abs(r-54.3)<.35,.6,1)[...,None],c)
    DD.append(schijf(49,'bovenkant van de leeuwenschaal',Z,233,59,schaal))
    DD.append(rolvorm(50,'zuil achter de wapens',Z,24,233,24,284.6,naad=6,onder=(49,4,12,(-1,0)),boven_=(57,4,12,(1,.4)),kunst=kunst_vlak(rol('kern',kies('wapenkern'),Z,24,0,233,284.6,zinkk),165,233.5,284)))
    for nr,k,nm,az in((51,'nl','wapen van Nederland',-45),(52,'keulen','wapen van Keulen',195),(53,'vs','wapen van de Verenigde Staten',75)):
        r=blik(az)[1][:2];uu=float(np.array(Z)@r);DD.append(figuur(nr,nm,kies('wapen_'+k),az,Z,37.5,(uu-31,uu+31,233,291),49,schaal=.97,voet=(3.6,4.5),voetdelen=[(uu-15,uu+15)],vulling=(80,60,28),gat=9));DD[-1].az=az
    for nr,k,az,ri in((54,'1',45,-1),(55,'2',0,-1),(56,'3',90,-1)):
        D0=np.array({'1':(-.7071,-.7071),'2':(-1,0),'3':(0,-1)}[k]);r=blik(az)[1][:2];sg=1 if D0@r>0 else -1;uu=float(np.array(Z)@r)
        lo,hi=sorted((uu+sg*43.5,uu+sg*61));DD.append(figuur(nr,'dierenkop',kies('drakenkop_'+k),az,Z,0,(lo,hi,232.6,249),49,voet=(2.8,2.8),bij=[(uu+sg*52-6,uu+sg*52+6,232.6,235)],voetdelen=[(uu+sg*52-6,uu+sg*52+6)],vulling=(110,80,34),glad=.6,marge=1.5));DD[-1].az=az
    DD.append(rolvorm(57,'onderkant van het reservoir',Z,24.4,284.6,45.2,292,naad=6,boven_=(58,3.2,24,(10,17)),kunst=kunst_ring(boven('resonder',kies('reservoir$',lambda C:C[:,2]<300),nb(56),onder=True),Z)))
    DD.append(rolvorm(58,'rand van het reservoir',Z,45.5,292,55.6,309,naad=6,boven_=(59,4,24,(-33,18)),kunst=kunst_rol(rol('resrand',kies('(reservoir|leeuwenkop)'),Z,54,0,292,309))))
    DD.append(rolvorm(59,'deksel van het reservoir',Z,56,309,18.4,328,naad=6,kunst=kunst_ring(boven('deksel',kies('deksel',lambda C:C[:,2]<331),nb(57)),Z)))
    DD.append(rolvorm(60,'zuiltjes onder de vrouw',Z,18,328,18,347,N=36,naad=5,onder=(59,3,12,(1,-.5)),boven_=(61,3.2,12,(-1,0)),kunst=kunst_rol(rol('tafel',kies('deksel',lambda C:np.hypot(C[:,0]-66,C[:,1]-75)<23),Z,18,0,328,347,(84,94,98)))))
    DD.append(schijf(61,'plateau onder de vrouw',Z,347,20,lambda X,Y:np.array(KLEUR[(143,151,155)],float)*(1.03-.25*(np.abs(np.hypot(X-Z[0],Y-Z[1])-18.6)<.5))[...,None]))
    az=-45;r=blik(az)[1][:2];uu=float(np.array(Z)@r);DD.append(figuur(62,'vergulde vrouw met spons',kies('maagd'),az,Z,0,(uu-18,uu+18,347,446),61,voet=(4.5,4.5),voetdelen=[(uu-8.5,uu+8.5)],bij=[(uu-9.5,uu+9.5,347,349)],vulling=(110,80,34)));DD[-1].az=az
    # 63 en 64 zuiltjes met leeuwen en reling
    for nr,q,nm,az,dist in((63,'v','zuiltjes, leeuwen en reling voor',0,-VX),(64,'l','zuiltjes, leeuwen en reling links',-90,-LX)):
        cs=(-118,-38,42,122) if q=='v' else (-117.9,-37.3,42,121.3);e0,e1=cs[0]-7,cs[-1]+7;b=(e0-(28 if q=='v' else 0),e1,8,119);xs=cs[0]-6.4
        bij=[(cs[0],cs[-1],108.6,113)]+[(c-5.9,c+5.9,8,25) for c in cs]+[(c-5,c+5,24,88) for c in cs]
        if q=='v':xt=xs-13.6;bij+=[(xt-7.6,cs[0],108.6,113)]
        D=figuur(nr,nm,kies(f'(zuil_rood|zuil_goud|leeuw|stang)_{q}\\d?$')if q=='v' else kies('(zuil_rood|zuil_goud|leeuw)_l\\d$|stang_l$'),az,(0,0),dist,b,1,voet=(3.6,4.6),voetdelen=[(c-6,c+6) for c in cs],bij=bij,vouw='boven',vulling='zuil',glad=1.3,rand=.35);D.cs=cs
        if q=='v':
            # het schuine stuk reling op de hoek
            v,w=D.kort;a,c=D.x(xs),D.x(xt);P=D.vl[v]['P'];lo=P[:,0].min();y0,y1=P[:,1].min(),P[:,1].max()
            for i,sp in((v,lambda P:np.array(P,float)),(w,lambda P:D.spie(np.array(P,float)))):
                hi=P[:,0].max();D.vl[i]['P']=sp([(a,y0),(hi,y0),(hi,y1),(a,y1)]);sg=1 if i==v else -1
                j=D.vlak(sp([(c,y0),(a,y0),(a,y1),(c,y1)]),i,tuple(sp([(a,y0),(a,y1)])),56.1*sg);D.vlak(sp([(lo,y0),(c,y0),(c,y1),(lo,y1)]),j,tuple(sp([(c,y0),(c,y1)])),33.9*sg,'reling',64)
            t0,t1=(119-113.6)*S,(119-108)*S;D.vouw+=[((a,t0),(a,t1),'berg'),((c,t0),(c,t1),'berg')];D.reling=(D.x(xt-7.6),c,t0+.2,t1-.2)
        DD.append(D)
    X={d.nr:d for d in DD}
    # plaatsen aangeven: dunne lijn net binnen de plek waar het volgende deel komt
    kr=lambda d,as_,r,t:d.merk.append(('cirkel',d.plek(*as_),r*S-.45,t))
    for i,q in enumerate(('vl','vr','al')):
        n=10+10*i;a=STANDS[q];kr(X[5],a,17.6,n);kr(X[n+1],a,44.4,n+2);kr(X[n+3],a,41.2,n+4);kr(X[n+5],a,8,n+6)
    kr(X[5],Z,36.4,40);kr(X[41],Z,20.5,42);kr(X[49],Z,24,50)
    for n in(6,7,8,9):
        u0,u1,d0,d1,r,nn=X[n].merkvak;P=[X[5].plek(*(r[:2]*u+nn[:2]*d)) for u,d in((u0+1,d0+1),(u1-1,d0+1),(u1-1,d1-1),(u0+1,d1-1))];X[5].merk.append(('vlak',np.array(P),None,n))
    p=X[1].plek;X[1].merk.append(('vlak',np.array([p(-W+1,-W+1),p(W-1,-W+1),p(W-1,W-1),p(-W+1,W-1)]),None,'2 en 3'));X[1].merk.append(('vlak',np.array([p(-23,-23),p(23,-23),p(23,23),p(-23,23)]),None,4))
    for n,ds in((63,VX),(64,LX)):
        for c in X[n].cs:
            a,b=ds-4,ds+4.6/S*0+5.5;q=[(c-5.2,a-1.6),(c+5.2,a-1.6),(c+5.2,b),(c-5.2,b)] if n==63 else [(a-1.6,-c-5.2),(b,-c-5.2),(b,-c+5.2),(a-1.6,-c+5.2)];X[1].merk.append(('vlak',np.array([p(*t) for t in q]),None,n))
    for host,ns in((41,(43,44,45,46)),(49,(51,52,53,54,55,56)),(61,(62,))):
        for n in ns:
            D=X[n];M=D.standen()
            for f,m in zip(D.vl,M):
                if f['s']=='plak':
                    Q=np.array([(m@np.r_[pl3(t),1])[:2]/S for t in f['P']]);c=Q.mean(0);Q=c+(Q-c)*.84;X[host].merk.append(('vlak',np.array([X[host].plek(*t) for t in Q]),None,n if f is D.vl[2] else ''))
    return DD

# ---------- vellen indelen ----------
VELLEN=[('Voetplaat en vrouw',[1,4,62,54,55,56]),('Wanden en flessen',[2,3,6]),('Toonbank en flessen',[5,7,8,9]),('Zuiltjes, reling en ridder',[63,64,43]),
        ('Standaards linksvoor en rechtsvoor',[*range(10,19),*range(20,29)]),('Standaard linksachter, trommel en ridders',[*range(30,39),40,41,42,44,45,46]),
        ('Leeuwenschaal, wapens en reservoir',[47,48,49,50,51,52,53,57,58,59,60,61])]
KADER=(72,37)            # titelblokje op elk vel, in mm
Q=4                      # rasterpunten per mm bij het indelen
def draai(P,h):c,s=[(1,0),(0,1),(-1,0),(0,-1)][h];P=np.asarray(P,float);return np.stack([c*P[...,0]-s*P[...,1],s*P[...,0]+c*P[...,1]],-1)
def masker(PP,W_,H_,q):
    im=Image.new('1',(int(math.ceil(W_*q)),int(math.ceil(H_*q))))
    for P in PP:ImageDraw.Draw(im).polygon([tuple(t*q) for t in np.asarray(P)],fill=1,outline=1)
    return np.asarray(im)
def indelen(DD,ids,lucht=1.6,poging=60):
    """Legt onderdelen zonder overlap op een vel. Geeft {nr:(draaiing,dx,dy)} of None; nr 0 is het titelblokje."""
    X={d.nr:d for d in DD};vorm={n:X[n].omtrek for n in ids};vorm[0]=[rechthoek(0,0,*KADER)];w,h=A4[0]-2*RAND,A4[1]-2*RAND;gw,gh=int(w*Q),int(h*Q);opp={n:abs(oppervlak(np.asarray(v[0]))) for n,v in vorm.items()};opp[0]=1e4 if len(ids)<9 else opp[0]
    rng=np.random.default_rng(7);beste=None;sg=int(math.ceil(lucht*Q));M={}
    for n,v in vorm.items():
        for h_ in range(4):
            P=[draai(p,h_) for p in v];a=np.concatenate(P);lo=a.min(0);P=[p-lo+1/Q for p in P];hi=np.concatenate(P).max(0)+1/Q
            if hi[0]>w+.6 or hi[1]>h+.6:continue
            m=masker(P,hi[0]+.3,hi[1]+.3,Q);m=m[:gh,:gw];M[n,h_]=(m,_dil(np.pad(m,sg),sg),lo)
    F=(gh+2*sg+2,gw+2*sg+2);F=tuple(next(q for q in(768,800,864,900,960,1024,1152,1200,1280,1440,2048) if q>=x+8) for x in F)
    fc={}
    for t in range(poging):
        sl=sorted(vorm,key=lambda n:-opp[n]*(1 if t==0 else rng.uniform(.6,1.5)));bezet=np.zeros((gh,gw),bool);R={};ok=True
        for n in sl:
            fb=np.fft.rfft2(bezet.astype('f4'),F);kand=None
            for h_ in range(4):
                if (n,h_) not in M:continue
                if (n,h_) not in fc:fc[n,h_]=np.conj(np.fft.rfft2(M[n,h_][1].astype('f4'),F))
                m=M[n,h_][0];c=np.fft.irfft2(fb*fc[n,h_],F);H_,W_=gh-m.shape[0]+1,gw-m.shape[1]+1;iy=(np.arange(H_)-sg)%F[0];ix=(np.arange(W_)-sg)%F[1];vrij=c[np.ix_(iy,ix)]<.5
                if not vrij.any():continue
                yy,xx=np.nonzero(vrij);sc=(yy+m.shape[0])*1.+(xx+m.shape[1])*(.35 if t%2 else .9)+.0*yy;i=int(sc.argmin())
                if kand is None or sc[i]<kand[0]:kand=(sc[i],h_,yy[i],xx[i])
            if kand is None:ok=False;break
            _,h_,y,x=kand;m,_,lo=M[n,h_];bezet[y:y+m.shape[0],x:x+m.shape[1]]|=m;R[n]=(h_,RAND+x/Q-lo[0]+1/Q,RAND+y/Q-lo[1]+1/Q)
        if ok:
            u=np.nonzero(bezet.any(1))[0].max()
            if beste is None or u<beste[0]:beste=(u,R)
            if t>=2:break
    if beste is None:return None
    return beste[1]
def plaatsing(DD):
    R=[];X={d.nr:d for d in DD}
    for t,ids in VELLEN:
        f=os.path.join(TMP,'vel-'+hashlib.md5(repr([(n,[np.round(p,1).tolist() for p in X[n].omtrek]) for n in ids]+[KADER,Q]).encode()).hexdigest()[:14]+'.json')
        if os.path.exists(f):R.append({int(k):tuple(v) for k,v in json.load(open(f)).items()});continue
        r=indelen(DD,ids);print('vel',t,'past' if r else 'PAST NIET',flush=True)
        if r is None:raise SystemExit('indeling lukt niet')
        # het geheel midden op het vel
        a=np.concatenate([draai(p,r[n][0])+r[n][1:] for n in r for p in (X[n].omtrek if n else [rechthoek(0,0,*KADER)])]);d=(np.array(A4)-a.max(0)-a.min(0))/2;R.append({n:(int(q[0]),float(q[1]+d[0]),float(q[2]+d[1])) for n,q in r.items()});json.dump(R[-1],open(f,'w'))
    return R
def naar(P,pl):return draai(P,pl[0])+np.array(pl[1:])

# ---------- vellen kleuren en tekenen ----------
def raster(DD,plek):
    """Kleurbeeld van een vel op 300 dpi, zonder lijnen."""
    W_,H_=round(A4[0]*PX),round(A4[1]*PX);im=np.full((H_,W_,3),255.);X={d.nr:d for d in DD}
    for n,pl in plek.items():
        if not n:continue
        D=X[n];L=D.kunst
        for ronde in(0,1):   # eerst een randje overvulling, dan het vlak zelf
            for P,f in L:
                q=naar(P,pl)*PX;ex=(getattr(D,'ruim',.45) if ronde==0 else 0)*PX;x0,y0=np.maximum(np.floor(q.min(0)-ex-2),0).astype(int);x1,y1=np.minimum(np.ceil(q.max(0)+ex+2),(W_,H_)).astype(int);I=Image.new('L',(x1-x0,y1-y0));ImageDraw.Draw(I).polygon([tuple(t-(x0,y0)) for t in q],fill=1)
                m=np.asarray(I)>0
                if ex:m=_dil(m,int(round(ex)))
                yy,xx=np.nonzero(m);p=np.stack([(xx+x0+.5)/PX-pl[1],(yy+y0+.5)/PX-pl[2]],-1);p=draai(p,(4-pl[0])%4);im[yy+y0,xx+x0]=f(p[:,0],p[:,1])
    return Image.fromarray(np.clip(im,0,255).astype('uint8'))
def cijfers(x,n=2):return f'{x:.{n}f}'
def pad(P,dicht=False):
    P=np.asarray(P);return 'M'+'L'.join(f'{x:.2f} {y:.2f}' for x,y in P)+('Z' if dicht else '')
STIJL='''@font-face{font-family:Kop;src:url(%s)}@font-face{font-family:Tekst;src:url(%s)}@font-face{font-family:Tekst;font-weight:700;src:url(%s)}
@page{size:210mm 297mm;margin:0}*{box-sizing:border-box}html,body{margin:0;-webkit-print-color-adjust:exact;print-color-adjust:exact}.vel{position:relative;width:210mm;height:297mm;overflow:hidden;break-after:page;background:#fff}.vel:last-child{break-after:auto}
.vel>img,.vel>svg{position:absolute;left:0;top:0;width:210mm;height:297mm}text{font-family:Tekst;fill:#222}.kop{font-family:Kop}
.uitleg{padding:13mm 14mm;font:3.55mm/1.36 Tekst;color:#24211c}.uitleg h1{font:9.4mm/1 Kop;margin:0 0 1.6mm;color:#7d2a20}.uitleg h2{font:5.4mm/1.1 Kop;margin:0 0 1mm;color:#1f5b48}.uitleg p{margin:0 0 1.7mm}.in{font-size:4.05mm;line-height:1.34}
.st{display:grid;grid-template-columns:1fr 1fr;gap:4mm 6mm}.st>div{break-inside:avoid}.st img{width:100%%;height:68mm;object-fit:contain;display:block;background:#f4efe4;border-radius:1mm;margin-bottom:1.3mm}.st b.n{display:inline-block;background:#7d2a20;color:#fff;border-radius:9mm;min-width:5.4mm;height:5.4mm;line-height:5.2mm;text-align:center;margin-right:1mm}
'''
def dataurl(f,t):return f'data:{t};base64,'+base64.b64encode(open(f,'rb').read()).decode()
def stijl():
    d=os.path.join(HOOFD,'site','fonts');return STIJL%tuple(dataurl(os.path.join(d,f),'font/woff2') for f in('grenze-latin-700-normal.woff2','alegreya-sans-latin-400-normal.woff2','alegreya-sans-latin-700-normal.woff2'))
def tekst(x,y,t,g,draai_=0,vet=1,kleur='#222',anker='middle',kl=''):
    return f'<text x="{x:.2f}" y="{y:.2f}" font-size="{g:.2f}" text-anchor="{anker}" {"font-weight=700" if vet else ""} class="{kl}" style="fill:{kleur}"'.replace('font-weight=700','font-weight="700"')+(f' transform="rotate({draai_:.1f} {x:.2f} {y:.2f})"' if draai_ else '')+f'>{t}</text>'
def kader(pl,nr,tot,titel,noot=''):
    w,h=KADER;d=pl[0]*90;s=f'<g transform="translate({pl[1]:.2f} {pl[2]:.2f}) rotate({d})">';s+=f'<rect x=".3" y=".3" width="{w-.6}" height="{h-.6}" fill="#fbf7ec" stroke="#7d2a20" stroke-width=".35"/><rect x="1.1" y="1.1" width="{w-2.2}" height="{h-2.2}" fill="none" stroke="#7d2a20" stroke-width=".12"/>'
    s+=tekst(3.4,6.6,'Arnhemsche Eau de Cologne-fontein',4.7,0,0,'#7d2a20','start','kop')+tekst(3.4,10.6,f'Blad {nr} van {tot}: {titel.lower() if titel[0]!="D" else titel[0].lower()+titel[1:]}',2.75,0,1,'#222','start')
    y=14.6;st='fill="none" stroke="#111" '
    for i,(a,b,l) in enumerate((('stroke-width=".28"','','knippen'),('stroke-width=".2" stroke-dasharray="1.5 .8"','','vouw van je af'),('stroke-width=".2" stroke-dasharray="2 .6 .3 .6"','','vouw naar je toe'))):x=(3.4,20.6,44)[i];s+=f'<path d="M{x} {y}h7" {st}{a}/>'+tekst(x+7.7,y+.8,l,2.15,0,0,'#222','start')
    y=18.6;s+=f'<rect x="3.4" y="{y-1.6}" width="7" height="2.9" fill="#dcdcdc" stroke="#111" stroke-width=".15"/>'+tekst(6.9,y+.7,'12',2.1)+tekst(11.4,y+.7,'lijm: plak dit aan deel 12',2.25,0,0,'#222','start')+f'<circle cx="46" cy="{y-.1}" r="1.9" fill="#fff" stroke="#111" stroke-width=".2"/>'+tekst(46,y+.7,'12',2.1)+tekst(49,y+.7,'nummer van dit deel',2.25,0,0,'#222','start')
    for i,l in enumerate((noot or 'Schaal circa 1:22,5. Print op 100%, op karton van 160 tot 200 gram.').split('|')):s+=tekst(3.4,23.6+i*2.7,l,2.25,0,0,'#222','start')
    y=h-6.2;s+=f'<path d="M3.4 {y}h50'+''.join(f'M{3.4+i*5} {y}v{-2.2 if i%2==0 else -1.3}' for i in range(11))+f'" {st}stroke-width=".2"/>'
    for i in range(0,6):s+=tekst(3.4+i*10,y+2.7,str(i),2.2,0,0)
    return s+tekst(56,y+.2,'Dit is 5 cm.',2.25,0,1,'#222','start')+tekst(56,y+2.8,'Meet het na.',2.25,0,0,'#222','start')+'</g>'
def svg(DD,plek,nr,tot,titel,noot=''):
    X={d.nr:d for d in DD};s='';lab=[];vol=masker([naar(p,pl) for n,pl in plek.items() for p in (X[n].omtrek if n else [rechthoek(0,0,*KADER)])],*A4,Q);vol=vol.copy()
    for n,pl in plek.items():   # bij een dubbel figuur mag het nummer in het witte deel van zijn eigen vakje
        if n and X[n].info=='dubbel':vol&=~masker([naar(p,pl) for p in X[n].omtrek],*A4,Q);vol|=_dil(masker([naar(p,pl) for p in X[n].vast+[q[0] for q in X[n].plak]],*A4,Q),int(1.1*Q))
    b=int(RAND*Q);vol[:b]=1;vol[-b:]=1;vol[:,:b]=1;vol[:,-b:]=1
    for n,pl in plek.items():
        if not n:s+=kader(pl,nr,tot,titel,noot);continue
        D=X[n];f=lambda P:naar(np.asarray(P,float),pl)
        for P,t,l,dr in D.plak:
            R=f(P);s+=f'<path d="{pad(R,1)}" fill="#dcdcdc"/>'
        for P,t,l,dr in D.plak:
            if not t:continue
            R=f(P);c=R.mean(0);e=f(np.array(l[1]))-f(np.array(l[0]));h=math.degrees(math.atan2(e[1],e[0]));h=(h+90)%180-90;e/=np.linalg.norm(e);no=np.array([-e[1],e[0]]);dp=np.ptp(R@no);br=np.ptp(R@e);w=.52*len(t);g=min(2.3,dp*.62,br*.62/w)
            # bij een gebogen plakrand: zet het nummer drie keer, op de rand zelf
            if dr=='langs' and br>24:
                n_=len(R)//2;pts=[c+e*br*k for k in(-.3,0,.3)]
            else:pts=[c]
            for c in pts:a=math.radians(h);s+=tekst(c[0]-math.sin(a)*g*.34,c[1]+math.cos(a)*g*.34,t,g,h)
        for soort,P,r,t in D.merk:
            st='fill="none" stroke="#fff" stroke-width=".42" opacity=".75"';s2='fill="none" stroke="#333" stroke-width=".14"'
            if soort=='cirkel':c=f(P);s+=f'<circle cx="{c[0]:.2f}" cy="{c[1]:.2f}" r="{r:.2f}" {st}/><circle cx="{c[0]:.2f}" cy="{c[1]:.2f}" r="{r:.2f}" {s2}/>';g=min(4,r*.8)
            else:R=f(P);c=R.mean(0);s+=f'<path d="{pad(R,1)}" {st}/><path d="{pad(R,1)}" {s2}/>';g=min(4,min(np.ptp(R[:,0]),np.ptp(R[:,1]))*.62)
            t=str(t)
            if t:
                if soort!='cirkel' and np.ptp(R[:,0])>100 and np.ptp(R[:,1])>100:c=np.array([c[0],R[:,1].min()+6])
                s+=f'<g style="paint-order:stroke" stroke="#fff" stroke-width=".5" stroke-linejoin="round">'+tekst(c[0],c[1]+g*.34,t,g)+'</g>'
        for a,b_,k in D.vouw:
            P=f(np.array(a) if b_ is None else np.array([a,b_]));s+=f'<path d="{pad(P)}" fill="none" stroke="#fff" stroke-width=".3" opacity=".55"/><path d="{pad(P)}" fill="none" stroke="#111" stroke-width=".17" stroke-dasharray="{"1.5 .8" if k=="berg" else "2 .6 .3 .6"}"/>'
        for P,vol_ in D.knip:s+=f'<path d="{pad(f(P))}" fill="none" stroke="#111" stroke-width="{.24 if vol_ else .14}" stroke-linecap="round" stroke-linejoin="round"/>'
    # nummerbolletjes in het wit naast elk deel, met een lijntje naar het deel
    rand={n:fijn(np.concatenate([naar(p,pl) for p in X[n].omtrek]),.5) for n,pl in plek.items() if n}
    for n in sorted(rand,key=lambda n:len(rand[n])):
        R=rand[n];ander=np.concatenate([q for k,q in rand.items() if k!=n]+[np.zeros((1,2))]);beste=None
        for r in(2.4,2.1,1.8,1.5):
            vrij=~_dil(vol,int((r+.3)*Q));yy,xx=np.nonzero(vrij)
            if not len(xx):continue
            C=np.stack([xx,yy],-1)/Q;lo,hi=R.min(0)-9,R.max(0)+9;C=C[((C>lo)&(C<hi)).all(1)]
            if not len(C):continue
            C=C[::max(1,len(C)//2500)];de=np.sqrt(((C[:,None]-R[None])**2).sum(-1)).min(1);da=np.array([np.sqrt(((ander-c)**2).sum(1)).min() for c in C]);sc=np.where(de<r+5,de*1.2+2.2*np.clip(de-da+1.5,0,9),99);i=int(sc.argmin())
            if sc[i]<99 and (beste is None or sc[i]+(2.4-r)*3<beste[0]):beste=(sc[i]+(2.4-r)*3,C[i],r)
        if beste is None:print('geen plek voor nummer',n);continue
        _,c,r=beste;x,y=c;p=R[int(((R-c)**2).sum(1).argmin())];e=p-c;l=np.linalg.norm(e);p=p+e/l*.5
        vol|=masker([np.array([[x+(r+.3)*math.cos(q),y+(r+.3)*math.sin(q)] for q in np.linspace(0,6.283,24)])],vol.shape[1]/Q,vol.shape[0]/Q,Q);s+=f'<path d="{pad([c,p])}" stroke="#111" stroke-width=".3"/><circle cx="{p[0]:.2f}" cy="{p[1]:.2f}" r=".32" fill="#111"/><circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="#fff" stroke="#111" stroke-width=".22"/>'+tekst(x,y+r*.37,str(n),r*1.12)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {A4[0]} {A4[1]}">{s}</svg>'

# ---------- controle: vouwen in de computer ----------
def pd(p,A,B,C):
    """afstand van punt p tot driehoeken A,B,C (arrays)"""
    n=np.cross(B-A,C-A);nn=np.linalg.norm(n,axis=1);ok=nn>1e-9;A,B,C,n=A[ok],B[ok],C[ok],n[ok]/nn[ok,None];h=((p-A)*n).sum(1);q=p-h[:,None]*n;bin_=np.ones(len(A),bool);d=np.full(len(A),1e9)
    for a,b in((A,B),(B,C),(C,A)):
        e=b-a;bin_&=(np.cross(e,q-a)*n).sum(1)>=-1e-9;t=np.clip(((p-a)*e).sum(1)/(e*e).sum(1),0,1);d=np.minimum(d,np.linalg.norm(p-a-t[:,None]*e,axis=1))
    return np.where(bin_,np.minimum(d,np.abs(h)),d).min()
def fijn(P,st=.4):
    U=[]
    for a,b in zip(P,np.roll(P,-1,0)):n=int(np.linalg.norm(b-a)/st)+1;U.append(a+(b-a)*np.arange(n)[:,None]/n)
    return np.concatenate(U)
def driehoeken(D):
    A=[]
    for f,m in zip(D.vl,D.standen()):
        if f['s']!='vlak':continue
        P=np.array([(m@np.r_[pl3(t),1])[:3] for t in f['P']]);A+=[(P[0],P[i],P[i+1]) for i in range(1,len(P)-1)]
    return [np.array(x) for x in zip(*A)]
def controle(DD,PL):
    X={d.nr:d for d in DD};R={};fout=[];mx=[]
    # 1 naden van kokers en kegels: papiermaat tegen berekende omtrek, en de kier na het rollen
    naad=0;om=0
    for D in DD:
        if not hasattr(D,'rolmaat'):continue
        for a,b in D.rolmaat.values():om=max(om,abs(a-b))
        M=D.standen();N=D.N
        for v in(0,1):
            a=(M[0]@np.r_[pl3(D.g(0,v)),1])[:3];b=(M[N-1]@np.r_[pl3(D.g(1,v)),1])[:3];naad=max(naad,np.linalg.norm(a-b))
    R['grootste kier in een rolnaad (mm)']=naad;R['grootste verschil omtrek papier en berekend (mm)']=om
    # 2 delen die op of in elkaar passen: rand tegen rand
    G=[]
    for D in DD:
        M=D.standen()
        for f,m in zip(D.vl,M):
            if f['s'] not in('plak','reling') or f['doel'] not in X:continue
            if f['doel']==D.nr and hasattr(D,'rolmaat'):continue
            T_=X[f['doel']]
            if not hasattr(T_,'_dr'):T_._dr=driehoeken(T_)
            P=np.array([(m@np.r_[pl3(t),1])[:3] for t in f['P']])
            if f['s']=='reling':
                Y=np.array([(P[0]+P[3])/2,(P[1]+P[2])/2]);G+=[(pd(y,*T_._dr),D.nr,f['doel']) for y in Y];continue
            if f['doel']==D.nr:continue
            for p in (P[2:],)[0]:G.append((pd(p,*T_._dr),D.nr,f['doel']))
            G.append((pd(P[:2].mean(0),*T_._dr),D.nr,f['doel']))
    G.sort(reverse=True);R['plakranden getoetst']=len(G);R['grootste afstand plakrand tot het deel waar hij aan komt (mm)']=G[0][0];R['drie grootste']=[(round(float(a),2),b,c) for a,b,c in G[:3]]
    per={}
    for a,b,c in G:per.setdefault((b,c),a)
    R['per verbinding']={f'{b}-{c}':round(float(a),2) for (b,c),a in per.items()}
    # 3 vellen: marge, overlap, onderlinge afstand
    q=10;marge=1e9;over=0;lucht=1e9
    for pl in PL:
        MM=[]
        for n,p in pl.items():
            O=[naar(t,p) for t in (X[n].omtrek if n else [rechthoek(0,0,*KADER)])];a=np.concatenate(O);marge=min(marge,a.min(),(np.array(A4)-a.max(0)).min());MM.append(masker(O,*A4,q))
        over+=int((np.sum(MM,axis=0)>1).sum())
        RD=[fijn(np.concatenate([naar(t,p) for t in (X[n].omtrek if n else [rechthoek(0,0,*KADER)])])) for n,p in pl.items()]
        for i,a in enumerate(RD):
            for b in RD[:i]:
                if (np.maximum(a.min(0)-b.max(0),b.min(0)-a.max(0))<4).all():lucht=min(lucht,np.sqrt(((a[:,None]-b[None])**2).sum(-1)).min())
    R['kleinste marge tot de papierrand (mm)']=float(marge);R['overlappende rasterpunten (0,1 mm)']=over;R['kleinste ruimte tussen twee delen (mm)']=float(lucht)
    # 4 geen enkel deel vouwt door zijn eigen plakranden heen: overlap binnen een uitslag
    krimp=lambda m:np.asarray(Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.MinFilter(5)))>0
    for D in DD:
        PP=[f['P'] for f in D.vl if f['s']=='plak'] if not hasattr(D,'rolmaat') else [p[0] for p in D.plak]
        if not PP or D.info=='dubbel':continue
        al=np.concatenate(D.omtrek+PP);a=al.min(0)-1;h=al.max(0)-a+1;tel=krimp(masker([p-a for p in D.vast],*h,q)).astype(int) if D.nr not in(1,5) else krimp(masker([D.vl[0]['P']-a],*h,q)).astype(int)
        for i,P in enumerate(PP):
            m=krimp(masker([np.asarray(P)-a],*h,q))
            if (tel[m]>0).any():fout.append((D.nr,i))
            tel+=m
    R['plakranden die op het vel over een ander stuk van hetzelfde deel vallen']=len(fout);R['welke']=fout[:12]
    P=np.concatenate([np.concatenate(driehoeken(D)) for D in DD]);R['maten gebouwd (mm)']=[round(float(t),1) for t in P.max(0)-P.min(0)];R['aantal delen']=len(DD);R['aantal vellen']=len(PL)
    return R

# ---------- beeld van de gevouwen delen ----------
def verzamel(DD,PL,rasters,alleen=None,schuif=None):
    A=[]
    pv={n:(i,pl) for i,p in enumerate(PL) for n,pl in p.items() if n}
    for D in DD:
        if alleen and D.nr not in alleen:continue
        i,pl=pv[D.nr];d=np.array(schuif.get(D.nr,(0,0,0)) if schuif else (0,0,0),float)
        for f,m in zip(D.vl,D.standen()):
            P=np.array([(m@np.r_[pl3(t),1])[:3] for t in f['P']])+d;U=naar(f['P'],pl)*PX;n=(m[:3,:3]@[0,0,1.])
            if f['s']=='plak':P=P-n*(.35 if hasattr(D,'rolmaat') else .12)
            for k in range(1,len(P)-1):A.append((P[[0,k,k+1]],U[[0,k,k+1]],n,i,D.info=='dubbel' and f['s']!='plak'))
    return A
def zmaskers(DD,PL):
    """waar op elk vel karton overblijft bij de dubbele figuren"""
    R=[];X={d.nr:d for d in DD}
    for p in PL:
        im=Image.new('1',(round(A4[0]*PX),round(A4[1]*PX)));d=ImageDraw.Draw(im)
        for n,pl in p.items():
            if n and X[n].info=='dubbel':
                for P in X[n].vast:d.polygon([tuple(t) for t in naar(P,pl)*PX],fill=1)
                for P in X[n].gaten:d.polygon([tuple(t) for t in naar(P,pl)*PX],fill=0)
        R.append(np.asarray(im))
    return R
def rasteriseer(A,W_,H_,proj,mask,diepte_alleen=False):
    Z=np.full((H_,W_),1e9);ID=np.full((H_,W_),-1);UV=np.zeros((H_,W_,2))
    for i,(P,U,n,vel,dub) in enumerate(A):
        s,w=proj(P);x0,y0=np.maximum(np.floor(s.min(0)),0).astype(int);x1,y1=np.minimum(np.ceil(s.max(0))+1,(W_,H_)).astype(int)
        if x1<=x0 or y1<=y0 or (w<=0).any():continue
        (ax,ay),(bx,by),(cx,cy)=s;d=(bx-ax)*(cy-ay)-(cx-ax)*(by-ay)
        if abs(d)<1e-9:continue
        yy,xx=np.mgrid[y0:y1,x0:x1]+.5;l1=((xx-ax)*(cy-ay)-(cx-ax)*(yy-ay))/d;l2=((bx-ax)*(yy-ay)-(xx-ax)*(by-ay))/d;l0=1-l1-l2;m=(l0>=-1e-7)&(l1>=-1e-7)&(l2>=-1e-7)
        if not m.any():continue
        iw=l0/w[0]+l1/w[1]+l2/w[2];z=1/iw;m&=z<Z[y0:y1,x0:x1]
        uv=((l0/w[0])[...,None]*U[0]+(l1/w[1])[...,None]*U[1]+(l2/w[2])[...,None]*U[2])*z[...,None]
        if dub:M=mask[vel];m&=M[np.clip(uv[...,1].astype(int),0,M.shape[0]-1),np.clip(uv[...,0].astype(int),0,M.shape[1]-1)]
        Z[y0:y1,x0:x1][m]=z[m];ID[y0:y1,x0:x1][m]=i;UV[y0:y1,x0:x1][m]=uv[m]
    return Z,ID,UV
def foto(DD,PL,rasters,mask,oog,doel,breedte,W_,H_,alleen=None,schuif=None,bg=(244,239,228),ss=2,grond=True):
    A=verzamel(DD,PL,rasters,alleen,schuif);W2,H2=W_*ss,H_*ss;oog=np.array(oog,float);doel=np.array(doel,float);f=doel-oog;af=np.linalg.norm(f);f/=af;r=np.cross(f,[0,0,1.]);r/=np.linalg.norm(r);u=np.cross(r,f);k=W2/breedte*af if breedte else 1
    if breedte==0:   # laat alles er net in passen
        B=np.concatenate([a[0] for a in A])-oog;w=B@f;X_,Y_=(B@r)/w,(B@u)/w;k=min(W2*.93/np.ptp(X_),H2*.93/np.ptp(Y_));mx,my=(X_.max()+X_.min())/2*k,(Y_.max()+Y_.min())/2*k
    else:mx=my=0
    def proj(P):q=P-oog;w=q@f;return np.stack([W2/2-mx+(q@r)/w*k,H2/2+my-(q@u)/w*k],-1),w
    if grond:
        g=600;G=np.array([[-g,-g,-.05],[g,-g,-.05],[g,g,-.05],[-g,g,-.05]]);A=A+[(G[[0,1,2]],np.zeros((3,2)),np.array([0,0,1.]),-1,False),(G[[0,2,3]],np.zeros((3,2)),np.array([0,0,1.]),-1,False)]
    Z,ID,UV=rasteriseer(A,W2,H2,proj,mask);hit=ID>=0;yy,xx=np.mgrid[:H2,:W2]+.5;D=f+((xx-W2/2+mx)/k)[...,None]*r-((yy-H2/2-my)/k)[...,None]*u;P=oog+D*Z[...,None]
    L=np.array([-.52,-.62,.9]);L/=np.linalg.norm(L);sr=np.cross(-L,[0,0,1.]);sr/=np.linalg.norm(sr);su=np.cross(sr,-L);B=np.concatenate([a[0] for a in A if a[3]>=0]);c=B.mean(0);R=np.abs(np.stack([(B-c)@sr,(B-c)@su])).max()+4;N=1500
    sp=lambda Q:(np.stack([N/2+((Q-c)@sr)/R*N/2,N/2-((Q-c)@su)/R*N/2],-1),500-((Q-c)@L))
    # schaduwkaart; w is hier vrijwel recht evenredig, dus de perspectiefdeling stoort niet zichtbaar
    SZ=rasteriseer([a for a in A if a[3]>=0],N,N,sp,mask)[0]
    n=np.array([a[2] for a in A])[np.clip(ID,0,None)];vel=np.array([a[3] for a in A])[np.clip(ID,0,None)];ach=(n*D).sum(-1)>0;n=np.where(ach[...,None],-n,n)
    q,w=sp((P+n*.35).reshape(-1,3));q=q.reshape(H2,W2,2);w=w.reshape(H2,W2);lit=np.zeros((H2,W2))
    for dx,dy in((-1.5,0),(1.5,0),(0,-1.5),(0,1.5),(0,0)):
        i=np.clip(np.nan_to_num(q[...,0]+dx),0,N-1).astype(int);j=np.clip(np.nan_to_num(q[...,1]+dy),0,N-1).astype(int);bu=(q[...,0]<0)|(q[...,0]>=N)|(q[...,1]<0)|(q[...,1]>=N);lit+=((w<SZ[j,i]+.45)|bu)/5
    lit=blur(lit,1.6*ss);C=np.full((H2,W2,3),255.)
    for i,im in enumerate(rasters):
        m=hit&(vel==i)&~ach;a=np.asarray(im);C[m]=a[np.clip(UV[m][:,1].astype(int),0,a.shape[0]-1),np.clip(UV[m][:,0].astype(int),0,a.shape[1]-1)]
    C[hit&ach&(vel>=0)]=(248,245,238);gr=vel<0;C[gr]=bg;zz=np.where(hit,Z,Z[hit].max());ao=np.ones(Z.shape);mm=af/k
    for s_ in(1.2,4):ao-=np.clip((zz-blur(zz,s_/mm))/(s_*2),0,.5)*.38*~gr
    I=np.where(gr,.80+.20*lit,.57*ao+.60*np.clip(n@L,0,1)*lit+.10*np.clip(n@np.array([.6,-.6,.3]),0,1));C=np.where(hit[...,None],C*np.clip(I,0,1.12)[...,None],np.array(bg,float))
    I=Image.fromarray(np.clip(C,0,255).astype('uint8'));return I.resize((W_,H_),Image.LANCZOS)

# ---------- uitleg, PDF en voorbeelden ----------
def uitleg(F,tot,maat):
    van=lambda a,b:','.join(map(str,range(a,b+1)))
    st=[('De voet','Vouw de rand van de voetplaat (1) om en plak de hoeken. Plak de wanden (2 en 3) aan elkaar tot een vierkant. Zet het vierkant op de voetplaat, met de letters voor en links. Plak de steunkoker (4) in het midden.'),
        ('De toonbank en de flessen','Vouw de rand van de toonbank (5) om en plak hem op de wanden. Maak de vier bakjes met flessen (6 tot en met 9). Zet ze op hun nummer langs de rand.'),
        ('Een standaard','Rol en plak de voet, de twee flessenranden en de delen van de kom. Stapel van onder naar boven: 10, 11, 12, 13, 14, 15. Plak de band van de kom (17) om de voet van de kom (16). Leg de binnenkant (18) erin en plak de kom bovenop.'),
        ('Drie standaards','Maak ook 20 tot en met 28 en 30 tot en met 38. Nummer 10 hoort linksvoor, 20 rechtsvoor en 30 linksachter. Plak ze op de toonbank.'),
        ('De zuil en de ridders','Plak de trommel (40) op de toonbank en leg het deksel (41) erop. Zet de schacht (42) in het midden. Vouw de ridders (43 tot en met 46) dubbel, plak ze en knip ze uit. Zet ze om de schacht, met het gezicht naar buiten.'),
        ('De leeuwenschaal en de wapens','Schuif de kegel (47) over de schacht en plak de randjes van de schacht aan de binnenkant. Plak de rand (48) erom en het blad (49) erop. Zet dan de zuil (50), de drie wapens (51 tot en met 53) en de drie dierenkoppen (54 tot en met 56) op het blad.'),
        ('Het reservoir en de vrouw','Schuif de kegel (57) over de zuil en plak hem van binnen vast. Plak de rand (58) erom. Steek de zuiltjes (60) van onderen door het deksel (59) en plak ze. Plak het deksel op de rand. Leg het plateau (61) erop en zet de vrouw (62) erop, schuin naar linksvoor.'),
        ('De leeuwen en de reling','Doe dit het laatst, want deze delen zijn dun. Vouw 63 en 64 dubbel, plak ze en knip ze uit. Snijd de openingen met een mesje. Plak ze op de voetplaat. Vouw het losse eind van de reling om de hoek en plak het achter de leeuw van deel 64.')]
    B=[f'<div><img src="{dataurl(f,"image/jpeg")}"><h2><b class="n">{i+1}</b>{a}</h2><p>{b}</p></div>' for i,((a,b),f) in enumerate(zip(st,F))]
    return f'''<div class="vel uitleg"><h1>Zo bouw je de fontein</h1>
<p class="in">Dit is de fontein van de Arnhemsche Eau de Cologne Fabriek. P.J.H. Cuypers ontwierp hem. In 1876 stond hij op de wereldtentoonstelling in Philadelphia. Van karton wordt hij {maat[0]} cm breed en {maat[1]} cm hoog. De echte was circa 22,5 keer zo groot.</p>
<p><b>Nog niet nagebouwd.</b> De computer heeft de delen gevouwen en gemeten. Niemand heeft de bouwplaat al echt in elkaar gezet. Oefen eerst met één standaard.</p>
<p><b>Dit heb je nodig.</b> Karton van 160 tot 200 gram, een kleurenprinter, een schaar, een scherp mesje met een snijmat, een liniaal, een lege balpen, lijm en een pincet. Print de {tot} bladen op 100%, dus niet passend maken. Meet daarna de 5 cm op elk blad. Reken op een paar middagen. De standaards zijn het lastigst. Laat kinderen niet alleen met het mesje werken.</p>
<p><b>Zo werkt het.</b> Kras eerst de vouwlijnen met de balpen. Knip dan pas uit. Een cirkel met een nummer staat naast elk deel. Een nummer op een grijs randje zegt aan welk deel je het plakt. Staat er het nummer van het deel zelf op, dan sluit je het deel daarmee. Rol kokers en kegels eerst over een potlood of de rand van de tafel. Pas alles eerst zonder lijm.</p>
<div class="st">{"".join(B[:4])}</div></div>
<div class="vel uitleg"><div class="st">{"".join(B[4:])}</div>
<p style="margin-top:4mm"><b>Wat klopt en wat is ingevuld.</b> De vormen en kleuren komen uit het 3D-model van dit project. De voorkant en de linkerkant volgen de foto van 1876. De achterkant en de rechterkant zijn ingevuld, want geen beeld laat ze zien. Ook de ridder achter, het wapen van de Verenigde Staten en de kleuren zijn deels ingevuld. Ridders, leeuwen, wapens en vrouw zijn hier plat. De ronde delen zijn vereenvoudigd tot kokers en kegels.</p>
<p><b>Dubbele figuren.</b> Vouw het vakje over de vouwlijn, zodat de plaatjes aan de buitenkant zitten. Plak de helften op elkaar, maar niet de voetjes. Laat ze drogen onder een boek. Knip dan de omtrek uit en vouw de voetjes naar voren en naar achteren.</p></div>'''
NOOT={2:'Schaal circa 1:22,5. Print op 100%, op 160 tot 200 grams karton.|De rechterwand en de achterwand zijn ingevuld.'}
def stap(DD,PL,ras,mask):
    X={d.nr:d for d in DD};F=[];al=set()
    zui=[*range(10,19)];h=lambda n,z:(0,0,z)
    def f(nm,oog,doel,br,alleen,schuif=None):
        p=os.path.join(TMP,f'stap-{nm}.jpg');foto(DD,PL,ras,mask,oog,doel,br,1000,780,set(alleen),schuif).save(p,quality=88);F.append(p)
    basis=[1,2,3,4];toon=[5,6,7,8,9];s3=[*range(10,19),*range(20,29),*range(30,39)];kl=[40,41,42,43,44,45,46];sch=[47,48,49,50,51,52,53,54,55,56];res=[57,58,59,60,61,62]
    ver=(-330,-520,430)
    f('1',(-330,-520,520),(0,0,22),0,basis);f('2',(-330,-520,520),(0,0,52),0,basis+toon,{5:(0,0,22),**{n:(0,0,48) for n in(6,7,8,9)}})
    a=np.array(STANDS['vl'])*S;ex={n:(0,0,q) for n,q in zip(zui,(0,5,8,16,19,27,33,41,56))};f('3',(a[0]-120,a[1]-330,215),(a[0],a[1],94),0,zui,ex)
    f('4',ver,(0,0,60),0,basis+toon+s3)
    z=np.array(ZUIL)*S;f('5',(z[0]-190,z[1]-420,240),(z[0],z[1],88),0,kl)
    f('6',(z[0]-190,z[1]-420,300),(z[0],z[1],140),0,kl[2:]+sch,{49:(0,0,7),**{n:(0,0,14) for n in(50,51,52,53,54,55,56)}})
    f('7',(z[0]-190,z[1]-420,330),(z[0],z[1],206),0,[50,51,52,53]+res,{58:(0,0,7),59:(0,0,17),60:(0,0,17),61:(0,0,25),62:(0,0,29)})
    f('8',(-330,-560,330),(-4,-4,121),0,[d.nr for d in DD]);return F
def maken():
    from playwright.sync_api import sync_playwright
    import fitz
    DD=bouw();PL=plaatsing(DD);R=controle(DD,PL);json.dump(R,open(os.path.join(TMP,'controle.json'),'w'),indent=1,default=float)
    for k,v in R.items():print(k,':',v)
    os.makedirs(UIT,exist_ok=True);os.makedirs(WEB,exist_ok=True);tot=len(PL);H=[];ras=[]
    for i,pl in enumerate(PL,1):
        im=raster(DD,pl);ras.append(im);p=os.path.join(TMP,f'vel{i}.jpg');im.save(p,quality=90,subsampling=0,dpi=(DPI,DPI));H.append(f'<div class="vel"><img src="{dataurl(p,"image/jpeg")}">{svg(DD,pl,i,tot,VELLEN[i-1][0],NOOT.get(i,""))}</div>')
    mask=zmaskers(DD,PL);g=foto(DD,PL,ras,mask,(-330,-560,330),(-4,-4,121),0,1500,1900);g.save(os.path.join(WEB,'gebouwd.webp'),quality=88,method=6);print('gebouwd',flush=True)
    F=stap(DD,PL,ras,mask);m=R['maten gebouwd (mm)'];nl=lambda x:f'{x/10:.1f}'.replace('.',',')
    html=f'<!doctype html><html lang="nl"><meta charset="utf-8"><title>Bouwplaat Arnhemsche Eau de Cologne-fontein</title><style>{stijl()}</style><body>{"".join(H)}{uitleg(F,tot,(nl(270*S),nl(m[2])))}</body></html>';p=os.path.join(TMP,'bouwplaat.html');open(p,'w',encoding='utf-8').write(html);pdf=os.path.join(UIT,'arnhemsche-eau-de-cologne-fontein-bouwplaat.pdf')
    with sync_playwright() as pw:
        b=pw.chromium.launch(args=['--use-angle=d3d11','--ignore-gpu-blocklist']);q=b.new_page();q.goto('file:///'+p.replace('\\','/'),wait_until='load');q.evaluate('document.fonts.ready');q.pdf(path=pdf,prefer_css_page_size=True,print_background=True,margin=dict(top='0',right='0',bottom='0',left='0'));b.close()
    d=fitz.open(pdf);print('pagina\'s',len(d),'formaat (mm)',[round(t/72*25.4,2) for t in d[0].rect[2:]],'grootte (MB)',round(os.path.getsize(pdf)/1e6,2))
    for f in os.listdir(WEB):
        if f.startswith('blad-'):os.remove(os.path.join(WEB,f))
    for i in range(len(d)):
        z=1400/d[i].rect.height;x=d[i].get_pixmap(matrix=fitz.Matrix(z*2,z*2));im=Image.frombytes('RGB',(x.width,x.height),x.samples).resize((round(x.width/2),round(x.height/2)),Image.LANCZOS)
        im.save(os.path.join(WEB,f'blad-{i+1}.webp' if i<tot else f'uitleg-{i-tot+1}.webp'),quality=86,method=6)
if __name__=='__main__':
    if sys.argv[1:]==['controle']:
        DD=bouw();[print(k,':',v) for k,v in controle(DD,plaatsing(DD)).items()]
    else:maken()
