import * as uitsneden from './bronuitsneden.js';
const { FOTO_DEEL = [], PLEK_IN_BRON = {} } = uitsneden; // het script dat deze lijst maakt heeft de pagina zelf nodig, ook als de lijst nog leeg is
// Uitleg per onderdeel. deel(naam) geeft de groep waar een vorm uit het model bij hoort; uitleg(groep) geeft de tekst.
// bron: wat de foto of een andere bron laat zien, en wat is ingevuld. Naamgeving van de vormen: zie site/fontein.glb.
const PLEK = { vl: 'linksvoor', vr: 'rechtsvoor', al: 'linksachter', ar: 'rechtsachter', lv: 'linksvoor', rv: 'rechtsvoor', la: 'linksachter', ra: 'rechtsachter' };
const ZIJDE = { v: 'aan de voorkant', l: 'aan de linkerkant', r: 'aan de rechterkant', a: 'aan de achterkant' };

export function deel(naam) {
  const m = r => naam.match(r); let k;
  if (k = m(/^deur_.*_(v\d)_[lr]$/)) return 'deur_' + k[1];
  if (k = m(/^(?:kastje|kastfles)_.*?_(v\d)/)) return 'kastje_' + k[1];
  if (k = m(/^(?:wand|opschrift)_(?:.*_)?([vlra]\d)$/)) return 'wand_' + k[1];
  if (k = m(/^zuil_(?:.*_)?([vl]\d)$/)) return 'zuil_' + k[1];
  if (k = m(/^blad_(vl|vr|al|ar)$/)) return 'blad_' + k[1];
  if (k = m(/^blad_([lr])([va])_/)) return 'blad_' + k[2] + k[1];
  if (k = m(/^ring_([ab])_(onder|boven)_.*_(vl|vr|al|ar)$/)) return `ring_${k[1]}_${k[2]}_${k[3]}`;
  if (k = m(/^kom_.*?(vl|vr|al|ar)$/)) return 'kom_' + k[1];
  if (k = m(/^(?:nop_)?wapen_(nl|vs|keulen)/)) return 'wapen_' + k[1];
  if (m(/^nop/)) return 'nop';
  if (k = m(/^afvoer_(vl|vr|al)/)) return 'afvoer_' + k[1];
  if (m(/^ridderbasis/)) return 'ridderbasis';
  if (m(/^schaal/)) return 'schaal';
  if (m(/^reservoir/)) return 'reservoir';
  if (m(/^(platform|koppel|stang)/)) return m(/^(platform|koppel|stang)/)[1];
  return naam;
}

