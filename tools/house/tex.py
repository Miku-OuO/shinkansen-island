# Surfaces of the houses, 512 x 512 each: python tex.py OUTDIR  -> tile.png (pantiles), wall.png (sprayed mortar), parts.png (windows, doors, shutters ...)
# Colour in RGB, what kind of surface it is in alpha: 255 takes the colour of this house (roof or wall), 170 keeps its own colour, 85 is glass (lit at night).
import bpy, math, sys, os, numpy as np
from PIL import Image
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/hw'; os.makedirs(OUT, exist_ok=True); S = 512; TINT, FIX, GLASS = 255, 170, 85
lin = lambda c: tuple(((v / 255) / 12.92 if v / 255 <= .04045 else ((v / 255 + .055) / 1.055) ** 2.4) for v in ((c >> 16) & 255, (c >> 8) & 255, c & 255))
def clear(): bpy.ops.wm.read_factory_settings(use_empty=True)
def world(top, hor, low, k=1.):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links; g = n.new('ShaderNodeTexCoord'); s = n.new('ShaderNodeSeparateXYZ'); r = n.new('ShaderNodeValToRGB'); m = n.new('ShaderNodeMapRange'); m.inputs[1].default_value = -1; l.new(g.outputs['Generated'], s.inputs[0]); l.new(s.outputs[2], m.inputs[0]); l.new(m.outputs[0], r.inputs[0])
    e = r.color_ramp.elements; e[0].color = (*lin(low), 1); e[0].position = .42; e[1].color = (*lin(top), 1); e[1].position = .9; q = e.new(.52); q.color = (*lin(hor), 1); l.new(r.outputs[0], n['Background'].inputs[0]); n['Background'].inputs[1].default_value = k
def mat(name, col, rough=.7, metal=0, em=None, noise=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; p = n['Principled BSDF']; p.inputs['Base Color'].default_value = (*lin(col), 1); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    if noise: t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 9; t.inputs['Detail'].default_value = 8; r = n.new('ShaderNodeMapRange'); r.inputs[3].default_value = 1 - noise; r.inputs[4].default_value = 1 + noise; x = n.new('ShaderNodeVectorMath'); x.operation = 'SCALE'; x.inputs[0].default_value = lin(col); l.new(t.outputs[0], r.inputs[0]); l.new(r.outputs[0], x.inputs['Scale']); l.new(x.outputs[0], p.inputs['Base Color'])
    return m
def emis(name, v): m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; n.clear(); e = n.new('ShaderNodeEmission'); e.inputs[0].default_value = (v, v, v, 1); o = n.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(e.outputs[0], o.inputs[0]); return m
def glassm(refl):
    m = bpy.data.materials.new('glass'); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); a = n.new('ShaderNodeBsdfTransparent'); a.inputs[0].default_value = (.72, .78, .78, 1); b = n.new('ShaderNodeBsdfGlossy'); b.inputs['Roughness'].default_value = .04; x = n.new('ShaderNodeMixShader'); x.inputs[0].default_value = refl; o = n.new('ShaderNodeOutputMaterial'); l.new(a.outputs[0], x.inputs[1]); l.new(b.outputs[0], x.inputs[2]); l.new(x.outputs[0], o.inputs[0]); return m
def mesh(name, P, F, m, smooth=False):
    d = bpy.data.meshes.new(name); d.from_pydata([tuple(map(float, p)) for p in P], [], F); d.update(); d.materials.append(m); o = bpy.data.objects.new(name, d); bpy.context.collection.objects.link(o)
    if smooth: d.polygons.foreach_set('use_smooth', [True] * len(d.polygons))
    return o
NB = [0]
def box(m, x0, x1, y0, y1, z0, z1, bev=0): # seen from above (+z); y is the picture's up
    NB[0] += 1; z1 += NB[0] % 17 * 2e-4 # no two faces in one plane
    P = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]; o = mesh('b', P, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m)
    if bev: d = o.modifiers.new('b', 'BEVEL'); d.width = bev; d.segments = 2
    return o
