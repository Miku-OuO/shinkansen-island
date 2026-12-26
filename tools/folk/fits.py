from wd import *
FU='Sakurada_Fumiriya'
def trousers(shoe='shoeM',w=1): 
    ms,MJ=model(MN); t=warpM(wmap(mat(ms,'Bottoms')[0]),MJ); t.uv=at.uv('bot',t.uv); s=warpM(wmap(mat(ms,'Shoes')[0]),MJ); s.uv=at.uv(shoe,s.uv); return [t,s]
def handsM(neck=1.40,wrist=.575,neckoff=0):
    ms,MJ=model(MN); o=covered(ms,lambda c:(abs(c[:,2])>wrist)|((c[:,1]>neck)&(abs(c[:,2])<.09)),'skinM'); return [warpM(p,MJ) for p in o]
def handsF(neck=1.345,wrist=.50): ps,J=model(S); return covered(ps,lambda c:(abs(c[:,2])>wrist)|((c[:,1]>neck)&(abs(c[:,2])<.09)),'skinF')
def hoodie(hood=True):
    ms,MJ=model(MN); t=wmap(mat(ms,'Tops')[0])
    if not hood: # without the hood it is a sweater; the ring where it sat becomes the collar
        n=len(t.co); lab=np.arange(n)
        while 1:
            m=lab[t.tri].min(1); new=lab.copy(); [np.minimum.at(new,t.tri[:,k],m) for k in range(3)]
            if (new==lab).all(): break
            lab=new
        bad=np.zeros(n,bool)
        for l in np.unique(lab):
            q=lab==l; u=t.uv[q]; mu,mv=u.mean(0)
            if (mv<.46 and .22<mu<.78) or (u[:,0].max()-u[:,0].min()<.09 and .40<mv<.66): bad|=q
        t=t.keep(~bad[t.tri].any(1))
    t=warpM(t,MJ); 
    t.uv=at.uv('hood',t.uv); return t
def yoke(t,y0=1.364): # the neck of a sweater: a ribbed collar that grows out of the rim of the neck hole itself
    _,ix=np.unique(np.round(t.co,5),axis=0,return_inverse=True); ix=ix.ravel(); E={}
    for q in ix[t.tri]:
        for a,b in((0,1),(1,2),(2,0)): k=tuple(sorted((q[a],q[b]))); E[k]=E.get(k,0)+1
    pos=np.zeros((ix.max()+1,3)); pos[ix]=t.co; e=sorted({i for k,n in E.items() if n==1 for i in k if pos[i][1]>1.28 and np.hypot(pos[i][0],pos[i][2])<.11},key=lambda i:np.arctan2(pos[i][2],pos[i][0]+.012))
    L=pos[e]; L=np.concatenate([L,L[:1]]); P=[]
    for i in range(len(L)-1): P+= [L[i],(L[i]+L[i+1])/2]
    P=np.array(P+[L[-1]]); R=[]
    for p in P:
        d=np.array([p[0]+.012,0,p[2]]); r0=np.hypot(d[0],d[2]); d/=r0; fr=max(0,d[0]); ye=y0-.030*fr; c=np.array([-.012+.004*fr,0,0]); r=[]
        for q,y in((.0545,ye-.016),(.0550,ye-.002),(.0575,ye+.002),(.0605,ye-.003),(.0625,ye-.012)): r.append(c+d*q+[0,y,0])
        m=(r[-1]*.45+p*.55); m[1]=min(m[1],p[1]+.006); r+=[m,p+[0,.0012,0],p+d*.009-[0,.0095,0]]; R.append(r)
    R=np.array(R); g=grid(R,np.zeros(R.shape[:2]+(2,)),'UpperChest','')
    if ((g.co-np.array([-.012,1.30,0]))*g.no)[np.tile(np.arange(8),len(R))>2].sum(1).mean()<0: g.tri=g.tri[:,::-1]; g.no=-g.no
    k=np.tile(np.arange(8),len(R)); d=np.hypot(t.co[:,0]-.13,t.co[:,2]); f=np.where((t.co[:,1]>1.12)&(t.co[:,1]<1.2),abs(t.co[:,2]),9).argmin(); g.uv=np.where((k<3)[:,None],pc(8,len(k)),np.repeat(t.uv[f:f+1],len(k),0)); return nearW(g,t)
