# The furniture of a station's hall: ticket machines (two kinds), lockers, benches, arm chairs and work desks of the waiting areas, the counter with staff, the clock, the plan, heart starter, fire hose, bins; with the light on them.
#   python fit.py DIR          DIR as for stall.py, and fit_at.json, fit_look.png (fitart.py); writes fit.bin / fitm.json and fitE.webp.  FAST=1, ONLYWRITE=1, LOOK=... as for vend.py, whose helpers it uses
# Each stands where the older one of tools/platform/hall.py and shop.py stands: x to its right, z toward the viewer, the wall (or its middle) at z = 0. Nobody may float: seats are .42 (bench) and .46 (arm chair) high, as stfolk.js seats people.
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); VP = open(os.path.join(HERE, 'vend.py'), encoding='utf8').read(); i_, j_, k_ = VP.index("os.environ['SHOP']"), VP.index('RY = ['), VP.index('def bins()')
exec(VP[i_:j_].replace('vend_at.json', 'fit_at.json')); exec(VP[k_:VP.index('def board_()')])
V3 = lambda *v: np.array(v, float)
def tiled(n, S, a, ux, uy, w, h, div=.16, em=0): # a surface cut from a photo, S = its size in metres (across, up); every other piece is mirrored so that no joint shows
    a, ux, uy = V3(*a), V3(*ux), V3(*uy); u = K.at[n]; nx, ny = math.ceil(w / S[0] - .01), math.ceil(h / S[1] - .01)
    for i in range(nx):
        for j in range(ny):
            W_, H_ = min(S[0], w - i * S[0]), min(S[1], h - j * S[1]); p, q = W_ / S[0], H_ / S[1]; U0, U1 = (u[0], u[0] + (u[2] - u[0]) * p) if i % 2 == 0 else (u[2], u[2] - (u[2] - u[0]) * p); V0, V1 = (u[3], u[3] + (u[1] - u[3]) * q) if j % 2 == 0 else (u[1], u[1] + (u[3] - u[1]) * q)
            K.quad(a + ux * i * S[0] + uy * j * S[1], ux, uy, W_, H_, (U0, V0, U1, V1), SET(n), div, em)
def tbox(n, S, x0, x1, y0, y1, z0, z1, faces='flrt', div=.16):
    F = dict(f=((x0, y0, z1), X, Y, x1 - x0, y1 - y0), b=((x1, y0, z0), NX, Y, x1 - x0, y1 - y0), r=((x1, y0, z1), NZ, Y, z1 - z0, y1 - y0), l=((x0, y0, z0), Z, Y, z1 - z0, y1 - y0), t=((x0, y1, z1), X, NZ, x1 - x0, z1 - z0), u=((x0, y0, z0), X, Z, x1 - x0, z1 - z0)); [tiled(n, S, *F[k], div) for k in faces]
def tube(P, r, sw, n=8, ends=False): # a round bar along points
    P = [V3(*p) for p in P]; m = mid(sw); G, N = [], []
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]); d /= np.linalg.norm(d); a = np.cross(d, V3(0, 1, 0) if abs(d[1]) < .9 else V3(1, 0, 0)); a /= np.linalg.norm(a); b = np.cross(a, d); k = 1. if i in (0, len(P) - 1) else 1 / max(.5, abs(float(np.dot(d, (P[i] - P[i - 1]) / np.linalg.norm(P[i] - P[i - 1])))))
        N.append([tuple(a * math.cos(t) + b * math.sin(t)) for t in -np.arange(n + 1) * 2 * math.pi / n]); G.append([tuple(p + r * k * (a * math.cos(t) + b * math.sin(t))) for t in -np.arange(n + 1) * 2 * math.pi / n])
    Q = np.array(G); u = np.cross(Q[0][1] - Q[0][0], Q[1][0] - Q[0][0]); s = 1 if np.dot(u, np.array(N[0][0])) > 0 else -1; G = [g[::s] for g in G]; N = [g[::s] for g in N]; K.grid(G, N, [[m] * (n + 1)] * len(G), SET(sw))
def arc(c, r, a0, a1, ux, uy, n=5): c, ux, uy = V3(*c), V3(*ux), V3(*uy); return [tuple(c + r * (ux * math.cos(t) + uy * math.sin(t))) for t in np.linspace(math.radians(a0), math.radians(a1), n)]
def pad(a, ux, uy, un, w, h, t, sw, r=.035, crown=.012, pipe=None, sides=1, part=(0, 0, 1, 1), ni=3, seam=()): # an upholstered pad: w along ux, h along uy, t thick, its edges rounded, a little fuller in the middle; seam: lines (0..1 across w) where it is stitched down
    a, ux, uy, un = V3(*a), V3(*ux), V3(*uy), V3(*un); q = [0, 30, 60, 90]; path = lambda L: [(0., t)] * sides + [(r * (1 - math.cos(math.radians(g))), r * (1 - math.sin(math.radians(g)))) for g in q] + [(r + (L - 2 * r) * i / (ni + 1), 0.) for i in range(1, ni + 1)] + [(L - r * (1 - math.cos(math.radians(g))), r * (1 - math.sin(math.radians(g)))) for g in q[::-1]] + [(L, t)] * sides
    PX, PY = path(w), path(h)
    for s in seam: PX += [(w * s - .014, 0.), (w * s, .007), (w * s + .014, 0.)]
    PX.sort(key=lambda v: (round(v[0], 5), v[1] if v[0] > w / 2 else -v[1])); G = np.array([[a + ux * x + uy * y + un * (t - min(t, math.hypot(dx, dy) if max(dx, dy) < t else t) + crown * 16 * (x / w) * (1 - x / w) * (y / h) * (1 - y / h)) for x, dx in PX] for y, dy in PY]); du = np.gradient(G, axis=1); dv = np.gradient(G, axis=0); N = np.cross(du, dv); l = np.linalg.norm(N, axis=2, keepdims=True); N = np.where(l > 1e-9, N / np.maximum(l, 1e-9), un)
    c0 = a + ux * w / 2 + uy * h / 2 + un * t * .2; L = G - c0; bad = l[..., 0] < 1e-9; N[bad] = (L / np.linalg.norm(L, axis=2, keepdims=True))[bad]; u = K.at[sw]; ln = lambda P: np.concatenate([[0], np.cumsum([abs(p[0] - o[0]) + abs(p[1] - o[1]) * .8 for o, p in zip(P, P[1:])])]); lx, ly = ln(PX), ln(PY); lx, ly = lx / lx[-1], ly / ly[-1]; X0, Y0, X1, Y1 = part
    K.grid(G, N, [[(u[0] + (u[2] - u[0]) * (X0 + (X1 - X0) * i), u[3] + (u[1] - u[3]) * (Y0 + (Y1 - Y0) * j)) for i in lx] for j in ly], SET(sw))
    if pipe: # the welt round its face
        e = r * .30; p = lambda x, y: tuple(a + ux * x + uy * y + un * (t - r * .24)); tube([p(e, e), p(w - e, e), p(w - e, h - e), p(e, h - e), p(e, e)], .0046, pipe, 5)
def slot(x, y, w, h, z, d=.012, rim='blk', lit=None): # a slot for notes or cards: a raised mouth with a dark gap and a line of light
    cbox(x, x + w, y, y + h, z, z + d, rim, 'flrtu', .1); cbox(x + w * .12, x + w * .88, y + h * .40, y + h * .55, z + d, z + d + .0005, 'hol', 'f'); lit and plain((x + w * .12, y + h * .70, z + d + .0006), X, Y, w * .76, h * .12, lit, .95)
def ring(c, ux, uy, un, P, sw, n=26, face=None): # like knob, lying any way: P = [(radius, how far out)]
    c, ux, uy, un = V3(*c), V3(*ux), V3(*uy), V3(*un); q = np.arange(n + 1) * 2 * math.pi / n; m = mid(sw); D = [ux * math.cos(t) + uy * math.sin(t) for t in q]; G = lambda r, h: [tuple(c + v * r + un * h) for v in D]
    for (r0, h0), (r1, h1) in zip(P, P[1:]): d = np.array((h1 - h0, r0 - r1)); d = d / (np.linalg.norm(d) + 1e-9); K.grid([G(r0, h0), G(r1, h1)], [[tuple(v * d[0] + un * d[1]) for v in D]] * 2, [[m] * (n + 1)] * 2, SET(sw))
    if face: r, h = P[-1]; f = mid(face); K.grid([G(r, h), [tuple(c + un * h)] * (n + 1)], [[tuple(un)] * (n + 1)] * 2, [[f] * (n + 1)] * 2, SET(face))
# ================= ticket machines: x from -.5 to .5, the deepest part of the front at z = .33 =================
def side(sw, PR): # the cheek of a machine: its outline (y, z) from below, filled toward the wall
    for s in (-1, 1):
        x = s * .492
        for (y0, z0), (y1, z1) in zip(PR, PR[1:]): n = max(1, math.ceil((y1 - y0) / .14)); T = np.linspace(0, 1, n + 1); A = [(x, y0 + (y1 - y0) * t, .0) for t in T]; B = [(x, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t) for t in T]; m = mid(sw); G = [[a, b] if s < 0 else [b, a] for a, b in zip(A, B)]; y1 - y0 > 1e-4 and K.grid(G, [[(s, 0, 0)] * 2] * len(G), [[m] * 2] * len(G), SET(sw))
def face_(p0, p1, sw, x0=-.478, x1=.478, div=.10): d = V3(0, p1[0] - p0[0], p1[1] - p0[1]); L = float(np.linalg.norm(d)); plain((x0, p0[0], p0[1]), X, d / L, x1 - x0, L, sw, 0, div)
def cheek(sw, PR, t=.018): # the edge that stands out round the front, so that two machines side by side are seen as two
    for s in (-1, 1):
        a = s * .496; b = s * (.496 - t); x0, x1 = min(a, b), max(a, b)
        for (y0, z0), (y1, z1) in zip(PR, PR[1:]):
            d = V3(0, y1 - y0, z1 - z0); L = float(np.linalg.norm(d)); u = d / L; nn = np.cross(X, u); plain(V3(x0, y0, z0) + nn * .008, X, u, t, L, sw, 0, .2); [plain(V3(xx, y0, z0) + nn * (.008 if sg < 0 else -.004), (-nn if sg < 0 else nn), u, .012, L, sw, 0, .2) for xx, sg in ((x1, -1), (x0, 1))]
