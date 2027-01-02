# The N700S driver's cab in Blender: shapes (parts.py, frame.py), light worked out with Cycles, one file for the page.
#   SER=E5 (E6, E7, E8; left out: N700S) before each: which cab
#   python cab.py OUT look [views]   quick pictures to hold beside the photos
#   python cab.py OUT                bake and write OUT/n700s.bin, n700sL.webp (light: r = daylight through the windows, g = the ceiling lamp, b = the screens' glow)
import sys, os, json, time, math, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.append(os.path.join(sys.path[0], '..', 'seat'))
import bpy, bmesh; from mathutils import Vector, geometry; from PIL import Image
from frame import *; import parts as parts_n; parts = __import__('parts_e') if JOG or PILL else parts_n; NAME = SER.lower(); from kit import mesh, clear, principled, outline, render_setup, camera, B, S, verts
OUT = sys.argv[1]; MODE = sys.argv[2] if len(sys.argv) > 2 else 'all'; T0 = time.time(); log = lambda *a: print('[%ds]' % (time.time() - T0), *a, flush=True); os.makedirs(OUT, exist_ok=True)
LAY = ['grain', 'paint', 'cloth', 'floor', 'metal', 'rubber', 'glow']; NOW = ['']; IN = [0]; PARTS = {}; DOOR = {}; OCC = {}; ROUGH = dict(glass=.12, grain=.62, paint=.42, cloth=.95, floor=.85, metal=.32, rubber=.8, glow=.5); MATS = {}; OBJ = []
lin = lambda c: [((v / 255) / 12.92 if v / 255 <= .04045 else ((v / 255 + .055) / 1.055) ** 2.4) for v in ((c >> 16) & 255, (c >> 8) & 255, c & 255)]
def mat(col, lay):
    k = (col, lay)
    if k in MATS: return MATS[k]
    r = ROUGH.get(lay, .5); m = principled('m%d' % len(MATS), 0x9a9a9a if lay.startswith('sheet') else col, r); p = m.node_tree.nodes['Principled BSDF']
    if lay == 'metal': p.inputs['Metallic'].default_value = .85 if MODE == 'look' else 0
    if lay == 'glow': m['glow'] = 1
    MATS[k] = m; return m
def warm(col, name, lay): # the 800: the N700's shapes in the 800's own colours (no photo, estimated after its saloon)
    R = [(col >> q) & 255 for q in (16, 8, 0)]; v = max(R); s = (v - min(R)) / max(1, v)
    if lay == 'cloth': return 0x8a332c if v > 70 else 0x5e231f
    if s > .16 or v < 34 or v > 205 or lay in ('metal', 'glow', 'rubber') or lay.startswith('sheet'): return col
    k = (1.20, 1.11, .99) if v > 105 else (1.06, .97, .88); g = sum(R) / 3; return sum(int(min(255, g * q)) << b for q, b in zip(k, (16, 8, 0)))
def add(name, a, col, lay, g='static', look=None, solid=0, d=1., keep=0, at=None, r=None):
    if SER == '800': col = warm(col, name, lay)
    P, f, uv = a; P = np.asarray(P, float)
    if r is not None: P = rot(P, *r)
    if at is not None: P = P + np.asarray(at)
    o = mesh(name, P, f, uv=uv, smooth=True, mat=mat(col, lay)); me = o.data
    if solid: bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    elif look is not None:
        me.update(); c = S(np.array([p.center for p in me.polygons], float)); n = S(np.array([p.normal for p in me.polygons], float)); w = np.array([p.area for p in me.polygons]); bad = ((np.asarray(look) - c) * n).sum(1) < 0
        bad = bad if keep else np.full(len(bad), (w * np.where(bad, 1, -1)).sum() > 0); bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); [bm.faces[i].normal_flip() for i in np.where(bad)[0]]; bm.to_mesh(me); bm.free()
    o['mv'] = NOW[0]; o['in'] = 2 if NOW[0][:2] in ('cd', 'hd', 'rl') else IN[0]; o['g'] = g; o['col'] = col; o['lay'] = lay; o['d'] = d; o['uv'] = int(uv is not None); OBJ.append(o); return o
