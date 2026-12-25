# Etageres, flessen, middenzuil, wapens en plaatsing. START HIER: python ontwerp/generator/deel2_opbouw.py
from deel1_kast import *
from deel1_kast import D,HIER
import json,math
H4=[(-9,-9),(9,-9),(-9,9),(9,9)];PA=[(8,8),(-8,-8)];PB=[(8,-8),(-8,8)]
# --- etageres
part('etagevoet','Etagère, voet',rev('voet',[(0,0),(19,0),(19,2.5),(17,5),(17,20),(19,22.5),(19,24),(0,24)])+klik('onder','voet.bottom',H4)+klik('boven','voet.top',[(7,0)])+O+bed('voet.bottom'),ROOD,3,15)
part('etage_onder','Etagère, onderste plateau',rev('plateau',[(0,0),(44,0),(46,1.5),(46,3),(45,4),(14,4),(14,20),(0,20)])+klik('onder','plateau.bottom',[(7,0)])+klik('boven','plateau.top',[(-7,0)])+O+bed('plateau.bottom'),GOUD,3,20)
part('etage_boven','Etagère, bovenste plateau',rev('plateau',[(0,0),(40.5,0),(42.5,1.5),(42.5,2.5),(41.7,3),(11.5,3),(11.5,17),(0,17)])+klik('onder','plateau.bottom',[(-7,0)])+klik('boven','plateau.top',[(0,0)])+O+bed('plateau.bottom'),GOUD,3,20)
KOM=[(0,0),(8,0),(8,1),(5.4,2),(5,2.8),(6.6,3.8),(5.6,4.8),(12,6),(19,8.6),(23,10.8),(24.4,11.4),(24.4,12.8),(23,13.2),(23.1,16),(24.2,19),(26.2,21.6),(28.4,22.8),(28.4,23.9),(30.4,24.7),(30.9,25.8),(30.5,27),(28.2,27),(25.6,23.6),(22,19.4),(19.5,15.5),(10,13),(0,13)]
part('kom_goud','Kom (schone vaas)',rev('kom',KOM)+'''  // Groef voor de groene band
  sketch bandgroef on xz { p = polygon([[22.3 mm, 13.6 mm], [22.3 mm, 16 mm], [23.4 mm, 19 mm], [24.9 mm, 21 mm], [30 mm, 21 mm], [30 mm, 13.6 mm]]) }
  band = cut(bandgroef, axis: y)
'''+klik('onder','kom.bottom',[(0,0)])+O+bed('kom.bottom'),GOUD,4,30,'kom')
part('kom_band','Kom, groene band','''  sketch p on xz { q = polygon([[22.3 mm, 13.6 mm], [22.3 mm, 16 mm], [23.4 mm, 19 mm], [24.9 mm, 21 mm], [25.74 mm, 21 mm], [24.2 mm, 19 mm], [23.1 mm, 16 mm], [23.03 mm, 13.6 mm]]) }
  ring = revolve(p, axis: y)
'''+O,GRN,3,30,'kom')
# --- flessen: vier soorten, naar foto en lijntekening; elke groep is een stevig onderdeel
GLAS="#9dbfb6"
class Laag:
    """Verzamelt per kleur de schetsen en uittrekkingen van alle flessen in een groep"""
    def __init__(s,plaat='creme'):s.k={};s.n=0;s.p=plaat
    def cil(s,kleur,naam,z0,h,vorm,draft=0,down=False):
        if kleur!=s.p and z0<1.4:   # staat op de plaat van een andere kleur
            if draft:naam=naam+'x'
            h-=1.4-z0;z0=z0 if down else 1.4
        s.n+=1;q=f'{naam}_{s.n}';e=f', draft: {draft} deg' if draft else '';e+=', down: true' if down else ''
        s.k.setdefault(kleur,[]).append(f'  sketch {q}_plan on xy({round(z0,2)} mm) {{ r = {vorm} }}\n  {q} = extrude({q}_plan, {round(h,2)} mm{e})\n')
