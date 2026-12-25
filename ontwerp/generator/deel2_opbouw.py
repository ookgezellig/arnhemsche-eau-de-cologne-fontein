# Etageres, flessen, middenzuil, wapens en plaatsing. START HIER: python ontwerp/generator/deel2_opbouw.py
from deel1_kast import *
from deel1_kast import D,HIER
import json,math
H4=[(-9,-9),(9,-9),(-9,9),(9,9)];PA=[(8,8),(-8,-8)];PB=[(8,-8),(-8,8)]
# --- etageres
part('etagevoet','Etagère, voet',rev('voet',[(0,0),(19,0),(19,2.5),(17,5),(17,20),(19,22.5),(19,24),(0,24)])+klik('onder','voet.bottom',H4)+klik('boven','voet.top',[(7,0)])+O+bed('voet.bottom'),ROOD,3,15)
part('etage_onder','Etagère, onderste plateau',rev('plateau',[(0,0),(44,0),(46,1.5),(46,3),(45,4),(14,4),(14,20),(0,20)])+klik('onder','plateau.bottom',[(7,0)])+klik('boven','plateau.top',[(-7,0)])+O+bed('plateau.bottom'),ZINK,3,20)
part('etage_boven','Etagère, bovenste plateau',rev('plateau',[(0,0),(40.5,0),(42.5,1.5),(42.5,2.5),(41.7,3),(11.5,3),(11.5,17),(0,17)])+klik('onder','plateau.bottom',[(-7,0)])+klik('boven','plateau.top',[(0,0)])+O+bed('plateau.bottom'),ZINK,3,20)
KOM=[(0,0),(8,0),(8,1),(5.4,2),(5,2.8),(6.6,3.8),(5.6,4.8),(12,6),(19,8.6),(23,10.8),(24.4,11.4),(24.4,12.8),(23,13.2),(23.1,16),(24.2,19),(26.2,21.6),(28.4,22.8),(28.4,23.9),(30.4,24.7),(30.9,25.8),(30.5,27),(28.2,27),(25.6,23.6),(22,19.4),(19.5,15.5),(10,13),(0,13)]
part('kom_goud','Kom (schone vaas)',rev('kom',KOM)+'''  // De binnenkant is een eigen deel, van zink
  sketch bakvak on xz { p = polygon([[0, 12 mm], [10.3 mm, 12 mm], [20.2 mm, 14.7 mm], [22.8 mm, 18.9 mm], [26.3 mm, 23 mm], [29 mm, 26.6 mm], [29 mm, 30 mm], [0, 30 mm]]) }
  bak = cut(bakvak, axis: y)
  // Groef voor de groene band
  sketch bandgroef on xz { p = polygon([[22.3 mm, 13.6 mm], [22.3 mm, 16 mm], [23.4 mm, 19 mm], [24.9 mm, 21 mm], [30 mm, 21 mm], [30 mm, 13.6 mm]]) }
  band = cut(bandgroef, axis: y)
  // De afvoerbuis steekt van onderaf in de kom
  sketch buis_plan on xy(12.5 mm) { p = circle(d: 5.4 mm) }
  buisgat = cut(buis_plan, depth: 12.5 mm)
'''+O+bed('kom.bottom'),GOUD,4,30,'kom')
part('kom_band','Kom, groene band','''  sketch p on xz { q = polygon([[22.3 mm, 13.6 mm], [22.3 mm, 16 mm], [23.4 mm, 19 mm], [24.9 mm, 21 mm], [25.74 mm, 21 mm], [24.2 mm, 19 mm], [23.1 mm, 16 mm], [23.03 mm, 13.6 mm]]) }
  ring = revolve(p, axis: y)
'''+O,GRN,3,30,'kom')
import collections,re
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
        s.k.setdefault(kleur,[]).append(f'  sketch {q}_plan on xy({round(z0,3)} mm) {{ r = {vorm} }}\n  {q} = extrude({q}_plan, {round(h,3)} mm{e})\n')
def ring_(L,k,naam,z,d0,d1,h,P):   # ronde schuine wand op een ring: een keer maken en dan ronddraaien
    R=collections.defaultdict(list)
    for x,y in P:R[round(math.hypot(x,y),1)].append((x,y))
    for r,Q in R.items():
        L.cil(k,naam,z,h,rond(d0,Q[:1]),round(math.degrees(math.atan((d0-d1)/2/h)),2));q=f'{naam}_{L.n}'
        L.k[k][-1]+=f'  {q}_ring = spin({q}, count: {len(Q)}, about: z)\n'
    return z+h
def rond(d,P):return ' + '.join(f'repeat(circle(d: {round(d,2)} mm), at: {pl(P[i:i+60])})' for i in range(0,len(P),60))
def recht(w,h,P,dx=0,dy=0):return ' + '.join(f'repeat(rect({w} mm, {h} mm), at: {pl([(round(x+dx,2),round(y+dy,2)) for x,y in P[i:i+60]])})' for i in range(0,len(P),60))
def acht(w,P):   # achtkant, w over de vlakken
    a=w/2;b=round(a*.4142,2);V=pl([(a,-b),(a,b),(b,a),(-b,a),(-a,b),(-a,-b),(-b,-a),(b,-a)]);return ' + '.join(f'repeat(polygon({V}), at: {pl(P[i:i+60])})' for i in range(0,len(P),60))
