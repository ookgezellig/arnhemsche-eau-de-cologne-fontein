# Nieuwe bevindingen over de fontein

Bij het maken van het 3D-model zijn de beelden opnieuw bekeken en nagemeten. Dat leverde
bevindingen op die niet in de twee artikelen van Olaf Janssen (AHT 36-4 en 37-4) staan.
Dit bestand is bedoeld als bouwsteen voor een volgende publicatie. Per bevinding staat er
wat er te zien is, hoe zeker het is en wat de bevinding zou kunnen weerleggen.

Stand: 25 december 2026. De metingen zijn gedaan door Claude, een AI-model, op digitale
opnamen. **Controleer ze op de originelen voordat je ze publiceert.** Links en rechts
gelden steeds gezien vanaf het standpunt van de fotograaf.

| Nr. | Bevinding | Zekerheid |
|---|---|---|
| 1 | De middenzuil staat niet in het midden, maar rechtsachter | Zeker: plattegrond, foto 3 en stereofoto wijzen hetzelfde aan |
| 2 | Er staan zes soorten flessen, niet vier | Groot voor vijf, redelijk voor de zesde (sierglas) |
| 3 | Cuypers' presentatietekening kijkt recht op een hoek | Groot |
| 4 | De lijntekening is naar de foto gemaakt | Waarschijnlijk |
| 5 | De maagd is gespiegeld uitgevoerd | Groot |
| 6 | Het voetstuk was circa 3,42 bij 3,50 m, de diagonaal circa 4,9 m | Redelijk, marge circa 10 cm. De hoogte blijft een schatting |
| 7 | De leeuwen stonden alleen links en vooraan, acht in totaal | Groot voor links en voor, waarschijnlijk voor rechts en achter |
| 8 | De stereofoto kijkt langs de linkerzijde en toont een tweede wapenschild | Kant: groot, dankzij de plattegrond. Welk wapen: onzeker |
| 9 | Er zijn drie ridders te zien, een vierde is niet aangetoond | Open |
| 10 | Verguldsel is beschreven, zichtbaar zink niet | Bron voor goud: groot. Plek van kaal zink: een keuze |
| 11 | Foto 3 weerlegt een aantal eerdere lezingen | Groot |
| 12 | Voetstuk en bovenbouw passen niet precies op het model van 30 cm | Voetstuk: waarschijnlijk. Bovenbouw: onzeker |
| 13 | De spuiters staan circa 60 graden uit elkaar | Redelijk voor twee, zwak voor de derde |

**Wie zag wat?** Olaf Janssen vond foto 3, de stereofoto en de plattegrond. Hij merkte op dat:

- de leeuwen alleen links en vooraan staan;
- de zuil op de plattegrond en op de stereofoto rechtsachter staat;
- er kegelvormige flessen en flessen met glazen stoppen zijn, en dat de flessen per plek verschillen;
- er versiering naast de woorden op de kast staat, en stangetjes op de panelen, mogelijk van deuren;
- de lijntekening waarschijnlijk naar de foto is gemaakt;
- de wapens per tentoonstelling wisselden (1876: Nederland, Keulen en de Verenigde Staten; 1879:
  Nederland, Arnhem en Brazilië).

De schaalbalk op de plattegrond, de metingen en de overige bevindingen kwamen uit dit project.

## Gebruikte beelden