def part(k='', p=None, r=0, push=None, door=None): # what follows belongs to the part k, which moves about p; r: how near a finger must come
    NOW[0] = k
    if k: PARTS[k] = ([float(v) for v in p], r, push)
    if door: DOOR[k] = door # [how wide, how high, which way the shut leaf runs from its hinge, how far it opens]
add.part = part
def inside(on): IN[0] = int(on) # what follows stands behind a cabinet door: its light is worked out with the doors off
add.inside = inside
def rb(name, w, h, d, r, x, y, z, col, lay, rx=0, ry=0, rz=0, g='static', d_=None, **k):  # a block with rounded edges
    dn = k.get('d', 1.); r = min(r, w * .49, h * .49, d * .49) if False else r; return _rb(name, w, h, d, r, x, y, z, col, lay, rx, ry, rz, g, dn)
def _rb(name, w, h, dz, r, x, y, z, col, lay, rx, ry, rz, g, dn):
    if isinstance(dz, tuple): dz = dz[0]
    r = min(r, w * .48, h * .48, dz * .48); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); [setattr(v, 'co', Vector((v.co.x * w, v.co.y * h, v.co.z * dz))) for v in bm.verts]; bmesh.ops.bevel(bm, geom=list(bm.edges), offset=r, segments=3 if r > .004 else 1, profile=.5, affect='EDGES'); P = np.array([v.co[:] for v in bm.verts]); bm.verts.index_update(); f = [tuple(v.index for v in q.verts) for q in bm.faces]; bm.free()
    return add(name, (rot(P, rx, ry, rz) + [x, y, z], f, None), col, lay, g, solid=1, d=dn)
def plate(pts, y0, y1, bev, seg):  # a flat piece given in plan, with round edges
    P, f = outline('p', [(x, -z) for x, z in pts], y1 - y0, bev, seg); return np.stack([P[:, 0], P[:, 2] + (y0 + y1) / 2, -P[:, 1]], -1), f, None
def cdt(g, H, gap):  # a flat net of points with holes cut along outlines
    from matplotlib.path import Path
    keep = np.ones(len(g), bool)
    for h in H: c = h.mean(0); keep &= ~Path(c + (h - c) * (1 + gap / np.linalg.norm(h - c, axis=1).mean())).contains_points(g)
    V = [Vector(p) for p in g[keep]]; E = []
    for h in H: n0 = len(V); V += [Vector(p) for p in h]; E += [(n0 + i, n0 + (i + 1) % len(h)) for i in range(len(h))]
    v, _, f, _, _, _ = geometry.delaunay_2d_cdt(V, E, [], 0, 1e-6); v = np.array([p[:] for p in v]); c = np.array([v[list(t)].mean(0) for t in f]); ok = ~np.any([Path(h).contains_points(c) for h in H], axis=0); return v, [t for t, k in zip(f, ok) if k]
