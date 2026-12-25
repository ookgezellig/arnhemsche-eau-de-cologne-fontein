"""Maakt afbeeldingen van het model in steentjes, met doorzichtige achtergrond.

    python scripts/steentjes/render.py <adres van de lokale server> <uitvoermap> [naam ...] [--proef]
"""
import base64, io, sys, time
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

BEELD = {  # oog en kijkpunt in noppen
    'voor': dict(b=2000, h=2300, oog=[-62, -108, 66], naar=[14.2, 15, 23.4], hoek=25),
    'achter': dict(b=1800, h=2100, oog=[112, 120, 74], naar=[18, 20, 22.6], hoek=24.5, zon=[.7, .5, .8]),
    'toren': dict(b=1200, h=1200, oog=[-22, -40, 62], naar=[29.5, 29.5, 41], hoek=22),
    'kom': dict(b=1200, h=900, oog=[-24, -46, 42], naar=[13, 10, 14.5], hoek=16),
    'zijkant': dict(b=1500, h=1800, oog=[16, -240, 24], naar=[16, 20, 24], hoek=12.6),
    'boven': dict(b=1500, h=1500, oog=[15.9, 19, 190], naar=[16, 20, 0], hoek=17),
}


def main():
    a = [x for x in sys.argv[1:] if x != '--proef']; proef = '--proef' in sys.argv; uit = Path(a[1]); uit.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--use-angle=d3d11', '--ignore-gpu-blocklist']); s = b.new_page(); s.on('pageerror', lambda e: print('FOUT', e)); s.on('console', lambda c: c.type == 'error' and print(c.text[:300]))
        s.goto(a[0].rstrip('/') + '/scripts/steentjes/render.html'); s.wait_for_function('window.klaar', timeout=60000)
        im = Image.open(io.BytesIO(base64.b64decode(s.evaluate('opdruk()').split(',')[1]))).convert('RGB').crop((0, 0, 2048, 1108)); im.save(Path(__file__).resolve().parents[2] / 'site/beelden/steentjes/opdruk.webp', quality=90)  # voor de website
        for n in a[2:] or BEELD:
            o = dict(BEELD[n]); t = time.time(); o['beurten'] = 40 if proef else 260
            if proef: o['b'] //= 2; o['h'] //= 2
            print(n, s.evaluate('o => teken(o)', o), f'{time.time() - t:.1f} s'); (uit / f'{n}.png').write_bytes(base64.b64decode(s.evaluate("document.getElementById('c').toDataURL('image/png').split(',')[1]")))
        b.close()


if __name__ == '__main__': main()