| Afkorting | Bestand | Wat het is |
|---|---|---|
| Foto 1 en 2 | `CUBA_ph103.1a.jpg`, `CUBA_ph103.2a.jpg` | De fontein in het Paleis voor Volksvlijt in Amsterdam (plaats volgens Olaf Janssen) |
| Foto 3 | `CUBAFotosFontein/Etalage_der_…_Philadelphia_in_1876.jpg` | Koninklijke Verzamelingen, FO-0000534. Dezelfde opname als foto 1, veel scherper (3534 × 5220 beeldpunten). Nu de belangrijkste bron voor de vorm |
| Stereofoto | `StereofotoPhiladelphia1876/` | Kaart 2283, "Netherlands Court, Interior, M.B.", Centennial Photographic Co. Gemeten is op de versie met hoge resolutie |
| Plattegrond | `PlattegrondPhiladelphia1876/Plattegrond-NLAfdeling.pdf` | "Plattegrond der Nederlandsche Afdeeling in de Mainbuilding", uit het officiële verslag over 1876. De fontein is nummer 120 |
| Foto 1879 | uitsnede, Gelders Archief 1583-15296 | Bovenkant van achteren, Musis Sacrum in Arnhem |
| Lijntekening | `CUBAd103 documentatie/`, `P1080393` | Gedrukte prent |
| Presentatietekening | `CUBAt103 Presentatietekening/`, `ontwerpCuypersHiRes.jpg` | Gekleurd ontwerp van Cuypers |

## 1. De middenzuil staat niet in het midden

**Wat er te zien is.** De drie kommen staan als drie hoeken van een vierkant: linksvoor,
linksachter en rechtsvoor. De zuil met de ridders staat bij de vierde hoek, rechtsachter.

![Foto 1 met de gemeten assen en het berekende midden](beelden/onderzoek/01-foto-1-met-meetpunten.jpg)

**De plattegrond bevestigt het.** Nummer 120 is getekend als een vierkant met drie gelijke dubbele
cirkels en één grotere cirkel met een punt. In het midden staat niets. Gemeten met de schaalbalk,
vanuit het midden van het voetstuk:

| Onderdeel | Naar rechts | Naar achteren |
|---|---|---|
| Middenzuil | +0,85 m | +0,99 m |
| Kom linksachter | −1,06 m | +1,03 m |
| Kom linksvoor | −1,08 m | −1,13 m |
| Kom rechtsvoor | +0,90 m | −1,11 m |

Een marge van circa 10 cm is redelijk. De getekende middellijnen zijn symbolen en geen maten. De
meting is te herhalen met `scripts/plattegrond_nameten.py`.

**Ook de foto's sluiten een zuil in het midden uit.** Foto 3 en de stereofoto zijn samen doorgerekend.
Met de zuil rechtsachter wijkt de stereofoto gemiddeld (rms) circa 3 beeldpunten af. Met de zuil in het
midden is dat 11,9 tot 13. Op foto 3 loopt de afwijking dan op van circa 5 naar 28.

Hieronder staat de eerdere afleiding uit foto 1 alleen. Die kwam op dezelfde hoek uit.

**Meting op foto 1** (horizontale positie in pixels, in het bestand van 934 pixels breed):

| Punt | x |
|---|---|
| As van de kom linksachter | circa 336 |
| As van de kom linksvoor | circa 384 |
| As van de kom rechtsvoor | circa 591 |
| Berekend midden van het vierkant, met perspectief | circa 452 |
| As van de zuil | circa 491 |

De zuil staat dus bijna 40 pixels rechts van het berekende midden, een halve kombreedte.
Het midden volgt uit een berekende camera. Die is bepaald uit de voeten en koppen van de
zuiltjes en de randen van de drie kommen, en past daar gemiddeld (rms) op 2,1 tot 2,3 pixels
na op.

![Plattegrond met het standpunt van de fotograaf](beelden/onderzoek/02-plattegrond-met-standpunt.png)

**Hoe ver naar achteren?** Vier berekeningen, over twee foto's, komen uit op 66 tot 68 mm naar
rechts en 81 tot 82 mm naar achteren op modelschaal 1:12. Dat is in het echt circa 0,8 en
1,0 m. Die diepte berust op de aanname dat de zuil even ver uit het midden staat als de
kommen. Uit één standpunt is ze niet rechtstreeks te meten: de foto legt alleen de zichtlijn
vast. Het model gebruikt 66 en 75 mm, op één lijn met de kom linksachter.

