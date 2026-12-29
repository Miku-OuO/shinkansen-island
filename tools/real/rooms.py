# The furniture of the shops inside the station, each piece with its goods and with the light of a real shop on it. The page fills every shop from these pieces, whatever its size (class Room in real.js):
#   python rooms.py DIR          DIR as for stall.py, and gift.json (gift.py); writes rooms.bin / rooms.json and roomsE.webp.  FAST=1: few samples; ONLYWRITE=1: the files again from the light kept in light_rooms.npz; LOOK=...: pictures
# A piece stands with its back at z = 0 (free ones round the middle), x to both sides, front toward +z. Light: green = the panels in the ceiling, blue = the lamps in the furniture itself.
import os, sys
os.environ['SHOP'] = 'rooms'; HERE = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(HERE, 'stall.py'), encoding='utf8').read()
exec(src[:src.index("if SHOP != 'bento': exec")]); kio = open(os.path.join(HERE, 'kiosk.py'), encoding='utf8').read(); exec(kio[:kio.index('TK0, TK1 =')])
G_ = json.load(open(os.path.join(DIR, 'gift.json'))); K.at.update(G_); K.gi = set(G_); GS = K.PS + 1; mid = lambda n: ((K.at[n][0] + K.at[n][2]) / 2, (K.at[n][1] + K.at[n][3]) / 2)
SET = lambda n: GS if n in K.gi else K.PS if n in K.pr else 1
def plain(a, ux, uy, w, h, sw, em=0, div=9): u, v = mid(sw); K.quad(a, ux, uy, w, h, (u, v, u, v), SET(sw), div, em)
def cbox(x0, x1, y0, y1, z0, z1, sw, faces='ftlr', div=9): # a small thing of one colour
    W_, H_, D_ = x1 - x0, y1 - y0, z1 - z0; F = dict(f=((x0, y0, z1), X, Y, W_, H_), b=((x1, y0, z0), NX, Y, W_, H_), r=((x1, y0, z1), NZ, Y, D_, H_), l=((x0, y0, z0), Z, Y, D_, H_), t=((x0, y1, z1), X, NZ, W_, D_), u=((x0, y0, z0), X, Z, W_, D_)); [plain(*F[k], sw, 0, div) for k in faces]
def turn(P, x, y, z, hs, sw, n=20, lid=None, cap=None, wrap=None): # turned on a lathe: P = [(radius, height)] from below; cap: picture on the top; wrap: picture round the side
    T_ = [q * 2 * math.pi / n for q in range(n + 1)]; m = mid(sw); u = K.at[wrap] if wrap else None; H0, H1 = P[0][1], P[-1][1]
    for (r0, y0), (r1, y1) in zip(P, P[1:]):
        d = np.array([y1 - y0, r0 - r1]); d = d / (np.linalg.norm(d) + 1e-9); K.grid([[(x + r * math.sin(q), y + h, z + r * math.cos(q)) for q in T_] for r, h in ((r0, y0), (r1, y1))], [[(d[0] * math.sin(q), d[1], d[0] * math.cos(q)) for q in T_]] * 2, [[(m if not u else (u[0] + (u[2] - u[0]) * ((k / n * 1.0 + .25) % 1.0001), u[3] + (u[1] - u[3]) * (h - H0) / (H1 - H0))) for k in range(n + 1)] for h in (y0, y1)], SET(wrap or sw))
    r, h = P[-1]; c = K.at[cap] if cap else None; cu = (lambda q: ((c[0] + c[2]) / 2 + (c[2] - c[0]) * .49 * math.sin(q), (c[1] + c[3]) / 2 + (c[3] - c[1]) * .49 * math.cos(q))) if cap else (lambda q: m)
    K.grid([[(x + r * math.sin(q), y + h, z + r * math.cos(q)) for q in T_], [(x, y + h, z)] * (n + 1)], [[(0, 1, 0)] * (n + 1)] * 2, [[cu(q) for q in T_], [((c[0] + c[2]) / 2, (c[1] + c[3]) / 2) if cap else m] * (n + 1)], SET(cap or sw))
def rail(A0, A1, y, zf, L): # the white rail on a shelf's front with a card under each kind: L = [(x, name of the card)]
    K.band((A0, y - .036, zf + .003), X, Y, A1 - A0, .036, 'white', .4); [K.pic((x - .033, y - .0345, zf + .005), X, Y, .066, .0317, t, 9) for x, t in L]
def board(x, y, z, t, w=.105, h=.0504): K.pic((x - w / 2, y, z), X, (0, .985, -.17), w, h, t, 9); plain((x + w / 2, y, z - .0015), NX, (0, .985, -.17), w, h, 'u0')
# ---- souvenir boxes: 222 x 155 x 43 mm
def bx(x, y, z, i, top=True, turn_=0, sides='flr'): # x middle, y underside, z its front edge; turn_: 0 front to +z, 1 to +x, 2 to -z, 3 to -x
    c, s = [(1, 0), (0, 1), (-1, 0), (0, -1)][turn_]; ux = np.array((c, 0, -s)); uz = np.array((s, 0, c)); w, d, h = .222, .155, .0425; p = np.array((x, y, z), float); e = .0018; S_ = 'S%d' % i
    if 'f' in sides: K.pic(p - ux * w / 2, ux, Y, w, h - e, S_, 9)
    if 'r' in sides: K.pic(p + ux * w / 2, -uz, Y, d, h - e, S_, 9, part=(0, 0, .70, 1))
    if 'l' in sides: K.pic(p - ux * w / 2 - uz * d, uz, Y, d, h - e, S_, 9, part=(0, 0, .70, 1))
    if 'b' in sides: K.pic(p + ux * w / 2 - uz * d, -ux, Y, w, h - e, S_, 9)
    if top: # the lid, its edge folded over: a thin strip that catches the light
        t = 'B%d' % i; a = K.at[t]; E = [(-w / 2, 0), (w / 2, 0), (w / 2, -d), (-w / 2, -d)]; I_ = [(-w / 2 + e, -e), (w / 2 - e, -e), (w / 2 - e, -d + e), (-w / 2 + e, -d + e)]; UV = [(a[0], a[3]), (a[2], a[3]), (a[2], a[1]), (a[0], a[1])]; q = lambda P, h_: p + ux * P[0] + uz * P[1] + np.array((0, h_, 0)); K.quad(q(I_[0], h), ux, -uz, w - 2 * e, d - 2 * e, (a[0] + .0006, a[3] - .0006, a[2] - .0006, a[1] + .0006), GS, 9)
        for k in range(4): k2 = (k + 1) % 4; o = [uz, ux, -uz, -ux][k]; K.grid([[q(E[k], h - e), q(E[k2], h - e)], [q(I_[k], h), q(I_[k2], h)]], [[o * .9 + np.array((0, .43, 0))] * 2, [(0, 1, 0)] * 2], [[UV[k], UV[k2]]] * 2, GS)