def tvm(B): # B 0: reserved seats, a large leaning screen; 1: short tickets, an upright screen with the money beside it
    K.obj('stall'); c = 'mB' if B else 'mA'; C2 = 'gnb' if B else 'nvb'
    PR = [(.0, .225), (.08, .225), (.08, .275), (.62, .275), (.62, .305), (.865, .305), (.885, .322), (.985, .232), (.985, .205), (1.455, .095), (1.455, .262), (1.745, .262), (1.745, .285), (2.03, .285)] if not B else [(.0, .225), (.08, .225), (.08, .272), (.60, .272), (.60, .300), (.80, .300), (.82, .312), (.90, .250), (.90, .215), (1.43, .175), (1.43, .262), (1.745, .262), (1.745, .285), (2.03, .285)]
    side(c, PR); plain((-.492, 2.03, .285), X, NZ, .984, .285, c, 0, .3); cheek(c, [PR[i] for i in (2, 3)]); cheek(c, [PR[i] for i in (4, 5)]); cheek(c, [PR[i] for i in (10, 11)])
    face_(PR[0], PR[1], 'blk', -.492, .492); [plain((-.478, PR[i][0], PR[i][1]), X, Z if PR[i + 1][1] < PR[i][1] and 0 else Z, .956, PR[i + 1][1] - PR[i][1], c) for i in (1, 3)]
    # the lower door: a gap round it, slots for air, a lock
    z = PR[2][1]; sheetw(-.478, .478, .08, PR[3][0], z, [(-.40, .40, .125, .205)], c, .10); [cbox(*v, z, z + .0006, 'hol', 'f') for v in ((-.462, .462, .105, .1075), (-.462, .462, .588, .5905), (-.462, -.4595, .105, .590), (.4595, .462, .105, .590))]; plain((-.40, .125, z - .010), X, Y, .80, .080, 'hol'); [plain((-.40, .128 + .013 * i, z - .008), X, (0, .8, .6), .80, .011, c) for i in range(6)]; ring((.41, .40, z), X, Y, Z, [(.013, 0), (.013, .004), (.010, .006)], 'chr', 14, 'stl'); pan(-.44, .545, .06, .032, z + .001, 'q%d' % (2 * B), 0)
    # where tickets and change come out: a lit hollow with a steel tray
    y0, y1, z = PR[3][0], PR[5][0], PR[4][1]; hx0, hx1 = (-.30, .22) if not B else (-.16, .36); hy0, hy1 = y0 + .035, y0 + (.165 if not B else .140); sheetw(-.478, .478, y0, y1, z, [(hx0, hx1, hy0, hy1)], c, .08); well(hx0, hx1, hy0, hy1, z, z - .115, 'dgy', 'smk', .08)
    q = np.linspace(0, 1, 7); K.grid([[(x, hy0 + .004 + .030 * (1 - math.cos(t * 1.45)) , z - .008 - .100 * t) for x in np.linspace(hx0 + .01, hx1 - .01, 9)] for t in q], [[tuple(V3(0, 1, .75 * t) / np.linalg.norm(V3(0, 1, .75 * t)))] * 9 for t in q], [[mid('stl')] * 9] * 7, SET('stl')); [cbox(*v, z, z + .007, 'chr', 'flrtu', .3) for v in ((hx0 - .010, hx1 + .010, hy1, hy1 + .010), (hx0 - .010, hx1 + .010, hy0 - .010, hy0), (hx0 - .010, hx0, hy0, hy1), (hx1, hx1 + .010, hy0, hy1))]
    lamp('stall', (hx0 + .03, hy1 - .003, z - .030), X, Z, hx1 - hx0 - .06, .012, 5.); pan(hx0 + .0, hy1 + .017, .18, .032, z + .001, 'tr', .12); cbox(hx0 + .10, hx0 + .20, hy1 - .050, hy1 - .038, z - .114, z - .070, 'blk', 'flrtu'); plain((hx0 + .11, hy1 - .036, z - .112), X, Y, .08, .004, 'grn', .9)
    pan(-.44 if not B else .395, y0 + .05, .06, .032, z + .001, 'q%d' % (1 + 2 * B), 0) if 0 else None
    # the ledge: card, IC reader, notes and coins on it
    p0, p1 = PR[6], PR[7]; d = V3(0, p1[0] - p0[0], p1[1] - p0[1]); L = float(np.linalg.norm(d)); U = d / L; N = np.cross(X, U); face_(PR[5], PR[6], c); face_(p0, p1, 'dgy' if 0 else c); at = lambda x, t, o=0: V3(x, *(V3(0, *p0) + U * t + N * o)[1:])
    def onl(x, t, w, h, name, o=.0012, em=0): K.pic(at(x, t, o), X, U, w, h, name, 9, em)
    def blk(x, t, w, h, o, sw): a = at(x, t, o); plain(a, X, U, w, h, sw, 0, .1); plain(at(x, t), Z * 0 + N, U, o, h, sw) if 0 else None; plain(at(x, t, 0), X, N, w, o, sw); plain(at(x + w, t, o), -N, U, o, h, sw); plain(at(x, t, 0), N, U, o, h, sw); plain(at(x, t + h, o), X, -N, w, o, sw)
    H_ = L
    if not B:
        onl(-.452, .084, .135, .036, 'tc', em=.15); blk(-.445, .020, .120, .052, .016, 'blk'); plain(at(-.430, .040, .0165), X, U, .09, .006, 'hol'); plain(at(-.430, .056, .0166), X, U, .09, .004, 'blu', .95)
        onl(-.285, .084, .135, .036, 'tn', em=.15); blk(-.285, .020, .190, .052, .018, 'blk'); plain(at(-.270, .040, .0185), X, U, .16, .006, 'hol'); plain(at(-.270, .056, .0186), X, U, .16, .004, 'grn', .95)
        onl(-.065, .084, .135, .036, 'tm', em=.15); ring(at(.0, .046), X, U, N, [(.030, 0), (.030, .005), (.025, .011), (.018, .012), (.015, .006)], 'chr', 24, 'smk'); plain(at(-.0035, .030, .0068), X, U, .007, .032, 'hol'); plain(at(.040, .040, .001), X, U, .012, .012, 'amb', .95)
        onl(.095, .010, .145, .111, 'ic', .004, .55); [plain(at(.090, .006, .004), X, U, .155, .004, 'chr'), plain(at(.090, .121, .004), X, U, .155, .004, 'chr')]
        onl(.265, .084, .135, .036, 'tb', em=.15); ring(at(.330, .046), X, U, N, [(.027, 0), (.027, .008), (.022, .010), (.020, .018), (.017, .020)], 'rdp', 24, 'rdp'); ring(at(.330, .046, .0005), X, U, N, [(.033, 0), (.033, .004), (.027, .005)], 'chr', 24)
    else:
        onl(.03, .012, .145, .078, 'ic', .004, .55, ) if 0 else None; onl(-.452, .040, .135, .036, 'tb', em=.15); ring(at(-.275, .052), X, U, N, [(.027, 0), (.027, .008), (.022, .010), (.020, .018), (.017, .020)], 'rdp', 24, 'rdp'); ring(at(-.275, .052, .0005), X, U, N, [(.033, 0), (.033, .004), (.027, .005)], 'chr', 24); onl(-.20, .030, .22, .030, 'wa'); onl(.08, .040, .135, .036, 'tc', em=.15); blk(.24, .030, .120, .050, .016, 'blk'); plain(at(.255, .048, .0165), X, U, .09, .006, 'hol'); plain(at(.255, .064, .0166), X, U, .09, .004, 'blu', .95)
    # the screen in its hollow
    face_(PR[7], PR[8], 'dgy') if 0 else plain((-.478, PR[7][0], PR[7][1]), X, NZ, .956, PR[7][1] - PR[8][1], c); p0, p1 = PR[8], PR[9]; d = V3(0, p1[0] - p0[0], p1[1] - p0[1]); L = float(np.linalg.norm(d)); U = d / L; N = np.cross(X, U); at = lambda x, t, o=0: V3(x, *(V3(0, *p0) + U * t + N * o)[1:])
    def sheets(holes, sw, div=.09):
        cut = lambda a, b, q: sorted({a, b} | {v for h in holes for v in h[q:q + 2] if a < v < b}); XS, YS = cut(-.478, .478, 0), cut(0, L, 2); [plain(at(a, b), X, U, a2 - a, b2 - b, sw, 0, div) for a, a2 in zip(XS, XS[1:]) for b, b2 in zip(YS, YS[1:]) if not any(h[0] <= (a + a2) / 2 <= h[1] and h[2] <= (b + b2) / 2 <= h[3] for h in holes)]
    def frame(x0, x1, t0, t1, w, o, sw):
        for a, b, e, f in ((x0 - w, x1 + w, t1, t1 + w), (x0 - w, x1 + w, t0 - w, t0), (x0 - w, x0, t0, t1), (x1, x1 + w, t0, t1)): plain(at(a, e, o), X, U, b - a, f - e, sw, 0, .2); plain(at(a, e, 0), X, N, b - a, o, sw); plain(at(a, f, o), X, -N, b - a, o, sw); plain(at(b, e, o), -N, U, o, f - e, sw); plain(at(a, e, 0), N, U, o, f - e, sw)
    def deep(x0, x1, t0, t1, dp, sw): plain(at(x0, t0, 0), -N, U, dp, t1 - t0, sw); plain(at(x1, t0, -dp), N, U, dp, t1 - t0, sw); plain(at(x0, t0, 0), X, -N, x1 - x0, dp, sw); plain(at(x0, t1, -dp), X, N, x1 - x0, dp, sw)
    sx0, sx1, st0, st1 = (-.30, .24, .040, .445) if not B else (-.40, .09, .085, .456); sheets([(sx0, sx1, st0, st1)], 'dgy' if not B else c); deep(sx0, sx1, st0, st1, .020, 'blk'); plain(at(sx0, st0, -.020), X, U, sx1 - sx0, st1 - st0, 'smk'); m = .018; K.pic(at(sx0 + m, st0 + m, -.018), X, U, sx1 - sx0 - 2 * m, st1 - st0 - 2 * m, 'sB' if B else 'sA', .12, .74); frame(sx0, sx1, st0, st1, .012, .006, 'chr'); LIGHTS.append((2, tuple(at(sx0 + m, st0 + m, -.010)), X, tuple(U), sx1 - sx0 - 2 * m, st1 - st0 - 2 * m, 1.1))
    if not B: # the receiver for calling staff, and the hooks for a stick
        K.slab(at(.30, .10, .004), X, U, N, .085, .250, .022, 'black') if 0 else None; bx = at(.305, .08); plain(at(.300, .060, .010), X, U, .125, .33, 'blk', 0, .1); frame(.300, .425, .060, .390, .0, .010, 'blk'); [pad(at(.325, y, .010), X, U, N, .075, .070, .034, 'smk' if 0 else 'blk', .018, .004, None, 1) for y in (.085, .295)]; pad(at(.3425, .140, .016), X, U, N, .040, .170, .026, 'blk', .012, .0, None, 1); tube([tuple(at(.3625, .088, .020)), tuple(at(.355, .050, .032)), tuple(at(.375, .020, .034)), tuple(at(.400, .030, .012))], .0045, 'smk', 6); K.pic(at(.305, .405, .002), X, U, .115, .031, 'tb', 9, .1)
        [pan(0, 0, 0, 0, 0, 'wa') if 0 else None]; K.pic(at(-.455, .30, .0015), X, U, .135, .036, 'tv', 9, .1); K.pic(at(-.455, .12, .0015), X, U, .135, .0184, 'wa', 9); plain(at(-.455, .06, .0015), X, U, .135, .035, 'stl')
    else: # notes and coins stand to the right of the screen
        x = .155; K.pic(at(x, .415, .0015), X, U, .135, .036, 'tm', 9, .15); ring(at(x + .205, .433), X, U, N, [(.034, 0), (.034, .005), (.028, .012), (.020, .013), (.017, .006)], 'chr', 24, 'smk'); plain(at(x + .2015, .415, .0068), X, U, .007, .036, 'hol'); plain(at(x + .262, .427, .001), X, U, .012, .012, 'amb', .95)
        K.pic(at(x, .335, .0015), X, U, .135, .036, 'tn', 9, .15); a = (x, .262, .250, .060); plain(at(a[0], a[1], .020), X, U, a[2], a[3], 'blk', 0, .1); frame(a[0], a[0] + a[2], a[1], a[1] + a[3], 0, .020, 'blk'); plain(at(x + .03, .285, .0205), X, U, .19, .007, 'hol'); plain(at(x + .03, .302, .0206), X, U, .19, .005, 'grn', .95)
        K.pic(at(x, .205, .0015), X, U, .135, .036, 'tv', 9, .15); K.pic(at(x + .01, .050, .006), X, U, .18, .137, 'ic', 9, .5); frame(x + .01, x + .19, .050, .187, .008, .008, 'chr'); ring(at(x + .245, .12), X, U, N, [(.022, 0), (.022, .005), (.018, .008)], 'chr', 20, 'stl')
    # the hood: a lamp under it lights the screen; the words above
    z = PR[10][1]; zi = PR[9][1]; plain((-.478, 1.4551 if not B else 1.4301, zi), X, Z, .956, z - zi, c, 0, .1) if 0 else None; y = PR[9][0]; plain((-.478, y, zi), X, Z, .956, z - zi, c, 0, .1); lamp('stall', (-.36, y - .002, z - .060), X, Z, .72, .016, 7.)
    sheetw(-.478, .478, y, 1.745, z, [(-.43, .43, y + .045, y + .045 + .210)], c, .10); pan(-.43, y + .045, .86, .210, z - .002, 'iB' if B else 'iA', .16, .2); [cbox(*v, z, z + .004, 'chr', 'flrtu', .4) for v in ((-.436, .436, y + .255, y + .261), (-.436, .436, y + .039, y + .045), (-.436, -.430, y + .045, y + .255), (.430, .436, y + .045, y + .255))]
    z2 = PR[12][1]; plain((-.492, 1.745, z), X, Z, .984, z2 - z, c); [cbox(*v, z2 - .02, z2 + .006, 'dgy', 'flrtu', .3) for v in ((-.492, .492, 2.012, 2.03), (-.492, .492, 1.745, 1.763), (-.492, -.474, 1.763, 2.012), (.474, .492, 1.763, 2.012))]; pan(-.474, 1.763, .948, .249, z2, 'hB' if B else 'hA', .62, .2); LIGHTS.append((2, (-.47, 1.765, z2 + .004), X, Y, .94, .24, 1.6))
