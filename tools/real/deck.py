# The railing round a stairwell and the lift's tower on a platform, with the light on them: vend.py's ways, a sheet of its own (deckart.py).
#   python deck.py DIR    writes deck.bin, deckm.json.  FAST=1, ONLYWRITE=1, LOOK=... as there
# Measures are halls.js's own (the opening 7.4 x 4.24 m; the lift 2.3 x 2.4 m, its door to +z). x of the railing is counted from the middle of the opening. Light: red = the open sky past the roof, green = the lamps over the platform.
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); V_ = open(os.path.join(HERE, 'vend.py'), encoding='utf8').read().replace('vend_at.json', 'deck_at.json'); exec(V_[V_.index("import os, sys"):V_.index("RY = [.862")])
A_, WH, H_ = 3.7, 2.17, 1.12 # half the length, where the railing's middle lies, its height
def frame(o, ux, uz): # a small world of its own: u along, y up, w out
    o, ux, uz = (np.array(v, float) for v in (o, ux, uz)); Yv = np.array((0, 1., 0)); return lambda u, y, w: o + ux * u + Yv * y + uz * w, ux, uz
def fbox(F, u0, u1, y0, y1, w0, w1, sw, faces='flrt', div=.3, st=False):
    at, ux, uz = F; Yv = (0, 1., 0); q = dict(f=(at(u0, y0, w1), ux, Yv, u1 - u0, y1 - y0), b=(at(u1, y0, w0), -ux, Yv, u1 - u0, y1 - y0), r=(at(u1, y0, w1), -uz, Yv, w1 - w0, y1 - y0), l=(at(u0, y0, w0), uz, Yv, w1 - w0, y1 - y0), t=(at(u0, y1, w1), ux, -uz, u1 - u0, w1 - w0), u=(at(u0, y0, w0), ux, uz, u1 - u0, w1 - w0))
    for k in faces: (steel_(*q[k], div) if st else plain(*q[k], sw, 0, div))
def tube(a, b, r, sw, n=12, seg=.6, ends=(0, 0)): # a pipe from a to b
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d /= L; e = np.cross(d, (0, 1., 0)) if abs(d[1]) < .9 else np.cross(d, (1., 0, 0)); e /= np.linalg.norm(e); f = np.cross(d, e); T_ = np.arange(n + 1) * 2 * math.pi / n; m = mid(sw); k = max(1, math.ceil(L / seg)); ring = lambda p: [tuple(p + e * r * math.cos(t) + f * r * math.sin(t)) for t in T_]; nn = [tuple(e * math.cos(t) + f * math.sin(t)) for t in T_]
    K.grid([ring(a + d * L * i / k) for i in range(k + 1)], [nn] * (k + 1), [[m] * (n + 1)] * (k + 1), SET(sw))
    for p, s, on in ((a, -1, ends[0]), (b, 1, ends[1])):
        if on: R_ = ring(p); K.grid([R_, [tuple(p)] * (n + 1)] if s > 0 else [[tuple(p)] * (n + 1), R_], [[tuple(d * s)] * (n + 1)] * 2, [[m] * (n + 1)] * 2, SET(sw))
def ball(p, r, sw, n=12): T_ = np.arange(n + 1) * 2 * math.pi / n; S_ = np.linspace(-math.pi / 2, math.pi / 2, 7); q = [[(math.cos(s) * math.sin(t), math.sin(s), math.cos(s) * math.cos(t)) for t in T_] for s in S_]; K.grid([[tuple(np.array(p) + r * np.array(v)) for v in row] for row in q], q, [[mid(sw)] * (n + 1)] * len(q), SET(sw))
def run(F, L, n, notes=()): # a length of railing with n panels; notes: (panel, side, which)
    at, ux, uz = F; s = L / n; P_ = .022
    for i in range(n):
        a, b = i * s + P_, (i + 1) * s - P_; fbox(F, i * s, (i + 1) * s, .0, .11, -.036, .036, 'dgr', 'fb', .3); fbox(F, a, b, .11, .135, -.046, .046, 'stl', 'fbtu', .3); fbox(F, a, b, .735, .765, -.046, .046, 'stl', 'fbtu', .3); fbox(F, a, b, 1.035, 1.050, -.018, .018, 'stl', 'fbtu', .3)
        for w, sg in ((.034, 1), (-.034, -1)): # the panel, .6 m high, one of three pictures
            o = at(a + .004 if sg > 0 else b - .004, .141, w); K.pic(o, ux * sg, Y, b - a - .008, .588, 'pn%d' % ((i * 2 + (sg < 0)) % 3), .2); fbox(F, a, b, .135, .735, (w - .004 * sg) if sg > 0 else w + .004 - .0005, (w - .004 * sg) + .0005 if sg > 0 else w + .004, 'hol', 'f' if sg > 0 else 'b', .6)
        K.obj('glass')
        for w, sg in ((.005, 1), (-.005, -1)): K.quad(at(a if sg > 0 else b, .765, w), ux * sg, Y, b - a, .27, (0, 0, 1, 1), 0, 9)
        K.obj('stall')
        for u in (a + .05, b - .05): fbox(F, u - .02, u + .02, .765, .80, -.012, .012, 'stl', 'flrbt', .3)
        for u in (i * s, (i + 1) * s) if i == n - 1 else (i * s,): fbox(F, u - P_, u + P_, 0, 1.075, -.030, .030, 'stl', 'flrbt', .25, True); fbox(F, u - .05, u + .05, 0, .010, -.055, .055, 'stl', 'flrbt', .3); tube(at(u, 1.07, 0), at(u, H_ - .01, 0), .010, 'stl', 8)
    for i, sg, k in notes: m = (i + .5) * s; w_, h_ = .60, .40; o = at(m - w_ / 2 * sg, .245, .0355 * sg); K.pic(o, ux * sg, Y, w_, h_, 'nt%d' % k, .2)
