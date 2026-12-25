# Kast, zuiltjes, toonbank en klikpennen
import os,math
import os
HIER=os.path.dirname(os.path.abspath(__file__))+'/'
D=os.path.normpath(HIER+'../partdown')+'/'
GRN="#2f5d4c"
ZINK="#8f979b"
GOUD,ROOD,BLAUW,CREME,ZWART="#b9923f","#a33a30","#1d4d66","#efe6cf","#2c2c30"
def part(fn,title,body,color,w=3,inf=20,piece=None,extra="",head=""):
    m=f'made by print(walls: {w}, infill: {inf}'+(f', multicolor: true, piece: "{piece}"' if piece else '')+extra+')'
    s=f'partdown 3\npart "{title}" {{\n  material "PETG"\n  color "{color}"\n  {m}\n{head}\n'+body.strip('\n')+'\n}\n'
    open(D+fn+'.part.txt','w',encoding='utf8').write(s)
O='  // De plaats in de fontein, gemeten vanaf de eigen nul van dit onderdeel\n  frame nul = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n'
def bed(face): return f'  frame print_bed = place({face}, at: [0, 0])\n'
def klik(n,face,pts,why="Gat met klikgroef voor een nopje"):
    if face.endswith('.bottom'): pts=[(x,-y) for x,y in pts]   # een ondervlak telt y andersom
    P='['+', '.join(f'[{x} mm, {y} mm]' for x,y in pts)+']'
    return f'''  // {why}
  {n} = hole({face}, at: {P}, d: 5.3 mm, depth: 10.5 mm)
  sketch {n}_groef_vorm on {face} {{ ring = repeat(circle(d: 5.9 mm), at: {P}) }}
  {n}_groef = cut({n}_groef_vorm, from: 6.4 mm, depth: 2 mm)
'''
def pl(pts): return '['+', '.join(f'[{x} mm, {y} mm]' for x,y in pts)+']'
def rev(n,pts): return f'  sketch {n}_profiel on xz {{ helft = polygon({pl(pts)}) }}\n  {n} = revolve({n}_profiel, axis: y)\n'

# ---- klikpen
part('nopje','Klikpen (nopje)','''
  param klikrug = 5.6 mm in 5.3..5.8 mm "Dikte van de klikrug"
  // De pen, met een rug die in de groef van het gat klikt
  sketch helft on xz { p = polygon([[0, -10 mm], [1.9 mm, -10 mm], [2.5 mm, -9 mm], [2.5 mm, -8.3 mm], [klikrug / 2, -7.7 mm], [klikrug / 2, -7.1 mm], [2.5 mm, -6.5 mm], [2.5 mm, 6.5 mm], [klikrug / 2, 7.1 mm], [klikrug / 2, 7.7 mm], [2.5 mm, 8.3 mm], [2.5 mm, 9 mm], [1.9 mm, 10 mm], [0, 10 mm]]) }
  pen = revolve(helft, axis: y)
  // Twee platte kanten: de pen wordt liggend geprint, dus sterk langs de lagen
  voorkant_plat = cut(above: xz(2.1 mm))
  achterkant_plat = cut(below: xz(-2.1 mm))
  // Sleuven waardoor de vingers kunnen veren
  sketch sleuf on xz { s = rect(1.2 mm, 9.5 mm, center: [0, 5.75 mm]) + rect(1.2 mm, 9.5 mm, center: [0, -5.75 mm]) }
  sleuven = cut(sleuf)
'''+O+'  frame print_bed = place(origin: [0, -2.1 mm, 0], z: [0, -1, 0], x: [1, 0, 0])\n',ZWART,3,100)

