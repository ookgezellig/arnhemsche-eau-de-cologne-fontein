"""Maakt van de overgeschreven akten en brieven in handschrift/ de tekst voor de computerstem en de plek van elk woord op de scan.

    python scripts/website/maak_handschrift.py [controlemap]     met een map: tekent alle plekken op de scans

Een bestand in handschrift/ heeft per blok een regel "@ links rechts boven onder helling", in procenten van het beeld. Bij meer
regels zijn boven en onder het midden van de eerste en de laatste regel. Helling is hoeveel het rechtereind hoger ligt. Daaronder
staat elke regel van de scan. Achter = staat hoe de stem hem zegt; staat er niets, dan wordt de regel overgeslagen. Zonder = maakt
spelling.py er de spelling van nu van. ¬ aan het eind: het woord loopt door op de volgende regel. Een lege regel is een nieuwe alinea.
De woorden zijn eerlijk over de regel verdeeld. De gele markering wijst dus de goede regel aan, maar soms net het woord ernaast.
"""
import json, re, sys
from pathlib import Path
from spelling import nu
W = Path(__file__).resolve().parents[2]; MAP = Path(__file__).parent / 'handschrift'
def lees(f):
    """[(blok, [(origineel, gesproken)])]; een lege regel is None"""
    uit = []
    for r in f.read_text('utf-8').splitlines():
        if r.startswith('@'): uit.append((tuple(map(float, r[1:].split())), []))
        elif not r.strip(): uit[-1][1].append(None)
        else: o, s, g = r.partition(' ='); uit[-1][1].append((o.strip(), g.strip() if s else nu(re.sub(r'\[.*?\]', '', o)).strip()))
    return uit
def plak(L): return re.sub(r'¬\s+', '', ' '.join(L)).replace('¬', '')
def maak(f):
    oud, zeg, plek, al, half = [[]], [[]], [], False, False
    for (x0, x1, y0, y1, hel), R in lees(f):
        L = [r for r in R if r]; veel = max(len(o) for o, _ in L); n = 0
        for r in R:
            if r is None:
                if oud[-1]: oud.append([])
                if zeg[-1] and not half: zeg.append([])
                continue
            o, g = r; oud[-1].append(o); een = len(L) == 1; stap = (y1 - y0) if een else (y1 - y0) / (len(L) - 1); m = (y0 + y1) / 2 if een else y0 + n * stap; n += 1
            h = stap * (.9 if een else .8); br = (x1 - x0) * (1 if len(o) >= .72 * veel else min(1, 1.12 * len(o) / veel))
            if not g: continue
            zeg[-1].append(g); T = g.split(); tot = sum(len(t) + 1 for t in T) - 1; s = 0
            for i, t in enumerate(T):
                a, b = x0 + br * s / tot, x0 + br * (s + len(t)) / tot; s += len(t) + 1; mid = (a + b) / 2; y = m - h / 2 - hel * ((mid - x0) / (x1 - x0) - .5)
                vak = [round(v * 100) for v in (a - .3, y, b - a + .6, h)]
                if half and not i: plek[-1].append(vak)
                else: plek.append([vak])
            half = g.endswith('¬')
    return [plak(a) for a in oud if a], [plak(a) for a in zeg if a], plek
def oud(naam):
    f = MAP / f'{naam}.txt'; return '\n'.join(maak(f)[0]) if f.exists() else ''
if __name__ == '__main__':
    T = []
    for f in sorted(MAP.glob('*.txt')):
        o, z, p = maak(f); n = sum(len(a.split()) for a in z); assert n == len(p), (f.name, n, len(p)); T.append(f'## {f.stem}\n' + '\n\n'.join(z) + '\n')
        (W / f'site/geluid/plek-{f.stem}.json').write_text(json.dumps(p, separators=(',', ':')), 'utf-8'); print(f.stem, n, 'woorden')
        if len(sys.argv) > 1:
            from PIL import Image, ImageDraw
            i = Image.open(W / f'bronnen/archief/{f.stem}.jpg').convert('RGB'); i.thumbnail((1100, 1500)); t = ImageDraw.Draw(i, 'RGBA')
            for m, v in enumerate(p):
                for x, y, w, h in v: t.rectangle([x * i.width / 1e4, y * i.height / 1e4, (x + w) * i.width / 1e4, (y + h) * i.height / 1e4], fill=((255, 220, 0, 80), (0, 160, 255, 80), (255, 60, 120, 80))[m % 3])
            i.save(Path(sys.argv[1]) / f'{f.stem}.png')
    (W / 'scripts/website/voorleesteksten/handschrift.txt').write_text('\n'.join(T), 'utf-8', newline='\n')
