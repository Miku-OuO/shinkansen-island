# Works out the light of every car of one kind of train and packs it for carlight.js.  TRACE=/tmp/trace python3 bake.py DIR SET CACHE REPO/carlight [RAYS]
# DIR: what export.mjs wrote; SET: a name for the train, such as N700S16; CACHE: a folder that keeps the finished light between runs (delete what should be done anew)
# A car is five pieces along its length: deck, end of the saloon, one seat pitch, other end, deck. Decks are all turned so that the end of the car is at -x.
# Pieces that look alike (same surfaces in the same places, within a few percent) are worked out once and shared.
import sys, json, subprocess, os, glob, hashlib, gzip, time, numpy as np
# python3 bake.py - - CACHE REPO/carlight packs all finished light again, after a change of how it is stored
D, SET, CA, OUT = sys.argv[1:5]; RAYS = sys.argv[5] if len(sys.argv) > 5 else '1024'; TRACE = os.environ.get('TRACE', '/tmp/trace'); os.makedirs(CA, exist_ok=True); os.makedirs(OUT + '/p', exist_ok=True)
F = 1.35; YC = F + 2.32; YR = F + 1.84; NY, NZ = 48, 64; G = dict(y0=F + .006, dy=(YC - .02 - F - .006) / (NY - 1), ny=NY, z0=-1.55, dz=3.1 / (NZ - 1), nz=NZ); XE = 12.32; NE, NM = 40, 24; Q, QS = 4, .2   # how finely the light is stored: written as its cube root, so that dark places keep smooth steps too
CAP = [.135, .33, .33, .03]; ECAP = [.12, 1, 1, .014]
REG = CA + '/reg.json'; reg = json.load(open(REG)) if os.path.exists(REG) else {'p': {}, 'ref': {}}
IXF = OUT + '/index.json'; ix = json.load(open(IXF)) if os.path.exists(IXF) else None
old = ix and (ix.get('q'), ix.get('qs')) != (Q, QS)   # stored in another way: packed again below
if old: ix.update(q=Q, qs=QS)
if not ix or ix['G'] != G: ix = dict(q=Q, qs=QS, G=G, cap=CAP, ecap=ECAP, parts={}, cars={})
save = lambda: (json.dump(reg, open(REG, 'w')), json.dump(ix, open(IXF, 'w'), separators=(',', ':')))
def feat(t, x0, x1):   # what stands where between x0 and x1: surface and light surface in cells of 20 cm, spread over the neighbouring cells
    m = np.minimum(np.minimum(t[:, 0], t[:, 3]), t[:, 6]); M = np.maximum(np.maximum(t[:, 0], t[:, 3]), t[:, 6]); t = t[(M > x0) & (m < x1)]; R = []
    while len(t):   # big triangles in small bits, or it would matter which way a wall is cut in two
        A, B, C = t[:, :3], t[:, 3:6], t[:, 6:9]; e = np.stack([((B - A) ** 2).sum(1), ((C - B) ** 2).sum(1), ((A - C) ** 2).sum(1)], 1); big = e.max(1) > .04; R.append(t[~big]); t = t[big]; e = e[big].argmax(1)
        if len(t): P3 = t[:, :9].reshape(-1, 3, 3); i = np.arange(len(t)); a, b, c = P3[i, e], P3[i, (e + 1) % 3], P3[i, (e + 2) % 3]; h = (a + b) / 2; t = np.concatenate([np.concatenate([a, h, c, t[:, 9:]], 1), np.concatenate([h, b, c, t[:, 9:]], 1)]); q = t[:, [0, 3, 6]]; t = t[(q.max(1) > x0) & (q.min(1) < x1)]
    t = np.concatenate(R); c = (t[:, :3] + t[:, 3:6] + t[:, 6:9]) / 3; k = (c[:, 0] > x0) & (c[:, 0] < x1) & (np.abs(c[:, 2]) < 1.75); c = c[k]; q = t[k]; a = np.linalg.norm(np.cross(q[:, 3:6] - q[:, :3], q[:, 6:9] - q[:, :3]), axis=1) / 2
    n = (int((x1 - x0) / .2) + 3, 14, 20); H = np.zeros((3,) + n, 'f4'); p = np.stack([(c[:, 0] - x0) / .2, (c[:, 1] - 1.2) / .2, (c[:, 2] + 1.8) / .2], 1); i = np.floor(p).astype(int); f = p - i; ok = ((i >= 0) & (i < np.array(n) - 1)).all(1); i, f, a, q = i[ok], f[ok], a[ok], q[ok]; lamp = q[:, 10] == 1
    for d in range(8): o = np.array([d & 1, d >> 1 & 1, d >> 2]); w = np.prod(np.where(o, f, 1 - f), 1) * a; j = i + o; [np.add.at(H[m], (j[:, 0], j[:, 1], j[:, 2]), v) for m, v in ((0, w * (1 - lamp)), (1, w * q[:, 9] * 2 * (1 - lamp)), (2, w * lamp * 4))]
    return H