def wijder(L,k,naam,z,d0,d1,h,vorm):L.cil(k,naam,z+h,h,vorm(d1),round(math.degrees(math.atan((d1-d0)/2/h)),2),True);return z+h
def versmal(L,k,naam,z,d0,d1,h,vorm):L.cil(k,naam,z,h,vorm(d0),round(math.degrees(math.atan((d0-d1)/2/h)),2));return z+h
def veelhoek(V):return 'polygon('+pl([(round(x,3),round(y,3)) for x,y in V])+')'
def bij_(V,P):return ' + '.join(f'repeat({veelhoek(V)}, at: {pl(P[i:i+60])})' for i in range(0,len(P),60))
def duig(d,P,n=10,diep=.28):   # rond lichaam met staande ribben
    U=[]
    for i in range(n):
        for q,r in((-.3,d/2),(.3,d/2),(.5,d/2-diep)):a=2*math.pi*(i+q)/n;U.append((r*math.cos(a),r*math.sin(a)))
    return bij_(U,P)
def afgeschuind(w,P,c=.8):h=w/2;return bij_([(h,c-h),(h,h-c),(h-c,h),(c-h,h),(-h,h-c),(-h,c-h),(c-h,-h),(h-c,-h)],P)
def gedraaid(V,P):   # veelhoek die op elke plek naar buiten kijkt (naar buiten = -y); een plek kan zijn eigen draaiing meekrijgen
    o=[]
    for p_ in P:x,y=p_[:2];a=p_[2] if len(p_)>2 else math.atan2(y,x)+math.pi/2;c,s=math.cos(a),math.sin(a);o.append(veelhoek([(x+p*c-q*s,y+p*s+q*c) for p,q in V]))
    return ' + '.join(o)
def ged(L,k,naam,z,h,V,P):   # hetzelfde als cil, voor gedraaide veelhoeken in porties
    for i in range(0,len(P),20):L.cil(k,naam,z,h,gedraaid(V,P[i:i+20]))
def band_(H):
    z0=round(max(1.4,.095*H),2);return (z0 if .065*H>1.6 else round(z0+.5,2)),round(.335*H,2)
def soortA(L,P,H,d,lab,voor=None,ring=False,slank=False):
    """hoge ronde lichte fles (foto 3, rechts): lage donkere etiketband met een schild in versiering, slanke schouder, kapje met een ring eronder.
    Hoe het etiket rondom verder liep en alle kleuren zijn ingevuld"""
    if voor and not ring:   # achterste rijen gewoon rond, de voorste rij in 24 vlakjes
        Z={q[:2] for q in voor};B=[q for q in P if tuple(q) not in Z];soortA(L,B,H,d,lab,None,False,slank);P=[q[:2] for q in voor]
    v=lambda x:veel(x,P,24) if voor else rond(x,P)
    n=round(max(1.95,d*.4),2);z0=round(max(1.4,.095*H),2);z1=round(.335*H,2);db=round(d-.6,2)
    if .065*H>1.4+.2:L.cil('creme','voet',0,.065*H,v(d));L.cil(lab,'lijn',.065*H,.3,v(d-.2));L.cil('creme','voet2',.065*H+.3,z0-.065*H-.3,v(d))
    else:L.cil('creme','voet',0,z0+.5,v(d));z0=round(z0+.5,2)
    L.cil('creme','kern',z0,z1-z0,v(d-1.8));L.cil(lab,'etiket',z0,z1-z0,v(db)+' - ('+v(d-1.8)+')')
    if voor:kransen(L,voor,d,db,z0,z1,ring)
    if slank:   # toonbank: lange, geleidelijk toelopende schouder en een kapje met een bolletje
        z=z1
        for a,b,h_ in((d,d*.95,.14),(d*.95-.04,d*.78,.15),(d*.78-.04,d*.55,.13),(d*.55-.04,n,.1)):z=versmal(L,'creme','schouder',z,a,b,h_*H,v)
        L.cil('creme','nek',z-.2,.92*H-z+.2,v(n-.05));L.cil('rood','ring',.87*H,.022*H,f'{v(n+.45)} - ({v(n-.05)})');L.cil('rood','dop',.92*H,.025*H,v(n+.2));L.cil('rood','bol',.945*H,.04*H,v(n-.1));L.cil('rood','boltop',.985*H,.015*H,v(n-.7));return
    L.cil('creme','romp',z1,.43*H-z1,v(d));z=versmal(L,'creme','schouder',.43*H,d,d*.8,.13*H,v);z=versmal(L,'creme','schouder2',z,d*.8-.04,max(n+.35,d*.52),.13*H,v);z=versmal(L,'creme','hals',z,max(n+.33,d*.52)-.02,n,.15*H,v)
    L.cil('creme','nek',z-.2,.9*H-z+.2,v(n-.05));L.cil('rood','ring',.862*H,.022*H,f'{v(n+.45)} - ({v(n-.05)})');L.cil('rood','dop',.9*H,.07*H,v(n+.35));versmal(L,'rood','doptop',.97*H,n+.33,n-.4,.03*H,v)
