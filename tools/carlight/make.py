# Works out the light of one car and packs it for carlight.js.  python3 make.py tris.f32 OUTDIR RAYS   (tris.f32 + .json come from export.mjs)
import sys, json, subprocess, numpy as np, gzip, os
src, out, rays = sys.argv[1], sys.argv[2], sys.argv[3]; I = json.load(open(src + '.json')); F = 1.35; YC = F + 2.32; YR = F + 1.84; WI = I['WI']; xa, xb = I['xa'], I['xb']
wx = sorted({round(w[0], 4) for w in I['wins']}); pitch = round(wx[1] - wx[0], 4); w0 = I['wins'][0]; dx = pitch / 20
rows = I['mats'][0]; x0 = rows[2]; mid = x0 + pitch * (rows[1] // 2) - pitch / 2   # one seat pitch in the middle of the car, repeated
n_end = 38; END = (n_end - 1) * dx; vl = 12.32 - xb; n_v = 48; vdx = vl / (n_v - 1)
S = [[-12.32, vdx, n_v], [xa, dx, n_end], [mid, dx, 21], [xb - END, dx, n_end], [xb, vdx, n_v]]
G = dict(y0=F + .006, dy=(YC - .02 - F - .006) / 51, ny=52, z0=-1.55, dz=3.1 / 69, nz=70)
job = '/tmp/car.job'
with open(job, 'w') as f:
    for w in I['wins']: print('win', w[0] - w[3] / 2, w[0] + w[3] / 2, w[1] - w[4] / 2, w[1] + w[4] / 2, abs(w[2]), w[5], file=f)
    for d in I['doors']:
        for s in (-1, 1): print('win', d['x'] - d['w'] / 2 + .12, d['x'] + d['w'] / 2 - .12, F + 1.0, F + 1.7, WI + .1, s, file=f)
    for s in S: print('slab', *s, file=f)
    print('env', mid, mid + pitch, F + 1.45, 0, file=f)   # the saloon, evened out over one seat pitch; the entrance
    print('env', (xb + 12.32) / 2 - .035, (xb + 12.32) / 2 - .035, F + 1.45, 0, file=f)
    print('rack', YR + .03, WI - .05, xa, xb, file=f); print('grid', G['y0'], G['dy'], G['ny'], G['z0'], G['dz'], G['nz'], file=f)
def spots(f, j):   # the small round lamps, found among the lamp triangles
    t = np.fromfile(f, 'f4').reshape(-1, 11); t = t[t[:, 10] == 1]; e1, e2 = t[:, 3:6] - t[:, :3], t[:, 6:9] - t[:, :3]; n = np.cross(e1, e2); ar = np.linalg.norm(n, axis=1) / 2; k = (ar < 9e-4) & (ar > 1e-6) & (n[:, 1] < -1.8 * ar); c = (t[:, :3] + t[:, 3:6] + t[:, 6:9])[k] / 3; ar = ar[k]; em = np.where(t[k, 9] < .5, t[k, 9], 1); L = []
    while len(c):
        q = np.linalg.norm(c - c[0], axis=1) < .14
        if q.sum() > 8: L.append((*c[q].mean(0), float(np.sqrt(ar[q].sum() / np.pi)), float(em[q].mean())))
        c, ar, em = c[~q], ar[~q], em[~q]
    for s in L: print('spot', *s, file=j)
    print(len(L), 'round lamps', [round(float(v), 3) for v in L[0]] if L else '')
raw = os.environ.get('RAW', '/tmp/car.raw'); TRACE = os.environ.get('TRACE', '/tmp/trace')
with open(job, 'a') as f: spots(src, f)
if not os.environ.get('PACK'): subprocess.run([TRACE, src, job, raw, rays], check=True)
if not os.path.exists(raw + '.env'): subprocess.run([TRACE, src, job, raw, '0'], check=True)
ny, nz = G['ny'], G['nz']
def read(raw, nx): A = np.fromfile(raw, 'f4').reshape(nx, ny, nz, 25); return A[..., :24].reshape(nx, ny, nz, 6, 4).copy(), A[..., 24].copy()
def smooth(e, ok, per=False):
    # places inside walls and seats take the light of what is next to them, so nothing dark shines through a thin surface
    e[~ok] = 0
    for _ in range(60):
        if ok.all(): break
        W = np.zeros(ok.shape, 'f4'); Q = np.zeros_like(e)
        for ax in range(3):
            for d in (-1, 1):
                m = np.roll(ok, d, ax).copy(); q = np.roll(e, d, ax); sl = [slice(None)] * 3; sl[ax] = 0 if d == 1 else -1; m[tuple(sl)] = False; W += m; Q += q * m[..., None, None]
        n = (~ok) & (W > 0); e[n] = Q[n] / W[n][:, None, None]; ok = ok | n
    # the grain that is left is evened out between neighbours that see nearly the same (weights fall off where the light really changes: shadows keep their edges)
    tau = .28 * e.mean((0, 1, 2), keepdims=True) + 1e-9
    for it in range(4):
        p = np.pad(e, [(1, 1)] * 3 + [(0, 0)] * 2, 'edge')
        if per:
            for a, b in ((0, e[-2]), (-1, e[1])): p[a] = np.pad(b, [(1, 1)] * 2 + [(0, 0)] * 2, 'edge')
        num, den = e.copy(), np.ones_like(e)
        for q in (p[:-2, 1:-1, 1:-1], p[2:, 1:-1, 1:-1], p[1:-1, :-2, 1:-1], p[1:-1, 2:, 1:-1], p[1:-1, 1:-1, :-2], p[1:-1, 1:-1, 2:]):
            w = np.exp(-((q - e) / (tau + .24 * np.maximum(q, e))) ** 2); num += w * q; den += w
        e[:] = num / den
nx = sum(s[2] for s in S); E, bk = read(raw, nx); hi = int(round((F + 1.75 - G['y0']) / G['dy'])); hj = int(round((F + 1.9 - G['y0']) / G['dy'])); O = np.cumsum([0] + [s[2] for s in S])
for i in (1, 2, 3): q = bk[O[i]:O[i + 1], hi:]; q[:] = q.mean(0, keepdims=True)   # racks and ceiling run on unchanged along the saloon: one answer for the whole length
print('inside things: %.3f' % (bk > .22).mean())
for i in range(5): smooth(E[O[i]:O[i + 1]], bk[O[i]:O[i + 1]] <= .22, i == 2)
MEANS = E[O[2]:O[3] - 1].mean(0)
# above the racks nothing changes along the car, and the lamps shine evenly: the mean of the middle stands for all of it, fading out toward the end walls
for i in (1, 2, 3):
    x = S[i][0] + np.arange(S[i][2]) * S[i][1]; w = np.clip((np.minimum(x - xa, xb - x) - .25) / .8, 0, 1); w = (w * w * (3 - 2 * w))[:, None, None, None].astype('f4')
    for c in (0, 3): q = E[O[i]:O[i + 1], hj:, :, :, c]; q[:] = q * (1 - w) + MEANS[None, hj:, :, :, c] * w
# decks with washrooms and rooms, from other cars (DECKS="car7.f32 car11.f32"): each is one more piece of the same picture, its end toward -x
for k, f in enumerate(os.environ.get('DECKS', '').split()):
    J = json.load(open(f + '.json')); n = int(round((12.32 + J['xa']) / .074)) + 1; s = [-12.32, (12.32 + J['xa']) / (n - 1), n]; r2 = raw + '.d%d' % k
    if not os.path.exists(r2):
        t = np.fromfile(f, 'f4').reshape(-1, 11); L = t[:, 10] == 1; ar = np.linalg.norm(np.cross(t[:, 3:6] - t[:, :3], t[:, 6:9] - t[:, :3]), axis=1) / 2; t[L, 9] = np.minimum(1, .004 / np.maximum(ar[L], 1e-6)); t.tofile('/tmp/deck.f32')   # big lamps shine less per area, as they do
        with open('/tmp/deck.job', 'w') as j:
            for d in J['doors']:
                for e in (-1, 1): print('win', d['x'] - d['w'] / 2 + .12, d['x'] + d['w'] / 2 - .12, F + 1.0, F + 1.7, WI + .1, e, file=j)
            print('slab', *s, file=j); spots(f, j); print('grid', G['y0'], G['dy'], G['ny'], G['z0'], G['dz'], G['nz'], file=j)
        subprocess.run([TRACE, '/tmp/deck.f32', '/tmp/deck.job', r2, rays], check=True)
    e, b = read(r2, n); smooth(e, b <= .22); S.append([s[0] - 20 * (k + 1), s[1], n]); E = np.concatenate([E, e]); nx += n
cap = [float(np.percentile(E[..., c], 99.9)) for c in range(4)]; print('cap', cap, 'mean', E.mean((0, 1, 2, 3)))
B = np.sqrt(np.clip(E / np.array(cap, 'f4'), 0, 1)); B = np.round(B * 255).astype('u1')            # nx ny nz 6 4
T = B.transpose(3, 2, 1, 0, 4).reshape(6 * nz, ny, nx, 4)   # depth: direction, then across the car; rows: height; columns: along
T[..., 1:] = (T[..., 1:].astype('u2') * 127 + 127) // 255   # sky and rack lamps in 7 bits
d = np.diff(T.astype('i2'), axis=2, prepend=0); d = np.diff(d, axis=1, prepend=0); D = (d & 255).astype('u1').transpose(3, 0, 1, 2)   # differences along the car and from row to row, kind by kind: small numbers pack well
os.makedirs(out, exist_ok=True); gz = gzip.compress(D.tobytes(), 9, mtime=0); open(out + '/N700S.bin', 'wb').write(gz)
V = np.fromfile(raw + '.env', 'f4').reshape(-1, 4); ecap = [.12, 1, 1, float(V[:, 3].max()) + 1e-6]; V = np.round(np.sqrt(np.clip(V / np.array(ecap, 'f4'), 0, 1)) * 255).astype('u1')
open(out + '/N700S.env', 'wb').write(gzip.compress(V.tobytes(), 9, mtime=0))
json.dump(dict(ecap=ecap, slab=S, nx=nx, **G, cap=cap, pitch=pitch, mid=mid, xa=xa, xb=xb, WI=WI, yc=YC, F=F, win=[wx[0], len(wx), w0[3] / 2, w0[1], w0[4] / 2], row=[x0, rows[1]], z=[round(I['mats'][0][3], 3), round(I['mats'][0][3] + 3 * .44 + .05, 3), round(I['mats'][1][3], 3), round(I['mats'][1][3] + 2 * .44 + .05, 3)], door=[[d['x'], d['w']] for d in I['doors']]), open(out + '/N700S.json', 'w'))
print(T.shape, 'packed', len(gz))
