# Figuren en versieringen; wordt aangeroepen door deel2_opbouw.py
NL=json.load(open(HIER+'nederlandse-leeuw.json'))
def klikrug(n,z):   # liggend klikgat in de rug (y=0), as langs y
    return f'''  // Liggend klikgat in de rug
  sketch {n}_vorm on xz(10.5 mm) {{ c = circle(d: 5.3 mm, center: [0, {z} mm]) }}
  {n} = cut({n}_vorm, depth: 10.5 mm)
  sketch {n}_groef_vorm on xz(8.4 mm) {{ c = circle(d: 5.9 mm, center: [0, {z} mm]) }}
  {n}_groef = cut({n}_groef_vorm, depth: 2 mm)
'''
def lm(pts,d,extra=''):
    P='['+', '.join('['+', '.join(f'{c} mm' for c in p)+']' for p in pts)+']'
    f=lambda q:'['+', '.join(f'{c} mm' for c in q)+']' if isinstance(q,(tuple,list)) else f'{q} mm'
    return f'    limb({P}, d: ['+', '.join(f(q) for q in d)+f']{extra})'
def bl_(c,d,extra=''):
    dd='['+', '.join(f'{q} mm' for q in d)+']' if isinstance(d,(tuple,list)) else f'{d} mm'
    return f'    ball([{c[0]} mm, {c[1]} mm, {c[2]} mm], d: {dd}{extra})'
def rs(c,d,by,rough,extra='',pair=''):
    return bl_(c,d,pair+extra)+',\n    raise('+bl_(c,[q+1 for q in d],pair).strip()+f', by: {by} mm, rough: {rough} mm{extra})'
def beeld(items,blend,det): return '  figuur = sculpt([\n'+',\n'.join(items)+f'\n  ], blend: {blend} mm, detail: {det} mm)\n'
def el(a,b,t,cx=0,cy=0): t=math.radians(t);return (round(cx+a*math.cos(t),2),round(cy+b*math.sin(t),2))
P_=', pair: true';b_=lambda v:f', blend: {v} mm'
SH=[(-14,37),(14,37),(14,19),(12.8,14.5),(9.5,11),(5,9),(0,7),(-5,9),(-9.5,11),(-12.8,14.5),(-14,19)]
FI=[(round(x*.915,2),round(23+(z-23)*.915,2)) for x,z in SH]
SCH=f'polygon({pl(SH)})';VELD=f'polygon({pl(FI)})'
CR=[(-10,37),(10,37),(11,41),(14.2,45),(14,48.5),(10.5,51.5),(5,53),(1.6,53.6),(1.6,55),(2.6,55),(2.6,56.8),(1.2,56.8),(1.2,58),(-1.2,58),(-1.2,56.8),(-2.6,56.8),(-2.6,55),(-1.6,55),(-1.6,53.6),(-5,53),(-10.5,51.5),(-14,48.5),(-14.2,45),(-11,41)]
KAP=[(1.4,42),(8.8,42),(12,45.4),(11.8,47.8),(9.4,49.8),(5,51.2),(1.4,51.6)]
KAPL=[(-x,z) for x,z in KAP][::-1]
KRUIS=[(-1.3,52),(1.3,52),(1.3,53.4),(2.9,53.4),(2.9,55.4),(1.5,55.4),(1.5,56.6),(-1.5,56.6),(-1.5,55.4),(-2.9,55.4),(-2.9,53.4),(-1.3,53.4)]
CR=[q for q in CR if q[1]<=53]
CR=[(x,round(37+(z-37)*.952,2)) for x,z in CR];KAP=[(x,round(37+(z-37)*.952,2)) for x,z in KAP];KAPL=[(x,round(37+(z-37)*.952,2)) for x,z in KAPL]
def lijf(kroon,sculpt,plint=52):
    return f'''  sketch voet_plan on xy {{ p = rect({plint} mm, 12 mm, center: [0, -7 mm], corner: 1 mm) }}
  voet = extrude(voet_plan, 6.4 mm)
  // Het schild met een dikke rug, die op de wapenkern klikt
  sketch schild_plan on xz(6 mm) {{ s = {SCH} }}
  schild = extrude(schild_plan, 5.6 mm)
  sketch rug_plan on xz {{ r = rect(14 mm, 29 mm, center: [0, 14.6 mm]) }}
  rug = extrude(rug_plan, 7 mm)
{kroon}{sculpt}'''
KROON=f'''  sketch kroon_plan on xz(6 mm) {{ k = polygon({pl([(x,z-(.2 if z==37 else 0)) for x,z in CR])}) }}
  kroon = extrude(kroon_plan, 4.8 mm)
  sketch kroonband on xz(10.7 mm) {{
    kroonrand = polygon({pl(CR)})
    kap = polygon({pl(KAP)}) + polygon({pl(KAPL)})
    k = kroonrand - kap
  }}
  kroonlijst = extrude(kroonband, 0.9 mm)
  // Het kruis staat voor de schaal van het reservoir langs, zoals op de foto
  sketch kruis_plan on xz(9.4 mm) {{ k = polygon({pl([(x,round(z-1.6,2)) for x,z in KRUIS])}) }}
  kruis = extrude(kruis_plan, 3 mm)
'''
SH_=[(-12,37),(12,37),(12.2,28),(12.7,22),(14.4,16.6),(17.6,11),(18.4,9),(11,7.7),(0,7),(-11,7.7),(-18.4,9),(-17.6,11),(-14.4,16.6),(-12.7,22),(-12.2,28)]
FI_=[(round(x*.925,2),round(22.4+(z-22.4)*.925,2)) for x,z in SH_]
SCH_NL=f'polygon({pl(SH_)})';VELD_NL=f'polygon({pl(FI_)})'
CR_=[(-11,37),(11,37),(11.4,40.6),(13.6,42.4),(16.6,45.4),(16.6,48),(13,50.6),(7,52.3),(1.8,52.8),(-1.8,52.8),(-7,52.3),(-13,50.6),(-16.6,48),(-16.6,45.4),(-13.6,42.4),(-11.4,40.6)]
KP_=[(1.6,42.2),(6.2,42.2),(8.2,45.6),(7.4,49.4),(4,51),(1.6,51.3)];KQ_=[(8.2,42.2),(10.8,42.4),(14.4,45.8),(14.2,47.6),(10,49.8)]
def _sp(L):return [(-x,z) for x,z in L][::-1]
KAPS=' + '.join(f'polygon({pl(L)})' for L in(KP_,_sp(KP_),KQ_,_sp(KQ_)))
_kr=[bl_((sg*x,-12.25,z),1.7,b_(.15)) for sg in(1,-1) for x,z in((7.4,44),(9.1,46),(7.9,49.3),(4.6,51.1),(12,43.2),(15.4,45.6),(15.4,47.9),(11.2,50),(7.2,51.6))]+[bl_((x,-12.25,z),1.7,b_(.15)) for x,z in((0,43),(0,45),(0,47),(0,49),(0,51))]+[bl_((x,-11.6,41.2),(2.6,2,2.4),b_(.15)) for x in(-10,-5,0,5,10)]
KROON_NL=f"""  sketch kroon_plan on xz(6 mm) {{ k = polygon({pl([(x,z-(.2 if z==37 else 0)) for x,z in CR_])}) }}
  kroon = extrude(kroon_plan, 4.8 mm)
  sketch kroonband on xz(10.7 mm) {{
    kroonrand = polygon({pl(CR_)})
    kap = {KAPS}
    k = kroonrand - kap
  }}
  kroonlijst = extrude(kroonband, 0.9 mm)
  // Bol en kruis voor de schaal van het reservoir langs
  sketch kruis_plan on xz(10.6 mm) {{ k = polygon([[-1 mm, 52 mm], [1 mm, 52 mm], [1 mm, 54.8 mm], [2.4 mm, 54.8 mm], [2.4 mm, 56.2 mm], [-2.4 mm, 56.2 mm], [-2.4 mm, 54.8 mm], [-1 mm, 54.8 mm]]) + circle(d: 4 mm, center: [0, 53.2 mm]) }}
  kruis = extrude(kruis_plan, 3 mm)
"""+beeld(_kr,.15,.3).replace('figuur','parels')
def _lm(L,d,e=''):return lm(L,d,e)
_ho=[]
for sg in(1,-1):
    X=lambda x:round(sg*x,2)
    _ho+=[_lm([(X(24.6),-6.4,8.4),(X(23.2),-7,19),(X(20.4),-8,31)],[(9.4,8.4,8),(8,7.8,9),(9.6,8.4,8)]),
     rs((X(20.8),-8.4,36),(12.4,11.2,13.6),1,2,b_(.6)),rs((X(21.4),-8.4,28.4),(11.4,10.6,10.6),1,2,b_(.6)),rs((X(21.8),-9,23.4),(8.4,8,7),.9,1.9,b_(.6)),bl_((X(24.6),-11,25.8),(3.4,3.4,3.4),b_(.4)),
     bl_((X(20.4),-12,39.2),(6.6,6.4,6.6),b_(.6)),bl_((X(20.4),-15.2,38),(4.2,3.8,3.6),b_(.6)),bl_((X(20.4),-16.8,38.8),(1.8,1.2,1.2),b_(.2)),
     bl_((X(18.9),-14.6,40.6),(1.5,1.3,1.2),b_(.2)),bl_((X(21.9),-14.6,40.6),(1.5,1.3,1.2),b_(.2)),
     _lm([(X(19.6),-11,30),(X(18.4),-13.4,27),(X(14.4),-13,25.6)],[4.4,3.6,3.4],b_(.7)),
     *[bl_((X(12.6),-13.2,24.6+1.3*k),(3,2,1.5),b_(.15)) for k in(-1,0,1)],
     _lm([(X(18.6),-10,34),(X(14.6),-12.6,35.6)],[4,3.2],b_(.7)),*[bl_((X(12.8),-13,34.6+1.2*k),(2.8,2,1.4),b_(.15)) for k in(-1,0,1)],
     _lm([(X(25),-7,12.4),(X(28.2),-10,11),(X(25.6),-10.4,6.4)],[7.4,6,3.8],b_(.8)),bl_((X(24.6),-12.4,5.6),(4.2,5,2.6),b_(.4)),_lm([(X(23),-7,11.4),(X(21.8),-10,9),(X(22.6),-10.8,6)],[5.4,4,2.6],b_(.6)),
     _lm([(X(27),-4,8),(X(30.4),-5,13),(X(29.4),-5.6,21),(X(26),-6.4,27)],[2.8,2.6,2.6,3],b_(.6)),
     bl_((X(20.4),-10,42.6),(8,8,2.2),b_(.2)),*[bl_((round(X(20.4)+3.4*math.cos(math.radians(t)),2),round(-10+3.4*math.sin(math.radians(t)),2),44.6),(1.9,1.9,2.6),b_(.3)) for t in range(0,360,60)],bl_((X(20.4),-10,44),(6,6,2.6),b_(.3))]
# het lint krult naar beide kanten los weg
_li=[lm([(sg*x,y,z) for x,y,z in L],d,b_(.3)) for sg in(1,-1) for L,d in(([(24,-12,4.4),(27,-13,2.6),(29.4,-12,2),(31,-10.4,3)],[(3,2.4,5),(3,2.2,4.4),(3,2.2,3.6),(2.4,2.4,4)]),([(31,-10.4,3),(30,-8.6,4.6),(28.6,-8.6,3.6)],[(2.4,2.4,4),(2.6,2,3.6),(2.4,2,3)]))]
HOUD_NL='  // Twee gekroonde leeuwen met dichte manen houden het schild vast\n'+beeld(_ho,1.2,.4).replace('figuur','schildhouders')+beeld(_li,.3,.35).replace('figuur','lint')
gaten=''.join(f'\n    g{i} = polygon({pl(g)})' for i,g in enumerate(NL['gaten']))
minus=''.join(f' - g{i}' for i in range(len(NL['gaten'])))
BL='repeat(rect(1.5 mm, 1.9 mm), at: '+pl([(-10.4,34.6),(-2.7,32.6),(10,33.4),(4.2,23.4),(10.6,17.6),(-10.6,16.4),(2.9,13.2),(-5.6,19.6)])+')'
LEEUW2=f'''  // De leeuw is nagetekend van de presentatietekening; zijn zwaard is weggelaten
  sketch leeuw_plan on xz(11.5 mm) {{
    leeuw = polygon({pl(NL['leeuw'])}){gaten}
    l = leeuw{minus}
  }}
  leeuw_vlak = extrude(leeuw_plan, 1.5 mm)
  sketch blok_plan on xz(11.5 mm) {{ b = {BL} }}
  blokjes = extrude(blok_plan, 1.1 mm)
'''
HOUD='''  // Twee gekroonde leeuwen houden het schild vast
  schildhouders = sculpt([
    limb([[19.5 mm, -6.5 mm, 9 mm], [19.5 mm, -7 mm, 20 mm], [17.8 mm, -8 mm, 32 mm]], d: [[10 mm, 9 mm, 9 mm], [8 mm, 8 mm, 8 mm], [9 mm, 8 mm, 8 mm]], pair: true),
    ball([19 mm, -8 mm, 36.5 mm], d: [12 mm, 10.5 mm, 14.5 mm], pair: true, blend: 1 mm),
    raise(ball([19 mm, -8 mm, 36.5 mm], d: [13.5 mm, 12 mm, 16 mm], pair: true), by: 0.5 mm, rough: 1.8 mm, blend: 1 mm),
    ball([18.8 mm, -11 mm, 40.5 mm], d: [7.5 mm, 7.5 mm, 7.5 mm], pair: true, blend: 0.8 mm),
    ball([19.3 mm, -14.6 mm, 39.2 mm], d: [4.4 mm, 4.4 mm, 4 mm], pair: true, blend: 0.8 mm),
    limb([[18.5 mm, -10 mm, 30 mm], [18 mm, -13 mm, 24 mm], [15.6 mm, -11.4 mm, 20 mm]], d: [4.4 mm, 3.6 mm, 3.4 mm], pair: true, blend: 1 mm),
    limb([[20 mm, -7 mm, 12 mm], [23 mm, -10.5 mm, 10 mm], [21.5 mm, -9.5 mm, 5.5 mm]], d: [7 mm, 5.6 mm, 3.8 mm], pair: true, blend: 1 mm),
    limb([[22 mm, -4 mm, 8 mm], [27 mm, -5 mm, 11 mm], [27 mm, -5.5 mm, 20 mm], [22.4 mm, -6.5 mm, 26 mm]], d: 2.6 mm, pair: true, blend: 0.8 mm),
    slab(circle(d: 6.6 mm), 2 mm, on: xy, round: 0.4 mm, at: [18.8 mm, -9.8 mm, 44.2 mm], pair: true, blend: 0.3 mm),
    ball([18.8 mm, -9.8 mm, 46 mm], d: [7.4 mm, 7.4 mm, 3.6 mm], pair: true, blend: 0.3 mm),
    ball([18.8 mm, -9.8 mm, 48.2 mm], d: 1.8 mm, pair: true, blend: 0.4 mm)
  ], blend: 1.6 mm, detail: 0.5 mm)
'''
KRUL='''  // Gebogen steunen naast het schild, zoals rechts op de foto te zien is
  krullen = sculpt([
    limb([[25 mm, -9 mm, 5 mm], [20 mm, -8 mm, 14 mm], [17.5 mm, -7 mm, 26 mm], [19 mm, -7 mm, 38 mm], [15 mm, -7 mm, 43 mm], [10 mm, -7 mm, 38 mm]], d: [5 mm, 4.4 mm, 4 mm, 4 mm, 4 mm, 4 mm], pair: true),
    limb([[17.5 mm, -7 mm, 24 mm], [12 mm, -7 mm, 24 mm]], d: 4 mm, pair: true),
    limb([[21 mm, -8 mm, 12 mm], [12.5 mm, -7 mm, 12.5 mm]], d: 4 mm, pair: true)
  ], blend: 1 mm, detail: 0.5 mm)
'''
def lang(z):return klikrug('klikgat',z)
_s,SCH=SCH,SCH_NL
part('wapen_nl_goud','Wapen van Nederland',lijf(KROON_NL,LEEUW2+HOUD_NL,54)+lang(20)+O+bed('voet.bottom'),GOUD,4,40,'wapen_nl')
SCH=_s
part('wapen_nl_blauw','Wapen van Nederland, veld',f'''  sketch veld_plan on xz(11.6 mm) {{
    veld = {VELD_NL}
    leeuw = polygon({pl(NL['leeuw'])}){gaten}
    l = leeuw{minus}
    blokjes = {BL}
    v = veld - l - blokjes
  }}
  veldlaag = extrude(veld_plan, 0.8 mm)
'''+O,BLAUW,4,40,'wapen_nl')
part('wapen_nl_rood','Wapen van Nederland, kroon en spreuk',f'''  sketch kap_plan on xz(10.8 mm) {{ k = {KAPS} }}
  kappen = extrude(kap_plan, 0.5 mm)
  sketch spreuk_plan on xz(13 mm) {{ t = text("JE MAINTIENDRAI", height: 3.4 mm, font: serif, at: [0, 1.7 mm], align: center) }}
  spreuk = extrude(spreuk_plan, 0.7 mm)
'''+O,ROOD,4,40,'wapen_nl')
top=FI[0][1];w=FI[1][0]
# Verenigde Staten: adelaar met borstschild, naar het grootzegel. Pijlen, wolk en sterren zijn weggelaten.
FS=[(round(x*.75,2),round(24+(z-22)*.75,2)) for x,z in SH];FV=[(round(x*.9,2),round(24+(z-24)*.9,2)) for x,z in FS]
VSV=f'polygon({pl(FV)})';w=FV[1][0];top=FV[0][1]
ad=[lm([(5,-8.6,31),(11,-9,40),(18,-8.6,46),(24.5,-8,48)],[(6,4.4,6),(5,4,5),3.6,2.2],P_)]
for (x0,z0),(x1,z1) in (((21.5,47),(27,43)),((18.5,46),(26.6,38)),((15.5,44),(25,33.4)),((13,42),(22.6,29.4)),((11,39.6),(19.6,26.2)),((9,36.6),(16.2,24))):
    ad.append(lm([(x0,-8.4,z0),(round((x0+x1)/2,2),-8.8,round((z0+z1)/2-.4,2)),(x1,-8.4,z1)],[3.4,3.6,2],P_+b_(.25)))
ad+=[lm([(0,-8,33),(0,-9.6,40)],[(9,6,6),(6.4,6,6)],b_(1)),
 bl_((-.2,-10.2,42),(6.6,6.6,6.2),b_(.8)),
 lm([(-2.4,-11,42.2),(-5.2,-11.4,41.4),(-5.8,-11.4,40)],[(3,2.6,2.6),(2.2,2,2),1.2],b_(.3)),
 bl_((-1.6,-13.2,43),(1.2,1,1),b_(.2)),
 lm([(5.6,-8.6,17),(11,-9.4,12.6)],[4.6,3],P_+b_(.6)),
 lm([(10.6,-9.4,12.8),(13,-11,10.4)],[2.4,1.8],P_+b_(.3)),lm([(10.6,-9.4,12.8),(14.6,-9.8,11.6)],[2.4,1.8],P_+b_(.3)),lm([(10.6,-9.4,12.8),(11,-11,9.6)],[2.4,1.8],P_+b_(.3)),
 lm([(-9.4,-10.6,9.6),(-14,-10.6,13),(-19.4,-10,20.4)],[1.8,1.8,1.4],b_(.3))]
