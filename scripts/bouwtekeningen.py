"""Maakt de bouwtekeningen in beelden/bouwtekeningen uit het model. Gebruik: python scripts/bouwtekeningen.py [aanzicht doorsnede uiteen delen]"""
from teken import *
import collections
from exporteren import groepen,lees,KLEURNAAM
UIT=os.path.join(HOOFD,'beelden','bouwtekeningen')
def m2(x):return f'{nl(x)} mm\n{nl(x*12/1000,2)} m'
ZON=lambda n:n!='dame'
def aanzicht():
    M=scene(ZON);k=2.05;V=Vel(2300,2080,'Aanzichten met maten','Arnhemsche Eau de Cologne-fontein, schaal 1:12. Vet: maat van het model in mm. Dun: ware grootte in m, geschat.')
    box=(-160,160,-6,452);vs=[ortho_view(0,box,k),ortho_view(-90,box,k),ortho_view(0,(-160,160,-160,160),k,top=True)];R=run(M,vs);kl=[m['kleur'] for m in M]
    B=[lijn(r,v,kleuren=kl,tint=.45) for r,v in zip(R,vs)];y0=190
    X=[250,1090];Z=lambda z:y0+(box[3]-z)*k
    for a,x in zip(B,X):V.put(a,x,y0)
    c=lambda x,i:X[i]+(x+160)*k
    for z0,z1,t in((0,8,0),(8,94,0),(94,182,0),(182,233,0),(233,309,0),(309,347,0),(347,444,0)):
        V.ver(Z(z1),Z(z0),190,m2(z1-z0),x0=X[0]+20)
    V.ver(Z(444),Z(0),1050-20,m2(444),x0=c(100,0)+20)
    for z,t in((94,'toonbank'),(120,'leeuwtjes en reling'),(182,'rand kom'),(233,'leeuwenschaal'),(309,'rand reservoir'),(347,'plateau maagd'),(444,'top')):
        x=1090+320*k+20;V.d.line((c(150,1)-10,Z(z),x+8,Z(z)),fill=DIM);V.d.text((x+14,Z(z)),f'{z} mm  ·  {nl(z*.012,2)} m   {t}',font=F(21),fill=DIM,anchor='lm')
    V.hor(c(-150,0),c(150,0),Z(0)+44,m2(300),Z(0));V.hor(c(-123,1),c(123,1),Z(0)+44,m2(246)+' (kast)',Z(0))
    V.lab(X[0]+328,Z(0)+130,'Voorzijde');V.lab(X[1]+328,Z(0)+130,'Linkerzijde','gezien van links; de zuil staat rechtsachter')
    yb=1330;V.put(B[2].resize((560,560),Image.LANCZOS),330,yb);q=560/320
    P=lambda x,y:(330+(x+160)*q,yb+(160-y)*q)
    for (x,y) in((-75,-75),(75,-75),(-75,75),(66,75)):
        a,b=P(x,y);V.d.line((a-12,b,a+12,b),fill=DIM,width=2);V.d.line((a,b-12,a,b+12),fill=DIM,width=2)
    V.hor(P(-75,0)[0],P(75,0)[0],yb+585,'150 mm  ·  1,80 m',P(0,-75)[1]);V.ver(P(0,75)[1],P(0,-75)[1],290,m2(150),x0=P(-75,0)[0])
    V.lab(610,yb+680,'Bovenaanzicht','voorkant onder')
    T=['Drie kommen staan op de hoeken van een vierkant van 150 x 150 mm (1,80 m).','De middenzuil staat rechtsachter: 66 mm naar rechts en 75 mm naar achteren','vanaf het midden (0,79 en 0,90 m). Berekend uit foto 1 en 2; zie BEVINDINGEN.md.','','Buitenmaat voetplaat: 300 x 300 mm (3,60 x 3,60 m); diagonaal 424 mm (5,09 m).','Zuiltjes met leeuwen: 16 stuks, vier per zijde. Reling: messing staaf van 2 mm.','','Ware maten zijn schattingen: ze gaan uit van een vrouw van 1,60 m op de','presentatietekening. Alleen de verhoudingen zijn op de foto gemeten.','De achterzijde en de rechterzijde staan op geen enkele foto.']
    for i,l in enumerate(T):V.d.text((1010,yb+60+i*36),l,font=F(23),fill=INK)
    V.im.save(UIT+'/01-aanzichten-met-maten.png')
