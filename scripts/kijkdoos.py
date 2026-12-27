"""Maakt de kijkdoos: de zaal met de fontein in laagjes, op vellen A4 om te knippen en te plakken.

    pip install numpy scipy pillow pymupdf playwright
    python scripts/kijkdoos.py            alles: pdf en beelden voor de website
    python scripts/kijkdoos.py proef      alleen de beelden van de gebouwde doos, in de tijdelijke map

De beelden komen uit de zaal van de website (kijkdoos_beelden.py). Schaal 1:45.
Het kijkgat zit op de plek van de fotograaf, zoals die uit foto 1 is teruggerekend (FOTO in site/zaal.js).
De mensen dragen niets bij zich dat op een wapen lijkt; bij de ridders zijn de zwaardjes weggelaten.
"""
import json,math,os,sys,tempfile
import numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as nd
import bouwplaat as bp
from bouwplaat import HOOFD,pad,tekst,vereenvoudig,omtrekken,oppervlak,dataurl
from kijkdoos_beelden import Kamer
UIT=os.path.join(HOOFD,'kijkdoos');WEB=os.path.join(HOOFD,'site','beelden','kijkdoos');TMP=os.path.join(tempfile.gettempdir(),'kijkdoos')
SCHAAL=45;S=1000/SCHAAL;X0,X1,Z0,Z1,HM=-7.18,3.62,-2.02,9.38,8.1       # het stuk van de zaal, in meters
B,H,D=(X1-X0)*S,HM*S,(Z1-Z0)*S;OOG=(-3.28807,1.81995,9.38283);LIP=10.;VOET=11.;PX=11.811 # 300 punten per inch
ROOD,GROEN='#7d2a20','#1f5b48'
A4L=(297.,210.)

# ---------- beelden ----------
def namen(al,pat):
    import re;return [n for n in al if re.match(pat,n)]
VOORKANT=r'(platform_v|wand_\w+_v|deur_|opschrift_v|hoekstijl_v|zuil_|leeuw_|stang_|blad_v)'
LAGEN=[ # letter, naam, plek van het vlak (z), kader x0,x1,y1, onderdelen
 ('A','de zuil met de maagd',-.9,(-1.75,1.95,5.5),r'(platform_v|wand_\w+_v|deur_|hoekstijl_v|blad_v|blad_[lr]a|trommel|ridder|schacht|schaal|reservoir|wapen|nop_wapen|deksel|drakenkop|leeuwenkop|maagd|vuldop|.*_al$)'),
 ('B','de twee standaards',.9,(-1.75,1.95,2.4),r'(platform_v|wand_\w+_v|deur_|hoekstijl_v|blad_v|(etage|ring|kom).*_v[lr]$)'),
 ('C','de toonbank met de leeuwen',1.72,(-1.85,1.8,1.6),VOORKANT+'|blad_[lr]v'),
 ('D','de vrouw van Cuypers’ tekening',.96,(-3.05,-1.65,1.85),r'dame')]
#         letter, groepje, midden x en breedte in de zaal, hoogte, plek in de doos (x, z)
MENSEN=[('E',0,-5.65,2.7,2.0,-5.6,1.7),('F',1,-4.4,1.5,2.0,-4.4,-.3),('G',2,.5,1.8,2.0,2.35,5.2),('H',3,1.2,1.2,1.5,1.05,4.35)]
def beelden():
    os.makedirs(TMP,exist_ok=True);f=lambda n:os.path.join(TMP,n+'.png');mx,mz=(X0+X1)/2,(Z0+Z1)/2;U=[0,1,0]
    with Kamer() as k:
        al=k.p.evaluate('F.dingen.map(d=>d.naam)');z=lambda n,*a,g=None:k.beeld(*a,'zaal',g,doorzichtig=False).save(f(n))
        z('achter',[1,0,0],U,[mx,HM/2,0],B/S,HM,-2,20);z('rechts',[0,0,1],U,[0,HM/2,mz],D/S,HM,0,4,g=[8]);z('links',[0,0,-1],U,[0,HM/2,mz],D/S,HM,5,15,g=[4,5])
        z('vloer',[1,0,0],[0,0,-1],[mx,3,mz],B/S,D/S,2.985,4);z('plafond',[1,0,0],[0,0,1],[mx,6,mz],B/S,D/S,2.1,20)
        for l,_,_,(a,b,h),pat in LAGEN:k.beeld([1,0,0],U,[(a+b)/2,h/2,0],b-a,h,-5,5,'fontein',namen(al,pat)).save(f(l))
        for l,g,m,b,h,_,_ in MENSEN:k.beeld([1,0,0],U,[m,h/2,[1.7,-.15,6.7,4][g]],b,h,-2,2,'mens',[g]).save(f(l))

