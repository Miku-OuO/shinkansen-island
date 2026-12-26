# Parts of the inside of a Shinkansen station (stairs, escalators, lifts, ticket gates, shops), modelled here and baked with Blender:
#   python hall.py OUTDIR           writes hall.glb, hall.webp and the three repeating pictures tile.webp, wall.webp, ceil.webp
#   FAST=1 python hall.py OUTDIR    no baked shade, for a quick look
# Units are metres. The paints, the packing and the baking are kit.py's own (read from that file, so there is one copy).
# Things on a slope (steps, balustrades) are made level here; the page leans them. Shapes and sizes were read off station plans and
# photos (see README); nothing was copied from them. No company marks, no brands: shops and signs are invented or plain.
import os
_k = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kit.py'), encoding='utf8').read(); _s = lambda a, b=None: _k[_k.index(a):_k.index(b) if b else None]
exec(_s('import sys', '# the canopy, one bay')); BEAM2 = solid((150, 149, 142), 9)
BLK = solid((28, 29, 32), 4); PANEL = solid((226, 225, 219), 5, .06); STONE = solid((150, 146, 140), 14, .1); BLUE = solid((30, 74, 150), 4); CREAM = solid((236, 230, 214), 5)
X2 = [ID, MX]; Z2 = [ID, MZ]

# ---------- stairs ----------
def tread(d, W, H, u): # x along the step (1 m), y from its front edge back
    q = np.random.RandomState(2); d.rectangle([0, 0, W, H], fill=(150, 147, 141)); [d.point((q.randint(W), q.randint(H)), fill=[(120, 117, 112), (176, 173, 166)][q.randint(2)]) for _ in range(int(W * H / 14))]
    d.rectangle([0, H - .062 * u, W, H - .044 * u], fill=(84, 82, 80)); d.rectangle([0, H - .044 * u, W, H], fill=(214, 164, 46)); [d.line([0, H - (.012 + i * .012) * u, W, H - (.012 + i * .012) * u], fill=(150, 108, 24), width=2) for i in range(2)]
o = obj('step', 150); o.part([q4((-.5, 0, .3), (.5, 0, .3), (.5, 0, 0), (-.5, 0, 0), draw(tread)), q4((-.5, -.16, .3), (.5, -.16, .3), (.5, 0, .3), (-.5, 0, .3), solid((132, 129, 123), 10, .25))]) # going down toward +z, 1 m wide
o = obj('hcap', 60); o.part([*box(-.02, .02, .60, .90, 0, .105, INOX, 'b', 40)]) # where the two rails end: a plate back to the wall
o = obj('hrail', 60); T = [(.022 * math.cos(a), .022 * math.sin(a)) for a in (math.pi / 3 * i for i in range(6))] # two round rails on brackets, 1 m long, the wall is at z = 0
for y in (.86, .64): o.part([q4((0, y + T[i - 1][1], .07 + T[i - 1][0]), (1, y + T[i - 1][1], .07 + T[i - 1][0]), (1, y + T[i][1], .07 + T[i][0]), (0, y + T[i][1], .07 + T[i][0]), INOX, 40) for i in range(6)])
o.part(box(.48, .52, y - .06, .62, 0, .05, INOX, 'b', 40))

# ---------- escalator, 1 m between the balustrades. x runs along it, z across ----------
def esct(d, W, H, u): # a tread seen from above, x across it
    d.rectangle([0, 0, W, H], fill=(116, 119, 122)); n = int(W / u / .016); [d.rectangle([i * W / n, 0, (i + .5) * W / n, H], fill=(64, 66, 70)) for i in range(n)]
    b = .045 * u; d.rectangle([0, 0, W, b], fill=(228, 182, 40)); d.rectangle([0, H - b, W, H], fill=(228, 182, 40)); d.rectangle([0, 0, b, H], fill=(228, 182, 40)); d.rectangle([W - b, 0, W, H], fill=(228, 182, 40))
