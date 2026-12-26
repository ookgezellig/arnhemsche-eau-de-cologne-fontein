"""Maakt alle webpagina's, elk met dezelfde kop en voet. Gebruik: python scripts/website/bouw.py

De inhoud komt uit scripts/website/paginas/*.html, uit de Markdown-bestanden en uit PROMPTS.md (het gesprek).
Pas dus die bestanden aan en niet de html in de hoofdmap.

Eigen kleine omzetter, zodat er niets geïnstalleerd hoeft te worden (alleen Pillow, voor de beeldmaten).
Kent koppen, alinea's, lijsten, tabellen, citaten, codeblokken, beelden, links, vet, cursief en code.
"""
import datetime, html, json, pathlib, re
from PIL import Image
import zoekindex
W = pathlib.Path(__file__).resolve().parents[2]
REPO = 'https://github.com/ookgezellig/arnhemsche-eau-de-cologne-fontein'
PAGINAS = {'BOUWVERHAAL.md': 'bouwverhaal.html', 'BEVINDINGEN.md': 'bevindingen.html', 'BRONNEN.md': 'bronnen.html', 'PRINTEN.md': 'printen.html', 'PROMPTS.md': 'gesprek.html'}

def slug(k):
    return re.sub(r'[^\w\- ]', '', re.sub(r'<.*?>', '', html.unescape(k)).lower()).strip().replace(' ', '-')

def doel(u):
    p, _, a = u.partition('#')
    if p and p not in PAGINAS and '://' not in p and ((W / p).is_dir() or p.endswith(('.md', '.py'))): return f"{REPO}/{'tree' if (W / p).is_dir() else 'blob'}/main/{p.rstrip('/')}" + ('#' + a if a else '')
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


# Kop en voet, op elke pagina dezelfde
MENU = [('index.html#verhaal', 'Verhaal'), ('index.html#zaal3d', '3D-model'), ('kranten.html', 'Kranten'), ('details.html', 'Details'), ('maak.html', 'Zelf maken')]
ACHTER = [('bouwverhaal.html', 'Bouwverhaal', 'Hoe is het 3D-model gemaakt?'), ('bevindingen.html', 'Bevindingen', 'Wat weten we nu over de echte fontein?'),
          ('bronnen.html', 'Bronnen en keuzes', 'Waar berust het model op, en wat is ingevuld?'), ('gesprek.html', 'Het gesprek', 'Wat zeiden Olaf en Claude tegen elkaar?')]
ICOON = "site/beelden/logo.svg"
VANDAAG = datetime.date.today(); MAANDNAAM = 'januari februari maart april mei juni juli augustus september oktober november december'.split()
COMMONS = 'https://commons.wikimedia.org/wiki/File:De_Arnhemsche_Eau_de_Colognefabriek,_1873-1937,_Reconstructie_van_een_bedrijfsgeschiedenis_aan_de_hand_van_historische_krantenberichten._'
DEEL1, DEEL2 = COMMONS + 'Deel_1,_de_beginjaren_1873-1876_-_Arnhems_Historisch_Tijdschrift_Dec_2016_-_O.Janssen.pdf', COMMONS + 'Deel_2,_de_periode_1877-1897_-_Arnhems_Historisch_Tijdschrift_Dec_2017_-_O.Janssen.pdf'

def lijstje(items, naam):
    return ''.join(f'<li><a href="{u}"{" aria-current=page" if u == naam else ""}>{t}</a></li>' for u, t in items)

def nieuw_tabblad(h):
    """Links naar een andere site openen in een nieuw tabblad, zodat het model open blijft staan. Het pijltje en de tekst voor schermlezers staan in stijl.css."""
    return re.sub(r'<a\b(?![^>]*\btarget=)(?=[^>]*\bhref="https?://)', '<a target="_blank" rel="noopener"', h)

