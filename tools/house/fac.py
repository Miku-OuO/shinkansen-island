# Walls for the buildings that are drawn from their outline on the map (flats, offices, shops, factories, odd-shaped houses): one window's width of one floor for each
# kind, modelled in depth and seen from straight ahead: python fac.py OUTDIR [0 1 ...] -> fac0.png ... (alpha as in tex.py). The order is that of KIND in worldworker.js
import sys, math, numpy as np
from tex2 import *
SIZE = [(3, 2.8), (3, 2.8), (3, 2.8), (3.4, 2.85), (3.3, 3), (3.2, 3.4), (3.2, 3.5), (3, 3.8), (6, 6), (3.2, 3), (3.4, 2.9), (3.2, 2.9)]
def soft(): world(0xc9d4de, 0xeceff0, 0x85877f, .95); sun(-14, 62, 1.35, 30)
def lap(K, m, x, y, w, h, n, z=0, hole=None): # boards, left out where a window is
    for j in range(n):
        a, b = y + j * h / n + .006, y + (j + 1) * h / n; sp = [(x - .002, x + w + .002)] if not hole or b <= y + hole[2] or a >= y + hole[3] else [(x - .002, x + hole[0]), (x + hole[1], x + w + .002)]
        for p, q in sp: K(box(m, p, q, a, b, z - .05, z, .004), TINT)
    flat(K, m, x, y, w, h, z - .04, [hole] if hole else ())
def flat(K, m, x, y, w, h, z=0, holes=()): # a plain wall with openings [x0, x1, y0, y1]
    X = sorted({0, w, *[v for q in holes for v in q[:2]]}); Y = sorted({0, h, *[v for q in holes for v in q[2:]]})
    for a, b in zip(X, X[1:]):
        for c, d in zip(Y, Y[1:]):
            if not any(q[0] <= a and b <= q[1] and q[2] <= c and d <= q[3] for q in holes): o = mesh('w', [(x + p, y + r, z) for p, r in ((a, c), (b, c), (b, d), (a, d))], [(0, 1, 2, 3)], m); K(o, TINT)
    for a, b, c, d in holes: # the sides of an opening
        for p, q in (((a, c), (b, c)), ((b, c), (b, d)), ((b, d), (a, d)), ((a, d), (a, c))): K(mesh('j', [(x + p[0], y + p[1], z), (x + q[0], y + q[1], z), (x + q[0], y + q[1], z - 1.5 if d - c > 2.6 else z - .25), (x + p[0], y + p[1], z - 1.5 if d - c > 2.6 else z - .25)], [(0, 1, 2, 3)], m), TINT)
def ac(K, M, x, y, z): # outdoor unit
    K(box(M.wh, x, x + .78, y, y + .56, z, z + .28, .012), FIX); t = np.linspace(0, 2 * math.pi, 36, False); K(mesh('dk', [(x + .3 + math.cos(a) * .22, y + .28 + math.sin(a) * .22, z + .284) for a in t], [tuple(range(36))], M.gy), FIX); [K(mesh('r', [(x + .3 + math.cos(a) * (r + d), y + .28 + math.sin(a) * (r + d), z + .288) for d in (.008, 0) for a in t], [(i, (i + 1) % 36, 36 + (i + 1) % 36, 36 + i) for i in range(36)], M.wh), FIX) for r in (.05, .1, .15, .2)]
def rails(K, m, x0, x1, y0, y1, z, step=.11): K(box(m, x0, x1, y1 - .05, y1, z - .03, z + .03, .008), FIX); K(box(m, x0, x1, y0, y0 + .04, z - .02, z + .02), FIX); n = max(1, round((x1 - x0) / step)); [K(box(m, x0 + (i + .5) * (x1 - x0) / n - .01, x0 + (i + .5) * (x1 - x0) / n + .01, y0, y1, z - .01, z + .01), FIX) for i in range(n)]
def m0(K, M, x, y, w, h, i): # newer house: boards, one window with a slim shutter box
    lap(K, M.wa, x, y, w, h, 18, 0, (.76, 2.39, .86, 1.97)); sash(K, M, x + .75, x + 2.4, y + .85, y + 1.98, .02, M.bk, 2, ('lace', 'half')); K(box(M.sv, x + .7, x + 2.45, y + 1.98, y + 2.16, 0, .16, .01), FIX); K(box(M.sv, x + .7, x + 2.45, y + .80, y + .85, 0, .08), FIX)
