# The shape of a house as a list of four-cornered faces. x: along the front, y: up, z: toward the front (the sunny side); metres.
import math, numpy as np
from tex import RECT, S
from tex2 import RECT2
TILE, WALL, PART, SLATE, METAL, SIDE, PART2, PIC = range(8)    # layers of the texture; the pictures of the walls (two houses a layer) come after the surfaces
BLK = [-1.3]                          # how far the footing goes into the ground, for slopes
class House:
    def __init__(h, name, roof=TILE, wall=WALL, sw=None, rk=1): h.name = name; h.q = []; h.win = 0; h.roof, h.wall, h.sw, h.rk = roof, wall, sw or {}, rk # sw: which part to take in place of another; rk: how heavy the ridge is
    # tags: r roofs and what belongs to them, w walls, b balcony, a things on the wall, k thin things (antenna); lv: also drawn at level 1 (and 2: its place in the far version, 3: only there)
    def add(h, P, uv, layer, tk=0, tag='a', lv=0, win=0): h.q.append(dict(P=np.array(P, float), uv=np.array(uv, float), layer=layer, tk=tk, tag=tag, lv=lv, win=win))
    def region(h, n, a=0, b=1, c=0, d=1): x, y, w, t = RECT[n] if n in RECT else RECT2[n]; g = .012; u0, u1, v0, v1 = (x + g) / 5.12, (x + w - g) / 5.12, 1 - (y + t - g) / 5.12, 1 - (y + g) / 5.12; U = lambda s: u0 + (u1 - u0) * s; V = lambda s: v0 + (v1 - v0) * s; return [(U(a), V(c)), (U(b), V(c)), (U(b), V(d)), (U(a), V(d))]
    def face(h, P, m, **k): # P: four corners, against the clock seen from outside, starting at the lower left
        P = [np.array(p, float) for p in P]; m = h.sw.get(m, m) if isinstance(m, str) else (h.sw.get(m[0], m[0]), *m[1:]); L = PART2 if (m if isinstance(m, str) else m[0]) in RECT2 else PART
        if m == 'wall': o = P[0]; e = P[1] - P[0]; e = e / (np.linalg.norm(e) or 1); h.add(P, [(float((p - o) @ e) / 4 + o[0] * .13 + o[2] * .17, p[1] / 4) for p in P], h.wall, 1, **k)
        elif m == 'tile': o = P[0]; e = P[1] - P[0]; e = e / (np.linalg.norm(e) or 1); n = np.cross(P[1] - P[0], P[2] - P[0]); n /= np.linalg.norm(n); f = np.cross(n, e); h.add(P, [(float((p - o) @ e) / 2.2, float((p - o) @ f) / 2.115) for p in P], h.roof, 0, **k)
        elif isinstance(m, tuple): h.add(P, h.region(*m), L, 0, **k)
        else: h.add(P, h.region(m), L, 0, **k)
def frame(B, side): # (u to the right seen from outside, y, d outward) -> point
    x0, x1, z0, z1 = B; return {'f': (lambda u, y, d=0: (x0 + u, y, z1 + d), x1 - x0), 'r': (lambda u, y, d=0: (x1 + d, y, z1 - u), z1 - z0), 'b': (lambda u, y, d=0: (x1 - u, y, z0 - d), x1 - x0), 'l': (lambda u, y, d=0: (x0 - d, y, z0 + u), z1 - z0)}[side]
def slab(h, F, u0, u1, y0, y1, d0, d1, m, side='bronze', faces='flrtu', **k): # a box standing out from a wall
    if 'f' in faces: h.face([F(u0, y0, d1), F(u1, y0, d1), F(u1, y1, d1), F(u0, y1, d1)], m, **k)
    if 'l' in faces: h.face([F(u0, y0, d0), F(u0, y0, d1), F(u0, y1, d1), F(u0, y1, d0)], side, **k)
    if 'r' in faces: h.face([F(u1, y0, d1), F(u1, y0, d0), F(u1, y1, d0), F(u1, y1, d1)], side, **k)
    if 't' in faces: h.face([F(u0, y1, d1), F(u1, y1, d1), F(u1, y1, d0), F(u0, y1, d0)], side, **k)
    if 'u' in faces: h.face([F(u0, y0, d0), F(u1, y0, d0), F(u1, y0, d1), F(u0, y0, d1)], side, **k)
def window(h, F, uc, y, n, hood=.34, case=None):
    w, t = (RECT if n in RECT else RECT2)[n][2:]; h.win += 1; slab(h, F, uc - w / 2, uc + w / 2, y, y + t, 0, .06, n, win=h.win)
    if case: a = uc - w / 2 - .93 if case == 'l' else uc + w / 2 - .02; slab(h, F, a, a + .95, y, y + t, 0, .15, 'SH', 'brown')
    if hood: a, b = uc - w / 2 - .12 - (.9 if case == 'l' else 0), uc + w / 2 + .12 + (.9 if case == 'r' else 0); h.face([F(a, y + t + .05, hood), F(b, y + t + .05, hood), F(b, y + t + .17, 0), F(a, y + t + .17, 0)], 'brown'); h.face([F(a, y + t + .03, 0), F(b, y + t + .03, 0), F(b, y + t + .0, hood), F(a, y + t + .0, hood)], 'brown'); h.face([F(a, y + t, hood), F(b, y + t, hood), F(b, y + t + .05, hood), F(a, y + t + .05, hood)], 'bronze')
def beam(h, a, b, w, t, m, up=(0, 1, 0), tag='r', lv=0, under=False): # a ridge of tiles from a to b, lying on the roof
    a, b = np.array(a, float), np.array(b, float); e = b - a; L = np.linalg.norm(e); e /= L; s = np.cross(e, up); s /= np.linalg.norm(s); u = np.cross(s, e); s = s * w / 2 * (h.rk + 1) / 2; u = u * t * h.rk; n = L / .55
    for sd in (1, -1): A, B = (a, b) if sd > 0 else (b, a); h.face([A + s * sd, B + s * sd, B + s * sd * .72 + u, A + s * sd * .72 + u], (m, 0, 1, 0, .72), tag=tag, lv=lv)
    h.face([a + s * .72 + u, b + s * .72 + u, b - s * .72 + u, a - s * .72 + u], (m, 0, 1, .72, 1), tag=tag, lv=lv)
    for A, sd in ((a, 1), (b, -1)): h.face([A - s * sd, A + s * sd, A + s * sd * .72 + u, A - s * sd * .72 + u], (m, .1, .4, 0, .9), tag=tag)
def edge(h, a, b, out, t=.17, gut=True): # fascia board and gutter along an eave from a to b (left to right seen from outside); out: outward direction
    a, b, o = (np.array(v, float) for v in (a, b, out)); d = np.array([0, -t, 0]); h.face([a + d, b + d, b, a], 'brown', tag='r', lv=1)
    if gut: g = o * .11; c = np.array([0, -.03, 0]); e = np.array([0, -.12, 0]); h.face([a + e + g, b + e + g, b + c + g, a + c + g], 'bronze', tag='r'); h.face([a + e, b + e, b + e + g, a + e + g], 'bronze', tag='r'); h.face([a + c + g, b + c + g, b + c, a + c], 'dark', tag='r')
def plane(h, P, lv, t=.17): # one slope: tiles above, boards below
    h.face(P, 'tile', tag='r', lv=lv); D = [np.array(p, float) - [0, t, 0] for p in P]; h.face([D[1], D[0], D[3], D[2]], 'SO', tag='r', lv=1)
def gable(h, B, y, p, ov, og, axis='x', lv=2, only=None, ridge=True): # 切妻
    x0, x1, z0, z1 = B
    M = (lambda q: q) if axis == 'x' else (lambda q: (-q[2], q[1], q[0])); xa, xb, za, zb = (x0, x1, z0, z1) if axis == 'x' else (z0, z1, -x1, -x0) # local: the ridge runs along x
    zm = (za + zb) / 2; hw = (zb - za) / 2; up = .16; ye = y + up - ov * p; yr = y + up + hw * p; X0, X1 = xa - og, xb + og; W = lambda *q: M(q); D = lambda q: np.array(M(q), float)
    ends = [s for s in (-1, 1) if not only or s in only]; X0 = X0 if -1 in ends else xa; X1 = X1 if 1 in ends else xb
    plane(h, [W(X0, ye, zb + ov), W(X1, ye, zb + ov), W(X1, yr, zm), W(X0, yr, zm)], lv); plane(h, [W(X1, ye, za - ov), W(X0, ye, za - ov), W(X0, yr, zm), W(X1, yr, zm)], lv)
    edge(h, W(X0, ye, zb + ov), W(X1, ye, zb + ov), D((0, 0, 1)) - D((0, 0, 0))); edge(h, W(X1, ye, za - ov), W(X0, ye, za - ov), D((0, 0, -1)) - D((0, 0, 0)))
    for s in ends: # the wall under the gable, the verge boards
        x, X = (xb, X1) if s > 0 else (xa, X0); a, b = (zb, za) if s > 0 else (za, zb); oa, ob = (ov, -ov) if s > 0 else (-ov, ov)
        h.face([W(x, y, a), W(x, y, b), W(x, yr - .1, zm), W(x, yr - .1, zm)], 'wall', tag='w', lv=lv)
        for q0, q1, y0, y1 in ((a + oa, zm, ye, yr), (zm, b + ob, yr, ye)): h.face([W(X, y0 - .22, q0), W(X, y1 - .22, q1), W(X, y1 + .02, q1), W(X, y0 + .02, q0)], 'brown', tag='r', lv=1)
    if ridge: beam(h, W(X0 - .02, yr - .05, zm), W(X1 + .02, yr - .05, zm), .30, .30, 'ridge', lv=1)
    return yr
