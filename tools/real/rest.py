# The fronts of the three restaurants outside the gates, with the light on them, worked out like the shops of rooms.py:
#   python rest.py DIR          DIR as for stall.py, and rest.npz, rest.json (restshape.py); writes rest.bin / rest.json(meta: restm.json) and restE.webp.  FAST=1, ONLYWRITE=1, LOOK=... as there
# x from -2.45 to 2.45, the wall of the hall behind at z = 0, front toward +z, at most .90 deep.
import os, sys
os.environ['SHOP'] = 'rest'; HERE = os.path.dirname(os.path.abspath(__file__)); RM = open(os.path.join(HERE, 'rooms.py'), encoding='utf8').read()
a_, b_ = RM.index("G_ = json.load"), RM.index('PIECES = dict('); src = open(os.path.join(HERE, 'stall.py'), encoding='utf8').read(); exec(src[:src.index("if SHOP != 'bento': exec")])
exec(RM[a_:b_].replace('gift.json', 'rest.json')); Z_ = np.load(os.path.join(DIR, 'rest.npz')); GS = K.PS + 1; K.at['u0'] = K.at['v2']; K.gi.add('u0')
OUTC = dict(hitsu='v5', unadon='v4', taiwan='v2', shoyu='v2', gyoza='v2', chahan='v2', miso='v2', ebi='v2', misodon='v3'); DEEP = ('hitsu', 'unadon', 'taiwan', 'shoyu', 'misodon'); NAMES = ['unaju', 'hitsu', 'unadon', 'shirayaki', 'taiwan', 'shoyu', 'gyoza', 'chahan', 'miso', 'ebi', 'misodon']
def addmesh(P, N, U, T, far): o = K.O.setdefault('stall', None); b = len(o['p']); o['p'] += [tuple(v) for v in P]; o['n'] += [tuple(v) for v in N]; o['u'] += [tuple(v) for v in U]; o['e'] += [0] * len(P); o['s'] += [GS] * len(P); o['i'] += [tuple(b + v for v in t) for t in T]; o['f'] += [tuple(b + v for v in t) for t in far]
def dish(k, x, y, z, s=1.3, t=.42): # one dish, leaning toward the glass; what is under its rim is turned
    n = NAMES[k]; V, N, U, T = (Z_[n + q].astype(float) for q in 'vnui'); T = T.astype(int); a = K.at['R%d' % k]; U = np.stack([a[0] + (a[2] - a[0]) * U[:, 0], a[1] + (a[3] - a[1]) * U[:, 1]], 1); c, d = math.cos(t), math.sin(t); r0 = .0735; low = -.052 if n in DEEP else -.004; low = -.030 if n in ('unaju',) else low
    base = -low * s * c + (r0 * .55 if n in OUTC else .070) * s * d # how high the middle of the plate stands, its front edge on the shelf
    turn_ = lambda A: np.stack([x + A[:, 0] * s, y + base + A[:, 1] * s * c - A[:, 2] * s * d * 1., z + A[:, 1] * s * d + A[:, 2] * s * c], 1); rot = lambda A: np.stack([A[:, 0], A[:, 1] * c - A[:, 2] * d, A[:, 1] * d + A[:, 2] * c], 1)
    if n in OUTC: ring = [np.argmin((V[:, 0] - .071 * math.sin(q)) ** 2 + (V[:, 2] - .071 * math.cos(q)) ** 2) for q in np.arange(8) * math.pi / 4]; m0 = int(np.argmin(V[:, 0] ** 2 + V[:, 2] ** 2)); far = [(m0, ring[i], ring[(i + 1) % 8]) for i in range(8)]
    else: cr = [int(np.argmin((V[:, 0] - a * .10) ** 2 + (V[:, 2] - b * .071) ** 2)) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))]; far = [(cr[0], cr[1], cr[2]), (cr[0], cr[2], cr[3])]
    addmesh(turn_(V), rot(N), U, T, far); m = mid(OUTC.get(n, 'v4')); st = SET(OUTC.get(n, 'v4'))
    def lathe(P):
        q = np.arange(19) * 2 * math.pi / 18; G = [turn_(np.stack([np.sin(q) * r, np.full(19, h), np.cos(q) * r], 1)) for r, h in P]; D = [(b[1] - a[1], a[0] - b[0]) for a, b in zip(P, P[1:])]; D = D + D[-1:]; K.grid(G, [rot(np.stack([np.sin(q) * a, np.full(19, b), np.cos(q) * a], 1) / math.hypot(a, b)) for a, b in D], [[m] * 19] * len(P), st)
    if n == 'hitsu': lathe([(.0660, low), (.0700, low + .003), (.0722, .010), (.0732, .0225), (.0725, .0237)])
    elif n in OUTC: lathe([(.034, low), (.038, low + .006), (.058, low * .45), (.0725, .006), (.0738, .013)] if n in DEEP else [(.044, low), (.060, .003), (.0738, .011)]); 
    else: # a lacquered box or a long plate
        w, h = .105 if n == 'unaju' else .098, .075 if n == 'unaju' else .046; tp = .010 if n == 'unaju' else .003
        for a, ux, l in (((-w, low, h), X, 2 * w), ((w, low, h), NZ, 2 * h), ((w, low, -h), NX, 2 * w), ((-w, low, -h), Z, 2 * h)): A = np.array(a, float); u = np.array(ux, float); q = np.array([A, A + u * l, A + np.array((0, tp - low, 0)), A + u * l + np.array((0, tp - low, 0))]); nn = np.cross(u, (0, 1, 0)); g = turn_(q); K.grid([[g[0], g[1]], [g[2], g[3]]], [[rot(nn[None])[0]] * 2] * 2, [[m] * 2] * 2, st)
