"""Maakt de stilstaande beelden van de doos, doos-voor.webp en doos-achter.webp, van de draaibare doos op de website.

Draai eerst doos.py (de kanten) en binnenkant.py (de inhoud), en daarna bouw.py in scripts/website.
Gebruik: python scripts/steentjes/doosbeeld.py http://127.0.0.1:8138
"""
import io, sys
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
UIT = Path(__file__).resolve().parents[2] / 'site/beelden/steentjes'
with sync_playwright() as p:
    b = p.chromium.launch(); s = b.new_page(viewport={'width': 1300, 'height': 950}, device_scale_factor=2, reduced_motion='reduce'); s.goto(sys.argv[1].rstrip('/') + '/maak.html')
    s.evaluate("document.getElementById('doos3d').scrollIntoView({block:'start',behavior:'instant'})"); s.wait_for_function('window.DOOS')
    s.add_style_tag(content='body>*:not(main),main>*:not(#steentjes),#steentjes .inl,.dozen figcaption,.dozen figure+figure{display:none!important}html,body,main,section{background:none!important}.dozen{grid-template-columns:930px!important}#steentjes{padding:0!important}')
    for naam, hoek in (('voor', .5), ('achter', -2.7)):
        s.evaluate("n => document.querySelector(`[data-naar='${n}']`).click()", str(hoek)); s.wait_for_timeout(600)
        im = Image.open(io.BytesIO(s.locator('#doos3d').screenshot(omit_background=True))); im.save(UIT / f'doos-{naam}.webp', quality=88, method=4); print(naam, im.size)
    b.close()
