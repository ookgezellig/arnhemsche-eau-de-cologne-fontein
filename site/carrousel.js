// Een rij bladen die je opzij schuift, met knoppen en een teller. Er kunnen meer rijen in zitten; dan kies je welke je ziet.
export function carrousel(vak, keuze = []) {
  const tel = vak.querySelector('.tel'), knop = s => vak.querySelector(`[data-stap="${s}"]`), rustig = matchMedia('(prefers-reduced-motion:reduce)');
  let ul = vak.querySelector('ul:not([hidden])'), w;
  const nu = () => { const m = ul.scrollLeft + ul.clientWidth / 2; let b = 0, d = 1e9; [...ul.children].forEach((c, i) => { const a = Math.abs(c.offsetLeft - ul.offsetLeft + c.offsetWidth / 2 - m); if (a < d) { d = a; b = i } }); return b };
  const toon = () => { const i = nu(), n = ul.children.length; tel.textContent = `${i + 1} van ${n}`; knop(-1).disabled = i === 0; knop(1).disabled = i === n - 1 };
  vak.querySelectorAll('[data-stap]').forEach(k => k.onclick = () => { const c = ul.children[Math.min(ul.children.length - 1, Math.max(0, nu() + +k.dataset.stap))]; ul.scrollTo({ left: c.offsetLeft - ul.offsetLeft - (ul.clientWidth - c.offsetWidth) / 2, behavior: rustig.matches ? 'auto' : 'smooth' }) });
  vak.querySelectorAll('ul').forEach(u => u.addEventListener('scroll', () => { clearTimeout(w); w = setTimeout(toon, 90) }, { passive: true }));
  keuze.forEach(k => k.onclick = () => { ul.hidden = true; ul = document.getElementById(k.dataset.bron); ul.hidden = false; keuze.forEach(a => a.setAttribute('aria-pressed', a === k)); toon() });
  toon();
}