clear()
# the block's third size and the light's fineness share a letter in parts.py: tell them apart by place
import inspect
def rb(name, w, h, dz, r, x, y, z, col, lay, rx=0, ry=0, rz=0, g='static', d=1.): return _rb(name, w, h, dz, r, x, y, z, col, lay, rx, ry, rz, g, d)
parts.build(add, rb, plate, cdt)
SEAT = (0, FLOOR, .2); FOLD = (1.08, FLOOR + .44, .38); AT = dict(static=(0, 0, 0), back=(0, 0, 0), door=(0, 0, 0), seat=SEAT, fold=FOLD)
for o in OBJ: a = AT[o['g']]; o.location = (a[0], -a[2], a[1])
bpy.context.view_layer.update(); log(len(OBJ), 'pieces', sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in OBJ), 'triangles')
# ---------- light ----------
def emit(name, P, f, st, col=(1, 1, 1)): m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; n.clear(); e = n.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = st; q = n.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(e.outputs[0], q.inputs[0]); o = mesh(name, P, f, mat=m); return o
LAMP = getattr(parts, 'LAMP', (93, .1))
def lights():
    L = {}
    a = bpy.data.lights.new('Lamp', 'AREA'); a.shape = 'RECTANGLE'; a.size = .24; a.size_y = .036; a.spread = math.radians(162); a.energy = 5; a.color = (1, .97, .92); o = bpy.data.objects.new('Lamp', a); bpy.context.collection.objects.link(o); L['lamp'] = o # it shines down only: the ceiling round it gets no glow but what the cab throws back
    q0, q1 = [Vector(B(np.asarray(shell(*LAMP, h), float).reshape(-1, 3))[0]) for h in (.030, .2)]; o.location = q0; o.rotation_euler = (q1 - q0).to_track_quat('-Z', 'Y').to_euler()
    for i, p in enumerate(getattr(parts, 'LAMP2', [])): o2 = bpy.data.objects.new('Lamp2', a.copy()); o2.data.size = .14; o2.data.size_y = .08; o2.data.energy = 3; bpy.context.collection.objects.link(o2); L['lamp%d' % (i + 2)] = o2; o2.location = Vector(B(np.asarray(p, float).reshape(-1, 3))[0]); o2.rotation_euler = (-.42, 0, 0)
    P, f = [], []
    for h in HOLES: n0 = len(P); q = F(np.array([h['s'] - h['w'] / 2, h['s'] + h['w'] / 2] * 2), np.array([h['y'] - h['h'] / 2] * 2 + [h['y'] + h['h'] / 2] * 2), -.030); P += list(q); f.append((n0, n0 + 1, n0 + 3, n0 + 2))
    L['scr'] = emit('Scr', np.array(P), f, 3., (.55, .8, 1)); return L
def sky(st): # daylight: bright above the horizon, the ground below it
    w = bpy.data.worlds.get('w') or bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; n = w.node_tree.nodes; l = w.node_tree.links; b = n['Background']; b.inputs[1].default_value = st
    if not n.get('ramp'): t = n.new('ShaderNodeTexCoord'); s = n.new('ShaderNodeSeparateXYZ'); r = n.new('ShaderNodeValToRGB'); r.name = 'ramp'; m = n.new('ShaderNodeMapRange'); m.inputs[1].default_value = -1; m.inputs[2].default_value = 1; l.new(t.outputs['Generated'], s.inputs[0]); l.new(s.outputs[2], m.inputs[0]); l.new(m.outputs[0], r.inputs[0]); l.new(r.outputs[0], b.inputs[0]); e = r.color_ramp.elements; e[0].position = .46; e[0].color = (.20, .19, .17, 1); e[1].position = .52; e[1].color = (1.15, 1.2, 1.25, 1); q = e.new(1.); q.color = (.62, .74, .95, 1)
def outside(): # the car's own shell keeps the sky out: only what comes through the windows counts
    pass
if MODE == 'look':
    L = lights(); night = 'n' in (sys.argv[4] if len(sys.argv) > 4 else ''); sky(.02 if night else 1.4); L['scr'].hide_render = False; L['lamp'].hide_render = not night and False
    for o in OBJ:
        if o['g'] == 'back' : pass
    if 'o' in (sys.argv[4] if len(sys.argv) > 4 else ''): # the cabinet doors off
        for o in OBJ: o.hide_render = o['in'] == 2
    s = render_setup(720, 540, 40); s.cycles.max_bounces = 4; s.view_settings.view_transform = 'AgX'; s.view_settings.exposure = 1.6
    V = dict(n=((0, 0, 0), (.45, .28, -1.0), 74), x=((.55, .55, .35), (1.0, -.52, -.70), 50), y=((1.0, .50, .30), (-1.2, -.75, -.35), 70), z=((.35, .5, .75), (-.9, -.55, .55), 80), k=((.15, .45, .10), (-.72, -.62, -.62), 50), v=((-.3, .5, .55), (1.1, -.45, .75), 80), e=((.62, .36, 1.02), (.0, -.42, -.62), 88), m=((.05, .1, .35), (-.80, -.60, .05), 70), i=((.45, .0, .25), (1.3, -.45, -.3), 70), j=((.1, -.35, .55), (.05, -.8, -.7), 80), o=((.25, -.25, -.15), (.33, .75, -.52), 74), w=((.25, -.15, -.45), (.45, -.55, 1.7), 76), f=((.75, .15, 1.35), (1.10, -.65, .4), 58), g=((-.15, .05, .30), (-.78, -.45, -.25), 60), b=((-.62, .30, .92), (.42, -.48, -.75), 78), a=((.30, .28, 1.55), (.22, -.32, -1.0), 84), d=((0, 0, 0), (0.02, -.40, -1.0), 80), r=((-.10, .22, .55), (1.45, -.62, .15), 78), l=((.62, .25, .35), (-.75, -.55, -.15), 74), s=((.85, .2, -.35), (0, -.5, .35), 62), h=((.95, .15, 1.05), (1.15, -.6, .1), 66), c=((.15, -.05, .15), (1.5, -.78, .15), 62), t=((.55, -.1, .80), (1.6, -.55, .86), 78), q=((-.55, -.5, .2), (-.98, -1.0, 1.4), 70), u=((1.0, -.25, -.2), (1.5, -.37, -.2), 34), p=((-.30, -.05, .50), (-.97, -.85, 1.40), 62))
    for k in (sys.argv[3] if len(sys.argv) > 3 else 'ba'):
        [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type == 'CAMERA']; camera(*V[k]); s.render.filepath = f'{OUT}/look_{k}.png'; bpy.ops.render.render(write_still=True); log('looked', k)
    sys.exit()

