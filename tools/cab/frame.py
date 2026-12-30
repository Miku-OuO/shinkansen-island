# The cab's own frame, the same numbers as cab.js: the driver's eye at the origin, looking along -z, x to the right, y up, metres. Lines, surfaces and simple solids as (points, faces, uv in metres).
import math, numpy as np
PI = math.pi; XC, EYE, FLOOR, ZB = .32, 3.1, -1.15, 1.72; LOW = 1.35 - EYE; SILL, ZF = -.3, -1.8
TOP = [[-1.8, -.3], [-1.35, .07], [-.9, .4], [-.45, .63], [.05, .78], [.7, .86], [1.8, .88]]; WID = [[-1.8, .74], [-1.35, 1.0], [-.9, 1.16], [-.45, 1.28], [.05, 1.35], [.7, 1.4], [1.8, 1.42]]
WN = [dict(p=[[52, -1.71], [128, -1.71], [125, -.8], [55, -.8]], r=.2), dict(p=[[12, -.62], [28, -.42], [44, -.52], [43, -1.1], [30, -1.45], [13, -1.6]], r=.5, m=1)]
PA = [[-.62, -.8], [-.5, -.93], [-.28, -1.03], [0, -1.06], [.28, -1.04], [.55, -.95], [.78, -.78], [.94, -.55]]
DA = [[-.62, .2], [-.62, -.02], [-.57, -.21], [-.44, -.35], [-.2, -.405], [.2, -.405], [.6, -.33], [1.0, -.2], [1.4, -.14]]
SCR = [[-.17, .25, .175, .29, .205, -.392], [.24, .27, .2, .32, .24, -.392], [.7, .27, .2, .32, .24, -.392]]; LEAN, CR, YB, YT = .075, .16, -.55, -.236
def tab(k, z):
    z = np.asarray(z, float); o = np.zeros_like(z); K = np.array(k, float); n = len(K); s = np.array([(K[min(n - 1, j + 1), 1] - K[max(0, j - 1), 1]) / (K[min(n - 1, j + 1), 0] - K[max(0, j - 1), 0]) for j in range(n)]); i = np.clip(np.searchsorted(K[:, 0], z, side='left') - 1, 0, n - 2); a, b = K[i], K[i + 1]; h = b[..., 0] - a[..., 0]; u = np.clip((z - a[..., 0]) / h, 0, 1); u2, u3 = u * u, u ** 3
    return (2 * u3 - 3 * u2 + 1) * a[..., 1] + (u3 - 2 * u2 + u) * h * s[i] + (-2 * u3 + 3 * u2) * b[..., 1] + (u3 - u2) * h * s[i + 1]
def shell(a, z, off=0):
    a, z, off = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float), np.asarray(off, float)); c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); t, w = tab(TOP, z), tab(WID, z); h = np.maximum(.001, t - SILL)
    return np.stack([XC + (w - off) * np.sign(c) * np.abs(c) ** .78, SILL + np.maximum(.001, h - off) * np.maximum(0, s) ** .78, z], -1)
wall = lambda z, s, d=0: XC + s * (tab(WID, z) - d)  # the side wall at the sill, d further in
def crom(P, n):  # a smooth line through points (centripetal, as three.js draws it), n+1 points evenly along it, with tangents
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); O = []
    for i in range(1, len(Q) - 2):
        p0, p1, p2, p3 = Q[i - 1:i + 3]; d = [max(1e-4, np.linalg.norm(b - a) ** .5) for a, b in ((p0, p1), (p1, p2), (p2, p3))]
        t1 = ((p1 - p0) / d[0] - (p2 - p0) / (d[0] + d[1]) + (p2 - p1) / d[1]) * d[1]; t2 = ((p2 - p1) / d[1] - (p3 - p1) / (d[1] + d[2]) + (p3 - p2) / d[2]) * d[1]
        for t in np.arange(60) / 60: O.append((2 * t ** 3 - 3 * t * t + 1) * p1 + (t ** 3 - 2 * t * t + t) * t1 + (-2 * t ** 3 + 3 * t * t) * p2 + (t ** 3 - t * t) * t2)
    O = np.array(O + [P[-1]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(O, axis=0), axis=1))]; g = np.linspace(0, s[-1], n + 1); R = np.stack([np.interp(g, s, O[:, k]) for k in range(P.shape[1])], -1); T = np.gradient(R, axis=0); return R, T / np.linalg.norm(T, axis=1, keepdims=True), s[-1]
class Plan:
    def __init__(s, pts, n=160):
        R, T, s.L = crom(pts, n); s.n = n; q = np.c_[R, -T[:, 1], T[:, 0]]
        for _ in range(6): b, d = np.vstack([q[:1], q[:-1]]), np.vstack([q[1:], q[-1:]]); q = np.c_[q[:, :2], (b[:, 2:] + 2 * q[:, 2:] + d[:, 2:]) / 4]
        s.q = q
    def at(s, x): f = np.clip(np.asarray(x, float) / s.L * s.n, 0, s.n - 1e-6); i = np.floor(f).astype(int); u = (f - i)[..., None]; return s.q[i] * (1 - u) + s.q[i + 1] * u
    def of(s, x): return int(np.argmin(np.abs(s.q[:, 0] - x))) / s.n * s.L
