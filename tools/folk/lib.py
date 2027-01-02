import sys; sys.path.insert(0,'/home/claude/bl'); from glb import *
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
V='/home/claude/madjin/vrm-samples/vroid/beta/'; TX='/home/claude/bl/tex/'
FN=[f+n for f in('Thumb','Index','Middle','Ring','Little') for n in '123']
BN=['Hips','Spine','Chest','UpperChest','Neck','Head']+[s+b for s in 'LR' for b in ['Shoulder','UpperArm','LowerArm','Hand','UpperLeg','LowerLeg','Foot']+FN]
PAR={'Hips':None,'Spine':'Hips','Chest':'Spine','UpperChest':'Chest','Neck':'UpperChest','Head':'Neck'}
for s in 'LR':
    PAR.update({s+'Shoulder':'UpperChest',s+'UpperArm':s+'Shoulder',s+'LowerArm':s+'UpperArm',s+'Hand':s+'LowerArm',s+'UpperLeg':'Hips',s+'LowerLeg':s+'UpperLeg',s+'Foot':s+'LowerLeg'})
    for f in('Thumb','Index','Middle','Ring','Little'):
        PAR[s+f+'1']=s+'Hand'; PAR[s+f+'2']=s+f+'1'; PAR[s+f+'3']=s+f+'2'
def mb(n):
    if n.startswith('Hair') or n in('Root','Hairs'): return 'Head' if n!='Root' else 'Hips'
    q=n.split('_'); s,b=(q[2],'_'.join(q[3:])) if q[0]=='J' else ('C',n)
    if s=='C': b=b; r={'Hood':'UpperChest'}.get(b.split('_')[0],b)
    else:
        r=s+b
        if b.startswith('Skirt'): r='Hips'
        elif b.startswith('Bust') or b.startswith('Hood'): r='UpperChest'
        elif b.startswith('LowerSleeve'): r=s+'LowerArm'
        elif b.startswith('TipSleeve'): r=s+'Hand'
        elif b.startswith('Toe'): r=s+'Foot'
        elif b.startswith('Face'): r='Head'
        elif '_end' in b: r=s+b.replace('_end','')
    if r not in BN: r=r.split('_')[0]
    assert r in BN,(n,r); return r
def wmap(p):
    W={}
    for k,v in p.W.items(): b=mb(k); W[b]=W.get(b,0)+v
    p.W=W; return p
