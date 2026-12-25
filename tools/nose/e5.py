# E5 lead car nose, modelled in Blender. Run: python e5.py OUTDIR   (needs the pip package bpy, numpy, pillow)
# Shape read off photos of the real train (blunt hood, cab bubble with sunken shoulders, white fenders); lengths and widths are the site's car body.
# x forward (site x), y sideways, z up; s = metres back from the tip. Rows of the cage run along the train, columns from the roof line (0) to the belly (11).
import bpy, sys, math, numpy as np
OUT = sys.argv[-1]; L = 24.5; HALF = L / 2; NOSE = 15.0
LV = {'near': 2, 'far': 1}
belly = lambda y, z, m: [(y, z), (0, m)]
S = [ # s, p0 .. p9 , (p10, p11)
 (16.2, [(0,4.6),(.75,4.59),(1.22,4.49),(1.46,4.28),(1.6,3.95),(1.665,3.5),(1.675,2.9),(1.675,2.3),(1.66,1.7),(1.56,1.18)], belly(1.25,.96,.95)),
 (15.0, [(0,4.6),(.75,4.59),(1.22,4.49),(1.46,4.28),(1.6,3.95),(1.665,3.5),(1.675,2.9),(1.675,2.3),(1.66,1.7),(1.56,1.18)], belly(1.25,.96,.95)),
 (13.8, [(0,4.59),(.73,4.57),(1.18,4.45),(1.43,4.2),(1.58,3.84),(1.655,3.4),(1.675,2.85),(1.675,2.26),(1.665,1.65),(1.6,1.0)], belly(1.4,.75,.8)),
 (12.6, [(0,4.54),(.68,4.51),(1.09,4.35),(1.35,4.06),(1.53,3.68),(1.64,3.25),(1.675,2.77),(1.68,2.2),(1.67,1.58),(1.62,.86)], belly(1.48,.5,.62)),
 (11.5, [(0,4.47),(.61,4.43),(.97,4.23),(1.23,3.88),(1.46,3.48),(1.61,3.08),(1.67,2.68),(1.685,2.15),(1.675,1.52),(1.63,.82)], belly(1.5,.46,.6)),
 (10.6, [(0,4.41),(.55,4.36),(.86,4.12),(1.09,3.7),(1.37,3.31),(1.57,2.96),(1.66,2.6),(1.685,2.1),(1.675,1.5),(1.63,.82)], belly(1.5,.46,.6)),
 (9.7,  [(0,4.32),(.52,4.26),(.81,3.95),(1.0,3.37),(1.29,3.02),(1.53,2.77),(1.65,2.5),(1.685,2.06),(1.675,1.48),(1.63,.82)], belly(1.5,.46,.6)),
 (8.9,  [(0,4.13),(.51,4.06),(.82,3.72),(1.0,3.14),(1.27,2.87),(1.5,2.65),(1.635,2.41),(1.685,2.02),(1.675,1.46),(1.63,.82)], belly(1.5,.46,.6)),
 (8.0,  [(0,3.76),(.52,3.69),(.85,3.4),(1.03,2.97),(1.26,2.75),(1.47,2.55),(1.61,2.32),(1.675,1.96),(1.672,1.43),(1.63,.81)], belly(1.5,.46,.6)),
 (7.1,  [(0,3.33),(.52,3.28),(.87,3.08),(1.07,2.83),(1.26,2.65),(1.45,2.45),(1.585,2.22),(1.66,1.86),(1.662,1.38),(1.61,.8)], belly(1.48,.46,.6)),
 (6.3,  [(0,3.08),(.5,3.04),(.84,2.91),(1.06,2.73),(1.23,2.54),(1.37,2.33),(1.49,2.08),(1.59,1.77),(1.605,1.32),(1.57,.79)], belly(1.45,.46,.6)),
 (5.5,  [(0,2.98),(.5,2.94),(.83,2.81),(1.05,2.64),(1.2,2.44),(1.31,2.22),(1.38,1.97),(1.385,1.67),(1.365,1.26),(1.42,.76)], belly(1.4,.46,.6)),
 (4.4,  [(0,2.89),(.49,2.85),(.82,2.72),(1.03,2.55),(1.17,2.35),(1.275,2.13),(1.34,1.88),(1.365,1.57),(1.31,1.17),(1.49,.7)], belly(1.43,.44,.6)),
 (3.2,  [(0,2.79),(.48,2.75),(.8,2.62),(1.0,2.44),(1.135,2.24),(1.235,2.03),(1.295,1.81),(1.305,1.5),(1.23,1.1),(1.48,.66)], belly(1.42,.43,.6)),
 (2.1,  [(0,2.67),(.46,2.63),(.76,2.49),(.945,2.31),(1.075,2.12),(1.165,1.94),(1.215,1.76),(1.21,1.45),(1.13,1.06),(1.4,.64)], belly(1.34,.43,.58)),
 (1.2,  [(0,2.5),(.42,2.46),(.69,2.32),(.86,2.15),(.975,1.99),(1.05,1.84),(1.09,1.69),(1.075,1.4),(1.0,1.03),(1.17,.66)], belly(1.1,.45,.56)),
 (.55,  [(0,2.29),(.36,2.25),(.59,2.13),(.735,1.99),(.83,1.86),(.89,1.74),(.915,1.62),(.895,1.36),(.83,1.04),(.84,.74)], belly(.8,.53,.54)),
 (.14,  [(0,2.04),(.27,2.01),(.44,1.92),(.55,1.82),(.62,1.73),(.66,1.64),(.67,1.55),(.65,1.36),(.6,1.1),(.56,.86)], belly(.5,.68,.64)),
 (-.07, [(0,1.79),(.13,1.78),(.21,1.74),(.27,1.69),(.3,1.65),(.32,1.6),(.325,1.55),(.315,1.42),(.29,1.27),(.26,1.13)], belly(.2,1.04,1.0)),
]
NC = 12
def ring_exact(k): # column k of 44 on the site's own car section (superellipse 4.2, 44 corners all round): even columns are its corners, odd ones lie halfway between
    def at(j):
        th = math.pi / 2 - j / 22 * math.pi; c, s = math.cos(th), math.sin(th); n = 2 / 4.2; lo = 1 - .06 * (-s) ** 3 if s < 0 else 1
        return np.array([1.675 * lo * abs(c) ** n if abs(c) > 1e-9 else 0, .95 + 1.825 + 1.825 * math.copysign(abs(s) ** (n * .6 if s < 0 else n), s)])
    return at(k // 2) if k % 2 == 0 else (at(k // 2) + at(k // 2 + 1)) / 2
_c = np.array([[(HALF - r[0], y, z) for y, z in r[1] + r[2]] for r in S]); _t = np.array([[(HALF + .1, 0, 1.7 - .55 * j / 11) for j in range(NC)]]); _c = np.concatenate([_c, _t])
_u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_c, axis=0), axis=2)[:, :9].mean(1))]); _u /= _u[-1] # texture axes follow real lengths, so the paint is equally sharp everywhere
_v = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_c, axis=1), axis=2)[1:12].mean(0))]); _v /= _v[-1]
def build(name, lv, ij=False):
    V, F, UV = [], [], []; rows = len(S)
    for s, a, b in S:
        for y, z in a + b: V.append((HALF - s, y, z))
    for j in range(NC): z0, z1 = S[-1][1][0][1], S[-1][2][1][1]; V.append((HALF + .14 - .075 * (2 * j / (NC - 1) - 1) ** 4, 0, z0 + (z1 - z0) * (.12 + .76 * j / (NC - 1)))) # the very tip: a short upright line on which both halves meet
    q = lambda i, j: i * NC + j
    for i in range(rows):
        for j in range(NC - 1): F.append((q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1))); UV.append([(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)])
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); ul = me.uv_layers.new(name='UVMap'); k = 0
    for f in UV:
        for i, j in f: ul.data[k].uv = (i / rows, 1 - j / (NC - 1)) if ij else (_u[i], 1 - _v[j]); k += 1
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    m = ob.modifiers.new('mirror', 'MIRROR'); m.use_axis = (False, True, False); m.use_clip = True; m.merge_threshold = .0005
    sd = ob.modifiers.new('subd', 'SUBSURF'); sd.levels = sd.render_levels = lv; sd.uv_smooth = 'NONE'; sd.use_limit_surface = True
    bpy.context.view_layer.objects.active = ob; dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg); nm = bpy.data.meshes.new_from_object(ev, depsgraph=dg)
    ob.modifiers.clear(); ob.data = nm; return ob
