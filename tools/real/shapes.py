# Shapes laid many times over by the page: bottles and cans turned from their outline, the tray and the clear lid of a lunch box, the dishes from food.py. Used by stall.py / write.py.
import numpy as np, math, os, json
import drinks as DR
def turned(P, seg, body, lo=False): # (angle, height, radius), outline's normal (outward, up); below `body` only the half that can face the eye, above it all round; the page turns each toward the eye
    P = np.array(P, float); n = len(P); d = np.diff(P, axis=0); nn = np.stack([d[:, 1], -d[:, 0]], 1); nn /= np.linalg.norm(nn, axis=1, keepdims=True); rings = []
    for i in range(n): # one ring where the outline runs smoothly, two where it has an edge
        a, b = nn[max(0, i - 1)], nn[min(n - 2, i)]; m = a + b; m /= np.linalg.norm(m) + 1e-9; sharp = a @ b < .72; rings.append([(P[i], a), (P[i], b)] if sharp and 0 < i < n - 1 else [(P[i], m)])
    V, N, I = [], [], []; prev = None
    for i in range(n):
        full = P[i][1] >= body; s = seg; am = math.pi if full else math.pi * .62; cur = None
        def ring(p, nr, am): b = len(V); [(V.append((am * (2 * j / s - 1), p[1], p[0])), N.append((nr[0], nr[1], 0))) for j in range(s + 1)]; return b
        if i: # this piece's lower ring is made again when the arc widens
            f = P[i - 1][1] >= body - 1e-9; am = math.pi if f else math.pi * .62; a = ring(P[i - 1], rings[i - 1][-1][1], am); b = ring(P[i], rings[i][0][1], am); I += [t for j in range(s) for t in ((a + j, a + j + 1, b + j + 1), (a + j, b + j + 1, b + j))]
    b = len(V); r, y = P[-1]; q = 3 if not lo else 1 # the top, flat or nearly
    for k in range(q + 1): [(V.append((math.pi * (2 * j / seg - 1), y + .0002 * k, max(r * (1 - k / q), 1e-5))), N.append((.0, 1, 0))) for j in range(seg + 1)]
    for k in range(q): a, c = b + k * (seg + 1), b + (k + 1) * (seg + 1); I += [t for j in range(seg) for t in ((a + j, a + j + 1, c + j + 1), (a + j, c + j + 1, c + j))]
    V, N, I = np.array(V, np.float32), np.array(N, np.float32), np.array(I, np.int32); u, inv = np.unique(np.round(np.hstack([V, N]), 5), axis=0, return_inverse=True); return u[:, :3].astype(np.float32), u[:, 3:].astype(np.float32), inv.ravel()[I]
def thin(P, keep): # an outline with fewer points
    P = [tuple(p) for p in P]
    while len(P) > keep: c = [abs((P[i][0] - P[i - 1][0]) * (P[i + 1][1] - P[i - 1][1]) - (P[i + 1][0] - P[i - 1][0]) * (P[i][1] - P[i - 1][1])) for i in range(1, len(P) - 1)]; P.pop(1 + int(np.argmin(c)))
    return P
