// Een rustige museumzaal: zachte gesprekjes bij de bezoekers en een dun straaltje water bij de fontein.
// De gesprekjes zijn verzonnen en uitgesproken door computerstemmen, zie scripts/website/maak_gesprekken.py. Het water wordt hier berekend.
let ctx, uit, stemmen = [], plas, klaar, laden, voorin, lezer = null, demp = 1;
// Dunne straaltjes die in een kom vallen: losse belletjes met elk een eigen toon, over een heel zacht geruis.
function kabbelen(f, duur) {
  const n = f * duur | 0, d = new Float32Array(n); let a = 0, b = 0, g = 0;
  for (let i = 0; i < n; i++) { const r = Math.random() - .5; a += (r - a) * .2; b += (a - b) * .06; g += (Math.random() - g) * .0006; d[i] = (a - b) * .05 * (.6 + g) }
  for (let k = 0; k < duur * 34; k++) {
    const i0 = Math.random() * n | 0, hz = 420 + 1150 * Math.random() ** 1.8, l = f * (.02 + .055 * Math.random()) | 0, v = .015 + .1 * Math.random() ** 4;
    for (let j = 0, fase = 0; j < l; j++) { fase += 2 * Math.PI * hz * (1 + .35 * j / l) / f; d[(i0 + j) % n] += v * Math.sin(fase) * Math.exp(-5.5 * j / l) * Math.min(1, j / 60) }
  }
  let m = 0; for (const v of d) m += v * v; m = Math.sqrt(m / n); for (let i = 0; i < n; i++) d[i] *= .05 / m; return d;
}
const plaatsen = (p, x, y, z) => { if (p.positionX) { p.positionX.value = x; p.positionY.value = y; p.positionZ.value = z } else p.setPosition(x, y, z) };
function maak(mensen) {
  klaar = true; ctx = new (window.AudioContext || window.webkitAudioContext)(); uit = ctx.createGain(); uit.gain.value = 0;
  const rem = ctx.createDynamicsCompressor(); rem.threshold.value = -14; rem.ratio.value = 6; rem.connect(uit); uit.connect(ctx.destination); voorin = ctx.createGain(); voorin.gain.value = .42; voorin.connect(rem);
  // de galm van een hoge zaal: zacht, en doffer naarmate hij uitsterft
  const F = ctx.sampleRate, galm = ctx.createConvolver(), ir = ctx.createBuffer(2, F * 1.9 | 0, F), nat = ctx.createGain(); nat.gain.value = .16;
  for (const k of [0, 1]) { const d = ir.getChannelData(k); let y = 0; for (let i = F * .018 | 0; i < d.length; i++) { y += ((Math.random() * 2 - 1) - y) * (.45 * Math.exp(-i / F * 2) + .05); d[i] = y * Math.exp(-i / F * 3.6) } } galm.buffer = ir; galm.connect(nat); nat.connect(rem); const mee = ctx.createGain(); mee.gain.value = .8; voorin.connect(mee); mee.connect(galm);
  const bron = (dicht, dof) => { const p = ctx.createPanner(), v = ctx.createGain(), mee = ctx.createGain(); p.panningModel = 'HRTF'; p.distanceModel = 'inverse'; p.refDistance = dicht; p.rolloffFactor = dof; v.connect(p); p.connect(rem); v.connect(mee); mee.connect(galm); mee.gain.value = .3; return { p, v } };
  const f = 22050, speel = (b, v, over = 0) => { const s = ctx.createBufferSource(); s.buffer = b; s.loop = true; s.connect(v); s.start(0, over) };
  plas = bron(1.6, 1.3); plas.v.gain.value = 0; plaatsen(plas.p, 0, 2.1, 0); const b = ctx.createBuffer(1, f * 11, f); b.copyToChannel(kabbelen(f, 11).subarray(0, f * 11), 0); speel(b, plas.v);
  laden = (async () => { // een voor een; wie dichtbij staat komt eerst. Op 22050 metingen per seconde uitgepakt, dat scheelt geheugen.
    const pak = new (window.OfflineAudioContext || window.webkitOfflineAudioContext)(1, 1, f);
    for (const { m, i } of mensen.map((m, i) => ({ m, i })).sort((a, b) => Math.hypot(a.m.x, a.m.z - 3) - Math.hypot(b.m.x, b.m.z - 3))) try {
      const r = await fetch(new URL(`geluid/gesprek-${String(i).padStart(2, '0')}.mp3`, import.meta.url)); if (!r.ok) continue;
      const b = await pak.decodeAudioData(await r.arrayBuffer()), s = bron(2, 1.25); s.m = m; s.v.gain.value = 0; plaatsen(s.p, m.x, 1.5, m.z); speel(b, s.v, stemmen.length % 3 ? Math.random() * b.duration : 0); stemmen.push(s);
    } catch (e) { console.warn('gesprek', i, e.message) }
  })();
}
// aan: speelt het geluid; water: spuit de fontein; oor: [plek, kijkpunt] van de kijker; mensen: de bezoekers, met plek en hoe zichtbaar ze zijn
export function geluid(aan, water, oor, mensen) {
  mensen = mensen.filter(m => !m.y); // de mensen op de galerij hoor je niet
  if (!klaar) { if (!aan || !mensen.length) return; maak(mensen) } if (aan && ctx.state === 'suspended') ctx.resume();
  const t = ctx.currentTime, l = ctx.listener, [o, d] = oor, r = d.map((v, i) => v - o[i]), m = Math.hypot(...r) || 1;
  if (l.positionX) { ['X', 'Y', 'Z'].forEach((k, i) => { l['position' + k].setTargetAtTime(o[i], t, .12); l['forward' + k].setTargetAtTime(r[i] / m, t, .12); l['up' + k].value = i === 1 ? 1 : 0 }) } else { l.setPosition(...o); l.setOrientation(...r.map(v => v / m), 0, 1, 0) }
  uit.gain.setTargetAtTime(aan ? .8 : 0, t, .35); plas.v.gain.setTargetAtTime(water ? .55 : 0, t, .3);
  for (const s of stemmen) s.v.gain.setTargetAtTime((.35 + .65 * s.m.aan) * demp * (lezer ? .6 : 1), t, .5); // wie opzij stapt, praat zachter
}
// Iemand in de zaal leest zacht een artikel voor; klaar wordt aangeroepen als het uit is.
export async function leesInZaal(url, gereed) {
  zwijg(); const deze = lezer = {}; try {
    const r = await fetch(url), b = await ctx.decodeAudioData(await r.arrayBuffer()); if (lezer !== deze) return;
    const s = deze.s = ctx.createBufferSource(); s.buffer = b; s.connect(voorin); s.onended = () => { if (lezer === deze) { lezer = null; gereed?.() } }; s.start(ctx.currentTime + .1); return true;
  } catch (e) { if (lezer === deze) { lezer = null; gereed?.() } console.warn('voorlezen', e.message) }
}
export function zwijg() { const l = lezer; lezer = null; try { l?.s?.stop() } catch { } }
export const dempen = ja => { demp = ja ? .25 : 1 }; // de zaal wordt stiller als een artikel in beeld wordt voorgelezen
export const geluidskaart = () => ctx && { ctx, uit, stemmen, plas, laden, get lezer() { return lezer } };
