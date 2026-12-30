# run by build.py: ng_t.json, the lanes traffic drives along and the ways people walk. The streets are followed by hand (routes in the place's own json),
# their middle and width come from the real kerbs, the stops from the painted lines. How the lights change, who drives and who walks is made up.
hgt = lambda p, up_=0: round(float(hs(*p)) * 100 + (12.5 if up_ else 0)); pack = lambda p, up_=0: [round(v * 10) if z != 1 else v for q_ in p for z, v in enumerate((q_[0], hgt(q_, up_), q_[1]))]; dang = lambda a, b: (b - a + math.pi) % (2 * math.pi) - math.pi
def smooth(v, k): v = np.asarray(v, float); e = np.pad(v, (k, k), 'edge'); return np.convolve(e, np.hanning(2 * k + 3)[1:-1] / np.hanning(2 * k + 3)[1:-1].sum(), 'valid')
LN = []; RT = []
for R_ in E_['routes']:
    l = LineString(R_['pts']); S = np.arange(0, l.length, 3.); 
    for _ in range(2): # to the middle between the kerbs, where they can be seen on both sides
        o = []; hw = []
        for s in S: r, q = rays(l, s); g = 5 < r + q < 40 and min(r, q) > .5; o.append((r - q) / 2 if g else np.nan); hw.append((r + q) / 2 if g else np.nan)
        o, hw = np.array(o), np.array(hw); g = ~np.isnan(o); m = np.median(hw[g]); g &= (hw < m * 1.35) & (np.abs(o) < 11); o = np.interp(S, S[g], o[g]); hw = np.interp(S, S[g], hw[g]); o, hw = smooth(o, 7), smooth(hw, 9)
        l = LineString([seg(l, s, s + .01, k)[0] for s, k in zip(S, o)]); S = np.arange(0, l.length, 3.); hw = np.interp(S, np.linspace(0, l.length, len(hw)), hw)
    n_ = R_['lanes']; RT.append((l, R_['phase'])); print(R_['name'], round(l.length), 'm, half width', round(float(hw.min()), 1), round(float(hw.max()), 1), 'kerbs seen at', round(float(g.mean()), 2))
    for sg in (1, -1):
        for k in range(n_):
            p = [seg(l, s, s + .01, sg * max(1.7, (min(h, 3.3 * n_ + 1) - .5) * (k + .5) / n_))[0] for s, h in zip(S, hw)]; p = p if sg < 0 else p[::-1]; ln = LineString(p); st_ = []
            for (x, y), a_ in STP: # the painted stop lines this lane runs over the right way
                pt = Point(x, y); s = ln.project(pt); q_ = ln.interpolate(s); q2 = ln.interpolate(min(ln.length, s + 1)); h_ = math.atan2(q2.y - q_.y, q2.x - q_.x)
                if q_.distance(pt) < 11 and abs(dang(h_, a_)) < .6: st_.append(round(s - 1.2, 1))
            st_ = sorted(st_); st_ = [s for i, s in enumerate(st_) if i == len(st_) - 1 or st_[i + 1] - s > 26]; LN.append([pack(list(ln.simplify(.05).coords)), R_['phase'], [s for s in st_ if s > 8]])
WK_ = []; pv = prep(P.pave.buffer(.15)); walk_ = lambda p, k, up_=1: WK_.append([k, pack(p, up_)])
for (l, a, b, r, q, n, W, medn), (_, r_, q_, zeb) in zip(lanes, ZEB):
    if abs(l.centroid.y) > 235: continue
    for sg, half in ((1, r), (-1, q)):
        if W < 7: continue
        run = []
        for z in seg(l, 1, l.length - 1, sg * (half + 1.9), 3) + [None]:
            if z and pv.contains(Point(z)) and not bp.contains(Point(z)): run.append(z); continue
            if len(run) > 4 and LineString(run).length > 16: walk_(list(LineString(run).simplify(.15).coords), 0)
            run = []
    for s in zeb: # across the street while its own traffic waits
        if W < 7: continue
        w0, w1 = seg(l, s, s + .01, -q - .9)[0], seg(l, s, s + .01, r + .9)[0]; ph = [k for g, k in RT if g.intersects(LineString([w0, w1]))]
        if len(set(ph)) < 2: walk_([w0, seg(l, s, s + .01, -q + .3)[0], seg(l, s, s + .01, r - .3)[0], w1], 1 + (ph[0] if ph else rnd.randrange(2)), 0)
rp = random.Random(5); op_ = unary_union([sq, P.pave]); sq_ = prep(op_.buffer(.1)); tries = 0; cell = {}; bb = prep(P.bld.buffer(1)); nsq = 0 # and over the squares and wide pavements in front of the station
while tries < 40000 and nsq < 60:
    tries += 1; p = (rp.uniform(-140, 190), rp.uniform(-95, -28)) if rp.random() < .7 else (rp.uniform(-260, 260), rp.uniform(-120, 230)); an = rp.uniform(0, 6.283); L_ = rp.uniform(8, 34); e = (p[0] + math.cos(an) * L_, p[1] + math.sin(an) * L_); ln = LineString([p, e]); c = (p[0] // 22, p[1] // 22)
    if cell.get(c, 0) < 4 and sq_.contains(ln) and not bb.intersects(ln) and not Y.intersects(ln): walk_([p, e], 0); nsq += 1; cell[c] = cell.get(c, 0) + 1
json.dump(dict(lanes=LN, walks=WK_), open(OUT + f'/{PK}_t.json', 'w'), separators=(',', ':')); print('lanes', [len(z[2]) for z in LN], 'walks', len(WK_), 'of them squares', nsq, 'crossings', sum(z[0] > 0 for z in WK_), os.path.getsize(OUT + f'/{PK}_t.json') >> 10, 'KB')
