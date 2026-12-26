// Hoe de fontein uit elkaar schuift, en de randlijnen voor het skelet.
// Verschuivingen in mm op modelschaal: x naar rechts, y naar achteren, z omhoog.
const HOEK = { vl: [-1, -1], vr: [1, -1], ar: [1, 1], al: [-1, 1] };
// nopjes: hoogte van de naad in het dichte model -> verschuiving, voor de drie kommen en voor de zuil
const NAAD_KOM = [[90, 145], [118, 192], [138, 238], [155, 292]];
const NAAD_ZUIL = [[90, 145], [118, 192], [144, 226], [209, 268], [233, 308], [284, 346], [309, 386], [347, 428]];
const naad = (l, z) => l.reduce((a, b) => Math.abs(b[0] - z) < Math.abs(a[0] - z) ? b : a)[1];

export function schuif(naam, [x, y, z]) {
  const h = HOEK[(naam.match(/_(vl|vr|ar|al)$/) || [])[1]], is = r => r.test(naam);
  const kom = v => [h[0] * 45, h[1] * 45, v], zuil = (v, r = 0) => { const a = x - 66, b = y - 75, l = Math.hypot(a, b) || 1; return [40 + a / l * r, 40 + b / l * r, v] };
  if (is(/^platform/) && h) return [h[0] * 45, h[1] * 45, 0];
  if (is(/^koppel/)) { const l = Math.hypot(x, y) || 1; return [x / l * 45, y / l * 45, 28] }
  if (is(/^kern/)) return [0, 0, 45];
  if (is(/^hoekstijl/) && h) return [h[0] * 85, h[1] * 85, 32];
  if (is(/^(kastje|kastfles)_/)) return [{ v1: -22, v2: 0, v3: 22 }[naam.match(/_(v\d)/)[1]], -28, 32]; // de kastjes: een eigen laag achter de voorwand
  if (is(/^deur_/)) return [{ v1: -22, v2: 0, v3: 22 }[naam.match(/_(v\d)/)[1]], -140, 32]; // de deurtjes, voor de wand
  if (is(/^(wand|opschrift)/)) { const k = naam.match(/_([vral])\d$/)?.[1]; return { v: [x * .3, -85, 32], a: [x * .3, 85, 32], l: [-85, y * .3, 32], r: [85, y * .3, 32] }[k] || [0, 0, 32] }
  if (is(/^(zuil|leeuw)_/)) { const k = is(/_v\d$/), o = is(/^leeuw/) ? 46 : 10; return k ? [x * .3, -205, o] : [-140, y * .3, o] }
  if (is(/^stang_hoek/)) return [-135, -200, 88];
  if (is(/^stang_v/)) return [0, -205, 88];
  if (is(/^stang_l/)) return [-140, 0, 88];
  if (is(/^blad_[lr][va]_/)) return [naam[5] === 'l' ? -40 : 40, naam[6] === 'v' ? -40 : 40, 165];
  if (is(/^blad/) && h) return [h[0] * 40, h[1] * 40, 118];
  if (h) {
    if (is(/^etagevoet/)) return kom(172);
    if (is(/^etage_onder/)) return kom(205);
    if (is(/^ring.*onder/)) return kom(222);
    if (is(/^etage_boven/)) return kom(255);
    if (is(/^ring.*boven/)) return kom(272);
    if (is(/^kom/)) return kom(312);
  }
  // het watersysteem: voorraad en toevoer schuiven mee met de zuil, de afvoer met de kommen, het vat blijft bij het voetstuk
  if (is(/^toevoer/)) return zuil(308);
  if (is(/^vuldop/)) return zuil(428);
  if (is(/^afvoer_.._schuin/)) { const k = HOEK[naam.slice(7, 9)]; return [k[0] * 90, k[1] * 90, 150] }
  if (is(/^afvoer/) && h) return [h[0] * 120, h[1] * 120, 230];
  if (is(/^(afvoer|opvangvat|aftapkraan)/)) return [0, 0, 118];
  if (is(/^trommel/)) return zuil(172);
  if (is(/^ridderbasis/)) return zuil(208);
  if (is(/^ridder_/)) return zuil(246, 60);
  if (is(/^schacht/)) return zuil(246);
  if (is(/^schaal/)) return zuil(288);
  if (is(/^drakenkop/)) return zuil(300, 55);
  if (is(/^wapenkern/)) return zuil(328);
  if (is(/^nop_wapen/)) return zuil(328, 35);
  if (is(/^wapen/)) return zuil(328, 70);
  if (is(/^(reservoir|leeuwenkop)/)) return zuil(366);
  if (is(/^deksel/)) return zuil(406);
  if (is(/^maagd/)) return zuil(450);
  if (is(/^dame/)) return [-210, -60, 0];
  if (is(/^nop/)) {
    if (z < 88) return [0, 0, 82];
    const s = [Math.sign(x), Math.sign(y)];
    return s[0] > 0 && s[1] > 0 ? [40, 40, naad(NAAD_ZUIL, z)] : [s[0] * 45, s[1] * 45, naad(NAAD_KOM, z)];
  }
  return [0, 0, z * .9];
}

// Randen van een vorm: lijnen waar twee vlakken een duidelijke knik maken. p = Int16 per 4, f = driehoeken.
export function randen(p, f, stap = 4, knik = .8) {
  const nr = new Map(), id = new Uint32Array(p.length / stap), P = [];
  for (let i = 0; i < id.length; i++) {
    const x = p[i * stap], y = p[i * stap + 1], z = p[i * stap + 2], k = ((x + 32768) * 65536 + y + 32768) * 65536 + z + 32768;
    let n = nr.get(k); if (n === undefined) { n = P.length / 3; nr.set(k, n); P.push(x, y, z) } id[i] = n;
  }
  const N = P.length / 3, m = f.length / 3, V = new Float32Array(m * 3), zij = new Map(), uit = [];
  for (let t = 0; t < m; t++) {
    const a = id[f[t * 3]], b = id[f[t * 3 + 1]], c = id[f[t * 3 + 2]];
    const ux = P[b * 3] - P[a * 3], uy = P[b * 3 + 1] - P[a * 3 + 1], uz = P[b * 3 + 2] - P[a * 3 + 2], vx = P[c * 3] - P[a * 3], vy = P[c * 3 + 1] - P[a * 3 + 1], vz = P[c * 3 + 2] - P[a * 3 + 2];
    const x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx, l = Math.hypot(x, y, z) || 1; V[t * 3] = x / l; V[t * 3 + 1] = y / l; V[t * 3 + 2] = z / l;
    for (const [q, w] of [[a, b], [b, c], [c, a]]) {
      if (q === w) continue; const k = q < w ? q * N + w : w * N + q, e = zij.get(k);
      if (e === undefined) zij.set(k, t);
      else { zij.delete(k); if (V[e * 3] * V[t * 3] + V[e * 3 + 1] * V[t * 3 + 1] + V[e * 3 + 2] * V[t * 3 + 2] < knik) uit.push(q, w) }
    }
  }
  for (const k of zij.keys()) uit.push(Math.floor(k / N), k % N);
  const r = new Int16Array(uit.length * 4); uit.forEach((n, i) => { r[i * 4] = P[n * 3]; r[i * 4 + 1] = P[n * 3 + 1]; r[i * 4 + 2] = P[n * 3 + 2] });
  return r;
}
