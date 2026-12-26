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
KINDS = {'n7s': n7s}; METRES = {'n7s': .64}
def tile(k): return Image.fromarray(KINDS[k]())
if __name__ == '__main__': tile(sys.argv[2]).save(f'{sys.argv[1]}/{sys.argv[2]}.webp', quality=82, method=6)
