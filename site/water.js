// De drie waterstralen, van de tuiten aan de zuil naar de drie kommen. Begin en richting volgen uit het model, de loop is die van een vrije worp.
// Hoe sterk het reukwater spoot en hoe dik de straal was, staat in geen bron: dat is hier gekozen.
const VS = `#version 300 es
layout(location=0) in vec2 a; uniform mat4 PV; uniform vec3 oog,van,naar,schijf; uniform float klok,soort,helling,scherm; out vec3 w,N; out vec2 q;
vec3 baan(float t){ vec3 d=naar-van; float l=length(d.xz); return vec3(van.x+d.x*t,van.y+l*helling*t+(d.y-l*helling)*t*t,van.z+d.z*t); }
void main(){ q=a;
  if(soort<.5){ vec3 p=baan(a.x), r=normalize(baan(a.x+.01)-baan(a.x-.01)), z=normalize(cross(r,vec3(0.,1.,0.))), y=cross(z,r);
    p+=(z*sin(klok*7.-a.x*13.)+y*sin(klok*9.3-a.x*17.))*.006*a.x*a.x;
    float d=mix(.0125,.0085,a.x)*(1.+.16*sin(a.x*60.-klok*38.)*a.x+.1*sin(a.x*131.-klok*61.)*a.x); N=z*cos(a.y)+y*sin(a.y); w=p+N*d; }
  else if(soort<1.5){ float r=a.x*schijf.x; w=vec3(schijf.y+r*cos(a.y),naar.y,schijf.z+r*sin(a.y)); float e=length(w.xz-naar.xz), g=.0035*exp(-e*3.2)*(1.-a.x*.7); w.y+=g*sin(e*62.-klok*13.); N=vec3(0.,1.,0.); }
  else { float k=a.x*91.7, t=fract(klok*1.9+a.y), h=6.283*fract(k*7.13), v=.12+.34*fract(k*3.77); w=naar+vec3(cos(h)*v*t*.5,(.5+.9*fract(k*5.31))*t*.42-.62*t*t,sin(h)*v*t*.5); w.y=max(w.y,naar.y-.02); N=vec3(0.,1.,0.); }
  gl_Position=PV*vec4(w,1.); gl_PointSize=clamp(.011*scherm/gl_Position.w,1.,9.); }`;
const FS = `#version 300 es
precision highp float; in vec3 w,N; in vec2 q; uniform vec3 oog,naar; uniform float klok,soort; out vec4 uit;
void main(){ vec3 V=normalize(oog-w), n=normalize(N); float a;
  if(soort>.5&&soort<1.5){ vec2 d=w.xz-naar.xz; float e=length(d), g=cos(e*62.-klok*13.)*.3*exp(-e*3.2); n=normalize(vec3(-d.x/max(e,.001)*g+.03*sin(w.z*31.+klok*2.1),1.,-d.y/max(e,.001)*g+.03*sin(w.x*27.-klok*1.7))); }
  if(soort>1.5){ vec2 p=gl_PointCoord-.5; if(dot(p,p)>.25) discard; n=normalize(vec3(p.x,-p.y,.6)); }
  float f=pow(1.-abs(dot(n,V)),3.); vec3 R=reflect(-V,n); float raam=smoothstep(.2,.8,sin(atan(R.z,R.x)*3.+.9))*smoothstep(-.05,.3,R.y), zon=pow(max(dot(R,normalize(vec3(-.52,.78,.62))),0.),60.);
  vec3 c=vec3(.80,.66,.33); c=mix(c,vec3(.98,.93,.78),.25+.6*f)+vec3(.5,.48,.4)*raam*.55+vec3(1.,.96,.82)*zon;
  a=soort<.5?.62+.38*f+.2*sin(q.x*40.-klok*30.)*q.x*.6:soort<1.5?.5+.4*f:.75; uit=vec4(min(c,1.),clamp(a,0.,1.)); }`;
export function maakWater(gl, maakProg, stralen) {
  const prog = maakProg(VS, FS), los = (d, wijs) => { const vao = gl.createVertexArray(); gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(d), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.bindVertexArray(null); return { vao, n: d.length / 2, wijs } };
  const net = (m, n) => { const d = []; for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) for (const [a, b] of [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]) d.push((j + a) / m, (i + b) / n * 2 * Math.PI); return d };
  const vorm = [los(net(70, 9), gl.TRIANGLES), los(net(34, 40), gl.TRIANGLES), los(Array.from({ length: 46 }, (_, i) => [i / 46, (i * .6180339) % 1]).flat(), gl.POINTS)];
  return (PV, oog, klok) => {
    const u = prog.u; gl.useProgram(prog.p); gl.uniformMatrix4fv(u.PV, false, PV); gl.uniform3fv(u.oog, oog); gl.uniform1f(u.klok, klok); gl.uniform1f(u.scherm, gl.drawingBufferHeight);
    gl.disable(gl.CULL_FACE); gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false);
    for (const k of [1, 0, 2]) { gl.uniform1f(u.soort, k); gl.bindVertexArray(vorm[k].vao); for (const s of stralen) { gl.uniform3fv(u.van, s.van); gl.uniform3fv(u.naar, s.naar); gl.uniform3fv(u.schijf, s.schijf); gl.uniform1f(u.helling, s.helling); gl.drawArrays(vorm[k].wijs, 0, vorm[k].n) } }
    gl.depthMask(true); gl.disable(gl.BLEND);
  };
}
