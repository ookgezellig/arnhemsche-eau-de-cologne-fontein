"""Maakt de krantenberichten voor de muur in de 3D-zaal en schrijft site/berichten.js.
Gebruik: python scripts/website/maak_berichten.py   (na scripts/kranten/knip_berichten.py)
Tekst, bron en link per bericht staan hieronder; dezelfde lijst levert de tabel in bronnen/kranten/README.md."""
import json, re
from pathlib import Path
from PIL import Image
W = Path(__file__).resolve().parents[2]; BRON, UIT = W / 'bronnen/kranten', W / 'site/beelden/kranten'
KB = 'https://resolver.kb.nl/resolve?urn='
NVDD, AC, ZH, RN = 'Het nieuws van den dag: kleine courant', 'Arnhemsche Courant', "Dagblad van Zuidholland en 's Gravenhage", 'Rotterdamsch Nieuwsblad'
MEER = json.loads((W / 'scripts/kranten/meer_berichten.json').read_text('utf-8'))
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
 ('1878-02-04-arnhemsche-courant', AC, '4 februari 1878', 2, KB + 'MMKB08:000095332:mpeg21:a0024', 'deel 2', 'Een aankondiging: de etalage staat met ‘werkende Fonteinen’ in de grote zaal van het Nutsgebouw in Arnhem, voordat ze naar Parijs gaat.'),
 ('1878-07-31-rotterdamsch-nieuwsblad', RN, '31 juli 1878', 5, KB + 'ddd:011006246:mpeg21:p005', '38', 'Een zure bespreking van de wereldtentoonstelling in Parijs: het hele ding is ‘hard rood en leelijk groen geverfd’. Voor ons goud waard, want het gaat over de kleuren.'),
 ('1878-10-07-dagblad-van-zuidholland', ZH, '7 oktober 1878', 1, KB + 'MMKB19:003585031:mpeg21:p00001', None, 'Ook deze krant vond er weinig aan: de fontein ‘bestaat uit een paar dunne straaltjes … water’.'),
 ('1879-08-25-rotterdamsch-nieuwsblad', RN, '25 augustus 1879', 5, KB + 'ddd:011006498:mpeg21:p005', '38', 'Op de tentoonstelling in Arnhem. Het voetstuk is ‘verbazend plomp’, maar de fontein zelf maakt een ‘verrassenden indruk’.'),
]
# waar het bericht op de krantenpagina staat, op volgorde van B; gemeten aan de scan
PLEK = ['onder het midden in de tweede kolom, daarna bovenaan in de derde', 'rechts, net onder het midden', 'links, in de onderste helft',
 'links, iets boven het midden', 'helemaal rechts, halverwege', 'links, in de bovenste helft', 'helemaal rechtsonder', 'linksonder, daarna bovenaan in de middelste kolom', 'rechtsboven',
 'rechtsonder op pagina 2, daarna linksonder op pagina 3', 'onderaan, in het midden', 'helemaal rechtsboven', 'tweede kolom, iets boven het midden', 'helemaal rechtsboven', 'helemaal rechtsonder',
 'in het midden, net onder de helft', 'rechts van het midden, in de bovenste helft']