o = obj('est', 110); o.part([q4((.4, 0, .5), (.4, 0, -.5), (0, 0, -.5), (0, 0, .5), draw(esct)), q4((.4, -.24, .5), (.4, -.24, -.5), (.4, 0, -.5), (.4, 0, .5), draw(lambda d, W, H, u: (d.rectangle([0, 0, W, H], fill=(70, 72, 76)), [d.rectangle([i * W / 60, 0, (i + .5) * W / 60, H], fill=(112, 115, 118)) for i in range(60)])))]) # one step, going down toward +x
BAL = steel((), (188, 190, 190)); DECK = steel((), (168, 171, 173)); PNL = solid((222, 226, 226), 3); FLAT = solid((214, 218, 218), 3)
o = obj('bal', 70); o.part([*box(0, 1, -.34, .10, .5, .77, DECK, 'lru', 50), *box(0, 1, .10, .82, .585, .605, PNL, 'lrtu', 36), *box(0, 1, .80, .84, .57, .62, INOX, 'lrt', 40), *box(0, 1, .84, .92, .545, .645, BLK, 'lru', 50)], Z2) # one metre of balustrade: low deck, thin panel, rubber rail
o = obj('bale', 70); N_ = 10; A = [math.pi / 2 + math.pi * i / N_ for i in range(N_ + 1)]; ring = lambda r: [(r * math.cos(a), .46 + r * math.sin(a)) for a in A]; P_, PI_ = ring(.46), ring(.37) # its round end, at x = 0, sticking out toward -x: the panel, the rail round it, the deck's end
o.part([q4((P_[i + 1][0], P_[i + 1][1], .545), (P_[i][0], P_[i][1], .545), (P_[i][0], P_[i][1], .645), (P_[i + 1][0], P_[i + 1][1], .645), BLK, 40) for i in range(N_)]
  + [q4((P_[i][0], P_[i][1], .645), (PI_[i][0], PI_[i][1], .645), (PI_[i + 1][0], PI_[i + 1][1], .645), (P_[i + 1][0], P_[i + 1][1], .645), BLK, 40) for i in range(N_)][:0]
  + [q4((P_[i + 1][0], P_[i + 1][1], .645), (P_[i][0], P_[i][1], .645), (PI_[i][0], PI_[i][1], .645), (PI_[i + 1][0], PI_[i + 1][1], .645), BLK, 40) for i in range(N_)]
  + [q4((P_[i][0], P_[i][1], .545), (P_[i + 1][0], P_[i + 1][1], .545), (PI_[i + 1][0], PI_[i + 1][1], .545), (PI_[i][0], PI_[i][1], .545), BLK, 40) for i in range(N_)]
  + [q4((PI_[i + 1][0], PI_[i + 1][1], .605), (0, PI_[i + 1][1], .605), (0, PI_[i][1], .605), (PI_[i][0], PI_[i][1], .605), FLAT, 40) for i in range(N_)] + [q4((0, PI_[i + 1][1], .585), (PI_[i + 1][0], PI_[i + 1][1], .585), (PI_[i][0], PI_[i][1], .585), (0, PI_[i][1], .585), FLAT, 40) for i in range(N_)]
  + [*box(-.40, 0, 0, .10, .5, .77, DECK, 'ur', 50)], Z2)
o = obj('wcap', 60); o.part([*box(0, 1, -.03, .03, -.05, .05, INOX, 'lr', 50)]) # the capping of a low wall, 1 m
o = obj('comb', 90); o.part([q4((-1.1, .006, .5), (0, .006, .5), (0, .006, -.5), (-1.1, .006, -.5), draw(lambda d, W, H, u: (d.rectangle([0, 0, W, H], fill=(150, 153, 155)), [d.line([x, 0, x, H], fill=(128, 131, 134), width=3) for x in range(0, W, max(4, int(.03 * u)))], d.rectangle([W - .05 * u, 0, W, H], fill=(226, 180, 40)))))]) # plate where the steps go under; the steps start at x = 0

# round the opening on the platform
o = obj('par', 60); o.part([*box(0, 1, 0, 1.12, -.05, .05, PANEL, 'lru', 50), *box(0, 1, 1.12, 1.18, -.04, .04, INOX, 'lru', 40), *box(0, 1, 0, .12, .05, .056, STONE, 'lrub', 40), *box(0, 1, 0, .12, -.056, -.05, STONE, 'lruf', 40)]); o.part(box(0, 0.001, 0, 1.18, -.05, .05, INOX, 'rtufb', 40), [ID, mv(1)]); o.parts[-1] = (box(-.002, .002, 0, 1.18, -.05, .05, INOX, 'tufb', 40), [ID, mv(1)])
o = obj('post', 60); o.part(cbox(-.07, .07, 0, 3.1, -.07, .07, .02, PANEL, 'u', 40))
o = obj('sbox', 40); o.part([*box(-.5, .5, -.23, .23, -.08, .08, solid((40, 42, 47), 4), '', 30)]) # a sign's box, 1 m long; the writing is drawn by the page

