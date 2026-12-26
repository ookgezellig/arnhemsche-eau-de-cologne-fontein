# Het bouwverhaal

Hoe een verdwenen parfumfontein uit 1876 op één dag weer vorm kreeg, met de omwegen erbij.

Op 25 december 2026 vroeg Olaf Janssen aan Claude, een AI-model, om de Arnhemsche Eau de
Cologne-fontein in 3D te reconstrueren. Van de fontein is na 1879 niets meer bekend. Wat rest zijn
foto's, een prent, een plattegrond, een ontwerptekening en krantenberichten. Olaf leverde de bronnen, keek mee
en corrigeerde. Claude mat, modelleerde en tekende, in **Claude 3D Builds**. Het hele gesprek staat
in [PROMPTS.md](PROMPTS.md).

![Het model](beelden/renders/voorkant-schuin.jpg)

**Inhoud**

1. [Beginnen bij de verkeerde bron](#1-beginnen-bij-de-verkeerde-bron)
2. [De camera terugrekenen](#2-de-camera-terugrekenen)
3. [Figuren](#3-figuren)
4. [Hoe groot was het echt?](#4-hoe-groot-was-het-echt)
5. [Zes soorten flessen](#5-zes-soorten-flessen)
6. [Bouwtekeningen](#6-bouwtekeningen)
7. [Printen en in elkaar zetten](#7-printen-en-in-elkaar-zetten)
8. [Wat is gemeten en wat niet](#8-wat-is-gemeten-en-wat-niet)
9. [Zelf aanpassen](#9-zelf-aanpassen)
10. [Het water](#10-het-water)
11. [De website](#11-de-website)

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
verwachtte: de middenzuil staat niet in het midden. De plattegrond en een veel scherpere foto bevestigden dat later. Zie [bevinding 1](BEVINDINGEN.md#1-de-middenzuil-staat-niet-in-het-midden).

## 3. Figuren

De ridders kostten de meeste rondes. Eerst waren het vier dezelfde poppetjes. Toen kregen ze elk een
eigen houding en uiterlijk. Olaf zag vervolgens dat ze los onder de schaal stonden, terwijl ze op
foto en prent gebukt gaan onder het gewicht. Nu raken hun ruggen de onderkant van de schaal en valt
op elke rug een pen in een gaatje.

Met de scherpe foto 3 zijn ze nog eens helemaal opnieuw gemaakt: links een man met kap en puntbaard, in het midden een gezicht in een
brede zachte kraag, rechts golvend haar en een volle baard. Hun voeten staan los van elkaar, één naar voren. Naast de foto staan ze
nog wat stijver, en de plooien in de rokken zijn minder diep.

![De ridders dragen de schaal](beelden/renders/ridders.jpg)

De maagd bleek op de tekening gespiegeld. Haar gezicht en plooien komen van de tekening, haar houding
van de foto en haar rug van de foto uit 1879.

![De maagd met de spons](beelden/renders/maagd.jpg)

Bloemen en loof in de kommen zijn er weer uitgehaald, want geen beeld toont ze. In plaats daarvan kregen
de kommen hun versierde band. Daarop stond eerst een verzonnen krul die op letters leek. Op
foto 3 bleken het vogels en ranken te zijn. Die staan er nu op.

## 4. Hoe groot was het echt?

Het model begon op 1:17, ging naar circa 1:14 en daarna naar 1:12. Die sprong kwam door de vrouw
op de tekening en door een misverstand: de "ruim vijf meter" uit de krant is waarschijnlijk de
diagonaal en geen zijde. Zie [bevinding 6](BEVINDINGEN.md#6-de-ware-grootte).

Daarna kwam foto 3. Daarop bleek het voetstuk smaller dan gedacht. Het ging van 30 naar **27 cm**, en de schaal
naar circa **1:12,8**. Zie [bevinding 12](BEVINDINGEN.md#12-past-het-model-van-30-cm-op-de-foto).

## 5. Zes soorten flessen

Eerst stonden overal dezelfde flesjes. Olaf zoomde in en zag verschillen. Het werden er vier, en met foto 3 zes. Onderweg gingen er twee
dingen mis: de tonvormige flessen kregen een wit etiket dat er niet was, en de ronde kegelflessen werden vierkant. Olaf haalde beide eruit.

![Zes soorten flessen](beelden/onderzoek/03-zes-soorten-flessen.jpg)

Later zag Olaf dat de flesjes linksvoor nog geen tonnetjes waren en niet doorzichtig. De onderste etage kreeg toen een duidelijke
tonvorm, en beide etages kregen doorschijnend glas. De bovenste flesjes bleven vierkant, omdat de foto dat laat zien.

Daarna vroeg Olaf of het etiket het handelsmerk van de fabriek kon zijn. Dat is [niet te bewijzen](BEVINDINGEN.md#is-het-etiket-het-handelsmerk-van-de-fabriek).

## 6. Bouwtekeningen

Elke maat staat er twee keer: vet hoe groot het is op de print, dun hoe groot het was bij de echte fontein. Zo is de voetplaat
27 cm op de print en circa 3,46 m in het echt. De echte maten zijn schattingen.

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
Hoeveel filament je nodig hebt, zie je in je sliceprogramma. Reken op meer dan een spoel van 1 kg.

De 3MF-bestanden bevatten de kleuren. Elke naam eindigt op het aantal: `zuiltje_16x.3mf` print je zestien
keer. De delen liggen in printstand.

| Let op bij | Waarom |
|---|---|
| ridders, maagd, vrouw, drakenkoppen, wapens | steunmateriaal nodig; de ridders raken het bed met maar circa 36 mm², dus gebruik een brim |
| kommen | steun onder de wijde rand; print op hun voet |
| buizen van de waterloop | dun en lang; druk ze liggend in de stand van het 3MF-bestand |
| zuiltjes | 112 mm hoog op een voetje van circa 81 mm²; gebruik een brim |
| flessen | hals van circa 2 mm dik; langzaam printen, met koeling |
| glazen flesjes | twee doorschijnende kleuren: lichtgroen voor de toonbank, donkergroen voor de etages linksvoor. Heb je die niet, print dan dezelfde vormen in gewoon filament, bijvoorbeeld het donkergroen dat je al gebruikt |
| leeuwen | tenen, oren en lokken zijn 0,4 tot 0,8 mm dik; fijne punten kunnen in een print wegvallen |
| reling | geen print: messing rondstaf van 2 mm: twee stukken van 242 mm en één kort stuk van 25,4 mm |

De bouwvolgorde:

1. Leg de vier platformdelen ondersteboven, lijm de vier vlinders erin en draai om.
2. Zet de kernkolom en het opvangvat, de vier hoekstijlen en de twaalf wandpanelen: zes met ornament links en vooraan, zes vlakke rechts en
   achter. Pas eerst, lijm daarna.
3. Klik de vier toonbankbladen erop. Lijm deze niet, dan kun je er later nog in.
4. Zet links en vooraan elk vier zuiltjes en schuif de messing staaf door de leeuwen voordat de lijm hard is.
5. Lijm de vier flessenbladen op hun hoek en bouw de drie etagères met hun flessenringen en afvoerbuizen.
6. Stapel de zuil: trommel, ridderbasis, schacht, vier ridders, leeuwenschaal, wapenkern.
7. Voeg de drie wapens, de toevoer en de drie drakenkoppen toe, dan het reservoir, het deksel met de vuldop en de maagd.

De stappen met beelden staan op het tabblad Build it van het 3D-model.
De computer heeft de stappen als rechte bewegingen nagelopen en vond geen botsing. Klikverbindingen en ingelegde kleurdelen telden daarbij niet mee.

De klikverbindingen zijn bedoeld om te kunnen worden losgehaald. Of ze sterk genoeg zijn, moet een
proefprint uitwijzen. Til het model op aan het platform en niet aan de zuil. De zuil staat rechtsachter
en maakt het geheel daar zwaarder.

## 8. Wat is gemeten en wat niet

- **Gemeten op de foto's:** verhoudingen, hoogten, de plek van de kommen en de zichtlijn van de zuil.
- **Overgenomen van een tekening:** kleuren, wapen van Nederland, gezicht en plooien van de maagd.
- **Geschat:** de ware grootte.
- **Ingevuld:** alles aan de rechterzijde en achterzijde, de vierde ridder, het beeld op de wapens van Keulen en de
  Verenigde Staten, de buizen en de binnenkant.

De volledige lijst staat in [BRONNEN.md](BRONNEN.md#hoe-zeker-is-elk-onderdeel).

## 9. Zelf aanpassen

| Stap | Opdracht |
|---|---|
| Onderdelen opnieuw beschrijven | `python ontwerp/generator/deel2_opbouw.py` |
| STL's uit het CAD-programma in printstand zetten | `python scripts/exporteren.py inlezen <map met STL's> <plaatsing.json> <kleuren.json>` |
| 3MF en GLB maken | `python scripts/exporteren.py maken` |
| Bouwtekeningen | `python scripts/bouwtekeningen.py` (circa tien minuten) |
| Onderzoeksbeelden en renders | `python scripts/onderzoek.py` |
| Camera's en maten uit foto 3 en de stereofoto | `python scripts/foto3_en_stereofoto.py` |
| Nameten van de plattegrond | `python scripts/plattegrond_nameten.py` |
| Uitsneden uit de bronnen voor de website | `python scripts/website/maak_bronuitsneden.py` |

Nodig: Python met NumPy en Pillow, en Node.js voor het renderen. De onderdelen zijn beschreven in
Partdown (`ontwerp/partdown`), de tekst waarmee Claude 3D Builds rekent.

## 10. Het water

Waar bleef de eau de cologne? Olaf dacht eerst dat de hele kolom het reservoir was. Toen kwam de zwaartekracht ertussen: zonder pomp moet de
voorraad boven de spuiters liggen. Zo werd het de schotel met deksel, met daaronder de kern achter de wapens. Een krant uit 1875 hielp met de
rest: 300 liter, genoeg voor een dag, en opgevangen in het voetstuk.

In het model loopt het water van de schotel via de kern naar de drie koppen, valt in de kommen en gaat door buizen naar een zinken vat met een
kraan in de kast. De buizen en het vat zijn verzonnen, want geen bron beschrijft ze. **Het printmodel is niet bedoeld om met vloeistof te vullen.**
De berekening staat in [bevinding 14](BEVINDINGEN.md#14-hoe-het-water-liep).

## 11. De website

Op [de website](https://ookgezellig.github.io/arnhemsche-eau-de-cologne-fontein/) kun je om de fontein heen lopen, hem uit elkaar trekken, en hem
massief, doorschijnend of als skelet bekijken. Tik op een onderdeel en je ziet het los, met het stukje van de bron waar het vandaan
komt. In het uit-elkaar-beeld schuiven de schuine afvoerbuizen schuin naar buiten.

De fontein staat in een zaal naar foto 3, met de sierlijsten en het gewelf boven het gordijn. De zaal oogde eerst te schoon. Op aanwijzing van
Olaf kreeg ze een houten vloer, panelen in de lambrisering en een verouderde muur. Wat daarvan te zien is en wat is ingevuld, staat
in [bevinding 17](BEVINDINGEN.md#17-de-zaal-achter-de-fontein). Aan de muur hangen zeventien krantenberichten op volgorde van datum, van
9 november 1875 tot 25 augustus 1879, elk met een link naar de originele pagina. Links hangen het ontwerp, de prent en de foto, en daarnaast drie artikelen van Olaf over de fontein. De stereofoto en de
plattegrond hangen er bewust niet: die horen bij het paviljoen in Philadelphia, en dat staat nog op de [lijst met plannen](BACKLOG.md).
De lijsten, de bordjes en de hele hangindeling zijn een toevoeging van nu.

Eerst had je op de website aparte knoppen voor draaien, schuiven en lopen. Olaf vond dat onhandig: het moest werken als een spel waarin je door je eigen ogen
kijkt. Nu loop je met W, A, S en D, en zit alles in één beweging. Met vier knoppen loop je naar de voorkant, links, de achterkant of rechts van de fontein. Een bericht aan de
muur opent op dezelfde manier als een onderdeel, met links de zaal, in het midden de krant en rechts een samenvatting met onze duiding. Sluit je het, dan sta je weer voor dat bericht.

Op de schuif tussen foto en model zag Olaf dat de lambrisering, de maagd en de linkerkant versprongen. De camera is daarna opnieuw berekend en de zaal is
bijgesteld. Voor de laatste kleine verschillen wordt alleen in dat ene beeld de weergave iets bijgetrokken. Hoeveel, staat in
[bevinding 18](BEVINDINGEN.md#18-foto-en-model-op-elkaar-gelegd). Ook het gordijn is nu uit de foto gehaald, plooi voor plooi.

De zaal is niet meer leeg. Er staan bezoekers in de kleding van 1876, er klinken zachte gesprekjes en de fontein spuit. Eerst was dat geluid berekend
geroezemoes; dat klonk als een grote massa. Nu praten er een paar groepjes, ook kinderen, over wat ze zien. Kom je dichtbij, dan maken de bezoekers plaats. Alleen de vrouw in het
wit blijft staan. Haar tekende Cuypers zelf naast zijn ontwerp, en je kunt haar aanklikken. Wat uit bronnen komt en wat is bedacht, staat in
[bevinding 19](BEVINDINGEN.md#19-de-bezoekers-op-de-website).

Olaf wilde het geluid ook verbinden met de artikelen. Bij elk bericht staat nu een knop *Lees voor*. Eerst waren dat alleen de eerste regels, met een
mannen- of een vrouwenstem. Later koos hij voor alleen de mannenstem, iets sneller, en voor het hele artikel. Zo kunnen ook mensen die niet kunnen zien alles volgen.
Daarna werd de stem nog sneller en kwam er een knop voor de snelheid bij, omdat wie veel met voorleessoftware werkt vaak heel snel luistert. Tijdens het voorlezen loopt
een gele markering met de stem mee over de oude krant. Je springt vooruit of terug met de tijdbalk, of door een woord aan te klikken. Wie in de zaal het geluid aanzet, hoort bovendien
iemand zacht een willekeurig artikel voorlezen.

Later kwamen er een knop voor het bovenaanzicht en een uitgang bij. In de zaal zat nog geen deur. De witte flessen leken op moderne melkflessen; ze zien er nu uit als
steengoed, en ook de verf en het metaal zijn minder glad. Waarom, staat in [bevinding 2](BEVINDINGEN.md#2-zes-soorten-flessen).

## 12. De fontein van steentjes

Olaf wilde weten hoe de fontein eruit zou zien als grote Lego-doos. Het ontwerp is met een script steen voor steen opgebouwd, op een raster van noppen.

| | |
|---|---|
| Steentjes | 2390, waarvan 21 voor de vrouw in het wit |
| Soorten en kleuren | 76 soorten in 13 kleuren, samen 113 combinaties |
| Formaat | 42,4 cm hoog, grondplaat 32 bij 32 cm, ongeveer 1 op 14 |
| Flesjes | 350, elk van twee tot vier steentjes |

- **Wat is nagerekend:** geen steentje loopt door een ander heen, en elk steentje zit via andere steentjes vast aan de grondplaat. De vrouw staat los, op een eigen voetje.
- **Wat niet is nagerekend:** of het stevig genoeg is, in welke volgorde je bouwt, en of elk steentje in deze kleur bestaat. Enkele onderdelen zijn bedacht, zoals de drakenkoppen en de bedrukte wapenschilden.
- **Vereenvoudigd:** de panelen, de leeuwen en de ridders. Het aantal flesjes is niet dat van de echte fontein.
- **Op de website** kun je de doos en het steentjesmodel ronddraaien en van dichtbij bekijken. Daar zijn de ronde steentjes iets hoekiger dan op de plaatjes, zodat het ook op een telefoon soepel loopt.
- **De doos** bestaat alleen op de website. Er staat bewust geen LEGO-logo op, want dat is een beschermd merk en dit is geen product van de LEGO Groep.

Zelf opnieuw maken, met een lokale server in de hoofdmap:

```bash
python scripts/steentjes/bouw.py
python scripts/steentjes/render.py http://127.0.0.1:8138 beeldenmap
python scripts/steentjes/doos.py http://127.0.0.1:8138 beeldenmap
```

De [onderdelenlijst](ontwerp/steentjes/onderdelenlijst.csv) is een CSV-bestand.
