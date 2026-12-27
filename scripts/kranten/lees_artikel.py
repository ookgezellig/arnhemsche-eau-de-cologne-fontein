"""Leest een krantenartikel van begin tot eind, over kolommen en pagina's heen, om de goede uitsnede te bepalen.

    python scripts/kranten/lees_artikel.py <link of artikelnummer> [zoekwoord]     de tekst per kolom, met de plek van elke alinea
    python scripts/kranten/lees_artikel.py <pagina> <x> <y> [zoekwoord]            hetzelfde, vanaf een punt op de pagina

Waarom: het vak om een bericht werd eerst met de hand gekozen rond de woorden 'Eau de Cologne', en dan ontbrak soms het begin of het eind.
De werkwijze is nu:
  1. De KB geeft per artikel de vakken in leesvolgorde, ook als het in een andere kolom of op een andere pagina doorloopt.
  2. Zo'n artikel is vaak een hele rubriek. Dit script zet daarom een streep waar op de scan een scheidingslijntje of een groot wit staat.
  3. Kijk zelf tussen welke strepen het bericht begint en eindigt, en zet die vakken in knip_berichten.py of noten.json.
  4. Maak met controleer_uitsneden.py een beeld van wat er direct boven en onder elke uitsnede staat, en bekijk dat.
"""
import html, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
def lijnen(p, vak, haal):
    x, y0, b, h = vak; t = haal(p + ':alto'); g = lambda s, k: float((re.search(r'\b' + k + r'="([-\d.]+)', s) or (0, 0))[1]); R = []
    for l in re.finditer(r'(?s)<TextLine\b([^>]*)>(.*?)</TextLine>', t):
        L, T, w, H = (g(l[1], k) for k in ('HPOS', 'VPOS', 'WIDTH', 'HEIGHT'))
        if x <= L + w / 2 <= x + b and y0 <= T + H / 2 <= y0 + h:
            R.append((T, L, H, w, ' '.join(html.unescape((re.search(r'\sCONTENT="([^"]*)"', s) or ('', ''))[1]) for s in re.findall(r'<String\b[^>]*>', l[2]))))
    return sorted(R)
def toon(delen, haal, woord=None):
    """delen: [(pagina, (x, boven, breed, hoog))]. Geeft de tekst, een regel per alinea, met de y-waarde ervoor."""
    for p, vak in delen:
        R = lijnen(p, vak, haal); print(f'\n=== {p} x={vak[0]} breed={vak[2]} y={vak[1]}-{vak[1] + vak[3]}')
        if not R: continue
        links = sorted(r[1] for r in R)[len(R) // 4]; stap = sorted(b[0] - a[0] for a, b in zip(R, R[1:]))[len(R) // 2] if len(R) > 2 else 40; uit = ''; begin = R[0][0]; vorig = None
        for r in R:
            wit = vorig is not None and r[0] - vorig > 1.45 * stap
            if uit and (wit or r[1] > links + 14 and r[3] > .35 * vak[2]):
                print(f'{begin:.0f}: {uit}'); uit = ''; begin = r[0]
                if wit: print(f'-------- {vorig + stap:.0f}')
            uit = uit[:-1] + r[4] if uit.endswith('-') else (uit + ' ' + r[4]).strip(); vorig = r[0]
        print(f'{begin:.0f}: {uit}   [eind {R[-1][0] + R[-1][2]:.0f}]')
def main(a):
    sys.argv = sys.argv[:1]  # controleer_links leest zelf ook argumenten
    import controleer_links as cl
    if len(a) >= 3 and a[1].isdigit():
        p, x, y = a[0].split('urn=')[-1], int(a[1]), int(a[2]); k = p.rsplit(':', 1)[0]; Z = None
        for n in re.findall(re.escape(k) + r':(a\d+):zoning"', cl.haal(k)):
            z = cl.zones(f'{k}:{n}')
            if any(q == p and any(l <= x <= l + b and t <= y <= t + h for l, t, b, h in v) for q, v in z): Z = z; print('artikel', f'{k}:{n}')
    else: Z = cl.zones(a[0].split('urn=')[-1])
    toon([(p, v) for p, l in Z or [] for v in l], cl.haal)
if __name__ == '__main__': main(sys.argv[1:])
