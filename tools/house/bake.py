# python bake.py TEXDIR look [A..]      a picture of each house, to judge the shapes
import bpy, sys, math, numpy as np
from mathutils import Vector
import shape; from tex import clear, world, sun, lin
TX = sys.argv[1]; B = lambda p: (p[0], -p[2], p[1])
def img(n, raw=False):
    i = bpy.data.images.get(n) or bpy.data.images.load(f'{TX}/{n}'); i.alpha_mode = 'CHANNEL_PACKED'
    if raw: i.colorspace_settings.name = 'Non-Color'
    return i
def material(n, tint, emit=None, ao=None, cls=False): # emit: as drawn on the page, colour times shade; cls: the kind of surface from alpha
    m = bpy.data.materials.new(n); m.use_nodes = True; nd, ln = m.node_tree.nodes, m.node_tree.links; t = nd.new('ShaderNodeTexImage'); t.image = img(n); u = nd.new('ShaderNodeUVMap'); u.uv_map = 'T'; ln.new(u.outputs[0], t.inputs[0]); r = nd.new('ShaderNodeMapRange'); r.inputs[1].default_value = 170 / 255; r.inputs[2].default_value = 1; ln.new(t.outputs[1], r.inputs[0])
    x = nd.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[6].default_value = (1, 1, 1, 1); x.inputs[7].default_value = (*lin(tint), 1); ln.new(r.outputs[0], x.inputs[0]); y = nd.new('ShaderNodeMix'); y.data_type = 'RGBA'; y.blend_type = 'MULTIPLY'; y.inputs[0].default_value = 1; ln.new(t.outputs[0], y.inputs[6]); ln.new(x.outputs[2], y.inputs[7])
    if not emit: p = nd['Principled BSDF']; p.inputs['Roughness'].default_value = .75; ln.new(y.outputs[2], p.inputs['Base Color']); return m
    nd.remove(nd['Principled BSDF']); e = nd.new('ShaderNodeEmission'); ln.new(e.outputs[0], nd['Material Output'].inputs[0])
    if cls: ln.new(t.outputs[1], e.inputs[0]); return m
    a = nd.new('ShaderNodeTexImage'); a.image = ao; v = nd.new('ShaderNodeUVMap'); v.uv_map = 'L'; ln.new(v.outputs[0], a.inputs[0]); z = nd.new('ShaderNodeMix'); z.data_type = 'RGBA'; z.blend_type = 'MULTIPLY'; z.inputs[0].default_value = 1; ln.new(t.outputs[0], z.inputs[6]); ln.new(a.outputs[0], z.inputs[7]); ln.new(z.outputs[2], e.inputs[0]); return m
def build(q, mats, lm=None, at=(0, 0, 0), yaw=0, uvs=None):
    P, F, U, L, M = [], [], [], [], []
    for k, f in enumerate(q):
        o = len(P); tri = np.allclose(f['P'][2], f['P'][3]); P += [B(p) for p in f['P']]; idx = [0, 1, 2] if tri else [0, 1, 2, 3]; F.append([o + i for i in idx]); U += [f['uv'][i] for i in idx]; M.append(f['layer'])
        if lm is not None: L += [lm[k][i] for i in idx]
    d = bpy.data.meshes.new('h'); d.from_pydata(P, [], F); [d.materials.append(m) for m in mats]; d.polygons.foreach_set('material_index', M); d.uv_layers.new(name='T').data.foreach_set('uv', np.array(U, 'f4').ravel())
    if lm is not None: d.uv_layers.new(name='L').data.foreach_set('uv', np.array(L, 'f4').ravel())
    d.update(); o = bpy.data.objects.new('h', d); o.location = B(at); o.rotation_euler[2] = yaw; bpy.context.collection.objects.link(o); return o
def cam(pos, look, fov, w, h, spp):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = spp; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = w, h; s.view_settings.view_transform = 'Standard'; c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(o); p, q = Vector(B(pos)), Vector(B(look)); o.location = p; o.rotation_euler = (q - p).to_track_quat('-Z', 'Y').to_euler(); c.angle = math.radians(fov); s.camera = o; return s
LM = 256 # the map of the shade: 256 x 256 for a house, some 7 dots a metre
def pack(q):
    for den in np.arange(10, 4, -.25):
        try: return pack_(q, den)
        except OverflowError: pass
def pack_(q, DEN):
    """a place for every face on the map of the shade; the corners in dots"""
    R = []
    for k, f in enumerate(q):
        P = f['P']; w = max(np.linalg.norm(P[1] - P[0]), np.linalg.norm(P[2] - P[3])); t = max(np.linalg.norm(P[3] - P[0]), np.linalg.norm(P[2] - P[1])); d = 0 if f['tag'] == 'k' else DEN; R.append((k, max(1, min(200, round(w * d))), max(1, min(200, round(t * d)))))
    R.sort(key=lambda r: (-r[2], -r[1])); x = y = 2; row = 0; o = {}
    for k, w, t in R:
        if x + w + 3 > LM: x = 2; y += row + 3; row = 0
        if y + t + 1 >= LM: raise OverflowError
        row = max(row, t); tri = np.allclose(q[k]['P'][2], q[k]['P'][3]); o[k] = [(x, y), (x + w, y), (x + w / 2 if tri else x + w, y + t), (x + w / 2 if tri else x, y + t)]; x += w + 3
    return [o[k] for k in range(len(q))]
def ground():
    g = bpy.data.meshes.new('g'); g.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('g', g); bpy.context.collection.objects.link(o); return o
