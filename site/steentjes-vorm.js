// Zet ontwerp/steentjes/model.json om in driehoeken. Gebruikt door de website en door scripts/steentjes/render.html.
// Per hoekpunt 13 getallen: plek 3, normaal 3, kleur 4 (lineair, met dekking), metaal 1, plek in het opdrukbeeld 2 (of -1).
// fijn: meer vlakjes per rond steentje. Noppen waar een ander steentje op staat, worden overgeslagen.
export const VAK = { arnhemsche: [0, 0, 1000, 120], eaudecologne: [0, 130, 1200, 120], fabriek: [0, 260, 1000, 120], naam: [0, 400, 1200, 150], nl: [0, 600, 500, 500], vs: [520, 600, 500, 500], keulen: [1040, 600, 500, 500] };
const sub = (a, b) => a.map((v, i) => v - b[i]), add = (a, b, k = 1) => a.map((v, i) => v + b[i] * k), cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], norm = a => { const l = Math.hypot(...a) || 1; return a.map(v => v / l) };
export function maakVorm(M, fijn = true) {
let D = new Float32Array(1 << 22), I = new Uint32Array(1 << 20), n13 = 0, ni = 0; const vak = VAK, dicht = [], helder = [], deel = m => fijn ? m : Math.max(6, Math.round(m * .5 / 2) * 2);
const bedekt = new Set(); for (const p of M.P) { const c = (x, y) => bedekt.add(`${x},${y},${p.z}`); if (p.b) for (let i = 0; i < p.b; i++) for (let j = 0; j < p.d; j++) c(p.x + i, p.y + j); else if (p.vorm === 'rond') { const r = p.rr || p.m / 2; for (let i = 0; i < p.m; i++) for (let j = 0; j < p.m; j++) if (Math.hypot(i + .5 - p.m / 2, j + .5 - p.m / 2) + .3 < r + (p.m === 1 ? .5 : 0)) c(p.x + i, p.y + j) } else if (p.vorm === 'kwart') { const sx = p.q === 0 || p.q === 3 ? 1 : -1, sy = p.q < 2 ? 1 : -1; for (let i = 0; i < p.r; i++) for (let j = 0; j < p.r; j++) if (Math.hypot(i + .5, j + .5) + .3 < p.r) c(sx > 0 ? p.x + i : p.x - 1 - i, sy > 0 ? p.y + j : p.y - 1 - j) } }
let zNu = 0;
// ---------- vormen; alles in noppen, z = platen * 0,4
let kl = [1, 1, 1, 1], mt = 0; const NOP = .3, NH = .21, S = .014, F = .045, H = .4;
const lin = h => [1, 3, 5].map(i => (parseInt(h.slice(i, i + 2), 16) / 255) ** 2.2);
const v = (p, n, u = [-1, -1]) => { if ((n13 + 1) * 13 > D.length) { const q = new Float32Array(D.length * 2); q.set(D); D = q } D.set(p, n13 * 13); D.set(n, n13 * 13 + 3); D.set(kl, n13 * 13 + 6); D[n13 * 13 + 10] = mt; D.set(u, n13 * 13 + 11); return n13++ }, t3 = (a, b, c) => { if (ni + 3 > I.length) { const q = new Uint32Array(I.length * 2); q.set(I); I = q } I[ni++] = a; I[ni++] = b; I[ni++] = c };
const drie = (a, b, d, n, m = n, o = n) => t3(v(a, n), v(b, m), v(d, o)), vier = (a, b, d, e, n, m = n, o = n, q = n) => { const i = v(a, n), j = v(b, m), k = v(d, o), l = v(e, q); t3(i, j, k); t3(i, k, l) };
// omwenteling rond (cx, cy): profiel [[straal, z]…], van hoek a0 tot a1. Vlakke stukken krijgen een eigen normaal.
function draai(cx, cy, prof, m = 24, a0 = 0, a1 = 2 * Math.PI, golf = 0) { if (!golf) m = deel(m);
  for (let j = 1; j < prof.length; j++) { const [r0, z0] = prof[j - 1], [r1, z1] = prof[j], l = Math.hypot(r1 - r0, z1 - z0) || 1, nr = (z1 - z0) / l, nz = -(r1 - r0) / l;
    for (let i = 0; i < m; i++) { const p = a0 + (a1 - a0) * i / m, q = a0 + (a1 - a0) * (i + 1) / m, g = a => golf ? 1 + golf * Math.cos(a * Math.round(m / 6)) : 1, Q = (r, a, z) => [cx + r * g(a) * Math.cos(a), cy + r * g(a) * Math.sin(a), z]; const n = a => { const d = golf ? golf * Math.round(m / 6) * Math.sin(a * Math.round(m / 6)) : 0; return norm([nr * (Math.cos(a) - d * Math.sin(a) * -1), nr * (Math.sin(a) - d * Math.cos(a)), nz]) }; vier(Q(r0, p, z0), Q(r0, q, z0), Q(r1, q, z1), Q(r1, p, z1), n(p), n(q), n(q), n(p)) } } }
const nop = (cx, cy, z) => bedekt.has(`${cx - .5},${cy - .5},${zNu}`) || draai(cx, cy, [[NOP, z], [NOP, z + NH - .03], [NOP - .03, z + NH], [0, z + NH]], 14);
function blok(b, d, h, q) { // rechthoek met schuine kantjes; q zet een lokaal punt om naar de wereld
  const X = b / 2 - S, Y = d / 2 - S, Z = h / 2 - .006, k = Math.min(F, h / 5), T = (p, n) => [q(p), sub(q(n), q([0, 0, 0]))], vl = (pts, n) => { const w = pts.map(p => q(p)), m = sub(q(n), q([0, 0, 0])); vier(...w, m) };
  for (const [i, j, l, I, J, K] of [[0, 1, 2, X, Y, Z], [1, 2, 0, Y, Z, X], [2, 0, 1, Z, X, Y]]) for (const s of [-1, 1]) {
    const p = (u, w, t) => { const r = [0, 0, 0]; r[i] = u; r[j] = w; r[l] = t; return r }, n = [0, 0, 0]; n[l] = s; vl([p(-I + k, -J + k, s * K), p(I - k, -J + k, s * K), p(I - k, J - k, s * K), p(-I + k, J - k, s * K)], n);
    for (const t of [-1, 1]) { const m = [0, 0, 0]; m[l] = s * .7071; m[j] = t * .7071; vl([p(-I + k, t * (J - k), s * K), p(I - k, t * (J - k), s * K), p(I - k, t * J, s * (K - k)), p(-I + k, t * J, s * (K - k))], m) }
  }
  for (const a of [-1, 1]) for (const e of [-1, 1]) for (const g of [-1, 1]) drie(q([a * (X - k), e * (Y - k), g * Z]), q([a * X, e * (Y - k), g * (Z - k)]), q([a * (X - k), e * Y, g * (Z - k)]), norm(sub(q([a, e, g]), q([0, 0, 0]))));
}
const druk = (id, o, u, w, n) => { const [X, Y, b, h] = vak[id], q = [[0, 1], [1, 1], [1, 0], [0, 0]].map(([s, t]) => [(X + 2 + s * (b - 4)) / 2048, (Y + 2 + t * (h - 4)) / 2048]), p = [o, add(o, u), add(add(o, u), w), add(o, w)]; for (const [i, j, k] of [[0, 1, 2], [0, 2, 3]]) t3(v(p[i], n, q[i]), v(p[j], n, q[j]), v(p[k], n, q[k])) };
function slang(pts, r, m = 12) { m = deel(m); // vloeiende buis door de punten
  const C = []; for (let i = 0; i < pts.length - 1; i++) { const a = pts[Math.max(0, i - 1)], b = pts[i], d = pts[i + 1], e = pts[Math.min(pts.length - 1, i + 2)], n = pts.length > 8 ? 3 : 8; for (let k = 0; k < n; k++) { const t = k / n; C.push(b.map((_, j) => .5 * (2 * b[j] + (d[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * d[j] - e[j]) * t * t + (3 * b[j] - a[j] - 3 * d[j] + e[j]) * t ** 3))) } } C.push(pts.at(-1));
  let vorig, ax; for (let i = 0; i < C.length; i++) { const t = norm(sub(C[Math.min(C.length - 1, i + 1)], C[Math.max(0, i - 1)])), h = Math.abs(t[2]) > .9 ? [1, 0, 0] : [0, 0, 1], a = ax ? norm(add(ax, t, -(ax[0] * t[0] + ax[1] * t[1] + ax[2] * t[2]))) : norm(cross(t, h)), b = cross(t, ax = a), ring = Array.from({ length: m + 1 }, (_, k) => { const w = k / m * 2 * Math.PI, n = add(a.map(q => q * Math.cos(w)), b, Math.sin(w)); return [add(C[i], n, r), n] }); if (vorig) for (let k = 0; k < m; k++) vier(vorig[k][0], vorig[k + 1][0], ring[k + 1][0], ring[k][0], vorig[k][1], vorig[k + 1][1], ring[k + 1][1], ring[k][1]); vorig = ring }
  bol(C[0], r); bol(C.at(-1), r) }
function bol(p, r, m = 16) { if (!fijn) m = r < .25 ? 6 : 12; for (let j = 0; j < m / 2; j++) for (let i = 0; i < m; i++) { const f = (a, b) => [Math.sin(b) * Math.cos(a), Math.sin(b) * Math.sin(a), Math.cos(b)], a = i / m * 2 * Math.PI, b = (i + 1) / m * 2 * Math.PI, g = j / (m / 2) * Math.PI, h = (j + 1) / (m / 2) * Math.PI, N = [f(a, g), f(b, g), f(b, h), f(a, h)]; vier(...N.map(n => add(p, n, r)), ...N) } }
const kant = (z, h, r, r1 = r) => { const a = z * H + .006, b = (z + h) * H - .006, k = .04; return [[r - S - k, a], [r - S, a + k], [r1 - S, b - k], [r1 - S - k, b], [0, b]] };
for (const p of M.P) { const van = ni; zNu = p.z + p.h;
  const alfa = { 'transparant lichtblauw': .5, 'transparant groen': .62, 'transparant helder': .35 }[p.kleur] || 1; kl = [...lin(M.kleur[p.kleur]), alfa]; const j = 1 + .05 * (Math.sin(n13 * 12.9898) * 43758.5 % 1); kl = kl.map((q, i) => i < 3 ? q * j : q); mt = p.kleur === 'goud' ? 1 : 0;
  const z = p.z * H, h = p.h * H, n = p.nop.length ? p.nop : [];
  if (p.vorm === 'blok' || p.vorm === 'ribbel') {
    const m = [p.x + p.b / 2, p.y + p.d / 2, z + h / 2]; blok(p.b, p.d, h, q => add(q, m)); for (const [a, b] of p.schuif ? [] : n) nop(a + .5, b + .5, z + h);
    if (p.vorm === 'ribbel') for (let i = 0; i < 5 * (p.b + p.d - 1) / 2 | 0; i++) for (const s of [-1, 1]) { const lang = p.b > p.d, l = Math.max(p.b, p.d), u = -l / 2 + (i + .5) * l / 5; blok(lang ? l / 5 - .09 : .1, lang ? .1 : l / 5 - .09, h - .16, q => add(q, [m[0] + (lang ? u : s * .5), m[1] + (lang ? s * .5 : u), m[2]])) }
    if (p.druk === 'naam') druk('naam', [p.x + .1, p.y + .12, z + h + .002], [p.b - .2, 0, 0], [0, .76, 0], [0, 0, 1]);
    else if (p.druk && p.zij === 'v') druk(p.druk, [p.x + .06, p.y + S - .003, z + .06], [p.b - .12, 0, 0], [0, 0, h - .12], [0, -1, 0]);
    else if (p.druk) druk(p.druk, [p.x + S - .003, p.y + p.d - .06, z + .06], [0, -p.d + .12, 0], [0, 0, h - .12], [-1, 0, 0]);
  } else if (p.vorm === 'rond') {
    const m = p.m, r = p.rr || (m === 1 ? .49 : m / 2), cx = p.x + m / 2, cy = p.y + m / 2; draai(cx, cy, kant(p.z, p.h, r, p.r1 ?? r), m < 3 ? 24 : 24 + m * 7, 0, 2 * Math.PI, p.plooi ? .035 : 0); for (const [a, b] of n) if (m === 1 || Math.hypot(a + .5 - cx, b + .5 - cy) + .3 < (p.r1 ?? r) + .03) nop(a + .5, b + .5, z + h);
  } else if (p.vorm === 'kwart') { const a = p.q * Math.PI / 2; draai(p.x, p.y, kant(p.z, p.h, p.r), 8 + p.r * 2, a + .003, a + Math.PI / 2 - .003); for (const [q, w] of n) nop(q + .5, w + .5, z + h) }
  else if (p.vorm === 'rand') { const a = p.q * Math.PI / 2, r = p.r; draai(p.x, p.y, [[r - S, z + .01], [r + .12, z + .06], [r + .12, z + h + .1], [r + .06, z + h + .16], [r - .8, z + h + .16], [r - .86, z + h + .1], [r - .86, z]], 16, a + .003, a + Math.PI / 2 - .003) }
  else if (p.vorm === 'hoek') { for (const [i, w] of p.rijen) { const a = p.sx > 0 ? p.x + i : p.x - 1 - i, b = p.sy > 0 ? p.y + w : p.y - 1 - w; blok(1.02, 1.02, h, q => add(q, [a + .5, b + .5, z + h / 2])); nop(a + .5, b + .5, z + h) } }
  else if (p.vorm === 'bol') bol(p.p, p.r, p.r < .25 ? 8 : 18); else if (p.vorm === 'slang') slang(p.p, p.r);
  else if (p.vorm === 'plank' || p.vorm === 'kroon') { const a = p.hoek * Math.PI / 180, u = [-Math.sin(a), Math.cos(a), 0], w = [Math.cos(a), Math.sin(a), 0], q = l => add(add(add(p.p, u, l[0]), [0, 0, 1], l[1]), w, l[2]);
    if (p.vorm === 'plank') { blok(...p.m, q); if (p.druk) { const g = p.m[2] / 2 + .004; druk(p.druk, q([-p.m[0] / 2 + .08, -p.m[1] / 2 + .08, g]), u.map(e => e * (p.m[0] - .16)), [0, 0, p.m[1] - .16], w) } }
    else { blok(2, .4, .7, q); for (const e of [-.8, 0, .8]) { slang([q([e, .1, 0]), q([e * 1.1, .8, 0])], .14); bol(q([e * 1.1, .98, 0]), .24) } } }
  (p.kleur.startsWith('transparant') ? helder : dicht).push([van, ni]);
}
const kies = l => { const u = new Uint32Array(l.reduce((t, [a, b]) => t + b - a, 0)); let o = 0; for (const [a, b] of l) { u.set(I.subarray(a, b), o); o += b - a } return u };
return { D: D.subarray(0, n13 * 13), n: n13, dicht: kies(dicht), helder: kies(helder) };
}
