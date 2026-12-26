from wd import *
which=sys.argv[1]; ps,J=model(S); hs,_=model(SH); ms,MJ=model(MN); parts=[]
NV,WH,GO,DK,RD,LT,BK,GL=13,0,(2 if which=='staff' else 8),(8 if which!='staff' else 3),4,10,1,5
B=join([p.copy() for p in mat(ps,'Body_00')]); bB=bvh(B); T=wmap(mat(ps,'Tops')[0]); cx=lambda y: np.interp(y,[.85,1.0,1.1,1.3],[-.005,.018,.02,.0])
def bodyR(y,th): # how far the body reaches from its axis, at a height and an angle
    o=Vector((float(cx(y)),float(y),0)); d=Vector((np.cos(th),0,np.sin(th))); h=bB.ray_cast(o+d*.5,-d); return (Vector(h[0])-o).length if h[0] is not None else .1
# trousers: cut for a man, taken in to her legs
t=wmap(mat(ms,'Bottoms')[0]); y=t.co[:,1].copy(); s=np.sign(t.co[:,2]); s[s==0]=1
my=[.06,MJ['LFoot'][1],MJ['LLowerLeg'][1],MJ['LUpperLeg'][1],1.113]; fy=[.045,J['LFoot'][1]-.012,J['LLowerLeg'][1],J['LUpperLeg'][1],1.045]; ny=np.interp(y,my,fy)
def cl(JJ,yy): Y=[JJ['LFoot'][1],JJ['LLowerLeg'][1],JJ['LUpperLeg'][1]]; return np.interp(yy,Y,[JJ['RFoot'][0]+.012,JJ['RLowerLeg'][0]+.0,JJ['RUpperLeg'][0]]),np.interp(yy,Y,[abs(JJ[q][2]) for q in('RFoot','RLowerLeg','RUpperLeg')])
x0,z0=cl(MJ,y); x1,z1=cl(J,ny); w=np.interp(ny,[.1,.5,.8,1.0],[.86,.86,.93,.92]); t.co[:,0]=x1+(t.co[:,0]-x0)*w; t.co[:,2]=s*(z1+(abs(t.co[:,2])-z0)*w); t.co[:,1]=ny
for i,cc in enumerate(t.co): # outside the leg everywhere
    if cc[1]<.12: continue
    h=bB.find_nearest(Vector(cc)); n=np.array(h[1]); d=(cc-np.array(h[0]))@n
    if h[3]<.06 and d<.006: t.co[i]=cc+n*(.006-d)
t=clip(t,lambda c:c[:,1]-.0)[0]; t.no=vnorm(t.co,t.tri); t.uv=at.uv('bot',t.uv); parts.append(t)
bT=bvh(t); bB0=bB
def bodyR(y,th):
    o=Vector((float(cx(y)),float(y),0)); d=Vector((np.cos(th),0,np.sin(th))); m=.05
    for b_ in(bB0,bT):
        h=b_.ray_cast(o+d*.5,-d)
        if h[0] is not None: m=max(m,(Vector(h[0])-o).length)
    return m
# the jacket: the dress cut off at the hip, drawn in, without its bow and high collar
u=T.uv[T.tri].mean(1); T=T.keep(~((u[:,1]>.17)&(u[:,1]<.25)&(abs(u[:,0]-.5)<.19))); HEM=.845; T=clip(T,lambda c: np.where(c[:,1]>1.15,1,c[:,1]-HEM))[0]; T=clip(T,lambda c: np.where(abs(c[:,2])>.12,1,(1.335+.75*np.maximum(0,-c[:,0]))-c[:,1]))[0]
softR(T,lambda c: np.stack([np.interp(abs(c[:,2]),[.1,.327,.541],[-.006,-.004,.013]),np.interp(abs(c[:,2]),[.1,.327,.541],[1.30,1.297,1.297]),c[:,2]],1),lambda c: np.where((abs(c[:,2])<.135)|(c[:,1]<1.17),9,np.interp(abs(c[:,2]),[.135,.2,.33,.47,.56],[.066,.054,.046,.037,.031])),.06)
low=(T.co[:,1]<1.10)
for i in np.nonzero(low)[0]:
    c=T.co[i]; y=c[1]; a=np.arctan2(c[2],c[0]-cx(y)); r=np.hypot(c[2],c[0]-cx(y)); R=max(bodyR(yy_,a) for yy_ in(max(y-.03,.85),y,min(y+.03,1.05)))+np.interp(y,[HEM,.95,1.03,1.10],[.015,.012,.010,.018]); r2=min(r,R) if y>1.03 else R; k=float(ss(1.12,1.06,y)); r=r*(1-k)+r2*k; T.co[i,0]=cx(y)+np.cos(a)*r; T.co[i,2]=np.sin(a)*r
