// Toont de fontein in de zaal en laat de bezoeker eromheen draaien.
// Zelfstandig WebGL2, zonder bibliotheken. Maten in meters, y omhoog, midden van de fontein in (0,0,0).
import { schuif, randen } from './delen.js';
import { deel, uitleg } from './uitleg.js';
const KAMER = { x0: -14.7, x1: 3.62, z0: -12.1, z1: 14, h: 8.7 }, DOEK = -2.02;

// Stand van de fotograaf bij CUBA_ph103.1a.jpg, teruggerekend uit de foto. raam = uitsnede in fotopixels.
export const FOTO = {"o": [-3.08797, 1.79014, 8.5346], "r": [0.93915, -0.02301, 0.34273], "u": [0.00071, 0.99788, 0.06505], "f": [0.3435, 0.06085, -0.93718], "k": 972.9, "cx": 456, "cy": 575, "raam": [122, 99, 806, 994]};

// ---------- rekenen met vectoren en matrices (kolommen achter elkaar)
const vmin = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], punt = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const kruis = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const norm = a => { const l = Math.hypot(...a) || 1; return a.map(v => v / l) };
const maal = (a, b) => { const r = new Float32Array(16); for (let k = 0; k < 4; k++) for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) r[k * 4 + j] += a[i * 4 + j] * b[k * 4 + i]; return r };
const kijk = (o, d) => { const z = norm(vmin(o, d)), x = norm(kruis([0, 1, 0], z)), y = kruis(z, x); return new Float32Array([x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -punt(x, o), -punt(y, o), -punt(z, o), 1]) };
const lens = (hoek, v, n, f) => { const t = 1 / Math.tan(hoek / 2); return new Float32Array([t / v, 0, 0, 0, 0, t, 0, 0, 0, 0, (f + n) / (n - f), -1, 0, 0, 2 * f * n / (n - f), 0]) };
const vlakbeeld = (s, n, f) => new Float32Array([1 / s, 0, 0, 0, 0, 1 / s, 0, 0, 0, 0, 2 / (n - f), 0, 0, 0, (f + n) / (n - f), 1]);
const klem = (v, a, b) => Math.min(b, Math.max(a, v));

