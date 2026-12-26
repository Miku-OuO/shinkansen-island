# Parts of a Shinkansen platform, modelled here and baked with Blender (pip install bpy numpy pillow; run once by hand):
#   python kit.py OUTDIR            writes kit.glb (all parts, by name) and kit.webp (one picture for all of them)
#   FAST=1 python kit.py OUTDIR     no baked shade, for a quick look
# Units are metres. x runs along the platform, y up from its floor, z across it.
# "bay" and what stands in the middle: z = 0 is the middle of the platform. Parts of the edge: z is the distance from the platform's edge.
# Shapes, colours and sizes were read off photos of real platforms (see README); nothing was copied from them. No company marks, no brands.
import sys, os, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'; FAST = bool(os.environ.get('FAST')); S = 2048; R = np.random.RandomState(7)

# ---------- paint: every rectangular face gets its own piece of the picture ----------
def noise(w, h, a, cell=6):
    n = Image.fromarray((R.rand(max(2, h // cell + 1), max(2, w // cell + 1)) * 255).astype('uint8')).resize((w, h), Image.BICUBIC); return (np.asarray(n, float) / 255 - .5)[..., None] * a
def solid(c, a=8, edge=0): # plain painted steel or panel, a little uneven, darker toward the lower edge
    def f(w, h, d):
        im = np.ones((h, w, 3)) * np.array(c, float) + noise(w, h, a) + noise(w, h, a * .6, 40)
        if edge: im *= 1 - edge * np.linspace(0, 1, h)[:, None, None] ** 3
        return im
    return f
def ribs(c, pitch=.2, k=.22, across=False): # corrugated sheet
    def f(w, h, d):
        n = h if across else w; t = np.arange(n) / d / pitch * 2 * np.pi; s = np.clip(np.sin(t) * 1.8, -1, 1) * k * .5; s = s[:, None, None] if across else s[None, :, None]
        return (np.ones((h, w, 3)) * np.array(c, float)) * (1 + s) + noise(w, h, 7, 30)
    return f
def steel(seams=(), c=(176, 179, 181)): # brushed stainless
    def f(w, h, d):
        g = np.linspace(1.1, .86, h)[:, None, None]; im = np.ones((h, w, 3)) * np.array(c, float) * g; im += (R.rand(h, 1, 1) - .5) * 9 + (R.rand(1, w, 1) - .5) * 7; im += np.sin(np.linspace(0, 5, w))[None, :, None] * 7
        for s in seams: x = int(s * d); im[:, max(0, x):x + 1] *= .55
        return im
    return f
def draw(fn): # a picture drawn with PIL at four times the size; fn(draw, W, H, u) with u = pixels per metre
    def f(w, h, d):
        im = Image.new('RGB', (w * 4, h * 4), (200, 200, 200)); fn(ImageDraw.Draw(im), w * 4, h * 4, d * 4); return np.asarray(im.resize((w, h), Image.LANCZOS), float) + noise(w, h, 4)
    return f
BEAM = solid((172, 170, 161), 9); BEAM2 = solid((150, 149, 142), 9); COL = solid((196, 196, 191), 8, .18); WHITE = solid((222, 222, 217), 7); DARK = solid((52, 54, 57), 6); INOX = steel(); DECK = ribs((120, 121, 116), .2, .3); TOPR = ribs((158, 163, 165), .33, .16)
def hazard(d, W, H, u):
    d.rectangle([0, 0, W, H], fill=(232, 230, 224))
    for i in range(-3, 12): x = i * W / 3; d.polygon([(x, H), (x + W / 6, H), (x + W / 6 + H * .8, 0), (x + H * .8, 0)], fill=(196, 48, 44))
CANS = [(214, 40, 45), (245, 245, 240), (28, 92, 168), (242, 178, 32), (60, 140, 62), (96, 58, 38), (238, 110, 40), (120, 190, 225), (30, 30, 34), (226, 200, 160)]
def vending(body, accent, seed):
    def fn(d, W, H, u):
        q = np.random.RandomState(seed); d.rectangle([0, 0, W, H], fill=body); m = .06 * u; d.rounded_rectangle([m, m * 1.6, W - m, H * .60], .03 * u, fill=(238, 243, 246)); rh = (H * .60 - m * 2.2) / 3
        for r in range(3):
            y1 = m * 1.9 + (r + 1) * rh; n = 9; cw = (W - 2.6 * m) / n; d.rectangle([m * 1.2, y1 - rh * .2, W - m * 1.2, y1 - rh * .17], fill=(150, 156, 160))
            for i in range(n):
                x = m * 1.3 + i * cw; c = CANS[q.randint(len(CANS))]; ht = rh * (.68 if q.rand() < .55 else .52); d.rounded_rectangle([x + cw * .16, y1 - rh * .2 - ht, x + cw * .84, y1 - rh * .2], cw * .16, fill=c)
                k = CANS[q.randint(len(CANS))]; d.rectangle([x + cw * .16, y1 - rh * .2 - ht * .62, x + cw * .84, y1 - rh * .2 - ht * .3], fill=k); d.rectangle([x + cw * .34, y1 - rh * .2 - ht * 1.06, x + cw * .66, y1 - rh * .2 - ht], fill=(240, 240, 240))
                d.rectangle([x + cw * .2, y1 - rh * .14, x + cw * .8, y1 - rh * .03], fill=(38, 110, 200) if q.rand() < .55 else (208, 52, 44))
        d.rectangle([0, H * .63, W, H * .645], fill=accent); d.rounded_rectangle([W * .70, H * .665, W * .93, H * .78], .01 * u, fill=(72, 76, 82)); d.rectangle([W * .74, H * .68, W * .89, H * .70], fill=(120, 235, 150)); d.rectangle([W * .78, H * .73, W * .85, H * .74], fill=(20, 20, 22))
        d.rounded_rectangle([W * .12, H * .80, W * .74, H * .90], .015 * u, fill=(40, 42, 46)); d.rectangle([0, H * .955, W, H], fill=(60, 60, 62))
    return fn
def goods(shelves, wood=(214, 196, 168)):
    def fn(d, W, H, u):
        q = np.random.RandomState(int(W)); d.rectangle([0, 0, W, H], fill=(250, 240, 214)); rh = H / shelves
        for r in range(shelves):
            y1 = (r + 1) * rh; x = .02 * u; d.rectangle([0, y1 - .035 * u, W, y1], fill=wood)
            while x < W - .06 * u:
                w = q.uniform(.07, .2) * u; hh = rh * q.uniform(.4, .78); c = CANS[q.randint(len(CANS))]; n = q.randint(1, 4)
                for _ in range(n): d.rectangle([x, y1 - .035 * u - hh, x + w * .94, y1 - .035 * u], fill=c); d.rectangle([x + w * .15, y1 - .035 * u - hh * .7, x + w * .8, y1 - .035 * u - hh * .35], fill=(245, 242, 235)); x += w
                x += .02 * u
    return fn
def timetable(d, W, H, u):
    q = np.random.RandomState(3); d.rectangle([0, 0, W, H], fill=(206, 208, 208)); n = 3; w = W / n
    for i in range(n):
        x = i * w; d.rectangle([x + .05 * u, .1 * u, x + w - .05 * u, H * .82], fill=(250, 250, 248)); d.rectangle([x + .05 * u, .1 * u, x + w - .05 * u, .2 * u], fill=[(32, 70, 130), (240, 131, 0), (32, 70, 130)][i])
        for r in range(17):
            y = .24 * u + r * (H * .82 - .28 * u) / 17; d.rectangle([x + .08 * u, y, x + .14 * u, y + .025 * u], fill=(40, 40, 44))
            for k in range(q.randint(5, 11)): d.rectangle([x + (.17 + k * .068) * u, y + .004 * u, x + (.205 + k * .068) * u, y + .022 * u], fill=[(60, 60, 64), (196, 60, 50), (60, 60, 64)][q.randint(3)])
def bins(d, W, H, u):
    d.rectangle([0, 0, W, H], fill=(186, 189, 190)); n = 3; w = W / n
    for i, c in enumerate([(70, 130, 190), (90, 150, 90), (200, 150, 60)]): x = i * w; d.rectangle([x + .02 * u, .02 * u, x + w - .02 * u, H - .04 * u], outline=(120, 124, 126), width=3); d.rectangle([x + .05 * u, .1 * u, x + w - .05 * u, .2 * u], fill=c); d.ellipse([x + w / 2 - .075 * u, .25 * u, x + w / 2 + .075 * u, .40 * u], fill=(24, 24, 26))
def noodle_front(d, W, H, u): # sliding door in the middle, windows with a warm light behind, a wooden lattice
    d.rectangle([0, 0, W, H], fill=(74, 48, 34)); y0, y1 = H * .10, H * .62
    for a, b in [(.03, .37), (.63, .97)]:
        d.rectangle([W * a, y0, W * b, y1], fill=(255, 226, 164))
        for k in range(1, 7): x = W * (a + (b - a) * k / 7); d.rectangle([x - .012 * u, y0, x + .012 * u, y1], fill=(92, 60, 40))
        d.rectangle([W * a, H * .68, W * b, H * .95], fill=(96, 64, 44))
    d.rectangle([W * .40, y0, W * .60, H * .97], fill=(60, 40, 30)); d.rectangle([W * .415, y0 + .04 * u, W * .497, H * .93], fill=(250, 220, 160)); d.rectangle([W * .503, y0 + .04 * u, W * .585, H * .93], fill=(244, 212, 152))
    for x in (.495, .505): d.rectangle([W * x - 3, H * .45, W * x + 3, H * .6], fill=(30, 24, 20))
def seat_paint(w, h, d): return np.ones((h, w, 3)) * np.array((66, 92, 126.)) + noise(w, h, 7)
def sticker_box(d, W, H, u): d.rectangle([0, 0, W, H], fill=(200, 44, 40)); d.rectangle([W * .1, H * .12, W * .9, H * .42], fill=(248, 246, 240)); d.ellipse([W * .32, H * .54, W * .68, H * .84], fill=(250, 225, 60))

# ---------- shapes ----------
class Obj:
    def __init__(s, name, den=64): s.name = name; s.den = den; s.parts = [] # part: [quads, copies]
    def part(s, quads, copies=None): s.parts.append((quads, copies or [ID])); return s
ID = (lambda p: p, False); MZ = (lambda p: (p[0], p[1], -p[2]), True); MX = (lambda p: (-p[0], p[1], p[2]), True); RT = (lambda p: (-p[0], p[1], -p[2]), False)
def mv(dx=0, dy=0, dz=0): return (lambda p: (p[0] + dx, p[1] + dy, p[2] + dz), False)
def then(a, b): return (lambda p: b[0](a[0](p)), a[1] != b[1])
def q4(a, b, c, d, paint, den=None): return ([a, b, c, d], paint, den)
def box(x0, x1, y0, y1, z0, z1, paint, skip='', den=None, **face): # faces: f front (+z), b back, r +x, l -x, t top, u under
    P = lambda k: face.get(k, paint); F = {'f': ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)), 'b': ((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)), 'r': ((x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)), 'l': ((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)), 't': ((x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)), 'u': ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1))}
    return [q4(*F[k], P(k), den) for k in F if k not in skip]