def case(x0, x1, L, body, back, y0=.60): # the show case: three steps of dishes, each with its card, behind glass
    F = .86; K.obj('stall'); K.box(x0, x1, 0, .08, .30, F - .03, 'black', 'flr', .4); K.box(x0, x1, .08, y0, .30, F, body, 'flr', .22, c=.006); K.box(x0 - .012, x1 + .012, y0, y0 + .035, .30, F + .012, 'black', 'flrt', .22)
    for x in (x0, x1 - .035): K.box(x, x + .035, y0 + .035, 1.93, F - .045, F, 'black', 'flrb', .3); K.box(x, x + .035, y0 + .035, 1.93, .30, .335, 'black', 'flr', .3)
    K.box(x0 - .012, x1 + .012, 1.93, 2.02, .30, F + .012, 'black', 'flrt', .22); K.band((x0, 1.93, .30), X, Z, x1 - x0, F - .30, 'white', .2); K.band((x0 + .01, y0 + .035, .306), X, Y, x1 - x0 - .02, 1.895 - y0, back, .16)
    lamp('stall', (x0 + .06, 1.924, F - .17), X, Z, x1 - x0 - .12, .035, 40); lamp('stall', (x0 + .06, 1.924, .50), X, Z, x1 - x0 - .12, .02, 16)
    n = len(L[0]); st = (x1 - x0 - .10) / n
    for j, row in enumerate(L):
        y = y0 + .035 + .012 + .40 * j; zf = F - .055 - .085 * j; zb = .306
        if j: K.box(x0 + .012, x1 - .012, y - .014, y, zb, zf, 'steel' if body != 'pwood' else 'pwood', 'ftu', .12); lamp('stall', (x0 + .05, y - .0175, zf - .05), X, Z, x1 - x0 - .10, .012, 13)
        else: K.box(x0 + .012, x1 - .012, y - .012, y, zb, F - .03, 'white', 'ft', .12)
        for c, k in enumerate(row):
            x = x0 + .05 + st * (c + .5); dish(k, x, y, zf - .20 - .02 * (c % 2), 1.75 if k in (4, 5) else 1.33 if k in (0, 3) else 1.62, .42 + .13 * j); board(x, y + .001, zf - .035, 'I%d' % k, .112, .0632)
    K.obj('glass'); K.quad((x0 + .035, y0 + .035, F - .02), X, Y, x1 - x0 - .07, 1.895 - y0, (0, 0, 1, 1), 0, 9); K.quad((x1 - .015, y0 + .035, F - .045), NZ, Y, F - .38, 1.895 - y0, (0, 0, 1, 1), 0, 9); K.quad((x0 + .015, y0 + .035, .335), Z, Y, F - .38, 1.895 - y0, (0, 0, 1, 1), 0, 9); K.obj('stall')
