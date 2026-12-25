import numpy as np,time,numba as nb
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra,connected_components
from scipy.spatial import cKDTree
T0=time.time(); log=lambda *a:print(round(time.time()-T0),*a,flush=True)
Z=np.load('net.npz'); x,y,d,c,lab,sea,X0,Y0=[Z[k] for k in('x','y','d','c','lab','sea','X0','Y0')]; sea=int(sea); N=x.size
W=int(x.max())+3; key=y.astype('i8')*W+x; o=np.argsort(key); x,y,d,c,key=x[o],y[o],d[o],c[o],key[o]
E=[]
for dx,dy in((1,0),(-1,1),(0,1),(1,1)):
    k=key+dy*W+dx; i=np.searchsorted(key,k); i[i==N]=0; m=key[i]==k; a=np.nonzero(m)[0]; E.append((a,i[a],np.full(a.size,np.hypot(dx,dy))))
log('pixel edges',sum(e[0].size for e in E))
# open water: one node for each lake, one for the sea
L=int(lab.max()); ci=np.nonzero(c)[0]; gx=((x[ci]//8)-int(X0)*64).astype(int); gy=((y[ci]//8)-int(Y0)*64).astype(int); l=np.zeros(ci.size,int)
for r in range(0,6):
    for a in range(-r,r+1):
        for b in range(-r,r+1):
            if max(abs(a),abs(b))!=r: continue
            v=lab[gy+a,gx+b]; l=np.where((l==0)&(v>0),v,l)
g=l>0; E.append((ci[g],N+l[g]-1,np.ones(g.sum()))); NN=N+L; log('touch open water',g.sum(),'of',ci.size)
A,B,D=[np.concatenate([e[i] for e in E]) for i in range(3)]
deg=np.bincount(A,minlength=NN)+np.bincount(B,minlength=NN)
# weirs, dams and culverts leave gaps: join a loose end to the nearest other piece within about 350 m
XY=np.c_[x,y].astype('f4'); 
for rad in(4,11):
    n,cc=connected_components(coo_matrix((np.ones(A.size),(A,B)),shape=(NN,NN)),directed=False); en=np.nonzero(deg[:N]<=1)[0]; T=cKDTree(XY)
    q,idx=T.query(XY[en],k=24 if rad==4 else 60,distance_upper_bound=rad,workers=-1); ok=(idx<N); same=np.where(ok,cc[np.where(ok,idx,0)]==cc[en][:,None],True); f=np.argmin(np.where(same,1e9,q),1); h=~same[np.arange(en.size),f]
    a=en[h]; b=idx[np.arange(en.size),f][h]; dd=q[np.arange(en.size),f][h]; A=np.r_[A,a];B=np.r_[B,b];D=np.r_[D,dd*1.5]; deg=np.bincount(A,minlength=NN)+np.bincount(B,minlength=NN); log('gaps joined',a.size,'pieces',n)
# longer breaks (reservoir walls, covered stretches) between two pieces that are both rivers of some length
for rad in(25,50):
    n,cc=connected_components(coo_matrix((np.ones(A.size),(A,B)),shape=(NN,NN)),directed=False); sz=np.bincount(cc); big=np.nonzero(sz[cc[:N]]>130)[0]; en=big[(deg[big]<=1)]; T=cKDTree(XY[big])
    q,idx=T.query(XY[en],k=400,distance_upper_bound=rad,workers=-1); ok=idx<big.size; I=big[np.where(ok,idx,0)]; same=np.where(ok,cc[I]==cc[en][:,None],True); f=np.argmin(np.where(same,1e9,q),1); r=np.arange(en.size); h=~same[r,f]
    a=en[h]; b=I[r,f][h]; dd=q[r,f][h]; A=np.r_[A,a];B=np.r_[B,b];D=np.r_[D,dd*3]; deg=np.bincount(A,minlength=NN)+np.bincount(B,minlength=NN); log('long gaps joined',a.size)
n,cc=connected_components(coo_matrix((np.ones(A.size),(A,B)),shape=(NN,NN)),directed=False)
w=np.r_[d,np.full(L,40.)]; cost=D/(.35+np.minimum(w[A],w[B])); S=N+sea-1
# a piece that never reaches the sea starts from its widest point
size=np.bincount(cc); best=np.lexsort((-w,cc)); first=best[np.r_[True,cc[best][1:]!=cc[best][:-1]]]; roots=first[(size[cc[first]]>1)&(cc[first]!=cc[S])]; roots=np.r_[S,roots]
SR=NN; A2=np.r_[A,np.full(roots.size,SR)];B2=np.r_[B,roots];C2=np.r_[cost,np.full(roots.size,1e-6)]
M=coo_matrix((C2,(A2,B2)),shape=(NN+1,NN+1)).tocsr(); dist,pre=dijkstra(M,directed=False,indices=SR,return_predecessors=True); log('dijkstra, unreached',np.isinf(dist).sum(),'to sea',size[cc[S]]/N)
@nb.njit
def up(order,pre,ln):
    U=ln.copy()
    for i in order:
        p=pre[i]
        if p>=0: U[p]+=U[i]
    return U
P=np.r_[XY*31/1000,np.zeros((L+1,2))]; ln=np.zeros(NN+1); j=np.arange(N); p=pre[:N].copy(); ok=(p>=0)&(p<N); ln[:N][ok]=np.hypot(*(P[j[ok]]-P[p[ok]]).T)
ordr=np.argsort(-np.where(np.isinf(dist),-1,dist)); U=up(ordr,np.where(pre<0,-1,pre).astype('i8'),ln)
np.savez('graph.npz',x=x,y=y,d=d,pre=pre,U=U.astype('f4'),N=N,dist=dist)
for t in(5,10,20,40,80,160,400,1000,3000): log('km upstream >=',t,'length km',round(ln[:N][U[:N]>=t].sum()))
