# Het bouwverhaal

Hoe een verdwenen parfumfontein uit 1876 op één dag weer vorm kreeg, met de omwegen erbij.

Op 25 december 2026 vroeg Olaf Janssen aan Claude, een AI-model, om de Arnhemsche Eau de
Cologne-fontein in 3D te reconstrueren. Van de fontein is na 1879 niets meer bekend. Wat rest zijn
twee foto's, een prent, een ontwerptekening en krantenberichten. Olaf leverde de bronnen, keek mee
en corrigeerde. Claude mat, modelleerde en tekende, in **Claude 3D Builds**. Het hele gesprek staat
in [PROMPTS.md](PROMPTS.md).

![Het model](beelden/renders/voorkant-schuin.jpg)

**Inhoud**

1. [Beginnen bij de verkeerde bron](#1-beginnen-bij-de-verkeerde-bron)
2. [De camera terugrekenen](#2-de-camera-terugrekenen)
3. [Figuren](#3-figuren)
4. [Hoe groot was het echt?](#4-hoe-groot-was-het-echt)
5. [Vier soorten flessen](#5-vier-soorten-flessen)
6. [Bouwtekeningen](#6-bouwtekeningen)
7. [Printen en in elkaar zetten](#7-printen-en-in-elkaar-zetten)
8. [Wat is gemeten en wat niet](#8-wat-is-gemeten-en-wat-niet)
9. [Zelf aanpassen](#9-zelf-aanpassen)

## 1. Beginnen bij de verkeerde bron

De kleurige presentatietekening van Cuypers leek het beste begin: scherp, compleet en in kleur.
Maar de foto's laten iets anders zien. Olaf zag het eerste verschil: drie leeuwen op de tekening,
vier per zijde op de foto. Daarna volgde de regel die het hele model bepaalt: **de foto's geven de
vorm, de tekening geeft de kleur**. De verschillen staan in [BRONNEN.md](BRONNEN.md#ontwerp-en-uitvoering).

## 2. De camera terugrekenen

Op de foto zijn de zuiltjes regelmatig verdeeld over een vierkant. Daaruit is te berekenen waar de
camera stond. Met die camera kan het model precies zo worden bekeken als de fotograaf de fontein zag.

![Foto 1 en het model vanaf hetzelfde standpunt](beelden/renders/foto-en-model.jpg)

Elke volgende versie is zo over de foto gelegd. Dat bracht iets aan het licht dat geen van beiden
verwachtte: de middenzuil staat waarschijnlijk niet in het midden. Zie [bevinding 1](BEVINDINGEN.md#1-de-middenzuil-staat-niet-in-het-midden).

## 3. Figuren

De ridders kostten de meeste rondes. Eerst waren het vier dezelfde poppetjes. Toen kregen ze elk een
eigen houding en uiterlijk. Olaf zag vervolgens dat ze los onder de schaal stonden, terwijl ze op
foto en prent gebukt gaan onder het gewicht. Nu raken hun ruggen de onderkant van de schaal en valt
op elke rug een pen in een gaatje.

![De ridders dragen de schaal](beelden/renders/ridders.jpg)

De maagd bleek op de tekening gespiegeld. Haar gezicht en plooien komen van de tekening, haar houding
van de foto en haar rug van de foto uit 1879.

![De maagd met de spons](beelden/renders/maagd.jpg)

Bloemen en loof in de kommen zijn er weer uitgehaald, want geen beeld toont ze. In plaats daarvan kregen
de kommen hun versierde band. Daarop stond eerst een verzonnen krul die op letters leek. Die is
vervangen door een takje.

## 4. Hoe groot was het echt?

Het model begon op 1:17, ging naar circa 1:14 en eindigde op **1:12**. De sprong kwam door de vrouw
op de tekening en door een misverstand: de "ruim vijf meter" uit de krant is waarschijnlijk de
diagonaal en geen zijde. Zie [bevinding 6](BEVINDINGEN.md#6-de-ware-grootte). Het model zelf bleef
30 bij 30 cm; de vrouw ernaast werd groter.

## 5. Vier soorten flessen

Eerst stonden overal dezelfde flesjes. Olaf zoomde in en zag verschillen. Nu staan er vier soorten,
elk op de plek die foto en prent aangeven.

![Vier soorten flessen](beelden/onderzoek/03-vier-soorten-flessen.jpg)

## 6. Bouwtekeningen

Vet gedrukte maten gelden voor het model, dunne voor de echte fontein. Die laatste zijn schattingen.

![Aanzichten met maten](beelden/bouwtekeningen/01-aanzichten-met-maten.png)

![Doorsneden](beelden/bouwtekeningen/02-doorsneden.png)

![Uit elkaar getrokken](beelden/bouwtekeningen/03-uit-elkaar-getrokken.png)

Van elk printstuk is er een werkblad met drie aanzichten, een doorsnede en maten:
[beelden/bouwtekeningen/delen](beelden/bouwtekeningen/delen).

## 7. Printen en in elkaar zetten

> **Er is nog niets geprint.** Passing, stevigheid en printbaarheid zijn alleen op de computer
> bekeken. Laat iemand met printervaring meekijken en maak eerst een proefstuk: een nopje met de
> `etagevoet`. Klemt het nopje te strak of te los, pas dan de maat `klikrug` aan (nu 5,6 mm, bruikbaar
> van 5,3 tot 5,8 mm).

Uitgangspunten: bed van 250 x 250 mm, nozzle van 0,4 mm, een printer die van kleur kan wisselen, PETG.
Reken op circa 2,6 kg filament, zonder steunmateriaal en kleurwissels.

De 3MF-bestanden bevatten de kleuren. Elke naam eindigt op het aantal: `zuiltje_16x.3mf` print je zestien
keer. De delen liggen in printstand.

| Let op bij | Waarom |
|---|---|
| ridders, maagd, vrouw, drakenkoppen, wapens | steunmateriaal nodig; de ridders raken het bed met maar circa 36 mm², dus gebruik een brim |
| kommen | steun onder de wijde rand; print op hun voet |
| zuiltjes | 112 mm hoog op een voetje van circa 81 mm²; gebruik een brim |
| flessen | hals van circa 2 mm dik; langzaam printen, met koeling |
| glazen flesjes | doorschijnend filament lijkt het meest op glas, dekkend werkt ook |
| reling | geen print: messing rondstaf van 2 mm, vier stukken van 266 mm, dus twee staven van 1 m |

De bouwvolgorde:

1. Leg de vier platformdelen ondersteboven, lijm de vier vlinders erin en draai om.
2. Zet de kernkolom, de vier hoekstijlen en de twaalf wandpanelen. Pas eerst, lijm daarna.
3. Klik de vier toonbankbladen erop. Lijm deze niet, dan kun je er later nog in.
4. Zet per zijde vier zuiltjes en schuif de messing staaf door de leeuwen voordat de lijm hard is.
5. Lijm de vier flessenbladen op hun hoek en bouw de drie etagères met hun flessenringen.
6. Stapel de zuil: trommel, ridderbasis, schacht, vier ridders, leeuwenschaal, wapenkern.
7. Voeg de drie wapens en de drie drakenkoppen toe, dan het reservoir, het deksel en de maagd.

De stappen met beelden staan op het tabblad Build it van het 3D-model.

De klikverbindingen zijn bedoeld om te kunnen worden losgehaald. Of ze sterk genoeg zijn, moet een
proefprint uitwijzen. Til het model op aan het platform en niet aan de zuil. De zuil staat rechtsachter
en maakt het geheel daar zwaarder.

## 8. Wat is gemeten en wat niet

- **Gemeten op de foto's:** verhoudingen, hoogten, de plek van de kommen en de zichtlijn van de zuil.
- **Overgenomen van een tekening:** kleuren, wapen van Nederland, details van ridders en flessen.
- **Geschat:** de ware grootte.
- **Ingevuld:** alles aan de rechterzijde en achterzijde, de vierde ridder, de wapens van Keulen en de
  Verenigde Staten, de takjes op de kommen en de binnenkant.

De volledige lijst staat in [BRONNEN.md](BRONNEN.md#hoe-zeker-is-elk-onderdeel).

## 9. Zelf aanpassen

| Stap | Opdracht |
|---|---|
| Onderdelen opnieuw beschrijven | `python ontwerp/generator/deel2_opbouw.py` |
| STL's uit het CAD-programma in printstand zetten | `python scripts/exporteren.py inlezen <map met STL's> <plaatsing.json> <kleuren.json>` |
| 3MF en GLB maken | `python scripts/exporteren.py maken` |
| Bouwtekeningen | `python scripts/bouwtekeningen.py` (circa tien minuten) |
| Onderzoeksbeelden en renders | `python scripts/onderzoek.py` |

Nodig: Python met NumPy en Pillow, en Node.js voor het renderen. De onderdelen zijn beschreven in
Partdown (`ontwerp/partdown`), de tekst waarmee Claude 3D Builds rekent.
