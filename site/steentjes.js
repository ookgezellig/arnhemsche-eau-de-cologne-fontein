// De bouwdoos en de fontein in steentjes, allebei met de muis, vinger of pijltjes rond te draaien.
import { maakVorm } from './steentjes-vorm.js';
const klem = (v, a, b) => Math.min(b, Math.max(a, v)), rustig = matchMedia('(prefers-reduced-motion: reduce)').matches;

// Slepen, uitrollen en pijltjes. s: { a, b } in radialen; b tussen bmin en bmax. Met een vinger draait het alleen opzij, zodat de pagina kan blijven scrollen.
function draaibaar(el, s, { bmin, bmax, zmax, teken }) {
  Object.assign(s, { z: 1, px: 0, py: 0 }); let zd = 1, anker = [0, 0], zbezig = 0, wiel = 0, rol = 0; const vingers = new Map();
  let vast = null, va = 0, vb = 0, doel = null, bezig = 0, vorig = 0;
  const stap = t => {
    const dt = Math.min(50, t - vorig || 16); vorig = t; bezig = 0; let door = false;
    if (doel) { const k = 1 - Math.exp(-dt / 170); s.a += (doel.a - s.a) * k; s.b += (doel.b - s.b) * k; door = Math.abs(doel.a - s.a) + Math.abs(doel.b - s.b) > .002; if (!door) { s.a = doel.a; s.b = doel.b; doel = null } }
    else if (!vast && Math.abs(va) + Math.abs(vb) > .00004) { s.a += va * dt; s.b = klem(s.b + vb * dt, bmin, bmax); const w = Math.exp(-dt / 260); va *= w; vb *= w; door = true }
    teken(); if (door) vraag();
  };
  const vraag = () => { if (!bezig) { if (!vorig || performance.now() - vorig > 100) vorig = performance.now(); bezig = requestAnimationFrame(stap) } };
  // Zoomen: het punt onder de muis blijft op zijn plek. px en py zijn de verschuiving in beeldpunten vanaf het midden.
  const zet = (z, a = anker) => { z = klem(z, 1, zmax); const k = z / s.z, mx = (z - 1) * el.clientWidth / 2, my = (z - 1) * el.clientHeight / 2; s.px = klem(a[0] - (a[0] - s.px) * k, -mx, mx); s.py = klem(a[1] - (a[1] - s.py) * k, -my, my); s.z = z };
  const zstap = () => { zbezig = 0; const klaar = rustig || Math.abs(zd - s.z) < .004; zet(klaar ? zd : s.z + (zd - s.z) * .2); teken(); if (!klaar) zbezig = requestAnimationFrame(zstap) };
  const zoom = (f, a = [0, 0]) => { zd = klem(zd * f, 1, zmax); anker = a; if (!zbezig) zbezig = requestAnimationFrame(zstap) };
  const plek = (x, y) => { const r = el.getBoundingClientRect(); return [x - r.left - r.width / 2, y - r.top - r.height / 2] };
  // Was de pagina al aan het scrollen, of kan het niet verder, dan scrolt de pagina gewoon door.
  addEventListener('scroll', () => { rol = performance.now() }, { passive: true });
  el.addEventListener('wheel', e => { const nu = performance.now(), d = e.deltaY * (e.deltaMode === 1 ? 33 : e.deltaMode === 2 ? 400 : 1); if (!d || (!e.ctrlKey && nu - rol < 250)) return; if (d > 0 ? zd <= 1 : zd >= zmax) { if (nu - wiel < 350) { wiel = nu; e.preventDefault() } return } e.preventDefault(); wiel = nu; zoom(Math.exp(-klem(d, -120, 120) * (e.ctrlKey ? .01 : .0022)), plek(e.clientX, e.clientY)) }, { passive: false });
  const knijp = () => { const [a, b] = [...vingers.values()]; return { l: Math.max(20, Math.hypot(a[0] - b[0], a[1] - b[1])), m: plek((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) } }; let kn = null;
  el.addEventListener('pointerdown', e => { if (e.pointerType === 'touch') { vingers.set(e.pointerId, [e.clientX, e.clientY]); if (vingers.size === 2) { kn = knijp(); vast = null; va = vb = 0; el.setPointerCapture(e.pointerId); return } } if (e.button || vingers.size > 1) return; vast = { x: e.clientX, y: e.clientY, t: e.timeStamp }; va = vb = 0; doel = null; el.setPointerCapture(e.pointerId); el.classList.add('vast') });
  el.addEventListener('pointermove', e => { if (vingers.has(e.pointerId)) { vingers.set(e.pointerId, [e.clientX, e.clientY]); if (kn && vingers.size === 2) { const n = knijp(); zet(s.z * n.l / kn.l, n.m); const mx = (s.z - 1) * el.clientWidth / 2, my = (s.z - 1) * el.clientHeight / 2; s.px = klem(s.px + n.m[0] - kn.m[0], -mx, mx); s.py = klem(s.py + n.m[1] - kn.m[1], -my, my); zd = s.z; kn = n; teken(); return } } if (!vast) return; const m = Math.PI * 1.25 / el.clientWidth / s.z ** .8, dx = (e.clientX - vast.x) * m, dy = e.pointerType === 'touch' ? 0 : (e.clientY - vast.y) * m, dt = Math.max(4, e.timeStamp - vast.t); s.a += dx; s.b = klem(s.b + dy, bmin, bmax); va = va * .5 + dx / dt * .5; vb = vb * .5 + dy / dt * .5; vast = { x: e.clientX, y: e.clientY, t: e.timeStamp }; vraag() });
  const los = e => { vingers.delete(e.pointerId); if (vingers.size < 2) kn = null; if (!vast) return; if (e.timeStamp - vast.t > 90 || rustig) va = vb = 0; vast = null; el.classList.remove('vast'); vraag() }; for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) el.addEventListener(n, los);
  el.addEventListener('keydown', e => { const k = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key]; if (!k) return; e.preventDefault(); const u = doel || s; naar(u.a + k[0] * .26, u.b + k[1] * .13) });
  const naar = (a, b = s.b) => { va = vb = 0; doel = { a, b: klem(b, bmin, bmax) }; if (rustig) { Object.assign(s, doel); doel = null } vraag() };
  return { naar, vraag, zoom };
}
// Draai langs de kortste weg naar een hoek.
const kort = (nu, wil) => wil + Math.round((nu - wil) / (2 * Math.PI)) * 2 * Math.PI;
const zodra = (el, f) => { const o = new IntersectionObserver(l => { if (l.some(e => e.isIntersecting)) { o.disconnect(); f() } }, { rootMargin: '300px' }); o.observe(el) };
const inZicht = (el, f) => { const o = new IntersectionObserver(l => { if (l.some(e => e.isIntersecting)) { o.disconnect(); f() } }, { threshold: .55 }); o.observe(el) };

