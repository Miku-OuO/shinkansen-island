# The waiting room on the platform: a glass house of 7.8 m by 2.5 m one can walk into. Automatic doors in the right end, two rows of twelve seats along the windows, two air conditioners in the ceiling, a board of departures on the wooden end wall. Run by stall.py with SHOP=wait
L = 3.9; DW = .52; T = .06; HT = 2.36; TOP = 2.72 # half the length, half the door, thickness of the walls, ceiling, top of the roof band
mid = lambda n: ((K.at[n][0] + K.at[n][2]) / 2, (K.at[n][1] + K.at[n][3]) / 2)
SETOF = lambda sw: K.PS if sw in K.pr else 1
def plain(a, ux, uy, w, h, sw, em=0, div=.5): u, v = mid(sw); K.quad(a, ux, uy, w, h, (u, v, u, v), SETOF(sw), div, em)
def ring(P, x, z, sw, seg=16): T_ = [q * 2 * math.pi / seg for q in range(seg + 1)]; d = [(P[min(i + 1, len(P) - 1)][0] - P[max(i - 1, 0)][0], P[min(i + 1, len(P) - 1)][1] - P[max(i - 1, 0)][1]) for i in range(len(P))]; K.grid([[(x + r * math.sin(q), y, z + r * math.cos(q)) for q in T_] for r, y in P], [[(math.sin(q) * b, -a_, math.cos(q) * b) for q in T_] for a_, b in d], [[mid(sw)] * (seg + 1) for _ in P], SETOF(sw))
def pad(o, ex, ey, ez, w, h, d, sw, r=.022, bulge=.010, nx=9, ny=9): # a stuffed cushion: w along ex, h along ey, thick d along ez (its face), rounded rim, a little fuller in the middle
    o, ex, ey, ez = (np.asarray(v, float) for v in (o, ex, ey, ez)); rim = [(0, -d), (0, -d * .5), (0, -r * .6), (r * .30, -r * .18), (r, 0)]; mids = lambda L_, n: [r + (L_ - 2 * r) * i / (n - 1) for i in range(n)]
    A = [(a, b) for a, b in rim] + [(a, None) for a in mids(w, nx - 4)[1:-1]] + [(w - a, b) for a, b in rim[::-1]]; B = [(a, b) for a, b in rim] + [(a, None) for a in mids(h, ny - 4)[1:-1]] + [(h - a, b) for a, b in rim[::-1]]
    P = np.array([[o + ex * a + ey * b + ez * (min(0 if za is None else za, 0 if zb is None else zb) + bulge * max(0, 1 - ((a / w - .5) * 2) ** 4) * max(0, 1 - ((b / h - .5) * 2) ** 4)) for a, za in A] for b, zb in B]); gy, gx = np.gradient(P, axis=0), np.gradient(P, axis=1); N = np.cross(gx, gy); l = np.linalg.norm(N, axis=-1, keepdims=True); N = np.where(l > 1e-9, N / np.maximum(l, 1e-9), ez); K.grid(P, N, [[mid(sw)] * len(A)] * len(B), SETOF(sw))
K.obj('prox').quad((-.005, -.5, .005), X, NZ, .01, .01, (*mid('ivory'), *mid('ivory')), 1, 9); K.obj('stall')
# ---- roof band, its underside, the top with the machine of the air conditioner ----
for s in (1, -1):
    U = X if s > 0 else NX; A = lambda x, y, z: (x * s, y, z * s); e = L + .10; E = NZ if s > 0 else Z
    K.band(A(-e, HT, FZ), U, Y, 2 * e, TOP - HT, 'white', .5); K.band(A(-e - .01, HT - .05, FZ + .01), U, Y, 2 * e + .02, .05, 'steel', .6); K.band(A(-e - .01, TOP - .03, FZ + .008), U, Y, 2 * e + .02, .045, 'steel', .8)
    K.band((s * e, HT, s * FZ), E, Y, 2 * FZ, TOP - HT, 'white', .5); K.band((s * (e + .01), HT - .05, s * (FZ + .01)), E, Y, 2 * FZ + .02, .05, 'steel', .6); K.band((s * (e + .008), TOP - .03, s * (FZ + .008)), E, Y, 2 * FZ + .016, .045, 'steel', .8)
    plain(A(-e, HT + .012, FZ + .004), U, Y, 2 * e, .035, 'navy'); plain((s * (e + .004), HT + .012, s * FZ), E, Y, 2 * FZ, .035, 'navy')