def grid(ob, n): # positions of one half (y >= 0) as rows x columns, from the UVs
    R, C = len(S) * n + 1, (NC - 1) * n + 1; ax = axes(n); G = np.full((R, C, 3), np.nan); me = ob.data; uv = me.uv_layers[0].data
    for p in me.polygons:
        for li in p.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            if v.y < -1e-5: continue
            u = uv[li].uv; i, j = np.interp(u[0], ax[0], np.arange(R)), np.interp(1 - u[1], ax[1], np.arange(C))
            if abs(i - round(i)) < .02 and abs(j - round(j)) < .02: G[round(i), round(j)] = v
    return G

# ---------- paint: one half of the nose, 2048 x 768, drawn at twice that size from the true position of every texel ----------
TW, TH, Q = 2048, 768, 2
def axes(n): # texture coordinate of each fine row and column
    r = np.arange(len(S) * n + 1) / n; c = np.arange((NC - 1) * n + 1) / n
    return np.interp(r, np.arange(len(S) + 1), _u), np.interp(c, np.arange(NC), _v)
def texels(G, n):
    U, V = axes(n); u = (np.arange(TW * Q) + .5) / (TW * Q); v = (np.arange(TH * Q) + .5) / (TH * Q)
    def ip(A, x, X): k = np.clip(np.searchsorted(X, x) - 1, 0, len(X) - 2); f = (x - X[k]) / (X[k + 1] - X[k]); return k, f
    i, f = ip(None, u, U); j, g = ip(None, v, V); a = G[i] * (1 - f)[:, None, None] + G[i + 1] * f[:, None, None]
    P = (a[:, j] * (1 - g)[None, :, None] + a[:, j + 1] * g[None, :, None]).transpose(1, 0, 2); return P, np.interp(v, _v, np.arange(NC)) # P[row = v][column = u]
