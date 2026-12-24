# draws the tree atlas trees.webp: R = how open to the sky (where snow settles first), G = light and shade, B = coverage
import numpy as np, sys
from PIL import Image
rng=np.random.default_rng(11)
def noise3(p,s,seed):
    r=np.random.default_rng(seed); n=32; g=r.random((n,n,n)); q=p/s+100; i=np.floor(q).astype(int); f=q-i; f=f*f*(3-2*f); o=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1): o=o+g[(i[:,0]+a)%n,(i[:,1]+b)%n,(i[:,2]+c)%n]*(f[:,0] if a else 1-f[:,0])*(f[:,1] if b else 1-f[:,1])*(f[:,2] if c else 1-f[:,2])
    return o
def exposure(p,cell=.22,k=.055): # light from above through what hangs over each point
    q=np.floor(p/cell).astype(int); q-=q.min(0); s=q.max(0)+1; v=np.bincount(np.ravel_multi_index(q.T,s),minlength=s.prod()).reshape(s).astype(np.float32)
    c=np.cumsum(v[:,::-1,:],1)[:,::-1,:]-v; b=c.copy(); b[1:]+=c[:-1]*.5; b[:-1]+=c[1:]*.5; b[:,:,1:]+=c[:,:,:-1]*.5; b[:,:,:-1]+=c[:,:,1:]*.5
    return np.exp(-k*b[q[:,0],q[:,1],q[:,2]]/3)
def conifer(H,R,seed,rag=.25,bare=.1,full=1.):
    r=np.random.default_rng(seed); P=[];n=int(300*full*H/20)
    t=np.sort(r.random(n)**.92)*(1-bare)+bare; az=r.random(n)*6.283
    lob=1+rag*np.sin(az*2+r.random()*6+t*9)+rag*.8*(r.random(n)-.5)
    L=R*np.clip(((1-t)**.8*.55+.45*np.sqrt(np.clip(1-t**1.6,0,1))*(1-t)**.35)*lob,.02,None)+.05+.2*(1-t); L*=np.where(t<bare+.12,.45+.55*(t-bare)/.12,1)
    for i in range(n):
        m=int(40+200*L[i]); u=r.random(m)**.75; d=L[i]*u; w=.16+.30*L[i]*u*(1-u*.55)
        lat=np.clip(r.normal(0,1,m),-1.8,1.8)*w; hang=np.clip(np.abs(r.normal(0,1,m)),0,1.9)*(.16+.22*L[i]*u); up=.1+.5*r.random(); y=t[i]*H+up*d-.23*d*d/max(L[i],.6)*(1.5-t[i])*(.6+.8*r.random())-hang
        c,s=np.cos(az[i]),np.sin(az[i]); P.append(np.stack([d*c-lat*s,y,d*s+lat*c],1))
    P=np.concatenate(P); e=exposure(P); nz=noise3(P,1.1,seed); nf=noise3(P,.32,seed+1)
    n5=noise3(P*np.array([1,1.6,1]),.55,seed+3);
    rr=np.hypot(P[:,0],P[:,2])/(R*np.clip(1-P[:,1]/H,.05,1)**.72+.2)
    g=.03+.5*e+.2*np.clip(rr,0,1.1)**2+.6*(nf-.5)+.55*(nz-.5)+.35*(n5-.5)-.08*P[:,0]/R; e2=np.clip(e*1.25,0,1)*np.clip(1.12-.35*rr,0,1); s=np.clip(e2*.72+.8*(nz-.5)+1.0*(n5-.5)+.12,0,1)*(e>.12)
    tr=np.arange(0,H*.9,.01); T=np.stack([r.normal(0,.10,len(tr))*(1-tr/H),tr,r.normal(0,.1,len(tr))*(1-tr/H)],1)
    return np.concatenate([T,P]),np.concatenate([np.full(len(T),.0),s]),np.concatenate([np.full(len(T),.2),np.clip(g,.05,1)]),np.concatenate([np.full(len(T),.05),np.full(len(P),.035)])