# ================= lockers: two metres, five columns and the panel =================
def lock():
    K.obj('stall'); ZF = .604; x0, x1, H = -1.0, 1.0, 1.95; y0 = .075; plain((x0, 0, ZF - .045), X, Y, 2., y0, 'blk', 0, .3); S = (.5, .5); tbox('pnt', S, x0, x1, y0, H, 0, ZF - .006, 'lr', .16); tbox('pnt', S, x0, x1, H - .03, H, 0, ZF + .004, 'ft', .25); tbox('pnt', S, x0, x0 + .012, y0, H - .03, ZF - .01, ZF + .004, 'f', .2); tbox('pnt', S, x1 - .012, x1, y0, H - .03, ZF - .01, ZF + .004, 'f', .2); plain((x0 + .012, y0, ZF - .008), X, Y, 1.976, H - .03 - y0, 'hol', 0, .5)
    W_ = (2. - .024 - .30) / 5; cols = [(x0 + .012 + W_ * i + (.30 if i > 2 else 0)) for i in range(5)]; rows = [[.56, .37, .37, 0], [.285] * 6, [.285] * 6, [.84, .5, 0], [.56, .37, .37, 0]]; n = 1; used = {2, 5, 6, 9, 11, 14, 16, 17}; T_ = H - .03 - y0
    for i, x in enumerate(cols):
        R_ = [r for r in rows[i] if r]; k = T_ / sum(R_) if i in (1, 2) else 1.; left = T_ - sum(R_); R_ = [r * k for r in R_] + ([left] if i not in (1, 2) and left > .05 else []); y = y0
        for h in R_:
            door(x + .003, x + W_ - .003, y + .003, y + h - .003, ZF, n, n in used, 'ps' if h < .33 else 'pm' if h < .48 else 'pl'); y += h; n += 1
    # the panel in the middle: a screen, notes, coins, the receipt, and how it is done
    a = cols[2] + W_ + .004; b = a + .292; z = ZF + .008; sheetw(a, b, y0, H - .034, z, [(a + .034, b - .034, 1.255, 1.435)], 'nvb', .12); [plain((xx, y0, zz), dd, Y, .016, H - .034 - y0, 'nvb') for xx, zz, dd in ((a, z - .016, Z), (b, z, NZ))]; well(a + .034, b - .034, 1.255, 1.435, z, z - .018, 'blk', 'smk'); pan(a + .040, 1.262, .212, .166, z - .010, 'sL', .74); [cbox(*v, z, z + .006, 'chr', 'flrtu') for v in ((a + .026, b - .026, 1.435, 1.443), (a + .026, b - .026, 1.247, 1.255), (a + .026, a + .034, 1.255, 1.435), (b - .034, b - .026, 1.255, 1.435))]; LIGHTS.append((2, (a + .04, 1.262, z - .004), X, Y, .21, .165, .55))
    pan(a + .036, 1.475, .220, .400, z + .001, 'lp', .06, .2); pan(a + .030, 1.120, .110, .084, z + .006, 'ic', .5); cbox(a + .024, a + .146, 1.114, 1.210, z, z + .006, 'chr', 'flrtu'); pan(a + .030, 1.120, .110, .084, z + .0065, 'ic', .5); pan(a + .160, 1.178, .105, .028, z + .001, 'tv', .1); ring((a + .212, 1.140, z), X, Y, Z, [(.024, 0), (.024, .004), (.019, .009), (.014, .005)], 'chr', 22, 'smk'); cbox(a + .2095, a + .2145, 1.127, 1.153, z + .0055, z + .006, 'hol', 'f')
    slot(a + .030, 1.030, .130, .040, z, .014, 'blk', 'grn'); pan(a + .172, 1.036, .105, .028, z + .001, 'tn', .1); slot(a + .030, .955, .110, .032, z, .010, 'blk', None); pan(a + .030, .880, .180, .032, z + .001, 'tr', .1); ring((b - .040, .70, z), X, Y, Z, [(.012, 0), (.012, .004), (.009, .005)], 'chr', 14, 'stl')
def door(x0, x1, y0, y1, zf, n, used, price): # the edges cut slantwise, a hollow grip with its latch, number, price, a small lamp
    e = .005; w, h = x1 - x0, y1 - y0; gx0, gx1 = x1 - .078, x1 - .022; gy0 = y1 - .135 if h > .2 else y0 + h / 2 - .05; gy1 = gy0 + .075; S = (.5, .5)
    cut = lambda a, b, p, q: sorted((a, p, q, b)); XS, YS = [x0 + e, gx0, gx1, x1 - e], [y0 + e, gy0, gy1, y1 - e]
    for i in range(3):
        for j in range(3):
            if i == 1 and j == 1: continue
            a, b = XS[i], YS[j]; u = K.at['pnt']; f = lambda X_, Y_: (u[0] + (u[2] - u[0]) * ((X_ - x0) / .5 + .13 * (n % 4)) % 1., 0); U0 = u[0] + (u[2] - u[0]) * min(1, (a - x0) / .62 + .06 * (n % 5)); U1 = u[0] + (u[2] - u[0]) * min(1, (XS[i + 1] - x0) / .62 + .06 * (n % 5)); V0 = u[3] + (u[1] - u[3]) * (b - y0) / .9; V1 = u[3] + (u[1] - u[3]) * (YS[j + 1] - y0) / .9; K.quad((a, b, zf), X, Y, XS[i + 1] - a, YS[j + 1] - b, (U0, V0, U1, V1), SET('pnt'), .15)
    q = .7071; L = e / q; plain((x0, y0 + e, zf - e), (q, 0, q), Y, L, h - 2 * e, 'ivy'); plain((x1 - e, y0 + e, zf), (q, 0, -q), Y, L, h - 2 * e, 'ivy'); plain((x0 + e, y1 - e, zf), X, (0, q, -q), w - 2 * e, L, 'ivy'); plain((x0 + e, y0, zf - e), X, (0, q, q), w - 2 * e, L, 'ivy')
    well(gx0, gx1, gy0, gy1, zf, zf - .016, 'dgy', 'blk', .05); cbox(gx0 + .006, gx1 - .006, gy1 - .030, gy1 - .004, zf - .014, zf + .006, 'chr', 'flrtu'); [cbox(*v, zf, zf + .003, 'chr', 'flrtu') for v in ((gx0 - .005, gx1 + .005, gy1, gy1 + .005), (gx0 - .005, gx1 + .005, gy0 - .005, gy0), (gx0 - .005, gx0, gy0, gy1), (gx1, gx1 + .005, gy0, gy1))]
    pan(x0 + .020, y1 - .052, .066, .033, zf + .0012, 'k%d' % n, .05); pan(x0 + .096, y1 - .049, .068, .027, zf + .0012, price); ring((gx0 + .028, gy1 + .026, zf), X, Y, Z, [(.0095, 0), (.0095, .003), (.0075, .0035)], 'chr', 12); K.quad((gx0 + .0212, gy1 + .0192, zf + .0036), X, Y, .0136, .0136, (*mid('red' if used else 'grn'), *mid('red' if used else 'grn')), SET('grn'), 9, .98)
