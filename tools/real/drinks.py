# Bottles and cans of a station's cooled case, modelled and rendered with Blender from the front, with labels of our own (invented names):
#   python drinks.py OUTDIR       writes OUTDIR/drinks.png (one row, 2000 px per metre) and drinks.json (place, size and outline of each)
import bpy, sys, os, math, json, numpy as np
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'; PPM = 2000; FONT = os.path.join(bpy.utils.resource_path('LOCAL'), 'datafiles/fonts/Noto Sans CJK Regular.woff2')
fnt = lambda s: ImageFont.truetype(FONT, int(s))
lin = lambda c: tuple(((v / 255) / 12.92 if v / 255 <= .04045 else ((v / 255 + .055) / 1.055) ** 2.4) for v in c) + (1,)
def text(d, x, y, s, size, col, vert=False, bold=.045, anchor='mm', edge=None, maxw=None):
    if maxw and not vert: size = size * min(1, maxw / d.textlength(s, font=fnt(size)))
    f = fnt(size); k = int(size * bold)
    if vert: [d.text((x, y + i * size * 1.04), ch, font=f, fill=col, stroke_width=k + (3 if edge else 0), stroke_fill=edge or col, anchor='mm') for i, ch in enumerate(s)]; edge and [d.text((x, y + i * size * 1.04), ch, font=f, fill=col, stroke_width=k, stroke_fill=col, anchor='mm') for i, ch in enumerate(s)]; return
    if edge: d.text((x, y), s, font=f, fill=edge, stroke_width=k + 4, stroke_fill=edge, anchor=anchor)
    d.text((x, y), s, font=f, fill=col, stroke_width=k, stroke_fill=col, anchor=anchor)
def leaf(d, x, y, s, a, c): P = [(math.cos(t) * s, math.sin(t) * s * .34 * (1 - .3 * math.cos(t))) for t in np.linspace(0, 6.283, 24)]; d.polygon([(x + p * math.cos(a) - q * math.sin(a), y + p * math.sin(a) + q * math.cos(a)) for p, q in P], fill=c); d.line([(x - s * math.cos(a), y - s * math.sin(a)), (x + s * math.cos(a), y + s * math.sin(a))], fill=tuple(int(v * .7) for v in c), width=3)
W, H = 1200, 520 # a label rolled out: the middle third faces us
def label(bg, fn, h=H): i = Image.new('RGB', (W, h), bg); d = ImageDraw.Draw(i); fn(d, W, h); [d.rectangle([W * .02 + k * 7, h * .55, W * .02 + k * 7 + (k * 7 % 5) + 1, h * .85], fill=(20, 20, 20)) for k in range(18)]; [d.rectangle([W * .72, h * (.2 + .055 * k), W * (.72 + .16 * ((k * 37 % 10) / 14 + .3)), h * (.2 + .055 * k) + 5], fill=tuple(int(v * .5) for v in bg)) for k in range(12)]; return i
def tea(name, sub, bg, ink, lf, band=None):
    def f(d, W, h):
        if band: d.rectangle([0, h * .80, W, h], fill=band); d.rectangle([0, 0, W, h * .05], fill=band)
        [leaf(d, W * (.33 + .34 * k / 6), h * (.70 + .09 * math.sin(k * 2.1)), 62, k * 1.3, lf) for k in range(7)]; d.rounded_rectangle([W * .43, h * .07, W * .57, h * .68], 14, fill=(250, 248, 238)) if band else None; text(d, W * .5, h * .19, name, h * .19, ink, True); text(d, W * .5, h * .885, sub, h * .085, (255, 255, 255) if band else ink, maxw=W * .24)
    return label(bg, f)