# ---------- bake ----------
SIZE = int(os.environ.get('SIZE', 2048)); SPP = int(os.environ.get('SPP', 48)); TR = dict(grain=.16, paint=1.0, cloth=.27, floor=.70, metal=.30, rubber=.25, glow=1.)
def loops(me, what, n, k, t='f4'): a = np.empty(len(k) * n, t); k.foreach_get(what, a); return a.reshape(-1, n) if n > 1 else a
area = 0
for o in OBJ:
    me = o.data; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    if not o['uv']:
        me.uv_layers.new(name='L'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0); bpy.ops.object.mode_set(mode='OBJECT')
    u = loops(me, 'uv', 2, me.uv_layers['L'].data); P = verts(o); T = u.copy()
    A3 = sum(p.area for p in me.polygons); A2 = 0
    for p in me.polygons: q = u[list(p.loop_indices)]; A2 += abs((q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]).sum()) / 2
    if not o['uv']: # the grain runs straight on over a block's faces: laid on from the side each looks to
        vi = loops(me, 'vertex_index', 1, me.loops, 'i4')
        for p in me.polygons: n = S(np.array([p.normal[:]]))[0]; a = int(np.argmax(np.abs(n))); i = list(p.loop_indices); T[i] = P[vi[i]][:, [(2, 1), (0, 2), (0, 1)][a]]
    me.uv_layers.new(name='T'); me.uv_layers['T'].data.foreach_set('uv', T.astype('f4').ravel()); k = math.sqrt(A3 / max(A2, 1e-12)) * o['d']; me.uv_layers['L'].data.foreach_set('uv', (u * k).astype('f4').ravel()); area += A3 * o['d'] ** 2
    a = me.attributes.new('id', 'INT', 'FACE'); a.data.foreach_set('value', [OBJ.index(o)] * len(me.polygons))
