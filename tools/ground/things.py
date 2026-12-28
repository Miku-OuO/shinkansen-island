"""blender -b -P things.py -- OUT  (or python3 with the bpy package): cars as they stand in Japanese streets, a street lamp, a signal and railings, modelled as cages, smoothed and shaded in Blender.
Generic shapes after the usual sizes of each kind (no maker's design). Result: things.bin = corners (x forward, y up, z right; mm), way they look, part, shade."""
import bpy, bmesh, sys, math, json, gzip, os, numpy as np
OUT = sys.argv[-1]; bpy.ops.wm.read_factory_settings(use_empty=True); SC = bpy.context.scene; RES = []
# people: 8 skin 9 hair 10 coat 11 left leg 12 right leg 13 left arm 14 right arm 15 shoes and bag (the page swings legs and arms)
# parts: 0 paint 1 glass 2 black (tyres, seams, grille) 3 grey metal 4 head lamp 5 tail lamp 6 taxi sign 7 lamp head 8 number plate / white
def newmesh(name, V, F, M, smooth=True, sub=0, crease=()):
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); [me.materials.append(bpy.data.materials.get(f'm{k}') or bpy.data.materials.new(f'm{k}')) for k in range(16)]; me.validate()
    for p, m in zip(me.polygons, M): p.material_index = m; p.use_smooth = smooth
    o = bpy.data.objects.new(name, me); SC.collection.objects.link(o); return o
def car(name, L, W, H, belt, hood, cowl, roof0, roof1, tail, wr, sill=.2, boxy=0., nose=.72, deck=None, fr=.17, rr=.17):
    # stations along the car (x from the rear, 0, to the front, L): half width factor, bottom, belt and roof height
    hw = W / 2; tl = deck if deck else belt; X = [(0, .80, sill + .16, sill + .3, None), (.05, .93, sill + .08, tl - .04, None), (.22, .985, sill, tl, None), (tail, 1, sill, tl if deck else belt, None if deck else belt + .02), (roof1, 1, sill, belt, H - .03), ((roof0 + roof1) / 2, 1, sill, belt, H), (roof0, 1, sill, belt, H - .05), (cowl, .995, sill, belt - .02, belt + .0), (cowl + (L - cowl) * .5, .97, sill, (belt + hood) / 2, None), (L - .22, .92, sill + .02, hood, None), (L - .05, .80, sill + .1, hood - .16, None), (L, .62, sill + .18, hood - .3, None)]
    V, F, M = [], [], []; R = []
    for x, k, b, t, r in X: # a ring from the bottom right up over the top to the bottom left
        w = hw * k; top = r if r else t; g = (hw - (.13 if not boxy else .06)) if r and r > t + .1 else w * .9; q = [(-w * .9, b), (-w, b + (t - b) * .45), (-w * .985, t), (-(g if r and r > t + .1 else w * .93), (t + top) / 2 if r and r > t + .1 else t + .006), (-g * .86, top - .02 if r and r > t + .1 else t + .014), (0, top + (.015 if r and r > t + .1 else .035)), (g * .86, top - .02 if r and r > t + .1 else t + .014), ((g if r and r > t + .1 else w * .93), (t + top) / 2 if r and r > t + .1 else t + .006), (w * .985, t), (w, b + (t - b) * .45), (w * .9, b)]
        R.append(len(V)); V += [(x - L / 2, z, y) for z, y in q]
    n = 11
    for i in range(len(X) - 1):
        a, b = R[i], R[i + 1]; cab = X[i][4] and X[i + 1][4] and (X[i][4] > X[i][3] + .1 or X[i + 1][4] > X[i + 1][3] + .1); ws = cab and not (X[i][4] > X[i][3] + .1 and X[i + 1][4] > X[i + 1][3] + .1)
        rear = not deck and i == 2 and False
        for j in range(n):
            k = (j + 1) % n; m = 0
            if cab and j in (2, 3, 6, 7): m = 1 if not (j in (3, 6) and not ws) or ws else 1
            if ws and j in (4, 5): m = 1
            if j == 10: m = 2
            F.append((a + j, a + k, b + k, b + j)); M.append(m)
    F.append(tuple(R[0] + j for j in range(n))); M.append(0); F.append(tuple(R[-1] + j for j in range(n))[::-1]); M.append(0)
    o = newmesh(name, V, F, M); md = o.modifiers.new('s', 'SUBSURF'); md.levels = 1; md.render_levels = 1
    P = [o]; 
    def slab(x0, x1, z0, z1, y0, y1, m, sm=False): v = [(x - L / 2, z, y) for x in (x0, x1) for z in (z0, z1) for y in (y0, y1)]; f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; P.append(newmesh('b', v, f, [m] * 6, sm))
    for s in (-1, 1): # lamps, mirrors, wheels
        slab(L - .30, L - .055, s * hw * .56, s * hw * .84, hood - .24, hood - .09, 4); slab(.035, .2, s * hw * .66, s * hw * .9, tl - .3 if deck else belt - .32, tl - .1 if deck else belt - .04, 5); slab(cowl - .28, cowl - .12, s * (hw + .02), s * (hw + .2), belt + .02, belt + .17, 0)
        for x in (L * fr if False else .78, L - .82):
            v, f, m = [], [], []; N = 14
            for z in (s * (hw - .2), s * (hw + .012)):
                for q in range(N): a = 2 * math.pi * q / N; v.append((x - L / 2 + math.cos(a) * wr, z, wr + math.sin(a) * wr))
            for q in range(N): f.append((q, (q + 1) % N, N + (q + 1) % N, N + q)); m.append(2)
            c = len(v); v += [(x - L / 2 + math.cos(2 * math.pi * q / N) * wr * .62, s * (hw + .02), wr + math.sin(2 * math.pi * q / N) * wr * .62) for q in range(N)]; f.append(tuple(N + q for q in range(N))); m.append(2); f.append(tuple(c + q for q in range(N))); m.append(3); P.append(newmesh('w', v, f, m, False))
    slab(L - .06, L + .005, -.17, .17, sill + .2, sill + .36, 8); slab(-.012, .04, -.17, .17, tl - .42 if deck else belt - .5, tl - .26 if deck else belt - .34, 8); slab(L - .1, L - .012, -hw * .5, hw * .5, hood - .22, hood - .12, 2)
    return P, L
