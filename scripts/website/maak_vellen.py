"""Knipt de pdf's van de kijkdoos, de bouwplaat en het lagenmodel in losse vellen om te downloaden: downloads/vellen/*.pdf en *.jpg.
Een JPG heeft 200 beeldpunten per inch en weet zijn eigen maat, dus hij print op ware grootte als je 100% kiest.
Maakt ook de lijsten voor de carrousels op de pagina Zelf maken: scripts/website/paginas/delen/vellen-*.html.

    python scripts/website/maak_vellen.py

Draai dit na kijkdoos.py, bouwplaat.py of karton_lagen.py.
"""
import io, pathlib, re, fitz
from PIL import Image
W = pathlib.Path(__file__).resolve().parents[2]; UIT = W / 'downloads/vellen'; UIT.mkdir(parents=True, exist_ok=True); DEEL = W / 'scripts/website/paginas/delen'
KIJK = ['Achterwand', 'Rechtermuur', 'Linkermuur', 'Voorkant met kijkgat', 'Vloer, achterste helft', 'Vloer, voorste helft', 'Plafond, voorste helft', 'Plafond, achterste helft', 'De fontein in drie lagen']
BOUW = ['voetplaat en vrouw', 'wanden en flessen', 'toonbank en flessen', 'zuiltjes, reling en ridder', 'standaards linksvoor en rechtsvoor', 'standaard linksachter, trommel en ridders', 'leeuwenschaal, wapens en reservoir']
pdf = lambda m: fitz.open(next((W / m).glob('*.pdf'))); L = pdf('lagenmodel'); n = len(L) - 2
# per manier: (bladzijde in de pdf, naam van het bestand, naam van het plaatje, titel)
SOORT = {
    'kijkdoos': [(i + 2, f'vel-{i + 1}', f'vel-{i + 1}', f'Vel {i + 1}: {t}') for i, t in enumerate(KIJK)] + [(i, f'uitleg-{i + 1}', f'uitleg-{i + 1}', f'Uitleg, bladzijde {i + 1}') for i in (0, 1)],
    'bouwplaat': [(i, f'vel-{i + 1}', f'blad-{i + 1}', f'Vel {i + 1}: {t}') for i, t in enumerate(BOUW)] + [(7, 'uitleg-1', 'uitleg-1', 'Uitleg, stap 1 tot en met 4'), (8, 'uitleg-2', 'uitleg-2', 'Uitleg, stap 5 tot en met 8')],
    'lagenmodel': [(0, 'uitleg-1', 'uitleg-1', 'Uitleg'), (1, 'uitleg-2', 'uitleg-2', 'Lijst van alle lagen')] + [(i + 2, f'vel-{i + 1}', f'vel-{i + 1}' if i < n - 1 else 'vel-figuren', f'Vel {i + 1}: lagen, karton van 3 mm' if i < n - 1 else f'Vel {i + 1}: figuren, karton van 2 mm') for i in range(n)]}
for f in UIT.glob('*'): f.unlink() # alleen wat dit script zelf maakt staat hier
tot = 0
for m, lijst in SOORT.items():
    D = pdf(m); assert len(D) == len(lijst), (m, len(D)); li = []
    for i, naam, plaat, titel in lijst:
        b = f'fontein-{m}-{naam}'; e = fitz.open(); e.insert_pdf(D, from_page=i, to_page=i); e.subset_fonts(); e.save(UIT / f'{b}.pdf', garbage=4, deflate=True)
        p = D[i].get_pixmap(dpi=200); im = Image.frombytes('RGB', (p.width, p.height), p.samples); im.save(UIT / f'{b}.jpg', quality=86, dpi=(200, 200), optimize=True)
        v = W / f'site/beelden/{m}/{plaat}.webp'
        if m == 'lagenmodel': k = im.copy(); k.thumbnail((1427, 1427), Image.LANCZOS); k.save(v, quality=84, method=6)
        w, h = Image.open(v).size; tot += sum((UIT / f'{b}.{x}').stat().st_size for x in ('pdf', 'jpg'))
        li.append(f' <li><a href="downloads/vellen/{b}.pdf" data-beeld="{v.relative_to(W).as_posix()}"><img loading="lazy" src="{v.relative_to(W).as_posix()}" width="{w}" height="{h}" alt=""><span>{titel}</span></a><p><a href="downloads/vellen/{b}.pdf" download>Download pdf</a> <a href="downloads/vellen/{b}.jpg" download>Download JPG</a></p></li>')
    (DEEL / f'vellen-{m}.html').write_text(f'<ul class="bladen-bouwplaat{" liggend" if m == "kijkdoos" else ""}">\n' + '\n'.join(li) + '\n</ul>\n', 'utf-8', newline='\n'); print(m, len(li), 'vellen')
print(round(tot / 1e6, 1), 'MB in downloads/vellen')
