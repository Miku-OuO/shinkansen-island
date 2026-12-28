# What lies in the lunch boxes of a station shop, modelled and rendered with Blender from straight above:
#   python food.py OUTDIR [name ...]      writes OUTDIR/food_NAME.png (box 210 x 150 mm, 1600 px per metre x 2)
# The dishes are the ones such shops really sell around Nagoya; the arrangement of every box is our own.
import bpy, sys, os, math, random
from mathutils import Vector, noise
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'; ONLY = sys.argv[2:]; PX = 3200; MM = .001; COL = bpy.data.collections

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = 56; s.cycles.use_denoising = True; s.cycles.max_bounces = 5; s.render.film_transparent = True; s.view_settings.view_transform = 'Standard'; s.render.image_settings.color_mode = 'RGBA'; return s
MT = {}
def mat(name, col, rough=.5, col2=None, scale=300, bump=0, spec=.5, sss=0, trans=0, coat=0, stripes=None, bias=.5):
    if name in MT and MT[name][0] is bpy.context.scene: return MT[name][1]
    m = bpy.data.materials.new(name); m.use_nodes = True; T = m.node_tree; N = T.nodes; L = T.links; b = N['Principled BSDF']; lin = lambda c: tuple(((v / 255) / 12.92 if v / 255 <= .04045 else ((v / 255 + .055) / 1.055) ** 2.4) for v in c) + (1,)
    b.inputs['Base Color'].default_value = lin(col); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec; b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.004, .002, .001); b.inputs['Transmission Weight'].default_value = trans; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .08
    co = N.new('ShaderNodeTexCoord')
    if col2:
        n = N.new('ShaderNodeTexWave' if stripes else 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = stripes or scale
        if stripes: n.inputs['Distortion'].default_value = 2.5; n.inputs['Detail'].default_value = 2
        else: n.inputs['Detail'].default_value = 5
        L.new(co.outputs['Object'], n.inputs['Vector']); r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = max(0, bias - .16); r.color_ramp.elements[1].position = min(1, bias + .16); r.color_ramp.elements[0].color = lin(col); r.color_ramp.elements[1].color = lin(col2); L.new(n.outputs[0] if stripes is None else n.outputs['Fac'], r.inputs[0]); L.new(r.outputs[0], b.inputs['Base Color'])
    if bump: n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale * 1.6; n.inputs['Detail'].default_value = 6; L.new(co.outputs['Object'], n.inputs['Vector']); q = N.new('ShaderNodeBump'); q.inputs['Strength'].default_value = min(1, bump); q.inputs['Distance'].default_value = .0012; L.new(n.outputs[0], q.inputs['Height']); L.new(q.outputs[0], b.inputs['Normal'])
    MT[name] = (bpy.context.scene, m); return m
def add(me, m, loc=(0, 0, 0), rot=(0, 0, 0), sc=(1, 1, 1)):
    o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; o.scale = sc
    if m and not me.materials: me.materials.append(m)
    elif m: o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = m
    return o
def ico(name, sub=3, r=1):
    if name in bpy.data.meshes: return bpy.data.meshes[name]
    import bmesh; b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=r); me = bpy.data.meshes.new(name); b.to_mesh(me); b.free(); me.shade_smooth(); return me
def blob(name, sub, f, m): # a ball pushed into shape: f(direction) -> point
    b = ico('_' + name, sub).copy(); b.name = name
    for v in b.vertices: v.co = f(v.co.normalized())
    b.shade_smooth(); b.materials.append(m); return b
def rbox(name, x, y, z, m, r=.18, rough=0, fr=60, seg=5, bend=0, seed=0): # a rounded, slightly uneven block, x y z = half sizes
    def f(d):
        e = 2 / r * .5 if r < 1 else 2; p = 1 / (abs(d.x) ** e + abs(d.y) ** e + abs(d.z) ** e) ** (1 / e); q = Vector((d.x * p * x, d.y * p * y, d.z * p * z)); n = noise.noise(q * fr * 16 + Vector((seed * 7.1, 0, 0))); q += d * n * rough; q.z += bend * (q.x / x) ** 2 * z; return q
    return blob(name, seg, f, m)
R = random.Random(3)
def rice(x0, x1, y0, y1, z=0, h=.004, col=(244, 242, 234), n=None, tag='rice'):
    m = mat(tag, col, .32, tuple(int(v * .95) for v in col), 90, sss=.25, spec=.5); g = bpy.data.meshes.get('grain') or blob('grain', 2, lambda d: Vector((d.x * .0031, d.y * .00135, d.z * .00125)), None); base = rbox('bed' + tag + str(R.random()), (x1 - x0) / 2, (y1 - y0) / 2, .006, m, .12, .0008, 8, 4); add(base, None, ((x0 + x1) / 2, (y0 + y1) / 2, z - .003))
    for _ in range(int((n or 1) * (x1 - x0) * (y1 - y0) / (.0021 * .0021))): x = R.uniform(x0, x1); y = R.uniform(y0, y1); q = noise.noise(Vector((x * 60, y * 60, 0))); add(g, m, (x, y, z + .0025 + h * (.4 * q + R.uniform(0, .35))), (R.uniform(-.5, .5), R.uniform(-.5, .5), R.uniform(0, 6.3)))
