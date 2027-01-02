# hats anew, a straight fringe for the bob, loose bits at the temples gone
from garb import *
import sys
def whole(n): l=pickle.load(open(f'out/p0/{n}.pkl','rb'))['lods'][0]; return P(l['co'],l['no'],l['uv'],l['tri'],{k:v for k,v in l['W'].items()},{},''),regions(l['uv'][l['tri']].mean(1))
def isl(p):
    _,inv=np.unique(np.round(p.co/2e-5).astype(np.int64),axis=0,return_inverse=True); inv=inv.ravel(); t=inv[p.tri]; L=np.arange(inv.max()+1)
    while 1:
        m=L[t].min(1); n=L.copy(); [np.minimum.at(n,t[:,k],m) for k in range(3)]
        if (n==L).all(): return L[t[:,0]]
        L=n
def lathe(prof,yb,top,uvf,n=40,c=-.018,a=(.139,.117),back=0.):
    R=[];UV=[]
    for i in range(n+1):
        th=2*np.pi*i/n; b=yb(np.cos(th)); row=[]; ur=[]
        for j,(r,f) in enumerate(prof): y=b+(top-b)*f; row.append([c+a[0]*r*np.cos(th)-back*max(0,f)**2,y,a[1]*r*np.sin(th)]); ur.append(uvf(i/n,j/(len(prof)-1)))
        R.append(row); UV.append(ur)
    g=grid(np.array(R),np.array(UV,float),'Head',''); d=g.co-np.array([c,1.50,0]); 
    q=g.co[g.tri]; fn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
    if (fn*(q.mean(1)-np.array([c,1.50,0]))).sum()<0: g.tri=g.tri[:,::-1]
    g.no=vnorm(g.co,g.tri); return g
def tame(p): # single locks that stick out at the crown lie down
    C=np.array([-.018,1.545,0]); d=p.co-C; r=np.linalg.norm(d,axis=1); D=d/r[:,None]; m=np.nonzero(p.co[:,1]>1.605)[0]; lim=[]
    for i in m: q=D[m]@D[i]>.955; lim.append(np.percentile(r[m][q],65)+.0015)
    r2=r.copy(); e_=r[m]-np.array(lim)+.006; r2[m]=np.where(e_>0,np.array(lim)-.006+.006*(1-np.exp(-np.maximum(e_,0)/.006)),r[m]); p.co=C+D*r2[:,None]; k=(ss(1.585,1.625,p.co[:,1])*.85)[:,None]; p.no=nrm(p.no*(1-k)+D*k); return p
def fin(n,ps,r,t1=1100):
    if n not in('h_cap','h_beanie','h_perm','h_staff'): ps=[tame(join(ps))]
    b=join(ps); b.W={'Head':np.ones(len(b.co))}; L=[b]+[decimate(b,k/len(b.tri)) for k in(t1,200)]; pickle.dump(dict(name=n,meta={},lods=[dict(co=q.co,no=q.no,uv=q.uv,tri=q.tri,W=q.W,bl=None,mo=None) for q in L]),open(f'out/p/{n}.pkl','wb')); print(n,[len(q.tri) for q in L])
def clean(p):
    I=isl(p); keep=np.ones(len(p.tri),bool)
    for i in np.unique(I):
        m=I==i; c=p.co[p.tri[m]].reshape(-1,3); lo,hi=c.min(0),c.max(0)
        if hi[1]<1.535 and lo[0]>.02 and min(abs(lo[2]),abs(hi[2]))>.045: keep[m]=0; print('  drop',m.sum(),lo.round(3),hi.round(3))
    p=p.keep(keep); I=isl(p); out=[]
    for i in np.unique(I): # locks that hang into the eye end above it
        q=p.keep(I==i); c=q.co
        if ((c[:,0]>.060)&(c[:,1]<1.487)&(abs(c[:,2])<.083)&(abs(c[:,2])>.045)).any(): q=clip(q,lambda c:c[:,1]-(1.493+.10*(.10-c[:,0])))[0]; print('  cut',i)
        if q is not None: out.append(q)
    return join(out)