def hip(h, B, y, p, ov, lv=2): # 寄棟
    x0, x1, z0, z1 = B; hw = (z1 - z0) / 2; zm = (z0 + z1) / 2; up = .16; ye = y + up - ov * p; yr = y + up + hw * p; X0, X1, Z0, Z1 = x0 - ov, x1 + ov, z0 - ov, z1 + ov; r0, r1 = min(x0 + hw, (x0 + x1) / 2), max(x1 - hw, (x0 + x1) / 2); R0, R1 = (r0, yr, zm), (r1, yr, zm)
    A, C, D, E = (X0, ye, Z1), (X1, ye, Z1), (X1, ye, Z0), (X0, ye, Z0)
    plane(h, [A, C, R1, R0], lv); plane(h, [D, E, R0, R1], lv); plane(h, [C, D, R1, R1], lv); plane(h, [E, A, R0, R0], lv)
    edge(h, A, C, (0, 0, 1)); edge(h, C, D, (1, 0, 0)); edge(h, D, E, (0, 0, -1)); edge(h, E, A, (-1, 0, 0)); lift = np.array([0, -.06, 0])
    for q, r in ((A, R0), (C, R1), (D, R1), (E, R0)): beam(h, np.array(q) + lift + [0, .03, 0], np.array(r) + lift, .22, .17, 'ridge', lv=1)
    if r1 - r0 > .1: beam(h, (r0 - .1, yr - .05, zm), (r1 + .1, yr - .05, zm), .30, .30, 'ridge', lv=1)
    return yr
def skirt(h, O, U, sides, y, p, ov, og=.3, lv=2): # 下屋: the roof between the wall of the lower floor (O) and the upper floor (U), round the corners between neighbouring sides
    dep = {'f': O[3] - U[3], 'r': O[1] - U[1], 'b': U[2] - O[2], 'l': U[0] - O[0]}; m = sum(dep[s] for s in sides) / len(sides); yu = y + .14 + m * p; ye = y + .14 - ov * p; nx = {'f': 'r', 'r': 'b', 'b': 'l', 'l': 'f'}; pv = {v: k for k, v in nx.items()}
    for s in sides:
        G, L = frame(U, s); Fo, Lo = frame(O, s); d = dep[s]; a = -(dep[pv[s]] + ov) if pv[s] in sides else -og - (dep[pv[s]] if dep[pv[s]] > 0 else 0); b = L + (dep[nx[s]] + ov) if nx[s] in sides else L + og + (dep[nx[s]] if dep[nx[s]] > 0 else 0)
        a1 = 0 if pv[s] in sides else a; b1 = L if nx[s] in sides else b; P = [G(a, ye, d + ov), G(b, ye, d + ov), G(b1, yu, 0), G(a1, yu, 0)]; plane(h, P, lv, .15); o = np.array(G(0, 0, 1)) - np.array(G(0, 0, 0)); edge(h, P[0], P[1], o, .15)
        beam(h, G(max(a1, a), yu - .05, .08), G(b1, yu - .05, .08), .2, .16, 'ridge', lv=0) # flashing tiles where it meets the wall
        for end, q in ((pv[s] not in sides, a), (nx[s] not in sides, b)):
            if not end: continue
            i = q == a; w0 = 0 if i else L; wq = a + og if i else b - og; tri = [G(wq, y - .2, 0), G(wq, y - .2, d), G(wq, y + .1, d), G(wq, yu - .05, 0)]; h.face(tri if i else [tri[1], tri[0], tri[3], tri[2]], 'wall', tag='w', lv=1)
            v = [G(q, yu - .2, 0), G(q, ye - .2, d + ov), G(q, ye + .02, d + ov), G(q, yu + .02, 0)]; h.face(v if i else [v[1], v[0], v[3], v[2]], 'brown', tag='r', lv=1)
        if nx[s] in sides: beam(h, np.array(P[1]) + [0, -.03, 0], np.array(P[2]) + [0, -.06, 0], .2, .15, 'ridge', lv=1)
    return yu
def walls(h, B, y0, y1, sides='frbl', lv=2, foot=True):
    for s in sides:
        F, L = frame(B, s); h.face([F(0, y0), F(L, y0), F(L, y1), F(0, y1)], 'wall', tag='w', lv=lv)
        if foot:
            n = max(1, round(L / 3)); h.face([F(.02, BLK[0], -.03), F(L - .02, BLK[0], -.03), F(L - .02, 0, -.03), F(.02, 0, -.03)], 'conc', tag='w', lv=1)
            for i in range(n): h.face([F(.02 + (L - .04) * i / n, 0, -.03), F(.02 + (L - .04) * (i + 1) / n, 0, -.03), F(.02 + (L - .04) * (i + 1) / n, y0, -.03), F(.02 + (L - .04) * i / n, y0, -.03)], 'FD', tag='w', lv=1 if i == 0 and n == 1 else 0)
def balcony(h, F, u0, u1, y, d, hh=1.05, legs=0):
    n = max(1, round((u1 - u0) / .72)); m = max(1, round(d / .72)); k = dict(tag='b', lv=1); yb = y + .08
    for i in range(n): a, b = (u0 + (u1 - u0) * (i + j) / n for j in (0, 1)); h.face([F(a, yb, d), F(b, yb, d), F(b, y + hh, d), F(a, y + hh, d)], 'rail', **k); h.face([F(b, yb, d - .04), F(a, yb, d - .04), F(a, y + hh, d - .04), F(b, y + hh, d - .04)], 'rail', tag='b')
    for i in range(m): a, b = (d * (i + j) / m for j in (0, 1)); h.face([F(u0, yb, a), F(u0, yb, b), F(u0, y + hh, b), F(u0, y + hh, a)], 'rail', **k); h.face([F(u1, yb, b), F(u1, yb, a), F(u1, y + hh, a), F(u1, y + hh, b)], 'rail', **k)
    slab(h, F, u0 - .04, u1 + .04, y - .04, y + .08, 0, d + .04, 'bronze', 'bronze', tag='b', lv=1); slab(h, F, u0 - .03, u1 + .03, y + hh, y + hh + .06, d - .07, d + .03, 'bronze', 'bronze', tag='b'); slab(h, F, u0 - .03, u0 + .04, y + hh, y + hh + .06, 0, d, 'bronze', 'bronze', tag='b'); slab(h, F, u1 - .04, u1 + .03, y + hh, y + hh + .06, 0, d, 'bronze', 'bronze', tag='b')
    for i in range(legs): u = u0 + .1 + (u1 - u0 - .2) * i / max(1, legs - 1); slab(h, F, u - .03, u + .03, y - .9, y, d - .1, d - .03, 'bronze', 'bronze', 'flr', tag='b')
def unit(h, F, u, y, d=.12): slab(h, F, u, u + .8, y, y + .6, d, d + .3, 'AC', 'white', tag='a'); slab(h, F, u + .05, u + .75, y - .1, y, d + .03, d + .27, 'dark', 'dark', 'flr')
def pipe(h, F, u, y0, y1, d=.05, m='bronze', w=.07, **k): slab(h, F, u - w / 2, u + w / 2, y0, y1, d, d + w, m, m, 'flr', **k)
def antenna(h, x, y, z, t=1.7): # a Yagi aerial on the ridge
    bar = lambda a, b, w: [h.face(P, 'alu', tag='k') for P in rod(a, b, w)]; bar((x, y, z), (x, y + t, z), .035); bar((x - .1, y + t - .1, z - .75), (x - .1, y + t - .1, z + .65), .025)
    for i in range(7): zz = z - .7 + i * .21; w = .30 - i * .018; bar((x - .1 - w, y + t - .1, zz), (x - .1 + w, y + t - .1, zz), .014)
