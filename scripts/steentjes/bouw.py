"""Bouwt de fontein na in bouwsteentjes: steen voor steen, op het noppenraster.

    python scripts/steentjes/bouw.py

Schrijft ontwerp/steentjes/model.json (voor render.html) en onderdelenlijst.csv, en controleert twee dingen:
geen twee stenen op dezelfde plek, en elke steen zit via noppen of een steekverbinding vast aan de bodem.
Maten: 1 nop = 8 mm, 1 plaat = 3,2 mm hoog, 1 steen = 3 platen. x naar rechts, y naar achteren, z omhoog in platen.
De maten van de fontein komen uit het 3D-model: het voetstuk is 32 noppen breed, dus 1 meter is ongeveer 9 noppen.
"""
import csv, json, math
from collections import Counter, defaultdict
from pathlib import Path

W = Path(__file__).resolve().parents[2]; UIT = W / 'ontwerp/steentjes'
P = []          # alle onderdelen
bezet = {}      # (x, y, z) -> nummer
KLEUR = {'zwart': '#15181c', 'rood': '#b01a12', 'donkerrood': '#6e1212', 'goud': '#c08a2c', 'donkergroen': '#0f4a30', 'lichtgrijs': '#a3a8ab', 'donkergrijs': '#62676b', 'wit': '#f2f1ec', 'crème': '#e6d6ab', 'blauw': '#0a4c9a',
         'huidkleur': '#e5ae84', 'donkerbruin': '#4a2816', 'transparant lichtblauw': '#a9dfe6', 'transparant groen': '#2f7a55', 'transparant helder': '#e4eef0'}


def zet(naam, kleur, vorm, x, y, z, h, cellen, nop=None, **k):
    """cellen: de vakjes die de steen beslaat; nop: vakjes met een nop bovenop (standaard allemaal)."""
    n = len(P); cellen = list(cellen); nop = cellen if nop is None else list(nop)
    for a, b in cellen:
        for q in range(z, z + h):
            if (a, b, q) in bezet: raise SystemExit(f'botsing op {(a, b, q)}: {naam} {kleur} met {P[bezet[a, b, q]]["naam"]}')
            bezet[a, b, q] = n
    P.append({'naam': naam, 'kleur': kleur, 'vorm': vorm, 'x': x, 'y': y, 'z': z, 'h': h, 'cel': cellen, 'nop': nop, **k}); return n


def los(naam, kleur, vorm, aan, **k):
    """Een onderdeel dat niet op het raster zit, maar in of op steen nummer `aan` steekt."""
    P.append({'naam': naam, 'kleur': kleur, 'vorm': vorm, 'cel': [], 'nop': [], 'z': 0, 'h': 0, 'aan': aan, **k}); return len(P) - 1


def rh(x0, y0, b, d): return [(x, y) for x in range(x0, x0 + b) for y in range(y0, y0 + d)]
def maat(b, d): return f'{min(b, d)}x{max(b, d)}'
def steen(k, x, y, z, b=1, d=1, **o): return zet(f'Steen {maat(b, d)}', k, 'blok', x, y, z, 3, rh(x, y, b, d), b=b, d=d, **o)
def plaat(k, x, y, z, b=1, d=1, **o): return zet(f'Plaat {maat(b, d)}', k, 'blok', x, y, z, 1, rh(x, y, b, d), b=b, d=d, **o)
def tegel(k, x, y, z, b=1, d=1, **o): return zet(f'Tegel {maat(b, d)}', k, 'blok', x, y, z, 1, rh(x, y, b, d), [], b=b, d=d, **o)
def ribbel(k, x, y, z, b=1, d=1): return zet('Steen 1x2 met ribbels', k, 'ribbel', x, y, z, 3, rh(x, y, b, d), b=b, d=d)
def rond(k, x, y, z, m=1, h=1, nop=True, naam=None, r1=None, **o):
    """Rond onderdeel van m bij m noppen; x, y is het vakje linksvoor."""
    c = [(a, b) for a, b in rh(x, y, m, m) if m < 4 or math.hypot(a + .5 - x - m / 2, b + .5 - y - m / 2) < m / 2 + .1]
    soort = {1: 'Ronde plaat', 3: 'Ronde steen'}.get(h, 'Rond') if nop else 'Ronde tegel'
    return zet(naam or f'{soort} {m}x{m}', k, 'rond', x, y, z, h, c, c if nop is True else (nop or []), m=m, r1=r1, **o)
