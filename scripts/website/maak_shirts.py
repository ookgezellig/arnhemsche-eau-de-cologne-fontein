"""Maakt de tekeningen van de shirts en de schets van een productpagina: site/beelden/shirt/*.webp.

    pip install playwright pillow
    python scripts/website/maak_shirts.py

De shirts komen uit site/shirt.js. Er zit geen foto, logo of keurmerk van een winkel in. In de schets staat dat het shirt niet te koop is.
"""
import functools, http.server, io, threading
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
W = Path(__file__).resolve().parents[2]; UIT = W / 'site/beelden/shirt'; UIT.mkdir(exist_ok=True)
class Stil(http.server.SimpleHTTPRequestHandler):
    extensions_map = {'.js': 'text/javascript', '.html': 'text/html', '': 'application/octet-stream'}
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Stil, directory=str(W))); threading.Thread(target=srv.serve_forever, daemon=True).start()
CSS = '''*{box-sizing:border-box}body{margin:0;background:#fff;color:#222;font:17px/1.45 Roboto,"Segoe UI",Arial,sans-serif}.s svg{display:block;width:100%}
.b{background:#ffe9b8;color:#2a1a16;font:700 21px/1.3 "Segoe UI",Arial,sans-serif;text-align:center;padding:13px;border-bottom:3px solid #9c3026}.z{background:#000;color:#fff;font-size:13px;padding:8px 70px;display:flex;justify-content:space-between}
.k{display:flex;align-items:center;gap:36px;padding:26px 70px;font:800 20px "Segoe UI",Arial}.k b{margin-left:120px;font-size:28px;letter-spacing:.06em;color:#444}.p{display:grid;grid-template-columns:76px 720px 1fr;gap:26px;padding:22px 70px}.d{display:grid;gap:14px;align-content:start}.d div{border:1px solid #ddd;border-radius:8px;padding:5px}.d div:first-child{border:2px solid #222}
h1{font:800 32px "Segoe UI",Arial;margin:0 0 4px}.w{display:flex;gap:10px;align-items:center;margin:16px 0}.w i{font-style:normal;border:1px solid #ccc;border-radius:6px;padding:14px 22px}.w i.a{border:2px solid #222}.koop{background:#b5b5b5;border:1px solid #333;text-align:center;padding:18px;margin:18px 0;font-size:18px}.g{background:#f4f3f1;padding:16px 22px}.g p{margin:6px 0}'''
PAGINA = '''<div class="b">Schets. Dit is niet de echte webwinkel en dit shirt is niet te koop.</div><div class="z"><span>T-SHIRTS VAN BIOLOGISCH KATOEN</span><span>GETEKEND VOOR DE SITE OVER DE FONTEIN</span></div><div class="k"><span>SHIRTS</span><span>TRUIEN</span><span>EN MEER</span><b>Okimono?</b></div>
<div class="p"><div class="d"><div class="s" data-s="v"></div><div class="s" data-s="vs"></div><div class="s" data-s="a"></div><div class="s" data-s="z"></div><div class="s" data-s="g"></div></div><div class="s" data-s="v"></div>
<div><h1>Eau de Cologne</h1>Ontwerp naar <b style="color:#a8480a">de fontein van P.J.H. Cuypers</b><br>T-shirt van <b style="color:#1b6b34">biologisch katoen</b><p style="font-size:24px;margin:16px 0">Prijs: nog niet te koop</p>
<p>‘Eau de Cologne’ is een ode aan een verdwenen fontein. Er kwam geen water uit, maar parfum. De fabriek die hem liet maken, begon in 1873 in de Bergstraat in Arnhem.</p>
<div class="w">Halsvorm: <i class="a">V-hals</i><i>Ronde hals</i><span style="margin-left:auto">Kleur: <b>Rood</b></span></div><div class="w">Maat: <i>S</i><i>M</i><i>L</i><i>XL</i><i>XXL</i></div><div class="koop">DIT SHIRT BESTAAT NOG NIET</div>
<div class="g"><p>Voorop: de fontein in goud, zonder tekst</p><p>Achterop: rechtsonder een kleine titel</p><p>Het logo kun je downloaden op de pagina Zelf maken</p></div></div></div>'''
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_page(viewport={'width': 1600, 'height': 1000}); g.goto(f'http://127.0.0.1:{srv.server_address[1]}/logo/')
    def beeld(naam, html, vak=None):
        g.set_content(f'<style>{CSS}</style>{html}')
        g.evaluate("async O => { const { shirt } = await import('/site/shirt.js'); const S = { v: {}, vs: { soort: 'samen' }, a: { achter: true }, z: { stof: '#1b1b1d' }, g: { stof: '#23483b', inkt: '#f4e6cf' } }; document.querySelectorAll('[data-s]').forEach(e => e.innerHTML = shirt({ ...O, ...S[e.dataset.s] })) }", {'label': '#e07a28', 'hals': 'v', 'titel': 'EAU DE COLOGNE', 'onder': 'NAAR DE FONTEIN VAN P.J.H. CUYPERS, 1876'})
        im = Image.open(io.BytesIO(g.locator(vak).screenshot() if vak else g.screenshot())).convert('RGB'); im.save(UIT / f'{naam}.webp', quality=84, method=6); print(naam, im.size)
    for n, s in (('voor-logo', 'v'), ('voor-samen', 'vs'), ('achter', 'a')): beeld(n, f'<div class="s" id="x" style="width:900px" data-s="{s}"></div>', '#x')
    beeld('productpagina', PAGINA); b.close()