PL = Plan(PA)
def cut(s): d = np.minimum(s, PL.L - s); return np.where(d < CR, CR - np.sqrt(np.maximum(0, CR * CR - (CR - np.minimum(d, CR)) ** 2)), 0)
ytop = lambda s: YT - cut(np.asarray(s, float))
def F(s, y, d=0):  # a point on the face of the screens' housing: along it, up, out of it
    s, y, d = np.broadcast_arrays(np.asarray(s, float), np.asarray(y, float), np.asarray(d, float)); q = PL.at(s); l = LEAN * (y - YB) / .3; return np.stack([q[..., 0] + q[..., 2] * (d - l), y, q[..., 1] + q[..., 3] * (d - l)], -1)
HOLES = [dict(s=PL.of(x), w=w, h=h, y=y, s0=PL.of(x) - W / 2, s1=PL.of(x) + W / 2, y0=y - H / 2, y1=y + H / 2) for x, w, h, W, H, y in SCR]
def rpoly(p, r, n=9):  # a polygon with round corners
    p = np.array(p, float); o = []; N = len(p)
    for i in range(N):
        a, b, c = p[i - 1], p[i], p[(i + 1) % N]; A, C = b + (a - b) * r, b + (c - b) * r; t = np.linspace(0, 1, n + 1)[:, None]; o += list((1 - t) ** 2 * A + 2 * t * (1 - t) * b + t * t * C); nx = c + (b - c) * r; o += [C + (nx - C) * k / 5 for k in range(1, 5)]
    o = np.array(o); k = [i for i in range(len(o)) if np.hypot(o[i][0] - o[i - 1][0], (o[i][1] - o[i - 1][1]) * 60) > 1e-3]; return o[k]
def grid(n, m, close=False): return [(i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + j + 1, i * m + j + 1) for i in range(n if close else n - 1) for j in range(m - 1)]
def surf(P, close=False, uv=None):  # a sheet given as rows of points; uv: metres along both ways
    P = np.asarray(P, float); n, m = P.shape[:2]
    if uv is None: a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1))]; b = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2).mean(0))]; uv = np.stack(np.meshgrid(a, b, indexing='ij'), -1)
    return P.reshape(-1, 3), grid(n, m, close), np.asarray(uv, float).reshape(-1, 2)
def tube(P, r, n=10, closed=False, cap=True):  # a round bar along points; r one number or one for each
    P = np.array(P, float); N = len(P); T = (np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); u = np.cross(T[0], [0, 1, 0] if abs(T[0][1]) < .9 else [1, 0, 0]); u /= np.linalg.norm(u); R = np.broadcast_to(r, N); rows = []
    for i in range(N): u = u - T[i] * (u @ T[i]); u /= np.linalg.norm(u); v = np.cross(T[i], u); t = np.arange(n) / n * 2 * PI; rows.append(P[i] + R[i] * (np.cos(t)[:, None] * u + np.sin(t)[:, None] * v))
    A = np.array(rows); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; uv = np.stack(np.meshgrid(s, np.arange(n) / n * 2 * PI * float(np.mean(R)), indexing='ij'), -1)
    f = [(i * n + j, i * n + (j + 1) % n, ((i + 1) % N) * n + (j + 1) % n, ((i + 1) % N) * n + j) for i in range(N if closed else N - 1) for j in range(n)]
    if cap and not closed: f += [tuple(range(n))[::-1], tuple(range((N - 1) * n, N * n))]
    return A.reshape(-1, 3), f, uv.reshape(-1, 2)
def lathe(R, n=28):  # turned round the upright axis: (radius, height) from below to above
    t = np.arange(n) / n * 2 * PI; P = np.array([[(r * math.cos(a), y, r * math.sin(a)) for a in t] for r, y in R]); m = len(R); f = [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(m - 1) for j in range(n)] + [tuple(range(n)), tuple(range((m - 1) * n, m * n))[::-1]]; return P.reshape(-1, 3), f, None
def puff(w, h, d, p=4., n=10):  # a stuffed block: a cube blown up to a rounded one (p: how square it stays)
    V, Fc, U = [], [], []
    for ax in range(3):
        for sg in (-1, 1):
            t = np.tan(np.linspace(-1, 1, n + 1) * PI / 4); a, b = np.meshgrid(t, t, indexing='ij'); q = np.zeros((n + 1, n + 1, 3)); q[..., ax] = sg; q[..., (ax + 1) % 3] = a; q[..., (ax + 2) % 3] = b * sg; q /= (np.abs(q) ** p).sum(-1, keepdims=True) ** (1 / p); o = len(V) * (n + 1) ** 2; V.append(q * [w / 2, h / 2, d / 2]); Fc += [tuple(o + k for k in f) for f in grid(n + 1, n + 1)]
    P = np.concatenate([v.reshape(-1, 3) for v in V]); return P, Fc, None
def rot(P, rx=0, ry=0, rz=0):  # as three.js turns things: XYZ
    c, s = math.cos, math.sin; X = np.array([[1, 0, 0], [0, c(rx), -s(rx)], [0, s(rx), c(rx)]]); Y = np.array([[c(ry), 0, s(ry)], [0, 1, 0], [-s(ry), 0, c(ry)]]); Z = np.array([[c(rz), -s(rz), 0], [s(rz), c(rz), 0], [0, 0, 1]]); return np.asarray(P) @ (X @ Y @ Z).T
sst = lambda v: np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1))
