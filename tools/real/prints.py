# Posters for the light boxes in the hall and the walls of the shops: platform/prints.webp, 2 x 4 pictures of 3 m by 1.69 m
#   python prints.py DIR OUT.webp      DIR holds post_*.png (POSTER=1 sweets.py), HD the round CC0 photos of Poly Haven (see press.py). Words and shops are invented
import os, sys; import numpy as np
DIR_, OUT_ = sys.argv[1:3]; HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv[1] = DIR_
s_ = open(os.path.join(HERE, 'pack.py'), encoding='utf8').read(); exec(s_[:s_.index('# --- lunch boxes')]); s_ = open(os.path.join(HERE, 'press.py'), encoding='utf8').read().split('\n'); exec('\n'.join(s_[1:s_.index(next(l for l in s_ if l.startswith('MAG')))]).replace('4096', '8192').replace('2048', '4096').replace('2046', '4094'))
W, H = 1024, 576; Z = 2
def poster(im, big, small, foot, ink, side='l', shade=(0, 0, 0), k=.55, size=.17, vert=0):
    im = im.convert('RGB').resize((W * Z, H * Z), Image.LANCZOS); a = np.asarray(im, np.float32); x = np.linspace(0, 1, W * Z)[None, :, None]; g = np.clip(1 - x / .62, 0, 1) if side == 'l' else np.clip((x - .38) / .62, 0, 1); a = a * (1 - k * g ** .8) + np.array(shade, np.float32) * k * g ** .8; y = np.linspace(0, 1, H * Z)[:, None, None]; a = a * (1 - .35 * np.clip((y - .82) / .18, 0, 1)); im = Image.fromarray(np.clip(a, 0, 255).astype('uint8')); d = ImageDraw.Draw(im)
    w, h = W * Z, H * Z; z = h * size
    if vert:
        for i, t in enumerate(big): T(d, w * ((.17 if side == 'l' else .88) - i * z * 1.35 / w), h * .10 + z * .5, t, z, ink, 1, .012)
        T(d, w * (.05 if side == 'l' else .60), h * .90, small, h * .040, ink, a='lm', bold=.01)
    else:
        for i, t in enumerate(big): T(d, w * .05, h * (.20 if len(big) > 1 else .27) + i * z * 1.25, t, z, ink, a='lm', bold=.018)
        T(d, w * .053, h * (.20 if len(big) > 1 else .27) + len(big) * z * 1.25 - z * .30, small, h * .046, ink, a='lm', bold=.008)
    T(d, w * .965, h * .945, foot, h * .036, (255, 255, 255), a='rm', bold=.012); return im.resize((W, H), Image.LANCZOS)
ph = lambda n, u, p, f, k=1.12, b=1.04: vivid(view(n, u, p, f, W * 2, H * 2), k, b); po = lambda n: Image.open(os.path.join(DIR_, 'post_%s.png' % n)); WH = (255, 255, 255); DK = (52, 30, 20)
L = [lambda: poster(ph('small_harbour_sunset', .50, -1, 74, .95, .97), ['冬の海へ'], '夕日が いちばん長い 港町', '尾張みちくさ観光案内', WH, size=.20), lambda: poster(ph('snowy_forest_path_01', .40, 3, 74), ['雪を', '歩く'], '始発で行く 雪の森 日帰り', '尾張みちくさ観光案内', WH, shade=(20, 40, 80), k=.45, size=.20),
  lambda: poster(po('tsuke'), ['味噌', '煮込み'], '土鍋で ぐつぐつ 八丁の味', 'きしめん ひらひら　新幹線ホーム', WH, k=.5, size=.19), lambda: poster(po('uiro'), ['五色ういろ'], 'もちもち 五つの味 972円', 'おみやげ おびや　改札内', DK, shade=(255, 246, 226), k=.72, size=.115),
  lambda: poster(po('pudding'), ['なめらか', 'プリン'], '珈琲と いっしょに どうぞ 480円', '珈琲 ことり　改札内 西側', DK, shade=(255, 250, 240), k=.6, size=.15), lambda: poster(ph('ninomaru_teien', .60, -4, 74), ['庭のある', '町へ'], '石と松と 池のほとり', '尾張みちくさ観光案内', WH, k=.6, size=.18),
  lambda: poster(po('matcha'), ['抹茶', 'フィナンシェ'], '石うす挽きの 濃いお茶で 10個入', 'おみやげ おびや　改札内', DK, shade=(250, 246, 222), k=.72, size=.115), lambda: poster(po('ebisen'), ['手焼き', 'えびせん'], '海の香り 一枚ずつ 16枚入', 'おみやげ おびや　改札内', WH, k=.45, size=.13)]
O = Image.new('RGB', (W * 2, H * 4)); [O.paste(f(), (i % 2 * W, i // 2 * H)) for i, f in enumerate(L) if i not in map(int, filter(None, os.environ.get('SKIP', '').split(',')))]; O.save(OUT_, quality=88, method=6); print(os.path.getsize(OUT_) // 1024, 'kB')
