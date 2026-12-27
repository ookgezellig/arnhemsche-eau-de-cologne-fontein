"""Maakt alle webpagina's, elk met dezelfde kop en voet. Gebruik: python scripts/website/bouw.py

De inhoud komt uit scripts/website/paginas/*.html, uit de Markdown-bestanden en uit PROMPTS.md (het gesprek).
Pas dus die bestanden aan en niet de html in de hoofdmap.

Eigen kleine omzetter, zodat er niets geïnstalleerd hoeft te worden (alleen Pillow, voor de beeldmaten).
Kent koppen, alinea's, lijsten, tabellen, citaten, codeblokken, beelden, links, vet, cursief en code.
"""
import ast, datetime, html, json, pathlib, re, urllib.parse
from PIL import Image
import zoekindex
W = pathlib.Path(__file__).resolve().parents[2]
REPO = 'https://github.com/ookgezellig/arnhemsche-eau-de-cologne-fontein'
PAGINAS = {'BOUWVERHAAL-SITE.md': 'bouwverhaal-site.html', 'BOUWVERHAAL.md': 'bouwverhaal.html', 'BEVINDINGEN.md': 'bevindingen.html', 'BRONNEN.md': 'bronnen.html', 'PRINTEN.md': 'printen.html', 'PROMPTS.md': 'gesprek.html'}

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
            uit.append('<pre class="rol" tabindex="0" role="group" aria-label="Code"><code>' + html.escape('\n'.join(r[i+1:j])) + '</code></pre>'); i = j + 1; continue
        if m := re.match(r'^(#{1,4})\s+(.*)', s):
            n, k = len(m[1]), zin(m[2]); uit.append(f'<h{n} id="{slug(k)}">' + k.replace('3D-model', '<span class="heel">3D-model</span>') + f'</h{n}>')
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
            h = '<tr>' + ''.join(f'<th scope="col">{c}</th>' if c.strip() else '<td></td>' for c in k) + '</tr>' if any(k) else ''
            uit.append('<div class="rol" tabindex="0" role="group" aria-label="Tabel"><table>' + h + ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in q) + '</tr>' for q in b) + '</table></div><br>'); continue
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
MENU = [('index.html#verhaal', 'Verhaal'), ('index.html#zaal3d', '3D-model'), ('tijdlijn.html', 'Tijdlijn'), ('maak.html', 'Zelf maken'), ('index.html#achtergrond', '<span class="breed">Achtergrond</span><span class="smal">Meer</span>')]
HOOFDSTUKKEN = [('voor.html', 'Voor de fontein', '1872 tot 1875'), ('index.html#verhaal', 'De fontein', '1875 tot 1879'), ('na.html', 'Na de fontein', '1880 tot 1937')]
ONDER = {'index.html': 1, 'starke.html': 1, 'brieven.html': 1, 'voor.html': 0, 'na.html': 2, 'rechtszaken.html': 2} # bij welk hoofdstuk een pagina hoort
ACHTER = [('bouwverhaal-site.html', 'Bouwverhaal site', 'Hoe zijn het onderzoek en de site gemaakt?'), ('bouwverhaal.html', 'Bouwverhaal 3D-model', 'Hoe is de fontein nagebouwd?'), ('bevindingen.html', 'Bevindingen', 'Wat weten we nu over de echte fontein?'),
          ('bronnen.html', 'Bronnen en keuzes', 'Waar berust het model op, en wat is ingevuld?'), ('gesprek.html', 'Het gesprek', 'Wat zeiden Olaf en Claude tegen elkaar?')]
VOET = [('Het verhaal', [(u, t) for u, t, _ in HOOFDSTUKKEN] + [('tijdlijn.html', 'Tijdlijn')]),
        ('Uitgelicht', [('starke.html', 'Pieter Menso Starke'), ('brieven.html', 'De brieven aan de koning'), ('rechtszaken.html', 'De rechtszaken')]),
        ('De fontein in 3D', [('index.html#zaal3d', '3D-model'), ('maak.html', 'Zelf maken'), ('details.html', 'Details en maten'), ('adressen.html', 'Webadressen')]),
        ('Het onderzoek', [('bevindingen.html', 'Bevindingen'), ('bronnen.html', 'Bronnen en keuzes'), ('DEEL1', 'Artikel van <span class="naam">Olaf Janssen</span>, deel 1'), ('DEEL2', 'Artikel van <span class="naam">Olaf Janssen</span>, deel 2'), (REPO + '/blob/main/BRONNEN-UITZOEKEN.md', 'Bronnen die we nog zoeken')]),
        ('Over deze site', [('bouwverhaal-site.html', 'Hoe de site is gemaakt'), ('bouwverhaal.html', 'Hoe het 3D-model is gemaakt'), ('gesprek.html', 'Het gesprek met Claude'), ('toegankelijk.html', 'Toegankelijkheid'), (REPO, 'Alle bestanden op GitHub')])]
