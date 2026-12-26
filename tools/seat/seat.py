# One kind of seat: soft parts, hard parts, light, and the file the page reads.
#   python seat.py OUTDIR KEY          everything (a few minutes)
#   python seat.py OUTDIR KEY fast     the same with a coarser light
#   python seat.py OUTDIR KEY geo      only shapes and colours changed: the light worked out before is used again
#   python seat.py OUTDIR KEY look     quick pictures of the shape
import sys, os, json, time, numpy as np, bpy, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from kit import *; import shape, fabric, cover, parts, kinds
from shape import sst, mix; from parts import TY0, TY1, PZ
OUT = sys.argv[1]; KEY = sys.argv[2]; MODE = sys.argv[3] if len(sys.argv) > 3 else 'all'; FAST = MODE != 'all'; Tst = time.time(); TMP = f'/tmp/_seat_{KEY}'; os.makedirs(TMP, exist_ok=True)
def log(*a): print(f'[{time.time() - Tst:.0f}s]', KEY, *a, flush=True)
K = kinds.KINDS[KEY]; SW = K['sw']; NS = K.get('n', 3); bw = K.get('bw', SW - .022); cw = K.get('cw', bw); H = K['H']; hc = K.get('h', .155); BK = shape.Back(bw, H, **K['back']); CU = shape.Cushion(cw, K.get('L', .47), hc, **K.get('cush', {})); rb = K.get('rb', .20); SOFT = K.get('soft', 1)
cr, sr = math.cos(rb), math.sin(rb)
def toSeat(P): x, y, z = P[..., 0], P[..., 1], P[..., 2]; return np.stack([-.25 + cr * x - sr * y, .47 + sr * x + cr * y, z], -1)   # back frame -> seat
c5, s5 = math.cos(.05), math.sin(.05)
def cuSeat(P): x, y, z = P[..., 0], P[..., 1], P[..., 2]; return np.stack([-.232 + c5 * x - s5 * y, .4815 - hc + s5 * x + c5 * y, z], -1)
near = lambda a, s, w: np.exp(-((a - s) / w) ** 2)
# ---------- soft parts, fine ----------
def ring(part, a, b):
    """both halves joined into one ring: a runs over the +z side and back over the -z side"""
    A = np.concatenate([a, a[-2:0:-1]]); sg = np.concatenate([np.ones(len(a)), -np.ones(len(a) - 2)]); AA, BB = np.meshgrid(A, b, indexing='ij'); P = part.P(AA, BB); P[..., 2] *= sg[:, None]; return P, AA, BB, sg
def upsize(h, n, m, close=True):
    k = h.shape[0]; e = np.concatenate([h[-3:], h, h[:3]]) if close else h; s = n / k; im = Image.fromarray(e.astype('f4')); r = np.asarray(im.resize((m, round(e.shape[0] * s)), Image.BICUBIC)); o = round(3 * s) if close else 0; return r[o:o + n][:n]
def folds(part, seams, soft, seed):
    """broad folds first, on a coarse cloth, then the small ones along the seams"""
    o = []
    for (na, nb), fine, mv, it in (((40, 66), 0, .007, 500), ((76, 136), 1, .003, 350)):
        if MODE == 'look': o.append(np.zeros((na * 2 - 2, nb))); continue
        P, A, BB, sg = ring(part, np.linspace(0, 1, na), np.linspace(0, 1, nb)); N = outward(part, P); pin = np.zeros(A.shape)
        for s in seams: pin[np.abs(A - s) < .5 / (na - 1)] = 1
        for g in getattr(part, 'quilt') or (): pin[(np.abs(BB / part.B1 - g) < .55 / (nb - 1) / part.B1) & (A < seams[0])] = 1
        pin[:, 0] = pin[:, -1] = 1; ea, eb = [v * uneven(A.shape, seed + 20 + 10 * fine + i, 14 if fine else 9) for i, v in enumerate(soft(A, BB, sg, fine))]; o.append(((cover.settle(P, N, pin, ea, eb, bend=.07 if fine else .05, foam=.004, iters=it, seed=seed + fine, mx=mv) - P) * N).sum(-1) * SOFT)
    return o
def uneven(shape, seed, r=9):  # nobody sews evenly
    q = cover.blur(np.random.default_rng(seed).normal(0, 1, shape), r, True); return np.clip(1 + 1.1 * q / q.std(), .05, 3)
def outward(part, P):
    N = cover.dirs(P, True); c = P.mean((0, 1)); return N if ((P - c) * N).sum() > 0 else -N
SA, SB = (BK.A[1] + BK.A[2]) / 2, (BK.A[3] + BK.A[4]) / 2; CA = (CU.A[1] + CU.A[2]) / 2; QB, QC = bool(BK.quilt), bool(CU.quilt)
def softB(A, b, sg, fine):
    V = b / BK.B1; fr = A < SA; sm = near(A, SA, .06) + .8 * near(A, SB, .05); g = sum(near(V, q, .05) for q in BK.quilt) * fr if QB else 0
    if fine: return .004 + .012 * sm + .012 * g, .006 + .050 * sm * (V < 1)
    if QB: return .012 + .022 * g, .006 * fr + .004
    return .010 + .03 * near(V, .70, .10) * fr, .010 + .026 * near(V, .24, .22) * fr + .02 * near(V, .72, .1) * (A > .2) * fr + .008 * (~fr)
def softC(A, b, sg, fine):
    t = b / CU.B1; sm = near(A, CA, .07); g = sum(near(t, q, .06) for q in CU.quilt) * (A < CA) if QC else 0
    if fine: return .004 + .012 * sm + .010 * g, .006 + .055 * sm
    return .005 + .022 * near(t, .12, .22) * (A < .5) + .012 * near(A, CA - .1, .12) + .014 * g, .004 + (.030 * near(t, .95, .2) * (A < .5) + .016 * near(t, .12, .16)) * (.4 if QC else 1)
