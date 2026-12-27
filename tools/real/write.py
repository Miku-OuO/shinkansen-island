# third part of stall.py: the files for the page (run again alone with ONLYWRITE=1 to change only this)
from PIL import Image, ImageFilter
Q = np.load(os.path.join(DIR, 'light.npz')); FLO, ENV = Q['FLO'], Q['ENV']; LI = {n: Q[n] for n in ('stall', 'near', 'bay', 'edge')}
CAP = [max(np.percentile(np.concatenate([v[:, k] for v in LI.values()]), 99.7), np.percentile(FLO[..., k], 99.9)) for k in range(3)]; print('brightest', [round(float(c), 2) for c in CAP])
enc = lambda v: np.sqrt(np.clip(v / np.array(CAP, np.float32), 0, 1))
def soft(a, r): # a little smoother, without the grain of few samples
    p = np.pad(a, ((9, 9), (9, 9), (0, 0)), 'edge'); f = np.exp(-.5 * (np.arange(-9, 10) / r) ** 2); f /= f.sum(); p = np.apply_along_axis(lambda v: np.convolve(v, f, 'same'), 0, p); return np.apply_along_axis(lambda v: np.convolve(v, f, 'same'), 1, p)[9:-9, 9:-9]
FLO = soft(FLO, 1.2); q = np.random.RandomState(8); im = lambda w, h: np.asarray(Image.fromarray((q.rand(h, w) * 255).astype('uint8')).resize((1000, 440), Image.BICUBIC), float) / 255
wear = .42 * im(26, 12) + .30 * im(70, 31) + .18 * im(210, 92) + .10 * im(700, 300); zz = np.abs(np.linspace(-HW, HW, 440))[:, None]; wear = np.clip((wear - .5) * 2.4 + .5, 0, 1) * .75 + .25 * np.exp(-((zz - 3.4) / .9) ** 2) # walked darker and duller along the way
FE = np.dstack([enc(FLO)[::-1] if 0 else enc(FLO), wear]); FE = FE[::-1]; Image.fromarray((FE * 255).round().astype('uint8'), 'RGBA').save(os.path.join(DIR, 'floorL.webp'), quality=94, method=6, alpha_quality=80)
EC = 6.; e = np.sqrt(np.clip(ENV / EC, 0, 1)); Image.fromarray((e * 255).round().astype('uint8')).save(os.path.join(DIR, 'envL.webp'), quality=94, method=6)
from mathutils.kdtree import KDTree
def nearest(P, src): t = KDTree(len(src)); [t.insert(Vector(p), i) for i, p in enumerate(AR['near']['p'])]; t.balance(); return np.array([np.mean([LI['near'][i] for _, i, _ in t.find_n(Vector(p), 14)], 0) for p in P], np.float32)
P_ = np.asarray(AR['stall']['p']); OUT = dict(stall=(abs(P_[:, 0]) > L - .01) | (P_[:, 1] > 2.3) | (P_[:, 1] < .02) | (P_[:, 2] > W - .06) | (abs(np.asarray(AR['stall']['n'])[:, 0]) > .9), bay=True, edge=True) # not the inside of the shelves, which really is dark
def unhide(n): # a point that sits inside another part got no light at all and would draw a black smear over the face it belongs to: take the light from its neighbours
    I, N, L = AR[n]['i'], np.asarray(AR[n]['n']), LI[n].copy(); E_ = np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]); E_ = np.concatenate([E_, E_[:, ::-1]]); tot = L @ np.array([1, 3.5, .4]); c = 0
    for _ in range(4):
        w = tot[E_[:, 1]]; mx = np.zeros(len(L)); np.maximum.at(mx, E_[:, 0], w); bad = (tot < .16 * mx) & OUT[n]; ok = ~bad[E_[:, 1]] & bad[E_[:, 0]] & (w > .5 * mx[E_[:, 0]]); s_ = np.zeros_like(L); k_ = np.zeros(len(L)); np.add.at(s_, E_[ok, 0], L[E_[ok, 1]]); np.add.at(k_, E_[ok, 0], 1); d = k_ > 0; L[d] = s_[d] / k_[d][:, None] * .62; tot = L @ np.array([1, 3.5, .4]); c += int(d.sum())
    print(n, 'hidden points', c); LI[n] = L