def frame(naam, titel, inhoud, bron, omschrijving=''):
    thuis = naam == 'index.html'; menu = [(u.replace('index.html', '') if thuis else u, t) for u, t in MENU]
    (W / naam).write_text(nieuw_tabblad(f"""<!DOCTYPE html>
<html lang="nl">
<!-- Gemaakt met scripts/website/bouw.py uit {bron}. Pas dat bestand aan, niet dit. -->
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{titel}</title>
<meta name="description" content="{html.escape(omschrijving)}">
<meta property="og:title" content="{titel}">
<meta property="og:description" content="{html.escape(omschrijving)}">
<meta property="og:type" content="website">
<link rel="icon" href="{ICOON}">
<link rel="preload" href="site/fonts/literata-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="site/stijl.css">
<script>try{{if(localStorage.getItem("letter")==="rustig")document.documentElement.classList.add("rustig")}}catch{{}}</script>
</head>
<body>
<a class="spring-naar" href="#inhoud">Naar de inhoud</a>
<header class="sitekop"><div class="maat"><a class="merk" href="index.html" title="Naar de homepage"><img src="site/beelden/logo.svg" width="56" height="60" alt="">De Arnhemsche Eau de Cologne-fontein</a><nav aria-label="Hoofdmenu"><ul>{lijstje(menu, naam)}<li class="zoekknop"><a href="zoeken.html" title="Zoeken"{" aria-current=page" if naam == "zoeken.html" else ""}><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><circle cx="10" cy="10" r="6.5"/><path d="m15 15 6 6"/></svg><span class="alleen-voor">Zoeken</span></a></li></ul></nav></div></header>
{inhoud}
<footer class="sitevoet"><div class="maat">
 <div class="voetmerk"><a href="index.html" title="Naar de homepage"><img src="site/beelden/logo.svg" width="112" height="120" alt="Logo: de fontein"><strong>De Arnhemsche Eau de Cologne-fontein</strong></a></div>
 <div><h2>De fontein</h2><ul>{lijstje(menu, naam)}</ul></div>
 <div><h2>Over de reconstructie</h2><ul>{lijstje([(u, t) for u, t, _ in ACHTER], naam)}</ul></div>
 <div><h2>Zelf verder zoeken</h2><ul><li><a href="{DEEL1}">Artikel van <span class="naam">Olaf Janssen</span>, deel 1</a></li><li><a href="{DEEL2}">Artikel van <span class="naam">Olaf Janssen</span>, deel 2</a></li><li><a href="{REPO}/blob/main/BRONNEN-UITZOEKEN.md">Bronnen die we nog zoeken</a></li><li><a href="{REPO}">Alle bestanden op GitHub</a></li></ul></div>
 <div class="slot"><p>Het onderzoek naar de fontein is van <span class="naam">Olaf Janssen</span>. Het 3D-model en deze site zijn in 2026 <a href="gesprek.html">in gesprek met Claude</a> gemaakt.</p>
 <p><strong>Rechten.</strong> Niet alles op deze site is vrij te gebruiken. Een deel is publiek domein en de artikelen van <span class="naam">Olaf Janssen</span> hebben de licentie CC BY-SA. Van enkele beelden zoeken we de rechten nog uit. <a href="bronnen.html#rechten">Bekijk eerst wat er per bron geldt</a></p>
 <p>Laatste update: <time datetime="{VANDAAG.isoformat()}">{VANDAAG.day} {MAANDNAAM[VANDAAG.month - 1]} {VANDAAG.year}</time></p>
 <p><button type="button" class="letterkeuze" aria-pressed="false">Letter zonder schreven</button></p></div>
</div></footer>
<script>{{/* oude links naar een hoofdstuk dat een ander nummer kreeg of is verhuisd */const o=decodeURIComponent(location.hash.slice(1)),m=/^\\d+-(.+)/.exec(o);if(m&&!document.getElementById(o)){{if(m[1]==="de-bezoekers-op-de-website")location.replace("bronnen.html#de-figuren-in-het-3d-model");else{{const d=[...document.querySelectorAll("[id]")].find(e=>e.id.replace(/^\\d+-/,"")===m[1]);if(d)location.replace("#"+d.id)}}}}else if(o==="hoe-zag-het-paleis-voor-volksvlijt-er-vanbinnen-uit"&&!document.getElementById(o))location.replace("bronnen.html#de-zaal-in-het-3d-model")}}</script>
<script>{{const z=new URLSearchParams(location.search).get("zoek");if(z)import("./site/markeer.js").then(m=>m.markeer(z))}}</script>
<script>{{const k=document.querySelector(".letterkeuze"),h=document.documentElement.classList,z=()=>k.setAttribute("aria-pressed",h.contains("rustig"));z();k.onclick=()=>{{const y=k.getBoundingClientRect().top;h.toggle("rustig");z();scrollBy({{top:k.getBoundingClientRect().top-y,behavior:"instant"}});try{{localStorage.setItem("letter",h.contains("rustig")?"rustig":"")}}catch{{}}}}}}</script>
</body>
</html>
"""), encoding='utf-8', newline='\n')

