// Toont de fontein in de zaal en laat de bezoeker eromheen draaien.
// Zelfstandig WebGL2, zonder bibliotheken. Maten in meters, y omhoog, midden van de fontein in (0,0,0).
import { maakDeurtjes } from './kastjes.js';
import { schuif, randen } from './delen.js';
import { deel, uitleg } from './uitleg.js';
import { DOEKMAAT } from './gordijn.js';
import { INPAS } from './inpassing.js';
import { maakWater } from './water.js';
import { maakBezoekers } from './bezoekers.js';
import { ZAALUITLEG } from './zaaluitleg.js';
import { dame } from './dame.js';
import { smeedwerk } from './smeedwerk.js';
import { bouwPaleis, nokmaat, DOORGANG, BRON_TOT, EIND, NOKVOET as DAKVOET, PLAAT as BOGENLIJST, TRAP, SPIEGEL, trapHoogte, trapTree } from './paleis.js';
const HOOG = 1.6, LAAG = .35, KAMER = { x0: -14.7, x1: 3.62, z0: -12.1, z1: 14, h: 8.7 }, DOEK = -2.02;

// Stand van de fotograaf bij CUBA_ph103.1a.jpg, teruggerekend uit de foto. raam = uitsnede in fotopixels.
export const FOTO = {"o": [-3.28807, 1.81995, 9.38283], "r": [0.94102, -0.01106, 0.33816], "u": [-0.03543, 0.99075, 0.131], "f": [0.33648, 0.13525, -0.93193], "k": 1080.15, "cx": 458.8, "cy": 479.83, "raam": [122, 99, 806, 994]};

// ---------- rekenen met vectoren en matrices (kolommen achter elkaar)
const vmin = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], punt = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const kruis = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const norm = a => { const l = Math.hypot(...a) || 1; return a.map(v => v / l) };
const maal = (a, b) => { const r = new Float32Array(16); for (let k = 0; k < 4; k++) for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) r[k * 4 + j] += a[i * 4 + j] * b[k * 4 + i]; return r };
const kijk = (o, d) => { const z = norm(vmin(o, d)), x = norm(kruis([0, 1, 0], z)), y = kruis(z, x); return new Float32Array([x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -punt(x, o), -punt(y, o), -punt(z, o), 1]) };
const lens = (hoek, v, n, f) => { const t = 1 / Math.tan(hoek / 2); return new Float32Array([t / v, 0, 0, 0, 0, t, 0, 0, 0, 0, (f + n) / (n - f), -1, 0, 0, 2 * f * n / (n - f), 0]) };
const vlakbeeld = (s, n, f) => new Float32Array([1 / s, 0, 0, 0, 0, 1 / s, 0, 0, 0, 0, 2 / (n - f), 0, 0, 0, (f + n) / (n - f), 1]);
const klem = (v, a, b) => Math.min(b, Math.max(a, v));

const GRENS = -12.9, DEELT = -5.6; // het gordijn: bij GRENS houdt het op, voor de galerij; bij DEELT gaan de twee helften uit elkaar
const DRAAD = 7.56, PLOOI = Math.PI / 9.6; // hoogte van de draad waar het gordijn aan hangt; de ringen zitten op elke halve plooi
const VS = `#version 300 es
#define GRENS (${GRENS.toFixed(2)})
#define DEELT (${DEELT.toFixed(2)})
layout(location=0) in vec3 p; layout(location=1) in vec3 n; layout(location=2) in vec3 verf;
uniform mat4 M,PV,L; out vec3 w,wn,eigen; out vec4 s;
uniform vec3 pasp[64]; uniform vec2 pasw[64], pass; uniform float pasn,pasb; uniform float tijd,soort,open; // open: hoe ver het gordijn opzij is; pas: kleine bijstelling in het fotobeeld; tijd: het gordijn beweegt licht
void main(){ vec4 q=M*vec4(p,1.); w=q.xyz; wn=mat3(M)*n; eigen=verf;
  if(soort>.2&&soort<.3){ vec3 g=q.xyz*vec3(47.,39.,43.); q.xz+=.0016*vec2(sin(g.y+g.z*1.3)+.6*sin(g.y*2.3+g.x),sin(g.y*1.1+g.x*1.2)+.6*sin(g.y*2.1-g.z)); } // met de hand gedraaid: nooit helemaal rond
  if(soort>4.5&&soort<5.5||soort>3.2&&soort<3.4){ if(soort>4.) eigen.x=p.x; if(open>0.){ // twee banen, met de ringen (soort 3.3) die over de draad meeschuiven. Wat al opzij is, ligt in dichte plooien; de rest hangt nog zoals op de foto. De onderkant komt iets later mee.
    float o=clamp(open*1.18-.18*(1.-p.y/7.4),0.,1.), c=.1; vec2 b=p.x<DEELT?vec2(GRENS,GRENS-DEELT):vec2(3.475,3.475-DEELT); float W=abs(b.y), d=abs(p.x-b.x), over=d-W*(1.-o);
    if(over>0.&&soort<4.) q.x+=(b.y<0.?-1.:1.)*over*(1.-c); else if(over>0.){ float a=.13*smoothstep(0.,.7,over), k=9.6; q.x+=(b.y<0.?-1.:1.)*over*(1.-c); q.z+=a*sin(p.x*k); wn=mix(wn,normalize(vec3(-a*k*cos(p.x*k)*2.2,wn.y,.55)),smoothstep(0.,.5,over)); } } w=q.xyz; }
  if(tijd>0.){ float v=1.-clamp(q.y/7.4,0.,1.); q.z+=v*v*(.022*sin(q.x*1.1+tijd*.7)+.012*sin(q.x*2.7-tijd*1.13)); wn.x-=v*v*(.024*cos(q.x*1.1+tijd*.7)+.032*cos(q.x*2.7-tijd*1.13)); }
  s=L*q; gl_Position=PV*q;
  if(pasn>0.){ vec2 d=vec2(0.); for(int i=0;i<int(pasn);i++){ vec3 e=q.xyz-pasp[i]; d+=pasw[i]*exp(-dot(e,e)*pasb); } gl_Position.xy+=d*pass*gl_Position.w; } }`;
const FS = `#version 300 es
precision highp float; precision highp sampler2DShadow;
in vec3 w,wn,eigen; in vec4 s; out vec4 uit;
uniform vec3 oog,kleur,zon; uniform float metaal,ruw,dekking,soort; uniform sampler2DShadow schaduw;
uniform sampler2D stof; // plooien en tekening van het gordijn, afgeleid uit de foto
uniform sampler2D smeed; // fijn smeedwerk: licht en donker in r, dekking in g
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
  if(soort>6.5){ float r=length(eigen.xy); uit=vec4(.10,.06,.03,dekking*.5*pow(max(0.,1.-r),1.6)); return; } // zachte schaduw onder een bezoeker
  vec3 b=soort>5.5?eigen*eigen:kleur, pw=fwidth(w); punt=min(max(pw.x,max(pw.y,pw.z)),.5);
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
  float open_=1.; if(soort>2.7&&soort<2.9){ vec2 k=texture(smeed,eigen.xy).rg; b*=pow(k.r/.86,1.7); open_=k.g; }
  if(soort>3.5&&soort<4.5){ // matglas met daglicht erachter: wolkig, met stof langs de roeden
    float wolk=glad(w.xz*.45)*.6+glad(w.xz*1.7+9.)*.3+glad(w.xz*7.)*.1; vec3 d=mix(vec3(.74,.77,.76),vec3(.95,.94,.89),smoothstep(.25,.7,wolk)); uit=vec4(d,1.); return; }
  float pluis=0.;
  if(soort>4.5&&soort<5.5){ // gordijn: de tekening uit de foto, een grove keperbinding en een zachte gloed langs de plooien
    vec2 u=vec2((eigen.x-(${DOEKMAAT.x0.toFixed(4)}))/${(DOEKMAAT.x1 - DOEKMAAT.x0).toFixed(4)},1.-w.y/${DOEKMAAT.h.toFixed(4)}); float t=texture(stof,vec2(u.x,.5+.5*clamp(u.y,.002,.998))).r-.5;
    b*=exp(t*1.75)*(.93+.14*glad(w.xy*vec2(1.1,.7)+3.));
    float dicht=1.-smoothstep(.0008,.004,punt); vec2 k=vec2(w.x,w.y)*620.; b*=1.+dicht*.16*(sin(k.x+k.y)*.6+sin(k.x*.5-k.y*1.5)*.4); b*=1.+.1*(glad(w.xy*vec2(210.,60.))-.5);
    pluis=pow(1.-abs(dot(N,V)),2.5); b+=vec3(.05,.016,.013)*pluis; }
  if(soort>5.5){ // kleding en huid: weefsel, een zachte gloed langs de rand
    b=mix(vec3(dot(b,vec3(.3,.59,.11))),b,.82); float huid=smoothstep(.12,.3,b.r-b.b)*step(.2,b.r), dicht=(1.-smoothstep(.0003,.0009,punt))*(1.-huid); b*=.95+.1*glad(vec2(w.x+w.z,w.y)*vec2(23.,9.)); b*=1.+dicht*.09*sin((w.x+w.z)*2600.)*sin(w.y*2600.); b+=b*.8*pow(1.-abs(dot(N,V)),3.)+.012; }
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
      N=deuk(N,w*21.,.11); N=deuk(N,w*85.,.05*(1.-smoothstep(.004,.02,punt)));
    } else { // verguld zink: hetzelfde kloppen schemert door het goud, met bruine aanslag en doffere plekken
      float hol=1.-smoothstep(-.8,.35,N.y), sleet=smoothstep(.5,.85,wolk);
      b*=.72+.46*wolk; b=mix(b,b*vec3(.58,.47,.36),clamp(.5*hol+.55*(1.-smoothstep(.2,.5,wolk)),0.,.8)); b=mix(b,vec3(.5,.42,.27),.16*sleet);
      mt=.82; R0=clamp(.34+.5*(wolk-.5),.16,.62);
      N=deuk(N,w*19.,.17); N=deuk(N,w*60.,.06);
    }
  } else if(soort>.2&&soort<.3){ // flessen van wit steengoed: gebroken wit, doffe glazuur, korrel, spikkels en een licht bobbelige huid
    vec3 k=pow(abs(normalize(wn)),vec3(4.)); k/=k.x+k.y+k.z; float fijn=1.-smoothstep(.0012,.006,punt), mid=1.-smoothstep(.004,.02,punt);
    #define DRIE(f) (k.x*glad(w.zy*f)+k.y*glad(w.xz*f+5.)+k.z*glad(w.xy*f+11.))
    float tint=DRIE(13.), wolk=DRIE(34.), korrel=DRIE(330.), grof=DRIE(120.), spik=DRIE(210.), draai=glad(vec2(w.y*190.,(w.x+w.z)*3.));
    bool wit=min(b.r,min(b.g,b.b))>.4;
    if(wit) b=mix(vec3(.50,.40,.255),vec3(.76,.65,.47),smoothstep(.15,.85,tint*.55+wolk*.45));
    else b*=.72+.42*wolk;
    b*=1.+mid*.22*(grof-.5)+fijn*.26*(korrel-.5)+mid*.08*(draai-.5);
    b=mix(b,vec3(.20,.13,.075),(wit?.3:.2)*mid*smoothstep(.80,.93,spik)); // ijzerspikkels in de klei
    b*=1.-.15*smoothstep(.58,.9,DRIE(21.)); // aanslag
    R0=clamp(.66+.3*(wolk-.5),.45,.9); N=deuk(N,w*30.,.16); N=deuk(N,w*110.,.15*mid); N=deuk(N,w*300.,.13*fijn);
  } else if(soort<.5){ // met de hand geschilderd: verf die niet overal even dik en even glanzend is
    vec3 k=pow(abs(normalize(wn)),vec3(4.)); k/=k.x+k.y+k.z; vec3 q=w*8.;
    float vlek=k.x*glad(q.zy)+k.y*glad(q.xz)+k.z*glad(q.xy), kwast=glad(vec2((w.x+w.z)*150.,w.y*11.))*(1.-k.y)+glad(vec2(w.x*150.,w.z*11.))*k.y;
    float fijn=1.-smoothstep(.0012,.006,punt), mid=1.-smoothstep(.004,.02,punt), korrel=k.x*glad(w.zy*260.)+k.y*glad(w.xz*260.)+k.z*glad(w.xy*260.), wolk=k.x*glad(w.zy*31.)+k.y*glad(w.xz*31.)+k.z*glad(w.xy*31.);
    b*=.80+.2*vlek+.16*(kwast-.3)*mid+.12*(wolk-.5)+.16*fijn*(korrel-.5); b=mix(b,vec3(dot(b,vec3(.33)))*vec3(1.1,1.,.85)+.012,.22*smoothstep(.5,.85,wolk)+.12*max(normalize(wn).y,0.)); // verschoten verf en stof
    R0=clamp(R0+.1+.3*(vlek-.5),.3,.97); N=deuk(N,w*20.,.13); N=deuk(N,w*90.,.09*mid);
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
  vec3 c=b*(1.-.6*mt)*(omg*bodem+vec3(1.5,1.38,1.2)*d*licht*.72+vec3(.2,.2,.23)*dd)+F*sp*d*licht*.7+(F+ran*(soort<.5&&mt<.1&&dekking>.95?.03:.12))*spiegel*(1.-R0)*(.35+.75*mt)*bodem;
  c*=.62; c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14); c=mix(vec3(dot(c,vec3(.3,.59,.11))),c,.86);
  float alfa=dekking*open_;
  if(soort<.5&&dekking>.6&&dekking<.9){ // glas: helder waar je er recht op kijkt, donker en dichter langs de randen, met een streep licht
    vec3 zicht=normalize(oog-w),nn=normalize(wn); float recht=abs(dot(nn,zicht)),rand=pow(1.-recht,1.6);
    c=c*mix(1.35,.45,rand)+vec3(.55,.6,.56)*pow(max(0.,dot(reflect(-zicht,nn),normalize(vec3(-.55,.35,.75)))),24.);
    alfa=mix(.64,.97,rand);
  }
  uit=vec4(pow(clamp(c,0.,1.),vec3(1./2.2)),alfa);
}`;
const FSs = `#version 300 es
precision mediump float; out vec4 u; void main(){u=vec4(1.);}`;

const FSl = `#version 300 es
precision highp float; uniform vec4 lijn; out vec4 u; void main(){u=lijn;}`;

