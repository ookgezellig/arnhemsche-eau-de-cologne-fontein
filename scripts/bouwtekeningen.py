"""Maakt de bouwtekeningen in beelden/bouwtekeningen uit het model. Gebruik: python scripts/bouwtekeningen.py [aanzicht doorsnede uiteen delen]"""
from teken import *
import collections
from exporteren import groepen,lees,KLEURNAAM
UIT=os.path.join(HOOFD,'beelden','bouwtekeningen')
SCHAAL=12.8   # circa: 270 mm voor de 3,46 m van de plattegrond uit 1876
PLAAT=(-140,130,-146.6,123.4)
def m2(x):return f'{nl(x/10,1)} cm print\n{nl(x*SCHAAL/1000,2)} m echt'
ZON=lambda n:n!='dame'
def aanzicht():
    M=scene(ZON);k=2.05;V=Vel(2300,2290,'Aanzichten met maten','Elke maat staat er twee keer. Vet: hoe groot het is op de print, in cm. Dun: hoe groot het was bij de echte fontein, in m (geschat). De echte is circa 12,8 keer zo groot.')
    box=(-160,160,-6,452);vs=[ortho_view(0,box,k),ortho_view(-90,box,k),ortho_view(0,(-160,160,-160,160),k,top=True)];R=run(M,vs);kl=[m['kleur'] for m in M]
    B=[lijn(r,v,kleuren=kl,tint=.45) for r,v in zip(R,vs)];y0=190
    X=[250,1090];Z=lambda z:y0+(box[3]-z)*k
    for a,x in zip(B,X):V.put(a,x,y0)
    c=lambda x,i:X[i]+(x+160)*k
    for z0,z1,t in((0,8,0),(8,94,0),(94,182,0),(182,233,0),(233,309,0),(309,347,0),(347,444,0)):
        V.ver(Z(z1),Z(z0),190,m2(z1-z0),x0=X[0]+20)
    V.ver(Z(444),Z(0),1050-20,m2(444),x0=c(100,0)+20)
    for z,t in((94,'toonbank'),(120,'leeuwtjes en reling'),(182,'rand kom'),(233,'leeuwenschaal'),(309,'rand reservoir'),(347,'plateau maagd'),(444,'top')):
        x=1090+320*k+20;V.d.line((c(-PLAAT[2],1)+6,Z(z),x+8,Z(z)),fill=DIM);V.d.text((x+14,Z(z)),f'{t}: {nl(z/10,1)} cm print, {nl(z*SCHAAL/1000,2)} m echt',font=F(21),fill=DIM,anchor='lm')
    V.hor(c(PLAAT[0],0),c(PLAAT[1],0),Z(0)+44,m2(270)+'\nhele voetplaat',Z(0));V.hor(c(-123,1),c(123,1),Z(0)+44,m2(246)+'\nalleen de kast',Z(0))
    V.lab(X[0]+328,Z(0)+158,'Voorzijde');V.lab(X[1]+328,Z(0)+158,'Linkerzijde','gezien van links; de zuil staat rechtsachter')
    yb=1375;V.put(B[2].resize((560,560),Image.LANCZOS),330,yb);q=560/320
    P=lambda x,y:(330+(x+160)*q,yb+(160-y)*q)
    for (x,y) in((-75,-75),(75,-75),(-75,75),(66,75)):
        a,b=P(x,y);V.d.line((a-12,b,a+12,b),fill=DIM,width=2);V.d.line((a,b-12,a,b+12),fill=DIM,width=2)
    V.hor(P(-75,0)[0],P(75,0)[0],yb+585,m2(150)+'\nvan midden kom tot midden kom',P(0,-75)[1]);V.hor(P(PLAAT[0],0)[0],P(PLAAT[1],0)[0],yb+700,m2(270)+'\nhele voetplaat',P(0,PLAAT[2])[1]);V.ver(P(0,75)[1],P(0,-75)[1],290,m2(150),x0=P(-75,0)[0])
    V.lab(610,yb+815,'Bovenaanzicht','voorkant onder')
    x0=1010;y=yb+40;K=(x0,x0+560,x0+760)  # de belangrijkste maten in een tabel: wat, print, echt
    def rij(a,b,c,vet=0,y_=0):
        for x,t in zip(K,(a,b,c)):V.d.text((x,y),t,font=F(23,vet),fill=INK)
    rij('Belangrijkste maten','Print','Echte fontein',1);y+=38;V.d.line((x0,y,x0+960,y),fill=INK,width=2);y+=12
    e=lambda *q:' x '.join(nl(v*SCHAAL/1000,2) for v in q)+' m'
    for t,*q in(('Hele voetplaat',270,270),('Voetplaat, van hoek tot hoek',382),('Kast, zonder de rand van de voetplaat',246,246),('Hoogte, van vloer tot top',444),('Van midden kom tot midden kom',150),('Middenzuil: naar rechts vanaf het midden',66),('Middenzuil: naar achteren vanaf het midden',75)):rij(t,' x '.join(nl(v/10,1) for v in q)+' cm',e(*q));y+=38
    y+=26
    for l in('De voetplaat steekt op de print links 1,7 cm voorbij de kast, voor 2,4 cm en rechts 0,7 cm.','Zuiltjes met leeuwen: vier voor en vier links. Reling op de print: messing staaf van 0,2 cm.','','De maten van de echte fontein zijn schattingen, naar de voet van circa 3,46 m op de','plattegrond van 1876. Die bevestigt ook dat de middenzuil rechtsachter staat.','De hoogten zijn minder zeker dan de voetplaat.','De achterzijde en de rechterzijde van de kast zijn ingevuld.'):V.d.text((x0,y),l,font=F(23),fill=INK);y+=36
    V.im.save(UIT+'/01-aanzichten-met-maten.png')
