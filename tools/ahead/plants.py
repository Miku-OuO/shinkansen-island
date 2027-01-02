"""Plants for the view ahead: scanned plants (Poly Haven, CC0) put together in Blender and taken as pictures from the side: colour + cover, and a second
picture with which way every leaf faces (r, g) and how much sky it sees (b), so the page can light them by the hour.  python3 plants.py PHOTOS OUT ROW [QUICK]
rows: 0 four trees 512x512, 1 four bushes 512x256, 2 four clumps of weeds 512x256"""
import sys, os, math, random, bpy, numpy as np
from mathutils import Vector, Matrix
D, OUT, ROW = sys.argv[1], sys.argv[2], int(sys.argv[3]); Q = len(sys.argv) > 4; os.makedirs(OUT, exist_ok=True); DARK = .0045
S = bpy.context.scene
def clear(): bpy.ops.wm.read_factory_settings(use_empty=True)
def load(a): # the plants of one file, each as one mesh standing on the origin
    b = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{D}/{a}/{a}.gltf'); N = [o for o in bpy.data.objects if o not in b]; R = []
    for o in N:
        if o.type != 'MESH': continue
        m = o.data; m.transform(o.matrix_world); P = np.empty(len(m.vertices) * 3, 'f'); m.vertices.foreach_get('co', P); P = P.reshape(-1, 3); lo, hi = P.min(0), P.max(0); m.transform(Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -max(lo[2], -.02 * (hi[2] - lo[2])) if a.startswith('grass') else -lo[2]))); m['h'] = float(hi[2] - lo[2]); m['w'] = float(max(hi[0] - lo[0], hi[1] - lo[1])); R.append(m)
    for o in N: bpy.data.objects.remove(o)
    return R
def put(m, x, y, s, r, z=0.): o = bpy.data.objects.new('p', m); bpy.context.scene.collection.objects.link(o); o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(r, 4, 'Z') @ Matrix.Scale(s, 4); return o
def dress(mode, size): # every material becomes a lamp that shows one property
    for m in bpy.data.materials:
        if not m.node_tree: continue
        t = m.node_tree; n = t.nodes; out = next((q for q in n if q.type == 'OUTPUT_MATERIAL'), None); pb = next((q for q in n if q.type == 'BSDF_PRINCIPLED'), None)
        if not out or not pb: continue
        for q in [q for q in n if q.name.startswith('zz')]: n.remove(q)
        new = lambda k: (lambda q: (setattr(q, 'name', 'zz' + k), q)[1])(n.new(k)); em, tr, mx = new('ShaderNodeEmission'), new('ShaderNodeBsdfTransparent'), new('ShaderNodeMixShader')
        al = pb.inputs['Alpha']; bc = pb.inputs['Base Color']; L = [] # a leaf's sheet is see-through or black outside the leaves: both count as not there
        for src, lim in ((al.links and al.links[0].from_socket, .4), (bc.links and bc.links[0].from_socket, DARK)):
            if src: gt = new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = lim; t.links.new(src, gt.inputs[0]); L.append(gt)
        if len(L) == 2: mu = new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; t.links.new(L[0].outputs[0], mu.inputs[0]); t.links.new(L[1].outputs[0], mu.inputs[1]); L = [mu]
        if L: t.links.new(L[0].outputs[0], mx.inputs[0])
        else: mx.inputs[0].default_value = 1
        if mode == 'col':
            bc = pb.inputs['Base Color']
            if bc.links: t.links.new(bc.links[0].from_socket, em.inputs[0])
            else: em.inputs[0].default_value = bc.default_value
        elif mode == 'nor':
            g, vt, ma, ad = new('ShaderNodeNewGeometry'), new('ShaderNodeVectorTransform'), new('ShaderNodeVectorMath'), new('ShaderNodeVectorMath'); vt.vector_type = 'NORMAL'; vt.convert_from = 'WORLD'; vt.convert_to = 'CAMERA'; t.links.new(g.outputs['Normal'], vt.inputs[0]); ma.operation = 'MULTIPLY'; ma.inputs[1].default_value = (.5, .5, -.5); ad.operation = 'ADD'; ad.inputs[1].default_value = (.5, .5, .5); t.links.new(vt.outputs[0], ma.inputs[0]); t.links.new(ma.outputs[0], ad.inputs[0]); t.links.new(ad.outputs[0], em.inputs[0])
        else: ao = new('ShaderNodeAmbientOcclusion'); ao.samples = 8; ao.inputs['Distance'].default_value = size * .3; t.links.new(ao.outputs['Color'], em.inputs[0])
        t.links.new(tr.outputs[0], mx.inputs[1]); t.links.new(em.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], out.inputs['Surface'])