ICOON = "site/beelden/logo.svg"
VANDAAG = datetime.date.today(); MAANDNAAM = 'januari februari maart april mei juni juli augustus september oktober november december'.split()
COMMONS = 'https://commons.wikimedia.org/wiki/File:De_Arnhemsche_Eau_de_Colognefabriek,_1873-1937,_Reconstructie_van_een_bedrijfsgeschiedenis_aan_de_hand_van_historische_krantenberichten._'
DEEL1, DEEL2 = COMMONS + 'Deel_1,_de_beginjaren_1873-1876_-_Arnhems_Historisch_Tijdschrift_Dec_2016_-_O.Janssen.pdf', COMMONS + 'Deel_2,_de_periode_1877-1897_-_Arnhems_Historisch_Tijdschrift_Dec_2017_-_O.Janssen.pdf'

def lijstje(items, naam):
    return ''.join(f'<li><a href="{u}"{" aria-current=page" if u == naam else ""}>{t}</a></li>' for u, t in items)

def nieuw_tabblad(h):
    """Links naar een andere site openen in een nieuw tabblad, zodat het model open blijft staan. Het pijltje en de tekst voor schermlezers staan in stijl.css."""
    return re.sub(r'<a\b(?![^>]*\btarget=)(?=[^>]*\bhref="https?://)', '<a target="_blank" rel="noopener"', h)

def in_hoofddeel(h):
    """Zet de kop met de titel (en op de homepage het 3D-model) ook in <main>, zodat een schermlezer met een sprong bij de titel is."""
    return re.sub(r'(<div class="(?:paginakop|scherm)"[^>]*>.*?)<main id="inhoud"([^>]*)>(.*?)</main>', r'<main id="inhoud">\n\1<div\2>\3</div>\n</main>', h.replace('<main class="chat" id="inhoud">', '<main id="inhoud" class="chat">'), count=1, flags=re.S)

def bronpunten(t):
    """Staan er in een tabelvak alleen losse links achter elkaar, dan wordt dat een lijst met punten. Links die uit een cijfer bestaan blijven naast elkaar."""
    A = r'<a [^>]*>(?:(?!</a>).)*</a>'
    def f(m):
        l = re.findall(A, m[1])
        if any(len(re.sub('<[^>]+>', '', a)) < 4 for a in l): return m[0]
        return '<td><ul class="bronpunten">' + ''.join(f'<li>{a}</li>' for a in l) + '</ul></td>'
    return re.sub(rf'<td>\s*({A}(?:(?:,| en|, en|;)\s+{A})+)\.?\s*</td>', f, t)

def frame(naam, titel, inhoud, bron, omschrijving=''):
    inhoud = bronpunten(inhoud)
    inhoud = in_hoofddeel(inhoud)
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
<header class="sitekop"><div class="maat"><a class="merk" href="index.html" title="Naar de homepage"><img src="site/beelden/logo.svg" width="56" height="60" alt="">De Arnhemsche Eau de Cologne-fontein</a><nav aria-label="Hoofdmenu"><ul>{lijstje(menu, naam)}<li class="zoekknop"><a href="zoeken.html" title="Zoeken"{" aria-current=page" if naam == "zoeken.html" else ""}><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><circle cx="10" cy="10" r="6.5"/><path d="m15 15 6 6"/></svg><span class="alleen-voor">Zoeken</span></a></li></ul></nav><button type="button" class="naareind" aria-label="Naar de onderkant van de pagina" title="Naar de onderkant van de pagina"><svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v13m-6-6 6 6 6-6M4 21h16"/></svg></button></div></header>
{inhoud}
<footer class="sitevoet" id="voet" tabindex="-1"><div class="maat">
 <div class="voetmerk"><a href="index.html" title="Naar de homepage"><img src="site/beelden/logo.svg" width="112" height="120" alt="Logo: de fontein"><strong>De Arnhemsche Eau de Cologne-fontein</strong></a></div>
 <nav class="voetlinks" aria-label="Alle pagina's">{''.join(f'<div><h2>{k}</h2><ul>{lijstje([({"DEEL1": DEEL1, "DEEL2": DEEL2}.get(u, u), t) for u, t in l], naam)}</ul></div>' for k, l in VOET)}</nav>
 <div class="slot"><p>Het onderzoek naar de fontein is van <span class="naam">Olaf Janssen</span>. Het 3D-model en deze site zijn in 2026 <a href="gesprek.html">in gesprek met Claude</a> gemaakt.</p>
 <p><strong>Rechten.</strong> Niet alles op deze site is vrij te gebruiken. Een deel is publiek domein en de artikelen van <span class="naam">Olaf Janssen</span> hebben de licentie CC BY-SA. Van enkele beelden zoeken we de rechten nog uit. <a href="bronnen.html#rechten">Bekijk eerst wat er per bron geldt</a></p>
 <p>Laatste update: <time datetime="{VANDAAG.isoformat()}">{VANDAAG.day} {MAANDNAAM[VANDAAG.month - 1]} {VANDAAG.year}</time></p>
 <p><button type="button" class="letterkeuze" aria-pressed="false">Letter zonder schreven</button></p></div>
