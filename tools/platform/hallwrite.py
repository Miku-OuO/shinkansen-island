# light.npz (hallbake.py) to the page's files:  python hallwrite.py DIR NAME   -> platform/NAME.bin, NAMEF.webp (floor), NAMEC.webp (ceiling)
import sys, os, json, numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter as G
D, NAME = sys.argv[1:3]; Q = np.load(os.path.join(D, 'light.npz')); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'platform'); CH = (0, 1, 2); cnt = json.loads(str(Q['cnt']))
P = np.stack([Q['pts%d' % k] for k in CH], 1); IM = {}
for n, s in (('fl', .8), ('ce', 1.0)):
    a = Q[n + 'a'] > .5; I = []
    for k in CH: v = np.where(a, Q[n + str(k)], 0); w = G(a.astype(float), s) + 1e-9; v = G(v, s) / w; I.append(np.where(a, v, 0))
    far = np.stack(I, -1); f = far.copy(); w = a.astype(float) # beyond the rim the nearest light goes on, so nothing dark creeps in
    for _ in range(3): b = G(w, 2.); g = np.stack([G(f[..., c] * w, 2.) / (b + 1e-6) for c in range(3)], -1); f = np.where((w > .5)[..., None], f, np.where((b > .01)[..., None], g, 0)); w = np.maximum(w, (b > .01))
    IM[n] = f; print(n, f.shape, 'mean', far[a].mean(0).round(3), 'top', np.percentile(far[a], 99.8, 0).round(3))
print('points mean', P.mean(0).round(3), 'top', np.percentile(P, 99.8, 0).round(3)); cap = np.percentile(P, 99.6, 0); CI = {n: np.percentile(IM[n].reshape(-1, 3), 99.6, 0) for n in IM} # the lamps' own spots on the ceiling may run over
sc = float(os.environ.get('SCALE', 1)); enc = lambda v, cap=cap: np.round(255 * np.sqrt(np.clip(v / cap, 0, 1))).astype(np.uint8)
at, o, B = {}, 0, b''
for k, n in cnt.items(): at[k] = [len(B), n]; B += enc(P[o:o + n]).tobytes(); o += n
J = json.dumps(dict(at=at, cap=[float(c) * sc for c in cap], capF=[float(c) * sc for c in CI['fl']], capC=[float(c) * sc for c in CI['ce']], box=[float(v) for v in Q['box'][[0, 1, 2, 3]]])).encode(); J += b' ' * (-len(J) % 4); open(os.path.join(OUT, NAME + '.bin'), 'wb').write(np.uint32(len(J)).tobytes() + J + B)
for n, c, q in (('fl', 'F', 88), ('ce', 'C', 88)): Image.fromarray(enc(IM[n], CI[n])).save(os.path.join(OUT, NAME + c + '.webp'), quality=q, method=6) # row 0 = the lowest w
print({f: os.path.getsize(os.path.join(OUT, NAME + f)) for f in ('.bin', 'F.webp', 'C.webp')}, 'caps', cap, CI)
