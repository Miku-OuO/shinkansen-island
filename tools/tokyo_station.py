# Tokyo station: put the Tokaido (JR Central, tracks 14-19) and Tohoku (JR East, tracks 20-23) lines through their own platforms,
# and replace the OSM platform outlines with clean islands at real spacing.
# python3 tools/tokyo_station.py --write  rebuilds index.html's RAIL, stations3d.json and stmeta.json from the data as it was before
# this change (commit BASE, default 9e94a40), so it can be run again after editing the layout below
import sys,math,json,re,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# ---- the browser's polyline smoothing (index.html) and sampling (worldworker.js) ----
def KXd(lat): return 111320*math.cos(lat*math.pi/180)
def cr(p0,p1,p2,p3,t):
  def tj(ti,pi,pj): return ti+math.pow(max(1e-6,math.hypot((pj[0]-pi[0])*KXd(pi[1]),(pj[1]-pi[1])*110574)),.5)
  t0=0;t1=tj(t0,p0,p1);t2=tj(t1,p1,p2);t3=tj(t2,p2,p3);tt=t1+(t2-t1)*t
  L=lambda A,B,ta,tb:[(A[i]*(tb-tt)+B[i]*(tt-ta))/(tb-ta) for i in (0,1)]
  A1=L(p0,p1,t0,t1);A2=L(p1,p2,t1,t2);A3=L(p2,p3,t2,t3);B1=L(A1,A2,t0,t2);B2=L(A2,A3,t1,t3);return L(B1,B2,t1,t2)
def densify(xy):
  n=len(xy);out=[];ni={}
  for i in range(n-1):
    p1=xy[i];p2=xy[i+1];p0=xy[i-1] if i>0 else [2*p1[0]-p2[0],2*p1[1]-p2[1]];p3=xy[i+2] if i+2<n else [2*p2[0]-p1[0],2*p2[1]-p1[1]]
    L=math.hypot((p2[0]-p1[0])*KXd(p1[1]),(p2[1]-p1[1])*110574);m=max(1,math.ceil(L/40));ni[i]=len(out)
    for j in range(m): out.append(list(p1) if j==0 else cr(p0,p1,p2,p3,j/m))
  ni[n-1]=len(out);out.append(list(xy[n-1]));return out,ni
def hav(a,b):
  R=math.pi/180; x=math.sin((b[1]-a[1])*R/2)**2+math.cos(a[1]*R)*math.cos(b[1]*R)*math.sin((b[0]-a[0])*R/2)**2
  return 12742*math.asin(math.sqrt(x))
def kmarr(xy):
  c=[0]
  for i in range(1,len(xy)): c.append(c[-1]+hav(xy[i-1],xy[i]))
  return c
def samples(xy,step,n):
  km=kmarr(xy); la=[];lo=[];vi=0
  for i in range(n):
    s=i*step
    while vi<len(km)-2 and km[vi+1]<s: vi+=1
    a=xy[vi];b=xy[vi+1];u=min(1,max(0,(s-km[vi])/((km[vi+1]-km[vi]) or 1)))
    lo.append(a[0]+(b[0]-a[0])*u); la.append(a[1]+(b[1]-a[1])*u)
  return la,lo

import subprocess
G=lambda f: subprocess.run(['git','-C',ROOT,'show',os.environ.get('BASE','9e94a40')+':'+f],capture_output=True,text=True,check=True).stdout
html=G('index.html')
m=re.search(r'const RAIL=(\{.*?\});\n',html,re.S); RAIL=json.loads(m.group(1))
TJ=json.loads(G('track.json')); S3=json.loads(G('stations3d.json')); SM=json.loads(G('stmeta.json'))
# station frame: origin at the old Tokaido sample 10, u along the platforms (73 deg from east), w to the east
la0,lo0=samples(densify(RAIL['tokaido']['xy'])[0],.025,11); la0,lo0=la0[10],lo0[10]
kx=111320*math.cos(la0*math.pi/180); ky=110574; a=math.radians(73); U=(math.cos(a),math.sin(a)); N=(U[1],-U[0])
def ll(v,w): x=v*U[0]+w*N[0]; y=v*U[1]+w*N[1]; return [round(lo0+x/kx,6),round(la0+y/ky,6)]
def vw(lon,lat): x=(lon-lo0)*kx; y=(lat-la0)*ky; return (x*U[0]+y*U[1], x*N[0]+y*N[1])
TK=RAIL['tokaido']['xy']; TH=RAIL['tohoku']['xy']
def dlen(xy): d,_=densify(xy); return kmarr(d)[-1]
old_tk=dlen(TK); old_th=dlen(TH)
mk_tk=lambda v0: [ll(v0,49),ll(140,49),ll(60,49),ll(-5.7,49),ll(-120,48),ll(-210,43)]+TK[5:]
mk_th=lambda v0: [ll(v0,-25),ll(-150,-3),ll(-5.7,0),ll(100,-6),ll(170,-19),ll(220,-34)]+TH[3:]
def solve(mk,old,a,b):
  fa=dlen(mk(a))-old
  for _ in range(50):
    c=(a+b)/2; fc=dlen(mk(c))-old
    if (fc>0)==(fa>0): a,fa=c,fc
    else: b=c
  return (a+b)/2
