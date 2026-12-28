// De hele tekst van een bericht of artikel, uitklapbaar onder de scan. Voor schermlezers, en voor wie de oude letter niet kan lezen.
let index;
const haal = () => index ||= fetch(new URL('zoekindex.json', import.meta.url)).then(r => { if (!r.ok) throw r.status; return r.json() }).catch(e => { index = null; throw e });
// stem: de naam van de opname als dit stuk wordt voorgelezen. Dan staat de tekst meteen open, en heeft elk woord een tijd (maak_teksttijd.py).
export function alstekst(naam, stem) {
  const metTijd = stem && !naam.includes('tijdschrift');
  const deel = naam.match(/deel-([12])/)?.[1]; if (!metTijd && !deel && !/^1[89]\d\d-/.test(naam)) return ''; // alleen de oude berichten en de twee tijdschriftartikelen zijn uitgeschreven
  const d = document.createElement('details'), s = document.createElement('summary'), t = document.createElement('div'); d.className = 'alstekst'; s.textContent = 'Lees de hele tekst'; t.setAttribute('aria-live', 'polite'); d.append(s, t);
  const p = (x, k) => { const e = document.createElement('p'); e.textContent = x; if (k) e.className = k; return e };
  const regel = x => { const e = document.createElement('p'); e.append(...x.split(/(\[[^\]]*\])/).filter(Boolean).map(s => s[0] === '[' ? Object.assign(document.createElement('em'), { textContent: s }) : s)); return e }; // wat tussen rechte haken staat, is uitleg en geen bron: schuin
  // een kopje als [Bladzijde 3, in het Frans:] geeft aan in welke taal de tekst eronder staat, zodat een schermlezer hem goed uitspreekt
  const zetTaal = (x, e, s) => { const k = x.match(/^\[(Vertaling)?[^\]]*?(?:in het (Engels|Frans|Duits)[^\]]*)?:\]$/); if (k) s.taal = k[1] ? '' : { Engels: 'en', Frans: 'fr', Duits: 'de' }[k[2]] || ''; else if (s.taal && x[0] !== '[') e.lang = s.taal; return e };
  const metTaal = L => { const s = {}; return L.map(x => zetTaal(x, regel(x), s)) };
  const voet = o => p({ 1: 'Overgeschreven van de scan, in de oude spelling.', 2: 'De computer heeft deze tekst van de scan gelezen. Er staan nog fouten in. Kijk bij twijfel op de scan.', 3: 'Overgeschreven van het handschrift door Claude, in de oude spelling. Een kenner heeft het nog niet nagekeken. Tussen rechte haken staat uitleg.' }[o] || 'Uitgeschreven om voor te lezen: in de spelling van nu, met getallen als woorden.', 'tekstnoot');
  d.addEventListener('toggle', async () => {
    if (!d.open || t.childElementCount) return; t.innerHTML = '<p>De tekst wordt geladen.</p><div class="regels" aria-hidden="true"><i></i><i></i><i></i><i></i></div>';
    if (metTijd) try {
      const a = await fetch(`site/wandeling/geluid/tekst-${stem}.json`); if (!a.ok) throw a.status; const j = await a.json(), W = [], taal = {};
      const regels = j.alineas.map(r => { const e = document.createElement('p'); for (const [w, s] of r) { const x = document.createElement(w[0] === '[' ? 'em' : 'span'); x.textContent = w; if (s !== undefined) W.push({ t: s, el: x }); e.append(x, ' ') } return zetTaal(r.map(w => w[0]).join(' '), e, taal) });
      t.removeAttribute('aria-live'); t.classList.add('metijd'); t.replaceChildren(...regels, voet(j.o)); d.woorden = W; d.dispatchEvent(new Event('gevuld')); d.dispatchEvent(new Event('woorden')); return;
    } catch (e) { console.warn('tekst met tijden', e) }
    try { const l = (await haal()).filter(q => q.g === 'bron' && (deel ? q.n?.startsWith(`artikel-${deel}-`) : q.n === naam)); t.replaceChildren(...l.flatMap(q => metTaal(q.x.split(/\n+/))), voet(l[0]?.o)); d.dispatchEvent(new Event('gevuld')) }
    catch { t.replaceChildren(p('De tekst kon niet worden geladen. Klap dit blok dicht en weer open om het opnieuw te proberen.')) }
  }); if (metTijd) d.open = true; return d;
}
