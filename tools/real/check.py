# Faces that lie in one place, look the same way and would flicker: python stall.py DIR with CHECK=1. Names both pieces' middles.
PL = {}
def flicker(AR, names, tol=.0012):
    T = []
    for n in names:
        A = AR[n]; P = A['p'][A['i']]; N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); a = np.linalg.norm(N, axis=1); ok = a > 1e-7; N = N[ok] / a[ok][:, None]; P = P[ok]; T += [(n, p, q, np.concatenate([[s_], u.mean(0)])) for p, q, s_, u in zip(P, N, A['s'][A['i'][ok, 0]], A['u'][A['i'][ok]])]
    from collections import defaultdict; H = defaultdict(list)
    for i, (n, p, q, _) in enumerate(T): d = p.mean(0) @ q; H[tuple(np.round(q * 20).astype(int))].append((d, i))
    out = defaultdict(float)
    def area2(p, q, ax): # overlap of two triangles, seen along the normal
        poly = [tuple(v) for v in p[:, ax]]; Q = q[:, ax]; s_ = 1 if (Q[1][0] - Q[0][0]) * (Q[2][1] - Q[0][1]) > (Q[1][1] - Q[0][1]) * (Q[2][0] - Q[0][0]) else -1
        for k in range(3):
            a, b = Q[k], Q[(k + 1) % 3]; f = lambda v: s_ * ((b[0] - a[0]) * (v[1] - a[1]) - (b[1] - a[1]) * (v[0] - a[0])); r = []
            for m in range(len(poly)):
                u, w = poly[m], poly[(m + 1) % len(poly)]; fu, fw = f(u), f(w)
                if fu >= 0: r.append(u)
                if fu * fw < 0: t = fu / (fu - fw); r.append((u[0] + (w[0] - u[0]) * t, u[1] + (w[1] - u[1]) * t))
            poly = r
            if not poly: return 0
        return abs(sum(poly[m][0] * poly[(m + 1) % len(poly)][1] - poly[(m + 1) % len(poly)][0] * poly[m][1] for m in range(len(poly)))) / 2
    for k, L_ in H.items():
        L_.sort(); ax = [a for a in range(3) if a != int(np.argmax(np.abs(k)))]
        D = np.array([l[0] for l in L_]); B0 = np.array([T[l[1]][1].min(0) for l in L_]); B1 = np.array([T[l[1]][1].max(0) for l in L_])
        for a in range(len(L_)):
            e_ = np.searchsorted(D, D[a] + tol, 'right'); c_ = np.where(((B0[a + 1:e_] < B1[a] - 1e-4 + tol * (np.abs(k) > 10)) & (B1[a + 1:e_] > B0[a] + 1e-4 - tol * (np.abs(k) > 10))).all(1))[0] + a + 1
            for b in c_:
                p, q = T[L_[a][1]][1], T[L_[b][1]][1]
                s_ = area2(p, q, ax)
                if s_ > 2e-6: u, w = T[L_[a][1]], T[L_[b][1]]; out[(u[0], w[0], int(u[3][0]), int(w[3][0]), str(tuple(int(v) for v in k)), '%.3f %.3f' % (float(L_[a][0]), float(L_[b][0])))] += s_; PL.setdefault((u[0], w[0], int(u[3][0]), int(w[3][0]), str(tuple(int(v) for v in k)), '%.3f %.3f' % (float(L_[a][0]), float(L_[b][0]))), (p.min(0).round(2).tolist(), p.max(0).round(2).tolist(), q.min(0).round(2).tolist(), q.max(0).round(2).tolist()))
    return sorted(out.items(), key=lambda t: -t[1])
F_ = flicker(AR, ['stall', 'bay', 'edge']); print('faces in one place:', len(F_)); [print(k, '%.1f cm2' % (v * 1e4), PL[k]) for k, v in F_[:60]]; sys.exit()
