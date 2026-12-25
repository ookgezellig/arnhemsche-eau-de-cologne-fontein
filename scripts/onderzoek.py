"""Maakt de beelden bij de bevindingen (beelden/onderzoek) en de renders (beelden/renders)."""
from teken import *
from PIL import ImageOps
ON=os.path.join(HOOFD,'beelden','onderzoek');RE=os.path.join(HOOFD,'beelden','renders');MED=os.path.join(HOOFD,'bronnen','media')
C=json.load(open(os.path.join(HOOFD,'ontwerp','camera-foto-1.json'),encoding='utf8'));o,rx,up,fw=(np.array(C[k]) for k in('plaats','rechts','boven','voorwaarts'))
FOTO=ImageOps.exif_transpose(Image.open(MED+'/CUBAFotosFontein/CUBA_ph103.1a.jpg')).convert('RGB')
PRENT=ImageOps.exif_transpose(Image.open([os.path.join(MED,'CUBAd103 documentatie',f) for f in os.listdir(MED+'/CUBAd103 documentatie') if f.endswith('434.jpg')][0])).convert('RGB')
def cam(crop,z):
    x0,y0,x1,y1=crop;return dict(W=round((x1-x0)*z),H=round((y1-y0)*z),o=o.tolist(),r=rx.tolist(),u=up.tolist(),f=fw.tolist(),k=C['brandpunt_px']*z,cx=(C['midden_px'][0]-x0)*z,cy=(C['midden_px'][1]-y0)*z,persp=True,clip=None)
def proj(P):
    d=np.array(P,float)-o;w=d@fw;return C['midden_px'][0]+C['brandpunt_px']*(d@rx)/w,C['midden_px'][1]-C['brandpunt_px']*(d@up)/w
# foto -> prent: 26 met de hand aangewezen punten (zie prentfit.py)
import prentfit
def naar_prent(x,y):s=prentfit.gelijk;return s[0]*x-s[1]*y+s[2],s[1]*x+s[0]*y+s[3]
def uit_prent(crop,W,H):
    x0,y0,x1,y1=crop;s=prentfit.gelijk;a,b=(x1-x0)/W,(y1-y0)/H
    return PRENT.transform((W,H),Image.AFFINE,(s[0]*a,-s[1]*b,s[0]*x0-s[1]*y0+s[2],s[1]*a,s[0]*b,s[1]*x0+s[0]*y0+s[3]),Image.BICUBIC)
ZON=lambda n:n!='dame' and not n.startswith('nop')
def meetpunten():
    z=2.4;c=(200,280,720,900);a=FOTO.crop(c).resize((round((c[2]-c[0])*z),round((c[3]-c[1])*z)),3);V=Vel(1860,1700,'Foto 1 met meetpunten','Rode kruisen: assen van de drie kommen en de zuil. Blauw: het midden van het vierkant, berekend met perspectief.');V.put(a,60,160)
    q=lambda P:tuple(np.array([60,160])+(np.array(proj(P))-[c[0],c[1]])*z);BL=(40,110,220);D=V.d
    MP={'links':(384,590.7),'achter':(336,595.7),'rechts':(591,587),'zuil':(490.7,449)};w=lambda P:tuple(np.array([60,160])+(np.array(P)-[c[0],c[1]])*z)   # aangewezen op foto 1
    for P in MP.values():x,y=w(P);D.line((x-16,y,x+16,y),fill=(255,40,30),width=4);D.line((x,y-16,x,y+16),fill=(255,40,30),width=4)
    for a_,b_ in(('links','rechts'),('links','achter')):D.line((*w(MP[a_]),*w(MP[b_])),fill=(255,90,70),width=2)
    for (a_,b_) in(((75,-75,182),(75,75,182)),((-75,75,182),(75,75,182)),((-75,-75,182),(75,75,182)),((75,-75,182),(-75,75,182))):D.line((*q(a_),*q(b_)),fill=BL,width=2)
    x,y=q((0,0,182));D.ellipse((x-9,y-9,x+9,y+9),outline=BL,width=4);D.line((x,q((0,0,330))[1],x,q((0,0,94))[1]),fill=BL,width=2)
    x2=q((66,75,309))[0];D.line((x2,q((66,75,420))[1],x2,q((66,75,94))[1]),fill=(255,40,30),width=2)
    r=[336,384,591,proj((0,0,182))[0],490.7];print('x in foto 1: achter, links, rechts, midden, zuil',np.round(r,1),'midden op kasthoogte en voet',round(proj((0,0,94))[0],1),round(proj((0,0,8))[0],1))
    T=['In beeldpunten van foto 1:','',f'as kom linksachter  {r[0]:.0f}',f'as kom linksvoor  {r[1]:.0f}',f'as kom rechtsvoor  {r[2]:.0f}',f'berekend midden  {r[3]:.0f}',f'as van de zuil  {r[4]:.0f}','',f'De zuil staat {r[4]-r[3]:.0f} beeldpunten',"rechts van het midden.",'','Het midden volgt uit een camera die','is berekend uit zuiltjes en kommen;','die past op ruim 2 beeldpunten na.','','Foto 2 heeft vrijwel hetzelfde','standpunt en telt niet als','tweede waarneming.']
    for i,l in enumerate(T):D.text((1345,230+i*38),l,font=F(23,1 if i==0 else 0),fill=INK)
    V.im.save(ON+'/01-foto-1-met-meetpunten.jpg',quality=90)
