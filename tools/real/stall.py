# The stall "駅弁 はこべ亭" with the piece of platform round it, and the light on all of it, worked out with Blender (Cycles):
#   python stall.py DIR          DIR holds what tiles.py and pack.py wrote; writes real.bin / real.json (shapes with their light), floor.png (light on the floor), env.png
#   FAST=1: few samples
# Light is kept apart by where it comes from: red = the sky, green = the tubes under the platform's roof, blue = the lamps of the shop. The page mixes the three
# after the time of day, so nothing has to be worked out there. Shapes and colours after photos of the real platforms and stalls named in the README.
import bpy, sys, os, math, json, random, struct, numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from mesh import Kit
DIR = sys.argv[1]; FAST = bool(os.environ.get('FAST')); K = Kit(DIR); R = random.Random(12); X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1); NX, NZ = (-1, 0, 0), (0, 0, -1)
LIGHTS = [] # (which: 1 tubes, 2 shop; corner, along, up, w, h, strength): what gives light, also drawn as bright faces by the page
def lamp(o, a, ux, uy, w, h, k=1., shown=True, em=1.): LIGHTS.append((2, a, ux, uy, w, h, k)); shown and K.obj(o).band(a, ux, uy, w, h, 'white', 9, em=em)

# ================= the stall: this half and the same again turned round =================
SHOP = os.environ.get('SHOP', 'bento'); NAME = SHOP; SHOP, OFF = ('wait', 7.) if SHOP == 'waitc' else (SHOP, 0.); ONCE = SHOP in ('kishi', 'plain', 'wait') # one whole house, not two halves back to back
L, W = 3.05, 1.25; BT = json.load(open(os.path.join(DIR, 'goods.json')))['bento']
S = K.obj('stall')
POST = dict(bento=('post0', 'post1'), kiosk=('post2', 'post3')).get(SHOP, ('post0', 'post1'))
# body: steel plinth, wooden slats, white band, posts; louvres round the top as on the real stalls
def slats(x0, x1, y0, y1, z): K.band((x0, y0, z), X, Y, x1 - x0, y1 - y0, 'wood', .5)
FZ = W + .10 # front of the louvre band
def body():
    K.box(-L - .10, L + .10, 2.36, 2.98, -.02, FZ, 'louvre', 'flr', .45, c=.07); K.box(-L - .10, L + .10, 2.98, 3.0, -.02, FZ, 'white', 't', .8); K.box(-L - .11, L + .11, 2.32, 2.36, -.02, FZ + .01, 'steel', 'flr', .6, c=.07); K.box(-L - .10, L + .10, 2.98, 3.02, -.02, FZ + .005, 'steel', 'flrt', .8, c=.07)
    K.band((-L, 2.32, 0), X, Z, 2 * L, FZ, 'white', .3) # ceiling
    for x0, x1 in ((-L, -L + .09), (L - .09, L)): K.box(x0, x1, .10, 2.32, W - .34, W, 'white', 'flr', .3, c=.012)
    K.box(-L + .02, L - .02, 0, .10, 0, W - .03, 'steel', 'flr', .5)
    for s in (-1, 1): # the short sides: slats below, a poster in a steel frame above
        x = s * L; a = Z if s < 0 else NZ; q = lambda z: (x, 0, z if s < 0 else W - z)
        o = lambda y, z, dx=0: (x + s * dx, y, z) # half the side, from the middle to the front
        z0 = 0 if s < 0 else W - .34; K.band(o(.10, z0), a, Y, W - .34, .70, 'wood', .4); K.band(o(.80, z0), a, Y, W - .34, .10, 'white', .4); K.band(o(.90, z0), a, Y, W - .34, 1.42, 'white', .3)
        pz = .06; K.slab(o(.985, pz if s < 0 else pz + .72, .0), a, Y, (s, 0, 0), .72, 1.02, .022, 'steel', 'b', .4); K.pic(o(1.005, (pz + .02) if s < 0 else pz + .70, .0235), a, Y, .68, .98, POST[s > 0], .25)
if SHOP in ('bento', 'kiosk'): body()
# ---- the case of cooled lunch boxes ----
DECK = [(.50, .60, .68, .20), (1.00, .60, .40, .06), (1.36, .60, .36, .06), (1.70, .60, .32, .05)] # height, back, depth, how much the front hangs
WALL = dict(misokatsu=(120, 24, 22), makunouchi=(120, 24, 22), tenmusu=(190, 156, 104), sakeikura=(196, 154, 74), tebasaki=(120, 24, 22), ebifurai=(120, 24, 22)) # the outside of the tray, else black
def bento(x, y, z, k, open_, a=0, tilt=0, n=1, front=True): # n boxes in a pile; x, z the middle, y the underside. open_: under a clear lid (the page lays tray, dish and lid), else in a paper sleeve
    w, d, h = .205, .147, .0445; c, s = math.cos(a), math.sin(a); ct, st = math.cos(tilt), math.sin(tilt); U = np.array([c, 0, -s]); V0 = np.array([s, 0, c]); V = V0 * ct + np.array([0, -st, 0]); N = np.cross(V, U); N = -N if N[1] < 0 else N; p = np.array([x, y, z], float); H = n * .0465
    if open_: # the plain body that stands for it in the working out of the light
        o = K.o; K.obj('prox'); b0 = len(K.o['p']); u = K.at['cf_' + k]; uv = ((u[0] + u[2]) / 2, (u[1] + u[3]) / 2) * 2; t = p + N * (H - .012); K.quad(t - U * w / 2 + V * d / 2, U, -V, w, d, uv, 1, .11); [K.quad(q, u_, N, w_, H - .012, uv, 1, .25) for q, u_, w_ in ((p - U * w / 2 + V * d / 2, U, w), (p + U * w / 2 + V * d / 2, -V, d), (p - U * w / 2 - V * d / 2, V, d))]; K.o = o
        for i in range(n):
            if front or i == n - 1: K.inst.append(dict(t='f_' + k, p=tuple(p + N * i * .0465), a=a, tilt=tilt, top=i == n - 1, v=(b0, 3, 3), wall=WALL.get(k, (26, 23, 24))))
        q = p + N * ((n - 1) * .0465 + .04285); K.obj('stall').pic(q + U * (w / 2 - .024 - .068) + V * (d / 2 - .022), U, -V, .068, .0306, 'k_' + k, 9); return
    K.obj('stall'); q = p + N * H; e = .0035; T_ = 's_' + k; x0, y0, x1, y1 = K.at[T_]; dx, dy = (x1 - x0) * e / w, (y1 - y0) * e / d
    K.pic(q - U * (w / 2 - e) + V * (d / 2 - e), U, -V, w - 2 * e, d - 2 * e, T_, .11, part=(e / w, e / d, 1 - e / w, 1 - e / d))
    for i in range(n):
        b = p + N * i * .0465; f = lambda c0, u_, o_, w_, pt: K.pic(c0 + o_ * 0, u_, N, w_, h - e, 'e_' + k, .25, part=pt)
        for c0, u_, w_, pt, A, B in ((b - U * w / 2 + V * d / 2, U, w, (0, 0, 1, 1), (x0, y1), (x1, y1)), (b + U * w / 2 + V * d / 2, -V, d, (0, 0, .62, 1), (x1, y1), (x1, y0)), (b - U * w / 2 - V * d / 2, V, d, (0, 0, .62, 1), (x0, y0), (x0, y1))):
            o_ = np.cross(u_, N); o_ = -o_ if o_ @ (c0 + u_ * w_ / 2 - b) < 0 else o_; f(c0, u_, o_, w_, pt); m = ((x0 + x1) / 2, (y0 + y1) / 2); inn = lambda P: (P[0] + math.copysign(dx, m[0] - P[0]), P[1] + math.copysign(dy, m[1] - P[1])) # the folded edge: a strip of the sleeve's own picture, rounded by its normals
            lo0, lo1 = c0 + N * (h - e), c0 + u_ * w_ + N * (h - e); hi0, hi1 = c0 + N * h - o_ * e + u_ * e, c0 + u_ * (w_ - e) + N * h - o_ * e; K.grid([[lo0, lo1], [hi0, hi1]], [[o_, o_], [N, N]], [[A, B], [inn(A), inn(B)]], 2)
