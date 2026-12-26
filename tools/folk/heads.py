from wd import *
which=sys.argv[1:]
FACEK=[('FaceMouth','mouth'),('EyeWhite','white'),('Eyeline','line'),('Eyelash','lash'),('Brow','brow'),('EyeIris','iris'),('Face_00_SKIN','face')]
def base(mix,sex): # a face mixed from the sample faces: every model of one kind has the same points
    k0=list(mix)[0]; ps0,J0=model(k0); P0=[p for p in ps0 if any(a in p.mat for a,_ in FACEK)]; torelhead(P0,J0); w0=sum(mix.values()); acc=[p.co*mix[k0]/w0 for p in P0]
    for k,w in list(mix.items())[1:]:
        ps,J=model(k); Q=torelhead([p for p in ps if any(a in p.mat for a,_ in FACEK)],J)
        for i,q in enumerate(Q):
            if len(q.co)==len(P0[i].co): acc[i]=acc[i]+q.co*w/w0
            else: acc[i]=acc[i]+P0[i].co*w/w0
    for p,a in zip(P0,acc): p.co=a
    sc=[p for p in ps0 if 'Body_00' in p.mat and p.co[:,1].min()>J0['Head'][1]-.0]; torelhead(sc,J0); return P0,sc
def warp(ps,fn):
    for p in ps:
        c=p.co.copy(); p.co=fn(c)
        for m in ('EYE_Close','MTH_Fun','MTH_Joy','BRW_Fun','BRW_Sorrow','BRW_Joy','EYE_Joy','MTH_Down','MTH_Up','MTH_A','EYE_Natural'):
            if m in p.morph: p.morph[m]=fn(c+p.morph[m])-p.co
def shape(jaw=0,chin=0,cheek=0,eye=0,eyew=0,nose=0,long=0,sag=0,kid=0,wide=0):
    hy=JF['Head'][1]
    def f(c):
        c=c.copy(); y=c[:,1]-hy; x=c[:,0]; z=c[:,2]; fr=ss(-.02,.05,x); lo=1-ss(-.005,.050,y) # y: chin about -.03, mouth +.005, eyes +.055
        c[:,2]*=1+fr*(jaw*lo*ss(.0,.035,abs(z))+cheek*np.exp(-((y-.022)/.018)**2)*ss(.01,.05,abs(z)))+wide
        c[:,1]+=fr*(-chin*lo*np.exp(-(z/.030)**2)*(1-ss(-.02,.0,y))) - fr*sag*np.exp(-((abs(z)-.042)/.014)**2-((y+.002)/.018)**2)
        ex,ez=.0,.036; d=np.exp(-(((abs(z)-ez)/.026)**2+((y-.056)/.022)**2)**2)*fr; c[:,1]+=(y-.053)*eye*d; c[:,2]+=np.sign(z)*(abs(z)-ez)*eyew*d
        c[:,0]+=nose*np.exp(-(z/.008)**2-((y-.030)/.010)**2)*fr
        c[:,1]+=fr*long*(y-.055)*ss(.055,.0,y)
        return c
    return f
def build_face(ps,mix,key,tex_,op=0):
    parts=[]
    for p in ps:
        k=[b for a,b in FACEK if a in p.mat][0]; wmap(p); p.W={'Head':np.ones(len(p.co))}
        cl=p.morph.get('EYE_Close',np.zeros_like(p.co))
        for m,w in mix.items():
            if m in p.morph: p.co=p.co+p.morph[m]*w
        if op: p.co=p.co+cl*op; cl=cl*(1-op)
        if k in('line','lash'): p.co[:,0]+=.0006
        p.morph={'blink':cl,'talk':p.morph.get('MTH_A',np.zeros_like(p.co))}; p.uv=at.uv(tex_ if k=='face' else k+key,p.uv); p.lay_=1 if k=='face' else 2; parts.append(p)
    return parts
