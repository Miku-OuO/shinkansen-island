"""python3 build.py LINE.json CACHE OUT : ground/ng.bin (the shapes), ground/ng.json (tracks, trees, lamps, cars) from plan.py's plan. See README.md here."""
import sys, os, json, math, gzip, random, time, numpy as np, mapbox_earcut as earcut
from PIL import Image
from plan import *
from shapely import clip_by_rect, simplify
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); rnd = random.Random(7); T0 = time.time()
P = Plan(sys.argv[1], sys.argv[2]).make(); P.cw = simplify(P.cw, .06); P.pave = simplify(P.pave.difference(P.cw), .03).difference(P.cw); print('plan', round(time.time() - T0, 1)); OUT = sys.argv[3] if len(sys.argv) > 3 else ROOT + '/ground'; os.makedirs(OUT, exist_ok=True)
B = P.box.bounds; YUP = .125 # how high a pavement stands over the road
# ---- heights: the page's own (dem12), so that the new ground meets the old at the edges
DEM = {}
def hpx(X, Y):
    k = (X >> 8, Y >> 8)
    if k not in DEM: a = np.asarray(Image.open(f'{ROOT}/dem12/{k[0]}_{k[1]}.png').convert('RGB')).astype(float); DEM[k] = a[..., 0] * 256 + a[..., 1] - 200 + a[..., 2] / 256
    return DEM[k][Y & 255, X & 255]
def street(u, w):
    la, lo = P.ll(u, w); n = 4096 * 256; r = math.radians(la); X = (lo + 180) / 360 * n; Y = (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * n; a, b = int(X), int(Y); f, g = X - a, Y - b
    return max(.3, (hpx(a, b) * (1 - f) + hpx(a + 1, b) * f) * (1 - g) + (hpx(a, b + 1) * (1 - f) + hpx(a + 1, b + 1) * f) * g)
GU, GW = np.arange(B[0] - 32, B[2] + 33, 16.), np.arange(B[1] - 32, B[3] + 33, 16.); HG = np.array([[street(u, w) for w in GW] for u in GU])
def hs(u, w): # the street's height, the same bent plane everywhere so that all shapes on it fit
    i = min(len(GU) - 2, max(0, int((u - GU[0]) / 16))); j = min(len(GW) - 2, max(0, int((w - GW[0]) / 16))); f, g = (u - GU[i]) / 16, (w - GW[j]) / 16
    return HG[i, j] * (1 - f) * (1 - g) + HG[i + 1, j] * f * (1 - g) + HG[i, j + 1] * (1 - f) * g + HG[i + 1, j + 1] * f * g
DROP = STATION['drop'] # the other lines' rails lie this much below the Shinkansen's (estimated from the heights of both beside the station)
yr = lambda u: P.rail(u) - DROP; YB = -.12 # ballast between the tracks, against the rails' foot (the page's own track has its ballast's shoulder at -.05)
# ---- the shapes
class Mesh:
    def __init__(s): s.v = []; s.i = []; s.n = 0
    def tri(s, pts, idx): s.v += pts; s.i += [k + s.n for k in idx]; s.n += len(pts)
    def quad(s, a, b, c, d): s.tri([a, b, c, d], [0, 1, 2, 0, 2, 3])
G, M, S_ = Mesh(), Mesh(), Mesh() # the ground; what is painted on it; what stands on it and throws a shadow
# classes: 0 carriageway 1 pavement 2 square 3 yard or lot 4 ballast 5 green 6 concrete 7 platform 8 roof of a platform 9 steel, painted | painted: 0 white 1 yellow 2 patch dark 3 patch light 4 manhole 5 green strip 6 tactile
V = lambda u, y, w, c, ao=255, nx=0, nz=0, e=0: (u, y, w, e, c, ao, int(round(nx * 127)), int(round(nz * 127)))
def clip(p, *b):
    try: return clip_by_rect(p, *b)
    except Exception: return p.buffer(0).intersection(Box(*b))
def flat(m, g, c, y, step=16, ao=255, tol=.04, wide=0):
    for p in polys(simplify(g, tol)):
        a, b, d, e = p.bounds
        for i in range(int(math.floor(a / step)), int(math.ceil(d / step))):
            for j in range(int(math.floor(b / step)), int(math.ceil(e / step))):
                q = clip(p, i * step, j * step, (i + 1) * step, (j + 1) * step) if (d - a > step or e - b > step) else p
                for t in polys(q if q.is_valid else q.buffer(0)):
                    if t.area < .003: continue
                    r = [list(t.exterior.coords)[:-1]] + [list(h.coords)[:-1] for h in t.interiors]; pts = [k for h in r for k in h]; idx = earcut.triangulate_float64(np.array(pts), np.cumsum([len(h) for h in r]).astype(np.uint32)).tolist()
                    for k in range(0, len(idx), 3): # all the same way round, seen from above
                        A, B_, C = (pts[idx[k + z]] for z in range(3))
                        if (B_[0] - A[0]) * (C[1] - A[1]) - (B_[1] - A[1]) * (C[0] - A[0]) > 0: idx[k + 1], idx[k + 2] = idx[k + 2], idx[k + 1]
                    m.tri([V(u, y(u, w), w, c, ao(u, w) if callable(ao) else ao, e=wide) for u, w in pts], idx)
            if not (d - a > step or e - b > step): break
def rings(g, tol=.04): return [list(r.coords) for p in polys(simplify(g, tol)) for r in [shapely_orient(p).exterior, *shapely_orient(p).interiors]]
from shapely.geometry.polygon import orient
shapely_orient = lambda p: orient(p, 1.)
def cut(a, b, step=16): n = max(1, int(math.ceil(math.dist(a, b) / step))); return [((a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n), (a[0] + (b[0] - a[0]) * (k + 1) / n, a[1] + (b[1] - a[1]) * (k + 1) / n)) for k in range(n)]
def wall(m, a, b, y0, y1, c, out=1, ao0=150, ao1=255): # a standing face between a and b, looking to the right of the way a -> b (out = 1: outside of a ring that runs the positive way)
    L = math.dist(a, b)
    if L < .02: return
    nx, nz = (b[1] - a[1]) / L * out, -(b[0] - a[0]) / L * out; q = [V(a[0], y0(*a), a[1], c, ao0, nx, nz), V(b[0], y0(*b), b[1], c, ao0, nx, nz), V(b[0], y1(*b), b[1], c, ao1, nx, nz), V(a[0], y1(*a), a[1], c, ao1, nx, nz)]
    m.quad(*(q if out < 0 else q[::-1]))
def edge(g, y0, y1, c, keep=None, **k): # faces all round a shape
    for r in rings(g):
        for a, b in zip(r, r[1:]):
            if keep and not keep(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)): continue
            for p, q in cut(a, b): wall(m_, p, q, y0, y1, c, **k)