T=clip(T,lambda c: .550-abs(c[:,2]))[0]; T.no=vnorm(T.co,T.tri)
# open front: a V down to the first button
YB,YT=1.115,1.36; k=lambda y: .060*np.clip((y-YB)/(1.32-YB),0,2)
fr=lambda c: c[:,0]>.0
o,i1=clip(T,lambda c: np.where(fr(c)&(c[:,1]>YB),c[:,2]-k(c[:,1]),1)); L=[o]
if i1: i1.W=i1.W; o2,ins=clip(i1,lambda c: -c[:,2]-k(c[:,1])); L.append(o2)
jk=join([x for x in L if x]); c_=jk.co[jk.tri]; print('odd',[(x.min(0).round(3).tolist(),x.max(0).round(3).tolist()) for x in c_ if x[:,1].min()<1.2 and abs(x[:,2]).max()>.19][:6]); jk.uv=at.uv('jacket',jk.uv); parts.append(jk); bJ=bvh(T)
ins.co=ins.co-ins.no*.004; ins.uv=pc(WH,len(ins.co)); 
def onto(y,z,off=.004): # a point of the front, laid on the jacket
    h=bJ.ray_cast(Vector((.6,float(y),float(z))),Vector((-1,0,0))); 
    if h[0] is None or h[0][0]<-.06: h=bJ.find_nearest(Vector((.05,float(y),float(z))))
    n=np.array(h[1]); n=n if n[0]>0 else -n; return np.array(h[0])+n*off
# shirt: the collar and the front of the school shirt
sT=wmap(mat(hs,'Tops')[0]); q=sT.uv[sT.tri]; m=((abs(q[:,:,0]-.5)<.18)&(q[:,:,1]<.49)).all(1); sc=clip(sT.keep(m),lambda c: np.where(c[:,1]>1.352,1,.056-abs(c[:,2])))[0]; sc.uv=np.stack([sc.uv[:,0],sc.uv[:,1]*2],1); sc.uv=at.uv('shirt',sc.uv); sc.co[:,1]+=.007; parts.append(sc)
ins.co[:,0]-=.003; parts.append(ins)
def plate(rows,col,W=None,off=.004,thick=.0035,flip=False): # a flat piece of cloth on the front: rows of (z, y) points; it has an edge, so it stands off the jacket
    R=np.array([[onto(y,z,off+thick*np.sin(np.pi*j/(len(r)-1))*.6) for j,(z,y) in enumerate(r)] for r in rows]); n,m=R.shape[:2]; g=grid(R,np.zeros((n,m,2)),'UpperChest',''); 
    if (g.no[:,0].mean()<0): g.tri=g.tri[:,::-1]; g.no=-g.no
    g.uv=pc(col,len(g.co)); return nearW(g,jk)
for s in(-1,1): # lapels with a notch, wider at the chest
    rows=[]
    for t in np.linspace(0,1,9):
        y=YB-.004+(1.318-YB)*t; z0=k(np.array(y))*1.0-.001; wd=.004+.050*np.sin(np.pi*min(t/.80,1)*.5)**1.1*(1-.0*t); wd=wd if t<=.80 else .054-.030*(t-.80)/.2; dy=.012*np.sin(np.pi*min(t/.8,1)*.5); rows.append([(s*(z0+wd*j/3),y+dy*j/3) for j in range(4)])
    parts.append(plate(rows,LT,off=.005)); parts.append(plate([[(r_[3][0]+s*(-.0005+.0035*q),r_[3][1]) for q in(0,1)] for r_ in rows],DK,off=.0052))
    # flap pockets
    rows=[[(s*(.050+.062*i/4),.925-.006*i/4-.022*j/2) for j in range(3)] for i in range(5)]; parts.append(plate(rows,LT,off=.007))
    # stripe on the cuff