# ---- platform kwart (kwadrant -x,-y ; hoek op 0,0)
# Plaat van 27 x 27 cm, naar foto 3 (266 x 268 mm): links 17 en voor 23,6 mm voorbij de kast, achter gelijk met de voet linksachter
PX,PY=(-140,130),(-146.6,123.4)
VOOR=[(-118,-139),(-38,-139),(42,-139),(122,-139)];LINKS=[(-132,117.9),(-132,37.3),(-132,-42),(-132,-121.3)]
for nm,sx,sy,ti in(('vl',-1,-1,'linksvoor'),('vr',1,-1,'rechtsvoor'),('ar',1,1,'rechtsachter'),('al',-1,1,'linksachter')):
    X=PX[sx>0];Y=PY[sy>0];r=lambda x0,x1:(round(abs(x1-x0),2),round((x0+x1)/2,2))
    w_,cx=r(.05*sx,X);h_,cy=r(.05*sy,Y);Z=[p for p in VOOR+LINKS if p[0]*sx>0 and p[1]*sy>0]
    pp=lambda L:pl([(x*sx,y*sy) for x,y in L]);ond=lambda L:pl([(x*sx,-y*sy) for x,y in L])
    part('platform_'+nm,'Platform, kwart '+ti,f"""
  sketch plan on xy {{ p = rect({w_} mm, {h_} mm, center: [{cx} mm, {cy} mm]) }}
  plaat = extrude(plan, 8 mm)
  rand = chamfer(edges(plaat.top, {'plaat.front + ' if sy<0 else ''}plaat.{'left' if sx<0 else 'right'}), 0.6 mm)
"""+(f"""  // Vakken waar de leeuwenzuiltjes in staan
  sketch zuilvakken on xy(8 mm) {{ v = repeat(rect(7.7 mm, 7.7 mm), at: {pl(Z)}) }}
  zuilgaten = cut(zuilvakken, depth: 5 mm)
""" if Z else '')+f"""  // Sleuf waar de wanden en de hoekstijl in zakken
  sketch wandsleuf on xy(8 mm) {{ s = polygon({pp([(-1,119.2),(119.2,119.2),(119.2,-1),(110.8,-1),(110.8,110.8),(-1,110.8)])}) + rect(12 mm, 12 mm, center: [{113.2*sx} mm, {113.2*sy} mm]) }}
  wandgroef = cut(wandsleuf, depth: 2.7 mm)
  // De kernkolom houdt de vier kwarten in het midden bij elkaar
  sketch kernvak on xy(8 mm) {{ k = rect(8.3 mm, 8.3 mm, center: [{14*sx} mm, {14*sy} mm]) }}
  kerngat = cut(kernvak, depth: 5 mm)
  // Halve vlinder-uitsparingen in de onderkant voor de koppelstukken
  sketch vlinders on plaat.bottom {{ h = polygon({ond([(90,-1),(90,0),(94.2,0),(97.2,10.2),(76.8,10.2),(79.8,0),(84,0),(84,-1)])}) + polygon({ond([(-1,90),(0,94.2),(10.2,97.2),(10.2,76.8),(0,79.8),(-1,84)])}) }}
  vlindergaten = cut(vlinders, depth: 4.4 mm)
"""+O+bed('plaat.bottom'),ZWART,3,15)
part('vlinder','Koppelstuk voor het platform','''
  sketch plan on xy { p = polygon([[-7 mm, 0], [-10 mm, 10 mm], [10 mm, 10 mm], [7 mm, 0], [10 mm, -10 mm], [-10 mm, -10 mm]]) }
  plaat = extrude(plan, 4 mm)
'''+O+bed('plaat.bottom'),ZWART,3,40)

# ---- kernkolom z8(-5)..82
part('kern','Kernkolom onder de toonbank','''
  sketch plan on xy { p = rect(48 mm, 48 mm, corner: 3 mm) }
  kolom = extrude(plan, 74 mm)
  // Vier poten zakken in de vier platformkwarten
  sketch poten_plan on kolom.bottom { v = repeat(rect(8 mm, 8 mm), at: grid(center: [0, 0], count: [2, 2], step: [28 mm, 28 mm])) }
  poten = extrude(poten_plan, 4.7 mm)
'''+klik('nopgaten','kolom.top',[(-14,-14),(14,-14),(-14,14),(14,14)])+O+bed('kolom.top'),ROOD,3,12)

