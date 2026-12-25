# De Arnhemsche Eau de Cologne-fontein in 3D

Een reconstructie van de parfumfontein die P.J.H. Cuypers ontwierp voor de Arnhemsche Eau de Cologne
Fabriek en die in 1876 op de wereldtentoonstelling in Philadelphia stond. Van de fontein zelf is na
1879 niets meer bekend. Dit model is gemaakt naar twee foto's, een prent, de ontwerptekening en
krantenberichten, door Olaf Janssen samen met Claude, een AI-model, op 25 december 2026.

**[Bekijk de fontein op de website](https://ookgezellig.github.io/arnhemsche-eau-de-cologne-fontein/)** en loop eromheen.

> **Tussenstand.** Aan het model wordt nog gewerkt. De website toont al een nieuwere versie dan de
> printbestanden, de bouwtekeningen en de teksten hieronder.

![Foto uit circa 1876 en het model vanaf hetzelfde standpunt](beelden/renders/foto-en-model.jpg)

- **[Bevindingen](BEVINDINGEN.md):** wat het namaken aan nieuws over de fontein opleverde
- **[Bouwverhaal](BOUWVERHAAL.md):** hoe het model ontstond, met bouwtekeningen en bouwvolgorde
- **[Bronnen en keuzes](BRONNEN.md):** wat zeker is, wat geschat is en wat is ingevuld
- **[Alle vragen en antwoorden](PROMPTS.md)** uit het gesprek met Claude

## Het model

| | Model | Echte fontein, geschat |
|---|---|---|
| Schaal | 1:12 | |
| Voetstuk | 30 x 30 cm | 3,6 x 3,6 m |
| Hoogte | 44,4 cm | circa 5,3 m |
| Vrouw ernaast | 13,3 cm | 1,60 m (aanname) |

De ware maten zijn schattingen. Zie [bevinding 6](BEVINDINGEN.md#6-de-ware-grootte).

## Printen

**Er is nog niets geprint.** Maak eerst een proefstuk en laat iemand met printervaring meekijken. Lees
[de aanwijzingen](BOUWVERHAAL.md#7-printen-en-in-elkaar-zetten).

| Map | Wat |
|---|---|
| [3d-modellen/printen/3mf](3d-modellen/printen/3mf) | 41 printstukken met kleuren, in printstand. De naam eindigt op het aantal keer printen |
| [3d-modellen/printen/stl](3d-modellen/printen/stl) | Dezelfde vormen per kleurdeel, voor wie zelf wil indelen |
| [beelden/bouwtekeningen](beelden/bouwtekeningen) | Aanzichten, doorsneden, uit elkaar getrokken beeld en een werkblad per printstuk |

Alles past op een bed van 250 x 250 mm. De reling is een messing staaf van 2 mm.

## Bekijken

| Bestand | Waarvoor |
|---|---|
| [fontein-licht.glb](3d-modellen/bekijken/fontein-licht.glb) | Snel bekijken in een 3D-viewer |
| [fontein-hoge-resolutie.glb](3d-modellen/bekijken/fontein-hoge-resolutie.glb) | Alle details, bijvoorbeeld voor Blender |

## Nog te doen

- [ ] **Licentie kiezen.** Dat is een beslissing van Olaf. Tot die tijd geldt geen vrije licentie.
- [ ] Rechten nagaan van de foto van het Gelders Archief en de andere bronbeelden
- [ ] Proefprint van het nopje met een `etagevoet`, daarna van een ridder en een flessenring
- [ ] Metingen uit BEVINDINGEN.md controleren op de originelen, en de signatuur op de prent lezen
- [ ] Werkende animatie van de fontein, met een dunne straal die nooit ophoudt
- [ ] Panelen als deurtjes met een voorraad flessen erachter (een vermoeden: op de foto is geen scharnier te zien)
- [ ] Set wapens van 1879: Nederland, Arnhem en Brazilië
- [ ] Waterstralen als los onderdeel
- [ ] Consoles onder de ridders verfijnen; op de foto is het opengewerkt bladwerk
- [ ] Kleine versie voor op een bureau (circa 10 x 10 cm) of als hanger
- [ ] Los project: het Nederlandse paviljoen in Philadelphia, 1876

## Wat staat waar

```
README.md         dit overzicht
BEVINDINGEN.md    nieuwe bevindingen over de fontein, met zekerheid
BOUWVERHAAL.md    hoe het model ontstond en hoe je het bouwt
BRONNEN.md        bronnen, verschillen en keuzes
PROMPTS.md        het gesprek
bronnen/          artikelen, foto's en tekeningen, ongewijzigd
3d-modellen/
  printen/        3MF met kleuren en STL, in printstand
  bekijken/       GLB van het geheel
beelden/
  bouwtekeningen/ aanzichten, doorsneden en werkbladen per deel
  onderzoek/      metingen op foto en tekening
  renders/        beelden van het model
ontwerp/          bronbestanden van het model en de generator
scripts/          export, tekeningen, metingen en website
index.html, site/ de website
```
