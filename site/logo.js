// Het logo in elke kleur, als SVG, PDF, PNG of JPG. Alles gebeurt in de browser, er gaat niets naar een server.
import { LOGO } from './logovorm.js';
import { shirt } from './shirt.js';
const $ = i => document.getElementById(i), doos = $('logokiezer'), druk = $('drukproef'), maak = (t, o = {}, ...k) => { const e = Object.assign(document.createElement(t), o); e.append(...k); return e };
const HEX = /^#?([0-9a-f]{3}|[0-9a-f]{6})$/i, net = t => { const m = HEX.exec(String(t).trim()); return m && '#' + (m[1].length === 3 ? [...m[1]].map(c => c + c).join('') : m[1]).toLowerCase() };
const s = { inkt: '#dcb863', stof: '#6b1a22', soort: 'logo', voor: 'logo', achter: 'tekst', kleding: 'shirt' }, VORM = { geen: 'geen opdruk', logo: 'de fontein', tekst: 'de tekst', samen: 'de fontein met de tekst' };
const licht = h => { const [r, g, b] = [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255).map(v => v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4); return .2126 * r + .7152 * g + .0722 * b }, verschil = (a, b) => { const [x, y] = [licht(a), licht(b)].sort((p, q) => q - p); return (x + .05) / (y + .05) };
const svg = () => { const L = LOGO[s.soort]; return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${L.b} ${L.h}" width="${L.b / 20}mm" height="${L.h / 20}mm"><title>De Arnhemsche Eau de Cologne-fontein</title><path fill="${s.inkt}" d="${L.d}"/></svg>\n` };
function pdf() { // een blad precies zo groot als het logo, met de vorm als lijnen
  const L = LOGO[s.soort], k = 72 / 25.4 / 20, n = v => +v.toFixed(3), kleur = [1, 3, 5].map(i => n(parseInt(s.inkt.slice(i, i + 2), 16) / 255)).join(' ');
  const lijn = [...L.d.matchAll(/([MLCZ])([^MLCZ]*)/g)].map(([, o, a]) => (a ? a.trim().split(/\s+/).map((v, i) => i % 2 ? L.h - v : +v).join(' ') + ' ' : '') + { M: 'm', L: 'l', C: 'c', Z: 'h' }[o]).join('\n'), inhoud = `${n(k)} 0 0 ${n(k)} 0 0 cm\n${kleur} rg\n${lijn}\nf`;
  const O = ['<</Type/Catalog/Pages 2 0 R>>', '<</Type/Pages/Kids[3 0 R]/Count 1>>', `<</Type/Page/Parent 2 0 R/MediaBox[0 0 ${n(L.b * n(k))} ${n(L.h * n(k))}]/Resources<<>>/Contents 4 0 R>>`, `<</Length ${inhoud.length}>>\nstream\n${inhoud}\nendstream`];
  let t = '%PDF-1.4\n'; const plek = O.map((o, i) => { const p = t.length; t += `${i + 1} 0 obj\n${o}\nendobj\n`; return p }), x = t.length;
  return t + `xref\n0 5\n0000000000 65535 f \n${plek.map(p => String(p).padStart(10, '0') + ' 00000 n \n').join('')}trailer\n<</Size 5/Root 1 0 R>>\nstartxref\n${x}\n%%EOF\n`;
}
async function plaatje(soort) {
  const L = LOGO[s.soort], jpg = soort === 'jpg', b = 4000, rand = jpg ? 300 : 0, h = Math.round((b - 2 * rand) * L.h / L.b) + 2 * rand, c = maak('canvas', { width: b, height: h }), x = c.getContext('2d');
  if (jpg) { x.fillStyle = s.stof; x.fillRect(0, 0, b, h) } x.translate(rand, rand); x.scale((b - 2 * rand) / L.b, (b - 2 * rand) / L.b); x.fillStyle = s.inkt; x.fill(new Path2D(L.d)); return new Promise(k => c.toBlob(k, jpg ? 'image/jpeg' : 'image/png', .94));
}
const SOORT = { svg: ['SVG', 'Een tekening van lijnen. Je kunt hem zo groot maken als je wilt en hij blijft scherp. Geschikt voor drukkers, snijplotters en tekenprogramma’s.', () => new Blob([svg()], { type: 'image/svg+xml' })],
  pdf: ['PDF', 'Ook van lijnen, dus altijd scherp. Bijna elke drukker kan dit gebruiken.', () => new Blob([pdf()], { type: 'application/pdf' })],
  png: ['PNG', 'Een plaatje van 4000 beeldpunten breed met een doorzichtige achtergrond. Dat is scherp genoeg voor een grote opdruk.', () => plaatje('png')],
  jpg: ['JPG', 'Een plaatje met een gekleurd vlak erachter, in de kleur van de stof die je koos. Handig om te laten zien of te versturen. Voor drukken op stof kun je beter een PDF of PNG nemen.', () => plaatje('jpg')] };
let venster;
async function vraag(k) { // een download begint nooit vanzelf
  const [naam, over, bestand] = SOORT[k], blob = await bestand(), url = URL.createObjectURL(blob), heet = `${LOGO[s.soort].naam}-${s.inkt.slice(1)}.${k}`, sluit = () => venster.close();
  venster ||= document.body.appendChild(maak('dialog', { className: 'toetsenlijst printvraag', onclick: e => { if (e.target === venster) sluit() } })); venster.setAttribute('aria-labelledby', 'logotitel'); venster.onclose = () => setTimeout(() => URL.revokeObjectURL(url), 30000);
  const kb = blob.size / 1000; venster.replaceChildren(maak('h2', { id: 'logotitel', tabIndex: -1, autofocus: true, textContent: `Het logo als ${naam}` }), maak('p', {}, `Je haalt ${VORM[s.soort]} op, in de kleur ${s.inkt}. ${over}`), maak('p', {}, 'Het bestand heet ', maak('strong', { textContent: heet }), '.'),
    maak('div', { className: 'printkeuze' }, maak('a', { href: url, download: heet, textContent: `Download de ${naam} (${kb < 1000 ? Math.ceil(kb) + ' kB' : (kb / 1000).toFixed(1).replace('.', ',') + ' MB'})`, onclick: () => setTimeout(sluit) }), maak('button', { type: 'button', textContent: 'Annuleren', onclick: sluit }))); venster.showModal(); venster.scrollTop = 0;
}
function teken(adres = true) {
  const L = LOGO[s.soort], r = verschil(s.inkt, s.stof);
  $('logobeeld').style.background = s.stof; $('logobeeld').innerHTML = `<svg viewBox="0 0 ${L.b} ${L.h}" role="img" aria-label="Voorbeeld: ${VORM[s.soort]} in ${s.inkt}"><path fill="${s.inkt}" d="${L.d}"/></svg>`;
  // voor- en achterkant hebben elk hun eigen opdruk, in dezelfde kleur
  $('shirtbeeld').innerHTML = [['voor', 'Voorkant', 'op de borst'], ['achter', 'Achterkant', 'op de rug']].map(([k, n, plek]) => `<figure>${shirt({ stof: s.stof, inkt: s.inkt, kleding: s.kleding, soort: s[k], achter: k === 'achter', alt: `${n} van een ${s.kleding === 'hoodie' ? 'hoodie' : 'T-shirt'} met ${VORM[s[k]]} ${plek}` })}<figcaption>${n}</figcaption></figure>`).join('');
  const nodig = [...new Set([s.voor, s.achter])].filter(k => k !== 'geen'), kant = k => s.voor === k && s.achter === k ? 'beide kanten' : s.voor === k ? 'de voorkant' : 'de achterkant';
  $('drukbestanden').replaceChildren(...nodig.map(k => maak('li', {}, maak('a', { href: '#logo', textContent: `Download ${VORM[k]} voor ${kant(k)}`, onclick: () => { s.soort = k; teken() } }))));
  document.querySelectorAll('[data-kleur]').forEach(k => k.setAttribute('aria-pressed', s[k.closest('[data-voor]').dataset.voor] === k.dataset.kleur));
  document.querySelectorAll('[data-hex]').forEach(e => { if (e !== document.activeElement || e.type === 'color') e.value = s[e.dataset.hex]; if (e.type !== 'color' && e !== document.activeElement) e.removeAttribute('aria-invalid') });
  document.querySelectorAll('input[data-keus]').forEach(e => e.checked = s[e.dataset.keus] === e.value);
  document.querySelectorAll('.kleurmelding').forEach(m => { const t = r < 1.5 ? 'Het logo valt bijna weg tegen deze stof. Kies een lichtere of donkerdere kleur.' : r < 2.5 ? 'Het logo is op deze stof niet goed te zien van een afstand.' : 'Het logo is goed te zien op deze stof.'; const u = !nodig.length && m.closest('#drukproef') ? 'Kies een opdruk voor de voorkant of de achterkant.' : t; if (m.textContent !== u) m.textContent = u });
  if (adres) { const u = new URL(location); u.searchParams.set('kleur', s.inkt.slice(1)); u.searchParams.set('stof', s.stof.slice(1)); u.searchParams.set('logo', s.soort); u.searchParams.set('voor', s.voor); u.searchParams.set('achter', s.achter); u.searchParams.set('kleding', s.kleding); history.replaceState(history.state, '', u) }
}
if (doos && druk) {
  const q = new URLSearchParams(location.search); s.inkt = net(q.get('kleur')) || s.inkt; s.stof = net(q.get('stof')) || s.stof; if (Object.hasOwn(LOGO, q.get('logo'))) s.soort = q.get('logo'); for (const k of ['voor', 'achter']) if (q.get(k) === 'geen' || Object.hasOwn(LOGO, q.get(k))) s[k] = q.get(k); if (q.get('kleding') === 'hoodie') s.kleding = 'hoodie';
  document.querySelectorAll('[data-kleur]').forEach(k => k.onclick = () => { s[k.closest('[data-voor]').dataset.voor] = k.dataset.kleur; teken() });
  document.querySelectorAll('[data-hex]').forEach(e => { const zet = () => { const h = net(e.value); if (h) { s[e.dataset.hex] = h; teken() } if (e.type !== 'color') e.setAttribute('aria-invalid', !h) }; e.addEventListener('input', zet); e.addEventListener('change', () => { if (net(e.value)) e.value = net(e.value) }) });
  document.querySelectorAll('input[data-keus]').forEach(e => e.onchange = () => { s[e.dataset.keus] = e.value; teken() });
  document.querySelectorAll('[data-formaat]').forEach(k => k.onclick = () => vraag(k.dataset.formaat)); [doos, druk].forEach(d => d.hidden = false); teken(false);
}
