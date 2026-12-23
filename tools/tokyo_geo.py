# the browser's polyline smoothing (index.html) and sampling (worldworker.js), shared by the station tools
import math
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