sst = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
def paint(G, n, ao=None):
    P, col = texels(G, n); s = HALF - P[..., 0]; y = P[..., 1]; z = P[..., 2]; c = np.broadcast_to(col[:, None], s.shape)
    px = .0040 # metres of a (double) texel, for soft edges
    edge = lambda d, w=px: np.clip(.5 - d / (2 * w), 0, 1) # d < 0 inside
    line = lambda d, w: edge(np.abs(d) - w / 2)
    RGB = np.zeros(s.shape + (3,)); RO = np.zeros(s.shape); EM = np.zeros(s.shape)
    hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255
    def put(m, colr, ro=None, em=None):
        m = np.broadcast_to(m, s.shape); RGB[:] = RGB * (1 - m[..., None]) + (hx(colr) if isinstance(colr, str) else colr) * m[..., None]
        if ro is not None: RO[:] = RO * (1 - m) + ro * m
        if em is not None: EM[:] = EM * (1 - m) + em * m
    # green over white; the line drops along the shoulder, curls round the fender and runs level to the hood
    kn = np.array([(-1, 1.70), (0, 1.70), (1, 1.72), (2.5, 1.75), (4, 1.80), (5, 1.88), (5.7, 2.02), (6.4, 2.24), (7.3, 2.44), (8.6, 2.60), (10.5, 2.70), (12.5, 2.75), (15, 2.775), (17, 2.775)])
    f = np.linspace(-1, 17, 721); zb = np.interp(f, kn[:, 0], kn[:, 1]); 
    for _ in range(3): zb = np.convolve(np.pad(zb, 12, 'edge'), np.ones(25) / 25, 'valid')
    B = np.interp(s, f, zb); put(np.ones(s.shape), '#f1f2f0', .27); put(edge(B - z), '#0a9288', .2)
    w = .135 * sst((s - 5.9) / 5.5); put(edge(np.abs(z - B - w / 2) - w / 2) * (w > .004), '#e6489a', .22)
    # grey under-body, only where the car body has it too
    zg = 1.315 - .9 * sst((14.9 - s) / 3.2); put(edge(z - zg, .01), '#aeb5ba', .5)
    # seams of the panels over the wheels, crew door
    dk = np.array([.30, .32, .34])
    lo = (s > 5.9) * (s < 14.4); put(line(z - 1.44, .012) * lo * .55, dk)
    for a in (6.0, 6.9, 7.8, 8.7, 9.6, 10.6, 11.6, 12.6, 13.5, 14.4): put(line(s - a, .012) * (z < 1.44) * (z > .55) * .5, dk)
    for a, b, t, d in ((8.05, 8.45, 1.28, 1.08), (10.0, 10.5, 1.32, .98), (12.0, 12.4, 1.3, 1.02)): 
        r = np.maximum(np.abs(s - (a + b) / 2) - (b - a) / 2, np.abs(z - (t + d) / 2) - (t - d) / 2); put(line(r, .01) * .45, dk)
    d0, d1 = 13.55, 14.2; r = np.maximum(np.abs(s - (d0 + d1) / 2) - (d1 - d0) / 2, np.abs(z - 2.62) - 1.28); r = np.where(y > 1.2, r, 9); put(line(r, .016) * .75, dk)
    q = np.hypot(np.maximum(np.abs(s - 13.875) - .10, 0), np.maximum(np.abs(z - 3.42) - .22, 0)) - .07; q = np.where(y > 1.2, q, 9); put(edge(q - .02), '#20262b', .4); put(edge(q), '#111820', .08)
    put(line(np.where(y > 1.2, np.hypot(np.maximum(np.abs(s - 13.63), 0), np.maximum(np.abs(z - 2.35) - .16, 0)), 9), .03) * .7, '#8d9499')
    # hood over the coupler: an oval seam with an upright one in the middle
    sm = 1.62 - .62 * ((z - 2.0) / 1.0) ** 2 * (z < 2.0) - .1 * ((z - 2.0) / .7) ** 2 * (z > 2.0); h = np.maximum(s - sm, .93 - z) ; k = .3; h = np.where((s - sm > -k) & (.93 - z > -k), np.hypot(np.maximum(s - sm + k, 0), np.maximum(.93 - z + k, 0)) - k, h)
    put(line(h, .022), '#15191c', .7); put(line(y, .012) * (h < 0) * .75, '#20262a', .6)
    # dark mouth under the hood
    m = np.maximum(np.abs(y) - (.62 - .5 * (z - .45)), z - .70); put(edge(m, .008) * (s < 2.2), '#121416', .85); put(edge(y - 1.36, .02) * edge(z - .72, .02) * edge(3.0 - s, .02) * edge(s - 13, .02), '#33383c', .9)
    # windscreen: one black shape in (s, column), the glass inside it, a side pane behind the pillar
    from PIL import Image, ImageDraw, ImageFilter
    uu = lambda ss: np.interp(-ss, -(HALF - G[:, 8, 0]), axes(n)[0]) * TW * Q; vv = lambda cc: np.interp(cc, np.arange(NC), _v) * TH * Q
    def poly(pts, blur=0): # closed smooth outline through the points; the roof line (column 0) is its mirror axis
        A = np.array(pts, float); t = np.arange(len(A)); T = np.linspace(0, len(A) - 1, 400); pre = 2 * A[0] - A[1]; post = 2 * A[-1] - A[-2]; E = np.vstack([pre, A, post]); o = []
        for x in T: i = min(int(x), len(A) - 2); q = x - i; a, b, cc, d = E[i:i + 4]; o.append(.5 * (2 * b + (cc - a) * q + (2 * a - 5 * b + 4 * cc - d) * q * q + (3 * b - a - 3 * cc + d) * q ** 3))
        im = Image.new('L', (TW * Q, TH * Q)); ImageDraw.Draw(im).polygon([(float(uu(p[0])), float(vv(max(p[1], 0)))) for p in o] , fill=255)
        a = np.asarray(im.filter(ImageFilter.GaussianBlur(blur + .8)), float) / 255; a[:6] = a[6]; return a
    # (s, column) from the middle of the lower edge round to the middle of the upper edge
    frame = poly([(6.55, -.3), (6.55, 0), (6.6, .7), (6.78, 1.5), (7.15, 2.12), (7.8, 2.42), (8.6, 2.5), (9.4, 2.46), (10.05, 2.3), (10.2, 2.12), (9.9, 1.85), (9.45, 1.5), (9.22, 1.0), (9.15, .5), (9.13, 0), (9.13, -.3)])
    main = poly([(6.68, -.3), (6.68, 0), (6.73, .7), (6.9, 1.42), (7.25, 1.94), (7.8, 2.13), (8.35, 2.05), (8.72, 1.62), (8.86, 1.0), (8.9, .5), (8.9, 0), (8.9, -.3)])
    side = poly([(8.2, 2.3), (8.75, 2.38), (9.4, 2.34), (9.9, 2.2), (9.95, 2.1), (9.65, 1.95), (9.2, 1.82), (8.75, 2.0), (8.2, 2.3)])
    put(np.clip(poly([(6.5, -.3), (6.5, 0), (6.55, .72), (6.73, 1.55), (7.12, 2.18), (7.8, 2.49), (8.6, 2.57), (9.42, 2.53), (10.12, 2.36), (10.28, 2.12), (9.95, 1.8), (9.5, 1.45), (9.27, 1.0), (9.2, .5), (9.18, 0), (9.18, -.3)]) - frame, 0, 1) * .55, '#0a5c55')
    put(frame, '#0b0e11', .16)
    gl = np.clip((s - 6.7) / 2.2, 0, 1)[..., None]; put(main, hx('#2b3b45') * (1 - gl) + hx('#0d1318') * gl, .05); put(side, '#1a252c', .05)
    dash = np.clip(1 - np.abs(s - 6.98) / .16, 0, 1) * main * .5; put(dash, '#59646a')
    # four lamps in a row under the top edge of the glass
    for yc in (.14, .42):
        r = np.hypot((s - 8.62) * 1.0, (y - yc) / 1.05) + 9 * (z < 2.5); put(edge(r - .125), '#1b1f22', .3); put(edge(r - .10), '#fffdf2', .15, 1); put(edge(r - .03), '#e9f4ff', .1, 1)
    for yc in (.66,): r = np.hypot((s - 8.52), (y - yc)) + 9 * (z < 2.5); put(edge(r - .07), '#5a1014', .2)
    # the same soft light and shade as the car bodies, fading out along the nose
    fade = sst((s - 11.5) / 3); v = np.clip((4.6 - z) / 3.65, 0, 1); sh = np.interp(v, [0, .12, .5, .86, 1], [-.10, .06, 0, -.10, -.22]) * fade; pos = np.maximum(sh, 0)[..., None]; RGB[:] = np.where(sh[..., None] < 0, RGB * (1 + sh[..., None]), RGB + (1 - RGB) * pos)
    if ao is not None: RGB *= ao[..., None]
    dn = lambda A: A.reshape(TH, Q, TW, Q, -1).mean((1, 3)).squeeze(); im = lambda A: Image.fromarray((np.clip(dn(A), 0, 1) * 255 + .5).astype('uint8'))
    half = lambda A: im(A).resize((TW // 2, TH // 2), Image.LANCZOS); return im(RGB), half(EM), half(RO)

# ---------- soft shading in the hollows, baked by Cycles ----------
def bake_ao(ob):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 96; sc.cycles.use_denoising = False
    if sc.world is None: sc.world = bpy.data.worlds.new('w')
    sc.world.light_settings.distance = 1.6
    im = bpy.data.images.new('ao', 1024, 384, float_buffer=True); m = bpy.data.materials.new('ao'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t
    ob.data.materials.clear(); ob.data.materials.append(m); g = bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0)); fl = bpy.context.object
    for o in bpy.context.selected_objects: o.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob; bpy.ops.object.bake(type='AO', margin=8); a = np.array(im.pixels[:]).reshape(384, 1024, 4)[::-1, :, 0]; bpy.data.objects.remove(fl); ob.data.materials.clear()
    from PIL import Image, ImageFilter
    A = Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(2)).resize((TW * Q, TH * Q), Image.BICUBIC); return .45 + .55 * np.asarray(A, float) / 255
