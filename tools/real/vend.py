# The drinks machines of the platforms and halls: three in a row with real bottles behind glass, the bins beside them, and the light on them, worked out like the fronts of rest.py:
#   python vend.py DIR          DIR as for stall.py, and vend_at.json, vend_look.png (vendart.py); writes vend.bin / vendm.json and vendE.webp.  FAST=1, ONLYWRITE=1, LOOK=... as there
# In the place of kit.py's `vends`: x from -2.4 to 2.35, the front at z = .45, the timetable's board behind. Light: red = the open sky past the platform's roof, green = the lamps over it, blue = the machines' own lamps.
import os, sys
os.environ['SHOP'] = 'rest'; HERE = os.path.dirname(os.path.abspath(__file__)); RM = open(os.path.join(HERE, 'rooms.py'), encoding='utf8').read()
a_, b_ = RM.index("G_ = json.load"), RM.index('PIECES = dict('); src = open(os.path.join(HERE, 'stall.py'), encoding='utf8').read(); exec(src[:src.index("if SHOP != 'bento': exec")])
exec(RM[a_:b_].replace('gift.json', 'vend_at.json')); import drinks as DR
F_ = .45 # the doors' front
def sheetw(x0, x1, y0, y1, z, holes, sw, div=.14): # a sheet of metal with openings; cut into squares so that the light has points to lie on
    cut = lambda a, b, q: sorted({a, b} | {v for h in holes for v in h[q:q + 2] if a < v < b}); XS, YS = cut(x0, x1, 0), cut(y0, y1, 2)
    for xa, xb in zip(XS, XS[1:]):
        for ya, yb in zip(YS, YS[1:]):
            if not any(h[0] <= (xa + xb) / 2 <= h[1] and h[2] <= (ya + yb) / 2 <= h[3] for h in holes): plain((xa, ya, z), X, Y, xb - xa, yb - ya, sw, 0, div)
def well(x0, x1, y0, y1, zf, zb, sw, back=None, div=.12): # the inside of an opening
    plain((x0, y0, zf), NZ, Y, zf - zb, y1 - y0, sw, 0, div); plain((x1, y0, zb), Z, Y, zf - zb, y1 - y0, sw, 0, div); plain((x0, y0, zf), X, NZ, x1 - x0, zf - zb, sw, 0, div); plain((x0, y1, zb), X, Z, x1 - x0, zf - zb, sw, 0, div); plain((x0, y0, zb), X, Y, x1 - x0, y1 - y0, back or sw, 0, div)
def steel_(a, ux, uy, w, h, div=.14): # brushed steel, its lines along ux; the picture is .4 m wide
    a, ux, uy = (np.array(v, float) for v in (a, ux, uy)); u = K.at['brs']; S_ = .4; nx, ny = math.ceil(w / S_ - .01), math.ceil(h / S_ - .01)
    for i in range(nx):
        for j in range(ny): W_, H_ = min(S_, w - i * S_), min(S_, h - j * S_); K.quad(a + ux * i * S_ + uy * j * S_, ux, uy, W_, H_, (u[0], u[3], u[0] + (u[2] - u[0]) * W_ / S_, u[3] + (u[1] - u[3]) * H_ / S_), SET('brs'), div)
def sbox(x0, x1, y0, y1, z0, z1, faces='flrt', div=.14):
    F = dict(f=((x0, y0, z1), X, Y, x1 - x0, y1 - y0), r=((x1, y0, z1), NZ, Y, z1 - z0, y1 - y0), l=((x0, y0, z0), Z, Y, z1 - z0, y1 - y0), t=((x0, y1, z1), X, NZ, x1 - x0, z1 - z0)); [steel_(*F[k], div) for k in faces]
def knob(x, y, z, P, sw, n=20, face=None): # turned on a lathe lying down: P = [(radius, how far it stands out)], the last one closed
    q = np.arange(n + 1) * 2 * math.pi / n; m = mid(sw); G = lambda r, h: [(x + r * math.cos(t), y + r * math.sin(t), z + h) for t in q]
    for (r0, h0), (r1, h1) in zip(P, P[1:]): d = np.array((h1 - h0, r0 - r1)); d = d / (np.linalg.norm(d) + 1e-9); K.grid([G(r0, h0), G(r1, h1)], [[(d[0] * math.cos(t), d[0] * math.sin(t), d[1]) for t in q]] * 2, [[m] * (n + 1)] * 2, SET(sw))
    r, h = P[-1]; m = mid(face or sw); K.grid([G(r, h), [(x, y, z + h)] * (n + 1)], [[(0, 0, 1)] * (n + 1)] * 2, [[m] * (n + 1)] * 2, SET(face or sw))
