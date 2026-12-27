"""Knipt de krantenberichten uit de noten van deel 2 uit de paginascans van Delpher.
Gebruik: python scripts/kranten/knip_noten.py [werkmap [naam ...]]
De gegevens staan in noten.json: per bericht de krant, datum, pagina, noot, het artikel in Delpher en de vakken
(x, boven, onder, breedte in de maten van de tekstherkenning). Delen uit andere kolommen of pagina's komen onder
elkaar. De uitsneden zijn op ware resolutie, verder wordt er niets aan het beeld veranderd."""
import html, json, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None
HIER = Path(__file__).resolve().parent; UIT = HIER.parents[1] / 'bronnen' / 'kranten'
NOTEN = json.loads((HIER / 'noten.json').read_text('utf-8'))
def haal(url, pad):
    if not pad.exists():
        with urllib.request.urlopen(url, timeout=60) as r: pad.write_bytes(r.read())
    return pad
def blad(p, werk):
    "paginascan op ware grootte, de tekstherkenning en de schaal daartussen"
    n = werk / p.replace(':', '_')
    kop = json.loads(haal(f'https://www.delpher.nl/nl/api/resource?identifier={p}&coll=ddd&type=imageheader', Path(f'{n}.maat')).read_text())
    im = Image.open(haal(f'https://imageviewer.kb.nl/ImagingService/imagingService?id={p}:image&w={kop["width"]}', Path(f'{n}-echt.jpg'))).convert('RGB')
    t = haal(f'https://resolver.kb.nl/resolve?urn={p}:alto', Path(f'{n}.alto')).read_text('utf-8', 'replace')
    return im, t, im.width / float(re.search(r'WIDTH="(\d+)', re.search(r'<Page\b[^>]*>', t)[0])[1])
def knip(delen, doel, werk, kwaliteit=92):
    S = []
    for p, (x, y0, y1, b) in delen:
        im, _, s = blad(p, werk); S.append(im.crop([round(v * s) for v in (x, y0, x + b, y1)]))
    w = max(d.width for d in S); vel = Image.new('RGB', (w, sum(d.height for d in S)), 'white'); y = 0
    for d in S: vel.paste(d, (0, y)); y += d.height
    vel.save(doel, quality=kwaliteit, optimize=True, progressive=True); return vel.size
def plek(delen, doel, werk):
    "kleine afbeelding van de hele pagina, met een kader om het bericht"
    B = []
    for p in dict.fromkeys(p for p, _ in delen):
        im, _, s = blad(p, werk); f = 420 / im.width; k = im.resize((420, round(im.height * f)), 1); t = ImageDraw.Draw(k)
        for q, (x, y0, y1, b) in delen:
            if q == p: t.rectangle([round(v * s * f) for v in (x, y0, x + b, y1)], outline='#d4006a', width=4)
        B.append(k)
    vel = Image.new('RGB', (sum(k.width for k in B) + 12 * (len(B) - 1), max(k.height for k in B)), 'white'); x = 0
    for k in B: vel.paste(k, (x, 0)); x += k.width + 12
    vel.save(doel, quality=72); return vel.size
def woorden(p, delen, werk):
    "de machinaal herkende tekst binnen de vakken, in leesvolgorde"
    t = blad(p, werk)[1]; R = []
    g = lambda s, k: float((re.search(r'\b' + k + r'="([-\d.]+)', s) or [0, 0])[1])
    for l in re.finditer(r'(?s)<TextLine\b([^>]*)>(.*?)</TextLine>', t):
        mx, my = g(l[1], 'HPOS') + g(l[1], 'WIDTH') / 2, g(l[1], 'VPOS') + g(l[1], 'HEIGHT') / 2
        W = []
        for s in re.findall(r'<String\b[^>]*>', l[2]):
            if 'HypPart2' in s: continue
            W.append(html.unescape((re.search(r'SUBS_CONTENT="([^"]*)"', s) or re.search(r'\sCONTENT="([^"]*)"', s) or ['', ''])[1]))
        R.append((mx, my, ' '.join(W)))
    return [' '.join(w for mx, my, w in sorted(R, key=lambda r: r[1]) if x <= mx <= x + b and y0 <= my <= y1 and w) for q, (x, y0, y1, b) in delen if q == p]
def lees(delen, werk): return [s for p in dict.fromkeys(p for p, _ in delen) for s in woorden(p, delen, werk)]
def plekwoord(delen, werk):
    p, (x, y0, y1, b) = delen[0]; im, _, s = blad(p, werk); mx, my = (x + b / 2) * s / im.width, (y0 + y1) / 2 * s / im.height
    h = 'links' if mx < .34 else 'rechts' if mx > .66 else 'in het midden'; v = 'bovenaan' if my < .34 else 'onderaan' if my > .66 else 'halverwege'
    return f'{h}, {v}' + ('' if len(delen) == 1 else ', en loopt door op de volgende pagina' if len({p for p, _ in delen}) > 1 else ', en loopt door in de volgende kolom')
if __name__ == '__main__':
    werk = Path(sys.argv[1] if len(sys.argv) > 1 else 'krantenwerk'); werk.mkdir(parents=True, exist_ok=True); UIT.mkdir(parents=True, exist_ok=True)
    N = [n for n in NOTEN if not sys.argv[2:] or n['bestand'] in sys.argv[2:]]
    with ThreadPoolExecutor(4) as ex: list(ex.map(lambda p: blad(p, werk) and None, sorted({p for n in N for p, _ in n['delen']})))
    for n in N: print(n['bestand'], knip(n['delen'], UIT / (n['bestand'] + '.jpg'), werk))
