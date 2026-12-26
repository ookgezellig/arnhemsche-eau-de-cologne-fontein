"""Maakt de freesversie: dezelfde houten fontein als lasersnijden.py, maar dan voor een freesmachine (CNC-router).

Gebruik (vanuit de hoofdmap):
  python scripts/frezen.py             alles: vellen (SVG en DXF), controle, PDF en voorbeelden
  python scripts/frezen.py controle    alleen de controle

Nodig: hetzelfde als voor lasersnijden.py.

Wat er anders is dan bij de laser
  1. Een frees is rond en laat in een binnenhoek hout staan. In elke rechte binnenhoek komt daarom een
     rond hapje, zodat de hoekige lip van het andere deel er toch in past.
  2. De lijnen zijn de echte omtrek van het hout. De breedte van de frees is niet verrekend: dat doet het
     programma van de freesmachine. Gaten en omtrekken staan daarvoor in aparte lagen.
  3. Er is meer ruimte tussen de delen en langs de rand, voor de frees en de klemmen.
De controle rekent uit wat een frees van FREES mm laat staan, en zet de delen daarmee in elkaar.
"""
import math,os,sys
import numpy as np
from PIL import Image
import bouwplaat as bp
import lasersnijden as ls
from lasersnijden import oppervlak,verschuif,op_vel,pad,STAPPEN,HOOFD,SCHAAL,DIKTE,VEL

FREES=2.0                # dikte van de frees in mm
HAP=FREES/2+.03          # straal van de hapjes: iets ruimer dan de frees, anders slaan sommige programma's ze over
ls.KERF=0.;ls.LUCHT=6.;ls.RAND=12.
UIT=os.path.join(HOOFD,'frezen');WEB=os.path.join(HOOFD,'site','beelden','frezen')

# ---------- hapjes in de binnenhoeken ----------
def hoeken(P,gat=False):
    """rechte binnenhoeken: (nummer van het punt, richting van de hoek naar het midden van de frees)"""
    P=np.asarray(P,float);sg=np.sign(oppervlak(P))*(-1 if gat else 1);e0=P-np.roll(P,1,0);e1=np.roll(P,-1,0)-P;l0=np.linalg.norm(e0,axis=1);l1=np.linalg.norm(e1,axis=1);e0/=l0[:,None];e1/=l1[:,None]
    kr=(e0[:,0]*e1[:,1]-e0[:,1]*e1[:,0])*sg;co=(e0*e1).sum(1)
    return [(i,(e1[i]-e0[i])/np.linalg.norm(e1[i]-e0[i])) for i in range(len(P)) if kr[i]<-.98 and abs(co[i])<.18 and min(l0[i],l1[i])>=1.4]
def happen(P,gat=False,r=HAP):
    """zet in elke rechte binnenhoek een rond hapje dat precies door de hoek gaat"""
    P=np.asarray(P,float);n=len(P);H=dict(hoeken(P,gat));R=[]
    for i in range(n):
        if i not in H:R.append(P[i]);continue
        p,a,b=P[i],P[i-1],P[(i+1)%n];la,lb=np.linalg.norm(a-p),np.linalg.norm(b-p);ea,eb=(a-p)/la,(b-p)/lb;c=p+(ea+eb)/np.linalg.norm(ea+eb)*r
        k=2*r*float((ea+eb)@ea)/np.linalg.norm(ea+eb)                       # zo ver loopt het hapje langs elke kant
        # is de kant te kort voor twee hapjes, dan komen ze in het midden bij elkaar
        ma=la/2 if (i-1)%n in H and 2*k>la else None;mb=lb/2 if (i+1)%n in H and 2*k>lb else None
        assert (ma or k<la) and (mb or k<lb),('kant te kort voor een hapje',p)
        q0,q1=p+ea*k-c,p+eb*k-c;h0,h1=(math.atan2(q[1],q[0]) for q in(q0,q1));hp=math.atan2(*(p-c)[::-1]);w=lambda x:(x+math.pi)%(2*math.pi)-math.pi
        A=np.concatenate([hp+w(h0-hp)*np.linspace(1,0,13),hp+w(h1-hp)*np.linspace(0,1,13)[1:]]);B=c+r*np.c_[np.cos(A),np.sin(A)]
        for m,e,vast in((ma,ea,0),(mb,eb,-1)):
            if m:
                B=B[(B-p)@e<m-1e-6];y=math.sqrt(max(0,r*r-(m-(c-p)@e)**2));dw=eb if e is ea else ea;x=p+e*m+dw*((c-p)@dw-y)
                B=np.r_[[x],B] if vast==0 else np.r_[B,[x]]
        R+=list(B)
    return ls.schoon(R)