# ---------- staande plaatjes ----------
class Plaat:
    """Een plaatje dat rechtop staat: omtrek om te knippen, met onderaan een voetje dat je naar achteren vouwt."""
    def __init__(s,letter,naam,x0,z,breed,hoog,rand=1.1,gat=(66,46,34)):
        s.l,s.naam,s.z=letter,naam,z;im=Image.open(os.path.join(TMP,letter+'.png'));s.B,s.H=breed*S,hoog*S;W_,H_=round(s.B*PX),round(s.H*PX)
        a=np.asarray(im.resize((W_,H_),Image.LANCZOS)).astype(float);al=a[...,3]/255;p=round(3*PX);a=np.pad(a[...,:3],((0,0),(p,p),(0,0)));al=np.pad(al,((0,0),(p,p)));s.B+=2*p/PX;s.x0=x0-p/PX/S
        m=al>.4;q=np.pad(m,((0,60),(0,0)),'edge');d=nd.distance_transform_edt(~q)<=rand*PX;d=nd.binary_fill_holes(d);d=nd.gaussian_filter(d.astype(float),.45*PX)>.5;d=d[:H_]
        lab,n=nd.label(d);g=nd.sum(d,lab,range(1,n+1));s.los=[round(v/PX**2,1) for i,v in enumerate(g) if i!=g.argmax()];d=lab==g.argmax()+1
        # kleur: aan de buitenrand loopt de dichtstbijzijnde kleur door, in de openingen een donkere tint
        dicht=nd.binary_fill_holes(np.pad(m,((0,1),(0,0)),constant_values=True))[:-1];vol=al>.9;i=nd.distance_transform_edt(~vol,return_distances=False,return_indices=True);C=a[i[0],i[1]];C[dicht&~m]=gat;kl=a*al[...,None]+C*(1-al[...,None]);kl[al>.9]=a[al>.9]
        s.im=np.dstack([lichter(kl),nd.binary_dilation(d,iterations=round(.5*PX))*255]).astype('uint8');s.vorm=np.dstack([s.im[...,:3],d*255])
        R=[P/PX for P in omtrekken(d) if oppervlak(P)>0];P=max(R,key=oppervlak);s.P=vereenvoudig(P,.07)
        o=s.P[s.P[:,1]>s.H-.2];s.v0,s.v1=o[:,0].min(),o[:,0].max()
    @property
    def maat(s):return s.B,s.H+VOET
def lichter(a):return (255*(np.asarray(a,float).clip(0,255)/255)**.86)   # karton drukt donkerder dan een scherm
def rgb(n,b,h):
    a=lichter(np.asarray(Image.open(os.path.join(TMP,n+'.png')).convert('RGB').resize((round(b*PX),round(h*PX)),Image.LANCZOS)))
    if n=='plafond':a=np.where((a.max(2)<105)[...,None],a*.35+np.array([112,92,68]),a)   # de donkere onderkant van de galerij lijkt anders een gat
    return Image.fromarray(a.clip(0,255).astype('uint8'))
def platen():
    L=[Plaat(l,n,k[0],z,k[1]-k[0],k[2],gat=(74,42,30)) for l,n,z,k,_ in LAGEN]
    nm=('een moeder met een kinderwagen','een man met een jongen','een vrouw en een man','een meisje')
    return L+[Plaat(l,nm[i],x-b/2,z,b,h,gat=(150,126,98)) for i,(l,g,m,b,h,x,z) in enumerate(MENSEN)]

# ---------- vellen ----------
LIJN='fill="none" stroke="#111" stroke-width=".25" stroke-linejoin="round"';VOUW='fill="none" stroke="#111" stroke-width=".2" stroke-dasharray="1.6 .9"'
def url(im,naam,q=90):
    p=os.path.join(TMP,naam);im.save(p,quality=q,subsampling=0) if naam.endswith('jpg') else im.save(p);return dataurl(p,'image/jpeg' if naam.endswith('jpg') else 'image/png')
def beeld(u,x,y,b,h):return f'<image href="{u}" x="{x:.3f}" y="{y:.3f}" width="{b:.3f}" height="{h:.3f}" preserveAspectRatio="none"/>'
def lip(x0,y0,x1,y1,kant,t='',in_=6):
    """plakrand langs de lijn van (x0,y0) naar (x1,y1), aan de kant o, b, l of r"""
    dx,dy={'b':(0,-LIP),'o':(0,LIP),'l':(-LIP,0),'r':(LIP,0)}[kant];ho=kant in 'bo';i=(in_,0) if ho else (0,in_)
    P=[(x0,y0),(x1,y1),(x1+dx-i[0],y1+dy-i[1]),(x0+dx+i[0],y0+dy+i[1])];cx,cy=(x0+x1+dx)/2,(y0+y1+dy)/2
    return f'<path d="{pad(P,1)}" fill="#dedede"/><path d="{pad([P[0],P[3],P[2],P[1]])}" {LIJN}/><path d="{pad(P[:2])}" {VOUW}/>'+tekst(cx+(0 if ho else 1.2),cy+(1.2 if ho else 0),t,3.1,0 if ho else 90)
