# The track seen from straight above, made in Blender: ballast with concrete sleepers, three kinds of track slab, and the deck beside the track.
#   python tiles.py OUTDIR [SAMPLES] [names..]     needs bpy 5.3, numpy, pillow
# Every picture is 4.6 m across (the track in the middle, except deck) and one whole pattern along: 8 sleepers (25 m / 43 * 8) or one 5 m slab.
# name.webp is colour times shade, name_n.webp which way the surface leans (across, along). kit.json: the fastenings as small models for near the camera
# Sizes: slab 4.93 x 2.34 x .19 m on 5 m, round stopper 40 cm; sleeper 2.4 m, .581 m apart; 8 or 7 fastenings a side on a slab. After photos and
# published figures (README); colours, clip shapes and dirt by eye
import bpy, bmesh, sys, os, json, math, numpy as np
from mathutils import Vector
from PIL import Image
OUT = sys.argv[1]; SPP = int(sys.argv[2]) if len(sys.argv) > 2 else 24; ONLY = sys.argv[3:]
W = 4.6; RAIL = .75; SP = 25 / 43; SS = 2048; R = np.random.RandomState(26)
def lin(c): c = np.asarray(c, float) / 255; return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def clear(): bpy.ops.wm.read_factory_settings(use_empty=True)

# ---------- meshes ----------
def add(P, F, C=None, name='m', mat=None, smooth=False): # C: colour of each corner point
    d = bpy.data.meshes.new(name); d.from_pydata([tuple(p) for p in P], [], F); d.update()
    if C is not None: a = d.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[C, np.ones(len(C))].astype('f4').ravel())
    if mat: d.materials.append(mat)
    o = bpy.data.objects.new(name, d); bpy.context.collection.objects.link(o)
    if smooth: d.shade_smooth()
    return o
def box(c, s, col, top=1.0, r=0): # centre of the foot, size; top: how much of the foot the top keeps; r: turned about z
    x, y, z = c; a, b, h = s[0] / 2, s[1] / 2, s[2]; q = [(-a, -b), (a, -b), (a, b), (-a, b)]; cs, sn = math.cos(r), math.sin(r)
    P = [(x + (u * cs - v * sn) * k, y + (u * sn + v * cs) * k, z + e) for e, k in ((0, 1), (h, top)) for u, v in q]
    return P, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], [col] * 8
def prism(c, rad, h, n, col, top=1.0, a0=0):
    P = [(c[0] + math.cos(a0 + i / n * 2 * math.pi) * rad * k, c[1] + math.sin(a0 + i / n * 2 * math.pi) * rad * k, c[2] + e) for e, k in ((0, 1), (h, top)) for i in range(n)]
    return P, [tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], [col] * (2 * n)
def leaf(x0, x1, y, w, z, col, t=.012, n=4): # a spring clip: a bent plate from the bolt side (x0) onto the rail's foot (x1); z: heights along it
    P, F, C = [], [], []
    for i in range(n + 1): u = i / n; x = x0 + (x1 - x0) * u; h = float(np.interp(u, np.linspace(0, 1, len(z)), z)); P += [(x, y - w / 2, h), (x, y + w / 2, h), (x, y + w / 2, h - t), (x, y - w / 2, h - t)]; C += [col] * 4
    for i in range(n): a, b = i * 4, i * 4 + 4; q = [(a, b, b + 1, a + 1), (a + 1, b + 1, b + 2, a + 2), (a + 3, b + 3, b, a)]; F += [f if x1 > x0 else f[::-1] for f in q]
    e = [(0, 1, 2, 3), (n * 4 + 3, n * 4 + 2, n * 4 + 1, n * 4)]; F += e if x1 > x0 else [f[::-1] for f in e]; return P, F, C
def many(L):
    P, F, C = [], [], []
    for p, f, c in L: o = len(P); P += list(p); F += [tuple(o + i for i in q) for q in f]; C += list(c)
    return P, F, C
def moved(m, x, y, z, flip=False): P, F, C = m; return [(x + (-p[0] if flip else p[0]), y + p[1], z + p[2]) for p in P], [f[::-1] for f in F] if flip else F, C