def pan(x0, y0, w, h, z, n, em=0, div=9): K.pic((x0, y0, z), X, Y, w, h, n, div, em)
RY = [.862, 1.142, 1.422]; ST = .0595 # where the three rows' rails begin, and how high a rail is
def machine(x0, b, rows, hot=(), sold=()): # b: which maker; rows: what stands in each row, from below; hot: rows kept warm
    x1 = x0 + 1.06; c = 'm%d' % b; C = .014; K.obj('stall'); wx0, wx1, wy0, wy1 = x0 + .05, x1 - .05, .855, 1.702; out = (x0 + .07, x0 + .70, .185, .385); chg = (x1 - .245, x1 - .085, .245, .345)
    # the case: sides, top, cut edges, the gap between case and door
    plain((x0, .05, -.30), Z, Y, .69, 1.82, c, 0, .16); plain((x1, .05, .39), NZ, Y, .69, 1.82, c, 0, .16); plain((x0, 1.87, .39), X, NZ, 1.06, .69, c, 0, .3)
    for s, x in ((1, x0), (-1, x1)): a, u = ((x, .05, .39), Z) if s > 0 else ((x, .05, .396), NZ); plain(a, u, Y, .006, 1.82, 'hol'); a, u = ((x, .06, .396), Z) if s > 0 else ((x, .06, F_ - C), NZ); plain(a, u, Y, F_ - C - .396, 1.80, c, 0, .16); q = .7071; a, u = ((x0, .06, F_ - C), (q, 0, q)) if s > 0 else ((x1 - C, .06, F_), (q, 0, -q)); plain(a, u, Y, C / q, 1.80, c, 0, .16)
    plain((x0 + C, 1.86, F_), X, (0, .7071, -.7071), 1.06 - 2 * C, C / .7071, c, 0, .2); plain((x0, 1.87, F_ - C + .0), X, NZ, 1.06, F_ - C - .39, c, 0, .3)
    px, py = x1 - .315, .455; sheetw(x0 + C, x1 - C, .06, 1.86, F_, [(wx0 - .013, wx1 + .013, wy0 - .013, wy1 + .013), (out[0] - .015, out[1] + .015, out[2] - .015, out[3] + .039), (chg[0] - .011, chg[1] + .011, chg[2] - .011, chg[3] + .029), (px + .001, px + .269, py + .001, py + .337), (x0 + .051, x0 + .704, .456, .792), (x0 + .046, x1 - .046, 1.723, 1.841)], c, .09) # no points under what stands on it: they would be dark and smear
    # the lit board and the picture on the door
    cbox(x0 + .045, x1 - .045, 1.722, 1.842, F_, F_ + .010, 'blk', 'flrtu'); pan(x0 + .053, 1.730, .954, .104, F_ + .0115, 'H%d' % b, .80); pan(x0 + .05, .455, .655, .338, F_ + .0016, 'A%d' % b, 0, .11)
    for y in (.8225, .440): cbox(x0 + .045, x0 + .710, y - .0015, y + .0015, F_, F_ + .003, 'chr', 'ftu')
    # the window: a frame, white inside, three rows
    for a in ((wx0 - .014, wx1 + .014, wy1, wy1 + .014), (wx0 - .014, wx1 + .014, wy0 - .014, wy0), (wx0 - .014, wx0, wy0, wy1), (wx1, wx1 + .014, wy0, wy1)): cbox(*a, F_, F_ + .007, 'blk', 'flrtu', .25)
    GB = .300; cbox(wx0, wx0 + .004, wy0, wy1, GB, F_ + .006, 'lgt', 'r', .1); cbox(wx1 - .004, wx1, wy0, wy1, GB, F_ + .006, 'lgt', 'l', .1); plain((wx0, wy0, GB), X, Y, wx1 - wx0, wy1 - wy0, 'wht', .34, .08); plain((wx0, wy1 - .001, GB), X, Z, wx1 - wx0, F_ - GB, 'lgt', 0, .1)
    for j, y in enumerate(RY):
        K.obj('stall'); cbox(wx0 + .004, wx1 - .004, y, y + ST, GB, .441, 'lgt', 'ftu', .08); cbox(wx0 + .004, wx1 - .004, y + ST, y + ST + .004, .432, .441, 'chr', 'fbt', .2); top = (RY + [wy1 + .002])[j + 1]; n = 12; st = (wx1 - wx0 - .03) / n
        lamp('stall', (wx0 + .02, top - .0035, .422), X, Z, wx1 - wx0 - .04, .010, 15.); LIGHTS.append((2, (wx0 + .02, y + ST + .03, GB + .002), X, Y, wx1 - wx0 - .04, .12, 2.6))
        for i in range(n):
            k = rows[j][i]; x = wx0 + .015 + st * (i + .5); h = j in hot; K.bottle(k, x, y + ST + .001, .358, row=3, st=st)
            K.obj('stall'); pan(x - .031, y + .0315, .062, .0252, .4418, 'p%d' % DR.L[k][-1]); cbox(x - .032, x + .032, y + .0055, y + .0275, .441, .4465, 'lgt', 'lrtu'); pan(x - .032, y + .0055, .064, .022, .4466, 'bs' if (j, i) in sold else 'bh' if h else 'bc', .38)
        K.obj('glass'); K.quad((wx0 + .004, y + ST + .003, .4395), X, Y, wx1 - wx0 - .008, top - y - ST - .003, (0, 0, 1, 1), 0, 9); K.obj('stall')
    # the panel with the money
    px, py, z = x1 - .315, .455, F_ + .004; cbox(px, px + .27, py, py + .338, F_, z, 'stl', 'flrtu', .12); pan(px, py + .038, .27, .30, z + .001, 'ctl', 0, .12); Q = lambda a, b: (px + a / 1000, py + .338 - b / 1000); z += .001
    a, b_ = Q(18, 74); cbox(a - .004, a + .124, b_ - .004, b_ + .046, z, z + .006, 'blk', 'flrtu'); pan(a, b_, .12, .042, z + .0065, 'led', .85)
    a, b_ = Q(18, 166); cbox(a, a + .13, b_, b_ + .046, z, z + .020, 'blk', 'flrtu', .06); cbox(a + .018, a + .112, b_ + .018, b_ + .024, z + .020, z + .0205, 'hol', 'f'); plain((a + .018, b_ + .029, z + .0206), X, Y, .094, .004, 'grn', .9); [cbox(a + .018 + .088 * q, a + .024 + .088 * q, b_ + .010, b_ + .034, z + .020, z + .026, 'blk', 'flrtu') for q in (0, 1)]
    a, b_ = Q(214, 54); knob(a, b_, z, [(.0265, 0), (.0265, .004), (.0235, .0075), (.0175, .0085), (.0155, .0055)], 'chr', 24, 'stl'); cbox(a - .0022, a + .0022, b_ - .0135, b_ + .0135, z + .0056, z + .0059, 'hol', 'f')
    a, b_ = Q(214, 134); knob(a, b_, z, [(.018, 0), (.018, .003), (.016, .005)], 'stl', 20); K.slab((a - .024, b_ - .006, z + .005), X, Y, Z, .034, .012, .011, 'chr' if 0 else 'steel', 'b') if 0 else cbox(a - .026, a + .010, b_ - .006, b_ + .006, z + .005, z + .017, 'chr', 'flrtu')
    a = px + .135; cbox(a + .010, a + .124, py + .012, py + .126, z, z + .017, 'blk', 'flrtu', .06); pan(a + .012, py + .014, .110, .110, z + .0175, 'ic', .30)
    # where the drink comes out, the change, the lock, the slots for air
    x, q, y, t = out; well(x, q, y, t, F_, .33, 'blk', 'hol'); [cbox(*v, F_, F_ + .008, 'blk', 'flrtu', .2) for v in ((x - .016, q + .016, t, t + .040), (x - .016, q + .016, y - .016, y), (x - .016, x, y, t), (q, q + .016, y, t))]; pan(x + .20, t + .0085, .23, .024, F_ + .0085, 'out')
    K.grid([[(u, y + .012 + (t - y - .016) * v, F_ - .030 + .026 * math.sin(v * 1.9) ) for u in np.linspace(x + .006, q - .006, 7)] for v in np.linspace(0, 1, 6)], [[(0, -.45 * math.cos(v * 1.9 + .3) + .1, 1) for _ in range(7)] for v in np.linspace(0, 1, 6)], [[mid('smk')] * 7] * 6, SET('smk')); cbox(x + .10, q - .10, y + .020, y + .030, F_ - .030, F_ - .012, 'smk', 'ftu', .2)
    x, q, y, t = chg; well(x, q, y, t, F_, .37, 'blk', 'hol'); [cbox(*v, F_, F_ + .007, 'blk', 'flrtu') for v in ((x - .012, q + .012, t, t + .030), (x - .012, q + .012, y - .012, y), (x - .012, x, y, t), (q, q + .012, y, t))]; pan(x + .035, t + .0055, .09, .020, F_ + .0075, 'chg'); plain((x + .004, y + .030, F_ - .010), X, (0, .97, .2), q - x - .008, .068, 'smk')
    pan(x - .012, .395, .0, .0, F_, 'st') if 0 else None; knob(x1 - .045, .41, F_, [(.0165, 0), (.0165, .004), (.0145, .006)], 'chr', 20); cbox(x1 - .0465, x1 - .0435, .402, .418, F_ + .006, F_ + .0063, 'hol', 'f')
    for i in range(5): y = .078 + .014 * i; plain((x0 + .10, y, F_ + .0012), X, Y, .86, .007, 'hol'); plain((x0 + .10, y + .007, F_ + .0012), X, (0, .5, .866), .86, .003, c)
    cbox(x0 + .01, x1 - .01, 0, .05, -.28, F_ - .05, 'blk', 'flr', .2)
