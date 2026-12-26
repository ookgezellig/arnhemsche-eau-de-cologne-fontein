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
from meer_gegevens import TITEL, AL_OP_COMMONS
from knip_noten import NOTEN, plek as plekbeeld, plekwoord, lees, knip as knip_noot
EIGEN_CAT = {'Arnhemsche Courant', 'Het Nieuws van den Dag', 'Rotterdamsch Nieuwsblad'}  # krantencategorieën die op Commons bestaan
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
""" + ('{{Delpher}}\n' if v['delpher'] else '') + "=={{int:license-header}}==\n" + v.get('licentie', '{{PD-old-assumed-expired}}') + "\n\n" + '\n'.join(f'[[Category:{c}]]' for c in v['categorieen']) + '\n'
def main(werk):
    werk.mkdir(parents=True, exist_ok=True); (UIT / 'bestanden').mkdir(parents=True, exist_ok=True); L = []
    for (f, krant, datum, p, url, noot, tekst), plek in zip(B, PLEK):
        d, m, j = datum.split(); iso = f'{j}-{MAAND.index(m) + 1:02}-{int(d):02}'; kort = f'{int(d):02}-{MAAND.index(m) + 1:02}-{j}'
        if iso not in G: continue  # 4 februari 1878 staat al op Commons
        titel, art, cat, nl, en, oordeel, tr = G[iso]; delpher = bool(art); f = f or iso + '-advertentie'; doel = UIT / 'bestanden' / f'{f}.jpg'
        if delpher: maat = knip(BERICHTEN.get(f, ADV), doel, werk)
        else: im = Image.open(W / 'bronnen/kranten' / f'{f}.jpg').convert('RGB'); im.save(doel, quality=95, subsampling=0); maat = im.size
        naam = 'Het Nieuws van den Dag' if krant.startswith('Het nieuws') else krant
        v = dict(id=iso, bestand=f'commons/bestanden/{f}.jpg', maat=maat, naam=f'{titel}, {naam} {kort}.jpg', krant=naam, datum=iso, datum_tekst=datum, datum_kort=kort, pagina=str(p), plek=plek, noot=f'{noot}, deel 1' if noot else '', groep='fontein',
            pagina_link=url, bronnen=[KB + a for a in art] or [url], delpher=delpher, categorieen=[CAT] + ([cat] if cat else []), caption_nl=nl, caption_en=en, beschrijving=nl + '.', oordeel=oordeel, transcriptie='\n\n'.join(tr))
        if delpher: (UIT / 'plekken').mkdir(exist_ok=True); plekbeeld(BERICHTEN.get(f, ADV), UIT / 'plekken' / f'{f}.webp', werk); v['plekbeeld'] = f'commons/plekken/{f}.webp'
        v['wikitekst'] = wikitekst(v); L.append(v); print(iso, maat, naam)
    meer = [dict(m, groep='fabriek') for m in json.loads((W / 'scripts/kranten/meer_berichten.json').read_text('utf-8')) if m['bestand'] in TITEL]
    for m in meer + [dict(n, groep='noten') for n in NOTEN]:
        f, noten = m['bestand'], m['groep'] == 'noten'; iso = f[:10]; j, mm, d = iso.split('-'); kort = f'{d}-{mm}-{j}'; tekst = f'{int(d)} {MAAND[int(mm) - 1]} {j}'
        delen = m['delen'] if noten else BERICHTEN[f]; nl, en = (m['titel_nl'], m['titel_en']) if noten else TITEL[f]; krant = 'Het Nieuws van den Dag' if m['krant'].startswith('Het nieuws') else m['krant']
        doel = W / 'bronnen/kranten' / f'{f}.jpg' if noten else UIT / 'bestanden' / f'{f}.jpg'; maat = knip_noot(delen, doel, werk)
        link = KB + m['artikel'] if noten else m['url']; tr = '\n\n'.join(lees(delen, werk)) if noten else (W / 'scripts/website/voorleesteksten' / f'{f}.txt').read_text('utf-8').split('\n', 1)[1].strip()
        jong = int(j) >= 1907; oordeel = ('Twijfel over de rechten: ' + ('de maker van de foto is onbekend. Ga eerst na of de foto vrij is.' if int(j) < 1930 else 'de krant is uit 1937 en kan in de Verenigde Staten nog beschermd zijn.')) if jong else 'De eau de cologne of de fabriek wordt hier genoemd.' if re.search('(?i)cologne|coulogne', tr) else 'De fabriek zelf wordt niet genoemd. Het stuk hoort wel bij het verhaal.'
        v = dict(id=f, groep=m['groep'], bestand=doel.relative_to(W).as_posix(), maat=maat, naam=f'{nl}, {krant} {kort}.jpg', krant=krant, datum=iso, datum_tekst=tekst, datum_kort=kort, pagina=str(m['pagina']), plek=plekwoord(delen, werk) if noten else m['plek'].rstrip('.')[0].lower() + m['plek'].rstrip('.')[1:],
            noot=f"noot {re.sub('[a-z]', '', m['noot'])}, deel 2" if noten else m['noot'] or '', pagina_link=KB + delen[0][0], bronnen=[link], delpher=True, categorieen=[CAT] + ([krant] if krant in EIGEN_CAT else []), caption_nl=f'{nl}, {krant}, {j}', caption_en=f'{en}, {krant}, {j}', beschrijving=nl + '.', oordeel=oordeel, transcriptie=tr, machinaal=noten)
        if jong: v['licentie'] = '{{PD-anon-70-EU}}' + ('\n{{PD-US-expired}}' if int(j) < 1931 else '')
        (UIT / 'plekken').mkdir(exist_ok=True); plekbeeld(delen, UIT / 'plekken' / f'{f}.webp', werk); v['plekbeeld'] = f'commons/plekken/{f}.webp'
        v['wikitekst'] = wikitekst(v); L.append(v)
    print(len(L), 'berichten')
    L.sort(key=lambda v: (v['datum'], v['id'])); (UIT / 'voorstel.json').write_text(json.dumps(L, ensure_ascii=False, indent=1) + '\n', 'utf-8')
    data = json.dumps([{k: q for k, q in v.items() if k != 'wikitekst'} for v in L], ensure_ascii=False).replace('</', '<\\/')
    (UIT / 'controle.html').write_text((Path(__file__).parent / 'controle_sjabloon.html').read_text('utf-8').replace('/*DATA*/', data), 'utf-8')
if __name__ == '__main__': main(Path(sys.argv[1] if len(sys.argv) > 1 else 'krantenwerk'))
