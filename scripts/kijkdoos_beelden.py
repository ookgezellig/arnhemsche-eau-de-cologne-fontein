"""Maakt de beelden voor de kijkdoos: muren, gordijn, vloer, fontein in laagjes en bezoekers.

Alles komt uit de zaal van de website (site/zaal.js), recht van voren gezien, dus zonder perspectief.
Het bestand zaal.js zelf blijft zoals het is: de camera en de keuze van onderdelen worden alleen in deze browser vervangen.
Gebruikt door scripts/kijkdoos.py.
"""
import base64,functools,http.server,io,pathlib,threading
import numpy as np
from PIL import Image
W=pathlib.Path(__file__).resolve().parents[1]
VERVANG=[('function camerabeeld(vk) {','function camerabeeld(vk) { if (window.vast) return window.vast;'),
 ('for (const d of l) { if (d.uit ||','for (const d of l) { if (window.sla?.(d) || d.uit ||'),
 ("else gl.clearColor(.12, .09, .08, 1)","else gl.clearColor(...(window.grond || [.12, .09, .08]), 1)"),
 ('if (!b.zweeft) {','if (!window.geenVlek && !b.zweeft) {'),
 ('const op = pas ? []','const op = pas || window.geenBlad ? []'),
 ('  return {\n    wijze(w)','  return {\n    dingen, gl,\n    wijze(w)')]
HTML='<!doctype html><style>body{margin:0}canvas{width:%dpx;height:%dpx;display:block}</style><canvas id="d"></canvas><script type="module">import{start}from"/site/zaal.js";window.zonderWijk=1;window.F=await start(document.getElementById("d"));F.water(false);window.klaar=1</script>'
JS='''([vast,oog,soort,groep,grond])=>{const d=document.getElementById('d');window.vast=[new Float32Array(vast),oog];window.grond=grond;window.geenVlek=soort!=='zaal';window.geenBlad=soort!=='zaal';
 const G=new Set(groep||[]);const isF=new Set(F.dingen);window.sla=q=>soort==='zaal'?isF.has(q):soort==='fontein'?!(isF.has(q)&&G.has(q.naam)):true;
 F.bezoekers.forEach((b,i)=>b.aan=soort!=='fontein'&&G.has(i)?1:0);d.width=d.clientWidth*devicePixelRatio;d.height=d.clientHeight*devicePixelRatio;F.nuTekenen();return d.toDataURL('image/png')}'''
# De ridders en de panelen komen uit de bouwplaat: daar zijn de zwaardjes en de stangen met een punt al weggehaald.
RUIL='''([naam,P,N])=>{const g=F.gl,d=F.dingen.find(d=>d.naam===naam);if(!d)throw naam;const v=g.createVertexArray();g.bindVertexArray(v);[P,N].forEach((a,i)=>{g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,new Float32Array(Uint8Array.from(atob(a),c=>c.charCodeAt(0)).buffer),g.STATIC_DRAW);g.enableVertexAttribArray(i);g.vertexAttribPointer(i,3,g.FLOAT,false,0,0)});g.bindVertexArray(null);
 Object.assign(d,{vao:v,t:0,n:atob(P).length/12,M:new Float32Array([1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]),doos:[[-9,-9,-9],[9,9,9]],dubbel:true})}'''
