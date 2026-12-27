"""Bereidt de krantenberichten voor op Wikimedia Commons. Uploadt niets.
Gebruik: python scripts/commons/maak_voorstel.py [werkmap]
Gebruikt de uitsneden uit bronnen/kranten (op de resolutie van de scan, zonder vergroten). Maakt commons/voorstel.json
en het controleformulier commons/controle.html."""
import html, json, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image
W = Path(__file__).resolve().parents[2]; UIT = W / 'commons'
for m in ('kranten', 'website', 'commons'): sys.path.insert(0, str(W / 'scripts' / m))
sys.dont_write_bytecode = True
from gegevens import DEELS, G, KB, CAT
from knip_berichten import BERICHTEN
from maak_berichten import B, PLEK
from meer_gegevens import TITEL, AL_OP_COMMONS
from knip_noten import NOTEN, plek as plekbeeld, plekwoord, lees, knip as knip_noot
from knip_presentaties import PRES, bewaarder, link as preslink, lees as preslees
EIGEN_CAT = {'Arnhemsche Courant', 'Het Nieuws van den Dag', 'Rotterdamsch Nieuwsblad'}  # krantencategorieën die op Commons bestaan
MAAND = 'januari februari maart april mei juni juli augustus september oktober november december'.split()
ADV = [('ddd:010062413:mpeg21:p002', (3022, 4938, 5168, 872))]
UITLEG = json.loads((Path(__file__).resolve().parents[2] / 'scripts/kranten/uitleg.json').read_text('utf-8'))
def dia(l): return ', '.join({'d1': 'deel 1', 'd2': 'deel 2', 'lv': 'lange versie'}[d.split(':')[0]] + ' dia ' + d.split(':')[1] for d in l)
def wikitekst(v):
    e = lambda t: t.replace('|', '{{!}}')
    tr = '<br /><br />'.join(v['transcriptie'].split('\n\n'))
    return f"""=={{{{int:filedesc}}}}==
{{{{Information
|description={{{{nl|1={e(v['beschrijving'])}<br /><br />'''{'Transcriptie van het stuk over de fontein' if v['id'] in DEELS else 'Transcriptie'}:'''<br />{e(tr)}}}}}
{{{{en|1={e(v['caption_en'])}.}}}}
|date={v['datum']}
|source={v['krant']}, {v['datum_kort']}, pag. {v['pagina']}, {v['plek']}. Geraadpleegd op {'Delpher' if v['delpher'] else v.get('bewaarder', 'Krantenbank Zeeland')}, {' en '.join(v['bronnen'])}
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
        titel, art, cat, nl, en, oordeel, tr = G[iso]; delpher = bool(art); doel = W / 'bronnen/kranten' / f'{f}.jpg' if f else UIT / 'bestanden' / f'{iso}-advertentie.jpg'; f = f or iso + '-advertentie'
        if delpher: maat = knip_noot(BERICHTEN.get(f, ADV), doel, werk)
        else: maat = Image.open(doel).size
        naam = 'Het Nieuws van den Dag' if krant.startswith('Het nieuws') else krant
        v = dict(id=iso, bestand=doel.relative_to(W).as_posix(), maat=maat, naam=f'{titel}, {naam} {kort}.jpg', krant=naam, datum=iso, datum_tekst=datum, datum_kort=kort, pagina=str(p), plek=plek, noot=f'{noot}, deel 1' if noot else '', groep='fontein',
            pagina_link=url, bronnen=[KB + a for a in art] or [url], delpher=delpher, categorieen=[CAT] + ([cat] if cat else []), caption_nl=nl, caption_en=en, beschrijving=nl + '.', oordeel=oordeel, transcriptie='\n\n'.join(tr))
        if delpher: (UIT / 'plekken').mkdir(exist_ok=True); plekbeeld(BERICHTEN.get(f, ADV), UIT / 'plekken' / f'{f}.webp', werk); v['plekbeeld'] = f'commons/plekken/{f}.webp'
        v['wikitekst'] = wikitekst(v); L.append(v); print(iso, maat, naam)
    meer = [dict(m, groep='fabriek') for m in json.loads((W / 'scripts/kranten/meer_berichten.json').read_text('utf-8')) if m['bestand'] in TITEL]
    def een(m):
        f, noten, pres = m['bestand'], m['groep'] != 'fabriek', m['groep'] == 'presentaties'; iso = f[:10]; j, mm, d = iso.split('-'); kort = f'{d}-{mm}-{j}'; tekst = f'{int(d)} {MAAND[int(mm) - 1]} {j}'
        delen = m['delen'] if noten else BERICHTEN[f]; nl, en = (m['titel_nl'], m['titel_en']) if noten else TITEL[f]; krant = 'Het Nieuws van den Dag' if m['krant'].startswith('Het nieuws') else m['krant']
        doel = W / 'bronnen/kranten' / f'{f}.jpg'; maat = Image.open(doel).size if pres else knip_noot(delen, doel, werk)
        link = preslink(m) if pres else KB + m['artikel'] if noten else m['url']; delpher = not pres or 'artikel' in m; tr, machinaal = preslees(m, werk) if pres else ('', noten); tr = tr if pres else '\n\n'.join(lees(delen, werk)) if noten else (W / 'scripts/website/voorleesteksten' / f'{f}.txt').read_text('utf-8').split('\n', 1)[1].strip()
        jong = int(j) >= 1907; oordeel = ('Twijfel over de rechten: ' + ('de maker van de foto is onbekend. Ga eerst na of de foto vrij is.' if int(j) < 1930 else f'de krant is uit {j} en kan in de Verenigde Staten nog beschermd zijn.')) if jong else 'De eau de cologne of de fabriek wordt hier genoemd.' if re.search('(?i)cologne|coulogne', tr) else 'De fabriek zelf wordt niet genoemd. Het stuk hoort wel bij het verhaal.'
        v = dict(id=f, groep=m['groep'], bestand=doel.relative_to(W).as_posix(), maat=maat, naam=f'{nl}, {krant} {kort}.jpg', krant=krant, datum=iso, datum_tekst=tekst, datum_kort=kort, pagina=str(m['pagina']), plek=plekwoord(delen, werk) if noten else m['plek'].rstrip('.')[0].lower() + m['plek'].rstrip('.')[1:],
            noot=f"noot {re.sub('[a-z]', '', m['noot'])}, deel 2" if noten and not pres else '' if pres else m['noot'] or '', pagina_link=KB + delen[0][0] if delpher else link, bronnen=[link], delpher=delpher, **({} if delpher else {'bewaarder': bewaarder(m)}), **({'dia': dia(m['dia'])} if pres else {}), categorieen=[CAT] + ([krant] if krant in EIGEN_CAT else []), caption_nl=f'{nl}, {krant}, {j}', caption_en=f'{en}, {krant}, {j}', beschrijving=' '.join(filter(None, [nl + '.', UITLEG.get(f, {}).get('tekst') or (m['tekst'] if pres else ''), UITLEG.get(f, {}).get('verband')])), oordeel=oordeel, transcriptie=tr, machinaal=machinaal)
        if jong: v['licentie'] = '{{PD-anon-70-EU}}' + ('\n{{PD-US-expired}}' if int(j) < 1931 else '')
        (UIT / 'plekken').mkdir(exist_ok=True); plekbeeld(delen, UIT / 'plekken' / f'{f}.webp', werk); v['plekbeeld'] = f'commons/plekken/{f}.webp'
        v['wikitekst'] = wikitekst(v); return v
    with ThreadPoolExecutor(6) as ex: L += ex.map(een, meer + [dict(n, groep='noten') for n in NOTEN] + [dict(n, groep='presentaties') for n in PRES])
    print(len(L), 'berichten')
    L.sort(key=lambda v: (v['datum'], v['id'])); (UIT / 'voorstel.json').write_text(json.dumps(L, ensure_ascii=False, indent=1) + '\n', 'utf-8')
    data = json.dumps([{k: q for k, q in v.items() if k != 'wikitekst'} for v in L], ensure_ascii=False).replace('</', '<\\/')
    (UIT / 'controle.html').write_text((Path(__file__).parent / 'controle_sjabloon.html').read_text('utf-8').replace('/*DATA*/', data), 'utf-8')
if __name__ == '__main__': main(Path(sys.argv[1] if len(sys.argv) > 1 else 'krantenwerk'))