def kransen(L,Q,d,db,z0,z1,ring):
    """schild met ovaal, krullen en lint (vereenvoudigd naar foto 3; op het schild is niets leesbaar), streepje en piramidevorm als licht reliefje op de etiketband: van voren uitgesneden en rond afgewerkt, een apart onderdeel in de kleur creme"""
    hb=z1-z0;zc=(z0+z1)/2;R=.44*hb;r=d/2;S=[]
    X=lambda a0,x:round(r*math.sin(max(-1.25,min(1.25,a0+x/r))),3)   # plaats langs de omtrek -> van voren gezien
    pg=lambda P_:'polygon('+pl([(x,round(z,3)) for x,z in P_])+')'
    G=[[(-.25,.13),(.25,.13),(.28,-.04),(.21,-.2),(0,-.33),(-.21,-.2),(-.28,-.04)],   # schild met een punt onderaan
       [(.18*math.cos(math.pi*k/6),.25+.075*math.sin(math.pi*k/6)) for k in range(12)]]   # plat ovaal erboven
    K_=[(.23,.31),(.33,.4),(.43,.34),(.47,.2),(.42,.08),(.46,-.06),(.42,-.17),(.36,-.12),(.35,.02),(.32,.12),(.37,.21),(.32,.26)]   # krul opzij
    G+=[K_,[(-x,z) for x,z in K_]]
    b_=[x*.42/4 for x in range(-4,5)];t_=lambda x:-.385+.17*(x/.42)**2
    G.append([(x,t_(x)) for x in b_]+[(x,t_(x)-.09) for x in b_[::-1]])   # gebogen lint eronder
    S=[pg([(X(-.2,x*hb),zc+z*hb) for x,z in g]) for g in G]
    for a0 in(-.2-math.pi/3,-.2+math.pi/3):
        S.append(pg([(X(a0,-.5),z1-.75),(X(a0,.5),z1-.75),(X(a0,.5),z1-.35),(X(a0,-.5),z1-.35)]));b=z0+.25;h=.52*hb
        S.append(pg([(X(a0,-.62),b),(X(a0,.62),b),(X(a0,.5),b+.45*h),(X(a0,.22),b+h),(X(a0,-.22),b+h),(X(a0,-.5),b+.45*h)]))
    V=' + '.join(S);L.n+=1;q=f'krans_{L.n}';o=L.k.setdefault('krans',[])
    if ring:
        Rr=round(math.hypot(*Q[0]),2);o.append(f'  sketch {q}_vorm on xz({Rr} mm) {{ p = {V} }}\n  {q} = extrude({q}_vorm, {r} mm)\n  {q}_ring = spin({q}, count: {len(Q)}, about: z)\n')
        C=[(round(Rr*math.sin(2*math.pi*i/len(Q)),3),round(-Rr*math.cos(2*math.pi*i/len(Q)),3)) for i in range(len(Q))]
    else:
        C=[p[:2] for p in Q]
        for a in sorted(set(p[2] for p in Q)):
            T=[p for p in Q if p[2]==a];L.n+=1;q=f'krans_{L.n}'
            if a==0:o.append(f'  sketch {q}_vorm on xz({-T[0][1]} mm) {{ p = '+' + '.join(f'repeat({s}, at: {pl([(p[0],0) for p in T])})' for s in S)+f' }}\n  {q} = extrude({q}_vorm, {r} mm)\n')
            else:o.append(f'  sketch {q}_vorm on yz({T[0][0]} mm) {{ p = '+' + '.join(f'repeat({s}, at: {pl([(p[1],0) for p in T])})' for s in S)+f' }}\n  {q} = extrude({q}_vorm, {r} mm{", down: true" if a<0 else ""})\n')
    o.append(f'  sketch hart_{L.n}_plan on xy({round(z1+1,2)} mm) {{ p = {veel(db,C,24)} }}\n  hart_{L.n} = cut(hart_{L.n}_plan, depth: {round(hb+3,2)} mm)\n')
    o.append(f'  sketch rand_{L.n}_plan on xy({round(z1+1,2)} mm) {{ p = rect(300 mm, 300 mm) - ({veel(d,C,24)}) }}\n  rand_{L.n} = cut(rand_{L.n}_plan, depth: {round(hb+3,2)} mm)\n')
def eenvoudA(L,P,H,d,lab):   # de binnenste rijen, die van buiten niet te zien zijn: zelfde maat, zonder kransen
    if not P:return
    v=lambda x:rond(x,P);L.cil('creme','voet',0,.43*H,v(d));z=trap(L,'creme','schouder',.43*H,d,d*.42,.42*H,v,3);L.cil('creme','nek',z-.3,.9*H-z+.3,v(d*.4));L.cil('rood','dop',.9*H,.1*H,v(d*.45))
def trap(L,k,naam,z,d0,d1,h,vorm,n=3):   # schuine wand in een paar treden; sneller en even goed op deze schaal
    for i in range(n):L.cil(k,naam,z+h*i/n,h/n,vorm(d0+(d1-d0)*(i+.5)/n))
    return z+h
