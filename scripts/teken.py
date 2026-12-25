"""Hulpfuncties: het model laden, lijntekeningen, doorsneden en kleurbeelden maken."""
import json,os,subprocess,sys,tempfile
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
HIER=os.path.dirname(os.path.abspath(__file__))
INK=(28,52,92);PAP=(250,248,243);DIM=(178,58,40)
HOOFD=os.path.dirname(HIER);STL=os.path.join(HOOFD,'3d-modellen','printen','stl')
def scene(filter=None,shift=None):
    """Het samengestelde model uit 3d-modellen/onderdelen.json; shift verplaatst onderdelen (uit elkaar getrokken beeld)"""
    M=[]
    for p in json.load(open(os.path.join(HOOFD,'3d-modellen','onderdelen.json'))):
        if filter and not filter(p['name']):continue
        m=np.array(p['m'],float)
        if shift:m[:,3]+=np.array(shift(p['name'],p['key']),float)
        M.append(dict(stl=os.path.join(STL,p['key']+'.stl'),m=m.tolist(),kleur=p['kleur'],naam=p['name'],key=p['key']))
    return M
def run(M,views):
    d=tempfile.mkdtemp()
    for i,v in enumerate(views):v['out']=os.path.join(d,str(i))
    json.dump(dict(meshes=[dict(stl=m['stl'],m=m['m']) for m in M],views=views),open(d+'/job.json','w'))
    subprocess.run(['node','--max-old-space-size=6000',os.path.join(HIER,'render.mjs'),d+'/job.json'],check=True);R=[]
    for v in views:
        H,W=v['H'],v['W'];q=v['out'];R.append((np.fromfile(q+'.z','f4').reshape(H,W),np.fromfile(q+'.id','i2').reshape(H,W),np.fromfile(q+'.n','f4').reshape(H,W,3)))
        for e in('.z','.id','.n'):os.remove(q+e)
    return R
def blik(az,el=0):
    a,e=np.radians(az),np.radians(el);p=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]);r=np.array([np.cos(a),np.sin(a),0]);return -p,r,np.cross(r,-p)
def ortho_view(az,box,k,el=0,top=False,ss=2,clip=None,ver=1000):
    """box=(u0,u1,v0,v1) in mm; clip = afstand langs de kijkrichting vanaf de oorsprong waar gesneden wordt"""
    if top:f,r,u=np.array([0,0,-1.]),np.array([1.,0,0]),np.array([0,1.,0])
    else:f,r,u=blik(az,el)
    K=k*ss;W=round((box[1]-box[0])*K);H=round((box[3]-box[2])*K)
    return dict(W=W,H=H,o=(-f*ver).tolist(),r=r.tolist(),u=u.tolist(),f=f.tolist(),k=K,cx=-box[0]*K,cy=box[3]*K,persp=False,clip=None if clip is None else ver+clip)
def blur(a,s):
    r=int(3*s+1);k=np.exp(-np.arange(-r,r+1)**2/(2*s*s));k/=k.sum();b=np.pad(a,((r,r),(0,0)),mode='edge');b=sum(b[i:i+a.shape[0]]*k[i] for i in range(2*r+1));b=np.pad(b,((0,0),(r,r)),mode='edge');return sum(b[:,i:i+a.shape[1]]*k[i] for i in range(2*r+1))
def rnd(a):
    o=np.zeros(a.shape[:2]);o[:,1:]=np.maximum(o[:,1:],np.abs(np.diff(a,axis=1)));o[1:]=np.maximum(o[1:],np.abs(np.diff(a,axis=0)));return o
