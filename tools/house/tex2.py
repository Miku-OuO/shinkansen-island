# More surfaces, made the same way as those in tex.py: python tex2.py OUTDIR [slate metal siding parts2]
#   slate.png, metal.png: roofs of slate shingles and of metal with standing seams, to the scale of tile.png; siding.png: boarded walls; parts2.png: windows and doors of newer houses, shutters, shop fronts
import sys, math, numpy as np
from tex import *
W0, H0 = 2.2, 2.115; HOLE = 8
def even(im, mean=.56, con=1., grain=.03, seed=1): # one grey picture with a given mean, without large patches
    L = im.mean(2) ** 2.2; L = (L / L.mean()) ** con; L = L * (1 + grain * pnoise(seed, 1, 7) + grain * .8 * pnoise(seed + 1, 8, 60) + grain * .5 * pnoise(seed + 2, 40, 200)); return L * mean / L.mean()
def square(path, w, h, spp=64): im = shoot(path, w, w, spp, S); k = int(round(h / w * S)); return np.asarray(Image.fromarray((im[S - k:] * 255).astype('u1')).resize((S, S), Image.LANCZOS), float) / 255
def slate(): # 化粧スレート: 11 courses, pieces 44 cm wide, each course set off from the one below
    clear(); r = np.random.default_rng(2); m = [mat('s%d' % i, v, .8, noise=.08) for i, v in enumerate((0xa2a2a2, 0xb0b0b0, 0xbababa, 0xaaaaaa))]; ny = 11; h = H0 / ny; off = r.uniform(0, .44, ny); k = r.integers(0, 4, (ny, 5))
    for j in range(-1, ny + 1):
        for i in range(-1, 7):
            x = (i * .44 + off[j % ny]) - .44; c = k[j % ny, (i - 1) % 5]; o = box(m[c], x + .003, x + .437, j * h - .01, (j + 1) * h + .02, 0, .012); o.rotation_euler = (-.085, 0, 0); o.location = (0, 0, .02 + (j * h) * 0.085)
    world(0xffffff, 0xe8eef4, 0x8a8a86, .5); sun(140, 40, 1.7, 8); L = even(square('/tmp/hw/_s.png', W0, H0), con=1.5, grain=.03, seed=11); save('slate', np.repeat(np.clip(L, 0, 1)[..., None], 3, 2) ** (1 / 2.2), TINT)
def metal(): # 立平葺き: sheets 44 cm wide with a seam standing up between them
    clear(); m = mat('m', 0xb8b8b8, .45, .0); box(m, -1, 4, -1, 4, -.05, 0); [box(m, i * .44 - .013, i * .44 + .013, -1, 4, 0, .028, .004) for i in range(-1, 7)]; [box(m, i * .44 + .215, i * .44 + .225, -1, 4, 0, .003, .001) for i in range(-1, 7)]
    world(0xffffff, 0xe8eef4, 0x8a8a86, .5); sun(140, 40, 1.7, 8); L = even(square('/tmp/hw/_m.png', W0, H0), con=1.25, grain=.018, seed=21); s = np.repeat(pnoise(25, 3, 40)[:1], S, 0); L *= 1 + .02 * s; save('metal', np.repeat(np.clip(L, 0, 1)[..., None], 3, 2) ** (1 / 2.2), TINT)
