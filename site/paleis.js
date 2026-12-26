// Het ijzerwerk van de zaal, naar foto's en tekeningen van het Paleis voor Volksvlijt (1864-1882): zuilen, galerij, opengewerkte bogen,
// glazen tongewelf, waaierramen, de open doorgang en de vlaggen. Bronnen en keuzes staan in BRONNEN.md, De zaal in het 3D-model.
import { VLAGGEN } from './vlaggen.js';
import { plekje } from './smeedwerk.js';
// Maten in meters, y omhoog. De muur rechts bij het gordijn staat op de foto van de fontein en komt uit zaal.js; daar blijft dit van af.
export const DOORGANG = { z: 12.3, b: 2.1, h: 3.35 }; // midden, breedte en hoogte tot waar de boog begint; de top ligt een halve breedte hoger
export const BRON_TOT = 2.98; // tot deze z loopt rechts de gestukte kroonlijst van de foto; daar voorbij begint de galerij
// De trap in de hoek linksachter begint recht op de eindmuur af en draait dan in één vloeiende bocht naar rechts, omhoog naar de galerij. Zo staat hij op de foto van Wegner en Mottu.
// cx en cz: het midden van de bocht; r: de binnenkant; br: de breedte; aan en uit: het rechte begin en eind; xe: waar hij op de galerij uitkomt; zuil: de zuil ernaast; dak: tot waar de galerij boven de trap open is
export const TRAP = (() => { const cx = -12.95, cz = 11.42, r = 1.66, br = .88, aan = .6, uit = .25, bocht = (r + br / 2) * Math.PI / 2; return { cx, cz, r, br, aan, uit, bocht, lang: aan + bocht + uit, x0: cx + r, x1: cx + r + br, z0: cz - aan, xe: cx - uit, zuil: -10.05, dak: -11.15, zb: 12.9 } })();
// Achter het gordijn staat dezelfde trap nog eens, in spiegelbeeld. Dat is een toevoeging: geen bron laat daar een trap zien.
export const SPIEGEL = z => 1.9 - z; // 1.9: z van de voorste en de achterste muur bij elkaar
// een punt op de trap: s in de looprichting, y omhoog, d van de binnenkant naar buiten
const opTrap = (s, y, d) => { const q = TRAP; if (s <= q.aan) return [q.x0 + d, y, q.z0 + s]; const a = (s - q.aan) / q.bocht * AS / 2; return a < AS / 2 ? [q.cx + (q.r + d) * Math.cos(a), y, q.cz + (q.r + d) * Math.sin(a)] : [q.cx - (s - q.aan - q.bocht), y, q.cz + q.r + d] };
// waar je op een tree staat, en de hoek waarmee je naar beneden kijkt
export const trapTree = (k, d) => { const g = TRAP.lang / 26, [x, , z] = opTrap((k + .5) * g, 0, d), [a, , b] = opTrap((k - .5) * g, 0, d); return [x, DEK / 27 * (k + 1), z, Math.atan2(a - x, b - z)] };
// hoogte van de trap op een plek, of null als hij daar niet is
export function trapHoogte(x, z) { if (z < .95) z = SPIEGEL(z); const q = TRAP, dx = x - q.cx, dz = z - q.cz; let s, d; if (dz < 0) { s = q.aan + dz; d = dx - q.r } else if (dx < 0) { s = q.aan + q.bocht - dx; d = dz - q.r } else { s = q.aan + Math.atan2(dz, dx) / (AS / 2) * q.bocht; d = Math.hypot(dx, dz) - q.r } return s < 0 || s > q.lang || d < 0 || d > q.br ? null : DEK * s / q.lang }
// hoogtes: vloer van de galerij, bovenkant van de bovenste zuilen, lijst boven de bogen, en de lijst waar het glazen gewelf op rust. Ertussen zit de bovenste verdieping met ramen.
const DEK = 5.62, LIJN = 1.5, KAP = 8.9, AS = Math.PI; export const PLAAT = 10.9, NOKVOET = 13.55;

// Het gewelf: een cirkelboog, met bovenin een flauwe punt. NOK: de halve hoek waarover het dak recht naar de nok loopt.
const NOK = .4, straalVan = K => Math.hypot(K.x1 - 1.68 - (K.x0 + K.x1) / 2, 1.65);
export const nokmaat = K => { const R = straalVan(K); return { half: R * Math.sin(NOK), laag: R * Math.cos(NOK), boog: x => Math.sqrt(R * R - x * x), schuin: x => R / Math.cos(NOK) - x * Math.tan(NOK) } };

// Waar de zuilen staan: [x, z, soort]. Ze staan tussen de lijsten met berichten in, zodat er geen voor een bericht staat.
export function zuilen(K, bladen) {
  // Kies uit de tussenruimtes zuilen op ten minste `min` meter van elkaar. In een leeg stuk muur komen er gelijk verdeelde zuilen bij.
  const vul = (gaten, bezet, a, b, min, ruim) => {
    const uit = [a]; for (const u of gaten.filter(u => u > a && u < b)) if (u - uit.at(-1) >= min && b - u >= 1.4) uit.push(u); uit.push(b);
    return uit.flatMap((u, i) => { if (!i) return [u]; const v = uit[i - 1], n = Math.round((u - v) / ruim), extra = []; for (let k = 1; k < n; k++) { const q = v + (u - v) * k / n; if (!bezet.some(([p, r]) => q > p - .35 && q < r + .35)) extra.push(q) } return [...extra, u] });
  };
  const gat = m => { const b = bladen.filter(b => b.muur === m).sort((a, c) => a.u - c.u); return b.slice(1).map((c, i) => (b[i].u + b[i].w + c.u) / 2) };
  const x0 = K.x0 + LIJN, x1 = K.x1 - LIJN, z0 = K.z0 + LIJN, z1 = K.z1 - LIJN;
  const bezet = (m, f) => bladen.filter(b => b.muur === m).map(b => [f(b.u), f(b.u + b.w)].sort((a, c) => a - c)), Z = u => K.z1 - u, X = u => K.x1 - u;
  const rechts = vul([...gat(0), DOORGANG.z - DOORGANG.b / 2 - .35], bezet(0, u => u), BRON_TOT, z1, 1.7, 3), links = vul(gat(2).map(Z).reverse(), bezet(2, Z), z0, z1, 1.7, 2.9), achter = vul([...gat(1).map(X).filter(x => x < TRAP.x0 - .4 || x > TRAP.zuil + .3), TRAP.zuil].sort((a, c) => a - c), bezet(1, X), x0, x1, 2.4, 3), voor = vul([TRAP.zuil], [], x0, x1, 2.4, 3);
  return { rechts: rechts.map(z => [x1, z]), links: links.map(z => [x0, z]), achter: achter.map(x => [x, z1]), voor: voor.map(x => [x, z0]) };
}

