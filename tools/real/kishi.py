# The noodle stand "きしめん ひらひら": a house of 6.4 m by 2.5 m one can walk into. The kitchen fills the left part, one eats standing at the boards along the windows; the door is in the right end, the ticket machine beside it. Run by stall.py with SHOP=kishi
L = 3.2; KX = -.55; CX = -.05; DW = .52 # the kitchen's front, the counter's front, half the door
mid = lambda n: ((K.at[n][0] + K.at[n][2]) / 2, (K.at[n][1] + K.at[n][3]) / 2)
def plain(a, ux, uy, w, h, sw, em=0, div=.5): u, v = mid(sw); K.quad(a, ux, uy, w, h, (u, v, u, v), K.PS if sw in K.pr else 1, div, em)
def flip(f): # the same on the other long side: everything f adds is turned round by half a circle
    i0 = {n: len(K.O[n]['p']) if n in K.O else 0 for n in ('stall', 'glass', 'prox')}; j0 = len(K.inst); l0 = len(LIGHTS); f(1)
def both(a, b): return a, b
K.obj('stall')
# ---- roof band all round, its underside, the ceiling ----
for s in (1, -1):
    A = (lambda x, y, z: (x * s, y, z * s)); U = X if s > 0 else NX
    K.band(A(-L - .10, 2.36, FZ), U, Y, 2 * L + .20, .62, 'louvre', .5); K.band(A(-L - .11, 2.31, FZ + .01), U, Y, 2 * L + .22, .05, 'steel', .6); K.band(A(-L - .11, 2.98, FZ + .006), U, Y, 2 * L + .22, .04, 'steel', .8)
    E = NZ if s > 0 else Z; e = L + .10; K.band((s * e, 2.36, s * FZ), E, Y, 2 * FZ, .62, 'louvre', .5); K.band((s * (e + .01), 2.31, s * (FZ + .01)), E, Y, 2 * FZ + .02, .05, 'steel', .6); K.band((s * (e + .006), 2.98, s * (FZ + .006)), E, Y, 2 * FZ + .012, .04, 'steel', .8)