# collar round the neck: stands up behind, lies down in front
ang=np.linspace(-2.62,2.62,31); rows=[]
for a in ang:
    f=abs(a)/2.62; e=float(ss(.62,1.,f)); d=np.array([np.cos(np.pi-a),0,np.sin(np.pi-a)]); c0=np.array([-.014,0,0]); r0=.056+.004*e; w=.024+.032*float(ss(.12,.62,f)); row=[]
    y0=1.383-.060*f**1.5
    for q in(0,.5,1,1.07):
        p=c0+d*(r0+w*q); h=bJ.ray_cast(Vector((p[0],1.5,p[2])),Vector((0,-1,0))); ys=max(h[0][1] if h[0] is not None else 1.3,y0-.028-.05*f)
        row.append((p,ys))
    y1=min(row[2][1]+.006,y0-.012); y2=min(row[3][1]+.002,y1-.004); pts=[row[0][0]+[0,y0-.012,0],row[0][0]+d*.003+[0,y0,0],row[1][0]+[0,max(row[1][1]+.007,y0*.45+y1*.55+.003),0],row[2][0]+[0,y1,0],row[3][0]+[0,y2,0]]; rows.append(pts)
R=np.array(rows)
for sl,cc in((slice(0,4),LT),(slice(3,5),DK)):
    col=grid(R[:,sl],np.zeros(R[:,sl].shape[:2]+(2,)),'UpperChest','')
    if ((col.co-np.array([-.016,1.30,0]))*col.no).sum(1).mean()<0: col.tri=col.tri[:,::-1]; col.no=-col.no
    col.uv=pc(cc,len(col.co)); parts.append(nearW(col,jk))
def dome(c,n,r,col,h=.4,seg=8): # a button
    n=nrm(np.array(n)); a=nrm(np.cross(n,[0,1,.01])); b_=np.cross(a,n); P0=[c+n*r*h]; 
    for rr,hh in((.7,.75),(1,.0)): P0+=[c+(a*np.cos(t)+b_*np.sin(t))*r*rr+n*r*h*hh for t in np.arange(seg)*2*np.pi/seg]
    t=[]; 
    for i in range(seg): j=(i+1)%seg; t+=[[0,1+i,1+j],[1+i,1+seg+i,1+seg+j],[1+i,1+seg+j,1+j]]
    P0=np.array(P0); t=np.array(t); g=P(P0,vnorm(P0,t),pc(col,len(P0)),t,{},{}); 
    if (g.no@n).mean()<0: g.tri=g.tri[:,::-1]; g.no=-g.no
    return nearW(g,jk)
for y in((1.088,1.03,.972) if which!="coat" else (1.088,1.0,.91,.82)): p=onto(y,.0,.002); parts.append(dome(p,[1,0,0],.0085,GO))
if which=="staff":
    p=[[(-.104+.038*i/2,1.232-.015*j) for j in range(2)] for i in range(3)]; parts.append(plate(p,WH,off=.009))
    p=[[(-.099+.028*i/2,1.2265-.004*j) for j in range(2)] for i in range(3)]; parts.append(plate(p,DK,off=.0115)) # name badge
for s in((-1,1) if which=="staff" else ()):
    for z0,w in((.478,.007),(.466,.003)):
        rows=[]
        for t in np.linspace(0,2*np.pi,17):
            r=[]
            for z in(z0,z0+w):
                o=Vector((float(np.interp(z,[.327,.541],[-.004,.013])),1.297,s*z)); d=Vector((np.cos(t),np.sin(t),0)); h=bJ.ray_cast(o+d*.2,-d); r.append(np.array(h[0] if h[0] is not None else o+d*.04)+np.array(d)*.0016)
            rows.append(r)
        g=grid(np.array(rows),np.zeros((17,2,2)),'Hips',''); c0=np.array([.008,1.297,0]); 
        if ((g.co-c0)*np.array([1,1,0])*g.no).sum(1).mean()<0: g.tri=g.tri[:,::-1]; g.no=-g.no
        g.uv=pc(GO,len(g.co)); parts.append(nearW(g,jk))
