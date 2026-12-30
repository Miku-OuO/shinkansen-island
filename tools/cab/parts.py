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
    # rounded shoulders that fill the corners between the housing and the side walls: on the right with a pocket and the green push button
    e0, e1 = F(0, YB, .02), F(PL.L, YB, .02)
    add('shoulder', plate([(e1[0] + .012, e1[2] + .015), (1.16, -.44), (wall(-.42, 1, .02), -.40), (wall(-1.05, 1, .02), -1.05), (e1[0] + .02, e1[2] - .34)], YB - .015, -.292, .042, 6), 0x7b7e83, 'grain', solid=1, d=.8)
    add('shoulder', plate([(e0[0] - .012, e0[2] + .015), (-.75, -.74), (wall(-.72, -1, .02), -.72), (wall(-1.15, -1, .02), -1.15), (e0[0] - .03, e0[2] - .30)], YB - .015, -.292, .036, 6), 0x7b7e83, 'grain', solid=1, d=.8)
    ry = -.36; c, s = math.cos(ry), math.sin(ry); bx = np.array([1.16, -.42, -.420])
    add('knob', rot2(lathe([(.034, 0), (.034, .006), (.029, .008), (.027, .012)], 30), bx, ry), 0xc9ccce, 'metal', solid=1); add('push', rot2(lathe([(.026, .010), (.0275, .016), (.026, .026), (.018, .032), (.002, .034)], 30), bx, ry), 0x1f8d5c, 'paint', solid=1)
    # ---------- desk ----------
    inn, tn, _ = crom(DA, 90); wx = lambda s, z: float(wall(z, s, .02)); A = inn.copy(); A[-1, 0] = wx(1, A[-1, 1]); q = F(PL.L * np.linspace(1, 0, 24), YB, -.06); A = A[(A[:, 1] < -.015) | (A[:, 0] > 0)]; poly = [tuple(p) for p in A] + [(wx(1, -.6), -.6)] + [(p[0], p[2]) for p in q] + [(wx(-1, -.88), -.88), (wx(-1, -.3), -.3), (wx(-1, A[0, 1]), A[0, 1])]
    add('desk', plate(poly, YB - .040, YB, .015, 5), DESK, 'paint', solid=1, d=1.2)
    inn, tn = inn[(inn[:, 1] < -.015) | (inn[:, 0] > 0)], tn[(inn[:, 1] < -.015) | (inn[:, 0] > 0)]; nn = np.c_[tn[:, 1], -tn[:, 0]]; nn *= np.sign((nn * ([0, -1.2] - inn)).sum(1).mean()); rows = []
    for d, y in [(.030, YB - .036), (.034, YB - .050), (.030, YB - .066), (.034, YB - .085), (.052, YB - .125), (.080, YB - .150), (.12, YB - .160), (.26, YB - .162)]: rows.append(np.c_[inn[:, 0] + nn[:, 0] * d, np.full(len(inn), y), inn[:, 1] + nn[:, 1] * d])
    add('apron', surf(np.stack(rows, 1)), 0x63666b, 'grain', look=EYE_ + [0, -.6, 0], d=.8)
    for x0, z0, x1, z1 in ((-.245, -.409, -.262, -.86), (.262, -.404, .29, -.93)): q = np.linspace(0, 1, 8)[:, None]; L = np.array([x0, z0]) * (1 - q) + np.array([x1, z1]) * q; add('seam', surf(np.stack([np.c_[L[:, 0] - .0011, np.full(8, YB + .0007), L[:, 1]], np.c_[L[:, 0] + .0011, np.full(8, YB + .0007), L[:, 1]]], 1)), 0x33363c, 'rubber', look=EYE_ + [0, 2, 0], d=.25)
    # the dark hollow under the desk: back plate, side plates, a sloping foot rest, orange rails that keep the feet off the pedals' casing
    rb('void', 2.35, .62, .03, .004, .30, FLOOR + .30, -1.02, 0x232527, 'paint', d=.35); rb('kick', .03, .50, .62, .008, -.62, FLOOR + .245, -.62, 0x3a3d40, 'grain', d=.35); rb('kick', .03, .50, .56, .008, .74, FLOOR + .245, -.66, 0x3a3d40, 'grain', d=.35)
    rb('rest', .92, .022, .36, .006, .06, FLOOR + .10, -.74, 0x3c3f42, 'rubber', .42, d=.6); rb('pedal', .085, .016, .16, .006, .19, FLOOR + .185, -.70, 0x6c7074, 'metal', .55)
    for i in range(7): rb('rib', .88, .005, .009, .002, .06, FLOOR + .036 + i * .0195 + .012, -.60 - i * .0435, 0x25272a, 'rubber', .42, d=.35)
    for x in (-.34, .50): add('rail', tube(np.stack([np.full(18, x), np.interp(np.linspace(0, 1, 18), [0, .2, .45, 1], [FLOOR + .014, FLOOR + .03, FLOOR + .13, FLOOR + .43]), np.interp(np.linspace(0, 1, 18), [0, .2, .45, 1], [-.14, -.30, -.45, -.54])], -1), .0115, 12), 0xc9431f, 'paint', solid=1)
    # ---------- left: a console with a sloping black panel of breakers and meters, a telephone, a small box with a read-out ----------
    Z = np.linspace(-.70, .64, 30); prof = [(-.655, FLOOR), (-.655, -.572), (-.660, -.556), (-.674, -.547), (-.690, -.540), (-.700, -.530), (-.792, -.372), (-.800, -.362), (-.814, -.356), (-1.12, -.352)]
    P = np.stack([np.c_[np.full(len(Z), x), np.full(len(Z), y), Z] for x, y in prof], 1); P[:, -1, 0] = np.minimum(-.83, wall(Z, -1, .0)); add('console', surf(P), 0x808488, 'grain', look=EYE_, d=.7); end = P[-1]; add('cheek', (np.vstack([end, [[-1.12, FLOOR, .64]]]), [tuple(range(len(end) + 1))], None), 0x808488, 'grain', look=np.array([-.8, -.6, 3.]), d=.7)
    a = math.atan2(.158, .092); plq = lambda z, u, d=0: np.stack(np.broadcast_arrays(-.700 - .092 * u + math.sin(a) * d, -.530 + .158 * u + math.cos(a) * d, z), -1) # on the sloping face: along the car, up the slope, out of it
    G = np.meshgrid(np.linspace(-.62, .56, 12), np.linspace(.06, .94, 4), indexing='ij'); add('board', surf(plq(G[0], G[1], .0015), uv=np.stack([1 - (G[0] + .62) / 1.18, (G[1] - .06) / .88], -1)), 0xffffff, 'sheet:board', look=EYE_, d=1.)
    q = rpoly([(-.632, .03), (.572, .03), (.572, .97), (-.632, .97)], .04, 4); q = np.concatenate([q, q[:1]]); ctr = q.mean(0); add('rim', surf(np.stack([plq(q[:, 0] + np.sign(q[:, 0] - ctr[0]) * k, q[:, 1] + np.sign(q[:, 1] - ctr[1]) * k / .18, d) for k, d in ((-.004, .001), (-.003, .006), (.003, .0075), (.008, .005), (.009, 0))], 1)), 0x3a3d40, 'grain', look=EYE_, d=.6)
    for i in range(16): # breaker levers stand out of the board
        z = -.56 + (i % 8) * .044; u = .30 + (i // 8) * .36; rb('brk', .010, .017, .011, .0025, *plq(z, u + .02 * (i % 3 == 1), .008), 0xe3e0d6 if i % 5 else 0xb9532f, 'paint', 0, 0, a - PI / 2 + PI, d=.5)
    phone(add, rb)
    rb('box', .13, .105, .085, .014, -.735, -.300, -.575, 0x6d7074, 'grain', 0, .62, 0, d=.8); add('boxs', (rot(np.array([[-.045, -.026, .0434], [.045, -.026, .0434], [.045, .026, .0434], [-.045, .026, .0434]]), 0, .62) + [-.735, -.300, -.575], [(0, 1, 2, 3)], np.array([[0, 0], [1, 0], [1, 1], [0, 1.]])), 0xffffff, 'sheet:box', look=EYE_, d=.5)
    # ---------- right: a low cabinet with doors, boxes on it, a tall locker, the folding seat's frame ----------
    cx0, z0, z1 = 1.285, -.40, .50; W = 1.70; rb('cab', W - cx0, .615, z1 - z0, .010, (W + cx0) / 2, FLOOR + .045 + .3075, (z0 + z1) / 2, 0x85898d, 'paint', d=.5); rb('plinth', W - cx0 - .03, .05, z1 - z0 - .02, .003, (W + cx0) / 2 + .015, FLOOR + .025, (z0 + z1) / 2, 0x26282a, 'paint', d=.25); rb('top', W - cx0 + .018, .020, z1 - z0 + .02, .008, (W + cx0) / 2 - .006, FLOOR + .670, (z0 + z1) / 2, 0x9a9ea2, 'grain', d=.7)
    for i in range(2): z = z0 + .225 + i * .45; rb('door', .012, .555, .432, .006, cx0 - .004, FLOOR + .345, z, 0x8f9397, 'paint', d=.8); latch(add, rb, cx0 - .011, FLOOR + .545, z + (.16 if i else -.16))
    for i in range(6): rb('vent', .003, .006, .20, .001, cx0 - .0105, FLOOR + .13 + i * .014, z0 + .225, 0x1b1d1f, 'rubber', d=.2)
    rb('unit', .27, .20, .30, .020, 1.50, FLOOR + .782, -.20, 0xb4b6b4, 'grain', d=.8); add('units', (np.array([[1.3638, FLOOR + .72, -.31], [1.3638, FLOOR + .72, -.09], [1.3638, FLOOR + .85, -.09], [1.3638, FLOOR + .85, -.31]]), [(0, 1, 2, 3)], np.array([[0, 0], [1, 0], [1, 1.], [0, 1.]])), 0xffffff, 'sheet:unit', look=EYE_, d=.6)
    rb('unit', .26, .13, .24, .014, 1.505, FLOOR + .747, .105, 0x5d6165, 'grain', d=.7); [rb('fin', .006, .070, .010, .002, 1.3735, FLOOR + .747, .02 + i * .021, 0x35383b, 'grain', d=.3) for i in range(9)]
    rb('high', .235, 1.42, .60, .012, 1.585, FLOOR + .71, .855, 0x85898d, 'paint', d=.45)
    for y, h in ((FLOOR + .30, .52), (FLOOR + .97, .80)): rb('door', .012, h, .565, .006, 1.463, y, .855, 0x8f9397, 'paint', d=.7); latch(add, rb, 1.456, y + h * .30, .64)
    label(add, 1.4555, FLOOR + 1.29, .855, .16, .032, 'lab1'); label(add, cx0 - .0105, FLOOR + .585, z0 + .225, .10, .022, 'lab2'); label(add, cx0 - .0105, FLOOR + .585, z0 + .675, .10, .022, 'lab3')
    foldseat(add, rb)
    # ---------- floor, steps, rear wall ----------
    X = np.linspace(XC - 1.46, XC + 1.46, 30); Z = np.linspace(-1.06, .84, 20); G = np.meshgrid(X, Z, indexing='ij'); add('floor', surf(np.stack([G[0], np.full_like(G[0], FLOOR), G[1]], -1)), 0x4a4e4d, 'floor', look=EYE_, d=.7)
    rise = (FLOOR - LOW) / 3
    for i in range(3):
        z = .84 + i * .22; y = FLOOR - i * rise; q = np.array([y, y - .02, y - .03, y - rise]); add('riser', surf(np.stack([np.c_[X, np.full(len(X), v), np.full(len(X), z)] for v in q], 1)), 0x5b5e62, 'grain', look=np.array([.3, -1., 5.]), d=.5)
        zs = np.linspace(z, z + .22 if i < 2 else 1.75, 4); G = np.meshgrid(X, zs, indexing='ij'); add('floor', surf(np.stack([G[0], np.full_like(G[0], y - rise + (.002 if i == 2 else 0)), G[1]], -1)), 0x4a4e4d, 'floor', look=EYE_, d=.6); rb('nose', 2.7, .010, .034, .003, XC, y + .001, z - .014, 0xc79f2c, 'rubber', d=.5)
    rb('plat', .62, .055, .86, .008, 0, FLOOR + .0275, .20, 0x54575a, 'metal', d=.6); [rb('nose', .60, .0025, .028, .001, 0, FLOOR + .0558, .20 + s * .405, 0x2a2c2e, 'rubber', d=.4) for s in (-1, 1)]
    for s in (-1, 1): rb('lock', .30, 1.52, .46, .012, XC + s * 1.295, LOW + .76, 1.46, 0x85898d, 'paint', d=.45); rb('door', .26, 1.38, .012, .006, XC + s * 1.285, LOW + .76, 1.226, 0x8f9397, 'paint', d=.6); latch(add, rb, XC + s * 1.20, LOW + .95, 1.219, 1)
    G = np.meshgrid(np.linspace(XC - 1.7, XC + 1.7, 24), np.linspace(LOW, .95, 18), indexing='ij'); add('rear', surf(np.stack([G[0], G[1], np.full_like(G[0], ZB - .012)], -1)), 0x7a7d82, 'grain', 'back', look=EYE_, d=.4)
    rb('rdoor', .70, 1.98, .035, .008, XC + .2, LOW + .99, ZB - .028, 0x8f9397, 'paint', g='back', d=.6); rb('pane', .20, .52, .008, .02, XC + .2, LOW + 1.45, ZB - .048, 0x0b0d10, 'paint', g='back', d=.4); rb('pull', .025, .16, .02, .008, XC - .08, LOW + 1.0, ZB - .052, 0xb7bbbe, 'metal', g='back')
    # ---------- ceiling ----------
    n_ = shell(93, .1, .1) - shell(93, .1, 0); n_ /= np.linalg.norm(n_); rz = math.atan2(n_[0], -n_[1]); rx_ = -math.atan2(float(tab(TOP, .16) - tab(TOP, .04)), .12)
    o = shell(93, .1, .008); rb('lampf', .30, .016, .060, .007, *o, 0xb9bcbe, 'paint', rx_, 0, rz); o = shell(93, .1, .0165); rb('lamp', .272, .005, .030, .002, *o, 0xf6f4ee, 'glow', rx_, 0, rz, d=.3)
    o = shell(76, .62, .004); add('spk', rot2(lathe([(.070, 0), (.070, .003), (.066, .006), (.058, .006), (.056, .003), (.002, .003)], 40), o, 0, PI + .0, .20), 0x55585c, 'grain', solid=1)
    for i in range(7):
        for j in range(7):
            u, v = (i - 3) * .014, (j - 3) * .014
            if u * u + v * v < .0021: add('hole', rot2(lathe([(.0036, .0045), (.0030, .0048)], 8), shell(76, .62, .004) + rot([[u, 0, v]], PI, 0, .20)[0], 0, PI, .20), 0x0a0b0c, 'rubber', solid=1, d=.12)
    for s in (-1, 1): b = shell(90 + s * 46, .52, .0); t = np.linspace(0, 1, 16); q = np.stack([shell(90 + s * 46, .42 + .24 * t[k], .012 + .042 * min(1, math.sin(t[k] * PI) * 2.2)) for k in range(16)]); add('grab', tube(q, .0085, 12), 0xc4c7ca, 'metal', solid=1)
    driver(add, rb)
def disc(s, r, n): t = np.arange(n) / n * 2 * PI; q = PL.at(s); tx = np.array([q[3], 0, -q[2]]); up = np.array([-q[2] * LEAN / .3, 1, -q[3] * LEAN / .3]); up /= np.linalg.norm(up); return r * (np.cos(t)[:, None] * tx + np.sin(t)[:, None] * up)
def rot2(m, at, ry=0, rx=PI / 2, rz=0): P = rot(m[0], rx, 0, rz); return rot(P, 0, ry) + np.asarray(at), m[1], m[2]
def latch(add, rb, x, y, z, front=0):
    if front: rb('lat', .046, .072, .006, .006, x, y, z, 0x2e3134, 'paint'); rb('lat', .018, .052, .010, .004, x, y, z - .005, 0xb9bdc0, 'metal'); return
    rb('lat', .006, .072, .046, .006, x, y, z, 0x2e3134, 'paint'); rb('lat', .010, .052, .018, .004, x - .005, y, z, 0xb9bdc0, 'metal')
def label(add, x, y, z, w, h, k): add('label', (np.array([[x, y - h / 2, z - w / 2], [x, y - h / 2, z + w / 2], [x, y + h / 2, z + w / 2], [x, y + h / 2, z - w / 2]]), [(0, 1, 2, 3)], np.array([[0, 0], [1, 0], [1, 1.], [0, 1.]])), 0xffffff, 'sheet:' + k, look=np.array([-2., y, z]), d=.5)
def phone(add, rb):
    c, ry = np.array([-.585, YB, -.17]), .30; put = lambda P: rot(P, 0, ry) + c; W = 0xd6d3c8
    q = lambda n, w, h, d, r, x, y, z, col, rx=0: rb(n, w, h, d, r, *put(np.array([[x, y, z]]))[0], col, 'grain', rx, ry, 0, d=1.2)
    q('ph', .078, .030, .205, .010, 0, .015, 0, W); q('ph', .050, .020, .110, .008, 0, .034, 0, W)
    q('hs', .048, .024, .070, .011, 0, .056, -.078, W, -.12); q('hs', .048, .024, .070, .011, 0, .056, .078, W, .12); add('hs', surf_(put, [(-.018, .064), (.018, .064), (.018, .082), (-.018, .082)]), W, 'grain', solid=1, d=1.2)
    t = np.linspace(0, 1, 260); L = np.stack([np.interp(t, [0, .3, .6, 1], [.0, .055, .075, .036]), np.interp(t, [0, .15, .3, .8, 1], [.040, .014, .010, .010, .012]), np.interp(t, [0, .3, .65, 1], [.112, .128, .040, -.03])], -1); a = t * 34 * 2 * PI; T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); u = np.cross(T, [0, 1, 0]); u /= np.linalg.norm(u, axis=1, keepdims=True); v = np.cross(T, u); add('cord', tube(put(L + .0062 * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * v)), .0021, 5), W, 'grain', solid=1, d=.5)