# ---------- wipers: thin arms standing off the glass ----------
def surf(G, n, s, c): # point on the skin at s metres from the tip and column c, and its outward direction
    def at(s, c): j = c * n; k = int(min(j, G.shape[1] - 2)); col = G[:, k] * (1 - j + k) + G[:, k + 1] * (j - k); S_ = HALF - col[:, 0]; return np.array([np.interp(-s, -S_, col[:, a]) for a in range(3)])
    p = at(s, c); a = at(s + .05, c) - p; b = at(s, c + .05) - p; q = np.cross(a, b); q /= np.linalg.norm(q); return p, q if q[2] > 0 else -q
def wipers(G, n):
    V, F = [], []
    for path, w, h in (([(6.6, 1.3, .03), (6.95, 1.42, .07), (7.5, 1.5, .06)], .035, .03), ([(6.98, 1.2, .035), (7.5, 1.5, .035), (8.15, 1.72, .035)], .022, .035)):
        for sd in (1, -1):
            b = len(V)
            pts = [surf(G, n, a, c) + (o,) for a, c, o in path]
            for i, (p, q, o) in enumerate(pts):
                t = pts[min(i + 1, len(pts) - 1)][0] - pts[max(i - 1, 0)][0]; t /= np.linalg.norm(t); r = np.cross(t, q)
                for u, k in ((-1, -1), (1, -1), (1, 1), (-1, 1)): v = p + q * (o + k * h / 2) + r * u * w / 2; V.append((v[0], v[1] * sd, v[2]))
            m = len(pts)
            for i in range(m - 1):
                for k in range(4): f = (b + i * 4 + k, b + i * 4 + (k + 1) % 4, b + i * 4 + 4 + (k + 1) % 4, b + i * 4 + 4 + k); F.append(f if sd < 0 else f[::-1])
            for e, i in ((0, 0), (1, m - 1)): f = tuple(b + i * 4 + k for k in range(4)); F.append(f if (e == 0) == (sd > 0) else f[::-1])
    me = bpy.data.meshes.new('wipers'); me.from_pydata(V, [], F); ul = me.uv_layers.new(name='UVMap'); bu = np.interp(10.9, np.arange(NC), _v); au = np.interp(-1.6, [-r[0] for r in S], _u[:-1])
    for d in ul.data: d.uv = (au, 1 - bu)
    me.validate(); ob = bpy.data.objects.new('wipers', me); bpy.context.collection.objects.link(ob); return ob
