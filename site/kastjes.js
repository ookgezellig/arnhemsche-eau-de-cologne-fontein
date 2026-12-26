// De drie dubbele deurtjes aan de voorkant van het voetstuk. Vormen: scripts/kastjes.py.
// Scharnieren, draairichting en de inhoud van de kastjes zijn ingevuld; zie BEVINDINGEN.md.
// Per vak: [x, y van het draaipunt, hoogste hoek in graden], links en rechts. In mm op modelschaal.
// De zuiltjes met leeuwen staan vlak voor de naden. Daarom gaan sommige deurtjes minder ver open; gemeten met 'python scripts/kastjes.py meten'.
const SCHARNIER = { v1: { l: [-105.1, -117.7, 90], r: [-46, -117.7, 88] }, v2: { l: [-37.6, -117.7, 67], r: [37, -117.7, 80] }, v3: { l: [45.4, -117.7, 75], r: [104.5, -117.7, 90] } };
const vloei = t => t * t * (3 - 2 * t);

export function maakDeurtjes(dingen, maat) {
  const stand = { v1: { nu: 0, doel: 0 }, v2: { nu: 0, doel: 0 }, v3: { nu: 0, doel: 0 } }, alle = Object.values(stand);
  const deuren = dingen.flatMap(d => { const m = /^deur_.*_(v\d)_([lr])$/.exec(d.naam); return m ? [{ d, vak: m[1], kant: m[2] }] : [] });
  const inhoud = dingen.filter(d => /^(kastje|kastfles)_/.test(d.naam)); for (const d of inhoud) d.vak = /_(v\d)/.exec(d.naam)[1];
  // f: hoe ver de fontein uit elkaar is geschoven, van 0 tot 1
  function zet(f) {
    for (const { d, vak, kant } of deuren) {
      const [x, y, hoek] = SCHARNIER[vak][kant], t = stand[vak].nu, li = kant === 'l'; // de slaglijst zit op het linkerdeurtje: dat gaat dus als eerste open en als laatste dicht
      const h = vloei(Math.min(1, Math.max(0, li ? t / .92 : (t - .08) / .92))) * hoek * Math.PI / 180 * (li ? -1 : 1), c = Math.cos(h), s = Math.sin(h), px = x * maat, pz = -y * maat;
      for (let k = 0; k < 4; k++) { const X = d.M0[k * 4] - (k === 3 ? px : 0), Z = d.M0[k * 4 + 2] - (k === 3 ? pz : 0); d.M[k * 4] = X * c + Z * s + (k === 3 ? px + d.weg[0] * f : 0); d.M[k * 4 + 2] = Z * c - X * s + (k === 3 ? pz + d.weg[2] * f : 0) }
      d.M[13] = d.M0[13] + d.weg[1] * f;
    }
  }
  return {
    zet, stand, get open() { return alle.some(q => q.doel) },
    // v: open of dicht; vak: v1, v2 of v3, of niets voor alle drie
    zetDoel(v, vak) { for (const q of vak ? [stand[vak]] : alle) q.doel = v ? 1 : 0 },
    meteenDicht() { const was = alle.some(q => q.nu || q.doel); for (const q of alle) q.nu = q.doel = 0; return was },
    // een stukje verder; 0: niets te doen, 1: in beweging, 2: net klaar
    stap(dt) { let b = 0; for (const q of alle) if (q.nu !== q.doel) { q.nu = q.doel ? Math.min(1, q.nu + dt) : Math.max(0, q.nu - dt); b = Math.max(b, q.nu === q.doel ? 1 : 2) } return b === 2 ? 1 : b ? 2 : 0 },
    // achter een dicht deurtje hoeft niets getekend te worden
    verstopt: d => !!d.vak && !stand[d.vak].nu,
    // de vier hoeken van de opening, voor de muis
    openingen: () => Object.entries(SCHARNIER).map(([vak, { l, r }]) => ({ vak, hoeken: [[l[0], 26], [r[0], 26], [r[0], 77], [l[0], 77]].map(([x, z]) => [x * maat, z * maat, 119 * maat]) })),
  };
}