def achterbalk(naam):
    return '<nav class="achterbalk" aria-label="Over de reconstructie"><ul class="maat">' + ''.join(f'<li><a href="{u}"{" aria-current=page" if u == naam else ""}><strong>{t}</strong> <span>{v}</span></a></li>' for u, t, v in ACHTER) + '</ul></nav>'

def document(bron, naam):
    t = (W / bron).read_text(encoding='utf-8').replace('\r', ''); t = re.sub(r'\n\*\*Inhoud\*\*\n+(?:\d+\. .*\n)+', '\n', t)
    h, koppen = omzetten(t); titel = html.escape(re.sub(r'<.*?>', '', re.search(r'<h1[^>]*>(.*?)</h1>', h)[1]), quote=False)
    nav = '<ol>' + ''.join(f'<li><a href="#{a}">{k}</a></li>' for a, k in koppen) + '</ol>'
    balk = '' if naam == 'printen.html' else achterbalk(naam)
    frame(naam, titel, f'{balk}\n<main class="maat verhaal" id="inhoud">\n<nav aria-label="Inhoud">{nav}</nav>\n<article>\n{h}\n</article>\n</main>', bron, next((v for u, _, v in ACHTER if u == naam), ''))
    print(naam, len(koppen), 'hoofdstukken')

# Krantenberichten: dezelfde gegevens als aan de muur van de zaal, plus de berichten die alleen op de site staan
def kranten():
    lees = lambda f, k: json.loads(re.search(k + r' = (\[.*\]);?\s*$', (W / f).read_text(encoding='utf-8'), re.S)[1]) if (W / f).exists() else []
    l = lees('site/berichten.js', 'BERICHTEN') + lees('site/meer-berichten.js', 'MEER')
    for b in l:
        b['naam'] = re.search(r'([^/]+)\.jpg$', b['src'])[1]; d = b['kaart'][0].split(); MND = 'januari februari maart april mei juni juli augustus september oktober november december'.split()
        b['dag'] = (int(d[-1]), MND.index(d[1]) + 1, int(d[0])) if len(d) == 3 else (int(d[-1]), 0, 0); b.setdefault('soort', 'fontein')
    return sorted(l, key=lambda b: b['dag'])

def knipsel(m):
    naam, _, bij = m[1].partition('|'); b = next((b for b in KRANT if b['naam'] == naam), None)
    if not b: print('knipsel ontbreekt:', naam); return ''
    return f'<figure class="knipsel{" laag" if b["maat"][0] > 1.35 * b["maat"][1] else ""}"><a href="{b["src"]}" data-krant="{naam}"><img loading="lazy" src="{b["src"]}" width="{b["maat"][0]}" height="{b["maat"][1]}" alt="Krantenbericht: {html.escape(b["titel"])}"><span>Lees het hele bericht</span></a><figcaption>{bij or html.escape(b["tekst"], quote=False)} <cite>{html.escape(b["titel"], quote=False)}</cite></figcaption></figure>'

def krantbladen(_):
    return '\n'.join(f'<li><a class="blad" href="{b["src"]}" data-krant="{b["naam"]}"><img loading="lazy" src="{b["src"]}" width="{b["maat"][0]}" height="{b["maat"][1]}" alt="Krantenbericht: {html.escape(b["titel"])}"></a><div><h3>{html.escape(b["titel"], quote=False)}</h3><p>{html.escape(b["tekst"], quote=False)}</p><p><a class="knop" href="{b["src"]}" data-krant="{b["naam"]}">Lees of beluister het bericht</a></p><p class="herkomst"><a href="{b["url"]}">{html.escape(b["bij"], quote=False)}</a></p></div></li>' for b in KRANT)

def krantmuur(_):
    uit, jaar = [], None
    for b in KRANT:
        if b['dag'][0] != jaar: uit.append(('</ul></section>' if jaar else '') + f'<section class="jaar"><h2 id="j{b["dag"][0]}">{b["dag"][0]}</h2><ul>'); jaar = b['dag'][0]
        uit.append(f'<li data-soort="{b["soort"]}"{' class="laag"' if b["maat"][0] > 1.35 * b["maat"][1] else ""}><a href="{b["src"]}" data-krant="{b["naam"]}"><img loading="lazy" src="{b["src"]}" width="{b["maat"][0]}" height="{b["maat"][1]}" alt=""><strong>{html.escape(b["titel"], quote=False)}</strong><span>{html.escape(b["tekst"], quote=False)}</span></a></li>')
    return ''.join(uit) + '</ul></section>'

