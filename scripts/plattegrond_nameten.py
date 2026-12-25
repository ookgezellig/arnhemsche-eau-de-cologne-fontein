"""Meet de fontein (nummer 120) na op de plattegrond van 1876, met de getekende schaalbalk.

Gebruik: python scripts/plattegrond_nameten.py  (nodig: pymupdf, numpy, pillow)
"""
import pathlib
import fitz, numpy as np
from PIL import Image
W = pathlib.Path(__file__).resolve().parents[1]
P = fitz.open(W / 'bronnen/media/PlattegrondPhiladelphia1876/Plattegrond-NLAfdeling.pdf')[0]
Z = 8.0
S = 1862.88 / 1500


def stuk(b):
    r = P.get_pixmap(matrix=fitz.Matrix(Z, Z), clip=fitz.Rect(*[v * S for v in b]))
    g = np.asarray(Image.frombytes('RGB', (r.width, r.height), r.samples).convert('L'), float)
    return np.median(g) - g  # donkere inkt wordt positief


def midden(p, i, w=6):
    s = np.clip(p[max(0, i - w):i + w + 1], 0, None); return max(0, i - w) + (s * np.arange(len(s))).sum() / s.sum()


# schaalbalk: de maatstrepen van 2 tot en met 9 meter staan los van de fijne verdeling
b = stuk((12, 1205, 52, 1430)); kol = int(b[int(.3 * len(b)):int(.8 * len(b))].mean(0)[60:200].argmax()) + 60
balk = b[:, kol + 12:kol + 22].mean(1); i = np.flatnonzero(balk > .45 * balk.max())
streep = np.array([midden(balk, int(g.mean()), 4) for g in np.split(i, np.flatnonzero(np.diff(i) > 3) + 1)])
reeks = max(([s] + [streep[np.abs(streep - s - k * 150.5).argmin()] for k in range(1, 8)] for s in streep),
            key=lambda r: -np.abs(np.diff(r) - 150.5).max())
assert np.abs(np.diff(reeks) - 150.5).max() < 6, 'maatstrepen niet gevonden'
k = np.arange(8); (M, nul) = np.polyfit(k, reeks, 1); rest = np.std(reeks - (M * k + nul), ddof=2)
print(f'1 meter = {M:.1f} beeldpunten, maatstrepen wijken {rest / M * 100:.1f} cm af')

# voetstuk: vier randen, op drie hoogten gemeten
f = stuk((295, 1230, 370, 1305)); n = f.shape[0]; assert abs(f.shape[1] - n) < 3
def randen(a, stroken):
    uit = []
    for u, v in stroken:
        q = a[int(u * n):int(v * n)].mean(0)
        uit.append([midden(q, int(q[s:e].argmax()) + s) for s, e in ((int(.1 * n), int(.19 * n)), (int(.79 * n), int(.88 * n)))])
    return np.array(uit)
# de stroken lopen langs de kringen heen
x, y = randen(f, ((.27, .4), (.55, .62), (.7, .84))), randen(f.T, ((.36, .42), (.5, .57), (.76, .81))); bx, by = (x[:, 1] - x[:, 0]) / M, (y[:, 1] - y[:, 0]) / M
print(f'voetstuk: {bx.mean():.2f} (spreiding {np.ptp(bx):.2f}) bij {by.mean():.2f} (spreiding {np.ptp(by):.2f}) meter')
print(f'diagonaal: {np.hypot(bx.mean(), by.mean()):.2f} meter')

# kringen: middelpunt en straal van de buitenste lijn
Y, X = np.mgrid[:n, :n]
def kring(cx, cy, r0, r1):
    best = None
    for stap in (4, 1, .25):
        ruimte = [(cx, cy, r) for r in np.arange(r0, r1, 1)] if best is None else None
        c = [(cx + i * stap, cy + j * stap) for i in range(-5, 6) for j in range(-5, 6)]
        w = np.linspace(0, 2 * np.pi, 180, endpoint=False); top = (-1, 0, 0, 0)
        for u, v in c:
            for r in np.arange(r0, r1, .5):
                s = f[np.clip((v + r * np.sin(w)).round().astype(int), 0, n - 1), np.clip((u + r * np.cos(w)).round().astype(int), 0, n - 1)].mean()
                if s > top[0]: top = (s, u, v, r)
        _, cx, cy, best = top; r0, r1 = best - 3, best + 3
    return cx, cy, best
q = n / 1119
K = {naam: kring(u * q, v * q, a * q, b * q) for naam, (u, v, a, b) in {'linksachter': (304, 357, 60, 72), 'linksvoor': (303, 847, 60, 72), 'rechtsvoor': (750, 843, 60, 72), 'zuil': (738, 367, 74, 88)}.items()}
mx, my = x.mean(), y.mean()
for naam, (u, v, r) in K.items():
    print(f'{naam:12s} rechts van het midden {(u - mx) / M:+.2f}, naar achteren {(my - v) / M:+.2f}, middellijn {2 * r / M:.2f} meter')
print('ons model:   voetstuk 3.60, kommen 0.90 uit het midden, zuil +0.79 en +0.90')