# ---------- lift ----------
GLS = draw(lambda d, W, H, u: (d.rectangle([0, 0, W, H], fill=(206, 208, 206)), d.rectangle([W * .22, H * .12, W * .78, H * .86], fill=(96, 118, 130)), d.polygon([(W * .22, H * .5), (W * .78, H * .2), (W * .78, H * .3), (W * .22, H * .6)], fill=(128, 150, 160))))
o = obj('lift', 60); LW, LD, LH = 1.15, 1.2, 2.75 # the shaft's box on one floor; the door is on +z, .9 m to each side of its middle is wall beside a 1 m opening
o.part([*box(-LW, LW, 0, LH, -LD, LD, PANEL, 'uf', 40), q4((-LW, 0, LD), (-.5, 0, LD), (-.5, LH, LD), (-LW, LH, LD), INOX, 60), q4((.5, 0, LD), (LW, 0, LD), (LW, LH, LD), (.5, LH, LD), INOX, 60), q4((-.5, 2.1, LD), (.5, 2.1, LD), (.5, LH, LD), (-.5, LH, LD), INOX, 60), q4((-.5, 0, LD), (-.5, 0, LD - .14), (-.5, 2.1, LD - .14), (-.5, 2.1, LD), INOX, 60), q4((.5, 0, LD - .14), (.5, 0, LD), (.5, 2.1, LD), (.5, 2.1, LD - .14), INOX, 60)])
o.part([*box(.72, .86, .95, 1.25, LD, LD + .02, draw(lambda d, W, H, u: (d.rectangle([0, 0, W, H], fill=(60, 63, 68)), d.ellipse([W * .25, H * .12, W * .75, H * .42], fill=(250, 214, 120)), d.ellipse([W * .25, H * .55, W * .75, H * .85], fill=(236, 238, 238)))), 'b', 160)])
o = obj('liftd', 90); o.part([q4((-.25, 0, .02), (.25, 0, .02), (.25, 2.1, .02), (-.25, 2.1, .02), GLS), q4((.25, 0, -.02), (-.25, 0, -.02), (-.25, 2.1, -.02), (.25, 2.1, -.02), GLS)])
o = obj('cab', 60); cw, cd = .85, .95 # the cabin seen from inside, open on +z
def inw(*a, **k): return [([q[1], q[0], q[3], q[2]], p, d) for q, p, d in box(*a, **k)]
o.part(inw(-cw, cw, 0, 2.35, -cd, cd, steel((), (196, 196, 192)), 'f', 50, t=solid((250, 250, 246), 2), u=solid((120, 118, 114), 12))); o.part(box(-cw + .02, cw - .02, .84, .9, -cd + .02, -cd + .07, INOX, 'b', 40))
o.part([q4((-cw + .01, 1.0, -.2), (-cw + .01, 1.0, .2), (-cw + .01, 1.4, .2), (-cw + .01, 1.4, -.2), draw(lambda d, W, H, u: (d.rectangle([0, 0, W, H], fill=(70, 73, 78)), [d.ellipse([W * (.2 + .32 * i), H * .3, W * (.2 + .32 * i) + W * .2, H * .3 + W * .2], fill=(250, 226, 160)) for i in range(2)])), 120)][::-1])
o.parts[-1] = ([([q[1], q[0], q[3], q[2]], p, d) for q, p, d in o.parts[-1][0]], [ID])

# ---------- ticket gate: one cabinet. You pass along z, the lanes lie side by side along x ----------
def gtop(d, W, H, u): # x across, y along
    d.rectangle([0, 0, W, H], fill=(196, 199, 200)); d.rectangle([0, 0, W, .05 * u], fill=(120, 124, 128)); d.rounded_rectangle([W * .12, H * .72, W * .88, H * .90], .02 * u, fill=(36, 92, 176)); d.rectangle([W * .24, H * .765, W * .76, H * .855], outline=(236, 242, 250), width=int(.008 * u)); d.rectangle([W * .3, H * .60, W * .7, H * .625], fill=(30, 32, 36)); d.rectangle([W * .18, H * .40, W * .82, H * .52], fill=(22, 26, 30)); d.rectangle([W * .24, H * .43, W * .7, H * .455], fill=(120, 230, 150)); d.rectangle([W * .3, H * .1, W * .7, H * .125], fill=(30, 32, 36))