def bins():
    x0, x1, zf, H = 1.17, 2.33, .29, .98; w = (x1 - x0) / 3; K.obj('stall'); sbox(x0 - .006, x1 + .006, .05, H, -.30, zf - .012, 'lr'); sbox(x0 - .006, x1 + .006, H, H + .018, -.306, zf + .010); cbox(x0 - .006, x1 + .006, H, H + .018, -.306, zf + .010, 'stl', 'ub', .2); cbox(x0 + .02, x1 - .02, 0, .05, -.27, zf - .04, 'blk', 'flrb', .3); cbox(x0, x1, .05, H, -.30, -.29, 'stl', 'b', .2)
    plain((x0 - .006, .05, zf - .012), X, Y, x1 - x0 + .012, H - .05, 'hol', 0, .3)
    for i in range(3):
        a, b = x0 + w * i + .004, x0 + w * (i + 1) - .004; cx = (a + b) / 2; hy = .565; r = .078
        for y0, y1 in ((.055, .385), (.391, H - .004)): cbox(a, b, y0, y1, zf - .012, zf, 'stl', 'lrtu', .2); steel_((a, y0, zf), X, Y, b - a, y1 - y0, .07)
        pan(a + .028, .715, w - .064, (w - .064) * 190 / 330, zf + .0012, 'g%d' % i, 0, .1)
        knob(cx, hy, zf, [(r + .020, 0), (r + .018, .006), (r + .006, .008), (r, .003)], 'chr', 30, 'hol'); q = np.arange(25) * 2 * math.pi / 24; K.grid([[(cx + r * .97 * math.cos(t), hy + r * .97 * math.sin(t), zf + .0034) for t in q], [(cx, hy, zf + .0034)] * 25], [[(0, 0, 1)] * 25] * 2, [[mid('hol')] * 25] * 2, SET('hol'))
        knob(b - .035, .345, zf, [(.011, 0), (.011, .004), (.009, .005)], 'chr', 16); cbox(cx - .05, cx + .05, .300, .318, zf, zf + .014, 'stl', 'flrtu')
