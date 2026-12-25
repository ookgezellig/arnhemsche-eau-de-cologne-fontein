"""Bereidt de krantenberichten voor op Wikimedia Commons. Uploadt niets.
Gebruik: python scripts/commons/maak_voorstel.py [werkmap]
Maakt commons/bestanden/*.jpg (op de resolutie van de scan, zonder vergroten), commons/voorstel.json
en het controleformulier commons/controle.html."""
import html, json, re, sys, urllib.request
from pathlib import Path
from PIL import Image
W = Path(__file__).resolve().parents[2]; UIT = W / 'commons'
for m in ('kranten', 'website', 'commons'): sys.path.insert(0, str(W / 'scripts' / m))
sys.dont_write_bytecode = True
from gegevens import G, KB, CAT
from knip_berichten import BERICHTEN
from maak_berichten import B, PLEK
MAAND = 'januari februari maart april mei juni juli augustus september oktober november december'.split()
ADV = [('ddd:010062413:mpeg21:p002', (3022, 4938, 5168, 872))]
def haal(url, pad):
    if not pad.exists():
        with urllib.request.urlopen(url, timeout=60) as r: pad.write_bytes(r.read())
    return pad
def knip(delen, doel, werk):
    S = []
    for p, (x, y0, y1, b) in delen:
        n = werk / p.replace(':', '_'); kop = json.loads(haal(f'https://www.delpher.nl/nl/api/resource?identifier={p}&coll=ddd&type=imageheader', n.with_suffix('.maat')).read_text())
        im = Image.open(haal(f'https://imageviewer.kb.nl/ImagingService/imagingService?id={p}:image&w={kop["width"]}', Path(f'{n}-echt.jpg'))).convert('RGB')
        t = haal(f'https://resolver.kb.nl/resolve?urn={p}:alto', Path(f'{n}.alto')).read_text('utf-8', 'replace')
        s = im.width / float(re.search(r'WIDTH="(\d+)', re.search(r'<Page\b[^>]*>', t)[0])[1])
        S.append(im.crop([round(v * s) for v in (x, y0, x + b, y1)]))
    w = max(d.width for d in S); blad = Image.new('RGB', (w, sum(d.height for d in S)), 'white'); y = 0
    for d in S: blad.paste(d, (0, y)); y += d.height
    blad.save(doel, quality=95, subsampling=0); return blad.size
def wikitekst(v):
    e = lambda t: t.replace('|', '{{!}}')
    tr = '<br /><br />'.join(v['transcriptie'].split('\n\n'))
    return f"""=={{{{int:filedesc}}}}==
{{{{Information
|description={{{{nl|1={e(v['beschrijving'])}<br /><br />'''Transcriptie:'''<br />{e(tr)}}}}}
{{{{en|1={e(v['caption_en'])}.}}}}
|date={v['datum']}
|source={v['krant']}, {v['datum_kort']}, pag. {v['pagina']}, {v['plek']}. Geraadpleegd op {'Delpher' if v['delpher'] else 'Krantenbank Zeeland'}, {' en '.join(v['bronnen'])}
|author={v['krant']}
|permission=
|other versions=
}}}}
""" + ('{{Delpher}}\n' if v['delpher'] else '') + "=={{int:license-header}}==\n{{PD-old-assumed-expired}}\n\n" + '\n'.join(f'[[Category:{c}]]' for c in v['categorieen']) + '\n'
def main(werk):
    werk.mkdir(parents=True, exist_ok=True); (UIT / 'bestanden').mkdir(parents=True, exist_ok=True); L = []
    for (f, krant, datum, p, url, noot, tekst), plek in zip(B, PLEK):
        d, m, j = datum.split(); iso = f'{j}-{MAAND.index(m) + 1:02}-{int(d):02}'; kort = f'{int(d):02}-{MAAND.index(m) + 1:02}-{j}'
        titel, art, cat, nl, en, oordeel, tr = G[iso]; delpher = bool(art); f = f or iso + '-advertentie'; doel = UIT / 'bestanden' / f'{f}.jpg'
        if delpher: maat = knip(BERICHTEN.get(f, ADV), doel, werk)
        else: im = Image.open(W / 'bronnen/kranten' / f'{f}.jpg').convert('RGB'); im.save(doel, quality=95, subsampling=0); maat = im.size
        naam = 'Het Nieuws van den Dag' if krant.startswith('Het nieuws') else krant
        v = dict(id=iso, bestand=f'commons/bestanden/{f}.jpg', maat=maat, naam=f'{titel}, {naam} {kort}.jpg', krant=naam, datum=iso, datum_tekst=datum, datum_kort=kort, pagina=str(p), plek=plek, noot=noot,
            pagina_link=url, bronnen=[KB + a for a in art] or [url], delpher=delpher, categorieen=[CAT] + ([cat] if cat else []), caption_nl=nl, caption_en=en, beschrijving=nl + '.', oordeel=oordeel, transcriptie='\n\n'.join(tr))
        v['wikitekst'] = wikitekst(v); L.append(v); print(iso, maat, naam)
    L.sort(key=lambda v: v['datum']); (UIT / 'voorstel.json').write_text(json.dumps(L, ensure_ascii=False, indent=1) + '\n', 'utf-8')
    data = json.dumps([{k: q for k, q in v.items() if k != 'wikitekst'} for v in L], ensure_ascii=False).replace('</', '<\\/')
    (UIT / 'controle.html').write_text((Path(__file__).parent / 'controle_sjabloon.html').read_text('utf-8').replace('/*DATA*/', data), 'utf-8')
if __name__ == '__main__': main(Path(sys.argv[1] if len(sys.argv) > 1 else 'krantenwerk'))
