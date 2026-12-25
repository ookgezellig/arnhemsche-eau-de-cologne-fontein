# Figuren en versieringen; wordt aangeroepen door deel2_opbouw.py
NL=json.load(open(HIER+'nederlandse-leeuw.json'))
def klikrug(n,z):   # liggend klikgat in de rug (y=0), as langs y
    return f'''  // Liggend klikgat in de rug
  sketch {n}_vorm on xz(10.5 mm) {{ c = circle(d: 5.3 mm, center: [0, {z} mm]) }}
  {n} = cut({n}_vorm, depth: 10.5 mm)
  sketch {n}_groef_vorm on xz(8.4 mm) {{ c = circle(d: 5.9 mm, center: [0, {z} mm]) }}
  {n}_groef = cut({n}_groef_vorm, depth: 2 mm)
'''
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
part('wapen_nl_goud','Wapen van Nederland',lijf(KROON,LEEUW2+HOUD)+lang(20)+O+bed('voet.bottom'),GOUD,4,40,'wapen_nl')
part('wapen_nl_blauw','Wapen van Nederland, veld',f'''  sketch veld_plan on xz(11.6 mm) {{
    veld = {VELD}
    leeuw = polygon({pl(NL['leeuw'])}){gaten}
    l = leeuw{minus}
    blokjes = {BL}
    v = veld - l - blokjes
  }}
  veldlaag = extrude(veld_plan, 0.8 mm)
'''+O,BLAUW,4,40,'wapen_nl')
part('wapen_nl_rood','Wapen van Nederland, kroon en spreuk',f'''  sketch kap_plan on xz(10.8 mm) {{ k = polygon({pl(KAP)}) + polygon({pl(KAPL)}) }}
  kappen = extrude(kap_plan, 0.5 mm)
  sketch spreuk_plan on xz(13 mm) {{ t = text("JE MAINTIENDRAI", height: 3.2 mm, font: bold, at: [0, 1.7 mm], align: center) }}
  spreuk = extrude(spreuk_plan, 0.7 mm)
'''+O,ROOD,4,40,'wapen_nl')
top=FI[0][1];w=FI[1][0]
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
_s=SCH;SCH=f'polygon({pl(KSH)})'
part('wapen_keulen_goud','Wapen van Keulen',lijf('',KRUL+f'''  sketch kronen_plan on xz(11.5 mm) {{ k = {KRN} }}
  kronen = extrude(kronen_plan, 1.4 mm)
''')+lang(20)+O+bed('voet.bottom'),GOUD,4,40,'wapen_keulen')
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
def ridder(soort,lean,tw,rol,kop,hoofdstand,arms,stap,zw=None):
    """soort: 'kap' = maliënkap tot op de schouders, 'kraag' = brede kraag, kort haar en baard, 'baard' = kort haar en volle baard"""
    t=math.radians(tw)
    def T(x,y,z):   # voorover buigen, draaien en een schouder hoger vanaf de taille
        q=max(0,min(1,(z-41)/17));y=y-lean*q**1.25;a=t*q
        return (round(x*math.cos(a)-y*math.sin(a),2),round(x*math.sin(a)+y*math.cos(a),2),round(z+rol*q*x/7+3.2*q,2))
    r=[]
    for sg,(ky,fy,out) in((1,stap[0]),(-1,stap[1])):   # benen en blote voeten
        r+=[lm([(sg*3,round(ky*.3,2),24),(sg*3.2,ky-1,14)],[6,4.8],b_(1)),
            lm([(sg*3.2,ky-1,14),(sg*3.4,round((ky+fy)/2+.9,2),9.8),(sg*3.5,fy,3.2)],[4.7,(4.3,5,6),2.9],b_(.8)),
            bl_((sg*3.5,round(fy+.6,2),2.2),(3,3.6,3),b_(.6)),
            lm([(sg*3.5,round(fy-.6,2),2.2),(round(sg*3.5+out*.6,2),round(fy-3.4,2),1.5),(round(sg*3.5+out,2),round(fy-5.4,2),1.1)],[(3,3,2.6),(3.4,3,2),(2.8,2,1.4)],b_(.5))]
    # rok: vlakke panelen met weinig plooien en een rechte zoom
    ym=round((stap[0][1]+stap[1][1])/2*.35+.3,2)
    r+=[lm([(0,ym,18),(0,round(ym*.4,2),29),(0,-.2,39)],[(15.4,12.6,4),(13.6,11.4,12),(12,9.8,7)],b_(.8))]
    for a_,w in((-128,5.4),(-90,6.2),(-52,5.4),(-8,5),(188,5),(48,6),(132,6)):
        s_,c_=abs(math.sin(math.radians(a_))),abs(math.cos(math.radians(a_)))
        d=lambda k:(round((w*s_+1.9*c_)*k,2),round((w*c_+1.9*s_)*k,2),2)
        r.append(lm([(*el(7.5,6.1,a_,0,ym),17.2),(*el(6.4,5.2,a_,0,ym*.4),28),(*el(5.3,4.2,a_,0,-.2),38)],[d(1),d(.86),d(.62)],b_(.45)))
    r.append(lm([(*el(7.9,6.6,a_,0,ym),15.9) for a_ in range(0,361,24)],[1.5]*16,b_(.4)))
    # bovenlijf en gordel
    r+=[lm([T(0,-.2,41),T(0,-.4,47)],[(11.6,9.2,6),(12,9,8)],b_(1.2)),
        lm([T(0,-.4,47),T(0,-.4,53)],[(12,9,8),(14,9.8,9)],b_(1.2)),
        lm([T(-4.6,-.2,56.6),T(4.6,-.2,56.6)],[(7,8.6,7.4),(7,8.6,7.4)],b_(1.6)),
        bl_(T(0,1.4,57.8),(12,9,7),b_(1.8)),
        lm([(*el(6.1,4.9,a_,0,-.2),round(40.2-(1.1 if -120<a_-360*(a_>180)<-60 else 0),2)) for a_ in range(0,361,24)],[(1.7,1.7,2.4)]*16,b_(.3))]
    for sg,(el_,ha) in((1,arms[0]),(-1,arms[1])):
        sh=T(sg*6.8,0,56.4);e_=(sg*el_[0],el_[1],round(el_[2]+1.4,2));h_=(sg*ha[0],ha[1],ha[2])
        mid=tuple(round((a+b)/2+(0,.2,.3)[n],2) for n,(a,b) in enumerate(zip(sh,e_)))
        r+=[bl_(sh,(6,6.2,5.8),b_(1.2)),lm([sh,mid,e_],[5,4.6,3.8],b_(.7)),
            lm([e_,tuple(round(.6*a+.4*b,2) for a,b in zip(e_,h_)),h_],[3.8,3.9,2.6],b_(.5)),
            bl_((round(h_[0]-sg*.3,2),round(h_[1]-.7,2),round(h_[2]-1,2)),(2.4,3.6,3),b_(.5))]
        for k in(0,1,2):   # vingers naar voren op de heup
            r.append(lm([(round(h_[0]-sg*.4,2),round(h_[1]-1.6,2),round(h_[2]-.2-.9*k,2)),(round(h_[0]-sg*(1.7+.1*k),2),round(h_[1]-3.6+.3*k,2),round(h_[2]-1-1*k,2))],[1.4,1.1],b_(.2)))
    # opgetrokken rug en schouders: hier rust de schaal op (de vorm wordt straks op de onderkant van de schaal afgesneden)
    b=lambda x,y,z:T(x,y,z)[:2]+(z,)
    r+=[lm([b(-5.4,4.4,60.2),b(-2.4,4.2,62.6),b(2.4,4.2,62.6),b(5.4,4.4,60.2)],[(8,9,7.6),(9,10.5,8),(9,10.5,8),(8,9,7.6)],b_(1.4)),
        lm([(0,.8,43),(0,2,50),(0,3.6,56.5),(0,4.6,61.4)],[(10,8,6),(12.4,9.6,8),(14,10.4,9),(13,9.6,8.4)],b_(2)),
        bl_((0,5,62.4),(8.4,8.4,7),b_(1.6))]
    c=T(0,kop[0],kop[1]-3.2);H=hoofd(c,hoofdstand[0],tw+hoofdstand[1],hoofdstand[2]);n0=T(0,-.6,58)
    r+=[lm([n0,H(0,-1.4,-1.4)],[(6.6,6.4,6),5],b_(1.2)),
        bl_(H(0,.7,-.3),(6.2,6.8,8),b_(.5)),bl_(H(0,2.2,-3),(3.6,3.2,2.8),b_(.6)),
        lm([H(-1.8,3.5,1.1),H(0,4,1.1),H(1.8,3.5,1.1)],[1.1,1.2,1.1],b_(.6)),lm([H(0,3.9,1),H(0,4.8,-.9)],[1.1,1.6],b_(.5))]
    def baard(lang):
        r.extend(lm([H(x,f,-.9-.3*abs(x)/2),H(round(x*.75,2),f+.5,-2.9),H(round(x*.35,2),f+.4,-3.6-lang)],[1.7,2.2,1.4],b_(.45)) for x,f in((-2.5,1.7),(-1.5,2.7),(0,3),(1.5,2.7),(2.5,1.7)))
        r.append(lm([H(-1.6,3.6,-1.9),H(0,4.1,-1.5),H(1.6,3.6,-1.9)],[1.1,1.3,1.1],b_(.3)))
    def haar():
        r.append(bl_(H(0,-.9,1.1),(7.6,8,7.6),b_(.6)))
        for i in range(12):   # korte lokken vanaf de kruin
            a=math.radians(30*i+10);x,f=math.cos(a),math.sin(a);u=(2.7 if f>.3 else -1.4 if f<-.3 else .2)+(.5,-.4,.2,-.7,.6)[i%5]
            r.append(lm([H(round(.9*x,2),round(-1+.9*f,2),5),H(round(3.1*x,2),round(-.7+3.3*f,2),3.9),H(round(4*x+(.9,-.5,.3)[i%3]*abs(f),2),round(-.7+(4.3 if f>0 else 3.9)*f-.4*x,2),u)],[1.4,2.1,1.5],b_(.22)))
    if zw:
        p=lambda a_,z,u:tuple(round(v,2) for v in(*el(5.3+(38-z)*.12+u,4.2+(38-z)*.1+u,a_,0,ym*(39-z)/21),z))
        r+=[lm([p(zw,35,1),p(zw-3,18.6,.9)],[(2,2,2),(2,2,2)],b_(.3)),lm([p(zw-14,35,1.1),p(zw+14,35,1.1)],[1.7,1.7],b_(.25)),lm([p(zw,35,1),p(zw+1,38.4,1)],[1.6,1.9],b_(.25))]
    if soort=='kap':
        r+=[bl_(H(0,-.7,.9),(8.6,9,9),b_(.8)),
            lm([H(0,-1.2,0),T(0,-1.8,60),T(0,-1.6,56.8)],[(8.8,8.2,7),(10.6,9.4,5),(13.6,10.8,4)],b_(1.1)),
            lm([H(-3.1,1.9,3.4),H(-3.9,1.6,0),H(-3.1,1.6,-3.4),H(0,1.8,-5),H(3.1,1.6,-3.4),H(3.9,1.6,0),H(3.1,1.9,3.4),H(0,2.6,4.6),H(-3.1,1.9,3.4)],[1.1]*9,b_(.6)),
            bl_(T(0,-3,56),(11,7,6.4),b_(1.4)),*[lm([H(x,y,2.6),H(round(x*1.12,2),round(y-.3,2),-2.4),T(round(x*1.45,2),round(yb,2),56.6),T(round(x*1.75,2),round(yb-.2,2),54.2)],[2.2,2.4,2.8,2],b_(.55)) for x,y,yb in((-3.6,.8,-4),(3.6,.8,-4),(-4.1,-1.6,-1.6),(4.1,-1.6,-1.6),(-2.8,-3.8,2.2),(2.8,-3.8,2.2),(0,-4.6,3))],bl_(H(0,2.4,-4.6),(6,4,3.4),b_(1))]
        for i,z in enumerate((43.4,45,46.6,48.2,49.8,51.4,53)):   # maliën
            a0,b0=(5.7,4.3) if z<46 else (5.9+(z-46)*.14,4.3+(z-46)*.06)
            for k in range(13):
                a_=-176+14.3*k+(7 if i%2 else 0);x,y=el(a0-.45,b0-.45,a_);r.append(bl_(T(x,y-.4,z),(2.1,2,1.5),b_(.25)))
    elif soort=='kraag':
        haar();baard(1.2)
        r+=[lm([T(-6.4,-.6,58.4),T(-4,-4.8,56.4),T(0,-6.2,54.6),T(4,-4.8,56.4),T(6.4,-.6,58.4)],[(3,3,4.4),(3,3,5.6),(3.4,2.8,6),(3,3,5.6),(3,3,4.4)],b_(.25)),
            lm([T(-6.4,-.6,58.4),T(-3,3.4,59.4),T(3,3.4,59.4),T(6.4,-.6,58.4)],[(2.4,2.4,4)]*4,b_(.4)),
            lm([H(-3.4,-1.8,-1.2),H(-2.6,-3.6,-2.4),H(2.6,-3.6,-2.4),H(3.4,-1.8,-1.2)],[2.6]*4,b_(.6))]   # teruggeslagen kap in de nek
    else:
        haar();baard(1.8)
        r+=[lm([T(-4.6,-3.6,57),T(0,-5.4,55.6),T(4.6,-3.6,57)],[1.4]*3,b_(.6)),   # halsboord en borstplooien
            lm([T(-6,-3.2,54),T(-1.6,-5.2,50),T(2.6,-4.8,45)],[1.3,1.7,1],b_(.7)),lm([T(5.4,-3.4,53),T(3,-5,48.6),T(1,-4.8,44)],[1.2,1.6,1],b_(.7))]
    return r