# ---- wanden. lokaal: x breedte, z hoogte vanaf 8 (sleufdiepte -2.7), voorvlak y=0, achter y=8
WH='''  param vak: count = 0 in 0..2 "Vak: 0 links, 1 midden, 2 rechts"
  // Het middenvak is breder, zodat de zuiltjes voor de naden staan
  let breed = [67.4 mm, 82.9 mm, 67.4 mm][vak]
  let paneel = breed / 2 - 6 mm
  let midden = [breed / 4 + 0.5 mm, breed * 3 / 4 - 0.5 mm]
'''
part('wand_rood','Wandpaneel, raamwerk',WH+'''
  sketch vlak on xz { p = rect(breed, 83.2 mm, center: [breed / 2, 39.1 mm]) }
  wand = extrude(vlak, 8 mm, down: true)
  // Twee treden plint
  sketch plint_laag on xz { p = rect(breed, 10 mm, center: [breed / 2, 5 mm]) }
  plint1 = extrude(plint_laag, 4 mm)
  sketch plint_hoog on xz { p = rect(breed, 7 mm, center: [breed / 2, 13.4 mm]) }
  plint2 = extrude(plint_hoog, 2 mm)
  // Verdiepte panelen en fries
  sketch panelen on xz { p = repeat(rect(paneel, 48 mm), at: [[midden[0], 43 mm], [midden[1], 43 mm]]) }
  paneelvakken = cut(panelen, depth: 3.2 mm)
  sketch friesvak on xz { p = rect(breed - 4 mm, 8 mm, center: [breed / 2, 75.5 mm]) }
  fries = cut(friesvak, depth: 2 mm)
  // Halfhoutse naden: de rechterkant valt achter het volgende deel
  sketch lip_plan on yz(0) { p = rect(4.3 mm, 90 mm, center: [6 mm, 40 mm]) }
  lipsponning = cut(lip_plan, depth: 0)
'''.replace('''  sketch lip_plan on yz(0) { p = rect(4.3 mm, 90 mm, center: [6 mm, 40 mm]) }
  lipsponning = cut(lip_plan, depth: 0)
''','''  sketch sponning_vorm on wand.back { p = rect(4.2 mm, 83.2 mm, center: [-2.1 mm, 39.1 mm]) }
  sponning = cut(sponning_vorm, depth: 4.2 mm)
  sketch lip_vorm on xz(-4.1 mm) { p = rect(4 mm + 1 mm, 83.2 mm, center: [breed + 1.5 mm, 39.1 mm]) }
  lip = extrude(lip_vorm, 3.9 mm, down: true)
''')+O+bed('wand.back'),ROOD,3,20,'wand')
q=open(D+'wand_rood.part.txt',encoding='utf8').read()
q=q.replace('Wandpaneel, raamwerk','Wandpaneel, vlak (niet zichtbare zijde)').replace(', multicolor: true, piece: "wand"','').replace('paneelvakken = cut(panelen, depth: 3.2 mm)','paneelvakken = cut(panelen, depth: 1.2 mm)').replace('Verdiepte panelen en fries','Ondiepe panelen; hoe deze zijden eruitzagen, is niet bekend')
i_=q.index('  sketch friesvak');j_=q.index('  // Halfhoutse naden');open(D+'wand_vlak.part.txt','w',encoding='utf8').write(q[:i_]+q[j_:])
part('wand_goud','Wandpaneel, goudwerk',WH+'''
  // Briefpanelen met spitse einden, zoals op de kleurtekening
  let b = paneel / 2 - 1.8 mm
  sketch vouw_plan on xz(-2 mm) {
    vouw = path([-b, -21 mm], line([-b * 0.55, -20 mm]), line([-b * 0.5, -17.5 mm]), arc([0, -10 mm], radius: 12 mm, way: ccw), arc([b * 0.5, -17.5 mm], radius: 12 mm, way: ccw), line([b * 0.55, -20 mm]), line([b, -21 mm]), line([b, 21 mm]), line([b * 0.55, 20 mm]), line([b * 0.5, 17.5 mm]), arc([0, 10 mm], radius: 12 mm, way: ccw), arc([-b * 0.5, 17.5 mm], radius: 12 mm, way: ccw), line([-b * 0.55, 20 mm]), line([-b, 21 mm]))
    p = repeat(vouw, at: [[midden[0], 43 mm], [midden[1], 43 mm]])
  }
  vouwen = extrude(vouw_plan, 1 mm)
  // Dunne ribben met een bolletje boven en onder (foto 3)
  sketch rib_plan on xz(-2 mm) {
    p = repeat(rect(1 mm, 41 mm, center: [-b * 0.66, 0]) + rect(1 mm, 41 mm) + rect(1 mm, 41 mm, center: [b * 0.5, 0]) + circle(d: 2.4 mm, center: [-b * 0.66, 20.5 mm]) + circle(d: 2.4 mm, center: [-b * 0.66, -20.5 mm]) + circle(d: 2.4 mm, center: [0, 20.5 mm]) + circle(d: 2.4 mm, center: [0, -20.5 mm]) + circle(d: 2.4 mm, center: [b * 0.5, 20.5 mm]) + circle(d: 2.4 mm, center: [b * 0.5, -20.5 mm]), at: [[midden[0], 43 mm], [midden[1], 43 mm]])
  }
  ribben = extrude(rib_plan, 1.9 mm)
  // Rond stangetje met spitse voet, rechts in elk paneel
  sketch stang_plan on xz(-2 mm) {
    p = repeat(polygon([[b * 0.88 - 0.8 mm, 22 mm], [b * 0.88 - 0.8 mm, -17 mm], [b * 0.88, -20.4 mm], [b * 0.88 + 0.8 mm, -17 mm], [b * 0.88 + 0.8 mm, 22 mm]]) + rect(2.4 mm, 1.2 mm, center: [b * 0.88, -16 mm]) + rect(2.4 mm, 1.2 mm, center: [b * 0.88, 19 mm]), at: [[midden[0], 43 mm], [midden[1], 43 mm]])
  }
  stangen = extrude(stang_plan, 2.6 mm)
  // Slank zuiltje met spitse voet op de naad met het volgende vak
  sketch naad_plan on xz { p = polygon([[breed - 2.6 mm, 68 mm], [breed - 2.6 mm, 24 mm], [breed - 1.6 mm, 19.5 mm], [breed - 0.6 mm, 24 mm], [breed - 0.6 mm, 68 mm]]) + rect(2.8 mm, 1.4 mm, center: [breed - 1.6 mm, 68 mm]) + rect(2.8 mm, 1.2 mm, center: [breed - 1.6 mm, 26 mm]) }
  naadzuil = extrude(naad_plan, 1 mm)
  // Lijst om elk paneel
  sketch lijst_plan on xz(-2 mm) { p = repeat(rect(paneel, 48 mm) - rect(paneel - 1.8 mm, 46.2 mm), at: [[midden[0], 43 mm], [midden[1], 43 mm]]) }
  lijsten = extrude(lijst_plan, 2 mm)
'''+O,GOUD,3,20,'wand')
def BLAD(i):
    mx=[33.7,41.45,33.7][i];u=[27.6,34.6,27.6][i];L=[]
    for s in(1,-1):
        x=lambda t:round(mx+s*(u+t),2)
        L+=[f'rect(5.4 mm, 0.8 mm, center: [{x(0)} mm, 75.5 mm])',f'circle(d: 1.7 mm, center: [{x(2.9)} mm, 75.5 mm])']
        for t in(-1.9,.5):
            for q in(1,-1):L.append('polygon('+pl([(x(t),75.5),(x(t+.5),75.5+q*1.9),(x(t+1.9),75.5+q*2.7),(x(t+1.9),75.5+q*1.2),(x(t+1.3),75.5)][::s*q])+')')
    return ' + '.join(L)
