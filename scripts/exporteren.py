"""Maakt de printbestanden en de kijkmodellen.

Gebruik (vanuit de hoofdmap van het project):
  python scripts/exporteren.py inlezen <map met STL's> <plaatsing.json> <kleuren.json>
      zet de STL's uit het CAD-programma in printstand en schrijft 3d-modellen/onderdelen.json
  python scripts/exporteren.py maken
      schrijft de 3MF-bestanden (per printstuk, met kleuren) en de GLB-modellen
"""
import json,os,re,struct,sys,zipfile,collections
import numpy as np
HOOFD=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STL=os.path.join(HOOFD,'3d-modellen','printen','stl');MF=os.path.join(HOOFD,'3d-modellen','printen','3mf');KIJK=os.path.join(HOOFD,'3d-modellen','bekijken');LIJST=os.path.join(HOOFD,'3d-modellen','onderdelen.json')
KLEURNAAM={(185,146,63):'goud',(143,151,155):'zinkgrijs',(163,58,48):'steenrood',(47,93,76):'donkergroen',(239,230,207):'creme',(44,44,48):'zwart',(29,77,102):'donkerblauw',(157,191,182):'doorschijnend lichtgroen',(75,92,87):'doorschijnend donkergroen',(201,162,74):'messing'}
OM=np.diag([1.,-1.,-1.]);RUG=np.array([[1.,0,0],[0,0,1],[0,-1,0]]);BUIK=np.array([[1.,0,0],[0,0,-1],[0,1,0]])
STAND={'blad':OM,'kern':OM,'reservoir':OM,'reservoir_band':OM,'reservoir_lijst':OM,'reservoir_rank':OM,'reservoir_rank_band':OM,'leeuwenkop':OM,'schaal':OM,'schaal_blad':OM,'afvoer_schuin_vl':OM,'afvoer_schuin_vr':OM,'afvoer_schuin_al':OM,'afvoer':BUIK,'schaal_band':OM,'schaal_sier':OM,'schaal_lijst':OM,'wand_vlak':RUG,'wand_rood':RUG,'wand_goud':RUG,'wand_groen':RUG,'opschrift':RUG,'nopje':BUIK}
def stand(k):
    k=re.sub(r'_?\d$','',k);return STAND.get(k,np.eye(3))
def lees(f):
    b=open(f,'rb').read();n=struct.unpack('<I',b[80:84])[0];return np.frombuffer(b[84:],np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]),n)['v'].astype(float)
def schrijf(f,V):
    N=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]);N/=np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None];d=np.zeros(len(V),np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]));d['n']=N;d['v']=V
    open(f,'wb').write(b'Arnhemsche Eau de Cologne-fontein circa 1:12,8, mm'.ljust(80)+struct.pack('<I',len(V))+d.tobytes())
def plaats(p):
    x=np.array(p['x'],float);z=np.array(p['z'],float);return np.c_[x,np.cross(z,x),z],np.array(p['o'],float)
