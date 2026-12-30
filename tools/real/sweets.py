# Sweets and noodles for the pictures on souvenir boxes, modelled and rendered with Blender on a plate or a board, seen at a slant:
#   python sweets.py OUTDIR [name ...]      writes OUTDIR/sweet_NAME.png (POSTER=1: post_NAME.png for prints.py).  The kinds are what such shops sell around Nagoya; shapes and arrangement are our own.
import os, sys, math
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'food.py'), encoding='utf8').read(); exec(src[:src.index('# ---- each dish is taken off as a shape')])
D = {}; Rn = R.uniform
def rnd(x, y, z, r, h, m, rot=(0, 0, 0), e=.35, wob=.02, n=40, seed=0): # a round flat thing with a soft rim
    def f(d): a = math.atan2(d.y, d.x); k = math.hypot(d.x, d.y); q = r * (1 + wob * noise.noise(Vector((math.cos(a) * 2 + seed, math.sin(a) * 2, seed)))); s = min(1, k * 1.35); return Vector((d.x / max(k, 1e-6) * q * s, d.y / max(k, 1e-6) * q * s, (1 if d.z > 0 else -1) * h * (1 - s ** 6) ** .5 + .0012 * noise.noise(d * n * .12 + Vector((seed, 0, 0)))))
    return add(blob('rd' + str(Rn(0, 1)), 5, f, m), None, (x, y, z), rot)
def block(x, y, z, w, d, h, m, rot=0, r=.12, rough=.0004, tilt=0): return add(rbox('bk' + str(Rn(0, 1)), w, d, h, m, r, rough, 20, 5, seed=Rn(0, 9)), None, (x, y, z), (tilt, 0, rot))
def sweet(f): D[f.__name__] = f; return f
AZ = lambda: mat('azuki', (74, 26, 30), .3, (46, 14, 18), 170, .8, coat=.4)
def beans(x, y, z, r, n): m = AZ(); g = bpy.data.meshes.get('bean') or blob('bean', 2, lambda d: Vector((d.x * .0042, d.y * .0029, d.z * .0028)), None); [add(g, m, (x + q * math.cos(a), y + q * math.sin(a), z + Rn(0, .003)), (Rn(-1, 1), Rn(-1, 1), a)) for a, q in ((Rn(0, 6.3), r * math.sqrt(Rn(0, 1))) for _ in range(n))]
@sweet
def ebisen():
    m = mat('sen', (236, 178, 138), .42, (214, 128, 86), 60, .9, coat=.25); m2 = mat('sen2', (226, 110, 74), .5, (200, 84, 50), 90)
    for i, (x, y, z, t) in enumerate(((-.045, .012, .004, 0), (-.02, .035, .006, .1), (.03, .03, .005, 0), (.052, -.005, .008, -.18), (.0, -.004, .013, .12), (-.03, -.032, .010, .2), (.026, -.036, .012, -.1))): rnd(x, y, z, .031, .0032, m, (t, t * .7, i), wob=.09, seed=i * 3.1); [block(x + Rn(-.017, .017), y + Rn(-.017, .017), z + .0036, .0042, .0013, .0011, m2, Rn(0, 3), .5) for _ in range(12)]
@sweet
def uiro():
    C = [((250, 248, 240), (242, 238, 226)), ((238, 176, 186), (228, 156, 170)), ((150, 176, 92), (130, 158, 74)), ((112, 62, 34), (92, 48, 26)), ((96, 40, 48), (78, 28, 36))]
    for i, (a, b) in enumerate(C): m = mat('ui%d' % i, a, .16, b, 30, .05, sss=.35, coat=.55); [block(-.064 + i * .032, .020 - .036 * j, .013, .0135, .0155, .013, m, .03 * (i - 2), .14) for j in range(2)]
@sweet
def onimanju():
    m = mat('om', (244, 214, 120), .3, (232, 194, 92), 60, .3, sss=.3, coat=.35); q = mat('imo', (250, 190, 60), .35, (240, 168, 40), 80, sss=.3); s = mat('imos', (120, 40, 70), .4)
    for x, y in ((-.042, .02), (.012, .03), (.050, -.006), (-.018, -.026)): rnd(x, y, .013, .026, .014, m, (0, 0, Rn(0, 6)), wob=.12, seed=x * 90); [(block(x + r * math.cos(a), y + r * math.sin(a), .023 - r * r * 16, .0048, .0044, .0044, q, Rn(0, 3), .3), block(x + r * math.cos(a) + .003, y + r * math.sin(a), .0255 - r * r * 16, .003, .0042, .0009, s, Rn(0, 3), .4)) for a, r in ((k * .62, .004 + .0021 * k) for k in range(10))]