def plattegrond():
    M=scene(ZON);k=1.9;v=ortho_view(0,(-160,160,-160,160),k,top=True);b=lijn(run(M,[v])[0],v,kleuren=[m['kleur'] for m in M],tint=.45)
    V=Vel(1820,1960,'Plattegrond met het standpunt van de fotograaf','Bovenaanzicht, circa 1:12,8. De camera is berekend uit foto 1. Ware maten zijn schattingen.');X,Y=700,190;V.put(b,X,Y);q=lambda x,y:(X+(x+160)*k,Y+(160-y)*k);D=V.d;BL=(40,110,220)
    cx,cy=q(o[0],o[1])
    for P,t in(((-75,75),'kom linksachter'),((-75,-75),'kom linksvoor'),((75,-75),'kom rechtsvoor'),((66,75),'middenzuil')):
        D.line((cx,cy,*q(*P)),fill=DIM,width=2);a=q(*P);D.ellipse((a[0]-7,a[1]-7,a[0]+7,a[1]+7),fill=DIM)
    for P in((-75,75),(-75,-75),(75,-75),(75,75)):pass
    D.polygon([q(-75,75),q(-75,-75),q(75,-75),q(75,75)],outline=BL,width=3);a=q(0,0);D.line((cx,cy,*a),fill=BL,width=2);D.ellipse((a[0]-9,a[1]-9,a[0]+9,a[1]+9),outline=BL,width=4);D.text((a[0]+16,a[1]+4),'midden',font=F(22,1),fill=BL,anchor='lm')
    D.polygon([(cx-16,cy+18),(cx+16,cy+18),(cx,cy-14)],fill=INK);dd=np.hypot(o[0],o[1]);print('camera',o,'afstand tot midden',dd,'mm =',dd*.0128,'m; hoogte',o[2]*.0128,'m; hoek',np.degrees(np.arctan2(-o[0],-o[1])))
    for i,l in enumerate(['Camera',f'{nl(dd*.0128,1)} m van het midden',f'lens circa {nl(o[2]*.0128,1)} m hoog',f'{nl(np.degrees(np.arctan2(-o[0],-o[1])))} graden links van recht vooruit']):D.text((cx+40,cy-24+i*30),l,font=F(23,1 if i==0 else 0),fill=INK,anchor='lm')
    T=['Rood: gemeten zichtlijnen.','Blauw: vierkant door de drie kommen, met het midden.','','De zuil staat op een zichtlijn rechts van het midden. Hoe diep','zij op die lijn staat, is vanaf een enkel standpunt niet te','meten. Een berekening die de grootte van de schalen meeweegt','zet haar op 66 mm rechts en 81 mm achter het midden;','het model gebruikt 66 en 75 mm. Een zuil precies in het midden,','met een vierde kom rechtsachter, past even goed op de assen.','Van die vierde kom is op de foto niets te zien (beeld 04).']
    for i,l in enumerate(T):D.text((1090,960+i*36),l,font=F(23),fill=INK)
    V.im.save(ON+'/02-plattegrond-met-standpunt.png')
FOTO3=os.path.join(MED,'CUBAFotosFontein',[f for f in os.listdir(MED+'/CUBAFotosFontein') if f.startswith('Etalage')][0])
SOORTEN=[   # naam, uitsnede uit foto 3, onderdelen, midden van het beeld (mm naast de zuil, hoogte), halve breedte in mm
 ('1  Licht, met een schild op het etiket (etage)',(2230,2612,2352,2720),('ring_a','etage'),(9,124.5),10),
 ('1  Dezelfde soort, groter (toonbank)',(2182,2764,2304,2908),('blad_rv',),(6,93.9),13.2),
 ('2  Tonvormig, donker doorschijnend glas, zonder etiket',(1342,2634,1472,2732),('ring_b','etage'),(-141,123.8),9.5),
 ('3  Vierkant, met een geplooide kap',(1366,2518,1496,2616),('ring_b','etage'),(-141,148),9.5),
 ('4  Rechthoekig, met een hoog etiket',(1342,2794,1476,2940),('blad_lv',),(-153,92.4),10.5),
 ('5  Kegelvormig, met een ovaal in het glas',(1940,2806,2110,2920),('blad_lv',),(-88,92),9.5)]