def doorsnede():
    M=scene(ZON);kl=[m['kleur'] for m in M];k=2.3
    # onderdelen die precies in elkaar vallen een haartje verschuiven, zodat het snijvlak eenduidig is
    for m in M:
        if any(q in m['key'] for q in('_band','_groen','_sier')):m['m'][1][3]+=.06;m['m'][0][3]+=.06
        if m['key'] in('kern','schacht'):m['m'][2][3]+=.05
    V=Vel(2300,2130,'Doorsneden','Schaal 1:12. Gearceerd is massief of gesneden materiaal; de printer vult dat van binnen met een raster. Vet: mm model. Dun: ware grootte, geschat.')
    vs=[ortho_view(0,(-155,155,-4,448),k,clip=75.3),ortho_view(0,(-155,155,-4,200),k,clip=-75.3),ortho_view(0,(-155,155,-155,155),1.72,top=True,clip=-60),ortho_view(0,(-155,155,-155,155),1.72,top=True,clip=-200)]
    R=run(M,vs);B=[lijn(r,v,cut=True,kleuren=kl) for r,v in zip(R,vs)]
    Z=lambda z:180+(448-z)*k;X=lambda x:180+(x+155)*k
    V.put(B[0],180,180)
    for z0,z1 in((0,8),(8,94),(94,144),(144,209),(209,233),(233,284),(284,309),(309,347)):V.ver(Z(z1),Z(z0),X(155)+40,m2(z1-z0),x0=X(110)+10,rechts=True)
    V.lab(X(0),Z(0)+50,'A-A: over de middenzuil en de kom linksachter','vlak op 75 mm achter het midden')
    V.hor(X(-75),X(66),Z(0)+130,m2(141),Z(0)+110)
    x1=1200;V.put(B[1],x1,300);V.lab(x1+356,300+204*k+52,'B-B: over de twee voorste kommen','vlak op 75 mm voor het midden')
    yb=1500
    for i,(b,t,s) in enumerate(zip(B[2:],('C-C: plattegrond op 60 mm hoogte','D-D: plattegrond op 200 mm hoogte'),('de kast is hol; de kern steunt de toonbank in het midden','de vier ridders om de schacht'))):V.put(b,300+i*980,yb);V.lab(300+i*980+266,yb+533+12,t,s)
    V.im.save(UIT+'/02-doorsneden.png')
def uiteen():
    import re
    W={'v':(0,-1),'r':(1,0),'a':(0,1),'l':(-1,0)}
    def sh(n,k):
        m=re.match(r'(wand_\w+?|opschrift)_([vral])\d$',n);z=re.match(r'(zuil_rood|zuil_goud|leeuw|stang)_([vral])',n)
        if n.startswith('platform') or n.startswith('koppel'):return 0,0,(-60 if n.startswith('platform') else -30)
        if m:return W[m[2]][0]*55,W[m[2]][1]*55,0
        if z:return W[z[2]][0]*120,W[z[2]][1]*120,(70 if z[1]=='stang' else 0)
        if n.startswith('hoekstijl'):return tuple(38*(1 if c>0 else -1) for c in {'vl':(-1,-1),'vr':(1,-1),'ar':(1,1),'al':(-1,1)}[n[-2:]])+(0,)
        if k=='kern':return 0,0,0
        if k=='blad':return 0,0,60
        if n.startswith('blad_'):return 0,0,100
        for a,h in(('etagevoet',150),('etage_onder',180),('ring_a_onder',205),('ring_b_onder',205),('etage_boven',235),('ring_a_boven',260),('ring_b_boven',260),('kom_',290),('trommel',150),('ridderbasis',185),('schacht',215),('ridder_',215),('schaal',265),('drakenkop',345),('wapenkern',300),('wapen_',300),('reservoir',345),('leeuwenkop',345),('deksel',385),('maagd',425)):
            if n.startswith(a):return (70 if a=='wapen_' else 0)*(.7 if 'vs' not in n else 0),(-40 if a=='wapen_' and 'nl' in n else 0),h
        return 0,0,0
    M=[m for m in scene(ZON,sh) if not m['key'].startswith('nopje')];v=ortho_view(-28,(-330,330,-150,900),1.75,el=22)
    b=kleurbeeld(M,v,schaduw=False,bg=PAP);V=Vel(1700,2060,'Uit elkaar getrokken','Alle printstukken in volgorde van bouwen, van onder naar boven. De klikpennen (nopjes) zijn weggelaten.');V.put(b,60,150)
    o=lambda x,y,z:((np.array([x,y,z])@np.array(v['r'])+330)*1.75+60,(900-np.array([x,y,z])@np.array(v['u']))*1.75+150)
    for (x,y,z),t in(((66,75,850),'maagd met spons'),((66,75,720),'deksel en plateau'),((66,75,642),'reservoir'),((66,75,560),'wapens en drakenkoppen'),((66,75,485),'leeuwenschaal'),((66,75,390),'schacht en vier ridders'),((66,75,315),'ridderbasis'),((66,75,256),'trommel'),((66,-75,430),'kommen'),((75,-75,385),'flessenringen op etagères'),((100,-100,195),'vier flessenbladen'),((110,-110,150),'toonbank in vier delen'),((150,-150,60),'wanden, zuiltjes, reling'),((150,-150,-55),'voetplaat in vier delen')):
        a,c=o(x,y,z);V.d.line((1215,c,1290,c),fill=DIM,width=2);V.d.text((1302,c),t,font=F(22,1),fill=DIM,anchor='lm')
    V.im.save(UIT+'/03-uit-elkaar-getrokken.png')
