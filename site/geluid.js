// Geroezemoes van een zaal vol mensen en het klateren van water, allebei berekend. Er is geen opname gebruikt en er is niets te verstaan.
let ctx, los, stem, plas, klaar;
function geroezemoes(f, duur) { // negentien stemmen zonder woorden: een bron op stemhoogte door drie klankkleuren, in zinnen met pauzes
  const n = f * duur | 0, uit = new Float32Array(n), F = [[730, 1090, 2440], [570, 840, 2410], [530, 1840, 2480], [390, 1990, 2550], [300, 870, 2240], [440, 1020, 2240], [640, 1190, 2390], [500, 1500, 2500]];
  for (let s = 0; s < 19; s++) {
    const vrouw = s % 2, basis = vrouw ? 175 + 45 * Math.random() : 95 + 35 * Math.random(), k = vrouw ? 1.16 : 1, hard = .35 + .65 * Math.random() ** 2, y = new Float64Array(6); let i = Math.random() * n | 0, eind = i + n, fase = 0, vorige = F[0];
    while (i < eind) {
      const zin = 3 + Math.random() * 11 | 0; for (let l = 0; l < zin && i < eind; l++) {
        const m = f * (.11 + .13 * Math.random()) | 0, doel = F[Math.random() * F.length | 0], nadruk = .5 + .5 * Math.random(), ruis = Math.random() < .55 ? f * .035 : 0;
        for (let j = 0; j < m && i < eind; j++, i++) {
          const t = j / m, om = Math.sin(Math.PI * Math.min(1, t * 1.15)) ** .7 * nadruk, hz = basis * (1.12 - .22 * l / zin + .05 * Math.sin(t * 3 + l)); fase = (fase + hz / f) % 1;
          const bron = (fase < .6 ? (fase / .6) ** 2 : 0) - .2 + (j < ruis ? (Math.random() - .5) * 1.3 : (Math.random() - .5) * .05); let q = 0;
          for (let v = 0; v < 3; v++) { const hz = (vorige[v] + (doel[v] - vorige[v]) * Math.min(1, t * 3)) * k, r = Math.exp(-Math.PI * (70 + 45 * v) / f), a = 2 * r * Math.cos(2 * Math.PI * hz / f), o = bron * (1 - r) + a * y[v * 2] - r * r * y[v * 2 + 1]; y[v * 2 + 1] = y[v * 2]; y[v * 2] = o; q += o * [1, .55, .22][v] }
          uit[i % n] += q * om * hard;
        } vorige = doel;
      } i += f * (.25 + 1.9 * Math.random() ** 2) | 0;
    }
  }
  return vol(uit, .5);
}
function klateren(f, duur) { const n = f * duur | 0, uit = new Float32Array(n); let a = 0, b = 0; for (let i = 0; i < n; i++) { const r = Math.random() - .5; a += (r - a) * .42; b += (a - b) * .09; uit[i] = (a - b) * .16 }
  for (let k = 0; k < duur * 46; k++) { const i0 = Math.random() * n | 0, hz = 500 + 1700 * Math.random() ** 1.6, l = f * (.012 + .035 * Math.random()) | 0, v = .02 + .09 * Math.random() ** 3; for (let j = 0; j < l; j++) uit[(i0 + j) % n] += v * Math.sin(2 * Math.PI * hz * (1 + .5 * j / l) * j / f) * Math.exp(-5 * j / l) * Math.min(1, j / 30) } return vol(uit, .5) }
function vol(d, top) { let m = 0; for (const v of d) m = Math.max(m, Math.abs(v)); for (let i = 0; i < d.length; i++) d[i] *= top / m; return d }
function maak() {
  ctx = new (window.AudioContext || window.webkitAudioContext)(); const f = 22050, uit = ctx.createGain(); uit.gain.value = 0; los = uit;
  // gelijkmatig en zonder uitschieters, zodat het ook op kleine luidsprekers te horen is
  const pers = ctx.createDynamicsCompressor(); pers.threshold.value = -20; pers.knee.value = 12; pers.ratio.value = 5; pers.attack.value = .005; pers.release.value = .2; pers.connect(uit); uit.connect(ctx.destination);
  const speel = (d, over) => { const b = ctx.createBuffer(1, d.length, f), s = ctx.createBufferSource(); b.copyToChannel(d, 0); s.buffer = b; s.loop = true; s.start(0, over); return s };
  const galm = ctx.createConvolver(), F = ctx.sampleRate, ir = ctx.createBuffer(2, F * 2.4 | 0, F); for (const k of [0, 1]) { const d = ir.getChannelData(k); let y = 0; for (let i = 0; i < d.length; i++) { y += ((Math.random() * 2 - 1) - y) * (.4 * Math.exp(-i / F) + .05); d[i] = y * Math.exp(-i / F * 2.9) } } galm.buffer = ir;
  const demp = ctx.createBiquadFilter(); demp.type = 'lowpass'; demp.frequency.value = 5000; const laagaf = ctx.createBiquadFilter(); laagaf.type = 'highpass'; laagaf.frequency.value = 300; stem = ctx.createGain(); stem.gain.value = .5; const praat = geroezemoes(f, 17), droog = ctx.createGain(); droog.gain.value = .5;
  for (const [over, plek] of [[0, -.7], [7.3, .7]]) { const s = speel(praat, over); if (ctx.createStereoPanner) { const p = ctx.createStereoPanner(); p.pan.value = plek; s.connect(p); p.connect(demp) } else s.connect(demp) }
  demp.connect(laagaf); const helder = ctx.createBiquadFilter(); helder.type = 'highshelf'; helder.frequency.value = 900; helder.gain.value = 14; laagaf.connect(helder); helder.connect(galm); helder.connect(droog); galm.connect(stem); droog.connect(stem); stem.connect(pers); plas = ctx.createGain(); plas.gain.value = 0; speel(klateren(f, 9), 0).connect(plas); plas.connect(pers); klaar = true;
}
// aan: speelt het geluid; water: spuit de fontein; af: afstand tot de fontein in meters
export function geluid(aan, water, af) {
  if (!klaar) { if (!aan) return; maak() } if (aan && ctx.state === 'suspended') ctx.resume();
  const t = ctx.currentTime; los.gain.setTargetAtTime(aan ? .9 : 0, t, .35); stem.gain.setTargetAtTime(water ? 1.9 - 1.1 / (1 + (af / 3) ** 2) : 1.9, t, .5); plas.gain.setTargetAtTime(water ? 2.6 / (1 + (af / 4) ** 2) : 0, t, .3);
}
export const geluidskaart = () => ctx && { ctx, uit: los };
