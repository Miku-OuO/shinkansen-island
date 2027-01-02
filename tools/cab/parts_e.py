# The cabs of the East Japan kind (E5 and H5, E6, E7 and W7, E8) and of the 500 (PILL), after photos that 阿哲 sent: E5 (two), E8, E7 (at night), 500 (three). One shape, the colours of each series; E6 follows E5.
# The same way of writing as parts.py, from which the lockers, the rear wall, the telephone and the driver's seat come.
from frame import *
import parts as N; from parts import BLACK, EYE_, card, rot2, latch, label, disc, puffat
PAL = {
    'E5': dict(dash=0xb0b4b8, wall=0xa3a6ae, low=0x94989d, trim=0x59605f, face=0x75817f, hood=0x98a2a3, pit=0x3c4443, desk=0xcacfd3, mat=0x3d4347, con=0x8e9698, board=0xc9ccc4, pad=0xb9bcc6, void=0x2a2d33, cab=0xa4a8ab, door=0xb0b4b7, seat=0x8d8281, sh=0x6f6a6b, floor=0x585a5e, blind=0xd5d9da, rise=0x6b6f72),
    'E8': dict(wall=0x5e6667, low=0x4b5253, trim=0x23282a, face=0x414c4c, hood=0x343e3e, pit=0x181d1d, desk=0x92a2a1, mat=0x252b2d, con=0x4c5758, board=0x6a7372, pad=0x667070, void=0x17191b, cab=0x4d5556, door=0x566061, seat=0x741820, sh=0x3a3d40, floor=0x45484a, blind=0x9aa3a2, rise=0x474d4e),
    'E7': dict(wall=0x72747f, low=0x5d5f69, trim=0x35373f, face=0x595b65, hood=0x4b4d57, pit=0x24262d, desk=0xc0c0c8, mat=0x3d3f47, con=0x64666f, board=0x8c8d92, pad=0x7e808b, void=0x1c1d22, cab=0x62646c, door=0x6d6f78, seat=0x6b5c58, sh=0x4a4b52, floor=0x4c4d54, blind=0xa9abb2, rise=0x55575f)}
PAL['500'] = dict(wall=0x565c6d, low=0x474d5d, trim=0x6b8099, face=0x2c407e, hood=0x62779a, pit=0x12151c, desk=0x48536f, mat=0x4b5784, con=0x4d576b, board=0x8f9297, pad=0x565c6d, void=0x14161b, cab=0x4b5263, door=0x586074, seat=0x584a5e, sh=0x1c1d21, floor=0x4a4c54, blind=0x474d62, rise=0x4a5060) # after three photos of the 500
PAL['E6'] = {**PAL['E5'], 'seat': 0x86807f}; P = PAL[SER]; S2 = 1.2 * KX # where the second seat stands
OCC = {}; LAMP = (90, .34); LAMP2 = [shell(104, -.70, .085) + [0, .030, .150]] if PILL else []
def unit(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
class Plane: # a flat slope: O its lower left corner as one looks at it, X along it, Y up it, N out of it
    def __init__(s, O, X, Y): s.O = np.asarray(O, float); s.X, s.Y = unit(X), unit(Y); s.N = np.cross(s.X, s.Y)
    def at(s, u, v, d=0): u, v, d = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float), np.asarray(d, float)); return s.O + u[..., None] * s.X + v[..., None] * s.Y + d[..., None] * s.N