def liniaal(x,y):return f'<path d="M{x} {y}h50'+''.join(f'M{x+i*5} {y}v{-2.4 if i%2==0 else -1.4}' for i in range(11))+f'" {LIJN}/>'+tekst(x+51.5,y,'5 cm: meet het na',2.7,0,0,'#222','start')
def nummer(nr,x,y):return f'<circle cx="{x}" cy="{y}" r="3.4" fill="#fff" stroke="#111" stroke-width=".25"/>'+tekst(x,y+1.4,str(nr),4)
def wand(nr,naam,b,lippen,onder):
    x,y=(297-b)/2,(210-H)/2;s=beeld(url(rgb(naam,b,H),naam+'.jpg'),x,y,b,H)
    t={'o':onder,'b':'Vouw naar achteren. Plak dit boven op het plafond.','l':lippen.get('l',''),'r':lippen.get('r','')}
    s+=lip(x,y+H,x+b,y+H,'o')+lip(x,y,x+b,y,'b')
    if 'l' in lippen:s+=lip(x,y,x,y+H,'l',t['l'])+lip(x+b,y,x+b,y+H,'r',t['r'])
    if not 'l' in lippen:s+=f'<path d="M{x} {y}v{H}M{x+b} {y}v{H}" {LIJN}/>'
    return s+nummer(nr,x+12,y-LIP/2)+tekst(x+b/2,y-3.7,t['b'],3.1)+tekst(x+12,y+H+6.4,t['o'],3.1,0,1,'#222','start')+liniaal(x+b-92,y+H+7)
def zet(p,x,y):
    """zet een staand plaatje op het vel"""
    s=beeld(url(Image.fromarray(p.im,'RGBA'),f'vel-{p.l}.png'),x,y,p.B,p.H);v=[(p.v0,p.H),(p.v1,p.H),(p.v1-1,p.H+VOET),(p.v0+1,p.H+VOET)];t=lambda P:np.asarray(P)+[x,y]
    s+=f'<path d="{pad(t(v),1)}" fill="#dedede"/><path d="{pad(t([v[0],v[3],v[2],v[1]]))}" {LIJN}/><path d="{pad(t(v[:2]))}" {VOUW}/>'
    # de omtrek, zonder het stuk waar het voetje zit
    Q=p.P[:-1] if np.allclose(p.P[0],p.P[-1]) else p.P;n=len(Q);op=lambda q:q[1]>p.H-.2;seg=[]
    for i in range(n):
        a,b=Q[i],Q[(i+1)%n]
        if not(op(a) and op(b)):seg.append(f'M{a[0]+x:.2f} {a[1]+y:.2f}L{b[0]+x:.2f} {b[1]+y:.2f}')
    s+=f'<path d="{"".join(seg)}" {LIJN}/>';b=p.v1-p.v0;return s+tekst(x+(p.v0+p.v1)/2,y+p.H+(7.6 if b>14 else 7),p.l,6 if b>9 else 4.6)
def vlak(nr,naam,van,deel,titel):
    """halve vloer of half plafond. deel: 0 is de helft boven in het beeld"""
    h=D/2;x,y=(297-B)/2,5.;im=rgb(naam,B,D);n=im.height//2;im=im.crop((0,n*deel,im.width,n*(deel+1)));return beeld(url(im,f'{naam}{deel}.jpg'),x,y,B,h)+f'<rect x="{x}" y="{y}" width="{B}" height="{h}" {LIJN}/>',x,y,h
def merk(P,x,y):
    """plek van elk voetje op de vloer; x en y: linksboven van de hele vloer"""
    s=''
    for p in P:
        a,b=x+(p.x0-X0)*S+p.v0,x+(p.x0-X0)*S+p.v1;v=y+(p.z-Z0)*S;R=[(a,v),(b,v),(b,v-VOET),(a,v-VOET)]
        s+=f'<path d="{pad(R,1)}" fill="#fff" fill-opacity=".28" stroke="#4a2c18" stroke-width=".25" stroke-dasharray="1 .8"/><path d="{pad(R[:2])}" stroke="#4a2c18" stroke-width=".5"/>'+tekst((a+b)/2,v-VOET/2+1.9,p.l,5.4,0,1,'#4a2c18')
    return s
