"""Maakt de drie kastjes met dubbele deurtjes aan de voorkant van het voetstuk.

Gebruik (vanuit de hoofdmap van het project):
  python scripts/kastjes.py meten    meet hoe ver elk deurtje open kan zonder een zuiltje te raken
  python scripts/kastjes.py site     zet de kastjes in site/fontein.glb (kan vaker achter elkaar)
  python scripts/kastjes.py print    schrijft de STL-bestanden en zet de delen in 3d-modellen/onderdelen.json
                                     (draai daarna python scripts/exporteren.py maken)

Draai 'site' opnieuw na scripts/website/maak_glb.py en 'print' na scripts/exporteren.py inlezen,
want die twee zetten de dichte voorwand weer terug.

Wat de bronnen laten zien: zes panelen in drie paren, met stangetjes, en kasten in het voetstuk
die als bergplaats dienden. Scharnieren, planken, flesjes in de kastjes en de draairichting zijn ingevuld.
Maten in mm op modelschaal (circa 1:12,8). x naar rechts, y naar achteren, z omhoog.
"""
import json, math, os, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exporteren import HOOFD, LIJST, RUG, STL, las, lees, schrijf

GLB = os.path.join(HOOFD, 'site', 'fontein.glb')
KLEUR = {'rood': '#a33a30', 'goud': '#b9923f', 'groen': '#2f5d4c', 'creme': '#efe6cf', 'krans': '#efe6cf', 'glas': '#9dbfb6', 'donkerglas': '#4b5c57'}
VAK = [(-109.0, 67.4), (-41.5, 82.9), (41.5, 67.4)]   # linkerkant en breedte van de drie wandvakken, zie deel1_kast.py
YW, ZW = -119.0, 8.0                                    # voorvlak van de wand en bovenkant van de voetplaat
# een vak, gemeten vanaf links, het voorvlak en de voetplaat
L0, R0 = 2.4, 2.9          # stijl links en rechts naast de deurtjes
Z0, Z1 = 17.1, 69.5        # opening, onder en boven
DIK, SPEEL = 3.7, .2       # dikte van een deurtje en de speling eromheen
AS = 1.3                   # draaipunt: zo ver van de scharnierkant en van het voorvlak
PEN = 1.2                  # gat voor een stukje ijzerdraad (paperclip) van 1 mm
KV, KA, KB = 8.1, 31.8, 1.2   # kastje: voorkant, achterwand van binnen, dikte van de wanden
VLOER = [17.1, 35.0, 52.6]    # bovenkant van de bodem en de twee planken; elke plank is 1 mm dik
KTOP = 72.5
RIJEN = [('ton', 'ton', 'vierkant'), ('rechthoek', 'kegel', 'kegel'), ('slank_groen', 'slank_groen', 'slank_rood')]   # van onder naar boven


# ---------- vormen: altijd gesloten, als driehoeken (n, 3, 3)
def blokken(*stappen):
    """(+1 of -1, x0, x1, y0, y1, z0, z1): blokken erbij en eraf, op een gezamenlijk raster."""
    as_ = [np.unique(np.round([s[1 + 2 * i + j] for s in stappen for j in (0, 1)], 4)) for i in range(3)]
    vol = np.zeros([len(a) + 1 for a in as_], bool)
    for s in stappen:
        r = [np.searchsorted(as_[i], np.round([s[1 + 2 * i], s[2 + 2 * i]], 4)) + 1 for i in range(3)]
        vol[r[0][0]:r[0][1], r[1][0]:r[1][1], r[2][0]:r[2][1]] = s[0] > 0
    uit = []
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        v = np.moveaxis(vol, (a, b, c), (0, 1, 2)); d = v[1:].astype(int) - v[:-1]
        for i, j, k in np.argwhere(d):
            p = np.zeros((4, 3)); p[:, a] = as_[a][i]; p[:, b] = as_[b][[j - 1, j, j, j - 1]]; p[:, c] = as_[c][[k - 1, k - 1, k, k]]
            if d[i, j, k] > 0: p = p[::-1]
            uit += [p[[0, 1, 2]], p[[0, 2, 3]]]
    return np.array(uit)

