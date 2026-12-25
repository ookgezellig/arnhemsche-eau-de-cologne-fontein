// Kleine softwarerenderer: leest STL-bestanden en schrijft per beeldpunt diepte, normaal en onderdeelnummer.
// Gebruik: node render.mjs opdracht.json   (opdracht: {meshes:[{stl,m}], views:[{...}]})
import fs from 'node:fs'
const job=JSON.parse(fs.readFileSync(process.argv[2],'utf8')),cache={}
function stl(f){ if(cache[f])return cache[f]
  const b=fs.readFileSync(f);let P
  if(b.subarray(0,5).toString()==='solid'&&b.length!==84+50*b.readUInt32LE(80)){const v=[];for(const m of b.toString().matchAll(/vertex\s+(\S+)\s+(\S+)\s+(\S+)/g))v.push(+m[1],+m[2],+m[3]);P=Float32Array.from(v)}
  else{const n=b.readUInt32LE(80);P=new Float32Array(n*9);for(let i=0;i<n;i++)for(let j=0;j<9;j++)P[i*9+j]=b.readFloatLE(84+i*50+12+j*4)}
  return cache[f]=P}
for(const v of job.views){
  const{W,H,out,o,r,u,f,k,cx,cy,persp,clip,only}=v,z=new Float32Array(W*H).fill(1e9),id=new Int16Array(W*H).fill(-1),nn=new Float32Array(W*H*3)
  job.meshes.forEach((me,mi)=>{ if(only&&!only.includes(mi))return
    const P=stl(me.stl),M=me.m,q=new Float64Array(9),s=new Float64Array(9)
    for(let t=0;t<P.length;t+=9){
      for(let j=0;j<3;j++){const a=P[t+j*3],b=P[t+j*3+1],c=P[t+j*3+2];for(let i=0;i<3;i++)q[j*3+i]=M[i][0]*a+M[i][1]*b+M[i][2]*c+M[i][3]}
      let bad=false
      for(let j=0;j<3;j++){const x=q[j*3]-o[0],y=q[j*3+1]-o[1],w=q[j*3+2]-o[2],d=x*f[0]+y*f[1]+w*f[2],a=x*r[0]+y*r[1]+w*r[2],b=x*u[0]+y*u[1]+w*u[2]
        if(persp&&d<1){bad=true;break}
        const kk=persp?k/d:k;s[j*3]=cx+a*kk;s[j*3+1]=cy-b*kk;s[j*3+2]=d}
      if(bad)continue
      const x0=s[0],y0=s[1],x1=s[3],y1=s[4],x2=s[6],y2=s[7],A=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0);if(Math.abs(A)<1e-9)continue
      const a=Math.max(0,Math.ceil(Math.min(x0,x1,x2)-.5)),b=Math.min(W-1,Math.floor(Math.max(x0,x1,x2)-.5)),c=Math.max(0,Math.ceil(Math.min(y0,y1,y2)-.5)),e=Math.min(H-1,Math.floor(Math.max(y0,y1,y2)-.5));if(a>b||c>e)continue
      const e1=[q[3]-q[0],q[4]-q[1],q[5]-q[2]],e2=[q[6]-q[0],q[7]-q[1],q[8]-q[2]];let n=[e1[1]*e2[2]-e1[2]*e2[1],e1[2]*e2[0]-e1[0]*e2[2],e1[0]*e2[1]-e1[1]*e2[0]];const l=Math.hypot(...n)||1;n=n.map(g=>g/l)
      const i0=1/s[2],i1=1/s[5],i2=1/s[8]
      for(let y=c;y<=e;y++)for(let x=a;x<=b;x++){const px=x+.5,py=y+.5
        const w1=((px-x0)*(y2-y0)-(x2-x0)*(py-y0))/A,w2=((x1-x0)*(py-y0)-(px-x0)*(y1-y0))/A,w0=1-w1-w2
        if(w0<-1e-9||w1<-1e-9||w2<-1e-9)continue
        const d=persp?1/(w0*i0+w1*i1+w2*i2):w0*s[2]+w1*s[5]+w2*s[8];if(clip!=null&&d<clip)continue
        const g=y*W+x;if(d<z[g]){z[g]=d;id[g]=mi;nn[g*3]=n[0];nn[g*3+1]=n[1];nn[g*3+2]=n[2]}}}})
  fs.writeFileSync(out+'.z',Buffer.from(z.buffer));fs.writeFileSync(out+'.id',Buffer.from(id.buffer));fs.writeFileSync(out+'.n',Buffer.from(nn.buffer))}
