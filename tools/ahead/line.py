"""The line through Gamagori (km 288.3 - 292.1 of the Tokaido) put where it really lies: both tracks from GSI's 1:2500 vector map, rail heights from the GSI
laser survey (DEM5A, on the embankments; straight grades over the viaducts). Writes RAIL in index.html and z, t in track.json.  python3 line.py CACHE
t: 0 earthwork, 1 viaduct, 3 bridge over a street or river (GSI says which)."""
import sys, os, json, math, base64, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, ROOT + '/tools/ground')
from vec import Area
from shapely.geometry import LineString, box, Point
from shapely.ops import linemerge
R2 = math.pi / 180; LAT, LON = 34.8290, 137.2370
hav = lambda a, b: 12742 * math.asin(math.sqrt(math.sin((b[1] - a[1]) * R2 / 2) ** 2 + math.cos(a[1] * R2) * math.cos(b[1] * R2) * math.sin((b[0] - a[0]) * R2 / 2) ** 2))
KXd = lambda la: 111320 * math.cos(la * R2)
def cr(p0, p1, p2, p3, t):
    tj = lambda ti, a, b: ti + max(1e-6, math.hypot((b[0] - a[0]) * KXd(a[1]), (b[1] - a[1]) * 110574)) ** .5
    t0 = 0; t1 = tj(t0, p0, p1); t2 = tj(t1, p1, p2); t3 = tj(t2, p2, p3); tt = t1 + (t2 - t1) * t
    L = lambda a, b, ta, tb: [a[i] + (b[i] - a[i]) * ((tt - ta) / (tb - ta)) for i in (0, 1)]
    A1, A2, A3 = L(p0, p1, t0, t1), L(p1, p2, t1, t2), L(p2, p3, t2, t3); return L(L(A1, A2, t0, t2), L(A2, A3, t1, t3), t1, t2)
def dense(xy):
    n = len(xy); o = []
    for i in range(n - 1):
        p1, p2 = xy[i], xy[i + 1]; p0 = xy[i - 1] if i else [2 * p1[0] - p2[0], 2 * p1[1] - p2[1]]; p3 = xy[i + 2] if i + 2 < n else [2 * p2[0] - p1[0], 2 * p2[1] - p1[1]]
        m = max(1, math.ceil(math.hypot((p2[0] - p1[0]) * KXd(p1[1]), (p2[1] - p1[1]) * 110574) / 40)); o += [p1 if j == 0 else cr(p0, p1, p2, p3, j / m) for j in range(m)]
    return o + [xy[-1]]
def km(xy): k = [0]; [k.append(k[-1] + hav(a, b)) for a, b in zip(xy, xy[1:])]; return k
def real(cache):
    A = Area(LAT, LON, cache); A.load(box(-1560, -920, 1700, 1210)); g = [q for c in (2801, 2803) for p, q in A.of(c, layer='railway')]; kx = A.kx
    near = [q for q in g if q.length and abs(q.centroid.y - q.centroid.x * .62) < 420]; M = [q for q in getattr(linemerge(near), 'geoms', []) if q.length > 3000]; assert len(M) == 2, [q.length for q in M]
    return A, M, [(q, c) for c in (2801, 2803) for p, q in A.of(c, layer='railway')]