def shoot(path, w, h, spp, res=S, aa=1):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = spp; s.cycles.use_denoising = spp > 8; s.render.resolution_x = s.render.resolution_y = res; s.view_settings.view_transform = 'Standard'; s.cycles.max_bounces = 6; s.cycles.transparent_max_bounces = 8; s.render.film_transparent = False; s.render.filter_size = 1.2
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = max(w, h); o = bpy.data.objects.new('c', c); o.location = (w / 2, h / 2, 9); bpy.context.collection.objects.link(o); s.camera = o; s.render.image_settings.file_format = 'PNG'; s.render.filepath = path; bpy.ops.render.render(write_still=True); return np.asarray(Image.open(path).convert('RGB'), float) / 255
def sun(az, el, k, soft=6): l = bpy.data.lights.new('s', 'SUN'); l.energy = k; l.angle = math.radians(soft); o = bpy.data.objects.new('s', l); o.rotation_euler = (math.radians(90 - el), 0, math.radians(az)); bpy.context.collection.objects.link(o)
def pnoise(seed, a, b, n=S): # noise without a seam, with details between a and b waves across the picture
    r = np.random.default_rng(seed); f = np.fft.fftfreq(n) * n; k = np.hypot(*np.meshgrid(f, f)); w = np.where((k >= a) & (k <= b), 1 / np.maximum(k, 1) ** .8, 0); v = np.real(np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) * w)); return v / v.std()
def save(name, rgb, a): Image.fromarray(np.dstack([np.clip(rgb, 0, 1) * 255 + .5, np.broadcast_to(a, rgb.shape[:2])]).astype('u1'), 'RGBA').save(f'{OUT}/{name}.png')

def tile(): # 桟瓦: 8 across (27.5 cm) and 9 courses (23.5 cm); each lies on the one below, with a roll at one side
    clear(); nx, ny = 8, 9; W, H = nx * .275, ny * .235; ku, kv = 26, 10; r = np.random.default_rng(4); jit = r.normal(size=(ny, nx, 3)); P, F, C = [], [], []
    prof = lambda u: .046 * math.exp(-((u - .86) / .10) ** 2) - .026 * math.sin(math.pi * min(1, u / .74)) + .006 * math.exp(-((u - .02) / .04) ** 2)
    for j in range(-1, ny + 1):
        for i in range(-1, nx + 1):
            q = jit[j % ny, i % nx]; o = len(P)
            for a in range(ku + 1):
                for b in range(kv + 1): u, v = a / ku, b / kv; P.append(((i + u * 1.03) * .275, (j + v * 1.12 - .06) * .235, prof(u) + .030 * (1 - v) + q[0] * .0012 + q[1] * .003 * (u - .5) + .001 * u))
                P.append(((i + u * 1.03) * .275, (j - .06) * .235, prof(u) - .004)) # the thickness at the front edge
            n = kv + 2
            for a in range(ku):
                for b in range(kv): F.append((o + a * n + b, o + (a + 1) * n + b, o + (a + 1) * n + b + 1, o + a * n + b + 1))
                F.append((o + a * n + kv + 1, o + (a + 1) * n + kv + 1, o + (a + 1) * n, o + a * n))
    m = mat('t', 0xb8b8b8, .55); mesh('t', P, F, m, True); world(0xffffff, 0xe8eef4, 0x8a8a86, .38); sun(140, 44, 1.9, 10); im = shoot('/tmp/hw/_t.png', W, W, 96, S)
    # the picture is W wide but only H of it is filled upwards by whole courses: cut and stretch to the square
    h = int(round(H / W * S)); im = np.asarray(Image.fromarray((im[S - h:] * 255).astype('u1')).resize((S, S), Image.LANCZOS), float) / 255; L = im.mean(2) ** 2.2; L = (L / L.mean()) ** 1.25; T = np.ones((S, S)); 
    for j in range(ny):
        for i in range(nx): T[int((ny - 1 - j) * S / ny):int((ny - j) * S / ny), int(i * S / nx):int((i + 1) * S / nx)] = 1 + jit[j, i, 2] * .055
    st = pnoise(7, 1, 7), pnoise(8, 6, 60), pnoise(9, 40, 200); L = L * T * (1 + .045 * st[0] + .035 * st[1] + .02 * st[2]); L *= .56 / L.mean(); L = np.minimum(L, .62 + (L - .62) * .35); lich = np.clip(st[1] * .6 + st[2] * .5 - 1.5, 0, 1)[..., None]
    rgb = L[..., None] * np.array([1., 1., 1.]); rgb = rgb * (1 - lich * .35) + lich * .35 * np.array([.80, .80, .66]); save('tile', np.clip(rgb, 0, 1) ** (1 / 2.2), TINT); print('tile mean', rgb.mean())
