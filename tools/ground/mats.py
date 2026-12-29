"""python3 mats.py PHOTOS OUT : the ground's materials, thirteen photos from Poly Haven (CC0) in one picture (eight for the ground, five for walls: tiles, plaster, concrete, stone, upright tiles; the walls' own colour comes from the building), 512 x 512 each, brought to the tones of Japanese streets."""
import sys, numpy as np; from PIL import Image, ImageFilter
D, O = sys.argv[1:3]; S = 512
lin = lambda a: (a / 255.) ** 2.2; enc = lambda a: np.clip(np.clip(a, 0, 1) ** (1 / 2.2) * 255 + .5, 0, 255).astype(np.uint8)
def tile(k, rep=1, sharp=0):
    im = Image.open(f'{D}/{k}.jpg').convert('RGB'); n = S // rep; im = im.resize((n, n), Image.LANCZOS); o = Image.new('RGB', (S, S)); [o.paste(im, (i * n, j * n)) for i in range(rep) for j in range(rep)]; return lin(np.asarray(o.filter(ImageFilter.UnsharpMask(1.2, sharp, 0)) if sharp else o).astype(float))
def mat(k, rgb, sat=.3, con=1., rep=1, sharp=0): # rgb: the mean it should have (sRGB), sat: how much of the photo's own colours stays, con: how strong its light and dark
    a = tile(k, rep, sharp); g = a.mean(2, keepdims=True); m = a.mean((0, 1)); c = (a / m) * sat + (g / g.mean()) * (1 - sat); c = np.maximum(.05, c) ** con; c /= c.mean((0, 1)); return c * lin(np.array(rgb, float))
b = lin(np.asarray(Image.open(sys.argv[3]).convert('RGB')).astype(float)); bm = enc(b[:, 900:1000].mean((0, 1))); print('ballast like the page\'s own', bm)
L = [mat('asphalt_04', (104, 104, 104), .1, 1.25), mat('concrete_pavement', (158, 153, 145), .35, 1.15), mat('rectangular_paving', (164, 156, 146), .35, 1.0), mat('asphalt_02', (116, 115, 112), .2, .8), mat('gravel_stones', tuple(bm), .3, 1.5, 1, 160), mat('leafy_grass', (104, 104, 62), .5, 1.1), mat('granular_concrete', (150, 148, 142), .3, 1.1), mat('clean_asphalt', (134, 133, 130), .1, 1.),
  mat('exterior_wall_cladding_02', (188, 188, 188), .12, .55), mat('painted_plaster_wall', (188, 188, 188), .5, 1.5), mat('plastered_wall_04', (188, 188, 188), .4, 1.6), mat('granite_tile_03', (188, 188, 188), .2, .6), mat('rectangular_facade_tiles', (188, 188, 188), .3, .9)]
im = np.concatenate([enc(x) for x in L]); Image.fromarray(im).save(O + '/mat.webp', quality=82, method=6); import os; print(im.shape, os.path.getsize(O + '/mat.webp') >> 10, 'KB')
