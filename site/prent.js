// Een bericht of afbeelding van de muur in het middelste deel van de kijker. Zoomen en schuiven, zoals een onderdeel draait.
export function prent(vak) {
  const h = document.createElement('div'); h.className = 'prent'; h.hidden = true; h.tabIndex = 0; h.setAttribute('role', 'group');
  h.innerHTML = '<img alt="" draggable="false"><div class="prentknoppen"><button type="button" data-p="1.5" aria-label="Inzoomen">+</button><button type="button" data-p=".667" aria-label="Uitzoomen">−</button><button type="button" data-p="0">Hele beeld</button></div>';
  vak.append(h); const img = h.querySelector('img'), klem = (v, a, b) => Math.min(b, Math.max(a, v)), RAND = 16;
  let nb = 1, nh = 1, B = 1, x = 0, y = 0, scherpte = 1, nu = null, eigen = false;
  const ruim = () => [h.clientWidth, h.clientHeight], heel = () => { const [b, k] = ruim(); return Math.max(40, Math.min(b - 2 * RAND, (k - 2 * RAND) * nb / nh, scherpte * 1.5)) };
  // Een lang krantenbericht past in de hoogte, maar is dan niet te lezen. Begin daarom leesbaar, bovenaan.
  const leesbaar = () => { const [b, k] = ruim(), p = heel(); return nh / nb > 1.5 && p < 420 ? klem(Math.min(b - 2 * RAND, 460), p, scherpte * 1.5) : p };
  function zet() { const [b, k] = ruim(), H = B * nh / nb; x = B <= b - 2 * RAND ? (b - B) / 2 : klem(x, b - B - RAND, RAND); y = H <= k - 2 * RAND ? (k - H) / 2 : klem(y, k - H - RAND, RAND); img.style.width = B + 'px'; img.style.height = H + 'px'; img.style.transform = `translate(${x}px,${y}px)` }
  function zoom(f, px, py) { const n = klem(B * f, heel(), Math.max(heel() * 2, scherpte * 3)); f = n / B; x = px - (px - x) * f; y = py - (py - y) * f; B = n; eigen = true; zet() }
  const midden = f => { const [b, k] = ruim(); zoom(f, b / 2, k / 2) }, begin = heelBeeld => { B = heelBeeld ? heel() : leesbaar(); x = y = RAND; eigen = !!heelBeeld; zet() };
  h.querySelectorAll('[data-p]').forEach(k => k.onclick = () => +k.dataset.p ? midden(+k.dataset.p) : begin(true));
  h.addEventListener('wheel', e => { e.preventDefault(); const r = h.getBoundingClientRect(); zoom(Math.exp(-e.deltaY * (e.deltaMode ? .05 : e.ctrlKey ? .01 : .0018)), e.clientX - r.left, e.clientY - r.top) }, { passive: false });
  h.addEventListener('dblclick', e => { if (e.target.closest('button')) return; const r = h.getBoundingClientRect(); zoom(2, e.clientX - r.left, e.clientY - r.top) });
  h.addEventListener('keydown', e => { if (e.ctrlKey || e.metaKey || e.altKey) return; const p = { ArrowLeft: [60, 0], ArrowRight: [-60, 0], ArrowUp: [0, 60], ArrowDown: [0, -60] }[e.key], z = { '+': 1.3, '=': 1.3, '-': .77 }[e.key]; if (p) { x += p[0]; y += p[1]; zet(); e.preventDefault() } else if (z) midden(z) });
  const v = new Map();
  h.addEventListener('pointerdown', e => { if (e.button || e.target.closest('button')) return; v.set(e.pointerId, [e.clientX, e.clientY]); h.setPointerCapture(e.pointerId) });
  h.addEventListener('pointermove', e => {
    const oud = v.get(e.pointerId); if (!oud) return; const p = [e.clientX, e.clientY], ander = [...v].find(([i]) => i !== e.pointerId)?.[1], r = h.getBoundingClientRect(), f = ander ? .5 : 1; v.set(e.pointerId, p); x += (p[0] - oud[0]) * f; y += (p[1] - oud[1]) * f; eigen = true;
    if (ander) zoom(Math.hypot(p[0] - ander[0], p[1] - ander[1]) / (Math.hypot(oud[0] - ander[0], oud[1] - ander[1]) || 1), (p[0] + ander[0]) / 2 - r.left, (p[1] + ander[1]) / 2 - r.top); else zet();
  });
  for (const t of ['pointerup', 'pointercancel']) h.addEventListener(t, e => v.delete(e.pointerId));
  new ResizeObserver(() => { if (!h.hidden && h.clientWidth) { if (eigen) { B = Math.max(B, heel()); zet() } else begin() } }).observe(h);
  const laad = async s => { const i = new Image(); i.src = s; await i.decode(); return i };
  return async b => { // b: { src, scherp, titel } of null om te sluiten
    nu = b; h.hidden = !b; if (!b) return; h.setAttribute('aria-label', `${b.titel}. Sleep om te schuiven, scrol om te zoomen.`); img.alt = b.titel; img.style.visibility = 'hidden'; eigen = false;
    try { const i = await laad(b.src); if (nu !== b) return; nb = i.naturalWidth; nh = i.naturalHeight; scherpte = nb * (b.scherp ? 2 : 1); img.src = b.src; begin(); img.style.visibility = ''; if (b.scherp) { const g = await laad(b.scherp); if (nu === b) { scherpte = g.naturalWidth; img.src = b.scherp } } } catch { if (nu === b) img.style.visibility = '' }
  };
}
