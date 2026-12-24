# Omagari: the Akita line really does turn back on itself here (a switchback), but the stop lay 150 m short of the platforms and the
# track ended 76 m past it, less than half a train. The line now runs straight down the gap between the two Shinkansen platforms, the
# stop is at their centre, and the track goes on 150 m past it and comes back along the very same metres. RAIL.akita.sw = the control
# points [stop, end of the track, stop on the way back]: index.html's build() cuts that loop out of a train's path and the train leaves
# tail first (three3d.js). Heights, ground types and the stations beyond move along with the longer line.
# python3 tools/omagari_line.py [--write]   (once)
import sys,os,re,json,base64,math
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from tokyo_geo import densify,kmarr
import numpy as np
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ST=.025
html=open(ROOT+'/index.html',encoding='utf8').read(); RAIL=json.loads(re.search(r'const RAIL=(\{.*?\});\n',html,re.S)[1]); ln=RAIL['akita']; xy=ln['xy']
assert 'sw' not in ln and [s for s in ln['st'] if s[0]=='大曲'][0][2]==132,'already done'
o=xy[132]; kx=111320*math.cos(math.radians(o[1])); ky=110574; th=math.atan2(-.76,.65); U=(math.cos(th),math.sin(th)); N=(-U[1],U[0])
P=lambda s,w:[round(o[0]+(U[0]*s+N[0]*w)/kx,7),round(o[1]+(U[1]*s+N[1]*w)/ky,7)]
sw=lambda p:(lambda x,y:(x*U[0]+y*U[1],x*N[0]+y*N[1]))((p[0]-o[0])*kx,(p[1]-o[1])*ky)
W,S,E=6.6,150,300              # the gap between the platforms, the platform centre, the end of the track (metres along the platform)
e=sw(xy[134]); sl=(e[1]-W)/(-100-e[0])   # the way out to Akita: straight on toward the next surveyed point
out=lambda s:W+(sl*(-s-100) if s<-200 else sl*(-s)**2/400 if s<0 else 0)
inc=[P(-120,W+.25),P(0,W),P(75,W),P(S,W)]; back=[P(S,W),P(75,W),P(0,W),P(-100,out(-100)),P(-200,out(-200)),P(-300,out(-300)),P(-500,out(-500)),P(-900,out(-900)),P(-1800,out(-1800))]
print('surveyed points (along, beside):',[(i,[round(v) for v in sw(xy[i])]) for i in range(127,138)])
nxy=xy[:132]+inc+[P((S+E)/2,W),P(E,W),P((S+E)/2,W)]+back+xy[134:]; iS=135; iA=137; iR=139; dn=len(nxy)-len(xy)
d0,n0=densify(xy); K0=kmarr(d0); d1,n1=densify(nxy); K1=kmarr(d1); D=K1[-1]-K0[-1]
st=[[s[0],s[1],iS if s[2]==132 else s[2]+dn if s[2]>132 else s[2]] for s in ln['st']]
T=json.load(open(ROOT+'/track.json')); L=T['lines']['akita']; z=np.frombuffer(base64.b64decode(L['z']),'<i2').astype(float); t=np.frombuffer(base64.b64decode(L['t']),np.uint8)
n=int(math.ceil(K1[-1]/ST))+1; km=np.arange(n)*ST; kI=K1[n1[131]]; kO=K1[n1[iR+4]]   # last old point before, 200 m on the way out
f=np.where(km<=kI,km,np.where(km>=kO,km-D,0))/ST; nz=np.interp(np.clip(f,0,len(z)-1),np.arange(len(z)),z); nt=t[np.clip(np.round(f),0,len(t)-1).astype(int)].copy()
mid=(km>kI)&(km<kO); zI=np.interp(kI/ST,np.arange(len(z)),z); zO=np.interp((kO-D)/ST,np.arange(len(z)),z); LV=285.   # level along the platforms, easing into both ways
kA=K1[n1[132]]; kB=K1[n1[iR+2]]; nz[mid]=np.interp(km[mid],[kI,kA,kB,kO],[zI,LV,LV,zO]); nt[mid]=0; nz=np.round(nz).astype('<i2')
print('length %.3f -> %.3f km (%+.0f m), samples %d -> %d, stop %.3f, end of track %.3f, back %.3f'%(K0[-1],K1[-1],D*1000,len(z),n,K1[n1[iS]],K1[n1[iA]],K1[n1[iR]]))
a=int(kI/ST)-6; b=int(kO/ST)+8; print('heights',nz[a:b].tolist(),'types',set(nt[a:b].tolist())); g=abs(np.diff(nz))/250*1000; g0=abs(np.diff(z))/250*1000; print('steepest here %.0f permille, before %.0f'%(g[a:b].max(),g0[a:b].max()))
SM=json.load(open(ROOT+'/stmeta.json'))
for Q in (T['stations'],SM):
  for q in Q:
    if q[0]=='akita':
      i=min(n-1,round(K1[n1[[s for s in st if s[0]==q[1]][0][2]]]/ST)); print(q[1],q[2],'->',i) if q[2]!=i and Q is SM else 0; q[2]=i
if '--write' in sys.argv:
  J=lambda v:json.dumps(v,ensure_ascii=False,separators=(',',':')); i=html.index('"akita":{"n"'); a=html.index('"xy":',i)+5; b=html.index(']]',a)+2; assert json.loads(html[a:b])==xy
  s0=html.index('"st":',b)+5; s1=html.index(']]',s0)+2; assert json.loads(html[s0:s1])==ln['st']
  html=html[:a]+J(nxy)+html[b:s0]+J(st)+',"sw":'+J([iS,iA,iR])+html[s1:]; open(ROOT+'/index.html','w',encoding='utf8').write(html)
  L['n']=n; L['z']=base64.b64encode(nz.tobytes()).decode(); L['t']=base64.b64encode(nt.tobytes()).decode()
  json.dump(T,open(ROOT+'/track.json','w'),ensure_ascii=True); json.dump(SM,open(ROOT+'/stmeta.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':')); print('written')