for i,(t,b) in enumerate((("ARNHEMSCHE",67.4),("EAU DE COLOGNE",82.9),("FABRIEK",67.4))):
    part(f'opschrift_{i+1}','Opschrift '+t,f'''
  // Gouden letters op het groene fries; per zijde drie vakken, als op de foto
  sketch letters on xz(-0.8 mm) {{ t = text("{t}", height: 4.6 mm, font: serif, at: [{b/2} mm, 73.2 mm], align: center) }}
  // Bladversiering links en rechts van het woord (foto 3)
  sketch blad_vorm on xz(-0.8 mm) {{ b = {BLAD(i)} }}
  bladwerk = extrude(blad_vorm, 0.8 mm)
  opschrift = extrude(letters, 0.8 mm)
'''+O,GOUD,3,20,'wand')
part('wand_groen','Wandpaneel, groene velden',WH+'''
  sketch velden on xz(-3.2 mm) { p = repeat(rect(paneel, 48 mm), at: [[midden[0], 43 mm], [midden[1], 43 mm]]) }
  veld = extrude(velden, 1.2 mm)
  sketch fries_plan on xz(-2 mm) { p = rect(breed - 4 mm, 8 mm, center: [breed / 2, 75.5 mm]) }
  friesveld = extrude(fries_plan, 1.2 mm)
'''+O,GRN,3,20,'wand')
part('hoekstijl','Hoekstijl','''
  // Lokale nul: de buitenhoek van de kast; het lichaam loopt naar +x en +y
  sketch plan on xy(-2.5 mm) { p = rect(9.9 mm, 9.9 mm, center: [4.95 mm, 4.95 mm]) }
  stijl = extrude(plan, 83.2 mm)
  sketch plint_a on xy { p = rect(13.9 mm, 13.9 mm, center: [2.95 mm, 2.95 mm]) }
  plint1 = extrude(plint_a, 10 mm)
  sketch plint_b on xy(9.9 mm) { p = rect(11.9 mm, 11.9 mm, center: [3.95 mm, 3.95 mm]) }
  plint2 = extrude(plint_b, 7 mm)
  // Naad naar de wand rechts (langs +x): lip achter de wand
  sketch lip_plan on xy(-2.5 mm) { p = rect(5 mm, 3.9 mm, center: [11.4 mm, 6.05 mm]) }
  lip = extrude(lip_plan, 83.2 mm)
  // Sponning voor de lip van de andere wand (langs +y)
  sketch sponning_plan on xy(81 mm) { p = rect(4.3 mm, 4.3 mm, center: [6.15 mm, 8.05 mm]) }
  sponning = cut(sponning_plan, depth: 90 mm)
'''+O+bed('stijl.bottom'),ROOD,4,30)
# tegel z89..94, lokale nul: midden toonbank, hoogte 89 ; kwadrant -x-y
KG=[(-75-9,-75-9),(-75+9,-75-9),(-75-9,-75+9),(-75+9,-75+9)]
part('blad','Toonbankblad, kwart','''
  sketch plan on xy { p = rect(123.9 mm, 123.9 mm, center: [-62 mm, -62 mm]) }
  blad = extrude(plan, 5 mm)
  // Geprofileerde rand
  rand = chamfer(edges(blad.bottom, blad.front + blad.left), 2.5 mm)
  bovenrand = fillet(edges(blad.top, blad.front + blad.left), 0.8 mm)
  // Ribben die binnen de wanden vallen en het blad stijf maken
  sketch ribben on xy { r = rect(103 mm, 3 mm, center: [-52.5 mm, -109 mm]) + rect(3 mm, 103 mm, center: [-109 mm, -52.5 mm]) + rect(80 mm, 3 mm, center: [-68 mm, -40 mm]) + rect(3 mm, 80 mm, center: [-40 mm, -68 mm]) }
  verstijving = extrude(ribben, 7 mm, down: true)
  // Dikke voeten rond de nopgaten
  sketch voeten on xy { v = rect(30 mm, 30 mm, center: [-75 mm, -75 mm], corner: 3 mm) + rect(20 mm, 20 mm, center: [-14 mm, -14 mm], corner: 2 mm) }
  dikte = extrude(voeten, 7 mm, down: true)
  // Doorgang voor de afvoerbuis van de kom
  sketch doorgang_plan on blad.top { p = circle(d: 5.4 mm, center: [-75 mm, -75 mm]) }
  doorgang = cut(doorgang_plan, depth: 12.1 mm)
'''+klik('nopgaten','blad.top',KG)+'''  // Van onderaf op de kernkolom
  kerngat = hole(dikte.end.near([-14 mm, -14 mm, -7 mm]), at: [[-14 mm, -14 mm, -7 mm]], d: 5.3 mm, depth: 10.5 mm)
  sketch kerngroef_vorm on xy(-7 mm) { ring = circle(d: 5.9 mm, center: [-14 mm, -14 mm]) }
  kerngroef = extrude_dummy
'''.replace('''  sketch kerngroef_vorm on xy(-7 mm) { ring = circle(d: 5.9 mm, center: [-14 mm, -14 mm]) }
  kerngroef = extrude_dummy
''','''  sketch kerngroef_vorm on xy(1.4 mm) { ring = circle(d: 5.9 mm, center: [-14 mm, -14 mm]) }
  kerngroef = cut(kerngroef_vorm, depth: 2 mm)
''')+O+bed('blad.top'),ZINK,3,20)