const VS = `#version 300 es
layout(location=0) in vec3 p; layout(location=1) in vec3 n;
uniform mat4 M,PV,L; out vec3 w,wn; out vec4 s;
void main(){ vec4 q=M*vec4(p,1.); w=q.xyz; wn=mat3(M)*n; s=L*q; gl_Position=PV*q; }`;
const FS = `#version 300 es
precision highp float; precision highp sampler2DShadow;
in vec3 w,wn; in vec4 s; out vec4 uit;
uniform vec3 oog,kleur,zon; uniform float metaal,ruw,dekking,soort; uniform sampler2DShadow schaduw;
float ruis(vec2 p){ return fract(sin(dot(floor(p),vec2(12.9898,78.233)))*43758.5453); }
float glad(vec2 p){ vec2 f=fract(p); f=f*f*(3.-2.*f); return mix(mix(ruis(p),ruis(p+vec2(1.,0.)),f.x),mix(ruis(p+vec2(0.,1.)),ruis(p+1.),f.x),f.y); }
void main(){
  vec3 N=normalize(wn), V=normalize(oog-w); if(dot(N,V)<0.) N=-N;
  vec3 b=kleur;
  if(soort>.5&&soort<1.5){ b*=.93+.05*glad(w.xz*.7)+.05*glad(w.xz*vec2(5.,2.))+.03*glad(w.xz*23.); }
  if(soort>1.5&&soort<2.5){ vec2 q=vec2(w.z,w.y-1.2)/.7; vec2 f=abs(fract(q)-.5); b*=1.-.16*smoothstep(.485,.497,max(f.x,f.y)); }
  float R0=ruw, mt=metaal; bool zink=metaal>.2&&abs(b.r-b.b)<.12, goud=metaal>.2&&!zink;
  if(zink||goud){
    // vlek en streep langs drie richtingen, zodat ze niet uitrekken op schuine vlakken
    vec3 k=pow(abs(normalize(wn)),vec3(4.)); k/=k.x+k.y+k.z; vec3 q=w*9.;
    float wolk=k.x*(glad(q.zy)*.55+glad(q.zy*3.3)*.45)+k.y*(glad(q.xz)*.55+glad(q.xz*3.3)*.45)+k.z*(glad(q.xy)*.55+glad(q.xy*3.3)*.45);
    float streep=glad(vec2(w.y*260.,(w.x+w.z)*9.))*(1.-k.y)+glad(vec2(w.x*260.,w.z*9.))*k.y;
    if(zink){ // handwerk uit 1875: plaatzink dat licht golft van het uitkloppen, met doffe aanslag
      float hol=1.-smoothstep(-.7,.5,N.y);
      b=mix(vec3(.25,.265,.275),vec3(.32,.335,.345),smoothstep(.2,.85,wolk)); b*=mix(1.,.86,hol*.6);
      mt=.9; R0=clamp(.36+.22*(wolk-.5),.24,.6);
      vec3 g=w*21., e=vec3(.35,0.,0.); // helling van een zachte ruis: ondiepe deukjes van enkele centimeters
      #define KLOP(p) (glad((p).xy+(p).z*.61)+glad((p).zy*.93+(p).x*.57+7.))
      float k0=KLOP(g); vec3 dg=vec3(KLOP(g+e.xyy)-k0,KLOP(g+e.yxy)-k0,KLOP(g+e.yyx)-k0); N=normalize(N-.09*(dg-N*dot(dg,N)));
    } else { b*=.86+.26*wolk; mt=.78; R0=clamp(.33+.2*(wolk-.5),.2,.5); }
  }
  vec3 h=s.xyz/s.w*.5+.5; float licht=0.;
  if(h.x<0.||h.x>1.||h.y<0.||h.y>1.) licht=1.;
  else for(int i=-1;i<2;i++) for(int j=-1;j<2;j++) licht+=texture(schaduw,vec3(h.xy+vec2(i,j)*.0009,h.z-.0012))/9.;
  float d=max(dot(N,zon),0.), dd=max(dot(N,normalize(vec3(.6,.35,.7))),0.);
  vec3 omg=mix(vec3(.34,.27,.21),vec3(.62,.6,.58),N.y*.5+.5);
  vec3 H=normalize(V+zon); float gl=mix(90.,9.,R0), sp=pow(max(dot(N,H),0.),gl)*(gl+8.)/26.;
  vec3 F=mix(vec3(.04),b,mt), R=reflect(-V,N);
  float ran=pow(1.-max(dot(N,V),0.),4.);
  vec3 spiegel=mix(vec3(.2,.13,.09),vec3(1.25,1.15,1.),smoothstep(-.25,.75,R.y+.25*R.x));
  if(zink){ // lichte ramen en donkere muur ertussen: door dat contrast leest het als metaal
    float h=atan(R.z,R.x), ramen=smoothstep(.15,.75,sin(h*3.+.9))*smoothstep(-.02,.22,R.y)*(1.-.45*smoothstep(.55,.95,R.y));
    spiegel=mix(vec3(.3,.27,.25),vec3(1.05,1.06,1.06),smoothstep(-.05,.95,R.y))+vec3(1.9)*ramen+vec3(.55,.47,.38)*smoothstep(-.1,-.7,R.y);
  } else if(goud){ // hoge ramen, een donkere horizon en warm licht van de vloer
    float v=smoothstep(.02,.5,R.y)*(.5+.5*smoothstep(-.5,.7,sin(atan(R.z,R.x)*4.+.6)));
    spiegel=mix(vec3(.17,.14,.12),vec3(1.9,1.9,1.85),v)+vec3(.62,.53,.42)*smoothstep(-.05,-.7,R.y)+.22; if(goud) spiegel=mix(spiegel,vec3(1.1,1.,.85),.35);
  }
  float bodem=soort<.5?mix(.55,1.,smoothstep(0.,.9,w.y)):1.;
  vec3 c=b*(1.-.6*mt)*(omg*bodem+vec3(1.5,1.38,1.2)*d*licht*.72+vec3(.2,.2,.23)*dd)+F*sp*d*licht*.7+(F+ran*.12)*spiegel*(1.-R0)*(.35+.75*mt)*bodem;
  c*=.62; c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14); c=mix(vec3(dot(c,vec3(.3,.59,.11))),c,.86);
  uit=vec4(pow(clamp(c,0.,1.),vec3(1./2.2)),dekking);
}`;
const FSs = `#version 300 es
precision mediump float; out vec4 u; void main(){u=vec4(1.);}`;

const FSl = `#version 300 es
precision highp float; uniform vec4 lijn; out vec4 u; void main(){u=lijn;}`;

