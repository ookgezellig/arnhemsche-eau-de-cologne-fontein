"""Maakt site/vlaggen.js: de dubbele adelaar van Arnhem en de twee leeuwen van Gelderland als vlakjes, om mee te golven met de vlaggen in de zaal.

De omtrek komt van twee tekeningen in het publieke domein op Wikimedia Commons, zie bronnen/vlaggen/README.md. Elk getal is een plek op het doek:
0 tot 1000 van links naar rechts en van boven naar beneden, telkens drie punten per driehoek.
"""
import json, pathlib
import numpy as np
from PIL import Image, ImageFilter
W = pathlib.Path(__file__).resolve().parents[2]

def driehoeken(m, nx, ny, plek):
    """Vult een masker met driehoeken. De rand volgt de omtrek schuin (marching squares), binnenin worden buren samengevoegd."""
    a = np.asarray(Image.fromarray((m * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(m.shape[1] / nx * .45)), float) / 255; H, B = m.shape
    v = np.pad(a, 1)[np.round(np.linspace(0, H + 1, ny + 1)).astype(int)][:, np.round(np.linspace(0, B + 1, nx + 1)).astype(int)]; uit = []
    def vul(p):
        for i in range(1, len(p) - 1): uit.extend([*p[0], *p[i], *p[i + 1]])
    for y in range(ny):
        x = 0
        while x < nx:
            h = [(x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)]; w = [v[q[1], q[0]] for q in h]; vol = [q > .5 for q in w]
            if all(vol):
                e = x + 1
                while e < nx and e - x < 4 and min(v[y, e + 1], v[y + 1, e + 1]) > .5: e += 1
                vul([(x, y), (e, y), (e, y + 1), (x, y + 1)]); x = e; continue
            if any(vol):
                p = []
                for i in range(4):
                    j = (i + 1) % 4
                    if vol[i]: p.append(h[i])
                    if vol[i] != vol[j]: t = (.5 - w[i]) / (w[j] - w[i]); p.append((h[i][0] + (h[j][0] - h[i][0]) * t, h[i][1] + (h[j][1] - h[i][1]) * t))
                vul(p)
            x += 1
    q = np.array(uit).reshape(-1, 2) / [nx, ny]; x0, y0, x1, y1 = plek
    return [int(round(z)) for z in (q * [x1 - x0, y1 - y0] + [x0, y0]).ravel()]

def lees(f, vak):
    i = Image.open(W / 'bronnen/vlaggen' / f).convert('RGBA'); g = Image.new('RGBA', i.size, 'white'); g.alpha_composite(i); a = np.asarray(g.convert('RGB').crop(vak), float); return a[..., 0], a[..., 1], a[..., 2]

r, g, b = lees('wapen-arnhem.png', (672, 380, 1250, 1010)); licht = (r > 120) & (g > 120); goud = licht & (r - b > 45); y, x = np.nonzero(licht); vak = (x.min(), y.min(), x.max() + 1, y.max() + 1)
snij = lambda m: m[vak[1]:vak[3], vak[0]:vak[2]]; bh = (vak[2] - vak[0]) / (vak[3] - vak[1]); h = 760; b_ = h * bh * 2.15 / 1.83 # het doek is 1,83 m breed en hangt 2,15 m omlaag
P = (500 - b_ / 2, 110, 500 + b_ / 2, 110 + h); uit = {'arnhem': {'wit': driehoeken(snij(licht), 84, 96, P), 'goud': driehoeken(snij(goud), 84, 96, P)}}
r, g, b = lees('wapen-gelderland.png', (54, 367, 446, 782)); w = r.shape[1]; links = np.arange(w)[None, :] < w / 2 - 10; rood = (r > 120) & (g < 70) & (b < 80)
uit['gelderland'] = {'goud': driehoeken((r > 150) & (g > 110) & links, 90, 110, (30, 25, 970, 975)), 'zwart': driehoeken((r < 110) & ~links & (np.arange(w)[None, :] > w / 2 + 4), 90, 110, (30, 25, 970, 975)), 'rood': driehoeken(rood, 90, 110, (30, 25, 970, 975))}
(W / 'site/vlaggen.js').write_text('// Gemaakt door scripts/website/maak_vlaggen.py, niet met de hand aanpassen\nexport const VLAGGEN = ' + json.dumps(uit, separators=(',', ':')) + ';\n', encoding='utf-8', newline='\n')
print({k: {c: len(t) // 6 for c, t in d.items()} for k, d in uit.items()}, (W / 'site/vlaggen.js').stat().st_size)