def rond(d,P):return ' + '.join(f'repeat(circle(d: {round(d,2)} mm), at: {pl(P[i:i+60])})' for i in range(0,len(P),60))
def recht(w,h,P,dx=0,dy=0):return ' + '.join(f'repeat(rect({w} mm, {h} mm), at: {pl([(round(x+dx,2),round(y+dy,2)) for x,y in P[i:i+60]])})' for i in range(0,len(P),60))
def versmal(L,k,naam,z,d0,d1,h,vorm):L.cil(k,naam,z,h,vorm(d0),round(math.degrees(math.atan((d0-d1)/2/h)),2));return z+h
def soortA(L,P,H,d,lab):
    """hoge ronde fles die slank toeloopt, licht, met donkere dop"""
    v=lambda x:rond(x,P);n=round(max(1.9,d*.38),2)
    L.cil('creme','voet',0,.14*H,v(d));L.cil('creme','kern',.13*H,.22*H,v(d-1.6));L.cil(lab,'etiket',.14*H,.2*H,v(d)+' - ('+v(d-1.6)+')')
    L.cil('creme','romp',.34*H,.1*H,v(d));z=versmal(L,'creme','schouder',.44*H,d,d*.8,.15*H,v);z=versmal(L,'creme','hals',z,d*.8-.08,n+.1,.21*H,v)
    L.cil('creme','nek',z-.3,.92*H-z+.3,v(n));L.cil('rood','dop',.92*H,.08*H,v(n+.3))
def soortB(L,P,H,d,ronder):
    """slanke glazen fles met licht etiket en stop"""
    v=lambda x:rond(x,P);n=1.9;b=.4 if ronder else .5
    L.cil('glas','voet',0,.12*H,v(d));L.cil('glas','kern',.11*H,(b-.16)*H,v(d-1.6));L.cil('creme','etiket',.12*H,(b-.18)*H,v(d)+' - ('+v(d-1.6)+')')
    L.cil('glas','romp',(b-.06)*H,.06*H,v(d));z=versmal(L,'glas','schouder',b*H,d,n+.1,(.16 if ronder else .14)*H,v)
    L.cil('glas','nek',z-.3,.85*H-z+.3,v(n));L.cil('creme','stop',.85*H,.15*H,v(2.9))
def soortC(L,P,H,w,kant):
    """vierkante glazen fles met rechthoekig etiket en brede stop; kant = lijst van (flessen, richting)"""
    v=lambda x:recht(x,x,P)
    e=[];
    for Q,(dx,dy) in kant:
        a,b=(.8,w-2.4) if dx else (w-2.4,.8);e.append(recht(a,b,Q,dx*(w/2-.4),dy*(w/2-.4)))
    e=' + '.join(e);L.cil('glas','voet',0,2.2,v(w));L.cil('glas','kern',2.2,.36*H,f'{v(w)} - ({e})');L.cil('creme','etiket',2.2,.36*H,e)
    z=2.2+.36*H;L.cil('glas','romp',z,.1*H,v(w));z+=.1*H;h=1.7;L.cil('glas','schouder',z,h,v(w),45);z+=h
    L.cil('glas','nek',z-.3,.87*H-z+.3,rond(2.8,P));L.cil('creme','stop',.87*H,.13*H,rond(4,P))
def soortD(L,P,H,d):
    """klein buikig flesje op een voetje"""
    v=lambda x:rond(x,P);L.cil('glas','voet',0,1.7,v(3.8));L.cil('glas','buik',.38*H,.38*H-1.4,v(d),14,True);z=versmal(L,'glas','schouder',.38*H,d,2,.3*H,v)
    L.cil('glas','nek',z-.3,.84*H-z+.3,v(1.9));L.cil('creme','stop',.84*H,.16*H,v(3))
KL={'glas':(GLAS,'glas'),'creme':(CREME,'licht'),'rood':(ROOD,'doppen'),'groen':(GRN,'etiketten')};FLES={}
def groep(fn,titel,L,plaat,plaatkleur):
    volg=[plaatkleur]+[k for k in L.k if k!=plaatkleur];FLES[fn]=volg
    for k in volg:
        s=''.join(L.k.get(k,[]))
        if k==plaatkleur:s='  // Alle flessen staan samen op een plaat: een stevig onderdeel\n'+f'  sketch plaat_plan on xy {{ p = {plaat} }}\n  plaat = extrude(plaat_plan, 1.4 mm)\n'+s
        part(f'{fn}_{k}',f'{titel}, {KL[k][1]}',s+O+(bed('plaat.bottom') if k==plaatkleur else ''),KL[k][0],3,40,fn.replace('_',''))