def surf_(put, c):  # the handset's bow between ear and mouth piece
    z = np.linspace(-.095, .095, 14); h = .012 * np.cos(z / .095 * PI / 2); P = np.array([[(x, y + h[i] - .004, z[i]) for x, y in rpoly(c, .3, 3)] for i in range(14)]); n = P.shape[1]; f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(13) for j in range(n)] + [tuple(range(n))[::-1], tuple(range(13 * n, 14 * n))]; return put(P.reshape(-1, 3)), f, None
CLOTH = 0x65403d
def foldseat(add, rb):
    x, y, z = 1.08, FLOOR + .44, .38; SH = 0x8a8e92
    rb('fframe', .37, .50, .055, .022, x, FLOOR + .45, z + .085, SH, 'grain', d=.8); rb('fpost', .05, .22, .05, .008, x - .12, FLOOR + .11, z + .085, 0x35383b, 'metal', d=.4); rb('fpost', .05, .22, .05, .008, x + .12, FLOOR + .11, z + .085, 0x35383b, 'metal', d=.4)
    P, f, u = puff(.385, .285, .060, 4.2, 14); add('fback', (P + [x, FLOOR + .855, z + .090], f, P[:, [0, 1]]), SH, 'grain', solid=1, d=.8); P, f, u = puff(.335, .235, .080, 5, 12); add('fcush', (P + [x, FLOOR + .855, z + .058], f, P[:, [0, 1]]), CLOTH, 'cloth', solid=1); rb('fhin', .28, .03, .03, .01, x, FLOOR + .712, z + .088, 0x2e3134, 'metal', d=.4)
    # the pan, upright when it is away (it turns about its lower edge): shell outside, cushion inside
    P, f, u = puff(.385, .37, .052, 4.2, 14); add('pan', (P + [0, .185, -.020], f, P[:, [0, 1]]), SH, 'grain', 'fold', solid=1); P, f, u = puff(.335, .325, .072, 5, 12); add('pcush', (P + [0, .185, .016], f, P[:, [0, 1]]), CLOTH, 'cloth', 'fold', solid=1); rb('ppull', .10, .018, .006, .003, 0, .335, -.040, 0x2e3134, 'rubber', g='fold')