def schijf(k, cx, cy, z, r, h=1):
    """Vier kwartronde platen (of stenen) rond het hoekpunt cx, cy."""
    for q, (sx, sy) in enumerate([(1, 1), (-1, 1), (-1, -1), (1, -1)]):
        c = [(cx + (i if sx > 0 else -1 - i), cy + (j if sy > 0 else -1 - j)) for i in range(r) for j in range(r) if math.hypot(i + .5, j + .5) < r + .05]
        n = [(cx + (i if sx > 0 else -1 - i), cy + (j if sy > 0 else -1 - j)) for i in range(r) for j in range(r) if math.hypot(i + .82, j + .82) < r + .12]
        zet(f'{"Plaat" if h == 1 else "Steen"}, kwartrond {r}x{r}', k, 'kwart', cx, cy, z, h, c, n, r=r, q=q)


def leg(cellen, k, z, soort='Plaat', maten=((8, 8), (6, 8), (4, 8), (4, 6), (4, 4), (2, 8), (2, 6), (2, 4), (2, 3), (2, 2), (1, 8), (1, 6), (1, 4), (1, 3), (1, 2), (1, 1)), keer=False, schuif=0):
    """Vult een vlak met zo groot mogelijke platen. keer en schuif leggen de naden anders dan in de laag eronder."""
    vrij = set(cellen); o = sorted(vrij, key=lambda c: ((c[1], c[0]) if keer else (c[0], c[1])))
    for x, y in o:
        if (x, y) not in vrij: continue
        for m in maten:
            for b, d in ((m, m[::-1]) if keer else (m[::-1], m)):
                if schuif and ((x == min(c[0] for c in cellen) and b > schuif) or (y == min(c[1] for c in cellen) and d > schuif)): continue
                v = rh(x, y, b, d)
                if all(c in vrij for c in v): break
            else: continue
            vrij -= set(v); (plaat if soort == 'Plaat' else tegel)(k, x, y, z, b, d); break


# ---------- bodem: twee lagen zwarte platen, kruislings, met tegels waar je loopt
N = 40; K0, K1 = 5, 37  # het voetstuk beslaat de vakjes 5 tot en met 36
leg(rh(0, 0, N, N), 'zwart', 0); leg(rh(0, 0, N, N), 'zwart', 1, keer=True, schuif=4)
ZUIL = [5, 15, 26, 36]; plek_zuil = [(x, 2) for x in ZUIL] + [(2, y) for y in ZUIL]
naambord = [(x, 0) for x in range(16, 24)]
leg([c for c in rh(0, 0, N, N) if not (K0 <= c[0] < K1 and K0 <= c[1] < K1) and c not in plek_zuil and c not in naambord], 'zwart', 2, 'Tegel', ((2, 6), (2, 4), (2, 3), (2, 2), (1, 8), (1, 6), (1, 4), (1, 3), (1, 2), (1, 1)))
tegel('zwart', 16, 0, 2, 8, 1, druk='naam')