def titelvel(x,y,t,u,g=4.6):return tekst(x,y,t,g,0,0,ROOD,'start','kop')+''.join(tekst(x,y+4.6+i*4,r,3.1,0,0,'#222','start') for i,r in enumerate(u))
def vellen(P):
    V=[];L={p.l:p for p in P}
    V.append(('Achterwand met het gordijn',wand(1,'achter',B,{},'Vouw naar achteren. Plak dit onder de vloer.')))
    V.append(('Rechtermuur',wand(2,'rechts',D,{'l':'Plak dit achter de achterwand (1).','r':'Plak dit op de voorkant (4).'},'Vouw naar achteren. Plak dit onder de vloer.')))
    V.append(('Linkermuur',wand(3,'links',D,{'l':'Plak dit op de voorkant (4).','r':'Plak dit achter de achterwand (1).'},'Vouw naar achteren. Plak dit onder de vloer.')))
    V.append(('Voorkant met het kijkgat',voorkant()))
    y0=5.
    s,x,y,h=vlak(5,'vloer',0,0,'');s+=f'<clipPath id="v5"><rect x="{x}" y="{y}" width="{B}" height="{h}"/></clipPath><g clip-path="url(#v5)">'+merk(P,x,y)+'</g>'+lip(x,y+h,x+B,y+h,'o','Plak dit onder de voorste helft van de vloer (6).')+nummer(5,x+8,y+8)
    q=y+h+LIP+4;s+=zet(L['E'],x+4,q)+zet(L['D'],x+75,q+6)+titelvel(x+118,q+8,'Vloer, achterste helft',['De vakjes met een letter laten zien waar elk plaatje komt.','E is een moeder met een kinderwagen. D is de vrouw van Cuypers’ tekening.','Vouw elk grijs voetje naar achteren en plak het in zijn vakje.'])+liniaal(x+118,q+34);V.append(('Vloer, achterste helft',s))
    s,x,y,h=vlak(6,'vloer',0,1,'');s+=f'<clipPath id="v6"><rect x="{x}" y="{y}" width="{B}" height="{h}"/></clipPath><g clip-path="url(#v6)">'+merk(P,x,y-h)+'</g>'+nummer(6,x+8,y+8)
    q=y+h+6;s+=zet(L['F'],x+4,q)+zet(L['G'],x+48,q)+zet(L['H'],x+99,q+(L['G'].H-L['H'].H))+titelvel(x+140,q+8,'Vloer, voorste helft',['F, G en H zijn bezoekers. Zet ze waar je wilt.','Een eigen foto kan ook: knip iemand uit','die 3,7 centimeter lang is.'])+liniaal(x+140,q+34);V.append(('Vloer, voorste helft',s))
    for i,(nr,t) in enumerate(((7,'Plafond, voorste helft'),(8,'Plafond, achterste helft'))):
        s,x,y,h=vlak(nr,'plafond',0,i,'');r=16;g=f'<rect x="{x+r}" y="{y+r}" width="{B-2*r}" height="{h-2*r}" ';s+=g+'fill="#fff" fill-opacity=".35"/>'+g+LIJN+'/>'+nummer(nr,x+8,y+8)+tekst(x+B/2,y+h/2,'Snijd dit vak open en plak er bakpapier achter.',4.6)
        if i==0:s+=lip(x,y+h,x+B,y+h,'o','Plak dit boven op de achterste helft van het plafond (8).')
        q=y+h+LIP+10;s+=titelvel(x+4,q+4,t,['De bedrukte kant komt binnen. Door het bakpapier valt licht op de fontein, zoals door het glazen dak van het Paleis.',('De kant met de grijze rand' if i==0 else 'De bovenkant van dit vel')+' ligt in het midden van de doos.'])+liniaal(x+4,q+24);V.append((t,s))
    x=14.;y=12.;a,b,c=L['A'],L['B'],L['C'];s=zet(a,x,y)+zet(b,x+95,y+4)+zet(c,x+95,y+80)
    s+=titelvel(x+190,y+8,'De fontein in drie lagen',['A: de zuil met de maagd, achteraan','B: de twee standaards, in het midden','C: de toonbank, vooraan','','Knip langs de zwarte lijn.','Vouw de grijze voetjes naar achteren.','Zet A als eerste op de vloer, dan B, dan C.'],6)+liniaal(x+190,y+60)+tekst(x+190,y+80,'Schaal 1:45. In ons model is de fontein in het echt 5,3 meter hoog.',3.1,0,0,'#222','start');V.append(('De fontein in drie lagen',s))
    return V