for x,z,dx,dz in((-14.6,14,-3.6,.2),(-15.2,14.6,.4,3.4),(-16.8,16.8,-3.6,.6),(-17,17,.6,3.6),(-18.4,19,-3.4,1.4),(-18.8,19.6,.2,3.8)):
    ad.append(lm([(x,-10.6,z),(round(x+dx*.55,2),-10.8,round(z+dz*.55,2)),(round(x+dx,2),-10.4,round(z+dz,2))],[1.2,2.2,1],b_(.2)))
for q in(-6,-3,0,3,6):ad.append(lm([(round(q*.45,2),-8.6,14),(round(q*.8,2),-9.4,9.5),(q,-9.4,6.2)],[2.8,3,2.4],b_(.25)))
def lijf_vs():
    return f'''  sketch voet_plan on xy {{ p = rect(52 mm, 12 mm, center: [0, -7 mm], corner: 1 mm) }}
  voet = extrude(voet_plan, 6.4 mm)
  sketch rug_plan on xz {{ r = rect(15 mm, 34 mm, center: [0, 17.2 mm]) }}
  rug = extrude(rug_plan, 8 mm)
{KRUL}  // Adelaar met gespreide vleugels en olijftak
'''+beeld(ad,.7,.35).replace('figuur','adelaar')+f'''  sketch schild_plan on xz(6 mm) {{ s = polygon({pl(FS)}) }}
  schild = extrude(schild_plan, 5.6 mm)
'''
part('wapen_vs_goud','Wapen van de Verenigde Staten',lijf_vs()+lang(20)+O+bed('voet.bottom'),GOUD,4,60,'wapen_vs')
S=2*w/13
rood=' + '.join(f'rect({round(S,3)} mm, 40 mm, center: [{round(-w+S*(i+.5),3)} mm, 20 mm])' for i in range(1,13,2))
CHF=f'rect(40 mm, 20 mm, center: [0, {round(top-6+10,2)} mm])'
SPR='''  sketch spreuk_plan on xz(13 mm) { t = text("E PLURIBUS UNUM", height: 3.2 mm, font: bold, at: [0, 1.7 mm], align: center) }
  spreuk = extrude(spreuk_plan, 0.7 mm)
'''
for k,nm,kl,uit in(('blauw','schildhoofd',BLAUW,'veld & hoofd'),('creme','witte banen',CREME,'veld - banen - hoofd'),('rood','rode banen en spreuk',ROOD,'(veld & banen) - hoofd')):
    bn='' if k=='blauw' else f'    banen = {rood}\n'
    part('wapen_vs_'+k,'Wapen van de Verenigde Staten, '+nm,f'''  sketch p on xz(11.6 mm) {{
    veld = {VSV}
{bn}    hoofd = {CHF}
    v = {uit}
  }}
  laag = extrude(p, 0.8 mm)
'''+(SPR if k=='rood' else '')+O,kl,4,40,'wapen_vs')
# Keulen: kronen en vlammen overgetrokken van de afbeelding die de opdrachtgever gaf
ks=.1186
KX=lambda x,y:(round((x-134)*ks,2),round(40.4-(y-25)*ks,2))
KSH=[KX(*q) for q in((16,25),(252,25),(252,190),(249,215),(241,240),(226,265),(205,286),(178,301),(150,308),(134,309),(118,308),(90,301),(63,286),(42,265),(27,240),(19,215),(16,190))]
KVE=[(round(x*.93,2),round(23.55+(z-23.55)*.945,2)) for x,z in KSH]
VELD=f'polygon({pl(KVE)})';CHF=f'rect(40 mm, 20 mm, center: [0, {round(KX(0,125)[1]+10,2)} mm])'
kr=[(-23.5,29),(23.5,29),(24.5,12),(27,-13),(22.5,-9),(21.5,-1),(15.5,-2),(15.5,3),(20,5),(17,13),(13,14.5),(8,12),(5.5,5),(10.5,3),(10.5,-2),(4,-5),(4.6,-10),(0,-16),(-4.6,-10),(-4,-5),(-10.5,-2),(-10.5,3),(-5.5,5),(-8,12),(-13,14.5),(-17,13),(-20,5),(-15.5,3),(-15.5,-2),(-21.5,-1),(-22.5,-9),(-27,-13),(-24.5,12)]
kr=[(round(x*ks,2),round(-y*ks,2)) for x,y in kr]
KRN='repeat(polygon('+pl(kr)+'), at: '+pl([KX(x,79) for x in(64,134,204)])+')'
tail=[(3.6,-22.5),(1.4,-16),(3.4,-11),(7.8,-4.5),(9,2),(7.6,8),(4,11.8),(0,13),(-4.4,11.8),(-8,8),(-9,2.6),(-7.4,-2),(-3.4,-6),(-5,-10.5),(-4.2,-15.5),(-1,-19.6)]
tail=[(round(x*ks*1.08,2),round(-y*ks*1.08,2)) for x,y in tail]
TT='repeat(polygon('+pl(tail)+'), at: '+pl([KX(x,y) for x,y in [(x,172) for x in(52,93,134,175,216)]+[(x,221) for x in(73,114,155,196)]+[(97,270),(171,270)]])+')'
# strook, staande knop en bladwerk om het schild van Keulen (stereofoto; geen helm te zien)
_dk=[lm([(-14,-9.4,42.6),(14,-9.4,42.6)],[(2,3,2.8)]*2,b_(.2)),lm([(0,-8.6,43),(0,-9.4,47),(0,-9.2,51.4),(0,-9.4,54.4)],[4.4,(5,3.6,5),(3.4,3,4),1.6],b_(.5)),lm([(-2.4,-9.4,45),(-3.6,-10,49.6),(-5.2,-10,51)],[1.8,2.2,1.2],P_.replace('pair: true','pair: true')+b_(.3))]
for sg in(1,-1):
    for L,d in(([(3,-7.6,46),(8,-8.4,49),(13,-8.8,48.6),(16,-8.8,45.4),(14.4,-9.6,43.4)],[4,3.4,3,2.6,2]),([(3.4,-7.4,43.6),(9,-8.2,43.6),(14,-8.4,41),(18.4,-8.6,40),(20,-9.4,43)],[4,3.4,3,2.6,1.9]),([(12,-7.8,42),(17,-8,37.4),(18,-8.2,32),(21,-8.8,30)],[3.4,3,2.6,1.9]),([(16,-7.4,34),(16.8,-7.8,28),(19.4,-8.4,25)],[2.8,2.6,1.8]),([(6,-8,47.6),(7,-9.4,51.4),(10,-9.6,52)],[2.6,2.2,1.6])):
        _dk.append(lm([(sg*x,y,z) for x,y,z in L],d,b_(.5)))
HELM=beeld(_dk,.5,.35).replace('figuur','helm')
_s=SCH;SCH=f'polygon({pl(KSH)})'
part('wapen_keulen_goud','Wapen van Keulen',lijf('',KRUL+f'''  sketch kronen_plan on xz(11.5 mm) {{ k = {KRN} }}
  kronen = extrude(kronen_plan, 1.4 mm)
'''+HELM)+lang(20)+O+bed('voet.bottom'),GOUD,4,40,'wapen_keulen')
SCH=_s
part('wapen_keulen_rood','Wapen van Keulen, schildhoofd',f'''  sketch p on xz(11.6 mm) {{
    veld = {VELD}
    hoofd = {CHF}
    kronen = {KRN}
    v = (veld & hoofd) - kronen
  }}
  laag = extrude(p, 0.8 mm)
'''+O,ROOD,4,40,'wapen_keulen')
part('wapen_keulen_creme','Wapen van Keulen, veld',f'''  sketch p on xz(11.6 mm) {{
    veld = {VELD}
    hoofd = {CHF}
    vlammen = {TT}
    v = veld - hoofd - vlammen
  }}
  laag = extrude(p, 0.8 mm)
'''+O,CREME,4,40,'wapen_keulen')
part('wapen_keulen_zwart','Wapen van Keulen, elf vlammen',f'''  sketch p on xz(11.6 mm) {{ v = {TT} }}
  laag = extrude(p, 0.8 mm)
'''+O,ZWART,4,40,'wapen_keulen')
# --- figuren
def hoofd(c,pitch,yaw=0,roll=0):
    """assenstelsel van een hoofd: H(rechts,voor,op); pitch = graden omlaag, yaw = draai naar +x, roll = scheef"""
    p,y,r=(math.radians(q) for q in(pitch,yaw,roll))
    F_=(math.sin(y)*math.cos(p),-math.cos(y)*math.cos(p),-math.sin(p));R=(math.cos(y),math.sin(y),0)
    U=(R[1]*F_[2]-R[2]*F_[1],R[2]*F_[0]-R[0]*F_[2],R[0]*F_[1]-R[1]*F_[0])
    if U[2]<0:U=tuple(-q for q in U)
    A=tuple(math.cos(r)*a+math.sin(r)*b for a,b in zip(R,U));B=tuple(-math.sin(r)*a+math.cos(r)*b for a,b in zip(R,U))
    return lambda x,f,u:tuple(round(c[n]+x*A[n]+f*F_[n]+u*B[n],2) for n in range(3))
def ridder(soort,lean,zij,tw,kop,stand,arms,stap,zw=None):
    """Slanke ridder naar foto 3. lean = voorover, zij = opzij hellend, tw = draai van het bovenlijf, kop = (opzij, voor, hoogte)
    van het hoofd, stand = (voorover, draai, scheef), arms = per kant elleboog en hand, stap = per been (opzij, knie, voet, teen opzij)"""
    t=math.radians(tw)
    def T(x,y,z):
        q=max(0,min(1.25,(z-40)/17));a=t*min(q,1);y=y-lean*q**1.15
        return (round(x*math.cos(a)-y*math.sin(a)+zij*q,2),round(x*math.sin(a)+y*math.cos(a),2),round(z,2))
    r=[]
    for sg,(px,ky,fy,uit) in((1,stap[0]),(-1,stap[1])):   # lange, slanke benen met puntschoenen
        x=sg*px;an=(x,fy,3.4);v=lambda s,z,u=uit,x=x,fy=fy:(round(x+u*s/7.5,2),round(fy-s*math.sqrt(max(.1,1-(u/7.5)**2)),2),z)
        r+=[lm([(sg*2.8,ky,21),(round((x+sg*2.8)/2,2),ky,14.5),(x,round((ky+fy)/2+.9,2),10.4),(x,fy+.3,5.6),an],[5,4.5,(4,4.4,5),2.9,2.7],b_(.6)),
            lm([v(-1.2,1.5),v(1.2,2),v(3.6,1.5),v(7.2,.9)],[(2.8,2.8,2.6),(3,3,3),(2.9,2.9,2),(1.1,1.1,1.1)],b_(.5))]
    # rok: vanaf een lage gordel, recht naar beneden, met diepe smalle plooien
    ym=.2
    r.append(lm([(0,ym,16.8),(0,ym,27),(0,0,38.6)],[(13,10,3),(11.8,9,10),(11.4,8.6,5)],b_(.4)))
    import random;R_=random.Random({'links':3,'midden':8,'rechts':5}.get(soort,11));a_=-100
    while a_<255:   # plooien van ongelijke breedte en diepte, de zoom valt niet recht
        w=R_.choice((1.5,1.9,2.4,3,3.5));u=R_.uniform(-.5,.75);sw=R_.uniform(-4,4);stp=math.degrees((w+R_.choice((.25,.55,.9)))/7.9);m=a_+stp/2
        r.append(lm([(*el(7.9+u,6.5+u,m+sw,0,ym),round(15.2+R_.uniform(-.2,.6),2)),(*el(7+u*.7,5.6+u*.7,m+sw*.4,0,ym),26),(*el(5.8,4.4,m,0,0),37.2)],[(w,w,1.8),(round(w*.75,2),round(w*.75,2),3),(1.1,1.1,2)],b_(.1)));a_+=stp
    r.append(lm([(*el(6.2,4.8,a_,0,0),38.9) for a_ in range(0,361,20)],[(1,1,2.8)]*19,b_(.15)))   # vlakke gordel op de heup
    # glad, strak bovenlijf met smalle taille en borst vooruit
    r+=[lm([T(0,0,39.5),T(0,-.1,43.4),T(0,-.7,48.6),T(0,-.3,53)],[(11,8.4,5),(10.2,7.8,7),(12.4,9.4,9),(12.6,9,8)],b_(1.2)),
        lm([T(-5.2,.2,55.4),T(0,.3,56.6),T(5.2,.2,55.4)],[(5.6,6.4,5.4),(7,7.6,6.4),(5.6,6.4,5.4)],b_(1.4)),
        # de gebogen rug is een geheel met de schouders en loopt rond op tot onder de schaal; dit draagt
        lm([T(0,.4,51),T(0,1.2,56),(round(zij*.6,2),2.6,60),(round(zij*.35,2),4.2,63.4),(round(zij*.2,2),4.6,67)],[(12.6,9,8),(13.4,9.4,7),(10.4,9,6),(7.6,8.2,5),(6.6,7.6,5)],b_(1.6))]
    # hemd: plooien die naar de gordel lopen, over de rug en onder de armen
    for x,x2,d in((-3.9,-2.7,1.3),(-1.9,-1.2,1.1),(.5,.2,1.2),(2.4,1.5,1.1),(4.2,2.9,1.3)):
        r.append(lm([T(x*1.05,-4.5+.07*x*x,51.5),T(x,-4.6+.1*x*x,46.8),T(x2*1.2,-4.1+.09*x2*x2,42.8),T(x2,-4.1+.09*x2*x2,40)],[.7,d,d,.8],b_(.35)))
    for x in(-3.6,-1.2,1.3,3.7):r.append(lm([T(x*1.15,4.5-.07*x*x,55),T(x,4.2-.07*x*x,49),T(x*.7,3.9-.07*x*x,41)],[1,1.5,1],b_(.4)))
    for x in(-2.6,0,2.6):r.append(lm([(round(zij*.35+x*.8,2),round(8.2-.2*x*x*.6,2),63),T(x*1.4,round(6-.1*x*x,2),57),T(x*1.2,round(4.9-.1*x*x,2),51)],[1,1.5,1.1],b_(.4)))
    for sg,(e0,h0) in((1,arms[0]),(-1,arms[1])):
        sh=T(sg*6.2,.2,55.2);e_=(sg*e0[0],e0[1],e0[2]);h_=(sg*h0[0],h0[1],h0[2]);m=tuple(round((a+b)/2,2) for a,b in zip(sh,e_))
        r+=[lm([sh,m,e_],[(5,5,4.8),4.2,3.3],b_(.8)),lm([e_,tuple(round(.55*a+.45*b,2) for a,b in zip(e_,h_)),h_],[3.2,3.1,2.4],b_(.35)),
            lm([tuple(round(.3*a+.7*b,2) for a,b in zip(e_,h_)),tuple(round(.2*a+.8*b,2) for a,b in zip(e_,h_))],[3,3],b_(.15)),   # manchet
            bl_((h_[0]-sg*.2,round(h_[1]-.4,2),round(h_[2]-1.2,2)),(2.4,3.4,3.2),b_(.4))]
        for k in range(4):   # vingers wijzen omlaag over de heup
            r.append(lm([(round(h_[0]-sg*.1,2),round(h_[1]-1.6+.95*k,2),round(h_[2]-2,2)),(round(h_[0]-sg*.5,2),round(h_[1]-1.9+1.05*k,2),round(h_[2]-3.9+.3*abs(k-1),2))],[1.4,1.15],b_(.18)))
    c=(kop[0],kop[1],kop[2]);H=hoofd(c,*stand);n0=T(0,-.2,56)
    r+=[lm([n0,H(0,-2,-1.6)],[(6.4,6,6),5],b_(.9)),   # nek
        bl_(H(0,-.3,1),(7,8,7.6),b_(.4)),lm([H(0,1,.4),H(0,1.4,-2.8)],[(6.2,5.6,6),(4,4,3.4)],b_(.6)),   # schedel, gezicht en kaak
        lm([H(-2.7,2.7,1),H(-1.2,3.7,1.7),H(0,3.8,1.3),H(1.2,3.7,1.7),H(2.7,2.7,1)],[.9,1.2,1,1.2,.9],b_(.3)),   # wenkbrauwen
        lm([H(0,3.9,1),H(0,4.7,-.4),H(0,4.4,-.8)],[1,1.5,1.5],b_(.3)),bl_(H(1.9,3,-.6),(2.2,1.9,1.9),b_(.4)),bl_(H(-1.9,3,-.6),(2.2,1.9,1.9),b_(.4)),
        bl_(H(0,3.3,-1.2),(3.6,2,2.6),b_(.5))]
    def snor(w):r.append(lm([H(-w,2.7,-2.5),H(-w*.5,3.9,-1.7),H(0,4.3,-1.5),H(w*.5,3.9,-1.7),H(w,2.7,-2.5)],[.9,1.4,1.3,1.4,.9],b_(.2)))
    def lok(L,d):r.append(lm([H(*q) for q in L],d,b_(.15)))
    if soort=='links':   # krullende voorlok, gladde muts, snor en puntbaard, kap als een schoudermantel om de nek
        r+=[bl_(H(0,-1.3,1.6),(8,8,8),b_(.3)),lm([H(4.1*math.cos(math.radians(q)),1+.8*math.sin(math.radians(q)),1.6+3.6*math.sin(math.radians(q))) for q in range(-20,201,22)],[1.8]*11,b_(.25))]
        for x,u,x2,u2 in((-3.8,1.4,-3,3.4),(-2.8,4.2,-1.4,3),(-1.2,5,.2,3.6),(.6,5.1,1.7,3.4),(2.2,4.4,3.3,2.8),(3.4,2.2,3.9,.6),(-.6,3,.8,2.6)):r.append(lm([H(x,2.4-.1*x*x,u),H((x+x2)/2+.4,3.7-.1*x*x,(u+u2)/2+.3),H(x2,3-.1*x2*x2,u2)],[1.4,2,1.3],b_(.2)))
        snor(2.6)
        for x in(-1.7,-.6,.6,1.7):lok([(x,2.6,-2.9),(x*.7,3,-4.4),(x*.15,2.9,-6.6)],[1.9,2,1.1])
        r+=[lm([H(3.9*math.sin(math.radians(q)),-2.6,-.6+3.9*math.cos(math.radians(q))) for q in range(90,271,30)],[2.6]*7,b_(.4)),
            lm([T(-6.4,1.2,56.6),T(-5.8,-3,54.6),T(-2.8,-5.2,52.6),T(0,-5.6,51.6),T(2.8,-5.2,52.6),T(5.8,-3,54.6),T(6.4,1.2,56.6)],[(3.2,3.4,5),(2.8,2.8,5.4),(2.8,2.2,5),(2.6,2,4),(2.8,2.2,5),(2.8,2.8,5.4),(3.2,3.4,5)],b_(.35)),
            lm([T(-6.8,-1.4,53),T(-4,-5,50.4),T(0,-6,49),T(4,-5,50.4),T(6.8,-1.4,53)],[1.2]*5,b_(.15))]
    elif soort=='midden':   # hoofd recht naar beneden in een nauwe kap, met een dikke opgerolde rand eromheen
        r+=[bl_(H(0,-.8,1.8),(8.2,8.6,8),b_(.35)),
            lm([H(4.9*math.sin(math.radians(q)),-1.6-.6*math.cos(math.radians(q)),.4+5.1*math.cos(math.radians(q))) for q in range(0,361,24)],[2.5]*16,b_(.18)),
            lm([H(4.6*math.sin(math.radians(q)),-3.6,.2+4.6*math.cos(math.radians(q))) for q in range(0,361,24)],[2.7]*16,b_(.5)),
            lm([T(-6,.2,56.6),T(-5,-4.2,54.4),T(0,-6,52.4),T(5,-4.2,54.4),T(6,.2,56.6)],[(3.4,3.4,4),(3.2,3,4),(3.2,2.8,4),(3.2,3,4),(3.4,3.4,4)],b_(.6)),
            lm([H(0,-3,3),T(0,1,57)],[(8,7,7),(10,7,7)],b_(1))]
        for x,u,x2,u2 in((-3.3,.6,-2.5,2.4),(-2.3,3.2,-1,2.6),(-.8,3.9,.6,3),(.9,4,1.9,2.8),(2.6,3,3.3,1),(-3.6,-1.4,-3.3,.2),(3.6,-1.4,3.3,.2)):r.append(lm([H(x,2.6-.12*x*x,u),H((x+x2)/2+.3,3.4-.12*x*x,(u+u2)/2),H(x2,2.9-.12*x2*x2,u2)],[1.3,1.7,1.2],b_(.25)))   # krullen langs het voorhoofd
        snor(2.2)
        for x in(-2,-.7,.7,2):lok([(x,2.6,-2.6),(x*.8,2.9,-3.8),(x*.4,2.6,-4.9)],[1.8,1.9,1.3])
    else:   # golvend haar, volle baard, brede jukbeenderen; halsdoek in plooien
        k=1 if soort=='rechts' else -1
        r+=[bl_(H(0,-1,1.6),(7.8,8,7.8),b_(.3)),bl_(H(2.3,2.7,-.3),(2.2,2,1.7),b_(.3)),bl_(H(-2.3,2.7,-.3),(2.2,2,1.7),b_(.3))]
        for i,q in enumerate(range(-150,151,25)):   # golvende lokken vanaf de scheiding
            s_,c_=math.sin(math.radians(q)),math.cos(math.radians(q));e=-1.2 if abs(q)>60 else 3.5
            lok([(k*.8+.5*s_,-.6+.5*c_,5.3),(3*s_,-.7+3*c_,4.6),(4.3*s_+(.5,-.4)[i%2]*c_,-.8+4.2*c_,2.9),(4.5*s_-(.5,-.4)[i%2]*c_,-.8+4.2*c_,e)],[1.2,1.7,1.7,1.2])
        snor(2.4)
        for x in(-3,-2.1,-1.1,0,1.1,2.1,3):lok([(x,3-.16*x*x,-1.9+.12*abs(x)),(x*.92,3.4-.14*x*x,-3.5),(x*(.6 if soort=='rechts' else .4),3-.1*x*x,-5.4+.3*abs(x))],[1.6,1.9,1.3])
        for f,z,d in((0,0,1.9),(1.1,-1.5,1.8),(2,-3,1.6)):r.append(lm([T(-4.4-.3*f,.6,57.6+z),T(-3.6,-3.2-.6*f,56.4+z),T(0,-4.8-.5*f,55.2+z),T(3.6,-3.2-.6*f,56.4+z),T(4.4+.3*f,.6,57.6+z)],[d]*5,b_(.2)))
        if soort=='rechts':r.append(lm([(*el(6.9,5.5,a_,0,0),35.2) for a_ in range(0,361,20)],[(1.2,1.2,2.8)]*19,b_(.12)))   # tweede, brede gordel
    if zw:   # klein stomp zwaardje, vast aan de rok
        p=lambda a_,z,u:tuple(round(v,2) for v in(*el(6+(38-z)*.095+u,4.6+(38-z)*.095+u,a_,0,0),z))
        r+=[lm([p(zw,35,1.4),p(zw-3,18.6,1.5)],[2,2],b_(.25)),lm([p(zw-14,33.4,1.4),p(zw+14,33.4,1.4)],[1.7,1.7],b_(.2)),lm([p(zw,35,1.4),p(zw+1,37.8,1.4)],[1.6,1.9],b_(.2))]
    return r
