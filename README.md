# De Arnhemsche Eau de Cologne-fontein in 3D

Een reconstructie van de parfumfontein die P.J.H. Cuypers ontwierp voor de Arnhemsche Eau de Cologne
Fabriek en die in 1876 op de wereldtentoonstelling in Philadelphia stond. Van de fontein zelf is na
1879 niets meer bekend. Dit model is gemaakt naar foto's, een plattegrond, een prent, de ontwerptekening en
krantenberichten, door Olaf Janssen samen met Claude, een AI-model, op 25 en 26 december 2026.

**[Bekijk de fontein op de website](https://ookgezellig.github.io/arnhemsche-eau-de-cologne-fontein/)**: lees waarom hij werd gemaakt, loop er in 3D omheen,
blader door de oude kranten of bouw hem zelf.

![Foto uit circa 1876 en het model vanaf hetzelfde standpunt](beelden/renders/foto-en-model.jpg)

- **[Bevindingen](BEVINDINGEN.md):** wat het namaken aan nieuws over de fontein opleverde
- **[Hoe deze site is gemaakt](BOUWVERHAAL-SITE.md):** kranten zoeken, uitknippen, handschrift lezen en laten voorlezen
- **[Hoe het 3D-model is gemaakt](BOUWVERHAAL.md):** van de eerste foto tot de zaal en de printbestanden
- **[Printen en in elkaar zetten](PRINTEN.md):** printer, materiaal en bouwvolgorde
- **[Bronnen en keuzes](BRONNEN.md):** wat zeker is, wat geschat is en wat is ingevuld
- **[Wat er is veranderd](CHANGELOG.md):** de wijzigingen per dag
- **[Alle vragen en antwoorden](PROMPTS.md)** uit het gesprek met Claude

## Het model

| | Model | Echte fontein, geschat |
|---|---|---|
| Schaal | circa 1:12,8 | |
| Voetstuk | 27 x 27 cm | 3,46 x 3,46 m |
| Hoogte | 44,4 cm | circa 5,7 m |
| Vrouw ernaast | 12,5 cm | 1,60 m (aanname) |

De ware maten zijn schattingen. Zie [bevinding 6](BEVINDINGEN.md#6-de-ware-grootte).

## Printen

**Er is nog niets geprint.** Maak eerst een proefstuk en laat iemand met printervaring meekijken. Lees
[de aanwijzingen](PRINTEN.md).

| Map | Wat |
|---|---|
| [3d-modellen/printen/3mf](3d-modellen/printen/3mf) | 72 printstukken met kleuren, in printstand. De naam eindigt op het aantal keer printen |
| [3d-modellen/printen/stl](3d-modellen/printen/stl) | Dezelfde vormen per kleurdeel, voor wie zelf wil indelen |
| [3d-modellen/printen/stl-een-geheel](3d-modellen/printen/stl-een-geheel) | STL van elk printstuk met meer kleuren, tot één vorm samengevoegd |
| [3d-modellen/figuren](3d-modellen/figuren) | De 14 figuren uit de zaal: 3MF met kleuren en STL, een vrouw is 14 cm hoog |
| [beelden/bouwtekeningen](beelden/bouwtekeningen) | Aanzichten, doorsneden, uit elkaar getrokken beeld en een werkblad per printstuk |

In het [3D-model op de site](https://ookgezellig.github.io/arnhemsche-eau-de-cologne-fontein/) staan de printbestanden onder elk onderdeel en elk figuur.

Alles past op een bed van 250 x 250 mm. De reling is een messing staaf van 2 mm.

## Van karton, hout of steentjes

| Wat | Waar | Getest? |
|---|---|---|
| Bouwplaat, 7 vellen A4 en 2 vellen uitleg, 25,5 cm hoog | [bouwplaat](bouwplaat) | Nog niet nagebouwd |
| Kijkdoos van de zaal met de fontein, 9 vellen A4 en 2 vellen uitleg | [kijkdoos](kijkdoos) | Nog niet nagebouwd |
| Lagenmodel van karton: 85 lagen van 3 mm en losse figuren van 2 mm, op 27 vellen A4, 33 cm hoog. Ook voor de lasersnijder | [lagenmodel](lagenmodel) | Nog niet gesneden |
| Lasersnijbestanden voor 4 platen triplex van 3 mm, 37,6 cm hoog, met handleiding | [lasersnijden](lasersnijden) | Nog niet gesneden |
| Freesbestanden (CNC) voor dezelfde houten fontein, met handleiding | [frezen](frezen) | Nog niet gefreesd |
| Ontwerp van 2390 steentjes, 42,4 cm hoog | [ontwerp/steentjes](ontwerp/steentjes) | Nog niet gebouwd |

## Bekijken

| Bestand | Waarvoor |
|---|---|
| [fontein-licht.glb](3d-modellen/bekijken/fontein-licht.glb) | Snel bekijken in een 3D-viewer |
| [fontein-hoge-resolutie.glb](3d-modellen/bekijken/fontein-hoge-resolutie.glb) | Alle details, bijvoorbeeld voor Blender |

## Nog te doen

Zie [BACKLOG.md](BACKLOG.md). De belangrijkste open punten zijn een proefprint, de controle van de berichten voor Wikimedia Commons, de licentie en het nagaan van de rechten op de bronbeelden.

## Wat staat waar

```
README.md         dit overzicht
BEVINDINGEN.md    nieuwe bevindingen over de fontein, met zekerheid
BOUWVERHAAL-SITE.md  hoe het onderzoek en de site ontstonden
BOUWVERHAAL.md    hoe het 3D-model ontstond
PRINTEN.md        hoe je het print en in elkaar zet
BRONNEN.md        bronnen, verschillen en keuzes
HOSTING.md        waar de site en de bronnen kunnen staan als het te groot wordt
DODE-LINKS.md     links uit de presentaties die niet meer werken
BRONNEN-UITZOEKEN.md  bronnen waar nog een link of recht ontbreekt
PROMPTS.md        het gesprek
CHANGELOG.md      wat er per dag is veranderd
BACKLOG.md        wat nog open staat
bronnen/          artikelen, foto's, tekeningen, krantenberichten en archiefstukken, ongewijzigd
3d-modellen/
  printen/        3MF met kleuren en STL, in printstand
  figuren/        de mensen in de zaal: 3MF met kleuren en STL
  bekijken/       GLB van het geheel
kijkdoos/         de zaal met de fontein als kijkdoos, als pdf
bouwplaat/        de fontein van karton, als pdf
lagenmodel/       de fontein in lagen van karton: pdf, SVG en DXF
lasersnijden/     de fontein van hout: SVG, DXF en handleiding
frezen/           dezelfde houten fontein voor een freesmachine
downloads/        zips met alle bestanden per bouwmanier en een handleiding, en in vellen/ elk vel los als pdf en JPG
commons/          voorstel voor Wikimedia Commons, met een pagina om het te controleren
beelden/
  bouwtekeningen/ aanzichten, doorsneden en werkbladen per deel
  onderzoek/      metingen op foto en tekening
  renders/        beelden van het model
ontwerp/          bronbestanden van het model en de generator
scripts/          export, tekeningen, metingen en website
*.html, site/     de website, gemaakt met scripts/website/bouw.py. Pas de html niet met de hand aan
```
