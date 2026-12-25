// Een bericht of afbeelding van de muur in het middelste deel van de kijker. Lezen gaat met een gewone schuifbalk; zoomen met de knoppen, Ctrl en het muiswiel, of twee vingers.
export function prent(vak, leeshulp = () => { }) { // leeshulp(true/false): er wordt wel of niet voorgelezen
  const h = document.createElement('div'); h.className = 'prent'; h.hidden = true;
  h.innerHTML = '<div class="leesbalk"><button type="button" class="lees"></button><span class="keuze" role="group" aria-label="Stem"><button type="button" data-stem="vrouw">Vrouw</button><button type="button" data-stem="man">Man</button></span></div><div class="prentrol" tabindex="0" role="group"><img alt="" draggable="false"></div><div class="prentknoppen"><button type="button" data-p="1.35" aria-label="Inzoomen">+</button><button type="button" data-p=".74" aria-label="Uitzoomen">−</button><button type="button" data-p="breed">Leesbaar</button><button type="button" data-p="heel">Hele beeld</button></div>';
  vak.append(h); const rol = h.querySelector('.prentrol'), img = rol.firstChild, klem = (v, a, b) => Math.min(b, Math.max(a, v)), RAND = 16;
  let nb = 1, nh = 1, B = 1, scherpte = 1, nu = null, stand = 'breed';
  const breed = () => Math.max(60, Math.min(rol.clientWidth - 2 * RAND, scherpte * 1.5)), heel = () => Math.max(40, Math.min(breed(), (rol.clientHeight - RAND - 76) * nb / nh));
  // px, py: de plek in beeld die bij het zoomen op zijn plaats blijft
  function zet(n, px = rol.clientWidth / 2, py = rol.clientHeight / 2) {
    const r = rol.getBoundingClientRect(), i = img.getBoundingClientRect(), u = (px + r.left - i.left) / (i.width || 1), v = (py + r.top - i.top) / (i.height || 1); B = n; img.style.width = B + 'px'; img.style.height = B * nh / nb + 'px';
    const j = img.getBoundingClientRect(); rol.scrollLeft += j.left + u * j.width - r.left - px; rol.scrollTop += j.top + v * j.height - r.top - py;
  }
  const zoom = (f, px, py) => { stand = 'eigen'; zet(klem(B * f, heel(), Math.max(breed() * 2, scherpte * 3)), px, py) }, begin = s => { stand = s; zet(s === 'heel' ? heel() : breed()); rol.scrollTop = rol.scrollLeft = 0 };
  h.querySelectorAll('[data-p]').forEach(k => k.onclick = () => +k.dataset.p ? zoom(+k.dataset.p) : begin(k.dataset.p));
  const plek = e => { const r = rol.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top] };
  rol.addEventListener('wheel', e => { if (!e.ctrlKey && !e.metaKey) return; e.preventDefault(); zoom(Math.exp(-e.deltaY * (e.deltaMode ? .05 : .004)), ...plek(e)) }, { passive: false });
  rol.addEventListener('dblclick', e => zoom(1.6, ...plek(e)));
  rol.addEventListener('keydown', e => { if (e.ctrlKey || e.metaKey || e.altKey) return; const z = { '+': 1.35, '=': 1.35, '-': .74 }[e.key]; if (z) { zoom(z); e.preventDefault() } });
  // met de muis slepen mag ook; op een telefoon schuift de vinger vanzelf en zoomen twee vingers
  let oud = null; rol.addEventListener('pointerdown', e => { if (e.pointerType !== 'mouse' || e.button || e.target !== img) return; oud = [e.clientX, e.clientY]; rol.setPointerCapture(e.pointerId) });
  rol.addEventListener('pointermove', e => { if (!oud) return; rol.scrollLeft -= e.clientX - oud[0]; rol.scrollTop -= e.clientY - oud[1]; oud = [e.clientX, e.clientY] }); for (const t of ['pointerup', 'pointercancel']) rol.addEventListener(t, () => oud = null);
  let greep = 0; const paar = e => [Math.hypot(e.touches[0].clientX - e.touches[1].clientX, e.touches[0].clientY - e.touches[1].clientY), plek({ clientX: (e.touches[0].clientX + e.touches[1].clientX) / 2, clientY: (e.touches[0].clientY + e.touches[1].clientY) / 2 })];
  rol.addEventListener('touchstart', e => { greep = e.touches.length === 2 ? paar(e)[0] : 0 }, { passive: true });
  rol.addEventListener('touchmove', e => { if (e.touches.length !== 2 || !greep) return; e.preventDefault(); const [a, p] = paar(e); zoom(a / greep, ...p); greep = a }, { passive: false });
  new ResizeObserver(() => { if (h.hidden || !rol.clientWidth) return; if (stand === 'eigen') zet(Math.max(B, heel())); else zet(stand === 'heel' ? heel() : breed(), 0, 0) }).observe(h);
  // voorlezen: de eerste regels, door een man of een vrouw
  const knop = h.querySelector('.lees'), geluid = new Audio(); geluid.preload = 'none'; let stem = 'vrouw'; try { stem = localStorage.getItem('stem') === 'man' ? 'man' : 'vrouw' } catch { }
  const bezig = ja => { knop.textContent = ja ? '■ Stop' : '▶ Lees voor'; knop.setAttribute('aria-pressed', !!ja); leeshulp(!!ja) }, toonStem = () => h.querySelectorAll('[data-stem]').forEach(k => k.setAttribute('aria-pressed', k.dataset.stem === stem));
  let leest = false; const stop = () => { leest = false; geluid.pause(); bezig(false) }, begint = () => { leest = true; geluid.src = `site/geluid/lees-${nu.stem}-${stem}.mp3`; bezig(true); geluid.play().catch(() => { if (leest) stop() }) };
  geluid.onended = geluid.onerror = () => { if (leest) stop() }; knop.onclick = () => leest ? stop() : begint(); knop.title = 'De eerste regels van dit artikel, voorgelezen door een computerstem'; knop.textContent = '▶ Lees voor'; toonStem();
  h.querySelectorAll('[data-stem]').forEach(k => k.onclick = () => { stem = k.dataset.stem; try { localStorage.setItem('stem', stem) } catch { } toonStem(); if (leest) begint() });
  const laad = async s => { const i = new Image(); i.src = s; await i.decode(); return i };
  return async b => { // b: { src, scherp, titel, galerij, artikel } of null om te sluiten
    if (leest) stop(); nu = b; h.hidden = !b; if (!b) return; h.classList.toggle('metstem', !!b.stem); rol.setAttribute('aria-label', `${b.titel}. Scrol om te lezen.`); img.alt = b.titel; img.style.visibility = 'hidden';
    try { const i = await laad(b.src); if (nu !== b) return; nb = i.naturalWidth; nh = i.naturalHeight; scherpte = nb * (b.scherp ? 2 : 1); img.src = b.src; begin(b.galerij && !b.artikel ? 'heel' : 'breed'); img.style.visibility = ''; if (b.scherp) { const g = await laad(b.scherp); if (nu === b) { scherpte = g.naturalWidth; img.src = b.scherp } } } catch { if (nu === b) img.style.visibility = '' }
  };
}