OK_ = [0, 0, 1, 2, 3, 4, 4, 5]
def onigiri(x, y, z, n): # a rounded triangle of rice in seaweed and film, standing, its corners rounded
    u0, v0, u1, v1 = K.at[n]; w, h, d = .096, .086, .034; O = []; rr = .016; C = [(0, h - rr * 1.45), (-w / 2 + rr, rr), (w / 2 - rr, rr)]
    for i, (cx, cy) in enumerate(C): a0 = [30, 150, 270][i]; O += [(cx + rr * math.cos(math.radians(a0 + q * 24)), cy + rr * math.sin(math.radians(a0 + q * 24))) for q in range(6)]
    O = np.array(O)[::-1]; O = np.vstack([O, O[:1]]); mid = np.array([0, h * .42]); P, N, U = [], [], []
    for f, zz, nz in ((.02, .0045, 1), (.55, .004, .98), (.84, .0015, .85), (.97, -.0035, .45), (1, -.009, .02), (1, -d + .004, -.02), (.9, -d, -.5)): Q = mid + (O - mid) * f; P.append([(x + a, y + b, z + d / 2 + zz) for a, b in Q]); D_ = (O - mid) / np.linalg.norm(O - mid, axis=1, keepdims=True); s_ = math.sqrt(1 - min(1, nz * nz)); N.append([(a * s_, b * s_, nz) for a, b in D_]); U.append([(u0 + (u1 - u0) * (.5 + a / w * .98), v1 - (v1 - v0) * (.01 + b / h * .98)) for a, b in Q])
    K.obj('stall').grid(P, N, U, 1)
def sandwich(x, y, z, n): # two cut sandwiches one on the other in a clear pack: the slices of bread stand out, what lies between them a little further back
    u0, v0, u1, v1 = K.at[n]; w, h, t = .116, .094, .24; YS = [0, .015, .05, .10, .13, .30, .33, .36, .45, .47, .53, .55, .62, .66, .84, .87, .92, .97, 1]; ZS = [0, .003, .005, .005, .002, .003, .0055, .006, .005, .001, .001, .005, .006, .003, .002, .005, .0055, .003, 0]; ct, st = math.cos(t), math.sin(t); P, N, U = [], [], []; XS = [0, .02, .06, .25, .5, .75, .94, .98, 1]; XZ = [-.008, -.002, 0, .0008, .0012, .0008, 0, -.002, -.008]
    for i, (a, q) in enumerate(zip(YS, ZS)):
        dq = (ZS[min(i + 1, 18)] - ZS[max(i - 1, 0)]) / ((YS[min(i + 1, 18)] - YS[max(i - 1, 0)]) * h); row, nr = [], []
        for b, qq in zip(XS, XZ): yy = a * h; o = q + qq; row.append((x + (b - .5) * w, y + yy * ct + o * st, z + .02 - yy * st + o * ct)); nr.append(((-.7 if b < .03 else .7 if b > .97 else (b - .5) * .3), st - dq * ct * .8, ct))
        P.append(row); N.append(nr); U.append([(u0 + (u1 - u0) * b, v1 + (v0 - v1) * a) for b in XS])
    K.obj('stall').grid(P, N, U, 1); e = u0 + .004, u0 + .012
    for s_, a_ in ((1, NZ), (-1, Z)): zb = z + .012 if s_ > 0 else z - .034; K.quad((x + s_ * w / 2, y, zb), a_, (0, 1, 0), .046, .085, (e[0], v1 - .006, e[1], v0 + .006), 1)
