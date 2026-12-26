"""Schrijft scripts/website/onderdelen.json: de naam in het adres en de titel van elk onderdeel van de fontein.

Loopt daarvoor met een onzichtbare browser door het 3D-model, zoals de knop Volgende dat doet. Alleen nodig als er
een onderdeel bijkomt of anders gaat heten. De lijst komt op adressen.html.

    pip install playwright && playwright install chromium
    python -m http.server 8138        (in een ander venster, vanuit de hoofdmap)
    python scripts/website/maak_onderdelen.py
"""
import json, pathlib, sys
from playwright.sync_api import sync_playwright
UIT = pathlib.Path(__file__).with_name('onderdelen.json')
with sync_playwright() as p:
    s = p.chromium.launch(args=['--ignore-gpu-blocklist'] + (['--use-angle=d3d11'] if sys.platform == 'win32' else [])).new_page(); s.goto((sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8138') + '/index.html')
    s.wait_for_function('window.F&&F.bezoekers.length>13', timeout=120000); s.evaluate("document.querySelector('[data-reeks=fontein]').click()"); l = []
    while True:
        s.wait_for_timeout(150); nu = s.evaluate("[F.los,document.querySelector('#deeltitel').textContent]")
        if l and l[-1] == nu: break
        l.append(nu); s.evaluate('F.stap(1)')
UIT.write_text(json.dumps(l, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n'); print(len(l), 'onderdelen')
