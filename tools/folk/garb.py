# tailored clothes: the loose sweater shape drawn to a cut (jacket, blazer, long coat), laid out flat front, back, sleeve, and drawn by hand below
from wd import *
from PIL import ImageDraw, ImageFilter
LAY.update(suit=(6,23,9,9),coat=(15,25,9,7),swt=(24,25,8,7),rib=(10.1,17.1,5.7,1.8)); CH['suit']=3; CH['coat']=3; CH['swt']=3
SC=.12 # metres to a unit of the picture
def getp(n,ks,f=None):
    d=pickle.load(open(f'out/p0/{n}.pkl','rb')); l=d['lods'][0]; r,K=regions(l['uv'][l['tri']].mean(1)); c=l['co'][l['tri']].mean(1); m=np.isin(r,[K.index(k) for k in ks]); m=m&f(c) if f else m; p=P(l['co'],l['no'],l['uv'],l['tri'],{k:v for k,v in l['W'].items()},{},''); return p.keep(m)
def weld(p): _,ix,inv=np.unique(np.round(p.co/2e-5).astype(np.int64),axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); t=inv[p.tri]; ok=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2]); return P(p.co[ix],p.no[ix],p.uv[ix],t[ok],{k:v[ix] for k,v in p.W.items()},{},p.mat)
def nbr(p): E=np.concatenate([p.tri[:,[0,1]],p.tri[:,[1,2]],p.tri[:,[2,0]]]); return np.unique(np.concatenate([E,E[:,::-1]]),axis=0)
def smooth(p,n,k=.5,keep=None):
    E=nbr(p); cnt=np.bincount(E[:,0],minlength=len(p.co))[:,None]
    for _ in range(n):
        s=np.zeros_like(p.co); np.add.at(s,E[:,0],p.co[E[:,1]]); q=p.co+(s/np.maximum(cnt,1)-p.co)*k; p.co=q if keep is None else np.where(keep[:,None],p.co,q)
    return p
def tailored(sex='m',hem=.80,wai=.0,hemr=.0,sl=1.0):
    t=weld(getp('o_knit',['hood'])); isl=np.arange(len(t.co)) # biggest piece only: no pocket flaps, no strings
    while 1:
        m=isl[t.tri].min(1); n=isl.copy(); [np.minimum.at(n,t.tri[:,k],m) for k in range(3)]
        if (n==isl).all(): break
        isl=n
    b=np.bincount(isl).argmax(); t=t.keep((isl==b)[t.tri].all(1)); low=t.co[:,1]<.815; y0_=t.co[:,1].copy(); [ (smooth(t,1,.5),smooth(t,1,-.52)) for _ in range(14) ]; t.co[:,1]=np.where(low,.798,t.co[:,1])
    body=join([getp('o_suitm',['bot']),getp('o_suitm',['skinF'])]); y=t.co[:,1].copy(); az=abs(t.co[:,2]); sg=np.sign(t.co[:,2])
    # the body of the jacket: an oval for each height
    Y=[.78,.86,.94,1.02,1.10,1.18,1.26,1.32]; 
    if sex=='m': A_=[.158,.152,.143,.137,.143,.152,.160,.165]; B_=[.108,.104,.099,.096,.103,.108,.102,.088]; X_=[.004,.004,.006,.010,.014,.014,.006,-.006]
    else: A_=[.160,.152,.138,.123,.126,.138,.148,.155]; B_=[.110,.106,.098,.090,.100,.112,.102,.086]; X_=[.004,.004,.006,.012,.020,.022,.008,-.006]
    y2=np.interp(y,[y.min(),1.0,1.361],[hem,1.0,1.361]); a=np.interp(y2,Y,A_); b=np.interp(y2,Y,B_); x0=np.interp(y2,Y,X_); w=ss(1.33,1.24,y2)*ss(.175,.135,az-ss(1.12,1.0,y2)*.05); w=np.where(y2<1.14,1,w)
    arm=sum(v for k,v in t.W.items() if k[1:] in('UpperArm','LowerArm','Hand')); w=w*(1-ss(.35,.75,arm)); th=np.arctan2(t.co[:,2]/a,(t.co[:,0]-x0)/b); e=2.35; c_,s_=np.cos(th),np.sin(th); r=(abs(c_)**e+abs(s_)**e)**(-1/e); tx=x0+b*c_*r; tz=a*s_*r
    t.co[:,0]=t.co[:,0]*(1-w)+tx*w; t.co[:,2]=t.co[:,2]*(1-w)+tz*w; t.co[:,1]=y2
    # sleeves: straight tubes that narrow to the wrist
    z=abs(t.co[:,2]); cy=np.interp(z,[.11,.328,.541],[1.292,1.297,1.297]); cx_=np.interp(z,[.11,.328,.541],[-.004,-.004,.012]); rr=np.interp(z,[.15,.20,.33,.47,.56],[.062,.055,.047,.041,.037])*sl; d=np.stack([t.co[:,0]-cx_,t.co[:,1]-cy],1); l=np.linalg.norm(d,axis=1); wa=ss(.150,.205,z)*ss(.3,.6,arm); k=1+(rr/np.maximum(l,1e-5)-1)*wa; t.co[:,0]=cx_+d[:,0]*k; t.co[:,1]=cy+d[:,1]*k
    d=np.hypot(t.co[:,0]+.015,t.co[:,2]); m=(t.co[:,1]>1.27)&(d<.17); f=ss(.155,.085,d)*m; d2=np.interp(d,[.07,.10,.17],[.057,.064,.17]); k=np.where(m,d2/np.maximum(d,1e-5),1); t.co[:,0]=-.015+(t.co[:,0]+.015)*k; t.co[:,2]*=k; ty=1.358-.30*(t.co[:,0]+.015); t.co[:,1]+=(ty-t.co[:,1])*f
    smooth(t,3,.4,keep=(t.co[:,1]<hem+.02)|(z>.54)); t.co[:,1]=np.where(low,hem,t.co[:,1]); z=abs(t.co[:,2]); E=np.sort(np.concatenate([t.tri[:,[0,1]],t.tri[:,[1,2]],t.tri[:,[2,0]]]),1); u_,n_=np.unique(E,axis=0,return_counts=True); rim=np.zeros(len(t.co),bool); rim[u_[n_==1].ravel()]=1; rim&=z>.40 # a clean round cuff
    k=np.where(rim,1,ss(.50,.545,z)*(z>.45)); c0=np.array([.012,1.297]); d=t.co[:,:2]-c0; l=np.maximum(np.linalg.norm(d,axis=1),1e-5); r_=.0395*(sl if sl>1 else 1); t.co[:,:2]=c0+d*(1+(r_/l-1)*k)[:,None]; t.co[:,2]=np.where(rim,np.sign(t.co[:,2])*.552,np.sign(t.co[:,2])*np.minimum(z,np.where(z>.45,.548,z))); print('rim',rim.sum(),z[rim].min(),z[rim].max())
    t.no=vnorm(t.co,t.tri); thigh(t); return t