def cbox(x0, x1, y0, y1, z0, z1, c, paint, skip='', den=None, **face): # the same with its upright edges cut off
    T = [(x0 + c, z1), (x1 - c, z1), (x1, z1 - c), (x1, z0 + c), (x1 - c, z0), (x0 + c, z0), (x0, z0 + c), (x0, z1 - c)]; K = ['f', 'c', 'r', 'c', 'b', 'c', 'l', 'c']; o = []
    for i in range(8):
        if K[i] in skip: continue
        a, b = T[i], T[(i + 1) % 8]; o.append(q4((a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1]), face.get(K[i], paint), den))
    tp = face.get('t', paint)
    if 't' not in skip: o += [q4((T[7][0], y1, T[7][1]), (T[2][0], y1, T[2][1]), (T[3][0], y1, T[3][1]), (T[6][0], y1, T[6][1]), tp, den), q4((T[0][0], y1, T[0][1]), (T[1][0], y1, T[1][1]), (T[2][0], y1, T[2][1]), (T[7][0], y1, T[7][1]), tp, den), q4((T[6][0], y1, T[6][1]), (T[3][0], y1, T[3][1]), (T[4][0], y1, T[4][1]), (T[5][0], y1, T[5][1]), tp, den)]
    return o
OBJ = []
def obj(name, den=64): o = Obj(name, den); OBJ.append(o); return o

