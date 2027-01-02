# Upright posters for the frames in the hall: platform/posters.webp, 4 x 2 pictures of 1.03 m by 1.45 m
#   python posters.py DIR OUT.webp     DIR and HD as for prints.py: round CC0 photos of Poly Haven, and sweets rendered by sweets.py. Words and shops are invented
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); s_ = open(os.path.join(HERE, 'prints.py'), encoding='utf8').read().split('\n'); i_ = next(i for i, l in enumerate(s_) if l.startswith('W, H')); exec('\n'.join(s_[1:i_]))
W, H, Z = 512, 720, 2; w, h = W * Z, H * Z; WH = (255, 255, 255); DK = (52, 30, 20); G_ = lambda a, b: np.linspace(a, b, h)[:, None, None]
ph = lambda n, u, p, f, k=1.14, b=1.05: vivid(view(n, u, p, f, w, h), k, b)
def sky(im, big, small, foot, ink=WH, tint=(10, 30, 70), k=.55, size=.135, top=.10, up=False): # words on the sky, a darker foot with who it is from
    a = np.asarray(im.convert('RGB').resize((w, h), Image.LANCZOS), np.float32); y = G_(0, 1); g = np.clip(1 - y / .48, 0, 1) ** 1.2 * k; a = a * (1 - g) + np.array(tint, np.float32) * g; a *= 1 - .55 * np.clip((y - .80) / .2, 0, 1); im = Image.fromarray(np.clip(a, 0, 255).astype('uint8')); d = ImageDraw.Draw(im); z = w * size
    if up:
        for i, t in enumerate(big): T(d, w * .86 - i * z * 1.3, h * top + z * .5, t, z, ink, 1, .012)
        T(d, w * .06, h * .905, small, h * .024, ink, a='lm', bold=.012)
    else:
        for i, t in enumerate(big): T(d, w * .07, h * top + i * z * 1.22 + z * .4, t, z, ink, a='lm', bold=.02)
        T(d, w * .075, h * top + len(big) * z * 1.22 + z * .22, small, h * .024, ink, a='lm', bold=.012)
    T(d, w * .94, h * .955, foot, h * .0205, WH, a='rm', bold=.012); return im.resize((W, H), Image.LANCZOS)
def food(n, big, small, price, foot, paper, ink, band): # a shop's: the picture below, words on paper above
    im = Image.new('RGB', (w, h), paper); q = Image.open(os.path.join(DIR_, 'post_%s.png' % n)).convert('RGB'); k = h * .60 / q.height; q = q.resize((int(q.width * k), int(q.height * k)), Image.LANCZOS); x = int((q.width - w) * .62); m = Image.fromarray((np.clip((np.arange(q.height) / q.height) / .22, 0, 1)[:, None] ** 1.5 * 255 * np.ones((1, w))).astype('uint8')); im.paste(q.crop((x, 0, x + w, q.height)), (0, h - q.height), m); d = ImageDraw.Draw(im); z = w * .125
    d.rectangle([0, 0, w, h * .018], fill=band); d.rectangle([0, h * .93, w, h], fill=band)
    for i, t in enumerate(big): T(d, w * .5, h * .105 + i * z * 1.25, t, z, ink, a='mm', bold=.02)
    T(d, w * .5, h * .105 + len(big) * z * 1.25 - z * .12, small, h * .026, ink, a='mm', bold=.012); T(d, w * .5, h * .105 + len(big) * z * 1.25 + z * .42, price, h * .030, band, a='mm', bold=.03); T(d, w * .5, h * .965, foot, h * .024, WH, a='mm', bold=.014); return im.resize((W, H), Image.LANCZOS)
FT = '尾張みちくさ観光案内'
L = [lambda: sky(ph('autumn_forest_04', .605, 2, 66), ['落葉の', '小径'], '朝いちばんの光を 歩く', FT, tint=(40, 16, 10), k=.1, top=.58), lambda: sky(ph('lago_disola', .70, 6, 62), ['雪どけの', '湖へ'], '山の駅から バスで四十分', FT), lambda: sky(ph('crystal_falls', .115, 8, 64, 1.1, 1.35), ['滝の音'], '森の奥で 耳をすます', FT, tint=(8, 24, 20), up=True, size=.17), lambda: sky(ph('flower_road', .985, 6, 62), ['菜の花', '日和'], 'どこまでも 黄色い道', FT, tint=(10, 50, 130), k=.35),
  lambda: food('baum', ['焼きたて', 'バウムクーヘン'], '一層ずつ 手で焼いて 二十四層', '一箱 1,296円', 'ご当地みやげ みちくさ　改札の外', (250, 244, 230), DK, (122, 74, 38)), lambda: sky(ph('ninomaru_teien', .30, 0, 66), ['庭の朝'], '石と松と 水のほとり', FT, tint=(8, 24, 12), up=True, size=.17), lambda: food('castella', ['ふんわり', 'カステラ'], '底のざらめが しゃりっと', '半斤 864円', 'おみやげ おびや　改札内', (253, 247, 226), DK, (176, 52, 44)), lambda: sky(ph('snowy_forest_path_01', .90, 8, 66), ['白い森', '日帰り'], '始発で行けば まだ だれもいない', FT, tint=(20, 40, 80), k=.5)]
O = Image.new('RGB', (W * 4, H * 2)); [O.paste(f(), (i % 4 * W, i // 4 * H)) for i, f in enumerate(L)]; O.save(OUT_, quality=86, method=6); print(os.path.getsize(OUT_) // 1024, 'kB')
