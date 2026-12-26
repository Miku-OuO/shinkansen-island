from wd import *
HC=JF['Head']+np.array([.01,.075,0]); HY=JF['Head'][1]
def strands(m,key,drop=()): # the locks of a sample hair, brought to the common head
    ps,J=model(m); torelhead(ps,J); q=[wmap(p) for p in ps if 'HAIR' in p.mat and 'HairBack' not in p.mat and not (p.mat.startswith('F00_000_00_HAIR') ) and p.tag not in drop]; b=[p for p in ps if 'HairBack' in p.mat]; q=[p for p in q if not any(p is x for x in b)]
    h=join(q); h.uv=at.uv(key,np.stack([h.uv[:,0]/1.6,h.uv[:,1]],1))
    if b: c=wmap(b[0]); c.uv=at.uv(key,np.stack([c.uv[:,0]*.6,.05+c.uv[:,1]*.75],1)); h=join([h,c])
    return h
def scalp(sex='F',off=.0030): # the skull under it, in the colour of the hair
    ps,J=model(S if sex=='F' else MN); s=[p for p in ps if 'Body_00' in p.mat and p.co[:,1].min()>J['Head'][1]-.0]; torelhead(s,J); p=join(s); p.W={'Head':np.ones(len(p.co))}; p.no=nrm(p.co-HC); p.co=p.co+p.no*off; p=clip(p,lambda c: c[:,1]-HY-(.015 if sex=='F' else .050*ss(.02,-.03,c[:,0])+.015))[0]; x,y,w,h=LAY['hair'+sex]; p.uv=np.zeros((len(p.co),2))+np.array([(x+w*.75)/U,(y+h*.93)/U]); p.morph={}; return p
def headW(h,chest=False):
    n=len(h.co); wc=ss(HY-.02,HY-.18,h.co[:,1])*.9 if chest else np.zeros(n); h.W={'Head':1-wc,'UpperChest':wc} if chest else {'Head':np.ones(n)}
def soft(h): s=nrm((h.co-HC)*np.array([1,.18,1])); h.no=nrm(h.no*.14+s*.86); return h
def tail(pts,rad,key='hairF',U_=12,tw=2.2,tip=.15): # a gathered tail along points
    pts=np.array(pts,float); t=np.linspace(0,1,len(pts)); T=np.linspace(0,1,14); C=np.stack([np.interp(T,t,pts[:,i]) for i in range(3)],1); C[1:-1]=(C[:-2]+C[1:-1]*2+C[2:])/4; r=np.interp(T,np.linspace(0,1,len(rad)),rad); D_=nrm(np.gradient(C,axis=0)); R=[];uu=[]
    for i in range(len(T)):
        a=nrm(np.cross(D_[i],[0,0,1.])); b=np.cross(D_[i],a); row=[];ur=[]
        for j in range(U_+1): th=2*np.pi*j/U_; g=1+.12*np.sin(4*th+tw*T[i]*6); row.append(C[i]+(a*np.cos(th)+b*np.sin(th))*r[i]*g); ur.append([.04+.5*(j/U_),.22+.70*T[i]])
        R.append(row); uu.append(ur)
    g=grid(np.array(R),np.array(uu),'Head',''); 
    if ((g.co-np.repeat(C,U_+1,0))*g.no).sum(1).mean()<0: g.tri=g.tri[:,::-1]; g.no=-g.no
    g.uv=at.uv(key,g.uv); g.soft=0; return g
def bunch(c,r,sq,key='hairF'):
    U_,Vn=24,10; R=[]; uu=[]
    for i in range(Vn+1):
        ph=np.pi*i/Vn; row=[]; ur=[]
        for j in range(U_+1): th=2*np.pi*j/U_; g=1+.085*np.sin(3*th+5.5*ph)*np.sin(ph); d=np.array([-np.cos(ph)*sq,np.sin(ph)*np.sin(th),np.sin(ph)*np.cos(th)]); row.append(c+d*r*g); ur.append([.12+.5*(((3*th+5.5*ph)/(2*np.pi))%1)*.35,.30+.35*i/Vn])
        R.append(row); uu.append(ur)
    g=grid(np.array(R),np.array(uu),'Head','')
    if ((g.co-c)*g.no).sum(1).mean()<0: g.tri=g.tri[:,::-1]; g.no=-g.no
    g.uv=at.uv(key,g.uv); return g