def big(name, sub, bg, ink, edge=None, deco=None, h=H, sz=.26): return label(bg, lambda d, W, h: (deco and deco(d, W, h), text(d, W * .5, h * .42, name, h * sz, ink, edge=edge, maxw=W * .235), text(d, W * .5, h * .72, sub, h * .09, ink, maxw=W * .24)), h)
def waves(c, y0=.6): return lambda d, W, h: [d.polygon([(0, h)] + [(x, h * (y0 + .09 * k + .05 * math.sin(x / 70 + k))) for x in range(0, W + 1, 12)] + [(W, h)], fill=tuple(int(v * (1 - .16 * k)) for v in c)) for k in range(3)]
def suns(c, r=.33): return lambda d, W, h: d.ellipse([W * .5 - h * r, h * .42 - h * r, W * .5 + h * r, h * .42 + h * r], fill=c)
def diag(c): return lambda d, W, h: [d.polygon([(x, h), (x + 60, h), (x + 60 + h * .5, 0), (x + h * .5, 0)], fill=c) for x in range(-300, W, 150)]
PET = [(0, 0), (.031, 0), (.0325, .006), (.0325, .03), (.031, .034), (.0325, .038), (.0325, .13), (.0312, .134), (.0325, .139), (.031, .152), (.024, .173), (.0145, .187), (.0125, .192), (.0125, .197)]; SQ = [(0, 0), (.0315, 0), (.033, .006), (.033, .145), (.031, .154), (.022, .172), (.0145, .184), (.0125, .189), (.0125, .197)]; MINI = [(0, 0), (.029, 0), (.030, .005), (.030, .098), (.028, .108), (.018, .121), (.0145, .125), (.0145, .131)]
CAN = [(0, 0), (.024, 0), (.0262, .004), (.0262, .098), (.0245, .104), (.024, .1055), (.0225, .104), (0, .1035)]; TALL = [(0, 0), (.026, 0), (.033, .008), (.033, .112), (.0285, .121), (.0275, .1225), (.0262, .1205), (0, .12)]; ALU = [(0, 0), (.0315, 0), (.033, .005), (.033, .118), (.030, .13), (.021, .147), (.019, .15), (.019, .154)]
G, O, WH = (70, 128, 44), (196, 110, 40), (248, 248, 246)
# kind, liquid (colour, clear) or None for a can, label, its place (from, to), cap
L = [('pet', PET, ((150, 168, 62), 1), tea('深緑', 'まっちゃ入り 緑茶', (38, 98, 52), (20, 66, 30), (120, 176, 70), (22, 74, 38)), .036, .134, (40, 104, 56)), ('pet', PET, ((176, 172, 88), 1), tea('朝つゆ', '国産茶葉 緑茶', (228, 238, 206), (30, 92, 44), (120, 172, 78)), .036, .134, (240, 240, 236)),
  ('pet', PET, ((172, 92, 30), 1), tea('麦の香', 'カフェインゼロ', (224, 162, 70), (110, 48, 20), (196, 120, 40), (150, 66, 24)), .036, .134, (196, 62, 34)), ('pet', PET, ((150, 74, 28), 1), tea('烏龍', '金の茶葉', (30, 34, 40), (190, 150, 70), (150, 110, 50), (170, 128, 52)), .036, .134, (206, 166, 84)), ('pet', PET, ((166, 138, 60), 1), tea('ほうじ', '香ばし 焙煎', (112, 62, 36), (96, 48, 24), (190, 130, 74), (84, 42, 22)), .036, .134, (110, 60, 34)),
  ('sq', SQ, ((236, 244, 248), 2), big('木曽の雫', '天然水 550ml', (214, 236, 248), (18, 74, 146), deco=waves((92, 166, 220), .68), sz=.20), .05, .125, (32, 96, 176)), ('sq', SQ, ((236, 244, 248), 2), big('やまの水', 'ナチュラルミネラルウォーター', (236, 246, 240), (24, 112, 84), deco=waves((110, 190, 140), .70), sz=.20), .05, .125, (240, 242, 242)),
  ('pet', PET, ((226, 232, 226), 0), big('スポルト', 'イオン&クエン酸', (34, 104, 196), WH, deco=diag((52, 132, 220)), sz=.21), .038, .132, (240, 242, 246)), ('pet', PET, ((250, 168, 34), 0), big('みかん村', '果汁30% オレンジ', (250, 148, 30), WH, (206, 84, 10), suns((255, 196, 70)), sz=.21), .038, .132, (240, 120, 30)), ('pet', PET, ((240, 236, 180), 2), big('レモンの空', '強炭酸 ビタミンC', (252, 226, 60), (40, 110, 60), deco=suns((255, 244, 150)), sz=.18), .038, .132, (250, 222, 60)),
  ('pet', PET, ((196, 142, 104), 0), big('午前ミルクティー', 'ROYAL MILK TEA', (246, 232, 214), (138, 52, 48), deco=lambda d, W, h: [d.rectangle([0, h * y, W, h * y + 8], fill=(176, 90, 70)) for y in (.06, .1, .88, .92)], sz=.125), .038, .132, (232, 222, 206)), ('pet', PET, ((40, 20, 14), 0), big('しゅわコーラ', 'SPARKLING COLA', (52, 24, 100), (250, 220, 80), deco=diag((74, 40, 134)), sz=.165), .038, .132, (250, 206, 60)),
  ('alu', ALU, None, big('黒珈琲', 'BLACK  無糖', (24, 24, 28), (226, 190, 110), deco=lambda d, W, h: d.rectangle([0, h * .60, W, h * .64], fill=(190, 40, 36)), sz=.25), .004, .13, (24, 24, 26)), ('alu', ALU, None, big('カフェオレ', 'ミルク仕立て', (222, 190, 150), (104, 52, 26), deco=waves((246, 234, 214), .74), sz=.18), .004, .13, (150, 92, 54)), ('alu', ALU, None, big('微糖ブレンド', '香り挽きたて', (150, 34, 34), (250, 226, 170), deco=diag((168, 46, 42)), sz=.17), .004, .13, (206, 166, 84)),
  ('can', CAN, None, big('朝の一杯', 'オリジナル珈琲', (30, 62, 122), (250, 238, 200), deco=suns((62, 104, 176), .4), sz=.2), .003, .100, None), ('can', CAN, None, big('金の微糖', 'COFFEE', (200, 162, 70), (60, 30, 16), deco=lambda d, W, h: d.rectangle([0, h * .8, W, h], fill=(60, 30, 16)), sz=.2), .003, .100, None),
  ('tall', TALL, None, big('尾張麦酒', 'LAGER BEER 350ml', (244, 240, 226), (150, 30, 30), deco=lambda d, W, h: (suns((230, 184, 70), .4)(d, W, h), d.rectangle([0, h * .86, W, h], fill=(190, 150, 60))), sz=.2), .008, .114, None), ('tall', TALL, None, big('のれんビール', '生  PREMIUM', (22, 52, 104), (240, 210, 130), deco=lambda d, W, h: [d.rectangle([0, h * y, W, h * y + 10], fill=(226, 186, 90)) for y in (.1, .86)], sz=.165), .008, .114, None), ('tall', TALL, None, big('レモンハイ', 'アルコール5%', (250, 230, 90), (30, 110, 70), deco=waves((255, 246, 190), .7), sz=.19), .008, .114, None), ('tall', TALL, None, big('梅ソーダ', '南高梅使用', (246, 206, 214), (170, 30, 70), deco=suns((255, 240, 240)), sz=.2), .008, .114, None),
  ('mini', MINI, ((70, 40, 20), 0), big('ゆず蜂蜜', 'あたたかい', (250, 214, 90), (150, 70, 20), deco=waves((255, 238, 170), .72), sz=.2), .012, .096, (240, 130, 30))]
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.samples = 80; S.cycles.use_denoising = True; S.cycles.max_bounces = 12; S.cycles.transparent_max_bounces = 12; S.render.film_transparent = True; S.view_settings.view_transform = 'Standard'; S.render.image_settings.color_mode = 'RGBA'
def mt(n, col=(255, 255, 255), rough=.3, tr=0, metal=0, img=None, ior=1.45, spec=.5):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = lin(col); b.inputs['Roughness'].default_value = rough; b.inputs['Transmission Weight'].default_value = tr; b.inputs['Metallic'].default_value = metal; b.inputs['IOR'].default_value = ior
    if img: i = bpy.data.images.new(n, img.width, img.height); a = np.asarray(img.convert('RGBA'), np.float32)[::-1] / 255; i.pixels.foreach_set(a.ravel()); i.pack(); t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = i; m.node_tree.links.new(t.outputs[0], b.inputs['Base Color'])
    return m
