// Een rij bladen die je opzij schuift, met pijlen, paginanummers en bij een lange rij een schuif.
// Er kunnen meer rijen in zitten; dan kies je welke je ziet. Elke rij onthoudt waar je was.
export function carrousel(vak, keuze = []) {
  const tel = vak.querySelector('.tel'), rij = vak.querySelector('.nummers'), schuif = vak.querySelector('.snel'), balk = schuif.querySelector('input'), bij = schuif.querySelector('output');
  const knop = s => vak.querySelector(`[data-stap="${s}"]`), rustig = matchMedia('(prefers-reduced-motion:reduce)'), smal = matchMedia('(max-width:760px)'), plek = new Map();
  let ul = vak.querySelector('ul.rij:not([hidden])'), w, doel = null, sleept = false;
  const nu = () => { const m = ul.scrollLeft + ul.clientWidth / 2; let b = 0, d = 1e9; [...ul.children].forEach((c, i) => { const a = Math.abs(c.offsetLeft - ul.offsetLeft + c.offsetWidth / 2 - m); if (a < d) { d = a; b = i } }); return b };
  // Altijd evenveel vakjes, zodat de knoppen niet verspringen: eerste, laatste, de buren van waar je bent, en puntjes ertussen.
  const reeks = (i, n) => {
    const S = smal.matches ? 7 : 9; if (n <= S) return [...Array(n).keys()];
    const r = (S - 5) / 2; if (i <= r + 1) return [...Array(S - 2).keys(), null, n - 1]; if (i >= n - r - 2) return [0, null, ...Array.from({ length: S - 2 }, (_, k) => n - S + 2 + k)];
    return [0, null, ...Array.from({ length: S - 4 }, (_, k) => i - r + k), null, n - 1];
  };
  const toon = (i = nu()) => {
    const n = ul.children.length, had = rij.contains(document.activeElement); plek.set(ul, i); tel.textContent = `${i + 1} van ${n}`; knop(-1).disabled = i === 0; knop(1).disabled = i === n - 1;
    rij.replaceChildren(...reeks(i, n).map(k => { const e = document.createElement(k === null ? 'span' : 'button'); if (k === null) { e.textContent = '…'; e.setAttribute('aria-hidden', 'true') } else { e.type = 'button'; e.textContent = k + 1; e.setAttribute('aria-label', `Naar ${k + 1} van ${n}`); if (k === i) e.setAttribute('aria-current', 'true'); e.onclick = () => naar(k) } return e }));
    if (had) rij.querySelector('[aria-current]').focus({ preventScroll: true });
    schuif.hidden = n < 13; balk.max = n; if (!sleept) balk.value = i + 1; const t = ul.children[i].querySelector('h3')?.textContent || ''; bij.textContent = `${i + 1} van ${n}: ${t}`; balk.setAttribute('aria-valuetext', bij.textContent);
  };
  const naar = (i, direct = false) => {
    i = Math.min(ul.children.length - 1, Math.max(0, i)); const c = ul.children[i], ver = Math.abs(i - nu()) > 2; doel = i; clearTimeout(w); w = setTimeout(klaar, 900);
    ul.scrollTo({ left: c.offsetLeft - ul.offsetLeft - (ul.clientWidth - c.offsetWidth) / 2, behavior: direct || ver || rustig.matches ? 'instant' : 'smooth' }); toon(i);
  };
  // welke rij en welk nummer staan in het adres, zodat je een bron kunt delen: ?rij=krantbladen&nr=12#bronnen
  const adres = () => { const p = new URLSearchParams(location.search), i = nu(); p.delete('rij'); p.delete('nr'); if (ul !== eerste) p.set('rij', ul.id); if (i || ul !== eerste) p.set('nr', i + 1); const u = location.pathname + (p.size ? '?' + p : '') + (p.has('nr') ? '#bronnen' : location.hash); if (u !== location.pathname + location.search + location.hash) history.replaceState(history.state, '', u) };
  const eerste = ul; let zelf = false; const klaar = () => { doel = null; toon(); if (zelf) { zelf = false; adres() } };
  for (const t of ['click', 'pointerdown', 'keydown', 'wheel', 'touchstart']) vak.addEventListener(t, () => { zelf = true }, { passive: true, capture: true });
  vak.querySelectorAll('[data-stap]').forEach(k => k.onclick = () => naar((doel ?? nu()) + +k.dataset.stap));
  vak.querySelectorAll('ul.rij').forEach(u => u.addEventListener('scroll', () => { if (u !== ul) return; clearTimeout(w); w = setTimeout(klaar, 120) }, { passive: true }));
  balk.oninput = () => { sleept = true; naar(balk.value - 1, true) }; balk.onchange = () => { sleept = false };
  keuze.forEach(k => k.onclick = () => { const i = plek.get(document.getElementById(k.dataset.bron)) || 0; plek.set(ul, doel ?? nu()); ul.hidden = true; ul = document.getElementById(k.dataset.bron); ul.hidden = false; zelf = true; keuze.forEach(a => a.setAttribute('aria-pressed', a === k)); naar(i, true) });
  smal.addEventListener('change', () => toon()); addEventListener('resize', () => { const i = plek.get(ul); if (i !== nu()) naar(i, true) });
  toon();
  const p = new URLSearchParams(location.search), k = keuze.find(k => k.dataset.bron === p.get('rij')); if (k && k.dataset.bron !== ul.id) { ul.hidden = true; ul = document.getElementById(k.dataset.bron); ul.hidden = false; keuze.forEach(a => a.setAttribute('aria-pressed', a === k)) } if (+p.get('nr') > 0) naar(p.get('nr') - 1, true);
}
