// De hele tekst van een bericht of artikel, uitklapbaar onder de scan. Voor schermlezers, en voor wie de oude letter niet kan lezen.
let index;
const haal = () => index ||= fetch(new URL('zoekindex.json', import.meta.url)).then(r => { if (!r.ok) throw r.status; return r.json() }).catch(e => { index = null; throw e });
export function alstekst(naam) {
  const deel = naam.match(/deel-([12])/)?.[1]; if (!deel && !/^1[89]\d\d-/.test(naam)) return ''; // alleen de oude berichten en de twee tijdschriftartikelen zijn uitgeschreven
  const d = document.createElement('details'), s = document.createElement('summary'), t = document.createElement('div'); d.className = 'alstekst'; s.textContent = 'Lees de hele tekst'; t.setAttribute('aria-live', 'polite'); d.append(s, t);
  const p = (x, k) => { const e = document.createElement('p'); e.textContent = x; if (k) e.className = k; return e };
  const regel = x => { const e = document.createElement('p'); e.append(...x.split(/(\[[^\]]*\])/).filter(Boolean).map(s => s[0] === '[' ? Object.assign(document.createElement('em'), { textContent: s }) : s)); return e }; // wat tussen rechte haken staat, is uitleg en geen bron: schuin
  d.addEventListener('toggle', async () => {
    if (!d.open || t.childElementCount) return; t.innerHTML = '<p>De tekst wordt geladen.</p><div class="regels" aria-hidden="true"><i></i><i></i><i></i><i></i></div>';
    try { const l = (await haal()).filter(q => q.g === 'bron' && (deel ? q.n?.startsWith(`artikel-${deel}-`) : q.n === naam)); t.replaceChildren(...l.flatMap(q => q.x.split(/\n+/).map(regel)), p({ 1: 'Overgeschreven van de scan, in de oude spelling.', 2: 'De computer heeft deze tekst van de scan gelezen. Er staan nog fouten in. Kijk bij twijfel op de scan.', 3: 'Overgeschreven van het handschrift door Claude, in de oude spelling. Een kenner heeft het nog niet nagekeken. Tussen rechte haken staat uitleg.' }[l[0]?.o] || 'Uitgeschreven om voor te lezen: in de spelling van nu, met getallen als woorden.', 'tekstnoot')) }
    catch { t.replaceChildren(p('De tekst kon niet worden geladen. Klap dit blok dicht en weer open om het opnieuw te proberen.')) }
  }); return d;
}