# printstukken: naam -> (onderdelen in een stuk, eerste geplaatste exemplaar bepaalt de onderlinge ligging)
def groepen(P):
    G=collections.OrderedDict()
    for p in P:
        n,f=p['name'],p['key']
        m=re.match(r'(wand_\w+?|opschrift)_([vral])(\d)$',n);z=re.match(r'(zuil_rood|zuil_goud|leeuw)_([vral]\d)$',n)
        v=re.match(r'wand_vlak_([ra])(\d)$',n)
        vk=re.search(r'_v(\d)',n);zij=lambda:'midden' if vk[1]=='2' else 'zij'   # de voorwand met deurtjes, zie scripts/kastjes.py
        if f.startswith('kastwand') or (n.startswith('opschrift_v') and any(q['key'].startswith('kastwand') for q in P)):G.setdefault('voorwand_'+{'1':'arnhemsche','2':'eau-de-cologne','3':'fabriek'}[vk[1]],collections.OrderedDict()).setdefault('',[]).append(p);continue
        if n.startswith('deur_'):G.setdefault('deurtje_'+zij()+'_'+{'l':'links','r':'rechts'}[n[-1]],collections.OrderedDict()).setdefault(vk[1],[]).append(p);continue
        if n.startswith('kastje_'):G.setdefault('kastje_'+zij(),collections.OrderedDict()).setdefault(vk[1],[]).append(p);continue
        if n.startswith('kastfles_'):G.setdefault(f.rsplit('_',1)[0].replace('_','-').replace('flessenrij-','flessenrij_'),collections.OrderedDict()).setdefault(n[-4:],[]).append(p);continue
        if v:g=('wandpaneel_vlak_'+{'1':'links','2':'midden','3':'rechts'}[v[2]],v[1])
        elif m:g=('wandpaneel_'+{'1':'arnhemsche','2':'eau-de-cologne','3':'fabriek'}[m[3]],m[2])
        elif z:g=({'v1':'zuiltje_hoek_voor','l4':'zuiltje_hoek_links'}.get(z[2],'zuiltje'),z[2])
        elif n.startswith('blad_') and not f=='blad':g=('flessenblad_'+{'lv':'linksvoor','rv':'rechtsvoor','la':'linksachter','ra':'rechtsachter'}[n.split('_')[1]],'')
        elif n.startswith('ring_'):q=n.split('_');g=('flessenring_'+{'a':'slank','b':'glas'}[q[1]]+'_'+q[2],q[4])
        elif n.startswith('kom_'):g=('kom_'+{'vl':'linksvoor','vr':'rechtsvoor','al':'linksachter'}[n.split('_')[-1]],'')
        elif n.startswith(('reservoir','leeuwenkop')):g=('reservoir','')
        elif n.startswith('ridderbasis'):g=('ridderbasis','')
        elif n.startswith('schaal'):g=('leeuwenschaal','')
        elif re.match('wapen_',n):g=('wapen_'+n.split('_')[1],'')
        elif f=='blad':g=('toonbankblad',n)
        else:g=(f,n)
        G.setdefault(g[0],collections.OrderedDict()).setdefault(g[1],[]).append(p)
    return G
def las(V,stap=1e-4):
    q=np.round(V.reshape(-1,3)/stap).astype(np.int64);_,i,j=np.unique(q,axis=0,return_index=True,return_inverse=True);F=j.reshape(-1,3);F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])];return V.reshape(-1,3)[i],F
def inlezen(map_,pl,kl):
    P=json.load(open(pl));K=json.load(open(kl));uit=[];off={}
    for p in P:
        key=p['file']+(p['args'][-1] if p['args'] else '');R0=stand(key)
        if key not in off:
            V=lees(os.path.join(map_,key+'.stl'))@R0.T;o=-np.array([*((V.reshape(-1,3).min(0)+V.reshape(-1,3).max(0))/2)[:2],V[...,2].min()]);off[key]=o;schrijf(os.path.join(STL,key+'.stl'),V+o)
        A,t=plaats(p);B=A@R0.T;uit.append(dict(name=p['name'],key=key,kleur=K[p['file']],m=np.c_[B,t-B@off[key]].round(6).tolist()))
    for f in os.listdir(STL):   # onderdelen die niet meer bestaan
        if f.endswith('.stl') and f[:-4] not in off:os.remove(os.path.join(STL,f));print('weg:',f)
    json.dump(uit,open(LIJST,'w'),indent=0);print(len(off),'STL-bestanden,',len(uit),'geplaatste onderdelen')
