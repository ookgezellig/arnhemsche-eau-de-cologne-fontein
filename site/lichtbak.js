// Vergroting van een bronbeeld over de pagina heen, met onderschrift en doorbladeren.
// lijst: [{ src, titel, tekst, vak }]; vak is de plek van een onderdeel als [x, y, breed, hoog], elk van 0 tot 1.
let bak, lijst = [], nr = 0;
function maak() {
  bak = document.createElement('dialog'); bak.className = 'lichtbak'; bak.setAttribute('aria-label', 'Vergroting van de bron');
  bak.innerHTML = `<div class="lb-boven"><span class="lb-tel" aria-live="polite"></span><button type="button" class="lb-dicht">Sluiten</button></div>
   <div class="lb-beeld"><div class="lb-lijst"><img alt=""><i></i></div></div>
   <div class="lb-onder"><button type="button" data-lb="-1" aria-label="Vorig beeld">←</button><p><strong></strong><span></span></p><button type="button" data-lb="1" aria-label="Volgend beeld">→</button></div>`;
  document.body.append(bak);
  bak.querySelector('.lb-dicht').onclick = () => bak.close();
  bak.querySelectorAll('[data-lb]').forEach(k => k.onclick = () => toon(nr + +k.dataset.lb));
  bak.addEventListener('click', e => { if (e.target === bak || e.target.matches('.lb-beeld')) bak.close() });
  bak.addEventListener('keydown', e => { const s = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (s && lijst.length > 1) { e.preventDefault(); toon(nr + s) } e.stopPropagation() });
  let x0 = null; const v = bak.querySelector('.lb-beeld');
  v.addEventListener('touchstart', e => x0 = e.touches.length === 1 ? e.touches[0].clientX : null, { passive: true });
  v.addEventListener('touchend', e => { if (x0 === null || lijst.length < 2) return; const d = e.changedTouches[0].clientX - x0; if (Math.abs(d) > 50) toon(nr + (d < 0 ? 1 : -1)); x0 = null });
  const i = bak.querySelector('img'); i.onload = pas; addEventListener('resize', () => bak.open && pas());
}
// het beeld zo groot mogelijk, zonder uitrekken; kleine bronnen hooguit twee keer vergroot
function pas() {
  const i = bak.querySelector('img'), v = bak.querySelector('.lb-beeld'), k = Math.min(v.clientWidth / i.naturalWidth, v.clientHeight / i.naturalHeight, 2);
  if (!i.naturalWidth) return; i.style.width = Math.floor(i.naturalWidth * k) + 'px'; i.style.height = Math.floor(i.naturalHeight * k) + 'px'; i.style.visibility = ''; kader();
}
function kader() { const q = bak.querySelector('.lb-lijst i'), v = lijst[nr].vak; q.hidden = !v; if (v) ['left', 'top', 'width', 'height'].forEach((s, n) => q.style[s] = v[n] * 100 + '%') }
function toon(n) {
  nr = (n + lijst.length) % lijst.length; const b = lijst[nr], i = bak.querySelector('img');
  bak.querySelector('.lb-lijst i').hidden = true; i.style.visibility = 'hidden'; i.alt = b.titel; i.src = b.src; if (i.complete) pas();
  bak.querySelector('strong').textContent = b.titel; bak.querySelector('.lb-onder span').textContent = b.tekst;
  bak.querySelector('.lb-tel').textContent = lijst.length > 1 ? `${nr + 1} van ${lijst.length}` : ''; bak.querySelectorAll('[data-lb]').forEach(k => k.hidden = lijst.length < 2);
}
export function vergroot(l, n = 0) { if (!bak) maak(); lijst = l; bak.showModal(); toon(n) }
