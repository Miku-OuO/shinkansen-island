# third part of stall.py: the files for the page (run again alone with ONLYWRITE=1 to change only this)
from PIL import Image, ImageFilter
Q = np.load(os.path.join(DIR, 'light_%s.npz' % NAME)); FLO, ENV = Q['FLO'], Q['ENV']; LI = {n: Q[n] for n in ('stall', 'prox', 'bay', 'edge')}
CAP = [max(1e-3, np.percentile(np.concatenate([v[:, k] for v in LI.values()]), 99.7), np.percentile(FLO[..., k], 99.9)) for k in range(3)]; print('brightest', [round(float(c), 2) for c in CAP])
enc = lambda v: np.sqrt(np.clip(v / np.array(CAP, np.float32), 0, 1))
def soft(a, r): # a little smoother, without the grain of few samples
    p = np.pad(a, ((9, 9), (9, 9), (0, 0)), 'edge'); f = np.exp(-.5 * (np.arange(-9, 10) / r) ** 2); f /= f.sum(); p = np.apply_along_axis(lambda v: np.convolve(v, f, 'same'), 0, p); return np.apply_along_axis(lambda v: np.convolve(v, f, 'same'), 1, p)[9:-9, 9:-9]
from scipy import ndimage as ND
g_ = FLO @ np.array([1, 1, .6]); dark = (g_ < .35 * ND.maximum_filter(g_, 21)) | (g_ < .004); FLO = FLO[tuple(ND.distance_transform_edt(dark, return_indices=True, return_distances=False))] # what a wall or a post stands on is black, and would bleed out as dark specks beside it: it takes the light of the nearest open floor
FLO = soft(FLO, 1.2); q = np.random.RandomState(8); im = lambda w, h: np.asarray(Image.fromarray((q.rand(h, w) * 255).astype('uint8')).resize((1000, 440), Image.BICUBIC), float) / 255
wear = .42 * im(26, 12) + .30 * im(70, 31) + .18 * im(210, 92) + .10 * im(700, 300); zz = np.abs(np.linspace(-HW, HW, 440))[:, None]; wear = np.clip((wear - .5) * 2.4 + .5, 0, 1) * .75 + .25 * np.exp(-((zz - 3.4) / .9) ** 2) # walked darker and duller along the way
FE = np.dstack([enc(FLO)[::-1] if 0 else enc(FLO), wear]); FE = FE[::-1]; Image.fromarray((FE * 255).round().astype('uint8'), 'RGBA').save(os.path.join(DIR, NAME + 'L.webp'), quality=94, method=6, alpha_quality=80)
EC = 6.; e = np.sqrt(np.clip(ENV / EC, 0, 1)); Image.fromarray((e * 255).round().astype('uint8')).save(os.path.join(DIR, NAME + 'E.webp'), quality=94, method=6)
P_ = np.asarray(AR['stall']['p']); OUT = dict(stall=(abs(P_[:, 0]) > L - .01) | (P_[:, 1] > 2.3) | (P_[:, 1] < .02) | (P_[:, 2] > W - .06) | (abs(np.asarray(AR['stall']['n'])[:, 0]) > .9), bay=True, edge=True) # not the inside of the shelves, which really is dark
def unhide(n): # a point that sits inside another part got no light at all and would draw a black smear over the face it belongs to: take the light from its neighbours
    I, N, L = AR[n]['i'], np.asarray(AR[n]['n']), LI[n].copy(); E_ = np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]); E_ = np.concatenate([E_, E_[:, ::-1]]); tot = L @ np.array([1, 3.5, .4]); c = 0
    for _ in range(4):
        w = tot[E_[:, 1]]; mx = np.zeros(len(L)); np.maximum.at(mx, E_[:, 0], w); bad = (tot < .16 * mx) & OUT[n]; ok = ~bad[E_[:, 1]] & bad[E_[:, 0]] & (w > .5 * mx[E_[:, 0]]); s_ = np.zeros_like(L); k_ = np.zeros(len(L)); np.add.at(s_, E_[ok, 0], L[E_[ok, 1]]); np.add.at(k_, E_[ok, 0], 1); d = k_ > 0; L[d] = s_[d] / k_[d][:, None] * .62; tot = L @ np.array([1, 3.5, .4]); c += int(d.sum())
    print(n, 'hidden points', c); LI[n] = L
[unhide(n) for n in ('stall', 'bay', 'edge')]
def front(n): # behind the raised letters of the sign the band got little light, seen as a smear round them: along each of its rows the light changes slowly, so take the brighter middle of what lies within a metre
    A = AR[n]; P = np.asarray(A['p']); m = np.nonzero((abs(abs(np.asarray(A['n'])[:, 2]) - 1) < .02) & (abs(abs(P[:, 2]) - FZ) < .004) & (P[:, 1] > 2.34) & (P[:, 1] < 3.0))[0]; L = LI[n]; O = L.copy()
    for i in m: j = m[(abs(P[m, 1] - P[i, 1]) < .16) & (abs(P[m, 0] - P[i, 0]) < .8) & (P[m, 2] * P[i, 2] > 0)]; O[i] = np.percentile(L[j], 72, axis=0)
    LI[n] = O; print('sign band', len(m))
