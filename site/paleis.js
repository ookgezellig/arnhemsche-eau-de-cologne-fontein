// Het ijzerwerk van de zaal, naar foto's en tekeningen van het Paleis voor Volksvlijt (1864-1882): zuilen, galerij, opengewerkte bogen,
// glazen tongewelf, waaierramen, de open doorgang en de vlaggen. Bronnen en keuzes staan in BEVINDINGEN.md, hoofdstuk 17.
import { VLAGGEN } from './vlaggen.js';
// Maten in meters, y omhoog. De muur rechts bij het gordijn staat op de foto van de fontein en komt uit zaal.js; daar blijft dit van af.
export const DOORGANG = { z: 12.3, b: 2.1, h: 3.35 }; // midden, breedte en hoogte tot waar de boog begint; de top ligt een halve breedte hoger
export const BRON_TOT = 2.98; // tot deze z loopt rechts de gestukte kroonlijst van de foto; daar voorbij begint de galerij
const DEK = 5.62, LIJN = 1.5, KAP = 7.75, PLAAT = 9.2, AS = Math.PI;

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
  const rechts = vul([...gat(0), DOORGANG.z - DOORGANG.b / 2 - .35], bezet(0, u => u), BRON_TOT, z1, 1.7, 3), links = vul(gat(2).map(Z).reverse(), bezet(2, Z), z0, z1, 1.7, 2.9), achter = vul(gat(1).map(X).reverse(), bezet(1, X), x0, x1, 2.4, 3), voor = vul([], [], x0, x1, 2.4, 3);
  return { rechts: rechts.map(z => [x1, z]), links: links.map(z => [x0, z]), achter: achter.map(x => [x, z1]), voor: voor.map(x => [x, z0]) };
}