def oren(P):
    """Verdeel een veelhoek, ook een met inhammen, in driehoeken (tegen de klok in)."""
    i, uit = list(range(len(P))), []; kr = lambda a, b, c: (P[b][0] - P[a][0]) * (P[c][1] - P[a][1]) - (P[b][1] - P[a][1]) * (P[c][0] - P[a][0])
    while len(i) > 3:
        for k in range(len(i)):
            a, b, c = i[k - 1], i[k], i[(k + 1) % len(i)]
            if kr(a, b, c) > 1e-9 and not any(kr(a, b, q) >= 0 and kr(b, c, q) >= 0 and kr(c, a, q) >= 0 for q in i if q not in (a, b, c)): break
        else: k = 1; a, b, c = i[0], i[1], i[2]
        uit.append((a, b, c)); i.pop(k)
    return uit + [tuple(i)]

def stapel(*lagen):
    """lagen: (hoogte, veelhoek); elke laag heeft evenveel punten. De zijkanten lopen recht door tussen de lagen."""
    P = [np.asarray(p, float) for _, p in lagen]; z = [h for h, _ in lagen]; n = len(P[0]); s = sum(P[0][i - 1][0] * P[0][i][1] - P[0][i][0] * P[0][i - 1][1] for i in range(n))
    if s < 0: P = [p[::-1] for p in P]
    V = [np.c_[p, np.full(n, h)] for p, h in zip(P, z)]; uit = [V[0][list(t)[::-1]] for t in oren(P[0])] + [V[-1][list(t)] for t in oren(P[-1])]
    for a, b in zip(V, V[1:]):
        for i in range(n): j = (i + 1) % n; uit += [np.array([a[i], a[j], b[j]]), np.array([a[i], b[j], b[i]])]
    return np.array(uit)

def rond(d, n): return [(d / 2 * math.cos(2 * math.pi * i / n), d / 2 * math.sin(2 * math.pi * i / n)) for i in range(n)]
def draai(n, *zd): return stapel(*[(z, rond(d, n)) for z, d in zd])
def schuin(w, c=.8): h = w / 2; return [(h, c - h), (h, h - c), (h - c, h), (c - h, h), (-h, h - c), (-h, c - h), (c - h, -h), (h - c, -h)]
def duig(d, n, diep):
    return [(r * math.cos(2 * math.pi * (i + q) / n), r * math.sin(2 * math.pi * (i + q) / n)) for i in range(n) for q, r in ((-.3, d / 2), (.3, d / 2), (.5, d / 2 - diep))]
def rechtop(P, y0, y1):   # veelhoek in x en z, met dikte van y0 naar y1
    V = stapel((y0, P), (y1, P)); return np.stack([V[..., 0], V[..., 2], V[..., 1]], -1)[:, ::-1]


# ---------- stukken uit het bestaande model
_D = None
def deel(naam):
    global _D
    _D = _D or {p['name']: p for p in json.load(open(LIJST))}; p = _D[naam]; M = np.array(p['m']); return lees(os.path.join(STL, p['key'] + '.stl')) @ M[:, :3].T + M[:, 3]
def losse(V):
    v, F = las(V, 1e-3); p = list(range(len(v)))
    def f(a):
        while p[a] != a: p[a] = p[p[a]]; a = p[a]
        return a
    for a, b, c in F.tolist(): p[f(b)] = f(a); p[f(c)] = f(a)
    g = np.array([f(a) for a in F[:, 0]]); return [v[F[g == k]] for k in np.unique(g)]
def bij(naam, x, y, r, z):   # losse stukken rond een plek, teruggeschoven naar nul
    s = [q for q in losse(deel(naam)) if np.hypot(*((q.reshape(-1, 3).min(0) + q.reshape(-1, 3).max(0)) / 2 - [x, y, 0])[:2]) < r]
    return np.concatenate(s) - [x, y, z]


# ---------- de flesjes: dezelfde soorten als op de etagères en de toonbank, zie deel2_opbouw.py
def slank(H, d, band, v1):
    """v1: soort ring in het model (onder of boven)."""
    n = max(1.95, d * .4); z0 = max(1.4, .095 * H) + .5; z1 = .335 * H; R = {'onder': 41.6, 'boven': 38.6}[v1]; h = {'onder': 122, 'boven': 141}[v1]
    m = max(n + .35, d * .52)
    def fles(k): return [('creme', draai(k, (1.2, d), (z0, d), (z0 + .001, d - 1.8), (z1 - .001, d - 1.8), (z1, d), (.43 * H, d), (.56 * H, d * .8), (.69 * H, m), (.84 * H, n), (.92 * H, n))),
        (band, draai(k, (z0 + .001, d - .6), (z1 - .001, d - .6))), ('rood', draai(k, (.862 * H, n + .45), (.884 * H, n + .45))), ('rood', draai(k, (.9 * H, n + .35), (.97 * H, n + .33), (H, n - .4)))]
    return fles(20) + [('krans', bij(f'ring_a_{v1}_krans_vr', 75, -75 - R, d * .62, h))], fles(12)
