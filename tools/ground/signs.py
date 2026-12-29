# run by facade.py: signs on the fronts of the buildings that face a street, ng_s.bin (shapes) and signs.webp (what is on them).
# All names are invented and no maker's mark is copied; which building carries what is estimated. Font: IPA Gothic / Noto Sans CJK as installed, drawn into the picture.
import random; from PIL import Image, ImageDraw, ImageFont, ImageFilter
rs = random.Random(24); S_W, S_H = 1024, 1024; im = Image.new('RGB', (S_W, S_H), (128, 128, 128)); dr = ImageDraw.Draw(im)
FNT = next(p for p in [os.environ.get('JFONT', ''), *[os.path.join(q, 'bpy/5.3/datafiles/fonts/Noto Sans CJK Regular.woff2') for q in sys.path], '/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf'] if p and os.path.exists(p))
from functools import lru_cache
@lru_cache(None)
def F(z): return ImageFont.truetype(FNT, z) # unpack the woff2 first (JFONT=file.otf), or every size takes seconds
def T_(x0, y0, x1, y1, t, fg, bold=2, pad=.12): # one line of writing, as large as fits
    z = 200
    while z > 8:
        b = F(z).getbbox(t); 
        if b[2] - b[0] <= (x1 - x0) * (1 - pad) and b[3] - b[1] <= (y1 - y0) * (1 - pad): break
        z -= 2
    dr.text(((x0 + x1) / 2 - (b[0] + b[2]) / 2, (y0 + y1) / 2 - (b[1] + b[3]) / 2), t, font=F(z), fill=fg, stroke_width=bold if z > 22 else 1, stroke_fill=fg)
UP = [('居酒屋', (150, 20, 18), (255, 240, 200)), ('歯科', (245, 248, 250), (20, 110, 170)), ('英会話', (20, 70, 150), (255, 255, 255)), ('カラオケ', (225, 40, 90), (255, 250, 120)), ('ホテル', (30, 34, 60), (235, 215, 160)), ('整体', (240, 245, 235), (30, 120, 60)), ('焼鳥', (30, 24, 22), (255, 180, 60)), ('学習塾', (250, 210, 30), (20, 40, 110)), ('美容室', (235, 230, 225), (70, 60, 60)), ('内科', (248, 250, 250), (200, 40, 60)), ('質', (190, 20, 24), (255, 255, 255)), ('麻雀', (20, 90, 60), (255, 255, 255)), ('珈琲', (70, 42, 26), (240, 225, 200)), ('薬', (30, 140, 80), (255, 255, 255)), ('不動産', (250, 250, 250), (30, 60, 140)), ('鮨', (238, 230, 214), (30, 26, 24))]
WD = [('きしめん 笹の庵', (60, 30, 20), (250, 232, 200)), ('ひまわり歯科', (250, 250, 245), (220, 130, 20)), ('喫茶 木の葉', (52, 78, 52), (240, 232, 205)), ('手羽先 つばさ屋', (180, 26, 20), (255, 245, 215)), ('味噌かつ まるよし', (110, 20, 24), (255, 225, 140)), ('英語教室 みらい', (30, 90, 170), (255, 255, 255)), ('ささしま薬局', (20, 130, 90), (255, 255, 255)), ('レンタカー', (240, 120, 20), (255, 255, 255)), ('金券・チケット', (245, 215, 30), (190, 20, 30)), ('うどん そば', (235, 225, 205), (40, 34, 30)), ('笹の宿 ホテル', (28, 32, 52), (225, 205, 150)), ('酒場 みなと', (24, 40, 80), (255, 230, 150)), ('コンタクト', (250, 250, 252), (0, 120, 190)), ('旅行案内', (0, 130, 180), (255, 255, 255)), ('時間貸 駐車場', (250, 205, 20), (30, 30, 30)), ('貸会議室', (90, 94, 100), (255, 255, 255))]
BB = [('ういろう 青楓堂', '名古屋みやげに', (238, 232, 214), (60, 90, 60)), ('地酒 濃尾の月', '冷やして どうぞ', (18, 28, 62), (240, 225, 170)), ('ひより生命', 'となりにいる安心', (120, 190, 225), (255, 255, 255)), ('求人なごや', 'きょうから働ける', (250, 205, 30), (190, 24, 40))]
for a_, b_ in E_.get('words', {}).items(): UP, WD, BB = [[tuple(v.replace(a_, b_) if isinstance(v, str) else v for v in q) for q in L_] for L_ in (UP, WD, BB)]
for i, (t, bg, fg) in enumerate(UP): # 16 upright ones, 64 x 256
    x = i * 64; dr.rectangle((x, 0, x + 63, 255), bg); dr.rectangle((x + 2, 2, x + 61, 253), outline=fg, width=1); h = 236 / max(2, len(t))
    for j, ch in enumerate(t): T_(x + 4, 10 + (236 - h * len(t)) / 2 + j * h, x + 60, 10 + (236 - h * len(t)) / 2 + (j + 1) * h, ch if ch != 'ー' else '｜', fg)
