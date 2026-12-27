# Waar kan de site staan als hij groter wordt?

Onderzocht op 27 december 2026. De site is nu 946 MB en GitHub Pages stopt bij 1 GB. Er komen nog veel scans bij, bijvoorbeeld over Pieter Menso Starke.

## Advies

Laat de site op GitHub en haal eruit wat bezoekers niet nodig hebben. Dat is gratis en er verandert niets aan het webadres.

1. **Zet alleen online wat de site gebruikt.** Nu gaat de hele repo mee, ook `ontwerp/`, `commons/` en de grote scans in `bronnen/`. De bestanden blijven in de repo.
2. **Zet de printbestanden bij GitHub Releases.** Dat is de plek op GitHub voor downloads. De STL-bestanden zijn samen bijna 250 MB.
3. **Zet nieuwe scans op volle grootte in een archief.** Op de site komt een lichte versie, met een link naar het origineel.

Stap 1 en 2 samen maken ongeveer een halve GB vrij. Dat is een schatting. Een lichte versie van een brief is ongeveer 0,2 MB, dus daar passen er ruim duizend in.

## Voor de site zelf

| Waar | Kosten | Ruimte | Goed | Minder goed |
|---|---|---|---|---|
| [GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits) | Gratis | 1 GB, ook met een betaald account | Staat er al | Te klein voor alle bronnen |
| [Cloudflare Pages](https://developers.cloudflare.com/pages/platform/limits/) | Gratis | 20.000 bestanden van elk hooguit 25 MB | Geen grens van 1 GB gevonden | Enkele zips en 3D-bestanden zijn te groot |
| [Hetzner webhosting](https://www.hetzner.com/webhosting/) | Rond € 1,60 per maand voor 10 GB, rond € 4,12 voor 50 GB, zonder btw | 10 tot 300 GB | Alles op één plek, eigen domeinnaam | Je betaalt zolang de site bestaat |
| TransIP | Rond € 9 tot € 12 per maand voor 20 GB, zonder btw | 20 GB en meer | Nederlands bedrijf | Duurder. Bronnen noemen verschillende prijzen |

## Voor de grote bestanden

| Waar | Kosten | Ruimte | Goed | Minder goed |
|---|---|---|---|---|
| [GitHub Releases](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases) | Gratis | Tot 2 GB per bestand, geen grens aan het totaal | Zelfde account | Bedoeld om te downloaden, niet om beelden op een pagina te tonen |
| Wikimedia Commons | Gratis | Ruim genoeg | Goed vindbaar, ook voor Wikipedia | Alleen als de rechten vrij zijn |
| [Internet Archive](https://help.archive.org/help/uploading-tips/) | Gratis | Honderden GB | Vast adres, geschikt voor hele dossiers | Je hebt er een account nodig |
| [Zenodo](https://support.zenodo.org/help/en-gb/1-upload-deposit/80-what-are-the-size-limitations-of-zenodo) | Gratis | 50 GB en 100 bestanden per dossier | Je krijgt een DOI, handig in een boek of artikel | Veel losse scans moeten in een zip |
| [Cloudflare R2](https://developers.cloudflare.com/r2/pricing/) | 10 GB gratis, daarna $ 0,015 per GB per maand | Geen grens gevonden | Snel, geen kosten voor downloads | Technischer |

## Voor het dossier Starke

- Scans waarvan de rechten vrij zijn: Wikimedia Commons.
- Het hele dossier bij elkaar, om naar te verwijzen in een boek: Zenodo of Internet Archive.
- Op de site: lichte versies op de pagina over Starke.

Let bij brieven op de rechten. Die zijn van de schrijver en vervallen 70 jaar na diens dood. Kijk ook wat het archief toestaat waar de scan vandaan komt.

## Wat ik niet heb kunnen nagaan

- De prijzen van TransIP op hun eigen site. Vergelijkingssites spreken elkaar tegen.
- Of Hetzner en TransIP lastig doen over grote downloads.
- Ik heb nergens een account gemaakt en niets uitgeprobeerd.
