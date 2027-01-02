# What stands on a platform's floor keeps light from it and gives some: the shade and the glow before a row of drinks machines (vend.py), worked out once for the floor round them
#   python foot.py OUT.webp [V | W | L]   V the machines; W the railing round a stairwell, L the lift's tower (deck.py), which only keep light off
#        red = how much of the light from above still arrives, green = the light of the lit windows and boards (1 = the brightest spot), over x -3.6..3.6, z -2..4
import sys, numpy as np; from PIL import Image
X0, X1, Z0, Z1, W, H = -3.6, 3.6, -2., 4., 288, 240; rs = np.random.RandomState(3)
BOX = [(-2.35, 1.01, .04, 1.87, -.30, .45), (-2.34, 1.00, 0, .05, -.28, .40), (1.165, 2.335, .04, 1.0, -.30, .29), (1.19, 2.31, 0, .05, -.27, .25), (-2.4, 1.05, .02, 2.0, -.42, -.34)]
K = (sys.argv + ['V'])[2]
if K == 'W': X0, X1, Z0, Z1, W, H = -4.8, 4.8, -3.2, 3.2, 288, 192; BOX = [(-3.7, 3.79, 0, .80, 2.135, 2.205), (-3.7, 3.79, 0, .80, -2.205, -2.135), (3.715, 3.785, 0, .80, -2.2, 2.2), (-3.80, -3.64, 0, 3.1, 2.09, 2.25), (-3.80, -3.64, 0, 3.1, -2.25, -2.09)]
if K == 'L': X0, X1, Z0, Z1, W, H = -2.5, 2.5, -2.5, 2.5, 160, 160; BOX = [(-1.15, 1.15, 0, 2.8, -1.2, 1.2)]
x, z = np.meshgrid(X0 + (np.arange(W) + .5) / W * (X1 - X0), Z0 + (np.arange(H) + .5) / H * (Z1 - Z0)); P = np.stack([x, np.full_like(x, .002), z], -1).reshape(-1, 3)
def hit(P, d): # does the ray from every point along d meet a box
    h = np.zeros(len(P), bool); i = 1 / np.where(np.abs(d) < 1e-6, 1e-6, d)
    for a, b, c, e, f, g in BOX: lo = (np.array([a, c, f]) - P) * i; hi = (np.array([b, e, g]) - P) * i; h |= np.maximum(np.minimum(lo, hi).max(1), 1e-4) < np.maximum(lo, hi).min(1)
    return h
N = 420; T = np.zeros(len(P)); S = 0
for k in range(N): r = np.sqrt((k + .5) / N); a = k * 2.39996323; d = np.array([r * np.cos(a), np.sqrt(1 - r * r), r * np.sin(a)]); w = .35 + .65 * d[1]; T += w * ~hit(P, d); S += w
T /= S; G = np.zeros(len(P))
for m in (-2.35, -1.23, -.11) if K == 'V' else (): # lit windows, and the boards over them
    for y0, y1, e, nx, ny in ((.86, 1.70, 1., 9, 7), (1.73, 1.835, .8, 9, 1)):
        for i in range(nx):
            for j in range(ny): q = np.array([m + .06 + .94 * (i + .5) / nx, y0 + (y1 - y0) * (j + .5) / ny, .452]); v = q - P; r2 = (v * v).sum(1); G += e * (.94 * (y1 - y0) / nx / ny) * np.clip(v[:, 1], 0, None) * np.clip(-v[:, 2], 0, None) / (np.pi * r2 * r2)
from PIL import ImageFilter
D = np.full(len(P), 9.); [np.minimum(D, np.hypot(np.maximum(np.maximum(b[0] - P[:, 0], P[:, 0] - b[1]), 0), np.maximum(np.maximum(b[4] - P[:, 2], P[:, 2] - b[5]), 0)), out=D) for b in BOX if b[2] < .05 and b[3] > .1]; T = T * (1 - .55 * np.exp(-D / .09)) # the dark line right at the foot
G /= max(1e-9, G.max()); ed = lambda a, b, v: np.clip((v - a) / (b - a), 0, 1); f = (ed(X0, X0 + .7, x) * ed(X1, X1 - .7, x) * ed(Z0, Z0 + .6, z) * ed(Z1, Z1 - .9, z)).reshape(-1); f = f * f * (3 - 2 * f) # dies away before the picture ends
if K == 'W': T = np.where((abs(P[:, 2]) < 2.13) & (P[:, 0] < 3.71) & (P[:, 0] > -3.9), 1, T) # the opening itself
im = np.zeros((H, W, 3), 'uint8'); im[..., 0] = np.round(255 * (1 - (1 - T) * f)).reshape(H, W); im[..., 1] = np.round(255 * np.sqrt(G * f)).reshape(H, W)
Image.fromarray(im).filter(ImageFilter.GaussianBlur(.8)).save(sys.argv[1], quality=90, method=6); print(T.min(), T.mean())
