# Nagoya, Shinagawa and Shin-Osaka: put the Shinkansen platforms where the trains stop, the way tools/tokyo_station.py did for Tokyo.
#  - Nagoya and Shinagawa: the drawn line crossed the islands at a slant, so the line is redrawn along the gap between the islands
#    (a few control points near the station, the rest of the line untouched)
#  - every station gets its real list of platform tracks (stmeta q[8]) and which tracks each direction uses first (q[9])
#  - the OSM island outlines are replaced by clean islands that run along those tracks
#  - Shin-Osaka: the line's station point is the Tokaido/Sanyo junction at the east end of the platforms, so the stop is moved to
#    the platform centre (index.html STOPC); the platforms of the lines that pass under the Shinkansen are left as they are
# python3 tools/station_align.py --write  rebuilds index.html's RAIL, stations3d.json, stmeta.json and track.json's station list
# from commit BASE (default 66483cf, the data as it was before this change)
import sys,math,json,re,os,subprocess
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from tokyo_geo import densify,kmarr,samples
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE=os.environ.get('BASE','66483cf')
G=lambda f: subprocess.run(['git','-C',ROOT,'show',BASE+':'+f],capture_output=True,text=True,check=True).stdout
html=G('index.html'); m=re.search(r'const RAIL=(\{.*?\});\n',html,re.S); RAIL=json.loads(m.group(1))
TJ=json.loads(G('track.json')); S3=json.loads(G('stations3d.json')); SM=json.loads(G('stmeta.json'))
VERB='-v' in sys.argv
# ---------- geometry helpers (local metres around an origin) ----------
class Frame:
  def __init__(s,la0,lo0): s.la0=la0; s.lo0=lo0; s.kx=111320*math.cos(la0*math.pi/180); s.ky=110574
  def xy(s,lon,lat): return ((lon-s.lo0)*s.kx,(lat-s.la0)*s.ky)
  def ll(s,x,y): return [round(s.lo0+x/s.kx,7),round(s.la0+y/s.ky,7)]   # [lon,lat]
def cut(p,nv,poly):
  ox,oy=p;nx,ny=nv;hits=[]
  for k in range(len(poly)-1):
    (x1,y1),(x2,y2)=poly[k],poly[k+1]; dx,dy=x2-x1,y2-y1; den=nx*(-dy)-ny*(-dx)
    if abs(den)<1e-12: continue
    rx,ry=x1-ox,y1-oy; u=(rx*(-dy)-ry*(-dx))/den; v=(nx*ry-ny*rx)/den
    if 0<=v<1: hits.append(u)
  hits.sort(); return [(hits[t],hits[t+1]) for t in range(0,len(hits)-1,2)]
def line_pts(xy,F,step=.005,n=None):
  d,_=densify(xy); km=kmarr(d); n=n or int(km[-1]/step)+1; la,lo=samples(d,step,n); return [F.xy(lo[i],la[i]) for i in range(n)]
def frames(P,i0,i1):
  out=[]
  for i in range(i0,i1+1):
    a=P[max(0,i-1)]; b=P[min(len(P)-1,i+1)]; dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy) or 1
    out.append((P[i][0],P[i][1],dy/L,-dx/L))   # normal = right of the line's increasing direction (same as the worker's samples)
  return out
