"""Maakt webpagina's van de Markdown-bestanden. Gebruik: python scripts/website/bouw.py

Eigen kleine omzetter, zodat er niets geïnstalleerd hoeft te worden (alleen Pillow, voor de beeldmaten).
Kent koppen, alinea's, lijsten, tabellen, citaten, codeblokken, beelden, links, vet, cursief en code.
"""
import html, pathlib, re
from PIL import Image
W = pathlib.Path(__file__).resolve().parents[2]
PAGINAS = {'BOUWVERHAAL.md': 'bouwverhaal.html', 'BEVINDINGEN.md': 'bevindingen.html', 'BRONNEN.md': 'bronnen.html'}

def slug(k):
    return re.sub(r'[^\w\- ]', '', re.sub(r'<.*?>', '', html.unescape(k)).lower()).strip().replace(' ', '-')

def doel(u):
    p, _, a = u.partition('#')
    return PAGINAS.get(p, p) + ('#' + a if a else '')

def zin(t):
    code = []
    t = re.sub(r'`([^`]+)`', lambda m: code.append(m[1]) or f'\0{len(code) - 1}\0', t)
    t = html.escape(t, quote=False)
    t = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', lambda m: f'<img loading="lazy" src="{m[2]}" alt="{m[1]}">', t)
    t = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', lambda m: f'<a href="{doel(m[2])}">{m[1]}</a>', t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'(?<![\w*])[*_](?!\s)([^*_]+?)[*_](?![\w*])', r'<em>\1</em>', t)
    return re.sub('\0(\\d+)\0', lambda m: '<code>' + html.escape(code[int(m[1])], quote=False) + '</code>', t)

def lijst(r):
    """Lijst met inspringing, r = [(diepte, soort, tekst)]"""
    uit, stapel = [], []
    for d, s, t in r:
        while stapel and d < stapel[-1][0]: uit.append(f'</li></{stapel.pop()[1]}>')
        if stapel and d == stapel[-1][0]: uit.append('</li>')
        else: stapel.append((d, s)); uit.append(f'<{s}>')
        uit.append('<li>' + zin(t))
    while stapel: uit.append(f'</li></{stapel.pop()[1]}>')
    return ''.join(uit)

def omzetten(t):
    r, uit, i, koppen = t.replace('\r', '').split('\n'), [], 0, []
    punt = re.compile(r'^(\s*)([-*]|\d+\.)\s+(.*)')
    while i < len(r):
        s = r[i]
        if not s.strip(): i += 1; continue
        if s.startswith('```'):
            j = i + 1
            while j < len(r) and not r[j].startswith('```'): j += 1
            uit.append('<pre class="rol"><code>' + html.escape('\n'.join(r[i+1:j])) + '</code></pre>'); i = j + 1; continue
        if m := re.match(r'^(#{1,4})\s+(.*)', s):
            n, k = len(m[1]), zin(m[2]); uit.append(f'<h{n} id="{slug(k)}">{k}</h{n}>')
            if n == 2: koppen.append((slug(k), k))
            i += 1; continue
        if m := re.fullmatch(r'\s*!\[([^\]]*)\]\(([^)]+)\)\s*', s):
            f = W / m[2]; mt = ' width="{}" height="{}"'.format(*Image.open(f).size) if f.exists() and f.suffix != '.svg' else ''
            if not f.exists(): print('ontbreekt:', m[2])
            a = html.escape(m[1]); uit.append(f'<figure><a href="{m[2]}"><img loading="lazy" src="{m[2]}"{mt} alt="{a}"></a><figcaption>{a}</figcaption></figure>'); i += 1; continue
        if s.startswith('|') and i + 1 < len(r) and re.match(r'^\|[\s:|-]+\|?\s*$', r[i+1]):
            cel = lambda q: [zin(c.strip()) for c in q.strip().strip('|').split('|')]
            k = cel(s); i += 2; b = []
            while i < len(r) and r[i].startswith('|'): b.append(cel(r[i])); i += 1
            h = '<tr>' + ''.join(f'<th scope="col">{c}</th>' for c in k) + '</tr>' if any(k) else ''
            uit.append('<div class="rol"><table>' + h + ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in q) + '</tr>' for q in b) + '</table></div><br>'); continue
        if punt.match(s):
            l = []
            while i < len(r) and r[i].strip():
                if m := punt.match(r[i]): l.append([len(m[1]), 'ol' if m[2][0].isdigit() else 'ul', m[3]])
                else: l[-1][2] += ' ' + r[i].strip()
                i += 1
            uit.append(lijst(l)); continue
        if s.startswith('>'):
            q = []
            while i < len(r) and r[i].startswith('>'): q.append(r[i][1:].strip()); i += 1
            uit.append('<blockquote><p>' + zin(' '.join(q)) + '</p></blockquote>'); continue
        if re.fullmatch(r'\s*(-{3,}|\*{3,})\s*', s): uit.append('<hr>'); i += 1; continue
        p = []
        while i < len(r) and r[i].strip() and not re.match(r'^(#{1,4}\s|```|\||>)', r[i]) and not (p and punt.match(r[i])): p.append(r[i].strip()); i += 1
        if not p: p = [r[i]]; i += 1
        uit.append('<p>' + zin(' '.join(p)) + '</p>')
    return '\n'.join(uit), koppen

def pagina(bron, naam):
    h, koppen = omzetten((W / bron).read_text(encoding='utf-8'))
    titel = html.escape(re.sub(r'<.*?>', '', re.search(r'<h1[^>]*>(.*?)</h1>', h)[1]), quote=False)
    nav = '<ol>' + ''.join(f'<li><a href="#{a}">{k}</a></li>' for a, k in koppen) + '</ol>'
    andere = ' '.join(f'<a href="{n}">{t}</a>' for n, t in (('bouwverhaal.html', 'Bouwverhaal'), ('bevindingen.html', 'Bevindingen'), ('bronnen.html', 'Bronnen')) if n != naam)
    (W / naam).write_text(f'''<!DOCTYPE html>
<html lang="nl">
<!-- Gemaakt met scripts/website/bouw.py uit {bron}. Pas dat bestand aan, niet dit. -->
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{titel}</title>
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' fill='%233a1613'/%3E%3Cpath d='M5 9h22q-2 9-9 9v5h4v3H10v-3h4v-5Q7 18 5 9z' fill='%23dcb863'/%3E%3C/svg%3E">
<link rel="stylesheet" href="site/stijl.css">
</head>
<body>
<header class="kruim"><div class="maat"><a href="index.html">Naar de fontein</a><span>{andere}</span></div></header>
<main class="maat verhaal">
<nav aria-label="Inhoud">{nav}</nav>
<article>
{h}
</article>
</main>
<footer><div class="maat"><p>Onderzoek: Olaf Janssen. 3D-model en site gemaakt in gesprek met Claude, 2026.</p></div></footer>
</body>
</html>
''', encoding='utf-8', newline='\n')
    print(naam, len(koppen), 'hoofdstukken')

for b, n in PAGINAS.items():
    if (W / b).exists(): pagina(b, n)
    else: print('nog niet klaar:', b)
