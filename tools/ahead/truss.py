"""Marks the truss bridges of the Tokaido and Sanyo Shinkansen (list TRUSS in lineside.js) as bridges in track.json and gives them an even grade: the ground model
had pulled the line down towards the rivers.  python3 truss.py"""
import json, base64, re, os, numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + '/'; s = open(R + 'lineside.js', encoding='utf8').read(); m = re.search(r"const TRUSS = (\{.*?\});\n", s, re.S).group(1); T = json.loads(re.sub(r'(\w+):', r'"\1":', m))
J = json.load(open(R + 'track.json'))
for k, L in T.items():
    q = J['lines'][k]; z = np.frombuffer(base64.b64decode(q['z']), '<i2').copy(); t = np.frombuffer(base64.b64decode(q['t']), 'u1').copy(); S = np.arange(len(z)) * .025
    for c, l, _ in L:
        a, b = c - l / 2000, c + l / 2000; on = (S >= a - 1e-6) & (S < b); t[on] = 3; i0, i1 = np.searchsorted(S, a - .05), np.searchsorted(S, b + .05); old = z[i0:i1].copy(); z[i0:i1] = np.round(np.maximum(old, np.linspace(old[0], old[-1], i1 - i0))); print(k, c, l, 'raised by up to %.1f m' % ((z[i0:i1] - old).max() / 10), 'ends', old[0] / 10, old[-1] / 10)
        for e in (i0, i1): # no corner at the ends
            w = slice(max(0, e - 12), e + 12); v = z[max(0, e - 15):e + 15].astype(float); y = np.convolve(np.pad(v, 3, 'edge'), np.ones(7) / 7, 'valid'); z[max(0, e - 15):e + 15] = np.round(y)
    q['z'] = base64.b64encode(z.tobytes()).decode(); q['t'] = base64.b64encode(t.tobytes()).decode()
json.dump(J, open(R + 'track.json', 'w'), ensure_ascii=False, separators=(',', ':'))
