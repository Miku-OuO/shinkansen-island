"""Vector data of 国土地理院 (experimental_bvmap, zoom 16) as shapely shapes in metres round a station: x east, z south, origin the station's point."""
import os, math, urllib.request, mapbox_vector_tile as mvt
from shapely.geometry import shape, LineString, Polygon, MultiLineString, MultiPolygon, Point
from shapely.ops import unary_union, linemerge
from shapely import affinity
KY = 110574.0 # the page's own metres per degree of latitude (ky), see three3d.js
class Area:
    def __init__(s, lat, lon, cache): s.lat, s.lon, s.C = lat, lon, cache; s.kx = 111320 * math.cos(math.radians(lat)); os.makedirs(cache, exist_ok=True); s.F = None
    def ll(s, la, lo): return (lo - s.lon) * s.kx, -(la - s.lat) * KY
    def back(s, x, z): return s.lat - z / KY, s.lon + x / s.kx
    def tile(s, la, lo, z=16): n = 2 ** z; t = math.radians(la); return (lo + 180) / 360 * n, (1 - math.log(math.tan(t) + 1 / math.cos(t)) / math.pi) / 2 * n
    def get(s, x, y):
        f = f'{s.C}/{x}_{y}'
        if not os.path.exists(f): open(f, 'wb').write(urllib.request.urlopen(f'https://cyberjapandata.gsi.go.jp/xyz/experimental_bvmap/16/{x}/{y}.pbf', timeout=30).read())
        return open(f, 'rb').read()
    def load(s, box): # box: shapely polygon in metres
        x0, z0, x1, z1 = box.bounds; a, b = s.tile(*s.back(x0, z0)), s.tile(*s.back(x1, z1)); s.F = []; n = 2 ** 16
        for X in range(int(a[0]), int(b[0]) + 1):
            for Y in range(int(a[1]), int(b[1]) + 1):
                D = mvt.decode(s.get(X, Y), default_options={'y_coord_down': True}); cell = Polygon([(0, 0), (4096, 0), (4096, 4096), (0, 4096)])
                def tr(x, y, z=None): return zip(*[s.ll(math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (Y + v / 4096) / n)))), (X + u / 4096) / n * 360 - 180) for u, v in zip(x, y)])
                from shapely.ops import transform
                for l, L in D.items():
                    for f in L['features']:
                        c = f['properties'].get('ftCode')
                        if c is None: continue
                        g = shape(f['geometry']); g = g if g.is_valid else g.buffer(0)
                        g = g.intersection(cell)
                        if g.is_empty: continue
                        g = transform(tr, g)
                        if g.intersects(box): s.F.append((l, c, f['properties'], g))
        return s.F
    def of(s, *codes, layer=None): return [(p, g) for l, c, p, g in s.F if c in codes and (layer is None or l == layer)]
def lines(gs):
    o = []
    for g in gs:
        if g.geom_type == 'LineString': o.append(g)
        elif hasattr(g, 'geoms'): o += lines(g.geoms)
    return o
def polys(g):
    if g.geom_type == 'Polygon': return [g] if not g.is_empty else []
    return [p for q in getattr(g, 'geoms', []) for p in polys(q)]
