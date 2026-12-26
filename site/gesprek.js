// De gesprekspagina: filteren op dag, uur, wie er spreekt en wat erbij zit, een galerij van alle beelden en een lijst met alle links.
// De keuzes staan in het adres, bijvoorbeeld gesprek.html?dag=2026-12-26&uur=10&met=beeld. De inhoud komt uit scripts/website/bouw.py.
import { platen } from './platen.js';
platen('.beelden a');
const $ = s => document.querySelector(s), alle = (s, e = document) => [...e.querySelectorAll(s)], chat = $('.chat'), B = alle('.chat>.bericht'), NAAM = ['toon', 'dag', 'uur', 'wie', 'met'], K = Object.fromEntries(NAAM.map(n => [n, '']));
const wie = b => b.classList.contains('claude') ? 'claude' : 'olaf', past = (b, over) => NAAM.every(n => n === over || !K[n] || (n === 'toon' ? true : n === 'wie' ? wie(b) === K.wie : n === 'met' ? (K.met === 'beeld' ? b.querySelector('.beelden') : 'link' in b.dataset) : n === 'uur' && over === 'dag' ? true : b.dataset[n] === K[n]));
const opTijd = (e, over) => (over === 'dag' || !K.dag || e.dataset.dag === K.dag) && (over || !K.uur || e.dataset.uur === K.uur), klap = (b, open) => { const k = b.querySelector(':scope>button.meer'); if (k && b.classList.contains('dicht') === open) k.click() };
// lange berichten zijn ingeklapt
for (const b of B.filter(b => b.classList.contains('lang'))) { const k = document.createElement('button'); b.classList.add('dicht'); k.type = 'button'; k.className = 'meer'; k.textContent = 'Lees verder'; k.setAttribute('aria-expanded', false); k.onclick = () => { const d = b.classList.toggle('dicht'); k.textContent = d ? 'Lees verder' : 'Inklappen'; k.setAttribute('aria-expanded', !d); if (d) b.scrollIntoView({ block: 'nearest' }) }; b.append(k) }
const tel = (k, n) => { let s = k.querySelector('span'); if (!s) k.append(' ', s = document.createElement('span')); s.textContent = `(${n})`; k.disabled = !n && k.getAttribute('aria-pressed') !== 'true' };
// een onderdeel waar de telling bij hoort: berichten, beelden of links
const stukken = () => K.toon === 'beelden' ? alle('.beeldgalerij>li') : K.toon === 'links' ? alle('.linklijst .plekken>li') : null;
function teken() {
  if (!K.dag) K.uur = ''; const S = stukken(), telt = (over, f) => S ? S.filter(e => opTijd(e, over) && f(e)).length : B.filter(b => past(b, over) && f(b)).length;
  const u = $('#uren'), uren = K.dag ? [...new Set(B.filter(b => b.dataset.dag === K.dag).map(b => b.dataset.uur))].sort((a, b) => a - b) : []; if (u.dataset.dag !== K.dag) { u.dataset.dag = K.dag; u.replaceChildren(...uren.map(h => { const k = document.createElement('button'); k.type = 'button'; k.dataset.f = 'uur'; k.dataset.w = h; k.textContent = h + ' uur'; return k })) } u.hidden = !uren.length;
  alle('[data-f]').forEach(k => { const { f, w } = k.dataset; k.setAttribute('aria-pressed', K[f] === w); if (f === 'dag') tel(k, telt('dag', e => e.dataset.dag === w)); if (f === 'uur') tel(k, telt('uur', e => e.dataset.uur === w)); if (f === 'wie') tel(k, B.filter(b => past(b, 'wie') && wie(b) === w).length); if (f === 'met') tel(k, B.filter(b => past(b, 'met') && (w === 'beeld' ? b.querySelector('.beelden') : 'link' in b.dataset)).length) });
  alle('.alleengesprek').forEach(e => e.hidden = !!K.toon); chat.hidden = !!K.toon; $('.beeldgalerij').hidden = K.toon !== 'beelden'; $('.linklijst').hidden = K.toon !== 'links'; const gefilterd = !!(K.dag || K.wie || K.met); chat.classList.toggle('gefilterd', gefilterd); let n = 0, wat = 'berichten';
  if (!K.toon) { for (const b of B) { const ja = past(b); b.hidden = !ja; n += ja } alle('.chat>h2').forEach(h => h.hidden = !B.some(b => !b.hidden && b.dataset.dag === h.dataset.dag)); $('.geen').hidden = !!n }
  else if (K.toon === 'beelden') { S.forEach(e => e.hidden = !opTijd(e)); n = S.filter(e => !e.hidden).length; wat = n === 1 ? 'beeld' : 'beelden' }
  else { S.forEach(e => e.hidden = !opTijd(e)); alle('.linklijst section').forEach(s => { let m = 0; alle(':scope>ul>li', s).forEach(l => { l.hidden = !l.querySelector('.plekken>li:not([hidden])'); m += !l.hidden }); s.hidden = !m; s.querySelector('h2 span').textContent = `(${m})`; n += m }); wat = n === 1 ? 'link' : 'verschillende links' }
  if (!K.toon && n === 1) wat = 'bericht'; $('.facetstand').textContent = `${n} ${wat}`; $('.wis').hidden = !gefilterd && !K.uur;
}
function schrijf() { const p = new URLSearchParams(location.search); NAAM.forEach(n => K[n] ? p.set(n, K[n]) : p.delete(n)); history.pushState(null, '', location.pathname + (p.size ? '?' + p : '')) }
const top = () => { const e = $('#inhoud .chat:not([hidden]),#inhoud .beeldgalerij:not([hidden]),#inhoud .linklijst:not([hidden])'); if (e.getBoundingClientRect().top < 0) scrollTo({ top: scrollY + $('.gesprekvak').getBoundingClientRect().top - 110, behavior: 'instant' }) };
$('#facetvak').addEventListener('click', e => { const k = e.target.closest('[data-f]'); if (k) { const { f, w } = k.dataset; K[f] = K[f] === w ? '' : w; if (f === 'dag') K.uur = ''; if (f === 'toon' && w) K.wie = K.met = ''; teken(); schrijf(); top() } if (e.target.closest('.wis')) { K.dag = K.uur = K.wie = K.met = ''; teken(); schrijf(); top(); $('[data-f=dag]').focus() } });
$('.facetknop').onclick = () => { const o = $('.facetten').classList.toggle('open'); $('.facetknop').setAttribute('aria-expanded', o) };
// naar een bericht in het gesprek: filters weg, bericht helemaal open en even gemarkeerd
function naar(id, focus) {
  const b = document.getElementById(id); if (!b?.classList.contains('bericht')) return false; if (K.toon || b.hidden) { NAAM.forEach(n => K[n] = ''); teken() } klap(b, true); if (/^p\d+$/.test(id) && b.nextElementSibling?.classList.contains('claude')) klap(b.nextElementSibling, true);
  alle('.bericht.hier').forEach(x => x.classList.remove('hier')); b.classList.add('hier'); const ga = () => b.scrollIntoView({ block: 'start', behavior: 'instant' }); ga(); requestAnimationFrame(() => { ga(); setTimeout(ga, 120) }); if (focus) { b.tabIndex = -1; b.focus({ preventScroll: true }) } return true;
}
// bij een gefilterd bericht: een link om het in het gesprek te zien
for (const b of B) { const t = b.querySelector('time'), a = document.createElement('a'); a.className = 'plaats'; a.href = '#' + b.id; a.textContent = 'Toon in het gesprek'; t.after(a) }
document.addEventListener('click', e => { const a = e.target.closest('.beeldgalerij a,.plekken a,.plaats'); if (!a || e.ctrlKey || e.metaKey || e.shiftKey) return; e.preventDefault(); const id = a.hash.slice(1); history.pushState(null, '', location.pathname + '#' + id); naar(id, true) });
$('.spring a[href="#einde"]').onclick = e => { e.preventDefault(); if (K.toon) { K.toon = ''; teken(); schrijf() } B.filter(b => !b.hidden).at(-1)?.scrollIntoView({ block: 'end', behavior: 'instant' }) };
const lees = () => { const p = new URLSearchParams(location.search); NAAM.forEach(n => K[n] = p.get(n) || ''); if (!['', 'beelden', 'links'].includes(K.toon)) K.toon = ''; teken(); if (location.hash) naar(decodeURIComponent(location.hash.slice(1))) };
addEventListener('popstate', lees); lees();