# ---------- voetstuk: 8 stenen hoog. Voor en links deurtjes, rechts en achter gesloten, zoals in het 3D-model
def muur(zij, z, i):
    """Legt een laag van de muur aan een zijde. zij: v(oor), l(inks), a(chter), r(echts). i = rij, 0 is onderaan."""
    lang = (zij in 'va') == (i % 2 == 0); a, b = (K0, K1) if lang else (K0 + 1, K1 - 1)
    def op(p, n):  # p = plek langs de muur, n = lengte
        return {'v': (p, K0, z, n, 1), 'a': (p, K1 - 1, z, n, 1), 'l': (K0, p, z, 1, n), 'r': (K1 - 1, p, z, 1, n)}[zij]
    def rij(k, p0, p1, deel=(8, 6, 4, 3, 2, 1), eerst=0):
        p = p0
        while p < p1:
            n = next(d for d in deel if d <= p1 - p and not (p == p0 and eerst and d > eerst)); steen(k, *op(p, n)); p += n
    if zij in 'ar': return rij('donkerrood' if i == 0 else 'donkergroen' if i == 7 else 'rood', a, b, eerst=0 if i % 4 < 2 else 4)
    if i == 0: return rij('donkerrood', a, b)
    if i == 6: return rij('rood', a, b, eerst=6)
    if i == 7:  # de fries met de naam: drie bedrukte stenen
        t = [(a, 10), (a + 10, 12 if lang else 10), (a + (22 if lang else 20), 10)]
        for (p, n), w in zip(t, ('arnhemsche', 'eaudecologne', 'fabriek')): steen('donkergroen', *op(p, n), druk=w, zij=zij)
        return
    rits = [(1, 'p'), (4, 'd'), (1, 'p'), (4, 'd'), (1, 'p'), (4, 'd'), (2, 'p'), (4, 'd'), (1, 'p'), (4, 'd'), (1, 'p'), (4, 'd'), (1, 'p')]; p = K0
    for n, s in rits:
        if s == 'p':
            q0, q1 = max(p, a), min(p + n, b)
            if q1 > q0: steen('rood', *op(q0, q1 - q0))
        elif i in (1, 5):
            steen('donkergroen', *op(p, 1)); ribbel('goud', *op(p + 1, 2)); steen('donkergroen', *op(p + 3, 1))
        else:
            for q in (p, p + 2): ribbel('goud', *op(q, 2))
        p += n
for i in range(8):
    for zij in 'vlar': muur(zij, 2 + 3 * i, i)
# binnenin: zuilen die het blad en de toren dragen
steun = [8, 14, 20, 26, 32]
for x in steun:
    for y in steun:
        for i in range(8): steen('donkergrijs', x, y, 2 + 3 * i, 2, 2)
for i in range(8):  # extra onder het hart van de toren
    steen('donkergrijs', 29, 29, 2 + 3 * i, 2, 2)
leg(rh(K0, K0, 32, 32), 'lichtgrijs', 26, keer=True); leg(rh(K0, K0, 32, 32), 'lichtgrijs', 27, schuif=4)
Z = 28; HOEK = {'vl': (12, 12), 'vr': (30, 12), 'al': (12, 30)}; TX, TY = 30, 30

# ---------- drie etages met een kom
def fles(x, y, z, soort):
    kegel = lambda k: rond(k, x, y, z + 3, h=3, naam='Kegel 1x1', r1=.3)
    if soort == 'glas': rond('transparant lichtblauw', x, y, z, h=3); kegel('transparant lichtblauw')
    elif soort == 'groen': rond('transparant groen', x, y, z, h=3); kegel('crème')
    elif soort == 'rood': rond('wit', x, y, z); rond('rood', x, y, z + 1); rond('wit', x, y, z + 2); kegel('rood')
    else: rond('wit', x, y, z); rond('donkergroen', x, y, z + 1); rond('wit', x, y, z + 2); kegel('wit')
def krans(cx, cy, r): # de vakjes langs de rand van een schijf
    uit = []
    for x in range(cx - r, cx + r):
        for y in range(cy - r, cy + r):
            if math.hypot(abs(x + .5 - cx) + .32, abs(y + .5 - cy) + .32) < r + .12 and math.hypot(x + .5 - cx, y + .5 - cy) > r - 1.45: uit.append((x, y))
    return uit