def doorsnede():
    M=scene(ZON);kl=[m['kleur'] for m in M];k=2.3
    # onderdelen die precies in elkaar vallen een haartje verschuiven, zodat het snijvlak eenduidig is
    for m in M:
        if any(q in m['key'] for q in('_band','_groen','_sier')):m['m'][1][3]+=.06;m['m'][0][3]+=.06
        if m['key'] in('kern','schacht'):m['m'][2][3]+=.05
    V=Vel(2300,2130,'Doorsneden','Vet: maat van de print in cm. Dun: maat van de echte fontein in m, geschat (circa 12,8 keer zo groot). Gearceerd is gesneden materiaal; de printer vult dat met een raster.')
    vs=[ortho_view(0,(-155,155,-4,448),k,clip=75.3),ortho_view(0,(-155,155,-4,200),k,clip=-75.3),ortho_view(0,(-155,155,-155,155),1.72,top=True,clip=-50),ortho_view(0,(-155,155,-155,155),1.72,top=True,clip=-200)]
    R=run(M,vs);B=[lijn(r,v,cut=True,kleuren=kl) for r,v in zip(R,vs)]
    Z=lambda z:180+(448-z)*k;X=lambda x:180+(x+155)*k
    V.put(B[0],180,180)
    for z0,z1 in((0,8),(8,94),(94,144),(144,209),(209,233),(233,284),(284,309),(309,347)):V.ver(Z(z1),Z(z0),X(155)+40,m2(z1-z0),x0=X(110)+10,rechts=True)
    V.lab(X(0),Z(0)+50,'A-A: over de middenzuil en de kom linksachter','snede op 7,5 cm achter het midden van de print')
    V.hor(X(-75),X(66),Z(0)+130,m2(141),Z(0)+110)
    x1=1200;V.put(B[1],x1,300);V.lab(x1+356,300+204*k+52,'B-B: over de twee voorste kommen','snede op 7,5 cm voor het midden van de print')
    yb=1500
    for i,(b,t,s) in enumerate(zip(B[2:],('C-C: plattegrond op 5 cm hoogte van de print','D-D: plattegrond op 20 cm hoogte van de print'),('kastjes voor (ingevuld), kern in het midden, opvangvat rechtsachter (reconstructie)','de vier ridders om de schacht'))):V.put(b,300+i*980,yb);V.lab(300+i*980+266,yb+533+12,t,s)
    V.im.save(UIT+'/02-doorsneden.png')