def stitch(a, s, w): return np.exp(-(np.abs(a - s) / w) ** 2)
hB = folds(BK, (SA, SB), softB, 3); hC = folds(CU, (CA,), softC, 11); hB, hC = [(cover.blur(a, 1, True) * k, b * 1.4) for (a, b), k in ((hB, 1.45), (hC, 1.6))]; log('folds', [round(float(h.max() * 1000), 1) for h in (*hB, *hC)], 'mm')
def soft(part, hs, seams, na, nb, tr, b=None):
    b1 = part.B1; b = b if b is not None else np.concatenate([np.linspace(0, b1, nb), np.linspace(b1, 1, nb // 5)[1:]]); P, A, BB, sg = ring(part, np.linspace(0, 1, na), b); N = outward(part, P); n, m = P.shape[:2]
    j = np.clip(b * (hs[0].shape[1] - 1), 0, hs[0].shape[1] - 1); h = 0
    for q in hs: r = upsize(q, n, 400); jj = b * 399; j0 = np.floor(jj).astype(int).clip(0, 398); h = h + r[:, j0] * (1 - (jj - j0)) + r[:, j0 + 1] * (jj - j0)
    w = part.size[0]; V = BB / b1; Z = np.abs(P[..., 2]); U = np.clip(Z / part.w, 0, 1)
    for s in seams: h = h - .0035 * stitch(A, s, .0032 / w) + .0012 * (stitch(A, s - .008 / w, .004 / w) + stitch(A, s + .008 / w, .004 / w))  # the seam sinks in, the cloth stands up beside it
    for g in part.quilt or (): h = h - .0030 * stitch(V, g, .0030 / H) * (A < seams[0])
    u0 = K.get('u0')
    if u0: h = h - .0030 * stitch(U, u0, .0035 / part.w) * (A < seams[0]) * (V > .03) * sst((1 - BB) / .05)   # the middle panel is sewn in
    if K.get('dia'):  # quilted in diamonds
        X = P[..., 1] if part is BK else P[..., 0]; s_ = .052; d = np.minimum(np.abs(((X + 1.35 * P[..., 2]) / s_ + .5) % 1 - .5), np.abs(((X - 1.35 * P[..., 2]) / s_ + .5) % 1 - .5)); h = h + (.0032 * sst(d / .36) - .0032) * (A < seams[0]) * sst((u0 - U) / .03) * sst((V - .03) / .02) * sst((1 - BB) / .05)
    if part is BK:  # smoother under the head piece; the border of two cloths, a line across the small of the back, one along each side of the rear
        if HK == 'cloth': h = h * (1 - .92 * sst((V - HC.v0 + .055) / .08) * sst((HC.w0 + .006 - Z) / .02) * (A < .5) - .92 * (BB > b1 * .93) * (A >= .5) * sst((HC.w0 + .006 - Z) / .02))
        if K.get('hoop'): h = h - .0022 * stitch(V, K['hoop'], .004) * (A < .19)
        if K.get('arch'): h = h - .0028 * stitch(V, K['arch'][0] + K['arch'][1] * (1 - U * U) * (A < SA), .0035 / H)
        if not K.get('board'): h = h - .0014 * stitch(A, .73, .0032 / w) * (V > .3) * (V < .97)
    elif not QC and not u0: h = h - .0022 * stitch(np.hypot((P[..., 0] - .02) / .47, P[..., 2] / part.w / .86), 1, .012) * (A < part.A[1]) * (P[..., 0] > .18)
    return P + N * h[..., None], A, BB, sg
def relief(Lm):
    """the folds, seams and stitches once more, straight from the surface: light from above and in front, and a shade where the cloth dips in"""
    for part, hs, se, tr, ks in ((BK, hB, (SA, SB), toSeat, ('BO', 'BN')), (CU, hC, (CA,), cuSeat, ('CO', 'CN'))):
        x, y, w, h = CH[ks[0]]; P, A, BB, sg = soft(part, hs, se, w, h, tr, np.linspace(0, 1, h)); P0 = part.P(A, BB); P0[..., 2] *= sg[:, None]; o = tr(np.zeros(3)); turn = lambda N: tr(N) - o; N0 = outward(part, P0); H_ = ((P - P0) * N0).sum(-1); N = cover.dirs(P, True); N = N if (N * N0).sum() > 0 else -N
        D = ((turn(N) - turn(N0)) @ np.array([.42, .90, 0])); dip = np.minimum(0, H_ - cover.blur(H_, 14, True)) / .0016; f = np.clip(1 + K.get('relief', 1.25) * D + .16 * np.maximum(dip, -2), .45, 1.6)
        for k, i in ((ks[0], np.arange(w)), (ks[1], np.concatenate([[0], np.arange(P.shape[0] - 1, w - 2, -1)]))): x, y, w, h = CH[k]; Lm[y:y + h, x:x + w] *= f[i].T[::-1]
    x, y, w, h = CH['HC']; Q, N0, a, b = HC.smooth(w, h, 14 if HK == 'cloth' else 2); H_ = upsize(hcH, w, h, close=False) + HC.edge(a, b); N0 = cover.dirs(Q, False); N = cover.dirs(Q + N0 * H_[..., None], False); s_ = 1 if N0[w // 2, h // 2 if HK == 'pillow' else h // 4, 0] > 0 else -1; o = toSeat(np.zeros(3)); D = s_ * ((toSeat(N) - toSeat(N0)) @ np.array([.42, .90, .25])); hem = HC.hem(a, b); Lm[y:y + h, x:x + w] *= np.clip(1 + 1.7 * D - hem, .5, 1.5).T[::-1]; return Lm
def atlas(k, a, b):  # where a chart lies on the map
    x, y, w, h = CH[k]; return np.stack([(x + a * w) / 1024, 1 - (y + (1 - b) * h) / 1024], -1)
CH = {'BO': (4, 4, 500, 574), 'BN': (516, 4, 500, 574), 'CO': (4, 588, 386, 430), 'CN': (400, 588, 386, 430), 'HC': (796, 588, 222, 430)}
MT = fabric.METRES[K['fab']]
def masks(size=512):
    """where the second cloth, the leather and the piping go, drawn on the same map as the light"""
    S_ = 1024; M = np.zeros((S_, S_, 3))
    if K.get('mask'):
        for part, S0, p, ks in ((BK, SA, 'B', ('BO', 'BN')), (CU, CA, 'C', ('CO', 'CN'))):
            for k in ks:
                x, y, w, h = CH[k]; x0, y0, x1, y1 = [max(0, x - 5), max(0, y - 5), min(S_, x + w + 5), min(S_, y + h + 5)]; a, b = np.meshgrid(((np.arange(x0, x1) + .5 - x) / w).clip(0, 1), (1 - (np.arange(y0, y1) + .5 - y) / h).clip(0, 1)); P = part.P(a, b); r = K['mask'](p, a, b / part.B1, np.clip(np.abs(P[..., 2]) / part.w, 0, 1), S0); M[y0:y1, x0:x1] = np.stack(r, -1)
    im = Image.fromarray((M * 255).astype('uint8')); return im.resize((size, size), Image.BOX) if size != S_ else im
def vcol(part, V): # a colour that changes up the back
    if not K.get('grad'): return np.ones((*V.shape, 3))
    rgb = lambda c: np.array([(c >> 16) & 255, (c >> 8) & 255, c & 255]) / 255
    if part is CU: return np.broadcast_to(rgb(K['cushc']), (*V.shape, 3))
    g = K['grad']; return np.stack([np.interp(V, [p for p, _ in g], [rgb(c)[i] for _, c in g]) for i in range(3)], -1)
def softObj(name, part, hs, seams, na, nb, tr, keys, mat):
    P, A, BB, sg = soft(part, hs, seams, na, nb, tr); n, m = P.shape[:2]; t = np.stack(part.tile(A, BB), -1); t[..., 0] *= sg[:, None]
    P = tr(P); obs = []
    for s, k in ((1, keys[0]), (-1, keys[1])):  # two objects, one for each half, so each has its own piece of the map
        i = np.arange(na) if s > 0 else np.concatenate([[0], np.arange(n - 1, na - 2, -1)]); a = A[i]; bb = BB[i]; F = grid(len(i), m, flip=(s > 0) != (part is CU)); obs.append(mesh(f'{name}{k}', P[i].reshape(-1, 3), F, uv=atlas(k, a, bb).reshape(-1, 2), uv2=(t[i] / MT).reshape(-1, 2), mat=mat))
    return obs
# the piece at the head: a cloth laid over it, or a pillow with a cloth round it
class HeadCloth:
    v1 = .945; cuts = (); band = (1., 1.)
    def __init__(s, col, o): s.v0, s.w0, s.w1 = o.get('v0', .655), o.get('w0', .149), o.get('w1', .138); s.off = .0035; s.col = s.col2 = col
    def P(s, a, b):  # a -1..1 across, b 0 front hem .. 1 rear hem
        B1 = BK.B1; sf, st, sr_ = .62, .24, .14; f = np.clip(b / sf, 0, 1); t = np.clip((b - sf) / st, 0, 1); r = np.clip((b - sf - st) / sr_, 0, 1); hw = mix(s.w1, s.w0, sst(f)); z = a * hw; sg = np.sign(z) + (z == 0)
        v = np.where(b < sf, mix(s.v0, 1, f), 1); w = BK.hw(np.full_like(b, 1.)); ue = 1 - BK.rc / w; u = np.clip(np.abs(z) / w / ue, 0, 1); af = u * BK.A[1]; ar = 1 - u * (1 - BK.A[4])
        q = np.where(t < .5, 2 * t, 2 - 2 * t); bb = np.where(b < sf, v * B1, np.where(b < sf + st, B1 + (1 - B1) * q, mix(1, s.v1, r) * B1)); P = BK.P(np.where(b < sf + st / 2, af, ar), bb); P[..., 2] *= sg; return P
    def smooth(s, na, nb, k=3):
        a, b = np.meshgrid(np.linspace(-1, 1, na), np.linspace(0, 1, nb), indexing='ij'); P = s.P(a, b); Q = P.copy()
        for _ in range(k): Q[:, 1:-1] = (Q[:, :-2] + 2 * Q[:, 1:-1] + Q[:, 2:]) / 4
        N = cover.dirs(Q, False); N = N if N[na // 2, 3, 0] > 0 else -N; return Q + N * (s.off + .0025 * near(b, .66, .07))[..., None], N, a, b
    def edge(s, a, b): return 0 * a
    def hem(s, a, b): return .10 * (near(np.minimum(b, 1), .022, .004) + near(np.abs(a), .957, .006))
    def inside(s, a, Y, Z): return np.minimum(s.w0 + .003 - Z, np.where(a < .5, Y - (s.v0 * .8 - .009), Y - .748))
    def fold(s):
        P, N, a, b = s.smooth(26, 50); 
        if MODE == 'look': return a * 0
        lea = K['head'][0] == 'hide'; pin = np.zeros(a.shape); pin[:, -1] = 1; pin[:, 31:36] = .6; hem = 1 - sst(b / .5); un = lambda k: np.clip(1 + .9 * (lambda q: q / q.std())(cover.blur(np.random.default_rng(k).normal(0, 1, a.shape), 6, False)), .1, 3); X = cover.settle(P, N, pin, (.008 + .040 * hem) * un(1), (.004 + .012 * near(b, .50, .12)) * un(2), close=False, bend=.05, foam=.001, iters=900, seed=5, mx=.010, keep=.01, grav=1e-5, amp=.002)
        X = X + N * (.0035 * hem ** 5 * (.4 + .6 * np.abs(a) ** 2))[..., None]; return cover.blur(((X - P) * N).sum(-1), 3 if lea else 1, False) * (.9 if lea else 1.8)
class Pillow:
    """lies on the head of the back and follows its hollow; a -1..1 across, b 0..1 from below over the front to above"""
    def __init__(s, col, col2, o): s.col, s.col2 = col, col2; s.pw, s.ph, s.cw, s.y, s.d = o['pw'] / 2, o['ph'], o['cw'], o['y'] * H, o.get('d', .046); s.v0 = 9; s.w0 = s.pw
    def P(s, a, b):
        e = np.maximum(0, 1 - np.abs(a) ** 7) ** .5; th = (b - .5) * np.pi; z = a * s.pw * .995; k = np.sign(np.sin(th)) * np.abs(np.sin(th)) ** .85; y = s.y + k * s.ph / 2 * np.maximum(.72, e) + .006 * np.cos(np.pi * a / 2) * k; u = np.clip(np.abs(z) / BK.w, 0, 1); x = BK.front(u, np.clip(y / H, 0, 1)); xc = BK.front(u, s.y / H); x = mix(x, xc, .6)
        return np.stack([x - .008 + s.d * np.maximum(0, np.cos(th)) ** .62 * np.maximum(.06, e), y, z], -1)
    def smooth(s, na, nb, k=0):
        a, b = np.meshgrid(np.linspace(-1, 1, na), np.linspace(0, 1, nb), indexing='ij'); P = s.P(a, b); N = cover.dirs(P, False); N = N if N[na // 2, nb // 2, 0] > 0 else -N; return P, N, a, b
    def edge(s, a, b): return .0022 * sst((s.cw - np.abs(a)) / .012 + .5) * (s.cw < .95) - .0025 * near(b, .5, .006) * (np.abs(a) > .985)
    def hem(s, a, b): return .16 * near(np.abs(a), s.cw + .012, .010) * (s.cw < .95) + .06 * near(np.abs(a), s.cw - .035, .005) * (s.cw < .95)
    def inside(s, a, Y, Z): return np.where(a < .5, np.minimum(s.pw - Z, s.ph / 2 - np.abs(Y - s.y)) - .006, -1)
    def fold(s):
        P, N, a, b = s.smooth(34, 40)
        if MODE == 'look': return a * 0
        pin = np.zeros(a.shape); pin[:, 0] = pin[:, -1] = 1; pin[0] = pin[-1] = 1; un = lambda k: np.clip(1 + .9 * (lambda q: q / q.std())(cover.blur(np.random.default_rng(k).normal(0, 1, a.shape), 6, False)), .1, 3); X = cover.settle(P, N, pin, (.006 + .030 * near(np.abs(a), .85, .25) + .02 * near(b, .2, .2)) * un(1), (.006 + .020 * near(np.abs(a), .8, .3)) * un(2), close=False, bend=.05, foam=.002, iters=600, seed=5, mx=.006, keep=.02, amp=.0015); return cover.blur(((X - P) * N).sum(-1), 1, False) * 1.4
hk = K['head']; HK = 'pillow' if hk[0] == 'pillow' else 'cloth'; HC = Pillow(hk[1], hk[2], hk[3]) if HK == 'pillow' else HeadCloth(hk[1], hk[2] if len(hk) > 2 else {}); hcH = HC.fold(); log('head', round(float(hcH.max() * 1000), 1), 'mm')
def clothObj(mat):
    k = 6 if HK == 'cloth' else 0; hs = upsize(hcH, 88, 168, close=False); Q, N, a, b = HC.smooth(88, 168, k); Q = Q + N * (hs + HC.edge(a, b))[..., None]
    if HK == 'cloth': hemm = .0009 * ((b < .04) | (np.abs(a) > .955)); Q = Q + N * hemm[..., None]; Q = Q - N * .0035 * ((b < .001) | (b > .999) | (np.abs(a) > .999))[..., None]
    n, m = a.shape; return mesh('HC', toSeat(Q).reshape(-1, 3), grid(n, m, flip=True), uv=atlas('HC', (a + 1) / 2, b).reshape(-1, 2), mat=mat)
PT = parts.Parts(K, BK, CU, toSeat); TW = PT.TW; HT = bool(PT.table)
# ---------- coarse, for the page ----------
def low(part, s, key, q, tr):
    """one half (s +1 / -1) of a soft part: points, normals, map, cloth, colour, faces"""
    A, B1 = part.A, part.B1; cap = lambda k: B1 + (1 - B1) * k; ql = part.quilt; big = BK.ear > .1
    if part is BK: a = [[0, .79 * A[1], A[1], A[2], A[3], 1], [0, .32 * A[1], .58 * A[1], .78 * A[1], .90 * A[1], A[1], SA, A[2], A[3], SB, A[4], 1 - .78 * (1 - A[4]), 1]][q]; b = [[0, .34, .57, .74, B1, cap(.5), 1], [0, .2, .42, .56, .63, .70, .78, B1, cap(.24), cap(.5), 1]][q]
    else: a = [[0, A[1], A[2], A[3]], [0, .5 * A[1], .85 * A[1], A[1], CA, A[2], A[3], A[4], 1]][q]; b = [[0, B1, cap(.25), cap(.45), 1], [0, .15, .4, B1, cap(.13), cap(.27), cap(.45), 1]][q]
    if ql and len(ql) > 1:  # the middles and the seams of the padded rolls
        g = [0, *ql, 1]; m = [(g[i] + g[i + 1]) / 2 for i in range(len(g) - 1)]; keep = [x for x in b if x >= B1]; b = sorted([0] + [B1 * x for x in (m + (list(ql) if q or part is BK else []))] + keep)
        if part is BK and q: a = [0, .5 * A[1], .85 * A[1], A[1], SA, A[2], A[3], A[4], 1]
    elif part is BK and big and q: b = [0, .18, .36, .48, .58, .68, .78, B1, cap(.24), cap(.5), 1]
    AA, BB = np.meshgrid(a, b, indexing='ij'); f = lambda a, b: part.P(np.clip(a, 0, 1), np.clip(b, 0, 1)); e = 2e-3; da = f(AA + e, BB) - f(AA - e, BB); eb = e * (6 if ql else 1); db = f(AA, BB + eb) - f(AA, BB - eb)
    edge = (AA < e) | (AA > 1 - e); da[edge, 0] = 0 if part is BK else da[edge, 0]; N = np.cross(db, da)
    if part is not BK: da0 = np.where(edge[..., None], np.stack([0 * AA, 0 * AA, np.where(AA < .5, 1, -1)], -1), da); N = np.cross(db, da0)
    P = f(AA, BB); end = BB > 1 - 1e-6; N[end] = (0, 1, 0) if part is BK else (1, .15, 0)
    if part is BK: N[edge & ~end, 2] = 0
    N /= np.maximum(1e-12, np.linalg.norm(N, axis=-1, keepdims=True)); c = P.mean((0, 1)); c[2] = 0
    if ((P - c) * N).sum() < 0: N = np.where(end[..., None], N, -N)
    if part is BK and HK == 'cloth': P = P - N * ((.006 if q else .009) * sst((HC.w0 + .007 - P[..., 2]) / .012) * np.where(AA < .5, sst((BB - (HC.v0 - .055)) / .04), sst((BB - B1 * .955) / .01)))[..., None]   # out of the way under the white cloth
    t = np.stack(part.tile(AA, BB), -1) / MT; P[..., 2] *= s; N[..., 2] *= s; t[..., 0] *= s; o = tr(np.zeros(3)); F = grid(len(a), len(b)); return tr(P).reshape(-1, 3), (tr(N) - o).reshape(-1, 3), atlas(key, AA, BB).reshape(-1, 2), t.reshape(-1, 2), vcol(part, BB / B1).reshape(-1, 3), F
def lowHead(q):
    """pieces (points, normals, map, colour, faces)"""
    A_, B_ = 88, 168; o = toSeat(np.zeros(3)); out = []
    if HK == 'cloth':
        na = [4, 7][q]; Q, N, a0, b0 = HC.smooth(A_, B_, 6); Q = Q + N * upsize(cover.blur(hcH, 3, False), A_, B_, close=False)[..., None] + N * (.0015 + .002 * near(b0, .74, .12))[..., None]; i = np.linspace(0, A_ - 1, na).round().astype(int); bs = [0, .32, .62, .74, .86, 1] if q == 0 else [0, .12, .25, .38, .50, .62, .68, .74, .80, .86, .93, 1]; segs = [(i, HC.col)]
    else:
        Q, N, a0, b0 = HC.smooth(A_, B_); Q = Q + N * upsize(cover.blur(hcH, 3, False), A_, B_, close=False)[..., None]; ix = lambda L: np.array([round((v + 1) / 2 * (A_ - 1)) for v in L]); c = HC.cw
        L1 = [[-c, 0, c], [-c, -.45 * c, 0, .45 * c, c]][q]; L2 = [[c, .97, 1], [c, (c + .93) / 2, .93, .98, 1]][q]; segs = [(ix(L1), HC.col2), (ix(L2), HC.col), (ix([-v for v in L2[::-1]]), HC.col)] if c < .95 else [(ix([[-1, -.94, 0, .94, 1], [-1, -.975, -.85, -.45, 0, .45, .85, .975, 1]][q]), HC.col2)]; bs = [[0, .10, .5, .90, 1], [0, .05, .16, .32, .5, .68, .84, .95, 1]][q]
    j = (np.array(bs) * (B_ - 1)).round().astype(int); Nn = cover.dirs(Q, False); Nn = Nn if Nn[44, 5 if HK == 'cloth' else 80, 0] > 0 else -Nn
    for i, col in segs:
        P = Q[i][:, j]; n = Nn[i][:, j]; a, b = a0[i][:, j], b0[i][:, j]
        if HK == 'cloth': P = np.pad(P, ((1, 1), (1, 0), (0, 0)), 'edge'); n = np.pad(n, ((1, 1), (1, 0), (0, 0)), 'edge'); a = np.pad(a, ((1, 1), (1, 0)), 'edge'); b = np.pad(b, ((1, 1), (1, 0)), 'edge'); P[0] -= n[0] * .010; P[-1] -= n[-1] * .010; P[:, 0] -= n[:, 0] * .010; n[0] = (.1, 0, -1); n[-1] = (.1, 0, 1); n[1:-1, 0] = (.1, -1, 0)   # hem turned in to the seat
        out.append((toSeat(P).reshape(-1, 3), (toSeat(n) - o).reshape(-1, 3), atlas('HC', (a + 1) / 2, b).reshape(-1, 2), col, grid(P.shape[0], P.shape[1], flip=True)))
    return out
def orient(P, N, F):  # triangles that face the way their normals do
    T = []
    for f in F:
        for k in range(1, len(f) - 1):
            t = (f[0], f[k], f[k + 1]); p = P[list(t)]; n = np.cross(p[1] - p[0], p[2] - p[0]); l = np.linalg.norm(n)
            if l < 1e-10: continue
            T.append(t if n @ N[list(t)].sum(0) > 0 else (t[0], t[2], t[1]))
    return np.array(T, int)
def quad(cx, cy, w, h, off, tilt=0):  # a print on the rear: u to the right as seen from behind
    P = np.array([[cx + sx * w / 2, cy + sy * h / 2, off] for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); return PT.onRear(P), np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float)
ZA = SW / 2 + .30
def scene(q, pmat, hi_):
    """hard parts as objects"""
    O = []
    for nm, pt, col, P, F, side, tl in PT.body(q): o = mesh(nm, P, F, mat=pmat(col, tl)); o['k'] = {'': 'seat', 'open': 'open', 'inner': 'inner', 'asym': 'any'}[side]; o['pt'] = pt; o['col'] = col; o['tl'] = (tl[0] + tl[1]) if tl else ''; O.append(o)
    for nm, col, P, F, tl in PT.arms(q):
        for k, z in (('end', SW / 2 + .006), ('mid', -SW / 2)):
            if nm == k or nm == 'post' and k == 'mid': o = mesh(nm, P + [0, 0, z], F, mat=pmat(col, tl)); o['k'] = k; o['pt'] = -1 if nm == 'post' else 100; o['col'] = col; o['z'] = z; o['tl'] = (tl[0] + tl[1]) if tl else ''; O.append(o)
    return O
def twin(o, x, z): t = o.copy(); t.location = (x, -z, 0); bpy.context.collection.objects.link(t); return t
PITCH = 1.30 if K.get('s') else 1.16 if K.get('g') else 1.04
def rows(hi, ob): # the seats beside, in front and behind: they shade each other
    R = []; zs = [-SW * i for i in range(NS)]; XS = (-PITCH, 0) if MODE == 'look' else (-PITCH, 0, PITCH)
    for x in XS:
        for i, z in enumerate(zs):
            for o in hi + ob:
                k = o.get('k')
                if k in ('end', 'mid') or not (x or z): continue
                if k in ('open', 'inner'):  # each end has its free shoulder outside: the last one is a mirror image
                    if 0 < i < NS - 1: continue
                    if i == NS - 1: t = twin(o, x, z); t.scale = (1, -1, 1); R.append(t); continue
                R.append(twin(o, x, z))
        for o in ob:
            k = o.get('k')
            if k == 'end': (x and R.append(twin(o, x, 0))); t = twin(o, x, 0); t.scale = (1, -1, 1); t.location = (x, SW * (NS - 1), 0); R.append(t)
            if k == 'mid': [R.append(twin(o, x, -SW * i)) for i in range(NS - 1) if x or i]
    bs = principled('bs', 0x3a3632, .6)
    for x in XS: zc = -SW * (NS - 1) / 2; R += [box('b', (.4, .07, SW * NS * .9), (x - .02, .29, zc), bs), box('b', (.2, .24, SW * NS * .5), (x - .02, .16, zc), bs)]
    return R
def heal(M, BK, table):
    """the coat hook hides a spot of cloth on one side only, but both sides share the picture: that spot gets the light round it; and the picture runs on a little past the middle of the back"""
    M = M.copy(); x, y, w, h = CH['BO']
    if table: a, b = np.meshgrid(np.linspace(0, 1, w), np.linspace(1, 0, h)); P = BK.P(a, b); m = (a > .6) & (np.abs(P[..., 2] - .068) < .017) & (np.abs(P[..., 1] - .709) < .038); r, c = np.where(m); r0, r1, c0, c1 = r.min() + y, r.max() + y, c.min() + x, c.max() + x; t = np.linspace(0, 1, c1 - c0 + 1); M[r0:r1 + 1, c0:c1 + 1] = M[r0:r1 + 1, c0 - 2:c0 - 1] * (1 - t) + M[r0:r1 + 1, c1 + 2:c1 + 3] * t
    for k in ('BO', 'BN'): x, y, w, h = CH[k]; M[y:y + h, x + w - 2:x + w + 5] = M[y:y + h, x + w - 3:x + w - 2]; M[y:y + h, x - 4:x + 1] = M[y:y + h, x + 1:x + 2]
    return M
lin = lambda c: [((v / 255) / 12.92 if v / 255 <= .04045 else ((v / 255 + .055) / 1.055) ** 2.4) for v in ((c >> 16) & 255, (c >> 8) & 255, c & 255)]
def uvs(P, tl): a = {'xy': (0, 1), 'zy': (2, 1), 'xz': (2, 0)}[tl[1:]]; return P[:, a] / MT
if __name__ == '__main__' and MODE == 'look':
    clear(); fA = fabric.tile(K['fab']); fA.save(f'{TMP}/a.png'); fabric.tile(K['fab2']).save(f'{TMP}/b.png') if K.get('fab2') else 0; masks(1024).save(f'{TMP}/m.png')
    def cloth_mat():
        m = principled('fab', 0xffffff, .95); n = m.node_tree.nodes; l = m.node_tree.links; p = n['Principled BSDF']
        def tex(f, uv, sc=1, data=False):
            t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{TMP}/{f}.png'); t.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; u = n.new('ShaderNodeUVMap'); u.uv_map = uv; v = n.new('ShaderNodeVectorMath'); v.operation = 'SCALE'; v.inputs[3].default_value = sc; l.new(u.outputs[0], v.inputs[0]); l.new(v.outputs[0], t.inputs[0]); return t.outputs[0]
        def mx(a, b, f): q = n.new('ShaderNodeMix'); q.data_type = 'RGBA'; l.new(f, q.inputs[0]); l.new(a, q.inputs[6]); (l.new(b, q.inputs[7]) if not isinstance(b, int) else setattr(q.inputs[7], 'default_value', (*lin(b), 1))); return q.outputs[2]
        c = tex('a', 'T'); s = n.new('ShaderNodeSeparateColor'); l.new(tex('m', 'L', 1, True), s.inputs[0]); c = mx(c, tex('b', 'T', MT / fabric.METRES[K['fab2']]), s.outputs[0]) if K.get('fab2') else c; c = mx(c, K.get('c1', 0), s.outputs[1]); c = mx(c, K.get('c2', 0), s.outputs[2]); l.new(c, p.inputs['Base Color']); return m
    pm = {}
    def pmat(c, tl=None):
        k = (c, tl[0] if tl else None)
        if k not in pm: m_ = np.asarray(fabric.tile(K['fab2'] if tl and tl[0] == 'B' else K['fab'])).reshape(-1, 3).mean(0) if tl else 0; pm[k] = principled('p%x' % c, c if not tl else sum(int(((c >> s_) & 255) * m_[i_] / 255) << s_ for i_, s_ in enumerate((16, 8, 0))), .55)
        return pm[k]
    fm = cloth_mat(); hi = softObj('b', BK, hB, (SA, SB), 70, 120, toSeat, ('BO', 'BN'), fm) + softObj('c', CU, hC, (CA,), 60, 80, cuSeat, ('CO', 'CN'), fm) + [clothObj(principled('wh', HC.col2, .9))]; ob = scene(2, pmat, hi); [o.data.set_sharp_from_angle(angle=math.radians(50)) for o in ob]; rows(hi, ob); car(ZA)
    for i, (pos, look, fov) in enumerate((((1.45, 1.32, .95), (-.05, .62, -.22), 50), ((-1.0 - .9, 1.45, .80), (-.35, .72, -.25), 50), ((.75, .95, .62), (.02, .55, .08), 48), ((-PITCH + .18, 1.27, .16), (-.36, 1.13, 0), 22))): s = render_setup(500, 440, 8); s.cycles.max_bounces = 2; [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type == 'CAMERA']; camera(pos, look, fov); s.view_settings.exposure = .45; s.render.filepath = f'{TMP}/look{i}.png'; bpy.ops.render.render(write_still=True)
    ims = [Image.open(f'{TMP}/look{i}.png').convert('RGB') for i in range(4)]; c = Image.new('RGB', (500 * 4, 440)); [c.paste(m, (500 * i, 0)) for i, m in enumerate(ims)]; c.save(f'{OUT}/look_{KEY}.jpg', quality=88); log('looked'); sys.exit()
if __name__ == '__main__' and MODE != 'lib':
    clear(); os.makedirs(OUT, exist_ok=True)
    fab = principled('fab', 0x7d8796, .95); wh = principled('wh', HC.col2 if HC.col2 > 0x808080 else 0x808080, .95); pm = {}  # the cloth bounces a paler light than its colour, so one map serves every colour of it
    def pmat(c, tl=None): c = 0x9a8a74 if tl else c; pm[c] = pm.get(c) or principled('p%x' % c, c, .6); return pm[c]
    hi = softObj('b', BK, hB, (SA, SB), 110, 200, toSeat, ('BO', 'BN'), fab) + softObj('c', CU, hC, (CA,), 90, 130, cuSeat, ('CO', 'CN'), fab) + [clothObj(wh)]
    obs = {q: scene(q, pmat, hi) for q in (1, 0)}
    for q in (1, 0):
        for o in obs[q]:
            o.data.set_sharp_from_angle(angle=math.radians(62 if q else 40)); md = o.modifiers.new('w', 'WEIGHTED_NORMAL'); md.keep_sharp = True; md.mode = 'FACE_AREA'; md.weight = 90; me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me
        log('triangles', q, {n: sum(len(p.vertices) - 2 for o in obs[q] if o.name.split('.')[0] == n for p in o.data.polygons) for n in dict.fromkeys(o.name.split('.')[0] for o in obs[q])})
    rows(hi, obs[1])
    car(ZA); s = render_setup(64, 64, 96 if FAST else 320); s.cycles.use_denoising = False; s.render.bake.use_pass_color = False; s.render.bake.margin = 6; s.render.bake.margin_type = 'EXTEND'; s.cycles.use_adaptive_sampling = False
    ref = box('ref', (.1, .001, .1), (0, 1.25, ZA), wh)
    def bakeV(L):
        for o in L:
            a = o.data.color_attributes.new('Lv', 'FLOAT_COLOR', 'CORNER'); o.data.color_attributes.active_color = a
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]; s.cycles.samples = 320 if FAST else 700; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, target='VERTEX_COLORS')
    for o in obs[0]: o.hide_render = True
    bakeV([ref]); v = np.empty(len(ref.data.loops) * 4, 'f4'); ref.data.color_attributes['Lv'].data.foreach_get('color', v); REF = v.reshape(-1, 4)[:, :3].mean(1).max(); ref.hide_render = True; bakeV(obs[1]); log('light on the plastics, near; reference', REF)
    img = bpy.data.images.new('L', 1024, 1024, float_buffer=True, is_data=True); img.generated_color = (0, 0, 0, 1)
    for m in (fab, wh): n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = img; m.node_tree.nodes.active = n
    for o in hi: o.data.uv_layers.active = o.data.uv_layers['L']; o.data.uv_layers['L'].active_render = True
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in hi]; bpy.context.view_layer.objects.active = hi[0]; s.cycles.samples = 24 if FAST else 100; bk_ = lambda: bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, use_clear=True, margin=6, margin_type='EXTEND'); px = np.empty(1024 * 1024 * 4, 'f4'); get = lambda: (img.pixels.foreach_get(px), px.reshape(1024, 1024, 4)[::-1, :, :3].mean(-1) / REF)[1].copy()
    if MODE != 'geo': bk_()
    Lm = get(); log('light on the cloth')
    away = [o for o in bpy.data.objects if o.name.split('.')[0] in ('table', 'tab', 'tarm', 'cup', 'HC', 'lever') and o.name not in [q.name for q in obs[0]]]
    for o in away: o.hide_render = True
    hi[4].select_set(False); hi[2].select_set(False); hi[3].select_set(False); s.cycles.samples = 16 if FAST else 50; MODE != 'geo' and bk_(); bare = get(); log('the same without table and head cloth')
    for o in away: o.hide_render = False
    for o in obs[1]: o.hide_render = True
    for o in obs[0]: o.hide_render = False
    bakeV(obs[0]); log('light on the plastics, far')
    if MODE != 'geo': bare = denoise(bare); Lm = denoise(Lm)
    for k in ('BO', 'BN'):  # where the table hangs or the cloth lies the seat is only seen when they are moved: it gets the light of a bare seat there
        x, y, w, h = CH[k]; a, b = np.meshgrid(np.linspace(0, 1, w), np.linspace(1, 0, h)); P = BK.P(a, b); Y, Z = P[..., 1], P[..., 2]; edge = lambda d, f=.012: np.clip(d / f, 0, 1); q = (slice(y, y + h), slice(x, x + w))
        if HT: T_ = np.minimum(np.minimum(Y - TY0 + .012, TY1 - Y + .012), TW / 2 + .012 - Z); m = edge(T_, .02) * (a > .6) * .92; m = np.maximum(m, .45 * sst(1 + T_ / .05) * (a > .6)); Lm[q] = Lm[q] * (1 - m) + bare[q] * m
        C_ = HC.inside(a, Y, Z); mc = sst(C_ / .006 + 1) * (C_ > -.006); Lm[q] = Lm[q] * (1 - mc) + np.maximum(Lm[q], .62 * bare[q]) * mc
    if MODE == 'geo': Lm = np.load(f'{TMP}/L.npy')
    else: np.save(f'{TMP}/L.npy', Lm)
    for k in ('BO', 'BN'):  # where the cloth folds into itself at the top corner there is no light at all: it gets that of the cloth round it
        x, y, w, h = CH[k]; a, b = np.meshgrid(np.linspace(0, 1, w), np.linspace(1, 0, h)); q = (slice(y, y + h), slice(x, x + w)); m = (a < SA * .97) & (b > BK.B1 * .905); L_ = Lm[q]; L_[m] = np.maximum(L_[m], .88 * np.median(L_[m]))
    Lm = relief(np.maximum(0, Lm) ** .78); Lm = heal(Lm, BK, HT); Image.fromarray(np.clip(np.sqrt(np.clip(Lm / 1.5, 0, 1)) * 255 + .5, 0, 255).astype('uint8')).save(f'{OUT}/{KEY}.webp', quality=88, method=6)
    if K.get('mask'): masks(512).save(f'{OUT}/{KEY}m.webp', lossless=True, method=6)
    # ---------- the file ----------
    sets = {}
    def put(q, k, P, N, L, t, col, pt, kind, T):
        e = sets.setdefault((q, k), [[], [], [], [], [], [], [], [], 0]); n = len(P); [e[i].append(np.asarray(v, float).reshape(n, -1)) for i, v in enumerate((P, N, L, t, col, np.full(n, pt), np.full(n, kind)))]; e[7].append(np.asarray(T, int) + e[8]); e[8] += n
    enc = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055); ME = ('end', 'mid') if NS > 2 else ('end',)
    for q in (1, 0):
        for part, tr, pt, ks in ((BK, toSeat, 0, ('BO', 'BN')), (CU, cuSeat, 1, ('CO', 'CN'))):
            for k, S2 in (('end', ((1, ks[0]), (-1, ks[1]))), ('mid', ((1, ks[1]), (-1, ks[1])))):
                if k not in ME: continue
                for sg_, key in S2: P, N, L, t, cl, F = low(part, sg_, key, q, tr); put(q, k, P, N, L, t, cl, pt, 1, orient(P, N, F))
        for P, N, L, c, F in lowHead(q): [put(q, k, P, N, L, np.zeros((len(P), 2)), np.tile(enc(np.array(lin(c))), (len(P), 1)), 2, 0, orient(P, N, F)) for k in ME]
        for o in obs[q]:
            m = o.data; nl = len(m.loops); vi = np.empty(nl, int); m.loops.foreach_get('vertex_index', vi); P = verts(o)[vi]; nn = np.empty(nl * 3, 'f4'); m.corner_normals.foreach_get('vector', nn); N = S(nn.reshape(-1, 3).astype(float)); lv = np.empty(nl * 4, 'f4'); m.color_attributes['Lv'].data.foreach_get('color', lv); lv = lv.reshape(-1, 4)[:, :3].mean(1) / REF; tl = o['tl']; W_ = P.copy()
            if 'z' in o: P = P - [0, 0, o['z']]
            key = np.concatenate([np.round(P * 1e4), np.round(N * 24)], 1); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); c = (np.bincount(inv, lv) / np.bincount(inv)) ** .78; nm = o.name.split('.')[0]; c = np.maximum(c, .80) if nm in ('cup', 'patch') else np.where((N[first] @ np.array([cr, sr, 0])) > .8, .86, c) if nm == 'table' else np.maximum(c, .55) if nm == 'lens' else np.maximum(c, mix(.45, .85, np.clip(P[first, 1] / 1.1, 0, 1))) if nm in ('gshell', 'gtrim', 'gpock') else c; col = enc(np.clip(np.array(lin(o['col']))[None] * c[:, None], 0, 1)); T = []
            for p in m.polygons: l = [inv[i] for i in p.loop_indices]; T += [(l[0], l[i], l[i + 1]) for i in range(1, len(l) - 1)]
            uv = uvs(W_, tl)[first] if tl else np.zeros((len(first), 2)); uv = uv - np.floor(uv.min(0)) if tl else uv
            for k in ({'seat': ME, 'open': ('end',), 'inner': ('end',), 'any': ('any',), 'end': ('armE',), 'mid': ('armM',)}[o['k']]): put(q, k, P[first], N[first], np.full((len(first), 2), -2 if tl[:1] == 'B' else -1), uv, col, max(0, o['pt']) if o['pt'] < 100 else o['pt'], 1 if tl else 0, T)
        nr = np.array([-cr, -sr, 0])
        if HT:
            for cell, a in enumerate(((0, (TY0 + TY1) / 2, TW - .03, TY1 - TY0 - .03, .0222), (0, .165, PZ - .01, .222, .0125))): Q, u = quad(*a); P = toSeat(Q); put(q, 'any', P, np.tile(nr, (4, 1)), np.full((4, 2), -1), u, np.full((4, 3), .80), 3 if cell == 0 else 0, 2 + cell, orient(P, np.tile(nr, (4, 1)), [(0, 1, 2, 3)]))
    head = {'key': KEY, 'sets': [], 'gain': 1.5, 'mt': [MT, fabric.METRES[K['fab2']] if K.get('fab2') else 1], 'mask': int(bool(K.get('mask'))), 'c1': K.get('c1'), 'c2': K.get('c2'), 'lab': [K.get('lab', 'tblW'), K.get('net', 'net')]}
    if HT: head['hinge'], head['foot'], head['latch'] = PT.hinge().round(4).tolist(), PT.foot().round(4).tolist(), [*PT.boss().round(4).tolist(), rb]
    blob = b''
    for (q, k), e in sets.items():
        P, N, L, t, col, pt, kind = [np.concatenate(v) for v in e[:7]]; T = np.concatenate(e[7]); head['sets'].append([q, k, len(P), len(T), len(blob)])
        for a in (np.round(P * 1e4).astype('<i2'), np.where(L < 0, np.where(L < -1.5, 65534, 65535), np.round(np.clip(L, 0, 1) * 65000)).astype('<u2'), np.round(np.clip(t, -3.99, 3.99) * 8192).astype('<i2'), T.astype('<u2'), np.round(np.clip(N, -1, 1) * 127).astype('i1'), np.round(np.clip(col, 0, 1) * 255).astype('u1'), pt.astype('u1'), kind.astype('u1')): d = a.tobytes(); blob += d + b'\0' * (-len(d) % 4)
        log('near' if q else 'far', k, len(P), 'corners', len(T), 'triangles')
    j = json.dumps(head).encode(); j += b' ' * (-len(j) % 4); open(f'{OUT}/{KEY}.bin', 'wb').write(len(j).to_bytes(4, 'little') + j + blob); log('written', {f: os.path.getsize(f'{OUT}/{f}') for f in os.listdir(OUT) if f.startswith(KEY)})
