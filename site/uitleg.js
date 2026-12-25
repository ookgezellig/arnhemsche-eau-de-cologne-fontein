// Uitleg per onderdeel. deel(naam) geeft de groep waar een vorm uit het model bij hoort; uitleg(groep) geeft de tekst.
// bron: wat de foto of een andere bron laat zien, en wat is ingevuld. Naamgeving van de vormen: zie site/fontein.glb.
const PLEK = { vl: 'linksvoor', vr: 'rechtsvoor', al: 'linksachter', ar: 'rechtsachter', lv: 'linksvoor', rv: 'rechtsvoor', la: 'linksachter', ra: 'rechtsachter' };
const ZIJDE = { v: 'aan de voorkant', l: 'aan de linkerkant', r: 'aan de rechterkant', a: 'aan de achterkant' };

export function deel(naam) {
  const m = r => naam.match(r); let k;
  if (k = m(/^(?:wand|opschrift)_(?:.*_)?([vlra]\d)$/)) return 'wand_' + k[1];
  if (k = m(/^zuil_(?:.*_)?([vl]\d)$/)) return 'zuil_' + k[1];
  if (k = m(/^blad_(vl|vr|al|ar)$/)) return 'blad_' + k[1];
  if (k = m(/^blad_([lr])([va])_/)) return 'blad_' + k[2] + k[1];
  if (k = m(/^ring_([ab])_(onder|boven)_.*_(vl|vr|al|ar)$/)) return `ring_${k[1]}_${k[2]}_${k[3]}`;
  if (k = m(/^kom_.*?(vl|vr|al|ar)$/)) return 'kom_' + k[1];
  if (k = m(/^(?:nop_)?wapen_(nl|vs|keulen)/)) return 'wapen_' + k[1];
  if (m(/^nop/)) return 'nop';
  if (m(/^ridderbasis/)) return 'ridderbasis';
  if (m(/^schaal/)) return 'schaal';
  if (m(/^reservoir/)) return 'reservoir';
  if (m(/^(platform|koppel|stang)/)) return m(/^(platform|koppel|stang)/)[1];
  return naam;
}