def scatter(g, m, x0, x1, y0, y1, z, n, tilt=.5, s=(.8, 1.2)): [add(g, m, (R.uniform(x0, x1), R.uniform(y0, y1), z + R.uniform(0, .0015)), (R.uniform(-tilt, tilt), R.uniform(-tilt, tilt), R.uniform(0, 6.3)), (k := R.uniform(*s), k, k)) for _ in range(n)]
def sesame(x0, x1, y0, y1, z, n=70, c=(28, 24, 24)): scatter(bpy.data.meshes.get('ses') or blob('ses', 2, lambda d: Vector((d.x * .0016, d.y * .0009, d.z * .0005)), None), mat('ses' + str(c), c, .4), x0, x1, y0, y1, z, n)
def ume(x, y, z): add(blob('ume', 4, lambda d: d * .0085 * (1 + .10 * noise.noise(d * 3.2) + .05 * noise.noise(d * 9)), mat('ume', (190, 34, 44), .28, (150, 20, 34), 60, .4, sss=.2, coat=.4)), None, (x, y, z), (0, 0, 1))
def egg(x, y, z, a=0, w=.013, l=.021, h=.013): add(rbox('egg', l, w, h, mat('egg', (250, 208, 84), .38, (236, 176, 52), 45, .25, sss=.25, stripes=70, bias=.6), .2, .0006, 10), None, (x, y, z), (0, 0, a))
def crumb(name, x, y, z, dark=0): return rbox(name, x, y, z, mat('crumb%d' % dark, [(206, 134, 58), (176, 100, 44)][dark], .62, [(146, 80, 30), (112, 58, 24)][dark], 260, 1, spec=.3), .35, .0016, 34, 6, seed=x)
def crumbs(x, y, z, l, w, a, n=120, dark=0): # loose crumbs on something fried
    g = bpy.data.meshes.get('cr') or blob('cr', 1, lambda d: Vector((d.x * .0017, d.y * .0007, d.z * .0008)), None); m = mat('crumb2', (226, 158, 78), .6, (170, 98, 42), 200)
    for _ in range(n): t = R.uniform(-1, 1); s = R.uniform(-1, 1); add(g, m, (x + (t * l * math.cos(a) - s * w * math.sin(a)), y + (t * l * math.sin(a) + s * w * math.cos(a)), z * (1 - .45 * s * s)), (R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(0, 6)))
def cutlet(x, y, z, a, sauce=1): # a slice of pork cutlet, its cut side showing along both long edges
    add(crumb('cut', .0085, .031, .0095, 0), None, (x, y, z), (0, 0, a)); add(rbox('meat', .0092, .0285, .0068, mat('meat', (232, 204, 176), .45, (206, 166, 136), 70, .3, sss=.2), .2, .0006, 14), None, (x, y, z - .0014), (0, 0, a))
    if sauce: add(rbox('miso' + str(R.random()), .0096, R.uniform(.017, .021), .0024, mat('miso', (70, 26, 12), .14, (98, 40, 18), 40, .15, coat=.6), .4, .0013, 26, seed=R.random()), None, (x, y + R.uniform(-.003, .003), z + .0092), (0, 0, a))
def shrimp(x, y, z, a, l=.043): # fried prawn with its tail
    add(rbox('ebi', l, .0098, .0098, bpy.data.materials.get('crumb0') and MT['crumb0'][1] or crumb('_c', .01, .01, .01).materials[0], .55, .0022, 38, 6, .25), None, (x, y, z), (0, 0, a)); crumbs(x, y, z + .0095, l * .9, .008, a, 170)
    for s in (-.45, .45): add(rbox('tail', .0095, .0038, .0012, mat('tail', (222, 74, 34), .3, (246, 140, 70), 90, .2), .5, 0), None, (x + math.cos(a) * (l + .006) - math.sin(a) * s * .009, y + math.sin(a) * (l + .006) + math.cos(a) * s * .009, z), (0, -.2, a + s))
def ball(x, y, z, r, m, k=.08, n=4): add(blob('b' + str(R.random()), n, lambda d: d * r * (1 + k * noise.noise(d * 2.4 + Vector((x * 99, y * 99, 0)))), m), None, (x, y, z))
def broccoli(x, y, z, r=.011):
    m = mat('broc', (62, 116, 40), .55, (36, 82, 28), 220, .9); [ball(x + r * .62 * math.cos(i * 1.05) * (i > 0), y + r * .62 * math.sin(i * 1.05) * (i > 0), z + (.35 * r if i == 0 else 0), r * .56, m, .5, 4) for i in range(7)]
def cup(x, y, z, r, col, h=.014, n=26): # pleated paper cup
    V = []; F = []; k = n * 2
    for j, (rr, zz) in enumerate(((r * .82, 0), (r * 1.06, h))):
        for i in range(k): a = i / k * 2 * math.pi; q = rr * (1 + (.07 if i % 2 else -.03) * (1 + j)); V.append((q * math.cos(a), q * math.sin(a), zz))
    F = [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)]; me = bpy.data.meshes.new('cup'); me.from_pydata(V, [], F); add(me, mat('cup' + str(col), col, .6), (x, y, z))
