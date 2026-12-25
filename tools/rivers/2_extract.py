# pull water polygons and river lines out of the tiles -> pickle per zoom, lon/lat*... in web-mercator pixel units (tile units)
import sys,os,glob,pickle,gzip,collections,concurrent.futures as cf
import mapbox_vector_tile as m
from shapely.geometry import shape,box
import shapely
def one(f):
    x,y=map(int,os.path.basename(f)[:-4].split('_')); b=open(f,'rb').read()
    if not b: return []
    if b[:2]==b'\x1f\x8b': b=gzip.decompress(b)
    d=m.decode(b,default_options={'y_coord_down':True}); R=[]
    for k in('river','waterarea'):
        if k not in d: continue
        E=d[k]['extent']; bx=box(0,0,E,E)
        for q in d[k]['features']:
            g=shape(q['geometry'])
            if not g.is_valid: g=shapely.make_valid(g)
            g=g.intersection(bx)
            if g.is_empty: continue
            g=shapely.affinity.affine_transform(g,[4096/E,0,0,4096/E,x*4096,y*4096])
            R.append((k,q['properties'].get('ftCode'),q['properties'].get('type') or q['properties'].get('name'),shapely.to_wkb(g)))
    return R
if __name__=='__main__':
    z=sys.argv[1]; F=sorted(glob.glob(f'raw/z{z}/*.pbf'))
    with cf.ProcessPoolExecutor() as p: O=[r for L in p.map(one,F,chunksize=8) for r in L]
    pickle.dump(O,open(f'w{z}.pkl','wb')); c=collections.Counter((k,f) for k,f,_,_ in O); print(z,len(O),c)
