# Shapes made of flat pieces that take their look from the pictures of tiles.py and pack.py. Used by stall.py. Metres; x along the platform, y up, z toward the viewer.
import json, os, math, numpy as np
class Kit:
    def __init__(s, D): s.trim = json.load(open(os.path.join(D, 'trim.json'))); s.at = json.load(open(os.path.join(D, 'goods.json')))['at']; s.ph = {k: v['size'] for k, v in json.load(open(os.path.join(D, 'photo.json'))).items()}; s.phn = [k for k in s.ph if k != 'tile']; s.O = {}; s.inst = []; s.pr = set(json.load(open(os.path.join(D, 'goods.json'))).get('press', [])); s.gi = set(); s.PS = 3 + len(s.phn) # the set of papers and small things (press.py); the one after it: gift.py, for rooms.py only
    def obj(s, n): s.o = s.O.setdefault(n, dict(p=[], n=[], u=[], e=[], i=[], s=[], f=[])); return s
    # a grid of points: P[r][c], normals, uv, light of its own (0..1); set: 0 bands, 1 goods, 2 paper, 3 and on the photos in the order of phn
    def grid(s, P, N, U, st, em=0):
        o = s.o; r, c = len(P), len(P[0]); b = len(o['p'])
        for a, n, u in zip(P, N, U): o['p'] += [tuple(v) for v in a]; o['n'] += [tuple(v) for v in n]; o['u'] += [tuple(v) for v in u]; o['e'] += [em] * c; o['s'] += [st] * c
        for y in range(r - 1):
            for x in range(c - 1): k = b + y * c + x; o['i'] += [(k, k + 1, k + c + 1), (k, k + c + 1, k + c)]
        # the same seen from afar: points closer than 10 cm are left out, what is smaller than a hand is not drawn
        Q = np.array([[tuple(v) for v in a] for a in P], float); dr = np.linalg.norm(np.diff(Q[:, c // 2], axis=0), axis=1); dc = np.linalg.norm(np.diff(Q[r // 2], axis=0), axis=1)
        big = o is s.O.get('bay'); sp = 2. if big else .10
        if dr.sum() * dc.sum() < (.05 if big else .0030): return
        def few(d): K = [0]; t = 0; [(K.append(j + 1), t := 0) if (t := t + v) >= sp and j + 1 < len(d) else None for j, v in enumerate(d)]; return K + [len(d)]
        A, B = few(dr), few(dc); o['f'] += [t for a, a2 in zip(A, A[1:]) for g, g2 in zip(B, B[1:]) for t in ((b + a * c + g, b + a * c + g2, b + a2 * c + g2), (b + a * c + g, b + a2 * c + g2, b + a2 * c + g))]
    def quad(s, a, ux, uy, w, h, uv, st, div=9, em=0): # from corner a, w along ux, h along uy; uv = (u0, v_at_a, u1, v_top)
        a, ux, uy = map(lambda v: np.asarray(v, float), (a, ux, uy)); n = np.cross(ux, uy); n /= np.linalg.norm(n); cx = max(1, math.ceil(w / div - .01)); cy = max(1, math.ceil(h / div - .01)); X = np.linspace(0, 1, cx + 1); Y = np.linspace(0, 1, cy + 1)
        s.grid([[a + ux * w * i + uy * h * j for i in X] for j in Y], [[n for i in X] for j in Y], [[(uv[0] + (uv[2] - uv[0]) * i, uv[1] + (uv[3] - uv[1]) * j) for i in X] for j in Y], st, em)
    def band(s, a, ux, uy, w, h, name, div=.6, off=None, em=0): # covered with a band, as many rows of it as the height needs
        v0, v1, m = s.trim[name]; a = np.asarray(a, float); uy_ = np.asarray(uy, float); u0 = (a[0] * .417 + a[2] * .31 + a[1] * .23) % 1 if off is None else off; y = 0
        if name in s.ph: S = s.ph[name]; st = 3 + s.phn.index(name); X_ = np.asarray(ux, float); u0 = a @ X_ / S + (a[2] * .7 if abs(X_[2]) < .5 else a[0] * .7); b0 = a @ uy_ / S; s.quad(a, ux, uy, w, h, (u0, -b0, u0 + w / S, -b0 - h / S), st, div, em); return # a photo at its true size, running on over neighbouring pieces
        while y < h - 1e-4: q = min(m, h - y); s.quad(a + uy_ * y, ux, uy, w, q, (u0, v1, u0 + w / 2.4, v1 - (v1 - v0) * q / m), 0, div, em); y += q
    def pic(s, a, ux, uy, w, h, name, div=9, em=0, part=(0, 0, 1, 1)): x0, y0, x1, y1 = s.at[name]; st = 2 if name[:2] in ('s_', 'e_', 'k_') else s.PS if name in s.pr else s.PS + 1 if name in s.gi else 1; X = lambda t: x0 + (x1 - x0) * t; Y = lambda t: y0 + (y1 - y0) * t; s.quad(a, ux, uy, w, h, (X(part[0]), Y(part[3]), X(part[2]), Y(part[1])), st, div, em)
    def box(s, x0, x1, y0, y1, z0, z1, name, faces='ftlr', div=.6, em=0, c=0, **f): # c: cut edges on the front (upright ones), so they catch the light
        g = lambda k: f.get(k, name); W, H, D = x1 - x0, y1 - y0, z1 - z0
        if 'f' in faces: s.band((x0 + c, y0, z1), (1, 0, 0), (0, 1, 0), W - 2 * c, H, g('f'), div, em=em)
        if 'b' in faces: s.band((x1, y0, z0), (-1, 0, 0), (0, 1, 0), W, H, g('b'), div, em=em)
        if 'r' in faces: s.band((x1, y0, z1 - c), (0, 0, -1), (0, 1, 0), D - c, H, g('r'), div, em=em)
        if 'l' in faces: s.band((x0, y0, z0), (0, 0, 1), (0, 1, 0), D - c, H, g('l'), div, em=em)
        if 't' in faces: s.band((x0, y1, z1), (1, 0, 0), (0, 0, -1), W, D, g('t'), div, em=em)
        if 'u' in faces: s.band((x0, y0, z0), (1, 0, 0), (0, 0, 1), W, D, g('u'), div, em=em)
        if c and 'f' in faces: q = .7071; s.band((x1 - c, y0, z1), (q, 0, -q), (0, 1, 0), c / q, H, g('f'), div, em=em); s.band((x0, y0, z1 - c), (q, 0, q), (0, 1, 0), c / q, H, g('f'), div, em=em)
    def slab(s, a, ux, uy, uz, w, h, d, name, skip='', div=.6): # a block standing any way: ux along, uy up, uz out
        a, X, Y, Z = map(lambda v: np.asarray(v, float), (a, ux, uy, uz)); F = {'f': (a + Z * d, X, Y, w, h), 'b': (a + X * w, -X, Y, w, h), 'r': (a + X * w + Z * d, -Z, Y, d, h), 'l': (a, Z, Y, d, h), 't': (a + Y * h + Z * d, X, -Z, w, d), 'u': (a, X, Z, w, d)}
        for k, (p, u, v, q, e) in F.items():
            if k in skip: continue
            if e > q * 1.4: # bands run along the longer side
                s.band_up(p, u, v, q, e, name, div)
            else: s.band(p, u, v, q, e, name, div)
    def band_up(s, a, ux, uy, w, h, name, div=.6, em=0): # the band turned upright: its length runs along uy
        v0, v1, m = s.trim[name]; a = np.asarray(a, float); X = np.asarray(ux, float); u0 = (a[0] * .37 + a[2] * .53) % 1; x = 0
        if name in s.ph: S = s.ph[name]; k = (a[0] * .37 + a[2] * .53) % 1; n = np.cross(ux, uy); n = n / np.linalg.norm(n); cy = max(1, math.ceil(h / div - .01)); U = np.asarray(uy, float); T = np.linspace(0, 1, cy + 1); s.grid([[a + U * h * t, a + U * h * t + X * w] for t in T], [[n, n] for t in T], [[(k + h * t / S, k), (k + h * t / S, k + w / S)] for t in T], 3 + s.phn.index(name), em); return
        while x < w - 1e-4:
            q = min(m, w - x); b = a + X * x; n = np.cross(ux, uy); n = n / np.linalg.norm(n); cy = max(1, math.ceil(h / div - .01)); T = np.linspace(0, 1, cy + 1); s.grid([[b, b + X * q]] and [[b + np.asarray(uy, float) * h * t, b + np.asarray(uy, float) * h * t + X * q] for t in T], [[n, n] for t in T], [[(u0 + h * t / 2.4, v0), (u0 + h * t / 2.4, v0 + (v1 - v0) * q / m)] for t in T], 0, em); x += q
    # a bowl of noodles: the page lays bowl and dish there (shapes.py); a plain round one stands for it in the light
    def bowl(s, k, x, y, z, a=0):
        o = s.o; b = len(s.O.setdefault('prox', dict(p=[], n=[], u=[], e=[], i=[], s=[], f=[]))['p']); u = s.at['ivory']; uv = ((u[0] + u[2]) / 2, (u[1] + u[3]) / 2); T = [q * math.pi / 6 for q in range(13)]
        s.obj('prox'); s.quad((x - .048, y + .060, z + .048), (1, 0, 0), (0, 0, -1), .096, .096, uv * 2, 1, .06); s.grid([[(x + r * math.sin(q), y + h, z + r * math.cos(q)) for q in T] for r, h in ((.034, .002), (.0705, .070))], [[(math.sin(q), -.4, math.cos(q)) for q in T]] * 2, [[uv] * 13] * 2, 1); s.o = o; s.inst.append(dict(t='f_' + k, p=(x, y, z), a=a, tilt=0, top=True, v=(b, 3, 3), wall=(238, 236, 228)))
    # a bottle or can: the page lays the real shape there (shapes.py); here stands a plain one of its colour ('prox'), which casts the shade and catches the light
    def bottle(s, k, x, y, z, seg=6, row=0, led=(0, 0), st=.07):
        import drinks as D
        kind, *_ = D.L[k]; P = D.KIND[kind]; Q = sorted((z_, r) for r, z_ in P); Z_ = [p[0] for p in Q]; R_ = [p[1] for p in Q]; top = Z_[-1]; o = s.o; b = len(s.O.setdefault('prox', dict(p=[], n=[], u=[], e=[], i=[], s=[], f=[]))['p']); u = s.at['c%d' % k]; uv = ((u[0] + u[2]) / 2, (u[1] + u[3]) / 2); H = [.004, top * .33, top * .66, top - .03, top]; A, N, U = [], [], []
        for h in H: r = float(np.interp(h, Z_, R_)); t = [(j / seg - .5) * math.pi * 1.1 for j in range(seg + 1)]; A.append([(x + r * math.sin(q), y + h, z + r * math.cos(q)) for q in t]); N.append([(math.sin(q), .0, math.cos(q)) for q in t]); U.append([uv] * (seg + 1))
        s.obj('prox').grid(A, N, U, 1); s.o = o; s.inst.append(dict(t='b_' + kind, k=k, p=(x, y, z), row=row, led=led, st=st, top=top, v=(b, len(H), seg + 1)))
    def arrays(s, n): o = s.O[n]; return {k: np.array(v, np.int32 if k in 'isf' else np.float32) for k, v in o.items()}