export function bouwPaleis({ vlak, vier, K, bladen }) {
  const rijen = zuilen(K, bladen), ijzer = [], ijzerN = [], donker = [], stuc = [], gat = [], glas = [], roede = [], hout = [], kant = [], kantUV = [], schaduw = [], nokken = [], nokUV = [], koof = [], koofN = [], X1 = K.x1, cx = (K.x0 + K.x1) / 2;
  const norm = a => { const l = Math.hypot(...a) || 1; return a.map(v => v / l) };
  // Een balk tussen twee punten: breedte langs de vloer dwars op de richting, hoogte omhoog
  const blok = (l, x0, x1, y0, y1, z0, z1) => { const p = (x, y, z) => [x, y, z]; l.push(...vier(p(x0, y0, z0), p(x1, y0, z0), p(x1, y1, z0), p(x0, y1, z0)), ...vier(p(x0, y0, z1), p(x1, y0, z1), p(x1, y1, z1), p(x0, y1, z1)), ...vier(p(x0, y0, z0), p(x0, y0, z1), p(x0, y1, z1), p(x0, y1, z0)), ...vier(p(x1, y0, z0), p(x1, y0, z1), p(x1, y1, z1), p(x1, y1, z0)), ...vier(p(x0, y1, z0), p(x1, y1, z0), p(x1, y1, z1), p(x0, y1, z1)), ...vier(p(x0, y0, z0), p(x1, y0, z0), p(x1, y0, z1), p(x0, y0, z1))) };
  // Ronde vormen krijgen doorlopende normalen
  const draai = (x, z, prof, n = 16) => { for (let i = 1; i < prof.length; i++) { const [r0, y0] = prof[i - 1], [r1, y1] = prof[i], h = Math.atan2(r0 - r1, y1 - y0), ny = Math.sin(h), nr = Math.cos(h); for (let k = 0; k < n; k++) { const a = k / n * 2 * AS, b = (k + 1) / n * 2 * AS, P = (r, y, q) => [x + r * Math.cos(q), y, z + r * Math.sin(q)], N = q => [nr * Math.cos(q), ny, nr * Math.sin(q)]; ijzer.push(...vier(P(r0, y0, a), P(r0, y0, b), P(r1, y1, b), P(r1, y1, a))); ijzerN.push([N(a), N(b), N(b)], [N(a), N(b), N(a)]) } } };
  const los = []; // hoekig ijzerwerk, met de normaal van het vlak

  // Alles gaat per kleur in een bak. giet maakt er vormen van; apart doet dat met wat f toevoegt, zodat het een eigen kenmerk krijgt (alleen in het fotobeeld, juist niet in het fotobeeld, of achter het gordijn).
  const bakken = { ijzer, ijzerN, los, donker, stuc, gat, glas, roede, hout, kant, kantUV, schaduw, nokken, nokUV, koof, koofN }, giet = (b, o = {}) => { const V = (l, ...r) => l.length && vlak(l, ...r); V(b.ijzer, '#dacfb8', 3, .55, { N: b.ijzerN, ...o }); V(b.los, '#d5c9b0', 3, .55, o); V(b.donker, '#b8a684', 3, .8, o); V(b.gat, '#5b4f3d', 3, .9, o); V(b.koof, '#e3d9c2', 3, .95, { N: b.koofN, ...o }); V(b.schaduw, '#7d6f58', 3, .95, o); V(b.kant, '#e6dbc4', 2.8, .55, { UV: b.kantUV, kant: true, ...o }); V(b.nokken, '#8b7d63', 2.8, .55, { UV: b.nokUV, kant: true, ...o }); V(b.stuc, '#e6dcc8', 3, .9, o); V(b.glas, '#e8ecec', 4, .85, o); V(b.roede, '#8d8672', 3, .6, o); V(b.hout, '#cbbb9b', 3, .8, o) };
  const apart = (o, f) => { const n = Object.entries(bakken).map(([k, l]) => [k, l.length]); f(); giet(Object.fromEntries(n.map(([k, m]) => [k, bakken[k].splice(m)])), o) };

  // ---------- zuil: bundel van vier ranke schachten op een voetstuk, met ringen en een bladkapiteel
  const KAPITEEL = (y, r, h) => [[r, y], [r * 1.35, y + h * .06], [r * 1.05, y + h * .12], [r * 1.12, y + h * .4], [r * 1.75, y + h * .55], [r * 1.25, y + h * .6], [r * 1.45, y + h * .8], [r * 2.05, y + h * .92], [r * 1.9, y + h]];
  const blad = (x, z, r, y, h, n = 8) => { for (let k = 0; k < n; k++) { const a = k / n * 2 * AS, P = (q, e, v) => [x + q * Math.cos(a + e), v, z + q * Math.sin(a + e)]; los.push([P(r * 1.1, -.3, y), P(r * 1.1, .3, y), P(r * 1.75, .22, y + h * .7)], [P(r * 1.1, -.3, y), P(r * 1.75, .22, y + h * .7), P(r * 1.75, -.22, y + h * .7)], [P(r * 1.75, -.22, y + h * .7), P(r * 1.75, .22, y + h * .7), P(r * 2.15, 0, y + h * .86)]) } };
  const schacht = (x, z, r, y0, y1, h = .3) => { draai(x, z, [[r * 1.7, y0], [r * 1.7, y0 + .04], [r * 1.25, y0 + .07], [r * 1.5, y0 + .11], [r * 1.05, y0 + .16], [r, y0 + .2], [r * .9, y1 - h], ...KAPITEEL(y1 - h, r * .9, h)]); blad(x, z, r * .9, y1 - h + .02, h * .55); blad(x, z, r * .95, y1 - h + h * .38, h * .5) };
  // rozet op de vier kanten van een voetstuk
  const roos = (x, z, d, y, r) => { for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const T = (s, h, e) => [x + a * (d + e) + b * s, h, z + b * (d + e) + a * s]; kring(T, 0, y, r, r * .2, 10, .006); for (let k = 0; k < 4; k++) kring(T, r * .42 * Math.cos(k * AS / 2 + AS / 4), y + r * .42 * Math.sin(k * AS / 2 + AS / 4), r * .36, r * .15, 7, .006) } };
  const zuil = (x, z, onder = 0) => {
    const s = .1, r = .046, w = .19; if (!onder) { blok(los, x - w, x + w, 0, .16, z - w, z + w); blok(los, x - .16, x + .16, .16, .62, z - .16, z + .16); blok(los, x - .18, x + .18, .62, .68, z - .18, z + .18); for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const d = .162, e = .1; donker.push(...vier(...[[-e, .24], [e, .24], [e, .55], [-e, .55]].map(([q, y]) => [x + a * d + b * q, y, z + b * d + a * q]))) } }
    for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { schacht(x + a * s, z + b * s, r, onder ? onder + .96 : .68, onder ? KAP : 4.72); }
    draai(x, z, [[.05, onder || .68], [.05, onder ? KAP - .3 : 4.4]], 8);
    if (!onder) { blok(los, x - .19, x + .19, 4.72, 4.79, z - .19, z + .19); roos(x, z, .165, .395, .1);
      for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) blok(los, x + a * .12 - .035, x + a * .12 + .035, 4.79, DEK - .12, z + b * .12 - .035, z + b * .12 + .035);
      for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) for (let k = -1; k < 4; k++) for (const g of [-1, 1]) { const y0 = 4.86 + k * .16, P = (q, y) => [x + a * .13 + b * q, y, z + b * .13 + a * q], c = y => Math.min(5.44, Math.max(4.82, y)), A = c(y0), B = c(y0 + .17); if (B > A) los.push(...vier(P(-.09 * g, A), P(-.09 * g, A + .02), P(.09 * g, B), P(.09 * g, B - .02))) }
    } else { blok(los, x - .2, x + .2, onder, onder + .1, z - .2, z + .2); blok(los, x - .175, x + .175, onder + .1, onder + .9, z - .175, z + .175); blok(los, x - .21, x + .21, onder + .9, onder + .96, z - .21, z + .21); for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) donker.push(...vier(...[[-.13, .22], [.13, .22], [.13, .8], [-.13, .8]].map(([q, y]) => [x + a * .177 + b * q, onder + y, z + b * .177 + a * q]))); roos(x, z, .183, onder + .51, .115);
      blok(los, x - .2, x + .2, KAP, KAP + .06, z - .2, z + .2); blok(los, x - .15, x + .15, KAP + .06, KAP + .3, z - .15, z + .15); blok(los, x - .19, x + .19, KAP + .3, KAP + .36, z - .19, z + .19) }
  };

  // ---------- een travee tussen twee zuilen. T(s, y, d): s langs de rij, d naar de muur toe
  const plat = (T, a, b, y0, y1, d0, d1, l = los) => { const P = (s, y, d) => T(s, y, d); l.push(...vier(P(a, y0, d0), P(b, y0, d0), P(b, y1, d0), P(a, y1, d0)), ...vier(P(a, y0, d1), P(b, y0, d1), P(b, y1, d1), P(a, y1, d1)), ...vier(P(a, y1, d0), P(b, y1, d0), P(b, y1, d1), P(a, y1, d1)), ...vier(P(a, y0, d0), P(b, y0, d0), P(b, y0, d1), P(a, y0, d1))) };
  const kist = (T, a, b, y0, y1, d0, d1, l = los) => { plat(T, a, b, y0, y1, d0, d1, l); for (const s of [a, b]) l.push(...vier(T(s, y0, d0), T(s, y0, d1), T(s, y1, d1), T(s, y1, d0))) }; // plat, met dichte uiteinden
  const staaf = (T, p, q, w, d0 = -.02, d1 = .02, l = los) => { const n = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1, u = -(q[1] - p[1]) / n * w, v = (q[0] - p[0]) / n * w, A = [p[0] + u, p[1] + v], B = [q[0] + u, q[1] + v], C = [q[0] - u, q[1] - v], D = [p[0] - u, p[1] - v]; for (const d of [d0, d1]) l.push(...vier(T(...A, d), T(...B, d), T(...C, d), T(...D, d))); l.push(...vier(T(...A, d0), T(...B, d0), T(...B, d1), T(...A, d1)), ...vier(T(...D, d0), T(...C, d0), T(...C, d1), T(...D, d1))) };
  const kring = (T, s, y, r, w, m = 14, d = .02, l = los) => { for (let i = 0; i < m; i++) { const a = i / m * 2 * AS, b = (i + 1) / m * 2 * AS, P = (q, h, e) => T(s + q * Math.cos(h), y + q * Math.sin(h), e); for (const e of [-d, d]) l.push(...vier(P(r - w, a, e), P(r - w, b, e), P(r, b, e), P(r, a, e))); l.push(...vier(P(r - w, a, -d), P(r - w, b, -d), P(r - w, b, d), P(r - w, a, d))) } };
  // rank: een krul met blaadjes, zoals het smeedwerk in de hoeken van de bogen
  const rank = (T, s, y, r, zin, van) => {
    const w = Math.max(.008, r * .13), m = r > .12 ? 16 : 11, Q = i => { const h = van + zin * i / m * 1.55 * AS * 2 / 1.55, q = r * (1 - .72 * i / m); return [s + q * Math.cos(h), y + q * Math.sin(h), h, q] };
    for (let i = 0; i < m; i++) { const a = Q(i), b = Q(i + 1); staaf(T, a, b, w * (1 - .45 * i / m), -.022, .022); if (i % 2) { const [x0, y0, h] = a, l = r * .34, P = (u, v) => T(x0 + u * Math.cos(h) - v * Math.sin(h), y0 + u * Math.sin(h) + v * Math.cos(h), -.024); los.push([P(-l * .75, -l * .1), P(-l * .2, l * .5 * zin), P(l * .15, 0)], [P(-l * .75, -l * .1), P(l * .15, 0), P(-l * .2, -l * .5)]) } }
    const e = Q(m); for (let k = 0; k < 5; k++) { const h = k / 5 * 2 * AS, l = r * .2; los.push([T(e[0], e[1], -.03), T(e[0] + l * Math.cos(h - .5), e[1] + l * Math.sin(h - .5), -.024), T(e[0] + l * Math.cos(h + .5), e[1] + l * Math.sin(h + .5), -.024)]) }
  };
  // kantwerk: een vlak met een stuk van het plaatje uit smeedwerk.js. p: vier hoekpunten, rechtsom vanaf linksonder; uv: twee hoeken in dat stuk
  const kantwerk = (naam, p, [u0, v0, u1, v1] = [0, 0, 1, 1]) => { (naam === 'nok' ? nokken : kant).push(...vier(...p)); (naam === 'nok' ? nokUV : kantUV).push(...vier(plekje(naam, u0, v0), plekje(naam, u1, v0), plekje(naam, u1, v1), plekje(naam, u0, v1))) };
  // een band langs een kromme: B(h, r) geeft het punt op hoek h en straal r; h0 tot h1 in n herhalingen
  const kantband = (naam, B, h0, h1, r0, r1, n, m = 2) => { for (let i = 0; i < n * m; i++) { const a = h0 + (h1 - h0) * i / n / m, b = h0 + (h1 - h0) * (i + 1) / n / m, u = i % m / m; kantwerk(naam, [B(a, r0), B(b, r0), B(b, r1), B(a, r1)], [u, 0, u + 1 / m, 1]) } };
  // opengewerkte boog: een geprofileerde rib, met ranken tot in de hoeken
  function boog(T, a, b, v, top, d = .06) {
    const R = (b - a) / 2, H = Math.min(R * 1.12, top - v - .06), M = 26, B = (h, u) => [(a + b) / 2 - (R - u) * Math.cos(h), v + (H - u) * Math.sin(h)];
    for (let i = 0; i < M; i++) { const h = i / M * AS, k = (i + 1) / M * AS; staaf(T, B(h, .035), B(k, .035), .035, -d, d); staaf(T, B(h, .012), B(k, .012), .012, -d - .025, d + .025); staaf(T, B(h, .085), B(k, .085), .01, -d - .015, d + .015) }
    for (const e of [-1, 1]) for (const [q, r] of [[a, R], [b, -R]]) kantwerk('hoek', [T(q, v, e * d * .5), T(q + r, v, e * d * .5), T(q + r, top, e * d * .5), T(q, top, e * d * .5)], [0, 0, 1, Math.min(1, (top - v) / (H + .02))]);
    if (top - v > H + .1) for (const e of [-1, 1]) plat(T, a, b, v + H, top, e * d * .6 - .005, e * d * .6 + .005); plat(T, a, b, top, top + .04, -d, d);
  }
  // het donkere vlak op de muur tussen een boog en het plafond; daar steken de krullen op de foto tegen af
  const muurboog = (T, a, b, v, top, d) => { const R = (b - a) / 2, H = Math.min(R * 1.12, top - v - .06), M = 26, m = (a + b) / 2; for (let i = 0; i < M; i++) { const p = i / M * AS, q = (i + 1) / M * AS, A = [m - R * Math.cos(p), v + H * Math.sin(p)], B = [m - R * Math.cos(q), v + H * Math.sin(q)]; schaduw.push(...vier(T(...A, d), T(...B, d), T(B[0], top, d), T(A[0], top, d))); staaf(T, A, B, .03, d - .04, d) } };
  // stijl boven een zuil: twee smalle posten met daartussen een ketting van ovalen
  const stijl = (T, s, b, y0, y1, d) => { kist(T, s - b, s + b, y0, y1, -d, d); for (const e of [-1, 1]) { plat(T, s + e * b * .82 - b * .18, s + e * b * .82 + b * .18, y0, y1, -d - .02, d + .02); plat(T, s + e * b - .008, s + e * b + .008, y0, y1, -d - .03, d + .03) } const w = b * .66, n = Math.round((y1 - y0 - .06) / (w * 1.85)), h = (y1 - y0 - .06) / n; for (let i = 0; i < n; i++) for (const e of [-d - .004, d + .004]) kantwerk('ketting', [T(s - w, y0 + .03 + h * i, e), T(s + w, y0 + .03 + h * i, e), T(s + w, y0 + .03 + h * (i + 1), e), T(s - w, y0 + .03 + h * (i + 1), e)]) };
  // balustrade met langwerpige lussen
  function hekje(T, a, b, y0, h) {
    const y1 = y0 + h; plat(T, a, b, y1, y1 + .055, -.06, .06); plat(T, a, b, y0 - .035, y0, -.045, .045); plat(T, a, b, y1 - .035, y1 - .015, -.03, .03);
    const m = Math.max(3, Math.round((b - a) / .17)), w = (b - a) / m, r = w * .36, lo = y0 + .05 + r, hi = y1 - .075 - r; for (let i = 0; i < m; i++) { const c = a + w * (i + .5); for (const g of [-1, 1]) staaf(T, [c + g * r, lo], [c + g * r, hi], .013, -.016, .016); for (let k = 0; k < 5; k++) for (const [y, o] of [[hi, 0], [lo, AS]]) { const p = o + k / 5 * AS, q = o + (k + 1) / 5 * AS; staaf(T, [c + r * Math.cos(p), y + r * Math.sin(p)], [c + r * Math.cos(q), y + r * Math.sin(q)], .013, -.016, .016) } kring(T, c + w / 2, (lo + hi) / 2, w * .15, .012, 6, .012); staaf(T, [c, y1 - .075], [c, y1 - .03], .012, -.012, .012); staaf(T, [c, y0], [c, y0 + .05], .012, -.012, .012) }
  }
  function travee(T, len, { boven = true, vloer = true, open = null } = {}) {
    const a = .15, b = len - .15;
    { // vakwerkligger onder de galerij, met een ronde schoor bij elke zuil
      plat(T, 0, len, 5.41, 5.47, -.06, .06); plat(T, 0, len, 5.1, 5.15, -.06, .06);
      // groepjes van twee of drie kruisen, met lange open vakken ertussen
      const groepen = len > 2.7 ? 2 : 1, br = .27, n = len > 1.9 ? groepen > 1 ? 2 : 3 : 2; for (let g = 0; g < groepen; g++) { const m = a + (b - a) * (g + .5) / groepen, s0 = m - n * br / 2; for (let i = 0; i < n; i++) { const p = s0 + i * br; staaf(T, [p, 5.15], [p + br, 5.41], .026, -.03, .03); staaf(T, [p, 5.41], [p + br, 5.15], .026, -.03, .03) } for (const [s, e] of [[s0, -1], [s0 + n * br, 1]]) { staaf(T, [s + e * .1, 5.15], [s, 5.28], .02, -.03, .03); staaf(T, [s + e * .1, 5.41], [s, 5.28], .02, -.03, .03) } }
      for (const [s, g] of [[a, 1], [b, -1]]) { staaf(T, [s + g * .02, 5.15], [s + g * .13, 5.28], .02, -.03, .03); staaf(T, [s + g * .02, 5.41], [s + g * .13, 5.28], .02, -.03, .03); const c = s + g * .17; kring(T, c, 4.94, .155, .03, 16, .03); for (let k = 0; k < 5; k++) { const h = k / 5 * 2 * AS; kring(T, c + .07 * Math.cos(h), 4.94 + .07 * Math.sin(h), .042, .014, 7, .015) } staaf(T, [s, 4.74], [s, 5.12], .022); for (let k = 0; k < 6; k++) { const q = h => [s + g * (.62 - .3 * Math.cos(h)), 4.8 + .3 * Math.sin(h)], h = k / 12 * AS; staaf(T, q(h), q(h + AS / 12), .02, -.035, .035) } }
      if (vloer) for (const [p, q, e] of open ? [[0, open[0], LIJN], [open[0], open[1], open[2]], [open[1], len, LIJN]] : [[0, len, LIJN]]) if (q - p > .01) { kist(T, p, q, 5.47, DEK - .06, -.12, e, hout); plat(T, p, q, DEK - .045, DEK - .005, .1, e, hout) } plat(T, 0, len, 5.47, DEK, -.2, -.12); plat(T, 0, len, DEK - .04, DEK, -.24, .1); // vloer van de galerij met lijst
    }
    if (boven) {
      hekje(T, a + .05, b - .05, DEK + .1, .78);
      const v = KAP + .36; stijl(T, .1, .085, v, PLAAT - .12, .07); stijl(T, len - .1, .085, v, PLAAT - .12, .07); boog(T, .19, len - .19, v, PLAAT - .16);
    }
    if (boven) for (let s = .2; s < len - .1; s += .4) for (const [u, w] of [[.055, .018], [.018, .055]]) plat(T, s - u, s + u, PLAAT - .06 - w, PLAAT - .06 + w, -.085, -.07);
    if (!boven) return;
    // lijst boven de bogen; daarop staat de bovenste verdieping
    plat(T, 0, len, PLAAT - .12, PLAAT, -.07, .07); plat(T, 0, len, PLAAT, PLAAT + .14, -.12, .12); plat(T, 0, len, PLAAT + .14, PLAAT + .2, -.2, .16); plat(T, 0, len, PLAAT + .2, PLAAT + .27, -.24, .2);
    for (let s = .06; s < len; s += .14) plat(T, s - .035, s + .035, PLAAT + .06, PLAAT + .13, -.17, -.12);
    bovenste(T, len);
  }
  // ---------- de bovenste verdieping: een balustrade op de lijst, daarachter boogramen in groepjes van drie, en de lijst waar het glazen gewelf op rust
  function bovenste(T, len) {
    const y0 = PLAAT + .27, D = .46, top = NOKVOET; plat(T, 0, len, y0 - .04, y0, -.2, D, stuc);
    for (const s of [0, len - .17]) { kist(T, s, s + .17, y0, y0 + .78, -.13, .13); donker.push(...vier(T(s + .03, y0 + .15, -.134), T(s + .14, y0 + .15, -.134), T(s + .14, y0 + .66, -.134), T(s + .03, y0 + .66, -.134))); kring(T, s + .085, y0 + .4, .05, .014, 8, .145); } hekje(T, .17, len - .17, y0 + .06, .62);
    stuc.push(...vier(T(0, y0, D), T(len, y0, D), T(len, top, D), T(0, top, D)));
    const n = len > 2 ? 3 : 2, vak = (len - .5) / n, w = Math.min(.42, vak / 2 - .07), hoog = top - .32 - w; for (let i = 0; i < n; i++) raam((s, y, d) => T(.25 + vak * (i + .5) + s, y, D - .02 - d), w, y0 + .3, hoog, 5);
    { // voor de ramen een wijde boog van twee ribben met een band van ranken ertussen, zoals rond de koepel van het Paleis
      const a = .16, b = len - .16, v = y0 + .72, R0 = (b - a) / 2, H0 = top - .17 - v, F = (h, u) => [(a + b) / 2 - (R0 - u) * Math.cos(h), v + (H0 - u) * Math.sin(h)], M = 28, d = .1; for (let i = 0; i < M; i++) { const h = i / M * AS, k = (i + 1) / M * AS; for (const u of [.022, .215]) staaf(T, F(h, u), F(k, u), .022, d - .05, d + .05) }
      for (const e of [-.02, .02]) kantband('rank', (h, u) => T(...F(h, u), d + e), 0, AS, .2, .04, Math.round((R0 + H0) * 1.57 / .19)); for (const s of [.08, len - .08]) { kist(T, s - .08, s + .08, y0 + .7, top - .1, d - .06, d + .06); kist(T, s - .045, s + .045, y0 + .8, top - .2, d - .08, d - .06) } for (const s of [a, b]) for (let k = 1; k < 4; k++) { const x = s + (s < len / 2 ? 1 : -1) * k * .1, u = (x - (a + b) / 2) / R0; staaf(T, [x, v + H0 * Math.sqrt(Math.max(0, 1 - u * u))], [x, top - .12], .009, d - .012, d + .012) } }
    for (let i = 1; i < n; i++) plat(T, .25 + vak * i - .03, .25 + vak * i + .03, y0, hoog, D - .07, D);
    plat(T, 0, len, top - .14, top - .06, .1, D); plat(T, 0, len, top - .06, top + .02, -.1, D); plat(T, 0, len, top + .02, top + .1, -.24, D); for (let s = .07; s < len; s += .16) plat(T, s - .04, s + .04, top - .055, top + .015, -.16, -.1);
  }
  // ---------- de rijen: rechts, links, achter (bij z1) en voor (bij z0, achter het gordijn)
  const RIJ = { rechts: [(s, y, d) => [X1 - LIJN + d, y, s], 1], links: [(s, y, d) => [K.x0 + LIJN - d, y, s], 1], achter: [(s, y, d) => [s, y, K.z1 - LIJN + d], 0], voor: [(s, y, d) => [s, y, K.z0 + LIJN - d], 0] }, gehad = new Set();
  for (const [naam, [T, as]] of Object.entries(RIJ)) {
    const l = rijen[naam]; for (const [x, z] of l) { const k = x.toFixed(2) + z.toFixed(2); if (!gehad.has(k)) { gehad.add(k); zuil(x, z); zuil(x, z, DEK + .02) } }
    for (let i = 1; i < l.length; i++) { const s0 = l[i - 1][as], s1 = l[i][as]; travee((s, y, d) => T(s0 + s, y, d), s1 - s0, !as && s1 > TRAP.xe + .1 && s0 < TRAP.x0 ? { open: [Math.max(0, TRAP.xe - s0), TRAP.dak - s0, LIJN - (K.z1 - TRAP.zb)] } : {}) }
    // de galerij loopt door tot in de hoeken; boven de galerij een vlak plafond
    const [s0, s1] = [l[0][as], l.at(-1)[as]], [a, b] = naam === 'rechts' ? [BRON_TOT, K.z1] : as ? [K.z0, K.z1] : [K.x0, K.x1];
    for (const [p, q] of [[a, s0], [s1, b]]) if (q - p > .05) plat(T, p, q, 5.47, DEK - .02, 0, LIJN, hout);
    schaduw.push(...vier(T(a, PLAAT - .02, .07), T(b, PLAAT - .02, .07), T(b, PLAAT - .02, LIJN), T(a, PLAAT - .02, LIJN))); // het plafond van de galerij ligt in de schaduw
    for (let i = 1; i < l.length; i++) muurboog(T, l[i - 1][as] + .16, l[i][as] - .16, KAP + .36, PLAAT, LIJN - .025);
    for (const [p, q] of [[s0 - .48, s0], [s1, s1 + .48]]) { stuc.push(...vier(T(p, PLAAT, .46), T(q, PLAAT, .46), T(q, NOKVOET, .46), T(p, NOKVOET, .46)), ...vier(T(p, PLAAT + .25, -.1), T(q, PLAAT + .25, -.1), T(q, PLAAT + .25, .46), T(p, PLAAT + .25, .46))); kist(T, p, q, NOKVOET - .14, NOKVOET + .1, -.1, .46) }
    for (const [x, z] of l) { const s = as ? z : x, Q = (q, y, d) => T(s + d, y, q); boog(Q, .2, LIJN - .16, KAP + .36, PLAAT - .02, .04); // dwarsboog van de zuil naar de muur, op een halfzuil
      const m = T(s, 0, LIJN - .09), e = T(1, 0, 0).map((v, i) => v - T(0, 0, 0)[i]); for (const g of [-1, 1]) schacht(m[0] + e[0] * g * .1, m[2] + e[2] * g * .1, .042, DEK, KAP); kist(T, s - .19, s + .19, KAP, KAP + .06, LIJN - .2, LIJN); kist(T, s - .15, s + .15, KAP + .06, PLAAT, LIJN - .15, LIJN); kist(T, s - .18, s + .18, KAP + .3, KAP + .36, LIJN - .19, LIJN) }
    // hoge boogramen in de muur achter de galerij: daar komt het licht binnen
    // in de eindmuur staan ze met drie bij elkaar en in de hoek met twee. De lange muren zijn op de foto glad.
    if (!as) for (let i = 1; i < l.length; i++) { const m = (l[i - 1][as] + l[i][as]) / 2, w = Math.min(.5, (l[i][as] - l[i - 1][as]) / 2 - .5), b3 = l[i][as] - l[i - 1][as], n = b3 > 2.7 ? 2 : b3 > 1.9 ? 3 : 1, st = (b3 - .5) / n; for (let k = 0; k < n; k++) raam((s, y, d) => T(m + st * (k - (n - 1) / 2) + s, y, LIJN - .02 - d), n > 1 ? Math.min(.46, st / 2 - .07) : w, DEK + .5, 8.5, 4) }
    if (!as) { const y = KAP + .3, c = [K.x0, K.x1]; plat(T, ...c, y, y + .07, LIJN - .17, LIJN); plat(T, ...c, y + .07, y + .1, LIJN - .2, LIJN); plat(T, ...c, y - .13, y - .1, LIJN - .07, LIJN); for (let s = c[0] + .05; s < c[1]; s += .13) plat(T, s - .03, s + .03, y - .06, y, LIJN - .12, LIJN) } // de lijst met tandjes boven de ramen
  }
  // een bolle rand van naast elkaar liggende bladeren: hoog h, van diepte d naar d + u, elk blad ongeveer w breed
  function bladrand(T, len, y, h, d, u, w) {
    const n = Math.round(len / w), b = len / n, R = 5, C = 6, P = (i, r, c) => { const t = r / R, q = c / C * 2 - 1, a = t * AS / 2, bol = .16 * h * (1 - q * q) - (Math.abs(q) < .01 ? .05 * h : 0), k = r === R ? .1 * h * q * q : 0, f = 1 - .12 * Math.abs(Math.sin(t * 9)) * Math.abs(q); return T(b * (i + .5 + q * .5 * f), y + h * Math.sin(a) + k - bol * Math.cos(a) * .6, -(d + u * (1 - Math.cos(a)) + bol * (.5 + .5 * Math.sin(a)))) };
    for (let i = 0; i < n; i++) for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) los.push(...vier(P(i, r, c), P(i, r, c + 1), P(i, r + 1, c + 1), P(i, r + 1, c)));
    plat(T, 0, len, y, y + h, -d, .1);
  }
  { // rechts, waar geen galerij is. In het fotobeeld een gestukt veld boven de lijst van de foto; in de zaal een rij bogen die met open steunen aan de muur hangt. Dat laatste is bedacht, in de stijl van het ijzerwerk van het Paleis.
    const T = RIJ.rechts[0], a = K.z0 + LIJN, n = Math.round((BRON_TOT - a) / 2.7), st = (BRON_TOT - a) / n;
    for (let i = 0; i < n; i++) { const Q = (s, y, d) => T(a + st * i + s, y, d), v = KAP + .36;
      apart({ alleenFoto: true }, () => { plat(Q, 0, st, 9.4, PLAAT, -.16, .1, stuc); for (const [y, h] of [[9.62, .03], [PLAAT - .2, .03]]) plat(Q, .3, st - .3, y - h, y + h, -.19, -.16); for (const s of [.3, st - .3]) plat(Q, s - .03, s + .03, 9.62, PLAAT - .2, -.19, -.16) });
      plat(Q, 0, st, PLAAT, PLAAT + .14, -.12, .12); plat(Q, 0, st, PLAAT + .14, PLAAT + .2, -.2, .16); plat(Q, 0, st, PLAAT + .2, PLAAT + .27, -.24, .2); bovenste(Q, st);
      apart({ nietFoto: true }, () => {
        // de muur buigt boven de lijst naar binnen, glad gestukt, tot onder de kroonlijst. Eronder en op de naden een lichte rib op een kraagsteentje.
        const y0 = 6.2, top = PLAAT - .62, M = 24, C = (h, e = 0) => [LIJN * Math.cos(h) - e * Math.cos(h), y0 + (top - y0) * Math.sin(h) - e * Math.sin(h)], P = (s, [d, y]) => Q(s, y, d);
        for (let k = 0; k < M; k++) { const g = k / M * AS / 2, h = (k + 1) / M * AS / 2, nn = q => { const l = Math.hypot(Math.cos(q) / LIJN, Math.sin(q) / (top - y0)); return [-Math.cos(q) / LIJN / l, -Math.sin(q) / (top - y0) / l, 0] }, a = nn(g), b = nn(h); koof.push(...vier(P(0, C(g)), P(st, C(g)), P(st, C(h)), P(0, C(h)))); koofN.push([a, a, b], [a, b, b]);
          for (const m of i ? [0] : [.09, 0]) for (const [w, e] of [[.09, .05], [.05, .08]]) { const A = C(g, e), B = C(h, e); los.push(...vier(P(m - w, A), P(m + w, A), P(m + w, B), P(m - w, B))); for (const k of [-1, 1]) los.push(...vier(P(m + k * w, A), P(m + k * w, B), P(m + k * w, C(h)), P(m + k * w, C(g)))) } }
        for (const s of [i ? -1 : 0, i === n - 1 ? st : -1]) if (s >= 0) for (let k = 0; k < M; k++) stuc.push([P(s, [LIJN, top]), P(s, C(k / M * AS / 2)), P(s, C((k + 1) / M * AS / 2))]); // de zijkanten dicht
        for (const [w, y, d] of [[.13, .0, .12], [.1, -.07, .09], [.06, -.13, .05]]) plat(Q, -w, w, y0 + y, y0 + y + .07, LIJN - d, LIJN);
        // de sierlijst van de foto, van onder naar boven: dunne richels, een parelrand, een dikke bladrand, gladde lijsten en een smal bladrandje
        for (const [y, h, d] of [[-.03, .035, .035], [.015, .03, .06], [.055, .04, .09], [.095, .07, .07], [.345, .05, .33], [.395, .025, .36], [.42, .045, .345], [.555, .03, .45], [.585, .035, .48]]) plat(Q, 0, st, top + y, top + y + h, -d, .3);
        for (let s = 0, m = Math.round(st / .07), w = st / m; s < m; s++) kist(Q, w * s + .012, w * (s + 1) - .012, top + .1, top + .15, -.105, -.07);
        bladrand(Q, st, top + .165, .18, .09, .22, .115); bladrand(Q, st, top + .465, .09, .345, .09, .075);
        plat(Q, 0, st, PLAAT - .1, PLAAT, -.07, .07); for (let s = .06; s < st; s += .14) plat(Q, s - .035, s + .035, PLAAT + .06, PLAAT + .13, -.17, -.12);
      });
    }
  }
  // De galerij houdt rechts op. Op die twee plekken staat een hekje dwars op de galerij, met een ligger eronder. Ook dat is ingevuld.
  for (const [z, g] of [[BRON_TOT, 1], [K.z0 + LIJN, -1]]) { const T = (s, y, d) => [X1 - LIJN + s, y, z + g * d]; travee(T, LIJN, { boven: false, vloer: false }); hekje(T, .2, LIJN - .1, DEK + .1, .78); kist(T, LIJN - .12, LIJN, DEK, DEK + 1, -.09, .09); kist(T, LIJN - .16, LIJN, DEK + 1, DEK + 1.06, -.12, .12) }
  function raam(T, w, y0, y1, ruit = 4) { // boograam; w is de halve breedte, y1 de hoogte waar de boog begint
    const N = 12; glas.push(...vier(T(-w, y0, .01), T(w, y0, .01), T(w, y1, .01), T(-w, y1, .01))); for (let i = 0; i < N; i++) { const a = i / N * AS, b = (i + 1) / N * AS; glas.push([T(0, y1, .01), T(w * Math.cos(a), y1 + w * Math.sin(a), .01), T(w * Math.cos(b), y1 + w * Math.sin(b), .01)]); staaf(T, [(w + .03) * Math.cos(a), y1 + (w + .03) * Math.sin(a)], [(w + .03) * Math.cos(b), y1 + (w + .03) * Math.sin(b)], .035, 0, .06) }
    for (const s of [-w - .03, w + .03]) staaf(T, [s, y0], [s, y1], .035, 0, .06); staaf(T, [-w - .1, y0 - .03], [w + .1, y0 - .03], .04, 0, .1); // binnen de grote boog zit een tweede, smallere boog, met twee schuine roeden ertussen
    { const v = w * .52, B = (r, a) => [r * Math.cos(a), y1 + r * Math.sin(a)]; for (const s of [-v, v]) staaf(T, [s, y0], [s, y1], .012, 0, .03, roede); for (let i = 0; i < 10; i++) staaf(T, B(v, i / 10 * AS), B(v, (i + 1) / 10 * AS), .012, 0, .03, roede); for (const a of [.3 * AS, .7 * AS]) staaf(T, B(v, a), B(w, a), .012, 0, .03, roede) } for (let k = 1; k <= ruit; k++) { const y = y0 + (y1 - y0) * k / ruit; staaf(T, [-w, y], [w, y], .01, 0, .03, roede) }
  }

  // ---------- een houten wand met boogvensters onder de galerij. T(s, y, d): s langs de muur, d de zaal in; l: waar de halve pijlers staan
  function houtwand(T, a, b, l, o = {}) {
    const mat = [], planken = [], naad = [], V = 3.72, W = 5.46; // V: onderkant van de vensters
    planken.push(...vier(T(a, 0, .012), T(b, 0, .012), T(b, W, .012), T(a, W, .012)));
    for (let s = a + .23; s < b; s += .235) naad.push(...vier(T(s - .006, .2, .015), T(s + .006, .2, .015), T(s + .006, V - .14, .015), T(s - .006, V - .14, .015)));
    plat(T, a, b, 0, .2, .012, .018, planken); plat(T, a, b, V - .14, V - .06, .012, .05, planken); plat(T, a, b, W - .12, W, .012, .07, planken);
    const venster = (m, u) => { // licht met een boog in het midden, een smal licht aan elke kant, krullen eromheen en een blad onderaan
      const P = (s, y, d) => T(m + s * u, V + y * u, d), r = .19, h = .98, sm = .062, sx = .315, N = 12, licht = (c, w, y1) => { mat.push(...vier(P(c - w, 0, .03), P(c + w, 0, .03), P(c + w, y1, .03), P(c - w, y1, .03))); for (let i = 0; i < N; i++) { const e = i / N * AS, f = (i + 1) / N * AS; mat.push([P(c, y1, .03), P(c + w * Math.cos(e), y1 + w * Math.sin(e), .03), P(c + w * Math.cos(f), y1 + w * Math.sin(f), .03)]); staaf(P, [c + (w + .018) * Math.cos(e), y1 + (w + .018) * Math.sin(e)], [c + (w + .018) * Math.cos(f), y1 + (w + .018) * Math.sin(f)], .018, .014, .06, planken) } for (const s of [c - w - .018, c + w + .018]) staaf(P, [s, 0], [s, y1], .018, .014, .06, planken) };
      licht(0, r, h); for (const g of [-1, 1]) licht(g * sx, sm, h - .13);
      for (let i = 0; i < 7; i++) { const e = AS * (.02 + .96 * i / 6), c = [.33 * Math.cos(e), h + .03 + .33 * Math.sin(e)]; for (let k = 0; k < 9; k++) { const f = e + AS * .35 + k / 9 * AS * 1.45, g = f + AS * 1.45 / 9; staaf(P, [c[0] + .062 * Math.cos(f), c[1] + .062 * Math.sin(f)], [c[0] + .062 * Math.cos(g), c[1] + .062 * Math.sin(g)], .013, .014, .045) } kring(P, c[0] + .02 * Math.cos(e), c[1] + .02 * Math.sin(e), .02, .02, 6, .045) }
      for (const [s, l, z] of [[0, .2, 0], [-.05, .13, -.75], [.05, .13, .75], [-.075, .1, -1.35], [.075, .1, 1.35]]) { const e = AS / 2 - z, c = Math.cos(e), f = Math.sin(e); naad.push([P(s * .3 - f * .035, .02 + l * .45 * f, .036), P(s * .3 + l * c, .02 + l * f, .036), P(s * .3 + f * .035, .02 + l * .45 * f, .036)], [P(s * .3 - f * .035, .02 + l * .45 * f, .036), P(s * .3 + f * .035, .02 + l * .45 * f, .036), P(0, 0, .036)]) }
    };
    for (let i = 1; i <= l.length; i++) { const s0 = l[i - 1] + .22, s1 = i < l.length ? l[i] - .22 : b - .05; if (s1 - s0 < .5) continue; const n = s1 - s0 > 2.6 ? 3 : s1 - s0 > 1.5 ? 2 : 1; for (let k = 0; k < n; k++) venster(s0 + (s1 - s0) * (k + .5) / n, 1.16); for (let k = 1; k < n; k++) plat(T, s0 + (s1 - s0) * k / n - .03, s0 + (s1 - s0) * k / n + .03, V - .06, W - .12, .012, .05, planken) }
    for (const x of l) { kist(T, x - .17, x + .17, V - .06, W - .2, .012, .1); kist(T, x - .21, x + .21, W - .2, W, .012, .14) } // halve pijler
    vlak(mat, '#d6d0be', 3, .7, o); vlak(planken, '#84705a', 3, .8, o); vlak(naad, '#55462f', 3, .9, o);
  }
  // ---------- de eindmuur: de houten wand, met de trap in de hoek. om: gespiegeld, voor de muur achter het gordijn
  for (const [om, rij, extra] of [[z => z, rijen.achter, {}], [SPIEGEL, rijen.voor, { achter: true }]]) {
    const onder = [], onderN = [], tree = [], q = TRAP, T = (s, y, d) => [s, y, om(K.z1 - d)]; houtwand(T, q.x1 - .02, X1, rij.map(p => p[0]).filter(x => x > q.x1), extra);
    for (const x of [-12.75, -11.72]) raam((s, y, d) => T(x + s, y, .02 + d), .4, 3.6, 4.9, 3); // bij de trap geen hout maar twee boogramen, zoals bij Hekking

    // treden, wangen en een gestukte onderkant, allemaal in de bocht mee
    const P = (s, y, d) => { const [a, b, c] = opTrap(s, y, d); return [a, b, om(c)] }, br = q.br, len = q.lang, n = 27, g = len / (n - 1), h = DEK / n, D = .32, v = 54, L = s => h + (DEK - h) * s / len, o = s => Math.max(0, L(s) - D);
    for (let k = 0; k < n; k++) { const y = h * (k + 1), s = k * g; tree.push(...vier(P(s, y - h, .04), P(s, y - h, br - .04), P(s, y, br - .04), P(s, y, .04))); if (k < n - 1) kist(P, s - .025, s + g, y - .035, y, .04, br - .04, tree) }
    for (let i = 0; i < v; i++) { const s = len * i / v, e = len * (i + 1) / v; for (const [d0, d1] of [[0, .045], [br - .045, br]]) { for (const d of [d0, d1]) los.push(...vier(P(s, o(s), d), P(e, o(e), d), P(e, L(e) + .05, d), P(s, L(s) + .05, d))); for (const f of [q => L(q) + .05, o]) los.push(...vier(P(s, f(s), d0), P(e, f(e), d0), P(e, f(e), d1), P(s, f(s), d1))) } onder.push(...vier(P(s, o(s) + .03, .03), P(e, o(e) + .03, .03), P(e, o(e) + .03, br - .03), P(s, o(s) + .03, br - .03)));
      const nm = q => { const a = P(q - .02, o(q - .02), br / 2), b = P(q + .02, o(q + .02), br / 2), c = P(q, 0, 0), d = P(q, 0, br), u = b.map((v, i) => v - a[i]), w = d.map((v, i) => v - c[i]), m = norm([u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]); return m[1] > 0 ? m.map(v => -v) : m }, n0 = nm(s), n1 = nm(e); onderN.push([n0, n1, n1], [n0, n1, n0]) }
    const spijl = (P, d, s0, s1, y, stap = .125) => { const m = Math.max(2, Math.round((s1 - s0) / stap)), w = (s1 - s0) / m, Q = (s, h, e) => P(s, h, d + e); for (let i = 0; i <= m; i++) { const s = s0 + w * i; staaf(Q, [s, y(s) + .05], [s, y(s) + .92], .009, -.009, .009); if (i < m) { staaf(Q, [s, y(s) + .93], [s + w, y(s + w) + .93], .032, -.035, .035, tree); staaf(Q, [s, y(s) + .13], [s + w, y(s + w) + .13], .014, -.015, .015); if (stap > .1) kring(Q, s + w / 2, y(s + w / 2) + .74, .04, .012, 8, .008) } } };
    const paal = (x, z, y, h = 1.12) => { z = om(z); blok(los, x - .055, x + .055, y, y + .2, z - .055, z + .055); draai(x, z, [[.05, y + .2], [.038, y + .28], [.034, y + h - .2], [.055, y + h - .17], [.055, y + h - .13], [.03, y + h - .11], [.058, y + h - .06], [.068, y + h], [.055, y + h + .05], [.0, y + h + .075]], 14) };
    spijl(P, .022, .06, len - .04, L, .145); spijl(P, br - .022, .06, len - .04, L, .1); for (const x of [q.x0 + .022, q.x1 - .022]) paal(x, q.z0 + .02, 0, 1.2);
    paal(q.xe + .03, q.zb + .02, DEK); paal(q.dak - .05, q.zb + .02, DEK); spijl((s, y, d) => [q.xe + s, y, om(q.zb + d)], .02, .06, q.dak - q.xe - .1, () => DEK - .05); spijl((s, y, d) => [q.dak + d, y, om(q.zb + s)], -.05, .06, K.z1 - q.zb - .05, () => DEK - .05); // hek om het trapgat
    vlak(onder, '#e6dcc8', 3, .9, { N: onderN, ...extra }); vlak(tree, '#7a5a3c', 3, .6, extra);
  }

  // ---------- glazen tongewelf met smalle ijzeren spanten
  const cy = NOKVOET - 1.6, R = straalVan(K), h0 = Math.asin(1.65 / R), hoek = t => h0 + (AS - 2 * h0) * t, op = (r, t, z) => [cx + r * Math.cos(hoek(t)), cy + r * Math.sin(hoek(t)), z], za = K.z0 + 1.68, zb = K.z1 - 1.68;
  // het glas loopt bovenin recht naar een nok toe; de spanten blijven rond. Zo ontstaat het driehoekje met ranken op de foto.
  const rond = op, punt = (r, t, z) => { const e = Math.abs(hoek(t) - AS / 2); return op(e < NOK ? r + R / Math.cos(NOK - e) - R : r, t, z) }, tVan = h => (h - h0) / (AS - 2 * h0), T0 = tVan(AS / 2 - NOK), T1 = tVan(AS / 2 + NOK);
  const gebogen = (l, t0, t1, z0, z1, r0, r1, m, op = rond) => { for (let i = 0; i < m; i++) { const p = t0 + (t1 - t0) * i / m, q = t0 + (t1 - t0) * (i + 1) / m; l.push(...vier(op(r0, p, z0), op(r0, q, z0), op(r0, q, z1), op(r0, p, z1))); for (const z of [z0, z1]) l.push(...vier(op(r0, p, z), op(r0, q, z), op(r1, q, z), op(r1, p, z))) } };
  const langs = (l, t, d, z0, z1, r0, r1, op = punt) => { l.push(...vier(op(r0, t - d, z0), op(r0, t + d, z0), op(r0, t + d, z1), op(r0, t - d, z1))); for (const e of [t - d, t + d]) l.push(...vier(op(r0, e, z0), op(r1, e, z0), op(r1, e, z1), op(r0, e, z1))) };
  const STUC = .075; // onderste strook van het gewelf is dicht; daarboven is alles glas
  for (const [a, b] of [[0, STUC], [1 - STUC, 1]]) for (let i = 0; i < 5; i++) { const p = a + (b - a) * i / 5, q = a + (b - a) * (i + 1) / 5; stuc.push(...vier(op(R, p, za), op(R, q, za), op(R, q, zb), op(R, p, zb))) }
  for (let i = 0; i < 40; i++) { const p = STUC + (1 - 2 * STUC) * i / 40, q = STUC + (1 - 2 * STUC) * (i + 1) / 40; glas.push(...vier(punt(R, p, za), punt(R, q, za), punt(R, q, zb), punt(R, p, zb))) }
  const nok = z => { gebogen(los, T0, T1, z - .05, z + .05, R - .07, R - .01, 16, punt); const m = nokmaat(K); for (const e of [-.03, .03]) kantwerk('nok', [[cx - m.half, cy + m.laag, z + e], [cx + m.half, cy + m.laag, z + e], [cx + m.half, cy + m.schuin(0), z + e], [cx - m.half, cy + m.schuin(0), z + e]]) };
  const nS = Math.round((zb - za) / 1.42); for (let k = 0; k <= nS; k++) { const z = za + (zb - za) * k / nS; if (Math.abs(z + 7) < .5) continue; gebogen(los, 0, 1, z - .035, z + .035, R - .26, R - .02, 44); gebogen(los, 0, 1, z - .07, z + .07, R - .28, R - .26, 44); nok(z); for (const g of [-1, 1]) { const x = cx + g * (R - .14) * Math.cos(h0); blok(los, x - .16, x + .16, NOKVOET - .2, NOKVOET + .13, z - .08, z + .08); blok(los, x - .08 + g * .06, x + .08 + g * .06, NOKVOET - .42, NOKVOET - .2, z - .06, z + .06) } if (k < nS) for (const f of [1 / 3, 2 / 3]) { const y = z + (zb - za) / nS * f; gebogen(roede, STUC, 1 - STUC, y - .012, y + .012, R - .06, R, 40, punt) } }
  for (let k = 0; k <= 22; k++) { const t = STUC + (1 - 2 * STUC) * k / 22; langs(k % 11 ? roede : los, t, k % 11 ? .0011 : .003, za, zb, R - (k % 11 ? .07 : .2), R) }
  // twee gordelbogen met open ringen, naar de boog op de tekening van Hekking; de boog achter het gordijn staat op de foto van de fontein en is apart gemaakt
  const gordel = z => {
    const r1 = R - .06, r0 = r1 - .62; for (const [a, b] of [[r0, r0 + .05], [r0 + .1, r0 + .13], [r1 - .15, r1 - .12], [r1 - .05, r1]]) gebogen(los, 0, 1, z - .09, z + .09, a, b, 48);
    const mr = (r0 + r1) / 2; for (const e of [-.05, .05]) kantband('band', (h, r) => [cx + r * Math.cos(h), cy + r * Math.sin(h), z + e], h0, AS - h0, r0 + .12, r1 - .14, Math.round(mr * (AS - 2 * h0) / .36)); nok(z);
    for (let i = 0; i < 48; i++) { const p = i / 48, q = (i + 1) / 48; schaduw.push(...vier(op(r0 + .08, p, z), op(r0 + .08, q, z), op(r1 - .1, q, z), op(r1 - .1, p, z))) }
  };
  gordel(BRON_TOT); gordel(10.6); apart({ nietFoto: true }, () => gordel(-7));

  // ---------- kopgevels: onder de galerij de muur, erboven een groot waaierraam met een rand van ronde ruiten
  for (const [z, g] of [[zb, -1], [za, 1]]) {
    const T = (s, y, d) => [cx + s, y, z + g * d], my = NOKVOET + .15, r3 = 5.05, r2 = 4.42, r1 = 2.1, r0 = .52, ri = 1.62, P = (r, h) => [r * Math.cos(h), my + r * Math.sin(h)], N = 48;
    for (let i = 0; i < N; i++) { // gestukte rand tussen raam en gewelf
      const h = i / N, q = (i + 1) / N, A = op(R, h, z), B = op(R, q, z), k = p => { const e = Math.atan2(p[1] - my, p[0] - cx); return T(...P(r3, Math.max(0, Math.min(AS, e))), 0) }; stuc.push(...vier(A, B, k(B), k(A))) }
    stuc.push([punt(R, T0, z), punt(R, .5, z), op(R, .5, z)], [op(R, .5, z), punt(R, .5, z), punt(R, T1, z)]);
    for (let i = 0; i < N; i++) { const a = i / N * AS, b = (i + 1) / N * AS; glas.push([T(0, my, .02), T(...P(r3, a), .02), T(...P(r3, b), .02)]); for (const [r, w, d] of [[r3 + .05, .06, .16], [r2, .03, .1], [r1, .028, .09], [ri, .022, .07], [r0, .022, .07]]) staaf(T, P(r, a), P(r, b), w, 0, d) }
    kantband('rank', (h, r) => T(...P(r, h), .03), .03, AS - .03, r3 + .16, r3 + .56, 40, 1); for (const r of [r3 + .14, r3 + .58]) for (let i = 0; i < N; i++) staaf(T, P(r, i / N * AS), P(r, (i + 1) / N * AS), .02, 0, .05, stuc); // rand van ranken in het pleisterwerk
    // ronde ruiten: 26 in de buitenste rand, 12 in de binnenste. Aantallen geteld op de foto.
    for (let i = 0; i < 26; i++) kring(T, ...P((r2 + r3) / 2, (i + .5) / 26 * AS), .285, .035, 18, .05); for (let i = 0; i < 12; i++) kring(T, ...P((ri + r1) / 2, AS / 2 + (i - 5.5) * .2443), .215, .028, 16, .05);
    // waaier: bladen met een rond eind. m: midden van elk blad, s: halve hoek, r: tot waar
    const bladen = (m, s, van, tot, w, d) => { const rc = (tot - w) / (1 + Math.sin(s)), q = rc * Math.sin(s); for (const h of m) { const c = P(rc, h); for (let k = 0; k < 9; k++) { const f = u => [c[0] + q * Math.cos(h - AS / 2 + u * AS), c[1] + q * Math.sin(h - AS / 2 + u * AS)]; staaf(T, f(k / 9), f((k + 1) / 9), w, 0, d) } staaf(T, P(van, h), P(tot, h), .008, 0, .03, roede) } for (const h of new Set(m.flatMap(h => [h - s, h + s]).map(h => +h.toFixed(4)))) if (h > .01 && h < AS - .01) staaf(T, P(van, h), P(rc * Math.cos(s), h), w, 0, d) };
    bladen(Array.from({ length: 13 }, (_, i) => (i + .5) / 13 * AS), AS / 26, r1, r2, .022, .08); bladen(Array.from({ length: 6 }, (_, i) => AS / 2 + (i - 2.5) * .482), .241, r0, ri, .018, .07);
    for (let i = 1; i < 12; i++) staaf(T, [0, my], P(r0, i / 12 * AS), .009, 0, .05); for (const r of [.26]) for (let i = 0; i < 20; i++) staaf(T, P(r, i / 20 * AS), P(r, (i + 1) / 20 * AS), .009, 0, .05); for (const r of [1.05, 2.55, 3.02, 3.5, 3.96]) for (let i = 0; i < 30; i++) staaf(T, P(r, i / 30 * AS), P(r, (i + 1) / 30 * AS), .008, 0, .03, roede);
    plat(T, -r3 - .1, r3 + .1, my - .1, my, 0, .16);
  }

  // ---------- de open doorgang rechts achteraan, met een kijkje in de volgende zaal
  {
    const { z, b, h } = DOORGANG, r = b / 2, T = (s, y, d) => [X1 + d, y, z + s], N = 16, diep = .5, boog = q => [r * Math.cos(q), h + r * Math.sin(q)]; // d is nu naar buiten, door de muur heen
    for (const s of [-r, r]) stuc.push(...vier(T(s, 0, 0), T(s, 0, diep), T(s, h, diep), T(s, h, 0))); for (let i = 0; i < N; i++) { const p = boog(i / N * AS), q = boog((i + 1) / N * AS); stuc.push(...vier(T(...p, 0), T(...p, diep), T(...q, diep), T(...q, 0))); const g = e => [e[0] * (r + .1) / r, h + (e[1] - h) * (r + .1) / r]; staaf(T, g(p), g(q), .1, -.07, 0, stuc); const k = e => [e[0] * (r + .19) / r, h + (e[1] - h) * (r + .19) / r]; staaf(T, k(p), k(q), .035, -.11, 0, stuc) }
    for (const g of [-1, 1]) { plat(T, ...(g < 0 ? [-r - .2, -r] : [r, r + .2]), 0, h, -.07, 0, stuc); staaf(T, [g * (r + .19), 0], [g * (r + .19), h], .035, -.11, 0, stuc); plat(T, ...(g < 0 ? [-r - .27, -r + .02] : [r - .02, r + .27]), h - .14, h, -.14, 0, stuc); plat(T, ...(g < 0 ? [-r - .26, -r] : [r, r + .26]), 0, .24, -.16, 0, stuc) }
    const D = 6.2, w = 5.4, H = 6.8, vloer = [], ver = [], buiten = []; vloer.push(...vier(T(-w, .001, 0), T(w, .001, 0), T(w, .001, D), T(-w, .001, D)));
    ver.push(...vier(T(-w, 0, D), T(w, 0, D), T(w, H, D), T(-w, H, D)), ...vier(T(-w, 0, diep), T(-w, 0, D), T(-w, H, D), T(-w, H, diep)), ...vier(T(w, 0, diep), T(w, 0, D), T(w, H, D), T(w, H, diep)), ...vier(T(-w, H, 0), T(w, H, 0), T(w, H, D), T(-w, H, D)));
    for (const s of [-3.4, -1.7, 0, 1.7, 3.4]) raam((a, y, d) => T(s + a, y, D - .02 - d), .62, .9, 4.6, 5); for (const s of [-2.55, -.85, .85, 2.55]) zuil(X1 + D - 1.1, z + s); plat((s, y, d) => T(s, y, D - 1.1 + d), -w, w, 4.79, 5.1, -.12, .12);
    vlak(vloer, '#a18a69', 1, .8); vlak(ver, '#d9cbb0', 3, .9);
  }

  // ---------- vlaggen aan schuine stokken onder het gewelf
  let doek = {}, stok = [], knop = []; const vlaggen = [], kleur = (k, ...t) => (doek[k] ||= []).push(...t);
  function vlag(x, z, n, soort, i) { // n: richting de zaal in
    const zij = [-n[1], n[0]], y = PLAAT - .42, L = 2.9, hel = .52, A = [x + n[0] * .2, y, z + n[1] * .2], p = s => [A[0] + n[0] * L * Math.cos(hel) * s, A[1] + L * Math.sin(hel) * s, A[2] + n[1] * L * Math.cos(hel) * s];
    for (let k = 0; k < 6; k++) { const a = k / 3 * AS, b = (k + 1) / 3 * AS, q = (s, h, r) => { const o = p(s); return [o[0] + zij[0] * r * Math.cos(h) - n[0] * Math.sin(hel) * r * Math.sin(h), o[1] + Math.cos(hel) * r * Math.sin(h), o[2] + zij[1] * r * Math.cos(h) - n[1] * Math.sin(hel) * r * Math.sin(h)] }; stok.push(...vier(q(0, a, .024), q(0, b, .024), q(1.02, b, .016), q(1.02, a, .016))); for (const [s0, r0, s1, r1] of [[1.0, .02, 1.02, .05], [1.02, .05, 1.045, .02]]) knop.push(...vier(q(s0, a, r0), q(s0, b, r0), q(s1, b, r1), q(s1, a, r1))) }
    // c: over de breedte van het doek (langs de stok), v: omlaag. Het doek valt in plooien die naar onderen dieper worden en naar elkaar toe trekken.
    const lang = 2.65, D = (c, v) => { const s = .2 + .78 * c, o = p(s), w = v * v * .3 + v * .16, m = p(.59), f = 1 - w, golf = (.03 + .11 * v) * Math.sin(c * 15 + i * 1.7) + .05 * v * Math.sin(c * 6 + v * 3 + i); return [m[0] + (o[0] - m[0]) * f + zij[0] * golf, o[1] + (m[1] - o[1]) * w * .8 - lang * v - .1 * v * Math.sin(c * AS), m[2] + (o[2] - m[2]) * f + zij[1] * golf] };
    vlaggen.push({ soort: { stad: 'amsterdam', land: 'nederland' }[soort] || soort, punten: Array.from({ length: 5 }, (_, k) => Array.from({ length: 7 }, (_, j) => D(j / 6, k / 4))) }); // grof net om aan te wijzen
    const nc = 36, nv = 12, banen = { stad: ['rood'], land: ['blauw', 'wit', 'rood'], arnhem: ['blauw'], gelderland: ['blauw', 'goud'] }[soort]; // rood zit bovenaan, dus aan de punt van de stok
    for (let j = 0; j < nc; j++) for (let k = 0; k < nv; k++) kleur(soort === 'stad' ? (k >= nv / 3 && k < nv * 2 / 3 ? 'zwart' : 'rood') : banen[Math.floor(j / nc * banen.length)], ...vier(D(j / nc, k / nv), D((j + 1) / nc, k / nv), D((j + 1) / nc, (k + 1) / nv), D(j / nc, (k + 1) / nv)));
    const W = (c, v, h) => { const q = D(c, v), a = D(c + .01, v), b = D(c, v + .01), N = norm([(a[1] - q[1]) * (b[2] - q[2]) - (a[2] - q[2]) * (b[1] - q[1]), (a[2] - q[2]) * (b[0] - q[0]) - (a[0] - q[0]) * (b[2] - q[2]), (a[0] - q[0]) * (b[1] - q[1]) - (a[1] - q[1]) * (b[0] - q[0])]); return q.map((t, m) => t + N[m] * h) };
    // de adelaar van Arnhem en de leeuwen van Gelderland, aan beide kanten van het doek
    if (VLAGGEN[soort]) Object.entries(VLAGGEN[soort]).forEach(([k, l], laag) => { for (const e of [-1, 1]) for (let q = 0; q < l.length; q += 6) kleur(k, [0, 2, 4].map(m => W(l[q + m] / 1000, l[q + m + 1] / 1000, e * (.012 + .006 * laag)))) });
    if (soort === 'stad') for (const e of [-1, 1]) for (const c of [.24, .5, .76]) for (const g of [-1, 1]) { // drie witte kruisen op de zwarte baan; de vlag hangt aan de stok, dus het wapen ligt een kwartslag
      const d = .085, dv = .125, t = .03, m = 8, P = (q, r) => W(c + d * q - g * r * t * .7, .5 + g * dv * q + r * t, e * .014); for (let u = 0; u < m; u++) kleur('wit', ...vier(P(u / m * 2 - 1, -1), P((u + 1) / m * 2 - 1, -1), P((u + 1) / m * 2 - 1, 1), P(u / m * 2 - 1, 1)));
    }
  }
  let nr = 0; const hang = (l, n, sla = () => false) => l.forEach(([x, z], i) => { if (!sla(x, z, i)) vlag(x, z, n, ['land', 'arnhem', 'stad', 'land', 'gelderland'][nr++ % 5], nr) });
  hang(rijen.rechts, [-1, 0], (x, z, i) => i === rijen.rechts.length - 1); hang(rijen.links, [1, 0], (x, z, i) => !i || i === rijen.links.length - 1); hang(rijen.achter, [0, -1], (x, z, i) => !i || i === rijen.achter.length - 1);
  const KLEUR = { rood: '#a8322c', wit: '#e9e2d0', blauw: '#2f4a7c', zwart: '#26221f', goud: '#c99b35' }, hijs = o => { for (const [k, t] of Object.entries(doek)) vlak(t, KLEUR[k], 3, .95, { vlag: true, ...o }); vlak(stok, '#6b4a2a', 3, .6, o); vlak(knop, '#c79a3c', 0, .35, { metaal: .85, ...o }); doek = {}; stok = []; knop = [] }; hijs();
  // ook boven de muur zonder galerij en achter het gordijn; niet in het fotobeeld, want op de foto hangen daar geen vlaggen
  { const a = K.z0 + LIJN, st = (BRON_TOT - a) / 5; hang([1, 2, 3, 4].map(i => [X1 - LIJN, a + st * i]), [-1, 0]); hang(rijen.voor, [0, 1], (x, z, i) => !i || i === rijen.voor.length - 1); hijs({ nietFoto: true }) }

  giet(bakken);
  return { palen: [...gehad].length ? Object.values(rijen).flat() : [], vlaggen, DEK, LIJN, KAP, PLAAT, NOKVOET };
}