K.band((-L - .10, 3.0, FZ), X, NZ, 2 * L + .2, 2 * FZ, 'white', .8); K.band((-L - .11, 2.31, -FZ - .01), X, Z, 2 * L + .22, 2 * FZ + .02, 'white', .16)
# ---- long walls ----
T = .06 # thickness
for s in (1, -1):
    U, V_ = (X, NX) if s > 0 else (NX, X); O_ = Z if s > 0 else NZ; I_ = NZ if s > 0 else Z; a = lambda x, y, d=0: (x, y, s * (W - d))
    def out(x0, x1, y0, y1, n, d=0, div=.5): K.band(a(x0 if s > 0 else x1, y0, d), U, Y, x1 - x0, y1 - y0, n, div)
    def inn(x0, x1, y0, y1, n, d=T, div=.2): K.band(a(x1 if s > 0 else x0, y0, d), V_, Y, x1 - x0, y1 - y0, n, div)
    out(-L, L, 0, .10, 'steel', -.004); out(-L, L, .10, .86, 'wood'); K.slab((-L, .86, s * W - .03), X, Y, Z, 2 * L, .04, .06 + .0, 'steel', 'lr', .4); inn(CX, L - T, 0, .90, 'pwood')
    # the kitchen's side: three pictures lit from behind, in steel frames
    out(-L, KX, .90, 2.31, 'white', .02); inn(-L + T, KX, 0, 2.31, 'steel', T, .25); w = .80; gp = (KX + L - 3 * w) / 4
    for i in range(3): x = -L + gp + i * (w + gp); x_ = x if s > 0 else x + w; K.slab(a(x_, .985, .02), U, Y, O_, w, 1.20, .035, 'steel', 'b', .5); K.pic(a(x_ + (.02 if s > 0 else -.02), 1.005, -.0175), U, Y, w - .04, 1.16, 'mk%d' % ((i + (s < 0)) % 3), .4, em=.62)
    # the room's side: large panes between steel posts
    PX = (KX, .72, 1.98, L); 
    for i, x in enumerate(PX): x0 = x - (.03 if 0 < i < 3 else .0 if i == 0 else .08); w_ = .06 if 0 < i < 3 else .08; K.box(x0, x0 + w_, .90, 2.24, *sorted((s * (W - .055), s * W)), 'steel', 'flrb', .3)
    out(KX, L, 2.24, 2.31, 'steel'); inn(KX, L, 2.24, 2.31, 'steel', .055)
    K.obj('glass'); xa, xb = KX + .08, L - .08; K.quad(a(xa if s > 0 else xb, .90, .03), U, Y, xb - xa, 1.34, (0, 0, 1, 1), 0, 9); K.obj('stall')
    # the board to eat at, a rail for bags under it, what stands on it
    bx0, bx1 = .42, 2.72; z0, z1 = sorted((s * (W - T), s * (W - T - .32))); K.box(bx0, bx1, .985, 1.02, z0, z1, 'pwood', 'fblrtu', .2); [K.box(x, x + .04, .72, .985, *sorted((s * (W - T), s * (W - T - .24))), 'steel', 'flrbu', .3) for x in (.60, 1.55, 2.50)]; K.box(bx0, bx1, .73, .745, *sorted((s * (W - T - .19), s * (W - T - .205))), 'steel', 'ftub', .5)
    for x in (.98, 2.02): # chopsticks, red pepper, paper napkins
        z = s * (W - T - .085); r = .034; TT = [q * math.pi / 6 for q in range(13)]; K.grid([[(x + r * math.sin(q), 1.02 + h, z + r * math.cos(q)) for q in TT] for h in (0, .12)], [[(math.sin(q), 0, math.cos(q)) for q in TT]] * 2, [[mid('dark')] * 13] * 2, K.PS); rn = random.Random(int(x * 100) + s)
        for q in range(16): b = rn.uniform(0, 6.28); r_ = .026 * math.sqrt(rn.random()); p = np.array([x + r_ * math.cos(b), 1.03, z + r_ * math.sin(b)]); d = np.array([rn.uniform(-.09, .09), 1, rn.uniform(-.09, .09)]); d /= np.linalg.norm(d); K.slab(p, X, d, Z, .0055, .205, .0055, 'pwood', 'u', 9)
        u = K.at['spc']; r = .021; x2 = x + .085; K.grid([[(x2 + r * math.sin(q), 1.02 + h, z + r * math.cos(q)) for q in TT] for h in (0, .075)], [[(math.sin(q), 0, math.cos(q)) for q in TT]] * 2, [[(u[0] + (u[2] - u[0]) * j / 12, v) for j in range(13)] for v in (u[3], u[1])], K.PS); K.grid([[(x2 + r_ * math.sin(q), 1.02 + h, z + r_ * math.cos(q)) for q in TT] for r_, h in ((r, .075), (r * .8, .088), (.0005, .089))], [[(math.sin(q) * .6, .8, math.cos(q) * .6) for q in TT]] * 3, [[mid('dark')] * 13] * 3, K.PS)
        K.box(x - .19, x - .07, 1.02, 1.10, z - .045, z + .045, 'steel', 'flrbt', .3); K.box(x - .165, x - .095, 1.1005, 1.112, z - .03, z + .03, 'white', 'flrbt', 9)
