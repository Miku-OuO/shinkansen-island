"""python3 facade.py GLB PLAN.pkl OUT : the PLATEAU buildings round the station with proper fronts instead of an aerial photo stretched over their walls.
The shapes are PLATEAU's; each wall gets whole bays and floors, a colour from the photo and one of a few kinds of front after the building's height and size (estimated)."""
from place import *; import sys, json, math, gzip, pickle, os, numpy as np; from glb import read; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
from shapely.geometry import MultiPoint, Point, Polygon; from shapely.ops import unary_union; from shapely import contains_xy, prepare
Q = pickle.load(open(sys.argv[2], 'rb')); P = Q['P']; st = P['st']; D, N = P['D'], P['N']; J, M, img = read(sys.argv[1]); ex = J['scenes'][0]['extras']; kx = 111320 * math.cos(math.radians(st['lat'])); ox, oz = (ex['lon0'] - st['lon']) * kx, -(ex['lat0'] - st['lat']) * 110574
hG = Q['hs']
def street(u, w): GU, GW, HG = hG; i = int(np.clip((u - GU[0]) // 16, 0, len(GU) - 1)); j = int(np.clip((w - GW[0]) // 16, 0, len(GW) - 1)); return HG[i, j]
T, C, HASC = [], [], []
for m in M:
    p = m['P']; I = m['I'].reshape(-1, 3); x, z = p[:, 0] + ox, p[:, 2] + oz; q = np.stack([x * D[0] + z * D[1], p[:, 1], x * N[0] + z * N[1]], 1); T.append(q[I]); c = np.full((len(I), 3), 170.)
    if m['tex'] is not None: a = np.asarray(img(m['tex'])).astype(float); uv = m['uv'][I]; s = [uv.mean(1), uv.mean(1) * .5 + uv[:, 0] * .5, uv.mean(1) * .5 + uv[:, 1] * .5, uv.mean(1) * .5 + uv[:, 2] * .5]; c = np.mean([a[np.clip((t[:, 1] * a.shape[0]).astype(int), 0, a.shape[0] - 1), np.clip((t[:, 0] * a.shape[1]).astype(int), 0, a.shape[1] - 1)] for t in s], 0)
    C.append(c); HASC.append(np.full(len(I), m['tex'] is not None))
T, C, HASC = np.concatenate(T), np.concatenate(C), np.concatenate(HASC); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); L = np.linalg.norm(n, axis=1); ok = L > 1e-4; T, C, HASC, n, L = T[ok], C[ok], HASC[ok], n[ok], L[ok]; n = n / L[:, None]; print(len(T), 'triangles')
K = np.round(T.reshape(-1, 3) / .05).astype(np.int64); _, inv = np.unique(K, axis=0, return_inverse=True); inv = inv.ravel(); t = np.arange(len(T)); g = coo_matrix((np.ones(len(inv)), (np.repeat(t, 3), inv)), shape=(len(T), inv.max() + 1)); _, lab = connected_components(g @ g.T, directed=False); print(lab.max() + 1, 'buildings')
# where the survey has no shapes (another ward), the outlines of 国土地理院's map are raised: how high is estimated from the kind on the map (low, solid, high-rise) and the mean height of the roofs there
smp = [[*(lambda x, z: (x * D[0] + z * D[1], x * N[0] + z * N[1]))(q[0] + ox, q[1] + oz), q[2]] for q in ex['samples']] if isinstance(ex['samples'], list) else []; BX = P['box'].bounds
off_ = sorted(street(q[0], q[1]) - q[2] for q in smp if BX[0] < q[0] < BX[2] and BX[1] < q[1] < BX[3]); off_ = off_[len(off_) // 2]
if 'roofs' in E_:
    import mapbox_earcut as ec_; from shapely.geometry.polygon import orient as ori_; from scipy.ndimage import map_coordinates; from shapely import STRtree as TR_
    have = [MultiPoint(T[order_][:, :, [0, 2]].reshape(-1, 2)).convex_hull for order_ in np.split(np.argsort(lab, kind='stable'), np.cumsum(np.bincount(lab))[:-1])]; TT = TR_(have); RF = E_['roofs']; RH = np.array(RF['h'], float); X, LB = [], []; nl_ = lab.max() + 1; rs_ = np.random.RandomState(11)
    def tri_(ps): X.append(ps); LB.append(nl_)
    def ring_(c, y0, y1, inw=False):
        for a, b in zip(c, c[1:]):
            if math.dist(a, b) < .05: continue
            q = [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])]; q = q if not inw else q[::-1]; tri_([q[0], q[2], q[1]]); tri_([q[0], q[3], q[2]])
    def cap_(pg, y):
        r = [list(pg.exterior.coords)[:-1]] + [list(h.coords)[:-1] for h in pg.interiors]; c = np.array([k for h in r for k in h]); t = ec_.triangulate_float64(c, np.cumsum([len(h) for h in r]).astype(np.uint32)).reshape(-1, 3)
        for z in t: k = [(c[q][0], y, c[q][1]) for q in z]; e = np.cross(np.subtract(k[1], k[0]), np.subtract(k[2], k[0])); tri_(k if e[1] > 0 else k[::-1])
    nn_ = 0; done = []
    todo = sorted(P['blds'], key=lambda q: -q[1].area)
    for code, pg in todo:
        pg = pg.simplify(.12).intersection(P['box'].buffer(16)); pg = max(getattr(pg, 'geoms', [pg]), key=lambda g: g.area)
        if pg.geom_type != 'Polygon' or pg.is_empty: continue
        pg = ori_(pg, 1.); A = pg.area
        if A < 9: continue
        cv = sum(have[i].intersection(pg).area for i in TT.query(pg)) / A
        if cv > .05: # what the survey's own shapes leave open of this outline, if it is worth a building
            if A < 400 or P['cor'].intersection(pg).area > .3 * A or P['yard'].intersection(pg).area > .3 * A:
                if cv > .3: continue
            else:
                U_ = unary_union([Polygon(t_[:, [0, 2]]).buffer(.15) for i in TT.query(pg) for G_ in [T[lab == i]] for t_ in G_[G_[:, :, 1].mean(1) > G_[:, :, 1].min() + 2.5]]); rest = pg.difference(U_).buffer(-1.5).buffer(1.4); L_ = [q for q in getattr(rest, 'geoms', [rest]) if q.area > 90]
                if not L_: continue
                if pg.intersection(U_).area > .1 * A: P['blds'] += [(0, q) for q in L_[1:]]; todo += [(0, q) for q in L_[1:]]; pg = ori_(Polygon(L_[0].exterior), 1.); A = pg.area; code = 0
        c = pg.representative_point(); gy = street(c.x, c.y) - off_; m_ = float(map_coordinates(RH, [[(c.x - RF['u0']) / RF['du']], [(c.y - RF['w0']) / RF['dw']]], order=1, mode='nearest')[0]); z = rs_.rand()
        h = 13.5 + 3 * z if code == 0 else (4.2 + 5.5 * z if A < 200 else 6 + 5 * z) if code == 3101 else (62 + min(75, A / 45) * (.45 + .55 * z)) if code == 3103 else min(56, max(10.5, m_ * (1.12 + .55 * z) * (.62 + .38 * min(1, A / 130)))); h = next((t[2] for t in E_.get('tall', []) if pg.contains(Point(t[0], t[1]))), h)
        near = c.y > -270 and h < 60 and A > 45 or h > 100; inn = pg.buffer(-.28, join_style=2) if near else None; ex_ = list(pg.exterior.coords); [ring_(list(r.coords), gy, gy + h) for r in (pg.exterior, *pg.interiors)]
        if near and inn.geom_type == 'Polygon' and not inn.is_empty: # a rim round the roof, and the hut over stairs and lift
            inn = ori_(inn, 1.); cap_(pg.difference(inn), gy + h) if pg.difference(inn).geom_type == 'Polygon' else None; [ring_(list(r.coords), gy + h - .95, gy + h, True) for r in (inn.exterior, *inn.interiors)]; cap_(inn, gy + h - .95); e = inn.minimum_rotated_rectangle.exterior.coords
            if A > 90 and h > 9:
                a, b, d_ = np.array(e[0]), np.array(e[1]), np.array(e[2]); s1, s2 = math.dist(a, b), math.dist(b, d_); k1, k2 = min(.62, 5.5 / s1 + .08), min(.5, 4.2 / s2 + .06); o1, o2 = (rs_.rand() * (1 - k1), rs_.choice([.04, .96 - k2])); f_ = lambda x, y: tuple(a + (b - a) * x + (d_ - b) * y); hut = Polygon([f_(o1, o2), f_(o1 + k1, o2), f_(o1 + k1, o2 + k2), f_(o1, o2 + k2)]).intersection(inn.buffer(-.2))
                if hut.geom_type == 'Polygon' and hut.area > 6: hut = ori_(hut, 1.); hh = 2.9 + 2.2 * rs_.rand(); ring_(list(hut.exterior.coords), gy + h - .95, gy + h - .95 + hh); cap_(hut, gy + h - .95 + hh)
        else: cap_(pg, gy + h)
        nl_ += 1; nn_ += 1
    X = np.array(X); T = np.concatenate([T, X]); C = np.concatenate([C, np.full((len(X), 3), 170.)]); HASC = np.concatenate([HASC, np.zeros(len(X), bool)]); lab = np.concatenate([lab, np.array(LB)]); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); L = np.linalg.norm(n, axis=1); n = n / np.maximum(1e-9, L)[:, None]; print(nn_, 'buildings raised from the map', len(X), 'triangles')
