# The printed and painted things of the drinks machines: door pictures, price cards, buttons, the coin panel, the bins' labels; one sheet, vend.ktx2, and vend_at.json (where each lies)
#   python vendart.py DIR      DIR as for gift.py.  The three makers (木曽しずく, 紅葉茶房, 青波ソーダ) are invented, as are the drinks (drinks.py); no real brand, mark or machine is copied
# The sheet's alpha says how a spot shines: .5 to 1 = paint or plastic, from glossy to dull; under .5 = bare metal, from polished to brushed
import os, sys
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pack.py'), encoding='utf8').read(); exec(src[:src.index('# --- lunch boxes')]); ITEMS.clear(); rs = np.random.RandomState(5)
P_ = lambda r: .5 + r * .5; M_ = lambda r: r * .5 # shine of plastic, of metal
mixc = lambda a, b, k: tuple(int(x * (1 - k) + y * k) for x, y in zip(a, b)); WH, NV, RD, BL = (246, 247, 246), (18, 52, 104), (158, 22, 30), (12, 70, 158)
def noise(im, s=2., g=1): a = np.asarray(im, float); n = rs.randn(a.shape[0] // g + 1, a.shape[1] // g + 1, 1).repeat(g, 0).repeat(g, 1)[:a.shape[0], :a.shape[1]]; return Image.fromarray(np.clip(a + n * s, 0, 255).astype('uint8'))
def vgrad(w, h, a, b): im, d, W, H = canvas(w, h, a); t = np.linspace(0, 1, H)[:, None, None]; return Image.fromarray((np.array(a, float) * (1 - t) + np.array(b, float) * t).repeat(W, 1).astype('uint8'))
def drop(d, x, y, r, c, hi=None): # a drop of water
    p = [(x + r * math.sin(t) * (math.sin(t / 2) ** 1.6), y - r * math.cos(t) * 1.25) for t in np.linspace(0, 2 * math.pi, 60)]; d.polygon(p, fill=c); hi and d.arc([x - r * .55, y - r * .1, x + r * .55, y + r * .95], 100, 170, fill=hi, width=max(2, int(r * .12)))
def leafm(d, x, y, r, a0, c): # a maple leaf
    p = []
    for i, (an, l) in enumerate(((-150, .55), (-128, .30), (-100, .85), (-72, .36), (-45, 1.0), (-22, .42), (0, 1.12), (22, .42), (45, 1.0), (72, .36), (100, .85), (128, .30), (150, .55), (180, .18))): t = math.radians(an + a0); p.append((x + r * l * math.sin(t), y - r * l * math.cos(t)))
    d.polygon(p, fill=c); t = math.radians(180 + a0); d.line([(x, y), (x + r * .8 * math.sin(t), y - r * .8 * math.cos(t))], fill=c, width=max(2, int(r * .07)))
# ---- the pictures on the doors, 640 x 330 mm
im = vgrad(320, 165, (232, 244, 250), (150, 204, 234)); d = ImageDraw.Draw(im); W, H = im.size
for k, (c, y) in enumerate((((176, 214, 236), .46), ((112, 172, 214), .58), ((58, 126, 184), .72), ((26, 86, 150), .86))): d.polygon([(0, H)] + [(x, H * (y - .17 * abs(math.sin(x / W * 3.1416 * (1.5 + k * .8) + k * 1.3)) ** 1.5)) for x in range(0, W + 8, 8)] + [(W, H)], fill=c)
drop(d, W * .15, H * .36, H * .19, (30, 104, 178), (220, 240, 252)); T(d, W * .28, H * .28, '木曽しずく', H * .26, NV, a='lm', bold=.05); T(d, W * .285, H * .48, '山からとどく、つめたい一本。', H * .085, (30, 70, 120), a='lm'); T(d, W * .965, H * .93, 'KISO SHIZUKU', H * .065, WH, a='rm', bold=.03); item('A0', 320, 165, noise(im), P_(.25))
im = vgrad(320, 165, (150, 20, 28), (112, 12, 22)); d = ImageDraw.Draw(im); W, H = im.size; asanoha(d, W, H, 64, (164, 34, 40))
for x, y, r, a, c in ((.80, .36, .26, 20, (232, 120, 40)), (.93, .66, .18, -35, (240, 176, 60)), (.70, .74, .15, 70, (214, 74, 34)), (.68, .18, .08, 120, (240, 150, 50)), (.97, .18, .11, 200, (236, 190, 90))): leafm(d, W * x, H * y, H * r, a, c)
T(d, W * .05, H * .32, '紅葉茶房', H * .30, (255, 246, 226), a='lm', bold=.05); T(d, W * .055, H * .56, 'お茶と珈琲、ほっとひと息。', H * .085, (250, 220, 170), a='lm'); T(d, W * .055, H * .90, 'MOMIJI SABO', H * .07, (240, 190, 110), a='lm', bold=.03); item('A1', 320, 165, noise(im), P_(.25))
im = vgrad(320, 165, (10, 64, 150), (16, 104, 190)); d = ImageDraw.Draw(im); W, H = im.size
for k in range(5): d.line([(x, H * (.60 + .09 * k + .05 * math.sin(x / W * 12 + k * 1.1))) for x in range(0, W + 8, 8)], fill=mixc((40, 124, 206), (240, 250, 255), k / 4), width=int(H * .035))
for x, y, r in zip(rs.rand(46), rs.rand(46), rs.rand(46)): q = H * (.008 + .028 * r * r); d.ellipse([W * x - q, H * y - q, W * x + q, H * y + q], outline=(200, 232, 250), width=3)
T(d, W * .05, H * .30, '青波ソーダ', H * .27, WH, a='lm', bold=.05, edge=(8, 40, 110)); T(d, W * .055, H * .50, 'しゅわっと、海の気分。', H * .085, (210, 236, 252), a='lm'); T(d, W * .96, H * .30, 'AONAMI', H * .10, (150, 210, 245), a='rm', bold=.04); item('A2', 320, 165, noise(im), P_(.25))
# ---- the lit boards over the bottles, 940 x 105 mm
for i, (c, ink, a, b) in enumerate(((WH, NV, '木曽しずく', '冷たい飲みもの  120円から'), ((255, 244, 222), (140, 16, 24), '紅葉茶房', 'あたたかい お茶・珈琲 あります'), ((226, 242, 252), BL, '青波ソーダ', '炭酸・果汁・スポーツ'))):
    im, d, W, H = canvas(470, 53, c); d.rectangle([0, H * .90, W, H], fill=ink); T(d, W * .03, H * .46, a, H * .56, ink, a='lm', bold=.05); T(d, W * .965, H * .47, b, H * .34, ink, a='rm', bold=.03); item('H%d' % i, 470, 53, im, P_(.3))
# ---- price cards and buttons
for y in (120, 130, 150, 160, 170): im, d, W, H = canvas(64, 26, (252, 252, 250)); T(d, W * .44, H * .52, str(y), H * .74, (24, 26, 30), bold=.06); T(d, W * .84, H * .60, '円', H * .42, (24, 26, 30), bold=.04); item('p%d' % y, 64, 26, im, P_(.4))
for n, c, t in (('bc', (22, 104, 196), 'つめたい'), ('bh', (206, 40, 36), 'あたたかい')):
    im, d, W, H = canvas(64, 22, (214, 218, 220)); d.rounded_rectangle([W * .02, H * .05, W * .98, H * .95], H * .22, fill=(240, 243, 245), outline=(150, 156, 160), width=5); d.rounded_rectangle([W * .07, H * .18, W * .93, H * .80], H * .16, fill=c); d.rectangle([W * .10, H * .22, W * .90, H * .34], fill=tuple(min(255, int(v * 1.25 + 34)) for v in c)); T(d, W * .5, H * .54, t, H * .40, (255, 255, 255), bold=.05, maxw=W * .76); item(n, 64, 22, im, P_(.3))
im, d, W, H = canvas(64, 22, (214, 218, 220)); d.rounded_rectangle([W * .02, H * .05, W * .98, H * .95], H * .22, fill=(240, 243, 245), outline=(150, 156, 160), width=5); d.rounded_rectangle([W * .07, H * .18, W * .93, H * .80], H * .16, fill=(58, 20, 22)); T(d, W * .5, H * .50, '売切', H * .46, (255, 96, 70), bold=.06); item('bs', 64, 22, im, P_(.3))
# ---- the panel with the money, 270 x 300 mm: brushed steel, what stands on it is laid there as shapes (vend.py)
im, d, W, H = canvas(270, 300, (150, 153, 156)); a = np.asarray(im, float) + np.cumsum(rs.randn(H, W // 64 + 2, 1), 1).repeat(64, 1)[:, :W] * .5 + rs.randn(H, 1, 1) * 3.5; im = Image.fromarray(np.clip(a, 0, 255).astype('uint8')); d = ImageDraw.Draw(im); K_ = W / 270; DK = (30, 32, 36)
def tx(x, y, s, z, c=DK, a='mm', b=.04): T(d, x * K_, y * K_, s, z * K_, c, a=a, bold=b)
tx(20, 20, '金額', 13, a='lm'); tx(20, 104, 'お札  1,000円札のみ', 12, a='lm'); d.polygon([(118 * K_, 166 * K_), (134 * K_, 166 * K_), (126 * K_, 154 * K_)], fill=(200, 40, 40)); tx(214, 20, '硬貨投入口', 12); tx(214, 98, '返却レバー', 12); tx(20, 190, '10・50・100・500円  お使いになれます', 10.5, a='lm'); d.line([(16 * K_, 206 * K_), (254 * K_, 206 * K_)], fill=(110, 114, 118), width=3)
tx(20, 222, 'お問い合わせのときは', 10.5, a='lm'); tx(20, 238, '機械番号をお知らせください', 10.5, a='lm'); d.rectangle([20 * K_, 252 * K_, 130 * K_, 276 * K_], fill=(250, 250, 246), outline=(60, 60, 60), width=3); tx(75, 264, '機械番号 名-021', 11); item('ctl', 270, 300, im, M_(.62))
im, d, W, H = canvas(120, 44, (12, 20, 16)); T(d, W * .92, H * .52, '160', H * .78, (96, 255, 150), a='rm', bold=.03); T(d, W * .06, H * .30, '投入', H * .26, (70, 200, 110), a='lm'); item('led', 120, 44, im, P_(.15))
im, d, W, H = canvas(110, 110, (26, 28, 32)); d.rounded_rectangle([W * .05, H * .05, W * .95, H * .95], W * .12, outline=(70, 74, 80), width=6)
for r in (.34, .26, .18): d.arc([W * (.5 - r), H * (.50 - r), W * (.5 + r), H * (.50 + r)], 215, 325, fill=(120, 205, 250), width=int(W * .035))
d.ellipse([W * .45, H * .46, W * .55, H * .56], fill=(120, 205, 250)); T(d, W * .5, H * .70, 'ここにタッチ', H * .115, WH, bold=.05); T(d, W * .5, H * .84, '電子マネー', H * .085, (180, 186, 194)); item('ic', 110, 110, im, P_(.2))
im, d, W, H = canvas(230, 24, (30, 32, 36)); T(d, W * .5, H * .5, 'とりだし口  PICK UP HERE', H * .56, WH, bold=.03); item('out', 230, 24, im, P_(.4))
im, d, W, H = canvas(90, 20, (30, 32, 36)); T(d, W * .5, H * .5, 'おつり・返却口', H * .62, WH, bold=.03); item('chg', 90, 20, im, P_(.4))
im, d, W, H = canvas(110, 150, (252, 252, 248)); d.rectangle([0, 0, W, H * .2], fill=(20, 120, 74)); T(d, W * .5, H * .10, 'ご注意', H * .10, WH, bold=.05); [T(d, W * .07, H * (.30 + .115 * i), s, H * .066, DK, a='lm', maxw=W * .88) for i, s in enumerate(('・あたたかい缶は熱く', '　なっています。', '・たおしたり、ゆらしたり', '　しないでください。', '・お酒は販売しません。', '・空き容器は回収箱へ。'))]; item('st', 110, 150, im, P_(.5))
# ---- the bins' labels and the sides' sign
def bottle_(d, x, y, h, c): w = h * .30; d.rectangle([x - w * .20, y - h * .5, x + w * .20, y - h * .42], fill=c); d.polygon([(x - w * .18, y - h * .40), (x + w * .18, y - h * .40), (x + w * .5, y - h * .20), (x + w * .5, y + h * .5), (x - w * .5, y + h * .5), (x - w * .5, y - h * .20)], fill=c); d.rectangle([x - w * .5, y - h * .06, x + w * .5, y + h * .18], fill=mixc(c, (255, 255, 255), .72))
def can_(d, x, y, h, c): w = h * .5; d.rounded_rectangle([x - w * .5, y - h * .5, x + w * .5, y + h * .5], w * .14, fill=c); d.rectangle([x - w * .5, y - h * .20, x + w * .5, y + h * .22], fill=mixc(c, (255, 255, 255), .72))
for i, (t, e, c) in enumerate((('ペットボトル', 'PET Bottles', (24, 104, 190)), ('びん・かん', 'Bottles & Cans', (26, 134, 74)), ('その他のゴミ', 'Other Waste', (214, 128, 20)))):
    im, d, W, H = canvas(330, 190, WH); d.rectangle([0, 0, W, H * .10], fill=c); T(d, W * .62, H * .46, t, H * .24, c, bold=.05, maxw=W * .62); T(d, W * .60, H * .74, e, H * .115, (70, 74, 80))
    if i == 0: bottle_(d, W * .14, H * .56, H * .66, c)
    elif i == 1: bottle_(d, W * .08, H * .56, H * .62, c); can_(d, W * .205, H * .655, H * .42, c)
    else: d.polygon([(W * .07, H * .36), (W * .21, H * .36), (W * .19, H * .86), (W * .09, H * .86)], fill=c); d.rectangle([W * .05, H * .28, W * .23, H * .34], fill=c)
    item('g%d' % i, 330, 190, im, P_(.4))
for i, (t, c, ink) in enumerate((('木曽しずく', (232, 234, 234), (30, 104, 178)), ('紅葉茶房', (158, 22, 30), (255, 240, 214)), ('青波ソーダ', (12, 70, 158), (235, 246, 252)))): im, d, W, H = canvas(90, 420, c); T(d, W * .5, H * .42, t, W * .56, ink, 1, .04); item('v%d' % i, 90, 420, im, P_(.25))
# ---- brushed steel for the bins, 400 x 400 mm: fine lines along, faint stains and a few scratches
im, d, W, H = canvas(150, 150, (158, 161, 164)); g_ = np.cumsum(rs.randn(H, W // 32 + 2, 1), 1).repeat(32, 1)[:, :W]; yy = np.linspace(0, 1, H)[:, None, None]; a = np.asarray(im, float) + g_ * .7 + rs.randn(H, 1, 1) * 4 + 7 * np.sin(yy * 5 + 1); im = Image.fromarray(np.clip(a, 0, 255).astype('uint8')); d = ImageDraw.Draw(im)
for _ in range(16): x, y, l = rs.rand() * W, rs.rand() * H, (.03 + .10 * rs.rand()) * W; t = rs.randn() * .25; d.line([(x, y), (x + l, y + l * t)], fill=(188, 190, 193) if rs.rand() < .5 else (132, 135, 138), width=2)
item('brs', 150, 150, im, M_(.60))
# ---- plain colours
for n, c, r in (('m0', (232, 234, 234), P_(.28)), ('m1', (158, 22, 30), P_(.25)), ('m2', (12, 70, 158), P_(.25)), ('blk', (26, 27, 29), P_(.45)), ('smk', (16, 17, 19), P_(.10)), ('gry', (120, 123, 126), P_(.5)), ('lgt', (226, 229, 231), P_(.45)), ('wht', (246, 248, 250), P_(.5)), ('stl', (166, 169, 172), M_(.55)), ('chr', (196, 198, 200), M_(.2)), ('hol', (7, 7, 8), P_(.9)), ('grn', (110, 255, 160), P_(.3)), ('red', (200, 36, 30), P_(.3)), ('lin', (120, 124, 128), P_(.6))): item(n, 8, 8, Image.new('RGB', (24, 24), c), r)
SZ = {'A': (832, 429), 'H': (1100, 124), 'p': (128, 52), 'b': (160, 55), 'g': (400, 230), 'v': (118, 550)}; SPEC = dict(ctl=(486, 540), led=(200, 73), ic=(256, 256), brs=(300, 300), out=(560, 58), chg=(216, 48), st=(216, 295), blk=(8, 8), grn=(8, 8), gry=(8, 8))
s_ = src[src.index('import subprocess; ENC'):src.index("isP = lambda")].replace("SIZE = lambda", "SIZE_ = lambda"); SIZE = lambda n, w, h: SPEC.get(n) or (SZ.get(n[0]) if w > 8 else (w, h)) or (w, h)
exec(s_); ITEMS[:] = ITEMS; sheet('vend', 2048, 1664, ITEMS); json.dump(POS, open(os.path.join(DIR, 'vend_at.json'), 'w'))
# ---- the shapes of the bottles alone, cut out of real.bin, for stations without the shops: vendb.bin, vendb.json
if os.environ.get('REAL'):
    J = json.load(open(os.path.join(os.environ['REAL'], 'real.json'))); B = open(os.path.join(os.environ['REAL'], 'real.bin'), 'rb').read(); out = bytearray(); M = {}
    def put(o, n): out.extend(b'\0' * (-len(out) % 4)); p = len(out); out.extend(B[o:o + n]); return p
    for k, m in J['model'].items():
        if k[:2] in ('b_', 'l_') and not k.endswith('tall'): M[k] = dict(count=m['count'], index=m['index'], pos=put(m['pos'], m['count'] * 12), nor=put(m['nor'], m['count'] * 4), idx=put(m['idx'], m['index'] * 2), uv=None)
    open(os.path.join(DIR, 'vendb.bin'), 'wb').write(out); json.dump(dict(model=M, drinks=J['drinks']), open(os.path.join(DIR, 'vendb.json'), 'w'), separators=(',', ':'))
