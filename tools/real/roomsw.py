# second half of rooms.py: works out the light and writes rooms.bin, rooms.json, roomsE.webp
from PIL import Image; import time
NPZ = os.path.join(DIR, 'light_rooms.npz'); LI = {}; EW, EH = 1024, 512; ENV = np.zeros((EH, EW, 3), np.float32); SHADE = {}; ST_ = .08; MARG = .8
if not os.environ.get('ONLYWRITE'):
    LI = {k: np.zeros((len(P[k[0]]['O'][k[1]]['p']), 3), np.float32) for k in OB}; SC.render.bake.use_pass_direct = True; SC.render.bake.use_pass_indirect = True; SC.render.bake.use_pass_color = False; SC.cycles.use_denoising = False
    CAMD = bpy.data.cameras.new('pan'); CAMD.type = 'PANO'
    try: CAMD.panorama_type = 'EQUIRECTANGULAR'
    except Exception: CAMD.cycles.panorama_type = 'EQUIRECTANGULAR'
    CAM = bpy.data.objects.new('pan', CAMD); CAM.location = B3((-.2, 1.6, 3.75)); CAM.rotation_euler = (math.pi / 2, 0, 0); SC.collection.objects.link(CAM); SC.camera = CAM
    for k in (1, 2):
        only(k); t = time.time(); SC.cycles.samples = 24 if FAST else 300; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in OB.values()]; bpy.context.view_layer.objects.active = next(iter(OB.values())); bpy.ops.object.bake(type='DIFFUSE', target='VERTEX_COLORS')
        for q, o in OB.items(): a = np.zeros(len(o.data.vertices) * 4, np.float32); o.data.color_attributes['light'].data.foreach_get('color', a); LI[q][:, k] = a.reshape(-1, 4)[:, :3].mean(1)
        t1 = time.time(); [setattr(o, 'visible_camera', True) for L_ in LO.values() for o in L_]; SC.cycles.samples = 24 if FAST else 140; SC.cycles.use_denoising = True; SC.render.resolution_x, SC.render.resolution_y = EW, EH; SC.render.image_settings.file_format = 'OPEN_EXR'; SC.render.image_settings.color_depth = '32'; SC.render.filepath = os.path.join(DIR, 'envr%d.exr' % k); bpy.ops.render.render(write_still=True); q = bpy.data.images.load(SC.render.filepath); a = np.zeros(EW * EH * 4, np.float32); q.pixels.foreach_get(a); ENV[..., k] = a.reshape(EH, EW, 4)[::-1, :, :3].mean(2); SC.cycles.use_denoising = False; print('light', k, 'shapes %.0f s, round %.0f s' % (t1 - t, time.time() - t1), flush=True)
    # how much of an even light from above each piece keeps from the floor round it
    [setattr(o, 'hide_render', True) for o in SC.objects]; BG.inputs[0].default_value = (1, 1, 1, 1); BG.inputs[1].default_value = 1; SC.cycles.samples = 16 if FAST else 96; t = time.time()
    for n in P:
        A = np.concatenate([o['p'] for o in P[n]['O'].values()]); x0, x1, z0, z1 = A[:, 0].min() - MARG, A[:, 0].max() + MARG, A[:, 2].min() - MARG, A[:, 2].max() + MARG; w_, h_ = math.ceil((x1 - x0) / ST_), math.ceil((z1 - z0) / ST_); f = plane('sh', x0, x0 + w_ * ST_, z0, z0 + h_ * ST_, 0, FLM); m = surf('shm' + n, None, (.5, .48, .44)); f.data.materials[0] = m; im = bpy.data.images.new('sh' + n, w_, h_, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; nd = m.node_tree.nodes.new('ShaderNodeTexImage'); nd.image = im; m.node_tree.nodes.active = nd; tmp = []
        for k in ('stall', 'prox'):
            if (n, k) in OB: o = bpy.data.objects.new('t', OB[n, k].data); SC.collection.objects.link(o); tmp.append(o)
        select(f); bpy.ops.object.bake(type='DIFFUSE', target='IMAGE_TEXTURES'); a = np.zeros(w_ * h_ * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h_, w_, 4)[..., :3].mean(2); SHADE[n] = (np.array((x0, z0)), a); [bpy.data.objects.remove(o) for o in tmp + [f]]
    print('floor %.0f s' % (time.time() - t), flush=True)
    np.savez(NPZ, ENV=ENV, **{'%s|%s' % q: v for q, v in LI.items()}, **{'sh|' + n: v[1] for n, v in SHADE.items()}, **{'so|' + n: v[0] for n, v in SHADE.items()})
Q = np.load(NPZ); ENV = Q['ENV']; LI = {tuple(k.split('|')): Q[k] for k in Q.files if '|' in k and k[:3] not in ('sh|', 'so|')}
CAP = [1e-3] + [float(max(1e-3, np.percentile(np.concatenate([v[:, k] for v in LI.values()]), 99.6))) for k in (1, 2)]; print('brightest', [round(c, 2) for c in CAP], 'median', [round(float(np.median(np.concatenate([v[:, k] for v in LI.values()]))), 3) for k in (1, 2)])
enc = lambda v: np.sqrt(np.clip(v / np.array(CAP, np.float32), 0, 1)); EC = 6.; e = np.sqrt(np.clip(ENV / EC, 0, 1)); Image.fromarray((e * 255).round().astype('uint8')).save(os.path.join(DIR, 'roomsE.webp'), quality=94, method=6)
blob = bytearray(); META = dict(cap=CAP, envcap=EC, steel=K.trim['steel'][:2], box=BOX, step=ST_, sets=GS + 1, trim={k: K.trim[k][:2] for k in ('white', 'black', 'grey')}, pieces={})
def put(M, k, a):
    while len(blob) % 4: blob.append(0)
    M[k] = len(blob); blob.extend(a.tobytes())
def groups(I, S): o = np.argsort(S[I[:, 0]], kind='stable'); I = I[o]; s_ = S[I[:, 0]]; return I, [[int(np.argmax(s_ == g)) * 3, int((s_ == g).sum()) * 3, int(g)] for g in np.unique(s_)]
for n, v in P.items():
    M = META['pieces'][n] = dict(inst={})
    for k, A in v['O'].items():
        if k == 'prox' and v['inst'] and all(q['t'][0] in 'bf' for q in v['inst']): pass
        L = LI.get((n, k), np.zeros((len(A['p']), 3), np.float32)).copy(); I = A['i']; E_ = np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]); E_ = np.concatenate([E_, E_[:, ::-1]])
        for _ in range(3): # a point inside another part got no light and would draw a black smear: it takes some from its neighbours
            tot = L.sum(1); w_ = tot[E_[:, 1]]; mx = np.zeros(len(L)); np.maximum.at(mx, E_[:, 0], w_); bad = tot < .10 * mx; ok = ~bad[E_[:, 1]] & bad[E_[:, 0]]; s_ = np.zeros_like(L); k_ = np.zeros(len(L)); np.add.at(s_, E_[ok, 0], L[E_[ok, 1]]); np.add.at(k_, E_[ok, 0], 1); d = k_ > 0; L[d] = s_[d] / k_[d][:, None] * .5
        N = A['n'] / (np.linalg.norm(A['n'], axis=1, keepdims=True) + 1e-9)
        if k == 'stall': # the outer sides stood against the next shelf while the light was worked out; in the shop one of them may be the end of the row
            p_ = A['p']; xm = np.abs(p_[:, 0]).max(); zm = [p_[:, 2].min(), p_[:, 2].max()]; fr = (N[:, 2] > .9) & (p_[:, 2] > zm[1] - .25) & (L.sum(1) > 1e-4)
            if fr.any():
                for i in np.nonzero((np.abs(N[:, 0]) > .9) & (np.abs(p_[:, 0]) > xm - .04) | (N[:, 2] < -.9) & (p_[:, 2] < zm[0] + .04))[0]: j = fr & (np.abs(p_[:, 1] - p_[i, 1]) < .3); j = j if j.any() else fr; L[i] = np.maximum(L[i], np.median(L[j], 0) * (.62 if abs(N[i, 0]) > .9 else .4))
        m = dict(count=len(A['p'])); M[k] = m; pos = np.zeros((len(N), 4), np.int16); pos[:, :3] = np.clip(np.round(A['p'] / 4 * 32767), -32767, 32767); put(m, 'pos', pos); q8 = np.zeros((len(N), 4), np.int8); q8[:, :3] = np.round(N * 127); put(m, 'nor', q8); L8 = np.zeros((len(N), 4), np.uint8); L8[:, :3] = np.round(enc(L) * 255); L8[:, 3] = np.round(np.clip(A['e'], 0, 1) * 255); put(m, 'lit', L8); put(m, 'uv', A['u'].astype(np.float32))
        if k == 'prox': # only from afar: a bottle is a folded card, a dish its top
            F = []
            for q in v['inst']:
                b, r_, c_ = q['v']
                if q.get('row', 0) not in (0, 3): continue
                cs = [0, c_ // 2, c_ - 1] if q['t'][0] == 'b' else [0, c_ - 1]
                for a, c in zip(cs, cs[1:]): lo, hi = b, b + (r_ - 1) * c_; F += [(lo + a, lo + c, hi + c), (lo + a, hi + c, hi + a)]
            F = np.array(F); g0 = np.cross(A['p'][F[:, 1]] - A['p'][F[:, 0]], A['p'][F[:, 2]] - A['p'][F[:, 0]]); fl = (g0 * A['n'][F[:, 0]]).sum(1) < 0; F[fl] = F[fl][:, ::-1]; F, g = groups(F, A['s']); m['farn'] = len(F) * 3; m['farg'] = g; put(m, 'far', F.astype(np.uint16)); continue
        I, g = groups(I, A['s']); m['index'] = len(I) * 3; m['groups'] = g; put(m, 'idx', I.astype(np.uint16)); assert len(N) < 65536
        if len(A['f']) and n not in ('stool', 'ctab'): # their thin legs would fall apart
             F, g = groups(A['f'], A['s']); m['farn'] = len(F) * 3; m['farg'] = g; put(m, 'far', F.astype(np.uint16))
    # the goods laid many times over, as in write.py; the light at their four corners
    LS = {}; rnd = random.Random(4); dz = v['dz']; STRIP = [(DECK[j + 1][0] - .0165, DECK[j + 1][1] + DECK[j + 1][2] - .041 + dz) for j in range(3)]; L_ = LI.get((n, 'prox'))
    for q in v['inst']:
        b, r_, c_ = q['v']; g = L_[b:b + r_ * c_].reshape(r_, c_, 3); x, y, z = q['p']
        if q['t'][0] == 'b': h = c_ // 2; m_ = r_ // 2; C4 = [g[1:m_ + 1, :h + 1].mean((0, 1)), g[1:m_ + 1, h:].mean((0, 1)), g[m_:, :h + 1].mean((0, 1)), g[m_:, h:].mean((0, 1))]; row = (x, y, z, rnd.uniform(-.28, .28), 0, q['k'], *q['led'], q['st'], q['row'], q['top'], 0); LS.setdefault(('b_' if q['row'] in (0, 3) else 'r_') + q['t'][2:], []).append((row, C4))
        else: d_ = min(range(4), key=lambda j: abs(DECK[j][0] - y) if DECK[j][0] < y + .03 else 9); s_ = STRIP[d_] if d_ < 3 else (2.055, W - .143 + dz); row = (x, y, z, q['a'], q['tilt'], float(q['top']), *s_, *[(c / 255) ** 2.2 for c in q['wall']], 0); LS.setdefault(q['t'], []).append((row, [g[0, 0], g[0, -1], g[-1, 0], g[-1, -1]]))
    for t, l in LS.items(): m = dict(n=len(l)); put(m, 'a', np.array([r for r, _ in l], np.float32)); q8 = np.zeros((len(l), 4, 4), np.uint8); q8[..., :3] = np.round(enc(np.array([c for _, c in l], np.float32)) * 255); put(m, 'l', q8); M['inst'][t] = m
    a = Q['sh|' + n]; a = a / (np.percentile(Q['sh|isle'], 99) if Q['sh|isle'].max() < .5 else 1); B_ = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]]); a = np.clip(a / max(.5, np.percentile(B_, 70)), 0, 1); jj, ii = np.mgrid[0:a.shape[0], 0:a.shape[1]]; ed = np.minimum(np.minimum(jj, a.shape[0] - 1 - jj), np.minimum(ii, a.shape[1] - 1 - ii)) / 6.; a = 1 - (1 - a) * np.clip(ed, 0, 1); o = Q['so|' + n]; m = M['shade'] = dict(x=float(o[0]), z=float(o[1]), w=a.shape[1], h=a.shape[0]); put(m, 'a', np.round(np.clip(a, 0, 1) * 255).astype(np.uint8))
print('floor beside a table', np.round(np.percentile(Q['sh|isle'], (1, 20, 50, 80, 99)), 2))
open(os.path.join(DIR, 'rooms.bin'), 'wb').write(blob); json.dump(META, open(os.path.join(DIR, 'rooms.json'), 'w')); print({f: os.path.getsize(os.path.join(DIR, f)) // 1024 for f in ('rooms.bin', 'rooms.json', 'roomsE.webp')}, 'kB')
