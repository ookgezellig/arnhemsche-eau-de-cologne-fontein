// Bezoekers van de zaal, in de kleding van 1875 en 1876. Alles is hier berekend; er is geen bestaand persoon nagemaakt.
// Vormen en kleuren naar modeplaten uit 1876. Welke figuur welk voorbeeld heeft, staat in zaaluitleg.js en in BRONNEN.md.
// Maten in meters. Een figuur staat op (0,0,0) en kijkt naar +z.
export const hex = h => [1, 3, 5].map(i => (parseInt(h.slice(i, i + 2), 16) / 255) ** 2.2), mix = (a, b, t) => a + (b - a) * t, TAU = 2 * Math.PI;
const HUID = '#d9ab8a', WIT = '#efe9dd', ZWART = '#1e1c1f';

export class Vorm {
  constructor() { this.P = []; this.K = []; this.I = [] }
  // vel tussen ringen: elke ring is een functie van de hoek die een punt geeft
  vel(m, n, f, kleur, open = false) {
    const r = []; for (let j = 0; j <= m; j++) { const l = []; for (let i = 0; i <= n; i++) l.push(f(j / m, i / n * TAU)); r.push(l) }
    const N = r.map((l, j) => l.map((_, i) => { const a = r[Math.min(m, j + 1)][i], b = r[Math.max(0, j - 1)][i], c = l[i === n ? (open ? n : 1) : i + 1], d = l[i === 0 ? (open ? 0 : n - 1) : i - 1], u = a.map((v, k) => v - b[k]), w = c.map((v, k) => v - d[k]), q = [w[1] * u[2] - w[2] * u[1], w[2] * u[0] - w[0] * u[2], w[0] * u[1] - w[1] * u[0]], g = Math.hypot(...q) || 1; return q.map(v => v / g) }));
    const k = typeof kleur === 'function' ? kleur : (c => () => c)(hex(kleur));
    const b0 = this.P.length / 6; for (let j = 0; j <= m; j++) for (let i = 0; i <= n; i++) { this.P.push(...r[j][i], ...N[j][i]); this.K.push(...k(j / m, i / n * TAU)); if (j < m && i < n) { const q = b0 + j * (n + 1) + i; this.I.push(q, q + 1, q + n + 2, q, q + n + 2, q + n + 1) } }
  }
  // draaivorm langs y: ringen [y, rx, rz, midden z, midden x]; plooi: diepte en aantal; schuin: de zoom hangt voor lager dan achter
  lijf(ringen, kleur, { plooi = 0, aantal = 18, schuin = 0, n = 40, m = 4, begin = 1, vorm = 1 } = {}) {
    const L = ringen.length - 1; this.vel(L * m, n, (t, h) => {
      const q = Math.min(L - 1e-6, t * L), i = q | 0, f = q - i, g = (a, b, c, d) => .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3), R = k => ringen[Math.max(0, Math.min(L, k))], [y, rx, rz, z, x] = [0, 1, 2, 3, 4].map(k => vorm ? g(R(i - 1)[k] ?? 0, R(i)[k] ?? 0, R(i + 1)[k] ?? 0, R(i + 2)[k] ?? 0) : mix(R(i)[k] ?? 0, R(i + 1)[k] ?? 0, f));
      const d = 1 + plooi * Math.sin(h * aantal + 1.3 * Math.sin(h * 3)) * Math.min(1, t * begin); return [x + rx * d * Math.sin(h), y + schuin * Math.cos(h) * t, z + rz * d * Math.cos(h)] }, kleur);
  }
  bol([x, y, z], [a, b, c], kleur, n = 18, m = 12, kantel = 0) { const s = Math.sin(kantel), k = Math.cos(kantel); this.vel(m, n, (t, h) => { const v = (t - .5) * Math.PI, r = Math.cos(v), Y = -b * Math.sin(v), Z = c * r * Math.cos(h); return [x + a * r * Math.sin(h), y + Y * k - Z * s, z + Y * s + Z * k] }, kleur) }
  buis(pad, kleur, n = 12, m = 5) { // pad: [x, y, z, straal]
    const L = pad.length - 1, p = t => { const q = Math.min(L - 1e-6, Math.max(0, t) * L), i = q | 0, f = q - i, R = k => pad[Math.max(0, Math.min(L, k))]; return [0, 1, 2, 3].map(k => { const [a, b, c, d] = [R(i - 1)[k], R(i)[k], R(i + 1)[k], R(i + 2)[k]]; return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3) }) };
    this.vel(L * m, n, (t, h) => { const a = p(t - .02), b = p(t + .02), o = p(t), d = [0, 1, 2].map(i => b[i] - a[i]), l = Math.hypot(...d) || 1, e = d.map(v => v / l), op = Math.abs(e[1]) > .9 ? [0, 0, 1] : [0, 1, 0], u = [op[1] * e[2] - op[2] * e[1], op[2] * e[0] - op[0] * e[2], op[0] * e[1] - op[1] * e[0]], g = Math.hypot(...u), U = u.map(v => v / g), V = [e[1] * U[2] - e[2] * U[1], e[2] * U[0] - e[0] * U[2], e[0] * U[1] - e[1] * U[0]]; return [0, 1, 2].map(i => o[i] + o[3] * (Math.sin(h) * U[i] - Math.cos(h) * V[i])) }, kleur);
    { const a = pad[0]; if (a[3] > .03) this.bol(a, [a[3], a[3], a[3]], kleur, 12, 8) } const e = pad[L]; if (e[3] > .012) this.bol(e, [e[3], e[3], e[3]], kleur, 10, 6);
  }
  kantel(a, [, y0, z0]) { const c = Math.cos(a), s = Math.sin(a), P = this.P; for (let i = 0; i < P.length; i += 6) { const y = P[i + 1] - y0, z = P[i + 2] - z0, e = P[i + 4], f = P[i + 5]; P[i + 1] = y0 + y * c - z * s; P[i + 2] = z0 + y * s + z * c; P[i + 4] = e * c - f * s; P[i + 5] = e * s + f * c } return this }
  // hoofd voorover: alles boven de hals draait mee, met een zachte overgang
  buig(a, hals) { const P = this.P; for (let i = 0; i < P.length; i += 6) { const f = Math.max(0, Math.min(1, (P[i + 1] - hals) / .07)); if (!f) continue; const c = Math.cos(a * f), s = Math.sin(a * f), y = P[i + 1] - hals, z = P[i + 2], e = P[i + 4], g = P[i + 5]; P[i + 1] = hals + y * c - z * s; P[i + 2] = y * s + z * c; P[i + 4] = e * c - g * s; P[i + 5] = e * s + g * c } return this }
  voeg(v, { x = 0, y = 0, z = 0, hoek = 0, maat = 1 } = {}) { const c = Math.cos(hoek), s = Math.sin(hoek), b0 = this.P.length / 6; for (const i of v.I) this.I.push(b0 + i); for (let i = 0; i < v.P.length; i += 6) { const [a, b, d, e, f, g] = [v.P[i], v.P[i + 1], v.P[i + 2], v.P[i + 3], v.P[i + 4], v.P[i + 5]]; this.P.push(x + maat * (a * c + d * s), y + maat * b, z + maat * (d * c - a * s), e * c + g * s, f, g * c - e * s) } for (const k of v.K) this.K.push(k); return this }
}

