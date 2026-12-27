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
raw = os.environ.get('RAW', '/tmp/car.raw')
subprocess.run(['/tmp/trace', src, job, raw, '0' if os.environ.get('PACK') else rays], check=True)
nx = sum(s[2] for s in S); ny, nz = G['ny'], G['nz']; A = np.fromfile(raw, 'f4').reshape(nx, ny, nz, 25); E = A[..., :24].reshape(nx, ny, nz, 6, 4).copy(); bk = A[..., 24].copy(); hi = int(round((F + 1.75 - G['y0']) / G['dy'])); o = 0
for s in S: q = bk[o:o + s[2], hi:]; q[:] = q.mean(0, keepdims=True) if s[2] < 48 else q; o += s[2]   # racks and ceiling run on unchanged along the saloon: one answer for the whole length
bad = bk > .22
print('inside things: %.3f' % bad.mean())
# places inside walls and seats take the light of what is next to them, so nothing dark shines through a thin surface
k0 = 0
for s in S:
    e = E[k0:k0 + s[2]]; ok = ~bad[k0:k0 + s[2]]; e[~ok] = 0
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
        if s[2] == 21:
            for a, b in ((0, e[-2]), (-1, e[1])): p[a] = np.pad(b, [(1, 1)] * 2 + [(0, 0)] * 2, 'edge')
        num, den = e.copy(), np.ones_like(e)
        for q in (p[:-2, 1:-1, 1:-1], p[2:, 1:-1, 1:-1], p[1:-1, :-2, 1:-1], p[1:-1, 2:, 1:-1], p[1:-1, 1:-1, :-2], p[1:-1, 1:-1, 2:]):
            w = np.exp(-((q - e) / (tau + .24 * np.maximum(q, e))) ** 2); num += w * q; den += w
        e[:] = num / den
    if s[2] == 21: MEANS = e[:-1].mean(0)
    k0 += s[2]
# above the racks nothing changes along the car, and the lamps shine evenly: the mean of the middle stands for all of it, fading out toward the end walls
o = 0; hi = int(round((F + 1.9 - G['y0']) / G['dy']))
for i, s in enumerate(S):
    if s[2] < 48:
        x = s[0] + np.arange(s[2]) * s[1]; w = np.clip((np.minimum(x - xa, xb - x) - .25) / .8, 0, 1); w = (w * w * (3 - 2 * w))[:, None, None, None].astype('f4')
        for c in (0, 3): q = E[o:o + s[2], hi:, :, :, c]; q[:] = q * (1 - w) + MEANS[None, hi:, :, :, c] * w
    o += s[2]
cap = [float(np.percentile(E[..., c], 99.9)) for c in range(4)]; print('cap', cap, 'mean', E.mean((0, 1, 2, 3)))
B = np.sqrt(np.clip(E / np.array(cap, 'f4'), 0, 1)); B = np.round(B * 255).astype('u1')            # nx ny nz 6 4
T = B.transpose(3, 2, 1, 0, 4).reshape(6 * nz, ny, nx, 4)   # depth: direction, then across the car; rows: height; columns: along
d = T.astype('i2'); d[:, :, 1:] -= T[:, :, :-1].astype('i2'); D = (d & 255).astype('u1'); D = D.transpose(3, 0, 1, 2)   # differences along the car, kind by kind: small numbers pack well
os.makedirs(out, exist_ok=True); gz = gzip.compress(D.tobytes(), 9, mtime=0); open(out + '/N700S.bin', 'wb').write(gz)
V = np.fromfile(raw + '.env', 'f4').reshape(-1, 4); ecap = [.12, 1, 1, float(V[:, 3].max()) + 1e-6]; V = np.round(np.sqrt(np.clip(V / np.array(ecap, 'f4'), 0, 1)) * 255).astype('u1')
open(out + '/N700S.env', 'wb').write(gzip.compress(V.tobytes(), 9, mtime=0))
json.dump(dict(ecap=ecap, slab=S, nx=nx, **G, cap=cap, pitch=pitch, mid=mid, xa=xa, xb=xb, WI=WI, yc=YC, F=F, win=[wx[0], len(wx), w0[3] / 2, w0[1], w0[4] / 2], row=[x0, rows[1]], z=[round(I['mats'][0][3], 3), round(I['mats'][0][3] + 3 * .44 + .05, 3), round(I['mats'][1][3], 3), round(I['mats'][1][3] + 2 * .44 + .05, 3)], door=[[d['x'], d['w']] for d in I['doors']]), open(out + '/N700S.json', 'w'))
print(T.shape, 'packed', len(gz))