def disc(x, y, z, r, h, m, a=(0, 0, 0), holes=0):
    import bmesh; b = bmesh.new(); n = 40; pr = lambda t: r * (1 + (.09 * math.cos(9 * t) if holes else 0)); top = [b.verts.new((pr(i / n * 6.2832) * math.cos(i / n * 6.2832), pr(i / n * 6.2832) * math.sin(i / n * 6.2832), h)) for i in range(n)]; f = b.faces.new(top); q = bmesh.ops.extrude_face_region(b, geom=[f]); [setattr(v.co, 'z', 0) for v in q['geom'] if isinstance(v, bmesh.types.BMVert)]; me = bpy.data.meshes.new('disc'); b.normal_update(); b.to_mesh(me); b.free(); o = add(me, m, (x, y, z), a); bv = o.modifiers.new('b', 'BEVEL'); bv.width = h * .25; bv.segments = 2
    if holes: dk = mat('hole', (92, 66, 44), .7); [add(ico('hl', 2), dk, (x + r * .56 * math.cos(i / holes * 6.283), y + r * .56 * math.sin(i / holes * 6.283), z + h), (0, 0, 0), (r * .15, r * .12, .0004)) for i in range(holes)]; add(ico('hl', 2), dk, (x, y, z + h), (0, 0, 0), (r * .1, r * .1, .0004))
def flower(x, y, z, r, m): [add(ico('pt', 3), m, (x + r * .5 * math.cos(i * 1.2566), y + r * .5 * math.sin(i * 1.2566), z), (0, 0, 0), (r * .5, r * .5, .0035)) for i in range(5)]
def shreds(x0, x1, y0, y1, z, n, m, l=.013, w=.0007): g = bpy.data.meshes.get('sh') or blob('sh', 2, lambda d: Vector((d.x, d.y * .06, d.z * .05 + .16 * d.x * d.x)), None); [add(g, m, (R.uniform(x0, x1), R.uniform(y0, y1), z + R.uniform(0, .005)), (R.uniform(-.5, .5), R.uniform(-.6, .6), R.uniform(0, 6.3)), (l * R.uniform(.5, 1),) * 3) for _ in range(n)]
CABB = lambda: mat('cabb', (206, 222, 160), .45, (232, 238, 206), 60, sss=.2)
def salmon(x, y, z, a, l=.036, w=.016): add(rbox('sal', l, w, .007, mat('sal', (238, 128, 78), .35, (248, 176, 130), 40, .4, sss=.2, stripes=42, bias=.62, coat=.2), .3, .001, 14, 6, -.15), None, (x, y, z), (0, 0, a)); add(rbox('salb', l * .8, w * .22, .0015, mat('salb', (150, 78, 36), .5, (212, 124, 70), 120, .3), .5, .0008, 30), None, (x, y, z + .0062), (0, 0, a))
def beef(x0, x1, y0, y1, z, n): # thin slices, folded
    for i in range(n):
        k = i * 3.7; l = R.uniform(.016, .026); w = R.uniform(.009, .013); V = []; F = []; a = 15; c = 9
        for j in range(c + 1):
            for q in range(a + 1): s = q / a * 2 - 1; t = j / c * 2 - 1; e = 1 + .22 * noise.noise(Vector((s * 1.6 + k, t * 1.6, 1))); V.append((s * l * e, t * w * e, .0032 * math.sin(s * 5 + k + t * 1.4) + .0022 * noise.noise(Vector((s * 3, t * 3, k)))))
        F = [(j * (a + 1) + q, j * (a + 1) + q + 1, (j + 1) * (a + 1) + q + 1, (j + 1) * (a + 1) + q) for j in range(c) for q in range(a)]; me = bpy.data.meshes.new('beef'); me.from_pydata(V, [], F); me.shade_smooth(); o = add(me, mat('beef%d' % (i % 3), [(104, 54, 30), (86, 44, 26), (118, 64, 38)][i % 3], .34, [(142, 84, 52), (124, 70, 44), (176, 122, 90)][i % 3], 110, .5, coat=.35), (R.uniform(x0, x1), R.uniform(y0, y1), z + i * .00035), (R.uniform(-.25, .25), R.uniform(-.25, .25), R.uniform(0, 6.3))); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .0011
def eel(x, y, z, a, l=.03, w=.02): add(rbox('eel', l, w, .0055, mat('eel', (112, 50, 18), .16, (176, 92, 34), 46, .5, stripes=60, bias=.6, coat=.7), .22, .0012, 18, 6, -.2), None, (x, y, z), (0, 0, a)); [add(rbox('eelb', .0011, w * .9, .0009, mat('burn', (46, 20, 10), .4), .5, .0003), None, (x + math.cos(a) * t * l, y + math.sin(a) * t * l, z + .0052), (0, 0, a)) for t in (-.7, -.35, .02, .4, .75)]
def nori(x, y, z, l, w, a): add(rbox('nori', l, w, .0007, mat('nori', (22, 30, 24), .5, (38, 48, 38), 200, .6), .1, .0003, 20, 5), None, (x, y, z), (0, 0, a))
def simmer(x, y, z, r=.026): # konnyaku, carrot flower, lotus root, taro, green beans in a pleated cup
    cup(x, y, z, r, (150, 196, 150)); add(rbox('kon', .009, .008, .007, mat('kon', (92, 74, 62), .22, (60, 48, 42), 220, .2, coat=.4), .2), None, (x - r * .42, y + r * .3, z + .009), (0, 0, .5)); flower(x + r * .35, y + r * .42, z + .013, .0095, mat('car', (238, 120, 40), .32, (226, 98, 26), 80, sss=.2)); disc(x + r * .1, y - r * .42, z + .011, .0112, .0045, mat('lot', (232, 214, 178), .4, (214, 190, 150), 90), (.25, -.2, .4), 8); ball(x + r * .62, y - r * .15, z + .009, .0085, mat('taro', (216, 200, 170), .4, (190, 168, 134), 60), .1); [add(rbox('bean', .013, .0024, .0024, mat('bean', (86, 142, 48), .35), .5), None, (x - r * .45, y - r * (.1 + .16 * i), z + .0125), (0, .1, .35 + .1 * i)) for i in range(3)]