def kring(R,steek,tel,r0=0):
    P=[]
    for j in range(tel):
        r=R-j*steek[1];n=int(2*math.pi*r/steek[0]);P+=[(round(r*math.cos(2*math.pi*(i+.5*(j%2))/n+r0),2),round(r*math.sin(2*math.pi*(i+.5*(j%2))/n+r0),2)) for i in range(n)]
    return P
def ringplaat(a,b):return f'circle(r: {a} mm) - circle(r: {b} mm)'
L=Laag();soortA(L,kring(41.4,(6.2,6),4),15.7,5.8,'groen');groep('ring_a_onder','Flessenring, grote slanke flessen',L,ringplaat(44.6,14.6),'creme')
L=Laag();soortA(L,kring(38.6,(5,4.9),5),13.5,4.6,'rood');groep('ring_a_boven','Flessenring, kleine slanke flessen',L,ringplaat(41.2,12.1),'creme')
L=Laag('glas');soortB(L,kring(42,(5.1,5),5),13.8,4.7,False);groep('ring_b_onder','Flessenring, glazen flessen',L,ringplaat(44.6,14.6),'glas')
L=Laag('glas');soortB(L,kring(38.6,(5.4,5.2),5),13,4.8,True);groep('ring_b_boven','Flessenring, rondere glazen flessen',L,ringplaat(41.2,12.1),'glas')
# toonbank: vier L-vormige bladen, nul = midden van de toonbank
def rij(x0,x1,st):n=int((x1-x0)/st+1e-6)+1;return [round(x0+(x1-x0)*i/max(1,n-1),2) for i in range(n)]
def Lplaat(P):return 'polygon(['+', '.join(f'[{x} mm, {y} mm]' for x,y in P)+'], corner: 1 mm)'
CR=(-117.6,-109.5,-101.4)
# linksvoor: vierkante glazen flessen om de hoek, daarna buikige flesjes tot het midden
vo=[(x,y) for y in CR for x in rij(-117.6,-45,8.1)];zi=[(x,y) for x in CR for y in rij(-93.3,-5.5,8.1)]
L=Laag('glas');soortC(L,vo+zi,15.4,7,[([p for p in vo if p[1]==CR[0]],(0,-1)),([p for p in zi if p[0]==CR[0]]+[(CR[0],y) for y in CR[1:]],(-1,0))])
soortD(L,[(x+(1.5 if j%2 else 0),y) for j,y in enumerate((-118.4,-112.2,-106,-99.8)) for x in rij(-37.6,-6.4,6.2)],12.4,5.2)
groep('blad_lv','Flessenblad linksvoor, vierkante en buikige flesjes',L,Lplaat([(-122,-122),(-1,-122),(-1,-96.6),(-96.6,-96.6),(-96.6,-1),(-122,-1)]),'glas')
# rechtsvoor: nog wat buikige flesjes, dan hoge slanke flessen (rechterzijde is een gok)
A4=(-118.2,-111.6,-105,-98.4)
L=Laag();soortD(L,[(x+(1.5 if j%2 else 0),y) for j,y in enumerate((-118.4,-112.2,-106,-99.8)) for x in rij(5,23.6,6.2)],12.4,5.2)
soortA(L,[(x+(0 if j%2 else 1.5),y) for j,y in enumerate(A4) for x in rij(31.5,116.6,6.75)]+[(round(118.2-(i*6.6),2),y) for i in range(4) for y in rij(-91.4,-5,6.75)],19.4,5.9,'groen')
groep('blad_rv','Flessenblad rechtsvoor, buikige en hoge flessen',L,Lplaat([(1,-122),(122,-122),(122,-1),(95.4,-1),(95.4,-95.4),(1,-95.4)]),'creme')
# linksachter: vierkant glas gaat over in hoge slanke flessen (de achterzijde is een gok)
L=Laag();soortC(L,[(x,y) for x in CR for y in rij(5.5,46,8.1)],15.4,7,[([(CR[0],y) for y in rij(5.5,46,8.1)],(-1,0))])
soortA(L,[(round(-118.2+6.6*i,2),y) for i in range(4) for y in rij(55,118.2,6.75)]+[(x,round(118.2-6.6*i,2)) for i in range(4) for x in rij(-91.4,-5,6.75)],19.4,5.9,'groen')
groep('blad_la','Flessenblad linksachter, vierkante en hoge flessen',L,Lplaat([(-122,1),(-95.4,1),(-95.4,95.4),(-1,95.4),(-1,122),(-122,122)]),'creme')
# rechtsachter: smaller, want daar staat de middenzuil (gok)
L=Laag();soortA(L,[(x,y) for x in(118.2,111.6,105) for y in rij(5,118.2,6.75)]+[(x,y) for y in(118.2,111.6) for x in rij(5,98.2,6.75)],19.4,5.9,'groen')
groep('blad_ra','Flessenblad rechtsachter, hoge flessen',L,Lplaat([(122,1),(122,122),(1,122),(1,108),(101,108),(101,1)]),'creme')
# --- middenzuil
CX,CY=66,75
TROMW=[(66,66),(84,66),(66,84),(84,84)]
_c=math.cos(math.radians(45));TROM=[(round((x-CX)*_c-(y-CY)*_c,2),round((x-CX)*_c+(y-CY)*_c,2)) for x,y in TROMW]
part('trommel','Middenzuil, trommel',rev('trommel',[(0,0),(29.4,0),(29.4,24),(0,24)])+klik('onder','trommel.bottom',TROM)+klik('boven','trommel.top',PA)+O+bed('trommel.bottom'),ROOD,3,15)
KH=[-90,-18,-162,90]
def rot(r,t,a):
    a=math.radians(a);return (round(r*math.cos(a)-t*math.sin(a),2),round(r*math.sin(a)+t*math.cos(a),2))
