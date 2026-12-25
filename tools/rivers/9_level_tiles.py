# writes wl12/ (water level near the lines) and the low and wide water into dem12/
import numpy as np,pickle,math,os,sys,shapely,shutil,time
from PIL import Image,ImageDraw
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from level import rd,rails,ROOT,DEM
T0=time.time(); OUT=ROOT+'wl12/'
def enc(v): v=np.round((v+200)*256).astype(int); return np.dstack([v>>16,(v>>8)&255,v&255]).astype(np.uint8)
G=defaultdict(list)
for k,c,t,g in pickle.load(open('w11.pkl','rb')):
    if k=='waterarea': b=shapely.bounds(shapely.from_wkb(g)); G[(int((b[0]+b[2])/2//4096),int((b[1]+b[3])/2//4096))].append(g)
TL=[tuple(map(int,f[:-4].split('_'))) for f in os.listdir(DEM)]; TS=set(TL)
g_=np.load('graph.npz'); N=int(g_['N']); L=np.load('level.npz'); kp=L['keep']; X,Y,Dw,M=g_['x'][kp],g_['y'][kp],g_['d'][kp],L['M'][kp]
bk=defaultdict(list); key=(X>>8).astype(np.int64)*100000+(Y>>8); o=np.argsort(key); ks,st=np.unique(key[o],return_index=True)
for k,a,b in zip(ks,st,np.r_[st[1:],o.size]): bk[(int(k//100000),int(k%100000))]=o[a:b]
R=rails(); K=cKDTree(np.c_[np.concatenate([r[1] for r in R]),np.concatenate([r[2] for r in R])])
Z=np.load('net.npz'); lab,sea,LX,LY=Z['lab'],int(Z['sea']),int(Z['X0'])*64,int(Z['Y0'])*64
def lake(): # open water of lakes: one level, the middle height of its pixels
    H=defaultdict(list)
    for (x,y) in TL:
        q=lab[y*32-LY:y*32-LY+32,x*32-LX:x*32-LX+32]
        if q.size!=1024 or not ((q>0)&(q!=sea)).any(): continue
        h=rd(f'{DEM}{x}_{y}.png').reshape(32,8,32,8).mean((1,3))
        for l in np.unique(q):
            if l>0 and l!=sea: H[int(l)]+=h[q==l].tolist()
    return {l:max(0,float(np.median(v))-.5) for l,v in H.items()}
LK=lake()
def wetf(x,y):
    m=Image.new('L',(1024,1024)); d=ImageDraw.Draw(m); s=8/16; bx=shapely.box(x*2048-40,y*2048-40,x*2048+2090,y*2048+2090)
    for p in [(x//2+i,y//2+j) for i in(-1,0,1) for j in(-1,0,1)]:
        for g in G.get(p,[]):
            g=shapely.from_wkb(g)
            if not g.intersects(bx): continue
            for q in shapely.get_parts(g):
                if q.geom_type!='Polygon': continue
                e=lambda c:[((u-x*2048)*s+1.5,(v-y*2048)*s+1.5) for u,v in c]
                if not q.interiors: d.polygon(e(q.exterior.coords),fill=255)
                else:
                    n=Image.new('L',(1024,1024)); w=ImageDraw.Draw(n); w.polygon(e(q.exterior.coords),fill=255)
                    for i in q.interiors: w.polygon(e(i.coords),fill=0)
                    m.paste(255,mask=n)
    return np.asarray(m).reshape(256,4,256,4).mean((1,3))/255
def one(t):
    x,y=t; P=40; S=256+2*P; lev=np.full((S,S),np.nan,np.float32); wd=np.zeros((S,S),np.float32)
    for i in(-1,0,1):
        for j in(-1,0,1):
            o=bk.get((x+i,y+j))
            if o is None: continue
            a=X[o]-x*256+P; b=Y[o]-y*256+P; k=(a>=0)&(b>=0)&(a<S)&(b<S); lev[b[k],a[k]]=M[o][k]; wd[b[k],a[k]]=Dw[o][k]
    c=lab[y*32-LY-5:y*32-LY+37,x*32-LX-5:x*32-LX+37]
    if c.shape==(42,42) and ((c>0)&(c!=sea)).any():
        c=np.kron(c,np.ones((8,8),int)); k=(c>0)&(c!=sea)
        for l in np.unique(c[k]): lev[c==l]=LK.get(int(l),0); wd[c==l]=2
    h=rd(f'{DEM}{x}_{y}.png'); wet=wetf(x,y)>.5; I=slice(P,P+256); has=np.isfinite(lev); n=h.copy(); F=np.full((256,256),np.nan)
    if has.any():
        e,(a,b)=nd.distance_transform_edt(~has,return_indices=True); v=lev[a,b]; w=wd[a,b]; v=np.where(e<=np.maximum(w,0)+4,v,np.nan)[I,I]; F=v
    low=wet&(~np.isfinite(F)|(F<.6))&(h<6); n[low]=-3; mid=wet&np.isfinite(F)&(F>=.6); n[mid]=F[mid]; n[~wet&(h<.3)]=.3
    if (n!=h).any() or 1: Image.fromarray(enc(n)).save(f'{ROOT}dem12/{x}_{y}.png',optimize=True)
    # the level itself, only within 2.8 km of a line and beside the water
    if not np.isfinite(F).any(): return 0
    gy,gx=np.mgrid[0:256,0:256]; q,_=K.query(np.c_[gx.ravel()+x*256+.5,gy.ravel()+y*256+.5],distance_upper_bound=112); nr=np.isfinite(q).reshape(256,256); k=np.isfinite(F)&nr
    if not k.any(): return 0
    v=np.where(k,np.clip(np.round((F+4)*10)+1,1,65535),0).astype(int); f=f'{OUT}{x}_{y}.png'; Image.fromarray(np.dstack([v>>8,v&255,v*0]).astype(np.uint8)).save(f,optimize=True); return os.path.getsize(f)
if __name__=='__main__':
    print({l:round(v,1) for l,v in LK.items()}); shutil.rmtree(OUT,ignore_errors=True); os.makedirs(OUT)
    with ProcessPoolExecutor() as p: r=list(p.map(one,TL,chunksize=8))
    r=[v for v in r if v]; print(round(time.time()-T0),len(r),'level tiles',sum(r)//1024,'KB, largest',max(r)//1024)
