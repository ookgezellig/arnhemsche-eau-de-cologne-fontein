"""Knipt de krantenberichten over de fontein uit de paginascans van Delpher.
Gebruik: python scripts/kranten/knip_berichten.py [werkmap]
Haalt per bericht de paginascan op (6000 pixels breed) en knipt het bericht uit. Loopt een bericht
over twee kolommen of pagina's, dan komen de delen onder elkaar. Verder wordt niets aan het beeld veranderd.
Vakken zijn in de maten van de tekstherkenning (ALTO): x, boven, onder, breedte."""
import re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
UIT = Path(__file__).resolve().parents[2] / 'bronnen' / 'kranten'
KB = 'https://imageviewer.kb.nl/ImagingService/imagingService?id=%s:image&w=6000'
ALTO = 'https://resolver.kb.nl/resolve?urn=%s:alto'
# naam: [(pagina, (x, boven, onder, breedte)), ...]
BERICHTEN = {
 '1875-11-09-arnhemsche-courant': [('MMKB08:000086642:mpeg21:p001', (962, 3334, 3856, 850)), ('MMKB08:000086642:mpeg21:p001', (1853, 1174, 2957, 850))],
 '1875-11-10-dagblad-van-zuidholland': [('MMKB19:000884114:mpeg21:p00001', (4282, 3903, 4954, 806))],
 '1875-12-21-java-bode': [('ddd:010485063:mpeg21:p004', (84, 3160, 5152, 1000))],
 '1875-12-28-nieuws-van-den-dag': [('ddd:010062343:mpeg21:p003', (40, 1768, 2494, 860))],
 '1875-12-29-dagblad-van-zuidholland': [('MMKB19:000884155:mpeg21:p00002', (4704, 3044, 3742, 770))],
 '1875-12-31-arnhemsche-courant': [('MMKB08:000086688:mpeg21:p002', (148, 1496, 1945, 862))],
 '1876-05-15-nieuws-van-den-dag': [('ddd:010062539:mpeg21:p005', (2614, 1050, 1290, 850))],
 '1876-07-25-nieuws-van-den-dag': [('ddd:010062602:mpeg21:p002', (2709, 4731, 5236, 850)), ('ddd:010062602:mpeg21:p003', (112, 3916, 4694, 850))],
 '1876-09-04-dagblad-van-zuidholland': [('MMKB19:000887056:mpeg21:p00005', (2664, 6060, 7082, 850))],
 '1876-09-22-nieuws-van-den-dag': [('ddd:010062663:mpeg21:p002', (2616, 166, 778, 850))],
 '1877-03-24-arnhemsche-courant': [('MMKB08:000095138:mpeg21:p002', (1152, 1935, 2662, 850))],
 '1878-07-31-rotterdamsch-nieuwsblad': [('ddd:011006246:mpeg21:p005', (3280, 4657, 5690, 800))],
 '1878-10-07-dagblad-van-zuidholland': [('MMKB19:003585031:mpeg21:p00001', (2272, 4130, 4826, 800))],
 '1879-08-25-rotterdamsch-nieuwsblad': [('ddd:011006498:mpeg21:p005', (2456, 1187, 2102, 815))],
}
def haal(url, pad):
    if not pad.exists():
        with urllib.request.urlopen(url, timeout=60) as r: pad.write_bytes(r.read())
    return pad
def main(werk):
    werk.mkdir(parents=True, exist_ok=True); UIT.mkdir(exist_ok=True)
    paginas = sorted({p for d in BERICHTEN.values() for p, _ in d})
    naam = lambda p: p.replace(':', '_')
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(lambda p: (haal(KB % p, werk / (naam(p) + '.jpg')), haal(ALTO % p, werk / (naam(p) + '.alto'))), paginas))
    for n, delen in BERICHTEN.items():
        S = []
        for p, (x, y0, y1, b) in delen:
            im = Image.open(werk / (naam(p) + '.jpg')).convert('RGB')
            t = (werk / (naam(p) + '.alto')).read_text('utf-8', 'replace')
            pag = re.search(r'<Page\b[^>]*>', t)[0]
            s = im.width / float(re.search(r'WIDTH="(\d+)', pag)[1])
            S.append(im.crop([round(v * s) for v in (x, y0, x + b, y1)]))
        w = max(d.width for d in S); S = [d if d.width == w else d.resize((w, round(d.height * w / d.width)), 3) for d in S]
        blad = Image.new('RGB', (w, sum(d.height for d in S)), 'white'); y = 0
        for d in S: blad.paste(d, (0, y)); y += d.height
        blad.save(UIT / (n + '.jpg'), quality=90); print(n, blad.size)
if __name__ == '__main__':
    main(Path(sys.argv[1] if len(sys.argv) > 1 else 'krantenwerk'))
