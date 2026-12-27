"""Maakt site/zoekindex.json: de tekst van alle pagina's, alle krantenberichten en de twee artikelen. Wordt aangeroepen door bouw.py.

Bij o staat de tekst in de oude spelling: 1 = overgeschreven van de scan, 2 = door de computer gelezen, 3 = overgeschreven van een handschrift.

Elk stuk: g = 'bron' (kranten, archiefstukken en publicaties) of 'site', k = waar het staat, t = titel, u = adres, x = tekst.
Bij akten en brieven is x de oude spelling en m de spelling van nu; zoeken werkt in allebei.
De tekst van de krantenberichten is die van de voorleesstem: dezelfde woorden, in de spelling van nu.
"""
import html, io, json, pathlib, re, unicodedata
import fitz
from PIL import Image
from maak_handschrift import oud as handschrift
W = pathlib.Path(__file__).resolve().parents[2]; TEKST = W / 'scripts/website/voorleesteksten'
NAAM = {'index.html': 'Homepage', 'details.html': 'Details', 'voor.html': 'Voor de fontein', 'na.html': 'Na de fontein', 'maak.html': 'Zelf maken', 'tijdlijn.html': 'Tijdlijn', 'brieven.html': 'De brieven aan de koning', 'starke.html': 'Pieter Menso Starke', 'rechtszaken.html': 'De rechtszaken', 'bouwverhaal-site.html': 'Hoe de site is gemaakt', 'bouwverhaal.html': 'Hoe het 3D-model is gemaakt', 'bevindingen.html': 'Bevindingen', 'bronnen.html': 'Bronnen en keuzes', 'printen.html': 'Zelf printen', 'toegankelijk.html': 'Toegankelijkheid', 'adressen.html': 'Webadressen', 'gesprek.html': 'Het gesprek'}

def schoon(t):
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFKC', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'</?(?:a|b|i|em|strong|span|time|code|cite)\b[^>]*>', '', t))))).strip()

def pagina(f):
    """Knipt een pagina op de tussenkoppen; elk stuk verwijst naar de kop, of anders naar het onderdeel waar het in staat."""
    t = f.read_text('utf-8'); i = re.search(r'<main\b|<section\b', t).start(); t = re.sub(r'<(script|style|svg)\b.*?</\1>|<!--.*?-->|<nav\b.*?</nav>', '', t[i:t.index('<footer class="sitevoet"')], flags=re.S)
    t = re.sub(r'<ul class="rij" id="krantbladen".*?</ul>|<div class="krantmuur">.*?</ul></section></div>', '', t, flags=re.S) # de berichten zelf staan al bij de bronnen
    uit, anker, titel, stuk = [], '', NAAM[f.name], []
    def klaar():
        x = schoon(' '.join(stuk))
        if len(x) > 20: uit.append(dict(g='site', k=NAAM[f.name], t=titel, u=f.name + ('#' + anker if anker else ''), x=x))
    for d in re.split(r'(<h[1-4]\b.*?</h[1-4]>|<(?:section|article|div)\b[^>]*>)', t, flags=re.S):
        if m := re.match(r'<h[1-4]\b([^>]*)>(.*)</h', d, re.S):
            if f.name == 'gesprek.html' and (q := re.match(r'(Olaf|Claude|Keuzes van Olaf)\b', schoon(m[2]))): klaar(); stuk = []; titel = f'{q[1]}, {dag[0]}' if dag[0] else q[1]; continue
            klaar(); stuk = []; titel = schoon(m[2]); a = re.search(r'\bid="([^"]+)"', m[1]); anker = a[1] if a else anker; dag[0] = titel if f.name == 'gesprek.html' else ''
        elif re.match(r'<(section|article|div)', d):
            if a := re.search(r'\bid="([^"]+)"', d): klaar(); stuk = []; anker = a[1]
        else: stuk.append(d)
    klaar(); return uit
dag = ['']

DUIM = W / 'site/beelden/zoek'
def duim(naam, beeld):
    """Een klein plaatje bij een zoekresultaat: het bovenste stuk van het bericht of de bladzijde."""
    f = DUIM / (naam + '.jpg')
    if not f.exists():
        DUIM.mkdir(parents=True, exist_ok=True); im = beeld().convert('RGB'); b, h = im.size; h2 = min(h, round(b * 1.25)); im.crop((0, 0, b, h2)).resize((176, max(1, round(176 * h2 / b))), Image.LANCZOS).save(f, quality=78, optimize=True)
    return 'site/beelden/zoek/' + f.name