# the canopy, one bay of 12.5 m over a platform 10.9 m wide: low gable, dark ribbed sheet underneath, light steel, white edge boards
B, HW, OV = 6.25, 5.45, .3; E = HW + OV; YE, YR = 4.45, 5.3; roof = lambda z: YR + (YE - YR) * abs(z) / E # underside of the sheet
CZ = 2.45
b = obj('bay', 46); both = [ID, MZ]
b.part([q4((-B, roof(E), E), (-B, roof(0), 0), (B, roof(0), 0), (B, roof(E), E), ribs((112, 114, 110), .2, .34, True), 40)], both) # sheet from below
b.part([q4((-B, roof(E) + .12, E), (B, roof(E) + .12, E), (B, roof(0) + .12, 0), (-B, roof(0) + .12, 0), TOPR, 14)], both)
b.part(box(-B, B, YE - .16, YE + .2, E - .02, E + .05, WHITE, 'lr', 24), both); b.part(box(-B, B, YE - .12, YE + .0, E - .19, E - .02, BEAM2, 'lrft', 16), both) # edge board and gutter
b.part(box(-B, B, roof(CZ) - .42, roof(CZ) - .1, CZ - .1, CZ + .1, BEAM, 'lrt', 34), both) # beams along the platform
P_ = box(-B, B, -.1, 0, -.035, .035, BEAM2, 'lrt', 16); b.part([([(x, y + roof(.75), z + .75) for x, y, z in q], p, d) for q, p, d in P_], [ID, MZ] + [then(mv(0, roof(z) - roof(.75), z - .75), m) for z in (1.6, 3.35, 4.25, 5.1) for m in (ID, MZ)])
def rafter(x, w, h0, h1, p, den): # a beam across, following the slope; h0 deep at the column, h1 at the edge and the ridge
    Z = [0, CZ, E - .2]; H = [h1, h0, h1]; o = []
    for i in range(2):
        a, c = Z[i], Z[i + 1]; ya, yc = roof(a) - .1, roof(c) - .1; la, lc = ya - H[i], yc - H[i + 1]
        o += [q4((x + w, la, a), (x + w, lc, c), (x + w, yc, c), (x + w, ya, a), p, den), q4((x - w, lc, c), (x - w, la, a), (x - w, ya, a), (x - w, yc, c), p, den), q4((x - w, la, a), (x - w, lc, c), (x + w, lc, c), (x + w, la, a), p, den)]
    # the first two faces run the wrong way round seen from outside: turned here
    return [([q[1], q[0], q[3], q[2]], p, d) if i % 3 < 2 else ([q[0], q[3], q[2], q[1]], p, d) for i, (q, p, d) in enumerate(o)]
b.part(rafter(0, .09, .46, .2, BEAM, 40), both); b.part(rafter(3.125, .04, .12, .12, BEAM2, 18), [ID, MZ, then(mv(-6.25), ID), then(mv(-6.25), MZ), then(mv(-3.125 - B + .04), ID), then(mv(-3.125 - B + .04), MZ)])
yc = roof(CZ) - .42
b.part([*box(-.16, .16, 0, 2.0, CZ - .16, CZ + .16, COL, 'tu', 60), *box(-.165, .165, 2.0, 2.34, CZ - .165, CZ + .165, draw(hazard), 'tu', 70), *box(-.16, .16, 2.34, yc, CZ - .16, CZ + .16, COL, 'tu', 40), *box(-.23, .23, 0, .06, CZ - .23, CZ + .23, BEAM2, 'u', 40), *box(-.2, .2, yc - .12, yc, CZ - .2, CZ + .2, BEAM, 't', 30)], both)
b.part([*box(.16, .2, .2, yc, CZ - .12, CZ - .08, BEAM2, 'tul', 14), *box(-.13, .13, 1.15, 1.5, CZ + .16, CZ + .26, draw(sticker_box), 'b', 90)], [ID, RT]) # a pipe down the column, the emergency button
zb, zc = CZ - .05, CZ + .05; A_, B_, C_, D_ = (.16, yc - .8), (.95, yc), (1.12, yc), (.16, yc - .97); at = lambda p, z: (p[0], p[1], z)
b.part([q4(*[at(p, zc) for p in (D_, C_, B_, A_)], BEAM, 24), q4(*[at(p, zb) for p in (C_, D_, A_, B_)], BEAM, 24), q4(at(D_, zb), at(C_, zb), at(C_, zc), at(D_, zc), BEAM, 24)], [ID, MZ, MX, RT]) # braces
LZ = (1.15, 3.95); LX = (-5, -2.5, 0, 2.5, 5); b.part(box(-.64, .64, roof(1.15) - .26, roof(1.15) - .18, 1.09, 1.21, WHITE, 'ut', 20), [then(mv(x, roof(z) - roof(1.15), z - 1.15), m) for z in LZ for x in LX for m in both])
g = obj('glow'); g.plain = True; g.part(box(-.62, .62, roof(1.15) - .275, roof(1.15) - .24, 1.1, 1.2, WHITE, 't', 4), [then(mv(x, roof(z) - roof(1.15), z - 1.15), m) for z in LZ for x in LX for m in both])
# far off: the same canopy with its beams painted on (the picture of the sheet is taken from the near one)
f = obj('bayF', 30); f.far = True
f.part([q4((-B, roof(E), E), (-B, roof(0), 0), (B, roof(0), 0), (B, roof(E), E), None, 34)], both); f.part([q4((-B, roof(E) + .12, E), (B, roof(E) + .12, E), (B, roof(0) + .12, 0), (-B, roof(0) + .12, 0), TOPR, 8)], both)
f.part(box(-B, B, YE - .16, YE + .2, E - .04, E + .05, WHITE, 'lr', 10), both); f.part(box(-.16, .16, 0, yc, CZ - .16, CZ + .16, COL, 'tu', 16), both); f.part(box(-B, B, yc, yc + .32, CZ - .1, CZ + .1, BEAM, 'lrt', 10), both); f.part([x for i, x in enumerate(rafter(0, .09, .46, .2, BEAM, 12))], both)

# a narrow island (7 m wide here): the same roof on one row of columns
E1, Y1, R1 = 3.8, 4.45, 5.05; roof1 = lambda z: R1 + (Y1 - R1) * abs(z) / E1
def slope(o, r, e, z0=0, den=(26, 12), cop=both, down=ribs((112, 114, 110), .2, .34, True), up=TOPR): # sheet from z0 to e, seen from below and from above
    o.part([q4((-B, r(e), e), (-B, r(z0), z0), (B, r(z0), z0), (B, r(e), e), down, den[0]), q4((-B, r(e) + .12, e), (B, r(e) + .12, e), (B, r(z0) + .12, z0), (-B, r(z0) + .12, z0), up, den[1])], cop)