def slats(x0, x1, y0, y1, z, name, st=.055, w=.030, d=.028): n = max(1, round((x1 - x0) / st)); [K.slab((x0 + (x1 - x0) * (i + .5) / n - w / 2, y0, z), X, Y, Z, w, y1 - y0, d, name, 'btu', .3) for i in range(n)]
def door(x0, x1, wood, z=.30, bars=9, H=2.02): # two leaves that slide: a grid of wood before frosted glass, the lamps of the room behind it
    K.obj('stall'); K.box(x0 - .07, x0, 0, H + .07, z - .02, z + .07, wood, 'flr', .3); K.box(x1, x1 + .07, 0, H + .07, z - .02, z + .07, wood, 'flr', .3); K.box(x0, x1, H, H + .07, z - .02, z + .07, wood, 'fu', .3); K.box(x0, x1, 0, .022, z - .02, z + .07, 'steel', 'ft', .3); xm = (x0 + x1) / 2
    for a, b, q in ((x0, xm + .03, z + .012), (xm - .03, x1, z - .018)):
        plain((a + .05, .34, q - .004), X, Y, b - a - .10, H - .40, 'v0', .58, .22); K.box(a, a + .055, .012, H, q - .014, q + .014, wood, 'flr', .3); K.box(b - .055, b, .012, H, q - .014, q + .014, wood, 'flr', .3); K.box(a + .055, b - .055, H - .07, H, q - .014, q + .014, wood, 'fu', .3); K.box(a + .055, b - .055, .012, .34, q - .012, q + .010, wood, 'ft', .3)
        n = bars; w = b - a - .11; [K.box(a + .055 + w * i / n - .007, a + .055 + w * i / n + .007, .34, H - .07, q, q + .012, wood, 'flr', .3) for i in range(1, n)]; [K.box(a + .055, b - .055, y - .006, y + .006, q, q + .009, wood, 'ftu', .3) for y in (.90, 1.02, 1.62)]
    [K.box(x - .012, x + .012, .98, 1.14, z + .0265, z + .0275, 'black', 'f', 9) for x in (x0 + .028, )]; lamp('stall', (x0 + .1, .45, z + .06), X, Y, x1 - x0 - .2, 1.35, 9, shown=False)
def noren(k, x0, x1, y1, h, z): # cotton on a rod: four strips, each hanging in soft folds
    K.obj('stall'); turn_rod(x0 - .06, x1 + .06, y1 + .012, z, .011); w = x1 - x0; n = 4; a = K.at['D%d' % k]
    for i in range(n):
        s0, s1 = i / n + .004, (i + 1) / n - .004; C = 9; RW = 6; P, N, U = [], [], []
        for r in range(RW + 1):
            t = r / RW; row, nr, ur = [], [], []
            for c in range(C + 1): u = s0 + (s1 - s0) * c / C; f = 2 * math.pi * (c / C * 1.5 + i * .37); am = .004 + .020 * t; row.append((x0 + w * u, y1 - h * t, z + am * math.sin(f) + .012 * t * math.sin(i * 2.1 + 1))); nx = -am * math.cos(f) * 2 * math.pi * 1.5 / ((s1 - s0) * w); l = math.hypot(nx, 1); nr.append((nx / l, 0, 1 / l)); ur.append((a[0] + (a[2] - a[0]) * u, a[1] + (a[3] - a[1]) * t))
            P.append(row); N.append(nr); U.append(ur)
        P, N, U = P[::-1], N[::-1], U[::-1]; K.grid(P, N, U, GS); K.grid([[(p[0], p[1], p[2] - .002) for p in r[::-1]] for r in P], [[(-q[0], 0, -q[2]) for q in r[::-1]] for r in N], [r[::-1] for r in U], GS)
