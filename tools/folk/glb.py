import json,struct,io,numpy as np
from PIL import Image
CT={5120:'i1',5121:'u1',5122:'i2',5123:'u2',5125:'u4',5126:'f4'}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
class P: # a piece of mesh: co no uv (N), tri (M,3), W {bone: weights}, morph {name: delta}, tex name
    def __init__(s,co,no,uv,tri,W,morph=None,mat='',tag=0): s.co,s.no,s.uv,s.tri,s.W,s.morph,s.mat,s.tag=co,no,uv,tri,W,morph or {},mat,tag
    def copy(s): return P(s.co.copy(),s.no.copy(),s.uv.copy(),s.tri.copy(),{k:v.copy() for k,v in s.W.items()},{k:v.copy() for k,v in s.morph.items()},s.mat,s.tag)
    def keep(s,tm): # keep triangles by mask and drop unused vertices
        t=s.tri[tm]; u,i=np.unique(t,return_inverse=True); return P(s.co[u],s.no[u],s.uv[u],i.reshape(-1,3),{k:v[u] for k,v in s.W.items()},{k:v[u] for k,v in s.morph.items()},s.mat,s.tag)
def rot(a): return np.stack([-a[:,2],a[:,1],a[:,0]],1)
def load(f):
    b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); off=20+n+8
    def acc(i):
        a=j['accessors'][i]; bv=j['bufferViews'][a['bufferView']]; o=off+bv.get('byteOffset',0)+a.get('byteOffset',0); c=NC[a['type']]; dt=np.dtype(CT[a['componentType']]); st=bv.get('byteStride') or c*dt.itemsize
        x=np.lib.stride_tricks.as_strided(np.frombuffer(b,dt,count=1,offset=o),(a['count'],c),(st,dt.itemsize)) if c>1 else np.frombuffer(b,dt,a['count'],o)
        return np.array(x)
    nodes=j['nodes']; par={}
    for i,x in enumerate(nodes):
        for c in x.get('children',[]): par[c]=i
    def wp(i):
        p=np.zeros(3)
        while i is not None: p+=np.array(nodes[i].get('translation',[0,0,0])); i=par.get(i)
        return p
    bones={x['name']:rot(wp(i)[None])[0] for i,x in enumerate(nodes)}; out=[]; tag=0
    for x in nodes:
        if 'mesh' not in x: continue
        m=j['meshes'][x['mesh']]; jt=[nodes[k]['name'] for k in j['skins'][x['skin']]['joints']] if 'skin' in x else None
        for p in m['primitives']:
            A=p['attributes']; co=rot(acc(A['POSITION']).astype(float)); no=rot(acc(A['NORMAL']).astype(float)); uv=acc(A['TEXCOORD_0']).astype(float); tri=acc(p['indices']).astype(int).reshape(-1,3); W={}
            J=acc(A['JOINTS_0']).astype(int); w=acc(A['WEIGHTS_0']).astype(float)
            for q in range(4):
                for k in np.unique(J[:,q]):
                    s=(J[:,q]==k); 
                    if w[s,q].any(): W.setdefault(jt[k],np.zeros(len(co))); W[jt[k]][s]+=w[s,q]
            mo={}; tn=(m.get('extras') or p.get('extras') or {}).get('targetNames') or []
            for q,t in enumerate(p.get('targets',[])): mo[tn[q].split('Fcl_')[-1] if q<len(tn) else str(q)]=rot(acc(t['POSITION']).astype(float))
            pp=P(co,no,uv,tri,W,mo,j['materials'][p['material']]['name'],tag); tag+=1; u=pp.keep(np.ones(len(tri),bool)); out.append(u)
    return out,bones
