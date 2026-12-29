"""The plan of the ground round a station, in metres along (u) and across (w) the line: what is carriageway, pavement, median, railway yard, square, lot.
Everything comes from the road edges, centre lines, tracks and buildings of 国土地理院; how a street divides into pavement and lanes is worked out from its width."""
import json, math, numpy as np
from vec import *
from shapely.ops import polygonize, unary_union, nearest_points
from shapely.strtree import STRtree
from shapely.prepared import prep
from shapely.geometry import box as Box
from place import * # HALL: where the station's hall and shops lie under and in front of the viaduct (halls.js): u0, u1, w0, w1
class Plan:
    def __init__(s, line, cache, st=STATION):
        s.st = st; s.A = Area(st['lat'], st['lon'], cache); L = json.load(open(line)); more = []; L, more = (L['lines'][0], L['lines'][1:]) if isinstance(L, dict) else (L, []); m = [i for i, q in enumerate(L) if q[0] == 0][0]; P = [s.A.ll(q[1], q[2]) for q in L]
        d = (P[m + 4][0] - P[m - 4][0], P[m + 4][1] - P[m - 4][1]); h = math.hypot(*d); s.D = (d[0] / h, d[1] / h); s.N = (-s.D[1], s.D[0]); s.box = Box(-st['U'], st['W0'], st['U'], st['W1'])
        s.shin = [(*s.uw(*p), q[3], q[4]) for p, q in zip(P, L)]; s.shin.sort(); s.more = [[(*s.uw(*s.A.ll(q[1], q[2])), q[3], q[4]) for q in M] for M in more] # other Shinkansen lines through the same station
        big = s.box.buffer(60); s.A.load(affinity.affine_transform(big, [s.D[0], s.N[0], s.D[1], s.N[1], 0, 0])); s.big = big
    def uw(s, x, z): return x * s.D[0] + z * s.D[1], x * s.N[0] + z * s.N[1]
    def xz(s, u, w): return s.D[0] * u + s.N[0] * w, s.D[1] * u + s.N[1] * w
    def ll(s, u, w): return s.A.back(*s.xz(u, w))
    def geo(s, *codes, layer=None): return [(p, affinity.affine_transform(g, [s.D[0], s.D[1], s.N[0], s.N[1], 0, 0])) for p, g in s.A.of(*codes, layer=layer)]
    def ln(s, *codes): return lines([g for p, g in s.geo(*codes)])
    def pl(s, *codes): return [q for p, g in s.geo(*codes, layer='building') for q in polys(g)]
    def rail(s, u): return float(np.interp(u, [q[0] for q in s.shin], [q[2] for q in s.shin]))
    def make(s):
        big = s.big; E = [l for l in s.ln(2201, 2221, 2203)]; C = [(p, l) for p, g in s.geo(2701, 2703) for l in lines([g])]; s.C = C
        fs = list(polygonize(unary_union([*E, big.exterior]))); T = STRtree([l for p, l in C]); road = []
        for f in fs:
            q = f.buffer(-.3); L = sum(C[i][1].intersection(q).length for i in T.query(f)); 
            if L / max(1, f.area) > .02 and f.area > 100: road.append(f) if L > 60 else None
        face = unary_union(road).intersection(big)
        cor = unary_union([g for Z, cw_ in zip([s.shin, *s.more], s.st['cor']) for g in [LineString([(a[0], a[1]), (b[0], b[1])]).buffer(6.4, cap_style=2) for a, b in zip(Z, Z[1:])] + [LineString(p).buffer(h, cap_style=2) for m_, h in cw_ for p in [[(q[0], q[1]) for q in Z if (m_[0] if isinstance(m_, list) else -m_) < q[0] < (m_[1] if isinstance(m_, list) else m_)]] if len(p) > 1]]).buffer(.5); s.cor = cor
        TR = [l for l in s.ln(2801, 2803, 2841, 2843)]; TR = [l.difference(cor.buffer(1.2)) for l in TR]; TR = [l for l in lines(TR) if l.length > 1.5]; TR = [l for l in lines([linemerge(TR)])]
        ends = [(l.coords[e], l.coords[1 if e == 0 else -2], i) for i, l in enumerate(TR) for e in (0, -1)]; add = [] # what the map hides (under a passage, at the edge of a sheet) is drawn on through
        for a, (p, p1, i) in enumerate(ends):
            d = (p[0] - p1[0], p[1] - p1[1]); h = math.hypot(*d) or 1; best = None
            for b, (q, q1, j) in enumerate(ends):
                if b <= a or j == i: continue
                v = (q[0] - p[0], q[1] - p[1]); L = math.hypot(*v)
                if L < .05 or L > 34: continue
                e = (q1[0] - q[0], q1[1] - q[1]); k = math.hypot(*e) or 1; c1 = (d[0] * v[0] + d[1] * v[1]) / h / L; c2 = (e[0] * v[0] + e[1] * v[1]) / k / L
                if c1 > .985 and c2 > .985 and (best is None or L < best[0]): best = (L, LineString([p, q]))
            if best: add.append(best[1])
        TR = lines([linemerge(TR + add)]); TR = [l for l in TR if l.length > 6]; print(len(add), 'gaps in tracks closed'); 
        yard = unary_union([l.buffer(3.3, cap_style=2) for l in TR]).buffer(7).buffer(-7); yard = unary_union([Polygon(p.exterior) for p in polys(yard) if p.area > 3000]).buffer(-2).buffer(2)
        # between the yard and the Shinkansen there is no street: the yard reaches the viaduct
        gap = yard.buffer(12).intersection(cor.buffer(12)).difference(cor); yard = unary_union([yard, gap]).difference(cor).buffer(-1.5).buffer(1.5); yard = unary_union([p for p in polys(yard) if p.area > 1500]); s.TR = [l.intersection(yard.buffer(2)) for l in TR]; s.TR = [l for l in lines(s.TR) if l.length > 8]
        s.hall = unary_union([Box(a, c, b, d).buffer(.45, join_style=2) for a, b, c, d in HALL]); s.hall = s.hall.difference(Box(*s.st['front'])) if HALL else s.hall; s.blds = [(c, q) for c in (3101, 3102, 3103) for q in s.pl(c) if q.intersects(s.box)]; bld = unary_union([p.buffer(.05) for p in s.pl(3101, 3102, 3103)] + [s.hall]); s.bld = bld; s.can = s.pl(3111, 3112)
        near = []; s.info = []
        bd = face.boundary
        for p, l in C:
            r = p.get('rnkWidth', 1) or 0; ds = []
            for k in range(1, 8):
                q = l.interpolate(k / 8, normalized=True); d = bd.distance(q); ds.append(d)
            nom = float(p.get('Width') or [2.6, 4.4, 8, 15, 24][r]); W = 2 * float(np.median(ds)) if ds else nom; W = nom if not (.5 * nom < W < 2.2 * nom) else W
            s.info.append((p, l, W)); near.append(l.buffer(W / 2 + 3.2))
        reach = unary_union(near); med = [Polygon(q.exterior) for q in polygonize(unary_union(s.ln(2411))) if q.area > 2]
        R = face.intersection(reach); s.under = R.intersection(yard.union(cor)); 
        R = R.difference(yard).difference(bld); s.R = R
        pw = lambda W: 0 if W < 8.6 else 2.1 if W < 13 else 3.4 if W < 20 else 4.6; cw = []
        er = {k: R.union(s.under).buffer(-k) if k else R for k in (0, 2.1, 3.4, 4.6)}
        for p, l, W in s.info: cw.append(er[pw(W)].intersection(l.buffer(W / 2 + 2.2)))
        cw = unary_union(cw).buffer(4.5, quad_segs=4).buffer(-4.5, quad_segs=4).intersection(R.union(s.under)).buffer(-.8, quad_segs=2).buffer(.8, quad_segs=2); medu = unary_union(med).intersection(cw) if med else Polygon(); s.med = polys(medu.buffer(-.1).buffer(.1))
        s.cw = cw.difference(yard).difference(medu); s.cwall = cw
        s.pave = R.difference(cw).buffer(-.45).buffer(.45).difference(cw)
        rest = s.box.difference(unary_union([s.cw, s.pave, medu, yard, cor])); s.yard = yard
        inner = face.difference(R).difference(yard).difference(cor).difference(bld).buffer(-.4).buffer(.4); s.plaza = []; lots = []
        for q in polys(inner.intersection(s.box)):
            dens = q.buffer(6).intersection(bld).area / max(1, q.convex_hull.area)
            (lots if dens > .25 or q.area < 60 else s.plaza).append(q)
        s.plaza = unary_union(s.plaza) if s.plaza else Polygon(); s.lot = rest.difference(s.plaza)
        for k in ('cw', 'pave', 'yard', 'plaza', 'lot'): setattr(s, k, getattr(s, k).intersection(s.box))
        s.med = [q for q in s.med if s.box.contains(q)]
        # the platforms of the other lines: long narrow roofs over the yard
        s.plat = []
        for p in s.can:
            if yard.intersection(p).area < .7 * p.area: continue
            r = p.minimum_rotated_rectangle; c = list(r.exterior.coords); a, b = sorted((math.dist(c[0], c[1]), math.dist(c[1], c[2])))
            if b > 40 and 3 < a < 32: s.plat.append(p)
        return s