for i, (t, bg, fg) in enumerate(WD): x, y = i % 4 * 256, 256 + i // 4 * 64; dr.rectangle((x, y, x + 255, y + 63), bg); T_(x + 6, y + 4, x + 250, y + 60, t, fg)
for i, (t, u_, bg, fg) in enumerate(BB): # 4 large ones for roofs, 512 x 256
    x, y = i % 2 * 512, 512 + i // 2 * 256
    for r_ in range(256): dr.line((x, y + r_, x + 511, y + r_), tuple(int(c * (1.05 - .3 * r_ / 255)) if c * (1.05 - .3 * r_ / 255) < 255 else 255 for c in bg))
    if i == 0: [dr.rounded_rectangle((x + 330 + k * 44, y + 150 - k * 6, x + 366 + k * 44, y + 226 - k * 6), 6, c) for k, c in enumerate(((255, 255, 250), (150, 180, 110), (120, 70, 50), (240, 180, 190)))]
    if i == 1: dr.ellipse((x + 380, y + 20, x + 480, y + 120), (250, 240, 200)); dr.polygon([(x + 400, y + 256), (x + 400, y + 150), (x + 418, y + 128), (x + 418, y + 90), (x + 438, y + 90), (x + 438, y + 128), (x + 456, y + 150), (x + 456, y + 256)], (30, 70, 50))
    if i == 2: dr.pieslice((x + 340, y + 150, x + 560, y + 370), 180, 360, (250, 215, 90)); dr.rectangle((x, y + 236, x + 511, y + 255), (90, 160, 90))
    if i == 3: dr.rectangle((x, y + 200, x + 511, y + 255), fg)
    T_(x + 16, y + 40, x + (320 if i in (0, 2) else 370), y + 150, t, fg, 3); T_(x + 20, y + 160, x + (310 if i in (0, 2) else 360), y + 200, u_, fg if i != 3 else (60, 40, 20), 1)
im.save(sys.argv[3] + f'/{PK}_g.webp', quality=80, method=6)
sp, su, sn_, SI = [], [], [], [[], []]; prepare(P['cw']); CW = P['cw']; BLD = [q[6] for q in SG]; from shapely import STRtree; TB = STRtree(BLD); cnt = [0, 0, 0]
def face(c, ax, up_, uv, no, side): # a flat piece round c, half sizes along ax and up; uv = x0 y0 x1 y1 in the picture
    q = [c - ax - up_, c + ax - up_, c + ax + up_, c - ax + up_]; t = [(uv[0], uv[3]), (uv[2], uv[3]), (uv[2], uv[1]), (uv[0], uv[1])]
    if np.dot(np.cross(q[1] - q[0], q[2] - q[0]), no) < 0: q = [q[1], q[0], q[3], q[2]]
    k = len(sp); sp.extend([[*[round(v * 50) for v in z], 0] for z in q]); su.extend(t); sn_.extend([[int(round(v * 127)) for v in no] + [0]] * 4); SI[side] += [k, k + 1, k + 2, k, k + 2, k + 3]
def slab_(c, ax, up_, dp, uv, no, side, both=False): # a board with a front (and a back), and edges in its own ground colour
    face(c + no * dp, ax, up_, uv, no, side); e = (uv[0] + 3, uv[1] + 3, uv[0] + 5, uv[1] + 5); l = np.linalg.norm(ax); a = ax / l; h = np.linalg.norm(up_)
    if both: face(c - no * dp, ax, up_, uv, -no, side)
    face(c + ax, no * dp, up_, e, a, side); face(c - ax, no * dp, up_, e, -a, side); face(c - up_, ax, no * dp, e, np.array([0, -1., 0]), side); face(c + up_, ax, no * dp, e, np.array([0, 1., 0]), side)