# what reaches in over the tracks (the page's station is a little wider than the real one) is pushed back to the corridor's edge
if len(E_['station']['cor']) > 1:
    CB = P['cor'].buffer(.4); prepare(CB); q_ = T.reshape(-1, 3); inn_ = contains_xy(CB, q_[:, 0], q_[:, 2]); big_ = np.isin(lab, np.unique(lab[np.nonzero(inn_)[0] // 3])); ar_ = {}
    for l_ in np.unique(lab[big_]):
        g_ = T[lab == l_]; h_ = MultiPoint(g_[:, :, [0, 2]].reshape(-1, 2)).convex_hull; ar_[l_] = CB.intersection(h_).area / max(1, h_.area)
    for i in np.nonzero(inn_)[0]:
        if ar_[lab[i // 3]] > .5: continue
        e = CB.exterior if hasattr(CB, 'exterior') else CB.boundary; z = e.interpolate(e.project(Point(q_[i, 0], q_[i, 2]))); q_[i, 0], q_[i, 2] = z.x, z.y
    T = q_.reshape(-1, 3, 3); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); L = np.linalg.norm(n, axis=1); ok = L > 1e-3; T, C, HASC, lab, n, L = T[ok], C[ok], HASC[ok], lab[ok], n[ok], L[ok]; n = n / L[:, None]; print(int(inn_.sum()), 'corners pushed back')
nv = 0; NB = PK2 = 0; O = dict(p=[], a=[], t=[], n=[], i=[]); seed = 0; tint = np.zeros(3)
def add(pp, uvt, sty, nn):
    global nv
    loc = {}; ix = []
    for p, uv, no in zip(pp, uvt, nn):
        ky = (round(p[0] * 50), round((p[1] - 0) * 50), round(p[2] * 50), round(uv[0] * 128), round(uv[1] * 128), round(uv[2] * 128), tuple(int(round(v * 127)) for v in no), NB, PK2)
        if ky not in loc: loc[ky] = nv; nv += 1; O['p'].append(ky[:3] + (seed + 256 * NB,)); O['a'].append(ky[3:6] + (PK2,)); O['t'].append((*[int(v) for v in tint], sty)); O['n'].append(ky[6] + (0,))
        ix.append(loc[ky])
    O['i'] += ix
yard = unary_union([P['yard'], P['cor']]); prepare(yard); drop = 0; hsh = lambda *k: (math.sin(sum(v * c for v, c in zip(k, (12.9898, 78.233, 37.719)))) * 43758.5453) % 1; info = []; SG = []
mu = np.array([0.] * (lab.max() + 1)); np.add.at(mu, lab, T[:, :, 0].mean(1)); mu /= np.bincount(lab); COL = [[] for _ in range(20)]; order = np.argsort(lab, kind='stable'); mw = np.array([0.] * (lab.max() + 1)); np.add.at(mw, lab, T[:, :, 2].mean(1)); mw /= np.bincount(lab); cuts = np.searchsorted(lab[order], np.arange(lab.max() + 2))
for b in np.argsort(np.abs(mw)): # the nearest to the line first: what they hide need not be worked out
    k = order[cuts[b]:cuts[b + 1]]; tr = T[k]; pts = tr.reshape(-1, 3); y0, y1 = pts[:, 1].min(), pts[:, 1].max(); hull = MultiPoint(pts[:, [0, 2]]).convex_hull; ce = hull.centroid
    if hull.geom_type != 'Polygon' or y1 - y0 < 1.5: continue
    cx, cz = tr[:, :, 0].mean(1), tr[:, :, 2].mean(1); fl = np.abs(n[k][:, 1]) > .5; ins = contains_xy(yard, cx[fl], cz[fl]) if fl.any() else np.array([yard.contains(ce)])
    ar = L[k][fl] if fl.any() else np.array([1.]);
    # platform roofs and the station itself go, towers that stand in the yard stay
    if ((ins * ar).sum() > .4 * ar.sum() and y1 - y0 < 18) or P['cor'].intersection(hull).area > .5 * hull.area:
        if hull.area > 300: print('dropped at', round(ce.x), round(ce.y), 'area', round(hull.area), 'heights', round(y0, 1), round(y1, 1), 'over the line', round(P['cor'].intersection(hull).area / hull.area, 2))
        drop += 1; continue
    H = y1 - y0; A = hull.area; r = hsh(round(ce.x), round(ce.y)); W = np.abs(n[k][:, 1]) < .35
    cc = C[k][W & HASC[k]] if (W & HASC[k]).any() else np.array([[165., 163, 158]]); lum = cc.mean(1); top = cc[lum >= np.percentile(lum, 55)].mean(0); m = top.mean(); top = m + (top - m) * 1.5; want = 118 + 95 * ((m - 40) / 140 if m > 40 else 0) ** .7 + (hsh(b, 3) - .5) * 26; tint = np.clip(top / max(1, top.mean()) * min(222, want), 40, 235)
    if tint[1] > max(tint[0], tint[2]): tint[1] = max(tint[0], tint[2]) # no greenish walls from the photo's cast
    # what Japanese city buildings are clad in: tiles, sprayed plaster, concrete; the photo gives how light it is and a hint of its hue
    CL = [((228, 226, 219), 5), ((211, 197, 171), 5), ((186, 158, 128), 3), ((160, 112, 90), 2), ((178, 180, 180), 4), ((112, 114, 118), 2.4), ((198, 188, 176), 3), ((140, 122, 106), 2), ((214, 204, 196), 2)]; z = hsh(b, 11) * sum(c[1] for c in CL)
    for c_, k_ in CL:
        z -= k_
        if z <= 0: break
    if H <= 95: c_ = np.array(c_, float); lm = np.clip((m - 40) / 140, 0, 1); tint = np.clip(c_ * (.8 + .22 * lm) * .8 + tint * .2 + (hsh(b, 5) - .5) * 14, 40, 238)
    # kind of front: 0 ribbon windows, 1 single windows, 2 curtain wall, 3 balconies, 4 few windows
    FR = next((q for q in E_.get('fronts', []) if A > 200 and hull.contains(Point(q[0], q[1]))), None)
    s = (2 if r < .45 else 1 if r < .8 else 0) if H > 95 else (2 if r < .3 else 0) if H > 45 else (0 if r < .34 else 1 if r < .62 else 3 if r < .86 else 2) if H > 16 else (1 if r < .55 else 3 if r < .7 and A < 500 else 4) if A < 900 else (4 if H < 11 else 0)
    bw, fh, gf = [(3.2, 3.9, 4.6), (2.9, 3.4, 3.9), (1.6, 3.9, 5.2), (3.6, 2.95, 3.6), (4.2, 3.6, 3.6)][min(s, 4)]; bw, fh, gf = (3.3, 4.1, 5.2) if H > 95 and s != 2 else (bw, fh, gf)
    if FR and FR[3]: s, tint, bw, fh, gf = FR[2], np.array(FR[3], float), 2.75, 4.9, 0.
    elif FR: s, bw, fh, gf, FR = FR[2], 1.6, 3.9, 5.2, None
    nF = max(1, round((H - gf - .9) / fh)) if H > gf + 3 else 1; f = (H - gf - .9) / nF if H > gf + 3 else max(2.4, H - .6); gf = gf if H > gf + 3 else 0.
    if s == 2: tint = tint * .5 + np.array([198, 196, 190]) * .5 if H > 95 else tint
    ang = np.round(np.arctan2(n[k][:, 2], n[k][:, 0]) / math.radians(3)).astype(int); ang[ang == -60] = 60; grp = {}
    for q, w in enumerate(W):
        if w: a = ang[q]; e = math.radians(3 * a); d = round((tr[q][0][0] * math.cos(e) + tr[q][0][2] * math.sin(e)) / .4); key = next((z for z in ((a, d), (a, d - 1), (a, d + 1)) if z in grp), (a, d)); grp.setdefault(key, []).append(q)
    seed = int(r * 255)
    for (a, d), qs in grp.items():
        no = n[k][qs].mean(0); no[1] = 0; no /= np.linalg.norm(no); al = np.array([-no[2], 0, no[0]]); q = tr[qs].reshape(-1, 3); al = -al; t_ = q @ al; t0, t1 = t_.min(), t_.max(); w = t1 - t0; nb = max(1, round(w / bw)); yt = q[:, 1].max(); vt = (yt - y0 - gf) / f; sty = s
        if q[:, 1].min() > y0 + .6 * H and yt - q[:, 1].min() < 5.6 and H > 9: sty = 5 # a hut on the roof
        if FR and q[:, 1].min() > y0 + 15.5: sty = 9 # the slates of its roofs
        if w < 1.1 and sty != 9: sty = 5 # a pier or a corner: plain wall
        if w > 7 and s == 1 and H < 45 and hsh(a, d, b) < .3: sty = 4 # a side wall with few windows
        u = (t_ - t0) / max(.01, w) * nb; v = (q[:, 1] - y0 - gf) / f; qq = q.copy(); qq[q[:, 1] < y0 + .05, 1] -= 1.5; v = (qq[:, 1] - y0 - gf) / f; NB = min(126, nb); PK2 = int(round(max(.3, min(10.5, w / nb)) * 12)) * 256 + int(round(min(21, f) * 12)); add(qq, np.stack([u, v, np.full(len(u), vt)], 1), sty + 16 * (gf > 0), np.repeat(no[None], len(q), 0)); NB = PK2 = 0
    for q in np.nonzero(~W)[0]:
        if n[k][q][1] < -.5 and tr[q][:, 1].max() < y0 + .3: continue # the floor
        no = n[k][q] * (1 if n[k][q][1] > 0 or n[k][q][1] < -.5 else 1); add(tr[q], np.zeros((3, 3)), 9 if FR else 6, np.repeat(no[None], 3, 0))
    # what stands on a flat roof: cooling units, a tank, a hut over the lift, a rail; only where the platform or a train could see it
    if abs(ce.y) < 260 and H < 70 and A > 60:
        fq = sorted([q for q in np.nonzero(~W)[0] if n[k][q][1] > .985 and L[k][q] > 14], key=lambda q: -L[k][q])[:3 if abs(ce.y) < 190 else 2]; keep_ = tint
        for z, q in enumerate(fq):
            c3 = tr[q].mean(0); room = math.sqrt(L[k][q] / 2) * .42; e = tr[q][1] - tr[q][0]; e = np.array([e[0], 0, e[2]]) / max(1e-6, math.hypot(e[0], e[2])); g = np.array([-e[2], 0, e[0]]); kd = hsh(b, z, 7)
            a_, b_, h_, st_ = (1.5, 1.1, 2.3, 5) if kd < .3 and room > 1.5 else (1.25, 1.25, 2.6, 7) if kd < .45 else (2.1, .55, 1.5, 7) if kd < .8 else (.9, .45, 1.2, 7); a_, b_ = min(a_, room), min(b_, room); y_ = c3[1]; tint = keep_ * .92
            for (sx, sz, no) in ((1, 0, e), (-1, 0, -e), (0, 1, g), (0, -1, -g)):
                m0 = c3 + e * sx * a_ + g * sz * b_; t_ = (g * b_ if sx else e * a_); q4 = [m0 - t_, m0 + t_, m0 + t_ + [0, h_, 0], m0 - t_ + [0, h_, 0]]; q4 = q4 if np.dot(np.cross(q4[1] - q4[0], q4[2] - q4[0]), no) > 0 else q4[::-1]; add([q4[i] for i in (0, 1, 2, 0, 2, 3)], [(0, 0, 9)] * 6, st_, [no] * 6)
            q4 = [c3 + e * i * a_ + g * j * b_ + [0, h_, 0] for i, j in ((-1, -1), (-1, 1), (1, 1), (1, -1))]; q4 = q4 if np.cross(q4[1] - q4[0], q4[2] - q4[0])[1] > 0 else q4[::-1]; add([q4[i] for i in (0, 1, 2, 0, 2, 3)], [(0, 0, 9)] * 6, st_, [np.array([0, 1., 0])] * 6)
        tint = keep_
    SG.append((ce.x, ce.y, H, y0, gf, f, hull, tr[W], n[k][W], b))
    COL[int(np.clip((mu[b] - P['box'].bounds[0]) // 124, 0, 9)) * 2 + (mw[b] > 0)] += O['i']; O['i'] = []; info.append((hull, float(H), float(y0), s, tint.tolist()))
# the station's own low building in front of the viaduct, over the hall that lies inside (its outline from halls.js); its look is estimated
from shapely.geometry import box as Box; from shapely.geometry.polygon import orient; import mapbox_earcut
if not P['hall'].is_empty:
    hall = P['hall']; y0 = float(np.percentile([i[2] for i in info], 50))
    for pg in getattr(hall, 'geoms', [hall]):
        r_ = list(orient(pg, 1.).exterior.coords)[:-1]; tint = np.array([216., 214, 208]); seed = 77; h = 5.7
        for a, b in zip(r_, r_[1:] + r_[:1]):
            L_ = math.dist(a, b); no = np.array([(b[1] - a[1]) / L_, 0, -(b[0] - a[0]) / L_]); nb = max(1, round(L_ / 2.4)); NB = min(126, nb); PK2 = int(round(L_ / nb * 12)) * 256 + 45; q = [(a[0], y0 - .6, a[1]), (b[0], y0 - .6, b[1]), (b[0], y0 + h, b[1]), (a[0], y0 + h, a[1])]; uv = [(0, -1.5, .2), (nb, -1.5, .2), (nb, .2, .2), (0, .2, .2)]; add([q[k] for k in (0, 2, 1, 0, 3, 2)], [uv[k] for k in (0, 2, 1, 0, 3, 2)], 16 + 2, [no] * 6)
        NB = PK2 = 0; c = np.array(r_); t = mapbox_earcut.triangulate_float64(c, np.array([len(c)], np.uint32)).reshape(-1, 3)
        for z in t:
            k = [(c[q][0], y0 + h - .1, c[q][1]) for q in z]; e = np.cross(np.subtract(k[1], k[0]), np.subtract(k[2], k[0])); k = k if e[1] > 0 else k[::-1]; add(k, [(0, 0, 0)] * 3, 7, [np.array([0, 1., 0])] * 3)
    COL[8] += O['i']; O['i'] = []
if 'canopy' in E_: # the long white sail over the deck in front of the platforms: its place from the aerial photo, its shape from general knowledge, heights estimated
    Kc = E_['canopy']; u0, u1 = Kc['u']; yo = -off_; seed = 5; SEC = Kc['roof']; nB = round((u1 - u0) / 9.); mid_ = lambda a, b: [(p + q) / 2 for p, q in zip(a, b)]
    def sheet(q, tn, sty, both=True):
        global tint
        tint = np.array(tn, float); e = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])); e = e / max(1e-9, np.linalg.norm(e)); add([q[i] for i in (0, 1, 2, 0, 2, 3)], [(0, 0, 9)] * 6, sty, [e] * 6)
        if both: add([q[i] for i in (0, 2, 1, 0, 3, 2)], [(0, 0, 9)] * 6, sty, [-e] * 6)
    def bar(a, b, r, tn=(205, 207, 208)):
        a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); s_ = np.cross(d, [0.1, 1, .3]); s_ /= np.linalg.norm(s_); t_ = np.cross(d, s_); c6 = [(s_ * math.cos(k * math.pi / 3) + t_ * math.sin(k * math.pi / 3)) for k in range(7)]
        for p_, q_ in zip(c6, c6[1:]): sheet([a + p_ * r, a + q_ * r, b + q_ * r * .7, b + p_ * r * .7], tn, 7, False)
    lift = lambda u: Kc['wave'] * math.cos((u - u0) / 36. * 2 * math.pi)
    for i in range(nB * 3):
        a, b = u0 + (u1 - u0) * i / nB / 3, u0 + (u1 - u0) * (i + 1) / nB / 3
        for (w0_, y0_), (w1_, y1_) in zip(SEC, SEC[1:]): f_ = lambda u, w, y: (u, y + yo + lift(u) * (w - SEC[0][0]) / (SEC[-1][0] - SEC[0][0]), w); sheet([f_(a, w0_, y0_), f_(b, w0_, y0_), f_(b, w1_, y1_), f_(a, w1_, y1_)], (236, 238, 236), 10)
        COL[int(np.clip((a - P['box'].bounds[0]) // 124, 0, 9)) * 2] += O['i']; O['i'] = []
    for i in range(nB + 1):
        u = u0 + (u1 - u0) * i / nB; top_ = lambda k: (u, SEC[k][1] + yo + lift(u) * k / (len(SEC) - 1) - .1, SEC[k][0]); [bar(top_(k), top_(k + 1), .11) for k in range(len(SEC) - 1)]
        if i % 2 == 0: bar((u, 3.4 + yo, Kc['foot']), top_(len(SEC) - 2), .32); bar((u, 3.4 + yo, SEC[0][0] - .4), top_(0), .24); bar((u, Kc['deck'][-1][2] + yo, Kc['foot'] + 1), top_(1), .12)
        COL[int(np.clip((u - P['box'].bounds[0]) // 124, 0, 9)) * 2] += O['i']; O['i'] = []
    for w0_, w1_, y_ in Kc['deck']: # walkways on two levels with glass rails
        for i in range(int((u1 - u0) // 24) + 1):
            a, b = u0 + i * 24, min(u1, u0 + i * 24 + 24)
            if b - a < 1: continue
            q = lambda y: [(a, y + yo, w0_), (b, y + yo, w0_), (b, y + yo, w1_), (a, y + yo, w1_)]; sheet(q(y_), (176, 172, 164), 5, False) if np.cross(np.subtract(q(0)[1], q(0)[0]), np.subtract(q(0)[2], q(0)[0]))[1] > 0 else sheet(q(y_)[::-1], (176, 172, 164), 5, False); sheet(q(y_ - .5), (150, 150, 148), 5)
            for w_ in (w0_, w1_): sheet([(a, y_ - .5 + yo, w_), (b, y_ - .5 + yo, w_), (b, y_ + yo, w_), (a, y_ + yo, w_)], (214, 214, 210), 5); [bar((a, y_ + yo + h_, w_), (b, y_ + yo + h_, w_), .03) for h_ in (.4, .75, 1.1)]; [bar((z, y_ + yo, w_), (z, y_ + yo + 1.1, w_), .03) for z in np.arange(a, b, 2.)]
            COL[int(np.clip((a - P['box'].bounds[0]) // 124, 0, 9)) * 2] += O['i']; O['i'] = []
p = np.array(O['p'], np.int64); y = p[:, 1].min(); p[:, 1] -= 38 * 50; assert np.abs(p).max() < 32768, np.abs(p).max(0)
cols = np.cumsum([0] + [len(c) for c in COL]); I = np.array([i for c in COL for i in c], np.uint32); ext = [int(v) for s, e in zip(cols, cols[1:]) for q in [p[I[s:e]] if e > s else p[:1]] for v in (*q[:, :3].min(0), *q[:, :3].max(0))]; a = np.clip(np.array(O['a']), -32768, 32767); raw = np.array([3, len(p), len(I), *cols, *ext], np.int32).tobytes() + p.astype(np.int16).tobytes() + a.astype(np.int16).tobytes() + np.array(O['t'], np.uint8).tobytes() + np.array(O['n'], np.int8).tobytes() + I.tobytes()
open(sys.argv[3] + f'/{PK}_b.bin', 'wb').write(gzip.compress(raw, 9)); print('dropped', drop, 'kept', len(info), 'corners', len(p), 'triangles', len(I) // 3, len(raw) >> 10, 'KB ->', os.path.getsize(sys.argv[3] + f'/{PK}_b.bin') >> 10)
smp = [[*(lambda x, z: (x * D[0] + z * D[1], x * N[0] + z * N[1]))(q[0] + ox, q[1] + oz), q[2]] for q in ex['samples']] if isinstance(ex['samples'], list) else []
j = json.load(open(sys.argv[3] + f'/{PK}.json')); off = sorted(street(q[0], q[1]) - q[2] for q in smp if P['box'].bounds[0] < q[0] < P['box'].bounds[2] and P['box'].bounds[1] < q[1] < P['box'].bounds[3]); j['off'] = round(off[len(off) // 2] + 38, 2); j['own'] = int('roofs' in E_); j['foot'] = round(float(np.median([street(u, w) for u in range(-300, 301, 30) for w in range(-260, 261, 20) if abs(w) > 40 and P['cw'].contains(Point(u, w))])), 2); json.dump(j, open(sys.argv[3] + f'/{PK}.json', 'w'), separators=(',', ':')); print('offset', j['off'], len(off)); pickle.dump((info, j['off'] - 38), open(TMP + '/bld.pkl', 'wb'))

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'signs.py')).read())
