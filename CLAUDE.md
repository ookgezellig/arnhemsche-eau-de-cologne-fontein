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
- De fontein was niet in Leeuwarden (1881) of Amsterdam (1883). De jaren na 1897 onderzoekt Olaf nog.

## Website

- De html-bestanden in de hoofdmap worden gemaakt met `python scripts/website/bouw.py`. Pas ze niet met de hand aan.
  De teksten staan in `scripts/website/paginas/` en in de md-bestanden.
- Bekijk wijzigingen op een groot scherm en op telefoonformaat voordat je ze online zet.
- Voorgelezen berichten krijgen alleen de mannenstem.
- Elk beeld krijgt een link naar de instelling die het bewaart. De links staan in `site/herkomst.js`. Link alleen naar Wikimedia Commons
  als daar precies hetzelfde bestand staat.
- Verandert er een onderdeel of figuur? Maak dan de printbestanden opnieuw: `scripts/exporteren.py` voor de fontein, `scripts/figuren_printen.py` voor de mensen
  in de zaal, en daarna altijd `scripts/website/maak_printbestanden.py`.
- Elke knop bij het 3D-model heeft een toets en staat in het venster Toetsen. Een nieuwe parameter in een webadres komt op de pagina Webadressen.
- Geel is alleen voor het voorlezen. Zoekwoorden en aangewezen dingen zijn roze.
- Beweegt er iets in de zaal, breng de bezoeker er dan eerst naartoe.
- De site moet blijven voldoen aan WCAG 2.2 AA. Klopt de pagina Toegankelijkheid niet meer, pas die dan aan.
- Gebruik geen officieel LEGO-logo. Zeg bij elke bouwmanier eerlijk of die al is uitgeprobeerd.
- Zelf maken staat overal van makkelijk naar moeilijk: bouwplaat, lagenmodel, 3D-printen, hout, Lego.
- Figuren en wapenschilden krijgen geen zwaarden, pijlen of andere wapens.

## Wikimedia Commons

- Upload niets voordat Olaf het in `commons/controle.html` heeft nagekeken en akkoord geeft.

## Documentatie bijhouden

- Nieuwe vondsten in `BEVINDINGEN.md`, ideeën voor later in `BACKLOG.md`, wijzigingen per dag in `CHANGELOG.md`.