def legsF(col=1,top=.56):
    ps,J=model(S); o=covered(ps,lambda c:(c[:,1]<top)&(c[:,1]>.10)&(abs(c[:,2])<.3),'skinF')
    for p in o: p.uv=pc(col,len(p.co)); p.co=p.co-p.no*(.014*ss(.43,.50,p.co[:,1]))[:,None]
    return o
def bootsF(): ps,J=model(S); s=wmap(mat(ps,'Shoes')[0]); s.uv=at.uv('shoeF',s.uv); return [s]
def dress(part='all'):
    ps,J=model(S); top=wmap(mat(ps,'Tops')[0]); WY=1.03; y=top.co[:,1]; low=np.maximum(0,WY-y); isS=top.uv[:,1]>.525
    top.co[:,1]=np.where(isS,y-low*.42,y); f=np.where(isS,1-.20*ss(0,.35,low),1); top.co[:,2]*=f; top.co[:,0]=top.co[:,0]*f
    if part=='skirt': m=isS[top.tri].all(1); top=top.keep(m); isS=np.ones(len(top.co),bool)
    skirtW(top,isS*1.,J['LLowerLeg'][1],J['LUpperLeg'][1]); top.no=vnorm(top.co,top.tri); top.uv=at.uv('dress',top.uv); return top
def vest(m,sleeve=True):
    fs,FJ=model(m); t=wmap(mat(fs,'Tops')[0]); im=tex(m,'Tops'); n=im.shape[0]; uv=t.uv[t.tri]; q=np.clip((uv.mean(1)*n).astype(int),0,n-1); lum=im[q[:,1],q[:,0],:3].max(-1); sh=(lum>.42)|(uv.mean(1)[:,1]<.37); a,b=t.keep(sh),t.keep(~sh); za=abs(FJ['LUpperArm'][2]); a=a.keep(abs(a.co[a.tri][:,:,2]).max(1)<za*.78); b=b.keep((abs(b.co[b.tri][:,:,2]).max(1)<za+(.030 if m==FU else .022))|(b.co[b.tri][:,:,1].max(1)<FJ['Chest'][1]+.05)); a.uv=at.uv('vest',a.uv); b.uv=at.uv('sailor',b.uv); o=[a,b]
    if sleeve: # long sleeves: a loose tube round the arm down to a cuff
        B=join([wmap(p) for p in mat(fs,'Body_00')]); bv=bvh(B); za,zw=abs(FJ['LUpperArm'][2]),abs(FJ['LHand'][2])
        for s in(-1,1):
            rows=[]; zs=list(np.linspace(za-.012,zw-.055,12))+[zw-.048,zw-.030,zw-.012,zw-.010]
            for i,z in enumerate(zs):
                c=np.array([np.interp(z,[za,zw],[FJ['LUpperArm'][0],FJ['LHand'][0]]),np.interp(z,[za,zw],[FJ['LUpperArm'][1],FJ['LHand'][1]]),s*z]); r=[]
                for th in np.linspace(0,2*np.pi,17):
                    d=np.array([np.cos(th),np.sin(th),0]); h=bv.ray_cast(Vector(c+d*(.12 if i else .20)),Vector(-d)); R_=np.linalg.norm(np.array(h[0])-c) if h[0] is not None else .04; cuff=i>=12; k=.0065 if cuff else (.006 if i==0 else .0095+.004*np.sin(z*95+th*2)); r.append(c+d*(R_+k)*(.93 if i==15 else 1))
                rows.append(r)
            g=grid(np.array(rows),np.zeros((len(zs),17,2)),'Hips',''); 
            c0=np.interp(abs(g.co[:,2]),[za,zw],[FJ['LUpperArm'][1],FJ['LHand'][1]]); 
            if ((g.co[:,1]-c0)*g.no[:,1]).mean()<0: g.tri=g.tri[:,::-1]; g.no=-g.no
            g.uv=pc(0,len(g.co)); 
            zq=g.co[:,2]*s; g.uv[(zq>zw-.053)&(zq<zw-.05)]=pc(7,1); nearW(g,B); o.append(g)
    return o,fs,FJ