# ================= benches, 2.4 m: three places, steel, blue leather =================
def sofa():
    K.obj('stall'); Xs = (-.72, 0, .72); tube([(-1.12, .285, .055), (1.12, .285, .055)], .030, 'stl', 10); tube([(-1.12, .285, -.125), (1.12, .285, -.125)], .022, 'stl', 8); [ring((s * 1.12, .285, z), (0, 0, s * -1.), Y, (s, 0, 0), [(r, 0), (r * .8, .006)], 'dgy', 10, 'dgy') for s in (-1, 1) for z, r in ((.055, .030), (-.125, .022))]
    for s in (-1, 1): # the feet: a bar on the floor, a bent leg to the beams
        x = s * .80; cbox(x - .032, x + .032, .012, .030, -.265, .265, 'stl', 'flrtb', .2); [cbox(x - .036, x + .036, 0, .012, z - .03, z + .03, 'blk', 'flrb') for z in (-.225, .225)]; cbox(x - .024, x + .024, .030, .262, -.005, .052, 'stl', 'flrb', .1); tube([(x, .10, -.01), (x, .27, -.12)], .014, 'stl', 8)
    for i, x in enumerate(Xs): # seat and back of every place
        cbox(x - .30, x + .30, .300, .318, -.15, .25, 'blk', 'flru', .2); pad((x - .335, .316, .305), X, (0, .0, -1), Y, .670, .455, .098, 'lnv', .036, .010, 'nvd', part=(0, .02 + .05 * i, 1, .62 + .05 * i), seam=(.5,))
        t = math.radians(8); u = V3(0, math.cos(t), -math.sin(t)); nn = np.cross(X, u); pad(V3(x - .335, .445, -.185), X, u, nn, .670, .405, .060, 'lnv', .030, .012, 'nvd', part=(0, .30, 1, .98), seam=(.5,)); pad(V3(x + .335, .445, -.185), (-1, 0, 0), u, -nn, .670, .405, .012, 'lnv', .010, .0, None, part=(.1, .2, 1, .9), ni=2); [cbox(x + q - .02, x + q + .02, .29, .60, -.205, -.190, 'stl', 'flrbt', .2) for q in (-.2, .2)]
    for x in (-1.085, -.36, .36, 1.085): # arm rests: a flat steel loop with a pad on it
        tube([(x, .285, .045), (x, .52, .205)] if 0 else [(x, .27, .225), (x, .54, .225), *arc((x, .575, .190), .035, 0, 90, Z, Y, 4), *arc((x, .575, -.085), .035, 90, 180, Z, Y, 4), (x, .30, -.120)], .0115, 'chr', 8); pad((x - .024, .618, .165), X, (0, 0, -1), Y, .048, .235, .020, 'blk', .009, .002, None, ni=1)
        cbox(x - .012, x + .012, .270, .294, .06, .225, 'stl', 'lrtu')
# ================= arm chairs of the waiting areas, 3.32 m: four places, brown leather, oak arms with a shelf =================
def wseat():
    K.obj('stall'); [cbox(x - .03, x + .03, 0, .022, -.30, .25, 'dgy', 'flrtb', .3) for x in (-1.6, -.8, 0, .8, 1.6)]; cbox(-1.58, 1.58, .10, .16, -.17, -.11, 'dgy', 'futb', .4); cbox(-1.58, 1.58, .10, .16, .14, .20, 'dgy', 'futb', .4)
    for i in range(4):
        x = -1.2 + .8 * i; cbox(x - .32, x + .32, .16, .30, -.20, .255, 'brd', 'fbu', .2); pad((x - .335, .285, .325), X, (0, 0, -1), Y, .670, .585, .165, 'lbr', .050, .014, 'brd', part=(0, .03 * i, 1, .72 + .03 * i), seam=(.34, .66))
        t = math.radians(9); u = V3(0, math.cos(t), -math.sin(t)); nn = np.cross(X, u); pad(V3(x - .335, .430, -.262), X, u, nn, .670, .395, .090, 'lbr', .045, .014, 'brd', part=(0, .25, 1, .92), seam=(.34, .66)); pad(V3(x - .320, .830, -.322), X, u, nn, .640, .150, .085, 'lbr', .040, .006, 'brd', part=(0, .05, 1, .32), ni=2); pad(V3(x + .335, .17, -.255), (-1, 0, 0), u, -nn, .670, .800, .014, 'lbr', .012, 0, None, part=(0, 0, 1, 1), ni=2)
    for i in range(5): # the arms: two boards of oak on a steel leg, a socket in front of every other one
        x = -1.6 + .8 * i; S = (.6, .3); tbox('oak', S, x - .050, x + .050, .605, .635, -.300, .285, 'flrbtu', .2); tbox('oak', S, x - .020, x + .020, .05, .605, -.235, .215, 'flrb', .16); i % 2 and (pan(x - .040, .0, .0, .0, 0, 'sk') if 0 else K.pic((x - .034, .6362, .245), X, (0, 0, -1), .068, .045, 'sk'))
# ================= the desks along the wall, 3 m: to stand at, with sockets and lamps =================
def wdesk():
    K.obj('stall'); S = (.6, .3); tbox('oak', S, -1.5, 1.5, 1.010, 1.050, .02, .500, 'flrtu', .16); [plain((-1.5, 1.010 + .040 - .006 if 0 else 1.0099, .5), X, Y, .0, .0, 'oke') if 0 else None]; [(cbox(x - .025, x + .025, 0, 1.01, .40, .45, 'dgy', 'flrb', .2), cbox(x - .025, x + .025, 0, .03, .02, .45, 'dgy', 'lrtf'), cbox(x - .025, x + .025, .95, 1.01, .02, .40, 'dgy', 'lru', .2)) for x in (-1.44, 0, 1.44)]; cbox(-1.44, 1.44, .17, .20, .19, .225, 'stl', 'fbtu', .3); tiled('oak', S, (-1.47, .32, .030), X, Y, 2.94, .69, .2)
    tiled('fel', (.5, .5), (-1.47, 1.05, .045), X, Y, 2.94, .40, .14); cbox(-1.49, 1.49, 1.45, 1.475, .0, .050, 'dgy', 'flrt', .3); cbox(-1.49, 1.49, 1.475, 1.500, .03, .17, 'dgy', 'flrtb', .3); lamp('stall', (-1.40, 1.4745, .085), X, Z, 2.80, .026, 46.)
    for x in (-1.0, 0, 1.0): cbox(x - .050, x + .050, 1.105, 1.172, .045, .053, 'wht', 'flrtu'); K.pic((x - .048, 1.107, .0535), X, Y, .096, .064, 'sk'); [tiled('fel', (.5, .5), (x + .5 + s * .009, 1.05, .40 if s > 0 else .045), (0, 0, -s), Y, .355, .36, .14) for s in (1, -1)] if x < .9 else None; x < .9 and (cbox(x + .491, x + .509, 1.05, 1.41, .395, .405, 'dgy', 'f'), cbox(x + .491, x + .509, 1.41, 1.418, .045, .405, 'dgy', 'flrt')); tube([(x - .30, .88, .49), (x - .30, .855, .515), (x - .30, .875, .535)], .005, 'chr', 6) if 0 else None