</div></footer>
<script>{{/* oude links naar een hoofdstuk dat een ander nummer kreeg of is verhuisd */const o=decodeURIComponent(location.hash.slice(1)),m=/^\\d+-(.+)/.exec(o);if(m&&!document.getElementById(o)){{if(m[1]==="de-bezoekers-op-de-website")location.replace("bronnen.html#de-figuren-in-het-3d-model");else{{const d=[...document.querySelectorAll("[id]")].find(e=>e.id.replace(/^\\d+-/,"")===m[1]);if(d)location.replace("#"+d.id)}}}}else if(o==="hoe-zag-het-paleis-voor-volksvlijt-er-vanbinnen-uit"&&!document.getElementById(o))location.replace("bronnen.html#de-zaal-in-het-3d-model")}}</script>
<script type="module">import {{ laadblok }} from "./site/laadblok.js";document.querySelectorAll("main img[src]").forEach(laadblok)</script>
<script>{{const z=new URLSearchParams(location.search).get("zoek");if(z)import("./site/markeer.js").then(m=>m.markeer(z))}}</script>
<script>{{const k=document.querySelector(".letterkeuze"),h=document.documentElement.classList,z=()=>k.setAttribute("aria-pressed",h.contains("rustig"));z();k.onclick=()=>{{const y=k.getBoundingClientRect().top;h.toggle("rustig");z();scrollBy({{top:k.getBoundingClientRect().top-y,behavior:"instant"}});try{{localStorage.setItem("letter",h.contains("rustig")?"rustig":"")}}catch{{}}}}}}</script>
<script>{{const k=document.querySelector(".naareind"),v=document.getElementById("voet"),e=document.documentElement,laag=()=>scrollY>200&&scrollY+innerHeight>=v.offsetTop+Math.min(200,v.offsetHeight/2);let op=false;const zet=()=>{{if(laag()===op)return;op=!op;k.classList.toggle("op",op);k.title=op?"Terug naar boven":"Naar de onderkant van de pagina";k.setAttribute("aria-label",k.title)}};addEventListener("scroll",zet,{{passive:true}});k.onclick=()=>{{if(op)return scrollTo({{top:0,behavior:"instant"}});const ga=()=>scrollTo({{top:e.scrollHeight,behavior:"instant"}});ga();v.focus({{preventScroll:true}});/* beelden die onderweg laden maken de pagina langer */let n=0;const t=setInterval(()=>{{if(++n>8)clearInterval(t);else ga()}},150);for(const s of["touchstart","wheel","keydown","pointerdown"])addEventListener(s,()=>clearInterval(t),{{once:true,passive:true}})}}}}</script>
</body>
</html>
"""), encoding='utf-8', newline='\n')

def hoofdstukken(naam):
    return '<nav class="tabbalk" aria-label="Hoofdstukken van het verhaal"><ul class="maat">' + ''.join(f'<li><a href="{u}"{(" aria-current=" + ("page" if naam in ("index.html", u) else "true")) if ONDER.get(naam) == i else ""}><strong>{t}</strong> <span>{j}</span></a></li>' for i, (u, t, j) in enumerate(HOOFDSTUKKEN)) + '</ul></nav>'

LEES = '''<script type="module">
import { koppel, uitAdres, KRANTEN } from './site/lezer.js';
import { vergroot } from './site/lichtbak.js';
const namen = new Set([...document.querySelectorAll('[data-krant]')].map(a => a.dataset.krant));
koppel(() => KRANTEN.filter(b => namen.has(b.naam))); uitAdres();
const alle = [...document.querySelectorAll('.los>a')];
const lijst = alle.map(a => ({ src: a.getAttribute('href'), titel: a.nextElementSibling.firstChild.textContent.trim(), tekst: '', url: '', bij: '', herkomst: a.nextElementSibling.querySelector('cite')?.textContent || '' }));
alle.forEach((a, n) => a.addEventListener('click', e => { if (e.ctrlKey || e.metaKey || e.shiftKey) return; e.preventDefault(); vergroot(lijst, n) }));
</script>'''

def achterbalk(naam):
    return '<nav class="achterbalk" aria-label="Over de reconstructie"><ul class="maat">' + ''.join(f'<li><a href="{u}"{" aria-current=page" if u == naam else ""}><strong>{t}</strong> <span>{v}</span></a></li>' for u, t, v in ACHTER) + '</ul></nav>'

def document(bron, naam):
    t = (W / bron).read_text(encoding='utf-8').replace('\r', ''); t = re.sub(r'\n\*\*Inhoud\*\*\n+(?:\d+\. .*\n)+', '\n', t)
    h, koppen = omzetten(t); titel = html.escape(re.sub(r'<.*?>', '', re.search(r'<h1[^>]*>(.*?)</h1>', h)[1]), quote=False)
    nav = '<ol>' + ''.join(f'<li><a href="#{a}">{k}</a></li>' for a, k in koppen) + '</ol>'
    balk = '' if naam == 'printen.html' else achterbalk(naam)
    frame(naam, titel, f'{balk}\n<main class="maat verhaal" id="inhoud">\n<nav aria-label="Inhoud">{nav}</nav>\n<article>\n{h}\n</article>\n</main>', bron, next((v for u, _, v in ACHTER if u == naam), ''))
    print(naam, len(koppen), 'hoofdstukken')

WAPEN = {'1876-03-25-arnhemsche-courant', '1876-03-28-nieuwe-goessche-courant', '1876-06-24-zwolsche-courant'} # krantenberichten over het koninklijk wapen
VORM = {'akte': 'Akte', 'brief': 'Brief', 'foto': 'Foto', 'tekening': 'Tekening', 'drukwerk': 'Drukwerk'}
# Krantenberichten: dezelfde gegevens als aan de muur van de zaal, plus de berichten die alleen op de site staan
def kranten():
    lees = lambda f, k: json.loads(re.search(k + r' = (\[.*\]);?\s*$', (W / f).read_text(encoding='utf-8'), re.S)[1]) if (W / f).exists() else []
    l = lees('site/berichten.js', 'BERICHTEN') + lees('site/meer-berichten.js', 'MEER') + lees('site/corpus.js', 'CORPUS') + archiefstukken()
    for b in l:
        b['naam'] = re.search(r'([^/]+)\.(?:jpg|webp)$', b['src'])[1]; d = b['kaart'][0].split(); MND = 'januari februari maart april mei juni juli augustus september oktober november december'.split()
        if 'vorm' not in b: b['vorm'] = 'drukwerk' if 'eclamekaart' in b['titel'] or 'dresboek' in b['titel'] else 'krant'
        if b['naam'] in WAPEN: b['soort'] = b.get('soort', 'fabriek') + ' wapen'
        if 'dag' in b: b['dag'] = tuple(b['dag']); continue
        b['dag'] = (int(d[-1]), MND.index(d[1]) + 1, int(d[0])) if len(d) == 3 else (int(d[-1]), 0, 0); b.setdefault('soort', 'fontein')
    return sorted(l, key=lambda b: b['dag'])

def knipsel(m):
    naam, _, bij = m[1].partition('|'); b = next((b for b in KRANT if b['naam'] == naam), None)
    if not b: print('knipsel ontbreekt:', naam); return ''
    return f'<figure class="knipsel{" laag" if b["maat"][0] > 1.35 * b["maat"][1] else ""}"><a href="{b["src"]}" data-krant="{naam}"><img loading="lazy" src="{b["src"]}" width="{b["maat"][0]}" height="{b["maat"][1]}" alt="Krantenbericht: {html.escape(b["titel"])}"><span>Lees het hele bericht</span></a><figcaption>{bij or html.escape(b["tekst"], quote=False)} <cite>{html.escape(b["titel"], quote=False)}</cite></figcaption></figure>'

def krantbladen(_):
    return '\n'.join(f'<li><a class="blad" href="{b["src"]}" data-krant="{b["naam"]}"><img loading="lazy" src="{b["src"]}" width="{b["maat"][0]}" height="{b["maat"][1]}" alt="Krantenbericht: {html.escape(b["titel"])}"></a><div><h3>{html.escape(b["titel"], quote=False)}</h3><p>{html.escape(b["tekst"], quote=False)}</p><p><a class="knop" href="{b["src"]}" data-krant="{b["naam"]}">Lees of beluister het bericht</a></p><p class="herkomst"><a href="{b["url"]}">{html.escape(b["bij"], quote=False)}</a></p></div></li>' for b in KRANT if "klein" not in b and 'uit' not in b) # de extra berichten staan alleen op de krantenpagina

SAMEN = [(1844, 1846), (1863, 1866)]
def krantmuur(_):
    uit, jaar = [], None
    for b in KRANT:
        j = next((v for v in SAMEN if v[0] <= b['dag'][0] <= v[1]), None); k = f'{j[0]} tot {j[1]}' if j else str(b['dag'][0]) # jaren met maar een enkel document staan bij elkaar
        if k != jaar: uit.append(('</ul></section>' if jaar else '') + f'<section class="jaar"><h2 id="j{k[:4]}">{k}</h2><ul>'); jaar = k
        uit.append(f'<li data-soort="{b["soort"]}" data-vorm="{b["vorm"]}"{' class="laag"' if b["maat"][0] > 1.35 * b["maat"][1] else ""}><a href="{b["src"]}" data-krant="{b["naam"]}"><img loading="lazy" src="{b.get("klein", b["src"])}" width="{b["maat"][0]}" height="{b["maat"][1]}" alt="">{f"<small>{VORM[b["vorm"]]}, {b["kaart"][0]}</small>" if "uit" in b else ""}<strong>{html.escape(b["titel"], quote=False)}</strong><span>{html.escape(b.get("kop", b["tekst"]), quote=False)}</span>{"<em>Achtergrond, noemt de fabriek niet</em>" if "verband" in b else ""}</a></li>')
    return ''.join(uit) + '</ul></section>'

# Alle standen van het 3D-model die in het webadres passen, met een link per stand
def standen():
    zaal = json.loads(re.search(r'ZAALUITLEG = (\{.*\});?\s*$', (W / 'site/zaaluitleg.js').read_text(encoding='utf-8'), re.S)[1])
    wand = [b for f, k in (('site/berichten.js', 'BERICHTEN'), ('site/artikelen.js', 'ARTIKELEN')) for b in json.loads(re.search(k + r' = (\[.*\]);?\s*$', (W / f).read_text(encoding='utf-8'), re.S)[1])]
    stuk = lambda b: re.search(r'([^/]+)\.\w+$', b['src'])[1]
    return [('Kranten en advertenties', 'bericht', [(stuk(b), b['titel'].replace('Artikel (pdf): ', '')) for b in wand] + [('ontwerp-cuypers', 'Presentatietekening van Cuypers'), ('lijntekening', 'Lijntekening'), ('foto-koninklijke-verzamelingen', 'Foto, 1875 of 1876')]),
            ('Onderdelen van de fontein', 'onderdeel', json.loads((W / 'scripts/website/onderdelen.json').read_text(encoding='utf-8')))] + [(n, 'uitleg', [(i, z['titel']) for i, z in zaal.items() if z['soort'] == s]) for n, s in (('Figuren', 'figuur'), ('Vlaggen', 'vlag'), ('Gebouw', 'paleis'))]

def standlijst(_):
    return ''.join(f'<section><h2 id="{slug(n)}">{n}</h2><ul class="adressen">' + ''.join(f'<li><a href="index.html?{p}={i}">{html.escape(t, quote=False)}</a> <code>{p}={i}</code></li>' for i, t in l) + '</ul></section>\n' for n, p, l in standen())

def standkeuze(_):
    return ''.join(f'<optgroup label="{n}">' + ''.join(f'<option value="{p}={i}">{html.escape(t, quote=False)}</option>' for i, t in l) + '</optgroup>' for n, p, l in standen())

def zaalpraat(_):
    g = ast.literal_eval(re.search(r'^GESPREK = (\[.*?^\])', (W / 'scripts/website/maak_gesprekken.py').read_text(encoding='utf-8'), re.S | re.M)[1])
    return '<ol class="zaalpraat">' + ''.join('<li><p>' + '<br>'.join(f'<strong>{x[0].capitalize()}:</strong> {x[1]}' for x in l if isinstance(x, tuple)) + '</p></li>' for l in g) + '</ol>'

# Akten en brieven uit de presentaties; de gegevens staan in archief.json, de beelden in bronnen/archief
ARCHIEF = json.loads((W / 'scripts/website/archief.json').read_text(encoding='utf-8'))
STEMMEN = (W / 'site/voorlezen.js').read_text(encoding='utf-8')
def archiefstukken():
    """Akten, brieven en foto's in dezelfde vorm als een krantenbericht, voor de tijdlijn en het leesvenster: site/archiefstukken.js."""
    L = []
    for a in ARCHIEF:
        tekst = 'letter' in a or (W / f'scripts/website/handschrift/{a["bestand"]}.txt').exists()
        L.append(dict(src=a.get('src') or f'bronnen/archief/{a["bestand"]}.jpg', klein=f'site/beelden/archief/{a["bestand"]}.webp', maat=a['maat'], soort=a['soort'], vorm=a['vorm'], titel=a['titel'], kaart=[a['datum'], a['bron']], dag=a['dag'], tekst=a['tekst'], staat=a['tekst'], duiding='', url=a['url'], bij=a['bron'], uit='archief', **({} if tekst else {'zondertekst': True}), **({} if a['url'] else {'herkomst': 'Bron: ' + a['bron'] + '.'})))
    (W / 'site/archiefstukken.js').write_text('// Gemaakt door scripts/website/bouw.py uit scripts/website/archief.json\nexport const ARCHIEF = ' + json.dumps(L, ensure_ascii=False, indent=1) + ';\n', encoding='utf-8', newline='\n'); return json.loads(json.dumps(L))

