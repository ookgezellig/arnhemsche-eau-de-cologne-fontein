# Het bouwverhaal

Hoe een verdwenen parfumfontein uit 1876 op één dag weer vorm kreeg, met de omwegen erbij.

Op 25 december 2026 vroeg Olaf Janssen aan Claude, een AI-model, om de Arnhemsche Eau de
Cologne-fontein in 3D te reconstrueren. Van de fontein is na 1879 niets meer bekend. Wat rest zijn
foto's, een prent, een plattegrond, een ontwerptekening en krantenberichten. Olaf leverde de bronnen, keek mee
en corrigeerde. Claude mat, modelleerde en tekende, in **Claude 3D Builds**. Het hele gesprek staat
in [PROMPTS.md](PROMPTS.md).

Dit verhaal gaat over het maken. Wat het opleverde aan kennis over de echte fontein staat in de [bevindingen](BEVINDINGEN.md).
Welke bron waarvoor is gebruikt en wat is ingevuld, staat bij [bronnen en keuzes](BRONNEN.md). Zelf bouwen? Lees dan
[printen en in elkaar zetten](PRINTEN.md).

![Het model](beelden/renders/voorkant-schuin.jpg)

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

Olaf las in de krant dat de kasten in het voetstuk als bergplaats dienden. Daarom kunnen de zes panelen aan de voorkant nu open: drie keer
twee deurtjes, met daarachter een ondiep kastje met twee planken en drie rijen flesjes achter elkaar. De zuiltjes met leeuwen staan er vlak
voor. Daarom gaan niet alle deurtjes even ver open: van 67 tot 90 graden. In het printmodel draaien ze op stukjes paperclip. Wat hiervan
uit bronnen komt, staat in [bevinding 19](BEVINDINGEN.md#19-kastjes-met-deurtjes-in-het-voetstuk).

## 7. Zelf aanpassen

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

## 8. Het water

Waar bleef de eau de cologne? Olaf dacht eerst dat de hele kolom het reservoir was. Toen kwam de zwaartekracht ertussen: zonder pomp moet de
voorraad boven de spuiters liggen. Zo werd het de schotel met deksel, met daaronder de kern achter de wapens. Een krant uit 1875 hielp met de
rest: 300 liter, genoeg voor een dag, en opgevangen in het voetstuk.

In het model loopt het water van de schotel via de kern naar de drie koppen, valt in de kommen en gaat door buizen naar een zinken vat met een
kraan in de kast. De buizen en het vat zijn verzonnen, want geen bron beschrijft ze. **Het printmodel is niet bedoeld om met vloeistof te vullen.**
De berekening staat in [bevinding 14](BEVINDINGEN.md#14-hoe-het-water-liep).

## 9. De website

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
[Bronnen en keuzes](BRONNEN.md#de-figuren-in-het-3d-model).

Olaf wilde het geluid ook verbinden met de artikelen. Bij elk bericht staat nu een knop *Lees voor*. Eerst waren dat alleen de eerste regels, met een
mannen- of een vrouwenstem. Later koos hij voor alleen de mannenstem, iets sneller, en voor het hele artikel. Zo kunnen ook mensen die niet kunnen zien alles volgen.
Daarna werd de stem nog sneller en kwam er een knop voor de snelheid bij, omdat wie veel met voorleessoftware werkt vaak heel snel luistert. Tijdens het voorlezen loopt
een gele markering met de stem mee over de oude krant. Je springt vooruit of terug met de tijdbalk, of door een woord aan te klikken. Wie in de zaal het geluid aanzet, hoort bovendien
iemand zacht een willekeurig artikel voorlezen.

Later kwamen er een knop voor het bovenaanzicht en een uitgang bij. In de zaal zat nog geen deur. De witte flessen leken op moderne melkflessen; ze zien er nu uit als
steengoed, en ook de verf en het metaal zijn minder glad. Waarom, staat in [bevinding 2](BEVINDINGEN.md#2-zes-soorten-flessen).

### De zaal overgedaan

De eerste zaal was voor een groot deel verzonnen. Alleen een strook boven het gordijn staat op foto 3, en de rest was erbij bedacht: een zwaar stenen plafond met sterren, dichte muren en een deur met Uitgang erop.
Olaf vond dat terecht veel te massief. Het Paleis voor Volksvlijt was juist gietijzer en glas. Hij stuurde beelden met rode cirkels om de hoge doorgangen en de vlaggen.

Daarna zijn de beschrijvingen van 124 beelden op Wikimedia Commons doorgenomen, en de kranten nog eens gelezen. Drie foto's uit 1864 laten de grote zaal scherp genoeg zien om de zuilen, de galerij, de bogen en het
dak na te bouwen. Een tekening van een zijzaal leverde iets onverwachts op. Daar zit een boog in met een rij ronde vlakken, en die lijkt sterk op de boog boven het gordijn op foto 3. De foto is dus waarschijnlijk in een zijzaal
van het paleis gemaakt. Zeker is dat niet.

De eerste versie van het ijzerwerk was nog erg eenvoudig: ringen in de hoeken van de bogen, korte zuilen boven en overal dezelfde kruisen. Olaf legde er twee foto's naast en wees op de bogen en op een bovenste verdieping die ontbrak.
Daarop is het ijzerwerk nog een keer gemaakt, nu met ranken, gaatjes in de stijlen, een ander hek en boogramen boven de bogen.

![Het glazen dak, de zuilen en de vlaggen van de grote zaal, Wegner en Mottu, 1864](bronnen/paleis/wegner-mottu-osim-2263.jpg)

*De grote zaal in 1864, gefotografeerd door Wegner en Mottu. Publiek domein, via Wikimedia Commons.*

Er waren twee problemen. De zijzaal van foto 3 had pleisterwerk, terwijl Olaf de zuilen en het glas van de grote zaal wilde. Ze staan nu samen in één zaal, en dat is een keuze. Boven het gordijn is in de fotostand
nog steeds precies te zien wat op de foto staat. Het tweede probleem was de ruimte: de zuilen stonden voor de krantenberichten. Ze zijn verschoven naar de plekken ertussen, en dat is voor elke zuil en elk bericht nagemeten.

[Bronnen en keuzes](BRONNEN.md#de-zaal-in-het-3d-model) zet per onderdeel de bron naast wat er is ingevuld.

### Klikken op alles wat je ziet

Olaf wilde bij elke figuur, elke vlag en elk stuk ijzerwerk kunnen zien waar het op berust. Dat dwong tot beter kijken. De eerste kleuren van de kleding waren vrij gekozen, en de kinderwagen was een algemeen model. Nu
volgt elke figuur een eigen plaat, en is de kinderwagen gemaakt naar één wagentje uit omstreeks 1870 in het Science Museum. Klik je op een figuur, dan kun je die in het midden ronddraaien. Rechts staat het historische voorbeeld.

De foto van dat wagentje heeft geen vrije licentie. Olaf koos ervoor hem toch te tonen, met volledige bronvermelding en een uitleg over de rechten. Daarnaast staan een vergelijkbaar wagentje van John Ward, een oude prent, een patent uit 1874 en een tekening uit 1873. Voor de mannen was er eerst alleen een plaat met hoeden. Later kwamen er een modeplaat uit 1877 en
twee bewaarde kledingstukken bij.

### Letters uit de negentiende eeuw

De titels staan in Besley. Die letter gaat terug op de Clarendon, die in 1845 in Londen is gemaakt en in de tijd van de fontein veel werd gebruikt. De gewone tekst staat in Literata, die is gemaakt om lang van een scherm te lezen.
Onderaan elke pagina kun je overstappen op Atkinson Hyperlegible Next, een letter zonder schreven van het Braille Institute voor mensen die minder goed zien.

### Een adres voor alles

Elk onderdeel, elk bericht en elke figuur heeft nu een eigen webadres. Zo kun je iemand precies laten zien wat jij ziet, en werkt de knop Terug van je browser zoals je verwacht.
Alle adressen staan bij elkaar op de pagina [Webadressen](https://ookgezellig.github.io/arnhemsche-eau-de-cologne-fontein/adressen.html).

### Zien wat er gebeurt

Olaf klikte op Kastjes open en zag niets, want hij stond met zijn rug naar de kastjes. Nu rekent de zaal eerst uit of het deel in beeld is. Zo niet, dan loop je ernaartoe en gaan daarna pas de deurtjes open. Dat geldt ook voor het water en het gordijn.

### Een figuurtje om te printen

Olaf wilde de figuren uit de zaal kunnen printen, in kleur. Op het scherm bestaan ze uit losse schilletjes die door elkaar steken. Daar kan een printer niets mee.
Een script vult elk figuur daarom op met blokjes van 0,32 mm. De buitenkant daarvan wordt weer een gladde vorm, overal 0,28 mm dikker dan op het scherm.
Daarna wordt de vorm per kleur verdeeld. Zo zijn er 14 figuren van één stuk. Ze zijn nog niet geprint.

### Voor iedereen te gebruiken

Elke knop onder het 3D-model heeft een toets, en alles is met het toetsenbord te bereiken. De pagina's zijn met een automatische controle nagekeken. Wat dat wel en niet zegt, staat op de pagina [Toegankelijkheid](https://ookgezellig.github.io/arnhemsche-eau-de-cologne-fontein/toegankelijk.html).

### Zoeken

Met 60 berichten, twee artikelen en negen pagina's werd het lastig iets terug te vinden. De zoekpagina doorzoekt alle tekst en verdeelt de resultaten over twee tabbladen: kranten en publicaties, en de site zelf. De index wordt
gemaakt als de site wordt gebouwd. Zoeken gebeurt in je eigen browser, dus wat je intikt gaat nergens heen.

Lang draaide de website alleen om het 3D-model. Olaf miste het belangrijkste: waarom is die fontein gemaakt? Wie de site opent, weet niets van een parfumfabriek
in Arnhem of van het Paleis voor Volksvlijt. De voorpagina vertelt daarom nu eerst het verhaal, geschreven naar zijn twee artikelen en met de oude krantenberichten
ernaast. De kranten, de onderdelen met hun maten en het zelf maken kregen elk een eigen pagina. Alles over de reconstructie zelf staat op de achtergrond, en is via
de vaste voet van elke pagina te vinden. Dit gesprek lees je als [chat](PROMPTS.md).

## 10. De fontein van steentjes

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
- **De doos** heeft een los deksel en kan open. Erin liggen een bouwboekje en vijf zakjes; die inhoud is verzonnen. Hij bestaat alleen op de website. Er staat bewust geen LEGO-logo op, want dat is een beschermd merk en dit is geen product van de LEGO Groep.

Zelf opnieuw maken, met een lokale server in de hoofdmap:

```bash
python scripts/steentjes/bouw.py
python scripts/steentjes/render.py http://127.0.0.1:8138 beeldenmap
python scripts/steentjes/doos.py http://127.0.0.1:8138 beeldenmap
python scripts/steentjes/binnenkant.py
python scripts/steentjes/doosbeeld.py http://127.0.0.1:8138
```

De [onderdelenlijst](ontwerp/steentjes/onderdelenlijst.csv) is een CSV-bestand.

## 11. De bouwplaat van karton

Wie geen 3D-printer heeft, kan de fontein ook knippen en plakken. De [bouwplaat](bouwplaat) telt 7 vellen A4 met de delen en 2 vellen uitleg.
Het resultaat is 25,5 cm hoog en 15,4 cm breed, op een schaal van ongeveer 1 op 22,5.

- **Hoe het werkt:** een script rolt en vouwt elk onderdeel van het 3D-model uit tot een plat vel. De kleuren zijn van het model overgenomen.
- **Wat is nagerekend:** de computer vouwt dezelfde vlakjes weer in elkaar. Zo ontstond ook het plaatje van de gebouwde fontein.
- **Wat niet is nagerekend:** of het echt te bouwen is. Niemand heeft het nog geprobeerd.
- **Weggelaten:** de zwaarden van twee ridders en de puntige stangetjes naast de panelen.
- **Vereenvoudigd:** de vrouw, de ridders, de leeuwen en de wapens zijn plat. De ronde delen zijn kokers en kegels. Achter en rechts is ingevuld.

Opnieuw maken: `python scripts/bouwplaat.py`.

### De kijkdoos

De [kijkdoos](kijkdoos) is de zaal in het klein, met de fontein in laagjes achter elkaar. Je plakt 9 vellen A4 in een doos en kijkt door een gat naar binnen. Bij de pdf zitten 2 vellen uitleg.

- **Hoe het werkt:** de vellen zijn plaatjes van het 3D-model, elk van een ander stuk van de zaal.
- **Wat is nagerekend:** alles past op A4, elk figuur heeft een voetje om op te staan en door het gat zie je de fontein bijna helemaal vrij.
- **Wat niet is nagerekend:** of er genoeg licht in de doos komt. Niemand heeft hem nog gemaakt.

Opnieuw maken: `python scripts/kijkdoos_beelden.py` en daarna `python scripts/kijkdoos.py`.

### In lagen, als een hoogtekaart

Het [lagenmodel](lagenmodel) is de fontein in 85 horizontale plakken van 3 mm karton. Het wordt 33 cm hoog en 19,8 cm breed, ongeveer 1 op 17.

- **Hoe het werkt:** een script snijdt het 3D-model in plakken en legt de 173 stukken op 26 vellen A4. Kleine stukken liggen in het gat van de grote ringen. Op elke laag staat een stippellijn voor de volgende.
- **Losse figuren:** in de eerste versie waren de maagd, de ridders en de wapens niet te herkennen, want een horizontale plak van een arm of een gezicht is maar een vlekje. Ze zijn nu losse stapeltjes van 2 mm karton, rechtop gesneden van achter naar voren. Dat zijn 119 stukken op één vel. Ook acht leeuwtjes doen nu mee.
- **Stevig:** satéprikkers gaan door de hoeken van de kast, door de standaards en door de zuil.
- **Wat is nagerekend:** elk stuk past op het papier, niets overlapt, elk stuk rust op de laag eronder en elke figuur heeft een voet om op te staan. Het kleinste stuk is 15 vierkante millimeter.
- **Wat niet is nagerekend:** of het stevig genoeg is en hoe lang het snijden duurt. Niemand heeft het nog gemaakt.
- **Dikker gemaakt:** te smalle delen kun je niet netjes snijden. Rijen flesjes werden daardoor een golvende rand, en de benen van een ridder één blokje.
- **Gedrukt in plaats van gesneden:** gezichten en plooien staan op het papier.
- **Weggelaten:** de drakenkoppen, de stang, de deurtjes, de leeuwenkopjes boven, de vrouw in het wit en de zwaarden van twee ridders.

Opnieuw maken: `python scripts/karton_lagen.py`.

## 12. De fontein van hout

Olaf vroeg om een versie van dunne houten platen die in elkaar klikken en die je kunt beschilderen. De [bestanden](lasersnijden) zijn gemaakt
voor een lasersnijder: 116 delen uit 4 platen triplex van 600 bij 300 bij 3 mm. De fontein wordt 37,6 cm hoog, ongeveer 1 op 15.

- **Hoe het werkt:** het voetstuk is een kist met vingers op de hoeken. De zuil is een kruis van twee platen, waar ronde schijven overheen zakken.
- **Wat is nagerekend:** alle lippen vallen in een gleuf, geen delen lopen door elkaar, en overal blijft ruim 3 mm hout over. Dat klopt ook bij een dikte van 2,8 en 3,2 mm.
- **Wat niet is nagerekend:** of het klemt, en of een lasersnijder de bestanden goed inleest. Er is nog niets gesneden.
- **Vereenvoudigd:** de figuren zijn plat en van de flessen staat alleen de buitenste rij er. De figuren en wapenschilden zijn zonder zwaarden en pijlen.
- **Zwakke plek:** de reling is ongeveer 4 mm dik en breekt snel.

Opnieuw maken: `python scripts/lasersnijden.py`.

### Voor een freesmachine

Een frees is rond en laat in elke binnenhoek een beetje hout staan. Een hoekige lip past daar dan niet in. De [freesbestanden](frezen) hebben
daarom in alle 932 rechte binnenhoeken een klein rond hapje, voor een frees van 2 mm of dunner.

- **Wat is nagerekend:** wat een frees van 2 mm laat staan. Met dat hout zijn de delen weer in elkaar gezet: alle lippen passen en niets loopt door elkaar.
  Zonder hapjes zou de frees geen enkele van die hoeken halen.
- **Wat is aangepast:** meer ruimte tussen de delen en langs de rand. De breedte van de frees is niet verrekend, want dat doet het programma van de machine.
- **Wat niet is nagerekend:** bruggetjes, snelheid en diepte. Er is nog niets gefreesd.

Opnieuw maken: `python scripts/frezen.py`.