function hoofd(v, y, { haar = '#4a3020', s = 1, knik = 0, z = .01 } = {}) { // y: kin
  v.bol([0, y + .105 * s, z], [.071 * s, .108 * s, .088 * s], HUID, 20, 14, knik); v.bol([0, y + .098 * s, z + .09 * s], [.012 * s, .018 * s, .017 * s], HUID, 8, 6);
  for (const k of [-1, 1]) { v.bol([k * .026 * s, y + .122 * s, z + .078 * s], [.0085 * s, .006 * s, .006 * s], '#2a211c', 8, 5); v.bol([k * .071 * s, y + .1 * s, z - .004], [.01 * s, .024 * s, .016 * s], HUID, 8, 6) }
  v.bol([0, y + .062 * s, z + .078 * s], [.018 * s, .005 * s, .008 * s], '#a8614f', 8, 5); v.bol([0, y + .132 * s, z - .022 * s], [.078 * s, .098 * s, .087 * s], haar, 20, 12, knik - .25);
}
// arm van schouder naar hand; wijst: gestrekt vooruit, licht omhoog
function arm(v, k, { y, br, kleur, stand = 'los', dik = .043, hand = HUID, manchet = WIT, s = 1 }) {
  const P = { leuning: [[k * br, y, 0], [k * (br + .09), y - .09 * s, .07], [k * (br + .17), y + .03 * s, .2]], leun: [[k * br, y, 0], [k * (br + .1), y - .24 * s, .1], [k * .14, .985, .29]], los: [[k * br, y, 0], [k * (br + .055) * 1, y - .27 * s, -.015], [k * (br + .02), y - .5 * s, .075 * s]], samen: [[k * br, y, 0], [k * (br + .07), y - .27 * s, .01], [k * .035, y - .34 * s, .19 * s]], wijst: [[k * br, y, 0], [k * (br + .05), y - .035 * s, .25 * s], [k * (br - .02), y + .075 * s, .5 * s]], arm: [[k * br, y, 0], [k * (br + .09), y - .25 * s, .0], [k * (br + .05), y - .245 * s, .2 * s]], duw: [[k * br, y, 0], [k * (br + .06), y - .24 * s, .04], [k * .17, y - .36 * s, .29 * s]], omhoog: [[k * br, y, 0], [k * (br + .07), y + .16 * s, .05], [k * (br + .05), y + .4 * s, .09]], kin: [[k * br, y, 0], [k * (br + .05), y - .26 * s, .07], [k * .03, y - .0 * s, .15 * s]] }[stand];
  const d = dik * s, [a, b, c] = P, m = (p, q, t) => p.map((w, i) => mix(w, q[i], t)); v.buis([[...a, d * 1.25], [...m(a, b, .5), d * 1.12], [...b, d], [...m(b, c, .55), d * .82], [...m(b, c, .9), d * .72]], kleur, 14, 4);
  v.buis([[...m(b, c, .87), d * .82], [...m(b, c, .96), d * .8]], manchet, 12, 2); const e = m(b, c, 1.1); v.bol(m(b, c, 1.05), [.03 * s, .034 * s, .034 * s], hand, 10, 8); if (stand === 'wijst') v.buis([[...m(b, c, 1.05), .011 * s], [...m(b, c, 1.28), .008 * s]], hand, 8, 2); return e;
}