RID=[('ridder_links','Ridder links op de foto','links',8.6,0,4,(.2,-11,60.4),(46,0,6),(((11.2,2.6,52.4),(6.7,.6,43)),((10.8,1.2,50.6),(6.6,.2,42.4))),((3.2,1.4,3.4,2),(3,-1.4,.6,1.4)),20),
 ('ridder_midden','Ridder midden op de foto','midden',4.6,0,-2,(-2.4,-8.2,59.8),(48,-24,3),(((11.6,1.8,51.8),(6.8,.8,42.6)),((9.8,1.4,50),(6.4,.4,42.4))),((2.6,-.8,.2,.8),(3.6,1.2,3.4,2.6)),4),
 ('ridder_rechts','Ridder rechts op de foto','rechts',4.6,4,-8,(6.8,-8,59.2),(28,6,-10),(((10.6,2.6,51),(6.8,.8,42.8)),((11,1.6,52.4),(6.7,-.4,42.4))),((3.8,1,3,3),(2.4,-1,.4,.4))),
 ('ridder_achter','Ridder achter, niet op de foto','achter',5.6,-2,8,(-3.4,-8,61),(38,-16,8),(((11.2,2,51.6),(6.8,.6,42.8)),((11.2,2.4,52),(6.8,.8,42.6))),((3,-1.2,.4,1),(3.4,1.2,3.2,2.4)))]
for nm,ti,*a_ in RID:
    part(nm,ti,'  // De ridder draagt de schaal op zijn rug; '+('het zwaardje is een stompe, massieve vorm aan de rok' if len(a_)>8 else 'geen wapen')+'\n'+beeld(ridder(*a_),.5,.25)+'''  sketch voet_plan on xy { p = rect(13 mm, 15.4 mm, center: [0, 0], corner: 1 mm) }
  voet = extrude(voet_plan, 1.6 mm)
'''+'''  // De rug volgt de onderkant van de schaal, zodat de last er echt op rust
  sketch schaalvorm on xz(-33 mm) { p = polygon([[0 mm, 65 mm], [32.8 mm, 65 mm], [33.1 mm, 69.85 mm], [41 mm, 70.85 mm], [49 mm, 74.2 mm], [57 mm, 78 mm], [57 mm, 90 mm], [0 mm, 90 mm]]) }
  afsnijden = cut(schaalvorm, axis: y)
  sketch rugpen_plan on xy(62 mm) { p = circle(d: 4 mm, center: [0, 5 mm]) }
  rugpen = extrude(rugpen_plan, 5 mm)
'''+'''  sketch pen_plan on xy(-3 mm) { p = rect(6 mm, 6 mm) }
  pen = extrude(pen_plan, 3.2 mm)
'''+O+'  frame print_bed = place(pen.bottom, at: [0, 0])\n',GOUD,4,80)
# Losse sierdelen
def nek(z):  # straal van de holle hals van de kom
    P=[(23.03,13),(23.1,16),(24.2,19),(26.2,21.6)]
    for (r0,z0),(r1,z1) in zip(P,P[1:]):
        if z<=z1:return r0+(r1-r0)*(z-z0)/(z1-z0)
    return 26.2
def Q(b,mm,z,uit=.1):   # b = plaats rondom, mm = opzij, z = hoogte in een band van 14 tot 20,5 mm
    z=round(14.1+(z-14)*1.36,2);a=math.radians(b-90)+mm*1.16/23.6;r_=nek(z)+uit;return (round(r_*math.cos(a),2),round(r_*math.sin(a),2),z)
GR=360/128   # een mm langs de band in graden
def rank(b,sg=1):   # dunne gebogen ranken om elkaar heen (foto 3)
    v=[]
    for k,(u,h) in enumerate(((4.4,5.6),(3,4.2),(1.6,2.8))):
        v.append(lm([Q(b,sg*(-u*math.cos(t)),14.4+h*math.sin(t)) for t in(.05,.5,1,1.5,2,2.5)],[1.1,1.1,1.1,1.1,1,.9],b_(.15)))
    v+=[lm([Q(b,sg*4.4,16.4),Q(b,sg*5.6,17.4),Q(b,sg*5.4,19)],[1,1.7,.8],b_(.2)),bl_(Q(b,0,15.4),(1.6,1.5,1.6),b_(.15))]
    return v
def plant(b,h=1):   # waaier van stengels met spitse bladeren
    v=[]
    for m,t in((-4.6,18.6),(-2.6,19.8),(-.2,20.2),(2.2,19.6),(4.4,18.2)):
        v.append(lm([Q(b,m*.12,14.3),Q(b,m*.5,14.3+(t-14.3)*.5*h),Q(b,m*.86,14.3+(t-14.3)*.85*h),Q(b,m*1.1,14.3+(t-14.3)*h)],[1.2,1,1.8,.8],b_(.2)))
    return v
def vogel(b,f=1,sg=1):   # vogel op twee poten, met hoog opgeheven staart
    q=lambda m,z:Q(b,sg*m*f,14.3+(z-14.3)*f)
    return [lm([q(4.4,15),q(2.4,15.6),q(0,16.6),q(-1.6,17.4)],[2,3.2*f,3.2*f,2.2*f],b_(.35)),lm([q(-1.2,17.2),q(-3.2,18.2),q(-4.6,19.6),q(-4,20.4)],[2*f,1.6,1.2,.9],b_(.3)),
        lm([q(4,15.4),q(5.4,16),q(6.4,15.4)],[1.8*f,1.6*f,.8],b_(.3)),lm([q(0,16),q(-1.2,15),q(-2.4,14.4)],[1.4,1,.9],b_(.2)),lm([q(1.4,15.6),q(.6,14.8),q(-.6,14.3)],[1.4,1,.9],b_(.2)),
        lm([q(1,17.6),q(3,17.8),q(5,17)],[1,1.3,.8],b_(.15))]
def vogel_spits(b):   # linksachter: grotere vogel met spitse staart
    q=lambda m,z:Q(b,m,z)
    return [lm([q(-1.8,16.8),q(.6,16.2),q(3.4,15.8)],[3,4.4,3.4],b_(.4)),lm([q(-1.6,17.2),q(-3.6,18.6),q(-4.8,20.2)],[2.6,1.7,.8],b_(.3)),lm([q(3.4,16.2),q(5,17.4),q(6.2,17.2)],[2.2,1.8,.8],b_(.3)),
        lm([q(.2,15.2),q(-.6,14.3)],[1.3,.9],b_(.2)),lm([q(2,15),q(1.4,14.3)],[1.3,.9],b_(.2))]
IND={'vl':lambda b:vogel(b)+plant(b-12.4*GR)+plant(b+13*GR)+rank(b+24*GR),
     'vr':lambda b:vogel(b-13*GR,.82)+plant(b-3*GR)+plant(b+7*GR)+vogel(b+17*GR,.82)+rank(b+27.2*GR),
     'al':lambda b:vogel_spits(b)+plant(b-11*GR)+rank(b+12.6*GR)+rank(b+24*GR,-1)}
for nm,ti,b0 in(('vl','Kom linksvoor, vogel met planten',-20),('vr','Kom rechtsvoor, twee vogels met planten',-14),('al','Kom linksachter, vogel met ranken',-24)):
    kv=[]
    for b in range(0,360,120):kv+=IND[nm](b+b0)
    part('kom_versiering_'+nm,ti,beeld(kv,.2,.25)+'''  sketch binnen on xz { p = polygon([[0, 12 mm], [23.05 mm, 12 mm], [23.05 mm, 14 mm], [23.12 mm, 16 mm], [24.22 mm, 19 mm], [26.22 mm, 21.6 mm], [26.22 mm, 23 mm], [0, 23 mm]]) }
  vrij = cut(binnen, axis: y)
  sketch randen on xz { p = polygon([[0, 10 mm], [40 mm, 10 mm], [40 mm, 13.7 mm], [0, 13.7 mm]]) + polygon([[0, 20.95 mm], [40 mm, 20.95 mm], [40 mm, 30 mm], [0, 30 mm]]) }
  band = cut(randen, axis: y)
'''+O,CREME,4,60,'kom')
# De maagd: houding en omtrek van de foto, gezicht, haar en plooien van de tekening in spiegelbeeld, rug van de foto van achteren
G=hoofd((.7,-1.2,77.4),18,-14,15)
mg=[lm([(3.4,.2,3.4),(1.2,0,28),(0,0,50)],[(19.4,16.4,8),(14.6,12.6,16),(12.2,10.4,12)],b_(1.6)),
 lm([(.8,0,36),(.2,0,47),(0,0,56.5)],[(17.2,14.6,8),(15.4,13,14),(11.6,9.6,8)],b_(1)),
 lm([(0,0,56),(0,-.8,62),(0,0,66.4)],[(11,9,7),(12.6,10.2,9),(13.8,8,7)],b_(1.2)),
 bl_((2.6,-3.6,62.4),(5,4.4,5),b_(1.4)),bl_((-2.6,-3.6,62.4),(5,4.4,5),b_(1.4)),
 lm([(-5.6,-1.4,57.4),(0,-5,57),(5.6,-1.4,57.4)],[1.6,1.6,1.6],b_(.7)),
 lm([(-2.8,-3.4,42),(-3.4,-5.8,28),(-2.8,-5.4,12)],[5.6,4.8,3.2],b_(2.4)),
 lm([(.2,.2,67.4),(.6,-.6,73.6)],[4.9,4.4],b_(1.2)),
 bl_(G(0,0,1),(7,7.8,7.6),b_(.6)),bl_(G(0,1.2,-1.4),(5.6,5.6,6.4),b_(.9)),bl_(G(0,2.4,-3.6),(2.8,2.6,2.4),b_(.8)),
 lm([G(0,3.8,1.2),G(0,4.6,-.6)],[1,1.35],b_(.5)),
 lm([G(-1.9,2.8,1.3),G(-.6,3.4,1.5)],[.9,.9],b_(.7)),lm([G(1.9,2.8,1.3),G(.6,3.4,1.5)],[.9,.9],b_(.7)),
 bl_(G(0,3.6,-2.2),(1.8,1.2,.9),b_(.4)),
 bl_(G(0,-1.4,1.8),(8.6,7.6,7.6),b_(.6)),bl_(G(0,-3,-1.4),(7.4,5.6,7.4),b_(1)),
 lm([(6.2,.2,66.6),(8.2,.3,73),(9.5,.3,79),(9.7,.2,82.4),(8.7,-.1,85.6),(6.2,-.5,89),(3.2,-.9,92)],[5,4.4,3.9,3.7,3.5,3.1,2.7],b_(.8)),
 lm([(5.8,.4,64.4),(7,.4,69),(8.2,.4,74)],[(7,8,7),(6.6,7.2,6),(5.4,5.8,2.4)],b_(1.2)),
 lm([(8.4,.6,72),(7.4,.8,66),(5.2,.6,59)],[(3,5,4),(3.6,5.6,5),(2.4,4.6,4)],b_(1.6)),
 bl_((2.2,-1,92.4),(4,3.4,2.6),b_(.5)),
 rs((-.4,-1.2,90.8),(6,5,3.2),.3,1.2,b_(.4)),
 lm([(-.5,-1.2,90.4),(-.7,-1.2,81.6)],[(4.4,2,2),(4.8,2.4,2)],b_(.3)),
 lm([(-1.9,-1.9,90.2),(-2.1,-2,81.6)],[1.3,1.4],b_(.3)),lm([(-.4,-2.2,90.2),(-.6,-2.3,81.6)],[1.4,1.5],b_(.3)),lm([(1,-1.9,90.2),(.9,-2,81.6)],[1.3,1.4],b_(.3)),
 lm([(-6.2,.1,66.2),(-8.6,-.2,62),(-9.6,-.8,58.4)],[5.6,5.6,5],b_(1.2)),
 lm([(-9.6,-.8,58.4),(-6.4,-4.4,57.4),(-1.6,-6.6,57.4)],[4.8,3.8,2.7],b_(.7)),
 bl_((-.8,-7,57.2),(3.6,2.6,2.8),b_(.4)),
 lm([(-8.8,-1.4,57.6),(-9.8,-1.4,51.6),(-8.8,-1.6,46)],[(5,8,6),(4.2,8,6),(2.4,4.6,3)],b_(1)),
 lm([(-6,-4.4,57),(-7.4,-4.6,51.4),(-8.4,-2.6,46)],[(4,3.2,4),(3.4,3,4),(2,2,2)],b_(.8)),
 lm([(-.4,-6.8,56.4),(.4,-8,46),(2,-8,34)],[(4.4,3,4),(4.8,3,5),(2.6,2,2.4)],b_(.5)),
 lm([(-2.6,-6.4,56),(-2.8,-7.6,46),(-2,-7.8,37)],[(3,2.4,4),(3.2,2.4,5),(2,1.8,2.2)],b_(.5)),
 lm([(-5.2,-2.6,66.4),(-.4,-5.4,63),(5,-2.6,66.6)],[1.2,1.4,1.2],b_(.6)),
 lm([(-6,-3,64.4),(-.8,-5.8,60.6),(5.4,-3,65)],[1.2,1.4,1.2],b_(.6)),
 lm([(-8,-2,63.4),(-9.8,-3,57.2),(-5,-5.4,55.2)],[1.6,1.8,1.2],b_(.7)),
 lm([(-9.4,-2.6,58.6),(-10.2,-4,53.4),(-6.2,-5.6,52.6)],[1.5,1.8,1.2],b_(.7)),
 bl_((5.2,-8.2,2.9),(3.2,4.6,2.2),b_(.6)),bl_((-2.4,-7.6,2.9),(3.2,4,2.2),b_(.6)),
 # mantel op de rug
 lm([(0,2.6,64),(.2,3.2,48),(1.4,3,28),(2.8,2.6,4)],[(13,6,8),(15.4,8,14),(16.6,9.6,16),(18.4,12.4,8)],b_(1.6))]
for sg in(1,-1):   # golvend haar: opzij tot op de schouder, achter tot in de nek
    for x0,f0,u0,dx,df,du,ph,uit in((.4,1.6,5.4,3.6,-1.2,-7.4,0,1.8),(.5,.2,5.8,4,-1.6,-10.6,1,1.8),(.6,-1.4,5.8,3.8,-1.8,-12.4,2.1,1.7),(.6,-3,5.2,2.8,-1.4,-11,3,1.7)):
        mg.append(lm([G(sg*(x0+dx*v+.45*math.sin(ph+9*v)+uit*math.sin(math.pi*v)),f0+df*v,u0+du*v) for v in(0,.2,.4,.6,.8,1)],[1.9,2.2,2.3,2.3,2.1,1.5],b_(.35)))
