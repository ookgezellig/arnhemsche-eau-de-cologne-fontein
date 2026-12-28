// Lazy loading, maar ruim op tijd: beelden laden al een paar schermen voordat je er bent, dus ook als je hard scrolt.
// eerst(l) laadt beelden rustig op de achtergrond, een paar tegelijk. Dat gebeurt niet als iemand databesparing heeft aanstaan.
export const zuinig = () => !!navigator.connection?.saveData || /2g/.test(navigator.connection?.effectiveType || '');
const nu = i => { if (i.loading === 'lazy') i.loading = 'eager' };
export function vooruit(beelden) {
  if (zuinig()) return; const o = new IntersectionObserver(l => l.forEach(e => { if (e.isIntersecting) { nu(e.target); o.unobserve(e.target) } }), { rootMargin: '3000px 1500px' });
  beelden.forEach(i => { if (i.loading === 'lazy' && !i.complete) o.observe(i) });
}
export function eerst(beelden, tegelijk = 4) {
  if (zuinig()) return; const l = beelden.filter(i => i.loading === 'lazy' && !i.complete), volgend = () => { const i = l.shift(); if (!i) return; if (i.complete) return volgend(); const n = new Image(); n.onload = n.onerror = volgend; n.fetchPriority = 'low'; n.src = i.src };
  const begin = () => (window.requestIdleCallback || setTimeout)(() => { for (let k = 0; k < tegelijk; k++) volgend() }); if (document.readyState === 'complete') begin(); else addEventListener('load', begin, { once: true });
}
