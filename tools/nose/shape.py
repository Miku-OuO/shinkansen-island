# Shared tools for the end car noses: shape from curves, paint from curves and polygons, export. Used by noses.py (needs the pip package bpy, numpy, pillow).
# All measures are metres of the real train: s = back from the tip, y = sideways, z = above the rail. The site's cars stand higher than real ones, so z is stretched on export (Z).
import bpy, bmesh, sys, os, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
L = 24.5; HALF = L / 2; NR, NC = 38, 23; TW, TH, Q = 2048, 768, 2; HOLE = .42
hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255
sst = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
def pchip(X, Y, x): # smooth curve through points that never overshoots
    X, Y, x = (np.asarray(a, float) for a in (X, Y, x)); h = np.diff(X); d = np.diff(Y) / h; m = np.zeros(len(X))
    for i in range(1, len(X) - 1):
        if d[i - 1] * d[i] > 0: a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    m[0], m[-1] = d[0], d[-1]; k = np.clip(np.searchsorted(X, x) - 1, 0, len(X) - 2); t = np.clip((x - X[k]) / h[k], 0, 1)
    return (1 + 2 * t) * (1 - t) ** 2 * Y[k] + t * (1 - t) ** 2 * h[k] * m[k] + t * t * (3 - 2 * t) * Y[k + 1] + t * t * (t - 1) * h[k] * m[k + 1]