def gfr(ok):
    def f(d, W, H, u):
        d.rectangle([0, 0, W, H], fill=(60, 63, 68)); d.rectangle([W * .1, H * .06, W * .9, H * .34], fill=(16, 18, 20)); c = (W * .5, H * .20); r = W * .24
        if ok: d.polygon([(c[0], c[1] - r), (c[0] + r, c[1]), (c[0] - r, c[1])], fill=(70, 230, 120)); d.rectangle([c[0] - r * .4, c[1], c[0] + r * .4, c[1] + r], fill=(70, 230, 120))
        else: d.rectangle([c[0] - r, c[1] - r * .3, c[0] + r, c[1] + r * .3], fill=(240, 60, 50))
        d.rectangle([W * .32, H * .44, W * .68, H * .47], fill=(12, 12, 14))
    return f
o = obj('gate', 110); o.part([*box(-.14, .14, 0, 1.0, -.95, .95, steel((.3, 1.6), (190, 192, 192)), 'utfb', 80), q4((-.14, 1.0, .95), (.14, 1.0, .95), (.14, 1.0, -.95), (-.14, 1.0, -.95), draw(gtop)), q4((-.14, 0, .95), (.14, 0, .95), (.14, 1.0, .95), (-.14, 1.0, .95), draw(gfr(1)), 160), q4((.14, 0, -.95), (-.14, 0, -.95), (-.14, 1.0, -.95), (.14, 1.0, -.95), draw(gfr(1)), 160), *box(-.145, .145, 0, .1, -.955, .955, DARK, 'ut', 30)]); o.part([*box(-.142, .142, .62, .72, -.5, .5, BLUE, 'utfb', 50)])
o = obj('flap', 110); PINK = draw(lambda d, W, H, u: (d.rectangle([0, 0, W, H], fill=(236, 120, 104)), d.rounded_rectangle([W * .14, H * .2, W * .86, H * .8], .02 * u, outline=(255, 235, 230), width=int(.012 * u)))); o.part([q4((0, .42, .012), (.27, .42, .012), (.27, .84, .012), (0, .84, .012), PINK), q4((.27, .42, -.012), (0, .42, -.012), (0, .84, -.012), (.27, .84, -.012), PINK)]) # hangs on x = 0, shut across the lane
def office(d, W, H, u):
    d.rectangle([0, 0, W, H], fill=(222, 221, 215)); d.rectangle([0, H * .62, W, H], fill=(196, 194, 186)); d.rectangle([W * .05, H * .10, W * .95, H * .60], fill=(238, 226, 190)); d.rectangle([W * .05, H * .40, W * .95, H * .60], fill=(196, 180, 150)); q = np.random.RandomState(8)
    for i in range(7): x = W * (.09 + i * .125); d.rectangle([x, H * .13, x + W * .09, H * .22], fill=(248, 248, 244)); d.rectangle([x + 4, H * .15, x + W * .06, H * .16], fill=(70, 90, 140))
    for i in range(3): x = W * (.12 + i * .3); d.rounded_rectangle([x, H * .30, x + W * .12, H * .41], 6, fill=(34, 38, 44)); d.rectangle([x + 6, H * .315, x + W * .11, H * .385], fill=(120, 170, 220))
    for x in (.05, .35, .65, .95): d.rectangle([W * x - .02 * u, H * .10, W * x + .02 * u, H * .60], fill=(150, 153, 154))
    d.rectangle([0, H * .60, W, H * .635], fill=(120, 96, 70))
o = obj('office', 70); o.part([*box(-1.5, 1.5, 0, 2.6, -1.2, 1.2, PANEL, 'ufb', 24), q4((-1.5, 0, 1.2), (1.5, 0, 1.2), (1.5, 2.6, 1.2), (-1.5, 2.6, 1.2), draw(office), 90)]); o.part([q4((1.5, 0, -1.2), (-1.5, 0, -1.2), (-1.5, 2.6, -1.2), (1.5, 2.6, -1.2), draw(office), 60), *box(-1.4, 1.4, .98, 1.02, 1.2, 1.42, solid((120, 96, 70), 6), 'b', 40)])

# ---------- in the hall ----------
def tvm(c):
    def f(d, W, H, u):
        d.rectangle([0, 0, W, H], fill=(214, 216, 214)); d.rectangle([W * .04, H * .02, W * .96, H * .16], fill=c); d.rectangle([W * .10, H * .06, W * .62, H * .085], fill=(250, 250, 250)); d.rectangle([W * .10, H * .105, W * .45, H * .12], fill=(235, 240, 250)); d.rounded_rectangle([W * .12, H * .30, W * .74, H * .52], .01 * u, fill=(24, 30, 40)); d.rectangle([W * .15, H * .315, W * .71, H * .505], fill=(196, 222, 246))
        for i in range(3):
            for j in range(3): d.rounded_rectangle([W * (.17 + j * .18), H * (.345 + i * .052), W * (.17 + j * .18) + W * .15, H * (.345 + i * .052) + H * .038], 4, fill=[(250, 250, 250), (255, 214, 120), (150, 200, 150)][(i + j) % 3])
        d.rectangle([W * .80, H * .32, W * .93, H * .34], fill=(20, 22, 24)); d.rectangle([W * .80, H * .38, W * .93, H * .40], fill=(20, 22, 24)); d.ellipse([W * .83, H * .44, W * .90, H * .47], fill=(40, 42, 46)); d.rounded_rectangle([W * .30, H * .58, W * .70, H * .66], 6, fill=(46, 48, 52)); d.rectangle([0, H * .93, W, H], fill=(90, 92, 94))
    return f