def stuk(m):
    naam, _, bij = m[1].partition('|'); a = next(a for a in ARCHIEF if a['bestand'] == naam); e = lambda s: html.escape(s, quote=True)
    return f'<figure class="knipsel{" laag" if a["maat"][0] > 1.35 * a["maat"][1] else ""}"><a href="{a.get("src") or f"bronnen/archief/{naam}.jpg"}" data-krant="{naam}"><img loading="lazy" src="site/beelden/archief/{naam}.webp" width="{a["maat"][0]}" height="{a["maat"][1]}" alt="{e(a["titel"])}"><span>Bekijk groot</span></a><figcaption>{bij or e(a["tekst"])} <cite>{e(a["bron"])}</cite></figcaption></figure>'

# De krantenpagina en de archiefpagina zijn samen de tijdlijn geworden. Oude links komen daar uit, met hetzelfde bericht open.
def doorsturen():
    ANKER = {'#pieter-menso-starke': '?soort=starke', '#het-koninklijk-wapen': '?soort=wapen', '#waar-de-fontein-stond-en-hoe-ze-reisde': '?soort=fontein', '#de-fabriek': '?soort=fabriek', '#de-voortentoonstelling': '?soort=philadelphia'}
    for f in ('kranten.html', 'archief.html'): (W / f).write_text(f'<!DOCTYPE html>\n<!-- Gemaakt door scripts/website/bouw.py -->\n<html lang="nl"><head><meta charset="utf-8"><title>Deze pagina heet nu Tijdlijn</title><link rel="canonical" href="tijdlijn.html"><script>const a = {json.dumps(ANKER)}; location.replace("tijdlijn.html" + (a[location.hash] || location.search + location.hash))</script><noscript><meta http-equiv="refresh" content="0;url=tijdlijn.html"></noscript></head><body><p>Deze pagina heet nu <a href="tijdlijn.html">Tijdlijn</a>.</p></body></html>\n', encoding='utf-8', newline='\n')