def boxes(r,w,dp): return ' + '.join(f'rect({dp} mm, {w} mm, center: [{rot(r,0,a)[0]} mm, {rot(r,0,a)[1]} mm], turn: {a} deg)' for a in KH)
part('ridderbasis','Middenzuil, ridderbasis',rev('basis',[(0,0),(31,0),(33,1.5),(33,2.4),(32,2.4),(32,6),(33,6),(33,6.7),(31,8),(17,8),(17,26),(0,26)])+f'''  // Vier consoles waar de ridders op staan
  sketch console_plan on xy(7.9 mm) {{ p = {boxes(24.5,9,14)} }}
  consoles = extrude(console_plan, 14.2 mm)
  // De consoles lopen naar boven breder uit
  sketch rib_plan on xy(11 mm) {{ p = {boxes(25.6,3,15.4)} }}
  ribben = extrude(rib_plan, 11.2 mm)
  sketch kraag_plan on xy(16 mm) {{ p = {boxes(25.4,10.6,15.4)} }}
  kragen = extrude(kraag_plan, 6.2 mm)
  sketch lijst_plan on xy(19.4 mm) {{ p = {boxes(26.4,12,16.2)} }}
  lijsten = extrude(lijst_plan, 2.8 mm)
  sketch plaat_plan on xy(22 mm) {{ p = {boxes(30,13.5,18)} }}
  platen = extrude(plaat_plan, 4 mm)
  sketch vak_plan on xy(26 mm) {{ p = {boxes(33,6.3,6.3)} }}
  vakken = cut(vak_plan, depth: 3.3 mm)
'''+klik('onder','basis.bottom',PA)+klik('boven','basis.top',PB)+O+bed('basis.bottom'),GOUD,3,25,'ridderbasis')
part('ridderbasis_band','Middenzuil, groene band','  sketch p on xz { q = rect(1 mm, 3.6 mm, center: [32.5 mm, 4.2 mm]) }\n  ring = revolve(p, axis: y)\n'+O,GRN,3,30,'ridderbasis')
part('schacht','Middenzuil, schacht',rev('schacht',[(0,0),(17,0),(17,2),(15.5,4),(15.5,58),(18,61),(20,63.5),(20,65),(0,65)])+klik('onder','schacht.bottom',PB)+klik('boven','schacht.top',PA)+O+bed('schacht.bottom'),ROOD,3,20)
part('schaal','Leeuwenschaal',rev('schaal',[(0,0),(31,0),(31.5,1.5),(30.5,3),(33,5),(41,6),(49,9.4),(53.2,11),(54.8,11.6),(54.8,12.2),(53.8,12.2),(56.8,18.8),(57.6,18.8),(57.6,21),(58.8,21.6),(58.8,24),(0,24)])+'''  // Kraallijst langs de rand en een geribbelde band onderaan
  sketch kraal_vorm on xz(56.6 mm) { p = circle(d: 1.9 mm, center: [0, 19.9 mm]) }
  kraal = extrude(kraal_vorm, 1.7 mm)
  kralen = spin(kraal, count: 70, about: z)
  sketch ribbel_plan on xy(0.2 mm) { p = rect(1.5 mm, 3 mm, center: [0, -31 mm]) }
  ribbel = extrude(ribbel_plan, 2.8 mm)
  ribbels = spin(ribbel, count: 48, about: z)
  // Vakjes voor de drie drakenkoppen
  sketch draakvak on schaal.top { v = rect(4.3 mm, 4.3 mm, center: [0, -51 mm]) + rect(4.3 mm, 4.3 mm, center: [36.06 mm, -36.06 mm], turn: 45 deg) + rect(4.3 mm, 4.3 mm, center: [-36.06 mm, -36.06 mm], turn: 45 deg) }
  draakgaten = cut(draakvak, depth: 3.3 mm)
  // Vier gaatjes voor de pennen op de ruggen van de ridders
  ruggaten = hole(schaal.bottom, at: [[0.00 mm, 28.00 mm],[26.63 mm, 8.65 mm],[-26.63 mm, 8.65 mm],[0.00 mm, -28.00 mm]], d: 4.5 mm, depth: 2.6 mm)
'''+klik('onder','schaal.bottom',PA)+klik('boven','schaal.top',PB)+O+bed('schaal.top'),GOUD,3,15,'schaal')
part('schaal_band','Leeuwenschaal, groene band','  sketch p on xz { q = polygon([[53.8 mm, 12.2 mm], [54.8 mm, 12.2 mm], [57.8 mm, 18.8 mm], [56.8 mm, 18.8 mm]]) }\n  ring = revolve(p, axis: y)\n'+O,GRN,3,30,'schaal')
part('schaal_sier','Leeuwenschaal, driehoeken en parels',"""  // Driehoeken en parels om en om, naar de gravure
  sketch punt_vorm on xz(50 mm) { p = polygon([[-2.2 mm, 12.5 mm], [2.2 mm, 12.5 mm], [0.5 mm, 18.4 mm], [-0.5 mm, 18.4 mm]]) }
  punt = extrude(punt_vorm, 10 mm)
  punten = spin(punt, count: 36, about: z)
  sketch parel_vorm on xz(50 mm) { p = circle(d: 2.8 mm, center: [4.85 mm, 16.8 mm]) }
  parel = extrude(parel_vorm, 10 mm)
  parels = spin(parel, count: 36, about: z)
  sketch binnen on xz { p = polygon([[0, 10 mm], [53.8 mm, 10 mm], [58.8 mm, 21 mm], [0, 21 mm]]) }
  vrij = cut(binnen, axis: y)
  sketch buiten on xz { p = polygon([[54.6 mm, 10 mm], [59.6 mm, 21 mm], [70 mm, 21 mm], [70 mm, 10 mm]]) }
  glad = cut(buiten, axis: y)
"""+O,GOUD,3,60,'schaal')
part('ridderbasis_sier','Middenzuil, bogen op de groene band',"""  // Een rij boogjes met een parel, zoals op de foto
  sketch boog_vorm on xz(32 mm) { p = circle(d: 3.4 mm, center: [0, 4.2 mm]) - circle(d: 1.8 mm, center: [0, 4.2 mm]) }
  boog = extrude(boog_vorm, 2 mm)
  bogen = spin(boog, count: 40, about: z)
  sketch binnen on xz { p = rect(33 mm, 10 mm, center: [16.5 mm, 4 mm]) }
  vrij = cut(binnen, axis: y)
  sketch buiten on xz { p = rect(20 mm, 10 mm, center: [43.6 mm, 4 mm]) }
  glad = cut(buiten, axis: y)
"""+O,GOUD,3,60,'ridderbasis')
part('wapenkern','Wapenkern',rev('kern',[(0,0),(27,0),(27,3),(24,8),(21,30),(20.5,45),(24,48),(24,51),(0,51)])+'''  // Drie steunblokken voor de wapenschilden
  sketch blok_plan on xy(12 mm) { b = spin(rect(25 mm, 14 mm, center: [0, -20.5 mm]), count: 3) }
  blokken = extrude(blok_plan, 16 mm)
'''+'''  // Liggende klikgaten voor de drie wapens
  sketch zij_vorm on xz(27.5 mm) { c = circle(d: 5.3 mm, center: [0, 20 mm]) }
  zij = cut(zij_vorm, depth: 10.5 mm)
  sketch zijgroef_vorm on xz(21.1 mm) { c = circle(d: 5.9 mm, center: [0, 20 mm]) }
  zijgroef = cut(zijgroef_vorm, depth: 2 mm)
  zijgaten = spin(zij, count: 3, about: z)
  zijgroeven = spin(zijgroef, count: 3, about: z)
'''+klik('onder','kern.bottom',PB)+klik('boven','kern.top',PA)+O+bed('kern.bottom'),ROOD,3,20)
part('reservoir','Reservoir',rev('reservoir',[(0,0),(22,0),(26,.5),(33.6,2.9),(39,5.8),(45,9.2),(50,12.4),(53.4,15.2),(55,16.8),(55.4,17.6),(55,18.4),(54.2,18.8),(50.4,22),(50.4,25),(0,25)])+'''  // Kraalrand onder de groef
  sketch kraal_vorm on xz(54 mm) { p = circle(d: 1.8 mm, center: [0, 17.6 mm]) }
  kraal = extrude(kraal_vorm, 2 mm)
  kralen = spin(kraal, count: 88, about: z)
'''+klik('onder','reservoir.bottom',PA)+klik('boven','reservoir.top',PB)+O+bed('reservoir.top'),GOUD,3,15,'reservoir')
part('deksel','Deksel met tafeltje',rev('deksel',[(0,0),(55,0),(55.6,.7),(55.4,1.8),(52,4),(42,9.8),(30,15.4),(20,19.2),(17.6,21),(9,21),(9,22.5),(5.8,25),(5.6,27.4),(7,31),(8,34),(8,36),(0,36)])+'''  sketch poten_plan on xy(20 mm) { p = repeat(rect(4.4 mm, 4.4 mm), at: grid(center: [0, 0], count: [2, 2], step: [22 mm, 22 mm])) }
  poten = extrude(poten_plan, 15.6 mm)
  // De poten lopen onderaan iets uit
  sketch teen_plan on xy(16.4 mm) { p = repeat(rect(5.8 mm, 5.8 mm, corner: 1 mm), at: grid(center: [0, 0], count: [2, 2], step: [22.8 mm, 22.8 mm])) }
  tenen = extrude(teen_plan, 4.6 mm)
  sketch blad_plan on xy(35.5 mm) { p = rect(31 mm, 31 mm, corner: 2 mm) }
  blad = extrude(blad_plan, 2.5 mm)
'''+klik('onder','deksel.bottom',PB)+klik('boven','blad.top',[(0,0)])+O+bed('deksel.bottom'),GOUD,3,20)
# --- samenstelling
import re
A=['partdown 3','assembly "Arnhemsche Eau de Cologne-fontein (P.J.H. Cuypers, 1875)" {']
nj=[0]
def place(o,x=(1,0,0),z=(0,0,1)):
    f=lambda v:'['+', '.join(f'{round(a,4)}' for a in v)+']'
    return 'place(origin: ['+', '.join(f'{round(a,3)} mm' for a in o)+f'], z: {f(z)}, x: {f(x)})'