def median(a): a=sorted(a); return a[len(a)//2]
def fit2(xs,ys):  # least squares y = a + b x + c x^2
  n=len(xs); S=[[0]*3 for _ in range(3)]; T=[0]*3
  for x,y in zip(xs,ys):
    r=[1,x,x*x]
    for i in range(3):
      T[i]+=r[i]*y
      for j in range(3): S[i][j]+=r[i]*r[j]
  for i in range(3):  # gauss
    p=max(range(i,3),key=lambda r:abs(S[r][i])); S[i],S[p]=S[p],S[i]; T[i],T[p]=T[p],T[i]
    for r in range(3):
      if r!=i: f=S[r][i]/S[i][i]; S[r]=[S[r][j]-f*S[i][j] for j in range(3)]; T[r]-=f*T[i]
  return [T[i]/S[i][i] for i in range(3)]
# ---------- the three stations ----------
# isl: OSM outlines of the Shinkansen islands (index in stations3d at BASE), checked by name and height below
# other: outlines of other lines' platforms at the same station: left untouched (x:2); 'under' ones pass under the Shinkansen deck
CFG=[dict(name='名古屋',k='tokaido',isl=[481,482],other=[488],realign=True),
     dict(name='品川',k='tokaido',isl=[528,529],other=[531,532,533],realign=True),
     # Shin-Osaka: tracks 20-27 on five platforms, 20 and 27 on one face each (20 on the south side, the Hakata-bound side)
     dict(name='新大阪',k='sanyo',isl=[1106,1093,1094,1095,1096],side={1106:'lo',1096:'hi'},split=3,other=[1068,1069,1071,1092],under=[1068,1069,1070,1071,1092,1073],realign=False,stop=True,also='tokaido')]
NSAMP={k:TJ['lines'][k]['n'] for k in TJ['lines']}
newR=json.loads(m.group(1)); drop=set(); add=[]; STOPC={}; report=[]
def reidx(st,ci_old,ci_new,removed,inserted):
  # st entries: [name, km, control point index]; points in (ci_lo..ci_hi) replaced
  return st
for C in CFG:
  nm,k=C['name'],C['k']; xy=newR[k]['xy']; st=newR[k]['st']; si=[s[0] for s in st].index(nm); ci=st[si][2]
  for j in C['isl']: f=S3['f'][j]; assert f['k']=='p' and f.get('s')==nm,(nm,j,f.get('s'))
  F=Frame(xy[ci][1],xy[ci][0])
  polys=[[F.xy(b,a) for a,b in S3['f'][j]['r']] for j in C['isl']]
  allp=[p for P_ in polys for p in P_]; cx=sum(p[0] for p in allp)/len(allp); cy=sum(p[1] for p in allp)/len(allp)
  sxx=sum((p[0]-cx)**2 for p in allp); syy=sum((p[1]-cy)**2 for p in allp); sxy=sum((p[0]-cx)*(p[1]-cy) for p in allp)
  th=.5*math.atan2(2*sxy,sxx-syy); U=(math.cos(th),math.sin(th))
  # orient U along the line's increasing direction
  P0=line_pts(xy[max(0,ci-3):ci+4],F,.01); tdx=P0[-1][0]-P0[0][0]; tdy=P0[-1][1]-P0[0][1]
  if tdx*U[0]+tdy*U[1]<0: U=(-U[0],-U[1])
  N=(U[1],-U[0])   # right of increasing
  vw=lambda p:((p[0]-cx)*U[0]+(p[1]-cy)*U[1],(p[0]-cx)*N[0]+(p[1]-cy)*N[1])
  XY=lambda v,w:(cx+v*U[0]+w*N[0],cy+v*U[1]+w*N[1])
  vr=[(min(vw(p)[0] for p in P_),max(vw(p)[0] for p in P_)) for P_ in polys]
  v0=max(a for a,b in vr); v1=min(b for a,b in vr); vc=(min(a for a,b in vr)+max(b for a,b in vr))/2
  if C['realign']:
    # the gap between the two islands, as a smooth curve w(v) in the frame of the islands
    xs=[];ys=[]
    for t in range(41):
      v=v0+(v1-v0)*(.1+.8*t/40); p=XY(v,0); iv=[]
      for P_ in polys:
        c=cut(p,N,P_)
        if c: iv.append((min(a for a,b in c),max(b for a,b in c)))
      if len(iv)==2: iv.sort(); xs.append(v); ys.append((iv[0][1]+iv[1][0])/2)
    co=fit2(xs,ys); wv=lambda v:co[0]+co[1]*v+co[2]*v*v
    # replace the control points that lie near the platforms with points along that curve; the station point at the platform centre
    near=[i for i in range(len(xy)) if abs(vw(F.xy(*xy[i]))[0]-vc)<C.get('R',420) and abs(vw(F.xy(*xy[i]))[1])<80]
    lo_i,hi_i=min(near),max(near); assert ci in near
    oldL=kmarr(densify(xy)[0])[-1]
    mk=lambda D:[F.ll(*XY(v,wv(v))) for v in (vc-D,vc-D/2,vc,vc+D/2,vc+D)]
    dl=lambda D:kmarr(densify(xy[:lo_i]+mk(D)+xy[hi_i+1:])[0])[-1]-oldL
    # the new points reach 50 m past the platform ends, so the trains stand on the redrawn part; the line gets a few metres
    # longer (the old one had a kink there), so everything past it moves on by that much: well under one 25 m sample
    D=(max(b for a,b in vr)-min(a for a,b in vr))/2+50
    newpts=mk(D)
    nxy=xy[:lo_i]+newpts+xy[hi_i+1:]
    newL=kmarr(densify(nxy)[0])[-1]
    dn=len(newpts)-(hi_i-lo_i+1)
    for s in st:
      if s[2]>hi_i: s[2]+=dn
    st[si][2]=lo_i+2
    newR[k]['xy']=nxy; xy=nxy; ci=lo_i+2
    report.append('%s: replaced control points %d..%d by %d (span %.0f m), line length %+.3f m'%(nm,lo_i,hi_i,len(newpts),2*D,(newL-oldL)*1000))
  # samples of the (new) line every 5 m; the station sample index for stmeta
  d,ni=densify(xy); km=kmarr(d); kst=km[ni[ci]] if C['realign'] else None
  P=line_pts(xy,F,.005,min(int(km[-1]/.005)+1,NSAMP[k]*5)); 
  # along each island's range: its edges in the line's own frames (median over its middle)
  def proj(p):
    best=None
    for i in range(0,len(P),1):
      dd=(P[i][0]-p[0])**2+(P[i][1]-p[1])**2
      if best is None or dd<best[0]: best=(dd,i)
    return best[1]
  # restrict to the part of the line around the station
  lo_s=max(0,proj(XY(v0-400,0))-10); hi_s=min(len(P)-1,proj(XY(v1+400,0))+10)
  sub=P[lo_s:hi_s+1]
  def projs(p):
    bi=min(range(len(sub)),key=lambda i:(sub[i][0]-p[0])**2+(sub[i][1]-p[1])**2); return bi+lo_s
  FR=frames(P,lo_s,hi_s)
  isl=[]
  for j,P_ in zip(C['isl'],polys):
    ii=[projs(p) for p in P_]; a,b=min(ii),max(ii); es=[]
    for i in range(a+(b-a)//5,b-(b-a)//5):
      x,y,nx,ny=FR[i-lo_s]; c=cut((x,y),(nx,ny),P_)
      if c: es.append((min(u for u,_ in c),max(u for _,u in c)))
    isl.append(dict(j=j,a=a,b=b,lo=median([e[0] for e in es]),hi=median([e[1] for e in es])))
  isl.sort(key=lambda r:r['lo'])
  # tracks: 1.8 m from each island edge; two tracks between neighbouring islands
  tk=[]
  sd=C.get('side',{})
  for r in isl: tk+= ([r['lo']-1.8] if sd.get(r['j'])!='hi' else [])+([r['hi']+1.8] if sd.get(r['j'])!='lo' else [])
  tk=sorted(tk)
  for i in range(len(tk)-1): assert tk[i+1]-tk[i]>4.2,(nm,tk)
  tk=[round(t,2) for t in tk]
  # the stop: centre of the platforms along the line
  A=min(r['a'] for r in isl); B=max(r['b'] for r in isl); mid=(A+B)//2
  report.append('%s: islands %s m wide, tracks %s, platforms %d..%d m along (%.0f m), stop at %d m'%(nm,[round(r['hi']-r['lo'],1) for r in isl],tk,A*5,B*5,(B-A)*5,mid*5))
  # clean islands between the tracks of each island, along the common range of the OSM islands, a 5 m step
  for r in isl:
    o0=r['lo'] if sd.get(r['j'])=='hi' else tk[[round(t,2) for t in tk].index(round(r['lo']-1.8,2))]+1.8
    o1=r['hi'] if sd.get(r['j'])=='lo' else tk[[round(t,2) for t in tk].index(round(r['hi']+1.8,2))]-1.8
    sel=FR[A-lo_s:B-lo_s+1]
    toLL=lambda x,y:[round(F.la0+y/F.ky,7),round(F.lo0+x/F.kx,7)]
    ra=[toLL(f[0]+f[2]*o0,f[1]+f[3]*o0) for f in sel]; rb=[toLL(f[0]+f[2]*o1,f[1]+f[3]*o1) for f in sel]
    ring=ra+rb[::-1]; ring.append(ring[0]); f0=[S3['f'][r_['j']] for r_ in isl if S3['f'][r_['j']].get('a')][0]
    add.append({'k':'p','a':1,'y0':f0['y0'],'y1':f0['y1'],'s':nm,'r':ring}); drop.add(r['j'])
  for j in C.get('other',[]): S3['f'][j]['x']=2
  for j in C.get('under',[]):
    f=S3['f'][j]; f['x']=2; th_=f['y1']-f['y0']; f['a']=1; f['y1']=9.1; f['y0']=round(9.1-th_,1)
  # stmeta: tracks, the side each direction keeps to (left running: a train going up the km keeps to the negative side), passing
  # (Shin-Osaka: 20-22 Hakata-bound, 23-27 Tokyo-bound)
  ns=C.get('split',len(tk)//2); neg=list(range(ns))[::-1]; pos=list(range(ns,len(tk)))
  inner_p=min((tk[i] for i in pos),key=abs); inner_n=-min((tk[i] for i in neg),key=abs)
  # sample index of the stop (25 m samples)
  qi=round(mid*5/25)
  for q in SM:
    if q[1]!=nm: continue
    if q[0]==k:
      q[2]=qi; q[3]=q[5]=round(inner_p,2); q[4]=q[6]=round(inner_n,2); q[7]=max(q[7],round((B-A)*5/25/2)); q[8:]=[tk,[pos,neg]]
    elif q[0]==C.get('also'):
      q[3]=q[5]=round(inner_p,2); q[4]=q[6]=round(inner_n,2); q[8:]=[tk,[pos,neg]]
  for s in TJ['stations']:
    if s[1]==nm and s[0]==k: s[2]=qi; s[3]=max(s[3],round((B-A)*5/25/2))
  if C.get('stop'):
    x,y=P[mid]; STOPC[nm]=F.ll(x,y)
S3['f']=[f for j,f in enumerate(S3['f']) if j not in drop]+add
for r in report: print(r)
print('STOPC',STOPC)
if '--write' in sys.argv:
  cur=open(ROOT+'/index.html',encoding='utf8').read(); m2=re.search(r'const RAIL=(\{.*?\});\n',cur,re.S)
  cur=cur[:m2.start(1)]+json.dumps(newR,ensure_ascii=False,separators=(',',':'))+cur[m2.end(1):]
  cur=re.sub(r'const STOPC=\{.*?\};',lambda _:'const STOPC='+json.dumps(STOPC,ensure_ascii=False,separators=(',',':'))+';',cur)
  open(ROOT+'/index.html','w',encoding='utf8').write(cur)
  json.dump(S3,open(ROOT+'/stations3d.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
  json.dump(SM,open(ROOT+'/stmeta.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
  cj=open(ROOT+'/track.json').read(); i0=cj.index('"stations"')
  TJcur=json.loads(cj); TJcur['stations']=TJ['stations']
  json.dump(TJcur,open(ROOT+'/track.json','w'),separators=(',',':'))
  print('written')