def ton():
    H, d, q = 14.2, 4.8, .96; K = [(1.45, .3), (.95, 1.15), (.1, 1.0), (-.75, 1.3), (-1.4, .5), (-1.2, -.55), (-.35, -1.2), (.5, -1.0), (1.25, -.75)]; w = lambda f: duig(d * f, 8, .34)
    s = [('donkerglas', stapel((1.2, w(.77)), (.255 * H, w(.97)))), ('donkerglas', draai(16, (.255 * H, d * 1.04), (.435 * H, d * 1.04))), ('donkerglas', stapel((.435 * H, w(.97)), (.615 * H, w(.81)))),
         ('creme', draai(12, (.61 * H, d * .5), (.7 * H, d * .5), (.701 * H, d * .57), (.73 * H, d * .57), (.731 * H, d * .5), (.87 * H, d * .5), (.871 * H, d * .42), (.9 * H, d * .42))),
         ('creme', stapel((.9 * H, [(x * q, y * q) for x, y in K]), (.97 * H, [(x * q, y * q) for x, y in K]), (H, [(x * q * .75 + .15, y * q * .7) for x, y in K])))]
    return s, s
def vierkant():
    H, w = 13.4, 4.6; h = w / 2; b = .46 * H; v = schuin(w, .6); z = b + .45 + .08 * H; top = H - z
    s = [('donkerglas', stapel((1.2, v), (b, v), (b + .45, [(x * .8, y * .8) for x, y in v]))), ('creme', draai(12, (b + .44, w * .56), (z, w * .56)))]
    for i, (q, t) in enumerate(((.62, .16), (.9, .22), (1.01, .3), (.84, .2), (.52, .12))):
        r = [h * q * (1 if k % 2 else .72) * (1 + .1 * math.sin(2.3 * k + i)) for k in range(14)]; S = [(r[k] * math.cos(math.pi * k / 7 + .25 * i), r[k] * math.sin(math.pi * k / 7 + .25 * i)) for k in range(14)]
        s.append(('creme', stapel((z, S), (z + top * t, S)))); z += top * t
    E_ = [(-.45, 1.75), (.1, 1.95), (.35, 2.5), (.85, 2.3), (1.25, 2.8), (1.05, 3.4), (1.35, 3.9), (1.2, 4.6), (1.3, 5.1), (.7, 5.4), (.3, 5.15), (-.2, 5.5), (-.75, 5.2), (-1.25, 5.35), (-1.15, 4.6), (-1.4, 4.1), (-1.1, 3.5), (-1.3, 2.9), (-.8, 2.6), (-.9, 2.05)]
    return s + [('creme', rechtop(E_, -h - .4, -h + .1))], s
def rechthoek():
    H, w = 16.4, 6.7; z = round(.58 * H - .3, 2); h = (w - 2.9) / 2; v = schuin(w); t = w / 2 - .8; d = 4.4; zn = .63 * H
    inham = v[:7] + [(-h, -w / 2), (-h, -t), (h, -t), (h, -w / 2)] + v[7:]
    onder = [('glas', stapel((1.2, v), (1.5, v), (1.501, schuin(w - .5)), (2, schuin(w - .5))))]; boven = [('glas', stapel((z, v), (.58 * H, v), (zn, schuin(w - 2)))), ('glas', draai(12, (zn - .1, d - 1), (.66 * H, d - 1))),
        ('creme', stapel((.66 * H, duig(d - .1, 8, .14)), (.85 * H, duig(d - .1, 8, .14)))), ('creme', draai(16, (.85 * H - .01, d - .5), (.87 * H + .01, d - .5))), ('creme', stapel((.87 * H, duig(d, 8, .14)), (H, duig(d, 8, .14))))]
    x = -117.6 + 5 * 10; et = [(k, bij(f'blad_lv_{k}', x, -117.6 - w / 2 + .4, 2.2, 94)) for k in ('creme', 'groen')]
    return onder + [('glas', stapel((2, inham), (z, inham)))] + boven + et, onder + [('glas', stapel((2, v), (z, v)))] + boven