# ================= the counter with staff between the gates: 3 x 2.4 m, glass on both long sides =================
def office():
    K.obj('stall'); W_, D_ = 1.5, 1.2; S = (.6, .3)
    for s in (1, -1):
        ux = V3(s, 0, 0); zc = s * D_; A = lambda x, y, o=0: V3(s * x, y, zc + s * o); un = V3(0, 0, s); q = lambda x, y, w, h, sw, o=0, em=0, div=.16: plain(A(x, y, o), ux, Y, w, h, sw, em, div)
        plain(A(-W_, 0, -.05), ux, Y, 3., .10, 'blk', 0, .3); tiled('oak', S, A(-W_, .10), ux, Y, 3., .84, .14); [q(x - .004, .10, .008, .84, 'hol', .0008) for x in (-.75, 0, .75)]; q(-W_, .30, 3., .014, 'chr', .002) # the front below
        for a, b, y0, y1 in ((-W_, -W_ + .05, .94, 2.14), (W_ - .05, W_, .94, 2.14), (-.525, -.485, 1.06, 2.14), (.485, .525, 1.06, 2.14)): plain(A(a, y0, .004), ux, Y, b - a, y1 - y0, 'stl', 0, .2); [plain(A(x, y0, o), un * k, Y, .05, y1 - y0, 'stl', 0, .2) for x, o, k in ((b, .004, -1), (a, -.046, 1))]
        # the top one leans on, its edge of steel, and the board inside
        t0, t1 = -.34, .135; tiled('gra', (.5, .5), A(-W_ - .0, 1.030, t1), ux, -un, 3., t1 - t0, .12); plain(A(-W_, .990, t1), ux, Y, 3., .040, 'stl', 0, .2); plain(A(-W_, .990, 0), ux, un, 3., t1, 'stl', 0, .2); [plain(A(s2 * W_, .990, t1 if s2 > 0 else 0), un * -s2, Y, t1, .04, 'stl') for s2 in (1, -1)]; plain(A(-W_, .94, 0), ux, Y, 3., .05, 'stl', 0, .2)
        # glass in three panes, open below for papers, a round hole of steel for speaking
        K.obj('glass'); [K.quad(A(a, 1.13, -.02), ux, Y, b - a, 1.01, (0, 0, 1, 1), 0, 9) for a, b in ((-1.45, -.525), (-.485, .485), (.525, 1.45))]; K.obj('stall'); [plain(A(a, 1.120, -.012), ux, Y, b - a, .012, 'chr', 0, .3) for a, b in ((-1.45, -.525), (-.485, .485), (.525, 1.45))]; [ring(A(x, 1.42, -.018), ux, Y, un, [(.078, 0), (.078, .010), (.064, .012), (.060, .004)], 'chr', 26, 'smk') for x in (-.98, .0, .98)]
        # the lit board over it
        cz = .03; plain(A(-W_, 2.14, cz), ux, Y, 3., .46, 'dgy', 0, .2); plain(A(-W_, 2.14, -.30), ux, un, 3., .30 + cz, 'dgy', 0, .2); [plain(A(s2 * W_, 2.14, cz if s2 > 0 else 0), un * -s2, Y, cz, .46, 'dgy') for s2 in (1, -1)]; K.pic(A(-1.42, 2.19, cz + .002), ux, Y, 2.48, .359, 'of', .25, .62); K.pic(A(1.10, 2.19, cz + .002), ux, Y, .36, .359, 'n1' if 0 else 'of2', .3, .5, part=(0, 0, .0001, .0001)) if 0 else None; q(1.085, 2.19, .345, .359, 'amb', cz + .002, .30); K.pic(A(1.085, 2.19, cz + .0035), ux, Y, .345, .359 * .99, 'n0', 9, .45, part=(0, 0, 1, .999)); [plain(A(a, y, cz + .006), ux, Y, b - a, .010, 'chr') for a, b, y in ((-1.43, 1.44, 2.18), (-1.43, 1.44, 2.549))]
        LIGHTS.append((2, tuple(A(-1.40, 2.20, cz + .008)), tuple(ux), (0, 1, 0), 2.84, .34, 3.)); [K.pic(A(x, 1.66, -.0190 + .003), ux, Y, .30, .2114, n, 9) for x, n in ((-1.40, 'n1'), (1.10, 'n2'))]
        # inside, seen through the glass: screens, a telephone, trays of papers
        for x in (-.98, .30): cbox(*sorted((s * (x - .17), s * (x + .17))), 1.16, 1.40, *sorted((zc - s * .30, zc - s * .27)), 'blk', 'flrtbu'); K.pic(A(x + .155, 1.175, -.301), -ux, Y, .31, .21, 'mo', 9, .7); cbox(*sorted((s * (x - .02), s * (x + .02))), 1.03, 1.17, *sorted((zc - s * .29, zc - s * .275)), 'blk', 'flrb'); cbox(*sorted((s * (x - .09), s * (x + .09))), 1.03, 1.042, *sorted((zc - s * .34, zc - s * .20)), 'blk', 'flrtb')
        for x, w, h in ((-.55, .23, .05), (.72, .23, .09), (1.12, .20, .06)): cbox(*sorted((s * (x - w / 2), s * (x + w / 2))), 1.03, 1.03 + h, *sorted((zc - s * .33, zc - s * .05)), 'dgy', 'flrb'); plain(A(x - w / 2 + .012, 1.031 + h, -.065), ux, -un, w - .024, .25, 'wht')
    # the short walls inside and out, the roof, a lamp, shelves with files between the two desks
    for s in (1, -1): a = (s * W_, 0, D_ if s > 0 else -D_); u = NZ if s > 0 else Z; tiled('oak', S, V3(*a) + V3(0, .10, 0), u, Y, 2.4, .84, .15); plain(V3(*a) + V3(0, .94, 0), u, Y, 2.4, 1.20, 'ivy', 0, .14); plain(V3(*a) + V3(0, 2.14, 0), u, Y, 2.4, .46, 'dgy', 0, .2); plain(V3(*a), u, Y, 2.4, .10, 'blk'); b = V3(s * (W_ - .05), .0, -D_ if s > 0 else D_); plain(b, -V3(*u), Y, 2.4, 2.14, 'ivy', 0, .16)
    for s in (1, -1): # door to get in, on the outside of both ends
        a = V3(s * (W_ + .002), .10, .42 if s > 0 else -.42); u = V3(0, 0, -s); nn = V3(s, 0, 0); plain(a, u, Y, .84, 2.0, 'mA', 0, .14); [plain(a + u * o + nn * .001 + V3(0, y, 0), u, Y, w, h, 'hol') for o, y, w, h in ((0, 0, .005, 2.), (.835, 0, .005, 2.), (0, 1.995, .84, .005))]; tube([tuple(a + u * .76 + V3(0, .90, 0) + nn * .03), tuple(a + u * .66 + V3(0, .90, 0) + nn * .03)], .009, 'chr', 8); ring(a + u * .76 + V3(0, .90, 0), u, Y, nn, [(.026, 0), (.026, .006), (.010, .008), (.010, .03)], 'chr', 16); K.pic(a + u * .30 + V3(0, 1.40, 0) + nn * .002, u, Y, .24, .0347, 'of2', 9)
    plain((-W_, 2.60, D_), X, NZ, 3., 2.4, 'dgy', 0, .4); plain((-W_ + .05, 2.139, -D_), X, Z, 2.9, 2.4, 'wht', 0, .3); [lamp('stall', (x - .55, 2.1365, -.10), X, Z, 1.1, .20, 60.) for x in (-.7, .7)]; tiled('fel', (.5, .5), (-W_, .012, D_), X, NZ, 3., 2.4, .3)
    tbox('oak', S, -.62, .62, 0, 1.52, -.17, .17, 'flrbt', .2)
    for s in (1, -1):
        for y in (.98, 1.25): plain((-s * .59, y, s * .172), (s, 0, 0), Y, 1.18, .235, 'brd', 0, .2); [K.pic((-s * (.57 - .385 * i), y + .004, s * .1735), (s, 0, 0), Y, .375, .215, 'bi') for i in range(3)]
    for s, x in ((1, -.55), (-1, .55)): # chairs for the staff
        zc = s * .62; cbox(x - .03, x + .03, .10, .46, zc - .03, zc + .03, 'dgy', 'flrb'); pad((x - .22, .46, zc + .22), X, NZ, Y, .44, .44, .06, 'lnv', .025, .006, None, ni=2); [pad((x - .19 * k, .62, zc - s * .22), (k, 0, 0), Y, (0, 0, k), .38, .42, .03, 'lnv', .018, .003, None, ni=2) for k in (1, -1)]; [tube([(x, .10, zc), (x + .24 * math.cos(t), .05, zc + .24 * math.sin(t))], .014, 'dgy', 6) for t in np.arange(5) * 1.2566]
# ================= the clock people meet at =================
def clock():
    K.obj('stall'); P = lambda p, h, sw, n=8, o=0.: [(p * math.cos(t), h, p * math.sin(t)) for t in np.arange(n + 1) * -2 * math.pi / n + math.pi / n]
    def drum(r0, y0, r1, y1, sw, n=8, em=0, flat=True): # many-sided or round
        A, B_ = P(r0, y0, sw, n), P(r1, y1, sw, n); d = np.array((y1 - y0, r0 - r1)); d = d / np.linalg.norm(d)
        if flat:
            for i in range(n):
                a, b, c, e = (V3(*v) for v in (A[i], A[i + 1], B_[i + 1], B_[i])); w = np.linalg.norm(b - a); ux = (b - a) / max(w, 1e-9); uy = e - a; nn = np.cross(ux, uy); nn /= np.linalg.norm(nn)
                if sw in ('gra',): u = K.at[sw]; k = .5; m = max(1, math.ceil((y1 - y0) / .12)); T = np.linspace(0, 1, m + 1); K.grid([[a + (e - a) * t, a + (e - a) * t + ((b - a) * (1 - t) + (c - e) * t) * .5, b + (c - b) * t] for t in T], [[nn] * 3 for t in T], [[(u[0] + (u[2] - u[0]) * (.5 + (x - .5) * min(1, w / k)), u[3] + (u[1] - u[3]) * t * min(1, max(.1, (y1 - y0) / k))) for x in (0, .5, 1)] for t in T], SET(sw))
                else: m = mid(sw); K.grid([[a, b], [e, c]], [[nn] * 2] * 2, [[m] * 2] * 2, SET(sw), em)
        else: m = mid(sw); k = max(1, math.ceil(abs(y1 - y0) / .16)); T = np.linspace(0, 1, k + 1); K.grid([P(r0 + (r1 - r0) * t, y0 + (y1 - y0) * t, sw, n) for t in T], [[(d[0] * v[0] / max(r0, r1, 1e-6), d[1], d[0] * v[2] / max(r0, r1, 1e-6)) for v in P(max(r0, r1), 0, sw, n)]] * (k + 1), [[m] * (n + 1)] * (k + 1), SET(sw), em)
    drum(.56, 0, .56, .05, 'blk'); drum(.585, .05, .585, .33, 'gra'); drum(.585, .33, .565, .35, 'gra'); drum(.565, .35, .24, .351, 'gra'); [drum(.245, .351, .245, .385, 'chr', 30, 0, False), drum(.245, .385, .19, .41, 'chr', 30, 0, False)]
    n = 16 # the shaft: sixteen hollows, as in a fluted column
    q = np.linspace(0, 2 * math.pi, n * 4 + 1)[::-1]; rr_ = [.170 - .012 * abs(math.sin(t * n / 2)) ** .8 for t in q]; T = np.linspace(.40, 2.20, 13); dr = np.gradient(np.array(rr_), q); m = mid('stl'); N = []
    for t, r, g in zip(q, rr_, dr): v = V3(r * math.cos(t) + g * math.sin(t), 0, r * math.sin(t) - g * math.cos(t)); N.append(tuple(v / np.linalg.norm(v)))
    K.grid([[(r * math.cos(t), y, r * math.sin(t)) for t, r in zip(q, rr_)] for y in T], [N] * 13, [[m] * len(q)] * 13, SET('stl')); [drum(a, y0, b, y1, 'chr', 30, 0, False) for a, y0, b, y1 in ((.185, 1.28, .185, 1.31), (.17, 1.27, .185, 1.28), (.185, 1.31, .17, 1.32), (.17, 2.14, .26, 2.235), (.26, 2.235, .26, 2.255))]
    # the head: a cube of brushed steel, its edges cut, a round lit face on every side
    H0, H1, h, e = 2.25, 3.05, .40, .05; plain((-h, H1, h), X, NZ, 2 * h, 2 * h, 'stl', 0, .2); plain((-h, H0, -h), X, Z, 2 * h, 2 * h, 'stl', 0, .2); cy = (H0 + H1) / 2
    for k in range(4):
        c, s = [(1, 0), (0, -1), (-1, 0), (0, 1)][k]; ux = V3(c, 0, s); un = V3(-s, 0, c); a = lambda x, y, o=0: ux * x + un * (h + o) + V3(0, y, 0); W2 = h - e
        # steel round the ring: the square less a circle
        m = mid('stl'); t = np.linspace(0, 2 * math.pi, 41); R0 = .325; sq = lambda g: (lambda u, v: (u / max(abs(u), abs(v)), v / max(abs(u), abs(v))))(math.cos(g), math.sin(g)); K.grid([[a(R0 * math.cos(g), cy + R0 * math.sin(g)) for g in t], [a(W2 * sq(g)[0], cy + (.40) * sq(g)[1]) for g in t]][::-1], [[un] * 41] * 2, [[m] * 41] * 2, SET('stl')); plain(a(W2, H0), (ux * .7071 - un * .7071), Y, e / .7071, H1 - H0, 'chr', 0, .2)
        ring(a(0, cy), ux, Y, un, [(.345, 0), (.345, .018), (.335, .026), (.318, .026), (.308, .004)], 'chr', 40); u = K.at['dl']; G = [[a(r * math.cos(g), cy + r * math.sin(g), .004) for g in t] for r in (.308, .15, .0001)]; K.grid(G, [[un] * 41] * 3, [[((u[0] + u[2]) / 2 + (u[2] - u[0]) * .5 * .985 * r / .308 * math.cos(g), (u[1] + u[3]) / 2 - (u[3] - u[1]) * .5 * .985 * r / .308 * math.sin(g)) for g in t] for r in (.308, .15, .0001)], SET('dl'), .55); LIGHTS.append((2, tuple(a(-.20, cy - .20, .012)), tuple(ux), (0, 1, 0), .40, .40, 1.5)); q0 = a(0, cy, .012); ring(q0, ux, Y, un, [(.014, 0), (.014, .016), (.009, .019)], 'blk', 14, 'blk')
