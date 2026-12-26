import sys; sys.argv=['x']
from hair import *
NV,WH,GO,DK,RD,LT,BK,GL=9,0,2,8,4,10,1,5
parts=[]
def button(c,n,r,col,h=.4,seg=8): # a button
    n=nrm(np.array(n)); a=nrm(np.cross(n,[0,1,.01])); b_=np.cross(a,n); P0=[c+n*r*h]; 
    for rr,hh in((.7,.75),(1,.0)): P0+=[c+(a*np.cos(t)+b_*np.sin(t))*r*rr+n*r*h*hh for t in np.arange(seg)*2*np.pi/seg]
    t=[]; 
    for i in range(seg): j=(i+1)%seg; t+=[[0,1+i,1+j],[1+i,1+seg+i,1+seg+j],[1+i,1+seg+j,1+j]]
    P0=np.array(P0); t=np.array(t); g=P(P0,vnorm(P0,t),pc(col,len(P0)),t,{},{}); 
    if (g.no@n).mean()<0: g.tri=g.tri[:,::-1]; g.no=-g.no
    g.W={'Head':np.ones(len(g.co))}; return g
# hair: fringe and side locks, gathered in a low bun
hair=strands(S,'hairF',base)
def bunch(c,r,sq,uvk=.3): # a twisted knot
    U,Vn=28,12; R=[]; uu=[]
    for i in range(Vn+1):
        ph=np.pi*i/Vn; row=[]; ur=[]
        for j in range(U+1): th=2*np.pi*j/U; g=1+.085*np.sin(3*th+5.5*ph)*np.sin(ph); d=np.array([-np.cos(ph)*sq,np.sin(ph)*np.sin(th),np.sin(ph)*np.cos(th)]); row.append(c+d*r*g); ur.append([.12+.5*(((3*th+5.5*ph)/(2*np.pi))%1)*.35,.30+.35*i/Vn])
        R.append(row); uu.append(ur)
    g=grid(np.array(R),np.array(uu),'Head',''); 
    if ((g.co-c)*g.no).sum(1).mean()<0: g.tri=g.tri[:,::-1]; g.no=-g.no
    g.uv=at.uv('hairF',g.uv); return g
bn=bunch(np.array([-.122,1.452,0]),.047,.72); hair=join([hair,bn])
rg=[]; # a small ribbon round the knot
for tt in np.linspace(0,2*np.pi,25): rg.append([np.array([-.096+dx,1.452+np.cos(tt)*.034,np.sin(tt)*.034]) for dx in(-.006,.008)])
g=grid(np.array(rg),np.zeros((25,2,2)),'Head',''); g.uv=pc(RD,len(g.co)); parts.append(g)
# cap
def ring(prof,cols,seg=36,tilt=-.10,c=np.array([-.008,1.592,0]),ex=1.07): # profile of (radius, height); one colour for each step
    out=[]; ca,sa=np.cos(tilt),np.sin(tilt)
    for k_,col in enumerate(cols):
        R=[]
        for th in np.linspace(0,2*np.pi,seg+1):
            row=[]
            for (r,hh,*f) in(prof[k_],prof[k_+1]): up=(f[0] if f else 0)*max(0,np.cos(th))**2; p=np.array([np.cos(th)*r*ex,hh+up,np.sin(th)*r]); row.append(c+np.array([p[0]*ca-p[1]*sa,p[0]*sa+p[1]*ca,p[2]]))
            R.append(row)
        g=grid(np.array(R),np.zeros((seg+1,2,2)),'Head',''); 
        if ((g.co-(c-np.array([0,.02,0])))*g.no).sum(1).mean()<0: g.tri=g.tri[:,::-1]; g.no=-g.no
        g.uv=pc(col,len(g.co)); g.lay_=0; out.append(g)
    return out
prof=[(.113,.0),(.1145,.006),(.1145,.010),(.1150,.026),(.1150,.030),(.1155,.034),(.1335,.055,.012),(.131,.062,.014),(.104,.070,.012),(.05,.075,.006),(.001,.077,.004)]
cap=ring(prof,[DK,GO,DK,GO,DK,NV,RD,NV,NV,NV]); 
cp=join(cap); cp.no=vnorm(cp.co,cp.tri); cp.no=np.where((cp.no*(cp.co-np.array([-.008,1.56,0]))).sum(1,keepdims=True)<0,-cp.no,cp.no); parts.append(cp)
R=[] # peak
for th in np.linspace(-1.12,1.12,21):
    row=[]
    for q in np.linspace(0,1,5): e=np.cos(th/1.12*np.pi/2)**.7; r=.1150+.052*q*e; p=np.array([np.cos(th)*r*1.07,.004-.024*q*e-.010*(q*e)**2,np.sin(th)*r]); ca,sa=np.cos(-.10),np.sin(-.10); row.append(np.array([-.008,1.592,0])+np.array([p[0]*ca-p[1]*sa,p[0]*sa+p[1]*ca,p[2]]))
    R.append(row)
pk=grid(np.array(R),np.zeros((21,5,2)),'Head',''); 
if pk.no[:,1].mean()<0: pk.tri=pk.tri[:,::-1]; pk.no=-pk.no
pk.uv=pc(BK,len(pk.co)); parts.append(pk)
bd=button(np.array([.118,1.601,0]),[1,.1,0],.012,GO,.35,10); bd.W={'Head':np.ones(len(bd.co))}; parts.append(bd)
# hair hidden by the cap goes
def incap(c): d=c-np.array([-.008,1.592,0]); ca,sa=np.cos(.10),np.sin(.10); h=d[:,0]*sa+d[:,1]*ca; return -(h-.012)
hair2=clip(hair,incap)[0]; hr=hair2; yy=ss(1.56,1.60,hr.co[:,1]); rr=np.hypot(hr.co[:,0]+.008,hr.co[:,2]*1.0); mx=.110; f=np.where(rr>mx,mx/rr,1); hr.co[:,0]=(hr.co[:,0]+.008)*(1+(f-1)*yy)-.008; hr.co[:,2]*=1+(f-1)*yy
hr=soft(hr) if 0 else hr; s=nrm((hr.co-HC)*np.array([1,.18,1])); hr.no=nrm(hr.no*.14+s*.86); sc=scalp()
for p in parts+[hr,sc]: p.W={'Head':np.ones(len(p.co))}; p.morph={}
h=join([hr,sc]+parts); q=len(h.tri); out('h_staff',h,[min(1,4600/q),1300/q,260/q])
