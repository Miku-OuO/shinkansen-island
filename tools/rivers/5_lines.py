import numpy as np,pickle,shapely,time
from scipy.ndimage import uniform_filter1d
T0=time.time(); G=np.load('graph.npz'); N=int(G['N']); x,y,d,pre,U=G['x'],G['y'],G['d'],G['pre'][:int(G['N'])],G['U'][:int(G['N'])]
TH=[5,10,20,40,80,160,400,1000]
cl=np.searchsorted(TH,U,side='right')-1; keep=cl>=0; idx=np.nonzero(keep)[0]
hasp=(pre>=0)&(pre<N); ch=np.zeros(N,int); np.add.at(ch,pre[keep&hasp],1)
# a chain begins at a leaf, below a junction, or where the class goes up
par=np.where(hasp,pre,-1); par=par.tolist(); cls=cl.tolist(); chl=ch.tolist()
only={} 
start=[i for i in idx.tolist() if chl[i]!=1]; child=np.full(N,-1); k=idx[hasp[idx]]; child[pre[k]]=k
one=idx[ch[idx]==1]; start+=one[cl[child[one]]!=cl[one]].tolist()
out=[]
for s in start:
    c=cls[s]; L=[s]; i=par[s]
    while i>=0:
        L.append(i)
        if chl[i]!=1 or cls[i]!=c: break
        i=par[i]
    if len(L)<2: continue
    L=np.array(L); X=np.c_[x[L],y[L]].astype(float)+.5; w=2*d[L]*31
    if len(L)>5: S=np.c_[uniform_filter1d(X[:,0],5,mode='nearest'),uniform_filter1d(X[:,1],5,mode='nearest')]; S[0]=X[0];S[-1]=X[-1];X=S
    out.append((c,X*8,float(U[L[0]]),float(np.median(w))))
print(round(time.time()-T0),len(out),[sum(o[0]==c for o in out) for c in range(8)])
pickle.dump(out,open('chains.pkl','wb'))
