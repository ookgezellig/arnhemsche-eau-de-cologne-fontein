// De schuif tussen de oude foto (links) en het model (rechts). Helemaal links is alleen het model over; dan roept hij levend(true) aan.
// Je kunt overal in het beeld slepen. Staat hij helemaal links, dan pak je alleen de knop vast en is de rest vrij voor het 3D-model.
export const MIDDEN = 52; // halverwege de fontein op de foto
export function fotoschuif(el, { levend = () => { }, foto = () => { } } = {}) {
  const inp = el.querySelector('input'), rustig = matchMedia('(prefers-reduced-motion:reduce)'); let v = MIDDEN, los = false, loopt = 0, greep = null;
  const toon = n => { v = Math.max(0, Math.min(100, n)); el.style.setProperty('--s', v + '%'); inp.value = Math.round(v); inp.setAttribute('aria-valuetext', v ? `${Math.round(v)} procent foto` : 'Alleen het 3D-model'); const nu = v === 0; if (nu !== los) { los = nu; el.classList.toggle('levend', nu); if (nu) levend(); else foto() } };
  const stop = () => { cancelAnimationFrame(loopt); loopt = 0 };
  // zonder tussenstappen als iemand liever geen beweging ziet
  const naar = (n, ms = 450) => { stop(); if (rustig.matches || !ms) return toon(n); const van = v, t0 = performance.now(), stap = t => { const q = Math.min(1, Math.max(0, (t - t0) / ms)); toon(q === 1 ? n : van + (n - van) * q * q * (3 - 2 * q)); loopt = q < 1 ? requestAnimationFrame(stap) : 0 }; loopt = requestAnimationFrame(stap) };
  const plek = e => { const r = el.getBoundingClientRect(), n = (e.clientX - r.left - greep) / r.width * 100; toon(n < 2.5 ? 0 : n) };
  el.addEventListener('pointerdown', e => { if (e.button) return; const knop = e.target.closest('.streep'); if (los && !knop) return; stop(); const r = el.getBoundingClientRect(); greep = knop ? e.clientX - r.left - v / 100 * r.width : 0; el.setPointerCapture(e.pointerId); if (!knop) plek(e); inp.focus({ preventScroll: true, focusVisible: false }); e.preventDefault() });
  el.addEventListener('pointermove', e => { if (greep !== null && el.hasPointerCapture(e.pointerId)) plek(e) });
  for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) el.addEventListener(n, () => greep = null);
  inp.addEventListener('input', () => { stop(); toon(+inp.value) }); toon(MIDDEN);
  return { naar, zet: n => { stop(); toon(n) }, get stand() { return v }, get levend() { return los } };
}
