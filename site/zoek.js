// Zoeken in alle teksten van de site. De index is een los bestand, gemaakt door scripts/website/zoekindex.py; er gaat niets naar een server.
// Elke letter blijft op zijn plek bij het gladmaken, zodat de gevonden plaats ook in de gewone tekst klopt.
const glad = t => [...t.toLowerCase()].map(c => c.normalize('NFD')[0].replace(/[’‘`]/, "'")).join('');
// Oude spelling: wie Arnhemsche of zoo intikt, vindt ook Arnhemse en zo
const nieuw = w => w.replace(/sch(?=en?$|e?$)/, 's').replace(/([aeou])\1(?=[bcdfgklmnprstvz][aeiou])/g, '$1').replace(/oo$/, 'o');
const schoon = t => { const e = document.createElement('i'); e.textContent = t; return e.innerHTML }, wacht = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
export function zoekpagina(vak) {
  const veld = vak.querySelector('input'), uit = vak.querySelector('.treffers'), stand = vak.querySelector('.zoekstand'), tabs = [...vak.querySelectorAll('[data-groep]')], meer = vak.querySelector('.meer');
  let index = null, groep = 'bron', zelf = false, treffers = { bron: [], site: [] }, aantal = 20, w;
  const laad = () => index ||= fetch('site/zoekindex.json').then(r => { if (!r.ok) throw r.status; return r.json() }).then(l => l.map(s => ({ ...s, zt: glad(s.t + ' ' + s.k), zx: glad(s.x), zs: glad(s.s || '') })));
  const delen = q => (glad(q).match(/"[^"]+"|[^\s"]+/g) || []).map(d => d.replace(/"/g, '').trim()).filter(d => d.length > 1).map(d => new RegExp([...new Set([d, nieuw(d)])].map(wacht).join('|'), 'g'));
  const tel = (r, t) => (t.match(r) || []).length, begin = (r, t) => { r.lastIndex = 0; let m, n = 0; while (m = r.exec(t)) { if (!m.index || /[^a-z0-9]/.test(t[m.index - 1])) n++ } return n };
  function knip(s, R) { // het stukje tekst waar de meeste zoekwoorden bij elkaar staan
    const P = []; R.forEach((r, i) => { r.lastIndex = 0; let m; while ((m = r.exec(s.zx)) && P.length < 400) P.push([m.index, m[0].length, i]) }); P.sort((a, b) => a[0] - b[0]);
    if (!P.length) return [schoon(s.s || s.x.slice(0, 220) + '…'), ''];
    let best = 0, bw = 0; P.forEach(([p], i) => { const n = new Set(P.filter(q => q[0] >= p && q[0] < p + 200).map(q => q[2])).size + (!p || /[^a-z0-9]/.test(s.zx[p - 1]) ? .5 : 0); if (n > bw) { bw = n; best = i } });
    let a = Math.max(0, P[best][0] - 90), b = Math.min(s.x.length, a + 280); if (a) a = s.x.indexOf(' ', a) + 1 || a; if (b < s.x.length) b = Math.max(s.x.lastIndexOf(' ', b), P[best][0] + P[best][1]);
    let h = a ? '… ' : '', p = a; for (const [i, n] of P) if (i >= p && i + n <= b) { h += schoon(s.x.slice(p, i)) + '<mark>' + schoon(s.x.slice(i, i + n)) + '</mark>'; p = i + n } h += schoon(s.x.slice(p, b)) + (b < s.x.length ? ' …' : '');
    let i = P[best][0], j = i + P[best][1]; while (i && /[\p{L}\d]/u.test(s.x[i - 1])) i--; while (j < s.x.length && /[\p{L}\d]/u.test(s.x[j])) j++; return [h, s.x.slice(i, j)];
  }
  function teken() {
    const l = treffers[groep], q = veld.value.trim(); tabs.forEach(t => { t.setAttribute('aria-pressed', t.dataset.groep === groep); t.querySelector('span').textContent = q.length > 1 ? ` (${treffers[t.dataset.groep].length})` : '' });
    uit.innerHTML = l.slice(0, aantal).map(({ s, R }) => { const [h, woord] = knip(s, R), web = /^https/.test(s.u), u = s.g === 'site' && woord ? s.u + (s.u.includes('#') ? '' : '#') + ':~:text=' + encodeURIComponent(woord).replace(/-/g, '%2D') : s.u; return `<li><a href="${schoon(u).replace(/"/g, '&quot;')}"${web ? ' target="_blank" rel="noopener"' : ''}>${s.b ? `<img loading="lazy" src="${s.b}" width="176" height="220" alt="">` : ''}<small>${schoon(s.k)}</small><strong>${schoon(s.t)}</strong><span>${h}</span></a></li>` }).join('');
    meer.hidden = l.length <= aantal; const ander = treffers[groep === 'bron' ? 'site' : 'bron'].length;
    stand.textContent = q.length < 2 ? 'Typ minstens twee letters.' : l.length ? `${l.length} ${l.length === 1 ? 'resultaat' : 'resultaten'} voor “${q}”` : ander ? `Hier niets gevonden voor “${q}”. Op het andere tabblad ${ander === 1 ? 'staat 1 resultaat' : `staan ${ander} resultaten`}.` : `Niets gevonden voor “${q}”. Probeer een korter woord of een andere spelling.`;
  }
  async function zoek() {
    const q = veld.value.trim(); history.replaceState(null, '', q ? '?q=' + encodeURIComponent(q) + (zelf ? '&in=' + groep : '') : location.pathname); treffers = { bron: [], site: [] }; aantal = 20; const R = delen(q);
    if (R.length) {
      let l; try { l = await laad() } catch { index = null; stand.textContent = 'De zoekindex kon niet worden geladen. Probeer het opnieuw.'; return } if (veld.value.trim() !== q) return;
      for (const s of l) { if (!R.every(r => (r.lastIndex = 0, r.test(s.zt)) || (r.lastIndex = 0, r.test(s.zx)) || (r.lastIndex = 0, r.test(s.zs)))) continue; const punten = R.reduce((t, r) => t + 12 * tel(r, s.zt) + 4 * tel(r, s.zs) + Math.min(8, tel(r, s.zx)) + 3 * Math.min(4, begin(r, s.zx)), 0) * (s.k === 'Het gesprek' ? .25 : 1); treffers[s.g].push({ s, R, punten }) }
      for (const k in treffers) treffers[k].sort((a, b) => b.punten - a.punten); if (!zelf) groep = treffers.bron.length || !treffers.site.length ? 'bron' : 'site';
    }
    teken();
  }
  veld.addEventListener('input', () => { clearTimeout(w); w = setTimeout(zoek, 140) }); vak.querySelector('form').onsubmit = e => { e.preventDefault(); clearTimeout(w); zoek() };
  tabs.forEach(t => t.onclick = () => { groep = t.dataset.groep; zelf = true; aantal = 20; zoek() }); meer.onclick = () => { aantal += 20; teken() };
  const p = new URLSearchParams(location.search); veld.value = p.get('q') || ''; if (['bron', 'site'].includes(p.get('in'))) { groep = p.get('in'); zelf = true } if (veld.value) zoek(); else { teken(); stand.textContent = ''; laad().catch(() => { index = null }) } if (!veld.value) veld.focus();
}