def lathe(P, m, x, n=64, uv=None, off=0, flute=0): # turned round the upright axis
    V, F, U = [], [], []; k = len(P)
    for r, z in P: V += [((r + off) * (1 + flute * math.cos(6 * j / n * 6.2832)) * math.sin(j / n * 6.2832) + x, -(r + off) * (1 + flute * math.cos(6 * j / n * 6.2832)) * math.cos(j / n * 6.2832), z) for j in range(n)]
    for i in range(k - 1): F += [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for j in range(n)]
    me = bpy.data.meshes.new('l'); me.from_pydata(V, [], F); me.shade_smooth(); me.materials.append(m); o = bpy.data.objects.new('l', me); S.collection.objects.link(o)
    if uv: z0, z1 = uv; q = me.uv_layers.new(); [setattr(q.data[li], 'uv', ((((j if c in (0, 3) else j + 1) / n + .5), (P[i if c < 2 else i + 1][1] - z0) / (z1 - z0)))) for i in range(k - 1) for j in range(n) for c, li in enumerate(me.polygons[i * n + j].loop_indices)]
    return o
CELL = .072; info = []; PETM = mt('petm', (250, 252, 252), .04, 1, ior=1.3); INK = mt('metal', (206, 208, 212), .22, 0, 1)
for i, (kind, P, liq, lab, z0, z1, cap) in enumerate(L):
    x = (i + .5) * CELL; top = max(z for r, z in P); cut = lambda a, b: [(max(1e-4, float(np.interp(z, [p[1] for p in P[1:]], [p[0] for p in P[1:]]))), z) for z in sorted({a, b, *[p[1] for p in P if a < p[1] < b]})]; lm = mt('lab%d' % i, img=lab, rough=.32)
    if liq:
        col, clear = liq; lathe(P, PETM, x, off=.0002, flute=.0 if kind == 'pet' else .012); lq = mt('liq%d' % i, col, .02, 1 if clear else 0, ior=1.33) if clear else mt('liq%d' % i, col, .35); body = [(max(0, r - .0012), z + .001) for r, z in P if z < top - .022] + [(max(0, float(np.interp(top - .022, [p[1] for p in P[1:]], [p[0] for p in P[1:]])) - .0012), top - .022), (0, top - .022)]; lathe(body, lq, x, flute=.0 if kind == 'pet' else .012)
        lathe([(0, .0145 if 0 else top - .006), (.0142, top - .006), (.0148, top - .004), (.0148, top + .0075), (.0138, top + .009), (0, top + .009)], mt('cap%d' % i, cap, .38), x, flute=.0); [lathe([(.0149, top - .004), (.0152, top + .001), (.0149, top + .0065)], mt('capr', cap, .5), x, flute=.012)]; top += .009
        lathe(cut(z0, z1), lm, x, uv=(z0, z1), off=.0006)
    else:
        lathe(P, INK, x); lathe(cut(z0, z1), lm, x, uv=(z0, z1), off=.0003)
        if cap: lathe([(0, top - .01), (.0195, top - .01), (.0205, top - .008), (.0205, top + .006), (.019, top + .008), (0, top + .008)], mt('cap%d' % i, cap, .3, 0, .6), x, flute=.008); top += .008
    info.append(dict(k=kind, x=i * CELL, h=top, P=[(r + .0006, z) for r, z in P if r > 0] + ([(.0205, top - .012), (.0205, top)] if kind == 'alu' else [(.015, top - .013), (.015, top)] if liq else []), z0=z0, z1=z1))
