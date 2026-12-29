"""python3 light.py PLAN.pkl BLD.pkl CACHE OUT : what the light does to the ground (how much sky a spot sees, how the street lamps and shop fronts light it), the aerial photo turned along the line,
and where the photo shows trees."""
from place import *; import sys, math, pickle, json, os, numpy as np; from PIL import Image, ImageDraw; from scipy import ndimage as nd; from concurrent.futures import ThreadPoolExecutor; import urllib.request
from shapely.geometry import Point, Polygon; from shapely.ops import unary_union; from vec import polys
Q = pickle.load(open(sys.argv[1], 'rb')); P = Q['P']; info, off = pickle.load(open(sys.argv[2], 'rb')); C, OUT = sys.argv[3:5]; B = P['box'].bounds; D, N, st = P['D'], P['N'], P['st']; GU, GW, HG = Q['hs']
R = .75; W, H = int((B[2] - B[0]) / R), int((B[3] - B[1]) / R); q = lambda c: [((u - B[0]) / R, (w - B[1]) / R) for u, w in c]
def ras(gs, val=None, mode='F'):
    im = Image.new(mode, (W, H), 0); d = ImageDraw.Draw(im)
    for g in gs:
        g, v = g if isinstance(g, tuple) else (g, 1)
        for p in sorted(polys(g), key=lambda p: -Polygon(p.exterior).area): d.polygon(q(p.exterior.coords), fill=v); [d.polygon(q(h.coords), fill=0) for h in p.interiors]
    return np.asarray(im).copy()
rail = lambda u: np.interp(u, [s[0] for s in P['shin']], [s[2] for s in P['shin']]); uu, ww = np.meshgrid(B[0] + (np.arange(W) + .5) * R, B[1] + (np.arange(H) + .5) * R); base = nd.map_coordinates(HG, [(uu - GU[0]) / 16, (ww - GW[0]) / 16], order=1, mode='nearest')
g = np.where(ras([P['yard']]) > 0, np.maximum(rail(uu) - 2.3, base), base) # the ground itself
o = np.maximum(g, base + ras([(p, 8.) for p in polys(P['bld'])])); o = np.maximum(o, np.where(ras(sorted([(h, a) for h, a, *_ in info], key=lambda t: t[1])) > 0, base + ras(sorted([(h, a) for h, a, *_ in info], key=lambda t: t[1])) , 0))
cor = ras([P['cor']]) > 0; o = np.where(cor, rail(uu) + np.where(np.abs(uu) < 210, 7.5, 1.8), o); plat = ras([(p, 1) for p in P['plat']]) > 0; o = np.where(plat, g + 5.4, o)
vis = np.zeros((H, W)); nd_ = 20
for k in range(nd_): # the horizon in 20 directions, up to 150 m away
    a = 2 * math.pi * (k + .5) / nd_; hz = np.zeros((H, W)); s = 1.
    while s * R < 150: dx, dy = int(round(math.cos(a) * s)), int(round(math.sin(a) * s)); sh = np.roll(o, (-dy, -dx), (0, 1)); hz = np.maximum(hz, (sh - g - .1) / (math.hypot(dx, dy) * R)); s = s * 1.22 + .7
    vis += 1 / (1 + hz * hz)
vis = nd.gaussian_filter(vis / nd_, .7); vis = np.where(plat, .62, vis); bl = o - g > 2; vis = np.where(bl & ~plat, nd.maximum_filter(np.where(bl, 0, vis), 5), vis)
lamp = np.zeros((H, W)); rad = int(34 / R); yy, xx = np.mgrid[-rad:rad + 1, -rad:rad + 1] * R; rnd = np.random.RandomState(5)
for u, y, w, an, h, arm in Q['lamps']:
    i, j = int((u + math.cos(an) * arm - B[0]) / R), int((w + math.sin(an) * arm - B[1]) / R); e = (h ** 3 / (h * h + (xx * .82) ** 2 + (yy * .82) ** 2) ** 1.5) * (1. if h > 7 else .5); e = np.maximum(0, e - .012); y0, y1, x0, x1 = max(0, j - rad), min(H, j + rad + 1), max(0, i - rad), min(W, i + rad + 1)
    if y1 > y0 and x1 > x0: lamp[y0:y1, x0:x1] += e[y0 - j + rad:y1 - j + rad, x0 - i + rad:x1 - i + rad]
lamp = np.where((ras([P['yard']]) > 0) & ~plat, .12 + 0 * lamp, lamp); lamp = np.where(plat, .9, lamp)
shop = np.zeros((H, W)); cwd = nd.distance_transform_edt(ras([P['cw']]) == 0) * R # light from shop fronts: only on buildings by a street
for p in polys(P['bld']):
    if rnd.rand() > .5 or p.area < 40: continue
    f = rnd.uniform(.35, 1.); u0, w0, u1, w1 = p.bounds; i0, i1, j0, j1 = [int(v) for v in ((u0 - 10 - B[0]) / R, (u1 + 10 - B[0]) / R, (w0 - 10 - B[1]) / R, (w1 + 10 - B[1]) / R)]; i0, j0 = max(0, i0), max(0, j0); i1, j1 = min(W, i1), min(H, j1)
    if i1 - i0 < 3 or j1 - j0 < 3: continue
    im = Image.new('L', (i1 - i0, j1 - j0), 0); ImageDraw.Draw(im).polygon([(x - i0, y - j0) for x, y in q(p.exterior.coords)], fill=1); d = nd.distance_transform_edt(np.asarray(im) == 0) * R; s = shop[j0:j1, i0:i1]; np.maximum(s, f * np.exp(-d / 2.8) * np.clip(1.4 - cwd[j0:j1, i0:i1] / 7, 0, 1), out=s)
