// Knoppen met data-pakket openen eerst een venster: wat zit erin, en wil je de zip, de losse bestanden of toch niet.
import { PAKKET } from './pakketten.js';
const maak = (t, o = {}, ...k) => { const e = Object.assign(document.createElement(t), o); e.append(...k); return e }, mb = n => String(n).replace('.', ',') + ' MB';
let venster;
function toon(k) {
  const L = k.dataset.pakket.split(' ').map(i => PAKKET[i]), sluit = () => venster.close();
  venster ||= document.body.appendChild(maak('dialog', { className: 'toetsenlijst printvraag', onclick: e => { if (e.target === venster) sluit() } })); venster.setAttribute('aria-labelledby', 'pakkettitel');
  const zip = p => maak('a', { href: p.zip, download: p.zip.split('/').pop(), textContent: `${L.length > 1 ? p.titel : 'Download de zip'} (${mb(p.mb)})`, onclick: () => setTimeout(sluit) });
  venster.replaceChildren(maak('h2', { id: 'pakkettitel', tabIndex: -1, autofocus: true, textContent: k.dataset.titel }),
    maak('p', {}, L.length > 1 ? 'Je haalt alles in één keer op, als zip-bestand. Er zit een handleiding bij. Kies wat bij je printer past.' : `Je haalt alles in één keer op, als zip-bestand. Er zit een handleiding bij. ${L[0].over}`),
    ...(L.length > 1 ? [maak('ul', {}, ...L.map(p => maak('li', {}, maak('strong', { textContent: p.titel + '. ' }), p.over)))] : []),
    maak('details', { open: L[0].lijst.length < 12 }, maak('summary', { textContent: `Bekijk de ${L[0].lijst.length} bestanden in de zip` }), maak('ul', { className: 'ziplijst' }, ...L[0].lijst.map(t => maak('li', { textContent: t })))),
    maak('p', {}, 'Heb je maar een paar bestanden nodig? ', maak('a', { href: k.dataset.los, target: '_blank', rel: 'noopener', textContent: 'Haal losse bestanden op bij GitHub' }), '. Daar staat ook de rest van dit project.'),
    maak('div', { className: 'printkeuze' }, ...L.map(zip), maak('button', { type: 'button', textContent: 'Annuleren', onclick: sluit })));
  venster.showModal(); venster.scrollTop = 0;
}
document.querySelectorAll('[data-pakket]').forEach(k => { k.setAttribute('role', 'button'); k.setAttribute('aria-haspopup', 'dialog'); k.addEventListener('click', e => { if (e.ctrlKey || e.metaKey || e.shiftKey) return; e.preventDefault(); toon(k) }); k.addEventListener('keydown', e => { if (e.key === ' ') { e.preventDefault(); toon(k) } }) });