def kegel():
    return [('glas', bij('blad_rv_glas', 4.6, -118.4, 1.5, 94))], [('glas', bij('blad_rv_glas', 4.6, -111.5, 1.5, 94))]
# soort -> maker, plek in de breedte en in de diepte, straal van de fles
SOORT = {'slank_groen': (lambda: slank(15.7, 5.3, 'groen', 'onder'), 6.2, 7.6, 2.65), 'slank_rood': (lambda: slank(13.5, 4.6, 'rood', 'boven'), 5.7, 7.6, 2.3),
         'ton': (ton, 5.8, 7.6, 2.5), 'vierkant': (vierkant, 5.7, 7.6, 2.4), 'rechthoek': (rechthoek, 8.4, 7.8, 3.35), 'kegel': (kegel, 7.0, 7.4, 3.1)}
_F = {}
def rij(soort, breed):
    """Drie rijen flesjes achter elkaar op een dunne plaat, zoals de flessenringen. Nul: midden van de voorkant, onderkant."""
    maak, sx, sy, r = SOORT[soort]; voor, achter = _F[soort] = _F.get(soort) or maak()
    w = breed - .6; n = int((w - 2 * r - .4) / sx + 1e-6) + 1; st = (w - 2 * r - .6) / (n - 1); diep = 2 * r + 2 * sy + .6; uit = {'creme': [blokken((1, -w / 2, w / 2, 0, diep, 0, 1.4))]}
    for j in range(3):
        for i in range(n):
            for k, V in (voor if j == 0 else achter): uit.setdefault(k, []).append(V + [(i - (n - 1) / 2) * st, r + .3 + j * sy, 0])
    return {k: np.concatenate(v) for k, v in uit.items()}, 3 * n


# ---------- wand, deurtjes en kastje van een vak
def goudwerk(i):   # losse stukken goud en groen van het bestaande paneel, in de maten van het vak
    x, b = VAK[i]; g = {'goud': [], 'groen': []}
    for k in g:
        for q in losse(deel(f'wand_{k}_l{i + 1}') @ np.array([[0, 1., 0], [-1., 0, 0], [0, 0, 1.]])): g[k].append(q)
    alles = np.concatenate(g['goud'] + g['groen']).reshape(-1, 3); fr = max(g['groen'], key=lambda q: np.ptp(q[..., 0])).reshape(-1, 3)
    d = np.array([2 - fr[:, 0].min(), .8 - fr[:, 1].min(), 71.5 - fr[:, 2].min()]); return {k: [q + d for q in v] for k, v in g.items()}