def well():
    K.obj('stall'); S_ = frame((-A_, 0, WH), X, Z); N_ = frame((-A_, 0, -WH), X, Z); E_ = frame((A_ + .05, 0, WH), NZ, X)
    run(S_, 2 * A_ + .05, 6, ((2, 1, 1),)); run(N_, 2 * A_ + .05, 6, ((2, -1, 1),)); run(E_, 2 * WH, 4, ((1, 1, 0), (2, 1, 1)))
    for z in (WH, -WH): tube((-A_, H_, z), (A_ + .05, H_, z), .024, 'chr', 14); ball((A_ + .05, H_, z), .0245, 'chr', 14)
    tube((A_ + .05, H_, -WH), (A_ + .05, H_, WH), .024, 'chr', 14)
    for z in (WH, -WH): # the posts that carry the sign over the way down
        F = frame((-A_ - .02, 0, z), X, Z); fbox(F, -.06, .06, .0, 3.12, -.06, .06, 'stl', 'flrb', .3, True); fbox(F, -.06, .06, 3.10, 3.12, -.06, .06, 'stl', 't'); fbox(F, -.085, .085, 0, .14, -.085, .085, 'stl', 'flrbt', .2, True); fbox(F, -.075, .075, .14, .155, -.075, .075, 'dgr', 'flrbt'); [fbox(F, -.064, .064, y, y + .012, -.064, .064, 'dgr', 'flrbtu', .2) for y in (1.0, 2.58)]
    fbox(frame((-A_ - .02, 0, 0), X, Z), -.03, .03, 3.06, 3.11, -WH + .06, WH - .06, 'stl', 'flrbtu', .4)