o = obj('tvm', 40); o.part([*box(-.5, .5, 0, 2.05, 0, .32, PANEL, 'ufb', 24), q4((-.5, 0, .32), (.5, 0, .32), (.5, 2.05, .32), (-.5, 2.05, .32), draw(tvm((30, 84, 170))), 150)])
o = obj('tvm2', 40); o.part([*box(-.5, .5, 0, 2.05, 0, .32, PANEL, 'ufb', 24), q4((-.5, 0, .32), (.5, 0, .32), (.5, 2.05, .32), (-.5, 2.05, .32), draw(tvm((40, 130, 84))), 150)])
def lockers(d, W, H, u):
    q = np.random.RandomState(5); d.rectangle([0, 0, W, H], fill=(120, 122, 124)); n = 5; ys = [0, .24, .48, .72, 1.0]
    for i in range(n):
        for r in range(4):
            x0, x1, y0, y1 = W * i / n + 3, W * (i + 1) / n - 3, H * ys[r] + 3, H * ys[r + 1] - 3; d.rectangle([x0, y0, x1, y1], fill=[(232, 226, 206), (240, 236, 222)][(i + r) % 2]); d.rectangle([x1 - W * .045, y0 + H * .03, x1 - W * .012, y0 + H * .09], fill=(60, 62, 66)); d.ellipse([x1 - W * .038, y0 + H * .04, x1 - W * .02, y0 + H * .06], fill=(230, 60, 50) if q.rand() < .55 else (80, 200, 110)); d.rectangle([x0 + W * .015, y0 + H * .03, x0 + W * .06, y0 + H * .055], fill=(40, 70, 130))
o = obj('lock', 40); o.part([*box(-1.0, 1.0, 0, 1.95, 0, .62, solid((150, 152, 153), 5), 'ufb', 24), q4((-1.0, 0, .62), (1.0, 0, .62), (1.0, 1.95, .62), (-1.0, 1.95, .62), draw(lockers), 110)])
WOOD = solid((196, 164, 122), 8); FLR = solid((206, 200, 190), 8)
def shop(name, band, boxes, tone): # 5 m wide, 3.4 m deep, open to the front (z = 0); goods on the back and side walls and on tables
    o = obj(name, 60); L, D_, H = 2.5, 3.4, 2.75
    o.part([q4((-L, 0, -D_), (L, 0, -D_), (L, H, -D_), (-L, H, -D_), draw(goods(5, tone)), 84), q4((-L, 0, 0), (-L, 0, -D_), (-L, H, -D_), (-L, H, 0), draw(goods(5, tone)), 60), q4((L, 0, -D_), (L, 0, 0), (L, H, 0), (L, H, -D_), draw(goods(5, tone)), 60), q4((-L, .004, 0), (L, .004, 0), (L, .004, -D_), (-L, .004, -D_), FLR, 30), q4((-L, H, -D_), (L, H, -D_), (L, H, 0), (-L, H, 0), solid((246, 244, 236), 3), 16)])
    o.part([*box(-L - .06, L + .06, H - .05, H + .4, -.05, .08, band, '', 26), *box(-L - .06, -L, 0, H, -.05, .08, band, 'ut', 20), *box(L, L + .06, 0, H, -.05, .08, band, 'ut', 20)])
    for x, z, w, d, h in boxes: o.part([*box(x - w / 2, x + w / 2, 0, h, z - d / 2, z + d / 2, WOOD, 'ut', 40), q4((x - w / 2, h, z + d / 2), (x + w / 2, h, z + d / 2), (x + w / 2, h, z - d / 2), (x - w / 2, h, z - d / 2), draw(goodsT), 120), *box(x - w / 2 + .05, x + w / 2 - .05, h, h + .17, z - .13, z + .13, draw(goods(1, tone)), 'u', 110)])
    return o