K.band((-L - .10, TOP + .012, FZ), X, NZ, 2 * L + .2, 2 * FZ, 'grey', .8)
for s in (1, -1): K.band((-L - .11, HT - .05, s * W if s > 0 else -FZ - .01), X, Z, 2 * L + .22, FZ + .01 - W, 'white', .4) # what juts out, seen from below
for s in (1, -1): K.band((s * L if s > 0 else -L - .11, HT - .05, -W), X, Z, .11, 2 * W, 'white', .4)
K.band((-L, HT, -W), X, Z, 2 * L, 2 * W, 'white', .16) # ceiling
for x in (-2.6, -1.3, 0, 1.3, 2.6): K.band((x - .004, HT - .0015, -W + T), X, Z, .008, 2 * (W - T), 'grey', .4)
K.box(-2.3, -1.4, TOP + .04, TOP + .42, -.42, .42, 'white', 'flrbt', .5); K.box(-2.24, -1.46, TOP + .10, TOP + .36, -.425, .425, 'louvre', 'fb', .5); K.box(-2.5, -1.2, TOP + .012, TOP + .04, -.30, .30, 'steel', 'flrb', .5)
# ---- long walls: a low panel, large panes between posts, a row of dots so that nobody walks into the glass ----
PX = [-L, -2.6, -1.3, 0, 1.3, 2.6, L]
for s in (1, -1):
    U, V_ = (X, NX) if s > 0 else (NX, X); a = lambda x, y, d=0: (x, y, s * (W - d))
    def out(x0, x1, y0, y1, n, d=0, div=.5): K.band(a(x0 if s > 0 else x1, y0, d), U, Y, x1 - x0, y1 - y0, n, div)
    def inn(x0, x1, y0, y1, n, d=T, div=.2): K.band(a(x1 if s > 0 else x0, y0, d), V_, Y, x1 - x0, y1 - y0, n, div)
    out(-L, L, 0, .10, 'steel', -.004); out(-L, L, .10, .42, 'white'); inn(-L + T, L - T, .012, .42, 'white'); K.slab((-L, .42, s * W - (.055 if s > 0 else .005)), X, Y, Z, 2 * L, .035, .06, 'steel', 'lr', .3)
    out(-L, L, 2.24, HT - .05, 'steel'); inn(-L + T, L - T, 2.24, HT, 'steel', .055); K.band((-L, 2.24, s * W if s < 0 else W - .055), X, Z, 2 * L, .055, 'steel', .4)
    for i, x in enumerate(PX): w_ = .05 if 0 < i < 6 else .08; x0 = x - .025 if 0 < i < 6 else x if i == 0 else x - .08; K.box(x0, x0 + w_, .455, 2.24, *sorted((s * (W - .055), s * W)), 'steel', 'flrb' if 0 < i < 6 else 'frb' if i == 0 else 'flb', .25)
    K.obj('glass')
    for i in range(6): xa, xb = PX[i] + (.08 if i == 0 else .025), PX[i + 1] - (.08 if i == 5 else .025); K.quad(a(xa if s > 0 else xb, .455, .028), U, Y, xb - xa, 1.785, (0, 0, 1, 1), 0, 9)
    K.obj('stall')
    for i in range(6):
        xa, xb = PX[i] + .09, PX[i + 1] - .09; n = 24; st = (xb - xa) / n
        for q in range(n):
            x = xa + st * (q + .5) - .011
            for d, V2 in ((.026, U), (.030, V_)): plain(a(x if (V2 is X) else x + .022, 1.38, d), V2, Y, .022, .022, 'ivory', 0, 9)