def branches(H,seed,spread=.5,stems=1,fine=6):
    r=np.random.default_rng(seed); S=[];tips=[]
    def go(p,d,L,w,k):
        n=5; q=p
        for i in range(n):
            d=d+r.normal(0,.10,3)+np.array([0,.035,0]); d/=np.linalg.norm(d); q2=q+d*L/n; S.append((q,q2,w*(1-.35*i/n),w*(1-.35*(i+1)/n))); q=q2
            if k>0 and i>=1 and r.random()<.55: go(q,turn(d,.6+.5*r.random()),L*(.45+.25*r.random()),w*.45,k-1)
        if k>0:
            for _ in range(2 if r.random()<.75 else 3): go(q,turn(d,.25+spread*r.random()),L*(.66+.18*r.random()),w*.62,k-1)
        else: tips.append(q)
    def turn(d,a):
        v=r.normal(0,1,3); v-=d*v.dot(d); v/=np.linalg.norm(v); o=d*np.cos(a)+v*np.sin(a); return o
    for s in range(stems): go(np.array([r.normal(0,.12*stems),0,r.normal(0,.12*stems)]) if stems>1 else np.zeros(3),turn(np.array([0,1.,0]),(.1 if stems==1 else .5)*r.random()),H*.27,H*.017/(1+.35*(stems-1)),fine)
    top=max(s[1][1] for s in S); k=H/top; return [(a*k,b*k,u*k,v*k) for a,b,u,v in S],np.array(tips)*k
def bare(H,seed,**kw):
    S,tips=branches(H,seed,**kw); r=np.random.default_rng(seed+5); P=[];s=[];g=[];w=[]
    for a,b,u,v in S:
        L=np.linalg.norm(b-a); n=max(3,int(L/.018)); t=np.linspace(0,1,n)[:,None]; rad=np.maximum(u+(v-u)*t[:,0],.013); q=a+(b-a)*t; P.append(q); s.append(np.zeros(n)); g.append(np.full(n,.34+.22*r.random())); w.append(rad)
        hz=np.hypot(b[0]-a[0],b[2]-a[2])/L
        if hz>.42: m=r.random(n)<.93; q2=q[m].copy(); q2[:,1]+=rad[m]*.9+.012; nn=len(q2); P.append(q2); s.append(np.clip(np.full(nn,.25+.75*hz)-.35*r.random()+.1*r.random(nn),0.02,1)); g.append(np.full(nn,.75)); w.append(rad[m]*.75+.008)
    return np.concatenate(P),np.concatenate(s),np.concatenate(g),np.concatenate(w)
def leafy(H,seed,**kw):
    S,tips=branches(H*.93,seed,**kw); A=bare(H*.93,seed,**kw); r=np.random.default_rng(seed+9); c=tips[r.integers(0,len(tips),260)]; m=430
    q=(c[:,None,:]+r.normal(0,1,(len(c),m,3))*np.array([.62,.42,.62])*(H/14)).reshape(-1,3); e=exposure(q,.25,.03); nf=noise3(q,.4,seed); nz=noise3(q,1.5,seed+2)
    P=np.concatenate([A[0],q]); return P,np.concatenate([A[1]*0,np.clip(e*.5+.5*(nz-.5),0,1)*.6]),np.concatenate([A[2]*.5,np.clip(.08+.45*np.clip(e*1.3,0,1)+.5*(nf-.5)+.4*(nz-.5)+.06-.02*q[:,0]/3,.04,1)]),np.concatenate([A[3],np.full(len(q),.05)])