if __name__ == '__main__':
    import sys, time; from PIL import Image, ImageDraw
    t = time.time(); P = Plan(sys.argv[1], sys.argv[2]).make(); print({k: round(getattr(P, k).area) for k in ('cw', 'pave', 'yard', 'plaza', 'lot')}, len(P.med), 'medians', len(P.plat), 'platforms', len(P.TR), 'tracks', round(sum(l.length for l in P.TR)), 'm', round(time.time() - t, 1), 's')
    S = 1.6; b = P.box.bounds; im = Image.new('RGB', (int((b[2] - b[0]) * S), int((b[3] - b[1]) * S)), '#fff'); d = ImageDraw.Draw(im); q = lambda c: [((x - b[0]) * S, (z - b[1]) * S) for x, z in c]
    def fill(g, c):
        m = Image.new('L', im.size, 0); e = ImageDraw.Draw(m)
        for p in sorted(polys(g), key=lambda p: -Polygon(p.exterior).area): e.polygon(q(p.exterior.coords), fill=255); [e.polygon(q(h.coords), fill=0) for h in p.interiors]
        im.paste(c, mask=m)
    for g, c in ((P.lot, '#e8dcc0'), (P.cor, '#88f'), (P.plaza, '#f0a0c0'), (P.pave, '#bbb'), (P.cw, '#444'), (P.yard, '#a07060'), (unary_union(P.med), '#4a4')): fill(g, c)
    for p in polys(P.bld): d.polygon(q(p.exterior.coords), fill='#cde')
    for l in P.TR: d.line(q(l.coords), fill='#200')
    for p in P.plat: d.polygon(q(p.exterior.coords), fill='#ff0')
    for l in P.ln(2221, 2223): d.line(q(l.coords), fill='#0c0')
    im.save('/tmp/v.png'); print(im.size)
