from wd import *
LAY.update(suit=(6,23,9,9),coat=(15,25,9,7),front=(29.2,19.3,2.7,5.0),swt=(24,25,8,7),rib=(10.1,17.1,5.7,1.8)); CH['swt']=3; CH['suit']=3; CH['coat']=3
import gzip,glob
ORD=['irisF','irisM','lineF','lineM','lashF','lashM','browF','browM']
H={'joints':[[round(float(q),4) for q in JF[b]] for b in BN],'par':[BN.index(PAR[b]) if PAR[b] else -1 for b in BN],'names':BN,'parts':{}}; B=bytearray()
def add(a):
    while len(B)%4: B.append(0)
    o=len(B); B.extend(a.tobytes()); return o
for f in sorted(glob.glob('out/p/*.pkl')):
    d=pickle.load(open(f,'rb')); L=[]
    for l in d['lods']:
        n=len(l['co']); M=np.stack([l['W'].get(b,np.zeros(n)) for b in BN],1); i=np.argsort(-M,1)[:,:3]; w=np.take_along_axis(M,i,1); w/=np.maximum(w.sum(1,keepdims=True),1e-9); w8=np.round(w*255).astype(int); w8[:,0]+=255-w8.sum(1); ji=np.concatenate([i,channel(l['uv'])[:,None]],1).astype('u1'); jw=np.concatenate([w8,np.zeros((n,1),int)],1).astype('u1')
        pos=np.zeros((n,4),'i2'); pos[:,:3]=np.round(np.clip(l['co']/2,-1,1)*32767); no=np.zeros((n,4),'i1'); no[:,:3]=np.round(np.clip(l['no'],-1,1)*127); r,K=regions(l['uv'][l['tri']].mean(1)); al=np.isin(r,[K.index(k) for k in ORD]); od_={K.index(k):i for i,k in enumerate(ORD)}; ra=np.array([od_.get(x,0) for x in r]); so=np.argsort(ra[al],kind='stable'); tri=np.concatenate([l['tri'][~al],l['tri'][al][so]])
        # order the points as the triangles use them, for the vertex cache
        u,first=np.unique(tri.ravel(),return_index=True); od=u[np.argsort(first)]; inv=np.zeros(n,int); inv[od]=np.arange(len(od)); tri=inv[tri]
        q=dict(n=len(od),t=len(tri),to=int((~al).sum()),pos=add(pos[od]),nor=add(no[od]),uv=add(np.round(np.clip(l['uv'][od],0,1)*65535).astype('u2')),ji=add(ji[od]),jw=add(jw[od]),idx=add(tri.astype('u2').ravel()))
        if l['bl'] is not None and d['name'][:2] in('hf','hm','hk','hs'): b=np.zeros((len(od),4),'i2'); b[:,:3]=np.round(np.clip(l['bl'][od]/.1,-1,1)*32767); b[:,3]=np.round(np.clip(l['mo'][od][:,1]/.05,-1,1)*32767); q['bl']=add(b)
        L.append(q)
    H['parts'][d['name']]=L
h=json.dumps(H,separators=(',',':')).encode(); h+=b' '*(-len(h)%4); raw=struct.pack('<4sI',b'FLK2',len(h))+h+bytes(B); z=gzip.compress(raw,9,mtime=0); open('out/folk.bin','wb').write(raw); open('out/folk.bin.gz','wb').write(z); print(len(H['parts']),'parts',len(raw),len(z))