# as in a cooled case: light from tubes in front and above, more goods behind
n = len(L); WD = n * CELL; bk = bpy.data.meshes.new('b'); bk.from_pydata([(-1, .075, -.1), (WD + 1, .075, -.1), (WD + 1, .075, .5), (-1, .075, .5)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('b', bk); bk.materials.append(mt('bk', (120, 126, 130), .8)); S.collection.objects.link(o); o.visible_camera = False
for loc, sz, e, rot in (((WD / 2, -.45, .42), (WD + .6, .06), 13, (1.1, 0, 0)), ((WD / 2, -.7, -.05), (WD + .6, .3), 3.2, (1.7, 0, 0)), ((-.4, -.3, .15), (.05, .5), .9, (1.57, 0, -1.0))): l = bpy.data.lights.new('l', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = sz; l.energy = e; q = bpy.data.objects.new('l', l); q.location = loc; q.rotation_euler = rot; S.collection.objects.link(q)
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.9, .95, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .30
HT = .216; c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = WD; o = bpy.data.objects.new('c', c); o.location = (WD / 2, -2, HT / 2 - .002); o.rotation_euler = (math.pi / 2, 0, 0); S.collection.objects.link(o); S.camera = o; S.render.resolution_x = int(WD * PPM); S.render.resolution_y = int(HT * PPM); S.render.filepath = os.path.join(OUT, 'drinks.png'); bpy.ops.render.render(write_still=True); json.dump(dict(cell=CELL, ppm=PPM, h=HT, y0=-.002, L=info), open(os.path.join(OUT, 'drinks.json'), 'w')); print('ok', n)