KRANT = []
def pagina(f):
    t = f.read_text(encoding='utf-8'); titel = re.search(r'<!-- titel: (.*?) -->', t)[1]; om = re.search(r'<!-- omschrijving: (.*?) -->', t)[1]
    t = re.sub(r'<!-- (titel|omschrijving): .*? -->\n?', '', t)
    for _ in (0, 1): # een deel mag zelf ook een deel invoegen
        t = re.sub(r'\{\{deel:([\w-]+)\}\}', lambda m: (f.parent / 'delen' / (m[1] + '.html')).read_text(encoding='utf-8').rstrip(), t)
    t = re.sub(r'\{\{knipsel:(.*?)\}\}', knipsel, t); t = re.sub(r'\{\{stuk:(.*?)\}\}', stuk, t); t = re.sub(r'\{\{krantbladen\}\}', krantbladen, t); t = re.sub(r'\{\{krantmuur\}\}', krantmuur, t)
    for k, w in (('standlijst', standlijst), ('standkeuze', standkeuze), ('zaalpraat', zaalpraat)): t = re.sub(r'\{\{' + k + r'\}\}', w, t)
    t = t.replace('{{hoofdstukken}}', hoofdstukken(f.name)).replace('{{leesscript}}', LEES)
    # onderdelen die nog in de maak zijn verschijnen pas als hun bestand er is
    t = re.sub(r'<!--als (\S+)-->(.*?)<!--/als-->', lambda m: m[2] if (W / m[1]).exists() else '', t, flags=re.S)
    t = t.replace('{{aantal}}', str(len(KRANT))).replace('{{stemmen}}', str(sum(f'"{b["naam"]}"' in STEMMEN for b in KRANT))).replace('{{deel1}}', DEEL1).replace('{{deel2}}', DEEL2).replace('{{repo}}', REPO)
    for s in set(re.findall(r'(?:src|href)="((?!https?:|#|data:|mailto:)[^"#?]+)', t)):
        if not (W / s).exists() and s not in KLAAR: print(f.name, 'verwijst naar iets dat er niet is:', s)
    frame(f.name, titel, t.strip(), 'scripts/website/paginas/' + f.name, om); print(f.name)
