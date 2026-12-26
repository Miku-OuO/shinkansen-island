# Blender side: meshes from sampled surfaces, cloth simulation for the covers, plastic parts, light baked with Cycles.
import bpy, bmesh, numpy as np, math
from mathutils import Vector
B = lambda P: np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1)     # seat axes -> Blender (z up)
S = lambda P: np.stack([P[..., 0], P[..., 2], -P[..., 1]], -1)     # and back
def clear(): bpy.ops.wm.read_factory_settings(use_empty=True)
def mesh(name, P, F, uv=None, uv2=None, smooth=True, mat=None):
    """P (n,3) in seat axes, F faces, uv per vertex"""
    m = bpy.data.meshes.new(name); m.from_pydata(B(np.asarray(P, float)).tolist(), [], [list(map(int, f)) for f in F]); m.update()
    for nm, u in (('L', uv), ('T', uv2)):
        if u is not None:
            l = m.uv_layers.new(name=nm); idx = np.empty(len(m.loops), int); m.loops.foreach_get('vertex_index', idx); l.data.foreach_set('uv', np.asarray(u, 'f4')[idx].ravel())
    if smooth: m.polygons.foreach_set('use_smooth', [True] * len(m.polygons))
    o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o)
    if mat: m.materials.append(mat)
    return o
def grid(n, m, flip=False, close=False):
    F = []
    for i in range(n - 1 if not close else n):
        for j in range(m - 1):
            a, b, c, d = i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + j + 1, i * m + j + 1; F.append((a, d, c, b) if flip else (a, b, c, d))
    return F
def verts(o): n = len(o.data.vertices); a = np.empty(n * 3, 'f4'); o.data.vertices.foreach_get('co', a); return S(a.reshape(-1, 3).astype(float))
def evalverts(o): e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); a = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', a); e.to_mesh_clear(); return S(a.reshape(-1, 3).astype(float))
def setverts(o, P): o.data.vertices.foreach_set('co', B(P).astype('f4').ravel()); o.data.update()
def collider(o, out=.001, fr=8):
    md = o.modifiers.new('c', 'COLLISION'); o.collision.thickness_outer = out; o.collision.thickness_inner = .02; o.collision.cloth_friction = fr
def cloth(o, frames, pin=None, stiff=15, bend=.4, shrink=0, grav=1, dist=.0015, press=0, mass=.3, selfc=False, damp=5, q=8):
    md = o.modifiers.new('cl', 'CLOTH'); s, c = md.settings, md.collision_settings; s.quality = q; s.mass = mass; s.tension_stiffness = s.compression_stiffness = stiff; s.shear_stiffness = stiff * .5; s.bending_stiffness = bend; s.tension_damping = s.compression_damping = damp; s.bending_damping = .5; s.air_damping = 2
    s.shrink_min = shrink; s.effector_weights.gravity = grav; c.distance_min = dist; c.collision_quality = 4; c.use_self_collision = selfc; c.self_distance_min = .002
    if press: s.use_pressure = True; s.uniform_pressure_force = press
    if pin is not None: g = o.vertex_groups.new(name='pin'); [g.add([int(i)], float(w), 'REPLACE') for i, w in enumerate(pin) if w > 0]; s.vertex_group_mass = 'pin'
    sc = bpy.context.scene; sc.frame_start = 1; sc.frame_end = frames; md.point_cache.frame_start = 1; md.point_cache.frame_end = frames
    for f in range(1, frames + 1): sc.frame_set(f)
    P = evalverts(o); o.modifiers.remove(md); return P