PLACED=[]
def put(name,file,o,a=0,args='',x=None,z=(0,0,1)):
    if x is None:x=(math.cos(math.radians(a)),math.sin(math.radians(a)),0)
    PLACED.append(dict(name=name,file=file,args=args,o=o,x=x,z=z))
    A.append(f'  use {name} = part("{file}.part"{args})')
    A.append(f'  frame op_{name} = {place(o,x,z)}')
    A.append(f'  joint vast_{name} = fixed({"world" if 0 else "op_"+name}, {name}.nul, same_way: true)')
def sec(t):A.append('  // '+t)
def R2(x,y,a):
    a=math.radians(a);return (x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a))
K=['vl','vr','ar','al']   # voor-links, voor-rechts, achter-rechts, achter-links
sec('Platform: vier kwarten met koppelstukken')
for k in range(4): put('platform_'+K[k],'platform',(0,0,0),90*k)
for k in range(4):
    x,y=R2(-87,0,90*k);put('koppel_'+K[k],'vlinder',(x,y,0.2),90*k)
sec('Kast: kern, twaalf wandvakken, vier hoekstijlen, vier bladen')
put('kern','kern',(0,0,8))
Z={'v':0,'r':90,'a':180,'l':270}
for s,a in Z.items():
    xs=[-109,-41.5,41.5]
    for i in range(3):
        x,y=R2(xs[i],-119,a)
        for f in('wand_rood','wand_goud','wand_groen'):put(f'{f}_{s}{i+1}',f,(x,y,8),a,f', vak: {i}')
        put(f'opschrift_{s}{i+1}',f'opschrift_{i+1}',(x,y,8),a)