def frees(DD):
    """voor alle delen; lip en gl blijven de hoekige vormen, want daarmee wordt gemeten"""
    n=0
    for D in DD:n+=len(hoeken(D.om))+sum(len(hoeken(g,True)) for g in D.gaten);D.recht=(D.om,D.gaten);D.gaten=[happen(g,True) for g in D.gaten];D.om=happen(D.om)
    return n

# ---------- wat laat de frees staan? ----------
def schijf(m,r):
    """verbreed m met een echte cirkel van r beeldpunten"""
    h,w=m.shape;y,x=np.ogrid[-r:r+1,-r:r+1];k=np.zeros((h+2*r,w+2*r),np.float32);k[:2*r+1,:2*r+1]=(x*x+y*y<=r*r+.5);M=np.zeros_like(k);M[:h,:w]=m;return np.fft.irfft2(np.fft.rfft2(M)*np.fft.rfft2(k),k.shape)[r:r+h,r:r+w]>.5
class Gefreesd(ls.Raster):
    """het hout zoals het uit de machine komt: waar de frees niet bij kan, blijft hout staan"""
    def __init__(r,D):
        super().__init__(D);n=int(round(FREES/2*r.q));m=np.pad(r.m,2*n+2);leeg=schijf(~schijf(m,n),n)[2*n+2:-2*n-2,2*n+2:-2*n-2];r.echt=r.m.copy();r.m=~leeg
        er=lambda m,f:np.asarray(Image.fromarray((m*255).astype('uint8')).filter(f))>0
        r.krap=er(r.m,ls.ImageFilter.MinFilter(5));r.ruim=er(r.m,ls.ImageFilter.MaxFilter(5))
ls.Raster=Gefreesd
def afstand(p,C):
    """kleinste afstand van punt p tot de randen C"""
    d=9e9
    for P in C:a=P;b=np.roll(P,-1,0);e=b-a;u=np.clip(((p-a)*e).sum(1)/(e*e).sum(1),0,1);d=min(d,float(np.linalg.norm(p-a-e*u[:,None],axis=1).min()))
    return d
def freescontrole(DD):
    """komt de frees precies tot in elke rechte binnenhoek, zonder ander hout te raken?"""
    n=0;krap=9.;fout=[];zonder=0;smal=[]
    for D in DD:
        C=[D.om,*D.gaten]
        for P,gat in[(D.recht[0],False)]+[(g,True) for g in D.recht[1]]:
            for i,u in hoeken(P,gat):
                n+=1;c=P[i]+u*FREES/2;a=afstand(c,C);krap=min(krap,a);zonder+=afstand(c,[D.recht[0],*D.recht[1]])<FREES/2-.01
                if a<FREES/2-.005:fout.append((D.nr,P[i].round(1).tolist(),round(a,3)))
        r=Gefreesd(D);rest=r.m&~r.echt;er=np.asarray(Image.fromarray((rest*255).astype('uint8')).filter(ls.ImageFilter.MinFilter(3)))>0
        if er.any():smal.append((D.nr,round(float(rest.sum())/r.q**2,1)))
    return {'binnenhoeken met een hapje':n,'waarvan de frees er zonder hapje niet in kwam':int(zonder),'binnenhoeken waar de frees niet in komt':fout,'kleinste ruimte om het midden van de frees (mm, moet minstens %g zijn)'%(FREES/2):round(krap,3),'plekken waar buiten de hoeken hout blijft staan (deel, mm2)':smal}

# ---------- bestanden ----------
def lagen(PL,v):
    A,B,G,O=[],[],[],[]
    for D,w,h,o in PL:
        if w!=v:continue
        f=op_vel(D,h,o)
        if D.vlak:A.append([f(P) for P in D.vlak])
        B+=[(f(P),z) for P,z in D.lijn];G+=[f(g) for g in D.gaten];O.append(f(D.om))
    return A,B,G,sorted(O,key=lambda P:abs(oppervlak(P)))