class Nose:
    """sp: W half width, H height, N nose length, top/hull/w/... = [(s, value), ..]"""
    def __init__(o, W, H, N, HB, **c): # HB = body height on the site
        o.W, o.H, o.N, o.HB, o.c = W, H, N, HB, c; o.st = np.concatenate([[N + .6], N * np.linspace(1, 0, NR + 1)[:NR - 1] ** 1.45]); o.st[-1] = max(o.st[-1], .03)
        C = np.array([o.section(s) for s in o.st]); o.S = np.concatenate([np.repeat((HALF - o.st)[:, None, None], NC, 1), C], 2)
        z0, z1 = o.S[-1, 0, 2], o.S[-1, -1, 2]; t = np.linspace(0, 1, NC); tip = np.stack([HALF + .012 - .03 * (2 * t - 1) ** 4, 0 * t, z0 + (z1 - z0) * (.1 + .8 * t)], 1) # the very tip: a short upright line on which both halves meet
        A = np.concatenate([o.S, tip[None]]); o.u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=2)[:, :19].mean(1))]); o.u /= o.u[-1]
        o.v = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(A, axis=1), axis=2)[2:20].mean(0))]); o.v /= o.v[-1]; o.A = A
    def Z(o, z): return HOLE + (np.asarray(z, float) - .2) * (.95 + o.HB - HOLE) / (o.H - .2)
    def iZ(o, z): return .2 + (z - HOLE) * (o.H - .2) / (.95 + o.HB - HOLE)
    def k(o, name, s): p = np.array(sorted(o.c[name])); return pchip(np.sqrt(p[:, 0]), p[:, 1], np.sqrt(s)) # curves over sqrt(s): round tips come out round
    def ring(o, k): # column k of 44 on the site's own car section (superellipse 4.2, 44 corners all round): even columns are its corners, odd ones lie halfway between
        def at(j):
            th = math.pi / 2 - j / 22 * math.pi; c, s = math.cos(th), math.sin(th); n = 2 / 4.2; lo = 1 - .06 * (-s) ** 3 if s < 0 else 1
            return np.array([o.W * lo * abs(c) ** n if abs(c) > 1e-9 else 0, .95 + o.HB / 2 + o.HB / 2 * math.copysign(abs(s) ** (n * .6 if s < 0 else n), s)])
        return at(k // 2) if k % 2 == 0 else (at(k // 2) + at(k // 2 + 1)) / 2
    def section(o, s):
        if s >= o.N: return np.array([o.ring(j * 2) for j in range(NC)])
        T, Hh, w, n, zw, wb, p, zl, wl, pc = (o.k(q, s) for q in ('top', 'hull', 'w', 'n', 'zw', 'wb', 'p', 'low', 'wl', 'pinch')); Hh = min(Hh, T)
        a = np.linspace(0, math.pi / 2, 160); y = w * np.sin(a) ** (2 / n); z = zw + (Hh - zw) * np.cos(a) ** (2 / n); z = z + (T - Hh) * np.exp(-np.log(2) * (y / max(wb, .05)) ** p) # hull, and the cab standing on it
        t = np.linspace(0, 1, 60)[1:]; yl = pchip([0, .55, 1], [w, w - pc, wl], t); zz = zw + (zl - zw) * t; r = np.linspace(0, 1, 30)[1:]; yb = wl * (1 - r); zb = zl + .08 * r ** 2
        Y = np.concatenate([y, yl, yb]); ZZ = o.Z(np.concatenate([z, zz, zb])); P = np.stack([Y, ZZ], 1)
        f = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); f /= f[-1]; ref = np.array([o.ring(j * 2) for j in range(NC)]); g = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ref, axis=0), axis=1))]); g /= g[-1]
        m = sst((o.N - s) / (o.N * .45)); q = g * (1 - m) + np.linspace(0, 1, NC) * m; R = np.stack([np.interp(q, f, P[:, 0]), np.interp(q, f, P[:, 1])], 1)
        b = sst((o.N - s) / min(3.2, o.N * .3)); return ref * (1 - b) + R * b
    def axes(o, n): r = np.arange(NR * n + 1) / n; c = np.arange((NC - 1) * n + 1) / n; return np.interp(r, np.arange(NR + 1), o.u), np.interp(c, np.arange(NC), o.v)
    def build(o, name, lv):
        V = [tuple(p) for p in o.A[:NR].reshape(-1, 3)] + [tuple(p) for p in o.A[NR]]; q = lambda i, j: i * NC + j; F = []; me = bpy.data.meshes.new(name); K = []
        for i in range(NR):
            for j in range(NC - 1): F.append((q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1))); K += [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
        me.from_pydata(V, [], F); ul = me.uv_layers.new(name='UVMap')
        for k, (i, j) in enumerate(K): ul.data[k].uv = (o.u[i], 1 - o.v[j])
        ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob); m = ob.modifiers.new('mirror', 'MIRROR'); m.use_axis = (False, True, False); m.use_clip = True; m.merge_threshold = .0005
        if lv: sd = ob.modifiers.new('subd', 'SUBSURF'); sd.levels = sd.render_levels = lv; sd.uv_smooth = 'NONE'
        dg = bpy.context.evaluated_depsgraph_get(); nm = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg); ob.modifiers.clear(); ob.data = nm; return ob
    def where(o, ob, n): # vertex -> (row, column) of the fine grid
        ax = o.axes(n); me = ob.data; uv = np.empty(len(me.loops) * 2); me.uv_layers[0].data.foreach_get('uv', uv); vi = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', vi); uv = uv.reshape(-1, 2)
        I = np.interp(uv[:, 0], ax[0], np.arange(len(ax[0]))); J = np.interp(1 - uv[:, 1], ax[1], np.arange(len(ax[1]))); return {int(v): (int(round(i)), int(round(j))) for v, i, j in zip(vi, I, J)}
    def grid(o, ob, n):
        G = np.full((NR * n + 1, (NC - 1) * n + 1, 3), np.nan)
        for v, (i, j) in o.where(ob, n).items():
            c = ob.data.vertices[v].co
            if c.y >= -1e-5: G[i, j] = c
        assert not np.isnan(G).any(); return G
    def surf(o, G, s, y): # point on the skin s metres from the tip and y sideways (upper side), and its outward direction
        def at(s, y):
            row = np.array([[np.interp(s, (HALF - G[:, j, 0])[::-1], G[::-1, j, a]) for a in range(3)] for j in range(30)]); k = np.argmax(row[:, 1] > y) or 29; f = (y - row[k - 1, 1]) / max(1e-6, row[k, 1] - row[k - 1, 1]); return row[k - 1] * (1 - f) + row[k] * f
        p = at(s, y); q = np.cross(at(s + .06, y) - p, at(s, y + .05) - p); q /= np.linalg.norm(q); return p, q if q[2] > 0 else -q
    def wipers(o, G, arms): # arms: [(points (s, y, off the glass), width, height, both sides)]
        V, F = [], []
        for path, w, h, both in arms:
            pts = [o.surf(G, a, abs(c)) + (f, c < 0) for a, c, f in path]; pts = [(p * [1, -1 if neg else 1, 1], q * [1, -1 if neg else 1, 1], f) for p, q, f, neg in pts]
            for sd in ((1, -1) if both else (1,)):
                b = len(V)
                for i, (p, q, f) in enumerate(pts):
                    t = pts[min(i + 1, len(pts) - 1)][0] - pts[max(i - 1, 0)][0]; t = t / np.linalg.norm(t); r = np.cross(t, q)
                    for u, k in ((-1, -1), (1, -1), (1, 1), (-1, 1)): v = p + q * (f + k * h / 2) + r * u * w / 2; V.append((v[0], v[1] * sd, v[2]))
                m = len(pts); fs = [(b + i * 4 + k, b + i * 4 + (k + 1) % 4, b + i * 4 + 4 + (k + 1) % 4, b + i * 4 + 4 + k) for i in range(m - 1) for k in range(4)] + [tuple(b + k for k in range(4))[::-1], tuple(b + (m - 1) * 4 + k for k in range(4))]
                F += [f if sd < 0 else f[::-1] for f in fs]
        me = bpy.data.meshes.new('wipers'); me.from_pydata(V, [], F); ul = me.uv_layers.new(name='UVMap')
        for d in ul.data: d.uv = (.86, .006) # a texel painted black on purpose, see Paint.done
        me.validate(); ob = bpy.data.objects.new('wipers', me); bpy.context.collection.objects.link(ob); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return ob
    def ao(o, ob):
        sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 64; sc.cycles.use_denoising = False
        if sc.world is None: sc.world = bpy.data.worlds.new('w')
        sc.world.light_settings.distance = 1.6; im = bpy.data.images.new('ao', 1024, 384, float_buffer=True); m = bpy.data.materials.new('ao'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t
        ob.data.materials.clear(); ob.data.materials.append(m); bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0)); fl = bpy.context.object
        for x in bpy.context.selected_objects: x.select_set(False)
        ob.select_set(True); bpy.context.view_layer.objects.active = ob; bpy.ops.object.bake(type='AO', margin=8); a = np.array(im.pixels[:]).reshape(384, 1024, 4)[::-1, :, 0]; bpy.data.objects.remove(fl); ob.data.materials.clear()
        A = Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(2)).resize((TW * Q, TH * Q), Image.BICUBIC); return .45 + .55 * np.asarray(A, float) / 255
