// Toont de fontein in de zaal en laat de bezoeker eromheen draaien.
// Zelfstandig WebGL2, zonder bibliotheken. Maten in meters, y omhoog, midden van de fontein in (0,0,0).
import { schuif, randen } from './delen.js';
import { deel, uitleg } from './uitleg.js';
const HOOG = 1.6, KAMER = { x0: -14.7, x1: 3.62, z0: -12.1, z1: 14, h: 8.7 }, DOEK = -2.02;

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
uniform sampler2D ruis; // vooraf gemaakte ruis: veel sneller dan uitrekenen per beeldpunt
float glad(vec2 p){ vec2 i=floor(p), f=p-i; f=f*f*(3.-2.*f); return texture(ruis,(i+f+.5)/256.).r; }
// ondiepe deukjes van enkele centimeters: kantel de normaal met de helling van een zachte ruis
float klop(vec3 p){ return glad(p.xy+p.z*.61)+glad(p.zy*.93+p.x*.57+7.); }
vec3 deuk(vec3 N, vec3 g, float diep){ vec2 e=vec2(.35,0.); float k=klop(g); vec3 d=vec3(klop(g+e.xyy)-k,klop(g+e.yxy)-k,klop(g+e.yyx)-k); return normalize(N-diep*(d-N*dot(d,N))); }
float gok(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
float punt; // breedte van een beeldpunt op dit vlak, in meters
float haar(float d, float dik){ float r=max(dik,punt); return (1.-smoothstep(r*.45,r,abs(d)))*min(1.,dik*1.6/r); }
// oude wandbespanning: lichte haarlijnen die per baan verspringen, zoals op de foto. Het verloop zelf is verzonnen.
float barst(vec2 q){
  q+=.05*vec2(glad(q*vec2(2.,5.))-.5,glad(q*vec2(5.,2.)+9.)-.5)+.012*vec2(glad(q*17.)-.5,glad(q*19.+3.)-.5);
  float k=floor(q.x/.56), a=(k+.5*gok(vec2(k,1.)))*.56, b;
  if(q.x<a){ b=a; k-=1.; a=(k+.5*gok(vec2(k,1.)))*.56; } else b=(k+1.+.5*gok(vec2(k+1.,1.)))*.56;
  float bij=q.x-a<b-q.x?0.:1., m=k+bij;
  float uit=haar(q.x-a,.0055)*step(bij,.5)+haar(q.x-b,.0055)*step(.5,bij); uit*=.2+.65*step(.42,gok(vec2(m,floor(q.y/.8+gok(vec2(m,5.))))));
  float n=floor(q.y/.52), v=(q.x-a)/(b-a), trap=(gok(vec2(k,n+40.))-.5)*.16*smoothstep(-.05,.05,v-.25-.5*gok(vec2(n,k)));
  float y=q.y-(n+.2+.6*gok(vec2(k,n+20.)))*.52-trap;
  if(abs(y)<.1) uit=max(uit,haar(y,.0075)*step(.2,gok(vec2(k+7.,n)))*(.3+.7*gok(vec2(n,k+3.)))*smoothstep(.12,.45,glad(q*vec2(3.,7.)+n)+.12));
  return uit;
}
void main(){
  vec3 N=normalize(wn), V=normalize(oog-w); if(dot(N,V)<0.) N=-N;
  vec3 b=kleur, pw=fwidth(w); punt=min(max(pw.x,max(pw.y,pw.z)),.5);
  if(soort>.5&&soort<1.5){ // houten vloer in de lengte van de zaal, grijs en vlekkerig van het lopen
    float baan=floor(w.x/.19), eind=w.z/3.6+gok(vec2(baan,2.)), plank=gok(vec2(baan,floor(eind)));
    float nerf=glad(vec2(w.x*30.+plank*40.,w.z*1.1))*.45+glad(vec2(w.x*85.,w.z*2.7+plank*9.))*.55;
    float vuil=glad(w.xz*.55)*.5+glad(w.xz*vec2(3.1,1.3)+4.)*.3+glad(w.xz*vec2(11.,5.))*.2;
    b*=.86+.16*(plank-.5)+.34*(nerf-.5)+.5*(vuil-.36); b=mix(b,vec3(dot(b,vec3(.33)))*vec3(1.04,1.,.92),.35*vuil);
    float veeg=glad(vec2(w.x*13.+3.*glad(w.xz*1.7),w.z*2.6))*glad(w.xz*vec2(1.6,.9)+31.); b*=1.-.2*smoothstep(.12,.62,veeg)+.1*(glad(w.xz*41.)-.5);
    b=mix(b,vec3(.47,.39,.28),.3*smoothstep(.45,.75,glad(w.xz*vec2(1.3,.6)+77.)));
    float naad=max(haar((fract(w.x/.19+.5)-.5)*.19,.006),haar((fract(eind+.5)-.5)*3.6,.004)*.6); b*=1.-naad*(.12+.42*glad(vec2(baan*3.7,w.z*1.3)));
  }
  if(soort>1.5&&soort<2.5){ vec2 q=vec2(abs(N.x)>.5?w.z:w.x+40.,w.y);
    b*=.84+.2*glad(q*vec2(.5,.35))+.12*glad(q*vec2(7.,.35))+.1*glad(q*2.3)+.05*glad(q*31.);
    b*=1.-.09*smoothstep(.15,.7,glad(q*vec2(1.7,.8)+17.)*glad(q*vec2(9.,6.)+2.*glad(q*3.)));
    b=mix(b,vec3(.62,.52,.37),.5*barst(q)); }
  if(soort>2.5){ vec3 q=w; float oud=glad(vec2(q.x+q.z,q.y)*1.3)*.6+glad(vec2(q.x-q.z,q.y)*6.)*.4; b*=mix(vec3(.84,.81,.75),vec3(1.03),smoothstep(.2,.7,oud)); }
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
      N=deuk(N,w*21.,.09);
    } else { // verguld zink: hetzelfde kloppen schemert door het goud, met bruine aanslag en doffere plekken
      float hol=1.-smoothstep(-.8,.35,N.y), sleet=smoothstep(.5,.85,wolk);
      b*=.72+.46*wolk; b=mix(b,b*vec3(.58,.47,.36),clamp(.5*hol+.55*(1.-smoothstep(.2,.5,wolk)),0.,.8)); b=mix(b,vec3(.5,.42,.27),.16*sleet);
      mt=.82; R0=clamp(.34+.5*(wolk-.5),.16,.62);
      N=deuk(N,w*19.,.17); N=deuk(N,w*60.,.06);
    }
  } else if(soort<.5){ // met de hand geschilderd: verf die niet overal even dik en even glanzend is
    vec3 k=pow(abs(normalize(wn)),vec3(4.)); k/=k.x+k.y+k.z; vec3 q=w*8.;
    float vlek=k.x*glad(q.zy)+k.y*glad(q.xz)+k.z*glad(q.xy), kwast=glad(vec2((w.x+w.z)*150.,w.y*11.))*(1.-k.y)+glad(vec2(w.x*150.,w.z*11.))*k.y;
    b*=.87+.17*vlek+.08*kwast; R0=clamp(R0+.22*(vlek-.5),.15,.95); N=deuk(N,w*20.,.11);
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
  } else if(goud){ // dezelfde ramen als bij het zink, met warmer licht van de vloer
    float h=atan(R.z,R.x), ramen=smoothstep(.1,.8,sin(h*3.+.9))*smoothstep(-.1,.25,R.y)*(1.-.4*smoothstep(.6,.95,R.y));
    spiegel=mix(vec3(.3,.25,.2),vec3(1.,.97,.9),smoothstep(-.15,.95,R.y))+vec3(1.7,1.65,1.5)*ramen+vec3(.62,.5,.36)*smoothstep(-.1,-.7,R.y);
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

// Krantenberichten, sterk vergroot op de muren. Een toevoeging, geen reconstructie van de zaal.
// Op datum. Rechts, voorbij de fontein, de berichten uit 1875; achter die van daarna; links de tekeningen en foto's; zo loopt de rij door.
// u loopt langs de muur van links naar rechts voor wie ervoor staat; muur: 0 rechts, 1 achter, 2 links.
const LIJST = .1;
function HANG(l, K) {
  const breed = 1.32, tussen = .32, g = l.filter(b => b.galerij), vorm = b => b.maat[0] / b.maat[1], deel = b => vorm(b) > 1.4 ? .74 : vorm(b) > 1 ? .88 : 1;
  const H = Math.min(2.9, (14.6 - .5 * (g.length - 1)) / g.reduce((t, b) => t + vorm(b) * deel(b), 0)); let v = 2.75, muur = 0;
  return l.map((b, n) => {
    if (b.galerij && muur < 2) { muur = 2; v = Math.max(.5, (K.z1 + 1.6 - g.reduce((t, b) => t + H * deel(b) * vorm(b), 0) - .5 * (g.length - 1)) / 2) }
    const h = b.galerij ? H * deel(b) : (vorm(b) > 3 ? 2.9 : breed) / vorm(b), w = h * vorm(b), y = b.galerij ? 2.7 : Math.max(2.3, 1.25 + h / 2);
    if (!muur && v + w > K.z1 - .4) { muur = 1; v = .45 }
    const u = v, m = muur, p = (a, q, d = .02) => m === 2 ? [K.x0 + d, q, K.z1 - u - a] : m ? [K.x1 - u - a, q, K.z1 - d] : [K.x1 - d, q, u + a]; v += w + (b.galerij ? .5 : tussen);
    const vak = (x0, y0, x1, y1, d) => [p(x0, y1, d), p(x1, y1, d), p(x1, y0, d), p(x0, y0, d)], kb = Math.min(w, 1.38);
    return { ...b, muur, w, h, u, y, p, midden: p(w / 2, y), hoeken: vak(0, y - h / 2, w, y + h / 2, .02), kaartje: vak((w - kb) / 2, y - h / 2 - .4, (w + kb) / 2, y - h / 2 - .4 + kb * .18, .02) };
  });
}
const VSa = `#version 300 es
layout(location=0) in vec3 p; layout(location=1) in vec2 t; uniform mat4 PV; out vec2 q; out vec3 w; void main(){ q=t; w=p; gl_Position=PV*vec4(p,1.); }`;
const FSa = `#version 300 es
precision highp float; in vec2 q; in vec3 w; uniform sampler2D blad; out vec4 u;
void main(){ vec2 r=min(q,1.-q)*vec2(4.,1.); float rand=smoothstep(0.,.05,min(r.x,r.y)); u=vec4(texture(blad,q).rgb*(.9+.06*rand),1.); }`;

export async function start(doek, opties = {}) {
  const gl = doek.getContext('webgl2', { antialias: true, alpha: false });
  if (!gl) throw new Error('geen WebGL2');
  const maakProg = (v, f) => { const p = gl.createProgram(); for (const [t, b] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const s = gl.createShader(t); gl.shaderSource(s, b); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s)); gl.attachShader(p, s) } gl.linkProgram(p); const u = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const n = gl.getActiveUniform(p, i).name; u[n] = gl.getUniformLocation(p, n) } return { p, u } };
  const verf = maakProg(VS, FS), diep = maakProg(VS, FSs), trek = maakProg(VS, FSl);

  { // vaste ruis, zodat het oppervlak elke keer hetzelfde is
    const d = new Uint8Array(65536); let z = 1876; for (let i = 0; i < 65536; i++) { z = Math.imul(z ^ z >>> 15, z | 1); z ^= z + Math.imul(z ^ z >>> 7, z | 61); z = (z + 0x6D2B79F5 + i) | 0; d[i] = (z ^ z >>> 14) & 255 }
    gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, gl.createTexture()); gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, 256, 256, 0, gl.RED, gl.UNSIGNED_BYTE, d);
    for (const f of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, f, gl.LINEAR); gl.activeTexture(gl.TEXTURE0);
  }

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
    return { vao, lees, doos, stap: V.byteStride || 6, n: I.count, t: I.componentType, kleur: r.baseColorFactor.slice(0, 3), dekking: r.baseColorFactor[3], metaal: r.metallicFactor, ruw: r.roughnessFactor, soort: 0 };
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
  vlak(vier([K.x0, 0, K.z1], [K.x1, 0, K.z1], [K.x1, 0, K.z0], [K.x0, 0, K.z0]), '#a18a69', 1, .8);
  const wand = '#a58d70', wit = '#e6dcc8';
  const muren = [[[K.x1, K.z0], [K.x1, K.z1]], [[K.x0, K.z1], [K.x0, K.z0]], [[K.x0, K.z0], [K.x1, K.z0]], [[K.x1, K.z1], [K.x0, K.z1]]];
  // doorsnede van plint, fries, kroonlijst en gewelf: [afstand tot de muur, hoogte]
  const lijst = [[[.17, 0], [.17, .1], [.155, .115], [.155, .13], [.12, .135], [.12, .545], [.135, .55], [.14, .575], [.125, .585], [.125, .6], [.155, .625], [.17, .65], [.17, .685], [.15, .71], [0, .71]], [[0, 5.45], [.06, 5.45], [.06, 5.54], [.03, 5.57], [.03, 5.97], [.07, 5.97], [.09, 6.03], [.1, 6.035], [.1, 6.05], [.13, 6.07], [.14, 6.1], [.115, 6.105], [.115, 6.125], [.16, 6.14], [.19, 6.16], [.19, 6.2], [0, 6.2]],
    Array.from({ length: 10 }, (_, i) => { const a = i / 9 * Math.PI / 2; return [.85 * (1 - Math.cos(a)), 6.2 + 1.49 * Math.sin(a)] }),
    // zware sierlijst waar het gewelf eindigt; op de foto zit hier een band met bladwerk
    [[.85, 7.69], [.8, 7.72], [.8, 7.78], [.9, 7.86], [.9, 7.92], [.84, 7.95], [.84, 8.04], [.95, 8.12], [.95, 8.4], [1.02, 8.44], [1.02, 8.52], [1.1, 8.58], [1.1, 8.7]]];
  // Boven de sierlijst: een schuin veld met panelen en een tweede lijst, daarop het tongewelf. Maten teruggerekend uit de foto.
  lijst.push([[1.1, 8.7], [1.12, 8.76], [1.24, 8.76], [1.26, 8.82]], [[1.26, 8.82], [1.5, 9.26]], [[1.5, 9.26], [1.5, 9.31], [1.55, 9.32], [1.6, 9.37], [1.61, 9.43], [1.68, 9.45]]);
  for (const [a, b] of muren) {
    const r = norm([b[0] - a[0], 0, b[1] - a[1]]), n = [r[2], 0, -r[0]], naarBinnen = punt(n, [(K.x0 + K.x1) / 2 - a[0], 0, (K.z0 + K.z1) / 2 - a[1]]) > 0 ? n : n.map(v => -v);
    const eerste = zaal.length; // stukken van deze muur; ze vallen weg als de kijker er bij het draaien achter staat
    const q = (e, [u, y]) => [e[0] + naarBinnen[0] * u, y, e[1] + naarBinnen[2] * u];
    vlak(vier(q(a, [0, 0]), q(b, [0, 0]), q(b, [0, 6.2]), q(a, [0, 6.2])), wand, 2);
    const t = []; for (const l of lijst) for (let i = 1; i < l.length; i++) t.push(...vier(q(a, l[i - 1]), q(b, l[i - 1]), q(b, l[i]), q(a, l[i])));
    vlak(t, wit);
    // velden in de fries
    const len = Math.hypot(b[0] - a[0], b[1] - a[1]), v = [], st = 1.78, e = s => [a[0] + r[0] * s, a[1] + r[2] * s];
    // De stijlen staan om de 1,78 m. Rechts ligt een ervan vast: op de foto staat hij ter hoogte van z = 0,63.
    const eerst = b[1] > a[1] ? (.63 - a[1]) % st : (len % st) / 2, stijlen = []; for (let s = eerst; s < len; s += st) stijlen.push(s);
    const grens = [0, ...stijlen, len], schot = [], bies = [], naad = [], haak = [];
    for (let i = 1; i < grens.length; i++) {
      const s0 = grens[i - 1] + .06, s1 = grens[i] - .06; if (s1 - s0 < .2) continue;
      v.push(...vier(q(e(s0), [.034, 5.63]), q(e(s1), [.034, 5.63]), q(e(s1), [.034, 5.9]), q(e(s0), [.034, 5.9])));
      // paneel in de lambrisering met een dubbele bies; op de foto is een zo'n omlijsting te zien, de rest is herhaald
      const l0 = s0 + .06, l1 = s1 - .06, y0 = .19, y1 = .49, hk = (d, u) => [[l0 + d, y0 + d], [l1 - d, y0 + d], [l1 - d, y1 - d], [l0 + d, y1 - d]].map(([s, y]) => q(e(s), [u, y]));
      schot.push(...vier(...hk(.045, .1215)));
      for (const [d0, u0, d1, u1] of [[0, .12, .012, .14], [.012, .14, .03, .137], [.03, .137, .045, .121], [.075, .1215, .082, .129], [.082, .129, .09, .1215]]) { const A = hk(d0, u0), B = hk(d1, u1); for (let k = 0; k < 4; k++) bies.push(...vier(A[k], A[(k + 1) % 4], B[(k + 1) % 4], B[k])) }
    }
    for (const [y, u, h] of [[5.435, .008, .03], [6.053, .117, .012], [6.115, .13, .014], [.592, .127, .012], [.13, .157, .01]]) naad.push(...vier(q(a, [u, y - h / 2]), q(b, [u, y - h / 2]), q(b, [u, y + h / 2]), q(a, [u, y + h / 2]))); // schaduwnaden
    for (const s of stijlen) for (const [y, u] of [[5.5, .075], [6.12, .2]]) haak.push(...vier(q(e(s - .012), [u, y - .06]), q(e(s + .012), [u, y - .06]), q(e(s + .012), [u, y + .03]), q(e(s - .012), [u, y + .03])), ...vier(q(e(s - .012), [u, y - .06]), q(e(s + .03), [u + .02, y - .075]), q(e(s + .03), [u + .02, y - .05]), q(e(s - .012), [u, y - .04])));
    vlak(schot, '#d3c6ab'); vlak(bies, '#e9e0cd'); vlak(naad, '#6f5c44'); vlak(haak, '#3c2c1e', 3, .5);
    vlak(v, '#c9bb9d');
    // reliëf op de sierlijst: kralen, bladeren, een koordband en een tandlijst; daarboven panelen
    const R = [], pl = (l, d, y) => q([a[0] + r[0] * l, a[1] + r[2] * l], [d, y]), herhaal = (stap, f) => { const n = Math.floor(len / stap); for (let i = 0; i < n; i++) f((i + .5) * len / n) };
    const punt4 = (A, B, C, D, T) => R.push([A, B, T], [B, C, T], [C, D, T], [D, A, T]);
    herhaal(.1, l => punt4(pl(l - .035, .835, 7.7), pl(l, .87, 7.665), pl(l + .035, .835, 7.7), pl(l, .81, 7.735), pl(l, .875, 7.71)));
    herhaal(.19, l => { for (const k of [-.045, .045]) punt4(pl(l + k * 2.1, .865, 7.72), pl(l + k * .1, .87, 7.8), pl(l + k * .7, .865, 7.92), pl(l + k * 2, .865, 7.84), pl(l + k, .93, 7.83)) });
    herhaal(.15, l => { punt4(pl(l - .075, .92, 8.14), pl(l + .02, .92, 8.14), pl(l + .075, .96, 8.36), pl(l - .02, .96, 8.36), pl(l, 1, 8.24)) });
    herhaal(.15, l => { const x0 = l - .045, x1 = l + .045, o = [[1.13, 8.76], [1.13, 8.7], [1.21, 8.7], [1.21, 8.76]]; for (let i = 1; i < 4; i++) R.push(...vier(pl(x0, ...o[i - 1]), pl(x1, ...o[i - 1]), pl(x1, ...o[i]), pl(x0, ...o[i]))); for (const x of [x0, x1]) R.push(...vier(...o.map(q => pl(x, ...q)))) });
    vlak(R, '#ded2b8');
    const veld = [], rand = [], S = (t, uit) => [1.26 + .24 * t - .88 * uit, 8.82 + .44 * t + .48 * uit].map((v, i) => i ? v - .96 * uit : v + 1.76 * uit); // schuin vlak; uit: naar de zaal toe
    { const m2 = Math.round(len / 2.4), st2 = len / m2; for (let i = 0; i < m2; i++) { const a0 = i * st2 + .3, a1 = (i + 1) * st2 - .3; veld.push(...vier(pl(a0, ...S(.2, .012)), pl(a1, ...S(.2, .012)), pl(a1, ...S(.8, .012)), pl(a0, ...S(.8, .012))));
      for (const [x0, t0, x1, t1] of [[a0 - .04, .12, a1 + .04, .2], [a0 - .04, .8, a1 + .04, .88], [a0 - .04, .12, a0, .88], [a1, .12, a1 + .04, .88]]) rand.push(...vier(pl(x0, ...S(t0, .03)), pl(x1, ...S(t0, .03)), pl(x1, ...S(t1, .03)), pl(x0, ...S(t1, .03)))) } }
    vlak(veld, '#cdbf9f'); vlak(rand, wit);
    for (const d of zaal.slice(eerste)) d.verberg = o => naarBinnen[0] * (o[0] - a[0]) + naarBinnen[2] * (o[2] - a[1]) < 1.1;
  }
{ // tongewelf langs de zaal, met gordelbogen vol rozetten; de boog achter het gordijn staat op de foto, de andere twee zijn een herhaling
    const cx = (K.x0 + K.x1) / 2, cy = 7.8, R = Math.hypot(K.x1 - 1.68 - cx, 9.45 - cy), h0 = Math.asin((9.45 - cy) / R), za = K.z0 + 1.68, zb = K.z1 - 1.68, hoek = t => h0 + (Math.PI - 2 * h0) * t, op = (rad, h, z) => [cx + rad * Math.cos(h), cy + rad * Math.sin(h), z];
    const verberg = o => Math.hypot(o[0] - cx, Math.max(0, o[1] - cy)) > R - .5 || o[2] > zb - .2 || o[2] < za, N = 48, dak = [], n = [], bogen = [], schijf = [], strook = (l, r0, z0, r1, z1, a = 0, b = 1, m = N) => { for (let i = 0; i < m; i++) { const p = hoek(a + (b - a) * i / m), q = hoek(a + (b - a) * (i + 1) / m); l.push(...vier(op(r0, p, z0), op(r0, q, z0), op(r1, q, z1), op(r1, p, z1))) } };
    for (let i = 0; i < N; i++) { const p = hoek(i / N), q = hoek((i + 1) / N), a = [-Math.cos(p), -Math.sin(p), 0], b = [-Math.cos(q), -Math.sin(q), 0]; dak.push(...vier(op(R, p, za), op(R, p, zb), op(R, q, zb), op(R, q, za))); n.push([a, a, b], [a, b, b]) }
    vlak(dak, '#e9dfca', 3, .85, { N: n, verberg });
    const eind = []; for (const z of [za, zb]) for (let i = 0; i < N; i++) eind.push([[cx, 9.45, z], op(R, hoek(i / N), z), op(R, hoek((i + 1) / N), z)]); vlak(eind, '#ddd1b8', 3, .85, { verberg });
    for (const z of [-7, 1, 9]) {
      const r0 = R - 1.16, d = .42; strook(bogen, r0, z - d, r0, z + d);
      for (const k of [1, -1]) { // kraagsteen onder de boog: niet op de foto te zien, hier ingevuld
        const x0 = cx + k * r0 * Math.cos(h0), y0 = cy + r0 * Math.sin(h0), xw = cx + k * (cx - K.x0 - .95), hoekpunt = [cx + k * R * Math.cos(h0), 9.45], T = [[x0, y0]];
        for (let i = 0; i <= 10; i++) { const h = i / 20 * Math.PI; T.push([x0 + (xw - x0) * (1 - Math.cos(h)), y0 - .1 - (y0 - 8.15) * Math.sin(h)]) }
        for (let i = 1; i < T.length; i++) { const [A, B] = [T[i - 1], T[i]]; bogen.push(...vier([...A, z - d], [...B, z - d], [...B, z + d], [...A, z + d])); for (const w of [z - d, z + d]) bogen.push([[...hoekpunt, w], [...A, w], [...B, w]]) }
        for (const w of [z - d, z + d]) bogen.push([[...hoekpunt, w], [...T[0], w], [cx + k * R * Math.cos(h0 + .02), cy + R * Math.sin(h0 + .02), w]]);
      }
      for (const k of [-1, 1]) {
        const v = z + k * d, u = v + k * .05; strook(bogen, r0, v, R, v); // voorvlak met een bies langs beide randen
        for (const [a, b] of [[r0, r0 + .1], [R - .26, R - .2], [R - .14, R]]) { strook(bogen, a, u, b, u); strook(bogen, a, v, a, u); strook(bogen, b, v, b, u) }
        const m = (r0 + .1 + R - .26) / 2, straal = .395, aantal = Math.round(m * (Math.PI - 2 * h0) / .83);
        for (let i = 0; i < aantal; i++) {
          const h = hoek((i + .5) / aantal), M = op(m, h, v), P = (q, e, w) => [M[0] + q * Math.cos(e), M[1] + q * Math.sin(e), w];
          for (let j = 0; j < 20; j++) { const a = j / 20 * 2 * Math.PI, b = (j + 1) / 20 * 2 * Math.PI, w = v + k * .06; bogen.push(...vier(P(straal, a, v), P(straal, b, v), P(straal - .035, b, w), P(straal - .035, a, w)), ...vier(P(straal - .035, a, w), P(straal - .035, b, w), P(straal - .08, b, v + k * .01), P(straal - .08, a, v + k * .01))); schijf.push([P(0, 0, v + k * .02), P(straal - .08, a, v + k * .01), P(straal - .08, b, v + k * .01)]) }
        }
      }
    }
    // panelen in het gewelf tussen de bogen
    for (const [a, b] of [[za + .5, -7.9], [-6.1, .1], [1.9, 8.1], [9.9, zb - .4]]) for (const [t0, t1] of [[.05, .3], [.34, .66], [.7, .95]]) { const e = R - .04, m = 14, dt = .012; strook(bogen, e, a, e, a + .1, t0, t1, m); strook(bogen, e, b - .1, e, b, t0, t1, m); strook(bogen, e, a, e, b, t0, t0 + dt, 1); strook(bogen, e, a, e, b, t1 - dt, t1, 1) }
    vlak(bogen, wit, 3, .85, { verberg }); vlak(schijf, '#cfc09f', 3, .85, { verberg });
  }
  // pilaster waar het gordijn aan de muur komt
  { const x = K.x1 - .15, z0 = DOEK - .16, z1 = DOEK + .2; vlak([...vier([x, 0, z0], [x, 0, z1], [x, 5.97, z1], [x, 5.97, z0]), ...vier([x, 0, z1], [K.x1, 0, z1], [K.x1, 5.97, z1], [x, 5.97, z1])], wit, 3, .85, { verberg: o => o[0] > K.x1 - 1.1 }) }
  { // de lichte boog in de hoek, waar de muur in het gewelf overgaat
    const t = [], z0 = DOEK - .16, z1 = DOEK + .2, f = (i, e) => { const a = i / 14 * Math.PI / 2; return [K.x1 - .85 * (1 - Math.cos(a)) - e * Math.cos(a), 6.2 + 1.49 * Math.sin(a) - e * Math.sin(a)] };
    for (let i = 0; i < 14; i++) { const a = f(i, .1), b = f(i + 1, .1), c = f(i, 0), d = f(i + 1, 0); t.push(...vier([...a, z0], [...a, z1], [...b, z1], [...b, z0])); for (const z of [z0, z1]) t.push(...vier([...a, z], [...b, z], [...d, z], [...c, z])) }
    vlak(t, '#efe7d6', 3, .85, { verberg: o => o[0] > K.x1 - 1.1 });
  }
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
  function kaartje(maat) {
    const st = gl.createTexture(), fb = gl.createFramebuffer(); maat = Math.min(maat, gl.getParameter(gl.MAX_TEXTURE_SIZE));
    gl.bindTexture(gl.TEXTURE_2D, st); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.DEPTH_COMPONENT24, maat, maat);
    for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
    gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, st, 0); gl.drawBuffers([gl.NONE]); return { st, fb, maat };
  }
  // De krantenberichten hangen op volgorde langs de rechtermuur en de achtermuur. hoeken: linksboven, rechtsboven, rechtsonder, linksonder.
  const bladen = HANG(opties.berichten || [], K), prent = maakProg(VSa, FSa);
  // houten lijst met een gouden bies, in verstek; [afstand tot het papier, diepte]
  for (const m of [0, 1, 2]) for (const [prof, kleur, ruw, metaal] of [[[[LIJST, 0], [LIJST, .05], [.075, .075], [.035, .06], [.025, .045]], '#4a2c1a', .45, 0], [[[.025, .045], [.012, .05], [0, .03], [0, .012]], '#c79a3c', .35, .8]]) {
    const t = []; for (const b of bladen) if (b.muur === m) for (let i = 1; i < prof.length; i++) {
      const ring = ([r, d]) => [[-r, b.y + b.h / 2 + r], [b.w + r, b.y + b.h / 2 + r], [b.w + r, b.y - b.h / 2 - r], [-r, b.y - b.h / 2 - r]].map(q => b.p(...q, d)), A = ring(prof[i - 1]), B = ring(prof[i]);
      for (let k = 0; k < 4; k++) t.push(...vier(A[k], A[(k + 1) % 4], B[(k + 1) % 4], B[k]));
    }
    if (t.length) vlak(t, kleur, 0, ruw, { metaal, omlijst: true, verberg: o => m === 2 ? o[0] < K.x0 + 1.1 : m ? o[2] > K.z1 - 1.1 : o[0] > K.x1 - 1.1 });
  }
  const plak = (hoeken, bron) => {
    const uv = [[0, 0], [1, 0], [1, 1], [0, 1]], d = [0, 1, 2, 0, 2, 3].flatMap(n => [...hoeken[n], ...uv[n]]), vao = gl.createVertexArray();
    gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(d), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 20, 0); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 2, gl.FLOAT, false, 20, 12); gl.bindVertexArray(null);
    const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, bron); gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); for (const w of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, w, gl.CLAMP_TO_EDGE);
    const x = gl.getExtension('EXT_texture_filter_anisotropic'); if (x) gl.texParameterf(gl.TEXTURE_2D, x.TEXTURE_MAX_ANISOTROPY_EXT, Math.min(16, gl.getParameter(x.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
    return [vao, t];
  };
  const naambord = regels => { // bordje onder de lijst, vrij ontworpen in de geest van 1876: vergeeld papier, dubbele rand, krullen in de hoeken
    const B = 1000, H = 180, c = document.createElement('canvas'), x = c.getContext('2d'); c.width = B; c.height = H; const g = x.createRadialGradient(B / 2, H / 2, 60, B / 2, H / 2, B * .56);
    g.addColorStop(0, '#efe0b8'); g.addColorStop(.7, '#e3cf9e'); g.addColorStop(1, '#bf9f65'); x.fillStyle = g; x.fillRect(0, 0, B, H);
    let z = regels[0].length * 7919; const wil = () => (z = z * 16807 % 2147483647) / 2147483647; for (let i = 0; i < 60; i++) { x.fillStyle = `rgb(110 70 25/${.03 + .07 * wil()})`; x.beginPath(); x.ellipse(wil() * B, wil() * H, 1 + 7 * wil() ** 3, 1 + 5 * wil() ** 3, 0, 0, 7); x.fill() }
    x.strokeStyle = x.fillStyle = '#3a2010'; x.lineWidth = 5; x.strokeRect(9, 9, B - 18, H - 18); x.lineWidth = 2; const k = 44, i = 20; x.beginPath(); // de binnenrand wijkt in elke hoek voor een krul
    for (const [a, b, u, v] of [[k, i, B - k, i], [B - i, k, B - i, H - k], [B - k, H - i, k, H - i], [i, H - k, i, k]]) { x.moveTo(a, b); x.lineTo(u, v) } x.stroke();
    for (const [a, b, m, n] of [[0, 0, 1, 1], [B, 0, -1, 1], [B, H, -1, -1], [0, H, 1, -1]]) {
      x.save(); x.translate(a, b); x.scale(m, n); x.lineWidth = 3; x.beginPath(); x.moveTo(k, i); x.bezierCurveTo(k + 6, 40, 26, 44, 28, 30); x.bezierCurveTo(30, 22, 40, 26, 35, 33); x.moveTo(i, k); x.bezierCurveTo(40, k + 6, 44, 26, 30, 28); x.stroke();
      x.beginPath(); x.moveTo(40, 40); x.quadraticCurveTo(66, 38, 78, 54); x.quadraticCurveTo(58, 58, 40, 40); x.moveTo(40, 40); x.quadraticCurveTo(38, 60, 52, 70); x.quadraticCurveTo(56, 54, 40, 40); x.fill(); x.restore();
    }
    x.textAlign = 'center'; x.textBaseline = 'alphabetic'; x.font = '700 62px "Old Standard", "Times New Roman", serif'; x.fillText(regels[0], B / 2, 86, B - 190);
    x.font = 'italic 400 44px "Old Standard", "Times New Roman", serif'; const w = Math.min(x.measureText(regels[1]).width, B - 260); x.fillText(regels[1], B / 2, 141, B - 260);
    for (const q of [-1, 1]) { const m = B / 2 + q * (w / 2 + 22); x.lineWidth = 2; x.beginPath(); x.moveTo(m, 127); x.lineTo(m + q * 40, 127); x.stroke(); x.beginPath(); x.moveTo(m + q * 52, 127); x.lineTo(m + q * 46, 121); x.lineTo(m + q * 40, 127); x.lineTo(m + q * 46, 133); x.fill() }
    return c;
  };
  const hang = async b => { const i = new Image(); i.src = b.wand; await i.decode(); [b.vao, b.t] = plak(b.hoeken, i); if (b.kaart) b.bord = plak(b.kaartje, naambord(b.kaart)); vuil = true };
  (async () => { try { await Promise.all(['700', 'italic 400'].map(g => document.fonts.load(`${g} 44px "Old Standard"`))) } catch { } for (const b of bladen) try { await hang(b) } catch { } })(); // een voor een, na het model; een bericht verschijnt als het beeld er is
  // in het beeld van de oude foto hangen ze er niet, want daar gaat het om de vergelijking
  const teZien = (b, o) => b.t && s.wijze !== 'foto' && !kaal() && (s.wijze === 'lopen' || (b.muur === 2 ? o[0] > K.x0 + 1.1 : b.muur ? o[2] < K.z1 - 1.1 : o[0] < K.x1 - 1.1));
  function opBericht(x, y, bord = false) { // nummer van het bericht op deze plek van het doek, of -1
    const vk = vakBij(x); if (vk.pas) return -1; const [PV, o] = camerabeeld(vk), q = doek.width / doek.clientWidth, X = (x * q - vk.x) / vk.w * 2 - 1, Y = 1 - y / doek.clientHeight * 2;
    return bladen.findIndex(b => {
      if (!teZien(b, o)) return false;
      const h = (bord ? [b.hoeken[0], b.hoeken[1], ...b.hoeken.slice(2).map((p, i) => [p[0], b.kaartje[2 + i][1], p[2]])] : b.hoeken).map(p => { const c = [0, 1, 3].map(i => PV[i] * p[0] + PV[4 + i] * p[1] + PV[8 + i] * p[2] + PV[12 + i]); return c[2] > .05 ? [c[0] / c[2], c[1] / c[2]] : null }); if (h.includes(null)) return false;
      return new Set(h.map((a, i) => { const b = h[(i + 1) % 4]; return (b[0] - a[0]) * (Y - a[1]) - (b[1] - a[1]) * (X - a[0]) > 0 })).size === 1;
    });
  }
  const kaartHeel = kaartje(4096); let kaartLos = null;
  let los = null, pas = null; const inBeeld = d => !pas || d.deel === pas; // los: het onderdeel dat apart in beeld staat; pas: alleen dit onderdeel tekenen
  const teken = d => { gl.bindVertexArray(d.vao); d.t ? gl.drawElements(gl.TRIANGLES, d.n, d.t, 0) : gl.drawArrays(gl.TRIANGLES, 0, d.n) };
  const dm = dingen.find(d => /dame/.test(d.naam));
  function schaduw(zonderDame, groep = null) {
    const { fb, maat: MAAT } = groep ? kaartLos ||= kaartje(2048) : kaartHeel; pas = groep;
    gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.enable(gl.DEPTH_TEST); gl.disable(gl.CULL_FACE); gl.useProgram(diep.p); gl.uniformMatrix4fv(diep.u.PV, false, L); gl.viewport(0, 0, MAAT, MAAT); gl.clear(gl.DEPTH_BUFFER_BIT);
    for (const d of dingen) { if ((zonderDame && d === dm) || !inBeeld(d)) continue; gl.uniformMatrix4fv(diep.u.M, false, d.M); teken(d) }
    pas = null; gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  }
  schaduw(false);

  // ---------- camera
  // lopen: x en z zijn de plek op de vloer, kijk en op de kijkrichting; de bezoeker begint met zicht op de fontein en de kranten
  const s = { wijze: 'draaien', a: -.42, b: .16, r: 10.6, doel: [.1, 2.2, 0], x: -5.6, z: 5.4, kijk: 1.75, op: .08 }, BEGIN = { a: s.a, b: s.b, r: s.r, doel: [...s.doel] };
  let vuil = true, laatst = 0;
  const toets = new Set(), stok = { x: 0, y: 0 }, LOOP = ['w', 'a', 's', 'd', 'arrowup', 'arrowdown', 'arrowleft', 'arrowright', 'shift'];
  function vrij(x, z) {
    const m = .32; if (x < K.x0 + m || x > K.x1 - m - .1 || z > K.z1 - m || z < K.z0 + m) return false;
    if (Math.abs(x) < 1.8 + m && Math.abs(z) < 1.8 + m) return false;
    if (Math.hypot(x - s.dame[0], z - s.dame[1]) < .62) return false;
    if (Math.abs(z - DOEK + .25) < .45 && (!open || x < K.x0 + 2.7)) return false;
    return true;
  }
  s.dame = dm ? [dm.M[12], dm.M[14]] : [99, 99];
  // Klikken om te lopen: de blik volgen tot de vloer, een muur of iets dat in de weg staat.
  let tocht = null;
  const recht = (a, b) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.ceil(l / .1); for (let i = 1; i <= n; i++) if (!vrij(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n)) return Infinity; return l };
  function weg(van, naar) { // kortste weg, zo nodig om de fontein en de vrouw heen
    const hoeken = [[-1, -1], [-1, 1], [1, -1], [1, 1]], P = [van, ...hoeken.map(([x, z]) => [x * 2.4, z * 2.4]), ...hoeken.map(([x, z]) => [s.dame[0] + x * .7, s.dame[1] + z * .7]), naar].filter((p, i, l) => !i || i === l.length - 1 || vrij(...p));
    const n = P.length, D = P.map((_, i) => i ? Infinity : 0), V = [], klaar = new Set();
    while (klaar.size < n) { let k = -1; for (let i = 0; i < n; i++) if (!klaar.has(i) && (k < 0 || D[i] < D[k])) k = i; if (D[k] === Infinity) return null; if (k === n - 1) break; klaar.add(k); for (let i = 0; i < n; i++) if (!klaar.has(i)) { const l = D[k] + recht(P[k], P[i]); if (l < D[i]) { D[i] = l; V[i] = k } } }
    const uit = []; for (let k = n - 1; k; k = V[k]) uit.unshift(P[k]); return uit;
  }
  function loopNaar(x, y) {
    const [o, d] = camera(), z = norm(vmin(d, o)), r = norm(kruis(z, [0, 1, 0])), h = kruis(r, z), v = doek.clientWidth / doek.clientHeight, t = Math.tan((v < 1 ? 2 * Math.atan(Math.tan(.525) / Math.max(v, .55)) : 1.05) / 2);
    const X = (x / doek.clientWidth * 2 - 1) * t * v, Y = (1 - y / doek.clientHeight * 2) * t, q = z.map((e, i) => e + r[i] * X + h[i] * Y), l = Math.hypot(q[0], q[2]) || 1, dx = q[0] / l, dz = q[2] / l, dy = q[1] / l;
    let a = 0; while (vrij(o[0] + dx * (a + .04), o[2] + dz * (a + .04)) && HOOG + dy * a > 0) a += .04;
    let naar = [o[0] + dx * a, o[2] + dz * a], blik = Math.atan2(dx, -dz), op = -.02;
    if (HOOG + dy * a > 0) {
      const w = [K.x1 - naar[0], K.z1 - naar[1], naar[0] - K.x0], m = [0, 1, 2].find(i => w[i] < .5);
      if (m !== undefined && naar[1] > DOEK) { // een muur: ga er recht voor staan, bij voorkeur voor de dichtstbijzijnde lijst
        const u = m === 0 ? naar[1] : m === 1 ? K.x1 - naar[0] : K.z1 - naar[1], b = bladen.filter(b => b.muur === m).map(b => [Math.max(b.u - u, u - b.u - b.w), b]).sort((a, b) => a[0] - b[0])[0];
        const raak = b && b[0] < .6 ? b[1] : null, c = raak ? raak.u + raak.w / 2 : u, af = raak ? klem(Math.max((raak.h + 1.1) / 2 / Math.tan(.5), (raak.w + .5) / 2 / (t * v)), 2.7, 5.5) : 1.6;
        naar = m === 0 ? [K.x1 - af, c] : m === 1 ? [K.x1 - c, K.z1 - af] : [K.x0 + af, K.z1 - c]; blik = [Math.PI / 2, Math.PI, -Math.PI / 2][m]; op = raak ? Math.atan2(raak.y - .15 - HOOG, af) : .1;
      } else { const terug = Math.min(a, 1); naar = [naar[0] - dx * terug, naar[1] - dz * terug]; op = .1 }
    }
    for (let i = 0; i < 40 && !vrij(...naar); i++) naar = naar.map((n, k) => n + ([s.x, s.z][k] - n) * .06); // staat er iets, stop er dan voor
    const pad = weg([s.x, s.z], naar); if (!pad) return; tocht = { pad, blik, op }; vuil = true;
    if (matchMedia('(prefers-reduced-motion:reduce)').matches) { [s.x, s.z] = naar; s.kijk = blik; s.op = op; tocht = null }
  }
  function opPad(dt) {
    if (!tocht) return; const { pad, blik, op } = tocht; let st = 2.8 * dt;
    while (pad.length && st > 0) { const l = Math.hypot(pad[0][0] - s.x, pad[0][1] - s.z); if (l <= st) { [s.x, s.z] = pad.shift(); st -= l } else { s.x += (pad[0][0] - s.x) * st / l; s.z += (pad[0][1] - s.z) * st / l; st = 0 } }
    const rest = pad.reduce((t, p, i) => t + Math.hypot(p[0] - (i ? pad[i - 1][0] : s.x), p[1] - (i ? pad[i - 1][1] : s.z)), 0), naar = rest > 2 ? Math.atan2(pad[0][0] - s.x, s.z - pad[0][1]) : blik;
    const e = Math.atan2(Math.sin(naar - s.kijk), Math.cos(naar - s.kijk)), f = 1 - Math.exp(-4.5 * dt); s.kijk += e * f; s.op += (op - s.op) * f; vuil = true; if (!pad.length && Math.abs(e) < .004) tocht = null;
  }
  function stappen(dt) {
    if (s.wijze !== 'lopen') return; opPad(dt); const h = k => toets.has(k) ? 1 : 0, draai = h('arrowright') - h('arrowleft'); if (draai) { s.kijk += draai * dt * 1.5; vuil = true }
    const v = h('w') + h('arrowup') - h('s') - h('arrowdown') - stok.y, z = h('d') - h('a') + stok.x, l = Math.hypot(v, z); if (draai || l >= .05) tocht = null; if (l < .05) return;
    const q = 2.2 * dt * Math.min(1, l) / l * (toets.has('shift') ? 2 : 1), dx = (Math.sin(s.kijk) * v + Math.cos(s.kijk) * z) * q, dz = (-Math.cos(s.kijk) * v + Math.sin(s.kijk) * z) * q;
    if (vrij(s.x + dx, s.z)) s.x += dx; if (vrij(s.x, s.z + dz)) s.z += dz; vuil = true;
  }
  // langs de kranten: nr is het bericht waar de kijker voor staat; van en naar zijn standen, t loopt van 0 tot 1
  let gang = null;
  const voor = n => {
    const b = bladen[n], v = doek.clientWidth / Math.max(1, doek.clientHeight), t = Math.tan(.31) / (v < 1 ? Math.max(v, .55) : 1);
    const r = klem(Math.max(b.h * 1.14 + .85, b.w * 1.2 / v) / (2 * t), 2.6, 10); return { a: b.muur === 2 ? -1.5 * Math.PI : b.muur ? -Math.PI : -Math.PI / 2, b: .02, r, doel: b.midden.map((q, i) => i === 1 ? q - .17 : q) };
  };
  function naarBericht(n) {
    if (n === null) { gang = null; return } n = klem(n, 0, bladen.length - 1); toonLos(null); zicht.stijl = 'dekkend'; if (zicht.uiteen || zicht.doel) { zicht.doel = 0; schuifNaar(0); schaduw(false) }
    s.a -= 2 * Math.PI * Math.round((s.a + Math.PI * .9) / (2 * Math.PI)); // de korte kant op draaien
    gang = { nr: n, t: 0, van: { a: s.a, b: s.b, r: s.r, doel: [...s.doel] }, naar: voor(n) }; vuil = true;
  }
  function loop(dt) {
    if (!gang || gang.t >= 1) return; gang.t = Math.min(1, gang.t + (matchMedia('(prefers-reduced-motion:reduce)').matches ? 1 : dt / 1.1));
    const f = gang.t ** 2 * (3 - 2 * gang.t), m = (a, b) => a + (b - a) * f, { van, naar } = gang; s.a = m(van.a, naar.a); s.b = m(van.b, naar.b); s.r = m(van.r, naar.r); s.doel = van.doel.map((v, i) => m(v, naar.doel[i])); vuil = true;
  }
  // weergave: dekkend, transparant of skelet; uiteen loopt van 0 (dicht) tot 1 (uit elkaar)
  const zicht = { stijl: 'dekkend', uiteen: 0, doel: 0 }, kaal = () => pas || zicht.stijl !== 'dekkend' || zicht.uiteen > 0 || zicht.doel > 0;
  function schuifNaar(v) {
    const f = v * v * (3 - 2 * v), oud = zicht.uiteen, fo = oud * oud * (3 - 2 * oud); zicht.uiteen = v;
    for (const d of dingen) for (let i = 0; i < 3; i++) d.M[12 + i] = d.M0[12 + i] + d.weg[i] * f;
    const q = los ? los.terug : s; q.r *= (1 + 1.05 * f) / (1 + 1.05 * fo); q.doel[1] += 2.5 * (f - fo); vuil = true;
    if (los) { const w = dingen.find(d => d.deel === los.groep).weg; for (let i = 0; i < 3; i++) s.doel[i] += w[i] * (f - fo); schaduw(false, los.groep) }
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
  // Met een onderdeel in beeld kan links de hele fontein staan en rechts het onderdeel. aandeel: 0 is alleen het onderdeel, 1 alleen de fontein.
  let aandeel = 0;
  const vakken = () => { const b = doek.width, h = Math.round(b * aandeel); return !los ? [{ q: s, x: 0, w: b, pas: null }] : [{ q: los.terug, x: 0, w: h, pas: null }, { q: s, x: h, w: b - h, pas: los.groep }].filter(v => v.w > 0) };
  const vakBij = x => { const k = x * doek.width / doek.clientWidth, v = vakken(); return v.find(q => k < q.x + q.w) || v[v.length - 1] };
  function camera(q = s) {
    if (s.wijze === 'foto') return [FOTO.o, [0, 0, 0]];
    if (s.wijze === 'lopen') { const c = Math.cos(s.op), o = [s.x, HOOG, s.z]; return [o, [s.x + Math.sin(s.kijk) * c, HOOG + Math.sin(s.op), s.z - Math.cos(s.kijk) * c]] }
    const c = Math.cos(q.b), o = [q.doel[0] + q.r * Math.sin(q.a) * c, q.doel[1] + q.r * Math.sin(q.b), q.doel[2] + q.r * Math.cos(q.a) * c]; return [o, q.doel];
  }
  function beeld(nu) {
    requestAnimationFrame(beeld);
    const dt = Math.min(.05, (nu - laatst) / 1000 || 0); laatst = nu; loop(dt); stappen(dt);
    if (zicht.uiteen !== zicht.doel) {
      const stap = matchMedia('(prefers-reduced-motion:reduce)').matches ? 1 : dt / 1.3, v = zicht.doel > zicht.uiteen ? Math.min(1, zicht.uiteen + stap) : Math.max(0, zicht.uiteen - stap);
      schuifNaar(v); if (v === zicht.doel) schaduw(false);
    }
    const r = Math.min(devicePixelRatio || 1, 2), b = Math.round(doek.clientWidth * r), ho = Math.round(doek.clientHeight * r);
    if (doek.width !== b || doek.height !== ho) { doek.width = b; doek.height = ho; vuil = true }
    if (!vuil || !b || !ho) return; vuil = false; nuTekenen();
  }
  function camerabeeld(vk) {
    const [o, d] = camera(vk.q), v = vk.w / doek.height, basis = s.wijze === 'lopen' ? 1.05 : .62;
    const hoek = v < 1 ? 2 * Math.atan(Math.tan(basis / 2) / Math.max(v, .55)) : basis, PV = s.wijze === 'foto' ? fotobeeld() : maal(lens(hoek, v, vk.pas ? .01 : .08, 60), kijk(o, d)); return [PV, o];
  }
  function nuTekenen() {
    if (s.wijze === 'draaien') gl.clearColor(.93, .915, .88, 1); else gl.clearColor(.12, .09, .08, 1);
    gl.viewport(0, 0, doek.width, doek.height); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    const l = vakken(); let plek = null;
    for (const vk of l) { const [PV, o] = camerabeeld(vk); pas = vk.pas; gl.viewport(vk.x, 0, vk.w, doek.height); gl.enable(gl.SCISSOR_TEST); gl.scissor(vk.x, 0, vk.w, doek.height); vakTekenen(PV, o); if (los && !vk.pas) plek = licht(PV, vk) }
    pas = null; gl.disable(gl.SCISSOR_TEST); opties.plek?.(l.length > 1, plek);
  }
  // een paar honderd punten van de vorm, met de uitersten erbij: genoeg voor een kader dat strak zit
  function steekproef(V) {
    const [P] = V.lees(), k = V.stap / 2, n = Math.floor(P.length / k), uit = [], ver = Array(6).fill(0);
    for (let i = 0; i < n; i++) for (let a = 0; a < 3; a++) { if (P[i * k + a] < P[ver[a] * k + a]) ver[a] = i; if (P[i * k + a] > P[ver[a + 3] * k + a]) ver[a + 3] = i }
    for (let i = 0; i < n; i += Math.max(1, Math.floor(n / 300))) ver.push(i);
    for (const i of ver) uit.push([0, 1, 2].map(a => P[i * k + a] / 32767)); return uit;
  }
  // Licht het gekozen onderdeel uit in de hele fontein, ook als het achter iets anders zit. Geeft het kader terug, in delen van het doek.
  function licht(PV, vk) {
    gl.useProgram(trek.p); gl.uniformMatrix4fv(trek.u.PV, false, PV); gl.enable(gl.CULL_FACE); gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
    const k = [1e9, 1e9, -1e9, -1e9], l = dingen.filter(d => d.deel === los.groep);
    for (const [test, a] of [[false, .22], [true, .3]]) { test ? gl.enable(gl.DEPTH_TEST) : gl.disable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); for (const d of l) { gl.uniformMatrix4fv(trek.u.M, false, d.M); gl.uniform4f(trek.u.lijn, 1, .12, .56, a); teken(d) } }
    gl.depthFunc(gl.LESS); gl.enable(gl.DEPTH_TEST); gl.disable(gl.BLEND);
    for (const d of l) { const T = maal(PV, d.M); for (const p of d.V.steek ||= steekproef(d.V)) { const c = [0, 1, 3].map(i => T[i] * p[0] + T[4 + i] * p[1] + T[8 + i] * p[2] + T[12 + i]); if (c[2] <= 0) return null; const X = c[0] / c[2], Y = c[1] / c[2]; k[0] = Math.min(k[0], X); k[1] = Math.min(k[1], Y); k[2] = Math.max(k[2], X); k[3] = Math.max(k[3], Y) } }
    const [a, b, c, e] = k.map(v => klem(v, -1, 1)), W = vk.w / doek.width; return [(a + 1) / 2 * W + vk.x / doek.width, (1 - e) / 2, (c - a) / 2 * W, (e - b) / 2];
  }
  function vakTekenen(PV, o) {
    gl.useProgram(verf.p); const u = verf.u; gl.uniformMatrix4fv(u.PV, false, PV); gl.uniformMatrix4fv(u.L, false, L); gl.uniform3fv(u.oog, o); gl.uniform3fv(u.zon, zon); gl.bindTexture(gl.TEXTURE_2D, (pas ? kaartLos : kaartHeel).st); gl.uniform1i(u.schaduw, 0); gl.uniform1i(u.ruis, 1);
    // Bij het draaien valt een muur of doek tussen kijker en fontein weg
    const weg = s.wijze === 'draaien';
    gl.enable(gl.CULL_FACE); gl.cullFace(gl.BACK);
    const laag = (l, dubbel, dun = 1) => { for (const d of l) { if (d.uit || (d.deel && !inBeeld(d)) || (s.wijze === 'foto' && (d === dm || d.omlijst)) || (weg && d.verberg && d.verberg(o))) continue; if (dubbel) gl.disable(gl.CULL_FACE); else gl.enable(gl.CULL_FACE); gl.uniformMatrix4fv(u.M, false, d.M); gl.uniform3fv(u.kleur, d.kleur); gl.uniform1f(u.metaal, d.metaal); gl.uniform1f(u.ruw, d.ruw); gl.uniform1f(u.dekking, d.dekking * dun); gl.uniform1f(u.soort, d.soort); teken(d) } };
    if (zicht.stijl !== 'dekkend') return doorzichtig(PV, laag);
    if (!kaal()) laag(zaal, true);
    const op = pas ? [] : bladen.filter(b => teZien(b, o)); if (op.length) { gl.disable(gl.CULL_FACE); gl.useProgram(prent.p); gl.uniformMatrix4fv(prent.u.PV, false, PV); gl.uniform1i(prent.u.blad, 0); for (const b of op) { gl.bindTexture(gl.TEXTURE_2D, b.t); gl.bindVertexArray(b.vao); gl.drawArrays(gl.TRIANGLES, 0, 6); if (b.bord) { gl.bindTexture(gl.TEXTURE_2D, b.bord[1]); gl.bindVertexArray(b.bord[0]); gl.drawArrays(gl.TRIANGLES, 0, 6) } } gl.useProgram(verf.p); gl.bindTexture(gl.TEXTURE_2D, kaartHeel.st) }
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
  function nummers(px, py, W, H, vk = vakken()[0]) {
    const b = doek.width, h = doek.height;
    if (!pb || pb.b !== b || pb.h !== h) {
      if (pb) { gl.deleteFramebuffer(pb.f); pb.l.forEach(l => gl.deleteRenderbuffer(l)) }
      pb = { b, h, f: gl.createFramebuffer(), l: [gl.createRenderbuffer(), gl.createRenderbuffer()] }; gl.bindFramebuffer(gl.FRAMEBUFFER, pb.f);
      [[gl.RGBA8, gl.COLOR_ATTACHMENT0], [gl.DEPTH_COMPONENT24, gl.DEPTH_ATTACHMENT]].forEach(([f, a], i) => { gl.bindRenderbuffer(gl.RENDERBUFFER, pb.l[i]); gl.renderbufferStorage(gl.RENDERBUFFER, f, b, h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, a, gl.RENDERBUFFER, pb.l[i]) });
    }
    gl.bindFramebuffer(gl.FRAMEBUFFER, pb.f); gl.viewport(vk.x, 0, vk.w, h); gl.enable(gl.SCISSOR_TEST); gl.scissor(px, py, W, H); gl.disable(gl.BLEND); gl.enable(gl.DEPTH_TEST); gl.enable(gl.CULL_FACE); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.useProgram(trek.p); gl.uniformMatrix4fv(trek.u.PV, false, camerabeeld(vk)[0]);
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
    const q = doek.width / doek.clientWidth, R = Math.round(7 * q), W = 2 * R + 1, uit = nummers(Math.round(x * q) - R, doek.height - Math.round(y * q) - R, W, W, vakBij(x));
    let best = null, af = 1e9; for (let i = 0; i < W * W; i++) if (uit[i * 4]) { const a = Math.hypot(i % W - R, Math.floor(i / W) - R); if (a < af && a <= R) { af = a; best = groepen[uit[i * 4] - 1] } }
    return best;
  }
  function toonLos(groep) {
    if (!groep) { if (!los) return; Object.assign(s, los.terug); los = null; vuil = true; opties.gekozen?.(null); return }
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
    schaduw(false, groep); vuil = true; const rj = volgorde(), nr = rj.findIndex(q => uitleg(q).titel === u.titel); opties.gekozen?.({ ...u, vorige: nr > 0, volgende: nr < rj.length - 1 });
  }
  function buiten(groep) { // richting vanaf de zuil naar buiten, in de dichte stand
    const d = dingen.filter(q => q.deel === groep), as = dingen.find(q => /^schacht/.test(q.naam)), m = [0, 2].map(i => d.reduce((t, q) => t + q.M0[12 + i], 0) / d.length - as.M0[12 + i]); return Math.atan2(m[0], m[1]) + .3;
  }
  let rij = null; const volgorde = () => {
    if (rij) return rij; const h = g => Math.max(...dingen.filter(d => d.deel === g).map(d => d.M0[13] + Math.max(0, d.V.doos[1][2]) * d.M0[9])), gezien = new Set();
    return rij = groepen.map(g => [g, h(g)]).sort((a, b) => b[1] - a[1]).filter(([g]) => { const t = uitleg(g).titel; return !gezien.has(t) && gezien.add(t) }).map(q => q[0]);
  };
  // Het beeld verschuiven: het punt waar de kijker omheen draait gaat mee met de vinger of muis.
  function pan(dx, dy, vk = vakBij(doek.clientWidth - 1)) {
    const s = vk.q, eigen = !!vk.pas, [o, d] = camera(s), z = norm(vmin(o, d)), x = norm(kruis([0, 1, 0], z)), y = kruis(z, x), v = vk.w / doek.height, t = Math.tan(.31) / (v < 1 ? Math.max(v, .55) : 1), m = 2 * s.r * t / doek.clientHeight;
    for (let i = 0; i < 3; i++) s.doel[i] += (-dx * x[i] + dy * y[i]) * m;
    const g = eigen ? null : gang ? [[K.x0, K.x1], [.5, 5.6], [-2, K.z1]] : [[-4, 4], [-.3, 5.6 + 5 * zicht.uiteen], [-4, 4]]; if (g) g.forEach(([a, b], i) => s.doel[i] = klem(s.doel[i], a, b));
  }
  const vingers = new Map(); let knijp = 0, midden = null, schuift = false, tik = null, actief = null;
  doek.addEventListener('pointerleave', () => opties.wijst?.(-1)); doek.addEventListener('pointerdown', () => opties.wijst?.(-1)); doek.addEventListener('contextmenu', e => e.preventDefault());
  const lokaal = e => { const k = doek.getBoundingClientRect(); return [e.clientX - k.left, e.clientY - k.top] };
  doek.addEventListener('pointerdown', e => { if (!vingers.size || !actief) actief = vakBij(lokaal(e)[0]); schuift = s.schuiven || e.button === 2 || e.button === 1 || e.shiftKey; midden = null; if (e.button === 1) e.preventDefault(); tik = vingers.size || e.button ? null : [e.clientX, e.clientY, e.timeStamp]; vingers.set(e.pointerId, [e.clientX, e.clientY]); try { doek.setPointerCapture(e.pointerId) } catch { } knijp = 0 });
  const laat = e => { vingers.delete(e.pointerId); knijp = 0 }; doek.addEventListener('pointerup', e => {
    if (tik && s.wijze !== 'foto' && !actief?.pas && zicht.uiteen === zicht.doel && Math.hypot(e.clientX - tik[0], e.clientY - tik[1]) < 7 && e.timeStamp - tik[2] < 600) { const g = s.wijze === 'lopen' ? null : prik(...lokaal(e)); if (g) { if (g !== los?.groep) toonLos(g) } else { const n = opBericht(...lokaal(e), true); if (n >= 0) opties.bericht?.(n); else if (s.wijze === 'lopen') loopNaar(...lokaal(e)) } }
    tik = null; laat(e);
  }); doek.addEventListener('pointercancel', laat);
  const begrens = (vk = vakBij(doek.clientWidth - 1)) => { const s = vk.q; if (vk.pas) { s.r = klem(s.r, los.maat * .5, los.maat * 4); s.b = klem(s.b, -1.45, 1.45); return } s.r = klem(s.r, 1.6, kaal() ? 26 : 13); s.b = klem(s.b, -.12, 1.25) };
  doek.addEventListener('pointermove', e => {
    const q = vingers.get(e.pointerId); if (!q) { if (e.pointerType === 'mouse') { const n = s.wijze === 'foto' ? -1 : opBericht(...lokaal(e), true); doek.style.cursor = n >= 0 && opBericht(...lokaal(e)) >= 0 ? 'pointer' : ''; opties.wijst?.(n, ...lokaal(e)) } return } const dx = e.clientX - q[0], dy = e.clientY - q[1]; vingers.set(e.pointerId, [e.clientX, e.clientY]);
    if (vingers.size === 2) { const [a, b] = [...vingers.values()], l = Math.hypot(a[0] - b[0], a[1] - b[1]), q = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; if (knijp && s.wijze === 'draaien') { actief.q.r *= knijp / l; if (midden) pan(q[0] - midden[0], q[1] - midden[1], actief) } knijp = l; midden = q }
    else if (s.wijze === 'lopen') { if (!tik || Math.hypot(e.clientX - tik[0], e.clientY - tik[1]) > 7) tocht = null; s.kijk -= dx * .0042; s.op = klem(s.op + dy * .0035, -.9, 1.1) }
    else if (s.wijze === 'draaien') {
      if (gang && gang.t < 1) gang.t = 1;
      if (schuift || (gang && !actief.pas)) pan(dx, dy, actief); else { actief.q.a -= dx * .006; actief.q.b += dy * .005 }
    }
    begrens(actief); vuil = true;
  });
  doek.addEventListener('wheel', e => { if (s.wijze !== 'draaien' || !(e.ctrlKey || document.activeElement === doek)) return; e.preventDefault(); const vk = vakBij(lokaal(e)[0]); vk.q.r *= Math.exp(e.deltaY * .001); begrens(vk); vuil = true }, { passive: false });
  doek.addEventListener('keydown', e => {
    const k = e.key.toLowerCase(); if (k === 'escape' && los) return toonLos(null); if (k === 'enter' && s.wijze === 'draaien' && !los) return toonLos(volgorde()[0]); if (e.ctrlKey || e.metaKey || e.altKey) return;
    if (s.wijze === 'lopen' && LOOP.includes(k)) { toets.add(k); if (k !== 'shift') e.preventDefault() }
    if (s.wijze !== 'draaien') return; const P = { arrowleft: [40, 0], arrowright: [-40, 0], arrowup: [0, 40], arrowdown: [0, -40] }[k];
    if (P && (e.shiftKey || s.schuiven)) { pan(...P); vuil = true; e.preventDefault() }
    else { const m = { arrowleft: [-.1, 0, 1], arrowright: [.1, 0, 1], arrowup: [0, .07, 1], arrowdown: [0, -.07, 1], '+': [0, 0, .9], '=': [0, 0, .9], '-': [0, 0, 1.1] }[k]; if (m) { const { q } = vakBij(doek.clientWidth - 1); q.a += m[0]; q.b += m[1]; q.r *= m[2]; begrens(); vuil = true; e.preventDefault() } }
  });
  doek.addEventListener('keyup', e => toets.delete(e.key.toLowerCase())); doek.addEventListener('blur', () => toets.clear());
  requestAnimationFrame(beeld);

  return {
    wijze(w) { toonLos(null); if (w !== 'draaien') { zicht.stijl = 'dekkend'; if (zicht.uiteen) { zicht.doel = 0; schuifNaar(0); schaduw(false) } zicht.doel = 0 } if ((w === 'foto') !== (s.wijze === 'foto')) schaduw(w === 'foto'); s.wijze = w; toets.clear(); tocht = null; stok.x = stok.y = 0; vuil = true },
    gordijn(v) { open = v; if (!v && s.z < DOEK + .3) { s.x = -5.6; s.z = 5.4; s.kijk = 1.75 } doeken[0].uit = v; doeken[1].uit = !v; vuil = true },
    async stijl(v) { zicht.stijl = v; vuil = true; if (v !== 'dekkend' && !lijnenKlaar) await maakLijnen() },
    uiteen(v) { zicht.doel = v ? 1 : 0; vuil = true }, zicht,
    kies: toonLos, get los() { return los?.groep }, prik,
    // volgende of vorige soort onderdeel, van boven naar beneden
    stap(n) { const l = volgorde(), t = los && uitleg(los.groep).titel, g = l[l.findIndex(q => uitleg(q).titel === t) + n]; if (g) toonLos(g) },
    schuiven(v) { s.schuiven = v }, stok(x, y) { stok.x = x; stok.y = y }, vrij, begin() { gang = null; toonLos(null); const f = zicht.uiteen ** 2 * (3 - 2 * zicht.uiteen); s.a = BEGIN.a; s.b = BEGIN.b; s.r = BEGIN.r * (1 + 1.05 * f); s.doel = [...BEGIN.doel]; s.doel[1] += 2.5 * f; vuil = true },
    bericht: naarBericht, get gang() { return gang?.nr ?? null }, berichten: bladen.length, omvang, zoom(f) { vakBij(doek.clientWidth - 1).q.r *= f; begrens(); vuil = true }, verdeel(v) { if (v !== aandeel) { aandeel = v; vuil = true } },
    loopNaar, get onderweg() { return !!tocht }, stand(o) { Object.assign(s, o); vuil = true }, nuTekenen, staat: s, delen: dingen.length, groepen,
  };
}
async function haal(url, voortgang) {
  const r = await fetch(url); if (!r.ok) throw new Error('model niet gevonden'); const n = +r.headers.get('content-length');
  if (!r.body || !n || !voortgang) return r.arrayBuffer();
  const l = r.body.getReader(), d = []; let k = 0; for (; ;) { const { done, value } = await l.read(); if (done) break; d.push(value); k += value.length; voortgang(Math.min(1, k / n)) }
  return new Blob(d).arrayBuffer();
}
