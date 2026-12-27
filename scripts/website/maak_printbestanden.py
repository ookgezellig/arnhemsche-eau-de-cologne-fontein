"""Schrijft site/printbestanden.js: welk printbestand bij welk onderdeel of figuur hoort, met maat, aantal en kleuren.

Maakt ook een STL van elk onderdeel dat uit meer kleuren bestaat. In een STL passen geen kleuren, dus daar zijn de delen
tot één geheel samengevoegd: 3d-modellen/printen/stl-een-geheel/.

    pip install numpy manifold3d trimesh
    python scripts/website/maak_printbestanden.py
"""
import json, pathlib, re, zipfile
import numpy as np, trimesh, manifold3d as m3
W = pathlib.Path(__file__).resolve().parents[2]; P = W / '3d-modellen/printen'; HEEL = P / 'stl-een-geheel'; HEEL.mkdir(exist_ok=True)
lijst = {p['naam']: p for p in json.loads((P / 'printstukken.json').read_text('utf-8'))}; B = {}
def delen(t):
    for v, f in re.findall(r'<mesh><vertices>(.*?)</vertices><triangles>(.*?)</triangles>', t, re.S): yield np.array(re.findall(r'x="([^"]+)" y="([^"]+)" z="([^"]+)"', v), np.float32), np.array(re.findall(r'v1="(\d+)" v2="(\d+)" v3="(\d+)"', f), np.uint32)
for n, p in lijst.items():
    mf = P / '3mf' / f"{n}_{p['aantal']}x.3mf"; t = zipfile.ZipFile(mf).read('3D/3dmodel.model').decode(); L = list(delen(t)); kl = re.findall(r'displaycolor="(#\w{6})', t); stl = P / 'stl' / f'{n}.stl'
    if len(L) > 1 or not stl.exists():
        stl = HEEL / f'{n}.stl'
        if not stl.exists():
            M = [m3.Manifold(m3.Mesh(v, f)) for v, f in L]; ok = [m for m in M if m.status() == m3.Error.NoError]
            if len(ok) == len(M): u = m3.Manifold.batch_boolean(M, m3.OpType.Add); g = u.to_mesh(); v, f = np.array(g.vert_properties)[:, :3], np.array(g.tri_verts); hoe = f'dicht, {len(u.decompose())} stuk(ken)'
            else: v = np.concatenate([a for a, _ in L]); o = np.cumsum([0] + [len(a) for a, _ in L]); f = np.concatenate([b + o[i] for i, (_, b) in enumerate(L)]); hoe = f'{len(M) - len(ok)} delen niet dicht, alleen bij elkaar gezet'
            trimesh.Trimesh(v, f, process=False).export(stl); print(f'{n}: {len(L)} delen, {hoe}, {stl.stat().st_size / 1e6:.1f} MB', flush=True)
    B[n] = dict(mf=mf.relative_to(W).as_posix(), stl=stl.relative_to(W).as_posix(), aantal=p['aantal'], maat=p['maat_mm'], kleuren=kl)
