"""Kijkt na of elke link naar Delpher op de goede krantenpagina uitkomt.

    python scripts/kranten/controleer_links.py [-v] [map om KB-bestanden in te bewaren]

Delpher opent een artikel (…:a0022) altijd op de eerste pagina ervan. Een lange rubriek kan een pagina eerder beginnen
dan ons bericht. Dan moet de link naar de pagina zelf gaan (…:p006). Per bericht wordt vergeleken:
  1. het paginanummer dat wij noemen, 2. de pagina waar de link op uitkomt, 3. de pagina waar de uitsnede vandaan komt,
  4. of het artikel de uitsnede bevat, 5. of de tekst op die plek past bij de voorleestekst of het citaat.
De indeling in artikelen en de herkende tekst komen van de KB. Alleen fouten worden genoemd, met -v alle berichten. Het programma eindigt met code 1 als er iets fout is.
"""
import html,json,pathlib,re,sys,tempfile,urllib.request
from concurrent.futures import ThreadPoolExecutor
W=pathlib.Path(__file__).resolve().parents[2];sys.path[:0]=[str(W/'scripts/kranten'),str(W/'scripts/website')]
from knip_berichten import BERICHTEN
import maak_berichten as mb
MAP=pathlib.Path(next((a for a in sys.argv[1:] if a[0]!='-'),None) or pathlib.Path(tempfile.gettempdir())/'krantenlinks');MAP.mkdir(parents=True,exist_ok=True)
def haal(u):
    p=MAP/(re.sub(r'\W','_',u)+'.xml')
    if not p.exists():
        with urllib.request.urlopen(urllib.request.Request('https://resolver.kb.nl/resolve?urn='+u,headers={'User-Agent':'bronnencontrole/1.0'}),timeout=50) as r:p.write_bytes(r.read())
    return p.read_text('utf-8','replace')
nr=lambda p:int(re.search(r':p?0*(\d+)$',p)[1])
def zones(art):
    """[(pagina, [vakken])] van een artikel, in de volgorde van de KB"""
    t=haal(art.rsplit(':',1)[0]);m=re.search(re.escape(art)+r':zoning">(.*?)</dcx:zoning>',t,re.S)
    return [(p,[tuple(int(re.search(k+r'="(-?\d+)"',a)[1]) for k in('hpos','vpos','width','height')) for a in re.findall(r'<dcx:area [^>]*>',d)]) for p,d in re.findall(r'<dcx:article-part [^>]*pageid="([^"]+)"[^>]*>(.*?)</dcx:article-part>',m[1],re.S)] if m else []
def dekt(vak,Z):
    x,y0,y1,b=vak;n=0
    for i in range(20):
        for j in range(20):u,v=x+b*(i+.5)/20,y0+(y1-y0)*(j+.5)/20;n+=any(a<=u<=a+c and q<=v<=q+h for a,q,c,h in Z)
    return n/400
def tekst(delen):
    g=lambda s,k:float((re.search(r'\b'+k+r'="([-\d.]+)',s) or (0,0))[1]);R=[]
    for p,(x,y0,y1,b) in delen:
        for s in re.findall(r'<String\b[^>]*>',haal(p+':alto')):
            if x<=g(s,'HPOS')+g(s,'WIDTH')/2<=x+b and y0<=g(s,'VPOS')+g(s,'HEIGHT')/2<=y1:R.append(html.unescape((re.search(r'\sCONTENT="([^"]*)"',s) or (0,''))[1]))
    return R
norm=lambda t:{w for w in re.findall(r'[a-zà-ÿ]{5,}',t.lower())}
def bekijk(b):
    naam,pag,url,cit=b;fout=[];let=[];d=BERICHTEN.get(naam) or NOOT.get(naam);noem=[int(v) for v in re.findall(r'\d+',str(pag or ''))]
    if 'resolver.kb.nl' not in url:return naam,pag,url,[],['niet in Delpher'],None
    u,*meer=url.split('urn=')[1].split(',')
    if re.search(r':p?\d+$',u):open_=[nr(u)]
    else:
        Z=zones(u);ZZ=Z+[z for a in meer for z in zones(a)];open_=[nr(p) for p,_ in Z] or [0]
        if d:
            c=min(max((dekt(v,z) for q,z in ZZ if q==p),default=0) for p,v in (d if meer else d[:1]))
            if c<.6:fout.append(f'artikel dekt de uitsnede maar voor {c:.0%}')
    if noem and open_[0]!=noem[0]:fout.append(f'link opent p. {open_[0]}, wij noemen p. {noem[0]}')
    if len(set(open_))>1:let.append(f'artikel loopt over p. {sorted(set(open_))}')
    if d:
        k=list(dict.fromkeys(nr(p) for p,_ in d))
        if d[0][0].rsplit(':',1)[0]!=u.rsplit(':',1)[0]:fout.append('andere krant dan de uitsnede')
        if not noem or k[:len(noem)]!=noem:fout.append(f'uitsnede van p. {k}, wij noemen {noem}')
        f=W/f'scripts/website/voorleesteksten/{naam}.txt';w=norm(f.read_text('utf-8') if f.exists() else VOOR.get(naam) or cit);s=norm(' '.join(tekst(d)));let.append(f'tekst {len(w&s)/max(1,len(w)):.0%}')
        if len(w)>=8 and len(w&s)/len(w)<.35:fout.append('tekst past slecht')
    else:let.append('geen vak van de uitsnede bekend')
    return naam,pag,url,fout,let,d
VOOR=dict(re.findall(r'^## (\S+)\n(.*?)(?=^## |\Z)',(W/'scripts/website/voorleesteksten/berichten.txt').read_text('utf-8'),re.S|re.M))
NOTEN=json.loads((W/'scripts/kranten/noten.json').read_text('utf-8'));NOOT={n['bestand']:[(p,tuple(v)) for p,v in n['delen']] for n in NOTEN}
L=[(b[0],b[3],b[4],'') for b in mb.B]+[(b['bestand'],b['pagina'],b['url'],b.get('citaat') or '') for b in mb.MEER]+[(n['bestand'],n['pagina'],mb.KB+n['artikel'],'') for n in NOTEN if n.get('artikel')]
# de artikelen in het voorstel voor Wikimedia Commons horen bij dezelfde uitsneden
sys.path.insert(0,str(W/'scripts/commons'));import gegevens
for v in vars(gegevens).values():
    if isinstance(v,dict):
        for k,g in v.items():
            b=next((b for b in mb.B if b[0] and str(k)[:10]==b[0][:10]),None)
            if b and isinstance(g,tuple) and isinstance(g[1],list) and g[1]:L.append((b[0],b[3],mb.KB+','.join(g[1]),''))
if __name__=='__main__':
    def veilig(b):
        try:return bekijk(b)
        except Exception as e:return b[0],b[1],b[2],[f'niet na te kijken: {type(e).__name__} {e}'],[],None
    with ThreadPoolExecutor(6) as ex:R=list(ex.map(veilig,L))
    for n,p,u,f,l,_ in R:
        if f or '-v' in sys.argv:print('FOUT ' if f else 'goed ',n,'| p.',p,'|',u.split('=')[-1],'|','; '.join(f+l))
    k=[r for r in R if r[3]];print(len(R),'links bekeken,',len(k),'fout');sys.exit(bool(k))
