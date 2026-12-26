"""Knipt beelden voor het verhaal en de detailpagina uit de bronnen. Gebruik: python scripts/website/maak_paginabeelden.py"""
import io, pathlib
import fitz
from PIL import Image
W = pathlib.Path(__file__).resolve().parents[2]; UIT = W / 'site/beelden/paginas'; UIT.mkdir(parents=True, exist_ok=True)
FOTO = Image.open(W / 'site/beelden/bronnen/groot/foto-koninklijke-verzamelingen.jpg').convert('RGB')
PLAAT = Image.open(W / 'site/beelden/bronnen/groot/ontwerp-cuypers.jpg').convert('RGB')
def bewaar(im, naam, b=1000):
    if im.width > b: im = im.resize((b, round(im.height * b / im.width)), 3)
    im.save(UIT / (naam + '.jpg'), quality=86, optimize=True, progressive=True); print(naam, im.size)
for n, v in {'foto-maagd': (1660, 960, 2260, 1660), 'foto-reservoir': (1540, 1480, 2360, 1990), 'foto-wapens': (1620, 1740, 2140, 2190), 'foto-schaal': (1500, 1980, 2370, 2380),
             'foto-ridders': (1540, 2090, 2330, 2690), 'foto-kommen': (980, 2240, 1780, 2860), 'foto-leeuwen': (700, 2660, 1130, 3300), 'foto-kast': (780, 2660, 2980, 3740)}.items(): bewaar(FOTO.crop(v), n)
for n, v in {'ontwerp-reservoir': (560, 960, 1000, 1240), 'ontwerp-wapens': (580, 1150, 960, 1410), 'ontwerp-schaal': (540, 1320, 1010, 1470), 'ontwerp-kommen': (220, 1460, 610, 1760),
             'ontwerp-ridders': (560, 1420, 1000, 1830), 'ontwerp-kast': (0, 1760, 600, 2190), 'ontwerp-vrouw': (20, 1630, 330, 2180)}.items(): bewaar(PLAAT.crop(v), n)
# twee afbeeldingen uit de artikelen van Olaf Janssen; het origineel is uit de negentiende eeuw
def uitpdf(pdf, blz, xref, naam):
    d = fitz.open(next((W / 'bronnen').glob(pdf))); bewaar(Image.open(io.BytesIO(d.extract_image(xref)['image'])).convert('RGB'), naam)
uitpdf('AHT 36-4*.pdf', 5, 66, 'paviljoen-gevel'); uitpdf('AHT 37-4*.pdf', 7, 32, 'kaart-arnhem')
bewaar(Image.open(W / 'bronnen/media/Handelmerk_Arnhemsche_Eau_de_Colognefabriek_1876.jpg').convert('RGB'), 'handelsmerk-1876')