def rod(a, b, w):
    a, b = np.array(a, float), np.array(b, float); e = b - a; e /= np.linalg.norm(e); s = np.cross(e, (0, 1, 0) if abs(e[1]) < .9 else (1, 0, 0)); s /= np.linalg.norm(s); u = np.cross(s, e); c = [s * w / 2, u * w / 2]; o = []
    for i in range(3): t0, t1 = 2 * math.pi * i / 3, 2 * math.pi * (i + 1) / 3; p, q = (c[0] * math.cos(t) + c[1] * math.sin(t) for t in (t0, t1)); o.append([a + q, a + p, b + p, b + q])
    return o
HF, Y1, Y2 = .42, 3.0, 5.72
def porch(h, F, u, w=2.2, d=1.05, y=2.62): # roof over the front door, steps
    h.face([F(u - w / 2, y, d), F(u + w / 2, y, d), F(u + w / 2, y + .42, 0), F(u - w / 2, y + .42, 0)], 'tile', tag='r', lv=1); h.face([F(u - w / 2, y - .02, 0), F(u + w / 2, y - .02, 0), F(u + w / 2, y - .12, d), F(u - w / 2, y - .12, d)], 'SO', tag='r'); slab(h, F, u - w / 2, u + w / 2, y - .13, y + .01, d - .02, d, 'brown', 'brown', 'f', tag='r', lv=1)
    for s in (-1, 1): q = u + s * w / 2; v = [F(q, y - .1, 0), F(q, y - .1, d), F(q, y + .02, d), F(q, y + .44, 0)]; h.face(v if s < 0 else [v[1], v[0], v[3], v[2]], 'brown', tag='r'); a = u + s * (w / 2 - .12) - .055; slab(h, F, a, a + .11, .2, y - .1, d - .25, d - .14, 'brown', 'brown', 'flr') if 1 else 0
def steps(h, F, u, d=1.1): slab(h, F, u - 1.1, u + 1.1, -.2, .20, 0, d, 'step', 'conc', 'flrt'); slab(h, F, u - .95, u + .95, .2, .38, 0, .45, 'step', 'conc', 'flrt')
def A(): # wide, gable, the upper floor set back in front and to the right, a balcony over the lower roof
    h = House('A'); O = (-5.0, 5.0, -3.64, 3.64); U = (-5.0, 3.2, -3.64, 2.28); walls(h, O, HF, Y1); Ff, Lf = frame(O, 'f'); Fr, Lr = frame(O, 'r'); Fb, Lb = frame(O, 'b'); Fl, Ll = frame(O, 'l'); G, Lg = frame(U, 'f'); Gr, _ = frame(U, 'r')
    yu = skirt(h, O, U, 'fr', Y1, .40, .62); walls(h, U, yu - .05, Y2, 'fr', foot=False); walls(h, U, Y1, Y2, 'bl', foot=False); yr = gable(h, U, Y2, .45, .68, .48)
    window(h, Ff, 2.0, HF, 'WL', .0, 'r'); window(h, Ff, 5.3, HF, 'WL', .0); steps(h, Ff, 8.35); h.win += 1; slab(h, Ff, 8.35 - .875, 8.35 + .875, .38, .38 + 2.2, 0, .06, 'DR', win=h.win)
    window(h, G, 2.1, yu + .02, 'WL', 0, 'r'); window(h, G, 6.1, 4.15, 'WA', .34); balcony(h, G, .35, 4.35, yu - .1, 1.12, legs=3); unit(h, G, 3.35, yu + .0, .3)
    window(h, Fr, 1.6, 1.25, 'WA', .34); window(h, Fr, 5.3, 1.3, 'WG', .34); window(h, Gr, 3.1, 4.2, 'WB', .34); window(h, Fl, 1.7, 1.25, 'WB', .34, 'r'); window(h, Fl, 5.5, 4.15, 'WA', .34); window(h, Fl, 2.1, 4.4, 'WS', .3)
    window(h, Fb, 1.5, 1.45, 'WS', .3); window(h, Fb, 3.2, 1.45, 'WG', .3); h.win += 1; slab(h, Fb, 4.75, 5.55, .42, 1.96, 0, .05, 'BD', win=h.win); window(h, Fb, 7.6, 1.3, 'WB', .34); window(h, Fb, 3.4, 4.45, 'WS', .3); window(h, Fb, 5.6, 4.2, 'WA', .34); window(h, Fb, 8.5, 4.45, 'WS', .3); unit(h, Fb, 8.7, .1)
    pipe(h, Ff, .12, 0, Y1 - .2); pipe(h, Fr, Lr - .12, 0, Y1 - .2); pipe(h, Fb, Lb - .15, 0, Y2 - .2); pipe(h, Fb, 2.02, Y1, Y2 - .2); pipe(h, Fl, .12, 0, Y2 - .1, m='white', w=.09); antenna(h, 2.2, yr, -.68); return h, O
def B(): # squarer, hipped, the lower floor wider in front and on the left
    h = House('B'); O = (-4.1, 4.1, -3.64, 3.64); U = (-2.75, 4.1, -3.64, 2.5); walls(h, O, HF, Y1); Ff, Lf = frame(O, 'f'); Fr, Lr = frame(O, 'r'); Fb, Lb = frame(O, 'b'); Fl, Ll = frame(O, 'l'); G, Lg = frame(U, 'f'); Gl, _ = frame(U, 'l'); Gr, _ = frame(U, 'r')
    yu = skirt(h, O, U, 'lf', Y1, .40, .6); walls(h, U, yu - .05, Y2, 'fl', foot=False); walls(h, U, Y1, Y2, 'br', foot=False); yr = hip(h, U, Y2, .42, .68)
    steps(h, Ff, 1.45); h.win += 1; slab(h, Ff, 1.45 - .875, 1.45 + .875, .38, 2.58, 0, .06, 'DR', win=h.win); window(h, Ff, 5.3, HF, 'WL', 0, 'l'); window(h, G, 1.75, 4.15, 'WA', .34); window(h, G, 4.9, yu + .02, 'WL', 0); balcony(h, G, 3.4, 6.4, yu - .1, 1.0, legs=2)
    window(h, Fl, 2.2, 1.3, 'WG', .34); window(h, Fl, 5.2, 1.25, 'WA', .34); window(h, Gl, 3.6, 4.15, 'WB', .34); window(h, Fr, 1.9, 1.25, 'WA', .34, 'r'); window(h, Fr, 5.8, 1.45, 'WS', .3); window(h, Fr, 2.1, 4.15, 'WB', .34); window(h, Fr, 5.6, 4.4, 'WS', .3); unit(h, Fr, 3.6, .1)
    h.win += 1; slab(h, Fb, 1.0, 1.8, .42, 1.96, 0, .05, 'BD', win=h.win); window(h, Fb, 3.4, 1.35, 'WG', .3); window(h, Fb, 6.3, 1.45, 'WS', .3); window(h, Fb, 2.3, 4.15, 'WA', .34); window(h, Fb, 5.2, 4.4, 'WS', .3)
    pipe(h, Fr, .12, 0, Y2 - .2); pipe(h, Fb, .15, 0, Y2 - .2); pipe(h, Fl, .12, 0, Y1 - .2); pipe(h, Fr, Lr - .3, .4, Y2, m='white', w=.09); antenna(h, 1.6, yr - .1, -.6); return h, O
def C(): # narrow, both floors the same, hipped, a small roof over the door
    h = House('C'); O = (-3.64, 3.64, -3.2, 3.2); walls(h, O, HF, Y2); Ff, Lf = frame(O, 'f'); Fr, Lr = frame(O, 'r'); Fb, Lb = frame(O, 'b'); Fl, Ll = frame(O, 'l'); yr = hip(h, O, Y2, .42, .62)
    for F, L in ((Ff, Lf), (Fr, Lr), (Fb, Lb), (Fl, Ll)): slab(h, F, 0, L, Y1 - .02, Y1 + .12, 0, .035, 'brown', 'brown', 'ftu')
    steps(h, Ff, 5.75); h.win += 1; slab(h, Ff, 5.75 - .875, 5.75 + .875, .38, 2.58, 0, .06, 'DR', win=h.win); porch(h, Ff, 5.75, y=2.72); window(h, Ff, 2.2, HF, 'WL', .34, 'r'); window(h, Ff, 2.3, 3.32, 'WL', 0); balcony(h, Ff, .3, 4.3, 3.22, .95); window(h, Ff, 5.9, 4.15, 'WA', .3)
    window(h, Fr, 1.8, 1.25, 'WA', .34); window(h, Fr, 4.8, 1.45, 'WG', .3); window(h, Fr, 2.6, 4.15, 'WB', .3); window(h, Fl, 1.8, 1.45, 'WS', .3); window(h, Fl, 4.5, 1.25, 'WB', .34); window(h, Fl, 4.3, 4.15, 'WA', .3)
    window(h, Fb, 1.6, 1.45, 'WS', .3); h.win += 1; slab(h, Fb, 2.9, 3.7, .42, 1.96, 0, .05, 'BD', win=h.win); window(h, Fb, 5.6, 1.35, 'WG', .3); window(h, Fb, 1.9, 4.2, 'WB', .3); window(h, Fb, 5.4, 4.4, 'WS', .3); unit(h, Fb, 6.2, .1)
    pipe(h, Ff, .12, 0, Y2 - .2); pipe(h, Fb, .15, 0, Y2 - .2); pipe(h, Fr, Lr - .2, 0, Y2 - .2, m='white', w=.09); antenna(h, -.8, yr, -.6); return h, O