DGLAS="#4b5c57"   # donker, doorschijnend glas; de tint is gekozen, de foto is zwart-wit
def soortB1(L,P,H,d,R):
    """tonvormige fles van donker, doorschijnend glas (foto 3, onderste ring linksvoor): de buik is breder dan voet en schouder, staande ribben boven
    en onder, een gladde bolle band in het midden, een lichte omwikkelde hals en een dichtgebonden kapje. Geen etiket: de lichte plekken op de foto zijn spiegelingen"""
    r=lambda p:math.hypot(*p);A=[p for p in P if r(p)>R-.5];B=[p for p in P if R-12<r(p)<=R-.5];C=[p for p in P if r(p)<=R-12];K=[(1.45,.3),(.95,1.15),(.1,1.0),(-.75,1.3),(-1.4,.5),(-1.2,-.55),(-.35,-1.2),(.5,-1.0),(1.25,-.75)];q=d/5
    z1,z2,z3=.255*H,.435*H,.615*H   # ribben onder, gladde band, ribben boven
    for Q,ruw in((A,1),(B,0)):
        w=(lambda x:duig(x,Q,8,.34)) if ruw else (lambda x:veel(x,Q,10))
        schuin=lambda a,b,h:round(math.degrees(math.atan((a-b)/2/h)),2)
        L.cil('glas','onder',round(z1,3),round(z1-1.4,3),w(d*.97),schuin(d*.97,d*.77,z1-1.4),True)
        L.cil('glas','band',round(z1,3),round(z2-z1,3),veel(d*1.04,Q,20 if ruw else 10))
        L.cil('glas','boven',round(z2,3),round(z3-z2,3),w(d*.97),schuin(d*.97,d*.81,z3-z2))
        L.cil('creme','hals',.61*H,.26*H,veel(d*.5,Q,12 if ruw else 8));L.cil('creme','plooi',.7*H,.03*H,veel(d*.57,Q,12)) if ruw else None
        L.cil('creme','touw',.87*H,.03*H,veel(d*.42,Q,8));L.cil('creme','kapje',.9*H,.07*H,bij_([(x*q,y*q) for x,y in K],Q));L.cil('creme','kapjetop',.97*H,.03*H,bij_([(x*q*.75+.15,y*q*.7) for x,y in K],Q))
    L.cil('glas','binnenrij',0,.615*H,veel(d*.9,C,8));L.cil('creme','binnenhals',.615*H,.385*H,rond(d*.5,C))
def soortB2(L,P,H,w,voor):
    """vierkante flacon van donker, doorschijnend glas met een licht, onregelmatig uitgeknipt etiket en een grote lichte geplooide kap (foto 3, bovenste ring linksvoor)"""
    h=w/2;c=.6;V=[(h,c-h),(h,h-c),(h-c,h),(c-h,h),(-h,h-c),(-h,c-h),(c-h,-h),(h-c,-h)];v=lambda x:rond(x,P);b=.46*H
    B=[p for p in P if p not in voor]   # alleen de buitenste rij is gedraaid en heeft een etiket
    ged(L,'glas','voet',0,b,V,voor);ged(L,'glas','schouder',b,.45,[(x*.8,y*.8) for x,y in V],voor);L.cil('glas','binnenrij',0,b+.45,afgeschuind(w-.7,B));L.cil('creme','kraag',b+.45,.08*H,v(w*.56))
    z=b+.45+.08*H;top=H-z
    for i,(q,t) in enumerate(((.62,.16),(.9,.22),(1.01,.3),(.84,.2),(.52,.12))):   # geplooide kap: een onregelmatige ster, per laag gedraaid
        S=[((h*q*(1 if k%2 else .72)*(1+.1*math.sin(2.3*k+i)))*math.cos(math.pi*k/7+.25*i),(h*q*(1 if k%2 else .72)*(1+.1*math.sin(2.3*k+i)))*math.sin(math.pi*k/7+.25*i)) for k in range(14)]
        ged(L,'creme','kap',z,round(top*t,3),S,voor);L.cil('creme','binnenkap',z,round(top*t,3),bij_([(x*.92,y*.92) for x,y in S],B));z=round(z+round(top*t,3),3)
    r=round(math.hypot(*voor[0])+h,2);L.n+=1;q=f'etiket_{L.n}'   # uitgeknipt etiket: een grillige omtrek, een keer gemaakt en rondgedraaid
    E_=[(-.45,1.75),(.1,1.95),(.35,2.5),(.85,2.3),(1.25,2.8),(1.05,3.4),(1.35,3.9),(1.2,4.6),(1.3,5.1),(.7,5.4),(.3,5.15),(-.2,5.5),(-.75,5.2),(-1.25,5.35),(-1.15,4.6),(-1.4,4.1),(-1.1,3.5),(-1.3,2.9),(-.8,2.6),(-.9,2.05)]
    L.k['creme'].append(f'  sketch {q}_vorm on xz({r} mm) {{ p = polygon({pl(E_)}) }}\n  {q} = extrude({q}_vorm, 0.35 mm)\n  {q}_ring = spin({q}, count: {len(voor)}, about: z)\n')