**De andere verklaring vervalt.** Uit foto 1 alleen was een kleinere zuil in het midden, met een
vierde kom rechtsachter, niet uit te sluiten. De plattegrond en de stereofoto doen dat wel.

**Een vierde kom?** In die andere opstelling zou op foto 1 zo'n 6% van de vierde kom met zijn
etages zichtbaar zijn. Een stukje rand zou rechts van de rechterridder uitsteken, rond x 531 tot
545, y 597. Daar is de sprong in helderheid 2 (foto 1) en 10 (foto 2) grijswaarden. Bij de
rand van de echte kom rechtsvoor is dat 60 en 65. Ook de tekst in het artikel spreekt van drie
kommen. Het model heeft er daarom drie. Op de lijntekening steekt achter de rechterridder wél
de rand van een vierde kom uit.

![Rekenproef met een vierde kom](beelden/onderzoek/04-stond-er-een-vierde-kom.jpg)

**Kanttekeningen**
- Foto 1, 2 en 3 zijn vrijwel vanaf hetzelfde punt genomen en tellen dus als één waarneming.
- De plattegrond is op zichzelf een tekening: ze kan van de opbouw ter plekke afwijken. Dat de
  stereofoto hetzelfde laat zien, maakt dat voor de plek van de zuil onwaarschijnlijk.
- De lijntekening is waarschijnlijk naar de foto gemaakt en is geen onafhankelijk bewijs.

## 2. Vier soorten flessen

Een eerdere versie telde vier soorten, op grond van foto 1 en de lijntekening. Foto 3 laat er zes zien.
De titel van deze paragraaf is gebleven omdat er links naar verwijzen.

| Soort | Vorm | Plek |
|---|---|---|
| **1** | Hoog en rond, slank toelopend, licht van kleur, met een breed etiket met medaillon | Kom rechtsvoor en kom linksachter (twee maten) en rechts op de toonbank (de grootste) |
| **2** | Buikig, met een donkere inhoud, licht etiket en bolle stop | Onderste etage linksvoor |
| **3** | Klein, met een grote geslepen stop | Bovenste etage linksvoor |
| **4** | Rechthoekig met schuine kanten, hoog etiket met een lichte rand en een ronde bovenkant | Toonbank linksvoor |
| **5** | Kegelvormig: brede vlakke voet, smalle hals, ovaal medaillon in reliëf | Toonbank vooraan in het midden |
| **6** | Groter sierglas, waaronder een fles met een stop als een figuurtje en een groot vat met ruiten | Toonbank links, om de hoek |

**Zekerheid.** Soort 1 tot en met 5 zijn op foto 3 los van elkaar te herkennen. Soort 6 is vaag: dat het
om afwijkend, groter glas gaat is redelijk zeker, de vormen zijn dat niet. De "kleine bolronde fles op
een voetje" uit de eerdere indeling bestaat niet; dat zijn de kegelflessen.

**Niet bekend:** wat erin zat, welke producten het waren, de kleuren, en wat er rechts en achter stond.
In het model zijn die kleuren en kanten ingevuld. Achter de kegelflessen lijken nog kleine flesjes met een
donkere dop te staan, en achter de bovenste etage rechts een stang of glazen rand. Beide zijn te onzeker om na
te maken.

De afbeelding hieronder hoort nog bij de oude indeling in vier soorten.

![De eerdere indeling in vier soorten](beelden/onderzoek/03-vier-soorten-flessen.jpg)

**Vervolgonderzoek:** vergelijken met bewaard gebleven flessen, prijslijsten en advertenties
van de fabriek.

## 3. De presentatietekening kijkt recht op een hoek

![De presentatietekening met de maten en de drie hoeken](beelden/onderzoek/06-presentatietekening-op-de-hoek.jpg)

Vier dingen wijzen daarop:

