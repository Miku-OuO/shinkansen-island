# light.npz (hallbake.py) to the page's files:  python hallwrite.py DIR NAME   -> platform/NAME.bin, NAMEF.webp (floor), NAMEC.webp (ceiling)
import sys, os, json, numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter as G
D, NAME = sys.argv[1:3]; Q = np.load(os.path.join(D, 'light.npz')); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'platform'); CH = (0, 1, 2); cnt = json.loads(str(Q['cnt']))
P = np.stack([Q['pts%d' % k] for k in CH], 1); IM = {}
# the walls: each point's value is one guess among 320 rays, and two pieces that meet have a point each in the same place. Points on one plane are evened out with their neighbours,
# those within .9 m the most, and only with values like their own, so the shade beside a poster or in a corner stays
def lone(p, N, V):
    # a wall's points stand almost a metre apart: one that lies behind a poster's frame or a lamp is dark and smears that dark over all the triangles round it. A point may be darker than the others
    # only if its whole row is (along the floor, under the ceiling) or its whole column (in a corner)
    from scipy.spatial import cKDTree as KD; T = KD(np.c_[p, N * 9]); out = V.copy(); ax = np.stack([N[:, 2], 0 * N[:, 0], -N[:, 0]], 1); up = np.abs(N[:, 1]) < .3
    for i, L in enumerate(T.query_ball_point(np.c_[p, N * 9], 4.6)):
        if not up[i] or len(L) < 6: continue
        L = np.array(L); d = p[L] - p[i]; h = d @ ax[i]; y = d[:, 1]; L_ = np.abs(d @ N[i]) < .012; row = L_ & (np.abs(y) < .16); col = L_ & (np.abs(h) < .16)
        if row.sum() < 3: continue
        r = np.percentile(V[L[row]], 78, 0); c = np.percentile(V[L[col]], 92, 0) if col.sum() > 2 else r; out[i] = np.maximum(V[i], np.minimum(r, c) * .95)
    print('lone points lifted', (out > V * 1.05 + 1e-4).any(1).sum(), 'of', len(V)); return out
def rise(p, N, V):
    # the old boxes stood close to the wall: the points behind them are nearly black, and that dark climbs up the wall over the new, lower or lighter ones. From one point to the one above it a wall grows at most half as bright again (twice beside the floor)
    from scipy.spatial import cKDTree as KD; T = KD(np.c_[p, N * 9]); up = np.abs(N[:, 1]) < .3; out = V.copy()
    for i in np.argsort(-p[:, 1]):
        if not up[i]: continue
        L = np.array(T.query_ball_point(np.r_[p[i], N[i] * 9], 1.3)); d = p[L] - p[i]; ok = (d[:, 1] > .2) & (np.hypot(d[:, 0], d[:, 2]) < .1) & (np.abs(d @ N[i]) < .012)
        if ok.any(): j = L[ok][np.argmin(d[ok, 1])]; out[i] = np.maximum(out[i], out[j] * (.5 if p[i, 1] - p[:, 1].min() < .12 else .70))
    print('raised', (out > V * 1.05 + 1e-4).any(1).sum()); return out
def even(k, o, n):
    import base64; from scipy.spatial import cKDTree as KD; m = JM[k]; p = np.frombuffer(base64.b64decode(m['p']), '<f4').reshape(-1, 3).astype(float); i = np.frombuffer(base64.b64decode(m['i']), '<u4').reshape(-1, 3).astype(int); t = p[i]; f = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); N = np.zeros_like(p)
    for j in range(3): np.add.at(N, i[:, j], f)
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12; R = .9 if k in ('nw', 'fw') else .3; T = KD(np.c_[p, N * 3 * R]); V = P[o:o + n]; L = T.query_pairs(R * 1.0, output_type='ndarray'); a, b = L[:, 0], L[:, 1]; ok = (np.abs(((p[a] - p[b]) * N[a]).sum(1)) < .012) & ((N[a] * N[b]).sum(1) > .995); a, b = a[ok], b[ok]; d2 = ((p[a] - p[b]) ** 2).sum(1) / (.45 * R) ** 2
    if k in ('nw', 'fw'): V = lone(p, N, V)
    same = d2 < 1e-4; print(k, 'pairs', len(a), 'in one place', same.sum(), 'their difference', np.median(np.abs(V[a[same]] - V[b[same]]) / (V[a[same]] + V[b[same]] + .02) * 2, 0).round(3) if same.any() else '')
    for it, sg in enumerate((.30, .22, .16)):
        r = np.abs(np.log((V[a] + .03) / (V[b] + .03))); w = np.exp(-d2[:, None] - (r / sg) ** 2); w = np.where(same[:, None], 1., w); W = np.ones_like(V); S = V.copy()
        for x, y in ((a, b), (b, a)):
            for c in range(3): W[:, c] += np.bincount(x, w[:, c], n); S[:, c] += np.bincount(x, w[:, c] * V[y, c], n)
        V = S / W
    if k in ('nw', 'fw'): V = rise(p, N, V)
    for _ in range(4): W = np.ones(n); S = V.copy(); x, y = a[same], b[same]; W += np.bincount(x, minlength=n) + np.bincount(y, minlength=n); [np.add.at(S[:, c], u, V[v, c]) for c in range(3) for u, v in ((x, y), (y, x))]; V = S / W[:, None]
    P[o:o + n] = V
