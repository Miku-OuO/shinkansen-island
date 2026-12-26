# The covers: cloth a little larger than the foam under it, sewn down along the seams. It is laid on the foam's surface and left to
# settle, so it buckles where there is too much of it, which is what makes the small folds beside a seam or in a hollow.
import numpy as np
def dirs(P, close):
    da = (np.roll(P, -1, 0) - np.roll(P, 1, 0)) if close else np.gradient(P, axis=0); n = np.cross(np.gradient(P, axis=1), da); return n / np.maximum(1e-9, np.linalg.norm(n, axis=-1, keepdims=True))
def blur(a, r, close):
    for _ in range(r):
        b = np.concatenate([a[-1:], a, a[:1]]) if close else np.concatenate([a[:1], a, a[-1:]]); a = (b[:-2] + 2 * b[1:-1] + b[2:]) / 4
        c = np.concatenate([a[:, :1], a, a[:, -1:]], 1); a = (c[:, :-2] + 2 * c[:, 1:-1] + c[:, 2:]) / 4
    return a
def settle(P, N, pin, ea, eb, close=True, iters=500, bend=.35, foam=.010, grav=0, seed=1, amp=.0008, keep=.02, mx=.012):
    """P base points (n, m, 3), N outward; pin 0..1 sewn down; ea / eb: how much longer the cloth is across and along"""
    rng = np.random.default_rng(seed); n, m = P.shape[:2]; pin = pin[..., None]; free = 1 - pin; X = P + N * blur(rng.normal(0, 1, (n, m)), 2, close)[..., None] * amp * 3 * free + N * .0003
    I1 = np.arange(n if close else n - 1); J1 = (I1 + 1) % n; La = np.linalg.norm(P[J1] - P[I1], axis=-1) * (1 + (ea[J1] + ea[I1]) / 2); Lb = np.linalg.norm(P[:, 1:] - P[:, :-1], axis=-1) * (1 + (eb[:, 1:] + eb[:, :-1]) / 2)
    J2 = (I1 + 1) % n; D1 = np.linalg.norm(P[J2][:, 1:] - P[I1][:, :-1], axis=-1); ex = (ea + eb) / 2; D1 = D1 * (1 + ex[I1][:, :-1]); D2 = np.linalg.norm(P[J2][:, :-1] - P[I1][:, 1:], axis=-1) * (1 + ex[I1][:, :-1])
    G = np.array([0, -grav, 0]); V = np.zeros_like(X)
    def con(A, B, L, k, W, ia, ib):
        d = X[ib] - X[ia]; l = np.linalg.norm(d, axis=-1); c = (d * (k * (l - L) / np.maximum(l, 1e-9) * .5)[..., None]); return c
    sl, al = slice(None), slice(None)
    for it in range(iters):
        V = V * .9 + G; X = X + V * free; X0 = X.copy()
        for _ in range(2):
            C = np.zeros_like(X)
            c = con(0, 0, La, .9, 0, (I1,), (J1,)); np.add.at(C, I1, c) if 0 else None; C[I1] += c; C2 = np.zeros_like(X); C2[J1] -= c; C += C2
            c = con(0, 0, Lb, .9, 0, (sl, slice(0, -1)), (sl, slice(1, None))); C[:, :-1] += c; C[:, 1:] -= c
            for ja, jb, L in ((slice(0, -1), slice(1, None), D1), (slice(1, None), slice(0, -1), D2)):
                d = X[J2][:, jb] - X[I1][:, ja]; l = np.linalg.norm(d, axis=-1); c = d * (.45 * (l - L) / np.maximum(l, 1e-9) * .5)[..., None]; T = np.zeros_like(X); T[I1, ja] += c; C += T; T = np.zeros_like(X); T[J2, jb] -= c; C += T
            X = X + C * .45 * free
        # bending: towards the mean of the neighbours, compared with how the base itself bends
        Y = X - P; S = blur(Y, 1, close); X = X + (S - Y) * bend * free
        h = ((X - P) * N).sum(-1, keepdims=True); t = X - P - N * h; h2 = np.clip(h * (1 - foam), 0, mx); X = P + N * h2 * free + t * (1 - keep) * free
        V = (X - X0) * .5
    return X
