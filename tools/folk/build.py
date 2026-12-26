import sys; sys.path.insert(0,'.'); from lib import *
S='HairSample_Female'; SH='Sendagaya_Shino'; MN='HairSample_Male'
def mat(ps,k): return [p for p in ps if k in p.mat]
def tex(m,k): import glob; return img([g for g in glob.glob(TX+m+'/*.png') if k in g][0])
def iris(m,cols): # keep the drawn structure, new colours: top dark to bottom light, soft pupil
    a=tex(m,'EyeIris'); L=a[...,:3].max(-1); H,Wd=L.shape; al=a[...,3]; o=a.copy()
    for s in(0,1):
        x0,x1=(0,Wd//2) if s==0 else (Wd//2,Wd); m_=al[:,x0:x1]>.5; ys,xs=np.nonzero(m_); cy,cx,ry,rx=ys.mean(),xs.mean(),(ys.max()-ys.min())/2,(xs.max()-xs.min())/2
        Y,X=np.mgrid[0:H,0:x1-x0]; u=(X-cx)/rx; v=(Y-cy)/ry; r=np.hypot(u,v); C=[hexc(c) for c in cols] # rim, top, mid, low, glow
        t=ss(-.75,.85,v)[...,None]; c=C[1]*(1-t)+C[2]*t; g=(np.exp(-((u/.62)**2+((v-.52)/.40)**2)*1.6))[...,None]; c=c*(1-g)+C[3]*g; g=(np.exp(-((u/.34)**2+((v-.62)/.20)**2)*2))[...,None]*.6; c=c*(1-g)+C[4]*g
        p=(1-ss(.26,.40,np.hypot(u/.8,(v+.02)/1.05)))[...,None]*.88; c=c*(1-p)+C[0]*p; q=ss(.80,.97,r)[...,None]*.9; c=c*(1-q)+C[0]*q; tp=((1-ss(-1,-.25,v))*.55)[...,None]; c=c*(1-tp)+C[0]*tp
        for (hx,hy,hr,ha) in [(-.32,-.42,.23,1),(.36,.40,.12,.75)]: h=((1-ss(.75,1.05,np.hypot((u-hx)/hr,(v-hy)/(hr*1.15))))*ha)[...,None]; c=c*(1-h)+h
        o[:,x0:x1,:3]=c
    return o
def face(ps,mix,at,noears=False):
    out=[]; F=[p for p in ps if 'FACE' in p.mat or 'EYE' in p.mat or '_Face_00' in p.mat]
    for p in F:
        k=[('FaceMouth','mouth'),('EyeWhite','white'),('Eyeline','line'),('Eyelash','lash'),('Brow','brow'),('EyeIris','iris'),('_Face_00','face')]; k=[b for a,b in k if a in p.mat]
        if noears and k==['face']: u=p.uv[p.tri].mean(1); e_=((u[:,0]<.24)|(u[:,0]>.76))&((u[:,1]<.17)|(u[:,1]>.84)); ear=p.keep(e_); wmap(ear); ear.co[:,2]*=.93; x,y,w,h=LAY['hair']; ear.uv[:]=np.array([(x+w*.75)/16,(y+h*.80)/16]); ear.morph={}; ear.lay_=2; out.append(ear); p=p.keep(~e_)
        if not k: continue
        wmap(p); 
        for m,w in mix.items():
            if m in p.morph: p.co=p.co+p.morph[m]*w
        bl=p.morph.get('EYE_Close',np.zeros_like(p.co)); 
        if k[0]=='line' or k[0]=='lash': p.co[:,0]+=.0006
        p.morph={'blink':bl}; p.uv=at.uv(k[0],p.uv); p.lay_=1 if k[0]=='face' else 2; out.append(p)
    return out
def skin(a,g=(1,1,1),mixc='#ffeadd',m=.25): o=a.copy(); o[...,:3]=np.clip(o[...,:3]*np.array(g)*(1-m)+hexc(mixc)*m*(o[...,:3].max(-1,keepdims=True)),0,1); return o
def hairparts(ps,drop,at,extra=[]):
    q=[wmap(p) for p in ps if 'HAIR' in p.mat and 'HairBack' not in p.mat and p.tag not in drop]; h=join(q); h.uv=at.uv('hair',np.stack([h.uv[:,0]/1.6,h.uv[:,1]],1)); b=[wmap(p) for p in ps if 'HairBack' in p.mat]
    if b: q=b[0]; q.uv=at.uv('hair',np.stack([q.uv[:,0]*.6,.05+q.uv[:,1]*.75],1)); h=join([h,q])
    return h
def scale_head(ps,J,k):
    c=J['Head']+np.array([0,-.012,0])
    for p in ps:
        w=p.W.get('Head',np.zeros(len(p.co)))[:,None]; p.co=p.co+(p.co-c)*(k-1)*w
        for m in p.morph: p.morph[m]=p.morph[m]*(1+(k-1)*w)
LAY=dict(face=(0,0,8,8),top=(8,0,6,6),shoe=(14,0,2,2),mouth=(14,2,2,2),white=(14,4,2,1),pal=(14,5,2,1),lash=(9,6,7,2),line=(9,8,7,2),brow=(9,10,4,1),bot=(0,8,5,5),hair=(5,8,4,8),skin=(9,11,3,3),iris=(0,13,5,2.5),x1=(12,11,4,5),x2=(9,14,3,2))
def palette(at,cols):
    n=len(cols); w=at.n//8; at.np=n
    for i,c in enumerate(cols): at.a[int(at.n*5/16):int(at.n*6/16),at.n*14//16+i*w//n:at.n*14//16+(i+1)*w//n,:3]=hexc(c)
def pc(at,i,n): return np.zeros((n,2))+np.array([(14+2*(i+.5)/at.np)/16,5.5/16])
def eyes(at,m,ir,lash,brow):
    dk=lambda k,c: np.concatenate([tex(m,k)[...,:3]*0+hexc(c),tex(m,k)[...,3:]],-1)
    at.put('iris',iris(m,ir),*LAY['iris'])
    for k,t,c in(('lash','Eyelash',lash),('line','Eyeline',lash),('brow','Brow',brow)): at.put(k,dk(t,c),*LAY[k])
    at.put('mouth',tex(m,'FaceMouth'),*LAY['mouth']); at.put('white',tex(m,'EyeWhite'),*LAY['white'])
def joints(b): return {k:b[('J_Bip_C_'+k) if k in PAR and k[0] not in 'LR' or k in('Hips','Spine','Chest','UpperChest','Neck','Head') else 'J_Bip_'+k[0]+'_'+k[1:]] for k in BN}
def softR(p,cfun,R,k=.25): # keep the cross-section radius under R
    c=cfun(p.co); d=p.co-c; d[:,2]=0; r=np.linalg.norm(d,axis=1); m=R(p.co); r2=np.where(r>m,m+(r-m)*k,r); p.co=p.co+d*(r2/np.maximum(r,1e-6)-1)[:,None]
def phone(J,at,body,scr,mark): # in the right hand; only drawn when someone is using it
    c=J['RHand']+np.array([.010,-.024,.092]); hx,hy,hz=.036,.0045,.074; co=[];tri=[];uv=[];no=[]
    def quad(p,n,col):
        k=len(co); co.extend(p); no.extend([n]*4); uv.extend(pc(at,col,1).tolist()*4); q=np.array(p); f=np.cross(q[1]-q[0],q[2]-q[0]); tri.extend([[k,k+1,k+2],[k,k+2,k+3]] if f@np.array(n)>0 else [[k,k+2,k+1],[k,k+3,k+2]])
    for a in range(3):
        for s in(-1,1):
            n=np.zeros(3); n[a]=s; h=np.array([hx,hy,hz]); u,v_=[(1,2),(0,2),(0,1)][a]; P_=[]
            for i,j in((-1,-1),(1,-1),(1,1),(-1,1)): p=n*h; p=p.copy(); p[u]=i*h[u]; p[v_]=j*h[v_]; P_.append(c+p)
            quad(P_,n,body)
    P_=[c+np.array([i*.0325,-hy-.0006,j*.069]) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]; quad(P_,np.array([0,-1.,0]),scr)
    for q,w in((.045,.022),(.012,.026),(-.016,.018),(-.046,.024)): P_=[c+np.array([i*w-(.027-w),-hy-.0010,q+j*.008]) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]; quad(P_,np.array([0,-1.,0]),mark)
    p=P(np.array(co),np.array(no,float),np.array(uv),np.array(tri),{'RHand':np.ones(len(co))},{},'phone'); p.prop=1; return p
def finish(parts,hair,J,key,at,hk,ratios,flat):
    # flat: normals for the face and hair rounded off so the light falls softly
    hc=J['Head']+np.array([.01,.075,0])
    for p in parts+[hair]:
        w=(p.W.get('Head',np.zeros(len(p.co)))>.5)[:,None]; s=nrm((p.co-hc)*(np.array([1,.18,1]) if p is hair else np.array([1,.55,1]))); k=.75 if getattr(p,'lay_',0)==1 else 1 if getattr(p,'lay_',0)==2 else .86 if p is hair else 0; p.no=np.where(w,nrm(p.no*(1-k)+s*k),p.no)
    q_=[]; x,y,w,h=LAY['hair']; dot=np.array([(x+w*.75)/16,(y+h*.93)/16]) # the scalp under the hair takes the colour of the hair
    for p in parts:
        if 'Body_00' in p.mat and p.co[:,1].max()>J['Head'][1]+.02:
            hi,lo=clip(p,lambda c: c[:,1]-J['Head'][1]-.015)
            if hi: hi.uv[:]=dot; q_.append(hi)
            if lo: q_.append(lo)
        else: q_.append(p)
    parts=q_
    scale_head(parts+[hair],J,hk); pr=[p for p in parts if getattr(p,'prop',0)]; parts=[p for p in parts if not getattr(p,'prop',0)]; body=[p for p in parts if not getattr(p,'lay_',0)]; fc=[p for p in parts if getattr(p,'lay_',0)]
    B=join(body); F=join(fc); print(key,'body',len(B.tri),'face',len(F.tri),'hair',len(hair.tri)); L=[]
    for rb,rf,rh in ratios:
        q=[B if rb==1 else decimate(B,rb),F if rf==1 else decimate(F,rf),decimate(hair,rh)]; p=join(q+(pr if rb>.2 else [])); p.lay=np.zeros(len(p.co)); p.lay[len(p.co)-(sum(len(x.co) for x in pr) if rb>.2 else 0):]=127 if pr and rb>.2 else 0; L.append(p); print('  lod',[len(x.tri) for x in q],len(p.co))
    if len(sys.argv)<3: at.save(f'out/{key}.png',2048)
    at.save(f'out/{key}.webp',1024); n=export(f'out/{key}.bin',L,J,{'h':float(max(p.co[:,1].max() for p in L)),'ref':[float(np.median((at.a[int((y+.5)*at.n/16):int((y+h-.5)*at.n/16),int((x+.5)*at.n/16):int((x+w-.5)*at.n/16),:3]**2.2)@np.array([.3,.55,.15]))) for x,y,w,h in(LAY['hair'],LAY['top'],LAY['bot'])]}); print(key,'bytes',n); return L