def beam(o, x, w, Z, Y, H, p, den, cop): # across the platform: through the points (Z, Y) of its upper side, H deep there
    P = []
    for i in range(len(Z) - 1):
        a, c, ya, yc_, la, lc = Z[i], Z[i + 1], Y[i], Y[i + 1], Y[i] - H[i], Y[i + 1] - H[i + 1]
        P += [q4((x + w, lc, c), (x + w, la, a), (x + w, ya, a), (x + w, yc_, c), p, den), q4((x - w, la, a), (x - w, lc, c), (x - w, yc_, c), (x - w, ya, a), p, den), q4((x + w, la, a), (x + w, lc, c), (x - w, lc, c), (x - w, la, a), p, den)]
    o.part(P, cop)
ACR = [ID, MZ] + [then(mv(dx), m) for dx in (3.125, -3.125, -6.2) for m in (ID, MZ)]
o = obj('bay1', 30); slope(o, roof1, E1); o.part([*box(-B, B, Y1 - .16, Y1 + .2, E1 - .02, E1 + .05, WHITE, 'lr', 20)], both)
o.part(box(-B, B, R1 - .5, R1 - .12, -.11, .11, BEAM, 'lrt', 26))
for z in (.95, 2.0, 3.1): o.part(box(-B, B, roof1(z) - .1, roof1(z), z - .035, z + .035, BEAM2, 'lrt', 14), both)
beam(o, 0, .08, [0, .6, E1 - .15], [roof1(0) - .1, roof1(.6) - .1, roof1(E1 - .15) - .1], [.62, .42, .12], BEAM, 30, both); beam(o, 3.125, .04, [0, E1 - .15], [roof1(0) - .1, roof1(E1 - .15) - .1], [.12, .12], BEAM2, 14, [ID, MZ, then(mv(-6.25), ID), then(mv(-6.25), MZ), then(mv(-9.33), ID), then(mv(-9.33), MZ)])
yc1 = R1 - .5; o.part([*box(-.17, .17, 0, 2.0, -.17, .17, COL, 'tu', 60), *box(-.175, .175, 2.0, 2.34, -.175, .175, draw(hazard), 'tu', 60), *box(-.17, .17, 2.34, yc1, -.17, .17, COL, 'tu', 40), *box(-.24, .24, 0, .06, -.24, .24, BEAM2, 'u', 40), *box(-.13, .13, 1.15, 1.5, .17, .27, draw(sticker_box), 'b', 90), *box(-.22, .22, yc1 - .12, yc1, -.2, .2, BEAM, 't', 30)])
g = obj('glow1'); g.plain = True; LX1 = (-4.7, -1.6, 1.6, 4.7); g.part(box(-.62, .62, roof1(1.5) - .3, roof1(1.5) - .22, 1.45, 1.55, WHITE, 't', 4), [then(mv(x), m) for x in LX1 for m in both])

# a platform beside the track (7 m deep here, z from its edge): the roof rises toward the track, columns and a wall with windows at the back
YS, WS = 4.95, 7.0; roofS = lambda z: YS - .075 * z; ONE = [ID]
WALL = solid((206, 206, 200), 6, .12); FRAME = solid((168, 171, 172), 6)
o = obj('bayS', 30); slope(o, roofS, WS + .25, -.35, cop=ONE); o.part([*box(-B, B, roofS(-.35) - .14, roofS(-.35) + .2, -.42, -.35, WHITE, 'lr', 20), *box(-B, B, roofS(WS) - .1, roofS(WS) + .16, WS + .25, WS + .32, WHITE, 'lr', 12)])
for z in (.7, 1.9, 3.1, 4.3, 5.5): o.part(box(-B, B, roofS(z) - .1, roofS(z), z - .035, z + .035, BEAM2, 'lrt', 14))
beam(o, 0, .08, [-.25, 4.2, WS - .15], [roofS(-.25) - .1, roofS(4.2) - .1, roofS(WS) - .1], [.14, .34, .62], BEAM, 30, ONE); beam(o, 3.125, .04, [-.25, WS - .1], [roofS(-.25) - .1, roofS(WS) - .1], [.12, .16], BEAM2, 14, [ID, mv(-6.25), mv(-9.33)])
o.part([*box(-.16, .16, 0, 2.0, WS - .42, WS - .1, COL, 'tub', 50), *box(-.165, .165, 2.0, 2.34, WS - .425, WS - .1, draw(hazard), 'tu', 60, b=draw(hazard)), *box(-.16, .16, 2.34, roofS(WS) - .6, WS - .42, WS - .1, COL, 'tub', 34)]); o.part([q4((.16, 0, WS - .42), (-.16, 0, WS - .42), (-.16, 2.0, WS - .42), (.16, 2.0, WS - .42), COL, 50), q4((.16, 2.34, WS - .42), (-.16, 2.34, WS - .42), (-.16, 3.8, WS - .42), (.16, 3.8, WS - .42), COL, 34)])
def wall(o, z, y0, y1, bands, cop, den=26, inner=WALL): # a wall along the platform: bands of windows (left open, glass goes in) between them; seen from both sides
    ys = [y0] + [y for b_ in bands for y in b_] + [y1]
    for i in range(0, len(ys), 2): a_, c_ = ys[i], ys[i + 1]; o.part([q4((B, a_, z - .06), (-B, a_, z - .06), (-B, c_, z - .06), (B, c_, z - .06), inner, den), q4((-B, a_, z + .06), (B, a_, z + .06), (B, c_, z + .06), (-B, c_, z + .06), WALL, den * .6)] + ([q4((-B, c_, z + .06), (B, c_, z + .06), (B, c_, z - .06), (-B, c_, z - .06), FRAME, 12)] if i < len(ys) - 2 else []) + ([q4((-B, a_, z - .06), (B, a_, z - .06), (B, a_, z + .06), (-B, a_, z + .06), FRAME, 12)] if i else []), cop)
    for lo, hi in bands: o.part(box(-.03, .03, lo, hi, z - .045, z + .045, FRAME, 'tu', 14), [then(mv(-B + .06 + i * 2.0633), m) for i in range(7) for m in cop])