def D(): # after the house in Numazu: a wing with its own gable to the front, the lower roof running round it
    h = House('D'); O = (-4.55, 4.55, -3.64, 3.64); U = (-4.55, 3.2, -3.64, 1.9); V = (-4.55, -.95, 1.9, 3.64); walls(h, O, HF, Y1); Ff, Lf = frame(O, 'f'); Fr, Lr = frame(O, 'r'); Fb, Lb = frame(O, 'b'); Fl, Ll = frame(O, 'l'); G, Lg = frame(U, 'f'); Gr, _ = frame(U, 'r'); W, _ = frame(V, 'f'); Wr, _ = frame(V, 'r')
    yu = skirt(h, (-.95, 4.55, -3.64, 3.64), (-.95, 3.2, -3.64, 1.9), 'fr', Y1, .38, .62, og=0); walls(h, U, yu - .05, Y2, 'fr', foot=False); walls(h, V, Y1, Y2, 'f', foot=False); walls(h, V, Y1 - .3, Y2, 'r', foot=False); walls(h, U, Y1, Y2, 'b', foot=False)
    F2, _ = frame((-4.55, 3.2, -3.64, 3.64), 'l'); h.face([F2(0, Y1), F2(7.28, Y1), F2(7.28, Y2), F2(0, Y2)], 'wall', tag='w', lv=2); yr = gable(h, U, Y2, .45, .68, .48); gable(h, (-4.55, -.95, -.6, 3.64), Y2, .45, .55, .55, axis='z', only=(1,))
    window(h, Ff, 1.85, 1.0, 'WA', .34, 'r'); slab(h, Ff, .3, 3.3, Y1 - .05, Y1 + .1, 0, .04, 'brown', 'brown', 'ftu'); window(h, W, 1.8, 4.05, 'WA', .34, 'l'); window(h, Ff, 5.2, HF, 'WL', 0); steps(h, Ff, 7.85); h.win += 1; slab(h, Ff, 7.85 - .875, 7.85 + .875, .38, 2.58, 0, .06, 'DR', win=h.win)
    window(h, G, 5.8, 4.1, 'WB', .34); window(h, Fr, 1.9, 1.25, 'WB', .34); window(h, Fr, 5.4, 1.3, 'WG', .3); window(h, Gr, 2.9, 4.15, 'WA', .34, 'l'); window(h, Fl, 2.0, 1.4, 'WS', .3); window(h, Fl, 5.0, HF, 'WL', .34); window(h, Fl, 1.9, 4.15, 'WB', .34); window(h, Fl, 5.3, 3.3, 'WL', 0); balcony(h, Fl, 3.7, 6.9, 3.25, .9)
    h.win += 1; slab(h, Fb, 2.6, 3.4, .42, 1.96, 0, .05, 'BD', win=h.win); window(h, Fb, 1.2, 1.4, 'WS', .3); window(h, Fb, 5.2, 1.3, 'WG', .3); window(h, Fb, 7.7, 1.25, 'WA', .34); window(h, Fb, 3.4, 4.2, 'WA', .34); window(h, Fb, 6.8, 4.4, 'WS', .3); unit(h, Fb, 6.0, .1); unit(h, Gr, .4, yu + .05, .2)
    pipe(h, Ff, .12, 0, Y2 - .2); pipe(h, Ff, 3.48, 0, Y1 - .1); pipe(h, Fr, Lr - .12, 0, Y1 - .2); pipe(h, Fb, Lb - .15, 0, Y2 - .2); pipe(h, Fl, .2, .4, Y2 - .1, m='white', w=.09); antenna(h, 1.6, yr, -.87); return h, O
def door(h, F, u, m='MD', y=.38): w, t = (RECT if m in RECT else RECT2)[m][2:]; h.win += 1; slab(h, F, u - w / 2, u + w / 2, y, y + t, 0, .06, m, win=h.win)
def new(h, F, u, y, n, box=False): # a window of a newer house, with or without a slim case for the shutter
    window(h, F, u, y, n, 0); w, t = RECT2[n][2:]; box and slab(h, F, u - w / 2 - .04, u + w / 2 + .04, y + t, y + t + .2, 0, .17, 'silver', 'silver')
def panel(h, F, u0, u1, y, d, hh=1.05): # a balcony with a closed front
    n = max(1, round((u1 - u0) / 1.2)); k = dict(tag='b', lv=1)
    for i in range(n): a, b = (u0 + (u1 - u0) * (i + j) / n for j in (0, 1)); h.face([F(a, y, d), F(b, y, d), F(b, y + hh, d), F(a, y + hh, d)], 'PN', **k)
    h.face([F(u1, y, d - .06), F(u0, y, d - .06), F(u0, y + hh, d - .06), F(u1, y + hh, d - .06)], 'silver', tag='b'); h.face([F(u0, y, 0), F(u0, y, d), F(u0, y + hh, d), F(u0, y + hh, 0)], 'PN', **k); h.face([F(u1, y, d), F(u1, y, 0), F(u1, y + hh, 0), F(u1, y + hh, d)], 'PN', **k)
    slab(h, F, u0 - .03, u1 + .03, y - .14, y, 0, d + .03, 'silver', 'silver', tag='b', lv=1); slab(h, F, u0 - .02, u1 + .02, y + hh, y + hh + .05, d - .08, d + .02, 'silver', 'silver', tag='b')
def slope(h, B, y, p, ov, back=True, lv=2): # 片流れ: one slope, high in front (or at the back)
    x0, x1, z0, z1 = B; s = 1 if back else -1; lo, hi = (z0, z1) if back else (z1, z0); d = z1 - z0; up = .12; ye = y + up - ov * p; yr = y + up + (d + ov) * p; X0, X1 = x0 - ov, x1 + ov; a, b = (X1, X0) if back else (X0, X1); zl, zh = lo - s * ov, hi + s * ov
    plane(h, [(a, ye, zl), (b, ye, zl), (b, yr, zh), (a, yr, zh)], lv, .14); edge(h, (a, ye, zl), (b, ye, zl), (0, 0, -s), .14); h.face([(b, yr - .16, zh), (a, yr - .16, zh), (a, yr + .02, zh), (b, yr + .02, zh)], 'brown', tag='r', lv=1)
    yt = y + d * p; q0, q1 = (x0, x1) if back else (x1, x0); h.face([(q0, y, hi), (q1, y, hi), (q1, yt, hi), (q0, yt, hi)], 'wall', tag='w', lv=lv)
    for X, x, e in ((X0, x0, -1), (X1, x1, 1)):
        t = [(x, y, z0), (x, y, z1), (x, yt, hi), (x, yt, hi)]; v = [(X, ye - .16, zl), (X, yr - .16, zh), (X, yr + .02, zh), (X, ye + .02, zl)]; fwd = (e < 0); t = t if fwd else [t[1], t[0], t[2], t[2]]; v = v if fwd == back else [v[1], v[0], v[3], v[2]]; h.face(t, 'wall', tag='w', lv=lv); h.face(v, 'brown', tag='r', lv=1)
    return yr
def flatroof(h, B, y, e=.35, lv=2): # a flat roof behind a low wall
    x0, x1, z0, z1 = B; h.face([(x0, y - .1, z1), (x1, y - .1, z1), (x1, y - .1, z0), (x0, y - .1, z0)], 'deck', tag='r', lv=lv)
    for s in 'frbl': F, L = frame(B, s); h.face([F(0, y, 0), F(L, y, 0), F(L, y + e, 0), F(0, y + e, 0)], 'wall', tag='w', lv=lv); slab(h, F, -.03, L + .03, y + e, y + e + .06, -.16, .05, 'silver', 'silver', 'fbtu', tag='r', lv=0); h.face([F(L, y - .1, -.14), F(0, y - .1, -.14), F(0, y + e, -.14), F(L, y + e, -.14)], 'silver', tag='r')
    return y + e