def vak(i):
    """Geeft (wand, linkerdeur, rechterdeur, kastje), elk als {kleur: driehoeken}, in de maten van het vak."""
    b = VAK[i][1]; m = b / 2 - .4; p = b / 2 - 6; mid = [b / 4 + .5, b * 3 / 4 - .5]; r = b - R0; ax = [L0 + SPEEL + AS, r - SPEEL - AS]; g = goudwerk(i); h = PEN / 2
    gat = lambda x, z0, z1: (-1, x - h, x + h, AS - h, AS + h, z0, z1)
    wand = blokken((1, 0, b, 0, 8, -2.5, 80.7), (1, 0, b, -4, 0, 0, 10), (1, 0, b, -2, 0, 9.9, 16.9), (-1, 2, b - 2, 0, 2, 71.5, 79.5), (-1, 0, 4.2, 3.8, 8, -2.5, 80.7), (1, b, b + 4, 4.1, 8, -2.5, 80.7),
                   (-1, L0, r, 0, 4.1, Z0, Z1), (-1, 4.4, b - 5.4, 4.1, 8, Z0, Z1), *[gat(x, a, c) for x in ax for a, c in ((-2.5, Z0), (Z1, 71.1))])
    is_paneel = lambda q, k: abs((q[..., 0].min() + q[..., 0].max()) / 2 - mid[k]) < 2 and np.ptp(q[..., 2]) > 20
    W = {'rood': wand, 'goud': np.concatenate([q for q in g['goud'] if not any(is_paneel(q, k) for k in (0, 1))]), 'groen': np.concatenate([q for q in g['groen'] if np.ptp(q[..., 0]) > p + 5])}
    D = []
    for k in (0, 1):
        x0, x1 = (L0 + SPEEL, m - SPEEL / 2) if k == 0 else (m + SPEEL / 2, r - SPEEL); kant = .9
        a, c = (x0 + kant, x1) if k == 0 else (x0, x1 - kant); z0, z1 = Z0 + SPEEL, Z1 - SPEEL
        s = [blokken((1, a, c, 0, DIK, z0, z1), (-1, mid[k] - p / 2, mid[k] + p / 2, 0, 3.2, 19, 67), gat(ax[k], z0, 19), gat(ax[k], 67, z1))]
        f = (lambda x: x0 + x) if k == 0 else (lambda x: x1 - x)   # de scharnierkant is afgeschuind, zodat hij langs de stijl draait
        s.append(stapel(*[(z, [(f(0), .9), (f(.88), .02), (f(.95), .02), (f(.95), DIK), (f(.6), DIK), (f(0), DIK - .5)]) for z in (z0, z1)]))
        if k == 0: s.append(blokken((1, m - 1, m + .9, -.8, .01, z0, z1)))   # slaglijst: valt over de naad tussen de deurtjes
        D.append({'rood': np.concatenate(s), **{q: np.concatenate([v for v in g[q] if is_paneel(v, k)]) for q in ('goud', 'groen')}})
    u0, u1, y1 = 4.4, b - 5.4, KA + KB
    K = {'rood': blokken((1, u0 - KB, u1 + KB, KV, y1, 0, KTOP + 1), (-1, u0, u1, KV, KA, Z0, KTOP), (-1, u0, u1, KV, y1, 0, VLOER[0] - 1), *[(1, u0, u1, KV + .8, KA, z - 1, z) for z in VLOER[1:]])}
    return W, D[0], D[1], K, ax

def hoeken():
    """Grootste vrije draaihoek van elk deurtje: het gouden en rode zuiltje ervoor mag niet geraakt worden."""
    uit = []
    Z = np.concatenate([deel(f'zuil_{k}_v{n}').reshape(-1, 3) for k in ('rood', 'goud') for n in (1, 2, 3, 4)] + [deel(f'leeuw_v{n}').reshape(-1, 3) for n in (1, 2, 3, 4)])
    for i in range(3):
        W, L, R, K, ax = vak(i)
        for k, D in enumerate((L, R)):
            V = np.concatenate(list(D.values())).reshape(-1, 3); q = Z[(Z[:, 2] > ZW + V[:, 2].min() - .5) & (Z[:, 2] < ZW + V[:, 2].max() + .5)] - [VAK[i][0], YW, 0]
            t = -1 if k == 0 else 1; dx, dy = q[:, 0] - ax[k], q[:, 1] - AS; lo, hi = V.min(0), V.max(0); best = 0
            for a in range(5, 111):
                c, s = math.cos(math.radians(a)), math.sin(math.radians(a)) * t; u = dx * c + dy * s + ax[k]; v = -dx * s + dy * c + AS   # zuiltje terugdraaien naar de dichte stand van de deur
                if ((u > lo[0] - .8) & (u < hi[0] + .8) & (v > lo[1] - .8) & (v < hi[1] + .8)).any(): break
                best = a
            uit.append((i + 1, 'lr'[k], best))
    return uit


# ---------- alles op zijn plek: (naam, sleutel, kleur, driehoeken in de maten van het deel, verschuiving)
def alles():
    uit = []
    for i, (x, b) in enumerate(VAK):
        W, L, R, K, ax = vak(i); o = np.array([x, YW, ZW]); soort = 'midden' if i == 1 else 'zij'; v = f'v{i + 1}'
        uit += [(f'wand_{k}_{v}', f'kastwand_{k}{i}', k, V, o) for k, V in W.items()]
        for kant, D in (('l', L), ('r', R)): uit += [(f'deur_{k}_{v}_{kant}', f'deurtje_{soort}_{kant}_{k}', k, V, o) for k, V in D.items()]
        uit.append((f'kastje_rood_{v}', f'kastje_{soort}', 'rood', K['rood'], o))
        for j, s in enumerate(RIJEN[i]):
            F, n = rij(s, b - 9.8); uit += [(f'kastfles_{s}_{k}_{v}_{j + 1}', f'flessenrij_{s}_{k}', k, V, o + [(b - 1) / 2, min(KV + 1.4, KA - .3 - F['creme'][..., 1].max()), VLOER[j]]) for k, V in F.items()]
    return uit

