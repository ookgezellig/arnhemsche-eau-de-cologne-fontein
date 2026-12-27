"""Pakt de bestanden om zelf te maken in als zip, elk met een handleiding: downloads/*.zip.
Schrijft ook site/pakketten.js, met de lijst van bestanden voor het venster op de pagina Zelf maken.

    python scripts/website/maak_pakketten.py

Draai dit na maak_printbestanden.py, lasersnijden.py of karton_lagen.py. Dezelfde bestanden geven precies dezelfde zip.
"""
import json, pathlib, re, zipfile
W = pathlib.Path(__file__).resolve().parents[2]; UIT = W / 'downloads'; UIT.mkdir(exist_ok=True); SITE = 'https://ookgezellig.github.io/arnhemsche-eau-de-cologne-fontein/'
js = (W / 'site/printbestanden.js').read_text('utf-8'); STUK = json.loads(re.search(r'const STUK = (\{.*?\});\n', js)[1]); FIGUUR = json.loads(re.search(r'const FIGUUR = (\{.*?\});\n', js)[1])
naam = lambda n: (lambda t: t[0].upper() + t[1:])(n.replace('_', ' ').replace('-', ' '))
def plat(md):
    """markdown als gewone tekst"""
    t = re.sub(r'\[([^\]]+)\]\((http[^)]+)\)', r'\1 (\2)', md); t = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', t); t = re.sub(r'^\|[-| :]+\|\n', '', t, flags=re.M)
    t = re.sub(r'^\| *(.*?) *\|$', lambda m: '- ' + ': '.join(c.strip() for c in m[1].split('|')), t, flags=re.M); return re.sub(r'^#+ *', '', re.sub(r'\*\*|`|^> ?', '', t, flags=re.M), flags=re.M)
