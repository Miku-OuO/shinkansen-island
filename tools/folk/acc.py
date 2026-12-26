from wd import *
sys.argv=['x']; import heads
HY=JF['Head'][1]; ps,_=heads.base({'Sendagaya_Shino':1},'F'); skin_=[p for p in ps if p.mat.endswith('Face_00_SKIN') and len(p.co)>300][0]; fb=bvh(skin_); ey=HY+.056
def H(p): p.W={'Head':np.ones(len(p.co))}; p.morph={}; return p
def ribbon(pts,w,col,close=False,n_=6): # a thin round wire along points
    pts=np.array(pts); T=np.gradient(pts,axis=0) if not close else np.roll(pts,-1,0)-np.roll(pts,1,0); T=nrm(T); R=[]
    for c,t in zip(pts,T): a=nrm(np.cross(t,[.3,1,.2])); b=np.cross(t,a); R.append([c+(a*np.cos(q)+b*np.sin(q))*w for q in np.linspace(0,2*np.pi,n_+1)])
    if close: R.append(R[0])
    g=grid(np.array(R),np.zeros((len(R),n_+1,2)),'Head',''); c0=np.repeat(np.array(list(pts)+([pts[0]] if close else [])),n_+1,0)
    if ((g.co-c0)*g.no).sum(1).mean()<0: g.tri=g.tri[:,::-1]; g.no=-g.no
    g.uv=pc(col,len(g.co)); return g
def glasses(col=1,lens=None):
    o=[]
    for s in(-1,1):
        P_=[]
        for t in np.linspace(0,2*np.pi,22,endpoint=False): c,q=np.cos(t),np.sin(t); z=.037+np.sign(c)*abs(c)**.8*.0270; y=ey-.003+np.sign(q)*abs(q)**.85*.0205; P_.append([.107-9.0*max(0,z-.020)**2*1.0,y,s*z])
        o.append(ribbon(P_,.0013,col,True)); z0=.0645; h=[[.107-9*(z0-.02)**2,ey+.004,s*z0],[.080,ey+.006,s*.083],[.035,ey+.006,s*.0935],[-.012,ey+.003,s*.0955],[-.028,ey-.012,s*.092]]; T=np.linspace(0,4,12); h=np.array(h); o.append(ribbon(np.stack([np.interp(T,range(5),h[:,i]) for i in range(3)],1),.0012,col))
        if lens is not None:
            c=np.mean(P_,0); v=np.array([c]+P_); t=[[0,1+i,1+(i+1)%22] for i in range(22)]; g=P(v,np.tile([[1.,0,0]],(23,1)),pc(lens,23),np.array(t),{},{}); o.append(g)
    o.append(ribbon([[.1070,ey+.003,z] for z in np.linspace(-.0105,.0105,5)],.0012,col)); return join([H(p) for p in o])
def mask():
    my=HY+.012; f=skin_.copy(); 
    c=f.co[f.tri].mean(1); 
    # a soft shell over nose, mouth and chin
    R=[]
    for i,v in enumerate(np.linspace(0,1,9)):
        y=HY+.036-.072*v; r=[]
        for u in np.linspace(-1,1,15):
            z=u*(.0560-.012*abs(v-.45)**1.5); h=fb.ray_cast(Vector((.3,y,z)),Vector((-1,0,0))); x=h[0][0] if h[0] is not None else .04; r.append([x+.0055+.0045*np.cos(u*1.5)*np.sin(np.pi*min(1,v*1.1))+.0012*np.sin(v*19),y,z])
        R.append(r)
    R=np.array(R); 
    for k in range(3): R[1:-1,1:-1,0]=(R[1:-1,1:-1,0]*2+R[:-2,1:-1,0]+R[2:,1:-1,0]+R[1:-1,:-2,0]+R[1:-1,2:,0])/6+.0006
    R[-1,:,0]=np.minimum(R[-1,:,0],R[-2,:,0]); g=grid(R,np.zeros((9,15,2)),'Head','')
    if g.no[:,0].mean()<0: g.tri=g.tri[:,::-1]; g.no=-g.no
    g.uv=pc(0,len(g.co)); hc=np.array([.01,HY+.03,0]); g.no=nrm(g.no*.5+nrm(g.co-hc)*.5); o=[g]
    for s in(-1,1):
        for j,yy in((1,.030),(7,-.015)): e=R[j,-1 if s>0 else 0]; o.append(ribbon([e,[.040,HY+yy*.7+.012,s*.078],[.0,HY+.045+(.012 if j==1 else -.010),s*.0945]],.0010,0,n_=4))
    return join([H(p) for p in o])
def phones():
    o=[ribbon([[-.010,HY+.075+np.cos(a)*.140,np.sin(a)*.112] for a in np.linspace(-1.45,1.45,17)],.0058,1)]
    for s in(-1,1):
        pr=[(0.0,.0),(.026,.0),(.031,.006),(.031,.018),(.024,.026),(.001,.028)]; R=[[[-.006+np.cos(t)*r*.9,HY+.062+np.sin(t)*r*1.1,s*(.092+d)] for t in np.linspace(0,2*np.pi,17)] for r,d in pr]; g=grid(np.array(R),np.zeros((6,17,2)),'Head',''); c0=np.array([-.006,HY+.062,s*.100])
        if ((g.co-c0)*g.no).sum(1).mean()<0: g.tri=g.tri[:,::-1]; g.no=-g.no
        g.uv=pc(3,len(g.co)); o.append(g)
    return join([H(p) for p in o])
def toast(): # a slice held between the teeth, hanging down a little
    q=[];
    for t in np.linspace(0,2*np.pi,24,endpoint=False): c,s=np.cos(t),np.sin(t); q.append([np.sign(c)*abs(c)**.45*.036,np.sign(s)*abs(s)**.45*.034+(.006 if s>.5 else 0)])
    q=np.array(q); my=HY+.004; O=np.array([.093,my-.002,0]); dx=nrm(np.array([1,-.38,0])); up=np.array([.38,1,0])/np.hypot(.38,1); pos=lambda p,h,k: O+dx*(.030+p[1]*k)+np.array([0,0,1.])*p[0]*k+up*h
    o=[]
    def fan(h,k,col,sg): v=np.array([pos((0,0),h,1)]+[pos(p,h,k) for p in q]); t=np.array([[0,1+i,1+(i+1)%24] for i in range(24)]); n=np.tile(up*sg,(25,1)); f=np.cross(v[1]-v[0],v[2]-v[0]); t=t if f@(up*sg)>0 else t[:,::-1]; o.append(P(v,n,pc(col,25),t,{},{}))
    fan(.0062,.86,6,1); fan(.0060,1,2,1); fan(-.0062,.86,6,-1); fan(-.0060,1,2,-1); R=[[pos(p,h,1) for p in list(q)+[q[0]]] for h in(-.006,.006)]; g=grid(np.array(R),np.zeros((2,25,2)),'Head',''); 
    if ((g.co-O-dx*.03)*g.no).sum(1).mean()<0: g.tri=g.tri[:,::-1]; g.no=-g.no
    g.uv=pc(2,len(g.co)); o.append(g); return join([H(p) for p in o])
for n,p in(('x_glasses',glasses()),('x_flash',glasses(1,6)),('x_mask',mask()),('x_phones',phones()),('x_toast',toast())): out(n,p,[1,.5])