def normalen(V):
    """Hoekpunten met normalen; bij een knik van meer dan 40 graden blijft de rand scherp."""
    v, F = las(V, 1e-3); n = np.cross(v[F[:, 1]] - v[F[:, 0]], v[F[:, 2]] - v[F[:, 0]]); l = np.linalg.norm(n, axis=1); ok = l > 1e-9; F, n, l = F[ok], n[ok], l[ok]; u = n / l[:, None]
    h = F.ravel(); f = np.repeat(np.arange(len(F)), 3); o = np.argsort(h, kind='stable'); st = np.flatnonzero(np.r_[True, np.diff(h[o]) > 0]); en = np.r_[st[1:], len(h)]; N = np.zeros((len(h), 3))
    for a, b in zip(st, en): ix = o[a:b]; N[ix] = ((u[f[ix]] @ u[f[ix]].T) > .766) @ n[f[ix]]
    N /= np.linalg.norm(N, axis=1)[:, None]; q = np.round(N * 127).astype(np.int64); _, i, j = np.unique(np.c_[h, q], axis=0, return_index=True, return_inverse=True); return v[h[i]], q[i], j.ravel().reshape(-1, 3)

def site():
    b = open(GLB, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20 + n]); B = b[28 + n:]
    oud = lambda q: q.startswith(('deur_', 'kastje_', 'kastfles_')) or (q.startswith('wand_') and q.split('_')[-1][0] == 'v')
    knopen = [k for k in g['nodes'][1:] if not oud(k['name'])]
    # alleen bewaren wat nog gebruikt wordt
    ms = sorted({k['mesh'] for k in knopen}); acc, bv, meshes, bin_ = [], [], [], bytearray(); stof = g['materials']
    def stuk(a, doel, stap=0):
        while len(bin_) % 4: bin_.append(0)
        bv.append({'buffer': 0, 'byteOffset': len(bin_), 'byteLength': len(a), 'target': doel, **({'byteStride': stap} if stap else {})}); bin_.extend(a); return len(bv) - 1
    kaart = {}; al = {}
    for m in ms:
        p = g['meshes'][m]['primitives'][0]; nw = {}
        for i in (p['attributes']['POSITION'], p['attributes']['NORMAL'], p['indices']):
            if i not in al: a = g['accessors'][i]; q = g['bufferViews'][a['bufferView']]; w = stuk(B[q['byteOffset']:q['byteOffset'] + q['byteLength']], q['target'], q.get('byteStride', 0)); acc.append({**a, 'bufferView': w}); al[i] = len(acc) - 1
        kaart[m] = len(meshes); meshes.append({'primitives': [{'attributes': {'POSITION': al[p['attributes']['POSITION']], 'NORMAL': al[p['attributes']['NORMAL']]}, 'indices': al[p['indices']], 'material': p['material']}]})
    for k in knopen: k['mesh'] = kaart[k['mesh']]
    van = lambda r: next(g['meshes'][k['mesh']]['primitives'][0]['material'] for k in g['nodes'][1:] if k['name'].startswith(r))   # zelfde verf als de rest van de fontein
    mat = {'rood': van('wand_rood_l1'), 'goud': van('wand_goud_l1'), 'groen': van('wand_groen_l1'), 'creme': van('ring_a_onder_creme'), 'krans': van('ring_a_onder_creme'), 'glas': van('blad_lv_glas'), 'donkerglas': van('ring_b_onder_glas')}
    vorm = {}; dr = [0, 0]; delen = alles()
    # het etiketwerk is even licht als de fles: samen een vorm, dus minder te tekenen
    krans = {d[0].replace('_krans_', '_creme_'): d[3] for d in delen if '_krans_' in d[0]}
    for naam, sleutel, kl, V, o in delen:
        if '_krans_' in naam: continue
        if sleutel not in vorm:
            if naam in krans: V = np.concatenate([V, krans[naam]])
            P, N, F = normalen(V); m = np.abs(P).max(); pq = np.zeros((len(P), 4), '<i2'); pq[:, :3] = np.round(P / m * 32767); nq = np.zeros((len(P), 4), 'i1'); nq[:, :3] = N; t = '<u2' if len(P) < 65535 else '<u4'; a = len(acc)
            acc += [{'bufferView': stuk(pq.tobytes(), 34962, 8), 'componentType': 5122, 'normalized': True, 'count': len(P), 'type': 'VEC3', 'min': pq[:, :3].min(0).tolist(), 'max': pq[:, :3].max(0).tolist()},
                    {'bufferView': stuk(nq.tobytes(), 34962, 4), 'componentType': 5120, 'normalized': True, 'count': len(P), 'type': 'VEC3'}, {'bufferView': stuk(F.astype(t).tobytes(), 34963), 'componentType': 5123 if t == '<u2' else 5125, 'count': int(F.size), 'type': 'SCALAR'}]
            vorm[sleutel] = (len(meshes), float(m), len(F)); meshes.append({'primitives': [{'attributes': {'POSITION': a, 'NORMAL': a + 1}, 'indices': a + 2, 'material': mat[kl]}]}); dr[0] += len(F)
        me, m, nf = vorm[sleutel]; dr[1] += nf; knopen.append({'name': naam, 'mesh': me, 'matrix': [m, 0, 0, 0, 0, m, 0, 0, 0, 0, m, 0, *[round(float(q), 4) for q in o], 1]})
    g.update(nodes=[{**g['nodes'][0], 'children': list(range(1, len(knopen) + 1))}] + knopen, meshes=meshes, accessors=acc, bufferViews=bv, buffers=[{'byteLength': len(bin_)}])
    while len(bin_) % 4: bin_.append(0)
    g['buffers'][0]['byteLength'] = len(bin_); j = json.dumps(g, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    open(GLB, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(bin_)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(bin_), b'BIN\0') + bytes(bin_))
    print(f'{len(knopen)} onderdelen; kastjes: {len(vorm)} vormen, {dr[0]} driehoeken opgeslagen, {dr[1]} getekend; {(28 + len(j) + len(bin_)) / 1e6:.1f} MB')