front('stall')
P_ = np.asarray(AR['bay']['p']); near_ = abs(abs(P_[:, 2]) - CZ) < .12; arm = near_ & (abs(P_[:, 0]) > .15) & (abs(P_[:, 0]) < 1.05) & (P_[:, 1] > 3.3) & (P_[:, 1] < roof(CZ) - .30); top_ = near_ & (abs(P_[:, 0]) < .17) & (P_[:, 1] > 3.) & (P_[:, 1] < 4.); m_ = LI['bay'][top_ | arm].max(0) * .55; LI['bay'][arm] = np.maximum(LI['bay'][arm], m_) # the slanting arms: one side was worked out from within
LI.update({n: np.zeros((len(AR[n]['p']), 3), np.float32) for n in ('glass', 'doorl', 'doorr', 'doorlg', 'doorrg') if n in AR})
for n in ('doorl', 'doorr'):
    if n in AR: LI[n][:] = LI['stall'][(np.asarray(AR['stall']['p'])[:, 0] > L - .15) & (np.asarray(AR['stall']['p'])[:, 1] < 2.2)].mean(0)
blob = bytearray(); META = dict(cap=[float(c) for c in CAP], envcap=EC, once=ONCE, **(dict(sc=5, off=OFF, door=L + OFF) if SHOP == 'wait' else {}), zone=[ZX, HW], env=[0, 1.6, 3.35], steel=K.trim['steel'][:2], mesh={}, inst={}, press=int((AR['stall']['s'] == K.PS).any()))
def put(M, k, a):
    while len(blob) % 4: blob.append(0)
    M[k] = len(blob); blob.extend(a.tobytes())
for n in [n for n in ('stall', 'glass', 'bay', 'edge', 'doorl', 'doorr', 'doorlg', 'doorrg', 'prox') if n in AR]: # prox: the plain stand-ins of the goods, for the shop seen from afar
    A = AR[n]; sc = 8. if n == 'bay' else 16. if n == 'edge' else 5. if SHOP == 'wait' else 4.; o = np.argsort(A['s'][A['i'][:, 0]], kind='stable'); I = A['i'][o]; S_ = A['s'][I[:, 0]]; N = A['n'] / np.linalg.norm(A['n'], axis=1, keepdims=True); M = dict(scale=sc, count=len(A['p']), groups=[[int(np.argmax(S_ == g)) * 3, int((S_ == g).sum()) * 3, int(g)] for g in np.unique(S_)], index=len(I) * 3)
    P = np.zeros((len(A['p']), 4), np.int16); P[:, :3] = np.clip(np.round((A['p'] - ([OFF, 0, 0] if n not in ('bay', 'edge') else [0, 0, 0])) / sc * 32767), -32767, 32767); put(M, 'pos', P); q8 = np.zeros((len(N), 4), np.int8); q8[:, :3] = np.round(N * 127); put(M, 'nor', q8); put(M, 'uv', A['u'].astype(np.float32)); L8 = np.zeros((len(N), 4), np.uint8); L8[:, :3] = np.round(enc(LI[n]) * 255); L8[:, 3] = np.round(np.clip(A['e'], 0, 1) * 255); put(M, 'lit', L8); put(M, 'idx', I.astype(np.uint16 if len(N) < 65536 else np.uint32))
    if n == 'prox': put(M, 'uvf', np.round(np.clip(A['u'], 0, 1) * 65535).astype(np.uint16)); 
    if n == 'prox' and K.inst: # a bottle is a folded card then, a dish its top; the back rows are not seen
        F = []
        for q in K.inst:
            b, r_, c_ = q['v']
            if q.get('row', 0) not in (0, 3): continue
            cs = [0, c_ // 2, c_ - 1] if q['t'][0] == 'b' else [0, c_ - 1]
            for a, c in zip(cs, cs[1:]): lo, hi = b, b + (r_ - 1) * c_; F += [(lo + a, lo + c, hi + c), (lo + a, hi + c, hi + a)]
        F = np.array(F); g0 = np.cross(A['p'][F[:, 1]] - A['p'][F[:, 0]], A['p'][F[:, 2]] - A['p'][F[:, 0]]); fl = (g0 * A['n'][F[:, 0]]).sum(1) < 0; F[fl] = F[fl][:, ::-1]; put(M, 'far', F.astype(np.uint16 if len(N) < 65536 else np.uint32)); M['farn'] = len(F) * 3; M['farg'] = [[0, len(F) * 3, 1]]; print('goods from afar', len(F))
    elif len(A['f']): # from afar every plain surface takes its colour from one spot of the goods' picture, so that a whole shop is drawn in two or three goes
        far_s = A['s'].copy(); uF = A['u'].copy(); mid_ = lambda q: ((K.at[q][0] + K.at[q][2]) / 2, (K.at[q][1] + K.at[q][3]) / 2)
        for k_, q in enumerate(K.phn): w_ = A['s'] == 3 + k_; uF[w_] = mid_('av_' + q); far_s[w_] = 1
        for q, (v0, v1, _) in K.trim.items(): w_ = (A['s'] == 0) & (A['u'][:, 1] >= v0 - 1e-6) & (A['u'][:, 1] <= v1 + 1e-6); uF[w_] = mid_('av_' + q); far_s[w_] = 1
        put(M, 'uvf', np.round(np.clip(uF, 0, 1) * 65535).astype(np.uint16)); F = A['f'][np.argsort(far_s[A['f'][:, 0]], kind='stable')]; S_ = far_s[F[:, 0]]; put(M, 'far', F.astype(np.uint16 if len(N) < 65536 else np.uint32)); M['farn'] = len(F) * 3; M['farg'] = [[int(np.argmax(S_ == g)) * 3, int((S_ == g).sum()) * 3, int(g)] for g in np.unique(S_)]; print(n, 'triangles', len(I), 'from afar', len(F))
    M['wide'] = len(N) >= 65536; META['mesh'][n] = M
# ---- the shapes laid many times over, and where each one lies with the light at its four corners (left / right; below / above, or front / back for what lies flat)
SHARE = dict(photos=K.phn, model={}); own_ = blob; blob = bytearray()
import shapes as SH; Mo = SH.models(DIR)
for n, (V, N, I, U) in Mo.items():
    M = dict(count=len(V), index=len(I) * 3); put(M, 'pos', V.astype(np.float32)); N = N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-9); q8 = np.zeros((len(N), 4), np.int8); q8[:, :3] = np.round(N * 127); put(M, 'nor', q8); U is not None and put(M, 'uv', U.astype(np.float32)); put(M, 'idx', I.astype(np.uint16)); SHARE['model'][n] = M