export function vrouw({ japon = '#4b2f45', tunica = japon, onder = japon, strik = japon, mouw = japon, bies = '#cbb79a', hoed = '#2b2430', haar = '#4a3020', links = 'los', rechts = 'los', veer = '#cdb893', maat = 1 } = {}) {
  const v = new Vorm();
  // japon van omstreeks 1876: van voren vrij recht, het volle achter en laag, met een kleine sleep
  const ROK = [[1.03, .118, .1, 0], [.95, .17, .16, -.03], [.78, .205, .235, -.075], [.55, .235, .27, -.085], [.33, .27, .32, -.1], [.12, .315, .4, -.16], [.012, .345, .47, -.215]];
  const rok = (y, d) => { let i = 1; while (i < 6 && y < ROK[i][0]) i++; const [a, b] = [ROK[i - 1], ROK[i]], t = (a[0] - y) / (a[0] - b[0]); return [y, mix(a[1], b[1], t) + d, mix(a[2], b[2], t) + d, mix(a[3], b[3], t)] };
  v.lijf(ROK, onder, { plooi: .035, aantal: 26, begin: 1.4, n: 80 });
  for (const y of [.115, .225, .335]) v.lijf([rok(y + .035, -.012), rok(y + .02, .008), rok(y - .035, .022), rok(Math.max(.008, y - .1), .034)], onder, { plooi: .04, aantal: 44, begin: 1.5, n: 176, m: 2 }); // geplooide stroken
  v.lijf([[1.035, .121, .104, 0], [.94, .185, .185, -.04], [.8, .228, .268, -.09], [.66, .262, .312, -.097], [.6, .28, .336, -.097]], tunica, { plooi: .04, aantal: 11, schuin: -.13, begin: 1.2, n: 70 }); // opgenomen tunica
  v.lijf([[.632, .28, .334, -.097], [.625, .291, .347, -.097], [.6, .299, .358, -.097], [.565, .296, .354, -.097]], bies, { schuin: -.13, n: 60, m: 2, plooi: .02, aantal: 40 });
  for (const k of [-1, 1]) { v.bol([k * .066, .935, -.235], [.07, .042, .035], strik, 14, 10); v.buis([[k * .015, .92, -.262, .02], [k * .04, .8, -.325, .028], [k * .05, .69, -.36, .03]], strik, 10, 4) } v.bol([0, .935, -.262], [.024, .03, .022], strik, 10, 8); // strik op de queue
  v.lijf([[.955, .15, .13, .0], [1.03, .118, .101, .004], [1.12, .13, .112, .012], [1.23, .15, .128, .022], [1.33, .155, .108, .008], [1.395, .125, .078, -.004], [1.43, .058, .056, -.002], [1.475, .046, .046, .002]], japon, { n: 36 });
  v.lijf([[1.425, .06, .058, 0], [1.455, .056, .055, 0], [1.482, .06, .06, .002]], WIT, { plooi: .07, aantal: 20, n: 60, m: 2 }); for (let i = 0; i < 7; i++) v.bol([0, 1.04 + i * .052, .108 + .034 * Math.sin((i + .6) / 7.4 * Math.PI)], [.008, .008, .006], bies, 8, 5);
  for (const [k, h] of [[1, links], [-1, rechts]]) arm(v, k, { y: 1.352, br: .148, kleur: mouw, stand: h, dik: .04 });
  hoofd(v, 1.468, { haar }); v.bol([0, 1.6, -.095], [.055, .07, .05], haar); v.bol([0, 1.535, -.1], [.045, .07, .038], haar); for (const k of [-1, 1]) v.buis([[k * .028, 1.52, -.11, .016], [k * .034, 1.44, -.118, .015], [k * .03, 1.37, -.112, .008]], haar, 8, 4);
  v.lijf([[1.672, .115, .125, .03], [1.678, .1, .112, .028], [1.69, .07, .078, .02], [1.735, .062, .068, .012], [1.75, .03, .034, .01]], hoed, { n: 30 }); v.lijf([[1.69, .074, .083, .02], [1.712, .071, .08, .017]], bies, { n: 28, m: 2 }); if (veer) v.buis([[.055, 1.7, .03, .014], [.07, 1.76, -.02, .024], [.06, 1.74, -.1, .02], [.05, 1.68, -.15, .006]], veer, 10, 5);
  return maat === 1 ? v : new Vorm().voeg(v, { maat });
}