def raster(parts,W,H,mw,mh,ss=2): # parts: list of (P,s,g,w); mw,mh metres across
    W2,H2=W*ss,H*ss; img=np.zeros((H2,W2,3),np.float32); P=np.concatenate([p[0] for p in parts]); s=np.concatenate([p[1] for p in parts]); g=np.concatenate([p[2] for p in parts]); w=np.concatenate([p[3] for p in parts])
    o=np.argsort(P[:,2],kind='stable'); P,s,g,w=P[o],s[o],g[o],w[o]; kx=W2/mw; x=(P[:,0]*kx+W2/2); y=H2-1-P[:,1]*H2/mh; rad=np.clip(w*kx,.5,14); R=np.ceil(rad).astype(int)
    # painter's order kept inside depth slabs so that wide and thin points interleave
    slab=np.linspace(0,len(P),25).astype(int)
    for a,b in zip(slab[:-1],slab[1:]):
        for k in np.unique(R[a:b]):
            m=np.nonzero(R[a:b]==k)[0]+a
            for dx in range(-k,k+1):
                for dy in range(-k,k+1):
                    if dx*dx+dy*dy>k*k*.8 and k>1: continue
                    if k==1 and (dx<0 or dy<0): continue
                    X=(x[m]+dx).astype(int); Y=(y[m]+dy).astype(int); ok=(X>=0)&(X<W2)&(Y>=0)&(Y<H2); n=m[ok]; sh=1-.35*(dx/(k+1)) if k>1 else 1.
                    img[Y[ok],X[ok]]=np.stack([s[n],np.clip(g[n]*sh,0,1),np.ones(len(n))],1)
    c=img.reshape(H,ss,W,ss,3).mean((1,3)); a=c[...,2]; f=a>.02; av=[np.average(c[...,k],weights=a+1e-9)/max(1e-6,np.average(a,weights=a+1e-9)) for k in(0,1)]
    for k in(0,1): c[...,k]=np.where(f,c[...,k]/np.maximum(a,.02),av[k])
    a=np.clip(a*1.0,0,1); c[...,2]=a; c[-1,:,2]*=1; return c
def fit(p,w):
    q=p[0].copy(); q[:,0]-=(q[:,0].min()+q[:,0].max())/2; k=min(1,w/np.ptp(q[:,0])); return q*k,p[1],p[2],p[3]