RID=[('ridder_links','Ridder links op de foto','kraag',6.2,6,0,(-8.6,62.2),(42,14,-4),(((11.2,2.4,51.6),(6.9,-1.2,42.4)),((9.8,-2.6,50),(6.4,-3.6,43))),((-3.6,-2,.4),(.6,3.4,-1.6)),-18),
 ('ridder_midden','Ridder midden op de foto','kap',4,-4,0,(-7.4,63),(50,-6,4),(((12.4,.8,50.6),(7,-2.2,42.4)),((12.2,.6,50.4),(7,-2.4,42.2))),((-3.2,-1.8,1.8),(-.6,2.2,-.8)),-26),
 ('ridder_rechts','Ridder rechts op de foto','baard',4.4,-30,-1.2,(-8.4,62.6),(22,-16,10),(((10,5.4,49.4),(7,.4,42.2)),((12.2,1.8,53),(7,-1.8,43))),((0,3.2,2.2),(-3.8,-1.8,-.4))),
 ('ridder_achter','Ridder achter, niet op de foto','baard',5,20,1,(-8.2,62.4),(36,20,-10),(((11.8,1.4,52),(7,-1.8,42.8)),((11.2,2,51),(7,-1.4,42.2))),((-3.6,-1.6,.6),(0,2.8,-1.2)))]