def turn_rod(x0, x1, y, z, r, sw='v1'): q = np.arange(9) * math.pi / 4; m = mid(sw); K.grid([[(x, y + r * math.cos(t), z + r * math.sin(t)) for t in q] for x in (x0, x1)][::-1], [[(0, math.cos(t), math.sin(t)) for t in q]] * 2, [[m] * 9] * 2, SET(sw))
def sign(k, x0, x1, y0, h, z, frame): K.box(x0 - .03, x1 + .03, y0 - .03, y0 + h + .03, z - .10, z, frame, 'flrtu', .3); K.pic((x0, y0, z + .003), X, Y, x1 - x0, h, 'G%d' % k, .3, em=.42)
def lantern(x, y1, z, r=.125, h=.34): # red paper on ribs, lit from inside
    S = 14; a = K.at['O0']; q = np.arange(21) * 2 * math.pi / 20; P, N, U = [], [], []
    for i in range(S + 1): t = i / S; b = math.sin(math.pi * (.12 + .76 * t)); rr = r * (.55 + .45 * b) * (1 + .018 * (i % 2)); P.append([(x + rr * math.sin(v), y1 - h * (1 - t), z + rr * math.cos(v)) for v in q]); ny = (t - .5) * 1.1; l = math.hypot(1, ny); N.append([(math.sin(v) / l, ny / l, math.cos(v) / l) for v in q]); U.append([(a[0] + (a[2] - a[0]) * (((v / (2 * math.pi)) + .25) % 1.0001), a[3] + (a[1] - a[3]) * t) for v in q])
    for g in range(20): K.grid([[p[g], p[g + 1]] for p in P], [[n[g], n[g + 1]] for n in N], [[(u[g][0], u[g][1]), (u[g + 1][0] if u[g + 1][0] > u[g][0] else a[2], u[g + 1][1])] for u in U], GS, .50)
    turn([(.02, 0), (r * .60, .002), (r * .60, .026), (.02, .03)], x, y1 - .004, z, 0, 'v4', 16); turn([(.02, 0), (r * .60, .002), (r * .60, .022)], x, y1 - h - .018, z, 0, 'v4', 16); turn([(.004, 0), (.004, .16)], x, y1 + .02, z, 0, 'v4', 6)
def frontboard(k, x0, w, y0, z): h = w * 560 / 420; K.box(x0 - .02, x0 + w + .02, y0 - .02, y0 + h + .02, z - .03, z, 'black', 'flrtu', .3); K.pic((x0, y0, z + .002), X, Y, w, h, 'E%d' % k, .3); K.box(x0 - .01, x0 + w + .01, y0 + h + .06, y0 + h + .085, z - .03, z + .09, 'black', 'flrt', .4); lamp('stall', (x0 + .03, y0 + h + .058, z + .05), X, Z, w - .06, .02, 14)
def shell(base, post, soff, top='pwood', cut=()): # the wall round everything, the eaves and what is over them
    K.obj('stall'); K.box(-2.45, 2.45, 2.36, 2.42, 0, .93, post, 'flrt', .25, c=.0); K.band((-2.45, 2.36, .20), X, Z, 4.90, .73, soff, .16); K.box(-2.45, 2.45, 2.42, 3.02, 0, .44, base, 'flrt', .25); K.box(-2.45, -2.33, 0, 2.36, 0, .36, post, 'flr', .3); K.box(2.33, 2.45, 0, 2.36, 0, .36, post, 'flr', .3)
    for x0, x1 in ((-1.9, -.35), (.35, 1.9)): lamp('stall', (x0, 2.355, .56), X, Z, x1 - x0, .03, 30)
    K.box(-2.45, 2.45, 3.02, 3.05, 0, .46, 'black', 'flrt', .4)