# ---- the two ends ----
K.band((-L, 0, -W), Z, Y, 2 * W, .10, 'steel', .4); K.band((-L, .10, -W), Z, Y, 2 * W, .80, 'wood', .4); K.band((-L, .90, -W), Z, Y, 2 * W, 1.41, 'white', .3); K.slab((-L, .10, -.42), Z, Y, NX, .84, 1.96, .03, 'steel', 'b', .4); K.slab((-L - .03, 1.02, .30), Z, Y, NX, .02, .18, .035, 'grey', 'b', 9); K.slab((-L, 1.90, .62), Z, Y, NX, .42, .28, .05, 'grey', 'b', .3); [K.slab((-L - .05, 1.925 + q * .034, .64), Z, Y, NX, .38, .016, .008, 'steel', 'b', 9) for q in range(7)]
K.band((-L + T, 0, W - T), NZ, Y, 2 * (W - T), 2.31, 'steel', .25)
for s in (1, -1): # beside the door
    z0, z1 = sorted((s * DW, s * W)); K.band((L, 0, z1), NZ, Y, z1 - z0, .10, 'steel', .3); n_ = 'white' if s > 0 else 'pwood'; K.band((L, .10, z1), NZ, Y, z1 - z0, .80, n_, .25); K.band((L, .90, min(z1, W - .055)), NZ, Y, z1 - z0 - .055, 1.41, n_, .25); K.band((L - T, 0, z0), Z, Y, z1 - z0, 2.31, 'pwood', .2); K.band((L, 0, s * DW) if s < 0 else (L - T, 0, s * DW), NX if s < 0 else X, Y, T, 2.31, 'steel', .3)
K.box(L - T - .05, L + .012, 2.10, 2.31, -DW - .03, DW + .03, 'steel', 'frblu', .3); K.slab((L + .012, 2.14, .08), NZ, Y, X, .16, .05, .03, 'black', 'b', 9) # the drive of the sliding door and its eye
K.pic((L + .003, 1.02, W - .08), NZ, Y, W - DW - .12, 1.0, 'mk1', .3, em=.0, part=(0, 0, 1, 1)) if 0 else None
# the short curtain over the door
n = 4; cw = (2 * DW - .02) / n; u0, v0, u1, v1 = K.at['nrn']; K.box(L + .05, L + .062, 2.085, 2.097, -DW - .06, DW + .06, 'pwood', 'frtub', .3)
for c in range(n):
    P, N, U = [], [], []; zb = DW - .01 - c * cw
    for r in range(8): t = r / 7; P.append([(L + .056 + .012 * t * math.sin(c * 2.1 + q * .9) + .018 * t * t, 2.09 - .36 * t, zb - .006 - (cw - .012) * q / 8) for q in range(9)]); N.append([(1, 0, .55 * t * math.cos(c * 2.1 + q * .9)) for q in range(9)]); U.append([(u0 + (u1 - u0) * (c + q / 8) / n, v0 + (v1 - v0) * t) for q in range(9)])
    K.grid(P[::-1], N[::-1], U[::-1], K.PS); K.grid([[(x - .002, y, z) for x, y, z in p][::-1] for p in P[::-1]], [[(-1, 0, -q[2]) for q in p][::-1] for p in N[::-1]], [u[::-1] for u in U[::-1]], K.PS)