@sweet
def ogura():
    m = mat('ck', (222, 168, 92), .55, (196, 134, 62), 90, .7); c = mat('crm', (252, 244, 222), .35, sss=.3)
    for x, y, z, a, t in ((-.044, .016, 0, .3, 0), (.022, .030, 0, -.2, 0), (.050, -.020, 0, .5, 0), (-.012, -.028, 0, .1, 0), (.004, .004, .018, .9, .0)): block(x, y, z + .005, .024, .0165, .0042, m, a, .16); block(x, y, z + .0115, .0225, .0150, .0042, c, a, .2); beans(x, y, z + .0125, .014, 26); block(x, y, z + .0190, .024, .0165, .0042, m, a, .16)
@sweet
def monaka():
    m = mat('mo', (238, 206, 150), .6, (222, 178, 112), 70, .4)
    for i, (x, y, z, t) in enumerate(((-.045, .014, .012, 0), (.012, .028, .012, 0), (.050, -.012, .012, .1), (-.012, -.026, .014, 0))): rnd(x, y, z, .025, .009, m, (t, 0, i), wob=.0); [rnd(x + .012 * math.cos(k * 1.2566 + i), y + .012 * math.sin(k * 1.2566 + i), z + .0085, .0068, .0022, m) for k in range(5)]
    rnd(.018, -.050, .006, .025, .007, m); beans(.018, -.050, .012, .019, 90)
def fin(col, col2, nm):
    m = mat(nm, col, .45, col2, 110, .6, coat=.15); e = mat(nm + 'e', tuple(int(v * .72) for v in col), .5, tuple(int(v * .6) for v in col2), 90, .5)
    for x, y, z, a in ((-.045, .020, 0, .2), (.012, .034, 0, -.15), (.052, .000, 0, .5), (-.030, -.026, 0, -.2), (.026, -.030, 0, .1), (.0, .004, .019, .6)): block(x, y, z + .007, .026, .0135, .0075, e, a, .2); block(x, y, z + .0145, .0235, .0115, .0036, m, a, .25)
@sweet
def matcha(): fin((104, 128, 56), (82, 106, 40), 'ma')
@sweet
def financier(): fin((222, 160, 76), (200, 132, 50), 'fi')
@sweet
def castella():
    y_ = mat('ca', (250, 206, 92), .6, (244, 192, 74), 260, .8); b = mat('cb', (120, 58, 24), .3, (96, 44, 18), 60, coat=.3)
    for i in range(5): block(-.056 + i * .027, .004 + .002 * i, .024, .0115, .030, .021, y_, .05, .1); block(-.056 + i * .027, .004 + .002 * i, .0455, .0117, .0302, .0024, b, .05, .14)
@sweet
def baum():
    for i in range(12): r0 = .020 + i * .0028; m = mat('bm%d' % (i % 2), [(250, 220, 150), (206, 142, 70)][i % 2], .5, [(244, 208, 132), (184, 118, 50)][i % 2], 120, .3); bpy.ops.mesh.primitive_torus_add(location=(-.004, .004, .016), major_radius=r0, minor_radius=.0022 if i % 2 == 0 else .0009, major_segments=90, minor_segments=8); o = bpy.context.object; o.scale = (1, 1, 7 if i % 2 == 0 else 16); o.data.materials.append(m); [setattr(p, 'use_smooth', True) for p in o.data.polygons]
    bpy.ops.mesh.primitive_torus_add(location=(-.004, .004, .016), major_radius=.054, minor_radius=.0022, major_segments=90, minor_segments=8); o = bpy.context.object; o.scale = (1, 1, 7); o.data.materials.append(mat('sug', (252, 248, 240), .25, coat=.5))
@sweet
def rusk():
    m = mat('ru', (232, 190, 122), .7, (206, 150, 82), 200, 1); c = mat('rc', (128, 70, 34), .5, (90, 46, 22), 60); s = mat('rs', (250, 246, 236), .3)
    for i, (x, y, z, a, t) in enumerate(((-.05, .02, .005, .2, 0), (-.004, .036, .005, -.3, 0), (.044, .018, .005, .4, .0), (-.026, -.020, .012, .0, .2), (.024, -.024, .012, -.4, .15), (.004, .006, .020, .8, .1))): block(x, y, z, .022, .0165, .0044, c, a, .4, .0012, t); block(x, y, z + .001, .0205, .0150, .0046, m, a, .4, .0012, t); g = ico('sg', 1, .0009); [add(g, s, (x + Rn(-.016, .016), y + Rn(-.011, .011), z + .0062 + (y * 0)), (0, 0, 0)) for _ in range(90)]
@sweet
def mame():
    L = [((206, 150, 84), (176, 118, 56)), ((120, 150, 70), (96, 126, 50)), ((250, 244, 232), (238, 226, 204)), ((110, 50, 34), (84, 36, 24)), ((236, 176, 184), (222, 150, 164))]; M = [mat('mm%d' % i, a, .35, b, 60, .4, coat=.3) for i, (a, b) in enumerate(L)]; g = blob('mmb', 3, lambda d: Vector((d.x * .0064, d.y * .0054, d.z * .0050)), None)
    for i in range(420): a, q = Rn(0, 6.3), .058 * math.sqrt(Rn(0, 1)); add(g, M[i % 5], (q * math.cos(a), q * math.sin(a), .004 + Rn(0, 1) * .026 * (1 - (q / .064) ** 2)), (Rn(-1, 1), Rn(-1, 1), a))