BLIJF = {}
for naam, (cx, cy) in HOEK.items():
    for i in range(2): rond('donkerrood', cx - 2, cy - 2, Z + 3 * i, 4, 3)
    rond('goud', cx - 3, cy - 3, Z + 6, 6); rond('goud', cx - 2, cy - 2, Z + 7, 4)
    z = Z + 8; schijf('lichtgrijs', cx, cy, z, 6); s1, s2 = {'vl': ('groen', 'groen'), 'vr': ('creme', 'rood'), 'al': ('creme', 'rood')}[naam]
    for x, y in krans(cx, cy, 6): fles(x, y, z + 1, s1)
    rond('lichtgrijs', cx - 2, cy - 2, z + 1, 4, 3); rond('lichtgrijs', cx - 2, cy - 2, z + 4, 4, 3)
    z += 7; schijf('lichtgrijs', cx, cy, z, 5)
    for x, y in krans(cx, cy, 5): fles(x, y, z + 1, s2)
    rond('lichtgrijs', cx - 2, cy - 2, z + 1, 4, 3); rond('goud', cx - 1, cy - 1, z + 4, 2, 3)
    z += 7; rond('goud', cx - 2, cy - 2, z, 4, naam='Schotel 4x4, omgekeerd', r1=2.0); rond('goud', cx - 3, cy - 3, z + 1, 6); schijf('donkergroen', cx, cy, z + 2, 4, 3)
    rond('transparant lichtblauw', cx - 2, cy - 2, z + 5, 4, nop=False); BLIJF[naam] = (cx, cy, z + 5)
    for q, (sx, sy) in enumerate([(1, 1), (-1, 1), (-1, -1), (1, -1)]): # gouden rand, bovenop de groene band
        c = [(cx + (i if sx > 0 else -1 - i), cy + (j if sy > 0 else -1 - j)) for i in range(4) for j in range(4) if 2.35 < math.hypot(i + .5, j + .5) < 4.1]
        zet('Tegel, kwartronde rand 4x4', 'goud', 'rand', cx, cy, z + 5, 1, c, [], r=4, q=q)

# ---------- de toren
z = Z; rond('donkerrood', TX - 4, TY - 4, z, 8)
for i in range(2): schijf('donkerrood', TX, TY, z + 1 + 3 * i, 5, 3)
rond('goud', TX - 4, TY - 4, z + 7, 8); schijf('goud', TX, TY, z + 8, 6)
for i in range(2): schijf('donkergroen', TX, TY, z + 9 + 3 * i, 6, 3)
schijf('goud', TX, TY, z + 15, 6); z += 16                                    # 44
rond('lichtgrijs', TX - 4, TY - 4, z, 8); z += 1
for i in range(6): rond('lichtgrijs', TX - 2, TY - 2, z + 3 * i, 4, 3)
# vier ridders dragen de schaal; handen leeg, zonder wapens
for sx, sy in [(1, 1), (-1, 1), (-1, -1), (1, -1)]:
    a = lambda i: TX + (i if sx > 0 else -1 - i); b = lambda j: TY + (j if sy > 0 else -1 - j); bl = lambda i: min(a(i), a(i + 1)); br = lambda j: min(b(j), b(j + 1))
    q = z; rond('goud', bl(2), br(2), q, 2)
    for i, j in ((3, 2), (2, 3)): rond('goud', a(i), b(j), q + 1, h=3); rond('goud', a(i), b(j), q + 4, h=3, naam='Kegel 1x1, omgekeerd', rr=.4, r1=.49)
    plaat('goud', bl(2), br(2), q + 7, 2, 2); rond('goud', bl(2), br(2), q + 8, 2, 3, plooi=True, naam='Ronde steen 2x2 met plooien', rr=.92, r1=.8); rond('goud', bl(2), br(2), q + 11, 2, 3, rr=.8, r1=1.0, naam='Kegel 2x2, omgekeerd')
    romp = rond('goud', bl(2), br(2), q + 14, 2, nop=False); mx, my, mz = TX + sx * 3, TY + sy * 3, (q + 15) * .4
    kop = los('Hoofd', 'goud', 'bol', romp, p=[mx + sx * .15, my + sy * .15, mz + .45], r=.5); los('Haarstuk', 'goud', 'bol', kop, p=[mx - sx * .05, my - sy * .05, mz + .62], r=.5)
    for t in (-1, 1): # geheven armen dragen de schaal
        ux, uy = -sy * t * .7071, sx * t * .7071; los('Arm, geheven', 'goud', 'slang', romp, r=.24, p=[[mx + ux * .8, my + uy * .8, mz - .25], [mx + ux * 1.35 + sx * .2, my + uy * 1.35 + sy * .2, mz + .25], [mx + ux * 1.05 + sx * .35, my + uy * 1.05 + sy * .35, mz + .92]])