ETIKET=((2418,2868,2452,2902),(2528,2868,2562,2902))   # uitsneden uit foto 3, rechts op de toonbank
def flessen():
    f3=ImageOps.exif_transpose(Image.open(FOTO3)).convert('L');h=460;w=1130;V=Vel(2*w+140,3*(h+80)+300,'Zes soorten flessen: foto en model','Links steeds een uitsnede uit foto 3, rechts dezelfde soort in het model. Soort 6, het sierglas, is te vaag om naast elkaar te zetten.')
    for i,(t,c,wat,(cx,cz),b) in enumerate(SOORTEN):
        x,y=60+(i%2)*(w+20),170+(i//2)*(h+80);a=ImageOps.autocontrast(f3.crop(c),1).convert('RGB');a=a.resize((round(a.width*h/a.height),h),3)
        v=dict(W=2*h,H=2*h,o=[66,75-1110,163],r=[1,0,0],u=[0,0,1],f=[0,1,0],k=h/b*1110,cx=h-cx*h/b,cy=h+(cz-163)*h/b,persp=True,clip=None)
        beeld=lambda q:kleurbeeld(scene(q),v,ss=1,bg=(60,48,42)).resize((h,h),1);m=beeld(lambda n:n.startswith(wat))
        if 'ring_b' in wat:m=Image.blend(beeld(lambda n:n.startswith(wat) and '_glas' not in n),m,.72)   # doorzichtig glas: het beeld met en zonder glas gemengd
        V.put(a,x,y);V.put(m,x+a.width+8,y);V.d.text((x,y+h+22),t,font=F(24,1),fill=INK,anchor='lm')
    V.noot(['Alle kleuren zijn ingevuld, net als de vorm van het figuurtje op etiket 4. Letters of tekens zijn op geen enkel etiket te lezen.']);V.im.save(ON+'/03-zes-soorten-flessen.jpg',quality=90)
LEEUWEN=[('v2',(1755,2740,1905,3040)),('v3',(2265,2730,2405,3010)),('v4',(2725,2730,2865,3000)),('l3',(975,2710,1115,2980)),('l2',(895,2690,1025,2930))]   # uitsneden uit foto 3
def leeuwen():
    """Vijf leeuwen op de zuiltjes: boven foto 3, onder het model, gezien van de kant van de fotograaf"""
    f3=ImageOps.exif_transpose(Image.open(FOTO3)).convert('L')
    M=scene(lambda n:n.startswith(('leeuw_','stang','zuil','blad','ring','etage')));P={m['naam']:np.array(m['m'])[:,3] for m in M};w=420;V=Vel(5*(w+16)+120,1760,'De leeuwen op de zuiltjes: foto en model','Boven uitsneden uit foto 3, onder dezelfde leeuw in het model. Van links naar rechts: drie van de voorkant, twee van de linkerkant.')
    a=np.radians(20.1);fw=np.array([np.sin(a),np.cos(a),0]);r=np.array([np.cos(a),-np.sin(a),0]);c=np.array([66,75,163])-1110*fw
    for i,(n,u) in enumerate(LEEUWEN):
        x=60+i*(w+16);b=ImageOps.autocontrast(f3.crop(u),1).convert('RGB');b=ImageOps.fit(b.resize((w,round(b.height*w/b.width)),3),(w,740),3);V.put(b,x,170)
        q=np.array([*P['leeuw_'+n][:2],102.])-c;d=q@fw;k=2*w/22*d;W_,H_=2*w,1480
        v=dict(W=W_,H=H_,o=c.tolist(),r=r.tolist(),u=[0,0,1],f=fw.tolist(),k=k,cx=W_/2-(q@r)/d*k,cy=H_/2+q[2]/d*k,persp=True,clip=None);V.put(kleurbeeld(M,v,ss=1,bg=(60,48,42)).resize((w,740),1),x,926)
    V.noot(['Op de foto te zien: houding, gegroefde borst, losse poten met tenen, oren, lokken bij de kaak en op de flank. Ingevuld: ogen, neus, tanden en de rug.']);V.im.save(ON+'/09-leeuwen-op-de-zuiltjes.jpg',quality=90)
def etiket():
    """Het handelsmerk naast het etiket van een lichte fles op de toonbank, van voren en van opzij"""
    f3=ImageOps.exif_transpose(Image.open(FOTO3)).convert('L');m=Image.open(MED+'/Handelmerk_Arnhemsche_Eau_de_Colognefabriek_1876.jpg').convert('RGB');s=600;V=Vel(3*s+180,960,'Is het etiket het handelsmerk?','Het handelsmerk uit de Arnhemsche Courant van 1 maart 1876, en twee keer het etiket op foto 3.')
    for i,(b,t) in enumerate(((m,'Handelsmerk: twee schilden, helm, letters'),(f3.crop(ETIKET[0]),'Foto 3, etiket van voren: een schild, een lint'),(f3.crop(ETIKET[1]),'Foto 3, etiket van opzij'))):
        b=ImageOps.autocontrast(ImageOps.fit(b.convert('L'),(s,s),3),1).convert('RGB');V.put(b,60+i*(s+30),170);V.d.text((60+i*(s+30),170+s+26),t,font=F(24,1),fill=INK,anchor='lm')
    V.noot(['Het soort versiering lijkt op elkaar, de indeling niet. Dat het etiket het handelsmerk toont, is niet bewezen.']);V.im.save(ON+'/08-etiket-en-handelsmerk.jpg',quality=90)
def vierde():
    import copy
    M=scene(ZON);kol=('trommel','ridder','schacht','schaal','wapen','reservoir','deksel','leeuwenkop','drakenkop','maagd');B=[]
    for m in M:
        if m['naam'].startswith(kol):A=np.array(m['m']);A[:,:3]*=.87;A[:,3]=o+(A[:,3]-o)*.87;B.append(dict(m,m=A.tolist()))
        else:B.append(m)
    E=[]
    for m in M:
        if m['naam'].endswith('_vr') and m['naam'].startswith(('etage','kom','ring')):A=np.array(m['m']);A[1,3]+=150;E.append(dict(m,m=A.tolist(),kleur=(230,40,200)))
    n=len(B);B+=E;c=(430,540,640,680);z=4;v=cam(c,z);r=run(B,[v])[0];vis=r[1]>=n;alone=run(E,[v])[0][1]>=0;yy,xx=np.where(vis);print('zichtbaar %.1f%%; x %.0f-%.0f y %.0f-%.0f'%(100*vis.sum()/alone.sum(),c[0]+xx.min()/z,c[0]+xx.max()/z,c[1]+yy.min()/z,c[1]+yy.max()/z))
    f=ImageOps.autocontrast(FOTO.crop(c).resize((v['W'],v['H']),3).convert('L'),1).convert('RGB');a=np.asarray(f).copy();a[dik(rnd(vis.astype(float))>0)]=(255,0,220)
    V=Vel(1820,1500,'Stond er een vierde kom?','Als de zuil in het midden stond, zou rechtsachter een vierde kom staan. Roze: wat daarvan zichtbaar zou zijn.')
    for i,(b,t) in enumerate(((Image.fromarray(a),'Foto 1 met de berekende plek van een vierde kom'),(uit_prent(c,v['W'],v['H']),'Lijntekening, zelfde uitsnede'),(kleurbeeld(M,v,ss=1,bg=(90,75,65)),'Model met drie kommen'),(kleurbeeld(B,v,ss=1,bg=(90,75,65),res=r),'Rekenproef met vierde kom'))):
        V.put(b,60+(i%2)*860,170+(i//2)*620);V.d.text((60+(i%2)*860,170+(i//2)*620+v['H']+22),t,font=F(24,1),fill=INK,anchor='lm')
    V.noot(['Op foto 1 en 2 verspringt de helderheid op die plek niet zoals bij de echte komrand rechtsvoor. De prent toont er wel een randje.']);V.im.save(ON+'/04-stond-er-een-vierde-kom.jpg',quality=90)
def prent():
    c=(200,290,720,900);z=1.9;W_,H_=round(520*z),round(610*z);a=FOTO.crop(c).resize((W_,H_),3);b=uit_prent(c,W_,H_);V=Vel(2130,1420,'De lijntekening over foto 1 gelegd','Alleen verschoven, gedraaid en vergroot. 26 punten wijken gemiddeld 3,6 beeldpunten van foto 1 af (circa 1% van de breedte).')
    V.put(Image.blend(a.convert('L').convert('RGB'),b,.5),60,160);x=np.asarray(a.convert('L').convert('RGB')).copy();q=np.asarray(b);
    for i in range(0,W_,130):
        if (i//130)%2:x[:,i:i+130]=q[:,i:i+130]
    V.put(Image.fromarray(x),60+W_-24+40,160);V.d.text((60,1350),'Links: over elkaar. Rechts: stroken foto en prent om en om.',font=F(23),fill=INK);V.im.save(ON+'/05-lijntekening-over-foto.jpg',quality=88)
def hoek():
    a=Image.open(MED+'/ontwerpCuypersHiRes.jpg').convert('RGB');k=.68;V=Vel(1720,1840,'De presentatietekening kijkt op een hoek','Vlakke scan van het ontwerp. Maten in beeldpunten van de scan, omgerekend met de vrouw als 1,60 m (3,35 mm per beeldpunt).')
    V.put(a.resize((round(a.width*k),round(a.height*k)),3),250,170);X=lambda x:250+x*k;Y=lambda y:170+y*k;m=1.6/(2141-1664);t=lambda n:f'{nl(n*m,2)} m'
    V.hor(X(5),X(1552),Y(2168)+36,t(1547)+'\nde diagonaal, niet een zijde');V.ver(Y(615),Y(2168),215,t(2168-615),x0=X(20));V.ver(Y(1664),Y(2141),X(1552)+30,'1,60 m\n(aanname)',x0=X(1450),rechts=True);V.ver(Y(1830),Y(2141),X(1552)+170,t(2141-1830)+'\ntoonbank',x0=X(1400),rechts=True)
    for x,n in((28,'hoek links'),(777,'hoek vooraan'),(1525,'hoek rechts')):V.d.line((X(x),Y(1740),X(x),Y(2160)),fill=(40,110,220),width=2)
    V.noot(['Blauw: drie leeuwen op drie hoeken. De naam van de fabriek staat er twee keer, links en rechts van de middelste leeuw.']);V.im.save(ON+'/06-presentatietekening-op-de-hoek.jpg',quality=88)
def naast():
    M=scene(ZON);c=(200,270,720,920);v=cam(c,2.6);V=Image.new('RGB',(v['W']//2*2+10,v['H']//2),PAP);f=FOTO.crop(c).resize((v['W']//2,v['H']//2),3);V.paste(f,(0,0));V.paste(kleurbeeld(M,v,ss=2,bg=(120,100,85)),(v['W']//2+10,0));V.save(RE+'/foto-en-model.jpg',quality=90)
def renders():
    M=scene(lambda n:not n.startswith('nop'));N=scene(ZON)
    for nm,az,m in(('voorkant-schuin',-24,M),('achterkant-schuin',150,N),('linkerkant',-90,N),('rechterkant',62,N)):
        v=ortho_view(az,(-235,235,-85,455),3,el=14);kleurbeeld(m,v).save(f'{RE}/{nm}.jpg',quality=92)
    D={'ridders':(lambda n:n.startswith(('ridder','schacht','schaal','trommel')),-32,(-64,64,118,238)),'maagd':(lambda n:n.startswith(('maagd','deksel')),-20,(-34,34,342,448)),'wapen-nederland':(lambda n:n.startswith(('wapen_nl','wapenkern')),-45,(-34,34,228,292)),'wapen-keulen':(lambda n:n.startswith(('wapen_keulen','wapenkern')),195,(-34,34,228,292)),'wapen-verenigde-staten':(lambda n:n.startswith(('wapen_vs','wapenkern')),75,(-34,34,228,292)),'dame':(lambda n:n=='dame',-20,(-32,32,-3,136)),'flessen-linksvoor':(ZON,-35,(-70,70,82,190)),'flessen-rechtsvoor':(ZON,25,(-60,80,82,190))}
    for nm,(q,az,b) in D.items():
        L=scene(q);f,r,u=blik(az,8);A=np.array([0,0]);mid={'dame':(-178,-80),'flessen-linksvoor':(-75,-85),'flessen-rechtsvoor':(75,-85)}.get(nm,(66,75));d=r[0]*mid[0]+r[1]*mid[1];zc=(b[2]+b[3])/2;h=np.array([*mid,zc])@u-zc
        kleurbeeld(L,ortho_view(az,(b[0]+d,b[1]+d,b[2]+h,b[3]+h),900/(b[1]-b[0]),el=8)).save(f'{RE}/{nm}.jpg',quality=92)
if __name__=='__main__':
    for f in sys.argv[1:] or('meetpunten','plattegrond','flessen','leeuwen','etiket','vierde','prent','hoek','naast','renders'):globals()[f]()
