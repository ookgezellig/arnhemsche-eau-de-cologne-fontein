"""Maakt het logo als drukbestand: de fontein, de tekst, en die twee samen met de tekst gecentreerd eronder.

    pip install fonttools brotli skia-pathops uharfbuzz
    python scripts/website/maak_logo.py

Alles wordt één vorm in één kleur. Lijnen zijn vlakken en letters zijn vormen, dus een drukker heeft het lettertype niet nodig.
Schrijft logo/*.svg en site/logovorm.js. De pagina Zelf maken kleurt die vormen en maakt er SVG, PDF, PNG en JPG van.
"""
import io, json, re
from pathlib import Path
import pathops, uharfbuzz as hb
from fontTools.pens.basePen import BasePen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
W = Path(__file__).resolve().parents[2]; UIT = W / 'logo'; UIT.mkdir(exist_ok=True); KLEUR = '#dcb863'
NAAM = {'logo': 'arnhemsche-eau-de-cologne-fontein-logo', 'tekst': 'arnhemsche-eau-de-cologne-fontein-tekst', 'samen': 'arnhemsche-eau-de-cologne-fontein-logo-met-tekst'}

def fontein():
    "site/beelden/logo.svg als één vorm; de streken worden vlakken"
    t = (W / 'site/beelden/logo.svg').read_text('utf-8'); P = pathops.Path()
    for m in re.finditer(r'<(circle|path)([^>]*)/>', t):
        a = dict(re.findall(r'([\w-]+)="([^"]*)"', m[2])); p = pathops.Path(); pen = p.getPen()
        if m[1] == 'circle': x, y, r = (float(a[k]) for k in ('cx', 'cy', 'r')); parse_path(f'M{x - r} {y}A{r} {r} 0 1 1 {x + r} {y}A{r} {r} 0 1 1 {x - r} {y}Z', pen)
        else: parse_path(a['d'], pen)
        if a.get('fill-rule') == 'evenodd': p.fillType = pathops.FillType.EVEN_ODD
        if a.get('fill') == 'none' or 'M17.600' in a.get('d', ''): p.stroke(1.5, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 4); p.convertConicsToQuads(.001)
        p.simplify(); P = pathops.op(P, p, pathops.PathOp.UNION)
    return P

def letters(regels, maat, regelhoogte):
    "de tekst in Besley, halfvet, elke regel gecentreerd rond x = 0"
    f = instantiateVariableFont(TTFont(W / 'site/fonts/besley-latin-wght-normal.woff2'), {'wght': 600}); f.flavor = None; b = io.BytesIO(); f.save(b)
    font = hb.Font(hb.Face(b.getvalue())); k = maat / f['head'].unitsPerEm; gs = f.getGlyphSet(); P = pathops.Path()
    for i, r in enumerate(regels):
        buf = hb.Buffer(); buf.add_str(r); buf.guess_segment_properties(); hb.shape(font, buf); x = -sum(p.x_advance for p in buf.glyph_positions) / 2
        for g, p in zip(buf.glyph_infos, buf.glyph_positions):
            q = pathops.Path(); gs[f.getGlyphName(g.codepoint)].draw(q.getPen(glyphSet=gs)); q.simplify()
            P = pathops.op(P, q.transform(k, 0, 0, -k, (x + p.x_offset) * k, i * regelhoogte), pathops.PathOp.UNION); x += p.x_advance
    return P

class Pen(BasePen):
    "alleen M, L, C en Z, in hele getallen, zodat ook de pdf er makkelijk van te maken is"
    def __init__(self, dx, dy): super().__init__(None); self.uit = []; self.n = lambda *l: ' '.join(f'{round(x + dx)} {round(y + dy)}' for x, y in l)
    def _moveTo(self, p): self.uit.append('M' + self.n(p))
    def _lineTo(self, p): self.uit.append('L' + self.n(p))
    def _curveToOne(self, *l): self.uit.append('C' + self.n(*l))
    def _closePath(self): self.uit.append('Z')
def pad(P, dx, dy): pen = Pen(dx, dy); P.draw(pen); return ''.join(pen.uit)

REGELS = ['De Arnhemsche Eau', 'de Cologne-fontein']; L = fontein().transform(50, 0, 0, 50, 0, 0); T = letters(REGELS, 530, 610); uit = {}
def zet(id_, delen):
    P = pathops.Path()
    for d in delen: P = pathops.op(P, d, pathops.PathOp.UNION)
    x0, y0, x1, y1 = P.bounds; b, h = round(x1 - x0), round(y1 - y0); d = pad(P, -x0, -y0); uit[id_] = {'naam': NAAM[id_], 'b': b, 'h': h, 'd': d}
    (UIT / f'{NAAM[id_]}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {b} {h}" width="{b / 20}mm" height="{h / 20}mm"><title>De Arnhemsche Eau de Cologne-fontein</title><path fill="{KLEUR}" d="{d}"/></svg>\n', encoding='utf-8', newline='\n'); print(id_, b, h, len(d))
zet('logo', [L]); zet('tekst', [T])
lx0, _, lx1, ly1 = L.bounds; _, ty0, _, _ = T.bounds
zet('samen', [L.transform(1, 0, 0, 1, -(lx0 + lx1) / 2, 0), T.transform(1, 0, 0, 1, 0, ly1 + 330 - ty0)])
(W / 'site/logovorm.js').write_text('// Gemaakt door scripts/website/maak_logo.py\nexport const LOGO = ' + json.dumps(uit, ensure_ascii=False) + ';\n', encoding='utf-8', newline='\n')