def thigh(t,y0=.94,y1=.74,mx=.62): # the lower cloth goes with the legs, evenly from side to side
    y,z=t.co[:,1],t.co[:,2]; arm=sum(v for k,v in t.W.items() if k[1:] in('UpperArm','LowerArm','Hand')); f=ss(y0,y1,y)*mx*(1-ss(.2,.6,arm)); r=ss(-.15,.15,z)
    for k in t.W: t.W[k]=t.W[k]*(1-f)
    for k,w in(('LUpperLeg',f*(1-r)),('RUpperLeg',f*r)): t.W[k]=t.W.get(k,0)+w
def ring(t,prof,cell,a0=0.,front=.30,uv0=(4.6,.55),ribs=0): # a collar round the neck: prof = (radius, height), a0 = half the opening in front
    n=41; A=np.linspace(a0,2*np.pi-a0,n); R=np.array([[[-.015+r*np.cos(a)*.98,y-front*(r*np.cos(a)),r*np.sin(a)] for r,y in prof] for a in A]); x,y,w,h=LAY[cell]; U0=np.zeros(R.shape[:2]+(2,)); U0[...,0]=(x+uv0[0]+(np.arange(n)[:,None]*ribs))/U; U0[...,1]=(y+uv0[1]+np.arange(len(prof))[None]*.06*(ribs>0))/U
    g=grid(R,U0,'Neck',''); c=g.co-np.array([-.015,0,0]); 
    q=g.co[g.tri]; fn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); 
    if (fn*np.concatenate([c[g.tri].mean(1)[:,[0]],0*c[g.tri].mean(1)[:,[1]],c[g.tri].mean(1)[:,[2]]],1)).sum()<0: g.tri=g.tri[:,::-1]
    g.no=vnorm(g.co,g.tri); f=ss(1.35,1.40,g.co[:,1])*.6; g.W={'UpperChest':1-f,'Neck':f}; return g
SH=['pal','shoeF','shoeS','shoeM']
def shoes(n): return flatshoes(getp(n,SH,lambda c:c[:,1]<.2))
def rollneck(t,r=.0500,top=1.398,cell='rib',n=4): # a ribbed collar that stands at the neck, with a rounded edge
    R=[(r+.0085,1.325),(r+.003,1.345),(r+.001,(1.345+top)/2),(r+.0012,top-.004),(r-.0006,top),(r-.0035,top-.003),(r-.0045,top-.025)]
    return ring(t,R,cell,0,uv0=(.15,.12),ribs=.13)
def crew(t,cell,uv0,ribs): return ring(t,[(.0595,1.338),(.0580,1.352),(.0550,1.358),(.0520,1.355),(.0510,1.335)],cell,0,uv0=uv0,ribs=ribs)
def neckin(p): # a wide neckline drawn in to the neck
    c=p.co; d=np.hypot(c[:,0]+.015,c[:,2]); m=(c[:,1]>1.27)&(d<.17); f=ss(.155,.085,d)*m; d2=np.interp(d,[.07,.10,.17],[.052,.058,.17]); k=np.where(m,d2/np.maximum(d,1e-5),1); c[:,0]=-.015+(c[:,0]+.015)*k; c[:,2]*=k; ty=1.354-.30*(c[:,0]+.015); c[:,1]+=(ty-c[:,1])*f; p.no=vnorm(c,p.tri); return p
def flatshoes(p): # thinner sole, lower toe
    y=p.co[:,1]; p.co[:,1]=np.interp(y,[0,.032,.091,.2],[0,.013,.082,.2]) if y.max()<.13 else np.interp(y,[0,.032,.070,.2],[0,.013,.070,.2]); p.co[:,2]=np.sign(p.co[:,2])*(.047+(abs(p.co[:,2])-.047)*.90); p.no=vnorm(p.co,p.tri); return p
