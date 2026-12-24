# Okayama: the Sanyo line ran back on itself. When the line was moved onto the platform a straight piece (150 m each way) was put
# in, but the surveyed point beside the platform stayed, so the line went 70 m back and forward again just west of the station.
# The stretch from 2.4 km east to 1.6 km west of the station is redrawn as one smooth curve (no radius under 650 m) that follows the
# survey (the platform outline lies up to 33 m beside it) and runs along the middle of the island platform. Points of the old curve
# past both ends keep the long pieces next to it (and the depot tracks beside them) where they were. The line gets 129 m shorter, so everything that is
# kept by distance moves along: heights and ground types (track.json), station positions (track.json, stmeta.json).
# python3 tools/okayama_line.py [--write]   (once: it stops when the fault is not there)
import sys,os,re,json,base64,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from tokyo_geo import densify,kmarr
import numpy as np
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A,B=122,137            # control points A..B-1 are replaced
OLD_ST=129             # the station's old control point
FLAT_END=6458          # last sample of the level piece through the station
NEW_ST=149             # the station's new control point
NEW=[[133.965004,34.683885],[133.954036,34.68299],[133.947944,34.682487],[133.94456,34.682201],[133.942681,34.682038],[133.941637,34.681947],[133.940138,34.681803],[133.938618,34.68167],[133.937096,34.681538],[133.93557,34.681404],[133.934041,34.681256],[133.932517,34.681071],[133.931009,34.680819],[133.92954,34.680468],[133.928137,34.679987],[133.926831,34.679359],[133.92565,34.678584],[133.924613,34.677673],[133.923728,34.676649],[133.92299,34.675539],[133.922381,34.674367],[133.92187,34.673158],[133.921422,34.671929],[133.92099,34.670699],[133.920519,34.669486],[133.919958,34.668308],[133.919284,34.667174],[133.918541,34.666066],[133.917782,34.664969],[133.916916,34.66394],[133.915862,34.663029],[133.914632,34.662239],[133.913282,34.661556],[133.911866,34.660965],[133.910418,34.660465],[133.908955,34.660062],[133.907476,34.659763],[133.905981,34.659564],[133.904471,34.659448],[133.902949,34.659389],[133.90142,34.659361],[133.899888,34.659338],[133.89443,34.65908],[133.893127,34.658952],[133.892087,34.658835],[133.89022,34.658601],[133.886868,34.658126],[133.880843,34.657241]]
html=open(ROOT+'/index.html',encoding='utf8').read(); m=re.search(r'const RAIL=(\{.*?\});\n',html,re.S); RAIL=json.loads(m[1]); ln=RAIL['sanyo']; xy=ln['xy']
assert xy[131]==[133.91791,34.66545] and [s for s in ln['st'] if s[0]=='岡山'][0][2]==OLD_ST,'already repaired'
nxy=xy[:A]+NEW+xy[B:]; dn=len(nxy)-len(xy)
d0,n0=densify(xy); K0=kmarr(d0); d1,n1=densify(nxy); K1=kmarr(d1); D=K1[-1]-K0[-1]; ST=.025
st=[[s[0],s[1],NEW_ST if s[2]==OLD_ST else s[2]+dn if s[2]>=B else s[2]] for s in ln['st']]
# old distance -> new distance: the same up to point A-1, the station onto the station, the level piece takes up the lost metres
an=[(0,0),(K0[n0[A-1]],K1[n1[A-1]]),(K0[n0[OLD_ST]],K1[n1[NEW_ST]]),(FLAT_END*ST,FLAT_END*ST+D),(K0[-1],K1[-1])]
inv=lambda k:np.interp(k,[b for a,b in an],[a for a,b in an])
T=json.load(open(ROOT+'/track.json')); L=T['lines']['sanyo']; z=np.frombuffer(base64.b64decode(L['z']),'<i2').astype(float); t=np.frombuffer(base64.b64decode(L['t']),np.uint8)
n=int(K1[-1]/ST)+2; n=min(n,int(math.ceil(K1[-1]/ST))+1); f=np.array([inv(i*ST)/ST for i in range(n)]); f=np.minimum(f,len(z)-1); nz=np.round(np.interp(f,np.arange(len(z)),z)).astype('<i2'); nt=t[np.round(f).astype(int)]
print('length %.3f -> %.3f km (%+.1f m), samples %d -> %d'%(K0[-1],K1[-1],D*1000,len(z),n))
g=np.diff(nz)/250*1000; g0=np.diff(z)/250*1000; print('steepest near Okayama: before %.0f, after %.0f permille; whole line %.0f, %.0f'%(abs(g0[6300:6560]).max(),abs(g[6300:6560]).max(),abs(g0).max(),abs(g).max()))
idx={s[0]:round(K1[n1[s[2]]]/ST) for s in st}; SM=json.load(open(ROOT+'/stmeta.json'))
for Q in (T['stations'],SM):
  for q in Q:
    if q[0]=='sanyo' and q[1] not in ('新大阪',):
      i=min(n-1,idx[q[1]]); o=q[2]; q[2]=i
      if Q is SM: print(q[1],o,'->',i,'level window: height %.1f..%.1f m'%(nz[max(0,i-q[7]):i+q[7]+1].min()/10,nz[max(0,i-q[7]):i+q[7]+1].max()/10),'before %.1f..%.1f'%(z[max(0,o-q[7]):o+q[7]+1].min()/10,z[max(0,o-q[7]):o+q[7]+1].max()/10))
if '--write' in sys.argv:
  a,b=(lambda s:(s,html.index(']]',s)+2))(html.index('"xy":',html.index('"sanyo":{"n"'))+5); assert json.loads(html[a:b])==xy
  s0=html.index('"st":',b)+5; s1=html.index(']]',s0)+2; assert json.loads(html[s0:s1])==ln['st']
  J=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':'))
  html=html[:a]+J(nxy)+html[b:s0]+J(st)+html[s1:]; open(ROOT+'/index.html','w',encoding='utf8').write(html)
  L['n']=n; L['z']=base64.b64encode(nz.tobytes()).decode(); L['t']=base64.b64encode(nt.tobytes()).decode()
  json.dump(T,open(ROOT+'/track.json','w'),ensure_ascii=True); json.dump(SM,open(ROOT+'/stmeta.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
  print('written')