def case(CX0, CX1, pop='pop1'):
    global C0, C1
    K.band((CX0, .10, W - .02), X, Y, CX1 - CX0, .30, 'wood', .15); K.box(CX0, CX1, .40, .47, W - .10, W + .015, 'steel', 'ft', .4); K.box(CX0, CX0 + .035, .10, 2.32, .52, W, 'white', 'flr', .25, c=.008); K.box(CX1 - .035, CX1, .10, 2.32, .52, W, 'white', 'flr', .25, c=.008)
    C0, C1 = CX0 + .035, CX1 - .035; K.band((C0, .47, .56), X, Y, C1 - C0, 1.62, 'black', .13) # the dark back
    for x, a in ((C0 + .004, NZ), (C1 - .004, Z)): K.band((x, .47, W - .02 if a == NZ else .56), a, Y, W - .58, 1.62, 'black', .075)
    K.box(C0, C1, 2.06, 2.32, .56, W - .03, 'black', 'fu', .3); K.pic((C0 + .04, 2.10, W - .025), X, Y, C1 - C0 - .08, .185, 'pop1', .4, em=.75); lamp('stall', (C0 + .03, 2.055, W - .16), X, Z, C1 - C0 - .06, .035, 30)
    for j, (y, z0, dp, hang) in enumerate(DECK):
        t = math.asin(hang / dp); ys = lambda z: y + .0 + (z0 + dp - z) * math.tan(t); v = np.array([0, -math.sin(t), math.cos(t)]); a0 = np.array([C0, y + math.tan(t) * dp, z0]); K.obj('stall'); K.band(a0 + v * dp / math.cos(t) * .999, X, -v, C1 - C0, dp / math.cos(t), 'black' if j else 'steel', .16)
        if j: K.band((C0, y - .012, z0 + dp), X, Y, C1 - C0, .012, 'steel', .3); K.band((C0, y - .013, z0), X, Z, C1 - C0, dp, 'grey', .2); lamp('stall', (C0 + .03, y - .0165, z0 + dp - .05), X, Z, C1 - C0 - .06, .018, 26)
        n = round((C1 - C0) / .2287); step = (C1 - C0) / n; n2 = int((C1 - C0 - .04) / .137)
        if j < 3:
            rows = [(.60 + .10 + .165 * i) for i in range(4)] if j == 0 else [.60 + .10, .60 + .27]
            for c in range(n):
                k = BT[(c // 1 + j * 3 + (c > 3)) % len(BT)] if j else BT[[0, 0, 7, 7, 1, 3, 3, 6][c]]; hi = R.randint(2, 3) if j == 0 else R.randint(2, 4)
                for r, zc in enumerate(rows):
                    m = max(1, hi - (r if j == 0 else 0) - (1 if R.random() < .3 else 0)) if r < len(rows) - 1 or j else max(1, hi - 2)
                    if r == len(rows) - 1 and R.random() < .12 and j == 0: continue # one sold
                    bento(C0 + step * (c + .5) + R.uniform(-.004, .004), ys(zc) + .002, zc + R.uniform(-.004, .004), k, (c + r + j) % 3 != 1, R.uniform(-.05, .05), t, m, r == len(rows) - 1)
                ID = 'p_' + k; e = z0 + dp + .004; K.obj('stall')
                if j == 0 or c % 1 == 0: K.quad((C0 + step * (c + .5) - .066, y - (.052 if j else -.012), e + (.0 if j else -.02)), X, (0, 1, 0) if j else (0, .97, -.24), .132, .062, (K.at[ID][0], K.at[ID][3], K.at[ID][2], K.at[ID][1]), 1, .2)
        else: # rice balls and sandwiches
            for c in range(n2):
                x = C0 + .075 + c * .137; kind = c < round(n2 * 8 / 13)
                for r in range(2):
                    z = z0 + dp - .055 - r * .11; y1 = ys(z); K.obj('stall')
                    if kind: onigiri(x, y1, z, 'o%d' % OK_[c])
                    else: sandwich(x, y1, z, 'w%d' % ((c - 8) % 4))
            K.band((C0, y - .040, z0 + dp + .004), X, Y, C1 - C0, .038, 'white', .3); [K.pic((C0 + .075 + c * .137 - .033, y - .037, z0 + dp + .006), X, Y, .066, .0317, 'to%d' % OK_[c] if c < round(n2 * 8 / 13) else 'tw%d' % ((c - 8) % 4), 9) for c in range(n2)]
if SHOP == 'bento': case(-.56, 1.34)
# ---- the upright fridge: two glass doors, five shelves, round bottles ----
order = [[19, 20, 17, 18, 21, 17], [5, 6, 7, 11, 5, 6], [0, 1, 2, 3, 4, 0], [8, 9, 10, 7, 9, 8], [12, 13, 14, 12, 13, 14], [15, 16, 15, 16, 15, 16]]
def fridge(F0, F1, order, pop='pop2'):
    global G0, G1, GB, fm
    K.obj('stall'); K.box(F0, F1, .10, .24, .5, W - .03, 'black', 'ft', .4); [K.band((F0 + .1, .125 + .026 * i, W - .0285), X, Y, F1 - F0 - .2, .008, 'grey', 9) for i in range(4)]
    K.box(F0, F1, 2.06, 2.32, .5, W - .02, 'black', 'fu', .3); K.pic((F0 + .06, 2.10, W - .015), X, Y, F1 - F0 - .12, .185, pop, .3, em=.75); fm = (F0 + F1) / 2
    G0, G1, GB = F0 + .045, F1 - .045, .66; K.band((G0, .24, GB), X, Y, G1 - G0, 1.82, 'white', .13); K.band((G0 + .003, .24, W - .076), NZ, Y, W - .076 - GB, 1.82, 'white', .16); K.band((G1 - .003, .24, GB), Z, Y, W - .076 - GB, 1.82, 'white', .16); K.band((G0, .244, W - .05), X, NZ, G1 - G0, W - .05 - GB, 'white', .13); K.band((G0, 2.052, GB), X, Z, G1 - G0, W - .076 - GB, 'white', .2)
    for x0, x1, q in ((F0, G0, 'fr'), (fm - .035, fm + .035, 'flr'), (G1, F1, 'fl')): K.box(x0, x1, .24, 2.06, W - .075, W - .02, 'black', q, .3) # the outer sides lie against the posts: two faces in one place would flicker
    for y0, y1 in ((.24, .275), (2.02, 2.06)): K.box(F0, F1, y0, y1, W - .07, W - .0165, 'black', 'ftu', .4)
    for x in (fm - .075, fm + .062): K.box(x, x + .013, .95, 1.45, W - .018, W + .014, 'steel', 'flrtu', .3)
    for x, d in ((G0 + .012, 1), (fm - .048, -1), (fm + .036, 1), (G1 - .024, -1)): lamp('stall', (x, .30, W - .085), (.8 * d, 0, -.6) if 0 else X, Y, .012, 1.70, 0, em=1); LIGHTS.append((2, (x + .006, .30, W - .086), (NX if d < 0 else NX), Y, .014, 1.70, 24))
    SH = [.30, .60, .90, 1.20, 1.50, 1.79]
    for r, y in enumerate(SH):
        K.obj('stall'); K.band((G0, y, W - .095), X, NZ, G1 - G0, W - .10 - GB, 'white', .13); K.band((G0, y - .010, GB), X, Z, G1 - G0, W - .10 - GB, 'grey', .13)
        for i in range(2): K.band(((G0, fm + .035)[i], y - .034, W - .093), X, Y, fm - .035 - G0, .036, 'white', .3)
        for g, (a, b) in enumerate(((G0 + .03, fm - .052), (fm + .052, G1 - .03))):
            seq = order[r][g * 3:g * 3 + 3]; led = (G0 + .018, fm - .042) if g == 0 else (fm + .042, G1 - .018); rad = .0665 if r else .0675; rad = .0535 if r == 5 else rad; n = int((b - a) / rad); st = (b - a) / n
            for q in range(3): I_ = [i for i in range(n) if min(2, i * 3 // n) == q]; xm = a + st * (sum(I_) / len(I_) + .5); K.obj('stall').pic((xm - .033, y - .0325, W - .0915), X, Y, .066, .0317, 't%d' % seq[q], 9) # each kind has its own card right below it
            for i in range(n):
                k = seq[min(2, i * 3 // n)]; x = a + st * (i + .5) + R.uniform(-.0012, .0012)
                if R.random() > .035: K.bottle(k, x, y, W - .145 - R.choice((0, 0, 0, .012)), 6, 0, led, st)
                K.bottle(k, x + R.uniform(-.002, .002), y, W - .218, 4, 1, led, st); K.bottle(k, x + R.uniform(-.002, .002), y, W - .290, 3, 2, led, st)
    K.obj('glass'); [K.quad((a, .275, W - .024), X, Y, b - a, 1.745, (0, 0, 1, 1), 0, 9) for a, b in ((G0, fm - .035), (fm + .035, G1))]
if SHOP == 'bento': fridge(1.34, L - .09, order)
# ---- till: counter, screen, card reader, sweets; behind it a wall with the menu ----
def till(T0, T1, board='menu', bags=1):
    K.obj('stall'); slats(T0, T1, .10, .86, W - .03); K.box(T0 - .01, T1, .86, .90, W - .62, W + .02, 'pwood', 'fbtu', .25); K.box(T0, T1, .10, .86, W - .56, W - .54, 'white', 'b', .5); K.band((T0 - .01, .10, W - .03), NZ, Y, .55, .76, 'white', .4)
    K.band((T0 - .02, .0, .02), X, Y, T1 - T0 + .04, 2.32, 'white', .2); K.band((T0 - .004, .0, .56), NZ, Y, .56, 2.32, 'white', .25); K.band((T1, .10, .02), Z, Y, .499, 2.22, 'white', .3); K.pic((T0 + .10, 1.62, .045), X, Y, 1.22, .39, board, .3, em=.62); K.slab((T0 + .085, 1.605, .02), X, Y, Z, 1.25, .42, .024, 'steel', 'fb', .5)
    for y in (1.02, 1.32): K.box(T0 + .05, T1 - .05, y - .02, y, .02, .22, 'pwood', 'ftu', .3)
    for i in range(9): K.pic((T0 + .10 + i * .135, 1.02, .16), X, Y, .12, .10, 'g%d' % (i % 8), .2); K.quad((T0 + .10 + i * .135, 1.12, .16), X, NZ, .12, .08, (K.at['g%d' % (i % 8)][0] + .004, K.at['g%d' % (i % 8)][1] + .012, K.at['g%d' % (i % 8)][2] - .004, K.at['g%d' % (i % 8)][1] + .004), 1)
    for i in range(16): K.bottle((15, 16, 21, 12)[i // 4], T0 + .10 + i * .072, 1.32, .15, 5, 3)
    tx = T0 + .92; K.slab((tx - .16, .90, W - .30), X, Y, Z, .32, .035, .20, 'black', 'b', .3); K.slab((tx - .025, .93, W - .24), X, Y, Z, .05, .10, .04, 'black', 'b', .3); sc = (0, .94, -.34)
    K.slab((tx - .15, 1.00, W - .265), X, (0, .94, .34), (0, -.34, .94), .30, .20, .018, 'black', '', .3); K.pic((tx + .143, 1.012, W - .270), NX, (0, .94, .34), .286, .18, 'screen', .2, em=.7) # turned to who stands behind
    K.pic((tx - .13, 1.022, W - .242), X, (0, .94, .34), .26, .15, 'pay', .2, em=.35, part=(.1, .28, .9, .66)); K.slab((tx + .22, .90, W - .22), X, (0, .8, -.6), (0, .6, .8), .085, .15, .03, 'black', 'b', .3); K.pic((tx + .23, .945, W - .185), X, (0, .8, -.6), .065, .05, 'screen', .2, em=.6)
    for i in range(6): K.pic((T0 + .06 + i * .098, .905, W - .10 - .0 * i), X, (0, .92, -.39), .09, .118, 'n%d' % (7 if i < 3 else 3), .05)
    K.slab((T0 + .045, .90, W - .16), X, Y, Z, .61, .05, .13, 'steel', 'b', .3); K.pic((T0 + .16, .96, W - .20), X, (0, .97, -.24), .34, .078, 'pop0', .2); K.slab((T0 + .15, .905, W - .215), X, Y, Z, .36, .06, .01, 'white', 'b', .4)
if SHOP == 'bento': till(-1.96, -.56)
# ---- sweets and snacks ----
def bag(g, x, y, zz, h, k=0, w=.142):
    u0, v0, u1, v1 = K.at[g]; P, N, U = [], [], []; AX = (0, .04, .12, .3, .5, .7, .88, .96, 1)
    for b in range(13): # a filled bag: flat sealed ends, round between them, puckered beside the seals
        t = b / 12; g_ = max(0., math.sin(math.pi * min(1, max(0, (t - .05) / .9)))) ** .6; row, nr = [], []
        for a in AX: q = g_ * max(0., math.sin(math.pi * a)) ** .55; pk = .0022 * math.sin(a * 40 + k) * (1 - g_) * (t > .02) * (t < .98); row.append((x + (a - .5) * (w - .008 * g_), y + h * t, zz - .07 * t + .034 * q + pk)); nr.append(((a - .5) * 1.9 * g_ + pk * 60, (t - .5) * 1.5 * (.3 + g_ * .7) + .36, 1))
        P.append(row); N.append(nr); U.append([(u0 + (u1 - u0) * a, v1 + (v0 - v1) * t) for a in AX])
    K.grid(P, N, U, 1)
def shelves(A0, A1):
    K.obj('stall'); slats(A0, A1, .10, .42, W - .03); K.box(A0, A1, .42, .45, .55, W - .02, 'pwood', 'ft', .2); K.band((A0, .45, .60), X, Y, A1 - A0, 1.87, 'pwood', .15); K.band((A1, .45, .60), Z if 0 else NZ, Y, .001, .1, 'white'); K.box(A1, A1 + .025, .10, 2.32, .45, W - .02, 'pwood', 'flr', .25)
    for j, (y, d) in enumerate(((.45, .58), (.86, .50), (1.24, .44), (1.60, .38), (1.94, .34))):
        zf = .60 + d
        if j: K.box(A0, A1, y - .022, y, .60, zf, 'pwood', 'ftu', .16); lamp('stall', (A0 + .02, y - .0255, zf - .045), X, Z, A1 - A0 - .04, .014, 15)
        if j in (0, 1, 2): # boxes: some lie in piles, some stand behind them and show their face
            w = .222; n = 4; st = (A1 - A0) / n
            for c in range(n):
                g = 'g%d' % ((c + j * 4 - (j == 2) * 3) % 8); x = A0 + st * (c + .5); u = K.at[g]; side = (u[0] + .004, u[1] + .010, u[2] - .004, u[1] + .002)
                K.pic((x - w / 2, y + .09, .66), X, (0, .96, -.28), w, .155, g, .16); m = R.randint(1, 3) if j else R.randint(3, 5); zf2 = zf - .03; dd = .155
                for q in range(m): a = R.uniform(-.0018, .0018); K.quad((x - w / 2 + a, y + q * .043, zf2), X, Y, w, .0415, side, 1, .12); K.quad((x + w / 2 + a, y + q * .043, zf2), NZ, Y, dd, .0415, side, 1, .16); K.quad((x - w / 2 + a, y + q * .043, zf2 - dd), Z, Y, dd, .0415, side, 1, .16)
                K.pic((x - w / 2 + a, y + m * .043 - .0015, zf2), X, NZ, w, dd, g, .08)
                K.pic((x - .058, y - (.05 if j else -.0), zf + .004), X, (0, 1, 0), .116, .056, 'pg%s' % g[1:], .2) if j else None
        else: # bags leaning on each other
            n = 6; st = (A1 - A0) / n
            for c in range(n):
                g = 'n%d' % ((c // 1 + j * 3) % 8); x = A0 + st * (c + .5)
                for r in range(2): bag(g, x, y, zf - .06 - r * .09, .195 if j == 3 else .19, r * 2 + c)
            K.band((A0, y - .034, zf + .003), X, Y, A1 - A0, .034, 'white', .3); [K.pic((A0 + st * (c + .5) - .033, y - .0325, zf + .005), X, Y, .066, .0317, 'tn%d' % ((c + j * 3) % 8), 9) for c in range(n)]
if SHOP == 'bento': shelves(-L + .09, -1.98)
if SHOP != 'bento': exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), SHOP + '.py'), encoding='utf8').read())
# ---- lights in the ceiling, down on the counter and out over the front ----
for x in (-2.45, -1.6, -.9, .0, .8, 1.7, 2.5): lamp('stall', (x - .05, 2.316, W - .16), X, Z, .10, .10, 95) if not ONCE else None
lamp('stall', (TK0 + .1 if SHOP == 'kiosk' else -1.86, 2.316, .30), X, Z, 1.2, .10, 26) if not ONCE else None
# ---- the name in standing letters, lit from behind ----
def letters(o, text, size, x, y, z, deep, bold=.0035, turn=1, col=None): # turn -1: on the other long side
    c = bpy.data.curves.new('t', 'FONT'); c.body = text; c.font = bpy.data.fonts.load(os.path.join(bpy.utils.resource_path('LOCAL'), 'datafiles/fonts/Noto Sans CJK Regular.woff2')); c.size = size; c.extrude = deep / 2; c.offset = bold; c.resolution_u = 2; c.space_character = 1.12; c.align_x = 'CENTER'; q = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(q); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.calc_loop_triangles(); ob = K.obj(o).o; mid = lambda n: ((K.at[n][0] + K.at[n][2]) / 2, (K.at[n][1] + K.at[n][3]) / 2)
    for t in me.loop_triangles:
        n = t.normal; b = len(ob['p']); front = n.z > .5
        if n.z < -.5: continue
        for i in t.vertices: v = me.vertices[i].co; ob['p'].append(((v.x + x) * turn, v.y + y, (v.z + z + deep / 2) * turn)); ob['n'].append((n.x * turn, n.y, n.z * turn)); ob['u'].append(mid(col or dict(kiosk='blue', kishi='navy', wait='navy').get(SHOP, 'red') if front else 'ivory')); ob['e'].append(.8 if front else .25); ob['s'].append(K.PS if front and SHOP != 'bento' else 1)
        ob['i'].append((b, b + 1, b + 2)); ob['f'].append((b, b + 1, b + 2))
    bpy.data.objects.remove(q)
bpy.ops.wm.read_factory_settings(use_empty=True); 
if SHOP == 'bento': letters('stall', '駅弁', .74, -2.12, 2.515, FZ + .012, .045, .009); letters('stall', 'はこべ亭', .86, -.30, 2.485, FZ + .012, .045, .012); letters('stall', 'EKIBEN  HAKOBETEI', .17, 2.02, 2.62, FZ + .004, .016, .003)
if SHOP == 'kiosk': letters('stall', '売店', .74, -2.12, 2.515, FZ + .012, .045, .009); letters('stall', 'えきまど', .86, -.10, 2.485, FZ + .012, .045, .012); letters('stall', 'STATION STORE  EKIMADO', .15, 2.02, 2.62, FZ + .004, .016, .003)

if SHOP == 'kishi': [(letters('stall', 'きしめん', .60, -1.25, 2.56, FZ + .012, .045, .010, t), letters('stall', 'ひらひら', .60, 1.35, 2.56, FZ + .012, .045, .010, t), letters('stall', 'KISHIMEN', .13, 2.76, 2.60, FZ + .004, .016, .003, t)) for t in (1, -1)]
if SHOP == 'wait': # dark letters that don't shine, on both long sides and over the door
    n0 = len(K.O['stall']['p']); [(letters('stall', '待合室', .36, -.70, 2.43, FZ + .004, .014, .007, t), letters('stall', 'WAITING ROOM', .17, .88, 2.47, FZ + .004, .010, .002, t)) for t in (1, -1)]; b0 = len(K.O['stall']['p']); letters('stall', '待合室', .36, 0, 2.43, 0, .014, .007); b1 = len(K.O['stall']['p']); letters('stall', '自動ドア', .062, -.31, 2.188, -.0855, .002, .0012, col='ivory'); o_ = K.O['stall']
    for i in range(b0, len(o_['p'])): x, y, z = o_['p'][i]; o_['p'][i] = (L + .104 + z, y, -x); x, y, z = o_['n'][i]; o_['n'][i] = (z, y, -x)
    o_['e'][n0:] = [0] * (len(o_['e']) - n0)
    if OFF: # waitc: the same house 7 m to the right, for the piece of platform whose left half is a stairwell
        for o_ in K.O.values(): o_['p'] = [(q[0] + OFF, q[1], q[2]) for q in o_['p']]
        LIGHTS[:] = [(k, (a[0] + OFF, a[1], a[2]), *q) for k, a, *q in LIGHTS]

# ================= one bay of the platform's roof, 12.5 m, as on the photos =================
B, HW = 6.25, 5.475; E = HW + .3; YE, YR, CZ = 4.45, 5.3, 2.45; roof = lambda z: YR + (YE - YR) * abs(z) / E; K.obj('bay'); sl = math.atan2(YR - YE, E); cs, sn = math.cos(sl), math.sin(sl); ln = E / cs
for s in (1, -1):
    v = np.array([0, sn, -s * cs]); a = np.array([-B, YE, s * E]); up = np.array([0, cs, s * sn])
    K.band(a, X, -v if 0 else v, 2 * B, ln, 'sheet', .9) if s < 0 else K.band(a + np.array([2 * B, 0, 0]), NX, v, 2 * B, ln, 'sheet', .9) # seen from below
    K.band(a + up * .10, X, v, 2 * B, ln, 'grey', 3) if s > 0 else K.band(a + up * .10 + np.array([2 * B, 0, 0]), NX, v, 2 * B, ln, 'grey', 3)
    K.slab((-B, YE - .17, s * E - (.02 if s > 0 else .05)), X, Y, Z, 2 * B, .36, .07, 'paint', 'lr', 1.2); K.slab((-B, YE - .13, s * (E - .11) - .08), X, Y, Z, 2 * B, .13, .16, 'paint', 'lrt', 1.2) # edge board, gutter
    for zz in (.55, 1.55, 3.4, 4.35, 5.2): K.slab((-B, roof(zz) - .10, s * zz - .03), X, Y, Z, 2 * B, .10, .06, 'paint', 'lrt', .8) # purlins
    K.slab((-B, roof(CZ) - .46, s * CZ - .11), X, Y, Z, 2 * B, .34, .22, 'paint', 'lrt', .6) # long beam on the columns
    for i, (x, h0, h1, w) in enumerate(((0, .44, .20, .18), (-B, .16, .14, .09), (-3.125, .13, .13, .08), (3.125, .13, .13, .08))): # beams across
        for za, zc, ha, hc in ((.0, CZ, h1, h0), (CZ, E - .22, h0, h1)):
            p = lambda zz, dy: np.array([0, roof(zz) - .10 - dy, s * zz]); q = [p(za, ha), p(zc, hc), p(zc, 0), p(za, 0)]
            for sx in (1, -1): x_ = np.array([x + sx * w / 2, 0, 0]); P = [[q[0] + x_, q[1] + x_], [q[3] + x_, q[2] + x_]] if sx * s < 0 else [[q[1] + x_, q[0] + x_], [q[2] + x_, q[3] + x_]]; v0, v1, m = K.trim['paint']; ll = zc - za; U = [[(.1, v1), (.1 + ll / 2.4, v1)], [(.1, v0), (.1 + ll / 2.4, v0)]]; K.grid(P, [[(sx, 0, 0)] * 2] * 2, U, 0)
            u = q[1] - q[0]; l_ = np.linalg.norm(u); u /= l_; K.band(q[0] + np.array([x + w / 2 * (1 if s > 0 else -1), 0, 0]), u, (-1 if s > 0 else 1, 0, 0), l_, w, 'paint', .6)
    # diagonal ties in the slope, as thin bars
    for x in (-B, -3.125, 0, 3.125):
        for f in (1, -1): p0 = np.array([x if f > 0 else x + 3.125, roof(.6) - .15, s * .6]); p1 = np.array([x + 3.125 if f > 0 else x, roof(2.3) - .15, s * 2.3]); d = p1 - p0; l_ = np.linalg.norm(d); d /= l_; side = np.cross(d, (0, 1, 0)); side /= np.linalg.norm(side); K.slab(p0 - side * .012, d, np.cross(side, d), side, l_, .024, .024, 'paint', 'lrt', 2)
    # the tray of punched sheet with the cables, hung from the roof
    K.slab((-B, 4.36, s * .98 - .15), X, Y, Z, 2 * B, .07, .30, 'tray', 'lrtfb', .8); K.slab((-B, 4.36, s * .98 - .152), X, Y, Z, 2 * B, .09, .304, 'paint', 'lrtu', .8); [K.slab((x, 4.44, s * .98 + q), X, Y, Z, .012, roof(.98) - 4.5, .012, 'grey', 'tu', 9) for x in (-5.2, -2.1, 1.0, 4.1) for q in (-.14, .13)]
    # columns
    K.box(-.16, .16, .16, 2.02, s * CZ - .16, s * CZ + .16, 'steel', 'flrb', .3, c=.012); K.box(-.166, .166, 2.02, 2.36, s * CZ - .166, s * CZ + .166, 'hazard', 'flrb', .4); K.box(-.16, .16, 2.36, roof(CZ) - .46, s * CZ - .16, s * CZ + .16, 'steel', 'flrb', .4); K.box(-.20, .20, 0, .16, s * CZ - .20, s * CZ + .20, 'steel', 'flrbt', .12, c=.01); K.box(-.22, .22, 4.02, 4.10, s * CZ - .22, s * CZ + .22, 'steel', 'flrbtu', .4) # clad in bright steel, as at Nagoya
    K.box(.16, .20, .3, 4.0, s * CZ - .10, s * CZ - .06, 'grey', 'frb', .8); K.box(-.20, -.16, .3, 3.2, s * CZ + .05, s * CZ + .08, 'grey', 'flb', .8)
    for q in (1, -1): p0 = np.array([q * .16, 3.42, s * CZ]); p1 = np.array([q * .95, roof(CZ) - .46, s * CZ]); d = p1 - p0; l_ = np.linalg.norm(d); d /= l_; K.slab(p0 - np.array([0, 0, .05]), d, (-d[1] * q, d[0] * q, 0) if 0 else (-d[1], d[0], 0) if q > 0 else (d[1], -d[0], 0), (0, 0, 1) if q > 0 else (0, 0, 1), l_, .14, .10, 'paint', 'lr', .4)
    for zz in (1.55, 3.95): # tubes: a white tray and the tube under it
        for x in (-5, -2.5, 0, 2.5, 5): y = roof(zz) - .23; K.slab((x - .66, y, s * zz - .065), X, Y, Z, 1.32, .05, .13, 'white', 'tu', .7); K.obj('bay').band((x - .64, y - .002, s * zz - .055), X, Z, 1.28, .11, 'white', 1.4, em=1); LIGHTS.append((1, (x - .62, y - .006, s * zz - .03), X, Z, 1.24, .06, 26))
K.box(-.06, .06, 1.20, 1.52, CZ + .16, CZ + .25, 'hazard', 'flrtu', .3); 

# ================= the floor of the piece round the stall: two bays =================
ZX = 12.5; K.obj('edge')
for s in (1, -1):
    a = (-ZX, .006, s * HW) if s > 0 else (ZX, .006, s * HW); u = X if s > 0 else NX; d = (0, 0, -s)
    K.band(a, u, d, 2 * ZX, .14, 'stone', .5); K.band(np.array(a) + np.array(d) * .14, u, d, 2 * ZX, .36, 'conc', .5); K.band(np.array(a) + np.array(d) * .72, u, d, 2 * ZX, .30, 'tact', .5, off=0); K.band(np.array(a) + np.array(d) * 1.05, u, d, 2 * ZX, .06, 'tact', .5, off=0) if 0 else None


# ================= light =================
bpy.ops.wm.read_factory_settings(use_empty=True); SC = bpy.context.scene; SC.render.engine = 'CYCLES'; SC.cycles.device = 'CPU'; SC.cycles.max_bounces = 7; SC.cycles.diffuse_bounces = 6; SC.cycles.use_denoising = False; SC.cycles.sample_clamp_indirect = 6; SC.cycles.blur_glossy = 1; B3 = lambda p: (p[0], -p[2], p[1])
IMG = {}
def image(n): i = bpy.data.images.load(os.path.join(DIR, n)); i.alpha_mode = 'CHANNEL_PACKED'; return i
def surf(name, img=None, col=(.5, .5, .5), uvn='uv', rep=True):
    m = bpy.data.materials.new(name); m.use_nodes = True; T = m.node_tree; T.nodes.clear(); o = T.nodes.new('ShaderNodeOutputMaterial'); b = T.nodes.new('ShaderNodeBsdfDiffuse'); b.inputs[0].default_value = (*col, 1); T.links.new(b.outputs[0], o.inputs[0])
    if img: t = T.nodes.new('ShaderNodeTexImage'); t.image = img; T.links.new(t.outputs[0], b.inputs[0])
    return m
MATS = [surf('trim', image('trim.webp')), surf('goods', image('goods_look.png')), surf('paper', image('paper_look.png'))] + [surf('ph_' + n, image('ph_%s.png' % n)) for n in K.phn] + [surf('press', image('press_look.png'))]
def mesh(name, A, mats, attr=True):
    me = bpy.data.meshes.new(name); me.from_pydata([B3(p) for p in A['p']], [], [tuple(int(v) for v in t) for t in A['i']]); [me.materials.append(m) for m in mats]
    st = A['s'][A['i'][:, 0]]; me.polygons.foreach_set('material_index', st if len(mats) > 1 else np.zeros(len(st), int)); me.polygons.foreach_set('use_smooth', np.ones(len(st), bool)); q = me.uv_layers.new(name='uv'); u = A['u'][A['i'].ravel()]; q.data.foreach_set('uv', np.stack([u[:, 0], 1 - u[:, 1]], 1).ravel()); me.normals_split_custom_set_from_vertices([B3(n / np.linalg.norm(n)) for n in A['n']]); me.color_attributes.new('light', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color_index = 0; me.color_attributes.render_color_index = 0
    o = bpy.data.objects.new(name, me); SC.collection.objects.link(o); return o
def copy(o, x=0, rot=False): q = bpy.data.objects.new(o.name + 'c', o.data); q.location = (x, 0, 0); q.rotation_euler = (0, 0, math.pi if rot else 0); SC.collection.objects.link(q); return q
AR = {n: K.arrays(n) for n in K.O}; OB = {}
if os.environ.get('CHECK'): exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'check.py'), encoding='utf8').read())
for n in ('stall', 'prox', 'bay', 'edge'): OB[n] = mesh(n, AR[n], MATS)
[copy(OB[n], 0, True) for n in ('stall', 'prox') if not ONCE]; OB['bay'].location.x = 6.25; BAYC = [copy(OB['bay'], x) for x in (-31.25, -18.75, -6.25, 18.75, 31.25)]
def plane(n, x0, x1, z0, z1, y, m, nx=1, nz=1, flip=False):
    X_ = np.linspace(x0, x1, nx + 1); Z_ = np.linspace(z0, z1, nz + 1); V = [B3((x, y, z)) for z in Z_ for x in X_]; F = [(j * (nx + 1) + i, (j + 1) * (nx + 1) + i, (j + 1) * (nx + 1) + i + 1, j * (nx + 1) + i + 1) for j in range(nz) for i in range(nx)]; me = bpy.data.meshes.new(n); me.from_pydata(V, [], [f[::-1] for f in F] if flip else F); me.materials.append(m); q = me.uv_layers.new(name='uv'); [setattr(q.data[l.index], 'uv', ((V[l.vertex_index][0] - x0) / (x1 - x0), (-V[l.vertex_index][1] - z0) / (z1 - z0))) for l in me.loops]; o = bpy.data.objects.new(n, me); SC.collection.objects.link(o); return o
CREAM = surf('cream', None, (.56, .49, .37)); GRV = surf('gravel', None, (.16, .15, .13)); WAL = surf('wall', None, (.32, .32, .33)); RF = surf('roofs', None, (.16, .155, .14)); STL = surf('car', None, (.75, .77, .8))
FL = plane('floor', -ZX, ZX, -HW, HW, 0, CREAM); [plane('fl2', a, b, -HW, HW, 0, CREAM) for a, b in ((-60, -ZX), (ZX, 60))]
for s in (1, -1): plane('deck', -60, 60, *sorted((s * HW, s * (HW + 1.75))), -.002, WAL); plane('gr', -60, 60, *sorted((s * (HW + 1.75), s * 45)), -1.15, GRV); plane('nb', -60, 60, *sorted((s * 13.2, s * 24.8)), 0, CREAM); plane('nr', -60, 60, *sorted((s * 13.2, s * 24.8)), 4.55, RF, flip=True); plane('nr2', -60, 60, *sorted((s * 13.2, s * 24.8)), 4.7, RF)
for z in (-44, 44): me = bpy.data.meshes.new('w'); me.from_pydata([B3(p) for p in ((-60, -1, z), (60, -1, z), (60, 12, z), (-60, 12, z))], [], [(0, 1, 2, 3)]); me.materials.append(WAL); SC.collection.objects.link(bpy.data.objects.new('w', me))
w = bpy.data.worlds.new('w'); SC.world = w; w.use_nodes = True; BG = w.node_tree.nodes['Background']; BG.inputs[0].default_value = (1, 1, 1, 1)
LO = {1: [], 2: []}
def lampo(k, a, ux, uy, wd, hg, pw, dx=0, rot=False):
    a, ux, uy = (np.asarray(v, float) for v in (a, ux, uy)); c = a + ux * wd / 2 + uy * hg / 2; n = np.cross(ux, uy)
    if rot: c, ux, uy, n = (np.array([-v[0], v[1], -v[2]]) for v in (c, ux, uy, n))
    l = bpy.data.lights.new('l', 'AREA'); l.shape = 'RECTANGLE'; l.size = wd; l.size_y = hg; l.energy = pw * wd * hg * math.pi; o = bpy.data.objects.new('l', l); from mathutils import Matrix; bx, by, bz = (Vector(B3(v)).normalized() for v in (ux, uy, -n)); 
    # an area light shines along its own -z
    bz = -Vector(B3(n)).normalized(); by = Vector(B3(uy)).normalized(); bx = by.cross(bz); M = Matrix((bx, by, bz)).transposed().to_4x4(); c2 = c + n * .002; M.translation = Vector(B3(c2)) + Vector((dx, 0, 0)); o.matrix_world = M; SC.collection.objects.link(o); o.visible_camera = False; LO[k].append(o)
for k, a, ux, uy, wd, hg, pw in LIGHTS:
    if pw <= 0: continue
    if k == 2: lampo(2, a, ux, uy, wd, hg, pw); None if ONCE else lampo(2, a, ux, uy, wd, hg, pw, rot=True)
    else: [lampo(1, a, ux, uy, wd, hg, pw, dx) for dx in (-31.25, -18.75, -6.25, 6.25, 18.75, 31.25)]
def only(k): BG.inputs[1].default_value = 1. if k == 0 else 0; [setattr(o, 'hide_render', kk != k) for kk, L_ in LO.items() for o in L_]
def select(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
print('tris', {n: len(a['i']) for n, a in AR.items()}, 'verts', {n: len(a['p']) for n, a in AR.items()}, 'lights', len(LO[1]), len(LO[2]), flush=True)
if os.environ.get('LOOK'): # a plain look at it, lit by everything
    [setattr(o, 'hide_render', False) for L_ in LO.values() for o in L_]; BG.inputs[1].default_value = 1.2; SC.cycles.samples = int(os.environ.get('SMP', 40)); SC.cycles.use_denoising = True; SC.cycles.max_bounces = 3; SC.view_settings.view_transform = 'AgX'; SC.render.resolution_x, SC.render.resolution_y = 900, 640
    for i, (p, t, fv) in enumerate([[tuple(map(float, q.split(','))) for q in v.split('|')] for v in os.environ['LOOK'].split(';')]): c = bpy.data.cameras.new('c'); c.angle = math.radians(fv[0]); o = bpy.data.objects.new('c', c); o.location = B3(p); o.rotation_euler = (Vector(B3(t)) - Vector(B3(p))).to_track_quat('-Z', 'Y').to_euler(); SC.collection.objects.link(o); SC.camera = o; SC.render.filepath = '/tmp/look%d.png' % i; bpy.ops.render.render(write_still=True)
    sys.exit()
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'write.py' if os.environ.get('ONLYWRITE') else 'bake.py'), encoding='utf8').read())