def lapskirt(t,hem,y0): # the same coat on somebody who sits: bound to the thighs, so x is up, -y is towards the knees. The fronts lie on the lap, the sides hang down to the seat, every corner is round
    N=84; n=14; R=[]; q=t.co[(t.co[:,1]<y0+.025)&(abs(t.co[:,2])<.25)]; an=np.arctan2(q[:,2],q[:,0])
    for a in np.linspace(-np.pi,np.pi,N+1):
        b=(a+np.pi)%(2*np.pi)-np.pi; d=abs((an-b+np.pi)%(2*np.pi)-np.pi); k=np.argsort(d)[:5]; r0=np.hypot(q[k,0],q[k,2]).max()*1.006; c0=np.array([np.cos(b)*r0,np.sin(b)*r0]); ca,sa=np.cos(b),np.sin(b); S=lambda v,e:np.sign(v)*abs(v)**e
        x=.004+(.090 if ca>0 else .082)*S(ca,.55); z=.168*S(sa,.60); top=ss(.0,.6,ca); x+=top*(.006*np.exp(-((abs(z)-.085)/.05)**2)-.014*np.exp(-(z/.034)**2)); dn=ss(.03,-.085,x)*ss(.10,.16,abs(z)) # how far down the side
        hm=hem+.040*np.exp(-(z/.022)**2)*top+.20*(1-np.sqrt(max(0.,1-min(1.,max(0.,(.085-x)/.170))**2)))+.006*np.cos(z*55)*top; row=[]
        for f in np.linspace(0,1,n):
            g=ss(0,.45,f); y=y0+.022+(hm-y0-.022)*f; zz=z*(1+.020*dn*f+.022*f*top*(abs(z)>.1))+np.sign(z)*dn*.0055*np.cos(2*np.pi*y/.085+1.)*ss(.15,.5,f); xx=x+top*.0035*np.cos(z*75+y*18)*f
            row.append([c0[0]*(1-g)+xx*g,y,c0[1]*(1-g)+zz*g])
        e=row[-1]; row+=[[e[0]*.975,e[1]-.0015,e[2]*.985],[e[0]*.93,e[1]+.014,e[2]*.965]]; R.append(row)
    g=grid(np.array(R),np.zeros((N+1,n+2,2)),'Hips',''); q=g.co[g.tri]; f=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
    if (f*q.mean(1))[:,[0,2]].sum()<0: g.tri=g.tri[:,::-1]
    g.no=vnorm(g.co,g.tri); return g
def skirt_(t,hem,y0,flare): # carry the coat on below: rows of points down from its lower rim, falling in soft folds, the hem turned in
    q=t.co[(t.co[:,1]<y0+.025)&(abs(t.co[:,2])<.25)]; an=np.arctan2(q[:,2],q[:,0]); L=[]; N=72
    for a in np.linspace(-np.pi,np.pi,N+1)[:-1]: d=abs((an-a+np.pi)%(2*np.pi)-np.pi); k=np.argsort(d)[:5]; rr_=np.hypot(q[k,0],q[k,2]).max(); L.append([np.cos(a)*rr_*1.006,y0+.022,np.sin(a)*rr_*1.006])
    L=np.array(L); n=12; R=[]
    for i,c in enumerate(np.concatenate([L,L[:1]])):
        a=np.arctan2(c[2],c[0]); w=.030*np.cos(6*a+.5)+.016*np.cos(11*a+1.); row=[]
        for f in np.linspace(0,1,n): k=1+flare*f+w*f**1.3; hm=hem+.085*ss(.06,.50,(1-np.cos(a))/2); row.append([c[0]*k,c[1]+(hm-c[1])*f+.006*f*np.cos(6*a+.5),c[2]*(1+flare*.30*f+.7*w*f**1.3)])
        row=[[x_ if x_>0 else x_*(1-f_)+max(x_,-.120*abs(np.cos(a))**.5)*f_,y_,z_] for (x_,y_,z_),f_ in zip(row,np.linspace(0,1,n)**.8)]; e=row[-1]; row+=[[e[0]*.985,e[1]-.0015,e[2]*.985],[e[0]*.965,e[1]+.014,e[2]*.965]]; R.append(row)
    g=grid(np.array(R),np.zeros((N+1,n+2,2)),'Hips',''); q=g.co[g.tri]; f=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
    if (f*q.mean(1))[:,[0,2]].sum()<0: g.tri=g.tri[:,::-1]
    g.no=vnorm(g.co,g.tri); return g
