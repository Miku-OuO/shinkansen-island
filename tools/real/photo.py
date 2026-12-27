# Surfaces from real photos (Poly Haven, CC0: colour, relief, shine and shade of each), scaled to their true size, coloured after the real platform, packed for the graphics chip:
#   python photo.py PHOTODIR OUTDIR     PHOTODIR holds NAME_diff.jpg, NAME_nor_gl.jpg, NAME_rough.jpg, NAME_ao.jpg (get them with GET=1); writes ph_*.ktx2 and photo.json (true size of each)
# ph_NAME: colour (shade in it). ph_NAMEn: tilt of the surface (r, g) and roughness (b)
import sys, os, json, math, subprocess, concurrent.futures as cf, numpy as np
from PIL import Image; Image.MAX_IMAGE_PIXELS = None
SRC, OUT = sys.argv[1:3]; ENC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ktx.mjs')
# name: photo, its size (m) as laid here, pixels, colour it should have on the average, how much of the photo's own colour stays, contrast (0 as it is), strength of the relief
M = {'wood': ('hinoki_planks', '2k', 1.89, 2048, (170, 126, 86), .82, 0, 1), 'pwood': ('silver_oak_veneer_01', '1k', 1., 1024, (212, 180, 138), 1, 0, 1), 'louvre': ('painted_metal_shutter', '2k', 1.5, 1024, (232, 231, 225), .25, .62, 1), 'sheet': ('corrugated_iron_03', '2k', 2., 1024, (132, 130, 124), .45, 0, 1), 'conc': ('plaster_grey_04', '2k', 1.5, 1024, (146, 142, 134), .8, .8, 1), 'paint': ('blue_metal_plate', '2k', 2.5, 1024, (204, 200, 188), .1, .38, 1), 'stone': ('granite_tile_03', '2k', 1.2, 1024, (166, 163, 156), .45, 0, 1)}
TILE = 'interior_tiles'; URL = 'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/%s/%s/%s_%s_%s.jpg'
if os.environ.get('GET'): [subprocess.run(['curl', '-sf', '-o', os.path.join(SRC, '%s_%s.jpg' % (n, k)), URL % (r, n, n, k, r)], check=True) for n, r in [(v[0], v[1]) for v in M.values()] + [(TILE, '4k')] for k in ('diff', 'nor_gl', 'rough', 'ao')]
def load(n, k, px=None): i = Image.open(os.path.join(SRC, '%s_%s.jpg' % (n, k))); i = i.convert('RGB' if k in ('diff', 'nor_gl') else 'L'); i = i.resize((px, px), Image.LANCZOS) if px and i.width != px else i; return np.asarray(i, np.float32)
S = {}; J = {}
def put(name, col, nrm, rough, size): J[name] = dict(size=size, px=col.shape[0]); S[name] = np.clip(col, 0, 255); n = nrm / np.linalg.norm(nrm, axis=-1, keepdims=True); S[name + 'n'] = np.dstack([n[..., 0] * 127.5 + 127.5, n[..., 1] * 127.5 + 127.5, np.clip(rough, 0, 255)])
def tone(c, want, keep, con=0): m = c.reshape(-1, 3).mean(0); g = c.mean(-1, keepdims=True) / m.mean(); return (c / m * keep + g * (1 - keep)) * np.array(want, np.float32) if not con else (1 + ((c / m * keep + g * (1 - keep)) - 1) * con) * np.array(want, np.float32)
for name, (n, res, size, px, want, keep, con, rel) in M.items():
    c, q, r, a = load(n, 'diff', px), load(n, 'nor_gl', px) / 127.5 - 1, load(n, 'rough', px), load(n, 'ao', px)[..., None] / 255; a = np.clip(a / np.percentile(a, 90), 0, 1)
    if name == 'stone': # granite slabs: the photo's dark joints lie every third of it, ours every .6 m: one slab's inside, laid twice
        k = c.shape[0] // 3; m = 12
        def two(v): t = v[m:k - m, m:k - m]; t = np.asarray(Image.fromarray(np.clip(t if v is not q else t * 127.5 + 127.5, 0, 255).astype('uint8').squeeze()).resize((px // 2, px // 2), Image.LANCZOS), np.float32); t = t if t.ndim == 3 else t[..., None]; return np.concatenate([np.concatenate([t, t[::-1, ::-1] if v is not q else np.dstack([255 - t[::-1, ::-1, 0], 255 - t[::-1, ::-1, 1], t[::-1, ::-1, 2]])], 1), np.concatenate([t[:, ::-1] if v is not q else np.dstack([255 - t[:, ::-1, 0], t[:, ::-1, 1:]]), t[::-1] if v is not q else np.dstack([t[::-1, :, 0], 255 - t[::-1, :, 1], t[::-1, :, 2]])], 1)], 0)
        c = two(c); r = two(r)[..., 0]; a = two(a * 255) / 255; q = two(q) / 127.5 - 1; y, x = np.mgrid[0:px, 0:px]; d = np.minimum(x % (px // 2), px // 2 - x % (px // 2)); a = a * np.clip(.35 + d / 3, 0, 1)[..., None]
    put(name, tone(c, want, keep, con) * a, q * np.array([rel, rel, 1]), r if name != 'louvre' else r * .75, size)
# ---- paving of cream glazed tiles 200 x 100 mm: the photographed glaze is cut out of the inside of larger tiles, one piece for each of ours; joints and rims are made
Z = 2048; P = Z / 1.2; dc, dn, dr_, da = load(TILE, 'diff'), load(TILE, 'nor_gl') / 127.5 - 1, load(TILE, 'rough'), load(TILE, 'ao') / 255; N4 = dc.shape[0]; e = N4 / 6; y, x = np.mgrid[0:Z, 0:Z] / P; row = np.floor(y / .1).astype(int); ox = x + (row % 2) * .1; idn = row * 6 + np.floor(ox / .2).astype(int) % 6; tx = ox % .2; ty = y % .1; q = np.random.RandomState(5); K4 = N4 / 1.9 / P * 1. # photo pixels to one of ours
c0 = np.array([1360., 2052.]) # the middle of one of its tiles, the others a step of e away
cen = np.array([c0 + e * np.array([i + j, j - i]) for i, j in zip(q.randint(0, 6, 72), q.randint(0, 6, 72))]); half = e * math.sqrt(2) / 2 - 50; hu, hv = .1 * N4 / 1.9, .05 * N4 / 1.9; off = np.stack([q.uniform(-(half - hu), half - hu, 72), q.uniform(-(half - hv), half - hv, 72)], 1); sg = q.choice([-1, 1], (72, 2))
u = (tx - .1) * N4 / 1.9 * sg[idn, 0] + off[idn, 0]; v = (ty - .05) * N4 / 1.9 * sg[idn, 1] + off[idn, 1]; r2 = math.sqrt(.5); X = (cen[idn, 0] + (u - v) * r2) % N4; Y = (cen[idn, 1] + (u + v) * r2) % N4
def at(a): x0, y0 = np.floor(X).astype(int), np.floor(Y).astype(int); fx, fy = X - x0, Y - y0; fx, fy = (fx[..., None], fy[..., None]) if a.ndim == 3 else (fx, fy); g = lambda i, j: a[(y0 + j) % N4, (x0 + i) % N4]; return (g(0, 0) * (1 - fx) + g(1, 0) * fx) * (1 - fy) + (g(0, 1) * (1 - fx) + g(1, 1) * fx) * fy
OUT_ = OUT; sys.argv = ['x', '/tmp']; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tiles.py'), encoding='utf8').read().split('# ---------- paving')[0]) # its noise, blur and normal
OUT = OUT_
Jn = .0028; cr = .006; dx = np.maximum(0, np.abs(tx - .1) - (.1 - Jn - cr)); dy = np.maximum(0, np.abs(ty - .05) - (.05 - Jn - cr)); inner = np.minimum(.1 - Jn - np.abs(tx - .1), .05 - Jn - np.abs(ty - .05)); d = np.where((dx > 0) & (dy > 0), cr - np.hypot(dx, dy), np.minimum(inner, .05)) + noise(Z, Z, 18, 3, seed=3) * .0006; on = np.clip(d / .0009 + .5, 0, 1); edge = np.clip(1 - d / .0045, 0, 1) * on; tilt = q.uniform(-1, 1, (72, 2)) * .0022
hgt = on * (.0022 + q.uniform(0, .0005, 72)[idn] + (tx - .1) * tilt[idn, 0] + (ty - .05) * tilt[idn, 1] - .0009 * edge ** 2); jnt = load('concrete_floor_02', 'diff', 2048) if os.path.exists(os.path.join(SRC, 'concrete_floor_02_diff.jpg')) else np.full((Z, Z, 3), 90.); nr = normal(hgt, P)
t = at(dn); tu, tv = t[..., 0] * r2 - t[..., 1] * r2, -t[..., 0] * r2 - t[..., 1] * r2; o3 = on[..., None]; nr[..., 0] = nr[..., 0] / nr[..., 2] + tu * sg[idn, 0] * on * 1.2; nr[..., 1] = nr[..., 1] / nr[..., 2] - tv * sg[idn, 1] * on * 1.2; nr[..., 2] = 1
g = at(dc); m = g.reshape(-1, 3).mean(0); g = (g / m) ** 1.15 * np.array([205, 194, 170]) * (1 + q.uniform(-.05, .05, 72)[idn])[..., None] * at(da)[..., None]; grime = np.clip(1 - d / .009, 0, 1) * (.35 + .5 * np.clip(noise(Z, Z, 140, 3, seed=10) + .4, 0, 1)); g *= 1 - .30 * (grime * on)[..., None]; g = g * o3 + jnt / jnt.mean() * np.array([84, 79, 71]) * (1 - o3); cav = 1 - np.clip((blur(hgt, 9) - hgt) * 420, 0, .62)
rg = at(dr_); rg = (rg - rg.mean()) * .9 + 255 * (.36 + .24 * grime); put('tile', g * (.45 + .55 * cav)[..., None], nr, rg * on + 235 * (1 - on), 1.2)
os.makedirs(OUT, exist_ok=True); json.dump(J, open(os.path.join(OUT, 'photo.json'), 'w'))
def enc(n):
    a = S[n].round().astype('uint8')
    q_ = 1024 if n in ('tilen', 'woodn', 'pwoodn') else 512
    if n[:-1] in S and a.shape[0] > q_: a = np.asarray(Image.fromarray(a).resize((q_, q_), Image.BOX)) # the relief needs less than the colour
    f = os.path.join('/tmp', 'ph_' + n + '.raw'); Image.fromarray(a).save(os.path.join(OUT, 'ph_' + n + '.png')); open(f, 'wb').write(np.dstack([a, np.full(a.shape[:2], 255, 'uint8')]).tobytes()); nm = n[:-1] in S; r = subprocess.run(['node', ENC, f, str(a.shape[1]), str(a.shape[0]), os.path.join(OUT, 'ph_' + n + '.ktx2'), 'uastc' if nm else 'etc1s', '0' if nm else '1', '3' if nm else '180'], capture_output=True, text=True); return n, os.path.getsize(os.path.join(OUT, 'ph_' + n + '.ktx2')) // 1024 if r.returncode == 0 else r.stderr[-400:]
if not os.environ.get('NOENC'):
    for x_ in cf.ThreadPoolExecutor(4).map(enc, [k for k in S if not os.environ.get('ONLY') or k.rstrip('n') in os.environ['ONLY'].split(',') or k in os.environ['ONLY'].split(',')]): print(x_, flush=True)
else: [Image.fromarray(S[n].round().astype('uint8')).save(os.path.join(OUT, 'ph_' + n + '.png')) for n in S]