models_ = blob; blob = own_ # the shapes are the same in every shop (real.bin); each shop has its own file with what stands where, and the light on it
LS = {}; L_ = LI['prox']; rnd = random.Random(4); STRIP = [(DECK[j + 1][0] - .0165, DECK[j + 1][1] + DECK[j + 1][2] - .041) for j in range(3)]
for q in K.inst:
    b, r_, c_ = q['v']; g = L_[b:b + r_ * c_].reshape(r_, c_, 3); x, y, z = q['p']
    if q['t'][0] == 'b': h = c_ // 2; m = r_ // 2; C4 = [g[1:m + 1, :h + 1].mean((0, 1)), g[1:m + 1, h:].mean((0, 1)), g[m:, :h + 1].mean((0, 1)), g[m:, h:].mean((0, 1))]; row = (x, y, z, rnd.uniform(-.28, .28), 0, q['k'], *q['led'], q['st'], q['row'], q['top'], 0); LS.setdefault(('b_' if q['row'] in (0, 3) else 'r_') + q['t'][2:], []).append((row, C4))
    else: # row 0 lies in front
        d_ = min(range(4), key=lambda j: abs(DECK[j][0] - y) if DECK[j][0] < y + .03 else 9); s_ = STRIP[d_] if d_ < 3 else (2.055, W - .143); C4 = [g[0, 0], g[0, -1], g[-1, 0], g[-1, -1]]; row = (x, y, z, q['a'], q['tilt'], K_ if 0 else float(q['top']), *s_, *[(v / 255) ** 2.2 for v in q['wall']], 0); LS.setdefault(q['t'], []).append((row, C4))
for n, l in LS.items(): M = dict(n=len(l)); put(M, 'a', np.array([r for r, _ in l], np.float32)); q8 = np.zeros((len(l), 4, 4), np.uint8); q8[..., :3] = np.round(enc(np.array([c for _, c in l], np.float32)) * 255); put(M, 'l', q8); META['inst'][n] = M
import drinks as DR; F_ = lambda k: DR.FILL.get(k, 0); SHARE['drinks'] = dict(liq=[[*(l[1][0] if l[1] and l[1][1] else [((v / 255) ** 2.2) for v in l[1][0]] if l[1] else (0, 0, 0)), l[1][1] if l[1] else 0] for l in DR.L], pl=[[l[3], l[4], F_(l[0]), DR.CAP[l[0]]] for l in DR.L], cap=[[(v / 255) ** 2.2 for v in (l[5] or (200, 200, 200))] for l in DR.L]); META['box'] = [float(v) for v in (G0, G1, GB, W - .086)] if 'G0' in globals() else [0, 1, 0, 1]; print({n: v['n'] for n, v in META['inst'].items()})
for f, b, m in ((NAME, blob, META), ('real', models_, SHARE)): open(os.path.join(DIR, f + '.bin'), 'wb').write(b); json.dump(m, open(os.path.join(DIR, f + '.json'), 'w'))
print({f: os.path.getsize(os.path.join(DIR, f)) // 1024 for f in ('real.bin', NAME + '.bin', NAME + 'L.webp', NAME + 'E.webp')}, 'kB')