def board_(): # only behind machines that stand on an island: the frame of the timetable behind the machines; the page writes the paper on it
    K.obj('stall'); cbox(-2.4, 1.05, .02, 2.0, -.42, -.34, 'lgt', 'lrt', .3); [plain((x, y, -.34), X, Y, w, h, 'lgt', 0, .2) for x, y, w, h in ((-2.39, 1.885, 3.43, .105), (-2.39, .02, .035, 1.865), (.955, .02, .085, 1.865))]; # only what shows past the machines
    plain((1.05, .02, -.42), NX, Y, 3.45, 1.98, 'lgt', 0, .25); [cbox(x, x + .05, 0, .02, -.41, -.35, 'gry', 'flrb') for x in (-2.3, .9)]
    for a in ((-2.4, 1.05, 1.985, 2.003), (-2.4, 1.05, .008, .024), (-2.403, -2.385, .02, 1.99), (1.035, 1.053, .02, 1.99)): cbox(*a, -.4265, -.335, 'stl', 'btulrf', .3)
def setA():
    machine(-2.35, 0, [[15, 16, 15, 12, 12, 13, 14, 14, 21, 21, 4, 4], [5, 5, 6, 6, 0, 0, 1, 2, 3, 3, 7, 7], [6, 5, 5, 0, 1, 1, 2, 2, 7, 8, 9, 9]], hot=(0,), sold=((1, 7),))
    machine(-1.23, 1, [[12, 12, 13, 13, 14, 15, 15, 16, 16, 21, 10, 10], [0, 0, 1, 1, 4, 4, 2, 2, 3, 3, 10, 10], [0, 1, 1, 2, 3, 4, 10, 10, 5, 5, 6, 8]], hot=(0,), sold=((2, 5),)); machine(-.11, 2, [[16, 15, 14, 14, 12, 13, 21, 9, 9, 11, 11, 11], [11, 11, 9, 9, 8, 8, 7, 7, 7, 5, 5, 6], [9, 9, 11, 11, 8, 8, 7, 7, 5, 6, 0, 3]], sold=((0, 6),)); bins()