for x in(-3.4,-1.2,1.2,3.4):mg.append(lm([G(x,-4.6,-4),(round(.6+x*.95,2),3.6,70.4),(round(.5+x*.9,2),4.4,66.6),(round(.6+x*.7,2),4.2,63.4)],[2.6,2.6,2.3,1.3],b_(.35)))
for x,f,u in((-3,-5,-5.4),(-1,-5.6,-6),(1.2,-5.6,-5.8),(3.2,-4.8,-5.2),(0,-6,-3),(-2.4,-5.8,-2.6),(2.4,-5.8,-2.4)):mg.append(bl_(G(x,f,u),2.8,b_(.35)))
for q,t in enumerate(range(176,384,16)):   # rok: fijne plooien die naar haar linkervoet uitzwaaien
    a=el(9.8,8.3,t,4.2,.2);c=el(8,6.8,t-12,1.7);e=el(6.4,5.4,t-26,.2);w=(2.6,2,2.4)[q%3]
    mg.append(lm([(*a,2.6),(*c,16),(*e,36)],[w,round(w*.85,2),1.4],b_(.45)))
mg+=[lm([(-1.6,-6.4,56),(-2.4,-7.8,48),(-4.4,-7.4,36),(-6.6,-5.8,20)],[(3,2.4,4),(4.4,2.8,5),(5.2,3,6),(1.8,1.8,2)],b_(.5)),   # overkleed: banen vanuit de hand
     lm([(-2.4,-6.2,56),(-5,-6.8,47),(-7.6,-5,34),(-8.6,-3,24)],[(2.6,2.4,4),(3.6,2.6,5),(3.4,2.8,6),(1.6,1.8,2)],b_(.5)),
     lm([(-3.4,-5.6,56),(-7.2,-4.6,49),(-9.2,-2,41)],[(2.4,2.2,3),(3.2,2.6,4),(1.7,2,2)],b_(.5)),
     lm([(-.4,-6.8,56),(-.4,-8.2,47),(-.8,-8.4,38.6)],[(2.8,2.2,4),(3.4,2.4,5),(3,1.9,2)],b_(.4)),
     lm([(.6,-6.6,56),(2.4,-7.8,46),(4,-7.4,36.4)],[(2.8,2.2,4),(3.8,2.4,5),(3.4,2,2)],b_(.4)),
     lm([(1.2,-6.2,56),(5,-6,47),(7.4,-4.6,37)],[(2.4,2.2,3),(3.4,2.6,5),(2.4,2.2,2.4)],b_(.4)),
     lm([(2.4,-5.4,57),(7,-3.6,50),(9.4,-1.4,42)],[(2,2,3),(2.8,2.6,4),(1.8,2,2.4)],b_(.4)),
     lm([(-6.6,-6,19.6),(-4.6,-7.6,27),(-2.2,-8.4,30.6),(-1.4,-8.9,36.6),(.4,-9.1,39.6),(1.8,-8.8,36),(5,-7.4,35)],[1.6]*7,b_(.25)),   # zigzagzoom
     lm([(8.4,.6,66),(9.8,1.8,52),(10.2,1.2,38),(10.8,.4,20),(12.6,.6,5)],[(3,4.6,6),(3,5.4,8),(2.6,5,8),(2.4,4.6,8),(2.4,4,3)],b_(1)),   # mantel langs haar linkerzij
     lm([(9.4,-1.2,47),(11.4,-1.6,44),(9.8,-1.8,40)],[1.6,1.6,1.3],b_(.4)),lm([(9.8,-1.6,33),(11.8,-1.8,30),(10,-2.2,26)],[1.6,1.6,1.3],b_(.4))]
for t in(12,38,62,86,110,136,164):   # lange ondiepe plooien op de rug
    a=el(9.3,8.8,t,2.8,.4);c=el(8.2,7.2,t,.8,.3);e=el(6,5.2,t,0,.4)
    mg.append(lm([(*a,3),(*c,34),(*e,63)],[3,2.7,1.8],b_(1)))
part('maagd','De maagd met de spons',re.sub(r'(-?[\d.]+) mm',lambda m:f'{round(float(m[1])*1.036,2)} mm',beeld(mg,.8,.33))+'''  onderkant = cut(below: xy(0.5 mm))
  sketch voet_plan on xy { p = circle(d: 27 mm, center: [1 mm, 0]) }
  voet = extrude(voet_plan, 2.9 mm)
  sketch zoom_plan on xy { p = circle(d: 3.4 mm, center: [12.8 mm, -2 mm]) }
  zoom = extrude(zoom_plan, 3.5 mm)
'''+klik('onder','voet.bottom',[(0,0)])+O+bed('voet.bottom'),GOUD,4,80)
# slanke slangenhals met open bek: op afstand leest hij als het lelievormige pijpje van foto en gravure
dr=[lm([(0,.4,0),(0,2.6,4),(0,1.4,8.4)],[5,3.4,3.4],b_(.8)),bl_((0,.2,9.6),(4.2,4.6,4),b_(.8)),
 lm([(0,-.4,10.8),(0,-3.6,12.4),(0,-6.4,14.2)],[(3.4,3,2.8),(3,2.4,2),1.8],b_(.6)),
 lm([(0,-.4,8.6),(0,-3.4,7.8),(0,-5.8,8.2)],[(3.2,3,2.4),(2.8,2.4,1.9),1.8],b_(.6)),
 lm([(0,1.4,10.8),(0,3.4,13),(0,3.2,15)],[2.8,2.2,1.6],b_(.6)),
 lm([(1.4,.8,10.6),(2.9,2.4,12.6)],[2,1.5],P_+b_(.4)),bl_((1.7,-1.4,11),(1.3,1.4,1.3),P_+b_(.2))]
part('drakenkop','Drakenkop, waterspuwer',beeld(dr,.8,.3)+'''  onder = cut(below: xy(0.3 mm))
  sketch voet_plan on xy { p = circle(d: 8 mm) }
  voet = extrude(voet_plan, 1.2 mm)
  sketch pen_plan on xy(-3 mm) { p = rect(4 mm, 4 mm) }
  pen = extrude(pen_plan, 3.2 mm)
'''+O+bed('pen.bottom'),GOUD,4,100)
lk=[rs((0,-51.6,21.9),(6.2,4,6.2),.4,1.4,b_(.2)),bl_((0,-53.4,21.9),(4.4,3.4,4.4),b_(.5)),bl_((0,-55,21.2),(2.6,2.4,2.2),b_(.5)),bl_((1.1,-54.8,22.7),(1.1,.8,.9),P_+b_(.2))]
part('leeuwenkop','Leeuwenkop in de groef van het reservoir',beeld(lk,.6,.25)+"""  sketch binnen on xz { p = polygon([[0, 10 mm], [60 mm, 10 mm], [60 mm, 14.21 mm], [51.22 mm, 21.52 mm], [51.22 mm, 24.95 mm], [60 mm, 24.95 mm], [60 mm, 30 mm], [0, 30 mm]]) }
  vrij = cut(binnen, axis: y)
"""+O,GOUD,4,100,'reservoir')
part('reservoir_band','Reservoir, groene band','  sketch p on xz { q = polygon([[50.4 mm, 22 mm], [51.2 mm, 21.33 mm], [51.2 mm, 24.9 mm], [50.4 mm, 24.9 mm]]) }\n  ring = revolve(p, axis: y)\n'+O,GRN,3,30,'reservoir')
import re
SCHAAL_D=125/132.2   # van 1:12 naar 1:12,8
# De dame van de presentatietekening: 1,60 m met kapsel, op schaal 1:12,8 dus 125 mm. Zij kijkt omhoog, met de armen over elkaar.
G=hoofd((0,-1.8,124.2),-14)
E_=lambda t,a,b,cy:(round(a*math.cos(math.radians(t)),2),round(cy+b*math.sin(math.radians(t)),2))
dm=[lm([(0,.4,90),(0,-.6,100),(0,-.3,109.5)],[(12.6,11,8),(17.4,15,13),(17.6,11.6,8)],b_(1.6)),
 lm([(-7.4,.2,110),(7.4,.2,110)],[7,7],b_(1.6)),
 lm([(0,1,90),(0,3,70),(0,5,48),(0,7.4,24),(0,8,3)],[(13.4,12.4,8),(23,22,20),(28.5,31,22),(35.5,39.6,24),(41,45,10)],b_(1.6)),
 lm([(0,11,62),(0,19,24),(0,25,3)],[(14,8,14),(24,14,16),(30,16,8)],b_(2)),
 bl_((0,7.4,84),(13,10,13),b_(2)),lm([(0,24,24),(0,27,17)],[(9,8,8),(10,9,8)],b_(1.5)),
 bl_((3.8,8.4,91.6),(6.4,3.4,4.6),P_+b_(.4)),bl_((0,9.4,91),(3,3,3),b_(.4)),
 lm([(1.6,9.4,90),(3.4,14.4,78),(4.6,17,66)],[(3.6,2,3),(4.4,2,3),(4,2,2)],P_+b_(.5)),
 lm([(-6.4,-.2,91.4),(0,-5.8,91),(6.4,-.2,91.4)],[1.9,1.9,1.9],b_(.4)),
 lm([(0,.2,111),(0,-1,119)],[6.6,5.8],b_(1.2)),
 bl_(G(0,0,1),(9.6,10.6,10.6),b_(.8)),bl_(G(0,1.6,-2),(7.6,7.6,8.8),b_(1.2)),bl_(G(0,3.2,-5),(3.8,3.4,3.2),b_(1)),
 lm([G(0,5,1.6),G(0,6.2,-.9)],[1.3,1.8],b_(.6)),
 lm([G(1,4.6,2),G(3,3.6,1.7)],[1.1,1],P_+b_(.7)),bl_(G(0,4.7,-3.1),(2.6,1.6,1.3),b_(.5)),
 bl_(G(0,-2.4,2.4),(12,11,11),b_(.8)),bl_(G(0,-6,4),(9.4,8,8.4),b_(.8))]
dm+=[rs(G(0,-1,3.6),(12.4,11.6,9),.55,1.5,b_(.5)),rs(G(4.9,-1,-.4),(3.4,5.6,8.4),.5,1.4,P_+b_(.5)) if 0 else rs(G(4.9,-1,-.4),(3.4,5.6,8.4),.5,1.4,b_(.5)),rs(G(-4.9,-1,-.4),(3.4,5.6,8.4),.5,1.4,b_(.5))]
for x,dy,z1,w in((-4.6,0,101),(-2.2,1.2,98),(0,1.6,96),(2.2,1.2,98),(4.6,0,101)) if 0 else ((-4.6,0,101,3),(-2.2,1.2,98,3.4),(0,1.6,96,3.4),(2.2,1.2,98,3.4),(4.6,0,101,3)):   # lang haar op de rug
    g=G(x*.8,-7,1);dm.append(lm([g,(round(x*1.1,2),round(6+dy,2),114),(x,round(6.4+dy,2),z1)],[w,w,1.8],b_(.6)))
golf=lambda n,f:[f(q,1 if q%2 else -1) for q in range(n+1)]
dm.append(lm(golf(20,lambda q,s:(*E_(18*q,4.5+.5*s,4.2+.5*s,-.6),114.6+.4*s)),[2]*21,b_(.4)))   # kraag
for x in(1.9,-1.9):dm.append(lm(golf(6,lambda q,s:(round(x+.7*s,2),round(-4.8-2.6*q/6,2),round(112.6-1.3*q,2))),[1.8]*7,b_(.4)))
# armen over elkaar ter hoogte van het middel
dm+=[lm([(9.2,.2,109.6),(11.4,-.4,103.6),(11.2,-2,98.6)],[(7,7.4,7),6.4,6],P_+b_(.8)),
 lm([(11.2,-2,98.6),(5.4,-9.4,100.6),(-4.4,-11,102.6)],[6,5.2,3.6],b_(.6)),
 lm([(-11.2,-2,98.6),(-5.4,-9,98.4),(4.6,-11.4,99.2)],[6,5.2,3.6],b_(.6)),
 bl_((-6.2,-10,103),(4.2,2.8,3),b_(.5)),bl_((6.4,-10.6,99.6),(4.2,2.8,3),b_(.5))]
for x,z in((2.6,102),(-1.2,98.6)):
    for d in(-1.9,0,1.9):dm.append(bl_((x+(.5 if d==0 else 0),-10.8,z+d),2.7,b_(.35)))
for z in(107.6,104.6,101.6):dm.append(bl_((12.6,.2,z),(4,5.6,2.4),P_+b_(.4)))
# overrok, naar achteren opgenomen, met golvende zoom
for (a0,z0),(a1,z1),(a2,z2),w in(((-60,88),(-75,70),(-87,55),3),((-45,87),(-58,68),(-72,51),3.2),((-30,86),(-40,66),(-55,51),3.2),((-12,85),(-18,66),(-36,53),3)):
    P=[]
    for t,z in((a0,z0),(a1,z1),(a2,z2)):
        k=(90-z)/42;P.append((*E_(t,6.8+7.6*k,6.2+9.4*k,1+4*k),z))
    dm.append(lm(P,[1.8,(w,w,4),(w,w,4)],b_(.9)));dm.append(lm([(-x,y,z) for x,y,z in P],[1.8,(w,w,4),(w,w,4)],b_(.9)))
zm=[]
for i in range(31):
    t=-180+6*i;z=48.4+7*abs(t+90)/90;k=(90-z)/42;s=.5 if i%2 else -.5;zm.append((*E_(t,7.2+7.6*k+s,6.6+9.4*k+s,1+4*k),round(z+s*.8,2)))
dm.append(lm(zm,[2.6]*31,b_(.5)))
# twee geplooide stroken onderaan de rok
for z,a,b,cy in((32,16.2,18,6.8),(19,18.6,20.6,7.6)):
    for i in range(40):
        t=9*i;u=1.3*math.sin(math.radians((t-55)/70*180)) if 55<t<125 else 0
        x,y=E_(t,a,b,cy);x1,y1=E_(t+2,a+1.5,b+1.5,cy)
        dm.append(lm([(x,round(y+u,2),z+3.4),(x1,round(y1+u,2),z-2.8)],[1.7,2.5],b_(.4)))
for i in range(22):
    t=360*i/22
    e=.6 if i%2 else 1.4;dm.append(lm([(*E_(t,18.6,20.6,7.6),16),(*E_(t,19.6+e,21.8+e+(5 if 45<t<135 else 0),8),2)],[1.6,3.4],b_(1)))
part('dame','Dame van 1,60 m, om de grootte te zien',re.sub(r'(-?[\d.]+) mm',lambda m:f'{round(float(m[1])*SCHAAL_D,2)} mm',beeld(dm,1,.45))+"""  // Vlakke onderkant, dan staat zij stevig
  onderkant = cut(below: xy(0 mm))
"""+O+'  frame print_bed = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n',CREME,3,15)
# ===== middenzuil naar foto 3
KH=[-93,-41,-144,90]   # richting van de vier ridders, gemeten op foto 3 (de vierde is niet te zien)
def aan(n,r=0,t=0):return [rot(r,t,a) for a in KH]
def vak(b,d,r):return ' + '.join(f'rect({d} mm, {b} mm, center: [{rot(r,0,a)[0]} mm, {rot(r,0,a)[1]} mm], turn: {a} deg)' for a in KH)
bw=[]
for a in KH:   # opengewerkt bladwerk: stam met takken, bladeren en bessen, tegen een massieve kern
    c=lambda r,t,z,a=a:(*rot(r,t,a),z)
    bw+=[lm([c(35,0,7.6),c(35.4,0,11),c(35.6,0,13.4)],[3,2.2,2],b_(.4)),
         lm([c(35.2,-4.6,8.2),c(35.2,-1.8,8.8),c(35.4,0,10.4)],[2,1.7,1.7],b_(.3)),lm([c(35.2,4.6,8.2),c(35.2,1.8,8.8),c(35.4,0,10.4)],[2,1.7,1.7],b_(.3))]
    for sg in(1,-1):
        bw+=[lm([c(35.5,0,12.6),c(35.7,sg*2.8,14.6),c(35.4,sg*5.8,14)],[1.9,1.6,1.5],b_(.3)),
             lm([c(35.5,0,13),c(35.8,sg*1.8,16),c(36.2,sg*4.2,18.6)],[1.9,1.6,1.6],b_(.3)),
             lm([c(35.4,sg*5.4,14),c(35.2,sg*7,11.8),c(34.8,sg*7.2,9.2)],[(2,2,2),(2.6,2.6,3),(1.8,1.8,2)],b_(.3)),
             lm([c(36.1,sg*3.4,17.6),c(36.4,sg*5.8,17.4),c(36,sg*7.6,16)],[1.8,(2.6,2.6,3),1.5],b_(.3)),
             lm([c(36.2,sg*4,18.4),c(36,sg*6.6,19.4)],[1.8,(2.8,2.8,2)],b_(.3)),
             bl_(c(35.6,sg*5.8,8),2.4,b_(.2)),bl_(c(35.8,sg*3.6,8),2.2,b_(.2))]
        for r_,sd in((30,8),(26,8)):   # bladeren op de zijkanten van de kern
            bw.append(lm([c(r_,sg*4.8,8.4),c(r_+.6,sg*5.4,13),c(r_+1.6,sg*7.4,18.2)],[2.4,2.6,3],b_(.3)))
    bw+=[bl_(c(36,-.9,17.4),1.9,b_(.15)),bl_(c(36,.9,17.4),1.9,b_(.15)),bl_(c(36,0,15.8),1.9,b_(.15))]