def flatuv(p,cell,rows): # front | back | sleeve
    c=p.co[p.tri].mean(1); n=nrm(np.cross(p.co[p.tri[:,1]]-p.co[p.tri[:,0]],p.co[p.tri[:,2]]-p.co[p.tri[:,0]])); arm=sum(v for k,v in p.W.items() if k[1:] in('UpperArm','LowerArm','Hand')); sl=(arm[p.tri].mean(1)>.5)&(abs(c[:,2])>.125); X=np.interp(c[:,1],[.5,.94,1.1,1.26],[.002,.006,.014,.006]); fr=(c[:,0]>X)&~sl; out=[]; x,y,w,h=LAY[cell]
    for m,kind in((fr,0),(~fr&~sl,1),(sl&(c[:,2]>0),2),(sl&(c[:,2]<=0),3)):
        if not m.any(): continue
        q=p.keep(m); z=q.co[:,2]
        if kind<2: u=(z*(1 if kind==0 else -1)+.17)/SC+(0 if kind==0 else 2.9); v=(rows[1]-q.co[:,1])/SC
        else: a=np.arctan2(q.co[:,0]-np.interp(abs(z),[.11,.328,.541],[-.004,-.004,.012]),q.co[:,1]-1.296); cc=q.co[q.tri]; SW=2.3 if w>=9 else 1.5; u=5.85+(a/np.pi*.5+.5)*SW; v=(abs(z)-.10)/SC
        if kind>=2: # cut where the angle jumps
            tu=u[q.tri]; bad=(tu.max(1)-tu.min(1))>SW*.52; n0=len(q.co); t2=q.tri[bad]; ext=t2.ravel(); uu=u[ext].reshape(-1,3); uu=np.where(uu<5.85+SW/2,uu+SW,uu).ravel(); q=P(np.concatenate([q.co,q.co[ext]]),np.concatenate([q.no,q.no[ext]]),np.concatenate([q.uv,q.uv[ext]]),q.tri.copy(),{k:np.concatenate([v_,v_[ext]]) for k,v_ in q.W.items()},{},''); q.tri[bad]=n0+np.arange(len(ext)).reshape(-1,3); u=np.concatenate([u,np.minimum(uu,w-.05)]); v=np.concatenate([v,v[ext]])
        q.uv=np.stack([(x+np.clip(u,.02,w-.02))/U,(y+np.clip(v,.02,h-.02))/U],1); out.append(q)
    return join(out)
def poly(p,pts): # the part of a front inside a convex outline (z, y), counter-clockwise
    q=p
    for i in range(len(pts)):
        a,b=np.array(pts[i]),np.array(pts[(i+1)%len(pts)]); d=b-a; q=clip(q,lambda c: d[0]*(c[:,1]-a[1])-d[1]*(c[:,2]-a[0]))[0]
        if q is None: return None
    return q
def mirror_pts(pts): return [(-z,y) for z,y in pts][::-1]
KN=LAY['knit']; WS=LAY['shirt'] # a strip with drawn edges for lapels (dyed) and one for shirt collars (white)
def strip(u,v,white=False): # u 0..1 from the fold to the outer edge, v 0..1 along
    return np.stack([(WS[0]+2.05+np.clip(u,0,1)*.90)/U,(WS[1]+.04+np.clip(v,0,1)*2.92)/U],-1) if white else np.stack([(KN[0]+.05+np.clip(u,0,1)*.90)/U,(KN[1]+.04+np.clip(v,0,1)*3.92)/U],-1)
def outward(g,c): # the faces look away from the line through c
    q=g.co[g.tri]; f=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); d=q.mean(1)-np.array(c); 
    if (f*d).sum()<0: g.tri=g.tri[:,::-1]
    g.no=vnorm(g.co,g.tri); return g
def caster(p):
    B=bvh(p)
    def f(z,y,off=0.):
        h=B.ray_cast(Vector((.6,y,z)),Vector((-1,0,0)))
        if h[0] is None: q=B.find_nearest(Vector((.05,y,z))); return np.array(q[0])+[off,0,0]
        n=np.array(h[1]); n=n if n[0]>0 else -n; return np.array(h[0])+n*off
    return f
def lapels(t,vb,half,peak,cell_v=(0,.48),wide=0.): # two turned-back fronts, drawn from the opening's edge to their own outline, and a collar that runs on round the neck
    S=caster(t); V=lambda y: half*np.clip((y-vb)/(1.33-vb),0,2); zp,yp=peak; yt=1.334; L=[]; n=24; m=6; off=[.0015,.0060,.0085,.0085,.0070,.0045]
    G0=(V(yt),yt); G1=(G0[0]+(zp-G0[0])*.66,G0[1]+(yp-G0[1])*.66)
    for s in(-1,1):
        R=[];Uv=[]
        for i in range(n):
            f=i/(n-1); yi=vb-.003+(yt-vb+.003)*f; yo=vb-.003+(yp-vb+.003)*f; zi=V(yi); zo=.003+(zp-.003)*f**.80; row=[]; ur=[]
            for j in range(m): q=j/(m-1); row.append(S(s*(zi+(zo-zi)*q),yi+(yo-yi)*q,off[j]*(min(1,f*6)*.8+.2)+(.0012 if s>0 else 0))); ur.append(strip(q,cell_v[0]+f*(cell_v[1]-cell_v[0])))
            R.append(row); Uv.append(ur)
        L.append(outward(grid(np.array(R),np.array(Uv),'UpperChest',''),(-.02,1.2,0)))
    prof=[(.0580,1.332),(.0575,1.358),(.0585,1.3695),(.0625,1.3710),(.0700,1.358),(.0780,1.333)]; C=[0,0,.04,.34,.68,1.]; U_=[0,.1,.25,.45,.7,1]; n=45; a0=.86; A=np.linspace(a0,2*np.pi-a0,n); R=[];Uv=[]
    for i,a in enumerate(A):
        d=min(a,2*np.pi-a); s=1 if a<np.pi else -1; w=1-ss(a0,a0+.62,d); row=[]; ur=[]
        for j,(r,y) in enumerate(prof):
            r+=wide; p=np.array([-.015+r*np.cos(a)*.98,y-.20*r*np.cos(a),r*np.sin(a)]); z_,y_=G0[0]+(G1[0]-G0[0])*C[j],G0[1]+(G1[1]-G0[1])*C[j]; e=S(s*z_,y_,[.004,.009,.0125,.0125,.011,.0085][j]); row.append(p*(1-w)+e*w); ur.append(strip(U_[j],.52+.46*i/(n-1)))
        R.append(row); Uv.append(ur)
    L.append(outward(grid(np.array(R),np.array(Uv),'UpperChest',''),(-.015,1.33,0))); return L
