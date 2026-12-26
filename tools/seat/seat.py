# One kind of seat: soft parts, plastics, light, and the file the page reads.
#   python seat.py OUTDIR KEY          everything (a few minutes)
#   python seat.py OUTDIR KEY look     pictures of the finished model only
import sys, os, json, time, numpy as np, bpy, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from kit import *; import shape, fabric, cover
from shape import sst, mix
OUT = sys.argv[1]; KEY = sys.argv[2]; MODE = sys.argv[3] if len(sys.argv) > 3 else 'all'; FAST = MODE != 'all'; Tst = time.time()
def log(*a): print(f'[{time.time() - Tst:.0f}s]', *a, flush=True)
SEATS = {'N700S': dict(sw=.44, H=.80, rb=.20, fab='n7s', cream=0xe2dbcd, cream2=0xcfc7b8, cloth=0xf4f1ea, back=dict(ear=.075, waist=.08))}
K = SEATS[KEY]; cw = K['sw'] - .022; H = K['H']; BK = shape.Back(cw, H, **K['back']); CU = shape.Cushion(cw, .47, .155); rb = K['rb']
cr, sr = math.cos(rb), math.sin(rb)
def toSeat(P): x, y, z = P[..., 0], P[..., 1], P[..., 2]; return np.stack([-.25 + cr * x - sr * y, .47 + sr * x + cr * y, z], -1)   # back frame -> seat
c5, s5 = math.cos(.05), math.sin(.05)
def cuSeat(P): x, y, z = P[..., 0], P[..., 1], P[..., 2]; return np.stack([-.232 + c5 * x - s5 * y, .3265 + s5 * x + c5 * y, z], -1)
near = lambda a, s, w: np.exp(-((a - s) / w) ** 2)
# ---------- soft parts, fine ----------
def ring(part, a, b):
    """both halves joined into one ring: a runs over the +z side and back over the -z side"""
    A = np.concatenate([a, a[-2:0:-1]]); sg = np.concatenate([np.ones(len(a)), -np.ones(len(a) - 2)]); AA, BB = np.meshgrid(A, b, indexing='ij'); P = part.P(AA, BB); P[..., 2] *= sg[:, None]; return P, AA, BB, sg
def upsize(h, n, m, close=True):
    k = h.shape[0]; e = np.concatenate([h[-3:], h, h[:3]]) if close else h; s = n / k; im = Image.fromarray(e.astype('f4')); r = np.asarray(im.resize((m, round(e.shape[0] * s)), Image.BICUBIC)); o = round(3 * s) if close else 0; return r[o:o + n][:n]
def folds(part, seams, soft, seed):
    """broad folds first, on a coarse cloth, then the small ones along the seams"""
    na, nb = (40, 66); P, A, BB, sg = ring(part, np.linspace(0, 1, na), np.linspace(0, 1, nb)); N = outward(part, P); pin = np.zeros(A.shape)
    for s in seams: pin[np.abs(A - s) < .5 / (na - 1)] = 1
    pin[:, 0] = pin[:, -1] = 1; ea, eb = [v * uneven(A.shape, seed + 20 + i) for i, v in enumerate(soft(A, BB, sg, 0))]; h1 = ((cover.settle(P, N, pin, ea, eb, bend=.05, foam=.004, iters=500, seed=seed, mx=.007) - P) * N).sum(-1)
    na, nb = (76, 136); P, A, BB, sg = ring(part, np.linspace(0, 1, na), np.linspace(0, 1, nb)); N = outward(part, P); pin = np.zeros(A.shape)
    for s in seams: pin[np.abs(A - s) < .5 / (na - 1)] = 1
    pin[:, 0] = pin[:, -1] = 1; ea, eb = [v * uneven(A.shape, seed + 30 + i, 14) for i, v in enumerate(soft(A, BB, sg, 1))]; h2 = ((cover.settle(P, N, pin, ea, eb, bend=.07, foam=.004, iters=350, seed=seed + 1, mx=.003) - P) * N).sum(-1); return h1, h2
def uneven(shape, seed, r=9):  # nobody sews evenly
    q = cover.blur(np.random.default_rng(seed).normal(0, 1, shape), r, True); return np.clip(1 + 1.1 * q / q.std(), .05, 3)
def outward(part, P):
    N = cover.dirs(P, True); c = P.mean((0, 1)); return N if ((P - c) * N).sum() > 0 else -N
SA, SB = (BK.A[1] + BK.A[2]) / 2, (BK.A[3] + BK.A[4]) / 2; CA = (CU.A[1] + CU.A[2]) / 2
def softB(A, b, sg, fine):
    V = b / BK.B1; fr = A < SA; sm = near(A, SA, .06) + .8 * near(A, SB, .05)
    if fine: return .004 + .012 * sm, .006 + .050 * sm * (V < 1)
    return .010 + .03 * near(V, .70, .10) * fr, .010 + .026 * near(V, .24, .22) * fr + .02 * near(V, .72, .1) * (A > .2) * fr + .008 * (~fr)
def softC(A, b, sg, fine):
    t = b / CU.B1; sm = near(A, CA, .07)
    if fine: return .004 + .012 * sm, .006 + .055 * sm
    return .005 + .022 * near(t, .12, .22) * (A < .5) + .012 * near(A, CA - .1, .12), .004 + .030 * near(t, .95, .2) * (A < .5) + .016 * near(t, .12, .16)