const rechts = 'De rechterkant en de achterkant staan op geen enkele foto. Hoe ze eruitzagen is een aanname.';
const kleur = 'De vorm volgt de foto. De kleur komt van de tekening van Cuypers of is gekozen.';
const kastje = 'Volgens de krant dienden de kasten in het voetstuk als bergplaats. Wat erin stond, hoe diep ze waren en hoeveel planken erin zaten, staat nergens. Dat is ingevuld.';
const TEKST = [
  [/^wapen_nl/, 'Het wapen van Nederland', 'Een gouden leeuw op blauw, met een koninklijke kroon. Op het lint eronder staat de spreuk <i>Je maintiendrai</i>: ik zal handhaven.', 'Dit schild is op de foto goed te zien. De kleuren zijn die van het echte rijkswapen.'],
  [/^wapen_vs/, 'Het wapen van de Verenigde Staten', 'Het wapen van het gastland. De wereldtentoonstelling van 1876 in Philadelphia vierde dat de Verenigde Staten honderd jaar onafhankelijk waren.', 'Dat dit wapen erop zat, staat in krantenberichten van toen. De plek op de fontein en de vorm zijn ingevuld.'],
  [/^wapen_keulen/, 'Het wapen van Keulen', 'Drie kronen boven elf zwarte vlammen. Keulen was de stad van het beroemde reukwater waarmee de Arnhemse fabriek wilde wedijveren.', 'Dat dit wapen erop zat, staat in krantenberichten. Op een stereofoto uit Philadelphia is een tweede schild te zien, waarschijnlijk dit. Bewezen is dat niet.'],
  [/^wapenkern/, 'De buis achter de wapens', 'Hieraan zitten de drie wapenschilden vast. Er kan ook reukwater in hebben gezeten: de buis ligt boven de spuitmonden, dus het water kon er vanzelf uitlopen.', 'Dat hier reukwater in zat, is een vermoeden. De buis zit op de foto grotendeels achter de wapens.'],
  [/^ring_b_onder/, 'Tonvormige flesjes', 'Flesjes van donker glas in de vorm van een tonnetje: ribbels boven en onder, met een gladde band in het midden. De hals is ingepakt.', 'De vorm is op de foto te zien. De lichte vlekken op die foto lijken glans te zijn, geen etiket. De kleuren zijn ingevuld.'],
  [/^ring_b_boven/, 'Vierkante flesjes', 'Vierkante flesjes met een grillig uitgesneden etiket en een grote, geplooide kap. Ze stonden op het bovenste plateau, vlak onder de opvangkom.', 'De kap en het etiket zijn op de foto vaag te zien. Wat er op het etiket stond, is niet te lezen. De kleuren zijn ingevuld.'],
  [/^ring_a/, 'Slanke flesjes', 'Lichte, ondoorzichtige flesjes, waarschijnlijk van wit steengoed of melkglas, met een donkere band rondom. Op die band staat een schild met krullen en een lint, een soort wapen.', 'De vorm en het schild zijn op de foto te zien. Wat er op het schild stond, is niet te lezen. Het lijkt niet precies het handelsmerk van de fabriek uit 1876. De kleuren zijn ingevuld.'],
  [/^blad_vl/, 'Flessen op de toonbank', 'Hier staan verschillende soorten bij elkaar: rechthoekige flessen, kegelvormige flesjes en om de hoek groter sierglas.', 'De rechthoekige en de kegelvormige flessen zijn op de foto goed te herkennen. Het etiket is vereenvoudigd: het figuurtje erop is niet te lezen. Het sierglas is vaag. De kleuren zijn ingevuld.'],
  [/^blad_vr/, 'Flessen op de toonbank', 'Kegelvormige flesjes en daarnaast hoge, slanke flessen. Dit zijn de grootste van de fontein.', 'De voorkant is op de foto te zien. ' + rechts],
  [/^blad_/, 'Flessen op de toonbank', 'Een deel van de toonbank, vol flessen eau de cologne.', 'De toonbank liep rondom. Welke flessen er aan deze kant stonden, is ingevuld.'],
  [/^kom_/, 'Opvangkom', 'In deze kom werd de eau de cologne opgevangen die de fontein spoot. Het gebruikte reukwater werd daarna verzameld in het voetstuk. Volgens de krant waren de drie kommen geëmailleerd en versierd met groen en bloemen.', kleur + ' Het zink aan de binnenkant is een keuze.'],
  [/^etagevoet/, 'Voet onder de flesjes', 'Deze voet draagt de ronde plateaus met flesjes en de opvangkom.', 'De voet gaat op de foto grotendeels schuil achter de flessen. De vorm is ingevuld.'],
  [/^etage_/, 'Plateau voor flesjes', 'Onder elke opvangkom stonden twee ronde plateaus boven elkaar, vol flesjes eau de cologne.', 'De plateaus zijn op de foto te zien en staan in de krantenberichten.'],
  [/^reservoir/, 'Het reservoir', 'Hierin zat het reukwater: zo’n 300 liter. Volgens berichten van toen was dat genoeg om een hele dag te spuiten. Een pomp was niet nodig: het reservoir staat hoger dan de spuitmonden.', kleur + ' De 300 liter staat in krantenberichten. Dat er geen pomp was, is een aanname.'],
  [/^deksel/, 'Het deksel van het reservoir', 'Het deksel sluit het reservoir af. Daarbovenop staat de maagd.', kleur],
  [/^leeuwenkop/, 'Leeuwenkop op het reservoir', 'Rond het reservoir zitten zulke kopjes. Het zijn leeuwen met manen en een open bek.', 'De manen en de donkere bek zijn op de foto te zien. Het ontwerp van Cuypers laat ook de ogen en de snuit zien. Aan de achterkant zijn dezelfde koppen aangenomen.'],
  [/^drakenkop/, 'Spuitende dierenkop', 'Drie slangen- of drakenkoppen spoten het reukwater naar de drie opvangkommen. Ze zaten verborgen tussen groene planten.', 'De koppen zijn op de foto te zien. Dat ze precies op de kommen gericht zijn, is een keuze in dit model.'],
  [/^maagd/, 'De maagd', 'Het vergulde beeld bovenop. De vrouw houdt een spons met reukwater boven haar hoofd, om zich ermee te bevochtigen.', 'De houding volgt de foto. Ze heft haar linkerarm; op het ontwerp van Cuypers was dat haar rechterarm.'],
  [/^ridder_/, 'Ridder', 'Middeleeuwse ridders dragen het bovenstuk, zo lijkt het. Ze staan gebogen, met de handen in de zij.', 'Op de foto zijn er drie te zien. De krant noemt er vier, daarom heeft het model er vier.'],
  [/^ridderbasis/, 'Voetstuk van de ridders', 'Hierop staan de vier ridders. Langs de rand loopt een band met cirkels.', kleur],
  [/^schacht/, 'De middenzuil', 'Deze zuil staat tussen de ridders en draagt het hele bovenstuk.', 'Tussen de ridders is op de foto een donkere zuil te zien. De precieze vorm en de kleur zijn ingevuld.'],
  [/^trommel/, 'Voet van de middenzuil', 'Hiermee staat de zuil met de ridders op het voetstuk. De zuil staat niet in het midden, maar rechtsachter.', 'De plek is te zien op een plattegrond van de tentoonstelling en op twee foto’s.'],
  [/^schaal/, 'De brede schaal', 'Deze schaal lijkt op de schouders van de ridders te rusten. Erop staan de wapenschilden en de spuitende dierenkoppen.', kleur],
  [/^leeuw_/, 'Leeuwtje', 'Zulke leeuwtjes droegen de stang rond de toonbank. De krant noemde ze ‘oud-Hollandsche leeuwen’.', 'Er stonden er vier aan de voorkant en vier aan de linkerkant. Zo is het op de foto te zien.'],
  [/^zuil_/, 'Gedraaid zuiltje', 'Op elk zuiltje zit een leeuwtje dat de stang rond de toonbank draagt.', kleur],
  [/^stang/, 'De stang', 'Een stang langs de voorkant en de linkerkant, gedragen door de leeuwtjes. Hij hield bezoekers op een kleine afstand van de flessen.', 'De stang is op de foto te zien. Waarvoor hij diende, is een vermoeden.'],
  [/^deur_/, 'Deurtjes in het voetstuk', 'Achter deze twee panelen zit een ondiep kastje met flesjes. Klik op de deurtjes om ze open of dicht te doen.', 'De krant schreef in 1875 dat de kasten in het voetstuk als bergplaats dienden. Op de foto staan de panelen twee aan twee, maar scharnieren, knopjes of een slot zijn niet te zien. Dat juist deze panelen open konden, is dus ingevuld.'],
  [/^kastje_v1/, 'Het linkerkastje', 'Een ondiep kastje met twee planken. Hier staan dezelfde flesjes als links op de etagère: onderin tonvormige, bovenin vierkante met een grote kap.', kastje],
  [/^kastje_v2/, 'Het middelste kastje', 'Een ondiep kastje met twee planken. Hier staan dezelfde flesjes als midden voor op de toonbank: rechthoekige onderin en kegelvormige daarboven.', kastje],
  [/^kastje_v3/, 'Het rechterkastje', 'Een ondiep kastje met twee planken. Hier staan dezelfde flesjes als rechts op de etagère: slanke, lichte flesjes met groene en rode etiketten.', kastje],
  [/^wand_v/, 'Voorwand van het voetstuk', 'De voorkant van het grote voetstuk, met de naam van de fabriek erboven: Arnhemsche Eau de Cologne Fabriek. Tussen de zuiltjes zitten drie keer twee deurtjes.', kleur + ' Dat de panelen open konden, is ingevuld.'],
  [/^wand_l/, 'Paneel van het voetstuk', 'De linkerkant van het grote voetstuk, met de naam van de fabriek erboven: Arnhemsche Eau de Cologne Fabriek.', kleur + ' Of de panelen hier ook open konden, is niet bekend. In dit model zitten ze vast.'],
  [/^wand_/, 'Vlakke wand van het voetstuk', 'De achterste twee kanten van het voetstuk zijn in dit model vlak gelaten.', rechts],
  [/^hoekstijl/, 'Hoek van het voetstuk', 'Een stijl die twee wanden met elkaar verbindt.', kleur],
  [/^toevoer/, 'De toevoer naar de spuitmonden', 'Door deze buisjes loopt het reukwater van het reservoir naar de drie spuitende dierenkoppen. Een pomp is niet nodig, want het reservoir staat hoger.', 'Dat er zoiets in de fontein zat, is waarschijnlijk: volgens de krant werd het gebruikte reukwater in het voetstuk opgevangen. Hoe het eruitzag, staat in geen enkele bron. Dit is een reconstructie.'],
  [/^vuldop/, 'De vuldop', 'Hier ging het reukwater erin. Als de voorraad op was, moest iemand het reservoir weer vullen.', 'Dit is een reconstructie. In geen enkele bron staat hoe het reservoir werd gevuld.'],
  [/^afvoer/, 'De afvoer van de opvangkom', 'Uit elke opvangkom loopt het gebruikte reukwater door een buis naar beneden. Vanaf daar loopt het schuin naar het vat in het voetstuk.', 'Dat er zoiets in de fontein zat, is waarschijnlijk: volgens de krant werd het gebruikte reukwater in het voetstuk opgevangen. Hoe het eruitzag, staat in geen enkele bron. Dit is een reconstructie.'],
  [/^opvangvat/, 'Het opvangvat', 'In dit zinken vat in het voetstuk komt al het gebruikte reukwater samen. Met een emmer kon het weer naar boven.', 'Dat er zoiets in de fontein zat, is waarschijnlijk: volgens de krant werd het gebruikte reukwater in het voetstuk opgevangen. Hoe het eruitzag, staat in geen enkele bron. Dit is een reconstructie.'],
  [/^aftapkraan/, 'Het kraantje', 'Met dit kraantje kon het vat worden leeggetapt, om het reservoir bovenin opnieuw te vullen.', 'Dat er zoiets in de fontein zat, is waarschijnlijk: volgens de krant werd het gebruikte reukwater in het voetstuk opgevangen. Hoe het eruitzag, staat in geen enkele bron. Dit is een reconstructie.'],
  [/^kern/, 'De binnenkant van het voetstuk', 'In het echte voetstuk werd het gebruikte reukwater opgevangen en was er bergruimte in kasten.', 'Hoe het er vanbinnen uitzag, is niet bekend. Dit blok geeft het model stevigheid.'],
  [/^platform/, 'De voetplaat', 'De plaat waar alles op staat. In het echt was die ongeveer 3,5 meter breed, in dit model 27 centimeter.', 'De breedte is gemeten op een plattegrond van de tentoonstelling.'],
  [/^koppel/, 'Verbindingsstukjes', 'Hiermee worden de vier delen van de voetplaat aan elkaar geklikt.', 'Deze stukjes horen bij het printmodel en zaten niet in de echte fontein.'],
  [/^nop/, 'Klikverbindingen', 'Met deze nopjes moeten de onderdelen in elkaar passen.', 'Ze horen bij het printmodel en zaten niet in de echte fontein.'],
  [/^dame/, 'De vrouw in het wit', 'Cuypers tekende deze vrouw zelf naast zijn ontwerp, om te laten zien hoe groot de fontein was. Hier is ze 1,60 meter lang. De andere bezoekers in de zaal zijn bedacht.', 'De jurk, de houding, de krullen en de doek volgen zijn tekening. Haar gezicht, haar lengte en de kleur van huid, haar en ogen zijn ingevuld.'],
];