z += 18                                                                         # 63
rond('lichtgrijs', TX - 4, TY - 4, z, 8); schijf('lichtgrijs', TX, TY, z + 1, 6); schijf('goud', TX, TY, z + 2, 8); schijf('lichtgrijs', TX, TY, z + 3, 10)
schijf('donkergroen', TX, TY, z + 4, 10, 3); schijf('goud', TX, TY, z + 7, 10); SCH = z + 7
z += 8; rond('lichtgrijs', TX - 4, TY - 4, z, 8); z += 1                          # 72
for i in range(5): rond('lichtgrijs', TX - 3, TY - 3, z + 3 * i, 6, 3, naam='Ronde steen 6x6')
SCHILDZ = z; z += 15
rond('lichtgrijs', TX - 4, TY - 4, z, 8); schijf('lichtgrijs', TX, TY, z + 1, 6); schijf('lichtgrijs', TX, TY, z + 2, 8); schijf('goud', TX, TY, z + 3, 10)
schijf('donkergroen', TX, TY, z + 4, 10, 3); schijf('goud', TX, TY, z + 7, 10); RES = z + 4; z += 8
rond('lichtgrijs', TX - 4, TY - 4, z, 8, naam=None)
for r, h in ((8, 1), (8, 1), (6, 1)): z += 1; schijf('lichtgrijs', TX, TY, z, r, h)
z += 1; rond('lichtgrijs', TX - 4, TY - 4, z, 8); z += 1; rond('lichtgrijs', TX - 3, TY - 3, z, 6); z += 1; rond('lichtgrijs', TX - 2, TY - 2, z, 4)
z += 1
for x, y in ((TX - 2, TY - 1), (TX + 1, TY), (TX - 1, TY + 1), (TX, TY - 2)): rond('lichtgrijs', x, y, z, h=3)
rond('goud', TX - 1, TY - 1, z, 2, 3); z += 3; rond('goud', TX - 2, TY - 2, z, 4); z += 1
# de maagd met de spons
rond('goud', TX - 1, TY - 1, z, 2); m0 = z
for i in range(5): rond('goud', TX - 1, TY - 1, z + 1 + 3 * i, 2, 3, naam='Ronde steen 2x2 met plooien', plooi=True, rr=(1.18, 1.1, 1.02, .95, .86)[i], r1=(1.1, 1.02, .95, .86, .72)[i])
z += 16; rond('goud', TX - 1, TY - 1, z, 2, 3, rr=.72, r1=.92, naam='Kegel 2x2, omgekeerd'); romp = rond('goud', TX - 1, TY - 1, z + 3, 2, 2, rr=.92, r1=.42, nop=False, naam='Koepel 2x2'); z += 1
kop = los('Hoofd', 'goud', 'bol', romp, p=[TX, TY - .05, (z + 4) * .4 + .5], r=.5); los('Haarstuk', 'goud', 'bol', kop, p=[TX, TY + .16, (z + 4) * .4 + .66], r=.5); los('Knot', 'goud', 'bol', kop, p=[TX, TY + .62, (z + 4) * .4 + .6], r=.28)
s = z * .4; los('Arm, geheven', 'goud', 'slang', romp, r=.2, p=[[TX + .85, TY - .3, s + 1.15], [TX + 1.3, TY - .35, s + 1.9], [TX + 1.0, TY - .35, s + 2.8], [TX + .4, TY - .3, s + 3.35]])
los('Spons', 'goud', 'bol', len(P) - 1, p=[TX + .15, TY - .25, s + 3.4], r=.36)
los('Arm, gebogen', 'goud', 'slang', romp, r=.2, p=[[TX - .85, TY - .2, s + 1.15], [TX - 1.25, TY - .4, s + .4], [TX - .75, TY - .95, s + .1], [TX - .05, TY - 1.0, s + .3]])
los('Mantel', 'goud', 'slang', romp, r=.24, p=[[TX - .8, TY + .3, s + 1.0], [TX - 1.0, TY - .3, s - 1.2], [TX - .95, TY - .4, s - 3.2], [TX - .8, TY - .5, s - 5.0]])
TOP = s + 3.8