def wall(): # リシン吹付: fine grain, faint rain streaks and patches; 4 m across
    g = pnoise(1, 90, 250) * .5 + pnoise(2, 30, 90) * .3; r = np.random.default_rng(3); s = np.repeat(pnoise(5, 3, 60)[:1], S, 0) * (.6 + .4 * np.sin(np.linspace(0, 2 * np.pi, S))[:, None]); L = .92 * (1 + .022 * g + .012 * pnoise(6, 1, 6) + .008 * s); save('wall', np.repeat(L[..., None], 3, 2) ** (1 / 2.2), TINT)

# ---------- windows, doors and other parts, 1 px = 1 cm: name -> x, y (from the top left), width, height in metres
RECT = dict(WL=(.05, .05, 2.6, 2.0), DR=(2.75, .05, 1.75, 2.2), WA=(.05, 2.15, 1.7, 1.1), WB=(1.82, 2.35, 1.7, 1.1), WG=(3.6, 2.35, 1.45, .9), SH=(.05, 3.35, .95, 1.15), WS=(1.08, 3.55, .65, .9), AC=(1.82, 3.55, .8, .6), BD=(2.75, 3.52, .8, 1.54), FD=(3.65, 3.35, 1.4, .42), SO=(3.65, 3.85, 1.4, .5),
            brown=(.05, 4.75, .3, .3), bronze=(.40, 4.75, .3, .3), white=(.75, 4.75, .3, .3), dark=(1.10, 4.75, .3, .3), ridge=(1.45, 4.62, .55, .43), alu=(2.05, 4.75, .3, .3), conc=(2.4, 4.75, .3, .3), step=(3.65, 4.45, .6, .5), glass=(4.62, .05, .45, .9), rail=(4.35, 4.45, .7, .5))
