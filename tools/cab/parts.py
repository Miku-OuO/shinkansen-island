# Everything in the N700S cab that does not change, after two photos of real N700 cabs that 阿哲 sent: walls and windscreen frames, desk, the screens' housing, driver's seat, cabinets.
# add(name, shape, colour, surface, group): surfaces: grain (moulded plastic), paint, cloth, floor, metal, rubber, glow. Groups: static, back (only when seated), seat (turns), fold (the folding seat's pan)
from frame import *
GREY, LIGHT, DARK, BLACK, DESK, LID = 0x8d9095, 0x9b9fa3, 0x2f3134, 0x141517, 0x959aa6, 0x74787d
EYE_ = np.array([.2, -.1, .3])
def build(add, rb, plate, cdt):
    # ---------- the lining: one skin with the windows cut out ----------
    U = .0225; polys = [rpoly(WN[0]['p'], WN[0]['r'])]; m = np.array(WN[1]['p'], float); polys += [rpoly(m, .5), rpoly(m * [-1, 1] + [180, 0], .5)[::-1]]
    na, nz = 76, 74; A = 90 - 90 * np.cos(np.linspace(0, PI, na)) * (1 - .12 * np.sin(np.linspace(0, PI, na)) ** 2); Z = np.linspace(ZB, ZF, nz); g = np.stack(np.meshgrid(A * U, Z, indexing='ij'), -1).reshape(-1, 2)
    V, T = cdt(g, [np.c_[p[:, 0] * U, p[:, 1]] for p in polys], .012); add('skin', (shell(V[:, 0] / U, V[:, 1]), T, V), GREY, 'grain', look=EYE_, d=.45, keep=1)
    def off(p, d): # the window's edge moved outward by d metres
        q = np.c_[p[:, 0] / 60, p[:, 1]]; t = np.roll(q, -1, 0) - np.roll(q, 1, 0); n = np.c_[t[:, 1], -t[:, 0]]; n /= np.linalg.norm(n, axis=1, keepdims=True); c = q.mean(0); n *= np.sign(((q - c) * n).sum())
        q = q + n * d; return np.c_[q[:, 0] * 60, np.maximum(ZF + .012, q[:, 1])]
    for i, p in enumerate(polys):
        def ring(L, close=False): P = np.stack([shell(*off(p, d).T, h) for d, h in L], 1); return surf(np.concatenate([P, P[:1]]))
        add('gasket%d' % i, ring([(-.013, -.022), (-.013, .002), (-.009, .008), (-.002, .010), (.006, .009)]), BLACK, 'rubber', look=EYE_, d=.7)
        add('frame%d' % i, ring([(.005, .006), (.0055, .011), (.008, .0135), (.013, .0142), (.020, .013), (.025, .009), (.029, -.001)]), 0x5f6466, 'paint', look=EYE_, d=.8)
    def strip(pts, w): pts = np.array(pts, float); n = max(2, int(np.abs(np.diff(pts, axis=0)).max() / .05 / (1 if abs(pts[0][0] - pts[-1][0]) < 1 else 60)) + 2); t = np.linspace(0, 1, n)[:, None]; q = pts[0] + (pts[-1] - pts[0]) * t; e = np.array([0, w]) if abs(pts[0][0] - pts[-1][0]) > 1 else np.array([w * 45, 0]); return surf(np.stack([shell(*(q - e).T, .0011), shell(*(q + e).T, .0011)], 1))
    for s in ([(1, .35), (179, .35)], [(28, .35), (28, 1.7)], [(152, .35), (152, 1.7)], [(63, .35), (63, 1.7)], [(117, .35), (117, 1.7)], [(63, .35), (63, -.36)], [(117, .35), (117, -.36)]): add('seam', strip(s, .0022), 0x1d1f21, 'rubber', look=EYE_, d=.25)
    for a in np.arange(34, 150, 14.5): add('screw', (shell(a, .325, .0015) + lathe([(.0045, 0), (.004, .0008)], 10)[0] @ np.diag([1, 0, 1]), [tuple(range(10))], None), 0x43464a, 'metal', look=EYE_, d=.3)
    # ---------- under the windows: a moulded ledge along both sides, then the wall down to the floor ----------
    Z = np.linspace(ZB, -1.25, 44)
    for s in (-1, 1):
        prof = [(0, -.296), (.012, -.300), (.040, -.306), (.056, -.316), (.062, -.332), (.062, -.392), (.056, -.408), (.040, -.416), (.012, -.420), (.004, -.426), (.004, -.60), (.004, -.90), (.004, LOW)]
        P = np.stack([np.c_[wall(Z, s, d), np.full(len(Z), y), Z] for d, y in prof], 1); add('side', surf(P[:, :10]), LIGHT, 'grain', look=EYE_, d=.6); add('wall', surf(P[:, 9:]), GREY, 'grain', look=EYE_, d=.4)
        for z in (.35, -.3): add('seam', surf(np.stack([np.c_[wall(np.array([z - .002, z + .002]), s, d + .001), np.full(2, y), [z - .002, z + .002]] for d, y in prof], 1)), 0x1d1f21, 'rubber', look=EYE_, d=.25)
    # ---------- the top of the dash between the housing and the windscreen ----------
    n = 64; t = np.linspace(0, 1, n); A_ = F(PL.L * t, -.262, -.035); zl, zr = A_[0, 2], A_[-1, 2]; B = []
    e = np.concatenate([np.c_[wall(np.linspace(zl, ZF, 24), -1), np.linspace(zl, ZF, 24)], np.c_[np.linspace(wall(ZF, -1), wall(ZF, 1), 20)[1:-1], np.full(18, ZF)], np.c_[wall(np.linspace(ZF, zr, 24), 1), np.linspace(ZF, zr, 24)]]); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(e, axis=0), axis=1))]; B = np.stack([np.interp(t * s_[-1], s_, e[:, k]) for k in (0, 1)], -1)
    v = np.linspace(0, 1, 12); D = np.stack([np.c_[A_[:, 0] + (B[:, 0] - A_[:, 0]) * q, np.full(n, -.268 - .026 * q + .014 * math.sin(q * PI)), A_[:, 2] + (B[:, 1] - A_[:, 2]) * q] for q in v], 1); add('dash', surf(D), 0x4a4d51, 'grain', look=EYE_ + [0, 2, 0], d=.5)
    add('dash', plate([(e_[0], e_[1]) for e_ in e] + [(p[0], p[2] - .03) for p in F(PL.L * np.linspace(1, 0, 20), -.30, -.03)], -.325, -.305, .002, 1), 0x3c3f43, 'grain', solid=1, d=.4)
    for q0, q1 in ((.24, .40), (.42, .58), (.60, .76)): # warm air for the glass comes out here
        for k in range(3): x = np.linspace(XC - .62, XC + .62, 40); x = x[(x > XC - .62 + 1.24 * (q0 - .1)) & (x < XC - .62 + 1.24 * (q1 - .1))]; z = -1.60 + k * .016; add('slot', surf(np.stack([np.c_[x, np.full(len(x), -.2885), np.full(len(x), z - .004)], np.c_[x, np.full(len(x), -.2885), np.full(len(x), z + .004)]], 1)), 0x0c0d0e, 'rubber', look=EYE_ + [0, 2, 0], d=.25)
    # ---------- the housing of the three screens ----------
    ss = set(np.round(np.linspace(0, PL.L, 73), 4)) | {round(float(q), 4) for i in range(1, 12) for d in [CR * (1 - math.cos(i / 12 * PI / 2))] for q in (d, PL.L - d)}; ys = {YB, YT} | {YB + i * .052 for i in range(1, 6)}
    for h in HOLES: ss |= {h['s0'], h['s1']}; ys |= {h['y0'], h['y1']}
    ss, ys = np.array(sorted(ss)), np.array(sorted(ys)); S, Y = np.meshgrid(ss, ys, indexing='ij'); Y = np.minimum(ytop(S), Y); Y[:, -1] = ytop(ss); f = [(i * len(ys) + j, (i + 1) * len(ys) + j, (i + 1) * len(ys) + j + 1, i * len(ys) + j + 1) for i in range(len(ss) - 1) for j in range(len(ys) - 1) if not any(h['s0'] < (ss[i] + ss[i + 1]) / 2 < h['s1'] and h['y0'] < (ys[j] + ys[j + 1]) / 2 < h['y1'] for h in HOLES)]
    add('face', (F(S, Y).reshape(-1, 3), f, np.stack([S, Y], -1).reshape(-1, 2)), DARK, 'grain', look=EYE_, d=1.1, keep=1)
    for h in HOLES:
        c = [(h['s0'], h['y0']), (h['s1'], h['y0']), (h['s1'], h['y1']), (h['s0'], h['y1'])]; q = rpoly(c, .1, 5); ctr = np.array([h['s'], h['y']]); q = np.concatenate([q, q[:1]]); L = [(1.035, .000), (1.03, .0055), (1.015, .0075), (.995, .006), (.985, 0), (.93, -.05)]
        add('bezel', surf(np.stack([F(*(ctr + (q - ctr) * k).T, d) for k, d in L], 1)), 0x202225, 'grain', look=EYE_, d=1.1); add('pit', surf(F(*np.meshgrid(np.linspace(h['s0'], h['s1'], 6), np.linspace(h['y0'], h['y1'], 4), indexing='ij'), -.0505)), 0x08090a, 'paint', look=EYE_, d=.4)
    for i in (0, 1): # joints between the three panels
        for s in ((HOLES[i]['s1'] + .008, HOLES[i + 1]['s0'] - .008) if i == 0 else ((HOLES[i]['s1'] + HOLES[i + 1]['s0']) / 2,)): add('seam', surf(F(*np.meshgrid([s - .0013, s + .0013], np.linspace(YB, YT - .004, 6), indexing='ij'), .0008)), 0x050606, 'rubber', look=EYE_, d=.3)
    for h in HOLES[1:]:
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): add('screw', (F(h['s'] + a * ((h['s1'] - h['s0']) / 2 + .013), h['y'] + b * .098, .001) + disc(h['s'], .0038, 12), [tuple(range(12))], None), 0x5b5f63, 'metal', look=EYE_, d=.4)
    # the hood: a thick rounded brow over the screens and down both ends
    SS = np.unique(np.r_[np.linspace(0, PL.L, 81), [q for i in range(1, 10) for d in [CR * (1 - math.cos(i / 10 * PI / 2))] for q in (d, PL.L - d)]]); fr = [(0, YB - .02 + (float(ytop(0)) - YB + .02) * i / 9, -1, 0) for i in range(9)]
    for s in SS: d = min(s, PL.L - s); c = max(0, (CR - d) / CR); fr.append((s, float(ytop(s)), (-1 if s < PL.L / 2 else 1) * c, math.sqrt(max(0, 1 - c * c))))
    fr += [(PL.L, YB - .02 + (float(ytop(PL.L)) - YB + .02) * i / 9, 1, 0) for i in range(8, -1, -1)]
    prof = [(-.055, -.003), (.040, -.002), (.078, .003), (.096, .008), (.104, .016), (.103, .025), (.094, .033), (.070, .040), (.020, .046), (-.055, .046)]; R = []
    for s, y, bs, by in fr: q = PL.at(s); nrm = np.array([q[2], 0, q[3]]); b = np.array([q[3] * bs, by, -q[2] * bs]); b /= np.linalg.norm(b); k = 1 - .35 * max(0, (y - YB) < .02); R.append([F(s, y) + nrm * a * k + b * c for a, c in prof])
    R = np.array(R); add('hood', surf(np.concatenate([R, R[:, :1]], 1)), LID, 'grain', solid=1, d=1.)
    for x in (.07,): add('spot', lathe([(.024, 0), (.024, .004), (.017, .006), (.015, .003)], 26), 0xb9bdc0, 'metal', at=F(x + .06, YT - .02, .045) + [0, -.012, 0], r=(PI, 0, 0), solid=1); add('glow', lathe([(.0145, 0), (.0145, .001)], 20), 0xfff3da, 'glow', at=F(x + .06, YT - .02, .045) + [0, -.0165, 0], r=(PI, 0, 0), solid=1, d=.2)
    # below the screens: three turning knobs and three push buttons
    for i in range(3): p = F(HOLES[0]['s'] - .06 + i * .075, YB, .055); add.part('knob%d' % i, p + [0, .014, 0], .024); add('kn', lathe([(.015, 0), (.015, .003), (.0115, .005), (.0108, .020), (.0095, .0225), (.001, .0228)], 26), 0x17191b if i < 2 else 0xd9d9d3, 'grain', at=p, solid=1, d=.8); rb('knp', .0022, .0016, .010, .0005, p[0], p[1] + .0232, p[2] - .005, 0xe6e6e0 if i < 2 else 0x222426, 'paint', d=.4); add.part()
    q = PL.at(HOLES[1]['s']); p = F(HOLES[1]['s'] - .06, YB, .075); an = -float(q[2]) * .2
    for i in range(3): c = p + [(i - 1) * .032 + .03, .0, i * .006]; rb('pbs', .029, .006, .023, .002, *(c + [0, .003, 0]), 0x3a3d40, 'grain', 0, an, d=.6); add.part('push%d' % i, c + [0, .012, 0], .019); rb('pb', .023, .010, .017, .003, *(c + [0, .009, 0]), (0xe4e4de, 0xe4e4de, 0xd8b44a)[i], 'grain', 0, an, d=.8); add.part()
    # rounded shoulders that fill the corners between the housing and the side walls: on the right with a pocket and the green push button
    e0, e1 = F(0, YB, .02), F(PL.L, YB, .02)
    add('shoulder', plate([(e1[0] + .012, e1[2] + .015), (1.16, -.44), (wall(-.42, 1, .02), -.40), (wall(-1.05, 1, .02), -1.05), (e1[0] + .02, e1[2] - .34)], YB - .015, -.292, .042, 6), 0x7b7e83, 'grain', solid=1, d=.8)
    add('shoulder', plate([(e0[0] - .012, e0[2] + .015), (-.75, -.74), (wall(-.72, -1, .02), -.72), (wall(-1.15, -1, .02), -1.15), (e0[0] - .03, e0[2] - .30)], YB - .015, -.292, .036, 6), 0x7b7e83, 'grain', solid=1, d=.8)
    ry = -.36; c, s = math.cos(ry), math.sin(ry); bx = np.array([1.16, -.42, -.420])
    add('knob', rot2(lathe([(.034, 0), (.034, .006), (.029, .008), (.027, .012)], 30), bx, ry), 0xc9ccce, 'metal', solid=1); add.part('green', rot(np.array([[0, 0, .02]]), 0, ry)[0] + bx, .040); add('push', rot2(lathe([(.026, .010), (.0275, .016), (.026, .026), (.018, .032), (.002, .034)], 30), bx, ry), 0x1f8d5c, 'paint', solid=1); add.part()
    # ---------- desk ----------
    inn, tn, _ = crom(DA, 90); wx = lambda s, z: float(wall(z, s, .02)); A = inn.copy(); A[-1, 0] = wx(1, A[-1, 1]); q = F(PL.L * np.linspace(1, 0, 24), YB, -.06); A = A[(A[:, 1] < -.015) | (A[:, 0] > 0)]; poly = [tuple(p) for p in A] + [(wx(1, -.6), -.6)] + [(p[0], p[2]) for p in q] + [(wx(-1, -.88), -.88), (wx(-1, -.3), -.3), (wx(-1, A[0, 1]), A[0, 1])]
    add('desk', plate(poly, YB - .040, YB, .015, 5), DESK, 'paint', solid=1, d=1.2)
    inn, tn = inn[(inn[:, 1] < -.015) | (inn[:, 0] > 0)], tn[(inn[:, 1] < -.015) | (inn[:, 0] > 0)]; nn = np.c_[tn[:, 1], -tn[:, 0]]; nn *= np.sign((nn * ([0, -1.2] - inn)).sum(1).mean()); rows = []
    for d, y in [(.030, YB - .036), (.034, YB - .050), (.030, YB - .066), (.034, YB - .085), (.052, YB - .125), (.080, YB - .150), (.12, YB - .160), (.26, YB - .162)]: rows.append(np.c_[inn[:, 0] + nn[:, 0] * d, np.full(len(inn), y), inn[:, 1] + nn[:, 1] * d])
    add('apron', surf(np.stack(rows, 1)), 0x63666b, 'grain', look=EYE_ + [0, -.6, 0], d=.8)
    for x0, z0, x1, z1 in ((-.245, -.409, -.262, -.86), (.262, -.404, .29, -.93)): q = np.linspace(0, 1, 8)[:, None]; L = np.array([x0, z0]) * (1 - q) + np.array([x1, z1]) * q; add('seam', surf(np.stack([np.c_[L[:, 0] - .0011, np.full(8, YB + .0007), L[:, 1]], np.c_[L[:, 0] + .0011, np.full(8, YB + .0007), L[:, 1]]], 1)), 0x33363c, 'rubber', look=EYE_ + [0, 2, 0], d=.25)
    # the dark hollow under the desk: back plate, side plates, a sloping foot rest, orange rails that keep the feet off the pedals' casing
    rb('void', 2.35, .54, .03, .004, .30, FLOOR + .27, -1.02, 0x232527, 'paint', d=.35); rb('kick', .03, .50, .62, .008, -.62, FLOOR + .245, -.62, 0x3a3d40, 'grain', d=.35); rb('kick', .03, .50, .56, .008, .74, FLOOR + .245, -.66, 0x3a3d40, 'grain', d=.35)
    rb('rest', .92, .022, .36, .006, .06, FLOOR + .10, -.74, 0x3c3f42, 'rubber', .42, d=.6); add.part('pedal', (.19, FLOOR + .19, -.68), .10); rb('pedal', .085, .016, .16, .006, .19, FLOOR + .185, -.70, 0x6c7074, 'metal', .55); add.part()
    for i in range(7): rb('rib', .88, .005, .009, .002, .06, FLOOR + .036 + i * .0195 + .012, -.60 - i * .0435, 0x25272a, 'rubber', .42, d=.35)
    for x in (-.34, .50): add('rail', tube(np.stack([np.full(18, x), np.interp(np.linspace(0, 1, 18), [0, .2, .45, 1], [FLOOR + .014, FLOOR + .03, FLOOR + .13, FLOOR + .43]), np.interp(np.linspace(0, 1, 18), [0, .2, .45, 1], [-.14, -.30, -.45, -.54])], -1), .0115, 12), 0xc9431f, 'paint', solid=1)
    # ---------- left: a console with a sloping black panel of breakers and meters, a telephone, a small box with a read-out ----------
    Z = np.linspace(-.70, .64, 30); prof = [(-.655, FLOOR), (-.655, -.572), (-.660, -.556), (-.674, -.547), (-.690, -.540), (-.700, -.530), (-.792, -.372), (-.800, -.362), (-.814, -.356), (-1.12, -.352)]
    P = np.stack([np.c_[np.full(len(Z), x), np.full(len(Z), y), Z] for x, y in prof], 1); P[:, -1, 0] = np.minimum(-.83, wall(Z, -1, .0)); add('console', surf(P), 0x808488, 'grain', look=EYE_, d=.7); end = P[-1]; add('cheek', (np.vstack([end, [[-1.12, FLOOR, .64]]]), [tuple(range(len(end) + 1))], None), 0x808488, 'grain', look=np.array([-.8, -.6, 3.]), d=.7)
    a = math.atan2(.158, .092); plq = lambda z, u, d=0: np.stack(np.broadcast_arrays(-.700 - .092 * u + math.sin(a) * d, -.530 + .158 * u + math.cos(a) * d, z), -1) # on the sloping face: along the car, up the slope, out of it
    zc = .56 - 1.18 * 1010 / 1536
    for za, zb, l in ((-.62, zc, 'board'), (zc, .56, '@board')): G = np.meshgrid(np.linspace(za, zb, 8), np.linspace(.06, .94, 4), indexing='ij'); u = 1 - (G[0] + .62) / 1.18; add('board', surf(plq(G[0], G[1], .0015), uv=np.stack([u if l == 'board' else u * 1536 / 1010, (G[1] - .06) / .88], -1)), 0xffffff, 'sheet:' + l, look=EYE_, d=1.)
    q = rpoly([(-.632, .03), (.572, .03), (.572, .97), (-.632, .97)], .04, 4); q = np.concatenate([q, q[:1]]); ctr = q.mean(0); add('rim', surf(np.stack([plq(q[:, 0] + np.sign(q[:, 0] - ctr[0]) * k, q[:, 1] + np.sign(q[:, 1] - ctr[1]) * k / .18, d) for k, d in ((-.004, .001), (-.003, .006), (.003, .0075), (.008, .005), (.009, 0))], 1)), 0x3a3d40, 'grain', look=EYE_, d=.6)
    for i in range(16): # breaker levers stand out of the board
        z = -.56 + (i % 8) * .044; u = .30 + (i // 8) * .36; add.part('brk%d' % i, plq(z, u, .002), .021); rb('brk', .010, .017, .011, .0025, *plq(z, u + .02 * (i % 3 == 1), .008), 0xe3e0d6 if i % 5 else 0xb9532f, 'paint', 0, 0, a - PI / 2 + PI, d=.5)
    add.part(); phone(add, rb)
    rb('box', .13, .105, .085, .014, -.735, -.300, -.575, 0x6d7074, 'grain', 0, .62, 0, d=.8); add('boxs', (rot(np.array([[-.045, -.026, .0434], [.045, -.026, .0434], [.045, .026, .0434], [-.045, .026, .0434]]), 0, .62) + [-.735, -.300, -.575], [(0, 1, 2, 3)], np.array([[0, 0], [1, 0], [1, 1], [0, 1.]])), 0xffffff, 'sheet:@box', look=EYE_, d=.5)
    q = np.array([-.735, -.300, -.575]); f_ = lambda x, y, z: rot(np.array([[x, y, z]]), 0, .62)[0] + q; add.part('alarm', f_(-.0230, -.0055, .046), .026); add('alb', rot2(card(plate, .031, .021, .004, .0055, .0015), f_(-.0230, -.0055, .0432), .62, 0), 0xb4281c, 'paint', solid=1, d=.7); add.part()
    # ---------- right: a low cabinet with doors, boxes on it, a tall locker, the folding seat's frame ----------
    cx0, z0, z1 = 1.285, -.40, .50; W = 1.70; PC = 0x85898d; DC = 0x8f9397
    add.inside(1); nook(rb, cx0, W, FLOOR + .045, FLOOR + .66, z0, z1, PC, mid=[z0 + .45], shelf=[FLOOR + .36]); add.inside(0); rb('plinth', W - cx0 - .03, .05, z1 - z0 - .02, .003, (W + cx0) / 2 + .015, FLOOR + .025, (z0 + z1) / 2, 0x26282a, 'paint', d=.25); rb('top', W - cx0 + .018, .020, z1 - z0 + .02, .008, (W + cx0) / 2 - .006, FLOOR + .670, (z0 + z1) / 2, 0x9a9ea2, 'grain', d=.7)
    zm = z0 + .45; rb('post', .012, .555, .060, .003, cx0 - .004, FLOOR + .345, z1 - .034, DC, 'paint', d=.6) # the folding seat's back stands before the last hand's breadth: the door ends short of it
    for y, h in ((FLOOR + .6415, .034), (FLOOR + .0555, .019)): rb('post', .012, h, z1 - z0 - .004, .002, cx0 - .004, y, (z0 + z1) / 2, DC, 'paint', d=.6) # over and under the doors
    for i, (za, zb, h) in enumerate(((z0 + .009, zm - .009, zm - .006), (zm + .009, z1 - .068, zm + .006))): # both hang on the post in the middle
        z = (za + zb) / 2; add.part('cd%d' % i, (cx0 - .004, FLOOR + .345, h), .20); rb('door', .012, .555, zb - za, .006, cx0 - .004, FLOOR + .345, z, DC, 'paint', d=.8); latch(add, rb, cx0 - .011, FLOOR + .545, zb - .055 if i else za + .055); label(add, cx0 - .0105, FLOOR + .585, z + (-.05 if i else .05), .10, .022, 'lab%d' % (2 + i))
        if not i: [rb('vent', .003, .006, .20, .001, cx0 - .0105, FLOOR + .13 + k * .014, z, 0x1b1d1f, 'rubber', d=.2) for k in range(6)]
        add.part()
    add.inside(1); y1, y2 = FLOOR + .057, FLOOR + .366; zl = z0 + .225 # left: tools and first aid
    rb('tbox', .19, .13, .36, .010, 1.40, y1 + .067, zl, 0xb4302a, 'paint', d=.7); rb('tlid', .196, .016, .366, .006, 1.40, y1 + .138, zl, 0x8f2620, 'paint', d=.7); add('thnd', tube([(1.40, y1 + .146, zl - .07), (1.40, y1 + .180, zl - .06), (1.40, y1 + .180, zl + .06), (1.40, y1 + .146, zl + .07)], .006, 10), 0xc4c7ca, 'metal', solid=1, d=.7); [rb('tcl', .010, .034, .022, .003, 1.303, y1 + .128, zl + q, 0xb9bdc0, 'metal', d=.6) for q in (-.10, .10)]
    rb('aid', .17, .15, .24, .012, 1.39, y2 + .077, zl - .06, 0xe8e8e2, 'grain', d=.8); rb('aidc', .003, .078, .024, .001, 1.3035, y2 + .077, zl - .06, 0x1d8a4c, 'paint', d=.7); rb('aidc', .003, .024, .078, .001, 1.3035, y2 + .077, zl - .06, 0x1d8a4c, 'paint', d=.7)
    for k, c in enumerate((0xc8352d, 0x2f8f4e)): add('flag', lathe([(.001, 0), (.008, 0), (.008, .10), (.020, .105), (.022, .24), (.016, .25), (.001, .25)], 16), c, 'cloth', at=[1.34 + k * .05, y2 + .003 + .022, zl + .13], r=(0, 0, 0), solid=1, d=.7)
    zr = zm + .20 # right: extinguisher and hand lamp
    add('fx', lathe([(.001, 0), (.052, 0), (.057, .008), (.057, .190), (.048, .220), (.022, .240), (.018, .262), (.001, .262)], 26), 0xb0281c, 'paint', solid=1, at=[1.38, y1, zr - .08], d=.8); rb('fxh', .018, .010, .085, .003, 1.37, y1 + .274, zr - .07, 0x1c1e20, 'metal', d=.6); rb('fxl', .002, .09, .060, .001, 1.3225, y1 + .11, zr - .08, 0xe8e6da, 'paint', d=.6)
    add('lampb', lathe([(.001, 0), (.030, 0), (.034, .006), (.034, .11), (.050, .135), (.052, .165), (.046, .170), (.001, .164)], 24), 0xd9a520, 'paint', solid=1, at=[1.40, y1, zr + .09], d=.8); add('lampg', lathe([(.044, .1705), (.001, .1712)], 24), 0xd8dcde, 'metal', solid=1, at=[1.40, y1, zr + .09], d=.6)
    for k, (c, w) in enumerate(((0x2f5f9e, .034), (0x7a2f2f, .040), (0x2f5f9e, .034), (0x3c6e4a, .046), (0x55585c, .030))): rb('book', .20, .25 - .012 * (k % 3), w, .003, 1.41, y2 + .126 - .006 * (k % 3), zm + .045 + k * .046, c, 'grain', d=.8); rb('bookl', .0015, .07, w * .62, .0005, 1.3095, y2 + .16, zm + .045 + k * .046, 0xe9e7dd, 'paint', d=.6)
    add.inside(0)
    rb('unit', .27, .20, .30, .020, 1.50, FLOOR + .782, -.20, 0xb4b6b4, 'grain', d=.8); add('units', (np.array([[1.3638, FLOOR + .72, -.31], [1.3638, FLOOR + .72, -.09], [1.3638, FLOOR + .85, -.09], [1.3638, FLOOR + .85, -.31]]), [(0, 1, 2, 3)], np.array([[0, 0], [1, 0], [1, 1.], [0, 1.]])), 0xffffff, 'sheet:unit', look=EYE_, d=.6)
    def face(n, x, px, py, w, h, k): z, y = -.31 + px / 2000, FLOOR + .85 - py / 2000; w, h = w / 2000, h / 2000; add(n, (np.array([[x, y - h, z], [x, y - h, z + w], [x, y, z + w], [x, y, z]]), [(0, 1, 2, 3)], np.array([[0, 0], [1, 0], [1, 1.], [0, 1.]])), 0xffffff, 'sheet:' + k, look=EYE_, d=1.)
    face('disp', 1.3632, 18, 20, 230, 150, '@disp') # the radio's read-out, and its keys
    for r in range(4):
        for c in range(3): px, py = 272 + c * 50, 22 + r * 39; z, y = -.31 + (px + 21) / 2000, FLOOR + .85 - (py + 15.5) / 2000; add.part('key%d' % (r * 3 + c), (1.358, y, z), .012); rb('key', .006, .0165, .022, .0018, 1.3615, y, z, 0xd9d9d3, 'grain', d=1.); face('keyf', 1.35835, px + 2, py + 1.5, 38, 28, 'key%d' % (r * 3 + c)); add.part()
    y, z = FLOOR + .85 - 212 / 2000, -.31 + 50 / 2000; add.part('sos', (1.357, y, z), .018); rb('sos', .009, .021, .033, .0025, 1.3605, y, z, 0xb4281c, 'grain', d=1.); face('sosf', 1.35585, 20, 194, 60, 36, 'sos'); add.part()
    rb('unit', .26, .13, .24, .014, 1.505, FLOOR + .747, .105, 0x5d6165, 'grain', d=.7); [rb('fin', .006, .070, .010, .002, 1.3735, FLOOR + .747, .02 + i * .021, 0x35383b, 'grain', d=.3) for i in range(9)]
    tall(add, rb)
    foldseat(add, rb)
    # ---------- floor, steps, rear wall ----------
    floor(add, rb)
    lockers(add, rb, plate)
    rear(add, rb, plate)
    # ---------- ceiling ----------
    ceiling(add, rb)
    driver(add, rb)
def tall(add, rb, dx=0, PC=0x85898d, DC=0x8f9397): # right: a tall locker on the cab's floor, the battery box below, racks of apparatus above
    hx0, hz0, hz1 = 1.4675 + dx, .555, 1.155; add.inside(1); nook(rb, hx0, 1.7025 + dx, FLOOR, FLOOR + 1.42, hz0, hz1, PC, shelf=[FLOOR + .565]); add.inside(0)
    for i, (y, h) in enumerate(((FLOOR + .30, .52), (FLOOR + .97, .80))): add.part('hd%d' % i, (1.463 + dx, y, 1.1375), .24); rb('door', .012, h, .565, .006, 1.463 + dx, y, .855, DC, 'paint', d=.7); latch(add, rb, 1.456 + dx, y + h * .30, .64); i and label(add, 1.4555 + dx, FLOOR + 1.29, .855, .16, .032, 'lab1'); add.part()
    for y, h in ((FLOOR + .0185, .035), (FLOOR + 1.396, .046)): rb('post', .012, h, .596, .002, 1.463 + dx, y, .855, DC, 'paint', d=.6)
    add.inside(1); zc_ = .855 # below: the battery box with its leads; above: racks of apparatus
    rb('bat', .16, .24, .40, .008, 1.58 + dx, FLOOR + .135, zc_, 0x2c2f33, 'grain', d=.7); [rb('term', .03, .018, .03, .004, 1.53 + dx, FLOOR + .264, zc_ + q, 0xb9bdc0, 'metal', d=.6) for q in (-.13, .13)]
    for q, c in ((-.13, 0xa8241c), (.13, 0x17191b)): add('lead', tube([(1.53 + dx, FLOOR + .270, zc_ + q), (1.535 + dx, FLOOR + .36, zc_ + q * .9), (1.60 + dx, FLOOR + .46, zc_ + q * .5), (1.66 + dx, FLOOR + .55, zc_ + q * .4)], .008, 10), c, 'rubber', solid=1, d=.6)
    for k in range(4):
        y = FLOOR + .665 + k * .185; rb('rack', .18, .160, .53, .004, 1.60 + dx, y, zc_, 0x3b3f44 if k != 2 else 0x8a8e90, 'paint', d=.8); [rb('rh', .018, .10, .010, .003, 1.502 + dx, y, zc_ + s * .245, 0xb9bdc0, 'metal', d=.6) for s in (-1, 1)]
        if k == 2: [rb('mcb', .012, .060, .022, .002, 1.504 + dx, y, zc_ - .19 + i * .034, 0x1d2023, 'grain', d=.7) for i in range(12)]; [rb('mcbl', .012, .016, .010, .002, 1.494 + dx, y + .008 * (1 if i % 5 else -1), zc_ - .19 + i * .034, 0xe3e0d6, 'grain', d=.7) for i in range(12)]; continue
        [rb('card', .004, .120, .058, .001, 1.508 + dx, y, zc_ - .195 + i * .065, 0x555b61 if (i + k) % 3 else 0x676d73, 'paint', d=.8) for i in range(7)]; [rb('led', .003, .006, .006, .001, 1.5045 + dx, y + .045 - j * .016, zc_ - .195 + i * .065, (0x37c86a, 0x37c86a, 0xd9a520)[(i * 2 + j + k) % 3], 'paint', d=.5) for i in range(7) for j in range(2 + (i + k) % 2)]
    add.inside(0)
def floor(add, rb, FC=0x4a4e4d, RC=0x5b5e62):
    X = np.linspace(XC - 1.46, XC + 1.46, 30); Z = np.linspace(-1.06, .84, 20); G = np.meshgrid(X, Z, indexing='ij'); add('floor', surf(np.stack([G[0], np.full_like(G[0], FLOOR), G[1]], -1)), FC, 'floor', look=EYE_, d=.7)
    rise = (FLOOR - LOW) / 3
    for i in range(3):
        z = .84 + i * .22; y = FLOOR - i * rise; q = np.array([y, y - .02, y - .03, y - rise]); add('riser', surf(np.stack([np.c_[X, np.full(len(X), v), np.full(len(X), z)] for v in q], 1)), RC, 'grain', look=np.array([.3, -1., 5.]), d=.5)
        zs = np.linspace(z, z + .22 if i < 2 else 1.75, 4); G = np.meshgrid(X, zs, indexing='ij'); add('floor', surf(np.stack([G[0], np.full_like(G[0], y - rise + (.002 if i == 2 else 0)), G[1]], -1)), FC, 'floor', look=EYE_, d=.6); rb('nose', 2.7, .010, .034, .003, XC, y + .001, z - .014, 0xc79f2c, 'rubber', d=.5)
    rb('plat', .62, .055, .86, .008, 0, FLOOR + .0275, .20, 0x54575a, 'metal', d=.6); [rb('nose', .60, .0025, .028, .001, 0, FLOOR + .0558, .20 + s * .405, 0x2a2c2e, 'rubber', d=.4) for s in (-1, 1)]
def lockers(add, rb, plate, lx=-.860, rx=0, w=.32, PC=0x85898d, DC=0x8f9397): # beside the steps
    rb('lock', .30, 1.52, .46, .012, XC + 1.295 + rx, LOW + .76, 1.46, PC, 'paint', d=.45); rb('door', .26, 1.38, .012, .006, XC + 1.285 + rx, LOW + .76, 1.226, DC, 'paint', d=.6); latch(add, rb, XC + 1.20 + rx, LOW + .95, 1.219, 1) # this one stands behind the tall locker and stays shut
    add.inside(1); nook(rb, lx - .25, lx + .16, LOW, LOW + 1.52, 1.23, 1.69, PC, shelf=[LOW + 1.20], front='z'); hk = LOW + 1.13
    add('bar', tube([(lx - .24, hk, 1.42), (lx + .138, hk, 1.42)], .008, 10), 0xc4c7ca, 'metal', solid=1, d=.5); V = [(-.035, 0), (.035, 0), (.105, -.035), (.115, -.10), (.100, -.55), (-.100, -.55), (-.115, -.10), (-.105, -.035)] # a safety vest on the rail, a helmet above, boots below
    for k, c in enumerate((0xe06a1c, 0x2e3a55)): add('vest', (lambda m: (m[0] + [lx, hk - .03, 1.42 + k * .075], m[1], None))(slab(plate, V, .050)), c, 'cloth', solid=1, d=.9)
    for y in (-.17, -.36): rb('refl', .212, .034, .054, .002, lx, hk - .03 + y, 1.42, 0xd6d9cf, 'metal', d=.8)
    add('hook', tube([(lx, hk - .03, 1.42), (lx, hk - .005, 1.42), (lx + .012, hk + .012, 1.42), (lx - .010, hk + .012, 1.42)], .003, 8), 0xc4c7ca, 'metal', solid=1, d=.4)
    add('helm', lathe([(.112, 0), (.114, .004), (.098, .010), (.096, .045), (.080, .090), (.045, .115), (.001, .122)], 30), 0xe9e9e4, 'paint', solid=1, at=[lx, LOW + 1.207, 1.40], d=.9); rb('helb', .150, .012, .012, .002, lx, LOW + 1.235, 1.302, 0x2e6fb0, 'paint', d=.6)
    for q in (-.055, .055): add('boot', lathe([(.001, 0), (.045, 0), (.047, .02), (.042, .07), (.044, .25), (.040, .25), (.036, .08), (.001, .06)], 20), 0x17191b, 'rubber', solid=1, at=[lx + q, LOW + .012, 1.40], d=.7); rb('toe', .084, .055, .12, .020, lx + q, LOW + .040, 1.33, 0x17191b, 'rubber', d=.7)
    add.inside(0); add.part('rl0', (lx - .165, LOW + .76, 1.226), .26); rb('door', .32, 1.50, .012, .006, lx - .005, LOW + .76, 1.226, DC, 'paint', d=.6); latch(add, rb, lx + .122, LOW + .95, 1.219, 1); add.part()
def ceiling(add, rb, a0=93, z0=.1):
    n_ = shell(a0, z0, .1) - shell(a0, z0, 0); n_ /= np.linalg.norm(n_); rz = math.atan2(n_[0], -n_[1]); rx_ = -math.atan2(float(tab(TOP, z0 + .06) - tab(TOP, z0 - .06)), .12)
    o = shell(a0, z0, .008); rb('lampf', .30, .016, .060, .007, *o, 0xb9bcbe, 'paint', rx_, 0, rz); o = shell(a0, z0, .0165); rb('lamp', .272, .005, .030, .002, *o, 0xf6f4ee, 'glow', rx_, 0, rz, d=.3)
    o = shell(76, .62, .004); add('spk', rot2(lathe([(.070, 0), (.070, .003), (.066, .006), (.058, .006), (.056, .003), (.002, .003)], 40), o, 0, PI + .0, .20), 0x55585c, 'grain', solid=1)
    for i in range(7):
        for j in range(7):
            u, v = (i - 3) * .014, (j - 3) * .014
            if u * u + v * v < .0021: add('hole', rot2(lathe([(.0036, .0045), (.0030, .0048)], 8), shell(76, .62, .004) + rot([[u, 0, v]], PI, 0, .20)[0], 0, PI, .20), 0x0a0b0c, 'rubber', solid=1, d=.12)
    for s in (-1, 1): b = shell(90 + s * 46, .52, .0); t = np.linspace(0, 1, 16); q = np.stack([shell(90 + s * 46, .42 + .24 * t[k], .012 + .042 * min(1, math.sin(t[k] * PI) * 2.2)) for k in range(16)]); add('grab', tube(q, .0085, 12), 0xc4c7ca, 'metal', solid=1)
def slab(plate, pts, t): m = plate(pts, -t / 2, t / 2, .012, 3); V = np.asarray(m[0]); return np.stack([V[:, 0], V[:, 2], -V[:, 1]], -1), m[1], None # an outline that hangs upright
def nook(rb, x0, x1, y0, y1, z0, z1, col, mid=(), shelf=(), front='x', t=.012): # a cabinet open at the front (toward -x or -z), so that there is something to see behind its door
    b = lambda a0, a1, b0, b1, c0, c1: rb('cab', a1 - a0, b1 - b0, c1 - c0, .002, (a0 + a1) / 2, (b0 + b1) / 2, (c0 + c1) / 2, col, 'paint', d=.5); b(x0, x1, y0, y0 + t, z0, z1); b(x0, x1, y1 - t, y1, z0, z1)
    if front == 'x': b(x1 - t, x1, y0 + t, y1 - t, z0, z1); b(x0, x1 - t, y0 + t, y1 - t, z0, z0 + t); b(x0, x1 - t, y0 + t, y1 - t, z1 - t, z1); [b(x0, x1 - t, y0 + t, y1 - t, m - t / 2, m + t / 2) for m in mid]; [b(x0 + .01, x1 - t, y - t / 2, y + t / 2, z0 + t, z1 - t) for y in shelf]
    else: b(x0, x1, y0 + t, y1 - t, z1 - t, z1); b(x0, x0 + t, y0 + t, y1 - t, z0, z1 - t); b(x1 - t, x1, y0 + t, y1 - t, z0, z1 - t); [b(x0 + t, x1 - t, y - t / 2, y + t / 2, z0 + .01, z1 - t) for y in shelf]
def card(plate, w, h, r, t, bev=.002): # an upright flat piece with round corners, its face toward the driver
    p = plate(rpoly([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], min(.49, r / min(w, h) * 1.6), 6) if r else [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], 0, t, bev, 2); V = np.asarray(p[0]); return np.stack([V[:, 0], V[:, 2], -V[:, 1]], -1), p[1], None
def rot3(m, at, s): V = np.asarray(m[0]); return np.stack([V[:, 1] * s, V[:, 0], V[:, 2]], -1) + np.asarray(at), m[1], m[2] # turned to stand out sideways
def rear(add, rb, plate): # the wall behind the driver with its sliding door, as it stands at the front end; at the other end the page turns it left for right (the door is .22 m off the middle)
    zw, dx, hw, top = 1.700, XC + .22, .322, LOW + 1.932; at = lambda m, x, y, z: (m[0] + [x, y, z], m[1], m[2]); sh = lambda x0, x1, y0, y1, nx, ny: surf(np.stack(list(np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny), indexing='ij')) + [np.full((nx, ny), zw)], -1))
    for a, b, y0, y1, n, m in ((XC - 1.7, dx - hw - .012, LOW, .95, 14, 16), (dx + hw + .012, XC + 1.7, LOW, .95, 14, 16), (dx - hw - .035, dx + hw + .035, top + .012, .95, 6, 8)): add('rear', (lambda q: (q[0] + [0, 0, .0006 if n == 6 else 0], q[1], q[2]))(sh(a, b, y0, y1, n, m)), 0x8a8d91, 'grain', 'back', look=EYE_, d=.5)
    c = 0xa5a9ac; L = 1.93
    for s in (-1, 1): rb('jamb', .014, L, .114, .003, dx + s * (hw + .007), LOW + L / 2, zw + .055, c, 'paint', g='back', d=.6); rb('case', .052, L + .052, .016, .005, dx + s * (hw + .027), LOW + L / 2 + .026, zw - .006, c, 'paint', g='back', d=.7); add('seal', tube([(dx + s * (hw - .001), LOW + .02, zw + .100), (dx + s * (hw - .001), LOW + L, zw + .100)], .0045, 8), BLACK, 'rubber', 'back', solid=1, d=.4)
    rb('jamb', hw * 2 + .028, .014, .114, .003, dx, top + .005, zw + .055, c, 'paint', g='back', d=.6); rb('case', hw * 2 + .006, .050, .0155, .005, dx, top + .026, zw - .006, c, 'paint', g='back', d=.7); rb('sill', hw * 2 + .02, .006, .24, .002, dx, LOW + .0085, zw + .025, 0x8c9092, 'metal', g='back', d=.6)
    for x in (dx - hw - .30, dx + hw + .18): add('seam', surf(np.array([[[x + s * .0014, y, zw - .0012] for y in (LOW, .9)] for s in (-1, 1)])), 0x1d1f21, 'rubber', 'back', look=EYE_, d=.3)
    rb('skirt', dx - hw - .06 - (XC - 1.14), .10, .012, .004, (dx - hw - .06 + XC - 1.14) / 2, LOW + .052, zw - .006, 0x55585c, 'rubber', g='back', d=.5); rb('skirt', XC + 1.14 - dx - hw - .06, .10, .012, .004, (dx + hw + .06 + XC + 1.14) / 2, LOW + .052, zw - .006, 0x55585c, 'rubber', g='back', d=.5)
    x = dx - hw - .13; add('hold', tube([(x, LOW + .86, zw), (x, LOW + .86, zw - .045), (x, LOW + .90, zw - .055), (x, LOW + 1.36, zw - .055), (x, LOW + 1.40, zw - .045), (x, LOW + 1.40, zw)], .012, 14), 0xc4c7ca, 'metal', 'back', solid=1); [add('hold', at(card(plate, .05, .05, .022, .006), x, LOW + y, zw), 0xb0b4b7, 'metal', 'back', solid=1, d=.5) for y in (.86, 1.40)]
    x = dx + hw + .115; add('swp', at(card(plate, .072, .118, .008, .008, .003), x, LOW + 1.14, zw), 0xd2d2cc, 'grain', 'back', solid=1); [(add.part('swk%d' % i, (x + s * .014, LOW + 1.145, zw - .012), .030), rb('swk', .024, .040, .008, .003, x + s * .014, LOW + 1.145, zw - .010, 0xe9e8e2, 'grain', .10 * s, g='back', d=.7), add.part()) for i, s in enumerate((-1, 1))]
    x, y = XC - .86, LOW + .30; add('ext', lathe([(.001, 0), (.060, 0), (.066, .008), (.066, .385), (.058, .425), (.030, .450), (.020, .462), (.020, .490), (.001, .490)], 30), 0xa8241c, 'paint', 'back', solid=1, at=[x, y, zw - .085], d=.9) # a fire extinguisher in its bracket
    add('exb', lathe([(.0675, 0), (.0675, .022)], 30), 0x2b2d30, 'metal', 'back', at=[x, y + .26, zw - .085], look=None, solid=1); rb('exb', .09, .05, .03, .004, x, y + .27, zw - .012, 0x2b2d30, 'metal', g='back', d=.5); add('exh', tube([(x + .02, y + .475, zw - .085), (x + .065, y + .47, zw - .10), (x + .088, y + .40, zw - .11), (x + .080, y + .20, zw - .11), (x + .074, y + .12, zw - .11)], .008, 10), 0x141517, 'rubber', 'back', solid=1, d=.6); rb('exl', .020, .012, .115, .003, x, y + .505, zw - .110, 0x1c1e20, 'metal', g='back', d=.5); rb('exl', .018, .008, .105, .003, x, y + .482, zw - .118, 0xb9bdc0, 'metal', g='back', d=.5); add('exp', at(card(plate, .085, .16, .006, .0016, .0005), x, y + .17, zw - .150), 0xe9e4d6, 'paint', 'back', solid=1, d=.6)
    # the leaf, a layer in front of the car's own: pressed panel, window in a rubber frame, pull handle, lock, steel at the foot
    zd = zw + .115; g = 'door'; w = 0x9a9ea1; rb('leaf', .670, 1.945, .018, .003, dx, LOW + .982, zd + .009, w, 'paint', g=g, d=.9); add('press', at(card(plate, .53, .74, .030, .006, .004), dx, LOW + .63, zd), w, 'paint', g, solid=1, d=.9); add('press', at(card(plate, .49, .70, .024, .0085, .002), dx, LOW + .63, zd), 0x92969a, 'paint', g, solid=1, d=.9)
    add('wrim', at(card(plate, .300, .500, .060, .010, .004), dx, LOW + 1.46, zd), BLACK, 'rubber', g, solid=1, d=.8); add('wpane', at(card(plate, .250, .450, .045, .0105, .0004), dx, LOW + 1.46, zd), 0x8b8d88, 'grain', g, solid=1, d=.9) # the window's roller blind is down
    rb('blbar', .232, .013, .010, .004, dx, LOW + 1.272, zd - .015, 0x3a3d40, 'rubber', g=g, d=.7); rb('blt', .030, .024, .004, .001, dx, LOW + 1.256, zd - .0165, 0x23262a, 'rubber', g=g, d=.6); [add('blr', tube([(dx + s * .119, LOW + 1.262, zd - .0125), (dx + s * .119, LOW + 1.655, zd - .0125)], .0032, 8), 0x3a3d40, 'metal', g, solid=1, d=.5) for s in (-1, 1)]
    x = dx + .262; add('esc', at(card(plate, .046, .235, .014, .004, .0015), x, LOW + .985, zd), 0xb4b8bb, 'metal', g, solid=1); add('pull', tube([(x, LOW + .90, zd), (x, LOW + .90, zd - .026), (x, LOW + .915, zd - .034), (x, LOW + 1.045, zd - .034), (x, LOW + 1.06, zd - .026), (x, LOW + 1.06, zd)], .0085, 14), 0xd0d3d5, 'metal', g, solid=1)
    add('esc', at(card(plate, .046, .070, .014, .004, .0015), x, LOW + 1.165, zd), 0xb4b8bb, 'metal', g, solid=1); add('turn', rot2(lathe([(.015, 0), (.015, .006), (.012, .008)], 20), [x, LOW + 1.165, zd - .004], PI), 0x8f9396, 'metal', g, solid=1); rb('turn', .007, .026, .012, .003, x, LOW + 1.165, zd - .016, 0xd8dadc, 'metal', g=g, d=.6)
    add('kick', at(card(plate, .60, .13, .010, .0025, .001), dx, LOW + .115, zd), 0xa9adb0, 'metal', g, solid=1, d=.8); [add('riv', rot2(lathe([(.005, 0), (.004, .0016)], 10), [dx + a, LOW + .115 + b, zd - .0024], PI), 0x6f7376, 'metal', g, solid=1, d=.4) for a in (-.28, 0, .28) for b in (-.05, .05)]
