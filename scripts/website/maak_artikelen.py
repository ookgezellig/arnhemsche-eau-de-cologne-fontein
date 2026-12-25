"""Maakt de drie artikelen van Olaf Janssen voor de linkermuur van de zaal en schrijft site/artikelen.js.
Gebruik: python scripts/website/maak_artikelen.py
De beelden in bronnen/artikelen komen van Wikimedia Commons: de voorkant van de twee pdf's (1239 breed, hier 960) en het hele krantenartikel."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
W = Path(__file__).resolve().parents[2]; UIT = W / 'site/beelden/artikelen'
C = 'https://commons.wikimedia.org/wiki/File:'
AHT = 'De_Arnhemsche_Eau_de_Colognefabriek,_1873-1937,_Reconstructie_van_een_bedrijfsgeschiedenis_aan_de_hand_van_historische_krantenberichten._'
A = [
 dict(b='2016-12-arnhems-historisch-tijdschrift-deel-1-voorkant', pdf=True, titel='Artikel (pdf): De Arnhemsche Eau de Colognefabriek, deel 1', kaart=['Artikel, deel 1 (pdf)', 'Arnhems Historisch Tijdschrift, 2016'],
  tekst='De geschiedenis van de fabriek van 1873 tot 1876, door Olaf Janssen. Dit is een pdf; klik voor de link.',
  staat='Dit is de voorkant van een pdf van 13 pagina’s. Olaf Janssen beschrijft de eerste jaren van de fabriek: de oprichting in 1873, de landelijke bekendheid en de wereldtentoonstelling van 1876 in Philadelphia. Op het omslag staat het ontwerp van Cuypers.',
  duiding='Dit artikel is het begin van deze reconstructie. Op p. 228 tot en met 230 staat hoe de fontein eruitzag en werkte, met de krantenberichten die hier aan de muur hangen.',
  url=C + AHT + 'Deel_1,_de_beginjaren_1873-1876_-_Arnhems_Historisch_Tijdschrift_Dec_2016_-_O.Janssen.pdf', knop='Lees de pdf op Wikimedia Commons', herkomst='Olaf Janssen, Arnhems Historisch Tijdschrift, december 2016. Licentie: CC BY-SA 3.0.'),
 dict(b='2017-12-arnhems-historisch-tijdschrift-deel-2-voorkant', pdf=True, titel='Artikel (pdf): De Arnhemsche Eau de Colognefabriek, deel 2', kaart=['Artikel, deel 2 (pdf)', 'Arnhems Historisch Tijdschrift, 2017'],
  tekst='De geschiedenis van de fabriek van 1877 tot 1897, door Olaf Janssen. Dit is een pdf; klik voor de link.',
  staat='Dit is de eerste pagina van een pdf van 12 pagina’s. Het tweede deel gaat over de jaren na Philadelphia: andere tentoonstellingen, ruzies voor de rechter, de verkoop in Nederlands-Indië en de breuk tussen de twee directeuren.',
  duiding='Hier staat dat de fontein is hergebruikt voor de tentoonstelling in Parijs. Op deze pagina zie je ook de aankondiging van 4 februari 1878, die op de achtermuur hangt.',
  url=C + AHT + 'Deel_2,_de_periode_1877-1897_-_Arnhems_Historisch_Tijdschrift_Dec_2017_-_O.Janssen.pdf', knop='Lees de pdf op Wikimedia Commons', herkomst='Olaf Janssen, Arnhems Historisch Tijdschrift, december 2017. Licentie: CC BY-SA 4.0.'),
 dict(b='2018-11-krant-5-jaar-delpher', titel='Een welriekende fontein uit Arnhem, november 2018', kaart=['November 2018', 'Krant 5 jaar Delpher'],
  tekst='Een artikel van Olaf Janssen in de krant bij het vijfjarig bestaan van Delpher.',
  staat='Delpher bestond in 2018 vijf jaar en vierde dat met een krant. Olaf Janssen vertelt daarin kort het verhaal van de fontein: de fabriek uit 1873, het predicaat Koninklijk, de opdracht aan Cuypers en de bezoeksters in Philadelphia. Het reukwater won er een prijs voor de uitstekende kwaliteit en de lage prijs.',
  duiding='Een goede korte inleiding als je de fontein nog niet kent. Het artikel noemt een hoogte van zes meter, zoals de krant van 1875. Of dat klopt, is niet zeker.',
  url=C + 'Artikel_Arnhemsche_Eau_de_Colognefontein_-_Krant_5_jaar_Delpher,_November_2018.jpg', bij='Wikimedia Commons', herkomst='Olaf Janssen, Krant 5 jaar Delpher, november 2018. Licentie: CC BY-SA 3.0.'),
]
def main():
    UIT.mkdir(parents=True, exist_ok=True); L = []
    for a in A:
        b, pdf = a.pop('b'), a.pop('pdf', False); im = Image.open(W / 'bronnen/artikelen' / (b + '.jpg')).convert('RGB'); im.save(UIT / (b + '.jpg'), quality=86, optimize=True, progressive=True); m = im.copy()
        if pdf: # label rechtsboven, alleen op de versie aan de muur
            d = ImageDraw.Draw(m); f = ImageFont.truetype(str(next(iter((Path('C:/Windows/Fonts')).glob('georgiab.ttf')), 'DejaVuSerif-Bold.ttf')), 62); w, h = 190, 96; x = m.width - w - 34; d.rectangle([x, 28, x + w, 28 + h], fill='#8c1f1f'); d.text((x + w / 2, 28 + h / 2), 'PDF', font=f, fill='#fbf1dc', anchor='mm')
        m.save(UIT / (b + '-muur.jpg'), quality=84, optimize=True); r = f'site/beelden/artikelen/{b}'
        L.append({'src': r + '.jpg', 'wand': r + '-muur.jpg', 'maat': im.size, **a, 'galerij': True, 'artikel': True})
    (W / 'site/artikelen.js').write_text('// Gemaakt door scripts/website/maak_artikelen.py\nexport const ARTIKELEN = ' + json.dumps(L, ensure_ascii=False, indent=1) + ';\n', 'utf-8'); print(len(L), 'artikelen')
if __name__ == '__main__': main()
