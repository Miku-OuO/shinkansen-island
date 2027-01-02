# Seat cloth and floor of one series: python surf2.py PHOTODIR E5 OUT.webp. Three rows that take the place of rows 1 (paint), 2 (cloth) and 3 (floor) of surf.webp. Weave and granules are photographed (Poly Haven, CC0), ribs, checks and flecks drawn after photos of the cabs
import sys, os, numpy as np
SER, DST = sys.argv[2:4]; sys.argv = [sys.argv[0], sys.argv[1], '/tmp/_surf_%s.webp' % SER]; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'surf.py')).read().split('y, x = np.mgrid')[0]); y, x = np.mgrid[0:N, 0:N] / N; rn = np.random.RandomState(5)
c = fine(load('poly_wool_herringbone'), 30, .7, 1.1)
if SER in ('E5', 'E6'): # corduroy: soft ribs across, every fourth furrow deeper
    k = 12; u = y * k % 1; d = np.minimum(u, 1 - u); j = np.floor(y * k).astype(int); fur = np.exp(-(d / .085) ** 2); deep = np.where(np.abs(np.round(y * k) % 3) < .5, 1., .55); tone = np.array([1.04, .98, 1.01])[j % 3]; c[..., 0] = (.5 + .5 * c[..., 0]) * (tone + .07 * np.cos((u - .5) * 2 * np.pi) - .26 * fur * deep); c[..., 2] = c[..., 2] * .6 + .42 * np.sin((u - .5) * 2 * np.pi) * (.4 + .6 * deep)
elif SER == 'E7': # small brown checks
    k = 20; i, j = np.floor(x * k).astype(int), np.floor(y * k).astype(int); e = np.minimum(np.minimum(x * k % 1, 1 - x * k % 1), np.minimum(y * k % 1, 1 - y * k % 1)); c[..., 0] *= np.where((i + j) % 2, 1.24, .78) * (1 - .16 * np.clip(1 - e / .10, 0, 1))
else: q = np.fft.rfft2(rn.normal(size=(N, N))); fy, fx = np.fft.fftfreq(N)[:, None] * N, np.fft.rfftfreq(N)[None] * N; m = np.fft.irfft2(q * np.exp(-((np.hypot(fx, fy) - 9) / 8) ** 2), (N, N)); m /= m.std(); c[..., 0] = np.clip(c[..., 0], .5, 1.6) ** 1.25 * (1 + .026 * m); c[..., 1:3] *= 1.3 # plain velour, the pile a little brushed
f = fine(seamless(load('rubberized_track', 0, 0, 420, N + 96), 96), 30, 1.2, .8); K = np.ones((N, N))
for _ in range(900 if SER in ('E5', 'E6') else 420): # light flecks in the floor
    px, py, r = rn.randint(0, N), rn.randint(0, N), rn.uniform(.8, 2.1); q = np.arange(-3, 4); a, b = np.meshgrid(q, q); m = np.exp(-(a * a + b * b) / r ** 2) * rn.uniform(.4, 1.3); K[np.ix_((py + q) % N, (px + q) % N)] += m
f[..., 0] *= K; a = seamless(load('blue_metal_plate', 650, 60, 620, N + 96), 96); a[..., 0] = 1 + (a[..., 0] / blur(a, 60)[..., 0] - 1) * .09; a[..., 3] = 1 + (a[..., 3] - 1) * .7; a[..., 1:3] *= .5; S = [a, c, f]
I = np.concatenate([np.concatenate([np.clip(s[..., 0] * 128, 0, 255), np.clip(s[..., 1] * 127.5 + 127.5, 0, 255), np.clip(s[..., 2] * 127.5 + 127.5, 0, 255), np.clip(s[..., 3] * 128, 0, 255)], 1) for s in S]); Image.fromarray(I.round().astype('uint8')).save(DST, quality=82, method=6); print(I.shape, os.path.getsize(DST) // 1024, 'kB')