def disc(s, r, n): t = np.arange(n) / n * 2 * PI; q = PL.at(s); tx = np.array([q[3], 0, -q[2]]); up = np.array([-q[2] * LEAN / .3, 1, -q[3] * LEAN / .3]); up /= np.linalg.norm(up); return r * (np.cos(t)[:, None] * tx + np.sin(t)[:, None] * up)
def rot2(m, at, ry=0, rx=PI / 2, rz=0): P = rot(m[0], rx, 0, rz); return rot(P, 0, ry) + np.asarray(at), m[1], m[2]
def latch(add, rb, x, y, z, front=0):
    if front: rb('lat', .046, .072, .006, .006, x, y, z, 0x2e3134, 'paint'); rb('lat', .018, .052, .010, .004, x, y, z - .005, 0xb9bdc0, 'metal'); return
    rb('lat', .006, .072, .046, .006, x, y, z, 0x2e3134, 'paint'); rb('lat', .010, .052, .018, .004, x - .005, y, z, 0xb9bdc0, 'metal')
def label(add, x, y, z, w, h, k): add('label', (np.array([[x, y - h / 2, z - w / 2], [x, y - h / 2, z + w / 2], [x, y + h / 2, z + w / 2], [x, y + h / 2, z - w / 2]]), [(0, 1, 2, 3)], np.array([[0, 0], [1, 0], [1, 1.], [0, 1.]])), 0xffffff, 'sheet:' + k, look=np.array([-2., y, z]), d=.5)
def phone(add, rb, c=(-.585, YB, -.17), ry=.30):
    c = np.array(c); put = lambda P: rot(P, 0, ry) + c; W = 0xd6d3c8
    q = lambda n, w, h, d, r, x, y, z, col, rx=0: rb(n, w, h, d, r, *put(np.array([[x, y, z]]))[0], col, 'grain', rx, ry, 0, d=1.2)
    q('ph', .078, .030, .205, .010, 0, .015, 0, W); q('ph', .050, .020, .110, .008, 0, .034, 0, W)
    add.part('phone', put(np.array([[0, .045, 0]]))[0], .085); q('hs', .048, .024, .070, .011, 0, .056, -.078, W, -.12); q('hs', .048, .024, .070, .011, 0, .056, .078, W, .12); add('hs', surf_(put, [(-.018, .064), (.018, .064), (.018, .082), (-.018, .082)]), W, 'grain', solid=1, d=1.2); add.part()
    t = np.linspace(0, 1, 260); L = np.stack([np.interp(t, [0, .3, .6, 1], [.0, .055, .075, .036]), np.interp(t, [0, .15, .3, .8, 1], [.040, .014, .010, .010, .012]), np.interp(t, [0, .3, .65, 1], [.112, .128, .040, -.03])], -1); a = t * 34 * 2 * PI; T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); u = np.cross(T, [0, 1, 0]); u /= np.linalg.norm(u, axis=1, keepdims=True); v = np.cross(T, u); add('cord', tube(put(L + .0062 * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * v)), .0021, 5), W, 'grain', solid=1, d=.5)