def uiteen():
    """Alles uit elkaar, gezien van linksvoor: daar staan de acht zuiltjes en de drie stangen."""
    import re
    W={'v':(0,-1),'r':(1,0),'a':(0,1),'l':(-1,0)};HK={'vl':(-1,-1),'vr':(1,-1),'ar':(1,1),'al':(-1,1)}
    WAPEN={'nl':(-23,-23),'keulen':(-23,23),'vs':(23,-23)};DRAAK={'1':(-30,-30),'2':(-30,0),'3':(0,-30)}
    HOOG=(('etagevoet',232),('etage_onder',264),('ring_a_onder',292),('ring_b_onder',292),('etage_boven',328),('ring_a_boven',356),('ring_b_boven',356),('kom_',390),('trommel',232),('ridderbasis',272),('schacht',312),('ridder_',312),('schaal',372),('drakenkop',398),('wapenkern',422),('wapen_',422),('reservoir',472),('leeuwenkop',472),('deksel',517),('maagd',562),('toevoer',398),('vuldop',560))
    def sh(n,k):
        m=re.match(r'(wand_[a-z]+|opschrift)_([vral])\d$',n);z=re.match(r'(zuil_rood|zuil_goud|leeuw|stang)_([vl])\d?$',n)
        if n.startswith('platform'):return (*[14*c for c in HK[n[-2:]]],-75)
        if n.startswith('koppel'):return 0,0,-35
        if n.startswith(('kastje_','kastfles_')):return 0,-6,0   # de kastjes schuiven een klein stukje achter de voorwand uit
        if n.startswith('deur_'):return 0,-82,0
        if m:return W[m[2]][0]*45,W[m[2]][1]*45,0
        if n=='stang_hoek':return -115,-150,75
        if z:return W[z[2]][0]*115,W[z[2]][1]*115,(60 if z[1]=='stang' else 0)
        if n.startswith('hoekstijl'):return (*[38*c for c in HK[n[-2:]]],0)
        if k=='blad':return (*[10*c for c in HK[n[-2:]]],134)
        if re.match(r'(opvangvat|aftapkraan|afvoer_.._schuin)',n):return 0,0,102
        if n.startswith('afvoer_'):return (*[62*c for c in HK[n[-2:]]],252)
        if n.startswith('blad_'):return (*[10*c for c in {'lv':(-1,-1),'rv':(1,-1),'la':(-1,1),'ra':(1,1)}[n[5:7]]],180)
        for a,h in HOOG:
            if n.startswith(a):
                x,y=WAPEN[n.split('_')[1]] if a=='wapen_' else DRAAK[n[-1]] if a=='drakenkop' else (0,0);return x,y,h
        return 0,0,0
    M=[m for m in scene(ZON,sh) if not m['key'].startswith('nopje')];k=1.75;v=ortho_view(-28,(-330,330,-190,1035),k,el=22)
    b=kleurbeeld(M,v,schaduw=False,bg=PAP);V=Vel(1700,2375,'Uit elkaar getrokken','Alle printstukken in volgorde van bouwen, van onder naar boven, gezien van linksvoor. De klikpennen (nopjes) zijn weggelaten.');V.put(b,60,150)
    P=lambda x,y,z:(np.array([x,y,z])@np.array(v['r']),(1035-np.array([x,y,z])@np.array(v['u']))*k+150)
    L=[P(*p)[1:]+(t,) for p,t in(((66,75,957),'maagd met spons'),((77,106,886),'vuldop (reconstructie)'),((66,75,847),'deksel en plateau'),((66,75,774),'reservoir, hol'),((66,75,682),'drie wapens en drie dierenkoppen,\nwapenkern van binnen hol'),((66,40,629),'aanvoer naar de koppen\n(reconstructie)'),((66,75,594),'leeuwenschaal'),((66,75,492),'schacht en vier ridders'),((66,75,404),'ridderbasis'),((66,75,337),'trommel'),((75,-75,577),'drie kommen, zink van binnen,\nmet afvoergaatjes (reconstructie)'),((75,-75,492),'flessenringen op etag\u00e8res'),((137,-137,360),'drie afvoerbuizen (reconstructie)'),((110,-110,284),'vier flessenbladen'),((120,-120,228),'toonbank in vier delen'),((66,64,150),'opvangvat met kraan en drie schuine\nbuizen in de kast (reconstructie)'),((120,-165,60),'wanden: links en voor met panelen,\nrechts en achter vlak'),((60,-203,30),'zes deurtjes; erachter drie kastjes\nmet flesjes (ingevuld)'),((122,-255,60),'acht leeuwenzuiltjes:\nvier voor, vier links'),((122,-258,170),'drie messing stangen'),((130,-150,-71),'voetplaat in vier delen'))]
    L.sort();y0=0
    for c,t in L:
        y=max(c,y0+44);V.d.line((1185,c,1215,c,1250,y,1285,y),fill=DIM,width=2);r=t.split('\n')
        for i,q in enumerate(r):V.d.text((1295,y+i*28),q,font=F(21,1),fill=DIM,anchor='lm')
        y0=y+28*(len(r)-1)
    V.im.save(UIT+'/03-uit-elkaar-getrokken.png')
