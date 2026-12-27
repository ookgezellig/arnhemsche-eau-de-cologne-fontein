// Een beeld dat nog onderweg is, is een kloppend blok in zijn eigen vorm. Regels zijn er alleen waar tekst komt.
export function laadblok(i) {
  if (i.complete && i.naturalWidth) return; const uit = () => i.classList.remove('laadt');
  i.addEventListener('load', uit, { once: true }); i.addEventListener('error', uit, { once: true });
  setTimeout(() => { if (!i.complete) i.classList.add('laadt') }, 250); // wat snel laadt, flitst niet
}