def stitch(a, s, w): return np.exp(-(np.abs(a - s) / w) ** 2)
hB = folds(BK, (SA, SB), softB, 3); hC = folds(CU, (CA,), softC, 11); hB, hC = [(cover.blur(a, 1, True) * k, b * 1.4) for (a, b), k in ((hB, 1.45), (hC, 1.6))]; log('folds', [round(float(h.max() * 1000), 1) for h in (*hB, *hC)], 'mm')
def soft(part, hs, seams, na, nb, tr, b=None):
    b1 = part.B1; b = b if b is not None else np.concatenate([np.linspace(0, b1, nb), np.linspace(b1, 1, nb // 5)[1:]]); P, A, BB, sg = ring(part, np.linspace(0, 1, na), b); N = outward(part, P); n, m = P.shape[:2]
    j = np.clip(b * (hs[0].shape[1] - 1), 0, hs[0].shape[1] - 1); h = 0
    for q in hs: r = upsize(q, n, 400); jj = b * 399; j0 = np.floor(jj).astype(int).clip(0, 398); h = h + r[:, j0] * (1 - (jj - j0)) + r[:, j0 + 1] * (jj - j0)
    w = part.size[0]
    for s in seams: h = h - .0035 * stitch(A, s, .0032 / w) + .0012 * (stitch(A, s - .008 / w, .004 / w) + stitch(A, s + .008 / w, .004 / w))  # the seam sinks in, the cloth stands up beside it
    if part is BK:  # smoother under the white cloth; a line sewn across the small of the back, one along each side of the rear
        V = BB / b1; h = h * (1 - .92 * sst((V - .60) / .08) * sst((.155 - np.abs(P[..., 2])) / .02) * (A < .5) - .92 * (BB > b1 * .93) * (A >= .5) * sst((.155 - np.abs(P[..., 2])) / .02)); h = h - .0022 * stitch(V, .36, .004) * (A < .19) - .0014 * stitch(A, .73, .0032 / w) * (V > .3) * (V < .97)
    else: h = h - .0022 * stitch(np.hypot((P[..., 0] - .02) / .47, P[..., 2] / part.w / .86), 1, .012) * (A < part.A[1]) * (P[..., 0] > .18)
    return P + N * h[..., None], A, BB, sg
def relief(Lm):
    """the folds, seams and stitches once more, straight from the surface: light from above and in front, and a shade where the cloth dips in"""
    for part, hs, se, tr, ks in ((BK, hB, (SA, SB), toSeat, ('BO', 'BN')), (CU, hC, (CA,), cuSeat, ('CO', 'CN'))):
        x, y, w, h = CH[ks[0]]; P, A, BB, sg = soft(part, hs, se, w, h, tr, np.linspace(0, 1, h)); P0 = part.P(A, BB); P0[..., 2] *= sg[:, None]; o = tr(np.zeros(3)); turn = lambda N: tr(N) - o; N0 = outward(part, P0); H_ = ((P - P0) * N0).sum(-1); N = cover.dirs(P, True); N = N if (N * N0).sum() > 0 else -N
        D = ((turn(N) - turn(N0)) @ np.array([.42, .90, 0])); dip = np.minimum(0, H_ - cover.blur(H_, 14, True)) / .0016; f = np.clip(1 + K.get('relief', 1.25) * D + .16 * np.maximum(dip, -2), .45, 1.6)
        for k, i in ((ks[0], np.arange(w)), (ks[1], np.concatenate([[0], np.arange(P.shape[0] - 1, w - 2, -1)]))): x, y, w, h = CH[k]; Lm[y:y + h, x:x + w] *= f[i].T[::-1]
    x, y, w, h = CH['HC']; Q, N0, a, b = HC.smooth(w, h, 14); H_ = upsize(hcH, w, h, close=False); N0 = cover.dirs(Q, False); N = cover.dirs(Q + N0 * H_[..., None], False); s_ = 1 if N0[w // 2, h // 4, 0] > 0 else -1; o = toSeat(np.zeros(3)); D = s_ * ((toSeat(N) - toSeat(N0)) @ np.array([.42, .90, .25])); hem = .10 * (near(np.minimum(b, 1), .022, .004) + near(np.abs(a), .957, .006)); Lm[y:y + h, x:x + w] *= np.clip(1 + 1.7 * D - hem, .5, 1.5).T[::-1]; return Lm
def atlas(k, a, b):  # where a chart lies on the map
    x, y, w, h = CH[k]; return np.stack([(x + a * w) / 1024, 1 - (y + (1 - b) * h) / 1024], -1)
CH = {'BO': (4, 4, 500, 574), 'BN': (516, 4, 500, 574), 'CO': (4, 588, 386, 430), 'CN': (400, 588, 386, 430), 'HC': (796, 588, 222, 430)}
MT = fabric.METRES[K['fab']]
def softObj(name, part, hs, seams, na, nb, tr, keys, mat):
    P, A, BB, sg = soft(part, hs, seams, na, nb, tr); n, m = P.shape[:2]; t = np.stack(part.tile(A, BB), -1); t[..., 0] *= sg[:, None]
    P = tr(P); obs = []
    for s, k in ((1, keys[0]), (-1, keys[1])):  # two objects, one for each half, so each has its own piece of the map
        i = np.arange(na) if s > 0 else np.concatenate([[0], np.arange(n - 1, na - 2, -1)]); a = A[i]; bb = BB[i]; F = grid(len(i), m, flip=(s > 0) != (part is CU)); obs.append(mesh(f'{name}{k}', P[i].reshape(-1, 3), F, uv=atlas(k, a, bb).reshape(-1, 2), uv2=(t[i] / MT).reshape(-1, 2), mat=mat))
    return obs
# the white cloth over the head: from the front over the top to the rear
class HeadCloth:
    v0, v1, w0, w1 = .655, .945, .149, .138
    def __init__(s, off=.0035): s.off = off
    def P(s, a, b):  # a -1..1 across, b 0 front hem .. 1 rear hem
        B1 = BK.B1; sf, st, sr_ = .62, .24, .14; f = np.clip(b / sf, 0, 1); t = np.clip((b - sf) / st, 0, 1); r = np.clip((b - sf - st) / sr_, 0, 1); hw = mix(s.w1, s.w0, sst(f)); z = a * hw; sg = np.sign(z) + (z == 0)
        v = np.where(b < sf, mix(s.v0, 1, f), 1); w = BK.hw(np.full_like(b, 1.)); ue = 1 - BK.rc / w; u = np.clip(np.abs(z) / w / ue, 0, 1); af = u * BK.A[1]; ar = 1 - u * (1 - BK.A[4])
        q = np.where(t < .5, 2 * t, 2 - 2 * t); bb = np.where(b < sf, v * B1, np.where(b < sf + st, B1 + (1 - B1) * q, mix(1, s.v1, r) * B1)); P = BK.P(np.where(b < sf + st / 2, af, ar), bb); P[..., 2] *= sg; return P
    def smooth(s, na, nb, k=3):
        a, b = np.meshgrid(np.linspace(-1, 1, na), np.linspace(0, 1, nb), indexing='ij'); P = s.P(a, b); Q = P.copy()
        for _ in range(k): Q[:, 1:-1] = (Q[:, :-2] + 2 * Q[:, 1:-1] + Q[:, 2:]) / 4
        N = cover.dirs(Q, False); N = N if N[na // 2, 3, 0] > 0 else -N; return Q + N * (s.off + .0025 * near(b, .66, .07))[..., None], N, a, b
HC = HeadCloth(); P, N, a, b = HC.smooth(26, 50); pin = np.zeros(a.shape); pin[:, -1] = 1; pin[:, 31:36] = .6
hem = 1 - sst(b / .5); un = lambda k: np.clip(1 + .9 * (lambda q: q / q.std())(cover.blur(np.random.default_rng(k).normal(0, 1, a.shape), 6, False)), .1, 3); X = cover.settle(P, N, pin, (.008 + .040 * hem) * un(1), (.004 + .012 * near(b, .50, .12)) * un(2), close=False, bend=.05, foam=.001, iters=900, seed=5, mx=.010, keep=.01, grav=1e-5, amp=.002)
X = X + N * (.0035 * hem ** 5 * (.4 + .6 * np.abs(a) ** 2))[..., None]; hcH = cover.blur(((X - P) * N).sum(-1), 1, False) * 1.8; log('cloth', round(float(hcH.max() * 1000), 1), 'mm')
def clothObj(mat):
    hs = upsize(hcH, 88, 168, close=False); Q, N, a, b = HC.smooth(88, 168, 6); Q = Q + N * hs[..., None]; hemm = .0009 * ((b < .04) | (np.abs(a) > .955)); Q = Q + N * hemm[..., None]; Q = Q - N * .0035 * ((b < .001) | (b > .999) | (np.abs(a) > .999))[..., None]
    n, m = a.shape; return mesh('HC', toSeat(Q).reshape(-1, 3), grid(n, m, flip=True), uv=atlas('HC', (a + 1) / 2, b).reshape(-1, 2), mat=mat)
# ---------- plastics: (name, moving part, colour, points, faces); bev: how finely the edges are rounded ----------
def onRear(P):  # a flat piece drawn in (z, y) with its thickness along x, laid on the rear of the back: x is measured outward from the rear
    v = np.clip(P[..., 1] / H, 0, 1); return np.stack([BK.rear(np.zeros_like(v) + .3, v) - P[..., 2], P[..., 1], P[..., 0]], -1)
def rrect(w, h, r, cy=0, n=4): return [(sx * (w / 2 - r) + r * math.cos(t), cy + sy * (h / 2 - r) + r * math.sin(t)) for sx, sy, t0 in ((1, 1, 0), (-1, 1, math.pi / 2), (-1, -1, math.pi), (1, -1, 1.5 * math.pi)) for t in [t0 + k / n * math.pi / 2 for k in range(n + 1)]]
TY0, TY1, TW, PZ = .335, .645, .346, .30      # table on the back: lower and upper edge, width; pocket width
def tube(path, r, seg=8, cap=True):
    p = np.array(path, float); n = len(p); T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); up = np.array([0, 0, 1.]) if abs(T[0][2]) < .8 else np.array([1., 0, 0]); r = np.broadcast_to(np.array(r, float), (n,)); V = []
    for i in range(n): u = np.cross(up, T[i]); u /= np.linalg.norm(u); w = np.cross(T[i], u); V += [p[i] + r[i] * (math.cos(t) * u + math.sin(t) * w) for t in np.arange(seg) / seg * 2 * math.pi]
    F = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(n - 1) for j in range(seg)]
    if cap: F += [tuple(range(seg))[::-1], tuple(range((n - 1) * seg, n * seg))]
    return np.array(V), F
def sph(r, c, a=12, b=8, sy=1):
    V = [[math.cos(-math.pi / 2 + k / b * math.pi) * math.cos(j / a * 2 * math.pi) * r + c[0], math.sin(-math.pi / 2 + k / b * math.pi) * r * sy + c[1], math.cos(-math.pi / 2 + k / b * math.pi) * math.sin(j / a * 2 * math.pi) * r + c[2]] for k in range(b + 1) for j in range(a)]; return np.array(V), [(k * a + j, (k + 1) * a + j, (k + 1) * a + (j + 1) % a, k * a + (j + 1) % a) for k in range(b) for j in range(a)]
def plastics(q):  # q 2 for the pictures and the light, 1 near, 0 far
    L = []; C, C2 = K['cream'], K['cream2']; sg = [0, 0, 3][q]; bv = lambda b: b if q else 1e-4; n = [1, 2, 5][q]
    def add(nm, pt, col, PF, tr=toSeat, side=0): L.append((nm, pt, col, tr(np.asarray(PF[0], float)) if tr else np.asarray(PF[0], float), PF[1], side))
    def flat(pts, d, b, off, s=sg, back=False):
        if q == 0 or b < .001: P, F = slab(pts, d, back)
        else: P, F = outline('o', pts, d, bv(b), s); F = [f for f in F if not all(P[i][2] < -d / 2 + 1e-4 for i in f)] if q < 2 and not back else F
        return onRear(P + [0, 0, off]), F
    # table, with the plate its print sits on, and the two long arms it hangs on
    add('table', 3, C, flat(rrect(TW, TY1 - TY0, .018, (TY0 + TY1) / 2, n), .017, .005, .0125, back=True))   # its other side is the one you put your cup on
    if q: add('cup', 3, C2, (lambda PF: (PF[0], [tuple(reversed(PF[1][0]))]))(flat([(TW * .30 + .037 * math.cos(t * math.pi / 8), TY1 - .075 + .037 * math.sin(t * math.pi / 8)) for t in range(16)], .0004, 0, .0037, 0))) ; add('cup', 3, C, (lambda PF: (PF[0], [tuple(reversed(PF[1][0]))]))(flat([(TW * .30 + .033 * math.cos(t * math.pi / 8), TY1 - .075 + .033 * math.sin(t * math.pi / 8)) for t in range(16)], .0004, 0, .0034, 0)))
    if q: add('tab', 3, C2, flat(rrect(.05, .02, .005, TY1 + .004, 1), .008, .0005, .012, 0))
    hx = lambda y: BK.rear(.3, y / H) - .012
    for s in (-1, 1): add('arm', 5, C2, flat([(s * (TW / 2 + .006) + dx, y) for dx, y in ([(-.011, TY0 + .02), (-.0085, -.02), (-.012, -.10), (.012, -.10), (.0095, -.02), (.011, TY0 + .02), (.006, TY0 + .034), (-.006, TY0 + .034)] if q else [(-.010, TY0 + .03), (-.010, -.10), (.011, -.10), (.010, TY0 + .03)])], .013, .004, .010))
    # latch in its hollow
    ly = .705; fr = [(-.048, ly - .032), (.048, ly - .032), (.043, ly + .014), (.026, ly + .033), (-.026, ly + .033), (-.043, ly + .014)] if q < 2 else [(-.048, ly - .032), (.048, ly - .032), (.043, ly + .010), (.036, ly + .026), (.022, ly + .033), (-.022, ly + .033), (-.036, ly + .026), (-.043, ly + .010)]; add('latch', 0, C, flat(fr, .011, .004, .003)); add('well', 0, 0xb3ab9c, flat([(x * .82, ly + (y - ly) * .78) for x, y in fr], .003, .0005, .0085, 0))
    if q: P, F = tube([[-.030, ly + .004, 0], [-.026, ly + .004, 0], [.026, ly + .004, 0], [.030, ly + .004, 0]], [.004, .0095, .0095, .004], 5 + 3 * (q > 1)); add('knob', 0, C, (onRear(P + [0, 0, .014]), F))
    add('lever', 0, C, flat([(-.006, ly + .008), (-.0075, ly - .055), (0, ly - .064), (.0075, ly - .055), (.006, ly + .008)], .009, .003, .020))
    add('hook', 0, C, flat(rrect(.015, .05, .007, ly + .004, max(1, n - 1)), .013, .005, .006), side='asym')
    # pocket: bars at the sides and along the lower edge, the net itself is a print
    for s in (-1, 1): add('bar', 0, C2, flat([(s * PZ / 2 - .006, .045), (s * PZ / 2 + .006, .045), (s * PZ / 2 + .006, .275), (s * PZ / 2 - .006, .275)], .016, .005, .007))
    add('barl', 0, C2, flat([(-PZ / 2, .042), (PZ / 2, .042), (PZ / 2, .054), (-PZ / 2, .054)], .014, .005, .006))
    # the shell under the back
    pf = spline([(-.077, .032, 1), (-.088, .010), (-.086, -.05), (-.066, -.105), (.0, -.128, 1), (.05, -.128, 1), (.05, -.10, 1), (-.02, -.085), (-.062, -.02), (-.070, .032, 1)], [1, 1, 4][q]); P, F = outline('s', pf, cw * .97, bv(.006), sg) if q else slab(pf, cw * .97); add('shell', 0, C, (P, F))
    # grab ball on the free shoulder
    zt = cw / 2 * .80; P, F = tube([[-.018, H - .006, zt], [-.018, H + .010, zt]], [.018, .013], 6 + 4 * (q > 1), False); add('neck', 0, C, (P, F), side='open') if q else None; add('ball', 0, C, sph(.0265, (-.018, H + .026, zt), *[(7, 4), (10, 6), (20, 12)][q]), side='open')
    return L
def armrests(q):
    """end: one sweep from the tip over the post at the rear down along the cushion; mid: from its joint between two backs"""
    L = []; C = K['cream']; s = [1, 2, 5][q]; sg = [0, 0, 3][q]; b = .010 if q else 1e-4
    top = [(-.262, .668, 1), (-.10, .681), (.08, .686), (.165, .681), (.205, .664), (.214, .642)]; tip = [(.206, .612), (.176, .604), (.13, .610)]
    end = spline(top + tip + [(.05, .632), (-.09, .636), (-.165, .615), (-.196, .55), (-.186, .47), (-.13, .405), (-.02, .372), (.07, .345), (.16, .292), (.196, .262), (.18, .245), (.06, .262), (-.10, .292), (-.215, .335), (-.247, .45), (-.262, .58)], s)
    mid = spline(top + tip + [(.05, .636), (-.08, .640), (-.17, .628), (-.21, .600), (-.262, .604)], s)
    for nm, o, w in (('end', end, .046), ('mid', mid, .044)):
        P, F = outline(nm, o, w, b, sg) if q else slab(o, w); t = P[:, 0]; k = .80 + .20 * sst((t + .02) / .14); k = np.where(P[:, 1] < .56, .72, k); P[:, 2] *= k; L.append((nm, C, P, F))
        if q: # the cap that slides back over the button, the socket under the tip
            PF = outline('c', spline([(.125, .688, 1), (.168, .685), (.208, .667), (.2175, .642), (.212, .628, 1), (.196, .640), (.13, .650, 1)], 1 + 3 * (q > 1)), w + .003, .007, sg); L.append((nm, 0xece6da, *PF))
            P2, F2 = slab(rrect(.017, .028, .004, 0, 1), .005, False); P2 = np.stack([.2065 + P2[:, 2] - .20 * P2[:, 1] * 0, .6185 + P2[:, 0], P2[:, 1]], -1); L.append((nm, 0xbdb6a8, P2, F2)); P2, F2 = slab([(-.003, -.003), (.003, -.003), (.003, .003), (-.003, .003)], .0062, False); P2 = np.stack([.2065 + P2[:, 2], .6205 + P2[:, 0], P2[:, 1] - .006], -1); L.append((nm, 0x2a2c2f, P2, F2))
    P, F = tube([[-.255, .640, 0], [-.252, .56, 0], [-.244, .47, 0]], [.017, .019, .021], 5 + 4 * (q > 1)); L.append(('post', K['cream2'], P, F))
    return L
# ---------- coarse, for the page ----------
lerp = lambda a, k: a[0] + (a[1] - a[0]) * k
def low(part, s, key, q, tr):
    """one half (s +1 / -1) of a soft part: points, normals, map, cloth, faces"""
    A, B1 = part.A, part.B1; cap = lambda k: B1 + (1 - B1) * k
    if part is BK: a = [[0, .79 * A[1], A[1], A[2], A[3], 1], [0, .32 * A[1], .58 * A[1], .78 * A[1], .90 * A[1], A[1], SA, A[2], A[3], SB, A[4], 1 - .78 * (1 - A[4]), 1]][q]; b = [[0, .34, .57, .74, B1, cap(.5), 1], [0, .2, .42, .56, .63, .70, .78, B1, cap(.24), cap(.5), 1]][q]
    else: a = [[0, A[1], A[2], A[3]], [0, .5 * A[1], .85 * A[1], A[1], CA, A[2], A[3], A[4], 1]][q]; b = [[0, B1, cap(.25), cap(.45), 1], [0, .15, .4, B1, cap(.13), cap(.27), cap(.45), 1]][q]
    AA, BB = np.meshgrid(a, b, indexing='ij'); f = lambda a, b: part.P(np.clip(a, 0, 1), np.clip(b, 0, 1)); e = 2e-3; da = f(AA + e, BB) - f(AA - e, BB); db = f(AA, BB + e) - f(AA, BB - e)
    edge = (AA < e) | (AA > 1 - e); da[edge, 0] = 0 if part is BK else da[edge, 0]; N = np.cross(db, da) if part is BK else np.cross(db, da)
    if part is not BK: da0 = np.where(edge[..., None], np.stack([0 * AA, 0 * AA, np.where(AA < .5, 1, -1)], -1), da); N = np.cross(db, da0)
    P = f(AA, BB); end = BB > 1 - 1e-6; N[end] = (0, 1, 0) if part is BK else (1, .15, 0)
    if part is BK: N[edge & ~end, 2] = 0
    N /= np.maximum(1e-12, np.linalg.norm(N, axis=-1, keepdims=True)); c = P.mean((0, 1)); c[2] = 0
    if ((P - c) * N).sum() < 0: N = np.where(end[..., None], N, -N)
    if part is BK: P = P - N * ((.006 if q else .009) * sst((.156 - P[..., 2]) / .012) * np.where(AA < .5, sst((BB - .60) / .04), sst((BB - B1 * .955) / .01)))[..., None]   # out of the way under the white cloth
    t = np.stack(part.tile(AA, BB), -1) / MT; P[..., 2] *= s; N[..., 2] *= s; t[..., 0] *= s; o = tr(np.zeros(3)); F = grid(len(a), len(b)); return tr(P).reshape(-1, 3), (tr(N) - o).reshape(-1, 3), atlas(key, AA, BB).reshape(-1, 2), t.reshape(-1, 2), F
def lowCloth(q):
    na, nb = [(4, 6), (7, 12)][q]; a, b = np.meshgrid(np.linspace(-1, 1, 88), np.linspace(0, 1, 168), indexing='ij'); Q, N, _, _ = HC.smooth(88, 168, 6); Q = Q + N * upsize(cover.blur(hcH, 3, False), 88, 168, close=False)[..., None] + N * (.0015 + .002 * near(b, .74, .12))[..., None]; i = np.linspace(0, 87, na).round().astype(int); bs = [0, .32, .62, .74, .86, 1] if q == 0 else [0, .12, .25, .38, .50, .62, .68, .74, .80, .86, .93, 1]; j = (np.array(bs) * 167).round().astype(int)
    P = Q[i][:, j]; Nn = cover.dirs(Q, False); Nn = Nn if Nn[44, 5, 0] > 0 else -Nn; Nn = Nn[i][:, j]; a, b = a[i][:, j], b[i][:, j]; o = toSeat(np.zeros(3)); P = np.pad(P, ((1, 1), (1, 0), (0, 0)), 'edge'); Nn = np.pad(Nn, ((1, 1), (1, 0), (0, 0)), 'edge'); a = np.pad(a, ((1, 1), (1, 0)), 'edge'); b = np.pad(b, ((1, 1), (1, 0)), 'edge'); P[0] -= Nn[0] * .010; P[-1] -= Nn[-1] * .010; P[:, 0] -= Nn[:, 0] * .010; Nn[0] = (.1, 0, -1); Nn[-1] = (.1, 0, 1); Nn[1:-1, 0] = (.1, -1, 0)   # hem turned in to the seat
    return toSeat(P).reshape(-1, 3), (toSeat(Nn) - o).reshape(-1, 3), atlas('HC', (a + 1) / 2, b).reshape(-1, 2), a.reshape(-1, 1).repeat(2, 1) * 0, grid(P.shape[0], P.shape[1], flip=True)
def orient(P, N, F):  # triangles that face the way their normals do
    T = []
    for f in F:
        for k in range(1, len(f) - 1):
            t = (f[0], f[k], f[k + 1]); p = P[list(t)]; n = np.cross(p[1] - p[0], p[2] - p[0]); l = np.linalg.norm(n)
            if l < 1e-10: continue
            T.append(t if n @ N[list(t)].sum(0) > 0 else (t[0], t[2], t[1]))
    return np.array(T, int)
def quad(cx, cy, w, h, off, tilt=0):  # a print on the rear: u to the right as seen from behind
    P = np.array([[cx + sx * w / 2, cy + sy * h / 2, off] for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); return onRear(P), np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float)
if __name__ == '__main__' and MODE != 'lib':
    if MODE == "none": sys.exit()
    clear(); os.makedirs(OUT, exist_ok=True); im = fabric.tile(K['fab']); im.save(f'{OUT}/{K["fab"]}.webp', quality=84, method=6); im.save('/tmp/_tile.png'); lin = lambda c: [((v / 255) / 12.92 if v / 255 <= .04045 else ((v / 255 + .055) / 1.055) ** 2.4) for v in ((c >> 16) & 255, (c >> 8) & 255, c & 255)]
    fab = principled('fab', 0x7d8796, .95); wh = principled('wh', K['cloth'], .95); pm = {}  # the cloth bounces a paler light than its colour, so one map serves every colour of it
    def pmat(c): pm[c] = pm.get(c) or principled('p%x' % c, c, .6); return pm[c]
    hi = softObj('b', BK, hB, (SA, SB), 110, 200, toSeat, ('BO', 'BN'), fab) + softObj('c', CU, hC, (CA,), 90, 130, cuSeat, ('CO', 'CN'), fab) + [clothObj(wh)]
    pl = {1: plastics(1), 0: plastics(0)}; ar = {1: armrests(1), 0: armrests(0)}; obs = {0: [], 1: []}
    for q in (1, 0):
        for nm, pt, col, P, F, side in pl[q]: o = mesh(nm, P, F, mat=pmat(col)); o['k'] = ('open' if side == 'open' else 'any' if side == 'asym' else 'seat'); o['pt'] = pt; o['col'] = col; obs[q].append(o)
        for nm, col, P, F in ar[q]:
            for k, z in (('end', .22 + .006), ('mid', -.22)):
                if nm == k or nm == 'post' and k == 'mid': o = mesh(nm, P + [0, 0, z], F, mat=pmat(col)); o['k'] = k; o['pt'] = -1 if nm == 'post' else 100; o['col'] = col; o['z'] = z; obs[q].append(o)
        for o in obs[q]:
            o.data.set_sharp_from_angle(angle=math.radians(62 if q else 40)); md = o.modifiers.new('w', 'WEIGHTED_NORMAL'); md.keep_sharp = True; md.mode = 'FACE_AREA'; md.weight = 90; me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me
        if q == 1 or FAST: log('triangles', q, {n: sum(len(p.vertices) - 2 for o in obs[q] if o.name.split('.')[0] == n for p in o.data.polygons) for n in dict.fromkeys(o.name.split('.')[0] for o in obs[q])})
    def twin(o, x, z): t = o.copy(); t.location = (x, -z, 0); bpy.context.collection.objects.link(t); return t
    tw = [twin(o, x, z) for o in hi + obs[1] for x in (-1.04, 0, 1.04) for z in (0, -.44, -.88) if (x or z) and not (o.get('k') == 'open' and z == -.44) and not (o.get('k') in ('end', 'mid') and z)]
    [twin(o, x, (-1.32 if o['k'] == 'end' else -.44)) for o in obs[1] if o['k'] in ('end', 'mid') for x in (-1.04, 0, 1.04)]
    bs = principled('bs', 0x3a3632, .6); [(box('b', (.4, .07, 1.2), (x - .02, .29, -.44), bs), box('b', (.2, .24, .7), (x - .02, .16, -.44), bs)) for x in (-1.04, 0, 1.04)]
    car(.52); s = render_setup(64, 64, 64 if FAST else 320); s.cycles.use_denoising = False; s.render.bake.use_pass_color = False; s.render.bake.margin = 6; s.render.bake.margin_type = 'EXTEND'; s.cycles.use_adaptive_sampling = False
    ref = box('ref', (.1, .001, .1), (0, 1.25, .52), wh)
    def bakeV(L):
        for o in L:
            a = o.data.color_attributes.new('Lv', 'FLOAT_COLOR', 'CORNER'); o.data.color_attributes.active_color = a
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]; s.cycles.samples = 200 if FAST else 900; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, target='VERTEX_COLORS')
    for o in obs[0]: o.hide_render = True
    bakeV([ref]); v = np.empty(len(ref.data.loops) * 4, 'f4'); ref.data.color_attributes['Lv'].data.foreach_get('color', v); REF = v.reshape(-1, 4)[:, :3].mean(1).max(); ref.hide_render = True; bakeV(obs[1]); log('light on the plastics, near; reference', REF)
    img = bpy.data.images.new('L', 1024, 1024, float_buffer=True, is_data=True); img.generated_color = (0, 0, 0, 1)
    for m in (fab, wh): n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = img; m.node_tree.nodes.active = n
    for o in hi: o.data.uv_layers.active = o.data.uv_layers['L']; o.data.uv_layers['L'].active_render = True
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in hi]; bpy.context.view_layer.objects.active = hi[0]; s.cycles.samples = 40 if FAST else 128; bk_ = lambda: bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, use_clear=True, margin=6, margin_type='EXTEND'); px = np.empty(1024 * 1024 * 4, 'f4'); get = lambda: (img.pixels.foreach_get(px), px.reshape(1024, 1024, 4)[::-1, :, :3].mean(-1) / REF)[1].copy()
    if MODE != 'geo': bk_()
    Lm = get(); log('light on the cloth')
    away = [o for o in bpy.data.objects if o.name.split('.')[0] in ('table', 'tab', 'arm', 'cup', 'HC', 'lever') and o.name not in [q.name for q in obs[0]]]
    for o in away: o.hide_render = True
    hi[4].select_set(False); hi[2].select_set(False); hi[3].select_set(False); s.cycles.samples = 24 if FAST else 64; MODE != 'geo' and bk_(); bare = get(); log('the same without table and head cloth')
    for o in away: o.hide_render = False
    for o in obs[1]: o.hide_render = True
    for o in obs[0]: o.hide_render = False
    bakeV(obs[0]); log('light on the plastics, far')
    if MODE != 'geo': bare = denoise(bare); Lm = denoise(Lm)
    for k in ('BO', 'BN'):  # where the table hangs or the cloth lies the seat is only seen when they are moved: it gets the light of a bare seat there
        x, y, w, h = CH[k]; a, b = np.meshgrid(np.linspace(0, 1, w), np.linspace(1, 0, h)); P = BK.P(a, b); Y, Z = P[..., 1], P[..., 2]; edge = lambda d, f=.012: np.clip(d / f, 0, 1); T_ = np.minimum(np.minimum(Y - TY0 + .012, TY1 - Y + .012), TW / 2 + .012 - Z); m = edge(T_, .02) * (a > .6) * .92; m = np.maximum(m, .45 * sst(1 + T_ / .05) * (a > .6))
        C_ = np.minimum(.152 - Z, np.where(a < .5, Y - .515, Y - .748)); mc = sst(C_ / .006 + 1) * (C_ > -.006); q = (slice(y, y + h), slice(x, x + w)); Lm[q] = Lm[q] * (1 - m) + bare[q] * m; Lm[q] = Lm[q] * (1 - mc) + np.maximum(Lm[q], .62 * bare[q]) * mc
    if MODE == 'geo': Lm = np.load(f'/tmp/_{KEY}.npy')   # only the shapes changed: the light worked out before is used again
    else: np.save(f'/tmp/_{KEY}.npy', Lm)
    Lm = relief(np.maximum(0, Lm) ** .78); Image.fromarray(np.clip(np.sqrt(np.clip(Lm / 1.5, 0, 1)) * 255 + .5, 0, 255).astype('uint8')).save(f'{OUT}/{KEY}.webp', quality=90, method=6)
    # ---------- the file ----------
    sets = {}
    def put(q, k, P, N, L, t, col, pt, kind, T):
        e = sets.setdefault((q, k), [[], [], [], [], [], [], [], [], 0]); n = len(P); [e[i].append(np.asarray(v, float).reshape(n, -1)) for i, v in enumerate((P, N, L, t, col, np.full(n, pt), np.full(n, kind)))]; e[7].append(np.asarray(T, int) + e[8]); e[8] += n
    enc = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
    for q in (1, 0):
        for part, tr, pt, ks in ((BK, toSeat, 0, ('BO', 'BN')), (CU, cuSeat, 1, ('CO', 'CN'))):
            for k, S2 in (('end', ((1, ks[0]), (-1, ks[1]))), ('mid', ((1, ks[1]), (-1, ks[1])))):
                for sg_, key in S2: P, N, L, t, F = low(part, sg_, key, q, tr); put(q, k, P, N, L, t, np.ones((len(P), 3)), pt, 1, orient(P, N, F))
        P, N, L, t, F = lowCloth(q); [put(q, k, P, N, L, t, np.tile(enc(np.array(lin(K['cloth']))), (len(P), 1)), 2, 0, orient(P, N, F)) for k in ('end', 'mid')]
        for o in obs[q]:
            m = o.data; nl = len(m.loops); vi = np.empty(nl, int); m.loops.foreach_get('vertex_index', vi); P = verts(o)[vi]; nn = np.empty(nl * 3, 'f4'); m.corner_normals.foreach_get('vector', nn); N = S(nn.reshape(-1, 3).astype(float)); lv = np.empty(nl * 4, 'f4'); m.color_attributes['Lv'].data.foreach_get('color', lv); lv = lv.reshape(-1, 4)[:, :3].mean(1) / REF
            if 'z' in o: P = P - [0, 0, o['z']]
            key = np.concatenate([np.round(P * 1e4), np.round(N * 24)], 1); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); c = (np.bincount(inv, lv) / np.bincount(inv)) ** .78; c = np.maximum(c, .80) if o.name.startswith('cup') else np.where((N[first] @ np.array([cr, sr, 0])) > .8, .86, c) if o.name.startswith('table') else c; col = enc(np.clip(np.array(lin(o['col']))[None] * c[:, None], 0, 1)); T = []
            for p in m.polygons: l = [inv[i] for i in p.loop_indices]; T += [(l[0], l[i], l[i + 1]) for i in range(1, len(l) - 1)]
            for k in ({'seat': ('end', 'mid'), 'open': ('end',), 'any': ('any',), 'end': ('armE',), 'mid': ('armM',)}[o['k']]): put(q, k, P[first], N[first], np.full((len(first), 2), -1), np.zeros((len(first), 2)), col, max(0, o['pt']) if o['pt'] < 100 else 100, 0, T)
        nr = np.array([-cr, -sr, 0]); 
        for cell, a in enumerate(((0, (TY0 + TY1) / 2, TW - .03, TY1 - TY0 - .03, .0222), (0, .165, PZ - .01, .222, .0125))): Q, u = quad(*a); P = toSeat(Q); put(q, 'any', P, np.tile(nr, (4, 1)), np.full((4, 2), -1), u, np.full((4, 3), .80), 3 if cell == 0 else 0, 2 + cell, orient(P, np.tile(nr, (4, 1)), [(0, 1, 2, 3)]))
    head = {'key': KEY, 'sets': [], 'hinge': toSeat(np.array([BK.rear(.3, TY0 / H) - .012, TY0, 0]))[:2].round(4).tolist(), 'foot': toSeat(np.array([BK.rear(.3, 0) - .016, -.09, 0]))[:2].round(4).tolist(), 'gain': 1.5}; blob = b''
    for (q, k), e in sets.items():
        P, N, L, t, col, pt, kind = [np.concatenate(v) for v in e[:7]]; T = np.concatenate(e[7]); head['sets'].append([q, k, len(P), len(T), len(blob)])
        for a in (np.round(P * 1e4).astype('<i2'), np.where(L < 0, 65535, np.round(np.clip(L, 0, 1) * 65000)).astype('<u2'), np.round(t * 8192).astype('<i2'), T.astype('<u2'), np.round(np.clip(N, -1, 1) * 127).astype('i1'), np.round(np.clip(col, 0, 1) * 255).astype('u1'), pt.astype('u1'), kind.astype('u1')): d = a.tobytes(); blob += d + b'\0' * (-len(d) % 4)
        log('near' if q else 'far', k, len(P), 'corners', len(T), 'triangles')
    j = json.dumps(head).encode(); j += b' ' * (-len(j) % 4); open(f'{OUT}/{KEY}.bin', 'wb').write(len(j).to_bytes(4, 'little') + j + blob); log('written', {f: os.path.getsize(f'{OUT}/{f}') for f in os.listdir(OUT)})