def voorkant():
    x,y=(297-B)/2,(210-H)/2;im=Image.open(os.path.join(TMP,'achter.png')).convert('RGB');w,h=im.size;d=im.crop((0,round(h*.14),round(w*.48),h)).resize((round(B/2*PX),round(H*PX)),Image.LANCZOS);v=Image.new('RGB',(round(B*PX),round(H*PX)));v.paste(d,(0,0));v.paste(d.transpose(Image.FLIP_LEFT_RIGHT),(d.width,0));v=Image.fromarray(lichter(np.asarray(v)).astype('uint8'))
    s=beeld(url(v,'voor.jpg'),x,y,B,H)+lip(x,y+H,x+B,y+H,'o')+lip(x,y,x+B,y,'b')+f'<path d="M{x} {y}v{H}M{x+B} {y}v{H}" {LIJN}/>'
    s+=nummer(4,x+12,y-LIP/2)+tekst(x+B/2,y-3.7,'Vouw naar achteren. Plak dit boven op het plafond.',3.1)+tekst(x+12,y+H+6.4,'Vouw naar achteren. Plak dit onder de vloer.',3.1,0,1,'#222','start')+liniaal(x+B-92,y+H+7)
    bx,by,bb,bh=x+30,y+20,B-60,66;s+=f'<rect x="{bx}" y="{by}" width="{bb}" height="{bh}" fill="#fbf3df" stroke="#b98a2e" stroke-width="1.4"/><rect x="{bx+2.6}" y="{by+2.6}" width="{bb-5.2}" height="{bh-5.2}" fill="none" stroke="{ROOD}" stroke-width=".4"/>'
    m=x+B/2;s+=tekst(m,by+17,'De reukwaterfontein',14.5,0,0,ROOD,'middle','kop')+tekst(m,by+28,'van de Arnhemsche Eau de Cologne Fabriek',6.6,0,0,GROEN,'middle','kop')+tekst(m,by+42,'Kijk door het gaatje en ga terug naar het Paleis voor Volksvlijt,',4.6,0,0)+tekst(m,by+48.5,'Amsterdam, winter 1875–1876.',4.6,0,0)+tekst(m,by+58,'Je oog zit waar de camera van de fotograaf stond.',3.9,0,1,ROOD)
    gx,gy=x+(OOG[0]-X0)*S,y+H-OOG[1]*S;s+=f'<circle cx="{gx:.2f}" cy="{gy:.2f}" r="17" fill="#fbf3df" stroke="#b98a2e" stroke-width="1.2"/><circle cx="{gx:.2f}" cy="{gy:.2f}" r="11" fill="#2a1410"/><circle cx="{gx:.2f}" cy="{gy:.2f}" r="11" {LIJN}/>'+tekst(gx,gy+1.2,'knip dit gat uit',2.7,0,0,'#fff');return s

# ---------- de doos in de computer in elkaar zetten ----------
def vlakken(P,wat='muren vloer plafond lagen mensen',merken=True):
    """alle vlakken van de doos: hoekpunt linksboven, richting naar rechts en omlaag (mm), beeld RGBA, normaal binnen"""
    V=[];q=lambda n,b,h:np.dstack([np.asarray(rgb(n,b,h).resize((round(b*6),round(h*6)),Image.LANCZOS)),np.full((round(h*6),round(b*6)),255,'uint8')])
    if 'muren' in wat:V+=[((0,H,0),(B,0,0),(0,-H,0),q('achter',B,H),1.),((B,H,0),(0,0,D),(0,-H,0),q('rechts',D,H),.96),((0,H,D),(0,0,-D),(0,-H,0),q('links',D,H),.88)]
    if 'vloer' in wat:V.append(((0,0,0),(B,0,0),(0,0,D),q('vloer',B,D),1.))
    if 'plafond' in wat:
        a=q('plafond',B,D).copy();r=round(16*6);n=len(a)//2
        for y in(0,n):a[y+r:y+n-r,r:-r]=(250,246,232,255)
        V.append(((0,H,D),(B,0,0),(0,0,-D),a,1.))
    for p in P:
        if ('lagen' in wat and p.l in 'ABCD') or ('mensen' in wat and p.l in 'EFGH') or p.l in wat.split():V.append((((p.x0-X0)*S,p.H,(p.z-Z0)*S),(p.B,0,0),(0,-p.H,0),p.vorm,1.))
    return V
