// Vergroting van een bronbeeld over de pagina heen. Begint ingezoomd op het onderdeel; daarna kan de kijker zoomen,
// schuiven, de hele afbeelding oproepen en doorbladeren.
// lijst: [{ src, scherp, titel, tekst, vak }]; vak is de plek van het onderdeel als [x, y, breed, hoog], elk van 0 tot 1.
// haal: [{ href, naam }], knoppen om het beeld te downloaden.
// url en bij: link naar de oorspronkelijke pagina en de naam daarvan.
// scherp is een grotere versie van hetzelfde beeld, die pas wordt geladen als de vergroting opengaat.
import { bronregel, plekregel } from './herkomst.js';
let bak, vlak, plaat, img, hok, lijst = [], nr = 0;
let nb = 1, nh = 1, B = 1, x = 0, y = 0, scherpte = 1; // vorm van het beeld; getoonde breedte en plek; breedte van de scherpste versie
const klem = (v, a, b) => Math.min(b, Math.max(a, v)), q = s => bak.querySelector(s);
const heel = () => Math.min(vlak.clientWidth, vlak.clientHeight * nb / nh, scherpte * 2), grootst = () => Math.max(heel() * 2, scherpte * 4);

function maak() {
  bak = document.createElement('dialog'); bak.className = 'lichtbak'; bak.setAttribute('aria-label', 'Vergroting van de bron');
  bak.innerHTML = `<div class="lb-boven"><span class="lb-tel" aria-live="polite"></span><div class="lb-zoom"><button type="button" class="lb-wissel"></button><button type="button" data-z="1.5" aria-label="Inzoomen">+</button><button type="button" data-z=".667" aria-label="Uitzoomen">−</button></div><button type="button" class="lb-dicht">Sluiten</button></div>
   <div class="lb-beeld"><div class="lb-lijst"><img alt="" draggable="false"><i></i></div></div>
   <div class="lb-onder"><button type="button" data-lb="-1" aria-label="Vorig beeld">←</button><p><strong></strong><span></span> <b></b><em></em><small class="lb-haal"></small></p><button type="button" data-lb="1" aria-label="Volgend beeld">→</button></div>`;
  document.body.append(bak); vlak = q('.lb-beeld'); plaat = q('.lb-lijst'); img = q('img'); hok = q('.lb-lijst i');
  q('.lb-dicht').onclick = () => bak.close();
  bak.querySelectorAll('[data-lb]').forEach(k => k.onclick = () => toon(nr + +k.dataset.lb));
  bak.querySelectorAll('[data-z]').forEach(k => k.onclick = () => zoom(+k.dataset.z, vlak.clientWidth / 2, vlak.clientHeight / 2, true));
  q('.lb-wissel').onclick = () => isHeel() ? naarDetail(true) : naarHeel(true);
  bak.addEventListener('keydown', e => {
    const s = { ArrowLeft: -1, ArrowRight: 1 }[e.key], z = { '+': 1.5, '=': 1.5, '-': .667 }[e.key];
    if (s && lijst.length > 1) { e.preventDefault(); toon(nr + s) } else if (z && !e.ctrlKey && !e.metaKey) zoom(z, vlak.clientWidth / 2, vlak.clientHeight / 2, true); else if (e.key === '0' && !e.ctrlKey && !e.metaKey) naarHeel(true);
    e.stopPropagation();
  });
  vlak.addEventListener('wheel', e => { e.preventDefault(); const r = vlak.getBoundingClientRect(); zoom(Math.exp(-e.deltaY * (e.deltaMode ? .05 : e.ctrlKey ? .01 : .0018)), e.clientX - r.left, e.clientY - r.top) }, { passive: false });
  // slepen en knijpen
  const v = new Map(); let ver = 0;
  vlak.addEventListener('pointerdown', e => { if (e.button) return; if (!v.size) ver = 0; v.set(e.pointerId, [e.clientX, e.clientY]); vlak.setPointerCapture(e.pointerId); plaat.classList.remove('glijdt') });
  vlak.addEventListener('pointermove', e => {
    const oud = v.get(e.pointerId); if (!oud) return; const nieuw = [e.clientX, e.clientY], ander = [...v].find(([i]) => i !== e.pointerId)?.[1], r = vlak.getBoundingClientRect(); v.set(e.pointerId, nieuw);
    const f = ander ? .5 : 1; x += (nieuw[0] - oud[0]) * f; y += (nieuw[1] - oud[1]) * f; ver += Math.hypot(nieuw[0] - oud[0], nieuw[1] - oud[1]);
    if (ander) { const a = Math.hypot(oud[0] - ander[0], oud[1] - ander[1]), b = Math.hypot(nieuw[0] - ander[0], nieuw[1] - ander[1]); zoom(b / (a || 1), (nieuw[0] + ander[0]) / 2 - r.left, (nieuw[1] + ander[1]) / 2 - r.top) } else zet();
  });
  const los = e => { const laatste = v.size === 1 && v.has(e.pointerId); v.delete(e.pointerId); if (laatste && e.type === 'pointerup' && ver < 6) { const r = vlak.getBoundingClientRect(), a = e.clientX - r.left, b = e.clientY - r.top; if (a < x || a > x + B || b < y || b > y + B * nh / nb) bak.close() } };
  vlak.addEventListener('pointerup', los); vlak.addEventListener('pointercancel', los);
  vlak.addEventListener('dblclick', e => { const r = vlak.getBoundingClientRect(); zoom(2, e.clientX - r.left, e.clientY - r.top, true) });
  addEventListener('resize', () => { if (bak.open) naarDetail() });
}
const isHeel = () => B <= heel() * 1.02;
function zet(glij) {
  const b = vlak.clientWidth, h = vlak.clientHeight, H = B * nh / nb; plaat.classList.toggle('glijdt', !!glij);
  x = B <= b ? (b - B) / 2 : klem(x, b - B, 0); y = H <= h ? (h - H) / 2 : klem(y, h - H, 0);
  plaat.style.width = B + 'px'; plaat.style.height = H + 'px'; plaat.style.transform = `translate(${x}px,${y}px)`;
  const w = q('.lb-wissel'); w.textContent = isHeel() ? 'Naar het detail' : 'Hele afbeelding'; w.style.visibility = isHeel() && !lijst[nr].vak ? 'hidden' : '';
}
function zoom(f, px, py, glij) { const n = klem(B * f, heel(), grootst()); f = n / B; x = px - (px - x) * f; y = py - (py - y) * f; B = n; zet(glij) }
function naarHeel(glij) { B = heel(); zet(glij) }
function naarDetail(glij) {
  const v = lijst[nr].vak; if (!v) return naarHeel(glij); const b = vlak.clientWidth, h = vlak.clientHeight;
  B = klem(Math.min(.62 * b / v[2], .62 * h / (v[3] * nh / nb)), heel(), grootst()); x = b / 2 - (v[0] + v[2] / 2) * B; y = h / 2 - (v[1] + v[3] / 2) * B * nh / nb; zet(glij);
}
async function toon(n) {
  nr = (n + lijst.length) % lijst.length; const b = lijst[nr], ik = nr; plaat.style.visibility = 'hidden'; img.alt = b.titel;
  q('strong').textContent = b.titel; q('.lb-onder span').textContent = b.tekst; q('.lb-onder b').replaceChildren(bronregel(b)); q('.lb-onder em').textContent = plekregel(b); q('.lb-haal').replaceChildren(...(b.haal || []).map(h => Object.assign(document.createElement('a'), { href: h.href, download: '', textContent: h.naam }))); q('.lb-tel').textContent = lijst.length > 1 ? `${nr + 1} van ${lijst.length}` : ''; bak.querySelectorAll('[data-lb]').forEach(k => k.hidden = lijst.length < 2);
  hok.hidden = !b.vak; if (b.vak) ['left', 'top', 'width', 'height'].forEach((s, i) => hok.style[s] = b.vak[i] * 100 + '%');
  // een kloppend blok in de vorm van het beeld, zolang dat onderweg is
  const vak = q('.lb-beeld'), blok = setTimeout(() => { if (geldt()) vak.classList.add('laadt') }, 250), klaar = () => { clearTimeout(blok); vak.classList.remove('laadt') }; vak.style.setProperty('--vorm', '4/3'); vak.classList.remove('laadt');
  const laad = async s => { const i = new Image(); i.src = s; const t = setInterval(() => { if (i.naturalWidth) { clearInterval(t); if (geldt()) vak.style.setProperty('--vorm', `${i.naturalWidth}/${i.naturalHeight}`) } }, 40); try { await i.decode() } finally { clearInterval(t) } return i }, geldt = () => bak.open && lijst[nr] === b && nr === ik;
  try {
    const i = await laad(b.src); if (!geldt()) return; klaar(); nb = i.naturalWidth; nh = i.naturalHeight; scherpte = nb * (b.scherp ? 2 : 1); img.src = b.src; naarDetail(); plaat.style.visibility = '';
    if (b.scherp) { const g = await laad(b.scherp); if (geldt()) { scherpte = g.naturalWidth; img.src = b.scherp } }
  } catch (e) { if (geldt()) klaar(), q('.lb-onder span').textContent = 'Dit beeld kan niet worden geladen.' }
}
export function vergroot(l, n = 0) { if (!bak) maak(); lijst = l; bak.showModal(); toon(n) }
