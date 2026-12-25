"""Maakt de verkleinde bronbeelden voor de website: carrousel, flessen en de foto in de schuif.

Gebruik: python scripts/website/maak_bronbeelden.py  (nodig: pillow en pymupdf)
De bronbestanden zelf blijven ongewijzigd.
"""
import io, pathlib
import fitz
from PIL import Image, ImageOps
W = pathlib.Path(__file__).resolve().parents[2]
M, UIT = W / 'bronnen/media', W / 'site/beelden'
(UIT / 'bronnen').mkdir(parents=True, exist_ok=True)
FOTO3 = next((M / 'CUBAFotosFontein').glob('Etalage_der_*.jpg'))
RAAM = (122, 99, 806, 994)  # uitsnede in pixels van foto 1, dezelfde als FOTO.raam in site/zaal.js
# Foto 3 ten opzichte van foto 1: berekend uit 244 beeldpunten, afwijking in de mediaan 0,3 pixel van foto 1.
H = (4.41711, -0.13859, -154.40215, 0.16184, 4.37718, -293.22211, 0.00494e-3, 0.00221e-3)


def lees(p):
    return ImageOps.exif_transpose(Image.open(p)).convert('RGB')


def bewaar(im, naam, hoog=1500, kwaliteit=84):
    im = im.copy(); im.thumbnail((2000, hoog), 3); im.save(UIT / naam, quality=kwaliteit); print(naam, im.size)


def schuiffoto(maat=2):
    """Foto 3 rechtgezet, met precies dezelfde uitsnede als foto 1."""
    a, b, c, d, e, f, g, h = H; x0, y0, x1, y1 = RAAM; s = 1 / maat
    n = g * x0 + h * y0 + 1
    k = [v / n for v in (a * s, b * s, a * x0 + b * y0 + c, d * s, e * s, d * x0 + e * y0 + f, g * s, h * s)]
    # eerst verkleinen geeft een rustiger beeld dan rechtstreeks overslaan van pixels
    im = lees(FOTO3).reduce(2); k[:6] = [v / 2 for v in k[:6]]
    im.transform(((x1 - x0) * maat, (y1 - y0) * maat), Image.PERSPECTIVE, k, 3).save(UIT / 'foto-1876.jpg', quality=86)


if __name__ == '__main__':
    schuiffoto()
    f3 = lees(FOTO3); s = f3.width / 948
    for naam, (x, y, b) in {'a': (590, 696, 55), 'b1': (358, 701, 50), 'b2': (362, 671, 52), 'c': (345, 748, 56), 'd': (491, 746, 56), 'e': (283, 722, 56)}.items():
        v = f3.crop([round(q * s) for q in (x, y, x + b, y + b * .75)]).resize((800, 600), 3)
        v = v.convert('L'); v = v.point([round(255 * (i / 255) ** 1.7) for i in range(256)]) if naam == 'e' else ImageOps.autocontrast(v, cutoff=.3)
        v.save(UIT / f'fles-{naam}.jpg', quality=84)
    bewaar(f3, 'bronnen/foto-koninklijke-verzamelingen.jpg')
    # scherpe versies voor het inzoomen in de vergroting
    (UIT / 'bronnen/groot').mkdir(exist_ok=True)
    f3.save(UIT / 'bronnen/groot/foto-koninklijke-verzamelingen.jpg', quality=70, optimize=True, progressive=True)
    lees(M / 'ontwerpCuypersHiRes.jpg').save(UIT / 'bronnen/groot/ontwerp-cuypers.jpg', quality=80, optimize=True, progressive=True)
    bewaar(lees(M / 'CUBAd103 documentatie/20180223_121434.jpg').crop((30, 830, 1806, 2920)), 'bronnen/lijntekening.jpg')
    bewaar(lees(M / 'ontwerpCuypersHiRes.jpg'), 'bronnen/ontwerp-cuypers.jpg')
    bewaar(lees(M / 'CUBAt103 Presentatietekening/20180223_120437.jpg'), 'bronnen/ontwerp-maagd.jpg')
    bewaar(lees(M / 'CUBAt103 Presentatietekening/20180223_120254.jpg'), 'bronnen/ontwerp-kast.jpg')
    bewaar(lees(M / 'StereofotoPhiladelphia1876/stereofoto-netherlands-court-2283-hoge-resolutie.jpg'), 'bronnen/philadelphia-1876.jpg')
    bewaar(lees(M.parent / 'aangeleverd/advertentie-het-nieuws-van-den-dag-1876-01-05.webp'), 'bronnen/advertentie-1876.jpg')
    # Deze foto staat als negatief in de pdf van het tweede artikel.
    pdf = fitz.open(next((W / 'bronnen').glob('AHT 37-4*.pdf')))
    r = pdf.extract_image(pdf[3].get_images()[0][0])
    bewaar(ImageOps.invert(Image.open(io.BytesIO(r['image'])).convert('L')), 'bronnen/arnhem-1879.jpg')
    # Plattegrond: het stuk met de fontein (120), het middenpad en het bureau.
    blad = fitz.open(M / 'PlattegrondPhiladelphia1876/Plattegrond-NLAfdeling.pdf')[0]
    r = blad.get_pixmap(matrix=fitz.Matrix(3, 3), clip=fitz.Rect(105, 1390, 609, 1870 - 40))
    bewaar(Image.frombytes('RGB', (r.width, r.height), r.samples), 'bronnen/plattegrond-1876.jpg')