wall(o, WS, -.6, roofS(WS), [(1.05, 2.5)], ONE)
def pane(o, z, lo, hi, cop): o.part([q4((-B, lo, z), (B, lo, z), (B, hi, z), (-B, hi, z), None), q4((B, lo, z - .002), (-B, lo, z - .002), (-B, hi, z - .002), (B, hi, z - .002), None)], cop)
o = obj('baySG'); o.plain = True; pane(o, WS, 1.05, 2.5, ONE)
g = obj('glowS'); g.plain = True; g.part(box(-.62, .62, roofS(2.5) - .3, roofS(2.5) - .22, 2.45, 2.55, WHITE, 't', 4), [then(mv(x, roofS(z) - roofS(2.5), z - 2.5), ID) for x in LX1 for z in (1.3, 4.6)])

# a hall over tracks and platforms, as in the snow country (26 m wide here): steel frames, walls with two bands of windows
HH, YH, RH = 13.0, 7.7, 10.6; roofH = lambda z: RH - (RH - YH) * (abs(z) / HH) ** 1.7; ZH = [0, 4.5, 9.0, HH]
o = obj('hall', 16); HS = ribs((196, 198, 196), .5, .12, True); FRH = solid((214, 215, 212), 6)
for i in range(3): a_, c_ = ZH[i], ZH[i + 1]; o.part([q4((-B, roofH(c_), c_), (-B, roofH(a_), a_), (B, roofH(a_), a_), (B, roofH(c_), c_), HS, 16), q4((-B, roofH(c_) + .16, c_), (B, roofH(c_) + .16, c_), (B, roofH(a_) + .16, a_), (-B, roofH(a_) + .16, a_), TOPR, 8)], both)
beam(o, 0, .14, ZH, [roofH(z) - .05 for z in ZH], [.55, .55, .62, .95], FRH, 16, both); beam(o, 6.25 - .1, .07, ZH, [roofH(z) - .05 for z in ZH], [.28, .28, .3, .34], FRH, 12, both)
o.part([*box(-.14, .14, -1.4, YH - .5, HH - .62, HH - .06, FRH, 'tub', 16), q4((.14, -1.4, HH - .62), (-.14, -1.4, HH - .62), (-.14, YH - .5, HH - .62), (.14, YH - .5, HH - .62), FRH, 16)], both)
for z in (2.2, 6.6, 10.8): o.part(box(-B, B, roofH(z) - .2, roofH(z) - .02, z - .05, z + .05, FRH, 'lrt', 9), both)
wall(o, HH, -1.6, YH, [(1.0, 2.6), (4.6, 6.6)], both, 14)
o = obj('hallG'); o.plain = True; pane(o, HH, 1.0, 2.6, both); pane(o, HH, 4.6, 6.6, both)
g = obj('glowH'); g.plain = True; g.part(box(-.75, .75, 6.92, 7.0, 6.92, 7.08, WHITE, '', 4), [then(mv(x, dy, dz), m) for x in (-4.7, -1.6, 1.6, 4.7) for dy, dz in ((0, 0), (.0, 2.9)) for m in both])

# the edge: door boxes, sliding panels with glass, railings between the doors
o = obj('gbox', 130); o.part([*cbox(-.3, .3, 0, 1.32, .12, .47, .035, steel((.03, .57)), 'u'), *box(-.27, .27, 1.32, 1.335, .16, .43, DARK, 'u', 40), *box(-.08, .08, 1.12, 1.2, .47, .478, draw(lambda d, W, H, u: (d.rectangle([0, 0, W, H], fill=(30, 32, 36)), d.rectangle([W * .1, H * .25, W * .9, H * .75], fill=(230, 90, 40)))), 'b', 90)])
PL = 2.3
def caution(d, W, H, u): d.rectangle([0, 0, W, H], fill=(246, 206, 38)); d.polygon([(.03 * u, H * .85), (.075 * u, H * .15), (.12 * u, H * .85)], fill=(24, 24, 24)); [d.rectangle([(.16 + i * .055) * u, H * .3, (.195 + i * .055) * u, H * .7], fill=(24, 24, 24)) for i in range(int((W / u - .2) / .055))]
ALU = steel((), (186, 189, 192)); z0, z1 = .035, .095
o = obj('leaf', 70); o.part([*box(0, PL, 1.06, 1.17, z0, z1, ALU), *box(0, PL, .12, .24, z0, z1, ALU), *box(.06, PL, .62, .69, z0, z1, ALU, 'lr'), *box(0, .07, .24, 1.06, z0, z1, DARK, 'tu'), *box(PL - .07, PL, .24, 1.06, z0, z1, ALU, 'tu'), *box(1.15, 1.2, .24, 1.06, z0 + .01, z1 - .01, ALU, 'tu'), q4((.2, 1.065, z1 + .003), (.72, 1.065, z1 + .003), (.72, 1.15, z1 + .003), (.2, 1.15, z1 + .003), draw(caution), 130)])
o = obj('leafG'); o.plain = True; o.part([q4((.05, .2, .065), (PL - .05, .2, .065), (PL - .05, 1.1, .065), (.05, 1.1, .065), None), q4((PL - .05, .2, .064), (.05, .2, .064), (.05, 1.1, .064), (PL - .05, 1.1, .064), None)])
FL = 2.4; o = obj('rail', 60); o.part([*box(-FL / 2, FL / 2, 1.1, 1.16, .26, .32, INOX, 'lr'), *box(-FL / 2, FL / 2, .1, .14, .275, .305, INOX, 'lr', 30), *box(-FL / 2, -FL / 2 + .06, 0, 1.1, .26, .32, INOX, 'tu')])
nb = 19; o.part(box(-.009, .009, .14, 1.1, .28, .3, steel((), (190, 192, 193)), 'tu', 40), [mv(-FL / 2 + (i + 1.4) * (FL - .06) / (nb + .4)) for i in range(nb)])
o = obj('railF', 20); o.part([*box(-FL / 2, FL / 2, 1.09, 1.17, .25, .33, INOX, 'lru'), *box(-FL / 2, FL / 2, .08, .15, .27, .31, INOX, 'lrut'), *box(-FL / 2, -FL / 2 + .07, 0, 1.1, .26, .32, INOX, 'tu')])
o = obj('railFG'); o.plain = True; o.part([q4((-FL / 2, .1, .29), (FL / 2, .1, .29), (FL / 2, 1.1, .29), (-FL / 2, 1.1, .29), None), q4((FL / 2, .1, .289), (-FL / 2, .1, .289), (-FL / 2, 1.1, .289), (FL / 2, 1.1, .289), None)])