def kijk(V,oog,doel,hoek,W_,H_,bg=(244,239,228),basis=None,ss=2):
    """volg vanuit het oog een straal per beeldpunt; het voorste vlak dat daar niet doorzichtig is, wint"""
    W2,H2=W_*ss,H_*ss;o=np.array(oog,float)
    if basis is None:
        f=np.array(doel,float)-o;f/=np.linalg.norm(f);r=np.cross(f,[0,1,0]);r/=np.linalg.norm(r);u=np.cross(r,f);k=W2/2/math.tan(math.radians(hoek)/2);cx,cy=W2/2,H2/2
    else:r,u,f,k,cx,cy=basis;k,cx,cy=k*ss,cx*ss,cy*ss
    x=(np.arange(W2)+.5-cx)/k;y=-(np.arange(H2)+.5-cy)/k;R=f+x[None,:,None]*np.array(r)+y[:,None,None]*np.array(u);uit=np.tile(np.array(bg,float),(H2,W2,1));diep=np.full((H2,W2),1e9)
    for p,a,b,im,l in V:
        p,a,b=(np.array(v,float) for v in(p,a,b));n=np.cross(a,b);dn=R@n;t=((p-o)@n)/np.where(np.abs(dn)<1e-9,1e-9,dn);Q=o+R*t[...,None]-p;i=Q@a/(a@a);j=Q@b/(b@b);h=(t>1)&(t<diep)&(i>=0)&(i<1)&(j>=0)&(j<1);hh,ww=im.shape[:2];C=im[(j[h]*hh).astype(int),(i[h]*ww).astype(int)];z=C[:,3]>127;I=np.nonzero(h);I=(I[0][z],I[1][z]);uit[I]=C[z,:3]*l;diep[I]=t[I]
    return Image.fromarray(uit.clip(0,255).astype('uint8')).resize((W_,H_),Image.LANCZOS)
def gemerkt(V,P):
    """de vloer met de vakjes voor de voetjes, zoals op de vellen"""
    from PIL import ImageDraw,ImageFont
    for i,v in enumerate(V):
        if v[1]==(B,0,0) and v[2]==(0,0,D):
            im=Image.fromarray(v[3]);d=ImageDraw.Draw(im);f=ImageFont.load_default(34)
            for p in P:
                x=(p.x0-X0)*S;z=(p.z-Z0)*S;R=[(x+p.v0)*6,(z-VOET)*6,(x+p.v1)*6,z*6];d.rectangle(R,fill=(226,208,178,255),outline=(74,44,24,255),width=3);d.text(((R[0]+R[2])/2,(R[1]+R[3])/2),p.l,fill=(74,44,24,255),font=f,anchor='mm')
            V[i]=(*v[:3],np.asarray(im),v[4])
    return V
def controle(P):
    """maten nakijken: alles binnen de doos, voetjes vrij van elkaar, vellen passen op A4"""
    R=[];K=[]
    for p in P:
        x=(p.x0-X0)*S;z=(p.z-Z0)*S;b0,b1=x+p.P[:,0].min(),x+p.P[:,0].max();h=p.H-p.P[:,1].min();K.append((p.l,x+p.v0,x+p.v1,z-VOET,z));assert 0<b0 and b1<B and z-VOET>0 and z<D and h<H,p.l;assert not p.los,(p.l,p.los);R.append(f'{p.l}: {b1-b0:.1f} x {h:.1f} mm, van de linkermuur {b0:.1f}, van het gordijn {z:.1f}')
    for i,a in enumerate(K):
        for b in K[:i]:assert a[2]<b[1] or b[2]<a[1] or a[4]<b[3] or b[4]<a[3],('voetjes over elkaar',a,b)
    assert D+2*LIP<=287 and H+2*LIP<=200.01 and D/2+LIP<=200;gx=(OOG[0]-X0)*S;assert abs((OOG[2]-Z1)*S)<1
    # de fontein moet door het gat helemaal te zien zijn: geen bezoeker in de lijn van het oog naar de fontein
    o=np.array([gx,OOG[1]*S,D]);A=[p for p in P if p.l in 'ABC']
    for m in (p for p in P if p.l in 'DEFGH'):
        w=lambda q,x:( (q.x0-X0)*S+x-o[0])/(D-(q.z-Z0)*S);mm=w(m,m.P[:,0].min()),w(m,m.P[:,0].max());f=min(w(a,a.P[:,0].min()) for a in A),max(w(a,a.P[:,0].max()) for a in A);over=min(mm[1],f[1])-max(mm[0],f[0])
        R.append(f'{m.l}: overlapt in beeld {max(0,over)/(f[1]-f[0]):.0%} van de fontein')
    return R+[f'doos van binnen {B:.0f} x {H:.0f} x {D:.0f} mm, gat op {gx:.1f} mm van links en {OOG[1]*S:.1f} mm hoog']
