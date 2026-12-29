# The hard parts of the seats: table and its arms, pocket, shells, grabs, lamps, armrests, leg and foot rests. Every function gives pieces
# (name, moving part, colour, points in seat axes, faces, side, tile): side says on which seats of a row a piece is wanted ('' all, 'open' the free
# shoulder, 'inner' the other shoulder, 'asym' never mirrored); tile A or B when a piece is covered with one of the cloths (or wood), with the plane it is laid out on.
# q: 2 fine (for looking), 1 near, 0 far.
import numpy as np, math
from kit import *
from shape import sst, mix
def rrect(w, h, r, cy=0, n=4, cx=0): return [(cx + sx * (w / 2 - r) + r * math.cos(t), cy + sy * (h / 2 - r) + r * math.sin(t)) for sx, sy, t0 in ((1, 1, 0), (-1, 1, math.pi / 2), (-1, -1, math.pi), (1, -1, 1.5 * math.pi)) for t in [t0 + k / n * math.pi / 2 for k in range(n + 1)]]
def tube(path, r, seg=8, cap=True):
    p = np.array(path, float); n = len(p); T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); up = np.array([0, 0, 1.]) if abs(T[0][2]) < .8 else np.array([1., 0, 0]); r = np.broadcast_to(np.array(r, float), (n,)); V = []
    for i in range(n): u = np.cross(up, T[i]); u /= np.linalg.norm(u); w = np.cross(T[i], u); V += [p[i] + r[i] * (math.cos(t) * u + math.sin(t) * w) for t in np.arange(seg) / seg * 2 * math.pi]
    F = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(n - 1) for j in range(seg)]
    if cap: F += [tuple(range(seg))[::-1], tuple(range((n - 1) * seg, n * seg))]
    return np.array(V), F
def sph(r, c, a=12, b=8, sy=1):
    V = [[math.cos(-math.pi / 2 + k / b * math.pi) * math.cos(j / a * 2 * math.pi) * r + c[0], math.sin(-math.pi / 2 + k / b * math.pi) * r * sy + c[1], math.cos(-math.pi / 2 + k / b * math.pi) * math.sin(j / a * 2 * math.pi) * r + c[2]] for k in range(b + 1) for j in range(a)]; return np.array(V), [(k * a + j, (k + 1) * a + j, (k + 1) * a + (j + 1) % a, k * a + (j + 1) % a) for k in range(b) for j in range(a)]
def strip(A, close=False):  # a surface through rows of points
    A = np.asarray(A, float); n, m = A.shape[:2]; return A.reshape(-1, 3), grid(n, m, close=close)
