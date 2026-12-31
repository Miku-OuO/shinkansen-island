# The cab's surfaces from real photos (Poly Haven, CC0): python surf.py PHOTODIR OUT   (GET=1 fetches them). One strip: a row for each surface, four grey columns: tone (128 as it is), tilt x, tilt y, shine
import sys, os, subprocess, numpy as np; from PIL import Image
SRC, OUT = sys.argv[1:3]; N = 512; PH = {'fabric_leather_02': '1k', 'blue_metal_plate': '2k', 'poly_wool_herringbone': '1k', 'rubberized_track': '1k', 'rubber_tiles': '1k'}
if os.environ.get('GET'): [subprocess.run(['curl', '-sf', '-o', f'{SRC}/{n}_{k}.jpg', f'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/{r}/{n}/{n}_{k}_{r}.jpg'], check=True) for n, r in PH.items() for k in ('diff', 'nor_gl', 'rough')]
def load(n, x=0, y=0, w=None, px=N): # a square of the photo as [tone, tilt x, tilt y, roughness]
    o = []
    for k in ('diff', 'nor_gl', 'rough'): i = Image.open(f'{SRC}/{n}_{k}.jpg').convert('RGB'); s = w or i.width; i = i.crop((x, y, x + s, y + s)).resize((px, px), Image.LANCZOS); o.append(np.asarray(i, float))
    d = o[0].mean(-1); q = o[1] / 127.5 - 1; return np.stack([d / d.mean(), q[..., 0], q[..., 1], o[2].mean(-1) / o[2].mean()], -1)
def blur(a, s): f = np.fft.fftfreq(N)[:, None] ** 2 + np.fft.fftfreq(N)[None] ** 2; return np.real(np.fft.ifft2(np.fft.fft2(a, axes=(0, 1)) * np.exp(-2 * (np.pi * s) ** 2 * f)[..., None], axes=(0, 1)))
def seamless(a, m): # the edges run over into each other
    n = a.shape[0] - m; t = np.linspace(0, 1, m); t = t * t * (3 - 2 * t); b = a[:n].copy(); b[:m] = a[:m] * t[:, None, None] + a[n:] * (1 - t[:, None, None]); c = b[:, :n].copy(); c[:, :m] = b[:, :m] * t[None, :, None] + b[:, n:] * (1 - t[None, :, None]); return c
def fine(a, s, con=1., rel=1.): b = blur(a, s); r = a - b; return np.stack([1 + r[..., 0] * con, r[..., 1] * rel, r[..., 2] * rel, 1 + r[..., 3] * con], -1)
y, x = np.mgrid[0:N, 0:N] / N; S = []
S.append(fine(seamless(load('rubberized_track', 380, 380, 520, N + 96), 96), 5, .45, .75)) # moulded plastic: a fine pebbled grain, from photographed granules
a = seamless(load('blue_metal_plate', 650, 60, 620, N + 96), 96); a[..., 0] = 1 + (a[..., 0] / blur(a, 60)[..., 0] - 1) * .28; a[..., 3] = 1 + (a[..., 3] - 1) * .8; a[..., 1:3] *= .8; S.append(a) # paint: faint marks and wear
c = load('poly_wool_herringbone'); c = fine(c, 40, .9, 1.3); k = 9; u, v = (x + y) * k % 1, (x - y) * k % 1; d = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)); ln = np.clip(1.5 - d / .05, 0, 1); dt = np.clip(1.5 - np.hypot(np.abs(u - .5), np.abs(v - .5)) / .075, 0, 1); c[..., 0] = c[..., 0] * (.88 + .62 * ln + .42 * dt); S.append(c) # the seat's cloth: photographed weave, its fine light lattice drawn after the photo
f = seamless(load('rubberized_track', 0, 0, 420, N + 96), 96); f = fine(f, 30, 2., 1.); S.append(f) # floor: photographed rubber granules
q = np.random.RandomState(3).normal(size=(N, N)); fq = np.fft.fft2(q); fx, fy = np.fft.fftfreq(N)[None], np.fft.fftfreq(N)[:, None]; q = np.real(np.fft.ifft2(fq * np.exp(-(fx * 60) ** 2 * 40 - (fy * 1.2) ** 2))); q /= q.std(); S.append(np.stack([1 + q * .035, 0 * q, q * .022, 1 + q * .04], -1)) # brushed metal: drawn
r = seamless(load('rubber_tiles', 12, 34, 210, N + 96), 96); S.append(fine(r, 40, .8, 1.2)); S.append(np.stack([1 + 0 * x, 0 * x, 0 * x, 1 + 0 * x], -1))
I = np.concatenate([np.concatenate([np.clip(s[..., 0] * 128, 0, 255), np.clip(s[..., 1] * 127.5 + 127.5, 0, 255), np.clip(s[..., 2] * 127.5 + 127.5, 0, 255), np.clip(s[..., 3] * 128, 0, 255)], 1) for s in S]); Image.fromarray(I.round().astype('uint8')).save(OUT, quality=82, method=6); print(I.shape, os.path.getsize(OUT) // 1024, 'kB')