- De tekst "Arnhemsche Eau-de-Cologne Fabriek" staat er twee keer op, links en rechts van de
  middelste leeuw.
- Elke helft heeft drie vakken met samen zes panelen, evenveel als één zijde op de foto.
- De twee helften hebben een andere tint, zoals bij twee vlakken die verschillend belicht zijn.
- De verhouding klopt. Als hoekaanzicht is de kast 0,37 maal zo hoog als één zijde breed is. Op
  de foto is dat 0,36. Als recht vooraanzicht zou het 0,27 zijn.

De drie leeuwen op de tekening zijn dan de drie zichtbare hoeken. Op de uitgevoerde fontein
staan er vier aan de linkerzijde en vier aan de voorzijde. De breedte op de tekening is de diagonaal en niet een zijde.

## 4. De lijntekening is waarschijnlijk naar de foto gemaakt

Olaf Janssen opperde dit. De meting steunt het.

![De lijntekening over foto 1 gelegd](beelden/onderzoek/05-lijntekening-over-foto.jpg)

- Op 26 punten die in beide beelden zijn aangewezen, wijkt de prent gemiddeld (rms) 3,6 pixels
  van foto 1 af, circa 1% van de breedte. De prent is daarvoor alleen verschoven, gedraaid en
  vergroot. De grootste afwijking is 8 pixels.
- Een standpunt dat enkele graden opzij ligt, past al slechter. Getoetst met het 3D-model is de
  afwijking 5,5 pixels vanaf het standpunt van de foto, circa 8 bij 3 graden en circa 12 bij
  5 graden opzij.

De tekenaar gebruikte dus vrijwel hetzelfde standpunt als de fotograaf. Dat hij de foto zelf
voor zich had, is de eenvoudigste verklaring, maar geen bewijs: een tekening ter plekke vanaf
dezelfde plek is niet uitgesloten. De waterstralen en de vierde kom staan niet op de foto en
kunnen door de tekenaar zijn toegevoegd.

**Een signatuur.** Rechtsonder, net onder het voetstuk, staat in de schaduw een naam gekrast.
Die begint met "St" en lijkt op "Stuttink" of iets dergelijks. De lezing is onzeker. Wie dit op
het origineel kan lezen, heeft mogelijk de graveur.

![Uitvergroting van de signatuur](beelden/onderzoek/07-signatuur-op-de-lijntekening.jpg)

## 5. De maagd is gespiegeld uitgevoerd

Op de presentatietekening heft ze haar rechterarm met de spons. Op foto 1 en 2 is het haar
linkerarm. De foto uit 1879 is van achteren genomen en laat de geheven arm aan de linkerkant
van het beeld zien. Ook dat is haar linkerarm. Die foto is van een andere plek en een ander
jaar en bevestigt het dus onafhankelijk.

## 6. De ware grootte

**Gemeten op de plattegrond.** Onderaan de plattegrond staat een schaalbalk. Die was nog niet
opgemerkt. Daarmee is het voetstuk 3,42 bij 3,50 m, gemiddeld 3,46 m, en de diagonaal 4,89 m. Een
marge van circa 10 cm is redelijk.

**Geschat uit de presentatietekening.** Daarop staat een vrouw. Bij een **aangenomen** lengte van
1,60 m geeft de tekening:

| Maat | Rechtgezette foto van de tekening | Vlakke scan |
|---|---|---|
| Diagonaal van het voetstuk | 5,09 m | 5,19 m |
| Eén zijde (diagonaal gedeeld door √2) | 3,60 m | 3,67 m |
| Toonbank boven de vloer | 1,11 m | 1,13 m |
| Leeuwtjes boven de vloer | 1,28 m | 1,25 m |
| Totale hoogte tot de spons | 4,93 m | 5,21 m |

De twee schattingen van de zijde schelen 4 tot 6%. De plattegrond gaat voor, want die heeft een eigen
schaal.