VLOER=vak(8.4,19,25)+' + '+vak(18,17,33.5)
part('ridderbasis','Middenzuil, ridderbasis',rev('basis',[(0,0),(31,0),(33,1.5),(33,2.2),(32,2.2),(32,6.2),(33,6.2),(33,6.9),(31,8),(17,8),(17,26),(0,26)])+f'''  // Vier kernen waar de ridders op staan; het bladwerk ligt ervoor
  sketch console_plan on xy(7.9 mm) {{ p = {vak(8.4,19,25)} }}
  consoles = extrude(console_plan, 12.2 mm)
  // Vierkante voetstukken in drie lagen, zoals op de foto
  sketch plaat1 on xy(19.4 mm) {{ p = {vak(14.4,16.4,32.4)} }}
  platen1 = extrude(plaat1, 1.5 mm)
  sketch plaat2 on xy(20.8 mm) {{ p = {vak(16,17.4,32.6)} }}
  platen2 = extrude(plaat2, 2.3 mm)
  sketch plaat3 on xy(23 mm) {{ p = {vak(14,16.4,32.4)} }}
  platen3 = extrude(plaat3, 3 mm)
'''+beeld(bw,.25,.3).replace('figuur','bladwerk')+f'''  sketch vak_plan on xy(26 mm) {{ p = {boxes(33,6.3,6.3)} }}
  vakken = cut(vak_plan, depth: 3.3 mm)
'''+f'''  // De kern en de vloer tussen de voetstukken zijn een eigen, donker deel
  sketch kern_plan on xy(26 mm) {{ p = circle(r: 17 mm) - circle(r: 15.2 mm) - ({vak(8.4,19,25)}) }}
  kernmantel = cut(kern_plan, depth: 19.2 mm)
  sketch vloer_plan on xy(8 mm) {{ p = circle(r: 31 mm) - circle(r: 17 mm) - ({VLOER}) }}
  vloer = cut(vloer_plan, depth: 1.2 mm)
'''+klik('onder','basis.bottom',PA)+klik('boven','basis.top',PB)+O+bed('basis.bottom'),GOUD,3,25,'ridderbasis')
part('ridderbasis_band','Middenzuil, donkere band, vloer en kern','  sketch p on xz { q = polygon([[32 mm, 2.2 mm], [33 mm, 2.2 mm], [33 mm, 6.2 mm], [32 mm, 6.2 mm]]) }\n  ring = revolve(p, axis: y)\n'+f'''  sketch kern_plan on xy(6.8 mm) {{ p = circle(r: 17 mm) - circle(r: 15.2 mm) - ({vak(8.4,19,25)}) }}
  kern = extrude(kern_plan, 19.2 mm)
  sketch vloer_plan on xy(6.8 mm) {{ p = circle(r: 31 mm) - circle(r: 17 mm) - ({VLOER}) }}
  vloer = extrude(vloer_plan, 1.2 mm)
'''+O,GRN,3,30,'ridderbasis')
part('ridderbasis_sier','Middenzuil, geschakelde cirkels',"""  // Dubbele cirkels aan een lijn, zoals op foto 3
  sketch boog_vorm on xz(32 mm) { p = circle(d: 3.7 mm, center: [0, 4.2 mm]) - circle(d: 2.2 mm, center: [0, 4.2 mm]) }
  boog = extrude(boog_vorm, 2 mm)
  bogen = spin(boog, count: 26, about: z)
  sketch oog_vorm on xz(32 mm) { p = circle(d: 1 mm, center: [0, 4.2 mm]) }
  oog = extrude(oog_vorm, 2 mm)
  ogen = spin(oog, count: 26, about: z)
  sketch schakel_vorm on xz(31.7 mm) { p = rect(2.6 mm, 0.9 mm, center: [3.95 mm, 4.4 mm]) }
  schakel = extrude(schakel_vorm, 2 mm)
  schakels = spin(schakel, count: 26, about: z)
  sketch binnen on xz { p = rect(33 mm, 10 mm, center: [16.5 mm, 4 mm]) }
  vrij = cut(binnen, axis: y)
  sketch buiten on xz { p = rect(20 mm, 10 mm, center: [43.6 mm, 4 mm]) }
  glad = cut(buiten, axis: y)
"""+O,CREME,3,60,'ridderbasis')
# leeuwenschaal: opstaande knoppen op slanke stelen met bladeren ertussen
part('schaal_sier','Leeuwenschaal, knoppen op stelen',"""  // Bloemknoppen op slanke stelen, met bladeren ertussen (foto 3)
  sketch knop_vorm on xz(50 mm) { p = ellipse(2.4 mm, 3.4 mm, center: [0, 16.6 mm]) + polygon([[-0.45 mm, 12 mm], [0.45 mm, 12 mm], [0.5 mm, 15.6 mm], [-0.5 mm, 15.6 mm]]) }
  knop = extrude(knop_vorm, 10 mm)
  knoppen = spin(knop, count: 44, about: z)
  sketch blad_vorm on xz(50 mm) { p = polygon([[3.55 mm, 12 mm], [4.05 mm, 12 mm], [4.75 mm, 14.6 mm], [4.3 mm, 16 mm], [3.8 mm, 17.8 mm], [3.3 mm, 16 mm], [2.85 mm, 14.6 mm]]) }
  bladje = extrude(blad_vorm, 10 mm)
  bladeren = spin(bladje, count: 44, about: z)
  sketch binnen on xz { p = polygon([[0, 10 mm], [53.8 mm, 10 mm], [58.8 mm, 21 mm], [0, 21 mm]]) }
  vrij = cut(binnen, axis: y)
  sketch buiten on xz { p = polygon([[54.6 mm, 10 mm], [59.6 mm, 21 mm], [70 mm, 21 mm], [70 mm, 10 mm]]) }
  glad = cut(buiten, axis: y)
  sketch onder_plan on xz { p = rect(90 mm, 5 mm, center: [45 mm, 9.8 mm]) }
  onderkant = cut(onder_plan, axis: y)
"""+O,CREME,3,60,'schaal')
# spuwers: dierenkoppen met open bek op een korte hals
dr=[lm([(0,.6,0),(0,1.4,4),(0,.4,7.4)],[5.4,4.2,4.2],b_(.8)),bl_((0,0,8.8),(5,5.6,4.8),b_(.8)),
 lm([(0,-1,10.2),(0,-4,11.4),(0,-6.4,12.2)],[(4,3.4,2.8),(3.2,2.6,2.2),(2.4,2,1.8)],b_(.5)),
 lm([(0,-.8,7.4),(0,-3.6,6.6),(0,-5.4,6.4)],[(3.6,3.2,2.4),(2.8,2.6,2),(2,2,1.7)],b_(.5)),
 lm([(1.7,1,10.2),(3,1.8,13.2)],[2.4,1.7],P_+b_(.4)),lm([(0,2,10.6),(0,3.2,13.4)],[2.6,1.7],b_(.4)),
 lm([(2,.8,8),(3.4,1.4,6)],[2,1.5],P_+b_(.4)),bl_((1.7,-1.8,10.8),(1.5,1.5,1.4),P_+b_(.2)),
 lm([(1.2,2.8,5.6),(0,3.6,3)],[2.2,1.8],P_+b_(.4))]
part('drakenkop','Dierenkop met open bek, waterspuwer',beeld(dr,.7,.3)+'''  onder = cut(below: xy(0.3 mm))
  sketch voet_plan on xy { p = circle(d: 8 mm) }
  voet = extrude(voet_plan, 1.2 mm)
  sketch pen_plan on xy(-3 mm) { p = rect(4 mm, 4 mm) }
  pen = extrude(pen_plan, 3.2 mm)
'''+O+bed('pen.bottom'),GOUD,4,100)
# reservoir: glad, met onder de groef een donkere band met ranken
RP=[(0,0),(22,0),(26,.5),(33.6,2.9),(39,5.8),(45,9.2),(50,12.4),(53.4,15.2),(55,16.8),(55.4,17.6),(55,18.4),(54.2,18.8),(50.4,22),(50.4,25),(0,25)]
part('reservoir','Reservoir',rev('reservoir',RP)+'''  // Vergulde lijst is een eigen deel
  sketch lijstvak on xz { p = polygon([[52.7 mm, 15.9 mm], [53.4 mm, 15.2 mm], [60 mm, 15.2 mm], [60 mm, 18.8 mm], [52.7 mm, 18.8 mm]]) }
  lijstgroef = cut(lijstvak, axis: y)
  // Verdiepte band voor de ranken
  sketch rankgroef on xz { p = polygon([[44.4 mm, 8.86 mm], [53.4 mm, 15.2 mm], [60 mm, 15.2 mm], [60 mm, 6 mm], [46.2 mm, 6 mm]]) - polygon([[0, 0], [43.9 mm, 9.56 mm], [52.84 mm, 15.85 mm], [0, 20 mm]]) }
  rankband = cut(rankgroef, axis: y)
'''.replace("polygon([[44.4 mm, 8.86 mm], [53.4 mm, 15.2 mm], [60 mm, 15.2 mm], [60 mm, 6 mm], [46.2 mm, 6 mm]]) - polygon([[0, 0], [43.9 mm, 9.56 mm], [52.84 mm, 15.85 mm], [0, 20 mm]])","polygon([[43.9 mm, 9.7 mm], [52.7 mm, 15.9 mm], [60 mm, 9 mm], [52 mm, 2 mm]])")+klik('onder','reservoir.bottom',PA)+klik('boven','reservoir.top',PB)+O+bed('reservoir.top'),ZINK,3,15,'reservoir')
BB='[[43.9 mm, 9.7 mm], [52.7 mm, 15.9 mm], [53.4 mm, 15.2 mm], [50 mm, 12.4 mm], [45 mm, 9.2 mm], [44.6 mm, 8.97 mm]]'
part('reservoir_lijst','Reservoir, vergulde parelrand','  sketch p on xz { q = polygon([[52.7 mm, 15.9 mm], [53.4 mm, 15.2 mm], [55 mm, 16.8 mm], [55.4 mm, 17.6 mm], [55 mm, 18.4 mm], [54.2 mm, 18.8 mm], [52.7 mm, 18.8 mm]]) }\n  ring = revolve(p, axis: y)\n'+'''  // Kraalrand onder de groef
  sketch kraal_vorm on xz(54 mm) { p = circle(d: 1.8 mm, center: [0, 17.6 mm]) }
  kraal = extrude(kraal_vorm, 2 mm)
  kralen = spin(kraal, count: 88, about: z)
'''+O,GOUD,3,40,'reservoir')
part('reservoir_rank_band','Reservoir, donkere band onder de groef',f'  sketch p on xz {{ q = polygon({BB}) }}\n  ring = revolve(p, axis: y)\n'+O,GRN,3,30,'reservoir')
rk=[]
for k in range(12):
    q=lambda d,s,k=k:(lambda a,r:(round(r*math.sin(a),2),round(-r*math.cos(a),2),round(9.2+(r-44.6)*.705,2)))(math.radians(30*k+d),45+s*7.4)
    rk+=[lm([q(d,.5+.3*math.sin(math.radians(d*12))) for d in range(-15,16,5)],[1.3]*7,b_(.2)),
         lm([q(-9,.3),q(-5,.62),q(-1,.88)],[1.1,2.4,.9],b_(.2)),lm([q(-7,.25),q(-3,.16),q(0,.3)],[1,1.8,.9],b_(.2)),
         lm([q(5,.75),q(9,.4),q(13,.14)],[1.1,2.4,.9],b_(.2)),lm([q(8,.78),q(11,.88),q(14,.74)],[1,1.7,.9],b_(.2))]
part('reservoir_rank','Reservoir, ranken op de band',beeld(rk,.2,.3).replace('figuur','ranken')+'''  sketch binnen on xz { p = polygon([[0, 0], [38 mm, 4.4 mm], [45.05 mm, 9.13 mm], [50.05 mm, 12.33 mm], [53.45 mm, 15.13 mm], [57 mm, 18 mm], [0, 24 mm]]) }
  vrij = cut(binnen, axis: y)
'''+O,CREME,3,60,'reservoir')
# maskers in de groef: kleine leeuwenkoppen met krullen
lk=[rs((0,-51.6,21.9),(6.4,4,6.2),.7,1.5,b_(.2)),bl_((0,-53.6,21.8),(4.2,3.4,4),b_(.4)),bl_((0,-55.2,21.1),(2.6,2.4,2.2),b_(.4)),bl_((1.1,-55,22.7),(1.1,.8,.9),P_+b_(.2)),bl_((2.3,-52.5,21.2),(2.4,2.2,2.2),P_+b_(.4))]
part('leeuwenkop','Leeuwenkop in de groef van het reservoir',beeld(lk,.5,.25)+"""  sketch binnen on xz { p = polygon([[0, 10 mm], [60 mm, 10 mm], [60 mm, 14.21 mm], [51.22 mm, 21.52 mm], [51.22 mm, 24.95 mm], [60 mm, 24.95 mm], [60 mm, 30 mm], [0, 30 mm]]) }
  vrij = cut(binnen, axis: y)
"""+O,GOUD,4,100,'reservoir')
# deksel: rond gelobd tafeltje op vier figuurpoten, met een gedraaide baluster
pt=[]
for sx in(1,-1):
    for sy in(1,-1):
        p=lambda r,z,sx=sx,sy=sy:(round(sx*r*.7071,2),round(sy*r*.7071,2),z)
        pt+=[lm([p(15.4,18.4),p(14.2,21.4),p(13.4,26),p(14,30.6),p(14.8,35)],[(6.6,6.6,4),(5.2,5.2,5),(4.4,4.4,6),(5,5,6),(6,6,4)],b_(.8)),
             lm([p(16,19.4),p(17.6,18)],[3.4,2.6],b_(.5)),bl_(p(15.4,31.4),(3.4,3.4,4),b_(.5)),bl_(p(15.2,24.4),(3,3,3.4),b_(.5))]
LOB=' + '.join(['circle(d: 31 mm)']+[f'circle(d: 9 mm, center: [{round(12.6*math.cos(math.radians(a)),2)} mm, {round(12.6*math.sin(math.radians(a)),2)} mm])' for a in range(0,360,45)])
part('deksel','Deksel met rond tafeltje',rev('deksel',[(0,0),(55,0),(55.6,.7),(55.4,1.8),(52,4),(42,9.8),(30,15.4),(21,18.8),(20.4,19.8),(10,19.8),(10,21),(8.6,21.6),(6.6,23),(5.8,25),(7.6,26.4),(8.4,27.6),(7.4,29),(6,30),(6.8,32.4),(9,34),(9,36),(0,36)])+beeld(pt,.5,.35).replace('figuur','poten')+f'''  sketch blad_plan on xy(35.4 mm) {{ p = {LOB} }}
  blad = extrude(blad_plan, 2.6 mm)
'''+klik('onder','deksel.bottom',PB)+klik('boven','blad.top',[(0,0)])+O+bed('deksel.bottom'),ZINK,3,20)
# --- plaatsen
sec('Figuren en wapens')
C=(CX,CY)
def pol(r,a,z): return (C[0]+r*math.cos(math.radians(a)),C[1]+r*math.sin(math.radians(a)),z)
for i,a in enumerate((-138,-86,171,45)): put(f'ridder_{i+1}',('ridder_midden','ridder_rechts','ridder_links','ridder_achter')[i],pol(33,a,142.4),a+90)
for n,a,fs in(('nl',-135,('goud','blauw','rood')),('vs',-15,('goud','blauw','rood','creme')),('keulen',105,('goud','rood','creme','zwart'))):
    for f in fs: put(f'wapen_{n}_{f}',f'wapen_{n}_{f}',pol(27.6,a,233),a+90)
    p=pol(27.55,a,253);t=math.radians(a)
    put('nop_wapen_'+n,'nopje',p,0,x=(0,0,1),z=(math.cos(t),math.sin(t),0))
for i,a in enumerate((-135,180,-90)): put(f'drakenkop_{i+1}','drakenkop',pol(51,a,233),a+90)
put('reservoir_band','reservoir_band',(CX,CY,284),-45)
for i in range(6): put(f'leeuwenkop_{i+1}','leeuwenkop',(CX,CY,284),-45+60*i)
put('maagd','maagd',(CX,CY,347),-45)
put('dame','dame',(-178,-80,0),90)
sec('Klikpennen (nopjes)')
n=0
def nop(x,y,z,a=0):
    global n;n+=1;put(f'nop_{n}','nopje',(x,y,z),a)
for x,y in((-14,-14),(14,-14),(-14,14),(14,14)):nop(x,y,82)
for x,y in((-75,-75),(75,-75),(-75,75),(75,75)):
    for a,b in H4:
        
        nop(x+a,y+b,94)
for x,y in((-75,-75),(75,-75),(-75,75)):nop(x+7,y,118);nop(x-7,y,138);n+=1
for z,P in((118,PA),(144,PB),(209,PA),(233,PB),(284,PA),(309,PB)):
    for a,b in P:
        a,b=R2(a,b,-45);nop(CX+a,CY+b,z)
nop(CX,CY,347)

# ===== middenzuil, tweede verfijning: schaal, voetstukken, band, reservoir, koppen en tafeltje naar foto 3
def dikte(P,t):   # punten van een profiel, t mm loodrecht verschoven (positief = naar buiten)
    U=[]
    for i,(x,y) in enumerate(P):
        a=P[max(i-1,0)];b=P[min(i+1,len(P)-1)];dx,dy=b[0]-a[0],b[1]-a[1];l=math.hypot(dx,dy) or 1
        U.append((round(x+t*dy/l,3),round(y-t*dx/l,3)))
    return U
def opP(P,z):   # straal van het profiel op hoogte z
    for (r0,z0),(r1,z1) in zip(P,P[1:]):
        if z<=z1:return r0+(r1-r0)*(z-z0)/((z1-z0) or 1)
    return P[-1][0]
def rol(r,z0,z1,n=5,diep=1.3):   # half rond ringprofiel
    h=(z1-z0)/2;return [(round(r-diep+diep*math.sin(math.pi*i/n),3),round(z0+h-h*math.cos(math.pi*i/n),3)) for i in range(n+1)]