def delen(alleen=''):
    P=json.load(open(os.path.join(HOOFD,'3d-modellen','onderdelen.json')));os.makedirs(UIT+'/delen',exist_ok=True)
    for nr,(g,ex) in enumerate(groepen(P).items(),1):
        if alleen and not g.startswith(tuple(alleen.split(','))):continue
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
        T=Vel(2060,1590,f'{nr:02d}  {g.replace("_"," ")}',f'{len(ex)} keer printen  ·  kleuren: '+', '.join(dict.fromkeys(KLEURNAAM[tuple(q)] for q in kl)) if not g.startswith('stang') else 'messing staaf van 2 mm rond, niet geprint: '+('een kort stukje op de hoek' if g=='stang_hoek' else '2 stuks'))
        def zet(b,cx,y,t):T.put(b,cx-b.width/2,y);T.lab(cx,y+b.height+(90 if t in('Voorzijde','Rechterzijde') else 30),t);return cx-b.width/2
        y=200;x=zet(B[0],430,y,'Voorzijde');e=m_*k;T.hor(x+e,x+B[0].width-e,y+B[0].height+22,m1(sx),y+B[0].height-e);T.ver(y+e,y+B[0].height-e,max(x-6,150),m1(sz),x0=x+e)
        x=zet(B[1],1130,y,'Rechterzijde');T.hor(x+e,x+B[1].width-e,y+B[1].height+22,m1(sy),y+B[1].height-e)
        y=890;x=zet(B[2],430,y,'Bovenzijde');zet(B[3],1130,y,'Doorsnede door het midden');T.put(K,1420,480);T.lab(1720,1110,'Zoals het gemonteerd zit')
        T.noot(['Vet: maat van de print in mm. Dun: maat bij de echte fontein in cm, geschat. Printbestand: 3d-modellen/printen/3mf/'+f'{g}_{len(ex)}x.3mf' if not g.startswith('stang') else 'Vet: maat van de print in mm. Dun: maat bij de echte fontein in cm, geschat. Zaag op maat na passen; de staaf schuift door de leeuwtjes.'])
        T.im.convert('RGB').quantize(256,method=0,dither=0).save(f'{UIT}/delen/{nr:02d}-{g}.png',optimize=True)
def m1(x):return f'{nl(x,1)} mm print\n{nl(x*SCHAAL/10)} cm echt'
if __name__=='__main__':
    for a in sys.argv[1:] or('aanzicht','doorsnede','uiteen','delen'):   # bijvoorbeeld: delen:zuiltje,flessenring_glas
        f,_,x=a.partition(':');globals()[f](*([x] if x else []))
