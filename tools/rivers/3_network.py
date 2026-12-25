# river network: raster at 1/8 tile unit (about 31 m), thinned to centre lines, then every piece gets the length of river upstream of it
import pickle,time,numpy as np,shapely,numba as nb
from PIL import Image,ImageDraw
from collections import defaultdict
from scipy import ndimage as nd
from concurrent.futures import ProcessPoolExecutor
import glob,os
T0=time.time(); log=lambda *a:print(round(time.time()-T0),*a,flush=True)
Q=512
def rast(a):
    t,G=a; im=Image.new('L',(Q,Q)); d=ImageDraw.Draw(im); f=lambda c:[((x-t[0]*4096)/8-.5,(y-t[1]*4096)/8-.5) for x,y in c]
    P=[q for k,g in G for q in shapely.get_parts(shapely.from_wkb(g))]
    for q in P:
        if q.geom_type=='Polygon':
            if q.interiors:
                m=Image.new('L',(Q,Q)); e=ImageDraw.Draw(m); e.polygon(f(q.exterior.coords),fill=1,outline=1)
                for h in q.interiors: 
                    if len(h.coords)>3: e.polygon(f(h.coords),fill=0,outline=1)
                im.paste(1,mask=m.point(lambda v:v*255))
            else: d.polygon(f(q.exterior.coords),fill=1,outline=1)
        elif q.geom_type=='LineString': d.line(f(q.coords),fill=1)
    return t,np.packbits(np.asarray(im)>0)
@nb.njit(cache=True)
def thin(a,core):
    H,W=a.shape
    ys,xs=np.nonzero(a); n=0; L=np.empty((ys.size,2),np.int32)
    for i in range(ys.size):
        y=ys[i];x=xs[i]
        if not core[y,x] and 0<y<H-1 and 0<x<W-1: L[n,0]=y;L[n,1]=x;n+=1
    D=np.empty((n,2),np.int32)
    for it in range(200):
        ch=0
        for s in (0,1):
            m=0;r=0
            for i in range(n):
                y=L[i,0];x=L[i,1]
                p2=a[y-1,x];p3=a[y-1,x+1];p4=a[y,x+1];p5=a[y+1,x+1];p6=a[y+1,x];p7=a[y+1,x-1];p8=a[y,x-1];p9=a[y-1,x-1]
                B=p2+p3+p4+p5+p6+p7+p8+p9
                C=((not p2) and p3)+((not p3) and p4)+((not p4) and p5)+((not p5) and p6)+((not p6) and p7)+((not p7) and p8)+((not p8) and p9)+((not p9) and p2)
                ok=2<=B<=6 and C==1 and ((p2*p4*p6==0 and p4*p6*p8==0) if s==0 else (p2*p4*p8==0 and p2*p6*p8==0))
                if ok: D[m,0]=y;D[m,1]=x;m+=1
                else: L[r,0]=y;L[r,1]=x;r+=1
            for i in range(m): a[D[i,0],D[i,1]]=0
            n=r;ch+=m
        if not ch: break
    return a
def block(a):
    (bx,by),W,C=a # 10x10 tiles, inner 8x8
    w=np.ones((10*Q,10*Q),np.uint8); c=np.ones_like(w,bool)
    for (i,j),v in W.items(): w[j*Q:j*Q+Q,i*Q:i*Q+Q]=np.unpackbits(v).reshape(Q,Q)
    c=np.kron(C,np.ones((8,8),bool)); c=nd.binary_dilation(c,iterations=26)&(w>0); dt=nd.distance_transform_edt(w)
    thin(w,c); w[c]=0; I=slice(Q,9*Q); s=w[I,I]; y,x=np.nonzero(s); d=dt[I,I][y,x]
    # where a line meets open water: the label is looked up later from the coarse grid
    cc=nd.binary_dilation(c,np.ones((3,3)))[I,I][y,x]
    return x+bx*Q,y+by*Q,d,cc
if __name__=='__main__':
    R=pickle.load(open('w11.pkl','rb')); G=defaultdict(list)
    for f in glob.glob('raw/z11/*.pbf'): G[tuple(map(int,os.path.basename(f)[:-4].split('_')))]
    for k,c,t,g in R:
        b=shapely.bounds(shapely.from_wkb(g)); G[(int((b[0]+b[2])/2//4096),int((b[1]+b[3])/2//4096))].append((k,g))
    with ProcessPoolExecutor() as p:
        A=dict(p.map(rast,G.items(),chunksize=16)); log('raster',len(A))
        X0=min(t[0] for t in A)//8*8-8; Y0=min(t[1] for t in A)//8*8-8; X1=max(t[0] for t in A)//8*8+16; Y1=max(t[1] for t in A)//8*8+16
        cg=np.ones(((Y1-Y0)*64,(X1-X0)*64),bool)
        for t,v in A.items(): cg[(t[1]-Y0)*64:(t[1]-Y0)*64+64,(t[0]-X0)*64:(t[0]-X0)*64+64]=np.unpackbits(v).reshape(Q,Q).reshape(64,8,64,8).all((1,3))
        core=nd.binary_opening(cg,np.ones((3,3))); lab,n=nd.label(core); sea=lab[0,0]; log('cores',n,'sea share',(lab==sea).mean())
        J=[]
        for bx in range(X0+8,X1-8,8):
            for by in range(Y0+8,Y1-8,8):
                W={(i,j):A[(bx-1+i,by-1+j)] for i in range(10) for j in range(10) if (bx-1+i,by-1+j) in A}
                if not any((bx+i,by+j) in A for i in range(8) for j in range(8)): continue
                J.append(((bx,by),W,core[(by-1-Y0)*64:(by+9-Y0)*64,(bx-1-X0)*64:(bx+9-X0)*64]))
        log('blocks',len(J)); O=list(p.map(block,J))
    x,y,d,c=[np.concatenate([o[i] for o in O]) for i in range(4)]; log('skeleton px',x.size)
    x_,y_=x,y
    # Omura bay is joined to the sea by straits too narrow for the coarse grid: count it as sea, not as a lake
    n=2048*64; x=int((129.86+180)/360*n)-X0*64; import math; r=math.radians(32.96); y=int((1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*n)-Y0*64
    if lab[y,x]: lab[lab==lab[y,x]]=sea
    np.savez('net.npz',x=x_,y=y_,d=d.astype('f4'),c=c,lab=lab.astype('i4'),sea=sea,X0=X0,Y0=Y0)