// De doos: een bak met een los deksel dat er van voren overheen schuift. Maten in delen van de breedte van het vak.
const B = 72, H = 96, DIEP = 28, DEKSEL = 17, KARTON = .7;
export function doos(el, knoppen) {
  zodra(el, async () => {
    const map = new URL('./beelden/steentjes/', import.meta.url), maak = (k, ouder) => { const e = document.createElement('div'); e.className = k; ouder?.append(e); return e }, d = maak('doos');
    const beelden = Object.fromEntries(await Promise.all(['voorkant', 'achterkant', 'links', 'rechts', 'binnenkant'].map(async n => { const i = new Image(); i.src = new URL(`kant-${n}.webp`.replace('kant-binnenkant', 'binnenkant'), map); i.alt = ''; i.draggable = false; await i.decode(); return [n, i] })).catch(() => [])); if (!beelden.voorkant) return;
    // een vlak van b bij h, met het midden in het midden van de doos; h0 is de draaiing opzij, voor de belichting
    const licht = [], deksel = maak('stuk', d), bak = maak('stuk', d);
    const vlak = (ouder, soort, b, h, plaats, h0, beeld) => { const v = maak('kant ' + soort, ouder), s = v.style, c = n => `calc(${n}*var(--c))`; s.width = c(b); s.height = c(h); s.left = c((B - b) / 2); s.top = c((H - h) / 2); s.transform = plaats.replace(/\{([^}]+)\}/g, (_, n) => c(n)); if (beeld) v.append(beelden[beeld]); const g = document.createElement('i'); v.append(g); if (h0 !== null) licht.push([g, h0]) };
    // schaal: een open doos van b bij h, van achter (z0) tot voor (z1); dicht is de kant met de bodem
    const Q = Math.PI / 2, schaal = (ouder, soort, b, h, z0, z1, dicht, plaat, kanten) => {
      const m = (z0 + z1) / 2, l = z1 - z0, k = KARTON, z = dicht > 0 ? z1 : z0;
      vlak(ouder, soort, b, h, dicht > 0 ? `translateZ({${z}})` : `translateZ({${z}}) rotateY(180deg)`, dicht > 0 ? 0 : 2 * Q, plaat);
      for (const [n, x, r, h0] of [['links', -1, -90, -Q], ['rechts', 1, 90, Q]]) { vlak(ouder, `${soort} zij ${n}`, l, h, `translate3d({${x * b / 2}},0,{${m}}) rotateY(${r}deg)`, h0, kanten?.[n]); vlak(ouder, soort + ' in', l, h, `translate3d({${x * (b / 2 - k)}},0,{${m}}) rotateY(${-r}deg)`, null) }
      for (const [y, r, n] of [[-1, 90, 'boven'], [1, -90, 'onder']]) { vlak(ouder, `${soort} ${n}`, b, l, `translate3d(0,{${y * h / 2}},{${m}}) rotateX(${r}deg)`, null); vlak(ouder, soort + ' in', b, l, `translate3d(0,{${y * (h / 2 - k)}},{${m}}) rotateX(${-r}deg)`, null) }
      vlak(ouder, soort + ' in bodem', b - k, h - k, dicht > 0 ? `translateZ({${z - k}}) rotateY(180deg)` : `translateZ({${z + k}})`, null, dicht > 0 ? null : 'binnenkant');
      vlak(ouder, soort + ' rand', b, h, dicht > 0 ? `translateZ({${z0}}) rotateY(180deg)` : `translateZ({${z1}})`, null); // de rand van het karton
    };
    schaal(bak, 'bak', B - 1.8, H - 1.8, -DIEP / 2, DIEP / 2 - .9, -1, 'achterkant');
    schaal(deksel, 'dek', B, H, DIEP / 2 - DEKSEL, DIEP / 2, 1, 'voorkant', { links: 'links', rechts: 'rechts' });
    const schim = maak('schim'); el.replaceChildren(schim, d);
    const s = { a: rustig ? .5 : -.5, b: .13, open: 0 }; let maatk = 1, wil = 0, lus = 0;
    const vloei = (x, a, b) => { x = klem((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x) };
    const teken = () => {
      const k = s.z > 1.35 ? 3 : 1; if (k !== maatk) { maatk = k; d.style.setProperty('--k', k) } // van dichtbij groter opmaken en terugschalen: dan tekent de browser hem scherp
      // openen: eerst komt het deksel naar voren, dan schuift het opzij en komt het naast de bak te staan
      const p = vloei(s.open, 0, .5), q = vloei(s.open, .35, 1), c = n => `calc(${n.toFixed(3)}*var(--c))`, m = s.z / k * (1 - .4 * q);
      deksel.style.transform = `translate3d(${c(-40 * q)},0,${c(30 * p - 24 * q)}) rotateY(${(-.12 * q).toFixed(3)}rad)`; bak.style.transform = `translateX(${c(40 * q)})`;
      d.style.transform = `translate(${s.px.toFixed(2)}px, ${s.py.toFixed(2)}px) scale3d(${m.toFixed(4)}, ${m.toFixed(4)}, ${(m).toFixed(4)}) rotateX(${-s.b}rad) rotateY(${s.a}rad)`;
      schim.style.opacity = klem(2.2 - 1.2 * s.z, 0, 1) * (1 - q); schim.style.setProperty('--b', (.72 + .28 * Math.abs(Math.cos(s.a))).toFixed(3));
      // licht van linksvoor: een kant die wegdraait wordt donkerder, en over de grote vlakken schuift een glans
      for (const [g, h0] of licht) { const h = s.a + h0, l = Math.max(0, Math.cos(h + .5)); g.style.setProperty('--d', (.42 * (1 - l)).toFixed(3)); g.style.setProperty('--g', (50 - Math.sin(h) * 130).toFixed(1) + '%') }
    };
    const draai = draaibaar(el, s, { bmin: -.35, bmax: .75, zmax: 4, teken }); teken(); if (!rustig) inZicht(el, () => { if (!wil) draai.naar(.5) });
    const knop = knoppen.find(k => 'open' in k.dataset), openen = v => { wil = v ? 1 : 0; knop.setAttribute('aria-pressed', !!v); knop.textContent = v ? 'Doos dicht' : 'Doos open'; if (rustig) { s.open = wil; teken(); return } let t0 = performance.now(); cancelAnimationFrame(lus); const stap = t => { const dt = klem(t - t0, 0, 50) / 1300; t0 = t; s.open = wil ? Math.min(1, s.open + dt) : Math.max(0, s.open - dt); teken(); if (s.open !== wil) lus = requestAnimationFrame(stap) }; lus = requestAnimationFrame(stap) };
    for (const k of knoppen) k.addEventListener('click', () => { if (k === knop) { openen(!wil); draai.naar(kort(s.a, wil ? .3 : .5), wil ? .16 : .13) } else if (k.dataset.zoom) draai.zoom(+k.dataset.zoom); else draai.naar(kort(s.a, +k.dataset.naar), .13) }); knop.disabled = false; window.DOOS = s;
  });
}

