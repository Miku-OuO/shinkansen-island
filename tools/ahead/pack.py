"""The photos for the page.  python3 pack.py PHOTOS PLANTS   PHOTOS: what get.py fetched, PLANTS: what plants.py made. Writes ahead/mat.webp (8 surfaces, 512 each, one under the other),
ahead/plant.webp (colour and cover, 2048 x 1024: trees, bushes, weeds) and ahead/plantn.webp (r, g which way a leaf faces, b how much sky it sees)."""
import sys, os, numpy as np
from PIL import Image
D, P = sys.argv[1:3]; O = os.path.dirname(os.path.abspath(__file__)) + '/../../ahead'; enc = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-6) ** (1 / 2.4) - .055); dec = lambda x: np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)
L = [('sparse_grass', 1.9, .8, 1), ('withered_grass', .62, .9, 1), ('grass_path_3', .8, .7, 1), ('concrete_wall_008', 1.0, .45, 1), ('concrete_wall_007', .9, .5, 1), ('rough_concrete', .8, .7, 1), ('rust_coarse_01', 1, 1, 1), ('gravel_stones', 1.6, .8, 1)]; out = [] # name, brightness, colour
for n, br, sat, _ in L:
    a = dec(np.asarray(Image.open(f'{D}/tex/{n}_d.jpg').convert('RGB').resize((512, 512), 3)) / 255.); l = a.mean(2, keepdims=True); a = np.clip((l + (a - l) * sat) * br, 0, 1); ao = f'{D}/tex/{n}_a.jpg'
    if os.path.exists(ao): a *= .55 + .45 * (np.asarray(Image.open(ao).convert('L').resize((512, 512), 3)) / 255.)[..., None]
    # a photo lit from one side repeats as a pattern: take the slow changes out
    from scipy.ndimage import gaussian_filter
    b = np.stack([gaussian_filter(a[..., k], 70, mode='wrap') for k in range(3)], 2); a = np.clip(a * (.25 + .75 * b.mean((0, 1)) / np.maximum(b, 1e-3)), 0, 1); print(n, a.mean((0, 1)).round(3)); out.append(np.round(enc(a) * 255).astype(np.uint8))
Image.fromarray(np.concatenate(out)).save(O + '/mat.webp', quality=82, method=6)
C = np.zeros((1024, 2048, 4)); N = np.zeros((1024, 2048, 3)); N[..., :2] = .5; N[..., 2] = .8
import bpy
def rd(f): # 16 bits a colour, which the picture library would cut to 8
    im = bpy.data.images.load(f); im.colorspace_settings.name = 'Non-Color'; w, h = im.size; a = np.empty(w * h * 4, 'f'); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h, w, 4)[::-1].astype(float)
def down(a, h, w): H, W = a.shape[:2]; return a.reshape(h, H // h, w, W // w, -1).mean((1, 3))
for k, w, h, y in (('t', 512, 512, 0), ('b', 512, 256, 512), ('w', 512, 256, 768)):
    for i in range(4):
        f = f'{P}/{k}{i}_'; c, n, o = (rd(f + e + '.png') for e in ('col', 'nor', 'ao')); a = c[..., 3:]; A = down(a, h, w); m = lambda q: down(q[..., :3] * q[..., 3:], h, w) / np.maximum(A, 1e-3)
        col, nn, ao = m(c), m(n), m(o).mean(2); bad = A[..., 0] < .02; cov = A[..., 0] # the colour goes on beyond the leaves, so no dark rim shows
        from scipy.ndimage import distance_transform_edt
        ix = distance_transform_edt(bad, return_distances=False, return_indices=True); col, nn, ao = col[tuple(ix)], nn[tuple(ix)], ao[tuple(ix)]; C[y:y + h, i * 512:i * 512 + w, :3] = enc(np.clip(col, 0, 1)); C[y:y + h, i * 512:i * 512 + w, 3] = cov; N[y:y + h, i * 512:i * 512 + w, :2] = nn[..., :2]; N[y:y + h, i * 512:i * 512 + w, 2] = ao; print(k, i, col[~bad].mean(0).round(3), 'cover', cov.mean().round(2), 'ao', ao[~bad].mean().round(2))
Image.fromarray(np.round(np.clip(C, 0, 1) * 255).astype(np.uint8), 'RGBA').save(O + '/plant.webp', quality=84, method=6, exact=True); Image.fromarray(np.round(np.clip(N, 0, 1) * 255).astype(np.uint8)).save(O + '/plantn.webp', quality=80, method=6)
for f in ('mat', 'plant', 'plantn'): print(f, os.path.getsize(f'{O}/{f}.webp') >> 10, 'KB')
