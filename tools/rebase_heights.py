"""Move baked heights in stations3d.json and depots.json after track.json / dem12 changed.

stations3d.json and depots.json store some heights as absolute metres that were taken from
the track profile and the DEM at build time (platforms and canopies built at track level,
empty-run and depot tracks). When tools/gsi_dem.py and tools/track_profile.py change those,
run this with the OLD track.json and the OLD dem12 folder:

    python3 tools/rebase_heights.py OLD_TRACK_JSON OLD_DEM12_DIR

Absolute station heights (features with 'a') move by how much the track moved at the nearest
track sample of that station's lines (dT). Depot nodes do too near the main line; where the
depot lines run away from the main line it blends to how much the ground moved (dG) instead.
Places where neither changed are left exactly as they were.
"""
import json, math, os, re, sys, base64
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLD_TRACK, OLD_DEM = sys.argv[1], sys.argv[2]
html = open(os.path.join(ROOT, 'index.html'), encoding='utf8').read()
rail = json.loads(re.search(r'^\s*const RAIL=(\{.*\});\s*$', html, re.M).group(1))
NEW = json.load(open(os.path.join(ROOT, 'track.json'))); OLD = json.load(open(OLD_TRACK))
SM = json.load(open(os.path.join(ROOT, 'stmeta.json')))
N = 4096 * 256; C = {}


def tile(d, x, y):
    k = (d, x, y)
    if k not in C:
        f = os.path.join(d, f'{x}_{y}.png')
        if os.path.exists(f):
            a = np.asarray(Image.open(f).convert('RGB')).astype(float); C[k] = a[..., 0] * 256 + a[..., 1] - 200 + a[..., 2] / 256
        else: C[k] = None
    return C[k]


def hLL(d, lat, lon):  # same bilinear sampling as the browser
    r = math.radians(lat); px = (lon + 180) / 360 * N; py = (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * N
    x0 = math.floor(px); y0 = math.floor(py); fx = px - x0; fy = py - y0; v = 0
    for dx, dy, w in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
        X = x0 + dx; Y = y0 + dy; t = tile(d, X >> 8, Y >> 8); v += w * (t[Y & 255, X & 255] if t is not None else 0)
    return v


gN = lambda la, lo: hLL(os.path.join(ROOT, 'dem12'), la, lo)
gO = lambda la, lo: hLL(OLD_DEM, la, lo)


def hav(a, b):
    R = math.pi / 180; x = math.sin((b[1] - a[1]) * R / 2) ** 2 + math.cos(a[1] * R) * math.cos(b[1] * R) * math.sin((b[0] - a[0]) * R / 2) ** 2
    return 12742 * math.asin(math.sqrt(x))


# samples of every line whose profile changed: position, old z, new z (same positions as the browser)
LS = {}
for k in NEW['lines']:
    if NEW['lines'][k] == OLD['lines'][k]: continue
    xy = rail[k]['xy']; km = [0]
    for i in range(1, len(xy)): km.append(km[-1] + hav(xy[i - 1], xy[i]))
    T = NEW['lines'][k]; s = np.arange(T['n']) * T['step']
    zn = np.frombuffer(base64.b64decode(T['z']), np.int16) / 10; zo = np.frombuffer(base64.b64decode(OLD['lines'][k]['z']), np.int16) / 10
    LS[k] = (np.interp(s, km, [p[1] for p in xy]), np.interp(s, km, [p[0] for p in xy]), zo, zn)


def dT(lat, lon, lines=None):
    """track height change at the nearest changed-line sample, and the distance to it in metres"""
    best = (0.0, 1e9)
    for k, (la, lo, zo, zn) in LS.items():
        if lines is not None and k not in lines: continue
        d = np.hypot((lo - lon) * 111320 * math.cos(math.radians(lat)), (la - lat) * 110574); i = int(np.argmin(d))
        if d[i] < best[1]: best = (float(zn[i] - zo[i]), float(d[i]))
    return best


r1 = lambda v: round(v, 2)
# ---- stations3d.json ----
S3p = os.path.join(ROOT, 'stations3d.json'); S3 = json.load(open(S3p, encoding='utf8'))
lines_of = {}
for q in SM: lines_of.setdefault(q[1], set()).add(q[0])
ns = 0
for f in S3['f']:
    if not f.get('a'): continue  # features without 'a' are heights above the real ground (OSM tags): they follow the new DEM by themselves
    R = f['r']; la = sum(p[0] for p in R) / len(R); lo = sum(p[1] for p in R) / len(R)
    t, dist = dT(la, lo, lines_of.get(f.get('s')))
    if dist > 1500: t = 0.0
    if f.get('a'):
        if abs(t) < .05: continue
        f['y0'] = r1(f['y0'] + t); f['y1'] = r1(f['y1'] + t)
        if 'c' in f: f['c'] = r1(f['c'] + t)
        ns += 1
json.dump(S3, open(S3p, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print('stations3d features moved:', ns)

# ---- depots.json: nodes [lat, lon, track z, ground, on-main-line flag] ----
Dp = os.path.join(ROOT, 'depots.json'); D = json.load(open(Dp, encoding='utf8')); nd = 0
for n in D['nodes']:
    t, dist = dT(n[0], n[1]); go, gn = gO(n[0], n[1]), gN(n[0], n[1]); g = gn - go
    if abs(t) < .05 and abs(g) < .05: continue
    w = 1.0 if n[4] else min(1.0, max(0.0, 1 - (dist - 15) / 400))  # follow the track near it, the ground far from it
    z = n[2] + w * t + (1 - w) * g
    z = max(z, gn + min(.15, n[2] - go))  # never sink below the new ground (keeps the old clearance up to 15 cm)
    n[2] = r1(z); n[3] = r1(gn); nd += 1
json.dump(D, open(Dp, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print('depot nodes moved:', nd)