def maak3mf(P):
    T=[]
    for f in os.listdir(MF):os.remove(os.path.join(MF,f)) if f.endswith('.3mf') else None
    for g,ex in groepen(P).items():
        L=next(iter(ex.values()));hoofd=L[0];H=np.array(hoofd['m']);Hi=np.linalg.inv(H[:,:3])
        if g.startswith('stang'):continue
        kl=[];obj=[];cmp=[];lo=np.full(3,1e9);hi=-lo;oid=2
        for p in L:
            M=np.array(p['m']);A=Hi@M[:,:3];t=Hi@(M[:,3]-H[:,3]);V=lees(os.path.join(STL,p['key']+'.stl'))@A.T+t;v,F=las(V);lo=np.minimum(lo,v.min(0));hi=np.maximum(hi,v.max(0))
            c=tuple(p['kleur']);kl.append(c) if c not in kl else None
            obj.append((oid,p['key'],kl.index(c),v,F));cmp.append(oid);oid+=1
        s=['<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><metadata name="Title">'+g+'</metadata><resources><basematerials id="1">'+''.join('<base name="%s" displaycolor="#%02X%02X%02XFF"/>'%(KLEURNAAM[c],*c) for c in kl)+'</basematerials>']
        for i,n,k,v,F in obj:
            v=v-np.array([*(lo+hi)[:2]/2,lo[2]])
            s.append(f'<object id="{i}" name="{n} ({KLEURNAAM[kl[k]]})" type="model" pid="1" pindex="{k}"><mesh><vertices>'+''.join('<vertex x="%.4f" y="%.4f" z="%.4f"/>'%tuple(a) for a in v)+'</vertices><triangles>'+''.join('<triangle v1="%d" v2="%d" v3="%d"/>'%tuple(a) for a in F)+'</triangles></mesh></object>')
        if len(cmp)>1:s.append(f'<object id="{oid}" name="{g}" type="model"><components>'+''.join(f'<component objectid="{i}"/>' for i in cmp)+'</components></object>');top=oid
        else:top=cmp[0]
        s.append(f'</resources><build><item objectid="{top}" transform="1 0 0 0 1 0 0 0 1 125 125 0"/></build></model>')
        n=len(ex);fn=f'{g}_{n}x.3mf'
        with zipfile.ZipFile(os.path.join(MF,fn),'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
            z.writestr('[Content_Types].xml','<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
            z.writestr('_rels/.rels','<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
            z.writestr('3D/3dmodel.model',''.join(s))
        T.append((g,n,[KLEURNAAM[c] for c in kl],(hi-lo).round(1).tolist()));assert (hi-lo)[:2].max()<250,(g,hi-lo)
    json.dump([dict(naam=g,aantal=n,kleuren=k,maat_mm=m) for g,n,k,m in T],open(os.path.join(HOOFD,'3d-modellen','printen','printstukken.json'),'w'),indent=1);print(len(T),'3MF-bestanden')
def vereenvoudig(v,F,cel):
    if len(F)<2500:return v,F
    q=np.floor(v/cel).astype(np.int64);_,j=np.unique(q,axis=0,return_inverse=True);j=j.ravel();n=j.max()+1;c=np.zeros((n,3));np.add.at(c,j,v);c/=np.bincount(j,minlength=n)[:,None];F=j[F];F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
    return c,F[np.unique(np.sort(F,1),axis=0,return_index=True)[1]]
def glb(P,uit,cel=0):
    B=[];BV=[];AC=[];ME=[];NO=[];mats=[];keys={};pos=0;tel=0
    def bv(a,t):
        nonlocal pos
        b=a.tobytes();b+=b'\0'*(-len(b)%4);BV.append(dict(buffer=0,byteOffset=pos,byteLength=len(b),target=t));B.append(b);pos+=len(b);return len(BV)-1
    for p in P:
        c=tuple(p['kleur']);k=p['key']
        if k not in keys:
            v,F=las(lees(os.path.join(STL,k+'.stl')))
            if cel:v,F=vereenvoudig(v,F,cel*.7 if k.startswith(("ring_","blad_")) else cel)   # etiketten fijner houden
            # normalen met een knik bij hoeken groter dan 40 graden
            fn=np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]]);ar=np.linalg.norm(fn,axis=1);ok=ar>1e-12;F,fn,ar=F[ok],fn[ok],ar[ok];u=fn/ar[:,None]
            vs=np.zeros_like(v);
            for i in range(3):np.add.at(vs,F[:,i],fn)
            h=F.ravel();hf=np.repeat(np.arange(len(F)),3);order=np.argsort(h,kind='stable');n=np.zeros((len(h),3))
            st=np.flatnonzero(np.r_[True,h[order][1:]!=h[order][:-1]]);en=np.r_[st[1:],len(h)]
            for L in np.unique(en-st):   # groepen met evenveel vlakken per hoekpunt tegelijk
                ix=order[st[(en-st)==L][:,None]+np.arange(L)];U=u[hf[ix]];Fa=fn[hf[ix]];W=(U@U.transpose(0,2,1))>.766;n[ix]=W.astype(float)@Fa
            n/=np.maximum(np.linalg.norm(n,axis=1),1e-12)[:,None];n8=np.round(n*127).astype(np.int8)
            q=np.c_[h,n8.astype(np.int64)];_,i0,inv=np.unique(q,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();VV=v[h[i0]];NN=n8[i0]
            lo,hi=VV.min(0),VV.max(0);sc=max((hi-lo).max(),1e-6)/65535;Q=np.round((VV-lo)/sc).astype(np.uint16)
            a=bv(np.c_[Q,np.zeros(len(Q),np.uint16)].astype('<u2'),34962);BV[a]['byteStride']=8;b=bv(np.c_[NN,np.zeros(len(NN),np.int8)].astype(np.int8),34962);BV[b]['byteStride']=4
            t='<u2' if len(Q)<65535 else '<u4';d=bv(inv.astype(t),34963)
            AC.extend([dict(bufferView=a,componentType=5123,count=len(Q),type='VEC3',min=Q.min(0).tolist(),max=Q.max(0).tolist()),dict(bufferView=b,componentType=5120,normalized=True,count=len(Q),type='VEC3'),dict(bufferView=d,componentType=5123 if t=='<u2' else 5125,count=len(inv),type='SCALAR')])
            if c not in mats:mats.append(c)
            keys[k]=(len(ME),lo,sc,len(F));ME.append(dict(name=k,primitives=[dict(attributes=dict(POSITION=len(AC)-3,NORMAL=len(AC)-2),indices=len(AC)-1,material=mats.index(c))]))
        me,lo,sc,nt=keys[k];tel+=nt;M=np.array(p['m']);A=M[:,:3]*sc;t=M[:,3]+M[:,:3]@lo;NO.append(dict(name=p['name'],mesh=me,matrix=[*A[:,0],0,*A[:,1],0,*A[:,2],0,*t,1]))
    n=len(NO);NO=[{**q,'matrix':[round(float(x),9) for x in q['matrix']]} for q in NO];NO.append(dict(name='Arnhemsche Eau de Cologne-fontein, circa 1:12,8',children=list(range(n)),matrix=[.001,0,0,0,0,0,-.001,0,0,.001,0,0,0,0,0,1]))
    lin=lambda x:round(((x/255+.055)/1.055)**2.4 if x>10 else x/255/12.92,4)
    MA=[]
    for c in mats:
        nm=KLEURNAAM[c];g=nm in('goud','messing','zinkgrijs');MA.append(dict(name=nm,pbrMetallicRoughness=dict(baseColorFactor=[*map(lin,c),.72 if 'door' in nm else 1],metallicFactor=.35 if g else 0,roughnessFactor=.45 if g else .25 if 'door' in nm else .6),**(dict(alphaMode='BLEND') if 'door' in nm else {})))
    J=dict(asset=dict(version='2.0',generator='exporteren.py'),extensionsUsed=['KHR_mesh_quantization'],extensionsRequired=['KHR_mesh_quantization'],scene=0,scenes=[dict(nodes=[n])],nodes=NO,meshes=ME,materials=MA,accessors=AC,bufferViews=BV,buffers=[dict(byteLength=pos)])
    j=json.dumps(J,separators=(',',':')).encode();j+=b' '*(-len(j)%4);b=b''.join(B);open(os.path.join(KIJK,uit),'wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(b))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(b),b'BIN\0')+b);print(uit,round((len(j)+len(b))/1e6,1),'MB,',tel,'driehoeken')
if __name__=='__main__':
    if sys.argv[1]=='inlezen':inlezen(*sys.argv[2:5])
    else:
        P=json.load(open(LIJST));maak3mf(P);glb(P,'fontein-hoge-resolutie.glb');glb(P,'fontein-licht.glb',.45)
