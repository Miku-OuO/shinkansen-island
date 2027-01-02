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
def fin(n,ps,r):
    b=join(ps); b.W={'Head':np.ones(len(b.co))}; L=[b]+[decimate(b,k/len(b.tri)) for k in(1100,200)]; pickle.dump(dict(name=n,meta={},lods=[dict(co=q.co,no=q.no,uv=q.uv,tri=q.tri,W=q.W,bl=None,mo=None) for q in L]),open(f'out/p/{n}.pkl','wb')); print(n,[len(q.tri) for q in L])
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
x,y,w,h=LAY['swt']; rb=lambda u,v:((x+.1+u*7.68)/U,(y+6.9-v*.8)/U)
if __name__=='__main__':
    p,(r,K)=whole('h_beanie'); f_=p.co[p.tri].mean(1); p=clean(p.keep((r!=K.index('pal'))&~((f_[:,0]>.062)&(abs(f_[:,2])<.062)))); yb=lambda c:1.520+.016*c
    dome=[(np.cos(t)**.72,.20+.80*np.sin(t)**1.0) for t in np.linspace(0.12,np.pi/2,11)]; pr=[(.985,0.),(1.03,.01),(1.055,.06),(1.06,.16),(1.05,.25),(1.01,.285),(.985,.27)]+[(a*1.0,max(b,.29)) for a,b in dome]; fin('h_beanie',[p,lathe(pr,yb,1.664,rb,back=.012)],[.5,.12])
    p,(r,K)=whole('h_cap'); p=clean(p.keep(r!=K.index('pal'))); yb=lambda c:1.516+.018*c; cst=lambda i:(lambda u,v:tuple(pc(i,1)[0])); dome=[(np.cos(t)**.62,np.sin(t)) for t in np.linspace(0,np.pi/2,12)]; A_=lathe([(.97,-.01)]+[(a*1.0,b) for a,b in dome],yb,1.648,cst(13),back=.0); band=lathe([(1.004,.0),(1.010,.03),(1.010,.13),(1.0,.16)],yb,1.648,cst(12))
    R=[]
    for th in np.linspace(-1.15,1.15,23):
        e=np.cos(th/1.15*np.pi/2)**.55; R.append([[-.018+(.139+.070*q*e)*np.cos(th*.92),1.516+.018*np.cos(th)+.012-.016*q*e-.030*q*e*np.sin(th)**2*1.2-.004,(.117+.022*q*e)*np.sin(th*.92)] for q in np.linspace(0,1,5)])
    b=grid(np.array(R),np.zeros((23,5,2)),'Head',''); b.uv=pc(13,len(b.co)); b2=b.copy(); b2.co=b.co-np.array([0,.0035,0]); b2.uv=pc(12,len(b.co)); 
    if b.no[:,1].mean()<0: b.tri=b.tri[:,::-1]; b.no=-b.no; 
    b2.tri=b.tri[:,::-1]; b2.no=-b.no; bt=lathe([(.07,1.0),(.06,1.035),(.0,1.045)],yb,1.648,cst(12),n=10); fin('h_cap',[p,A_,band,b,b2,bt],[.5,.12])
    for n in('h_crop','h_m2'): p,_=whole(n); fin(n,[clean(p)],[.5,.10])
    p,_=whole('h_bob'); q,_=whole('h_long'); I=isl(q); k=np.zeros(len(q.tri),bool)
    for i in np.unique(I):
        m=I==i; c=q.co[q.tri[m]].reshape(-1,3); lo,hi=c.min(0),c.max(0)
        if lo[1]>1.44 and hi[0]>.07 and abs(c[:,2]).max()<.095 and c[:,0].mean()>.03: k[m]=1
    print('fringe',k.sum()); I=isl(p); d=np.zeros(len(p.tri),bool)
    for i in np.unique(I):
        m=I==i; c=p.co[p.tri[m]].reshape(-1,3); lo,hi=c.min(0),c.max(0); print('  bob',m.sum(),lo.round(3),hi.round(3))
        if lo[1]>1.47 and hi[0]>.07 and c[:,0].mean()>.03: d[m]=1
    f=q.keep(k); f.co=f.co+nrm(f.co-np.array([-.01,1.53,0]))*.004; fin('h_bob',[p.keep(~d),f],[.5,.10])