def goodsT(d, W, H, u): # boxes of sweets lying on a table
    q = np.random.RandomState(int(W + H)); d.rectangle([0, 0, W, H], fill=(236, 226, 206)); y = .02 * u
    while y < H - .1 * u:
        x = .02 * u; h = q.uniform(.13, .2) * u
        while x < W - .1 * u:
            w = q.uniform(.14, .26) * u; c = CANS[q.randint(len(CANS))]; [d.rectangle([x, y, x + w * .95, y + h * .92], fill=c), d.rectangle([x + w * .12, y + h * .18, x + w * .83, y + h * .6], fill=(246, 242, 232)), d.rectangle([x + w * .2, y + h * .3, x + w * .7, y + h * .4], fill=(90, 60, 50))]; x += w
        y += h
shop('shop', solid((120, 40, 44), 4), [(-1.3, -1.3, 1.5, .8, .85), (1.2, -1.3, 1.4, .8, .85), (0, -2.45, 2.2, .7, .9)], (214, 196, 168))
shop('conv', solid((34, 110, 84), 4), [(-1.4, -1.6, .8, 2.0, 1.25), (0, -1.6, .8, 2.0, 1.25), (1.5, -.9, 1.5, .6, .98)], (226, 228, 226))
def cafe(d, W, H, u):
    d.rectangle([0, 0, W, H], fill=(64, 46, 38)); d.rectangle([W * .02, H * .06, W * .62, H * .80], fill=(250, 214, 150)); d.rectangle([W * .66, H * .06, W * .98, H * .97], fill=(245, 208, 144)); q = np.random.RandomState(6)
    for i in range(4): x = W * (.08 + i * .14); d.line([x, H * .06, x, H * .2], fill=(60, 44, 36), width=3); d.pieslice([x - .12 * u, H * .17, x + .12 * u, H * .17 + .22 * u], 180, 360, fill=(40, 32, 30)); d.ellipse([x - .05 * u, H * .2, x + .05 * u, H * .24], fill=(255, 246, 214))
    d.rectangle([W * .02, H * .62, W * .62, H * .80], fill=(150, 104, 66)); [d.rectangle([W * (.05 + i * .11), H * .53, W * (.05 + i * .11) + .16 * u, H * .62], fill=(110, 74, 50)) for i in range(5)]
    d.rectangle([W * .70, H * .14, W * .94, H * .34], fill=(40, 48, 44)); [d.rectangle([W * .715, H * (.16 + i * .035), W * (.80 + .1 * q.rand()), H * (.172 + i * .035)], fill=(236, 232, 214)) for i in range(5)]
    for x in (.02, .22, .42, .62, .66, .98): d.rectangle([W * x - .03 * u, 0, W * x + .03 * u, H], fill=(46, 34, 30))
o = obj('cafe', 60); o.part([q4((-2.5, 0, 0), (2.5, 0, 0), (2.5, 2.75, 0), (-2.5, 2.75, 0), draw(cafe), 90), *box(-2.56, 2.56, 2.7, 3.15, -.05, .08, solid((70, 48, 38), 4), 'b', 26)])
o = obj('pil', 50); o.part([*cbox(-.42, .42, 0, 1.2, -.42, .42, .05, STONE, 'ut', 46), *cbox(-.42, .42, 1.2, 3.2, -.42, .42, .05, PANEL, 'ut', 30), *cbox(-.43, .43, 1.18, 1.24, -.43, .43, .05, INOX, 'u', 30)])
def dial(d, W, H, u):
    d.rectangle([0, 0, W, H], fill=(206, 209, 211)); r = min(W, H) * .44; c = (W / 2, H / 2); d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=(250, 250, 248), outline=(90, 94, 98), width=int(r * .06))
    for i in range(12): a = i * math.pi / 6; k = .78 if i % 3 else .66; d.line([c[0] + r * k * math.cos(a), c[1] + r * k * math.sin(a), c[0] + r * .9 * math.cos(a), c[1] + r * .9 * math.sin(a)], fill=(40, 42, 46), width=int(r * (.03 if i % 3 else .06)))