export function bouwPaleis({ vlak, vier, K, bladen }) {
  const rijen = zuilen(K, bladen), ijzer = [], ijzerN = [], donker = [], stuc = [], glas = [], roede = [], hout = [], X1 = K.x1, cx = (K.x0 + K.x1) / 2;
  const norm = a => { const l = Math.hypot(...a) || 1; return a.map(v => v / l) };
  // Een balk tussen twee punten: breedte langs de vloer dwars op de richting, hoogte omhoog
  const blok = (l, x0, x1, y0, y1, z0, z1) => { const p = (x, y, z) => [x, y, z]; l.push(...vier(p(x0, y0, z0), p(x1, y0, z0), p(x1, y1, z0), p(x0, y1, z0)), ...vier(p(x0, y0, z1), p(x1, y0, z1), p(x1, y1, z1), p(x0, y1, z1)), ...vier(p(x0, y0, z0), p(x0, y0, z1), p(x0, y1, z1), p(x0, y1, z0)), ...vier(p(x1, y0, z0), p(x1, y0, z1), p(x1, y1, z1), p(x1, y1, z0)), ...vier(p(x0, y1, z0), p(x1, y1, z0), p(x1, y1, z1), p(x0, y1, z1)), ...vier(p(x0, y0, z0), p(x1, y0, z0), p(x1, y0, z1), p(x0, y0, z1))) };
  // Ronde vormen krijgen doorlopende normalen
  const draai = (x, z, prof, n = 16) => { for (let i = 1; i < prof.length; i++) { const [r0, y0] = prof[i - 1], [r1, y1] = prof[i], h = Math.atan2(r0 - r1, y1 - y0), ny = Math.sin(h), nr = Math.cos(h); for (let k = 0; k < n; k++) { const a = k / n * 2 * AS, b = (k + 1) / n * 2 * AS, P = (r, y, q) => [x + r * Math.cos(q), y, z + r * Math.sin(q)], N = q => [nr * Math.cos(q), ny, nr * Math.sin(q)]; ijzer.push(...vier(P(r0, y0, a), P(r0, y0, b), P(r1, y1, b), P(r1, y1, a))); ijzerN.push([N(a), N(b), N(b)], [N(a), N(b), N(a)]) } } };
  const los = []; // hoekig ijzerwerk, met de normaal van het vlak

  // ---------- zuil: bundel van vier ranke schachten op een voetstuk, met ringen en een bladkapiteel
  const KAPITEEL = (y, r, h) => [[r, y], [r * 1.35, y + h * .06], [r * 1.05, y + h * .12], [r * 1.12, y + h * .4], [r * 1.75, y + h * .55], [r * 1.25, y + h * .6], [r * 1.45, y + h * .8], [r * 2.05, y + h * .92], [r * 1.9, y + h]];
  const blad = (x, z, r, y, h, n = 8) => { for (let k = 0; k < n; k++) { const a = k / n * 2 * AS, P = (q, e, v) => [x + q * Math.cos(a + e), v, z + q * Math.sin(a + e)]; los.push([P(r * 1.1, -.3, y), P(r * 1.1, .3, y), P(r * 1.75, .22, y + h * .7)], [P(r * 1.1, -.3, y), P(r * 1.75, .22, y + h * .7), P(r * 1.75, -.22, y + h * .7)], [P(r * 1.75, -.22, y + h * .7), P(r * 1.75, .22, y + h * .7), P(r * 2.15, 0, y + h * .86)]) } };
  const schacht = (x, z, r, y0, y1, h = .3) => { draai(x, z, [[r * 1.7, y0], [r * 1.7, y0 + .04], [r * 1.25, y0 + .07], [r * 1.5, y0 + .11], [r * 1.05, y0 + .16], [r, y0 + .2], [r * .9, y1 - h], ...KAPITEEL(y1 - h, r * .9, h)]); blad(x, z, r * .9, y1 - h + .02, h * .55); blad(x, z, r * .95, y1 - h + h * .38, h * .5) };
  const zuil = (x, z, onder = 0) => {
    const s = .1, r = .046, w = .19; if (!onder) { blok(los, x - w, x + w, 0, .16, z - w, z + w); blok(los, x - .16, x + .16, .16, .62, z - .16, z + .16); blok(los, x - .18, x + .18, .62, .68, z - .18, z + .18); for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const d = .162, e = .1; donker.push(...vier(...[[-e, .24], [e, .24], [e, .55], [-e, .55]].map(([q, y]) => [x + a * d + b * q, y, z + b * d + a * q]))) } }
    for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { schacht(x + a * s, z + b * s, r, onder || .68, onder ? KAP : 4.72); }
    draai(x, z, [[.05, onder || .68], [.05, onder ? KAP - .3 : 4.4]], 8);
    if (!onder) { blok(los, x - .19, x + .19, 4.72, 4.79, z - .19, z + .19); draai(x, z, [[.13, 2.62], [.165, 2.65], [.165, 2.7], [.13, 2.73]], 16);
      for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) blok(los, x + a * .12 - .035, x + a * .12 + .035, 4.79, DEK - .12, z + b * .12 - .035, z + b * .12 + .035);
      for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) for (let k = -1; k < 4; k++) for (const g of [-1, 1]) { const y0 = 4.86 + k * .16, P = (q, y) => [x + a * .13 + b * q, y, z + b * .13 + a * q], c = y => Math.min(5.44, Math.max(4.82, y)), A = c(y0), B = c(y0 + .17); if (B > A) los.push(...vier(P(-.09 * g, A), P(-.09 * g, A + .02), P(.09 * g, B), P(.09 * g, B - .02))) }
    } else { blok(los, x - .2, x + .2, KAP, KAP + .06, z - .2, z + .2); blok(los, x - .15, x + .15, KAP + .06, KAP + .3, z - .15, z + .15); blok(los, x - .19, x + .19, KAP + .3, KAP + .36, z - .19, z + .19) }
  };

  // ---------- een travee tussen twee zuilen. T(s, y, d): s langs de rij, d naar de muur toe
  const plat = (T, a, b, y0, y1, d0, d1, l = los) => { const P = (s, y, d) => T(s, y, d); l.push(...vier(P(a, y0, d0), P(b, y0, d0), P(b, y1, d0), P(a, y1, d0)), ...vier(P(a, y0, d1), P(b, y0, d1), P(b, y1, d1), P(a, y1, d1)), ...vier(P(a, y1, d0), P(b, y1, d0), P(b, y1, d1), P(a, y1, d1)), ...vier(P(a, y0, d0), P(b, y0, d0), P(b, y0, d1), P(a, y0, d1))) };
  const staaf = (T, p, q, w, d0 = -.02, d1 = .02, l = los) => { const n = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1, u = -(q[1] - p[1]) / n * w, v = (q[0] - p[0]) / n * w, A = [p[0] + u, p[1] + v], B = [q[0] + u, q[1] + v], C = [q[0] - u, q[1] - v], D = [p[0] - u, p[1] - v]; for (const d of [d0, d1]) l.push(...vier(T(...A, d), T(...B, d), T(...C, d), T(...D, d))); l.push(...vier(T(...A, d0), T(...B, d0), T(...B, d1), T(...A, d1)), ...vier(T(...D, d0), T(...C, d0), T(...C, d1), T(...D, d1))) };
  const kring = (T, s, y, r, w, m = 14, d = .02, l = los) => { for (let i = 0; i < m; i++) { const a = i / m * 2 * AS, b = (i + 1) / m * 2 * AS, P = (q, h, e) => T(s + q * Math.cos(h), y + q * Math.sin(h), e); for (const e of [-d, d]) l.push(...vier(P(r - w, a, e), P(r - w, b, e), P(r, b, e), P(r, a, e))); l.push(...vier(P(r - w, a, -d), P(r - w, b, -d), P(r - w, b, d), P(r - w, a, d))) } };
  const krul = (T, s, y, r, zin, van) => { let p = null; for (let i = 0; i <= 12; i++) { const h = van + zin * i / 12 * 3.4 * AS / 2, q = r * (1 - i / 15), n = [s + q * Math.cos(h), y + q * Math.sin(h)]; if (p) staaf(T, p, n, .011); p = n } };
  function travee(T, len, { boven = true, onder = true } = {}) {
    const a = .15, b = len - .15;
    if (onder) { // vakwerkligger onder de galerij, met een ronde schoor bij elke zuil
      plat(T, 0, len, 5.42, 5.47, -.05, .05); plat(T, 0, len, 5.12, 5.16, -.05, .05); const n = Math.max(2, Math.round((b - a) / .42)); for (let i = 0; i < n; i++) { const p = a + (b - a) * i / n, q = a + (b - a) * (i + 1) / n; staaf(T, [p, 5.16], [q, 5.42], .014); staaf(T, [p, 5.42], [q, 5.16], .014) }
      for (const [s, g] of [[a, 1], [b, -1]]) { kring(T, s + g * .19, 4.94, .15, .03); kring(T, s + g * .19, 4.94, .065, .025, 10); staaf(T, [s, 4.76], [s, 5.12], .02); staaf(T, [s + g * .3, 5.05], [s + g * .42, 5.12], .014) }
      plat(T, 0, len, 5.47, DEK - .06, -.12, LIJN, hout); plat(T, 0, len, 5.47, DEK, -.2, -.12); plat(T, 0, len, DEK - .04, DEK, -.24, .1); plat(T, 0, len, DEK - .045, DEK - .005, .1, LIJN, hout); // vloer van de galerij met lijst
    }
    if (boven) {
      // opengewerkte balustrade
      const y0 = DEK + .1, y1 = DEK + .88; plat(T, a, b, y1, y1 + .05, -.05, .05); plat(T, a, b, y0 - .03, y0, -.03, .03); plat(T, a, b, y1 - .17, y1 - .145, -.02, .02);
      const m = Math.max(4, Math.round((b - a) / .2)); for (let i = 0; i <= m; i++) { const s = a + (b - a) * i / m; plat(T, s - .013, s + .013, y0, y1 - .16, -.013, .013); if (i < m) { const c = s + (b - a) / m / 2; kring(T, c, y1 - .072, .06, .014, 8, .012); staaf(T, [s, y1 - .32], [c, y1 - .17], .009, -.01, .01); staaf(T, [c, y1 - .17], [s + (b - a) / m, y1 - .32], .009, -.01, .01) } }
      // boog met krullen en ringen in de zwikken; bij een brede travee een gedrukte boog
      const v = KAP + .36, h = PLAAT - .16 - v, R = (b - a) / 2, H = Math.min(R, h), B = (t, u = 0) => [len / 2 - (R - u) * Math.cos(t), v + (H - u) * Math.sin(t)], M = 28; plat(T, a - .15, a + .02, v, PLAAT, -.06, .06); plat(T, b - .02, b + .15, v, PLAAT, -.06, .06);
      for (let i = 0; i < M; i++) { const t0 = i / M * AS, t1 = (i + 1) / M * AS; staaf(T, B(t0, .02), B(t1, .02), .024, -.06, .06); staaf(T, B(t0, .17), B(t1, .17), .012, -.03, .03) }
      const boog = Math.PI * (R + H) / 2, kr = Math.max(8, Math.round(boog / .17)); for (let i = 0; i < kr; i++) kring(T, ...B((i + .5) / kr * AS, .095), .055, .016, 8, .018);
      for (const g of [0, 1]) { const S = s => g ? len - s : s, w = R - (R * Math.sqrt(Math.max(0, 1 - ((PLAAT - .3 - v) / H) ** 2))); for (const [f, y, r] of [[.42, .22, .15], [.2, .5, .1], [.95, .1, .085]]) { const s = a + Math.min(w, R * .5) * f + .06, yy = PLAAT - .12 - y; const rand = H * Math.sqrt(Math.max(0, 1 - ((R - (s - a)) / R) ** 2)); if (yy - r > v + rand - .02) { kring(T, S(s), yy, r, .018, 12); krul(T, S(s), yy, r * .72, g ? -1 : 1, .5) } } }
    }
    // lijst waar het gewelf op rust
    plat(T, 0, len, PLAAT - .12, PLAAT, -.07, .07); plat(T, 0, len, PLAAT, PLAAT + .14, -.12, .12); plat(T, 0, len, PLAAT + .14, PLAAT + .2, -.2, .16); plat(T, 0, len, PLAAT + .2, PLAAT + .27, -.24, .2);
    for (let s = .06; s < len; s += .14) plat(T, s - .035, s + .035, PLAAT + .06, PLAAT + .13, -.17, -.12);
  }
  // ---------- de rijen: rechts, links, achter (bij z1) en voor (bij z0, achter het gordijn)
  const RIJ = { rechts: [(s, y, d) => [X1 - LIJN + d, y, s], 1], links: [(s, y, d) => [K.x0 + LIJN - d, y, s], 1], achter: [(s, y, d) => [s, y, K.z1 - LIJN + d], 0], voor: [(s, y, d) => [s, y, K.z0 + LIJN - d], 0] }, gehad = new Set();
  for (const [naam, [T, as]] of Object.entries(RIJ)) {
    const l = rijen[naam]; for (const [x, z] of l) { const k = x.toFixed(2) + z.toFixed(2); if (!gehad.has(k)) { gehad.add(k); zuil(x, z); zuil(x, z, DEK + .02) } }
    for (let i = 1; i < l.length; i++) { const s0 = l[i - 1][as], s1 = l[i][as]; travee((s, y, d) => T(s0 + s, y, d), s1 - s0) }
    // de galerij loopt door tot in de hoeken; boven de galerij een vlak plafond
    const [s0, s1] = [l[0][as], l.at(-1)[as]], [a, b] = naam === 'rechts' ? [BRON_TOT, K.z1] : as ? [K.z0, K.z1] : [K.x0, K.x1];
    for (const [p, q] of [[a, s0], [s1, b]]) if (q - p > .05) plat(T, p, q, 5.47, DEK - .02, 0, LIJN, hout);
    stuc.push(...vier(T(a, PLAAT + .1, -.05), T(b, PLAAT + .1, -.05), T(b, PLAAT + .1, LIJN), T(a, PLAAT + .1, LIJN)));
    for (const [x, z] of l) { const s = as ? z : x; for (let i = 0; i < 10; i++) { const t = q => [LIJN * (1 - Math.cos(q)) * .98, KAP + .4 + (PLAAT - KAP - .32) * Math.sin(q)], [d0, y0] = t(i / 20 * AS), [d1, y1] = t((i + 1) / 20 * AS); los.push(...vier(T(s - .03, y0, d0), T(s + .03, y0, d0), T(s + .03, y1, d1), T(s - .03, y1, d1)), ...vier(T(s - .012, y0 + .1, d0), T(s - .012, y1 + .1, d1), T(s - .012, y1, d1), T(s - .012, y0, d0))) } } // schoor van de zuil naar de muur
    // hoge boogramen in de muur achter de galerij: daar komt het licht binnen
    if (naam !== 'rechts') for (let i = 1; i < l.length; i++) { const m = (l[i - 1][as] + l[i][as]) / 2, w = Math.min(.62, (l[i][as] - l[i - 1][as]) / 2 - .5); for (const o of l[i][as] - l[i - 1][as] > 2.6 ? [-.72, .72] : [0]) raam((s, y, d) => T(m + o + s, y, LIJN - .02 - d), Math.min(w, .5), DEK + .5, 8.2) }
  }
  function raam(T, w, y0, y1, ruit = 4) { // boograam; w is de halve breedte, y1 de hoogte waar de boog begint
    const N = 12; glas.push(...vier(T(-w, y0, .01), T(w, y0, .01), T(w, y1, .01), T(-w, y1, .01))); for (let i = 0; i < N; i++) { const a = i / N * AS, b = (i + 1) / N * AS; glas.push([T(0, y1, .01), T(w * Math.cos(a), y1 + w * Math.sin(a), .01), T(w * Math.cos(b), y1 + w * Math.sin(b), .01)]); staaf(T, [(w + .03) * Math.cos(a), y1 + (w + .03) * Math.sin(a)], [(w + .03) * Math.cos(b), y1 + (w + .03) * Math.sin(b)], .035, 0, .06) }
    for (const s of [-w - .03, w + .03]) staaf(T, [s, y0], [s, y1], .035, 0, .06); staaf(T, [-w - .1, y0 - .03], [w + .1, y0 - .03], .04, 0, .1); staaf(T, [0, y0], [0, y1 + w], .012, 0, .03, roede); for (let k = 1; k <= ruit; k++) { const y = y0 + (y1 - y0) * k / ruit; staaf(T, [-w, y], [w, y], .01, 0, .03, roede) }
  }

  // ---------- glazen tongewelf met smalle ijzeren spanten
  const cy = 7.8, R = Math.hypot(X1 - 1.68 - cx, 9.45 - cy), h0 = Math.asin((9.45 - cy) / R), hoek = t => h0 + (AS - 2 * h0) * t, op = (r, t, z) => [cx + r * Math.cos(hoek(t)), cy + r * Math.sin(hoek(t)), z], za = K.z0 + 1.68, zb = K.z1 - 1.68;
  const gebogen = (l, t0, t1, z0, z1, r0, r1, m) => { for (let i = 0; i < m; i++) { const p = t0 + (t1 - t0) * i / m, q = t0 + (t1 - t0) * (i + 1) / m; l.push(...vier(op(r0, p, z0), op(r0, q, z0), op(r0, q, z1), op(r0, p, z1))); for (const z of [z0, z1]) l.push(...vier(op(r0, p, z), op(r0, q, z), op(r1, q, z), op(r1, p, z))) } };
  const langs = (l, t, d, z0, z1, r0, r1) => { l.push(...vier(op(r0, t - d, z0), op(r0, t + d, z0), op(r0, t + d, z1), op(r0, t - d, z1))); for (const e of [t - d, t + d]) l.push(...vier(op(r0, e, z0), op(r1, e, z0), op(r1, e, z1), op(r0, e, z1))) };
  const STUC = .075; // onderste strook van het gewelf is dicht; daarboven is alles glas
  for (const [a, b] of [[0, STUC], [1 - STUC, 1]]) for (let i = 0; i < 5; i++) { const p = a + (b - a) * i / 5, q = a + (b - a) * (i + 1) / 5; stuc.push(...vier(op(R, p, za), op(R, q, za), op(R, q, zb), op(R, p, zb))) }
  for (let i = 0; i < 40; i++) { const p = STUC + (1 - 2 * STUC) * i / 40, q = STUC + (1 - 2 * STUC) * (i + 1) / 40; glas.push(...vier(op(R, p, za), op(R, q, za), op(R, q, zb), op(R, p, zb))) }
  const nS = Math.round((zb - za) / 1.42); for (let k = 0; k <= nS; k++) { const z = za + (zb - za) * k / nS; if (Math.abs(z + 7) < .5) continue; gebogen(los, 0, 1, z - .035, z + .035, R - .26, R - .02, 44); gebogen(los, 0, 1, z - .07, z + .07, R - .28, R - .26, 44); if (k < nS) for (const f of [1 / 3, 2 / 3]) { const y = z + (zb - za) / nS * f; gebogen(roede, STUC, 1 - STUC, y - .012, y + .012, R - .06, R, 32) } }
  for (let k = 0; k <= 22; k++) { const t = STUC + (1 - 2 * STUC) * k / 22; langs(k % 11 ? roede : los, t, k % 11 ? .0011 : .003, za, zb, R - (k % 11 ? .07 : .2), R) }
  { // ventilatiekap in de nok, met een opengewerkte rand
    for (const t of [.47, .53]) langs(los, t, .002, za, zb, R - .22, R) }
  // twee gordelbogen met open ringen, naar de boog op de tekening van Hekking; de boog achter het gordijn staat op de foto van de fontein en is apart gemaakt
  for (const z of [BRON_TOT, 10.6]) {
    const r1 = R - .06, r0 = r1 - .62; for (const [a, b] of [[r0, r0 + .05], [r0 + .1, r0 + .13], [r1 - .15, r1 - .12], [r1 - .05, r1]]) gebogen(los, 0, 1, z - .09, z + .09, a, b, 48);
    const mr = (r0 + r1) / 2 - .01, n = Math.round(mr * (AS - 2 * h0) / .4); for (let i = 0; i < n; i++) { const t = hoek((i + .5) / n), c = [cx + mr * Math.cos(t), cy + mr * Math.sin(t)]; kring((s, y, d) => [c[0] + s, c[1] + y, z + d], 0, 0, .185, .035, 16, .05); kring((s, y, d) => [c[0] + s, c[1] + y, z + d], 0, 0, .1, .02, 12, .03) }
  }

  // ---------- kopgevels: onder de galerij de muur, erboven een groot waaierraam met een rand van ronde ruiten
  for (const [z, g] of [[zb, -1], [za, 1]]) {
    const T = (s, y, d) => [cx + s, y, z + g * d], my = PLAAT + .3, r3 = 5.05, r2 = 4.3, r1 = 2.05, r0 = .75, P = (r, h) => [r * Math.cos(h), my + r * Math.sin(h)], N = 48;
    for (let i = 0; i < N; i++) { // gestukte rand tussen raam en gewelf
      const h = i / N, q = (i + 1) / N, A = op(R, h, z), B = op(R, q, z), k = p => { const e = Math.atan2(p[1] - my, p[0] - cx); return T(...P(r3, Math.max(0, Math.min(AS, e))), 0) }; stuc.push(...vier(A, B, k(B), k(A))) }
    for (let i = 0; i < N; i++) { const a = i / N * AS, b = (i + 1) / N * AS; glas.push([T(0, my, .02), T(...P(r3, a), .02), T(...P(r3, b), .02)]); for (const [r, w, d] of [[r3 + .05, .06, .16], [r2, .035, .1], [r2 - .08, .015, .06], [r1, .03, .09], [r1 - .5, .025, .07], [r0, .03, .09]]) staaf(T, P(r, a), P(r, b), w, 0, d) }
    const ringen = (r, m, q) => { for (let i = 0; i < m; i++) kring(T, ...P(r, (i + .5) / m * AS), q, q * .14, 18, .05) }; ringen((r2 + r3) / 2, 21, (r3 - r2) / 2 - .02); ringen(r1 - .25, 13, .2);
    for (let i = 0; i <= 18; i++) { const h = i / 18 * AS; staaf(T, P(r1, h), P(r2, h), .022, 0, .07); if (i < 18) { const m = h + AS / 36; for (let k = 0; k < 6; k++) { const f = q => P(r2 - .42 + .3 * Math.sin(q), m - AS / 36 * Math.cos(q)); staaf(T, f(k / 6 * AS), f((k + 1) / 6 * AS), .014, 0, .05) } } } for (let i = 0; i <= 8; i++) { const h = i / 8 * AS; staaf(T, [0, my], P(r1 - .5, h), .014, 0, .05) } for (const r of [2.7, 3.35]) for (let i = 0; i < N; i++) staaf(T, P(r, i / N * AS), P(r, (i + 1) / N * AS), .008, 0, .03, roede);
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
  const doek = {}, stok = [], knop = [], kleur = (k, ...t) => (doek[k] ||= []).push(...t);
  function vlag(x, z, n, soort, i) { // n: richting de zaal in
    const zij = [-n[1], n[0]], y = PLAAT - .42, L = 2.35, hel = .52, A = [x + n[0] * .2, y, z + n[1] * .2], p = s => [A[0] + n[0] * L * Math.cos(hel) * s, A[1] + L * Math.sin(hel) * s, A[2] + n[1] * L * Math.cos(hel) * s];
    for (let k = 0; k < 6; k++) { const a = k / 3 * AS, b = (k + 1) / 3 * AS, q = (s, h, r) => { const o = p(s); return [o[0] + zij[0] * r * Math.cos(h) - n[0] * Math.sin(hel) * r * Math.sin(h), o[1] + Math.cos(hel) * r * Math.sin(h), o[2] + zij[1] * r * Math.cos(h) - n[1] * Math.sin(hel) * r * Math.sin(h)] }; stok.push(...vier(q(0, a, .024), q(0, b, .024), q(1.02, b, .016), q(1.02, a, .016))); for (const [s0, r0, s1, r1] of [[1.0, .02, 1.02, .05], [1.02, .05, 1.045, .02]]) knop.push(...vier(q(s0, a, r0), q(s0, b, r0), q(s1, b, r1), q(s1, a, r1))) }
    // c: over de breedte van het doek (langs de stok), v: omlaag. Het doek valt in plooien die naar onderen dieper worden en naar elkaar toe trekken.
    const lang = 2.15, D = (c, v) => { const s = .2 + .78 * c, o = p(s), w = v * v * .3 + v * .16, m = p(.59), f = 1 - w, golf = (.03 + .11 * v) * Math.sin(c * 15 + i * 1.7) + .05 * v * Math.sin(c * 6 + v * 3 + i); return [m[0] + (o[0] - m[0]) * f + zij[0] * golf, o[1] + (m[1] - o[1]) * w * .8 - lang * v - .1 * v * Math.sin(c * AS), m[2] + (o[2] - m[2]) * f + zij[1] * golf] };
    const nc = 36, nv = 12, banen = { stad: ['zwart', 'wit', 'rood'], land: ['blauw', 'wit', 'rood'], arnhem: ['blauw'], gelderland: ['blauw', 'goud'] }[soort]; // rood zit bovenaan, dus aan de punt van de stok
    for (let j = 0; j < nc; j++) for (let k = 0; k < nv; k++) kleur(banen[Math.floor(j / nc * banen.length)], ...vier(D(j / nc, k / nv), D((j + 1) / nc, k / nv), D((j + 1) / nc, (k + 1) / nv), D(j / nc, (k + 1) / nv)));
    const W = (c, v, h) => { const q = D(c, v), a = D(c + .01, v), b = D(c, v + .01), N = norm([(a[1] - q[1]) * (b[2] - q[2]) - (a[2] - q[2]) * (b[1] - q[1]), (a[2] - q[2]) * (b[0] - q[0]) - (a[0] - q[0]) * (b[2] - q[2]), (a[0] - q[0]) * (b[1] - q[1]) - (a[1] - q[1]) * (b[0] - q[0])]); return q.map((t, m) => t + N[m] * h) };
    // de adelaar van Arnhem en de leeuwen van Gelderland, aan beide kanten van het doek
    if (VLAGGEN[soort]) Object.entries(VLAGGEN[soort]).forEach(([k, l], laag) => { for (const e of [-1, 1]) for (let q = 0; q < l.length; q += 6) kleur(k, [0, 2, 4].map(m => W(l[q + m] / 1000, l[q + m + 1] / 1000, e * (.012 + .006 * laag)))) });
    if (soort === 'stad') for (const e of [-.012, .012]) { // het stadswapen van Amsterdam in het midden: rood met een zwarte paal en drie witte kruisen
      // de vlag hangt aan de stok, dus het wapen ligt een kwartslag: zijn hoogte loopt over de breedte van het doek
      const veld = (k, x0, x1, y0, y1, h) => { const m = 10; for (let u = 0; u < m; u++) for (let t = 0; t < 4; t++) { const X = q => x0 + (x1 - x0) * q / 4, Y = q => y0 + (y1 - y0) * q / m; kleur(k, ...vier(W(Y(u), X(t), h), W(Y(u + 1), X(t), h), W(Y(u + 1), X(t + 1), h), W(Y(u), X(t + 1), h))) } };
      veld('rood', .37, .63, .33, .67, e); veld('zwart', .45, .55, .33, .67, e * 1.7); for (const c of [.4, .5, .6]) for (const g of [-1, 1]) { const q = (a, b) => W(c + a, .5 + b, e * 2.4), d = .032, t = .009; kleur('wit', ...vier(q(-d, g * -d - t), q(-d, g * -d + t), q(d, g * d + t), q(d, g * d - t))) }
    }
  }
  let nr = 0; const hang = (l, n, sla = () => false) => l.forEach(([x, z], i) => { if (!sla(x, z, i)) vlag(x, z, n, ['land', 'arnhem', 'land', 'gelderland', 'land', 'stad'][nr++ % 6], nr) });
  hang(rijen.rechts, [-1, 0], (x, z, i) => i === rijen.rechts.length - 1); hang(rijen.links, [1, 0], (x, z, i) => !i || i === rijen.links.length - 1); hang(rijen.achter, [0, -1], (x, z, i) => !i || i === rijen.achter.length - 1);
  const KLEUR = { rood: '#a8322c', wit: '#e9e2d0', blauw: '#2f4a7c', zwart: '#26221f', goud: '#c99b35' }; for (const [k, t] of Object.entries(doek)) vlak(t, KLEUR[k], 3, .95, { vlag: true }); vlak(stok, '#6b4a2a', 3, .6); vlak(knop, '#c79a3c', 0, .35, { metaal: .85 });

  vlak(ijzer, '#dacfb8', 3, .55, { N: ijzerN }); vlak(los, '#d5c9b0', 3, .55); vlak(donker, '#b8a684', 3, .8); vlak(stuc, '#e6dcc8', 3, .9); vlak(glas, '#e8ecec', 4); vlak(roede, '#8d8672', 3, .6); vlak(hout, '#cbbb9b', 3, .8);
  return { palen: [...gehad].length ? Object.values(rijen).flat() : [] };
}
