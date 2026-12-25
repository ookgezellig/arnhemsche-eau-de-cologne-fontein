"""Maakt de afbeeldingen van de doos en het model voor de website.

    python scripts/steentjes/doos.py <adres van de lokale server> <map met beelden uit render.py>
"""
import io, sys
from pathlib import Path
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

REPO = Path(__file__).resolve().parents[2]
UIT = REPO / 'site/beelden/steentjes'


def main():
    adres, bron = sys.argv[1].rstrip('/'), Path(sys.argv[2]); UIT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(); s = b.new_page(viewport={'width': 1240, 'height': 1420}, device_scale_factor=1.5)
        s.route('**/__UIT__/*', lambda r: r.fulfill(path=str(bron / r.request.url.rsplit('/', 1)[1])))
        s.goto(adres + '/scripts/steentjes/doos.html', wait_until='domcontentloaded'); s.wait_for_function('window.klaar'); s.evaluate('Promise.all([document.fonts.ready, ...[...document.images].map(i => i.decode())]).then(() => 1)'); s.wait_for_timeout(500)
        for n in ('voor', 'achter'):
            im = Image.open(io.BytesIO((s.evaluate('n => { for (const e of document.querySelectorAll(".beeld")) e.hidden = e.id !== n }', n), s.screenshot(omit_background=True, timeout=60000))[1])); im.save(UIT / f'doos-{n}.webp', quality=88, method=4)
        s.close(); s = b.new_page(viewport={'width': 1240, 'height': 1420}, device_scale_factor=2.4); s.route('**/__UIT__/*', lambda r: r.fulfill(path=str(bron / r.request.url.rsplit('/', 1)[1])))
        s.goto(adres + '/scripts/steentjes/doos.html', wait_until='domcontentloaded'); s.wait_for_function('window.klaar'); s.evaluate('Promise.all([document.fonts.ready, ...[...document.images].map(i => i.decode())]).then(() => 1)')
        # de kanten los, scherp genoeg om op in te zoomen, voor de draaibare doos op de website
        s.add_style_tag(content='.beeld{perspective:none!important}.doos{transform:none!important;left:0!important;top:0!important}.v{transform:none!important;left:0!important;top:0!important}.schim,.front:after{display:none!important}')
        for beeld, vlak, naam, b2 in (('voor', '.front', 'voorkant', 900), ('achter', '.front', 'achterkant', 900), ('voor', '.zij', 'links', 190), ('achter', '.zij', 'rechts', 190)):
            s.evaluate('([b, v]) => { for (const e of document.querySelectorAll(".beeld")) e.hidden = e.id !== b; for (const e of document.querySelectorAll(".v")) e.hidden = !e.matches(v) }', [beeld, vlak])
            im = Image.open(io.BytesIO(s.screenshot(clip={'x': 0, 'y': 0, 'width': b2, 'height': 1200}))).convert('RGB'); im.save(UIT / f'kant-{naam}.webp', quality=86, method=4)
        b.close()
    # de schaduw op de vloer laten uitlopen, zodat het beeld geen zichtbare rand heeft
    im = Image.open(bron / 'voor.png').convert('RGBA'); d = np.asarray(im).astype(float).copy(); h, w = d.shape[:2]; y, x = np.mgrid[0:h, 0:w]
    rand = np.clip(np.minimum(np.minimum(x, w - 1 - x) / (w * .12), np.minimum(y, h - 1 - y) / (h * .09)), 0, 1); vloer = (d[..., 3] < 235) & (d[..., :3].max(2) < 30); d[..., 3] = np.where(vloer, d[..., 3] * rand ** 1.5, d[..., 3]); im = Image.fromarray(d.round().astype('uint8'))
    im.resize((1300, round(1300 * im.height / im.width)), Image.LANCZOS).save(UIT / 'model.webp', quality=88, method=4)
    for f in sorted(UIT.iterdir()): print(f.name, f.stat().st_size // 1024, 'kB')


if __name__ == '__main__': main()