SIL = steel((), (198, 202, 206)); o = obj('clock', 60); o.part([*cbox(-.55, .55, 0, .35, -.55, .55, .12, STONE, 'u', 40), *cbox(-.2, .2, .35, 2.3, -.2, .2, .08, SIL, 'ut', 50), *cbox(-.52, .52, 2.3, 3.0, -.52, .52, .06, SIL, 'fbrl', 40)]); o.part([q4((-.46, 2.3, .52), (.46, 2.3, .52), (.46, 3.0, .52), (-.46, 3.0, .52), draw(dial), 160)], [ID, RT, (lambda p: (p[2], p[1], -p[0]), False), (lambda p: (-p[2], p[1], p[0]), False)])
o = obj('adoor', 40); o.part([*box(-2.0, 2.0, 2.35, 2.75, -.12, .12, INOX, '', 24), *box(-2.0, -1.9, 0, 2.35, -.06, .06, INOX, 'ut', 24), *box(1.9, 2.0, 0, 2.35, -.06, .06, INOX, 'ut', 24), *box(-1.03, -.97, 0, 2.35, -.04, .04, INOX, 'ut', 24), *box(.97, 1.03, 0, 2.35, -.04, .04, INOX, 'ut', 24), *box(-.02, .02, 0, 2.35, -.03, .03, INOX, 'ut', 24), *box(-1.9, 1.9, 0, .1, -.04, .04, INOX, 'ulr', 20)])
o = obj('adoorG'); o.plain = True; o.part([q4((-1.9, .1, 0), (1.9, .1, 0), (1.9, 2.35, 0), (-1.9, 2.35, 0), None), q4((1.9, .1, -.002), (-1.9, .1, -.002), (-1.9, 2.35, -.002), (1.9, 2.35, -.002), None)])
def view(v): # invented travel posters: a mountain, the sea, a town at night
    def f(d, W, H, u):
        d.rectangle([0, 0, W, H], fill=(232, 234, 234)); m = .05 * u; S_ = [((120, 176, 220), (226, 236, 240)), ((250, 190, 140), (252, 232, 200)), ((26, 34, 74), (92, 70, 120))][v]
        for y in range(int(m), int(H * .8)): k = y / (H * .8); d.line([m, y, W - m, y], fill=tuple(int(a + (b - a) * k) for a, b in zip(*S_)))
        q = np.random.RandomState(v + 3)
        if v == 0: d.polygon([(m, H * .8), (W * .22, H * .5), (W * .46, H * .2), (W * .54, H * .2), (W * .78, H * .5), (W - m, H * .8)], fill=(74, 100, 140)); d.polygon([(W * .36, H * .33), (W * .46, H * .2), (W * .54, H * .2), (W * .64, H * .33), (W * .57, H * .30), (W * .5, H * .36), (W * .43, H * .30)], fill=(248, 250, 252)); d.rectangle([m, H * .68, W - m, H * .8], fill=(70, 120, 80))
        elif v == 1: d.ellipse([W * .38, H * .30, W * .62, H * .30 + W * .24], fill=(255, 244, 214)); d.rectangle([m, H * .52, W - m, H * .8], fill=(60, 120, 160)); [d.line([W * (.1 + .8 * q.rand()), H * (.54 + .02 * i), W * (.1 + .8 * q.rand()), H * (.54 + .02 * i)], fill=(150, 196, 214), width=3) for i in range(12)]; d.polygon([(m, H * .56), (W * .3, H * .46), (W * .44, H * .56)], fill=(50, 86, 70))
        else:
            for i in range(12): x = m + i * (W - 2 * m) / 12; h = H * q.uniform(.2, .5); d.rectangle([x, H * .8 - h, x + (W - 2 * m) / 12 - 2, H * .8], fill=(20, 24, 48)); [d.rectangle([x + 6 + 14 * a, H * .8 - h + 10 + b * 18, x + 12 + 14 * a, H * .8 - h + 18 + b * 18], fill=(255, 214, 130)) for a in range(3) for b in range(int(h / 18) - 1) if q.rand() < .5]
        d.rectangle([m, H * .84, W * .7, H * .875], fill=(40, 44, 52)); d.rectangle([m, H * .905, W * .5, H * .925], fill=(140, 144, 150))
    return f
for i in range(3): o = obj('post' + 'er' + str(i), 90); o.part([*box(-.56, .56, 0, 1.6, 0, .035, solid((60, 62, 66), 4), 'b', 30), q4((-.52, .04, .037), (.52, .04, .037), (.52, 1.56, .037), (-.52, 1.56, .037), draw(view(i)))])
o = obj('sofa', 60); SE = solid((74, 96, 128), 8); o.part([*box(-1.2, 1.2, .12, .42, -.3, .3, SE, 'u', 40), *box(-1.2, 1.2, .42, .85, -.3, -.18, SE, 'u', 40), *box(-1.1, 1.1, 0, .12, -.22, .22, DARK, 'tu', 20)])
o = obj('lamp'); o.plain = True; o.part([q4((-.6, 0, -.09), (.6, 0, -.09), (.6, 0, .09), (-.6, 0, .09), None)]) # a strip of light in the ceiling, seen from below
def wc(d, W, H, u):
    d.rectangle([0, 0, W, H], fill=(238, 238, 234))
    for x, c in ((.3, (40, 90, 170)), (.7, (214, 60, 70))):
        cx = W * x; d.ellipse([cx - .07 * u, H * .3, cx + .07 * u, H * .3 + .14 * u], fill=c); d.polygon([(cx - .12 * u, H * .3 + .17 * u), (cx + .12 * u, H * .3 + .17 * u), (cx + (.06 if c[0] < 99 else .15) * u, H * .3 + .5 * u), (cx - (.06 if c[0] < 99 else .15) * u, H * .3 + .5 * u)], fill=c)