# schacht: gladde cilinder met een gladde hals en een holle, uitwaaierende overgang naar de schaal (stereofoto en ontwerptekening)
SCH_=[(0,0),(21.6,0),(21.6,1.4),(20.5,2.4),(20.5,48.6)]+rol(22.6,48.6,50.4,5,.9)+[(21.8,50.6),(21.8,54.6)]+rol(23.4,54.8,56.4,5,.8)+[(round(37-14*math.cos(math.radians(t)),2),round(56.6+7*math.sin(math.radians(t)),2)) for t in range(0,91,10)]+[(37.4,63.6),(37.4,65),(0,65)]
part('schacht','Middenzuil, schacht',rev('schacht',SCH_)+klik('onder','schacht.bottom',PB)+klik('boven','schacht.top',PA)+O+bed('schacht.bottom'),ZINK,3,20)
# trommel: glad en glanzend, met een staande plaatnaad naast de lichtvlek (foto 3); de voetlijst is een aanname
NAAD=-109.7-14+45   # richting van de naad in het onderdeel
part('trommel','Middenzuil, gladde trommel',rev('trommel',[(0,0),(37,0),(37,1.4),(36.2,2),(36.2,22.6),(36.8,23),(36.8,24),(0,24)])+f"""  // Staande naad in de zinkplaat
  sketch naad_plan on xy(22.4 mm) {{ p = rect(1.4 mm, 0.5 mm, center: [{rot(36.2,0,NAAD)[0]} mm, {rot(36.2,0,NAAD)[1]} mm], turn: {NAAD} deg) }}
  naad = cut(naad_plan, depth: 20.2 mm)
"""+klik('onder','trommel.bottom',TROM)+klik('boven','trommel.top',PA)+O+bed('trommel.bottom'),ZINK,3,15)
# etageres: geprofileerde randen (foto 3) en rode, naar beneden toelopende steunen (ontwerptekening)
part('etagevoet','Etagère, voet',rev('voet',[(0,0),(18,0),(18,1.2),(17,2.4),(19.6,21),(20.6,22),(20.6,24),(0,24)])+klik('onder','voet.bottom',H4)+klik('boven','voet.top',[(7,0)])+'''  // Doorgang voor de afvoerbuis van de kom
  sketch doorgang_plan on xy(24 mm) { p = circle(d: 5.4 mm) }
  doorgang = cut(doorgang_plan, depth: 24 mm)
'''+O+bed('voet.bottom'),ROOD,3,15)
part('etage_onder','Etagère, onderste plateau',rev('plateau',[(0,0),(39,0),(39,.6),(41.6,.7),(43.4,1),(44.6,1.3)]+rol(46.1,1.4,3.3,6,1)+rol(45.5,3.3,4,3,.35)[1:]+[(14.5,4),(12.6,6),(14.6,18.4),(15.4,19),(15.4,20),(0,20)])+klik('onder','plateau.bottom',[(7,0)])+klik('boven','plateau.top',[(-7,0)])+'''  // Doorgang voor de afvoerbuis van de kom
  sketch doorgang_plan on xy(20 mm) { p = circle(d: 5.4 mm) }
  doorgang = cut(doorgang_plan, depth: 20 mm)
'''+O+bed('plateau.bottom'),ZINK,3,20)
part('etage_boven','Etagère, bovenste plateau',rev('plateau',[(0,0),(36.4,0),(36.4,.4),(38.6,.5),(40.2,.7),(41.2,.9)]+rol(42.6,.9,2.5,6,.8)+rol(42.1,2.5,3,3,.25)[1:]+[(11.5,3),(11.5,17),(0,17)])+klik('onder','plateau.bottom',[(-7,0)])+'''  // Doorgang voor de afvoerbuis van de kom
  sketch doorgang_plan on xy(17 mm) { p = circle(d: 5.4 mm) }
  doorgang = cut(doorgang_plan, depth: 17 mm)
'''+O+bed('plateau.bottom'),ZINK,3,20)
# --- schaal: dubbele gladde rand, bolle zijkant met bladeren en knoppen, drie ronde ringen eronder
BUIK=[(round(43+14.4*math.cos(math.radians(t))**.85,3),round(19.2-12.3*math.sin(math.radians(t)),3)) for t in range(84,-1,-7)]   # van onder naar boven
BIN=dikte(BUIK,-1);BIN[-1]=(56.4,19.2)
RING=rol(40.6,0,2.2)+rol(41.6,2.2,4.4)[1:]+rol(42.6,4.4,6.8)[1:]
part('schaal','Leeuwenschaal',rev('schaal',[(0,0)]+RING+[BUIK[0]]+BIN+[(55.4,19.2),(55.4,24),(0,24)])+'''  // Vakjes voor de drie dierenkoppen
  sketch draakvak on schaal.top { v = rect(4.3 mm, 4.3 mm, center: [0, -51 mm]) + rect(4.3 mm, 4.3 mm, center: [36.06 mm, -36.06 mm], turn: 45 deg) + rect(4.3 mm, 4.3 mm, center: [-36.06 mm, -36.06 mm], turn: 45 deg) }
  draakgaten = cut(draakvak, depth: 3.3 mm)
'''+klik('onder','schaal.bottom',PA)+klik('boven','schaal.top',PB)+O+bed('schaal.top'),ZINK,3,15,'schaal')
part('schaal_lijst','Leeuwenschaal, dubbele vergulde rand',f'  sketch p on xz {{ q = polygon({pl([(55.4,19.2)]+rol(58,19.2,21.2,5,.9)+rol(58.9,21.2,24,6,1.2)[1:]+[(55.4,24)])}) }}\n  ring = revolve(p, axis: y)\n'+O,GOUD,3,40,'schaal')
part('schaal_band','Leeuwenschaal, donkere bolle zijkant',f'  sketch p on xz {{ q = polygon({pl(BUIK+BIN[::-1])}) }}\n  ring = revolve(p, axis: y)\n'+O,GRN,3,30,'schaal')
UIT=dikte(BUIK,.75)
SNIJ=f'''  sketch binnen on xz {{ p = polygon({pl([(0,0),(BUIK[0][0],0)]+BUIK+[(57.4,30),(0,30)])}) }}
  vrij = cut(binnen, axis: y)
  sketch buiten on xz {{ p = polygon({pl(UIT+[(58.15,30),(80,30),(80,0),(UIT[0][0],0)])}) }}
  glad = cut(buiten, axis: y)
  sketch boven on xz {{ p = rect(80 mm, 20 mm, center: [40 mm, 29.1 mm]) + rect(80 mm, 8 mm, center: [40 mm, 4 mm]) }}
  randen = cut(boven, axis: y)
'''
bA=[(0,18.9),(.4,17.4),(.8,16.2),(1.6,14.6),(2.4,13),(3,11.4),(3.3,9.8),(3.1,8)]
hB=[(.75,18.4),(1.1,16.6),(1.8,14.8),(2.5,13.2),(2.9,11.6),(2.95,10),(2.6,8.6),(1.9,8.8),(1.2,10.4),(.65,12.6),(.4,15),(.35,17.4)]
mB=lambda z:opP(BUIK,z)*math.sin(math.radians(180/22))
part('schaal_blad','Leeuwenschaal, spitse bladeren',f'''  // Hoge spitse bladeren waarvan de lijnen onderaan uitwaaieren; om en om heel en gespleten (foto 3)
  sketch blad_vorm on xz(38 mm) {{ p = polygon({pl(bA+[(-x,z) for x,z in bA[1:]][::-1])}) }}
  blad = extrude(blad_vorm, 22 mm)
  bladeren = spin(blad, count: 22, about: z)
  sketch half_vorm on xz(38 mm) {{ p = polygon({pl([(round(mB(z)+x,3),z) for x,z in hB])}) + polygon({pl([(round(mB(z)-x,3),z) for x,z in hB][::-1])}) }}
  half = extrude(half_vorm, 22 mm)
  helften = spin(half, count: 22, about: z)
'''+SNIJ+O,GOUD,3,60,'schaal')
def steel(s):
    P=[(3,16),(3.1,14.6),(3.5,13),(4,11.6),(4.2,10.6)];b=.3
    return 'polygon('+pl([(round(s*(x-b),3),z) for x,z in P][::s]+[(round(s*(x+b),3),z) for x,z in P][::-s])+')'
part('schaal_sier','Leeuwenschaal, knoppen op stelen',f'''  // Ronde knoppen op een dun steeltje tussen de bladeren, 44 rondom (telling op foto 3)
  sketch knop_vorm on xz(38 mm) {{ p = ellipse(2.5 mm, 3.4 mm, center: [2.95 mm, 17.2 mm]) + ellipse(2.5 mm, 3.4 mm, center: [-2.95 mm, 17.2 mm]) + {steel(1)} + {steel(-1)} }}
  knop = extrude(knop_vorm, 22 mm)
  knoppen = spin(knop, count: 22, about: z)
'''+SNIJ+O,CREME,3,60,'schaal')
put('schaal_blad','schaal_blad',(CX,CY,209),-45)
# --- voetstukken: per ridder een dun, getrapt plaatje op een open bladconsole
VL=[(36.8,1.6),(36.8,7.4),(36.4,8),(35.4,8.3),(17,9.6)]
DR={-93:28}   # het middelste plaatje ligt met een platte kant naar de fotograaf (foto 3)
def plaatje(b):return ' + '.join(f'rect({b} mm, {b} mm, center: [{rot(33,0,a)[0]} mm, {rot(33,0,a)[1]} mm], turn: {a+DR.get(a,0)} deg)' for a in KH)
def smal(b,r0,r1):return ' + '.join(f'rect({r1-r0} mm, {b} mm, center: [{rot((r0+r1)/2,0,a)[0]} mm, {rot((r0+r1)/2,0,a)[1]} mm], turn: {a} deg)' for a in KH)
part('ridderbasis','Middenzuil, ridderbasis',rev('basis',[(0,0),(36.8,0),(37.6,.5),(37.6,1.1),(36.8,1.6),(15,1.6),(15,26),(0,26)])+f'''  // Per ridder een vierkant plaatje in dunne treden met scherpe randen (foto 3)
  sketch trede1 on xy(21.4 mm) {{ p = {plaatje(16)} + {smal(5,13.5,26)} }}
  treden1 = extrude(trede1, 1.3 mm)
  sketch trede2 on xy(22.6 mm) {{ p = {plaatje(20.6)} }}
  treden2 = extrude(trede2, 1.1 mm)
  sketch trede3 on xy(23.6 mm) {{ p = {plaatje(19)} }}
  treden3 = extrude(trede3, 0.8 mm)
  sketch vak_plan on xy(24.4 mm) {{ p = {boxes(33,6.3,6.3)} }}
  vakken = cut(vak_plan, depth: 2.2 mm)
'''+klik('onder','basis.bottom',PA)+klik('boven','basis.top',PB)+O+bed('basis.bottom'),GOUD,3,25,'ridderbasis')
part('ridderbasis_band','Middenzuil, donkere band, vloer en kern',f'''  // Gladde, licht hellende vloer met een smalle, teruggelegen kern
  sketch p on xz {{ q = polygon({pl([(15,1.6)]+VL+[(17,26),(15,26)])}) }}
  ring = revolve(p, axis: y)
  sketch rug_plan on xy(9 mm) {{ p = {smal(4.4,16.5,30.5)} }}
  ruggen = extrude(rug_plan, 12.4 mm)
  sketch arm_plan on xy(22.7 mm) {{ p = {smal(5,12,26)} }}
  armen = cut(arm_plan, depth: 1.3 mm)
'''+O,GRN,3,30,'ridderbasis')
bw=[]
def console(q,w=1,vol=True):   # open bladwerk in een vlak: q(opzij, uit, hoogte)
    v=[lm([q(0,0,8),q(0,.1,11),q(0,.6,14)],[1.9,1.4,1.5],b_(.3))]
    for s in(1,-1):
        v+=[lm([q(s*.3,0,8.9),q(s*2,.3,8.7),q(s*3.2,.5,9.5)],[1.5,1.2,1.1],b_(.25)),   # voetkrul
            lm([q(0,.4,12.6),q(s*2,.7,14.2),q(s*4.2*w,.6,13.6),q(s*5.4*w,.3,11.6),q(s*5.6*w,.2,9.4)],[1.1,1,1,1.1,1.4],b_(.2)),   # boog om de ronde opening
            lm([q(s*5.6*w,.2,9.4),q(s*6.8*w,1,11),q(s*8*w,1.2,10.8)],[1.2,1.9,.7],b_(.12)),lm([q(s*5.8*w,.3,9.6),q(s*7.4*w,.9,9.5),q(s*8.4*w,.9,8.8)],[1.1,1.7,.8],b_(.12)),   # omgekruld blad onderaan
            lm([q(0,.6,13.4),q(s*2.4,1.4,16),q(s*5,2.2,17.8),q(s*7*w,2.8,19)],[1.2,1,1.1,1.2],b_(.2)),   # tak naar de hoek
            lm([q(s*4.6*w,2.2,18),q(s*6.6*w,2.9,19.6),q(s*8.6*w,3.1,20.4)],[1.2,(2,1.8,2.2),.8],b_(.12)),lm([q(s*5.2*w,2.4,18),q(s*7.4*w,3,18.4),q(s*8.9*w,3,17.4)],[1.2,(2,1.8,2.1),.7],b_(.12)),   # drielobbig blad op de hoek
            lm([q(s*5.4*w,2.2,17.6),q(s*7*w,2.6,16.6),q(s*7.6*w,2.4,14.9)],[1.1,1.9,.7],b_(.12)),
            lm([q(s*5*w,2.2,17.4),q(s*5.4*w,2.2,16),q(s*6.4*w,2.2,15.4)],[1,1.5,.9],b_(.15))]
        if vol:v+=[lm([q(0,.7,14),q(s*1,1.4,17.2),q(s*2,2.4,20.6)],[1,.9,1],b_(.2)),lm([q(s*2,1.2,15.4),q(s*3.4,1.2,14.9),q(s*4.4,1.3,15.6)],[.9,1.2,.8],b_(.15))]
    if vol:
        for s in(-4.8,-2.4,0,2.4,4.8):v.append(bl_(q(s*w,3.6,20.8),1.4,b_(.1)))   # parelrij onder de plaat
    return v
def bij(a,d,s,z):   # d naar buiten en s opzij vanaf het midden van het plaatje, in de richting van het plaatje
    x,y=rot(33,0,a);dx,dy=rot(d,s,a+DR.get(a,0));return (round(x+dx,2),round(y+dy,2),z)
for a in KH:
    bw+=console(lambda s,u,z,a=a:bij(a,1.4+u,s,z),.95)
    for sg in(1,-1):bw+=console(lambda s,u,z,a=a,sg=sg:bij(a,-4.6+s,sg*(4.6+u),z),.55,False)
part('ridderbasis_blad','Middenzuil, open bladconsoles',beeld(bw,.2,.3).replace('figuur','bladwerk')+f'''  sketch vloer_vorm on xz {{ p = polygon({pl([(0,0),(36.8,0)]+VL+[(17,16),(0,16)])}) + rect(90 mm, 20 mm, center: [45 mm, 31.4 mm]) + rect(80 mm, 8 mm, center: [40 mm, 4 mm]) }}
  vloer = cut(vloer_vorm, axis: y)
  sketch rug_plan on xy(21.6 mm) {{ p = {smal(4.4,14,30.5)} }}
  ruggen = cut(rug_plan, depth: 14 mm)
'''+O,GOUD,4,60,'ridderbasis')
put('ridderbasis_blad','ridderbasis_blad',(CX,CY,118),-45)
part('ridderbasis_sier','Middenzuil, geschakelde cirkels',"""  // Dunne cirkels in elkaar, met korte dubbele staafjes en een druppel eronder (foto 3)
  sketch cirkel_vorm on xz(35 mm) { p = circle(d: 5.2 mm, center: [0, 4.7 mm]) - circle(d: 4.2 mm, center: [0, 4.7 mm]) + circle(d: 3.1 mm, center: [0, 4.7 mm]) - circle(d: 2.1 mm, center: [0, 4.7 mm]) + circle(d: 0.9 mm, center: [0, 4.7 mm]) }
  cirkel = extrude(cirkel_vorm, 4 mm)
  cirkels = spin(cirkel, count: 27, about: z)
  sketch schakel_vorm on xz(34.6 mm) { p = rect(3.5 mm, 0.45 mm, center: [4.25 mm, 5.3 mm]) + rect(3.5 mm, 0.45 mm, center: [4.25 mm, 4.3 mm]) }
  schakel = extrude(schakel_vorm, 4 mm)
  schakels = spin(schakel, count: 27, about: z)
  sketch binnen on xz { p = rect(36.8 mm, 14 mm, center: [18.4 mm, 5 mm]) }
  vrij = cut(binnen, axis: y)
  sketch buiten on xz { p = rect(20 mm, 14 mm, center: [47.15 mm, 5 mm]) }
  glad = cut(buiten, axis: y)
""".replace("+ circle(d: 0.9 mm, center: [0, 4.7 mm])","+ circle(d: 0.9 mm, center: [0, 4.7 mm]) + polygon([[-0.4 mm, 2.3 mm], [0, 1.65 mm], [0.4 mm, 2.3 mm]])")+O,GOUD,3,60,'ridderbasis')
# --- reservoir: diepe ronde buik, fijne parelrand, dichte bladranken, hoge donkere groef
RB=[(46.8,8.5),(49,9.7),(51,11.2),(52.6,12.9),(53.8,14.8),(54.4,16.2)];RI=dikte(RB,-1);RI[-1]=(53.4,16.2)
part('reservoir','Reservoir',rev('reservoir',[(0,0),(22,0),(26,.5),(33.6,2.9),(39,5.45)]+[RB[0]]+RI+[(52.35,16.4),(52.35,18.9),(50.4,18.9),(50.4,25),(0,25)])+klik('onder','reservoir.bottom',PA)+klik('boven','reservoir.top',PB)+O+bed('reservoir.top'),ZINK,3,15,'reservoir')
part('reservoir_rank_band','Reservoir, donkere band onder de groef',f'  sketch p on xz {{ q = polygon({pl(RB+RI[::-1])}) }}\n  ring = revolve(p, axis: y)\n'+O,GRN,3,30,'reservoir')
part('reservoir_band','Reservoir, donkere groef','  sketch p on xz { q = polygon([[50.4 mm, 18.9 mm], [51.2 mm, 18.9 mm], [51.2 mm, 24.9 mm], [50.4 mm, 24.9 mm]]) }\n  ring = revolve(p, axis: y)\n'+O,GRN,3,30,'reservoir')
part('reservoir_lijst','Reservoir, vergulde rand met fijne parels',f'''  sketch p on xz {{ q = polygon({pl([(52.4,16.45),(54.2,16.45)]+rol(55.2,16.45,18.9,7,.8)+[(52.4,18.9)])}) }}
  ring = revolve(p, axis: y)
  // 160 fijne parels
  sketch kraal_vorm on xz(54 mm) {{ p = circle(d: 1.2 mm, center: [0, 16.9 mm]) + circle(d: 1.2 mm, center: [2.16 mm, 16.9 mm]) }}
  kraal = extrude(kraal_vorm, 1.7 mm)
  kralen = spin(kraal, count: 80, about: z)
'''+O,GOUD,3,40,'reservoir')
LEN=[0]
for (x,y),(x2,y2) in zip(RB,RB[1:]):LEN.append(LEN[-1]+math.hypot(x2-x,y2-y))
def opb(d,s):   # punt op de band: d graden rondom, s van 0 (onder) tot 1 (boven)
    m=max(0,min(1,s))*LEN[-1];i=max(k for k in range(len(LEN)-1) if LEN[k]<=m or k==0);f=(m-LEN[i])/(LEN[i+1]-LEN[i])
    r=RB[i][0]+f*(RB[i+1][0]-RB[i][0])+.05;z=RB[i][1]+f*(RB[i+1][1]-RB[i][1]);a=math.radians(d)
    return (round(r*math.sin(a),2),round(-r*math.cos(a),2),round(z,2))
rk=[]
for k in range(18):   # liggende steel met om en om een groot, naar rechts wapperend blad en een ronde bloemkrul (foto 3), 18 maal
    q=lambda d,s,k=k:opb(20*k+d,s)
    rk+=[lm([q(-10,.42),q(-5,.45),q(0,.42),q(5,.45),q(10,.42)],[1]*5,b_(.12)),
         lm([q(-5.8,.46),q(-5.2,.66),q(-2.6,.84),q(1.4,.93)],[1.2,2.3,2.2,.6],b_(.1)),lm([q(-5,.6),q(-6.6,.62),q(-7.6,.52)],[1.4,1.2,.5],b_(.1)),
         lm([q(-4.4,.62),q(-4.2,.36),q(-3.5,.14)],[1.7,1.4,.6],b_(.1)),lm([q(-3.2,.74),q(-1.6,.7),q(-.6,.6)],[1.4,1.1,.5],b_(.1)),
         lm([q(-9.6,.42),q(-8.8,.22),q(-7.2,.2),q(-6.2,.4)],[.9,.9,.9,.8],b_(.1)),
         lm([q(1.2,.44),q(1.8,.68),q(3.4,.74),q(4.2,.58)],[.9,1.1,1.1,.6],b_(.1)),
         lm([q(6.6,.26),q(5.2,.46),q(4.9,.68),q(5.8,.86)],[1.2,1.9,1.7,1.9],b_(.15)),bl_(q(6.8,.9),2.1,b_(.1)),bl_(q(8.3,.84),2,b_(.1)),bl_(q(7.4,.74),1.6,b_(.1)),bl_(q(9.5,.92),1.3,b_(.1)),
         lm([q(5.4,.42),q(7.2,.2),q(9,.14),q(9.8,.26)],[1.4,1.2,1,.6],b_(.1))]