def temple(p,head,XH,off=.0045,z0=.035): # the hairline at the temples: a close layer on the skin with one clean curved edge and a short sideburn, under locks that leave there
    h,(r,K)=whole(head); h=h.keep(np.isin(r,[K.index(k) for k in('faceF','faceM') if k in K])); c=h.co[h.tri].mean(1); h=h.keep((c[:,1]>1.47)&(abs(c[:,2])>z0)&(c[:,0]<.13)); h=weld(h)
    for _ in range(2): # finer, for a smooth edge
        T=h.tri; E={}; ex=[]; n0=len(h.co)
        def mid(a,b):
            k=(min(a,b),max(a,b))
            if k not in E: E[k]=n0+len(ex); ex.append(k)
            return E[k]
        N=[]
        for a,b,c_ in T: x,y,z=mid(a,b),mid(b,c_),mid(c_,a); N+=[[a,x,z],[x,b,y],[z,y,c_],[x,y,z]]
        ex=np.array(ex); g=lambda q:np.concatenate([q,(q[ex[:,0]]+q[ex[:,1]])/2]); h=P(g(h.co),nrm(g(h.no)),g(h.uv),np.array(N),{k:g(v) for k,v in h.W.items()},{},'')
    Y=[1.47,1.492,1.500,1.515,1.54,1.58,1.62]; lev=lambda c:np.minimum(np.interp(c[:,1],Y,XH)+.0022*np.cos(c[:,1]*420)-c[:,0],c[:,1]-np.interp(c[:,0],[-.09,-.062,-.050,.001,.007],[1.47,1.49,1.521,1.518,1.487]))
    h=clip(h,lev)[0]; h.co=h.co+h.no*off*np.clip(lev(h.co)/.012,.25,1)[:,None]; from mathutils.kdtree import KDTree; kd=KDTree(len(p.co)); [kd.insert(Vector(v),i) for i,v in enumerate(p.co)]; kd.balance(); h.uv=p.uv[[kd.find(Vector(v))[1] for v in h.co]]; h.uv[:]=np.median(h.uv,0); h.W={'Head':np.ones(len(h.co))}; print('  temple',len(h.tri)); return join([p,h])
FEM=[.006,.022,.038,.052,.062,.070,.076]; YH=[1.47,1.492,1.500,1.515,1.54,1.58,1.62]
def edge(p,XH,low=0.,all_=False): # locks that leave at the temples begin at the same clean line
    I=isl(p); out=[]
    for i in np.unique(I):
        q=p.keep(I==i); c=q.co; lo,hi=c.min(0),c.max(0)
        if abs(c[:,2]).max()>.06 and (all_ or (hi[1]<1.612 and lo[0]<-.03 and hi[0]<.090)):
            q=clip(q,lambda c:np.maximum(np.minimum(np.interp(c[:,1],YH,XH)+.0022*np.cos(c[:,1]*420)+.001-c[:,0],np.where(c[:,0]>-.03,c[:,1]-low,1)),.056-abs(c[:,2])))[0]
        if q is not None and len(q.tri): out.append(q)
    return join(out)
def hatfringe(n,lim,top): # a fringe that comes out from under a hat
    u,_=whole(n); u=fringe(u,lim=lim); I=isl(u); k=np.zeros(len(u.tri),bool)
    for i in np.unique(I):
        m=I==i; c=u.co[u.tri[m]].reshape(-1,3)
        if c[:,1].min()>1.455 and c[:,0].max()>.060 and abs(c[:,2]).max()<.106: k[m]=1
    u=clip(u.keep(k),lambda c:top-c[:,1])[0]; kk=ss(1.535,1.550,u.co[:,1]); rr=np.hypot((u.co[:,0]+.018)/.131,u.co[:,2]/.110); f=np.where(rr>1,1/np.maximum(rr,1e-6),1)*kk+1-kk; u.co[:,0]=-.018+(u.co[:,0]+.018)*f; u.co[:,2]*=f; print('hat fringe',len(u.tri)); return u
def nofront(p): c=p.co[p.tri].mean(1); return p.keep(~((c[:,0]>.036)&(abs(c[:,2])<.087)&(c[:,1]>1.47)))
def sparse(p): # the ragged little tufts before the ears
    I=isl(p); k=np.ones(len(p.tri),bool)
    for i in np.unique(I):
        m=I==i; c=p.co[p.tri[m]].reshape(-1,3); lo,hi=c.min(0),c.max(0)
        if hi[1]<1.60 and hi[0]>.016 and lo[0]>-.066 and max(abs(lo[2]),abs(hi[2]))>.08 and hi[1]-lo[1]<.12: k[m]=0
    print('  tufts',(~k).sum()); return p.keep(k)