const VS = `#version 300 es
layout(location=0) in vec3 p; layout(location=1) in vec3 n; layout(location=2) in vec4 k; layout(location=3) in vec3 e; uniform mat4 PV; out vec3 P,N; out vec4 K; flat out float Mt; out vec2 T;
void main(){ P=p; N=n; K=vec4(k.rgb*k.rgb,k.a); Mt=e.z; T=e.xy; gl_Position=PV*vec4(p,1.); }`;
const VSs = `#version 300 es
layout(location=0) in vec3 p; uniform mat4 PV; void main(){ gl_Position=PV*vec4(p,1.); }`, FSs = `#version 300 es
precision mediump float; void main(){}`;
const FS = `#version 300 es
precision highp float; precision highp sampler2DShadow;
in vec3 P,N; in vec4 K; flat in float Mt; in vec2 T; uniform mat4 L1,L2; uniform vec3 d1,d2,oog,rx; uniform float koepel; uniform bool vloer; uniform sampler2DShadow s1,s2; uniform sampler2D druk; out vec4 uit;
float vrij(sampler2DShadow s,mat4 L,vec3 n){ vec4 q=L*vec4(P+n*.06,1.); vec3 c=q.xyz*.5+.5; if(any(lessThan(c.xy,vec2(0.)))||any(greaterThan(c.xy,vec2(1.)))) return 1.; return texture(s,vec3(c.xy,c.z-.001)); }
vec3 omgeving(vec3 r){ float h=r.z*.5+.5; vec3 q=vec3(dot(r,rx),dot(r,vec3(-rx.y,rx.x,0.)),r.z); vec3 c=mix(vec3(.05,.045,.04),vec3(.62,.64,.68),smoothstep(.35,1.,h));
  c+=vec3(3.2,3.,2.7)*smoothstep(.80,.93,dot(q,normalize(vec3(-.45,-.72,.75)))); c+=vec3(1.5,1.6,1.8)*smoothstep(.86,.95,dot(q,normalize(vec3(.9,-.1,.35)))); return c; }
void main(){ vec3 n=normalize(N), v=normalize(oog-P); if(dot(n,v)<0.) n=-n;
  float z1=vrij(s1,L1,n), a1=z1*max(dot(n,d1),0.), z2=koepel>.5?vrij(s2,L2,n):.8, a2=koepel>.5?z2*max(dot(n,d2),0.):(.25+.25*n.z)*.72;
  if(vloer){ float o=1.-(z1*.62+(koepel>.5?z2*max(d2.z,0.)*.76:.38)); o=clamp(o,-1.,1.)*.82*(1.-smoothstep(27.,52.,length(P.xy-vec2(15.,18.)))); uit=vec4(0.,0.,0.,o); return; }
  vec3 k=K.rgb; float m=Mt; if(T.x>0.){ k=texture(druk,T).rgb; m=0.; }
  vec3 licht=vec3(2.5,2.32,2.05)*a1+vec3(1.75,1.85,2.05)*a2+vec3(.05,.045,.04), r=reflect(-v,n); float f=pow(1.-max(dot(n,v),0.),5.), open=.25+.75*z2;
  float g=mix(180.,38.,m), sp=pow(max(dot(n,normalize(d1+v)),0.),g)*(g+8.)/25.*z1*step(0.,dot(n,d1)); vec3 F0=mix(vec3(.045),k*1.25,m), F=F0+(1.-F0)*f*.7;
  vec3 c=k*(1.-m*.55)*licht*.62+F*(omgeving(r)*open+sp*2.4); uit=vec4(min(c,vec3(8.))*K.a,K.a); }`;
