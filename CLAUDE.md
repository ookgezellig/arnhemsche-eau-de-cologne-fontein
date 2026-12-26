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
