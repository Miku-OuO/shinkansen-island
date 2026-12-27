# Close-up surfaces for carlight.js from Poly Haven photo materials (CC0): python3 skins.py DIR_WITH_JPGS OUTDIR
# Every picture holds the slope of the surface (r, g) and how bright the photo is there (b, .5 = its mean); the floor keeps the photo's own colours in a second picture
import sys, numpy as np; from PIL import Image; from numpy.fft import fft2, ifft2, fftfreq
D, O = sys.argv[1:3]
def im(f, n=None, box=None):
    i = Image.open(f'{D}/{f}').convert('RGB'); i = i.crop(box) if box else i; return np.asarray(i.resize((n, n), Image.LANCZOS) if n else i, 'f4') / 255
def blur(a, s): f = fftfreq(a.shape[0]) ** 2, fftfreq(a.shape[1]) ** 2; g = np.exp(-2 * (np.pi * s) ** 2 * (f[0][:, None] + f[1][None])); return np.real(ifft2(fft2(a, axes=(0, 1)) * (g[..., None] if a.ndim == 3 else g), axes=(0, 1)))
def seam(a, m):  # fold the borders over one another so that the piece repeats
    n = a.shape[0] - m; w = np.linspace(0, 1, m); w = (w * w * (3 - 2 * w)); b = a[:n, :].copy(); b[:m] = b[:m] * w[:, None, None] + a[n:n + m] * (1 - w)[:, None, None]; c = b[:, :n].copy(); c[:, :m] = c[:, :m] * w[None, :, None] + b[:, n:n + m] * (1 - w)[None, :, None]; return c
def save(name, nor, lum, k, q=88, amp=1):
    nor = (nor - nor.mean((0, 1))) * amp + .5
    l = lum / blur(lum, lum.shape[0] / 7); l = np.clip(.5 + (l - 1) * k, 0, 1); a = np.stack([np.clip(.5 + (nor[..., 0] - nor[..., 0].mean()), 0, 1), np.clip(.5 + (nor[..., 1] - nor[..., 1].mean()), 0, 1), l], -1); Image.fromarray((a * 255 + .5).astype('u1')).save(f'{O}/{name}.webp', quality=q, method=6); print(name, a.shape, a.std((0, 1)))
save('grain', im('leather_white_nor_gl.jpg', 768), im('leather_white_Diffuse.jpg', 768).mean(-1), 1.2, 86, 4)     # moulded plastic: 30 cm
save('cloth', im('caban_nor_gl.jpg', 1024), im('caban_Diffuse.jpg', 1024).mean(-1), 1.8, 86, 3)                    # woven wool: 27 cm
n = 2048 // 2; b = (int(1024 * .035), int(1024 * .035), int(1024 * .965), int(1024 * .965)); c = im('terr4_Diffuse.jpg', None, b); g = im('terr4_nor_gl.jpg', None, b); m = c.shape[0] - 832; c, g = seam(c, m), seam(g, m)      # one terrazzo tile: 40.6 cm
R = im('terr4_Rough.jpg', None, b); R = seam(R, m).mean(-1); print('floor', c.shape, 'mean', c.mean((0, 1)))
y, x = np.mgrid[0:832, 0:832] / 832; wav = np.sin(2 * np.pi * (x * 14 + .22 * np.sin(2 * np.pi * (y * 2 + .3)) + .13 * np.sin(2 * np.pi * (y * 5 + x * 3)))) * (.6 + .4 * np.sin(2 * np.pi * (y * 3 + x * 2)))   # the faint waves across the aisle of the real floor
c = c / blur(c, 110) ; c = c * np.array([.43, .345, .262]) * (1 + .055 * wav)[..., None]
Image.fromarray((np.clip(c, 0, 1) * 255 + .5).astype('u1')).save(f'{O}/floor.webp', quality=88, method=6)
save('deck', im('rubberized_track_nor_gl.jpg', 1024, (0, 0, 1024, 1024)) if 0 else seam(im('rubberized_track_nor_gl.jpg', None, (300, 300, 1420, 1420)), 96), seam(im('rubberized_track_Diffuse.jpg', None, (300, 300, 1420, 1420)), 96).mean(-1), 1.5, 80)   # granules: 1 m, laid at half size
r = np.random.default_rng(3); a = r.normal(size=(512, 1024)); f = fftfreq(512)[:, None], fftfreq(1024)[None]; a = np.real(ifft2(fft2(a) * np.exp(-((f[1] * 220) ** 2)) )); a /= a.std(); a = a + .5 * np.real(ifft2(fft2(r.normal(size=(512, 1024))) * np.exp(-((f[1] * 60) ** 2)))) / .1 * .1; a /= a.std()
Image.fromarray((np.clip(.5 + a * .075, 0, 1) * 255).astype('u1')).save(f'{O}/brush.webp', quality=82, method=6)        # brushed steel: drawn, no photo
# the print of the N700S side walls: eight fine wavy lines, 42 cm long and 8.4 cm high; drawn, no photo (r: how dark the line is)
y, x = np.mgrid[0:256, 0:1024]; x = x / 1024; y = y / 256 * 8; t = 2 * np.pi; p = y + .21 * np.sin(t * (x * 2 + .1 * np.sin(t * y / 8))) + .1 * np.sin(t * (x * 5 + y / 8)); l = .5 + .5 * np.sin(t * p); n = np.tile(a[:256] * .5, 1); l = np.clip((l - .45) / .5, 0, 1); l = l * l * (3 - 2 * l) * np.clip(.7 + .35 * n, 0, 1)
Image.fromarray((np.clip(l, 0, 1) * 255).astype('u1')).save(f'{O}/wall.webp', quality=86, method=6)