def parts():
    clear(); T = 5.12; bz = mat('bz', 0x4b3d33, .38, .5); bk = mat('bk', 0x16171a, .9); cur = mat('cur', 0xd9d4c6, .95); cur2 = mat('cur2', 0x9db0a4, .95); gl = glassm(.17); fr = mat('fr', 0xc9d2d2, .6); br = mat('br', 0x4a3527, .6, noise=.18); wh = mat('wh', 0xd8d8d2, .45); al = mat('al', 0xa9adae, .35, .6); cc = mat('cc', 0x9c9a94, .95, noise=.12); wd = mat('wd', 0x6a4e38, .6, noise=.2); so = mat('so', 0xb9a78c, .8, noise=.08); rt = mat('rt', 0x989898, .7, noise=.1); mo = mat('mo', 0xd8d3c6, .95)
    cls = {}; K = lambda o, v: cls.__setitem__(o.name, v) or o
    def at(n): x, y, w, h = RECT[n]; return x, T - y - h, w, h
    K(box(cc, -1, 7, -1, 7, -.6, -.55), FIX)
    def pane(x0, x1, y0, y1, z, seen): # one sliding sash with what is seen through it
        f = .045; [K(box(bz, *q, z, z + .03, .004), FIX) for q in ((x0, x0 + f, y0, y1), (x1 - f, x1, y0, y1), (x0 + f, x1 - f, y0, y0 + f * 1.5), (x0 + f, x1 - f, y1 - f, y1))]
        if seen == 'frost': K(box(fr, x0 + f, x1 - f, y0 + f, y1 - f, z + .01, z + .014), GLASS); return
        K(box(gl, x0 + f, x1 - f, y0 + f, y1 - f, z + .012, z + .016), GLASS); w = x1 - x0; c = cur2 if seen == 'dark' else cur
        a, b = (x0, x1) if seen == 'lace' else (x0, x0 + w * .38) if seen == 'dark' else (x0 + w * .45, x1); n = 90; P = [(a + (b - a) * i / n, y, z - .10 + .022 * math.sin(i * 1.05) + .012 * math.sin(i * .37 + 1)) for i in range(n + 1) for y in (y0, y1)]; K(mesh('cu', P, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], c, True), GLASS)
    def window(n, seen, cols=2):
        x, y, w, h = at(n); f = .05; [K(box(bz, *q, -.12, .03, .005), FIX) for q in ((x, x + f, y, y + h), (x + w - f, x + w, y, y + h), (x, x + w, y, y + f), (x, x + w, y + h - f, y + h))]; K(box(bk, x, x + w, y, y + h, -.5, -.48), GLASS); iw = (w - 2 * f) / cols
        for i in range(cols): pane(x + f + i * iw - (.02 if i else 0), x + f + (i + 1) * iw + (.02 if i < cols - 1 else 0), y + f, y + h - f, -.05 if i % 2 else -.085, seen[i % len(seen)])
    window('WL', ['lace', 'half']); window('WA', ['lace', 'lace']); window('WB', ['dark', 'half']); window('WG', ['frost', 'frost']); window('WS', ['frost'], 1); x, y, w, h = at('WG')
    for i in range(13): xx = x + .06 + i * (w - .12) / 12; K(box(bz, xx - .011, xx + .011, y - .0, y + h, .06, .08, .003), FIX)
    for yy in (y + .12, y + h - .12): K(box(bz, x, x + w, yy - .015, yy + .015, .05, .075), FIX)
    x, y, w, h = at('glass'); K(box(bk, x, x + w, y, y + h, -.4, -.38), GLASS); K(box(gl, x, x + w, y, y + h, -.05, -.045), GLASS)
    # sliding front door with a lattice
    x, y, w, h = at('DR'); [K(box(bz, *q, -.1, .03, .005), FIX) for q in ((x, x + .06, y, y + h), (x + w - .06, x + w, y, y + h), (x, x + w, y + h - .06, y + h), (x, x + w, y, y + .03), (x, x + w, y + 1.86, y + 1.91))]; K(box(fr, x, x + w, y + 1.9, y + h, -.07, -.06), GLASS); m2 = x + w / 2
    for a, b, z in ((x + .06, m2 + .03, -.03), (m2 - .03, x + w - .06, -.06)):
        [K(box(bz, *q, z, z + .03, .004), FIX) for q in ((a, a + .06, y + .03, y + 1.86), (b - .06, b, y + .03, y + 1.86), (a, b, y + .03, y + .30), (a, b, y + 1.8, y + 1.86), (a, b, y + 1.0, y + 1.05))]; K(box(fr, a, b, y + .3, y + 1.8, z - .005, z), GLASS)
        for i in range(1, 9): q = a + .06 + (b - a - .12) * i / 9; K(box(bz, q - .008, q + .008, y + .3, y + 1.8, z, z + .022), FIX)
    # shutter case, back door, outdoor unit
    x, y, w, h = at('SH'); K(box(br, x, x + w, y, y + h, -.05, 0), FIX); [K(box(bz, *q, 0, .03, .004), FIX) for q in ((x, x + .04, y, y + h), (x + w - .04, x + w, y, y + h), (x, x + w, y, y + .04), (x, x + w, y + h - .04, y + h))]; [K(box(bz, x + .04 + i * (w - .08) / 11 + .008, x + .04 + (i + 1) * (w - .08) / 11 - .008, y + .04, y + h - .04, 0, .016, .006), FIX) for i in range(11)]
    x, y, w, h = at('BD'); K(box(bz, x, x + w, y, y + h, -.05, .0), FIX); K(box(wd, x + .06, x + w - .06, y + .03, y + h - .06, -.05, .012, .004), FIX); K(box(fr, x + .16, x + w - .16, y + .8, y + h - .18, .0, .016), GLASS); K(box(al, x + .1, x + .14, y + .75, y + .87, .0, .06, .01), FIX)
    x, y, w, h = at('AC'); K(box(wh, x, x + w, y, y + h, -.2, .0, .012), FIX); cx, cy = x + .3, y + .3; ring = [(cx + math.cos(t) * r, cy + math.sin(t) * r, z) for r, z in ((.245, .012), (.225, .012)) for t in np.linspace(0, 2 * math.pi, 48, False)]; K(mesh('rg', ring, [(i, (i + 1) % 48, 48 + (i + 1) % 48, 48 + i) for i in range(48)], al), FIX); K(mesh('dk', [(cx + math.cos(t) * .23, cy + math.sin(t) * .23, .004) for t in np.linspace(0, 2 * math.pi, 48, False)], [tuple(range(48))], bk), FIX)
    for r in np.linspace(.03, .21, 9): K(mesh('rg', [(cx + math.cos(t) * q, cy + math.sin(t) * q, .014) for q in (r + .005, r) for t in np.linspace(0, 2 * math.pi, 40, False)], [(i, (i + 1) % 40, 40 + (i + 1) % 40, 40 + i) for i in range(40)], al), FIX)
    K(box(al, x + .6, x + .603, y, y + h, 0, .003), FIX)
    x, y, w, h = at('FD'); K(box(cc, x, x + w, y, y + h, -.05, 0), FIX); K(box(bk, x + .5, x + .9, y + .1, y + .25, -.01, .004), FIX); [K(box(al, x + .5 + i * .05, x + .515 + i * .05, y + .1, y + .25, 0, .012), FIX) for i in range(9)]
    x, y, w, h = at('SO'); [K(box(so, x, x + w, y + i * h / 5 + .006, y + (i + 1) * h / 5 - .004, -.05, 0, .004), FIX) for i in range(5)]; K(box(wd, x, x + w, y, y + h, -.06, -.03), FIX)
    for n, m in dict(brown=br, bronze=bz, white=wh, dark=bk, alu=al, conc=cc, step=cc).items(): x, y, w, h = at(n); K(box(m, x - .02, x + w + .02, y - .02, y + h + .02, -.05, 0), FIX)
    x, y, w, h = at('ridge'); K(box(rt, x - .02, x + w + .02, y - .02, y + h + .02, -.06, -.02), TINT) # flat courses under a round cap
    for i in range(4): K(box(rt, x - .02, x + w + .02, y + i * .075 + .004, y + (i + 1) * .075 - .004, -.02, .0, .006), TINT)
    P = [(xx, y + .37 + math.cos(t) * .065, -.02 + math.sin(t) * .07) for xx in (x - .02, x + w + .02) for t in np.linspace(math.pi, 0, 12)]; K(mesh('cap', P, [(i, i + 1, 13 + i, 12 + i) for i in range(11)], rt, True), TINT); [K(box(rt, x + i * .275 - .012, x + i * .275 + .012, y + .30, y + .43, -.02, .057, .004), TINT) for i in range(3)]
    x, y, w, h = at('rail'); K(box(mo, x - .02, x + w + .02, y - .02, y + h + .02, -.05, 0), FIX); [K(box(al, x + i * .1 + .03, x + i * .1 + .055, y, y + h, 0, .02), FIX) for i in range(7)]
    world(0xc4d2de, 0xf2f4f2, 0x59614f, .95); sun(-20, 55, 1.7, 8); im = shoot('/tmp/hw/_p.png', T, T, 160)
    E = {v: emis('e%d' % v, v / 255) for v in (TINT, FIX, GLASS)}; s = bpy.context.scene; s.world.node_tree.nodes['Background'].inputs[1].default_value = 0
    for o in bpy.context.scene.objects:
        if o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(E[cls.get(o.name, FIX)])
    s.view_settings.view_transform = 'Raw'; s.render.image_settings.color_management = 'FOLLOW_SCENE'; bpy.data.scenes[0].display_settings.display_device
    c = bpy.context.scene.camera; s.cycles.samples = 16; s.cycles.use_denoising = False; s.view_settings.view_transform = 'Raw'; s.render.filepath = '/tmp/hw/_pc.png'; bpy.ops.render.render(write_still=True); a = np.asarray(Image.open('/tmp/hw/_pc.png').convert('L'), float); print('class', np.unique(a.round(-1), return_counts=True)); 
    # what the panes mirror: brighter sky toward the top, the dark of the houses opposite below, a slanting edge between
    yy, xx = np.mgrid[0:S, 0:S] / 100; 
    for n in ('WL', 'WA', 'WB', 'glass'):
        x, y, w, h = RECT[n]; m = ((xx >= x) & (xx < x + w) & (yy >= y) & (yy < y + h))[..., None] * np.clip((FIX - a) / (FIX - GLASS), 0, 1)[..., None]; v = (yy - y) / h; e = 1 / (1 + np.exp((v - .42 - .10 * np.sin((xx - x) * 2.1 + w)) * 14)); im = im * (1 - m) + m * (im * (.70 + .30 * e)[..., None] + e[..., None] * np.array([.10, .125, .15]))
    save('parts', im, a)
if __name__ == '__main__': wh_ = sys.argv[2:] or ['tile', 'wall', 'parts']; [globals()[k]() for k in wh_]
