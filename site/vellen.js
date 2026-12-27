// De vellen en platen op de pagina Zelf maken: per manier een rij die je opzij schuift. Een klik op een vel opent het groot; downloaden gaat met de knoppen eronder.
import { vergroot } from './lichtbak.js';
let nr = 0;
export function vellen(ul) {
  const li = [...ul.children], id = ul.id ||= `vellen-${++nr}`, rustig = matchMedia('(prefers-reduced-motion:reduce)');
  const lijst = li.map(e => { const a = e.querySelector('a'); return { src: a.dataset.beeld || a.getAttribute('href'), titel: a.textContent.trim(), tekst: '', haal: [...e.querySelectorAll('a[download]')].map(d => ({ href: d.getAttribute('href'), naam: d.textContent })) } });
  li.forEach((e, n) => { const a = e.querySelector('a'); a.title = 'Bekijk groot'; a.setAttribute('aria-haspopup', 'dialog'); a.addEventListener('click', q => { if (q.ctrlKey || q.metaKey || q.shiftKey) return; q.preventDefault(); vergroot(lijst, n) }); e.querySelectorAll('a[download]').forEach(d => d.setAttribute('aria-label', `${d.textContent}: ${lijst[n].titel}`)) });
  const vak = document.createElement('div'), balk = document.createElement('div'), tel = document.createElement('span'), knop = (t, naam, s) => { const k = document.createElement('button'); k.type = 'button'; k.textContent = t; k.setAttribute('aria-label', naam); k.setAttribute('aria-controls', id); k.onclick = () => schuif(s); return k };
  const stap = () => li.length > 1 ? li[1].offsetLeft - li[0].offsetLeft : ul.clientWidth, past = () => Math.max(1, Math.floor((ul.clientWidth + 24) / stap())), eerste = () => Math.round(ul.scrollLeft / stap());
  const schuif = s => ul.scrollBy({ left: s * past() * stap(), behavior: rustig.matches ? 'instant' : 'smooth' }), terug = knop('←', 'Vorige vellen', -1), verder = knop('→', 'Volgende vellen', 1);
  const toon = () => { const a = eerste(), b = Math.min(li.length, a + past()), eind = ul.scrollLeft + ul.clientWidth >= ul.scrollWidth - 4; const v = eind ? Math.max(1, li.length - past() + 1) : a + 1, l = eind ? li.length : b; tel.textContent = `${v === l ? v : `${v} tot en met ${l}`} van ${li.length}`; terug.disabled = ul.scrollLeft < 4; verder.disabled = eind; balk.hidden = terug.disabled && eind };
  vak.className = 'vellenrij'; balk.className = 'vellenbalk'; ul.before(vak); balk.append(terug, tel, verder); vak.append(ul, balk);
  let w; ul.addEventListener('scroll', () => { clearTimeout(w); w = setTimeout(toon, 90) }, { passive: true }); new ResizeObserver(toon).observe(ul); toon();
}
