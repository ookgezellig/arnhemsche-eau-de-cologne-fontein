// Een download begint nooit vanzelf: een link met data-ophaal opent eerst een venster met wat het is en wat je ermee doet.
// Met data-keuzes staan er meer dingen in het venster: [{ naam, tekst, bestanden: [{ naam, maat, href }] }].
const maak = (t, o = {}, ...k) => { const e = Object.assign(document.createElement(t), o); e.append(...k); return e }; let venster;
function vraag(k) {
  const sluit = () => venster.close(), knop = (href, t, label) => { const a = maak('a', { href, download: href.split('/').pop(), textContent: t, onclick: k.dataset.keuzes ? null : () => setTimeout(sluit) }); if (label) a.setAttribute('aria-label', label); return a }, { titel, maat, uitleg } = k.dataset;
  venster ||= document.body.appendChild(maak('dialog', { className: 'toetsenlijst printvraag', onclick: e => { if (e.target === venster) sluit() } })); venster.setAttribute('aria-labelledby', 'ophaaltitel');
  venster.replaceChildren(maak('h2', { id: 'ophaaltitel', tabIndex: -1, autofocus: true, textContent: titel }), maak('p', {}, uitleg),
    ...JSON.parse(k.dataset.keuzes || '[]').map(q => maak('section', { className: 'ophaalkeuze' }, maak('h3', {}, q.naam), maak('p', {}, q.tekst), maak('div', { className: 'printkeuze' }, ...q.bestanden.map(b => knop(b.href, `${b.naam} (${b.maat})`, `${q.naam}, ${b.naam}, ${b.maat}`))))),
    maak('div', { className: 'printkeuze' }, ...(k.dataset.keuzes ? [] : [knop(k.href, `Download (${maat})`)]), maak('button', { type: 'button', textContent: k.dataset.keuzes ? 'Sluiten' : 'Annuleren', onclick: sluit })));
  venster.showModal(); venster.scrollTop = 0;
}
document.querySelectorAll('[data-ophaal]').forEach(k => { k.setAttribute('role', 'button'); k.setAttribute('aria-haspopup', 'dialog'); k.addEventListener('click', e => { if (e.ctrlKey || e.metaKey || e.shiftKey) return; e.preventDefault(); vraag(k) }); k.addEventListener('keydown', e => { if (e.key === ' ') { e.preventDefault(); vraag(k) } }) });