F = json.loads((W / '3d-modellen/figuren/figuren.json').read_text('utf-8')) if (W / '3d-modellen/figuren/figuren.json').exists() else {}
FIG = {n: dict(mf=f'3d-modellen/figuren/3mf/{n}.3mf', stl=f'3d-modellen/figuren/stl/{n}.stl', aantal=1, maat=f['maat_mm'], kleuren=f['kleuren']) for n, f in F.items()}
# de namen in het 3D-model op de site, en het printstuk dat erbij hoort
REGELS = [(r'^nop', ['nopje']), (r'^leeuwenkop|^reservoir', ['reservoir']), (r'^wapen_(nl|keulen|vs)', ['wapen_$1']), (r'^drakenkop', ['drakenkop']), (r'^schaal', ['leeuwenschaal']), (r'^ridder_1', ['ridder_midden', 'ridder_links', 'ridder_rechts', 'ridder_achter']), (r'^ridder_', ['ridder_midden', 'ridder_links', 'ridder_rechts', 'ridder_achter']),
 (r'^kom_vl', ['kom_linksvoor']), (r'^kom_vr', ['kom_rechtsvoor']), (r'^kom_al', ['kom_linksachter']), (r'^afvoer', ['afvoer', 'afvoer_schuin_vl', 'afvoer_schuin_vr', 'afvoer_schuin_al']), (r'^etage_(boven|onder)', ['etage_$1']), (r'^etagevoet', ['etagevoet']), (r'^ring_a_(boven|onder)', ['flessenring_slank_$1']), (r'^ring_b_(boven|onder)', ['flessenring_glas_$1']),
 (r'^leeuw_', ['zuiltje', 'zuiltje_hoek_voor', 'zuiltje_hoek_links']), (r'^zuil_', ['zuiltje', 'zuiltje_hoek_voor', 'zuiltje_hoek_links']), (r'^blad_(lv|vl)', ['flessenblad_linksvoor', 'toonbankblad']), (r'^blad_(rv|vr)', ['flessenblad_rechtsvoor', 'toonbankblad']), (r'^blad_(la|al)', ['flessenblad_linksachter', 'toonbankblad']), (r'^blad_(ra|ar)', ['flessenblad_rechtsachter', 'toonbankblad']),
 (r'^wand_v', ['voorwand_arnhemsche', 'voorwand_eau-de-cologne', 'voorwand_fabriek']), (r'^wand_l', ['wandpaneel_arnhemsche', 'wandpaneel_eau-de-cologne', 'wandpaneel_fabriek']), (r'^wand_[ra]', ['wandpaneel_vlak_links', 'wandpaneel_vlak_midden', 'wandpaneel_vlak_rechts']), (r'^hoekstijl', ['hoekstijl']),
 (r'^kastje_v2', ['kastje_midden', 'flessenrij_rechthoek', 'flessenrij_kegel']), (r'^kastje_v1', ['kastje_zij', 'flessenrij_ton', 'flessenrij_vierkant']), (r'^kastje_v3', ['kastje_zij', 'flessenrij_slank-groen', 'flessenrij_slank-rood']), (r'^deur_', ['deurtje_midden_links', 'deurtje_midden_rechts', 'deurtje_zij_links', 'deurtje_zij_rechts']), (r'^platform|^koppel', ['platform_vl', 'platform_vr', 'platform_al', 'platform_ar', 'vlinder'])]
G = {}
for g, titel in json.loads((W / 'scripts/website/onderdelen.json').read_text('utf-8')):
    for r, l in REGELS:
        m = re.match(r, g)
        if m: G[g] = [x.replace('$1', m[1] if m.groups() else '') for x in l]; break
    else: G[g] = [g] if g in B else []
    print('  ', g, '|', titel, '->', G[g] or 'GEEN'); assert all(x in B for x in G[g]), G[g]
for D in (B, FIG):
    for b in D.values(): b['kb'] = [max(1, round((W / b[k]).stat().st_size / 1000)) for k in ('mf', 'stl')]
(W / 'site/printbestanden.js').write_text('// Gemaakt door scripts/website/maak_printbestanden.py. Maten in mm, breed, diep en hoog, in printstand.\nconst STUK = ' + json.dumps(B, separators=(',', ':')) + ';\nexport const FIGUUR = ' + json.dumps(FIG, separators=(',', ':')) + ';\nconst REGELS = ' + json.dumps(REGELS, separators=(',', ':')) + ''';
// de printstukken bij een naam in het 3D-model, als [naam, bestanden]
export function printstukken(g) {
  if (FIGUUR[g]) return [[g, FIGUUR[g]]]; if (STUK[g]) return [[g, STUK[g]]];
  for (const [r, l] of REGELS) { const m = g.match(r); if (m) return l.map(x => x.replace('$1', m[1] ?? '')).filter(x => STUK[x]).map(x => [x, STUK[x]]) } return [];
}
''', 'utf-8', newline='\n'); print(len(B), 'printstukken,', len(FIG), 'figuren')
