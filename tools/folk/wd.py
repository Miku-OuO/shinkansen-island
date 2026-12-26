from build import *
import build, os, pickle
U=32
LAY.clear(); LAY.update(faceF=(0,0,8,8),faceFo=(8,0,8,8),faceM=(16,0,8,8),faceMo=(24,0,8,8),dress=(0,8,6,6),hood=(6,8,6,6),sailor=(12,8,6,6),vest=(18,8,6,6),hairF=(24,8,4,8),hairM=(28,8,4,8),
 bot=(0,14,5,5),skirt=(5,14,5,5),skinF=(10,14,3,3),skinM=(13,14,3,3),irisF=(16,14,5,2.5),irisM=(16,16.5,5,2.5),mouthF=(21,14,2,2),mouthM=(21,16,2,2),whiteF=(23,14,1,2),whiteM=(23,16,1,2),shirt=(21,18,3,3),neck=(24,16,3,2),tie=(27,16,2,2),shoeF=(29,16,2,2),shoeS=(24,18,2,2),shoeM=(26,18,2,2),pal=(28,18,4,1),
 lashF=(0,19,7,2),lineF=(7,19,7,2),browF=(14,19,4,1),lashM=(0,21,7,2),lineM=(7,21,7,2),browM=(14,20,4,1),plain=(18,20,3,3),knit=(21,21,4,4),jacket=(0,23,6,6),fur=(25,20,4,4))
CH=dict(faceF=1,faceFo=1,faceM=1,faceMo=1,skinF=1,skinM=1,hairF=2,hairM=2,fur=2,dress=3,hood=3,sailor=3,plain=3,knit=3,jacket=3,bot=4,skirt=4); ALPHA=('lashF','lineF','browF','lashM','lineM','browM')
# swatches: 0-7 their own colour, 8-11 the colour of the top (dark .. light), 12-15 of the trousers
PAL=['#f4f6fb','#17181d','#d8b45a','#26272f','#b23a50','#8fa6c8','#eef3fb','#c9ccd4','#8f8f8f','#cecece','#e6e6e6','#ffffff','#8f8f8f','#cecece','#e6e6e6','#ffffff']
class At:
    def uv(s,k,uv):
        x,y,w,h=LAY[k]; e=.02; u=np.clip(uv,0,1); return np.stack([(x+e+u[:,0]*(w-2*e))/U,(y+e+u[:,1]*(h-2*e))/U],1)
at=At()
def pc(i,n): x,y,w,h=LAY['pal']; return np.zeros((n,2))+np.array([(x+w*(i+.5)/16)/U,(y+.5)/U])
def regions(uv):
    q=uv*U; r=np.full(len(uv),-1); K=list(LAY)
    for i,k in enumerate(K): x,y,w,h=LAY[k]; r[(q[:,0]>=x)&(q[:,0]<x+w)&(q[:,1]>=y)&(q[:,1]<y+h)]=i
    return r,K
def channel(uv):
    r,K=regions(uv); c=np.array([CH.get(k,0) for k in K]+[0])[r]; x,y,w,h=LAY['pal']; s=((uv[:,0]*U-x)/w*16).astype(int); p=r==K.index('pal'); return np.where(p,np.where(s>=12,4,np.where(s>=8,3,0)),c)
MODELS={}
def model(n):
    if n not in MODELS: ps,b=load(V+n+'.vrm'); MODELS[n]=(ps,joints(b))
    ps,J=MODELS[n]; return [p.copy() for p in ps],J