if __name__ == '__main__':
    import os; from PIL import Image
    bpy.ops.wm.read_factory_settings(use_empty=True); o = {}; tri = lambda ob: sum(len(p.vertices) - 2 for p in ob.data.polygons)
    for k, lv in LV.items():
        ob = o[k] = build(k, lv); G = grid(ob, 2 ** lv); n = 2 ** lv; C = G.shape[1]
        # the last ring sits exactly on the car body's own corners, so the seam is watertight
        R = np.array([ring_exact(j * 44 // (C - 1)) for j in range(C)]); me = ob.data; ax = axes(n)
        # cut everything behind s = 15 (the body of the site takes over there), keep the ring at 15
        i0 = n; seen = {}
        for p in me.polygons:
            for li in p.loop_indices: u = me.uv_layers[0].data[li].uv; seen[me.loops[li].vertex_index] = (int(round(np.interp(u[0], ax[0], np.arange(len(ax[0]))))), int(round(np.interp(1 - u[1], ax[1], np.arange(C)))))
        for v, (i, j) in seen.items():
            c = me.vertices[v].co; sg = 1 if c.y >= 0 else -1
            if i <= i0 + n * 1.5: f = max(0, 1 - (i - i0) / (n * 1.5)); f = f * f * (3 - 2 * f); c.y = c.y * (1 - f) + sg * R[j][0] * f; c.z = c.z * (1 - f) + R[j][1] * f
            if i == i0: c.x = HALF - NOSE
        if k == 'near': G = grid(ob, n); ao = bake_ao(ob); a, b, c = paint(G, n, ao); a.save(OUT + '/e5.webp', quality=90, method=6); b.save(OUT + '/e5-lamp.webp', quality=80, method=6); c.save(OUT + '/e5-rough.webp', quality=88, method=6); a.save('/tmp/c.png'); Image.merge('RGB', (b, c, b)).save('/tmp/m.png'); W = wipers(G, n)
        import bmesh; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[v] for v, (i, j) in seen.items() if i < i0], context='VERTS'); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
    print({k: tri(v) for k, v in o.items()}, 'wipers', tri(W))
    for x in bpy.data.objects: x.select_set(x in (*o.values(), W))
    bpy.ops.export_scene.gltf(filepath=OUT + '/e5.glb', export_format='GLB', use_selection=True, export_materials='NONE', export_yup=True, export_animations=False)
    bpy.ops.wm.save_as_mainfile(filepath='/tmp/e5.blend')
    for f in ('e5.glb', 'e5.webp', 'e5-lamp.webp', 'e5-rough.webp'): print(f, os.path.getsize(OUT + '/' + f) // 1024, 'KB')