def pickles(x, y, z): [disc(x + i * .0065, y + .002 * (i % 2), z + .002 + i * .0008, .0085, .0018, mat('taku', (244, 204, 50), .3, (236, 186, 34), 70, sss=.2), (.35, .3, 0)) for i in range(3)]
def kama(x, y, z, a=0): add(rbox('kamw', .0118, .0035, .0085, mat('kamw', (246, 242, 236), .35, sss=.3), .5), None, (x, y, z), (0, 0, a)); add(rbox('kamp', .0125, .0032, .0092, mat('kamp', (236, 120, 146), .35), .5), None, (x - math.sin(a) * .0008, y + .001, z + .0005), (0, 0, a))
def wing(x, y, z, a): # chicken wing, sweet soy glaze and sesame
    m = mat('wing', (124, 58, 20), .13, (172, 92, 34), 60, .5, coat=.8); add(rbox('w1', .0235, .0098, .0085, m, .55, .0022, 16, 6), None, (x, y, z), (0, 0, a)); add(rbox('w2', .0165, .0068, .0062, m, .55, .0016, 18, 6), None, (x + math.cos(a + .75) * .03, y + math.sin(a + .75) * .03, z - .001), (0, 0, a + 1.25)); sesame(x - .014, x + .014, y - .006, y + .006, z + .0082, 16, (238, 222, 184))
def box(W, H, inner, wall, grid=(), z=.016): # the box itself: floor, walls, partitions
    m = mat('in' + str(inner), inner, .38, spec=.5); w = mat('wl' + str(wall), wall, .25, spec=.5, coat=.4)
    def b(x0, x1, y0, y1, z0, z1, q): me = bpy.data.meshes.new('bx'); me.from_pydata([(x, y, k) for k in (z0, z1) for y in (y0, y1) for x in (x0, x1)], [], [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]); o = add(me, q); v = o.modifiers.new('b', 'BEVEL'); v.width = .0006; v.segments = 2
    t = .0022; X, Y = W / 2, H / 2; b(-X, X, -Y, Y, -.004, 0, m); [b(*a, 0, .027, w) for a in ((-X, -X + t, -Y, Y), (X - t, X, -Y, Y), (-X, X, -Y, -Y + t), (-X, X, Y - t, Y))]; [b(*a, 0, .024, w) for a in grid]
RED, BLK, GOLD = (156, 30, 28), (30, 26, 27), (214, 172, 84)
def bar(x, y0, y1): return (x - .001, x + .001, y0, y1)
def baz(y, x0, x1): return (x0, x1, y - .001, y + .001)
D = {}
def dish(f): D[f.__name__] = f; return f
@dish
def misokatsu():
    box(.21, .15, BLK, RED, [bar(-.008, -.075, .075)]); rice(-.099, -.012, -.071, .071, .004); sesame(-.092, -.02, -.06, .06, .0095, 90); ume(-.056, 0, .0125); shreds(-.002, .1, -.07, .07, .006, 1100, CABB()); [cutlet(.012 + i * .0192, -.002 + .003 * (i % 2), .021, -.12) for i in range(5)]; pickles(.066, .058, .012); broccoli(.012, .057, .017); broccoli(.034, .061, .016, .0095); disc(.092, -.056, .018, .0125, .004, mat('lem', (250, 222, 70), .35), (.3, .2, 0)); [ball(.05 + .02 * i, -.058, .014, .0095, mat('tom', (214, 40, 30), .15, coat=.6), .03) for i in range(2)]