def join(P, name, side=False):
    bpy.ops.object.select_all(action='DESELECT')
    for o in P:
        bpy.context.view_layer.objects.active = o; o.select_set(True)
        for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.context.view_layer.objects.active = P[0]; bpy.ops.object.join(); o = P[0]; o.name = name
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def give(o): # corners with their own normal where faces meet at an edge; shade = how open to the sky a spot is
    me = o.data; bpy.context.view_layer.update(); deps = bpy.context.evaluated_depsgraph_get(); from mathutils import Vector; from mathutils.bvhtree import BVHTree; bv = BVHTree.FromObject(o, deps); loc = {}; P, N, K, A, I = [], [], [], [], []; cn = me.corner_normals; dirs = [Vector((math.cos(a) * math.sin(e), math.sin(a) * math.sin(e), math.cos(e))) for e in (.35, .9, 1.35) for a in [2 * math.pi * k / 8 for k in range(8)]]
    for p in me.polygons:
        for l in p.loop_indices:
            v = me.vertices[me.loops[l].vertex_index].co; n = cn[l].vector if p.use_smooth else p.normal; k = (tuple(round(c * 1000) for c in v), tuple(round(c * 40) for c in n), p.material_index)
            if k not in loc:
                loc[k] = len(P); P.append((v.x, v.z, v.y)); N.append((n.x, n.z, n.y)); K.append(p.material_index); q = v + n * .03; w = [(max(0, d.dot(n)), d) for d in dirs]; s = sum(a for a, _ in w); hit = sum(a for a, d in w if a > 0 and (bv.ray_cast(q, d, 3.)[0] is not None)); dn = max(0., -n.z); A.append(max(.15, (1 - hit / s if s > .3 else .45) * (1 - .45 * dn) * min(1., .45 + v.z * .9)))
            I.append(loc[k])
    I = np.array(I).reshape(-1, 3)[:, ::-1]; return np.array(P), np.array(N), np.array(K), np.array(A), I.ravel()