def principled(name, col, rough=.8, img=None, uv='T', vcol=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; p = n['Principled BSDF']; c = [((v / 255) / 12.92 if v / 255 <= .04045 else ((v / 255 + .055) / 1.055) ** 2.4) for v in ((col >> 16) & 255, (col >> 8) & 255, col & 255)]
    p.inputs['Base Color'].default_value = (*c, 1); p.inputs['Roughness'].default_value = rough
    if img: t = n.new('ShaderNodeTexImage'); t.image = img; u = n.new('ShaderNodeUVMap'); u.uv_map = uv; l.new(u.outputs[0], t.inputs[0]); l.new(t.outputs[0], p.inputs['Base Color'])
    return m
def outline(name, pts, d, bev=.006, seg=2, mat=None, cyclic=True, at=(0, 0, 0)):
    """a flat outline (x, y) with thickness d across the seat and rounded edges"""
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = max(1e-5, d / 2 - bev); c.bevel_depth = bev; c.bevel_resolution = seg; c.offset = -bev; s = c.splines.new('POLY'); s.points.add(len(pts) - 1); s.use_cyclic_u = cyclic
    for q, p in zip(s.points, pts): q.co = (p[0], p[1], 0, 1)
    o = bpy.data.objects.new(name, c); bpy.context.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    a = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', a); a = a.reshape(-1, 3); P = np.stack([a[:, 0] + at[0], a[:, 1] + at[1], a[:, 2] + at[2]], -1); F = [list(p.vertices) for p in me.polygons]; bpy.data.meshes.remove(me); return P, F
def spline(pts, n=6, closed=True):
    """smooth curve through points; a point with a third number is a corner that stays (n steps between points)"""
    p = [np.array(q[:2], float) for q in pts]; N = len(p); o = []
    for i in range(N if closed else N - 1):
        a, b, c, d = p[(i - 1) % N], p[i], p[(i + 1) % N], p[(i + 2) % N]
        if not closed: a = p[max(0, i - 1)]; d = p[min(N - 1, i + 2)]
        if len(pts[i]) > 2: a = b - (c - b)
        if len(pts[(i + 1) % N]) > 2: d = c + (c - b)
        for k in range(n): t = k / n; o.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    if not closed: o.append(tuple(p[-1]))
    return o
def render_setup(w, h, spp, cpu=True):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = spp; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = w, h; s.view_settings.view_transform = 'Standard'; s.cycles.max_bounces = 5; return s
def camera(pos, look, fov): # seat axes
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(o); p = Vector(B(np.array(pos, float))); q = Vector(B(np.array(look, float))); o.location = p; o.rotation_euler = (q - p).to_track_quat('-Z', 'Y').to_euler(); c.angle = math.radians(fov); c.clip_start = .02; bpy.context.scene.camera = o; return o
def light_box(name, size, pos, strength, col=(1, 1, 1)):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; n.clear(); e = n.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = strength; o = n.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(e.outputs[0], o.inputs[0]); return box(name, size, pos, m)
def box(name, size, pos, mat):
    x, y, z = [v / 2 for v in size]; P = np.array([[sx * x, sy * y, sz * z] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]) + np.array(pos); return mesh(name, P, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], smooth=False, mat=mat)
def car(zA):
    """the light of a car: two bright lines along the ceiling, pale walls and ceiling, a dark floor; zA: where the aisle's middle is"""
    wl, fl = principled('wall', 0xd9d4c8), principled('floor', 0x6b5d4e); WI = 1.53
    for s in (-1, 1): box('w', (9, 2.4, .04), (0, 1.2, zA + s * WI), wl) if 1 else 0
    box('cl', (9, .04, 3.1), (0, 2.34, zA), wl); box('fl', (9, .04, 3.1), (0, -.02, zA), fl); [box('rk', (9, .06, .42), (0, 1.86, zA + s * 1.32), wl) for s in (-1, 1)]
    for s in (-1, 1): light_box('lt', (9, .02, .10), (0, 2.28, zA + s * .55), 14, (1, .97, .92))
    for s in (-1, 1):
        for k in range(-4, 5): light_box('win', (.62, .7, .01), (k * 1.04 + .08, 1.27, zA + s * (WI - .03)), 2.2, (.92, .96, 1))
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = .25
def denoise(L):
    """Blender's own denoiser on a picture of one channel"""
    h, w = L.shape; s = bpy.data.scenes.new('dn'); im = bpy.data.images.new('n', w, h, float_buffer=True, is_data=True); px = np.ones((h, w, 4), 'f4'); px[..., :3] = L[..., None]; im.pixels.foreach_set(px.ravel()); im.update(); im.pack()
    t = bpy.data.node_groups.new('c', 'CompositorNodeTree'); s.compositing_node_group = t; i = t.nodes.new('CompositorNodeImage'); i.image = im; d = t.nodes.new('CompositorNodeDenoise'); t.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); o = t.nodes.new('NodeGroupOutput'); t.links.new(i.outputs[0], d.inputs[0]); t.links.new(d.outputs[0], o.inputs[0])
    c = bpy.data.objects.new('cc', bpy.data.cameras.new('cc')); s.collection.objects.link(c); s.camera = c; r = s.render; r.engine = 'CYCLES'; s.cycles.samples = 1; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100; r.use_compositing = True; r.compositor_device = 'CPU'; s.view_settings.view_transform = 'Raw'; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '32'; r.filepath = '/tmp/_dn.exr'
    bpy.ops.render.render(write_still=True, scene=s.name); q = np.empty(w * h * 4, 'f4'); bpy.data.images.load('/tmp/_dn.exr', check_existing=False).pixels.foreach_get(q); return q.reshape(h, w, 4)[..., 0].astype(float)
def slab(pts, d, back=True):
    """a flat outline with thickness and square edges; back=False leaves out the face nobody sees"""
    n = len(pts); a = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)); pts = pts if a > 0 else pts[::-1]
    P = [(x, y, d / 2) for x, y in pts] + [(x, y, -d / 2) for x, y in pts]; F = [tuple(range(n))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    return np.array(P), F + ([tuple(range(2 * n - 1, n - 1, -1))] if back else [])
