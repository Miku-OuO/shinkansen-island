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
def skirt_(t,hem,y0,flare): # carry the coat on below: rows of points down from its lower rim
    q=t.co[(t.co[:,1]<y0+.025)&(abs(t.co[:,2])<.25)]; an=np.arctan2(q[:,2],q[:,0]); L=[]
    for a in np.linspace(-np.pi,np.pi,49)[:-1]: d=abs((an-a+np.pi)%(2*np.pi)-np.pi); k=np.argsort(d)[:5]; rr_=np.hypot(q[k,0],q[k,2]).max(); L.append([np.cos(a)*rr_*1.004,y0+.006,np.sin(a)*rr_*1.004])
    L=np.array(L); n=10; R=np.array([[ (c*np.array([1+flare*f,0,1+flare*.8*f])+np.array([0,c[1]+(hem-c[1])*f,0])) for f in np.linspace(0,1,n)] for c in np.concatenate([L,L[:1]])]); g=grid(R,np.zeros(R.shape[:2]+(2,)),'Hips','')
    if ((g.co-np.array([0,0,0]))*g.no)[:,[0,2]].sum(1).mean()<0: g.tri=g.tri[:,::-1]; g.no=-g.no
    y=g.co[:,1]; z=g.co[:,2]; f=ss(y0+.02,JF['RLowerLeg'][1]+.05,y)*.30+.62; rr=ss(-.08,.08,z); k=ss(JF['RLowerLeg'][1]+.03,JF['RLowerLeg'][1]-.12,y)*.45; g.W={'Hips':1-f,'LUpperLeg':f*(1-rr)*(1-k),'RUpperLeg':f*rr*(1-k),'LLowerLeg':f*(1-rr)*k,'RLowerLeg':f*rr*k}; return g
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
def jacket(sex,hem,vb,half,lap,cell='suit',long=None,sl=1.):
    t=tailored(sex,hem,sl=sl); g=None
    if long: g=skirt_(t,long,hem,.10 if sex=='m' else .11)
    fr=lambda c:(c[:,0]>.0)&(abs(c[:,2])<.12)
    V=lambda c: half*np.clip((c[:,1]-vb)/(1.33-vb),0,2) # the opening
    a,b=clip(t,lambda c: np.where(fr(c)&(c[:,1]>vb),abs(c[:,2])-V(c),1)); o=[a]; ins=b
    body_=join([a]+([g] if g else [])); body_.no=vnorm(body_.co,body_.tri); J_=flatuv(body_,cell,(0,1.385)); L=[J_]
    f=J_.keep((J_.co[J_.tri].mean(1)[:,0]>.01)&(abs(J_.co[J_.tri].mean(1)[:,2])<.13)&(J_.co[J_.tri].mean(1)[:,1]>vb-.05))
    for pts in(lap,mirror_pts(lap)): # lapels: a second layer
        q=poly(f,pts)
        if q: q.co=q.co+q.no*.0065+np.array([.001,0,0]); L.append(q)
    x,y,w,h=LAY[cell]; ins.co=ins.co-ins.no*.006; c=ins.co; L_=ins; L_.uv=np.stack([(24+4*0+LAYV[0]+(c[:,2]+.09)/.18*LAYV[2]-24)/U,(LAYV[1]+(1.40-c[:,1])/.34*LAYV[3])/U],1); return L,ins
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
if __name__=='__main__':
    import sys
    CO=[(.056,1.335),(.0555,1.368),(.0580,1.374),(.0650,1.362),(.0745,1.336)]
    BOT=lambda y:getp('o_suitm',['bot'],lambda c:c[:,1]<y); HA=getp('o_suitm',['skinF'],lambda c:(abs(c[:,2])<.3)|(abs(c[:,2])>.53)); WR=getp('o_suitm',['skinF'],lambda c:(abs(c[:,2])>.50)&(abs(c[:,2])<.60)); SHIRT=clip(getp('o_vestm',['vest']),lambda c:np.where(np.hypot(c[:,0]+.01,c[:,2])<.082,c[:,1]-np.where(c[:,0]>.03,1.334,1.362),-1))[0]; SK=['skinF','skinM']
    inner=lambda t:ring(t,[(.055,1.32),(.050,1.350),(.049,1.374)],'pal',0,uv0=(.13,.5))
    for n in sys.argv[1:]:
        if n=='o_suitm':
            L,i=jacket('m',.795,1.075,.050,[(.004,1.083),(.066,1.205),(.083,1.300),(.050,1.375),(.036,1.375),(.004,1.12)]); ps=L+[i,ring(L[0],CO,'suit',1.0,front=.20),inner(L[0]),getp('o_vestm',['tie']),BOT(.82),shoes('o_suitm'),HA,SHIRT]
        elif n in('o_suitf','o_staff'):
            L,i=jacket('f',.835,1.075,.050,[(.004,1.083),(.062,1.205),(.078,1.300),(.050,1.375),(.036,1.375),(.004,1.12)]); i.uv=pc(6,len(i.co)); ps=L+[i,ring(L[0],CO,'suit',1.0,front=.20),inner(L[0]),BOT(.86),shoes('o_suitm'),HA,SHIRT]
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
        elif n=='o_coat':
            L,i=jacket('f',.835,1.06,.052,[(.004,1.07),(.075,1.200),(.095,1.305),(.052,1.378),(.036,1.378),(.004,1.12)],'coat',.60,1.12); x,y,w,h=LAY['rib']; i.uv=np.stack([(x+.3+(i.co[:,2]+.08)/.16*5)/U,(y+.3+(1.36-i.co[:,1])/.32*1.1)/U],1); t=L[0]; ps=L+[i,ring(t,CO,'coat',.85,front=.18),rollneck(t),BOT(.70),shoes('o_suitm'),HA]
        elif n=='o_cable':
            t=tailored('f',.80,sl=1.16); t.co[:,0]=np.where((t.co[:,1]<1.02)&(abs(t.co[:,2])<.2),t.co[:,0]*1.09,t.co[:,0]); J_=flatuv(t,'swt',(0,1.385)); x,y,w,h=LAY['swt']; ps=[J_,rollneck(J_,top=1.402,cell='swt'),BOT(.822),shoes('o_suitm'),HA]; c=ps[1]; c.uv[:,1]+=5.95/U
        elif n in('o_knit','o_kskirt'):
            k=neckin(getp(n,['hood'])); c=crew(k,'swt',(.3,6.3),.12); ps=[k,c,getp(n,['bot','skirt']+SK),shoes(n)]+([getp(n,['pal'],lambda c:(c[:,1]>=.1)&(c[:,1]<.7))] if n=='o_kskirt' else [])
        elif n=='o_hoodie': ps=[getp(n,['hood','bot']+SK),shoes(n)]
        elif n in('o_school','o_dress','o_blouse','o_vestm'):
            ks=['dress','sailor','vest','skirt','neck','bot','tie']+SK; ps=[getp(n,ks),flatshoes(getp(n,['shoeF','shoeS','shoeM'],lambda c:c[:,1]<.2)),]; 
            try: ps.append(getp(n,['pal']))
            except ValueError: pass
        if n in('o_suitm','o_suitf','o_staff','o_coat','o_cable'): [settleW(p,WR) for p in ps if p is not HA and p.co[:,1].max()>1.0]
        if n in('o_knit','o_kskirt'): settleW(ps[0])
        ps=[p for p in ps if len(p.tri)]; finish_o(n,ps,r=(.33,.055))