# wapenschilden: drie bedrukte tegels in een lijst, op scharnierplaten rond de kern
kern = next(i for i, p in enumerate(P) if p['naam'] == 'Ronde steen 6x6')
for druk, hoek in (('nl', 225), ('vs', 0), ('keulen', 90)):
    a = math.radians(hoek); o = lambda u, v, w: [TX + math.cos(a) * w - math.sin(a) * u, TY + math.sin(a) * w + math.cos(a) * u, SCHILDZ * .4 + v]
    voet = los('Beugel 1x2', 'goud', 'plank', kern, p=o(0, 1.0, 3.6), hoek=hoek, m=[2, .5, .9])
    s = los('Tegel 4x4, bedrukt wapenschild', 'goud', 'plank', voet, p=o(0, 2.7, 4.4), hoek=hoek, m=[4, 4, .4], druk=druk)
    los('Kroon', 'goud', 'kroon', s, p=o(0, 4.85, 4.3))
    if druk == 'nl':
        for u in (-1, 1): # de leeuwen naast het schild
            l = los('Steen 1x2x3', 'goud', 'plank', voet, p=o(u * 2.75, 1.75, 4.3), hoek=hoek, m=[.96, 3.0, .96]); los('Ronde steen 1x1', 'goud', 'bol', l, p=o(u * 2.75, 3.6, 4.4), r=.62); los('Klauw', 'goud', 'slang', l, r=.17, p=[o(u * 2.7, 2.4, 4.8), o(u * 2.3, 2.6, 5.15), o(u * 1.8, 2.9, 4.9)])
    else:
        for u in (-1, 1): los('Vleugel', 'goud', 'plank', voet, p=o(u * 2.4, 2.1, 4.2), hoek=hoek, m=[.7, 3.4, .6])

# drie spuiters en het water
schaal = next(i for i, p in enumerate(P) if p['vorm'] == 'kwart' and p['z'] == SCH)
for naam, (cx, cy, kz) in BLIJF.items():
    dx, dy = cx - TX, cy - TY; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L; s0 = (SCH + 1) * .4
    n = los('Drakenkop', 'goud', 'slang', schaal, r=.38, p=[[TX + ux * 7.2, TY + uy * 7.2, s0 + .3], [TX + ux * 8.4, TY + uy * 8.4, s0 + 1.0], [TX + ux * 9.4, TY + uy * 9.4, s0 + 1.3]])
    A = [TX + ux * 9.5, TY + uy * 9.5, s0 + 1.4]; B = [cx, cy, (kz + 1) * .4]; top = 3.4 if L < 20 else 4.6
    los('Buigzame slang, doorzichtig', 'transparant lichtblauw', 'slang', n, r=.16, p=[[A[i] + (B[i] - A[i]) * t + (top * 4 * t * (1 - t) if i == 2 else 0) for i in range(3)] for t in [q / 16 for q in range(17)]])