- De "ruim vijf meter" uit de krantenberichten kan de diagonaal zijn geweest. Dat is een vermoeden.
- "Ten minste 6 meter" hoog past niet bij de tekening: de vrouw zou dan circa 1,85 tot 1,95 m lang
  zijn. De plattegrond geeft geen hoogten.
- Als het voetstuk op de foto (zie 12) 3,46 m breed was, komt de hoogte uit op circa 5,7 m, met 5,5 tot
  5,9 m als bandbreedte. Dat ligt dichter bij de krant, maar het is een afgeleide van een onzekere maat.

## 7. De leeuwen stonden alleen links en vooraan

Olaf Janssen zag dit op foto 3. Tot dan toe ging iedereen uit van zestien leeuwen rondom.

| Zijde | Wat er te zien is | Zekerheid |
|---|---|---|
| Voor | Vier zuiltjes met leeuwen en een stang | Zeker |
| Links | Vier zuiltjes met leeuwen en een stang. Ook op de stereofoto | Zeker |
| Rechts | Achter de voorste rechterleeuw loopt geen stang naar achteren | Waarschijnlijk geen leeuwen |
| Achter | Om de hoek linksachter staat geen vijfde zuiltje | Waarschijnlijk geen leeuwen |

Tussen de twee leeuwen bij de hoek linksvoor zit een kort, schuin stangetje. De stangen lopen dus om de
hoek door.

**Mogelijke reden, een vermoeden.** Volgens de plattegrond grensden de linkerzijde en de voorzijde
aan de looppaden (Middelgang en Zijgang). Rechts en achter stonden andere inzendingen.

**Staat het zuiltje linksachter op de vloer?** Olaf vroeg zich dat af. De meting wijst op het voetstuk:
beide blokken van de voet passen daar met circa 5 beeldpunten afwijking op, en op de vloer met circa 39.
De voet staat vrijwel gelijk met de achterrand van het voetstuk, waardoor het lijkt of hij ernaast staat.

In het model zijn de rechterzijde en de achterzijde vlak. Hoe ze er echt uitzagen, is niet bekend.

## 8. De stereofoto: van welke kant, en een tweede wapenschild

**De kant.** De rij van vier zuiltjes op de stereofoto is de **linkerzijde**. De camera stond in de
Middelgang, links achter de fontein, en keek naar voren. Een eerdere tussenstand noemde de rij de voorzijde.
Dat was fout.

| Lezing | Afwijking (rms, 15 punten) |
|---|---|
| Rij is de linkerzijde, camera linksachter | 2,99 beeldpunten |
| Rij is de voorzijde | 3,15 beeldpunten |

Dat verschil is te klein om op de foto alleen te beslissen. De plattegrond beslist: de inzendingen 109 en 111
staan op de stereofoto vóór de fontein, en liggen op de plattegrond aan die kant van de Middelgang.

**Diepte.** De twee helften van een stereokaart verschillen genoeg om voorgrond en fontein te scheiden, maar niet om
binnen de fontein maten te nemen. Het verwachte verschil tussen zuil en kom is 0,3 tot 0,7 beeldpunt, terwijl de
kaart plaatselijk 1 tot 2 beeldpunten vervormd is.

**Het schild.** Tussen de leeuwenschaal en het reservoir is een licht schild te zien, omlijst door
krullend bladwerk. Eerst is dat voor losse versiering aangezien.

- De verschuiving tussen de twee helften is 3,0 beeldpunten, gelijk aan die van de zuil. Het voorwerp op de
  voorgrond verschuift 14 beeldpunten. Het schild hoort dus bij de fontein.
- Het staat circa 120 graden naast het wapen van Nederland. Dat past bij drie wapens rondom.
- Bovenaan is een lichte strook te zien, met erboven een rechtopstaand deel en bladwerk aan beide kanten. Dat lijkt op
  een helm met dekkleden, en past beter bij Keulen dan bij de Verenigde Staten.