for k in range(4):
    x,y=R2(-119,-119,90*k);put('hoekstijl_'+K[k],'hoekstijl',(x,y,8),90*k)
    put('blad_'+K[k],'blad',(0,0,89),90*k)
sec('Zestien zuiltjes met leeuwen, vier per zijde, en messing stangen')
for s,a in Z.items():
    for i,u in enumerate((-124.4,-41.5,41.5,124.4)):
        x,y=R2(u,-138.7,a)
        for f in('zuil_rood','zuil_goud','leeuw'):put(f'{f}_{s}{i+1}',f,(x,y,8),a)
    x,y=R2(0,-142.7,a);put('stang_'+s,'stang',(x,y,110.6),a)
sec('Drie etageres met kommen; de zuil staat in het vierde kwart')
for k,(x,y) in {'vl':(-75,-75),'vr':(75,-75),'al':(-75,75)}.items():
    put('etagevoet_'+k,'etagevoet',(x,y,94));put('etage_onder_'+k,'etage_onder',(x,y,118));put('etage_boven_'+k,'etage_boven',(x,y,138))
    for r_,z_ in(('onder',122),('boven',141)):
        n_=('ring_b_' if k=='vl' else 'ring_a_')+r_
        for f in FLES[n_]:put(f'{n_}_{f}_{k}',f'{n_}_{f}',(x,y,z_))
    put('kom_goud_'+k,'kom_goud',(x,y,155));put('kom_band_'+k,'kom_band',(x,y,155));kd={'vl':-16,'vr':-28,'al':-13}[k];put('kom_versiering_'+k,'kom_versiering_'+k,(x,y,155),kd)
