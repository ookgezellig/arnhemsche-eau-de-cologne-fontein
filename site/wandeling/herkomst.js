// Waar een beeld vandaan komt: een link naar de instelling, en een link naar Wikimedia Commons als precies hetzelfde bestand daar staat.
// Nagekeken op 26 december 2026: de bestanden in bronnen/ zijn byte voor byte vergeleken met Commons. Bij een uitsnede wijst de link naar het hele beeld.
// INSTELLING: bij een bestand op Commons de instelling die het origineel heeft. BRON: bij een eigen bestand de instelling en het adres op Commons.
const INSTELLING = {
 "Advertentie_van_de_Konininklijke_Arnhemsche_Eau_de_Cologne-fabriek_in_het_Nieuw_Arnhemsch_adresboek_van_1889.jpg": [
  "Gelders Archief",
  "https://www.geldersarchief.nl/bronnen/archieven?mivast=37&mizig=342&miadt=37&miaet=14&micode=1611&minr=45214746&miview=ocr"
 ],
 "Amsterdam,_interieur_Paleis_voor_Volksvlijt_met_planten,_RP-F-F14305.jpg": [
  "Rijksmuseum",
  "https://hdl.handle.net/10934/RM0001.COLLECT.265147"
 ],
 "Coat_MET_C.I.38.23.49_F.jpg": [
  "The Metropolitan Museum of Art",
  "https://www.metmuseum.org/art/collection/search/91968"
 ],
 "De_Gracieuse,_Geïllustreerde_Aglaja,_1876_Modèles_de_la_Maison_(..),_RP-P-OB-103.070.jpg": [
  "Rijksmuseum",
  "https://hdl.handle.net/10934/RM0001.collect.505605"
 ],
 "Emrik_en_Binger_(1830-1916),_Afb_010097004467.jpg": [
  "Stadsarchief Amsterdam",
  "https://archief.amsterdam/beeldbank/?mode=gallery&view=horizontal&q=010097004467"
 ],
 "F._L._Hughes_Children's_Carriages_-_DPLA_-_a3375760e607df8f8dd84f124ab75d6e_(page_1).jpg": [
  "National Archives, Verenigde Staten",
  "https://catalog.archives.gov/id/260953519"
 ],
 "Frederiksplein_-_Paleis_voor_Volksvlijt_(interieur)-001.jpg": [
  "Stadsarchief Amsterdam",
  "https://archief.amsterdam/beeldbank/?mode=gallery&view=horizontal&q=010007000766"
 ],
 "Frühjahrsmoden,_1877,_Nr._334,_RP-P-2009-2870.jpg": [
  "Rijksmuseum",
  "https://hdl.handle.net/10934/RM0001.COLLECT.492309"
 ],
 "Gezicht_op_het_interieur_van_het_Paleis_voor_Volksvlijt_in_Amsterdam,_RP-F-F11674.jpg": [
  "Rijksmuseum",
  "https://hdl.handle.net/10934/RM0001.COLLECT.274301"
 ],
 "Il_monitore_della_Moda,_30_Ottobre_1876,_No._1364_E_Giornale_illustrato_per,_RP-P-2009-2858.jpg": [
  "Rijksmuseum",
  "https://hdl.handle.net/10934/RM0001.COLLECT.492286"
 ],
 "Interieur_Paleis_voor_Volksvlijt_Het_paleis_voor_Volksvlijt_inwendig_(titel_op_object),_RP-F-F01712-B.jpg": [
  "Rijksmuseum",
  "https://hdl.handle.net/10934/RM0001.COLLECT.252963"
 ],
 "Journal_des_Chapeliers,_janvier_1876_Chapellerie_de_la_Mon,_RP-P-2009-3652.jpg": [
  "Rijksmuseum",
  "https://hdl.handle.net/10934/RM0001.COLLECT.490920"
 ],
 "La_Mode_Illustrée,_1876,_No._13_Toilettes_de_Mme_Fladry,_RP-P-2009-3640.jpg": [
  "Rijksmuseum",
  "https://hdl.handle.net/10934/RM0001.COLLECT.490901"
 ],
 "La_Mode_Illustrée,_1876,_No._24_Costumes_d'Enfants,_RP-P-2009-3641.jpg": [
  "Rijksmuseum",
  "https://hdl.handle.net/10934/RM0001.COLLECT.490902"
 ],
 "La_Mode_Illustrée,_1876,_No._31_Toilettes_de_Mme_Breant-Castel,_RP-P-2009-3642.jpg": [
  "Rijksmuseum",
  "https://hdl.handle.net/10934/RM0001.COLLECT.490904"
 ],
 "La_Mode_Illustrée,_1876,_No._50_Costumes_d'Enfants,_RP-P-2009-3643.jpg": [
  "Rijksmuseum",
  "https://hdl.handle.net/10934/RM0001.COLLECT.490905"
 ],
 "Tentoonstelling_van_Nederlandsche_Nijverheid_en_Kunst_in_het_Paleis_voor_Volksvlijt_te_Amsterdam_1866,_RP-P-OB-89.214.jpg": [
  "Rijksmuseum",
  "https://hdl.handle.net/10934/RM0001.COLLECT.565455"
 ],
 "Vermelding_van_N.L.J_van_den_Bergh_als_fabrikant_van_eau_de_cologne,_Nieuw_Arnhemsch_adresboek,_1887.jpg": [
  "Gelders Archief",
  "https://www.geldersarchief.nl/bronnen/archieven?mivast=37&mizig=342&miadt=37&miaet=14&micode=1611&minr=45214152&miview=ocr"
 ],
 "Wegner_en_Mottu,_Afb_B00000029360.jpg": [
  "Stadsarchief Amsterdam",
  "https://archief.amsterdam/beeldbank/?mode=gallery&view=horizontal&q=B00000029360"
 ],
 "Wegner_en_Mottu,_Afb_OSIM00001002262.jpg": [
  "Stadsarchief Amsterdam",
  "https://archief.amsterdam/beeldbank/?mode=gallery&view=horizontal&q=OSIM00001002262"
 ],
 "Wegner_en_Mottu,_Afb_OSIM00001002263.jpg": [
  "Stadsarchief Amsterdam",
  "https://archief.amsterdam/beeldbank/?mode=gallery&view=horizontal&q=OSIM00001002263"
 ],
 "Wegner_en_Mottu,_Afb_OSIM00001002264.jpg": [
  "Stadsarchief Amsterdam",
  "https://archief.amsterdam/beeldbank/?mode=gallery&view=horizontal&q=OSIM00001002264"
 ],
 "Willem_Hekking,_Afb_010097011826.jpg": [
  "Stadsarchief Amsterdam",
  "https://archief.amsterdam/beeldbank/?mode=gallery&view=horizontal&q=010097011826"
 ],
 "Willem_Hekking,_Afb_KOG-AA-2-24-503.jpg": [
  "Stadsarchief Amsterdam",
  "https://archief.amsterdam/beeldbank/?mode=gallery&view=horizontal&q=KOG-AA-2-24-503"
 ],
 "Willem_Hekking,_Afb_KOG-AA-2-24-507.jpg": [
  "Stadsarchief Amsterdam",
  "https://archief.amsterdam/beeldbank/?mode=gallery&view=horizontal&q=KOG-AA-2-24-507"
 ]
};
const BRON = {
 "plattegrond-1876.jpg": [
  ["University of Pennsylvania Libraries, beeld 106", "https://colenda.library.upenn.edu/catalog/81431-p3tq5s08z"], null,
  ["het hele blad groot", "https://iiif-images.library.upenn.edu/iiif/3/9bc426ac-e961-4fcb-a79e-07414bb503a1/full/5000,/0/default.jpg"],
  ["het boek op Internet Archive", "https://archive.org/details/verslagaanzijne00baumgoog"]
 ],
 "plattegrond-1876.webp": [
  ["University of Pennsylvania Libraries, beeld 106", "https://colenda.library.upenn.edu/catalog/81431-p3tq5s08z"], null,
  ["het hele blad groot", "https://iiif-images.library.upenn.edu/iiif/3/9bc426ac-e961-4fcb-a79e-07414bb503a1/full/5000,/0/default.jpg"],
  ["het boek op Internet Archive", "https://archive.org/details/verslagaanzijne00baumgoog"]
 ],
 "1877-verslag-bekroning.webp": [
  ["University of Pennsylvania Libraries, beeld 113", "https://colenda.library.upenn.edu/catalog/81431-p3tq5s08z"], null,
  ["dezelfde bladzijde op Internet Archive", "https://archive.org/details/verslagaanzijne00baumgoog/page/n121/mode/1up"]
 ],
 "foto-koninklijke-verzamelingen.jpg": [
  [
   "Koninklijke Verzamelingen, FO-0000534",
   "https://www.koninklijkeverzamelingen.nl/collectie/reukwaterfontein-voor-de-wereldtening-43125"
  ],
  "https://commons.wikimedia.org/wiki/File:Etalage_der_Arnhemsche_Eau_de_Colognefabriek_te_Arnhem,_bestemd_voor_de_Wereldtentoonstelling_te_Philadelphia_in_1876.jpg"
 ],
 "ontwerp-cuypers.jpg": [
  [
   "Het Nieuwe Instituut, CUBA t103",
   "https://zoeken.nieuweinstituut.nl/nl/archieven/file/110379801"
  ],
  "https://commons.wikimedia.org/wiki/File:Design_drawing_of_the_Arnhem_perfume_fountain_for_the_Centennial_Exposition_in_1876.jpg"
 ],
 "ontwerp-maagd.jpg": [
  [
   "Het Nieuwe Instituut, CUBA t103",
   "https://zoeken.nieuweinstituut.nl/nl/archieven/file/110379801"
  ],
  null
 ],
 "ontwerp-kast.jpg": [
  [
   "Het Nieuwe Instituut, CUBA t103",
   "https://zoeken.nieuweinstituut.nl/nl/archieven/file/110379801"
  ],
  null
 ],
 "lijntekening.jpg": [
  [
   "Het Nieuwe Instituut, CUBA d103",
   "https://zoeken.nieuweinstituut.nl/nl/archieven/details/CUBA/path/2.1.4.3"
  ],
  null
 ],
 "philadelphia-1876.jpg": [
  [
   "Free Library of Philadelphia",
   "https://libwww.freelibrary.org/digital/item/c062283"
  ],
  null
 ],
 "arnhem-1879.jpg": [
  [
   "Gelders Archief, 1583-15296",
   "https://www.geldersarchief.nl/bronnen/archieven?mivast=37&mizig=84&miadt=37&miaet=14&micode=1583&minr=36420825&miview=ldt"
  ],
  "https://commons.wikimedia.org/wiki/File:Arnhemsche_Eau_de_Colognefontein_in_Arnhem_in_1879.jpg"
 ],
 "1878-02-04-arnhemsche-courant.jpg": [
  null,
  "https://commons.wikimedia.org/wiki/File:Aankondiging_bezichtiging_reukwaterfontein_van_Cuypers_in_het_Nutsgebouw_in_Arnhem,_Arnhemsche_courant_04-02-1878.jpg"
 ]
};
const bestand = u => { try { return decodeURIComponent(u.split('/wiki/File:')[1]) } catch { return '' } };
// alle links bij een beeld, als [naam, adres]
export function bronlinks({ src = '', url, bij, herkomst = '' }) {
  const n = src.split('/').pop(), b = BRON[n] || (/\/foto-(?!koninkl)/.test(src) && !/paleis|mode/.test(src) ? BRON['foto-koninklijke-verzamelingen.jpg'] : /\/ontwerp-/.test(src) ? BRON['ontwerp-cuypers.jpg'] : null), uit = [], commons = url?.includes('commons.wikimedia.org/wiki/File:') ? url : b?.[1];
  if (b?.[0]) uit.push(b[0]); else if (commons && INSTELLING[bestand(commons)]) uit.push(INSTELLING[bestand(commons)]); else if (url && url !== commons) uit.push([bij || 'De bron', url]);
  if (commons) uit.push(['Wikimedia Commons', commons]); if (b) uit.push(...b.slice(2)); return uit; // vanaf de derde plek: meer plekken waar hetzelfde stuk staat
}
// dezelfde links als elementen, met komma's ertussen
export function bronregel(b, voor = 'Bekijk de bron: ') {
  const l = bronlinks(b), s = document.createElement('span'); s.className = 'bronlinks'; if (!l.length) return s; s.append(voor);
  l.forEach(([n, u], i) => { const a = document.createElement('a'); a.href = u; a.target = '_blank'; a.rel = 'noopener'; a.textContent = n; s.append(!i ? '' : i === l.length - 1 ? ' en ' : ', ', a) }); return s;
}
// waar je op de pagina moet kijken, of wat voor stuk het is
export const plekregel = b => !b.plek ? b.herkomst || '' : /^(op Wikimedia|losse )/.test(b.plek) ? b.plek[0].toUpperCase() + b.plek.slice(1) + '.' : `Kijk op die pagina ${b.plek}.`;