def shirtcollar(under,white=True): # a turned-down collar with two points, standing close to the neck
    S=caster(under); prof=[(.0500,1.345),(.0486,1.376),(.0490,1.3850),(.0508,1.3858),(.0532,1.374),(.0548,1.354)]; C=[0,0,.05,.22,.60,1.]; U_=[0,.1,.25,.4,.7,1]; n=49; a0=.10; R=[];Uv=[]
    for i,a in enumerate(np.linspace(a0,2*np.pi-a0,n)):
        d=min(a,2*np.pi-a); s=1 if a<np.pi else -1; w=1-ss(a0,a0+1.0,d); row=[]; ur=[]
        for j,(r,y) in enumerate(prof):
            b=d+C[j]*.52*w; r+=C[j]*w*.011; p=np.array([-.015+r*np.cos(b)*.98,y-.30*r*np.cos(b)-.012*C[j]*w-.005*w,s*r*np.sin(b)])
            if C[j]>.2: p[0]=max(p[0],S(p[2],p[1])[0]+.0035*C[j]+.002)
            row.append(p); ur.append(strip(U_[j],i/(n-1),True))
        R.append(row); Uv.append(ur)
    return outward(grid(np.array(R),np.array(Uv),'Neck',''),(-.015,1.35,0))
def slimtop(p): k=1-.10*ss(.52,.64,p.co[:,1]); z=p.co[:,2]; m=np.sign(z)*.075; p.co[:,0]*=k; p.co[:,2]=m+(z-m)*k; return p
def cuffs(z0=.530,z1=.5615,r=.0345): # the shirt's cuff, a finger's width longer than the sleeve
    L=[]
    for s in(-1,1):
        R=[[ [.012+rr*np.cos(a),1.297+rr*np.sin(a),s*z] for rr,z in((r-.0065,z0),(r-.0040,z0+.012),(r,z0+.024),(r,z1-.002),(r-.0008,z1),(r-.0028,z1),(r-.0035,z1-.012))] for a in np.linspace(0,2*np.pi,25)]; g=grid(np.array(R),np.zeros((25,7,2)),'Hips',''); g.uv=pc(0,len(g.co)); q=g.co[g.tri]; f=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); d=q.mean(1)-[.012,1.297,0]; d[:,2]=0
        if (f*d)[:96].sum()<0: g.tri=g.tri[:,::-1]
        g.no=vnorm(g.co,g.tri); L.append(nearW(g,getp('o_suitm',['skinF'],lambda c:(abs(c[:,2])>.50)&(abs(c[:,2])<.60))))
    return L
def shirtneck(): # the shirt's own collar, from the blouse under the vest
    p=getp('o_vestm',['vest']); p=clip(p,lambda c:c[:,1]-np.where(abs(c[:,2])<.03,1.308,1.290))[0]; p.co[:,2]*=.95; return p
def jacket(sex,hem,vb,half,peak,cell='suit',long=None,sl=1.,under=None,sit=False):
    t=tailored(sex,hem,sl=sl); g=None; rim=ss(1.325,1.350,t.co[:,1])*(np.hypot(t.co[:,0]+.015,t.co[:,2])<.10)*(under is not None); t.co[:,0]=-.015+(t.co[:,0]+.015)*(1+.12*rim); t.co[:,2]*=1+.12*rim
    if long: g=lapskirt(t,long,hem) if sit else skirt_(t,long,hem,.16)
    fr=lambda c:(c[:,0]>.0)&(abs(c[:,2])<.135); V=lambda c: half*np.clip((c[:,1]-vb)/(1.33-vb),0,2) # the opening
    a=clip(t,lambda c: np.where(fr(c)&(c[:,1]>vb),abs(c[:,2])-V(c),1))[0]; ins=clip(t,lambda c: np.where(fr(c)&(c[:,1]>vb-.05),V(c)+.030-abs(c[:,2]),-1))[0] # what is worn under it reaches well under the edges
    body_=join([a]+([g] if g else [])); body_.no=vnorm(body_.co,body_.tri)
    if g: # one cloth: the light runs on over the seam
        from mathutils.kdtree import KDTree
        m=(abs(body_.co[:,1]-hem)<.045)&(abs(body_.co[:,2])<.25); I=np.nonzero(m)[0]; kd=KDTree(len(I)); [kd.insert(Vector(body_.co[i]),j) for j,i in enumerate(I)]; kd.balance(); N0=body_.no.copy()
        for i in I: q=[I[j] for _,j,_ in kd.find_n(Vector(body_.co[i]),14)]; body_.no[i]=nrm(N0[q].mean(0)[None])[0]
    body_=lowW(body_) if long else body_; L=[flatuv(body_,cell,(0,1.385))]+[nearW(q,t) for q in lapels(join([t,under]) if under is not None else t,vb,half,peak,wide=.0065*(under is not None))]
    ins.co=ins.co-ins.no*.0065; c=ins.co; x,y,w,h=LAY['front']; ins.uv=np.stack([(x+np.clip((c[:,2]+.09)/.18,.01,.99)*w)/U,(y+np.clip((1.40-c[:,1])/.34,.01,.99)*h)/U],1); return L,ins
