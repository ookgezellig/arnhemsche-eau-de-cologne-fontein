"""Maakt de krantenberichten voor de muur in de 3D-zaal en schrijft site/berichten.js.
Gebruik: python scripts/website/maak_berichten.py   (na scripts/kranten/knip_berichten.py)
Tekst, bron en link per bericht staan hieronder; dezelfde lijst levert de tabel in bronnen/kranten/README.md."""
import json, re
from pathlib import Path
from PIL import Image
from kolommen import GRENS, leg
W = Path(__file__).resolve().parents[2]; BRON, UIT = W / 'bronnen/kranten', W / 'site/beelden/kranten'
KB = 'https://resolver.kb.nl/resolve?urn='
NVDD, AC, ZH, RN = 'Het nieuws van den dag: kleine courant', 'Arnhemsche Courant', "Dagblad van Zuidholland en 's Gravenhage", 'Rotterdamsch Nieuwsblad'
MEER = json.loads((W / 'scripts/kranten/meer_berichten.json').read_text('utf-8'))
PASSAGES = json.loads((W / 'scripts/kranten/passages.json').read_text('utf-8'))  # bij een lang artikel: de woorden waar het stuk over de fontein of de fabriek begint
B = [ # bestand, krant, datum, pagina, link, noot in deel 1, samenvatting
 ('1875-11-09-arnhemsche-courant', AC, '9 november 1875', 1, KB + 'MMKB08:000086642:mpeg21:a0002', '36 en 38', 'De uitvoerigste beschrijving: zes meter hoog, drie spuiters tussen het groen, geëmailleerde kommen en een voorraad van 300 liter. De zinkfabriek van Van der Made maakte hem.'),
 ('1875-11-10-dagblad-van-zuidholland', ZH, '10 november 1875', 1, KB + 'MMKB19:000884114:mpeg21:a00011', None, 'Arnhem laat zien ‘wat de Nederlandsche energie vermag’. De krant noemt ook het materiaal: een fontein ‘van zink’, met kommen die schitteren van goud en email.'),
 ('1875-12-21-java-bode', 'Java-bode', '21 december 1875', 4, KB + 'ddd:010485063:mpeg21:a0020', None, 'Het bericht uit de Arnhemsche Courant haalde zelfs de krant in Batavia, het huidige Jakarta.'),
 ('1875-12-28-nieuws-van-den-dag', NVDD, '28 december 1875', 3, KB + 'ddd:010062343:mpeg21:a0008', '38', 'De fontein staat in het Paleis voor Volksvlijt. De krant noemt de drie wapens, de vrouw bovenop, de vier beelden en de draken.'),
 ('1875-12-29-dagblad-van-zuidholland', ZH, '29 december 1875', 2, KB + 'MMKB19:000884155:mpeg21:a00017', None, 'Een bericht uit Amsterdam over de etalage in het Paleis voor Volksvlijt.'),
 ('1875-12-31-arnhemsche-courant', AC, '31 december 1875', 2, KB + 'MMKB08:000086688:mpeg21:p002', '37', 'De Arnhemsche Courant is trots: de ‘sierlijke fontein met hare ornamenten’ komt uit de zinkfabriek van Van der Made.'),
 (None, NVDD, '5 januari 1876', 2, KB + 'ddd:010062413:mpeg21:a0008', '35', 'Een advertentie: voor een kwartje was de ‘Monster-Etalage’ een paar dagen te zien in het Paleis voor Volksvlijt in Amsterdam.'),
 ('1876-01-07-nieuwe-goessche-courant', 'Nieuwe Goessche Courant', '7 januari 1876', 1, 'https://hdl.handle.net/21.12128/332096879', '34 en 38', 'Ook in Goes was het nieuws. Een winkelier daar kreeg het Arnhemse reukwater binnenkort in de verkoop.'),
 ('1876-05-15-nieuws-van-den-dag', NVDD, '15 mei 1876', 5, KB + 'ddd:010062539:mpeg21:a0064', None, 'Een verslaggever loopt op 27 april 1876 door de wereldtentoonstelling in Philadelphia, terwijl er nog overal wordt getimmerd. In de Nederlandse afdeling ziet hij de fontein van Eau de Cologne van Arnhem.'),
 ('1876-07-25-nieuws-van-den-dag', NVDD, '25 juli 1876', '2 en 3', KB + 'ddd:010062602:mpeg21:a0007', '38, 39 en 52', 'Een brief uit Philadelphia over Nederlandse schilderijen, het lakwerk van Nooyen uit Rotterdam en de Arnhemse Eau de Cologne-fontein. De fontein spuit uit drie slangenkoppen in drie vazen, en de keizerin van Brazilië krijgt een etui met reukwater.'),
 ('1876-09-04-dagblad-van-zuidholland', ZH, '4 september 1876', 5, KB + 'MMKB19:000887056:mpeg21:a00045', None, 'Een correspondent van de Haarlemse Courant sluit zijn brieven over de wereldtentoonstelling in Philadelphia af. Hij prijst de bonte etalage van de Arnhemse fabriek, maar meldt dat het reukwater in de fontein is vervangen door gewoon water.'),
 ('1876-09-22-nieuws-van-den-dag', NVDD, '22 september 1876', 2, KB + 'ddd:010062663:mpeg21:a0007', '63', 'Een brief uit Philadelphia over de Russische afdeling, met zilverwerk, malachiet en bont. Aan het eind hoort de schrijver dat de heer Starke van de Eau de Cologne-fontein dood en begraven is.'),
 ('1877-03-24-arnhemsche-courant', AC, '24 maart 1877', 2, KB + 'MMKB08:000095138:mpeg21:a0003', None, 'Terug in Arnhem: een ‘kolossale vergulde beeldengroep’ uit de etalage van Philadelphia staat tussen de prijzen van een loterij voor de Ambachtsschool.'),
 ('1878-02-04-arnhemsche-courant', AC, '4 februari 1878', 2, KB + 'MMKB08:000095332:mpeg21:a0024', 'deel 2', 'Een aankondiging: de etalage staat met ‘werkende Fonteinen’ in de grote zaal van het Nutsgebouw in Arnhem, voordat ze naar Parijs gaat.'),
 ('1878-07-31-rotterdamsch-nieuwsblad', RN, '31 juli 1878', 5, KB + 'ddd:011006246:mpeg21:a0041', '38', 'B. v. S. vindt de hele Nederlandse afdeling in Parijs een rommeltje. De Arnhemse fabriek hoort volgens de schrijver nog bij de besten, maar de fontein zelf krijgt een vernietigend oordeel.'),
 ('1878-10-07-dagblad-van-zuidholland', ZH, '7 oktober 1878', 1, KB + 'MMKB19:003585031:mpeg21:a00002', None, 'In een open brief klaagt J.D.D. over de Nederlandse nijverheid op de wereldtentoonstelling in Parijs: te weinig inzenders, lelijk uitgestald en nauwelijks uitleg. Alleen bij de Arnhemse fabriek stond genoeg personeel, maar de fontein was volgens hem niet mooi en gaf een paar dunne straaltjes water.'),
 ('1879-08-25-rotterdamsch-nieuwsblad', RN, '25 augustus 1879', 5, KB + 'ddd:011006498:mpeg21:a0017', '38', 'Een verslaggever loopt over de nijverheidstentoonstelling in Arnhem, van zadels en scheepjes tot touw, verf en zeep. Hij eindigt bij de eau-de-cologne-fontein: het voetstuk vindt hij verbazend plomp, maar het geheel maakt een verrassende indruk.'),
]
# waar het bericht op de krantenpagina staat, op volgorde van B; gemeten aan de scan
PLEK = [
 'onder het midden in de tweede kolom, daarna bovenaan in de derde',
 'rechts, net onder het midden',
 'links, in de onderste helft',
 'links, iets boven het midden',
 'helemaal rechts, halverwege',
 'links, in de bovenste helft',
 'helemaal rechtsonder',
 'linksonder, daarna bovenaan in de middelste kolom',
 'begint in de derde kolom, iets boven het midden, en loopt door bovenaan de vierde',
 'onderaan pagina 2, over alle vier de kolommen. Loopt door linksonder op pagina 3',
 'begint onderaan de vierde kolom en loopt door bovenaan de vijfde',
 'begint in de tweede kolom, in het bovenste deel van de pagina, loopt door in de derde en eindigt bovenaan de vierde',
 'tweede kolom, iets boven het midden',
 'helemaal rechtsboven',
 'begint in de vierde kolom, onder het midden van de bladzijde, en loopt door in de vijfde, tot onderaan. De fontein staat onderaan de vijfde kolom',
 'begint in de eerste kolom, iets boven het midden, vult de drie kolommen daarna en eindigt bovenaan de vijfde. De fontein staat in de derde kolom, iets onder het midden',
 'begint onderaan in de tweede kolom, vult de hele derde kolom en eindigt bovenaan in de vierde. De fontein staat aan het slot',
]
assert len(PLEK) == len(B)
# Voor het rechterdeel van de kijker: wat er staat, en apart daarvan de eigen duiding. Op volgorde van B; gelezen in de uitsneden.
UITLEG = [
 ('De krant zag de etalage in aanbouw in de zinkfabriek van Van der Made. De fontein is ongeveer zes meter hoog, het voetstuk met de drie bekkens ruim vijf meter breed. Drie bekken zitten verborgen tussen groen en spuiten naar drie kommen, ongeveer twee el verderop. Het reservoir bevat 300 liter, genoeg voor een dag. Het voetstuk vangt het reukwater weer op en dient ook als bergkast. Dames krijgen gratis flesjes.',
  'Dit is de belangrijkste tekst over hoe de fontein werkte. De breedte klopt niet met de plattegrond uit Philadelphia, waarop het voetstuk ongeveer 3,5 meter breed is.'),
 ('Volgens de krant durft de Nederlandse nijverheid grote kosten te maken voor Philadelphia. De roem van Farina uit Keulen verbleekt, want elders maakt men het water nu beter. Arnhem wil daar met Keulen wedijveren. Daarvoor wordt naar een tekening van Cuypers een fontein van zink gemaakt, zes meter hoog en vijf meter breed. Er gaat 300 liter in het reservoir. Om de kommen staan gevulde flessen.',
  'Het bericht lijkt een samenvatting van het stuk in de Arnhemsche Courant van een dag eerder. Nieuw is dat het materiaal er met zoveel woorden bij staat: zink. Door een vouw in het papier ontbreekt op de scan een regel, waar de naam van de fabriek stond. In de voorgelezen tekst is die plek kort ingevuld.'),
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
 ('Dit is de tweede brief van een verslaggever uit Philadelphia. Hij schreef hem op 27 april 1876, bijna twee weken voor de opening. In het grote hoofdgebouw wordt nog hard gewerkt. Het front van de Nederlandse afdeling is al klaar, met donkere gordijnen, gouden kwasten, vlaggen en ‘Je Maintiendrai’. Binnen staan nog kisten en gereedschap tussen de uitgestalde spullen. Daar ziet hij ook de fontein van Eau de Cologne van Arnhem. Op de achtergrond staat het bureau van de Nederlandse commissie. Daarna loopt hij langs andere landen en over het onaffe terrein.',
  'De brief stond pas op 15 mei in de krant, maar is van 27 april. De fontein was dus al vóór de opening op 10 mei te zien in de zaal. Of ze toen helemaal klaar was en al spoot, staat er niet. Over hoe ze eruitzag zegt de verslaggever ook niets. Wel krijgen we een beeld van de zaal eromheen, met Brazilië als buur.'),
 ('Dit is de vijftiende brief uit Philadelphia, van 12 juli 1876. Eerst vertaalt de schrijver een lovend stuk uit de New York Times over schilderijen van Weissenbruch en Van de Sande Bakhuijzen. Daarna bekijkt hij het lakwerk van Nooyen uit Rotterdam. Dat lakwerk en de Arnhemse fontein trekken volgens hem de meeste dames. De etalage staat voor het bureau van de Nederlandse Hoofdcommissie, op een niet al te gunstige plek. Uit drie slangenkoppen spuit het water in drie vazen, en dames mogen hun zakdoek toesteken. P.M. Starke kreeg met moeite toestemming om te verkopen en gaf de keizerin van Brazilië een etui met Eau de Cologne. De brief eindigt met de politie op het terrein, waar veel mensen werken die door de crisis hun baan kwijt zijn.',
  'Draken, slangen of bekken: het gaat steeds om dezelfde drie spuiters. De plek past bij de plattegrond van de Nederlandse afdeling. De naam van de architect is hier verhaspeld tot ‘Kuipers, van Haarlem’; bedoeld is P.J.H. Cuypers uit Amsterdam. Nieuw voor ons is dat het lakwerk van Nooyen volgens de schrijver maar een stap verderop stond. Hoe letterlijk we die ene stap moeten nemen, weten we niet.'),
 ('De krant neemt stukken over uit een brief aan de Haarlemse Courant. De schrijver vindt de Arnhemse inzending in de warme augustusdagen de aangenaamste van de Nederlandse afdeling. In Amsterdam vonden sommigen haar wat te bont van kleur. In Philadelphia sluit ze aan op de nog bontere balustrade van Brazilië en doet ze het goed. Agent Starke laat vooral dames van het reukwater genieten, en er wordt veel verkocht. De fontein gaf de hele afdeling een frisse geur, maar spuit de laatste tijd gewoon water. De keizer van Brazilië kreeg een kristallen etui met flesjes voor zijn vrouw. Aan het eind betreurt de schrijver dat veel grote Nederlandse fabrikanten ontbreken, en hij hoopt dat zij over twee jaar wel naar Parijs komen.',
  'Het bericht laat zien dat er in Philadelphia eerst echt reukwater uit de fontein kwam en later gewoon water. Waarom dat veranderde, staat er niet bij. De bonte kleuren vielen tijdgenoten op, en dat past bij de presentatietekening. Doordat zoveel grote bedrijven wegbleven, viel de Arnhemse inzending misschien extra op, maar dat zegt de schrijver niet zelf.'),
 ('Dit is de vierentwintigste brief uit Philadelphia, van 21 augustus 1876. Bijna de hele brief gaat over de Russische afdeling, met zilverwerk, malachiet, bont en bronzen beeldjes. Daarna vertelt de schrijver over de dag van New Jersey, de staat waar hij zelf woont. Het is zijn onplezierigste dag op de tentoonstelling. In het Nederlandse paviljoen hoort hij dat de heer Starke van de Eau de Cologne-fontein dood en begraven is. Ene Bentta is op pad om diens spullen te regelen. Hij noemt Starke een trouwe, onvermoeibare jongeman. Zijn dood komt volgens hem door het harde werken en de verschrikkelijke hitte.',
  'Het bericht zegt niets over de fontein zelf, maar geeft de man erachter een gezicht. Starke overleed op 20 augustus, een dag voor de datum boven deze brief. Dan is hij wel heel snel begraven, of de brief is later afgemaakt. Dat weten we niet. Wie Starke opvolgde, staat er niet bij.'),
 ('In het Nutsgebouw in de Weerdjesstraat gaat een tentoonstelling open met de prijzen van een loterij. Dames uit Arnhem zamelen zo geld in voor gereedschap voor leerlingen van de Ambachtsschool. De zaal is omgetoverd tot een tuin. In het midden staat een kolossale vergulde beeldengroep uit de etalage van Philadelphia. Links ontspringt een eau de cologne-fontein uit een rotsje tussen het groen. De krant prijst ook het werk van de leerlingen en de handwerken van de dames.',
  'De beeldengroep komt van de fontein, maar welke beelden het waren staat er niet. De krant van een dag eerder noemt twee springende fonteinen. Die links lijkt een ander, kleiner stuk dan de grote fontein. Het bericht wijst er wel op dat de beelden verguld waren.'),
 ('De afdeling Arnhem van de Maatschappij tot Nut van ’t Algemeen toont de etalage met werkende fonteinen in de grote zaal van het Nutsgebouw. Ze gaat naar de tentoonstelling in Parijs en is in Philadelphia bekroond met een medaille. De zaal is op zondag en maandag open. ’s Ochtends kost de toegang 10 cent, ’s middags 25 cent. De opbrengst is voor de armen.',
  'De fontein was dus tussen Philadelphia en Parijs terug in Arnhem, en het water liep nog. Olaf Janssen beschreef dit al in deel 2 van zijn artikel, dat op de linkermuur hangt. ’s Ochtends was de toegang goedkoper, misschien om ook mensen met minder geld binnen te laten.'),
 ('De schrijver, B. v. S., begint met een grap over een karige maaltijd bij een dominee. Zo karig is ook de Nederlandse afdeling. Die lijkt op een doolhof en heeft de Staat al een half miljoen francs gekost. De Arnhemse fabriek hoort bij de inzenders die het nog het best doen. Haar etalage vindt de schrijver toch smakeloos, met Griekse vazen, Arabische versiering, middeleeuwse beelden en Hollandse leeuwen door elkaar. Dat Cuypers dit ontwierp, kan de schrijver moeilijk geloven. Het geheel is hard rood en lelijk groen geverfd. De hoofdcommissie zette er een beschot omheen met blauw katoen en oranje vlaggendoek.',
  'Dit is een van de beste bronnen voor de kleuren, juist omdat de schrijver ze zo lelijk vindt. Ook de beelden, de vazen en de leeuwen zijn goed te herkennen. Het beschot met blauw en oranje kwam volgens dit bericht van de hoofdcommissie, niet van de fabriek. Het hele artikel laat zien dat de schrijver over bijna alles mopperde. Wie B. v. S. was, weten wij niet.'),
 ('Het stuk is een open brief van iemand die met J.D.D. ondertekent. De schrijver was in Parijs en vond de Nederlandse afdeling ‘abominable’. Veel fabrikanten zijn weggebleven, de spullen zijn smakeloos uitgestald en bijna niemand geeft uitleg. Alleen bij de Arnhemse Eau de Cologne-fabriek vond de schrijver genoeg voorlichting, van twee heren en een jonge dame. Mooi vindt hij de etalage niet: er staan weinig flacons en uit de fontein komen een paar dunne straaltjes water. De dame giet eau de cologne op zakdoeken, volgens hem van matige kwaliteit. De heren verkopen kleine flesjes voor een hoge prijs. Het meest ergert hij zich aan de poppen in Nederlandse klederdracht.',
  'De schrijver is boos op de hele Nederlandse afdeling, niet alleen op de fontein. Zijn oordeel over de fontein moet je dus zo lezen. Zijn opmerking dat er bij Arnhem wel personeel stond, is half een compliment en half spot. De ‘dunne straaltjes’ zijn een aanwijzing voor hoe het water eruitzag. In de zaal zijn de stralen daarom dun gehouden. Wie J.D.D. was, weten we niet, maar hij lijkt zelf bij de krant betrokken te zijn.'),
 ('De verslaggever schrijft op 22 augustus vanuit Arnhem. Hij bespreekt zadelmakerswerk, scheepsmodellen, touw, verf, oliën, zeep en chemische producten. De etalage van de Arnhemse fabriek bewaart hij voor het laatst. Hij noemt haar prachtig, maar vindt het voetstuk verbazend plomp. De springende fonteinen vallen in drie bassins. Er staan talloze kristallen flacons op sierlijke etagères, en de fontein zelf wordt door beelden gedragen. Veel bezoekers blijven staan om de geur op te snuiven. Hij vraagt zich af of eau d’Arnhem geen betere naam zou zijn.',
  'De kristallen flacons op sierlijke etagères steunen helder glas op de etages van het model. Het voetstuk was in 1879 misschien veranderd, maar dat staat hier niet. De foto van achteren hoort bij deze tentoonstelling. De fabriek is hier ingedeeld tussen zeep, oliën en chemische producten. Of zij ook in de zaal daartussen stond, is niet zeker.'),
]
assert len(UITLEG) == len(B)
def strook(f):
    "de uitsnede uit bronnen/kranten; een lange strook wordt smaller gemaakt, anders is hij te zwaar om te laden"
    im = Image.open(BRON / (f + '.jpg')).convert('RGB')
    return im.resize((900, round(im.height * 900 / im.width)), 3) if im.height > 5000 and im.width > 900 else im