def siding(): # 窯業系サイディング: boards 45 cm high with two lines pressed in, joints every 3 m or so; 4 m across, 9 boards
    clear(); r = np.random.default_rng(5); m = [mat('b%d' % i, v, .8, noise=.03) for i, v in enumerate((0xdadada, 0xe0e0e0, 0xe6e6e6))]; h = 4 / 9 / 3; box(mat('bk', 0x777777, .9), -1, 6, -1, 6, -.1, -.02)
    for j in range(-2, 29):
        a = [0.] + sorted(((j // 3 % 9) * 1.37 % 4 + q) % 4 for q in (0, 2)) + [4.]
        for x0, x1 in zip(a, a[1:]):
            for q in (-4, 0, 4): box(m[(j // 3) * 7 % 3], x0 + q + .002, x1 + q - .002, j * h + .006, (j + 1) * h, -.03, 0, .005)
    world(0xffffff, 0xe8eef4, 0x9a9a96, .75); sun(140, 50, 1.1, 14); L = even(shoot('/tmp/hw/_d.png', 4, 4, 48), .86, 1.1, .012, 31); save('siding', np.repeat(np.clip(L, 0, 1)[..., None], 3, 2) ** (1 / 2.2), TINT)
# ---------- 1 px = 1 cm: name -> x, y (from the top left), width, height in metres
RECT2 = dict(ML=(.05, .05, 1.7, 2.05), MD=(1.82, .05, .95, 2.2), GS=(2.85, .05, 2.2, 2.2), MA=(.05, 2.32, 1.7, 1.1), MV=(1.82, 2.32, .5, 1.15), MS=(2.42, 2.32, .75, .7), SF=(3.25, 2.32, 1.82, 2.3), PN=(.05, 3.5, 1.1, 1.05), MB=(1.25, 3.6, 1.05, .8), AP=(2.42, 3.1, .78, 1.98),
             grey=(.05, 4.75, .3, .3), black=(.42, 4.75, .3, .3), cream=(.79, 4.75, .3, .3), silver=(1.16, 4.75, .3, .3), cap=(1.53, 4.75, .3, .3), sign=(1.9, 4.6, .45, .45), deck=(3.25, 4.72, 1.0, .35), bars=(4.35, 4.72, .7, .35))
class Pic: # things in front of a wall, seen from straight ahead: once in light, once by the kind of surface
    def __init__(s): clear(); s.c = {}
    def k(s, o, v): s.c[o.name] = v; return o
    def shot(s, name, w, h, spp, light, post=None, up=False):
        light(); sq = up; im = shoot(f'/tmp/hw/_{name}.png', w, w if not up else h, spp) if not up else grab(f'/tmp/hw/_{name}.png', w, h, spp); E = {v: emis('e%d' % v, v / 255) for v in (TINT, FIX, GLASS, HOLE)}; q = bpy.context.scene; q.world.node_tree.nodes['Background'].inputs[1].default_value = 0
        for o in q.objects:
            if o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(E[s.c.get(o.name, FIX)])
        q.cycles.samples = 16; q.cycles.use_denoising = False; q.view_settings.view_transform = 'Raw'; q.render.filepath = f'/tmp/hw/_{name}c.png'; bpy.ops.render.render(write_still=True); a = np.asarray(Image.open(q.render.filepath).convert('L'), float); return im, a
def grab(path, w, h, spp): # the square picture of something that is w wide and h high
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = spp; s.cycles.use_denoising = True; s.render.resolution_x = s.render.resolution_y = S; s.render.pixel_aspect_x = 1; s.view_settings.view_transform = 'Standard'; s.cycles.max_bounces = 6; s.cycles.transparent_max_bounces = 8; s.render.filter_size = 1.2
    s.render.pixel_aspect_x, s.render.pixel_aspect_y = (w / h, 1) if w > h else (1, h / w); c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = max(w, h); o = bpy.data.objects.new('c', c); o.location = (w / 2, h / 2, 9); bpy.context.collection.objects.link(o); s.camera = o; s.render.image_settings.file_format = 'PNG'; s.render.filepath = path; bpy.ops.render.render(write_still=True); return np.asarray(Image.open(path).convert('RGB'), float) / 255
class Mats:
    def __init__(s): s.bk = mat('bk', 0x15161a, .5); s.wh = mat('wh', 0xe2e3e0, .5); s.gy = mat('gy', 0x8f9498, .5, .3); s.sv = mat('sv', 0xb9bdbf, .4, .4); s.cur = mat('cur', 0xe0dccf, .95); s.cur2 = mat('cur2', 0xa9b4b8, .95); s.gl = glassm(.17); s.fr = mat('fr', 0xc4cecf, .6); s.wd = mat('wd', 0x5d4030, .5, noise=.15); s.cr = mat('cr', 0xd9cfba, .7); s.rm = mat('rm', 0x3a3936, .95); s.cc = mat('cc', 0x9c9a94, .95, noise=.1); s.tn = mat('tn', 0xbababa, .6); s.nv = mat('nv', 0x33507c, .5)
def sash(K, M, x0, x1, y0, y1, z, m, cols=2, seen=('lace', 'half'), f=.04): # a window: frame, sashes, glass, curtains, the dark room behind
    [K(box(m, *q, z - .06, z + .03, .004), FIX) for q in ((x0, x0 + f, y0, y1), (x1 - f, x1, y0, y1), (x0, x1, y0, y0 + f), (x0, x1, y1 - f, y1))]; w = (x1 - x0 - 2 * f) / cols; K(box(M.rm, x0 + f, x1 - f, y0 + f, y1 - f, z - 1.2, z - 1.19), GLASS)
    for i in range(cols):
        a, b = x0 + f + i * w - (.015 if i else 0), x0 + f + (i + 1) * w + (.015 if i < cols - 1 else 0); d = z - .02 - .03 * (i % 2); [K(box(m, *q, d - .02, d, .003), FIX) for q in ((a, a + f, y0 + f, y1 - f), (b - f, b, y0 + f, y1 - f), (a, b, y0 + f, y0 + f * 2), (a, b, y1 - f * 2, y1 - f))]
        s = seen[i % len(seen)]
        if s == 'frost': K(box(M.fr, a + f, b - f, y0 + f, y1 - f, d - .015, d - .012), GLASS); continue
        K(box(M.gl, a + f, b - f, y0 + f, y1 - f, d - .015, d - .012), GLASS); c = M.cur2 if s == 'dark' else M.cur
        if s == 'none': continue
        p, q = (a, b) if s == 'lace' else (a, a + (b - a) * .4) if s == 'dark' else (a + (b - a) * .5, b); n = 60; P = [(p + (q - p) * i / n, y, z - .22 + .02 * math.sin(i * 1.15)) for i in range(n + 1) for y in (y0, y1)]; K(mesh('c', P, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], c, True), GLASS)
def mirror(im, a, x, y, w, h, W, H, k=1.): # what the panes mirror: sky above, the houses opposite below
    yy, xx = np.mgrid[0:S, 0:S] / S; xx = xx * W; yy = yy * H; m = ((xx >= x) & (xx < x + w) & (yy >= y) & (yy < y + h))[..., None] * np.clip((FIX - a) / (FIX - GLASS), 0, 1)[..., None]; v = (yy - y) / h; e = 1 / (1 + np.exp((v - .42 - .10 * np.sin((xx - x) * 2.1 + w)) * 14)); return im * (1 - m) + m * (im * (.70 + .30 * e)[..., None] + k * e[..., None] * np.array([.10, .125, .15]))
def day(): world(0xc4d2de, 0xf2f4f2, 0x59614f, .95); sun(-20, 55, 1.7, 8)
def parts2():
    p = Pic(); K = p.k; M = Mats(); T = 5.12; K(box(M.cc, -1, 7, -1, 7, -1.6, -1.5), FIX)
    def at(n): x, y, w, h = RECT2[n]; return x, T - y - h, w, h
    for n, m, c, s in (('ML', M.bk, 2, ('half', 'lace')), ('MA', M.bk, 2, ('lace', 'half')), ('MV', M.bk, 1, ('lace',)), ('MS', M.bk, 1, ('frost',)), ('MB', M.sv, 2, ('frost', 'frost'))): x, y, w, h = at(n); sash(K, M, x, x + w, y, y + h, 0, m, c, s)
    x, y, w, h = at('MB'); [K(box(M.sv, x + .04 + i * (w - .08) / 9 - .008, x + .04 + i * (w - .08) / 9 + .008, y, y + h, .05, .066), FIX) for i in range(10)]; [K(box(M.sv, x, x + w, q - .012, q + .012, .045, .06), FIX) for q in (y + .1, y + h - .1)]
    x, y, w, h = at('MD'); [K(box(M.bk, *q, -.05, .03, .005), FIX) for q in ((x, x + .05, y, y + h), (x + w - .05, x + w, y, y + h), (x, x + w, y + h - .05, y + h), (x, x + w, y, y + .03))]; K(box(M.wd, x + .05, x + w - .05, y + .03, y + h - .05, -.06, -.03), FIX); [K(box(M.wd, x + .05 + i * .106, x + .05 + (i + 1) * .106 - .006, y + .03, y + h - .05, -.03, -.018, .004), FIX) for i in range(8)]; K(box(M.fr, x + .22, x + .32, y + .35, y + h - .3, -.03, -.012), GLASS); K(box(M.sv, x + w - .17, x + w - .135, y + .75, y + 1.45, -.01, .05, .012), FIX)
    x, y, w, h = at('GS'); [K(box(M.sv, *q, -.02, .04, .005), FIX) for q in ((x, x + .06, y, y + h), (x + w - .06, x + w, y, y + h), (x, x + w, y + h - .22, y + h))]; [K(box(M.sv, x + .06, x + w - .06, y + i * .08, y + i * .08 + .076, -.05, -.02 - .004 * (i % 2), .012), FIX) for i in range(25)]; K(box(M.gy, x + w / 2 - .1, x + w / 2 + .1, y + .55, y + .59, -.02, .0), FIX)
    x, y, w, h = at('SF'); [K(box(M.sv, *q, -.05, .02, .005), FIX) for q in ((x, x + .05, y, y + h), (x + w - .05, x + w, y, y + h), (x + w / 2 - .03, x + w / 2 + .03, y, y + h), (x, x + w, y + h - .06, y + h), (x, x + w, y, y + .12), (x, x + w, y + 1.95, y + 2.0))]; K(box(M.gl, x, x + w, y, y + h, -.03, -.025), GLASS); K(box(M.rm, x, x + w, y, y + h, -1.3, -1.29), GLASS); r = np.random.default_rng(8)
    for j in range(3):
        K(box(M.cr, x + .1, x + w - .1, y + .3 + j * .5, y + .33 + j * .5, -.8, -.4), GLASS)
        for i in range(12): c = mat('g', int(r.integers(0x50, 0xd0)) << 16 | int(r.integers(0x50, 0xc0)) << 8 | int(r.integers(0x50, 0xc0)), .6); q = x + .12 + i * .135; K(box(c, q, q + .11, y + .33 + j * .5, y + .5 + j * .5 + r.uniform(0, .18), -.65, -.45), GLASS)
    x, y, w, h = at('PN'); K(box(M.sv, x - .02, x + w + .02, y - .02, y + h + .02, -.05, -.02), FIX); [K(box(M.wh, x + i * w / 1 - .0, x + (i + 1) * w - .0, y + .06, y + h - .05, -.02, .0, .004), FIX) for i in range(1)]; [K(box(M.sv, x - .02, x + w + .02, *q, .0, .03, .004), FIX) for q in ((y, y + .05), (y + h - .05, y + h), (y + .34, y + .36), (y + .68, y + .70))]; K(box(M.sv, x + w - .025, x + w + .02, y, y + h, 0, .02), FIX)
    x, y, w, h = at('AP'); [K(box(M.gy, *q, -.05, .02, .005), FIX) for q in ((x, x + .05, y, y + h), (x + w - .05, x + w, y, y + h), (x, x + w, y + h - .05, y + h))]; K(box(M.cr, x + .05, x + w - .05, y, y + h - .05, -.05, -.03), FIX); K(box(M.bk, x + .25, x + .53, y + .95, y + .99, -.03, -.02), FIX); K(box(M.sv, x + w - .15, x + w - .09, y + .9, y + 1.05, -.03, .02, .01), FIX)
    for n, m, v in (('grey', M.gy, FIX), ('black', M.bk, FIX), ('cream', M.cr, FIX), ('silver', M.sv, FIX), ('cap', M.tn, TINT), ('deck', M.tn, TINT)): x, y, w, h = at(n); K(box(m, x - .02, x + w + .02, y - .02, y + h + .02, -.05, 0), v)
    x, y, w, h = at('sign'); K(box(M.wh, x - .02, x + w + .02, y - .02, y + h + .02, -.05, 0), FIX); K(box(M.nv, x + .04, x + w - .04, y + .27, y + .37, 0, .004), FIX); [K(box(M.nv, x + .06 + i * .07, x + .10 + i * .07, y + .1, y + .18, 0, .004), FIX) for i in range(5)]
    x, y, w, h = at('bars'); K(box(M.sv, x - .02, x + w + .02, y - .02, y + h + .02, -.05, -.03), HOLE); [K(box(M.sv, x + i * .1 + .037, x + i * .1 + .063, y - .02, y + h + .02, 0, .02), FIX) for i in range(7)] # a railing one can look through
    im, a = p.shot('p2', T, T, 128, day)
    for n in ('ML', 'MA', 'MV', 'SF'): im = mirror(im, a, *RECT2[n], T, T, .8 if n == 'SF' else 1)
    save('parts2', im, a)
if __name__ == '__main__': [globals()[k]() for k in (sys.argv[2:] or ['slate', 'metal', 'siding', 'parts2'])]