def move(p,x,z,k=1,dark=1.,lift=0): q=p[0]*k; q=q+np.array([x,lift,z]); return q,p[1],p[2]*dark,p[3]*k
if __name__=='__main__':
    only=len(sys.argv)>1 and sys.argv[1]=='crown'
    A=np.zeros((1024,2048,3),np.float32)
    con=[conifer(21,2.7,3,.18,.10,1.25),conifer(20,3.3,8,.42,.05,1.1),conifer(18,2.9,21,.6,.16,.72)]
    bar=[bare(13,31,spread=.5),bare(12,44,spread=.65),bare(13,57,spread=.42)]
    lea=[leafy(13,31,spread=.5),leafy(12,44,spread=.65)]
    bar2=[bare(13,31,spread=.36,fine=5),bare(13,44,spread=.45,fine=5),bare(14,57,spread=.32,fine=5),bare(12,63,spread=.4,fine=5),bare(14,71,spread=.3,fine=5)]
    for i,p in enumerate(con): A[:512,i*256:i*256+256]=raster([p],256,512,10.8,21.6)
    for i,p in enumerate(bar+lea): A[:512,(i+3)*256:(i+4)*256]=raster([fit(p,9.4)],256,512,10,14)
    print('singles',flush=True)
    r=np.random.default_rng(5)
    def clump(src,n,hw,seed,kr,rows=3,dk=.55,rnd=.22):
        r=np.random.default_rng(seed); o=[]
        for i in range(n):
            row=i%rows; z=-row*3.; edge=(i/(n-1)*2-1); x=edge*(hw-4.2)+r.normal(0,.7); k=(kr[0]+(kr[1]-kr[0])*r.random())*(1-rnd*abs(edge)**3); p=src[r.integers(len(src))]; p=(p[0]*np.array([1 if r.random()<.5 else -1,1,1]),)+p[1:]; q=move(p,np.clip(x,-hw+4,hw-4),z,k,(.96-.16*row)*(1 if rnd else .75+.5*r.random()))
            fade=np.clip(q[0][:,1]/6,0,1); o.append((q[0],q[1]*(.35+.65*fade),q[2]*(dk+(1-dk)*fade),q[3]))
        return o
    for i in(0,1): A[512:768,i*512:(i+1)*512]=raster(clump(con,21,18.4,70+i,(.55,.82)),512,256,34,17.5)
    for i in(0,1): A[512:768,1024+i*512:1024+(i+1)*512]=raster(clump(bar2,17,18.6,80+i,(.72,1.2),3,.85,0.),512,256,34,17.5)
    for i in(0,1): A[768:1024,i*512:(i+1)*512]=raster(clump(lea,11,17,90+i,(.95,1.2),3,.5),512,256,34,17.5)
    for i in range(2): A[768:1024,1024+i*256:1280+i*256]=raster([move(fit(bare(3.4,101+i*7+j*3,spread=.7,stems=3,fine=5),4),(j-1)*1.9,j*.3) for j in range(3)],256,256,8.6,4)
    def q(x,n): return np.round(np.clip(x,0,1)*n)/n
    O=np.stack([q(A[...,0],8),q(A[...,1],12),q(A[...,2],4)],-1); O[A[...,2]<.08]=[.15,.27,0]
    Image.fromarray((O*255+.5).astype(np.uint8)).save('/tmp/w/trees/trees.webp',lossless=True,quality=100,method=6)
    if len(sys.argv)<2:
        T=40.; tile=np.zeros((512,512,3),np.float32)
        def top(src,n,kr,seed):
            r=np.random.default_rng(seed); o=[]
            for i in range(n):
                for j in range(n):
                    p=src[r.integers(len(src))]; x=(i+.5+.7*(r.random()-.5))*T/n; z=(j+.5+.7*(r.random()-.5))*T/n; k=kr[0]+(kr[1]-kr[0])*r.random(); m=p[0]*k; h=m[:,1]; d=.75+.4*r.random()
                    for a in(-T,0,T):
                        for b in(-T,0,T):
                            if -5<x+a<T+5 and -5<z+b<T+5: o.append((np.stack([m[:,0]+x+a-T/2,m[:,2]+z+b,h],1),p[1],np.clip((.08+.75*np.clip(h/(h.max()+1e-6),0,1)**1.4)*(.7+.8*p[2])*d,0,1),p[3]*k))
            return raster(o,512,512,T,T,1)
        c=top(con,11,(.62,.9),1); print('c',flush=True); b=top(lea,5,(.85,1.1),2)
        f=np.stack([c[...,1]*np.where(c[...,2]>.5,1,.25),c[...,0]*c[...,2],b[...,1]*np.where(b[...,2]>.5,1,.2)],-1); Image.fromarray((np.clip(f,0,1)*255).astype(np.uint8)).save('/tmp/w/trees/crown.png'); Image.fromarray((np.clip(f,0,1)*255).astype(np.uint8)).save('/tmp/w/trees/crown.webp',quality=82,method=6)
    # preview: with snow at two loads
    def look(load,bark):
        R,G,B=A[...,0],A[...,1],A[...,2]; sk=np.clip((R-(1-load))/.3,0,1)[...,None]; leaf=np.array([.036,.05,.037]); wood=np.array([.105,.092,.083]); M=np.zeros((1024,2048,3)); M[:]=wood; M[:512,:768]=leaf; M[:512,1536:]=[.05,.1,.03]; M[512:768,:1024]=leaf; M[768:,:1024]=[.05,.1,.03]
        c=M*(.3+1.7*G[...,None]); c=c*(1-sk)+np.array([.86,.89,.94])*(.35+.65*np.clip(G[...,None]+.25,0,1))*sk; a=(B>.5)[...,None]; bg=np.array([.72,.74,.77]); o=np.where(a,c*1.25,bg); return (np.clip(o,0,1)**(1/2.2)*255).astype(np.uint8)
    Image.fromarray(np.concatenate([look(.35,0),look(.75,0)],0)).save('/tmp/w/trees/look.png')