def pile(x, y, z, i, n, turn_=0): [bx(x + R.uniform(-.0025, .0025), y + q * .0432, z + R.uniform(-.002, .002), i, q == n - 1, turn_) for q in range(n)]
def show(x, y, z, i, w=.222, lean=.30): # one box put up at the back so that its lid is seen
    c, s = math.cos(lean), math.sin(lean); u = (0, c, -s); h = w * .155 / .222; K.pic((x - w / 2, y, z), X, u, w, h, 'B%d' % i, 9); a = np.array((x, y, z), float); K.pic(a + np.array((-w / 2, h * c, -h * s)), X, (0, -s, -c), w, .043, 'S%d' % i, 9); [K.pic(a + np.array((sg * w / 2, 0, 0)) + (np.array((0, 0, 0)) if sg > 0 else np.array((0, -s, -c)) * .043), (np.array((0, -s, -c)) * sg), u, .043, h, 'S%d' % i, 9, part=(.02, .2, .19, .8)) for sg in (1, -1)]
# ---- shelves along a wall, 1.2 m: wood, white back, a lit board above
def rack(head, LV, base=.46, w=1.2, top=2.12, wood='pwood', back='white', lamps=True):
    a = w / 2; K.obj('stall'); K.box(-a, a, 0, .08, .02, base - .04, 'black', 'f', .4); K.box(-a + .02, a - .02, .08, LV[0][0], .02, base, wood, 'f', .4); K.band((-a + .02, .08, .03), X, Y, w - .04, top - .08, back, .16)
    for s in (-1, 1): x0, x1 = sorted((s * a, s * (a - .02))); K.box(x0, x1, 0, top + .20, 0, .37, wood, 'frl', .20); K.box(x0, x1, 0, LV[0][0], .37, base + .004, wood, 'frlt', .20)
    K.box(-a, a, top + .20, top + .215, 0, .392, wood, 'ftu', .4); K.pic((-a + .002, top, .386), X, Y, w - .004, .20, head, .3, em=.55); K.band((-a, top, .03), X, Z, w, .356, back, .3); lamps and lamp('stall', (-a + .04, top - .003, .30), X, Z, w - .08, .02, 34)
    for j, (y, d) in enumerate(LV):
        K.box(-a + .02, a - .02, y - .022, y, .03, d, wood if j else wood, 'ftu' if j else 'ft', .16); j and lamps and lamp('stall', (-a + .05, y - .0255, d - .04), X, Z, w - .10, .014, 17)
LV5 = [(.26, .46), (.70, .39), (1.06, .37), (1.42, .35), (1.76, .33)]
def sgA(kinds=((0, 0, 3, 3, 3), (5, 5, 5, 8, 8), (1, 1, 2, 2, 2), (4, 4, 4, 6, 6), (7, 7, 9, 9, 9)), head='H0', pop=(0, 1)):
    rack(head, LV5)
    for j, ((y, d), ks) in enumerate(zip(LV5, kinds)):
        L = []; groups = [(k, [c for c in range(5) if ks[c] == k]) for k in dict.fromkeys(ks)]
        for c, k in enumerate(ks):
            x = -.58 + .232 * (c + .5); n = R.randint(3, 5) if j == 0 else R.randint(2, 4)
            if j == 0: pile(x, y, d - .175, k, n + 1); pile(x, y, d - .012, k, max(1, n - R.randint(0, 2)))
            elif c == ks.index(k): show(x, y + .002, d - .05, k)
            else: pile(x, y, d - .012, k, n)
        for k, C_ in groups: xm = -.58 + .232 * (sum(C_) / len(C_) + .5); L.append((xm, 'C%d' % k)); K.pic((xm - .075, y - .075, d + .006), X, Y, .15, .072, 'C%d' % k, 9); plain((xm - .076, y - .077, d + .0045), X, Y, .152, .076, 'u0')