def dik(m,n=3):return np.asarray(Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.MaxFilter(n)))>0
def lijn(res,v,ss=2,cut=False,kleuren=None,vul=(207,214,226),tint=0):
    """lijntekening uit diepte, normaal en onderdeelnummer"""
    z,g,n=res;hit=g>=0;f=np.array(v['f']);nz=np.where(hit,z,z[hit].max()+50 if hit.any() else 0)
    ng=sum(rnd(n[...,i])**2 for i in range(3))**.5;dz=rnd(nz);pg=(rnd(g.astype(float))>0)
    line=np.clip((ng-.35)/.8,0,.75);line=np.maximum(line,np.clip((dz-1)/1.5,0,1)*.9);line=np.maximum(line,pg*.8)
    line=np.maximum(line,dik(rnd(hit.astype(float))>0)*1.)
    face=-(n@f);sh=np.where(hit,.13*np.clip(1-np.abs(face),0,1)+.02,0)
    base=np.empty(z.shape+(3,));base[:]=PAP
    if kleuren is not None and tint:base[hit]=base[hit]*(1-tint)+np.array(kleuren,float)[g[hit]]*tint
    a=np.clip(line+sh*(1-line),0,1)[...,None];im=base*(1-a)+np.array(INK)*a
    if cut:
        c=hit&(face<0);yy,xx=np.mgrid[:z.shape[0],:z.shape[1]]
        col=np.array(kleuren,float)[np.clip(g,0,None)]*.55+255*.45 if kleuren is not None else np.broadcast_to(np.array(vul,float),im.shape)
        hat=((xx+np.where(g%2==0,yy,-yy))%(7*ss))<ss*.9;q=np.where(hat[...,None],np.array(INK)*.55+np.array(PAP)*.45,col);im[c]=q[c]
        r=rnd(np.where(c,g+2.,0))>0;im[dik(r)]=INK
    I=Image.fromarray(np.clip(im,0,255).astype('uint8'));return I.resize((I.width//ss,I.height//ss),Image.LANCZOS)
def kleurbeeld(M,v,ss=2,bg=(244,240,232),res=None,schaduw=True):
    z,g,n=res if res is not None else run(M,[v])[0];hit=g>=0;f=np.array(v['f'],float);r=np.array(v['r'],float);u=np.array(v['u'],float);o=np.array(v['o'],float)
    yy,xx=np.mgrid[:z.shape[0],:z.shape[1]];a=(xx+.5-v['cx'])/v['k'];b=-(yy+.5-v['cy'])/v['k'];zz=np.where(hit,z,z[hit].max())
    if v['persp']:a=a*zz;b=b*zz
    P=o+zz[...,None]*f+a[...,None]*r+b[...,None]*u;D=P-o if v['persp'] else np.broadcast_to(f,P.shape);n=np.where(((n*D).sum(-1)>0)[...,None],-n,n)
    L=-f*.55-r*.62+np.array([0,0,1.])*.75;L/=np.linalg.norm(L);lit=np.ones(z.shape)
    if schaduw:
        c=P[hit].mean(0);sr=np.cross(-L,[0,0,1.]);sr/=np.linalg.norm(sr);su=np.cross(sr,-L);N=1800;R=np.percentile(np.linalg.norm(P[hit]-c,axis=1),99.5)*1.15;K=N/2/R
        sv=dict(W=N,H=N,o=(c+L*1500).tolist(),r=sr.tolist(),u=su.tolist(),f=(-L).tolist(),k=K,cx=N/2,cy=N/2,persp=False,clip=None);sz=run(M,[sv])[0][0]
        Q=P[hit]+n[hit]*.6-(c+L*1500);x=np.clip((N/2+Q@sr*K).astype(int),0,N-1);y=np.clip((N/2-Q@su*K).astype(int),0,N-1);lit[hit]=(Q@-L)<sz[y,x]+.8;lit=blur(lit,1.2*ss)
    ao=np.ones(z.shape);mm=1/v['k']*(z[hit].mean() if v['persp'] else 1)
    for s in(1.5,5):ao-=np.clip((zz-blur(zz,max(.6,s/mm)))/(s*1.6),0,.5)*.7
    L2=-f*.6+r*.75+np.array([0,0,.1]);L2/=np.linalg.norm(L2);I=.8*np.clip(n@L,0,1)*lit+.17*np.clip(n@L2,0,1)+.34*np.clip(ao,0,1)
    col=np.array([m['kleur'] for m in M],float)[np.clip(g,0,None)];im=np.where(hit[...,None],255*np.clip(col/255*np.clip(I,0,1.3)[...,None],0,1)**(1/1.12),np.array(bg,float))
    J=Image.fromarray(np.clip(im,0,255).astype('uint8'));return J.resize((J.width//ss,J.height//ss),Image.LANCZOS)
def F(s,b=0):
    for p in(('seguisb.ttf' if b else 'segoeui.ttf'),('DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf')):
        try:return ImageFont.truetype(p,s)
        except OSError:pass
    return ImageFont.load_default(s)
def nl(x,d=0):return f'{x:,.0f}'.replace(',','.') if d==0 else f'{x:.{d}f}'.replace('.',',')
class Vel:
    def __init__(s,W,H,t,sub):
        s.im=Image.new('RGB',(W,H),PAP);s.d=ImageDraw.Draw(s.im);s.W,s.H=W,H;s.d.rectangle((24,24,W-25,H-25),outline=INK,width=3);s.d.text((56,40),t,font=F(42,1),fill=INK);s.d.text((56,98),sub,font=F(23),fill=INK)
    def put(s,a,x,y):s.im.paste(a,(int(x),int(y)))
    def arr(s,x,y,dx,dy):s.d.polygon([(x,y),(x+dx*13-dy*4,y+dy*13-dx*4),(x+dx*13+dy*4,y+dy*13+dx*4)],fill=DIM)
    def hor(s,x0,x1,y,t,y0=None):
        if y0 is not None:[s.d.line((x,y0,x,y+(8 if y>y0 else -8)),fill=DIM) for x in(x0,x1)]
        s.d.line((x0,y,x1,y),fill=DIM,width=2)
        if x1-x0>34:s.arr(x0,y,1,0);s.arr(x1,y,-1,0)
        for i,l in enumerate(t.split('\n')):s.d.text(((x0+x1)/2,y+20+i*25),l,font=F(22,1 if i==0 else 0),fill=DIM,anchor='mm')
    def ver(s,y0,y1,x,t,x0=None,rechts=False):
        if x0 is not None:[s.d.line((x+(8 if rechts else -8),y,x0,y),fill=DIM) for y in(y0,y1)]
        s.d.line((x,y0,x,y1),fill=DIM,width=2)
        if abs(y1-y0)>34:s.arr(x,y0,0,1);s.arr(x,y1,0,-1)
        L=t.split('\n')
        for i,l in enumerate(L):s.d.text((x+(14 if rechts else -14),(y0+y1)/2+(i-(len(L)-1)/2)*25),l,font=F(22,1 if i==0 else 0),fill=DIM,anchor='lm' if rechts else 'rm')
    def lab(s,x,y,t,sub=None):
        s.d.text((x,y),t,font=F(26,1),fill=INK,anchor='mm')
        if sub:
            for i,l in enumerate(sub.split('\n')):s.d.text((x,y+31+i*27),l,font=F(21),fill=INK,anchor='mm')
    def noot(s,L):
        for i,l in enumerate(L):s.d.text((56,s.H-52-29*(len(L)-1-i)),l,font=F(20),fill=INK,anchor='lm')