SLOT = f'\n\nWat klopt en wat is ingevuld, staat op {SITE}bouwverhaal.html\nVraag over de rechten? Lees eerst {SITE}bronnen.html#rechten\n'
PRINT = plat((W / 'PRINTEN.md').read_text('utf-8'))
LAS = lambda wat: f'De fontein van de Arnhemsche Eau de Cologne Fabriek, {wat}\n\nNog niet uitgeprobeerd. Begin met de pasproef op plaat 1.\n\nIn deze map staat elke plaat als SVG en als DXF. Het zijn dezelfde platen, kies wat jouw programma leest.\nDe maten zijn millimeters. Elke plaat is 600 bij 300 mm, voor triplex van 3 mm.\nRood is snijden, blauw is graveren. Hoe je alles in elkaar zet, staat in de pdf.' + SLOT
P = {}
def pak(id_, titel, over, bestanden, lees, extra=()):
    """bestanden: (pad, naam in de zip, omschrijving)"""
    z = UIT / f'arnhemsche-eau-de-cologne-fontein-{id_}.zip'
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as Z:
        for n, data in [('LEESMIJ.txt', ('\ufeff' + lees).replace('\r', '').replace('\n', '\r\n').encode('utf-8'))] + [(b, (W / a).read_bytes()) for a, b, _ in [*bestanden, *extra]]:
            i = zipfile.ZipInfo(f'fontein-{id_}/{n}', (2026, 1, 1, 0, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; i.external_attr = 0o644 << 16; Z.writestr(i, data)
    P[id_] = dict(titel=titel, over=over, zip=z.relative_to(W).as_posix(), mb=round(z.stat().st_size / 1e6, 1), lijst=['LEESMIJ.txt: de handleiding'] + [o for *_, o in [*extra, *bestanden]]); print(f'{z.name}: {len(bestanden) + len(extra) + 1} bestanden, {P[id_]["mb"]} MB')
keer = lambda b: f', {b["aantal"]} keer printen' if b['aantal'] > 1 else ''
pak('3mf', '3MF met kleuren', 'Voor een printer die van kleur kan wisselen.', [(b['mf'], b['mf'].split('/')[-1], naam(n) + keer(b)) for n, b in STUK.items()], PRINT + SLOT)
pak('stl', 'STL zonder kleuren', 'Voor elke 3D-printer en elke printservice.', [(b['stl'], b['stl'].split('/')[-1].replace('.stl', f'_{b["aantal"]}x.stl'), naam(n) + keer(b)) for n, b in STUK.items()], PRINT + '\n\nDit pakket bevat de STL-bestanden. Daarin zitten geen kleuren. De maten zijn millimeters. Achter elke naam staat hoe vaak je het stuk print.' + SLOT)
pak('figuren', 'Alle 14 figuren', 'Elk figuur als 3MF met kleuren en als STL zonder kleuren.', [(b[k], f'{m}/{n}.{m}', f'{naam(n)}, {m.upper()}') for n, b in FIGUUR.items() for k, m in (('mf', '3mf'), ('stl', 'stl'))],
    'De mensen in de zaal\n\nDit zijn de 14 figuren uit het 3D-model van de fontein. Elk figuur is er twee keer:\n- 3mf: met kleuren. Kies dit als je printer van kleur kan wisselen.\n- stl: zonder kleuren. Bijna elke printer kan dit lezen. De maten zijn millimeters.\n\nEen vrouw wordt 14 centimeter hoog. Op die maat passen ze bij de geprinte fontein.\n\nZo print je ze:\n1. Open het bestand in het programma van je printer, bijvoorbeeld PrusaSlicer, Bambu Studio of Cura.\n2. Het figuur staat al rechtop. Zet steunmateriaal aan voor armen, hoeden en de kinderwagen.\n3. Gebruik een brim, dan blijft het figuur beter staan.\n4. Heb je geen printer? Stuur het bestand naar een printservice of vraag het bij een werkplaats in de buurt, zoals een FabLab.\n\nNog niet geprint. Begin met een figuur en kijk of alles lukt.\nDe mensen zijn bedacht. Hun kleding volgt modeplaten en bewaarde kleding uit de jaren 1870.' + SLOT)
for id_, m, t in (('lasersnijden', 'lasersnijden', 'Platen voor de lasersnijder'), ('frezen', 'frezen', 'Platen voor de freesmachine')):
    F = sorted((W / m).glob('*.*')); pak(id_, t, 'Elke plaat als SVG en als DXF.', [(f.relative_to(W).as_posix(), f.name, f'Plaat {f.stem[-1]}, {f.suffix[1:].upper()}') for f in F if f.suffix != '.pdf'], LAS(t.lower()), [(f.relative_to(W).as_posix(), f.name, 'Handleiding om te bouwen (pdf)') for f in F if f.suffix == '.pdf'])
F = sorted((W / 'lagenmodel').glob('*.*'), key=lambda f: (f.stem.split('-')[0] != 'lagen', int(re.search(r'\d+$', f.stem)[0]) if f.suffix != '.pdf' else 0, f.suffix))
pak('lagenmodel', 'Lagenmodel voor de lasersnijder', 'Elke plaat als SVG en als DXF.', [(f.relative_to(W).as_posix(), f.name, f'{"Lagen" if f.stem.startswith("lagen") else "Figuren"}, plaat {re.search(r"[0-9]+$", f.stem)[0]}, {f.suffix[1:].upper()}') for f in F if f.suffix != '.pdf'],
    'De fontein in lagen van karton, voor de lasersnijder\n\nNog niet uitgeprobeerd. Snijd eerst een leeuwtje (de stukjes met een L op figuren-plaat-1).\n\nDe platen die met lagen beginnen, snijd je uit karton van 3 mm. De platen die met figuren beginnen, uit karton van 2 mm.\nElke plaat is 600 bij 300 mm en staat er als SVG en als DXF. De maten zijn millimeters.\nRood is snijden, blauw is graveren. Hoe je alles stapelt, staat in de pdf.' + SLOT, [(f.relative_to(W).as_posix(), f.name, 'Vellen A4 en de uitleg (pdf)') for f in F if f.suffix == '.pdf'])
(W / 'site/pakketten.js').write_text('// Gemaakt door scripts/website/maak_pakketten.py\nexport const PAKKET = ' + json.dumps(P, ensure_ascii=False, separators=(',', ':')) + ';\n', 'utf-8', newline='\n')