def sides(O): return [frame(O, s) for s in 'frbl']
OLD = {}; NEW = dict(brown='silver', bronze='silver', ridge='cap', SO='white', conc='conc'); DARK = dict(NEW, brown='black', bronze='black')
def E(): # farmhouse: broad, the lower roof running all the way round, hipped
    h = House('E'); O = (-6.5, 6.5, -4.3, 4.3); U = (-4.7, 4.7, -2.9, 2.75); walls(h, O, HF, Y1); (Ff, Lf), (Fr, Lr), (Fb, Lb), (Fl, Ll) = sides(O); G, Lg = frame(U, 'f'); Gb, _ = frame(U, 'b'); Gl, _ = frame(U, 'l'); Gr, _ = frame(U, 'r')
    yu = skirt(h, O, U, 'frbl', Y1, .42, .8); walls(h, U, yu - .05, 6.0, 'frbl', foot=False); yr = hip(h, U, 6.0, .48, .85); window(h, Ff, 1.9, HF, 'WL', 0); window(h, Ff, 4.7, HF, 'WL', 0, 'r'); steps(h, Ff, 8.5); door(h, Ff, 8.5, 'DR'); window(h, Ff, 11.3, HF, 'WL', 0)
    for u in (2.0, 4.7, 7.4): window(h, G, u, 4.55, 'WA', .3)
    window(h, Fl, 2.2, 1.3, 'WG', .3); window(h, Fl, 5.9, HF, 'WL', .3); window(h, Fr, 2.3, 1.2, 'WA', .34); window(h, Fr, 6.2, 1.4, 'WS', .3); window(h, Gl, 2.8, 4.6, 'WB', .3); window(h, Gr, 2.8, 4.6, 'WB', .3); window(h, Fb, 1.8, 1.4, 'WS', .3); door(h, Fb, 4.0, 'BD'); window(h, Fb, 6.6, 1.3, 'WG', .3); window(h, Fb, 9.2, 1.3, 'WB', .34); window(h, Fb, 11.6, 1.4, 'WS', .3); window(h, Gb, 2.4, 4.6, 'WA', .3); window(h, Gb, 6.8, 4.7, 'WS', .3)
    unit(h, Fb, 10.2, .1); pipe(h, Ff, .12, 0, Y1 - .3); pipe(h, Fb, .15, 0, Y1 - .3); antenna(h, -2.2, yr, -.6); return h, O
def F(): # 平屋: one floor
    h = House('F'); O = (-5.5, 5.5, -3.64, 3.64); y = 3.15; walls(h, O, HF, y); (Ff, Lf), (Fr, Lr), (Fb, Lb), (Fl, Ll) = sides(O); yr = hip(h, O, y, .46, .8); window(h, Ff, 1.8, HF, 'WL', 0, 'r'); window(h, Ff, 5.1, HF, 'WL', 0); steps(h, Ff, 7.8); door(h, Ff, 7.8, 'DR'); window(h, Ff, 9.9, 1.2, 'WA', .3)
    window(h, Fr, 2.0, 1.25, 'WA', .3); window(h, Fr, 5.4, 1.4, 'WS', .3); window(h, Fl, 2.0, 1.35, 'WG', .3); window(h, Fl, 5.2, 1.25, 'WB', .3); window(h, Fb, 1.6, 1.4, 'WS', .3); door(h, Fb, 3.4, 'BD'); window(h, Fb, 5.6, 1.35, 'WG', .3); window(h, Fb, 8.8, 1.25, 'WA', .3); unit(h, Fb, 7.0, .1); pipe(h, Ff, .12, 0, y - .2); pipe(h, Fb, .15, 0, y - .2); antenna(h, 1.4, yr, -.5); return h, O
def G(): # newer house, boards and slates, both floors the same, a closed balcony
    h = House('G', SLATE, SIDE, NEW, .35); O = (-4.55, 4.55, -3.64, 3.64); y = 5.9; walls(h, O, HF, y); (Ff, Lf), (Fr, Lr), (Fb, Lb), (Fl, Ll) = sides(O); yr = gable(h, O, y, .5, .5, .4); steps(h, Ff, 7.6); door(h, Ff, 7.6); slab(h, Ff, 6.5, 8.7, 2.75, 2.9, 0, 1.1, 'silver', 'silver', tag='r', lv=1); new(h, Ff, 1.6, HF, 'ML', True); new(h, Ff, 4.3, HF, 'ML', True)
    new(h, Ff, 1.7, 3.45, 'ML'); new(h, Ff, 4.3, 3.45, 'ML'); panel(h, Ff, .5, 5.5, 3.35, 1.0); new(h, Ff, 7.6, 4.2, 'MA'); new(h, Fr, 1.8, 1.3, 'MA'); new(h, Fr, 4.6, 1.6, 'MS'); new(h, Fr, 6.2, 1.6, 'MS'); new(h, Fr, 2.0, 4.2, 'MV'); new(h, Fr, 5.2, 4.2, 'MA'); new(h, Fl, 2.0, 1.2, 'MA', True); new(h, Fl, 5.4, 1.4, 'MB'); new(h, Fl, 3.6, 4.2, 'MA'); new(h, Fb, 1.4, 1.6, 'MS'); new(h, Fb, 3.6, 1.4, 'MB'); new(h, Fb, 7.4, 1.6, 'MS'); new(h, Fb, 2.2, 4.3, 'MS'); new(h, Fb, 4.6, 4.3, 'MS'); new(h, Fb, 7.2, 4.2, 'MA')
    unit(h, Fb, 5.2, .1); unit(h, Fr, 3.0, .1); [pipe(h, F_, u, 0, y - .2, m='white') for F_, u in ((Ff, .12), (Fb, .15))]; return h, O
def H(): # newer house, square, hipped slates
    h = House('H', SLATE, SIDE, DARK, .35); O = (-4.1, 4.1, -4.1, 4.1); y = 5.9; walls(h, O, HF, y); (Ff, Lf), (Fr, Lr), (Fb, Lb), (Fl, Ll) = sides(O); yr = hip(h, O, y, .42, .5); steps(h, Ff, 2.0); door(h, Ff, 2.0); slab(h, Ff, .8, 3.2, 2.75, 2.88, 0, 1.2, 'black', 'black', tag='r', lv=1); new(h, Ff, 5.6, HF, 'ML', True); new(h, Ff, 2.0, 4.2, 'MA'); new(h, Ff, 5.6, 3.5, 'ML'); panel(h, Ff, 4.0, 7.6, 3.4, 1.0)
    new(h, Fr, 2.0, 1.3, 'MA', True); new(h, Fr, 5.8, 1.6, 'MS'); new(h, Fr, 2.0, 4.2, 'MA'); new(h, Fr, 4.4, 4.2, 'MV'); new(h, Fr, 6.4, 4.3, 'MS'); new(h, Fl, 2.4, 1.4, 'MB'); new(h, Fl, 5.8, 1.2, 'MA', True); new(h, Fl, 2.2, 4.2, 'MA'); new(h, Fl, 6.2, 4.3, 'MS'); new(h, Fb, 1.6, 1.6, 'MS'); new(h, Fb, 4.0, 1.4, 'MB'); new(h, Fb, 6.6, 1.6, 'MS'); new(h, Fb, 2.0, 4.3, 'MS'); new(h, Fb, 5.6, 4.2, 'MA')
    unit(h, Fl, 3.7, .1); unit(h, Fb, 5.2, .1); [pipe(h, F_, u, 0, y - .2, m='black') for F_, u in ((Ff, .12), (Fb, .15))]; return h, O
def I(): # box-like house of the last years: one slope of metal, tall narrow windows
    h = House('I', METAL, SIDE, DARK, .3); O = (-3.64, 3.64, -3.64, 3.64); y = 5.7; walls(h, O, HF, y); (Ff, Lf), (Fr, Lr), (Fb, Lb), (Fl, Ll) = sides(O); yr = slope(h, O, y, .16, .3); steps(h, Ff, 5.7); door(h, Ff, 5.7); slab(h, Ff, 4.7, 6.8, 2.7, 2.82, 0, 1.0, 'black', 'black', tag='r', lv=1); new(h, Ff, 1.9, HF, 'ML', True); new(h, Ff, 1.9, 3.5, 'ML'); panel(h, Ff, .4, 4.0, 3.4, .95); [new(h, Ff, u, 4.2, 'MV') for u in (5.0, 5.7, 6.4)]
    new(h, Fr, 1.4, 1.2, 'MV'); new(h, Fr, 2.2, 1.2, 'MV'); new(h, Fr, 5.0, 1.6, 'MS'); new(h, Fr, 2.0, 4.2, 'MA'); new(h, Fr, 5.6, 4.3, 'MS'); new(h, Fl, 1.6, 1.6, 'MS'); new(h, Fl, 4.8, 1.2, 'MA', True); new(h, Fl, 2.0, 4.2, 'MV'); new(h, Fl, 5.2, 4.2, 'MA'); new(h, Fb, 1.6, 1.6, 'MS'); new(h, Fb, 3.6, 1.4, 'MB'); new(h, Fb, 6.0, 1.6, 'MS'); new(h, Fb, 1.8, 4.3, 'MS'); new(h, Fb, 5.2, 4.2, 'MA'); unit(h, Fr, 3.2, .1); pipe(h, Fb, .15, 0, y - .1, m='black'); pipe(h, Fb, Lb - .15, 0, y - .1, m='black'); return h, O