assert len(PLEK) == len(B)
# Voor het rechterdeel van de kijker: wat er staat, en apart daarvan de eigen duiding. Op volgorde van B; gelezen in de uitsneden.
UITLEG = [
 ('De krant zag de etalage in aanbouw in de zinkfabriek van Van der Made. De fontein is ongeveer zes meter hoog, het voetstuk met de drie bekkens ruim vijf meter breed. Drie bekken zitten verborgen tussen groen en spuiten naar drie kommen, ongeveer twee el verderop. Het reservoir bevat 300 liter, genoeg voor een dag. Het voetstuk vangt het reukwater weer op en dient ook als bergkast. Dames krijgen gratis flesjes.',
  'Dit is de belangrijkste tekst over hoe de fontein werkte. De breedte klopt niet met de plattegrond uit Philadelphia, waarop het voetstuk ongeveer 3,5 meter breed is.'),
 ('Arnhem wil in Philadelphia met Keulen wedijveren. Daarvoor wordt naar een tekening van Cuypers een fontein van zink gemaakt, zes meter hoog en vijf meter breed. Er gaat 300 liter in het reservoir. Om de kommen staan gevulde flessen.',
  'Het bericht lijkt een samenvatting van het stuk in de Arnhemsche Courant van een dag eerder. Nieuw is dat het materiaal er met zoveel woorden bij staat: zink.'),
 ('De krant in Batavia neemt het stuk van de Arnhemsche Courant van 9 november bijna letterlijk over, met de maten, de drie stralen, de 300 liter en de gratis flesjes.',
  'Er staat niets nieuws in over de fontein zelf. Het laat wel zien hoe ver het nieuws reisde, en dat zes weken na het eerste bericht.'),
 ('Wie niet naar Philadelphia kan, ziet de inzending nu in een van de zalen van het Paleis voor Volksvlijt. Op een beschilderd en versierd vierkant staan flacons in allerlei maten en vormen, met een fontein erop. Daaraan zitten de wapens van Nederland, Keulen en Amerika. Vier beelden dragen het geheel. Bovenop maakt een vrouw haar hoofd nat met reukwater, en draken spuiten.',
  'Deze ooggetuige telt vier beelden, terwijl er op de foto maar drie te zien zijn. Daarom heeft het model een vierde ridder. De zin ‘een der zalen’ past bij de zaal op de foto, maar bewijst niet dat het dezelfde is.'),
 ('In het Paleis voor Volksvlijt kan het publiek nu zelf oordelen. De etalage rust op vier beelden en draagt een fontein met drie wapens, met daaromheen sierlijke flacons. Bovenop staat een vrij grote vrouwenfiguur die haar hoofd met het reukwater bevochtigt.',
  'De beschrijving lijkt sterk op die van een dag eerder in Het nieuws van den dag, ook in het aantal beelden. Het is dus misschien geen tweede, onafhankelijke telling.'),
 ('De Amsterdamse kranten zijn vol lof over de etalage. De Arnhemse krant zag de fontein eerder in onaffe staat in de zinkfabriek van Van der Made en vindt dat ze de verwachting waarmaakt.',
  'Dit bevestigt dat de fontein in Arnhem is gemaakt en in december 1875 af was.'),
 ('In het Paleis voor Volksvlijt is de ‘Monster-Etalage’ een paar dagen te zien, van 12 tot 4 uur. Ze is ontworpen door P.J.H. Cuypers en bestemd voor Philadelphia. De toegang kost 25 cent.',
  '‘Monster’ betekent hier waarschijnlijk: reusachtig. De advertentie laat zien dat de fontein al vóór de reis een bezienswaardigheid was waar mensen voor betaalden.'),
 ('Een lezer in Goes leest hetzelfde verslag uit het Paleis voor Volksvlijt: vier beelden, drie wapens, flacons in allerlei grootte en de vrouw bovenop. Nieuw is de laatste zin: het reukwater is binnenkort te koop bij A.C. de Jonge SJz. in Goes.',
  'Het verslag is overgenomen, de laatste zin is plaatselijk. Nieuws en reclame lopen hier in elkaar over.'),
 ('Een verslaggever loopt door de Nederlandse afdeling en somt op wat hij ziet: onderwijs, tekeningen van bruggen, kleden uit Deventer en Delft, wollen dekens, en de fontein van Eau de Cologne van Arnhem. In een kiosk van de boekverkopers staat nog niet alles op zijn plaats.',
  'De fontein stond er dus al kort na de opening op 10 mei 1876. Over hoe ze eruitzag of werkte zegt de verslaggever niets.'),
 ('De etalage staat voor het bureau van de Nederlandse Hoofdcommissie, volgens de schrijver geen al te gunstige plek. Uit drie slangenkoppen spuit het water in drie vazen. Bezoeksters mogen hun zakdoek laten bevochtigen. Vertegenwoordiger P.M. Starke mag er ook verkopen en biedt de keizerin van Brazilië een etui met reukwater aan.',
  'Draken, slangen of bekken: het gaat steeds om dezelfde drie spuiters. De plek past bij de plattegrond van de Nederlandse afdeling. De naam van de architect is hier verhaspeld tot ‘Kuipers, van Haarlem’.'),
 ('In het Paleis voor Volksvlijt vonden sommigen de etalage tussen de ‘naakte wanden’ te bont van kleur. In Philadelphia, naast de nog bontere balustrade van Brazilië, staat ze uitstekend. De geur trekt veel dames. De laatste tijd komt er geen reukwater meer uit, maar gewoon water uit Philadelphia.',
  'Een zeldzame opmerking over kleur: de fontein was fel beschilderd. En reukwater was blijkbaar te kostbaar, of niet meer op voorraad, om een hele zomer mee door te gaan. Die reden staat er niet bij.'),
 ('De schrijver komt terug in het Nederlandse paviljoen en hoort dat de heer Starke van de Eau de Cologne-fontein dood en begraven is. Hij noemt hem een trouwe, onvermoeibare jongeman en wijt zijn dood aan de verschrikkelijke hitte.',
  'Het bericht zegt niets over de fontein zelf, maar geeft de man erachter een gezicht. Wie Starke opvolgde, staat er niet bij.'),
 ('De Nutszaal in Arnhem is omgetoverd tot een tuin. In het midden staat een kolossale vergulde beeldengroep uit de etalage van Philadelphia. Links ontspringt een eau de cologne-fontein uit een rotsje tussen het groen.',
  'De beeldengroep komt van de fontein, maar welke beelden het waren staat er niet. De fontein links lijkt een ander, kleiner stuk. Het bericht wijst er wel op dat de beelden verguld waren.'),
 ('De afdeling Arnhem van de Maatschappij tot Nut van ’t Algemeen toont de etalage met werkende fonteinen in de grote zaal van het Nutsgebouw. Ze gaat naar de tentoonstelling in Parijs en is in Philadelphia bekroond met een medaille. De zaal is op zondag en maandag open. ’s Ochtends kost de toegang 10 cent, ’s middags 25 cent. De opbrengst is voor de armen.',
  'De fontein was dus tussen Philadelphia en Parijs terug in Arnhem, en het water liep nog. Olaf Janssen beschreef dit al in deel 2 van zijn artikel, dat op de linkermuur hangt. ’s Ochtends was de toegang goedkoper, misschien om ook mensen met minder geld binnen te laten.'),
 ('De schrijver prijst de fabriek, maar vindt de etalage smakeloos. Hij ziet Griekse vazen met Arabische versiering, een vaas op middeleeuwse beelden en oud-Hollandse leeuwen op een balustrade. Alles is hard rood en lelijk groen geverfd. De commissie zette er nog een blauw schot met oranje doek omheen. Dat Cuypers dit ontwierp kan hij nauwelijks geloven.',
  'Voor de reconstructie is deze mopperaar een zegen: rood en groen passen bij de presentatietekening, en de ridders en leeuwen waren er in Parijs dus nog. Hij beschrijft wel de opstelling van 1878, niet die van 1876.'),
 ('Bij de inzending staan twee heren en een jonge dame. De schrijver vindt de etalage niet mooi. Er staan weinig flacons en uit de fontein komen een paar dunne straaltjes water. De dame giet eau de cologne op zakdoeken, volgens hem van matige kwaliteit. De heren verkopen kleine flesjes voor een hoge prijs.',
  'De ‘dunne straaltjes’ zijn een aanwijzing voor hoe het water eruitzag. In de zaal zijn de stralen daarom dun gehouden.'),
 ('Op de tentoonstelling in Arnhem vindt de schrijver het voetstuk verbazend plomp. De springende fonteinen, de drie bassins, de talloze kristallen flacons op étagères en de fontein op beelden maken toch een verrassende indruk. Hij stelt voor het reukwater eau d’Arnhem te noemen.',
  'De ‘kristallen flacons op sierlijke étagères’ steunen helder glas op de etages. Het voetstuk was in 1879 misschien veranderd. De foto van achteren hoort bij deze tentoonstelling.'),
]
assert len(UITLEG) == len(B)
def main():
    UIT.mkdir(parents=True, exist_ok=True); L = []
    for (f, krant, datum, p, url, noot, tekst), plek, (staat, duiding) in zip(B, PLEK, UITLEG):
        if f:
            im = Image.open(BRON / (f + '.jpg')).convert('RGB'); src, wand = f'site/beelden/kranten/{f}.jpg', f'site/beelden/kranten/{f}-muur.jpg'
            im.save(W / src, quality=82, optimize=True, progressive=True)
            k = im.resize((640, round(im.height * 640 / im.width)), 3); k.save(W / wand, quality=80, optimize=True)
        else: src = wand = 'site/beelden/bronnen/advertentie-1876.jpg'; im = Image.open(W / src)
        L.append({'src': src, 'wand': wand, 'maat': im.size, 'titel': f'{krant}, {datum}', 'kaart': [datum, krant.split(':')[0]], 'tekst': tekst, 'staat': staat, 'duiding': duiding, 'plek': plek, 'url': url, 'bij': f'p. {p}, ' + ('Collectie Zeeland' if 'hdl.handle.net' in url else 'Delpher')})
    (W / 'site/berichten.js').write_text('// Gemaakt door scripts/website/maak_berichten.py\nexport const BERICHTEN = ' + json.dumps(L, ensure_ascii=False, indent=1) + ';\n', 'utf-8')
    print(len(L), 'berichten,', sum(p.stat().st_size for p in UIT.glob('*-muur.jpg')) // 1024, 'kB op de muur,', sum(p.stat().st_size for p in UIT.glob('*.jpg')) // 1024, 'kB samen')
def meer():
    """Berichten die alleen op de krantenpagina en in het verhaal staan, niet aan de muur van de 3D-zaal."""
    L = []
    for b in MEER:
        im = Image.open(BRON / (b['bestand'] + '.jpg')).convert('RGB'); src = f"site/beelden/kranten/{b['bestand']}.jpg"
        if im.width > 1400: im = im.resize((1400, round(im.height * 1400 / im.width)), 3)
        im.save(W / src, quality=82, optimize=True, progressive=True)
        L.append({'src': src, 'maat': im.size, 'soort': b['soort'], 'titel': f"{b['krant']}, {b['datum']}", 'kaart': [b['datum'], b['krant']], 'kort': b['kort'], 'tekst': b['samenvatting'], 'staat': b['staat'], 'duiding': b['duiding'], 'plek': b['plek'][0].lower() + b['plek'][1:].rstrip('.'), 'url': b['url'], 'bij': (f"p. {b['pagina']}, " if b['pagina'] else '') + ('Delpher' if 'resolver.kb.nl' in b['url'] else 'Wikimedia Commons')})
    (W / 'site/meer-berichten.js').write_text('// Gemaakt door scripts/website/maak_berichten.py uit scripts/kranten/meer_berichten.json\nexport const MEER = ' + json.dumps(L, ensure_ascii=False, indent=1) + ';\n', 'utf-8'); print(len(L), 'berichten erbij')
def tabel():
    """De controletabel: per bericht of het gelukt is, met link naar de krantenpagina en de uitsnede."""
    r = []
    for (f, krant, datum, p, url, noot, tekst), plek in zip(B, PLEK):
        uit = f'[{f}.jpg]({f}.jpg)' if f else '[advertentie](../aangeleverd/advertentie-het-nieuws-van-den-dag-1876-01-05.webp)'
        r.append(f'| {noot or "nieuw"} | [{krant}, {datum}, p. {p}]({url}) | Ja | {uit} | {plek[0].upper() + plek[1:]} | {tekst} |')
    KRANT = [('38', 'De Tijd, 24 december 1958, p. 16', KB + 'ddd:011234393:mpeg21:p016', 'Noemt de maagd met de spons en de plateaus met flacons.'), ('38', 'Nieuwsblad van het Noorden, 21 januari 1972, p. 31', KB + 'ddd:011016266:mpeg21:p031', 'Bijschrift bij de ontwerptekening, met het reservoir op vier ridders en de maagd.')]
    for noot, t, url, tekst in KRANT: r.append(f'| {noot} | [{t}]({url}) | Gevonden, niet opgenomen | geen | | {tekst} |')
    (BRON / 'README.md').write_text(KOP + '\n'.join(r) + '''

## Meer berichten, over de fontein en over de fabriek

Deze berichten staan op de krantenpagina en in het verhaal, maar hangen niet in de 3D-zaal. De noten horen bij het artikel dat erbij staat.
`Geen` betekent: er is geen noot bekend waarin dit bericht wordt genoemd.

| Noot | Krant | Over | Uitsnede | Plek op de pagina | Wat erin staat |
|---|---|---|---|---|---|
''' + '\n'.join(f"| {b['noot'] or 'Geen'} | [{b['krant']}, {b['datum']}{', p. ' + str(b['pagina']) if b['pagina'] else ''}]({b['url']}) | {b['soort']} | [{b['bestand']}.jpg]({b['bestand']}.jpg) | {b['plek']} | {b['samenvatting']} |" for b in MEER) + NOTENKOP + '\n'.join(f"| {re.sub('[a-z]', '', n['noot'])} | [{n['krant']}, {int(n['datum'][8:])} {MAANDEN[int(n['datum'][5:7]) - 1]} {n['datum'][:4]}, p. {n['pagina']}](https://resolver.kb.nl/resolve?urn={n['artikel']}) | [{n['bestand']}.jpg]({n['bestand']}.jpg) | {n['titel_nl']} |" for n in NOTEN) + STAART, 'utf-8')
MAANDEN = 'januari februari maart april mei juni juli augustus september oktober november december'.split()
NOTEN = json.loads((W / 'scripts/kranten/noten.json').read_text('utf-8'))
NOTENKOP = """

## Berichten uit de noten van deel 2

Uitgeknipt om na te kijken voor Wikimedia Commons. Ze staan nog niet op de site. De plek op de pagina staat
op het plaatje in [het controleoverzicht](../../commons/controle.html). De teksten zijn door de computer gelezen.

| Noot | Krant | Uitsnede | Wat het is |
|---|---|---|---|
"""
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
- Het bericht van 4 februari 1878 is door Olaf Janssen aangedragen. De uitsnede komt van
  [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Aankondiging_bezichtiging_reukwaterfontein_van_Cuypers_in_het_Nutsgebouw_in_Arnhem,_Arnhemsche_courant_04-02-1878.jpg).
- Aan de scans zelf is verder niets veranderd. Alleen van lange artikelen is een deel uitgeknipt.
- Het bericht in Het nieuws van den dag van 25 juli 1876 is ook overgenomen door andere kranten, waaronder de
  Arnhemsche Courant van 26 juli, het Venloosch weekblad en De Grondwet. Die zijn niet uitgeknipt.
- Uitknippen: `python scripts/kranten/knip_berichten.py`, en voor de noten van deel 2 `python scripts/kranten/knip_noten.py`. Website en deze tabel: `python scripts/website/maak_berichten.py`.
"""
if __name__ == '__main__': main(); meer(); tabel()