def join(ps):
    n=sum(len(p.co) for p in ps); W={}; mk=set(k for p in ps for k in p.morph); mo={k:np.zeros((n,3)) for k in mk}; o=0; tri=[]
    for p in ps:
        m=len(p.co)
        for k,v in p.W.items(): W.setdefault(k,np.zeros(n))[o:o+m]=v
        for k,v in p.morph.items(): mo[k][o:o+m]=v
        tri.append(p.tri+o); o+=m
    return P(np.concatenate([p.co for p in ps]),np.concatenate([p.no for p in ps]),np.concatenate([p.uv for p in ps]),np.concatenate(tri),W,mo,ps[0].mat)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def nrm(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def clip(p,f): # split by the sign of f(co): returns (part where f>0, part where f<=0)
    d=f(p.co); ks=list(p.W); A=np.concatenate([p.co,p.no,p.uv]+[p.W[k][:,None] for k in ks],1); ex=[]; n0=len(A); cache={}; T=[[],[]]
    def cut(a,b):
        k=(min(a,b),max(a,b))
        if k not in cache: a,b=k; t=d[a]/(d[a]-d[b]); cache[k]=n0+len(ex); ex.append(A[a]*(1-t)+A[b]*t)
        return cache[k]
    for t in p.tri:
        s=d[t]>0
        if s.all(): T[0].append(t); continue
        if not s.any(): T[1].append(t); continue
        for side in(0,1):
            poly=[]
            for i in range(3):
                a,b=t[i],t[(i+1)%3]; ia=(d[a]>0)==(side==0); ib=(d[b]>0)==(side==0)
                if ia: poly.append(a)
                if ia!=ib: poly.append(cut(a,b))
            for i in range(1,len(poly)-1): T[side].append([poly[0],poly[i],poly[i+1]])
    B=np.concatenate([A,np.array(ex)]) if ex else A; out=[]
    for tt in T:
        q=P(B[:,:3],nrm(B[:,3:6]),B[:,6:8],np.array(tt,int).reshape(-1,3),{k:B[:,8+i] for i,k in enumerate(ks)},{},p.mat); out.append(q.keep(np.ones(len(q.tri),bool)) if len(tt) else None)
    return out
def bvh(p): return BVHTree.FromPolygons([Vector(c) for c in p.co],[tuple(map(int,t)) for t in p.tri])
def vnorm(co,tri,weld=1e-5):
    k=np.round(co/weld).astype(np.int64); _,inv=np.unique(k,axis=0,return_inverse=True); inv=inv.ravel(); f=np.cross(co[tri[:,1]]-co[tri[:,0]],co[tri[:,2]]-co[tri[:,0]]); n=np.zeros((inv.max()+1,3))
    for i in range(3): np.add.at(n,inv[tri[:,i]],f)
    return nrm(n[inv])
def nearW(p,src): # weights from the nearest vertex of src
    from mathutils.kdtree import KDTree
    kd=KDTree(len(src.co)); [kd.insert(Vector(c),i) for i,c in enumerate(src.co)]; kd.balance(); W={k:np.zeros(len(p.co)) for k in src.W}
    for i,c in enumerate(p.co):
        r=kd.find_n(Vector(c),4); w=np.array([1/(d+1e-4) for _,_,d in r]); w/=w.sum()
        for (_,j,_),ww in zip(r,w):
            for k in W: W[k][i]+=src.W[k][j]*ww
    p.W={k:v for k,v in W.items() if v.max()>.01}; return p
def grid(co,uv,W,mat,flip=False,closeu=False): # co: (rows, cols, 3)
    n,m=co.shape[:2]; t=[]
    for i in range(n-1):
        for j in range(m-1): a=i*m+j; q=[[a,a+1,a+m],[a+1,a+m+1,a+m]]; t+=[x[::-1] for x in q] if flip else q
    c=co.reshape(-1,3); t=np.array(t); p=P(c,vnorm(c,t),uv.reshape(-1,2),t,{},{},mat); p.W={W:np.ones(len(c))} if isinstance(W,str) else {}; return p
def decimate(p,ratio,weld=True):
    me=bpy.data.meshes.new('d'); co,tri=p.co,p.tri
    if weld: _,ix,inv=np.unique(np.round(co/1e-5).astype(np.int64),axis=0,return_index=True,return_inverse=True); inv=inv.ravel()
    else: ix=np.arange(len(co)); inv=ix
    t=inv[tri]; ok=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2]); t=t[ok]; tri=tri[ok]
    # drop doubled faces
    _,u=np.unique(np.sort(t,1),axis=0,return_index=True); u=np.sort(u); t=t[u]; tri=tri[u]
    me.from_pydata(co[ix].tolist(),[],t.tolist()); ul=me.uv_layers.new(name='u'); 
    assert len(me.loops)==len(t)*3; ul.data.foreach_set('uv',p.uv[tri.ravel()].ravel())
    ob=bpy.data.objects.new('d',me); bpy.context.scene.collection.objects.link(ob); gs={}
    for k,v in p.W.items():
        g=ob.vertex_groups.new(name=k); vv=v[ix]
        for i in np.nonzero(vv>1e-3)[0]: g.add([int(i)],float(vv[i]),'REPLACE')
    m=ob.modifiers.new('m','DECIMATE'); m.ratio=ratio; m.use_collapse_triangulate=True
    ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); q=ev.to_mesh(); nv=len(q.vertices); C=np.zeros(nv*3); q.vertices.foreach_get('co',C); C=C.reshape(-1,3); nl=len(q.loops); L=np.zeros(nl,int); q.loops.foreach_get('vertex_index',L); U=np.zeros(nl*2); q.uv_layers[0].data.foreach_get('uv',U); U=U.reshape(-1,2)
    names=[g.name for g in ob.vertex_groups]; W={k:np.zeros(nv) for k in names}
    for i,v in enumerate(q.vertices):
        for g in v.groups: W[names[g.group]][i]=g.weight
    key=np.concatenate([L[:,None],np.round(U*4096)],1).astype(np.int64); _,ii,inv2=np.unique(key,axis=0,return_index=True,return_inverse=True); T=inv2.ravel().reshape(-1,3); vi=L[ii]
    r=P(C[vi],np.zeros((len(vi),3)),U[ii],T,{k:v[vi] for k,v in W.items() if v.max()>0},{},p.mat); ev.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    # normals (and blink) from the full mesh
    b=bvh(p); no=np.zeros_like(r.co); mo={k:np.zeros_like(r.co) for k in p.morph}
    for i,c in enumerate(r.co):
        h=b.find_nearest(Vector(c)); tt=p.tri[h[2]]; pc=p.co[tt]; M=np.stack([pc[0]-pc[2],pc[1]-pc[2]],1); w=np.linalg.lstsq(M,np.array(h[0])-pc[2],rcond=None)[0]; w=np.clip(np.array([w[0],w[1],1-w[0]-w[1]]),0,1); w/=w.sum(); no[i]=w@p.no[tt]
        for k in mo: mo[k][i]=w@p.morph[k][tt]
    r.no=nrm(no); r.morph=mo; return r