def bewaar(im, f):
    "WebP is een derde kleiner dan JPG, maar kan niet hoger zijn dan 16383 beeldpunten"
    src = f"site/beelden/kranten/{f}.{'jpg' if im.height > 16000 else 'webp'}"
    im.save(W / src, quality=74, **({'optimize': True, 'progressive': True} if src.endswith('jpg') else {'method': 4})); return src
def main():
    UIT.mkdir(parents=True, exist_ok=True); L = []
    for (f, krant, datum, p, url, noot, tekst), plek, (staat, duiding) in zip(B, PLEK, UITLEG):
        if f:
            im = strook(f); src, wand = bewaar(im, f), f'site/beelden/kranten/{f}-muur.jpg'
            k = leg(im); m = 640 if k.size == im.size else 1500; k = k.resize((m, round(k.height * m / k.width)), 3); k.save(W / wand, quality=80, optimize=True)
        else: src = wand = 'site/beelden/bronnen/advertentie-1876.jpg'; im = k = Image.open(W / src)
        L.append({'src': src, 'wand': wand, 'maat': im.size, **({'wandmaat': k.size} if im.height > im.width * GRENS else {}), 'titel': f'{krant}, {datum}', 'kaart': [datum, krant.split(':')[0]], 'tekst': tekst, 'staat': staat, 'duiding': duiding, 'plek': plek, **({'passage': PASSAGES[f]} if f in PASSAGES else {}), 'url': url, 'bij': f'p. {p}, ' + ('Collectie Zeeland' if 'hdl.handle.net' in url else 'Delpher')})
    (W / 'site/berichten.js').write_text('// Gemaakt door scripts/website/maak_berichten.py\nexport const BERICHTEN = ' + json.dumps(L, ensure_ascii=False, indent=1) + ';\n', 'utf-8')
    print(len(L), 'berichten,', sum(p.stat().st_size for p in UIT.glob('*-muur.jpg')) // 1024, 'kB op de muur,', sum(p.stat().st_size for p in UIT.glob('*.*')) // 1024, 'kB samen')
def meer():
    """Berichten die alleen op de krantenpagina en in het verhaal staan, niet aan de muur van de 3D-zaal."""
    L = []
    for b in MEER:
        im = strook(b['bestand'])
        if im.width > 1400: im = im.resize((1400, round(im.height * 1400 / im.width)), 3)
        src = bewaar(im, b['bestand'])
        L.append({'src': src, 'maat': im.size, 'soort': b['soort'], 'titel': f"{b['krant']}, {b['datum']}", 'kaart': [b['datum'], b['krant']], 'kort': b['kort'], 'tekst': b['samenvatting'], 'staat': b['staat'], 'duiding': b['duiding'], 'plek': b['plek'][0].lower() + b['plek'][1:].rstrip('.'), **({'passage': PASSAGES[b['bestand']], 'passagenaam': f"Naar de {b['soort']}"} if b['bestand'] in PASSAGES else {}), 'url': b['url'], 'bij': (f"p. {b['pagina']}, " if b['pagina'] else '') + ('Delpher' if 'resolver.kb.nl' in b['url'] else 'Wikimedia Commons')})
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
''' + '\n'.join(f"| {b['noot'] or 'Geen'} | [{b['krant']}, {b['datum']}{', p. ' + str(b['pagina']) if b['pagina'] else ''}]({b['url']}) | {b['soort']} | [{b['bestand']}.jpg]({b['bestand']}.jpg) | {b['plek']} | {b['samenvatting']} |" for b in MEER) + NOTENKOP + '\n'.join(f"| {re.sub('[a-z]', '', n['noot'])} | [{n['krant']}, {int(n['datum'][8:])} {MAANDEN[int(n['datum'][5:7]) - 1]} {n['datum'][:4]}, p. {n['pagina']}](https://resolver.kb.nl/resolve?urn={n['artikel']}) | [{n['bestand']}.jpg]({n['bestand']}.jpg) | {n['titel_nl']}{achter(n['bestand'])} |" for n in NOTEN) + PRESKOP + '\n'.join(presrij(n) for n in PRES) + '\n' + STAART, 'utf-8')
MAANDEN = 'januari februari maart april mei juni juli augustus september oktober november december'.split()
VERBAND = json.loads((W / 'scripts/kranten/uitleg.json').read_text('utf-8')); achter = lambda f: '. *Achtergrond, noemt de fabriek niet.*' if 'verband' in VERBAND.get(f, {}) else ''
NOTEN = json.loads((W / 'scripts/kranten/noten.json').read_text('utf-8'))
PRES = json.loads((W / 'scripts/kranten/presentaties.json').read_text('utf-8'))
DEELNAAM = {'d1': 'deel 1', 'd2': 'deel 2', 'lv': 'lange versie'}
def presrij(n):
    dia = {}
    for d in n['dia']: a, b = d.split(':'); dia.setdefault(DEELNAAM[a], []).append(b)
    link = 'https://resolver.kb.nl/resolve?urn=' + n['artikel'] if 'artikel' in n else n['url']
    return f"| {'<br>'.join(f'{k} dia ' + ', '.join(sorted(v, key=int)) for k, v in dia.items()) or 'Niet in de presentaties, later gevonden'} | [{n['krant']}, {int(n['datum'][8:])} {MAANDEN[int(n['datum'][5:7]) - 1]} {n['datum'][:4]}, p. {n['pagina']}]({link}) | [{n['bestand']}.jpg]({n['bestand']}.jpg) | {n['titel_nl']}{achter(n['bestand'])} |"
PRESKOP = """

## Berichten uit de presentaties

Olaf Janssen gebruikte deze berichten in drie presentaties. Ze zijn opnieuw en in hun geheel uitgeknipt en staan op de krantenpagina.
De plek op de pagina staat op het plaatje in [het controleoverzicht](../../commons/controle.html). Akten en brieven staan in [bronnen/archief](../archief/README.md).

| Presentatie | Krant | Uitsnede | Wat het is |
|---|---|---|---|
"""
NOTENKOP = """

## Berichten uit de noten van deel 2

Deze staan op de krantenpagina. Ze zijn nog niet nagekeken voor Wikimedia Commons. De plek op de pagina staat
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
- Elk bericht staat er helemaal op. Loopt het over meer kolommen of pagina's, dan staan de delen in leesvolgorde onder elkaar.
- Er zijn twee uitzonderingen. Van de bekroningen in De Tijd van 20 september 1883 staat hier het eerste deel, tot het kopje over de koloniale
  tentoonstelling. Van lijsten, zoals de rol van de rechtbank, staat alleen het punt over de fabriek hier.
- Het bericht uit Goes is door Olaf Janssen uitgeknipt. De twee delen zijn op gelijke breedte aan elkaar gezet;
  de losse delen staan in `../aangeleverd`.
- Het bericht van 4 februari 1878 is door Olaf Janssen aangedragen. De uitsnede komt van
  [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Aankondiging_bezichtiging_reukwaterfontein_van_Cuypers_in_het_Nutsgebouw_in_Arnhem,_Arnhemsche_courant_04-02-1878.jpg).
- Aan de scans zelf is verder niets veranderd.
- Het bericht in Het nieuws van den dag van 25 juli 1876 is ook overgenomen door andere kranten, waaronder de
  Arnhemsche Courant van 26 juli, het Venloosch weekblad en De Grondwet. Die zijn niet uitgeknipt.
- Bepalen waar een bericht begint en eindigt: `python scripts/kranten/lees_artikel.py`. Nakijken: `python scripts/kranten/controleer_uitsneden.py`.
- Uitknippen: `python scripts/kranten/knip_berichten.py`, en voor de noten van deel 2 `python scripts/kranten/knip_noten.py`. Website en deze tabel: `python scripts/website/maak_berichten.py`.
"""
if __name__ == '__main__': main(); meer(); tabel()