# ================= on the walls =================
def map_():
    K.obj('stall'); x0, x1, y0, y1 = -.90, .90, .62, 2.05; K.pic((x0 + .03, y0 + .03, .050), X, Y, x1 - x0 - .06, y1 - y0 - .06, 'mp', .2, .42); [cbox(*v, 0, .066, 'stl', 'flrtu', .2) for v in ((x0, x1, y1 - .03, y1), (x0, x1, y0, y0 + .03), (x0, x0 + .03, y0 + .03, y1 - .03), (x1 - .03, x1, y0 + .03, y1 - .03))]; K.obj('glass'); K.quad((x0 + .03, y0 + .03, .056), X, Y, x1 - x0 - .06, y1 - y0 - .06, (0, 0, 1, 1), 0, 9); K.obj('stall'); cbox(x0 + .02, x1 - .02, y1, y1 + .035, .02, .10, 'dgy', 'flrt', .2); lamp('stall', (x0 + .06, y1 + .001 - .002, .072), X, Z, x1 - x0 - .12, .020, 9.)
    cbox(-.30, .30, .80 - .24, .82 - .24, 0, .02, 'dgy', 'flrtu') if 0 else None
def aed():
    K.obj('stall'); x0, x1, y0, y1, D_ = -.215, .215, .86, 1.62, .165; sheetw(x0, x1, y0, y1, D_, [(x0 + .035, x1 - .035, y0 + .130, y1 - .250)], 'wht', .1); [plain((xx, y0, zz), dd, Y, D_, y1 - y0, 'wht', 0, .12) for xx, zz, dd in ((x0, 0, Z), (x1, D_, NZ))]; plain((x0, y1, D_), X, NZ, x1 - x0, D_, 'wht', 0, .15); plain((x0, y0, 0), X, Z, x1 - x0, D_, 'wht', 0, .15); pan(x0 + .004, y1 - .204, x1 - x0 - .008, .195, D_ + .0012, 'ah', .38); pan(x0 + .010, y0 + .012, x1 - x0 - .02, .1025, D_ + .0012, 'at', .04)
    a, b, c, d = x0 + .035, x1 - .035, y0 + .130, y1 - .250; well(a, b, c, d, D_, .015, 'wht', 'wht', .08); lamp('stall', (a + .02, d - .002, .10), X, Z, b - a - .04, .012, 5.); cbox(a + .02, b - .02, c + .012, c + .26, .04, .125, 'rdp', 'flrt', .1) if 0 else None; pad((a + .025, c + .004, .035), X, Y, Z, b - a - .05, .262, .085, 'amb' if 0 else 'au', .022, .004, None, ni=2); tube([(a + .12, c + .262, .078), (a + .125, c + .300, .078), (a + .145, c + .312, .078), (b - .145, c + .312, .078), (b - .125, c + .300, .078), (b - .12, c + .262, .078)], .010, 'blk', 8); [cbox(*v, D_, D_ + .010, 'chr', 'flrtu') for v in ((a - .012, b + .012, d, d + .012), (a - .012, b + .012, c - .012, c), (a - .012, a, c, d), (b, b + .012, c, d))]; cbox(b + .002, b + .014, (c + d) / 2 - .045, (c + d) / 2 + .045, D_ + .010, D_ + .024, 'chr', 'flrtu'); K.obj('glass'); K.quad((a, c, D_ + .004), X, Y, b - a, d - c, (0, 0, 1, 1), 0, 9); K.obj('stall')
    knob(0, y1 + .05, .03, [(.030, 0), (.030, .018), (.022, .034), (.010, .040)], 'rdp', 18, 'rdp') if 0 else None; cbox(-.05, .05, y1, y1 + .012, .03, .13, 'dgy', 'flrt'); turn([(.040, 0), (.040, .020), (.030, .045), (.012, .056)], 0, y1 + .012, .08, 0, 'red', 20)
def hyd():
    K.obj('stall'); x0, x1, y0, y1, D_ = -.39, .39, .12, 1.48, .052; [cbox(*v, 0, D_, 'stl', 'flrtu', .2) for v in ((x0, x1, y1 - .025, y1), (x0, x1, y0, y0 + .025), (x0, x0 + .025, y0 + .025, y1 - .025), (x1 - .025, x1, y0 + .025, y1 - .025))]; tiled('pnt', (.5, .5), (x0 + .025, y0 + .025, D_ - .012), X, Y, x1 - x0 - .05, .985, .14); tiled('pnt', (.5, .5), (x0 + .025, y0 + 1.016, D_ - .012), X, Y, x1 - x0 - .05, y1 - .025 - y0 - 1.016, .14); plain((x0 + .025, y0 + 1.010, D_ - .014), X, Y, x1 - x0 - .05, .006, 'hol'); pan(-.27, .78, .54, .1705, D_ - .0108, 'hy')
    ring((-.18, y1 - .17, D_ - .012), X, Y, Z, [(.062, 0), (.062, .010), (.052, .030), (.030, .046), (.008, .052)], 'red', 26, 'red'); ring((-.18, y1 - .17, D_ - .012), X, Y, Z, [(.075, 0), (.075, .006), (.062, .008)], 'chr', 26); pan(.10, y1 - .255, .12, .154, D_ - .0108, 'hb'); ring((.16, y1 - .172, D_ - .010), X, Y, Z, [(.030, 0), (.030, .006), (.026, .008)], 'rdp', 20, 'smk'); cbox(x1 - .075, x1 - .045, .60, .74, D_ - .012, D_ + .004, 'chr', 'flrtu'); cbox(x1 - .067, x1 - .053, .62, .72, D_ + .004, D_ + .0045, 'hol', 'f')
def bins_(): # the bins of vend.py, standing free: x from -.58 to .58, moved to the middle; the older ones are .75 each way
    o = K.obj('stall').o; n = len(o['p']); bins(); q = o['p']; o['p'] = q[:n] + [((p[0] - 1.75) * 1.25, p[1], p[2] * .82 + .002) for p in q[n:]]; w = 1.45; plain((.731, .05, -.246), NX, Y, 1.462, .948, 'stl', 0, .2)
