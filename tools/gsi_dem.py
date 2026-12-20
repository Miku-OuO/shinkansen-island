"""Replace dem12/ tiles with bare-ground elevation from GSI (国土地理院).

dem12/ came from AWS Terrain Tiles, which in Japanese cities is a surface model:
building roofs are in it (Tokyo station ground jumped 0-49 m). GSI's DEM5A / DEM10B are
ground-only (DTM). For each z12 tile in the given range this downloads GSI tiles and writes
a new dem12/X_Y.png.

Usage: python3 tools/gsi_dem.py CACHE_DIR X0 X1 Y0 Y1 [--feather PX]
  CACHE_DIR  where downloaded GSI tiles are kept (outside the repo)
  X0..Y1     z12 tile range, inclusive
  --feather  outermost pixels of the range blended back to the old tiles, so the edge of
             the replaced area has no step (default 32 px, about 1 km)
  --old DIR  where to read the old AWS tiles from (default dem12/; give a copy when re-running)

Sampling: the browser and tools/track_profile.py read a dem12 value as the height AT the
integer mercator pixel (X, Y), so each value here is the mean of the GSI cells around that
point: an 8x8 block of DEM5A (z15), else a 4x4 block of DEM10B (z14). Water has no GSI
value: there the old value is kept if it is below 0, else 0.

Encoding (same as before, plus a fraction): h = R*256 + G - 200 + B/256 metres, in 0.25 m steps.
"""
import sys, os, itertools, urllib.request, urllib.error, time, concurrent.futures as cf
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEM12 = os.path.join(ROOT, 'dem12')
SRC = (('dem5a_png', 15, 8), ('dem_png', 14, 4))  # name, zoom, cells per z12 pixel


def fetch(cache, name, z, x, y):
    f = f'{cache}/{name}/{z}/{x}_{y}.png'
    if os.path.exists(f) or os.path.exists(f + '.404'): return
    os.makedirs(os.path.dirname(f), exist_ok=True)
    for a in range(4):
        try:
            with urllib.request.urlopen(f'https://cyberjapandata.gsi.go.jp/xyz/{name}/{z}/{x}/{y}.png', timeout=30) as r: d = r.read()
            open(f, 'wb').write(d); return
        except urllib.error.HTTPError as e:
            if e.code == 404: open(f + '.404', 'w').close(); return
        except Exception: pass
        time.sleep(2 + 3 * a)
    raise RuntimeError(f'download failed: {name} {z}/{x}/{y}')


def gsi_tile(cache, name, z, x, y):
    f = f'{cache}/{name}/{z}/{x}_{y}.png'
    if not os.path.exists(f): return np.full((256, 256), np.nan)
    a = np.asarray(Image.open(f).convert('RGB')).astype(np.int64)
    v = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
    h = np.where(v < 2 ** 23, v, v - 2 ** 24) * 0.01
    h[v == 2 ** 23] = np.nan
    return h


def mosaic(cache, name, z, k, x12, y12):
    """GSI grid around z12 tile (x12, y12), with a margin of k/2 cells on every side."""
    n = 256 * k; m = k // 2; big = np.full((n + 2 * k, n + 2 * k), np.nan)
    x0, y0 = x12 * k - 1, y12 * k - 1  # one extra GSI tile each side for the margin
    for i in range(k + 2):
        for j in range(k + 2):
            t = gsi_tile(cache, name, z, x0 + i, y0 + j)
            # big index 0 corresponds to GSI pixel (x12*k*256 - k)
            gx = (x0 + i) * 256 - (x12 * k * 256 - k); gy = (y0 + j) * 256 - (y12 * k * 256 - k)
            sx0, sy0 = max(0, -gx), max(0, -gy); sx1, sy1 = min(256, big.shape[1] - gx), min(256, big.shape[0] - gy)
            if sx1 > sx0 and sy1 > sy0: big[gy + sy0:gy + sy1, gx + sx0:gx + sx1] = t[sy0:sy1, sx0:sx1]
    # block centred on z12 point (X, Y) = GSI cells k*X - k/2 .. k*X + k/2 - 1
    s = big[k - m:k - m + n, k - m:k - m + n].reshape(256, k, 256, k)
    ok = np.isfinite(s); cnt = ok.sum(axis=(1, 3))
    mean = np.where(ok, s, 0).sum(axis=(1, 3)) / np.maximum(cnt, 1)
    return mean, cnt / (k * k)


