# Seat cloths, drawn thread by thread on a tile that repeats. python fabric.py OUTDIR KEY
import numpy as np, sys
from PIL import Image, ImageDraw, ImageFilter
def hexc(c): return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)
def threads(S, rng, amp=.05, step=2):
    """rows of weft over warp: a light and a dark side to every thread, no two alike"""
    y, x = np.mgrid[0:S, 0:S]; row = rng.normal(0, 1, (S // step, 1)).repeat(step, 0); col = rng.normal(0, 1, (1, S // step)).repeat(step, 1)
    over = ((x // step + y // step) % 2) * 2 - 1; return 1 + amp * (.55 * over + .5 * row + .25 * col + .35 * rng.normal(0, 1, (S, S)))
def wrapdraw(im, f):
    S = im.size[0]
    for dx in (-S, 0, S):
        for dy in (-S, 0, S): f(dx, dy)
def n7s(S=1024):
    """N700S: azure; faint facets like a mountain ridge, fine dashed lines in light cyan"""
    rng = np.random.default_rng(7); f = Image.new('L', (S, S), 128); d = ImageDraw.Draw(f, 'L')
    for i in range(150):
        cx, cy = rng.uniform(0, S, 2); w = rng.uniform(36, 120); h = w * rng.uniform(.35, .6); g = int(np.clip(rng.normal(128, 34), 40, 215)); sk = rng.uniform(-.4, .4) * w; up = 1 if rng.random() < .75 else -1
        im2 = Image.new('L', (S, S), 0); d2 = ImageDraw.Draw(im2)
        wrapdraw(im2, lambda dx, dy: d2.polygon([(cx - w + dx, cy + h * up / 2 + dy), (cx + w + dx, cy + h * up / 2 + dy), (cx + sk + w * .25 + dx, cy - h * up / 2 + dy), (cx + sk - w * .2 + dx, cy - h * up / 2 + dy)], fill=150))
        f.paste(g, (0, 0), im2)
    fac = (np.asarray(f, float) - 128) / 128; b = np.zeros((S, S, 3)); base, lt, dk = hexc('#246bc2'), hexc('#4691de'), hexc('#18529f')
    # each facet is woven of rows, so its edge is a comb
    rowmix = rng.random((S // 2, 1)).repeat(2, 0); k = np.clip(fac * (.75 + .6 * rowmix), -1, 1)[..., None]; b = base + np.where(k > 0, k * (lt - base), -k * (dk - base))
    b *= threads(S, rng, .05)[..., None]
    y = 0
    while y < S:  # dashed lines
        n = rng.integers(1, 4)
        for _ in range(n):
            x = rng.uniform(0, S); L = rng.uniform(50, 330); col = hexc(['#6fc0ea', '#57a9e0', '#8ad4ee', '#4fb3cf'][rng.integers(4)]); al = rng.uniform(.45, .95); e = x + L
            while x < e:
                w = rng.integers(3, 9); xs = np.arange(int(x), int(x) + w) % S; b[y:y + 2, xs] = b[y:y + 2, xs] * (1 - al) + col * al; x += w + rng.integers(1, 4)
        y += int(rng.integers(5, 15))
    return np.clip(b, 0, 255).astype('uint8')
# ---------- the other cloths ----------
def cv(*c): return [hexc(x) for x in c]
def flat(c, S): return np.tile(hexc(c), (S, S, 1)).astype(float)
def wavy(S, rng, n=5, f=4):
    """a smooth random field that repeats"""
    y, x = np.mgrid[0:S, 0:S] / S * 2 * np.pi; a = np.zeros((S, S))
    for _ in range(n): p, q = rng.integers(-f, f + 1, 2); a += np.cos(p * x + q * y + rng.uniform(0, 7)) / (1 + .3 * np.hypot(p, q))
    return a / a.std()
def done(b): return np.clip(b, 0, 255).astype('uint8')
def aa(S, f, k=3):
    """draw with PIL larger, then shrink: f(d, s, off) draws the parts for every shifted copy; returns 0..1"""
    im = Image.new('L', (S * k, S * k), 0); d = ImageDraw.Draw(im); f(d, k); return np.asarray(im.resize((S, S), Image.LANCZOS), float)[..., None] / 255
def around(S, x, y, r):  # where copies are needed so that the tile repeats
    return [(x + i * S, y + j * S) for i in (-1, 0, 1) for j in (-1, 0, 1) if -r < x + i * S < S + r and -r < y + j * S < S + r]
def velvet(b, rng, S, amp=.07):
    """short pile: broad soft lights where it has been brushed, fine grain"""
    return b * (1 + amp * wavy(S, rng, 6, 3) * .5 + .05 * rng.normal(0, 1, (S, S)))[..., None]
def kmY(S=1024): return recolour(n7s(S), '#cf9f16', '#f0c632', '#a87f0c', '#fbe27a')
def recolour(t, base, lt, dk, hi):
    t = t.astype(float); l = (t @ [.3, .59, .11] - 60) / 130; b, a, d, h = cv(base, lt, dk, hi); l = l[..., None]; return done(np.where(l < .35, d + (b - d) * np.clip(l / .35, 0, 1), np.where(l < .6, b + (a - b) * np.clip((l - .35) / .25, 0, 1), a + (h - a) * np.clip((l - .6) / .4, 0, 1))))
def pebbles(S, rng, n, w):
    """outlines of rounded cells, like a dry river bed (Voronoi edges on a torus)"""
    p = rng.uniform(0, S, (n, 2))
    for _ in range(3):  # even them out
        y, x = np.mgrid[0:S:8, 0:S:8]; q = np.stack([x, y], -1).reshape(-1, 2); d = np.abs(q[:, None] - p[None]); d = np.minimum(d, S - d); i = (d ** 2).sum(-1).argmin(1)
        for k in range(n): e = q[i == k] - p[k]; e = (e + S / 2) % S - S / 2; p[k] = (p[k] + e.mean(0)) % S if len(e) else p[k]
    y, x = np.mgrid[0:S, 0:S]; d1 = np.full((S, S), 1e9); d2 = d1.copy()
    for a, b in p: dx = np.abs(x - a); dy = np.abs(y - b); d = np.hypot(np.minimum(dx, S - dx), np.minimum(dy, S - dy)); m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); d1 = np.where(m, d, d1)
    return np.clip(1.4 - np.abs(d2 - d1 - w) / 1.6, 0, 1)[..., None]
def kmC(S=512): rng = np.random.default_rng(1); b = flat('#55514e', S) * threads(S, rng, .10, 2)[..., None]; l = pebbles(S, rng, 120, 5); return done(b * (1 - .5 * l) + hexc('#8a857d') * .5 * l)
def kmG(S=512): rng = np.random.default_rng(2); b = flat('#687247', S) * threads(S, rng, .16, 2)[..., None]; k = (rng.random((S // 4, S // 4)).repeat(4, 0).repeat(4, 1) > .8)[..., None]; b = b + k * (hexc('#8b975f') - b) * .5; l = pebbles(S, rng, 170, 4); return done(b * (1 - .35 * l) + hexc('#454d2c') * .35 * l)
def leaves(S, rng, n, L, W, k=3, curl=.6):
    def f(d, k_):
        for _ in range(n):
            x, y = rng.uniform(0, S, 2); t = rng.uniform(0, 6.28); l = L * rng.uniform(.6, 1.2); w = W * rng.uniform(.7, 1.2); c = rng.uniform(-curl, curl); s = np.linspace(0, 1, 12); mx = np.stack([s * l, c * l * s * s], 1); e = w * np.sin(np.pi * s ** .8)[:, None]; nrm = np.stack([-2 * c * s, np.ones(12)], 1); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True); o = np.concatenate([mx + nrm * e, (mx - nrm * e)[::-1]]); R = np.array([[np.cos(t), np.sin(t)], [-np.sin(t), np.cos(t)]]); o = o @ R
            for X, Y in around(S, x, y, L * 1.3): d.polygon([((p[0] + X) * k_, (p[1] + Y) * k_) for p in o], fill=255)
    return aa(S, f, k)
def vines(S, rng, n, L, w):
    def f(d, k):
        for _ in range(n):
            x, y = rng.uniform(0, S, 2); t = rng.uniform(0, 6.28); c = rng.choice([-1, 1]) * rng.uniform(3, 7); s = np.linspace(0, 1, 26); a = t + c * s * s; p = np.stack([np.cumsum(np.cos(a)), np.cumsum(np.sin(a))], 1) * L / 26
            for X, Y in around(S, x, y, L): d.line([((q[0] + X) * k, (q[1] + Y) * k) for q in p], fill=255, width=int(w * k), joint='curve')
    return aa(S, f)
def mixin(b, m, c, a=1): return b * (1 - m * a) + hexc(c) * m * a
def kmB(S=512): rng = np.random.default_rng(3); b = flat('#a58f5e', S) * threads(S, rng, .08)[..., None]; b = mixin(b, leaves(S, rng, 150, 46, 11), '#c8b688', .85); b = mixin(b, vines(S, rng, 60, 70, 2.5), '#d6c79c', .7); return done(b)
def flora(S=1024):
    """800: many small flowers and leaves in coral, straw and sage on red"""
    rng = np.random.default_rng(4); b = flat('#a83a2c', S) * threads(S, rng, .07)[..., None]
    for c, n, L, W, a in (('#5c7a55', 330, 62, 13, .9), ('#8a2a22', 200, 70, 18, .8), ('#cf8a4e', 260, 54, 13, .9), ('#8fa57a', 220, 40, 9, .9), ('#d9b876', 260, 34, 8, .95)): b = mixin(b, leaves(S, rng, n, L, W), c, a)
    b = mixin(b, vines(S, rng, 150, 90, 3), '#ead39c', .8)
    def fl(d, k):
        for _ in range(95):
            x, y = rng.uniform(0, S, 2); r = rng.uniform(12, 20)
            for X, Y in around(S, x, y, 40):
                for j in range(6): a = j * 1.047 + x; d.ellipse([(X + np.cos(a) * r * .8 - r * .55) * k, (Y + np.sin(a) * r * .8 - r * .55) * k, (X + np.cos(a) * r * .8 + r * .55) * k, (Y + np.sin(a) * r * .8 + r * .55) * k], fill=255)
    b = mixin(b, aa(S, fl, 2), '#e58a63', .95); return done(b * threads(S, rng, .05)[..., None])
def ivy(S=1024): rng = np.random.default_rng(5); b = flat('#a34533', S) * threads(S, rng, .08)[..., None]; b = mixin(b, leaves(S, rng, 900, 36, 9), '#5f7f7c', .9); b = mixin(b, vines(S, rng, 260, 70, 2.5), '#7d9a92', .8); return done(b)
def check(S=512): rng = np.random.default_rng(6); n = S // 16; y, x = np.mgrid[0:S, 0:S]; k = ((x // n + y // n) % 2)[..., None]; e = np.minimum(x % n, y % n); b = np.where(k, hexc('#ab4632'), hexc('#8d837a')); b = b * (1 - .16 * (e < 2))[..., None]; return done(b * threads(S, rng, .08)[..., None])
def plainR(S=256): rng = np.random.default_rng(8); return done(flat('#cf4a2c', S) * threads(S, rng, .07)[..., None])
def hideB(S=512): return leather(S, '#4b2c22', 9)
def leather(S, c, seed, perf=0):
    rng = np.random.default_rng(seed); l = pebbles(S // 2, rng, 700, 0); l = np.tile(l, (2, 2, 1)); b = flat(c, S) * (1 + .012 * wavy(S, rng, 5, 3))[..., None] * (1 - .05 * l); b = b * (1 + .02 * rng.normal(0, 1, (S, S)))[..., None]
    if perf: y, x = np.mgrid[0:S, 0:S]; q = perf; u = (x + (y // q % 2) * q / 2) % q - q / 2; v = y % q - q / 2; b = b * (1 - .42 * np.clip(2.6 - np.hypot(u, v), 0, 1))[..., None]
    return done(b)
def wood(S=512):
    """light veneer: long wandering grain, along v"""
    rng = np.random.default_rng(10); y, x = np.mgrid[0:S, 0:S] / S; a = x * 9 + .5 * np.sin(2 * np.pi * (y + .3 * np.sin(2 * np.pi * x))) + .25 * np.sin(2 * np.pi * (2 * y + x)); g = np.abs((a % 1) - .5) * 2; fine = rng.normal(0, 1, (1, S)).repeat(S, 0); fine = np.asarray(Image.fromarray((fine * 40 + 128).clip(0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(1)), float) / 40 - 3.2
    d = rng.random((S // 24 + 1, S)) > .93; dash = d.repeat(24, 0)[:S]; return done(255 * (.90 + .07 * g + .025 * fine - .05 * dash)[..., None] * np.array([1, .985, .95]))
def kGold(S=1024):
    """N700 for Kyushu, reserved: gold-brown velvet with darker wandering lines"""
    rng = np.random.default_rng(11); y, x = np.mgrid[0:S, 0:S] / S; w = wavy(S, rng, 5, 2); l = np.abs(((y * 30 + .8 * w + .3 * np.sin(2 * np.pi * (3 * x + 2 * y))) % 1) - .5) * 2; b = flat('#8f6a2e', S); b = b + (hexc('#5a3f18') - b) * (np.clip(l * 1.6 - .8, 0, 1) * .75)[..., None]; k = rng.random((S // 4, S // 12)).repeat(4, 0).repeat(12, 1)[:S]; k = np.pad(k, ((0, 0), (0, S - k.shape[1])), 'wrap')[..., None]; b = b + (hexc('#b08a45') - b) * (k > .72) * .4; return done(velvet(b, rng, S, .10))
def kcheck(a, c, d, seed, S=1024):
    """Kyushu, open seats: blocks of 3.5 cm, each woven of small squares in its own mixture"""
    rng = np.random.default_rng(seed); q = 16; N = S // q; n = S // 8; A, C, D = cv(a, c, d); blk = ((np.add.outer(np.arange(S // 56 + 1), np.arange(S // 56 + 1))) % 2)
    m = 18; e = S / m; i = (np.arange(S) / e).astype(int); k = (i[:, None] + i[None]) % 2; r = rng.random((n, n)).repeat(8, 0).repeat(8, 1); t = np.where(k == 0, r < .72, r < .22)[..., None]; b = np.where(t, A, C); b = np.where((rng.random((n, n)).repeat(8, 0).repeat(8, 1) > .93)[..., None], D, b); y, x = np.mgrid[0:S, 0:S]; ed = (np.minimum(x % 8, y % 8) < 1) * .13; return done(velvet(b * (1 - ed)[..., None], rng, S, .07))
def kRed(S=1024): return kcheck('#8e2f22', '#4b2320', '#b5674a', 12, S)
def kNavy(S=1024): return kcheck('#2f4359', '#5d6a66', '#8a9a94', 13, S)
def s5(S=1024):
    """500: lavender with short slanting flecks in purple, blue and pale pink"""
    rng = np.random.default_rng(14); b = flat('#8b82a9', S) * threads(S, rng, .07)[..., None]
    for c, n, a in (('#5d5591', 5200, .85), ('#4c4b78', 2200, .7), ('#b9a6c8', 3600, .75), ('#a47f9c', 1800, .7)):
        def f(d, k):
            for _ in range(n):
                x, y = rng.uniform(0, S, 2); l = rng.uniform(9, 24); s = -.38
                for X, Y in around(S, x, y, 30): d.line([(X * k, Y * k), ((X + l) * k, (Y + l * s) * k)], fill=255, width=int(2.2 * k))
        b = mixin(b, aa(S, f, 2), c, a)
    return done(b)
def stripes(base, dk, lt, seed, S=1024, dens=.5):
    """E5: cloth with irregular lines across, each fading in and out"""
    rng = np.random.default_rng(seed); b = flat(base, S) * threads(S, rng, .09)[..., None]; y = 0; X = np.arange(S) / S * 2 * np.pi
    while y < S - 4:
        h = int(rng.integers(2, 6)); f = .55 + .45 * np.sin(X * rng.integers(1, 4) + rng.uniform(0, 7)) * rng.uniform(.3, 1); c = hexc(dk if rng.random() < .75 else lt); a = (rng.uniform(.35, .95) * f)[None, :, None]; a = a * (rng.random((h, S // 4)).repeat(4, 1)[..., None] > .12); b[y:y + h] = b[y:y + h] * (1 - a) + c * a; y += h + int(rng.integers(3, 26) * (1 - dens * .6))
    return done(b)
def e5a(S=1024): return stripes('#a49a8d', '#675d53', '#c1b7a8', 15, S, .5)
def e5b(S=1024): return stripes('#544b45', '#2b2624', '#756a60', 16, S, .8)
def e6(S=512):
    """E6: ripe rice, a waffle of golden dots"""
    rng = np.random.default_rng(17); q = 8; y, x = np.mgrid[0:S, 0:S]; u = (x + (y // q % 2) * q / 2) % q - q / 2 + .5; v = y % q - q / 2 + .5; d = np.hypot(u, v * 1.1); m = np.clip(3.4 - d, 0, 1)[..., None]; r = rng.normal(0, 1, (S // q, S // q)).repeat(q, 0).repeat(q, 1)[..., None]; b = hexc('#a5750f') * (1 - m) + hexc('#dfa92f') * m * (1 + .06 * r); return done(b * threads(S, rng, .03, 1)[..., None])
def e7r(S=1024):
    """E7, upper back: red with large dark lozenges and crossing lines"""
    rng = np.random.default_rng(18); y, x = np.mgrid[0:S, 0:S] / S; p = (x * 5 + y * 4); q = (x * 5 - y * 4); fp, fq = p % 1, q % 1; ip, iq = np.floor(p).astype(int), np.floor(q).astype(int); cx = (((ip + iq + 1) / 10) % 1 * 10).round().astype(int) % 10; cy = (((ip - iq) / 8) % 1 * 8).round().astype(int) % 8; cell = rng.permutation(np.linspace(0, 1, 80)).reshape(10, 8)[cx, cy]; b = flat('#a9302f', S); b = b + (hexc('#3a3439') - b) * ((cell > .70) * .9)[..., None]; b = b + (hexc('#c2453f') - b) * ((cell < .25) * .45)[..., None]
    ln = np.minimum(np.minimum(fp, 1 - fp), np.minimum(fq, 1 - fq)); b = b + (hexc('#4c2a2e') - b) * (np.clip(1.6 - ln / .010, 0, 1) * .85)[..., None]; ln2 = np.minimum(np.abs(fp - .16), np.abs(fq - .16)); b = b + (hexc('#6d2b2d') - b) * (np.clip(1.4 - ln2 / .007, 0, 1) * .7)[..., None]; g = ((np.mgrid[0:S, 0:S].sum(0) // 3) % 2) * .05; return done(b * (1 - g)[..., None] * threads(S, rng, .06)[..., None])
def e7d(S=512):
    rng = np.random.default_rng(19); q = 8; y, x = np.mgrid[0:S, 0:S]; u = (x + (y // q % 2) * q / 2) % q - q / 2 + .5; v = y % q - q / 2 + .5; m = np.clip(2.5 - np.hypot(u, v * 1.4), 0, 1)[..., None]; return done((hexc('#46454a') * (1 - m) + hexc('#66666c') * m) * threads(S, rng, .06, 1)[..., None])
def e8(S=512):
    """E8: safflower dots; the colour itself runs from yellow to red up the back, so the cloth is drawn pale"""
    rng = np.random.default_rng(20); q = 16; y, x = np.mgrid[0:S, 0:S]; r = rng.uniform(2.0, 5.2, (S // q, S // q)).repeat(q, 0).repeat(q, 1); u = (x + (y // q % 2) * q / 2) % q - q / 2 + .5; v = y % q - q / 2 + .5; m = np.clip(r - np.hypot(u, v), 0, 1)[..., None]; b = np.array([222., 214, 205]) * (1 - m) + np.array([255., 250, 235]) * m; return done(b * threads(S, rng, .06)[..., None])
def lattice(S, q, a, c, d, seed, r=.30, amp=.05):
    """rows of small raised diamonds"""
    rng = np.random.default_rng(seed); y, x = np.mgrid[0:S, 0:S]; u = (x + (y // q % 2) * q / 2) % q / q - .5; v = (y % q) / q - .5; m = np.clip((r + .10 - np.abs(u) - np.abs(v)) * q / 1.6, 0, 1)[..., None]; e = np.clip((v + .5), 0, 1)[..., None]; b = hexc(a) * (1 - m) + (hexc(c) * (1 - e) + hexc(d) * e) * m; return done(b * threads(S, rng, amp, 1)[..., None])
def n7g(S=512): return lattice(S, 16, '#35211a', '#a8703c', '#7a4a28', 21, .22)
def kgA(S=512): rng = np.random.default_rng(22); return done(velvet(flat('#3c4356', S) * threads(S, rng, .08)[..., None], rng, S))
def kgB(S=1024): rng = np.random.default_rng(23); b = flat('#353c4e', S); b = mixin(b, leaves(S, rng, 230, 80, 17), '#565f73', .8); b = mixin(b, vines(S, rng, 90, 120, 3), '#6b7487', .6); return done(velvet(b, rng, S))
def e5gA(S=512): return lattice(S, 8, '#6d5747', '#a18872', '#8b725e', 24, .30, .03)
def velour(c, seed, S=256): rng = np.random.default_rng(seed); return done(velvet(flat(c, S), rng, S, .05))
def e5gB(S=256): return velour('#6d5a50', 25, S)
def e6g(S=512): rng = np.random.default_rng(26); y, x = np.mgrid[0:S, 0:S]; k = (x // 64) % 2; t = ((np.where(k, x + y, x - y)) % 8) / 8; b = flat('#6a5c50', S) * (.78 + .40 * np.sin(np.pi * t))[..., None]; return done(b * threads(S, rng, .06, 1)[..., None])
def e7gA(S=512): return lattice(S, 8, '#16303b', '#2f5360', '#24424f', 27, .28, .04)
def e7gB(S=256): return velour('#173a47', 28, S)
def e8g(S=512): return lattice(S, 16, '#2b6047', '#4b8a68', '#377253', 29, .26, .05)
def e5sA(S=512): return leather(S, '#b9a180', 30, 12)
def e7sA(S=512): return leather(S, '#e2d5bb', 31)
KINDS = {f.__name__: f for f in (n7s, kmY, kmC, kmG, kmB, flora, ivy, check, plainR, hideB, wood, kGold, kRed, kNavy, s5, e5a, e5b, e6, e7r, e7d, e8, n7g, kgA, kgB, e5gA, e5gB, e6g, e7gA, e7gB, e8g, e5sA, e7sA)}
METRES = {k: .64 for k in KINDS}; METRES.update({k: .32 for k in ('kmC', 'kmG', 'kmB', 'check', 'plainR', 'hideB', 'e6', 'e7d', 'e8', 'n7g', 'kgA', 'e5gA', 'e6g', 'e7gA', 'e8g', 'e5sA', 'e7sA')}); METRES.update({k: .16 for k in ('e5gB', 'e7gB')})  # how wide one tile is on the seat
def tile(k): return Image.fromarray(KINDS[k]())
if __name__ == '__main__':
    LUT = [round(255 * (lambda v: v * 12.92 if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055)(((i / 255 / 12.92) if i / 255 <= .04045 else ((i / 255 + .055) / 1.055) ** 2.4) ** .88)) for i in range(256)]  # see LIN in seats.js
    for k in sys.argv[2:] or KINDS: tile(k).point(LUT * 3).save(f'{sys.argv[1]}/{k}.webp', quality=82, method=6); print(k, KINDS[k].__name__)
