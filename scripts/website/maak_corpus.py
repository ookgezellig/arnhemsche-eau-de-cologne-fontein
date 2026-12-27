"""Zet de berichten uit de noten van deel 2 en uit de presentaties op de krantenpagina.
Gebruik: python scripts/website/maak_corpus.py <werkmap met paginascans>
Maakt site/corpus.js, kleine plaatjes in site/beelden/kranten/klein/ en scripts/website/corpustekst.json: de tekst van elk
bericht, met erbij of die door de computer is gelezen. De lezer toont een verkleinde
WebP; de grote scan blijft in bronnen/kranten."""
import json, re, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image
W = Path(__file__).resolve().parents[2]; sys.dont_write_bytecode = True; sys.path.insert(0, str(W / 'scripts/kranten'))
import knip_presentaties as P
K = P.K; KLEIN = W / 'site/beelden/kranten/klein'
MAAND = 'januari februari maart april mei juni juli augustus september oktober november december'.split()
# een langere omschrijving, en bij berichten die de fabriek niet noemen de reden waarom ze hier staan
UITLEG = json.loads((W / 'scripts/kranten/uitleg.json').read_text('utf-8'))
# het onderwerp van de berichten uit de noten, op nummer van de noot
NOOT = {'5b': 'tentoonstelling fontein', '8a': 'tentoonstelling', '8b': 'tentoonstelling', '23a': 'tentoonstelling', '24a': 'tentoonstelling', '24b': 'tentoonstelling', '24c': 'tentoonstelling', '24d': 'tentoonstelling', '26': 'tentoonstelling',
  '17': 'indie', '18a': 'indie', '18b': 'indie', '18c': 'indie', '18d': 'indie', '21a': 'indie', '33a': 'olie', '35a': 'proces olie', '35b': 'proces olie', '36': 'proces', '44b': 'verkoop', '45': 'verkoop'}
FONTEIN = {'1876-01-05-nieuws-van-den-dag', '1876-01-08-nieuws-van-den-dag', '1876-08-02-leidsch-dagblad', '1876-08-05-zierikzeesche-courant', '1876-10-30-standaard'}  # deze gaan ook over de fontein zelf
def onderwerp(b):
    if 'noot' in b: return NOOT.get(b['noot']) or ('proces' if re.match('37|40', b['noot']) else 'fabriek')
    s = {'tentoonstellingen': 'tentoonstelling'}.get(b['thema'], b['thema'])
    return s + (' fontein' if b['bestand'] in FONTEIN else '')
def verklein(im, f):
    "de uitsnede voor op de site; WebP kan niet hoger zijn dan 16383 beeldpunten, een langere strook blijft JPG"
    k = min(1, 1100 / im.width); im = im.resize((round(im.width * k), round(im.height * k)), 3) if k < 1 else im; e = 'jpg' if im.height > 16000 else 'webp'
    src = f'site/beelden/kranten/{f}.{e}'; im.save(W / src, quality=72, **({'progressive': True, 'optimize': True} if e == 'jpg' else {})); return src, im.size
def een(b, werk):
    f = b['bestand']; pres = 'thema' in b; bron = f"bronnen/kranten/{f}.jpg"
    tekst, machinaal = P.lees(b, werk) if pres else ('\n\n'.join(K.lees(b['delen'], werk)), True)
    im = Image.open(W / bron).convert('RGB'); src, maat = verklein(im, f); b2 = 440; im = im.crop((0, 0, im.width, min(im.height, round(im.width * 1.15)))); im.resize((b2, round(im.height * b2 / im.width)), 3).save(KLEIN / f'{f}.webp', quality=62)
    j, m, d = b['datum'].split('-'); datum = f'{int(d)} {MAAND[int(m) - 1]} {j}'; w = P.bewaarder(b) if pres else 'Delpher'
    u = UITLEG.get(f, {}); omschrijving = u.get('tekst') or b.get('tekst') or b['titel_nl'] + '.'
    v = {'src': src, 'klein': f'site/beelden/kranten/klein/{f}.webp', 'maat': maat, 'soort': onderwerp(b) + (' achtergrond' if 'verband' in u else ''), 'titel': f"{b['krant']}, {datum}", 'kaart': [datum, b['krant']], 'kop': b['titel_nl'], 'tekst': omschrijving,
         'staat': omschrijving, 'duiding': '', **({'verband': u['verband']} if 'verband' in u else {}), 'plek': K.plekwoord(b['delen'], werk), 'url': P.link(b), 'bij': f"p. {b['pagina']}, {w}", 'machinaal': machinaal}
    return v, f, [tekst, machinaal]
def main(werk):
    KLEIN.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(6) as ex: R = list(ex.map(lambda b: een(b, werk), [b for b in K.NOTEN + P.PRES if not b.get('niet_op_site')]))
    (W / 'site/corpus.js').write_text('// Gemaakt door scripts/website/maak_corpus.py uit scripts/kranten/noten.json en presentaties.json\nexport const CORPUS = ' + json.dumps([v for v, _, _ in R], ensure_ascii=False, indent=1) + ';\n', 'utf-8', newline='\n')
    (W / 'scripts/website/corpustekst.json').write_text(json.dumps({f: t for _, f, t in R}, ensure_ascii=False, indent=1) + '\n', 'utf-8', newline='\n')
    from collections import Counter; print(len(R), Counter(s for v, _, _ in R for s in v['soort'].split()), sum(p.stat().st_size for p in KLEIN.iterdir()) // 1024, 'kB klein'); print([f for _, f, t in R if len(t[0]) < 40])
main(Path(sys.argv[1]))
