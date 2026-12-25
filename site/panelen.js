// De delen van de kijker: de hele fontein, het losse onderdeel en de uitleg. De grenzen zijn te verslepen en elk deel kan
// dichtklappen tot een smal balkje. Drie delen naast elkaar vanaf 1260 pixels breed, twee vanaf 821, daaronder onder elkaar.
const SMAL = 300, DEUR = 48; // kleinste breedte van een deel, breedte van een dichtgeklapt deel
const pijl = links => `<svg viewBox="0 0 20 20" width="20" height="20" aria-hidden="true"><path d="${links ? 'M12 4 6 10l6 6M16 4v12' : 'm8 4 6 6-6 6M4 4v12'}" fill="none" stroke="currentColor" stroke-width="2.4"/></svg>`;
export function panelen(toneel, verdeel) {
  const podium = toneel.querySelector('.podium'), vak = toneel.querySelector('.vak'), deel = toneel.querySelector('.deel');
  const drie = matchMedia('(min-width:1260px)'), twee = matchMedia('(min-width:821px)');
  const dicht = { fontein: false, onderdeel: false, uitleg: false }, NAAM = { fontein: 'Hele fontein', onderdeel: 'Los onderdeel', uitleg: 'Uitleg' };
  let deelStuk = .5, breedte = 0; // aandeel van de fontein in het beeld; breedte van de uitleg in pixels (0: vanzelf)
  const knop = (klas, html, naam, doe) => { const k = document.createElement('button'); k.type = 'button'; k.className = klas; k.innerHTML = html; k.title = naam; k.setAttribute('aria-label', naam); k.onclick = doe; return k };
  const deur = {}, klap = {}, greep = {};
  const zet = (n, a) => { dicht[n] = a; ververs(); (a ? deur[n] : klap[n]).focus({ preventScroll: true }) };
  for (const n in NAAM) {
    deur[n] = knop('deur', `${pijl(n === 'uitleg')}<span>${NAAM[n]}</span>`, `${NAAM[n]} uitklappen`, () => zet(n, false));
    klap[n] = knop('klap', pijl(n !== 'uitleg'), `${NAAM[n]} inklappen`, () => zet(n, true));
  }
  podium.prepend(deur.fontein); vak.after(deur.onderdeel); podium.append(deur.uitleg);
  vak.append(klap.fontein, klap.onderdeel); deel.querySelector('.deelknoppen').append(klap.uitleg);
  // slepers: met muis, vinger of pijltjestoetsen; dubbelklikken zet de grens terug
  function sleper(n, naam, lees, schrijf, terug) {
    const g = greep[n] = document.createElement('div'); g.className = `greep greep-${n}`; g.tabIndex = 0; g.setAttribute('role', 'separator'); g.setAttribute('aria-orientation', 'vertical'); g.setAttribute('aria-label', naam); g.title = 'Sleep om de breedte te veranderen';
    let van = null;
    g.addEventListener('pointerdown', e => { if (e.button) return; e.preventDefault(); g.focus({ preventScroll: true }); van = e.clientX - lees(); g.setPointerCapture(e.pointerId); toneel.classList.add('sleept') });
    g.addEventListener('pointermove', e => { if (van !== null) { schrijf(e.clientX - van); ververs() } });
    for (const t of ['pointerup', 'pointercancel', 'lostpointercapture']) g.addEventListener(t, () => { van = null; toneel.classList.remove('sleept') });
    g.addEventListener('keydown', e => { const d = { ArrowLeft: -30, ArrowRight: 30 }[e.key]; if (d) { e.preventDefault(); schrijf(lees() + d); ververs() } });
    g.addEventListener('dblclick', () => { terug(); ververs() }); return g;
  }
  const klem = (v, a, b) => Math.max(a, Math.min(Math.max(a, b), v));
  vak.append(sleper('midden', 'Grens tussen fontein en onderdeel', () => deelStuk * vak.clientWidth, x => deelStuk = klem(x, SMAL, vak.clientWidth - SMAL) / vak.clientWidth, () => deelStuk = .5));
  deel.before(sleper('rechts', 'Grens met de uitleg', () => deel.getBoundingClientRect().left, x => breedte = deel.getBoundingClientRect().right - x, () => breedte = 0));
  function ververs() {
    const open = !deel.hidden, d3 = open && drie.matches, d2 = open && twee.matches;
    const f = d3 && dicht.fontein, o = d3 && dicht.onderdeel && !f, u = d2 && dicht.uitleg, samen = d3 && !f && !o;
    deur.fontein.hidden = !f; deur.onderdeel.hidden = !o; deur.uitleg.hidden = !u;
    klap.fontein.hidden = klap.onderdeel.hidden = greep.midden.hidden = !samen; klap.uitleg.hidden = !d2; greep.rechts.hidden = !d2 || u;
    deel.classList.toggle('dicht', u); toneel.classList.toggle('drie', d3);
    const ruimte = podium.clientWidth - (f || o ? DEUR : 0) - (samen ? 2 : 1) * SMAL;
    deel.style.width = d2 && breedte ? klem(breedte, SMAL, ruimte) + 'px' : '';
    if (samen && vak.clientWidth) deelStuk = klem(deelStuk, SMAL / vak.clientWidth, 1 - SMAL / vak.clientWidth);
    vak.style.setProperty('--grens', deelStuk * 100 + '%'); greep.midden.setAttribute('aria-valuenow', Math.round(deelStuk * 100)); greep.rechts.setAttribute('aria-valuenow', Math.round(100 - deel.clientWidth / podium.clientWidth * 100));
    verdeel(!d3 || f ? 0 : o ? 1 : deelStuk);
  }
  addEventListener('resize', ververs); ververs(); return ververs;
}