KLAAR = {'toegankelijk.html', 'adressen.html', 'zoeken.html', 'index.html', 'tijdlijn.html', 'kranten.html', 'archief.html', 'brieven.html', 'starke.html', 'rechtszaken.html', 'voor.html', 'na.html', 'details.html', 'maak.html', *PAGINAS.values()}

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
    r = (W / 'PROMPTS.md').read_text(encoding='utf-8').replace('\r', ''); uit, n, dagen, galerij, links, antw, dag, dat = [], 0, [], [], {}, 0, '', ''
    kop = re.compile(r'^(?:## (\d\d-\d\d-\d{4})|### Prompt (\d+) \((\d\d:\d\d)\)|\*\*(Claude|Keuzes van Olaf)\*\* \((\d\d:\d\d)\))$', re.M); k = list(kop.finditer(r))
    MND = 'januari februari maart april mei juni juli augustus september oktober november december'.split()
    for i, m in enumerate(k):
        t = r[m.end():k[i + 1].start() if i + 1 < len(k) else len(r)].strip(); beelden = ''
        if m[1]:
            d, md, j = map(int, m[1].split('-')); dag = f'{d} {MND[md - 1]} {j}'; dat = f'{j}-{md:02}-{d:02}'; dagen.append((dat, dag)); uit.append(f'<h2 id="d{m[1]}" data-dag="{dat}">{dag}</h2>'); continue
        if m[2]:
            n += 1; antw = 0; t = '\n'.join(q[1:].strip() if q.startswith('>') else q for q in t.split('\n'))
            blok = [a.strip() for a in re.split(r'\n\s*\n', t) if a.strip()]; foto = [re.fullmatch(r'!\[(.*?)\]\((\S+?)\)', a) for a in blok]
            for f in filter(None, foto):
                with Image.open(W / f[2]) as im: b_, h_ = im.size
                galerij.append(f'<li data-dag="{dat}" data-uur="{int(m[3][:2])}"><a href="#p{m[2]}"><img loading="lazy" src="{f[2]}" width="{b_}" height="{h_}" alt=""><span>{html.escape(re.sub("^Schermafbeelding: ", "", f[1])).capitalize()}</span><time>{dag}, {m[3]}</time></a></li>')
                beelden += f'<a href="{f[2]}" data-titel="Meegestuurd door Olaf"><img loading="lazy" src="{f[2]}" width="{b_}" height="{h_}" alt="{html.escape(f[1])}"></a>'
            h = ''.join(f'<p class="plaatje">{html.escape(a.strip("*[]").replace("afbeelding", "Afbeelding", 1))}</p>' if a.startswith('*[afbeelding') else f'<p>{klikbaar(html.escape(a, quote=False))}</p>' for a, f in zip(blok, foto) if not f)
            wie, tijd, soort, id_ = 'Olaf', m[3], 'olaf', f'p{m[2]}'
        else:
            h, _ = omzetten(t); h = buiten_links(h); h = re.sub(r'<h[1-4][^>]*>(.*?)</h[1-4]>', r'<p><strong>\1</strong></p>', h); wie, tijd, soort, id_ = m[4], m[5], 'claude' if m[4] == 'Claude' else 'olaf keus', f'p{n}-{(antw := antw + 1)}'
        webs = dict.fromkeys(html.unescape(u) for u in re.findall(r'<a [^>]*href="(https?://[^"]+)"', h))
        for u in webs: links.setdefault(u.rstrip('/'), [u, []])[1].append((id_, wie, dag, tijd, dat))
        lang = len(re.sub(r'<.*?>', '', h)) > 900
        uit.append(f'<article class="bericht {soort}{" lang" if lang else ""}" id="{id_}" data-dag="{dat}" data-uur="{int(tijd[:2])}"{" data-link" if webs else ""}><h3>{wie} <time>{tijd}</time></h3>{f'<section class="beelden">{beelden}</section>' if beelden else ""}<div>{h}</div></article>')
    tel = sum('class="bericht claude' in u for u in uit)
    kopje = f'<div class="paginakop"><div class="maat"><h1>Het gesprek</h1><p>Zo is deze reconstructie gemaakt: Olaf sprak in wat hij wilde, Claude antwoordde en bouwde. Alles staat er letterlijk, {n} berichten van Olaf en {tel} van Claude. Spraakherkenning maakt fouten: “Kuipers” is bijvoorbeeld Cuypers.</p></div></div>'
    # alle webadressen uit het gesprek, per site, met elke plek waar ze voorkomen
    sites = {}
    for u, plekken in links.values(): sites.setdefault(re.sub(r'^www\.', '', urllib.parse.urlsplit(u).netloc), []).append((u, plekken))
    def adres(u):
        s = urllib.parse.urlsplit(u); q = urllib.parse.unquote(s.path.strip('/') + ('?' + s.query if s.query else '') + ('#' + s.fragment if s.fragment else '')).replace('_', ' '); return html.escape(q if len(q) < 110 else q[:107] + '…') or 'Homepage'
    bij = lambda l: ''.join(f'<li data-dag="{d}" data-uur="{int(t[:2])}"><a href="#{i}">{w}, {g.rsplit(" ", 1)[0]}, {t}</a></li>' for i, w, g, t, d in l)
    linklijst = ''.join(f'<section><h2>{html.escape(s)} <span>({len(l)})</span></h2><ul>' + ''.join(f'<li><a href="{html.escape(u)}">{adres(u)}</a><ul class="plekken" aria-label="Plekken in het gesprek">{bij(p)}</ul></li>' for u, p in sorted(l, key=lambda x: -len(x[1]))) + '</ul></section>' for s, l in sorted(sites.items(), key=lambda x: -sum(len(p) for _, p in x[1])))
    zij = """<aside class="facetten" id="facetten" aria-label="Filter het gesprek">
<button type="button" class="facetknop" aria-expanded="false" aria-controls="facetvak">Filters</button>
<div id="facetvak"><div role="group" aria-labelledby="f-toon"><h2 id="f-toon">Toon</h2><button type="button" data-f="toon" data-w="">Gesprek</button><button type="button" data-f="toon" data-w="beelden">Galerij</button><button type="button" data-f="toon" data-w="links">Alle links</button></div>
<div role="group" aria-labelledby="f-dag"><h2 id="f-dag">Dag</h2>%s<div class="uren" id="uren" role="group" aria-label="Uur"></div></div>
<div role="group" aria-labelledby="f-wie" class="alleengesprek"><h2 id="f-wie">Wie</h2><button type="button" data-f="wie" data-w="olaf">Olaf</button><button type="button" data-f="wie" data-w="claude">Claude</button></div>
<div role="group" aria-labelledby="f-met" class="alleengesprek"><h2 id="f-met">Met bijlage</h2><button type="button" data-f="met" data-w="beeld">Met een beeld</button><button type="button" data-f="met" data-w="link">Met een link</button></div>
<p class="facetstand" role="status"></p><button type="button" class="wis" hidden>Wis alle filters</button>
<p class="spring"><a href="#facetten">Naar boven</a> <a href="#einde">Naar het laatste bericht</a></p></div></aside>""" % ''.join(f'<button type="button" data-f="dag" data-w="{a}">{d.rsplit(" ", 1)[0]}</button>' for a, d in dagen)
    js = '<script type="module">import "./site/gesprek.js";</script>'
    frame('gesprek.html', 'Het gesprek', f'{achterbalk("gesprek.html")}\n{kopje}\n<main id="inhoud" class="gesprekvak">\n{zij}\n<div class="chat">\n' + '\n'.join(uit) + f'\n<p id="einde" class="geen" hidden>Geen berichten met deze filters.</p></div>\n<ul class="beeldgalerij" hidden>{"".join(galerij)}</ul>\n<div class="linklijst" hidden>{linklijst}</div>\n</main>\n{js}', 'PROMPTS.md', 'Het hele gesprek tussen Olaf Janssen en Claude waarin de fontein is nagebouwd')
    print('gesprek.html', n, 'berichten van Olaf,', tel, 'van Claude')

if __name__ == '__main__':
    KRANT[:] = kranten(); doorsturen()
    for f in sorted((W / 'scripts/website/paginas').glob('*.html')): pagina(f)
    for b, n in PAGINAS.items():
        if n != 'gesprek.html': document(b, n) if (W / b).exists() else print('nog niet klaar:', b)
    gesprek()
    zoekindex.maak(KRANT, [DEEL1, DEEL2])

# GitHub Pages neemt een site tot 1 GB aan
import subprocess
_l = subprocess.run(['git', 'ls-files', '-co', '--exclude-standard', '-z'], cwd=W, capture_output=True).stdout.decode('utf-8').split('\0'); _g = sum((W / f).stat().st_size for f in _l if f and (W / f).is_file()) / 1e6
print(f'De site is {_g:.0f} MB. De grens is 1000 MB.')
if _g > 950: raise SystemExit('Te groot voor GitHub Pages. Bespaar eerst, bijvoorbeeld op de losse STL-bestanden in 3d-modellen.')