SOORT = {'krant': 'Krantenbericht', 'akte': 'Akte', 'brief': 'Brief', 'foto': 'Foto', 'tekening': 'Tekening', 'drukwerk': 'Drukwerk'}
LETTER = {a['bestand']: a['letter'] for a in json.loads((W / 'scripts/website/archief.json').read_text('utf-8')) if 'letter' in a}
def kranten(lijst):
    """Titel, tekst en samenvatting van elk bericht. lijst komt uit bouw.py."""
    T = {}
    for f in TEKST.glob('*.txt'):
        for n, x in re.findall(r'^## (\S+)\n(.*?)(?=^## |\Z)', f.read_text('utf-8'), re.S | re.M): T[n] = schoon(x)
    uit = []; C = json.loads((W / 'scripts/website/corpustekst.json').read_text('utf-8'))
    for b in lijst:
        if b.get('uit') == 'archief': # akten en brieven in de oude spelling, met alinea's
            h, l = handschrift(b['naam']), LETTER.get(b['naam']); uit.append(dict(g='bron', k=SOORT[b['vorm']], t=b['titel'], n=b['naam'], u='tijdlijn.html#' + b['naam'], x=h or l or schoon(b['staat']), s=schoon(b['tekst']), **({'m': T[b['naam']]} if b['naam'] in T else {}), **({'o': 3} if h else {'o': 1} if l else {}), b=duim(b['naam'], lambda: Image.open(W / b['src'])))); continue
        x = T.get(b['naam']) or (schoon(C[b['naam']][0]) if b['naam'] in C else ''); 
        if not x: print('geen volledige tekst voor de zoekfunctie:', b['naam'])
        uit.append(dict(g='bron', k=SOORT[b['vorm']], t=b['titel'], n=b['naam'], u='tijdlijn.html#' + b['naam'], x=x or schoon(b['staat']), s=schoon(b['tekst']), **({'o': 2 if C[b['naam']][1] else 1} if b['naam'] in C and b['naam'] not in T else {}), b=duim(b['naam'], lambda: Image.open(W / b['src']))))
    return uit

BLAD = W / 'site/beelden/bladen'
def blad(naam, p):
    """Een bladzijde van de pdf als beeld, met de plek van elk woord in tienduizendsten, voor de roze markering in de kijker."""
    f = BLAD / (naam + '.jpg'); BLAD.mkdir(parents=True, exist_ok=True)
    if not f.exists(): Image.open(io.BytesIO(p.get_pixmap(dpi=150).tobytes('png'))).convert('RGB').save(f, quality=70, optimize=True, progressive=True)
    b, h = p.rect.width, p.rect.height; L, los = [], False
    for x0, y0, x1, y1, w, *_ in p.get_text('words'):
        v = [round(x0 / b * 1e4), round(y0 / h * 1e4), round((x1 - x0) / b * 1e4), round((y1 - y0) / h * 1e4)]
        if los and w[0].islower() and v[1] > L[-1][1][-1][1]: L[-1][0] = L[-1][0].rstrip('-\u00ad') + w; L[-1][1].append(v) # afgebroken woord
        else: L.append([w, [v]])
        los = len(w) > 1 and w[-1] in '-\u00ad'
    f.with_suffix('.json').write_text(json.dumps(L, ensure_ascii=False, separators=(',', ':')), encoding='utf-8', newline='\n')

def artikelen(delen):
    uit = []
    for nr, (f, url) in enumerate(zip(sorted((W / 'bronnen').glob('AHT*.pdf')), delen), 1):
        for i, p in enumerate(fitz.open(f), 1):
            x = schoon(re.sub(r'(\w)[-\u00ad]\s*\n\s*(?=[a-zà-ÿ])', r'\1', p.get_text()))
            if len(x) > 80: blad(f'{nr}-{i:02}', p); uit.append(dict(g='bron', n=f'artikel-{nr}-{i:02}', k='Artikel van Olaf Janssen', t=f'De Arnhemsche Eau de Colognefabriek, deel {nr}, blad {i} van de pdf', u=url.replace('/wiki/File:', '/wiki/Special:FilePath/') + f'#page={i}', x=x, b=duim(f'artikel-{nr}-{i:02}', lambda: Image.open(io.BytesIO(p.get_pixmap(dpi=60).tobytes('png'))))))
    return uit

def maak(lijst, delen):
    r = kranten(lijst) + artikelen(delen) + [s for n in NAAM for s in pagina(W / n)]
    (W / 'site/zoekindex.json').write_text(json.dumps(r, ensure_ascii=False, separators=(',', ':')), encoding='utf-8', newline='\n')
    print('zoekindex.json', len(r), 'stukken,', sum(s['g'] == 'bron' for s in r), 'uit kranten, archiefstukken en publicaties')