for nm,ti,*a_ in RID:
    part(nm,ti,'  // De ridder draagt de schaal op zijn rug; '+('het zwaardje is een stompe, massieve vorm aan de rok' if len(a_)>8 else 'geen wapen')+'\n'+beeld(ridder(*a_),.9,.3)+'''  sketch voet_plan on xy { p = rect(13 mm, 17 mm, center: [0, -0.5 mm], corner: 1 mm) }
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
def takje(b):   # opvulling: een liggend takje met bladeren; de bronnen tonen hier alleen schaduw
    golf=lambda m:16.9+.5*math.sin(m*.45)
    v=[lm([Q(b,m,golf(m)) for m in(-10,-7.5,-5,-2.5,0,2.5,5,7.5,10)],[.9,1.1,1.1,1.1,1.1,1.1,1.1,1,.9],b_(.2))]
    for k,m in enumerate((-8.6,-5.6,-2.6,.4,3.4,6.4)):
        for sg in(1,-1):
            z=golf(m);v.append(lm([Q(b,m,z),Q(b,m+1.5,z+sg*1.1),Q(b,m+2.9,z+sg*1.7)],[.8,2,.7],b_(.3)))
    v.append(lm([Q(b,9.6,golf(9.6)),Q(b,11,golf(9.6)+.1),Q(b,12.4,golf(9.6)+.1)],[.9,2,.7],b_(.3)))
    return v
def schelp(b):   # linksvoor: schelp of vogel, met een hals of krul in S-vorm (foto) en een waaier rechts (lijntekening)
    v=[lm([Q(b,-5.6,15.2),Q(b,-3.6,15.6),Q(b,-1.6,14.9)],[2,3.2,2],b_(.3)),
       lm([Q(b,-3.4,18.9),Q(b,-2.2,18),Q(b,-1.6,16.6),Q(b,.2,15.6),Q(b,1.6,14.6)],[1,1.3,1.3,1.6,1.3],b_(.25)),
       lm([Q(b,1.2,17),Q(b,2.4,15.8),Q(b,2.6,14.8)],[1.6,2.8,2],b_(.3))]
    for k in range(4):v.append(lm([Q(b,3.4+.5*k,14.5+.5*k),Q(b,4.4+.4*k,16+.55*k),Q(b,2.8+.5*k,17.6+.45*k)],[.9,1.1,.8],b_(.15)))
    return v
def vrucht(b):   # rechts: gebogen steel, ronde vrucht en een geveerd blad
    v=[lm([Q(b,-6,19),Q(b,-6.6,17.8),Q(b,-7.6,16.6),Q(b,-7,15.2),Q(b,-6.6,14.2)],[1.4,1.2,1.2,1.2,1],b_(.25)),lm([Q(b,-7.4,16.6),Q(b,-8.6,17.2)],[1.1,.9],b_(.2)),
       bl_(Q(b,-2,15.8),(4.2,4.2,4.2),b_(.2)),bl_(Q(b,3.2,15.6),(3.4,3.2,3),b_(.3))]
    for k in range(4):v.append(lm([Q(b,1,14.8+.2*k),Q(b,4+.3*k,14.6+.6*k),Q(b,6.4-.3*k,14.8+.9*k)],[1,1.2,.8],b_(.2)))
    return v
def bladschelp(b):   # linksachter: een knop met schelpvormige bladeren, het vaagst te zien
    return [lm([Q(b,-6,17.6),Q(b,-3.4,17.8),Q(b,-1.4,17)],[1.2,2.2,1.4],b_(.3)),lm([Q(b,-6.4,15),Q(b,-4,15.6),Q(b,-1.6,15.6)],[1.1,2,1.3],b_(.3)),bl_(Q(b,.8,16.4),(2.6,2.4,3),b_(.3)),
       lm([Q(b,2,16.6),Q(b,4,17.4),Q(b,5.4,16.4)],[1.3,2.3,1.1],b_(.3)),lm([Q(b,1.8,15.2),Q(b,3.8,15),Q(b,5.6,14.5)],[1.2,1.7,1],b_(.3)),lm([Q(b,-2.6,14.4),Q(b,0,14.5),Q(b,2.4,14.4)],[1,1.3,1],b_(.25))]
for nm,ti,mo,b0 in(('vl','Kom linksvoor, schelp met krul en waaier',schelp,-20),('vr','Kom rechts, vrucht met steel en blad',vrucht,-22),('al','Kom linksachter, knop met schelpbladeren',bladschelp,-24)):
    kv=[]
    for b in range(0,360,120):kv+=mo(b+b0)
    for b in(60,180,300):kv+=takje(b+b0)
    part('kom_versiering_'+nm,ti,beeld(kv,.25,.25)+'''  sketch binnen on xz { p = polygon([[0, 12 mm], [23.05 mm, 12 mm], [23.05 mm, 14 mm], [23.12 mm, 16 mm], [24.22 mm, 19 mm], [26.22 mm, 21.6 mm], [26.22 mm, 23 mm], [0, 23 mm]]) }
  vrij = cut(binnen, axis: y)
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
for q,t in enumerate(range(180,374,24)):   # rok: plooien die naar een kant uitzwaaien
    a=el(9.6,8.2,t,4,.2);c=el(7.9,6.8,t-14,1.5);e=el(6.6,5.6,t-26,.2);w=(3.8,2.6,3.2)[q%3]
    mg.append(lm([(*a,2.8),(*c,17),(*e,34)],[w,round(w*.85,2),1.8],b_(.9)))
for t,h,w in((188,40,4),(214,30,4.4),(238,35,3.8),(286,39,4),(310,31,4.6),(334,35,4.2),(356,31,4)):   # overkleed met schuine zoom
    e=el(8.3,7,t,.8);c=el(7,5.9,t,.2);b=el(5,4.2,t)
    mg.append(lm([(*b,55),(*c,46),(*e,h)],[1.4,(w,round(w*.62,2),5),(round(w*.8,2),round(w*.5,2),2.4)],b_(.9)))
for t in(12,38,62,86,110,136,164):   # lange ondiepe plooien op de rug
    a=el(9.3,8.8,t,2.8,.4);c=el(8.2,7.2,t,.8,.3);e=el(6,5.2,t,0,.4)
    mg.append(lm([(*a,3),(*c,34),(*e,63)],[3,2.7,1.8],b_(1)))
part('maagd','De maagd met de spons',re.sub(r'(-?[\d.]+) mm',lambda m:f'{round(float(m[1])*1.036,2)} mm',beeld(mg,.8,.33))+'''  onderkant = cut(below: xy(0.5 mm))
  sketch voet_plan on xy { p = circle(d: 27 mm, center: [1 mm, 0]) }
  voet = extrude(voet_plan, 2.4 mm)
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
# De dame van de presentatietekening: 1,60 m met kapsel, op schaal 1:12 dus 133 mm. Zij kijkt omhoog, met de armen over elkaar.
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
part('dame','Dame van 1,60 m, om de grootte te zien',beeld(dm,1,.45)+"""  // Vlakke onderkant, dan staat zij stevig
  onderkant = cut(below: xy(0 mm))
"""+O+'  frame print_bed = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n',CREME,3,15)
# --- plaatsen
sec('Figuren en wapens')
C=(CX,CY)
def pol(r,a,z): return (C[0]+r*math.cos(math.radians(a)),C[1]+r*math.sin(math.radians(a)),z)
for i,a in enumerate((-135,-63,153,45)): put(f'ridder_{i+1}',('ridder_midden','ridder_rechts','ridder_links','ridder_achter')[i],pol(33,a,144),a+90)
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
for x,y in((-75,-75),(75,-75),(-75,75)):nop(x+7,y,118);nop(x-7,y,138);nop(x,y,155)
for z,P in((118,PA),(144,PB),(209,PA),(233,PB),(284,PA),(309,PB)):
    for a,b in P:
        a,b=R2(a,b,-45);nop(CX+a,CY+b,z)
nop(CX,CY,347)