def longskirt(m,l=.45): # the pleated skirt, let down below the knee
    ps,J=model(m); p=wmap(mat(ps,'Bottoms')[0]); shift(p,J); y=p.co[:,1]; top=y.max(); y0=y.min(); p=clip(p,lambda c: 1)[0] if 0 else p; k=np.maximum(0,.98-y); p.co[:,1]=y-k*((.98-l)/(.98-y0-.02)-1)*(k>0); f=1-.16*ss(.95,.6,p.co[:,1]); p.co[:,0]*=f; p.co[:,2]*=f; skirtW(p,np.ones(len(p.co)),JF['LLowerLeg'][1],JF['LUpperLeg'][1]); p.no=vnorm(p.co,p.tri); p.uv=at.uv('skirt',p.uv); return p
def over(h,sk): # the jumper ends at the hip and lies outside the skirt
    h=clip(h,lambda c: np.where(abs(c[:,2])>.21,1,c[:,1]-.925))[0]; b=bvh(sk)
    for i,c in enumerate(h.co):
        a=abs(c[2])
        if c[1]<1.08 and a<.21 and h.W.get('LLowerArm',np.zeros(len(h.co)))[i]+h.W.get('RLowerArm',np.zeros(len(h.co)))[i]<.1:
            o=np.array([.005,c[1],0]); d=c-o; r=np.linalg.norm(d); d/=max(r,1e-6); q=b.ray_cast(Vector(o+d*.4),Vector(-d)); 
            if q[0] is not None: R_=np.linalg.norm(np.array(q[0])-o)+.010; k=ss(1.08,1.02,c[1]); h.co[i]=o+d*max(r,R_*k)
    rim=h.co[:,1]<.945; h.no=vnorm(h.co,h.tri); return h
def tuck(ps): # the root of the neck stays inside the collar
    for p in ps:
        c=p.co; d=np.stack([c[:,0]+.012,c[:,2]],1); r=np.hypot(d[:,0],d[:,1]); m=(c[:,1]<1.352)&(abs(c[:,2])<.12); f=np.where(m,np.minimum(1,(.052-.25*np.maximum(0,1.345-c[:,1]))/np.maximum(r,1e-6)),1); c[:,0]=d[:,0]*f-.012; c[:,2]=d[:,1]*f
    return ps
def save(n,parts,r):
    for p in parts: p.morph={}
    parts=thinhands(parts); b=join(parts); q=len(b.tri); out('o_'+n,b,[min(1,x/q) for x in r])
R=(7000,1900,330)
def go(n):
    if n=='dress': save(n,[dress(),*handsF(),*legsF(),*bootsF()],R)
    if n=='hoodie': save(n,[hoodie(),*trousers(),*handsM()],R)
    if n=='knit': h=hoodie(False); save(n,[h,yoke(h),*trousers(),*tuck(handsM(1.345))],R)
    if n=='kskirt': h=hoodie(False); sk=longskirt(SH); h=over(h,sk); save(n,[h,yoke(h),sk,*tuck(handsF(1.325)),*legsF(),*bootsF()],R)
    if n=='vestm': o,fs,FJ=vest(FU); tie=wmap(mat(fs,'AccessoryNeck')[0]); tie.uv=at.uv('tie',tie.uv); hd=covered(fs,lambda c:(abs(c[:,2])>.575)|((c[:,1]>1.54)&(abs(c[:,2])<.09)),'skinM'); save(n,[*[warpM(p,FJ) for p in o+[tie]+hd],*trousers('shoeS')],R)
    if n in('school','blouse'):
        o,fs,FJ=vest(SH); hd=covered(fs,lambda c:(abs(c[:,2])>.50)|((c[:,1]>1.34)&(abs(c[:,2])<.09)),'skinF'); nk=wmap(mat(fs,'Neck')[0]); nk.uv=at.uv('neck',nk.uv); s=wmap(mat(fs,'Shoes')[0]); s.uv=at.uv('shoeS',s.uv); save(n,[*[shift(p,FJ) for p in o+hd+[s]+([nk] if n=='school' else [])],longskirt(SH,.50 if n=='school' else .42),*legsF()],R)
for n in sys.argv[1:]: go(n)
