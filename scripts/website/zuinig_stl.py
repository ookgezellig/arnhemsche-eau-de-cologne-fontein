"""Maakt de STL's die uit één geheel bestaan kleiner, zonder dat je het aan de print ziet.

    python scripts/website/zuinig_stl.py

Driehoekjes die minder dan 0,02 mm verschil maken, worden samengevoegd. Een laag is bij het printen 0,1 mm of dikker.
Een bestand blijft zoals het was als het daarna niet dicht is, een andere maat heeft of er weinig mee wint.
Draai hierna maak_printbestanden.py en maak_pakketten.py.
"""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import manifold3d as m3, numpy as np
MAP = Path(__file__).resolve().parents[2] / '3d-modellen/printen/stl-een-geheel'; T = np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
def lees(f):
    d = f.read_bytes(); v, i = np.unique(np.frombuffer(d, T, int.from_bytes(d[80:84], 'little'), 84)['v'].reshape(-1, 3), axis=0, return_inverse=True); return m3.Manifold(m3.Mesh(v, i.reshape(-1, 3).astype(np.uint32)))
def zuinig(f):
    M = lees(f); oud = f.stat().st_size
    if not M.num_tri(): return f.name, oud, oud, 'niet dicht, blijft zoals het was'
    S = M.simplify(.02); q = S.to_mesh(); v = q.vert_properties[:, :3][q.tri_verts]
    if S.num_tri() > .9 * M.num_tri(): return f.name, oud, oud, 'weinig te winnen'
    n = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); A = np.zeros(len(v), T); A['n'], A['v'] = n, v
    nieuw = f.with_suffix('.nieuw'); nieuw.write_bytes(b'\0' * 80 + len(v).to_bytes(4, 'little') + A.tobytes()); N = lees(nieuw)
    maat = max(abs(a - b) for a, b in zip(M.bounding_box(), N.bounding_box())) if N.num_tri() else 9; inhoud = abs(N.volume() / M.volume() - 1) if N.num_tri() else 9
    if maat > .03 or inhoud > .002: nieuw.unlink(); return f.name, oud, oud, f'afgekeurd: maat {maat:.3f} mm, inhoud {inhoud:.4f}'
    nieuw.replace(f); return f.name, oud, f.stat().st_size, f'maat {maat:.3f} mm, inhoud {inhoud:.5f}'
if __name__ == '__main__':
    with ThreadPoolExecutor(4) as ex: R = list(ex.map(zuinig, sorted(MAP.glob('*.stl'))))
    for r in R: print(r[0], f'{r[1] / 1e6:.1f} -> {r[2] / 1e6:.1f} MB', r[3])
    print(f'samen {sum(r[1] for r in R) / 1e6:.0f} -> {sum(r[2] for r in R) / 1e6:.0f} MB')