export async function start(doek, opties = {}) {
  const gl = doek.getContext('webgl2', { antialias: true, alpha: false });
  if (!gl) throw new Error('geen WebGL2');
  const maakProg = (v, f) => { const p = gl.createProgram(); for (const [t, b] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const s = gl.createShader(t); gl.shaderSource(s, b); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s)); gl.attachShader(p, s) } gl.linkProgram(p); const u = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const n = gl.getActiveUniform(p, i).name; u[n] = gl.getUniformLocation(p, n) } return { p, u } };
  const verf = maakProg(VS, FS), diep = maakProg(VS, FSs), trek = maakProg(VS, FSl);

  // ---------- model inlezen (GLB met gedeelde vormen)
  const buf = await haal(opties.model || 'site/fontein.glb', opties.voortgang);
  const dv = new DataView(buf), jl = dv.getUint32(12, true), g = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 20, jl))), nul = 28 + jl;
  const bufs = g.bufferViews.map(v => { const b = gl.createBuffer(); gl.bindVertexArray(null); gl.bindBuffer(v.target, b); gl.bufferData(v.target, new Uint8Array(buf, nul + v.byteOffset, v.byteLength), gl.STATIC_DRAW); return b });
  const vorm = g.meshes.map(m => {
    const p = m.primitives[0], vao = gl.createVertexArray(); gl.bindVertexArray(vao);
    [p.attributes.POSITION, p.attributes.NORMAL].forEach((a, i) => { const A = g.accessors[a], V = g.bufferViews[A.bufferView]; gl.bindBuffer(gl.ARRAY_BUFFER, bufs[A.bufferView]); gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 3, A.componentType, true, V.byteStride || 0, 0) });
    const I = g.accessors[p.indices]; gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, bufs[I.bufferView]);
    const doos = [g.accessors[p.attributes.POSITION].min, g.accessors[p.attributes.POSITION].max].map(q => q.map(v => v / 32767));
    const s = g.materials[p.material], r = s.pbrMetallicRoughness;
    const A = g.accessors[p.attributes.POSITION], V = g.bufferViews[A.bufferView], Vi = g.bufferViews[I.bufferView], T = I.componentType === 5123 ? Uint16Array : Uint32Array;
    const lees = () => [new Int16Array(buf.slice(nul + V.byteOffset, nul + V.byteOffset + V.byteLength)), new T(buf.slice(nul + Vi.byteOffset, nul + Vi.byteOffset + Vi.byteLength))];
    return { vao, lees, doos, n: I.count, t: I.componentType, kleur: r.baseColorFactor.slice(0, 3), dekking: r.baseColorFactor[3], metaal: r.metallicFactor, ruw: r.roughnessFactor, soort: 0 };
  });
  const top = new Float32Array(g.nodes[0].matrix);
  const dingen = g.nodes.slice(1).map(k => ({ ...vorm[k.mesh], V: vorm[k.mesh], M: maal(top, k.matrix), naam: k.name, deel: deel(k.name), plek: k.matrix.slice(12, 15) }));
  const maat = top[0]; for (const d of dingen) { const [x, y, z] = schuif(d.naam, d.plek); d.M0 = d.M.slice(); d.weg = [x * maat, z * maat, -y * maat] }

  // ---------- de zaal
  const zaal = [], een = new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]);
  const lin = h => [1, 3, 5].map(i => (parseInt(h.slice(i, i + 2), 16) / 255) ** 2.2);
  function vlak(tris, kleur, soort = 3, ruw = .85, extra = {}) {
    const P = new Float32Array(tris.flat(2)), N = new Float32Array(P.length);
    if (extra.N) N.set(extra.N.flat(2)); else for (let i = 0; i < P.length; i += 9) { const a = [...P.slice(i, i + 3)], b = [...P.slice(i + 3, i + 6)], c = [...P.slice(i + 6, i + 9)], n = norm(kruis(vmin(b, a), vmin(c, a))); for (let j = 0; j < 9; j++) N[i + j] = n[j % 3] }
    const vao = gl.createVertexArray(); gl.bindVertexArray(vao);
    [P, N].forEach((d, i) => { gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, d, gl.STATIC_DRAW); gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 3, gl.FLOAT, false, 0, 0) });
    const o = { vao, n: P.length / 3, t: 0, kleur: lin(kleur), dekking: 1, metaal: 0, ruw, soort, M: een, ...extra }; zaal.push(o); return o;
  }
  const vier = (a, b, c, d) => [[a, b, c], [a, c, d]], K = KAMER;
  vlak(vier([K.x0, 0, K.z1], [K.x1, 0, K.z1], [K.x1, 0, K.z0], [K.x0, 0, K.z0]), '#cfc3aa', 1, .8);
  const wand = '#a58d70', wit = '#e6dcc8';
  const muren = [[[K.x1, K.z0], [K.x1, K.z1]], [[K.x0, K.z1], [K.x0, K.z0]], [[K.x0, K.z0], [K.x1, K.z0]], [[K.x1, K.z1], [K.x0, K.z1]]];
  // doorsnede van plint, fries, kroonlijst en gewelf: [afstand tot de muur, hoogte]
  const lijst = [[[.13, 0], [.13, .56], [.1, .6], [.07, .64], [.07, .71], [0, .71]], [[0, 5.45], [.06, 5.45], [.06, 5.54], [.03, 5.57], [.03, 5.97], [.07, 5.97], [.09, 6.03], [.13, 6.07], [.14, 6.13], [.19, 6.16], [.19, 6.2], [0, 6.2]],
    Array.from({ length: 10 }, (_, i) => { const a = i / 9 * Math.PI / 2; return [.85 * (1 - Math.cos(a)), 6.2 + 1.49 * Math.sin(a)] }),
    // zware sierlijst waar het gewelf eindigt; op de foto zit hier een band met bladwerk
    [[.85, 7.69], [.8, 7.72], [.8, 7.78], [.9, 7.86], [.9, 7.92], [.84, 7.95], [.84, 8.04], [.95, 8.12], [.95, 8.4], [1.02, 8.44], [1.02, 8.52], [1.1, 8.58], [1.1, 8.7]]];
  for (const [a, b] of muren) {
    const r = norm([b[0] - a[0], 0, b[1] - a[1]]), n = [r[2], 0, -r[0]], naarBinnen = punt(n, [(K.x0 + K.x1) / 2 - a[0], 0, (K.z0 + K.z1) / 2 - a[1]]) > 0 ? n : n.map(v => -v);
    const eerste = zaal.length; // stukken van deze muur; ze vallen weg als de kijker er bij het draaien achter staat
    const q = (e, [u, y]) => [e[0] + naarBinnen[0] * u, y, e[1] + naarBinnen[2] * u];
    vlak(vier(q(a, [0, 0]), q(b, [0, 0]), q(b, [0, 6.2]), q(a, [0, 6.2])), wand, Math.abs(r[2]) > .5 ? 2 : 3);
    const t = []; for (const l of lijst) for (let i = 1; i < l.length; i++) t.push(...vier(q(a, l[i - 1]), q(b, l[i - 1]), q(b, l[i]), q(a, l[i])));
    vlak(t, wit);
    // velden in de fries
    const len = Math.hypot(b[0] - a[0], b[1] - a[1]), v = [], m = Math.round(len / 1.67), st = len / m;
    for (let i = 0; i < m; i++) { const e = s => [a[0] + r[0] * s, a[1] + r[2] * s], s0 = i * st + .16, s1 = (i + 1) * st - .16; v.push(...vier(q(e(s0), [.034, 5.66]), q(e(s1), [.034, 5.66]), q(e(s1), [.034, 5.88]), q(e(s0), [.034, 5.88]))) }
    vlak(v, '#c9bb9d');
    for (const d of zaal.slice(eerste)) d.verberg = o => naarBinnen[0] * (o[0] - a[0]) + naarBinnen[2] * (o[2] - a[1]) < 1.1;
  }
  vlak(vier([K.x0, K.h, K.z0], [K.x1, K.h, K.z0], [K.x1, K.h, K.z1], [K.x0, K.h, K.z1]), '#efe7d6', 3, .85, { verberg: o => o[1] > K.h - 1.2 });
  // pilaster waar het gordijn aan de muur komt
  { const x = K.x1 - .15, z0 = DOEK - .16, z1 = DOEK + .2; vlak([...vier([x, 0, z0], [x, 0, z1], [x, 5.97, z1], [x, 5.97, z0]), ...vier([x, 0, z1], [K.x1, 0, z1], [K.x1, 5.97, z1], [x, 5.97, z1])], wit, 3, .85, { verberg: o => o[0] > K.x1 - 1.1 }) }
  // gordijn in plooien
  const gordijn = open => {
    const t = [], N = [], van = open ? K.x0 + 2.3 : K.x1 - .18, tot = K.x0 + .1, n = open ? 90 : 420, amp = open ? .16 : .085;
    const f = i => { const u = i / n, x = van + (tot - van) * u, k = i * (open ? 1.25 : .52); return [x, DOEK - .25 + amp * (Math.sin(k) + .45 * Math.sin(k * 1.73 + 1))] };
    for (let i = 0; i < n; i++) {
      const a = f(i), b = f(i + 1), na = norm([-(f(i + 1)[1] - f(i - 1)[1]), 0, f(i + 1)[0] - f(i - 1)[0]]), nb = norm([-(f(i + 2)[1] - f(i)[1]), 0, f(i + 2)[0] - f(i)[0]]), y = x => x > 2.87 ? 7.5 - (x - 2.87) * 1.17 : 7.7, ya = y(a[0]), yb = y(b[0]);
      t.push([[a[0], .02, a[1]], [b[0], .02, b[1]], [b[0], yb, b[1]]], [[a[0], .02, a[1]], [b[0], yb, b[1]], [a[0], ya, a[1]]]); N.push([na, nb, nb], [na, nb, na]);
    }
    return vlak(t, '#5b2a23', 3, 1, { N });
  };
  const doeken = [gordijn(false), gordijn(true)]; let open = false; doeken[1].uit = true;

  // ---------- schaduw: één keer tekenen; in het fotobeeld zonder de vrouw
  const zon = norm([-.52, .78, .62]), L = maal(vlakbeeld(5.2, 1, 24), kijk(zon.map((v, i) => v * 12 + [0, 1.6, 0][i]), [0, 1.6, 0]));
  const MAAT = Math.min(4096, gl.getParameter(gl.MAX_TEXTURE_SIZE)), st = gl.createTexture(), fb = gl.createFramebuffer();
  gl.bindTexture(gl.TEXTURE_2D, st); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.DEPTH_COMPONENT24, MAAT, MAAT);
  for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
  gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, st, 0); gl.drawBuffers([gl.NONE]);
  let los = null; const inBeeld = d => !los || d.deel === los.groep; // los: het onderdeel dat apart in beeld staat
  const teken = d => { gl.bindVertexArray(d.vao); d.t ? gl.drawElements(gl.TRIANGLES, d.n, d.t, 0) : gl.drawArrays(gl.TRIANGLES, 0, d.n) };
  const dm = dingen.find(d => /dame/.test(d.naam));
  function schaduw(zonderDame) {
    gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.enable(gl.DEPTH_TEST); gl.disable(gl.CULL_FACE); gl.useProgram(diep.p); gl.uniformMatrix4fv(diep.u.PV, false, L); gl.viewport(0, 0, MAAT, MAAT); gl.clear(gl.DEPTH_BUFFER_BIT);
    for (const d of dingen) { if ((zonderDame && d === dm) || !inBeeld(d)) continue; gl.uniformMatrix4fv(diep.u.M, false, d.M); teken(d) }
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  }
  schaduw(false);

  // ---------- camera
  const s = { wijze: 'draaien', a: -.42, b: .16, r: 10.6, doel: [.1, 2.2, 0] }, BEGIN = { a: s.a, b: s.b, r: s.r, doel: [...s.doel] };
  let vuil = true, laatst = 0;
  // weergave: dekkend, transparant of skelet; uiteen loopt van 0 (dicht) tot 1 (uit elkaar)
  const zicht = { stijl: 'dekkend', uiteen: 0, doel: 0 }, kaal = () => los || zicht.stijl !== 'dekkend' || zicht.uiteen > 0 || zicht.doel > 0;
  function schuifNaar(v) {
    const f = v * v * (3 - 2 * v), oud = zicht.uiteen, fo = oud * oud * (3 - 2 * oud); zicht.uiteen = v;
    for (const d of dingen) for (let i = 0; i < 3; i++) d.M[12 + i] = d.M0[12 + i] + d.weg[i] * f;
    s.r *= (1 + 1.05 * f) / (1 + 1.05 * fo); s.doel[1] += 2.5 * (f - fo); vuil = true;
  }
  let lijnenKlaar = false;
  async function maakLijnen() {
    let t = performance.now();
    for (const v of vorm) {
      if (v.lijnen) continue; const [p, f] = v.lees(), q = randen(p, f), vao = gl.createVertexArray();
      gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, q, gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.SHORT, true, 8, 0); gl.bindVertexArray(null);
      v.lijnen = { vao, n: q.length / 4 }; if (performance.now() - t > 40) { await new Promise(r => setTimeout(r)); t = performance.now() }
    }
    lijnenKlaar = true; vuil = true;
  }
  function fotobeeld() {
    const { o, r, u, f, k, cx, cy, raam: [l, b, x1, y1] } = FOTO, n = .08, v = 60;
    // De hele foto blijft in beeld; op een ander formaat scherm komt er zaal bij, zodat niets wordt uitgerekt
    const vorm = doek.width / doek.height, W = Math.max(x1 - l, (y1 - b) * vorm), H = W / vorm, x0 = (l + x1 - W) / 2, y0 = (b + y1 - H) / 2;
    return maal(new Float32Array([2 * k / W, 0, 0, 0, 0, 2 * k / H, 0, 0, 1 - 2 * (cx - x0) / W, 2 * (cy - y0) / H - 1, (v + n) / (n - v), -1, 0, 0, 2 * v * n / (n - v), 0]),
      new Float32Array([r[0], u[0], -f[0], 0, r[1], u[1], -f[1], 0, r[2], u[2], -f[2], 0, -punt(r, o), -punt(u, o), punt(f, o), 1]));
  }
  function camera() {
    if (s.wijze === 'foto') return [FOTO.o, [0, 0, 0]];
    const c = Math.cos(s.b), o = [s.doel[0] + s.r * Math.sin(s.a) * c, s.doel[1] + s.r * Math.sin(s.b), s.doel[2] + s.r * Math.cos(s.a) * c]; return [o, s.doel];
  }
  function beeld(nu) {
    requestAnimationFrame(beeld);
    const dt = Math.min(.05, (nu - laatst) / 1000 || 0); laatst = nu;
    if (zicht.uiteen !== zicht.doel) {
      const stap = matchMedia('(prefers-reduced-motion:reduce)').matches ? 1 : dt / 1.3, v = zicht.doel > zicht.uiteen ? Math.min(1, zicht.uiteen + stap) : Math.max(0, zicht.uiteen - stap);
      schuifNaar(v); if (v === zicht.doel) schaduw(false);
    }
    const r = Math.min(devicePixelRatio || 1, 2), b = Math.round(doek.clientWidth * r), ho = Math.round(doek.clientHeight * r);
    if (doek.width !== b || doek.height !== ho) { doek.width = b; doek.height = ho; vuil = true }
    if (!vuil || !b || !ho) return; vuil = false; nuTekenen();
  }
  function camerabeeld() {
    const b = doek.width, ho = doek.height, [o, d] = camera(), v = b / ho, basis = .62;
    const hoek = v < 1 ? 2 * Math.atan(Math.tan(basis / 2) / Math.max(v, .55)) : basis, PV = s.wijze === 'foto' ? fotobeeld() : maal(lens(hoek, v, los ? .01 : .08, 60), kijk(o, d)); return [PV, o];
  }
  function nuTekenen() {
    const b = doek.width, ho = doek.height, [PV, o] = camerabeeld();
    gl.viewport(0, 0, b, ho); if (s.wijze === 'draaien') gl.clearColor(.93, .915, .88, 1); else gl.clearColor(.12, .09, .08, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.useProgram(verf.p);
    const u = verf.u; gl.uniformMatrix4fv(u.PV, false, PV); gl.uniformMatrix4fv(u.L, false, L); gl.uniform3fv(u.oog, o); gl.uniform3fv(u.zon, zon); gl.bindTexture(gl.TEXTURE_2D, st); gl.uniform1i(u.schaduw, 0);
    // Bij het draaien valt een muur of doek tussen kijker en fontein weg
    const weg = s.wijze === 'draaien';
    gl.enable(gl.CULL_FACE); gl.cullFace(gl.BACK);
    const laag = (l, dubbel, dun = 1) => { for (const d of l) { if (d.uit || (d.deel && !inBeeld(d)) || (s.wijze === 'foto' && d === dm) || (weg && d.verberg && d.verberg(o))) continue; if (dubbel) gl.disable(gl.CULL_FACE); else gl.enable(gl.CULL_FACE); gl.uniformMatrix4fv(u.M, false, d.M); gl.uniform3fv(u.kleur, d.kleur); gl.uniform1f(u.metaal, d.metaal); gl.uniform1f(u.ruw, d.ruw); gl.uniform1f(u.dekking, d.dekking * dun); gl.uniform1f(u.soort, d.soort); teken(d) } };
    if (zicht.stijl !== 'dekkend') return doorzichtig(PV, laag);
    if (!kaal()) laag(zaal, true);
    laag(dingen.filter(d => d.dekking === 1));
    gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); laag(dingen.filter(d => d.dekking < 1)); gl.disable(gl.BLEND);
  }
  function doorzichtig(PV, laag) {
    const skelet = zicht.stijl === 'skelet';
    gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false);
    laag(dingen, false, skelet ? .035 : .2);
    if (lijnenKlaar) {
      gl.useProgram(trek.p); gl.uniformMatrix4fv(trek.u.PV, false, PV);
      for (const d of dingen) { const l = d.V.lijnen; if (!l.n || !inBeeld(d)) continue; gl.uniformMatrix4fv(trek.u.M, false, d.M); const k = d.kleur.map(v => Math.pow(v, 1 / 2.2) * .5); gl.uniform4f(trek.u.lijn, ...k, (skelet ? .5 : .16) * Math.min(1, 6000 / l.n + .25) * (/^nop/.test(d.naam) ? .25 : 1)); gl.bindVertexArray(l.vao); gl.drawArrays(gl.LINES, 0, l.n) }
    }
    gl.depthMask(true); gl.disable(gl.BLEND);
  }
  for (const d of doeken) d.verberg = o => o[2] < DOEK;

  // ---------- slepen, scrollen, knijpen en toetsen
  const groepen = [...new Set(dingen.map(d => d.deel))];
  // Welk onderdeel staat er op deze plek? Teken elk onderdeel in een eigen kleur en lees de kleur rond het punt terug.
  let pb = null;
  function nummers(px, py, W, H) {
    const b = doek.width, h = doek.height;
    if (!pb || pb.b !== b || pb.h !== h) {
      if (pb) { gl.deleteFramebuffer(pb.f); pb.l.forEach(l => gl.deleteRenderbuffer(l)) }
      pb = { b, h, f: gl.createFramebuffer(), l: [gl.createRenderbuffer(), gl.createRenderbuffer()] }; gl.bindFramebuffer(gl.FRAMEBUFFER, pb.f);
      [[gl.RGBA8, gl.COLOR_ATTACHMENT0], [gl.DEPTH_COMPONENT24, gl.DEPTH_ATTACHMENT]].forEach(([f, a], i) => { gl.bindRenderbuffer(gl.RENDERBUFFER, pb.l[i]); gl.renderbufferStorage(gl.RENDERBUFFER, f, b, h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, a, gl.RENDERBUFFER, pb.l[i]) });
    }
    gl.bindFramebuffer(gl.FRAMEBUFFER, pb.f); gl.viewport(0, 0, b, h); gl.enable(gl.SCISSOR_TEST); gl.scissor(px, py, W, H); gl.disable(gl.BLEND); gl.enable(gl.DEPTH_TEST); gl.enable(gl.CULL_FACE); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.useProgram(trek.p); gl.uniformMatrix4fv(trek.u.PV, false, camerabeeld()[0]);
    for (const d of dingen) { if (s.wijze === 'foto' && d === dm) continue; gl.uniformMatrix4fv(trek.u.M, false, d.M); gl.uniform4f(trek.u.lijn, (groepen.indexOf(d.deel) + 1) / 255, 0, 0, 1); teken(d) }
    const uit = new Uint8Array(W * H * 4); gl.readPixels(px, py, W, H, gl.RGBA, gl.UNSIGNED_BYTE, uit); gl.disable(gl.SCISSOR_TEST); gl.bindFramebuffer(gl.FRAMEBUFFER, null); return uit;
  }
  // Voor scripts/website/maak_bronuitsneden.py: het zichtbare vlak van elk onderdeel, als [x0, y0, x1, y1, aantal beeldpunten]
  function omvang() {
    const b = doek.width, h = doek.height, u = nummers(0, 0, b, h), r = {};
    for (let y = 0; y < h; y++) for (let x = 0; x < b; x++) { const n = u[(y * b + x) * 4]; if (!n) continue; const g = groepen[n - 1], q = r[g] ||= [b, h, 0, 0, 0], Y = h - 1 - y; q[0] = Math.min(q[0], x); q[1] = Math.min(q[1], Y); q[2] = Math.max(q[2], x); q[3] = Math.max(q[3], Y); q[4]++ }
    return { b, h, groepen, r };
  }
  function prik(x, y) {
    const q = doek.width / doek.clientWidth, R = Math.round(7 * q), W = 2 * R + 1, uit = nummers(Math.round(x * q) - R, doek.height - Math.round(y * q) - R, W, W);
    let best = null, af = 1e9; for (let i = 0; i < W * W; i++) if (uit[i * 4]) { const a = Math.hypot(i % W - R, Math.floor(i / W) - R); if (a < af && a <= R) { af = a; best = groepen[uit[i * 4] - 1] } }
    return best;
  }
  function toonLos(groep) {
    if (!groep) { if (!los) return; Object.assign(s, los.terug); los = null; schaduw(false); vuil = true; opties.gekozen?.(null); return }
    const terug = los ? los.terug : { a: s.a, b: s.b, r: s.r, doel: [...s.doel] }, lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; los = { groep, terug };
    for (const d of dingen) if (d.deel === groep) for (let h = 0; h < 8; h++) { const p = [0, 1, 2].map(i => d.V.doos[h >> i & 1][i]); for (let i = 0; i < 3; i++) { const v = d.M[i] * p[0] + d.M[4 + i] * p[1] + d.M[8 + i] * p[2] + d.M[12 + i]; lo[i] = Math.min(lo[i], v); hi[i] = Math.max(hi[i], v) } }
    s.doel = lo.map((v, i) => (v + hi[i]) / 2); los.maat = Math.hypot(...hi.map((v, i) => v - lo[i])); s.r = los.maat * 1.6; s.b = .22;
    // begin aan de buitenkant van het onderdeel
    const zijde = groep.match(/_([vlra])\d$/)?.[1]; s.a = zijde ? { v: -.35, l: -1.2, r: 1.2, a: 2.8 }[zijde] : /^wapen_|^drakenkop|^leeuwenkop|^ridder_/.test(groep) ? buiten(groep) : -.42;
    const u = uitleg(groep);
    if (u.opFoto) { // zelfde kijkrichting als op de foto, zodat model en bron te vergelijken zijn
      const v = FOTO.o.map((q, i) => q - s.doel[i]), w = dingen.filter(d => d.deel === groep)[0], t = zicht.uiteen ** 2 * (3 - 2 * zicht.uiteen); for (let i = 0; i < 3; i++) v[i] += w.weg[i] * t;
      s.a = Math.atan2(v[0], v[2]); s.b = Math.atan2(v[1], Math.hypot(v[0], v[2]));
    }
    schaduw(false); vuil = true; const rj = volgorde(), nr = rj.findIndex(q => uitleg(q).titel === u.titel); opties.gekozen?.({ ...u, vorige: nr > 0, volgende: nr < rj.length - 1 });
  }
  function buiten(groep) { // richting vanaf de zuil naar buiten, in de dichte stand
    const d = dingen.filter(q => q.deel === groep), as = dingen.find(q => /^schacht/.test(q.naam)), m = [0, 2].map(i => d.reduce((t, q) => t + q.M0[12 + i], 0) / d.length - as.M0[12 + i]); return Math.atan2(m[0], m[1]) + .3;
  }
  let rij = null; const volgorde = () => {
    if (rij) return rij; const h = g => Math.max(...dingen.filter(d => d.deel === g).map(d => d.M0[13] + Math.max(0, d.V.doos[1][2]) * d.M0[9])), gezien = new Set();
    return rij = groepen.map(g => [g, h(g)]).sort((a, b) => b[1] - a[1]).filter(([g]) => { const t = uitleg(g).titel; return !gezien.has(t) && gezien.add(t) }).map(q => q[0]);
  };
  // Het beeld verschuiven: het punt waar de kijker omheen draait gaat mee met de vinger of muis.
  function pan(dx, dy) {
    const [o, d] = camera(), z = norm(vmin(o, d)), x = norm(kruis([0, 1, 0], z)), y = kruis(z, x), v = doek.clientWidth / doek.clientHeight, t = Math.tan(.31) / (v < 1 ? Math.max(v, .55) : 1), m = 2 * s.r * t / doek.clientHeight;
    for (let i = 0; i < 3; i++) s.doel[i] += (-dx * x[i] + dy * y[i]) * m;
    const g = los ? null : [[-4, 4], [-.3, 5.6 + 5 * zicht.uiteen], [-4, 4]]; if (g) g.forEach(([a, b], i) => s.doel[i] = klem(s.doel[i], a, b));
  }
  const vingers = new Map(); let knijp = 0, midden = null, schuift = false, tik = null;
  doek.addEventListener('contextmenu', e => e.preventDefault());
  doek.addEventListener('pointerdown', e => { schuift = s.schuiven || e.button === 2 || e.button === 1 || e.shiftKey; midden = null; if (e.button === 1) e.preventDefault(); tik = vingers.size || e.button ? null : [e.clientX, e.clientY, performance.now()]; vingers.set(e.pointerId, [e.clientX, e.clientY]); try { doek.setPointerCapture(e.pointerId) } catch { } knijp = 0 });
  const laat = e => { vingers.delete(e.pointerId); knijp = 0 }; doek.addEventListener('pointerup', e => {
    if (tik && s.wijze === 'draaien' && !los && zicht.uiteen === zicht.doel && Math.hypot(e.clientX - tik[0], e.clientY - tik[1]) < 7 && performance.now() - tik[2] < 600) { const k = doek.getBoundingClientRect(), g = prik(e.clientX - k.left, e.clientY - k.top); if (g) toonLos(g) }
    tik = null; laat(e);
  }); doek.addEventListener('pointercancel', laat);
  const begrens = () => { if (los) { s.r = klem(s.r, los.maat * .7, los.maat * 4); s.b = klem(s.b, -1.45, 1.45); return } s.r = klem(s.r, 1.6, kaal() ? 26 : 13); s.b = klem(s.b, -.12, 1.25) };
  doek.addEventListener('pointermove', e => {
    const q = vingers.get(e.pointerId); if (!q) return; const dx = e.clientX - q[0], dy = e.clientY - q[1]; vingers.set(e.pointerId, [e.clientX, e.clientY]);
    if (vingers.size === 2) { const [a, b] = [...vingers.values()], l = Math.hypot(a[0] - b[0], a[1] - b[1]), q = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; if (knijp && s.wijze === 'draaien') { s.r *= knijp / l; if (midden) pan(q[0] - midden[0], q[1] - midden[1]) } knijp = l; midden = q }
    else if (s.wijze === 'draaien') {
      if (schuift) pan(dx, dy); else { s.a -= dx * .006; s.b += dy * .005 }
    }
    begrens(); vuil = true;
  });
  doek.addEventListener('wheel', e => { if (s.wijze !== 'draaien' || !(e.ctrlKey || document.activeElement === doek)) return; e.preventDefault(); s.r *= Math.exp(e.deltaY * .001); begrens(); vuil = true }, { passive: false });
  doek.addEventListener('keydown', e => {
    const k = e.key.toLowerCase(); if (k === 'escape' && los) return toonLos(null); if (k === 'enter' && s.wijze === 'draaien' && !los) return toonLos(volgorde()[0]); if (e.ctrlKey || e.metaKey || e.altKey) return;
    if (s.wijze !== 'draaien') return; const P = { arrowleft: [40, 0], arrowright: [-40, 0], arrowup: [0, 40], arrowdown: [0, -40] }[k];
    if (P && (e.shiftKey || s.schuiven)) { pan(...P); vuil = true; e.preventDefault() }
    else { const m = { arrowleft: [-.1, 0, 1], arrowright: [.1, 0, 1], arrowup: [0, .07, 1], arrowdown: [0, -.07, 1], '+': [0, 0, .9], '=': [0, 0, .9], '-': [0, 0, 1.1] }[k]; if (m) { s.a += m[0]; s.b += m[1]; s.r *= m[2]; begrens(); vuil = true; e.preventDefault() } }
  });
  requestAnimationFrame(beeld);

  return {
    wijze(w) { toonLos(null); if (w !== 'draaien') { zicht.stijl = 'dekkend'; if (zicht.uiteen) { zicht.doel = 0; schuifNaar(0); schaduw(false) } zicht.doel = 0 } if ((w === 'foto') !== (s.wijze === 'foto')) schaduw(w === 'foto'); s.wijze = w; vuil = true },
    gordijn(v) { open = v; doeken[0].uit = v; doeken[1].uit = !v; vuil = true },
    async stijl(v) { zicht.stijl = v; vuil = true; if (v !== 'dekkend' && !lijnenKlaar) await maakLijnen() },
    uiteen(v) { toonLos(null); zicht.doel = v ? 1 : 0; vuil = true }, zicht,
    kies: toonLos, get los() { return los?.groep }, prik,
    // volgende of vorige soort onderdeel, van boven naar beneden
    stap(n) { const l = volgorde(), t = los && uitleg(los.groep).titel, g = l[l.findIndex(q => uitleg(q).titel === t) + n]; if (g) toonLos(g) },
    schuiven(v) { s.schuiven = v }, begin() { toonLos(null); const f = zicht.uiteen ** 2 * (3 - 2 * zicht.uiteen); s.a = BEGIN.a; s.b = BEGIN.b; s.r = BEGIN.r * (1 + 1.05 * f); s.doel = [...BEGIN.doel]; s.doel[1] += 2.5 * f; vuil = true },
    omvang, zoom(f) { s.r *= f; begrens(); vuil = true },
    stand(o) { Object.assign(s, o); vuil = true }, nuTekenen, staat: s, delen: dingen.length, groepen,
  };
}
async function haal(url, voortgang) {
  const r = await fetch(url); if (!r.ok) throw new Error('model niet gevonden'); const n = +r.headers.get('content-length');
  if (!r.body || !n || !voortgang) return r.arrayBuffer();
  const l = r.body.getReader(), d = []; let k = 0; for (; ;) { const { done, value } = await l.read(); if (done) break; d.push(value); k += value.length; voortgang(Math.min(1, k / n)) }
  return new Blob(d).arrayBuffer();
}