KRANT = []
def pagina(f):
    t = f.read_text(encoding='utf-8'); titel = re.search(r'<!-- titel: (.*?) -->', t)[1]; om = re.search(r'<!-- omschrijving: (.*?) -->', t)[1]
    t = re.sub(r'<!-- (titel|omschrijving): .*? -->\n?', '', t)
    t = re.sub(r'\{\{deel:([\w-]+)\}\}', lambda m: (f.parent / 'delen' / (m[1] + '.html')).read_text(encoding='utf-8').rstrip(), t)
    t = re.sub(r'\{\{knipsel:(.*?)\}\}', knipsel, t); t = re.sub(r'\{\{krantbladen\}\}', krantbladen, t); t = re.sub(r'\{\{krantmuur\}\}', krantmuur, t)
    # onderdelen die nog in de maak zijn verschijnen pas als hun bestand er is
    t = re.sub(r'<!--als (\S+)-->(.*?)<!--/als-->', lambda m: m[2] if (W / m[1]).exists() else '', t, flags=re.S)
    t = t.replace('{{aantal}}', str(len(KRANT))).replace('{{deel1}}', DEEL1).replace('{{deel2}}', DEEL2).replace('{{repo}}', REPO)
    for s in set(re.findall(r'(?:src|href)="((?!https?:|#|data:|mailto:)[^"#?]+)', t)):
        if not (W / s).exists() and s not in KLAAR: print(f.name, 'verwijst naar iets dat er niet is:', s)
    frame(f.name, titel, t.strip(), 'scripts/website/paginas/' + f.name, om); print(f.name)
KLAAR = {'zoeken.html', 'index.html', 'kranten.html', 'details.html', 'maak.html', *PAGINAS.values()}

# Het gesprek, uit PROMPTS.md, als berichten onder elkaar
def klikbaar(t):
    """Maakt kale webadressen klikbaar in al veilig gemaakte tekst; adressen van de eigen computer niet."""
    def f(m):
        u = m[0]; eind = ''
        while u[-1] in '.,;:!?)\'"*`' or u.endswith('&quot;') or u.endswith('&gt;'):
            k = 6 if u.endswith('&quot;') else 4 if u.endswith('&gt;') else 1
            if u[-1] == ')' and u.count('(') >= u.count(')'): break
            u, eind = u[:-k], u[-k:] + eind
        return m[0] if re.match(r'https?://(localhost|127\.)', u) else f'<a href="{u}">{u}</a>{eind}'
    return re.sub(r'https?://[^\s<>"]+', f, t)

def buiten_links(h):
    """Past klikbaar() toe op de tekst tussen de tags, maar niet in bestaande links of code."""
    uit, diep = [], 0
    for d in re.split(r'(<[^>]+>)', h):
        if d.startswith('<'):
            if re.match(r'<(a|code|pre)\b', d): diep += 1
            elif re.match(r'</(a|code|pre)>', d): diep -= 1
            uit.append(d)
        else: uit.append(d if diep else klikbaar(d))
    return ''.join(uit)

