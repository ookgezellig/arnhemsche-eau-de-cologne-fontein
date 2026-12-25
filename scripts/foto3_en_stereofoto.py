"""Berekent camera's en maten uit foto 3 en de stereofoto samen (BEVINDINGEN.md, bevinding 1, 8 en 12).

De beeldpunten hieronder zijn met de hand aangewezen: op foto 3 in het bestand van 3534 x 5220, op de stereofoto in de
linkerhelft van de versie met hoge resolutie. Alles is in mm op modelschaal, met de kast (246 mm breed) als vaste maat.
De berekening zoekt de camera's en maten waarbij die punten zo goed mogelijk kloppen. De startwaarden komen uit een eerdere
berekening; ze zijn een begin en geen uitkomst.

Gebruik: python scripts/foto3_en_stereofoto.py   (nodig: NumPy)
"""
import numpy as np,math
B=math.pi/180
def P(p,X,c):
    X=np.atleast_2d(np.array(X,float))-p[:3];y,t,r=p[3:6];f=p[6]
    F=np.array([math.cos(y)*math.cos(t),math.sin(y)*math.cos(t),math.sin(t)]);R=np.array([math.sin(y),-math.cos(y),0]);U=np.cross(R,F)
    R,U=R*math.cos(r)+U*math.sin(r),U*math.cos(r)-R*math.sin(r);d=X@F
    return np.c_[c[0]+f*(X@R)/d,c[1]-f*(X@U)/d]
def rand(p,c,rad,z,s):
    v=np.array(c)-p[:2];D=np.hypot(*v);a=math.asin(min(.99,rad/D));u=v/D;n=np.array([u[1],-u[0]])*s;return [*(np.array(c)+n*rad*math.cos(a)-u*rad*math.sin(a)),z]
C1=(1773,2290)   # midden van foto 3
CH=(552,612)   # midden van de stereohelft
N='xl yf y0 s hr hn bx by d zr R zp Rp cx cy zres rres zd rd zh'.split()
S0=dict(xl=-140,yf=-106.4,y0=-86.3,s=80,hr=20,hn=70.8,bx=0,by=20,d=135,zr=174,R=29,zp=112,Rp=43,cx=66,cy=95,zres=292,rres=52,zd=220,rd=55,zh=420)
def obs1(p,g):
    L=[(g.xl,g.y0+g.s*(3-i)) for i in range(4)];F=[(-124.4+82.93*i,g.yf) for i in range(4)]
    X=[(*q,g.hr) for q in L+F]+[(*q,g.hn) for q in L+F]
    O=[(836,3175),(904.6,3239.6),(986,3314),(1085,3419),(1224.6,3437),(1802,3405),(2324,3377),(2811,3352),(842,2899),(906,2939),(986,2990),(1088,3053),(1226,3065),(1805,3048),(2324,3029),(2809,3020)]
    vl=(g.bx-g.d/2,g.by-g.d/2);vr=(g.bx+g.d/2,g.by-g.d/2);al=(g.bx-g.d/2,g.by+g.d/2);z=(g.cx,g.cy)
    X+=[rand(p,vl,g.R,g.zr,-1),rand(p,vl,g.R,g.zr,1),rand(p,vr,g.R,g.zr,-1),rand(p,vr,g.R,g.zr,1),rand(p,al,g.R,g.zr,-1),rand(p,vl,g.Rp,g.zp,-1),rand(p,vl,g.Rp,g.zp,1),
        rand(p,z,g.rres,g.zres,-1),rand(p,z,g.rres,g.zres,1),rand(p,z,g.rd,g.zd,-1),rand(p,z,g.rd,g.zd,1),(*z,g.zh)]
    O+=[(1258.5,2342),(1656,2347),(2181.6,2358),(2554,2370),(1076,2354),(1145,2712),(1765,2722),(1683,1772),(2221,1776),(1662,2163),(2247,2168),(1917,1155)]
    w=np.ones(len(O))/3;w[16:]=1/4.;w[-1]=1/6
    return ((P(p,X,C1)-O)*w[:,None]).ravel()
class G:pass
def lm(f,x,S,n=200):
    x=np.array(x,float);e=f(x);c=e@e;l=1
    for _ in range(n):
        J=np.stack([(f(x+np.eye(len(x))[j]*S[j]*1e-4)-e)/1e-4 for j in range(len(x))],1);A=J.T@J
        try:q=x+np.linalg.solve(A+l*np.diag(np.diag(A)+1e-9),-J.T@e)*S
        except Exception:l*=4;continue
        m=f(q)
        if np.isfinite(m).all() and m@m<c:
            k=c-m@m;x,e,c=q,m,m@m;l=max(l/3,1e-9)
            if k<1e-7*c:break
        else:l*=4
        if l>1e9:break
    return x,e,c,J*1/np.array(S)
SC=[30,30,30,.02,.02,.02,100]
s0=np.array([S0[n] for n in N],float)
N2=N+['w','px','py','kx','ky','kr','pr','t','ry']
s2=np.r_[s0,[5.5,-146,-109,-120,-85,115,130,7,150]]
def extra(p,g):
    L=[(g.xl,g.y0+g.s*(3-i)) for i in range(4)];w=g.w
    X=[(x-w,y-w,0) for x,y in L]+[(x+w,y-w,0) for x,y in L[1:]]+[(-124.4-w,g.yf-w,0),(-124.4+w,g.yf-w,16.5*0+0)][:1]
    O=[(811,3290),(876,3364),(954,3457),(1050,3571),(941,3360),(1025,3453),(1128,3568),(1192,3594)]
    X+=[(g.px,g.py,0),(g.px,g.py,-g.t),(g.px,g.ry,-g.t),(g.kx,g.ky,0),(g.kr,g.ky,0)]
    O+=[(1072,3600),(1072,3653),(803,3322),(1149.6,3552),(2753,3470)]
    return ((P(p,X,C1)-O)/3).ravel()
