"""Leidt de plooien van het gordijn af uit de foto en schrijft site/beelden/gordijn.jpg en site/gordijn.js.

De foto wordt met de camerastand uit site/zaal.js rechtgetrokken op het vlak van het gordijn. Lichte en donkere
banen worden omgerekend naar plooien: licht is een kant die naar het licht toe staat. Achter de fontein is het
gordijn niet te zien. Dat stuk is ingevuld met de stof van links ernaast, net als alles links van de rand van de foto
(de website spiegelt de plooien daar).

Gebruik: python scripts/website/maak_gordijn.py
"""
import json, pathlib, re
import numpy as np
from PIL import Image
W = pathlib.Path(__file__).resolve().parents[2]
F = json.loads(re.search(r'export const FOTO = (\{.*?\});', (W / 'site/zaal.js').read_text('utf-8')).group(1))
foto = Image.open(W / 'site/beelden/foto-1876.jpg').convert('L'); A = np.asarray(foto).astype(float); S = foto.width / (F['raam'][2] - F['raam'][0])
X0, X1, H, Z = -2.72, 3.44, 7.56, -2.2; NX, NY = 1024, 512
def vaag(m, s, as_):
    r = int(3 * s) + 1; k = np.exp(-np.arange(-r, r + 1) ** 2 / 2 / s / s); k /= k.sum()
    return np.apply_along_axis(lambda v: np.convolve(np.pad(v, r, 'edge'), k, 'valid'), as_, m)
def bol(x, y):  # onderaan komt het doek links naar voren: dat volgt uit de lijn waar het de vloer raakt
    return np.clip(-(x + .55) * .25, 0, .55) * np.clip(1 - y / 7.5, 0, 1) ** 2
x = np.linspace(X0, X1, NX)[None, :].repeat(NY, 0); y = np.linspace(H, 0, NY)[:, None].repeat(NX, 1); z = Z + bol(x, y)
q = np.stack([x, y, z], -1) - np.array(F['o']); a, b, c = (q @ np.array(F[n]) for n in 'ruf')
u = ((F['k'] * a / c + F['cx']) - F['raam'][0]) * S; v = ((-F['k'] * b / c + F['cy']) - F['raam'][1]) * S
i = np.clip(u, 0, A.shape[1] - 2); j = np.clip(v, 0, A.shape[0] - 2); i0, j0 = i.astype(int), j.astype(int); fi, fj = i - i0, j - j0
G = (A[j0, i0] * (1 - fi) + A[j0, i0 + 1] * fi) * (1 - fj) + (A[j0 + 1, i0] * (1 - fi) + A[j0 + 1, i0 + 1] * fi) * fj
# omtrek van de fontein in de foto, in beeldpunten: daarachter is het doek niet te zien
OM = [(238, 1790), (238, 1140), (318, 1128), (320, 1050), (340, 1040), (340, 975), (430, 965), (625, 965), (625, 1035), (650, 1040), (620, 950), (590, 850), (655, 730), (596, 720), (596, 680), (690, 640), (692, 600), (680, 400), (760, 390), (790, 640), (880, 690), (880, 740), (850, 750), (895, 870), (895, 920), (830, 940), (830, 1040), (845, 1040), (845, 960), (1040, 960), (1040, 1040), (1085, 1060), (1090, 1140), (1368, 1140), (1368, 1790)]
from PIL import ImageDraw
m = Image.new('L', foto.size); ImageDraw.Draw(m).polygon(OM, fill=255); mask = (np.asarray(m)[j0, i0] > 0) | (v > A.shape[0] - 3) | (v < 0)
# bovenrand: eerste plek van boven waar het beeld donker blijft
rand = []
for k in range(NX):
    # begin bij de gemeten hoogte en zoek de sprong van licht naar donker
    kol = G[:, k]; d = [kol[max(0, n - 5):n].mean() - kol[n:n + 6].mean() for n in range(5, 45)]; rand.append(y[5 + int(np.argmax(d)), 0])
rand = np.array(rand); rand = np.clip([np.median(rand[max(0, k - 5):k + 6]) for k in range(NX)], 7.34, H); xs = x[0]
schuin = np.interp(xs, [2.70, 2.724, 2.756, 3.122, 3.366, 3.44], [7.5, 7.38, 7.28, 6.84, 6.5, 6.4]); rand = np.where(xs > 2.7, schuin, rand)  # de afgeschuinde hoek, gemeten in de foto
zicht = ~mask & (y < rand[None, :] - .05) & (x < 3.36); L = np.log(G + 14)
# mediaan tegen vlekken en krassen
L = np.median(np.stack([np.roll(L, (dy, dx), (0, 1)) for dy in (-3, 0, 3) for dx in (-1, 0, 1)]), 0)
# de strook helemaal links is van boven tot onder zichtbaar: gespiegeld herhaald vult die de rest
gem = lambda q, w, s: vaag(vaag(q * w, s, 1), s * .6, 0) / np.maximum(vaag(vaag(w.astype(float), s, 1), s * .6, 0), 1e-6)
zicht_f = zicht.astype(float); grond = gem(L, zicht_f, 90); plat0 = np.where(zicht, L - grond, 0)
A0, A1 = 8, 182; per = A1 - A0; k = np.abs((np.arange(NX) - A0) % (2 * per) - per); vulling = plat0[:, A1 - 1 - np.clip(k, 0, per - 1)] * .8
w = np.clip(vaag(vaag(zicht_f, 7, 1), 7, 0) * 2 - 1, 0, 1); uit = plat0 * w + vulling * (1 - w)
plat = np.clip(uit, -.7, .7)
helling = vaag(vaag(plat, 2.2, 1), 5, 0); dieptes = np.cumsum(helling, 1) * (X1 - X0) / NX; dieptes -= vaag(dieptes, 42, 1)  # plooien tot ongeveer een halve meter breed
diep = dieptes / np.percentile(np.abs(dieptes), 99.5); fijn = plat - vaag(plat, 9, 1) * .35
B = np.vstack([np.clip(diep * .5 + .5, 0, 1) * 255, np.clip(fijn * 127 / .7 + 128, 0, 255)]).astype(np.uint8)  # boven de plooien, onder de tekening van de stof
Image.fromarray(B).save(W / 'site/beelden/gordijn.jpg', quality=84, optimize=True)
r = [round(float(rand[k]), 3) for k in np.linspace(0, NX - 1, 129).astype(int)]
(W / 'site/gordijn.js').write_text('// Gemaakt door scripts/website/maak_gordijn.py: plek, bovenrand (m) en plooien van het gordijn, afgeleid uit de foto.\nexport const DOEKMAAT = ' + json.dumps({'x0': X0, 'x1': X1, 'h': H, 'z': Z, 'rand': r}) + ';\n', 'utf-8')
print('bovenrand', min(r), max(r), 'zichtbaar', zicht.mean().round(2), (W / 'site/beelden/gordijn.jpg').stat().st_size // 1024, 'kB')
if __import__('os').environ.get('KIJK'):
    n = lambda q: ((q - q.min()) / np.ptp(q) * 255).astype(np.uint8); Image.fromarray(np.vstack([np.clip(G * 2, 0, 255).astype(np.uint8), n(plat), n(diep)])).save(__import__('os').environ['KIJK'])