def gesprek():
    r = (W / 'PROMPTS.md').read_text(encoding='utf-8').replace('\r', ''); uit, n, dagen = [], 0, []
    kop = re.compile(r'^(?:## (\d\d-\d\d-\d{4})|### Prompt (\d+) \((\d\d:\d\d)\)|\*\*(Claude|Keuzes van Olaf)\*\* \((\d\d:\d\d)\))$', re.M); k = list(kop.finditer(r))
    MND = 'januari februari maart april mei juni juli augustus september oktober november december'.split()
    for i, m in enumerate(k):
        t = r[m.end():k[i + 1].start() if i + 1 < len(k) else len(r)].strip(); beelden = ''
        if m[1]:
            d, md, j = map(int, m[1].split('-')); dag = f'{d} {MND[md - 1]} {j}'; dagen.append((m[1], dag)); uit.append(f'<h2 id="d{m[1]}">{dag}</h2>'); continue
        if m[2]:
            n += 1; t = '\n'.join(q[1:].strip() if q.startswith('>') else q for q in t.split('\n'))
            blok = [a.strip() for a in re.split(r'\n\s*\n', t) if a.strip()]; foto = [re.fullmatch(r'!\[(.*?)\]\((\S+?)\)', a) for a in blok]
            for f in filter(None, foto):
                with Image.open(W / f[2]) as im: b_, h_ = im.size
                beelden += f'<a href="{f[2]}" data-titel="Meegestuurd door Olaf"><img loading="lazy" src="{f[2]}" width="{b_}" height="{h_}" alt="{html.escape(f[1])}"></a>'
            h = ''.join(f'<p class="plaatje">{html.escape(a.strip("*[]").replace("afbeelding", "Afbeelding", 1))}</p>' if a.startswith('*[afbeelding') else f'<p>{klikbaar(html.escape(a, quote=False))}</p>' for a, f in zip(blok, foto) if not f)
            wie, tijd, soort, id_ = 'Olaf', m[3], 'olaf', f' id="p{m[2]}"'
        else:
            h, _ = omzetten(t); h = buiten_links(h); h = re.sub(r'<h[1-4][^>]*>(.*?)</h[1-4]>', r'<p><strong>\1</strong></p>', h); wie, tijd, soort, id_ = m[4], m[5], 'claude' if m[4] == 'Claude' else 'olaf keus', ''
        lang = len(re.sub(r'<.*?>', '', h)) > 900
        uit.append(f'<article class="bericht {soort}{" lang" if lang else ""}"{id_}><h3>{wie} <time>{tijd}</time></h3>{f'<section class="beelden">{beelden}</section>' if beelden else ""}<div>{h}</div></article>')
    tel = sum('class="bericht claude' in u for u in uit)
    kopje = f'<div class="paginakop"><div class="maat"><h1>Het gesprek</h1><p>Zo is deze reconstructie gemaakt: Olaf sprak in wat hij wilde, Claude antwoordde en bouwde. Alles staat er letterlijk, {n} berichten van Olaf en {tel} van Claude. Spraakherkenning maakt fouten: “Kuipers” is bijvoorbeeld Cuypers.</p></div></div>'
    sprong = '<p class="dagen">Spring naar ' + ' '.join(f'<a href="#d{a}">{d}</a>' for a, d in dagen) + '</p>'
    js = """<script>
for (const b of document.querySelectorAll('.bericht.lang')) { const k = document.createElement('button'); b.classList.add('dicht'); k.type = 'button'; k.textContent = 'Lees verder'; k.setAttribute('aria-expanded', false); k.onclick = () => { const d = b.classList.toggle('dicht'); k.textContent = d ? 'Lees verder' : 'Inklappen'; k.setAttribute('aria-expanded', !d); if (d) b.scrollIntoView({ block: 'nearest' }) }; b.append(k) }
{ const d = location.hash.match(/^#(p\\d+)/), a = d && document.getElementById(d[1]); if (a) for (const b of [a, a.nextElementSibling]) b?.classList.contains('dicht') && b.querySelector('button')?.click() } // vanuit de zoekresultaten: meteen helemaal open
document.querySelector('#alleen').onchange = e => document.querySelector('.chat').classList.toggle('alleen', e.target.checked);
</script>
<script type="module">
import { platen } from './site/platen.js';
platen('.beelden a');
</script>"""
    frame('gesprek.html', 'Het gesprek', f'{achterbalk("gesprek.html")}\n{kopje}\n<main class="chat" id="inhoud"><div class="chatbalk">{sprong}<label><input type="checkbox" id="alleen"> Toon alleen Olaf</label></div>\n' + '\n'.join(uit) + f'\n</main>\n{js}', 'PROMPTS.md', 'Het hele gesprek tussen Olaf Janssen en Claude waarin de fontein is nagebouwd')
    print('gesprek.html', n, 'berichten van Olaf,', tel, 'van Claude')

if __name__ == '__main__':
    KRANT[:] = kranten()
    for f in sorted((W / 'scripts/website/paginas').glob('*.html')): pagina(f)
    for b, n in PAGINAS.items():
        if n != 'gesprek.html': document(b, n) if (W / b).exists() else print('nog niet klaar:', b)
    gesprek()
    zoekindex.maak(KRANT, [DEEL1, DEEL2])
