# The shops of a Shinkansen station: shelves with goods, chilled cases, counters, a coffee bar, restaurant fronts, the stalls on the platforms,
# waiting room seats and the lit pictures on the walls. Modelled here and baked with Blender, like hall.py:
#   python shop.py OUTDIR           writes shop.glb and shop.webp        (FAST=1: no baked shade)
# Which kind of shop stands where follows the plans and photos named in the README. Every package, poster and pattern is drawn here and
# invented; there is no real brand, logo, mascot or package on any of it. Shop names are written by the page (halls.js).
import os
_k = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kit.py'), encoding='utf8').read(); _s = lambda a, b=None: _k[_k.index(a):_k.index(b) if b else None]
exec(_s('import sys', '# the canopy, one bay'))
BLK = solid((28, 29, 32), 4); PANEL = solid((232, 230, 224), 5, .06); STONE = solid((150, 146, 140), 14, .1); LIT = solid((255, 250, 238), 2); CREAM = solid((240, 234, 218), 5)
def grain(c, s=1): # wood: long soft streaks
    def f(w, h, d):
        q = np.random.RandomState(int(w * 7 + h) % 9999); a = np.ones((h, w, 3)) * np.array(c, float); l = q.randn(h // 2 + 2, 1, 1) * 7; a += np.repeat(l, 2, 0)[:h] * s; b = q.randn(h // 7 + 2, w // 60 + 2, 1) * 5; return a + np.repeat(np.repeat(b, 7, 0), 60, 1)[:h, :w] * s
    return f
WOOD = grain((186, 146, 100)); DWOOD = grain((92, 62, 44)); PALE = grain((214, 184, 142))
RND = np.random.RandomState

# ---------- packages ----------
GIFT = [[(196, 40, 48), (250, 246, 236), (222, 176, 64)], [(92, 52, 110), (240, 226, 240), (222, 186, 90)], [(222, 120, 150), (252, 240, 242), (150, 50, 80)], [(232, 180, 44), (252, 246, 220), (120, 60, 30)], [(52, 96, 74), (238, 240, 222), (214, 180, 90)], [(40, 66, 122), (240, 242, 248), (214, 178, 80)], [(108, 66, 42), (246, 234, 212), (214, 170, 90)], [(244, 240, 228), (170, 44, 40), (60, 54, 48)], [(118, 172, 196), (250, 250, 246), (40, 74, 110)], [(226, 206, 178), (120, 74, 48), (190, 60, 40)]]
def pkg(d, x, y, w, h, st, k): # one wrapped box seen from the front or from above: ground, band, label, a small crest
    a, b, c = GIFT[st % len(GIFT)]; d.rectangle([x, y, x + w - 1, y + h - 1], fill=a); g = max(1, int(min(w, h) * .06))
    if k == 0: d.rectangle([x + w * .56, y, x + w * .80, y + h - 1], fill=b); d.rectangle([x + w * .10, y + h * .22, x + w * .46, y + h * .34], fill=b); d.rectangle([x + w * .10, y + h * .46, x + w * .38, y + h * .52], fill=c); d.ellipse([x + w * .68 - h * .13, y + h * .3, x + w * .68 + h * .13, y + h * .56], fill=c)
    elif k == 1: d.rectangle([x + w * .14, y + h * .16, x + w * .86, y + h * .84], fill=b); d.rectangle([x + w * .24, y + h * .30, x + w * .76, y + h * .42], fill=a); d.rectangle([x + w * .32, y + h * .54, x + w * .68, y + h * .60], fill=c); d.rectangle([x + w * .36, y + h * .68, x + w * .64, y + h * .72], fill=a)
    elif k == 2: d.rectangle([x, y + h * .30, x + w - 1, y + h * .62], fill=b); d.ellipse([x + w * .5 - h * .2, y + h * .26, x + w * .5 + h * .2, y + h * .66], fill=c); [d.line([x + w * t, y + h * .8, x + w * (t + .05), y + h * .72], fill=b, width=g) for t in (.12, .24, .36, .60, .72, .84)]
    else: d.polygon([(x, y), (x + w * .5, y), (x, y + h * .9)], fill=c); d.rectangle([x + w * .42, y + h * .30, x + w * .90, y + h * .46], fill=b); d.rectangle([x + w * .42, y + h * .58, x + w * .78, y + h * .64], fill=b)
    d.rectangle([x, y, x + w - 1, y + h - 1], outline=tuple(int(v * .72) for v in a), width=1)
def stack(st, k, w0, h0): # a wall of equal boxes: w0 by h0 metres each
    def f(d, W, H, u):
        nx, ny = max(1, round(W / u / w0)), max(1, round(H / u / h0)); [pkg(d, W * i / nx, H * j / ny, W / nx, H / ny, st, k) for i in range(nx) for j in range(ny)]
    return draw(f)
def bento(d, x, y, w, h, q): # a lunch box seen from above
    d.rounded_rectangle([x, y, x + w, y + h], w * .05, fill=[(24, 20, 20), (120, 34, 30), (206, 176, 120)][q.randint(3)]); m = min(w, h) * .07; a = x + m; b = y + m; W, H = w - 2 * m, h - 2 * m; s = q.uniform(.40, .52)
    d.rectangle([a, b, a + W * s, b + H], fill=(248, 246, 238)); [d.point((a + q.uniform(0, W * s), b + q.uniform(0, H)), fill=(60, 50, 44)) for _ in range(int(W * H / 60))]; r = H * .1; d.ellipse([a + W * s / 2 - r, b + H / 2 - r, a + W * s / 2 + r, b + H / 2 + r], fill=(196, 40, 60)) if q.rand() < .5 else [d.rectangle([a, b + H * t, a + W * s, b + H * (t + .22)], fill=c) for t, c in ((.08, (226, 120, 76)), (.40, (240, 196, 70)), (.72, (150, 84, 50)))]
    X = a + W * s + m * .5; c = [(236, 190, 60), (230, 126, 82), (142, 84, 48), (92, 142, 62), (196, 60, 46), (244, 220, 170), (112, 66, 90)]
    for i in range(2):
        for j in range(3): p = c[q.randint(len(c))]; w1, h1 = (a + W - X) / 2, H / 3; d.rectangle([X + i * w1, b + j * h1, X + (i + 1) * w1 - m * .4, b + (j + 1) * h1 - m * .4], fill=p); d.ellipse([X + (i + .25) * w1, b + (j + .2) * h1, X + (i + .7) * w1, b + (j + .7) * h1], fill=tuple(min(255, v + 26) for v in p))
def bentos(seed, w0=.24, h0=.17):
    def f(d, W, H, u):
        q = RND(seed); d.rectangle([0, 0, W, H], fill=(232, 232, 228)); nx, ny = max(1, round(W / u / w0)), max(1, round(H / u / h0)); [bento(d, W * (i + .04) / nx, H * (j + .06) / ny, W * .92 / nx, H * .88 / ny, q) for i in range(nx) for j in range(ny)]
    return draw(f)
def sleeves(seed): # lunch boxes on edge or stacked: their coloured paper sleeves
    def f(d, W, H, u):
        q = RND(seed); nx, ny = max(1, round(W / u / .24)), max(1, round(H / u / .05))
        for i in range(nx):
            c = GIFT[q.randint(10)]; [(d.rectangle([W * i / nx, H * j / ny, W * (i + .95) / nx, H * (j + .9) / ny], fill=c[0]), d.rectangle([W * (i + .2) / nx, H * j / ny, W * (i + .6) / nx, H * (j + .9) / ny], fill=c[1])) for j in range(ny)]
    return draw(f)
BOT = [(60, 140, 70), (190, 120, 40), (240, 244, 246), (210, 40, 46), (40, 96, 176), (236, 196, 50), (30, 32, 36), (140, 96, 60), (232, 120, 40)]
def drinks(seed, rows, can=.4): # bottles and cans in lit rows
    def f(d, W, H, u):
        q = RND(seed); d.rectangle([0, 0, W, H], fill=(226, 236, 240)); rh = H / rows
        for r in range(rows):
            y1 = (r + 1) * rh; d.rectangle([0, y1 - .02 * u, W, y1], fill=(190, 196, 200)); [d.rectangle([W * (i + .1) / 6, y1 - .017 * u, W * (i + .7) / 6, y1 - .003 * u], fill=(252, 250, 240)) for i in range(6)]; x = 0; iscan = q.rand() < can; bw = .066 * u
            while x < W - bw * .8:
                n = q.randint(2, 5); c = BOT[q.randint(len(BOT))]; e = BOT[q.randint(len(BOT))]; h = rh * (.52 if iscan else .80)
                for _ in range(n):
                    if x > W - bw * .8: break
                    y0 = y1 - .02 * u - h
                    if iscan: d.rounded_rectangle([x + bw * .06, y0, x + bw * .94, y1 - .02 * u], bw * .12, fill=c); d.rectangle([x + bw * .06, y0, x + bw * .94, y0 + h * .06], fill=(214, 218, 220)); d.rectangle([x + bw * .06, y0 + h * .35, x + bw * .94, y0 + h * .62], fill=e)
                    else: d.rounded_rectangle([x + bw * .08, y0 + h * .2, x + bw * .92, y1 - .02 * u], bw * .2, fill=c); d.rectangle([x + bw * .32, y0, x + bw * .68, y0 + h * .24], fill=e); d.rectangle([x + bw * .08, y0 + h * .42, x + bw * .92, y0 + h * .74], fill=(248, 246, 240)); d.rectangle([x + bw * .2, y0 + h * .5, x + bw * .8, y0 + h * .58], fill=e)
                    x += bw
    return draw(f)
def bags(seed): # bags of snacks hanging in rows
    def f(d, W, H, u):
        q = RND(seed); d.rectangle([0, 0, W, H], fill=(236, 226, 206)); ny = max(1, round(H / u / .27)); nx = max(1, round(W / u / .19))
        for j in range(ny):
            c = None
            for i in range(nx):
                if i % 2 == 0: c = GIFT[q.randint(10)]
                x, y, w, h = W * i / nx, H * j / ny, W / nx, H / ny; d.rounded_rectangle([x + w * .06, y + h * .06, x + w * .94, y + h * .94], w * .08, fill=c[0]); d.rectangle([x + w * .06, y + h * .06, x + w * .94, y + h * .13], fill=c[2]); d.ellipse([x + w * .2, y + h * .42, x + w * .8, y + h * .84], fill=c[1]); d.ellipse([x + w * .32, y + h * .52, x + w * .68, y + h * .76], fill=c[2]); d.rectangle([x + w * .18, y + h * .22, x + w * .82, y + h * .34], fill=c[1])
    return draw(f)
def rolls(seed): # sandwiches, rice balls
    def f(d, W, H, u):
        q = RND(seed); d.rectangle([0, 0, W, H], fill=(236, 240, 240)); ny = max(1, round(H / u / .13)); nx = max(1, round(W / u / .13))
        for j in range(ny):
            for i in range(nx):
                x, y, w, h = W * i / nx, H * j / ny, W / nx, H / ny
                if (i // 3 + j) % 2: d.polygon([(x + w * .08, y + h * .94), (x + w * .5, y + h * .1), (x + w * .92, y + h * .94)], fill=(250, 248, 242)); d.polygon([(x + w * .26, y + h * .94), (x + w * .36, y + h * .5), (x + w * .64, y + h * .5), (x + w * .74, y + h * .94)], fill=(34, 40, 34)); d.rectangle([x + w * .4, y + h * .3, x + w * .6, y + h * .4], fill=BOT[(i // 3) % 9])
                else: d.rectangle([x + w * .08, y + h * .12, x + w * .92, y + h * .92], fill=(250, 244, 226)); d.rectangle([x + w * .08, y + h * .36, x + w * .92, y + h * .48], fill=(122, 176, 84)); d.rectangle([x + w * .08, y + h * .48, x + w * .92, y + h * .58], fill=[(240, 190, 80), (226, 130, 110), (180, 60, 50)][q.randint(3)]); d.rectangle([x + w * .08, y + h * .12, x + w * .92, y + h * .24], fill=(248, 250, 250))
    return draw(f)
def tags(n): return draw(lambda d, W, H, u: (d.rectangle([0, 0, W, H], fill=(224, 208, 180)), [d.rectangle([W * (i + .12) / n, H * .12, W * (i + .62) / n, H * .88], fill=[(252, 250, 242), (250, 226, 90), (252, 250, 242)][i % 3]) for i in range(n)]))
def band(c, w): return draw(lambda d, W, H, u: (d.rectangle([0, 0, W, H], fill=c), [d.rounded_rectangle([W * (i + .5) / w - H * .28, H * .22, W * (i + .5) / w + H * .28, H * .78], H * .08, fill=(255, 252, 244)) for i in range(w)], [d.ellipse([W * (i + .5) / w - H * .12, H * .38, W * (i + .5) / w + H * .12, H * .62], fill=c) for i in range(w)]))

# ---------- shelves for a wall: 1.2 m wide, the wall at z = 0 ----------
M_ = .6
def frame(o, h, dep, wood, lit, back=LIT): # uprights, plinth, back, the lit board on top
    o.part([q4((-M_, .2, .02), (M_, .2, .02), (M_, h, .02), (-M_, h, .02), back, 20), *box(-M_, M_, 0, .2, 0, dep, wood, 'bu', 40), *box(-M_, -M_ + .03, .2, h, 0, dep, wood, 'bu', 26), *box(M_ - .03, M_, .2, h, 0, dep, wood, 'bu', 26), *box(-M_, M_, h, h + .28, 0, dep + .06, wood, 'bt', 26, f=lit)])
def board(o, y, dep, wood, n=6): o.part([*box(-M_ + .03, M_ - .03, y - .03, y, .02, dep, wood, 'blrf', 30), q4((-M_ + .03, y - .05, dep), (M_ - .03, y - .05, dep), (M_ - .03, y + .012, dep), (-M_ + .03, y + .012, dep), tags(n), 130)])
def shelf(name, cols, seed, lit, wood=WOOD): # presents: every kind in its own coloured block, as such shops do it
    o = obj(name, 120); q = RND(seed); frame(o, 2.1, .42, wood, lit); ys = [.2, .62, .98, 1.34, 1.70]; hs = [.34, .28, .28, .28, .30]
    for y, h, dp in zip(ys, hs, (.42, .38, .34, .32, .30)):
        if y > .2: board(o, y, dp, wood)
        x = -M_ + .05
        while x < M_ - .12:
            w = min(q.uniform(.24, .42), M_ - .05 - x); 
            if M_ - .05 - x - w < .12: w = M_ - .05 - x
            st = cols[q.randint(len(cols))]; k = q.randint(4); hh = h * q.uniform(.62, .98); z1 = dp - .03; o.part(box(x + .008, x + w - .008, y, y + hh, .05, z1, stack(st, k, w / max(1, round(w / .15)), .08), 'bulr', 150, t=stack(st, 1, w / max(1, round(w / .15)), .12))); a = solid(tuple(int(v * .8) for v in GIFT[st][0]), 3); o.part(box(x + .008, x + w - .008, y, y + hh, .05, z1, a, 'bufT'.replace('T', 't'), 16)); x += w
shelf('sgA', [0, 3, 7, 6], 3, band((176, 34, 40), 3)); shelf('sgB', [1, 2, 9, 5], 5, band((96, 54, 112), 3)); shelf('sgC', [4, 8, 3, 7], 8, band((46, 92, 72), 3))
o = obj('snack', 120); frame(o, 2.1, .42, WOOD, band((206, 96, 36), 3))
for y, h, dp, s in ((.2, .40, .42, 1), (.66, .38, .38, 2), (1.10, .38, .34, 3), (1.54, .46, .30, 4)):
    if y > .2: board(o, y, dp, WOOD)
    o.part(box(-M_ + .05, M_ - .05, y, y + h, .05, dp - .03, bags(s), 'bulr', 130, t=solid((170, 120, 80), 8)))
o = obj('mags', 120); frame(o, 2.1, .36, WOOD, band((40, 70, 124), 3))
def mag(seed):
    def f(d, W, H, u):
        q = RND(seed); n = 5; d.rectangle([0, 0, W, H], fill=(226, 214, 190))
        for i in range(n): c = GIFT[q.randint(10)]; x = W * i / n; w = W / n; d.rectangle([x + 3, 2, x + w - 3, H], fill=c[1]); d.rectangle([x + 3, 2, x + w - 3, H * .3], fill=c[0]); d.ellipse([x + w * .3, H * .38, x + w * .7, H * .7], fill=c[2]); [d.rectangle([x + w * .15, H * t, x + w * .7, H * (t + .03)], fill=c[0]) for t in (.76, .84)]
    return draw(f)
for i, y in enumerate((.2, .58, .96, 1.34, 1.72)): z = .34 - .05 * i; o.part([q4((-M_ + .04, y, z), (M_ - .04, y, z), (M_ - .04, y + .34, z - .1), (-M_ + .04, y + .34, z - .1), mag(20 + i), 130), q4((-M_ + .04, y + .34, z - .1), (M_ - .04, y + .34, z - .1), (M_ - .04, y + .34, z - .16), (-M_ + .04, y + .34, z - .16), solid((190, 160, 120), 4), 20), *box(-M_ + .03, M_ - .03, y - .02, y + .06, z, z + .015, WOOD, 'b', 30)])
# drinks behind glass doors
STL = solid((196, 200, 203), 4); o = obj('fridge', 110)
def doors(d, W, H, u):
    drinks(11, 5)(int(W), int(H), u) if False else None
def fr(w, h, u):
    a = drinks(11, 5)(w, h, u); m = max(2, int(.035 * u)); a[:, :m] = 178; a[:, -m:] = 178; a[:m] = 178; a[-m:] = 178; a[:, w // 2 - m:w // 2 + m] = 178; H = int(h * .35); a[H:H + int(h * .22), w // 2 - int(.075 * u):w // 2 - int(.05 * u)] = 70; a[H:H + int(h * .22), w // 2 + int(.05 * u):w // 2 + int(.075 * u)] = 70
    yy, xx = np.mgrid[0:h, 0:w]; s = ((xx * 1.0 / w + yy * .5 / h) % .5); a[(s > .1) & (s < .16)] = a[(s > .1) & (s < .16)] * .82 + 45; return a
o.part([*box(-M_, M_, 0, .16, 0, .56, DARK, 'bu', 30), *box(-M_, M_, .16, 2.02, 0, .56, STL, 'bufl'.replace('l', ''), 24), q4((-M_, .16, .56), (M_, .16, .56), (M_, 2.02, .56), (-M_, 2.02, .56), fr, 190), *box(-M_, M_, 2.02, 2.38, 0, .60, WOOD, 'bt', 26, f=band((34, 92, 150), 3))])
# lunch boxes in an open chilled case, low, with a lit shelf over it
o = obj('case', 120); o.part([*box(-M_, M_, 0, .52, 0, .86, WOOD, 'bu', 50), *box(-M_, M_, .52, .60, .80, .86, STL, 'bu', 40), q4((-M_, .56, .80), (M_, .56, .80), (M_, .70, .42), (-M_, .70, .42), bentos(1), 210), *box(-M_, M_, .70, .96, .36, .42, STL, 'bulrt', 40, f=sleeves(4)), q4((-M_, .96, .42), (M_, .96, .42), (M_, 1.06, .10), (-M_, 1.06, .10), bentos(2), 210), q4((-M_, 1.06, .10), (M_, 1.06, .10), (M_, 2.1, .02), (-M_, 2.1, .02), draw(lambda d, W, H, u: (d.rectangle([0, 0, W, H], fill=(252, 246, 232)), [(d.rectangle([W * (i + .06) / 3, H * .12, W * (i + .94) / 3, H * .56], fill=GIFT[i * 2][0]), bento(d, W * (i + .16) / 3, H * .2, W * .68 / 3, H * .22, RND(i + 40)), d.rectangle([W * (i + .2) / 3, H * .47, W * (i + .8) / 3, H * .51], fill=(255, 252, 240))) for i in range(3)])), 130), *box(-M_, M_, 2.1, 2.38, 0, .48, WOOD, 'bt', 26, f=band((190, 44, 36), 3)), *box(-M_, -M_ + .025, .52, 1.6, 0, .6, STL, 'bu', 24), *box(M_ - .025, M_, .52, 1.6, 0, .6, STL, 'bu', 24)])
o = obj('sand', 120); frame(o, 2.1, .50, STL, band((58, 128, 84), 3), solid((244, 248, 248), 3))
for i, y in enumerate((.24, .68, 1.06, 1.44, 1.80)): dp = .50 - .07 * i; board(o, y, dp, STL) if i else None; o.part(box(-M_ + .05, M_ - .05, y, y + .24, .06, dp - .04, rolls(30 + i), 'bulr', 130, t=solid((226, 220, 200), 8)))
# things that stand in the middle
o = obj('isle', 130); o.part([*box(-.55, .55, 0, .62, -.45, .45, PALE, 'ut', 50), *box(-.55, .55, .62, .66, -.45, .45, WOOD, 'u', 40)])
q = RND(4)
for y, a, n in ((.66, .50, 3), (.86, .36, 2), (1.04, .20, 1)):
    for i in range(n): w = 2 * a / n; st = [0, 3, 1, 4, 2, 7][q.randint(6)]; o.part(box(-a + i * w + .006, -a + (i + 1) * w - .006, y, y + .19, -a * .84, a * .84, stack(st, q.randint(4), w / 2, .063), 'u', 130, t=stack(st, 1, w / 2, .17)))
o.part([*box(-.2, .2, 1.26, 1.52, -.01, .01, draw(lambda d, W, H, u: (d.rectangle([0, 0, W, H], fill=(196, 40, 44)), d.rectangle([W * .1, H * .2, W * .9, H * .5], fill=(255, 246, 220)), d.rectangle([W * .2, H * .64, W * .8, H * .78], fill=(255, 220, 90)))), 'utlr', 150)])
o = obj('gond', 120); o.part([*box(-.9, .9, 0, .16, -.42, .42, WOOD, 'ut', 40), *box(-.9, .9, .16, 1.18, -.03, .03, LIT, 'ulr', 20), *box(-.92, -.88, 0, 1.24, -.42, .42, WOOD, 'u', 40), *box(.88, .92, 0, 1.24, -.42, .42, WOOD, 'u', 40)])
for i, (y, dp) in enumerate(((.16, .40), (.52, .36), (.88, .30))):
    if i: o.part(box(-.88, .88, y - .03, y, .03, dp, WOOD, 'blr', 40), [ID, RT])
    o.part(box(-.86, .86, y, y + .28, .05, dp - .02, [bags(50), stack(6, 0, .17, .07), stack(3, 2, .17, .07)][i], 'bulr', 120, t=solid((206, 160, 90), 8)), [ID, RT])
o = obj('reg', 110) # the counter with the till; the seller stands at -z
def till(d, W, H, u): d.rectangle([0, 0, W, H], fill=(40, 44, 50)); d.rectangle([W * .06, H * .08, W * .94, H * .92], fill=(214, 232, 246)); [d.rectangle([W * (.1 + .28 * i), H * (.16 + .26 * j), W * (.34 + .28 * i), H * (.36 + .26 * j)], fill=[(250, 250, 250), (255, 206, 110), (150, 204, 160)][(i + j) % 3]) for i in range(3) for j in range(3)]
o.part([*box(-1.0, 1.0, 0, .92, -.3, .3, PALE, 'ut', 60, f=draw(lambda d, W, H, u: (d.rectangle([0, 0, W, H], fill=(214, 184, 142)), [d.rectangle([W * i / 14, 0, W * i / 14 + 2, H], fill=(186, 152, 108)) for i in range(14)], d.rectangle([0, H * .9, W, H], fill=(96, 76, 56))))), *box(-1.02, 1.02, .92, .96, -.32, .32, solid((236, 232, 222), 4), 'u', 50)])
for x in (-.5, .45): o.part([*box(x - .17, x + .17, 1.02, 1.28, -.06, -.02, DARK, 'u', 40, b=draw(till), f=draw(till)), *box(x - .05, x + .05, .96, 1.02, -.08, .0, DARK, 'tu', 20), *box(x + .24, x + .36, .96, 1.06, .06, .22, DARK, 'u', 40)])
o.part([*box(-.98, -.72, .96, 1.2, -.05, .2, stack(2, 1, .13, .08), 'u', 120)])
# coffee
def menu(d, W, H, u):
    d.rectangle([0, 0, W, H], fill=(44, 40, 38)); n = 4
    for i in range(n): x = W * i / n; w = W / n; d.rectangle([x + .02 * u, H * .06, x + w - .02 * u, H * .94], fill=(58, 52, 48)); d.rectangle([x + .06 * u, H * .14, x + w * .6, H * .22], fill=(240, 206, 140)); [(d.rectangle([x + .06 * u, H * (.32 + .1 * k), x + w * .56, H * (.35 + .1 * k)], fill=(232, 228, 218)), d.rectangle([x + w * .72, H * (.32 + .1 * k), x + w * .88, H * (.35 + .1 * k)], fill=(232, 228, 218))) for k in range(5)]
    d.ellipse([W * .905, H * .5, W * .965, H * .82], fill=(250, 248, 240)); d.ellipse([W * .915, H * .54, W * .955, H * .72], fill=(120, 74, 44))
def cakes(d, W, H, u):
    d.rectangle([0, 0, W, H], fill=(250, 240, 216)); q = RND(9)
    for r in range(2):
        y = H * (.48 + .5 * r); d.rectangle([0, y, W, y + H * .02], fill=(200, 204, 206)); n = int(W / u / .16)
        for i in range(n): x = W * (i + .15) / n; w = W * .7 / n; h = H * q.uniform(.14, .26); c = [(250, 246, 236), (122, 74, 48), (240, 200, 90), (230, 140, 150), (196, 140, 80)][q.randint(5)]; d.rectangle([x, y - h, x + w, y], fill=c); d.rectangle([x, y - h * .55, x + w, y - h * .4], fill=(250, 244, 230)); d.ellipse([x + w * .35, y - h * 1.2, x + w * .65, y - h * .9], fill=(200, 40, 50))
GREEN = solid((46, 62, 58), 5); o = obj('cafb', 90); o.part([*box(-1.5, 1.5, 0, 1.0, -.35, .35, DWOOD, 'ub', 50, t=solid((226, 222, 214), 8)), *box(-.2, 1.42, .30, 1.0, .35, .37, draw(cakes), 'blrut', 140), *box(-.2, 1.42, 1.0, 1.32, .0, .34, draw(cakes), 'bu', 110, t=solid((214, 222, 224), 3)), *box(-1.3, -.55, 1.0, 1.42, -.28, .10, steel((.25, .5), (196, 200, 202)), 'u', 80), *box(-1.24, -.62, 1.06, 1.12, .10, .16, DARK, 'b', 40), *box(-1.2, -.66, 1.42, 1.5, -.22, .02, solid((250, 248, 240), 6), 'u', 60)])
o = obj('cafw', 80); o.part([q4((-1.5, 0, .02), (1.5, 0, .02), (1.5, 2.7, .02), (-1.5, 2.7, .02), GREEN, 30), *box(-1.5, 1.5, 1.72, 2.5, .02, .08, draw(menu), 'blr', 130), *box(-1.5, 1.5, 0, .9, .02, .5, DWOOD, 'bu', 40, t=solid((226, 222, 214), 8)), *box(-1.4, 1.4, 1.36, 1.40, .02, .26, WOOD, 'b', 30)])
for i in range(11): o.part(box(-1.32 + .25 * i, -1.22 + .25 * i, 1.40, 1.52, .08, .18, solid([(250, 248, 240), (120, 74, 48), (46, 62, 58)][i % 3], 4), 'bu', 40))
o = obj('stool', 60); o.part([*cbox(-.17, .17, .68, .74, -.17, .17, .06, solid((74, 58, 48), 5), '', 40), *box(-.025, .025, .02, .68, -.025, .025, INOX, 'tu', 30), *cbox(-.19, .19, 0, .025, -.19, .19, .07, INOX, 'u', 30)])
o = obj('ctab', 60); o.part([*cbox(-.32, .32, .70, .74, -.32, .32, .1, WOOD, '', 50), *box(-.03, .03, .02, .70, -.03, .03, DARK, 'tu', 30), *cbox(-.22, .22, 0, .025, -.22, .22, .08, DARK, 'u', 30)])

# ---------- a restaurant's front, 5 m, the wall at z = 0 ----------
def bowl(d, cx, cy, r, v=0): # a bowl of flat noodles seen from above
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=[(36, 34, 40), (150, 40, 34), (240, 238, 230)][v]); r1 = r * .88; d.ellipse([cx - r1, cy - r1, cx + r1, cy + r1], fill=[(122, 66, 30), (196, 84, 34), (150, 96, 48)][v]); q = RND(int(cx + cy) % 999 + v)
    for i in range(46): a = q.uniform(0, 6.28); t = q.uniform(.1, .74) * r1; x, y = cx + t * math.cos(a), cy + t * math.sin(a); l = r1 * q.uniform(.2, .5); b = q.uniform(0, 180); d.arc([x - l, y - l * .6, x + l, y + l * .6], b, b + 130, fill=[(246, 236, 212), (250, 226, 160), (240, 214, 160)][v], width=max(2, int(r * .055)))
    for i in range(16): x, y = cx + q.uniform(-.3, .3) * r, cy + q.uniform(-.34, .1) * r; s = r * .05; d.ellipse([x - s, y - s, x + s, y + s], fill=(92, 160, 60))
    for i in range(3): x, y = cx + r * (.10 + .20 * i), cy + r * .34; s = r * .2; d.ellipse([x - s, y - s * .8, x + s, y + s * .8], fill=[(232, 120, 96), (206, 146, 84), (250, 244, 236)][(i + v) % 3], outline=(150, 90, 50), width=2)
def rest(v): # v: 0 eel, 1 noodles, 2 cutlet
    tone = [(70, 44, 32), (140, 30, 28), (52, 56, 62)][v]
    def f(d, W, H, u):
        d.rectangle([0, 0, W, H], fill=tone); y0, y1 = H * .16, H * .80; d.rectangle([W * .03, y0, W * .42, y1], fill=(250, 214, 146)); q = RND(v + 60)
        for i in range(3): x = W * (.08 + .12 * i); d.ellipse([x, y0 + H * .10, x + .3 * u, y0 + H * .10 + .3 * u], fill=(255, 248, 220)); d.line([x + .15 * u, y0, x + .15 * u, y0 + H * .1], fill=(70, 50, 40), width=3)
        d.rectangle([W * .03, y1 - H * .16, W * .42, y1], fill=(150, 100, 62)); [d.rounded_rectangle([W * .05 + i * .32 * u, y1 - H * .24, W * .05 + i * .32 * u + .2 * u, y1 - H * .02], 5, fill=(104, 64, 44)) for i in range(5)]
        [d.rectangle([W * .03 + i * .09 * u, y0, W * .03 + i * .09 * u + .02 * u, y1], fill=tone) for i in range(int(W * .39 / (.09 * u)) + 1)]
        d.rectangle([W * .46, H * .10, W * .66, H], fill=(252, 224, 164)); d.rectangle([W * .46, H * .62, W * .66, H], fill=(176, 124, 80)); d.rectangle([W * .555, H * .10, W * .565, H], fill=tone); [d.rectangle([W * x - 4, H * .10, W * x + 4, H], fill=tone) for x in (.46, .66)]
        d.rectangle([W * .69, y0, W * .97, H * .50], fill=(246, 240, 226)); [bowl(d, W * (.745 + .085 * i), H * .30, W * .034, [0, 1, 2][v]) for i in range(3)]; [d.rectangle([W * (.715 + .085 * i), H * .42, W * (.775 + .085 * i), H * .44], fill=(80, 60, 50)) for i in range(3)]
    return draw(f)
def sample(v):
    def f(d, W, H, u):
        d.rectangle([0, 0, W, H], fill=(255, 246, 222)); [d.rectangle([0, H * (r + 1) / 3 - .03 * u, W, H * (r + 1) / 3], fill=(150, 104, 66)) for r in range(3)]
        for r in range(3):
            for i in range(4): x = W * (i + .5) / 4; y = H * (r + 1) / 3 - .03 * u; w = W * .19; d.pieslice([x - w / 2, y - w * .75, x + w / 2, y + w * .25], 0, 180, fill=[(40, 34, 36), (160, 40, 34), (230, 226, 216)][(i + r + v) % 3]); d.ellipse([x - w / 2, y - w * .42, x + w / 2, y - w * .10], fill=[(206, 140, 70), (226, 96, 50), (196, 140, 80)][v]); d.ellipse([x - w * .1, y - w * .38, x + w * .1, y - w * .22], fill=(110, 170, 70))
    return draw(f)
for v in range(3):
    o = obj('rest' + str(v), 80); c = solid([(70, 44, 32), (140, 30, 28), (52, 56, 62)][v], 5); o.part([q4((-2.5, 0, .02), (2.5, 0, .02), (2.5, 2.35, .02), (-2.5, 2.35, .02), rest(v), 100), *box(-2.5, 2.5, 2.35, 3.0, 0, .16, c, 'bt', 26), *box(-2.5, -2.38, 0, 2.35, 0, .14, c, 'butr'.replace('r', ''), 24), *box(2.38, 2.5, 0, 2.35, 0, .14, c, 'but', 24), *box(1.0, 2.36, .1, .72, .02, .42, c, 'bu', 30), *box(1.0, 2.36, .72, 1.42, .02, .42, sample(v), 'bu', 120, t=c), *box(-2.36, -.24, 0, .5, .02, .16, c, 'bu', 30)])

# ---------- on the platforms ----------
SLAT = draw(lambda d, W, H, u: (d.rectangle([0, 0, W, H], fill=(226, 222, 210)), [d.rectangle([0, y, W, y + .022 * u], fill=(176, 172, 162)) for y in np.arange(0, H, .07 * u)]))
def wside(d, W, H, u): d.rectangle([0, 0, W, H], fill=(190, 150, 104)); [d.rectangle([0, y, W, y + 2], fill=(160, 122, 80)) for y in np.arange(0, H, .2 * u)]
def stall(name, half, redtop, body): # 6 m by 2.5 m, 2.95 m high; the same on both long sides, the counter in the middle
    o = obj(name, 90); L, W, H = 3.0, 1.25, 2.95
    o.part([*box(-L, L, 2.26, 2.36, -W, W, solid((238, 236, 228), 3), 'tfblr', 20), *box(-L, L, H - .04, H, -W, W, WHITE, 'ufblr', 8), *box(-L, -L + .22, 0, 2.36, -W, W, draw(wside), 'utr', 60), *box(L - .22, L, 0, 2.36, -W, W, draw(wside), 'utl', 60), *box(-L - .06, L + .06, 2.36, 2.94, -W - .08, W + .08, solid((240, 236, 224), 3), 'tufb', 30)])
    o.part([q4((-L - .06, 2.36, W + .08), (L + .06, 2.36, W + .08), (L + .06, 2.72, W + .08), (-L - .06, 2.72, W + .08), solid((244, 240, 230), 3), 20), q4((-L - .06, 2.72, W + .08), (L + .06, 2.72, W + .08), (L + .06, 2.78, W + .08), (-L - .06, 2.78, W + .08), solid(redtop, 4), 20), q4((-L - .06, 2.78, W + .08), (L + .06, 2.78, W + .08), (L + .06, H, W + .08), (-L - .06, H, W + .08), SLAT, 50), q4((-L + .22, 2.30, W - .02), (L - .22, 2.30, W - .02), (L - .22, 2.36, W - .02), (-L + .22, 2.36, W - .02), LIT, 20)], [ID, RT])
    half(o, L, W); return o
def h_bento(o, L, W): # shelves, a glass case of lunch boxes, drinks
    o.part([*box(-L + .22, -1.5, 0, .3, W - .55, W - .02, PALE, 'bu', 40), *box(-L + .22, -1.5, .3, .78, W - .5, W - .08, bags(71), 'bulr', 130, t=WOOD), *box(-L + .22, -1.5, .84, 1.30, W - .5, W - .16, stack(2, 1, .16, .09), 'bulr', 130, t=WOOD), *box(-L + .22, -1.5, 1.36, 1.74, W - .5, W - .24, stack(0, 0, .18, .09), 'bulr', 130, t=WOOD), *box(-L + .22, -1.5, 1.80, 2.26, W - .5, W - .3, bags(72), 'bulrt', 120)], [ID, RT])
    o.part([*box(-1.5, 1.1, 0, .46, W - .6, W, PALE, 'bu', 50), q4((-1.5, .46, W - .02), (1.1, .46, W - .02), (1.1, .84, W - .12), (-1.5, .84, W - .12), bentos(73, .25, .14), 200), q4((-1.5, .84, W - .14), (1.1, .84, W - .14), (1.1, 1.16, W - .24), (-1.5, 1.16, W - .24), bentos(74, .25, .14), 200), *box(-1.5, 1.1, 1.16, 1.20, W - .62, W - .1, INOX, 'bu', 40), *box(-1.5, -1.46, .46, 1.2, W - .5, W, STL, 'ub', 20), *box(1.06, 1.1, .46, 1.2, W - .5, W, STL, 'ub', 20), *box(-1.44, -.6, 1.20, 1.42, W - .6, W - .3, stack(3, 2, .21, .11), 'u', 120), *box(.35, .72, 1.20, 1.46, W - .52, W - .48, DARK, 'u', 40, b=draw(till), f=draw(till))], [ID, RT])
    o.part([*box(1.1, L - .22, 0, .12, W - .6, W - .03, DARK, 'bu', 20), q4((1.1, .12, W - .03), (L - .22, .12, W - .03), (L - .22, 2.26, W - .03), (1.1, 2.26, W - .03), fr, 180), *box(1.08, 1.12, 0, 2.26, W - .6, W - .02, STL, 'ub', 20)], [ID, RT])
def h_kiosk(o, L, W): # snacks and papers all along, two windows of drinks
    o.part([*box(-L + .22, -1.62, 0, .12, W - .6, W - .03, DARK, 'bu', 20), q4((-L + .22, .12, W - .03), (-1.62, .12, W - .03), (-1.62, 2.26, W - .03), (-L + .22, 2.26, W - .03), fr, 160), *box(-1.62, L - .22, 0, .24, W - .5, W - .02, STL, 'bu', 40)], [ID, RT])
    for i, (x0, x1, a, b, c, e) in enumerate(((-1.6, -.5, mag(80), mag(81), stack(8, 0, .16, .08), bags(82)), (.72, L - .24, bags(83), stack(5, 2, .16, .09), rolls(84), bags(85)))):
        for j, (p, y, z) in enumerate(((a, .24, .02), (b, .72, .10), (c, 1.20, .18), (e, 1.68, .24))): o.part(box(x0, x1, y, y + (.42 if j < 3 else .56), W - .5, W - z - .04, p, 'bulr', 125, t=WOOD), [ID, RT])
    o.part([*box(-.5, .72, .24, .92, W - .5, W - .02, mag(86), 'bu', 110, t=solid((236, 232, 222), 4)), *box(-.42, .0, .92, 1.12, W - .42, W - .1, stack(9, 1, .14, .07), 'u', 120), *box(.22, .56, .96, 1.22, W - .40, W - .36, DARK, 'u', 40, b=draw(till), f=draw(till))], [ID, RT])
stall('pkB', h_bento, (196, 52, 38), 0); stall('pkK', h_kiosk, (40, 92, 150), 1)
# the noodle stand: standing room behind glass, ticket machines by the door, the menu large on its sides
def food(v):
    def f(d, W, H, u):
        d.rectangle([0, 0, W, H], fill=(40, 38, 42)); [d.line([0, H * i / 9, W, H * i / 9 - H * .14], fill=(48, 46, 50), width=3) for i in range(12)]; r = H * .40; bowl(d, W * .24, H * .54, r, 0); bowl(d, W * .64, H * .70, r * .82, 2 if v else 1); d.rectangle([W * .80, H * .14, W * .83, H * .40], fill=(246, 240, 226)); d.rectangle([W * .86, H * .14, W * .89, H * .32], fill=(246, 240, 226))
    return draw(f)
def glassf(d, W, H, u): # looking in: a counter, people's backs left out, warm light
    d.rectangle([0, 0, W, H], fill=(250, 220, 166)); d.rectangle([0, H * .02, W, H * .12], fill=(255, 246, 220)); [d.rectangle([W * i / 12, H * .14, W * i / 12 + 3, H * .46], fill=(226, 188, 130)) for i in range(12)]; d.rectangle([0, H * .46, W, H * .54], fill=(120, 80, 52)); d.rectangle([0, H * .54, W, H], fill=(44, 44, 48)); [bowl(d, W * (.14 + .24 * i), H * .44, .07 * u, 0) for i in range(4)]
def ticket(d, W, H, u): d.rectangle([0, 0, W, H], fill=(236, 238, 238)); d.rectangle([W * .06, H * .06, W * .94, H * .50], fill=(250, 208, 60)); [d.rectangle([W * (.10 + .17 * i), H * (.09 + .08 * j), W * (.24 + .17 * i), H * (.15 + .08 * j)], fill=[(255, 255, 255), (250, 150, 60), (120, 190, 230)][(i + j) % 3]) for i in range(5) for j in range(5)]; d.rectangle([W * .2, H * .56, W * .8, H * .60], fill=(30, 32, 36)); d.rectangle([W * .3, H * .74, W * .7, H * .82], fill=(60, 62, 66))
GR = solid((150, 146, 138), 5); o = obj('pkN', 80); L, W, H = 3.2, 1.25, 2.95
o.part([*box(-L - .05, L + .05, 2.30, 2.44, -W - .06, W + .06, BLK, 'u', 30), *box(-L, L, 2.44, H, -W, W, SLAT, 'u', 50, t=WHITE)]); o.part([*box(-L, -L + .12, 0, 2.3, W - .12, W, GR, 'ut', 30), *box(L - .12, L, 0, 2.3, W - .12, W, GR, 'ut', 30)], [ID, RT])
o.part([q4((-1.0, .1, W - .02), (L - .12, .1, W - .02), (L - .12, 2.3, W - .02), (-1.0, 2.3, W - .02), food(0), 150), q4((-L + .12, 0, W - .04), (-1.0, 0, W - .04), (-1.0, 2.3, W - .04), (-L + .12, 2.3, W - .04), draw(glassf), 110), *box(-L + .12, L - .12, 0, .1, W - .1, W, GR, 'butlr', 30), *box(-1.05, -.95, 0, 2.3, W - .06, W, GR, 'but', 30)], [ID, RT])
o.part([q4((L - .02, 0, W - .12), (L - .02, 0, -W + .12), (L - .02, 2.3, -W + .12), (L - .02, 2.3, W - .12), draw(lambda d, W, H, u: (glassf(d, W, H, u), d.rectangle([W * .42, 0, W * .72, H], fill=(236, 206, 156)), d.rectangle([W * .42, H * .52, W * .72, H], fill=(150, 150, 146)), [d.rectangle([W * x - 5, 0, W * x + 5, H], fill=(196, 196, 190)) for x in (.42, .72)], d.rectangle([W * .74, H * .16, W * .96, H * .5], fill=(250, 246, 234)), bowl(d, W * .85, H * .32, W * .09, 1))), 130), *box(L, L + .42, 0, 1.75, W - .72, W - .14, solid((236, 238, 238), 3), 'lub', 40, r=draw(ticket)), *box(L, L + .42, 0, 1.75, W - 1.32, W - .74, solid((236, 238, 238), 3), 'lu', 40, r=draw(ticket))], [ID, RT])

# ---------- waiting rooms ----------
o = obj('wseat', 80); SE = solid((116, 76, 52), 8); SB = solid((132, 90, 62), 8) # four leather seats with arms between, back to the wall
for i in range(4): x = -1.2 + .8 * i; o.part([*box(x - .33, x + .33, .30, .46, -.28, .32, SE, 'u', 60), *box(x - .33, x + .33, .46, .98, -.38, -.24, SB, 'u', 60)])
for i in range(5): x = -1.6 + .8 * i; o.part([*box(x - .05, x + .05, .10, .66, -.34, .30, DWOOD, 'u', 50)])
o.part([*box(-1.62, 1.62, .06, .30, -.30, .22, DARK, 'ut', 30)])
o = obj('wdesk', 70); o.part([*box(-1.5, 1.5, 1.0, 1.05, 0, .5, WOOD, 'b', 60), *box(-1.5, -1.44, 0, 1.0, .02, .46, WOOD, 'ut', 30), *box(1.44, 1.5, 0, 1.0, .02, .46, WOOD, 'ut', 30), *box(-1.5, 1.5, .1, 1.0, 0, .03, DWOOD, 'but', 30), *box(-1.5, 1.5, 1.05, 1.45, 0, .03, solid((222, 214, 200), 4), 'bu', 30)]); o.part([*box(-.10, .10, 1.10, 1.22, .03, .045, draw(lambda d, W, H, u: (d.rectangle([0, 0, W, H], fill=(248, 248, 246)), [d.rectangle([W * x, H * .3, W * x + W * .05, H * .7], fill=(40, 42, 46)) for x in (.18, .3, .62, .74)])), 'b', 160)], [then(mv(-1.0), ID), ID, then(mv(1.0), ID)])
o = obj('gwall', 40); o.part([*box(-1.0, -.96, 0, 2.55, -.03, .03, STL, 'tu', 30), *box(-1.0, 1.0, 0, .1, -.03, .03, STL, 'ulr', 24), *box(-1.0, 1.0, 2.47, 2.55, -.03, .03, STL, 'tlr', 24)]); o = obj('gwallG'); o.plain = True; o.part([q4((-.96, .1, .0), (1.0, .1, .0), (1.0, 2.47, .0), (-.96, 2.47, .0), None), q4((1.0, .1, -.002), (-.96, .1, -.002), (-.96, 2.47, -.002), (1.0, 2.47, -.002), None)])

# ---------- lit pictures and small things for the walls ----------
def ad(v): # 3 m by 1.7 m, invented scenes of the country round Nagoya and its food
    def f(d, W, H, u):
        q = RND(v + 90); sky = [((90, 160, 214), (232, 242, 244)), ((250, 176, 110), (254, 232, 190)), ((40, 34, 40), (70, 54, 56)), ((150, 206, 220), (240, 248, 240)), ((28, 36, 84), (120, 90, 140)), ((250, 244, 230), (250, 236, 206))][v]
        for y in range(H): k = y / H; d.line([0, y, W, y], fill=tuple(int(a + (b - a) * k) for a, b in zip(*sky)))
        if v == 0: # a castle keep above cherry trees
            cx = W * .62
            for i, (w, y, h) in enumerate(((.26, .70, .14), (.21, .55, .12), (.155, .41, .11), (.10, .29, .09))): d.rectangle([cx - W * w / 2, H * y, cx + W * w / 2, H * (y + h)], fill=(248, 246, 238)); [d.rectangle([cx - W * w / 2 + W * w * (j + .35) / 6, H * (y + h * .35), cx - W * w / 2 + W * w * (j + .65) / 6, H * (y + h * .7)], fill=(90, 90, 92)) for j in range(6)]; d.polygon([(cx - W * (w / 2 + .03), H * y), (cx + W * (w / 2 + .03), H * y), (cx + W * w * .36, H * (y - .06)), (cx - W * w * .36, H * (y - .06))], fill=(74, 130, 116))
            d.polygon([(cx - W * .17, H * .98), (cx + W * .17, H * .98), (cx + W * .14, H * .84), (cx - W * .14, H * .84)], fill=(130, 124, 112)); [d.ellipse([x - .16 * u, y - .10 * u, x + .16 * u, y + .10 * u], fill=[(250, 206, 216), (244, 180, 198), (252, 224, 230)][q.randint(3)]) for x, y in zip(q.uniform(0, W, 90), q.uniform(H * .80, H, 90))]
        elif v == 1: # a sea of low islands in the evening
            d.ellipse([W * .30, H * .28, W * .30 + H * .3, H * .58], fill=(255, 250, 226)); d.rectangle([0, H * .60, W, H], fill=(214, 130, 90)); [d.line([W * q.rand(), H * (.62 + .36 * t), W * q.rand() * .3 + W * .3, H * (.62 + .36 * t)], fill=(252, 206, 150), width=4) for t in q.rand(26)]; [d.polygon([(W * (x - w), H * .61), (W * x, H * (.61 - h)), (W * (x + w * .7), H * (.61 - h * .8)), (W * (x + w), H * .61)], fill=c) for x, w, h, c in ((.10, .16, .16, (120, 70, 80)), (.78, .22, .20, (96, 58, 74)), (.58, .10, .07, (150, 90, 90)))]
        elif v == 2: bowl(d, W * .30, H * .54, H * .40, 0); bowl(d, W * .70, H * .60, H * .30, 1); [d.rectangle([W * x, H * .10, W * x + .05 * u, H * h], fill=(250, 240, 214)) for x, h in ((.90, .62), (.95, .46))]
        elif v == 3: # rice terraces and a farmhouse with a steep roof
            [d.polygon([(0, H * (.50 + .1 * i)), (W * .3, H * (.46 + .1 * i)), (W * .7, H * (.52 + .1 * i)), (W, H * (.47 + .1 * i)), (W, H), (0, H)], fill=c) for i, c in enumerate(((120, 170, 100), (150, 194, 104), (110, 164, 84), (170, 204, 110), (120, 176, 90)))]; d.polygon([(0, H * .5), (W * .2, H * .22), (W * .42, H * .48)], fill=(110, 150, 150)); d.polygon([(W * .3, H * .5), (W * .62, H * .14), (W, H * .48)], fill=(140, 176, 172)); [(d.polygon([(W * x, H * .66), (W * (x + .07), H * .40), (W * (x + .14), H * .66)], fill=(122, 92, 62)), d.rectangle([W * (x + .025), H * .60, W * (x + .115), H * .70], fill=(230, 218, 190))) for x in (.18, .70)]
        elif v == 4: # the town at night with a slender tower
            [(d.rectangle([x, H * .98 - h, x + W * .05, H], fill=(18, 22, 46)), [d.rectangle([x + 8 + 16 * a, H * .98 - h + 10 + 20 * b, x + 15 + 16 * a, H * .98 - h + 20 + 20 * b], fill=(255, 216, 130)) for a in range(3) for b in range(int(h / 20) - 1) if q.rand() < .55]) for x, h in zip(np.arange(0, W, W * .052), H * q.uniform(.16, .5, 30))]; cx = W * .36; d.polygon([(cx - W * .035, H), (cx + W * .035, H), (cx + W * .006, H * .20), (cx - W * .006, H * .20)], fill=(236, 240, 250)); d.rectangle([cx - W * .022, H * .38, cx + W * .022, H * .46], fill=(250, 206, 110)); d.line([cx, H * .08, cx, H * .2], fill=(236, 240, 250), width=6)
        else: # sweets on a plate
            d.ellipse([W * .30, H * .30, W * .30 + W * .42, H * .92], fill=(70, 96, 110)); d.ellipse([W * .33, H * .35, W * .33 + W * .36, H * .87], fill=(90, 118, 130)); [(d.ellipse([x - .15 * u, y - .10 * u, x + .15 * u, y + .11 * u], fill=c), d.ellipse([x - .05 * u, y - .06 * u, x + .05 * u, y], fill=(255, 250, 240))) for x, y, c in ((W * .43, H * .52, (240, 170, 184)), (W * .53, H * .60, (170, 200, 130)), (W * .62, H * .50, (250, 244, 232)), (W * .47, H * .72, (150, 90, 70)))]
        ink = (255, 252, 244) if v in (1, 2, 4, 0) else (70, 50, 44); X = W * (.05 if v != 4 else .60); d.rectangle([X, H * .10, X + W * .16, H * .155], fill=ink); d.rectangle([X, H * .19, X + W * .10, H * .215], fill=ink); d.rectangle([X, H * .245, X + W * .12, H * .265], fill=ink)
    return draw(f)
for v in range(6): o = obj('ad' + str(v), 90); o.lit = 1; o.part([*box(-1.6, 1.6, 0, 1.86, 0, .09, solid((64, 66, 70), 4), 'b', 30), q4((-1.52, .08, .092), (1.52, .08, .092), (1.52, 1.78, .092), (-1.52, 1.78, .092), ad(v), 118)])
o = obj('aed', 90); o.part([*box(-.24, .24, .75, 1.65, 0, .16, WHITE, 'b', 60, f=draw(lambda d, W, H, u: (d.rectangle([0, 0, W, H], fill=(250, 250, 248)), d.rectangle([0, 0, W, H * .22], fill=(214, 60, 44)), d.rectangle([W * .1, H * .30, W * .9, H * .74], fill=(120, 150, 160)), d.polygon([(W * .5, H * .66), (W * .24, H * .48), (W * .36, H * .38), (W * .5, H * .46), (W * .64, H * .38), (W * .76, H * .48)], fill=(230, 60, 50)), d.rectangle([W * .2, H * .82, W * .8, H * .88], fill=(214, 60, 44)))))])
o = obj('hyd', 80); o.part([*box(-.4, .4, .1, 1.5, 0, .05, solid((214, 212, 206), 4), 'b', 40, f=draw(lambda d, W, H, u: (d.rectangle([0, 0, W, H], fill=(222, 220, 212)), d.rectangle([W * .05, H * .24, W * .95, H * .97], outline=(120, 120, 118), width=4), d.ellipse([W * .4, H * .04, W * .6, H * .04 + W * .2], fill=(220, 40, 40)), [d.rectangle([W * (.2 + .22 * i), H * .5, W * (.32 + .22 * i), H * .58], fill=(200, 40, 40)) for i in range(3)])))])
o = obj('bins', 70); o.part([*box(-.75, .75, 0, 1.0, -.25, .25, STL, 'ub', 50, f=draw(lambda d, W, H, u: (d.rectangle([0, 0, W, H], fill=(196, 200, 202)), [(d.rectangle([W * (i + .06) / 3, H * .06, W * (i + .94) / 3, H * .94], fill=(214, 218, 220)), d.ellipse([W * (i + .3) / 3, H * .14, W * (i + .7) / 3, H * .14 + W * .4 / 3], fill=(30, 32, 36)), d.rectangle([W * (i + .2) / 3, H * .5, W * (i + .8) / 3, H * .6], fill=[(40, 110, 190), (60, 150, 90), (214, 120, 40)][i])) for i in range(3)])))])
def plan(d, W, H, u): d.rectangle([0, 0, W, H], fill=(250, 250, 246)); d.rectangle([0, 0, W, H * .12], fill=(34, 60, 110)); [d.rectangle([W * .1, H * (.2 + .09 * i), W * .9, H * (.24 + .09 * i)], fill=[(250, 190, 120), (150, 210, 236)][i > 4]) for i in range(7)]; d.rectangle([W * .44, H * .16, W * .56, H * .92], fill=(214, 216, 214)); [d.rectangle([W * x, H * y, W * x + .07 * u, H * y + .07 * u], fill=c) for x, y, c in ((.2, .84, (240, 190, 40)), (.62, .84, (60, 140, 90)), (.75, .84, (60, 100, 180)), (.3, .84, (200, 60, 50)))]; d.ellipse([W * .48, H * .5, W * .52, H * .5 + W * .04], fill=(230, 40, 40))
o = obj('map', 80); o.part([*box(-.9, .9, .6, 2.05, 0, .07, solid((90, 94, 100), 4), 'b', 30, f=draw(plan))])
def toff(d, W, H, u): # the ticket office behind glass: counters, clerks' screens, a row of lamps
    d.rectangle([0, 0, W, H], fill=(244, 238, 222)); d.rectangle([0, 0, W, H * .10], fill=(255, 250, 234)); d.rectangle([0, H * .14, W, H * .30], fill=(60, 140, 90)); [d.rectangle([W * (i + .2) / 6, H * .17, W * (i + .8) / 6, H * .27], fill=(250, 250, 246)) for i in range(6)]; d.rectangle([0, H * .60, W, H * .64], fill=(120, 90, 60)); d.rectangle([0, H * .64, W, H], fill=(206, 190, 160))
    for i in range(6): x = W * (i + .5) / 6; d.rectangle([x - .16 * u, H * .46, x + .16 * u, H * .58], fill=(40, 44, 52)); d.rectangle([x - .14 * u, H * .47, x + .14 * u, H * .565], fill=(150, 196, 236)); d.rectangle([W * i / 6 - 3, H * .40, W * i / 6 + 3, H * .64], fill=(190, 194, 196))
    [d.rectangle([W * x - .03 * u, 0, W * x + .03 * u, H], fill=(170, 174, 176)) for x in (0, .25, .5, .75, 1)]
o = obj('toff', 80); o.part([q4((-3.2, 0, .02), (3.2, 0, .02), (3.2, 2.5, .02), (-3.2, 2.5, .02), draw(toff), 100), *box(-3.2, 3.2, 2.5, 3.05, 0, .14, solid((40, 120, 76), 4), 'bt', 24), *box(-3.2, -3.1, 0, 2.5, 0, .12, STL, 'but', 24), *box(3.1, 3.2, 0, 2.5, 0, .12, STL, 'but', 24)])

RED = solid((190, 44, 40), 5); RED2 = solid((150, 32, 30), 5); o = obj('bask', 60) # shopping baskets, one in the other, on a low stand
o.part([*box(-.24, .24, 0, .12, -.17, .17, DARK, 'u', 40)])
for i in range(5): y = .12 + .055 * i; o.part(box(-.235, .235, y, y + .045, -.165, .165, [RED, RED2][i % 2], 'ut', 40))
o.part([*box(-.24, .24, .395, .60, -.17, .17, RED, 'ut', 50), q4((-.225, .42, .155), (.225, .42, .155), (.225, .42, -.155), (-.225, .42, -.155), RED2, 40), *[q4(a_, b_, (b_[0], .60, b_[2]), (a_[0], .60, a_[2]), RED2, 40) for a_, b_ in (((.225, .42, -.155), (-.225, .42, -.155)), ((-.225, .42, .155), (.225, .42, .155)), ((-.225, .42, -.155), (-.225, .42, .155)), ((.225, .42, .155), (.225, .42, -.155)))], *box(-.01, .01, .60, .72, -.17, -.155, DARK, 'u', 40)])
o = obj('spot', 50); o.part([*box(-1.0, 1.0, -.04, 0, -.02, .02, DARK, 't', 30)]) # a rail with three lamps under a shop's ceiling
for x in (-.7, 0, .7): o.part([*box(x - .045, x + .045, -.20, -.05, -.045, .045, DARK, 'tu', 40), q4((x - .04, -.201, -.04), (x + .04, -.201, -.04), (x + .04, -.201, .04), (x - .04, -.201, .04), LIT, 40)])

_b = _s('# ---------- lay the faces out', '# the far canopy'); _f = "if not o.name.startswith('h')"; assert _f in _b
exec(_b.replace(_f, "if o.name not in ('gwall',)").replace('distance = 1.6', 'distance = .7')) # little things close together: a short reach keeps the shops bright
for i, (o, pi, qi, w, h, d) in enumerate(RECT): # what shines by itself has no shade on it
    if o.name.startswith('ad') and pi == 0 and qi == len(o.parts[0][0]) - 1 or o.parts[pi][0][qi][1] is LIT: x, y, rot = POS[i]; a, b = (w, h) if rot else (h, w); PIC[y:y + a, x:x + b] = np.minimum(255, ALB[y:y + a, x:x + b] * 1.05)
exec(_s('# what lies between the pieces').replace("'kit.webp'", "'shop.webp'").replace("'kit.glb'", "'shop.glb'"))
