"""The stretch through Gamagori as one sees it from the cab: overhead line, walls, embankments, plants, street poles.  python3 build.py CACHE DEM5A PHOTOS(z18)
Reads the line (index.html, track.json), GSI's 1:2500 map, the laser survey (DEM5A) and the aerial photo; writes ahead/line.bin (gzip) and the small tables in ahead/line.json.
Real: where every portal, wall, bridge, slope and street lies, heights, where it is green. Estimated: shapes of the steelwork, wires, fence, where the street poles stand."""
import sys, os, json, math, base64, gzip, numpy as np, urllib.request
import line as Ln
from PIL import Image
from scipy.ndimage import gaussian_filter, gaussian_filter1d, distance_transform_edt, maximum_filter
from shapely.geometry import LineString, Point, Polygon, box
from shapely.strtree import STRtree
CACHE, DEM, PHO = sys.argv[1:4]; ROOT = Ln.ROOT; OUT = ROOT + '/ahead'; rnd = np.random.default_rng(7); KA, KB = 289.0, 291.6
# ---------- the line, sampled just as the page draws it: every 25 m, straight in between ----------
s_ = open(ROOT + '/index.html', encoding='utf8').read(); i = s_.index('const RAIL={') + 11; J, _ = json.JSONDecoder().raw_decode(s_[i:]); xy = Ln.dense(J['tokaido']['xy']); K = Ln.km(xy); xy = np.array(xy)
tk = json.load(open(ROOT + '/track.json'))['lines']['tokaido']; S25 = np.arange(tk['n']) * tk['step']; LO = np.interp(S25, K, xy[:, 0]); LA = np.interp(S25, K, xy[:, 1]); Z25 = np.frombuffer(base64.b64decode(tk['z']), '<i2') / 10
KX = 111320 * math.cos(Ln.LAT * Ln.R2); X25 = (LO - Ln.LON) * KX; Y25 = -(LA - Ln.LAT) * 110574; d_ = np.stack([np.gradient(X25), np.gradient(Y25)]); d_ /= np.hypot(*d_); NX25, NZ25 = -d_[1], d_[0]
f_ = lambda a: (lambda s: np.interp(s, S25, a)); px, pz, ph, nx, nz = map(f_, (X25, Y25, Z25, NX25, NZ25))
def at(s, w, y=0.): return np.stack([px(s) + nx(s) * w, ph(s) + y, pz(s) + nz(s) * w], -1)
# ---------- survey ----------
_D = {}
def dem(x, z):
    la, lo = Ln.LAT - z / 110574, Ln.LON + x / KX; n = 2 ** 15; X = (lo + 180) / 360 * n * 256 - .5; r = math.radians(la); Y = (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * n * 256 - .5; ix, iy = math.floor(X), math.floor(Y); o = w = 0.
    for a in (0, 1):
        for b in (0, 1):
            k = ((ix + a) // 256, (iy + b) // 256)
            if k not in _D:
                try: q = np.array(Image.open(f'{DEM}/{k[0]}_{k[1]}.png').convert('RGB')).astype(int); v = q[..., 0] * 65536 + q[..., 1] * 256 + q[..., 2]; _D[k] = np.where(v == 1 << 23, np.nan, np.where(v > 1 << 23, v - (1 << 24), v) * .01)
                except Exception: _D[k] = np.full((256, 256), np.nan)
            h = _D[k][(iy + b) % 256, (ix + a) % 256]; g = (1 - abs(X - ix - a)) * (1 - abs(Y - iy - b))
            if h == h: o += h * g; w += g
    return o / w if w > .01 else math.nan
_P = {}
def photo(x, z):
    la, lo = Ln.LAT - z / 110574, Ln.LON + x / KX; n = 2 ** 18; X = (lo + 180) / 360 * n; r = math.radians(la); Y = (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * n; k = (int(X), int(Y))
    if k not in _P:
        f = f'{PHO}/18_{k[0]}_{k[1]}.jpg'
        if not os.path.exists(f) or not os.path.getsize(f): open(f, 'wb').write(urllib.request.urlopen(f'https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/18/{k[0]}/{k[1]}.jpg', timeout=20).read())
        _P[k] = np.asarray(Image.open(f).convert('RGB')).astype(float)
    return _P[k][int(Y % 1 * 256), int(X % 1 * 256)]
# ---------- what stands along the line (km), read from the aerial photo ----------
PORT = [289.0065, .0515, .1015, .150, .200, .248, .2935, .3388, .3874, .4236, .4256, .4406, .464, .4656, .4888, .5536, .5956, .6464, .6976, .7376, .7684, .8194, .871, .9224, .969, 290.018, .054, .0638, .0916, .144, .181, .2186, .2608, .3002, .3428, .3818, .418, .4602, .4996, .542, .5808, .6172, .6594, .6996, .7386, .7734, .8118, .848, .8842, .92, .952, .988, 291.024, .058, .0986, .130, .164, .191, .23, .254, .276, .3016, .324, .353, .374, .3974, .413, .436, .4524, .4968, .541, .5424, .5904, .5924]
_b = 0; PT = []
for v in PORT: _b = int(v) if v >= 1 else _b; PT.append(v if v >= 1 else _b + v)
BRG = [(289.10, 289.136), (289.205, 289.22), (289.388, 289.403), (289.507, 289.54), (289.577, 289.59), (289.666, 289.689), (289.774, 289.807), (289.895, 289.92), (289.946, 289.968), (290.022, 290.042), (290.117, 290.986), (291.062, 291.089), (291.191, 291.204), (291.292, 291.466), (291.551, 291.56)]
WALL = {1: [(289.805, 290.025, .95), (290.04, 291.0, 1.9), (291.09, 291.29, 1.9), (291.29, 291.6, 1.2)], -1: [(289.98, 290.13, 1.9), (290.2, 291.3, 1.9)]} # + = right of a down train; km, height
inb = lambda s, e=0: any(a - e < s < b + e for a, b in BRG)
wallh = lambda s, sd: next((h for a, b, h in WALL[sd] if a <= s <= b), 0)
# ---------- meshes ----------
class Mesh:
    def __init__(m): m.p, m.n, m.uv, m.mt, m.ao, m.i = [], [], [], [], [], []
    def quad(m, P, uv, mt, ao=(1, 1, 1, 1), n=None): # P: 4 corners, in order round the edge; n: which way it looks
        P = np.asarray(P, float); q = np.cross(P[1] - P[0], P[2] - P[0]) + np.cross(P[2] - P[0], P[3] - P[0]); q /= max(1e-9, np.linalg.norm(q)); k = len(m.p); o = (0, 1, 2, 0, 2, 3)
        if n is not None and np.dot(q, n) < 0: q = -q; o = (0, 2, 1, 0, 3, 2)
        m.p += list(P); m.n += [q] * 4; m.uv += list(uv); m.mt += [mt] * 4; m.ao += list(ao); m.i += [k + e for e in o]
SHO, COP, GRA, WAL, OLD, SOI, ASP, CUT = range(8); side = Mesh(); fence = Mesh(); FOOT = {}; up = np.array([0, 1., 0])
ST = np.round(np.arange(KA, KB + 1e-6, .005), 4); cuts = sorted(set([*ST, *[q for a, b in BRG for q in (a, b) if KA < q < KB]])); cuts = [c for j, c in enumerate(cuts) if j == 0 or c - cuts[j - 1] > 2e-4]
W_ = np.array([6.05, 7.2, 8.6, 10.2, 12, 14, 16, 18.5, 21]); RAW = {}
for sd in (1, -1):
    H = np.array([[dem(*at(s, sd * w)[[0, 2]]) for w in W_] for s in cuts]); H = np.where(np.isnan(H), np.nanmedian(H, 0), H); H = gaussian_filter1d(H, 1.2, axis=0); R_ = ph(np.array(cuts)); E = []
    for j in range(len(cuts)):
        y = [R_[j] + .06]
        for q in range(1, len(W_)): y.append(min(y[-1] - .02, max(H[j, q], y[-1] - .78 * (W_[q] - W_[q - 1]))))
        ft = next((q for q in range(2, len(W_) - 1) if y[q] - y[q + 1] < .16 * (W_[q + 1] - W_[q]) or R_[j] - y[q] < .4 * (W_[q] - 6)), len(W_) - 1); E.append((y, ft))
    RAW[sd] = E
street = lambda s: float(np.nanmin([dem(*at(s, w)[[0, 2]]) for w in (-20, -15, -11, 11, 15, 20)]))
LIM = [] # for the page's own ground: how high it may reach here (metres above the sea), and how far out our own reaches
for j, s in enumerate(cuts): LIM.append([RAW[1][j][0][RAW[1][j][1]], RAW[-1][j][0][RAW[-1][j][1]], W_[RAW[1][j][1]], W_[RAW[-1][j][1]]])
def u_(s): return (s - KA) * 1000
for j in range(len(cuts) - 1):
    a, b = cuts[j], cuts[j + 1]; m_ = (a + b) / 2; br = inb(m_)
    for sd in (1, -1):
        out = np.array([nx(m_) * sd, 0, nz(m_) * sd]); hw = wallh(m_, sd); q = lambda w0, y0, w1, y1, mt, ao=(1, 1, 1, 1), n=up: side.quad([at(a, sd * w0, y0), at(b, sd * w0, y0), at(b, sd * w1, y1), at(a, sd * w1, y1)], [(u_(a), w0), (u_(b), w0), (u_(b), w1), (u_(a), w1)], mt, ao, n)
        v_ = lambda w, y0, y1, mt, n, ao: side.quad([at(a, sd * w, y0), at(b, sd * w, y0), at(b, sd * w, y1), at(a, sd * w, y1)], [(u_(a), y0), (u_(b), y0), (u_(b), y1), (u_(a), y1)], mt, ao, n)
        if not br: q(4.36, .03, 5.62, .05, SHO, (.75, .75, .95, .95) if not hw else (.8, .8, .6, .6)); v_(5.62, .05, .16, COP, -out, (.7, .7, 1, 1)); q(5.62, .16, 6.05, .16, COP, (1, 1, 1, 1) if not hw else (.7,) * 4)
        else: q(4.36, .03, 5.3, .05, SHO, (.75, .75, .95, .95)); q(5.3, .07, 6.05, .07, COP, (.7, .7, .8, .8))
        if hw: # the wall: planks between posts (the posts come on their own); its foot is dirty and dark
            v_(5.94, .1, hw, WAL, -out, (.45, .45, 1, 1)); v_(6.09, -.3, hw, WAL, out, (.6, .6, 1, 1)); q(5.92, hw, 6.11, hw + .0, COP)
        if br: continue
        (ya, fa), (yb, fb) = RAW[sd][j], RAW[sd][j + 1]; f = max(fa, fb); PA, PB = at(a, 0), at(b, 0)
        g = lambda s, w, y: np.array([px(s) + nx(s) * w * sd, y, pz(s) + nz(s) * w * sd])
        if not hw or hw < 1: v_(6.05, .06, .16, COP, out, (.8, .8, 1, 1))
        for k in range(f): side.quad([g(a, W_[k], ya[k]), g(b, W_[k], yb[k]), g(b, W_[k + 1], yb[k + 1]), g(a, W_[k + 1], ya[k + 1])], [(u_(a), W_[k]), (u_(b), W_[k]), (u_(b), W_[k + 1]), (u_(a), W_[k + 1])], GRA, (1, 1, .95, .95), up)
        w = W_[f]; side.quad([g(a, w, ya[f] + .12), g(b, w, yb[f] + .12), g(b, w + .45, yb[f] + .1), g(a, w + .45, ya[f] + .1)], [(u_(a), 0), (u_(b), 0), (u_(b), .45), (u_(a), .45)], OLD, (.8,) * 4, up); side.quad([g(a, w + .45, ya[f] + .1), g(b, w + .45, yb[f] + .1), g(b, w + .5, yb[f] - 4), g(a, w + .5, ya[f] - 4)], [(u_(a), 0), (u_(b), 0), (u_(b), -4), (u_(a), -4)], OLD, (1, 1, .6, .6), out)
        FOOT[(round(m_, 4), sd)] = (w, (ya[f] + yb[f]) / 2)
        # mesh fence: on the shoulder where there is no wall (estimated), its posts every 2 m are drawn by the shader
        if not hw and not inb(m_, .003): fence.quad([at(a, sd * 6.0, .1), at(b, sd * 6.0, .1), at(b, sd * 6.0, 1.15), at(a, sd * 6.0, 1.15)], [(u_(a), 0), (u_(b), 0), (u_(b), 1.05), (u_(a), 1.05)], 0, n=-out)
        if hw and hw < 1: fence.quad([at(a, sd * 6.02, hw), at(b, sd * 6.02, hw), at(b, sd * 6.02, hw + .9), at(a, sd * 6.02, hw + .9)], [(u_(a), 0), (u_(b), 0), (u_(b), .9), (u_(a), .9)], 0, n=-out)
    if br and not hw:
        for sd in (1, -1):
            if not wallh(m_, sd): fence.quad([at(a, sd * 6.0, .05), at(b, sd * 6.0, .05), at(b, sd * 6.0, 1.15), at(a, sd * 6.0, 1.15)], [(u_(a), 0), (u_(b), 0), (u_(b), 1.1), (u_(a), 1.1)], 1)
# bridges: what closes the embankment at both ends, the street underneath
for a, b in BRG:
    if b <= KA or a >= KB: continue
    for s, dr in ((a, 1), (b, -1)):
        j = int(np.argmin(np.abs(np.array(cuts) - s))); y0 = street(s) - 1.2; al = np.array([nz(s), 0, -nx(s)]) * dr
        for sd in (1, -1):
            y, f = RAW[sd][j]; g = lambda w, y_: np.array([px(s) + nx(s) * w * sd, y_, pz(s) + nz(s) * w * sd]); side.quad([g(0, ph(s) - .4), g(6.05, ph(s) + .1), g(6.05, y0), g(0, y0)], [(0, 0), (6, 0), (6, -6), (0, -6)], OLD, (.7, .9, .5, .4), al)
            for k in range(f): side.quad([g(W_[k], y[k] + .15), g(W_[k + 1], y[k + 1] + .15), g(W_[k + 1], y0), g(W_[k], y0)], [(W_[k], y[k]), (W_[k + 1], y[k + 1]), (W_[k + 1], y0), (W_[k], y0)], OLD, (1, 1, .7, .7), al)
    if b - a < .05:
        y = min(street(a), street(b), street((a + b) / 2)) + .02; w = 22; g = lambda s, w: np.array([px(s) + nx(s) * w, y, pz(s) + nz(s) * w]); riv = a == 289.774
        for w0, w1, ao in ((-w, -7, 1), (-7, 7, .35), (7, w, 1)): side.quad([g(a, w0), g(b, w0), g(b, w1), g(a, w1)], [(0, w0), ((b - a) * 1000, w0), ((b - a) * 1000, w1), (0, w1)], GRA if riv else ASP, (ao,) * 4, up)
# posts of the walls, every 2 m: small instanced boxes
POST = []
for sd in (1, -1):
    for a, b, h in WALL[sd]:
        for s in np.arange(max(a, KA), min(b, KB), .002): p = at(s, sd * 5.93); POST.append([*p, math.atan2(nz(s) * sd, nx(s) * sd), h])
# ---------- one portal with everything that hangs on it. x across (0 = middle of the line), y up from the formation, z along ----------
LITE = False; P0 = Mesh(); CRE, INS, ZIN, CON, GLA = range(5); CW, TOP, BB, BD, CX = .46, 10.9, 8.15, .62, 6.12
def beam(p, q, w, h, mt, ao=(1, 1), u=(0, 0, 1)): # a bar with four sides
    p, q = np.array(p, float), np.array(q, float); d = q - p; L = np.linalg.norm(d); d /= L; u = np.array(u, float); a = np.cross(d, u); a /= max(1e-6, np.linalg.norm(a)); b = np.cross(a, d); C = [(a * i * w + b * j * h) / 2 for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    for k in range(4): c, e = C[k], C[(k + 1) % 4]; P0.quad([p + c, p + e, q + e, q + c], [(0, 0), (w, 0), (w, L), (0, L)], mt, (ao[0], ao[0], ao[1], ao[1]), c + e)
def flat(p, q, w, n, mt, ao=1.): p, q, n = np.array(p, float), np.array(q, float), np.array(n, float); d = q - p; a = np.cross(d, n); a *= w / 2 / np.linalg.norm(a); P0.quad([p + a, p - a, q - a, q + a], [(0, 0)] * 4, mt, (ao,) * 4, n)
def turn(p, q, prof, mt, N=8): # a turned body (insulator sheds) from p to q; prof: (way along 0..1, radius)
    p, q = np.array(p, float), np.array(q, float); d = q - p; d0 = d / np.linalg.norm(d); a = np.cross(d0, [0, 0, 1] if abs(d0[2]) < .9 else [1, 0, 0]); a /= np.linalg.norm(a); b = np.cross(d0, a)
    for (t0, r0), (t1, r1) in zip(prof, prof[1:]):
        for k in range(N): e = [a * math.cos(v) + b * math.sin(v) for v in (2 * math.pi * k / N, 2 * math.pi * (k + 1) / N)]; P0.quad([p + d * t0 + e[0] * r0, p + d * t0 + e[1] * r0, p + d * t1 + e[1] * r1, p + d * t1 + e[0] * r1], [(0, 0)] * 4, mt, (.8,) * 4, e[0] + e[1] + d0 * (r0 - r1) * 8)
def sheds(p, q, n, r=.125, mt=INS): flat(p, q, r * 1.3, (0, 0, 1) if abs(q[2] - p[2]) < .01 else (1, 0, 0), mt) if LITE else turn(p, q, [e for k in range(n) for e in ((k / n, .035), ((k + .35) / n, r), ((k + .6) / n, r * .92), ((k + .75) / n, .035))], mt)
def portal():
    for sd in (1, -1):
        c = sd * CX; h = CW / 2; beam((c, -.5, 0), (c, .3, 0), .95, .95, CON, (.5, .9)); P0.quad([(c - .47, .3, -.47), (c + .47, .3, -.47), (c + .47, .3, .47), (c - .47, .3, .47)], [(0, 0)] * 4, CON, n=up)
        for i in (1, -1):
            for j in (1, -1): beam((c + i * h, .3, j * h), (c + i * h, TOP, j * h), .075, .075, CRE, (.75, 1))
        n = 8 if LITE else 20; yy = np.linspace(.42, TOP - .05, n + 1)
        for k in range(n):
            for i in (1, -1): e = 1 if (k + (i > 0)) % 2 else -1; flat((c + i * h, yy[k], -e * h), (c + i * h, yy[k + 1], e * h), .055, (i, 0, 0), CRE, .92); flat((c - e * h, yy[k], i * h), (c + e * h, yy[k + 1], i * h), .055, (0, 0, i), CRE, .92)
        for y in (.45, 4.1, BB - .05, BB + BD + .05, TOP):
            for i in (1, -1): flat((c - h, y, i * h), (c + h, y, i * h), .09, (0, 0, i), CRE); flat((c + i * h, y, -h), (c + i * h, y, h), .09, (i, 0, 0), CRE)
        # knee braces, feeder brackets with their insulators, the wire that protects
        beam((c - sd * h, BB - 1.25, 0), (c - sd * 1.5, BB, 0), .07, .07, CRE); beam((c, 10.55, 0), (c + sd * 1.15, 10.55, 0), .08, .08, CRE); beam((c + sd * h, 9.7, 0), (c + sd * 1.05, 10.5, 0), .05, .05, CRE); sheds((c + sd * 1.1, 10.5, 0), (c + sd * 1.1, 9.72, 0), 6, .12); beam((c - sd * h, 9.55, 0), (c - sd * .75, 9.55, 0), .06, .06, CRE); sheds((c - sd * .72, 9.52, 0), (c - sd * .72, 9.2, 0), 2, .09); sheds((c, TOP, 0), (c, TOP + .32, 0), 2, .08)
    L = CX - CW / 2
    for y in (BB, BB + BD):
        for j in (1, -1): beam((-L, y, j * .24), (L, y, j * .24), .075, .075, CRE)
    n = 8 if LITE else 20; xx = np.linspace(-L, L, n + 1)
    for k in range(n):
        for j in (1, -1): e = 1 if (k + (j > 0)) % 2 else 0; flat((xx[k], BB + BD * e, j * .24), (xx[k + 1], BB + BD * (1 - e), j * .24), .055, (0, 0, j), CRE, .92)
        for y, e_ in ((BB, 0), (BB + BD, 1)): e = 1 if (k + e_) % 2 else -1; flat((xx[k], y, -.24 * e), (xx[k + 1], y, .24 * e), .05, (0, 1 if e_ else -1, 0), CRE, .8)
    for sd in (1, -1):
        w = sd * 2.3; beam((w, BB, -.24), (w, BB, .24), .09, .09, ZIN); sheds((w, BB - .05, 0), (w, 7.56, 0), 4, .13); beam((w - .1, 7.53, 0), (w + .1, 7.53, 0), .06, .09, ZIN)
        o = w + sd * 1.75; beam((o, BB + BD, 0), (o, 6.15, 0), .075, .075, ZIN); beam((o, 7.2, 0), (o - sd * .9, 6.98, 0), .045, .045, ZIN); sheds((o - sd * .1, 6.62, 0), (o - sd * .75, 6.66, 0), 6, .075); beam((o - sd * .75, 6.66, 0), (w - sd * .05, 6.68, 0), .04, .04, ZIN); beam((o - sd * .7, 6.64, 0), (o - sd * .72, 6.45, 0), .03, .03, ZIN); beam((o - sd * .72, 6.47, 0), (w + sd * .02, 6.34, 0), .034, .034, ZIN); beam((o, 7.9, 0), (w + sd * .2, BB, 0), .05, .05, ZIN)
portal(); P1 = P0; P0 = Mesh(); LITE = True; portal(); P2 = P0; P0 = P1
PORTS = [[*at(s, 0), math.atan2(nz(s), nx(s)), (j % 2) * 2 - 1] for j, s in enumerate(PT)]
# ---------- wires: every piece a straight line with its thickness ----------
WI = []; wire = lambda p, q, r, c=0: WI.append([*p, *q, r, c]); stg = lambda j: .2 if j % 2 else -.2
PX_ = [288.96] + PT + [291.64]
for j in range(len(PX_) - 1):
    a, b = PX_[j], PX_[j + 1]; L = (b - a) * 1000; n = max(1, round(L / 6)); sag = .62 * (L / 50) ** 2; T = np.linspace(0, 1, n + 1); SS = a + (b - a) * T
    for sd in (1, -1):
        W0 = sd * 2.3 + stg(j) + (stg(j + 1) - stg(j)) * T; me = [at(s, sd * 2.3 + (w - sd * 2.3) * .3, 7.5 - 4 * sag * t * (1 - t)) for s, w, t in zip(SS, W0, T)]; au = [at(s, w, 6.64) for s, w in zip(SS, W0)]; co = [at(s, w, 6.3) for s, w in zip(SS, W0)]
        for k in range(n): wire(me[k], me[k + 1], .0095); wire(au[k], au[k + 1], .007); wire(co[k], co[k + 1], .0085)
        for k in range(n):
            t = (k + .5) / n; s = a + (b - a) * t; w = sd * 2.3 + stg(j) + (stg(j + 1) - stg(j)) * t; wire(at(s, sd * 2.3 + (w - sd * 2.3) * .3, 7.5 - 4 * sag * t * (1 - t)), at(s, w, 6.64), .004); wire(at(s, w, 6.64), at(s, w, 6.3), .004)
        sg = 1.0 * (L / 50) ** 2; n2 = 6 if L > 15 else 1; T2 = np.linspace(0, 1, n2 + 1)
        for w, y, r, k_ in ((CX + 1.1, 9.68, .012, 1), (CX - .72, 9.17, .008, .8), (CX, TOP + .34, .0075, .7)):
            q = [at(a + (b - a) * t, sd * w, y - 4 * sg * k_ * t * (1 - t) * .8) for t in T2]; [wire(q[k], q[k + 1], r) for k in range(n2)]
# ---------- streets beside the line: poles and wires (where they stand is estimated: one every 30 m along the streets of the map) ----------
import pickle; F = pickle.load(open(os.environ.get('GM', '/tmp/gmF.pkl'), 'rb')); mid = LineString(np.stack([X25, Y25], 1)[int(KA / .025):int(KB / .025) + 2]); near = mid.buffer(150, cap_style=2)
from shapely import wkt
geo = lambda g: g if hasattr(g, 'geom_type') else wkt.loads(str(g).strip('<>'))
BL = [geo(q[3]) for q in F if q[0] == 'building']; BL = [e for g in BL for e in (g.geoms if g.geom_type == 'MultiPolygon' else [Polygon(g.coords)] if g.geom_type == 'LineString' and g.is_closed and len(g.coords) > 3 else [g] if g.geom_type == 'Polygon' else [])]; BL = [g for g in BL if g.is_valid and g.area > 3 and g.intersects(near)]; BT = STRtree(BL); hit = lambda p, r: any(BL[k].distance(p) < r for k in BT.query(p.buffer(r)))
RO = [geo(q[3]) for q in F if q[0] == 'road' and str(q[1]).startswith('27')]; RO = [g for g in RO if g.geom_type == 'LineString' and g.intersects(near) and g.length > 20]; from shapely.ops import linemerge; RO = linemerge(RO); RO = list(getattr(RO, 'geoms', [RO])); PO = []; taken = []
bridges = [LineString([at(a, 0)[[0, 2]], at(b, 0)[[0, 2]]]).buffer(14) for a, b in BRG if b - a < .05]
for g in RO:
    last = None; off = 2.7
    for d in np.arange(6, g.length, 29.):
        c, e = g.interpolate(d), g.interpolate(min(g.length, d + 1)); dx, dz = e.x - c.x, e.y - c.y; l = math.hypot(dx, dz) or 1; best = None
        for o in (off, -off, off * .8, -off * .8):
            p = Point(c.x - dz / l * o, c.y + dx / l * o)
            if near.contains(p) and mid.distance(p) > 15.5 and not hit(p, .35) and all((p.x - t[0]) ** 2 + (p.y - t[1]) ** 2 > 200 for t in taken): best = (p, o); break
        if best is None: last = None; continue
        p, o = best; y = dem(p.x, p.y); H = 9.4 + rnd.uniform(-.6, 1.4); yaw = math.atan2(dx, dz); q = [p.x, y, p.y, yaw, H, int(rnd.random() < .28)]; taken.append((p.x, p.y)); PO.append(q)
        if last is not None and math.hypot(last[0] - q[0], last[2] - q[2]) < 46 and not LineString([(last[0], last[2]), (q[0], q[2])]).crosses(mid):
            D = math.hypot(last[0] - q[0], last[2] - q[2])
            for (w, dy, r, sg) in ((-.7, -.25, .008, .5), (.1, -.25, .008, .5), (.7, -.25, .008, .5), (.25, -2.1, .014, .7), (.28, -2.9, .022, .8), (.3, -3.25, .018, .9)):
                e = [np.array([v[0] + math.cos(v[3]) * w, v[1] + v[4] + dy, v[2] - math.sin(v[3]) * w]) for v in (last, q)]
                for k in range(4): t0, t1 = k / 4, (k + 1) / 4; f = lambda t: e[0] * (1 - t) + e[1] * t - np.array([0, 4 * sg * D / 40 * t * (1 - t), 0]); wire(f(t0), f(t1), r, 1)
        else: pass
        # a wire to the nearest house
        for k in BT.query(Point(q[0], q[2]).buffer(16)):
            if rnd.random() < .4: n_ = BL[k].exterior.interpolate(BL[k].exterior.project(Point(q[0], q[2]))); e0, e1 = np.array([q[0], y + H - 2.2, q[2]]), np.array([n_.x, y + 5.4, n_.y]); m = (e0 + e1) / 2 - [0, .35, 0]; wire(e0, m, .008, 1); wire(m, e1, .008, 1)
        last = q
print('street poles', len(PO), 'wires', len(WI))
# ---------- plants: where the aerial photo is green. kind: 0-3 trees, 4-7 bushes, 8-11 clumps of weeds ----------
PL = []; km_ = lambda x, z: KA + mid.project(Point(x, z)) / 1000 + (int(KA / .025) * .025 - KA)
def green(x, z):
    c = np.mean([photo(x + a, z + b) for a in (-.6, 0, .6) for b in (-.6, 0, .6)], 0); return (2 * c[1] - c[0] - c[2]) / max(40, c.sum()) * 3, c.sum() / 3
def prof(s, sd, w): # height of our slope
    j = min(len(cuts) - 1, max(0, int(np.searchsorted(cuts, s)) - 1)); y, f = RAW[sd][j]; y1 = RAW[sd][min(len(cuts) - 1, j + 1)][0]; t = (s - cuts[j]) / max(1e-6, cuts[min(len(cuts) - 1, j + 1)] - cuts[j]); return float(np.interp(w, W_, np.array(y) * (1 - t) + np.array(y1) * t)), W_[f]
for s in np.arange(KA, KB, .00052):
    for sd in (1, -1):
        if inb(s, .0008): continue
        hw = wallh(s, sd); lump = .5 + .5 * math.sin(s * 1000 / 7.3 + sd) * math.sin(s * 1000 / 19.1 + 2 * sd)
        if rnd.random() < (.95 if not hw else .34) * (.35 + lump): w = rnd.uniform(5.2, 5.9) if hw else rnd.choice([rnd.uniform(5.0, 5.6), rnd.uniform(6.05, 6.9), rnd.uniform(6.05, 6.9)]); p = at(s, sd * w); y = ph(s) + .03 if w < 6.05 else prof(s, sd, w)[0]; PL.append([p[0], y - .02, p[2], 8 + rnd.integers(4), rnd.uniform(.4, .8) if w < 6.05 else rnd.uniform(.7, 1.5), s])
        if not hw or hw < 1.5:
            for _ in range(3):
                if rnd.random() < .5: 
                    w = 6.4 + 7.5 * rnd.random() ** 1.3; y, ft = prof(s, sd, w)
                    if w < ft: p = at(s, sd * w); g, l = green(p[0], p[2]); big = rnd.random() < (.10 if g > .12 and l < 95 else .025); PL.append([p[0], y - .03, p[2], 4 + rnd.integers(4) if big else 8 + rnd.integers(4), rnd.uniform(.5, .95) if big else rnd.uniform(.7, 1.6), s])
nl = len(PL); G = 1.5; x0, z0, x1, z1 = near.bounds; xs, zs = np.arange(x0, x1, G), np.arange(z0, z1, G); gg = np.zeros((len(zs), len(xs)))
from shapely import contains_xy, prepare; prepare(near); XX, ZZ = np.meshgrid(xs, zs); ok = contains_xy(near, XX, ZZ)
for j, k in zip(*np.nonzero(ok)): c = photo(xs[k], zs[j]); gg[j, k] = ((2 * c[1] - c[0] - c[2]) / max(60, c.sum()) * 3 > .10) * (c.sum() / 3 < 112)
bl = np.zeros_like(gg, bool)
from shapely import union_all; bu = union_all(BL).buffer(.8); prepare(bu); bl = contains_xy(bu, XX, ZZ); ro = union_all(RO).buffer(2.6); prepare(ro); bl |= contains_xy(ro, XX, ZZ); gs = gaussian_filter(gg * ~bl, 1.0); R0 = distance_transform_edt(gs > .5) * G; pk = np.argwhere((maximum_filter(R0, 3) == R0) & (R0 > 1.0) & ok); pk = pk[np.argsort(-R0[pk[:, 0], pk[:, 1]])]; kept = []
for j, k in pk:
    x, z = xs[k] + rnd.uniform(-.5, .5), zs[j] + rnd.uniform(-.5, .5); r = R0[j, k]; d = mid.distance(Point(x, z))
    if d < 15: continue
    rr = min(5.5, max(2.0, r * 1.3))
    if any((x - a) ** 2 + (z - b) ** 2 < (.62 * (rr + c)) ** 2 for a, b, c in kept): continue
    kept.append((x, z, rr)); s = km_(x, z); tree = r > 2.1 and rnd.random() < .75; PL.append([x, dem(x, z) - .1, z, rnd.integers(4) if tree else 4 + rnd.integers(4), rr * rnd.uniform(1.5, 2.1) if tree else min(1.5, rr / 2.2) * rnd.uniform(.8, 1.15), s])
PL = [p for p in PL if p[1] == p[1]]; PL.sort(key=lambda p: p[5]); PL = np.array(PL); print('plants', len(PL), 'beside', len(PL) - nl, 'kinds', np.bincount(PL[:, 3].astype(int)))
# ---------- houses: outlines and heights for the page's own house builder ----------
H_ = []; done = []; ty = {}
for q in F:
    if q[0] == 'building': c = geo(q[3]).centroid; ty[(round(c.x, 1), round(c.y, 1))] = q[1]
for g in sorted(BL, key=lambda g: -g.area):
    if mid.distance(g) > 150 or g.area < 7 or any(g.centroid.distance(e.centroid) < 2 for e in done): continue
    done.append(g); c = g.exterior.simplify(.3).coords[:-1]; k = ty.get((round(g.centroid.x, 1), round(g.centroid.y, 1)), 3101); H_.append([{3102: 11.5, 3103: 30, 3111: 3.4, 3112: 8}.get(k, 3.2 if g.area < 24 else 6.3 + 1.3 * ((len(done) * 7919) % 97) / 97), *[round(v, 1) for q in c for v in q]])
# ---------- write ----------
# everything in the order of the line, so that the page draws only the part near the eye
sk = lambda L, f: (lambda q: ([L[i] for i in np.argsort(q, kind='stable')], np.sort(q)))(np.array([f(v) for v in L]) - KA); WI, WS = sk(WI, lambda v: km_((v[0] + v[3]) / 2, (v[2] + v[5]) / 2)); PO, PS = sk(PO, lambda v: km_(v[0], v[2])); POST, QS = sk(POST, lambda v: km_(v[0], v[2]))
B = []; tab = {}
def put(n, a, t): a = np.asarray(a).astype(t).ravel(); o = sum(len(b) for b in B); pad = -o % 4; B.append(b'\0' * pad + a.tobytes()); tab[n] = [t, o + pad, len(a)]
def mesh(n, m, cut=None): P = np.array(m.p); put(n + 'P', P, 'f4'); put(n + 'N', np.concatenate([np.round(np.array(m.n) * 127), np.array(m.mt)[:, None]], 1), 'i1'); put(n + 'U', np.array(m.uv), 'f4'); put(n + 'A', np.array(m.ao) * 255, 'u1'); put(n + 'I', m.i, 'u4'); print(n, len(P), 'corners', len(m.i) // 3, 'triangles')
mesh('side', side); mesh('fence', fence); mesh('port', P0); mesh('porf', P2); put('ports', PORTS, 'f4'); put('post', POST, 'f4'); put('wire', WI, 'f4'); put('pole', PO, 'f4'); put('wireS', WS, 'f4'); put('poleS', PS, 'f4'); put('postS', QS, 'f4'); put('portsS', np.array(PT) - KA, 'f4'); put('midX', [px(s) for s in np.arange(KA, KB + .001, .02)], 'f4'); put('midZ', [pz(s) for s in np.arange(KA, KB + .001, .02)], 'f4'); put('plant', PL[:, :3], 'f4'); put('plantK', np.stack([PL[:, 3], np.clip(PL[:, 4] * (20), 0, 255)], 1), 'u1'); put('plantS', PL[:, 5] - KA, 'f4')
h = json.dumps(dict(lat=Ln.LAT, lon=Ln.LON, a=KA, b=KB, tab=tab), separators=(',', ':')).encode(); h += b' ' * (-(len(h) + 4) % 4); raw = np.uint32(len(h)).tobytes() + h + b''.join(B); z = gzip.compress(raw, 9, mtime=0); open(OUT + '/line.bin', 'wb').write(z); print('line.bin', len(raw) >> 10, 'KB,', len(z) >> 10, 'KB packed')
j = [k for k, s in enumerate(cuts) if k % 2 == 0 or k == len(cuts) - 1]; json.dump(dict(lat=Ln.LAT, lon=Ln.LON, km=[KA, KB], mid=[[round(float(px(c)), 1), round(float(pz(c)), 1), round(float(nx(c)), 3), round(float(nz(c)), 3), *[round(float(street(c) if inb(c, .012) else LIM[k][e]), 1) for e in (0, 1)], float(LIM[k][2]), float(LIM[k][3])] for k in j for c in [cuts[k]]], h=H_), open(OUT + '/ground.json', 'w'), separators=(',', ':')); print('ground.json', os.path.getsize(OUT + '/ground.json') >> 10, 'KB', len(H_), 'houses')
