"""Offline track profiles for the 3D view (writes track.json).

Same DEM as the browser terrain mesh (dem12/, see tools/gsi_dem.py) and the same sampling
convention: value at integer mercator pixel = pixel value, bilinear in between.
Design line: smooth line through the low ground, grade-limited (16 per mille, mini 35),
tunnels where hills stand above it, level stations. Output z in decimetres (int16) and type
per 25 m sample: 0 ground, 1 viaduct, 2 tunnel, 3 bridge.

Usage: python3 tools/track_profile.py [LINE[:KM] ...]
  With line keys (e.g. tokaido tohoku) only those lines are recomputed; the others are kept
  from the existing track.json. LINE:KM recomputes only the first KM km of the line and keeps
  the existing profile after it, blended over 1 km (used to roll the GSI ground out area by
  area). Line geometry is read from the RAIL constant in index.html.
"""
import json, math, os, re, base64, sys
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
html = open(os.path.join(ROOT, 'index.html'), encoding='utf8').read()
rail = json.loads(re.search(r'^\s*const RAIL=(\{.*\});\s*$', html, re.M).group(1))
ARGS = [a.split(':') for a in sys.argv[1:]]
ONLY = {a[0] for a in ARGS}; UNTIL = {a[0]: float(a[1]) for a in ARGS if len(a) > 1}
N = 4096 * 256
T = {}
def tile(x, y):
    k = (x, y)
    if k not in T:
        f = os.path.join(ROOT, 'dem12', f'{x}_{y}.png')
        if os.path.exists(f):
            im = np.asarray(Image.open(f).convert('RGB')).astype(np.float64)
            T[k] = im[..., 0] * 256 + im[..., 1] - 200 + im[..., 2] / 256
        else:
            T[k] = None
    return T[k]
