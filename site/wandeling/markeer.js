// De zoekwoorden herkennen, en ze roze maken op de pagina waar een zoekresultaat naartoe gaat (?zoek=...). Geel is voor het voorlezen.
export const glad = t => [...t.toLowerCase()].map(c => c.normalize('NFD')[0].replace(/[’‘`]/, "'")).join('');
// Oude spelling: wie Arnhemsche of zoo intikt, vindt ook Arnhemse en zo
const nieuw = w => w.replace(/sch(?=en?$|e?$)/, 's').replace(/([aeou])\1(?=[bcdfgklmnprstvz][aeiou])/g, '$1').replace(/oo$/, 'o');
const wacht = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
export const delen = q => (glad(q).match(/"[^"]+"|[^\s"]+/g) || []).map(d => d.replace(/"/g, '').trim()).filter(d => d.length > 1).map(d => new RegExp([...new Set([d, nieuw(d)])].map(w => w.length < 5 ? wacht(w) : [...w].map(wacht).join('(?:-\\s?)?')).join('|'), 'g')); // proefflacon vindt ook proef-flacon, en een woord dat op het eind van de regel is afgebroken
// waar de zoekwoorden in een stuk tekst staan: [begin, eind], op volgorde en zonder overlap
export const vinder = q => { const R = delen(q); return t => { const g = glad(t), P = R.flatMap(r => [...g.matchAll(r)].map(m => [m.index, m.index + m[0].length])).sort((a, b) => a[0] - b[0]), uit = []; for (const [a, b] of P) { const v = uit.at(-1); if (v && a < v[1]) v[1] = Math.max(b, v[1]); else uit.push([a, b]) } return uit } };
// de zoekwoorden roze maken in een overgeschreven tekst, ook als elk woord een eigen element heeft; geeft het aantal terug
export function markeerTekst(bak, vind) {
  let n = 0; for (const p of bak.querySelectorAll('p:not(.tekstnoot)')) {
    const K = [], loop = document.createTreeWalker(p, NodeFilter.SHOW_TEXT); let t = ''; while (loop.nextNode()) { K.push([t.length, loop.currentNode]); t += loop.currentNode.data } K.reverse();
    for (const [a, b] of vind(t).reverse()) { n++; for (const [van, k] of K) { const x = Math.max(a - van, 0), y = Math.min(b - van, k.data.length); if (x >= y || !k.data.slice(x, y).trim()) continue; const r = document.createRange(); r.setStart(k, x); r.setEnd(k, y); r.surroundContents(document.createElement('mark')) } }
  } return n;
}
export function markeer(q) {
  const vind = vinder(q), hoofd = document.querySelector('main') || document.body, knopen = [], loop = document.createTreeWalker(hoofd, NodeFilter.SHOW_TEXT, { acceptNode: n => n.parentElement.closest('nav,script,style,button,select,svg,mark,input,textarea') ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT });
  while (loop.nextNode()) if (loop.currentNode.data.trim()) knopen.push(loop.currentNode);
  const uit = []; for (const n of knopen) for (const [a, b] of vind(n.data).reverse()) { const r = document.createRange(), m = document.createElement('mark'); r.setStart(n, a); r.setEnd(n, b); m.className = 'zoekwoord'; r.surroundContents(m); uit.push(m) }
  if (!uit.length) return 0;
  // naar het eerste zoekwoord in het gevonden hoofdstuk
  const kop = document.getElementById(decodeURIComponent(location.hash.slice(1))), alle = [...hoofd.querySelectorAll('.zoekwoord')], na = kop ? alle.filter(m => kop.contains(m) || kop.compareDocumentPosition(m) & 4) : alle, doel = na[0] || alle[0];
  for (let d = doel.closest('details'); d; d = d.parentElement.closest('details')) d.open = true;
  const ga = () => { const k = kop?.getBoundingClientRect().top, y = doel.getBoundingClientRect().top; if (kop && y - k < innerHeight * .7) kop.scrollIntoView({ behavior: 'instant' }); else doel.scrollIntoView({ block: 'center', behavior: 'instant' }) };
  let zelf = false; for (const e of ['wheel', 'touchstart', 'keydown', 'pointerdown']) addEventListener(e, () => { zelf = true }, { once: true, passive: true });
  ga(); if (document.readyState !== 'complete') addEventListener('load', () => zelf || ga(), { once: true }); document.fonts?.ready.then(() => zelf || ga()); { const o = new ResizeObserver(() => zelf || ga()); o.observe(document.body); setTimeout(() => o.disconnect(), 5000) } // de pagina verschuift nog als beelden en het 3D-model laden
  return uit.length;
}