# what hangs from the canopy; the writing on it is drawn by the page. The origin is the middle of the sign
FR = solid((44, 46, 50), 5); GREY = solid((150, 153, 154), 6)
o = obj('hname', 40); o.part(box(-1.62, 1.62, -.40, .40, -.075, .075, FR)); o.part(box(1.2, 1.24, .40, 1.3, -.02, .02, BEAM2, 'tu', 16), both[:1] + [MX])
o = obj('hnum', 40); o.part(box(-1.32, 1.32, -.25, .25, -.09, .09, FR)); o.part(box(.95, .99, .25, 1.3, -.02, .02, BEAM2, 'tu', 16), [ID, MX])
o = obj('hled', 40); o.part([*box(-.98, .98, -.31, .31, -.11, .11, solid((174, 172, 164), 6)), *box(-1.0, 1.0, .31, .34, -.13, .17, BEAM2)]); o.part(box(.7, .74, .34, 1.3, -.02, .02, BEAM2, 'tu', 16), [ID, MX])

o = obj('rod', 16); o.part(box(.7, .73, 1.25, 6.4, -.015, .015, BEAM2, 'tu', 8), [ID, MX])

# things on the floor
def seat(n=7, m=6): # a moulded seat, back toward -z
    V = []
    for i in range(n + 1):
        t = i / n
        if t < .55: s = t / .55; z, y = .42 - .40 * s, .43 - .035 * math.sin(s * math.pi) - .02 * s + (.0 if s > .12 else -.03 * (1 - s / .12))
        else: s = (t - .55) / .45; z, y = .02 - .10 * s - .05 * (1 - s) * math.sin(s * math.pi), .41 + .40 * s
        V.append([(-.225 + .45 * j / m, y + .025 * (abs(j / m - .5) * 2) ** 3 * (1 if t < .55 else 0), z + (.045 * (abs(j / m - .5) * 2) ** 3 if t >= .5 else 0)) for j in range(m + 1)])
    top = [([V[i][j], V[i][j + 1], V[i + 1][j + 1], V[i + 1][j]], seat_paint, 40) for i in range(n) for j in range(m)]
    D = [[(x, y - .02, z - .02) for x, y, z in r] for r in V]; und = [([D[i][j + 1], D[i][j], D[i + 1][j], D[i + 1][j + 1]], seat_paint, 14) for i in range(0, n) for j in range(m)]
    rim = [([D[0][j], D[0][j + 1], V[0][j + 1], V[0][j]], seat_paint, 14) for j in range(m)] + [([D[n][j + 1], D[n][j], V[n][j], V[n][j + 1]], seat_paint, 14) for j in range(m)] + [([D[i + 1][0], D[i][0], V[i][0], V[i + 1][0]], seat_paint, 14) for i in range(n)] + [([D[i][m], D[i + 1][m], V[i + 1][m], V[i][m]], seat_paint, 14) for i in range(n)]
    return top + und + rim
o = obj('bench', 60); XS = (-.78, -.26, .26, .78); o.smooth = 1; o.part([([(x + XS[0], y, z + .1) for x, y, z in q], p, d) for q, p, d in seat(6, 4)], [then(mv(x - XS[0]), r) for x in XS for r in (ID, RT)])
o.part([*box(-1.05, 1.05, .3, .37, .16, .24, DARK, '', 30)], [ID, RT]); o.part([*box(.62, .68, .03, .33, -.3, .3, DARK, 'u', 30), *box(.58, .72, 0, .03, -.36, .36, DARK, 'u', 30)], [ID, MX])
o = obj('vends', 90); body = [((236, 238, 238), (32, 110, 190), 1), ((190, 36, 40), (240, 240, 236), 2), ((34, 92, 160), (240, 240, 236), 3)]
for i, (c, a, sd) in enumerate(body): x = -2.35 + i * 1.12; o.part(box(x, x + 1.06, .05, 1.88, -.3, .45, solid(c, 5), 'ub', 24, f=draw(vending(c, a, sd)), t=solid((120, 122, 124), 5))); o.parts[-1][0][0] = (*o.parts[-1][0][0][:2], 170)
o.part([*box(-2.35, 1.0, 0, .05, -.28, .42, DARK, 'u', 20), *box(-2.4, 1.05, 0, 2.0, -.42, -.32, WHITE, 'uf', 40, b=draw(timetable)), *box(-2.4, 1.05, 1.92, 2.0, -.32, -.3, WHITE, 'ub', 10)]); o.part(box(1.15, 2.35, 0, 1.0, -.3, .3, steel(), 'ub', 60, f=draw(bins), b=INOX) + [q4((2.35, 0, -.3), (1.15, 0, -.3), (1.15, 1.0, -.3), (2.35, 1.0, -.3), draw(bins), 60)])
def booth(name, L, W, H, front, band, wall, floorless=True):
    o = obj(name, 60); l, w = L / 2, W / 2
    o.part([*box(-l, l, 0, H, -w, w, wall, 'uft', 34, b=wall) , q4((-l, 0, w), (l, 0, w), (l, H - .42, w), (-l, H - .42, w), front, 84)] , [ID]); o.parts[-1] = ([x for i, x in enumerate(o.parts[-1][0]) if i != 0], [ID]) # the back is the front again, turned round
    o.part([q4((-l, 0, w), (l, 0, w), (l, H - .42, w), (-l, H - .42, w), front, 84)], [RT]); o.part([*box(-l - .05, l + .05, H - .42, H, -w - .1, w + .1, band, '', 26)]); return o
def kiosk_front(d, W, H, u):
    goods(4)(d, W, H * .60, u); d.rectangle([0, H * .60, W, H * .64], fill=(120, 124, 128)); d.rectangle([0, H * .64, W, H], fill=(226, 228, 228)); n = int(W / u / .9)
    for i in range(n): x = i * W / n; d.rectangle([x + .03 * u, H * .67, x + W / n - .03 * u, H * .95], fill=[(238, 240, 240), (214, 222, 230)][i % 2])
    for x in (0, .335, .665, 1): d.rectangle([W * x - .035 * u, 0, W * x + .035 * u, H], fill=(150, 154, 156))
