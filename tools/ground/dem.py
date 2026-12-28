"""Bare ground for dem12/ round a station whose old heights still had the buildings in them (as tools/gsi_dem.py did for Tokyo), lifted near the
line so that streets lie where the page's viaduct expects them. python3 dem.py LINE.json CACHE : LINE.json = [[i, lat, lon, rail height, kind] ...] every 25 m
Source: GSI DEM5A (国土地理院). The lift is ours: the page's own rail heights are higher above the street than in reality by about 5 m at 名古屋."""
import sys, os, json, math, urllib.request, urllib.error, numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); LINE = json.load(open(sys.argv[1])); C = sys.argv[2]; os.makedirs(C, exist_ok=True)
FLOOR = float(os.environ.get('FLOOR', 7.05)); R0, R1, R2_ = 700, 1500, 2100
def px(la, lo, z=12): n = 2 ** z * 256; t = math.radians(la); return (lo + 180) / 360 * n, (1 - math.log(math.tan(t) + 1 / math.cos(t)) / math.pi) / 2 * n
def dem5(x, y):
    f = f'{C}/d5_{x}_{y}.png'
    if not os.path.exists(f):
        try: open(f, 'wb').write(urllib.request.urlopen(f'https://cyberjapandata.gsi.go.jp/xyz/dem5a_png/15/{x}/{y}.png', timeout=30).read())
        except urllib.error.HTTPError: return np.full((256, 256), np.nan)
    a = np.asarray(Image.open(f).convert('RGB')).astype(int); v = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]; h = np.where(v < 2 ** 23, v, v - 2 ** 24) * .01; return np.where(v == 2 ** 23, np.nan, h)
mid = min(LINE, key=lambda q: abs(q[0])); cx, cy = px(mid[1], mid[2]); mpp = 156543.034 * math.cos(math.radians(mid[1])) / 4096; rad = int(R2_ / mpp) + 2
X0, X1, Y0, Y1 = int(cx) - rad, int(cx) + rad, int(cy) - rad, int(cy) + rad; P = np.array([[*px(q[1], q[2]), q[3]] for q in LINE]); D = {}
def cell(X, Y): # middle of the 8 x 8 fine cells round the corner X, Y
    s = []; x0, y0 = X * 8 - 4, Y * 8 - 4
    for tx in {x0 >> 8, x0 + 7 >> 8}:
        for ty in {y0 >> 8, y0 + 7 >> 8}:
            if (tx, ty) not in D: D[tx, ty] = dem5(tx, ty)
            a = D[tx, ty]; s.append(a[max(0, y0 - ty * 256):max(0, y0 + 8 - ty * 256), max(0, x0 - tx * 256):max(0, x0 + 8 - tx * 256)].ravel())
    s = np.concatenate(s); s = s[~np.isnan(s)]; return np.median(s) if len(s) else np.nan
H = np.array([[cell(X, Y) for X in range(X0, X1 + 1)] for Y in range(Y0, Y1 + 1)]); water = np.isnan(H); med = np.nanmedian(H); H = np.where(water, 0, H)
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (v - a) / (b - a)))); T = {}; nch = 0
for j, Y in enumerate(range(Y0, Y1 + 1)):
    for i, X in enumerate(range(X0, X1 + 1)):
        d = math.hypot(X - cx, Y - cy) * mpp
        if d > R2_ or water[j, i]: continue
        k = int(np.argmin((P[:, 0] - X) ** 2 + (P[:, 1] - Y) ** 2)); dl = math.hypot(P[k, 0] - X, P[k, 1] - Y) * mpp
        lift = max(0, min(FLOOR, P[k, 2] - 7.2) - med) * (1 - ss(R0, R1, max(d, dl * 1.6))); f = .8 * (1 - ss(300, 700, d)); h = H[j, i] * (1 - f) + med * f + lift; w = 1 - ss(R1, R2_, d); t = (X >> 8, Y >> 8)
        if t not in T: T[t] = np.asarray(Image.open(f'{ROOT}/dem12/{t[0]}_{t[1]}.png').convert('RGB')).astype(float).copy()
        a = T[t][Y & 255, X & 255]; old = a[0] * 256 + a[1] - 200 + a[2] / 256; h = h * w + old * (1 - w); v = round((h + 200) * 64) / 64; T[t][Y & 255, X & 255] = [v // 256, int(v) % 256, (v % 1) * 256]; nch += 1
for t, a in T.items(): Image.fromarray(a.astype(np.uint8)).save(f'{ROOT}/dem12/{t[0]}_{t[1]}.png', optimize=True)
print('changed', nch, 'points in', list(T), 'median street', med, 'water', int(water.sum()))
