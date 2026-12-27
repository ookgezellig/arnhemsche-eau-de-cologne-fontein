"""Maakt de beelden bij BOUWVERHAAL-SITE.md, in beelden/bouwverhaal/.

    python scripts/website/maak_bouwverhaalbeelden.py <map met de paginascan en tekstherkenning van MMKB08:000086642:mpeg21:p001>

De gekleurde vakken zijn dezelfde als bij het controleren. De map mag leeg zijn: wat ontbreekt, wordt bij de KB opgehaald.
"""
import json, re, sys, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw
W = Path(__file__).resolve().parents[2]; UIT = W / 'beelden/bouwverhaal'; UIT.mkdir(exist_ok=True); sys.path.insert(0, str(W / 'scripts/kranten')); Image.MAX_IMAGE_PIXELS = None
from knip_berichten import ALTO, BERICHTEN, KB
KLEUR = ((255, 220, 0, 80), (0, 160, 255, 80), (255, 60, 120, 80)); WIT, ROZE = (255, 255, 255), (214, 0, 98)
def woorden(scan, naam, breed, deel=None):
    """een scan met om elk voorgelezen woord een gekleurd vak"""
    i = Image.open(W / scan).convert('RGB'); f = max(1, 2 * breed / i.width) if deel is None else 1; i = i.resize((round(i.width * f), round(i.height * f))) if f > 1 else i; t = ImageDraw.Draw(i, 'RGBA')
    for n, v in enumerate(json.loads((W / f'site/geluid/plek-{naam}.json').read_text('utf-8'))):
        for x, y, w, h in v or []: t.rectangle([x * i.width / 1e4, y * i.height / 1e4, (x + w) * i.width / 1e4, (y + h) * i.height / 1e4], fill=KLEUR[n % 3])
    if deel: i = i.crop(tuple(round(d * s) for d, s in zip(deel, i.size * 2)))
    return i.resize((breed, round(i.height * breed / i.width)), Image.LANCZOS)
def naast(L, wit=16):
    v = Image.new('RGB', (sum(i.width for i in L) + wit * (len(L) - 1), max(i.height for i in L)), WIT); x = 0
    for i in L: v.paste(i, (x, 0)); x += i.width + wit
    return v
def bewaar(i, n): i.save(UIT / f'{n}.webp', quality=78, method=6); print(n, i.size, (UIT / f'{n}.webp').stat().st_size // 1000, 'kB')
A = ('1844-geboorteakte-starke', '1845-geboorteakte-van-den-bergh', '1846-geboorteakte-verwaaijen')
bewaar(naast([woorden(f'bronnen/archief/{n}.jpg', n, b) for n, b in zip(A, (480, 620, 620))]), 'woordvakken-geboorteakten')
bewaar(woorden(f'bronnen/archief/{A[2]}.jpg', A[2], 1400, (.03, .04, .98, .4)), 'woordvakken-dichtbij')
# de krantenpagina met de regels van de tekstherkenning, en ernaast de uitsnede
naam = '1875-11-09-arnhemsche-courant'; p = BERICHTEN[naam][0][0]; M = Path(sys.argv[1]); s = M / (re.sub(':', '_', p) + '.jpg'); a = s.with_suffix('.alto')
for f, u in ((s, KB % p), (a, ALTO % p)):
    if not f.exists(): f.write_bytes(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'fonteinonderzoek/1.0'}), timeout=60).read())
i = Image.open(s).convert('RGB'); alto = a.read_text('utf-8'); b = int(re.search(r'<Page[^>]* WIDTH="(\d+)"', alto)[1]); i = i.resize((1500, round(i.height * 1500 / i.width)), Image.LANCZOS); f = 1500 / b; t = ImageDraw.Draw(i, 'RGBA'); V = [v for _, v in BERICHTEN[naam]]
for r in re.findall(r'<TextLine\b[^>]*>', alto):
    x, y, w, h = (float(re.search(rf'\b{k}="([-\d.]+)', r)[1]) for k in ('HPOS', 'VPOS', 'WIDTH', 'HEIGHT'))
    if not any(vx <= x + w / 2 <= vx + vb and y0 <= y + h / 2 <= y1 for vx, y0, y1, vb in V): t.rectangle([x * f, y * f, (x + w) * f, (y + h) * f], fill=(0, 160, 255, 50))
for vx, y0, y1, vb in V: t.rectangle([vx * f, y0 * f, (vx + vb) * f, y1 * f], fill=(214, 0, 98, 24)); t.rectangle([vx * f - 12, y0 * f - 10, (vx + vb) * f + 12, y1 * f + 10], outline=ROZE, width=7)
u = Image.open(W / f'bronnen/kranten/{naam}.jpg').convert('RGB'); h = 1500; i = i.resize((round(i.width * h / i.height), h), Image.LANCZOS); u = u.resize((round(u.width * h / u.height), h), Image.LANCZOS)
bewaar(naast([i, u], 40), 'van-krantenpagina-naar-uitsnede')
bewaar(woorden('bronnen/kranten/1863-07-13-nieuw-amsterdamsch-handels-en-effectenblad.jpg', '1863-07-13-nieuw-amsterdamsch-handels-en-effectenblad', 1000), 'woordvakken-krant')