def delen():
    P=json.load(open(os.path.join(HOOFD,'3d-modellen','onderdelen.json')));os.makedirs(UIT+'/delen',exist_ok=True)
    for nr,(g,ex) in enumerate(groepen(P).items(),1):
        L=next(iter(ex.values()));H=np.array(L[0]['m']);Hi=np.linalg.inv(H[:,:3]);M=[];lo=np.full(3,1e9);hi=-lo
        # rechtop tekenen zoals het in de fontein staat, met de voorkant naar voren
        Q=np.eye(3)
        if g.startswith(('ridder_','reservoir','leeuwenschaal','drakenkop','wapen_')):
            d=np.array([H[0,3]-66,H[1,3]-75]);z=np.radians(45 if g in('reservoir','leeuwenschaal') else 0)
            if g.startswith(('ridder_','wapen_','drakenkop')):
                V_=np.concatenate([(lees(os.path.join(STL,p['key']+'.stl'))@np.array(p['m'])[:,:3].T+np.array(p['m'])[:,3]).reshape(-1,3) for p in L]);c=V_.mean(0)-[66,75,0];z=-np.pi/2-np.arctan2(c[1],c[0])
            Q=np.array([[np.cos(z),-np.sin(z),0],[np.sin(z),np.cos(z),0],[0,0,1]])
        for p in L:
            m=np.array(p['m']);A=Q@m;pts=(lees(os.path.join(STL,p['key']+'.stl'))@A[:,:3].T+A[:,3]).reshape(-1,3);lo=np.minimum(lo,pts.min(0));hi=np.maximum(hi,pts.max(0));M.append(dict(stl=os.path.join(STL,p['key']+'.stl'),m=A,kleur=p['kleur'],key=p['key']))
        c=np.r_[(lo+hi)[:2]/2,lo[2]]
        for m in M:m['m'][:,3]-=c;m['m']=m['m'].tolist()
        sx,sy,sz=hi-lo;k=min(520/max(sx,sy),520/sz,14);m_=.04*max(sx,sy,sz)
        vs=[ortho_view(0,(-sx/2-m_,sx/2+m_,-m_,sz+m_),k),ortho_view(90,(-sy/2-m_,sy/2+m_,-m_,sz+m_),k),ortho_view(0,(-sx/2-m_,sx/2+m_,-sy/2-m_,sy/2+m_),k,top=True)]
        kl=[m['kleur'] for m in M]
        hol=ortho_view(0,(-sx/2-m_,sx/2+m_,-m_,sz+m_),k,clip=.013)
        for m in M:
            if '_band' in m['key'] or '_sier' in m['key'] or '_groen' in m['key']:m['m'][1][3]+=.05
        r=run(M,vs+[hol]);B=[lijn(a,v,kleuren=kl,tint=.4) for a,v in zip(r[:3],vs)]+[lijn(r[3],hol,cut=True,kleuren=kl)]
        dg=np.linalg.norm([sx,sy,sz])*.56;kk=300/dg;iso=ortho_view(-32,(-dg,dg,-dg,dg),kk,el=26);mid=[{**m,'m':[[*m['m'][0]],[*m['m'][1]],[*m['m'][2][:3],m['m'][2][3]-sz/2]]} for m in M];K=kleurbeeld(mid,iso,schaduw=False,bg=PAP)
        T=Vel(2060,1590,f'{nr:02d}  {g.replace("_"," ")}',f'{len(ex)} keer printen  ·  kleuren: '+', '.join(dict.fromkeys(KLEURNAAM[tuple(q)] for q in kl)) if g!='stang' else '4 stuks messing staaf van 2 mm rond, niet geprint')
        def zet(b,cx,y,t):T.put(b,cx-b.width/2,y);T.lab(cx,y+b.height+(90 if t in('Voorzijde','Rechterzijde') else 30),t);return cx-b.width/2
        y=200;x=zet(B[0],430,y,'Voorzijde');e=m_*k;T.hor(x+e,x+B[0].width-e,y+B[0].height+22,m1(sx),y+B[0].height-e);T.ver(y+e,y+B[0].height-e,max(x-6,150),m1(sz),x0=x+e)
        x=zet(B[1],1130,y,'Rechterzijde');T.hor(x+e,x+B[1].width-e,y+B[1].height+22,m1(sy),y+B[1].height-e)
        y=890;x=zet(B[2],430,y,'Bovenzijde');zet(B[3],1130,y,'Doorsnede door het midden');T.put(K,1420,480);T.lab(1720,1110,'Zoals het gemonteerd zit')
        T.noot(['Vet: mm op modelschaal 1:12. Dun: ware grootte in cm, geschat. Printbestand: 3d-modellen/printen/3mf/'+f'{g}_{len(ex)}x.3mf' if g!='stang' else 'Vet: mm op modelschaal 1:12. Zaag op maat na passen; de staaf schuift door de leeuwtjes.'])
        T.im.save(f'{UIT}/delen/{nr:02d}-{g}.png')
def m1(x):return f'{nl(x,1)} mm\n{nl(x*1.2)} cm'
if __name__=='__main__':
    for f in sys.argv[1:] or('aanzicht','doorsnede','uiteen','delen'):globals()[f]()