export function man({ jas = '#26262c', broek = '#5b574f', vest = '#8a7a5c', hoed = 'hoog', haar = '#3a2a1e', baard = 1, bol = '#4f5e55', links = 'los', rechts = 'los', kort = false, maat = 1, stok = false } = {}) {
  const v = new Vorm(), zoom = kort ? .72 : .52;
  for (const k of [-1, 1]) { v.buis([[k * .078, .92, -.01, .088], [k * .083, .7, 0, .078], [k * .085, .48, .008, .064], [k * .086, .26, -.004, .057], [k * .088, .06, -.004, .058]], broek, 16, 4); v.bol([k * .095, .038, .05], [.046, .04, .125], ZWART, 14, 8) }
  v.lijf([[1.04, .163, .128, -.005], [.92, .18, .15, -.012], [.76, .192, .165, -.018], [zoom, .21, .18, -.024], [zoom - .01, .2, .17, -.024]], jas, { plooi: .012, aantal: 7, n: 44 });
  v.lijf([[1.02, .165, .13, -.005], [1.14, .172, .132, 0], [1.28, .19, .137, .004], [1.4, .197, .115, -.004], [1.468, .15, .085, -.01], [1.5, .075, .07, -.008], [1.515, .06, .06, -.004]], jas, { n: 44 });
  v.bol([0, 1.33, .098], [.05, .115, .038], WIT, 14, 10); v.bol([0, 1.245, .108], [.052, .065, .026], vest, 12, 8); for (const k of [-1, 1]) v.buis([[k * .062, 1.49, .045, .02], [k * .062, 1.4, .108, .022], [k * .022, 1.24, .138, .011]], jas, 8, 4); v.bol([0, 1.462, .072], [.036, .017, .014], ZWART, 10, 6);
  v.lijf([[1.49, .056, .056, 0], [1.545, .055, .055, .003]], WIT, { n: 24, m: 2 }); for (const [k, h] of [[1, links], [-1, rechts]]) { const e = arm(v, k, { y: 1.42, br: .19, kleur: jas, stand: h, dik: .052 }); if (stok && k === 1) v.buis([[e[0], e[1] + .06, e[2], .011], [e[0] + .02, .4, e[2] + .05, .01], [e[0] + .03, .01, e[2] + .08, .008]], '#3b2415', 8, 2) }
  hoofd(v, 1.54, { haar, s: 1.04 }); if (baard) { v.bol([0, 1.578, .052], [.056, .058, .048], haar, 14, 10); v.bol([0, 1.607, .09], [.036, .012, .014], haar, 10, 6) } else v.bol([0, 1.609, .091], [.038, .011, .013], haar, 10, 6);
  if (hoed === 'hoog') { v.lijf([[1.705, .128, .148, .004], [1.697, .118, .138, .004], [1.712, .088, .104, .002], [1.76, .084, .1, 0], [1.84, .088, .104, 0], [1.862, .09, .106, 0], [1.866, .04, .05, 0]], ZWART, { n: 32, vorm: 0 }); v.lijf([[1.715, .0905, .1065, .002], [1.742, .0875, .1035, .001]], '#3a363c', { n: 30, m: 1 }) }
  else if (hoed === 'bol') { v.lijf([[1.71, .118, .138, .004], [1.7, .11, .13, .004], [1.712, .09, .106, .002], [1.76, .09, .105, 0], [1.8, .068, .08, 0], [1.818, .02, .024, 0]], bol, { n: 32 }); v.lijf([[1.716, .0925, .1085, .002], [1.738, .0925, .1085, .001]], ZWART, { n: 30, m: 1 }) }
  return maat === 1 ? v : new Vorm().voeg(v, { maat });
}

