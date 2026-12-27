// Een krantenbericht of artikel lezen, vergroten en laten voorlezen, los van de 3D-zaal. Dezelfde speler als in de zaal.
import { bronregel, plekregel } from './herkomst.js';
import { prent } from './prent.js';
import { alstekst } from './alstekst.js';
import { BERICHTEN } from './berichten.js';
import { MEER } from './meer-berichten.js';
import { CORPUS } from './corpus.js';
import { ARCHIEF } from './archiefstukken.js';
import { ARTIKELEN } from './artikelen.js';
import { VOORLEZEN } from './voorlezen.js';
const naam = b => b.src.match(/([^/]+)\.(?:jpg|webp)$/)[1], MND = 'januari februari maart april mei juni juli augustus september oktober november december'.split(' ');
const dag = b => { if (b.dag) return b.dag[0] * 1e4 + (b.dag[1] - 1) * 100 + b.dag[2]; const [d, m, j] = b.kaart[0].split(' '); return j * 1e4 + MND.indexOf(m) * 100 + +d };
const maak = b => { const n = naam(b); return { ...b, naam: n, ...(VOORLEZEN[n] ? { stem: n, duur: VOORLEZEN[n], tekstblad: n.includes('tijdschrift') } : {}) } };
export const KRANTEN = [...BERICHTEN, ...MEER, ...CORPUS, ...ARCHIEF].map(maak).sort((a, b) => dag(a) - dag(b)), STUKKEN = ARTIKELEN.map(maak);
let bak, toonPrent, lijst = KRANTEN, nr = 0, zoek = null; // zoek: { q, vind } als je uit de zoekresultaten komt
function bouw() {
  bak = document.createElement('dialog'); bak.className = 'lezer'; bak.setAttribute('aria-labelledby', 'lezertitel');
  bak.innerHTML = `<div class="lezerkop"><button type="button" data-l="-1">Vorige</button><span aria-live="polite"></span><button type="button" data-l="1">Volgende</button><button type="button" class="weg">Sluiten</button></div>
   <div class="lezerbeeld"></div><div class="lezertekst"><h2 id="lezertitel" tabindex="-1"></h2><p class="vondst" role="status" hidden></p><h3>Wat er staat</h3><p></p><h3>Onze duiding</h3><p></p><div class="verband"><h3>Waarom dit bericht hier staat</h3><p></p></div><p class="verder"><a></a></p><div class="volledig"></div><p class="herkomst"><a target="_blank" rel="noopener"></a><b></b><br><span></span></p></div>`;
  document.body.append(bak); toonPrent = prent(bak.querySelector('.lezerbeeld'));
  bak.querySelectorAll('[data-l]').forEach(k => k.onclick = () => toon(nr + +k.dataset.l)); bak.querySelector('.weg').onclick = () => bak.close();
  bak.addEventListener('click', e => { if (e.target === bak) bak.close() }); bak.addEventListener('close', () => { toonPrent(null); if (!lijst.some(b => b.naam === inAdres())) return; if (history.state?.lezer) history.back(); else history.replaceState(null, '', location.pathname + location.search) });
  addEventListener('popstate', () => { const n = inAdres(); if (bak.open) { if (lijst.some(b => b.naam === n)) toon(lijst.findIndex(b => b.naam === n)); else bak.close() } });
}
// bij deze onderwerpen is er een pagina met het hele verhaal
const VERDER = [['proces', 'rechtszaken.html', 'Lees hoe de rechtszaken verliepen'], ['starke', 'starke.html', 'Lees het verhaal van Starke'], ['wapen', 'brieven.html', 'Lees alle brieven aan de koning']];
function toon(n) {
  nr = Math.max(0, Math.min(lijst.length - 1, n)); const b = lijst[nr], q = s => bak.querySelector(s), [staat, duiding] = bak.querySelectorAll('.lezertekst > p:not(.vondst)'), v = q('.vondst'), tekst = (e, t) => { e.replaceChildren(); let p = 0; for (const [a, b] of zoek?.vind(t) || []) { const m = document.createElement('mark'); m.textContent = t.slice(a, b); e.append(t.slice(p, a), m); p = b } e.append(t.slice(p)) };
  q('.lezerkop span').textContent = `${nr + 1} van ${lijst.length}`; q('[data-l="-1"]').disabled = !nr; q('[data-l="1"]').disabled = nr === lijst.length - 1;
  tekst(q('h2'), (b.kop ? b.kop + '. ' : '') + b.titel.replace('Artikel (pdf): ', '')); tekst(staat, b.staat); tekst(duiding, b.duiding); q('.volledig').replaceChildren(b.zondertekst ? '' : alstekst(b.naam)); bak.querySelectorAll('.lezertekst > h3').forEach(h => h.hidden = !b.duiding); q('.verband').hidden = !b.verband; q('.verband p').textContent = b.verband || ''; const m = VERDER.find(([s]) => (b.soort || '').split(' ').includes(s)), k = q('.verder'); k.hidden = !m || location.pathname.endsWith('/' + m[1]); if (m) { k.firstChild.href = m[1]; k.firstChild.textContent = m[2] } v.hidden = true; const a = q('.herkomst a'); a.hidden = !b.knop; if (b.knop) { a.href = b.url; a.textContent = b.knop } q('.herkomst b').replaceChildren(b.knop ? '' : bronregel(b)); q('.herkomst>span').textContent = plekregel(b);
  if (inAdres() !== b.naam) history.replaceState(history.state, '', '#' + b.naam); q('.lezertekst').scrollTop = 0; toonPrent(zoek ? { ...b, vind: zoek.vind, gevonden: (n, geplaatst) => { if (lijst[nr] !== b) return; v.hidden = false; v.textContent = !n ? `“${zoek.q.replaceAll('"', "")}” staat niet in de tekst zelf, wel in de titel of de uitleg.` : `“${zoek.q.replaceAll('"', "")}”: ${n} keer gevonden.${geplaatst === n ? ' Je ziet het in roze.' : geplaatst ? ' Je ziet het in roze. Niet elke plek is op de scan aangewezen.' : ' De plek op de scan is niet aangewezen.'}` } } : b); q('h2').focus({ preventScroll: true });
}
// Het geopende bericht staat achter het hekje in het adres. Zo kun je het delen, en de terugknop sluit het venster.
const inAdres = () => decodeURIComponent(location.hash.slice(1));
export function lees(n, uit = KRANTEN, gezocht = null) { const i = uit.findIndex(b => b.naam === n); if (i < 0) return false; if (!bak) bouw(); lijst = uit; zoek = gezocht; bak.querySelector('.weg').textContent = zoek ? 'Terug naar zoekresultaten' : 'Sluiten'; bak.classList.toggle('uitzoek', !!zoek); if (!bak.open) { if (inAdres() !== n) history.pushState({ lezer: true }, '', '#' + n); bak.showModal() } toon(i); return true }
// het bericht uit het adres openen, ook na de vooruitknop
export const uitAdres = () => { const n = inAdres(); return n.length > 5 && (lees(n) || lees(n, STUKKEN)) };
addEventListener('popstate', () => { if (!bak?.open && !(bak && inAdres() && lees(inAdres(), lijst, zoek))) uitAdres() });
// alle links en knoppen op de pagina die naar een bericht of artikel wijzen
export function koppel(kies = () => KRANTEN) {
  document.addEventListener('click', e => { const k = e.target.closest('[data-krant],[data-artikel]'); if (!k || e.ctrlKey || e.metaKey || e.shiftKey) return; if (k.dataset.krant ? lees(k.dataset.krant, kies()) : lees(k.dataset.artikel, STUKKEN)) e.preventDefault() });
}
