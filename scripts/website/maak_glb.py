"""Maakt een licht GLB-bestand voor de website uit de geëxporteerde vormen van het 3D-model.

Gebruik: python scripts/website/maak_glb.py model.json site/fontein.glb [celmaat in mm]

model.json is de export van het ontwerp: vormen (driehoeken in mm) en hun plek en kleur.
Hoekpunten binnen dezelfde kleine cel worden samengevoegd. Gelijke onderdelen worden maar
één keer opgeslagen. De maten gaan van print (1:12, mm) naar ware grootte (meter), y omhoog.
"""
import base64, json, re, struct, sys
import numpy as np

FIJN = 0.12  # celmaat voor de flesjes, anders vervagen de etiketten
SCHAAL = 12 / 1000  # print in mm naar ware grootte in m

def lees(s, t):
    return np.frombuffer(base64.b64decode(s), t)

def licht(p, n, f, cel):
    """Vereenvoudig door hoekpunten per cel samen te voegen, met behoud van scherpe randen."""
    k = np.round(p / cel).astype(np.int64)
    _, ci = np.unique(k, axis=0, return_inverse=True)
    ci = ci.ravel()
    aantal = np.bincount(ci)
    midden = np.stack([np.bincount(ci, p[:, i]) / aantal for i in range(3)], 1)
    q = np.round(n * 1.4).astype(np.int64)
    _, vi = np.unique(np.column_stack([ci, q]), axis=0, return_inverse=True)
    vi = vi.ravel()
    eerste = np.zeros(vi.max() + 1, np.int64)
    eerste[vi] = ci
    nn = np.stack([np.bincount(vi, n[:, i]) for i in range(3)], 1)
    nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
    g, c = vi[f], ci[f]
    goed = (c[:, 0] != c[:, 1]) & (c[:, 1] != c[:, 2]) & (c[:, 0] != c[:, 2])
    g = g[goed]
    _, uniek = np.unique(np.sort(c[goed], 1), axis=0, return_index=True)
    g = g[np.sort(uniek)]
    gebruikt, g = np.unique(g, return_inverse=True)
    return midden[eerste[gebruikt]], nn[gebruikt], g.reshape(-1, 3)

def main(bron, doel, cel=0.22):
    d = json.load(open(bron, encoding='utf-8'))
    kleuren, stof, mesh, knopen = {}, [], {}, []
    meshes, acc, views, bin_ = [], [], [], bytearray()

    def stuk(a, doelsoort):
        while len(bin_) % 4: bin_.append(0)
        views.append({'buffer': 0, 'byteOffset': len(bin_), 'byteLength': a.nbytes, 'target': doelsoort})
        bin_.extend(a.tobytes())
        return len(views) - 1

    voor = na = 0
    vormen = {}
    for b in d['bodies']:
        naam = b['id'].split('#')[-1]
        if b['shape'] not in vormen:
            s = d['shapes'][b['shape']]
            p = lees(s['positions'], '<f4').reshape(-1, 3).astype(float)
            n = lees(s['normals'], '<f4').reshape(-1, 3).astype(float)
            f = lees(s['indices'], '<u4').reshape(-1, 3).astype(np.int64)
            voor += len(f)
            p, n, f = licht(p, n, f, FIJN if re.match(r'(ring|blad)_', naam) else cel)
            na += len(f)
            m = np.abs(p).max()
            pq = np.zeros((len(p), 4), '<i2'); pq[:, :3] = np.round(p / m * 32767)
            nq = np.zeros((len(p), 4), 'i1'); nq[:, :3] = np.round(n * 127)
            v1, v2 = stuk(pq, 34962), stuk(nq, 34962)
            views[v1]['byteStride'], views[v2]['byteStride'] = 8, 4
            t = '<u2' if len(p) < 65535 else '<u4'
            v3 = stuk(f.astype(t).ravel(), 34963)
            a0 = len(acc)
            acc.extend([
                {'bufferView': v1, 'componentType': 5122, 'normalized': True, 'count': len(p), 'type': 'VEC3',
                 'min': pq[:, :3].min(0).tolist(), 'max': pq[:, :3].max(0).tolist()},
                {'bufferView': v2, 'componentType': 5120, 'normalized': True, 'count': len(p), 'type': 'VEC3'},
                {'bufferView': v3, 'componentType': 5123 if t == '<u2' else 5125, 'count': f.size, 'type': 'SCALAR'}])
            vormen[b['shape']] = (a0, m)
        a0, m = vormen[b['shape']]
        k = b['color']
        if k not in kleuren:
            kleuren[k] = len(stof)
            lin = [round((int(k[i:i+2], 16) / 255) ** 2.2, 4) for i in (1, 3, 5)]
            goud = k in ('#d2a63c', '#c9a24a', '#b9923f')
            zink = k == '#8f979b'
            glas = 'glas' in naam
            stof.append({'name': 'glas' if glas else 'goud' if goud else 'zink' if zink else k, 'pbrMetallicRoughness': {
                'baseColorFactor': lin + [0.72 if glas else 1], 'metallicFactor': 0.55 if goud else 0.4 if zink else 0,
                'roughnessFactor': 0.38 if goud else 0.45 if zink else 0.2 if glas else 0.7},
                **({'alphaMode': 'BLEND'} if glas else {})})
        sleutel = (b['shape'], k)
        if sleutel not in mesh:
            mesh[sleutel] = len(meshes)
            meshes.append({'primitives': [{'attributes': {'POSITION': a0, 'NORMAL': a0 + 1}, 'indices': a0 + 2, 'material': kleuren[k]}]})
        M = np.array(b['matrix'], float).reshape(4, 4)
        if abs(M[3, :3]).max() < 1e-9 and abs(M[:3, 3]).max() > 0: M = M.T   # rijen naar kolommen
        M = M.T if abs(M[:3, 3]).max() == 0 else M
        knopen.append({'name': naam, 'mesh': mesh[sleutel], 'matrix': (M @ np.diag([m, m, m, 1])).T.ravel().round(6).tolist()})
    s = SCHAAL
    wortel = {'name': 'fontein', 'children': list(range(1, len(knopen) + 1)),
              'matrix': [s, 0, 0, 0, 0, 0, -s, 0, 0, s, 0, 0, 0, 0, 0, 1]}
    g = {'asset': {'version': '2.0', 'generator': 'scripts/website/maak_glb.py'}, 'scene': 0, 'scenes': [{'nodes': [0]}],
         'extensionsUsed': ['KHR_mesh_quantization'], 'extensionsRequired': ['KHR_mesh_quantization'],
         'nodes': [wortel] + knopen, 'meshes': meshes, 'materials': stof, 'accessors': acc,
         'bufferViews': views, 'buffers': [{'byteLength': len(bin_)}]}
    j = json.dumps(g, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    while len(bin_) % 4: bin_.append(0)
    with open(doel, 'wb') as o:
        o.write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(bin_)))
        o.write(struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(bin_), b'BIN\0') + bin_)
    print(f'{len(knopen)} onderdelen, {len(vormen)} vormen, {voor} naar {na} driehoeken, {(28+len(j)+len(bin_))/1e6:.1f} MB')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], *map(float, sys.argv[3:4]))