// ---------- bronbeelden
const FOTO = 'bronnen/foto-koninklijke-verzamelingen.jpg', ONTWERP = 'bronnen/ontwerp-cuypers.jpg', PLAN = 'bronnen/plattegrond-1876.jpg';
// uitsneden die met de hand zijn gekozen, zie scripts/website/maak_bronuitsneden.py
const EXTRA = [
  [/^wapen_nl/, ['ontwerp-wapen', 'Ontwerp van Cuypers', ONTWERP]],
  [/^wapen_keulen/, ['stereo-schild', 'Tweede schild op de stereofoto uit 1876', 'bronnen/philadelphia-1876.jpg'], ['wapen-keulen', 'Voorbeeld: hedendaags wapen van Keulen']],
  [/^wapenkern/, ['foto-wapen_nl', 'Op de foto zit dit deel achter de wapens', FOTO]],
  [/^blad_ar/, ['foto-blad_vr', 'Niet zichtbaar op de foto. De flessen rechtsvoor waren het voorbeeld', FOTO]],
  [/^wapen_vs/, ['wapen-vs', 'Voorbeeld: hedendaags wapen van de Verenigde Staten']],
  [/^kastje_v1/, ['foto-ring_b_onder_vl', 'De flesjes linksvoor op de foto waren het voorbeeld', FOTO]],
  [/^kastje_v2/, ['foto-blad_vl', 'De flesjes op de toonbank waren het voorbeeld', FOTO]],
  [/^kastje_v3/, ['foto-ring_a_onder_vr', 'De flesjes rechtsvoor op de foto waren het voorbeeld', FOTO]],
  [/^ring|^etage/, ['ontwerp-etage', 'Ontwerp van Cuypers', ONTWERP]],
  [/^blad/, ['ontwerp-flessen', 'Ontwerp van Cuypers', ONTWERP]],
  [/^kom/, ['ontwerp-kom', 'Ontwerp van Cuypers', ONTWERP]],
  [/^(reservoir|deksel)/, ['ontwerp-reservoir', 'Ontwerp van Cuypers', ONTWERP]],
  [/^leeuwenkop/, ['ontwerp-leeuwenkop', 'Ontwerp van Cuypers', ONTWERP]],
  [/^drakenkop/, ['ontwerp-drakenkop', 'Ontwerp van Cuypers', ONTWERP]],
  [/^maagd/, ['ontwerp-maagd', 'Ontwerp van Cuypers', 'bronnen/ontwerp-maagd.jpg']],
  [/^ridder_/, ['ontwerp-ridder', 'Ontwerp van Cuypers', ONTWERP]],
  [/^schaal/, ['ontwerp-schaal', 'Ontwerp van Cuypers', ONTWERP]],
  [/^(leeuw_|stang)/, ['ontwerp-leeuw', 'Ontwerp van Cuypers', ONTWERP]],
  [/^zuil_/, ['ontwerp-zuil', 'Ontwerp van Cuypers', ONTWERP]],
  [/^(wand_[vl]|deur_)/, ['ontwerp-paneel', 'Ontwerp van Cuypers', ONTWERP]],
  [/^(wand_[ra]|hoekstijl_ar|platform|trommel)/, ['plan-fontein', 'De fontein op de plattegrond uit 1876', PLAN]],
  [/^dame/, ['ontwerp-dame', 'Ontwerp van Cuypers', ONTWERP]],
];
const SCHERP = [FOTO, ONTWERP].map(f => 'site/beelden/' + f); // hiervan is een grotere versie om op in te zoomen
const HERKOMST = {
  [FOTO]: 'Foto van de hele fontein, 1875 of 1876. Koninklijke Verzamelingen, fotograaf onbekend.',
  [ONTWERP]: 'Gekleurde ontwerptekening van P.J.H. Cuypers. De uitgevoerde fontein week op punten af.',
  [PLAN]: 'Plattegrond van de Nederlandse afdeling in Philadelphia. De fontein is nummer 120.',
  'bronnen/philadelphia-1876.jpg': 'Stereofoto van de Nederlandse afdeling in Philadelphia, 1876. De fontein staat linksachter.',
  'bronnen/ontwerp-maagd.jpg': 'Detail van de gekleurde ontwerptekening van P.J.H. Cuypers.',
};
function beelden(groep) {
  const uit = [], soort = groep.replace(/_(?:[a-z]{2}|[vlra]?\d)$/, ''), pad = n => `site/beelden/delen/${n}.jpg`;
  if (FOTO_DEEL.includes(groep)) uit.push({ src: pad('foto-' + groep), bij: 'Dit onderdeel op de foto uit 1875 of 1876', naar: 'site/beelden/' + FOTO });
  else if (/^deur_v/.test(groep)) uit.push({ src: pad('foto-wand_' + groep.slice(5)), bij: 'Deze twee panelen op de foto uit 1875 of 1876', naar: 'site/beelden/' + FOTO });
  else if (!/^(wand|kastje|hoekstijl_ar|platform|wapen|kern|blad_ar|koppel|nop|dame|toevoer|vuldop|afvoer|opvangvat|aftapkraan)/.test(groep)) { const g = FOTO_DEEL.find(f => f.startsWith(soort + '_')); if (g) uit.push({ src: pad('foto-' + g), bij: 'Niet zichtbaar op de foto. Dit is een soortgelijk onderdeel', naar: 'site/beelden/' + FOTO }) }
  for (const [n, bij, naar] of (EXTRA.find(e => e[0].test(groep)) || []).slice(1)) uit.push({ src: pad(n), bij, naar: naar && 'site/beelden/' + naar });
  // voor de vergroting: de hele bron, waar die uit komt en waar de uitsnede zit
  return uit.map(b => ({ ...b, groot: b.naar || b.src, scherp: SCHERP.includes(b.naar) ? b.naar.replace('bronnen/', 'bronnen/groot/') : undefined, herkomst: HERKOMST[b.naar?.replace('site/beelden/', '')] || 'Moderne tekening, gebruikt als voorbeeld voor de vorm en de kleuren.', vak: PLEK_IN_BRON[b.src.match(/([^/]+)\.jpg$/)[1]] }));
}

export function uitleg(groep) {
  const [, titel, tekst, bron] = TEKST.find(t => t[0].test(groep)) || [0, 'Onderdeel', 'Een onderdeel van de fontein.', ''];
  const p = groep.match(/_(vl|vr|al|ar)$/), w = groep.match(/^(?:wand|deur|kastje)_([vlra])\d$/);
  return { groep, titel, tekst: tekst.replace(/\u00ad/g, ''), bron, opFoto: FOTO_DEEL.includes(groep), beelden: beelden(groep), plek: p ? PLEK[p[1]] : w ? ZIJDE[w[1]] : '' };
}