def build(add, rb, plate, cdt):
    def tile(Q, u, v, w, h, t, r=0, bev=.001, d=0): # a flat piece that lies on a slope, round corners
        q = plate(rpoly([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], min(.49, r / min(w, h) * 1.6), 6) if r else [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], 0, t, bev, 2); V = np.asarray(q[0]); return Q.at(u + V[:, 0], v - V[:, 2], d + V[:, 1]), q[1], None
    def pic(Q, u0, u1, v0, v1, d): G = np.meshgrid(np.linspace(u0, u1, 5), np.linspace(v0, v1, 4), indexing='ij'); return surf(Q.at(G[0], G[1], d), uv=np.stack([(G[0] - u0) / (u1 - u0), (G[1] - v0) / (v1 - v0)], -1))
    def turned(Q, u, v, R, n=26, d=0): V, f, _ = lathe(R, n); return Q.at(u + V[:, 0], v - V[:, 2], d + V[:, 1]), f, None # a round piece that stands on a slope
    def onface(s, y): q = PL.at(s); L = LEAN / .3; up = unit([-q[2] * L, 1, -q[3] * L]); return Plane(F(s, y), [q[3], 0, -q[2]], up)
    def bare(*a, **k): V, f, _ = turned(*a, **k); return V, f[:-2], None # without lids
    # ---------- the lining: one skin with the windows cut out ----------
    U = .0225; polys = [rpoly(WN[0]['p'], WN[0]['r'])]; m = np.array(WN[1]['p'], float); polys += [rpoly(m, WN[1]['r']), rpoly(m * [-1, 1] + [180, 0], WN[1]['r'])[::-1]]
    na, nz = 76, 74; A = 90 - 90 * np.cos(np.linspace(0, PI, na)) * (1 - .12 * np.sin(np.linspace(0, PI, na)) ** 2); Z = np.linspace(ZB, ZF, nz); g = np.stack(np.meshgrid(A * U, Z, indexing='ij'), -1).reshape(-1, 2)
    V, T = cdt(g, [np.c_[p[:, 0] * U, p[:, 1]] for p in polys], .012); add('skin', (shell(V[:, 0] / U, V[:, 1]), T, V), P['wall'], 'grain', look=EYE_, d=.45, keep=1)
    def off(p, d):
        q = np.c_[p[:, 0] / 60, p[:, 1]]; t = np.roll(q, -1, 0) - np.roll(q, 1, 0); n = np.c_[t[:, 1], -t[:, 0]]; n /= np.linalg.norm(n, axis=1, keepdims=True); c = q.mean(0); n *= np.sign(((q - c) * n).sum())
        for _ in range(4): n = (np.roll(n, 1, 0) + 2 * n + np.roll(n, -1, 0)) / 4; n /= np.linalg.norm(n, axis=1, keepdims=True) # round the corners evenly
        q = q + n * d; return np.c_[q[:, 0] * 60, np.maximum(ZF + .012, q[:, 1])]
    for i, p in enumerate(polys): # a broad padded surround with a narrow black seal inside it
        def ring(L): R = np.stack([shell(*off(p, d).T, h) for d, h in L], 1); return surf(np.concatenate([R, R[:1]]))
        add('gasket%d' % i, ring([(-.013, -.022), (-.013, .004), (-.008, .012), (-.001, .015), (.006, .012)]), BLACK, 'rubber', look=EYE_, d=.7)
        add('frame%d' % i, ring([(.004, .010), (.006, .018), (.012, .026), (.022, .031), (.034, .032), (.045, .027), (.053, .018), (.057, .007), (.058, -.002)]), P['trim'], 'grain', look=EYE_, d=.8)
    def strip(pts, w): pts = np.array(pts, float); n = max(2, int(np.abs(np.diff(pts, axis=0)).max() / .05 / (1 if abs(pts[0][0] - pts[-1][0]) < 1 else 60)) + 2); t = np.linspace(0, 1, n)[:, None]; q = pts[0] + (pts[-1] - pts[0]) * t; e = np.array([0, w]) if abs(pts[0][0] - pts[-1][0]) > 1 else np.array([w * 45, 0]); return surf(np.stack([shell(*(q - e).T, .0011), shell(*(q + e).T, .0011)], 1))
    seam = lambda a, w=.0020: add('seam', strip(a, w), 0x2a2c2f, 'rubber', look=EYE_, d=.25)
    for s in ([(1, .42), (179, .42)], [(28, .42), (28, 1.7)], [(152, .42), (152, 1.7)], [(62, .42), (62, 1.7)], [(118, .42), (118, 1.7)], [(20, .42), (20, -.04)], [(160, .42), (160, -.04)]): seam(s)
    for a in np.arange(34, 150, 14.5): add('screw', (shell(a, .395, .0015) + lathe([(.0045, 0), (.004, .0008)], 10)[0] @ np.diag([1, 0, 1]), [tuple(range(10))], None), 0x63666a, 'metal', look=EYE_, d=.3)
    # ---------- the wall below the windows, straight down to the floor ----------
    Z = np.linspace(ZB, ZF + .02, 50)
    for s in (-1, 1):
        prof = [(0, -.296), (.002, -.310), (.004, -.34), (.005, -.42), (.005, -.60), (.005, -.90), (.005, LOW)]; W = np.stack([np.c_[wall(Z, s, d), np.full(len(Z), y), Z] for d, y in prof], 1); add('side', surf(W[:, :4]), P['wall'], 'grain', look=EYE_, d=.6); add('wall', surf(W[:, 3:]), P['low'], 'grain', look=EYE_, d=.4)
        for z in (.42, -.30): add('seam', surf(np.stack([np.c_[wall(np.array([z - .002, z + .002]), s, d + .001), np.full(2, y), [z - .002, z + .002]] for d, y in prof], 1)), 0x2a2c2f, 'rubber', look=EYE_, d=.25)
        # the side window's roller blind, rolled up in two black brackets
        if PILL: # pleated curtains, pushed down
            z = np.linspace(-.02, -1.02, 24); B_ = np.stack([np.array([[float(shell(4 if s > 0 else 176, k, .030 + (.038 if j % 2 else 0))[0]), -.190 - j * .0125 + (k + .5) * .05, k] for k in z]) for j in range(13)], 1); add('pleat', surf(B_), P['blind'], 'cloth', look=EYE_, d=.9); add('plrail', tube([[float(shell(4 if s > 0 else 176, k, .048)[0]), -.182 + (k + .5) * .05, k] for k in z], .007, 10), 0x8f989f, 'metal', solid=1, d=.5); continue
        pt = lambda z, e=.060: np.array([float(shell(4 if s > 0 else 176, z, e)[0]), -.215 + (z + .5) * .06, z]); t = np.linspace(-.10, -.80, 14)
        add('roll', tube([pt(z) for z in t], .0205, 16), P['blind'], 'grain', solid=1, d=.8); add('rollb', tube([pt(z, .083) - [0, .012, 0] for z in t], .0045, 8), 0xbfc3c6, 'metal', solid=1, d=.5)
        for z in (-.085, -.815): b = pt(z, .040); rb('rollh', .085, .052, .018, .006, b[0], b[1], z, 0x17191b, 'grain', d=.6)
        b = pt(-.44, .050); rb('rollp', .026, .012, .030, .003, b[0], b[1] + .030, -.44, 0x23262a, 'grain', d=.5)
    # ---------- the dash between the housing and the windscreen ----------
    n = 72; t = np.linspace(0, 1, n); s_ = PL.L * t; A_ = F(s_, ytop(s_) + .004, -.030); zl, zr = A_[0, 2], A_[-1, 2]
    e = np.concatenate([np.c_[wall(np.linspace(zl, ZF, 24), -1), np.linspace(zl, ZF, 24)], np.c_[np.linspace(wall(ZF, -1), wall(ZF, 1), 20)[1:-1], np.full(18, ZF)], np.c_[wall(np.linspace(ZF, zr, 30), 1), np.linspace(ZF, zr, 30)]]); q_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(e, axis=0), axis=1))]; B = np.stack([np.interp(t * q_[-1], q_, e[:, k]) for k in (0, 1)], -1)
    v = np.linspace(0, 1, 12); D = np.stack([np.c_[A_[:, 0] + (B[:, 0] - A_[:, 0]) * q, A_[:, 1] + (-.292 - A_[:, 1]) * q * q * (3 - 2 * q), A_[:, 2] + (B[:, 1] - A_[:, 2]) * q] for q in v], 1); add('dash', surf(D), P.get('dash', P['low']), 'grain', look=EYE_ + [0, 2, 0], d=.5)
    add('dash', plate([(a, b) for a, b in e] + [(p[0], p[2] - .03) for p in F(PL.L * np.linspace(1, 0, 24), -.33, -.03)], -.352, -.334, .002, 1), P['void'], 'grain', solid=1, d=.3)
    if PILL: q = np.linspace(.05, -1.72, 26); add('pillar', tube([shell(90, z, .014) for z in q], np.interp(q, [-1.72, -1.2, -.6, .05], [.040, .040, .046, .060]), 16), P['trim'], 'paint', solid=1, d=.8)
    for s in (-1, 1) if not PILL else (): # the black pointed vents and the thin posts beside the windscreen
        x, z = XC + s * .44 * KW, -1.30; add('vent', (np.array([[x - .055, -.290, z + .03], [x + .055, -.290, z + .03], [x + .055, -.290, z - .05], [x - .055, -.290, z - .05], [x, -.205, z - .02]]), [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], None), 0x0e0f11, 'rubber', solid=1, d=.5)
        a = shell(90 - s * 31, -1.50, .030); add('post', tube([[a[0], a[1] + .01, a[2]], [a[0], -.292, a[2] + .02]], .0075, 10), P['trim'], 'paint', solid=1, d=.5)
    # ---------- the housing of the three screens: lower round the first, a step up, then the two big ones ----------
    ss = set(np.round(np.linspace(0, PL.L, 97), 4)) | ({round(float(q), 4) for i in range(1, 12) for d in [CR * (1 - math.cos(i / 12 * PI / 2))] for q in (d, PL.L - d)} if CR else set()); ys = {YB, YT} | {YB + i * .052 for i in range(1, 6)}
    for h in HOLES: ss |= {h['s0'], h['s1']}; ys |= {h['y0'], h['y1']}
    ss, ys = np.array(sorted(ss)), np.array(sorted(ys)); S, Y = np.meshgrid(ss, ys, indexing='ij'); Y = np.minimum(ytop(S), np.maximum(ybot(S), Y)); Y[:, -1] = ytop(ss); f = [(i * len(ys) + j, (i + 1) * len(ys) + j, (i + 1) * len(ys) + j + 1, i * len(ys) + j + 1) for i in range(len(ss) - 1) for j in range(len(ys) - 1) if not any(h['s0'] < (ss[i] + ss[i + 1]) / 2 < h['s1'] and h['y0'] < (ys[j] + ys[j + 1]) / 2 < h['y1'] for h in HOLES)]
    add('face', (F(S, Y).reshape(-1, 3), f, np.stack([S, Y], -1).reshape(-1, 2)), P['face'], 'grain', look=EYE_, d=1.1, keep=1)
    for h in HOLES: # each screen lies deep in a dark frame with round corners
        c = [(h['s0'], h['y0']), (h['s1'], h['y0']), (h['s1'], h['y1']), (h['s0'], h['y1'])]; q = rpoly(c, .1, 5); ctr = np.array([h['s'], h['y']]); q = np.concatenate([q, q[:1]]); L = [(1.06, .000), (1.055, .004), (1.035, .0055), (1.00, .003), (.985, -.004), (.93, -.05)]
        add('bezel', surf(np.stack([F(*(ctr + (q - ctr) * k).T, d) for k, d in L], 1)), P['pit'], 'grain', look=EYE_, d=1.1); add('pit', surf(F(*np.meshgrid(np.linspace(h['s0'], h['s1'], 6), np.linspace(h['y0'], h['y1'], 4), indexing='ij'), -.0505)), 0x08090a, 'paint', look=EYE_, d=.4)
    fseam = lambda a, b, y0, y1: add('seam', surf(F(*np.meshgrid([a, b], np.linspace(y0, y1, 6), indexing='ij'), .0009)), 0x0c0e0e, 'rubber', look=EYE_, d=.3)
    for s in (.735, (HOLES[1]['s1'] + HOLES[2]['s0']) / 2 + .036) if not PILL else (): fseam(s - .0012, s + .0012, YB, YT - .004)
    for h in HOLES:
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            x = h['s'] + a * ((h['s1'] - h['s0']) / 2 + .016); y = h['y'] + b * ((h['y1'] - h['y0']) / 2 + .002 if h is not HOLES[0] else .085)
            if float(ybot(x)) + .012 < y < float(ytop(x)) - .012 and x < PL.L - .01 and not PILL: add('screw', (F(x, y, .0012) + disc(x, .0036, 12), [tuple(range(12))], None), 0x9aa0a2, 'metal', look=EYE_, d=.4)
    # two white push buttons between the big screens, small holes of a loudspeaker on the right
    def dial(Q, r, d, pic_, c, k, wh): # a round gauge; the picture is cut out of a board
        t = np.arange(40) / 40 * 2 * PI; V = np.concatenate([Q.at(r * np.cos(t), r * np.sin(t), d + .0065), [Q.at(0, 0, d + .0065)]]); uv = np.concatenate([np.array(c) + np.c_[np.cos(t) * k / wh[0], np.sin(t) * k / wh[1]], [c]]); add('gau', (V, [(i, (i + 1) % 40, 40) for i in range(40)], uv), 0xffffff, 'sheet:' + pic_, look=EYE_, d=1.); add('gaur', bare(Q, 0, 0, [(r + .007, 0), (r + .007, .008), (r + .003, .012), (r - .001, .011), (r - .002, .0060)], 40, d=d), 0x9aa1a6, 'metal', look=EYE_, d=.8)
    if PILL:
        sb = (HOLES[0]['s1'] + HOLES[1]['s0']) / 2; Q = onface(sb, -.385); add('grf', tile(Q, 0, 0, .058, .070, .004, .008, .0015), 0x12151b, 'grain', solid=1, d=.7); add.part('green', Q.at(0, 0, .010), .032, push=-.003 * Q.N); add('grn', tile(Q, 0, 0, .046, .058, .011, .009, .003), 0x1f8f6c, 'paint', solid=1, d=1.); add.part()
        Q = onface(sb, -.300); add('sqf', tile(Q, 0, 0, .030, .030, .003, .003), 0x12151b, 'grain', solid=1, d=.7); add.part('test', Q.at(0, 0, .007), .020, push=-.003 * Q.N); add('sq', tile(Q, 0, 0, .0225, .0225, .008, .003, .0015), 0xe8e8e2, 'grain', solid=1, d=.9); add.part()
        for s, y, w in ((.1, -.440, 0), (.185, -.440, 1), (.185, -.345, 2)): dial(onface(s, y), .033, .001, *(('@gauge', (137 / 250, 1 - 104 / 206), 75., (250, 206)) if w == 1 else ('board', (900 / 1536, 1 - 104 / 206), 75., (1536, 206))))
        Q = onface(.105, -.345); add('sq', tile(Q, 0, 0, .034, .022, .005, .003, .0015), 0xe4e4dd, 'grain', solid=1, d=.8)
        e = HOLES[1]['s1'] + .085; Q = onface(e, -.345); add('esf', turned(Q, 0, 0, [(.034, 0), (.034, .006), (.030, .009), (.020, .009), (.020, .012), (.001, .012)], 32), 0xb9bdc0, 'metal', solid=1, d=.8); add.part('alarm2', Q.at(0, 0, .020), .034, push=-.004 * Q.N); add('esk', turned(Q, 0, 0, [(.015, .010), (.015, .018), (.027, .020), (.028, .026), (.022, .032), (.001, .034)], 32), 0xb5261c, 'paint', solid=1, d=1.); add.part()
        for i, x in enumerate((-.030, .030)): Q = onface(e + x, -.440); add('rkf', turned(Q, 0, 0, [(.021, 0), (.021, .004), (.001, .004)], 26), 0x8f969b, 'metal', solid=1, d=.6); add.part('rk%d' % i, Q.at(0, 0, .014), .024, push=-.004 * Q.N); add('rk', turned(Q, 0, 0, [(.017, .003), (.016, .018), (.013, .021), (.001, .0215)], 26), 0x15171b, 'grain', solid=1, d=.9); add('rkm', tile(Q, 0, .006, .003, .014, .0005, 0, .0001, d=.0213), 0xe8e8e2, 'paint', solid=1, d=.5); add.part()
        fr = [(s, float(ytop(s)), 1) for s in np.unique(np.r_[np.linspace(0, PL.L, 81), [q for i in range(1, 12) for d in [CR * (1 - math.cos(i / 12 * PI / 2))] for q in (d, PL.L - d)]])]; fr = fr + [(s, float(ybot(s)), -1) for s, _, _ in fr[::-1]][1:-1]; R = [] # a deep rounded band all the way round
        prof = [(-.20, -.004), (.030, -.004), (.052, -.002), (.064, .004), (.069, .014), (.065, .025), (.052, .032), (.020, .036), (-.20, .036)]
        for s, y, up in fr: d = min(s, PL.L - s); c = max(0., (CR - d) / CR); bs, by = (-1 if s < PL.L / 2 else 1) * c, up * math.sqrt(max(0, 1 - c * c)); q = PL.at(s); nr = np.array([q[2], 0, q[3]]); b = unit([q[3] * bs, by, -q[2] * bs]); w = F(s, y); R.append([w + nr * a + b * o for a, o in prof])
        R = np.array(R); R = np.concatenate([R, R[:, :1]], 1); add('hood', surf(np.concatenate([R, R[:1]])), P['hood'], 'paint', solid=1, d=1.)
    else:
        sb = (HOLES[1]['s1'] + HOLES[2]['s0']) / 2
        for i, k in enumerate(('green', 'test')): Q = onface(sb, -.350 - i * .038); add('sqf', tile(Q, 0, 0, .031, .030, .003, .003), 0x23282a, 'grain', solid=1, d=.7); add.part(k, Q.at(0, 0, .007), .020, push=-.003 * Q.N); add('sq', tile(Q, 0, 0, .0235, .0225, .008, .003, .0015), (0xe4ede2, 0xe8e8e2)[i], 'grain', solid=1, d=.9); add.part()
        # the lip along the top
        SS = np.unique(np.r_[np.linspace(0, PL.L, 121), np.linspace(.60, .76, 24)]); prof = [(-.040, -.006), (.030, -.005), (.045, -.003), (.053, .003), (.056, .009), (.053, .015), (.044, .020), (.022, .022), (-.010, .022), (-.040, .018)]; R = []
        for s in SS: q = PL.at(s); nr = np.array([q[2], 0, q[3]]); w = F(s, float(ytop(s))); R.append([w + nr * a + np.array([0, b, 0]) for a, b in prof])
        R = np.array(R); n1 = len(prof); V = R.reshape(-1, 3); f = [(i * n1 + j, i * n1 + (j + 1) % n1, (i + 1) * n1 + (j + 1) % n1, (i + 1) * n1 + j) for i in range(len(SS) - 1) for j in range(n1)] + [tuple(range(n1)), tuple(range((len(SS) - 1) * n1, len(SS) * n1))[::-1]]; add('hood', (V, f, None), P['hood'], 'grain', solid=1, d=1.)
        for s, k in ((0, 1), (PL.L, -1)): # the housing's ends are a hand thick and run back to the wall
            y = np.linspace(YB, float(ytop(s)), 5); a = F(np.full(5, s), y, 0.); q = PL.at(s); b = a - np.array([q[2], 0, q[3]]) * .30; m = (a + b) / 2; yt_ = float(ytop(s)); v_ = (y - YB) / (yt_ - YB); m[:, 1] = YB + v_ * ((yt_ + min(yt_, -.292)) / 2 - .012 - YB); b[:, 1] = YB + v_ * (min(yt_, -.292) - .020 - YB); add('end', surf(np.stack([a, m, b], 1)), P['face'], 'grain', look=np.array([-3., -.4, 0]) if k > 0 else np.array([3., -.4, .5]), d=.7)
    # below the screens: three turning knobs and three push buttons on the dark strip
    if not PILL:
        u = np.linspace(.13, .985, 60); K = np.linspace(0, 1, 4); w = np.interp(u, [.13, .30, .45, .80, .985], [.082, .088, .100, .135, .140]); add('mat', surf(np.stack([F(PL.L * u, YB, .002 + w * k) * [1, 0, 1] + [0, YB + .0016, 0] for k in K], 1)), P['mat'], 'rubber', look=EYE_ + [0, 2, 0], d=.9)
    for i in range(3): p = F(HOLES[0]['s'] - .06 + i * .075, YB, .055); add.part('knob%d' % i, p + [0, .014, 0], .024); add('kn', lathe([(.015, 0), (.015, .003), (.0115, .005), (.0108, .020), (.0095, .0225), (.001, .0228)], 26), 0x17191b if i < 2 else 0xe2e2dc, 'grain', at=p, solid=1, d=.8); rb('knp', .0022, .0016, .010, .0005, p[0], p[1] + .0232, p[2] - .005, 0xe6e6e0 if i < 2 else 0x222426, 'paint', d=.4); add.part()
    q = PL.at(HOLES[1]['s']); p = F(HOLES[1]['s'] - .06, YB, .075); an = math.atan2(float(q[2]), float(q[3]))
    for i in range(3): c = p + [(i - 1) * .032 * math.cos(an) + .03, .0015, -(i - 1) * .032 * math.sin(an)]; rb('pbs', .030, .006, .024, .002, *(c + [0, .003, 0]), 0x2b2f31, 'grain', 0, an, d=.6); add.part('push%d' % i, c + [0, .012, 0], .019); rb('pb', .024, .010, .018, .003, *(c + [0, .009, 0]), 0xe8e8e3, 'grain', 0, an, d=.8); add.part()
    # ---------- desk: one broad white wave round the driver ----------
    inn, tn, _ = crom(DA, 90); ok = inn[:, 1] < -.03 + .001 * (inn[:, 0] > 0); ok |= inn[:, 0] > .5; inn, tn = inn[ok], tn[ok]; wx = lambda s, z: float(wall(z, s, .012)); i0 = inn[0]
    left = [(i0[0] - .004, i0[1] + .018), (i0[0] - .016, i0[1] + .032), (i0[0] - .036, i0[1] + .040), (-.70, i0[1] + .040)]; A = inn.copy(); A[-1, 0] = wx(1, A[-1, 1]); q = F(PL.L * np.linspace(1, 0, 30), YB, -.20 if PILL else -.06); poly = [tuple(p) for p in A] + [(wx(1, -.6), -.6)] + [(p[0], p[2]) for p in q] + [(wx(-1, -.88), -.88), (wx(-1, -.3), -.3), (wx(-1, i0[1] + .040), i0[1] + .040)] + left[::-1]
    add('desk', plate(poly, YB - .056, YB, .024, 7), P['desk'], 'paint', solid=1, d=1.2); OCC['desk'] = [[round(float(a), 3), round(float(b), 3)] for a, b in poly[::3]]
    nn = np.c_[tn[:, 1], -tn[:, 0]]; nn *= np.sign((nn * ([0, -1.2] - inn)).sum(1).mean()); rows = [np.c_[inn[:, 0] + nn[:, 0] * d, np.full(len(inn), y), inn[:, 1] + nn[:, 1] * d] for d, y in [(.036, YB - .052), (.042, YB - .066), (.040, YB - .085), (.056, YB - .115), (.085, YB - .135), (.13, YB - .142), (.26, YB - .144)]]
    add('apron', surf(np.stack(rows, 1)), P['void'], 'grain', look=EYE_ + [0, -.6, 0], d=.8)
    for x0, z0, x1, z1 in ((.060, -.556, .075, -.95), (.50, -.115, .66, -.70)) if not PILL else ((.075, -.462, .085, -.95),): q = np.linspace(0, 1, 8)[:, None]; L = np.array([x0, z0]) * (1 - q) + np.array([x1, z1]) * q; add('seam', surf(np.stack([np.c_[L[:, 0] - .0010, np.full(8, YB + .0007), L[:, 1]], np.c_[L[:, 0] + .0010, np.full(8, YB + .0007), L[:, 1]]], 1)), 0x5a5f63, 'rubber', look=EYE_ + [0, 2, 0], d=.25)
    # ---------- under the desk ----------
    rb('void', 2.5, .54, .03, .004, .32, FLOOR + .27, -1.02, P['void'], 'paint', d=.35); rb('rest', .74, .022, .36, .006, .06, FLOOR + .10, -.76, 0x35383b, 'rubber', .42, d=.6); add.part('pedal', (.19, FLOOR + .19, -.70), .10); rb('pedal', .085, .016, .16, .006, .19, FLOOR + .185, -.72, 0x6c7074, 'metal', .55); add.part()
    for i in range(7): rb('rib', .70, .005, .009, .002, .06, FLOOR + .036 + i * .0195 + .012, -.62 - i * .0435, 0x212326, 'rubber', .42, d=.35)
    rb('kick', .03, .50, .46, .008, .475, FLOOR + .245, -.78, P['void'], 'grain', d=.35)
    def chest(x0, x1, y0, y1, z0, z1, way, col, shelf=(), t=.012): # a cabinet open toward +x or +z
        b = lambda *q: rb('cab', q[1] - q[0], q[3] - q[2], q[5] - q[4], .002, (q[0] + q[1]) / 2, (q[2] + q[3]) / 2, (q[4] + q[5]) / 2, col, 'paint', d=.5); b(x0, x1, y0, y0 + t, z0, z1); b(x0, x1, y1 - t, y1, z0, z1); i = (y0 + t, y1 - t)
        if way == 'x': b(x0, x0 + t, *i, z0, z1); b(x0 + t, x1, *i, z0, z0 + t); b(x0 + t, x1, *i, z1 - t, z1); [b(x0 + t, x1 - .012, y - t / 2, y + t / 2, z0 + t, z1 - t) for y in shelf]
        else: b(x0, x1, *i, z0, z0 + t); b(x0, x0 + t, *i, z0 + t, z1); b(x1 - t, x1, *i, z0 + t, z1); [b(x0 + t, x1 - t, y - t / 2, y + t / 2, z0 + t, z1 - .012) for y in shelf]
    PC, DC = P['cab'], P['door']; y0, y1 = FLOOR + .05, YB - .075; ym, h = (y0 + y1) / 2, y1 - y0
    # left, beside the knees: tools and first aid behind a door whose hinge is at the front
    cx, za, zb = -.585, -.530, -.060; add.inside(1); chest(-.93, cx, y0, y1, za, zb, 'x', PC, shelf=[y0 + .255]); add.inside(0); rb('plinth', .32, .05, zb - za, .003, cx - .18, FLOOR + .025, (za + zb) / 2, 0x26282a, 'paint', d=.25)
    add.part('cd0', (cx + .006, ym, za + .006), .2, door=[zb - za - .012, h, 1, 1.5]); rb('door', .012, h - .006, zb - za - .010, .006, cx + .006, ym, (za + zb) / 2, DC, 'paint', d=.9); rb('lat', .006, .072, .046, .006, cx + .0145, y1 - .085, zb - .055, 0x2e3134, 'paint'); rb('lat', .010, .052, .018, .004, cx + .0195, y1 - .085, zb - .055, 0xb9bdc0, 'metal')
    Q = Plane([cx + .0125, y1 - .048, (za + zb) / 2], [0, 0, -1], [0, 1, 0]); add('label', pic(Q, -.055, .055, -.012, .012, .0004), 0xffffff, 'sheet:lab2', look=EYE_, d=.5); [rb('vent', .003, .006, .22, .001, cx + .0122, y0 + .05 + k * .014, (za + zb) / 2, 0x1b1d1f, 'rubber', d=.2) for k in range(5)]; add.part()
    add.inside(1); zc = (za + zb) / 2; tb = -.755; rb('tbox', .20, .125, .37, .010, tb, y0 + .078, zc, 0xb4302a, 'paint', d=.7); rb('tlid', .206, .016, .376, .006, tb, y0 + .146, zc, 0x8f2620, 'paint', d=.7); add('thnd', tube([(tb, y0 + .154, zc - .07), (tb, y0 + .186, zc - .06), (tb, y0 + .186, zc + .06), (tb, y0 + .154, zc + .07)], .006, 10), 0xc4c7ca, 'metal', solid=1, d=.7); [rb('tcl', .010, .034, .022, .003, tb + .103, y0 + .136, zc + q, 0xb9bdc0, 'metal', d=.6) for q in (-.10, .10)]
    ya = y0 + .262; rb('aid', .17, .135, .22, .012, tb, ya + .068, zc - .09, 0xe8e8e2, 'grain', d=.8); rb('aidc', .003, .072, .022, .001, tb + .0865, ya + .068, zc - .09, 0x1d8a4c, 'paint', d=.7); rb('aidc', .003, .022, .072, .001, tb + .0865, ya + .068, zc - .09, 0x1d8a4c, 'paint', d=.7)
    for k, c in enumerate((0xc8352d, 0x2f8f4e)): add('flag', lathe([(.001, 0), (.012, 0), (.014, .03), (.024, .035), (.026, .13), (.018, .14), (.001, .14)], 16), c, 'cloth', at=[tb + .02, ya + .002, zc + .09 + k * .07], solid=1, d=.7)
    add.inside(0)
    # between the two places: an extinguisher, a hand lamp, books
    bx0, bx1, bz = .495, .845, -.300; add.inside(1); chest(bx0, bx1, y0, y1, bz - .34, bz, 'z', PC, shelf=[y0 + .215]); add.inside(0); rb('plinth', bx1 - bx0, .05, .30, .003, (bx0 + bx1) / 2, FLOOR + .025, bz - .17, 0x26282a, 'paint', d=.25); w = bx1 - bx0 - .012
    add.part('cd1', (bx0 + .006, ym, bz + .006), .2, door=[w, h, 'x', -1.55]); rb('door', w, h - .006, .012, .006, (bx0 + bx1) / 2, ym, bz + .006, DC, 'paint', d=.9); rb('lat', .046, .072, .006, .006, bx1 - .050, y1 - .085, bz + .0145, 0x2e3134, 'paint'); rb('lat', .018, .052, .010, .004, bx1 - .050, y1 - .085, bz + .0195, 0xb9bdc0, 'metal')
    Q = Plane([(bx0 + bx1) / 2 - .03, y1 - .048, bz + .0125], [1, 0, 0], [0, 1, 0]); add('label', pic(Q, -.05, .05, -.011, .011, .0004), 0xffffff, 'sheet:lab3', look=EYE_ + [0, 0, 2.], d=.5); add.part()
    add.inside(1); X = (bx0 + bx1) / 2
    add('fx', rot2(lathe([(.001, 0), (.048, 0), (.053, .008), (.053, .150), (.045, .180), (.022, .196), (.018, .212), (.001, .212)], 26), [X - .085, y0 + .068, bz - .30], 0, PI / 2), 0xb0281c, 'paint', solid=1, d=.8); rb('fxl', .052, .002, .085, .001, X - .085, y0 + .122, bz - .20, 0xe8e6da, 'paint', d=.6); rb('fxh', .016, .05, .016, .003, X - .085, y0 + .085, bz - .075, 0x1c1e20, 'metal', d=.6)
    add('lampb', lathe([(.001, 0), (.030, 0), (.034, .006), (.034, .09), (.046, .112), (.048, .138), (.042, .143), (.001, .138)], 24), 0xd9a520, 'paint', solid=1, at=[X + .085, y0 + .013, bz - .13], d=.8); add('lampg', lathe([(.040, .1435), (.001, .1442)], 24), 0xd8dcde, 'metal', solid=1, at=[X + .085, y0 + .013, bz - .13], d=.6)
    for k, (c, w_) in enumerate(((0x2f5f9e, .034), (0x7a2f2f, .040), (0x2f5f9e, .034), (0x3c6e4a, .046), (0x55585c, .030), (0x2f5f9e, .034))): hh = .165 - .010 * (k % 3); rb('book', w_, hh, .20, .003, bx0 + .045 + k * .046, y0 + .222 + hh / 2, bz - .13, c, 'grain', d=.8); rb('bookl', w_ * .62, .055, .0015, .0005, bx0 + .045 + k * .046, y0 + .32, bz - .0293, 0xe9e7dd, 'paint', d=.6)
    add.inside(0)
    # ---------- left: the sloping console above the desk ----------
    pts = [[-.735, .035], [-.738, -.12], [-.72, -.35], [-.64, -.62], [-.565, -.78]]; p2 = Plan([[x * (.97 if KW < 1 else 1), z] for x, z in pts], 60); HC, WC = .140, .070
    def con(s): x, z, nx, nz = p2.at(s); return Plane([x, YB + .002, z], [nz, 0, -nx], [-nx * WC, HC, -nz * WC])
    SL = math.hypot(HC, WC); s_ = np.linspace(0, p2.L, 40); rows = []
    for v, d in ((0, 0), (.02, .003), (.5, .003), (.97, .003), (1., 0)): rows.append([con(s).at(0, v * SL, d) for s in s_])
    T_ = np.array([con(s).at(0, SL, 0) for s in s_]); W_ = np.c_[[float(wall(z, -1)) for z in T_[:, 2]], np.full(len(s_), T_[0, 1] + .006), T_[:, 2]]; rows += [T_ * (1 - k) + W_ * k + [0, .006 * math.sin(k * PI / 2) * (k < 1), 0] for k in (.04, .5, 1.)]
    add('con', surf(np.stack(rows, 1)), P['con'], 'grain', look=EYE_, d=.9); yt = float(T_[0, 1]) + .006
    e_ = con(p2.L); lp = np.linspace; a0, a1, b0, b1 = e_.at(-.012, 0, .0005), np.array([*e_.at(-.012, SL, .0005)]), F(0, YB, -.07 if PILL else -.012), F(0, yt - .002, -.07 if PILL else -.012); a1[1] = b1[1] # closes the gap between this console and the housing of the screens
    if 1:
        k = lp(0, 1, 6)[:, None]; add('cfil', surf(np.stack([a0 * (1 - k) + b0 * k, (a0 + a1) / 2 * (1 - k) + (b0 + b1) / 2 * k, a1 * (1 - k) + b1 * k], 1)), P['con'], 'grain', look=EYE_, d=.7)
        wa, wb = W_[-1] * 1., D[0][-1] * [1, 0, 1] + [0, b1[1], 0]; wa[1] = b1[1]; add('cfil', surf(np.stack([(a1 * (1 - k) + b1 * k) * (1 - v) + (wa * (1 - k) + wb * k) * v for v in (0, .5, 1)], 1)), P['con'], 'grain', look=EYE_ + [0, 2, 0], d=.7)
    for s in (.155, .300, .545): L = con(s); add('seam', surf(np.stack([L.at([-.001, .001], v, .0036) for v in np.linspace(.004, SL - .004, 4)], 1)), 0x2a2d2f, 'rubber', look=EYE_, d=.3)
    L = con(.050) # two black rockers: wipers, chime
    for i in range(2):
        L = con(.045 + i * .052); add('rkf', tile(L, 0, .070, .040, .062, .004, .003, d=.003), 0x15171a, 'grain', solid=1, d=.8); add.part('rk%d' % i, L.at(0, .070, .010), .026, push=-.003 * L.N); add('rk', tile(L, 0, .070, .026, .044, .009, .003, .002, d=.003), 0x2c3034, 'grain', solid=1, d=.9); add('rkm', tile(L, 0, .083, .014, .0025, .0092, 0, .0002, d=.0035), 0xe8e8e2, 'paint', solid=1, d=.5); add.part(); add('rkl', tile(L, 0, .112, .034, .009, .0008, 0, .0002, d=.003), 0xe5e5de, 'paint', solid=1, d=.5)
    L = con(.226); w = .125; h = w * 156 / 270 # the emergency radio
    add('boxf', tile(L, 0, .078, w + .014, h + .014, .006, .006, .002, d=.003), 0x3a4042, 'grain', solid=1, d=.8); add('boxs', pic(L, -w / 2, w / 2, .078 - h / 2, .078 + h / 2, .0094), 0xffffff, 'sheet:@box', look=EYE_, d=1.); k = w / 270; u, v = (72 - 135) * k, (78 - 94) * k + .078
    add.part('alarm', L.at(u, v, .014), .024, push=-.004 * L.N); add('alb', tile(L, u, v, 92 * k, 60 * k, .006, .004, .0015, d=.0094), 0xb4281c, 'paint', solid=1, d=.8); add.part()
    L = con(.425); w = .205; h = w * 206 / 321; add('metf', tile(L, 0, .078, w + .010, h + .008, .005, .004, .0015, d=.003), 0x2c3032, 'grain', solid=1, d=.8); add('mets', pic(L, -w / 2, w / 2, .078 - h / 2, .078 + h / 2, .0084), 0xffffff, 'sheet:@met', look=EYE_, d=1.) # four edge meters
    L = con(.615); r = .054; t = np.arange(40) / 40 * 2 * PI; c = np.array([137 / 250, 1 - 104 / 206]); k = 75.; V = np.concatenate([L.at(r * np.cos(t), .080 + r * np.sin(t), .0095), [L.at(0, .080, .0095)]]); uv = np.concatenate([c + np.c_[np.cos(t) * k / 250, np.sin(t) * k / 206], [c]]) # the pressure gauge
    add('gau', (V, [(i, (i + 1) % 40, 40) for i in range(40)], uv), 0xffffff, 'sheet:@gauge', look=EYE_, d=1.); add('gaur', bare(L, 0, .080, [(r + .008, 0), (r + .008, .010), (r + .004, .014), (r - .001, .013), (r - .002, .0065)], 40, d=.003), 0x8f9699, 'metal', solid=0, look=EYE_, d=.8)
    # (nothing more: the real one ends in a small red gauge that is behind the brake handle here)
    # ---------- left, beside the seat: the big board with its lamps and the sixteen breakers ----------
    B0, B1 = np.array([-.600, -.905]), np.array([-.735, -.424]); zf, zr_ = .045, .640; Q = Plane([B0[0], B0[1], zr_], [0, 0, -1], [B1[0] - B0[0], B1[1] - B0[1], 0]); BW, BH = zr_ - zf, float(np.linalg.norm(B1 - B0)); Z = np.linspace(zr_, zf, 14)
    prof = [(B0[0] - .020, FLOOR), (B0[0] - .020, B0[1] - .016), (B0[0] - .006, B0[1] - .006), *[tuple(B0 + (B1 - B0) * v) for v in (.0, .25, .5, .75, 1.)], (B1[0] - .012, yt - .003), (B1[0] - .03, yt)]; R = np.stack([np.c_[np.full(len(Z), x), np.full(len(Z), y), Z] for x, y in prof] + [np.c_[[float(wall(z, -1)) for z in Z], np.full(len(Z), yt), Z]], 1); add('bcon', surf(R), P['con'], 'grain', look=EYE_, d=.8)
    for E_, lk in ((R[0], [-.8, -.6, 3.]), (R[-1], [-.6, -.7, -3.])): add('cheek', (np.vstack([E_, [[E_[-1][0], FLOOR, E_[0][2]]]]), [tuple(range(len(E_) + 1))], None), P['con'], 'grain', look=np.array(lk), d=.7)
    add('bframe', tile(Q, BW / 2, BH / 2 + .006, .500, .452, .006, .012, .002), P['board'], 'paint', solid=1, d=1.); mu = BW / 2
    for a in (-.236, .236):
        for b in (-.205, .205): add('screw', turned(Q, mu + a, BH / 2 + .006 + b, [(.0048, 0), (.004, .0016)], 12, d=.006), 0xb5b9bb, 'metal', solid=1, d=.4)
    w = .440; h = w * 206 / 440; v0 = BH / 2 + .024; add('lamf', tile(Q, mu, v0 + h / 2, w + .012, h + .010, .004, .004, .0015, d=.006), 0x14171a, 'grain', solid=1, d=.8); add('lams', pic(Q, mu - w / 2, mu + w / 2, v0, v0 + h, .0104), 0xffffff, 'sheet:@lamps', look=EYE_, d=1.)
    w = .440; k = w / 470; h = 176 * k; v1 = v0 - .014 - h; add('brks', pic(Q, mu - w / 2, mu + w / 2, v1, v1 + h, .0066), 0xffffff, 'sheet:brkE', look=EYE_, d=1.)
    for i in range(16): u, v = mu - w / 2 + (39 + (i % 8) * 56) * k, v1 + h - (56 + (i // 8) * 84) * k; p = Q.at(u, v, .007); add.part('brk%d' % i, p, .024); a = math.atan2(Q.N[1], Q.N[0]); rb('brk', .018, .011, .012, .0025, *Q.at(u, v, .013), 0xe3e0d6 if i % 5 else 0xb9532f, 'paint', 0, 0, a, d=.7)
    add.part(); N.phone(add, rb, (-.606, YB, -.150), .10)
    # ---------- right: the second man's console with the radio ----------
    O, E1 = np.array([1.0 * KX + XC * (1 - KX) + .012, -.415]), np.array([float(wall(-.10, 1, .006)), -.10]); ln = float(np.linalg.norm(E1 - O)); d_ = (E1 - O) / ln; nr = np.array([-d_[1], d_[0]]); HR, WR = .175, .075; Q = Plane([O[0], YB + .002, O[1]], [d_[0], 0, d_[1]], [-nr[0] * WR, HR, -nr[1] * WR]); SR = math.hypot(HR, WR); uu = np.linspace(0, ln, 12); rows = [Q.at(uu, np.full(12, v * SR), d) for v, d in ((0, 0), (.02, .003), (.5, .003), (.97, .003), (1, 0))]; T_ = rows[-1]
    q = PL.at(PL.L); e0 = F(PL.L, YB) - np.array([q[2], 0, q[3]]) * .29; e0 = np.array([1.02, 0, -.62]) if PILL else e0; zb_ = -.64 if PILL else -.95; back = np.array([[np.interp(k, [0, 1], [e0[0], float(wall(zb_, 1))]), T_[0, 1] + .006, np.interp(k, [0, 1], [e0[2], zb_])] for k in np.linspace(0, 1, 12)]); rows += [T_ * (1 - k) + back * k + [0, .006 * (k < .1), 0] for k in (.04, .5, 1.)]; add('rcon', surf(np.stack(rows, 1)), P['con'], 'grain', look=EYE_, d=.9); e_ = Q.at(0, np.array([0, SR]), 0)
    add('rend', (np.array([e_[0], e_[1], back[0], [back[0][0], YB, back[0][2]]]), [(0, 1, 2, 3)], None), P['con'], 'grain', look=np.array([-3., -.3, 0]), d=.6)
    for l_, y, lk in ((D[-1], YB if PILL else T_[0, 1] - .03, P['con']), (D[0], YB if PILL else yt - .03, P['con'])): add('fill', surf(np.stack([l_ - [0, .0005, 0], l_ * [1, 0, 1] + [0, y, 0]], 1)), lk, 'grain', look=EYE_, d=.5) # under the dash's edge, beside the housing
    if PILL: # a small box of its own, right of the band, with the third screen (the page draws the picture)
        c_, s_n = math.cos(-.62), math.sin(-.62); at_ = lambda u, v, w: (.86 + u * c_ + w * s_n, -.4675 + v, -.60 - u * s_n + w * c_)
        rb('mbox', .26, .165, .13, .022, *at_(0, 0, 0), P['hood'], 'paint', 0, -.62, 0, d=1.); rb('mbez', .172, .112, .006, .010, *at_(-.035, .008, .0655), 0x12151b, 'grain', 0, -.62, 0, d=.8)
        for i in range(4): rb('mbtn', .015, .034, .010, .003, *at_(.066 + i * .0185, .012, .068), 0xe4e4dd, 'grain', 0, -.62, 0, d=.8)
    if PILL: zz = np.linspace(-.44, -1.02, 14); xx = np.array([float(wall(z, 1)) + .01 for z in zz]); add('desk2', surf(np.stack([np.c_[np.full(14, .62), np.full(14, YB - .003), zz], np.c_[xx, np.full(14, YB - .003), zz]], 1)), P['desk'], 'grain', look=EYE_ + [0, 2, 0], d=.7) # the desk runs on behind the console
    h_ = np.array([.085, .100]); add('wat', turned(Q, *h_, [(.030, 0), (.030, .004), (.027, .0045), (.026, .001), (.001, .001)], 30, d=.003), 0x121416, 'rubber', solid=1, d=.7); add('wat', tile(Q, h_[0], h_[1] + .036, .016, .030, .0042, .003, d=.003), 0x121416, 'rubber', solid=1, d=.6); add('spkf', tile(Q, .175, .096, .085, .085, .004, .008, .0015, d=.003), 0x2a2e31, 'grain', solid=1, d=.7)
    for i in range(6):
        for j in range(6): add('hole', turned(Q, .175 + (i - 2.5) * .011, .096 + (j - 2.5) * .011, [(.0034, 0), (.003, .0004)], 8, d=.007), 0x07080a, 'rubber', solid=1, d=.15)
    u0 = .235 if KW == 1 else .228; k = .245 / 440; h = 260 * k; v0 = .020; U_ = lambda px, py: (u0 + px * k, v0 + h - py * k); add('unif', tile(Q, u0 + 220 * k, v0 + h / 2, .245 + .012, h + .012, .010, .006, .002, d=.003), 0xb4b6b4, 'grain', solid=1, d=.8); D0 = .0134; add('units', pic(Q, u0, u0 + .245, v0, v0 + h, D0), 0xffffff, 'sheet:unit', look=EYE_, d=.8)
    def face(n, px, py, w, h_, d, key): a, b = U_(px, py + h_); c, e = U_(px + w, py); add(n, pic(Q, a, c, b, e, d), 0xffffff, 'sheet:' + key, look=EYE_, d=1.)
    face('disp', 18, 20, 230, 150, D0 + .0006, '@disp')
    for r_ in range(4):
        for c_ in range(3): px, py = 272 + c_ * 50, 22 + r_ * 39; u, v = U_(px + 21, py + 15.5); add.part('key%d' % (r_ * 3 + c_), Q.at(u, v, D0 + .006), .013, push=-.0035 * Q.N); add('key', tile(Q, u, v, 42 * k, 31 * k, .006, .002, .001, d=D0), 0xd9d9d3, 'grain', solid=1, d=1.); face('keyf', px + 2, py + 1.5, 38, 28, D0 + .0064, 'key%d' % (r_ * 3 + c_)); add.part()
    u, v = U_(50, 212); add.part('sos', Q.at(u, v, D0 + .008), .019, push=-.004 * Q.N); add('sos', tile(Q, u, v, 64 * k, 40 * k, .008, .003, .0015, d=D0), 0xb4281c, 'grain', solid=1, d=1.); face('sosf', 20, 194, 60, 36, D0 + .0084, 'sos'); add.part()
    # ---------- floor, steps, lockers, rear wall ----------
    HUE = {0x8a8d91: P['wall'], 0xa5a9ac: P['cab'], 0x9a9ea1: P['door'], 0x92969a: P['door'], 0x8b8d88: P['blind'], 0x85898d: PC, 0x8f9397: DC, 0xb9bcbe: P['hood'], 0x55585c: P['trim']}
    def tint(fn): # the shared pieces in this cab's colours
        def g(name, a, col, *r, **k): return fn(name, a, HUE.get(col, col), *r, **k)
        for q in ('part', 'inside'): setattr(g, q, getattr(add, q))
        return g
    ad = tint(add); rt = lambda *q, **k: rb(*q[:8], HUE.get(q[8], q[8]), *q[9:], **k)
    N.floor(ad, rt, P['floor'], P['rise']); N.lockers(ad, rt, plate, *((-.800, -.105) if KW < 1 else (-.860, 0)), PC=PC, DC=DC); N.tall(ad, rt, -.0675 if KW < 1 else 0, PC, DC); N.rear(ad, rt, plate); N.ceiling(ad, rt, *LAMP)
    rb('plat', .62, .030, .86, .008, 0, FLOOR + .015, .20, 0x4d5053, 'metal', d=.5); rb('plat', .62, .030, .86, .008, S2, FLOOR + .015, .20, 0x4d5053, 'metal', d=.5)
    # ---------- over the driver's head: the big rounded panel that holds the sunshade ----------
    if PILL: # the switch box that hangs at the top of the windscreen, its lamp behind it
        o = np.array(shell(104, -.70, .085)); rb('obox', .36, .070, .125, .018, *o, 0xa9b0b5, 'paint', .42, d=1.); rb('oplate', .32, .004, .085, .003, o[0], o[1] - .036, o[2] + .014, 0x2a2e35, 'grain', .42, d=.9)
        q = o + [0, .055, .150]; rb('olamp', .17, .030, .11, .010, *q, 0x8d959c, 'paint', .42, d=.8); rb('lamp', .145, .005, .085, .002, q[0], q[1] - .0145, q[2] + .0065, 0xf6f4ee, 'glow', .42, d=.3)
        for i in range(6): q = o + [-.125 + i * .050, -.044, .018]; add('tgn', rot2(lathe([(.0095, 0), (.0095, .004), (.006, .006), (.001, .006)], 18), q + [0, .008, 0], 0, PI + .42), 0xb9bdc0, 'metal', solid=1, d=.5); add.part('tg%d' % i, q + [0, -.010, .004], .024, push=(0, .002, .007)); add('tgl', tube([q + [0, .004, 0], q + [0, -.012, .006], q + [0, -.026, .010]], [.0035, .0045, .0062], 12), 0xb5341f if i == 0 else 0xdcdfe0, 'metal', solid=1, d=.6); add.part()
        add('omic', tube([o + [-.10, -.040, -.05], o + [-.10, -.085, -.06], o + [.02, -.098, -.07], o + [.19, -.098, -.07]], .0045, 10), 0x1a1c20, 'metal', solid=1, d=.4)
    else:
        za, zb, aw, ab = -.015, -.775, 36., 29.; C = [(90 - aw * .80, za), (90 + aw * .80, za), (90 + aw, za - .16), (90 + ab, zb), (90 - ab, zb), (90 - aw, za - .16)]; o = rpoly(np.array(C), .22, 8); c = np.array([90., (za + zb) / 2])
        def ins(d): q = np.c_[(o[:, 0] - c[0]) / 60, o[:, 1] - c[1]]; L_ = np.linalg.norm(q, axis=1, keepdims=True); q = q * (1 - d / L_); return q[:, 0] * 60 + c[0], q[:, 1] + c[1]
        def mk(k): return (o[:, 0] - c[0]) * k + c[0], (o[:, 1] - c[1]) * k + c[1]
        rings = [shell(*ins(d), h) for d, h in ((0, .002), (.001, .026), (.005, .052), (.014, .072), (.028, .084), (.048, .0895), (.085, .092))]; x_, z_2 = ins(.085); rings += [shell((x_ - c[0]) * k + c[0], (z_2 - c[1]) * k + c[1], .092 + .004 * (1 - k * k)) for k in (.8, .6, .4, .2, .0004)]; R = np.stack(rings, 1); R_ = np.concatenate([R, R[:1]]); add('pad', surf(R_, uv=np.stack([(R_[..., 0] - XC) * (1 + .12 * np.abs(R_[..., 0] - XC)), R_[..., 2] * 1.04], -1)), P['pad'], 'grain', look=EYE_, d=.9)
        top = lambda a, z, d=0.: shell(a, z, .0975 + d)
        def onpad(a, z): p0, pa, pz = top(a, z), top(a - .5, z) - top(a + .5, z), top(a, z - .01) - top(a, z + .01); X_ = unit(pa); Y_ = unit(np.array(pz) - X_ * (pz @ X_)); return Plane(p0, X_, -Y_) # seen from below, the top of a letter toward the windscreen's other side
        for a, z in ((66, -.09), (90, -.06), (114, -.09), (64, -.66), (116, -.66)): Q = onpad(a, z); add('scr', turned(Q, 0, 0, [(.0085, -.002), (.0085, .0012), (.006, .003), (.001, .003)], 16, d=-.004 if abs(a - 90) < 1 else -.010), 0xc2c6c9, 'metal', solid=0, look=EYE_, d=.5)
        Q = onpad(97, -.47); s_ = -1. if Q.N[1] > 0 else 1.; Q = Plane(Q.O, Q.X * s_, Q.Y); add('swpl', tile(Q, 0, 0, .135, .062, .003, .004, .0008), 0xb9bdc0, 'metal', solid=1, d=.9); [add('scr', turned(Q, a, b, [(.0035, 0), (.003, .0012)], 10, d=.003), 0x85898c, 'metal', solid=1, d=.4) for a in (-.058, .058) for b in (-.022, .022)]; add('swt', tile(Q, -.020, 0, .018, .030, .009, .003, .002, d=.003), 0x17191b, 'grain', solid=1, d=.7); add('swt', tile(Q, .022, .006, .030, .016, .006, .002, .001, d=.003), 0x8a5a34, 'metal', solid=1, d=.6); add('swt', tile(Q, .022, -.012, .014, .010, .006, .002, .001, d=.003), 0x17191b, 'grain', solid=1, d=.6)
        W_ = dict(U=(.62, [[(0, 1), (0, .32), (.05, .12), (.17, .02), (.31, 0), (.45, .02), (.57, .12), (.62, .32), (.62, 1)]]), F=(.56, [[(0, 0), (0, 1), (.56, 1)], [(0, .54), (.46, .54)]]), **{'2': (.58, [[(.02, .74), (.06, .9), (.18, .99), (.32, 1), (.46, .96), (.55, .84), (.55, .70), (.48, .57), (.02, .06), (.02, 0), (.58, 0)]]), '0': (.58, [[(.29 + .29 * math.sin(a), .5 + .5 * math.cos(a)) for a in np.linspace(0, 2 * PI, 25)]]), '1': (.30, [[(.0, .78), (.10, .84), (.18, 1), (.18, 0)]]), 'G': (.62, [[(.31 + .31 * math.sin(a), .5 + .5 * math.cos(a)) for a in np.linspace(.9, 1.75 - 2 * PI, 22)] + [(.62, .44), (.36, .44)]])}); x = -.16 # the set's number, in white
        NUM = dict(E5='U 2', E7='F 20', E8='G 1').get(SER, ''); GL = SER != 'E5'; x = 0. if GL else x # E7 and E8: on the glass, to be read from outside
        for ch in NUM:
            if ch == ' ': x += .030; continue
            w_, ls = W_[ch]; H_ = .082; ka, kz = np.linalg.norm(top(81.5, -.47) - top(82.5, -.47)), np.linalg.norm(top(82, -.46) - top(82, -.48)) / .02; lay = lambda u, v: top(82 - s_ * (u + .12) / ka, -.47 + (v - .03) / kz, .0015) # it follows the curve
            if GL: H_ = .155; ka, kz = np.linalg.norm(shell(69, -.95) - shell(70, -.95)), np.linalg.norm(shell(70, -.94) - shell(70, -.96)) / .02; lay = lambda u, v: shell(65.5 + u / ka, -1.05 + v / kz, .004)
            for l in ls:
                l = np.array(l) * H_; t_ = np.gradient(l, axis=0); t_ /= np.linalg.norm(t_, axis=1, keepdims=True); n_ = np.c_[-t_[:, 1], t_[:, 0]] * (.0105 if GL else .0042); add('num', surf(np.stack([lay(x + (l - n_)[:, 0], (l - n_)[:, 1]), lay(x + (l + n_)[:, 0], (l + n_)[:, 1])], 1)), 0xb4b3ab if GL else 0xf4f4f2, 'paint', look=EYE_, d=.5)
            x += w_ * H_ + (.03 if GL else .016)
        for s, a in ((-1, 118), (1, 62)): q = shell(a, -.60, .070); add('ltch', tube([q, q + [s * .004, -.030, 0], q + [s * .020, -.046, 0], q + [s * .032, -.030, 0]], .0045, 10), 0xc4c7ca, 'metal', solid=1, d=.5)
        q = shell(64, -.70, .070); add('spot', rot2(lathe([(.030, 0), (.030, .050), (.026, .056), (.024, .044), (.001, .044)], 26), q, 0, PI - .35), 0xe3e6e6, 'grain', solid=1, d=.8); add('spotg', rot2(lathe([(.023, .046), (.001, .047)], 24), q, 0, PI - .35), 0xfff3da, 'glow', solid=1, d=.3)
        e_ = shell(90, -.800, .070); rb('visor', .98 * KW, .006, .105, .003, XC, e_[1] - .014, -.800, P['hood'], 'paint', .55, d=.9); [rb('visb', .018, .020, .05, .004, XC + s * .42 * KW, e_[1] + .004, -.785, 0x6a6f72, 'metal', .55, d=.5) for s in (-1, 1)]
    N.driver(add, rb, P['seat'], P['sh'], 0, (.225, .242, .252, .248, .238, .226, .210, .160) if PILL else (.225, .242, .252, .244, .224, .206, .188, .140), strap=0 if PILL else .70)
    OCC['box'] = [[[S2 - .30, -1.1, -.10], [S2 + .30, -.10, .50]]]; OCC['me'] = [[-.30, -1.1, -.12], [.30, -.05, .50]]
