"""Zoekt op waar elk voorgelezen woord op de scan staat, voor de gele markering: site/geluid/plek-<naam>.json.

De tekstherkenning van Windows leest de scan (lees_scan.ps1). Die woorden, in oude spelling en met leesfouten, worden naast
de voorgelezen tekst gelegd. Een woord dat niet is herkend, krijgt de open plek tussen zijn buren. Lukt dat ook niet, dan
krijgt het geen plek. Een plek is [links, boven, breed, hoog] in tienduizendsten van het beeld.

    python scripts/website/maak_meelezen.py <werkmap> [controle] [namen]     met controle: tekent alle plekken op de scans
"""
import json, math, re, statistics, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps
from kolommen import stukken
from lijnen import lijn, kaal, afstand
from maak_voorlezen import getal, lees

W = Path(__file__).resolve().parents[2]; RAND = 40
KOLOM = {'2018-11-krant-5-jaar-delpher': (.35, .513)}  # onder deze hoogte staat de tekst in twee kolommen, met daar de scheiding


def regels(woorden):
    """Zet de herkende woorden per regel op volgorde, ook als de scan wat scheef staat."""
    R = []
    for w in sorted(woorden, key=lambda w: w[1]):
        m, beste = w[2] + w[4] / 2, None
        for r in R:
            v = r[-1]; d = abs(v[2] + v[4] / 2 - m)
            if d < .45 * max(statistics.median(x[4] for x in r), .6 * w[4]) and v[1] + .6 * v[3] < w[1] + .4 * w[3] and (beste is None or d < beste[0]): beste = (d, r)
        beste[1].append(w) if beste else R.append([w])
    return sorted(R, key=lambda r: statistics.mean(x[2] + x[4] / 2 for x in r))


def plekken(tekst, woorden, kolom=None):
    deel = lambda w: 0 if not kolom or w[2] < kolom[0] else 1 + (w[1] + w[3] / 2 > kolom[1])
    R, rand = [], []
    for d in range(3):
        if z := [w for w in woorden if deel(w) == d]: q = regels(z); R += q; rand += [(min(w[1] for w in z), max(w[1] + w[3] for w in z))] * len(q)
    O = [(w, n) for n, r in enumerate(R) for w in r if kaal(w[0])]
    hoogte = [statistics.median(w[4] for w in r) for r in R]; V = [None] * len(tekst)
    cijfer = lambda s: re.sub(r'\bIII\b', 'derde', re.sub(r'\d+', lambda m: getal(int(m[0])) if int(m[0]) < 100 else m[0], s))
    oud = lambda s: kaal(cijfer(s)).replace('sch', 's').replace('ph', 'f').replace('aa', 'a').replace('ee', 'e').replace('oo', 'o').replace('ij', 'y')
    for a, b in lijn(tekst, [w[0] for w, _ in O], band=90, norm=oud):
        if not (a and b): continue
        x, y = oud(''.join(tekst[i] for i in a)), oud(''.join(O[j][0][0] for j in b))
        if afstand(x, y) > .6 * max(len(x), len(y)): continue
        per = {}
        for j in b: (l, _, br, _), n = O[j][0][1:], O[j][1]; o = per.get(n, [l, l + br]); per[n] = [min(o[0], l), max(o[1], l + br)]
        if len(a) == 1: V[a[0]] = [(n, *p) for n, p in per.items()]
        else:
            stuk = [(n, *p) for n, p in per.items()]; tot = sum(len(tekst[i]) + 1 for i in a); breed = sum(p[2] - p[1] for p in stuk); s = 0
            for i in a:  # een vak eerlijk over de woorden verdelen
                e = s + breed * (len(tekst[i]) + 1) / tot; V[i] = []; o = 0
                for n, p, q in stuk:
                    u, v = max(s, o), min(e, o + q - p)
                    if v > u: V[i].append((n, p + u - o, p + v - o))
                    o += q - p
                s = e
    letter = statistics.median((q - p) / len(kaal(tekst[i])) for i, v in enumerate(V) if v and len(v) == 1 and kaal(tekst[i]) for _, p, q in v); gevonden = sum(map(bool, V)); i = 0
    while i < len(V):
        if V[i]: i += 1; continue
        j = i
        while j < len(V) and not V[j]: j += 1
        voor, na = V[i - 1][-1] if i else (0, 0, rand[0][0] - letter), V[j][0] if j < len(V) else None
        if na and na[0] - voor[0] <= 3:
            tot = sum(len(tekst[k]) + 1 for k in range(i, j)); a, m, z = [(voor[0], voor[2] + letter * .6, rand[voor[0]][1])], [(n, *rand[n]) for n in range(voor[0] + 1, na[0])], [(na[0], rand[na[0]][0], na[1] - letter * .6)]
            keus = [[(voor[0], voor[2] + letter * .6, na[1] - letter * .6)]] if na[0] == voor[0] else [a + m + z, m + z, a + m, m, z, a]
            keus = [g for k in keus if (g := [x for x in k if x[2] - x[1] > letter])]; past = lambda g: abs(math.log(sum(x[2] - x[1] for x in g) / (tot * letter)))
            gat = min(keus, key=past, default=None)
            if gat and past(gat) < 1.5:
                breed = sum(g[2] - g[1] for g in gat)
                s = 0
                for k in range(i, j):
                    e = s + breed * (len(tekst[k]) + 1) / tot; V[k] = []; o = 0
                    for n, p, q in gat:
                        u, v = max(s, o), min(e - letter * .7, o + q - p)
                        if v - u > letter * .5: V[k].append((n, p + u - o, p + v - o))
                        o += q - p
                    s = e
        i = j
    def hoog(n, x):  # het midden van de regel ter plekke, ook bij een scheve scan
        w = min(R[n], key=lambda w: (abs(w[1] + w[3] / 2 - x) + (300 if len(kaal(w[0])) < 3 else 0))); return w[2] + w[4] / 2, hoogte[n] * 1.35
    U = []
    for v in V:
        U.append([])
        for n, p, q in v or []: m, h = hoog(n, (p + q) / 2); U[-1].append((p - letter * .2, m - h / 2, q - p + letter * .4, h))
    return U, gevonden


