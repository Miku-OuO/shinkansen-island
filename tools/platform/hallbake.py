# The light in a station's hall, worked out with Blender on the page's own shapes:
#   python hallbake.py DIR        DIR/hall.json comes from the page (tools/platform/README: hallexp), writes DIR/light.npz (background, some minutes)
#   LOOK="x,y,z|x,y,z|angle;.." python hallbake.py DIR   pictures instead, /tmp/hb0.png ..
#   FAST=1: rough
# Three kinds of light apart: 0 day (through the exits and down the stairs), 1 the hall's lamps, 2 the shops, their boards and lit posters.
# For the floor and the ceiling one picture each, laid by u (along the platform) and w (across); for everything else a value for every point.
import bpy, sys, os, json, base64, math, time, numpy as np
DIR = sys.argv[-1]; FAST = os.environ.get('FAST'); HERE = os.path.dirname(os.path.abspath(__file__)); PL = os.path.join(HERE, '..', '..', 'platform'); J = json.load(open(os.path.join(DIR, 'hall.json'))); H = J['H']; TOP = J['top']; WH = 2.12
F32 = lambda s: np.frombuffer(base64.b64decode(s), '<f4').astype(np.float32); U32 = lambda s: np.frombuffer(base64.b64decode(s), '<u4').astype(np.int64)
M = {k: dict(p=F32(m['p']).reshape(-1, 3), i=U32(m['i']).reshape(-1, 3), uv=F32(m['uv']).reshape(-1, 2)) for k, m in J['meshes'].items()}
for k, m in J['meshes'].items():
    if m.get('k'): M[k]['k'] = np.frombuffer(base64.b64decode(m['k']), np.uint8).astype(int)
AT = np.array(J['at'], float); at = lambda u: [np.interp(u, AT[:, 0], AT[:, k]) for k in (1, 2, 3, 4)]
def V(u, w, y): # the station's metres to the page's
    x, z, nx, nz = at(u); return (x + nx * w, y + TOP, z + nz * w)
B3 = lambda p: (p[0], -p[2], p[1])
bpy.ops.wm.read_factory_settings(use_empty=True); SC = bpy.context.scene; SC.render.engine = 'CYCLES'; SC.cycles.device = 'CPU'; SC.render.threads_mode = 'FIXED'; SC.render.threads = int(os.environ.get('CPU', 4)); SC.cycles.max_bounces = 8; SC.cycles.diffuse_bounces = 7; SC.cycles.caustics_reflective = False; SC.cycles.sample_clamp_indirect = 6
def surf(n, img=None, col=(.7, .7, .7), em=0):
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial')
    if em: b = t.nodes.new('ShaderNodeEmission'); b.inputs[0].default_value = (*col, 1); b.inputs[1].default_value = em
    else:
        b = t.nodes.new('ShaderNodeBsdfDiffuse'); b.inputs[0].default_value = (*col, 1)
        if img: i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(img); t.links.new(i.outputs[0], b.inputs[0])
    t.links.new(b.outputs[0], o.inputs[0]); return m
hallI, shopI = surf('hall', os.path.join(PL, 'hall.webp')), surf('shop', os.path.join(PL, 'shop.webp')); WALL = surf('wall', None, (.70, .67, .60)); TILE = surf('tile', None, (.50, .49, .46)); LOUV = surf('louv', None, (.10, .10, .10)); CEIL = surf('ceil', None, (.76, .76, .74)); GREY = surf('grey', None, (.5, .5, .5)); DARK = surf('dark', None, (.12, .12, .13))
MATK = lambda k: hallI if k in ('nk', 'fk', 'down', 'up') else WALL if k in ('nw', 'fw') else TILE if k in ('nt', 'ft') else CEIL if k == 'fc' else shopI if k[0] in 'gs' and k[1:].isdigit() or k == 'rest' else DARK if k == 'sign' else GREY
def mesh(n, P, I, mat, uv=None):
    me = bpy.data.meshes.new(n); me.from_pydata(np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1).tolist(), [], I.tolist()); me.materials.append(mat)
    if uv is not None: l = me.uv_layers.new(name='UVMap'); ix = np.zeros(len(me.loops), np.int64); me.loops.foreach_get('vertex_index', ix); q = uv[ix].copy(); l.data.foreach_set('uv', q.ravel())
    o = bpy.data.objects.new(n, me); SC.collection.objects.link(o); return o