KL=dict(graveren_vlak='#000000',graveren_lijn='#0000ff',gaten='#00a000',omtrek='#ff0000')
def svg(PL,v,dik=.1,kaal=False):
    A,B,G,O=lagen(PL,v);st='fill="none" stroke-width="%g"'%dik;vorm=lambda L:'\n'.join(f'<path d="{pad(P)}"/>' for P in L)
    s=f'<svg xmlns="http://www.w3.org/2000/svg" width="{VEL[0]:g}mm" height="{VEL[1]:g}mm" viewBox="0 0 {VEL[0]:g} {VEL[1]:g}">'+('' if kaal else f'<title>Arnhemsche Eau de Cologne-fontein, frezen, vel {v+1}</title><desc>Zwart en blauw: ondiep graveren. Groen: gaten, frees aan de binnenkant van de lijn. Rood: omtrek, frees aan de buitenkant van de lijn. Triplex {DIKTE:g} mm, frees van {FREES:g} mm of dunner. De breedte van de frees is niet verrekend.</desc>')
    s+=f'\n<g id="graveren-vlak" fill="#000000" fill-rule="evenodd" stroke="none">\n'+'\n'.join('<path d="'+''.join(pad(P) for P in a)+'"/>' for a in A)+f'\n</g>\n<g id="graveren-lijn" {st} stroke="{KL["graveren_lijn"]}">\n'+'\n'.join(f'<path d="{pad(P,z)}"/>' for P,z in B)
    return s+f'\n</g>\n<g id="gaten-binnenkant" {st} stroke="{KL["gaten"]}">\n{vorm(G)}\n</g>\n<g id="omtrek-buitenkant" {st} stroke="{KL["omtrek"]}">\n{vorm(O)}\n</g>\n</svg>\n'
def dxf(PL,v):
    """DXF R12 in mm, y naar boven"""
    A,B,G,O=lagen(PL,v);R=['0','SECTION','2','HEADER','9','$ACADVER','1','AC1009','9','$INSUNITS','70','4','9','$EXTMIN','10','0','20','0','9','$EXTMAX','10',f'{VEL[0]:g}','20',f'{VEL[1]:g}','0','ENDSEC','0','SECTION','2','TABLES','0','TABLE','2','LAYER','70','4']
    for n,c in(('GRAVEREN_VLAK',7),('GRAVEREN_LIJN',5),('GATEN_BINNENKANT',3),('OMTREK_BUITENKANT',1)):R+=['0','LAYER','2',n,'70','0','62',str(c),'6','CONTINUOUS']
    R+=['0','ENDTAB','0','ENDSEC','0','SECTION','2','ENTITIES']
    def pl(P,laag,z=1):
        R.extend(['0','POLYLINE','8',laag,'66','1','70','1' if z else '0'])
        for x,y in P:R.extend(['0','VERTEX','8',laag,'10',f'{x:.4f}','20',f'{VEL[1]-y:.4f}'])
        R.extend(['0','SEQEND'])
    for a in A:
        for P in a:pl(P,'GRAVEREN_VLAK')
    for P,z in B:pl(P,'GRAVEREN_LIJN',z)
    for P in G:pl(P,'GATEN_BINNENKANT')
    for P in O:pl(P,'OMTREK_BUITENKANT')
    return '\n'.join(R+['0','ENDSEC','0','EOF'])+'\n'

# ---------- uitleg, PDF en voorbeelden ----------
def hoekbeeld():
    """tekening: dezelfde gleuf zonder en met hapjes, met de frees erin"""
    G=ls.recht(-7,-1.5,7,1.5);r=FREES/2;k=9;D='M'+'L'.join(f'{x*k:.1f} {y*k:.1f}' for x,y in happen(G,True))+'Z';L=(7-r)*k;K=(1.5-r)*k;a=r*k
    rond=f'M{-L-a} {-K}A{a} {a} 0 0 1 {-L} {-K-a}H{L}A{a} {a} 0 0 1 {L+a} {-K}V{K}A{a} {a} 0 0 1 {L} {K+a}H{-L}A{a} {a} 0 0 1 {-L-a} {K}Z';lip=f'<rect x="{-7*k}" y="{-1.5*k}" width="{14*k}" height="{3*k}" fill="none" stroke="#7a1d17" stroke-width="1" stroke-dasharray="4 3"/>'
    f=lambda x,vorm,t:f'<g transform="translate({x} 34)"><rect x="-84" y="-30" width="168" height="60" fill="#e3c79a"/><path d="{vorm}" fill="#fff"/>{lip}<text y="46" text-anchor="middle" font-size="11">{t}</text></g>'
    return f'<svg viewBox="0 0 360 84" style="position:static;width:120mm;height:28mm;display:block;margin:3mm auto">{f(88,rond,"Zonder hapjes: de lip stoot op de hoeken")}{f(272,D,"Met hapjes: de lip past erin")}</svg>'
