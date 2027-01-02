# The surfaces of a platform, with their relief and shine, made to look like photos of the real ones (see README); nothing is copied from a photo:
#   python tiles.py OUTDIR     writes tile.webp + tileN.webp (cream paving, repeats every 1.2 m) and trim.webp + trimN.webp (bands that repeat along x, 2.4 m)
# colour in rgb, roughness in a; the N pictures hold the tilt of the surface (r, g) and how deep a place lies in shade (b)
import sys, os, json, numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'; R = np.random.RandomState(11)
def noise(w, h, px, oct=4, py=None, seed=0): # repeats at its borders
    q = np.random.RandomState(seed + 17); a = np.zeros((h, w)); t = 0; py = py or px
    for o in range(oct):
        gx, gy = max(1, round(w / px * 2 ** o)), max(1, round(h / py * 2 ** o)); g = q.rand(gy, gx)
        if gx >= w and gy >= h: g = q.rand(h, w); b = g
        else: g = np.pad(g, 4, mode='wrap'); s = Image.fromarray((g * 65535).astype(np.int32), 'I').convert('F'); W2, H2 = int(w * (gx + 8) / gx), int(h * (gy + 8) / gy); b = np.asarray(s.resize((W2, H2), Image.BICUBIC)) / 65535; ox, oy = round(W2 * 4 / (gx + 8)), round(H2 * 4 / (gy + 8)); b = b[oy:oy + h, ox:ox + w]
        a += (b - .5) * .5 ** o; t += .5 ** o * .5
    return a / t # about -1 to 1
