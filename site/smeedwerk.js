// Het fijne smeedwerk van de zaal, als doorzichtig plaatje: ranken in de hoeken van de bogen, de band op de zware bogen, de ketting in de stijlen
// en het driehoekje onder de nok. Getekend naar de foto's van Wegner en Mottu uit 1864. Losse driehoeken zouden hier te grof en te zwaar zijn.
const B = 2048, H = 1024, AS = Math.PI;
// plek van elk stuk op het plaatje, in beeldpunten: [x, y, breedte, hoogte]
const PLEK = { hoek: [8, 8, 640, 640], nok: [672, 8, 1360, 288], band: [672, 320, 256, 256], rank: [944, 320, 256, 256], ketting: [1216, 320, 192, 160] };
// textuurplek van (u, v) in een stuk; v = 0 is onderaan
export const plekje = (naam, u, v) => { const [x, y, b, h] = PLEK[naam]; return [(x + u * b) / B, (y + (1 - v) * h) / H, 0] };
// nok: halve breedte, en hoogte van de boog en van de schuine lijn boven een punt op afstand x van het midden
export function smeedwerk(nok) {
  const c = document.createElement('canvas'); c.width = B; c.height = H; const k = c.getContext('2d', { willReadFrequently: true }); k.lineCap = k.lineJoin = 'round';
  // een lijn met reliëf: donker eronder, een lichte kant erboven. pt: punten [x, y] in het stuk, y omhoog; w: breedte per punt
  let vlak = [0, 0, 1, 1, 1]; const X = x => vlak[0] + x * vlak[4], Y = y => vlak[1] + vlak[3] - y * vlak[4];
  const lijn = (pt, w) => { for (const [f, g, dx] of [[1, 128, .16], [.86, 214, 0], [.36, 250, -.16]]) for (let i = 1; i < pt.length; i++) { const b = (typeof w === 'function' ? w(i / pt.length) : w) * vlak[4]; k.strokeStyle = `rgb(${g},${g},${g})`; k.lineWidth = Math.max(1, b * f); k.beginPath(); k.moveTo(X(pt[i - 1][0]) + b * dx, Y(pt[i - 1][1]) + b * dx); k.lineTo(X(pt[i][0]) + b * dx, Y(pt[i][1]) + b * dx); k.stroke() } };
  const boog = (x, y, r, a, b, w, ry = r, n = 28) => lijn(Array.from({ length: n + 1 }, (_, i) => { const h = a + (b - a) * i / n; return [x + r * Math.cos(h), y + ry * Math.sin(h)] }), w);
  const kromme = (p, q, r, s, w, n = 20) => lijn(Array.from({ length: n + 1 }, (_, i) => { const t = i / n, u = 1 - t; return [0, 1].map(m => u * u * u * p[m] + 3 * u * u * t * q[m] + 3 * u * t * t * r[m] + t * t * t * s[m]) }), w);
  // blad met drie lobben, met de punt in richting h
  const blad = (x, y, l, h) => { for (const [e, m] of [[-.95, .72], [.95, .72], [0, 1]]) for (const [f, g] of [[1, 128], [.84, 222]]) { const a = h + e, L = l * m * f, P = (u, v) => [X(x + u * Math.cos(a) - v * Math.sin(a)), Y(y + u * Math.sin(a) + v * Math.cos(a))]; k.fillStyle = `rgb(${g},${g},${g})`; k.beginPath(); k.moveTo(...P(0, 0)); k.quadraticCurveTo(...P(L * .45, L * .5), ...P(L, 0)); k.quadraticCurveTo(...P(L * .45, -L * .5), ...P(0, 0)); k.fill() } };
  const knop = (x, y, r) => { for (const [f, g] of [[1, 128], [.8, 236]]) { k.fillStyle = `rgb(${g},${g},${g})`; k.beginPath(); k.arc(X(x), Y(y), r * f * vlak[4], 0, 2 * AS); k.fill() } };
  // krul: een spiraal die in een bloem eindigt, met blaadjes aan de buitenkant
  const krul = (x, y, r, van, zin, w, slag = 2.05) => { const n = 46, P = t => { const h = van + zin * t * slag * AS, q = r * (1 - .74 * t); return [x + q * Math.cos(h), y + q * Math.sin(h)] }; for (const t of [.2, .42]) { const [a, b] = P(t), h = van + zin * t * slag * AS; blad(a, b, r * .42, h + AS + zin * .9) } lijn(Array.from({ length: n + 1 }, (_, i) => P(i / n)), t => w * (1 - .45 * t)); const [a, b] = P(1); for (let i = 0; i < 5; i++) blad(a, b, r * .26, i / 5 * 2 * AS); knop(a, b, r * .09) };
  const stuk = (naam, schaal, f) => { const [x, y, b, h] = PLEK[naam]; k.save(); k.beginPath(); k.rect(x, y, b, h); k.clip(); vlak = [x, y, b, h, schaal]; f(b / schaal, h / schaal); k.restore() };

  // hoek naast een boog: u = 0 bij de stijl, u = 1 midden boven de boog. Symmetrisch om de schuine lijn uit de hoek.
  stuk('hoek', 640, () => {
    const om = (g, x, y) => g ? [1 - y, 1 - x] : [x, y], h2 = (g, h) => g ? -AS / 2 - h : h;
    for (const g of [0, 1]) { const P = (x, y) => om(g, x, y), z = g ? -1 : 1, W = .021;
      kromme(P(.012, .10), P(.02, .3), P(.075, .4), P(.082, .49), W * .8); kromme(P(.105, .55), P(.16, .6), P(.02, .66), P(.03, .76), W);
      kromme(P(.03, .76), P(.04, .87), P(.16, .87), P(.2, .8), W);
      krul(...P(.118, .725), .1, h2(g, 2.6), z, W * 1.05); krul(...P(.165, .605), .036, h2(g, .6), -z, W * .6); krul(...P(.1, .43), .026, h2(g, .4), -z, W * .5); krul(...P(.045, .29), .02, h2(g, 1), -z, W * .45); krul(...P(.066, .535), .054, h2(g, -.4), -z, W * .75); krul(...P(.037, .385), .03, h2(g, 2.4), z, W * .55);
      blad(...P(.02, .27), .055, h2(g, -1.65)); blad(...P(.012, .15), .05, h2(g, -1.6)); blad(...P(.09, .615), .055, h2(g, -.5)); blad(...P(.02, .62), .045, h2(g, 1.3)); blad(...P(.022, .455), .035, h2(g, 1.2)); blad(...P(.21, .73), .045, h2(g, -1.05));
    }
    for (const h of [AS * .75, AS * .75 + .75, AS * .75 - .75]) blad(.1, .9, .085, h); blad(.2, .8, .1, -AS / 4); blad(.2, .8, .09, AS * .75); knop(.2, .8, .016); // het hart tussen de twee grote krullen
    lijn([[.006, 0], [.006, .994]], .014); lijn([[.006, .994], [1, .994]], .014);
  });
  // band op een zware boog: een knoop van vier lussen met blad, en daartussen een ovale opening. Eén herhaling, het midden van de knoop op .5
  stuk('band', 256, () => {
    for (const g of [-1, 1]) for (const e of [-1, 1]) { kromme([.5 + g * .05, .5 + e * .1], [.5 + g * .16, .5 + e * .3], [.5 + g * .34, .5 + e * .4], [.5 + g * .56, .5 + e * .4], .06); boog(.5 + g * .1, .5 + e * .31, .085, 0, 2 * AS, .045); knop(.5 + g * .1, .5 + e * .31, .025) }
    for (const g of [-1, 1]) { blad(.5 + g * .1, .5, .19, g > 0 ? 0 : AS); blad(.5, .5 + g * .1, .17, g * AS / 2) } boog(.5, .5, .1, 0, 2 * AS, .05); knop(.5, .5, .06);
    for (const y of [.02, .98]) lijn([[-.1, y], [1.1, y]], .03);
  });
  // band op de lichte bogen van de bovenste verdieping: twee lussen naast elkaar, blad naar buiten en een dunne steel
  stuk('rank', 256, () => {
    lijn([[-.1, .5], [1.1, .5]], .022); for (const e of [-1, 1]) { for (const g of [-1, 1]) kromme([.5 + g * .02, .5 + e * .1], [.5 + g * .1, .5 + e * .36], [.5 + g * .28, .5 + e * .43], [.5 + g * .56, .5 + e * .43], .05); boog(.5, .5 + e * .16, .1, 0, 2 * AS, .042); for (const g of [-1, 0, 1]) blad(.5, .5 + e * .27, .17, e * AS / 2 + g * 1.05) } for (const g of [-1, 1]) blad(.5 + g * .05, .5, .17, g > 0 ? 0 : AS); knop(.5, .5, .045);
  });
  // ketting in een stijl: twee ovalen naast elkaar, met een donkere tussenruimte
  stuk('ketting', 192, (b, h) => {
    k.fillStyle = 'rgb(104,96,84)'; k.fillRect(vlak[0], vlak[1], vlak[2], vlak[3]); const m = h / 2; for (const g of [-1, 1]) { boog(.5 + g * .215, m, .175, 0, 2 * AS, .085, .2); blad(.5 + g * .215 - g * .1, m, .16, g > 0 ? 0 : AS) } for (const g of [-1, 1]) blad(.5, m + g * .05, .2, g * AS / 2); knop(.5, m, .07);
  });
  // het driehoekje tussen het bovenste stuk van een spant en de nok
  stuk('nok', 1360 / (2 * nok.half), (b, h) => {
    const m = b / 2, onder = x => nok.boog(x) - nok.laag, boven = x => nok.schuin(x) - nok.laag, S = .034; let x = .36, om = 1; k.beginPath(); for (let i = 0; i <= 80; i++) { const u = (i / 40 - 1) * nok.half; k.lineTo(X(m + u), Y(boven(Math.abs(u)))) } for (let i = 80; i >= 0; i--) { const u = (i / 40 - 1) * nok.half; k.lineTo(X(m + u), Y(Math.min(onder(Math.abs(u)), boven(Math.abs(u))))) } k.clip(); const as = [[0, (onder(0) + boven(0)) / 2]];
    for (const g of [-1, 1]) { for (const e of [-1, -.4, .3]) blad(m, as[0][1], .24, AS / 2 - g * (1.1 + e * .7)); boog(m + g * .07, as[0][1] + .02, .1, 0, 2 * AS, S * .8, .19) } boog(m, as[0][1], .2, 0, 2 * AS, S, .24); knop(m, as[0][1], .06);
    while (x < nok.half - .25) { const d = boven(x) - onder(x), r = d * .4; if (r < .022) break; const y = (boven(x) + onder(x)) / 2; as.push([x, y]); for (const g of [-1, 1]) { krul(m + g * x, y, r, g > 0 ? AS - .5 * om : .5 * om, g * om, Math.max(.012, r * .17)); blad(m + g * (x + r * 1.02), y - om * r * .5, r * .5, -AS / 2 * om) } x += r * 2.05 + .02; om = -om }
    for (const g of [-1, 1]) for (let i = 1; i < as.length; i++) { const [p, q] = as[i - 1], [r, s] = as[i], e = i % 2 ? 1 : -1; kromme([m + g * p, q], [m + g * (p + (r - p) * .4), q + e * .1], [m + g * (p + (r - p) * .7), s - e * .1], [m + g * r, s], .016) }
    const L = f => Array.from({ length: 61 }, (_, i) => { const u = (i / 30 - 1) * nok.half; return [m + u, f(Math.abs(u))] }); lijn(L(u => onder(u) + .02), .03); lijn(L(u => boven(u) - .02), .04);
  });
  const d = k.getImageData(0, 0, B, H).data, uit = new Uint8Array(B * H * 2); for (let i = 0; i < B * H; i++) { uit[2 * i] = d[4 * i + 3] ? d[4 * i] : 190; uit[2 * i + 1] = d[4 * i + 3] } return { b: B, h: H, data: uit, doek: c };
}