def img(f): return np.asarray(Image.open(f).convert('RGBA')).astype(float)/255
def hexc(h): return np.array([int(h[i:i+2],16) for i in(1,3,5)])/255
def ramp(a,cols,lo=0.,hi=1.): # grey picture to a colour ramp
    L=a[...,:3]@np.array([.3,.55,.15]); t=np.clip((L-lo)/(hi-lo),0,1)*(len(cols)-1); i=np.minimum(t.astype(int),len(cols)-2); f=(t-i)[...,None]; C=np.array([hexc(c) for c in cols]); o=a.copy(); o[...,:3]=C[i]*(1-f)+C[i+1]*f; return o
class Atlas:
    def __init__(s,n=2048): s.n=n; s.a=np.zeros((n,n,4)); s.a[...,3]=1; s.r={}
    def put(s,key,im,x,y,w,h): # units of 1/16
        q=s.n//16; W,H=int(w*q),int(h*q); I=Image.fromarray((np.clip(im,0,1)*255).astype('u1'),'RGBA'); al=np.asarray(I)[...,3].min()<250
        if al: # spread colour under the clear parts
            p=np.asarray(I).astype(float); m=p[...,3:]/255; c=p[...,:3]; mean=(c*m).sum((0,1))/m.sum(); p[...,:3]=c*(m>.02)+mean*(m<=.02); I=Image.fromarray(p.astype('u1'),'RGBA')
        s.a[int(y*q):int(y*q)+H,int(x*q):int(x*q)+W]=np.asarray(I.resize((W,H),Image.LANCZOS)).astype(float)/255; s.r[key]=(x/16,y/16,w/16,h/16)
    def uv(s,key,uv,wrap=False):
        x,y,w,h=s.r[key]; e=2/s.n; u=uv-np.floor(uv) if wrap else np.clip(uv,0,1); return np.stack([x+e+u[:,0]*(w-2*e),y+e+u[:,1]*(h-2*e)],1)
    def save(s,f,n,q=88): Image.fromarray((np.clip(s.a,0,1)*255).astype('u1'),'RGBA').resize((n,n),Image.LANCZOS).save(f,quality=q,exact=True) if f.endswith('webp') else Image.fromarray((np.clip(s.a,0,1)*255).astype('u1'),'RGBA').resize((n,n),Image.LANCZOS).save(f)
def top4(p):
    M=np.stack([p.W.get(b,np.zeros(len(p.co))) for b in BN],1); i=np.argsort(-M,1)[:,:4]; w=np.take_along_axis(M,i,1); w/=np.maximum(w.sum(1,keepdims=True),1e-9); return i,w
def export(f,lods,joints,meta): # small binary: json header + arrays, 16-bit positions, 8-bit normals and weights
    H={'joints':[[round(float(q),4) for q in joints[b]] for b in BN],'par':[BN.index(PAR[b]) if PAR[b] else -1 for b in BN],'names':BN,'lods':[],**meta}; B=b''
    def add(a):
        nonlocal B
        while len(B)%4: B+=b'\0'
        o=len(B); B+=a.tobytes(); return o
    for p in lods:
        i,w=top4(p); w8=np.round(w*255).astype(int); w8[:,0]+=255-w8.sum(1); pos=np.zeros((len(p.co),4),'i2'); pos[:,:3]=np.round(p.co/2*32767); bl=p.morph.get('blink'); 
        n=np.zeros((len(p.co),4),'i1'); n[:,:3]=np.round(np.clip(p.no,-1,1)*127); n[:,3]=p.lay if hasattr(p,'lay') else 0
        uc=p.uv[p.tri].mean(1)*16; al=((uc[:,0]>=9)&(uc[:,1]>=6)&(uc[:,1]<10))|((uc[:,0]>=9)&(uc[:,0]<13)&(uc[:,1]>=10)&(uc[:,1]<11)); p.tri=np.concatenate([p.tri[~al],p.tri[al]])
        L={'n':len(p.co),'t':len(p.tri),'to':int((~al).sum()),'pos':add(pos),'nor':add(n),'uv':add(np.round(np.clip(p.uv,0,1)*65535).astype('u2')),'ji':add(i.astype('u1')),'jw':add(w8.astype('u1')),'idx':add(p.tri.astype('u2').ravel())}
        if bl is not None: b=np.zeros((len(p.co),4),'i2'); b[:,:3]=np.round(bl/.1*32767); b[:,3]=32767*(getattr(p,'lay',np.zeros(len(p.co)))>0); L['bl']=add(b)
        assert len(p.co)<65536; H['lods'].append(L)
    h=json.dumps(H).encode(); h+=b' '*(-len(h)%4); open(f,'wb').write(struct.pack('<4sI',b'FOLK',len(h))+h+B); return len(B)