def wallp(x0, x1, name, y0=0, y1=2.36, z=.30): K.band((x0, y0, z), X, Y, x1 - x0, y1 - y0, name, .16)
def plas(x0, x1, y0, y1, z=.30, sw='v2'): plain((x0, y0, z), X, Y, x1 - x0, y1 - y0, sw, 0, .16)
def una(): # pale wood, plaster, dark blue cotton
    shell('pwood', 'pwood', 'pwood'); plas(-2.33, 2.33, 2.09, 2.36); case(-2.27, -.62, [[0, 1, 0, 1, 0], [2, 3, 2, 3, 2], [1, 0, 2, 3, 1]], 'pwood', 'pwood'); wallp(-2.33, -.42, 'pwood', 2.02, 2.09); plas(-.62, -.42, 0, 2.02); door(-.35, 1.25, 'pwood'); noren(0, -.32, 1.22, 2.04, .52, .43)
    plas(1.32, 2.33, 0, 2.09); slats(1.36, 2.30, .10, .62, .30, 'pwood'); K.box(1.32, 2.33, .62, .66, .30, .335, 'pwood', 'ftu', .3); frontboard(0, 1.52, .62, .98, .345); K.box(1.40, 2.28, .40, .44, .46, .84, 'pwood', 'flrtu', .2, c=.004); [K.box(x, x + .05, 0, .40, z, z + .05, 'pwood', 'flrb', .3) for x in (1.44, 2.19) for z in (.49, .76)]
    slats(-2.2, 2.2, 2.44, 2.50, .44, 'pwood', .11, .05, .02); sign(0, -1.35, 1.35, 2.54, .378, .56, 'black')
def ram(): # red and steel, black slats, three lanterns, the machine that sells the tickets
    shell('black', 'black', 'wood'); plas(-2.33, 2.33, 2.09, 2.36, sw='v3'); case(.62, 2.27, [[4, 5, 4, 5, 4], [6, 7, 6, 7, 6], [5, 4, 7, 6, 5]], 'steel', 'black'); wallp(.42, 2.33, 'black', 2.02, 2.09); plas(.42, .62, 0, 2.02, sw='v3'); door(-1.25, .35, 'black', bars=4); noren(1, -1.22, .32, 2.04, .46, .43)
    plas(-2.33, -1.32, 0, 2.09, sw='v3'); K.box(-2.33, -1.32, 0, .10, .30, .312, 'black', 'ft', .3); TW = .56; tx = -2.30; K.box(tx, tx + TW, 0, 1.66, .30, .70, 'steel', 'flrt', .2, c=.012); K.pic((tx + .02, .74, .703), X, Y, TW - .04, .90, 'F0', .3); K.box(tx + .10, tx + TW - .10, .40, .56, .700, .704, 'black', 'f', .3); K.box(tx + .30, tx + .46, .62, .66, .700, .712, 'black', 'flrtu', .3); K.pic((tx + TW + .11, .72, .306), X, Y, .20, 1.077, 'U1', .3)
    [lantern(x, 2.27, .74) for x in (-1.72, -.95, -.18)]; sign(1, -1.35, 1.35, 2.54, .378, .56, 'steel')
def tub(x, z, r=.29, h=.62): # a cask of cedar with two hoops of bamboo
    n = 26; S = K.ph['wood']; st = 3 + K.phn.index('wood'); q = np.arange(n + 1) * 2 * math.pi / n; rr = lambda y: r * (.90 + .10 * y / h); K.grid([[(x + rr(y) * math.sin(v), y, z + rr(y) * math.cos(v)) for v in q] for y in (0, h * .33, h * .66, h)], [[(math.sin(v), -.05, math.cos(v)) for v in q]] * 4, [[(y / S + .1, r * v / S) for v in q] for y in (0, h * .33, h * .66, h)], st)
    for y in (.10, .46): a = rr(y) + .006; turn([(a - .004, 0), (a, .006), (a, .032), (a - .004, .038)], x, y, z, 0, 'v5', 26)
    turn([(r * .93, 0), (r * .93, .03)], x, h - .05, z, 0, 'v6', 26); K.pic((x - .13, .19, z + r + .004), X, Y, .26, .20, 'L0', 9)