def blur(a, r): k = int(r * 3) + 1; p = np.pad(a, k, mode='wrap'); f = np.exp(-.5 * (np.arange(-k, k + 1) / r) ** 2); f /= f.sum(); p = np.apply_along_axis(lambda v: np.convolve(v, f, 'same'), 0, p); p = np.apply_along_axis(lambda v: np.convolve(v, f, 'same'), 1, p); return p[k:-k, k:-k]
def normal(hgt, ppm, wrapy=True): # height in metres
    dx = (np.roll(hgt, -1, 1) - np.roll(hgt, 1, 1)) * ppm / 2; dy = (np.roll(hgt, -1, 0) - np.roll(hgt, 1, 0)) * ppm / 2
    if not wrapy: dy[0] = dy[-1] = 0
    n = np.stack([-dx, dy, np.ones_like(dx)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True)
def save(name, col, rough, nor, cav, q=88):
    Image.fromarray(np.dstack([np.clip(col, 0, 255), np.clip(rough, 0, 1) * 255]).astype('uint8'), 'RGBA').save(os.path.join(OUT, name + '.webp'), quality=q, alpha_quality=80, method=6, exact=True)
    Image.fromarray(np.dstack([nor[..., 0] * .5 + .5, nor[..., 1] * .5 + .5, np.clip(cav, 0, 1)]).clip(0, 1).__mul__(255).astype('uint8')).save(os.path.join(OUT, name + 'N.webp'), quality=90, method=6); print(name, [os.path.getsize(os.path.join(OUT, name + s + '.webp')) // 1024 for s in ('', 'N')])

# ---------- paving: glazed cream tiles 200 x 100 mm in brick bond, dark joints ----------
S = 1024; P = S / 1.2; y, x = np.mgrid[0:S, 0:S] / P; row = np.floor(y / .1).astype(int); ox = x + (row % 2) * .1; c = np.floor(ox / .2).astype(int) % 6; tx = ox % .2; ty = y % .1; idn = row * 6 + c; q = np.random.RandomState(5)
J = .0028; cr = .006 # half a joint, rounded corners
dx = np.maximum(0, np.abs(tx - .1) - (.1 - J - cr)); dy = np.maximum(0, np.abs(ty - .05) - (.05 - J - cr)); d = cr - np.hypot(dx, dy) - np.where((dx == 0) & (dy == 0), 0, 0); inner = np.minimum(.1 - J - np.abs(tx - .1), .05 - J - np.abs(ty - .05)); d = np.where((dx > 0) & (dy > 0), d, np.minimum(inner, .05)) # metres in from the tile's outline
d = d + noise(S, S, 9, 3, seed=3) * .0006; on = np.clip(d / .0010 + .5, 0, 1); edge = np.clip(1 - d / .0045, 0, 1) * on
tilt = q.uniform(-1, 1, (72, 2)) * .0022; hgt = on * (.0022 + q.uniform(0, .0005, 72)[idn] + (tx - .1) * tilt[idn, 0] + (ty - .05) * tilt[idn, 1] - .0009 * edge ** 2) + noise(S, S, 5, 3, seed=4) * .00004 * on + noise(S, S, 60, 3, seed=5) * .00012 * on + (1 - on) * noise(S, S, 4, 2, seed=6) * .0003
hue = np.array([(214, 204, 182), (208, 197, 173), (220, 211, 191), (204, 191, 165), (212, 203, 186)], float)[q.randint(0, 5, 72)]; col = hue[idn] + (q.uniform(-5, 5, 72)[idn] + noise(S, S, 150, 4, seed=7) * 7 + noise(S, S, 14, 3, seed=8) * 5)[..., None]
sp = noise(S, S, 3.2, 2, seed=9); col -= np.clip(sp - .42, 0, 1)[..., None] * 95 * np.array([.8, .95, 1.1]); col += np.clip(-sp - .5, 0, 1)[..., None] * 40 # specks in the clay
grime = np.clip(1 - d / .009, 0, 1) * (.35 + .5 * np.clip(noise(S, S, 70, 3, seed=10) + .4, 0, 1)); col *= (1 - .30 * grime * on)[..., None]
ch = np.clip(noise(S, S, 11, 3, seed=12) - .47, 0, 1) * 5 * (edge > .25); ch = np.clip(ch, 0, 1); col = col * (1 - ch[..., None] * .35) # chipped rims
jc = np.array([92, 86, 78.]) + (noise(S, S, 40, 4, seed=13) * 16 + noise(S, S, 3, 2, seed=14) * 9)[..., None]; col = col * on[..., None] + jc * (1 - on[..., None]); scr = np.zeros((S, S)); im = Image.new('L', (S, S)); dr = ImageDraw.Draw(im)
for _ in range(46): a = q.uniform(-.5, .5) + (q.rand() < .3) * 1.5; X, Y, l = q.uniform(0, S), q.uniform(0, S), q.uniform(20, 110); [dr.line([(X + i * S, Y + j * S), (X + i * S + l * np.cos(a), Y + j * S + l * np.sin(a))], fill=int(q.uniform(40, 130)), width=1) for i in (-1, 0, 1) for j in (-1, 0, 1)]
scr = np.asarray(im, float) / 255 * on; col -= scr[..., None] * 26
rough = .34 + .10 * noise(S, S, 90, 4, seed=15) + .05 * noise(S, S, 8, 2, seed=16) + .22 * grime + q.uniform(-.05, .05, 72)[idn] + .2 * ch + .12 * scr; rough = rough * on + .92 * (1 - on)
cav = 1 - np.clip((blur(hgt, 5) - hgt) * 420, 0, .62); save('tile', col, rough, normal(hgt, P), cav)

# ---------- bands: each repeats along x every 2.4 m ----------
W = 2048; H = 1216; PX = W / 2.4; col = np.zeros((H, W, 3)); rg = np.ones((H, W)) * .6; nr = np.zeros((H, W, 3)); nr[..., 2] = 1; cv = np.ones((H, W)); TAB = {}; top = 0
def band(name, h, metres, fn): # h pixels tall, metres = the height it stands for
    global top
    y, x = np.mgrid[0:h, 0:W].astype(float); x /= PX; y = y / h * metres; c, r, z = fn(x, y, h, PX if metres is None else h / metres); g = 4
    # relief: the pixel is not square where a band is squeezed, so each way has its own measure
    dx = (np.roll(z, -1, 1) - np.roll(z, 1, 1)) * PX / 2; dy = np.gradient(z, axis=0) * h / metres; n = np.stack([-dx, dy, np.ones_like(dx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); pad = np.pad(z, ((12, 12), (0, 0)), 'edge'); k = 1 - np.clip((blur(pad, 5)[12:-12] - z) * 260, 0, .7)
    for dst, src in ((col, c), (rg, np.broadcast_to(r, (h, W))), (nr, n), (cv, k)): dst[top + g:top + g + h] = src; dst[top:top + g] = src[:1]; dst[top + g + h:top + 2 * g + h] = src[-1:]
    TAB[name] = [round((top + g) / H, 5), round((top + g + h) / H, 5), metres]; top += h + 2 * g
flat = lambda c, h: np.ones((h, W, 3)) * np.array(c, float)
def wood(x, y, h, p): # two boards with a gap, oiled oak, screws
    c = flat((176, 122, 74), h); b = (y > .058).astype(int); yy = y - .058 * b; g = noise(W, h, 420, 5, 6, seed=21) * 26 + noise(W, h, 160, 4, 2.6, seed=22) * 15 + noise(W, h, 900, 2, 60, seed=23) * 12; fig = np.sin((yy * 420 + noise(W, h, 500, 3, 40, seed=24) * 5)) * 6; c = c + (g + fig)[..., None] * np.array([1, .86, .66]) + (b * 9 - 4)[..., None]
    gap = np.clip(1 - np.minimum(yy, .058 - yy) / .0032, 0, 1); z = -.006 * gap ** 2 + g * 3e-6; c *= (1 - .82 * np.clip(gap * 1.5, 0, 1))[..., None]; r = .46 + noise(W, h, 90, 3, 12, seed=25) * .08 + .3 * gap
    for sx in np.arange(.2, 2.4, .4):
        for sy in (.029, .087): q = np.hypot(x - sx, y - sy); m = np.clip(1.6 - q / .0030, 0, 1); c = c * (1 - m[..., None]) + np.array([150, 148, 142.]) * m[..., None]; z -= .0008 * m; r = r * (1 - m) + .3 * m
    dirt = np.clip(noise(W, h, 200, 4, seed=26) - .1, 0, 1); return c * (1 - .16 * dirt)[..., None], r + .1 * dirt, z
def louvre(x, y, h, p): t = (y % .05) / .05; z = .016 * (1 - t) ** 1 * (t < .92) - .010 * (t >= .92); z = np.where(t < .92, .014 * t, -.004); c = flat((236, 234, 227), h) + noise(W, h, 300, 4, seed=31)[..., None] * 5; sh = np.clip((t - .86) / .06, 0, 1); c *= (1 - .55 * sh)[..., None] * (1 - .10 * (1 - t) ** 3)[..., None]; streak = np.clip(noise(W, h, 26, 3, 700, seed=32) - .3, 0, 1); return c * (1 - .22 * streak)[..., None], .42 + .2 * streak, z
def sheet(x, y, h, p): t = (y % .1) / .1; s = np.clip(np.sin(t * 6.2832) * 2.2, -1, 1); z = .011 * s; n = noise(W, h, 260, 5, seed=41); st = np.clip(noise(W, h, 60, 4, 400, seed=42) - .25, 0, 1); c = flat((126, 122, 114), h) + (n * 11)[..., None]; c = c * (1 - .20 * (s < 0))[..., None] * (1 - .35 * st[..., None] * np.array([.6, .9, 1.1])); return c, .66 + n * .06, z
def paint(x, y, h, p): # cream paint on steel: brush, dust that ran down, chips with rust
    n = noise(W, h, 500, 5, seed=51); st = np.clip(noise(W, h, 18, 3, 600, seed=52) - .2, 0, 1); c = flat((206, 202, 190), h) + (n * 6 + noise(W, h, 9, 2, seed=53) * 2)[..., None]; c *= 1 - .20 * st[..., None] * np.array([.8, 1, 1.25]); k = np.clip((noise(W, h, 34, 4, seed=54) - .74) * 12, 0, 1); c = c * (1 - k[..., None]) + (np.array([112, 74, 50.]) + noise(W, h, 6, 2, seed=55)[..., None] * 24) * k[..., None]; rm = np.clip((noise(W, h, 34, 4, seed=54) - .69) * 12, 0, 1) * (1 - k); c *= 1 - .18 * rm[..., None]; return c, .44 + .12 * st + .4 * k, -.0004 * k + noise(W, h, 12, 3, seed=56) * .00005
def steel(x, y, h, p): b = noise(W, h, 700, 3, 1.6, seed=61); s = np.clip(noise(W, h, 120, 4, seed=62) - .1, 0, 1); c = flat((172, 172, 170), h) + (b * 13)[..., None]; c *= (1 - .12 * s)[..., None]; return c, .27 + .07 * b + .22 * s, b * .000012
def tray(x, y, h, p): # cable tray of punched sheet, seen from below
    u = (x % .04) / .04; r = np.floor(y / .03).astype(int); u = ((x + (r % 2) * .02) % .04) / .04; v = (y % .03) / .03; hole = np.clip(4 * (1 - np.maximum(np.abs(u - .5) / .32, np.abs(v - .5) / .26)), 0, 1); e = np.minimum(y, .3 - y); hole *= e > .02; c = flat((200, 194, 178), h) + (noise(W, h, 200, 4, seed=71) * 9)[..., None]; c = c * (1 - hole[..., None]) + np.array([34, 33, 31.]) * hole[..., None]; lip = np.clip(1 - e / .008, 0, 1); return c * (1 - .12 * lip)[..., None], .55 + .3 * hole, -.004 * hole + .004 * lip
def grey(x, y, h, p): n = noise(W, h, 120, 5, seed=81); return flat((120, 121, 120), h) + (n * 8)[..., None], .55 + n * .08, n * .00004
def rubber(x, y, h, p): n = noise(W, h, 30, 4, seed=91); return flat((38, 38, 40), h) + (n * 5)[..., None], .7 + n * .1, n * .00005
def white(x, y, h, p): n = noise(W, h, 300, 4, seed=95); return flat((234, 233, 228), h) + (n * 4)[..., None], .36 + n * .05, n * .00003
def hazard(x, y, h, p): t = ((x + y * .9) % .2) / .2; s = np.clip((np.abs(t - .5) - .25) * 40 + .5, 0, 1); n = noise(W, h, 90, 5, seed=97); k = np.clip((n - .55) * 8, 0, 1); c = np.array([232, 230, 222.]) * s[..., None] + np.array([188, 44, 38.]) * (1 - s[..., None]) + (n * 7)[..., None]; return c * (1 - .25 * k[..., None]), .38 + .25 * k, n * .00004
def conc(x, y, h, p): n = noise(W, h, 260, 6, seed=99); a = np.clip(noise(W, h, 7, 2, seed=98) - .55, 0, 1); return flat((148, 143, 134), h) + (n * 14)[..., None] - a[..., None] * 90, .85 + n * .05, -a * .0016 + n * .0002
def black(x, y, h, p): n = noise(W, h, 200, 4, seed=93); return flat((44, 42, 42), h) + (n * 4)[..., None], .34 + n * .08, n * .00003
def pwood(x, y, h, p): g = noise(W, h, 420, 5, 7, seed=101) * 16 + noise(W, h, 120, 4, 2.6, seed=102) * 9; c = flat((214, 180, 134), h) + g[..., None] * np.array([1, .9, .72]); return c, .42 + noise(W, h, 90, 3, seed=103) * .06, g * 2e-6
def tact(x, y, h, p): # yellow tiles for the blind, 300 mm with 25 dots, a joint between them
    u = x % .3; v = y; j = np.clip(1 - np.minimum(np.minimum(u, .3 - u), np.minimum(v, .3 - v)) / .0022, 0, 1); a = (u - .03) % .06 - .03 + 0; a = ((u - .0) % .06) - .03; b = (v % .06) - .03; r = np.hypot(a, b); dot = np.clip((.0145 - r) / .0035, 0, 1); n = noise(W, h, 240, 5, seed=111); wear = dot * np.clip(.55 + noise(W, h, 130, 3, seed=112), 0, 1); idn = np.floor(x / .3).astype(int); t = np.array([0, 7, -6, 3, -9, 5, -2, 8])[idn % 8]; c = flat((226, 178, 34), h) + (n * 5 + t * .8)[..., None]; c *= (1 - .10 * np.clip(noise(W, h, 40, 4, seed=113) - .05, 0, 1) * (1 - dot))[..., None]; c = c * (1 + .10 * dot[..., None] * np.array([1., 1., .9])) * (1 - .10 * wear[..., None] * np.array([.5, .6, 1.3])); c = c * (1 - .62 * j[..., None]); sk = np.clip((r - .0130) / .002, 0, 1) * np.clip((.0200 - r) / .004, 0, 1); c *= (1 - .34 * sk)[..., None]; return c, .50 - .14 * wear + .3 * j + n * .05, .0045 * dot - .002 * j
def stone(x, y, h, p): # the kerb: light granite slabs of .6 m
    u = x % .6; j = np.clip(1 - np.minimum(u, .6 - u) / .002, 0, 1); n = noise(W, h, 5, 2, seed=121); m = noise(W, h, 200, 4, seed=122); return (flat((170, 166, 158), h) + (n * 26 + m * 9)[..., None]) * (1 - .6 * j[..., None]), .7 + m * .05, n * .00012 - .001 * j
for n, h, m, f in (('wood', 100, .116, wood), ('louvre', 110, .2, louvre), ('sheet', 120, .4, sheet), ('paint', 120, .3, paint), ('steel', 80, .2, steel), ('tray', 100, .3, tray), ('grey', 44, .1, grey), ('rubber', 24, .06, rubber), ('white', 44, .1, white), ('hazard', 66, .2, hazard), ('conc', 44, .1, conc), ('black', 24, .06, black), ('pwood', 40, .1, pwood), ('tact', 128, .3, tact), ('stone', 44, .2, stone)): band(n, h, m, f)
print('used', top, 'of', H); nr2 = nr; save('trim', col, rg, nr2, cv); json.dump(TAB, open(os.path.join(OUT, 'trim.json'), 'w')); Image.fromarray(np.clip(col, 0, 255).astype('uint8')).save(os.path.join(OUT, 'trim_look.png'))