const PLAT = `#version 300 es
void main(){ gl_Position=vec4(vec2[3](vec2(-1.,-1.),vec2(3.,-1.),vec2(-1.,3.))[gl_VertexID],0.,1.); }`;
const FSo = `#version 300 es
precision highp float; uniform sampler2D b; uniform float w; out vec4 u; void main(){ u=texelFetch(b,ivec2(gl_FragCoord.xy),0)*w; }`;
const FSe = `#version 300 es
precision highp float; uniform sampler2D b; uniform float n; out vec4 u; void main(){ vec4 q=texelFetch(b,ivec2(gl_FragCoord.xy),0)/n; q.a=clamp(q.a,0.,1.); vec3 x=q.a>0.?q.rgb/max(q.a,1e-4)*.86:vec3(0.); x=clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); u=vec4(pow(x,vec3(1./2.2))*q.a,q.a); }`;

export function fontein(el, knoppen) { zodra(el, () => bouw(el, knoppen).catch(e => console.warn('fontein in steentjes blijft een plaatje:', e))) }

async function bouw(el, knoppen) {
  const c = document.createElement('canvas'), gl = c.getContext('webgl2', { alpha: true, premultipliedAlpha: true, antialias: false, powerPreference: 'high-performance' });
  if (!gl || !gl.getExtension('EXT_color_buffer_float')) throw 'geen WebGL2 met zwevende komma';
  const im = new Image(); im.src = new URL('./beelden/steentjes/opdruk.webp', import.meta.url);
  const [M] = await Promise.all([fetch(new URL('../ontwerp/steentjes/model.json', import.meta.url)).then(r => { if (!r.ok) throw r.status; return r.json() }), im.decode()]);
  await new Promise(r => setTimeout(r)); const G = maakVorm(M, false), klein = Math.min(screen.width, screen.height) < 600;
  // compact opslaan: 24 bytes per hoekpunt
  const B = new ArrayBuffer((G.n + 6) * 24), f = new Float32Array(B), b8 = new Uint8Array(B), i8 = new Int8Array(B), u16 = new Uint16Array(B), D = G.D, HB = 2048 / 1108;
  for (let i = 0; i < G.n; i++) { const o = i * 13, q = i * 6, y = i * 24; f[q] = D[o]; f[q + 1] = D[o + 1]; f[q + 2] = D[o + 2]; for (let k = 0; k < 3; k++) { i8[y + 12 + k] = Math.round(klem(D[o + 3 + k], -1, 1) * 127); b8[y + 16 + k] = Math.round(Math.sqrt(klem(D[o + 6 + k], 0, 1)) * 255) } b8[y + 19] = Math.round(D[o + 9] * 255); i8[y + 15] = D[o + 10] ? 127 : 0; if (D[o + 11] >= 0) { u16[y / 2 + 10] = Math.round(D[o + 11] * 65535); u16[y / 2 + 11] = Math.round(klem(D[o + 12] * HB, 0, 1) * 65535) } }
  [[-60, -60], [90, -60], [90, 90], [-60, -60], [90, 90], [-60, 90]].forEach(([x, y], i) => { const q = (G.n + i) * 6; f[q] = x; f[q + 1] = y; f[q + 2] = 0; i8[q * 4 + 14] = 127 });
  const vao = gl.createVertexArray(), I = new Uint32Array(G.dicht.length + G.helder.length); I.set(G.dicht); I.set(G.helder, G.dicht.length); gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, B, gl.STATIC_DRAW); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, I, gl.STATIC_DRAW);
  [[0, 3, gl.FLOAT, false, 0], [1, 3, gl.BYTE, true, 12], [2, 4, gl.UNSIGNED_BYTE, true, 16]].forEach(([l, n, t, g, o]) => { gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, n, t, g, 24, o) }); // metaal en opdruk zitten in twee aparte stukken
  gl.enableVertexAttribArray(3); gl.vertexAttribPointer(3, 2, gl.UNSIGNED_SHORT, true, 24, 20); gl.enableVertexAttribArray(4); gl.vertexAttribPointer(4, 1, gl.BYTE, true, 24, 15); gl.bindVertexArray(null);
  const prog = (vs, fs) => { const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw gl.getShaderInfoLog(h); gl.attachShader(p, h) } gl.linkProgram(p); const u = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const n = gl.getActiveUniform(p, i).name; u[n] = gl.getUniformLocation(p, n) } return { p, u } };
  const verf = prog(VS.replace('in vec3 e;', 'in vec2 e; layout(location=4) in float mt;').replace('Mt=e.z', 'Mt=mt'), FS), sch = prog(VSs, FSs), opt = prog(PLAT, FSo), eind = prog(PLAT, FSe);
  const tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex); gl.texImage2D(gl.TEXTURE_2D, 0, gl.SRGB8_ALPHA8, gl.RGBA, gl.UNSIGNED_BYTE, im); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); const an = gl.getExtension('EXT_texture_filter_anisotropic'); if (an) gl.texParameterf(gl.TEXTURE_2D, an.TEXTURE_MAX_ANISOTROPY_EXT, 8);
  const ZK = klein ? 1536 : 2048, kaart = () => { const t = gl.createTexture(), o = gl.createFramebuffer(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.DEPTH_COMPONENT24, ZK, ZK); for (const [k, w] of [[gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE], [gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, w); gl.bindFramebuffer(gl.FRAMEBUFFER, o); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, t, 0); return { t, o } }, S1 = kaart(), S2 = kaart();
  let W = 0, H = 0, R, Q, A; const weg = []; // R: vier monsters per beeldpunt; Q: samengevoegd; A: optelsom van alle beurten
  const maten = () => {
    const d = Math.min(devicePixelRatio || 1, klein ? 1.75 : 2), w = Math.round(el.clientWidth * d), h = Math.round(el.clientHeight * d); if (!w || !h || (w === W && h === H)) return; W = c.width = w; H = c.height = h; for (const q of weg.splice(0)) q();
    const vlak = () => { const t = gl.createTexture(), o = gl.createFramebuffer(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA16F, w, h); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST); gl.bindFramebuffer(gl.FRAMEBUFFER, o); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); weg.push(() => { gl.deleteTexture(t); gl.deleteFramebuffer(o) }); return { t, o } };
    Q = vlak(); A = vlak(); R = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, R); const n = Math.min(4, gl.getInternalformatParameter(gl.RENDERBUFFER, gl.RGBA16F, gl.SAMPLES)[0] || 0); for (const [fm, at] of [[gl.RGBA16F, gl.COLOR_ATTACHMENT0], [gl.DEPTH_COMPONENT24, gl.DEPTH_ATTACHMENT]]) { const r = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, r); gl.renderbufferStorageMultisample(gl.RENDERBUFFER, n, fm, w, h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, at, gl.RENDERBUFFER, r); weg.push(() => gl.deleteRenderbuffer(r)) } const o = R; weg.push(() => gl.deleteFramebuffer(o));
    if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) throw 'beeldbuffer lukt niet';
  };
  const norm = a => { const l = Math.hypot(...a) || 1; return a.map(v => v / l) }, dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], kruis = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], plus = (a, b, k = 1) => a.map((v, i) => v + b[i] * k);
  const mul = (X, Y) => { const o = new Float32Array(16); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) for (let k = 0; k < 4; k++) o[j * 4 + i] += X[k * 4 + i] * Y[j * 4 + k]; return o }, kijk = (o, d) => { const z = norm(plus(o, d, -1)), x = norm(kruis(Math.abs(z[2]) > .999 ? [0, 1, 0] : [0, 0, 1], z)), y = kruis(z, x); return new Float32Array([x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -dot(x, o), -dot(y, o), -dot(z, o), 1]) };
  const hal = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b) } return r };
  const MID = [13.5, 17, 22.4], s = { a: 0, b: .285, r: 148 }, BEURTEN = klein ? 40 : 72, EERST = 5; let beurt = 0, som = 0, lus = 0;
  const lichtkaart = (S, d) => { const L = mul(new Float32Array([1 / 47, 0, 0, 0, 0, 1 / 47, 0, 0, 0, 0, -1 / 75, 0, 0, 0, -1, 1]), kijk(plus([14, 18, 20], d, 75), [14, 18, 20])); gl.bindFramebuffer(gl.FRAMEBUFFER, S.o); gl.viewport(0, 0, ZK, ZK); gl.clear(gl.DEPTH_BUFFER_BIT); gl.useProgram(sch.p); gl.uniformMatrix4fv(sch.u.PV, false, L); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1.5, 2); gl.drawElements(gl.TRIANGLES, G.dicht.length, gl.UNSIGNED_INT, 0); gl.disable(gl.POLYGON_OFFSET_FILL); return L };
  // Beurt 0 geeft meteen een compleet beeld met geschat zacht licht. Staat het model stil, dan komt er elke beurt een lichtrichting bij en wordt de schaduw zacht.
  const beeld = () => {
    maten(); if (!W) return; const i = beurt, az = -2.124 - s.a, cb = Math.cos(s.b), oog = plus(MID, [cb * Math.cos(az), cb * Math.sin(az), Math.sin(s.b)], s.r), rx = [-Math.sin(az), Math.cos(az), 0], vo = [Math.cos(az), Math.sin(az), 0];
    const z0 = norm([rx[0] * -.42 + vo[0] * .68, rx[1] * -.42 + vo[1] * .68, .8]), u = norm(kruis(z0, [0, 0, 1])), w = kruis(u, z0), q = i ? .17 * Math.sqrt(hal(i, 2)) : 0, h = 2 * Math.PI * hal(i, 3), d1 = norm(plus(plus(z0, u, q * Math.cos(h)), w, q * Math.sin(h))), z2 = .04 + .96 * hal(i, 5), h2 = 2 * Math.PI * hal(i, 7), c2 = Math.sqrt(1 - z2 * z2), d2 = [c2 * Math.cos(h2), c2 * Math.sin(h2), z2];
    gl.bindVertexArray(vao); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.depthMask(true); gl.disable(gl.BLEND); const L1 = lichtkaart(S1, d1), L2 = i ? lichtkaart(S2, d2) : L1;
    const t = 1 / Math.tan(.2415), n = Math.max(8, s.r - 75), f = s.r + 110, jx = i ? (hal(i, 2) - .5) * 2 / W : 0, jy = i ? (hal(i, 3) - .5) * 2 / H : 0, lz = s.z * t * Math.min(1, H / W * .87), PV = mul(new Float32Array([lz, 0, 0, 0, 0, lz * W / H, 0, 0, -jx - 2 * s.px / el.clientWidth, -jy + 2 * s.py / el.clientHeight, (f + n) / (n - f), -1, 0, 0, 2 * f * n / (n - f), 0]), kijk(oog, MID));
    gl.bindFramebuffer(gl.FRAMEBUFFER, R); gl.viewport(0, 0, W, H); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.useProgram(verf.p); const v = verf.u; gl.uniformMatrix4fv(v.PV, false, PV); gl.uniformMatrix4fv(v.L1, false, L1); gl.uniformMatrix4fv(v.L2, false, L2); gl.uniform3fv(v.d1, d1); gl.uniform3fv(v.d2, d2); gl.uniform3fv(v.oog, oog); gl.uniform3fv(v.rx, rx); gl.uniform1f(v.koepel, i ? 1 : 0); [S1.t, S2.t, tex].forEach((x, k) => { gl.activeTexture(gl.TEXTURE0 + k); gl.bindTexture(gl.TEXTURE_2D, x) }); gl.uniform1i(v.s1, 0); gl.uniform1i(v.s2, 1); gl.uniform1i(v.druk, 2);
    gl.uniform1i(v.vloer, 0); gl.drawElements(gl.TRIANGLES, G.dicht.length, gl.UNSIGNED_INT, 0); if (s.b > 0) { gl.uniform1i(v.vloer, 1); gl.drawArrays(gl.TRIANGLES, G.n, 6) }
    gl.uniform1i(v.vloer, 0); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.drawElements(gl.TRIANGLES, G.helder.length, gl.UNSIGNED_INT, G.dicht.length * 4); gl.disable(gl.BLEND);
    gl.bindFramebuffer(gl.READ_FRAMEBUFFER, R); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, Q.o); gl.blitFramebuffer(0, 0, W, H, 0, 0, W, H, gl.COLOR_BUFFER_BIT, gl.NEAREST);
    gl.disable(gl.DEPTH_TEST); gl.activeTexture(gl.TEXTURE0); gl.bindFramebuffer(gl.FRAMEBUFFER, A.o); if (!i) { gl.clear(gl.COLOR_BUFFER_BIT); som = 0 } const g = i ? 1 : EERST; som += g; gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.useProgram(opt.p); gl.bindTexture(gl.TEXTURE_2D, Q.t); gl.uniform1i(opt.u.b, 0); gl.uniform1f(opt.u.w, g / 16); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.disable(gl.BLEND);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.useProgram(eind.p); gl.bindTexture(gl.TEXTURE_2D, A.t); gl.uniform1i(eind.u.b, 0); gl.uniform1f(eind.u.n, som / 16); gl.drawArrays(gl.TRIANGLES, 0, 3); beurt++;
  };
  let zichtbaar = true; const verder = () => { lus = 0; if (!zichtbaar || beurt >= BEURTEN) return; beeld(); wacht() }, wacht = () => { if (!lus && beurt < BEURTEN) lus = requestAnimationFrame(verder) };
  const opnieuw = () => { beurt = 0; wacht() };
  const draai = draaibaar(el, s, { bmin: .02, bmax: 1.45, zmax: 5, teken: opnieuw });
  new IntersectionObserver(l => { zichtbaar = l.at(-1).isIntersecting; if (zichtbaar) wacht() }).observe(el); new ResizeObserver(opnieuw).observe(el);
  c.addEventListener('webglcontextlost', () => { zichtbaar = false; c.remove() });
  if (!rustig) s.a = -.9; beeld(); el.append(c); if (!rustig) inZicht(el, () => draai.naar(0));
  for (const k of knoppen) { k.disabled = false; k.addEventListener('click', () => { if (k.dataset.zoom) draai.zoom(+k.dataset.zoom); else draai.naar(kort(s.a, +k.dataset.naar), +(k.dataset.hoog || .285)) }) }
  window.STEEN = { s, get beurt() { return beurt }, driehoeken: I.length / 3, punten: G.n, gl };
}