def m1(K, M, x, y, w, h, i): # mortar, a wide window with a little roof and a small one
    flat(K, M.wa, x, y, w, h, 0, [(.56, 2.04, .91, 1.94), (2.39, 2.85, 1.21, 1.94)]); sash(K, M, x + .55, x + 2.05, y + .9, y + 1.95, .03, M.bz, 2, ('half', 'lace')); K(box(M.bz, x + .42, x + 2.18, y + 2.0, y + 2.05, 0, .32, .01), FIX); sash(K, M, x + 2.38, x + 2.86, y + 1.2, y + 1.95, .03, M.bz, 1, ('frost',)); K(box(M.wh, x + .2, x + .28, y, y + h, 0, .08, .01), FIX)
def m2(K, M, x, y, w, h, i): # the front door
    flat(K, M.wa, x, y, w, h, 0, [(2.31, 2.69, .91, 1.89)]); a, b = x + 1.0, x + 1.95; [K(box(M.bk, *q, 0, .05, .005), FIX) for q in ((a, a + .05, y, y + 2.2), (b - .05, b, y, y + 2.2), (a, b, y + 2.15, y + 2.2))]; [K(box(M.wd, a + .05 + j * .106, a + .05 + (j + 1) * .106 - .006, y, y + 2.15, 0, .02, .004), FIX) for j in range(8)]; K(box(M.fr, a + .2, a + .3, y + .35, y + 1.9, .02, .026), GLASS); K(box(M.sv, b - .17, b - .135, y + .75, y + 1.4, .03, .08, .01), FIX); K(box(M.gy, x + .7, x + 2.3, y + 2.36, y + 2.46, 0, .75, .01), FIX)
    sash(K, M, x + 2.3, x + 2.7, y + .9, y + 1.9, .02, M.bk, 1, ('frost',)); K(box(M.wh, x + .72, x + .84, y + 1.7, y + 1.9, 0, .1, .02), GLASS); K(box(M.sv, x + .62, x + .9, y + 1.1, y + 1.45, 0, .12, .01), FIX); K(box(M.cc, x + .8, x + 2.2, y - .05, y + .12, 0, .7), FIX)
def m3(K, M, x, y, w, h, i): # flats in a wooden block: a sliding door behind a balcony of bars, the machine for the air conditioning, a pole for washing
    lap(K, M.wa, x, y, w, h, 18, 0, (.56, 2.29, .13, 2.09)); sash(K, M, x + .55, x + 2.3, y + .12, y + 2.1, .02, M.sv, 2, ('lace', 'half')); K(box(M.sv, x + .5, x + 2.35, y + 2.1, y + 2.26, 0, .14, .01), FIX); K(box(M.wh, x, x + w, y - .1, y + .08, 0, .95, .005), FIX); ac(K, M, x + 2.45, y + .08, .3); rails(K, M.sv, x, x + w, y + .1, y + 1.15, .9); K(box(M.sv, x + .2, x + 3.2, y + 1.75, y + 1.78, .6, .63), FIX); K(box(M.wh, x + w - .06, x + w - .02, y, y + 2.0, 0, .85), FIX)
def m4(K, M, x, y, w, h, i): # flats in concrete: the edge of the floor, a deep balcony with a wall in front, windows in the shade
    K(box(M.wa, x, x + w, y - .12, y + .1, -1.5, 0, .004), TINT); K(box(M.wa, x, x + w, y + .1, y + 1.15, -.12, 0), TINT); K(box(M.gy, x, x + w, y + 1.15, y + 1.21, -.1, -.02, .01), FIX); flat(K, M.wa, x, y, w, h, -1.5, [(.36, 1.74, .11, 2.14), (2.06, 2.99, .11, 2.14)]); sash(K, M, x + .35, x + 1.75, y + .1, y + 2.15, -1.47, M.sv, 2, ('lace', 'half')); sash(K, M, x + 2.05, x + 3.0, y + .1, y + 2.15, -1.47, M.sv, 2, ('dark', 'none')); K(box(M.wh, x + w - .03, x + w + .03, y, y + h, -1.5, -.15), FIX); K(box(M.wa, x - .16, x + .16, y, y + h, -.35, .03), TINT) if i % 2 == 0 else None; K(box(M.wh, x + 1.2, x + 1.28, y, y + h, -1.45, -1.37), FIX)
def m5(K, M, x, y, w, h, i): # small office block: tiles, a wide window
    flat(K, M.wa, x, y, w, h, 0, [(.5, 2.7, .85, 2.75)]); ti = M.wa; [K(box(M.jt, p, q, y + j * h / 34 - .004, y + j * h / 34, 0, .002), TINT) for j in range(34) for p, q in ([(x, x + .45), (x + 2.75, x + w)] if .75 < j * h / 34 < 2.8 else [(x, x + w)])]; sash(K, M, x + .5, x + 2.7, y + .85, y + 2.2, -.14, M.sv, 2, ('half', 'dark')); sash(K, M, x + .5, x + 2.7, y + 2.2, y + 2.75, -.14, M.sv, 2, ('none', 'none')); K(box(M.sv, x + .45, x + 2.75, y + .8, y + .85, -.1, .06, .01), FIX)
