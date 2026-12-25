"""Vergelijkt de lijntekening met foto 1: dezelfde punten in beide beelden, met de hand aangewezen."""
import numpy as np
P={ # naam: (foto x,y ; prent x,y)
'kom achter, rand links':(298.3,595.7,452,1927),'kom linksvoor, rand rechts':(428.3,590,793,1925),'kom rechts, rand links':(550,587.3,1110,1945),'kom rechts, rand rechts':(633.3,586.7,1327,1955),
'reservoir links':(430.7,452.7,812,1580),'reservoir rechts':(555,450,1152,1587),'schaal links':(429.3,548.3,802,1820),'schaal rechts':(556.7,546.7,1147,1825),
'spons':(480,304,980,1195),'tafeltje links':(472.7,411.7,935,1478),'tafeltje rechts':(509.3,410,1033,1476),
'zuiltje voor 2':(467.3,736.7,873,2325),'zuiltje voor 3':(586,730,1182,2330),'zuiltje voor 1':(337.3,743.3,525,2330),'zuiltje zij 4':(306,741.7,440,2330),'zuiltje zij 1':(249.3,715,288,2238),'zuiltje zij 2':(265,721.7,328,2262),'zuiltje zij 3':(282.7,731.7,378,2290),
'voet zij 1':(250,810,280,2485),'voet voor 2':(470.7,853.3,862,2640),'voet voor 3':(591,841.7,1172,2630),
'plateau rechts, links':(526.7,668.3,1036,2148),'plateau rechts, rechts':(650,668.3,1377,2165),'plateau linksvoor, links':(318.3,676.7,483,2150),'plateau linksvoor, rechts':(453.3,676.7,860,2155),'plateau achter, links':(278.3,666.7,378,2115)}
A=np.array(list(P.values()));X,Y=A[:,:2],A[:,2:];n=len(A);k0=None
def rms(E):return np.sqrt((E**2).sum(1).mean())
M=np.c_[X,np.ones(n)]
# gelijkvormig
G=np.zeros((2*n,4));G[::2]=np.c_[X[:,0],-X[:,1],np.ones(n),np.zeros(n)];G[1::2]=np.c_[X[:,1],X[:,0],np.zeros(n),np.ones(n)]
gelijk=s=np.linalg.lstsq(G,Y.ravel(),rcond=None)[0];k0=np.hypot(s[0],s[1]);E=(G@s).reshape(-1,2)-Y;print(f'gelijkvormig: schaal {k0:.3f}, draai {np.degrees(np.arctan2(s[1],s[0])):.2f} gr, misfit {rms(E)/k0:.2f} fotopixels, grootste {np.hypot(*E.T).max()/k0:.1f} bij {list(P)[np.hypot(*E.T).argmax()]}')
B=np.linalg.lstsq(M,Y,rcond=None)[0];E=M@B-Y;print('affien',B.T.round(3).tolist(),'misfit',round(rms(E)/k0,2),'grootste',round(np.hypot(*E.T).max()/k0,1))
D=[]
for (x,y),(u,v) in zip(X-400,(Y-1900)/k0):D+=[[x,y,1,0,0,0,-u*x,-u*y,-u],[0,0,0,x,y,1,-v*x,-v*y,-v]]
H=np.linalg.svd(np.array(D))[2][-1].reshape(3,3);q=(H@np.c_[X-400,np.ones(n)].T).T;E=q[:,:2]/q[:,2:]-(Y-1900)/k0;print('homografie misfit',round(rms(E),2),'grootste',round(np.hypot(*E.T).max(),1))
# Hoe groot zou de misfit zijn als de tekenaar ergens anders had gestaan? Model bekijken vanaf de fotoplek en van een verschoven plek.
Q=[]
C=np.array([-257.,-711.,149.])
def rand(c,r,z,kant,C):   # raakpunt van een ronde rand, links of rechts in beeld
    d=np.array(c)-C[:2];L=np.hypot(*d);d/=L;nrm=np.array([d[1],-d[0]])*kant;return [*(np.array(c)-d*r*r/L+nrm*r*np.sqrt(1-r*r/L/L)),z]
def punten(C):
    return np.array([rand((-75,75),31,181,-1,C),rand((-75,-75),31,181,1,C),rand((75,-75),31,181,-1,C),rand((75,-75),31,181,1,C),rand((66,75),55.6,309,-1,C),rand((66,75),55.6,309,1,C),rand((66,75),58.8,233,-1,C),rand((66,75),58.8,233,1,C),
     [66,75,440],rand((66,75),20,347,-1,C),rand((66,75),20,347,1,C),[-41.5,-138.7,87],[41.5,-138.7,87],[-124.4,-138.7,87],[-138.7,-124.4,87],[-138.7,124.4,87],[-138.7,41.5,87],[-138.7,-41.5,87],
     [-138.7,124.4,8],[-41.5,-145,8],[41.5,-145,8],rand((75,-75),46,124,-1,C),rand((75,-75),46,124,1,C),rand((-75,-75),46,124,-1,C),rand((-75,-75),46,124,1,C),rand((-75,75),46,124,-1,C)],float)
def beeld(C):
    f=np.array([20,20,190.])-C;f/=np.linalg.norm(f);r=np.cross(f,[0,0,1.]);r/=np.linalg.norm(r);u=np.cross(r,f);d=punten(C)-C;return np.c_[d@r,-(d@u)]/(d@f)[:,None]
def homfit(a,b):
    D=[]
    for (x,y),(u,v) in zip(a,b):D+=[[x,y,1,0,0,0,-u*x,-u*y,-u],[0,0,0,x,y,1,-v*x,-v*y,-v]]
    H=np.linalg.svd(np.array(D))[2][-1].reshape(3,3);q=(H@np.c_[a,np.ones(len(a))].T).T;return q[:,:2]/q[:,2:]-b
def gelijkfit(a,b):
    G=np.zeros((2*len(a),4));G[::2]=np.c_[a[:,0],-a[:,1],np.ones(len(a)),np.zeros(len(a))];G[1::2]=np.c_[a[:,1],a[:,0],np.zeros(len(a)),np.ones(len(a))];s=np.linalg.lstsq(G,b.ravel(),rcond=None)[0];return (G@s).reshape(-1,2)-b,s
a=beeld(C);sx=(X[:,0].max()-X[:,0].min())/(a[:,0].max()-a[:,0].min())
e,s=gelijkfit(a*sx,X);print('controle: model tegen foto',round(rms(e),2),'px')
for g in(-15,-10,-5,-3,0,3,5,10,15):
    t=np.radians(g);c,q=np.cos(t),np.sin(t);C2=np.array([c*C[0]-q*C[1],q*C[0]+c*C[1],C[2]]);b=beeld(C2)
    e1,_=gelijkfit(a*sx,b*sx);e2,s2=gelijkfit(b*sx,Y);print(f'{g:4d} gr verschoven: tegen fotoplek {rms(e1):.2f} px; prent tegen deze plek {rms(e2)/np.hypot(s2[0],s2[1]):.2f} px')