def lowW(p,y0=1.0,y1=.76,mx=.96): # from the waist down the cloth of a long coat rides on the thighs
    y,z=p.co[:,1],p.co[:,2]; arm=sum(v for k,v in p.W.items() if k[1:] in('UpperArm','LowerArm','Hand')); f=ss(y0,y1,y)*mx*(1-ss(.2,.6,arm)); r=ss(-.10,.10,z); L={k:p.W.get(k,np.zeros(len(y))) for k in('LUpperLeg','RUpperLeg','LLowerLeg','RLowerLeg')}; rest=1-sum(L.values()); m=(y<1.0)&(arm<.5); tot=np.maximum(sum(v for k,v in p.W.items() if k not in L),1e-6)
    for k in list(p.W): p.W[k]=np.where(m,0 if k in L else p.W[k]/tot*(1-f),p.W[k])
    hip=np.where(m&(tot<1e-3),1-f,0); p.W['Hips']=p.W.get('Hips',np.zeros(len(y)))+hip; e=np.where(m,ss(.99,.90,y),0)
    for k in list(p.W):
        if k not in L and k!='Hips': p.W['Hips']=p.W['Hips']+p.W[k]*e; p.W[k]=p.W[k]*(1-e)
    for k,w in(('LUpperLeg',f*(1-r)),('RUpperLeg',f*r)): p.W[k]=np.where(m,w,p.W.get(k,0))
    return p
LAYV=(29.2,18.3+1.0,2.7,5.0) # the shirt in the opening: white shirt with a tie (29.2..31.9, 19.3..24.3)
LAY['front']=(29.2,19.3,2.7,5.0)
def settleW(p,hand=None): # the neckline belongs to the chest; the end of a sleeve goes with the wrist inside it
    c=p.co; d=np.hypot(c[:,0]+.015,c[:,2]); f=ss(.105,.070,d)*ss(1.28,1.31,c[:,1])
    for k in p.W: p.W[k]=p.W[k]*(1-f)
    p.W['UpperChest']=p.W.get('UpperChest',0)+f; z=abs(c[:,2]); m=z>.505
    if hand is not None and m.any():
        q=P(c[m],p.no[m],p.uv[m],np.zeros((0,3),int),{},{},''); nearW(q,hand); b=ss(.505,.535,z[m])
        for k in set(p.W)|set(q.W): v=p.W.get(k,np.zeros(len(c))).copy(); v[m]=v[m]*(1-b)+q.W.get(k,0)*b; p.W[k]=v
    return p
def finish_o(name,ps,r=(.33,.055)):
    B=join(ps); L=[B]+[decimate(B,k) for k in r]; pickle.dump(dict(name=name,meta={},lods=[dict(co=q.co,no=q.no,uv=q.uv,tri=q.tri,W=q.W,bl=None,mo=None) for q in L]),open(f'out/p/{name}.pkl','wb')); print(name,[(len(q.co),len(q.tri)) for q in L],flush=True)
def tuck(ps): # the shirt sleeves under a knitted vest: narrower where they leave the armhole, and there they move with the vest
    B=join(ps); r,K=regions(B.uv[B.tri].mean(1)); cc=B.co[B.tri].mean(1); sl=(r==K.index('pal'))&(abs(cc[:,2])>.09)&(cc[:,1]>1.05); B=join([B.keep(~sl),clip(B.keep(sl),lambda c:abs(c[:,2])-.114)[0]]); ps[:]=[B]; r,K=regions(B.uv[B.tri].mean(1)); v=weld(B.keep(r==K.index('sailor'))); pa=np.unique(B.tri[r==K.index('pal')]); ic=pa[(abs(B.co[pa,2])>.09)&(B.co[pa,1]>1.05)]; z=abs(B.co[ic,2]); k=.835+.165*ss(.140,.176,z); ax=np.array([-.006,1.292]); B.co[ic,:2]=ax+(B.co[ic,:2]-ax)*k[:,None]
    nw=P(B.co[ic],B.no[ic],B.uv[ic],np.zeros((0,3),int),{},{},''); nearW(nw,v); f=ss(.176,.146,z)
    for k_ in set(B.W)|set(nw.W): w=B.W.get(k_,np.zeros(len(B.co))).copy(); w[ic]=w[ic]*(1-f)+nw.W.get(k_,np.zeros(len(ic)))*f; B.W[k_]=w
    E=np.sort(np.concatenate([v.tri[:,[0,1]],v.tri[:,[1,2]],v.tri[:,[2,0]]]),1); u_,n_=np.unique(E,axis=0,return_counts=True); rim=u_[n_==1]; rim=rim[abs(v.co[rim].mean(1)[:,2])>.095]; rim=rim[v.co[rim].mean(1)[:,1]>1.08]; A={}
    for i,j in rim: A.setdefault(i,[]).append(j); A.setdefault(j,[]).append(i)
    for sg in(-1,1): # a ribbed band round each armhole
        K_=[i for i in A if v.co[i,2]*sg>0]; i0=max(K_,key=lambda i:v.co[i,1]); path=[i0]; seen={i0}
        while 1:
            nx=[j for j in A[path[-1]] if j not in seen]
            if not nx: break
            path.append(nx[0]); seen.add(nx[0])
        C=v.co[path]; N_=v.no[path]; n=40; L_=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(np.concatenate([C,C[:1]]),axis=0),axis=1))]); t=np.linspace(0,L_[-1],n+1); c=np.stack([np.interp(t,L_,np.concatenate([C[:,i],C[:1,i]])) for i in range(3)],1); no=nrm(np.stack([np.interp(t,L_,np.concatenate([N_[:,i],N_[:1,i]])) for i in range(3)],1))
        rnd=lambda q,m:np.real(np.fft.ifft(np.fft.fft(q,axis=0)*(np.minimum(np.arange(len(q)),len(q)-np.arange(len(q)))<=m)[:,None],axis=0)); an_=np.arctan2(C[:,0]-C[:,0].mean(),C[:,1]-C[:,1].mean()); o_=np.argsort(an_); P3=np.concatenate([an_[o_]-2*np.pi,an_[o_],an_[o_]+2*np.pi]); th_=np.linspace(-np.pi,np.pi,n+1)[:-1]; fit=lambda M:np.stack([np.interp(th_,P3,np.tile(M[o_,i],3)) for i in range(M.shape[1])],1) # by angle round the arm, then only the slow waves of it
        q=rnd(fit(C),2); c=np.concatenate([q,q[:1]]); q=nrm(rnd(fit(N_),2)); no=np.concatenate([q,q[:1]])
        tg=nrm(np.roll(c[:-1],-1,0)-np.roll(c[:-1],1,0)); tg=np.concatenate([tg,tg[:1]]); w_=nrm(np.cross(tg,no)); w_*=np.sign((w_[:,2]*sg).mean()) or 1; R=np.array([[c[i]+w_[i]*(.0105*np.cos(a)+.002)+no[i]*.0055*np.sin(a) for a in np.linspace(0,2*np.pi,9)] for i in range(n+1)]); g=grid(R,np.zeros((n+1,9,2)),'UpperChest',''); q=g.co[g.tri]; fn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); cc=np.repeat(c[:-1],16,0)
        if (fn*(q.mean(1)-cc)).sum()<0: g.tri=g.tri[:,::-1]
        g.no=vnorm(g.co,g.tri); g.uv=pc(9,len(g.co)); nearW(g,v); M_={k:v_.reshape(n+1,9) for k,v_ in g.W.items()}; g.W={k:np.repeat(np.concatenate([rnd(m_[:-1].mean(1)[:,None],2)]+[rnd(m_[:-1].mean(1)[:,None],2)[:1]]),9,1).clip(0).ravel() for k,m_ in M_.items()}; B=join([B,g]); print('band',len(path),L_[-1].round(3))
    ps[:]=[B]