@dish
def makunouchi():
    g = [bar(-.034, -.075, .075), bar(.036, -.075, .075), baz(-.025, -.105, .105), baz(.025, -.105, .105)]; box(.21, .15, RED, RED, g); C = lambda i, j: ((-.0695, .001, .0705)[i], (.05, 0, -.05)[j])
    x, y = C(0, 0); rice(x - .031, x + .031, y - .02, y + .02, .004); sesame(x - .026, x + .026, y - .016, y + .016, .0095, 30); ume(x, y, .012); x, y = C(1, 0); simmer(x, y, .001, .021); x, y = C(2, 0); egg(x - .012, y, .013, 1.57, .010, .017); egg(x + .009, y - .001, .013, 1.5, .010, .017); kama(x + .025, y, .011, 1.57)
    x, y = C(0, 1); salmon(x, y, .012, .2, .028, .015); x, y = C(1, 1); shrimp(x - .004, y + .008, .015, .1, .026); [ball(x - .012 + .021 * i, y - .012, .012, .0098, mat('kara', (150, 82, 34), .5, (190, 118, 52), 180, .9), .25, 5) for i in range(2)]; x, y = C(2, 1); rice(x - .031, x + .031, y - .02, y + .02, .004, col=(226, 196, 138), tag='rtaki'); scatter(ico('pea', 2, .003), mat('pea', (110, 168, 60), .35), x - .024, x + .024, y - .015, y + .015, .0105, 12)
    x, y = C(0, 2); cup(x, y, .001, .021, (238, 176, 190)); shreds(x - .013, x + .013, y - .011, y + .011, .008, 130, mat('hij', (34, 28, 26), .35), .009); shreds(x - .012, x + .012, y - .01, y + .01, .011, 16, mat('car', (238, 120, 40), .32), .008); x, y = C(1, 2); beef(x - .015, x + .015, y - .01, y + .01, .008, 14); x, y = C(2, 2); rice(x - .031, x + .031, y - .02, y + .02, .004); scatter(ico('iku', 3, .0036), mat('iku', (240, 92, 34), .1, coat=.8, sss=.3), x - .02, x + .02, y - .013, y + .013, .0115, 46, s=(.9, 1.05))
@dish
def torimeshi():
    box(.21, .15, BLK, BLK, [bar(.052, -.075, .075)]); rice(-.099, .048, -.071, .071, .002); m = mat('sobo', (134, 86, 48), .5, (98, 58, 32), 90); e = mat('sobe', (246, 204, 72), .5, (232, 178, 50), 90); g = ico('so', 2, .0019)
    for _ in range(3600): x = R.uniform(-.098, .047); y = R.uniform(-.07, .07); t = (x + .026) + y * .55; add(g, m if t < -.006 else e, (x, y, .0085 + R.uniform(0, .003)), (0, 0, 0), (R.uniform(.7, 1.3), R.uniform(.7, 1.3), R.uniform(.7, 1.2))) if abs(t) > .006 else None
    [add(rbox('bean', .010, .0024, .0024, mat('bean', (86, 142, 48), .35), .5), None, (-.026 - y * .55 + R.uniform(-.004, .004), y, .0125), (0, .1, 1.1 + R.uniform(-.5, .5))) for y in [i * .0072 - .066 for i in range(19)]]
    simmer(.0775, .045, .001, .022); [ball(.066 + .021 * i, -.001 - .004 * i, .012, .0105, mat('kara', (150, 82, 34), .5, (190, 118, 52), 180, .9), .25, 5) for i in range(2)]; pickles(.068, -.026, .008); egg(.078, -.054, .013, .1)
@dish
def unagi():
    box(.21, .15, RED, BLK, [baz(-.047, -.105, .105)]); rice(-.099, .099, -.041, .071, .003, col=(238, 226, 200), tag='runa'); [eel(-.066 + .0665 * i, .014, .014, .02 * (i - 1), .0315, .042) for i in range(3)]; sesame(-.08, .08, -.02, .05, .0205, 30, (238, 222, 184)); pickles(-.08, -.061, .006); shreds(-.046, -.012, -.069, -.054, .006, 120, mat('gari', (244, 190, 190), .35, sss=.2), .008); add(rbox('sansho', .017, .0085, .003, mat('pk', (62, 104, 52), .5), .1), None, (.018, -.061, .006)); egg(.052, -.061, .010, 0, .0088); egg(.084, -.061, .010, .06, .0088, .012)
@dish
def tenmusu():
    box(.21, .15, (206, 176, 122), (196, 164, 108), [])
    for i, (x, y) in enumerate(((-.066, .034), (-.002, .036), (.063, .034), (-.036, -.03), (.03, -.032))):
        m = mat('rice', (244, 242, 234), .32, (232, 230, 222), 90, sss=.25); add(rbox('mus' + str(i), .0265, .0235, .017, m, .5, .0015, 20, 5), None, (x, y, .015), (0, 0, i)); g = bpy.data.meshes.get('grain') or blob('grain', 2, lambda d: Vector((d.x * .0031, d.y * .00135, d.z * .00125)), None)
        for _ in range(340): d = Vector((R.gauss(0, 1), R.gauss(0, 1), abs(R.gauss(0, 1)))).normalized(); add(g, m, (x + d.x * .0255, y + d.y * .0225, .015 + d.z * .0168), (R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(0, 6)))
        nori(x, y - .013, .0315, .0165, .0135, .1 * i); add(rbox('nrs', .017, .003, .013, mat('nori', (22, 30, 24), .5), .3), None, (x, y - .0245, .019)); add(rbox('teb', .013, .0078, .0078, crumb('_c', .01, .01, .01).materials[0], .5, .002, 36, 6), None, (x, y + .006, .0335), (0, 0, 1.3 + .2 * i)); [add(rbox('tail', .0085, .0036, .0011, mat('tail', (222, 74, 34), .3, (246, 140, 70), 90, .2), .5, 0), None, (x + .004 + s * .008, y + .022, .036), (0, -.3, 1.45 - s)) for s in (-.4, .4)]
    [shreds(.073, .097, -.062, -.008, .006, 200, mat('kya', (52, 38, 24), .22, coat=.4), .010)]; pickles(-.092, -.054, .006); pickles(-.088, -.03, .006)