def alike(h, kind):
    best = []
    for k, r in reg['p'].items():
        if r['kind'] != kind or r['n'] != KN.get(kind, r['n']): continue
        g = np.load(f'{CA}/{k}.feat.npy')
        if g.shape == h.shape:
            e = np.abs(g - h).sum() / (g + h).sum()
            best.append((e, k))
            if e < {'deck': .036, 'mid': .03}.get(kind, .07): return k, e   # (at .05 the light of an end differs by 1 to 2 percent)
    if best: print('   nearest %s %.3f' % (kind, min(best)[0]))
    return None, 1
KN = {}
def turned(t, I):   # the same car seen from the other end
    q = t.copy(); q[:, [0, 3, 6]] *= -1; q[:, 3:9] = q[:, [6, 7, 8, 3, 4, 5]]; J = dict(I); J['xa'], J['xb'] = -I['xb'], -I['xa']; J['doors'] = [dict(d, x=-d['x']) for d in I['doors']]; return q, J
def spots(t, j):   # the small round lamps, found among the lamp triangles
    t = t[t[:, 10] == 1]; e1, e2 = t[:, 3:6] - t[:, :3], t[:, 6:9] - t[:, :3]; n = np.cross(e1, e2); ar = np.linalg.norm(n, axis=1) / 2; k = (ar < 9e-4) & (ar > 1e-6) & (n[:, 1] < -1.8 * ar); c = (t[:, :3] + t[:, 3:6] + t[:, 6:9])[k] / 3; ar = ar[k]; em = np.where(t[k, 9] < .5, t[k, 9], 1); L = []
    while len(c):
        q = np.linalg.norm(c - c[0], axis=1) < .14
        if q.sum() > 8: L.append((*c[q].mean(0), float(np.sqrt(ar[q].sum() / np.pi)), float(em[q].mean())))
        c, ar, em = c[~q], ar[~q], em[~q]
    for s in L: print('spot', *s, file=j)
    return len(L)
def smooth(e, ok, per=False):
    # places inside walls and seats take the light of what is next to them, so nothing dark shines through a thin surface
    e[~ok] = 0
    for _ in range(60):
        if ok.all(): break
        W = np.zeros(ok.shape, 'f4'); S = np.zeros_like(e)
        for ax in range(3):
            for d in (-1, 1):
                m = np.roll(ok, d, ax).copy(); q = np.roll(e, d, ax); sl = [slice(None)] * 3; sl[ax] = 0 if d == 1 else -1; m[tuple(sl)] = False; W += m; S += q * m[..., None, None]
        n = (~ok) & (W > 0); e[n] = S[n] / W[n][:, None, None]; ok = ok | n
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
C8 = np.array([[np.sqrt((2 if k else 1) / 8) * np.cos((2 * i + 1) * k * np.pi / 16) for i in range(8)] for k in range(8)], 'f4'); FQ = np.add.outer(np.add.outer(np.arange(8), np.arange(8)), np.arange(8)); OD = np.argsort(FQ.ravel(), kind='stable')
def glow(e, kind):   # lamps whose cover lies flush in the ceiling: the real covers bulge a little and light the ceiling beside them. Brings the ceiling to .4 of the light at the seats, most beside the lamps, and the whole saloon up by a fifth: with a dark ceiling the eye takes it as darker than the N700S
    if kind == 'deck':   # a deck is shared by both ends of a car and the grab rail stands on the other side of the door there: its shadow on the side walls is taken out
        e = e.copy()
        for i in (0, 1, 2): e[:, 6:34, i] = np.maximum(e[:, 6:34, i], .9 * e[:, 6:34, 4]); e[:, 6:34, -1 - i] = np.maximum(e[:, 6:34, -1 - i], .9 * e[:, 6:34, -5])
    if kind == 'deck' and len(e) == 48:   # points at the saloon's wall that got the saloon's light through the cove above it: dirty spots in the corner of the ceiling
        R = m = e[-5].mean(2)
        for a in (0, 1):
            for s in (1, -1, 2, -2): R = np.maximum(R, np.roll(m, s, a))
        for x in (-3, -2, -1): e[x] *= np.minimum(1, (1.5 * R + 2e-4) / np.maximum(e[x].mean(2), 1e-9))[:, :, None, :]
    if kind not in ('mid', 'end0', 'end1'): return e
    q = {'mid': e[:-1], 'end0': e[-20:], 'end1': e[:20]}[kind][..., 0].mean(0); head = q[20:29, 14:-14, 2].mean(); have = np.median(q[43:46, 14:-14, 3]); add = .40 * head - have
    if have > .2 * head: return e
    W = np.convolve(np.pad(q[42:45, :, 2].mean(0), 12, 'edge'), np.exp(-(np.arange(-12, 13) / 6.) ** 2), 'valid'); W = .5 + W / W[12:-12].max(); y = G['y0'] + np.arange(NY) * G['dy']; h = np.clip((y - F - 1.86) / .22, 0, 1); h = h * h * (3 - 2 * h); e = e.copy(); e[..., 0] *= 1.2
    for d, k in ((3, 1), (4, .6), (5, .6), (0, .6), (1, .6)): e[..., d, 0] += (add * k * h[:, None] * W[None])[None]
    return e
