# The balconies and corridors of flats as seen from far away: the pieces x1 x2 w1 w2 y1 themselves (version 1), taken from straight ahead, four by four, so that a
# block of flats looks the same before and after its real balconies are put in: python flats.py TMPDIR (after build.py has made the pieces) -> flat0..3.png
import sys, json, numpy as np
from PIL import Image
SIZE = dict(x1=(3.3, 3), x2=(3.3, 3), w1=(3.4, 2.85), w2=(3.4, 2.85), y1=(3.4, 2.9))
def tab(a, b, odd): return [b if i in odd else a for i in range(16)] # which piece stands at column i % 4 of floor i // 4; odd columns are mirrored (not on the corridor side)
TABLE = [tab('x1', 'x2', (5, 11, 14)), tab('x2', 'x1', (2, 9, 15)), tab('w1', 'w2', (2, 7, 8, 13, 15)), ['y1'] * 16]
lin = lambda v: np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4); enc = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 1e-9) ** (1 / 2.4) - .055)
def take(tx, n, layers, S=512):
    A = np.load(f'{tx}/h{n}.npz')['b'].reshape(-1, 4, 8).astype(int); ao = np.load(f'{tx}/ao{n}.npy'); w, h = SIZE[n]; Z = np.full((S, S), -9.); C = np.zeros((S, S, 3)); L = np.full((S, S), 255.); I = {}
    X = ((np.arange(S) + .5) / S - .5) * w; Y = (np.arange(S) + .5) / S * h
    for f in sorted(A, key=lambda f: f[0, 7] >> 6 == 63): # railings last: what is behind them shines through
        P = f[:, :3] / 200; uv = f[:, 4:6] / 4000; d = f[:, 6] + 32768; i = f[0, 7]; ly = layers[i & 31]
        if ly not in I: I[ly] = np.asarray(Image.open(f'{tx}/{ly}.png').convert('RGBA')).astype(float)[::-1] / 255 # v upwards
        T = I[ly]; H = T.shape[0]
        for t in ((0, 1, 2), (0, 2, 3)):
            a, b, c = P[list(t)]; D = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if D < 1e-5: continue # seen from the side or from behind
            x0, x1 = np.searchsorted(X, [min(a[0], b[0], c[0]), max(a[0], b[0], c[0])]); y0, y1 = np.searchsorted(Y, [min(a[1], b[1], c[1]), max(a[1], b[1], c[1])])
            if x1 <= x0 or y1 <= y0: continue
            gx, gy = np.meshgrid(X[x0:x1], Y[y0:y1]); q = ((gx - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (gy - a[1])) / D; r = ((b[0] - a[0]) * (gy - a[1]) - (gx - a[0]) * (b[1] - a[1])) / D; p = 1 - q - r
            ok = (p >= -1e-6) & (q >= -1e-6) & (r >= -1e-6); z = p * a[2] + q * b[2] + r * c[2]; sl = (slice(y0, y1), slice(x0, x1)); ok &= z > Z[sl]
            if not ok.any(): continue
            mixv = lambda v: p * v[t[0]] + q * v[t[1]] + r * v[t[2]]; U, V = mixv(uv[:, 0]), mixv(uv[:, 1]); px = T[np.floor(V * H).astype(int) % H, np.floor(U * H).astype(int) % H]; rgb = lin(px[..., :3]); al = px[..., 3] * 255
            if i >> 6 == 63: solid = ok & (px[..., 3] > .3); cv = float(solid.sum() / ok.sum()); C[sl][ok] = C[sl][ok] * (1 - cv) + (rgb[solid].mean(0) if solid.any() else rgb[ok].mean(0)) * cv; print(n, 'railing', round(cv, 2), rgb[solid].mean(0).round(3), 'behind it', C[sl][ok].mean(0).round(3)); continue
            if (d == 65535).all(): s = 1.
            else: s = ao[np.clip(np.round(mixv(d >> 8)).astype(int), 0, 255), np.clip(np.round(mixv(d & 255)).astype(int), 0, 255)]
            s = np.broadcast_to(np.asarray(s, float), z.shape); C[sl][ok] = (rgb * s[..., None])[ok]; L[sl][ok] = al[ok]; Z[sl][ok] = z[ok]
    k = S // 128; C = C.reshape(128, k, 128, k, 3).mean((1, 3)); L = np.median(L.reshape(128, k, 128, k).transpose(0, 2, 1, 3).reshape(128, 128, -1), -1); print(n, 'empty', round(float((Z < -8).mean()), 4)); return np.dstack([enc(C) * 255, L])
def main(tx):
    layers = json.load(open(f'{tx}/layers.json')); T = {n: take(tx, n, layers) for n in SIZE}
    for t, R in enumerate(TABLE):
        O = np.zeros((512, 512, 4))
        for i, n in enumerate(R): O[i // 4 * 128:i // 4 * 128 + 128, i % 4 * 128:i % 4 * 128 + 128] = T[n][:, ::-1] if i % 2 and n != 'y1' else T[n]
        Image.fromarray(np.clip(O[::-1] + .5, 0, 255).astype('u1'), 'RGBA').save(f'{tx}/flat{t}.png')
if __name__ == '__main__': main(sys.argv[1])