@sweet
def cookie():
    m = mat('ko', (214, 154, 84), .6, (188, 122, 56), 120, .9); c = mat('kc', (58, 30, 20), .25, coat=.4)
    for i, (x, y, z) in enumerate(((-.044, .018, .005), (.010, .034, .005), (.052, .004, .005), (-.020, -.028, .009), (.030, -.030, .010), (.004, .002, .016))): rnd(x, y, z, .027, .0056, m, (Rn(-.1, .1), Rn(-.1, .1), i), wob=.06, seed=i * 2.3); [block(x + Rn(-.017, .017), y + Rn(-.017, .017), z + .0052, .0031, .0027, .0024, c, Rn(0, 3), .3) for _ in range(9)]
@sweet
def pudding():
    p = mat('pu', (250, 214, 116), .16, (246, 204, 98), 30, sss=.4, coat=.6); c = mat('pc', (92, 38, 12), .06, coat=1)
    def f(d): z = d.z; k = min(1, math.hypot(d.x, d.y) * 1.3); r = .040 - .011 * (z * .5 + .5); a = math.atan2(d.y, d.x); return Vector((r * k * math.cos(a), r * k * math.sin(a), (1 if z > 0 else -1) * .024 * (1 - k ** 10) ** .3))
    add(blob('pud', 5, f, p), None, (0, .004, .025)); rnd(0, .004, .0485, .0290, .0028, c); [rnd(.030 * math.cos(a), .004 + .030 * math.sin(a), .040 - .012 * k, .0055, .013 + .004 * k, c, (0, 0, 0)) for k, a in enumerate((-1.9, -1.2, .2))]
@sweet
def tsuke(): # flat noodles with red miso
    bowl((120, 44, 16)); noodles(10); leeks(-.014, .030, .016, .011, 60); [add(rbox('tk%d' % i, .013, .009, .006, mat('tori', (222, 176, 130), .45, (190, 134, 84), 90, .6), .4, .0014, 20, seed=i), None, (.024 + .016 * (i % 2), -.012 + .017 * i, .013), (0, .1, i)) for i in range(3)]; ball(-.026, -.016, .012, .0125, mat('yolk', (250, 176, 40), .12, sss=.3, coat=.8), .02, 5)
BG = dict(ebisen=1, uiro=2, onimanju=3, ogura=0, monaka=1, matcha=2, financier=0, castella=3, baum=0, rusk=2, mame=1, cookie=3, pudding=0, tsuke=3)
for n, f in D.items():
    if ONLY and n not in ONLY: continue
    s = reset(); MT.clear(); R.seed(sum(map(ord, n))); f(); s.render.film_transparent = False; k = BG[n]
    top = [(236, 230, 218), (30, 28, 30), (196, 160, 112), (74, 44, 28)][k]; bpy.ops.mesh.primitive_plane_add(size=1.2, location=(0, 0, -.006)); bpy.context.object.data.materials.append(mat('table', top, .5, tuple(int(v * .84) for v in top), 9, .1, stripes=14 if k > 1 else None))
    if n != 'tsuke': rnd(0, 0, -.0035, .088, .0035, mat('plate', [(250, 250, 248), (64, 66, 70), (240, 238, 230), (232, 226, 210)][k], .18, coat=.5), wob=.0)
    c = bpy.data.cameras.new('c'); c.lens = 62; c.dof.use_dof = True; c.dof.focus_distance = .335; c.dof.aperture_fstop = 5.6; o = bpy.data.objects.new('c', c); a = math.radians(50); o.location = (0, -.335 * math.cos(a), .335 * math.sin(a) + .008); o.rotation_euler = (math.pi / 2 - a, 0, 0); s.collection.objects.link(o); s.camera = o
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, .97, .93, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .42
    for p, e, z in (((-.25, .30, .38), 2.9, .22), ((.35, .1, .3), .9, .3)): l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = z; q = bpy.data.objects.new('l', l); q.location = p; q.rotation_euler = (Vector((0, 0, 0)) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(q)
    s.render.resolution_x, s.render.resolution_y = 720, 512; s.cycles.samples = 48; s.render.filepath = os.path.join(OUT, 'sweet_' + n + '.png')
    if os.environ.get('POSTER'): s.render.resolution_x, s.render.resolution_y = 1280, 720; c.lens = 58; c.shift_x = -.17; c.dof.aperture_fstop = 4; s.cycles.use_denoising = True; s.render.filepath = os.path.join(OUT, 'post_' + n + '.png') # wide, the plate to the right, room for words at the left
    bpy.ops.render.render(write_still=True); print('ok', n, flush=True)