def m6(K, M, x, y, w, h, i): # shop: glass from the ground up, goods behind it, an awning and a board for the name
    K(box(M.rm, x, x + w, y, y + h, -2.6, -2.5), GLASS); [K(box(M.sv, x + q - .03, x + q + .03, y, y + 2.45, -.1, .02, .005), FIX) for q in (0, 1.1, 2.1, 3.2)]; K(box(M.sv, x, x + w, y, y + .14, -.1, .02), FIX); K(box(M.sv, x, x + w, y + 2.0, y + 2.05, -.1, .02), FIX); K(box(M.gl, x, x + w, y + .1, y + 2.45, -.06, -.055), GLASS); r = np.random.default_rng(5 + i % 1)
    for j in range(3):
        K(box(M.cr, x + .15, x + w - .15, y + .35 + j * .52, y + .38 + j * .52, -1.7, -1.1), GLASS)
        for k in range(20): c = mat('g', int(r.integers(0x60, 0xe0)) << 16 | int(r.integers(0x50, 0xc8)) << 8 | int(r.integers(0x40, 0xc0)), .6); q = x + .18 + k * .142; K(box(c, q, q + .12, y + .38 + j * .52, y + .55 + j * .52 + r.uniform(0, .2), -1.4, -1.15), GLASS)
    K(box(M.wa, x, x + w, y + 2.45, y + h, -.3, 0), TINT); K(box(M.wh, x, x + w, y + 2.66, y + 3.3, 0, .14), GLASS); K(box(M.nv, x, x + w, y + 2.70, y + 2.80, .14, .15), FIX); K(box(M.gy, x, x + w, y + 2.44, y + 2.5, 0, .5, .01), FIX)
def m7(K, M, x, y, w, h, i): # glass front of a big office block
    K(box(M.rm, x, x + w, y + .9, y + h, -1.6, -1.5), GLASS); K(box(M.sp, x, x + w, y - .02, y + .92, -.12, -.03), FIX); K(box(M.gl, x, x + w, y + .9, y + h, -.05, -.045), GLASS); K(box(M.wh, x, x + w, y + h - .3, y + h - .24, -1.4, -.4), GLASS); [K(box(M.sv, x + q - .03, x + q + .03, y, y + h, -.08, .10, .006), FIX) for q in (0, 1.5, 3)]; [K(box(M.sv, x, x + w, y + q - .025, y + q + .025, -.08, .04, .005), FIX) for q in (0, .92)]; K(box(M.cur2, x + .1, x + 1.4, y + 2.2, y + h, -.35, -.34), GLASS)
def m8(K, M, x, y, w, h, i): # factory: ribbed sheets, a band of windows high up, a gutter pipe
    n = 24
    for j in range(n):
        a = x + j * w / n
        for y0, y1 in ((0, 3.95), (3.95, 4.85), (4.85, h)):
            if y0 == 3.95 and (.82 < (j + .5) * w / n < 2.78 or 3.22 < (j + .5) * w / n < 5.18): continue
            P = [(a + p * w / n, y + q, z) for q in (y0, y1) for p, z in ((0, -.05), (.18, 0), (.55, 0), (.73, -.05), (1, -.05))]; K(mesh('r', P, [(k, k + 1, k + 6, k + 5) for k in range(4)], M.wa), TINT)
    sash(K, M, x + .8, x + 2.8, y + 3.9, y + 4.9, .03, M.sv, 2, ('frost', 'frost')); sash(K, M, x + 3.2, x + 5.2, y + 3.9, y + 4.9, .03, M.sv, 2, ('frost', 'frost')); K(box(M.gy, x + .7, x + 5.3, y + 4.95, y + 5.05, 0, .16, .01), FIX); K(box(M.gy, x + 5.7, x + 5.82, y, y + h, 0, .12, .02), FIX); K(box(M.sv, x + 1.2, x + 1.9, y + 1.5, y + 2.2, 0, .3, .02), FIX); [K(box(M.gy, x + 1.24, x + 1.86, y + 1.55 + q * .1, y + 1.6 + q * .1, .3, .33), FIX) for q in range(6)]