if __name__=='__main__':
    import sys
    BOT=lambda y:clip(getp('o_suitm',['bot']),lambda c:y-c[:,1])[0]; WR=getp('o_suitm',['skinF'],lambda c:(abs(c[:,2])>.50)&(abs(c[:,2])<.60)); SK=['skinF','skinM']
    HA=join([getp('o_suitm',['skinF'],lambda c:abs(c[:,2])<.3),clip(getp('o_suitm',['skinF'],lambda c:abs(c[:,2])>.42),lambda c:abs(c[:,2])-.475)[0]]) # neck and hands; the wrist goes well up the sleeve
    inner=lambda t:ring(t,[(.0690,1.300),(.0655,1.322),(.0590,1.338),(.0505,1.350),(.0478,1.368)],'pal',0,uv0=(.13,.5))
    def blouse(i): x,y,w,h=LAY['shirt']; c=i.co; i.uv=np.stack([(x+np.clip((c[:,2]+.09)/.18,.01,.99)*2)/U,(y+np.clip((1.40-c[:,1])/.36,.01,.99)*3)/U],1)
    for n in sys.argv[1:]:
        if n=='o_suitm':
            N_=shirtneck(); L,i=jacket('m',.795,1.075,.058,(.090,1.296),under=N_); ps=L+[i,N_,inner(i),getp('o_vestm',['tie']),BOT(.82),shoes('o_suitm'),HA]+cuffs()
        elif n in('o_suitf','o_staff'):
            N_=shirtneck(); L,i=jacket('f',.835,1.075,.057,(.086,1.297),under=N_); blouse(i); ps=L+[i,N_,inner(i),BOT(.86),shoes('o_suitm'),HA]+cuffs()
            if n=='o_staff': # a scarf, gold buttons and cuff stripes, a name badge
                g=getp('o_staff',['neck']); g.co[:,0]+=.004; ps.append(g); J0=L[0]; bJ=bvh(J0)
                def onto(y,z,off): h=bJ.ray_cast(Vector((.6,y,z)),Vector((-1,0,0))); return np.array(h[0])+np.array([off,0,0])
                for y in(1.060,.965):
                    c=onto(y,-.012,.002); a=np.linspace(0,2*np.pi,11)[:-1]; P0=np.array([c+[.005,0,0]]+[c+[.003,.0065*np.cos(t),.0065*np.sin(t)] for t in a]+[c+[-.002,.0095*np.cos(t),.0095*np.sin(t)] for t in a]); T=[]
                    for q in range(10): r=(q+1)%10; T+=[[0,1+q,1+r],[1+q,11+q,11+r],[1+q,11+r,1+r]]
                    b=P(P0,vnorm(P0,np.array(T)),pc(2,len(P0)),np.array(T),{},{}); 
                    if b.no[:,0].mean()<0: b.tri=b.tri[:,::-1]; b.no=-b.no
                    ps.append(nearW(b,J0))
                R=np.array([[onto(1.235-.004*i-.011*j,-.098+.034*i,.0035) for j in(0,1)] for i in(0,1)]); b=grid(R,np.zeros((2,2,2)),'UpperChest',''); 
                if b.no[:,0].mean()<0: b.tri=b.tri[:,::-1]; b.no=-b.no
                b.uv=pc(2,len(b.co)); ps.append(nearW(b,J0))
                for s_ in(-1,1):
                    for z0,w in((.500,.008),(.486,.0035)):
                        R=[]
                        for t in np.linspace(0,2*np.pi,21): o=np.array([np.interp(z0,[.327,.541],[-.004,.012]),1.297,0]); d=np.array([np.cos(t),np.sin(t),0]); h=bJ.ray_cast(Vector(o+[0,0,s_*z0]+d*.2),Vector(-d)); r=(np.linalg.norm(np.array(h[0])-o-[0,0,s_*z0]) if h[0] is not None else .042)+.0016; R.append([o+d*r+[0,0,s_*(z0+q)] for q in(0,w)])
                        b=grid(np.array(R),np.zeros((21,2,2)),'Hips',''); 
                        if ((b.co-[.008,1.297,0])*[1,1,0]*b.no).sum(1).mean()<0: b.tri=b.tri[:,::-1]; b.no=-b.no
                        b.uv=pc(2,len(b.co)); ps.append(nearW(b,J0))
        elif n in('o_coat','o_coats'):
            L,i=jacket('f',.835,1.06,.052,(.094,1.300),'coat',.555,1.12,sit=n=='o_coats'); x,y,w,h=LAY['rib']; i.uv=np.stack([(x+.3+np.clip((i.co[:,2]+.09)/.18,0,1)*5)/U,(y+.3+np.clip((1.38-i.co[:,1])/.36,0,1)*1.1)/U],1); ps=L+[i,rollneck(L[0]),slimtop(BOT(.74)),shoes('o_suitm'),HA]
        elif n=='o_cable':
            t=tailored('f',.80,sl=1.16); t.co[:,0]=np.where((t.co[:,1]<1.02)&(abs(t.co[:,2])<.2),t.co[:,0]*1.09,t.co[:,0]); J_=flatuv(t,'swt',(0,1.385)); x,y,w,h=LAY['swt']; ps=[J_,rollneck(J_,top=1.402,cell='swt'),BOT(.822),shoes('o_suitm'),HA]; c=ps[1]; c.uv[:,1]+=5.95/U
        elif n in('o_knit','o_kskirt'):
            SKN=getp(n,SK); cc=SKN.co[SKN.tri].mean(1); SKN=SKN.keep(~((cc[:,1]<1.368)&(abs(cc[:,2])<.3)&(np.hypot(cc[:,0]+.015,cc[:,2])>.0525)))
            k=neckin(getp(n,['hood'])); c=crew(k,'swt',(.3,6.3),.12); ps=[k,c,getp(n,['bot','skirt']),SKN,shoes(n)]+([getp(n,['pal'],lambda c:(c[:,1]>=.1)&(c[:,1]<.7))] if n=='o_kskirt' else [])
        elif n=='o_hoodie': ps=[getp(n,['hood','bot']+SK),shoes(n)]
        elif n in('o_school','o_dress','o_blouse','o_vestm'):
            ks=['dress','sailor','vest','skirt','neck','bot','tie']+SK; ps=[getp(n,ks),flatshoes(getp(n,['shoeF','shoeS','shoeM'],lambda c:c[:,1]<.2)),]; 
            try: ps.append(getp(n,['pal']))
            except ValueError: pass
            if n=='o_dress': # shorter, narrower frills at the wrists, so that the hands show
                c=ps[0].co; z=abs(c[:,2]); f=(z>.50)&(c[:,1]>1.1); D_=regions(ps[0].uv); d_=D_[0]==D_[1].index('dress'); f&=d_; k=ss(.50,.56,z)*f; c[:,2]=np.where(f,np.sign(c[:,2])*(.50+(z-.50)*.50),c[:,2]); c[:,0]+=(.008-c[:,0])*.34*k; c[:,1]+=(1.297-c[:,1])*.34*k; ps[0].no=np.where(d_[:,None],vnorm(c,ps[0].tri),ps[0].no)
            if n in('o_blouse','o_vestm','o_school'): tuck(ps)
        if n in('o_school','o_blouse','o_kskirt','o_dress'): # knees and thighs keep clear of the skirt when it is stretched over them
            hm={'o_school':.51,'o_blouse':.43,'o_kskirt':.46,'o_dress':.40}[n]
            for p in ps:
                r_,K_=regions(p.uv[p.tri].mean(1)); i=np.unique(p.tri[np.isin(r_,[K_.index(k) for k in('pal','skinF','skinM') if k in K_])]); i=i[(p.co[i,1]>hm)&(p.co[i,1]<.95)&(abs(p.co[i,2])<.2)]
                if not len(i): continue
                f=.38*ss(hm-.008,hm+.030,p.co[i,1]); zc=np.sign(p.co[i,2])*.082; p.co[i,0]=-.012+(p.co[i,0]+.012)*(1-f); p.co[i,2]=zc+(p.co[i,2]-zc)*(1-f)
        if n in('o_suitm','o_suitf','o_staff','o_coat','o_coats','o_cable'): [settleW(p,WR) for p in ps if p is not HA and p.co[:,1].max()>1.0 and abs(p.co[:,2]).min()<.5]
        if n in('o_knit','o_kskirt'): settleW(ps[0])
        ps=[p for p in ps if len(p.tri)]; finish_o(n,ps,r=(.33,.055))