def J(): # newer house with its gable to the front
    h = House('J', SLATE, SIDE, NEW, .35); O = (-3.64, 3.64, -4.55, 4.55); y = 5.8; walls(h, O, HF, y); (Ff, Lf), (Fr, Lr), (Fb, Lb), (Fl, Ll) = sides(O); yr = gable(h, O, y, .55, .45, .4, axis='z'); steps(h, Ff, 1.6); door(h, Ff, 1.6); slab(h, Ff, .6, 2.7, 2.75, 2.9, 0, 1.1, 'silver', 'silver', tag='r', lv=1); new(h, Ff, 4.9, HF, 'ML', True); new(h, Ff, 4.9, 3.5, 'ML'); panel(h, Ff, 2.9, 6.9, 3.4, 1.0); new(h, Ff, 1.6, 4.2, 'MV')
    new(h, Fr, 2.0, 1.2, 'MA', True); new(h, Fr, 4.8, 1.4, 'MB'); new(h, Fr, 7.4, 1.6, 'MS'); new(h, Fr, 2.0, 4.2, 'MA'); new(h, Fr, 5.0, 4.3, 'MS'); new(h, Fr, 7.4, 4.2, 'MA'); new(h, Fl, 1.6, 1.6, 'MS'); new(h, Fl, 4.4, 1.2, 'MA'); new(h, Fl, 7.2, 1.2, 'MA', True); new(h, Fl, 2.4, 4.2, 'MA'); new(h, Fl, 6.6, 4.2, 'MA'); new(h, Fb, 1.8, 1.6, 'MS'); new(h, Fb, 5.2, 1.4, 'MB'); new(h, Fb, 2.0, 4.3, 'MS'); new(h, Fb, 5.2, 4.2, 'MA')
    unit(h, Fl, 5.6, .1); unit(h, Fr, 6.0, .1); [pipe(h, F_, u, 0, y - .2, m='white') for F_, u in ((Fr, .12), (Fl, .15))]; return h, O
def K(): # house in a crowded town: three floors, a garage at the bottom
    h = House('K', SLATE, SIDE, DARK, .35); O = (-2.6, 2.6, -4.9, 4.9); y = 8.5; walls(h, O, .1, y); (Ff, Lf), (Fr, Lr), (Fb, Lb), (Fl, Ll) = sides(O); yr = gable(h, O, y, .45, .25, .3, axis='z'); slab(h, Ff, .35, 3.35, .05, 2.45, 0, .05, 'GS', 'silver'); door(h, Ff, 4.25, y=.2); slab(h, Ff, .2, 5.0, 2.62, 2.78, 0, .7, 'black', 'black', tag='r', lv=1); new(h, Ff, 1.7, 3.15, 'ML'); panel(h, Ff, .3, 3.6, 3.05, .9); new(h, Ff, 4.3, 3.9, 'MV'); new(h, Ff, 1.7, 6.5, 'MA'); new(h, Ff, 4.0, 6.5, 'MV')
    for F_ in (Fr, Fl):
        for f, yy in ((0, 1.5), (1, 4.2), (2, 6.9)): new(h, F_, 2.0, yy, 'MS'); new(h, F_, 5.0, yy - .1, 'MV'); new(h, F_, 7.8, yy, 'MS')
    [new(h, Fb, 1.5, yy, 'MS') for yy in (1.4, 4.1, 6.8)]; [new(h, Fb, 3.6, yy, 'MA') for yy in (1.2, 3.9, 6.6)]; unit(h, Fb, 2.6, .1); pipe(h, Fr, .12, 0, y - .2, m='black'); pipe(h, Fl, .15, 0, y - .2, m='black'); return h, O
def L(): # long and narrow, tiles
    h = House('L'); O = (-5.45, 5.45, -2.35, 2.35); walls(h, O, HF, Y2); (Ff, Lf), (Fr, Lr), (Fb, Lb), (Fl, Ll) = sides(O); yr = gable(h, O, Y2, .45, .55, .45); [slab(h, F_, 0, L_, Y1 - .02, Y1 + .12, 0, .035, 'brown', 'brown', 'ftu') for F_, L_ in sides(O)]; steps(h, Ff, 5.6); door(h, Ff, 5.6, 'DR'); porch(h, Ff, 5.6, y=2.72); window(h, Ff, 2.4, HF, 'WL', .3, 'l'); window(h, Ff, 8.9, 1.2, 'WA', .34); window(h, Ff, 2.2, 3.32, 'WL', 0); balcony(h, Ff, .5, 4.2, 3.22, .9); window(h, Ff, 6.0, 4.15, 'WB', .3); window(h, Ff, 9.0, 4.15, 'WA', .3)
    window(h, Fr, 2.3, 1.3, 'WG', .3); window(h, Fr, 2.4, 4.3, 'WS', .3); window(h, Fl, 2.3, 1.25, 'WA', .3); window(h, Fl, 2.3, 4.2, 'WB', .3); window(h, Fb, 1.4, 1.4, 'WS', .3); door(h, Fb, 3.4, 'BD'); window(h, Fb, 5.8, 1.35, 'WG', .3); window(h, Fb, 9.0, 1.4, 'WS', .3); window(h, Fb, 2.4, 4.3, 'WS', .3); window(h, Fb, 5.6, 4.2, 'WA', .3); window(h, Fb, 9.0, 4.3, 'WS', .3); unit(h, Fb, 7.2, .1); pipe(h, Ff, .12, 0, Y2 - .2); pipe(h, Fb, .15, 0, Y2 - .2); antenna(h, 2.6, yr, 0); return h, O
def M(): # big newer house for two families
    h = House('M', SLATE, SIDE, NEW, .35); O = (-5.7, 5.7, -5.1, 5.1); U = (-5.7, 3.4, -5.1, 3.3); walls(h, O, HF, Y1); (Ff, Lf), (Fr, Lr), (Fb, Lb), (Fl, Ll) = sides(O); W, _ = frame(U, 'f'); Wr, _ = frame(U, 'r'); yu = skirt(h, O, U, 'fr', Y1, .35, .5); walls(h, U, yu - .05, 5.9, 'fr', foot=False); walls(h, U, Y1, 5.9, 'bl', foot=False); yr = hip(h, U, 5.9, .42, .5)
    steps(h, Ff, 6.6); door(h, Ff, 6.6); new(h, Ff, 1.7, HF, 'ML', True); new(h, Ff, 4.3, HF, 'ML', True); new(h, Ff, 9.6, HF, 'ML', True); new(h, W, 2.0, 4.3, 'MA'); new(h, W, 5.0, 4.3, 'MA'); new(h, W, 7.8, 4.3, 'MS'); new(h, Fr, 2.2, 1.2, 'MA', True); new(h, Fr, 5.4, 1.4, 'MB'); new(h, Fr, 8.4, 1.6, 'MS'); new(h, Wr, 2.4, 4.3, 'MA'); new(h, Wr, 6.0, 4.3, 'MA'); new(h, Fl, 2.0, 1.6, 'MS'); new(h, Fl, 5.0, 1.2, 'MA'); new(h, Fl, 8.2, 1.2, 'MA', True); new(h, Fl, 2.4, 4.2, 'MA'); new(h, Fl, 6.0, 4.2, 'MA')
    new(h, Fb, 1.8, 1.6, 'MS'); door(h, Fb, 3.8, 'AP'); new(h, Fb, 6.0, 1.4, 'MB'); new(h, Fb, 9.4, 1.6, 'MS'); new(h, Fb, 4.4, 4.3, 'MS'); new(h, Fb, 7.4, 4.2, 'MA'); new(h, Fb, 10.0, 4.2, 'MA'); unit(h, Fb, 7.6, .1); unit(h, Fl, 6.4, .1); pipe(h, Fb, .15, 0, 5.7, m='white'); pipe(h, Ff, .12, 0, 2.8, m='white'); return h, O