def shade(c, k): return sum(int(max(0, min(255, ((c >> s) & 255) * k))) << s for s in (16, 8, 0))
TY0, TY1, PZ = .335, .645, .30      # table on the back: lower and upper edge; pocket width
class Parts:
    def __init__(s, K, BK, CU, toSeat): s.K, s.BK, s.CU, s.toSeat, s.H, s.w = K, BK, CU, toSeat, K['H'], BK.w * 2; s.TW = min(.346, s.w * .80) if not K.get('g') else min(.385, s.w * .76); s.table = K.get('table', 1)
    def onRear(s, P):  # a flat piece drawn in (z, y) with its thickness along x, laid on the rear of the back: x is measured outward from the rear
        v = np.clip(P[..., 1] / s.H, 0, 1); return np.stack([s.BK.rear(np.zeros_like(v) + .3, v) - P[..., 2], P[..., 1], P[..., 0]], -1)
    def hinge(s): return s.toSeat(np.array([s.BK.rear(.3, TY0 / s.H) - .012, TY0, 0]))[:2]
    def foot(s): return s.toSeat(np.array([s.BK.rear(.3, 0) - .016, -.09, 0]))[:2]
    def body(s, q):
        K, H, w, BK, TW = s.K, s.H, s.w, s.BK, s.TW; L = []; C, C2 = K['plas']; T_ = K.get('tbl', C); sg = [0, 0, 3][q]; n = [1, 2, 5][q]; onRear = s.onRear
        def add(nm, pt, col, PF, tr=s.toSeat, side='', tile=None): P = np.asarray(PF[0], float); L.append((nm, pt, col, tr(P) if tr else P, PF[1], side, tile))
        def flat(pts, d, b, off, back=False):
            if q == 0 or b < .001: P, F = slab(pts, d, back)
            else: P, F = outline('o', pts, d, b, sg); F = [f for f in F if not all(P[i][2] < -d / 2 + 1e-4 for i in f)] if q < 2 and not back else F
            return onRear(P + [0, 0, off]), F
        rev = lambda PF: (PF[0], [tuple(reversed(PF[1][0]))])
        if s.table:
            add('table', 3, C, flat(rrect(TW, TY1 - TY0, .018, (TY0 + TY1) / 2, n), .017, .005, .0125, back=True))   # its other side is the one you put your cup on
            if q:
                for r, c, o in ((.037, C2, .0037), (.033, C, .0034)): add('cup', 3, c, rev(flat([(TW * .30 + r * math.cos(t * math.pi / 8), TY1 - .075 + r * math.sin(t * math.pi / 8)) for t in range(16)], .0004, 0, o)))
                if s.K.get('latch', 'shield') == 'shield': add('tab', 3, C2, flat(rrect(.05, .02, .005, TY1 + .004, 1), .008, .0005, .012))
            for e in (-1, 1): add('tarm', 7, C2, flat([(e * (TW / 2 + .006) + dx, y) for dx, y in ([(-.011, TY0 + .02), (-.0085, -.02), (-.012, -.10), (.012, -.10), (.0095, -.02), (.011, TY0 + .02), (.006, TY0 + .034), (-.006, TY0 + .034)] if q else [(-.010, TY0 + .03), (-.010, -.10), (.011, -.10), (.010, TY0 + .03)])], .013, .004, .010))
            s.latch(add, q, C, C2, flat)
            ly = .705
            add('hook', 0, C, (lambda PF: (PF[0] + [0, 0, .068], PF[1]))(flat(rrect(.015, .05, .007, ly + .004, max(1, n - 1)), .013, .005, .006)), side='asym')
            for e in (-1, 1): add('bar', 0, C2, flat([(e * PZ / 2 - .006, .045), (e * PZ / 2 + .006, .045), (e * PZ / 2 + .006, .275), (e * PZ / 2 - .006, .275)], .016, .005, .007))
            add('barl', 0, C2, flat([(-PZ / 2, .042), (PZ / 2, .042), (PZ / 2, .054), (-PZ / 2, .054)], .014, .005, .006))
        lw = w * (.97 if not K.get('g') else .84)
        if not K.get('s'):  # the shell under the back
            pf = spline([(-.077, .032, 1), (-.088, .010), (-.086, -.05), (-.066, -.105), (.0, -.128, 1), (.05, -.128, 1), (.05, -.10, 1), (-.02, -.085), (-.062, -.02), (-.070, .032, 1)], [1, 1, 4][q]); P, F = outline('s', pf, lw, .006 if q else 1e-4, sg) if q else slab(pf, lw); add('shell', 0, C2 if K.get('board') else C, (P, F))
        if K.get('board'):  # the whole back stands on a thin board of light wood
            bw = w + .014; P = rrect(bw, H + .030, .045, H / 2 + .002, [2, 3, 6][q]); PF = flat(P, .013, .004, .0065, back=True); add('board', 0, K['wood'], PF, tile=('B', 'zy')); add('slot', 0, 0x1a1a1a, (lambda PF: (PF[0] + [0, 0, bw * .36], PF[1]))(flat(rrect(.012, .05, .005, H * .80, 2), .002, 0, .0140)), side='asym')
            add('mech', 0, 0x1d1c1d, flat(rrect(bw * .72, .105, .012, .052, 1), .030, .006, .026))
        s.grab(add, q); s.lamp(add, q)
        if K.get('leg'):  # hangs from the front of the cushion
            x0 = .30 if K.get('s') else .235; lwz = s.CU.w * 2 * .95; pf = rrect(.062, .30, .026, 0, [1, 2, 5][q]); P, F = outline('l', pf, lwz, .020 if q else 1e-4, [0, 1, 3][q]) if q else slab(pf, lwz); c, si = math.cos(-.16), math.sin(-.16); x, y = P[:, 0].copy(), P[:, 1].copy(); P = np.stack([x0 + c * x - si * y, .245 + si * x + c * y, P[:, 2]], -1); add('leg', 4, 0xffffff, (P, F), None, tile=(K.get('legt', 'A'), 'zy'))
        if K.get('foot'):
            c, si = math.cos(.42), math.sin(.42); fw = s.CU.w * 1.5
            def board(px, py, sx, sy, col, nm='frest'): P, F = outline('f', rrect(sx, sy, min(sx, sy) * .3, 0, 1 + q), fw * (1 if nm == 'frest' else .94), .004, 1) if q and nm == 'frest' else slab(rrect(sx, sy, min(sx, sy) * .2, 0, 1), fw * (1 if nm == 'frest' else .94)); x, y = P[:, 0] + px, P[:, 1] + py; add(nm, 5, col, (np.stack([-.47 + c * x - si * y, .13 + si * x + c * y, P[:, 2]], -1), F), None)
            board(0, 0, .2, .024, 0x2c2b2c); q and board(0, .0135, .17, .004, K.get('footc', 0x5b4a3b), 'ftop')
            if q:
                for e in (-1, 1): P, F = tube([[-.45, .15, e * fw * .44], [-.41, .20, e * fw * .44], [-.37, .29, e * fw * .44]], .008, 5); add('fbar', 5, 0x4b4a4b, (P, F), None)
        if K.get('s'): s.shell(add, q)
        return L
    # What holds the table up, after photos: a short lever on a round boss, hanging down over the table's edge; turned a quarter to the side it lets go.
    # shield: in a hollow above the table (N700 family); half: under a small arch that stands on the table's edge (JR East, E7/W7); ring: in a round hollow (500)
    def pivot(s): return {'shield': .706, 'half': .664, 'ring': .674}[s.K.get('latch', 'shield')]
    def latch(s, add, q, C, C2, flat):
        k = s.K.get('latch', 'shield'); y0 = s.pivot(); on = s.onRear; m = [5, 10, 24][q]
        if k == 'shield': o = [(-.048, y0 - .032), (.048, y0 - .032), (.043, y0 + .012), (.034, y0 + .027), (.020, y0 + .033), (-.020, y0 + .033), (-.034, y0 + .027), (-.043, y0 + .012)]; i = [(x * .84, y0 + (y - y0) * .82) for x, y in o]
        else:
            r, ri, cy = (.041, .033, TY1 - .002) if k == 'half' else (.041, .031, .666); T = [mix(-.08, math.pi + .08, t / m) for t in range(m + 1)] if k == 'half' else [t / m * 2 * math.pi for t in range(m)]; arc = lambda r_: [(r_ * math.cos(t), cy + r_ * math.sin(t)) for t in T]; o, i = arc(r), arc(ri)
        P, F = strip([[(x, y, -.002), (x, y, .0095), (mix(x, u, .25), mix(y, v, .25), .012), (u, v, .012), (u, v, .001)] for (x, y), (u, v) in zip(o, i)] + ([] if k == 'half' else [[(o[0][0], o[0][1], -.002), (o[0][0], o[0][1], .0095), (mix(o[0][0], i[0][0], .25), mix(o[0][1], i[0][1], .25), .012), (*i[0], .012), (*i[0], .001)]])); add('latch', 0, C, (on(P), F))
        add('well', 0, shade(C, .82), flat([(x * 1.03, y) for x, y in i], .003, 0, .0015))
        if q:
            for e in (-1, 1): P, F = sph(.0034, (e * (.021 if k == 'shield' else .0195), y0, .0035), 6 + 4 * (q > 1), 4 + 2 * (q > 1)); add('stud', 0, C, (on(P), F))
        P, F = tube([[0, y0, .002], [0, y0, .0165], [0, y0, .0195], [0, y0, .0202]], [.0112, .0112, .0088, .004], [6, 12, 24][q]); add('lever', 8, C2 if k == 'half' else C, (on(P), F))
        tip = TY1 - (.011 if k == 'shield' else .017); n = [4, 8, 16][q]; S = []
        for t in np.linspace(0, 1, [3, 6, 14][q]): S.append((mix(y0 + .004, tip, t), mix(.0092, .0062, sst(t * 1.6)) * (1 if t < .9 else .82), mix(.0135, .0292, sst((t - .12) / .7)) + (.0035 * math.sin(t * 2 * math.pi) if k == 'ring' else 0), .0045 if t < .9 else .0036))
        V = np.array([[(w * np.sign(math.cos(a)) * abs(math.cos(a)) ** .7, y, z + h * np.sign(math.sin(a)) * abs(math.sin(a)) ** .7) for a in (np.arange(n) + .5) / n * 2 * math.pi] for y, w, z, h in S]).reshape(-1, 3); L = len(S); F = [(a * n + j, a * n + (j + 1) % n, (a + 1) * n + (j + 1) % n, (a + 1) * n + j) for a in range(L - 1) for j in range(n)] + [tuple(range(n))[::-1], tuple(range((L - 1) * n, L * n))]; add('lever', 8, C2 if k == 'half' else C, (on(V), F))
    def boss(s): return s.toSeat(np.array([s.BK.rear(.3, s.pivot() / s.H) - .015, s.pivot(), 0]))[:2]
    def grab(s, add, q):
        k, c = s.K['grab'] if s.K.get('grab') else (None, None); c = c or s.K['plas'][0]; H, w = s.H, s.w; zt = w / 2 * .80; xt = -.018 if s.K.get('table', 1) and not s.K.get('g') else -.03; o = 'open'
        top = lambda z: s.BK.P(np.array([s.BK.A[1] * z / (w / 2)]), np.array([.999]))[0]
        if k in ('ball', 'peg'):  # turned pieces after photos. ball: a post nearly as thick as its round cap (N700 family); peg: a wooden thumb with a round top (800, kamome)
            zt = w / 2 * .87 if k == 'ball' else zt; x0, y0 = (xt + .026, top(zt)[1]) if k == 'ball' else (s.BK.rear(.3, 1.) - .006, H + .004)
            R = spline([(.0215, -.012), (.0203, .010), (.0200, .024), (.0212, .031), (.0240, .037), (.0248, .045), (.0218, .0555), (.0135, .0622), (.0008, .0645)] if k == 'ball' else [(.0185, -.010), (.0195, .004), (.0225, .018), (.0240, .032), (.0232, .045), (.0190, .0555), (.0115, .0618), (.0008, .0640)], [1, 2, 3][q], False)
            R = np.array(R)[:, :2] - ([0, .012] if k == 'ball' else [0, 0]); R = R[[0, 2, 4, 6, 8] if k == 'ball' else [0, 2, 4, 5, 7]] if q == 0 else R; n = [7, 12, 22][q]; A = np.arange(n) / n * 2 * math.pi; P = np.array([[(x0 + r * math.cos(a), y0 + y, zt + r * math.sin(a)) for a in A] for r, y in R]).reshape(-1, 3)
            F = [(i * n + j_, (i + 1) * n + j_, (i + 1) * n + (j_ + 1) % n, i * n + (j_ + 1) % n) for i in range(len(R) - 1) for j_ in range(n)] + [tuple(range((len(R) - 1) * n, len(R) * n))[::-1]]; add('ball', 0, c, (P, F), side=o)
        elif k == 'stub': y0 = top(zt)[1]; P, F = tube([[xt, y0 - .01, zt], [xt, y0 + .045, zt], [xt, y0 + .055, zt]], [.017, .015, .009], 6 + 6 * (q > 1)); add('ball', 0, c, (P, F), side=o)
        elif k in ('wedge', 'horn'):
            y0 = top(zt)[1]; pf = [(-.040, -.03, 1), (.028, -.03, 1), (.034, .006), (.016, .026), (-.022, .032), (-.044, .014)] if k == 'wedge' else [(-.03, -.03, 1), (.03, -.03, 1), (.032, .012), (.016, .034), (-.028, .050), (-.056, .046), (-.032, .030), (-.024, .006)]
            P, F = outline('g', spline(pf, [1, 2, 5][q]), .050 if k == 'wedge' else .036, .012 if q else 1e-4, [0, 1, 3][q]) if q else slab([p[:2] for p in pf], .046 if k == 'wedge' else .034); add('ball', 0, c, (P * .8 + [xt, y0 + .004, zt], F), side=o)
        elif k == 'patch':  # a smooth plate let into the corner
            U = np.linspace(.70, 1.03, [3, 5, 9][q]); V = np.linspace(.80, .985, [2, 4, 8][q]); A = np.array([[s.BK.P(np.array([a_]), np.array([v * s.BK.B1]))[0] for v in V] for a_ in mix(s.BK.A[1] * .80, s.BK.A[3] * 1.02, (U - .70) / .33)]); P, F = strip(A); N = P * 0; N[:, 2] = .6; N[:, 0] = .5; P = P + N / np.linalg.norm(N, axis=1, keepdims=True) * .0085; add('patch', 0, c, (P, [tuple(reversed(f)) for f in F]), side=o)
        elif k == 'bar': z0, z1 = -w / 2 * .22, w / 2 * .84; y0 = H + .002; P, F = tube([[xt, y0 - .03, z0], [xt, y0 + .022, z0 + .002], [xt, y0 + .036, z0 + .018], [xt, y0 + .034, z1 - .034], [xt, y0 + .016, z1 - .004], [xt, y0 - .05, z1 + .006]], .0105, [4, 6, 12][q]); add('ball', 0, c, (P, F), side=o)
    def lamp(s, add, q):
        k = s.K.get('lamp'); H, w = s.H, s.w
        if k == 1:  # round lamp in the wing
            a, b = s.BK.A[1] * .80, .845 * s.BK.B1; e = 1e-3; p = s.BK.P(np.array([a, a + e, a]), np.array([b, b, b + e])); N = np.cross(p[2] - p[0], p[1] - p[0]); N /= np.linalg.norm(N); N = N if N[0] > 0 else -N; t1 = (p[1] - p[0]) / np.linalg.norm(p[1] - p[0]); t2 = np.cross(N, t1); m = [8, 12, 24][q]
            def disc(r, r2, h, h0): A = [[p[0] + N * z + rr * (math.cos(t) * t1 + math.sin(t) * t2) for t in np.arange(m) / m * 2 * math.pi] for rr, z in ((r, h0 - .012), (r, h0 + h * .6), (r2, h0 + h))]; P = np.array(A).reshape(-1, 3); F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(2) for j in range(m)] + [tuple(range(2 * m, 3 * m))]; return P, F
            add('lamp', 0, s.K.get('lampc', 0x2b2725), disc(.028, .022, .009, .004), side='open'); add('lens', 6, 0xf3e3c0, disc(.0145, .012, .004, .012), side='open')
        if k in (2, 3):
            z = -(w / 2 + .018); c = 0x2a2728 if k == 2 else 0x9f8c6c; Y = H * (.66 if k == 2 else .74); P, F = tube([[-.05, Y - .10, z], [-.045, Y + .02, z], [-.01, Y + .075, z + .01], [.05, Y + .085, z + .03], [.10, Y + .06, z + .05]], .0055, [3, 5, 10][q]); add('stalk', 0, c, (P, F), side='inner'); P, F = tube([[.092, Y + .068, z + .046], [.13, Y + .040, z + .062], [.137, Y + .035, z + .065]], [.014, .017, .013], [5, 8, 16][q]); add('lampb', 0, 0xb5aa98 if k == 2 else 0xb7a27c, (P, F), side='inner'); P, F = tube([[.136, Y + .0355, z + .0646], [.139, Y + .033, z + .066]], .011, [5, 8, 14][q]); add('lens', 6, 0xf3e3c0, (P, F), side='inner')
    def shell(s, add, q):
        """Gran Class: a fixed shell stands behind the seat, its sides sweep down to the armrests"""
        c, trim, kind = s.K['shell']; hw = s.K['sw'] / 2 - .010; n = [10, 22, 60][q]; r = .16; xr = -.50; top0, top1 = (1.235, .665) if kind == 'high' else (1.20, .655); xf = .02; side = xf - (xr + r); arc = r * math.pi / 2; mid_ = hw - r; tot = mid_ + arc + side; path = []; T = np.linspace(-1, 1, n + 1)
        for t in T:
            d = abs(t) * tot; g = 1 if t >= 0 else -1
            if d < mid_: p = (xr, g * d, -1, 0)
            elif d < mid_ + arc: a = (d - mid_) / r; p = (xr + r - r * math.cos(a), g * (mid_ + r * math.sin(a)), -math.cos(a), g * math.sin(a))
            else: p = (xr + r + d - mid_ - arc, g * hw, 0, g)
            f = sst((d - mid_ - arc * .5) / (tot - mid_ - arc * .5)); path.append((*p, top0 + (top1 - top0) * f ** (1.15 if kind == 'high' else .9)))
        hs = [0, .5, 1] if q == 0 else [0, .33, .66, 1]; lean = lambda y: -.10 * sst((y - .55) / .7)   # the upper part leans back with the seat
        def wall(off, flip): A = np.array([[(x + nx * off + lean(y) * (1 if abs(nz) < .99 else .8), y, z + nz * off) for h in hs for y in [mix(.05, yt, h)]] for x, z, nx, nz, yt in path]); P, F = strip(A); return P, [tuple(reversed(f)) for f in F] if flip else F
        add('gshell', 101, c, wall(0, True), None); add('gshell', 101, s.K.get('shelli', shade(c, .9)), wall(-.016, False), None)
        A = np.array([[(x + nx * o + lean(yt) * (1 if abs(nz) < .99 else .8), yt + dy, z + nz * o) for o, dy in ((.004, -.012), (.004, .004), (-.020, .004), (-.020, -.012))] for x, z, nx, nz, yt in path]); add('gtrim', 101, trim, strip(A), None)
        for k_ in (0, -1): x, z, nx, nz, yt = path[k_]; g = 1 if z > 0 else -1; add('gtrim', 101, trim, slab([(x - .006, .05), (x + .010, .05), (x + .010, yt + .003), (x - .006, yt + .003)], .022) if 0 else (lambda PF: (PF[0] + [0, 0, z - g * .008], PF[1]))(slab([(x - .006, .05), (x + .010, .05), (x + .010, yt + .003), (x - .006, yt + .003)], .024)), None)
        # behind: pocket with the magazines, the maker's plate, the shelf for shoes
        def plate(cy, cz, h, wz, d, col, nm, y0=0): P, F = outline('p', rrect(wz, h, .012, 0, 1 + q), d, .004, 1) if q else slab(rrect(wz, h, .012, 0, 1), d); y = P[:, 1] + cy; add(nm, 101, col, (np.stack([xr + np.array([lean(v) for v in y]) - .004 - P[:, 2], y, P[:, 0] + cz], -1), F), None)
        plate(.72, 0, .27, hw * 1.15, .022, shade(c, 1.25 if kind == 'low' else 1.4) if kind == 'high' else shade(c, .93), 'gpock'); plate(.80, -.03, .16, hw * .62, .028, 0xd9d3c6, 'gmag'); plate(.30, 0, .22, hw * 1.3, .010, 0x26211f, 'gshoe'); plate(1.02, 0, .03, .11, .008, trim, 'gplate'); P, F = outline('b', rrect(.40, .07, .02, 0, 1 + q), hw * 1.96, .006, 1) if q else slab(rrect(.40, .07, .02, 0, 1), hw * 1.96); add('gfoot', 101, trim, (P + [-.32, .040, 0], F), None)
    # ---------- armrests, their middle at z = 0; for the end of a row the free side is +z ----------
    def arms(s, q):
        K, A = s.K, s.K['arm']; L = []; k = A['k']; C = A.get('c', K['plas'][0]); st = [1, 2, 5][q]; sg = [0, 0, 3][q]; f = getattr(s, 'a_' + k)
        def add(nm, col, PF, tile=None, at=(0, 0, 0)): L.append((nm, col, np.asarray(PF[0], float) + np.array(at, float), PF[1], tile))
        def sol(nm, col, pts, w, b=.008, tile=None, z=0, n=None): P, F = outline('a', spline(pts, n or st), w, b, sg) if q else slab(spline(pts, 1), w); add(nm, col, (P, F), tile, (0, 0, z))
        f(A, C, q, add, sol); return L
    def post(s, add, c, q, r=1): add('post', c, tube([[-.255, .640, 0], [-.252, .56, 0], [-.244, .47, 0]], [.017 * r, .019 * r, .021 * r], 5 + 4 * (q > 1)))
    def socket(s, add, nm, x, y, z, q, face='front', c=0xf1ece1, led=0x58d060, pair=0, dark=0x24252a):
        """a socket: a pale plate in a dark joint with two slots, and a small green light"""
        def pl(w, h, off, col, du=0, dv=0): P, F = slab([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], .002, False); u, v, t = P[:, 0] + du, P[:, 1] + dv, P[:, 2] + off; add(nm, col, (np.stack([x + t, y + v, z + u], -1), [tuple(reversed(f)) for f in F]) if face == 'front' else (np.stack([x + u, y + v, z + face * t], -1), F if face > 0 else [tuple(reversed(f)) for f in F]))
        for o in ((-.017, .017) if pair else (0,)): pl(.030, .026, 0, shade(c, .62), o); pl(.027, .023, .0008, c, o); q and [pl(.0032, .011, .0016, dark, o + e * .0052, -.001) for e in (-1, 1)]
        pl(.0045, .0045, .0012, led, 0 if pair else .010, .021 if pair else .009)
    SW = [(-.262, .62), (-.255, .46), (-.222, .335), (-.10, .285), (.06, .25), (.16, .245), (.19, .262), (.16, .295), (.06, .345), (-.05, .385), (-.14, .42), (-.182, .49), (-.19, .62)]   # along the cushion to its front
    SH = [(-.262, .63, 1), (-.262, .46), (-.225, .335), (-.10, .290), (.03, .292), (.062, .318), (.03, .345), (-.09, .362), (-.155, .42), (-.178, .50), (-.180, .63, 1)]  # a short one
    def a_hook(s, A, C, q, add, sol):
        """one sweep from the tip over the post at the rear down along the cushion"""
        top = [(-.262, .668, 1), (-.10, .681), (.08, .686), (.165, .681), (.205, .664), (.2135, .642)]; tip = [(.2115, .606), (.198, .592), (.165, .590), (.13, .603)]
        sol('end', C, top + tip + [(.05, .630), (-.09, .636), (-.165, .615), (-.196, .55), (-.186, .47), (-.13, .405), (-.02, .372), (.07, .345), (.16, .292), (.196, .262), (.18, .245), (.06, .262), (-.10, .292), (-.215, .335), (-.247, .45), (-.262, .58)], .046, .010); sol('mid', C, top + tip + [(.05, .634), (-.08, .640), (-.17, .628), (-.21, .600), (-.262, .604)], .044, .010)
        for nm, w in (('end', .046), ('mid', .044)):
            if q: sol(nm, shade(C, 1.045), [(.125, .689, 1), (.168, .686), (.208, .668), (.2185, .646), (.216, .636, 1), (.196, .646), (.13, .652, 1)], w + .003, .007, n=1 + 3 * (q > 1))
            if A.get('sock') == 1: s.socket(add, nm, .2125, .615, 0, q, c=shade(C, 1.08))
            if A.get('sock') == 'root' and nm == 'end': s.socket(add, nm, -.215, .53, .0235, q, 1, c=0x3b3c3f, dark=0x0c0c0d); 
        if q: # the sweep is narrower low down
            pass
        s.post(add, K2(s.K), q)
    def tops(s, A, C, q, sol, add, y1, y0, w=.050, nose=.207):
        o = [(-.262, y1, 1), (-.10, y1 + .003), (.12, y1 + .003), (.18, y1 - .001), (nose - .003, y1 - .014), (nose, (y0 + y1) / 2), (nose - .006, y0 + .008), (.175, y0 - .001), (.10, y0), (-.12, y0 + .002), (-.262, y0 - .002, 1)]
        for nm, k in (('end', 1), ('mid', .92)): sol(nm, C, o, w * k, .008)
    def a_square(s, A, C, q, add, sol): s.tops(A, C, q, sol, add, .674, .618); sol('end', A['skirt'], s.SH, .026, .006); s.post(add, A['skirt'], q)
    def a_bar(s, A, C, q, add, sol):
        s.tops(A, C, q, sol, add, .670, .600, .050, .210); sol('end', A['skirt'], s.SW, .028, .007)
        for nm, w in (('end', .050), ('mid', .046)):
            x0 = -.20 if A.get('cap') else .06; sol(nm, A['top'], [(x0, .671, 1), (x0 + .02, .690), (.10, .694), (.18, .690), (.213, .672), (.214, .655), (.195, .664), (.10, .669, 1)], w + .004, .007)
            if A.get('sock') == 'side': s.socket(add, nm, .165, .634, -(w * .5 + .0005), q, -1, c=0x4a4640, dark=0x0c0c0d); nm == 'mid' and s.socket(add, nm, .165, .634, (w * .5 + .0005), q, 1, c=0x4a4640, dark=0x0c0c0d)
        s.post(add, A['skirt'], q)
    def a_block(s, A, C, q, add, sol):
        s.tops(A, C, q, sol, add, .664, .596, .050, .208); sol('end', A['skirt'], s.SW, .030, .007)
        for nm, w in (('end', .050), ('mid', .046)): sol(nm, A['top'], [(-.262, .662, 1), (-.25, .680), (.10, .684), (.185, .678), (.200, .662, 1)], w + .003, .008); sol(nm, A['side'], [(-.235, .610, 1), (.105, .608, 1), (.135, .656, 1), (-.235, .656, 1)], w + .004, .0015, n=1)
        s.post(add, A['skirt'], q)
    def a_frame(s, A, C, q, add, sol):
        s.tops(A, C, q, sol, add, .678, .588, .046, .212); sol('end', A['skirt'], s.SH, .028, .006)
        for nm, w in (('end', .046), ('mid', .0425)): sol(nm, A['side'], [(-.240, .600, 1), (.13, .600), (.172, .608), (.186, .628), (.170, .652), (.12, .660), (-.240, .660, 1)], w + .003, .001)
        s.post(add, A['skirt'], q)
    def a_wing(s, A, C, q, add, sol):
        """a bent board beside the cushion whose upper edge turns outward to rest on; between two seats a wooden lid over a box"""
        n, m = [(4, 3), (8, 6), (20, 14)][q]; W = s.K['wood']; S_ = np.linspace(0, 1, n + 1); T_ = np.linspace(0, 1, m + 1); th = .013
        def pt(a, t, o):  # a from the rear to the front, t from the lower edge up
            x0 = mix(-.20, -.275, t); x1 = mix(.135, .235, t); y0 = .335 - .015 * a; y1 = .672 + .012 * math.sin(math.pi * a) - .012 * a; x = mix(x0, x1, a) + .012 * math.sin(math.pi * t) * a; r = .10; corner = max(0, a - .82) / .18; y1 -= .022 * corner ** 4; y0 += .022 * corner ** 4; out = .062 * max(0, (t - .55) / .45) ** 2.0; return (x, mix(y0, y1, t) - o * .8 * max(0, (t - .6) / .4), -.022 + out + o * (1 - .6 * max(0, (t - .6) / .4)))
        F1 = np.array([[pt(a, t, th) for t in T_] for a in S_]); F0 = np.array([[pt(a, t, 0) for t in T_] for a in S_]); P, F = strip(F1); add('end', W, (P, F), ('B', 'xy')); P, F = strip(F0); add('end', W, (P, [tuple(reversed(f)) for f in F]), ('B', 'xy'))
        rim = np.concatenate([F1[:, 0], F1[-1, 1:], F1[::-1, -1][1:], F1[0, ::-1][1:]]), np.concatenate([F0[:, 0], F0[-1, 1:], F0[::-1, -1][1:], F0[0, ::-1][1:]]); P, F = strip(np.stack(rim, 1)); add('end', shade(W, .93), (P, F), ('B', 'xy'))
        # between the seats
        def lid(z_, y, L0, L1, w0, w1, d, col, tile): pts = [(x, w * e) for e, r in ((1, 1), (-1, -1)) for x, w in ([(L0, w0 * .8), (L0 + .04, w0), (L1 - .10, w1), (L1 - .035, w1 * .86), (L1, w1 * .42)][::r])]; P, F = outline('l', spline(pts, 1 + q), d, .005, sg_(q)) if q else slab(pts, d); add('mid', col, (np.stack([P[:, 0], P[:, 2] + y, -P[:, 1]], -1), F), tile)
        lid(0, .684, -.225, .225, .046, .056, .014, W, ('B', 'xz')); lid(0, .660, -.235, .238, .048, .060, .030, 0x201f20, None)
        P, F = outline('b', spline([(-.22, .645, 1), (.10, .645, 1), (.075, .44, 1), (-.20, .42, 1)], 1), .066, .006, sg_(q)) if q else slab([(-.22, .645), (.10, .645), (.075, .44), (-.20, .42)], .066); add('mid', W, (P, F), ('B', 'xy')); P, F = outline('b', [(.10, .645), (.155, .645), (.135, .40), (.075, .40)], .05, .006, sg_(q)) if q else slab([(.10, .645), (.155, .645), (.135, .40), (.075, .40)], .05); add('mid', 0x201f20, (P, F))
    NOSE = {'round': [(.207, .652), (.219, .61), (.208, .51), (.170, .39), (.105, .295), (.03, .256), (-.11, .245), (-.205, .262), (-.258, .33), (-.268, .45)], 'box': [(.208, .650, 1), (.212, .50), (.206, .32), (.185, .272), (.14, .255), (-.10, .250), (-.215, .262), (-.262, .30), (-.268, .45)], 'slant': [(.207, .650, 1), (.208, .58), (.192, .45), (.150, .325), (.095, .27), (.02, .255), (-.12, .25), (-.215, .268), (-.262, .33), (-.268, .45)]}
    def a_case(s, A, C, q, add, sol):
        for nm in ('end', 'mid'):
            w = A.get('w', .062) if nm == 'end' else .108 if s.K['sw'] > .5 else .076; pk = A['padk']; pk = pk if pk != 'rear2' else ('full' if nm == 'end' else 'rear'); hump = pk == 'rear'; nose = s.NOSE[A['nose']]; top = [(-.268, .650, 1), (.045, .650, 1), (.070, .682), (.15, .681)] if hump else [(-.268, .655, 1), (.17, .655)] if A['nose'] != 'round' else [(-.268, .655, 1), (.13, .655)]; nose = [(.196, .640)] + nose[1:] if A['nose'] == 'round' and not hump else nose; sol(nm, C, top + nose, w, .011 if A['nose'] == 'round' else .007)
            ins = A['inset']; col, tl = (0xffffff, (ins, 'xy')) if isinstance(ins, str) else (None, None); 
            if isinstance(ins, tuple) and nm == 'mid': col = ins[1]
            if col is not None: c0 = np.array([-.035, .455]); pts = [(*(c0 + (np.array(p[:2]) - c0) * [.84, .80]), *p[2:]) for p in [(-.268, .62, 1), (.03, .62), (.17, .615)] + nose[1:]]; sol(nm, col, pts, w + .0045, .002, tl)
            if pk == 'rear': sol(nm, A['pad'], [(-.272, .648, 1), (-.268, .682), (-.20, .694), (.0, .694), (.058, .684), (.066, .650, 1)], w + .004, .014)
            elif pk == 'full': sol(nm, A['pad'], [(-.272, .650, 1), (-.268, .680), (-.20, .690), (.08, .691), (.17, .684), (.212, .666), (.214, .652, 1)], w + .005, .013)
            else: sol(nm, A['pad'], [(-.272, .653, 1), (-.272, .687, 1), (.14, .688), (.205, .684), (.216, .670), (.213, .653, 1)], w + .004, .006)
            fx = lambda y: np.interp(y, *zip(*sorted((p[1], p[0]) for p in nose[:4]))); fr = A.get('front')
            if fr: P, F = slab([(x_, y_) for x_, y_ in ((-w * .40, -.17), (w * .40, -.17), (w * .40, -.05), (w * .40, .05), (w * .40, .17), (-w * .40, .17), (-w * .40, .05), (-w * .40, -.05))], .003, False); add(nm, fr, (np.stack([fx(.46 + P[:, 1]) + .0035 + P[:, 2], .46 + P[:, 1], P[:, 0]], -1), [tuple(reversed(f)) for f in F]))
            if nm == 'mid':  # sockets and the green light in the front, the switches on both sides
                s.socket(add, nm, float(fx(.565)) + (.0055 if fr else .001), .565, 0, q, c=0x2f3033, dark=0x050506, pair=w > .08 or 1)
                for e in (-1, 1):
                    P, F = slab(rrect(.105, .034, .014, .628, 1 + q, .125), .002, False); P[:, 2] += w / 2 + .0032; F = F if e > 0 else [tuple(reversed(f)) for f in F]; P[:, 2] *= e; add(nm, 0x3a3c3d if C != 0x242427 else 0x4b4e51, (P, F))
                    if q:
                        for x, c_, r in ((.095, 0x7ee07a, .0055), (.125, 0xd9ddd8, .010), (.157, 0xcfd3cf, .007)): P, F = slab(rrect(r * 2.2, r * 1.6, r * .7, .628, 2, x), .002, False); P[:, 2] += w / 2 + .0044; F = F if e > 0 else [tuple(reversed(f)) for f in F]; P[:, 2] *= e; add(nm, c_, (P, F))
            elif q: P, F = slab(rrect(.040, .012, .004, 0, 1, .150), .003, False); add(nm, shade(C, .7) if C > 0x808080 else 0x55585b, (np.stack([P[:, 0], .6895 + P[:, 2] if pk != 'rear' else .6835 + P[:, 2], -P[:, 1]], -1), F))
    def dots(s, add, nm, x0, y, q, col=0xd8d2c4, n=4):
        if q:
            for i in range(n): P, F = slab(rrect(.014, .020, .004, 0, 1, x0 + i * .021), .002, False); add(nm, col, (np.stack([P[:, 0], y + P[:, 2], -P[:, 1]], -1), F))
    def a_granE5(s, A, C, q, add, sol):
        sol('end', C, [(-.275, .600, 1), (-.275, .655), (-.22, .672), (.0, .674), (.11, .670, 1), (.12, .600, 1)], .078, .020); sol('end', A['box'], [(.112, .598, 1), (.112, .672, 1), (.20, .664), (.226, .640), (.222, .600, 1)], .076, .010); P, F = slab(rrect(.085, .046, .010, 0, 1 + q, .162), .003, False); add('end', 0x45464a, (np.stack([P[:, 0], .6695 + P[:, 2] - (P[:, 0] - .12) * .07, -P[:, 1]], -1), F)); s.dots(add, 'end', .131, .6685, q)
        sol('end', A['side'], [(-.272, .602, 1), (.215, .602, 1), (.205, .45), (.16, .31), (.08, .262), (-.10, .25), (-.23, .275), (-.272, .36)], .050, .010); sol('end', A['box'], [(.218, .604, 1), (.226, .604, 1), (.216, .44), (.168, .30), (.085, .250), (-.10, .238), (-.10, .252), (.08, .265), (.155, .315), (.200, .45)], .056, .004)
        w = .125; B_ = A['box']; sol('mid', B_, [(-.30, .30), (-.30, .655, 1), (.26, .650), (.300, .632), (.306, .59), (.285, .36), (.255, .27), (.20, .245), (-.20, .245)], w, .014)
        for x0, x1 in ((-.29, -.035), (-.028, .125), (.132, .270)): P, F = outline('t', rrect(x1 - x0, w * .90, .010, 0, 1 + q, (x0 + x1) / 2), .008, .003, 1) if q else slab(rrect(x1 - x0, w * .90, .010, 0, 1, (x0 + x1) / 2), .008); add('mid', shade(B_, .96) if x0 > -.2 else C, (np.stack([P[:, 0], .6555 + P[:, 2], -P[:, 1]], -1), F))
        for e in (-1, 1): P, F = slab(rrect(.235, .10, .008, .565, 1, .13), .002, False); P[:, 2] += w / 2 + .001; F = F if e > 0 else [tuple(reversed(f)) for f in F]; P[:, 2] *= e; add('mid', shade(B_, .90), (P, F)); P, F = slab(rrect(.10, .010, .004, .590, 1, .13), .003, False); P[:, 2] += w / 2 + .003; F = F if e > 0 else [tuple(reversed(f)) for f in F]; P[:, 2] *= e; add('mid', 0x8f887c, (P, F))
        s.socket(add, 'mid', .3005, .52, 0, q, c=0x3a3a3c, dark=0x050506, pair=1)
    def a_granE7(s, A, C, q, add, sol):
        for nm, w in (('end', .070), ('mid', .112)):
            sol(nm, C, [(-.275, .604, 1), (-.275, .655), (-.22, .674), (.0, .676), (.10, .671, 1), (.108, .604, 1)], w, .018); sol(nm, A['side'], [(-.272, .606, 1), (.10, .606, 1), (.108, .650, 1), (.19, .646), (.222, .620), (.226, .56), (.205, .42), (.198, .30), (.205, .245, 1), (.10, .245, 1), (-.10, .248), (-.23, .275), (-.272, .36)], w - .012, .012); P, F = outline('t', rrect(.118, w * .92, .016, 0, 1 + q, .163), .012, .004, 1) if q else slab(rrect(.118, w * .92, .012, 0, 1, .163), .012); add(nm, A['box'], (np.stack([P[:, 0], .656 + P[:, 2] - (P[:, 0] - .11) * .12, -P[:, 1]], -1), F)); s.dots(add, nm, .128, .6605, q, 0x55493c, 4)
        s.socket(add, 'mid', .2235, .575, 0, q, c=0x3a3a3c, dark=0x050506, pair=1)
def sg_(q): return [0, 0, 3][q]
def K2(K): return K['plas'][1]