@dish
def tebasaki():
    box(.21, .15, BLK, RED, [bar(-.018, -.075, .075)]); rice(-.099, -.022, -.071, .071, .004); nori(-.06, .0, .0115, .032, .047, 0); sesame(-.09, -.03, -.065, .065, .0105, 40); [wing(.008 + (i % 3) * .031, .044 - (i // 3) * .052, .014 + .002 * (i % 2), .5 + .25 * i) for i in range(5)]; shreds(-.012, .098, -.071, -.05, .004, 150, CABB()); egg(.082, -.03, .013, 1.4); ball(.004, -.056, .013, .0095, mat('tom', (214, 40, 30), .15, coat=.6), .03); broccoli(.03, -.058, .013)
@dish
def gyusuki():
    box(.21, .15, BLK, BLK, [bar(.058, -.075, .075)]); rice(-.099, .054, -.071, .071, .002); beef(-.082, .04, -.058, .058, .010, 95); shreds(-.06, .02, -.03, .03, .024, 34, mat('oni', (226, 202, 158), .3, sss=.3), .014); [add(rbox('negi', .0125, .0062, .0058, mat('negi', (206, 220, 158), .35, (150, 184, 98), 40), .4), None, (x, y, .025), (0, .1, a)) for x, y, a in ((-.07, .045, .4), (-.045, -.046, 1.2), (.025, .046, 2.2))]; ball(-.018, .0, .030, .0135, mat('yolk', (250, 176, 40), .12, sss=.3, coat=.8), .02, 5); simmer(.081, .045, .001, .021); cup(.081, -.004, .001, .02, (238, 176, 190)); beef(.07, .092, -.012, .004, .008, 5); pickles(.073, -.048, .006); shreds(.068, .095, -.068, -.056, .005, 70, mat('beni', (214, 34, 54), .3), .007)
@dish
def ebifurai():
    box(.21, .15, (246, 240, 226), RED, [bar(-.026, -.075, .075)]); rice(-.099, -.03, -.071, .071, .004); sesame(-.093, -.036, -.064, .064, .0095, 70); ume(-.064, .0, .0125); shreds(-.02, .1, .0, .07, .005, 330, CABB()); [shrimp(.028, .052 - .0275 * i, .018 + .001 * i, .08 - .03 * i, .045) for i in range(3)]; cup(.0, -.052, .001, .019, (150, 196, 150)); ball(.0, -.052, .011, .0135, mat('tar', (250, 244, 214), .4, (236, 228, 190), 160, .7, sss=.2), .2, 5); disc(.036, -.054, .012, .0125, .0045, mat('lem', (250, 222, 70), .35), (.35, .2, 0)); [ball(.062 + .019 * i, -.054, .012, .0092, mat('tom', (214, 40, 30), .15, coat=.6), .03) for i in range(2)]; broccoli(.092, -.052, .013)
@dish
def sakeikura():
    box(.21, .15, BLK, GOLD, []); rice(-.099, .099, -.071, .071, .003); [salmon(-.064 + .052 * i, .022 - .004 * i, .013, 1.25, .034, .019) for i in range(3)]; g = ico('iku', 3, .0038); q = mat('iku', (240, 92, 34), .1, coat=.8, sss=.3); [add(g, q, (.066 + R.gauss(0, .013), .0 + R.gauss(0, .026), .0115 + abs(R.gauss(0, .003))), (0, 0, 0)) for _ in range(330)]; shreds(-.09, .03, -.066, -.036, .009, 260, mat('kin', (250, 208, 76), .4, sss=.2), .013); disc(-.02, -.048, .013, .0112, .0045, mat('lot', (232, 214, 178), .4, (214, 190, 150), 90), (.15, -.2, .4), 8); add(rbox('shiso', .017, .0125, .0008, mat('shiso', (64, 118, 52), .5, (44, 92, 40), 90, .7), .7, .001, 40), None, (.036, -.05, .013), (0, 0, .5)); scatter(ico('pea', 2, .003), mat('pea', (110, 168, 60), .35), -.08, .02, -.06, -.04, .0135, 10)
@dish
def sukeroku():
    box(.21, .15, BLK, BLK, [bar(.012, -.075, .075)])
    for i in range(6): add(rbox('ina', .0215, .0155, .014, mat('ina', (190, 124, 58), .3, (150, 88, 36), 60, .6, coat=.4), .45, .0016, 14, 6, seed=i), None, (-.076 + .044 * (i % 2) + .002, .048 - .048 * (i // 2), .014), (0, 0, .25)); 
    m = mat('rice', (244, 242, 234), .32, (232, 230, 222), 90, sss=.25)
    for i in range(6):
        x, y = .036 + .044 * (i % 2), .048 - .048 * (i // 2); disc(x, y, .0, .0205, .022, mat('nori', (22, 30, 24), .5, (38, 48, 38), 200, .6)); disc(x, y, .021, .0188, .0016, m); g = bpy.data.meshes.get('grain') or blob('grain', 2, lambda d: Vector((d.x * .0031, d.y * .00135, d.z * .00125)), None); [add(g, m, (x + r * math.cos(a), y + r * math.sin(a), .0232), (R.uniform(-.4, .4), 0, a)) for a, r in ((R.uniform(0, 6.3), R.uniform(.010, .0175)) for _ in range(150))]
        for (dx, dy, c, s) in ((-.004, .003, 'egg', .0048), (.004, .004, 'cuc', .004), (.0, -.004, 'kan', .0042), (.0062, -.003, 'crab', .0036)): add(rbox(c + 'c', s, s, .0016, mat(c + 'm', {'egg': (250, 208, 84), 'cuc': (96, 150, 70), 'kan': (104, 62, 32), 'crab': (226, 74, 60)}[c], .35), .4, .0004), None, (x + dx, y + dy, .0236), (0, 0, R.uniform(0, 1)))
    shreds(-.012, .008, -.07, -.05, .006, 60, mat('gari', (244, 190, 190), .35, sss=.2), .008)
# bowls of the noodle stand: the height 0 is the broth, the rim lies 16 mm above it (dishes.py cuts the round piece out)
def bowl(broth=(96, 48, 18)):
    n = 72; V, F = [], []; P = ((.0715, .016), (.0700, .0165), (.0686, .015), (.0660, .004), (.0640, -.004)); [V.append((r * math.cos(i / n * 6.2832), r * math.sin(i / n * 6.2832), z)) for r, z in P for i in range(n)]; F = [(k * n + i, k * n + (i + 1) % n, k * n + n + (i + 1) % n, k * n + n + i) for k in range(len(P) - 1) for i in range(n)]; me = bpy.data.meshes.new('bw'); me.from_pydata(V, [], F); me.shade_smooth(); add(me, mat('bwl', (236, 232, 220), .12, coat=.8)); disc(0, 0, -.004, .068, .004, mat('broth', broth, .06, tuple(int(v * .72) for v in broth), 26, coat=.9))
    for _ in range(26): r = R.uniform(.0, .06); a = R.uniform(0, 6.3); add(ico('oil', 2), mat('oil', tuple(min(255, int(v * 1.5 + 20)) for v in broth), .05, coat=1), (r * math.cos(a), r * math.sin(a), .0001), (0, 0, 0), (k := R.uniform(.0008, .003), k, .0002))
def noodles(n=9, w=.0046, col=(246, 238, 214)): # broad flat noodles in bundles, dipping in and out of the broth
    m = mat('kisi', col, .2, (236, 224, 192), 30, sss=.3, coat=.5)
    for b in range(n):
        a = R.uniform(0, 6.3); off = R.uniform(-.034, .034); bend = R.uniform(-9, 9); ph = R.uniform(0, 6.3); lift = .0006 + b * .0007
        for q in range(5):
            o_ = off + (q - 2) * w * 2.02; L_ = math.sqrt(max(0, .0615 ** 2 - o_ * o_)); V, F = [], []; N_ = 34
            for i in range(N_ + 1):
                t = i / N_ * 2 - 1; x = t * L_; y = o_ + bend * .5 * (x * x - .0012) + .0016 * math.sin(x * 130 + ph + q * .35); r = math.hypot(x, y); k = min(1, .0620 / max(r, 1e-6)); x *= k; y *= k; z = lift + .0030 * math.sin(x * 95 + ph + q * .22) - .020 * max(0, (r - .040) / .022) ** 2 + .0006 * q; roll = .32 * math.sin(x * 60 + q + ph)
                for s_ in (-1, -.35, .35, 1): V.append((x, y + s_ * w, z + s_ * w * roll * .45 - (.0009 if abs(s_) == 1 else 0)))
            F = [(i * 4 + j, (i + 1) * 4 + j, (i + 1) * 4 + j + 1, i * 4 + j + 1) for i in range(N_) for j in range(3)]; me = bpy.data.meshes.new('nd'); me.from_pydata(V, [], F); me.shade_smooth(); add(me, m, (0, 0, 0), (0, 0, a))
def leeks(x, y, r, z, n): [disc(x + q * math.cos(a), y + q * math.sin(a), z + R.uniform(0, .002), R.uniform(.0026, .0042), .0024, mat('neg%d' % (i % 2), [(206, 226, 160), (96, 156, 60)][i % 2], .35, sss=.2), (R.uniform(-.6, .6), R.uniform(-.6, .6), 0)) for i, (a, q) in enumerate((R.uniform(0, 6.3), r * math.sqrt(R.random())) for _ in range(n))]
def flakes(x, y, z, r, n): # shaved bonito, curled
    for i in range(n):
        l = R.uniform(.006, .013); w = R.uniform(.003, .006); c = R.uniform(-60, 60); V = [(s * l, t * w, (s * l) ** 2 * c + .0012 * math.sin(t * 3 + i)) for s in (-1, -.5, 0, .5, 1) for t in (-1, 0, 1)]; me = bpy.data.meshes.new('fl'); me.from_pydata(V, [], [(a_ * 3 + b_, a_ * 3 + 3 + b_, a_ * 3 + 4 + b_, a_ * 3 + 1 + b_) for a_ in range(4) for b_ in range(2)]); me.shade_smooth(); a = R.uniform(0, 6.3); q = r * math.sqrt(R.random()); add(me, mat('bon%d' % (i % 3), [(214, 160, 128), (186, 120, 92), (232, 190, 160)][i % 3], .45, spec=.4), (x + q * math.cos(a), y + q * math.sin(a), z + (r - q) * .45 + R.uniform(0, .004)), (R.uniform(-.8, .8), R.uniform(-.8, .8), a))
def spinach(x, y, z, a): [add(rbox('sp%d' % i, .013, .0036, .0024, mat('spi%d' % (i % 2), [(44, 96, 34), (70, 128, 48)][i % 2], .3, (30, 70, 26), 120, .8, coat=.3), .5, .0012, 40, 5, .2, i), None, (x + R.uniform(-.004, .004) - math.sin(a) * i * .0032, y + math.cos(a) * i * .0032, z + R.uniform(0, .003)), (R.uniform(-.2, .2), 0, a + R.uniform(-.25, .25))) for i in range(6)]
@dish
def kishimen():
    bowl(); noodles(); spinach(-.034, -.010, .009, .3); add(rbox('kama1', .0165, .0105, .0032, mat('kamw', (248, 246, 240), .3, sss=.3), .5), None, (.030, -.028, .0115), (.15, .1, .6)); add(rbox('kama2', .0168, .0030, .0034, mat('kamp', (238, 120, 150), .32), .5), None, (.0245, -.0205, .0118), (.15, .1, .6)); add(rbox('age', .0205, .0165, .0042, mat('age', (212, 158, 78), .5, (176, 114, 48), 120, .7, coat=.2), .2, .0014, 26), None, (.030, .022, .011), (.1, .05, .35)); leeks(-.018, .036, .014, .010, 40); flakes(-.004, .004, .011, .022, 95)
@dish
def tenkishi():
    bowl((84, 40, 14)); noodles(9); [shrimp(-.006 + .012 * i, .012 - .026 * i, .0165 + .001 * i, .55 - .1 * i, .038) for i in range(2)]; spinach(-.038, -.012, .009, 1.0); leeks(.030, .032, .013, .010, 44); add(rbox('kama1', .0150, .0100, .0032, mat('kamw', (248, 246, 240), .3, sss=.3), .5), None, (-.022, -.040, .0105), (.1, .1, -.3)); add(rbox('kama2', .0153, .0028, .0034, mat('kamp', (238, 120, 150), .32), .5), None, (-.0245, -.0330, .0108), (.1, .1, -.3))
# ---- each dish is taken off as a shape that stands up: how high every spot is, its colour with the shade between the pieces, which way it faces and how shiny it is
def shape(z, W=.21, H=.15): # a sheet of points pulled up to those heights, thinned out where it is flat; returns the fine one and the one for a distance
    from PIL import Image as I_; import numpy as np; res = []
    for nx, ny, want in ((168, 120, 4300), (70, 50, 620)):
        q = np.asarray(I_.fromarray(z.astype(np.float32)).resize((nx + 1, ny + 1), I_.BILINEAR if nx > 100 else I_.BOX)); X = np.linspace(-W / 2, W / 2, nx + 1); Y = np.linspace(H / 2, -H / 2, ny + 1); V = [(X[i], Y[j], float(q[j, i])) for j in range(ny + 1) for i in range(nx + 1)]; F = [(j * (nx + 1) + i, (j + 1) * (nx + 1) + i, (j + 1) * (nx + 1) + i + 1, j * (nx + 1) + i + 1) for j in range(ny) for i in range(nx)]
        me = bpy.data.meshes.new('h'); me.from_pydata(V, [], F); o = bpy.data.objects.new('h', me); bpy.context.scene.collection.objects.link(o); t = o.modifiers.new('t', 'TRIANGULATE'); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = want / (nx * ny * 2); m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); m.calc_loop_triangles(); res.append((np.array([v.co[:] for v in m.vertices], np.float32), np.array([t_.vertices[:] for t_ in m.loop_triangles], np.int32))); o.hide_render = True
    return res
import numpy as np; TW, TH = 1280, 914 # rendered twice as fine as it is kept
for n, f in D.items():
    if ONLY and n not in ONLY: continue
    s = reset(); MT.clear(); R.seed(sum(map(ord, n))); f(); cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = .21; o = bpy.data.objects.new('c', cam); o.location = (0, 0, .5); s.collection.objects.link(o); s.camera = o; s.render.resolution_x, s.render.resolution_y = TW, TH; s.cycles.samples = 90; s.cycles.use_denoising = False; s.render.film_transparent = False
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1; VL = s.view_layers[0]
    VL.use_pass_normal = VL.use_pass_position = VL.use_pass_diffuse_direct = VL.use_pass_diffuse_indirect = VL.use_pass_diffuse_color = True; a = VL.aovs.add(); a.name = 'ro'; a.type = 'VALUE'
    for m in bpy.data.materials:
        if m.use_nodes and 'Principled BSDF' in m.node_tree.nodes: b = m.node_tree.nodes['Principled BSDF']; b.inputs['Subsurface Weight'].default_value = 0; q = m.node_tree.nodes.new('ShaderNodeOutputAOV'); q.aov_name = 'ro'; q.inputs['Value'].default_value = b.inputs['Roughness'].default_value * (1 - .72 * b.inputs['Coat Weight'].default_value)
    s.render.image_settings.media_type = 'MULTI_LAYER_IMAGE'; s.render.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; s.render.image_settings.color_depth = '32'; s.render.filepath = os.path.join(OUT, 'shape_' + n + '.exr'); bpy.ops.render.render(write_still=True); print('ok', n, len(bpy.data.objects), flush=True)
