"""Maakt de krantenberichten voor de muur in de 3D-zaal en schrijft site/berichten.js.
Gebruik: python scripts/website/maak_berichten.py   (na scripts/kranten/knip_berichten.py)
Tekst, bron en link per bericht staan hieronder; dezelfde lijst levert de tabel in bronnen/kranten/README.md."""
import json
from pathlib import Path
from PIL import Image
W = Path(__file__).resolve().parents[2]; BRON, UIT = W / 'bronnen/kranten', W / 'site/beelden/kranten'
KB = 'https://resolver.kb.nl/resolve?urn='
NVDD, AC, ZH, RN = 'Het nieuws van den dag: kleine courant', 'Arnhemsche Courant', "Dagblad van Zuidholland en 's Gravenhage", 'Rotterdamsch Nieuwsblad'
B = [ # bestand, krant, datum, pagina, link, noot in deel 1, samenvatting
 ('1875-11-09-arnhemsche-courant', AC, '9 november 1875', 1, KB + 'MMKB08:000086642:mpeg21:p001', '36 en 38', 'De uitvoerigste beschrijving: zes meter hoog, drie spuiters tussen het groen, geëmailleerde kommen en een voorraad van 300 liter. De zinkfabriek van Van der Made maakte hem.'),
 ('1875-11-10-dagblad-van-zuidholland', ZH, '10 november 1875', 1, KB + 'MMKB19:000884114:mpeg21:p00001', None, 'Deze krant noemt het materiaal: een fontein ‘van zink’, met kommen die schitteren van goud en email.'),
 ('1875-12-21-java-bode', 'Java-bode', '21 december 1875', 4, KB + 'ddd:010485063:mpeg21:p004', None, 'Het bericht uit de Arnhemsche Courant haalde zelfs de krant in Batavia, het huidige Jakarta.'),
 ('1875-12-28-nieuws-van-den-dag', NVDD, '28 december 1875', 3, KB + 'ddd:010062343:mpeg21:p003', '38', 'De fontein staat in het Paleis voor Volksvlijt. De krant noemt de drie wapens, de vrouw bovenop, de vier beelden en de draken.'),
 ('1875-12-29-dagblad-van-zuidholland', ZH, '29 december 1875', 2, KB + 'MMKB19:000884155:mpeg21:p00002', None, 'Een bericht uit Amsterdam over de etalage in het Paleis voor Volksvlijt.'),
 ('1875-12-31-arnhemsche-courant', AC, '31 december 1875', 2, KB + 'MMKB08:000086688:mpeg21:p002', '37', 'De Arnhemsche Courant is trots: de ‘sierlijke fontein met hare ornamenten’ komt uit de zinkfabriek van Van der Made.'),
 (None, NVDD, '5 januari 1876', 2, KB + 'ddd:010062413:mpeg21:p002', '35', 'Een advertentie: voor een kwartje was de ‘Monster-Etalage’ een paar dagen te zien in het Paleis voor Volksvlijt in Amsterdam.'),
 ('1876-01-07-nieuwe-goessche-courant', 'Nieuwe Goessche Courant', '7 januari 1876', 1, 'https://hdl.handle.net/21.12128/332096879', '34 en 38', 'Ook in Goes was het nieuws. Een winkelier daar kreeg het Arnhemse reukwater binnenkort in de verkoop.'),
 ('1876-05-15-nieuws-van-den-dag', NVDD, '15 mei 1876', 5, KB + 'ddd:010062539:mpeg21:p005', None, 'Vijf dagen na de opening in Philadelphia: een verslaggever loopt langs ‘de fontein van Eau de Cologne van Arnhem’.'),
 ('1876-07-25-nieuws-van-den-dag', NVDD, '25 juli 1876', '2 en 3', KB + 'ddd:010062602:mpeg21:p002', '38, 39 en 52', 'Uit Philadelphia: over wat ‘het vrouwelijk hart behaagde’, drie slangenkoppen die in drie vazen spuiten, en het cadeau voor de keizerin van Brazilië.'),
 ('1876-09-04-dagblad-van-zuidholland', ZH, '4 september 1876', 5, KB + 'MMKB19:000887056:mpeg21:p00005', None, 'De fontein was in Amsterdam ‘wat te bont van kleur’, maar deed het goed in Philadelphia. Het reukwater was intussen vervangen door gewoon water.'),
 ('1876-09-22-nieuws-van-den-dag', NVDD, '22 september 1876', 2, KB + 'ddd:010062663:mpeg21:p002', '63', 'Het droevige nieuws dat P.M. Starke, die namens de fabriek bij de fontein stond, is overleden in de grote hitte.'),
 ('1877-03-24-arnhemsche-courant', AC, '24 maart 1877', 2, KB + 'MMKB08:000095138:mpeg21:p002', None, 'Terug in Arnhem: een ‘kolossale vergulde beeldengroep’ uit de etalage van Philadelphia staat op een tentoonstelling in de Nutszaal.'),
 ('1878-07-31-rotterdamsch-nieuwsblad', RN, '31 juli 1878', 5, KB + 'ddd:011006246:mpeg21:p005', '38', 'Een zure bespreking van de wereldtentoonstelling in Parijs: het hele ding is ‘hard rood en leelijk groen geverfd’. Voor ons goud waard, want het gaat over de kleuren.'),
 ('1878-10-07-dagblad-van-zuidholland', ZH, '7 oktober 1878', 1, KB + 'MMKB19:003585031:mpeg21:p00001', None, 'Ook deze krant vond er weinig aan: de fontein ‘bestaat uit een paar dunne straaltjes … water’.'),
 ('1879-08-25-rotterdamsch-nieuwsblad', RN, '25 augustus 1879', 5, KB + 'ddd:011006498:mpeg21:p005', '38', 'Op de tentoonstelling in Arnhem. Het voetstuk is ‘verbazend plomp’, maar de fontein zelf maakt een ‘verrassenden indruk’.'),
]
# waar het bericht op de krantenpagina staat, op volgorde van B; gemeten aan de scan
PLEK = ['onder het midden in de tweede kolom, daarna bovenaan in de derde', 'rechts, net onder het midden', 'links, in de onderste helft',
 'links, iets boven het midden', 'helemaal rechts, halverwege', 'links, in de bovenste helft', 'helemaal rechtsonder', 'linksonder, daarna bovenaan in de middelste kolom', 'rechtsboven',
 'rechtsonder op pagina 2, daarna linksonder op pagina 3', 'onderaan, in het midden', 'helemaal rechtsboven', 'tweede kolom, iets boven het midden', 'helemaal rechtsonder',
 'in het midden, net onder de helft', 'rechts van het midden, in de bovenste helft']