m_ = G; up = lambda u, w: hs(u, w) + YUP
inside = lambda q: P.box.buffer(-.5).contains(Point(q)); under = P.cwall.buffer(1).intersection(P.yard.union(P.cor)).intersection(P.box)
flat(G, unary_union([P.cw, P.cwall.intersection(P.box).difference(P.yard)]), 0, hs); flat(G, P.cwall.intersection(P.yard).intersection(P.box), 0, hs, ao=70); print('road', G.n)
kerb = P.pave.difference(P.pave.buffer(-.18)).intersection(P.cw.buffer(.25)); flat(G, P.pave.difference(kerb), 1, up); flat(G, kerb, 6, up); cwb = prep(P.cw.buffer(.06)); on = lambda q: abs(q[1]) < 230 and cwb.contains(Point(q)) and inside(q)
edge(P.pave, hs, up, 6, on, ao0=170); print('pavement', G.n)
svc = P.plaza.intersection(Box(-900, 0, 900, STATION['svc'])); sq = P.plaza.difference(svc) # beside the yard run service roads and ramps; the rest is paved squares
flat(G, sq, 2, up); edge(sq, hs, up, 6, on, ao0=170); flat(G, svc, 3, hs); flat(G, P.lot.difference(P.bld.buffer(-1.5)), 3, lambda u, w: hs(u, w) + .03, tol=.12); flat(G, P.cor.intersection(P.box).difference(P.cwall).difference(P.cor.buffer(-1) if len(P.more) else Box(-215, -40, 215, 40)), 3, lambda u, w: hs(u, w) - .02, tol=.12, ao=110); print('lots', G.n)
for p in P.med: q = p.buffer(-.16); flat(G, p.difference(q), 6, up); flat(G, q, 5 if p.area > 25 else 6, lambda u, w: hs(u, w) + YUP + .02); edge(p, hs, up, 6, inside, ao0=170)
# the yard: raised, with a wall down to the street that opens where a street passes under it
Y = P.yard; ytop = lambda u, w: max(yr(u) + YB, hs(u, w) + .15); flat(G, Y, 4, ytop, tol=.08); ub = prep(under.buffer(.4)); yb = prep(P.cor.buffer(.8)); coping = Y.difference(Y.buffer(-.35)).difference(P.cor.buffer(1)); flat(G, coping, 6, lambda u, w: ytop(u, w) + .35, tol=.08); edge(Y.buffer(-.35), ytop, lambda u, w: ytop(u, w) + .35, 6, lambda q: inside(q) and not P.cor.buffer(1.2).contains(Point(q)), out=-1)
for r in rings(Y, .08):
    for a, b in zip(r, r[1:]):
        for p, q in cut(a, b, 4):
            c = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
            if not P.box.buffer(-.3).contains(Point(c)) or yb.contains(Point(c)): continue
            t = lambda u, w: ytop(u, w) + .35; wall(G, p, q, (lambda u, w: max(hs(u, w), ytop(u, w) - 1.25)) if ub.contains(Point(c)) else (lambda u, w: hs(u, w) - .3), t, 6, ao0=120)
