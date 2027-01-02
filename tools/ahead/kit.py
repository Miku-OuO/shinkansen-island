"""Takes the Tokaido portal (near and far shape) that build.py made out of ahead/line.bin and writes it on its own, for all the other stretches.  python3 kit.py"""
import gzip, json, os, numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + '/ahead/'; b = gzip.open(R + 'line.bin').read(); n = int(np.frombuffer(b[:4], '<u4')[0]); h = json.loads(b[4:4 + n]); S = {'f4': 4, 'i1': 1, 'u1': 1, 'u4': 4}; B = b''; tab = {}
for k, (t, o, c) in h['tab'].items():
    if k.startswith(('port', 'porf')) and not k.startswith('ports') and k[-1] != 'U': B += b'\0' * (-len(B) % 4); tab[k] = [t, len(B), c]; B += b[4 + n + o:4 + n + o + c * S[t]]
j = json.dumps(dict(tab=tab), separators=(',', ':')).encode(); j += b' ' * (-(len(j) + 4) % 4); z = gzip.compress(np.uint32(len(j)).tobytes() + j + B, 9, mtime=0); open(R + 'kit.bin', 'wb').write(z); print(len(z) >> 10, 'KB', list(tab))