def N(): # アパート: two floors of small flats, balconies in front, doors and stairs behind
    h = House('N', SLATE, SIDE, NEW, .35); O = (-8.5, 8.5, -3.0, 3.6); y = 5.8; n = 4; walls(h, O, .3, y); (Ff, Lf), (Fr, Lr), (Fb, Lb), (Fl, Ll) = sides(O); yr = gable(h, (-8.5, 8.5, -3.6, 3.6), y, .32, .4, .35, lv=2); w = Lf / n
    for i in range(n):
        for f in (0, 1): u = (i + .5) * w; yy = .35 + 2.8 * f; new(h, Ff, u - .7, yy, 'ML', True); unit(h, Ff, u + .7, yy, .15); f and panel(h, Ff, i * w + .1, (i + 1) * w - .1, yy - .05, .95); b = Lb - (i + .5) * w; door(h, Fb, b - .9, 'AP', yy - .05); new(h, Fb, b + .7, yy + 1.0, 'MB')
        f = 0; slab(h, Ff, (i + 1) * w - .04, (i + 1) * w + .04, .1, 2.2, 0, .9, 'white', 'white', tag='a') if i < n - 1 else 0
    slab(h, Fb, 0, Lb + 1.2, 2.95, 3.1, 0, 1.25, 'deck', 'silver', tag='b', lv=1); k = dict(tag='b', lv=1); m = 14
    for i in range(m): a, b = (Lb * (i + j) / m for j in (0, 1)); h.face([Fb(a, 3.1, 1.22), Fb(b, 3.1, 1.22), Fb(b, 4.15, 1.22), Fb(a, 4.15, 1.22)], 'rail', **k); h.face([Fb(b, 3.1, 1.2), Fb(a, 3.1, 1.2), Fb(a, 4.15, 1.2), Fb(b, 4.15, 1.2)], 'rail', tag='b')
    [slab(h, Fb, u - .05, u + .05, 0, 2.95, 1.1, 1.2, 'silver', 'silver', 'flr', tag='b') for u in (.1, 4.3, 8.5, 12.7, 16.9)]
    for i in range(13): slab(h, Fb, Lb + .1, Lb + 1.1, .2 + i * .22, .25 + i * .22, -2.3 + i * .27, -2.0 + i * .27, 'deck', 'silver', 'ftb', tag='b')
    for u in (Lb + .08, Lb + 1.12): P = [Fb(u, 0, -2.4), Fb(u, 3.0, 1.2), Fb(u, 4.1, 1.2), Fb(u, 1.1, -2.4)]; h.face(P, 'rail', **k); h.face([P[1], P[0], P[3], P[2]], 'rail', **k)
    new(h, Fr, 3.3, 1.6, 'MS'); new(h, Fr, 3.3, 4.3, 'MS'); new(h, Fl, 3.3, 1.6, 'MS'); new(h, Fl, 3.3, 4.3, 'MS'); pipe(h, Ff, .12, 0, y - .2, m='white'); pipe(h, Ff, Lf - .15, 0, y - .2, m='white'); return h, O
def P(): # 物置: a metal shed
    h = House('P', METAL, METAL, NEW, .3); O = (-1.3, 1.3, -.85, .85); walls(h, O, .08, 2.05, foot=False); (Ff, Lf), (Fr, Lr), (Fb, Lb), (Fl, Ll) = sides(O); [h.face([F_(0, -.6), F_(L_, -.6), F_(L_, .08), F_(0, .08)], 'conc', tag='w', lv=1) for F_, L_ in sides(O)]; slope(h, O, 2.05, .06, .08); slab(h, Ff, .1, 1.35, .12, 1.95, 0, .03, 'silver', 'grey'); slab(h, Ff, 1.3, 2.5, .12, 1.95, 0, .05, 'silver', 'grey'); slab(h, Ff, 1.4, 1.45, .9, 1.15, .05, .08, 'black', 'black'); return h, O
def Q(): # ガレージ: a garage for two cars
    h = House('Q', METAL, METAL, NEW, .3); O = (-2.8, 2.8, -2.7, 2.7); walls(h, O, 0, 2.7, foot=False); (Ff, Lf), (Fr, Lr), (Fb, Lb), (Fl, Ll) = sides(O); [h.face([F_(0, BLK[0]), F_(L_, BLK[0]), F_(L_, 0), F_(0, 0)], 'conc', tag='w', lv=1) for F_, L_ in sides(O)]; slope(h, O, 2.7, .07, .12, back=False); [slab(h, Ff, a, a + 2.4, .05, 2.4, 0, .04, 'GS', 'silver') for a in (.25, 2.95)]; new(h, Fr, 2.7, 1.3, 'MA'); new(h, Fl, 2.7, 1.3, 'MA'); return h, O
def R(): # 倉庫, 作業場: a workshop of ribbed metal
    h = House('R', METAL, METAL, NEW, .3); O = (-6.0, 6.0, -4.5, 4.5); y = 4.6; walls(h, O, 0, y, foot=False); (Ff, Lf), (Fr, Lr), (Fb, Lb), (Fl, Ll) = sides(O); [h.face([F_(0, BLK[0]), F_(L_, BLK[0]), F_(L_, 0), F_(0, 0)], 'conc', tag='w', lv=1) for F_, L_ in sides(O)]; [h.face([F_(0, 0, .02), F_(L_, 0, .02), F_(L_, .6, .02), F_(0, .6, .02)], 'conc', tag='w', lv=1) for F_, L_ in sides(O)[1:]]; yr = gable(h, O, y, .22, .3, .3)
    slab(h, Ff, .8, 4.6, .05, 3.5, 0, .05, 'GS', 'silver'); slab(h, Ff, 5.2, 9.0, .05, 3.5, 0, .05, 'GS', 'silver'); door(h, Ff, 10.4, 'AP', .05); new(h, Ff, 10.4, 2.9, 'MS'); slab(h, Ff, .5, 9.3, 3.6, 3.7, 0, .9, 'silver', 'silver', tag='r', lv=1)
    for F_, L_ in sides(O)[1:]:
        for i in range(3): new(h, F_, (i + .5) * L_ / 3, 2.9, 'MA')
    slab(h, Fr, 1.0, 1.7, 1.2, 1.9, 0, .3, 'silver', 'grey'); unit(h, Fb, 5.6, .1); pipe(h, Ff, .12, 0, y - .1, m='white'); pipe(h, Fb, .15, 0, y - .1, m='white'); return h, O
def T(): # 店舗: a shop with rooms above
    h = House('T', METAL, WALL, NEW, .3); O = (-4.2, 4.2, -4.5, 4.5); y = 6.3; walls(h, O, .08, y); (Ff, Lf), (Fr, Lr), (Fb, Lb), (Fl, Ll) = sides(O); flatroof(h, O, y, .5)
    for i in range(4): a = .35 + i * 1.93; h.win += 1; slab(h, Ff, a, a + 1.9, .05, 2.5, 0, .05, 'SF', 'silver', win=h.win)
    slab(h, Ff, .15, Lf - .15, 2.75, 3.45, 0, .16, 'white', 'silver', lv=0); [slab(h, Ff, u, u + .55, 2.82, 3.38, .16, .18, 'sign', 'white', 'f') for u in (1.0, 6.6)]; slab(h, Ff, 2.2, 6.0, 2.95, 3.25, .16, .17, 'black', 'black', 'f'); slab(h, Ff, .1, Lf - .1, 2.52, 2.62, 0, 1.1, 'silver', 'silver', tag='r', lv=1); [new(h, Ff, u, 4.3, 'MA') for u in (1.8, 4.2, 6.6)]
    for F_, L_ in sides(O)[1:]: new(h, F_, 2.0, 4.3, 'MA'); new(h, F_, L_ - 2.0, 4.3, 'MA'); new(h, F_, 2.4, 1.5, 'MS')
    door(h, Fb, 4.6, 'AP', .1); unit(h, Fb, 5.8, .1); unit(h, Fb, 6.8, .1); unit(h, Fr, 4.6, .1); pipe(h, Fr, .15, 0, y - .1, m='white'); pipe(h, Fl, .15, 0, y - .1, m='white'); return h, O
# ---------- pieces for the buildings that keep their own outline: x across one bay, y up from the floor, z = 0 the outline ----------
DEP = 1.35
def bay(n, w, t, wall=WALL): h = House(n, SLATE, wall, NEW, .3); O = (-w / 2, w / 2, -DEP, 0.); F = lambda u, y, d=0: (u - w / 2, y, -DEP + d); return h, O, F
def recess(h, F, w, t, edge='wall', par=None): # the wall at the back, the floor above, screens at both sides
    h.face([F(0, 0), F(w, 0), F(w, t), F(0, t)], 'wall', tag='w', lv=2); k = dict(tag='r', lv=2); D = DEP
    h.face([F(0, t - .16, D), F(w, t - .16, D), F(w, t + .04, D), F(0, t + .04, D)], edge, **k); h.face([F(0, t - .16, 0), F(w, t - .16, 0), F(w, t - .16, D), F(0, t - .16, D)], 'white', **k); h.face([F(0, .02, D), F(w, .02, D), F(w, .02, 0), F(0, .02, 0)], 'conc', tag='r', lv=1)
    for u, s in ((.03, 1), (w - .03, -1)): P = [F(u, 0, D - .03), F(u, 0, 0), F(u, t - .16, 0), F(u, t - .16, D - .03)]; h.face(P if s > 0 else [P[1], P[0], P[3], P[2]], 'white', **k)
