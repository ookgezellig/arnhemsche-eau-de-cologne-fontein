// De vrouw die Cuypers links op zijn ontwerptekening zette, om te laten zien hoe groot de fontein was.
// Van de tekening: de houding met gekruiste armen, het opgeheven hoofd, krullen, doek aan het achterhoofd, geplooide kraag, stroken op mouwen en lijfje,
// de opgenomen rok met strikken, twee gerimpelde stroken laag op de rok en een geplooide zoom met kleine sleep.
// Ingevuld: het gezicht, de handen, en de kleur van huid, haar en ogen. Zij is 1,60 m lang; dat is een aanname.
import { Vorm, hex } from './bezoekers.js';
const TAU = 2 * Math.PI, STOF = '#ebe4d6', mix = (a, b, t) => a + (b - a) * t, glad = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t) };
const plus = (a, b, s = 1) => a.map((v, i) => v + b[i] * s), norm = a => { const l = Math.hypot(...a) || 1; return a.map(v => v / l) }, kruis = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
let z = 1876; const wil = () => (z = z * 16807 % 2147483647) / 2147483647;
const tint = (h, k) => hex(h).map(v => Math.min(1, v * k));
const vloei = (l, t) => { const L = l.length - 1, q = Math.min(L - 1e-6, Math.max(0, t) * L), i = q | 0, f = q - i, R = k => l[Math.max(0, Math.min(L, k))]; return l[0].map((_, k) => { const [a, b, c, d] = [R(i - 1)[k], R(i)[k], R(i + 1)[k], R(i + 2)[k]]; return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3) }) };
// gegolfde strook rond een as (mouw, hals, pols)
function krans(v, c, as, r, b, aantal, { plat = 1, schuin = .5, kleur = STOF } = {}) {
  as = norm(as); const U = norm(kruis(Math.abs(as[1]) > .9 ? [0, 0, 1] : [0, 1, 0], as)), V = kruis(as, U);
  v.vel(3, aantal * 6, (t, h) => { const g = Math.sin(h * aantal), R = r + b * t * (.93 + .07 * g); return [0, 1, 2].map(i => c[i] + R * (Math.sin(h) * U[i] + Math.cos(h) * V[i] * plat) + as[i] * (b * schuin * t + g * b * .27 * t ** .7)) }, (t, h) => tint(kleur, 1 - .3 * (1 - t) - .1 * (1 - Math.sin(h * aantal)) * t));
}
// strook langs een lijn; uit: kant waarheen hij valt, op: richting van de golf
function strook(v, pad, uit, op, b, golven, { kleur = STOF, diep = .22 } = {}) {
  v.vel(3, golven * 6, (t, h) => { const s = h / TAU, p = vloei(pad, s), g = Math.sin(s * golven * TAU); return [0, 1, 2].map(i => p[i] + uit[i] * b * t * (.95 + .05 * g) + op[i] * (g * b * diep * t + b * .25 * Math.sin(t * Math.PI))) }, t => tint(kleur, .78 + .22 * t), true);
}
function hoofd() { // midden op ooghoogte
  const v = new Vorm(), huid = hex('#dcae90'), lip = hex('#b4605a'), blos = hex('#cf8674'), G = (x, y, a, b, sx, sy) => Math.exp(-(((x - a) / sx) ** 2) - (((y - b) / sy) ** 2));
  const vlak = (t, h) => { // schedel en gezicht
    const a = h - .62 * Math.sin(h), b = Math.PI * (t - .5), y = -.108 * Math.sin(b), c = Math.cos(b), voor = Math.max(0, Math.cos(a)), kaak = glad(.012, -.108, y);
    let x = .0705 * c ** .92 * Math.sin(a) * (1 - .24 * kaak * (.4 + .6 * voor)), Z = .087 * c ** .9 * Math.cos(a); if (Z < 0) Z *= 1.06 - .3 * kaak; else Z = Z * (1 - .06 * kaak) + .006 * kaak * voor;
    const m = Math.abs(x); if (voor > 0) { const f = glad(0, .35, voor); let d = 0;
      const n = glad(.012, -.034, y) * (1 - glad(-.0365, -.0425, y)); d += n * (.004 + .0128 * glad(.012, -.035, y)) * Math.exp(-((x / mix(.0055, .0088, n)) ** 2)); d += .0055 * G(m, y, .0098, -.0365, .0052, .0045); // neus en neusvleugels
      d -= .0085 * G(m, y, .029, .001, .0165, .0105); d += .0032 * G(m, y, .027, .0175, .019, .0055); d += .0045 * G(m, y, .037, -.027, .017, .015); // oogkas, wenkbrauwboog, jukbeen
      d += .0047 * G(m, y, .0045, -.0548, .0125, .0036) + .0055 * G(x, y, 0, -.0628, .0115, .0038) - .0042 * G(x, y, 0, -.0585, .017, .0013) - .0028 * G(x, y, 0, -.0715, .012, .004) + .0068 * G(x, y, 0, -.087, .013, .010) - .0012 * G(x, y, 0, -.048, .003, .005); Z += d * f }
    return [x, y, Z];
  };
  v.vel(120, 168, vlak, (t, h) => { const [x, y, q] = vlak(t, h), m = Math.abs(x); if (q < 0) return huid; let k = huid.map((c, i) => mix(c, blos[i], .5 * G(m, y, .04, -.031, .019, .014) + .25 * G(x, y, 0, -.037, .012, .008)));
    const mond = Math.min(1, 1.25 * G(m, y, .004, -.0552, .0165, .0036) + 1.2 * G(x, y, 0, -.0626, .0145, .0042)); k = k.map((c, i) => mix(c, lip[i], .9 * glad(.35, .8, mond))); const lijn = G(x, y, 0, -.0586, .0185, .0011); k = k.map(c => c * (1 - .55 * lijn)); // lippen
    const wb = Math.exp(-(((y - .0195 - .004 * Math.cos((m - .027) * 95)) / .0021) ** 2)) * glad(.0105, .015, m) * (1 - glad(.041, .047, m)); return k.map((c, i) => mix(c, [.075, .036, .018][i], .8 * wb) * (1 - .22 * G(m, y, .029, .002, .016, .009))) });
  for (const k of [-1, 1]) {
    const o = [k * .0292, -.0003, .0655], r = .0128; // oogbol met iris en pupil; zij kijkt omhoog naar de fontein
    v.vel(26, 30, (t, h) => { const a = t * Math.PI * .62, d = [Math.sin(a) * Math.sin(h), Math.sin(a) * Math.cos(h), Math.cos(a)]; return plus(o, d, r) }, (t, h) => { const a = t * Math.PI * .62, d = [Math.sin(a) * Math.sin(h), Math.sin(a) * Math.cos(h) - .1, Math.cos(a)], e = Math.hypot(d[0], d[1]); return Math.hypot(d[0] + .16, d[1] - .15) < .1 ? [1, 1, 1] : e < .17 ? [.01, .01, .012] : e < .47 ? [.10, .17, .22].map(c => c * (.6 + 1.1 * e)) : e < .54 ? [.03, .05, .06] : [.76, .74, .70] });
    const lid = (van, tot, dik, kl) => v.vel(8, 24, (t, h) => { const a = mix(-1.12, 1.12, h / TAU), b = mix(van, tot, t) * Math.cos(a * 1.18) ** .7, R = r + dik; return [o[0] + R * Math.sin(a) * Math.cos(b), o[1] + R * Math.sin(b), o[2] + R * Math.cos(a) * Math.cos(b)] }, kl, true);
    lid(.3, 1.35, .0012, () => huid.map(c => c * .93)); lid(-.36, -1.3, .001, () => huid.map(c => c * .97)); lid(.26, .35, .0021, () => [.035, .018, .012]); lid(-.35, -.385, .0014, () => huid.map(c => c * .6)); // oogleden en wimpers
    v.bol([k * .0705, -.012, -.006], [.007, .021, .0125], '#d3a083', 14, 10); v.bol([k * .0745, -.010, -.004], [.003, .012, .006], '#b98468', 10, 8); v.bol([k * .0745, -.036, 0], [.0042, .0052, .0042], '#c9a24a', 10, 8); // oor en oorbel
  }
  const H = ['#5a3620', '#6a4227', '#4b2c1a', '#744b2c']; v.bol([0, .029, -.014], [.077, .085, .086], H[0], 40, 30); v.bol([0, .03, -.092], [.05, .055, .036], H[2], 30, 20);
  for (let i = 0; i < 230; i++) { // losse krullen langs voorhoofd en slapen, hoger opgestoken op het achterhoofd
    const a = (i < 120 ? (wil() - .5) * 2.7 : (wil() - .5) * TAU), b = i < 120 ? mix(.36, 1.02, wil()) - .42 * glad(.6, 1.25, Math.abs(a)) - .3 * wil() * glad(1, 1.35, Math.abs(a)) : mix(Math.abs(a) < 1.2 ? .75 : -.35, 1.5, wil()), r = [.079, .089, .092], n = [Math.sin(a) * Math.cos(b), Math.sin(b), Math.cos(a) * Math.cos(b)], c = [n[0] * r[0], .024 + n[1] * r[1], n[2] * r[2] - .012];
    const U = norm(kruis([n[1], n[2], n[0]], n)), V = kruis(n, U), R = .0072 + .0055 * wil(), f = wil() * TAU, dr = wil() < .5 ? 1 : -1, l = .010 + .012 * wil(), pad = []; for (let j = 0; j <= 15; j++) { const h = f + dr * j / 15 * TAU * 1.7, q = R * (1 - .35 * j / 15); pad.push([0, 1, 2].map(k => c[k] + n[k] * (.002 + q * .5 * Math.sin(h)) + U[k] * q * Math.cos(h) + V[k] * (j / 15 - .5) * l * 1.6).concat(.0031 + .0012 * Math.sin(j / 15 * Math.PI))) } v.buis(pad, H[i % 4], 6, 1);
  }
  // doekje van fijne stof op het achterhoofd, met een geplooide rand
  v.vel(14, 60, (t, h) => { const a = t * 1.05, g = 1 + .03 * Math.sin(h * 9) * t; return [.078 * Math.sin(a) * Math.sin(h) * g, .052 + .098 * Math.sin(a) * Math.cos(h) * .72 * g + .035 * Math.cos(a), -.045 - .082 * Math.cos(a) - .012] }, t => tint(STOF, .9 + .1 * t)); krans(v, [0, .052 + .017, -.095], [0, .1, 1], .066, .021, 26, { plat: 1.05, schuin: .15 });
  return v;
}
function hand(v, c, d, n, k) { // c: pols, d: richting van de vingers, n: rug van de hand
  const huid = '#dcae90'; d = norm(d); const zij = norm(kruis(d, n)); v.buis([[...plus(c, d, -.02), .0195], [...plus(c, d, .012), .02], [...plus(c, d, .04), .0225], [...plus(c, d, .066), .021]], huid, 16, 5);
  for (let i = 0; i < 4; i++) { const b = plus(plus(c, d, .066 - .004 * Math.abs(i - 1.4)), zij, (i - 1.5) * .0135), l = [.052, .06, .056, .044][i], q = u => plus(plus(b, d, l * u), n, -.018 * u * u); v.buis([[...b, .0078], [...q(.35), .0074], [...q(.7), .0066], [...q(1), .0052]], huid, 10, 4); v.bol(plus(q(.98), n, .0032), [.0036, .0024, .0036], '#e7bfae', 8, 5) }
  const b = plus(plus(c, d, .025), zij, -k * .02), e = plus(plus(b, d, .034), zij, -k * .014); v.buis([[...b, .0098], [...plus(b, plus(e, b, -1), .55), .0088], [...e, .0064]], huid, 10, 4);
}
export function dame() {
  const v = new Vorm(), ROK = [[1.02, .112, .096, 0], [.95, .15, .148, -.024], [.8, .184, .212, -.06], [.6, .216, .252, -.076], [.4, .252, .3, -.092], [.2, .292, .372, -.135], [.06, .326, .455, -.195], [.008, .338, .48, -.215]], ring = y => { let i = 1; while (i < ROK.length - 1 && y < ROK[i][0]) i++; const [a, b] = [ROK[i - 1], ROK[i]], t = (a[0] - y) / (a[0] - b[0]); return a.map((q, k) => mix(q, b[k], t)) };
  const plooi = (t, h, y) => .034 * Math.sin(h * 14 + 1.6 * Math.sin(h * 3) + y) + .018 * Math.sin(h * 31 + 2 * Math.sin(h * 5)), donker = g => tint(STOF, 1 - .24 * Math.max(0, -g) / .05);
  v.vel(90, 220, (t, h) => { const [y, a, b, c] = ring(mix(1.02, .02, t)), g = 1 + plooi(t, h, t * 2) * glad(0, .35, t); return [a * g * Math.sin(h), y, c + b * g * Math.cos(h)] }, (t, h) => donker(plooi(t, h, t * 2)));
  // gerimpelde stroken en geplooide zoom
  const baan = (y0, y1, uit0, uit1, aantal, diep, m = 5) => v.vel(m, aantal * 6, (t, h) => { const y = mix(y0, y1, t), [, a, b, c] = ring(y), g = Math.sin(h * aantal + .8 * Math.sin(h * 7)), u = mix(uit0, uit1, t ** .8) + diep * g * Math.sin(Math.min(1, t * 1.25 + .12) * Math.PI * .62); return [(a + u) * Math.sin(h), y + .004 * g * t, c + (b + u) * Math.cos(h)] }, (t, h) => tint(STOF, .74 + .2 * t + .08 * Math.sin(h * aantal + .8 * Math.sin(h * 7))));
  baan(.2, .012, -.004, .03, 64, .010, 8); for (const y of [.39, .27]) { baan(y, y - .1, .004, .022, 74, .0075); baan(y - .012, y + .022, .006, .014, 74, .005, 4); v.vel(6, 160, (t, h) => { const [, a, b, c] = ring(y - .012), f = t * TAU, r = .0055; return [(a + .014 + r * Math.cos(f)) * Math.sin(h), y - .012 + r * Math.sin(f), c + (b + .014 + r * Math.cos(f)) * Math.cos(h)] }, () => tint(STOF, .86)) }
  // opgenomen overrok: voor laag, opzij opgetrokken onder de strikken
  const zoom = h => .56 - .1 * Math.cos(h) + .085 * Math.sin(h) ** 8 - .05 * Math.max(0, -Math.cos(h)), over = (t, h, d = 0) => { const y = mix(1.02, zoom(h), t), [, a, b, c] = ring(y), z = Math.abs(Math.sin(h)), g = .010 * Math.sin((y * 46 - 10 * z)) * glad(.25, .8, t) * (1 - z ** 6 * .4) + .008 * Math.sin(h * 17) * t, u = .008 + .028 * t ** .7 + g + d; return [(a + u) * Math.sin(h), y, c + (b + u + .03 * glad(-.2, -1, Math.cos(h)) * Math.sin(t * Math.PI)) * Math.cos(h)] };
  v.vel(70, 200, (t, h) => over(t, h), (t, h) => { const y = mix(1.02, zoom(h), t); return tint(STOF, .93 + .07 * Math.sin(y * 46 - 10 * Math.abs(Math.sin(h))) * glad(.25, .8, t)) });
  v.vel(4, 480, (t, h) => { const p = over(1, h, -.006), g = Math.sin(h * 80); return [p[0] + Math.sin(h) * (.014 * t + .007 * g * t), p[1] + .012 - .05 * t, p[2] + Math.cos(h) * (.014 * t + .007 * g * t)] }, (t, h) => tint(STOF, .78 + .16 * t + .06 * Math.sin(h * 80)));
  const strik = (c, uit, zij, s) => { for (const k of [-1, 1]) { v.vel(16, 24, (t, h) => { const a = t * Math.PI, w = .052 * s * Math.sin(a) ** .8, l = .085 * s * t; return [0, 1, 2].map(i => c[i] + zij[i] * k * l + uit[i] * (.012 + .024 * s * Math.sin(a) * Math.cos(h)) + (i === 1 ? w * .62 * Math.sin(h) * (1 + .08 * Math.sin(h * 5)) - .012 * t : 0)) }, (t, h) => tint(STOF, .72 + .25 * Math.sin(t * Math.PI))); v.vel(20, 14, (t, h) => { const s2 = h / TAU - .5, b = (.045 + .035 * t) * s; return [0, 1, 2].map(i => c[i] + zij[i] * (k * (.018 + .05 * t) * s + s2 * b) + uit[i] * (.012 + .012 * Math.cos(s2 * 14) + (s < 1 ? .05 : .13) * t) - (i === 1 ? (s < 1 ? .13 : .36) * t + .012 * Math.abs(s2) * (t > .95 ? 1 : 0) : 0)) }, (t, h) => tint(STOF, .82 + .16 * Math.cos((h / TAU - .5) * 14)), true) } v.bol(plus(c, uit, .022), [.017 * s, .022 * s, .017 * s], STOF, 16, 12) };
  strik([0, .965, -.182], [0, 0, -1], [1, 0, 0], 1.25); for (const k of [-1, 1]) strik([k * .243, .66, -.07], [k, 0, 0], [0, 0, 1], .6);
  // lijfje, tot vlak onder de hals, met naden en knoopjes
  v.lijf([[.955, .146, .128, -.004], [1.02, .114, .097, .003], [1.1, .124, .108, .010], [1.2, .141, .127, .018], [1.27, .146, .124, .014], [1.335, .143, .099, .003], [1.38, .108, .072, -.004], [1.41, .058, .056, -.002], [1.44, .047, .047, .002]], (t, h) => tint(STOF, 1 - .22 * Math.exp(-(((Math.abs(Math.sin(h)) - .62) / .02) ** 2)) * (t < .72 ? 1 : 0)), { n: 120, m: 8 });
  v.lijf([[1.035, .117, .102, .003], [1.02, .1195, .1035, .003], [1.0, .125, .109, .001]], STOF, { n: 60, m: 3 }); v.buis([[0, 1.4, .0, .046], [0, 1.45, .004, .043], [0, 1.5, .014, .043]], '#dcae90', 26, 6); // band om het middel, hals
  const borst = [[0, 1.395, .063], [0, 1.33, .104], [0, 1.25, .143], [0, 1.18, .147], [0, 1.1, .121], [0, 1.03, .105]]; for (const k of [-1, 1]) for (const [d, b] of [[.006, .03], [.03, .024]]) strook(v, borst.map(p => [k * d, p[1], p[2] - d * d * 5]), [k, 0, -.25], [0, .1, 1], b, 17); for (let i = 0; i < 9; i++) { const p = vloei(borst, .06 + i * .1); v.bol([0, p[1], p[2] + .006], [.0055, .0055, .004], '#d8cdb6', 12, 8) }
  krans(v, [0, 1.425, 0], [0, 1, .12], .047, .026, 22, { schuin: .7 }); krans(v, [0, 1.412, 0], [0, 1, .12], .05, .036, 24, { schuin: -.25 }); v.bol([0, 1.415, .066], [.011, .013, .006], '#c79a3c', 18, 12); // geplooide kraag met broche
  // gekruiste armen: de rechterarm ligt voor
  for (const [k, P] of [[1, [[.142, 1.342, -.004], [.186, 1.23, .012], [.196, 1.118, .062], [.09, 1.128, .165], [-.035, 1.158, .188]]], [-1, [[-.142, 1.342, -.004], [-.186, 1.225, .014], [-.196, 1.1, .074], [-.09, 1.098, .186], [.04, 1.122, .216]]]]) {
    const dik = [.056, .05, .046, .041, .031]; v.bol(P[0], [.054, .052, .05], STOF, 24, 16); v.vel(60, 40, (t, h) => { const o = vloei(P, t), a = vloei(P, t - .02), b = vloei(P, t + .02), e = norm(plus(b, a, -1)), U = norm(kruis([0, .3, 1], e)), V = kruis(e, U), r = vloei(dik.map(q => [q]), t)[0] * (1 + .035 * Math.sin(t * 58 + 2 * Math.sin(h)) + .02 * Math.sin(h * 6 + t * 20)); return [0, 1, 2].map(i => o[i] + r * (Math.sin(h) * U[i] + Math.cos(h) * V[i])) }, (t, h) => tint(STOF, .95 + .05 * Math.sin(t * 58 + 2 * Math.sin(h))));
    for (const t of [.1, .19, .28, .37, .62, .74]) { const e = norm(plus(vloei(P, t + .02), vloei(P, t - .02), -1)), r = vloei(dik.map(q => [q]), t)[0]; krans(v, vloei(P, t), e, r * .96, .017, 18, { schuin: .5 }) }
    const c = P[4], d = norm(plus(P[4], P[3], -1)), n = norm([k * -.15, .25, 1]); krans(v, c, d, .028, .028, 18, { schuin: .9 }); krans(v, plus(c, d, -.014), d, .031, .024, 18, { schuin: .5 }); hand(v, plus(c, d, .018), k > 0 ? [-1, .2, -.28] : [1, .22, -.22], n, k);
  }
  v.voeg(hoofd().kantel(-.3, [0, -.075, -.02]), { y: 1.512, z: .016 });
  // sluier die van het doekje over de rug valt
  for (const [x, b, l, d] of [[0, .15, .56, 0], [-.03, .085, .47, .014], [.035, .08, .5, .016]]) v.vel(46, 60, (t, h) => { const s = h / TAU - .5, w = b * mix(.5, 1, glad(0, .7, t)), g = (Math.cos(s * 17 + x * 90 + 1.5 * Math.sin(s * 5 + x * 60)) + .35 * Math.cos(s * 41 + x * 50)) * mix(.002, .0085, t); return [x * mix(.5, 1.4, t) + s * w * 1.05, 1.562 - .02 * s * s * 4 - l * t - .02 * s * s * t, -.165 + .028 * glad(0, .4, t) + .012 * glad(.4, 1, t) - d + g + .1 * s * s * 4 * .3 - .012 * Math.sin(t * Math.PI)] }, (t, h) => tint('#efe9dc', .84 + .13 * Math.cos((h / TAU - .5) * 17 + x * 90 + 1.5 * Math.sin((h / TAU - .5) * 5 + x * 60))), true);
  return v;
}