def soortC(L,P,H,w,kant):
    """rechthoekige flacon van helder glas (foto 3, linker toonbank): schuine hoeken, getrapte voet, hoge omwikkelde lichte kap; hoog smal etiket
    met lichte lijst, licht ovaal bovenaan en een donker veld met een klein licht figuurtje. Wat het figuurtje voorstelt is niet te zien"""
    v=lambda x:afgeschuind(x,P);W_=round(w-2.9,2);F_=W_/2-.55;z=2
    def e(L_):   # stroken in de voorkant van de fles, elk van x0 tot x1
        q=[]
        for x0,x1 in L_:
            b=round(x1-x0,3);m=(x0+x1)/2
            for Q,(dx,dy) in kant:s=1 if dy<0 else -1;q.append(recht(.8 if dx else b,b if dx else .8,Q,dx*(w/2-.4)+(0 if dx else m*s),dy*(w/2-.4)+(-m if dx else 0)))
        return ' + '.join(q)
    L.cil('glas','voet',0,1.5,v(w));L.cil('glas','trede',1.5,.5,v(w-.5));h_=W_/2
    z=round(.58*H-.3,2);zb=round(z-.45,2);L.cil('glas','kern',2,z-2,f'{v(w)} - ({e([(-h_,h_)])})')
    lijst=[(-h_,2),(h_,2),(h_,z),(-h_,z)];veld=[(-F_,2.5),(F_,2.5),(F_,zb-.4),(F_-.4,zb),(.4-F_,zb),(-F_,zb-.4)]
    ovaal=[(.95*math.cos(math.pi*k/8),zb-.75+.45*math.sin(math.pi*k/8)) for k in range(16)]
    fig=[(-.2,4.9),(.35,4.8),(.3,5.4),(.65,5.8),(.25,6.1),(.3,6.6),(-.05,6.95),(-.35,6.5),(-.2,6.05),(-.6,5.7),(-.3,5.3)]   # klein licht figuurtje, vorm ingevuld
    vlak=[(-F_-.1,2.4),(.5,2.4),(.2,3.2),(-.4,3.5),(-.5,4.2),(-.95,4.8),(-F_-.1,5.4)]   # lichte partij linksonder
    for Q,(dx,dy) in kant:
        at=pl([((q[1] if dx else q[0]),0) for q in Q]);g=lambda V:f'repeat({veelhoek(V)}, at: {at})';x0,y0=Q[0]
        vlk=f'yz({round(x0+dx*(w/2-.8),3)} mm)' if dx else f'xz({round(-(y0+dy*(w/2-.8)),3)} mm)';dn=', down: true' if dx<0 else ''
        for k,nm,V in(('creme','lijst',f'{g(lijst)} - {g(veld)} + {g(ovaal)} + {g(fig)} + {g(vlak)}'),('groen','veld',f'{g(veld)} - {g(ovaal)} - {g(fig)} - {g(vlak)}')):
            L.n+=1;q=f'{nm}_{L.n}';L.k.setdefault(k,[]).append(f'  sketch {q}_vorm on {vlk} {{ p = {V} }}\n  {q} = extrude({q}_vorm, 0.8 mm{dn})\n')
    L.cil('glas','romp',z,.58*H-z,v(w));z=versmal(L,'glas','schouder',.58*H,w,w-2,.05*H,v)
    d=min(4.4,w*.68);L.cil('glas','nek',z-.1,.03*H+.1,rond(d-1,P));z+=.03*H;q=lambda x:duig(x,P,8,.14)
    L.cil('creme','kap',z,.19*H,q(d-.1));L.cil('creme','kapbocht',z+.19*H,.02*H,rond(d-.5,P));L.cil('creme','kaptop',z+.21*H,H-z-.21*H,q(d))
def veel(d,P,n=30):   # veelhoek met dertig vlakjes: ronder dan een kleine cirkel in het rekennet
    V=pl([(round(d/2*math.cos(2*math.pi*i/n),3),round(d/2*math.sin(2*math.pi*i/n),3)) for i in range(n)]);return ' + '.join(f'repeat(polygon({V}), at: {pl(P[i:i+60])})' for i in range(0,len(P),60))
def soortD(L,P,H,d,voor=()):
    """ronde kegelfles van glas: brede vlakke voet, zachte schouder, korte hals met ring, brede platte stop en een ovaal in relief
    in het glas zelf (waargenomen door Olaf Janssen op foto 3). Lichtgroen glas is gekozen: op de foto is het glas helder"""
    v=lambda x:veel(x,P);zv=1.9;zs=round(.575*H,2);d1=round(d*.66,2);t=(d-.04-d1)/2/(zs-zv)
    L.cil('glas','voet',0,zv,v(d));z=versmal(L,'glas','kegel',zv,d-.04,d1,zs-zv,v)
    z=versmal(L,'glas','schouder',z-.02,d1-.04,2.3,.75,v);L.cil('glas','nek',z-.3,.76*H-z+.3,v(2.2));L.cil('glas','ring',.725*H,.55,v(3.1))
    z=round(.76*H-.05,2);h=H-z   # platte stop, van voren gezien een waaier met afgeronde hoeken
    V=[(-1.35,z),(1.35,z),(2.2,round(z+.45*h,2)),(2.48,round(z+.7*h,2)),(2.45,round(H-.35,2)),(2.05,H),(-2.05,H),(-2.45,round(H-.35,2)),(-2.48,round(z+.7*h,2)),(-2.2,round(z+.45*h,2))]
    for y in sorted(set(q[1] for q in P)):
        L.n+=1;L.k.setdefault('glas',[]).append(f'  sketch stop_{L.n}_plan on xz({round(-y-1.05,2)} mm) {{ r = repeat(polygon({pl(V)}), at: {pl([(q[0],0) for q in P if q[1]==y])}) }}\n  stop_{L.n} = extrude(stop_{L.n}_plan, 2.1 mm)\n')
    n=22;za,zb=2.2,7.6;s=(zb-za)/n
    for i in range(n if voor else 0):   # ovaal, in lagen die de ronde, schuine wand volgen
        q=za+i*s;u=((i+.5)/n-.5)*2;b=3.5*math.sqrt(1-u*u);r=(d-.04)/2-t*(q-zv)+.38;w=math.asin(b/2/r);m=9
        V=[(round(r*math.sin(-w+2*w*j/m),3),round(-r*math.cos(-w+2*w*j/m),3)) for j in range(m+1)];ri=r-1.1;V+=[(round(ri*math.sin(w),3),round(-ri*math.cos(w),3)),(round(-ri*math.sin(w),3),round(-ri*math.cos(w),3))]
        L.cil('glas','ovaal',q,s+.02,f'repeat(polygon({pl(V)}), at: {pl(voor)})')
def soortE(L,P,H,w):
    """grote vierkante glazen pot (linker toonbank, vaag)"""
    L.cil('glas','voet',0,.66*H,recht(w,w,P));L.cil('glas','schouder',.66*H,1.8,recht(w,w,P),45);L.cil('glas','nek',.66*H+1.5,.84*H-.66*H-1.5,rond(4.2,P));L.cil('creme','stop',.84*H,.16*H,rond(5.2,P))