assert len(PLEK) == len(B)
def main():
    UIT.mkdir(parents=True, exist_ok=True); L = []
    for (f, krant, datum, p, url, noot, tekst), plek in zip(B, PLEK):
        if f:
            im = Image.open(BRON / (f + '.jpg')).convert('RGB'); src, wand = f'site/beelden/kranten/{f}.jpg', f'site/beelden/kranten/{f}-muur.jpg'
            im.save(W / src, quality=82, optimize=True, progressive=True)
            k = im.resize((640, round(im.height * 640 / im.width)), 3); k.save(W / wand, quality=80, optimize=True)
        else: src = wand = 'site/beelden/bronnen/advertentie-1876.jpg'; im = Image.open(W / src)
        L.append({'src': src, 'wand': wand, 'maat': im.size, 'titel': f'{krant}, {datum}', 'kaart': [datum, krant.split(':')[0]], 'tekst': tekst, 'plek': plek, 'url': url, 'bij': f'p. {p}, ' + ('Collectie Zeeland' if 'hdl.handle.net' in url else 'Delpher')})
    (W / 'site/berichten.js').write_text('// Gemaakt door scripts/website/maak_berichten.py\nexport const BERICHTEN = ' + json.dumps(L, ensure_ascii=False, indent=1) + ';\n', 'utf-8')
    print(len(L), 'berichten,', sum(p.stat().st_size for p in UIT.glob('*-muur.jpg')) // 1024, 'kB op de muur,', sum(p.stat().st_size for p in UIT.glob('*.jpg')) // 1024, 'kB samen')
def tabel():
    """De controletabel: per bericht of het gelukt is, met link naar de krantenpagina en de uitsnede."""
    r = []
    for (f, krant, datum, p, url, noot, tekst), plek in zip(B, PLEK):
        uit = f'[{f}.jpg]({f}.jpg)' if f else '[advertentie](../aangeleverd/advertentie-het-nieuws-van-den-dag-1876-01-05.webp)'
        r.append(f'| {noot or "nieuw"} | [{krant}, {datum}, p. {p}]({url}) | Ja | {uit} | {plek[0].upper() + plek[1:]} | {tekst} |')
    KRANT = [('38', 'De Tijd, 24 december 1958, p. 16', KB + 'ddd:011234393:mpeg21:p016', 'Noemt de maagd met de spons en de plateaus met flacons.'), ('38', 'Nieuwsblad van het Noorden, 21 januari 1972, p. 31', KB + 'ddd:011016266:mpeg21:p031', 'Bijschrift bij de ontwerptekening, met het reservoir op vier ridders en de maagd.')]
    for noot, t, url, tekst in KRANT: r.append(f'| {noot} | [{t}]({url}) | Gevonden, niet opgenomen | geen | | {tekst} |')
    (BRON / 'README.md').write_text(KOP + '\n'.join(r) + STAART, 'utf-8')
KOP = """# Krantenberichten over de fontein

De originele berichten bij de noten 34 tot en met 39, 52 en 63 uit deel 1 van het artikel in het
Arnhems Historisch Tijdschrift. `nieuw` betekent: gevonden bij het zoeken in Delpher, maar niet genoemd
in de noten van deel 1. De tekst van elk bericht is vergeleken met wat het artikel erover zegt.

| Noot | Krant | Gelukt? | Uitsnede | Plek op de pagina | Wat erin staat |
|---|---|---|---|---|---|
"""
STAART = """

## Goed om te weten

- De berichten uit 1958 en 1972 zijn gevonden, maar hier niet opgenomen. Er kan nog auteursrecht op rusten.
- Berichten die over twee kolommen of pagina's lopen, zijn onder elkaar gezet: 9 november 1875 en 25 juli 1876.
- Het bericht uit Goes is door Olaf Janssen uitgeknipt. De twee delen zijn op gelijke breedte aan elkaar gezet;
  de losse delen staan in `../aangeleverd`.
- Aan de scans zelf is verder niets veranderd. Alleen van lange artikelen is een deel uitgeknipt.
- Het bericht in Het nieuws van den dag van 25 juli 1876 is ook overgenomen door andere kranten, waaronder de
  Arnhemsche Courant van 26 juli, het Venloosch weekblad en De Grondwet. Die zijn niet uitgeknipt.
- Uitknippen: `python scripts/kranten/knip_berichten.py`. Website en deze tabel: `python scripts/website/maak_berichten.py`.
"""
if __name__ == '__main__': main(); tabel()
