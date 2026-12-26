# Upholstered train seats, modelled here (pip install bpy numpy pillow). Shapes shared by all kinds of seat.
# Axes: x to the front of the seat, y up, z across; metres; the seat stands at x = 0 on the floor, its middle at z = 0.
# Every soft part is a surface P(a, b) that can be sampled coarsely (what the page draws) or finely (what the light is baked on), so both
# share one map: a runs round half of the part, from the middle of the front over one side to the middle of the rear; b runs along it.
import numpy as np
def sst(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * t

def puff(t, g):
    """cloth sewn down at the places g and full in between: 0 at a seam, 1 half way"""
    g = np.array([0, *g, 1.]); i = np.clip(np.searchsorted(g, np.asarray(t), side='right') - 1, 0, len(g) - 2); q = np.clip((t - g[i]) / (g[i + 1] - g[i]), 0, 1); return np.maximum(0, 1 - np.abs(2 * q - 1) ** 2.6) ** .6

class Back:
    """The back in its own frame: x to the front, y up along the back, z >= 0."""
    A = [0, .36, .425, .575, .64, 1.0]      # front | front corner | side | rear corner | rear
    B1 = .885                               # up to here the height, beyond it the rounded top
    def __init__(s, w, H, T=.125, ear=.05, flare=.03, bol=.045, waist=.05, rc=.02, rt=.026, taper=.36, lum=.022, drop=.012, ear0=.64, u0=None, quilt=None, qd=.012):
        s.ear0, s.u0, s.quilt, s.qd = ear0, u0, quilt, qd; s.w, s.H, s.T, s.ear, s.flare, s.bol, s.waist, s.rc, s.rt, s.taper, s.lum, s.drop = w / 2, H, T, ear, flare, bol, waist, rc, rt, taper, lum, drop
        s.size = (.60, H / s.B1)            # metres of the chart
    def hw(s, v): return s.w * (1 - s.waist + s.waist * sst((v - .5) / .32) + .02 * sst(1 - v / .25))
    def front(s, u, v):
        u = np.abs(u); f = .05 - s.lum * np.sin(np.pi * np.minimum(1, v * 1.2)) * (1 - u * u)
        f = f + s.bol * u ** 3 * (.55 + .45 * sst((v - .1) / .3)) * (1 - .35 * sst((v - .5) / .2)) + .010 * np.exp(-((v - .86) / .1) ** 2) * (1 - u ** 4)
        if s.u0: f = f - .007 * np.exp(-((u - s.u0) / .03) ** 2)
        if s.quilt: f = f + s.qd * (puff(v, s.quilt) - .55)
        return f + s.ear * sst((v - s.ear0) / (.84 - s.ear0)) * sst((u - .60) / .38) * (1 - (.30 if s.ear > .1 else 0) * sst((v - .90) / .10))
    def rear(s, u, v): u = np.abs(u); return .05 - s.T * (1 - s.taper * sst(v / .9)) - .006 * (1 - u * u) + .012 * u ** 6 + .012 * sst((v - .75) / .25) * u ** 2
    def half(s, a, v):
        """outline at height v (arrays of the same shape)"""
        A = s.A; w = s.hw(v); r = s.rc; ue = 1 - r / w; x = np.zeros_like(a); z = np.zeros_like(a)
        xf, xr = s.front(ue, v), s.rear(ue, v)
        k = a <= A[1]; u = np.clip(a / A[1], 0, 1) * ue; x = np.where(k, s.front(u, v), x); z = np.where(k, u * w, z)
        th = np.clip((a - A[1]) / (A[2] - A[1]), 0, 1) * np.pi / 2; k = (a > A[1]) & (a <= A[2]); x = np.where(k, xf - r + r * np.cos(th), x); z = np.where(k, w - r + r * np.sin(th), z)
        t = np.clip((a - A[2]) / (A[3] - A[2]), 0, 1); k = (a > A[2]) & (a <= A[3]); x = np.where(k, mix(xf - r, xr + r, t), x); z = np.where(k, w, z)
        th = np.clip((a - A[3]) / (A[4] - A[3]), 0, 1) * np.pi / 2; k = (a > A[3]) & (a <= A[4]); x = np.where(k, xr + r - r * np.sin(th), x); z = np.where(k, w - r + r * np.cos(th), z)
        k = a > A[4]; u = np.clip((1 - a) / (1 - A[4]), 0, 1) * ue; x = np.where(k, s.rear(u, v), x); z = np.where(k, u * w, z)
        return x, z, w
    def P(s, a, b):
        v = np.clip(b / s.B1, 0, 1); q = np.clip((b - s.B1) / (1 - s.B1), 0, 1); vt = 1 - s.rt / s.H; x, z, w = s.half(a, v * vt)
        u = np.clip(z / w, 0, 1); top = -s.drop * u ** 5; th = np.clip(q / .62, 0, 1) * np.pi / 2; d = s.rt * (1 - np.cos(th)); fl = np.clip((q - .62) / .38, 0, 1)
        xm = (s.front(u, vt) + s.rear(u, vt)) / 2; ht = np.maximum(.012, np.abs(s.front(u * .98, vt) - s.rear(u * .98, vt)) / 2)
        k = np.maximum(0, 1 - d / ht) * (1 - fl); x = np.where(q > 0, xm + (x - xm) * k, x); z = np.where(q > 0, z * (1 - d / w * sst((u - .55) / .4)), z)
        y = v * (s.H - s.rt) + s.rt * np.sin(th) + .003 * fl + top * sst(v * 1.1)
        return np.stack([x, y, z], -1)
    def tile(s, a, b): return a * s.size[0], np.minimum(b / s.B1, 1) * s.H + np.clip((b - s.B1) / (1 - s.B1), 0, 1) * .05 * np.where(a < .5, 1, -1) * 0 + np.clip((b - s.B1) / (1 - s.B1), 0, 1) * .05

class Cushion:
    """The cushion lying flat with its front at x = L; a: middle of the top, edge, side, lower edge, middle of the underside."""
    A = [0, .45, .52, .80, .86, 1.0]; B1 = .74
    def __init__(s, w, L, h, rc=.022, rf=.045, crown=.006, wall=.008, quilt=None, qd=.008):
        s.quilt, s.qd = quilt, qd; s.w, s.L, s.h, s.rc, s.rf, s.crown, s.wall = w / 2, L, h, rc, rf, crown, wall; s.size = (.46, L / s.B1)
    def P(s, a, b):
        A = s.A; w, r, h = s.w, s.rc, s.h; q = np.clip((b - s.B1) / (1 - s.B1), 0, 1); x0 = np.clip(b / s.B1, 0, 1) * (s.L - s.rf)
        t = x0 / s.L; yt = h + s.crown * np.sin(np.pi * np.clip(t * 1.15 - .1, 0, 1)) - .010 * sst(1 - t / .25) + (s.qd * (puff(t, s.quilt) - .7) if s.quilt else 0)
        y = np.zeros_like(a); z = np.zeros_like(a); u = np.clip(a / A[1], 0, 1); k = a <= A[1]; y = np.where(k, yt + s.wall * u ** 4 - s.crown * u * u, y); z = np.where(k, u * (w - r), z); ye = yt + s.wall - s.crown
        th = np.clip((a - A[1]) / (A[2] - A[1]), 0, 1) * np.pi / 2; k = (a > A[1]) & (a <= A[2]); y = np.where(k, ye - r + r * np.cos(th), y); z = np.where(k, w - r + r * np.sin(th), z)
        g = np.clip((a - A[2]) / (A[3] - A[2]), 0, 1); k = (a > A[2]) & (a <= A[3]); y = np.where(k, mix(ye - r, .012, g), y); z = np.where(k, w + .004 * np.sin(np.pi * g), z)
        th = np.clip((a - A[3]) / (A[4] - A[3]), 0, 1) * np.pi / 2; k = (a > A[3]) & (a <= A[4]); y = np.where(k, .012 - .012 * np.sin(th), y); z = np.where(k, w - .012 + .012 * np.cos(th), z)
        u = np.clip((1 - a) / (1 - A[4]), 0, 1); k = a > A[4]; y = np.where(k, 0, y); z = np.where(k, u * (w - .012), z)
        # rounded front: the outline draws in, then closes to a line half way up the front face
        th = np.clip(q / .45, 0, 1) * np.pi / 2; fl = np.clip((q - .45) / .55, 0, 1); d = s.rf * (1 - np.cos(th)); ym = h * .5; ky = 1 - d / (h * .5); lo = y < ym
        ky = np.where(lo, 1, ky); y = np.where(q > 0, ym + (y - ym) * ky * (1 - fl), y); z = np.where(q > 0, z * (1 - .42 * d / w), z)
        x = x0 + s.rf * np.sin(th) - .026 * (1 - np.clip(y / h, 0, 1)) * sst(q / .5)
        return np.stack([x, y, z], -1)
    def tile(s, a, b):  # the lines of the cloth run from the back to the front and down over the edge
        P = s.P(a, b); q = np.clip((b - s.B1) / (1 - s.B1), 0, 1); return np.minimum(a, .8) * s.size[0] - np.where(a > .8, s.w - P[..., 2], 0) + .3, P[..., 0] + np.where(q > 0, np.maximum(0, s.h - P[..., 1]), 0)