def soortG(L,P,H,w):
    """groot glazen vat met een ruitvormig relief (linker toonbank, vaag); hier als ribben"""
    s=w-1.2;rib=' + '.join(recht(.8,w,P,dx)+' + '+recht(w,.8,P,0,dx) for dx in(-3,0,3))
    L.cil('glas','voet',0,2.4,recht(w,w,P));L.cil('glas','vat',2.3,.62*H-2.3,recht(s,s,P));L.cil('glas','rib',2.3,.62*H-2.3,rib)
    for i in range(3):L.cil('glas','band',.2*H+i*.15*H,.8,recht(w,w,P))
    L.cil('glas','schouder',.62*H,2,recht(w,w,P),45);L.cil('glas','nek',.62*H+1.7,.82*H-.62*H-1.7,rond(4.6,P));L.cil('creme','stop',.82*H,.18*H,rond(5.4,P))
def soortF(L,P,H,d):
    """sierflacon met een stop als een figuurtje (linker toonbank, vaag)"""
    v=lambda x:rond(x,P);L.cil('glas','voet',0,.4*H,v(d));z=versmal(L,'glas','schouder',.4*H,d,2.6,.16*H,v);L.cil('glas','nek',z-.3,.64*H-z+.3,v(2.5))
    L.cil('creme','rok',.64*H,.2*H,v(4),14);L.cil('creme','hoofd',.83*H,.17*H,v(2.4))
KL={'krans':(CREME,'kransen'),'glas':(GLAS,'glas'),'creme':(CREME,'licht'),'rood':(ROOD,'doppen'),'groen':(GRN,'etiketten')};FLES={}
def groep(fn,titel,L,plaat,plaatkleur):
    volg=[plaatkleur]+[k for k in L.k if k!=plaatkleur];FLES[fn]=volg
    for k in volg:
        s=''.join(L.k.get(k,[]))
        if k==plaatkleur:s='  // Alle flessen staan samen op een plaat: een stevig onderdeel\n'+f'  sketch plaat_plan on xy {{ p = {plaat} }}\n  plaat = extrude(plaat_plan, 1.4 mm)\n'+s
        part(f'{fn}_{k}',f'{titel}, {KL[k][1]}',s+O+(bed('plaat.bottom') if k==plaatkleur else ''),DGLAS if k=='glas' and fn.startswith('ring_b') else KL[k][0],3,40,fn.replace('_',''))
def kring(R,steek,tel,r0=0):
    P=[]
    for j in range(tel):
        r=R-j*steek[1];n=int(2*math.pi*r/steek[0]);P+=[(round(r*math.cos(2*math.pi*(i+.5*(j%2))/n+r0),2),round(r*math.sin(2*math.pi*(i+.5*(j%2))/n+r0),2)) for i in range(n)]
    return P