export function kind({ meisje = true, kleur = meisje ? '#a94a45' : '#2f3f5c', bies = '#e6dcc8', hoed = '#c9ad72', broek = '#4a4640', pet = kleur, haar = '#7a5531', links = 'los', rechts = 'los', maat = 1, afstap = false } = {}) { // ongeveer 1,18 m; afstap: de linkervoet gaat een tree omlaag
  const v = new Vorm(), B = (k, [x, y, z, ...r]) => { if (!afstap) return [x, y, z, ...r]; const t = Math.max(0, 1 - y / .5), g = Math.sin(t * Math.PI); return k > 0 ? [x, y - .05 * t, z + .17 * t + .05 * g, ...r] : [x, y + .07 * t, z - .03 * t + .08 * g, ...r] };
  for (const k of [-1, 1]) { v.buis([[k * .055, .5, 0, .05], [k * .056, .34, .004, .043], [k * .057, .2, -.002, .041], [k * .058, .05, 0, .034]].map(p => B(k, p)), meisje ? WIT : '#37302b', 12, 4); v.buis([[k * .058, .15, 0, .043], [k * .06, .04, 0, .039]].map(p => B(k, p)), ZWART, 12, 2); v.bol(B(k, [k * .062, .03, .032]), [.033, .03, .08], ZWART, 12, 7) }
  if (meisje) { v.lijf([[.66, .105, .09, 0], [.56, .15, .145, -.015], [.44, .19, .195, -.03], [.36, .205, .215, -.035]], kleur, { plooi: .06, aantal: 20, n: 80, begin: 1.6 }); v.lijf([[.43, .21, .216, -.031], [.35, .226, .237, -.036]], bies, { plooi: .06, aantal: 20, n: 80, m: 2, begin: 50 }); v.lijf([[.7, .113, .098, 0], [.655, .118, .104, 0]], bies, { n: 28, m: 1 }); v.bol([0, .63, -.125], [.09, .055, .035], bies) }
  else { v.lijf([[.68, .118, .1, 0], [.56, .13, .115, 0], [.5, .134, .118, 0]], kleur, { n: 30 }); for (const k of [-1, 1]) v.buis([[k * .056, .56, 0, .065], [k * .062, .42, .004, .066], [k * .062, .33, 0, .05]], broek, 12, 4) }
  v.lijf([[.64, .106, .09, 0], [.76, .118, .098, .004], [.86, .125, .09, .002], [.92, .09, .066, 0], [.95, .042, .042, 0], [.985, .038, .038, 0]], kleur, { n: 30 }); v.lijf([[.945, .05, .05, 0], [.92, .11, .09, 0], [.895, .125, .1, 0]], bies, { n: 30, m: 2 });
  for (const [k, h] of [[1, links], [-1, rechts]]) arm(v, k, { y: .888, br: .118, kleur, stand: h, dik: .037, s: .72 });
  hoofd(v, .965, { haar, s: .9 }); if (meisje) v.bol([0, 1.0, -.07], [.066, .115, .04], haar);
  v.lijf(meisje ? [[1.132, .135, .145, -.004], [1.14, .1, .11, -.006], [1.152, .078, .087, -.008], [1.19, .066, .074, -.01], [1.205, .02, .022, -.01]] : [[1.12, .082, .09, .0], [1.15, .09, .1, -.004], [1.178, .06, .07, -.004], [1.186, .02, .02, 0]], meisje ? hoed : pet, { n: 28 }); if (meisje) { v.lijf([[1.152, .081, .09, -.008], [1.172, .075, .083, -.009]], kleur, { n: 26, m: 1 }); v.buis([[.0, 1.15, -.095, .012], [.02, 1.08, -.13, .012], [.03, .98, -.13, .005]], kleur, 8, 4) }
  return maat === 1 ? v : new Vorm().voeg(v, { maat });
}

