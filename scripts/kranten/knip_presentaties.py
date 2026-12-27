"""Knipt de krantenberichten uit de drie presentaties van Olaf Janssen opnieuw uit de paginascans.
Gebruik: python scripts/kranten/knip_presentaties.py [werkmap [naam ...]]
De gegevens staan in presentaties.json: per bericht de krant, datum, pagina, dia, het artikel en de vakken (x, boven,
onder, breedte). Voor Delpher zijn dat de maten van de tekstherkenning, voor de andere krantenbanken beeldpunten.
Delen uit andere kolommen of pagina's komen in leesvolgorde onder elkaar. Uitsneden op ware resolutie."""
import html, io, json, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image
sys.dont_write_bytecode = True; HIER = Path(__file__).resolve().parent; sys.path.insert(0, str(HIER))
import knip_noten as K
UIT = HIER.parents[1] / 'bronnen' / 'kranten'
PRES = json.loads((HIER / 'presentaties.json').read_text('utf-8'))
MEMORIX = {'LD': ('leiden.courant.nu', 'lei', 'Erfgoed Leiden'), 'HA': ('nha.courant.nu', 'ranh', 'Noord-Hollands Archief'), 'HNC': ('kranten.archiefalkmaar.nl', 'raa', 'Regionaal Archief Alkmaar')}
KOP = {'User-Agent': 'Mozilla/5.0 (fonteinonderzoek)'}
def vraag(u): return urllib.request.urlopen(urllib.request.Request(u, headers=KOP), timeout=60).read()
def bewaarder(b):
    if 'artikel' in b: return 'Delpher'
    return MEMORIX.get(b['delen'][0][0].split('-')[0], (0, 0, 'Collectie Zeeland'))[2]
def link(b): return 'https://resolver.kb.nl/resolve?urn=' + b['artikel'] if 'artikel' in b else b['url']
def haal_regio(p, doel):
    "paginascan van een regionale krantenbank, zo groot als die hem geeft"
    k, datum, pag = p.split('-', 1)[0], '-'.join(p.split('-')[1:4]), p.rsplit('-', 1)[1]; pad = f'/issue/{k}/{datum}/edition/0/page/{pag}'
    if k in MEMORIX:
        host, code, _ = MEMORIX[k]; i = re.search(r'topviewjson/memorix/([0-9a-f-]{36})', html.unescape(vraag(f'https://{host}{pad}').decode()))[1]
        maten = [(int(a), int(b)) for a, b in re.findall(r'"width":"?(\d+)"?,"height":"?(\d+)', vraag(f'https://images.memorix.nl/{code}/topviewjson/memorix/{i}').decode())]; w, h = max(maten)
        im = Image.open(io.BytesIO(vraag(f'https://images.memorix.nl/{code}/thumb/fullsize/{i}.jpg'))).convert('RGB')
        if im.width < w * .9 and im.width <= 1000:  # kleine voorvertoning: in tegels ophalen
            im = Image.new('RGB', (w, h))
            for x in range(0, w - 999, 1000):
                for y in range(0, h - 999, 1000): im.paste(Image.open(io.BytesIO(vraag(f'https://images.memorix.nl/{code}/crop/width/1000/height/1000/x/{x}/y/{y}/{i}.jpg'))).convert('RGB'), (x, y))
    else:
        m = re.search(r'https://zoeken\.collectiezeeland\.nl/IIIF/presentation/[\d.]+/\d+/manifest\.json', vraag('https://zoeken.collectiezeeland.nl' + pad).decode())[0]
        s = re.search(r'https://zoeken\.collectiezeeland\.nl/IIIF/image/[\d.]+/\d+', vraag(m).decode().replace('\\/', '/'))[0]; im = Image.open(io.BytesIO(vraag(s + '/full/max/0/default.jpg'))).convert('RGB')
    im.save(doel, quality=95)
_blad = K.blad
def blad(p, werk):
    if ':' in p: return _blad(p, werk)
    f = werk / (p + '.jpg')
    if not f.exists(): haal_regio(p, f)
    return Image.open(f).convert('RGB'), '', 1.0
K.blad = blad
def lees(b, werk):
    "overgeschreven tekst als die er is, anders wat de computer las"
    f = HIER.parent / 'website' / 'voorleesteksten' / 'presentaties' / (b['bestand'] + '.txt')
    return (f.read_text('utf-8').strip(), False) if f.exists() else ('\n\n'.join(K.lees(b['delen'], werk)), True)
if __name__ == '__main__':
    werk = Path(sys.argv[1] if len(sys.argv) > 1 else 'krantenwerk'); werk.mkdir(parents=True, exist_ok=True); UIT.mkdir(parents=True, exist_ok=True)
    N = [b for b in PRES if not sys.argv[2:] or b['bestand'] in sys.argv[2:]]
    def een(b): return b['bestand'], K.knip(b['delen'], UIT / (b['bestand'] + '.jpg'), werk, 84)  # zuinig: de site moet onder de 1 GB blijven
    with ThreadPoolExecutor(6) as ex:
        for n, m in ex.map(een, N): print(n, m)