# ---- zuiltje + leeuw
part('zuil_rood','Zuiltje, rode schacht','''
  // De pen onderaan staat 4,7 mm in het platform
  sketch pen_plan on xy(-4.7 mm) { p = rect(7.3 mm, 7.3 mm) }
  pen = extrude(pen_plan, 5 mm)
  // Twee blokken met afgeschuinde randen
  sketch voet1 on xy { p = rect(11 mm, 11 mm) }
  sokkel = extrude(voet1, 6.6 mm)
  sketch voet2 on xy(6.5 mm) { p = rect(11 mm, 11 mm) }
  helling = extrude(voet2, 1.5 mm, draft: 40 deg)
  sketch voet3 on xy(7.8 mm) { p = rect(8.8 mm, 8.8 mm) }
  blok = extrude(voet3, 5.4 mm)
  sketch voet4 on xy(13.1 mm) { p = rect(8.8 mm, 8.8 mm) }
  helling2 = extrude(voet4, 1.2 mm, draft: 40 deg)
  sketch achtkant on xy(14.1 mm) { p = rect(7 mm, 7 mm) & rect(7 mm, 7 mm, turn: 45 deg) }
  nek = extrude(achtkant, 4 mm)
  // Kleine piramides op de hoeken
  sketch punt_plan on xy(14.1 mm) { p = repeat(polygon([[-1 mm, -1 mm], [1 mm, -1 mm], [1 mm, 1 mm], [-1 mm, 1 mm]]), at: [[2.6 mm, 2.6 mm], [-2.6 mm, 2.6 mm], [2.6 mm, -2.6 mm], [-2.6 mm, -2.6 mm]]) }
  punten = extrude(punt_plan, 2.6 mm, draft: 18 deg)
  sketch schacht_plan on xy(18 mm) { p = circle(d: 7 mm) }
  schacht = extrude(schacht_plan, 56.1 mm)
  // Groef voor de gouden spiraal
  sketch band on xz { p = rect(2 mm, 2.4 mm, center: [3.4 mm, 22 mm]) }
  spiraal = cut(band, along: helix(pitch: 6.8 mm, turns: 7.2))
  sketch ringgroef on xz { p = rect(4 mm, 1.2 mm, center: [5 mm, 18.6 mm]) + rect(4 mm, 1 mm, center: [5 mm, 20.6 mm]) + rect(4 mm, 1 mm, center: [5 mm, 73.6 mm]) }
  ringgroeven = cut(ringgroef, axis: y)
'''+O+bed('pen.bottom'),ROOD,4,60,'zuil')