def lift():
    K.obj('stall'); W_, D_, T_ = 1.15, 1.2, 2.80; c = .05
    for sx in (-1, 1):
        for sz in (-1, 1): F = frame((sx * (W_ - c), 0, sz * (D_ - c)), X, Z); fbox(F, -c, c, .0, T_, -c, c, 'stl', 'flrb', .3, True)
    def side(F, L, mull): # one glazed side, L between the corner posts
        fbox(F, 0, L, 0, .14, -.02, -.006, 'dgr', 'f', .25); fbox(F, 0, L, .14, 1.00, -.02, -.010, 'stl', 'f', .25, True); [fbox(F, 0, L, y0, y1, -.02, .0, 'stl', 'ftu', .3, True) for y0, y1 in ((.13, .155), (1.0, 1.06), (2.36, 2.42))]; fbox(F, 0, L, 2.42, T_, -.02, -.010, 'stl', 'f', .25, True); [fbox(F, u - .004, u + .004, .155, 1.0, -.0099, -.0095, 'hol', 'f', .4) for u in (L / 2,)]
        n = mull + 1; p = L / n
        for i in range(n): a, b = i * p + (.02 if i else 0), (i + 1) * p - (.02 if i < n - 1 else 0); K.pic(F[0](a, 1.06, -.016), F[1], Y, b - a, 1.30, 'gls', .2); [fbox(F, *q, -.018, -.008, 'blk', 'f', .4) for q in ((a, a + .010, 1.06, 2.36), (b - .010, b, 1.06, 2.36), (a, b, 1.06, 1.070), (a, b, 2.350, 2.36))]
        for i in range(1, n): fbox(F, i * p - .02, i * p + .02, 1.06, 2.36, -.02, .0, 'stl', 'flr', .3, True)
    side(frame((W_ + 0, 0, D_ - 2 * c), NZ, X), 2 * D_ - 4 * c, 1); side(frame((-W_, 0, -D_ + 2 * c), Z, NX), 2 * D_ - 4 * c, 1); side(frame((W_ - 2 * c, 0, -D_), NX, NZ), 2 * W_ - 4 * c, 1)
    # the front: steel on both sides of the door and over it, a frame round the opening, set back .14
    F = frame((0, 0, D_), X, Z)
    for a, b in ((-W_ + 2 * c, -.56), (.56, W_ - 2 * c)): fbox(F, a, b, 0, T_, -.02, -.010, 'stl', 'f', .22, True)
    fbox(F, -.56, .56, 2.16, T_, -.02, -.010, 'stl', 'f', .22, True)
    for a, b, y0, y1, fc in ((-.56, -.50, 0, 2.10, 'flr'), (.50, .56, 0, 2.10, 'flr'), (-.56, .56, 2.10, 2.16, 'flrtu')): fbox(F, a, b, y0, y1, -.14, .002, 'chr', fc, .2)
    fbox(F, -.56, .56, 0, .006, -.20, .0, 'stl', 't', .2); [fbox(F, -.50, .50, .0062, .0066, -.19 + .03 * i, -.18 + .03 * i, 'dgr', 't', .5) for i in range(6)]
    fbox(F, .70, .84, .93, 1.25, -.010, -.002, 'chr', 'flrtu'); K.pic(F[0](.705, .935, -.0015), X, Y, .13, .31, 'btn', .15); fbox(F, -.16, .16, 2.19, 2.285, -.010, .004, 'blk', 'flrtu'); K.pic(F[0](-.15, 2.194, .0045), X, Y, .30, .087, 'ind', .2, em=.8)
    fbox(F, -W_ + .18, W_ - .18, 2.275, 2.625, -.010, .010, 'blk', 'flrtu', .3) # the board that the page writes on
    fbox(frame((0, 0, 0), X, Z), -W_ - .05, W_ + .05, T_, T_ + .07, -D_ - .05, D_ + .05, 'wht', 'flrbt', .3); fbox(frame((0, 0, 0), X, Z), -W_ - .05, W_ + .05, T_, T_ + .07, -D_ - .05, D_ + .05, 'gry', 'u', .3)
def leaf(): # one half of the door, its middle at x = 0
    K.obj('stall'); F = frame((0, 0, 0), X, Z); steel_((-.248, .012, .016), X, Y, .496, 2.088, .16); fbox(F, -.248, .248, .012, 2.10, -.016, .016, 'stl', 'lr', .2)
    a, b, y0, y1 = -.10, .10, .62, 1.86; K.pic((a, y0, .0165), X, Y, b - a, y1 - y0, 'win', .2, em=.45); [fbox(F, *q, .016, .021, 'blk', 'flrtu', .4) for q in ((a - .016, a, y0 - .016, y1 + .016), (b, b + .016, y0 - .016, y1 + .016), (a, b, y0 - .016, y0), (a, b, y1, y1 + .016))]
    for x in (-.248, .242): fbox(F, x, x + .006, .012, 2.10, .016, .0185, 'blk', 'f', .3)
    fbox(F, -.24, .24, .03, .22, .016, .0172, 'dgr', 'f', .2)
src_ = RM[RM.index('P = {}\nfor n'):RM.index("# ================= a shop to work")]; PIECES = dict(well=(well, 0), lift=(lift, 0), leaf=(leaf, 0)); exec(src_.replace("if 'fridge' == n: BOX =", "BOX = [0, 1, 0, 1]\n    if 0: BOX ="))
s_ = RM[RM.index('L0 = src[src.index'):RM.index('WALL_ = [')].replace('gift_look.png', 'deck_look.png'); exec(s_); HC = 3.6; PLACE = [('well', -6.5, 0, 0), ('lift', 6.5, 0, 0), ('leaf', 6.25, 1.13, 0)]
i_, j_ = V_.index("exec(RM[RM.index('OB = {}; FIRST"), V_.index("w_ = open("); exec(V_[i_:j_].replace('range(-12, 13, 3)', 'range(-15, 16, 3)'))
w_ = open(os.path.join(HERE, 'roomsw.py'), encoding='utf8').read().replace('light_rooms', 'light_deck').replace('roomsE', 'deckE').replace("'rooms.bin'", "'deck.bin'").replace("'rooms.json'", "'deckm.json'").replace('envr%d', 'envdeck%d').replace("sh|isle", "sh|lift").replace('-.2, 1.6, 3.75', '0, 1.6, 3.6')
w_ = w_.replace("for k in (1, 2):\n        only(k);", "for k in (0, 1):\n        BG.inputs[1].default_value = float(k == 0); only(k);").replace("CAP = [1e-3] +", "CAP = []+").replace("for k in (1, 2)];", "for k in (0, 1)] + [1e-3];", 1)
exec(w_)