OB = {}; LO = {0: [], 1: [], 2: []}
U0, U1, W0, W1 = -120., 94., -63., 56. # what the two pictures cover
for k, m in M.items():
    if k in ('glass',): continue
    uv = m['uv'].copy()
    if k in ('ft', 'fc'): uv = np.stack([(uv[:, 0] * 2.4 - U0) / (U1 - U0), (uv[:, 1] * 2.4 - W0) / (W1 - W0)], 1)
    else: uv[:, 1] = 1 - uv[:, 1]
    if k == 'flamp': # the round lamps shine down in a cone, the long ones to all sides
        n = np.arange(len(m['p'])) ; t = m['i']; lab = n.copy()
        for _ in range(16): l = lab[t].min(1); np.minimum.at(lab, t.ravel(), np.repeat(l, 3))
        c = np.bincount(lab, minlength=len(n)); disk = c[lab] == 14
        for r in np.nonzero(c == 14)[0]:
            q = m['p'][lab == r].mean(0); d = bpy.data.lights.new('spot', 'AREA'); d.shape = 'DISK'; d.size = .17; d.energy = 22; d.spread = math.radians(92); o = bpy.data.objects.new('spot', d); o.location = B3(q - np.array((0, .006, 0))); SC.collection.objects.link(o); LO[1].append(o)
        m = dict(m, i=t[~disk[t[:, 0]]])
    if k == 'board': LO[2].append(mesh(k, m['p'], m['i'], surf('board', None, (1, 1, .98), 2.6))); continue
    if k in ('flamp', 'nlamp'): o = mesh(k, m['p'] - np.array((0, .004, 0), np.float32), m['i'], surf('lamp', None, (1, 1, 1), 34.)); LO[1].append(o); continue
    if k == 'print': LO[2].append(mesh(k, m['p'], m['i'], surf('print', None, (1, .97, .92), 1.1))); continue
    OB[k] = mesh(k, m['p'], m['i'], MATK(k), uv)
    if k == 'fc' and 'k' in m: OB[k].data.materials.append(LOUV); OB[k].data.polygons.foreach_set('material_index', (m['k'][m['i'][:, 0]] == 2).astype(np.int32))
def lampo(ch, pts, pw, name='l'): # a lit plate; points in order, lit on both sides
    LO[ch].append(mesh(name, np.array(pts, np.float32), np.array([[0, 1, 2], [0, 2, 3]]), surf(name, None, (1, 1, 1), pw)))
# the day: at the exits a bright street, over each stair what comes down from the platform; the platform's tubes also shine down there at night
e = J['T']['street']; U_ = np.arange(-25.9, 11.9, 6.3)
for u in U_: lampo(0, [V(u, e + .4, -H + .02), V(u + 6.3, e + .4, -H + .02), V(u + 6.3, e + .4, -H + 3.15), V(u, e + .4, -H + 3.15)], 3.2)
for f in J['fl']:
    q = lambda x, z, y: V(f['u'] + f['d'] * x, f['w'] + f['d'] * z, y); P = [q(.05, -WH, .02), q(J['Lm'], -WH, .02), q(J['Lm'], WH, .02), q(.05, WH, .02)]; lampo(0, P, 1.5, 'well'); lampo(1, P, .55, 'wellt')