# ---- the wooden end wall, inside; outside two posters of the platform store ----
K.band((-L, 0, -W), Z, Y, 2 * W, .10, 'steel', .4); K.band((-L, .10, -W), Z, Y, 2 * W, HT - .15, 'white', .4); K.band((-L + T, .012, W - T), NZ, Y, 2 * (W - T), HT - .012, 'wood', .15)
for z, p in ((-.92, 'post2'), (.20, 'post3')): K.slab((-L, .95, z), Z, Y, NX, .72, 1.02, .022, 'steel', 'b', .4); K.pic((-L - .0235, .97, z + .02), Z, Y, .68, .98, p, .25)
K.box(-L + T, -L + T + .045, 1.42, 2.06, -.55, .55, 'black', 'frltu', .3); plain((-L + T + .0465, 1.44, .53), NZ, Y, 1.06, .60, 'dark', .0, .3) # the board of departures: the page writes on it
for z, p in ((.67, 'post3'), (-1.11, 'post2')): K.slab((-L + T, 1.42, z + .46), NZ, Y, X, .46, .655, .016, 'steel', 'b', .4); K.pic((-L + T + .0175, 1.435, z + .445), NZ, Y, .43, .625, p, .2) # two posters beside it
K.box(-L + T, -L + T + .012, 1.15, 1.27, .84, .92, 'white', 'frltu', 9); K.box(-L + T + .012, -L + T + .013, 1.21, 1.25, .85, .91, 'grey', 'f', 9); K.band((-L + T + .0135, 1.21, .91), NZ, Y, .06, .04, 'grey', 9)
K.box(-L + T, -L + T + .012, .22, .30, .30, .42, 'white', 'frltu', 9); [K.box(-L + T + .012, -L + T + .0135, .245, .275, z, z + .006, 'black', 'r', 9) for z in (.325, .345, .372, .392)] # a socket
x_, z_ = -L + T + .13, -.98; ring([(.0005, .02), (.066, .02), (.070, .04), (.070, .40), (.058, .445), (.030, .465), (.022, .475), (.022, .50), (.0005, .502)], x_, z_, 'red'); K.box(x_ - .03, x_ + .05, .50, .515, z_ - .010, z_ + .010, 'black', 'flrbtu', 9); K.box(x_ - .03, x_ + .075, .535, .55, z_ - .010, z_ + .010, 'black', 'flrbtu', 9); K.slab((x_ + .035, .16, z_ + .062), X, Y, Z, .016, .34, .016, 'black', '', .3); plain((x_ + .0715, .20, z_ + .04), NZ, Y, .08, .10, 'ivory', 0, 9) # fire extinguisher
# ---- the end with the door: glass on both sides of it, the drive above ----
for s in (1, -1):
    z0, z1 = sorted((s * DW, s * W)); K.band((L, 0, z1), NZ, Y, z1 - z0, .10, 'steel', .3); K.box(L - T, L, .10, .16, z0, z1, 'steel', 'rlt', .3); K.box(L - T, L, .16, 2.10, *sorted((s * DW, s * (DW + .045))), 'steel', 'frlb', .3); K.box(L - T, L, .16, 2.10, *sorted((s * (W - .06), s * W)), 'steel', 'rl' + ('b' if s > 0 else 'f'), .3); K.band((L - T, 0, z0), Z, Y, z1 - z0, .10, 'steel', .3)
    K.obj('glass'); K.quad((L - .012, .16, z1 - (.06 if s > 0 else .045)), NZ, Y, z1 - z0 - .105, 1.94, (0, 0, 1, 1), 0, 9); K.obj('stall')
    for q in range(11): zz = s * (DW + .085 + q * .052); [plain((L - .012 + d, 1.38, zz + (.011 if V2 is NZ else -.011)), V2, Y, .022, .022, 'ivory', 0, 9) for d, V2 in ((.002, NZ), (-.002, Z))]
