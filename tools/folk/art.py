# new paint on the same map: clear eyes, lashes, brows, warm faces, hair with a gradient
import os,sys
from wd import *
if os.path.exists('/tmp/A.npy'): src=open('atlas.py').read(); exec(src[:src.index("G=['#6a6a6a'")]); A[:]=np.load('/tmp/A.npy')
else: src=open('atlas.py').read(); exec(src[:src.index("I=Image.fromarray((np.clip(A,0,1)")]); np.save('/tmp/A.npy',A.astype('f4'))
from PIL import ImageDraw, ImageFilter
def blurg(a,r): return np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype('u1')).filter(ImageFilter.GaussianBlur(r))).astype(float)/255
def cell(k): x,y,w,h=LAY[k]; return int(x*Q),int(y*Q),int(w*Q),int(h*Q)
def eyeart(m,cols,man=False): # the drawn eye anew, in the place of the old one
    a=tex(m,'EyeIris'); al0=a[...,3]; H,W=1280,2560; o=np.zeros((H,W,4)); H0,W0=al0.shape; C=[hexc(c) for c in cols] # line, top, middle, low, glow
    for s in(0,1):
        m_=al0[:,:W0//2]>.5 if s==0 else al0[:,W0//2:]>.5; ys,xs=np.nonzero(m_); k=H/H0; cy,cx,ry,rx=ys.mean()*k,(xs.mean()+(0 if s==0 else W0//2))*k,(ys.max()-ys.min())/2*k,(xs.max()-xs.min())/2*k; Y,X=np.mgrid[0:H,0:W]; u=(X-cx)/rx; v=(Y-cy)/ry; r=np.hypot(u,v)
        t=np.clip((v+.95)/1.8,0,1)[...,None]; c=np.where(t<.5,C[1]*(1-t*2)+C[2]*t*2,C[2]*(2-t*2)+C[3]*(t*2-1))
        g=np.exp(-((u/.60)**2+((v-.56)/.34)**2)*1.5)[...,None]; c=c*(1-g*.85)+C[4]*g*.85
        ang=np.arctan2(v,u); ray=(.5+.5*np.sin(ang*26+np.sin(ang*7)*2))*ss(.35,.6,r)*ss(.92,.75,r)*ss(-.2,.4,v); c=c*(1+.14*ray[...,None])
        p=ss(.40,.33,np.hypot(u/.92,(v+.02)/1.12))[...,None]; c=c*(1-p)+(C[0]*.55)*p; q=(ss(.80,.90,r)*(.95-.35*ss(.2,.9,v)))[...,None]; c=c*(1-q)+C[0]*q; tp=(ss(-.10,-.62,v)*.72)[...,None]; c=c*(1-tp)+C[0]*.8*tp
        for hx,hy,rx_,ry_,ha in((-.34,-.40,.25,.30,1),(.38,.42,.12,.13,.9),(.30,-.52,.09,.10,.55)): h=(ss(1.08,.92,np.hypot((u-hx)/rx_,(v-hy)/ry_))*ha)[...,None]; c=c*(1-h)+h
        m1=ss(1.0,.975,r); o[...,:3]=np.where((r<1.15)[...,None],c,o[...,:3]); o[...,3]=np.maximum(o[...,3],m1)
    return np.clip(o,0,1)
put('irisF',eyeart(S,['#24141a','#43242a','#7c463a','#b9785a','#f3cfa6'])); put('irisM',eyeart(MN,['#161218','#2a2228','#573a30','#946650','#e6c6a6']))
# lashes and lid lines: deep warm brown, a touch thicker
def thick(k,m,name,col,r):
    a=tex(m,name); al=Image.fromarray((a[...,3]*255).astype('u1')); al=al.resize((al.size[0]*2,al.size[1]*2),Image.LANCZOS); 
    if r: al=al.filter(ImageFilter.MaxFilter(r))
    al=np.asarray(al.filter(ImageFilter.GaussianBlur(1.2))).astype(float)/255; o=np.zeros(al.shape+(4,)); o[...,:3]=hexc(col); o[...,3]=ss(.25,.75,al); put(k,o)
thick('lashF',S,'Eyelash','#3a1c22',5); thick('lineF',S,'Eyeline','#3a1c22',5); thick('browF',S,'Brow','#6b4238',5); thick('lashM',MN,'Eyelash','#241a24',3); thick('lineM',MN,'Eyeline','#241a24',5); thick('browM',MN,'Brow','#3a2a2c',7)
# faces: clean warm skin, blush, the shade the fringe throws, a soft lip
for k,f in(('faceF',1),('faceM',0),('faceFo',1),('faceMo',0)):
    x,y,w,h=cell(k); c=A[y:y+h,x:x+w,:3]; V,U_=np.mgrid[0:h,0:w]/h; L=c.max(-1,keepdims=True); base=np.array([1.0,.905,.845]) if f else np.array([1.0,.890,.820]); d=c/np.maximum(np.stack([blurg(c[...,i],90) for i in range(3)],-1),.05); d=np.clip(d,0,1.04); mk=(ss(.62,.50,np.hypot((U_-.5)/.80,(V-.62)/.72)))[...,None]; n_=base*d; c=c*(1-mk*.75)+n_*mk*.75
    for cx in(.30,.70) if f else(.31,.69): b=np.exp(-(((U_-cx)/.070)**2+((V-.655)/.034)**2)); c=c*(1-(b*(.55 if f else .28))[...,None]*np.array([.02,.30,.28]))
    sh=(ss(.50,.36,V)*ss(.20,.34,V)*ss(.44,.30,abs(U_-.5)))[...,None]; c=c*(1-sh*np.array([.03,.10,.11])*(.8 if k in('faceF','faceM') else 0)); A[y:y+h,x:x+w,:3]=np.clip(c,0,1)
# men: a shorter, softer mouth with a hint of a smile
for k in('faceM','faceMo'):
    x,y,w,h=cell(k); c=A[y:y+h,x:x+w,:3]; V,U_=np.mgrid[0:h,0:w]/h; print(k,'mouth',[(round(float(v0),3),c[int(v0*h),w//2].round(2).tolist()) for v0 in np.arange(.735,.785,.006)])
    m=(ss(.735,.745,V)*ss(.782,.772,V)*ss(.36,.38,U_)*ss(.64,.62,U_))[...,None]; ref=np.stack([np.interp(V[:,0],[.733,.784],[np.median(c[int(.733*h),int(.42*w):int(.58*w),i]),np.median(c[int(.784*h),int(.42*w):int(.58*w),i])]) for i in range(3)],-1)[:,None,:]; c=c*(1-m)+ref*m
    t=(U_-.5)/.066; vy=.7575-.0050*t*t+.0018*np.cos(t*5); wd=.0021*np.sqrt(np.clip(1.02-t*t,0,1)); L=(np.exp(-((V-vy)/np.maximum(wd,1e-4))**2)*(abs(t)<1))[...,None]; c=c*(1-L*.85)+np.array([.56,.24,.20])*L*.85
    lip=(np.exp(-((V-.7685)/.0045)**2)*np.exp(-(t/.55)**2)*.30)[...,None]; c=c*(1-lip*np.array([.04,.22,.22])); A[y:y+h,x:x+w,:3]=np.clip(c,0,1)
# hair: deeper at the root, lighter at the tips, strands kept
for k in('hairF','hairM'):
    x,y,w,h=cell(k); c=A[y:y+h,x:x+w,:3]; g=c.mean(-1); V=np.mgrid[0:h,0:w][0]/h; lo=blurg(g,60); st=np.clip(g/np.maximum(lo,.05),.6,1.3); m=.665; g=m*(1+(st-1)*1.05)*np.interp(V,[0,.25,.75,1],[.90,1.0,1.06,1.10]); A[y:y+h,x:x+w,:3]=np.clip(g,0,1)[...,None]
exec(open('garbart.py').read())
I=Image.fromarray((np.clip(A,0,1)*255).astype('u1'),'RGBA'); I.save('/home/claude/ani/g/folk/folk.webp',quality=92,exact=True,method=2); I.resize((1400,1400),Image.LANCZOS).save('/tmp/a.png'); print('ok')