def pack(E, f):   # E: x y z direction kind; blocks of 8 x 8 x 8 written as waves, rounded more coarsely the shorter the wave
    B = np.cbrt(np.clip(E / np.array(CAP, 'f4'), 0, 1)) * 255; o = []
    for c in range(4):
        for d in range(6): v = B[..., d, c].transpose(2, 1, 0); s = v.shape; w = np.einsum('ai,bj,ck,xiyjzk->xyzabc', C8, C8, C8, v.reshape(s[0] // 8, 8, s[1] // 8, 8, s[2] // 8, 8), optimize=True); o.append(np.round(w / (Q * (1 + QS * FQ))).reshape(-1, 512)[:, OD].T.ravel())
    z = np.concatenate(o).astype('i4'); z = np.where(z >= 0, 2 * z, -2 * z - 1); g = gzip.compress(np.concatenate([(z & 255).astype('u1'), (z >> 8).astype('u1')]).tobytes(), 9, mtime=0); open(f, 'wb').write(g); return len(g)
def envs(name, a, b): V = np.concatenate([a, b]); V = np.round(np.sqrt(np.clip(V / np.array(ECAP, 'f4'), 0, 1)) * 255).astype('u1'); open(f'{OUT}/p/{name}.env', 'wb').write(gzip.compress(V.tobytes(), 9, mtime=0))
deck48 = lambda s, d: d if d and ix['parts'].get(d) == 48 else next((k for k, v in reg['p'].items() if v['set'] == s and v['kind'] == 'deck' and v['n'] == 48), None)   # the short deck whose picture stands for the ends of the set
if old or D == '-': [print(k, pack(glow(np.load(f'{CA}/{k}.npy').astype('f4'), reg['p'][k]['kind']), f'{OUT}/p/{k}.bin') // 1024, 'KB') for k in ix['parts']]; save()
if D == '-':
    for c in ix['cars'].values():
        if not os.path.exists(f'{OUT}/p/{c["env"]}.env'): envs(c['env'], np.load(f'{CA}/{c["p"][2]}.env.npy'), np.load(f'{CA}/{deck48(c["set"], None)}.env.npy'))
    sys.exit()
def trace(t, lines, name, n, rays=RAYS):
    t.astype('f4').tofile('/tmp/bk/x.f32'); open('/tmp/bk/x.job', 'w').write('\n'.join(lines) + '\n'); t0 = time.time()
    with open('/tmp/bk/x.job', 'a') as j: k = spots(t, j)
    subprocess.run([TRACE, '/tmp/bk/x.f32', '/tmp/bk/x.job', '/tmp/bk/x.raw', rays], check=True, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL); print('  traced', name, n, 'columns', k, 'round lamps', '%.0f s' % (time.time() - t0), flush=True)
    A = np.fromfile('/tmp/bk/x.raw', 'f4').reshape(n, NY, NZ, 25); V = np.fromfile('/tmp/bk/x.raw.env', 'f4').reshape(-1, 6 * 64 * 64, 4); return A[..., :24].reshape(n, NY, NZ, 6, 4).copy(), A[..., 24].copy(), V
wins = lambda I: ['win %f %f %f %f %f %d' % (w[0] - w[3] / 2, w[0] + w[3] / 2, w[1] - w[4] / 2, w[1] + w[4] / 2, abs(w[2]), w[5]) for w in I['wins']] + ['win %f %f %f %f %f %d' % (d['x'] - d['w'] / 2 + .12, d['x'] + d['w'] / 2 - .12, F + 1.0, F + 1.7, I['WI'] + .1, s) for d in I['doors'] for s in (-1, 1)]
grid = 'grid %f %f %d %f %f %d' % (G['y0'], G['dy'], NY, G['z0'], G['dz'], NZ); hi = int(round((F + 1.75 - G['y0']) / G['dy'])); hj = int(round((F + 1.9 - G['y0']) / G['dy'])); eye = slice(int(1.0 / G['dy']), int(1.4 / G['dy']))
def level(kind, e):   # every train as bright at the height of a seated head as the first one (N700S), whatever its lamps look like here
    m = float(e[:, eye, 14:-14, 2, 0].mean()); k = SET + kind; r = reg['ref']
    if k not in r: r[k] = (r['midg'] * 1.1 if kind == 'midgran' else r.setdefault(kind, m)) / m; print('  level', k, '%.3f' % r[k], flush=True)
    return r[k]
def store(kind, h, e, n, **x): k = SET + '-' + hashlib.md5(h.tobytes()).hexdigest()[:6]; np.save(f'{CA}/{k}.feat.npy', h); np.save(f'{CA}/{k}.npy', e.astype('f2')); b = pack(glow(e, kind), f'{OUT}/p/{k}.bin'); reg['p'][k] = dict(kind=kind, n=n, set=SET, **x); ix['parts'][k] = n; print('  ->', k, kind, n, b // 1024, 'KB', flush=True); return k
def deck(t, I):   # the end of the car at -x
    xa = I['xa']; L = XE + xa; n = 48 if L < 3.4 else 80; dx = L / (n - 1); h = feat(t, -12.45, xa + .12); KN['deck'] = n; k, e = alike(h, 'deck')
    if k: return k, dx, n
    q = t[(np.minimum(np.minimum(t[:, 0], t[:, 3]), t[:, 6]) < xa + 3)].copy(); m = q[:, 10] == 1; ar = np.linalg.norm(np.cross(q[:, 3:6] - q[:, :3], q[:, 6:9] - q[:, :3]), axis=1) / 2; q[m, 9] = np.minimum(1, .004 / np.maximum(ar[m], 1e-6))   # big lamps shine less per area, as they do
    E, b, V = trace(q, [w for w in wins(I) if float(w.split()[1]) < xa + 3] + ['slab %f %f %d 0' % (-XE, dx, n), 'env -10.925 -10.925 %f 0' % (F + 1.45), grid], 'deck', n); smooth(E, b <= .22); s = level('deck', E) if n == 48 else reg['ref'].get(SET + 'deck', 1); E[..., 0] *= s; V[..., 0] *= s; k = store('deck', h, E, n); np.save(f'{CA}/{k}.env.npy', V); return k, dx, n
def car(f):
    I = json.load(open(f)); t = np.fromfile(f[:-5] + '.f32', 'f4').reshape(-1, 11); xa, xb, WI = I['xa'], I['xb'], I['WI']; wx = sorted({round(w[0], 4) for w in I['wins']}); pitch = round(wx[1] - wx[0], 4); w0 = I['wins'][0]; rows = max((m for m in I['mats'] if m[3] < 0), key=lambda m: m[1]); x0 = rows[2]; mid = x0 + pitch * (len(wx) // 2) - pitch / 2; dx = pitch / 20; END = (NE - 1) * dx; print(os.path.basename(f), I['ck'], flush=True)
    P, S = [None] * 5, [None] * 5
    if I['nose'] != -1: k, d, n = deck(t, I); P[0] = k; S[0] = [-XE, n - 1, 1 / d]
    if I['nose'] != 1: q, J = turned(t, I); k, d, n = deck(q, J); P[4] = k; S[4] = [XE, n - 1, -1 / d]
    A = [[xa, dx, NE], [mid, pitch / (NM - 1), NM], [xb - END, dx, NE]]; T = [t.copy() for _ in range(3)]; H = []
    for i, (o, a, b) in enumerate(((xa, -.35, END + .4), (mid, -.5, pitch + .5), (xb, -END - .4, .35))): T[i][:, [0, 3, 6]] -= o; H.append(feat(T[i], a, b)); KN.update(end0=NE, mid=NM, end1=NE); P[i + 1] = alike(H[i], ('end0', 'mid', 'end1')[i])[0]
    need = [i for i in range(3) if not P[i + 1]]
    if need:
        L = wins(I) + ['sal %f %f' % (xa, xb), 'rack %f %f %f %f' % (YR + .03, WI - .05, xa, xb), 'env %f %f %f 0' % (mid, mid + pitch, F + 1.45), grid] + ['slab %f %f %d %d' % (*A[i], i == 1) for i in need]; E, b, V = trace(t, L, 'saloon %s' % need, sum(A[i][2] for i in need)); o = 0; R = {}
        for i in need: R[i] = (E[o:o + A[i][2]], b[o:o + A[i][2]]); o += A[i][2]
        for i in sorted(need, key=lambda i: i != 1):
            e, b = R[i]; q = b[:, hi:]; q[:] = q.mean(0, keepdims=True); smooth(e, b <= .22, i == 1); s = level('mid' + I['cls'], e) if i == 1 else reg['ref'].get(SET + 'mid' + I['cls'], 1); e[..., 0] *= s   # racks and ceiling run on unchanged along the saloon: one answer for the whole length
            M = np.load(f'{CA}/{P[2]}.npy').astype('f4')[:-1].mean(0) if i != 1 else e[:-1].mean(0); x = A[i][0] + np.arange(A[i][2]) * A[i][1]; w = np.clip((np.minimum(x - xa, xb - x) - .25) / .8, 0, 1); w = (w * w * (3 - 2 * w))[:, None, None, None].astype('f4')   # above the racks nothing changes along the car: the mean of the middle stands for all of it, fading out toward the end walls
            for c in (0, 3): q = e[:, hj:, :, :, c]; q[:] = q * (1 - w) + M[None, hj:, :, :, c] * w
            P[i + 1] = store(('end0', 'mid', 'end1')[i], H[i], e, A[i][2])
            if i == 1: V[..., 0] *= s; np.save(f'{CA}/{P[2]}.env.npy', V)
    for i in range(3): S[i + 1] = [A[i][0], A[i][2] - 1, 1 / A[i][1]]
    en = SET + '-' + I['cls']; d = deck48(SET, P[0] or P[4])
    if d and not os.path.exists(f'{OUT}/p/{en}.env'): envs(en, np.load(f'{CA}/{P[2]}.env.npy'), np.load(f'{CA}/{d}.env.npy'))
    r = lambda v: round(float(v), 5); z = sorted({(m[3], m[3] + m[4] * m[5] + .05) for m in I['mats']}); W = [r(wx[0]), len(wx), r(w0[3] / 2), r(w0[1]), r(w0[4] / 2)]; sig = hashlib.md5(json.dumps([W, z, r(x0 - wx[0]), WI, pitch]).encode()).hexdigest()[:6]
    ix['cars'][I['ck']] = dict(set=SET, p=P, s=[s and [r(v) for v in s] for s in S], env=en, sig=sig, pitch=pitch, mid=r(mid), xa=r(xa), xb=r(xb), WI=r(WI), win=W, row=[r(x0)], z=[r(z[0][0]), r(z[0][1]), r(z[-1][0]), r(z[-1][1])]); save()
L = sorted(glob.glob(D + '/*.json'), key=lambda f: (json.load(open(f))['nose'] != 0, json.load(open(f))['xb'] - json.load(open(f))['xa'] < 19, f))
for f in L: car(f)
used = {k for c in ix['cars'].values() for k in c['p'] if k}
for k in [k for k in ix['parts'] if k not in used]: del ix['parts'][k]; reg['p'].pop(k, None); os.remove(f'{OUT}/p/{k}.bin')
save(); print('pieces', len(used), 'bytes', sum(os.path.getsize(p) for p in glob.glob(OUT + '/p/*')), 'cars', len(ix['cars']))
