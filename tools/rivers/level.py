# height of the water along every river that runs near a Shinkansen line, for the 3D ground.
# The height tiles (dem12) carry some 5 m of noise, so a river read straight from them would run up and down hill. Here the heights along the centre lines are smoothed, made to
# fall all the way to the sea, kept below the tracks that cross, and written to wl12/ (one small picture for each height tile, only close to the water and the line).
import heapq,numpy as np,os,sys,math,json,re,base64,shutil,time,numba as nb
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from concurrent.futures import ProcessPoolExecutor
ROOT=os.environ.get('ROOT','../../'); DEM=os.environ.get('DEM','dem12_orig/'); T0=time.time(); log=lambda *a:print(round(time.time()-T0),*a,flush=True)
def rd(f): a=np.asarray(Image.open(f).convert('RGB')).astype(np.float32); return a[...,0]*256+a[...,1]-200+a[...,2]/256
def heights():
    F=[f[:-4] for f in os.listdir(DEM)]; T={tuple(map(int,f.split('_'))):rd(f'{DEM}{f}.png') for f in F}; return T
@nb.njit
def even(s,ptr,nb_,k): # heights evened out along the water, whichever way it runs
    n=s.size
    for _ in range(k):
        t=s.copy()
        for i in range(n):
            v=2*s[i]; w=2.
            for e in range(ptr[i],ptr[i+1]): v+=s[nb_[e]]; w+=1
            t[i]=v/w
        s=t
    return s
@nb.njit
def flood(s,ptr,nb_,out):
    # which way every river runs: the water rises from the outlets and always takes the lowest way in, so nothing ever drains across a pass it could go round
    n=s.size; pre=np.full(n,-1,np.int64); F=np.full(n,np.float32(1e9)); order=np.empty(n,np.int64); m=0; done=np.zeros(n,np.bool_); hp=[(np.float32(0),np.int64(0))]; hp.pop()
    for i in out: F[i]=s[i]; heapq.heappush(hp,(F[i],i))
    while len(hp):
        f,i=heapq.heappop(hp)
        if done[i]: continue
        done[i]=True; order[m]=i; m+=1
        for e in range(ptr[i],ptr[i+1]):
            j=nb_[e]; v=max(f,s[j])
            if not done[j] and v<F[j]: F[j]=v; pre[j]=i; heapq.heappush(hp,(v,j))
    return pre,F,order[:m]
@nb.njit
def passes(order,pre,h,cap,N):
    # order: from the sea upstream. sm: heights evened out along the stream, both ways
    s=h.copy()
    for _ in range(60):
        a=np.zeros(N,np.float32); c=np.zeros(N,np.float32)
        for i in order:
            p=pre[i]
            if p>=0: a[p]+=s[i]; c[p]+=1
        t=s.copy()
        for i in order:
            p=pre[i]; v=s[i]*2; w=2.
            if p>=0: v+=s[p]; w+=1
            if c[i]>0: v+=a[i]/c[i]; w+=1
            t[i]=v/w
        s=t
    A=s.copy()
    for i in order:
        p=pre[i]
        if p>=0 and A[p]>A[i]: A[i]=A[p]
    B=s.copy()
    for k in range(order.size-1,-1,-1):
        i=order[k]; p=pre[i]
        if p>=0 and B[i]<B[p]: B[p]=B[i]
    M=B+.45*(A-B)-.6
    M=np.minimum(M,cap)
    for k in range(order.size-1,-1,-1): # nothing downstream higher than what flows in
        i=order[k]; p=pre[i]
        if p>=0 and M[i]<M[p]: M[p]=M[i]
    for _ in range(14): # steps between level stretches become short rapids; an even mean keeps it falling
        a=np.full(N,np.float32(1e9)); c=np.zeros(N,np.float32) # of several streams that meet, the lowest: the main river
        for i in order:
            p=pre[i]
            if p>=0 and M[i]<a[p]: a[p]=M[i]; c[p]=1
        t=M.copy()
        for i in order:
            p=pre[i]
            if p>=0 and c[i]>0: t[i]=min(cap[i],.25*M[p]+.5*M[i]+.25*a[i]/c[i])
        M=t
    return M
def rails():
    s=open(ROOT+'index.html').read(); R=json.JSONDecoder().raw_decode(s[s.index('const RAIL=')+11:])[0]; tr=json.load(open(ROOT+'track.json'))['lines']; O=[]
    KX=lambda la:111320*math.cos(la*math.pi/180)
    for k,ln in R.items():
        xy=ln['xy']; out=[]; n=len(xy)
        def cr(p0,p1,p2,p3,t):
            tj=lambda ti,a,b:ti+max(1e-6,math.hypot((b[0]-a[0])*KX(a[1]),(b[1]-a[1])*110574))**.5
            t0=0;t1=tj(t0,p0,p1);t2=tj(t1,p1,p2);t3=tj(t2,p2,p3);tt=t1+(t2-t1)*t; L=lambda A,B,ta,tb:[(A[i]*(tb-tt)+B[i]*(tt-ta))/(tb-ta) for i in(0,1)]
            A1=L(p0,p1,t0,t1);A2=L(p1,p2,t1,t2);A3=L(p2,p3,t2,t3);B1=L(A1,A2,t0,t2);B2=L(A2,A3,t1,t3); return L(B1,B2,t1,t2)
        for i in range(n-1):
            p1,p2=xy[i],xy[i+1];p0=xy[i-1] if i>0 else [2*p1[0]-p2[0],2*p1[1]-p2[1]];p3=xy[i+2] if i+2<n else [2*p2[0]-p1[0],2*p2[1]-p1[1]]
            m=max(1,math.ceil(math.hypot((p2[0]-p1[0])*KX(p1[1]),(p2[1]-p1[1])*110574)/40)); out+=[p1 if j==0 else cr(p0,p1,p2,p3,j/m) for j in range(m)]
        out.append(xy[-1]); q=np.array(out); r=np.radians(q); s_=np.sin(np.diff(r[:,1])/2)**2+np.cos(r[:-1,1])*np.cos(r[1:,1])*np.sin(np.diff(r[:,0])/2)**2; km=np.r_[0,np.cumsum(12742*np.arcsin(np.sqrt(s_)))]
        T=tr[k]; z=np.frombuffer(base64.b64decode(T['z']),np.int16)/10; t=np.frombuffer(base64.b64decode(T['t']),np.uint8); u=np.arange(T['n'])*T['step']; lo=np.interp(u,km,q[:,0]); la=np.interp(u,km,q[:,1]); m=4096*256; rr=np.radians(la)
        O.append((k,(lo+180)/360*m,(1-np.log(np.tan(rr)+1/np.cos(rr))/np.pi)/2*m,z,t))
    return O