def ringed(prof, W, H, r, seg, cap): # rounded rectangles one above another: (in from the outline, height); cap: closed at the last one
    V, N, I = [], [], []; m = len(prof); q = (seg + 1) * 4; d = np.diff(np.array(prof, float), axis=0); nn = np.stack([d[:, 1], d[:, 0]], 1); nn = nn / (np.linalg.norm(nn, axis=1, keepdims=True) + 1e-12)
    def pts(ins): R_ = max(r - ins, .002); X, Z = W / 2 - ins - R_, H / 2 - ins - R_; return [(sx * X + R_ * math.cos(a), sz * Z + R_ * math.sin(a), math.cos(a), math.sin(a)) for c, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))) for a in [(c + k / seg) * math.pi / 2 for k in range(seg + 1)]]
    for i in range(m - 1):
        n0 = nn[i] + nn[i - 1] if i and nn[i] @ nn[i - 1] > .6 else nn[i]; n1 = nn[i] + nn[i + 1] if i < m - 2 and nn[i] @ nn[i + 1] > .6 else nn[i]; b = len(V)
        for (ins, y), nm in ((prof[i], n0), (prof[i + 1], n1)): nm = nm / np.linalg.norm(nm); [(V.append((x, y, z)), N.append((cx * nm[0], nm[1], cz * nm[0]))) for x, z, cx, cz in pts(ins)]
        for k in range(q): k2 = (k + 1) % q; I += [(b + k, b + q + k, b + q + k2), (b + k, b + q + k2, b + k2)]
    if cap: b = len(V); ins, y = prof[-1]; [(V.append((x, y, z)), N.append((0, 1, 0))) for x, z, *_ in pts(ins)]; I += [(b, b + k + 1, b + k) for k in range(1, q - 1)]
    V, N, I = np.array(V, np.float32), np.array(N, np.float32), np.array(I, np.int32); k = np.einsum('ij,ij->i', np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]), N[I].sum(1)) < 0; I[k] = I[k][:, ::-1]; ok = np.linalg.norm(np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]), axis=1) > 1e-10; return V, N, I[ok]
BW, BH = .205, .147 # a lunch box; food.py's is 210 x 150
TRAY = [(.0085, 0), (.0070, .0012), (.0032, .0235), (.0030, .0262), (.0002, .0268), (.0, .0276), (.0004, .0288), (.0022, .0292), (.0030, .0288)]; LID = [(.0006, .0290), (.0010, .0306), (.0034, .0312), (.0062, .0312), (.0074, .0322), (.0102, .0418), (.0116, .0432), (.0150, .0436), (.0182, .0434), (.0196, .0426)]
BOWL_ = [(.0, .006), (.029, .006), (.031, .0), (.0345, .0), (.0355, .008), (.048, .018), (.0600, .036), (.0680, .056), (.0715, .071), (.0722, .0742), (.0716, .0758), (.0702, .0752), (.0690, .072), (.0664, .060)] # a noodle bowl from its foot over the rim
def round_(P, seg):
    P = np.array(P, float); d = np.diff(P, axis=0); nn = np.stack([d[:, 1], -d[:, 0]], 1); nn /= np.linalg.norm(nn, axis=1, keepdims=True); m = np.vstack([nn[:1], nn[:-1] + nn[1:], nn[-1:]]); m /= np.linalg.norm(m, axis=1, keepdims=True); A = np.arange(seg + 1) / seg * 2 * math.pi; V = np.array([[r * math.sin(a), y, r * math.cos(a)] for r, y in P for a in A], np.float32); N = np.array([[q[0] * math.sin(a), q[1], q[0] * math.cos(a)] for q in m for a in A], np.float32); s = seg + 1; I = np.array([t for i in range(len(P) - 1) for j in range(seg) for t in ((i * s + j, i * s + j + 1, (i + 1) * s + j + 1), (i * s + j, (i + 1) * s + j + 1, (i + 1) * s + j))], np.int32); return V, N, I
def models(DIR): # name -> (positions, normals, faces, uv or None)
    M = {}
    for k, P in DR.KIND.items(): body = dict(pet=.1460, sq=.1420, mini=.1020, can=.0985, tall=.1125, alu=.1230)[k]; M['b_' + k] = (*turned(P, 20, body), None); M['l_' + k] = (*turned(thin(P, 9), 10, body, True), None)
    M['tray'] = (*ringed(TRAY, BW, BH, .012, 5, 0), None); M['traylo'] = (*ringed([TRAY[0], TRAY[3], TRAY[5], TRAY[7]], BW, BH, .012, 2, 0), None); M['lid'] = (*ringed(LID, BW, BH, .012, 5, 1), None)
    M['bowl'] = (*round_(BOWL_, 40), None); M['bowllo'] = (*round_([BOWL_[i] for i in (3, 6, 8, 10, 13)], 14), None)
    q = np.load(os.path.join(DIR, 'food.npz')); at = json.load(open(os.path.join(DIR, 'food.json')))
    for n in at:
        for a, b in (('f_', 'hi'), ('g_', 'lo')): V, I, N, U = (q[n + b + s] for s in 'vinu'); M[a + n] = (V, N, I, U)
    return M