[unhide(n) for n in ('stall', 'bay', 'edge')]
P_, N_ = np.asarray(AR['stall']['p']), np.asarray(AR['stall']['n']); to = np.where((abs(P_[:, 0] - T1) < .002) & (N_[:, 0] < -.9) & (P_[:, 2] < .57))[0]; fr = np.where((abs(P_[:, 0] - T0 + .004) < .003) & (N_[:, 0] > .9) & (P_[:, 2] < .57))[0]; print('side wall behind the counter', len(to), len(fr)) # it was turned the wrong way when the light was worked out: it takes that of the wall opposite
for i in to: LI['stall'][i] = LI['stall'][fr[((P_[fr, 1:] - P_[i, 1:]) ** 2).sum(1).argmin()]]
P_ = np.asarray(AR['bay']['p']); near_ = abs(abs(P_[:, 2]) - CZ) < .12; arm = near_ & (abs(P_[:, 0]) > .15) & (abs(P_[:, 0]) < 1.05) & (P_[:, 1] > 3.3) & (P_[:, 1] < roof(CZ) - .30); top_ = near_ & (abs(P_[:, 0]) < .17) & (P_[:, 1] > 3.) & (P_[:, 1] < 4.); m_ = LI['bay'][top_ | arm].max(0) * .55; LI['bay'][arm] = np.maximum(LI['bay'][arm], m_) # the slanting arms: one side was worked out from within
LI['far'] = nearest(AR['far']['p'], AR['near']['p']); LI['glass'] = np.zeros((len(AR['glass']['p']), 3), np.float32); blob = bytearray(); META = dict(cap=[float(c) for c in CAP], envcap=EC, zone=[ZX, HW], env=[0, 1.6, 3.35], steel=K.trim['steel'][:2], mesh={})
for n in ('stall', 'near', 'far', 'glass', 'bay', 'edge'):
    A = AR[n]; sc = 8. if n == 'bay' else 16. if n == 'edge' else 4.; o = np.argsort(A['s'][A['i'][:, 0]], kind='stable'); I = A['i'][o]; n0 = int((A['s'][I[:, 0]] == 0).sum()); N = A['n'] / np.linalg.norm(A['n'], axis=1, keepdims=True); M = dict(scale=sc, count=len(A['p']), split=n0 * 3, index=len(I) * 3)
    def put(k, a):
        while len(blob) % 4: blob.append(0)
        M[k] = len(blob); blob.extend(a.tobytes())
    P = np.zeros((len(A['p']), 4), np.int16); P[:, :3] = np.clip(np.round(A['p'] / sc * 32767), -32767, 32767); put('pos', P); q8 = np.zeros((len(N), 4), np.int8); q8[:, :3] = np.round(N * 127); put('nor', q8); put('uv', A['u'].astype(np.float32)); L8 = np.zeros((len(N), 4), np.uint8); L8[:, :3] = np.round(enc(LI[n]) * 255); L8[:, 3] = np.round(np.clip(A['e'], 0, 1) * 255); put('lit', L8); put('idx', I.astype(np.uint16 if len(N) < 65536 else np.uint32)); M['wide'] = len(N) >= 65536; META['mesh'][n] = M
open(os.path.join(DIR, 'real.bin'), 'wb').write(blob); json.dump(META, open(os.path.join(DIR, 'real.json'), 'w')); print({f: os.path.getsize(os.path.join(DIR, f)) // 1024 for f in ('real.bin', 'floorL.webp', 'envL.webp')}, 'kB')
