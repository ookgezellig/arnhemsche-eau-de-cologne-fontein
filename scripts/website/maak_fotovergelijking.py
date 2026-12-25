"""Maakt het beeld van het model vanaf de plek van de fotograaf, voor de fotoschuif op de website.

Draai eerst maak_bronbeelden.py, dat de foto zelf uitsnijdt.

Gebruik: python scripts/website/maak_fotovergelijking.py  (nodig: playwright en een lokale webserver op poort 8138)
"""
import base64, io, pathlib
from PIL import Image
from playwright.sync_api import sync_playwright
W = pathlib.Path(__file__).resolve().parents[2]
foto = Image.open(W / 'site/beelden/foto-1876.jpg')
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--ignore-gpu-blocklist'])
    s = b.new_page(viewport={'width': foto.width // 2, 'height': foto.height // 2}, device_scale_factor=2)
    s.goto('http://127.0.0.1:8138/index.html'); s.wait_for_function('window.F', timeout=60000)
    d = s.evaluate("async()=>{F.wijze('foto');const c=document.getElementById('zaal');c.style.cssText='position:fixed;inset:0;width:100vw;height:100vh;z-index:99';await new Promise(r=>setTimeout(r,500));F.nuTekenen();return c.toDataURL('image/png')}")
    Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).convert('RGB').resize(foto.size, 3).save(W / 'site/beelden/model-vanaf-fotoplek.jpg', quality=90)
    b.close()