vt=solve(mk_tk,old_tk,180,320); vh=solve(mk_th,old_th,-400,-200)
NTK=mk_tk(vt); NTH=mk_th(vh)
print('tokaido v0 %.1f dlen %.2f m'%(vt,(dlen(NTK)-old_tk)*1000)); print('tohoku v0 %.1f dlen %.2f m'%(vh,(dlen(NTH)-old_th)*1000))
# station index in the raw polyline: Tokyo stays at control point 3 (Tokaido) / 2 (Tohoku); later stations shift
def reidx(ln,new_n_before,old_n_before,st_name,st_new):
  out=[]
  for s in ln['st']:
    if s[0]==st_name: out.append([s[0],s[1],st_new])
    else: out.append([s[0],s[1],s[2]+(new_n_before-old_n_before)])
  return out
newR=json.loads(m.group(1))
newR['tokaido']['xy']=NTK; newR['tokaido']['st']=reidx(RAIL['tokaido'],6,5,'東京',3)
newR['tohoku']['xy']=NTH; newR['tohoku']['st']=reidx(RAIL['tohoku'],6,3,'東京',2)
# ---- samples along the new lines (same as the worker) ----
def samp_frames(xy,k,i0,i1):
  d,_=densify(xy); n=TJ['lines'][k]['n']; la,lo=samples(d,.025,min(n,i1+2))
  F=[]
  for i in range(i0,i1+1):
    a_=max(0,i-1); b_=i+1
    x=(lo[i]-lo0)*kx; y=(la[i]-la0)*ky; ax=(lo[a_]-lo0)*kx; ay=(la[a_]-la0)*ky; bx=(lo[b_]-lo0)*kx; by=(la[b_]-la0)*ky
    dx,dy=bx-ax,by-ay; L=math.hypot(dx,dy); F.append((x,y,dy/L,-dx/L))  # normal = right of increasing
  return F
def toLL(x,y): return [round(la0+y/ky,7),round(lo0+x/kx,7)]
def island(F,o0,o1,vlo,vhi):
  # F: frames; o0,o1: normal offsets of the two edges; keep frames whose v lies in [vlo,vhi]
  sel=[f for f in F if vlo<=vw(lo0+f[0]/kx,la0+f[1]/ky)[0]<=vhi]
  A=[toLL(f[0]+f[2]*o0,f[1]+f[3]*o0) for f in sel]; B=[toLL(f[0]+f[2]*o1,f[1]+f[3]*o1) for f in sel]
  r=A+B[::-1]; r.append(r[0]); return r
# Tokaido: increasing = south, normal = west. Tracks 14..19 west to east
TKT=[25.7,11.7,7.0,-7.0,-12.0,-26.0]
FT=samp_frames(NTK,'tokaido',0,24)
TKI=[(TKT[0]-1.8,TKT[1]+1.8),(TKT[2]-1.8,TKT[3]+1.8),(TKT[4]-1.8,TKT[5]+1.8)]
# Tohoku: increasing = north, normal = east. Tracks 20..23 west to east
THT=[-19.0,-2.44,2.44,19.0]
FH=samp_frames(NTH,'tohoku',0,24)
THI=[(THT[0]+1.8,THT[1]-1.8),(THT[2]+1.8,THT[3]-1.8)]
newP=[]
for o0,o1 in TKI: newP.append({'k':'p','a':1,'y0':6.3,'y1':10.0,'s':'東京','r':island(FT,o0,o1,-222,205)})
for o0,o1 in THI: newP.append({'k':'p','a':1,'y0':8.0,'y1':11.7,'s':'東京','r':island(FH,o0,o1,-218,212)})
# drop the OSM outlines of the two Shinkansen groups (keep the conventional ones): JR Central pairs at y0 6.3/7.4, JR East pairs
def cen(f): return vw(sum(p[1] for p in f['r'])/len(f['r']),sum(p[0] for p in f['r'])/len(f['r']))
keep=[];drop=0
for f in S3['f']:
  if f.get('s')=='東京' and f['k']=='p' and f.get('a'):
    v,w=cen(f)
    if f['y0'] in (6.3,7.4) or (f['y0'] in (8.0,9.1) and -20<w<20): drop+=1; continue
    f['x']=1  # a conventional platform: kept clear of the Shinkansen tracks, no doors open onto it
  keep.append(f)
print('dropped',drop,'added',len(newP))
S3['f']=keep+newP
# stmeta: station tracks (normal-frame offsets) used by both directions (a terminus)
for q in SM:
  if q[1]=='東京' and q[0]=='tokaido': q[8:]=[TKT]
  if q[1]=='東京' and q[0]=='tohoku': q[8:]=[THT]
if '--write' in sys.argv:
  cur=open(ROOT+'/index.html',encoding='utf8').read(); m2=re.search(r'const RAIL=(\{.*?\});\n',cur,re.S)
  html2=cur[:m2.start(1)]+json.dumps(newR,ensure_ascii=False,separators=(',',':'))+cur[m2.end(1):]
  open(ROOT+'/index.html','w',encoding='utf8').write(html2)
  json.dump(S3,open(ROOT+'/stations3d.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
  json.dump(SM,open(ROOT+'/stmeta.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
  print('written')