INFO = [(o['g'], o['col'], 'metal' if o['lay'] == 'glass' else o['lay'], o['mv'], o['lay'], o['in']) for o in OBJ]; log('light is needed for', round(area, 1), 'square metres,', round(SIZE * math.sqrt(.6 / area)), 'dots to a metre')
if JOG or PILL:
    bm = bmesh.new(); mm = []
    for o in OBJ:
        if o['g'] == 'seat':
            n0 = len(bm.faces); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); mm.append(o.data.materials[0])
            for f in bm.faces[n0:]: f.material_index = len(mm) - 1
    SEAT2 = bpy.data.meshes.new('seat2'); bm.to_mesh(SEAT2); bm.free(); [SEAT2.materials.append(m) for m in mm]
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in OBJ]; bpy.context.view_layer.objects.active = OBJ[0]
for o in OBJ: o.data.set_sharp_from_angle(angle=math.radians(38))
bpy.ops.object.join(); J = bpy.context.view_layer.objects.active; me = J.data; bpy.ops.object.transform_apply(); me.uv_layers.active = me.uv_layers['L']; me.uv_layers['L'].active_render = True
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=2.2 / SIZE); bpy.ops.object.mode_set(mode='OBJECT')
md = J.modifiers.new('w', 'WEIGHTED_NORMAL'); md.keep_sharp = True; md.mode = 'FACE_AREA'; md.weight = 70; m2 = bpy.data.meshes.new_from_object(J.evaluated_get(bpy.context.evaluated_depsgraph_get())); J.modifiers.clear(); J.data = m2; me = m2; log('packed')
if MODE != 'geo':
    # nothing comes in but through the windows: a black hull round the cab
    hull = principled('hull', 0x050505, 1.); a = np.linspace(-14, 194, 60); zz = np.linspace(ZB + .1, ZF - .04, 60); U = .0225; polys = [rpoly(WN[0]['p'], WN[0]['r'])]; m_ = np.array(WN[1]['p'], float); polys += [rpoly(m_, WN[1]['r']), rpoly(m_ * [-1, 1] + [180, 0], WN[1]['r'])[::-1]]
    V, T = cdt(np.stack(np.meshgrid(np.linspace(0, 180, 70) * U, np.linspace(ZB, ZF, 70), indexing='ij'), -1).reshape(-1, 2), [np.c_[p[:, 0] * U, p[:, 1]] for p in polys], .012); mesh('hull', shell(V[:, 0] / U, V[:, 1], -.035), T, mat=hull)
    def wallbox(n, x0, x1, y0, y1, z0, z1): P = np.array([[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]); mesh(n, P, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], smooth=False, mat=hull)
    wallbox('h', -2.2, 3., LOW - .1, LOW - .05, -2.2, 2.); wallbox('h', -2.2, -1.14, LOW - .1, SILL - .012, -2.2, 2.); wallbox('h', 1.78, 3., LOW - .1, SILL - .012, -2.2, 2.); wallbox('h', -2.2, 3., LOW - .1, SILL - .012, -2.2, -1.86); wallbox('h', -2.2, 3., LOW - .1, 1.4, ZB + .17, ZB + .24)
    s = render_setup(64, 64, SPP); s.cycles.use_denoising = False; s.cycles.max_bounces = 6; s.cycles.diffuse_bounces = 6; s.render.bake.use_pass_color = False; s.render.bake.margin = 4; s.cycles.use_adaptive_sampling = False; s.cycles.caustics_reflective = False
    if JOG or PILL: o2 = bpy.data.objects.new('seat2', SEAT2); bpy.context.collection.objects.link(o2); o2.location = (1.2 * KX, -SEAT[2], SEAT[1])
    img = bpy.data.images.new('L', SIZE, SIZE, float_buffer=True, is_data=True)
    for m in me.materials: n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = img; m.node_tree.nodes.active = n
    L = lights(); CH = []; ENV = []; SP = []
    for w in (0, 2, 1): # three copies share the one light picture: everything, the cabinet doors, what stands behind them
        m3 = me.copy(); ix = np.empty(len(m3.polygons), 'i4'); m3.attributes['id'].data.foreach_get('value', ix); kd = np.array([i[5] for i in INFO])[ix]; bm = bmesh.new(); bm.from_mesh(m3); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.where(kd != w)[0]], context='FACES'); bm.to_mesh(m3); bm.free(); o3 = bpy.data.objects.new('bake%d' % w, m3); bpy.context.collection.objects.link(o3); m3.uv_layers.active = m3.uv_layers['L']; m3.uv_layers['L'].active_render = True; SP.append(o3)
    J.hide_render = True
    from kit import denoise
    cam = bpy.data.cameras.new('pano'); co = bpy.data.objects.new('pano', cam); bpy.context.collection.objects.link(co); cam.type = 'PANO'; cam.panorama_type = 'EQUIRECTANGULAR' if hasattr(cam, 'panorama_type') else None
    co.location = (.25, .25, .02); co.rotation_euler = (math.pi / 2, 0, 0)
    import hashlib; HH = hashlib.md5(np.round(loops(me, 'uv', 2, me.uv_layers['L'].data), 4).tobytes() + np.round(verts(J), 4).tobytes() + repr([(i[1], i[2], i[5]) for i in INFO]).encode() + f'{SIZE} {SPP}'.encode()).hexdigest()[:12]
    for k in ('sky', 'lamp', 'scr'):
        CK = f'/tmp/_cab_{NAME}_{k}_{HH}.npz' # a light that is done is kept: a stopped run goes on where it was
        if os.path.exists(CK): z_ = np.load(CK); CH.append(z_['c']); ENV.append(z_['e']); log('light', k, 'kept'); continue
        sky(1.4 if k == 'sky' else 0); [setattr(o, 'hide_render', not q.startswith(k)) for q, o in L.items()]
        s.render.resolution_x, s.render.resolution_y = 256, 128; s.cycles.samples = 200; s.camera = co; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.filepath = f'/tmp/_env_{NAME}_{k}.exr'; bpy.ops.render.render(write_still=True); e = bpy.data.images.load(s.render.filepath, check_existing=False); px = np.empty(256 * 128 * 4, 'f4'); e.pixels.foreach_get(px); ENV.append(px.reshape(128, 256, 4)[::-1, :, :3].mean(-1))
        s.cycles.samples = SPP; SP[1].hide_render = False; img.pixels.foreach_set(np.zeros(SIZE * SIZE * 4, 'f4'))
        for q in (SP[0], SP[1], SP[2]): SP[1].hide_render = q is SP[2]; bpy.ops.object.select_all(action='DESELECT'); q.select_set(True); bpy.context.view_layer.objects.active = q; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, use_clear=False, margin=4, margin_type='EXTEND')
        SP[1].hide_render = False
        px = np.empty(SIZE * SIZE * 4, 'f4'); img.pixels.foreach_get(px); q = px.reshape(SIZE, SIZE, 4)[::-1, :, :3].mean(-1); CH.append(denoise(q)); np.savez(CK + '.tmp.npz', c=CH[-1].astype('f4'), e=ENV[-1].astype('f4')); os.replace(CK + '.tmp.npz', CK); log('light', k, 'mean', q[q > 0].mean(), 'high', np.percentile(q[q > 0], 99))
    np.savez(f'/tmp/_cab_{NAME}.npz', L=np.array(CH, 'f4'), E=np.array(ENV, 'f4'))