def setB():
    machine(-2.35, 1, [[15, 15, 16, 12, 12, 14, 13, 13, 21, 4, 4, 10], [0, 1, 1, 2, 2, 3, 3, 4, 10, 10, 8, 8], [0, 0, 1, 5, 5, 6, 2, 3, 10, 7, 9, 11]], hot=(0,), sold=((1, 3),))
    machine(-1.23, 2, [[11, 11, 9, 9, 21, 12, 13, 14, 15, 16, 16, 15], [7, 7, 8, 8, 9, 9, 11, 11, 5, 5, 6, 6], [11, 11, 11, 9, 9, 8, 8, 7, 7, 5, 0, 1]], sold=((0, 4),)); machine(-.11, 0, [[16, 15, 12, 12, 14, 13, 4, 4, 2, 21, 21, 10], [5, 5, 5, 6, 6, 0, 0, 1, 1, 3, 3, 2], [5, 6, 6, 7, 7, 0, 1, 2, 3, 8, 9, 10]], hot=(0,), sold=((2, 8),)); bins()
src_ = RM[RM.index('P = {}\nfor n'):RM.index("# ================= a shop to work")]; PIECES = dict(va=(setA, 0), vb=(setB, 0), vk=(board_, 0)); exec(src_.replace("if 'fridge' == n: BOX =", "BOX = [-2.35, 1.0, .302, .4395]\n    if 0: BOX ="))
s_ = RM[RM.index('L0 = src[src.index'):RM.index('WALL_ = [')].replace('gift_look.png', 'vend_look.png'); exec(s_); HC = 3.6; PLACE = [('va', -3.4, 0, 0), ('vk', -3.4, 0, 0), ('vb', 3.4, 0, 0), ('vk', 3.4, 0, 0)]
exec(RM[RM.index('OB = {}; FIRST = {}'):RM.index('WALM = surf(')]); FLM = surf('fl', None, (.52, .49, .44)); CEM = surf('ce', None, (.74, .74, .73)); FL = plane('floor', -30, 30, -4.6, 4.6, 0, FLM); plane('ce', -30, 30, -5.2, 5.2, HC, CEM, flip=True); plane('bed', -30, 30, 4.6, 14, -1.1, FLM); plane('bed2', -30, 30, -14, -4.6, -1.1, FLM)
WALM = surf('wall', None, (.5, .5, .5))
def panel(x, z, y=HC, pw=15.): lampo(1, np.array((x - .6, y - .004, z - .15)), np.array(X, float), np.array(Z, float), 1.2, .30, pw)
[panel(x, z, HC, 13.) for x in range(-12, 13, 3) for z in (-2.4, 2.4)]; BG.inputs[0].default_value = (1, 1, 1, 1)
exec(RM[RM.index('def only(k)'):RM.index('exec(open(os.path.join(HERE')])
w_ = open(os.path.join(HERE, 'roomsw.py'), encoding='utf8').read().replace('light_rooms', 'light_vend').replace('roomsE', 'vendE').replace("'rooms.bin'", "'vend.bin'").replace("'rooms.json'", "'vendm.json'").replace('envr%d', 'envvend%d').replace("sh|isle", "sh|va").replace('-.2, 1.6, 3.75', '0, 1.6, 3.6')
w_ = w_.replace("for k in (1, 2):\n        only(k);", "for k in (0, 1, 2):\n        BG.inputs[1].default_value = float(k == 0); only(k);").replace("CAP = [1e-3] +", "CAP = []+").replace("for k in (1, 2)];", "for k in (0, 1, 2)];", 1)
if os.environ.get('ONE'): w_ = w_ # kept for trials
exec(w_)