# ================= a ticket gate: one cabinet; you pass along z, so it is .28 wide and 1.9 long, the flaps come out at z = 0 =================
def gate():
    K.obj('stall'); L_ = .90; W2 = .135; RIM = [(W2, L_), (.131, .922), (.118, .938), (.098, .947), (.075, .95)]; RIM = RIM + [(-x, z) for x, z in RIM[::-1]]
    cbox(-.120, .120, 0, .075, -.93, .93, 'blk', 'flrb', .25)
    for s in (1, -1):
        uz = V3(0, 0, -s); q = lambda y0, y1, sw, x=W2, em=0, a=-L_, b=L_, div=.15: plain(V3(s * x, y0, -a if s > 0 else a), uz, Y, b - a, y1 - y0, sw, em, div)
        q(.075, .585, 'mA'); q(.585, .600, 'nvb'); q(.600, .705, 'smk', .1325); q(.705, .945, 'mA'); [plain(V3(s * .1325 if k > 0 else s * W2, y, L_ * s), uz, (s * k, 0, 0), 2 * L_, .0025, 'mA', 0, .4) for y, k in ((.6, 1), (.705, 1))]
        for (x0, y0), (x1, y1) in zip([(W2, .945), (.132, .965), (.120, .982)], [(.132, .965), (.120, .982), (.100, .990)]): d = V3(s * (x1 - x0), y1 - y0, 0); n = float(np.linalg.norm(d)); plain(V3(s * x0, y0, L_ * s), uz, d / n, 2 * L_, n, 'mA', 0, .3)
        for z in (-.62, .62): plain(V3(s * (W2 + .0006), .075, (z + .002) if s > 0 else z - .002), uz, Y, .004, .51, 'hol') # doors for whoever mends it
        [plain(V3(s * .1330, .645, s * (z + .008)), uz, Y, .016, .016, 'hol') for z in np.linspace(-.80, .80, 11) if abs(z) > .1] # eyes that see who passes
        plain(V3(s * .1358, .385, s * .030), uz, Y, .060, .490, 'blk', 0, .2); plain(V3(s * .1362, .40, s * .016), uz, Y, .032, .46, 'hol') # where a flap slides out
    plain((-.100, .990, L_), X, NZ, .200, 2 * L_, 'mA', 0, .12)
    for e in (1, -1): # both ends: black glass bent round the corners, an arrow in it, a cap on top
        P_r = [(x * e, z * e) for x, z in RIM]; N = [V3(x, 0, (z - L_) * 2.7) for x, z in RIM]; N[0] = V3(1, 0, .2); N[-1] = V3(-1, 0, .2); N[4] = V3(.15, 0, 1); N[5] = V3(-.15, 0, 1); N = [tuple(v * V3(e, 0, e) / np.linalg.norm(v)) for v in N]; m = mid('smk'); YS = (.075, .28, .50, .72, .945)
        K.grid([[(x, y, z) for x, z in P_r][::-1] for y in YS], [N[::-1]] * 5, [[m] * 10] * 5, SET('smk')); m2 = mid('mA'); rg = lambda k: [(x * k, e * (L_ + (abs(z) - L_) * k)) for x, z in P_r]; nr = lambda y: [tuple(V3(n[0], y, n[2]) / np.linalg.norm(V3(n[0], y, n[2]))) for n in N[::-1]]; K.grid([[(x, y, z) for x, z in rg(k)][::-1] for k, y in ((1, .945), (.978, .965), (.889, .982), (.741, .990), (.05, .990))], [nr(.1), nr(.45), nr(1.3), [(0, 1, 0)] * 10, [(0, 1, 0)] * 10], [[m2] * 10] * 5, SET('mA'))
        ux = V3(e, 0, 0); K.pic((-.074 * e, .715, .9512 * e), ux, Y, .148, .192, 'ga', 9, .8); LIGHTS.append((2, (-.05 * e, .74, .956 * e), tuple(ux), (0, 1, 0), .10, .13, .5)); [plain((xx * e, .705, .9510 * e), ux, Y, w, .212, 'chr') for xx, w in ((-.0775, .003), (.0745, .003))]
        # on top, from the end inward: the mouth for tickets, the plate for cards (raised, leaning to you), the small screen
        uz = V3(0, 0, -e); A = lambda x, y, z: V3(x * e, y, z * e); up = V3(0, 1, 0)
        cbox(*sorted((-.052 * e, .052 * e)), .990, 1.006, *sorted((.800 * e, .885 * e)), 'smk', 'flrtb'); plain(A(-.040, 1.0064, .858), ux, uz, .080, .006, 'hol'); plain(A(-.040, 1.0065, .874), ux, uz, .080, .005, 'grn', .95)
        a, b = A(-.092, .9915, .770), A(-.092, 1.016, .560); u = b - a; n = float(np.linalg.norm(u)); u = u / n; nn = np.cross(ux, u); pad(a, ux, u, nn, .184, n, .012, 'chr', .010, 0, None, 1, ni=1); K.pic(a + nn * .0126 + ux * .007 + u * .007, ux, u, .170, n - .014, 'gt', .12, .62); LIGHTS.append((2, tuple(a + nn * .016 + ux * .01), tuple(ux), tuple(u), .16, .19, .35)); plain(A(-.092, .990, .560), ux, uz, .184, .001, 'mA'); K.grid([[A(-.090, .990, .5595), A(.090, .990, .5595)][::-1], [A(-.090, 1.018, .5595), A(.090, 1.018, .5595)][::-1]], [[tuple(uz)] * 2] * 2, [[mid('chr')] * 2] * 2, SET('chr')); [K.grid([[A(s * .0925, .990, .772), A(s * .0925, .990, .560)][::s * 1], [A(s * .0925, 1.0, .772), A(s * .0925, 1.024, .560)][::s * 1]], [[tuple(ux * s)] * 2] * 2, [[mid('chr')] * 2] * 2, SET('chr')) for s in (1, -1)]
        cbox(*sorted((-.098 * e, .098 * e)), .990, .9965, *sorted((.300 * e, .440 * e)), 'smk', 'flrtb'); K.pic(A(-.090, .9968, .432), ux, uz, .180, .110, 'gd', 9, .78)
        cbox(*sorted((-.045 * e, .045 * e)), .990, 1.002, *sorted((.10 * e, .17 * e)), 'smk', 'flrtb'); plain(A(-.035, 1.0024, .145), ux, uz, .070, .006, 'hol')
# ================= frames for posters on the walls, the picture itself is the page's (platform/posters.webp, prints.webp) =================
def frame_(w, h, y, b, t, zp, sw='stl'): # w, h outside, y its foot, b how wide the rim is, t how deep, zp where the picture lies
    K.obj('stall'); w2 = w / 2; c = min(.008, t * .3)
    for x, y0, ux, L in ((-w2, y, V3(1, 0, 0), w), (w2, y, V3(0, 1, 0), h), (w2, y + h, V3(-1, 0, 0), w), (-w2, y + h, V3(0, -1, 0), h)): # four mitred bars: outside, edge, face, inside
        p = V3(x, y0, 0); un = np.cross(V3(0, 0, 1), ux); z = V3(0, 0, 1); pr = [(0, 0), (0, t - c), (c, t), (b - .004, t), (b, t - .003), (b, zp)]
        for (i0, z0), (i1, z1) in zip(pr, pr[1:]):
            A_, B_, C_, D_ = p + ux * i0 + un * i0 + z * z0, p + ux * (L - i0) + un * i0 + z * z0, p + ux * (L - i1) + un * i1 + z * z1, p + ux * i1 + un * i1 + z * z1; nn = np.cross(ux, un * (i1 - i0) + z * (z1 - z0)); nn = nn / np.linalg.norm(nn); n = max(1, math.ceil(L / .2)); g = lambda P, Q: [tuple(P + (Q - P) * k / n) for k in range(n + 1)]; m = mid(sw); K.grid([g(A_, B_), g(D_, C_)], [[tuple(nn)] * (n + 1)] * 2, [[m] * (n + 1)] * 2, SET(sw))
    plain((-w2 + b, y + b, zp - .0015), X, Y, w - 2 * b, h - 2 * b, 'lgt', 0, .3); [ring((s * (w2 - .035), y + b * .5, t), X, Y, Z, [(.0075, 0), (.0075, .002), (.005, .003)], 'chr', 10, 'hol') for s in (-1, 1)]
# ================= what hangs under the ceiling: a loudspeaker, a line for air, a smoke detector, a sprinkler, a camera =================
def ceil_():
    K.obj('stall'); H_ = 3.2; D_ = V3(0, -1, 0); at = lambda x, z: (x, H_, z); R_ = lambda x, z, P, sw, n=24, face=None: ring(at(x, z), X, Z, D_, P, sw, n, face)
    R_(-1.35, 0, [(.112, 0), (.112, .006), (.100, .010), (.094, .006)], 'wht', 28, 'dgy'); [R_(-1.35, 0, [(r, .0062), (r - .007, .0062)], 'hol', 28) for r in (.084, .066, .048, .030)]
    R_(.15, .25, [(.055, 0), (.055, .012), (.050, .016), (.040, .018), (.036, .034), (.026, .042)], 'wht', 22, 'wht'); R_(.15, .25, [(.0395, .0185), (.037, .0300)], 'dgy', 22); plain((.185, H_ - .0166, .245), X, Z, .006, .006, 'red', .6)
    R_(1.35, .1, [(.034, 0), (.034, .004), (.022, .007)], 'chr', 18, 'wht'); R_(1.35, .1, [(.009, .004), (.009, .030)], 'chr', 10); R_(1.35, .1, [(.018, .030), (.018, .032)], 'chr', 14, 'chr')
    R_(.95, -1.25, [(.078, 0), (.078, .020), (.070, .028), (.062, .030)], 'wht', 26); R_(.95, -1.25, [(.060 * math.cos(a), .028 + .050 * math.sin(a)) for a in np.linspace(0, 1.5, 7)], 'smk', 26, 'smk')
    for x0 in (-.75,): # the air: a long frame with three dark slots
        x1, z0, z1 = x0 + 1.5, -.62, -.48; cbox(x0, x1, H_ - .010, H_, z0, z1, 'wht', 'flrbu', .2); [plain((x0 + .02, H_ - .0104, z0 + .018 + .038 * i), X, Z, 1.46, .022, 'hol', 0, .5) for i in range(3)]
# ================= what stands about in the hall: a lit picture on a stand, a sign for a wet floor, a fire extinguisher, posts with a belt, a rack of leaflets =================
def dsg(): # both faces alike; the page's own pictures lie in them at z = +-.0675
    K.obj('stall'); w2, y0, y1, d = .41, .035, 1.96, .062; cbox(-.36, .36, 0, .018, -.26, .26, 'stl', 'flrt', .15); cbox(-.30, .30, .018, y0, -.10, .10, 'dgy', 'flrt', .15)
    for x in (-1, 1): plain((x * w2, y0, d if x > 0 else -d), (0, 0, -x), Y, 2 * d, y1 - y0, 'dgy', 0, .2); cbox(*sorted((x * w2, x * (w2 - .006))), y0, y1, d, d + .003, 'chr', 'flr', .3); cbox(*sorted((x * w2, x * (w2 - .006))), y0, y1, -d - .003, -d, 'chr', 'blr', .3)
    plain((-w2, y1, d), X, NZ, 2 * w2, 2 * d, 'dgy', 0, .2)
    for s in (1, -1):
        ux = V3(s, 0, 0); a = lambda x, y: V3(x * s, y, d * s)
        for x0, x1, a0, a1 in ((-w2, w2, 1.86, y1), (-w2, w2, y0, .545), (-w2, -.36, .545, 1.86), (.36, w2, .545, 1.86)): plain(a(x0, a0), ux, Y, x1 - x0, a1 - a0, 'smk', 0, .12)
        plain(a(-.36, .545) - V3(0, 0, .004 * s), ux, Y, .72, 1.315, 'lgt', .5, .2); [plain(a(-.25, .10 + .026 * i) + V3(0, 0, .0008 * s), ux, Y, .50, .010, 'hol', 0, .5) for i in range(6)]; plain(a(-.012, 1.905) + V3(0, 0, .0008 * s), ux, Y, .024, .012, 'blu', .6); LIGHTS.append((2, tuple(a(-.34, .56) + V3(0, 0, .02 * s)), tuple(ux), (0, 1, 0), .68, 1.28, 5.))