def zonder_wapens():
    import re,trimesh
    from bouwplaat import zonder_zwaard,zonder_spits
    from exporteren import lees
    from teken import scene
    for m in scene(lambda n:re.match(r'ridder_\d|(wand|deur)_goud_v',n)):
        A=np.array(m['m']);V=lees(m['stl'])
        if m['key'] in('ridder_links','ridder_midden','ridder_rechts'):V=zonder_zwaard(V,m['key'])
        V=V@A[:,:3].T+A[:,3]
        if '_goud_' in m['naam']:V=zonder_spits(V,m['naam'])
        V=np.stack([V[...,0],V[...,2],-V[...,1]],-1)*.012
        T=trimesh.Trimesh(V.reshape(-1,3),np.arange(V.size//3).reshape(-1,3),process=False);T.merge_vertices();yield m['naam'],T.vertices[T.faces],(T.vertex_normals[T.faces] if m['naam'][0]=='r' else np.repeat(T.face_normals[:,None],3,1))
class Stil(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
class Server(http.server.ThreadingHTTPServer):
    request_queue_size=128 # standaard 5, en dan valt er soms een bestand weg
class Kamer:
    """with Kamer() as k: k.beeld(...)"""
    B,WIE=1500,10 # grootte van het venster (de beelden zijn twee keer zo groot) en het aantal groepjes bezoekers zonder de kranten
    def __enter__(self):
        from playwright.sync_api import sync_playwright
        self.s=Server(('127.0.0.1',0),functools.partial(Stil,directory=str(W)));threading.Thread(target=self.s.serve_forever,daemon=True).start()
        self.pw=sync_playwright().start();self.b=self.pw.chromium.launch(args=['--use-angle=d3d11','--ignore-gpu-blocklist']);u=f'http://127.0.0.1:{self.s.server_port}';p=self.p=self.b.new_page(viewport=dict(width=self.B,height=self.B),device_scale_factor=2)
        t=(W/'site/zaal.js').read_text('utf-8').replace('\r\n','\n')
        for a,b in VERVANG:
            if t.count(a)!=1:raise SystemExit(f'zaal.js is veranderd, niet precies 1 keer gevonden: {a} ({t.count(a)})')
            t=t.replace(a,b)
        p.route('**/site/zaal.js',lambda r:r.fulfill(body=t,content_type='text/javascript'));p.route('**/kamer.html',lambda r:r.fulfill(body=HTML%(300,300),content_type='text/html'))
        p.on('pageerror',lambda e:print('fout in de pagina:',e));mis=[];p.on('console',lambda m:mis.append(m.text) if 'zonder plooien' in m.text else None);p.goto(u+'/kamer.html');p.wait_for_function('window.klaar&&F.bezoekers.length>=AANTAL'.replace('AANTAL',str(self.WIE)),timeout=60000,polling=500);p.wait_for_timeout(1500)
        p.evaluate('n=>{window.requestAnimationFrame=()=>0;const d=document.getElementById("d");d.style.width=d.style.height=n+"px"}',self.B);p.wait_for_timeout(300)
        if mis:raise SystemExit('Het gordijn is niet goed geladen: '+mis[0])
        e=lambda a:base64.b64encode(np.ascontiguousarray(a,'<f4').tobytes()).decode()
        for n,P,N in zonder_wapens():p.evaluate(RUIL,[n,e(P),e(N)])
        return self
    def __exit__(self,*a):self.b.close();self.pw.stop();self.s.shutdown()
    def beeld(self,r,u,mid,b,h,voor,achter,soort,groep=None,doorzichtig=True):
        """r en u: richting naar rechts en omhoog. mid: midden van het beeld. b en h: maten in meters. voor en achter: afstand langs de kijkrichting waar het beeld begint en eindigt."""
        r,u,mid=map(lambda v:np.array(v,float),(r,u,mid));n=np.cross(r,u);z=max(b,h);P=np.eye(4);P[0,:3]=r*2/z;P[0,3]=-r@mid*2/z;P[1,:3]=u*2/z;P[1,3]=-u@mid*2/z;d=2/(achter-voor);P[2,:3]=-n*d;P[2,3]=(n@mid-voor)*d-1
        def neem(g):return np.asarray(Image.open(io.BytesIO(base64.b64decode(self.p.evaluate(JS,[P.T.ravel().tolist(),(mid+n*12).tolist(),soort,groep,g]).split(',')[1]))).convert('RGB')).astype(float)
        a=neem([0,0,0]);N=len(a);x,y=round(N*(1-b/z)/2),round(N*(1-h/z)/2);sn=np.s_[y:N-y,x:N-x]
        if not doorzichtig:return Image.fromarray(a[sn].astype('uint8'))
        w=neem([1,1,1]);al=(1-(w-a).max(2)/255).clip(0,1);kl=(a/np.maximum(al,1/255)[...,None]).clip(0,255);return Image.fromarray(np.dstack([kl,al*255]).round().astype('uint8')[sn],'RGBA')
