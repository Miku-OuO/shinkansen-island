# close-up cells: one z9 tile each, true shapes of rivers and lakes without the sea, plus the streams that are only a line
import pickle,json,math,os,sys,numpy as np,shapely,collections,shutil
from shapely.ops import linemerge
from shapely.geometry.polygon import orient
from concurrent.futures import ProcessPoolExecutor
OUT='../../rivers'; Z=np.load('net.npz'); lab,sea,X0,Y0=Z['lab'],int(Z['sea']),int(Z['X0']),int(Z['Y0'])
n=2048*4096; M=1/3.87  # tile units per metre at 36 N
G=collections.defaultdict(list)
for k,c,t,g in pickle.load(open('w11.pkl','rb')):
    g=shapely.from_wkb(g); b=g.bounds; G[(int((b[0]+b[2])/2//4096),int((b[1]+b[3])/2//4096))].append(g)
TILES=set(G)
def ll(a): return np.c_[a[:,0]/n*360-180,np.degrees(np.arctan(np.sinh(np.pi*(1-2*a[:,1]/n))))]
def enc(a,p=5e-5/2.5,o=(0,0)): q=np.round((ll(np.asarray(a))-o)/p).astype(int); q=np.r_[q[:1],np.diff(q,axis=0)]; q=q[np.r_[True,(q[1:]!=0).any(1)]]; return q.ravel().tolist()
def parts(g,t): return [q for q in shapely.get_parts(g) if q.geom_type==t] if not g.is_empty else []
def split(L,most):
    # a shape with more corners than this is cut along the zoom 11 tiles, so that the map can leave out the parts that are off the screen
    O=[]
    for q in L:
        if sum(map(len,q))<most*2: O.append(q); continue
        a=[np.cumsum(np.array(r).reshape(-1,2),0) for r in q]; g=shapely.Polygon(a[0],a[1:]).buffer(0)
        for i in range(-2,2):
            for j in range(-2,2):
                for v in shapely.get_parts(g.intersection(shapely.box(i*8789,j*7200-(j==-2)*3000,i*8789+8789,j*7200+7200+(j==1)*3000))):
                    if v.geom_type!='Polygon' or v.is_empty: continue
                    R=[]
                    for r in [v.exterior,*v.interiors]:
                        c=np.round(np.asarray(r.coords[:-1])).astype(int); c=np.r_[c[:1],np.diff(c,axis=0)]; c=c[np.r_[True,(c[1:]!=0).any(1)]]
                        if len(c)>2: R.append(c.ravel().tolist())
                        elif not R: break
                    if R: O.append(R)
    return O
def cell(k):
    cx,cy=k; g=[v for i in range(-1,5) for j in range(-1,5) for v in G.get((cx*4+i,cy*4+j),[])]
    P=[q for v in g for q in shapely.get_parts(v) if q.geom_type=='Polygon' and q.area>0]; Ln=[q for v in g for q in shapely.get_parts(v) if q.geom_type=='LineString']
    bx=shapely.box(cx*16384,cy*16384,cx*16384+16384,cy*16384+16384)
    U=shapely.unary_union(shapely.buffer(P,.6,join_style='mitre')) if P else shapely.Polygon()
    s=[]
    for q in parts(U.simplify(20).buffer(0).buffer(-600*M,quad_segs=3),'Polygon'):
        if q.area<2e6*M*M: continue # a harbour basin, not the open sea
        a=q.representative_point()
        if lab[int(a.y//64)-Y0*64,int(a.x//64)-X0*64]==sea: s.append(q)
    # open sea that was never fetched
    lakes=[]
    if s: U=U.difference(shapely.unary_union(s).buffer(615*M,quad_segs=8))
    U=U.intersection(bx); lakes=[]
    F=[q for q in parts(U,'Polygon') if q.area>2500*M*M]
    F=[q for q in parts(shapely.unary_union(F).simplify(5.5*M),'Polygon')] if F else []
    o=ll(np.array([[bx.bounds[0]+8192,bx.bounds[1]+8192]]))[0].round(3); pol=[]
    # a web of ditches round hundreds of fields is one shape with hundreds of holes, which from further off closes into a solid sheet: the wide water in it is
    # kept as it is, the web itself goes to a list of its own (w) that is only drawn close up
    web=[]; W=[]
    for q in F:
        if len(q.interiors)<5 or 2*q.area/q.length>70*M: W.append(q); continue
        k=q.buffer(-15*M,quad_segs=2); k=[v for v in parts(k,'Polygon') if v.area>8e3*M*M]
        k=shapely.unary_union([v.buffer(17*M,quad_segs=2) for v in k]).intersection(q) if k else shapely.Polygon()
        W+=[v for v in parts(k.simplify(3*M),'Polygon') if v.area>1.5e4*M*M]; web+=[v for v in parts(q.difference(k).simplify(3*M),'Polygon') if v.area>1500*M*M]
    def rings(L):
        O=[]
        for q in L: q=orient(q); O.append([enc(r.coords[:-1],o=o) for r in [q.exterior]+[h for h in q.interiors if abs(shapely.Polygon(h).area)>3000*M*M]])
        return O
    pol=rings(W); web=rings(web)
    L=linemerge(Ln) if Ln else shapely.Polygon(); L=L.intersection(bx) if not L.is_empty else L
    if not U.is_empty and not L.is_empty: L=L.difference(U)
    Lk=[]
    for q in shapely.get_parts(L):
        if q.geom_type=='LineString': Lk.append(q)
    lin=[enc(q.simplify(5.5*M).coords,o=o) for q in Lk if q.length>60*M]
    lin=[l for l in lin if len(l)>=4]; pol=[[r for r in q if len(r)>=6] for q in pol]; pol=[q for q in pol if q]; web=[[r for r in q if len(r)>=6] for q in web]; web=[q for q in web if q]
    pol=split(pol,6000); web=split(web,1500)
    if not pol and not lin: return None
    f=f'{OUT}/{cx}_{cy}.json'; json.dump({'o':o.tolist(),'p':pol,'w':web,'l':lin},open(f,'w'),separators=(',',':'))
    return [cx,cy,os.path.getsize(f),sum(len(r) for q in pol+web for r in q)//2+sum(map(len,lin))//2]
if __name__=='__main__':
    C=sorted({(a//4,b//4) for a,b in TILES}); only=[tuple(map(int,q.split('_'))) for q in sys.argv[1:]]
    if only: C=only
    else: shutil.rmtree(OUT,ignore_errors=True); os.makedirs(OUT)
    with ProcessPoolExecutor() as p: R=[r for r in p.map(cell,C) if r]
    pickle.dump(R,open('cells.pkl','wb')); s=sorted(r[2] for r in R); print(len(R),'files, KB total',sum(s)//1024,'median',s[len(s)//2]//1024,'max',s[-1]//1024,'pts max',max(r[3] for r in R))
