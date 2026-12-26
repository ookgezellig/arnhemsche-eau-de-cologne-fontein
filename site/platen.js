// Foto's en tekeningen op een pagina openen in dezelfde vergroting als het bronmateriaal: inzoomen, schuiven en doorbladeren.
import { vergroot } from './lichtbak.js';
const SCHERP = ['ontwerp-cuypers.jpg', 'foto-koninklijke-verzamelingen.jpg'];
export function platen(keuze) {
  const alle = [...document.querySelectorAll(keuze)], lijst = alle.map(a => {
    const f = a.closest('figure')?.querySelector('figcaption'), c = f?.querySelector('cite'), src = a.getAttribute('href'), n = src.split('/').pop();
    return { src, scherp: SCHERP.includes(n) ? `site/beelden/bronnen/groot/${n}` : undefined, titel: a.dataset.titel || a.closest('.stuk')?.querySelector('h3').textContent || '', tekst: f ? f.textContent.replace(c?.textContent ?? '', '').trim() : '', herkomst: c?.textContent || '' };
  });
  alle.forEach((a, n) => a.addEventListener('click', e => { if (e.ctrlKey || e.metaKey || e.shiftKey) return; e.preventDefault(); vergroot(lijst, n) }));
}
