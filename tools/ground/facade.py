"""python3 facade.py GLB PLAN.pkl OUT : the PLATEAU buildings round the station with proper fronts instead of an aerial photo stretched over their walls.
The shapes are PLATEAU's; each wall gets whole bays and floors, a colour from the photo and one of a few kinds of front after the building's height and size (estimated)."""
import sys, json, math, gzip, pickle, os, numpy as np; from glb import read; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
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
nv = 0; O = dict(p=[], a=[], t=[], n=[], i=[]); seed = 0; tint = np.zeros(3)
def add(pp, uvt, sty, nn):
    global nv
    loc = {}; ix = []
    for p, uv, no in zip(pp, uvt, nn):
        ky = (round(p[0] * 64), round((p[1] - 0) * 64), round(p[2] * 64), round(uv[0] * 128), round(uv[1] * 128), round(uv[2] * 128), tuple(int(round(v * 127)) for v in no))
        if ky not in loc: loc[ky] = nv; nv += 1; O['p'].append(ky[:3] + (seed,)); O['a'].append(ky[3:6] + (0,)); O['t'].append((*[int(v) for v in tint], sty)); O['n'].append(ky[6] + (0,))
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
    s = 2 if H > 95 else (2 if r < .3 else 0) if H > 45 else (0 if r < .34 else 1 if r < .62 else 3 if r < .86 else 2) if H > 16 else (1 if r < .55 else 3 if r < .7 and A < 500 else 4) if A < 900 else (4 if H < 11 else 0)
    bw, fh, gf = [(3.2, 3.9, 4.6), (2.9, 3.4, 3.9), (1.6, 3.9, 5.2), (3.6, 2.95, 3.6), (4.2, 3.6, 3.6)][s]; nF = max(1, round((H - gf - .9) / fh)) if H > gf + 3 else 1; f = (H - gf - .9) / nF if H > gf + 3 else max(2.4, H - .6); gf = gf if H > gf + 3 else 0.
    if s == 2: tint = tint * .4 + np.array([214, 206, 192]) * .6 if H > 95 else tint
    ang = np.round(np.arctan2(n[k][:, 2], n[k][:, 0]) / math.radians(3)).astype(int); ang[ang == -60] = 60; grp = {}
    for q, w in enumerate(W):
        if w: a = ang[q]; e = math.radians(3 * a); d = round((tr[q][0][0] * math.cos(e) + tr[q][0][2] * math.sin(e)) / .4); key = next((z for z in ((a, d), (a, d - 1), (a, d + 1)) if z in grp), (a, d)); grp.setdefault(key, []).append(q)
    seed = int(r * 255)
    for (a, d), qs in grp.items():
        no = n[k][qs].mean(0); no[1] = 0; no /= np.linalg.norm(no); al = np.array([-no[2], 0, no[0]]); q = tr[qs].reshape(-1, 3); al = -al; t_ = q @ al; t0, t1 = t_.min(), t_.max(); w = t1 - t0; nb = max(1, round(w / bw)); yt = q[:, 1].max(); vt = (yt - y0 - gf) / f; sty = s
        if w < 1.1: sty = 5 # a pier or a corner: plain wall
        if w > 7 and s == 1 and hsh(a, d, b) < .3: sty = 4 # a side wall with few windows
        u = (t_ - t0) / max(.01, w) * nb; v = (q[:, 1] - y0 - gf) / f; qq = q.copy(); qq[q[:, 1] < y0 + .05, 1] -= 1.5; v = (qq[:, 1] - y0 - gf) / f; add(qq, np.stack([u, v, np.full(len(u), vt)], 1), sty + 8 * (gf > 0), np.repeat(no[None], len(q), 0))
    for q in np.nonzero(~W)[0]:
        if n[k][q][1] < -.5 and tr[q][:, 1].max() < y0 + .3: continue # the floor
        no = n[k][q] * (1 if n[k][q][1] > 0 or n[k][q][1] < -.5 else 1); add(tr[q], np.zeros((3, 3)), 6, np.repeat(no[None], 3, 0))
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
            L_ = math.dist(a, b); no = np.array([(b[1] - a[1]) / L_, 0, -(b[0] - a[0]) / L_]); nb = max(1, round(L_ / 2.4)); q = [(a[0], y0 - .6, a[1]), (b[0], y0 - .6, b[1]), (b[0], y0 + h, b[1]), (a[0], y0 + h, a[1])]; uv = [(0, -1.5, .2), (nb, -1.5, .2), (nb, .2, .2), (0, .2, .2)]; add([q[k] for k in (0, 2, 1, 0, 3, 2)], [uv[k] for k in (0, 2, 1, 0, 3, 2)], 8 + 2, [no] * 6)
        c = np.array(r_); t = mapbox_earcut.triangulate_float64(c, np.array([len(c)], np.uint32)).reshape(-1, 3)
        for z in t:
            k = [(c[q][0], y0 + h - .1, c[q][1]) for q in z]; e = np.cross(np.subtract(k[1], k[0]), np.subtract(k[2], k[0])); k = k if e[1] > 0 else k[::-1]; add(k, [(0, 0, 0)] * 3, 7, [np.array([0, 1., 0])] * 3)
    COL[8] += O['i']; O['i'] = []
p = np.array(O['p'], np.int64); y = p[:, 1].min(); p[:, 1] -= 38 * 64; assert np.abs(p).max() < 32768, np.abs(p).max(0)
cols = np.cumsum([0] + [len(c) for c in COL]); I = np.array([i for c in COL for i in c], np.uint32); ext = [int(v) for s, e in zip(cols, cols[1:]) for q in [p[I[s:e]] if e > s else p[:1]] for v in (*q[:, :3].min(0), *q[:, :3].max(0))]; a = np.clip(np.array(O['a']), -32768, 32767); raw = np.array([3, len(p), len(I), *cols, *ext], np.int32).tobytes() + p.astype(np.int16).tobytes() + a.astype(np.int16).tobytes() + np.array(O['t'], np.uint8).tobytes() + np.array(O['n'], np.int8).tobytes() + I.tobytes()
open(sys.argv[3] + '/ng_b.bin', 'wb').write(gzip.compress(raw, 9)); print('dropped', drop, 'kept', len(info), 'corners', len(p), 'triangles', len(I) // 3, len(raw) >> 10, 'KB ->', os.path.getsize(sys.argv[3] + '/ng_b.bin') >> 10)
smp = [[*(lambda x, z: (x * D[0] + z * D[1], x * N[0] + z * N[1]))(q[0] + ox, q[1] + oz), q[2]] for q in ex['samples']] if isinstance(ex['samples'], list) else []
j = json.load(open(sys.argv[3] + '/ng.json')); off = sorted(street(q[0], q[1]) - q[2] for q in smp if abs(q[0]) < 620 and -330 < q[1] < 360); j['off'] = round(off[len(off) // 2] + 38, 2); json.dump(j, open(sys.argv[3] + '/ng.json', 'w'), separators=(',', ':')); print('offset', j['off'], len(off)); pickle.dump((info, j['off'] - 38), open('/tmp/ng/bld.pkl', 'wb'))

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'signs.py')).read())