def front(h, F, w, m, y0=.0, y1=1.12, d=DEP, th=.1, lv=2): # what one leans on: outside, inside, the rail on top
    n = max(1, round(w / 1.2)) if m == 'PN' else 1
    for i in range(n): a, b = w * i / n, w * (i + 1) / n; h.face([F(a, y0, d), F(b, y0, d), F(b, y1, d), F(a, y1, d)], m, tag='r', lv=lv)
    h.face([F(w, y0, d - th), F(0, y0, d - th), F(0, y1, d - th), F(w, y1, d - th)], 'silver' if m == 'PN' else m, tag='r', lv=1); slab(h, F, 0, w, y1, y1 + .06, d - th - .02, d + .02, 'silver', 'silver', 'fbtu', tag='r', lv=0); h.face([F(0, y1 + .06, d + .02), F(w, y1 + .06, d + .02), F(w, y1 + .06, d - th - .02), F(0, y1 + .06, d - th - .02)], 'silver', tag='r', lv=1)
def bars(h, F, w, y0=.08, y1=1.12, d=DEP - .04, lv=2): # a railing of upright bars: a picture with holes, seen from both sides
    n = max(1, round(w / .7)); h.face([F(0, y0, d), F(w, y0, d), F(w, y1, d), F(0, y1, d)], 'grey', tag='r', lv=3)
    for i in range(n): a, b = w * i / n, w * (i + 1) / n; h.face([F(a, y0, d), F(b, y0, d), F(b, y1, d), F(a, y1, d)], 'bars', tag='r', lv=1, win=63); h.face([F(b, y0, d - .02), F(a, y0, d - .02), F(a, y1, d - .02), F(b, y1, d - .02)], 'bars', tag='r', win=63)
    slab(h, F, 0, w, y1, y1 + .05, d - .05, d + .03, 'silver', 'silver', 'fbtu', tag='r', lv=1); slab(h, F, 0, w, y0 - .04, y0, d - .03, d + .02, 'silver', 'silver', 'fbt', tag='r'); [slab(h, F, u - .02, u + .02, 0, y1, d - .03, d + .01, 'silver', 'silver', 'flrb', tag='r') for u in (.04, w / 2, w - .04)]
def glassdoor(h, F, u, y, w, t, n='ML'): h.win += 1; slab(h, F, u, u + w, y, y + t, 0, .07, n, 'silver', win=h.win); slab(h, F, u - .02, u + w + .02, y - .06, y, 0, .16, 'silver', 'silver', 'flrt')
def outdoor(h, F, u, d=.42): unit(h, F, u, .1, d); pipe(h, F, u + .86, .3, 2.2, m='white', w=.07); slab(h, F, u + .7, u + .93, 2.15, 2.27, 0, .1, 'white', 'white')
def wash(h, F, w, cloth): # a pole with washing
    slab(h, F, .15, w - .15, 1.86, 1.89, .72, .75, 'silver', 'silver', 'fbtu', tag='b')
    for u, b, t, m in cloth: h.face([F(u, 1.86 - t, .76), F(u + b, 1.86 - t, .76), F(u + b, 1.88, .76), F(u, 1.88, .76)], m, tag='b'); h.face([F(u + b, 1.86 - t, .71), F(u, 1.86 - t, .71), F(u, 1.88, .71), F(u + b, 1.88, .71)], m, tag='b')
def w1(): h, O, F = bay('w1', 3.4, 2.85, SIDE); recess(h, F, 3.4, 2.85, 'silver'); glassdoor(h, F, .5, .12, 1.75, 2.02); outdoor(h, F, 2.35); bars(h, F, 3.4); return h, O
def w2(): h, O, F = bay('w2', 3.4, 2.85, SIDE); recess(h, F, 3.4, 2.85, 'silver'); glassdoor(h, F, .5, .12, 1.75, 2.02); outdoor(h, F, 2.35); bars(h, F, 3.4); wash(h, F, 3.4, ((.5, .5, .75, 'white'), (1.1, .42, .5, 'cream'), (1.62, .5, .8, 'grey'), (2.3, .7, .9, 'white'))); return h, O
def x1(): h, O, F = bay('x1', 3.3, 3.0); recess(h, F, 3.3, 3.0); glassdoor(h, F, .3, .12, 1.7, 2.1); glassdoor(h, F, 2.2, .85, .72, 1.3, 'MV'); outdoor(h, F, 2.15); front(h, F, 3.3, 'wall', 0, 1.12); return h, O
def x2(): h, O, F = bay('x2', 3.3, 3.0); recess(h, F, 3.3, 3.0); glassdoor(h, F, .3, .12, 1.7, 2.1); glassdoor(h, F, 2.2, .85, .72, 1.3, 'MV'); outdoor(h, F, 2.15); front(h, F, 3.3, 'PN', .06, 1.14, th=.05); wash(h, F, 3.3, ((.7, .45, .5, 'white'), (1.3, .6, .85, 'cream'), (2.1, .4, .55, 'white'))); return h, O
def y1(): # the side with the doors
    h, O, F = bay('y1', 3.4, 2.9); recess(h, F, 3.4, 2.9); door(h, F, .8, 'AP', .02); slab(h, F, 1.4, 1.85, .25, 1.6, 0, .12, 'grey', 'grey'); h.win += 1; slab(h, F, 2.0, 3.05, 1.05, 1.85, 0, .07, 'MB', 'silver', win=h.win); slab(h, F, .7, .9, 2.25, 2.35, 0, .12, 'white', 'white'); bars(h, F, 3.4); return h, O
def piece(n, w): h = House(n, SLATE, WALL, NEW, .3); return h, (-w / 2, w / 2, -.02, .02), lambda u, y, d=0: (u - w / 2, y, d)
def rim(h, F, a, b, c, d, m, o=.07, t=.05, mid=True): # a window frame standing out round the glass of the picture behind it
    slab(h, F, a, b, d - t, d, 0, o, m, m, 'fut'); slab(h, F, a, b, c, c + t, 0, o, m, m, 'fut'); slab(h, F, a, a + t, c + t, d - t, 0, o, m, m, 'flr'); slab(h, F, b - t, b, c + t, d - t, 0, o, m, m, 'flr'); mid and slab(h, F, (a + b) / 2 - t / 2, (a + b) / 2 + t / 2, c + t, d - t, 0, o * .6, m, m, 'flr')
def u0(): h, O, F = piece('u0', 3); rim(h, F, .75, 2.4, .85, 1.98, 'black'); slab(h, F, .7, 2.45, 1.98, 2.16, 0, .17, 'silver', 'silver'); slab(h, F, .7, 2.45, .8, .85, 0, .1, 'silver', 'silver'); return h, O
def u1(): h, O, F = piece('u1', 3); h.sw = {}; rim(h, F, .55, 2.05, .9, 1.95, 'bronze'); rim(h, F, 2.38, 2.86, 1.2, 1.95, 'bronze', mid=False); slab(h, F, .42, 2.18, 2.0, 2.06, 0, .34, 'bronze', 'bronze'); slab(h, F, .2, .28, 0, 2.8, 0, .08, 'white', 'white', 'flr'); return h, O
def u2(): h, O, F = piece('u2', 3); slab(h, F, 1.0, 1.95, 0, 2.2, 0, .06, 'MD', 'black'); slab(h, F, .7, 2.3, 2.36, 2.46, 0, .8, 'silver', 'silver'); slab(h, F, .8, 2.2, -.3, .12, 0, .9, 'step', 'conc'); slab(h, F, .62, .9, 1.1, 1.45, 0, .13, 'silver', 'grey'); rim(h, F, 2.3, 2.7, .9, 1.9, 'black', mid=False); return h, O
def u5(): h, O, F = piece('u5', 3.2); rim(h, F, .45, 2.75, .8, 2.8, 'silver', .1, .06); slab(h, F, .5, 2.7, 2.17, 2.23, 0, .06, 'silver', 'silver'); slab(h, F, .4, 2.8, .72, .8, 0, .16, 'silver', 'silver'); return h, O
def u6(): h, O, F = piece('u6', 3.2); slab(h, F, 0, 3.2, 2.42, 2.5, 0, 1.0, 'silver', 'silver'); [slab(h, F, u - .035, u + .035, 0, 2.42, 0, .08, 'silver', 'silver', 'flr') for u in (.035, 1.1, 2.1)]; return h, O
def u8(): h, O, F = piece('u8', 6); [rim(h, F, a, a + 2, 3.9, 4.9, 'silver') for a in (.8, 3.2)]; slab(h, F, .7, 5.3, 4.95, 5.05, 0, .3, 'silver', 'silver'); slab(h, F, 5.7, 5.82, 0, 6, 0, .13, 'silver', 'silver', 'flr'); slab(h, F, 1.2, 1.9, 1.5, 2.2, 0, .35, 'silver', 'grey'); return h, O
ALL = [A, B, C, D, E, F, G, H, I, J, K, L, M, N, P, Q, R, T, w1, w2, x1, x2, y1, u0, u1, u2, u5, u6, u8]
