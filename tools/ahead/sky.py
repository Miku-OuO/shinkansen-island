"""Real clouds for the sky: a photographed sky (Poly Haven, CC0) taken apart into how much cloud there is (r), how bright it is (g) and a soft copy (b, for haze).
python3 sky.py FILE.hdr OUT.webp   Upper half only, 2048 x 512: across = all the way round, 0 = towards the sun of the photo; down = from straight up to 2 degrees under the horizon."""
import sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
def hdr(f):
    b = open(f, 'rb').read(); i = b.index(b'\n\n') + 2; j = b.index(b'\n', i); H, W = [int(v) for v in b[i:j].split()[1::2]]; d = np.frombuffer(b, np.uint8, offset=j + 1); o = np.empty((H, W, 4), np.uint8); p = 0
    for y in range(H):
        p += 4
        for c in range(4):
            x = 0; L = o[y, :, c]
            while x < W:
                n = int(d[p]); p += 1
                if n > 128: n -= 128; L[x:x + n] = d[p]; p += 1
                else: L[x:x + n] = d[p:p + n]; p += n
                x += n
    return o[..., :3].astype('f') * np.exp2(o[..., 3:].astype('f') - 136)
A = hdr(sys.argv[1]); H, W = A.shape[:2]; print(A.shape, A.max()); up = A[:int(H * (.5 + 2 / 180))]; L = up @ [.2126, .7152, .0722]
sy, sx = np.unravel_index(np.argmax(gaussian_filter(L, 3)), L.shape); print('sun at', sx / W * 360, 90 - sy / H * 180); up = np.roll(up, -sx, 1); L = np.roll(L, -sx, 1)
blue = (up[..., 2] - up[..., 0]) / np.maximum(up[..., 2], 1e-4) # clear sky is blue, cloud is grey
el = np.linspace(90, -2, up.shape[0])[:, None]; clear = np.percentile(blue, 88, axis=1)[:, None]; clear = gaussian_filter(clear, (30, 0)); cov = np.clip((clear * .97 - blue) / np.maximum(.06, clear * .72), 0, 1)
az = np.minimum(np.arange(W), W - np.arange(W)) / W * 360; ang = np.degrees(np.arccos(np.clip(np.sin(np.radians(el)) * np.sin(np.radians(90 - sy / H * 180)) + np.cos(np.radians(el)) * np.cos(np.radians(90 - sy / H * 180)) * np.cos(np.radians(az))[None], -1, 1)))
cov *= np.clip((ang - 5) / 10, 0, 1) # the glare round the sun is not cloud
base = np.percentile(L[(cov > .6) & (ang > 30)], 97); lum = np.clip(L / base, 0, 1.25) / 1.25; print('cover', cov.mean(), 'base', base)
def fit(a): im = Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8)); return im.resize((2048, 512), 3)
o = Image.merge('RGB', [fit(cov), fit(lum), fit(gaussian_filter(cov, (6, 24), mode=('nearest', 'wrap')))]); o.save(sys.argv[2], quality=88, method=6); o.save('/tmp/sky.png')
