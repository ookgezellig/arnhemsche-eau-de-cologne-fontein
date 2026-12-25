"""Snijdt voor elk onderdeel het bijbehorende stukje uit de foto en de andere bronnen, voor de uitleg op de website.

De plek op de foto wordt niet geraden: het model wordt getekend vanaf de berekende plek van de fotograaf, en het
zichtbare vlak van elk onderdeel bepaalt de uitsnede. De uitsneden uit het ontwerp zijn met de hand gekozen.
Draai dit opnieuw als het model verandert.

Gebruik: python scripts/website/maak_bronuitsneden.py  (nodig: playwright en een lokale webserver op poort 8138)
"""
import json, pathlib
from PIL import Image, ImageOps
from playwright.sync_api import sync_playwright
from maak_bronbeelden import W, M, FOTO3, RAAM, H, lees

UIT = W / 'site/beelden/delen'; UIT.mkdir(parents=True, exist_ok=True)
MARGE, KLEINST = .16, 260   # rand om het onderdeel; onderdelen met minder zichtbare beeldpunten doen niet mee


def bewaar(im, naam, maat=480):
    im = im.convert('RGB'); k = min(maat / max(im.size), 3); im = im.resize([round(v * k) for v in im.size], 3)
    im.info.clear(); im.save(UIT / f'{naam}.jpg', quality=76, optimize=True)


PLEK = {}   # plek van de uitsnede in de hele bron, als deel van breedte en hoogte: x, y, breed, hoog


def snij(bron, vak, naam):
    b, h = bron.size; x0, y0, x1, y1 = max(0, round(vak[0])), max(0, round(vak[1])), min(b, round(vak[2])), min(h, round(vak[3]))
    bewaar(bron.crop((x0, y0, x1, y1)), naam); PLEK[naam] = [round(v, 4) for v in (x0 / b, y0 / h, (x1 - x0) / b, (y1 - y0) / h)]


def kader(x0, y0, x1, y1, smalst=.55, breedst=2.6):
    """Ruimte rondom, en geen extreem smalle of brede stroken."""
    b, h = (x1 - x0) * (1 + 2 * MARGE), (y1 - y0) * (1 + 2 * MARGE); b, h = max(b, h * smalst), max(h, b / breedst)
    x, y = (x0 + x1) / 2, (y0 + y1) / 2; return x - b / 2, y - h / 2, x + b / 2, y + h / 2


def op_foto3(x, y):
    d = H[6] * x + H[7] * y + 1; return (H[0] * x + H[1] * y + H[2]) / d, (H[3] * x + H[4] * y + H[5]) / d


with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--ignore-gpu-blocklist'])
    s = b.new_page(viewport={'width': RAAM[2] - RAAM[0], 'height': RAAM[3] - RAAM[1]}, device_scale_factor=2)
    s.goto('http://127.0.0.1:8138/index.html'); s.wait_for_function('window.F', timeout=20000)
    d = s.evaluate("async()=>{F.wijze('foto');const c=document.getElementById('zaal');c.style.cssText='position:fixed;inset:0;width:100vw;height:100vh;z-index:99';await new Promise(r=>setTimeout(r,500));return F.omvang()}")
    b.close()

foto, klaar = lees(FOTO3), []
for oud in UIT.glob('*.jpg'): oud.unlink()
# Kleine onderdelen zijn met de hand aangewezen, in beeldpunten van site/beelden/foto-1876.jpg, van links naar rechts.
HAND = {'leeuwenkop': [(600, 698, 634, 732), (671, 675, 705, 709), (796, 673, 830, 707)], 'drakenkop': [(598, 858, 640, 900), (662, 846, 704, 888), (796, 846, 838, 888)], 'stang': [(860, 1150, 1180, 1290)]}
hand = {}
for soort, vakken in HAND.items():
    g = sorted((q for q in d['r'] if q.startswith(soort)), key=lambda q: -d['r'][q][4])[:len(vakken)]
    hand.update(zip(sorted(g, key=lambda q: d['r'][q][0]), vakken))
# Deze vallen op de foto weg achter iets anders of in het donker; hun uitsnede zou het verkeerde tonen.
NIET = ('nop', 'kern', 'koppel', 'dame', 'platform', 'wapenkern', 'wapen_keulen', 'wapen_vs', 'blad_ar')
k = (RAAM[2] - RAAM[0]) / d['b']
for groep, (x0, y0, x1, y1, n) in d['r'].items():
    if groep in hand: a, o, c, u = (v * d['b'] / 1368 for v in hand[groep])
    elif n < KLEINST or groep.startswith(NIET) or groep.startswith(tuple(HAND)): continue
    else: a, o, c, u = kader(x0, y0, x1, y1)
    p, q = op_foto3(RAAM[0] + a * k, RAAM[1] + o * k), op_foto3(RAAM[0] + c * k, RAAM[1] + u * k)
    snij(foto, (*p, *q), 'foto-' + groep); klaar.append(groep)
klaar.sort()

ontwerp = lees(M / 'ontwerpCuypersHiRes.jpg'); k = ontwerp.width / 989
for naam, vak in {'wapen': (392, 745, 590, 890), 'etage': (150, 990, 375, 1112), 'flessen': (150, 1100, 375, 1172), 'kom': (185, 945, 335, 1020), 'reservoir': (370, 625, 620, 780),
                  'leeuwenkop': (468, 692, 520, 738), 'drakenkop': (355, 850, 400, 895), 'ridder': (362, 895, 465, 1035), 'schaal': (355, 852, 635, 925), 'leeuw': (0, 1130, 70, 1200),
                  'zuil': (0, 1130, 60, 1385), 'paneel': (100, 1160, 370, 1370), 'dame': (28, 1050, 140, 1372)}.items():
    snij(ontwerp, [v * k for v in vak], 'ontwerp-' + naam)
bewaar(lees(M / 'CUBAt103 Presentatietekening/20180223_120437.jpg'), 'ontwerp-maagd', 760)
stereo = lees(M / 'StereofotoPhiladelphia1876/stereofoto-netherlands-court-2283-hoge-resolutie.jpg')
snij(stereo, (180, 360, 335, 470), 'stereo-schild')
snij(Image.open(W / 'site/beelden/bronnen/plattegrond-1876.jpg'), (790, 440, 1050, 700), 'plan-fontein')
A = W / 'bronnen/aangeleverd'; wit = lambda im: Image.alpha_composite(Image.new('RGBA', im.size, 'white'), im.convert('RGBA'))
bewaar(wit(Image.open(A / 'wapen-keulen-moderne-tekening.png')), 'wapen-keulen', 420)
bewaar(wit(Image.open(A / 'grootzegel-verenigde-staten-moderne-tekening.png')).crop((26, 70, 309, 366)), 'wapen-vs', 420)
(W / 'site/bronuitsneden.js').write_text('// Gemaakt door scripts/website/maak_bronuitsneden.py.\n// Onderdelen die op de foto te zien zijn, en de plek van elke uitsnede in de hele bron.\nexport const FOTO_DEEL = ' + json.dumps(klaar) + ';\nexport const PLEK_IN_BRON = ' + json.dumps(PLEK) + ';\n', encoding='utf-8', newline='\n')
print(len(klaar), 'onderdelen op de foto:', ' '.join(klaar)); print('niet:', ' '.join(g for g in d['groepen'] if g not in klaar))