Q = np.load(f'/tmp/_cab_{NAME}.npz'); G = [float(np.percentile(c[c > 0], 99.3)) for c in Q['L']]
Image.fromarray(np.stack([np.clip(np.sqrt(np.clip(c / g, 0, 1)) * 255 + .5, 0, 255) for c, g in zip(Q['L'], G)], -1).astype('uint8')).save(f'{OUT}/{NAME}L.webp', quality=90, method=6)
# the surroundings as the six sides of a cube, for reflections
N = 48; cube = []
for f in (lambda a, b: (1 + 0 * a, b, -a), lambda a, b: (-1 + 0 * a, b, a), lambda a, b: (a, 1 + 0 * a, -b), lambda a, b: (a, -1 + 0 * a, b), lambda a, b: (a, b, 1 + 0 * a), lambda a, b: (-a, b, -1 + 0 * a)):
    j, i = np.mgrid[0:N, 0:N]; x, y, z = f((i + .5) / N * 2 - 1, 1 - (j + .5) / N * 2); r = np.sqrt(x * x + y * y + z * z); u = (.5 + np.arctan2(x, -z) / (2 * PI)) * 256 - .5; v = (.5 - np.arcsin(y / r) / PI) * 128 - .5
    cube.append(np.stack([np.clip(np.sqrt(np.clip(E[np.clip(np.round(v).astype(int), 0, 127), np.round(u).astype(int) % 256] / g, 0, 4) / 4) * 255, 0, 255) for E, g in zip(Q['E'], G)], -1))
