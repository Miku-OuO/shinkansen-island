# low water in the 3D ground: the height tiles (dem12) are noisy round 0 m, so a tidal river came out half photo, half water sheet, and fields below
# sea level stood under water. Inside the true water outline low ground goes under the sheet, outside it stays above
import pickle,glob,os,sys,numpy as np,shapely
from PIL import Image,ImageDraw
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
D='../../dem12/'; dry=len(sys.argv)>1
G=defaultdict(list)
for k,c,t,g in pickle.load(open('w11.pkl','rb')):
    if k=='waterarea': b=shapely.bounds(shapely.from_wkb(g)); G[(int((b[0]+b[2])/2//4096),int((b[1]+b[3])/2//4096))].append(g)
def one(f):
    k=os.path.basename(f)[:-4]; x,y=map(int,k.split('_'))
    im=Image.open(f); a=np.asarray(im.convert('RGB')).astype(float); h=a[...,0]*256+a[...,1]-200+a[...,2]/256
    if h.min()>4: return None
    par=[(x//2+i,y//2+j) for i in(-1,0,1) for j in(-1,0,1)]
    if (x//2,y//2) not in G and not any(p in G for p in par): return (k,'nodata',0,0)
    m=Image.new('L',(1024,1024)); d=ImageDraw.Draw(m); s=8/16  # 4 px for each height sample
    bx=shapely.box(x*2048-40,y*2048-40,x*2048+2090,y*2048+2090)
    for p in par:
        for g in G.get(p,[]):
            g=shapely.from_wkb(g)
            if not g.intersects(bx): continue
            for q in shapely.get_parts(g):
                if q.geom_type!='Polygon': continue
                e=lambda c:[((u-x*2048)*s+1.5,(v-y*2048)*s+1.5) for u,v in c]
                n=Image.new('L',(1024,1024)) if q.interiors else None
                if n is None: d.polygon(e(q.exterior.coords),fill=255)
                else:
                    w=ImageDraw.Draw(n); w.polygon(e(q.exterior.coords),fill=255)
                    for i in q.interiors: w.polygon(e(i.coords),fill=0)
                    m.paste(255,mask=n)
    f4=np.asarray(m).reshape(256,4,256,4).mean((1,3))/255; wet=f4>.5
    N=h.copy(); A=wet&(h>-3)&(h<4); B=~wet&(h<.3)
    # tiles of the open sea that hold no water outline at all are left alone
    N[A]=-3; N[B]=.3
    if not (A.any() or B.any()): return None
    v=np.round((N+200)*256).astype(int); o=np.dstack([v>>16,(v>>8)&255,v&255]).astype(np.uint8)
    if not dry: Image.fromarray(o).save(f,optimize=True)
    return (k,'ok',int((A&(h>=-.8)).sum()),int((B&(h<-.8)).sum()))
if __name__=='__main__':
    with ProcessPoolExecutor(3) as p: R=[r for r in p.map(one,sorted(glob.glob(D+'*.png')),chunksize=8) if r]
    print(len(R),'tiles',sum(r[1]=='nodata' for r in R),'without data; new water px',sum(r[2] for r in R),'land no longer under water px',sum(r[3] for r in R)); print(sorted(R,key=lambda r:-r[3])[:6],sorted(R,key=lambda r:-r[2])[:6],[r[0] for r in R if r[1]=='nodata'][:9])