def sgB(): # small things: cloths, pudding, jars, cards on hooks
    rack('H1', LV5, wood='wood'); y, d = LV5[0]
    for c, k in enumerate((12, 12, 11, 11, 10)): x = -.58 + .232 * (c + .5); pile(x, y, d - .175, k, 5); pile(x, y, d - .012, k, 4 - c % 2)
    [K.pic((x - .075, y - .075, d + .006), X, Y, .15, .072, 'C%d' % k, 9) for x, k in ((-.348, 12), (.116, 11), (.464, 10))]
    y, d = LV5[1]; L = [] # folded cloths in rows, their edges in front
    for c in range(8):
        x = -.58 + .145 * (c + .5); f = 'F%d' % (c % 6)
        for q in range(4 + c % 2): h0 = y + q * .021; u = K.at[f]; K.grid([[(x - .062, h0, d - .02), (x + .062, h0, d - .02)], [(x - .063, h0 + .010, d - .012), (x + .063, h0 + .010, d - .012)], [(x - .062, h0 + .0205, d - .022), (x + .062, h0 + .0205, d - .022)]], [[(0, -.6, .8)] * 2, [(0, 0, 1)] * 2, [(0, .7, .7)] * 2], [[(u[0], u[1] + .02), (u[2], u[1] + .02)], [(u[0], u[1] + .015), (u[2], u[1] + .015)], [(u[0], u[1] + .010), (u[2], u[1] + .010)]], GS)
        K.pic((x - .062, y + (4 + c % 2) * .021 - .0005, d - .022), X, NZ, .124, .17, f, .1)
    rail(-.58, .58, y, d, [(-.29, 'Z0'), (.29, 'Z1')])
    y, d = LV5[2]
    for c in range(10): [jar(c * 4 // 10, -.58 + .116 * (c + .5), y, d - .052 - r * .098) for r in range(2)]
    rail(-.58, .58, y, d, [(-.58 + 1.16 * (k + .5) / 4, 'W%d' % k) for k in range(4)])
    K.band((-.58, 1.42, .036), X, Y, 1.16, .66, 'white', .14); y3 = LV5[3][0]
    for r in range(1): # cards hung on hooks
        for c in range(9): i = c % 12; x = -.58 + .129 * (c + .5); h = .112 * 190 / 120; yb = y3 + .06; K.box(x - .0025, x + .0025, yb + h - .018, yb + h - .013, .036, .26, 'steel', 'flrtu', .3); [K.pic((x - .056 + R.uniform(-.003, .003), yb, .235 - q * .024), X, Y, .112, h, 'hb%d' % i, .12) for q in range(4)]; K.pic((x - .033, yb + h - .012, .262), X, Y, .066, .0317, 'th%d' % i, 9)
    y, d = LV5[4]; [show(-.46 + .232 * c, y + .002, d - .05, (10, 9, 6, 13, 7)[c]) for c in range(5)]; rail(-.58, .58, y, d, [])
    [K.pic((-.46 + .232 * c - .06, y - .062, d + .006), X, Y, .12, .0576, 'C%d' % (10, 9, 6, 13, 7)[c], 9) for c in range(5)]
def jar(k, x, y, z): turn([(.034, 0), (.0375, .004), (.0375, .070), (.030, .082)], x, y, z, 0, 'u6', 16, wrap=None); jw(k, x, y, z); turn([(.0335, .078), (.0335, .098), (.031, .100)], x, y, z, 0, ('u1', 'u4', 'u2', 'u3')[k], 16)
def jw(k, x, y, z): # the label round it
    u = K.at['J%d' % k]; n = 12; T_ = [(q / n - .5) * math.pi * 1.5 for q in range(n + 1)]; K.grid([[(x + .0378 * math.sin(q), y + h, z + .0378 * math.cos(q)) for q in T_] for h in (.010, .064)], [[(math.sin(q), 0, math.cos(q)) for q in T_]] * 2, [[(u[0] + (u[2] - u[0]) * (.25 + (q / (2 * math.pi)) * .98) , v) for q in T_] for v in (u[3], u[1])], GS)
def pack(i, x, y, z, t=.05, lean=.10): # a pack of noodles standing: a filled pouch
    u0, v0, u1, v1 = K.at['N%d' % i]; w, h = .150, .205; P, N, U = [], [], []; AX = (0, .05, .2, .5, .8, .95, 1)
    for b in range(9): q = b / 8; g = max(0., math.sin(math.pi * min(1, max(0, (q - .02) / .93)))) ** .5; P.append([(x + (a - .5) * w, y + h * q, z - lean * h * q + t * .5 * g * max(0., math.sin(math.pi * a)) ** .4) for a in AX]); N.append([((a - .5) * 1.6 * g, (q - .5) * 1.1 + .1, 1) for a in AX]); U.append([(u0 + (u1 - u0) * a, v1 + (v0 - v1) * q) for a in AX])
    K.grid(P, N, U, GS)
def sgC(): # noodles and sauces
    LV = [(.26, .46), (.70, .39), (1.10, .37), (1.48, .35), (1.80, .33)]; rack('H2', LV); y, d = LV[0]
    for c in range(5): x = -.58 + .232 * (c + .5); pile(x, y, d - .175, 13, 5); pile(x, y, d - .012, 13, 3 + c % 2)
    [K.pic((x - .075, y - .075, d + .006), X, Y, .15, .072, 'C13', 9) for x in (-.29, .29)]
    for j in (1, 2):
        y, d = LV[j]
        for c in range(7): x = -.58 + 1.16 / 7 * (c + .5); k = (c * 4 // 7 + j * 2 - 2) % 4; [pack(k, x + R.uniform(-.003, .003), y, d - .035 - r * .055) for r in range(3)]
        rail(-.58, .58, y, d, [(-.58 + 1.16 * (k + .5) / 4, 'V%d' % ((k + j * 2 - 2) % 4)) for k in range(4)])
    for j in (3, 4):
        y, d = LV[j]
        for c in range(11): k = (c * 4 // 11 + j) % 4; [jar(k, -.58 + 1.16 / 11 * (c + .5), y, d - .050 - r * .09) for r in range(2)]
        rail(-.58, .58, y, d, [(-.58 + 1.16 * (k + .5) / 4, 'W%d' % ((k + j) % 4)) for k in range(4)])
def snack():
    LV = [(.26, .46), (.66, .40), (.98, .38), (1.36, .36), (1.74, .34)]; rack('H3', LV); w = 1.16; A = -.58
    y, d = LV[0]; n = 11; st = w / n; [cup(c * 4 // n, A + st * (c + .5), y, d - .060 - r * .106) for r in range(3) for c in range(n)]; [cup(c * 4 // n, A + st * (c + .5), y + .1095, d - .063 - r * .106) for r in range(1, 3) for c in range(n) if (c * 3 + r) % 5]; rail(A, -A, y, d, [(A + w * (k + .5) / 4, 'tc%d' % k) for k in range(4)])
    for j in (1, 2):
        y, d = LV[j]; n = 7; st = w / n
        for c in range(n): g = 'gm%d' % ((c + (j - 1) * 5) % 10); q = st - .016; [block(A + st * c + .008, y + .012 + r * .030, d - .012 - r * .062, q, q * .4, .016, g) for r in range(5)]; K.box(A + st * (c + 1) - .003, A + st * (c + 1) + .001, y, y + .09, d - .30, d - .0085, 'steel', 'flrt', .3) if c < n - 1 else None
        K.box(A, -A, y, y + .022, d - .008, d - .004, 'steel', 'ftb', .4); rail(A, -A, y, d, [(A + st * (c + .5), 'tg%d' % ((c + (j - 1) * 5) % 10)) for c in range(n)])
    for j in (3, 4):
        y, d = LV[j]; n = 7; st = w / n; [bag('n%d' % ((c + j * 5) % 8), A + st * (c + .5), y, d - .045 - r * .085, .19, r * 2 + c, st - .010) for c in range(n) for r in range(2)]; rail(A, -A, y, d, [(A + st * (c + .5), 'tn%d' % ((c + j * 5) % 8)) for c in range(n)])
def mags(): papers(-.6, .575); K.box(-.6, -.588, .10, 2.32, .45, W - .02, 'white', 'flr', .25)
def fr(order): K.box(-.6, -.598, 0, 2.36, .50, W - .02, 'black', 'l', .4); K.box(.598, .6, 0, 2.36, .50, W - .02, 'black', 'r', .4); K.box(-.6, .6, 0, .10, .5, W - .06, 'black', 'f', .4); K.box(-.6, .6, 2.32, 2.34, .5, W - .02, 'black', 't', .4); fridge(-.6, .6, order, 'pop2')
def fridge1(): fr([[19, 20, 17, 18, 21, 17], [5, 6, 7, 11, 5, 6], [0, 1, 2, 3, 4, 0], [8, 9, 10, 7, 9, 8], [12, 13, 14, 12, 13, 14], [15, 16, 15, 16, 15, 16]])
def cas(): K.obj('stall'); K.box(-.6, .6, 0, .10, .5, W - .06, 'steel', 'f', .4); K.box(-.6, .6, 2.32, 2.34, .5, W - .02, 'white', 't', .4); [K.box(*q, 0, 2.32, .50, W - .001, 'white', f, .4) for q, f in (((-.602, -.600), 'l'), ((.600, .602), 'r'))]; case(-.6, .6)
def puds(k, x, y, z): turn([(.028, 0), (.038, .058), (.0405, .060), (.0405, .064)], x, y, z, 0, 'q%d' % k, 18, cap='Q%d' % k)
def sand(): # an open cooled case: rice balls, sandwiches, puddings
    K.obj('stall'); F = W; a = .6; K.box(-a, a, 0, .10, .5, F - .06, 'black', 'f', .4); K.box(-a, a, .10, .46, .5, F, 'white', 'f', .3); K.box(-a, a, .40, .46, F, F + .015, 'steel', 'ftlr', .4); K.band((-a + .035, .46, .60), X, Y, 1.13, 1.62, 'white', .14); K.box(-a, a, 2.32, 2.34, .5, F - .02, 'white', 't', .4)
    for s in (-1, 1): x0, x1 = sorted((s * a, s * (a - .035))); K.box(x0, x1, 0, 2.32, .5, F, 'white', 'frl', .16, c=.008)
    K.box(-a + .035, a - .035, 2.06, 2.32, .56, F - .03, 'white', 'fu', .3); K.pic((-a + .04, 2.10, F - .025), X, Y, 1.12, .1792, 'H5', .3, em=.6); lamp('stall', (-a + .06, 2.055, F - .16), X, Z, 1.08, .035, 30); A = -.565; w = 1.13
    for j, (y, d) in enumerate(((.46, .62), (.86, .52), (1.18, .48), (1.48, .44), (1.76, .40))):
        zf = .60 + d
        if j: K.box(A, -A, y - .014, y, .60, zf, 'steel', 'ftu', .16); lamp('stall', (A + .03, y - .0175, zf - .05), X, Z, w - .06, .018, 24)
        if j in (3, 4): # rice balls, three deep
            n = 10; st = w / n; [onigiri(A + st * (c + .5), y, zf - .035 - r * .075, 'o%d' % ((c * 6 // n + (j - 3) * 3) % 6)) for r in range(3) for c in range(n) if r or (c * 7 + j) % 9]; L = [(A + w * (k + .5) / 6, 'to%d' % ((k + (j - 3) * 3) % 6)) for k in range(6)]
        elif j in (1, 2): n = 8; st = w / n; [sandwich(A + st * (c + .5), y, zf - .055 - r * .11, 'w%d' % ((c // 2 + j) % 4)) for r in range(3) for c in range(n) if r or (c * 5 + j) % 7]; L = [(A + w * (k + .5) / 4, 'tw%d' % ((k + j) % 4)) for k in range(4)]
        else: n = 12; st = w / n; [puds(c * 4 // n, A + st * (c + .5), y + .065 * q, zf - .055 - r * .092) for r in range(4) for c in range(n) for q in range(2 if r else 1 + c % 2)]; L = [(A + w * (k + .5) / 4, 'X%d' % k) for k in range(4)]
        rail(A, -A, y, zf, L)
def isle(): # a table of souvenirs one walks round, 1.14 x .94
    a, b = .57, .47; K.obj('stall'); K.box(-a + .04, a - .04, 0, .07, -b + .04, b - .04, 'black', 'flrb', .4); K.box(-a, a, .07, .60, -b, b, 'wood', 'flrb', .2, c=.006); K.box(-a - .012, a + .012, .60, .632, -b - .012, b + .012, 'pwood', 'flrbt', .16); K.box(-.33, .33, .632, .80, -.20, .20, 'pwood', 'flrbt', .16); T0 = .632
    for s, t in ((1, 0), (-1, 2)):
        for c in range(4): k = (0, 0, 5, 5)[c] if s > 0 else (8, 8, 3, 3)[c]; pile(s * (-.42 + .28 * c) * .98, T0, s * (b - .02), k, 3 + (c * 2 + (s > 0)) % 3, t)
    for s, t, k in ((1, 1, 11), (-1, 3, 2)): [pile(s * (a - .02), T0, z, k, 4 + (z > 0), t) for z in (-.13, .13)]
    for s, t in ((1, 0), (-1, 2)): [pile(s * (-.115 + .23 * c), .80, s * .185, (4, 1)[c] if s > 0 else (7, 6)[c], 3 - c, t) for c in range(2)]
    K.box(-.012, .012, .80, 1.24, -.012, .012, 'steel', 'flrb', .3)
    for s in (1, -1): u = X if s > 0 else NX; o = lambda x, y, z: (s * x, y, s * z); K.pic(o(-.155, 1.16, .016), u, Y, .31, .22, 'P0' if s > 0 else 'P1', .3); [K.pic(o(x - .075, .52, b + .004), u, Y, .15, .072, 'C%d' % k, 9) for x, k in zip((-.28, .28), (0, 5) if s > 0 else (8, 3))]
    [K.pic((s * (a + .004), .52, s * .075), (0, 0, -s), Y, .15, .072, 'C%d' % k, 9) for s, k in ((1, 11), (-1, 2))]; plain((-.158, 1.157, -.0125), X, Y, .001, .001, 'u0')
def half(fn): # the same turned round
    n0 = {k: len(o['p']) for k, o in K.O.items()}; f0 = {k: (len(o['i']), len(o['f'])) for k, o in K.O.items()}; i0 = len(K.inst); l0 = len(LIGHTS); fn(1)
    m0 = {k: len(o['p']) for k, o in K.O.items()}; fn(-1)
    for k, o in K.O.items():
        s = m0.get(k, 0)
        for q in range(s, len(o['p'])): p = o['p'][q]; o['p'][q] = (-p[0], p[1], -p[2]); p = o['n'][q]; o['n'][q] = (-p[0], p[1], -p[2])
def gond(): # shelves for both sides, 1.88 x .88, 1.35 high
    K.obj('stall'); a, b = .94, .44; K.box(-a, a, 0, .09, -b + .04, b - .04, 'black', 'fb', .4)
    for s in (-1, 1): x0, x1 = sorted((s * a, s * (a - .025))); K.box(x0, x1, 0, 1.38, -b + .02, b - .02, 'pwood', 'flrbt', .20)
    K.box(-a, a, 1.36, 1.385, -.12, .12, 'pwood', 'ftub', .2)
    def side(s):
        A = -a + .025; w = 2 * a - .05; K.band((A, .09, .012), X, Y, w, 1.28, 'white', .16); K.box(A, -A, .09, .16, .012, b, 'pwood', 'f', .4)
        for j, (y, d) in enumerate(((.16, .44), (.52, .38), (.80, .34), (1.08, .30))):
            K.box(A, -A, y - .02, y, .012, d, 'pwood', 'ftu' if j else 'ft', .2); kk = j + (s < 0) * 2
            if j == 0: n = 8; st = w / n; [pile(A + st * (c + .5), y, d - .165 * r - .012, ((3, 3, 0, 0, 9, 9, 11, 11) if s > 0 else (1, 1, 10, 10, 6, 6, 7, 7))[c], 4 + (c + r) % 2) for c in range(n) for r in range(2)]; L = [(A + w * (k + .5) / 4, 'C%d' % ((3, 0, 9, 11) if s > 0 else (1, 10, 6, 7))[k]) for k in range(4)]; K.band((A, y - .036, d + .003), X, Y, w, .036, 'white', .4); [K.pic((x - .055, y - .053, d + .006), X, Y, .11, .0528, t, 9) for x, t in L]; continue
            if kk % 3 == 1: n = 11; st = w / n; [bag('n%d' % ((c + j * 3) % 8), A + st * (c + .5), y, d - .040 - r * .08, .185, r * 2 + c, st - .012) for c in range(n) for r in range(2)]; L = [(A + st * (c + .5), 'tn%d' % ((c + j * 3) % 8)) for c in range(n)]
            elif kk % 3 == 2: n = 12; st = w / n; [block(A + st * c + .006, y + .010 + r * .028, d - .012 - r * .055, st - .013, (st - .013) * .4, .016, 'gm%d' % ((c + j) % 10)) for c in range(n) for r in range(4)]; L = [(A + st * (c + .5), 'tg%d' % ((c + j) % 10)) for c in range(n)]
            else: n = 17; st = w / n; [cup(c * 4 // n, A + st * (c + .5), y, d - .060 - r * .106) for r in range(2) for c in range(n) if r or (c * 5) % 11]; L = [(A + w * (k + .5) / 4, 'tc%d' % k) for k in range(4)]
            rail(A, -A, y, d, L)
        [K.pic((x - .11, 1.385, .048), X, (0, .97, -.24), .22, .156, 'P%d' % p, .3) for x, p in ((-.45, 3 if s > 0 else 5), (.45, 4 if s > 0 else 2))]
    half(side)
def screen_(x, z, y=.90): # a till's two screens; staff stand at -z
    K.slab((x - .16, y, z - .10), X, Y, Z, .32, .035, .20, 'black', '', .4); K.slab((x - .025, y + .03, z - .02), X, Y, Z, .05, .12, .04, 'black', '', .4); K.slab((x - .15, y + .11, z - .045), X, (0, .94, .34), (0, -.34, .94), .30, .20, .018, 'black', '', .4); K.pic((x + .143, y + .122, z - .050), NX, (0, .94, .34), .286, .18, 'screen', .3, em=.7); K.pic((x - .13, y + .132, z - .022), X, (0, .94, .34), .26, .15, 'pay', .3, em=.35, part=(.1, .28, .9, .66)); K.slab((x + .22, y, z + .06), X, (0, .8, -.6), (0, .6, .8), .085, .15, .03, 'black', '', .3); K.pic((x + .23, y + .045, z + .095), X, (0, .8, -.6), .065, .05, 'screen', .3, em=.6)
def reg(): # the till, 2.08 x .68
    K.obj('stall'); a, b = 1.04, .33; K.box(-a + .03, a - .03, 0, .09, -b + .05, b - .05, 'black', 'flrb', .4); K.box(-a, a, .09, .86, -b, b - .02, 'wood', 'flr', .3); K.box(-a, a, .09, .86, -b, b - .02, 'white', 'b', .3); K.box(-a - .01, a + .01, .86, .90, -b - .01, b + .01, 'pwood', 'flrbtu', .2)
    for x in (-.48, .52): screen_(x, -.10); K.slab((x - .13, .90, .13), X, Y, Z, .26, .012, .17, 'black', '', .4); plain((x - .12, .9135, .29), X, NZ, .24, .15, 'dark')
    [block(-.98 + .13 * c, .905 + .028 * r, .29 - r * .05, .118, .047, .016, 'gm%d' % ((c * 3) % 10)) for c in range(2) for r in range(4)]; K.pic((-.115, .902, .30), X, (0, .97, -.24), .15, .105, 'P4', .3); plain((.035, .902, .299), NX, (0, .97, -.24), .15, .105, 'u0'); K.pic((-.60, .60, b - .017), X, Y, 1.2, .192, 'H8', .3)
    for i in range(3): bg_(.88, .90, .02 - .012 * i)
    [turn([(.030, 0), (.030, .10)], .02 + .07 * i, .90, -.22, 0, 'u%d' % (0, 4)[i], 14) for i in range(2)]; K.pic((.70, .30, b - .0165), X, Y, .30, .21, 'P2', .3)
def bg_(x, y, z): # a paper bag standing
    w, h, d = .24, .28, .09; K.quad((x - w / 2, y, z + d / 2), X, Y, w, h, (*mid('u2'), *mid('u2')), GS, 9); K.pic((x - .08, y + .10, z + d / 2 + .0006), X, Y, .16, .064, 'L0', 9); plain((x + w / 2, y, z + d / 2), NZ, Y, d, h, 'u2'); plain((x - w / 2, y, z - d / 2), Z, Y, d, h, 'u2'); plain((x + w / 2, y, z - d / 2), NX, Y, w, h, 'u2')
def cafw(): # the café's back wall, 3.0 x .52: counter, machine, cups, beans, the menu
    a = 1.5; K.obj('stall'); K.band((-a, .90, .012), X, Y, 2 * a, 1.90, 'wood', .22); K.box(-a, a, 0, .09, .03, .44, 'black', 'f', .4); K.box(-a, a, .09, .86, .02, .50, 'wood', 'flr', .3); [K.box(-a + .5 * i - .003, -a + .5 * i + .003, .11, .85, .50, .502, 'black', 'f', .4) for i in range(1, 6)]; K.box(-a - .005, a + .005, .86, .90, .01, .52, 'stone', 'flrt', .25); K.pic((-1.35, 1.92, .05), X, Y, 2.7, .9375, 'M0', .3, em=.38, part=(0, 0, 1, 1)) if 0 else K.pic((-1.05, 1.93, .05), X, Y, 2.1, .729, 'M0', .3, em=.45); K.slab((-1.075, 1.905, .012), X, Y, Z, 2.15, .78, .036, 'black', 'b', .5)
    for y in (1.40, 1.68): K.box(-a + .06, a - .06, y - .025, y, .012, .24, 'pwood', 'ftulr', .2); lamp('stall', (-a + .10, y - .028, .19), X, Z, 2 * a - .2, .014, 17)
    for i in range(20): (K.pic((-1.40 + .125 * i - .05 + (i // 4) * .06, 1.40, .17), X, Y, .11, .17, 'M%d' % (2 + i // 4 % 3), .2), plain((-1.40 + .125 * i + .06 + (i // 4) * .06, 1.40, .17), NZ, Y, .06, .165, ('u5', 'u3', 'dark')[i // 4 % 3])) if i < 16 else None
    for i in range(13): x = -1.38 + .23 * i; [turn([(.026, 0), (.040, .030), (.041, .066), (.038, .067), (.034, .020)], x, 1.68 + .036 * q, .13, 0, ('u0', 'u0', 'u6')[i % 3], 14) for q in range(2 + i % 2)]
    # the espresso machine and two grinders
    K.box(-.98, -.22, .93, 1.02, .10, .46, 'steel', 'flrt', .2, c=.01); K.box(-.98, -.22, 1.02, 1.30, .10, .30, 'steel', 'flr', .2, c=.01); K.box(-1.0, -.20, 1.30, 1.38, .08, .46, 'steel', 'flrtu', .2, c=.012); K.box(-1.0, -.20, 1.315, 1.365, .461, .463, 'black', 'f', .4); [(turn([(.030, 0), (.034, .05)], x, 1.25, .38, 0, 'u4', 14), K.slab((x - .012, 1.255, .40), X, Y, Z, .024, .022, .13, 'black', 'b', .4), turn([(.024, 0), (.036, .055)], x, 1.021, .38, 0, 'u0', 14)) for x in (-.80, -.40)]; [K.box(x - .035, x + .035, .905, .93, .14, .42, 'black', 'flr', .4) for x in (-.92, -.28)]
    for x in (.02, .24): K.box(x - .08, x + .08, .90, 1.10, .14, .36, 'black', 'flrt', .3, c=.01); turn([(.05, 0), (.085, .15), (.087, .16)], x, 1.10, .25, 0, 'u5', 18)
    [turn([(.030, 0), (.0415, .092), (.043, .094), (.043, .098)], .55 + .10 * (i % 4), .90 + .098 * (i // 4), .28, 0, 'u0', 16, wrap=None) for i in range(12)]; K.box(1.02, 1.40, .90, 1.24, .08, .44, 'steel', 'flrt', .2, c=.01); K.box(1.06, 1.36, .94, 1.20, .441, .443, 'black', 'f', .4); K.pic((1.08, 1.10, .4445), X, Y, .10, .065, 'screen', 9, em=.5)
def slice_(k, x, y, z): # a slice of cake: point toward the front left
    a = K.at['K%d' % k]; t = K.at['k%d' % k]; L_, w, h = .11, .066, .062; A, B, C_ = (x - .010, z + L_ / 2), (x - .010 - w / 2, z - L_ / 2), (x - .010 + w / 2, z - L_ / 2)
    for P, Q_ in ((B, A), (A, C_)): u = np.array((Q_[0] - P[0], 0, Q_[1] - P[1])); l = np.linalg.norm(u); K.quad((P[0], y, P[1]), u / l, Y, l, h, (a[0], a[3], a[2], a[1]), GS, 9)
    K.grid([[(A[0], y + h, A[1]), (A[0], y + h, A[1])], [(B[0], y + h, B[1]), (C_[0], y + h, C_[1])]], [[(0, 1, 0)] * 2] * 2, [[((t[0] + t[2]) / 2, t[3])] * 2, [(t[0], t[1]), (t[2], t[1])]], GS); k == 0 and turn([(.006, 0), (.0125, .006), (.010, .015), (.002, .022)], x - .010, y + h, z - .025, 0, 'red', 10); turn([(.052, 0), (.058, .004)], x - .01, y - .0045, z, 0, 'u0', 18)
def cafb(): # the café's front counter with cakes behind glass, 3.04 x .78
    a, b = 1.52, .39; K.obj('stall'); K.box(-a + .04, a - .04, 0, .09, -b + .05, b - .05, 'black', 'flrb', .4); K.box(-a, a, .09, .88, -b, b - .02, 'wood', 'lr', .3); K.box(-a, .12, .09, .88, -b, b - .02, 'wood', 'f', .25); K.box(1.36, a, .09, .88, -b, b - .02, 'wood', 'f', .3); K.box(-a, a, .09, .88, -b, b - .02, 'white', 'b', .4); K.box(-a - .01, .12, .88, .92, -b - .01, b + .01, 'stone', 'flrbt', .22)
    x0, x1 = .12, 1.36; K.box(x0, x1, .09, .34, -b, b - .02, 'wood', 'f', .3); K.box(x0, x0 + .02, .34, 1.26, -b + .02, b - .02, 'steel', 'flrbt', .3); K.box(x1 - .02, x1, .34, 1.26, -b + .02, b - .02, 'steel', 'flrbt', .3); K.box(x0, x1, 1.26, 1.29, -b + .02, b - .02, 'steel', 'flrbtu', .3); K.band((x0 + .02, .34, -b + .06), X, Y, x1 - x0 - .04, .92, 'white', .16); K.box(x0 + .02, x1 - .02, .32, .34, -b + .06, b - .03, 'white', 't', .16); K.box(1.36, a + .01, .88, .92, -b - .01, b + .01, 'stone', 'flrbt', .3); lamp('stall', (x0 + .05, 1.257, b - .09), X, Z, x1 - x0 - .10, .02, 30)
    for j, (y, d) in enumerate(((.345, .30), (.66, .24), (.96, .18))):
        if j: K.box(x0 + .02, x1 - .02, y - .010, y, -b + .06, d, 'steel', 'ftu', .16); lamp('stall', (x0 + .06, y - .0135, d - .04), X, Z, x1 - x0 - .12, .014, 18)
        n = 8; st = (x1 - x0 - .06) / n
        for c in range(n):
            x = x0 + .03 + st * (c + .5)
            for r in range(3 if j < 2 else 2):
                z = d - .075 - r * .145
                if j < 2: slice_((c // 2 + j) % 4, x, y + .0045, z)
                elif c % 2 == 0: sandwich(x + st * .3, y, z + .03, 'w%d' % (c // 2 % 4))
        [board(x0 + .03 + st * (c * 2 + 1), y + .002, d - .008, ('Y%d' % ((c + j) % 4)) if j < 2 else 'tw%d' % c, .085, .041) for c in range(4)]
    K.obj('glass'); K.quad((x0 + .02, .34, b - .025), X, Y, x1 - x0 - .04, .92, (0, 0, 1, 1), 0, 9); K.obj('stall'); screen_(-.62, -.06, .92); K.slab((-1.02, .92, .12), X, Y, Z, .26, .012, .17, 'black', '', .4); [turn([(.030, 0), (.0415, .092), (.043, .094), (.043, .098)], -1.36 + .10 * (i % 2), .92 + .098 * (i // 2), -.10, 0, 'u0', 16) for i in range(6)]
    turn([(.055, 0), (.055, .15), (.045, .165)], -1.30, .92, .20, 0, 'u6', 20); turn([(.047, .165), (.047, .185)], -1.30, .92, .20, 0, 'u5', 20); K.pic((-.25, .922, .28), X, (0, .97, -.24), .19, .135, 'P5', .3); plain((-.06, .922, .279), NX, (0, .97, -.24), .19, .135, 'u0')
def ctab(): turn([(.20, 0), (.20, .012), (.03, .03), (.03, .69), (.10, .70)], 0, 0, 0, 0, 'u1', 24); K.obj('stall'); disc_(.32, .705, .738, 'pwood'); turn([(.026, 0), (.040, .030), (.041, .066), (.038, .067), (.034, .055)], .12, .745, .10, 0, 'u0', 16); turn([(.066, 0), (.072, .006)], .12, .739, .10, 0, 'u0', 20)
def disc_(r, y0, y1, n, k=28): # a round board of wood
    T_ = [q * 2 * math.pi / k for q in range(k + 1)]; S = K.ph[n]; st = 3 + K.phn.index(n); K.grid([[(r * math.sin(q), y, r * math.cos(q)) for q in T_] for y in (y0, y1)], [[(math.sin(q), 0, math.cos(q)) for q in T_]] * 2, [[(r * q / S, y / S) for q in T_] for y in (y0, y1)], st); K.grid([[(f * r * math.sin(q), y1, f * r * math.cos(q)) for q in T_] for f in (1, .5, .01)], [[(0, 1, 0)] * (k + 1)] * 3, [[(f * r * math.sin(q) / S, f * r * math.cos(q) / S) for q in T_] for f in (1, .5, .01)], st)
def stool(): turn([(.17, 0), (.17, .012), (.022, .026), (.022, .43)], 0, 0, 0, 0, 'u4', 22); disc_(.17, .435, .475, 'wood', 24)
def bask(): # shopping baskets in a pile
    K.obj('stall')
    for q in range(7):
        y = .05 + q * .055; w0, w1, d0, d1, h = .185, .215, .125, .15, .20 if q == 6 else .055; e = 'blue'
        for s in (1, -1): n = np.array((0, .15, s)); K.quad((-s * w0, y, s * d0), (s, 0, 0), (0, h, s * (d1 - d0) * h / .2) / np.linalg.norm((h, (d1 - d0) * h / .2)), 2 * w0 + .02, h, (*mid(e), *mid(e)), SET(e), 9); K.quad((s * w0, y, s * d0), (0, 0, -s), (s * (w1 - w0) * h / .2, h, 0) / np.linalg.norm((h, (w1 - w0) * h / .2)), 2 * d0 + .02, h, (*mid(e), *mid(e)), SET(e), 9)
        cbox(-w1, w1, y + h - .012, y + h, -d1 - .004, -d1 + .008, e, 'fbt'); cbox(-w1, w1, y + h - .012, y + h, d1 - .008, d1 + .004, e, 'fbt'); cbox(-w1 - .004, -w1 + .008, y + h - .012, y + h, -d1, d1, e, 'lrt'); cbox(w1 - .008, w1 + .004, y + h - .012, y + h, -d1, d1, e, 'lrt')
    y = .05 + 6 * .055; plain((-.185, y + .01, .125), X, NZ, .37, .25, 'dark'); cbox(-.20, .20, 0, .05, -.14, .14, 'u4', 'flrb')
PIECES = dict(sgA=(sgA, 0), sgA2=(lambda: sgA(((8, 8, 8, 6, 6), (2, 2, 7, 7, 7), (0, 0, 0, 11, 11), (3, 3, 1, 1, 1), (12, 12, 12, 5, 5)), 'H1'), 0), sgB=(sgB, 0), sgC=(sgC, 0), snack=(snack, 0), mags=(mags, -.45), fridge=(fridge1, -.5), case=(cas, -.5), sand=(sand, -.5), isle=(isle, 0), gond=(gond, 0), reg=(reg, 0), cafw=(cafw, 0), cafb=(cafb, 0), ctab=(ctab, 0), stool=(stool, 0), bask=(bask, 0))
P = {}
for n, (f, dz) in PIECES.items():
    R.seed(len(n) * 7 + ord(n[-1])); K.O = {}; K.inst = []; LIGHTS.clear(); K.obj('stall'); K.o = K.O['stall']; f(); O = {k: K.arrays(k) for k in K.O if len(K.O[k]['p'])}
    for o in O.values(): o['p'] = o['p'] + np.array((0, 0, dz), np.float32); o['n'] = o['n'] / (np.linalg.norm(o['n'], axis=1, keepdims=True) + 1e-9)
    if 'fridge' == n: BOX = [float(v) for v in (G0, G1, GB + dz, W - .086 + dz)]
    P[n] = dict(O=O, inst=[{**q, 'p': (q['p'][0], q['p'][1], q['p'][2] + dz)} for q in K.inst], lights=[(l[0], tuple(np.asarray(l[1], float) + np.array((0, 0, dz))), *l[2:]) for l in LIGHTS], dz=dz); print(n, {k: (len(o['p']), len(o['i']), len(o['f'])) for k, o in O.items()}, 'goods', len(K.inst), 'size', np.round(np.concatenate([o['p'] for o in O.values()]).min(0), 2), np.round(np.concatenate([o['p'] for o in O.values()]).max(0), 2), flush=True)
if os.environ.get('SIZES'): sys.exit()

# ================= a shop to work the light out in: a wall of shelves, tables, the till; next door the café =================
L0 = src[src.index('# ================= light ================='):src.index("AR = {n:")]; L1 = src[src.index('def plane('):src.index('CREAM = surf')]; L2 = src[src.index('def lampo('):src.index('for k, a, ux, uy, wd, hg, pw in LIGHTS')]; L3 = src[src.index('def select('):src.index("print('tris'")]
exec(L0); MATS.append(surf('gift', image('gift_look.png'))); exec(L1); LO = {1: [], 2: []}; exec(L2); exec(L3)
SC.cycles.max_bounces = 6; SC.cycles.diffuse_bounces = 5; w = bpy.data.worlds.new('w'); SC.world = w; w.use_nodes = True; BG = w.node_tree.nodes['Background']; BG.inputs[1].default_value = 0; from mathutils import Matrix
WALL_ = [('sgB', -5.4), ('sgA', -4.2), ('sgC', -3.0), ('sgA2', -1.8), ('snack', -.6), ('mags', .6), ('fridge', 1.8), ('case', 3.0), ('sand', 4.2), ('fridge', 5.4)]; HZ = 7.2; HC = 2.80 # the ceiling's height
PLACE = [(n, x, .03, 0) for n, x in WALL_] + [('isle', -4.0, 2.75, 0), ('isle', -1.75, 2.75, 0), ('gond', 1.1, 2.75, 0), ('gond', 4.0, 2.75, 0), ('isle', -4.0, 4.85, 0), ('gond', -1.2, 4.85, 0), ('isle', 1.4, 4.85, 0), ('reg', 5.0, 5.2, 0), ('bask', 3.2, 6.4, 0)] + [('sgA', -5.97, 1.9, 1), ('snack', -5.97, 3.1, 1), ('sgC', -5.97, 4.3, 1), ('sgB', 5.97, 1.9, 3), ('sgA2', 5.97, 3.1, 3)]
CX = 12; PLACE += [('cafw', CX, .02, 0), ('cafw', CX + 3, .02, 0), ('cafb', CX, 2.0, 0), ('cafb', CX + 3, 2.0, 0)] + [(n, CX + x + dx, z, 0) for x in (0, 2.4) for z in (4.0, 5.7) for n, dx in (('ctab', 0), ('stool', -.55), ('stool', .55))]
OB = {}; FIRST = {}
for n, x, z, q in PLACE:
    for k in ('stall', 'prox'):
        if k not in P[n]['O']: continue
        o = bpy.data.objects.new(n + k, OB[n, k].data) if (n, k) in OB else mesh(n + '_' + k, P[n]['O'][k], MATS); (n, k) in OB and SC.collection.objects.link(o); OB.setdefault((n, k), o); o.matrix_world = Matrix.Translation(B3((x, 0, z))) @ Matrix.Rotation(q * math.pi / 2, 4, 'Z')
    FIRST.setdefault(n, (x, z, q)); c, s = [(1, 0), (0, 1), (-1, 0), (0, -1)][q]; rt = lambda v, t=1: np.array((c * v[0] + s * v[2] + x * t, v[1], -s * v[0] + c * v[2] + z * t))
    for l in P[n]['lights']: _, a, ux, uy, wd, hg, pw = l; pw > 0 and lampo(2, rt(np.asarray(a, float)), rt(np.asarray(ux, float), 0), rt(np.asarray(uy, float), 0), wd, hg, pw)
WALM = surf('wall', None, (.74, .72, .68)); FLM = surf('fl', None, (.52, .49, .44)); CEM = surf('ce', None, (.80, .80, .79))
FL = plane('floor', -6, 6, 0, 13, 0, FLM); plane('floor2', CX - 1.6, CX + 4.6, 0, 13, 0, FLM); plane('ce', -6, 6, 0, HZ, HC, CEM, flip=True); plane('ce2', CX - 1.6, CX + 4.6, 0, HZ, HC, CEM, flip=True); plane('ch', -9, 20, HZ, 13, 3.2, CEM, flip=True)
def wall(a, b, y0=0, y1=HC): me = bpy.data.meshes.new('w'); me.from_pydata([B3(p) for p in ((a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1]))], [], [(0, 1, 2, 3)]); me.materials.append(WALM); SC.collection.objects.link(bpy.data.objects.new('w', me))
wall((-6, 0), (6, 0)); wall((-6, 0), (-6, HZ)); wall((6, 0), (6, HZ)); wall((-6, HZ), (6, HZ), 2.45, 3.2); wall((CX - 1.6, 0), (CX + 4.6, 0)); wall((CX - 1.6, 0), (CX - 1.6, HZ)); wall((CX + 4.6, 0), (CX + 4.6, HZ)); wall((CX - 1.6, HZ), (CX + 4.6, HZ), 2.45, 3.2); wall((-9, 13), (20, 13), 0, 3.2)
def panel(x, z, y=HC, pw=15.): lampo(1, np.array((x - .6, y - .004, z - .15)), np.array(X, float), np.array(Z, float), 1.2, .30, pw)
PAN = lambda L_, D_: [((i - (nx - 1) / 2) * L_ / nx, D_ * (j + .5) / nz) for nx, nz in [(max(1, round(L_ / 2.2)), max(1, round(D_ / 1.75)))] for i in range(nx) for j in range(nz)] # the same rule as in the page
[panel(x, z) for x, z in PAN(12, HZ)]; [panel(CX + 1.5 + x, z) for x, z in PAN(6.2, HZ)]; [panel(x, z, 3.2, 12.) for x in range(-8, 20, 3) for z in (8.6, 11.0)]
def only(k): [setattr(o, 'hide_render', kk != k) for kk, L_ in LO.items() for o in L_]
print('pieces', len(PLACE), 'lamps', len(LO[1]), len(LO[2]), 'points', sum(len(q['p']) for v in P.values() for q in v['O'].values()), flush=True)
if os.environ.get('LOOK'):
    [setattr(o, 'hide_render', False) for L_ in LO.values() for o in L_]; SC.cycles.samples = int(os.environ.get('SMP', 24)); SC.cycles.use_denoising = True; SC.cycles.max_bounces = 3; SC.view_settings.view_transform = 'AgX'; SC.view_settings.exposure = float(os.environ.get('EXPO', .3)); SC.render.resolution_x, SC.render.resolution_y = 900, 600
    for i, (p, t, fv) in enumerate([[tuple(map(float, q.split(','))) for q in v.split('|')] for v in os.environ['LOOK'].split(';')]): c = bpy.data.cameras.new('c'); c.angle = math.radians(fv[0]); o = bpy.data.objects.new('c', c); o.location = B3(p); o.rotation_euler = (Vector(B3(t)) - Vector(B3(p))).to_track_quat('-Z', 'Y').to_euler(); SC.collection.objects.link(o); SC.camera = o; SC.render.filepath = '/tmp/look%d.png' % i; bpy.ops.render.render(write_still=True)
    sys.exit()
exec(open(os.path.join(HERE, 'roomsw.py'), encoding='utf8').read())
