"""Zet de goedgekeurde krantenberichten op Wikimedia Commons.
Proef:  python scripts/commons/upload.py commons-akkoord.json          (toont alleen wat er zou gebeuren)
Echt:   python scripts/commons/upload.py commons-akkoord.json --echt
Alleen berichten met de keuze 'plaatsen' gaan mee. Bestaande bestanden worden nooit overschreven.
Voor --echt is pywikibot nodig en moet je zelf zijn ingelogd (pwb login). Er staan geen wachtwoorden in dit script."""
import json, sys, time
from pathlib import Path
W = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding='utf-8')
VELDEN = ('naam', 'caption_nl', 'caption_en', 'beschrijving', 'transcriptie')
def lijst(akkoord):
    from maak_voorstel import wikitekst
    a = json.loads(Path(akkoord).read_text('utf-8'))['berichten']; L = []
    for v in json.loads((W / 'commons/voorstel.json').read_text('utf-8')):
        k = a.get(v['id'], {})
        if k.get('keuze') != 'plaatsen': continue
        v |= {f: k[f].strip() for f in VELDEN if f in k}; v['wikitekst'] = wikitekst(v)
        fout = [f'{f} is leeg' for f in VELDEN if not v[f]] + [f'{f} is te lang' for f in ('caption_nl', 'caption_en') if len(v[f]) > 250]
        if not v['naam'].endswith('.jpg') or set('#<>[]|{}:/') & set(v['naam']) or len(v['naam'].encode()) > 240: fout.append('bestandsnaam mag zo niet')
        if fout: sys.exit(f"{v['id']}: {', '.join(fout)}")
        L.append(v)
    return L
def main():
    L = lijst(sys.argv[1]); echt = '--echt' in sys.argv; print(len(L), 'berichten om te plaatsen', '' if echt else '(proef, er wordt niets geüpload)')
    if not echt:
        for v in L: print('\n=== ' + v['naam'] + '\n' + v['wikitekst'])
        return
    import pywikibot
    site = pywikibot.Site('commons', 'commons'); site.login(); print('Ingelogd als', site.user())
    for v in L:
        b = pywikibot.FilePage(site, 'File:' + v['naam'])
        if b.exists(): print('bestaat al, overgeslagen:', v['naam']); continue
        # ignore_warnings=False: bij een dubbel bestand stopt Commons de upload
        if not site.upload(b, source_filename=str(W / v['bestand']), comment='Krantenbericht over de Arnhemse Eau de Cologne-fontein', text=v['wikitekst'], ignore_warnings=False): print('NIET gelukt:', v['naam']); continue
        b = pywikibot.FilePage(site, 'File:' + v['naam'])
        data = {'labels': {t: {'language': t, 'value': v['caption_' + t]} for t in ('nl', 'en')}}
        site.simple_request(**{'action': 'wbeditentity', 'id': f'M{b.pageid}', 'data': json.dumps(data, ensure_ascii=False), 'token': site.tokens['csrf'], 'summary': 'Captions in het Nederlands en Engels', 'assert': 'user'}).submit()
        print('geplaatst:', b.full_url()); time.sleep(5)
if __name__ == '__main__': main()