**Het is waarschijnlijk Keulen, maar niet bewezen.** Het beeld op het schild zelf is niet te lezen. In het model staat
Keulen op die plek. De helm en de dekkleden zijn ingevuld.

**Een onverklaard verschil.** Koppen in de reservoirrand, schildhouder en ridder staan op de stereofoto 16 tot 28
graden anders dan op foto 3. Hun onderlinge stand klopt wel. De zuil kan in Philadelphia iets gedraaid zijn opgebouwd ten
opzichte van de opstelling op foto 3, maar een fout in de berekende camera kan ook.

## 9. Drie of vier ridders

Op foto 3 zijn **drie** ridders te zien. Vanaf het midden van de zuil staan ze ongeveer 50 graden uit elkaar, op 171, 222 en
274 graden (0 is rechts, 270 is vooraan).

| Aanwijzing | Wijst op |
|---|---|
| Het artikel noemt er vier | vier |
| Drie op 50 graden beslaan nog geen derde deel van de omtrek | niet gelijk verdeeld; aan de achterkant is ruimte voor meer |
| De stereofoto toont er één, aan de linkerkant | sluit niets uit |
| Geen enkele foto toont de rechterachterkant onder de schaal | geen bewijs voor of tegen |

Het model heeft er vier, omdat de tekst dat zegt. De vierde is in houding, gezicht en plek ingevuld. Een foto van
rechtsachter zou dit beslissen.

## 10. Goud en zink

**Wat de teksten zeggen.** Er was zichtbaar verguldsel:

- de maagd was een "verguld vrouwenbeeld" (artikel 1, p. 8);
- de voet "moet geschitterd hebben van goud en email" (artikel 1, p. 8);
- in 1879 heet het geheel een "bont-kleurige, vergulde trophee" (artikel 2, p. 3).

De fontein is gemaakt in de zinkfabriek van Van der Made in Arnhem. Dat zegt iets over het **materiaal**, niet over wat er
aan de buitenkant te zien was. Zink kon beschilderd of verguld zijn.

**De gedachte van Olaf Janssen:** wat niet was beschilderd of verguld, kan er als zink hebben uitgezien, zoals de
binnenkant van de kommen en de schotel onder de maagd. Hij wijst op de foto uit 1879, waarop die schotel donker is.

**Wat daarvoor en daartegen pleit:**
- De foto uit 1879 beslist het niet. De schotel heeft tegenlicht en de onderkant ligt in de schaduw. De fotoplaten van die tijd
  gaven geel en goud bovendien donkerder weer dan grijs.
- De presentatietekening pleit voor het reservoir tegen zink: dat is daar geel en glimmend.
- Geen bron beschrijft een onbeschilderd deel.

In het model zijn de binnenkant van de kommen, het reservoir met deksel, de leeuwenschaal, het toonbankblad, de etages en het
tafeltje zinkgrijs. Dat is een **keuze**, geen bevinding.

## 11. Wat foto 3 rechtzet

| Onderdeel | Eerder gelezen als | Op foto 3 |
|---|---|---|
| Ridders | mannen in maliën | gladde kleding, geplooide rok, strakke hozen en lange puntschoenen; geen maliën |
| Rand van de leeuwenschaal | driehoeken | knoppen op stelen met blad, circa 44 tot 48 stuks |
| Spuiters | lelies of drakenkoppen | dierenkoppen met open bek op een hals |
| Banden op de kommen | vruchten, een schelp | vogels en dunne ranken, op alle drie de kommen |
| Lichte vlekken op die banden | rozetten | spiegeling van ramen |
| Basis onder de ridders | trapjes | opengewerkt bladwerk, los per ridder, met een vierkant voetstuk |
| Groef van het reservoir | knoppen | zes koppen, om de 60 graden, met eronder een band met bladranken |
| Kast | gladde panelen | briefpanelen met dunne ribben met bolletjes, zuiltjes op de naden, letters met schreef en blad ernaast |
| Schild van Nederland | recht schild | schild met uitwaaierende voet, gekroonde leeuwen met dichte manen, los gekruld lint |