def H(lon, lat):
    r = math.radians(lat); px = (lon + 180) / 360 * N; py = (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * N
    x0 = math.floor(px); y0 = math.floor(py); fx = px - x0; fy = py - y0; v = 0
    for dx, dy, w in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
        X = x0 + dx; Y = y0 + dy; t = tile(X >> 8, Y >> 8); v += w * (t[Y & 255, X & 255] if t is not None else 0)
    return v
def hav(a, b):
    R = math.pi / 180; x = math.sin((b[1] - a[1]) * R / 2) ** 2 + math.cos(a[1] * R) * math.cos(b[1] * R) * math.sin((b[0] - a[0]) * R / 2) ** 2
    return 12742 * math.asin(math.sqrt(x))
def avg(a, w):
    c = np.concatenate([[0], np.cumsum(a)]); n = len(a); i = np.arange(n); lo = np.maximum(0, i - w); hi = np.minimum(n, i + w + 1)
    return (c[hi] - c[lo]) / (hi - lo)
def movmin(a, w):
    pad = np.pad(a, w, mode='edge'); return np.min(np.lib.stride_tricks.sliding_window_view(pad, 2 * w + 1), axis=1)
def envelope(z, req, sl):
    z = np.maximum(z, req)
    for i in range(1, len(z)):
        if z[i] < z[i - 1] - sl: z[i] = z[i - 1] - sl
    for i in range(len(z) - 2, -1, -1):
        if z[i] < z[i + 1] - sl: z[i] = z[i + 1] - sl
    return z
def runs(a):
    out = []; i = 0; n = len(a)
    while i < n:
        j = i
        while j < n and a[j] == a[i]: j += 1
        out.append((i, j, a[i])); i = j
    return out

STEP = 0.025
HALF = {'tokaido': 210, 'sanyo': 210, 'kyushu': 105, 'nishi': 80, 'tohoku': 210, 'hokkaido': 170, 'joetsu': 160, 'hokuriku': 160, 'yamagata': 80, 'akita': 80}
SPECIAL = [('hokkaido', '奧津輕今別', '木古內'), ('sanyo', '新下關', '小倉')]
prev = json.load(open(os.path.join(ROOT, 'track.json'))) if ONLY else None
out = {}; stations = []
for k, ln in rail.items():
    if ONLY and k not in ONLY:
        out[k] = prev['lines'][k]; stations += [s_ for s_ in prev['stations'] if s_[0] == k]; continue
    mini = bool(ln.get('mini'))
    xy = ln['xy']; km = [0]
    for i in range(1, len(xy)): km.append(km[-1] + hav(xy[i - 1], xy[i]))
    L = km[-1]; n = int(L / STEP) + 1; s = np.arange(n) * STEP
    lon = np.interp(s, km, [p[0] for p in xy]); lat = np.interp(s, km, [p[1] for p in xy])
    # lateral unit normal (east, north) in metres
    de = np.gradient(lon) * 111320 * np.cos(np.radians(lat)); dn = np.gradient(lat) * 110574; L2 = np.hypot(de, dn) + 1e-9
    ne, nn = -dn / L2, de / L2
    def at(off):
        return np.array([H(lo + off * e / (111320 * math.cos(math.radians(la))), la + off * nn_ / 110574) for lo, la, e, nn_ in zip(lon, lat, ne, nn)])
    G = np.maximum.reduce([at(0), at(6), at(-6)])
    G0 = np.maximum(G, 0)
    SL = (0.035 if mini else 0.016) * 25
    tgt = avg(movmin(G0, 2 if mini else 10), 6 if mini else 40) + (1 if mini else 7)
    t = np.zeros(n, np.uint8)
    above = G - tgt
    for a, b, v in runs(above > 1.4):
        if v and not mini and (b - a) >= 5 and above[a:b].max() > 3: t[a:b] = 2
    t[(t == 2) & (G - tgt < 3)] = 0
    for a, b, v in runs(t):
        if v == 2 and b - a < 5: t[a:b] = 0
    special = np.zeros(n, bool)
    skm = {x[0]: km[x[2]] for x in ln['st']}
    for kk, a, b in SPECIAL:
        if kk == k:
            lo, hi = sorted((skm[a], skm[b])); special |= (s > lo + 1.0) & (s < hi - 1.0)
    t[special] = 2
    sts = []
    for st in ln['st']:
        idx = int(round(km[st[2]] / STEP)); hs = math.ceil(HALF.get(k, 160) / 25)
        sts.append((st[0], idx, hs)); t[max(0, idx - hs - 4):min(n, idx + hs + 5)] = 0
    req = np.where(t == 2, -1e9, np.maximum(tgt, G + 1.4))
    z = tgt.copy(); z[special] = np.minimum(G[special], 0) - 60
    z = envelope(z, req, SL); z = avg(z, 3 if mini else 10); z[special] = np.minimum(z[special], np.minimum(G[special], 0) - 60)
    z = envelope(z, req, SL); z = avg(z, 2 if mini else 5); z = envelope(z, req, SL); z = avg(z, 2 if mini else 6)
    for name, idx, hs in sts:
        a = max(0, idx - hs - 2); b = min(n, idx + hs + 3); m = z[a:b].max(); z[a:b] = m; req[a:b] = m
    z = envelope(z, req, SL)
    t[(t == 2) & (G - z < 3) & ~special] = 0
    nt = t != 2
    t[nt] = np.where(z[nt] - G[nt] > 3.5, np.where(G[nt] < 1, 3, 1), 0)  # mini lines too (the original '~mini &' was always true)
    grade = np.abs(np.diff(z)).max() / 25 * 1000
    if k in UNTIL:  # splice: new profile up to UNTIL km, existing one after, 1 km linear blend
        P = prev['lines'][k]; zo = np.frombuffer(base64.b64decode(P['z']), np.int16) / 10; to = np.frombuffer(base64.b64decode(P['t']), np.uint8).copy()
        e = int(round(UNTIL[k] / STEP)); B = 40; m = min(len(zo), n)
        gap = abs(zo[e] - z[e]); w = np.clip((np.arange(m) - e) / B, 0, 1); zs = zo.copy(); zs[:m] = (1 - w) * z[:m] + w * zo[:m]
        ts = to.copy(); ts[:e] = t[:e]
        # the blend can lift or drop the line a little: re-derive the type there the same way as above
        for i in range(e, min(e + B, m)):
            if ts[i] != 2: ts[i] = (3 if G[i] < 1 else 1) if zs[i] - G[i] > 3.5 else 0
        z, t, n = zs, ts, len(zo); grade = np.abs(np.diff(z[:e + B + 1])).max() / 25 * 1000
        print(k, f'spliced at {UNTIL[k]} km, old and new differ there by {gap:.1f} m', flush=True)
        sts = [(x[1], x[2], x[3]) for x in prev['stations'] if x[0] == k]
    out[k] = {'n': n, 'step': STEP, 'z': base64.b64encode(np.round(z * 10).astype(np.int16).tobytes()).decode(), 't': base64.b64encode(t.astype(np.uint8).tobytes()).decode()}
    for name, idx, hs in sts: stations.append([k, name, idx, hs])
    c = np.bincount(t, minlength=4) / n
    print(k, f'{L:.1f}km max grade {grade:.1f}‰  高架{c[1]*100:.0f}% 隧道{c[2]*100:.0f}% 地面{c[0]*100:.0f}% 橋{c[3]*100:.0f}%', flush=True)
OUT = os.environ.get('TRACK_OUT', os.path.join(ROOT, 'track.json'))
json.dump({'lines': out, 'stations': stations, 'unit': 'dm'}, open(OUT, 'w'))
print('bytes', os.path.getsize(OUT))