OLD = DEM12
def old_tile(x, y):
    f = os.path.join(OLD, f'{x}_{y}.png')
    if not os.path.exists(f): return np.zeros((256, 256))
    a = np.asarray(Image.open(f).convert('RGB')).astype(np.float64)
    return a[..., 0] * 256 + a[..., 1] - 200 + a[..., 2] / 256


def encode(h):
    q = np.clip(np.round((h + 200) * 4) * 64, 0, 65535 * 256 + 192).astype(np.int64)  # 0.25 m steps keep the PNGs small
    rgb = np.stack([q >> 16, (q >> 8) & 255, q & 255], -1).astype(np.uint8)
    return Image.fromarray(rgb, 'RGB')


def main():
    global OLD
    a = sys.argv[1:]; feather = 32
    if '--old' in a: i = a.index('--old'); OLD = a[i + 1]; del a[i:i + 2]
    if '--feather' in a: i = a.index('--feather'); feather = int(a[i + 1]); del a[i:i + 2]
    cache = a[0]; X0, X1, Y0, Y1 = map(int, a[1:5])
    jobs = []
    for x12, y12 in itertools.product(range(X0 - 1, X1 + 2), range(Y0 - 1, Y1 + 2)):
        for name, z, k in SRC:
            for dx, dy in itertools.product(range(k), range(k)): jobs.append((cache, name, z, x12 * k + dx, y12 * k + dy))
    # neighbours of the range are only needed for the half-cell margin: fetch just their edge tiles
    inner = lambda j: X0 * SRC[0][2] - 1 <= j[3] <= (X1 + 1) * SRC[0][2] if j[1] == 'dem5a_png' else X0 * 4 - 1 <= j[3] <= (X1 + 1) * 4
    innery = lambda j: Y0 * SRC[0][2] - 1 <= j[4] <= (Y1 + 1) * SRC[0][2] if j[1] == 'dem5a_png' else Y0 * 4 - 1 <= j[4] <= (Y1 + 1) * 4
    jobs = [j for j in jobs if inner(j) and innery(j)]
    with cf.ThreadPoolExecutor(6) as ex: list(ex.map(lambda j: fetch(*j), jobs))
    W = (X1 - X0 + 1) * 256; Hh = (Y1 - Y0 + 1) * 256
    for x12, y12 in itertools.product(range(X0, X1 + 1), range(Y0, Y1 + 1)):
        a5, f5 = mosaic(cache, 'dem5a_png', 15, 8, x12, y12)
        a10, f10 = mosaic(cache, 'dem_png', 14, 4, x12, y12)
        old = old_tile(x12, y12)
        new = np.where(f5 >= .5, a5, np.where(f10 >= .5, a10, np.minimum(old, 0)))
        # distance (in z12 px) to the edge of the replaced range, for feathering
        gx = (x12 - X0) * 256 + np.arange(256); gy = (y12 - Y0) * 256 + np.arange(256)
        d = np.minimum.outer(np.minimum(gy, Hh - 1 - gy), np.minimum(gx, W - 1 - gx))
        w = np.clip(d / feather, 0, 1) if feather > 0 else np.ones_like(d, float)
        h = w * new + (1 - w) * old
        encode(h).save(os.path.join(DEM12, f'{x12}_{y12}.png'), optimize=True)
        print(f'{x12}_{y12}: DEM5A {np.mean(f5 >= .5) * 100:.0f}%  DEM10B {np.mean((f5 < .5) & (f10 >= .5)) * 100:.0f}%  water {np.mean((f5 < .5) & (f10 < .5)) * 100:.0f}%  '
              f'old {old.min():.0f}..{old.max():.0f} m -> new {h.min():.1f}..{h.max():.1f} m', flush=True)


if __name__ == '__main__':
    main()