_face=[]
def close(c,y0): # the fringe lies near the forehead, so that from above it does not hide the eyes
    if not _face:
        h,_=whole('hf1'); from mathutils.bvhtree import BVHTree; _face.append(BVHTree.FromPolygons([tuple(v) for v in h.co],[tuple(int(i) for i in t) for t in h.tri]))
    for i in np.nonzero((c[:,0]>.05)&(c[:,1]<y0)&(abs(c[:,2])<.062))[0]:
        h=_face[0].ray_cast(Vector((.4,c[i,1],c[i,2])),Vector((-1,0,0)))[0]
        if h is None: continue
        g=c[i,0]-h[0]; k=float(ss(y0,y0-.05,c[i,1:2])[0]*ss(.062,.046,abs(c[i,2:3]))[0])
        if g>.005: c[i,0]-=(g-.005)*.55*k
def fringe(p,lim=1.494,open_=0.,y0=1.585,side_=0.): # locks before the face are drawn up until their points end above the eyes; open_: parted in the middle by this much
    I=isl(p); out=[]; nn=0
    for i in np.unique(I):
        q=p.keep(I==i); c=q.co; f=(c[:,0]>.045)&(abs(c[:,2])<.060)&(c[:,1]<y0)
        if side_ and c[:,0].mean()>.02 and abs(c[:,2][c[:,1]<1.55]).mean()>.045 and c[:,1].max()>1.50 and c[:,1].min()<side_: y=c[:,1]; c[:,1]=np.where(y<y0,y0-(y0-y)*(y0-side_)/(y0-y.min()),y); nn+=100
        if f.any() and c[:,1].max()>1.50 and c[:,1].min()>1.435:
            z_=abs(c[:,2]); tip=c[f][:,1].min()
            if tip<lim+.016: # each point by its own share of the way down, less towards the temples
                side=ss(.072,.050,z_)*ss(.02,.05,c[:,0]); y=c[:,1]; y2=np.where(y<y0,y0-(y0-y)*(y0-lim)/(y0-tip),y); c[:,1]=y+(y2-y)*side; c[:,0]-=(y2-y)*side*.10; nn+=1
            if open_: y=c[:,1]; d=ss(1.60,1.50,y)*ss(.02,.06,c[:,0]); s=np.sign(c[f][:,2].mean()) or 1; c[:,2]+=s*open_*d*ss(.075,.0,abs(c[:,2])); c[:,0]-=open_*.25*d
            close(c,y0); q.no=vnorm(c,q.tri) if 0 else q.no
        out.append(q)
    print('  fringe',nn); return join(out)
def puffs(p,r,n,sink=.35,seed=3,bump=.25): # soft round curls set close together over the old shape, which stays underneath as the ground
    rg=np.random.default_rng(seed); c=p.co[p.tri]; ar=np.linalg.norm(np.cross(c[:,1]-c[:,0],c[:,2]-c[:,0]),axis=1); k=rg.choice(len(c),9000,p=ar/ar.sum()); u=rg.random((9000,2)); m=u.sum(1)>1; u[m]=1-u[m]; X=c[k,0]+(c[k,1]-c[k,0])*u[:,:1]+(c[k,2]-c[k,0])*u[:,1:]; C=np.array([-.018,1.545,0]); out=[nrm(X-C)]; o=(out[0]*np.stack([p.no[p.tri[k,0]]],0)[0]).sum(1)>.1; X=X[o]; P_=[X[0]]
    while len(P_)<n: d=np.min(np.linalg.norm(X[:,None]-np.array(P_)[None],axis=2),1); j=d.argmax(); P_.append(X[j]); dm=d[j]
    print('  puffs',n,'spacing',dm.round(4)); import bmesh; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1.); V=np.array([v.co[:] for v in bm.verts]); T=np.array([[v.index for v in f.verts] for f in bm.faces]); L=[]
    for x in P_:
        N_=nrm((x-C)[None])[0]; a=nrm(np.cross(N_,[.3,.9,.2])[None])[0]; b=np.cross(N_,a); R_=r*rg.uniform(.80,1.25); w=V@np.array([[1,0,0],[0,1,0],[0,0,1]]); keep=w[T].mean(1)[:,2]>-.05; G=w[:,:1]*a*R_*1.05+w[:,1:2]*b*R_*.95+w[:,2:]*N_*R_*.50+x-N_*R_*.10; no=nrm(w[:,:1]*a+w[:,1:2]*b+w[:,2:]*N_*1.3); uv=np.zeros((len(G),2)); q=P(G,nrm(no*.62+nrm(G-C)*.55),uv,T.copy(),{},{},'').keep(keep); L.append(q)
    g=join(L); return g