def ringplaat(a,b):return f'circle(r: {a} mm) - circle(r: {b} mm)'
BU=lambda K,R:[q for q in K if math.hypot(*q)>R-.5]
L=Laag();KA=kring(41.6,(6.2,6),4,-math.pi/2);soortA(L,BU(KA,41.6),15.7,5.3,'groen',BU(KA,41.6),True);eenvoudA(L,[q for q in KA if math.hypot(*q)<41],15.7,5.3,'groen');groep('ring_a_onder','Flessenring, grote slanke flessen',L,ringplaat(44.6,14.6),'creme')
L=Laag();KA=kring(38.6,(5,4.9),5,-math.pi/2);soortA(L,BU(KA,38.6),13.5,4.6,'rood',BU(KA,38.6),True);eenvoudA(L,[q for q in KA if math.hypot(*q)<38],13.5,4.6,'rood');groep('ring_a_boven','Flessenring, kleine slanke flessen',L,ringplaat(41.2,12.1),'creme')
L=Laag();soortB1(L,kring(42,(5.6,5.4),5),14.2,4.8,42);groep('ring_b_onder','Flessenring, tonvormige flessen van donker glas',L,ringplaat(44.6,14.6),'creme')
KB=kring(38,(5.7,5.5),5,-math.pi/2);L=Laag();soortB2(L,KB,13.4,4.6,BU(KB,38));groep('ring_b_boven','Flessenring, vierkante flacons met geplooide kap',L,ringplaat(41.2,12.1),'creme')
# toonbank: vier L-vormige bladen, nul = midden van de toonbank
def rij(x0,x1,st):n=int((x1-x0)/st+1e-6)+1;return [round(x0+(x1-x0)*i/max(1,n-1),2) for i in range(n)]
def Lplaat(P):return 'polygon(['+', '.join(f'[{x} mm, {y} mm]' for x,y in P)+'], corner: 1 mm)'
CR=(-117.6,-109,-100.4)
# linksvoor: rechthoekige glazen flessen langs de voorkant, kegelflessen in het midden; links grote potten en een sierflacon
vo=[(x,y) for y in CR for x in rij(-117.6,-47.6,10)];E_=[(-115.6,-61),(-115.6,-35),(-103,-35),(-103,-61)];F_=[(-116.4,-48)];zi=[(x,y) for x in CR for y in(-90,-80,-70)]+[(x,y) for x in CR for y in(-22.4,-12.8)]+[(-104,-48)]
YD=(-118.4,-111.5,-104.6)
L=Laag('glas');soortC(L,vo+zi,16.4,6.7,[([p for p in vo if p[1]==CR[0]],(0,-1)),([p for p in zi if p[0]==CR[0]]+[(CR[0],y) for y in CR[1:]],(-1,0))])
soortE(L,[E_[0],E_[2],E_[3]],18.6,9.6);soortG(L,[E_[1]],20,10.4);soortF(L,F_,22,6.4);soortD(L,[(x,y) for y in YD for x in rij(-38,-4.6,6.68)],14.4,6.2,[(x,YD[0]) for x in rij(-38,-4.6,6.68)])
groep('blad_lv','Flessenblad linksvoor, rechthoekige flessen en kegelflessen',L,Lplaat([(-122,-122),(-1,-122),(-1,-96),(-96,-96),(-96,-1),(-122,-1)]),'glas')
# rechtsvoor: kegelflessen tot net voorbij het midden, dan hoge flessen (rechterzijde is een gok)
A4=(-117.6,-109.4,-101.2)
L=Laag();soortD(L,[(x,y) for y in YD for x in(4.6,11.3)],14.4,6.2,[(x,YD[0]) for x in(4.6,11.3)])
soortA(L,[(x,y) for y in A4 for x in rij(20.6,117.6,8.8)]+[(-a,y) for a in A4 for y in rij(-92.4,-5,8.7)],19.4,6.4,'groen',[(x,A4[0],0) for x in rij(20.6,117.6,8.8)]+[(-A4[0],y,math.pi/2) for y in rij(-92.4,-5,8.7)],slank=True)
groep('blad_rv','Flessenblad rechtsvoor, kegelflessen en hoge flessen',L,Lplaat([(1,-122),(122,-122),(122,-1),(95.4,-1),(95.4,-95.4),(1,-95.4)]),'creme')
# linksachter: rechthoekig glas gaat over in hoge flessen (de achterzijde is een gok)
L=Laag();soortC(L,[(x,y) for x in CR for y in rij(6,45,9.7)],16.4,6.7,[([(CR[0],y) for y in rij(6,45,9.7)],(-1,0))])
soortA(L,[(x,y) for x in A4 for y in rij(55,117.6,8.8)]+[(x,-a) for a in A4 for x in rij(-92.4,-5,8.7)],19.4,6.4,'groen',[(A4[0],y,-math.pi/2) for y in rij(55,117.6,8.8)],slank=True)
groep('blad_la','Flessenblad linksachter, rechthoekige en hoge flessen',L,Lplaat([(-122,1),(-95.4,1),(-95.4,95.4),(-1,95.4),(-1,122),(-122,122)]),'creme')
# rechtsachter: smaller, want daar staat de middenzuil (gok)
L=Laag();soortA(L,[(x,y) for x in(117.6,109.2) for y in rij(5,117.6,8.6)]+[(x,117.6) for x in rij(5,100.4,8.6)],19.4,6.4,'groen',[],slank=True)
groep('blad_ra','Flessenblad rechtsachter, hoge flessen',L,Lplaat([(122,1),(122,122),(1,122),(1,112.8),(103.8,112.8),(103.8,1)]),'creme')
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
part('schaal_lijst','Leeuwenschaal, vergulde rand','  sketch p on xz { q = polygon([[56 mm, 18.8 mm], [57.6 mm, 18.8 mm], [57.6 mm, 21 mm], [58.8 mm, 21.6 mm], [58.8 mm, 24 mm], [56 mm, 24 mm]]) }\n  ring = revolve(p, axis: y)\n'+'''  // Kraallijst
  sketch kraal_vorm on xz(56.6 mm) { p = circle(d: 1.9 mm, center: [0, 19.9 mm]) }
  kraal = extrude(kraal_vorm, 1.7 mm)
  kralen = spin(kraal, count: 70, about: z)
'''+O,GOUD,3,40,'schaal')
LIN=[(28.2,27),(25.6,23.6),(22,19.4),(19.5,15.5),(10,13.2),(3,12.7),(0,12.7),(0,12),(10.3,12),(20.2,14.7),(22.8,18.9),(26.3,23),(29,26.6),(29,27)]
part('kom_zink','Kom, zinken binnenkant',f'  sketch p on xz {{ q = polygon({pl(LIN)}) }}\n  bak = revolve(p, axis: y)\n'+'''  // Afvoer op het laagste punt: zeven zeefgaatjes (reconstructie)
  sketch zeef_plan on xy(13.3 mm) { p = circle(d: 0.9 mm) + spin(circle(d: 0.9 mm, center: [1.55 mm, 0]), count: 6) }
  zeef = cut(zeef_plan, depth: 1.5 mm)
'''+O,ZINK,3,40,'kom')
part('schaal','Leeuwenschaal',rev('schaal',[(0,0),(31,0),(31.5,1.5),(30.5,3),(33,5),(41,6),(49,9.4),(53.2,11),(54.8,11.6),(54.8,12.2),(53.8,12.2),(56.8,18.8),(57.6,18.8),(57.6,21),(58.8,21.6),(58.8,24),(0,24)])+'''  // Geribbelde band onderaan
  sketch ribbel_plan on xy(0.2 mm) { p = rect(1.5 mm, 3 mm, center: [0, -31 mm]) }
  ribbel = extrude(ribbel_plan, 2.8 mm)
  ribbels = spin(ribbel, count: 48, about: z)
  // Vakjes voor de drie drakenkoppen
  sketch draakvak on schaal.top { v = rect(4.3 mm, 4.3 mm, center: [0, -51 mm]) + rect(4.3 mm, 4.3 mm, center: [36.06 mm, -36.06 mm], turn: 45 deg) + rect(4.3 mm, 4.3 mm, center: [-36.06 mm, -36.06 mm], turn: 45 deg) }
  draakgaten = cut(draakvak, depth: 3.3 mm)
  // Vier gaatjes voor de pennen op de ruggen van de ridders
  ruggaten = hole(schaal.bottom, at: '''+pl([(rot(28,0,a)[0],-rot(28,0,a)[1]) for a in(-93,-41,-144,90)])+''', d: 4.5 mm, depth: 2.6 mm)
'''+'''  // Vergulde rand is een eigen deel
  sketch randvak on xz { p = polygon([[56 mm, 18.8 mm], [70 mm, 18.8 mm], [70 mm, 25 mm], [56 mm, 25 mm]]) }
  randgroef = cut(randvak, axis: y)
'''+klik('onder','schaal.bottom',PA)+klik('boven','schaal.top',PB)+O+bed('schaal.top'),ZINK,3,15,'schaal')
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
'''+klik('onder','kern.bottom',PB)+klik('boven','kern.top',PA)+O+bed('kern.bottom'),ZINK,3,20)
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
for k in range(4): put('platform_'+K[k],'platform_'+K[k],(0,0,0))
for k in range(4):
    x,y=R2(-87,0,90*k);put('koppel_'+K[k],'vlinder',(x,y,0.2),90*k)
sec('Kast: kern, twaalf wandvakken, vier hoekstijlen, vier bladen')
put('kern','kern',(0,0,8))
Z={'v':0,'r':90,'a':180,'l':270}
for s,a in Z.items():
    xs=[-109,-41.5,41.5]
    for i in range(3):
        x,y=R2(xs[i],-119,a)
        if s in 'ra':put(f'wand_vlak_{s}{i+1}','wand_vlak',(x,y,8),a,f', vak: {i}');continue
        for f in('wand_rood','wand_goud','wand_groen'):put(f'{f}_{s}{i+1}',f,(x,y,8),a,f', vak: {i}')
        put(f'opschrift_{s}{i+1}',f'opschrift_{i+1}',(x,y,8),a)
for k in range(4):
    x,y=R2(-119,-119,90*k);put('hoekstijl_'+K[k],'hoekstijl',(x,y,8),90*k)
    put('blad_'+K[k],'blad',(0,0,89),90*k)
sec('Acht zuiltjes met leeuwen: vier links en vier voor, met messing stangen')
for s,a,L in(('v',0,VOOR),('l',270,LINKS)):
    for i,(x,y) in enumerate(L):
        for f in('zuil_rood','zuil_goud','leeuw'):
            put(f'{f}_{s}{i+1}',{'v1':'leeuw_hoek_voor','l4':'leeuw_hoek_links'}.get(s+str(i+1),f) if f=='leeuw' else f,(x,y,8),a)
put('stang_v','stang',(3.6,-143,110.6),0);put('stang_l','stang',(-136,.2,110.6),270)
put('stang_hoek','stang_hoek',(-127,-132.15,110.6),-50.32)
sec('Drie etageres met kommen; de zuil staat in het vierde kwart')
for k,(x,y) in {'vl':(-75,-75),'vr':(75,-75),'al':(-75,75)}.items():
    put('etagevoet_'+k,'etagevoet',(x,y,94));put('etage_onder_'+k,'etage_onder',(x,y,118));put('etage_boven_'+k,'etage_boven',(x,y,138))
    for r_,z_ in(('onder',122),('boven',141)):
        n_=('ring_b_' if k=='vl' else 'ring_a_')+r_
        for f in FLES[n_]:put(f'{n_}_{f}_{k}',f'{n_}_{f}',(x,y,z_))
    put('kom_goud_'+k,'kom_goud',(x,y,155));put('kom_band_'+k,'kom_band',(x,y,155));put('kom_zink_'+k,'kom_zink',(x,y,155));kd={'vl':-16,'vr':-28,'al':-13}[k];put('kom_versiering_'+k,'kom_versiering_'+k,(x,y,155),kd)
for n_ in('blad_lv','blad_rv','blad_la','blad_ra'):
    for f in FLES[n_]:put(f'{n_}_{f}',f'{n_}_{f}',(0,0,94))
sec('Middenzuil, gericht op de hoek linksvoor')
for f,z in(('trommel',94),('ridderbasis',118),('ridderbasis_band',118),('schacht',144),('schaal',209),('schaal_band',209),('schaal_lijst',209),('reservoir_lijst',284),('schaal_sier',209),('ridderbasis_sier',118),('reservoir_rank_band',284),('reservoir_rank',284),('wapenkern',233),('reservoir',284),('deksel',309)):put(f,f,(CX,CY,z),-45)
EXTRA=[]
exec(open(HIER+'deel3_figuren.py',encoding='utf8').read())
A.append('}')
open(D+'main.asm.txt','w',encoding='utf8').write('\n'.join(A)+'\n')
if not os.path.exists(D+'design.json'):
    json.dump({"v":1,"createdOnFiles":{"v":1,"at":"2026-12-25T10:30:00Z"},"title":"Arnhemsche Eau de Cologne-fontein","units":"metric","couldInjure":False,"hideNote":True,"risks":[],"suggest":[{"title":"Try it","about":"Loop om de fontein in de zaal"},{"title":"Build it","about":"Printen en in elkaar klikken"},{"title":"Test clicks","about":"Schatting: klemt het nopje goed?"}]},open(D+'design.json','w',encoding='utf8'),ensure_ascii=False,indent=1)

json.dump(PLACED,open(HIER+'plaatsing.json','w'))
