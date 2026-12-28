// Een foto, tekening of vel groot bekijken. Hetzelfde venster als voor een krantenbericht (lezer.js): bladeren boven, het beeld links met de knoppen
// rechtsonder, en de uitleg rechts. Het beeld zelf zit in prent.js, dus zoomen en slepen gaat overal gelijk.
// lijst: [{ src, scherp, titel, tekst, plaats, vak }]; plaats is het adres van wat er op een foto staat en tekst de uitleg; vak is de plek van het onderdeel als [x, y, breed, hoog], elk van 0 tot 1. Dan begint het beeld daar.
// haal: [{ href, naam }], knoppen om het beeld te downloaden. url en bij: link naar de oorspronkelijke pagina en de naam daarvan.
// scherp is een grotere versie van hetzelfde beeld, die pas wordt geladen als het venster opengaat.
import { bronregel, plekregel } from './herkomst.js';
import { prent, bladertoetsen } from './prent.js';
let bak, toonPrent, lijst = [], nr = 0;
const q = s => bak.querySelector(s);
function maak() {
  bak = document.createElement('dialog'); bak.className = 'lezer lichtbak'; bak.setAttribute('aria-labelledby', 'lichtbaktitel');
  bak.innerHTML = `<div class="lezerkop"><button type="button" data-l="-1">Vorige</button><span aria-live="polite"></span><button type="button" data-l="1">Volgende</button><button type="button" class="weg">Sluiten</button></div>
   <div class="lezerbeeld"></div><div class="lezertekst"><h2 id="lichtbaktitel" tabindex="-1"></h2><p class="beeldplaats"><b>Adres</b><br><span></span></p><h3 class="beeldwaarom">Waarom is deze plek belangrijk?</h3><p class="beeldtekst"></p><p class="haal"></p><p class="herkomst"><b></b><br><span></span></p></div>`;
  document.body.append(bak); toonPrent = prent(q('.lezerbeeld')); bladertoetsen(bak, s => toon(nr + s));
  bak.querySelectorAll('[data-l]').forEach(k => k.onclick = () => toon(nr + +k.dataset.l)); q('.weg').onclick = () => bak.close();
  bak.addEventListener('click', e => { if (e.target === bak) bak.close() }); bak.addEventListener('close', () => toonPrent(null)); bak.addEventListener('keydown', e => e.stopPropagation());
}
function toon(n) {
  nr = Math.max(0, Math.min(lijst.length - 1, n)); const b = lijst[nr], een = lijst.length < 2;
  q('.lezerkop span').textContent = een ? '' : `${nr + 1} van ${lijst.length}`; bak.querySelectorAll('[data-l]').forEach(k => { k.hidden = een; k.disabled = k.dataset.l < 0 ? !nr : nr === lijst.length - 1 });
  q('h2').textContent = b.titel; q('.beeldtekst').textContent = b.tekst || ''; q('.beeldplaats').hidden = q('.beeldwaarom').hidden = !b.plaats; q('.beeldplaats span').textContent = b.plaats || ''; q('.haal').replaceChildren(...(b.haal || []).map(h => Object.assign(document.createElement('a'), { href: h.href, download: '', textContent: h.naam })));
  const link = bronregel(b), plek = plekregel(b); q('.herkomst b').replaceChildren(link); q('.herkomst>span').textContent = plek; q('.herkomst').hidden = !link.childNodes.length && !plek;
  q('.lezertekst').scrollTop = 0; toonPrent({ ...b, galerij: true }); q('h2').focus({ preventScroll: true });
}
export function vergroot(l, n = 0) { if (!bak) maak(); lijst = l; if (!bak.open) bak.showModal(); toon(n) }