def printen():
    P = json.load(open(LIJST)); rgb = lambda h: [int(h[i:i + 2], 16) for i in (1, 3, 5)]; nieuw, klaar = [], {}
    for naam, sleutel, kl, V, o in alles():
        R = np.eye(3) if naam.startswith('kastfles') else RUG   # wanden, deurtjes en kastjes liggen op hun rug, dan zijn er geen steunen nodig
        if sleutel not in klaar:
            Q = V @ R.T; q = Q.reshape(-1, 3); klaar[sleutel] = -np.array([*((q.min(0) + q.max(0)) / 2)[:2], q[:, 2].min()]); schrijf(os.path.join(STL, sleutel + '.stl'), Q + klaar[sleutel])
        nieuw.append(dict(name=naam, key=sleutel, kleur=rgb(KLEUR[kl]), m=np.c_[R.T, o - R.T @ klaar[sleutel]].round(6).tolist()))
    P = [p for p in P if not p['name'].startswith(('deur_', 'kastje_', 'kastfles_', 'wand_rood_v', 'wand_goud_v', 'wand_groen_v'))]
    letters = [p for p in P if p['name'].startswith('opschrift_v')]; P = [p for p in P if p not in letters]
    i = next((k for k, p in enumerate(P) if p['name'].startswith('wand_vlak')), len(P))   # de linkerwand op de oude plek van de voorwand: zo houden de werkbladen hun nummer
    li = [p for p in P if p['name'].startswith(('wand_', 'opschrift_')) and '_l' in p['name'][-3:] and 'vlak' not in p['name']]; rest = [p for p in P if p not in li]; i = next(k for k, p in enumerate(rest) if p['name'].startswith('wand_vlak'))
    P = rest[:i] + li + rest[i:] + sorted(letters + [p for p in nieuw if p['name'].startswith('wand_')], key=lambda p: (p['name'][-1], p['name'].startswith('opschrift'))) + [p for p in nieuw if not p['name'].startswith('wand_')]
    json.dump(P, open(LIJST, 'w'), indent=0); print(len(klaar), 'nieuwe STL-bestanden,', len(P), 'geplaatste onderdelen')

if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else ''
    if w == 'meten': [print(f'vak {i}, deur {k}: {h} graden') for i, k, h in hoeken()]; print({s: rij(s, 57.6 if s not in ('rechthoek', 'kegel') else 73.1)[1] for s in SOORT})
    elif w == 'site': site()
    elif w == 'print': printen()
    else: print(__doc__)
