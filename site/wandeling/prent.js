// Een bericht of afbeelding van de muur in het middelste deel van de kijker. Lezen gaat met een gewone schuifbalk; zoomen met het muiswiel, de knoppen of twee vingers.
// Voorlezen via het webadres: ?geel=uit, ?tempo=1.25, ?tijd=90 (beginnen op die seconde) en ?lees=ja (meteen beginnen, als de browser dat toelaat).
const uitAdres = k => new URLSearchParams(location.search).get(k), inAdres = (k, w) => { const u = new URL(location); w === null ? u.searchParams.delete(k) : u.searchParams.set(k, w); if (u.href !== location.href) history.replaceState(history.state, '', u) };
// De gele markering aan of uit. De keuze geldt voor elk stuk op elke pagina en blijft bewaard.
const wortel = document.documentElement.classList; let bewaard = null; try { bewaard = localStorage.getItem('geel') } catch { }
wortel.toggle('zondergeel', ['aan', 'uit'].includes(uitAdres('geel')) ? uitAdres('geel') === 'uit' : bewaard === 'uit');
const toonGeel = () => document.querySelectorAll('.geelknop').forEach(k => k.setAttribute('aria-pressed', !wortel.contains('zondergeel')));
const wisselGeel = () => { const uit = wortel.toggle('zondergeel'); toonGeel(); inAdres('geel', uit ? 'uit' : null); try { localStorage.setItem('geel', uit ? 'uit' : 'aan') } catch { } };
let begin1 = { tijd: Math.max(0, +uitAdres('tijd') || 0), lees: uitAdres('lees') === 'ja' }, begonnenMet = null; // alleen voor het eerste stuk dat opengaat
// Toetsen voor het hele venster. +, − en 0 zoomen; links en rechts bladeren naar het vorige of volgende stuk, behalve in een schuif of keuzelijst, of als het beeld breder is dan het venster: dan schuift het
export const bladertoetsen = (bak, stap) => bak.addEventListener('keydown', e => {
  const k = { '+': '1.35', '=': '1.35', '-': '.74', '0': 'heel' }[e.key]; if (k && !e.defaultPrevented && !e.ctrlKey && !e.metaKey && !e.altKey && !e.target.closest('input,select,textarea,canvas')) { bak.querySelector(`[data-p="${k}"]`).click(); e.preventDefault(); return }
  const s = { ArrowLeft: -1, ArrowRight: 1 }[e.key], rol = bak.querySelector('.prentrol'); if (!s || e.ctrlKey || e.metaKey || e.altKey || e.shiftKey || e.target.closest('input,select,textarea,canvas,[role=slider]') || rol.scrollWidth > rol.clientWidth + 2) return;
  e.preventDefault(); stap(s);
});
export function prent(vak, leeshulp = () => { }) { // leeshulp(true/false): er wordt wel of niet voorgelezen
  const h = document.createElement('div'); h.className = 'prent'; h.hidden = true;
  h.innerHTML = '<div class="leesbalk"><button type="button" class="lees"></button><button type="button" class="spring" data-s="-10" aria-label="10 seconden terug" title="10 seconden terug">−10</button><button type="button" class="spring" data-s="10" aria-label="10 seconden vooruit" title="10 seconden vooruit">+10</button><label class="tempo" title="Snelheid van het voorlezen"><span>Snelheid</span><select>' + [.75, 1, 1.25, 1.5].map(v => `<option value="${v}">${String(v).replace('.', ',')}×</option>`).join('') + '</select></label><button type="button" class="geelknop" aria-keyshortcuts="H" title="Het woord dat klinkt geel maken, aan of uit (toets H)"><i aria-hidden="true"></i>Geel</button><span class="leesplek"><input type="range" min="0" step="1" value="0" aria-label="Plek in het voorlezen"><span class="leestijd" aria-hidden="true"></span></span></div><div class="prentrol" tabindex="0" role="group"><div class="prentblad"><img alt="" draggable="false"><div class="merken vondsten" aria-hidden="true"></div><div class="merken kader" aria-hidden="true"><i hidden></i></div><div class="merken lopend" aria-hidden="true"></div></div><div class="leestekst" hidden></div></div><div class="laadvlak" role="status" hidden></div><div class="prentknoppen"><button type="button" class="naarstuk" aria-keyshortcuts="N" title="Naar het stuk waar het om gaat (toets N)" hidden></button><button type="button" data-p="1.35" aria-label="Inzoomen">+</button><button type="button" data-p=".74" aria-label="Uitzoomen">−</button><button type="button" data-p="breed" title="Zo breed als het venster">Hele breedte</button><button type="button" data-p="heel" aria-keyshortcuts="0" title="Alles in beeld (toets 0)">Hele beeld</button></div>';
  vak.append(h); h.querySelector('.geelknop').onclick = wisselGeel; toonGeel(); const rol = h.querySelector('.prentrol'), img = rol.querySelector('img'), merken = h.querySelector('.lopend'), vondsten = h.querySelector('.vondsten'), leestekst = h.querySelector('.leestekst'), klem = (v, a, b) => Math.min(b, Math.max(a, v)), RAND = 16;
  // zolang iets onderweg is: een kloppend blok in de vorm van het beeld dat komt, of grijze regels als er tekst komt. Pas na een kwart tel, anders flitst het bij alles wat snel laadt.
  const laadvlak = h.querySelector('.laadvlak'), blad = h.querySelector('.prentblad'); let wacht = 0; const wachten = (tekst, fout, regels) => { clearTimeout(wacht); laadvlak.hidden = true; blad.classList.remove('laadt'); laadvlak.replaceChildren(); if (tekst) wacht = setTimeout(() => { laadvlak.classList.toggle('fout', !!fout); laadvlak.classList.toggle('beeld', !fout && !regels); blad.classList.toggle('laadt', !fout && !regels); laadvlak.innerHTML = fout || !regels ? '<p></p>' : '<p></p><i></i><i></i><i></i><i></i><i></i>'; laadvlak.hidden = false; laadvlak.firstChild.textContent = tekst }, fout ? 0 : 250) };
  let nb = 1, nh = 1, B = 1, scherpte = 1, nu = null, stand = 'breed';
  const breed = () => Math.max(60, Math.min(rol.clientWidth - 2 * RAND, scherpte * 1.5)), heel = () => Math.max(40, Math.min(breed(), (rol.clientHeight - RAND - 76) * nb / nh));
  // px, py: de plek in beeld die bij het zoomen op zijn plaats blijft
  function zet(n, px = rol.clientWidth / 2, py = rol.clientHeight / 2) {
    const r = rol.getBoundingClientRect(), i = img.getBoundingClientRect(), u = (px + r.left - i.left) / (i.width || 1), v = (py + r.top - i.top) / (i.height || 1); B = n; img.style.width = B + 'px'; img.style.height = B * nh / nb + 'px'; leestekst.style.fontSize = 1.2 * klem(B / breed(), .85, 2.2) + 'rem';
    const j = img.getBoundingClientRect(); rol.scrollLeft += j.left + u * j.width - r.left - px; rol.scrollTop += j.top + v * j.height - r.top - py;
  }
  const zoom = (f, px, py) => { stand = 'eigen'; zet(klem(B * f, heel(), Math.max(breed() * 2, scherpte * 3)), px, py) }, begin = s => { stand = s; zet(s === 'heel' ? heel() : breed()); rol.scrollTop = rol.scrollLeft = 0 };
  // het onderdeel waar het om gaat, met een roze kader (b.vak): daar begint het beeld, en de knop brengt je er weer heen
  const kader = h.querySelector('.kader i'), detail = () => {
    const [x, y, br, hg] = nu.vak, v = nh / nb; stand = 'eigen'; zet(klem(Math.min(.62 * rol.clientWidth / br, .62 * rol.clientHeight / (hg * v)), heel(), Math.max(breed() * 2, scherpte * 3)));
    const i = img.getBoundingClientRect(), r = rol.getBoundingClientRect(); rol.scrollLeft += i.left + RAND + (x + br / 2) * B - r.left - rol.clientWidth / 2; rol.scrollTop += i.top + RAND + (y + hg / 2) * B * v - r.top - rol.clientHeight / 2;
  };
  h.querySelectorAll('[data-p]').forEach(k => k.onclick = () => +k.dataset.p ? zoom(+k.dataset.p) : begin(k.dataset.p));
  const plek = e => { const r = rol.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top] };
  // het muiswiel zoomt, tot het beeld op ware grootte staat (100%). Kleine beelden mogen iets verder, anders valt er niets te zoomen. Staat er tekst in plaats van een beeld, dan schuift het wiel gewoon.
  const vol = () => Math.max(scherpte, breed() * 1.6);
  rol.addEventListener('wheel', e => { if (!img.offsetWidth || !e.deltaY || e.shiftKey) return; e.preventDefault(); const f = Math.exp(-klem(e.deltaY * (e.deltaMode ? 33 : 1), -240, 240) * (e.ctrlKey ? .004 : .0018)); zoom(f > 1 ? Math.max(1, Math.min(f, vol() / B)) : f, ...plek(e)) }, { passive: false });
  rol.addEventListener('dblclick', e => zoom(1.6, ...plek(e)));
  rol.addEventListener('keydown', e => { if (e.ctrlKey || e.metaKey || e.altKey) return; const z = { '+': 1.35, '=': 1.35, '-': .74 }[e.key]; if (z) { zoom(z); e.preventDefault() } else if (e.key === '0') { begin('heel'); e.preventDefault() } });
  // met de muis slepen mag ook; op een telefoon schuift de vinger vanzelf en zoomen twee vingers
  let oud = null; rol.addEventListener('pointerdown', e => { if (e.pointerType !== 'mouse' || e.button || !e.target.closest(".prentblad")) return; oud = [e.clientX, e.clientY]; rol.setPointerCapture(e.pointerId) });
  rol.addEventListener('pointermove', e => { if (!oud) return; rol.scrollLeft -= e.clientX - oud[0]; rol.scrollTop -= e.clientY - oud[1]; oud = [e.clientX, e.clientY] }); for (const t of ['pointerup', 'pointercancel']) rol.addEventListener(t, () => oud = null);
  let greep = 0; const paar = e => [Math.hypot(e.touches[0].clientX - e.touches[1].clientX, e.touches[0].clientY - e.touches[1].clientY), plek({ clientX: (e.touches[0].clientX + e.touches[1].clientX) / 2, clientY: (e.touches[0].clientY + e.touches[1].clientY) / 2 })];
  rol.addEventListener('touchstart', e => { greep = e.touches.length === 2 ? paar(e)[0] : 0 }, { passive: true });
  rol.addEventListener('touchmove', e => { if (e.touches.length !== 2 || !greep) return; e.preventDefault(); const [a, p] = paar(e); zoom(a / greep, ...p); greep = a }, { passive: false });
  new ResizeObserver(() => { if (h.hidden || !rol.clientWidth) return; if (stand === 'eigen') zet(Math.max(B, heel())); else zet(stand === 'heel' ? heel() : breed(), 0, 0) }).observe(h);
  // voorlezen: het hele artikel, met pauze, snelheid, een schuif om te springen en een gele markering die met de stem meeloopt
  const knop = h.querySelector('.lees'), vakje = h.querySelector('.leesplek'), schuif = vakje.firstChild, tijd = vakje.lastChild, tempo = h.querySelector('.tempo select'), geluid = new Audio(); geluid.preload = 'none';
  let naarVondst = null, leest = false, begonnen = false, sleept = false, straks = 0, W = [], waar = -1, stap = 0, zelf = 0, bestand = ''; // W: per woord de tijd en de plek; straks: waar het geluid moet beginnen; zelf: wanneer de lezer zelf scrolde
  const klok = t => `${t / 60 | 0}:${String(t % 60 | 0).padStart(2, '0')}`, inWoorden = t => { const m = t / 60 | 0, r = t % 60 | 0; return (m ? m + (m === 1 ? ' minuut' : ' minuten') : '') + (m && r ? ' en ' : '') + (r || !m ? r + (r === 1 ? ' seconde' : ' seconden') : '') };
  const nuTijd = () => sleept ? +schuif.value : geluid.readyState && !geluid.seeking ? geluid.currentTime : straks;
  const toon = () => { const t = nuTijd(); if (!sleept) schuif.value = t; schuif.style.setProperty('--deel', `${100 * t / nu.duur}%`); tijd.textContent = `${klok(t)} / ${klok(nu.duur)}`; schuif.setAttribute('aria-valuetext', `${inWoorden(t)} van ${inWoorden(nu.duur)}`) };
  // het woord dat nu klinkt geel maken, op de scan of in de tekst, en het in beeld houden
  function markeer(altijd) {
    const t = nuTijd() + .04; let a = 0, b = W.length; while (a < b) { const m = a + b >> 1; W[m].t <= t ? a = m + 1 : b = m } volg(t, altijd); const n = begonnen || straks ? a - 1 : -1; if (n === waar && !altijd) return;
    W[waar]?.el?.classList.remove('nu'); waar = n; const w = W[n]; if (!w) { merken.replaceChildren(); return }
    if (w.el) w.el.classList.add('nu'); else if (w.vak?.length) merken.replaceChildren(...['licht', 'geel'].flatMap(k => w.vak.map(([x, y, b, z]) => { const m = document.createElement('i'); m.className = k; m.style.cssText = `left:${x / 100}%;top:${y / 100}%;width:${b / 100}%;height:${z / 100}%`; return m })));
    const el = w.el || merken.firstChild; if (!el || performance.now() - zelf < 4000) return;
    const r = rol.getBoundingClientRect(), e = el.getBoundingClientRect(), rustig = matchMedia('(prefers-reduced-motion:reduce)').matches; let dx = 0, dy = 0;
    if (e.top < r.top + 24 || e.bottom > r.top + rol.clientHeight * .7) dy = e.top - r.top - rol.clientHeight * .3; if (e.left < r.left + 8 || e.right > r.left + rol.clientWidth - 8) dx = e.left - r.left - rol.clientWidth * .3;
    if (dx || dy) rol.scrollBy({ left: dx, top: dy, behavior: rustig ? 'auto' : 'smooth' });
  }
  // dezelfde stem in de overgeschreven tekst ernaast (nu.tekstvak, zie alstekst.js): het woord geel maken, in beeld houden, en springen als je erop klikt
  let tekstwoord = null, zelfTekst = 0, schuift = 0;
  function volg(t, altijd) {
    const L = nu?.tekstvak?.woorden; let a = 0, b = L?.length || 0; while (a < b) { const m = a + b >> 1; L[m].t <= t ? a = m + 1 : b = m } const el = (begonnen || straks) && a ? L[a - 1].el : null; if (el === tekstwoord && !altijd) return;
    if (el !== tekstwoord) { tekstwoord?.classList.remove('nu'); el?.classList.add('nu'); tekstwoord = el } if (!el || !leest || !nu.tekstvak.open || performance.now() - zelfTekst < 4000) return;
    let k = el.parentElement; while (k && !(/auto|scroll/.test(getComputedStyle(k).overflowY) && k.scrollHeight > k.clientHeight)) k = k.parentElement; if (!k || k === document.body || k === document.documentElement) return;
    const r = k.getBoundingClientRect(), e = el.getBoundingClientRect(); if (e.top < r.top + 12 || e.bottom > r.top + k.clientHeight * .75) { const af = e.top - r.top - k.clientHeight * .3; if (performance.now() < schuift) return; schuift = performance.now() + 700; k.scrollBy({ top: af, behavior: Math.abs(af) > k.clientHeight || matchMedia('(prefers-reduced-motion:reduce)').matches ? 'instant' : 'smooth' }) } // een lange weg in één keer, anders is de stem al verder
  }
  function koppelTekst(b) {
    const d = b?.tekstvak; tekstwoord = null; zelfTekst = schuift = 0; if (!d || !b.stem) return; d.addEventListener('woorden', () => { if (nu === b) volg(nuTijd() + .04, true) });
    d.addEventListener('click', e => { const p = e.target.closest('.metijd p:not(.tekstnoot)'); if (nu !== b || !p || !d.woorden || getSelection().toString().trim()) return; // tekst selecteren mag gewoon
      const w = d.woorden.find(w => w.el === e.target) || d.woorden.findLast(w => e.target.closest('span,em') && w.el.compareDocumentPosition(e.target) & 4); if (w) { zelfTekst = performance.now(); ga(w.t) } });
    requestAnimationFrame(() => { let k = d.parentElement; while (k && !/auto|scroll/.test(getComputedStyle(k).overflowY)) k = k.parentElement; if (k && !k.dataset.volgt) { k.dataset.volgt = 1; for (const t of ['wheel', 'touchmove', 'pointerdown', 'keydown']) k.addEventListener(t, () => zelfTekst = performance.now(), { passive: true }) } });
  }
  // een lange brief gaat maar voor een deel over de fontein: deze knop brengt je naar dat deel, en het voorlezen begint dan ook daar
  const stuk = h.querySelector('.naarstuk'), kaalw = s => s.toLowerCase().replace(/[^\p{L}\p{N}]/gu, '');
  const zoekStuk = b => { const D = b.passage.split(' ').map(kaalw), n = W.findIndex((_, i) => D.every((d, j) => kaalw(W[i + j]?.w || '') === d)); if (n < 0) return; stuk.hidden = false; stuk.textContent = b.passagenaam || 'Waar gaat het over de fontein?'; stuk.onclick = () => { const v = W.slice(n, n + 8).find(w => w.vak?.length)?.vak[0]; if (stand === 'heel') begin('breed'); if (v) { const i = img.getBoundingClientRect(), r = rol.getBoundingClientRect(), i2 = rol.scrollTop + i.top + v[1] / 1e4 * i.height - r.top - rol.clientHeight * .22; rol.scrollTo({ top: i2, behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' }) } ga(Math.max(0, W[n].t - .05)); zelf = performance.now() } };
  h.addEventListener('keydown', e => { if (e.key.toLowerCase() === 'h' && nu?.stem && !e.ctrlKey && !e.metaKey && !e.altKey && !e.target.closest('select')) { e.preventDefault(); wisselGeel() } });
  h.addEventListener('keydown', e => { if (e.key.toLowerCase() === 'n' && !stuk.hidden && !e.ctrlKey && !e.metaKey && !e.altKey && !e.target.closest('select')) { e.preventDefault(); stuk.click() } });
  const loop = () => { markeer(); stap = leest ? requestAnimationFrame(loop) : 0 };
  for (const t of ['wheel', 'touchmove', 'pointerdown', 'keydown']) rol.addEventListener(t, () => zelf = performance.now(), { passive: true });
  geluid.addEventListener('waiting', () => { if (leest) knop.setAttribute('aria-busy', true) }); for (const t of ['playing', 'pause', 'error', 'emptied']) geluid.addEventListener(t, () => { if (t !== 'emptied' || !leest) knop.setAttribute('aria-busy', false) }); // een draaiend wieltje zolang de stem nog laadt
  const bezig = ja => { leest = ja; knop.textContent = ja ? '❚❚ Pauze' : begonnen ? '▶ Verder' : '▶ Lees voor'; knop.setAttribute('aria-label', ja ? 'Pauze' : begonnen ? 'Verder voorlezen' : `Lees het hele artikel voor: ${nu?.titel}. ${inWoorden(nu?.duur || 0)}`); leeshulp(ja); if (ja && !stap) loop() };
  const stop = () => { const was = leest; begonnen = sleept = false; straks = 0; geluid.pause(); if (nu?.stem) { bezig(false); schuif.max = nu.duur; schuif.value = 0; geluid.removeAttribute('src'); geluid.load(); toon() } else if (was) leeshulp(false); leest = false; markeer(true) };
  const snel = () => { geluid.defaultPlaybackRate = geluid.playbackRate = +tempo.value };
  const speel = () => { if (!begonnen) { begonnen = true; geluid.src = `site/wandeling/geluid/lees-${nu.stem}.mp3` } snel(); bezig(true); knop.setAttribute('aria-busy', geluid.readyState < 3); geluid.play().catch(e => { if (leest && e.name !== 'AbortError') bezig(false) }) };
  const ga = t => { straks = klem(t, 0, Math.max(0, nu.duur - .5)); sleept = false; if (geluid.readyState) geluid.currentTime = straks; zelf = 0; toon(); markeer(true) }; // naar een plek springen, ook voordat het geluid er is
  geluid.onloadedmetadata = () => { if (straks) geluid.currentTime = straks; snel() }; geluid.onseeked = () => { if (!nu?.stem) return; if (begonnen && Math.abs(geluid.currentTime - straks) > 1.5 && !geluid.src.startsWith('blob:')) heelBestand(straks); toon(); markeer(true) };
  // sommige servers kunnen geen stuk uit het midden sturen; dan halen we het hele bestand op, zodat springen toch werkt
  async function heelBestand(t) { const b = nu; try { const d = await (await fetch(geluid.src)).blob(); if (nu !== b || !begonnen) return; if (bestand) URL.revokeObjectURL(bestand); straks = t; geluid.src = bestand = URL.createObjectURL(d); if (leest) speel() } catch (e) { console.warn('voorlezen', e) } }
  knop.onclick = () => { if (leest) { straks = geluid.currentTime; geluid.pause(); bezig(false) } else speel() };
  knop.title = 'Het hele artikel, voorgelezen door een computerstem'; geluid.onended = () => { if (begonnen) stop() }; geluid.onerror = () => { if (begonnen && geluid.getAttribute('src')) stop() }; geluid.ontimeupdate = () => { if (begonnen && nu) toon() };
  schuif.oninput = () => { sleept = true; toon(); if (begonnen) markeer() }; schuif.onchange = () => { ga(+schuif.value); if (!begonnen) speel() }; // klikken op de balk springt daarheen en leest vanaf daar
  h.querySelectorAll('.spring').forEach(k => k.onclick = () => ga(nuTijd() + +k.dataset.s));
  try { const v = localStorage.getItem('leestempo'); if ([...tempo.options].some(o => o.value === v)) tempo.value = v; else tempo.value = '1' } catch { tempo.value = '1' }
  { const v = (uitAdres('tempo') || '').replace(',', '.'); if ([...tempo.options].some(o => o.value === v)) tempo.value = v }
  tempo.onchange = () => { snel(); if (uitAdres('tempo')) inAdres('tempo', tempo.value); try { localStorage.setItem('leestempo', tempo.value) } catch { } };
  // klikken op een woord leest vanaf dat woord
  const opScan = (x, y) => { let best = null, d = 14; for (const w of W) for (const v of w.vak || []) { const a = Math.max(v[0] - x, 0, x - v[0] - v[2]) * B / 1e4, b = Math.max(v[1] - y, 0, y - v[1] - v[3]) * B * nh / nb / 1e4, q = Math.hypot(a, b); if (q < d) { d = q; best = w } if (!q) return w } return best }; // ook net naast een woord is goed
  let neer = null; rol.addEventListener('pointerdown', e => neer = [e.clientX, e.clientY]); rol.addEventListener('click', e => {
    if (!nu?.stem || !neer || Math.hypot(e.clientX - neer[0], e.clientY - neer[1]) > 5) return; const r = img.getBoundingClientRect(), x = (e.clientX - r.left - RAND) / B * 1e4, y = (e.clientY - r.top - RAND) / (B * nh / nb) * 1e4;
    const w = e.target.closest('.leestekst') ? W.find(w => w.el === e.target) : opScan(x, y); if (w) ga(w.t);
  });
  // zoekwoorden roze maken op de scan, en de eerste in beeld brengen
  function vindplekken(b, L) { // L: [woord, plekken, element]
    let t = ''; const van = L.map(([w]) => { const n = t.length; t += w + ' '; return n }), P = b.vind(t); let eerste = null, geplaatst = 0;
    for (const [a, z] of P) { let hier = false; L.forEach(([w, vak, el], i) => { if (van[i] >= z || van[i] + w.length <= a) return; if (el) { el.classList.add('vondst'); hier = true; eerste ||= el } for (const [x, y, br, h] of vak || []) { hier = true; for (const k of ['licht', 'roze']) { const m = document.createElement('i'); m.className = k; m.style.cssText = `left:${x / 100}%;top:${y / 100}%;width:${br / 100}%;height:${h / 100}%`; vondsten.append(m); eerste ||= m } } }); if (hier) geplaatst++ }
    b.gevonden?.(P.length, geplaatst); naarVondst = () => { if (!eerste || begonnen) return; const r = rol.getBoundingClientRect(), e = eerste.getBoundingClientRect(); if (e.top < r.top + 20 || e.bottom > r.top + rol.clientHeight - 90) rol.scrollTop += e.top - r.top - rol.clientHeight * .35; if (e.left < r.left + 8 || e.right > r.left + rol.clientWidth - 8) rol.scrollLeft += e.left - r.left - rol.clientWidth * .35 }; if (img.style.visibility !== 'hidden') naarVondst();
  }
  async function meelezen(b) { // de tijd en de plek van elk woord ophalen; zonder die gegevens werkt het voorlezen gewoon
    W = []; waar = -1; naarVondst = null; stuk.hidden = !b?.vak; if (b?.vak) { stuk.textContent = 'Naar het detail'; stuk.onclick = detail } vondsten.replaceChildren(); merken.replaceChildren(); leestekst.replaceChildren(); leestekst.hidden = !b?.tekstblad; if (b?.vind && b.woorden) try { const L = await (await fetch(b.woorden)).json(); if (nu === b) vindplekken(b, L) } catch (e) { console.warn('zoekwoorden', e) }
    if (!b?.stem) return;
    const haal = async n => { const a = await fetch(`site/wandeling/geluid/${n}-${b.stem}.json`); if (!a.ok) throw a.status; return a.json() };
    try {
      const [t, p] = await Promise.all([haal('lees'), b.tekstblad ? null : haal('plek')]); if (nu !== b) return; const lijst = [];
      for (const a of t.alineas) { const el = b.tekstblad ? document.createElement('p') : null; for (const [w, s] of a) { const o = { t: s, w, vak: p?.[lijst.length] }; if (el) { o.el = document.createElement('span'); o.el.textContent = w; el.append(o.el, ' ') } lijst.push(o) } if (el) leestekst.append(el) }
      W = lijst; if (straks) markeer(true); if (b.passage) zoekStuk(b); if (b.vind) vindplekken(b, lijst.map(o => [o.w, o.vak, o.el]));
    } catch (e) { console.warn('meelezen', e) }
  }
  // beginnen op de plek uit het adres. Mag het geluid nog niet, dan staat de knop Lees voor klaar.
  function vanafAdres(b) {
    if (begonnenMet && b && b !== begonnenMet) { begonnenMet = null; inAdres('tijd', null); inAdres('lees', null) } if (!begin1 || !b?.stem) return;
    const { tijd, lees } = begin1; begin1 = null; if (!tijd && !lees) return; begonnenMet = b; if (tijd) ga(tijd); if (!lees) return;
    speel(); geluid.play().catch(e => { if (e.name !== 'NotAllowedError' || nu !== b) return; stop(); if (tijd) ga(tijd); setTimeout(() => nu === b && knop.focus({ preventScroll: true }), 100) });
  }
  const laad = async (s, maat) => { const i = new Image(); i.src = s; const t = maat && setInterval(() => { if (i.naturalWidth) { clearInterval(t); maat(i.naturalWidth, i.naturalHeight) } }, 40); try { await i.decode() } finally { clearInterval(t) } return i };
  return async b => { // b: { src, scherp, titel, galerij, artikel } of null om te sluiten
    stop(); nu = b; koppelTekst(b); meelezen(b); if (b?.stem) stop(); h.hidden = !b; vanafAdres(b); wachten(); if (!b) return; wachten(b.artikel || b.tekstblad ? 'Het artikel wordt geladen' : b.galerij ? 'Het beeld wordt geladen' : 'Het bericht wordt geladen', false, !!b.tekstblad); h.classList.toggle('metstem', !!b.stem); h.classList.toggle('mettekst', !!b.tekstblad); rol.setAttribute('aria-label', `${b.titel}. Scrol om te lezen.`); img.alt = b.titel; img.style.visibility = 'hidden'; img.removeAttribute('src');
    // de vorm van het blok: de maat van het beeld als we die al weten, anders zodra het begin van het bestand binnen is
    const vorm = (w, g) => { if (nu !== b) return; nb = w; nh = g; scherpte = w * (b.scherp ? 2 : 1); start() }; const start = () => b.vak ? detail() : begin(b.galerij && !b.artikel ? 'heel' : 'breed'); kader.hidden = !b.vak; if (b.vak) ['left', 'top', 'width', 'height'].forEach((s, i) => kader.style[s] = b.vak[i] * 100 + '%'); vorm(...(b.maat || [1200, 900]));
    try { const i = await laad(b.src, vorm); if (nu !== b) return; wachten(); nb = i.naturalWidth; nh = i.naturalHeight; scherpte = nb * (b.scherp ? 2 : 1); img.src = b.src; start(); img.style.visibility = ''; naarVondst?.(); if (b.scherp) { const g = await laad(b.scherp); if (nu === b) { scherpte = g.naturalWidth; img.src = b.scherp } } } catch { if (nu === b) { img.style.visibility = ''; wachten('Dit laden is niet gelukt. Controleer je verbinding en open het nog eens.', true) } }
  };
}
