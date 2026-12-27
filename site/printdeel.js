// De printbestanden bij een onderdeel of figuur: een knop onder het beeld die naar de bestanden in de uitleg wijst.
import { printstukken } from './printbestanden.js';
const maak = (t, o = {}, ...k) => { const e = Object.assign(document.createElement(t), o); e.append(...k); return e }, NAAM = n => { const t = n.replace(/_/g, ' ').replace(/-/g, ' '); return t[0].toUpperCase() + t.slice(1) }, komma = v => String(v).replace('.', ',');
const FIGUREN = { hoge_hoed: 'Man met hoge hoed', bolhoed: 'Man met bolhoed', dame: 'De vrouw in het wit' };
const PIJL = '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12m-5-5 5 5 5-5M4 21h16"/></svg>';
// Een klik haalt niet meteen iets binnen: eerst staat er wat voor bestand het is en wat je ermee kunt.
let venster;
const MB = n => n < 1e6 ? `${Math.max(1, Math.round(n / 1e3))} kB` : `${komma((n / 1e6).toFixed(1))} MB`;
function vraag(b, soort, wat) {
  venster ||= document.body.appendChild(maak('dialog', { className: 'toetsenlijst printvraag', onclick: e => { if (e.target === venster) venster.close() } })); venster.setAttribute('aria-labelledby', 'printvraagtitel');
  const kleur = soort === 'mf', p = (...k) => maak('p', {}, ...k), dik = x => maak('strong', { textContent: x }), li = (...k) => maak('li', {}, ...k);
  venster.replaceChildren(
    maak('h2', { id: 'printvraagtitel', tabIndex: -1, autofocus: true, textContent: 'Dit bestand downloaden?' }),
    p(dik(wat), maak('br'), `${kleur ? '3MF met kleuren' : 'STL zonder kleuren'}, ${MB(b.kb[kleur ? 0 : 1] * 1e3)}. De print wordt ${b.maat.map(v => komma(Math.round(v))).join(' × ')} mm.${b.aantal > 1 ? ` Voor de hele fontein heb je er ${b.aantal} nodig.` : ''}`),
    p(kleur ? 'Dit is een 3D-model voor een 3D-printer. De vorm en de kleuren zitten erin. Kies dit als de printer meer kleuren aankan. Kan hij dat niet, neem dan het STL-bestand.' : 'Dit is een 3D-model voor een 3D-printer. Alleen de vorm zit erin, zonder kleuren. Bijna elke printer en elke printservice kan het lezen. Vraagt het programma naar de maat, kies dan millimeters.'),
    maak('h3', { textContent: 'Wat doe je ermee?' }),
    maak('ul', {}, li(dik('Je hebt een 3D-printer. '), 'Open het bestand in het programma van je printer, bijvoorbeeld PrusaSlicer, Bambu Studio of Cura. Dat maakt er een opdracht voor de printer van.'),
      li(dik('Je hebt geen 3D-printer. '), 'Stuur het bestand naar een 3D-printservice of vraag het bij een werkplaats in de buurt, zoals een FabLab. Vraag eerst wat het kost.')),
    p('Er is nog niets van dit model geprint. Begin dus met één proefstuk. ', maak('a', { href: 'printen.html', textContent: 'Lees hoe je print' }), '.'),
    maak('div', { className: 'printkeuze' }, maak('a', { href: b[soort], download: b[soort].split('/').pop(), textContent: 'Downloaden', onclick: () => setTimeout(() => venster.close()) }), maak('button', { type: 'button', textContent: 'Annuleren', onclick: () => venster.close() })));
  venster.showModal(); venster.scrollTop = 0;
}
export function printdeel(id, titel, vak, knoppen) {
  const l = id ? printstukken(id) : []; vak.replaceChildren(); knoppen.replaceChildren(); knoppen.hidden = !l.length; vak.hidden = !l.length && id !== 'stang';
  if (id === 'stang') vak.append(maak('h3', { textContent: 'Zelf maken' }), maak('p', { className: 'printlet' }, 'De stang print je niet. Je zaagt hem van een messing staafje van 2 mm: twee stukken van 242 mm en een kort stuk van 25,4 mm.'));
  if (!l.length) return;
  const link = (b, soort, tekst, wat) => { const k = maak('button', { type: 'button', className: 'printhaal', innerHTML: PIJL, onclick: () => vraag(b, soort, wat) }); k.append(tekst); k.setAttribute('aria-label', `${tekst}: ${wat}`); k.setAttribute('aria-haspopup', 'dialog'); return k }, KLEUR = '3MF met kleuren', KAAL = 'STL zonder kleuren';
  vak.append(maak('h3', { textContent: 'Zelf printen' }), ...l.map(([n, b]) => {
    const wat = l.length > 1 ? NAAM(n) : FIGUREN[n] || titel, k = maak('span', { className: 'printkleur' }); k.setAttribute('aria-hidden', 'true'); k.append(...b.kleuren.map(h => { const i = maak('i'); i.style.background = h; return i }));
    return maak('div', { className: 'printstuk' }, ...(l.length > 1 ? [maak('strong', { textContent: wat })] : []), maak('p', {}, link(b, 'mf', KLEUR, wat), ' ', link(b, 'stl', KAAL, wat)), maak('p', { className: 'printmaat' }, k, ` ${b.maat.map(v => komma(Math.round(v))).join(' × ')} mm, ${b.kleuren.length === 1 ? 'één kleur' : b.kleuren.length + ' kleuren'}${b.aantal > 1 ? `, ${b.aantal} keer printen` : ''}`));
  }), maak('p', { className: 'printlet' }, 'Schaal 1:12,8, zoals de hele fontein. Er is nog niets geprint, dus begin met een proef. ', maak('a', { href: 'printen.html', textContent: 'Lees hoe je print' }), '.'));
  knoppen.append(maak('span', { textContent: 'Zelf printen' }));
  // downloaden gebeurt altijd in de uitleg rechts; onder het beeld staat alleen de weg erheen
  knoppen.append(maak('button', { type: 'button', textContent: l.length > 1 ? `Bekijk de ${l.length} printstukken` : 'Bekijk de printbestanden', onclick: () => {
    const deel = vak.closest('.deel'), behavior = matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth';
    if (deel.classList.contains('dicht')) document.querySelector('.deur[aria-label="Uitleg uitklappen"]').click(); // de uitleg kan ingeklapt zijn
    const boven = deel.querySelector('.deelknoppen').offsetHeight + 20, y = vak.getBoundingClientRect().top;
    if (/auto|scroll/.test(getComputedStyle(deel).overflowY)) deel.scrollTo({ top: deel.scrollTop + y - deel.getBoundingClientRect().top - boven, behavior }); // op een groot scherm schuift alleen de uitleg
    else scrollTo({ top: scrollY + y - 130, behavior });
    vak.querySelector('button').focus({ preventScroll: true });
  } }));
}