STEEL, BOLT, PAD, RUST = lin((66, 63, 61)), lin((128, 124, 118)), lin((164, 112, 52)), lin((104, 70, 48))
# one rail's fastening on a slab, from its foot at z = 0 (top of the slab); the rail's foot is .145 wide and lies at .04
def fast_slab():
    L = [box((0, 0, 0), (.40, .20, .006), PAD), box((0, 0, .006), (.385, .185, .022), STEEL, .985)]
    for s in (1, -1):
        L += [box((s * .100, 0, .028), (.040, .15, .024), STEEL * .85), leaf(s * .148, s * .058, 0, .074, [.056, .070, .066, .058], STEEL * 1.25), prism((s * .108, 0, .066), .019, .020, 6, BOLT), prism((s * .108, 0, .064), .027, .004, 10, BOLT * .8)]
        for y in (.055 * s,): L += [prism((s * .162, y, .028), .026, .005, 10, BOLT * .75), prism((s * .162, y, .033), .018, .020, 6, BOLT), prism((s * .162, y, .053), .011, .010, 6, BOLT * .9)]
    return many(L)
# the same on a sleeper: a spring clip and its bolt on each side, a shoulder of steel behind it
def fast_sleeper():
    L = [box((0, 0, 0), (.30, .15, .008), STEEL * .8)]
    for s in (1, -1): L += [box((s * .115, 0, .004), (.055, .13, .026), RUST), leaf(s * .150, s * .056, 0, .082, [.030, .052, .050, .034], STEEL * 1.15), prism((s * .108, 0, .048), .026, .005, 10, BOLT * .7), prism((s * .108, 0, .053), .018, .022, 6, BOLT), prism((s * .108, 0, .075), .010, .012, 6, BOLT * .9)]
    return many(L)

# ---------- surfaces: colour as light of its own, so one picture is the plain colour, one the shade, one the slope ----------
def nodes(m): m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); o = n.new('ShaderNodeOutputMaterial'); return n, l, o
def noise(n, l, scale, detail=3, rough=.6, stretch=(1, 1, 1), L=5.0, ramp=(.35, .65)): # repeats along y after L: noise read round a circle
    g = n.new('ShaderNodeNewGeometry'); s = n.new('ShaderNodeSeparateXYZ'); l.new(g.outputs['Position'], s.inputs[0]); k = 2 * math.pi / L
    def mth(op, a, b=None): q = n.new('ShaderNodeMath'); q.operation = op; [l.new(v, q.inputs[i]) if hasattr(v, 'links') else setattr(q.inputs[i], 'default_value', v) for i, v in enumerate((a, b)) if v is not None]; return q.outputs[0]
    a = mth('MULTIPLY', s.outputs[1], k); r = L / 2 / math.pi * stretch[1]; c = n.new('ShaderNodeCombineXYZ'); l.new(mth('MULTIPLY', s.outputs[0], stretch[0]), c.inputs[0]); l.new(mth('MULTIPLY', mth('COSINE', a), r), c.inputs[1]); l.new(mth('ADD', mth('MULTIPLY', mth('SINE', a), r), mth('MULTIPLY', s.outputs[2], 1.7)), c.inputs[2])
    t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = detail; t.inputs['Roughness'].default_value = rough; l.new(c.outputs[0], t.inputs['Vector']); p = n.new('ShaderNodeMapRange'); p.inputs[1].default_value, p.inputs[2].default_value = ramp; l.new(t.outputs[0], p.inputs[0]); return p.outputs[0], mth, s
def mix(n, l, f, a, b, mode='MIX'):
    q = n.new('ShaderNodeMix'); q.data_type = 'RGBA'; q.blend_type = mode
    for i, v in ((0, f), (6, a), (7, b)):
        if hasattr(v, 'links'): l.new(v, q.inputs[i])
        elif i: q.inputs[i].default_value = (*v, 1)
        else: q.inputs[i].default_value = v
    return q.outputs[2]
def concrete(base, L, dirt=.5, rust=.5, name='con'):
    m = bpy.data.materials.new(name); n, l, o = nodes(m); b = lin(base); a, mth, s = noise(n, l, 2.2, 4, .6, L=L); c = mix(n, l, a, b * .80, b * 1.12); a, _, _ = noise(n, l, 38, 3, .7, L=L, ramp=(.3, .7)); c = mix(n, l, a, c, mix(n, l, 1, c, (.82, .81, .79), 'MULTIPLY'))
    a, _, _ = noise(n, l, 5, 3, .6, (3.4, .16, 1), L, (.45, .85)); c = mix(n, l, mth('MULTIPLY', a, dirt), c, lin((96, 90, 80))) # long streaks of brake dust and oil
    if rust: # brown along both rails, worn off with the distance
        d = mth('ABSOLUTE', mth('SUBTRACT', mth('ABSOLUTE', s.outputs[0]), RAIL)); k = mth('MAXIMUM', mth('SUBTRACT', 1, mth('DIVIDE', d, .42)), 0); a, _, _ = noise(n, l, 7, 4, .7, (1.4, .5, 1), L, (.3, .75)); c = mix(n, l, mth('MULTIPLY', mth('MULTIPLY', k, mth('ADD', mth('MULTIPLY', a, .7), .3)), rust), c, lin((124, 88, 60)))
    e = n.new('ShaderNodeEmission'); l.new(c, e.inputs[0]); l.new(e.outputs[0], o.inputs[0]); return m