k_ = booth('kiosk', 5.2, 2.3, 2.75, draw(kiosk_front), solid((36, 74, 140), 4), solid((214, 216, 214), 6))
k_.part([*box(-2.5, 2.5, .86, .93, 1.15, 1.42, solid((236, 236, 232), 5), 'b', 50), *box(-2.5, 2.5, .2, .86, 1.15, 1.36, draw(lambda d, W, H, u: (d.rectangle([0, 0, W, H], fill=(240, 200, 60)), goods(2, (150, 154, 158))(d, W, H, u))), 'bt', 70)], [ID, RT])
booth('noodle', 5.6, 2.3, 2.75, draw(noodle_front), solid((60, 38, 28), 5), solid((92, 62, 44), 7))
o = obj('wait', 50); l, w, H = 3.9, 1.15, 2.6; FRM = solid((198, 201, 202), 5)
o.part([*box(-l, l, 2.32, H, -w, w, WHITE, '', 24), *box(-l, l, 0, .1, -w, w, solid((110, 112, 112), 5), 'u', 16)]); o.part(box(-l, -l + .06, .1, 2.32, w - .06, w, FRM, 'tu', 24), [then(mv(i * (2 * l - .06) / 6), r) for i in range(7) for r in (ID, RT)]); o.part(box(-l, l, .1, .5, w - .045, w - .015, FRM, 'lrtu', 24), [ID, RT]); o.part(box(-l + .06, l - .06, .5, .55, w - .06, w, FRM, 'lr', 16), [ID, RT])
o.part([*box(-2.6, 2.6, .34, .44, -.62, -.18, solid((66, 92, 126), 6), '', 40), *box(-2.6, 2.6, .44, .86, -.18, -.08, solid((66, 92, 126), 6), 'u', 40), *box(-2.4, -2.3, .1, .34, -.5, -.2, DARK, 'tu', 20), *box(2.3, 2.4, .1, .34, -.5, -.2, DARK, 'tu', 20)], [ID, RT])
o = obj('waitG'); o.plain = True; o.part([q4((-l, .5, w - .03), (l, .5, w - .03), (l, 2.32, w - .03), (-l, 2.32, w - .03), None), q4((l, .5, w - .031), (-l, .5, w - .031), (-l, 2.32, w - .031), (l, 2.32, w - .031), None)], [ID, RT]); o.part([q4((l - .02, .1, w), (l - .02, .1, -w), (l - .02, 2.32, -w), (l - .02, 2.32, w), None), q4((l - .021, .1, -w), (l - .021, .1, w), (l - .021, 2.32, w), (l - .021, 2.32, -w), None)], [ID, RT])

# ---------- lay the faces out in the picture ----------
sub = lambda a, b: tuple(x - y for x, y in zip(a, b)); ln = lambda v: math.sqrt(sum(x * x for x in v))
RECT = []; 
for o in OBJ:
    if getattr(o, 'plain', 0): continue
    for pi, (Q, C) in enumerate(o.parts):
        for qi, (P, paint, d) in enumerate(Q): d = d or o.den; w = max(ln(sub(P[1], P[0])), ln(sub(P[2], P[3]))); h = max(ln(sub(P[3], P[0])), ln(sub(P[2], P[1]))); RECT.append([o, pi, qi, max(2, round(w * d)), max(2, round(h * d)), d])
def pack(M=2):
    rot = lambda r: (r[3], r[4]) if r[3] >= r[4] else (r[4], r[3]); L = sorted(range(len(RECT)), key=lambda i: -rot(RECT[i])[1]); x = y = rowh = 0; out = {}
    for i in L:
        w, h = rot(RECT[i])
        if x + w + 2 * M > S: x = 0; y += rowh; rowh = 0
        if y + h + 2 * M > S: return None
        out[i] = (x + M, y + M, RECT[i][3] < RECT[i][4]); x += w + 2 * M; rowh = max(rowh, h + 2 * M)
    print('atlas used to', y + rowh, 'of', S, len(RECT), 'faces'); return out
POS = pack(); assert POS, 'the picture is too small'
UV = {}; ALB = np.ones((S, S, 3)) * 128; MASK = np.zeros((S, S), bool)
for i, (o, pi, qi, w, h, d) in enumerate(RECT):
    x, y, rot = POS[i]; paint = o.parts[pi][0][qi][1]; UV[(o.name, pi, qi)] = (x, y, w, h, rot)
    if paint is None: continue
    im = np.clip(paint(w, h, d), 0, 255); im = np.rot90(im) if rot else im; hh, ww = im.shape[:2]; ALB[y:y + hh, x:x + ww] = im; MASK[y:y + hh, x:x + ww] = True
def uvq(o, pi, qi): # corners p0..p3 (lower left, lower right, upper right, upper left) in the picture, counted from its lower left
    x, y, w, h, rot = UV[(o.name, pi, qi)]; e = .5; c = [(e, h - e), (w - e, h - e), (w - e, e), (e, e)]
    if rot: c = [(b, w - a) for a, b in c] # np.rot90 turns it a quarter to the left
    return [((x + a) / S, 1 - (y + b) / S) for a, b in c]

import bpy
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def mesh(name, faces, uvs, at=(0, 0, 0), smooth=False):
    V, F, idx = [], [], {}
    for P in faces:
        f = []
        for p in P:
            k = tuple(round(c, 5) for c in p) if smooth else len(V)
            if k not in idx or not smooth: idx[k] = len(V); V.append((p[0] + at[0], -(p[2] + at[2]), p[1] + at[1]))
            f.append(idx[k])
        F.append(f)
    m = bpy.data.meshes.new(name); m.from_pydata(V, [], F); u = m.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', [c for q in uvs for t in q for c in t]); m.polygons.foreach_set('use_smooth', [smooth] * len(F)); m.update(); ob = bpy.data.objects.new(name, m); sc.collection.objects.link(ob); return ob
def faces(o, first): # the first copy of every part (what is baked), or the others (which only cast shade)
    F, U = [], []
    for pi, (Q, C) in enumerate(o.parts):
        for t, flip in (C[:1] if first else C[1:]) if first is not None else C:
            for qi, (P, paint, d) in enumerate(Q):
                p = [t(c) for c in P]; u = uvq(o, pi, qi) if not getattr(o, 'plain', 0) else [(0, 0), (1, 0), (1, 1), (0, 1)]
                if flip: p = [p[1], p[0], p[3], p[2]]; u = [u[1], u[0], u[3], u[2]]
                F.append(p); U.append(u)
    return F, U