def finish_head(name,parts,scalp,key,r):
    hc=JF['Head']+np.array([.01,.075,0])
    for p in parts: s=nrm((p.co-hc)*np.array([1,.55,1])); k=.75 if p.lay_==1 else 1; p.no=nrm(p.no*(1-k)+s*k)
    for p in scalp: p.W={'Head':np.ones(len(p.co))}; p.uv=at.uv('skin'+key,p.uv); s=nrm(p.co-hc); p.co=p.co-s*(0 if name=='zz' else .0045*ss(.060,.025,p.co[:,0])*ss(JF['Head'][1]+.03,JF['Head'][1]+.06,p.co[:,1]))[:,None] if 1 else p.co; p.no=nrm(p.no*.3+s*.7); p.morph={'blink':np.zeros_like(p.co),'talk':np.zeros_like(p.co)}
    skinp=[p for p in parts if p.lay_==1]; rest=[p for p in parts if p.lay_==2]; B=join(skinp+scalp); E_=join(rest)
    L=[]
    for q in r: p=join([B if q[0]==1 else decimate(B,q[0]),E_ if q[1]==1 else decimate(E_,q[1])]); L.append(p)
    pickle.dump(dict(name=name,meta={},lods=[dict(co=q.co,no=q.no,uv=q.uv,tri=q.tri,W=q.W,bl=q.morph.get('blink'),mo=q.morph.get('talk')) for q in L]),open(f'out/p/{name}.pkl','wb')); print(name,[(len(q.co),len(q.tri)) for q in L],flush=True)
SI,VT,VV,VC,SB,FU='Sendagaya_Shino','Vita','Vivi','Victoria_Rubin','Sendagaya_Shibu','Sakurada_Fumiriya'
R=[(1,1),(.40,.30),(.12,.08)]
H={ # sex key, models, shape, expression, texture, eyes a little closed
 'hf1':('F',{SI:1},dict(),{'MTH_Fun':.6,'BRW_Fun':.4},'faceF',0),
 'hs':('F',{S:1},dict(),{'MTH_Fun':.75,'BRW_Fun':.55,'EYE_Joy':.06},'faceF',0),
 'hf2':('F',{VT:1,SB:.4},dict(jaw=.05,cheek=.03,eye=-.05,nose=-.001),{'MTH_Fun':.4,'BRW_Joy':.2},'faceF',.03),
 'hf3':('F',{VC:1,SI:.3},dict(chin=.002,eye=-.10,eyew=.03,long=.05),{'MTH_Fun':.3},'faceF',.07),
 'hfo':('F',{VC:.6,SI:.6},dict(jaw=.07,sag=.003,eye=-.14,cheek=.03,nose=.001),{'MTH_Fun':.95,'BRW_Sorrow':.65,'BRW_Joy':.5},'faceFo',.18),
 'hk1':('F',{VV:1},dict(kid=1,jaw=.05,cheek=.07,long=-.10,eye=.05,eyew=.03),{'MTH_Fun':.7,'BRW_Joy':.5},'faceF',0),
 'hk2':('F',{VV:.6,SB:.6},dict(kid=1,jaw=.09,cheek=.08,long=-.10,eye=-.02,eyew=.02,nose=-.001),{'MTH_Fun':.4,'BRW_Fun':.4},'faceF',.03),
 'hm1':('M',{MN:1},dict(),{'MTH_Fun':.55,'BRW_Fun':.35},'faceM',0),
 'hm2':('M',{MN:1},dict(jaw=.09,chin=.002,eye=-.10,nose=.0015,cheek=.02),{'MTH_Fun':.3},'faceM',.08),
 'hm3':('M',{FU:1},dict(long=.05,jaw=.02,eyew=.04),{'MTH_Fun':.4,'BRW_Joy':.3},'faceM',.04),
 'hmo':('M',{MN:.5,FU:0.0001},dict(jaw=.08,sag=.003,eye=-.16,cheek=.02,nose=.002,chin=.001),{'MTH_Fun':.95,'BRW_Sorrow':.6,'BRW_Joy':.35},'faceMo',.16)}
for n in ((which or H) if __name__=='__main__' else ()):
    k,m,sh,ex,tx_,op=H[n]; ps,sc=base(m,k); f=shape(**sh); warp(ps,f); finish_head(n,build_face(ps,ex,k,tx_,op),sc,k,R)