# the ticket machine
K.box(L + .02, L + .40, .03, 1.78, DW + .10, W - .02, 'white', 'lfbt', .35); K.band((L + .40, .03, W - .02), NZ, Y, W - DW - .12, .12, 'grey', .4); K.pic((L + .401, .15, W - .02), NZ, Y, W - DW - .12, 1.62, 'tkt', .35, em=.18)
# ---- the counter between kitchen and room ----
CW_ = W - T; K.band((CX, 0, CW_), NZ, Y, 2 * CW_, .10, 'steel', .3); K.band((CX, .10, CW_), NZ, Y, 2 * CW_, .86, 'wood', .2); K.box(CX - .36, CX + .10, .96, 1.00, -CW_, CW_, 'pwood', 'rltu', .2); K.band((KX, 0, -CW_), Z, Y, 2 * CW_, .96, 'steel', .3)
K.box(CX - .36, CX - .16, 1.22, 1.245, -CW_, CW_, 'steel', 'rltu', .2); [K.box(CX - .27, CX - .25, 1.0, 1.22, z - .01, z + .01, 'steel', 'flrb', 9) for z in (-1.0, 0, 1.0)] # the shelf the bowls are handed over
K.slab((KX + .02, 1.86, .98 + .12), NZ, Y, X, 2.2, .33, .03, 'steel', 'b', .3); K.pic((KX + .0525, 1.875, 1.085), NZ, Y, 2.17, .30, 'mlst', .3, em=.62); lamp('stall', (KX + .06, 2.30, -1.0), X, Z, .05, 2.0, 24)
def ring(P, x, z, sw, seg=16): T_ = [q * 2 * math.pi / seg for q in range(seg + 1)]; d = [(P[min(i + 1, len(P) - 1)][0] - P[max(i - 1, 0)][0], P[min(i + 1, len(P) - 1)][1] - P[max(i - 1, 0)][1]) for i in range(len(P))]; K.grid([[(x + r * math.sin(q), y, z + r * math.cos(q)) for q in T_] for r, y in P], [[(math.sin(q) * b, -a_, math.cos(q) * b) for q in T_] for a_, b in d], [[mid(sw)] * (seg + 1) for _ in P], K.PS if sw in K.pr else 1)
def stackb(x, y, z, n): # empty bowls one in another
    for q in range(n): h = y + q * .021; ring([(.030, h), (.036, h + .008), (.060, h + .036), (.0722, h + .074)] if q in (0,) else [(.0645, h + .046), (.0722, h + .074)], x, z, 'porc'); ring([(.0722, h + .074), (.0700, h + .0755), (.066, h + .062)], x, z, 'porc')
    ring([(.066, h + .062), (.050, h + .030), (.0005, h + .012)], x, z, 'porc')
[stackb(CX - .26, 1.245, z, k) for z, k in ((-1.05, 6), (-.88, 5), (.92, 4))]
BW_ = [('tenkishi', CX - .26, 1.245, -.33, .4), ('kishimen', CX - .26, 1.245, -.03, 2.1), ('kishimen', CX - .09, 1.0, .42, .9), ('tenkishi', 1.35, 1.02, W - T - .17, -.2), ('kishimen', 2.42, 1.02, W - T - .17, .3), ('kishimen', 1.62, 1.02, -(W - T - .17), 3.0), ('tenkishi', .598, 1.02, -(W - T - .17), 3.3)]
for k, x, y, z, a in BW_:
    up = y > 1.2; K.bowl(k, x, y + (0 if up else .012), z, a)
    if up: continue # on the shelf it waits without a tray
    turn = x < .3; hx, hz = (.13, .19) if turn else (.19, .13); K.box(x - hx, x + hx, y, y + .006, z - hz, z + hz, 'grey', 'flrb', 9); K.band((x - hx + .010, y + .006, z + hz - .010), X, NZ, 2 * hx - .020, 2 * hz - .020, 'grey', .08)
    for q in (0, 1): e = 2 * hx - .010; g = 2 * hz - .010; K.box(x - hx + q * e, x - hx + q * e + .010, y + .006, y + .015, z - hz, z + hz, 'grey', 'flrbt', 9); K.box(x - hx + .010, x + hx - .010, y + .006, y + .015, z - hz + q * g, z - hz + q * g + .010, 'grey', 'fbt', 9)
    for q in range(2):
        d = .100 + .010 * q; s_ = 1 if z > -.5 else -1
        if turn: K.slab((x + d, y + .0145, z - .10), Z, Y, X, .21, .005, .005, 'pwood', '', 9)
        else: K.slab((x - .10, y + .0145, z + d * s_), X, Y, Z, .21, .005, .005, 'pwood', '', 9)