part('reservoir_rank','Reservoir, acanthusranken onder de rand',beeld(rk,.12,.28).replace('figuur','ranken')+f'''  sketch binnen on xz {{ p = polygon({pl([(0,0),(40,5.5)]+RB+[(54.4,30),(0,30)])}) }}
  vrij = cut(binnen, axis: y)
  sketch boven on xz {{ p = rect(80 mm, 20 mm, center: [40 mm, 26.1 mm]) }}
  bovenrand = cut(boven, axis: y)
  sketch buiten on xz {{ p = polygon({pl([(38,4)]+dikte(RB,.65)+[(54.4,30),(80,30),(80,4)])}) }}
  glad = cut(buiten, axis: y)
'''+O,CREME,3,60,'reservoir')
# leeuwenkop: krans van losse manen, zware wenkbrauw, diepe ogen, brede neus, wijd open bek
def L_(x,f,u):return (round(x,2),round(-(52.4+f),2),round(22+u,2))
def snede(*it):return '    cut(['+', '.join(i.strip() for i in it)+'])'
lk=[bl_(L_(0,.2,.1),(6.4,5.2,6.6),b_(.3))]
for k,(r0,r1,f0,f1,d) in enumerate([(2.3,3.95,1.9,.6,1.7)]*16+[(2.1,3.2,2.5,1.7,1.35)]*11):   # twee kransen van korte, spitse manen (ontwerptekening)
    a_=math.radians((22.5*k+90) if k<16 else (-20+22*(k-16)));q=lambda r,f,da=0:L_(r*math.cos(a_+da),f,r*math.sin(a_+da))
    lk.append(lm([q(r0,f0),q((r0+r1)/2,(f0+f1)/2+.45,.06),q(r1,f1,.14)],[d,round(d*.9,2),.5],b_(.08)))
lk+=[bl_(L_(0,2,.3),(4.4,3.4,4.8),b_(.3)),lm([L_(-1.9,2.5,1),L_(-1,3.4,1.55),L_(-.35,3.5,1.15)],[.7,.95,.7],P_+b_(.15)),
     snede(bl_(L_(1,3.7,.55),(1.25,1.4,.95)))[:-1]+b_(.12)+')',snede(bl_(L_(-1,3.7,.55),(1.25,1.4,.95)))[:-1]+b_(.12)+')',bl_(L_(1,3.05,.5),.75,P_+b_(.05)),
     lm([L_(0,3.2,1.2),L_(0,3.8,.2),L_(0,4.3,-.35)],[.9,1.1,1.35],b_(.15)),bl_(L_(.72,3.6,-.85),(1.6,1.7,1.15),P_+b_(.15)),
     snede(bl_(L_(0,3.9,-2.15),(2.7,5.6,2)))[:-1]+b_(.1)+')',
     lm([L_(-1.55,2.5,-1.7),L_(-.95,3.3,-2.95),L_(0,3.6,-3.3),L_(.95,3.3,-2.95),L_(1.55,2.5,-1.7)],[.8,.95,1.1,.95,.8],b_(.12)),lm([L_(0,3,-3.4),L_(0,2.4,-4.3)],[1.4,.6],b_(.2))]
part('leeuwenkop','Leeuwenkop met open bek, in de groef van het reservoir',beeld(lk,.3,.2)+"""  sketch binnen on xz { p = polygon([[0, 10 mm], [55.7 mm, 10 mm], [55.7 mm, 18.2 mm], [54.6 mm, 19.05 mm], [51.2 mm, 18.95 mm], [51.2 mm, 24.9 mm], [56 mm, 24.9 mm], [56 mm, 32 mm], [0, 32 mm]]) }
  vrij = cut(binnen, axis: y)
"""+O,GOUD,4,100,'reservoir')
# deksel: twee gladde ronde lijsten, effen kap, lage ronde ring met vier gegroefde vierkante poten en een golvend blad
GV=[(-2.7,-2.7),(-1.5,-2.7),(-1.2,-2.1),(-.6,-2.1),(-.3,-2.7),(.3,-2.7),(.6,-2.1),(1.2,-2.1),(1.5,-2.7)]
PT=[];
for h in range(4):PT+=[rot(x,y,90*h) for x,y in GV]
def bijpoot(P,m=1):
    U=[]
    for i in range(4):
        cx,cy=rot(14.6,0,45+90*i);U.append('polygon('+pl([(round(cx+rot(x*m,y*m,45+90*i)[0],3),round(cy+rot(x*m,y*m,45+90*i)[1],3)) for x,y in P])+')')
    return ' + '.join(U)
VK=lambda h:[(-h,-h),(h,-h),(h,h),(-h,h)]
GOLF=lambda r,d,n=12:'polygon('+pl([(round((r+d*math.cos(math.radians(n*t)))*math.cos(math.radians(t)),3),round((r+d*math.cos(math.radians(n*t)))*math.sin(math.radians(t)),3)) for t in range(0,360,5)])+')'
part('deksel','Deksel met rond tafeltje',rev('deksel',[(0,0),(54.4,0)]+rol(55.6,0,2.2,6,1.2)[1:]+rol(54.8,2.2,4,6,1)[1:]+[(42,9.8),(30,15.4),(22.6,18.2),(22.6,18.6)]+rol(22.8,18.6,20.4,4,.8)[1:]+[(10,20.4),(10,21.4),(8.6,22),(6.6,23.2),(5.8,25),(7.6,26.4),(8.6,27.6),(7.6,29),(6,30),(6.8,32.4),(9,34),(9,36),(0,36)])+f'''  // Vulopening achter de maagd (reconstructie)
  sketch vulhals_plan on xy(9.8 mm) {{ p = circle(d: 9.4 mm, center: [{rot(33,0,115)[0]} mm, {rot(33,0,115)[1]} mm]) }}
  vulhals = extrude(vulhals_plan, 6.4 mm)
  sketch vulgat_plan on xy(16.2 mm) {{ p = circle(d: 4.9 mm, center: [{rot(33,0,115)[0]} mm, {rot(33,0,115)[1]} mm]) }}
  vulgat = cut(vulgat_plan, depth: 16.3 mm)
  sketch voet_plan on xy(20 mm) {{ p = {bijpoot(VK(3.4))} }}
  voeten = extrude(voet_plan, 2 mm)
  sketch poot_plan on xy(21.8 mm) {{ p = {bijpoot(PT)} }}
  poten = extrude(poot_plan, 11.6 mm)
  sketch kop_plan on xy(33.2 mm) {{ p = {bijpoot(VK(3.2))} }}
  koppen = extrude(kop_plan, 1.8 mm)
  sketch onderblad_plan on xy(34.8 mm) {{ p = {GOLF(18.2,.6)} }}
  onderblad = extrude(onderblad_plan, 1.2 mm)
  sketch blad_plan on xy(35.8 mm) {{ p = {GOLF(18.6,.9)} }}
  blad = extrude(blad_plan, 2.2 mm)
'''+klik('onder','deksel.bottom',PB)+klik('boven','blad.top',[(0,0)])+O+bed('deksel.bottom'),ZINK,3,20)

# ===== ridders, tweede verfijning (foto 3): strak lijf, gladde rok met diepe plooien opzij, spitse schoenen, eigen gezichten
def snede(*it):return '    cut(['+', '.join(i.strip() for i in it)+'])'
def groep(it,extra=''):return '    group([\n'+',\n'.join(it)+f'\n    ]{extra})'
LM_,BL_=lm,bl_
def ridder4(soort,kop,stand,zij,tw,arms,benen,voor,zw=None):
    """kop = hoofd (opzij, voor, hoogte); stand = (omlaag, draai, scheef); zij, tw = lijf opzij en gedraaid;
    arms = per kant elleboog, hand; benen = per kant (voet opzij, voet diepte, teen opzij, knie diepte); voor = kant van het voorste been"""
    t=math.radians(tw)
    def T(x,y,z):
        q=max(0,min(1,(z-46)/15));a=t*q
        return (round(x*math.cos(a)-y*math.sin(a)+zij*q,2),round(x*math.sin(a)+y*math.cos(a),2),round(z,2))
    # houding: heupen naar achteren en opzij, zodat het lijf vanaf de heup voorover helt
    G=[1];bu=lambda z:max(0,min(1,(z-5)/40)) if z<=46.5 else max(0,1-(z-46.5)/15)
    def wp(p):return (round(p[0]-voor*1.1*bu(p[2]),2),round(p[1]+2.7*bu(p[2]),2),p[2]) if G[0] else p
    lm=lambda q,*a:LM_([wp(p) for p in q],*a);bl_=lambda q,*a:BL_(wp(q),*a)
    r=[]
    # rok als eigen groep: glad vlak over het voorste dijbeen, smalle diepe plooien opzij en achter, zoom iets ongelijk
    rok=[lm([(0,0,12),(0,0,18),(0,0,28),(0,.1,38),(0,0,47)],[(18.4,16.4,8),(17.8,15.8,8),(15.6,13.2,10),(13.2,10.8,10),(11.4,8.6,3)],b_(.5)),
         lm([(voor*2.4,-1.6,41),(voor*3.2,-4.2,29),(voor*3.6,-5.4,15)],[(6.4,6,6),(7.6,7.8,8),(7.4,7.4,8)],b_(2))]
    import random;R_=random.Random({'links':3,'midden':8,'rechts':5}.get(soort,11));a_=-88+voor*26+26
    eind=a_+308;gl=[]
    while a_<eind:   # de groeven volgen het vlak van de rok; boven lopen ze dood
        h=R_.uniform(37,42);w=R_.choice((1.6,2,2.4));sw=R_.uniform(-3,3)
        gl.append(lm([(*el(6.6,5.4,a_+sw),h),(*el(7.5,6.2,a_+sw*.6),31),(*el(8.5,7.3,a_+sw*.3),24),(*el(9.2,8.2,a_),15)],[.3,w,round(w*1.2,2),round(w*1.35,2)]));a_+=R_.choice((13,15,18,21))
    for a2,h in((-90+voor*4,24),(-90-voor*9,30),(-90+voor*26,27)):gl.append(lm([(*el(8.4,9.4,a2),h),(*el(9.2,10.6,a2),21),(*el(9.6,11.6,a2),15)],[.3,1.1,1.6]))
    rok+=['    cut([\n'+',\n'.join(gl)+'\n    ], on_surface: 0, blend: 0.25 mm)',snede(bl_((.6,0,12.6),(44,44,10.6)))]
    r.append(groep(rok))
    for sg,(x,fy,uit,ky) in((1,benen[0]),(-1,benen[1])):   # lange dunne benen, smalle enkel, lange puntschoen
        x*=sg;v=lambda s,z,x=x,fy=fy,uit=uit:(round(x+uit*s/8,2),round(fy-s*math.sqrt(max(.1,1-(uit/8)**2)),2),z)
        r+=[lm([(sg*2.9,round(ky*.7,2),21),(round(x*.5+sg*1.45,2),ky,15.4),(x,round((ky+fy)/2+.8,2),10.6),(x,round(fy+.25,2),6),(x,fy,3.6)],[4.4,(3.7,3.9,4),(3.5,3.9,5),2.4,2.3],b_(.5)),
            lm([v(-1.1,2.6),v(1.4,3),v(4,2.5),v(6.6,2.2),v(8.4,2)],[(2.6,2.6,2.2),(2.8,2.8,2.4),(2.8,2.8,1.8),(1.7,1.7,1.2),(.8,.8,.8)],b_(.4)),
            lm([(round(x+1.35*math.cos(q),2),round(fy+1.35*math.sin(q),2),4.7) for q in(0,1.05,2.1,3.14,4.2,5.24,0)],[.8]*7,b_(.12))]
    # gordel dun en laag, heupstuk aansluitend
    r.append(lm([(*el(5.75,4.4,a_),46.3) for a_ in range(0,361,20)],[(.9,.9,1.5)]*19,b_(.12)))
    # glad strak wambuis: smalle taille, borst, dan een ronde gebogen bovenrug vlak onder de lijst
    r+=[lm([T(0,0,46.6),T(0,-.2,49.4),T(0,-.7,54),T(0,-1.4,57.6)],[(11,8.4,4),(10.6,8.2,6),(12.6,9.6,8),(13.6,10,8)],b_(1)),
        lm([T(0,-.6,58.6),T(0,-3.2,62.2),T(0,-6.4,62.4)],[(13.4,9.6,8),(12.8,9.4,8),(10.4,7.6,7)],b_(1.8)),
        lm([T(-5.4,-3,60),T(0,-3.6,61.2),T(5.4,-3,60)],[(5.4,6,5.6),(7,7,6.6),(5.4,6,5.6)],b_(1.4))]
    for sg,(e0,h0) in((1,arms[0]),(-1,arms[1])):   # nauwe mouwen, scherpe elleboog, manchet, hand met vingers op de heup
        sh=T(sg*6.6,-2.8,59.8);e_=(sg*e0[0],e0[1],e0[2]);h_=(sg*h0[0],h0[1],h0[2]);tus=lambda a,b,f:tuple(round(p+(q-p)*f,2) for p,q in zip(a,b))
        r+=[lm([sh,tus(sh,e_,.55),e_],[(4.8,5,4.8),3.9,2.7],b_(.7)),lm([e_,tus(e_,h_,.4),h_],[2.7,3,2],b_(.2)),bl_(tus(e_,(sg*(e0[0]+1),e0[1]+.5,e0[2]),.5),2.1,b_(.3)),
            lm([tus(e_,h_,.66),tus(e_,h_,.82)],[2.7,3],b_(.1)),lm([tus(e_,h_,.62),tus(e_,h_,.63)],[2.95,2.95],b_(.05)),
            lm([h_,(round(h_[0]-sg*.2,2),round(h_[1]-.6,2),round(h_[2]-2.4,2))],[(1.9,2.4,2),(1.9,3.6,2.2)],b_(.25)),
            lm([(h_[0],round(h_[1]+1,2),round(h_[2]-1,2)),(round(h_[0]-sg*.6,2),round(h_[1]+2.8,2),round(h_[2]-2.2,2))],[1.3,1],b_(.15))]
        for k in range(4):
            y=h_[1]-2.1+1.05*k;r.append(lm([(round(h_[0]-sg*.1,2),round(y,2),round(h_[2]-2.8,2)),(round(h_[0]+sg*.35,2),round(y-.35,2),round(h_[2]-4.4,2)),(round(h_[0]+sg*.3,2),round(y-.6,2),round(h_[2]-6+.5*abs(k-1.3),2))],[1.15,1.05,.85],b_(.08)))
    H=hoofd(kop,*stand);G[0]=0
    r.append(lm([T(0,-6,62.6),H(0,-2.6,-2)],[(6.4,6,6),4.8],b_(.9)))
    # gezicht: diepe oogkassen, zware oogleden, lange neus, mondhoeken omlaag; de binnenkant van de wenkbrauw staat hoog
    smal_=soort in('rechts','links')
    h=[bl_(H(0,-.6,1.4),(7.8,9,8.6),b_(.5)),lm([H(0,1.2,1.8),H(0,1.6,-1),H(0,1.8,-3.3)],[(6.8,6.6,6),(5.9 if smal_ else 6.3,6.4,5),(4.3,5,3.2)],b_(.6)),
       lm([H(-3,2.9,1),H(-1.5,4.2,1.9),H(0,4.4,1.5),H(1.5,4.2,1.9),H(3,2.9,1)],[1,1.35,1.2,1.35,1],b_(.35)),   # wenkbrauwboog
       lm([H(0,4.2,1.4),H(0,5,0),H(0,5.5,-1.1)],[1.2,1.45,1.5],b_(.35)),bl_(H(0,4.8,-1.15),(2.3,1.6,1.2),b_(.3))]
    for s in(1,-1):h+=[bl_(H(s*2.2,3.1,-.7),(1.9,2,1.5),b_(.6)),snede(bl_(H(s*1.6,4.9,.45),(2,2.6,1.5)))[:-1]+b_(.25)+')']+([snede(bl_(H(s*2.7,3.9,-2.2),(1.6,2,2)))[:-1]+b_(.6)+')'] if smal_ else [])
    for s in(1,-1):h+=[bl_(H(s*1.5,3.3,.35),1.5,b_(.08)),lm([H(s*.8,4,.75),H(s*1.6,4.1,.75),H(s*2.5,3.5,.3)],[.6,.75,.6],b_(.12))]
    h.append(bl_(H(0,4.5,-3),(1.7,1,.8),b_(.2)))
    def lok(L,d):h.append(lm([H(*q) for q in L],d,b_(.12)))
    def snor(w,z=-1.9):
        for s in(1,-1):lok([(s*.2,4.7,z),(s*w*.55,4.35,z-.5),(s*w,3.1,z-1.7)],[1,1.3,.8])
    def baard(t,L):   # volle baard als een geheel, met lokken erin
        h.append(lm([H(0,1.4,-2.6),H(0,2.3,-4.2),H(0,2.5,-t)],[(6,4.6,3),(5,4.2,3.2),(1.6,1.6,1.6)],b_(.5)))
        for i,x in enumerate(L):
            g=(.3,-.3)[i%2];lok([(x,3.1-.16*x*x,-2.6-.1*abs(x)+.55*max(0,abs(x)-1.6)),(x*.95+g,4-.2*x*x,-4),(x*.6-g,3.6-.2*x*x,-5.2),(x*.3,3,-t-.6)],[1,1.35,1.2,.6])
    if soort=='links':   # stoffen muts, snor en puntbaard, kap die op de schouders valt
        h+=[bl_(H(0,-1.2,2.3),(9.2,10,6.8),b_(.3)),lm([H(4*math.sin(math.radians(q)),-1+4.4*math.cos(math.radians(q)),2.6-.4*math.cos(math.radians(q))) for q in range(0,361,30)],[(1.5,1.5,2)]*13,b_(.45)),
            lm([H(.4,-1.6,3.9),H(.9,-4.4,3.7),H(1.4,-6,2)],[(6,5,2.8),(5,3.6,3),(2.6,2.2,2.2)],b_(1.4))]   # een slappe muts met een vouw die naar achteren valt
        snor(2.7)
        baard(6.8,(-2.2,-1.1,0,1.1,2.2))
        h.append(lm([H(0,-2.6,1.6),H(0,-3.9,-1.6),H(0,-4.6,-4.8)],[(8.2,3.4,4),(8.6,3.4,4.4),(8.4,3.4,3.4)],b_(1)))
    elif soort=='midden':   # hoofd diep gebogen in een nauwe kap; dikke, gelaagde rol om de hals
        h+=[groep([bl_(H(0,-1,1.3),(9.6,10,10)),snede(bl_(H(0,5.4,-.5),(7.2,8.6,8.4)))],b_(.1))]
        snor(2.2)
        baard(5,(-1.7,-.6,.6,1.7))
        h.append(lm([H(4.1*math.sin(math.radians(q)),2.7-.5*abs(math.sin(math.radians(q))),-.2+4.6*math.cos(math.radians(q))) for q in range(-130,131,26)],[1.3]*11,b_(.2)))   # zoom van de kap
        for z0,R,d in((-3.1,5.4,1.9),(-4.6,5.9,2.3),(-6,6.2,2.7)):h.append(lm([H(R*math.sin(math.radians(q)),-.8+.95*R*math.cos(math.radians(q)),z0-2.9*math.cos(math.radians(q))) for q in range(0,361,24)],[d]*16,b_(.3)))   # ronde, zachte rollen om de hals
    else:   # golvend haar met pony, ingevallen wangen, volle krulbaard
        h+=[bl_(H(0,-1.4,1.9),(8.8,9,8.8),b_(.25))]
        for i,q in enumerate(range(-160,161,20)):
            s_,c_=math.sin(math.radians(q)),math.cos(math.radians(q));g=(.75,-.7)[i%2]
            if abs(q)<50:lok([(.6*s_,-.6,6.3),(2.6*s_+g*.5,1.6+.8*c_,5.7),(3.6*s_,3.4*c_+.6,4),(3.4*s_+g,3.6*c_+.7,2.5)],[1.2,1.8,1.7,.8])
            else:lok([(.6*s_,-1+.4*c_,6.2),(3.5*s_,-1+3.2*c_,4.8),(4.7*s_+g*c_,-1+4.3*c_,2.4),(4.9*s_-g*c_,-1+4.4*c_,0),(4.7*s_+g*c_,-1+4.2*c_,-2.4)],[1.2,1.8,1.8,1.7,1])
        snor(2.7)
        baard(7.4 if soort=='rechts' else 6,(-2.9,-2,-1,0,1,2,2.9))
    r.append(groep(h,b_(.5)));G[0]=1
    if soort=='links':   # kaplap: glad doek in een punt over de borst
        r+=[lm([T(-6.2,-1.6,63.2),T(-4.8,-6.4,60.6),T(-1.4,-8.2,57.2),T(0,-7.6,55),T(1.4,-8.2,57.2),T(4.8,-6.4,60.6),T(6.2,-1.6,63.2)],[(2,3.4,3.4),(2,2.6,4.4),(2.4,1.8,4.4),(1.6,1.4,2.4),(2.4,1.8,4.4),(2,2.6,4.4),(2,3.4,3.4)],b_(.3)),
            lm([T(-6.8,-.6,63.6),T(0,.6,65.4),T(6.8,-.6,63.6)],[(2.4,4.4,3),(3,5,3),(2.4,4.4,3)],b_(.4))]
    elif soort=='midden':   # breed doek onder de rol, knopenrij
        r+=[lm([T(-6.4,-3.6,62.6),T(-4.4,-7.2,59.8),T(0,-8,57.8),T(4.4,-7.2,59.8),T(6.4,-3.6,62.6)],[(2.8,3.4,3.4),(3,3,3.6),(3.4,2.6,3.6),(3,3,3.6),(2.8,3.4,3.4)],b_(.6))]
        for i in range(5):z=48.2+1.75*i;r.append(bl_(T(.9,-4.35-.095*(z-48)**1.15,z),1.15,b_(.06)))
    else:   # halsdoek in losse plooien
        for z,d,y in((61.6,1.5,-6.6),(60.2,1.3,-6.9),(59,1.1,-6.8)):r.append(lm([T(-5.4,-3.4,z+1.8),T(-3.2,y+.6,z+.4),T(0,y-.4,z-.9),T(3.2,y+.6,z+.4),T(5.4,-3.4,z+1.8)],[d]*5,b_(.15)))
        if soort=='rechts':r.append(lm([(*el(7.05,5.55,a_,0,.05),38.4) for a_ in range(0,361,20)],[(.7,.7,.8)]*19,b_(.1)))
    if zw:   # klein stomp zwaardje, massief aan de rok vast
        p=lambda a_,z,u:tuple(round(v,2) for v in(*el(5.8+(46-z)*.13+u,4.6+(46-z)*.09+u,a_),z))
        r+=[lm([p(zw,42,.9),p(zw,25,1)],[1.8,1.8],b_(.2)),lm([p(zw-13,39.6,1),p(zw+13,39.6,1)],[1.5,1.5],b_(.15)),lm([p(zw,42,.9),p(zw,44.4,1)],[1.5,1.8],b_(.15))]
    return r