SET = []; LOW = []
def done(P, name):
    o = join(P, name); SET.append((name, *give(o)))
    if name in ('hatch', 'sedan', 'mini', 'kei', 'taxi'): # the same with few faces, for those that always stand far from the line
        md = o.modifiers.new('d', 'DECIMATE'); md.ratio = .2; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='d'); LOW.append((name + ' low', *give(o))); print(len(LOW[-1][5]) // 3, 'low', end=' ')
    bpy.data.objects.remove(o); print(name, len(SET[-1][1]), 'corners', len(SET[-1][5]) // 3, 'triangles')
done(car('hatch', 3.95, 1.69, 1.5, .95, .82, 2.95, 2.25, .55, .22, .30)[0], 'hatch')
done(car('sedan', 4.55, 1.76, 1.45, .93, .80, 3.25, 2.5, 1.25, .75, .315, deck=.98)[0], 'sedan')
done(car('mini', 4.7, 1.72, 1.85, 1.08, .98, 4.0, 3.15, .4, .16, .32, boxy=1)[0], 'mini')
done(car('kei', 3.4, 1.48, 1.86, 1.02, .95, 3.12, 2.55, .3, .12, .28, boxy=1)[0], 'kei')
P, L = car('taxi', 4.4, 1.7, 1.72, 1.0, .9, 3.45, 2.65, .5, .2, .31, boxy=1); v = [(x, z, y) for x in (.02, .32) for z in (-.2, .2) for y in (1.72, 1.86)]; P.append(newmesh('s', v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], [6] * 6, False)); done(P, 'taxi')
def tube(pts, r, m=3, N=6):
    v, f = [], []
    for i, (p, q) in enumerate(zip(pts, r)):
        a, b = np.array(pts[max(0, i - 1)]), np.array(pts[min(len(pts) - 1, i + 1)]); d = (b - a) / np.linalg.norm(b - a); s = np.cross(d, (0, 1, 0)); s /= np.linalg.norm(s); t = np.cross(s, d); v += [tuple(np.array(p) + (s * math.cos(2 * math.pi * k / N) + t * math.sin(2 * math.pi * k / N)) * q) for k in range(N)]
    for i in range(len(pts) - 1): f += [(i * N + k, i * N + (k + 1) % N, (i + 1) * N + (k + 1) % N, (i + 1) * N + k) for k in range(N)]
    return newmesh('t', v, f, [m] * len(f))
def bx(x0, x1, z0, z1, y0, y1, m): v = [(x, z, y) for x in (x0, x1) for z in (z0, z1) for y in (y0, y1)]; return newmesh('b', v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], [m] * 6, False)
done([tube([(0, 0, 0), (0, 0, 1.2), (0, 0, 8.2), (.25, 0, 8.85), (.9, 0, 9.1), (1.9, 0, 9.18)], [.1, .085, .055, .05, .045, .04]), bx(-.14, .14, -.14, .14, 0, .5, 3), bx(1.7, 2.6, -.15, .15, 9.12, 9.24, 3), bx(1.85, 2.5, -.11, .11, 9.09, 9.125, 7)], 'lamp')
done([tube([(0, 0, 0), (0, 0, 8.6)], [.15, .11], 3, 8), bx(-.04, 1.1, -.03, .03, 6.0, 6.06, 3), bx(.75, 1.35, -.09, .09, 5.93, 6.02, 3), bx(.8, 1.3, -.07, .07, 5.9, 5.935, 7), bx(-.06, .06, -.75, .75, 8.1, 8.2, 3), bx(-.06, .06, -.75, .75, 7.4, 7.48, 3), bx(-.22, .22, .16, .6, 6.7, 7.3, 3)], 'pole')
def loft(rings, m, N=8): # rings = (x, z, y, half depth, half width)
    v = [(x + math.cos(2 * math.pi * k / N) * a, z + math.sin(2 * math.pi * k / N) * b, y) for x, z, y, a, b in rings for k in range(N)]; f = [(i * N + k, i * N + (k + 1) % N, (i + 1) * N + (k + 1) % N, (i + 1) * N + k) for i in range(len(rings) - 1) for k in range(N)]; f += [tuple(range(N))[::-1], tuple((len(rings) - 1) * N + k for k in range(N))]; return newmesh('l', v, f, [m] * len(f))