def smoothn(p,k=.7): p.no=nrm(p.no*(1-k)+nrm(p.co-np.array([-.018,1.53,0]))*k); return p
x,y,w,h=LAY['swt']; rb=lambda u,v:((x+.1+u*7.68)/U,(y+6.9-v*.8)/U)
if __name__=='__main__':
    p,(r,K)=whole('h_beanie'); f_=p.co[p.tri].mean(1); p=clean(p.keep((r!=K.index('pal'))&~((f_[:,0]>.062)&(abs(f_[:,2])<.062)))); yb=lambda c:1.522+.027*c
    dome=[(np.cos(t)**.72,.20+.80*np.sin(t)**1.0) for t in np.linspace(0.12,np.pi/2,11)]; pr=[(.985,0.),(1.03,.01),(1.055,.06),(1.06,.16),(1.05,.25),(1.01,.285),(.985,.27)]+[(a*1.0,max(b,.29)) for a,b in dome]; 
    def under(u,top=1.566): # hair that goes up under a hat keeps inside it
        u=clip(u,lambda c:top-c[:,1])[0]; kk=ss(1.515,1.540,u.co[:,1]); rr=np.hypot((u.co[:,0]+.018)/.131,u.co[:,2]/.110); f=np.where(rr>1,1/np.maximum(rr,1e-6),1)*kk+1-kk; u.co[:,0]=-.018+(u.co[:,0]+.018)*f; u.co[:,2]*=f; return u
    b_,_=whole('h_bob'); I_=isl(b_); k_=np.ones(len(b_.tri),bool)
    for i in np.unique(I_):
        m=I_==i; c_=b_.co[b_.tri[m]].reshape(-1,3)
        if c_[:,1].min()>1.47 and c_[:,0].max()>.07 and c_[:,0].mean()>.03: k_[m]=0
    fin('h_beanie',[under(b_.keep(k_)),hatfringe('h_long',1.502,1.566),lathe(pr,yb,1.664,rb,back=.012)],[.5,.12])
    p,(r,K)=whole('h_cap'); p=clean(p.keep(r!=K.index('pal'))); yb=lambda c:1.518+.030*c; cst=lambda i:(lambda u,v:tuple(pc(i,1)[0])); dome=[(np.cos(t)**.62,np.sin(t)) for t in np.linspace(0,np.pi/2,12)]; A_=lathe([(.97,-.01)]+[(a*1.0,b) for a,b in dome],yb,1.648,cst(13),back=.0); band=lathe([(1.004,.0),(1.010,.03),(1.010,.13),(1.0,.16)],yb,1.648,cst(12))
    R=[]
    for th in np.linspace(-1.15,1.15,23):
        e=np.cos(th/1.15*np.pi/2)**.55; R.append([[-.018+(.139+.054*q*e)*np.cos(th*.92),1.518+.030*np.cos(th)+.012+.002*q*e-.026*q*e*np.sin(th)**2*1.2-.004,(.117+.022*q*e)*np.sin(th*.92)] for q in np.linspace(0,1,5)])
    b=grid(np.array(R),np.zeros((23,5,2)),'Head',''); b.uv=pc(13,len(b.co)); b2=b.copy(); b2.co=b.co-np.array([0,.0035,0]); b2.uv=pc(12,len(b.co)); 
    if b.no[:,1].mean()<0: b.tri=b.tri[:,::-1]; b.no=-b.no; 
    b2.tri=b.tri[:,::-1]; b2.no=-b.no; bt=lathe([(.07,1.0),(.06,1.035),(.0,1.045)],yb,1.648,cst(12),n=10); CH=[.008,.022,.042,.056,.066,.072,.076]; p=temple(edge(nofront(p),CH,1.462,True),'hf1',CH); u_=hatfringe('h_m1',1.503,1.566); fin('h_cap',[p,u_,A_,band,b,b2,bt],[.5,.12])
    for n in('h_crop','h_m2'): p,_=whole(n); fin(n,[clean(p)],[.5,.10])
    p,_=whole('h_bob'); q,_=whole('h_long'); I=isl(q); k=np.zeros(len(q.tri),bool)
    for i in np.unique(I):
        m=I==i; c=q.co[q.tri[m]].reshape(-1,3); lo,hi=c.min(0),c.max(0)
        if lo[1]>1.44 and hi[0]>.07 and abs(c[:,2]).max()<.095 and c[:,0].mean()>.03: k[m]=1
    print('fringe',k.sum()); I=isl(p); d=np.zeros(len(p.tri),bool)
    for i in np.unique(I):
        m=I==i; c=p.co[p.tri[m]].reshape(-1,3); lo,hi=c.min(0),c.max(0); print('  bob',m.sum(),lo.round(3),hi.round(3))
        if lo[1]>1.47 and hi[0]>.07 and c[:,0].mean()>.03: d[m]=1
    f=q.keep(k); f.co=f.co+nrm(f.co-np.array([-.01,1.53,0]))*(.004*ss(1.66,1.60,f.co[:,1:2])-.012*ss(1.635,1.66,f.co[:,1:2])); fin('h_bob',[p.keep(~d),f],[.5,.10])
    for n,kw in(('h_pony',dict(lim=1.505,side_=1.514)),('h_low',dict(lim=1.502,open_=.022)),('h_bun',dict(lim=1.506,side_=1.512)),('h_twin',dict(lim=1.503,open_=.010)),('h_short',dict(lim=1.502)),('h_m1',dict(lim=1.501)),('h_m2',dict(lim=1.502)),('h_m3',dict(lim=1.502)),('h_thin',dict(lim=1.503)),('h_crop',dict(lim=1.503)),('h_side',dict(lim=1.502)),('h_wavy',dict(lim=1.502)),('h_long',dict(lim=1.502))):
        p,_=whole(n); q=fringe(clean(p) if n in('h_crop','h_m2') else p,**kw)
        if n in('h_pony','h_bun'): q=temple(edge(q,FEM),'hf1',FEM)
        if n=='h_short': # an even fringe, no skin between parted locks
            q,_=whole(n); I_=isl(q); k_=np.ones(len(q.tri),bool)
            for i in np.unique(I_):
                m=I_==i; c_=q.co[q.tri[m]].reshape(-1,3); lo,hi=c_.min(0),c_.max(0)
                if lo[1]>1.455 and hi[0]>.07 and c_[:,0].mean()>.03: k_[m]=0
            u_,_=whole('h_long'); u_=fringe(u_,lim=1.503); I_=isl(u_); g_=np.zeros(len(u_.tri),bool)
            for i in np.unique(I_):
                m=I_==i; c_=u_.co[u_.tri[m]].reshape(-1,3)
                if c_[:,1].min()>1.455 and c_[:,0].max()>.07 and abs(c_[:,2]).max()<.100: g_[m]=1
            print('short',(~k_).sum(),g_.sum()); q=q.keep(k_); q=clip(q,lambda c:np.maximum(np.maximum(.052-c[:,0],c[:,1]-1.592),abs(c[:,2])-.074))[0]; q=join([q,u_.keep(g_)])
        if n=='h_thin': TH=[.008,.013,.015,.015,.013,.011,.008]; q=temple(edge(q,TH,1.462,True),'hm1',TH)
        fin(n,[q],[])
    fu=lambda p:regions(p.uv[p.tri].mean(1))
    p,(r,K)=whole('h_perm'); f=p.keep(r==K.index('fur')); g=puffs(f,.0275,84); fx,fy,fw,fh=LAY['fur']; g.uv=np.zeros((len(g.co),2))+[(fx+.5*fw)/U,(fy+.5*fh)/U]; p.co=np.array([-.018,1.545,0])+(p.co-np.array([-.018,1.545,0]))*.955; smoothn(p,.85); fin('h_perm',[p,g],[],2400)
    for n in('h_curl','h_round'): p,_=whole(n); fin(n,[smoothn(p)],[])
    # the member of staff: a softer cap, lower, its crown rounded and raised at the front
    p,(r,K)=whole('h_staff'); p=fringe(p.keep(r==K.index('hairF')),lim=1.497,open_=.016); c0=np.array([-.008,1.590,0]); ca,sa=np.cos(-.085),np.sin(-.085)
    def turn(prof,col,n=48):
        R=[]
        for a in np.linspace(0,2*np.pi,n+1):
            row=[]
            for (rr,hh,up) in prof: q=np.array([np.cos(a)*rr*1.08,hh+up*(.5+.5*np.cos(a))**1.5,np.sin(a)*rr]); row.append(c0+[q[0]*ca-q[1]*sa,q[0]*sa+q[1]*ca,q[2]])
            R.append(row)
        g=grid(np.array(R),np.zeros((n+1,len(prof),2)),'Head',''); q=g.co[g.tri]; f=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
        if (f*(q.mean(1)-c0+[0,.02,0])).sum()<0: g.tri=g.tri[:,::-1]
        g.no=vnorm(g.co,g.tri); g.uv=pc(col,len(g.co)); return g
    NV,BD,DK,GO,RD=14,12,1,2,4; crown=[(.1135,.030,0),(.1165,.036,.003),(.1205,.043,.008),(.1228,.049,.012)]; top=[(.1230,.0530,.0135),(.1215,.0570,.0150),(.1175,.0600,.0165),(.110,.0620,.0175),(.092,.0640,.0180),(.065,.0652,.0170),(.035,.0656,.0150),(.0005,.0656,.0130)]
    C=[turn([(.1120,-.002,0),(.1135,.000,0),(.1138,.012,0),(.1140,.026,0),(.1135,.030,0)],BD),turn(crown,NV),turn([crown[-1],(.1242,.0505,.0127),(.1240,.0520,.0132),top[0]],RD,48),turn(top,NV),turn([(.1142,.0215,0),(.1150,.0225,0),(.1150,.0255,0),(.1142,.0265,0)],GO)]
    R=[]
    for a in np.linspace(-1.10,1.10,25):
        e=np.cos(a/1.10*np.pi/2)**.62; row=[]
        for q in np.linspace(0,1,7): rr=.1128+.047*q*e; v=np.array([np.cos(a)*rr*1.08,.0045-.020*q*e-.012*(q*e)**2-.010*np.sin(a)**2*q,np.sin(a)*rr*(1-.03*q)]); row.append(c0+[v[0]*ca-v[1]*sa,v[0]*sa+v[1]*ca,v[2]])
        R.append(row)
    b=grid(np.array(R),np.zeros((25,7,2)),'Head',''); b.uv=pc(DK,len(b.co))
    if b.no[:,1].mean()<0: b.tri=b.tri[:,::-1]; b.no=-b.no
    b2=b.copy(); b2.co=b.co-[0,.0030,0]; b2.tri=b.tri[:,::-1]; b2.no=-b.no
    an=np.linspace(0,2*np.pi,17)[:-1]; f_=lambda rr,hh,d:[c0+np.array([(.1142*1.08+d)*ca-hh_*sa,(.1142*1.08+d)*sa+hh_*ca,rr*np.sin(t)]) for t in an for hh_ in[hh+rr*np.cos(t)]]
    P0=np.array([c0+np.array([(.1142*1.08+.0055)*ca-.017*sa,(.1142*1.08+.0055)*sa+.017*ca,0])]+f_(.0075,.017,.0045)+f_(.0115,.017,.0005)); T=[]
    for i in range(16): j=(i+1)%16; T+=[[0,1+i,1+j],[1+i,17+i,17+j],[1+i,17+j,1+j]]
    T=np.array(T); bd=P(P0,vnorm(P0,T),pc(GO,len(P0)),T,{},{},'')
    if bd.no[:,0].mean()<0: bd.tri=bd.tri[:,::-1]; bd.no=-bd.no
    fin('h_staff',[p]+C+[b,b2,bd],[],1500)