def painted(name='pt'): m = bpy.data.materials.new(name); n, l, o = nodes(m); a = n.new('ShaderNodeVertexColor'); a.layer_name = 'c'; e = n.new('ShaderNodeEmission'); l.new(a.outputs[0], e.inputs[0]); l.new(e.outputs[0], o.inputs[0]); return m
def white(): m = bpy.data.materials.new('white'); n, l, o = nodes(m); d = n.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (.72, .72, .72, 1); l.new(d.outputs[0], o.inputs[0]); return m
def slope(L):
    m = bpy.data.materials.new('slope'); n, l, o = nodes(m); a, _, _ = noise(n, l, 90, 4, .75, L=L); b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .16; b.inputs['Distance'].default_value = .004; l.new(a, b.inputs['Height']); x = n.new('ShaderNodeVectorMath'); x.operation = 'MULTIPLY_ADD'; x.inputs[1].default_value = x.inputs[2].default_value = (.5, .5, .5); l.new(b.outputs[0], x.inputs[0]); e = n.new('ShaderNodeEmission'); l.new(x.outputs[0], e.inputs[0]); l.new(e.outputs[0], o.inputs[0]); return m

# ---------- pictures ----------
def shoot(name, L, hidden=()):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.render.resolution_x = SS; s.render.resolution_y = round(SS * L / W); s.render.resolution_percentage = 100; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_depth = '16'; s.render.image_settings.color_mode = 'RGB'; s.render.dither_intensity = 0
    s.cycles.pixel_filter_type = 'BOX'; s.cycles.filter_width = 1; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (1, 1, 1, 1)
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = max(W, L); o = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(o); o.location = (0, L / 2, 5); c.clip_end = 20; s.camera = o
    for h in hidden: h.visible_camera = False
    im = {}
    for k, ov, spp, light, vt in (('c', None, 6, 0, 'Raw'), ('a', white(), SPP, 1, 'Raw'), ('n', slope(L), 6, 0, 'Raw')):
        s.view_settings.view_transform = vt; s.view_layers[0].material_override = ov; s.cycles.samples = spp; s.cycles.use_denoising = bool(light); s.cycles.max_bounces = 3 if light else 0; bg.inputs[1].default_value = light; f = os.path.join(OUT, f'_{k}.png'); s.render.filepath = f; bpy.ops.render.render(write_still=True)
        i = bpy.data.images.load(f); i.colorspace_settings.name = 'Non-Color'; a = np.empty(i.size[0] * i.size[1] * 4, 'f4'); i.pixels.foreach_get(a); im[k] = a.reshape(i.size[1], i.size[0], 4)[..., :3]; os.remove(f)
    return im # the first row is y = 0
def shrink(a, h, w): # by area, so nothing flickers in; rows wrap by themselves
    a = a.reshape(a.shape[0], w, a.shape[1] // w, -1).mean(2); H = a.shape[0]; e = np.linspace(0, H, h + 1); c = np.concatenate([np.zeros((1, *a.shape[1:])), np.cumsum(a, 0)]); g = lambda t: c[np.floor(t).astype(int)] + (c[np.minimum(np.floor(t).astype(int) + 1, H)] - c[np.floor(t).astype(int)]) * (t % 1)[:, None, None]; return (g(e[1:]) - g(e[:-1])) * h / H
def save(name, im, T=1024, gain=1.0):
    shade = np.clip(im['a'].mean(2, keepdims=True) / .72, 0, 1.1); col = im['c'] * (.12 + .88 * shade) * gain; c = shrink(col, T, T); n = shrink(im['n'], T, T)
    srgb = np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055); Image.fromarray((np.clip(srgb, 0, 1) * 255 + .5).astype('uint8')).save(f'{OUT}/{name}.webp', quality=88, method=6)
    q = np.dstack([n[..., 0], n[..., 1], n[..., 2]]); Image.fromarray((np.clip(q, 0, 1) * 255 + .5).astype('uint8')).save(f'{OUT}/{name}_n.webp', quality=90, method=6); print(name, 'mean', (c.mean((0, 1)) * 1000).round(), flush=True)

