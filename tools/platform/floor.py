# The floor of a platform: paving that repeats every 1.2 m (floor.webp) and the strip along the platform's edge (edge.webp).
#   python floor.py OUTDIR
import sys, os, numpy as np
from PIL import Image, ImageDraw
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'; R = np.random.RandomState(4)
def grain(im, a): h, w = im.shape[:2]; return np.clip(im + (R.rand(h, w, 1) - .5) * a, 0, 255)
def brick(d, x, y, w, h, c, k=4):
    for ox in (-k, 0, k): pass
    d.rectangle([x + 1.4, y + 1.4, x + w - 1.4, y + h - 1.4], fill=c)
S = 1024; U = S / 1.2 # paving stones 200 x 100 mm, laid lengthways, each row half a stone further
im = Image.new('RGB', (S, S), (118, 113, 106)); d = ImageDraw.Draw(im); w, h = .2 * U, .1 * U
for r in range(12):
    for c in range(-1, 7):
        x = c * w + (r % 2) * w / 2; k = (c % 6) * 31 + r * 7; v = np.random.RandomState(k + 5).randint(-11, 12); t = np.random.RandomState(k + 99).randint(-4, 5); col = (174 + v + t, 167 + v, 155 + v - t); brick(d, x, r * h, w, h, col)
a = np.asarray(im, float); a = grain(a, 16); a[:6, :6] = 190 # the corner the walls take their (plain) colour from
Image.fromarray(a.astype('uint8')).resize((512, 512), Image.LANCZOS).save(os.path.join(OUT, 'floor.webp'), quality=84, method=6)
# across: 1.2 m from the platform's edge inward (from the left); along: 1.2 m
im = Image.new('RGB', (S, S), (118, 113, 106)); d = ImageDraw.Draw(im); m = lambda v: v * U
for r in range(12):
    for c in range(0, 7): x = c * w + (r % 2) * w / 2 - .04 * U; v = np.random.RandomState(c * 17 + r).randint(-9, 10); brick(d, x, r * h, w, h, (166 + v, 159 + v, 146 + v))
d.rectangle([0, 0, m(.13), S], fill=(196, 195, 190)); d.rectangle([m(.13), 0, m(.5), S], fill=(128, 128, 126)) # stone edge, then the plinth the doors stand on
for y in range(2): d.line([0, m(.6) * y, m(.5), m(.6) * y], fill=(92, 92, 90), width=3)
for i in range(4): # yellow tiles for the blind, 300 mm with 25 dots; a bar on the side away from the edge
    y = m(.3) * i; d.rectangle([m(.72) + 2, y + 2, m(1.02) - 2, y + m(.3) - 2], fill=(222, 170, 44))
    for a_ in range(5):
        for b in range(5): cx, cy = m(.72 + .03 + a_ * .06), y + m(.03 + b * .06); r = m(.0135); d.ellipse([cx - r + 2, cy - r + 3, cx + r + 2, cy + r + 3], fill=(158, 114, 26)); d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(240, 194, 74))
    d.rectangle([m(1.05), y + 4, m(1.085), y + m(.3) - 4], fill=(222, 170, 44))
Image.fromarray(grain(np.asarray(im, float), 15).astype('uint8')).resize((512, 512), Image.LANCZOS).save(os.path.join(OUT, 'edge.webp'), quality=84, method=6)
print({f: os.path.getsize(os.path.join(OUT, f)) for f in ('floor.webp', 'edge.webp')})
