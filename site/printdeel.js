// De printbestanden bij een onderdeel of figuur: knoppen onder het beeld en een lijstje in de uitleg.
import { printstukken } from './printbestanden.js';
const maak = (t, o = {}, ...k) => { const e = Object.assign(document.createElement(t), o); e.append(...k); return e }, NAAM = n => { const t = n.replace(/_/g, ' ').replace(/-/g, ' '); return t[0].toUpperCase() + t.slice(1) }, komma = v => String(v).replace('.', ',');
const FIGUREN = { hoge_hoed: 'Man met hoge hoed', bolhoed: 'Man met bolhoed', dame: 'De vrouw in het wit' };
export function printdeel(id, titel, vak, knoppen) {
  const l = id ? printstukken(id) : []; vak.replaceChildren(); knoppen.replaceChildren(); knoppen.hidden = !l.length; vak.hidden = !l.length && id !== 'stang';
  if (id === 'stang') vak.append(maak('h3', { textContent: 'Zelf maken' }), maak('p', { className: 'printlet' }, 'De stang print je niet. Je zaagt hem van een messing staafje van 2 mm: twee stukken van 242 mm en een kort stuk van 25,4 mm.'));
  if (!l.length) return;
  const link = (b, soort, tekst, wat) => { const a = maak('a', { href: b[soort], download: b[soort].split('/').pop(), textContent: tekst }); a.setAttribute('aria-label', `${tekst}: ${wat}`); return a }, KLEUR = '3MF met kleuren', KAAL = 'STL zonder kleuren';
  vak.append(maak('h3', { textContent: 'Zelf printen' }), ...l.map(([n, b]) => {
    const wat = l.length > 1 ? NAAM(n) : FIGUREN[n] || titel, k = maak('span', { className: 'printkleur' }); k.setAttribute('aria-hidden', 'true'); k.append(...b.kleuren.map(h => { const i = maak('i'); i.style.background = h; return i }));
    return maak('div', { className: 'printstuk' }, ...(l.length > 1 ? [maak('strong', { textContent: wat })] : []), maak('p', {}, link(b, 'mf', KLEUR, wat), ' ', link(b, 'stl', KAAL, wat)), maak('p', { className: 'printmaat' }, k, ` ${b.maat.map(v => komma(Math.round(v))).join(' × ')} mm, ${b.kleuren.length === 1 ? 'één kleur' : b.kleuren.length + ' kleuren'}${b.aantal > 1 ? `, ${b.aantal} keer printen` : ''}`));
  }), maak('p', { className: 'printlet' }, 'Schaal 1:12,8, zoals de hele fontein. Er is nog niets geprint, dus begin met een proef. ', maak('a', { href: 'printen.html', textContent: 'Lees hoe je print' }), '.'));
  if (l.length === 1) { const [, b] = l[0]; knoppen.append(maak('span', { textContent: 'Zelf printen' }), link(b, 'mf', 'Met kleur (3MF)', titel), link(b, 'stl', 'STL', titel)) }
  else knoppen.append(maak('button', { type: 'button', textContent: `Zelf printen: ${l.length} bestanden`, onclick: () => { vak.scrollIntoView({ block: 'nearest' }); vak.querySelector('a').focus({ preventScroll: true }) } }));
}