def m9(K, M, x, y, w, h, i): # farmhouse: dark boards below, plaster above, wooden sliding doors
    flat(K, M.wa, x, y, w, h, 0, [(.56, 2.64, 1.01, 2.09)]); [K(box(M.wo, x + j * w / 14 + .004, x + (j + 1) * w / 14 - .002, y, y + .95, 0, .03, .003), FIX) for j in range(14)]; K(box(M.wo, x, x + w, y + .95, y + 1.0, 0, .07), FIX); [K(box(M.wo, x - .06 + q, x + .06 + q, y, y + h, 0, .05), FIX) for q in (0, w)]; K(box(M.wo, x, x + w, y + 2.1, y + 2.22, 0, .05), FIX); sash(K, M, x + .55, x + 2.65, y + 1.0, y + 2.1, .03, M.wo, 2, ('frost', 'frost')); [K(box(M.wo, x + .6 + j * .2, x + .612 + j * .2, y + 1.05, y + 2.05, .03, .05), FIX) for j in range(1, 10)]; [K(box(M.wo, x + .6, x + 2.6, y + 1.0 + j * .27, y + 1.012 + j * .27, .03, .045), FIX) for j in range(1, 4)]
def m10(K, M, x, y, w, h, i): # the other side of a block of flats: an open corridor with doors
    K(box(M.wa, x, x + w, y - .12, y + .08, -1.4, 0, .004), TINT); flat(K, M.wa, x, y, w, h, -1.4, [(2.01, 2.99, 1.06, 1.84)]); rails(K, M.sv, x, x + w, y + .08, y + 1.18, -.06, .12); a = x + .35; [K(box(M.gy, *q, -1.4, -1.33), FIX) for q in ((a, a + .05, y, y + 2.05), (a + .8, a + .85, y, y + 2.05), (a, a + .85, y + 2.0, y + 2.05))]; K(box(M.dr, a + .05, a + .8, y, y + 2.0, -1.4, -1.36), FIX); K(box(M.sv, a + .66, a + .73, y + .95, y + 1.1, -1.36, -1.3, .01), FIX); K(box(M.gy, a + 1.0, a + 1.4, y + .3, y + 1.6, -1.4, -1.3), FIX)
    sash(K, M, x + 2.0, x + 3.0, y + 1.05, y + 1.85, -1.36, M.sv, 2, ('frost', 'frost')); [K(box(M.sv, x + 2.0 + j * .1, x + 2.016 + j * .1, y + 1.05, y + 1.85, -1.28, -1.265), FIX) for j in range(11)]; K(box(M.wh, x + 1.6, x + 1.85, y + 2.3, y + 2.4, -1.4, -1.25, .02), GLASS); K(box(M.wh, x + .08, x + .17, y, y + h, -1.38, -1.29), FIX)
def m11(K, M, x, y, w, h, i): # the short end of a block of flats: a plain wall with one small window
    flat(K, M.wa, x, y, w, h, 0, [(1.91, 2.49, 1.01, 1.89)]); K(box(M.jt, x, x + w, y, y + .02, 0, .002), TINT); sash(K, M, x + 1.9, x + 2.5, y + 1.0, y + 1.9, .02, M.sv, 1, ('frost',)); K(box(M.sv, x + 1.85, x + 2.55, y + .95, y + 1.0, 0, .06), FIX); K(box(M.wh, x + .3, x + .39, y, y + h, 0, .09, .01), FIX); K(box(M.sv, x + 1.0, x + 1.18, y + 2.2, y + 2.38, 0, .1, .03), FIX)
def one(t):
    w, h = SIZE[t]; p = Pic(); M = Mats(); M.wa = mat('wa', 0xe4e4e2, .85, noise=.03); M.bz = mat('bz', 0x4b3d33, .38, .5); M.jt = mat('jt', 0xbdbdbb, .9); M.sp = mat('sp', 0x55606a, .35, .3); M.wo = mat('wo', 0x54402f, .8, noise=.2); M.dr = mat('dr', 0x7e8f97, .6); M.rd = mat('rd', 0xb8392f, .6)
    for j in (-1, 0, 1):
        for i in (-1, 0, 1): globals()['m%d' % t](p.k, M, i * w, j * h, w, h, i)
    im, a = p.shot('f%d' % t, w, h, 40, soft, up=True); im = mirror(im, a, 0, .02, w, h - .04, w, h, .7) if t in (7,) else im; t_ = (a > 240)[..., None]; im = np.where(t_, im.mean(2, keepdims=True), im) # the light of the sky is not part of the colour of a wall
    save('fac%d' % t, im, a); L = (im.mean(2) ** 2.2)[a > 240]; print(t, 'wall', L.mean() if len(L) else 0)
if __name__ == '__main__': [one(int(k)) for k in (sys.argv[2:] or range(12))]