# leeuwenkoppen op het reservoir
rb = next(i for i, p in enumerate(P) if p['vorm'] == 'kwart' and p['z'] == RES)
for q in range(8): a = math.radians(22.5 + 45 * q); los('Ronde tegel 1x1', 'goud', 'bol', rb, p=[TX + 10.0 * math.cos(a), TY + 10.0 * math.sin(a), (RES + 1.5) * .4], r=.42)
# witte versiering op de groene banden
for zz, zs in ((SCH - 3, next(i for i, p in enumerate(P) if p['vorm'] == 'kwart' and p['z'] == SCH - 3)), (RES, rb)):
    for q in range(40):
        a = math.radians(4.5 + 9 * q)
        if zz == RES and min(abs((math.degrees(a) - 22.5) % 45), 45 - (math.degrees(a) - 22.5) % 45) < 4: continue
        los('Blaadje', 'crème', 'bol', zs, p=[TX + 9.98 * math.cos(a), TY + 9.98 * math.sin(a), (zz + 1.5 + (.45 if q % 2 else -.45)) * .4], r=.2)

# ---------- flessen op het blad: twee rijen langs de rand, per hoek een eigen soort
for y in range(K0, K1):
    for x in range(K0, K1):
        rand = min(x - K0, K1 - 1 - x, y - K0, K1 - 1 - y)
        if rand > 2 or (rand == 1) or (rand == 2 and (x + y) % 2) or (x, y, Z) in bezet or math.hypot(x + .5 - TX, y + .5 - TY) < 6: continue
        fles(x, y, Z, 'glas' if x < 21 and y < 21 else 'creme' if y < 21 else 'rood' if x < 21 else 'creme')

# ---------- balustrade: rode zuilen met gouden banden, leeuwen en een staaf
kop = {}
for x, y in plek_zuil:
    steen('donkerrood', x, y, 2)
    for i in range(6): rond('goud', x, y, 5 + 4 * i); rond('rood', x, y, 6 + 4 * i, h=3)
    voor = y == 2; q = 29; plaat('goud', x, y, q, 1, 1); a = steen('goud', x, y, q + 1); kop[x, y] = los('Leeuwenkop', 'goud', 'bol', a, p=[x + .5 - (0 if voor else .22), y + .5 - (.22 if voor else 0), (q + 4) * .4 + .42], r=.56)
    f = (0, -1) if voor else (-1, 0)
    los('Leeuwenpoot', 'goud', 'slang', a, r=.17, p=[[x + .5 + f[0] * .3, y + .5 + f[1] * .3, (q + 3) * .4], [x + .5 + f[0] * .75, y + .5 + f[1] * .75, (q + 2) * .4], [x + .5 + f[0] * .8, y + .5 + f[1] * .8, (q + .4) * .4]])
hs = (29 + 2.6) * .4
def staaf(a, b): los('Staaf', 'goud', 'slang', kop[a], r=.13, p=[[a[0] + .5, a[1] + .5, hs], [b[0] + .5, b[1] + .5, hs]])
for i in range(3): staaf((ZUIL[i], 2), (ZUIL[i + 1], 2)); staaf((2, ZUIL[i]), (2, ZUIL[i + 1]))
staaf((5, 2), (2, 5))