def curls(vol,sex='F',seed=1,low=.0): # short curls all over: the cap pushed out and made knobbly
    ps,J=model(SH); torelhead(ps,J); c=wmap([p for p in ps if 'HairBack' in p.mat][0]); c.W={'Head':np.ones(len(c.co))}; 
    import bmesh as bm; me=bpy.data.meshes.new('c'); k=np.round(c.co/1e-5).astype(np.int64); _,ix,inv=np.unique(k,axis=0,return_index=True,return_inverse=True); me.from_pydata(c.co[ix].tolist(),[],inv.ravel()[c.tri].tolist()); b=bm.new(); b.from_mesh(me); bm.ops.subdivide_edges(b,edges=b.edges[:],cuts=2,use_grid_fill=True,smooth=.4); bm.ops.triangulate(b,faces=b.faces[:]); co=np.array([v.co for v in b.verts]); tri=np.array([[v.index for v in f.verts] for f in b.faces]); b.free()
    d=nrm(co-HC); r=np.random.RandomState(seed); no=np.zeros(len(co))
    for _ in range(16): q=r.randn(3); q=q/np.linalg.norm(q)*r.uniform(22,46); no+=np.sin(d@q+r.rand()*6)
    no/=4; up=ss(HY+.0,HY+.09,co[:,1]); fr=ss(.02,.06,co[:,0]); co=co+d*(vol*(.55+.45*up)*(1-.35*fr)+no*vol*.17)[:,None]; g=P(co,vnorm(co,tri),np.stack([.5+np.arctan2(co[:,2],co[:,0]+.03)/7,(co[:,1]-HY)/.26],1),tri,{'Head':np.ones(len(co))},{}); g.uv=at.uv('fur',g.uv); g.no=nrm(g.no*.55+d*.45); return g
def dome(h0,over,key_sw,grow=.012,n=30,peak=False,sw2=None): # a knitted hat or a cap: a shell over the skull from h0 up
    R=[]; a_,b_,c_=.110+grow,.128+grow,.100+grow
    prof=[(0,1.0),(.018,1.01),(.03,1.0),(.05,.97),(.075,.90),(.098,.74),(.115,.50),(.124,.25),(.127,0.01)]
    for y,k in prof: R.append([[HC[0]-.020+np.cos(t)*b_*.98*k,HY+h0+y*(1+over),np.sin(t)*c_*1.02*k] for t in np.linspace(0,2*np.pi,n+1)])
    g=grid(np.array(R),np.zeros((len(prof),n+1,2)),'Head',''); 
    if ((g.co-HC)*g.no).sum(1).mean()<0: g.tri=g.tri[:,::-1]; g.no=-g.no
    y=np.repeat(np.arange(len(prof)),n+1); g.uv=np.where((y<2)[:,None],pc(12,len(g.co)),pc(13,len(g.co))) if not peak else pc(13,len(g.co)); o=[g]
    if peak:
        r=[]
        for t in np.linspace(-1.15,1.15,17): e=np.cos(t/1.15*np.pi/2)**.6; r.append([[HC[0]-.020+np.cos(t)*(b_+.062*q*e),HY+h0+.012-.020*(q*e)**1.5,np.sin(t)*c_*1.02*(1+.12*q*e)] for q in np.linspace(0,1,4)])
        k=grid(np.array(r),np.zeros((17,4,2)),'Head',''); k.uv=pc(12,len(k.co)); o.append(k)
    return o
def under(h,y1): # hair under a hat: what sticks up goes, the rest is pressed flat
    h=clip(h,lambda c: HY+y1-c[:,1])[0]; k=ss(HY+y1-.05,HY+y1,h.co[:,1])[:,None]; d=h.co-HC; r=np.hypot(d[:,0]+.012,d[:,2]); m=.100; f=np.where(r>m,m/r,1)[:,None]; q=d.copy(); q[:,0]=(d[:,0]+.012)*f[:,0]-.012; q[:,2]=d[:,2]*f[:,0]; h.co=HC+d*(1-k)+q*k; return h