for cx_, cy_, H, y0, gf, f, hull, tr, nn, b in SG:
    if abs(cy_) > 250 or H < 7 or H > 95: continue
    rg = list(orient(hull.simplify(.3), 1.).exterior.coords); C_ = tr.reshape(-1, 3); side = int(cy_ > 0); ho = Polygon(rg)
    for p, q in zip(rg, rg[1:]):
        l = math.dist(p, q); 
        if l < 5: continue
        al = np.array([(q[0] - p[0]) / l, 0, (q[1] - p[1]) / l]); no = np.array([al[2], 0, -al[0]]); mid = Point((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        if ho.contains(Point(mid.x + no[0] * .3, mid.y + no[2] * .3)): no = -no
        o_ = Point(mid.x + no[0] * 4, mid.y + no[2] * 4)
        if CW.distance(mid) > 8 or any(BLD[z].contains(o_) and BLD[z] is not hull for z in TB.query(o_)): continue
        # the wall must really stand on this line from the street up
        ds = np.abs((C_[:, 0] - p[0]) * no[0] + (C_[:, 2] - p[1]) * no[2]); tl = (C_[:, 0] - p[0]) * al[0] + (C_[:, 2] - p[1]) * al[2]; on = ds < .25; ends = [C_[on & (np.abs(tl - z) < .6)][:, 1] for z in (0, l)]
        if any(len(z) < 2 or z.min() > y0 + 1 for z in ends): continue
        top = min(z.max() for z in ends) - y0; at = lambda t, y, d: np.array([p[0] + al[0] * t + no[0] * d, y0 + y, p[1] + al[2] * t + no[2] * d]); r_ = rs.random()
        if top > 8.5 and r_ < .62: # one or two upright ones by the corner, sticking out over the pavement
            t = .5 if rs.random() < .5 else l - .5; y = 3.4 + (gf or 3.4) * .15
            for _ in range(rs.choice((1, 1, 2, 3))):
                h = min(rs.choice((2.6, 3.4, 4.4)), top - y - .8)
                if h < 2: break
                k = rs.randrange(16); slab_(at(t, y + h / 2 + .3, .75), no * h / 8, np.array([0, h / 2, 0]), .12, (k * 64, 0, k * 64 + 64, 256), al, side, True); y += h + .3; cnt[0] += 1
        if top > 5 and rs.random() < .55 and l > 7: # a board over the shop
            for t in np.arange(3.4, l - 3, rs.choice((8., 11., 14.))): k = rs.randrange(16); bw_ = rs.choice((2., 2.4, 2.8)); slab_(at(t, 3.55, .08), al * min(bw_, l / 2 - .3), np.array([0, min(bw_, l / 2 - .3) / 4, 0]), .08, (k % 4 * 256, 256 + k // 4 * 64, k % 4 * 256 + 256, 320 + k // 4 * 64), no, side); cnt[1] += 1
        if 14 < top < 40 and l > 9 and rs.random() < .16 and top > H - 6: # a large one on the roof's edge
            k = rs.randrange(4); a = min(l / 2 - .5, 5.); slab_(at(l / 2, top + .8 + a / 2, -.5), al * a, np.array([0, a / 2, 0]), .15, (k % 2 * 512, 512 + k // 2 * 256, k % 2 * 512 + 512, 768 + k // 2 * 256), no, side); cnt[2] += 1
sp = np.array(sp, np.int64); sp[:, 1] -= 38 * 50; su = np.array(su); I = np.array(SI[0] + SI[1], np.uint32); raw = np.array([len(sp), len(I), len(SI[0])], np.int32).tobytes() + sp.astype(np.int16).tobytes() + su.astype(np.int16).tobytes() + np.array(sn_, np.int8).tobytes() + I.tobytes(); open(sys.argv[3] + f'/{PK}_s.bin', 'wb').write(gzip.compress(raw, 9)); print('signs', cnt, len(I) // 3, 'triangles', os.path.getsize(sys.argv[3] + f'/{PK}_s.bin') >> 10, 'KB', os.path.getsize(sys.argv[3] + f'/{PK}_g.webp') >> 10, 'KB')