JM = json.load(open(os.path.join(D, 'hall.json')))['meshes']; o = 0
for k, n in cnt.items(): (k in ('nw', 'fw') or len(JM[k]['p']) and k in ('nk', 'fk')) and even(k, o, n); o += n
def calm(v, a, sp, sr, it): # the bake's grain taken out: a pixel is evened with those around it that are about as bright, so the shade under a seat or along a wall stays
    L = np.log(v + .02); W0 = a.astype(np.float32); R = int(sp * 2.2)
    for k in range(it):
        g = G(W0, 1.2) + 1e-6; Y = np.stack([G(L[..., c] * W0, 1.2) / g for c in range(3)], -1); S = np.zeros_like(L); W = np.zeros(L.shape, np.float32) # the comparison is made on a slightly blurred copy, else every grain protects itself
        for dy in range(-R, R + 1):
            for dx in range(-R, R + 1):
                d2 = dx * dx + dy * dy
                if d2 > R * R: continue
                sh = lambda q: np.roll(q, (dy, dx), (0, 1)); w = np.exp(-d2 / (2 * sp * sp) - ((sh(Y) - Y) / sr) ** 2 / 2) * sh(W0)[..., None]; S += w * sh(L); W += w
        L = np.where(W > 1e-4, S / np.maximum(W, 1e-4), L)
    return np.maximum(np.exp(L) - .02, 0)
for n, s in (('fl', .8), ('ce', 1.0)):
    a = Q[n + 'a'] > .5; I = []
    for k in CH: v = np.where(a, Q[n + str(k)], 0); w = G(a.astype(float), s) + 1e-9; v = G(v, s) / w; I.append(np.where(a, v, 0))
    far = np.stack(I, -1).astype(np.float32); far = calm(far, a, 3.2 if n == 'fl' else 2.2, .16, 2)
    if n == 'ce': # a lamp that lies in the ceiling doesn't light the ceiling beside itself: without its own glare the lamp keeps a clean edge
        from scipy.ndimage import percentile_filter as PF
        for c in (1, 2): m = PF(np.where(a, far[..., c], 0), 40, size=17); far[..., c] = np.where(m > .01, np.minimum(far[..., c], m * 1.28 + .01), far[..., c])
    f = far.copy(); w = a.astype(float) # beyond the rim the nearest light goes on, so nothing dark creeps in
    for _ in range(3): b = G(w, 2.); g = np.stack([G(f[..., c] * w, 2.) / (b + 1e-6) for c in range(3)], -1); f = np.where((w > .5)[..., None], f, np.where((b > .01)[..., None], g, 0)); w = np.maximum(w, (b > .01))
    IM[n] = f; print(n, f.shape, 'mean', far[a].mean(0).round(3), 'top', np.percentile(far[a], 99.8, 0).round(3))
print('points mean', P.mean(0).round(3), 'top', np.percentile(P, 99.8, 0).round(3)); cap = np.percentile(P, 99.6, 0); CI = {n: np.percentile(IM[n].reshape(-1, 3), 99.6, 0) for n in IM} # the lamps' own spots on the ceiling may run over
sc = float(os.environ.get('SCALE', 1)); enc = lambda v, cap=cap: np.round(255 * np.sqrt(np.clip(v / cap, 0, 1))).astype(np.uint8)
at, o, B = {}, 0, b''
for k, n in cnt.items(): at[k] = [len(B), n]; B += enc(P[o:o + n]).tobytes(); o += n
J = json.dumps(dict(at=at, cap=[float(c) * sc for c in cap], capF=[float(c) * sc for c in CI['fl']], capC=[float(c) * sc for c in CI['ce']], box=[float(v) for v in Q['box'][[0, 1, 2, 3]]])).encode(); J += b' ' * (-len(J) % 4); open(os.path.join(OUT, NAME + '.bin'), 'wb').write(np.uint32(len(J)).tobytes() + J + B)
for n, c, q in (('fl', 'F', 88), ('ce', 'C', 88)): Image.fromarray(enc(IM[n], CI[n])).save(os.path.join(OUT, NAME + c + '.webp'), quality=q, method=6) # row 0 = the lowest w
print({f: os.path.getsize(os.path.join(OUT, NAME + f)) for f in ('.bin', 'F.webp', 'C.webp')}, 'caps', cap, CI)