CSS="""@page l{size:297mm 210mm;margin:0}@page s{size:210mm 297mm;margin:0}*{box-sizing:border-box}html,body{margin:0;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.l{page:l;width:297mm;height:210mm;overflow:hidden;break-after:page}.l svg{display:block;width:297mm;height:210mm}.uitleg.vel{page:s;height:296.5mm}text{font-family:Tekst;fill:#222}.kop{font-family:Kop}.st img{height:62mm}.uitleg.vel>img{position:static;height:auto}"""
STAP=[('Muren en vloer','Knip de wanden (1, 2 en 3) en de vloer (5 en 6) uit. Vouw alle grijze randen naar achteren, dus van de plaatjes af. Plak eerst 5 en 6 aan elkaar. Plak dan 1 op de vloer en zet daarna 2 en 3 ertegenaan. De grijze randen zitten straks allemaal aan de buitenkant.'),
 ('De fontein','Knip A, B en C uit langs de zwarte lijn. Vouw het voetje naar achteren. Plak elk voetje in het vak met dezelfde letter. Begin met A, achteraan. Zet er dan de vrouw (D) naast.'),
 ('De bezoekers','Knip E, F, G en H uit en zet ze in de zaal. Hun vakjes zijn maar een voorstel. Houd wel de lijn tussen het kijkgat en de fontein vrij. Kijk daarvoor steeds even door het gat.'),
 ('Dicht','Knip het kijkgat uit de voorkant (4). Plak 7 en 8 aan elkaar, snijd de twee vakken open en plak er bakpapier over. Plak de voorkant vast en leg het plafond erop. Plak het plafond pas als alles goed staat.')]
def uitleg(F,n):
    u=[dataurl(f,'image/jpeg') for f in F];st=''.join(f'<div><img src="{u[i]}"><h2><b class="n">{i+1}</b>{a}</h2><p>{b}</p></div>' for i,(a,b) in enumerate(STAP))
    return f'''<div class="vel uitleg"><h1>Kijkdoos: de reukwaterfontein in 1876</h1>
<p class="in">Kijk door het gaatje en je staat in een zaal van het Paleis voor Volksvlijt in Amsterdam. Daar was de fontein van de Arnhemsche Eau de Cologne Fabriek in de winter van 1875 op 1876 te zien. Je oog zit op de plek waar de camera van de fotograaf stond.</p>
<p><b>Dit heb je nodig.</b> Een kleurenprinter, {n} vellen stevig papier van 160 tot 200 gram, een schaar, lijm, een liniaal en een stuk bakpapier. Snijd de vakken in het plafond met een mesje; dat is werk voor een volwassene. Print liggend op 100%, dus niet passend maken. Meet daarna de 5 cm op elk vel. Kras de vouwlijnen eerst met een lege balpen. Reken op een middag.</p>
<p><b>Nog niet gebouwd.</b> De computer heeft de doos in elkaar gezet en gemeten. Pas daarom alles eerst zonder lijm.</p><div class="st">{st}</div></div>
<div class="vel uitleg"><h1>Kijken maar</h1><img src="{u[4]}" style="width:100%;border-radius:1mm;margin:2mm 0 4mm"><p class="in">Zo ziet de zaal eruit door het gat. Zet de doos op de rand van een tafel, bij een raam of onder een lamp. Hij is van binnen {B/10:.0f} cm breed, {H/10:.0f} cm hoog en {D/10:.0f} cm diep. Een mens is 3,7 cm lang. De schaal is 1:{SCHAAL}.</p>
<p><b>Mooier maken.</b> Beplak de buitenkant met gekleurd papier. Neem geel of oranje vloeipapier in plaats van bakpapier. Zet een foto van jezelf naast de fontein.</p>
<p><b>Wat klopt en wat is ingevuld.</b> De fontein, het gordijn en het stuk muur ernaast volgen de foto van de fontein. De plek van het kijkgat is uit die foto teruggerekend. De krant schrijft dat de fontein in &lsquo;een der zalen&rsquo; van het Paleis stond, maar niet in welke. De zuilen, de galerij en het glazen dak komen van foto&rsquo;s van de grote zaal uit 1864. De linkermuur staat hier dichterbij dan in ons 3D-model, anders paste de zaal niet in de doos. De bezoekers zijn bedacht; hun kleding komt van modeplaten uit die jaren. De vrouw in het wit staat op de ontwerptekening van Cuypers. De fontein is een stapel platte plaatjes, dus van opzij zie je de lagen.</p></div>'''
def druk(h,uit):
    from playwright.sync_api import sync_playwright
    p=os.path.join(TMP,'druk.html');open(p,'w',encoding='utf-8').write(f'<!doctype html><html lang="nl"><meta charset="utf-8"><title>Kijkdoos Arnhemsche Eau de Cologne-fontein</title><style>{bp.stijl().replace("@page{size:210mm 297mm;margin:0}","")}{CSS}</style><body>{h}</body></html>')
    with sync_playwright() as pw:
        b=pw.chromium.launch();q=b.new_page();q.goto('file:///'+p.replace('\\','/'),wait_until='load');q.evaluate('document.fonts.ready');q.pdf(path=uit,prefer_css_page_size=True,print_background=True);b.close()
def plaatje(blz,lang):
    import fitz;z=lang/max(blz.rect.width,blz.rect.height);x=blz.get_pixmap(matrix=fitz.Matrix(z*2,z*2));return Image.frombytes('RGB',(x.width,x.height),x.samples).resize((round(x.width/2),round(x.height/2)),Image.LANCZOS)