AO = np.ones((S, S))
if not FAST:
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 48; sc.world = bpy.data.worlds.new('w'); sc.world.light_settings.distance = 1.6; sc.render.bake.margin = 3; sc.render.bake.use_clear = False
    img = bpy.data.images.new('ao', S, S, float_buffer=True); img.colorspace_settings.name = 'Non-Color'; img.pixels.foreach_set(np.ones(S * S * 4, 'f')); mt = bpy.data.materials.new('m'); mt.use_nodes = True; nd = mt.node_tree.nodes.new('ShaderNodeTexImage'); nd.image = img; mt.node_tree.nodes.active = nd
    T = []; fl = lambda x: ([[(x - 9, -.001, 9), (x + 9, -.001, 9), (x + 9, -.001, -9), (x - 9, -.001, -9)]], [[(0, 0)] * 4])
    for i, o in enumerate([o for o in OBJ if not getattr(o, 'plain', 0) and not getattr(o, 'far', 0)]):
        at = (i * 60, 0, 0); a = mesh('t' + o.name, *faces(o, True), at); a.data.materials.append(mt); T.append(a); F, U = faces(o, False)
        if F: mesh('c' + o.name, F, U, at)
        if not o.name.startswith('h'): mesh('f' + o.name, *fl(i * 60))
        if o.name in ('bay', 'bay1', 'bayS', 'hall'):
            for s in (-12.5, 12.5): F, U = faces(o, None); mesh('n', F, U, (at[0] + s, 0, 0))
    for a in T: a.select_set(True)
    bpy.context.view_layer.objects.active = T[0]; bpy.ops.object.bake(type='AO'); px = np.empty(S * S * 4, 'f'); img.pixels.foreach_get(px); AO = px.reshape(S, S, 4)[::-1, :, 0]
SHD = .30 + .70 * np.clip(AO, 0, 1) ** 1.15; PIC = np.clip(ALB * SHD[..., None], 0, 255)
# the far canopy's sheet: the near one seen straight from below, with its beams, taken face by face
fo = next(o for o in OBJ if o.name == 'bayF'); x, y, w, h, rot = UV[('bayF', 0, 0)]; bo = next(o for o in OBJ if o.name == 'bay'); buf = np.zeros((h, w, 3)); zb = np.full((h, w), 1e9); F, U = faces(bo, None)
for P, u in zip(F, U): # seen from below: x to the right (as the far face has it), z from the edge to the ridge
    n = np.cross(np.subtract(P[1], P[0]), np.subtract(P[3], P[0]))
    if n[1] >= -1e-6 or max(p[1] for p in P) < yc - .01: continue
    A = np.array([[(p[2]) / E * w if False else 0, 0] for p in P]); X = [(p[0] + B) / (2 * B) for p in P]; Z = [p[2] / E for p in P]
    # far face: p0 = (-B, edge), p1 = (-B, ridge), so u runs from the edge to the ridge and v along the platform
    q = [((1 - Z[i]) * w, (1 - X[i]) * h) for i in range(4)]; x0, x1 = max(0, int(min(a for a, _ in q))), min(w, int(max(a for a, _ in q)) + 1); y0, y1 = max(0, int(min(a for _, a in q))), min(h, int(max(a for _, a in q)) + 1)
    if x1 <= x0 or y1 <= y0: continue
    M_ = np.array([[*q[k], 1] for k in range(3)]); Mu = np.linalg.pinv(M_) @ np.array([[u[k][0], 1 - u[k][1], P[k][1]] for k in range(3)]); yy, xx = np.mgrid[y0:y1, x0:x1]; r = np.stack([xx + .5, yy + .5, np.ones_like(xx)], -1) @ Mu
    ins = np.ones(xx.shape, bool)
    for tri in [(0, 1, 2, 3)]:
        s = None
        for k in range(4): a, c = q[k], q[(k + 1) % 4]; e = (c[0] - a[0]) * (yy + .5 - a[1]) - (c[1] - a[1]) * (xx + .5 - a[0]); s = e if s is None else s; ins &= (e >= -1e-6)
    if not ins.any():
        ins = np.ones(xx.shape, bool)
        for k in range(4): a, c = q[k], q[(k + 1) % 4]; e = (c[0] - a[0]) * (yy + .5 - a[1]) - (c[1] - a[1]) * (xx + .5 - a[0]); ins &= (e <= 1e-6)
    ok = ins & (r[..., 2] < zb[y0:y1, x0:x1]); su = np.clip((r[..., 0] * S).astype(int), 0, S - 1); sv = np.clip((r[..., 1] * S).astype(int), 0, S - 1); buf[y0:y1, x0:x1][ok] = PIC[sv, su][ok]; zb[y0:y1, x0:x1][ok] = r[..., 2][ok]
for lx in LX: # the lamps
    for lz in LZ: cx, cy = (1 - lz / E) * w, (1 - (lx + B) / (2 * B)) * h; dx, dy = .06 / E * w, .64 / (2 * B) * h; buf[int(cy - dy):int(cy + dy), int(cx - dx):int(cx + dx) + 1] = 250
if rot: buf = np.rot90(buf)
PIC[y:y + buf.shape[0], x:x + buf.shape[1]] = buf; MASK[y:y + buf.shape[0], x:x + buf.shape[1]] = True
# what lies between the pieces takes the colour of its neighbours, so no line shows when the picture is made smaller
im = PIC.copy(); m = MASK.copy()
for _ in range(6):
    acc = np.zeros_like(im); cnt = np.zeros((S, S))
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): acc += np.roll(im * m[..., None], (dy, dx), (0, 1)); cnt += np.roll(m, (dy, dx), (0, 1))
    n = ~m & (cnt > 0); im[n] = acc[n] / cnt[n][:, None]; m |= n
Image.fromarray(np.clip(im, 0, 255).astype('uint8')).save(os.path.join(OUT, 'kit.webp'), quality=86, method=6)
for ob in list(bpy.data.objects): bpy.data.objects.remove(ob)
for o in OBJ: ob = mesh(o.name, *faces(o, None), smooth=bool(getattr(o, 'smooth', 0))); print(f'{o.name:8s} {2 * len(ob.data.polygons):5d} triangles'); 
for ob in bpy.data.objects:
    if ob.name == 'bench': # only the seats are round
        for p in ob.data.polygons: p.use_smooth = p.area < .02
    ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'kit.glb'), export_format='GLB', export_materials='NONE', export_yup=True, export_apply=False, export_normals=True, export_texcoords=True)
print({f: os.path.getsize(os.path.join(OUT, f)) for f in ('kit.glb', 'kit.webp')})