if which=="staff":
    nk=wmap(mat(hs,'Neck')[0])
    c=np.array([.078,1.322,0]); nk.co=(nk.co-np.array([.075,1.322,0]))*np.array([.8,.74,.70])+np.array([.083,1.318,0]); nk.uv=at.uv('neck',nk.uv); parts.append(nk)
sh=wmap(mat(hs,'Shoes')[0]); sh.uv=pc(BK,len(sh.co)); parts.append(sh)
if which!='staff' and which!='coat':
    for s in(-1,1):
        rows=[]
        for z0 in(.478,.482): 
            r=[]
            for t in np.linspace(0,2*np.pi,17): pass
if which=='suitm' or which=='coatm':
    fs,FJ=model('Sakurada_Fumiriya'); tie=warpM(wmap(mat(fs,'AccessoryNeck')[0]),FJ); tie.uv=at.uv('tie',tie.uv); tc=bvh(ins)
    for i,c in enumerate(tie.co):
        h=bJ.ray_cast(Vector((.6,float(c[1]),0.)),Vector((-1,0,0)));
    tie.co[:,2]*=.80; tie.co[:,0]+=.004; parts.append(tie)
for p in mat(ps,'Body_00'):
    c=p.co[p.tri].mean(1); a=(abs(c[:,2])>.50)|((c[:,1]>1.27)&(abs(c[:,2])<.10))
    if not a.any(): continue
    if 1:
        q=wmap(p.keep(a)); q.uv=at.uv('skinF',q.uv)
        a,b_=clip(q,lambda c: np.where(abs(c[:,2])>.3,1,c[:,1]-1.358-.25*np.maximum(0,-c[:,0])))
        if b_: b_.uv=pc(WH,len(b_.co)); b_.co-=b_.no*.004; b_.co[:,1]-=.007*(b_.co[:,1]<1.345); b_=clip(b_,lambda c: .060-abs(c[:,2]))[0]; parts.append(b_)
        parts.append(a)
if which.startswith('coat'): # the skirts of a coat: rings from the hip down to the calf
    Y0=.900; YE=.50; n=40; rows=[]
    for y in [Y0,.86,.80,.73,.66,.59,.53,YE,YE+.004]:
        r=[]
        for t in np.linspace(0,2*np.pi,n+1):
            R_=max(bodyR(max(yy,.80),t) for yy in(max(y,.80),max(y-.04,.80),max(y+.04,.80)))+.020+.050*(Y0-y)/(Y0-YE)*(1+.35*np.sin(t*6)*.25); R_=max(R_,.100+.045*(Y0-y)/(Y0-YE)+.02*abs(np.sin(t)))*(1 if y!=YE+.004 else .95); r.append([float(cx(max(y,.85)))+np.cos(t)*R_,y,np.sin(t)*R_])
        rows.append(r)
    R=np.array(rows); g=grid(R,np.stack(np.meshgrid(np.linspace(0,1,n+1),np.linspace(0,1,len(rows))),-1),'Hips','')
    if ((g.co-np.array([.0,.7,0]))*np.array([1,0,1])*g.no).sum(1).mean()<0: g.tri=g.tri[:,::-1]; g.no=-g.no
    g.uv=at.uv('plain',g.uv); parts.append(g); skirtW(g,np.ones(len(g.co)),J['LLowerLeg'][1],J['LUpperLeg'][1])
    fl=grid(np.array([[[R[i,0,0]+.004,R[i,0,1],z] for z in(.004,.007,.010)] for i in range(8)]),np.zeros((8,3,2)),'Hips','')
    if fl.no[:,0].mean()<0: fl.tri=fl.tri[:,::-1]; fl.no=-fl.no
    fl.uv=pc(DK,len(fl.co)); skirtW(fl,np.ones(len(fl.co)),J['LLowerLeg'][1],J['LUpperLeg'][1]); parts.append(fl)
for p in parts: p.morph={}
parts=thinhands(parts); b=join(parts); q=len(b.tri); out('o_'+which,b,[min(1,7400/q),min(1,2000/q),330/q])