// Krantenberichten, sterk vergroot op de muren. Een toevoeging, geen reconstructie van de zaal.
// Op datum. Rechts, voorbij de fontein, de berichten uit 1875; achter die van daarna; links de tekeningen en foto's; zo loopt de rij door.
// u loopt langs de muur van links naar rechts voor wie ervoor staat; muur: 0 rechts, 1 achter, 2 links.
const LIJST = .1, bordhoog = k => 180 + 58 * (k?.length > 2 ? k.length - 2 : 0); // een bordje met meer regels wordt hoger
function HANG(l, K) {
  const breed = 1.32, tussen = .18, smal = 1.04, hoekzuil = 1.5, g = l.filter(b => b.galerij), vorm = b => { const [w, h] = b.wandmaat || b.maat; return w / h }, deel = b => vorm(b) > 1.4 ? .74 : vorm(b) > 1 ? .88 : vorm(b) < .4 ? 1.24 : 1;
  const H = Math.min(2.9, (13.4 - .5 * (g.length - 1)) / g.reduce((t, b) => t + vorm(b) * deel(b), 0)); let v = -.75, muur = 0; // de rij begint naast de fontein; aan het eind van de rechtermuur blijft plaats over voor de doorgang
  return l.map((b, n) => {
    if (b.galerij && muur < 2) { muur = 2; v = Math.max(1.85, (K.z1 + 3.1 - g.reduce((t, b) => t + H * deel(b) * vorm(b), 0) - .5 * (g.length - 1)) / 2) }
    const maat = () => vorm(b) > 3 ? muur ? 1.9 : 2.9 : muur ? smal : breed; if (!b.galerij && !muur && v + maat() > DOORGANG.z - DOORGANG.b / 2 - .6) { muur = 1; v = hoekzuil + .3 }
    if (!b.galerij && muur === 1 && v + maat() > K.x1 - TRAP.zuil - .15 && v < K.x1 - TRAP.x0) v = K.x1 - TRAP.x0 + .18; // hier staat de trap
    if (!b.galerij && muur === 1 && v + maat() > K.x1 - K.x0 - hoekzuil - .25) v = Math.max(v, K.x1 - K.x0 - hoekzuil + .28); // in de hoeken staat een zuil: daar hangt niets achter
    const h = b.galerij ? H * deel(b) : maat() / vorm(b), w = h * vorm(b), y = Math.max(b.galerij ? 2.7 : 2.3, 1.25 + h / 2);
    const u = v, m = muur, p = (a, q, d = .02) => m === 2 ? [K.x0 + d, q, K.z1 - u - a] : m ? [K.x1 - u - a, q, K.z1 - d] : [K.x1 - d, q, u + a]; v += w + (b.galerij ? .5 : m ? tussen : .62);
    const vak = (x0, y0, x1, y1, d) => [p(x0, y1, d), p(x1, y1, d), p(x1, y0, d), p(x0, y0, d)], kb = b.artikel ? 1.7 : Math.min(w, 1.38), kt = y - h / 2 - .4 + Math.min(w, 1.38) * .18;
    return { ...b, muur, w, h, u, y, p, midden: p(w / 2, y), hoeken: vak(0, y - h / 2, w, y + h / 2, .02), kaartje: vak((w - kb) / 2, kt - kb * bordhoog(b.kaart) / 1000, (w + kb) / 2, kt, .02) };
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
  const maakProg = (v, f) => { const p = gl.createProgram(); for (const [t, b] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const s = gl.createShader(t); gl.shaderSource(s, b); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s)); gl.attachShader(p, s) } gl.linkProgram(p); const u = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const n = gl.getActiveUniform(p, i).name; u[n.replace('[0]', '')] = gl.getUniformLocation(p, n) } return { p, u } };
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
  const top = new Float32Array(g.nodes[0].matrix), steengoed = /^(ring_[ab]_|blad_(lv|rv|la|ra)_|kastfles_)(?!.*glas)/;
  const dingen = g.nodes.slice(1).map(k => ({ ...vorm[k.mesh], V: vorm[k.mesh], M: maal(top, k.matrix), naam: k.name, deel: deel(k.name), plek: k.matrix.slice(12, 15), ...(steengoed.test(k.name) ? { soort: .25 } : {}) }));
  { // de vrouw van de ontwerptekening, fijner uitgewerkt dan in het printmodel; zelfde plek en lengte. De assen zijn die van het model: z omhoog.
    const d = dingen.find(d => /dame/.test(d.naam)); if (d) {
      const { P, K: kl, I } = dame(), n = P.length / 6, S = 1.7, h = Math.PI / 2, c = Math.cos(h), q = Math.sin(h), plek = new Int16Array(n * 4), N = new Int8Array(n * 4), F = new Uint8Array(n * 4), tr = (a, i) => { const x = a[i] * c + a[i + 2] * q, z = a[i + 2] * c - a[i] * q; return [x, -z, a[i + 1]] }, min = [9, 9, 9], max = [-9, -9, -9];
      for (let i = 0; i < n; i++) { const p = tr(P, i * 6).map(v => v / S), m = tr(P, i * 6 + 3); for (let k = 0; k < 3; k++) { plek[i * 4 + k] = Math.round(p[k] * 32767); N[i * 4 + k] = Math.round(m[k] * 127); F[i * 4 + k] = Math.round(Math.sqrt(Math.max(0, Math.min(1, kl[i * 3 + k]))) * 255); min[k] = Math.min(min[k], p[k]); max[k] = Math.max(max[k], p[k]) } }
      const vao = gl.createVertexArray(), Ix = new Uint32Array(I); gl.bindVertexArray(vao); [[plek, gl.SHORT, 8], [N, gl.BYTE, 4], [F, gl.UNSIGNED_BYTE, 4]].forEach(([a, t, st], i) => { gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, a, gl.STATIC_DRAW); gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 3, t, true, st, 0) }); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, Ix, gl.STATIC_DRAW); gl.bindVertexArray(null);
      const V = { vao, lees: () => [plek, Ix], doos: [min, max], stap: 8, n: I.length, t: gl.UNSIGNED_INT, kleur: [.9, .87, .8], dekking: 1, metaal: 0, ruw: .85, soort: 6, dubbel: true }; vorm.push(V); Object.assign(d, V, { V, M: new Float32Array([S, 0, 0, 0, 0, 0, -S, 0, 0, S, 0, 0, d.M[12], 0, d.M[14], 1]) });
    }
  }
  const maat = top[0]; for (const d of dingen) { const [x, y, z] = schuif(d.naam, d.plek); d.M0 = d.M.slice(); d.weg = [x * maat, z * maat, -y * maat] }
  const zicht = { stijl: 'dekkend', uiteen: 0, doel: 0, get deuren() { return deur.open } };
  const deur = maakDeurtjes(dingen, maat), hoort = (d, g) => d.deel === g || (/^deur_/.test(g) && /^(kastje|wand)_/.test(d.deel) && d.deel.endsWith(g.slice(4))); // bij een deurtje horen de wand eromheen en het kastje erachter

  // ---------- de zaal
  const zaal = [], een = new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]);
  const lin = h => [1, 3, 5].map(i => (parseInt(h.slice(i, i + 2), 16) / 255) ** 2.2);
  // Hoogtes van plint, fries, lijsten en gewelf zoals ze met de camerastand uit de foto volgen: [getekend, gemeten]. Ertussen loopt het recht door.
  const HOOGTES = [[0, 0], [.13, .1], [.545, .36], [.592, .415], [.65, .503], [.685, .568], [.71, .6], [1.1, 1.1], [4.7, 4.7], [5.435, 5.305], [5.54, 5.36], [5.63, 5.385], [5.9, 5.68], [5.97, 5.73], [6.053, 5.86], [6.115, 5.895], [6.2, 6.19], [7.69, 7.67], [16, 15.75]];
  const hoogte = y => { let i = 1; while (i < HOOGTES.length - 1 && y > HOOGTES[i][0]) i++; const [a, b] = [HOOGTES[i - 1], HOOGTES[i]]; return b[1] + (a[1] - b[1]) * (b[0] - y) / (b[0] - a[0]) };
  function vlak(tris, kleur, soort = 3, ruw = .85, extra = {}) {
    const P = new Float32Array(tris.flat(2)); if (!extra.vast) for (let i = 1; i < P.length; i += 3) P[i] = hoogte(P[i]);
    const N = new Float32Array(P.length);
    if (extra.N) N.set(extra.N.flat(2)); else for (let i = 0; i < P.length; i += 9) { const a = [...P.slice(i, i + 3)], b = [...P.slice(i + 3, i + 6)], c = [...P.slice(i + 6, i + 9)], n = norm(kruis(vmin(b, a), vmin(c, a))); if (!n[0] && !n[1] && !n[2]) n[1] = 1; for (let j = 0; j < 9; j++) N[i + j] = n[j % 3] }
    const vao = gl.createVertexArray(); gl.bindVertexArray(vao);
    [P, N].forEach((d, i) => { gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, d, gl.STATIC_DRAW); gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 3, gl.FLOAT, false, 0, 0) });
    if (extra.UV) { gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(extra.UV.flat(2)), gl.STATIC_DRAW); gl.enableVertexAttribArray(2); gl.vertexAttribPointer(2, 3, gl.FLOAT, false, 0, 0); extra = { ...extra, UV: null } }
    const doos = [[9e9, 9e9, 9e9], [-9e9, -9e9, -9e9]]; for (let i = 0; i < P.length; i++) { const k = i % 3; if (P[i] < doos[0][k]) doos[0][k] = P[i]; if (P[i] > doos[1][k]) doos[1][k] = P[i] }
    const o = { vao, doos, n: P.length / 3, t: 0, kleur: lin(kleur), dekking: 1, metaal: 0, ruw, soort, M: een, ...extra }; zaal.push(o); return o;
  }
  const vier = (a, b, c, d) => [[a, b, c], [a, c, d]], K = KAMER;
  vlak(vier([K.x0, 0, K.z1], [K.x1, 0, K.z1], [K.x1, 0, K.z0], [K.x0, 0, K.z0]), '#a18a69', 1, .8);
  const wand = '#a58d70', wit = '#e6dcc8';
  // Alleen het stuk rechts tot BRON_TOT heeft de gestukte kroonlijst van de foto. De rest is een vlakke muur met lambrisering achter het ijzerwerk van paleis.js.
  const dl = DOORGANG.z - DOORGANG.b / 2, dr = DOORGANG.z + DOORGANG.b / 2, HOOGWAND = BOGENLIJST + .15;
  const muren = [[[K.x1, K.z0], [K.x1, BRON_TOT], true], [[K.x1, BRON_TOT], [K.x1, dl]], [[K.x1, dr], [K.x1, K.z1]], [[K.x0, K.z1], [K.x0, K.z0]], [[K.x0, K.z0], [K.x1, K.z0]], [[K.x1, K.z1], [K.x0, K.z1]]];
  // doorsnede van plint, fries, kroonlijst en gewelf: [afstand tot de muur, hoogte]
  const lijst = [[[.17, 0], [.17, .1], [.155, .115], [.155, .13], [.12, .135], [.12, .545], [.135, .55], [.14, .575], [.125, .585], [.125, .6], [.155, .625], [.17, .65], [.17, .685], [.15, .71], [0, .71]], [[0, 5.45], [.06, 5.45], [.06, 5.54], [.03, 5.57], [.03, 5.97], [.07, 5.97], [.09, 6.03], [.1, 6.035], [.1, 6.05], [.13, 6.07], [.14, 6.1], [.115, 6.105], [.115, 6.125], [.16, 6.14], [.19, 6.16], [.19, 6.2], [0, 6.2]],
        // zware sierlijst waar het gewelf eindigt; op de foto zit hier een band met bladwerk
    [[.85, 7.69], [.8, 7.72], [.8, 7.78], [.9, 7.86], [.9, 7.92], [.84, 7.95], [.84, 8.04], [.95, 8.12], [.95, 8.4], [1.02, 8.44], [1.02, 8.52], [1.1, 8.58], [1.1, 8.7]]];
  // Boven de sierlijst: een schuin veld met panelen en een tweede lijst, daarop het tongewelf. Maten teruggerekend uit de foto.
  lijst.push([[1.1, 8.7], [1.12, 8.76], [1.24, 8.76], [1.26, 8.82]], [[1.26, 8.82], [1.5, 9.26]], [[1.5, 9.26], [1.5, 9.31], [1.55, 9.32], [1.6, 9.37], [1.61, 9.43], [1.68, 9.45]]);
  for (const [a, b, bron] of muren) {
    const r = norm([b[0] - a[0], 0, b[1] - a[1]]), n = [r[2], 0, -r[0]], naarBinnen = punt(n, [(K.x0 + K.x1) / 2 - a[0], 0, (K.z0 + K.z1) / 2 - a[1]]) > 0 ? n : n.map(v => -v);
    const q = (e, [u, y]) => [e[0] + naarBinnen[0] * u, y, e[1] + naarBinnen[2] * u];
    { const y = bron ? 6.2 : 5.5, W = (l, h) => vier(q(a, [0, l]), q(b, [0, l]), q(b, [0, h]), q(a, [0, h])); vlak(W(0, y), wand, 2); vlak(W(y, HOOGWAND), '#dccfb6', 3, .95) } // achter de galerij is de muur glad en licht, zoals op de foto's uit 1864
    const t = [], lam = [], hoog = [], F = {}; // hoog: wat boven de fries zit
    for (const l of bron ? lijst : [lijst[0]]) for (let i = 1; i < l.length; i++) (l === lijst[0] ? lam : l === lijst[1] ? t : hoog).push(...vier(q(a, l[i - 1]), q(b, l[i - 1]), q(b, l[i]), q(a, l[i])));
    if (bron) { // het eind van de kroonlijst, waar de galerij begint: dicht gestukt tot aan de muur
      const rand = [...lijst[1]]; for (let i = 0; i <= 12; i++) { const h = i / 12 * Math.PI / 2; rand.push([.85 * (1 - Math.cos(h)), 6.2 + 1.49 * Math.sin(h)]) } for (const l of lijst.slice(2)) rand.push(...l);
      for (let i = 1; i < rand.length; i++) if (rand[i][1] > rand[i - 1][1]) (rand[i][1] > 6.2 ? hoog : t).push(...vier(q(b, [0, rand[i - 1][1]]), q(b, rand[i - 1]), q(b, rand[i]), q(b, [0, rand[i][1]]))); hoog.push(...vier(q(b, [0, 9.4]), q(b, [1.5, 9.4]), q(b, [1.5, BOGENLIJST]), q(b, [0, BOGENLIJST]))) }
    if (t.length) vlak(t, wit); if (hoog.length) vlak(hoog, wit, 3, .85, F); vlak(lam, '#c3ae8b'); // op de foto heeft de lambrisering bijna de toon van de wand, met een lichtere bovenrand
    if (bron) { // de holle overgang van muur naar gewelf: glad gestukt, dus met doorlopende normalen
      const c = i => { const a = i / 24 * Math.PI / 2; return [[.85 * (1 - Math.cos(a)), 6.2 + 1.49 * Math.sin(a)], norm([naarBinnen[0] * Math.cos(a) / .85, -Math.sin(a) / 1.49, naarBinnen[2] * Math.cos(a) / .85])] }, k = [], N = [];
      for (let i = 0; i < 24; i++) { const [A, m] = c(i), [B, o] = c(i + 1); k.push(...vier(q(a, A), q(b, A), q(b, B), q(a, B))); N.push([m, m, o], [m, o, o]) } vlak(k, '#dccfb4', 3, .95, { N, ...F });
    }
    // velden in de fries
    const len = Math.hypot(b[0] - a[0], b[1] - a[1]), v = [], st = 1.88, e = s => [a[0] + r[0] * s, a[1] + r[2] * s];
    // De stijlen staan om de 1,88 m. Rechts liggen er twee vast: op de foto staan ze bij z = -1,28 en z = 0,60.
    const eerst = bron ? (.6 - a[1]) % st : (len % st) / 2 || st, stijlen = []; for (let s = eerst; s < len; s += st) stijlen.push(s);
    const grens = [0, ...stijlen, len], schot = [], bies = [], naad = [], haak = [];
    for (let i = 1; i < grens.length; i++) {
      const s0 = grens[i - 1] + .06, s1 = grens[i] - .06; if (s1 - s0 < .2) continue;
      if (bron) v.push(...vier(q(e(s0), [.034, 5.63]), q(e(s1), [.034, 5.63]), q(e(s1), [.034, 5.9]), q(e(s0), [.034, 5.9])));
      // paneel in de lambrisering met een dubbele bies; op de foto is een zo'n omlijsting te zien, de rest is herhaald
      if (s1 - s0 < .7) continue; const l0 = s0 + .06, l1 = s1 - .06, y0 = .19, y1 = .49, hk = (d, u) => [[l0 + d, y0 + d], [l1 - d, y0 + d], [l1 - d, y1 - d], [l0 + d, y1 - d]].map(([s, y]) => q(e(s), [u, y]));
      schot.push(...vier(...hk(.045, .1215)));
      for (const [d0, u0, d1, u1] of [[0, .12, .012, .14], [.012, .14, .03, .137], [.03, .137, .045, .121], [.075, .1215, .082, .129], [.082, .129, .09, .1215]]) { const A = hk(d0, u0), B = hk(d1, u1); for (let k = 0; k < 4; k++) bies.push(...vier(A[k], A[(k + 1) % 4], B[(k + 1) % 4], B[k])) }
    }
    for (const [y, u, h] of [[5.435, .008, .03], [6.053, .117, .012], [6.115, .13, .014], [.592, .127, .012], [.13, .157, .01]]) if (bron || y < 1) naad.push(...vier(q(a, [u, y - h / 2]), q(b, [u, y - h / 2]), q(b, [u, y + h / 2]), q(a, [u, y + h / 2]))); // schaduwnaden
    if (bron) for (const s of stijlen) for (const [y, u] of [[5.5, .075], [6.12, .2]]) haak.push(...vier(q(e(s - .012), [u, y - .06]), q(e(s + .012), [u, y - .06]), q(e(s + .012), [u, y + .03]), q(e(s - .012), [u, y + .03])), ...vier(q(e(s - .012), [u, y - .06]), q(e(s + .03), [u + .02, y - .075]), q(e(s + .03), [u + .02, y - .05]), q(e(s - .012), [u, y - .04])));
    vlak(schot, '#b7a27e'); vlak(bies, '#cbb894'); vlak(naad, '#6f5c44'); if (!bron) continue; vlak(haak, '#3c2c1e', 3, .5);
    vlak(v, '#c9bb9d');
    // reliëf op de sierlijst: kralen, bladeren, een koordband en een tandlijst; daarboven panelen
    const R = [], pl = (l, d, y) => q([a[0] + r[0] * l, a[1] + r[2] * l], [d, y]), herhaal = (stap, f) => { const n = Math.floor(len / stap); for (let i = 0; i < n; i++) f((i + .5) * len / n) };
    const punt4 = (A, B, C, D, T) => R.push([A, B, T], [B, C, T], [C, D, T], [D, A, T]);
    herhaal(.1, l => punt4(pl(l - .035, .835, 7.7), pl(l, .87, 7.665), pl(l + .035, .835, 7.7), pl(l, .81, 7.735), pl(l, .875, 7.71)));
    herhaal(.19, l => { for (const k of [-.045, .045]) punt4(pl(l + k * 2.1, .865, 7.72), pl(l + k * .1, .87, 7.8), pl(l + k * .7, .865, 7.92), pl(l + k * 2, .865, 7.84), pl(l + k, .93, 7.83)) });
    herhaal(.15, l => { punt4(pl(l - .075, .92, 8.14), pl(l + .02, .92, 8.14), pl(l + .075, .96, 8.36), pl(l - .02, .96, 8.36), pl(l, 1, 8.24)) });
    herhaal(.15, l => { const x0 = l - .045, x1 = l + .045, o = [[1.13, 8.76], [1.13, 8.7], [1.21, 8.7], [1.21, 8.76]]; for (let i = 1; i < 4; i++) R.push(...vier(pl(x0, ...o[i - 1]), pl(x1, ...o[i - 1]), pl(x1, ...o[i]), pl(x0, ...o[i]))); for (const x of [x0, x1]) R.push(...vier(...o.map(q => pl(x, ...q)))) });
    vlak(R, '#ded2b8', 3, .85, F);
    const veld = [], rand = [], S = (t, uit) => [1.26 + .24 * t - .88 * uit, 8.82 + .44 * t + .48 * uit].map((v, i) => i ? v - .96 * uit : v + 1.76 * uit); // schuin vlak; uit: naar de zaal toe
    { const m2 = Math.round(len / 2.4), st2 = len / m2; for (let i = 0; i < m2; i++) { const a0 = i * st2 + .3, a1 = (i + 1) * st2 - .3; veld.push(...vier(pl(a0, ...S(.2, .012)), pl(a1, ...S(.2, .012)), pl(a1, ...S(.8, .012)), pl(a0, ...S(.8, .012))));
      for (const [x0, t0, x1, t1] of [[a0 - .04, .12, a1 + .04, .2], [a0 - .04, .8, a1 + .04, .88], [a0 - .04, .12, a0, .88], [a1, .12, a1 + .04, .88]]) rand.push(...vier(pl(x0, ...S(t0, .03)), pl(x1, ...S(t0, .03)), pl(x1, ...S(t1, .03)), pl(x0, ...S(t1, .03)))) } }
    vlak(veld, '#cdbf9f', 3, .85, F); vlak(rand, wit, 3, .85, F);
  }
  { // achter het gordijn: het gestukte gewelf en de gordelboog met ronde velden die op de foto boven het doek uitkomen. Het loopt tot EIND; daar sluit een muur aan op het hoge glazen dak uit paleis.js.
    // Op de foto is alleen de rechterhelft te zien. De linkerhelft is gespiegeld, en de muur bij EIND is ingevuld.
    const cx = (K.x0 + K.x1) / 2, cy = 7.8, R = Math.hypot(K.x1 - 1.68 - cx, 9.45 - cy), h0 = Math.asin((9.45 - cy) / R), za = K.z0 + 1.68, zb = K.z1 - 1.68, BRONVAK = [za, EIND, 1], hoek = t => h0 + (Math.PI - 2 * h0) * t, op = (rad, h, z) => [cx + rad * Math.cos(h), cy + rad * Math.sin(h), z];
    const N = 48, dak = [], n = [], bogen = [], schijf = [], strook = (l, r0, z0, r1, z1, a = 0, b = 1, m = N) => { for (let i = 0; i < m; i++) { const p = hoek(a + (b - a) * i / m), q = hoek(a + (b - a) * (i + 1) / m); l.push(...vier(op(r0, p, z0), op(r0, q, z0), op(r1, q, z1), op(r1, p, z1))) } };
    for (let i = 0; i < N; i++) { const p = hoek(i / N * BRONVAK[2]), q = hoek((i + 1) / N * BRONVAK[2]), a = [-Math.cos(p), -Math.sin(p), 0], b = [-Math.cos(q), -Math.sin(q), 0]; dak.push(...vier(op(R - .03, p, za), op(R - .03, p, BRONVAK[1]), op(R - .03, q, BRONVAK[1]), op(R - .03, q, za))); n.push([a, a, b], [a, b, b]) }
    vlak(dak, '#e9dfca', 3, .85, { N: n });
    { const z = za + .25, q = [], y = BOGENLIJST - .02, s = Math.asin((y - cy) / R), H = i => s + (Math.PI - 2 * s) * i / N; for (let i = 0; i < N; i++) q.push([[cx, y, z], op(R, H(i), z), op(R, H(i + 1), z)]); vlak(q, '#e9dfca', 3, .85); const x = op(R, s, z)[0] - cx; vlak([[.05, 0, .16], [.09, .16, .24]].flatMap(([d, a, b]) => [...vier([cx - x, y + a, z + d], [cx + x, y + a, z + d], [cx + x, y + b, z + d], [cx - x, y + b, z + d]), ...vier([cx - x, y + a, z - .2], [cx + x, y + a, z - .2], [cx + x, y + a, z + d], [cx - x, y + a, z + d])]), wit) } // de muur boven de galerij
    { // de muur tussen het lage gewelf en het hoge dak, met lijsten langs de boog
      const q = [], dy = DAKVOET - 9.45, hoogte = h => { const e = Math.abs(h - Math.PI / 2), r = (e < .4 ? R / Math.cos(.4 - e) : R) + .02, p = op(r, h, EIND); return [p[0], p[1] + dy, p[2]] };
      for (let i = 0; i < N; i++) { const a = hoek(i / N), b = hoek((i + 1) / N); q.push(...vier(op(R - .03, a, EIND), op(R - .03, b, EIND), hoogte(b), hoogte(a))) }
      for (const k of [-1, 1]) { const x = cx + k * R * Math.cos(h0); q.push(...vier([x, 9.4, EIND], [x + k * .7, 9.4, EIND], [x + k * .7, DAKVOET + .1, EIND], [x, DAKVOET + .1, EIND])) } vlak(q, '#e6dbc5', 3, .85);
      for (const [a, b, u] of [[-.03, .16, .1], [.16, .22, .05], [.62, .68, .05], [.68, .76, .08]]) { const v = EIND + u; strook(bogen, R + a, v, R + b, v); strook(bogen, R + a, EIND, R + a, v); strook(bogen, R + b, EIND, R + b, v) }
    }
    for (const z of [-7]) {
      const r0 = R - 1.46, d = .14; strook(bogen, r0, z - d, r0, z + d);
      for (const k of [1, -1]) { // kraagsteen onder de boog: niet op de foto te zien, hier ingevuld
        const x0 = cx + k * r0 * Math.cos(h0), y0 = cy + r0 * Math.sin(h0), xw = cx + k * (cx - K.x0 - 1.6), hoekpunt = [cx + k * R * Math.cos(h0), 9.45], T = [[x0, y0]];
        for (let i = 0; i <= 10; i++) { const h = i / 20 * Math.PI; T.push([x0 + (xw - x0) * (1 - Math.cos(h)), y0 - .06 + (9.3 - y0) * (1 - Math.cos(h)) - .22 * Math.sin(2 * h)]) }
        for (let i = 1; i < T.length; i++) { const [A, B] = [T[i - 1], T[i]]; bogen.push(...vier([...A, z - d], [...B, z - d], [...B, z + d], [...A, z + d])); for (const w of [z - d, z + d]) bogen.push([[...hoekpunt, w], [...A, w], [...B, w]]) }
        for (const w of [z - d, z + d]) bogen.push([[...hoekpunt, w], [...T[0], w], [cx + k * R * Math.cos(h0 + .02), cy + R * Math.sin(h0 + .02), w]]);
      }
      for (const k of [-1, 1]) {
        const v = z + k * d, u = v + k * .05; strook(bogen, r0, v, R, v); // voorvlak met een bies langs beide randen
        for (const [a, b] of [[r0, r0 + .1], [R - .5, R - .42], [R - .36, R - .3], [R - .16, R]]) { strook(bogen, a, u, b, u); strook(bogen, a, v, a, u); strook(bogen, b, v, b, u) }
        const m = r0 + .52, straal = .345, aantal = Math.round(m * (Math.PI - 2 * h0) / .71);
        for (let i = 0; i < aantal; i++) {
          const h = hoek((i + .1) / aantal), M = op(m, h, v), P = (q, e, w) => [M[0] + q * Math.cos(e), M[1] + q * Math.sin(e), w];
          for (let j = 0; j < 20; j++) { const a = j / 20 * 2 * Math.PI, b = (j + 1) / 20 * 2 * Math.PI, w = v + k * .06; bogen.push(...vier(P(straal, a, v), P(straal, b, v), P(straal - .035, b, w), P(straal - .035, a, w)), ...vier(P(straal - .035, a, w), P(straal - .035, b, w), P(straal - .08, b, v + k * .01), P(straal - .08, a, v + k * .01))); schijf.push([P(0, 0, v + k * .02), P(straal - .08, a, v + k * .01), P(straal - .08, b, v + k * .01)]) }
        }
      }
    }
    vlak(bogen, wit, 3, .85); vlak(schijf, '#cfc09f', 3, .85);
  }
  { // de muur boven en naast de doorgang
    const { z, b, h } = DOORGANG, r = b / 2, p = (y, s) => [K.x1, y, z + s], w = [...vier(p(h + r, -r), p(h + r, r), p(5.5, r), p(5.5, -r))], N = 16; vlak(vier(p(5.5, -r), p(5.5, r), p(HOOGWAND, r), p(HOOGWAND, -r)), '#dccfb6', 3, .95);
    for (let i = 0; i < N; i++) { const a = i / N * Math.PI, c = (i + 1) / N * Math.PI; w.push(...vier(p(h + r * Math.sin(a), r * Math.cos(a)), p(h + r * Math.sin(c), r * Math.cos(c)), p(h + r, r * Math.cos(c)), p(h + r, r * Math.cos(a)))) } vlak(w, wand, 2);
  }
  { // lichte band op de muur naast het gordijn, die met de holle overgang mee omhoog loopt; plek en breedte volgen uit de foto
    const t = [], hoog = [], z0 = -2.38, z1 = -2.23, l = [[0, .72], [0, 5.44]]; for (let i = 0; i <= 14; i++) { const a = i / 14 * Math.PI / 2; l.push([.85 * (1 - Math.cos(a)), 6.2 + 1.49 * Math.sin(a), Math.cos(a), Math.sin(a)]) }
    const uit = ([u, y, c = 1, d = 0], e) => [K.x1 - u - e * c, y - e * d]; for (let i = 1; i < l.length; i++) { const dik = q => .04 + .11 * (q[2] ?? 1) * (q[3] ?? 0), A = uit(l[i - 1], dik(l[i - 1])), B = uit(l[i], dik(l[i])), C = uit(l[i - 1], 0), D = uit(l[i], 0), w = i > 1 ? hoog : t; w.push(...vier([...A, z0], [...A, z1], [...B, z1], [...B, z0])); for (const z of [z0, z1]) w.push(...vier([...A, z], [...B, z], [...D, z], [...C, z])) }
    vlak(t, '#f6efe0'); vlak(hoog, '#f6efe0', 3, .85);
  }
  // Gordijn: plooien, bovenrand en stof komen uit de foto (scripts/website/maak_gordijn.py). Links van de foto gaan ze gespiegeld verder.
  const gordijn = await (async () => {
    const { x0, x1, h, z, rand } = DOEKMAAT, van = x1, nx = 689, na = 380, ny = 26, bol = (x, y) => klem(-(x + .55) * .25, 0, .55 - .16 * Math.sin((x + 2.7) * .8) * (x < -2.7)) * klem(1 - y / 7.5, 0, 1) ** 2;
    let R = null, B = 0, H = 0; const stof = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, stof); gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, 1, 1, 0, gl.RED, gl.UNSIGNED_BYTE, new Uint8Array([128]));
    try {
      const im = new Image(); im.src = new URL('./beelden/gordijn.jpg', import.meta.url); await im.decode(); B = im.naturalWidth; H = im.naturalHeight / 2;
      const c = document.createElement('canvas'); c.width = B; c.height = H * 2; const k = c.getContext('2d', { willReadFrequently: true }); k.drawImage(im, 0, 0); const d = k.getImageData(0, 0, B, H).data; R = new Float32Array(B * H); for (let i = 0; i < R.length; i++) R[i] = d[i * 4] / 127.5 - 1;
      gl.bindTexture(gl.TEXTURE_2D, stof); gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, gl.RED, gl.UNSIGNED_BYTE, im); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.MIRRORED_REPEAT); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    } catch (e) { console.warn('gordijn zonder plooien', e) }
    const spiegel = u => { u = Math.abs(u) % 2; return u > 1 ? 2 - u : u }, relief = (x, y) => { if (!R) return .08 * Math.sin(x * 14); const u = spiegel((x - x0) / (x1 - x0)) * (B - 1), v = klem(1 - y / h, 0, 1) * (H - 1), i = Math.min(B - 2, u | 0), j = Math.min(H - 2, v | 0), f = u - i, g = v - j, q = j * B + i; return (R[q] * (1 - f) + R[q + 1] * f) * (1 - g) + (R[q + B] * (1 - f) + R[q + B + 1] * f) * g };
    const top = x => { if (x > x0) { const u = (x - x0) / (x1 - x0) * (rand.length - 1), i = Math.min(rand.length - 2, u | 0); return rand[i] + (rand[i + 1] - rand[i]) * (u - i) } const u = spiegel((x - x0) / (x1 - x0)) * .8 * (rand.length - 1), i = u | 0; return rand[i] + (rand[i + 1] - rand[i]) * (u - i) };
    const diepte = (x, y) => z + bol(x, y) + .1 * relief(x, y), P = [], Q = [], N = [], t = [], n2 = [];
    for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) { const g = j / ny * 7.4, r = klem(3.475 - (g - 1.6) * .034, 3.355, 3.475), x = i < na ? r + (DEELT + 1e-5 - r) * i / (na - 1) : DEELT - 1e-5 + (GRENS - DEELT) * (i - na) / (nx - na), y = .012 + (top(x) - .012) * j / ny, e = .012; P.push([x, y, diepte(x, y)]); N.push(norm([-(diepte(x + e, y) - diepte(x - e, y)) / (2 * e), -(diepte(x, y + e) - diepte(x, y - e)) / (2 * e), 1])) }
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { if (i === na - 1) continue; const a = j * (nx + 1) + i, b = a + 1, c = a + nx + 1, d = c + 1; t.push([P[a], P[b], P[d]], [P[a], P[d], P[c]]); n2.push([N[a], N[b], N[d]], [N[a], N[d], N[c]]) }
    { // de draad van muur tot muur, met koperen ringen en koordjes. Verzonnen: op de foto is niet te zien waar het doek aan hing. In het fotobeeld blijft hij daarom weg.
      const koker = (p, q, r, m = 8) => { const as = norm(vmin(q, p)), u = norm(kruis(as, Math.abs(as[1]) > .9 ? [1, 0, 0] : [0, 1, 0])), w = kruis(as, u), op = (b, h) => b.map((c, i) => c + r * (u[i] * Math.cos(h) + w[i] * Math.sin(h))), l = []; for (let i = 0; i < m; i++) { const a = i / m * 2 * Math.PI, b = (i + 1) / m * 2 * Math.PI; l.push(...vier(op(p, a), op(p, b), op(q, b), op(q, a))) } return l };
      vlak(koker([K.x0, DRAAD, z], [K.x1, DRAAD, z], .014), '#57504a', 3, .5, { nietFoto: true });
      vlak([[K.x0, 1], [K.x1, -1]].flatMap(([x, k]) => [...koker([x, DRAAD, z], [x + k * .03, DRAAD, z], .11, 16), ...koker([x, DRAAD, z], [x + k * .14, DRAAD, z], .035, 10), ...Array.from({ length: 16 }, (_, i) => [[x + k * .03, DRAAD, z], ...[i, i + 1].map(j => [x + k * .03, DRAAD + .11 * Math.cos(j * Math.PI / 8), z + .11 * Math.sin(j * Math.PI / 8)])])]), '#a8823a', 3, .5, { nietFoto: true });
      const ring = [], koord = []; for (let n = Math.ceil((GRENS + .03) / PLOOI); n * PLOOI < 3.36; n++) { const x = n * PLOOI, r = .042, Y = DRAAD - r + .014, op = a => [x, Y + r * Math.cos(a), z + r * Math.sin(a)]; for (let i = 0; i < 10; i++) ring.push(...koker(op(i * Math.PI / 5), op((i + 1) * Math.PI / 5), .009, 5)); const h = top(x); koord.push(...koker([x, Y - r, z], [x, h - .02, diepte(x, h)], .008, 5)) }
      vlak(ring, '#b98f3f', 3.3, .45, { nietFoto: true }); vlak(koord, '#6d3a30', 3.3, .8, { nietFoto: true });
    }
    return Object.assign(vlak(t, '#5e2722', 5, 1, { N: n2, vast: true }), { stof });
  })(); zaal.pop(); // het gordijn wordt apart getekend: het vervaagt als de kijker er vlakbij of erachter komt
  const gordijnstand = { nu: 0, doel: 0 }, doekOpen = () => { const t = gordijnstand.nu; return s.wijze === 'foto' || s.wijze === 'rond' ? 0 : t * t * (3 - 2 * t) }; // in het fotobeeld hangt het altijd dicht
  const doekDicht = z => { const t = klem((z - DOEK - .15) / .8, 0, 1); return s.wijze === 'foto' ? 1 : t * t * (3 - 2 * t) };

  // ---------- schaduw: één keer tekenen; in het fotobeeld zonder de vrouw
  const zon = norm([-.52, .78, .62]), L = maal(vlakbeeld(5.2, 1, 24), kijk(zon.map((v, i) => v * 12 + [0, 1.6, 0][i]), [0, 1.6, 0]));
  function kaartje(maat) {
    const st = gl.createTexture(), fb = gl.createFramebuffer(); maat = Math.min(maat, gl.getParameter(gl.MAX_TEXTURE_SIZE));
    gl.bindTexture(gl.TEXTURE_2D, st); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.DEPTH_COMPONENT24, maat, maat);
    for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
    gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, st, 0); gl.drawBuffers([gl.NONE]); return { st, fb, maat };
  }
  // De krantenberichten hangen op volgorde langs de rechtermuur en de achtermuur; het ijzerwerk van het Paleis komt eromheen. hoeken: linksboven, rechtsboven, rechtsonder, linksonder.
  const bladen = HANG(opties.berichten || [], K), prent = maakProg(VSa, FSa), { palen, vlaggen, DEK, LIJN, KAP, PLAAT, NOKVOET } = bouwPaleis({ vlak, vier, K, bladen }), smeed = gl.createTexture();
  { const t = smeedwerk(nokmaat(K)), fijn = gl.getExtension('EXT_texture_filter_anisotropic'); gl.bindTexture(gl.TEXTURE_2D, smeed); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RG8, t.b, t.h, 0, gl.RG, gl.UNSIGNED_BYTE, t.data); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAX_LEVEL, 5); if (fijn) gl.texParameteri(gl.TEXTURE_2D, fijn.TEXTURE_MAX_ANISOTROPY_EXT, 8) }
  // houten lijst met een gouden bies, in verstek; [afstand tot het papier, diepte]
  for (const m of [0, 1, 2]) for (const [prof, kleur, ruw, metaal] of [[[[LIJST, 0], [LIJST, .05], [.075, .075], [.035, .06], [.025, .045]], '#4a2c1a', .45, 0], [[[.025, .045], [.012, .05], [0, .03], [0, .012]], '#c79a3c', .35, .8]]) {
    const t = []; for (const b of bladen) if (b.muur === m) for (let i = 1; i < prof.length; i++) {
      const ring = ([r, d]) => [[-r, b.y + b.h / 2 + r], [b.w + r, b.y + b.h / 2 + r], [b.w + r, b.y - b.h / 2 - r], [-r, b.y - b.h / 2 - r]].map(q => b.p(...q, d)), A = ring(prof[i - 1]), B = ring(prof[i]);
      for (let k = 0; k < 4; k++) t.push(...vier(A[k], A[(k + 1) % 4], B[(k + 1) % 4], B[k]));
    }
    if (t.length) vlak(t, kleur, 0, ruw, { metaal, omlijst: true });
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
  const naambord = (regels, vet = 1) => { // bordje onder de lijst, vrij ontworpen in de geest van 1876: vergeeld papier, dubbele rand, krullen in de hoeken
    const B = 1000, H = bordhoog(regels), c = document.createElement('canvas'), x = c.getContext('2d'); c.width = B; c.height = H; const g = x.createRadialGradient(B / 2, H / 2, 60, B / 2, H / 2, B * .56);
    g.addColorStop(0, '#efe0b8'); g.addColorStop(.7, '#e3cf9e'); g.addColorStop(1, '#bf9f65'); x.fillStyle = g; x.fillRect(0, 0, B, H);
    let z = regels[0].length * 7919; const wil = () => (z = z * 16807 % 2147483647) / 2147483647; for (let i = 0; i < 60; i++) { x.fillStyle = `rgb(110 70 25/${.03 + .07 * wil()})`; x.beginPath(); x.ellipse(wil() * B, wil() * H, 1 + 7 * wil() ** 3, 1 + 5 * wil() ** 3, 0, 0, 7); x.fill() }
    x.strokeStyle = x.fillStyle = '#3a2010'; x.lineWidth = 5; x.strokeRect(9, 9, B - 18, H - 18); x.lineWidth = 2; const k = 44, i = 20; x.beginPath(); // de binnenrand wijkt in elke hoek voor een krul
    for (const [a, b, u, v] of [[k, i, B - k, i], [B - i, k, B - i, H - k], [B - k, H - i, k, H - i], [i, H - k, i, k]]) { x.moveTo(a, b); x.lineTo(u, v) } x.stroke();
    for (const [a, b, m, n] of [[0, 0, 1, 1], [B, 0, -1, 1], [B, H, -1, -1], [0, H, 1, -1]]) {
      x.save(); x.translate(a, b); x.scale(m, n); x.lineWidth = 3; x.beginPath(); x.moveTo(k, i); x.bezierCurveTo(k + 6, 40, 26, 44, 28, 30); x.bezierCurveTo(30, 22, 40, 26, 35, 33); x.moveTo(i, k); x.bezierCurveTo(40, k + 6, 44, 26, 30, 28); x.stroke();
      x.beginPath(); x.moveTo(40, 40); x.quadraticCurveTo(66, 38, 78, 54); x.quadraticCurveTo(58, 58, 40, 40); x.moveTo(40, 40); x.quadraticCurveTo(38, 60, 52, 70); x.quadraticCurveTo(56, 54, 40, 40); x.fill(); x.restore();
    }
    x.textAlign = 'center'; x.textBaseline = 'alphabetic'; x.font = '700 62px "Old Standard", "Times New Roman", serif'; let r = 86; for (const t of regels.slice(0, vet)) { x.fillText(t, B / 2, r, B - 170); r += 62 }
    r += regels.length > 2 ? -10 : -7;
    x.font = 'italic 400 44px "Old Standard", "Times New Roman", serif'; const cursief = regels.slice(vet), onder = r + 52 * (cursief.length - 1), w = Math.min(x.measureText(cursief.at(-1)).width, B - 260); cursief.forEach((t, i) => x.fillText(t, B / 2, r + 52 * i, B - 260)); x.translate(0, onder - 141);
    for (const q of [-1, 1]) { const m = B / 2 + q * (w / 2 + 22); x.lineWidth = 2; x.beginPath(); x.moveTo(m, 127); x.lineTo(m + q * 40, 127); x.stroke(); x.beginPath(); x.moveTo(m + q * 52, 127); x.lineTo(m + q * 46, 121); x.lineTo(m + q * 40, 127); x.lineTo(m + q * 46, 133); x.fill() }
    return c;
  };
  let vuil = true, laatst = 0;
  const hang = async b => { const i = new Image(); i.src = b.wand; await i.decode(); [b.vao, b.t] = plak(b.hoeken, i); if (b.kaart) b.bord = plak(b.kaartje, naambord(b.kaart, b.vet)); vuil = true };
  (async () => { try { await Promise.all(['700', 'italic 400'].map(g => document.fonts.load(`${g} 44px "Old Standard"`))) } catch { } for (const b of bladen) try { await hang(b) } catch { } })(); // een voor een, na het model; een bericht verschijnt als het beeld er is
  // in het beeld van de oude foto hangen ze er niet, want daar gaat het om de vergelijking
  const teZien = (b, o) => b.t && s.wijze !== 'foto' && !kaal();
  function opBericht(x, y, bord = false) { // nummer van het bericht op deze plek van het doek, of -1
    const vk = vakBij(x); if (vk.pas) return -1; const [PV, o] = camerabeeld(vk), q = doek.width / doek.clientWidth, X = (x * q - vk.x) / vk.w * 2 - 1, Y = 1 - y / doek.clientHeight * 2;
    return bladen.findIndex(b => {
      if (!teZien(b, o)) return false;
      const h = (bord ? [b.hoeken[0], b.hoeken[1], ...b.hoeken.slice(2).map((p, i) => [p[0], b.kaartje[2 + i][1], p[2]])] : b.hoeken).map(p => { const c = [0, 1, 3].map(i => PV[i] * p[0] + PV[4 + i] * p[1] + PV[8 + i] * p[2] + PV[12 + i]); return c[2] > .05 ? [c[0] / c[2], c[1] / c[2]] : null }); if (h.includes(null)) return false;
      return new Set(h.map((a, i) => { const b = h[(i + 1) % 4]; return (b[0] - a[0]) * (Y - a[1]) - (b[1] - a[1]) * (X - a[0]) > 0 })).size === 1;
    });
  }
  // staat de muis op de vrouw? alleen haar kader, want dat kost bijna niets
  const opDame = (x, y) => { if (!dm || kaal() || s.wijze === 'foto' || vakBij(x).pas) return false; const vk = vakBij(x), [PV] = camerabeeld(vk), q = doek.width / doek.clientWidth, X = (x * q - vk.x) / vk.w * 2 - 1, Y = 1 - y / doek.clientHeight * 2, p = [.02, 1.6].map(h => { const a = [dm.M[12], h, dm.M[14]], c = [0, 1, 3].map(i => PV[i] * a[0] + PV[4 + i] * a[1] + PV[8 + i] * a[2] + PV[12 + i]); return c[2] > .1 ? [c[0] / c[2], c[1] / c[2]] : null }); if (p.includes(null)) return false; const t = (Y - p[0][1]) / (p[1][1] - p[0][1]), br = (p[1][1] - p[0][1]) / 1.6 * vk.w ** -1 * doek.height; return t > 0 && t < 1.02 && Math.abs(X - p[0][0]) < br * (.34 - .2 * t) };
  const kaartHeel = kaartje(4096); let kaartLos = null;
  let los = null, pas = null; const inBeeld = d => pas ? hoort(d, pas) : !(deur.verstopt(d) && zicht.stijl === 'dekkend' && !zicht.uiteen); // los: het onderdeel dat apart in beeld staat; pas: alleen dit onderdeel tekenen
  // Alles waarvan het omhullende blok buiten beeld valt, slaan we over.
  const buitenBeeld = (d, PV) => { const D = d.V?.doos || d.doos; if (!D || s.wijze === 'foto') return false; const T = d.V ? maal(PV, d.M) : PV, n = [0, 0, 0, 0, 0]; for (let h = 0; h < 8; h++) { const p = [0, 1, 2].map(i => D[h >> i & 1][i]), [x, y, , w] = [0, 1, 2, 3].map(i => T[i] * p[0] + T[4 + i] * p[1] + T[8 + i] * p[2] + T[12 + i]); n[0] += x < -w; n[1] += x > w; n[2] += y < -w; n[3] += y > w; n[4] += w < 0 } return n.includes(8) };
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
  // y is de ooghoogte. vaart: huidige snelheid opzij en vooruit; duw: afstand die het muiswiel of de knop + nog vraagt; rond: draaien om de fontein
  const START = { x: -3.7, y: HOOG, z: 6.3, kijk: .56, op: .1 }, s = { wijze: 'lopen', a: -.42, b: .16, r: 10.6, doel: [.1, 2.2, 0], ra: 0, rb: 0, rk: 1, alleen: false, ...START }, BEGIN = { a: s.a, b: s.b, r: s.r, doel: [...s.doel] };
  const vaart = [0, 0, 0], houd = { rond: 0, hoogte: 0 }; let duw = 0, vanLopen = false, straal = 0;
  const toets = new Set(), stok = { x: 0, y: 0 }, LOOP = ['w', 'a', 's', 'd', 'q', 'e', 'r', 'f', 'arrowup', 'arrowdown', 'arrowleft', 'arrowright', 'pageup', 'pagedown', 'shift'];
  function vrij(x, z) {
    const m = .32; if (x < K.x0 + m || x > K.x1 - m - .1 || z > K.z1 - m || z < K.z0 + m) return false;
    if (Math.abs(x) < 1.95 && Math.abs(z) < 1.95) return false;
    if (Math.hypot(x - s.dame[0], z - s.dame[1]) < .5) return false;
    if ((z > TRAP.z0 - m || z < SPIEGEL(TRAP.z0) + m) && x < TRAP.x1 + m) for (const [a, b] of [[0, 0], [m, 0], [-m, 0], [0, m], [0, -m]]) { const h = trapHoogte(x + a, z + b); if (h !== null && h < 2.1) return false } // de trap; onder het hoge deel kun je door
    for (const [a, b] of palen) if (Math.abs(x - a) < .4 && Math.abs(z - b) < .4) return false;
    return true;
  }
  s.dame = dm ? [dm.M[12], dm.M[14]] : [99, 99];
  // Klikken om te lopen: de blik volgen tot de vloer, een muur of iets dat in de weg staat.
  let tocht = null;
  const recht = (a, b) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.ceil(l / .1); for (let i = 1; i <= n; i++) if (!vrij(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n)) return Infinity; return l };
  function weg(van, naar) { // kortste weg, zo nodig om de fontein en de vrouw heen
    const hoeken = [[-1, -1], [-1, 1], [1, -1], [1, 1]], P = [van, ...hoeken.map(([x, z]) => [x * 2.4, z * 2.4]), ...hoeken.map(([x, z]) => [s.dame[0] + x * .7, s.dame[1] + z * .7]), [TRAP.x0 - .9, TRAP.z0 - .7], [TRAP.x1 + .9, TRAP.z0 - .7], [TRAP.x0 - .9, SPIEGEL(TRAP.z0) + .7], [TRAP.x1 + .9, SPIEGEL(TRAP.z0) + .7], naar].filter((p, i, l) => !i || i === l.length - 1 || vrij(...p));
    const n = P.length, D = P.map((_, i) => i ? Infinity : 0), V = [], klaar = new Set();
    while (klaar.size < n) { let k = -1; for (let i = 0; i < n; i++) if (!klaar.has(i) && (k < 0 || D[i] < D[k])) k = i; if (D[k] === Infinity) return null; if (k === n - 1) break; klaar.add(k); for (let i = 0; i < n; i++) if (!klaar.has(i)) { const l = D[k] + recht(P[k], P[i]); if (l < D[i]) { D[i] = l; V[i] = k } } }
    const uit = []; for (let k = n - 1; k; k = V[k]) uit.unshift(P[k]); return uit;
  }
  const RECHTOP = [Math.PI / 2, Math.PI, -Math.PI / 2];
  function staVoor(b) { // de plek op de vloer recht voor een bericht, ver genoeg om het heel te zien
    const v = doek.clientWidth / Math.max(1, doek.clientHeight), t = Math.tan(v < 1 ? Math.atan(Math.tan(.525) / Math.max(v, .55)) : .525), c = b.u + b.w / 2, m = b.muur; let af = klem(Math.max((b.h + 1.1) / 2 / Math.tan(.5), (b.w + .5) / 2 / (t * v)), 2.7, 5.5);
    if (m) while (af > 2.4 && !vrij(...(m === 1 ? [K.x1 - c, K.z1 - af] : [K.x0 + af, K.z1 - c]))) af -= .1; // staat de trap in de weg, ga dan dichter bij de muur staan
    if (m === 0 && !vrij(K.x1 - af, c)) { const n = [1.45, 2.4], dx = K.x1 - n[0], dz = c - n[1]; return { naar: n, blik: Math.atan2(dx, -dz), op: Math.atan2(b.y - .15 - HOOG, Math.hypot(dx, dz)) } } // naast de fontein: kijk er vanaf de hoek schuin naar
    return { naar: m === 0 ? [K.x1 - af, c] : m === 1 ? [K.x1 - c, K.z1 - af] : [K.x0 + af, K.z1 - c], blik: RECHTOP[m], op: Math.atan2(b.y - .15 - HOOG, af) };
  }
  function loopNaar(x, y) {
    const [o, d] = camera(), z = norm(vmin(d, o)), r = norm(kruis(z, [0, 1, 0])), h = kruis(r, z), v = doek.clientWidth / doek.clientHeight, t = Math.tan((v < 1 ? 2 * Math.atan(Math.tan(.525) / Math.max(v, .55)) : 1.05) / 2);
    const X = (x / doek.clientWidth * 2 - 1) * t * v, Y = (1 - y / doek.clientHeight * 2) * t, q = z.map((e, i) => e + r[i] * X + h[i] * Y), l = Math.hypot(q[0], q[2]) || 1, dx = q[0] / l, dz = q[2] / l, dy = q[1] / l;
    let a = 0; const voorDoek = doekDicht(o[2]) > .5 && doekOpen() < .5; let bijDoek = false; // klik op het gordijn: loop om de fontein heen naar de achterkant; het gordijn verdwijnt onderweg
    while (vrij(o[0] + dx * (a + .04), o[2] + dz * (a + .04)) && o[1] + dy * a > 0 && !(bijDoek = voorDoek && o[2] + dz * a < DOEK && o[0] + dx * a > GRENS)) a += .04;
    let naar = [o[0] + dx * a, o[2] + dz * a], blik = Math.atan2(dx, -dz), op = -.02;
    if (bijDoek) { naar = [klem(naar[0], -6, 2.6), -4.2]; blik = Math.atan2(-naar[0], naar[1]); op = .16 }
    else if (o[1] + dy * a > 0) {
      const w = [K.x1 - naar[0], K.z1 - naar[1], naar[0] - K.x0], m = [0, 1, 2].find(i => w[i] < .5);
      if (m !== undefined && naar[1] > DOEK) { // een muur: ga er recht voor staan, bij voorkeur voor de dichtstbijzijnde lijst
        const u = m === 0 ? naar[1] : m === 1 ? K.x1 - naar[0] : K.z1 - naar[1], b = bladen.filter(b => b.muur === m).map(b => [Math.max(b.u - u, u - b.u - b.w), b]).sort((a, b) => a[0] - b[0])[0];
        if (b && b[0] < .6) ({ naar, blik, op } = staVoor(b[1])); else { naar = m === 0 ? [K.x1 - 1.6, u] : m === 1 ? [K.x1 - u, K.z1 - 1.6] : [K.x0 + 1.6, K.z1 - u]; blik = RECHTOP[m]; op = .1 }
      } else { const terug = Math.min(a, 1); naar = [naar[0] - dx * terug, naar[1] - dz * terug]; op = .1 }
    }
    for (let i = 0; i < 40 && !vrij(...naar); i++) naar = naar.map((n, k) => n + ([s.x, s.z][k] - n) * .06); // staat er iets, stop er dan voor
    const pad = weg([s.x, s.z], naar); if (!pad) return; tocht = { pad, blik, op }; vuil = true;
    if (matchMedia('(prefers-reduced-motion:reduce)').matches) { [s.x, s.z] = naar; s.kijk = blik; s.op = op; tocht = null }
  }
  // Naar een kant van de fontein lopen, buitenom als dat moet. Links en rechts zijn gezien vanaf de voorkant.
  const KANTEN = { voor: [-1.6, 6.4, .12], links: [-5.4, .1, .13], achter: [-1.2, -5.8, .13], rechts: [3.18, .1, .3] };
  // Wat er met een knop gaat bewegen, moet je ook zien. p: punten die in beeld moeten zijn, minstens zoveel als nodig; sta: waar je anders heen loopt, en hoe ver omhoog je dan kijkt; ver: van verder weg zie je het niet goed.
  const TONEN = {
    kastjes: { p: [[-1.25, .35, 1.95], [1.25, .35, 1.95], [-1.25, 1, 1.95], [1.25, 1, 1.95]], nodig: 4, ver: 5.2, sta: [.35, 4.6, -.26], vrij: () => s.z > 2.6 },
    water: { p: [[-1.3, 2.6, .9], [1.3, 2.6, .9], [0, 3.4, 0]], nodig: 3, ver: 9, sta: KANTEN.voor, vrij: () => Math.hypot(s.x, s.z) > 2 },
    gordijn: { p: [[-5, 3, DOEK], [-2.5, 3, DOEK], [2.6, 3, DOEK], [2.6, 5, DOEK]], nodig: 2, ver: 14, sta: [-2.6, 7.6, .2], vrij: () => true } };
  function ziet({ p, nodig, ver, vrij }) { if (los && !(los.blad >= 0)) return false; const [M, o] = camerabeeld(vakken()[0]); return vrij() && p.filter(q => { const [x, y, , w] = [0, 1, 2, 3].map(i => M[i] * q[0] + M[4 + i] * q[1] + M[8 + i] * q[2] + M[12 + i]); return w > 0 && Math.abs(x) < .93 * w && Math.abs(y) < .93 * w && Math.hypot(...q.map((v, i) => v - o[i])) < ver }).length >= nodig }
  // loopt of draait er zo nodig heen; is klaar zodra je het ziet
  async function naarWat(naam) {
    const w = TONEN[naam]; if (s.wijze === 'draaien') { if (naam === 'kastjes') await zweef({ a: 0, b: .12, r: 5.4 }, [0, .8, 0]); return } if (s.wijze !== 'lopen' || ziet(w)) return;
    kant(w.sta); const t0 = performance.now(); while (tocht && performance.now() - t0 < 12000) { await new Promise(r => setTimeout(r, 80)); if (ziet(w) && naam !== 'kastjes') break }
  }
  function kant(k) {
    if (los) { los = null; vanLopen = false; gang = null; opties.gekozen?.(null) } if (s.wijze !== 'lopen') return;
    const [x, z, op] = KANTEN[k] || k, blik = Math.atan2(.4 - x, z + .4), pad = weg([s.x, s.z], [x, z]); toets.clear(); duw = 0; straal = 0; if (!pad) return; tocht = { pad, blik, op }; vuil = true;
    if (rustig.matches) { [s.x, s.z] = [x, z]; s.y = HOOG; s.kijk = blik; s.op = op; tocht = null }
  }
  // recht van boven, met de voorkant onderaan; daarna kun je gewoon draaien en zoomen
  let vlucht = 0;
  const boven = () => zweef({ a: 0, b: 1.5, r: 7.4 }, [.05, 1.5, -.42]);
  function zweef(naar, d1) { return new Promise(klaar => {
    const v = doek.clientWidth / doek.clientHeight; naar.r /= Math.min(1, Math.max(v, .5)); const van = { a: Math.atan2(Math.sin(s.a), Math.cos(s.a)), b: s.b, r: s.r }, d0 = [...s.doel], t0 = performance.now(), nr = ++vlucht;
    const stap = t => { if (nr !== vlucht || s.wijze !== 'draaien' || los || vingers.size) return klaar(); const q = rustig.matches ? 1 : klem((t - t0) / 1100, 0, 1), f = q * q * (3 - 2 * q); for (const k of 'abr') s[k] = van[k] + (naar[k] - van[k]) * f; s.doel = d0.map((e, i) => e + (d1[i] - e) * f); vuil = true; if (q < 1) requestAnimationFrame(stap); else klaar() }; stap(t0);
  }) }
  function opPad(dt) {
    if (!tocht) return; const { pad, blik, op } = tocht; let st = 2.8 * dt; s.y += (HOOG - s.y) * (1 - Math.exp(-3 * dt));
    while (pad.length && st > 0) { const l = Math.hypot(pad[0][0] - s.x, pad[0][1] - s.z); if (l <= st) { [s.x, s.z] = pad.shift(); st -= l } else { s.x += (pad[0][0] - s.x) * st / l; s.z += (pad[0][1] - s.z) * st / l; st = 0 } }
    const rest = pad.reduce((t, p, i) => t + Math.hypot(p[0] - (i ? pad[i - 1][0] : s.x), p[1] - (i ? pad[i - 1][1] : s.z)), 0), naar = rest > 2 ? Math.atan2(pad[0][0] - s.x, s.z - pad[0][1]) : blik;
    const e = Math.atan2(Math.sin(naar - s.kijk), Math.cos(naar - s.kijk)), f = 1 - Math.exp(-4.5 * dt); s.kijk += e * f; s.op += (op - s.op) * f; vuil = true; if (!pad.length && Math.abs(e) < .004) tocht = null;
  }
  // Bewegen zoals in een spel vanuit de eigen ogen: W en S vooruit en achteruit, A en D opzij, Q en E om de fontein heen, R en F omhoog en omlaag.
  // De snelheid loopt vloeiend op en af. Langs een muur of de fontein schuift de bezoeker door.
  const zet = (dx, dz) => { if (vrij(s.x + dx, s.z)) s.x += dx; if (vrij(s.x, s.z + dz)) s.z += dz };
  function rondje(hoek) { // op een baan om de fontein, met de blik op het midden; waar iets staat wijkt de baan naar binnen of buiten
    const a = Math.atan2(s.x, s.z) + hoek, nu = Math.hypot(s.x, s.z); straal ||= nu; const plek = r => [r * Math.sin(a), r * Math.cos(a)];
    let r = null; for (let i = 0; i <= 80 && r === null; i++) for (const q of [straal - i * .1, straal + i * .1]) if (q > 2 && vrij(...plek(q))) { r = q; break }
    if (r === null) return; const n = nu + klem(r - nu, -.12, .12), naar = vrij(...plek(n)) ? n : r; [s.x, s.z] = plek(naar);
    const e = Math.atan2(-s.x, s.z) - s.kijk; s.kijk += Math.atan2(Math.sin(e), Math.cos(e)) * Math.min(1, Math.abs(hoek) * 9); vuil = true;
  }
  const zelf = () => { if (reis?.q === s) reis = null; if (los?.thuis) { if (!vrij(s.x, s.z)) Object.assign(s, { x: los.thuis.x, z: los.thuis.z }); los.thuis = los.zicht = null; if (s.y > 2.2) s.y = HOOG } }; // wie zelf gaat lopen, begint op de vloer
  function stappen(dt) {
    if (s.wijze !== 'lopen') { duw = 0; vaart.fill(0); return } opPad(dt); const h = (...k) => k.some(k => toets.has(k)) ? 1 : 0, snel = toets.has('shift') ? 2 : 1;
    const draai = h('arrowright') - h('arrowleft'), v = h('w', 'arrowup') - h('s', 'arrowdown') - stok.y, z = h('d') - h('a') + stok.x, l = Math.max(1, Math.hypot(v, z)), rond = h('e') - h('q') + houd.rond, op = h('r', 'pageup') - h('f', 'pagedown') + houd.hoogte;
    if (draai || rond || op || Math.hypot(v, z) >= .05) { tocht = null; duw = 0; zelf() } if (!rond && !slinger) straal = 0;
    const f = 1 - Math.exp(-9 * dt); [2.6 * v / l * snel, 2.6 * z / l * snel, 1.7 * draai].forEach((d, i) => { vaart[i] += (d - vaart[i]) * f; if (!d && Math.abs(vaart[i]) < .01) vaart[i] = 0 });
    const stap = duw * (1 - Math.exp(-7 * dt)), vooruit = vaart[0] * dt + stap; duw = Math.abs(duw) < .004 ? 0 : duw - stap;
    if (vaart[2]) { s.kijk += vaart[2] * dt; vuil = true }
    if (vooruit || vaart[1]) { const zij = vaart[1] * dt; zet(Math.sin(s.kijk) * vooruit + Math.cos(s.kijk) * zij, -Math.cos(s.kijk) * vooruit + Math.sin(s.kijk) * zij); vuil = true }
    if (rond) rondje(-rond * dt * .75 * snel);
    if (op) { s.y = klem(s.y + op * dt * 1.5 * snel, .5, 5.6); vuil = true }
  }
  let slinger = false; // met de rechtermuisknop om de fontein heen
  // Van lopen naar een beeld waarin de kijker om iets heen draait, en terug
  function naarBaan() { const d = [.1, 2.2, 0]; s.doel = d; s.a = Math.atan2(s.x - d[0], s.z - d[2]); s.r = klem(Math.hypot(s.x - d[0], s.z - d[2]) * 1.45, 7, 11); s.b = klem(Math.asin(klem((s.y - d[1]) / s.r + .1, -.5, 1)), .03, .6) }
  function naarVloer() { const [o, d] = camera(); let [x, , z] = o; for (let i = 0; i < 40 && !vrij(x, z); i++) { x += (START.x - x) * .06; z += (START.z - z) * .06 } Object.assign(s, { x, z, y: HOOG, kijk: Math.atan2(d[0] - o[0], o[2] - d[2]), op: 0 }) }
  const vanRond = () => { if (s.wijze === 'rond') { naarVloer(); s.wijze = 'lopen' } };
  // langs de kranten: nr is het bericht waar de kijker voor staat; van en naar zijn standen, t loopt van 0 tot 1
  let gang = null;
  const voor = n => {
    const b = bladen[n], v = doek.clientWidth * (aandeel || 1) / Math.max(1, doek.clientHeight), t = Math.tan(.31) / (v < 1 ? Math.max(v, .55) : 1);
    const r = klem(Math.max(b.h * 1.3 + 1, b.w * 1.5 / v) / (2 * t), 3, 11); return { a: b.muur === 2 ? -1.5 * Math.PI : b.muur ? -Math.PI : -Math.PI / 2, b: .02, r, doel: b.midden.map((q, i) => i === 1 ? q - .17 : q) };
  };
  // Een bericht aan de muur is een onderdeel als elk ander: groep blad_0, blad_1 enzovoort. Links blijft de zaal staan, met het bericht recht in beeld.
  const bladnr = g => { const m = /^blad_(\d+)$/.exec(g || ''); return m ? +m[1] : -1 };
  function toonBlad(n) {
    if (los?.figuur) toonLos(null, true);
    const thuis = los?.thuis; if (los?.ding && los.terug === s) los = null;
    vanRond();
    if (s.wijze === 'lopen') { naarBaan(); if (thuis) Object.assign(s, thuis); s.wijze = 'draaien'; vanLopen = true; toets.clear(); tocht = null }
    if (kaal() && !pas) { zicht.stijl = 'dekkend'; zicht.doel = 0; if (zicht.uiteen) { schuifNaar(0); schaduw(false) } }
    const q = los ? los.terug : { a: s.a, b: s.b, r: s.r, doel: [...s.doel] }, naar = voor(n); los = { groep: 'blad_' + n, blad: n, terug: q, maat: 1 };
    gang = { nr: n, q, naar }; ga(q, naar); opties.gekozen?.({ blad: n, vorige: n > 0, volgende: n < bladen.length - 1 });
  }
  // Eén camerareis voor alles wat je met Vorige en Volgende langsgaat: de artikelen, de vlaggen en het gebouw. q is de stand die verandert, naar zijn de nieuwe waarden.
  let reis = null;
  function ga(q, naar) {
    for (const k of ['a', 'kijk']) if (k in naar) q[k] -= 2 * Math.PI * Math.round((q[k] - naar[k]) / (2 * Math.PI)); // de korte kant op draaien
    reis = { q, naar, van: Object.fromEntries(Object.keys(naar).map(k => [k, Array.isArray(q[k]) ? [...q[k]] : q[k]])), t: 0, duur: 1.1, bocht: null };
    if ('x' in naar) { // loopt de weg dwars door de fontein, ga er dan met een boog omheen
      const { x: ax, z: az } = q, dx = naar.x - ax, dz = naar.z - az, f = klem(-(ax * dx + az * dz) / (dx * dx + dz * dz || 1), 0, 1), px = ax + dx * f, pz = az + dz * f, l = Math.hypot(px, pz); if (l < 2.6 && Math.min(q.y, naar.y) < 6 && f > 0 && f < 1) { const n = l > .05 ? [px / l, pz / l] : [-dz, dx].map(v => v / Math.hypot(dx, dz)); reis.bocht = n.map(v => v * (3.4 - l) / .75) }
      reis.duur = klem(Math.hypot(dx, dz, naar.y - q.y) / 6 + .7, .9, 2);
    } vuil = true;
  }
  function loop(dt) {
    if (!reis) return; const { q, van, naar, bocht } = reis; reis.t = Math.min(1, reis.t + (rustig.matches ? 1 : dt / reis.duur));
    const f = reis.t ** 2 * (3 - 2 * reis.t), m = (a, b) => a + (b - a) * f; for (const k in naar) q[k] = Array.isArray(naar[k]) ? naar[k].map((v, i) => m(van[k][i], v)) : m(van[k], naar[k]);
    if (bocht) { q.x += bocht[0] * 3 * f * (1 - f); q.z += bocht[1] * 3 * f * (1 - f) } vuil = true; if (reis.t >= 1) reis = null;
  }
  // weergave: dekkend, transparant of skelet; uiteen loopt van 0 (dicht) tot 1 (uit elkaar)
  const kaal = () => pas || zicht.stijl !== 'dekkend' || zicht.uiteen > 0 || zicht.doel > 0;
  function schuifNaar(v) {
    const f = v * v * (3 - 2 * v), oud = zicht.uiteen, fo = oud * oud * (3 - 2 * oud); zicht.uiteen = v;
    for (const d of dingen) for (let i = 0; i < 3; i++) d.M[12 + i] = d.M0[12 + i] + d.weg[i] * f;
    deur.zet(f);
    const q = los ? los.terug : s; q.r *= (1 + 1.05 * f) / (1 + 1.05 * fo); q.doel[1] += 2.5 * (f - fo); vuil = true;
    if (los) { const w = dingen.find(d => d.deel === los.groep).weg; for (let i = 0; i < 3; i++) s.doel[i] += w[i] * (f - fo); schaduw(false, los.groep) }
  }
  // De deurtjes: v is open of dicht, vak is v1, v2 of v3, of niets voor alle drie.
  function deuren(v, vak) { if (s.wijze === 'foto') return; deur.zetDoel(v, vak); vuil = true; opties.deuren?.(deur.open) }
  const wissel = g => deuren(!deur.stand[g.slice(5)].doel, g.slice(5));
  function draaiDeuren(dt) {
    const r = deur.stap(matchMedia('(prefers-reduced-motion:reduce)').matches ? 1 : dt / 1.1); if (!r) return;
    deur.zet(zicht.uiteen ** 2 * (3 - 2 * zicht.uiteen)); vuil = true; if (r === 2) { schaduw(false); if (los && !(los.blad >= 0)) schaduw(false, los.groep) }
  }
  function opDeur(x, y) { // staat de muis op een van de deurtjes?
    if (s.wijze === 'foto' || vakBij(x).pas) return false; const vk = vakBij(x), [PV, o] = camerabeeld(vk), q = doek.width / doek.clientWidth, X = (x * q - vk.x) / vk.w * 2 - 1, Y = 1 - y / doek.clientHeight * 2, w = dingen.find(d => /^deur_/.test(d.naam)).weg, f = zicht.uiteen ** 2 * (3 - 2 * zicht.uiteen);
    return deur.openingen().some(({ hoeken }) => {
      const h = hoeken.map(p => { const [a, b, e] = [p[0], p[1] + w[1] * f, p[2] + w[2] * f], c = [0, 1, 3].map(i => PV[i] * a + PV[4 + i] * b + PV[8 + i] * e + PV[12 + i]); return c[2] > .05 ? [c[0] / c[2], c[1] / c[2]] : null }); if (h.includes(null) || o[2] < hoeken[0][2] + w[2] * f) return false;
      return new Set(h.map((a, i) => { const b = h[(i + 1) % 4]; return (b[0] - a[0]) * (Y - a[1]) - (b[1] - a[1]) * (X - a[0]) > 0 })).size === 1;
    });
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
  // Wijze 'rond': begint exact in het beeld van de foto en draait de camera dan om de fontein. ra is opzij, rb is omhoog, rk is inzoomen.
  const SPIL = [0, 1.9, 0];
  function rondstand() {
    const ca = Math.cos(s.ra), sa = Math.sin(s.ra), cb = Math.cos(s.rb), sb = Math.sin(s.rb), as = norm(kruis([0, 1, 0], vmin(FOTO.o, SPIL))); // as: waterlijn door de spil, dwars op de blik
    const kantel = p => { const k = kruis(as, p), a = punt(as, p) * (1 - cb); return p.map((q, i) => q * cb - k[i] * sb + as[i] * a) }, draai = p => { const [x, y, z] = kantel(p); return [x * ca + z * sa, y, z * ca - x * sa] };
    const R = draai(vmin(FOTO.o, SPIL)), op = m => R.map((q, i) => SPIL[i] + q * m); let m = 1; while (m > .22 && !binnen(op(m))) m -= .02; // een muur in de weg: dichterbij staan, met een wijdere blik
    return { o: op(m), r: draai(FOTO.r), u: draai(FOTO.u), f: draai(FOTO.f), k: FOTO.k * Math.max(.42, m) * s.rk };
  }
  function fotobeeld(st = FOTO) {
    const { o, r, u, f, k } = st, { cx, cy, raam: [l, b, x1, y1] } = FOTO, n = .08, v = 60;
    // De hele foto blijft in beeld; op een ander formaat scherm komt er zaal bij, zodat niets wordt uitgerekt
    const vorm = doek.width / doek.height, W = Math.max(x1 - l, (y1 - b) * vorm), H = W / vorm, x0 = (l + x1 - W) / 2, y0 = (b + y1 - H) / 2;
    return maal(new Float32Array([2 * k / W, 0, 0, 0, 0, 2 * k / H, 0, 0, 1 - 2 * (cx - x0) / W, 2 * (cy - y0) / H - 1, (v + n) / (n - v), -1, 0, 0, 2 * v * n / (n - v), 0]),
      new Float32Array([r[0], u[0], -f[0], 0, r[1], u[1], -f[1], 0, r[2], u[2], -f[2], 0, -punt(r, o), -punt(u, o), punt(f, o), 1]));
  }
  // Met een onderdeel in beeld kan links de hele fontein staan en rechts het onderdeel. aandeel: 0 is alleen het onderdeel, 1 alleen de fontein.
  let aandeel = 0;
  const vakken = () => { const b = doek.width, h = Math.round(b * aandeel); return !los ? [{ q: s, x: 0, w: b, pas: null }] : los.blad >= 0 || (los.ding && !los.figuur) ? [{ q: los.terug, x: 0, w: h || b, pas: null }] : [{ q: los.terug, x: 0, w: h, pas: null }, { q: s, x: h, w: b - h, pas: los.groep }].filter(v => v.w > 0) };
  const vakBij = x => { const k = x * doek.width / doek.clientWidth, v = vakken(); return v.find(q => k < q.x + q.w) || v[v.length - 1] };
  const binnen = ([x, y, z]) => { const m = .4 + klem((y - 6) * .65, 0, 1.6); return x > K.x0 + m && x < K.x1 - m && z > K.z0 + m && z < K.z1 - m && (y < 7.3 || Math.hypot(x - (K.x0 + K.x1) / 2, y - 7.3) < 6) };
  function camera(q = s) {
    if (s.wijze === 'foto') return [FOTO.o, [0, 0, 0]];
    if (s.wijze === 'rond') { const { o, f } = rondstand(), l = Math.hypot(...vmin(o, SPIL)); return [o, o.map((q, i) => q + f[i] * l)] }
    if (s.wijze === 'lopen' || q.loop) { const w = q.loop ? q : s, c = Math.cos(w.op), o = [w.x, w.y, w.z]; return [o, [w.x + Math.sin(w.kijk) * c, w.y + Math.sin(w.op), w.z - Math.cos(w.kijk) * c]] }
    const c = Math.cos(q.b), R = [Math.sin(q.a) * c, Math.sin(q.b), Math.cos(q.a) * c], op = r => R.map((v, i) => q.doel[i] + r * v), o = op(q.r); if (q === s && los) return [o, q.doel, 1];
    o[1] = Math.max(LAAG, o[1]); if (kaal() || binnen(o)) return [o, q.doel, 1];
    // De kijker blijft in de zaal: een muur in de weg betekent dichterbij staan, met een wijdere blik. Zo blijft de muur altijd in beeld.
    let r = q.r, m = 0; while (r > .3 && !binnen(op(r))) { m = r; r -= .1 } for (let i = 0; i < 6; i++) { const h = (r + m) / 2; if (binnen(op(h))) r = h; else m = h }
    const e = op(r); e[1] = Math.max(LAAG, e[1]); return [e, q.doel, q.r / r];
  }
  // ---------- water en bezoekers
  const straal3 = [['vl', [-43.13, -43.13], [-75, -75], [-.5968, -.6517, .4681]], ['vr', [0, -61], [75, -75], [.0764, -.7551, .6512]], ['al', [-61, 0], [-75, 75], [-.7216, 0, .6923]]].map(([, [a, b], [x, y], d]) => ({ van: [(66 + a) * maat, 243 * maat, -(75 + b) * maat], naar: [x * maat, 172 * maat, -y * maat], schijf: [20.9 * maat, x * maat, -y * maat], helling: d[2] / Math.hypot(d[0], d[1]) }));
  const water = maakWater(gl, maakProg, straal3), rustig = matchMedia('(prefers-reduced-motion:reduce)'), bezoekers = []; let spuit = true, inZicht = true, vorigBeeld = 0, stapTijd = 40, traag = 0;
  new IntersectionObserver(l => { inZicht = l[l.length - 1].isIntersecting }).observe(doek);
  const metZaal = () => s.wijze !== 'foto' && !kaal();
  (async () => { // een voor een, zodat de zaal intussen vloeiend blijft
    for (const b of maakBezoekers()) {
      await new Promise(r => setTimeout(r, 30)); let x, z, h, y0 = b.galerij ? DEK : 0; if (b.trap) { [x, y0, z, h] = trapTree(...b.trap); y0 -= .07 } else if (b.galerij) { const d = LIJN - .36; [x, z, h] = b.galerij === 'links' ? [K.x0 + d, b.langs, Math.PI / 2] : b.galerij === 'rechts' ? [K.x1 - d, b.langs, -Math.PI / 2] : [b.langs, K.z1 - d, Math.PI] } else if (b.blad === undefined) { x = b.x; z = b.z; h = Math.atan2(b.naar[0] - x, b.naar[1] - z) } else { const q = bladen[b.blad]; if (!q) continue; const c = q.u + q.w / 2 + b.opzij; [x, z, h] = q.muur === 0 ? [K.x1 - b.ver, c, Math.PI / 2] : q.muur === 1 ? [K.x1 - c, K.z1 - b.ver, 0] : [K.x0 + b.ver, K.z1 - c, -Math.PI / 2] }
      const v = b.maak(), { P, K: kl, I } = v, n = P.length / 6, B = new ArrayBuffer(n * 20), f = new Float32Array(B), i8 = new Int8Array(B), u8 = new Uint8Array(B); for (let i = 0; i < n; i++) { for (let k = 0; k < 3; k++) { f[i * 5 + k] = P[i * 6 + k]; i8[i * 20 + 12 + k] = Math.round(P[i * 6 + 3 + k] * 127); u8[i * 20 + 16 + k] = Math.round(Math.sqrt(kl[i * 3 + k]) * 255) } }
      const vao = gl.createVertexArray(); gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, B, gl.STATIC_DRAW); [[3, gl.FLOAT, false, 0], [3, gl.BYTE, true, 12], [3, gl.UNSIGNED_BYTE, true, 16]].forEach(([m, t, g, o], i) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, m, t, g, 20, o) });
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint32Array(I), gl.STATIC_DRAW); gl.bindVertexArray(null);
      const c = Math.cos(h), q = Math.sin(h), M = new Float32Array([c, 0, -q, 0, 0, 1, 0, 0, q, 0, c, 0, x, y0, z, 1]); let r = 0; for (let i = 0; i < n; i++) if (P[i * 6 + 1] < .5) r = Math.max(r, Math.hypot(P[i * 6], P[i * 6 + 2]));
      bezoekers.push({ vao, n: I.length, t: gl.UNSIGNED_INT, M, kleur: [1, 1, 1], metaal: 0, ruw: .85, soort: 6, dekking: 1, x, z, r, muur: b.blad !== undefined, aan: 0, y: M[13], zweeft: !!b.trap, figuren: v.figuren.map(f => ({ y: M[13], wie: f.wie, van: f.van, n: f.n, h: h + f.hoek, x: x + f.x * c + f.z * q, z: z - f.x * q + f.z * c })) }); vuil = true;
    }
  })();
  const vlek = (() => { const d = [], vao = gl.createVertexArray(); for (let i = 0; i < 28; i++) for (const [r, a] of [[0, 0], [1, i + 1], [1, i]]) { const h = a / 28 * 2 * Math.PI, x = r * Math.sin(h), z = r * Math.cos(h); d.push(x, 0, z, 0, 1, 0, x, z, 0) } gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(d), gl.STATIC_DRAW); [0, 1, 2].forEach(i => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 3, gl.FLOAT, false, 36, i * 12) }); gl.bindVertexArray(null); return { vao, n: 84, t: 0 } })();
  // Een bezoeker verdwijnt als de kijker dichtbij komt, of als hij voor een gekozen bericht of voor de fontein staat.
  function wijk(dt) {
    if (!bezoekers.length || !metZaal() || window.zonderWijk) return; const [o, d] = camera(los && !los.blad && los.blad !== 0 ? los.terug : los?.terug || s), nu = s.wijze !== 'lopen' && !los?.figuur, doel = nu ? d : null;
    for (const b of bezoekers) {
      const a = Math.hypot(b.x - o[0], b.z - o[2], b.y ? b.y + HOOG - o[1] : 0), [dicht, ver] = b.muur ? [4.3, 5.3] : [1.9 + b.r * .5, 2.9 + b.r * .5]; let w = klem((a - dicht) / (ver - dicht), 0, 1);
      if (doel && !b.y) { const l = Math.hypot(doel[0] - o[0], doel[2] - o[2]) || 1, e = [(doel[0] - o[0]) / l, (doel[2] - o[2]) / l], langs = (b.x - o[0]) * e[0] + (b.z - o[2]) * e[1], naast = Math.abs((b.x - o[0]) * e[1] - (b.z - o[2]) * e[0]); if (langs > 0 && langs < l + .4 && naast < (los?.blad >= 0 ? bladen[los.blad].w / 2 + .6 : 1.6) + b.r) w = 0 }
      if (los?.figuur?.b === b) w = 1; // wie je hebt gekozen blijft in de zaal staan
      if (Math.abs(w - b.aan) > .004) { b.aan = rustig.matches ? w : b.aan + klem(w - b.aan, -dt / .45, dt / .45); vuil = true } else b.aan = w;
    }
  }
  function mensen(PV, vast) { // eerst wie helemaal te zien is, na de zaal de schaduwen en wie aan het verdwijnen is
    const l = bezoekers.filter(b => b.aan > 0 && !buitenBeeld({ doos: [[b.x - b.r - .7, b.y, b.z - b.r - .7], [b.x + b.r + .7, b.y + 2, b.z + b.r + .7]] }, PV)), u = verf.u, zet = (d, soort, a) => { gl.uniformMatrix4fv(u.M, false, d.M); gl.uniform3fv(u.kleur, d.kleur); gl.uniform1f(u.metaal, 0); gl.uniform1f(u.ruw, .85); gl.uniform1f(u.soort, soort); gl.uniform1f(u.dekking, a) }; if (!l.length) return;
    if (vast) { gl.disable(gl.CULL_FACE); for (const b of l) if (b.aan === 1) { zet(b, 6, 1); teken(b) } return }
    gl.disable(gl.CULL_FACE); gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false);
    for (const b of l) if (!b.zweeft) { const r = b.r * 1.45, M = b.M.slice(); for (const i of [0, 2, 8, 10]) M[i] *= r; M[13] = b.y + .006; zet({ M, kleur: b.kleur }, 7, b.aan); teken(vlek) }
    gl.depthMask(true); gl.disable(gl.BLEND);
    for (const b of l) if (b.aan < 1) { zet(b, 6, b.aan); gl.colorMask(false, false, false, false); teken(b); gl.colorMask(true, true, true, true); gl.enable(gl.BLEND); gl.depthFunc(gl.LEQUAL); teken(b); gl.depthFunc(gl.LESS); gl.disable(gl.BLEND) }
  }
  function leef(nu, dt) { // het water stroomt en het gordijn beweegt; alleen als de zaal in beeld is, en zuiniger op een trage computer
    beweegt = metZaal() && !rustig.matches; if (!inZicht || document.hidden) return; wijk(dt);
    if (!beweegt || nu - vorigBeeld < stapTijd) return; const t = Math.min(200, nu - vorigBeeld); vorigBeeld = nu; klok += t / 1000; vuil = true;
    traag += ((nu - laatstBeeld > 55 ? 1 : 0) - traag) * .05; stapTijd = traag > .5 ? 110 : traag < .1 ? 40 : stapTijd;
  }
  function zetGordijn(v) { gordijnstand.doel = v ? 1 : 0; vuil = true; opties.gordijn?.(!!v) }
  function schuifGordijn(dt) { const g = gordijnstand; if (g.nu === g.doel) return; const d = rustig.matches ? 1 : dt / 2.8; g.nu = g.doel > g.nu ? Math.min(g.doel, g.nu + d) : Math.max(g.doel, g.nu - d); vuil = true }
  let laatstBeeld = 0;
  function beeld(nu) {
    requestAnimationFrame(beeld);
    const dt = Math.min(.05, (nu - laatst) / 1000 || 0); laatst = nu; loop(dt); stappen(dt); draaiDeuren(dt); schuifGordijn(dt); leef(nu, dt); laatstBeeld = nu;
    if (zicht.uiteen !== zicht.doel) {
      const stap = matchMedia('(prefers-reduced-motion:reduce)').matches ? 1 : dt / 1.3, v = zicht.doel > zicht.uiteen ? Math.min(1, zicht.uiteen + stap) : Math.max(0, zicht.uiteen - stap);
      schuifNaar(v); if (v === zicht.doel) { schaduw(false); if (!v && zicht.stijl === 'dekkend') opties.heel?.() }
    }
    const r = Math.min(devicePixelRatio || 1, 2), b = Math.round(doek.clientWidth * r), ho = Math.round(doek.clientHeight * r);
    if (doek.width !== b || doek.height !== ho) { doek.width = b; doek.height = ho; vuil = true; if (los?.zicht) ga(s, sta(los.zicht)) }
    if (!vuil || !b || !ho) return; vuil = false; nuTekenen();
  }
  function camerabeeld(vk) {
    const [o, d, wijd = 1] = camera(vk.q), v = vk.w / doek.height, basis = s.wijze === 'lopen' || vk.q.loop ? 1.05 : 2 * Math.atan(Math.min(.8, Math.tan(.31) * wijd));
    const hoek = v < 1 ? 2 * Math.atan(Math.tan(basis / 2) / Math.max(v, .55)) : basis, PV = s.wijze === 'foto' ? fotobeeld() : s.wijze === 'rond' ? fotobeeld(rondstand()) : maal(lens(hoek, v, vk.pas ? .01 : .08, 60), kijk(o, d));
    if (vk.pas) { const k = 58 / doek.clientHeight, f = 1 - k; for (let i = 0; i < 16; i += 4) { PV[i] *= f; PV[i + 1] = PV[i + 1] * f + k * PV[i + 3] } } // onderaan blijft plek voor de printknoppen
    return [PV, o];
  }
  function nuTekenen() {
    if (s.wijze === 'draaien') gl.clearColor(.93, .915, .88, 1); else gl.clearColor(.12, .09, .08, 1);
    gl.viewport(0, 0, doek.width, doek.height); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    const l = vakken(); let plek = null;
    for (const vk of l) { const [PV, o] = camerabeeld(vk); pas = vk.pas; gl.viewport(vk.x, 0, vk.w, doek.height); gl.enable(gl.SCISSOR_TEST); gl.scissor(vk.x, 0, vk.w, doek.height); vakTekenen(PV, o); if (los && !vk.pas) plek = licht(PV, vk) }
    pas = null; gl.disable(gl.SCISSOR_TEST); opties.plek?.(l.length > 1 || !!((los?.blad >= 0 || los?.ding) && aandeel > 0), plek);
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
    if (los.ding && !los.kader) return null;
    if (los.blad >= 0 || los.ding) { // alleen een kader, want de tekst moet leesbaar blijven
      const p = (los.kader || bladen[los.blad].hoeken).map(p => { const c = [0, 1, 3].map(i => PV[i] * p[0] + PV[4 + i] * p[1] + PV[8 + i] * p[2] + PV[12 + i]); return c[2] > .05 ? [c[0] / c[2], c[1] / c[2]] : null }); if (p.includes(null)) return null;
      const u = i => p.map(q => klem(q[i], -1, 1)), [a, c, b, e] = [Math.min(...u(0)), Math.max(...u(0)), Math.min(...u(1)), Math.max(...u(1))], W = vk.w / doek.width; if (c - a < .02 || e - b < .02) return null; return [(a + 1) / 2 * W + vk.x / doek.width, (1 - e) / 2, (c - a) / 2 * W, (e - b) / 2, true];
    }
    gl.useProgram(trek.p); gl.uniformMatrix4fv(trek.u.PV, false, PV); gl.enable(gl.CULL_FACE); gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
    const k = [1e9, 1e9, -1e9, -1e9], l = dingen.filter(d => d.deel === los.groep);
    for (const [test, a] of [[false, .22], [true, .3]]) { test ? gl.enable(gl.DEPTH_TEST) : gl.disable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); for (const d of l) { gl.uniformMatrix4fv(trek.u.M, false, d.M); gl.uniform4f(trek.u.lijn, 1, .12, .56, a); teken(d) } }
    gl.depthFunc(gl.LESS); gl.enable(gl.DEPTH_TEST); gl.disable(gl.BLEND);
    for (const d of l) { const T = maal(PV, d.M); for (const p of d.V.steek ||= steekproef(d.V)) { const c = [0, 1, 3].map(i => T[i] * p[0] + T[4 + i] * p[1] + T[8 + i] * p[2] + T[12 + i]); if (c[2] <= 0) return null; const X = c[0] / c[2], Y = c[1] / c[2]; k[0] = Math.min(k[0], X); k[1] = Math.min(k[1], Y); k[2] = Math.max(k[2], X); k[3] = Math.max(k[3], Y) } }
    const [a, b, c, e] = k.map(v => klem(v, -1, 1)), W = vk.w / doek.width; return [(a + 1) / 2 * W + vk.x / doek.width, (1 - e) / 2, (c - a) / 2 * W, (e - b) / 2];
  }
  // In het fotobeeld worden model en zaal een klein stukje bijgetrokken, zodat de vergelijking met de foto zuiver is; zie site/inpassing.js.
  let beweegt = false, klok = 0;
  function inpas(u, l) { // k: bij het wegdraaien van de foto loopt de bijstelling vloeiend terug naar nul
    const k = s.wijze === 'foto' ? 1 : s.wijze === 'rond' ? 1 - klem((Math.abs(s.ra) + Math.abs(s.rb)) / .4, 0, 1) : 0; if (!k || !l?.p.length || window.zonderInpas) return gl.uniform1f(u.pasn, 0);
    const { raam: [x0, y0, x1, y1] } = FOTO, vorm = doek.width / doek.height, W = Math.max(x1 - x0, (y1 - y0) * vorm); gl.uniform1f(u.pasn, l.p.length); gl.uniform1f(u.pasb, .5 / l.s ** 2); gl.uniform2f(u.pass, 2 / W, -2 * vorm / W);
    gl.uniform3fv(u.pasp, l.p.flatMap(q => q.slice(0, 3))); gl.uniform2fv(u.pasw, l.p.flatMap(q => q.slice(3).map(v => v * k * k * (3 - 2 * k))));
  }
  function vakTekenen(PV, o) {
    gl.useProgram(verf.p); const u = verf.u; gl.uniformMatrix4fv(u.PV, false, PV); gl.uniformMatrix4fv(u.L, false, L); gl.uniform3fv(u.oog, o); gl.uniform3fv(u.zon, zon); gl.bindTexture(gl.TEXTURE_2D, (pas ? kaartLos : kaartHeel).st); gl.uniform1i(u.schaduw, 0); gl.uniform1i(u.ruis, 1); gl.uniform1i(u.stof, 2); gl.uniform1i(u.smeed, 3); gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, smeed); gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, gordijn.stof); gl.activeTexture(gl.TEXTURE0); inpas(u, null);
    gl.enable(gl.CULL_FACE); gl.cullFace(gl.BACK);
    const alsFoto = s.wijze === 'foto' || s.wijze === 'rond'; // ook tijdens het draaien geen vlaggen en geen gordijndraad, anders verspringt het beeld bij de eerste beweging
    const schuil = s.wijze === 'foto'; // op het fotobeeld bedekt het gordijn alles wat erachter staat
    const laag = (l, dubbel, dun = 1, kant) => { for (const d of l) { if (d.uit || (kant !== undefined && kant !== !!d.kant) || (d.deel && !inBeeld(d)) || buitenBeeld(d, PV) || (alsFoto && d.nietFoto) || (s.wijze === 'foto' && (d === dm || d.omlijst)) || (d.achter && schuil)) continue; if (dubbel || d.dubbel) gl.disable(gl.CULL_FACE); else gl.enable(gl.CULL_FACE); gl.uniformMatrix4fv(u.M, false, d.M); gl.uniform3fv(u.kleur, d.kleur); gl.uniform1f(u.metaal, d.metaal); gl.uniform1f(u.ruw, d.ruw); gl.uniform1f(u.dekking, d.dekking * dun); gl.uniform1f(u.soort, d.soort); teken(d) } };
    if (pas && los?.figuur) { // een figuur uit de zaal, apart in beeld
      const { b, f } = los.figuur; gl.disable(gl.CULL_FACE); gl.uniformMatrix4fv(u.M, false, b.M); gl.uniform3fv(u.kleur, b.kleur); gl.uniform1f(u.metaal, 0); gl.uniform1f(u.ruw, .85); gl.uniform1f(u.soort, 6); gl.uniform1f(u.dekking, 1); gl.bindVertexArray(b.vao); gl.drawElements(gl.TRIANGLES, f.n, gl.UNSIGNED_INT, f.van * 4); return;
    }
    if (zicht.stijl !== 'dekkend') return doorzichtig(PV, laag);
    // wat vooraan staat eerst: wat erachter schuilgaat hoeft dan niet te worden ingekleurd
    const dicht = kaal() ? 0 : Math.max(doekDicht(o[2]), klem(doekOpen() * 3 - 1.5, 0, 1)); gl.uniform1f(u.open, doekOpen()); inpas(u, INPAS.fontein); laag(dingen.filter(d => d.dekking === 1)); if (!pas && metZaal()) mensen(PV, true);
    inpas(u, null); if (dicht === 1) { gl.uniform1f(u.tijd, beweegt ? klok : 0); laag([gordijn], true); gl.uniform1f(u.tijd, 0) }
    if (!kaal()) { inpas(u, INPAS.zaal); laag(zaal, true, 1, false); inpas(u, null) }
    const op = pas ? [] : bladen.filter(b => teZien(b, o)); if (op.length) { gl.disable(gl.CULL_FACE); gl.useProgram(prent.p); gl.uniformMatrix4fv(prent.u.PV, false, PV); gl.uniform1i(prent.u.blad, 0); for (const b of op) { gl.bindTexture(gl.TEXTURE_2D, b.t); gl.bindVertexArray(b.vao); gl.drawArrays(gl.TRIANGLES, 0, 6); if (b.bord) { gl.bindTexture(gl.TEXTURE_2D, b.bord[1]); gl.bindVertexArray(b.bord[0]); gl.drawArrays(gl.TRIANGLES, 0, 6) } } gl.useProgram(verf.p); gl.bindTexture(gl.TEXTURE_2D, kaartHeel.st) }
    if (!pas && metZaal()) mensen(PV, false); if (!kaal()) { gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); inpas(u, INPAS.zaal); laag(zaal, true, 1, true); gl.depthMask(true); gl.disable(gl.BLEND) } inpas(u, INPAS.fontein);
    gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); { const glas = dingen.filter(d => d.dekking < 1); gl.colorMask(false, false, false, false); laag(glas); gl.colorMask(true, true, true, true); gl.depthFunc(gl.LEQUAL); laag(glas); gl.depthFunc(gl.LESS) } // eerst alleen de diepte, zodat elk flesje zijn eigen vorm houdt
    inpas(u, null); if (dicht > 0 && dicht < 1) { gl.depthMask(false); laag([gordijn], true, dicht); gl.depthMask(true) } gl.disable(gl.BLEND); if (spuit && !pas && metZaal()) water(PV, o, klok);
  }
  function doorzichtig(PV, laag) {
    const skelet = zicht.stijl === 'skelet';
    gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false);
    laag(dingen.filter(d => d !== dm), false, skelet ? .035 : .2);
    if (lijnenKlaar) {
      gl.useProgram(trek.p); gl.uniformMatrix4fv(trek.u.PV, false, PV);
      for (const d of dingen) { const l = d.V.lijnen; if (d === dm || !l.n || !inBeeld(d)) continue; gl.uniformMatrix4fv(trek.u.M, false, d.M); const k = d.kleur.map(v => Math.pow(v, 1 / 2.2) * .5); gl.uniform4f(trek.u.lijn, ...k, (skelet ? .5 : .16) * Math.min(1, 6000 / l.n + .25) * (/^nop/.test(d.naam) ? .25 : 1)); gl.bindVertexArray(l.vao); gl.drawArrays(gl.LINES, 0, l.n) }
    }
    // De vrouw in het wit valt weg tegen de fontein. Daarom krijgt ze een eigen, dichtere laag, en in het skelet donkere lijnen.
    if (dm && inBeeld(dm)) {
      gl.useProgram(verf.p); gl.depthMask(true); gl.colorMask(false, false, false, false); laag([dm]); gl.colorMask(true, true, true, true); gl.depthMask(false); gl.depthFunc(gl.LEQUAL); laag([dm], false, skelet ? .5 : .72); gl.depthFunc(gl.LESS);
      const l = dm.V.lijnen; if (lijnenKlaar && l.n) { gl.useProgram(trek.p); gl.uniformMatrix4fv(trek.u.PV, false, PV); gl.uniformMatrix4fv(trek.u.M, false, dm.M); gl.uniform4f(trek.u.lijn, .2, .15, .12, skelet ? .5 : .12); gl.bindVertexArray(l.vao); gl.drawArrays(gl.LINES, 0, l.n) }
    }
    gl.depthMask(true); gl.disable(gl.BLEND);
  }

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
    for (const d of dingen) { if ((s.wijze === 'foto' && d === dm) || (deur.verstopt(d) && zicht.stijl === 'dekkend' && !zicht.uiteen)) continue; gl.uniformMatrix4fv(trek.u.M, false, d.M); gl.uniform4f(trek.u.lijn, (groepen.indexOf(d.deel) + 1) / 255, 0, 0, 1); teken(d) }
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
  // straal en hoogte van een figuur, en de hoekpunten van het blok eromheen
  const lijf = wie => wie === 'kinderwagen' ? [.45, 1] : /meisje|jongen|matroos/.test(wie) ? [.2, 1.22] : [.3, 1.84], blokje = (px, pz, r, y0, y1) => [-r, r].flatMap(a => [-r, r].flatMap(b => [[px + a, y0, pz + b], [px + a, y1, pz + b]]));
  // De figuren, de vlaggen en het ijzerwerk. Kijkt langs een straal vanuit het oog wat er het dichtst bij is: { id, t, punten }.
  function opDing(x, y) {
    const vk = vakBij(x); if (!metZaal() || vk.pas || s.alleen) return null; const [PV] = camerabeeld(vk), o = camera(vk.q)[0], q = doek.width / doek.clientWidth, X = (x * q - vk.x) / vk.w * 2 - 1, Y = 1 - y / doek.clientHeight * 2;
    const rij = i => [PV[i], PV[4 + i], PV[8 + i]], w = rij(3), r = norm(kruis(rij(0).map((v, i) => v - X * w[i]), rij(1).map((v, i) => v - Y * w[i]))), d = r[0] * w[0] + r[1] * w[1] + r[2] * w[2] > 0 ? r : r.map(v => -v), bij = t => o.map((v, i) => v + d[i] * t), hor = d[0] ** 2 + d[2] ** 2 || 1e-9;
    let best = null; const raak = (id, t, punten) => { if (t > .3 && (!best || t < best.t)) best = { id, t, punten } }, paal = (px, pz, straal, y0, y1, id, lijst) => { const t = ((px - o[0]) * d[0] + (pz - o[2]) * d[2]) / hor, p = bij(t); if (t > 0 && Math.hypot(p[0] - px, p[2] - pz) < straal && p[1] > y0 && p[1] < y1) raak(id, t, lijst) };
    for (const b of bezoekers) if (b.aan > .5) for (const f of b.figuren) { const [br, h] = lijf(f.wie); paal(f.x, f.z, br, f.y, f.y + h, f.wie, blokje(f.x, f.z, br, f.y, f.y + h)) }
    const mens = best?.id; // een bericht aan de muur gaat voor het gebouw, maar niet voor iemand die ervoor staat
    for (const v of vlaggen) for (let k = 0; k < 4; k++) for (let j = 0; j < 6; j++) { const a = v.punten[k][j], b = v.punten[k][j + 1], c = v.punten[k + 1][j + 1], e = v.punten[k + 1][j]; for (const [p, m, n] of [[a, b, c], [a, c, e]]) { const u = vmin(m, p), w = vmin(n, p), h = kruis(d, w), det = u[0] * h[0] + u[1] * h[1] + u[2] * h[2]; if (Math.abs(det) < 1e-9) continue; const z = vmin(o, p), g = (z[0] * h[0] + z[1] * h[1] + z[2] * h[2]) / det, l = kruis(z, u), i = (d[0] * l[0] + d[1] * l[1] + d[2] * l[2]) / det; if (g >= 0 && i >= 0 && g + i <= 1) raak('vlag_' + v.soort, (w[0] * l[0] + w[1] * l[1] + w[2] * l[2]) / det, v.punten.flat()) } }
    for (const [px, pz] of palen) paal(px, pz, .2, 2.7, DEK - .5, 'zuilen', blokje(px, pz, .19, 0, KAP)), paal(px, pz, .2, DEK + 1, KAP, 'zuilen', blokje(px, pz, .19, 0, KAP));
    // de rijen zuilen als vlakken: daarop zitten de galerij en de bogen
    for (const [as, plek, zin] of [[0, K.x0 + LIJN, -1], [0, K.x1 - LIJN, 1], [2, K.z0 + LIJN, -1], [2, K.z1 - LIJN, 1]]) { if (d[as] * zin <= 0) continue; const t = (plek - o[as]) / d[as], p = bij(t); if (t < 0 || p[0] < K.x0 + LIJN - .2 || p[0] > K.x1 - LIJN + .2 || p[2] < K.z0 + LIJN - .2 || p[2] > K.z1 - LIJN + .2 ) continue; if (p[1] > DEK - .6 && p[1] < DEK + .98 && !(as === 0 && zin > 0 && p[2] < BRON_TOT)) raak('galerij', t); else if (p[1] > KAP - .1 && p[1] < PLAAT - .05) raak('bogen', t) }
    { const t = [0, 2].map(i => ((d[i] > 0 ? [K.x1, 0, K.z1] : [K.x0, 0, K.z0])[i] - o[i]) / (d[i] || 1e-9)), e = Math.min(...t), p = bij(e); if (p[1] > PLAAT && !(d[0] > 0 && p[2] < BRON_TOT && t[0] < t[1] && p[1] < PLAAT)) raak(p[1] < NOKVOET + 1 ? 'bovenste' : t[1] < t[0] && p[1] < NOKVOET + 6 ? 'waaierraam' : 'dak', e); else if (d[0] > 0 && t[0] < t[1] && Math.abs(p[2] - DOORGANG.z) < DOORGANG.b / 2 && p[1] > 1.9 && p[1] < DOORGANG.h + DOORGANG.b / 2) raak('doorgang', e, [-1, 1].flatMap(g => [[K.x1, 0, DOORGANG.z + g * DOORGANG.b / 2], [K.x1, DOORGANG.h + DOORGANG.b / 2, DOORGANG.z + g * DOORGANG.b / 2]])) }
    { // de muur van de foto rechts, het lage gewelf achter het gordijn en de muur erboven
      const cx = (K.x0 + K.x1) / 2, laag = x => 7.8 + Math.sqrt(Math.max(0, 7.66 ** 2 - (x - cx) ** 2)), t = (K.x1 - 1 - o[0]) / (d[0] || 1e-9), p = bij(t), e = (EIND - o[2]) / (d[2] || 1e-9), q = bij(e);
      if (d[0] > 0 && p[1] > 6.5 && p[1] < PLAAT && p[2] < BRON_TOT && p[2] > K.z0) raak('muurbogen', t);
      if (o[2] > EIND && e > 0 && q[1] > 9.45 && q[1] < 19.6) raak('fotogewelf', e);
      if (o[2] < EIND) for (let t = .5; t < 20; t += .1) { const p = bij(t); if (p[2] > EIND) break; if (p[1] > 9.3 && p[1] > laag(p[0])) { raak('fotogewelf', t); break } if (p[2] < K.z0 + 1.93 && p[1] > PLAAT) { raak('fotogewelf', t); break } } }
    for (const plek of [K.z1, K.z0]) { const t = (plek - o[2]) / (d[2] || 1e-9), p = bij(t); if (t > 0 && p[1] > 3.5 && p[1] < 5.46 && p[0] > TRAP.x1 && p[0] < K.x1) raak('houtwand', t) } // de houten wand onder de galerij
    for (const [as, plek] of [[0, K.x0], [2, K.z1], [2, K.z0]]) { const t = (plek - o[as]) / (d[as] || 1e-9), p = bij(t); if (t > 0 && p[1] > DEK + .3 && p[1] < 9.9 && p[0] > K.x0 - .1 && p[0] < K.x1 && p[2] > K.z0 - .1 && p[2] < K.z1 + .1) raak('ramen', t) }
    for (let t = .3; t < 30 && (!best || t < best.t); t += .05) { const p = bij(t), h = trapHoogte(p[0], p[2]); if (h !== null && p[1] > Math.max(0, h - .3) && p[1] < h + 1.05) { const q = TRAP; raak('trap', t, [[q.x0, 0, q.z0], [q.x1, 0, q.z0], [q.x1, 3, 12.6], [-11.4, 4, 13.6], [q.xe, DEK + 1, K.z1], [q.xe, DEK, q.cz + q.r]].map(([a, b, c]) => [a, b, p[2] < .95 ? SPIEGEL(c) : c])); break } }
    if (!best) return null; best.mens = best.id === mens || best.id === 'trap'; // de trap staat voor het bericht erachter
    { const t = (DOEK - o[2]) / (d[2] || 1e-9), p = bij(t), D = gordijn.doos; if (doekDicht(o[2]) > .5 && doekOpen() < .5 && t > 0 && t < best.t && p[0] > D[0][0] && p[0] < D[1][0] && p[1] < D[1][1]) return null } // achter het gordijn
    { const t = -(o[0] * d[0] + o[2] * d[2]) / hor, p = bij(t), af = Math.hypot(p[0], p[2]); if (t > 0 && t < best.t && p[1] < (af < .55 ? 5.1 : af < 1 ? 3.4 : af < 1.9 ? 1.7 : 0)) best.achter = true } // achter de fontein
    return best;
  }
  const soortgenoten = id => Object.keys(ZAALUITLEG).filter(k => ZAALUITLEG[k].soort === ZAALUITLEG[id].soort);
  // Het stuk zaal dat bij een vlag of een deel van het gebouw hoort: de hoekpunten voor het roze kader, en van welke kant je kijkt. bij: het stuk waarop is geklikt.
  function ruimte(id, bij) {
    const L = K.x0 + LIJN, R = K.x1 - LIJN, doos = (x0, x1, y0, y1, z0, z1) => [x0, x1].flatMap(x => [y0, y1].flatMap(y => [z0, z1].map(z => [x, y, z]))), lr = palen.filter(p => Math.abs(p[0] - L) < .01).map(p => p[1]).filter(z => z > 0).sort((a, b) => a - b), [za, zb] = [lr[0], lr[2]], er = palen.filter(p => Math.abs(p[1] - K.z1 + LIJN) < .01).map(p => p[0]).filter((x, i, l) => x > TRAP.zuil - .1 && l.indexOf(x) === i).sort((a, b) => a - b);
    if (id.startsWith('vlag_')) { const m = q => [0, 1, 2].map(i => q.reduce((t, a) => t + a[i], 0) / q.length), l = vlaggen.filter(v => v.soort === id.slice(5)).map(v => v.punten.flat()).filter((q, i, a) => a.every(p => (m(p)[2] > EIND) !== (s.z > EIND)) || (m(q)[2] > EIND) === (s.z > EIND)), af = q => { const [x, , z] = m(q); return Math.hypot(x - s.x, z - s.z) }, q = bij || l.sort((a, b) => af(a) - af(b))[0], c = m(q); return { punten: q, kant: [-5.5 - c[0], -2.6, (c[2] > EIND ? 5 : -6.5) - c[2]], min: 3 } }
    const B = {
      zuilen: [bij || doos(L - .2, L + .2, 0, DEK, lr[2] - .2, lr[2] + .2), [1, .02, .25]], galerij: [doos(L, L, DEK - .9, DEK + .98, za, zb), [1, -.12, .3]], bogen: [doos(L, L, KAP + .1, PLAAT, za, lr[1]), [1, -.3, .3]], muurbogen: [doos(R, K.x1, 6.2, PLAAT, -2.45, BRON_TOT), [-1, -.42, .35]],
      trap: [bij && bij[0][2] < DOEK ? bij : [[TRAP.x0, 0, TRAP.z0], [TRAP.x1, 0, TRAP.z0], [TRAP.x1, 3, 12.6], [-11.4, 4, 13.6], [TRAP.xe, DEK + 1, K.z1], [TRAP.xe, DEK, TRAP.cz + TRAP.r]], [.45, .02, bij && bij[0][2] < DOEK ? 1 : -1]],
      houtwand: [doos(er[1] - .2, er[3] + .2, 3.6, 5.5, K.z1, K.z1), [.12, -.12, -1]], ramen: [doos(er[1], er[2], DEK + .35, 9.95, K.z1, K.z1), [.12, -.05, -1]], bovenste: [doos(L - .4, L - .4, PLAAT + .2, NOKVOET, za, zb), [1, -.45, .3]],
      dak: [doos(-9, -2.1, 18.7, 20.3, 5, 8.2), [0, -1, -1]], gordelboog: [doos(-11.6, .6, NOKVOET, 19.2, 10.6, 10.6), [0, -.55, -1]], waaierraam: [doos(-10.6, -.4, NOKVOET, NOKVOET + 5.3, K.z1 - 1.68, K.z1 - 1.68), [0, -.35, -1]],
      fotogewelf: [doos(-13, 1.9, 9.45, 15.6, EIND, EIND), [0, -.45, 1]],
      doorgang: [doos(K.x1, K.x1, 0, DOORGANG.h + 1.2, DOORGANG.z - 1.2, DOORGANG.z + 1.2), [-1, .02, -.35]], gordijn: [doos(-5.6, 3.4, 0, 7.45, DOEK, DOEK), [-.25, -.05, 1]] }[id];
    return { punten: B[0], kant: B[1] };
  }
  // Waar de kijker moet staan om die punten groot in beeld te krijgen, op elk formaat venster en zonder door een muur te gaan.
  function sta({ punten, kant, min = 2.2 }) {
    const m = [0, 1, 2].map(i => { const u = punten.map(p => p[i]); return (Math.min(...u) + Math.max(...u)) / 2 }), w = Math.max(1, doek.clientWidth * (aandeel || 1)), v = w / Math.max(1, doek.clientHeight), tv = Math.tan(.525) / (v < 1 ? Math.max(v, .55) : 1), th = tv * v, n = norm(kant); let uit = null;
    for (let r = min; r < 22; r += .15) {
      const o = m.map((q, i) => q + n[i] * r); o[1] = Math.max(1.3, o[1]); const in_ = binnen(o); if (uit?.in_ && !in_) break; const f = norm(vmin(m, o)), h = norm(kruis(f, [0, 1, 0])), u = kruis(h, f);
      const past = punten.every(p => { const d = vmin(p, o), z = punt(d, f); return z > .2 && Math.abs(punt(d, h) / z) < th * .84 && Math.abs(punt(d, u) / z) < tv * .8 }); uit = { x: o[0], y: o[1], z: o[2], kijk: Math.atan2(f[0], -f[2]), op: Math.asin(f[1]), in_ }; if (past && in_) break;
    } delete uit.in_; return uit;
  }
  function richt(id) { // loop naar een figuur en kijk ernaar
    if (s.wijze !== 'lopen') return; const f = bezoekers.flatMap(b => b.figuren.map(f => ({ ...f, muur: b.muur }))).find(f => f.wie === id); let p;
    if (f) { const mx = -5.5 - f.x, mz = 4 - f.z, l = Math.hypot(mx, mz) || 1; for (const [h, r] of [[0, 2.7], [.6, 2.7], [-.6, 2.7], [1.2, 2.5], [-1.2, 2.5], [2.2, 2.4], [-2.2, 2.4]]) { const c = Math.cos(h), q = Math.sin(h), x = f.x + (mx * c - mz * q) / l * r, z = f.z + (mx * q + mz * c) / l * r; if (vrij(x, z) && !(Math.abs(x) < 2.4 && Math.abs(z) < 2.4)) { s.x = x; s.z = z; break } } p = [f.x, /meisje|jongen|matroos|wagen/.test(id) ? .6 : .95, f.z] }
    if (!p) return; const dx = p[0] - s.x, dz = p[2] - s.z; s.kijk = Math.atan2(dx, -dz); s.op = klem(Math.atan2(p[1] - s.y, Math.hypot(dx, dz)), -.9, 1.1); vuil = true;
  }
  function toonDing(id, kader) { // de zaal blijft staan zoals hij is; het beeld en de uitleg komen ernaast
    if (los && !los.ding) toonLos(null); if (los?.figuur) toonLos(null, true); const vast = ZAALUITLEG[id].soort !== 'figuur', eerder = los?.thuis; let thuis = null, zicht = null; if (vast && s.wijze === 'lopen') { thuis = eerder || { x: s.x, y: s.y, z: s.z, kijk: s.kijk, op: s.op }; zicht = ruimte(id, kader?.length ? kader : null); if (id === 'gordijn') zetGordijn(false) } else if (eerder) { reis = null; Object.assign(s, eerder) } if (!kader && !vast) richt(id); let terug = s, figuur = null; const l = soortgenoten(id), n = l.indexOf(id), bij = kader?.length ? bezoekers.flatMap(b => b.figuren.map(f => ({ b, f }))).filter(q => q.f.wie === id).sort((p, q) => Math.hypot(p.f.x - kader[0][0], p.f.y - kader[0][1], p.f.z - kader[0][2]) - Math.hypot(q.f.x - kader[0][0], q.f.y - kader[0][1], q.f.z - kader[0][2]))[0] : bezoekers.flatMap(b => b.figuren.map(f => ({ b, f }))).find(q => q.f.wie === id);
    if (bij) { // midden het figuurtje om te draaien, links blijft de zaal zoals je hem zag
      figuur = bij; const { f } = bij, [r, h] = lijf(id), hoog = h - (h > 1.8 ? .1 : 0); kader = blokje(f.x, f.z, r, f.y, f.y + h); terug = { ...s, loop: true }; Object.assign(s, { wijze: 'draaien', doel: [f.x, f.y + hoog / 2, f.z], a: f.h + .5, b: .12, r: Math.max(hoog, r * 2.4) * 2.05 });
      schaduw(false, 'leeg'); // geen schaduw van de fontein op de figuur
    } los = { groep: 'ding_' + id, ding: id, terug, maat: figuur ? 1.6 : 1, kader: zicht?.punten || kader, figuur, thuis, zicht }; tocht = null; toets.clear(); vuil = true; opties.gekozen?.({ ding: id, nr: n, van: l.length, vorige: n > 0, volgende: n < l.length - 1 }); if (zicht) ga(s, sta(zicht)); // pas nu, want de indeling van de kijker is dan bekend
  }
  function toonLos(groep, stil) {
    if (los?.figuur) { Object.assign(s, los.terug); delete s.loop; los = null; vuil = true; if (stil) return; if (!groep) { opties.gekozen?.(null); return } }
    if (los?.ding && los.terug === s) { const thuis = los.thuis; los = null; vuil = true; if (thuis) groep ? Object.assign(s, thuis) : ga(s, thuis); if (!groep) { opties.gekozen?.(null); return } }
    if (bladnr(groep) >= 0) return toonBlad(klem(bladnr(groep), 0, bladen.length - 1));
    const vanBlad = !!gang; gang = null;
    if (!groep && los?.blad >= 0) { // terug in de zaal, recht voor het bericht dat open stond
      const { naar, blik, op } = staVoor(bladen[los.blad]); los = null; vanLopen = false; Object.assign(s, { wijze: 'lopen', y: HOOG, kijk: blik, op }); for (let i = 0; i < 40 && !vrij(...naar); i++) { naar[0] += (START.x - naar[0]) * .06; naar[1] += (START.z - naar[1]) * .06 } [s.x, s.z] = naar; vuil = true; opties.gekozen?.(null); return
    }
    if (groep) vanRond();
    if (!groep) { if (!los) return; Object.assign(s, los.terug); los = null; if (vanLopen) { s.wijze = 'lopen'; vanLopen = false } else if (vanBlad) Object.assign(s, { a: BEGIN.a, b: BEGIN.b, r: BEGIN.r, doel: [...BEGIN.doel] }); vuil = true; opties.gekozen?.(null); return }
    if (s.wijze === 'lopen') { naarBaan(); s.wijze = 'draaien'; vanLopen = true; toets.clear(); tocht = null }
    if (vanBlad) { if (vanLopen) naarBaan(); else Object.assign(s, { a: BEGIN.a, b: BEGIN.b, r: BEGIN.r, doel: [...BEGIN.doel] }); los = null } // van de muur terug naar de fontein
    const terug = los ? los.terug : { a: s.a, b: s.b, r: s.r, doel: [...s.doel] }, lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; los = { groep, terug };
    for (const d of dingen) if (hoort(d, groep)) for (let h = 0; h < 8; h++) { const p = [0, 1, 2].map(i => d.V.doos[h >> i & 1][i]); for (let i = 0; i < 3; i++) { const v = d.M[i] * p[0] + d.M[4 + i] * p[1] + d.M[8 + i] * p[2] + d.M[12 + i]; lo[i] = Math.min(lo[i], v); hi[i] = Math.max(hi[i], v) } }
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
    const g = eigen ? null : gang ? [[K.x0, K.x1], [.5, 5.6], [-2, K.z1]] : [[-4, 3], [-.3, 5.6 + 5 * zicht.uiteen], [-4, 4]]; if (g) g.forEach(([a, b], i) => s.doel[i] = klem(s.doel[i], a, b));
  }
  const rond = (a, b, z = 1) => { s.ra += a; s.rb = klem(s.rb + b, -.12, .3); s.rk = klem(s.rk * z, .8, 3); vuil = true };
  const vingers = new Map(); let knijp = 0, midden = null, schuift = false, tik = null, actief = null;
  doek.addEventListener('pointerleave', () => opties.wijst?.(-1)); doek.addEventListener('pointerdown', () => opties.wijst?.(-1)); doek.addEventListener('contextmenu', e => e.preventDefault());
  const lokaal = e => { const k = doek.getBoundingClientRect(); return [e.clientX - k.left, e.clientY - k.top] };
  doek.addEventListener('pointerdown', e => { if (!vingers.size || !actief) actief = vakBij(lokaal(e)[0]); slinger = s.wijze === 'lopen' && e.button === 2; schuift = e.button === 2 || e.button === 1 || e.shiftKey; midden = null; if (e.button === 1) e.preventDefault(); tik = vingers.size || e.button ? null : [e.clientX, e.clientY, e.timeStamp]; vingers.set(e.pointerId, [e.clientX, e.clientY]); try { doek.setPointerCapture(e.pointerId) } catch { } knijp = 0 });
  const laat = e => { vingers.delete(e.pointerId); knijp = 0 }; doek.addEventListener('pointerup', e => {
    if (tik && actief?.pas && /^deur_/.test(los?.groep) && Math.hypot(e.clientX - tik[0], e.clientY - tik[1]) < 7 && e.timeStamp - tik[2] < 600) wissel(los.groep); // het losse deurtje rechts in beeld
    if (tik && !s.alleen && s.wijze !== 'foto' && !actief?.pas && zicht.uiteen === zicht.doel && Math.hypot(e.clientX - tik[0], e.clientY - tik[1]) < 7 && e.timeStamp - tik[2] < 600) { const g = prik(...lokaal(e)), D = opDing(...lokaal(e)), ver = Math.hypot(...[0, 2].map(i => camera(actief?.q || s)[0][i])); if (D && (g ? D.mens && D.t < ver - .4 : D.mens || opBericht(...lokaal(e), true) < 0)) toonDing(D.id, D.punten); else if (g) { if (/^deur_/.test(g)) wissel(g); if (g !== los?.groep) toonLos(g) } else { const n = opBericht(...lokaal(e), true); if (n >= 0) opties.bericht?.(n); else if (s.wijze === 'lopen') loopNaar(...lokaal(e)) } }
    tik = null; slinger = false; laat(e);
  }); doek.addEventListener('pointercancel', laat);
  const begrens = (vk = vakBij(doek.clientWidth - 1)) => { const s = vk.q; if (vk.pas) { s.r = klem(s.r, los.maat * .5, los.maat * 4); s.b = klem(s.b, -1.45, 1.45); return } s.r = klem(s.r, 1.6, kaal() ? 26 : 13); s.b = klem(s.b, Math.max(-.12, Math.asin(klem((LAAG - s.doel[1]) / s.r, -1, 1))), 1.5) };
  doek.addEventListener('pointermove', e => {
    const q = vingers.get(e.pointerId); if (!q) { if (e.pointerType === 'mouse' && !s.alleen) { const zij = opDame(...lokaal(e)), D = zij || s.wijze === 'foto' ? null : opDing(...lokaal(e)), m = zij ? 'dame' : s.wijze === 'foto' ? -1 : opBericht(...lokaal(e), true), n = D && !D.achter && (D.mens || m < 0) ? D.id : m; doek.style.cursor = zij || typeof n === 'string' || (n >= 0 && opBericht(...lokaal(e)) >= 0) || opDeur(...lokaal(e)) ? 'pointer' : ''; opties.wijst?.(n, ...lokaal(e)) } return } const dx = e.clientX - q[0], dy = e.clientY - q[1]; vingers.set(e.pointerId, [e.clientX, e.clientY]);
    if (vingers.size === 2) { const [a, b] = [...vingers.values()], l = Math.hypot(a[0] - b[0], a[1] - b[1]), q = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; if (knijp && s.wijze === 'rond') { rond(0, 0, l / knijp) } else if (knijp && s.wijze === 'draaien') { actief.q.r *= knijp / l; if (midden) pan(q[0] - midden[0], q[1] - midden[1], actief) } else if (knijp && s.wijze === 'lopen') { tocht = null; duw = klem(duw + (l - knijp) * .012, -3, 3) } knijp = l; midden = q }
    else if (slinger) rondje(-dx * .006);
    else if (s.wijze === 'lopen') { if (reis?.q === s) reis = null; if (!tik || Math.hypot(e.clientX - tik[0], e.clientY - tik[1]) > 7) tocht = null; s.kijk -= dx * .0042; s.op = klem(s.op + dy * .0035, -.9, 1.1) }
    else if (s.wijze === 'rond') rond(-dx * .006, dy * .004);
    else if (s.wijze === 'draaien') {
      if (actief.q.loop) { actief.q.kijk -= dx * .0042; actief.q.op = klem(actief.q.op + dy * .0035, -.9, 1.1) } else if (schuift || (gang && !actief.pas)) pan(dx, dy, actief); else { actief.q.a -= dx * .006; actief.q.b += dy * .005 }
    }
    begrens(actief); vuil = true;
  });
  doek.addEventListener('wheel', e => { if (s.wijze === 'foto' || !(e.ctrlKey || document.activeElement === doek)) return; e.preventDefault(); if (s.wijze === 'lopen') { tocht = null; duw = klem(duw - e.deltaY * (e.deltaMode ? .2 : .006), -3, 3); return } if (s.wijze === 'rond') return rond(0, 0, Math.exp(-e.deltaY * .001)); const vk = vakBij(lokaal(e)[0]); vk.q.r *= Math.exp(e.deltaY * .001); begrens(vk); vuil = true }, { passive: false });
  doek.addEventListener('keydown', e => {
    const k = e.key.toLowerCase(); if (k === 'escape' && los) return toonLos(null); if (k === 'enter' && s.wijze !== 'foto' && !s.alleen && !gang && !los) return toonLos(volgorde()[0]); if (e.ctrlKey || e.metaKey || e.altKey) return;
    if (s.wijze === 'lopen' && LOOP.includes(k)) { toets.add(k); if (k !== 'shift') e.preventDefault() }
    if (s.wijze === 'lopen' && '+=-'.includes(k)) { stoot(k === '-' ? -1 : 1); e.preventDefault() }
    if (s.wijze === 'rond') { const m = { arrowleft: [-.1, 0], arrowright: [.1, 0], arrowup: [0, .05], arrowdown: [0, -.05], '+': [0, 0, 1.12], '=': [0, 0, 1.12], '-': [0, 0, .89] }[k]; if (m) { rond(...m); e.preventDefault() } return }
    if (s.wijze !== 'draaien') return; const P = { arrowleft: [40, 0], arrowright: [-40, 0], arrowup: [0, 40], arrowdown: [0, -40] }[k];
    if (P && e.shiftKey) { pan(...P); vuil = true; e.preventDefault() }
    else { const m = { arrowleft: [-.1, 0, 1], arrowright: [.1, 0, 1], arrowup: [0, .07, 1], arrowdown: [0, -.07, 1], '+': [0, 0, .9], '=': [0, 0, .9], '-': [0, 0, 1.1] }[k]; if (m) { const { q } = vakBij(doek.clientWidth - 1); q.a += m[0]; q.b += m[1]; q.r *= m[2]; begrens(); vuil = true; e.preventDefault() } }
  });
  doek.addEventListener('keyup', e => toets.delete(e.key.toLowerCase())); doek.addEventListener('blur', () => toets.clear());
  const stoot = n => { tocht = null; duw = klem(duw + n * .9, -3, 3) };
  requestAnimationFrame(beeld);

  return {
    wijze(w) { toonLos(null); if (reis?.q === s && 'x' in reis.naar) Object.assign(s, reis.naar); reis = null; if (w !== 'foto' && w !== 'rond') vanRond(); if (w === 'rond') { s.ra = s.rb = 0; s.rk = 1 } if (w === 'foto' && deur.meteenDicht()) { deur.zet(0); opties.deuren?.(false) } if (w === 'draaien' && s.wijze === 'lopen') naarBaan(); if (w === 'lopen' && s.wijze === 'draaien') naarVloer(); gang = null; duw = 0; straal = 0; houd.rond = houd.hoogte = 0; if (w !== 'draaien') { zicht.stijl = 'dekkend'; if (zicht.uiteen) { zicht.doel = 0; schuifNaar(0); schaduw(false) } zicht.doel = 0 } if ((w === 'foto') !== (s.wijze === 'foto')) schaduw(w === 'foto'); s.wijze = w; toets.clear(); tocht = null; stok.x = stok.y = 0; vuil = true },
    async stijl(v) { zicht.stijl = v; vuil = true; if (v !== 'dekkend' && !lijnenKlaar) await maakLijnen() },
    uiteen(v) { zicht.doel = v ? 1 : 0; vuil = true }, zicht, deuren,
    kies: toonLos, get los() { return los?.groep }, prik,
    // volgende of vorige soort onderdeel, van boven naar beneden
    stap(n) { if (los?.ding) { const l = soortgenoten(los.ding), k = l[l.indexOf(los.ding) + n]; if (k) toonDing(k); return } if (los?.blad >= 0) return toonBlad(klem(los.blad + n, 0, bladen.length - 1)); const l = volgorde(), t = los && uitleg(los.groep).titel, g = l[l.findIndex(q => uitleg(q).titel === t) + n]; if (g) toonLos(g) },
    houd(n, v) { houd[n] = v; vuil = true }, stok(x, y) { stok.x = x; stok.y = y }, vrij, begin() { gang = null; toonLos(null); reis = null; const f = zicht.uiteen ** 2 * (3 - 2 * zicht.uiteen); s.a = BEGIN.a; s.b = BEGIN.b; s.r = BEGIN.r * (1 + 1.05 * f); s.doel = [...BEGIN.doel]; s.doel[1] += 2.5 * f; Object.assign(s, START); tocht = null; duw = 0; vuil = true },
    blijf(v) { vanLopen = v }, get blad() { return los?.blad ?? -1 }, get ding() { return los?.ding }, get sta() { return los?.figuur ? los.terug : los?.thuis ? { ...s, ...los.thuis } : s }, opDing, toonDing, vlaggen, berichten: bladen.length, omvang, zoom(f) { if (s.wijze === 'lopen') return stoot(f < 1 ? 1 : -1); if (s.wijze === 'rond') return rond(0, 0, 1 / f); vakBij(doek.clientWidth - 1).q.r *= f; begrens(); vuil = true }, verdeel(v) { if (v !== aandeel) { aandeel = v; if (gang) { const n = voor(gang.nr); n.a = gang.naar.a; gang.naar = n; if (reis) reis.naar = n; else Object.assign(gang.q, n, { doel: [...n.doel] }) } else if (los?.zicht) ga(s, sta(los.zicht)); vuil = true } },
    gordijn: zetGordijn, get gordijnOpen() { return !!gordijnstand.doel },
    water(v) { spuit = v; vuil = true }, get spuit() { return spuit }, bezoekers, oor: () => camera(vakken()[0].q).slice(0, 2), inZicht: () => inZicht && metZaal(),
    kant, boven, naarWat, loopNaar, get onderweg() { return !!tocht }, stand(o) { reis = null; Object.assign(s, o); vuil = true }, nuTekenen, staat: s, hangt: bladen.map(({ muur, u, w, titel }) => ({ muur, u, w, titel })), palen, delen: dingen.length, groepen,
  };
}
async function haal(url, voortgang) {
  const r = await fetch(url); if (!r.ok) throw new Error('model niet gevonden'); const n = +r.headers.get('content-length');
  if (!r.body || !n || !voortgang) return r.arrayBuffer();
  const l = r.body.getReader(), d = []; let k = 0; for (; ;) { const { done, value } = await l.read(); if (done) break; d.push(value); k += value.length; voortgang(Math.min(1, k / n)) }
  return new Blob(d).arrayBuffer();
}