def mk2(v):
    g=G();[setattr(g,n,x) for n,x in zip(N2,v)];return g
OH=np.array([(256,200),(317.5,359),(325,467),(487,531),(453.5,518.5),(505,603),(494.5,768),(509.5,755),(525,744),(538.5,734),(494.5,669),(509.5,665),(525,660),(538.5,654),(547.5,752)],float)
def rij_voor(p,v):
    g=mk2(v[:-1]);zf=v[-1];vr=(g.bx+g.d/2,g.by-g.d/2);vl=(g.bx-g.d/2,g.by-g.d/2);z=(g.cx,g.cy)
    F=[(-124.4+82.93*i,g.yf) for i in range(4)]
    X=[(*z,g.zh),rand(p,z,g.rres,g.zres,1),rand(p,z,g.rd,g.zd,1),rand(p,vr,g.R,g.zr,1),rand(p,vl,g.R,g.zr,1),rand(p,vr,g.Rp,g.zp,1)]+[(*q,zf) for q in F]+[(*q,g.hn) for q in F]+[(g.kr+6,g.py,0)]
    return ((P(p,X,CH)-OH)/1.5).ravel()
def rij_links(p,v):
    g=mk2(v[:-1]);zf=v[-1];al=(g.bx-g.d/2,g.by+g.d/2);vl=(g.bx-g.d/2,g.by-g.d/2);z=(g.cx,g.cy)
    F=[(g.xl,g.y0+g.s*(3-i)) for i in range(4)]
    X=[(*z,g.zh),rand(p,z,g.rres,g.zres,1),rand(p,z,g.rd,g.zd,1),rand(p,vl,g.R,g.zr,1),rand(p,al,g.R,g.zr,1),rand(p,vl,g.Rp,g.zp,1)]+[(*q,zf) for q in F]+[(*q,g.hn) for q in F]+[(g.px,g.py,0)]
    return ((P(p,X,CH)-OH)/1.5).ravel()
START={"voorzijde":np.array([-272.016,-776.0377,151.5497,1.244,0.0402,0.0118,4870.3688,-1376.3306,-284.736,132.4338,0.1092,-0.0168,0.0304,1940.8614,-140.7334,-111.4785,-93.5205,
 82.64,20.055,71.2734,3.3801,36.3629,155.7368,172.7758,30.8348,115.0065,47.8518,63.0989,108.7061,291.1684,51.9661,213.7839,57.0499,412.6591,5.5139,
 -146.6997,-118.5095,-131.244,-94.7286,123.717,130,6.7322,151.4679,9.9852]),
 "linkerzijde":np.array([-275.6968,-802.5344,155.9198,1.2509,0.0343,0.0099,5046.686,-298.9735,1290.4931,117.6629,-1.464,-0.0061,0.0194,1740.0329,-140.8069,-110.1111,-90.8361,
 83.9042,20.4288,71.8788,4.7411,42.6117,156.1386,173.6579,31.0484,115.8391,48.1204,50.6137,80.0292,285.3818,49.6882,211.4222,54.4329,400.5306,5.5333,
 -146.431,-113.6802,-131.1638,-91.2944,124.4361,130,7.3294,161.5822,9.4364])}
s3=np.r_[s2,12.]
def bereken(ob,x0,midden=False):
    def f(x):
        v=x[14:].copy()
        if midden:v[N.index('cx')]=v[N.index('bx')];v[N.index('cy')]=v[N.index('by')]
        return np.r_[obs1(x[:7],mk2(v[:-1])),extra(x[:7],mk2(v[:-1])),ob(x[7:14],v),(x[14:]-s3)/60]
    y,e,c,J=lm(f,x0,SC+SC+[5]*(len(N2)+1),400);n=82;r=e[n:n+30]*1.5;g=mk2(y[14:-1]);sd=np.sqrt(np.diag(np.linalg.pinv(J.T@J)))[14:]
    return g,sd,(r@r/15)**.5,3*(e[:n]@e[:n]/41)**.5
if __name__=='__main__':
    for naam,ob in(('voorzijde',rij_voor),('linkerzijde',rij_links)):
        for midden in(False,True):
            g,sd,a,b=bereken(ob,START[naam],midden)
            print(f'rij op de stereofoto is de {naam}, zuil '+('in het midden' if midden else 'vrij')+f': stereofoto {a:.2f} beeldpunten, foto 3 {b:.1f}')
            if not midden and naam=='linkerzijde':
                k=246/(g.kr-g.kx);u=lambda n:f'{getattr(g,n)*k:.1f} +- {sd[N2.index(n)]*k:.1f}'   # alles omgerekend naar een kast van 246 mm
                print('  zuil t.o.v. het midden tussen de kommen: %.0f naar rechts, %.0f naar achteren'%((g.cx-g.bx)*k,(g.cy-g.by)*k))
                for t,n in(('rand kommen, hoogte','zr'),('kom, straal','R'),('rand leeuwenschaal, hoogte','zd'),('rand reservoir, hoogte','zres'),('reservoir, straal','rres'),('haar van de maagd, hoogte','zh')):print('  '+t+':',u(n))