o = obj('wc', 50); o.part([*box(-1.6, 1.6, 0, 2.6, 0, .1, PANEL, 'ub', 30, f=draw(lambda d, W, H, u: (d.rectangle([0, 0, W, H], fill=(224, 222, 214)), d.rectangle([W * .08, H * .16, W * .36, H], fill=(70, 74, 80)), d.rectangle([W * .64, H * .16, W * .92, H], fill=(70, 74, 80)))))]); o.part([q4((-.4, 1.1, .104), (.4, 1.1, .104), (.4, 1.9, .104), (-.4, 1.9, .104), draw(wc), 130)])

for o in OBJ: o.den *= 1.5; o.parts = [([(P, p, d and d * 1.5) for P, p, d in Q], C) for Q, C in o.parts] # there is room in the picture
_b = _s('# ---------- lay the faces out', '# the far canopy'); _f = "if not o.name.startswith('h')"; assert _f in _b
exec(_b.replace(_f, "if o.name not in ('step', 'hrail', 'est', 'bal', 'bale', 'sbox', 'liftd', 'cab', 'flap', 'comb')")) # those stand on no floor
for i, (o, pi, qi, w, h, d) in enumerate(RECT): # flat faces made of strips: no shade, or every strip would show
    if o.name == 'bale' and o.parts[pi][0][qi][1] is FLAT: x, y, rot = POS[i]; a, b = (w, h) if rot else (h, w); PIC[y:y + a, x:x + b] = ALB[y:y + a, x:x + b] * .92
exec(_s('# what lies between the pieces').replace("'kit.webp'", "'hall.webp'").replace("'kit.glb'", "'hall.glb'"))

# ---------- floor, walls and ceiling repeat ----------
S2 = 1024; Rn = np.random.RandomState(12)
def speck(c, a): return np.clip(np.ones((S2, S2, 3)) * np.array(c, float) + (Rn.rand(S2, S2, 1) - .5) * a, 0, 255)
def save(a, n, s=512): Image.fromarray(np.clip(a, 0, 255).astype('uint8')).resize((s, s), Image.LANCZOS).save(os.path.join(OUT, n), quality=82, method=6)
a = speck((186, 181, 172), 34); n = 4; w = S2 // n # stone tiles of 60 cm, 2.4 m in all, a darker row now and then
for i in range(n):
    for j in range(n): a[j * w:(j + 1) * w, i * w:(i + 1) * w] *= 1 + (Rn.rand() - .5) * .07
for i in range(n): a[i * w:i * w + 3] *= .74; a[:, i * w:i * w + 3] *= .74
save(a, 'tile.webp')
a = speck((224, 222, 214), 7); w = S2 // 2 # enamel panels 1.2 m wide, 3.2 m high in all: x 2.4 m, y 3.2 m
a *= np.linspace(1.03, .95, S2)[:, None, None]
for i in range(2): a[:, i * w:i * w + 4] *= .62; a[:, i * w + 4:i * w + 7] = np.minimum(255, a[:, i * w + 4:i * w + 7] * 1.06)
for y in (1.0, 2.2): k = int((3.2 - y) / 3.2 * S2); a[k:k + 4] *= .66
k = int((3.2 - .16) / 3.2 * S2); a[k:] = speck((92, 90, 88), 16)[k:]
save(a, 'wall.webp')
a = speck((216, 217, 214), 5); n = 12 # ceiling: long narrow metal panels, 2.4 m
for i in range(n): x = i * S2 // n; a[:, x:x + 5] *= .60; a[:, x + 5:x + 9] *= 1.04
a[:4] *= .7; save(a, 'ceil.webp')
print({f: os.path.getsize(os.path.join(OUT, f)) for f in ('tile.webp', 'wall.webp', 'ceil.webp')})
