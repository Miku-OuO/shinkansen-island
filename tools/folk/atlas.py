from wd import *
A=np.zeros((4096,4096,4)); A[...,3]=1; Q=4096//U
def put(k,im,norm=False):
    x,y,w,h=LAY[k]; W_,H_=int(w*Q),int(h*Q); im=np.clip(im,0,1).copy()
    if norm: g=(im[...,:3]@np.array([.3,.55,.15])); l=g**2.2; m=np.median(l[im[...,3]>.5]); l=np.clip(l*.62/m,0,1)**(1/2.2); im[...,:3]=l[...,None]
    if k in('dress','jacket','hood','sailor','vest','skirt','bot') and im[...,3].min()<.98: # the cloth goes on a little past its edge
        from PIL import ImageFilter
        a4=im[...,3]; c=im[...,:3].copy(); done=(a4>.6).astype(float); cc=c*done[...,None]
        for r_ in(3,8,20,50):
            bl=lambda q: np.asarray(Image.fromarray((np.clip(q,0,1)*255).astype('u1')).filter(ImageFilter.GaussianBlur(r_))).astype(float)/255
            w_=bl(done); col=np.stack([bl(cc[...,i]) for i in range(3)],-1)/np.maximum(w_,1e-3)[...,None]; n_=(done<.5)&(w_>.03); cc[n_]=np.clip(col[n_],0,1); done=np.where(n_,1,done)
        im[...,:3]=np.where(done[...,None]>.5,cc,c); im[...,3]=np.where(a4>.6,1,(bl(a4)>.05 if 0 else (np.asarray(Image.fromarray(((a4>.5)*255).astype('u1')).filter(ImageFilter.MaxFilter(25)))>128)).astype(float))
    I=Image.fromarray((im*255).astype('u1'),'RGBA'); a=np.asarray(I)
    if a[...,3].min()<250: p=a.astype(float); m=p[...,3:]/255; c=p[...,:3]; mean=(c*m).sum((0,1))/m.sum(); p[...,:3]=c*(m>.02)+mean*(m<=.02); I=Image.fromarray(p.astype('u1'),'RGBA')
    A[int(y*Q):int(y*Q)+H_,int(x*Q):int(x*Q)+W_]=np.asarray(I.resize((W_,H_),Image.LANCZOS)).astype(float)/255
G=['#6a6a6a','#a8a8a8','#d4d4d4','#ececec']
skF=lambda a: skin(a,(1,.995,.99),'#fff0e6',.24); skM=lambda a: skin(a,(1,1,1),'#ffe6d6',.12)
fF,fM=skF(tex(S,'_Face_00')),skM(tex(MN,'_Face_00')); put('faceF',fF); put('faceM',fM)
# older faces: soft lines painted where they belong on the head
def texpos(ps,n=1024):
    P_=np.full((n,n,3),np.nan)
    for p in ps:
        for t in p.tri:
            u=p.uv[t]*n; c=p.co[t]; lo=np.maximum(np.floor(u.min(0)).astype(int)-1,0); hi=np.minimum(np.ceil(u.max(0)).astype(int)+1,n-1)
            if (hi<=lo).any(): continue
            X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1)+.5,np.arange(lo[1],hi[1]+1)+.5); d=(u[1,0]-u[0,0])*(u[2,1]-u[0,1])-(u[2,0]-u[0,0])*(u[1,1]-u[0,1])
            if abs(d)<1e-9: continue
            b=((X-u[0,0])*(u[2,1]-u[0,1])-(u[2,0]-u[0,0])*(Y-u[0,1]))/d; g=((u[1,0]-u[0,0])*(Y-u[0,1])-(X-u[0,0])*(u[1,1]-u[0,1]))/d; a=1-b-g; m=(a>-.02)&(b>-.02)&(g>-.02); r=a[...,None]*c[0]+b[...,None]*c[1]+g[...,None]*c[2]; V_=P_[lo[1]:hi[1]+1,lo[0]:hi[0]+1]; V_[m]=r[m]
    return P_
def seg(p,a,b): a,b=np.array(a),np.array(b); d=b-a; q=p-a; t=np.clip((q@d)/(d@d),0,1); return np.linalg.norm(q-t[...,None]*d,axis=-1),t
def old(im,m,key,J):
    ps=[p for p in m if '_Face_00' in p.mat][:1]; ps=[p for p in m if p.mat.endswith('Face_00_SKIN') and len(p.co)>300]; P_=texpos(ps,1024); I=np.asarray(Image.fromarray((im*255).astype('u1'),'RGBA').resize((1024,1024),Image.LANCZOS)).astype(float)/255; eye=[p for p in m if 'EyeWhite' in p.mat][0].co; mo=[p for p in m if 'FaceMouth' in p.mat][0].co
    ey=(eye[:,1].min()+eye[:,1].max())/2; ez0,ez1=abs(eye[:,2]).min(),abs(eye[:,2]).max(); my=mo[mo[:,0]>mo[:,0].max()-.004][:,1].mean(); ok=~np.isnan(P_[...,0])&(P_[...,0]>0); q=np.stack([abs(P_[...,2]),P_[...,1]],-1); q=np.nan_to_num(q); w=np.zeros((1024,1024))
    def line(pts,wd,a):
        nonlocal w
        for i in range(len(pts)-1): d,t=seg(q,pts[i],pts[i+1]); w=np.maximum(w,np.exp(-(d/wd)**2)*a)
    cx=(ez0+ez1)/2
    line([(.0185,my+.022),(.0225,my+.013),(.0240,my+.004)],.0016,.30); line([(.0185,my+.022),(.0225,my+.013),(.0240,my+.004)],.0040,.16) # beside the nose down to the mouth
    line([(ez0+.004,ey-.0185),(cx,ey-.0225),(ez1-.012,ey-.0195)],.0030,.22) # under the eyes
    for k in(0,1): line([(ez1+.004,ey+.002+k*.004),(ez1+.010,ey+.003+k*.0075)],.0008,.22)
    line([(0,ey+.055),(.016,ey+.0562),(.030,ey+.0535)],.0010,.16)
    w=np.asarray(Image.fromarray((w*ok*255).astype('u1')).resize(im.shape[1::-1],Image.LANCZOS)).astype(float)/255; o=im.copy(); o[...,:3]=im[...,:3]*(1-w[...,None]*np.array([.30,.44,.44])); return o
