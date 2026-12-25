# country-wide file: graded centre lines and the larger lakes
import pickle,json,numpy as np,shapely,os
Z=np.load('net.npz'); lab,sea,X0,Y0=Z['lab'],int(Z['sea']),int(Z['X0']),int(Z['Y0']); n=2048*4096; M=1/3.87; PR=5e-4
def ll(a): return np.c_[a[:,0]/n*360-180,np.degrees(np.arctan(np.sinh(np.pi*(1-2*a[:,1]/n))))]
def enc(a): q=np.round(ll(np.asarray(a))/PR).astype(int); q=np.r_[q[:1],np.diff(q,axis=0)]; q=q[np.r_[True,(q[1:]!=0).any(1)]]; return q.ravel().tolist()
import glob
def un(o,l): q=np.cumsum(np.array(l).reshape(-1,2),0)*2e-5+o; return np.c_[(q[:,0]+180)/360*n,(1-np.log(np.tan(np.radians(q[:,1]))+1/np.cos(np.radians(q[:,1])))/np.pi)/2*n]
P=[]
for f in glob.glob('../../rivers/*.json'):
    d=json.load(open(f))
    for p in d['p']:
        g=shapely.Polygon(un(d['o'],p[0])).buffer(0)
        if g.area<.1e6*M*M: continue
        g=g.simplify(15).buffer(-110*M,quad_segs=2)
        if not g.is_empty: P.append(g.buffer(118*M,quad_segs=2))
U=shapely.unary_union(P)
K=[]
for q in shapely.get_parts(U):
    a=q.representative_point(); i,j=int(a.y//64)-Y0*64,int(a.x//64)-X0*64
    if q.area<.6e6*M*M or lab[i,j]==sea: continue
    q=q.simplify(60*M); km2=q.area/(M*M*1e6); K.append([round(km2,1)]+[enc(r.coords[:-1]) for r in [q.exterior]+[h for h in q.interiors if shapely.Polygon(h).area>.05e6*M*M]])
K.sort(key=lambda k:-k[0]); print(len(K),'lakes',[(k[0],round(k[1][0]*PR,2),round(k[1][1]*PR,2)) for k in K[:24]])
C=pickle.load(open('chains.pkl','rb')); R=[[] for _ in range(8)]; pts=0
for c,p,u,w in C:
    e=enc(shapely.LineString(p).simplify((70 if c>3 else 60)*M).coords)
    if len(e)>=4: R[c].append(e); pts+=len(e)//2
D='../../'; J=lambda n,o:(json.dump(o,open(D+n,'w'),separators=(',',':')),print(n,os.path.getsize(D+n)//1024,'KB'),os.system(f'gzip -c {D+n}|wc -c'))
J('rivers.json',{'r':[[],[]]+R[2:],'k':K,'c':sorted(os.path.basename(q)[:-5] for q in glob.glob(D+'rivers/*.json'))}); J('rivers-small.json',{'r':R[:2]}); print(pts,'points') # the two smallest grades are only fetched when the map comes that close