im = np.stack([vis ** .5, np.clip(lamp / 1.6, 0, 1) ** .5, np.clip(shop, 0, 1) ** .5], 2); Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)).save(OUT + f'/{PK}_l.webp', quality=80, method=6); Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).save('/tmp/v.png'); print('light', W, H, os.path.getsize(OUT + f'/{PK}_l.webp') >> 10, 'KB')
# ---- the aerial photo (国土地理院 seamlessphoto, zoom 18)
z = 18; n = 2 ** z; kx = 111320 * math.cos(math.radians(st['lat']))
def T(u, w): x, zz = D[0] * u + N[0] * w, D[1] * u + N[1] * w; la, lo = st['lat'] - zz / 110574, st['lon'] + x / kx; t = np.radians(la); return (lo + 180) / 360 * n * 256, (1 - np.log(np.tan(t) + 1 / np.cos(t)) / math.pi) / 2 * n * 256
AW = 2048; s = (B[2] - B[0]) / AW; AH = int(round((B[3] - B[1]) / s)); U, V = np.meshgrid(B[0] + (np.arange(AW) + .5) * s, B[1] + (np.arange(AH) + .5) * s); X, Y = T(U, V); tx0, tx1, ty0, ty1 = int(X.min() // 256), int(X.max() // 256), int(Y.min() // 256), int(Y.max() // 256)
def get(k):
    f = f'{C}/{z}_{k[0]}_{k[1]}.jpg'
    if not os.path.exists(f): open(f, 'wb').write(urllib.request.urlopen(f'https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{z}/{k[0]}/{k[1]}.jpg', timeout=30).read())
    return k, np.asarray(Image.open(f).convert('RGB'))
mo = np.zeros(((ty1 - ty0 + 1) * 256, (tx1 - tx0 + 1) * 256, 3), np.uint8)
with ThreadPoolExecutor(8) as ex:
    for (a, b), im in ex.map(get, [(a, b) for a in range(tx0, tx1 + 1) for b in range(ty0, ty1 + 1)]): mo[(b - ty0) * 256:(b - ty0 + 1) * 256, (a - tx0) * 256:(a - tx0 + 1) * 256] = im
air = np.stack([nd.map_coordinates(mo[..., c].astype(np.float32), [Y - ty0 * 256 - .5, X - tx0 * 256 - .5], order=1) for c in range(3)], 2); Image.fromarray(air.astype(np.uint8)).save(OUT + f'/{PK}_a.webp', quality=62, method=6); Image.fromarray(air.astype(np.uint8)).save(TMP + '/air.png'); print('photo', AW, AH, os.path.getsize(OUT + f'/{PK}_a.webp') >> 10, 'KB')
# ---- trees: green crowns outside buildings and yard
a = air / 255.; r, gg, b = a[..., 0], a[..., 1], a[..., 2]; E = (2 * gg - r - b) / (r + gg + b + .05); L = a.mean(2); m = nd.gaussian_filter(np.where((L < .5) & (L > .06), np.clip((E - E_.get('green', .012)) * 25, 0, 1), 0), 2.2); lawn = nd.uniform_filter((m > .93).astype(np.float32), 31) > .72
m = m + np.random.RandomState(3).rand(*m.shape) * 1e-4; pk = (m == nd.maximum_filter(m, 11)) & (m > .3) & ~lawn; J, I = np.nonzero(pk); no = unary_union([P['yard'], P['cor']]).buffer(1.5); bd = P['bld'].buffer(.8); cw = P['cw'].buffer(-1.); trees = []
from shapely.prepared import prep; no, bd, cwp = prep(no), prep(bd), prep(cw)
for i, j in zip(I, J):
    u, w = B[0] + (i + .5) * s, B[1] + (j + .5) * s; p = Point(u, w)
    if no.contains(p) or bd.contains(p): continue
    if cwp.contains(p): # a crown over the roadway: its trunk stands at the kerb
        e = P['cw'].boundary; f = e.interpolate(e.project(p)); d = f.distance(p)
        if d > 4: continue
        u, w = f.x + (f.x - u) / max(d, .1) * .9, f.y + (f.y - w) / max(d, .1) * .9
    sz = float((m[max(0, j - 6):j + 7, max(0, i - 6):i + 7] > .22).mean()); trees.append([round(u, 1), round(w, 1), round(.42 + .5 * sz, 2)])
print(len(trees), 'trees'); js = json.load(open(OUT + f'/{PK}.json')); js['trees'] = trees; json.dump(js, open(OUT + f'/{PK}.json', 'w'), separators=(',', ':')); v = Image.fromarray(air.astype(np.uint8)); d = ImageDraw.Draw(v)
for u, w, k in trees: x, y = (u - B[0]) / s, (w - B[1]) / s; d.ellipse((x - 5, y - 5, x + 5, y + 5), outline='#f0f')
for u, y, w, *_ in Q['lamps']: x, y = (u - B[0]) / s, (w - B[1]) / s; d.point((x, y), fill='#ff0'); d.rectangle((x - 1, y - 1, x + 1, y + 1), fill='#ff0')
v.save('/tmp/v2.png')