for n_ in('blad_lv','blad_rv','blad_la','blad_ra'):
    for f in FLES[n_]:put(f'{n_}_{f}',f'{n_}_{f}',(0,0,94))
sec('Middenzuil, gericht op de hoek linksvoor')
for f,z in(('trommel',94),('ridderbasis',118),('ridderbasis_band',118),('schacht',144),('schaal',209),('schaal_band',209),('schaal_sier',209),('ridderbasis_sier',118),('wapenkern',233),('reservoir',284),('deksel',309)):put(f,f,(CX,CY,z),-45)
EXTRA=[]
exec(open(HIER+'deel3_figuren.py',encoding='utf8').read())
A.append('}')
open(D+'main.asm.txt','w',encoding='utf8').write('\n'.join(A)+'\n')
if not os.path.exists(D+'design.json'):
    json.dump({"v":1,"createdOnFiles":{"v":1,"at":"2026-12-25T10:30:00Z"},"title":"Arnhemsche Eau de Cologne-fontein","units":"metric","couldInjure":False,"hideNote":True,"risks":[],"suggest":[{"title":"Try it","about":"Loop om de fontein in de zaal"},{"title":"Build it","about":"Printen en in elkaar klikken"},{"title":"Test clicks","about":"Schatting: klemt het nopje goed?"}]},open(D+'design.json','w',encoding='utf8'),ensure_ascii=False,indent=1)

json.dump(PLACED,open(HIER+'plaatsing.json','w'))
