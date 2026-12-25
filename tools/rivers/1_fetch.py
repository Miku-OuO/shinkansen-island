# fetches GSI vector tiles covering Japan; usage fetch.py z
import sys,os,math,json,re,concurrent.futures as cf,urllib.request,time
z=int(sys.argv[1]); out=f'raw/z{z}'; os.makedirs(out,exist_ok=True)
import numpy as np
from shapely.geometry import Polygon,box
from shapely.ops import unary_union
from shapely.prepared import prep
s=open('../../index.html').read()
C=json.loads(re.search(r'const COAST=(\[\[.*?\]\]\]);',s).group(1))
land=unary_union([Polygon(r).buffer(0) for r in C if len(r)>3]).buffer(.03); L=prep(land)
n=2**z; lon=lambda x:x/n*360-180; lat=lambda y:math.degrees(math.atan(math.sinh(math.pi*(1-2*y/n))))
b=land.bounds; tx=lambda lo:int((lo+180)/360*n); ty=lambda la:int((1-math.log(math.tan(math.radians(la))+1/math.cos(math.radians(la)))/math.pi)/2*n)
T=[(x,y) for x in range(tx(b[0]),tx(b[2])+1) for y in range(ty(b[3]),ty(b[1])+1) if L.intersects(box(lon(x),lat(y+1),lon(x+1),lat(y)))]
print(z,'tiles',len(T),b,flush=True)
def get(t):
    f=f'{out}/{t[0]}_{t[1]}.pbf'
    if os.path.exists(f): return 0
    for k in range(4):
        try:
            d=urllib.request.urlopen(f'https://cyberjapandata.gsi.go.jp/xyz/experimental_bvmap/{z}/{t[0]}/{t[1]}.pbf',timeout=40).read(); open(f+'.t','wb').write(d); os.rename(f+'.t',f); return len(d)
        except urllib.error.HTTPError as e:
            if e.code==404: open(f,'wb').close(); return 0
        except Exception: pass
        time.sleep(1+k)
    print('FAIL',t,flush=True); return 0
with cf.ThreadPoolExecutor(6) as p: r=list(p.map(get,T))
print('bytes',sum(r),'empty',sum(os.path.getsize(f'{out}/{a}_{c}.pbf')==0 for a,c in T))
