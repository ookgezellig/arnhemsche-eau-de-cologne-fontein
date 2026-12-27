# Hoe deze site is gemaakt

Hoe een AI oude kranten opzocht, handschrift las en daar samen met Olaf Janssen een website van maakte.

Op 25 december 2026 begon Olaf Janssen met een vraag aan Claude, een AI-model: maak de Arnhemsche Eau de Cologne-fontein na in 3D. Daar bleef het niet
bij. Er kwam een website omheen, met kranten, akten, brieven en een stem die alles voorleest. Hier lees je hoe dat ging, ook waar het misging.

Er zijn twee bouwverhalen:

- **Dit verhaal** gaat over het onderzoek en de website.
- **[Hoe het 3D-model is gemaakt](BOUWVERHAAL.md)** gaat over de fontein zelf: meten op foto's, figuren maken, printen.

## Wie deed wat?

| Olaf Janssen | Claude |
|---|---|
| Deed jaren onderzoek naar de fabriek en schreef er twee artikelen over | Las de artikelen, de noten en drie presentaties |
| Leverde foto's, tekeningen en scans | Zocht kranten en akten op, en knipte ze uit |
| Bedacht wat er op de site moest komen | Schreef de code, de teksten en de overgeschreven brieven |
| Keek mee en zag fouten | Rekende na, verbeterde en legde vast wat onzeker is |

Olaf typte geen code. Hij sprak zijn vragen in, vaak met een schermafbeelding waarop iets rood was omcirkeld. Het hele gesprek staat [op de site](PROMPTS.md).

## 1. Zoeken in oude kranten

De Koninklijke Bibliotheek heeft miljoenen krantenpagina's gescand in [Delpher](https://www.delpher.nl/). Een computer heeft de tekst gelezen, dus je kunt erin zoeken.
Claude deed dat eerst via het zoekformulier, net als ieder ander. De krantenberichten kwamen langs drie wegen op de site:

- **De noten van de artikelen.** Olaf verwijst in zijn artikelen naar kranten, maar vaak zonder link. Claude zocht de goede pagina erbij.
- **De presentaties.** In drie PowerPoints stonden plaatjes en links van artikelen. Claude haalde de links eruit en knipte 107 berichten opnieuw uit de originele scan.
- **Verder zoeken.** Met namen als Verwaaijen en Starke kwamen er zeventien berichten bij die niet in de artikelen en de presentaties staan. Ze staan op [een eigen lijst](BEVINDINGEN.md#24-zelf-gevonden-berichten).

Zo groeide de verzameling van 17 naar 218 berichten.

In de presentaties stonden ook 205 links naar andere sites. Claude opende ze allemaal: 107 deden het niet meer goed. Drie adressen waren zelfs overgenomen door een goksite.
Voor een deel is een nieuw adres of een kopie gevonden. Dat staat in het [overzicht van dode links](DODE-LINKS.md).

## 2. Een artikel uitknippen

Een krantenpagina van 1875 staat vol kleine berichten. Waar begint er een en waar houdt het op? De KB bewaart bij elke scan ook de plek van elke regel tekst.
Hieronder zijn die regels blauw. De twee roze vakken zijn het bericht over de fontein. Het begint onderaan de ene kolom en gaat bovenaan de volgende verder.
Een script haalt de vakken uit de scan en zet ze onder elkaar.

![Links de voorpagina van de Arnhemsche Courant van 9 november 1875, met de herkende regels in blauw en het bericht over de fontein in twee roze vakken. Rechts het bericht als één geheel.](beelden/bouwverhaal/van-krantenpagina-naar-uitsnede.webp)

In het begin ging dat mis. Claude knipte rond de woorden "Eau de Cologne", en dan ontbrak soms het begin of het einde. Olaf zag dat bij een bericht uit het
Dagblad van Zuidholland en omcirkelde wat er had moeten staan. Daarna zijn alle uitsneden naast de krantenpagina gelegd. Bij 23 berichten ontbrak een deel.

Nu is er een vaste controle. Een script laat zien wat er boven en onder elke knip staat. Bij de rechtszaak uit 1884 stopte de knip midden in een zin:

![Twee keer dezelfde kolom uit het Weekblad van het Recht van 25 september 1884. Links loopt de roze kniplijn midden door de uitspraak. Rechts staat ze eronder, na de namen van de advocaten.](beelden/bouwverhaal/te-kort-en-heel.webp)

## 3. Akten opzoeken

De geboorteakten van de drie hoofdrolspelers liggen in drie archieven. Olaf vroeg hoe Claude wist dat Van den Bergh nog maar 26 was. Dat was een goede vraag, want in zijn presentatie
spraken twee stambomen elkaar tegen. Alleen de akte kon dat oplossen.

- **Van den Bergh:** het Stadsarchief Rotterdam vraagt eerst of je een mens bent. Dat mag een AI niet voor je aanvinken. Olaf opende de site, Claude bladerde daarna door de scans naar de goede bladzijde.
- **Verwaaijen:** zijn akte staat in het Gelders Archief, bij nummer 448 van 1846. Claude zocht hem helemaal zelf op.
- **Starke:** zijn akte zat al in een presentatie van Olaf.

Van den Bergh bleek op 25 juni 1845 geboren. In januari 1872 was hij dus inderdaad 26.

## 4. Handschrift lezen

De tekstherkenning van oude kranten kan niets met sierlijk handschrift. Claude kijkt daarom zelf naar de scan en schrijft regel voor regel over wat er staat. Dat is gedaan bij
achttien akten en brieven. Elke regel wordt drie dingen:

| Stap | Voorbeeld uit de akte van Verwaaijen |
|---|---|
| Wat er staat | compareerde voor ons Jonkheer Mr. Nedermeijer Ridder van Rosenthal |
| Wat de stem zegt | compareerde voor ons, jonkheer meester Nedermeijer, ridder van Rosenthal |
| Waar het staat | regel 2 en 3 van de scan, met een vak om elk woord |

Een stem van nu struikelt over oude spelling. Daarom maakt een script van *eenen zoon* een *een zoon*, en worden afkortingen voluit geschreven. De oude tekst blijft bewaard en die lees je op de site.

## 5. Een vak om elk woord

Tijdens het voorlezen loopt een gele markering mee over de scan. Dan moet je van elk woord weten waar het staat. Om dat te controleren kleurt een script alle vakken in, om de beurt geel, blauw en roze.
Zo zie je meteen of er een regel verschoven is.

![De drie geboorteakten van Starke, Van den Bergh en Verwaaijen, met om elk woord een geel, blauw of roze vak.](beelden/bouwverhaal/woordvakken-geboorteakten.webp)

Van dichtbij zie je hoe het werkt, en ook waar het niet precies is. Bij handschrift weet het script waar een regel begint en eindigt. De woorden verdeelt het daarover, lange woorden krijgen meer ruimte.
Schrijft de ambtenaar het ene woord breed en het andere smal, dan valt een vak net naast het woord.

![De eerste regels van de akte van Verwaaijen van dichtbij. De meeste vakken passen, maar enkele grenzen vallen midden in een woord.](beelden/bouwverhaal/woordvakken-dichtbij.webp)

Bij gedrukte kranten gaat het preciezer. Daar leest de tekstherkenning van Windows de woorden, met hun plek. Een script legt die naast de goede tekst en zoekt uit welk woord bij welk vak hoort, ook als de computer
een letter verkeerd leest.

![Een krantenbericht uit juli 1863 over de school van Starke, met om elk woord een gekleurd vak.](beelden/bouwverhaal/woordvakken-krant.webp)

## 6. Voorlezen

Olaf wilde het geluid verbinden met de artikelen, zodat ook mensen die niet kunnen zien alles kunnen volgen. Eerst las de site alleen de eerste regels voor, met een mannen- of een vrouwenstem.
Nu leest één mannenstem hele artikelen voor, samen meer dan drie uur.

- **De stem** is van de computer. Het is het gratis programma Piper, met een Nederlandse stem die is gemaakt van voorgelezen boeken.
- **Snelheid:** wie veel met voorleessoftware werkt, luistert vaak snel. Daarom is er een knop voor de snelheid.
- **Springen:** met de tijdbalk, of door een woord op de scan aan te klikken.
- **Nog niet alles:** 142 artikelen hebben nog geen stem. Hun tekst is door de computer gelezen en zit nog vol fouten. Die moet eerst iemand nakijken.

## 7. Van losse lijsten naar één tijdlijn

Eerst waren er een krantenpagina en een pagina met archiefstukken. Olaf vond dat vreemd: een brief aan de koning en een krantenbericht erover horen bij elkaar. Het maakt niet uit
waar een document vandaan komt, maar wat het vertelt over de fabriek. Nu staat alles op [één tijdlijn](https://ookgezellig.github.io/arnhemsche-eau-de-cologne-fontein/tijdlijn.html), van de geboorte van de drie hoofdrolspelers tot het einde van de fabriek.

Ook de voorpagina is omgegooid. Lang draaide de site alleen om het 3D-model. Maar wie hem opende, wist niets van een parfumfabriek in Arnhem of van het Paleis voor Volksvlijt. Nu komt het verhaal eerst,
in drie hoofdstukken: voor de fontein, de fontein en na de fontein.

## 8. Zoeken in alles

Met [de zoekpagina](https://ookgezellig.github.io/arnhemsche-eau-de-cologne-fontein/zoeken.html) doorzoek je de kranten, akten, brieven, artikelen en alle pagina's van de site. Een akte vind je in de oude én in de nieuwe spelling. De lijst met woorden wordt gemaakt als de site wordt gebouwd.
Het zoeken zelf gebeurt in je eigen browser, dus wat je intikt gaat nergens heen.

## 9. Voor iedereen te gebruiken

- **Toetsenbord:** alles is zonder muis te bereiken. Elke knop onder het 3D-model heeft een eigen toets.
- **Letters:** de titels staan in Besley. Die letter gaat terug op de Clarendon uit 1845, die in de tijd van de fontein veel werd gebruikt. De gewone tekst staat in Literata, gemaakt om lang van een scherm te lezen.
  Onderaan elke pagina kun je overstappen op Atkinson Hyperlegible Next, een letter zonder schreven voor mensen die minder goed zien.
- **Webadressen:** elk onderdeel, elk document en elke figuur heeft een eigen adres. Zo kun je iemand precies laten zien wat jij ziet. Ze staan op de pagina [Webadressen](https://ookgezellig.github.io/arnhemsche-eau-de-cologne-fontein/adressen.html).
- **Nagekeken:** de pagina's zijn met een automatische controle getest. Wat dat wel en niet zegt, staat bij [Toegankelijkheid](https://ookgezellig.github.io/arnhemsche-eau-de-cologne-fontein/toegankelijk.html).

## 10. Het 3D-model

Hier begon het mee, en het is een verhaal op zich. Op een foto uit 1875 of 1876 is na te rekenen waar de fotograaf stond. Vanaf dat punt is elke versie van het model over de foto gelegd, tot alles paste. Zo kwam ook aan
het licht dat de zuil niet in het midden staat.

![Links de foto van de fontein, rechts het 3D-model vanaf hetzelfde standpunt.](beelden/renders/foto-en-model.jpg)

[Lees hoe het 3D-model is gemaakt](BOUWVERHAAL.md). Daar staan ook de zaal, de bezoekers, de bouwplaat, het houten model en de fontein van steentjes.

## 11. Wat ging er mis?

- **Te kort geknipt:** 23 berichten misten een begin of een eind. Olaf vond de eerste.
- **Verkeerde link:** zeven links naar kranten wezen naar de verkeerde plek. Nu kijkt een script of een link klopt met de tekst van het bericht.
- **Niet alles gelezen:** waarom de eigenares de fabriek in 1905 verkocht, werd pas duidelijk toen de hele advertentie was gelezen. Ze vertrok naar Indië.
- **Te groot:** GitHub geeft de site gratis een plek, tot 1 GB. Die grens kwam snel dichtbij door alle scans, geluiden en printbestanden. Bij elke keer bouwen wordt nu geteld hoe groot de site is.

## 12. Wat moet je niet zomaar geloven?

- **Het handschrift** is nog niet nagekeken door iemand die er veel ervaring mee heeft. Vooral namen kunnen verkeerd gelezen zijn.
- **Door de computer gelezen kranten** hebben leesfouten. Dat staat er steeds bij.
- **De samenvattingen en de uitleg** bij de berichten zijn door Claude geschreven. Kijk bij twijfel op de scan, die staat er altijd naast.
- **Wat is ingevuld** in het 3D-model staat bij [Bronnen en keuzes](BRONNEN.md).

## 13. Zelf bekijken of nadoen

Alle scripts staan [op GitHub](https://github.com/ookgezellig/arnhemsche-eau-de-cologne-fontein). Dit zijn de belangrijkste:

| Wat | Script |
|---|---|
| Een krantenartikel lezen, met de plek van elke alinea | `scripts/kranten/lees_artikel.py` |
| Berichten uitknippen | `scripts/kranten/knip_berichten.py` |
| Kijken wat er boven en onder een uitsnede staat | `scripts/kranten/controleer_uitsneden.py` |
| Links naar Delpher controleren | `scripts/kranten/controleer_links.py` |
| Overgeschreven akten en brieven verwerken | `scripts/website/maak_handschrift.py` |
| Oude spelling omzetten | `scripts/website/spelling.py` |
| Laten voorlezen | `scripts/website/maak_voorlezen.py` |
| De gele markering op kranten | `scripts/website/maak_meelezen.py` |
| De beelden op deze pagina | `scripts/website/maak_bouwverhaalbeelden.py` |
| De hele site bouwen | `scripts/website/bouw.py` |