def shade(h, spp=64):
    """how much of the sky each spot sees (within 3 m), one channel"""
    clear(); L = pack(h.q); w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.light_settings.distance = 3.; im = bpy.data.images.new('ao', LM, LM, float_buffer=True, is_data=True); m = bpy.data.materials.new('m'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t
    q = [dict(f, layer=0) if f['lv'] < 3 and f['win'] != 63 else dict(f, layer=0, P=f['P'] - [0, 50, 0]) for f in h.q]; o = build(q, [m], [[(a / LM, b / LM) for a, b in c] for c in L]); o.data.uv_layers.active_index = 1; o.data.uv_layers['L'].active_render = True; ground(); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = spp; s.render.bake.margin = 3; s.render.bake.margin_type = 'EXTEND'; bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.bake(type='AO')
    a = np.empty(LM * LM * 4, 'f4'); im.pixels.foreach_get(a); a = a.reshape(LM, LM, 4)[..., 0]; a = np.clip(a, 0, 1); a = a / max(.6, np.percentile(a[a > .02], 97)); return L, np.clip(.12 + .88 * a ** .9, 0, 1)
PS, PH = 512, 256 # two houses share a picture, one above the other
def pictures(h, O, L, ao):
    """what the four walls look like from straight ahead, all in one picture: front and left above, back and right below. Returns it and the place of a point on it"""
    if not any(f['tag'] == 'w' for f in h.q): return None, None, 0
    clear(); s = bpy.context.scene; im = bpy.data.images.new('ao', LM, LM, is_data=True); im.colorspace_settings.name = 'Non-Color'; px = np.ones((LM, LM, 4), 'f4'); px[..., :3] = ao[..., None]; im.pixels.foreach_set(px.ravel()); im.update()
    x0, x1, z0, z1 = O; w, d = x1 - x0, z1 - z0; top = max(p[1] for f in h.q if f['tag'] == 'w' for p in f['P']); K = min((PS - 6) / (w + d), (PH / 2 - 4) / top); keep = [k for k, f in enumerate(h.q) if f['tag'] in 'wa']; keep = [k for k in keep if h.q[k]['layer'] != 7]; q = [h.q[k] for k in keep]; lm = [[(a / LM, b / LM) for a, b in L[k]] for k in keep]; T = ('tile.png', 'wall.png', 'parts.png', 'slate.png', 'metal.png', 'siding.png', 'parts2.png')
    clear_ = [build(q, [material(t, 0xffffff, True, im, c) for t in T], lm) for c in (False, True)]; out = np.zeros((PH, PS, 4)); place = {}; s.render.engine = 'CYCLES'; s.cycles.use_denoising = False; s.render.film_transparent = False; s.cycles.max_bounces = 0; s.render.filter_size = 1.
    for n, (side, W, ox, oy) in enumerate((('f', w, 2, PH // 2 + 2), ('l', d, 4 + w * K, PH // 2 + 2), ('b', w, 2, 2), ('r', d, 4 + w * K, 2))):
        ox = math.ceil(ox); W_ = math.ceil(W * K); H_ = math.ceil(top * K); F, _ = shape.frame(O, side); place[side] = (ox, oy, K); c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = max(W_, H_) / K; cx, cy = W_ / K / 2, H_ / K / 2; a = cam(F(cx, cy, 30), F(cx, cy, 0), 40, W_, H_, 32) and bpy.context.scene.camera; a.data = c; c.clip_end = 100
        for j in (0, 1):
            clear_[0].hide_render = j == 1; clear_[1].hide_render = j == 0; s.cycles.use_denoising = False; s.view_settings.view_transform = 'Raw' if j else 'Standard'; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGB'; s.render.filepath = f'{TX}/_w{h.name}{side}{j}.png'; bpy.ops.render.render(write_still=True); v = np.asarray(Image.open(s.render.filepath).convert('RGB'), float); r = slice(PH - oy - H_, PH - oy), slice(ox, ox + W_)
            if j: out[r][..., 3] = v[..., 0]
            else: out[r][..., :3] = v
    e = out[..., 3] < 60; from scipy import ndimage as nd; ix = nd.distance_transform_edt(e, return_distances=False, return_indices=True); out = out[tuple(ix)]; return Image.fromarray((out + .5).astype('u1'), 'RGBA'), place, top
from PIL import Image
if __name__ == '__main__' and sys.argv[2] == 'look':
    clear(); names = sys.argv[3:] or 'ABCD'; roofs = [0x8d9298, 0x6f7a86, 0x5c6066, 0x9a9c9a]; wl = [0xe9e2d2, 0xdccfb8, 0xe6e4df, 0xd9d3c6]; back = '-b' in sys.argv
    for i, n in enumerate(x for x in names if x[0] != '-'):
        h, O = getattr(shape, n)(); build(h.q, [material(t, c) for t, c in (('tile.png', roofs[i % 4]), ('wall.png', wl[i % 4]), ('parts.png', 0xffffff), ('slate.png', roofs[i % 4]), ('metal.png', roofs[i % 4]), ('siding.png', wl[i % 4]), ('parts2.png', 0xffffff))], at=(i % 3 * 17 - 17, 0, i // 3 * 15 - 8), yaw=(math.pi if back else 0))
    g = bpy.data.meshes.new('g'); g.from_pydata([(-90, -90, 0), (90, -90, 0), (90, 90, 0), (-90, 90, 0)], [], [(0, 1, 2, 3)]); m = bpy.data.materials.new('g'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.2, .2, .17, 1); g.materials.append(m); bpy.context.collection.objects.link(bpy.data.objects.new('g', g))
    world(0x86b4e8, 0xe8f0f6, 0x59614f, .8); sun(35, 42, 3.0, 1); s = cam((14, 17, 34), (0, 1.5, -1), 52, 1500, 950, 32); s.render.filepath = f'/tmp/hw/look{names[0]}{"b" if back else ""}.png'; bpy.ops.render.render(write_still=True)