def kat(): # dark boards, plaster, brown cotton, a cask of miso
    shell('wood', 'black', 'wood'); plas(-2.33, 2.33, 2.09, 2.36); case(-2.27, -.62, [[8, 9, 10, 8, 9], [10, 8, 9, 10, 8], [9, 10, 8, 9, 10]], 'wood', 'white'); wallp(-2.33, -.42, 'wood', 2.02, 2.09); wallp(-.62, -.42, 'wood', 0, 2.02); door(-.35, 1.25, 'wood', bars=6); noren(2, -.32, 1.22, 2.04, .52, .43)
    plas(1.32, 2.33, .90, 2.09); wallp(1.32, 2.33, 'wood', 0, .86); K.box(1.32, 2.33, .86, .90, .30, .33, 'black', 'ftu', .3); frontboard(2, 1.40, .54, 1.02, .335); K.pic((2.06, 1.00, .306), X, Y, .19, 1.023, 'U2', .3); tub(1.86, .61); sign(2, -1.35, 1.35, 2.54, .378, .56, 'black')
src_ = RM[RM.index('P = {}\nfor n'):RM.index("# ================= a shop to work")]; PIECES = dict(una=(una, 0), ram=(ram, 0), kat=(kat, 0)); exec(src_.replace("if 'fridge' == n: BOX =", "BOX = [0., 0., 0., 0.]\n    if 0: BOX ="))
s_ = RM[RM.index('L0 = src[src.index'):RM.index('WALL_ = [')].replace('gift_look.png', 'rest_look.png'); exec(s_); HC = 3.2; HZ = 7.2; PLACE = [('una', -5.5, 0, 0), ('ram', 0, 0, 0), ('kat', 5.5, 0, 0)]
exec(RM[RM.index('OB = {}; FIRST = {}'):RM.index('WALM = surf(')]); WALM = surf('wall', None, (.74, .72, .68)); FLM = surf('fl', None, (.52, .49, .44)); CEM = surf('ce', None, (.80, .80, .79)); FL = plane('floor', -14, 14, 0, 14, 0, FLM); plane('ce', -14, 14, 0, 14, HC, CEM, flip=True)
def wall(a, b, y0=0, y1=HC): me = bpy.data.meshes.new('w'); me.from_pydata([B3(p) for p in ((a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1]))], [], [(0, 1, 2, 3)]); me.materials.append(WALM); SC.collection.objects.link(bpy.data.objects.new('w', me))
wall((-14, 0), (14, 0)); wall((-14, 14), (14, 14)); wall((-14, 0), (-14, 14)); wall((14, 0), (14, 14))
def panel(x, z, y=HC, pw=15.): lampo(1, np.array((x - .6, y - .004, z - .15)), np.array(X, float), np.array(Z, float), 1.2, .30, pw)
[panel(x, z, HC, 13.) for x in range(-12, 13, 4) for z in (2.2, 6.2, 10.2)]
exec(RM[RM.index('def only(k)'):RM.index('exec(open(os.path.join(HERE')])
w_ = open(os.path.join(HERE, 'roomsw.py'), encoding='utf8').read().replace('light_rooms', 'light_rest').replace('roomsE', 'restE').replace("'rooms.bin'", "'rest.bin'").replace("'rooms.json'", "'restm.json'").replace('envr%d', 'envrest%d').replace("sh|isle", "sh|una").replace('-.2, 1.6, 3.75', '0, 1.6, 3.6')
exec(w_)
