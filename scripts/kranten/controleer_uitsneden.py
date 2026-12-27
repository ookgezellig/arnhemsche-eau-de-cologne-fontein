"""Laat zien wat er boven en onder elke krantenuitsnede op de pagina staat. Zo zie je of het hele artikel erop staat.

    python scripts/kranten/controleer_uitsneden.py <werkmap> [namen]

Maakt in de werkmap vellen vel-00.png, vel-01.png enzovoort. Een roze streep is de rand van de uitsnede. Bij een lange uitsnede zie je
alleen het begin en het eind. Goed is: boven de eerste streep een ander bericht of een scheidingslijntje, onder de laatste ook, en bij een
bericht in meer delen loopt de zin door van de onderkant van het ene deel naar de bovenkant van het volgende.
De scans worden in de werkmap bewaard. Zonder namen gaat het om alle berichten uit knip_berichten.py en noten.json.
"""
import json, re, sys
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).parent))
from knip_berichten import ALTO, BERICHTEN, KB, haal
Image.MAX_IMAGE_PIXELS = None
BREED, KOLOMMEN, HOOG = 490, 4, 1960
naam = lambda p: p.replace(':', '_')


def main(werk, alleen):
    noten = {n['bestand']: [(p, tuple(v)) for p, v in n['delen']] for n in json.loads((Path(__file__).parent / 'noten.json').read_text('utf-8'))}
    A = {n: d for n, d in sorted({**noten, **BERICHTEN}.items()) if not alleen or n in alleen}; werk.mkdir(parents=True, exist_ok=True)
    P = sorted({p for d in A.values() for p, _ in d})
    with ThreadPoolExecutor(4) as ex: list(ex.map(lambda p: (haal(KB % p, werk / (naam(p) + '.jpg')), haal(ALTO % p, werk / (naam(p) + '.alto'))), P))

    @lru_cache(3)
    def pagina(p):
        im = Image.open(werk / (naam(p) + '.jpg')).convert('RGB'); t = (werk / (naam(p) + '.alto')).read_text('utf-8', 'replace')
        return im, im.width / float(re.search(r'WIDTH="(\d+)', re.search(r'<Page\b[^>]*>', t)[0])[1])

    def stuk(p, x, a, b, breed, lijnen):
        im, s = pagina(p); r = .04 * breed; k = im.crop([round(v * s) for v in (x - r, a, x + breed + r, b)]); f = BREED / k.width
        k = k.resize((BREED, max(1, round(k.height * f))), Image.LANCZOS); d = ImageDraw.Draw(k)
        for y in lijnen: d.line([0, (y - a) * s * f, BREED, (y - a) * s * f], fill='#ff0080', width=3)
        return k

    letter, B = ImageFont.load_default(17), []
    for n, delen in A.items():
        for i, (p, (x, y0, y1, breed)) in enumerate(delen):
            m = breed if breed < 1100 else .55 * breed; kort = y1 - y0 < breed
            L = [stuk(p, x, max(0, y0 - m), y1 + m, breed, (y0, y1))] if kort else [stuk(p, x, max(0, y0 - m), y0 + .4 * breed, breed, (y0,)), stuk(p, x, y1 - .4 * breed, y1 + m, breed, (y1,))]
            v = Image.new('RGB', (BREED, 24 + sum(k.height + 6 for k in L)), '#ddd'); ImageDraw.Draw(v).text((3, 2), f'{n}  {i + 1} van {len(delen)}', fill='black', font=letter); y = 24
            for k in L: v.paste(k, (0, y)); y += k.height + 6
            B.append(v)
    nr = 0
    while B:  # vier kolommen naast elkaar, van boven naar beneden gevuld
        vel = Image.new('RGB', (KOLOMMEN * (BREED + 12), HOOG), 'white')
        for k in range(KOLOMMEN):
            y = 0
            while B and (not y or y + B[0].height <= HOOG): v = B.pop(0); vel.paste(v, (k * (BREED + 12), y)); y += v.height + 10
        vel.save(werk / f'vel-{nr:02}.png'); nr += 1
    print(len(A), 'berichten op', nr, 'vellen in', werk)


if __name__ == '__main__': main(Path(sys.argv[1] if len(sys.argv) > 1 else 'krantenwerk'), sys.argv[2:])
