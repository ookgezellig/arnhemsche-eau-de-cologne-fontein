"""Maakt van elke figuur in de zaal een printbestand: 3MF met kleuren en STL zonder kleuren.

De figuren in site/bezoekers.js bestaan uit losse vellen die door elkaar steken. Een printprogramma heeft een dichte vorm nodig.
Daarom wordt elke figuur eerst omgezet in blokjes van 0,32 mm: alles waar je van buiten niet bij kunt, is massief.
Van die blokjes komt weer een glad oppervlak. Elke kleur wordt een eigen dicht deel, en de delen sluiten op elkaar aan.
Dunne delen worden aan alle kanten iets dikker, zodat een printer ze aankan. Wie op kleine voeten staat, krijgt een voetplaatje.

    pip install numpy scipy scikit-image trimesh manifold3d fast-simplification
    python scripts/figuren_printen.py            alle figuren, of noem er een of meer

Schaal: dezelfde als de fontein, 1:12,8. Er is nog geen figuur geprint.
"""
import json, pathlib, subprocess, sys, tempfile, zipfile
import numpy as np, trimesh, manifold3d as m3, fast_simplification
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
W = pathlib.Path(__file__).resolve().parents[1]; UIT = W / '3d-modellen/figuren'
SCHAAL, VOX, DIKKER, KLEUREN = 1000 / 12.8, .32, .28, 8
VOET = np.array([59, 47, 42])
JS = '''
import { maakBezoekers } from '%s'; import { writeFileSync } from 'fs';
const uit = {}; for (const b of maakBezoekers()) { if (b.galerij || b.trap) continue; const v = b.maak(); for (const f of v.figuren) { if (uit[f.wie]) continue; // elke figuur één keer, in de houding op de vloer
  const m = new Map(), P = [], K = [], I = [], c = Math.cos(f.hoek), s = Math.sin(f.hoek); for (let i = f.van; i < f.van + f.n; i++) { const q = v.I[i]; if (!m.has(q)) { m.set(q, P.length / 3); const x = v.P[q * 6] - f.x, z = v.P[q * 6 + 2] - f.z; P.push(x * c - z * s, v.P[q * 6 + 1], x * s + z * c); K.push(...v.K.slice(q * 3, q * 3 + 3)) } I.push(m.get(q)) } uit[f.wie] = { P, K, I } } }
writeFileSync(process.argv[2], JSON.stringify(uit));
'''
def lees():
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d); (d / 'a.mjs').write_text(JS % (W / 'site/bezoekers.js').as_uri(), 'utf-8'); subprocess.run(['node', d / 'a.mjs', d / 'u.json'], check=True); return json.loads((d / 'u.json').read_text())

def monsters(P, K, I, stap=.2):
    """Punten op alle driehoeken, dicht genoeg om geen blokje over te slaan."""
    A, B, C = P[I[:, 0]], P[I[:, 1]], P[I[:, 2]]; n = np.ceil(np.maximum.reduce([np.linalg.norm(x, axis=1) for x in (A - B, B - C, C - A)]) / stap).astype(int).clip(1, 400); uit, kl = [], []
    for k in np.unique(n):
        w = n == k; i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1), indexing='ij'); g = i + j <= k; u, v = (i[g] / k)[None, :, None], (j[g] / k)[None, :, None]
        uit.append((A[w][:, None] * (1 - u - v) + B[w][:, None] * u + C[w][:, None] * v).reshape(-1, 3)); kl.append(np.repeat(K[I[w, 0]], g.sum()))
    return np.concatenate(uit), np.concatenate(kl)

def kleurlijst(K):
    """Voeg gelijkende kleuren samen tot er hooguit KLEUREN over zijn; de kleur met de meeste punten blijft."""
    k, inv, n = np.unique(np.round(K / 6).astype(int) * 6, axis=0, return_inverse=True, return_counts=True); inv = inv.ravel(); naar = np.arange(len(k)); n = n.astype(float); L = k.astype(float); aan = np.ones(len(k), bool)
    while True:
        i = np.flatnonzero(aan); D = np.linalg.norm((L[i][:, None] - L[i][None]) * [.6, 1.1, .5], axis=2) + np.eye(len(i)) * 1e9; a, b = np.unravel_index(D.argmin(), D.shape)
        if len(i) <= KLEUREN and D.min() > 14: break
        a, b = i[a], i[b]; a, b = (a, b) if n[a] >= n[b] else (b, a); naar[naar == b] = a; n[a] += n[b]; aan[b] = False
    i = np.flatnonzero(aan); return L[i].clip(0, 255).astype(int), np.searchsorted(i, naar[inv])