mF,J1=model(S); mM,J2=model(MN); put('faceFo',old(fF,mF,'F',J1)); put('faceMo',old(fM,mM,'M',J2))
put('dress',ramp(tex(S,'Tops'),G,.45,.97),1); put('jacket',ramp(tex(S,'Tops'),G,.45,.97),1); put('hood',ramp(tex(MN,'Tops'),G,.35,.95),1); vt=tex('Sakurada_Fumiriya','Tops'); kn=ramp(vt,G,.02,.30); put('sailor',kn); x,y,w,h=LAY['sailor']; q_=A[int((y+3)*Q):int((y+5.2)*Q),int((x+1)*Q):int((x+5)*Q),:3]; m_=np.median(q_[...,0]**2.2); A[int(y*Q):int((y+h)*Q),int(x*Q):int((x+w)*Q),:3]=np.clip(A[int(y*Q):int((y+h)*Q),int(x*Q):int((x+w)*Q),:3]**2.2*.62/m_,0,1)**(1/2.2); put('vest',vt); put('bot',ramp(tex(MN,'Bottoms'),G,0,.24),1); put('skirt',ramp(tex(SH,'Bottoms'),G,.0,.5),1)
put('skinF',skF(tex(S,'Body_00'))); put('skinM',skM(tex(MN,'Body_00')))
def hs(m,k,lo,hi): h=tex(m,k); h=np.concatenate([h,h[:,:int(h.shape[1]*.6)]],1); return ramp(h,['#4a4a4a','#8e8e8e','#c4c4c4','#ffffff'],lo,hi)
put('hairF',hs(SH,'_Hair_00_HAIR_01',.1,1),1); put('hairM',hs(MN,'_Hair_00_HAIR',0,.36),1)
dk=lambda im,c: np.concatenate([im[...,:3]*0+hexc(c),im[...,3:]],-1)
for s,m,ir,la,br in(('F',S,['#2a1a18','#4e3028','#8e5c42','#c98e62','#f2cfa0'],'#33211f','#5e443a'),('M',MN,['#1b1412','#3a2a22','#6e4c34','#a87a50','#d9b080'],'#2a1e1c','#33282a')):
    put('iris'+s,iris(m,ir)); put('lash'+s,dk(tex(m,'Eyelash'),la)); put('line'+s,dk(tex(m,'Eyeline'),la)); put('brow'+s,dk(tex(m,'Brow'),br)); put('mouth'+s,tex(m,'FaceMouth')); put('white'+s,tex(m,'EyeWhite'))
put('shirt',ramp(tex(SH,'Tops')[:1024],['#a9b2cc','#dfe4f0','#ffffff'],.35,.95)); put('neck',tex(SH,'AccessoryNeck')); put('tie',ramp(tex('Sakurada_Fumiriya','AccessoryNeck'),['#1b2233','#33415f','#51638a'],0,.8)); put('shoeF',ramp(tex(S,'Shoes'),['#2a2320','#4a3b34','#66544a'],.3,.95)); put('shoeS',ramp(tex(SH,'Shoes'),['#1a1614','#3a2d28','#5a463c'],0,.8)); put('shoeM',ramp(tex(MN,'Shoes'),['#b9bcc4','#eceef1','#ffffff'],.2,.7))
n=512; Y,X=np.mgrid[0:n,0:n]/n; one=lambda g: np.dstack([np.repeat(g[...,None],3,2),np.ones((n,n))]); put('plain',one(.81+.02*np.sin(X*40+np.sin(Y*22)*2)*np.sin(Y*31))); put('knit',one(.80+.045*np.sign(np.sin(X*2*np.pi*22))+.02*np.sin(Y*2*np.pi*40))); r_=np.random.RandomState(3); fu=sum(np.sin(X*2*np.pi*a+b)*np.sin(Y*2*np.pi*c+d) for a,b,c,d in zip(r_.randint(4,16,14),r_.rand(14)*6,r_.randint(4,16,14),r_.rand(14)*6))/14; put('fur',one(.78+.30*np.clip(fu*2,-1,1)))
x,y,w,h=LAY['pal']
for i,c in enumerate(PAL): A[int(y*Q):int((y+1)*Q),int((x+w*i/16)*Q):int((x+w*(i+1)/16)*Q),:3]=hexc(c)
I=Image.fromarray((np.clip(A,0,1)*255).astype('u1'),'RGBA').resize((2048,2048),Image.LANCZOS); I.save('out/folk.webp',quality=86,exact=True); I.save('out/folk.png'); print(os.path.getsize('out/folk.webp'))