// Naar het wagentje uit 1870 in het Science Museum, objectnummer 1935-157: 1,15 m lang, 0,75 m breed en 0,97 m hoog. De maten van de losse delen zijn geschat van de foto.
export function kinderwagen({ leer = '#2b3632', zit = '#66503f', hout = '#3b2a25', lak = '#6b2128', kap = '#cfb795', franje = '#8f7448', koper = '#b28c4a' } = {}) {
  const v = new Vorm(), M = Math.sign, W = (a, p) => M(a) * Math.abs(a) ** p;
  // een gestoffeerd deel: rechthoekige doorsneden [z, midden x, midden y, halve breedte, halve hoogte] achter elkaar, met afgeronde hoeken
  const veeg = (l, kleur, p = .32, n = 28) => { const L = l.length - 1, c = (t, k) => { const q = Math.min(L - 1e-6, t * L), i = q | 0, f = q - i, R = e => l[Math.max(0, Math.min(L, e))][k], [a, b, d, e] = [R(i - 1), R(i), R(i + 1), R(i + 2)]; return .5 * (2 * b + (d - a) * f + (2 * a - 5 * b + 4 * d - e) * f * f + (3 * b - a - 3 * d + e) * f ** 3) }; v.vel(L * 3, n, (t, h) => [c(t, 1) + c(t, 3) * W(Math.sin(h), p), c(t, 2) + c(t, 4) * W(Math.cos(h), p), c(t, 0)], kleur); for (const e of [0, 1]) v.vel(1, n, (t, h) => { const s = e ? 1 - t : t; return [c(e, 1) + s * c(e, 3) * W(Math.sin(h), p), c(e, 2) + s * c(e, 4) * W(Math.cos(h), p), c(e, 0)] }, kleur) };
  const wiel = (x, z, r, n, d) => { v.vel(36, 8, (t, h) => { const a = t * TAU; return [x + d * Math.cos(h), r + (r - .012 + .012 * Math.sin(h)) * Math.sin(a), z + (r - .012 + .012 * Math.sin(h)) * Math.cos(a)] }, hout); v.buis([[x - .035, r, z, .026], [x + .035, r, z, .026]], hout, 12, 2); for (const k of [-1, 1]) v.buis([[x + k * .03, r, z, .017], [x + k * .045, r, z, .016]], koper, 12, 1); for (let i = 0; i < n; i++) { const a = (i + .5) / n * TAU; v.buis([[x, r + .02 * Math.sin(a), z + .02 * Math.cos(a), .009], [x, r + (r - .014) * Math.sin(a), z + (r - .014) * Math.cos(a), .007]], hout, 6, 1) } };
  for (const k of [-1, 1]) wiel(k * .335, -.1, .25, 10, .014); wiel(0, .42, .15, 8, .012); v.buis([[-.335, .25, -.1, .013], [.335, .25, -.1, .013]], ZWART, 8, 1);
  for (const k of [-1, 1]) { v.buis([[k * .2, .25, -.1, .011], [k * .2, .33, -.17, .01], [k * .2, .4, -.1, .01]], ZWART, 8, 4); v.buis([[k * .035, .15, .42, .01], [k * .04, .3, .4, .01], [k * .05, .37, .33, .01]], ZWART, 8, 3) } // veren en vork
  // bodem en zijkanten: hoog bij de zitting, dan in een zwierige bocht omlaag en vooraan weer iets op
  const bodem = [[-.36, .44, .03], [-.2, .43, .035], [0, .41, .035], [.12, .375, .03], [.28, .36, .025], [.44, .395, .022]]; veeg(bodem.map(([z, y, h]) => [z, 0, y, .235, h]), leer);
  const rand = [[-.38, .64], [-.24, .655], [-.1, .63], [0, .575], [.09, .47], [.18, .415], [.3, .4], [.42, .425], [.47, .45]], laag = z => { let i = 1; while (i < 5 && z > bodem[i][0]) i++; const [a, b] = [bodem[i - 1], bodem[i]], f = Math.max(0, Math.min(1, (z - a[0]) / (b[0] - a[0]))); return mix(a[1], b[1], f) - .02 };
  for (const k of [-1, 1]) { veeg(rand.map(([z, y]) => [z, k * .25, (y + laag(z)) / 2, .02, (y - laag(z)) / 2]), leer); veeg(rand.map(([z, y]) => [z, k * .25, y, .034, .017]), leer, .7); v.buis(rand.map(([z, y]) => [k * .274, y - .035, z, .006]), lak, 8, 3); v.buis(rand.map(([z]) => [k * .272, laag(z) + .012, z, .008]), lak, 8, 3);
    veeg([[-.37, .535, .02], [-.25, .545, .012], [-.1, .548, .012], [.04, .525, .012], [.13, .46, .012], [.16, .38, .012]].map(([z, y, h]) => [z, k * .335, y, .05, h]), hout, .6); v.buis([[k * .335, .54, -.12, .008], [k * .25, .47, -.12, .008]], ZWART, 6, 1) } // spatborden
  veeg([[-.31, .5, .035], [-.16, .505, .045], [-.03, .495, .035]].map(([z, y, h]) => [z, 0, y, .22, h]), zit); veeg([[.1, .425, .035], [.24, .435, .045], [.4, .455, .035]].map(([z, y, h]) => [z, 0, y, .21, h]), leer); veeg([[.115, .455, .02], [.24, .47, .025], [.385, .485, .02]].map(([z, y, h]) => [z, 0, y, .195, h]), zit); // twee kussens
  v.vel(12, 28, (t, h) => { const y = .47 + .37 * t, b = 1 - .12 * t ** 4; return [.235 * b * W(Math.sin(h), .4), y + (t === 1 ? .012 : 0), -.335 - .09 * t + .035 * W(Math.cos(h), .5)] }, leer); v.bol([0, .845, -.427], [.205, .022, .038], leer, 20, 8); // rugleuning
  // vouwkap van licht doek: plooien tussen de baleinen, met franje langs de randen
  const K = (u, a, e = 1) => { const c = Math.max(0, Math.cos(u)), R = (.31 - .012 * Math.abs(Math.sin((a - .15) / 1.95 * Math.PI * 4))) * e; return [.262 * W(Math.sin(u), .55), .655 + R * c ** .42 * Math.sin(a), -.31 - R * c ** .42 * Math.cos(a)] };
  v.vel(40, 28, (t, h) => K((h / TAU - .5) * Math.PI, .15 + t * 1.95), kap, true); for (const a of [.15, .64, 1.13, 1.61, 2.1]) v.buis(Array.from({ length: 13 }, (_, i) => [...K((i / 12 - .5) * Math.PI * .98, a, 1.012), .0055]), franje, 6, 2);
  for (const a of [.15, 2.1]) for (let i = 0; i < 46; i++) { const [x, y, z] = K(((i + .5) / 46 - .5) * Math.PI * .96, a, 1.01), l = .065 + .02 * Math.sin(i * 7.3); v.buis([[x, y, z, .005], [x * 1.01, y - l * .6, z, .0045], [x * 1.01, y - l, z + .006 * Math.sin(i * 3), .002]], franje, 5, 1) }
  for (const k of [-1, 1]) v.buis([[k * .2, .6, -.39, .011], [k * .21, .8, -.47, .011], [k * .21, .925, -.53, .011], [k * .2, .955, -.58, .011]], ZWART, 8, 4); v.buis([[-.22, .955, -.58, .015], [.22, .955, -.58, .015]], hout, 10, 1); // duwstang
  // het kindje is bedacht
  v.lijf([[.52, .1, .1, -.17], [.6, .105, .09, -.2], [.7, .085, .07, -.22], [.745, .035, .035, -.22]], WIT, { n: 24 }); v.bol([0, .55, -.05], [.12, .05, .13], '#8e4a4a', 18, 10); v.bol([0, .81, -.2], [.06, .068, .062], HUID, 16, 12); v.bol([0, .83, -.222], [.073, .075, .068], WIT, 16, 12, -.3); for (const k of [-1, 1]) { v.bol([k * .022, .817, -.144], [.007, .006, .005], '#2a211c', 8, 5); v.buis([[k * .085, .685, -.21, .028], [k * .11, .61, -.14, .025], [k * .045, .6, -.06, .022]], WIT, 10, 3); v.bol([k * .04, .6, -.045], [.02, .018, .022], HUID, 8, 6) }
  return v;
}