def surf_(put, c):  # the handset's bow between ear and mouth piece
    z = np.linspace(-.095, .095, 14); h = .012 * np.cos(z / .095 * PI / 2); P = np.array([[(x, y + h[i] - .004, z[i]) for x, y in rpoly(c, .3, 3)] for i in range(14)]); n = P.shape[1]; f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(13) for j in range(n)] + [tuple(range(n))[::-1], tuple(range(13 * n, 14 * n))]; return put(P.reshape(-1, 3)), f, None
CLOTH = 0x5c4643
def foldseat(add, rb):
    x, y, z = 1.08, FLOOR + .44, .38; SH = 0x9c958b
    WARM = 0x9c958b; bx = lambda w, h, d, px, y_, z_, c, l='grain', q=.8, n=14: (lambda m: add('fslab', (m[0] + [x, y_, z_], m[1], None), c, l, solid=1, d=q))(puff(w, h, d, px, n))
    # after the photo: one tall upholstered slab like a suitcase, lighter faces and a dark band round its edge, a slot for the hand on top, a slit down the back and a strap across it
    bx(.392, .775, .112, 9, FLOOR + .625, z + .112, WARM); bx(.402, .765, .062, 10, FLOOR + .625, z + .112, 0x4a4c46); rb('fslot', .150, .010, .030, .004, x, FLOOR + 1.0095, z + .112, 0x17181a, 'rubber', d=.4); rb('fbar', .130, .012, .012, .005, x, FLOOR + 1.0135, z + .112, 0x6c6f72, 'metal', d=.4)
    rb('fslit', .006, .36, .004, .001, x - .03, FLOOR + .76, z + .1685, 0x141516, 'rubber', d=.4); [rb('fstrap', .024, h, .004, .001, x + dx, FLOOR + yy, z + .1705, 0x1d1f21, 'rubber', 0, 0, r, d=.5) for h, dx, yy, r in ((.41, .0, .47, 1.12), (.34, -.03, .42, 0))]; rb('fbuck', .045, .034, .010, .003, x - .03, FLOOR + .475, z + .173, 0xa9adb0, 'metal', d=.4)
    for s in (-1, 1): add('fhinge', rot3(lathe([(.026, 0), (.026, .008), (.018, .011)], 22), [x + s * .200, FLOOR + .455, z + .085], s), 0x55595d, 'metal', solid=1, d=.4)
    rb('fpost', .090, .25, .060, .008, x, FLOOR + .125, z + .112, 0x202224, 'metal', d=.4); rb('ffoot', .22, .014, .16, .004, x, FLOOR + .008, z + .112, 0x2e3134, 'metal', d=.4)
    P, f, u = puff(.335, .275, .075, 5, 12); add('fcush', (P + [x, FLOOR + .83, z + .050], f, None), CLOTH, 'cloth', solid=1)
    # the pan, upright when it is away (it turns about its lower edge): shell outside, cushion inside
    P, f, u = puff(.385, .37, .052, 6, 14); add('pan', (P + [0, .185, -.020], f, None), SH, 'grain', 'fold', solid=1); P, f, u = puff(.335, .325, .072, 5, 12); add('pcush', (P + [0, .185, .016], f, None), CLOTH, 'cloth', 'fold', solid=1); rb('ppull', .10, .018, .006, .003, 0, .335, -.040, 0x2e3134, 'rubber', g='fold')
