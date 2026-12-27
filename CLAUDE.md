# Afspraken voor Claude in deze repo

## PROMPTS.md continu bijwerken

Werk `PROMPTS.md` bij elk nieuw bericht van Olaf bij, ook als hij alleen iets vraagt.
Dat gaat met het gesprekslogboek van Claude Code, vanuit de hoofdmap van de repo:

```bash
python scripts/prompts_bijwerken.py ~/.claude/projects/*arnhemsche*/*.jsonl
```

- Geef altijd alle logboeken mee, want het script schrijft het bestand helemaal opnieuw.
  Wordt het aantal prompts lager dan voorheen, dan ontbreekt er een logboek: zet dan de
  vorige versie terug.
- Pas `PROMPTS.md` niet met de hand aan.
- Het bestand is bedoeld om openbaar te delen. Controleer op persoonlijke gegevens voordat
  je het commit.
- Geplakte beelden komen ook op de gesprekspagina. Het script noemt nieuwe beelden; bekijk ze
  eerst op persoonlijke gegevens en zet ze dan met een omschrijving in `scripts/gesprek_beelden.json`.
- Je laatste antwoord staat er pas in als het script daarna nog eens draait. Dat gebeurt
  dus bij het volgende bericht.

## Bronnen

- Het model toont de fontein zoals die in 1876 in Philadelphia stond, met de wapens van
  Nederland, Keulen en de Verenigde Staten.
- Bij verschil gaan de foto's van de uitgevoerde fontein voor op Cuypers' ontwerptekening.
  Kleuren komen van de presentatietekening.
- Maak in alle documentatie onderscheid tussen wat een bron laat zien en wat is ingevuld.
- Laat bronbestanden inhoudelijk ongewijzigd.
- Alle krantenuitsneden staan in `bronnen/kranten/` en heten `jjjj-mm-dd-krant.jpg`, met een kort achtervoegsel
  bij meer berichten uit dezelfde krant. De README daar wordt gemaakt door `scripts/website/maak_berichten.py`.
- Zoek in Delpher, en geef bij elk bericht de link en de plek op de pagina.
- Link naar het artikelnummer als dat klopt, en anders naar de juiste pagina. Loopt een bericht door, dan telt de pagina waar het begint.
  Controleer nieuwe links met `python scripts/kranten/controleer_links.py`.
- Knip altijd het hele artikel uit, van kop tot ondertekening, ook als het maar voor een klein deel over de fontein gaat. Loopt het door in andere kolommen of op een
  andere pagina, voeg de delen dan in leesvolgorde samen tot één beeld. Zo gaat het:
  1. `python scripts/kranten/lees_artikel.py <link>` leest het artikel uit de structuurdata van de KB, met de plek van elke alinea. Kijk ook zelf naar de pagina.
  2. Zet de vakken in `scripts/kranten/knip_berichten.py` en knip.
  3. `python scripts/kranten/controleer_uitsneden.py <werkmap> <naam>` toont wat er boven en onder staat. Bekijk dat.
  4. Schrijf de hele tekst over van de scan in `voorleesteksten/`. Een onleesbare plek wordt `[onleesbaar]`.
  5. Pas samenvatting, wat er staat en duiding aan, maak het geluid (`maak_voorlezen.py`) en de markering (`maak_meelezen.py`) opnieuw, en draai `maak_berichten.py`.
  6. Zet bij een lang artikel de eerste woorden van het stuk over de fontein in `scripts/kranten/passages.json`. Dan komt er een knop "Naar de fontein".
- Zet uitsneden nooit in een aparte map, ook niet bij een nieuwe zoekactie. Controleer eerst of het artikel er al is: zelfde krant en dag, dan de inhoud vergelijken.
- Berichten uit de presentaties staan in `scripts/kranten/presentaties.json` en worden geknipt met `knip_presentaties.py`. Daarna draai je `scripts/website/maak_corpus.py <werkmap>`,
  `scripts/commons/maak_voorstel.py <werkmap>` en `maak_berichten.py`.
- Elk artikel in `bronnen/kranten/` staat verkleind als WebP in `site/beelden/kranten/`. Alleen een heel lange strook blijft JPG. Wil Olaf een bericht niet op de site, zet dan `"niet_op_site": true` in `noten.json` of `presentaties.json`. Dat is zo bij 1924-06-07 en 1929-01-04. De scan in `bronnen/kranten/` blijft. De grote scan komt niet op een pagina.
- Akten, brieven en foto's staan in `bronnen/archief/`, met de gegevens in `scripts/website/archief.json`. Alles staat samen met de kranten op de tijdlijn (`tijdlijn.html`), op de dag waarop het in het verhaal gebeurde.
  Het zijn allemaal documenten die de geschiedenis van de fabriek vertellen. Maak geen aparte pagina per herkomst.