// voeg figuren samen; wie: de naam in zaaluitleg.js, plek: waar elke figuur staat, zodat je haar los kunt aanwijzen
const samen = (...l) => { const v = new Vorm(); v.figuren = l.map(([d, p, wie]) => { const van = v.I.length; v.voeg(d, p); return { wie, x: p.x || 0, z: p.z || 0, hoek: p.hoek || 0, van, n: v.I.length - van } }); return v }, een = (d, wie) => samen([d, {}, wie]);
const PAARS = { japon: '#4a2656', tunica: '#54305f', onder: '#6d4a80', mouw: '#76578a', strik: '#5f3b70', bies: '#8b6d9c', hoed: '#b98a5a', veer: '#ece5d8', haar: '#8a6a48' }, ROOD = { kleur: '#9c2f36', bies: '#b04248', hoed: '#2e2a2a', haar: '#c7a566' }, CREME = { japon: '#d8cdb2', tunica: '#d8cdb2', onder: '#d3c7aa', mouw: '#d8cdb2', strik: '#8a2830', bies: '#8a2830', hoed: '#d9d2c0', veer: '#9c2f38', haar: '#2b1d17' };
const HOED = { links: 'arm', japon: '#7fa3a6', tunica: '#8db3b5', bies: '#5d7f83', hoed: '#e6e0d4', veer: '#f0ebe0', haar: '#6b4326' };
// blad: kijkt naar dat bericht aan de muur, op afstand ver en opzij verschoven. Anders een vaste plek: x, z en het punt waar de figuur naar kijkt.
export const maakBezoekers = () => [
  { blad: 2, opzij: -.25, ver: 1.5, maak: () => samen([man({ jas: '#23242b', rechts: 'arm', stok: true }), { x: -.27 }, 'hoge_hoed'], [vrouw(HOED), { x: .28 }, 'mode_blauw']) },
  { blad: 3, opzij: .1, ver: 1.35, maak: () => een(vrouw({ ...PAARS, rechts: 'kin' }), 'gracieuse_paars') },
  { blad: 5, opzij: -.2, ver: 1.4, maak: () => een(man({ jas: '#4a3c2f', broek: '#6a6152', hoed: 'bol', kort: true, links: 'samen', rechts: 'samen', haar: '#6b4a2c' }), 'bolhoed') },
  { blad: 8, opzij: 0, ver: 1.5, maak: () => samen([vrouw({ japon: '#2f5a55', tunica: '#38665f', onder: '#33605a', bies: '#bccabd', strik: '#2b504c', hoed: '#cfcab8', veer: '#e8e4d8', haar: '#4a3222' }), { x: -.25 }, 'mode_groen'], [kind(ROOD), { x: .3, z: .1 }, 'monitore_meisje']) },
  { blad: 10, opzij: .2, ver: 1.4, maak: () => een(man({ jas: '#2b2a30', broek: '#4f4a45', haar: '#8d8a86', rechts: 'wijst', links: 'los' }), 'hoge_hoed') },
  { blad: 12, opzij: -.1, ver: 1.45, maak: () => samen([vrouw({ japon: '#a58a7c', tunica: '#a98f80', onder: '#6b4a3c', strik: '#8a6a5c', bies: '#6e4d3f', hoed: '#8e2f38', veer: '#e6ddd0', haar: '#2b1d15', links: 'samen', rechts: 'samen' }), { x: -.3 }, 'mode_bruin'], [vrouw(CREME), { x: .32, hoek: -.35 }, 'mode_creme']) },
  { blad: 18, opzij: .15, ver: 1.6, maak: () => samen([man({ jas: '#33302f', broek: '#77705f', hoed: 'bol', baard: 0, haar: '#4b2f1b' }), {}, 'bolhoed'], [kind({ meisje: false, kleur: '#6e5338', broek: '#5e462f', pet: '#4a3b2c', bies: '#efe9dd', haar: '#4b3322' }), { x: .48, z: .12 }, 'monitore_jongen']) },
  // bij de fontein
  { x: -5.9, z: 1.7, naar: [0, .3], maak: () => samen([vrouw({ japon: '#4f4c49', tunica: '#57534f', onder: '#75583a', strik: '#45423f', bies: '#3a3735', hoed: '#2c2828', veer: '#a8323c', haar: '#5a3a22', links: 'duw', rechts: 'duw' }), {}, 'monitore_moeder'], [kinderwagen(), { z: .885 }, 'kinderwagen']) },
  { x: -4.6, z: -.15, naar: [0, 0], maak: () => samen([man({ jas: '#27272e', links: 'wijst', haar: '#2a1c13' }), { x: -.05 }, 'hoge_hoed'], [kind({ meisje: false, kleur: '#8291a3', broek: '#8291a3', bies: '#2b2836', rechts: 'wijst', haar: '#2f221a' }), { x: .5, z: .1 }, 'mode_matroos']) },
  { x: .5, z: 6.7, naar: [.3, 0], maak: () => samen([vrouw({ japon: '#3d6a5c', tunica: '#456f5f', onder: '#3a6457', strik: '#8d9a58', mouw: '#8d9a58', bies: '#97a35f', hoed: '#8fa46a', haar: '#8a7f78', rechts: 'arm', veer: '#5f8f88' }), { x: .27 }, 'gracieuse_groen'], [man({ jas: '#3a3431', broek: '#6b6557', haar: '#5b3b22', links: 'arm' }), { x: -.28 }, 'hoge_hoed']) },
  { x: 1.2, z: 4, naar: [0, 0], maak: () => een(kind({ kleur: '#93b0d2', bies: '#aac3e0', hoed: '#dfe5ea', haar: '#a9793f', links: 'wijst', maat: .95 }), 'mode_meisje') },
  // op de galerij, met de handen op de leuning. Op twee foto's van Wegner en Mottu leunt daar ook iemand over de balustrade. langs: plek langs de muur
  { galerij: 'links', langs: 1.05, maak: () => een(man({ jas: '#2a2930', broek: '#57524a', haar: '#4a3524', links: 'leun', rechts: 'leun' }).buig(.42, 1.5), 'hoge_hoed') },
  { galerij: 'links', langs: 3.6, maak: () => samen([vrouw({ ...HOED, links: 'leun', rechts: 'leun' }).buig(.42, 1.44), { x: .36 }, 'mode_blauw'], [man({ jas: '#463a30', broek: '#6a6152', hoed: 'bol', haar: '#5b3f28', links: 'los', rechts: 'leun' }).buig(.42, 1.5), { x: -.38, hoek: .3 }, 'bolhoed']) },
  { galerij: 'achter', langs: -6.7, maak: () => samen([vrouw({ ...PAARS, links: 'leun', rechts: 'leun' }).buig(.42, 1.44), { x: -.3 }, 'gracieuse_paars'], [kind(ROOD).buig(.3, .95), { x: .32, z: .08 }, 'monitore_meisje']) },
  { galerij: 'achter', langs: -2.2, maak: () => een(man({ jas: '#33302f', broek: '#6b6557', baard: 0, haar: '#8d8a86', links: 'leun', rechts: 'leun' }).buig(.42, 1.5), 'hoge_hoed') },
  { galerij: 'rechts', langs: 8.1, maak: () => een(vrouw({ ...CREME, links: 'leun', rechts: 'leun' }).buig(.42, 1.44), 'mode_creme') },
  // een meisje dat de trap afkomt, met een hand op de leuning. trap: de tree waar ze op staat, en hoe ver van de binnenkant
  { trap: [11, .57], maak: () => een(kind({ kleur: '#93b0d2', bies: '#aac3e0', hoed: '#dfe5ea', haar: '#a9793f', rechts: 'leuning', afstap: true }).buig(.25, .95), 'mode_meisje') },
];