def main():
    werk = Path(sys.argv[1]); (werk / 'in').mkdir(parents=True, exist_ok=True); (werk / 'uit').mkdir(exist_ok=True); T, S = lees(), {}
    namen = [a for a in sys.argv[2:] if a != 'controle']; T = {n: v for n, v in T.items() if not namen or n in namen}
    for n in T:
        f = next((f for m in ('kranten', 'artikelen', 'bronnen') for e in ('webp', 'jpg') if (f := W / f'site/beelden/{m}/{n}.{e}').exists()), None)
        if not f or 'tijdschrift' in n: continue  # van het tijdschrift hangt alleen de voorkant aan de muur; daar loopt de markering over de tekst zelf
        i = Image.open(f).convert('L'); k = 2; D = [(0, i.height)] if i.height <= 3000 else stukken(i, math.ceil(i.height / 2500)); S[n] = (f, i.size, k, D)  # een lange strook gaat in stukken: een te groot beeld kan de tekstherkenning niet aan
        for d, (y0, y1) in enumerate(D):
            if not (werk / f'uit/{n}~{d}.json').exists() or not (werk / f'in/{n}~{d}.png').exists(): ImageOps.expand(i.crop((0, y0, i.width, y1)).resize((i.width * k, (y1 - y0) * k), Image.LANCZOS), RAND, 255).save(werk / f'in/{n}~{d}.png')
    if any(not (werk / f'uit/{n}~{d}.json').exists() for n in S for d in range(len(S[n][3]))): subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', str(Path(__file__).parent / 'lees_scan.ps1'), str((werk / 'in').resolve()), str((werk / 'uit').resolve())], check=True)
    with ProcessPoolExecutor(4) as pool: list(pool.map(een, S, S.values(), [T[n] for n in S], [werk] * len(S)))


def een(n, bron, alineas, werk):
    f, (b, h), k, D = bron; tekst = [w for a in alineas for w in a.split()]; q = KOLOM.get(n); q = q and (q[0] * h * k + RAND, q[1] * b * k + RAND)
    U, g = plekken(tekst, [[a, x, y + D[d][0] * k, *m] for d in range(len(D)) for a, x, y, *m in json.loads((werk / f'uit/{n}~{d}.json').read_text('utf-8'))['woorden']], q); V = [[[(x - RAND) / k / b, (y - RAND) / k / h, w / k / b, z / k / h] for x, y, w, z in v] for v in U]
    (W / f'site/geluid/plek-{n}.json').write_text(json.dumps([[[round(c * 1e4) for c in p] for p in v] for v in V], separators=(',', ':')), 'utf-8')
    print(f'{n}: {len(tekst)} woorden, {g} herkend, {sum(map(bool, V)) - g} ertussen gevonden, zonder plek: {" ".join(t for t, v in zip(tekst, V) if not v)}', flush=True)
    if 'controle' in sys.argv:
        i = Image.open(f).convert('RGB'); t = ImageDraw.Draw(i, 'RGBA')
        for m, v in enumerate(V):
            for x, y, w, z in v: t.rectangle([x * b, y * h, (x + w) * b, (y + z) * h], fill=((255, 220, 0, 90), (0, 160, 255, 90), (255, 60, 120, 90))[m % 3])
        i.save(werk / f'controle-{n}.png')


if __name__ == '__main__': main()