# ---- the kitchen: a boiler with four baskets, a broth pot, a worktop, a hood ----
KB = -L + T + .02
for s in (1, -1):
    z0, z1 = sorted((s * (W - T - .02), s * (W - T - .56))); K.box(KB, KX - .10, 0, .84, z0, z1, 'steel', 'frb', .3); K.box(KB, KX - .10, .84, .87, z0 - .0, z1 + .0, 'steel', 'frbt', .25)
    K.box(KB, KX - .30, 1.86, 1.885, *sorted((s * (W - T - .02), s * (W - T - .30))), 'steel', 'frbtu', .25); K.box(KB, KX - .30, 1.50, 1.52, *sorted((s * (W - T - .02), s * (W - T - .26))), 'steel', 'frbtu', .25)
    [stackb(x, 1.885, s * (W - T - .16), k) for x, k in ((-2.95, 5), (-2.78, 7), (-2.60, 6), (-2.42, 3), (-1.9, 5), (-1.72, 5), (-1.2, 6), (-1.02, 4))]; [ring([(.055, 1.52), (.055, 1.68), (.057, 1.685), (.0005, 1.69)], x, s * (W - T - .14), sw) for x, sw in ((-2.9, 'porc'), (-2.76, 'red'), (-2.62, 'porc'), (-1.5, 'navy'), (-1.36, 'porc'), (-1.05, 'red'))]
z_ = W - T - .30; K.box(-1.60, -.75, .87, 1.0, z_ - .24, z_ + .24, 'steel', 'flrbt', .3)
for i in range(4): x = -1.50 + .20 * i + .02; ring([(.075, 1.001), (.075, 1.05), (.068, 1.052), (.064, .99), (.0005, .985)], x, z_ + .04, 'porc'); K.slab((x - .006, 1.045, z_ - .04), X, (0, .25, -.968), (0, .968, .25), .012, .22, .012, 'pwood', '', .3)
ring([(.17, .87), (.17, 1.20), (.176, 1.205), (.164, 1.205), (.162, 1.12), (.0005, 1.118)], -2.0, z_, 'porc'); ring([(.13, .87), (.13, 1.10), (.135, 1.105), (.125, 1.105), (.0005, 1.09)], -2.40, z_ + .05, 'porc')
K.box(-2.4, -.70, 2.02, 2.31, z_ - .26, z_ + .28, 'steel', 'flrbu', .3); lamp('stall', (-1.9, 2.018, z_), X, Z, .9, .06, 16)
K.box(-1.35, -.85, .87, .885, -z_ - .15, -z_ + .15, 'pwood', 'flrbt', .3); [ring([(.034, .885 + .0), (.034, .955), (.0005, .957)], -1.75 + .09 * i, -z_, 'red' if i % 2 else 'porc') for i in range(4)]
# ---- light ----
for x in (.75, 1.65, 2.55): lamp('stall', (x - .30, 2.3075, -.06), X, Z, .60, .12, 34)
for x in (.55, 1.35, 2.15, 2.75):
    for s in (1, -1): lamp('stall', (x - .04, 2.3075, s * .92 - .04), X, Z, .08, .08, 70)
lamp('stall', (-2.6, 2.3075, -.1), X, Z, 1.6, .14, 30)
for s in (1, -1): [plain((-L - .105 if s > 0 else L + .105, 2.365, s * (FZ + .006)), X if s > 0 else NX, Y, 2 * L + .21, .06, 'navy'), plain((s * (L + .106), 2.365, s * (FZ + .006)), NZ if s > 0 else Z, Y, 2 * FZ + .012, .06, 'navy')]
# ---- the door's two leaves, drawn apart so that they can slide into the wall ----
for n, a, b in (('doorl', -DW, -.002), ('doorr', .002, DW)):
    K.obj(n); [K.box(L - .045, L - .010, *y, *z, 'steel', 'frbltu', .4) for y, z in (((.015, .10), (a, b)), ((2.03, 2.10), (a, b)), ((.10, 2.03), (a, a + .045)), ((.10, 2.03), (b - .045, b)))]
    K.obj(n + 'g'); K.quad((L - .028, .10, b - .045), NZ, Y, b - a - .09, 1.93, (0, 0, 1, 1), 0, 9)
K.obj('stall')