- Een akte of brief overschrijven: maak `scripts/website/handschrift/<naam>.txt`, regel voor regel met de plek op de scan. Draai `maak_handschrift.py <map>` en bekijk de vakken, dan `maak_voorlezen.py` en `bouw.py`.
- Zet geen schermafbeeldingen van Google of een andere website op de site. Dode links staan in `DODE-LINKS.md`.
- `bronnen/pptx/` komt nooit in de repo, want daar staan persoonlijke gegevens in.
- De fontein was niet in Leeuwarden (1881) of Amsterdam (1883). De jaren na 1897 onderzoekt Olaf nog.

## Website

- De html-bestanden in de hoofdmap worden gemaakt met `python scripts/website/bouw.py`. Pas ze niet met de hand aan.
  De teksten staan in `scripts/website/paginas/` en in de md-bestanden.
- Bekijk wijzigingen op een groot scherm en op telefoonformaat voordat je ze online zet.
- Het verhaal heeft drie hoofdstukken: voor de fontein (tot 1875), de fontein (tot en met 1879) en na de fontein. De nadruk ligt op de fontein en de 3D-werelden. Hoe het model is gemaakt en de maten zijn achtergrond.
- Deel 3 van Olafs PowerPoints, over de jaren na 1897, blijft dicht tot hij zegt dat het mag.
- Noemt een bericht de fabriek, de fontein, Starke of een andere medewerker niet? Zet dan in `scripts/kranten/uitleg.json` bij `verband` waarom het er toch bij hoort. Een langere samenvatting komt daar bij `tekst`.
- Voorgelezen berichten krijgen alleen de mannenstem.
- Elk beeld krijgt een link naar de instelling die het bewaart. De links staan in `site/herkomst.js`. Link alleen naar Wikimedia Commons
  als daar precies hetzelfde bestand staat.
- Verandert er een onderdeel of figuur? Maak dan de printbestanden opnieuw: `scripts/exporteren.py` voor de fontein, `scripts/figuren_printen.py` voor de mensen
  in de zaal, en daarna altijd `scripts/website/maak_printbestanden.py`, `scripts/website/zuinig_stl.py` en nog eens `maak_printbestanden.py`.
- Elke knop bij het 3D-model heeft een toets en staat in het venster Toetsen. Een nieuwe parameter in een webadres komt op de pagina Webadressen.
- Geel is alleen voor het voorlezen. Zoekwoorden en aangewezen dingen zijn roze.
- Beweegt er iets in de zaal, breng de bezoeker er dan eerst naartoe.
- De site moet blijven voldoen aan WCAG 2.2 AA. Klopt de pagina Toegankelijkheid niet meer, pas die dan aan.
- Gebruik geen officieel LEGO-logo. Zeg bij elke bouwmanier eerlijk of die al is uitgeprobeerd.
- Zelf maken staat overal van makkelijk naar moeilijk: kijkdoos, bouwplaat, lagenmodel, 3D-printen, hout, Lego.
- De site moet onder de 1 GB blijven, de grens van GitHub Pages. `bouw.py` telt bij elke keer bouwen hoe groot de site is en stopt boven 950 MB. Kijk
  daar bij elke toevoeging naar. Wordt het krap, begin dan met besparen bij de STL-bestanden, die zijn het grootst.
- Verandert er een bestand om te printen, te snijden of te frezen? Maak dan de zips opnieuw met `python scripts/website/maak_pakketten.py`.
- Verandert de kijkdoos, de bouwplaat of het lagenmodel? Maak dan de losse vellen opnieuw met `python scripts/website/maak_vellen.py`. Bied vellen aan als pdf en JPG, niet als WebP.
- Meer bronnen of links bij elkaar staan als losse punten onder elkaar, niet als één tekstblok.
- Verandert de zaal? Maak dan ook de kijkdoos opnieuw met `python scripts/kijkdoos.py beelden`.
- Wat nog laadt, heeft de vorm van wat er komt: grijze regels voor tekst, een kloppend blok in de maat van het beeld voor een beeld.
- Een download begint nooit vanzelf. Eerst een venster met wat het is en wat je ermee doet, met Annuleren.
- Figuren en wapenschilden krijgen geen zwaarden, pijlen of andere wapens.

## Wikimedia Commons

- Upload niets voordat Olaf het in `commons/controle.html` heeft nagekeken en akkoord geeft.

## Documentatie bijhouden

- Er zijn twee bouwverhalen. `BOUWVERHAAL-SITE.md` gaat over het onderzoek en de website: zoeken, uitknippen, overschrijven, voorlezen. `BOUWVERHAAL.md` gaat alleen over het 3D-model en het zelf maken.
  Komt er een nieuwe werkwijze bij of ging er iets mis, zet dat dan in het goede verhaal, liefst met een beeld van achter de schermen (`maak_bouwverhaalbeelden.py`).
- Nieuwe vondsten in `BEVINDINGEN.md`, ideeën voor later in `BACKLOG.md`, wijzigingen per dag in `CHANGELOG.md`.