# ---------- the track ----------
def rails(L, z): return [add(*box((s * RAIL, L / 2, z), (.145, L + 2, .02), STEEL)[:2], name='rail') for s in (1, -1)] + [add(*box((s * RAIL, L / 2, z + .02), (.066, L + 2, .154), STEEL)[:2], name='rail') for s in (1, -1)]
def ballast():
    clear(); L = SP * 8; pt = painted(); con = concrete((160, 153, 141), L, .35, .9); P, F = [], []
    # sleepers: 2.4 m, broader and higher under the rails than in the middle
    xs = [-1.2, -1.17, -.95, -.55, -.38, .38, .55, .95, 1.17, 1.2]; tw = [.150, .165, .185, .185, .165, .165, .185, .185, .165, .150]; tz = [-.03, 0, .0, .0, -.022, -.022, .0, .0, 0, -.03]
    for k in range(-1, 9):
        y = (k + .5) * SP; o = len(P)
        for x, w, z in zip(xs, tw, tz): P += [(x, y - w / 2 - .055, -.19), (x, y - w / 2, z - .008), (x, y - w / 2 + .012, z), (x, y + w / 2 - .012, z), (x, y + w / 2, z - .008), (x, y + w / 2 + .055, -.19)]
        n = len(xs)
        for i in range(n - 1): F += [(o + i * 6 + j, o + i * 6 + 6 + j, o + i * 6 + 7 + j, o + i * 6 + 1 + j) for j in range(5)]
        F += [tuple(o + j for j in range(6)), tuple(o + (n - 1) * 6 + 5 - j for j in range(6))]
    add(P, F, mat=con, name='sleeper'); f = fast_sleeper(); add(*many([moved(f, s * RAIL, (k + .5) * SP, 0) for k in range(-1, 9) for s in (1, -1)]), mat=pt, name='fast')
    # crushed stone 20 to 60 mm: 60 hulls of a few points on a ball, strewn in layers, each stone its own colour
    H = []
    for i in range(60):
        b = bmesh.new(); q = R.randn(15, 3); q /= np.linalg.norm(q, axis=1)[:, None]; q *= (1, R.uniform(.62, .95), R.uniform(.5, .85)); [b.verts.new(p) for p in q]; bmesh.ops.convex_hull(b, input=b.verts); [b.verts.remove(v) for v in list(b.verts) if not v.link_faces]; bmesh.ops.triangulate(b, faces=b.faces); b.verts.index_update(); b.normal_update(); H.append((np.array([v.co[:] for v in b.verts]), np.array([[v.index for v in f.verts] for f in b.faces]))); b.free()
    def top(x, y): # the bed: level with the sleepers at the shoulders, a little lower between them, hollowed under the rails
        k = np.abs(((y / SP) % 1) - .5) * SP; ins = np.abs(x) < 1.2; h = np.where(ins, -.030 - .016 * np.exp(-((np.abs(x) - RAIL) / .16) ** 2), -.012); h = np.where((np.abs(x) > 1.2) & (np.abs(x) < 1.34), -.02, h); return h + .010 * np.sin(x * 5.1 + np.sin(y / L * 2 * np.pi * 2) * 2) * np.cos(y / L * 2 * np.pi * 3), k
    VP, VF, VC, off = [], [], [], 0
    for layer, (num, dz) in enumerate(((14000, -.060), (18000, -.040), (20000, -.022), (13000, -.008))):
        x = R.uniform(-2.36, 2.36, num); y = R.uniform(0, L, num); r = np.clip(R.gamma(9, .0027, num), .011, .036); h, k = top(x, y); on = (np.abs(x) < 1.215) & (k < .115 + r * .4); z = h + dz + R.uniform(-.010, .010, num); keep = ~on
        if layer == 3: few = on & (R.rand(num) < .012); z = np.where(few, .004 + r * .3, z); r = np.where(few, r * .62, r); keep = keep | few
        for i in np.flatnonzero(keep):
            a = R.randn(4); a /= np.linalg.norm(a); w_, x_, y_, z_ = a; M = np.array([[1 - 2 * (y_ * y_ + z_ * z_), 2 * (x_ * y_ - z_ * w_), 2 * (x_ * z_ + y_ * w_)], [2 * (x_ * y_ + z_ * w_), 1 - 2 * (x_ * x_ + z_ * z_), 2 * (y_ * z_ - x_ * w_)], [2 * (x_ * z_ - y_ * w_), 2 * (y_ * z_ + x_ * w_), 1 - 2 * (x_ * x_ + y_ * y_)]]); hp, hf = H[R.randint(60)]; q = hp @ M.T * r[i]
            v = R.uniform(.62, 1.28); g = R.rand(); base = np.array(lin((128, 124, 119)) if g < .55 else lin((139, 128, 114)) if g < .85 else lin((108, 110, 113))); near = max(0, 1 - abs(abs(x[i]) - RAIL) / .62); br = (.18 + .62 * near) * R.uniform(.5, 1); c = (base * (1 - br) + np.array(lin((122, 92, 68))) * br) * v
            for wy in ((0,) if .07 < y[i] < L - .07 else (0, L if y[i] < L / 2 else -L)): VP.append(q + (x[i], y[i] + wy, z[i])); VF.append(hf + off); VC.append(np.repeat(c[None], len(q), 0)); off += len(q)
    P, F, C = np.concatenate(VP), np.concatenate(VF), np.concatenate(VC); d = bpy.data.meshes.new('stone'); d.vertices.add(len(P)); d.vertices.foreach_set('co', P.astype('f4').ravel()); d.loops.add(len(F) * 3); d.loops.foreach_set('vertex_index', F.astype('i4').ravel()); d.polygons.add(len(F)); d.polygons.foreach_set('loop_start', np.arange(0, len(F) * 3, 3, 'i4')); d.update(calc_edges=True); a = d.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[C, np.ones(len(C))].astype('f4').ravel()); d.materials.append(pt); o = bpy.data.objects.new('stone', d); bpy.context.collection.objects.link(o); print('stones', len(F), flush=True)
    add(*box((0, L / 2, -.4), (5, L + 1, .25), lin((98, 86, 74))), mat=pt, name='floor'); save('ballast', shoot('ballast', L, rails(L, .012)), gain=1.28)