MIDDRAAI=16   # de camera van foto 3 staat 28 graden naar rechts van deze ridder
MIDBENEN=((3.2,-2.4,3.6,-3.4),(3.7,2.4,-3.4,1))
RECHTSBENEN=((3.6,2.4,4.6,1),(3.5,-2.6,-3.4,-3.4))
RID4=[('ridder_links','Ridder links op de foto','links',(-.6,-14.4,64.2),(44,-8,0),0,4,(((12,3,56),(6.6,1,47.6)),((11.6,2,55.6),(6.5,.4,47.4))),((3.2,4.2,2.6,2),(3.4,-2.2,1,-3.6)),-1,18),
 ('ridder_midden','Ridder midden op de foto','midden',(-2.2,-14.2,65.8),(50,MIDDRAAI,5),-.6,-4,(((13.6,1.6,57),(6.8,.8,47.4)),((11.4,1.6,56),(6.6,.6,47.2))),MIDBENEN,1,4),
 ('ridder_rechts','Ridder rechts op de foto','rechts',(4.8,-14,64.6),(34,8,-8),1.6,-8,(((12,2,56.4),(6.8,.6,47)),((12.8,1.4,57.4),(6.7,-.6,47.4))),RECHTSBENEN,-1),
 ('ridder_achter','Ridder achter, niet op de foto','achter',(-3,-14,64.6),(44,-12,6),-.8,6,(((12.2,2,56.6),(6.8,.6,47.2)),((12.2,2.2,57),(6.8,.4,47.2))),((2.8,-2.2,.8,-3.6),(3.8,4,3.2,1.8)),1)]
for nm,ti,*a_ in RID4:
    part(nm,ti,'  // De middenzuil draagt de schaal; de ridder bukt er alleen onder. '+('Het zwaardje is een stompe, massieve vorm aan de rok' if len(a_)>8 else 'Geen wapen')+'\n'+beeld(ridder4(*a_),.5,.22)+'''  // Bovenste trede van het voetstuk
  sketch voet_plan on xy { p = rect(17.4 mm, 17.4 mm, turn: '''+str(28 if nm=='ridder_midden' else 0)+''' deg) }
  voet = extrude(voet_plan, 1.6 mm)
  // Klein steuntje op de rug, onder de lijst en van buiten niet te zien
  sketch steun_plan on xy(60 mm) { p = circle(d: 3 mm, center: [0, -3 mm]) }
  steun = extrude(steun_plan, 6.4 mm)
  // Vrij van de ronde lijsten onder de schaal
  sketch lijstvorm on xz(-33 mm) { p = polygon([[0 mm, 56 mm], [23.6 mm, 56 mm], [23.6 mm, 58.3 mm], [24.6 mm, 60.8 mm], [27.4 mm, 63 mm], [32 mm, 64.6 mm], [37.8 mm, 65 mm], [37.8 mm, 66.4 mm], [40.6 mm, 66.4 mm], [41.9 mm, 69 mm], [42.9 mm, 71 mm], [43.2 mm, 72.6 mm], [47 mm, 73.2 mm], [52 mm, 75 mm], [52 mm, 95 mm], [0 mm, 95 mm]]) }
  afsnijden = cut(lijstvorm, axis: y)
  sketch pen_plan on xy(-1.9 mm) { p = rect(6 mm, 6 mm) }
  pen = extrude(pen_plan, 2.1 mm)
'''+O+'  frame print_bed = place(pen.bottom, at: [0, 0])\n',GOUD,4,80)

# ===== watercircuit: reconstructie. De bronnen noemen alleen het reservoir (300 l), drie spuitkoppen, drie kommen en opvang in het voetstuk
REC='  // Reconstructie: hiervan is geen afbeelding of beschrijving bekend\n'
# --- aanvoer: reservoir en wapenkern zijn samen een holle tank boven de spuitkoppen
RUW=[(0,0),(22,0),(26,.5),(33.6,2.9),(39,5.45)]
HOL=[(15.6,3.4),(33,6.2),(47.8,19.5),(47.8,25.1),(15.6,25.1)]
part('reservoir','Reservoir, hol',rev('reservoir',RUW+[RB[0]]+RI+[(52.35,16.4),(52.35,18.9),(50.4,18.9),(50.4,25),(0,25)])+f"""  // De ruimte voor het water is open aan de bovenkant; het deksel sluit haar af. Het midden blijft vol voor de klikpennen
  sketch holte_vorm on xz {{ p = polygon({pl(HOL)}) }}
  holte = cut(holte_vorm, axis: y)
  // Vier geulen naar de buis in het midden, die in de wapenkern uitkomt
  sketch geul_plan on xy(7.2 mm) {{ p = rect(36 mm, 3 mm) + rect(3 mm, 36 mm) }}
  geulen = cut(geul_plan, depth: 3.9 mm)
  sketch buis_plan on xy(7.2 mm) {{ p = circle(d: 6 mm) }}
  buis = cut(buis_plan, depth: 7.3 mm)
"""+klik('onder','reservoir.bottom',PA)+klik('boven','reservoir.top',PB)+O+bed('reservoir.top'),ZINK,3,15,'reservoir')
part('wapenkern','Wapenkern, hol',rev('kern',[(0,0),(27,0),(27,3),(24,8),(21,30),(20.5,45),(24,48),(24,51),(0,51)])+"""  // Drie ronde steunkegels voor de wapenschilden, van voren niet te zien
  sketch steun_vorm on xz(14 mm) { c = circle(d: 31 mm, center: [0, 20 mm]) }
  steun = extrude(steun_vorm, 13.5 mm, draft: 35 deg)
  steunen = spin(steun, count: 3, about: z)
  // Holte voor het water, met schuine wanden die zonder steun te printen zijn
  sketch holte_vorm on xz { p = polygon([[0, -0.1 mm], [2.5 mm, -0.1 mm], [2.5 mm, 12 mm], [6 mm, 12.6 mm], [13.4 mm, 16 mm], [13.4 mm, 28 mm], [3 mm, 39 mm], [3 mm, 51.1 mm], [0, 51.1 mm]]) }
  holte = cut(holte_vorm, axis: y)
  // Liggende klikgaten voor de drie wapens
  sketch zij_vorm on xz(27.5 mm) { c = circle(d: 5.3 mm, center: [0, 20 mm]) }
  zij = cut(zij_vorm, depth: 10.5 mm)
  sketch zijgroef_vorm on xz(21.1 mm) { c = circle(d: 5.9 mm, center: [0, 20 mm]) }
  zijgroef = cut(zijgroef_vorm, depth: 2 mm)
  zijgaten = spin(zij, count: 3, about: z)
  zijgroeven = spin(zijgroef, count: 3, about: z)
"""+klik('onder','kern.bottom',PB)+klik('boven','kern.top',PA)+O+bed('kern.bottom'),ZINK,3,20)
def goten(b,sp,mid=True):   # plattegrond van de aanvoer: stam, boog en drie armen
    def arm(h,r0,r1):x,y=rot((r0+r1)/2,0,h);return f'rect({round(r1-r0,2)} mm, {b} mm, center: [{x} mm, {y} mm], turn: {h} deg)'
    s=f'((circle(r: {round(22+b/2,2)} mm) - circle(r: {round(22-b/2,2)} mm)) & polygon({pl([(0,0),(-40,-40),(0,-60),(40,-40)])})) + {arm(-90,0,48.4+sp)} + {arm(-45,21,48.4+sp)} + {arm(-135,21,48.4+sp)}'
    return s+(f' + circle(r: {4+sp} mm)' if mid else '')
part('toevoer','Aanvoer naar de drie spuitkoppen',REC+f"""  // Ligt verzonken in de schaal: een stam, een boog en drie goten, met een tuit die in de wapenkern steekt
  sketch plan on xy {{ p = {goten(3,0)} }}
  goot = extrude(plan, 2.8 mm)
  sketch tuit_plan on xy(2.6 mm) {{ p = circle(d: 4.6 mm) }}
  tuit = extrude(tuit_plan, 7 mm)
  sketch geul_plan on xy(2.8 mm) {{ p = {goten(1.4,-1,False)} }}
  geul = cut(geul_plan, depth: 1.5 mm)
  sketch gat_plan on xy(9.6 mm) {{ p = circle(d: 2.4 mm) }}
  gat = cut(gat_plan, depth: 8.3 mm)
"""+O+bed('goot.bottom'),ZINK,4,60)
part('schaal','Leeuwenschaal',rev('schaal',[(0,0)]+RING+[BUIK[0]]+BIN+[(55.4,19.2),(55.4,24),(0,24)])+f"""  // Vakjes voor de drie dierenkoppen
  sketch draakvak on schaal.top {{ v = rect(4.3 mm, 4.3 mm, center: [0, -51 mm]) + rect(4.3 mm, 4.3 mm, center: [36.06 mm, -36.06 mm], turn: 45 deg) + rect(4.3 mm, 4.3 mm, center: [-36.06 mm, -36.06 mm], turn: 45 deg) }}
  draakgaten = cut(draakvak, depth: 3.3 mm)
  // Groef waar de aanvoer naar de spuitkoppen in ligt
  sketch toevoer_plan on xy(24 mm) {{ p = {goten(3.4,.2)} }}
  toevoergroef = cut(toevoer_plan, depth: 2.9 mm)
"""+klik('onder','schaal.bottom',PA)+klik('boven','schaal.top',PB)+O+bed('schaal.top'),ZINK,3,15,'schaal')
put('toevoer','toevoer',(CX,CY,230.15),-45)
part('vuldop','Vuldop in het deksel',REC+"""  sketch dop_plan on xy { p = circle(d: 8 mm) }
  dop = extrude(dop_plan, 1.6 mm)
  sketch greep_plan on xy(1.4 mm) { p = rect(6.4 mm, 1.8 mm, corner: 0.6 mm) }
  greep = extrude(greep_plan, 2.6 mm)
  sketch steel_plan on xy(-5 mm) { p = circle(d: 4.5 mm) }
  steel = extrude(steel_plan, 5.2 mm)
"""+O+bed('steel.bottom'),ZINK,3,60)
_vx,_vy=rot(33,0,70)   # achter de maagd, van de fotograaf af
put('vuldop','vuldop',(round(CX+_vx,3),round(CY+_vy,3),325.2),-45)
# --- terugweg: afvoer uit elke kom, buis door de etagere, schuine buis in de kast, opvangvat met kraan
part('afvoer','Afvoerbuis door de etagère',REC+"""  // Loopt door het hart van de etagere en houdt de kom op zijn plaats
  sketch buis_plan on xy { p = circle(d: 5 mm) - circle(d: 2.4 mm) }
  buis = extrude(buis_plan, 91.6 mm)
  // Een platte kant om hem liggend te printen
  plat = cut(above: xz(2.2 mm))
"""+O+'  frame print_bed = place(origin: [0, -2.2 mm, 45.8 mm], z: [0, -1, 0], x: [1, 0, 0])\n',ZINK,4,100)
VX,VY=66,64
SCHUIN={'vl':('linksvoor',[(-75,-75,71.5),(-30,-59,70.4),(26,-43,69),(40,-34,68.4),(46,-10,67.2),(52,28,65.4),(55,42,64.2)]),
        'vr':('rechtsvoor',[(75,-75,71.5),(75,-30,69),(74,20,65.8),(73,38,64.4)]),'al':('linksachter',[(-75,75,71.5),(-30,74,69),(20,71,65.8),(36,69,64.4)])}
for n_,(ti_,P) in SCHUIN.items():
    x0,y0,_z=P[0];L_p=[(round(x-x0,2),round(y-y0,2),z) for x,y,z in P];ex,ey,ez=L_p[-1];dx,dy=VX-P[-1][0],VY-P[-1][1];l=math.hypot(dx,dy);ux,uy=dx/l,dy/l
    part('afvoer_schuin_'+n_,f'Schuine buis van de kom {ti_}',REC+'  // Massief: een lange kromme holte is niet goed te printen. De beker vangt de afvoerbuis op\n'+beeld([lm(L_p,[4.6]*len(L_p),b_(.6)),lm([(ex,ey,ez),(round(ex+ux*3,2),round(ey+uy*3,2),round(ez-.6,2)),(round(ex+ux*4.6,2),round(ey+uy*4.6,2),round(ez-6,2))],[4.6,4.6,4.4],b_(.6))],.6,.4)+"""  sketch beker_plan on xy(69 mm) { p = circle(d: 9 mm) }
  beker = extrude(beker_plan, 9 mm)
  sketch beker_gat on xy(78 mm) { p = circle(d: 5.6 mm) }
  bekerholte = cut(beker_gat, depth: 6 mm)
"""+O+bed('beker.top'),ZINK,3,60)
    put('afvoer_'+n_,'afvoer',(x0,y0,75.2));put(f'afvoer_{n_}_schuin','afvoer_schuin_'+n_,(x0,y0,0))
part('opvangvat','Opvangvat in de kast',REC+rev('vat',[(0,0),(33.4,0),(34,.6),(34,14),(34.8,14.8),(34.8,15.4),(34,16.2),(34,35),(34.8,35.8),(34.8,36.4),(34,37.2),(34,49),(35.2,50.2),(35.2,51.6),(34.8,52),(32.4,52),(32.4,2.4),(31.6,1.6),(0,1.6)])+"""  // Gat voor de aftapkraan, laag aan de achterkant
  sketch kraan_vorm on xz(-30 mm) { p = circle(d: 3 mm, center: [0, 5 mm]) }
  kraangat = cut(kraan_vorm, depth: 6 mm)
"""+O+bed('vat.bottom'),ZINK,3,40)
put('opvangvat','opvangvat',(VX,VY,8))
part('aftapkraan','Aftapkraan',REC+"""  // Kraantje met een plat handvat; de pen steekt in het opvangvat
  sketch pen_vorm on xz { p = circle(d: 2.8 mm) }
  pen = extrude(pen_vorm, 1.7 mm)
  sketch huis_vorm on xz(1.6 mm) { p = circle(d: 4.4 mm) }
  huis = extrude(huis_vorm, 5 mm)
  sketch tuit_plan on xy(-3.6 mm) { p = circle(d: 2.8 mm, center: [0, -5 mm]) }
  tuit = extrude(tuit_plan, 3.6 mm)
  sketch steel_plan on xy { p = circle(d: 2 mm, center: [0, -4 mm]) }
  steel = extrude(steel_plan, 4 mm)
  sketch greep_plan on xy(3.6 mm) { p = rect(6.4 mm, 1.8 mm, center: [0, -4 mm], corner: 0.6 mm) }
  greep = extrude(greep_plan, 1.4 mm)
"""+O+bed('tuit.bottom'),ZINK,4,100)
put('aftapkraan','aftapkraan',(VX,VY+32.4,13),180)