def driver(add, rb):
    S = 'seat'; SH = 0x6d7175; w = lambda n, a, m, c, l, **k: add(n, a, c, l, S, **k)
    rb('col', .14, .22, .14, .02, 0, .165, .04, 0x2b2d30, 'metal', g=S, d=.5); rb('swv', .34, .035, .34, .012, 0, .070, .04, 0x3b3e42, 'metal', g=S, d=.5); rb('pan1', .45, .070, .45, .022, 0, .290, .0, 0x7a7e82, 'grain', g=S, d=.8)
    add('lev', tube([(.235, .30, -.02), (.255, .30, -.08), (.258, .305, -.15)], .006, 10), 0x1c1e20, 'metal', S, solid=1); add('levk', puffat(.022, .020, .050, (.258, .305, -.165)), 0x111213, 'rubber', S, solid=1)
    # cushion in two parts, higher at the sides
    def cush(wd, h, d, y, z, n, lift):
        P, f, _ = puff(wd, h, d, 5, n); u = P[:, 0] / (wd / 2); top = sst(P[:, 1] / h + .5); P[:, 1] += top * (lift * np.abs(u) ** 3 - .006 * (1 - u * u)); return P + [0, y, z], f, np.c_[P[:, 0], P[:, 2]]
    add('cush', cush(.50, .125, .33, .385, .03, 18, .026), CLOTH, 'cloth', S, solid=1, d=1.3); add('cush', cush(.485, .115, .150, .378, -.212, 14, .018), CLOTH, 'cloth', S, solid=1, d=1.3)
    # the back: one tall piece, waisted, narrower at the head, its sides drawn forward; a hard shell behind it
    n, m = 46, 40; Y = .5 - .5 * np.cos(np.linspace(0, PI, n)); Y = .5 * Y + .5 * np.linspace(0, 1, n); H = .86; hw = np.interp(Y, [0, .12, .35, .58, .70, .80, .92, 1], [.215, .232, .248, .238, .206, .176, .160, .128]); th = np.interp(Y, [0, .2, .5, .72, .85, 1], [.062, .072, .060, .050, .062, .050]); rows = []
    k = np.minimum(1, np.minimum(Y / .05, (1 - Y) / .10)); rnd = np.sqrt(np.maximum(.015, 1 - (1 - k) ** 2)); a = (np.arange(m) + .5) / m * 2 * PI
    for i in range(n):
        c, s = np.cos(a), np.sin(a); x = np.sign(c) * np.abs(c) ** .62 * hw[i] * (.60 + .40 * rnd[i]); zz = np.sign(s) * np.abs(s) ** .62 * th[i] * rnd[i]; bol = .040 * np.abs(x / hw[i]) ** 3 * np.interp(Y[i], [0, .3, .6, .78, 1], [.8, 1, .8, .45, .3]); lum = .016 * math.exp(-((Y[i] - .24) / .14) ** 2) * (1 - (x / hw[i]) ** 2); rows.append(np.c_[x, np.full(m, Y[i] * H), zz - bol - lum * (s < 0)])
    A = np.array(rows); f = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m)] + [tuple(range(m))[::-1], tuple(range((n - 1) * m, n * m))]; P = A.reshape(-1, 3); tilt = lambda P: rot(P, .16) + [0, .435, .205]
    s_ = np.tile(np.where(np.sin(a) < 0, 1, -1), n); add('back', (tilt(P), f, np.c_[P[:, 0] * s_, P[:, 1]]), CLOTH, 'cloth', S, solid=1, d=1.3)
    B = A[2:-2].copy(); ctr = B[..., 2].copy(); B[..., 0] *= .965; q = B[:, np.sin(a) > -.05]; o = np.argsort(-q[0, :, 0]); q = q[:, o]; q[..., 2] += .012; inner = q.copy(); inner[..., 2] -= .02; q2 = np.concatenate([inner[:, :1], q, inner[:, -1:]], 1); add('bshell', surf(tilt(q2.reshape(-1, 3)).reshape(q2.shape)), SH, 'grain', S, look=np.array([0, .8, 4.]), d=1.)
    for s in (-1, 1): add('arm', puffat(.070, .066, .330, (s * .300, .615, -.005), 4, 10), CLOTH, 'cloth', S, solid=1); rb('armp', .028, .20, .055, .010, s * .287, .515, .145, 0x3a3d40, 'metal', g=S, d=.6); rb('armu', .050, .014, .29, .005, s * .300, .580, -.002, SH, 'grain', g=S, d=.6)
    rb('hookb', .11, .018, .010, .004, 0, 1.18, .405, 0x2b2d30, 'rubber', g=S, d=.4)
def puffat(w, h, d, at, p=4, n=8): P, f, _ = puff(w, h, d, p, n); return P + np.array(at), f, np.c_[P[:, 0], P[:, 2]]