def dicht(veld, o, aantal):
    """Gladde, dichte vorm waar het veld boven nul is."""
    v, f, _, _ = marching_cubes(veld, 0); t = trimesh.Trimesh(v * VOX + o, f[:, ::-1]); t.merge_vertices()
    if t.volume < 0: t.invert()
    m = m3.Manifold(m3.Mesh(t.vertices.astype(np.float32), t.faces.astype(np.uint32)))
    if m.status() != m3.Error.NoError: raise SystemExit(f'geen dichte vorm: {m.status()}')
    for agg in (5, 4, 3): # minder driehoeken, zolang de vorm dicht blijft
        if len(t.faces) <= aantal: break
        v, f = fast_simplification.simplify(t.vertices.astype(np.float32), t.faces.astype(np.int32), target_count=int(aantal), agg=agg); k = m3.Manifold(m3.Mesh(v.astype(np.float32), f.astype(np.uint32)))
        if k.status() == m3.Error.NoError and abs(k.volume() / m.volume() - 1) < .02: return v, f, k.volume()
    return t.vertices, t.faces, m.volume()

def figuur(naam, d):
    P = np.array(d['P']).reshape(-1, 3)[:, [0, 2, 1]] * [1, -1, 1] * SCHAAL; K = np.array(d['K']).reshape(-1, 3) ** (1 / 2.2) * 255; I = np.array(d['I']).reshape(-1, 3)
    P[:, 2] -= P[:, 2].min(); lijst, kl = kleurlijst(K); p, k = monsters(P, kl, I)
    # het vloeroppervlak onder de figuur: is dat klein, dan komt er een voetplaatje onder
    laag = p[p[:, 2] < 1.2]; vlak = len(np.unique((laag[:, :2] / 1).round().astype(int), axis=0)); voet = vlak < 420 or naam == 'kinderwagen'
    if voet:
        lo, hi = laag[:, :2].min(0), laag[:, :2].max(0); m, r = (lo + hi) / 2, (hi - lo) / 2 + 4; r = np.maximum(r, [11, 11]); H = 2.
        q = np.stack(np.meshgrid(*[np.arange(-a, a, .25) for a in r], indexing='ij'), -1).reshape(-1, 2); q = q[((np.abs(q) / r) ** 4).sum(1) < 1]; k = np.concatenate([k, np.full(len(q) * 9, len(lijst))]); p = np.concatenate([p + [0, 0, H - .3], *[np.c_[q + m, np.full(len(q), z)] for z in np.linspace(0, H, 9)]]); lijst = np.vstack([lijst, VOET])
    o = p.min(0) - 4 * VOX; o[2] = -4 * VOX; n = np.ceil((p.max(0) - o) / VOX).astype(int) + 5; schil = np.zeros(n, bool); schil[tuple(((p - o) / VOX).round().astype(int).T)] = True
    vol = schil.copy(); vloer = round(-o[2] / VOX); vol[:, :, :vloer + 1] = nd.binary_fill_holes(schil[:, :, vloer:vloer + 2].any(2))[:, :, None]; buiten, _ = nd.label(~vol); vol = buiten != buiten[0, 0, -1] # alles waar je van buiten niet bij kunt
    vol[:, :, :vloer] = False; l, a = nd.label(vol, np.ones((3, 3, 3)))
    for r in (2, 3, 4, 6): # sluit een smalle kier tussen twee grote delen, bijvoorbeeld bij de kraag
        g = nd.sum(vol, l, range(1, a + 1)) * VOX ** 3; groot = [i + 1 for i in np.flatnonzero(g > 8)]
        if len(groot) < 2: break
        naar = sum((nd.distance_transform_edt(l != i) <= r).astype(np.int8) for i in groot) > 1; print(f'   {naam}: kier gedicht tussen {len(groot)} delen, {naar.sum() * VOX ** 3:.0f} mm3'); vol |= naar; vol[:, :, :vloer] = False; l, a = nd.label(vol, np.ones((3, 3, 3)))
    if a > 1: g = nd.sum(vol, l, range(1, a + 1)); vol = l == 1 + g.argmax(); print(f'   {naam}: {a - 1} losse deeltjes weg, samen {(g.sum() - g.max()) * VOX ** 3:.1f} mm3')
    # afstand tot het oppervlak: binnen boven nul, buiten eronder, en overal DIKKER erbij
    grof = (nd.distance_transform_edt(vol) - nd.distance_transform_edt(~vol)) * VOX; rand = np.argwhere(np.abs(grof) < 3 * VOX); s = grof.astype(float); af = cKDTree(p).query(rand * VOX + o, workers=-1)[0]; r3 = tuple(rand.T); s[r3] = np.where(vol[r3] & ~schil[r3], af, -af) + DIKKER; s = nd.gaussian_filter(s, .5); s[:, :, :vloer] = -VOX; s[:, :, vloer] = np.minimum(s[:, :, vloer], .3)
    v, f, inhoud = dicht(s, o, 80000); punt = np.argwhere(s > -1.2 * VOX); q = punt * VOX + o; zicht = nd.map_coordinates(s, ((p - o) / VOX).T, order=1) < .75; D = np.full((len(lijst), len(punt)), 1e3)
    for i in range(len(lijst)):
        w = zicht & (k == i)
        if w.sum() > 60: u = np.unique((p[w] / .2).round().astype(np.int32), axis=0) * .2; D[i] = np.minimum(cKDTree(u).query(q, workers=-1, distance_upper_bound=12)[0], 500 + i)
    delen = []; V = np.full((len(lijst), *n), 1e3, np.float32)
    for i in range(len(lijst)): V[(i, *punt.T)] = D[i]
    for i in range(len(lijst)): V[i] = nd.gaussian_filter(V[i], .6)
    for i in range(len(lijst)):
        if D[i].min() > 400: continue
        veld = np.minimum(s, (np.delete(V, i, 0).min(0) - V[i]) / 2)
        if (veld > 0).sum() * VOX ** 3 < 1.5: continue
        delen.append((lijst[i], *dicht(veld, o, max(2000, 110000 * (veld > 0).sum() / (s > 0).sum()))))
    lo, hi = v.min(0), v.max(0); mid = np.array([*(lo + hi)[:2] / 2, lo[2]]); (UIT / 'stl').mkdir(parents=True, exist_ok=True); (UIT / '3mf').mkdir(exist_ok=True)
    trimesh.Trimesh(v - mid, f).export(UIT / 'stl' / f'{naam}.stl'); hx = ['#%02X%02X%02X' % tuple(c) for c, *_ in delen]
    r = ['<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><metadata name="Title">' + naam + '</metadata><resources><basematerials id="1">' + ''.join(f'<base name="{h}" displaycolor="{h}FF"/>' for h in hx) + '</basematerials>']
    for i, (c, a, b, _) in enumerate(delen): r.append(f'<object id="{i + 2}" name="{naam} ({hx[i]})" type="model" pid="1" pindex="{i}"><mesh><vertices>' + ''.join('<vertex x="%.3f" y="%.3f" z="%.3f"/>' % tuple(x) for x in a - mid) + '</vertices><triangles>' + ''.join('<triangle v1="%d" v2="%d" v3="%d"/>' % tuple(x) for x in b) + '</triangles></mesh></object>')
    t = len(delen) + 2; r.append(f'<object id="{t}" name="{naam}" type="model"><components>' + ''.join(f'<component objectid="{i + 2}"/>' for i in range(len(delen))) + f'</components></object></resources><build><item objectid="{t}" transform="1 0 0 0 1 0 0 0 1 125 125 0"/></build></model>')
    with zipfile.ZipFile(UIT / '3mf' / f'{naam}.3mf', 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr('[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels', '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>'); z.writestr('3D/3dmodel.model', ''.join(r))
    som = sum(x[3] for x in delen); print(f'{naam}: {(hi - lo).round(1)} mm, {inhoud / 1000:.1f} cm3, delen samen {som / inhoud:.3f}, {len(f)} driehoeken, {len(hx)} kleuren, voet {voet}', flush=True)
    return dict(maat_mm=[round(float(x), 1) for x in hi - lo], kleuren=hx, voetplaat=bool(voet))

if __name__ == '__main__':
    D = lees(); f = UIT / 'figuren.json'; R = json.loads(f.read_text('utf-8')) if f.exists() else {}
    N = sys.argv[1:] or list(D)
    for n in N: R[n] = figuur(n, D[n])
    UIT.mkdir(exist_ok=True); f.write_text(json.dumps({n: R[n] for n in D if n in R}, indent=1) + '\n', 'utf-8', newline='\n')