flat(G, under.intersection(Y), 6, lambda u, w: max(hs(u, w), ytop(u, w) - 1.25), ao=60); print('yard', G.n)
# ---- the platforms of the other lines, with roof, posts and the yellow line
GR, G = G, S_; m_ = S_; posts = []; tubes = []; KIT = []
for p in P.plat:
    p = p.buffer(-.5).simplify(.6); r = p.minimum_rotated_rectangle; c = list(r.exterior.coords); k = 0 if math.dist(c[0], c[1]) > math.dist(c[1], c[2]) else 1; a, b = c[k], c[k + 1]; L = math.dist(a, b); du = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); dw = (-du[1], du[0]); mid = r.centroid
    y1 = lambda u, w: yr(u) + .34 + .92; yt = lambda u, w: y1(u, w) + 3.9; e1 = p.buffer(-.12); flat(G, e1, 7, y1); flat(G, p.difference(e1), 6, y1); edge(p, lambda u, w: y1(u, w) - .35, y1, 6, ao0=200); edge(p.buffer(-.3), lambda u, w: yr(u) + YB, lambda u, w: y1(u, w) - .35, 6, ao0=60, ao1=90)
    ye = p.buffer(-.95).difference(p.buffer(-1.25)); flat(M, ye, 6, lambda u, w: y1(u, w) + .006, wide=.3); flat(M, p.buffer(-.12).difference(p.buffer(-.24)), 0, lambda u, w: y1(u, w) + .006, wide=.12)
    rf = p.buffer(.25, join_style=2); flat(G, rf, 8, yt); edge(rf, lambda u, w: yt(u, w) - .4, yt, 9, ao0=235)
    n0 = len(G.i); flat(G, rf, 9, lambda u, w: yt(u, w) - .4, ao=120); q = G.i[n0:]; G.i[n0:] = [z for t in range(0, len(q), 3) for z in (q[t], q[t + 2], q[t + 1])] # its underside
    n = max(1, int(L // 9)); KIT.append((mid, du, dw, L, p, y1, yt)); half = min(math.dist(c[0], c[1]), math.dist(c[1], c[2])) / 2
    for i in range(n + 1):
        t = (i / n - .5) * (L - 3)
        for s in ((-1, 1) if half > 3.6 else (0,)):
            x, z = mid.x + du[0] * t + dw[0] * s * 1.9, mid.y + du[1] * t + dw[1] * s * 1.9
            if p.buffer(-.8).contains(Point(x, z)): posts.append((x, y1(x, z), z, 3.5))
        for s in (-1, 1):
            x, z = mid.x + du[0] * t + dw[0] * s * min(half - 1.4, 3.2), mid.y + du[1] * t + dw[1] * s * min(half - 1.4, 3.2)
            if p.contains(Point(x, z)): tubes.append((x, yt(x, z) - .47, z, du[0], du[1]))
for x, y, z, h in posts:
    q = [(x - .11, z - .11), (x + .11, z - .11), (x + .11, z + .11), (x - .11, z + .11), (x - .11, z - .11)]
    for a, b in zip(q, q[1:]): wall(G, a, b, lambda u, w: y, lambda u, w: y + h, 9, ao0=200, ao1=150)
for x, y, z, a, b in tubes: # the lamps under the roof: class 10 shines at night
    q = [(x + a * s * .62 - b * t * .09, z + b * s * .62 + a * t * .09) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; G.quad(*[V(u, y, w, 10) for u, w in q])
print('platforms', G.n, len(posts), 'posts')
# ---- lines on the road
C = {}; key = lambda p: (round(p[0], 1), round(p[1], 1))
for p, l, W in P.info:
    a, b = key(l.coords[0]), key(l.coords[-1]); C.setdefault(a, []).append((l, W, 0)); C.setdefault(b, []).append((l, W, 1))
used = set(); ROADS = []; ZEB = []; JN = []; STP = []
def grow(l, W, end): # follow a street through points where only two pieces meet
    pts = list(l.coords)[::-1] if end == 0 else list(l.coords); used.add(id(l)); 
    while True:
        k = key(pts[-1]); J = C[k]
        if len(J) != 2: return pts, len(J)
        o = [j for j in J if id(j[0]) not in used]
        if not o: return pts, 2
        l2, W2, e2 = o[0]; used.add(id(l2)); c = list(l2.coords); pts += (c if e2 == 0 else c[::-1])[1:]
for p, l, W in P.info:
    if id(l) in used: continue
    f, n1 = grow(l, W, 1); used.discard(id(l)); g, n0 = grow(l, W, 0); g = g[::-1]; k = len(list(l.coords)); ROADS.append((LineString(g + f[k:]) if len(g) + len(f) > k else l, n0, n1))
cwl = P.cw.buffer(.02).boundary; cwp = prep(P.cw); PAT = []; stops = []; lanes = []; nz = 0
def ribbon(m, pts, wd, c, y=None, ao=255):
    y = y or (lambda u, w: hs(u, w) + .012)
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b)
        if L < .03: continue
        nx, nz = -(b[1] - a[1]) / L * wd / 2, (b[0] - a[0]) / L * wd / 2; q = [(a[0] + nx, a[1] + nz), (b[0] + nx, b[1] + nz), (b[0] - nx, b[1] - nz), (a[0] - nx, a[1] - nz)]; m.quad(*[V(u, y(u, w), w, c, ao, e=wd) for u, w in q])
def seg(l, s0, s1, o, step=6): # a line o metres to the right of l, from s0 to s1
    n = max(1, int(math.ceil((s1 - s0) / step))); r = []
    for i in range(n + 1):
        s = s0 + (s1 - s0) * i / n; p = l.interpolate(s); a, b = l.interpolate(max(0, s - 1)), l.interpolate(min(l.length, s + 1)); d = math.hypot(b.x - a.x, b.y - a.y) or 1; oo = o(s) if callable(o) else o; r.append((p.x - (b.y - a.y) / d * oo, p.y + (b.x - a.x) / d * oo))
    return r
def rays(l, s): # how far the kerbs are on both sides
    p = l.interpolate(s); a, b = l.interpolate(max(0, s - 1)), l.interpolate(min(l.length, s + 1)); d = math.hypot(b.x - a.x, b.y - a.y) or 1; o = []
    for sg in (1, -1):
        q = LineString([(p.x, p.y), (p.x - (b.y - a.y) / d * 30 * sg, p.y + (b.x - a.x) / d * 30 * sg)]).intersection(P.cwall)
        L = [g for g in lines([q]) if g.distance(p) < .3]; o.append(L[0].length if L else 0)
    return o
def put(pts, wd, c): # only where there is carriageway
    for a, b in zip(pts, pts[1:]):
        if cwp.contains(Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)): ribbon(M, [a, b], wd, c)
ntrim = 0
for l, n0, n1 in ROADS:
    if l.length < 9 or not l.intersects(P.box): continue
    S = np.arange(1, l.length, 2.); R = np.array([rays(l, s) for s in S]); ok = R.min(1) > .5
    if ok.sum() < 3: continue
    r, q = np.median(R[ok, 0]), np.median(R[ok, 1]); W = r + q; free = (R[:, 0] < r * 1.22 + .8) & (R[:, 1] < q * 1.22 + .8) & ok; I = np.nonzero(free)[0]
    if len(I) < 3: continue
    s0, s1 = S[I[0]], S[I[-1]]; big = W > 9.5; e = []
    if s1 - s0 < 8: continue
    zeb = []
    for s, n, d in ((s0, n0, 1), (s1, n1, -1)): # zebra crossing, then the line where the traffic stops (left-hand traffic)
        if n < 3 or l.length < 18 and not big: e.append(s); continue
        s += d * .6
        if W > 5.2 and s1 - s0 > 22:
            y0, y1 = -q + .35, r - .35; k = int((y1 - y0) / .9); f = (y1 - y0 - k * .9 + .45) / 2; ln = 4. if big else 3.
            for i in range(k): put(seg(l, min(s, s + d * ln), max(s, s + d * ln), y0 + f + .225 + i * .9, 9), .45, 0)
            nz += 1; zeb.append(s + d * ln / 2); s += d * (ln + 2)
        a, b = ((.12, r - .4) if d < 0 else (-q + .4, -.12)) if W > 5.2 else (-q + .4, r - .4) # right of the way for l running forward is +; on the left keeps who drives towards the end
        a, b = ((-q + .4, -.12) if d < 0 else (.12, r - .4)) if W > 5.2 else (a, b)
        p0, p1 = seg(l, s, s + .01, a)[0], seg(l, s, s + .01, b)[0]
        if W > 4.2: put([p0, p1], .45 if W > 5.2 else .3, 0); stops.append((s, d)); z_ = seg(l, s, s + 1, 0); STP.append((z_[0], math.atan2(z_[-1][1] - z_[0][1], z_[-1][0] - z_[0][0]) + (math.pi if d > 0 else 0)))
        e.append(s + d * .3)
    a, b = e
    if b - a < 5: continue
    at = lambda s, k: float(np.interp(s, S[ok], R[ok, k])); lo = lambda m: (lambda s: min(at(s, 0), r * 1.3 + .5) - m); hi = lambda m: (lambda s: -(min(at(s, 1), q * 1.3 + .5) - m))
    if W > 3.6: put(seg(l, a, b, lo(.55 if W < 9.5 else .45), 4), .15, 0); put(seg(l, a, b, hi(.55 if W < 9.5 else .45), 4), .15, 0)
    n = max(1, int((min(r, q) - .4) // 3.1)) if W > 5.6 else 0; medn = any(m.distance(l.interpolate((a + b) / 2)) < 2.5 for m in P.med if m.length > 30) if n > 1 else False
    loop = W < 15 and sq.distance(l.interpolate((a + b) / 2)) < 11
    if n == 1 and not loop: put(seg(l, a, b, 0), .15, 1) if W > 8 else [put(seg(l, s, min(b, s + 5), 0), .15, 0) for s in np.arange(a, b, 10)]
    if n > 1:
        if not medn: put(seg(l, a, b, .13), .15, 1); put(seg(l, a, b, -.13), .15, 1)
        else: put(seg(l, a, b, .75), .15, 0); put(seg(l, a, b, -.75), .15, 0)
        for sg, half in ((1, r), (-1, q)):
            w = (half - .5) / n
            for k in range(1, n):
                for s in np.arange(a, b, 10):
                    solid = (s > b - 30 and sg < 0) or (s < a + 30 and sg > 0); put(seg(l, s, min(b, s + (10 if solid else 5)), sg * (k * w + .1)), .15, 1 if solid else 0)
            for k in range(n): # an arrow in every lane before the stop, straight on or with a turn
                s = (b - 9) if sg < 0 else (a + 9); d = 1 if sg < 0 else -1; o = sg * (k + .5) * w
                if (n1 if sg < 0 else n0) < 3 or b - a < 45: continue
                put(seg(l, min(s, s - d * 3), max(s, s - d * 3), o), .16, 0); p = seg(l, s, s + .01, o)[0]; h = seg(l, s + d * 2 * .9, s + d * 2 * .9 + .01, o)[0]; x = ((h[0] - p[0]) / 1.8, (h[1] - p[1]) / 1.8); t = [(p[0] - x[1] * .38, p[1] + x[0] * .38), h, (p[0] + x[1] * .38, p[1] - x[0] * .38)]
                if cwp.contains(Point(h)): M.tri([V(u, hs(u, w_) + .012, w_, 0, e=.5) for u, w_ in t], [0, 1, 2] if (t[1][0] - t[0][0]) * (t[2][1] - t[0][1]) - (t[1][1] - t[0][1]) * (t[2][0] - t[0][0]) < 0 else [0, 2, 1])
    lanes.append((l, a, b, r, q, n, W, medn)); ZEB.append((l, r, q, zeb)); JN.append((n0, n1))
    for s in np.arange(a, b, 1) if abs(l.centroid.y) < 170 else (): # mended strips and patches, manholes: every old street has them
        if rnd.random() < .028: L_ = rnd.uniform(3, 26 if W > 6 else 12); o = rnd.uniform(-q + .9, r - .9); put(seg(l, s, min(b, s + L_), o), rnd.choice((.5, .6, .9, 1.4)), rnd.choice((2, 2, 3)))
        if rnd.random() < .035: o = rnd.uniform(-q + .8, r - .8); p = seg(l, s, s + .01, o)[0]; t = [(p[0] + math.cos(k * math.pi / 4) * .32, p[1] + math.sin(k * math.pi / 4) * .32) for k in range(8)]; M.tri([V(u, hs(u, w) + .014, w, 4, e=.6) for u, w in t], [z for k in range(1, 7) for z in (0, k + 1, k)]) if cwp.contains(Point(p)) else None
# car parks and cars; portals and wires over the other lines
lamps, cars = [], []; bp = prep(P.bld.buffer(.6)); PAL = [0] * 9 + [1] * 5 + [2] * 5 + [3] * 3 + [4, 5, 6]
def car(u, w, a, kind=None, col=None): cars.append((u, hs(u, w), w, a + rnd.uniform(-.02, .02), rnd.choice((0, 0, 1, 1, 2, 2, 3)) if kind is None else kind, rnd.choice(PAL) if col is None else col)); c_, s_ = math.cos(a) * 2., math.sin(a) * 2.; ribbon(M, [(u - c_, w - s_), (u + c_, w + s_)], 1.75, 5, lambda u, w: hs(u, w) + .02) # the dark under it
for u0, u1, w0, w1, ax, full in E_['parks']:
    L_, B_ = (u1 - u0, w1 - w0) if ax == 'u' else (w1 - w0, u1 - u0); rows = [2.6, B_ - 2.6] if B_ < 17 else [2.6, B_ / 2 - 2.55, B_ / 2 + 2.55, B_ - 2.6]; f = (lambda a, b: (u0 + a, w0 + b)) if ax == 'u' else (lambda a, b: (u0 + b, w0 + a)); n = int(L_ // 2.5)
    for r_, b in enumerate(rows):
        for k in range(n + 1):
            p, q = f(k * 2.5, b - 2.4), f(k * 2.5, b + 2.4)
            if not bp.contains(Point(p)) and not bp.contains(Point(q)): ribbon(M, [p, q], .12, 0, lambda u, w: hs(u, w) + .045)
            c = f(k * 2.5 + 1.25, b)
            if k < n and rnd.random() < full and not bp.contains(Point(c)): car(*c, (math.pi / 2 if ax == 'u' else 0) + (math.pi if rnd.random() < .5 else 0))
for u0, u1, w in E_['taxis']:
    for u in np.arange(u0, u1, 5.6): car(u, w, math.pi, 4, 1 if rnd.random() < .8 else 0)
for l, a, b, r, q, n, W, medn in lanes: # waiting at the line; a few stand at the kerb
    if W < 7 or b - a < 40: continue
    for sg, half in ((1, r), (-1, q)):
        w_ = (half - .5) / max(1, n); red = rnd.random() < .6
        for k in range(max(1, n)):
            s = 2.6
            while False and red and s < min(30, b - a - 12) and rnd.random() < .62: # the page's own traffic waits here now
                ss_ = a + s if sg > 0 else b - s; p, t = seg(l, ss_, ss_ + .01, sg * (k + .5) * w_)[0], l.interpolate(min(l.length, ss_ + .5)); t0 = l.interpolate(ss_); an = math.atan2(t.y - t0.y, t.x - t0.x) + (math.pi if sg > 0 else 0)
                if cwp.contains(Point(p)): car(*p, an)
                s += rnd.uniform(6, 7.4)
        for s in np.arange(a + 34, b - 34, 7):
            if rnd.random() < .1: p = seg(l, s, s + .01, sg * (half - 1.1))[0]; t = l.interpolate(s + .5); t0 = l.interpolate(s); cwp.contains(Point(p)) and car(*p, math.atan2(t.y - t0.y, t.x - t0.x) + (math.pi if sg > 0 else 0), rnd.choice((0, 1, 2, 3, 3)))
print(len(cars), 'cars'); TT = STRtree(P.TR); pp = [prep(p.buffer(.3)) for p in P.plat]
def box3(a, b, y, wd, hg, c=9): # a beam from a to b, its underside at y
    L_ = math.dist(a, b); nx, nz = -(b[1] - a[1]) / L_ * wd / 2, (b[0] - a[0]) / L_ * wd / 2; q = [(a[0] + nx, a[1] + nz), (b[0] + nx, b[1] + nz), (b[0] - nx, b[1] - nz), (a[0] - nx, a[1] - nz)]
    for i, j in ((0, 1), (2, 3), (1, 2), (3, 0)): e_, f_ = q[i], q[j]; k = ((f_[1] - e_[1]), -(f_[0] - e_[0])); wall(G, e_, f_, lambda u, w: y, lambda u, w: y + hg, c, out=1 if k[0] * ((e_[0] + f_[0]) / 2 - (a[0] + b[0]) / 2) + k[1] * ((e_[1] + f_[1]) / 2 - (a[1] + b[1]) / 2) > 0 else -1, ao0=200, ao1=230)
    G.quad(V(*q[0][:1], y + hg, q[0][1], c), V(q[1][0], y + hg, q[1][1], c), V(q[2][0], y + hg, q[2][1], c), V(q[3][0], y + hg, q[3][1], c)); G.quad(*[V(z[0], y, z[1], c, 110) for z in q[::-1]])
def post(u, w, y0, y1, r=.16, c=9):
    q = [(u - r, w - r), (u + r, w - r), (u + r, w + r), (u - r, w + r), (u - r, w - r)]
    for a, b in zip(q, q[1:]): wall(G, a, b, lambda u, w: y0, lambda u, w: y1, c, ao0=170, ao1=235)
np_ = 0
for u in np.arange(B[0] + 12, B[2], 43.):
    for g in lines([LineString([(u, B[1]), (u, B[3])]).intersection(Y.buffer(-.7))]):
        c = list(g.coords); w0, w1 = sorted((c[0][1], c[-1][1])); 
        if w1 - w0 < 7: continue
        xs = sorted({round(z.y, 1) for i in TT.query(g) for z in [P.TR[i].intersection(LineString([(u, w0), (u, w1)]))] if z.geom_type == 'Point'}); y = yr(u); legs = [w0 + .1, w1 - .1]; k = w0 + 13
        for a, b in zip(xs, xs[1:]):
            if b - a > 3.6 and (a + b) / 2 > k and (a + b) / 2 < w1 - 9 and not any(p.contains(Point(u, (a + b) / 2)) for p in pp): legs.append((a + b) / 2); k = (a + b) / 2 + 13
        for w in legs: post(u, w, y + YB, y + 7.1, .11)
        for yb_ in (7.0, 7.62): box3((u, w0), (u, w1), y + yb_, .11, .11)
        n_ = max(2, int((w1 - w0) / .9)); np_ += 1
        for i in range(n_): # the lattice between the two
            a_, b_ = w0 + (w1 - w0) * i / n_, w0 + (w1 - w0) * (i + 1) / n_; lo, hi = (y + 7.08, y + 7.64) if i % 2 else (y + 7.64, y + 7.08); q = [V(u, lo, a_, 9, 220, 1), V(u, hi, b_, 9, 220, 1), V(u, hi + .07, b_, 9, 220, 1), V(u, lo + .07, a_, 9, 220, 1)]; G.quad(*q); G.quad(*[V(*z[:3], 9, 220, -1) for z in q[::-1]])
        for w in xs: post(u, w + .12, y + 5.9, y + 7.0, .035)
for l in P.TR: # contact wire and the one that carries it
    s = 0
    while s < l.length - 4:
        e = min(l.length, s + 21.5); a, b = l.interpolate(s), l.interpolate(e)
        for y0, y1, t in ((5.2, 5.2, .02), (6.1, 6.1, .018)):
            if P.box.contains(a) and P.box.contains(b): ya, yb = yr(a.x) + y0, yr(b.x) + y1; M.quad(V(a.x, ya, a.y, 7, e=.02), V(b.x, yb, b.y, 7, e=.02), V(b.x, yb + .024, b.y, 7, e=.02), V(a.x, ya + .024, a.y, 7, e=.02))
        s = e
ry = lambda u, w: hs(0, -30) + STATION.get('roof', 5.55) # on the roof of the station's own low building: a rim, cooling units, pipes, a hatch
for pg in polys(P.hall):
    if pg.area < 300: continue
    r_ = pg.simplify(.1).buffer(-.12); edge(r_, ry, lambda u, w: ry(u, w) + .45, 6, out=-1); flat(G, pg.buffer(.03).difference(r_), 6, lambda u, w: ry(u, w) + .45); edge(pg.buffer(.03), lambda u, w: ry(u, w) - .5, lambda u, w: ry(u, w) + .45, 6)
    a, b, c, d = pg.bounds; k = 0
    while k < pg.area / 70:
        u, w = rnd.uniform(a, c), rnd.uniform(b, d); k += 1
        if not pg.buffer(-2.6).contains(Point(u, w)): continue
        L_, wd, h = rnd.choice(((1.9, .8, 1.6), (2.8, 1.1, 1.75), (1.2, .5, .9), (3.4, 1.6, 2.1))); box3((u - L_ / 2, w), (u + L_ / 2, w), ry(u, w) + .12, wd, h, 9 if rnd.random() < .7 else 6)
        if rnd.random() < .4: box3((u, w + wd / 2), (u, min(d - 1, w + rnd.uniform(3, 9))), ry(u, w) + .15, .3, .22, 9)
print(np_, 'portals')
# what stands and hangs on those platforms: beams under the roof, boards with trains and names, benches, drink machines, a stall (where exactly is made up)
def crate(x, z, du, dw, l_, w_, y, h_, c): a, b = (x - du[0] * l_ / 2, z - du[1] * l_ / 2), (x + du[0] * l_ / 2, z + du[1] * l_ / 2); box3(a, b, y, w_, h_, c)
if len(P.more):
    for mid, du, dw, L, p, y1, yt in KIT:
        ins = prep(p.buffer(-1.5)); f = lambda t, s: (mid.x + du[0] * t + dw[0] * s, mid.y + du[1] * t + dw[1] * s)
        if L < 60: continue
        for t in np.arange(-L / 2 + 3, L / 2 - 3, 4.5):
            g = LineString([f(t, -9), f(t, 9)]).intersection(p.buffer(.1)); g = max(lines([g]), key=lambda q: q.length, default=None)
            if g is not None and g.length > 3: c = list(g.coords); box3(c[0], c[-1], yt(*c[0]) - .62, .14, .24)
        for i, t in enumerate(np.arange(-L / 2 + 12, L / 2 - 12, 11.)):
            x, z = f(t, 0)
            if not ins.contains(Point(x, z)): continue
            y = y1(x, z); k = i % 6
            if k in (0, 3): crate(x, z, dw, du, 2.6, .16, y + 2.75, .52, 11); crate(x, z, dw, du, .05, .05, y + 3.25, .35, 9)
            elif k == 1: [crate(*f(t, s), du, dw, 2.4, .42, y + .38, .08, 12) for s in (-.3, .3)]; crate(x, z, du, dw, 2.4, .08, y + .42, .46, 12); crate(x, z, du, dw, 2.2, .3, y, .38, 9)
            elif k == 2: crate(x, z, du, dw, 2.4, .78, y, 1.85, 13)
            elif k == 4: crate(x, z, du, dw, 1.6, .12, y + .75, 1.1, 11); [crate(*f(t + s, 0), du, dw, .06, .06, y, 1.85, 9) for s in (-.8, .8)]
            elif i % 12 == 5: crate(x, z, du, dw, 6.4, 2.6, y, 2.6, 14)
# the yellow blocks for the blind along the middle of the wide pavements
for p in polys(P.pave.buffer(-1.25)):
    if p.area > 3 and abs(p.centroid.y) < 200: 
        for r in rings(p, .1): 
            for a, b in zip(r, r[1:]):
                if P.cw.distance(Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)) < 1.6: ribbon(M, [q for z in cut(a, b, 16) for q in z], .3, 6, lambda u, w: up(u, w) + .008)
print('painted', M.n, nz, 'crossings', len(lanes), 'streets')
# ---- things that stand about: lamps and trees along the streets, cars; seen on the aerial photo where noted
yd = prep(Y.union(P.cor).buffer(1)); bp = prep(P.bld.buffer(.9))
for l, a, b, r, q, n, W, medn in lanes:
    big = W > 9.5
    for sg, half in ((1, r), (-1, q)):
        s = a + 6 + (0 if sg > 0 else 11 if big else 17)
        while s < b - 3:
            o = sg * (half + (.75 if big else .25)); p = seg(l, s, s + .01, o)[0]; t = seg(l, s, s + .01, 0)[0]
            if not yd.contains(Point(p)) and P.box.contains(Point(p)) and (big or W > 5.2 and sg > 0) and not bp.contains(Point(p)): lamps.append((p[0], hs(*p) + (YUP if big else 0), p[1], math.atan2(t[1] - p[1], t[0] - p[0]), 9 if big else 6, 2.4 if big else 1.2))
            s += 30 if big else 34
def out(m):
    Q = {}; idx = []; vs = [] # equal corners once
    for v in m.v:
        k = (round(v[0] * 50), round(v[1] * 100), round(v[2] * 50), round(v[3] * 1000)) + tuple(v[4:])
        if k not in Q: Q[k] = len(vs); vs.append(k)
        idx.append(Q[k])
    a = np.array(vs, dtype=np.int64); I = np.array([idx[k] for k in m.i], dtype=np.uint32).reshape(-1, 3); I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]
    ce = a[I].mean(1); col = np.clip(((ce[:, 0] / 50 - B[0]) // 124).astype(int), 0, 9); col = col * 2 + (ce[:, 2] > 0); od = np.lexsort((np.floor(ce[:, 2] / 5000), col)); I = I[od]; cols = np.searchsorted(col[od], np.arange(21)) * 3; order = np.full(len(vs), -1); u, f = np.unique(I.ravel(), return_index=True); order[u[np.argsort(f)]] = np.arange(len(u)); a = a[u[np.argsort(f)]]; I = order[I] # ten stretches along the line, each side of it apart: what lies behind one's back is left out whole
    ext = [[*(a[I[s // 3:e // 3].ravel()][:, k].min() if e > s else 0 for k in (0, 1, 2)), *(a[I[s // 3:e // 3].ravel()][:, k].max() if e > s else 0 for k in (0, 1, 2))] for s, e in zip(cols, cols[1:])]
    return a[:, :4].astype(np.int16), np.stack([a[:, 4], a[:, 5], a[:, 6] & 255, a[:, 7] & 255], 1).astype(np.uint8), I.astype(np.uint32), [*cols.tolist(), *(int(v) for e in ext for v in e)]
def blob(m):
    p, k, I, cl = out(m); print('mesh', len(p), 'corners', len(I), 'triangles'); return [len(p), len(I) * 3, *cl], p.tobytes() + k.tobytes() + I.tobytes()
h0, b0 = blob(GR); h1, b1 = blob(M); h2, b2 = blob(S_); raw = np.array([3, *h0, *h1, *h2], np.int32).tobytes() + b0 + b1 + b2; open(OUT + f'/{PK}.bin', 'wb').write(gzip.compress(raw, 9)); print('ng.bin', len(raw) >> 10, 'KB ->', os.path.getsize(OUT + f'/{PK}.bin') >> 10)
trk = [];  # the other lines' tracks as the page's yard tracks: lat, lon, rail foot height, height over the street, size against the Shinkansen's
for l in P.TR:
    l = l.simplify(.04); c = [q for a, b in zip(l.coords, l.coords[1:]) for q in [z[0] for z in cut(a, b, 24)]] + [l.coords[-1]]; trk.append([[*[round(v, 7) for v in P.ll(*q)], round(yr(q[0]), 2)] for q in c])
json.dump(dict(name=P.st['name'], lat=P.st['lat'], lon=P.st['lon'], dir=[round(v, 6) for v in P.D], box=[round(v, 1) for v in B], tracks=trk, yard=[[[round(v, 1) for v in q] for q in p.exterior.coords] for p in polys(simplify(Y, .5))], lamps=[[round(float(v), 2) for v in l] for l in lamps], cars=[[round(float(v), 2) for v in l] for l in cars], gauge=round(1.067 / 1.435, 4)), open(OUT + f'/{PK}.json', 'w'), separators=(',', ':')); print('tracks', os.path.getsize(OUT + f'/{PK}.json') >> 10, 'KB', round(time.time() - T0, 1), 's')
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'traffic.py')).read())
import pickle; pickle.dump(dict(lamps=lamps, lanes=lanes, hs=(GU, GW, HG), P={k: getattr(P, k) for k in ('cw', 'pave', 'plaza', 'lot', 'yard', 'cor', 'bld', 'med', 'plat', 'hall', 'box', 'D', 'N', 'shin', 'st', 'blds')}), open(TMP + '/plan.pkl', 'wb'))
