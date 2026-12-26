# De fontein printen en in elkaar zetten

Alle printbestanden staan in [3d-modellen/printen/3mf](3d-modellen/printen/3mf). De maten per onderdeel staan op de
[werkbladen](beelden/bouwtekeningen/delen).

> **Er is nog niets geprint.** Passing, stevigheid en printbaarheid zijn alleen op de computer
> bekeken. Laat iemand met printervaring meekijken en maak eerst een proefstuk: een nopje met de
> `etagevoet`. Klemt het nopje te strak of te los, pas dan de maat `klikrug` aan (nu 5,6 mm, bruikbaar
> van 5,3 tot 5,8 mm).

## Printer en materiaal

Uitgangspunten: bed van 250 x 250 mm, nozzle van 0,4 mm, een printer die van kleur kan wisselen, PETG.
Hoeveel filament je nodig hebt, zie je in je sliceprogramma. Reken op meer dan een spoel van 1 kg.

De 3MF-bestanden bevatten de kleuren. Elke naam eindigt op het aantal: `zuiltje_16x.3mf` print je zestien
keer. De delen liggen in printstand.

## Waar je op let

| Let op bij | Waarom |
|---|---|
| ridders, maagd, vrouw, drakenkoppen, wapens | steunmateriaal nodig; de ridders raken het bed met maar circa 36 mm², dus gebruik een brim |
| kommen | steun onder de wijde rand; print op hun voet |
| buizen van de waterloop | dun en lang; druk ze liggend in de stand van het 3MF-bestand |
| zuiltjes | 112 mm hoog op een voetje van circa 81 mm²; gebruik een brim |
| flessen | hals van circa 2 mm dik; langzaam printen, met koeling |
| glazen flesjes | twee doorschijnende kleuren: lichtgroen voor de toonbank, donkergroen voor de etages linksvoor. Heb je die niet, print dan dezelfde vormen in gewoon filament, bijvoorbeeld het donkergroen dat je al gebruikt |
| leeuwen | tenen, oren en lokken zijn 0,4 tot 0,8 mm dik; fijne punten kunnen in een print wegvallen |
| deurtjes | draaien op stukjes ijzerdraad van 1 mm, bijvoorbeeld van een paperclip, in gaatjes van 1,2 mm. Test dat eerst met één deurtje |
| reling | geen print: messing rondstaf van 2 mm: twee stukken van 242 mm en één kort stuk van 25,4 mm |

## Losse figuren

De [figuren uit de zaal](3d-modellen/figuren) staan los van de fontein. Je kunt er ook een printen zonder de rest. De schaal is dezelfde, 1 op 12,8:
een vrouw met hoed is 14 cm hoog, een man met hoge hoed 15 cm.

- **3MF of STL:** in het 3MF-bestand zitten 6 tot 9 kleuren. Heeft je printer er minder, voeg dan in je sliceprogramma kleuren samen. Een STL heeft geen kleuren.
- **Steun nodig:** onder de armen, de hoeden, de rand van de overrok en het haar. Bij de kinderwagen ook onder de bak en de kap.
- **Dun:** de wandelstok, de spaken en de franje van de kap zijn ongeveer 1 tot 1,5 mm dik. Print die langzaam. Een print met hars geeft meer details.
- **Voetplaatje:** figuren met losse voeten en de kinderwagen staan op een plaatje van 2 mm. Dat is toegevoegd om ze te laten staan.
- **Wat is nagerekend:** elk figuur is één gesloten vorm zonder losse stukjes. De kleurdelen vullen samen meer dan 99% van die vorm.
- **Wat niet is nagerekend:** of het echt goed print. Niemand heeft het nog geprobeerd.

Opnieuw maken: `python scripts/figuren_printen.py`, en daarna `python scripts/website/maak_printbestanden.py`.

## Bouwvolgorde

1. Leg de vier platformdelen ondersteboven, lijm de vier vlinders erin en draai om.
2. Zet de kernkolom en het opvangvat, de vier hoekstijlen en de twaalf wandpanelen: zes met ornament links en vooraan, zes vlakke rechts en
   achter. Zet in de drie open wandpanelen aan de voorkant eerst de deurtjes met hun pennen: de onderste pen gaat van onderaf door de wand,
   dus dat kan later niet meer. Schuif daarna de drie kastjes met hun flesjes erachter. Pas eerst, lijm daarna.
3. Klik de vier toonbankbladen erop. Lijm deze niet, dan kun je er later nog in.
4. Zet links en vooraan elk vier zuiltjes en schuif de messing staaf door de leeuwen voordat de lijm hard is.
5. Lijm de vier flessenbladen op hun hoek en bouw de drie etagères met hun flessenringen en afvoerbuizen.
6. Stapel de zuil: trommel, ridderbasis, schacht, vier ridders, leeuwenschaal, wapenkern.
7. Voeg de drie wapens, de toevoer en de drie drakenkoppen toe, dan het reservoir, het deksel met de vuldop en de maagd.

De stappen met beelden staan op het tabblad Build it van het 3D-model. Daar is de voorwand nog dicht: de deurtjes en kastjes zijn later
toegevoegd met `scripts/kastjes.py`.
De computer heeft de stappen als rechte bewegingen nagelopen en vond geen botsing. Klikverbindingen en ingelegde kleurdelen telden daarbij niet mee.

De klikverbindingen zijn bedoeld om te kunnen worden losgehaald. Of ze sterk genoeg zijn, moet een
proefprint uitwijzen. Til het model op aan het platform en niet aan de zuil. De zuil staat rechtsachter
en maakt het geheel daar zwaarder.