part('zuil_goud','Zuiltje, gouden spiraal en kapiteel',"""
  sketch band on xz { p = rect(1.6 mm, 2.4 mm, center: [3.2 mm, 22 mm]) }
  spiraal = sweep(band, along: helix(pitch: 6.8 mm, turns: 7.2))
  // Ringen onder en boven de schacht
  sketch ring_prof on xz { p = rect(1.2 mm, 1.2 mm, center: [3.6 mm, 18.6 mm]) + rect(1.2 mm, 1 mm, center: [3.6 mm, 20.6 mm]) + rect(1 mm, 1 mm, center: [3.6 mm, 73.6 mm]) }
  ringen = revolve(ring_prof, axis: y)
  // Kapiteel: kelk met knoppen en een dekplaat
  sketch kelk1 on xy(74.1 mm) { p = circle(d: 7 mm) }
  sketch kelk2 on xy(77.6 mm) { p = rect(11 mm, 11 mm, corner: 1 mm) }
  kelk = loft([kelk1, kelk2])
  sketch dek_plan on xy(77.5 mm) { p = rect(12 mm, 12 mm, corner: 0.8 mm) }
  dekplaat = extrude(dek_plan, 1.5 mm)
  knoppen = sculpt([
    ball([4.8 mm, -4.8 mm, 76.6 mm], d: 2.6 mm, spin: 4),
    ball([0, -5.2 mm, 76.4 mm], d: 2.4 mm, spin: 4)
  ], blend: 0.2 mm, detail: 0.3 mm)
"""+O,GOUD,4,60,'zuil')
LEEUW="""
  // Zittende leeuw, slank en rechtop, kijkend naar buiten (-y), met de stang in de bek (foto 3)
  leeuw = sculpt([
    slab(rect(10.5 mm, 10.5 mm, corner: 1 mm), 1.6 mm, on: xy, round: 0.3 mm, at: [0, 0, 79.7 mm]),
    limb([[0, 2.4 mm, 83 mm], [0, 1.4 mm, 87.6 mm], [0, -0.6 mm, 92.4 mm], [0, 0.4 mm, 97 mm], [0, 0.2 mm, 100.6 mm], [0, -0.8 mm, 103 mm]], d: [[8 mm, 6.6 mm, 6 mm], [6.6 mm, 6.2 mm, 6 mm], [6.6 mm, 6.8 mm, 6.4 mm], [4.8 mm, 5.2 mm, 5 mm], [4.2 mm, 4.6 mm, 5 mm], [4.6 mm, 5 mm, 4 mm]], blend: 0.8 mm),
    limb([[1.7 mm, -2.8 mm, 92.6 mm], [1.4 mm, -3.7 mm, 87 mm], [1.3 mm, -3.6 mm, 81.4 mm]], d: [3.6 mm, 2.5 mm, 2.4 mm], pair: true, blend: 0.6 mm),
    ball([1.4 mm, -4.6 mm, 81 mm], d: [2.7 mm, 3.4 mm, 1.8 mm], pair: true, blend: 0.4 mm),
    limb([[3.2 mm, 2.8 mm, 85.4 mm], [3.9 mm, -0.2 mm, 84.2 mm], [3.8 mm, 0.8 mm, 81.6 mm]], d: [4.8 mm, 4.4 mm, 2.6 mm], pair: true, blend: 0.8 mm),
    ball([3.9 mm, -2.4 mm, 81 mm], d: [2.4 mm, 4.2 mm, 1.8 mm], pair: true, blend: 0.4 mm),
    ball([0, -1.4 mm, 104.6 mm], d: [5.8 mm, 6 mm, 5 mm], blend: 0.6 mm),
    slab(rect(5 mm, 4.6 mm, corner: 1.2 mm), 2.4 mm, on: xy, round: 0.8 mm, at: [0, -4.6 mm, 104.9 mm], blend: 0.5 mm),
    slab(rect(4.2 mm, 4.4 mm, corner: 1.2 mm), 1.9 mm, on: xy, round: 0.7 mm, at: [0, -4 mm, 100.7 mm], blend: 0.4 mm),
    ball([0, -6.4 mm, 105.5 mm], d: [2.6 mm, 1.6 mm, 1.6 mm], blend: 0.2 mm),
    limb([[2.1 mm, -0.2 mm, 106 mm], [2.5 mm, 1.2 mm, 106.7 mm], [2.5 mm, 2.3 mm, 106.7 mm]], d: [2.2 mm, 1.9 mm, 1.1 mm], pair: true, blend: 0.25 mm),
    ball([1.5 mm, -2.8 mm, 106.3 mm], d: [1.6 mm, 1.6 mm, 1.2 mm], pair: true, blend: 0.25 mm),
    limb([[0, 4.8 mm, 82 mm], [2 mm, 5.2 mm, 86 mm], [0.4 mm, 4.4 mm, 90 mm]], d: [2 mm, 1.8 mm, 1.6 mm], blend: 0.4 mm)
  ], blend: 1.2 mm, detail: 0.3 mm)
"""
LSTANG="""  // Doorgang voor de messing stang van 2 mm, tussen de kaken
  sketch stang_plan on yz { p = circle(d: 2.3 mm, center: [-4 mm, 102.6 mm]) }
  bekgat = cut(stang_plan)
"""
LVOET="""  // Vlakke onderkant op het kapiteel
  onderkant = cut(below: xy(79 mm))
"""
part('leeuw','Leeuw met stang in de bek',LEEUW+LSTANG+LVOET+O,GOUD,4,60,'zuil')
# de twee leeuwen naast de hoek krijgen er een schuine sleuf bij voor het korte hoekstuk
for nm,a in(('leeuw_hoek_voor',129.68),('leeuw_hoek_links',39.68)):
    c,s_=math.cos(math.radians(a)),math.sin(math.radians(a))
    part(nm,'Leeuw naast de hoek, met gat voor het hoekstangetje',LEEUW+LSTANG+f"""  sketch hoekgleuf on xy(103.75 mm) {{ p = rect(10 mm, 2.3 mm, center: [{round(5*c,2)} mm, {round(-4+5*s_,2)} mm], turn: {a} deg) }}
  hoekgat = cut(hoekgleuf, depth: 2.3 mm)
"""+LVOET+O,GOUD,4,60,'zuil')
part('stang','Balustradestang, messing 2 mm',"""
  param lengte = 242 mm in 200..300 mm "Lengte"
  sketch plan on yz { p = circle(d: 2 mm) }
  stang = extrude(plan, lengte, both: true)
"""+O,"#c9a24a")
s=open(D+'stang.part.txt',encoding='utf8').read()
s=s.replace('material "PETG"','material "360 brass"').replace('made by print(walls: 3, infill: 20)','bought\n  designation "Messing rondstaf 2 mm x {lengte:mm}, op maat gezaagd"')
open(D+'stang.part.txt','w',encoding='utf8').write(s)
s=s.replace('Balustradestang, messing 2 mm','Hoekstangetje, messing 2 mm').replace('lengte = 242 mm in 200..300 mm','lengte = 25.4 mm in 20..30 mm')
open(D+'stang_hoek.part.txt','w',encoding='utf8').write(s)