# the shops: panels in their ceilings by the page's own rule (class Room in real.js), the restaurants' windows
for s in J['shops']:
    b = s['b']; q = s['q']; L = b[3] - b[2] if q % 2 else b[1] - b[0]; D = b[1] - b[0] if q % 2 else b[3] - b[2]; n = [(0, 1), (1, 0), (0, -1), (-1, 0)][q]; x = [(1, 0), (0, -1), (-1, 0), (0, 1)][q]; A = lambda a, z, y: V(s['um'] + n[0] * z + x[0] * a, s['wm'] + n[1] * z + x[1] * a, y - H)
    if s['kind'] == 'rest':
        for a in (-5.5, 0, 5.5): lampo(2, [A(a - 2, -2.55, .9), A(a + 2, -2.55, .9), A(a + 2, -2.55, 2.3), A(a - 2, -2.55, 2.3)], 1.3, 'front')
        continue
    nx, nz = max(1, round(L / 2.2)), max(1, round(D / 1.75))
    for i in range(nx):
        for j in range(nz): cx, cz = (i - (nx - 1) / 2) * L / nx, D * (j + .5) / nz - D / 2; lampo(2, [A(cx - .6, cz - .15, 2.79), A(cx + .6, cz - .15, 2.79), A(cx + .6, cz + .15, 2.79), A(cx - .6, cz + .15, 2.79)], 24., 'shop')
for L_ in LO.values():
    for o in L_: o.visible_camera = bool(os.environ.get('LOOK'))
def only(k): [setattr(o, 'hide_render', kk != k) for kk, L_ in LO.items() for o in L_]
print('lit things', {k: len(v) for k, v in LO.items()}, 'points', sum(len(m['p']) for m in M.values()), flush=True)
if os.environ.get('LOOK'):
    [setattr(o, 'hide_render', o in LO[0] and os.environ.get('NIGHT') is not None) for L_ in LO.values() for o in L_]; SC.cycles.samples = int(os.environ.get('SMP', 48)); SC.cycles.use_denoising = True; SC.view_settings.view_transform = 'AgX'; SC.view_settings.exposure = float(os.environ.get('EXPO', 0)); SC.render.resolution_x, SC.render.resolution_y = 800, 480; from mathutils import Vector
    for i, q in enumerate(os.environ['LOOK'].split(';')): a, t, fv = [tuple(map(float, z.split(','))) for z in q.split('|')]; c = bpy.data.cameras.new('c'); c.angle = math.radians(fv[0]); o = bpy.data.objects.new('c', c); a, t = B3(V(*a)), B3(V(*t)); o.location = a; o.rotation_euler = (Vector(t) - Vector(a)).to_track_quat('-Z', 'Y').to_euler(); SC.collection.objects.link(o); SC.camera = o; SC.render.filepath = '/tmp/hb%d.png' % i; bpy.ops.render.render(write_still=True)
    sys.exit()
# the points: for each a tiny triangle a little off the surface and drawn in from its rim, so nothing stands in a corner
KEYS = [k for k in ('nk', 'nw', 'nt', 'fw', 'fk', 'f2') if k in M] + sorted(k for k in M if k[0] == 'g' and k[1:].isdigit()); PP, NN, CNT = [], [], {}
for k in KEYS:
    p, i = M[k]['p'].astype(float), M[k]['i']; t = p[i]; fn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); ar = np.linalg.norm(fn, axis=1, keepdims=True); c = t.mean(1); n = np.zeros_like(p); s = np.zeros_like(p); w = np.zeros((len(p), 1))
    for j in range(3): np.add.at(n, i[:, j], fn); np.add.at(s, i[:, j], c * ar); np.add.at(w, i[:, j], ar)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; s = s / np.maximum(w, 1e-12) - p; s -= n * (s * n).sum(1, keepdims=True); l = np.linalg.norm(s, axis=1, keepdims=True); s *= np.minimum(.07, .45 * l) / np.maximum(l, 1e-9); PP.append(p + s + n * .012); NN.append(n); CNT[k] = len(p)