class Paint: # one half of the nose, drawn at twice the final size from the true position of every texel
    def __init__(o, nose, G, n):
        o.n = nose; U, V = nose.axes(n); u = (np.arange(TW * Q) + .5) / (TW * Q); v = (np.arange(TH * Q) + .5) / (TH * Q); ip = lambda x, X: (lambda k: (k, (x - X[k]) / (X[k + 1] - X[k])))(np.clip(np.searchsorted(X, x) - 1, 0, len(X) - 2))
        i, f = ip(u, U); j, g = ip(v, V); a = G[i] * (1 - f)[:, None, None] + G[i + 1] * f[:, None, None]; P = (a[:, j] * (1 - g)[None, :, None] + a[:, j + 1] * g[None, :, None]).transpose(1, 0, 2)
        o.s = HALF - P[..., 0]; o.y = P[..., 1]; o.zs = P[..., 2]; o.z = nose.iZ(o.zs); o.RGB = np.zeros(o.s.shape + (3,)); o.RO = np.zeros(o.s.shape); o.EM = np.zeros(o.s.shape); o.belly = np.broadcast_to((np.interp(v, nose.v, np.arange(NC)) > 19.5)[:, None], o.s.shape)
    edge = staticmethod(lambda d, w=.004: np.clip(.5 - d / (2 * w), 0, 1)) # d < 0 inside
    def line(o, d, w): return o.edge(np.abs(d) - w / 2)
    def put(o, m, col, ro=None, em=None):
        m = np.broadcast_to(m, o.s.shape); o.RGB = o.RGB * (1 - m[..., None]) + (hx(col) if isinstance(col, str) else col) * m[..., None]
        if ro is not None: o.RO = o.RO * (1 - m) + ro * m
        if em is not None: o.EM = o.EM * (1 - m) + em * m
    def curve(o, pts): p = np.array(sorted(pts), float); f = np.linspace(-.5, o.n.N + 1.2, 900); z = pchip(p[:, 0], p[:, 1], np.clip(f, p[0, 0], p[-1, 0])); return np.interp(o.s, f, z) # value of a curve over s, at every texel
    def poly(o, pts, q='y', smooth=True, where=True, soft=0): # closed outline in (s, y) seen from above or (s, z) seen from the side
        A = np.array(pts, float); R = 200
        if smooth: B = np.vstack([A[-1], A, A[0], A[1]]); T = np.linspace(0, 1, 24, endpoint=False)[:, None]; A = np.vstack([.5 * (2 * b + (c - a) * T + (2 * a - 5 * b + 4 * c - d) * T ** 2 + (3 * b - a - 3 * c + d) * T ** 3) for a, b, c, d in zip(B, B[1:], B[2:], B[3:])])
        s0, q0 = A.min(0) - .1; s1, q1 = A.max(0) + .1; w, h = int((s1 - s0) * R), int((q1 - q0) * R); im = Image.new('L', (w * 2, h * 2)); ImageDraw.Draw(im).polygon([((a - s0) * R * 2, (b - q0) * R * 2) for a, b in A], fill=255); M = np.asarray(im.resize((w, h), Image.BOX).filter(ImageFilter.GaussianBlur(.6)), float) / 255
        if soft: M = np.clip((np.asarray(Image.fromarray((M * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(soft * R)), float) / 255 - .5) * soft * R + .5, 0, 1) # rounds the corners
        X = (o.s - s0) * R - .5; Y = ((o.y if q == 'y' else o.z) - q0) * R - .5; ok = (X > 0) & (X < w - 1) & (Y > 0) & (Y < h - 1) & where & ~o.belly; x, y = np.clip(X, 0, w - 1.01), np.clip(Y, 0, h - 1.01); i, j = x.astype(int), y.astype(int); f, g = x - i, y - j
        return ((M[j, i] * (1 - f) + M[j, i + 1] * f) * (1 - g) + (M[j + 1, i] * (1 - f) + M[j + 1, i + 1] * f) * g) * ok
    def box(o, s0, s1, z0, z1, r=.08): return np.where(o.y > .8, np.hypot(np.maximum(np.abs(o.s - (s0 + s1) / 2) - (s1 - s0) / 2 + r, 0), np.maximum(np.abs(o.z - (z0 + z1) / 2) - (z1 - z0) / 2 + r, 0)) - r, 9)
    def door(o, s0, zt, col, win=True, zb=1.05, w=.62): # crew door with its small window and hand rails
        o.put(o.line(o.box(s0, s0 + w, zb, zt), .018) * .8, col); o.put(o.line(o.box(s0 - .12, s0 - .1, zb + .25, zt - .55, .01), .02) * .4, col)
        if win: q = o.box(s0 + .14, s0 + w - .14, zt - .75, zt - .16, .1); o.put(o.edge(q - .02), '#22282d', .4); o.put(o.edge(q), '#10161c', .08)
    def hood(o, s0, zb, bulge=.3, col='#15191c', k=.42): # seam of the hood over the coupler, with the upright one in the middle
        sm = s0 - bulge * ((o.z - 1.6) / .8) ** 2; h = np.maximum(o.s - sm, zb - o.z); h = np.where((o.s - sm > -k) & (zb - o.z > -k), np.hypot(np.maximum(o.s - sm + k, 0), np.maximum(zb - o.z + k, 0)) - k, h); o.put(o.line(h, .02), col, .7); o.put(o.line(o.y, .012) * (h < 0) * .6, col, .6)
    def skirt(o, z, ss, col='#3c4146'): # panel line and seams of the lower side
        z = o.curve(z) if isinstance(z, list) else z; lo = (o.s < o.n.N - .3) * (o.y > .5) * ~o.belly; o.put(o.line(o.z - z, .014) * lo * .55, col)
        for a in ss: o.put(o.line(o.s - a, .012) * (o.z < z) * lo * .5, col)
    def lamp(o, c, r, q='z', on='#fffdf2', rim=1.28): # round in space, whatever way the skin faces: c = (s, z) or (s, y)
        e = np.abs(o.s - c[0]) + np.abs((o.y if q == 'y' else o.z) - c[1]) + 9 * o.belly + 9 * (o.y < .02) + 9 * (o.z < 1.2); i = np.unravel_index(np.argmin(e), e.shape); d = np.sqrt((o.s - o.s[i]) ** 2 + (o.y - o.y[i]) ** 2 + (o.zs - o.zs[i]) ** 2); o.put(o.edge(d - r * rim), '#30363b', .25); o.put(o.edge(d - r), on, .12, 1); o.put(o.edge(d - r * .35, .02) * .6, '#dfeaf5', .1)
    def under(o, col, mouth=0): # the belly, darker towards the back where hardly any light gets; mouth: half width of the dark opening under the hood
        c = hx(col); o.put(o.belly * 1., c, .5); o.put(o.belly * sst((o.s - .7) / 2), '#33383c', .9)
        if mouth: o.put(o.edge(np.maximum(o.y - mouth * (1 - np.clip((o.z - .3) / .3, 0, 1) ** 2), np.maximum(o.z - .56, o.s - 2.2)), .008), '#121416', .85)
    def done(o, ao=None):
        fade = sst((o.s - o.n.N * .72) / (o.n.N * .24)); v = np.clip((.95 + o.n.HB - o.zs) / o.n.HB, 0, 1); sh = (np.interp(v, [0, .12, .5, .86, 1], [-.10, .06, 0, -.10, -.22]) * fade)[..., None] # the soft light and shade of the car bodies, fading out along the nose
        A = np.where(sh < 0, o.RGB * (1 + sh), o.RGB + (1 - o.RGB) * np.maximum(sh, 0)); A = A if ao is None else A * ao[..., None]; A[-28:, int(TW * Q * .84):int(TW * Q * .88)] = hx('#16191c'); o.RO[-28:, int(TW * Q * .84):int(TW * Q * .88)] = .6
        dn = lambda A: A.reshape(TH, Q, TW, Q, -1).mean((1, 3)).squeeze(); im = lambda A: Image.fromarray((np.clip(dn(A), 0, 1) * 255 + .5).astype('uint8')); half = lambda A: im(A).resize((TW // 2, TH // 2), Image.LANCZOS); return im(A), half(o.EM), half(o.RO)
def make(out, key, nose, paints, arms, pic=True): # writes key.glb and, for each paint, three pictures
    bpy.ops.wm.read_factory_settings(use_empty=True); obs = {}
    for name, lv in (('near', 1), ('far', 0)):
        n = 2 ** lv; ob = obs[name] = nose.build(name, lv); seen = nose.where(ob, n); C = (NC - 1) * n + 1; R = np.array([nose.ring(j * 44 // (C - 1)) for j in range(C)]); me = ob.data; i0 = n
        for v, (i, j) in seen.items(): # the last ring sits exactly on the car body's own corners, so the seam is watertight
            c = me.vertices[v].co; sg = 1 if c.y >= 0 else -1
            if i <= i0 + n * 1.5: f = max(0, 1 - (i - i0) / (n * 1.5)); f = f * f * (3 - 2 * f); c.y = c.y * (1 - f) + sg * R[j][0] * f; c.z = c.z * (1 - f) + R[j][1] * f
            if i == i0: c.x = HALF - nose.N
        if name == 'near':
            G = nose.grid(ob, n)
            if pic:
                ao = None if os.environ.get('FAST') else nose.ao(ob); P0 = Paint(nose, G, n)
                for pk, fn in paints.items():
                    P = Paint.__new__(Paint); P.__dict__.update(P0.__dict__); fn(P); a, b, c = P.done(ao); a.save(f'{out}/{pk}.webp', quality=90, method=6); b.save(f'{out}/{pk}-lamp.webp', quality=80, method=6); c.save(f'{out}/{pk}-rough.webp', quality=88, method=6)
            W = nose.wipers(G, arms)
        bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[v] for v, (i, j) in seen.items() if i < i0], context='VERTS'); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
    for x in bpy.data.objects: x.select_set(x in (*obs.values(), W))
    bpy.ops.export_scene.gltf(filepath=f'{out}/{key}.glb', export_format='GLB', use_selection=True, export_materials='NONE', export_yup=True, export_animations=False)
    print(key, {k: len(v.data.polygons) for k, v in obs.items()}, 'wipers', len(W.data.polygons), {f: os.path.getsize(f'{out}/{f}') // 1024 for f in [key + '.glb'] + [k + '.webp' for k in paints]})