if __name__ == '__main__':
    A, M, kinds = real(sys.argv[1]); a, b = M; a = a if a.coords[0][0] > a.coords[-1][0] else LineString(a.coords[::-1]); S = np.arange(0, a.length, 5.); P = []
    for s in S: # the middle between the two tracks
        p = a.interpolate(s); q = b.interpolate(b.project(p)); P.append(((p.x + q.x) / 2, (p.y + q.y) / 2))
    P = np.array(P); w = np.hanning(41); w /= w.sum(); Q = np.array([np.convolve(np.pad(P[:, i], 20, 'reflect', reflect_type='odd'), w, 'valid') for i in (0, 1)]).T # curves this wide have no corners: +-50 m
    f = ROOT + '/index.html'; s = open(f, encoding='utf8').read(); i = s.index('const RAIL={') + 11; J, n = json.JSONDecoder().raw_decode(s[i:]); T = J['tokaido']; xy = T['xy']
    old = dense(xy); L0 = km(old)[-1]; ll = lambda q: [round(LON + q[0] / A.kx, 7), round(LAT - q[1] / 110574., 7)]
    ia = next(i for i, p in enumerate(xy) if p == [137.25212, 34.8196]); ib = next(i for i, p in enumerate(xy) if p == [137.22993, 34.83305]); print('raw', xy[ia - 1:ib + 3])
    for p in xy[ia - 1:ib + 3]: x, y = (p[0] - LON) * A.kx, -(p[1] - LAT) * 110574; print(p, 'off the real line by %.1f m' % LineString(Q).distance(Point(x, y)))
    if '--write' in sys.argv:
        new = [ll(Q[k]) for k in range(20, len(Q) - 16, 24)]; X = xy[:ia] + new + xy[ib + 1:]; d = len(X) - len(xy); L1 = km(dense(X))[-1]; print('points', len(new), 'length change %.2f m' % ((L1 - L0) * 1000))
        T['xy'] = X; T['st'] = [[q[0], q[1], q[2] + d if q[2] > ia else q[2]] for q in T['st']]; s = s[:i] + json.dumps(J, ensure_ascii=False, separators=(',', ':')) + s[i + n:]; open(f, 'w', encoding='utf8').write(s)
# heights of the line: top of the embankment as surveyed (DEM5A), read by hand where bridges break it; straight over the viaduct
PROF = [(288.1, 22.8), (288.2, 22.9), (288.3, 23.2), (288.4, 23.7), (288.5, 23.7), (288.6, 23.1), (288.7, 22.3), (288.8, 21.1), (288.9, 19.8), (289.0, 18.5), (289.1, 17.3), (289.2, 16.4), (289.3, 16.2), (289.4, 16.7), (289.5, 17.2), (289.6, 17.9), (289.7, 18.9), (289.8, 20.1), (289.9, 21.5),
  (290.0, 22.9), (290.1, 24.0), (290.3, 25.0), (290.6, 26.4), (290.9, 27.7), (291.05, 28.2), (291.2, 28.0), (291.35, 27.5), (291.5, 27.0), (291.7, 26.75), (291.95, 26.7), (292.1, 27.3), (292.3, 30.4), (292.5, 33.7), (292.8, 38.2), (293.0, 41.8), (293.2, 45.8), (293.35, 49.0)]
VIA = [(290.125, 290.99), (291.3, 291.46)]; REG = (288.975, 291.625)
def heights():
    from scipy.interpolate import PchipInterpolator
    f = ROOT + '/track.json'; J = json.load(open(f)); t = J['lines']['tokaido']; z = np.frombuffer(base64.b64decode(t['z']), '<i2').copy(); k = np.frombuffer(base64.b64decode(t['t']), 'u1').copy(); s = np.arange(t['n']) * t['step']
    i = (s > PROF[0][0]) & (s < PROF[-1][0]); print('joins', z[i][0] / 10, z[i][-1] / 10); z[i] = np.round(PchipInterpolator(*zip(*PROF))(s[i]) * 10); w = np.array([1, 2, 3, 4, 3, 2, 1.]) / 16; y = np.convolve(np.pad(z / 10., 3, 'edge'), w, 'valid'); z[i] = np.round(y[i] * 10)
    r = (s >= REG[0]) & (s <= REG[1]); k[r] = 0
    for a, b in VIA: k[(s >= a) & (s <= b)] = 1
    t['z'] = base64.b64encode(z.tobytes()).decode(); t['t'] = base64.b64encode(k.tobytes()).decode(); json.dump(J, open(f, 'w'), ensure_ascii=False, separators=(',', ':')); print('steepest', np.abs(np.diff(z[i])).max() / 10 / 25)
if __name__ == '__main__' and '--heights' in sys.argv: heights()