def maken(P):
    import fitz
    for m in(UIT,WEB):os.makedirs(m,exist_ok=True)
    print(*controle(P),sep='\n');VV=vellen(P);n=len(VV);f=lambda q:os.path.join(TMP,q);druk(''.join(f'<div class="l"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 297 210">{s}</svg></div>' for _,s in VV),f('vellen.pdf'));d=fitz.open(f('vellen.pdf'));assert len(d)==n,len(d)
    # beelden bij de stappen
    vk=plaatje(d[3],2970);k=vk.width/297;x,y=(297-B)/2,(210-H)/2;voor=np.dstack([np.asarray(vk.crop([round(v*k) for v in(x,y,x+B,y+H)])),np.full((round((y+H)*k)-round(y*k),round((x+B)*k)-round(x*k)),255,'uint8')])
    oog,doel=(B*.1,H*2.3,D*2.35),(B*.5,H*.36,D*.48);F=[]
    def bewaar(im,q):p=f(q+'.jpg');im.save(p,quality=92);F.append(p);return im
    bewaar(kijk(gemerkt(vlakken(P,'muren vloer'),P),oog,doel,37,1000,740),'s1');bewaar(kijk(gemerkt(vlakken(P,'muren vloer lagen'),P),(B*.3,H*1.6,D*1.45),(B*.62,H*.3,D*.1),40,1000,740),'s2')
    op=bewaar(kijk(vlakken(P,'muren vloer lagen mensen'),oog,doel,37,1500,1110),'s3')
    karton=lambda q:np.full((8,8,4),(*q,255),'uint8');bak=np.full((round(D*3),round(B*3),4),(214,201,176,255),'uint8');r=48;h=len(bak)//2
    for q in(0,h):bak[q+r:q+h-r,r:-r]=(250,247,236,255)
    bewaar(kijk([((0,H,D),(B,0,0),(0,-H,0),voor,1.),((0,H,0),(B,0,0),(0,0,D),bak,1.),((B,H,0),(0,0,D),(0,-H,0),karton((186,172,146)),1.),((0,H,D),(0,0,-D),(0,-H,0),karton((196,182,156)),1.)],(B*.12,H*2.2,D*3.1),(B*.5,H*.42,D*.62),32,1000,740),'s4').save(os.path.join(WEB,'dicht.webp'),quality=86,method=6)
    o=((OOG[0]-X0)*S,OOG[1]*S,(OOG[2]-Z0)*S);gat=bewaar(kijk(vlakken(P),o,((.2-X0)*S,2.9*S,0),62,1500,1110),'s5');op.save(os.path.join(WEB,'open.webp'),quality=86,method=6);gat.save(os.path.join(WEB,'door-het-gat.webp'),quality=86,method=6)
    druk(uitleg(F,n),f('uitleg.pdf'));e=fitz.open(f('uitleg.pdf'));assert len(e)==2,len(e);u=fitz.open();u.insert_pdf(e);u.insert_pdf(d);u.set_metadata({'title':'Kijkdoos Arnhemsche Eau de Cologne-fontein'});p=os.path.join(UIT,'arnhemsche-eau-de-cologne-fontein-kijkdoos.pdf');u.save(p,garbage=4,deflate=True)
    for i in range(n):plaatje(d[i],1400).save(os.path.join(WEB,f'vel-{i+1}.webp'),quality=86,method=6)
    for i in range(2):plaatje(e[i],1400).save(os.path.join(WEB,f'uitleg-{i+1}.webp'),quality=86,method=6)
    print(len(u),"pagina's",round(os.path.getsize(p)/1e6,1),'MB',[t for t,_ in VV])
if __name__=='__main__':
    if 'beelden' in sys.argv or not os.path.exists(os.path.join(TMP,'H.png')):beelden()
    P=platen()
    for p in P:print(p.l,p.naam,'breed %.1f hoog %.1f'%(np.ptp(p.P[:,0]),np.ptp(p.P[:,1])),'voetje %.1f'%(p.v1-p.v0),'losse stukjes',p.los)
    if 'alleen' in sys.argv:sys.exit()
    o=((OOG[0]-X0)*S,OOG[1]*S,(OOG[2]-Z0)*S);V=vlakken(P)
    if 'proef' in sys.argv:kijk(V,o,((.2-X0)*S,2.9*S,0),62,1100,850).save(os.path.join(TMP,'door-het-gat.png'));kijk(vlakken(P,'muren vloer lagen mensen'),(B*.15,H*2.1,D*2.2),(B/2,H*.38,D*.45),42,1100,850).save(os.path.join(TMP,'open.png'))
    if 'proef' in sys.argv:sys.exit()
    maken(P)