def person(woman): # small far figures, 1.7 and 1.6 m tall
    h = 1.6 if woman else 1.71; k = h / 1.71; Q = []; hem = .52 if woman else .80; sw = .185 if woman else .22
    Q.append(loft([(0, 0, hem * k, .15 if woman else .135, .2 if woman else .185), (0, 0, .98 * k, .125, .165), (0, 0, 1.12 * k, .115, .15 if woman else .17), (.01, 0, 1.30 * k, .125, sw - .01), (0, 0, 1.41 * k, .095, sw), (0, 0, 1.455 * k, .06, .09), (0, 0, 1.50 * k, .05, .052)], 10))
    Q.append(loft([(.015, 0, 1.47 * k, .045, .045), (.03, 0, 1.51 * k, .07, .055), (.02, 0, 1.58 * k, .095, .072), (.005, 0, 1.65 * k, .09, .072), (0, 0, 1.70 * k, .05, .04)], 8)); 
    Q.append(loft([(-.045, 0, (1.36 if woman else 1.51) * k, .05, .075), (-.045, 0, 1.55 * k, .07, .085), (-.02, 0, 1.63 * k, .095, .088), (-.008, 0, 1.70 * k, .085, .07), (-.005, 0, 1.735 * k, .04, .035)], 9))
    for sgn, a, b in ((-1, 11, 13), (1, 12, 14)):
        z = sgn * .088; Q.append(loft([(0, z, .84 * k, .085, .085), (.005, z, .5 * k, .058, .058), (-.01, z, .28 * k, .05, .05), (0, z, .07 * k, .036, .036)], a, 6)); Q.append(loft([(.05, z, 0, .125, .045), (.045, z, .05 * k, .115, .042), (0, z, .1 * k, .05, .04)], a, 6))
        z = sgn * (sw + .035); Q.append(loft([(0, z - sgn * .03, 1.40 * k, .05, .05), (-.01, z, 1.12 * k, .044, .042), (.03, z + sgn * .01, .84 * k, .034, .032), (.04, z + sgn * .01, .76 * k, .03, .024)], b, 6))
    if woman: Q.append(bx(-.09, .13, .235, .32, .66, .9, 15))
    else: Q.append(bx(-.24, -.11, -.13, .13, 1.0, 1.4, 15))
    return Q
for z, nm in ((0, 'man'), (1, 'woman')): o = join(person(z), nm); md = o.modifiers.new('d', 'DECIMATE'); md.ratio = .42; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='d'); LOW.append((nm, *give(o))); bpy.data.objects.remove(o); print(nm, len(LOW[-1][5]) // 3, 'triangles')
SET += LOW; H = []; b = b''
for name, P, N, K, A, I in SET: n = len(P); H += [n, len(I)]; b += (P * 500).round().astype(np.int16).tobytes() + (b'\0\0' if (n * 3) % 2 else b'') + np.stack([*(np.clip(N, -1, 1) * 127).round().astype(np.int8).T.view(np.uint8), (K * 16 + np.clip(A * 15, 0, 15)).round().astype(np.uint8)], 1).tobytes() + I.astype(np.uint16).tobytes() + (b'\0\0' if len(I) % 2 else b'')
open(OUT + '/things.bin', 'wb').write(gzip.compress(np.array([len(SET), *H], np.uint32).tobytes() + b, 9)); print(os.path.getsize(OUT + '/things.bin') >> 10, 'KB')
if os.environ.get('SHOT'): import pickle; pickle.dump(SET, open('/tmp/ng/things.pkl', 'wb'))