def ring(c, r, a0, a1, n): return [(c[0] + r * math.cos(a0 + (a1 - a0) * i / n), c[1] + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
def plate(outer, holes, z0, z1, bev, mat, name='slab'): # a flat plate with rounded edges, its top at z1
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = (z1 - z0) / 2 - bev; cu.bevel_depth = bev; cu.bevel_resolution = 2; cu.offset = -bev
    for q in [outer, *holes]: s = cu.splines.new('POLY'); s.points.add(len(q) - 1); [setattr(s.points[i], 'co', (*p, 0, 1)) for i, p in enumerate(q)]; s.use_cyclic_u = True
    o = bpy.data.objects.new(name, cu); o.location.z = (z0 + z1) / 2; bpy.context.collection.objects.link(o); cu.materials.append(mat); return o
def rrect(x0, y0, x1, y1, r, n=8): p = math.pi / 2; return ring((x1 - r, y1 - r), r, 0, p, n) + ring((x0 + r, y1 - r), r, p, 2 * p, n) + ring((x0 + r, y0 + r), r, 2 * p, 3 * p, n) + ring((x1 - r, y0 + r), r, 3 * p, 4 * p, n)
def slabs(name, nf, hollow, col, dirt, rust):
    clear(); L = 5.; pt = painted(); con = concrete(col, L, dirt, rust); low = concrete(tuple(v * .9 for v in col), L, dirt * 1.3, 0, 'low'); f = fast_slab(); FS = []; a, l2, g, rn = 1.17, 4.93, .035, .235; cr = .13 if hollow else .05; p = math.pi / 2
    for k in (-1, 0, 1):
        y0, y1 = k * L + g, k * L + L - g; s0 = math.asin(g / rn) # the slab, round notches at both ends where the stoppers stand
        out = ring((a - cr, y1 - cr), cr, 0, p, 8) + ring((0, k * L + L), rn, -s0, -math.pi + s0, 24) + ring((-a + cr, y1 - cr), cr, p, 2 * p, 8) + ring((-a + cr, y0 + cr), cr, 2 * p, 3 * p, 8) + ring((0, k * L), rn, math.pi - s0, s0, 24) + ring((a - cr, y0 + cr), cr, 3 * p, 4 * p, 8)
        hole = [rrect(-.43, k * L + 1.02, .43, k * L + 3.98, .13)[::-1]] if hollow else []; plate(out, hole, -.19, 0, .012, con)
        for i in range(nf):
            for s in (1, -1): FS.append(moved(f, s * RAIL, k * L + (i + .5) * L / nf, 0))
        for i in range(4): FS += [prism((s * (.36 if hollow else .5), k * L + y, -.004), .032, .005, 12, lin((92, 88, 82))) for s in (1, -1) for y in ((.62, 4.38) if hollow else (.9, 4.1))] if not i else [] # plugged lifting holes
        add(*many([prism((0, k * L, -.19), .2, .19, 40, lin(col) * .95, .985)]), mat=con, name='stopper'); add(*many([prism((0, k * L, -.19), .222, .172, 40, lin((38, 37, 36)))]), mat=pt, name='rubber')
    add(*many(FS), mat=pt, name='fast'); add(*box((0, L / 2, -.40), (3.0, L * 3, .16), lin(col)), mat=low, name='base'); add(*box((0, L / 2, -.75), (6, L * 3, .32), lin(col)), mat=low, name='deck'); save(name, shoot(name, L, rails(L, .04)))
# beside the track, from the outside inward: 1.85 m of cable trough lids, its face (.3 m), 2 m of floor, .45 m plain concrete
def deck():
    clear(); L = 5.; pt = painted(); con = concrete((158, 157, 151), L, .45, 0); lid = concrete((170, 169, 163), L, .3, 0, 'lid'); X = lambda u: u - W / 2; P = []
    add(*box((X(1.0), L / 2, -.5), (2.0 + 1, L * 3, .45), lin((60, 60, 60))), mat=pt)
    for x0, x1 in ((-.5, .30), (.335, .80), (.835, 1.30)): # two rows of lids, each .5 m long with a slot to lift it by; the outer edge is solid
        for j in range(-1, 11): b = box((X((x0 + x1) / 2), (j + .5) * .5, -.05), (x1 - x0, .5 - .012, .05), lin((170, 169, 163)), .985); P.append(b)
    q = [P[i] for i in range(len(P)) if i >= 12]; add(*many(q), mat=lid); add(*box((X(-.1), L / 2, -.05), (.8, L * 3, .05), lin((165, 164, 160))), mat=con); add(*box((X(1.60), L / 2, -.05), (.53, L * 3, .05), lin((165, 164, 160))), mat=con)
    add(*many([prism((X(x), (j + .5) * .5 + d, -.012), .017, .013, 8, lin((52, 51, 50))) for x in (.57, 1.07) for j in range(-1, 11) for d in (-.17, .17)]), mat=pt)
    add(*box((X(3.3), L / 2, -.06), (3.0, L * 3, .055), lin((158, 157, 151))), mat=con) # face, floor and plain part lie flat here
    add(*many([box((X(3.15), j * L, -.012), (2.0, .018, .009), lin((58, 57, 55))) for j in (0, 1)] + [prism((X(2.45), L / 2, -.014), .055, .011, 20, lin((44, 44, 44)))]), mat=pt) # a joint across the floor and a drain
    save('deck', shoot('deck', L), gain=1.15)
JOBS = dict(ballast=ballast, slab8=lambda: slabs('slab8', 8, False, (156, 151, 141), .7, .75), slab7=lambda: slabs('slab7', 7, False, (174, 170, 161), .4, .4), frame=lambda: slabs('frame', 7, True, (177, 173, 164), .4, .45), deck=deck)
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for k, f in JOBS.items():
        if not ONLY or k in ONLY: f()
    if not ONLY or 'kit' in ONLY: # streak: every picture averaged along the track, what is left of it at speed; kit: the fastenings
        S = [np.asarray(Image.open(f'{OUT}/{k}.webp').convert('RGB')) for k in JOBS]; e = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 1e-9) ** (1 / 2.4) - .055); Image.fromarray(np.stack([e(lin(a).mean(0)) * 255 + .5 for a in S]).astype('uint8')).save(f'{OUT}/streak.png', optimize=True); print({k: lin(a).mean((0, 1)).round(3).tolist() for k, a in zip(JOBS, S)})
        K = {}
        for k, (P, F, C) in (('slab', fast_slab()), ('sleeper', fast_sleeper())): K[k] = dict(p=[round(float(v) * 1e4) for p in P for v in p], f=[[int(i) for i in q] for q in F], c=[round(min(1, float(v)) * 255) for c in C for v in c])
        json.dump(K, open(f'{OUT}/kit.json', 'w'), separators=(',', ':'))