def fit(h,vol): # nearer to the skull or further away, never inside it
    ps,J=model(MN); torelhead(ps,J); b=bvh(join([p for p in ps if ('Body_00' in p.mat and p.co[:,1].min()>J['Head'][1]-.0+JF['Head'][1]-J['Head'][1]) or (p.mat.endswith('Face_00_SKIN') and len(p.co)>300)])); d=h.co-HC; r=np.linalg.norm(d,axis=1); u=d/r[:,None]; q=[]
    for k in u: x=b.ray_cast(Vector(HC+k*.3),Vector(-k)); q.append(.3-x[3] if x[0] is not None else .09)
    q=np.array(q); m=ss(HY-.03,HY+.03,h.co[:,1]); n=np.where(m>0,np.maximum(q+.0035+np.maximum(r-q,0)*vol,q+.0035),r); h.co=HC+u*(n*m+r*(1-m))[:,None]; t=h.co[h.tri].mean(1); return h.keep(~((t[:,0]<.02)&(abs(t[:,2])<.062)&(t[:,1]<HY+.028)))
base=set(range(16,22))|set(range(66,82))
def go(n):
    f=dict(long=lambda:[strands(SH,'hairF',{65,66}),scalp()],bob=lambda:[fit(strands(VV,'hairF',set(range(69,89))),1.),scalp()],short=lambda:[strands(SB,'hairF',{59,60,61}),scalp()],wavy=lambda:[strands(VC,'hairF',set(range(59,77))),scalp()],side=lambda:[strands(VT,'hairF',{69,81}),scalp()],
     bun=lambda:[strands(S,'hairF',base),bunch(np.array([-.112,HY+.105,0]),.044,.80),scalp()],low=lambda:[strands(S,'hairF',base),bunch(np.array([-.114,HY+.035,0]),.042,.72),scalp()],
     pony=lambda:[strands(S,'hairF',base),bunch(np.array([-.105,HY+.125,0]),.020,1),tail([(-.100,HY+.125,0),(-.150,HY+.140,0),(-.180,HY+.085,0),(-.180,HY-.02,0),(-.165,HY-.13,.004),(-.150,HY-.19,.006)],[.014,.030,.036,.034,.024,.004]),scalp()],
     twin=lambda:[strands(S,'hairF',base),*[tail([(-.045,HY+.075,s*.088),(-.055,HY+.080,s*.125),(-.055,HY+.03,s*.145),(-.045,HY-.04,s*.140),(-.035,HY-.10,s*.128)],[.012,.026,.032,.026,.004]) for s in(-1,1)],scalp()],
     staff=lambda:[strands(S,'hairF',base),scalp()],
     m1=lambda:[strands(MN,'hairM',{40}),scalp('M')],m2=lambda:[fit(strands(FU,'hairM'),.85),scalp('M')],crop=lambda:[fit(strands(FU,'hairM'),.40),scalp('M')],m3=lambda:[fit(strands(MN,'hairM',{40}),.62),scalp('M')],
     curl=lambda:[curls(.016),scalp()],perm=lambda:[curls(.030,seed=4),scalp()],round=lambda:[curls(.050,seed=7),scalp()],
     thin=lambda:[(lambda h: h.keep(((h.co[h.tri][:,:,0].max(1)<.006+.010*np.sin(h.co[h.tri][:,0,2]*150))|(h.co[h.tri][:,:,1].max(1)<HY+.115))&(h.co[h.tri][:,:,0].max(1)<.045)))(join([fit(strands(FU,'hairM'),.30),scalp('M',.0025)]))],
     beanie=lambda:[under(strands(SB,'hairF',{59,60,61}),.125),*dome(.082,.05,0)],cap=lambda:[under(fit(strands(FU,'hairM'),.6),.12),*dome(.082,.04,0,peak=True)])[n]()
    ps=[]
    for p in f:
        if not (p.uv[:,0]*U>=28).all() or p.uv[:,1].max()*U<17: pass
        headW(p,n in('long','wavy')) if p.W.get('x') is None else 0; p.morph={}; ps.append(p)
    r,K=regions(ps[0].uv[:1]); soft(ps[0]) if n not in('curl','perm','round') else 0
    for p in ps[1:]: soft(p) if len(p.co)<160 else 0
    h=join(ps); q=len(h.tri); T0=2600 if n not in('long','wavy') else 3600; T1=1000; T2=170 if n not in('long','wavy') else 240
    out('h_'+n,h,[min(1,T0/q),min(1,T1/q),min(1,T2/q)])
SB,VV,VC,VT,FU='Sendagaya_Shibu','Vivi','Victoria_Rubin','Vita','Sakurada_Fumiriya'
for n in sys.argv[1:]: go(n)