if __name__=='__main__':
    T=heights(); log('height tiles',len(T)); G=np.load('graph.npz'); N=int(G['N']); x,y,pre,U,dist,d=G['x'],G['y'],G['pre'][:N],G['U'][:N],G['dist'],G['d']; NN=dist.size-1
    tk=(x>>8).astype(np.int64)*100000+(y>>8); h=np.full(N,np.nan,np.float32); o=np.argsort(tk,kind='stable'); ks,st=np.unique(tk[o],return_index=True)
    for k,a,b in zip(ks,st,np.r_[st[1:],N]):
        t=T.get((int(k//100000),int(k%100000)))
        if t is None: continue
        i=o[a:b]; m=nd.percentile_filter(t,35,3); h[i]=m[y[i]&255,x[i]&255]
    keep=np.isfinite(h); log('river points with a height',keep.sum())
    h=np.maximum(h,0); R=rails(); X=np.concatenate([r[1] for r in R]); Y=np.concatenate([r[2] for r in R]); Zt=np.concatenate([r[3] for r in R]); Tt=np.concatenate([r[4] for r in R])
    op=Tt!=2; K=cKDTree(np.c_[X[op],Y[op]]); idx=np.nonzero(keep)[0]; q,j=K.query(np.c_[x[idx]+.5,y[idx]+.5],distance_upper_bound=3,workers=-1); cap=np.full(N,1e9,np.float32); c=q<np.maximum(1.1,np.minimum(d[idx],3)+.5); cap[idx[c]]=Zt[op][j[c]]-3.9; log('points under a line',c.sum(),'of them capped',(cap[idx]<h[idx]).sum())
    # the net itself: neighbouring points, and the joins over weirs and covered stretches
    n=idx.size; at=np.full(N,-1,np.int64); at[idx]=np.arange(n); xi,yi=x[idx],y[idx]; W=int(x.max())+3; key=yi.astype('i8')*W+xi; o=np.argsort(key); ks=key[o]; A=[];B=[]
    for dx,dy in((1,0),(-1,1),(0,1),(1,1)): k=key+dy*W+dx; i=np.searchsorted(ks,k); i[i==n]=0; m=ks[i]==k; A.append(np.nonzero(m)[0]); B.append(o[i[m]])
    p=pre[idx].astype('i8'); m=(p>=0)&(p<N); m[m]=at[p[m]]>=0; A.append(np.nonzero(m)[0]); B.append(at[p[m]])
    A=np.concatenate(A);B=np.concatenate(B); u,v=np.r_[A,B],np.r_[B,A]; o=np.argsort(u,kind='stable'); nb_=v[o]; ptr=np.r_[0,np.cumsum(np.bincount(u,minlength=n))]; log('points',n,'joins',A.size)
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    hh=h[idx].astype(np.float32); s=even(hh.copy(),ptr,nb_,60); cc=connected_components(coo_matrix((np.ones(A.size),(A,B)),shape=(n,n)),directed=False)[1]
    o=np.lexsort((s,cc)); out=o[np.r_[True,cc[o][1:]!=cc[o][:-1]]]; out=np.unique(np.r_[out,np.nonzero((s<.4)&(pre[idx]>=N))[0]]) # the lowest point of every piece, and wherever one meets the sea
    for it in range(12): # a basin the water could only leave over a hill is a gap in the data: its lowest point becomes an outlet of its own
        pr,F,order=flood(s,ptr,nb_,out); pit=F-s>22; k=np.nonzero(pit)[0]; log('outlets',out.size,'points in basins',k.size)
        if not k.size: break
        m=pit[A]&pit[B]; c=connected_components(coo_matrix((np.ones(m.sum()),(A[m],B[m])),shape=(n,n)),directed=False)[1][k]; o=np.lexsort((s[k],c)); out=np.r_[out,k[o[np.r_[True,c[o][1:]!=c[o][:-1]]]]]
    cp=cap[idx]; cp[cp<hh-15]=1e9 # a track far below the water does not cross over it
    m=passes(order,pr,s,cp,n); m=np.minimum(np.clip(m,s-12,s+8),cp); near=even(hh.copy(),ptr,nb_,8); m=np.minimum(np.clip(m,near-18,near+12),cp) # where the measured heights are wrong (gorges, dams) the water stays with the ground rather than in a pit or on a wall
    M=np.zeros(N,np.float32); M[idx]=np.maximum(m,-3); hh=h; log('levels'); np.savez('level.npz',M=M.astype('f4'),keep=keep)
    e=hh[idx]-M[idx]; log('ground above water: median',np.median(e),'5-95 %',np.percentile(e,[5,95]))