JF=model(S)[1]; JMN=None
ARM=lambda k: k[0] in 'LR' and not any(q in k for q in('Leg','Foot','Shoulder'))
def warpM(p,J): # clothes cut for a man, onto the common skeleton
    c=p.co; y=c[:,1]; z=c[:,2]; s=np.where(z<0,-1,1); a=sum([v for k,v in p.W.items() if ARM(k)],np.zeros(len(c))); a=np.clip(a,0,1)
    ky=[0,J['LFoot'][1],J['LLowerLeg'][1],J['LUpperLeg'][1],J['Hips'][1],J['Neck'][1],J['Head'][1]]; fy=[0,JF['LFoot'][1],JF['LLowerLeg'][1],JF['LUpperLeg'][1],JF['Hips'][1],JF['Neck'][1],JF['Head'][1]]
    ny=np.interp(y,ky,fy)+np.where(y>ky[-1],y-ky[-1],0); ax=lambda Q,t,k: np.interp(t,k,[Q['LFoot'][0]*0-.0,Q['LFoot'][0],Q['LLowerLeg'][0],Q['LUpperLeg'][0],Q['Hips'][0],Q['Neck'][0]+.02,Q['Head'][0]])
    leg=1-ss(J['LUpperLeg'][1]-.12,J['LUpperLeg'][1]-.02,y); zl=lambda Q,t,k: np.interp(t,k[:4],[abs(Q['LFoot'][2]),abs(Q['LFoot'][2]),abs(Q['LLowerLeg'][2]),abs(Q['LUpperLeg'][2])])
    x1=ax(JF,ny,fy)+(c[:,0]-ax(J,y,ky))/1.09; z1=s*np.maximum(0,(zl(JF,ny,fy)+(abs(z)-zl(J,y,ky))/1.09))*leg+z/1.14*(1-leg); T=np.stack([x1,ny,z1],1)
    kz=[0,abs(J['LUpperArm'][2]),abs(J['LLowerArm'][2]),abs(J['LHand'][2])]; fz=[0,abs(JF['LUpperArm'][2]),abs(JF['LLowerArm'][2]),abs(JF['LHand'][2])]; az=abs(z); nz=np.interp(az,kz,fz)+np.where(az>kz[-1],(az-kz[-1])/1.10,0)
    ca=lambda Q,k,i: np.interp(az if k is kz else nz,k,[Q['LUpperArm'][i],Q['LUpperArm'][i],Q['LLowerArm'][i],Q['LHand'][i]]); g=np.interp(az,kz,[1.10,1.10,1.13,1.10])
    A=np.stack([ca(JF,fz,0)+(c[:,0]-ca(J,kz,0))/g,ca(JF,fz,1)+(c[:,1]-ca(J,kz,1))/g,s*nz],1); p.co=T*(1-a[:,None])+A*a[:,None]; return p
def shift(p,J): # clothes from another girl's model: only the joints moved
    p.co=p.co+sum((JF[k]-J[k])*v[:,None] for k,v in p.W.items())/np.maximum(sum(p.W.values()),1e-6)[:,None]; return p
def torelhead(ps,J):
    for p in ps: p.co=p.co-J['Head']+JF['Head']
    return ps
def covered(ps,f,key,off=0): # what shows of the skin: hands, neck
    out=[]
    for p in mat(ps,'Body_00'):
        c=p.co[p.tri].mean(1); m=f(c)
        if m.any(): q=wmap(p.keep(m)); q.uv=at.uv(key,q.uv); q.co=q.co+q.no*off; out.append(q)
    return out
def skirtW(p,m,knee,hip):
    y=p.co[:,1]; z=p.co[:,2]; t=ss(hip+.06,hip-.10,y)*m; k=ss(knee+.05,knee-.07,y)*t*.85; r=ss(-.05,.05,z)
    for q in list(p.W): p.W[q]=p.W[q]*(1-t)
    for s,rr in(('L',1-r),('R',r)): p.W[s+'UpperLeg']=p.W.get(s+'UpperLeg',0)+(t-k)*rr; p.W[s+'LowerLeg']=p.W.get(s+'LowerLeg',0)+k*rr
def thinhands(parts,r=.42): # the fingers have more points than anybody will see
    return [decimate(p,r) if 'Body_00' in p.mat and len(p.co)>700 else p for p in parts]
def out(name,p,ratios,meta={}): # one part at three distances
    L=[p if r==1 else decimate(p,r) for r in ratios]; pickle.dump(dict(name=name,meta=meta,lods=[dict(co=q.co,no=q.no,uv=q.uv,tri=q.tri,W=q.W,bl=q.morph.get('blink')) for q in L]),open(f'out/p/{name}.pkl','wb')); print(name,[(len(q.co),len(q.tri)) for q in L],flush=True)