K.box(L - T - .05, L + .012, 2.10, HT - .001, -W + .003, W - .003, 'steel', 'frblu', .3)
for d, V2, xx in ((1, X, L + .012), (-1, NX, L - T - .05 - .03)): K.box(xx, xx + .03, 2.14, 2.19, -.08, .08, 'black', 'flrbtu', 9) # its eyes
K.box(L - T, L + .02, .0125, .0145, -DW, DW, 'steel', 'flrbt', .3)
K.slab((L + .012, 2.135, .46), NZ, Y, X, .30, .15, .004, 'white', 'b', 9); plain((L + .0185, 2.142, .452), NZ, Y, .284, .136, 'navy', 0, 9)
# ---- the floor: granite slabs, a dirt mat at the door ----
K.band((-L + T, .012, W - T), X, NZ, 2 * L - T, 2 * (W - T), 'stone', .12); K.box(L - 1.25, L - .14, .0125, .018, -.50, .50, 'black', 'flrbt', .2)
# ---- seats: seat and back stuffed, on one steel beam, an arm between any two ----
N_ = 12; SP = .56; S0 = -3.72
for s in (1, -1):
    F = (0, 0, -s); ex = (1, 0, 0) if s > 0 else (-1, 0, 0); zb = W - T - .075 # the back's foot
    K.box(S0 + .02, S0 + N_ * SP - .02, .30, .355, *sorted((s * (zb - .30), s * (zb - .24))), 'steel', 'flrbtu', .3)
    for i in range(N_):
        sw = 'teal' if i > N_ - 3 else 'navy'; xm = S0 + SP * (i + .5); x0 = xm - .25 if s > 0 else xm + .25; t = .06; lean = .20
        up = np.array([0, math.cos(t), s * math.sin(t) * -1.]); f0 = np.array([x0, .425, s * (zb - .02)])
        # the seat: its face looks up, its front edge a little higher than its back
        f = np.array([0, math.sin(t), -s * math.cos(t)]); n = np.array([0, math.cos(t), s * math.sin(t)]); ex_ = np.array(ex, float)
        o = np.array([x0 + (.50 if s > 0 else -.50) * 0, .405, s * (zb - .03)]); a_, b_ = (ex_, f); h_ = np.cross(a_, b_); 
        if h_ @ n < 0: o = o + ex_ * .50; a_ = -ex_
        pad(o, a_, b_, n, .50, .43, .052, sw)
        b = np.array([0, math.cos(lean), s * math.sin(lean)]); n = np.array([0, math.sin(lean), -s * math.cos(lean)]); o = np.array([x0, .462, s * (zb - .075)]); a_ = ex_
        if np.cross(a_, b) @ n < 0: o = o + ex_ * .50; a_ = -ex_
        pad(o, a_, b, n, .50, .37, .045, sw); q = np.array([xm - .25, .462, s * (zb - .075)]) - n * .0455; K.slab(q if s > 0 else q + np.array([.5, 0, 0]), X if s > 0 else NX, b, -n, .50, .37, .008, 'grey', '', .3)
        K.box(xm - .20, xm + .20, .355, .375, *sorted((s * (zb - .42), s * (zb - .08))), 'grey', 'flrbu', .3)
    for i in range(N_ + 1):
        x = S0 + SP * i; z0 = s * (zb - .06); z1 = s * (zb - .40); lo, hi = sorted((z0, z1)); K.box(x - .012, x + .012, .355, .60, *sorted((s * (zb - .075), s * (zb - .055))), 'steel', 'flrb', .3); K.box(x - .012, x + .012, .355, .60, *sorted((s * (zb - .39), s * (zb - .37))), 'steel', 'flrb', .3); K.box(x - .022, x + .022, .60, .622, lo - .015, hi + .015, 'black', 'flrbtu', .2)
        if i % 3 == 0: K.box(x - .03, x + .03, .018, .30, *sorted((s * (zb - .30), s * (zb - .24))), 'steel', 'flrb', .15); K.box(x - .035, x + .035, .0125, .024, *sorted((s * (zb - .46), s * (zb - .08))), 'steel', 'flrbt', .2)
# ---- light: rows of lamps let into the ceiling; the air conditioners between them ----
for s in (1, -1):
    for i in range(6): x = -3.70 + i * 1.255; K.box(x - .02, x + 1.12, HT - .006, HT - .002, s * .74 - .06, s * .74 + .06, 'steel', 'flrbu', .4); lamp('stall', (x, HT - .0075, s * .74 - .042), X, Z, 1.10, .084, 15)
for x in (-1.95, 1.95):
    y = HT - .028; K.box(x - .46, x + .46, y, HT - .001, -.46, .46, 'white', 'flrbu', .3); K.band((x - .24, y - .002, -.24), X, Z, .48, .48, 'louvre', .3)
    for q in range(11): K.band((x - .23, y - .0035, -.225 + q * .043), X, Z, .46, .014, 'grey', .5)
    for s in (1, -1): K.band((x - .34, y - .002, s * .37 - .032), X, Z, .68, .064, 'black', .4); K.slab((x - .33, y - .012, s * .37 - .012), X, (0, .5, .866 * s), (0, -.866, .5 * s), .66, .036, .004, 'white', '', .4); K.band((x + s * .37 - .032, y - .002, -.34), X, Z, .064, .68, 'black', .4); K.box(x + s * .37 - .008, x + s * .37 + .008, y - .020, y - .004, -.33, .33, 'white', 'flrbu', .4)
# ---- the door's two leaves, drawn apart so that they can slide behind the glass beside them ----
for n, a, b in (('doorl', -DW, -.002), ('doorr', .002, DW)):
    K.obj(n); [K.box(L - .050, L - .018, *y, *z, 'steel', 'frbltu', .4) for y, z in (((.018, .10), (a, b)), ((2.03, 2.10), (a, b)), ((.10, 2.03), (a, a + .04)), ((.10, 2.03), (b - .04, b)))]; [plain((L - .034 + d, 1.38, a + .075 + q * .052 + (.022 if V2 is NZ else 0)), V2, Y, .022, .022, 'ivory', 0, 9) for q in range(8) for d, V2 in ((.004, NZ), (-.004, Z))]
    K.obj(n + 'g'); K.quad((L - .034, .10, b - .04), NZ, Y, b - a - .08, 1.93, (0, 0, 1, 1), 0, 9)
K.obj('stall')
