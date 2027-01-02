# The ballast stone by stone: a tile of crushed rock that repeats, and single stones for near the eye.
#   python stones.py OUTDIR ROCK.jpg      needs numpy, scipy, pillow; ROCK = a photo of bare rock (Poly Haven "rock_boulder_dry", CC0)
# Every stone is a block with 12 to 18 flat broken faces, 25 to 65 mm across (the sieve for Shinkansen ballast). Stones are dropped one after the other to where they find
# the lowest place, so they lie in and on each other as in a heap. Then: how high each point lies, which way it leans, how much sky it sees, the photo on each stone turned its own way.
# stone_c.webp  colour (no light in it), stone_h.png  r height, g sky seen; stone_n.webp  leaning across, along.   stones.json: single stones as small models
import numpy as np, sys, json, os
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import ConvexHull
OUT, ROCK = sys.argv[1], sys.argv[2]; R = np.random.RandomState(28)
L, N, K = 1.5, 1024, 2                      # metres, points of the picture, how much finer it is worked out
M = N * K; PX = L / M
def rot(): q = R.normal(size=4); q /= np.linalg.norm(q); w, x, y, z = q; return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
def planes(size): # faces spread over the ball, uneven distances: a broken stone, not a ball
    n = R.randint(12, 19); g = np.arange(n) + .5; f = np.arccos(1 - 2 * g / n); t = np.pi * (1 + 5 ** .5) * g; A = np.c_[np.cos(t) * np.sin(f), np.sin(t) * np.sin(f), np.cos(f)] + R.normal(0, .30, (n, 3)); A /= np.linalg.norm(A, axis=1)[:, None]
    d = size / 2 * R.uniform(.72, 1.0, n); s = np.array([1, R.uniform(.72, 1), R.uniform(.5, .85)]); A = A / s; l = np.linalg.norm(A, axis=1); return (A / l[:, None]), d / l
def lay(A, d, r): # heights of its upper and lower side on the grid, round its own middle
    q = np.arange(-r, r + 1) * PX; X, Y = np.meshgrid(q, q); up = A[:, 2] > 1e-3; dn = A[:, 2] < -1e-3
    hi = ((d[up][:, None, None] - A[up, 0][:, None, None] * X - A[up, 1][:, None, None] * Y) / A[up, 2][:, None, None]); k = hi.argmin(0); hi = hi.min(0)
    lo = ((d[dn][:, None, None] - A[dn, 0][:, None, None] * X - A[dn, 1][:, None, None] * Y) / A[dn, 2][:, None, None]).max(0); return hi, lo, hi > lo, np.where(up)[0][k], X, Y
H = np.full((M, M), -.02, 'f4'); ID = np.zeros((M, M), 'i4'); FX = np.zeros((M, M, 2), 'f4'); FC = np.zeros((M, M), 'i2'); S = []
n_all = int(float(os.environ.get('MANY', 5200)))
for i in range(1, n_all):
    size = np.clip(R.lognormal(np.log(.044), .24), .024, .068); A, d = planes(size); best = None
    for _ in range(2): # two ways of lying: the flatter one wins
        q = A @ rot().T; r = int(size * .62 / PX) + 2; t = lay(q, d, r); ht = (t[0] - t[1])[t[2]].max(); best = (ht, q, t, r) if best is None or ht < best[0] else best
    _, A, (hi, lo, ok, fc, X, Y), r = best; g = np.arange(-r, r + 1); b = None
    for _ in range(10): # the lowest of ten places
        x, y = R.randint(0, M, 2); ix = (y + g[:, None]) % M, (x + g[None]) % M; w = H[ix]; z = (w - lo)[ok]; z = np.partition(z, -max(2, int(z.size * .035)))[-max(2, int(z.size * .035))] # corners bite in a little between their neighbours
        top = z + hi[ok].max()
        if b is None or top < b[0]: b = (top, z, ix, w)
    top, z, ix, w = b; new = hi + z; m = ok & (new > w); 
    w = np.where(m, new, w); H[ix] = w; q = ID[ix]; q[m] = i; ID[ix] = q; q = FC[ix]; q[m] = fc[m]; FC[ix] = q; q = FX[ix]; q[m] = np.stack([X, Y], -1)[m]; FX[ix] = q; S.append(size)