**Bevestigd** zijn de houding van de ridders, de plek van de drie kommen en de geheven linkerarm van de maagd.

**Deuren in de kast?** Rechts in elk paneel zit een rond stangetje met een spitse voet. Scharnieren, knoppen of een slot zijn
niet te zien. Een krantenbericht noemt een bergkast. Dus: mogelijk deuren, niet aangetoond.

## 12. Past het model van 30 cm op de foto?

Het voetstuk is in foto 3 en de stereofoto samen opnieuw berekend. Alles in mm op modelschaal, met de kast (246 mm) als maat.
De foutmarges zijn alleen die van de berekening zelf. Een fout in de lens of in de aangenomen vorm zit er niet in.

| Maat | Model | Gemeten |
|---|---|---|
| Voetstuk, diepte | 300 | 265 |
| Voetstuk steekt links uit | 27 | 14,7 |
| Voetstuk steekt voor uit | 27 | 21,5 |
| Rand van de kommen, hoogte | 174 | 167 ± 1 |
| Rand van de leeuwenschaal, hoogte | 222 | 204 ± 1 |
| Rand van het reservoir, hoogte | 293 | 275 ± 1,5 |
| Haar van de maagd, hoogte | 421 | 386 ± 2 |
| Kom, straal | 30,9 | 29,9 ± 0,4 |
| Reservoir, straal | 55,4 | 47,8 ± 0,6 |
| Zuil ten opzichte van de kommen, naar rechts | 66 | 44 ± 2 |
| Zuil ten opzichte van de kommen, naar achteren | 75 | 36 ± 22 |

De hoogten gelden vanaf de bovenkant van het voetstuk.

- **Het voetstuk was waarschijnlijk smaller dan in het model.** Met 300 mm als vaste maat loopt de afwijking op foto 3 op van 4,9
  naar 11,6 beeldpunten. Bij de hoek linksvoor is ze 20 tot 58. Een aparte berekening op de acht zuiltjes gaf 266 bij 268 mm, met een
  marge van circa 5 mm. Met de plattegrond erbij is de schaal dan circa 1:12,9.
- **De bovenbouw is minder zeker.** Dezelfde berekening zet de zuil dichter bij het midden dan de plattegrond, die bij 1:12,9 op circa 73 en
  80 mm uitkomt. Er zit dus nog een fout in de camera of de diepte. De hoogten en de plek van de zuil zijn hierop niet aangepast.

## 13. De spuiters staan niet recht op de kommen

De spuiters op de leeuwenschaal staan in het model precies in de richting van de drie kommen: op 180, 225 en 270 graden. Op foto 3
staan de middelste en de rechter op circa 219 en 281 graden. De linker staat aan de rand van de schaal, op circa 160 graden of
minder. Dat is om de circa 60 graden, ongeveer onder de koppen in de reservoirrand.

Hoe de stralen dan in de kommen vielen, is niet duidelijk: de spuiters kunnen schuin hebben gestaan. Dit is gemeten met de
camera van bevinding 1 en nog niet met de camera van bevinding 12. Het model is er niet op aangepast.

## Hoe dit tot stand kwam

De herkomst per vondst, met alle vragen, vergissingen en correcties, is terug te lezen in
[PROMPTS.md](PROMPTS.md). De bronbespreking en de keuzes voor het model staan in
[BRONNEN.md](BRONNEN.md). De metingen op foto 1 en de lijntekening zijn te herhalen met
`scripts/onderzoek.py` en `scripts/prentfit.py`, die op de plattegrond met
`scripts/plattegrond_nameten.py`. De scripts voor foto 3 en de stereofoto staan nog niet in deze map.
