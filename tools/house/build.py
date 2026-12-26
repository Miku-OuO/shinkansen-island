# Everything the page needs for the houses: python build.py OUTDIR TMPDIR   (first: python tex.py TMPDIR, tex2.py TMPDIR and fac.py TMPDIR; two or three minutes on four cores; bpy numpy scipy pillow)
# OUTDIR/kit.bin: a json head (its length first), then for every corner two groups of four 16-bit numbers, read by the page's shader as a table
#   [x, y, z in 1/200 m, normal] [u, v in 1/4000, place on the shade map, layer | 32 wall colour instead of roof colour | 64 * window number]
# three versions of every house: 0 everything, 1 the shape with the pictures of its walls, 2 for far away (its first faces alone do for the farthest)
import sys, os, json, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); OUT, TX = sys.argv[1], sys.argv[2]
def one(n, at):
    a = sys.argv; sys.argv = ['x', TX, 'lib']; import bake, shape; sys.argv = a; from PIL import Image
    h, O = getattr(shape, n)(); L, ao = bake.shade(h, 256); pic, place, top = bake.pictures(h, O, L, ao); x0, x1, z0, z1 = O; np.save(f'{TX}/ao{n}.npy', ao); pic and pic.save(f'{TX}/pic{n}.png'); q = h.q
    def side(f): N = np.cross(f['P'][1] - f['P'][0], f['P'][2] - f['P'][0]); N /= np.linalg.norm(N); return ('f' if N[2] > .9 else 'b' if N[2] < -.9 else 'r' if N[0] > .9 else 'l'), N
    def painted(f): # a wall seen through its picture
        s, _ = side(f); ox, oy, K = place[s]; U = {'f': lambda p: p[0] - x0, 'r': lambda p: z1 - p[2], 'b': lambda p: x1 - p[0], 'l': lambda p: p[2] - z0}[s]; return dict(f, uv=np.array([((ox + U(p) * K) / 512, (oy + p[1] * K) / 512 + at % 2 * .5) for p in f['P']]), layer=shape.PIC + at // 2)
    dot = [(255, 255)] * 4; sets = [[(f, L[k]) for k, f in enumerate(q) if f['lv'] < 3], [], []] # dot 255, 255 is left white
    for k, f in enumerate(q):
        if 1 <= f['lv'] < 3: sets[1].append((painted(f), dot) if f['tag'] == 'w' and f['layer'] in (shape.WALL, shape.SIDE, shape.METAL) else (f, L[k]))
    far = [dict(f) for f in q if f['lv'] == 2 and f['tag'] == 'w']; done = []
    for f in sorted(far, key=lambda f: f['P'][:, 1].min()): # both floors of a flat wall in one face
        for g in done:
            if not np.allclose(f['P'][2], f['P'][3]) and np.allclose(g['P'][3], f['P'][0], atol=.02) and np.allclose(g['P'][2], f['P'][1], atol=.02): g['P'] = np.array([g['P'][0], g['P'][1], f['P'][2], f['P'][3]]); break
        else: done.append(dict(f, P=f['P'].copy()))
    for g in done:
        if g['P'][0][1] < 1: g['P'][:2, 1] = 0
    rf = [(k, f) for k, f in enumerate(q) if f['lv'] >= 2 and f['tag'] == 'r']; hi = lambda f: h.name[0].islower() or f['P'][:, 1].max() > shape.Y2 - .1; sets[2] = [(f, L[k]) for k, f in rf if hi(f)] + [(painted(g), dot) for g in done if hi(g)]; core = len(sets[2]); sets[2] += [(f, L[k]) for k, f in rf if not hi(f)] + [(painted(g), dot) for g in done if not hi(g)]
    data = []
    for S in sets:
        R = []
        for f, l in S:
            N = side(f)[1]; m = np.abs(N).sum(); a, b = N[0] / m, N[2] / m
            if N[1] < 0: a, b = (1 - abs(b)) * (1 if a >= 0 else -1), (1 - abs(a)) * (1 if b >= 0 else -1)
            nn = int(round((a * .5 + .5) * 255)) | int(round((b * .5 + .5) * 255)) << 8; i = f['layer'] | f['tk'] << 5 | min(f['win'], 63) << 6
            for p, u, c in zip(f['P'], f['uv'], l): R += [round(p[0] * 200), round(p[1] * 200), round(p[2] * 200), nn - 32768, round(u[0] * 4000), round(u[1] * 4000), int(min(255, c[0])) + int(min(255, c[1])) * 256 - 32768, i]
        data.append(np.array(R, '<i2'))
    split = [] # front, back, left, right, ground floor then upper floor: where one room ends and the next begins (its lights go on by itself)
    for s_ in 'fblr':
        for up in (0, 1):
            W = {}
            for f in q:
                if f['win'] and side(f)[0] == s_ and abs(side(f)[1][1]) < .1 and (f['P'][:, 1].mean() > 2.9) == bool(up): c = f['P'][:, 0 if s_ in 'fb' else 2]; a = W.setdefault(f['win'], [99, -99]); a[0] = min(a[0], c.min()); a[1] = max(a[1], c.max())
            I = sorted(W.values()); G = [(a[1] + b[0]) / 2 for a, b in zip(I, I[1:]) if b[0] >= a[1] - .01]; split.append(round(float(min(G, key=abs)), 2) if G else 99)
    roofs = [f['P'].round(3).tolist() for f in q if f['tag'] == 'r' and f['lv'] == 2]
    np.savez(f'{TX}/h{n}.npz', a=data[0], b=data[1], c=data[2]); json.dump(dict(name=n, roof=h.roof, box=list(O), core=core, top=float(top), split=split, roofs=roofs), open(f'{TX}/h{n}.json', 'w')); print(n, [len(d) // 32 for d in data], 'core', core)
if len(sys.argv) > 3: one(sys.argv[3], int(sys.argv[4])); sys.exit()
from PIL import Image; import re
names = re.search(r'^ALL = \[(.*)\]', open(HERE + '/shape.py').read(), re.M).group(1).replace(' ', '').split(','); os.makedirs(OUT, exist_ok=True)
from concurrent.futures import ThreadPoolExecutor
only = os.environ.get('ONLY', '').split(); todo = [(i, n) for i, n in enumerate(names) if not only or n in only]
with ThreadPoolExecutor(4) as ex: assert not any(ex.map(lambda q: subprocess.call([sys.executable, '-W', 'ignore', __file__, OUT, TX, q[1], str(q[0])], stdout=open(f'{TX}/{q[1]}.log', 'w'), stderr=subprocess.STDOUT), todo)), 'see ' + TX
[print(open(f'{TX}/{n}.log').read().split('\n')[-2]) for i, n in todo]
J = [json.load(open(f'{TX}/h{n}.json')) for n in names]; D = [np.load(f'{TX}/h{n}.npz') for n in names]; blob = []; at = 0
for k in 'abc':
    for j, d in zip(J, D): a = d[k].reshape(-1, 8); j.setdefault('lod', []).append([at, len(a)]); at += len(a); blob.append(a)
PN = [n for n in names if n[0] != 'u']; FC = [0, 1, 2, 5, 6, 7, 8, 9, 11] # the other walls are put together from pieces
for i in range(0, len(PN), 2): # two houses in one picture, the first below
    q = Image.new('RGBA', (512, 512), (128, 128, 128, 255)); [q.paste(Image.open(f'{TX}/pic{n}.png'), (0, 256 - 256 * k)) for k, n in enumerate(PN[i:i + 2])]; q.save(f'{TX}/pic{i // 2}.png')
layers = ['tile', 'wall', 'parts', 'slate', 'metal', 'siding', 'parts2'] + [f'pic{i}' for i in range((len(PN) + 1) // 2)] + [f'fac{i}' for i in FC]
import flats; json.dump(layers, open(f'{TX}/layers.json', 'w')); flats.main(TX); layers += [f'flat{i}' for i in range(4)]
hd = json.dumps(dict(houses=J, layers=layers, facade=layers.index('fac0'), flat=layers.index('flat0'), table=flats.TABLE, ao='shade', corners=at), separators=(',', ':')).encode(); hd += b' ' * (-(len(hd) + 4) % 8)
open(OUT + '/kit.bin', 'wb').write(np.uint32(len(hd)).tobytes() + hd + np.concatenate(blob).astype('<i2').tobytes())
n = int(np.ceil(np.sqrt(len(names)))); A = np.ones((256 * n, 256 * n)); [A.__setitem__((slice(i // n * 256, i // n * 256 + 256), slice(i % n * 256, i % n * 256 + 256)), np.load(f'{TX}/ao{k}.npy')) for i, k in enumerate(names)]
for i in range(len(names)): A[i // n * 256 + 252:i // n * 256 + 256, i % n * 256 + 252:i % n * 256 + 256] = 1
Image.fromarray((A[::-1] * 255 + .5).astype('u1')).save(OUT + '/shade.webp', quality=88, method=6)
for k in layers: Image.open(f'{TX}/{k}.png').save(f'{OUT}/{k}.webp', quality=dict(tile=80, wall=70).get(k, 86), method=6, alpha_quality=90, exact=True)
print(at, 'corners', {f: os.path.getsize(f'{OUT}/{f}') // 1024 for f in sorted(os.listdir(OUT))})