def maken(DD,PL,nv,R,H):
    import fitz,tempfile
    from playwright.sync_api import sync_playwright
    from bouwplaat import dataurl,stijl
    mp=tempfile.mkdtemp();os.makedirs(UIT,exist_ok=True);os.makedirs(WEB,exist_ok=True)
    for v in range(nv):
        for e,g in(('svg',svg),('dxf',dxf)):open(os.path.join(UIT,f'fontein-frezen-vel-{v+1}.{e}'),'w',encoding='utf-8',newline='\n').write(g(PL,v))
    RS=[ls.textuur(D,leeg=q) for q in(False,True) for D in DD];MK=ls.maskers(DD)*2;F=ls.stappen(DD,RS,MK,mp);waar={}
    for D,v,*_ in PL:waar.setdefault(D.nr,set()).add(v+1)
    rs=[f'<tr><td>{D.nr}</td><td>{D.naam[0].upper()+D.naam[1:]}</td><td>{max(1,len(D.pose))}</td><td>{", ".join(map(str,sorted(waar[D.nr])))}</td></tr>' for D in DD];half=(len(rs)+1)//2;tab=lambda q:'<table><tr><th>Nr</th><th>Deel</th><th>Aantal</th><th>Vel</th></tr>'+''.join(q)+'</table>'
    m=R['maat gebouwd (mm)'];nl=lambda x:f'{x:.1f}'.replace('.',',');blok=lambda q:''.join(f'<div><img src="{dataurl(F[i],"image/jpeg")}"><h2><b class="n">{i+1}</b>{STAPPEN[i][0]}</h2><p>{STAPPEN[i][1]}</p></div>' for i in q)
    vb=[svg(PL,v,.4,True).split('>',1)[1].rsplit('</svg>',1)[0] for v in range(nv)];plaat=lambda v:f'<svg viewBox="0 0 {VEL[0]:g} {VEL[1]:g}"><rect width="100%" height="100%" fill="#f3e6cd"/>{vb[v]}</svg>'
    css=stijl()+""".uitleg{height:297mm}.vl{display:grid;grid-template-columns:1fr 1fr;gap:3mm 5mm;margin-top:3mm}.vl svg{position:static;width:100%;height:auto;display:block;border:.2mm solid #b9a88a}.vl b{font-size:3.2mm}table{border-collapse:collapse;font-size:3.1mm;line-height:1.22;width:100%}td,th{text-align:left;padding:.25mm 1.5mm;border-bottom:.1mm solid #cfc4ad}.leg i{display:inline-block;width:6mm;height:.7mm;vertical-align:middle;margin:0 1mm 0 0}"""
    html=f"""<!doctype html><html lang="nl"><meta charset="utf-8"><title>De fontein uit hout frezen</title><style>{css}</style><body>
<div class="vel uitleg"><h1>De fontein uit hout frezen</h1>
<p class="in">Met deze bestanden maakt een freesmachine (CNC-router) de fontein van de Arnhemsche Eau de Cologne Fabriek uit triplex. Het zijn dezelfde delen als bij de laserversie, met kleine ronde hapjes in de hoeken. De fontein wordt {nl(m[0]/10)} cm breed, {nl(m[1]/10)} cm diep en {nl(m[2]/10)} cm hoog.</p>
<p><b>Nog niet proefgefreesd.</b> De computer heeft uitgerekend welk hout de frees laat staan en de delen daarmee in elkaar gezet. Niemand heeft ze al echt gefreesd. Frees daarom eerst alleen de pasproef.</p>
<p><b>Waarom hapjes?</b> Een frees is rond en komt niet helemaal in een hoek. In elke rechte binnenhoek zit daarom een hapje, {H} in totaal. Na het bouwen blijven sommige zichtbaar. Vul ze met houtvuller voordat je schildert.</p>{hoekbeeld()}
<p><b>Dit heb je nodig.</b> {nv} platen triplex van {VEL[0]:g} bij {VEL[1]:g} mm, {DIKTE:g} mm dik. Berkentriplex splintert het minst. Een rechte frees van {FREES:g} mm of dunner, en een V-frees om te graveren. Een offerplaat onder het hout. Houtlijm, schuurpapier, een rubberen hamertje en verf.</p>
<p><b>Groter maken?</b> Zet alles op 200%. De fontein wordt dan ongeveer {round(m[2]/5)} cm hoog, uit platen van {VEL[0]*2:g} bij {VEL[1]*2:g} mm en {DIKTE*2:g} mm dik. Dan mag de frees tot {FREES*2:g} mm dik zijn. Dat is steviger en voor veel machines makkelijker.</p>
</div><div class="vel uitleg"><h1>Zo stel je de machine in</h1>
<p class="leg"><b>De kleuren en lagen.</b> <i style="background:#000;height:2mm"></i>Zwart en <i style="background:#00f"></i>blauw: graveren, ongeveer 0,3 mm diep. <i style="background:#00a000"></i>Groen: gaten, frees aan de <b>binnenkant</b> van de lijn. <i style="background:#f00"></i>Rood: omtrek, frees aan de <b>buitenkant</b> van de lijn. In de DXF heten de lagen GRAVEREN_VLAK, GRAVEREN_LIJN, GATEN_BINNENKANT en OMTREK_BUITENKANT.</p>
<p><b>De breedte van de frees</b> is niet verrekend. Stel in je CAM-programma de echte dikte van je frees in. De lijn is precies de rand van het hout.</p>
<p><b>De volgorde.</b> Eerst graveren, dan de gaten, en als laatste de omtrekken. Zo ligt elk deel vast tot het klaar is. Eén uitzondering: in de drie ringen (23) op vel 4 liggen flesjes. Frees die flesjes eerst en daarna pas het gat van de ring, anders ligt dat stuk los.</p>
<p><b>Vasthouden.</b> Laat in de omtrekken bruggetjes staan, zeker bij kleine delen. Zet ze op rechte of ronde stukken en niet op een lip, want die moet passen. Aan de rand van de plaat is ongeveer 1 cm vrij voor klemmen. Kijk of jouw klemmen daar passen.</p>
<p><b>Diepte en snelheid</b> hangen af van je machine en je frees. Ga in een paar rondes door het hout en volg de opgave van de fabrikant. Draag een veiligheidsbril, gehoorbescherming en een stofmasker.</p>
<p><b>Eerst de pasproef.</b> Op vel 1 liggen een kam (P1) en een plaatje (P2). Bij de gleuf van {nl(DIKTE)} moet het plaatje net klemmen. Klemt een andere gleuf beter, zet dan die maat als DIKTE boven in scripts/lasersnijden.py en draai scripts/frezen.py opnieuw. Triplex is zelden precies {DIKTE:g} mm dik, dus sla deze stap niet over.</p>
<p><b>Kwetsbaar.</b> De reling is dun en de halzen van de flesjes ook. Frees die rustig. Graveren mag je overslaan: schrijf de nummers dan met potlood op de delen, met de lijst achterin erbij.</p>
<div class="vl">{''.join(f'<div><b>Vel {v+1}</b>{plaat(v)}</div>' for v in range(nv))}</div></div>
<div class="vel uitleg"><div class="st">{blok(range(4))}</div></div><div class="vel uitleg"><div class="st">{blok(range(4,8))}</div></div>
<div class="vel uitleg"><h1>Alle delen</h1><div style="display:grid;grid-template-columns:1fr 1fr;gap:7mm">{tab(rs[:half])}{tab(rs[half:])}</div>
<p style="margin-top:5mm"><b>Wat klopt en wat is ingevuld.</b> De maten en de omtrekken komen uit het 3D-model van dit project. De voorkant en de linkerkant volgen de foto van 1876. De achterkant en de rechterkant zijn ingevuld, want geen beeld laat ze zien. De figuren zijn hier plat en de schalen zijn gestapelde schijven.</p></div></body></html>"""
    p=os.path.join(mp,'uitleg.html');open(p,'w',encoding='utf-8').write(html);pdf=os.path.join(UIT,'arnhemsche-eau-de-cologne-fontein-frezen.pdf')
    with sync_playwright() as pw:
        b=pw.chromium.launch();q=b.new_page(viewport=dict(width=1800,height=900));q.goto('file:///'+p.replace('\\','/'),wait_until='load');q.evaluate('document.fonts.ready')
        print('tekst die buiten de bladzijde valt (px):',q.evaluate("[...document.querySelectorAll('.vel')].map(e=>e.scrollHeight-e.clientHeight)"));q.pdf(path=pdf,prefer_css_page_size=True,print_background=True,margin=dict(top='0',right='0',bottom='0',left='0'))
        for v in range(nv):
            q.set_content('<style>body{margin:0}svg{display:block;width:1800px;height:900px}</style>'+plaat(v));g=os.path.join(mp,'v.png');q.screenshot(path=g);Image.open(g).convert('RGB').save(os.path.join(WEB,f'vel-{v+1}.webp'),quality=88,method=6)
        b.close()
    print("pagina's",len(fitz.open(pdf)),'grootte (MB)',round(os.path.getsize(pdf)/1e6,2))
if __name__=='__main__':
    DD=ls.bouw();H=frees(DD);K_=freescontrole(DD);PL,nv=ls.indelen(DD);R=ls.controle(DD,PL,nv)
    for k,v in{**K_,**R}.items():print(k,':',v,flush=True)
    if sys.argv[1:]!=['controle']:maken(DD,PL,nv,R,H)