# ---------- de vrouw in het wit, op een eigen voetje, op schaal: 1,60 meter
VX, VY = -8, 9; g0 = len(P)
rond('zwart', VX - 4, VY - 4, 0, 8); rond('zwart', VX - 4, VY - 4, 1, 8); z = 2
rond('wit', VX - 3, VY - 3, z, 6); rond('wit', VX - 3, VY - 3, z + 1, 6, r1=2.5, rr=2.9, naam='Schotel 6x6', h=2); z += 3
for i, r in enumerate((2.0, 1.94, 1.86)): rond('wit', VX - 2, VY - 2, z, 4, 3, plooi=True, rr=r, naam='Ronde steen 4x4 met plooien'); z += 3
rond('wit', VX - 2, VY - 2, z, 4, 6, rr=1.95, r1=.95, naam='Kegel 4x4x2', nop=rh(VX - 1, VY - 1, 2, 2)); z += 6
rond('wit', VX - 1, VY - 1, z, 2, 3, rr=.8, r1=1.0, naam='Kegel 2x2, omgekeerd'); z += 3
romp = steen('wit', VX - 1, VY - 1, z, 2, 2); z += 3; rond('wit', VX - 1, VY - 1, z, 2, nop=False, rr=.62); z += 1; s = z * .4
hals = len(P) - 1; h = los('Hoofd', 'huidkleur', 'bol', hals, p=[VX, VY, s + .72], r=.8); los('Haarstuk', 'donkerbruin', 'bol', h, p=[VX - .22, VY + .1, s + .95], r=.82); los('Knot', 'donkerbruin', 'bol', h, p=[VX - .95, VY + .25, s + .75], r=.45)
for t in (-1, 1): los('Arm', 'wit', 'slang', romp, r=.3, p=[[VX - .1, VY + t * 1.05, s - .7], [VX + .1, VY + t * 1.35, s - 1.7], [VX + .9, VY + t * .9, s - 2.0], [VX + 1.5, VY + t * .25, s - 1.7]])
los('Handen', 'huidkleur', 'bol', len(P) - 1, p=[VX + 1.65, VY, s - 1.65], r=.32)
strik = los('Strik', 'wit', 'bol', romp, p=[VX - 1.15, VY, s - 3.3], r=.72)
for t in (-1, 0, 1): los('Sleep', 'wit', 'slang', strik, r=.36, p=[[VX - 1.3, VY + t * .3, s - 3.5], [VX - 2.0, VY + t * .6, s - 5.6], [VX - 2.5, VY + t * .8, s - 8.0], [VX - 3.3, VY + t * .95, 1.35]])
VROUW = list(range(g0, len(P)))


def controle():
    boven = defaultdict(set); buur = defaultdict(set)
    for i, p in enumerate(P):
        for c in p['cel']:
            onder = bezet.get((*c, p['z'] - 1))
            if onder is not None and P[onder]['z'] + P[onder]['h'] == p['z'] and c in map(tuple, P[onder]['nop']): buur[i].add(onder); buur[onder].add(i)
        if 'aan' in p: buur[i].add(p['aan']); buur[p['aan']].add(i)
    def deel(start):
        gezien, rij = {start}, [start]
        while rij:
            for b in buur[rij.pop()] - gezien: gezien.add(b); rij.append(b)
        return gezien
    vast = deel(0) | deel(VROUW[0]); wees = [i for i in range(len(P)) if i not in vast]
    for i in wees[:20]: print('  zit los:', P[i]['naam'], P[i]['kleur'], P[i].get('x'), P[i].get('y'), P[i]['z'])
    return len(wees)


def main():
    wees = controle(); T = Counter((p['naam'] + (', bedrukt' if p.get('druk') and 'bedrukt' not in p['naam'] else ''), p['kleur']) for p in P); UIT.mkdir(parents=True, exist_ok=True)
    with open(UIT / 'onderdelenlijst.csv', 'w', newline='', encoding='utf-8-sig') as f: w = csv.writer(f, delimiter=';'); w.writerow(['aantal', 'onderdeel', 'kleur']); w.writerows([n, a, b] for (a, b), n in sorted(T.items(), key=lambda t: (-t[1], t[0])))
    gegevens = {'aantal': len(P), 'soorten': len({a for a, _ in T}), 'combinaties': len(T), 'kleuren': len({b for _, b in T}), 'hoog_cm': round(TOP * .8, 1), 'breed_cm': N * .8, 'los': wees, 'flessen': sum(1 for p in P if p['naam'] == 'Kegel 1x1'), 'vrouw': len(VROUW)}
    M = [{k: v for k, v in p.items() if k not in ('cel', 'aan')} for p in P]
    (UIT / 'model.json').write_text(json.dumps({'gegevens': gegevens, 'kleur': KLEUR, 'P': M}, ensure_ascii=False, separators=(',', ':')), 'utf-8'); print(gegevens); print(Counter(p['kleur'] for p in P).most_common())


if __name__ == '__main__': main()