PP, NN = np.concatenate(PP), np.concatenate(NN); a = np.where(np.abs(NN[:, 1:2]) > .9, np.array([[1., 0, 0]]), np.array([[0, 1., 0]])); t1 = np.cross(a, NN); t1 /= np.linalg.norm(t1, axis=1, keepdims=True); t2 = np.cross(NN, t1); e = .004; T = np.stack([PP + t1 * e, PP - t1 * e * .5 + t2 * e * .87, PP - t1 * e * .5 - t2 * e * .87], 1).reshape(-1, 3)
PT = mesh('pts', T, np.arange(len(T)).reshape(-1, 3), GREY); PT.data.color_attributes.new('light', 'FLOAT_COLOR', 'POINT'); PT.data.color_attributes.active_color = PT.data.color_attributes['light']; [setattr(PT, v, False) for v in ('visible_diffuse', 'visible_glossy', 'visible_shadow', 'visible_transmission')]
fn = np.cross(T[1::3] - T[0::3], T[2::3] - T[0::3]); print('turned right', ((fn * NN).sum(1) > 0).mean(), 'points', len(PP), flush=True)
def image(k, mat, w, h): i = bpy.data.images.new(k, w, h, float_buffer=True); i.colorspace_settings.name = 'Non-Color'; nd = mat.node_tree.nodes.new('ShaderNodeTexImage'); nd.image = i; mat.node_tree.nodes.active = nd; return i # noqa
R = .2 if FAST else .1; FW, FH = round((U1 - U0) / R), round((W1 - W0) / R); CW, CH = round((U1 - U0) / .25), round((W1 - W0) / .25); FI, CI = image('fl', TILE, FW, FH), image('ce', CEIL, CW, CH); nd = LOUV.node_tree.nodes.new('ShaderNodeTexImage'); nd.image = CI; LOUV.node_tree.nodes.active = nd
b = SC.render.bake; b.use_pass_direct = b.use_pass_indirect = True; b.use_pass_color = False; b.margin = 6
def pick(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
OUT = {}; PREV = os.path.join(DIR, 'light.npz')
if os.environ.get('ONLY') and os.path.exists(PREV): OUT = {k: v for k, v in np.load(PREV).items() if k not in ('cnt', 'box')} # ONLY=2,0: the other lights are kept as they are
for k in map(int, os.environ.get('ONLY', '1,2,0').split(',')):
    only(k); t = time.time(); SC.cycles.samples = 48 if FAST else 320; pick(PT); bpy.ops.object.bake(type='DIFFUSE', target='VERTEX_COLORS'); a = np.zeros(len(T) * 4, np.float32); PT.data.color_attributes['light'].data.foreach_get('color', a); OUT['pts%d' % k] = a.reshape(-1, 3, 4)[..., :3].mean((1, 2)); print(k, 'points %.0f s' % (time.time() - t), 'mean', OUT['pts%d' % k].mean(), flush=True)
    for n, o, i, w, h, s in (('fl', OB['ft'], FI, FW, FH, 24 if FAST else 96), ('ce', OB['fc'], CI, CW, CH, 32 if FAST else 256)): t = time.time(); SC.cycles.samples = s; pick(o); bpy.ops.object.bake(type='DIFFUSE', target='IMAGE_TEXTURES'); a = np.zeros(w * h * 4, np.float32); i.pixels.foreach_get(a); a = a.reshape(h, w, 4); OUT[n + str(k)] = a[..., :3].mean(2); OUT[n + 'a'] = a[..., 3]; print(k, n, '%.0f s' % (time.time() - t), 'mean', OUT[n + str(k)][a[..., 3] > .5].mean(), flush=True)
    np.savez(os.path.join(DIR, 'light.npz'), cnt=json.dumps(CNT), box=np.array((U0, U1, W0, W1)), **OUT)
print('done')