cube = np.array(cube).astype('uint8')
# ---------- the file ----------
nl = len(me.loops); vi = loops(me, 'vertex_index', 1, me.loops, 'i4'); P = verts(J)[vi]; nn = S(loops(me, 'vector', 3, me.corner_normals).astype(float)); uL = loops(me, 'uv', 2, me.uv_layers['L'].data); uT = loops(me, 'uv', 2, me.uv_layers['T'].data); ids = np.empty(len(me.polygons), 'i4'); me.attributes['id'].data.foreach_get('value', ids)
RECT = json.load(open(os.path.join(OUT, 'sheet.json'))) if os.path.exists(os.path.join(OUT, 'sheet.json')) else {}; sets = {}; blob = b''; head = dict(gain=[round(g, 4) for g in G], tile=[TR[k] for k in LAY], parts=[[k, *[round(v, 4) for v in p], r, *[round(float(v), 4) for v in (d if d is not None else ())]] for k, (p, r, d) in PARTS.items()], doors=DOOR, occ=getattr(parts, 'OCC', {}), sets=[])
for p, i in zip(me.polygons, ids):
    g, col, lay = INFO[i][:3]; sh = lay.startswith('sheet'); lv = lay.startswith('sheet:@'); g = 'rear' if g == 'static' and not sh and p.center[1] < -.12 else g; e = sets.setdefault(g + ('_live' if lv else '_sheet' if sh else ''), []); l = list(p.loop_indices); e += [(l[0], l[a], l[a + 1], i) for a in range(1, len(l) - 1)]
for k, T in sets.items():
    T = np.array(T); T = T[np.argsort(np.linalg.norm(P[T[:, :3]].mean(1) - [0, 0, .1], axis=1), kind='stable')] # nearest the driver's eye first: what stands behind is then never worked out
    g = k.split('_')[0]; at = np.array(AT['static' if g == 'rear' else g]); c = T[:, :3].ravel(); inf = np.repeat(T[:, 3], 3); pos = P[c] - at; uv = uT[c].copy(); col = np.array([[(INFO[i][1] >> 16) & 255, (INFO[i][1] >> 8) & 255, INFO[i][1] & 255, (0 if INFO[i][2].startswith('sheet') else LAY.index(INFO[i][2])), list(PARTS).index(INFO[i][3]) + 1 if INFO[i][3] else 0] for i in range(len(INFO))])[inf]
    if '_' in k: r = np.array([RECT.get(INFO[i][2][6:], [0, 0, 1, 1]) if INFO[i][2].startswith('sheet') else [0, 0, 1, 1] for i in range(len(INFO))], float)[inf]; uv = np.stack([r[:, 0] + uv[:, 0] * r[:, 2], r[:, 1] + (1 - uv[:, 1]) * r[:, 3]], -1)
    else: # keep the numbers small: whole tiles taken off, piece by piece
        t = np.array([TR[LAY[j % 7]] for j in col[:, 3]]); lo = np.full((len(INFO), 2), 1e9); np.minimum.at(lo, inf, uv); uv = uv / t[:, None] - np.floor(lo[inf] / t[:, None])
    row = np.concatenate([np.round(pos / 4 * 32767), np.round(nn[c] * 127), np.round(uL[c] * 65535), np.round(np.clip(uv, 0, 63.9) * (1024 if 'sheet' not in k else 65535 / 1)) if 0 else np.round(uv * (512 if '_' not in k else 32767)), col], 1).astype('i8'); q, inv = np.unique(row, axis=0, return_inverse=True); inv = inv.ravel(); n = len(q); o = len(blob); big = n > 65535
    z4 = np.zeros((n, 1), 'i8'); parts_ = [np.c_[q[:, 0:3], q[:, 14:15]].astype('<i2'), np.c_[q[:, 3:6], z4].astype('i1'), np.c_[q[:, 6], 65535 - q[:, 7]].astype('<u2'), q[:, 8:10].astype('<u2'), q[:, 10:14].astype('u1'), inv.astype('<u4' if big else '<u2')]
    for a in parts_: d = a.tobytes(); blob += d + b'\0' * (-len(d) % 4)
    head['sets'].append([k, n, len(inv), o, int(big)]); log(k, n, 'points', len(inv) // 3, 'triangles')
head['cube'] = [N, len(blob)]; blob += cube.tobytes(); j = json.dumps(head).encode(); j += b' ' * (-len(j) % 4); import gzip; open(f'{OUT}/{NAME}.bin', 'wb').write(gzip.compress(len(j).to_bytes(4, 'little') + j + blob, 9, mtime=0)); log('written', {f: os.path.getsize(f'{OUT}/{f}') for f in os.listdir(OUT)})