H = H - gaussian_filter(H, .055 / PX, mode='wrap'); lo, hi = np.percentile(H, [1.5, 99.8]); lo, hi = max(lo, -.070), min(hi, .034); H = np.clip(H, lo - .01, hi + .004) # a raked bed: the heap's own ups and downs taken out
print('height', lo, hi, 'stones seen', len(np.unique(ID)))
# chipped edges and a rough skin: the faces are not glass
pad = lambda a, s: gaussian_filter(a, s, mode='wrap'); nz = pad(R.normal(size=(M, M)), 2.2); nz /= nz.std(); n2 = pad(R.normal(size=(M, M)), 7); n2 /= n2.std()
edge = np.zeros((M, M), bool); 
for s, a in ((1, 0), (1, 1)): edge |= ID != np.roll(ID, s, a)
HS = pad(H, 1.6); HS = np.where(pad(edge.astype('f4'), 1.5) > .06, H, HS) + nz * .00022 + n2 * .00035
h = (HS - lo) / (hi - lo)
# sky seen from each point: along 16 directions the steepest thing in the way
ao = np.zeros((M // 2, M // 2), 'f4'); h2 = HS.reshape(M // 2, 2, M // 2, 2).mean((1, 3)); p2 = PX * 2
for a in np.arange(16) / 16 * 2 * np.pi:
    t = np.zeros_like(h2)
    for s in (1.5, 3, 5, 8, 12, 18, 27, 40): dx, dy = int(round(np.cos(a) * s)), int(round(np.sin(a) * s)); t = np.maximum(t, (np.roll(h2, (dy, dx), (0, 1)) - h2) / (np.hypot(dx, dy) * p2))
    ao += 1 - (t / np.sqrt(1 + t * t))
ao /= 16
# colour: andesite, grey with some bluish, brown and pale ones, on each stone its own piece of the photo
P = np.asarray(Image.open(ROCK).convert('RGB'), 'f4') / 255; P = np.where(P <= .04045, P / 12.92, ((P + .055) / 1.055) ** 2.4); PL = P @ [.3, .59, .11]; mean = PL.mean(); PH = P.shape[0]
n = n_all; off = R.uniform(0, PH, (n, 2)); an = R.uniform(0, 6.28, n); sc = PH / .42; u = FX[..., 0] * np.cos(an)[ID] - FX[..., 1] * np.sin(an)[ID]; v = FX[..., 0] * np.sin(an)[ID] + FX[..., 1] * np.cos(an)[ID]
q = [(v * sc + off[ID, 0] + FC * 37.) % PH, (u * sc + off[ID, 1] + FC * 53.) % PH]; ph = np.stack([map_coordinates(P[..., k], q, order=1, mode='wrap') for k in range(3)], -1)
base = np.array([[.205, .200, .195], [.165, .172, .182], [.235, .205, .172], [.30, .285, .265], [.115, .113, .112], [.215, .175, .140]]); pick = R.choice(6, n, p=[.38, .21, .16, .05, .13, .07]); tone = base[pick] * np.exp(R.normal(0, .16, n))[:, None]
rel = ph / mean; rl = (ph @ [.3, .59, .11] / mean)[..., None]; rel = rl ** .8 * (rel / np.maximum(rl, .05)) ** .55
c = tone[ID] * (.25 + .75 * rel); dust = np.clip(.5 + .5 * n2, 0, 1)[..., None] * np.clip(1 - h, 0, 1)[..., None]; c = c * (1 - .35 * dust) + np.array([.17, .135, .10]) * .35 * dust
worn = np.clip((HS - pad(HS, 5)) * 420, 0, 1)[..., None]; c *= 1 + .30 * worn # edges rubbed pale
sh = lambda a: a.reshape(N, K, N, K, -1).mean((1, 3)).squeeze(); srgb = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.clip(a, 1e-6, None) ** (1 / 2.4) - .055)
gx = (np.roll(HS, -1, 1) - np.roll(HS, 1, 1)) / (2 * PX); gy = (np.roll(HS, -1, 0) - np.roll(HS, 1, 0)) / (2 * PX); gx, gy = np.clip(gx, -2.6, 2.6), np.clip(gy, -2.6, 2.6); l = 1 / np.sqrt(1 + gx * gx + gy * gy); nx, ny = sh(-gx * l), sh(-gy * l)
c = sh(c.astype('f4')); hh = np.clip(sh(h.astype('f4')), 0, 1); ao2 = np.clip(ao.reshape(N, M // 2 // N, N, M // 2 // N).mean((1, 3)), 0, 1)
b8 = lambda a: np.clip(a * 255 + .5, 0, 255).astype('u1')
# row 0 of the picture is y = 0, along the line
Image.fromarray(b8(srgb(c))).save(f'{OUT}/stone_c.webp', quality=86, method=6); Image.fromarray(np.dstack([b8(hh), b8(ao2), np.zeros((N, N), 'u1')])).save(f'{OUT}/stone_h.webp', quality=90, method=6); Image.fromarray(np.dstack([b8(nx * .5 + .5), b8(ny * .5 + .5), np.full((N, N), 128, 'u1')])).save(f'{OUT}/stone_n.webp', quality=88, method=6)
# single stones: hulls of the same broken blocks, size 1
G = []
for i in range(10):
    while True:
        A, d = planes(1.); q = A @ rot().T; t = [np.linalg.solve(q[list(e)], d[list(e)]) for e in __import__('itertools').combinations(range(len(d)), 3) if abs(np.linalg.det(q[list(e)])) > 1e-3]; t = np.array([v for v in t if (q @ v <= d + 1e-6).all()]); h_ = ConvexHull(t)
        if 14 <= len(h_.vertices) <= 22: break
    k = {v: j for j, v in enumerate(h_.vertices)}; F = [[k[a] for a in (f if np.dot(np.cross(t[f[1]] - t[f[0]], t[f[2]] - t[f[0]]), e[:3]) > 0 else f[::-1])] for f, e in zip(h_.simplices, h_.equations)]; G.append({'p': [round(float(v), 3) for v in t[h_.vertices].ravel()], 'f': [int(v) for f in F for v in f]})
json.dump({'range': round(float(hi - lo), 4), 'top': round(float(hi), 4), 'stones': G}, open(f'{OUT}/stones.json', 'w'), separators=(',', ':')); print('tris', [len(g['f']) // 3 for g in G])
np.savez('/tmp/stones_dbg.npz', h=hh, ao=ao2, nx=nx, ny=ny, c=c); print('range m', hi - lo, 'mean h', hh.mean(), 'ao', ao2.mean(), 'colour', c.mean((0, 1)))