def shoot(name, W, H, w, h): # a picture of w x h metres, its lower edge on the ground
    s = bpy.context.scene; c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = max(w, h); c.clip_end = 200; o = bpy.data.objects.new('c', c); s.collection.objects.link(o); o.location = (0, -60, h / 2); o.rotation_euler = (math.pi / 2, 0, 0); s.camera = o
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.use_denoising = False; s.cycles.transparent_max_bounces = 40; s.cycles.max_bounces = 0; s.render.film_transparent = True; s.render.resolution_x, s.render.resolution_y = W, H; s.render.resolution_percentage = 100; s.view_settings.view_transform = 'Raw'; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.image_settings.color_depth = '16'; s.render.threads_mode = 'FIXED'; s.render.threads = 2
    for mode in ('col', 'nor', 'ao'): dress(mode, h); s.cycles.samples = 4 if Q else 24 if mode != 'ao' else 16; s.render.filepath = f'{OUT}/{name}_{mode}.png'; bpy.ops.render.render(write_still=True)
R = random.Random(5 + ROW)
if ROW == 0:
    for i, (a, k) in enumerate([('tree_small_02', 0), ('island_tree_01', 0), ('jacaranda_tree', 0), ('island_tree_02', 0)]):
        if os.environ.get('ONE') and int(os.environ['ONE']) != i: continue
        clear(); M = load(a); M.sort(key=lambda m: -len(m.vertices)); big = max(M, key=lambda m: m['h']); H = big['h']
        for m in M: put(m, 0, 0, 1, .6)
        W = max(m['w'] for m in M); L = max(H * 1.03, W * 1.05); print(a, 'height', H, 'width', W, 'frame', L, len(M)); shoot(f't{i}', 1024, 1024, L, L)
elif ROW == 1:
    for i in range(4):
        clear(); A = load('searsia_lucida') if i in (0, 3) else load('searsia_burchellii') if i == 1 else load('didelta_spinosa') + load('shrub_04'); B = load('grass_medium_01')
        for q in range(26 if i != 1 else 16): m = R.choice(A); x = R.gauss(0, .72); hh = (1.75 - .42 * abs(x)) * R.uniform(.7, 1.08); put(m, x, R.uniform(-.6, .6), min(hh / m['h'], 2.6 if i != 2 else 5), R.uniform(0, 6.28))
        for q in range(60): m = R.choice(B); put(m, R.gauss(0, .8), R.uniform(-.9, .3), R.uniform(1., 1.9), R.uniform(0, 6.28))
        shoot(f'b{i}', 1024, 512, 4, 2)
else:
    for i in range(4):
        clear(); G = load('grass_medium_01') + (load('grass_medium_02') if i != 1 else []) + (load('grass_bermuda_01') if i == 2 else []); T = {0: load('shrub_03') + load('nettle_plant'), 1: load('didelta_spinosa') + load('shrub_03') + load('dandelion_01'), 2: load('fern_02') + load('weed_plant_02') + load('nettle_plant'), 3: load('shrub_01') + load('didelta_spinosa')}[i]
        for q in range(150): m = R.choice(G); x = R.gauss(0, .36); put(m, x, R.uniform(-.3, .3), R.uniform(.8, 1.7) * (1.1 - .6 * abs(x)), R.uniform(0, 6.28))
        for q in range((16, 20, 12, 10)[i]): m = R.choice(T); x = R.gauss(0, .33); put(m, x, R.uniform(-.25, .25), R.uniform(.28, .66) * (1.1 - .7 * abs(x)) / max(m['h'], m['w'] * .9, .05), R.uniform(0, 6.28))
        shoot(f'w{i}', 1024, 512, 1.5, .75)
print('done', ROW)