def wet():
    K.obj('stall'); h, t, W2 = .63, .012, .155; L = math.hypot(h, .14)
    for s in (1, -1):
        ux = V3(s, 0, 0); up = V3(0, h, -.14 * s) / L; n = np.cross(ux, up); a = V3(-W2 * s, .012, .165 * s); K.pic(a + n * t, ux, up, 2 * W2, L - .03, 'wt', .1); b = a + ux * 2 * W2; plain(a + up * 0, V3(*n), up, t, L - .03, 'ylw', 0, .3); plain(b + n * t, -V3(*n), up, t, L - .03, 'ylw', 0, .3); plain(b, -ux, up, 2 * W2, L - .03, 'ylw', 0, .15); plain(a + up * (L - .03) + n * t, ux, -n, 2 * W2, t, 'ylw', 0, .3); [cbox(x - .02, x + .02, 0, .014, *sorted((.155 * s, .182 * s)), 'blk', 'flrtb') for x in (-.12, .12)]
    tube([(-.07, h - .012, 0), (-.07, h + .026, 0), (-.055, h + .038, 0), (.055, h + .038, 0), (.07, h + .026, 0), (.07, h - .012, 0)], .0085, 'ylw', 8)
def ext():
    K.obj('stall'); cbox(-.14, .14, 0, .030, -.12, .14, 'rdp', 'flrtb', .15); cbox(-.14, .14, .030, .86, -.12, -.105, 'rdp', 'flrt', .15); pan(-.108, .590, .216, .27, -.1046, 'ex', .05)
    turn([(.072, 0), (.078, .010), (.078, .385), (.072, .420), (.050, .452), (.026, .466), (.024, .500)], 0, .032, .02, 0, 'red', 28); turn([(.0790, .110), (.0790, .255)], 0, .032, .02, 0, 'wht', 28); cbox(-.014, .014, .530, .560, -.015, .050, 'dgy', 'flrt'); cbox(-.010, .010, .562, .574, .010, .135, 'chr', 'flrtu'); cbox(-.010, .010, .534, .544, .030, .125, 'chr', 'flrtu'); ring((.016, .545, .02), V3(0, 0, -1), Y, X, [(.014, 0), (.014, .010), (.011, .012)], 'chr', 14, 'wht')
    tube([(-.012, .545, .01), (-.060, .550, .01), (-.098, .520, .015), (-.104, .460, .02), (-.100, .30, .03), (-.096, .20, .035)], .0095, 'blk', 8); tube([(-.096, .20, .035), (-.095, .135, .037)], .0135, 'blk', 10)
def belt(): # two posts 1.7 m apart along x, and the belt between them
    K.obj('stall')
    for x in (-.85, .85): turn([(.165, 0), (.165, .012), (.150, .022), (.030, .034), (.024, .050), (.024, .860), (.034, .868), (.034, .945), (.028, .955)], x, 0, 0, 0, 'stl', 26); plain((x - .02, .9551, .02), X, NZ, .04, .04, 'blk')
    n = 12; y = lambda t: .935 - .030 * (1 - (2 * t - 1) ** 2); m = mid('nvb')
    for s in (1, -1): G = [[(-.817 + 1.634 * i / n, y(i / n) - e, .0012 * s) for i in range(n + 1)][::s] for e in (.050, 0)]; K.grid(G, [[(0, 0, s)] * (n + 1)] * 2, [[m] * (n + 1)] * 2, SET('nvb'))
def rack():
    K.obj('stall'); S = (.6, .3); W2 = .52; H_ = 1.55; [tbox('oak', S, *sorted((s * W2, s * (W2 - .022))), 0, H_, .01, .30, 'flrt', .16) for s in (1, -1)]; tbox('oak', S, -W2, W2, H_, H_ + .022, .005, .305, 'flrtu', .16); tbox('oak', S, -W2 + .022, W2 - .022, .06, .36, .255, .275, 'f', .16); cbox(-W2 + .03, W2 - .03, 0, .06, .03, .24, 'blk', 'f', .2); plain((-W2 + .022, .36, .05), X, Y, 2 * W2 - .044, H_ - .36, 'lgt', 0, .16)
    for r in range(4):
        y = .375 + .288 * r; z = .215 - .038 * r; tbox('oak', S, -W2 + .022, W2 - .022, y - .012, y, z - .045, z + .045, 'ftu', .2); cbox(-W2 + .022, W2 - .022, y, y + .062, z + .040, z + .043, 'chr', 'fbt', .2)
        for i in range(8):
            k = (i * 3 + r * 5) % 8; x = -.463 + i * .1185; h = .215; up = V3(0, h, -.045); up = up / np.linalg.norm(up); e = .006 * ((i * 7 + r * 3) % 4); a = V3(x, y + .002, z + .028 - e); K.pic(a, X, up, .1025, h, 'lf%d' % k); nz = np.cross(V3(1, 0, 0), up); plain(a + V3(.1025, 0, 0), -nz, up, .022, h, 'ivy', 0, .3); plain(a + up * h, X, -nz, .1025, .022, 'ivy', 0, .3)
src_ = RM[RM.index('P = {}\nfor n'):RM.index("# ================= a shop to work")]; PIECES = dict(tvm=(lambda: tvm(0), 0), tvm2=(lambda: tvm(1), 0), lock=(lock, 0), sofa=(sofa, 0), wseat=(wseat, 0), wdesk=(wdesk, 0), office=(office, 0), clock=(clock, 0), map=(map_, 0), aed=(aed, 0), hyd=(hyd, 0), bins=(bins_, 0), gate=(gate, 0), pfr=(lambda: frame_(1.12, 1.6, .75, .045, .037, .024), 0), pfs=(lambda: frame_(.70, .95, 1.25, .035, .034, .022), 0), lfr=(lambda: frame_(3.14, 1.83, .72, .070, .100, .084, 'dgy'), 0), ceil=(ceil_, 0), dsg=(dsg, 0), wet=(wet, 0), ext=(ext, 0), belt=(belt, 0), rack=(rack, 0))
if os.environ.get('ONLY'): PIECES = {k: PIECES[k] for k in os.environ['ONLY'].split(',')}
exec(src_.replace("if 'fridge' == n: BOX =", "BOX = [-2.35, 1.0, .302, .4395]\n    if 0: BOX ="))
PL = dict(dsg=('dsg', -17, 5, 0), wet=('wet', -15, 5, 0), ext=('ext', -13.6, .3, 0), belt=('belt', -13, 6.5, 0), rack=('rack', -15.6, 0, 0), tvm=('tvm', -10, 0, 0), t2=('tvm2', -9, 0, 0), t3=('tvm2', -8, 0, 0), t4=('tvm', -11, 0, 0), lock=('lock', -5.4, 0, 0), l2=('lock', -3.2, 0, 0), hyd=('hyd', -1.6, 0, 0), aed=('aed', -.6, 0, 0), map=('map', 1.0, 0, 0), bins=('bins', 3.2, .32, 0), wdesk=('wdesk', 6., 0, 0), w2=('wdesk', 9., 0, 0), sofa=('sofa', -9, 4.2, 0), s2=('sofa', -6, 4.2, 0), s3=('sofa', -9, 7.6, 2), wseat=('wseat', -1, 4.4, 0), ws2=('wseat', -1, 3.6, 2), ws3=('wseat', 2.6, 4.4, 0), ws4=('wseat', 2.6, 3.6, 2), office=('office', 8.5, 5., 0), clock=('clock', 13., 5., 0), gate=('gate', -3.9, 8.6, 0), g2=('gate', -3.0, 8.6, 0), g3=('gate', -4.8, 8.6, 0), pfr=('pfr', 11.4, 0, 0), pfs=('pfs', 12.7, 0, 0), lfr=('lfr', 15.2, 0, 0), ceil=('ceil', 3., 9., 0)); PLACE = [v for v in PL.values() if v[0] in PIECES]
HC = 3.2; FIRSTN = next(iter(PIECES)); s_ = RM[RM.index('L0 = src[src.index'):RM.index('WALL_ = [')].replace('gift_look.png', 'fit_look.png'); exec(s_)
exec(RM[RM.index('OB = {}; FIRST = {}'):RM.index('WALM = surf(')]); FLM = surf('fl', None, (.52, .50, .47)); CEM = surf('ce', None, (.76, .74, .70)); WALM = surf('wall', None, (.62, .58, .52)); FL = plane('floor', -22, 22, -1, 16, 0, FLM); plane('ce', -22, 22, -1, 16, HC, CEM, flip=True)
if os.environ.get('THREADS'): SC.render.threads_mode = 'FIXED'; SC.render.threads = int(os.environ['THREADS'])
def wallq(n, pts): me = bpy.data.meshes.new(n); me.from_pydata([B3(p) for p in pts], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new(n, me); me.materials.append(WALM); SC.collection.objects.link(o)
wallq('wb', [(-22, 0, -.004), (22, 0, -.004), (22, HC, -.004), (-22, HC, -.004)]); wallq('wf', [(22, 0, 12), (-22, 0, 12), (-22, HC, 12), (22, HC, 12)])
def panel(x, z, y=HC, pw=15.): lampo(1, np.array((x - .6, y - .004, z - .15)), np.array(X, float), np.array(Z, float), 1.2, .30, pw)
[panel(x, z, HC, 12.) for x in range(-21, 22, 3) for z in (1.2, 4., 6.8, 9.6)]; BG.inputs[0].default_value = (1, 1, 1, 1)
exec(RM[RM.index('def only(k)'):RM.index('exec(open(os.path.join(HERE')].replace('/tmp/look', '/tmp/flook'))
w_ = open(os.path.join(HERE, 'roomsw.py'), encoding='utf8').read().replace('light_rooms', 'light_fit').replace('roomsE', 'fitE').replace("'rooms.bin'", "'fit.bin'").replace("'rooms.json'", "'fitm.json'").replace('envr%d', 'envfit%d').replace("sh|isle", "sh|" + FIRSTN).replace('-.2, 1.6, 3.75', '-3.4, 1.6, 2.6').replace("L[i] = np.maximum(L[i], np.median(L[j], 0) * (.62 if abs(N[i, 0]) > .9 else .4))", "pass")
exec(w_)