def driver(add, rb, CLOTH=CLOTH, SH=0x6d7175, hips=0x4b4540, hwp=(.215, .232, .248, .238, .206, .176, .160, .128), strap=0):
    S = 'seat'; w = lambda n, a, m, c, l, **k: add(n, a, c, l, S, **k)
    rb('col', .14, .22, .14, .02, 0, .165, .04, 0x2b2d30, 'metal', g=S, d=.5); rb('swv', .34, .035, .34, .012, 0, .070, .04, 0x3b3e42, 'metal', g=S, d=.5); rb('pan1', .45, .070, .45, .022, 0, .290, .0, 0x7a7e82, 'grain', g=S, d=.8)
    add('lev', tube([(.235, .30, -.02), (.255, .30, -.08), (.258, .305, -.15)], .006, 10), 0x1c1e20, 'metal', S, solid=1); add('levk', puffat(.022, .020, .050, (.258, .305, -.165)), 0x111213, 'rubber', S, solid=1)
    # cushion in two parts, higher at the sides
    def cush(wd, h, d, y, z, n, lift):
        P, f, _ = puff(wd, h, d, 5, n); u = P[:, 0] / (wd / 2); top = sst(P[:, 1] / h + .5); P[:, 1] += top * (lift * np.abs(u) ** 3 - .006 * (1 - u * u)); return P + [0, y, z], f, None
    add('cush', cush(.50, .125, .33, .385, .03, 18, .026), CLOTH, 'cloth', S, solid=1, d=1.3); add('cush', cush(.485, .115, .150, .378, -.212, 14, .018), CLOTH, 'cloth', S, solid=1, d=1.3)
    # the back: one tall piece, waisted, narrower at the head, its sides drawn forward; a hard shell behind it
    n, m = 46, 40; Y = .5 - .5 * np.cos(np.linspace(0, PI, n)); Y = .5 * Y + .5 * np.linspace(0, 1, n); H = .86; hw = np.interp(Y, [0, .12, .35, .58, .70, .80, .92, 1], hwp); th = np.interp(Y, [0, .2, .5, .72, .85, 1], [.062, .072, .060, .050, .062, .050]); rows = []
    k = np.minimum(1, np.minimum(Y / .05, (1 - Y) / .10)); rnd = np.sqrt(np.maximum(.015, 1 - (1 - k) ** 2)); a = (np.arange(m) + .5) / m * 2 * PI
    for i in range(n):
        c, s = np.cos(a), np.sin(a); x = np.sign(c) * np.abs(c) ** .62 * hw[i] * (.60 + .40 * rnd[i]); zz = np.sign(s) * np.abs(s) ** .62 * th[i] * rnd[i]; bol = .040 * np.abs(x / hw[i]) ** 3 * np.interp(Y[i], [0, .3, .6, .78, 1], [.8, 1, .8, .45, .3]); lum = .016 * math.exp(-((Y[i] - .24) / .14) ** 2) * (1 - (x / hw[i]) ** 2); rows.append(np.c_[x, np.full(m, Y[i] * H), zz - bol - lum * (s < 0)])
    A = np.array(rows); f = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m)] + [tuple(range(m))[::-1], tuple(range((n - 1) * m, n * m))]; P = A.reshape(-1, 3); tilt = lambda P: rot(P, .16) + [0, .435, .205]
    add('back', (tilt(P), f, None), CLOTH, 'cloth', S, solid=1, d=1.3)
    B = A[2:-2].copy(); ctr = B[..., 2].copy(); B[..., 0] *= .965; q = B[:, np.sin(a) > -.05]; o = np.argsort(-q[0, :, 0]); q = q[:, o]; q[..., 2] += .012; inner = q.copy(); inner[..., 2] -= .02; q2 = np.concatenate([inner[:, :1], q, inner[:, -1:]], 1); add('bshell', surf(tilt(q2.reshape(-1, 3)).reshape(q2.shape)), SH, 'grain', S, look=np.array([0, .8, 4.]), d=1.)
    for s in (-1, 1): add('arm', puffat(.070, .066, .330, (s * .300, .615, -.005), 4, 10), CLOTH, 'cloth', S, solid=1); rb('armp', .028, .20, .055, .010, s * .287, .515, .145, 0x3a3d40, 'metal', g=S, d=.6); rb('armu', .050, .014, .29, .005, s * .300, .580, -.002, SH, 'grain', g=S, d=.6)
    for s in (-1, 1) if hips else (): w_ = puff(.055, .40, .215, 4, 12); V = rot(w_[0], .16) + [s * .236, .625, .205]; add('wing', (V, w_[1], None), hips, 'cloth', S, solid=1, d=1.) # darker cloth round the hips, as in the photo
    if strap: # a black belt holds the head rest to the back
        Q = np.array([np.interp(strap + dy, Y, np.arange(n)) for dy in (-.030, -.026, .026, .030)]); i_ = Q.astype(int); u_ = (Q - i_)[:, None, None]; R_ = A[i_] * (1 - u_) + A[i_ + 1] * u_; c_ = R_.mean(1, keepdims=True); R_ = c_ + (R_ - c_) * np.array([1.0, 1.035, 1.035, 1.0])[:, None, None]; R_ = np.concatenate([R_, R_[:, :1]], 1); add('strap', surf(tilt(R_.reshape(-1, 3)).reshape(R_.shape)), 0x121315, 'rubber', S, look=None, solid=1, d=.8)
    rb('hookb', .11, .018, .010, .004, 0, 1.18, .405, 0x2b2d30, 'rubber', g=S, d=.4)
def puffat(w, h, d, at, p=4, n=8): P, f, _ = puff(w, h, d, p, n); return P + np.array(at), f, None # no map of its own: upper and lower side would share one patch of light