const rechts = 'De rechterkant en de achterkant staan op geen enkele foto. Hoe ze eruitzagen is een aanname.';
const kleur = 'De vorm volgt de foto. De kleur komt van de tekening van Cuypers of is gekozen.';
const TEKST = [
  [/^wapen_nl/, 'Het wapen van Nederland', 'Een gouden leeuw op blauw, met een koninklijke kroon. Op het lint eronder staat de spreuk <i>Je maintiendrai</i>: ik zal handhaven.', 'Dit schild is op de foto goed te zien. De kleuren zijn die van het echte rijkswapen.'],
  [/^wapen_vs/, 'Het wapen van de Verenigde Staten', 'Het wapen van het gastland. De wereldtentoonstelling van 1876 in Philadelphia vierde dat de Verenigde Staten honderd jaar onafhankelijk waren.', 'Dat dit wapen erop zat, staat in krantenberichten van toen. De plek op de fontein en de vorm zijn ingevuld.'],
  [/^wapen_keulen/, 'Het wapen van Keulen', 'Drie kronen boven elf zwarte vlammen. Keulen was de stad van het beroemde reukwater waarmee de Arnhemse fabriek wilde wedijveren.', 'Dat dit wapen erop zat, staat in krantenberichten. Op een stereofoto uit Philadelphia is een tweede schild te zien, waarschijnlijk dit. Bewezen is dat niet.'],
  [/^wapenkern/, 'De kern achter de wapens', 'Dit blok draagt de drie wapenschilden en het reservoir erboven.', 'Dit deel zit verstopt. Het is bedacht om het model stevig in elkaar te kunnen zetten.'],
  [/^ring_b_onder/, 'Buikige flesjes', 'Flesjes eau de cologne met een donkere inhoud, een licht etiket en een bolle stop. Ze stonden in een kring onder de opvangkom.', 'De vorm is op de foto te zien. De kleuren en het etiket zijn ingevuld.'],
  [/^ring_b_boven/, 'Flesjes met een glazen stop', 'Kleine flesjes eau de cologne met een grote, geslepen stop. Ze stonden op de bovenste ring, vlak onder de opvangkom.', 'De vorm is op de foto te zien. De kleuren zijn ingevuld.'],
  [/^ring_a/, 'Slanke flesjes', 'Hoge, ronde flesjes eau de cologne met een breed etiket. De fabriek liet zo zien wat er te koop was.', 'De vorm is op de foto te zien. De kleuren en het etiket zijn ingevuld.'],
  [/^blad_vl/, 'Flessen op de toonbank', 'Hier staan verschillende soorten bij elkaar: rechthoekige flessen, kegelvormige flesjes en om de hoek groter sierglas.', 'De rechthoekige en de kegelvormige flessen zijn op de foto goed te herkennen. Het sierglas is vaag. De kleuren zijn ingevuld.'],
  [/^blad_vr/, 'Flessen op de toonbank', 'Kegelvormige flesjes en daarnaast hoge, slanke flessen. Dit zijn de grootste van de fontein.', 'De voorkant is op de foto te zien. ' + rechts],
  [/^blad_/, 'Flessen op de toonbank', 'Een deel van de toonbank, vol flessen eau de cologne.', 'De toonbank liep rondom. Welke flessen er aan deze kant stonden, is ingevuld.'],
  [/^kom_/, 'Opvangkom', 'In deze kom werd de eau de cologne opgevangen die de fontein spoot. Het gebruikte reukwater werd daarna verzameld in het voetstuk. Volgens de krant waren de drie kommen geëmailleerd en versierd met groen en bloemen.', kleur + ' Het zink aan de binnenkant is een keuze.'],
  [/^etagevoet/, 'Voet onder de flesjes', 'Deze voet draagt de ronde plateaus met flesjes en de opvangkom.', 'De voet gaat op de foto grotendeels schuil achter de flessen. De vorm is ingevuld.'],
  [/^etage_/, 'Plateau voor flesjes', 'Onder elke opvangkom stonden twee ronde plateaus boven elkaar, vol flesjes eau de cologne.', 'De plateaus zijn op de foto te zien en staan in de krantenberichten.'],
  [/^reservoir/, 'Het reservoir', 'Hierin zat het reukwater: zo’n 300 liter. Volgens berichten van toen was dat genoeg om een hele dag te spuiten.', kleur + ' De 300 liter staat in krantenberichten.'],
  [/^deksel/, 'Het deksel van het reservoir', 'Het deksel sluit het reservoir af. Daarbovenop staat de maagd.', kleur],
  [/^leeuwenkop/, 'Sierkop op het reservoir', 'Rond het reservoir zitten zulke kopjes. Het lijken leeuwen met manen en een open bek.', 'De manen en de donkere bek zijn op de foto te zien, de ogen niet zeker. Aan de achterkant zijn dezelfde koppen aangenomen.'],
  [/^drakenkop/, 'Spuitende dierenkop', 'Drie slangen- of drakenkoppen spoten het reukwater naar de drie opvangkommen. Ze zaten verborgen tussen groene planten.', 'De koppen zijn op de foto te zien. Dat ze precies op de kommen gericht zijn, is een keuze in dit model.'],
  [/^maagd/, 'De maagd', 'Het vergulde beeld bovenop. De vrouw houdt een spons met reukwater boven haar hoofd, om zich ermee te bevochtigen.', 'De houding volgt de foto. Ze heft haar linkerarm; op het ontwerp van Cuypers was dat haar rechterarm.'],
  [/^ridder_/, 'Ridder', 'Middeleeuwse ridders dragen het bovenstuk, zo lijkt het. Ze staan gebogen, met de handen in de zij.', 'Op de foto zijn er drie te zien. De krant noemt er vier, daarom heeft het model er vier.'],
  [/^ridderbasis/, 'Voetstuk van de ridders', 'Hierop staan de vier ridders. Langs de rand loopt een band met cirkels.', kleur],
  [/^schacht/, 'De middenzuil', 'Deze zuil staat tussen de ridders en draagt het hele bovenstuk.', 'Tussen de ridders is op de foto een donkere zuil te zien. De precieze vorm is ingevuld.'],
  [/^trommel/, 'Voet van de middenzuil', 'Hiermee staat de zuil met de ridders op het voetstuk. De zuil staat niet in het midden, maar rechtsachter.', 'De plek is te zien op een plattegrond van de tentoonstelling en op twee foto’s.'],
  [/^schaal/, 'De brede schaal', 'Deze schaal lijkt op de schouders van de ridders te rusten. Erop staan de wapenschilden en de spuitende dierenkoppen.', kleur],
  [/^leeuw_/, 'Leeuwtje', 'Zulke leeuwtjes droegen de stang rond de toonbank. De krant noemde ze ‘oud-Hollandsche leeuwen’.', 'Er stonden er vier aan de voorkant en vier aan de linkerkant. Zo is het op de foto te zien.'],
  [/^zuil_/, 'Gedraaid zuiltje', 'Op elk zuiltje zit een leeuwtje dat de stang rond de toonbank draagt.', kleur],
  [/^stang/, 'De stang', 'Een stang langs de voorkant en de linkerkant, gedragen door de leeuwtjes. Hij hield bezoekers op een kleine afstand van de flessen.', 'De stang is op de foto te zien. Waarvoor hij diende, is een vermoeden.'],
  [/^wand_[vl]/, 'Paneel van het voetstuk', 'De zijkant van het grote voetstuk, met de naam van de fabriek erboven: Arnhemsche Eau de Cologne Fabriek. Binnenin was ruimte voor een voorraad flessen.', kleur + ' Of de panelen open konden, is niet zeker.'],
  [/^wand_/, 'Vlakke wand van het voetstuk', 'De achterste twee kanten van het voetstuk zijn in dit model vlak gelaten.', rechts],
  [/^hoekstijl/, 'Hoek van het voetstuk', 'Een stijl die twee wanden met elkaar verbindt.', kleur],
  [/^kern/, 'De binnenkant van het voetstuk', 'In het echte voetstuk werd het gebruikte reukwater opgevangen en stond een voorraad flessen.', 'Hoe het er vanbinnen uitzag, is niet bekend. Dit blok geeft het model stevigheid.'],
  [/^platform/, 'De voetplaat', 'De plaat waar alles op staat. In het echt was die ongeveer 3,5 meter breed, in dit model 27 centimeter.', 'De breedte is gemeten op een plattegrond van de tentoonstelling.'],
  [/^koppel/, 'Verbindingsstukjes', 'Hiermee worden de vier delen van de voetplaat aan elkaar geklikt.', 'Deze stukjes horen bij het printmodel en zaten niet in de echte fontein.'],
  [/^nop/, 'Klikverbindingen', 'Met deze nopjes moeten de onderdelen in elkaar passen.', 'Ze horen bij het printmodel en zaten niet in de echte fontein.'],
  [/^dame/, 'Bezoekster', 'Zij staat ernaast om te laten zien hoe groot de fontein was. Ze is 1,60 meter lang.', 'Cuypers tekende zelf ook een vrouw naast zijn ontwerp. Haar lengte is een aanname.'],
];

export function uitleg(groep) {
  const [, titel, tekst, bron] = TEKST.find(t => t[0].test(groep)) || [0, 'Onderdeel', 'Een onderdeel van de fontein.', ''];
  const p = groep.match(/_(vl|vr|al|ar)$/), w = groep.match(/^wand_([vlra])\d$/);
  return { groep, titel, tekst: tekst.replace(/\u00ad/g, ''), bron, plek: p ? PLEK[p[1]] : w ? ZIJDE[w[1]] : '' };
}
