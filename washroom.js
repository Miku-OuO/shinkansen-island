// Washrooms on the trains: one alcove per basin with a real hollow basin, taps, lights and mirror, its curtain, and the running water.
// Real ones looked at, one look per series: Tokaido N700S and Kamome (white one-piece basin bulging out at the front, glass shelf, two light tubes in the mirror,
// pleated curtain), N700-7000 (the same basin, rows of small lights, checked curtain), 500 (dark stone counter, soap bottle, bin, violet curtain), 800 (cherry counter,
// lattice lights, and no curtain but a noren of rush cords), E5 / E6 / E7 (square basin under a ledge with soap, water and warm air, curtain per series).
// The E8 curtain colour comes from a written description. Sizes are estimates.
import * as T from 'https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js';
const PI = Math.PI, lerp = (a, b, k) => a + (b - a) * k, cl = v => Math.max(0, Math.min(1, v));
const M4 = (x, y, z, rx = 0, ry = 0, rz = 0, sx = 1, sy = 1, sz = 1) => new T.Matrix4().compose(new T.Vector3(x, y, z), new T.Quaternion().setFromEuler(new T.Euler(rx, ry, rz)), new T.Vector3(sx, sy, sz));
const BX = new T.BoxGeometry(1, 1, 1), CY = new T.CylinderGeometry(1, 1, 1, 18), PILL = new T.CapsuleGeometry(1, 10, 4, 12), TILE = new T.PlaneGeometry(1, 1), BALL = new T.SphereGeometry(1, 16, 10);

// ---------- one look per series ----------
const N7 = { kind: 'n7', ht: .8, dc: .4, bulge: .075, bw: .25, cz: .27, hw: .195, hf: .18, hb: .125, nf: 2, nb: 4.5, wall: 0xf1ede6, pillar: 0x9c7350, counter: 0xf4f1ea, cab: 0xf1ede4, plinth: 0x202427, light: 'tube', cloth: 'green', pleat: 1 };
const ES = { kind: 'e', ht: .8, dc: .44, bulge: 0, bw: .2, cz: .275, hw: .2, hf: .13, hb: .125, nf: 7, nb: 7, wall: 0xf0ebe2, grain: 1, counter: 0xf5f4f0, ledge: 0xf5f4f0, cab: 0x2c2725, plinth: 0x1d1b1a, light: 'column', cloth: 'cream' };
const LOOK = {
  N700S: N7, N700A: N7, N700KM: { ...N7, cloth: 'leaf' }, N700K: { ...N7, light: 'bars', cloth: 'check', cup: 1, pillar: 0x7a4a2c },
  500: { kind: 's5', ht: .8, dc: .43, bulge: .035, bw: 9, cz: .245, hw: .19, hf: .125, hb: .115, nf: 2.2, nb: 2.2, wall: 0xe4e1cf, counter: 0x3a3c41, cab: 0xc9c6b6, plinth: 0x24262b, light: 'cells', cloth: 'violet', side: 1 },
  800: { kind: 's8', ht: .8, dc: .43, bulge: .03, bw: 9, cz: .25, hw: .185, hf: .14, hb: .125, nf: 2, nb: 2, wall: 0xf4f2ec, counter: 0x9c6640, bowl: 0xf8f7f3, cab: 0xf1efe8, plinth: 0x2a2320, light: 'lattice', noren: 1 },
  E5: { ...ES, wall: 0xe9dcc6 }, E7: { ...ES, cloth: 'brown', pleat: 1 }, E6: { ...ES, wall: 0xe6dcc8, ledge: 0xb4b8bc, steel: 1, cloth: 'grey' }, E8: { ...ES, wall: 0xe6dcc8, cloth: 'wine' } };
export const washLook = key => LOOK[{ H5: 'E5', E2: 'E5', W7: 'E7', E3: 'E6' }[key] || key] || LOOK.E5;

// ---------- shapes ----------
// a net of points: rows[i][j] = [x, y, z, shade]; closed joins the end of each row to its start; flat gives every strip its own normals
function net(rows, { closed = false, flip = false, flat = false } = {}) { const P = [], S = [], I = [], n = rows[0].length;
  const strip = (R, o) => { for (const r of R) for (const q of r) { P.push(q[0], q[1], q[2]); S.push(q[3] ?? 1); } for (let i = 0; i < R.length - 1; i++) for (let j = 0; j < (closed ? n : n - 1); j++) { const a = o + i * n + j, b = o + i * n + (j + 1) % n, c = a + n, d = b + n; flip ? I.push(a, b, c, b, d, c) : I.push(a, c, b, b, c, d); } };
  if (flat) for (let i = 0; i < rows.length - 1; i++) strip([rows[i], rows[i + 1]], P.length / 3); else strip(rows, 0);
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('shade', new T.Float32BufferAttribute(S, 1)); g.setIndex(I); g.computeVertexNormals(); return g; }
const push = (g, d) => { const q = g.clone(), p = q.attributes.position, n = q.attributes.normal; for (let i = 0; i < p.count; i++) p.setXYZ(i, p.getX(i) + n.getX(i) * d, p.getY(i) + n.getY(i) * d, p.getZ(i) + n.getZ(i) * d); return q; };
// parts [geometry, colour, matrix] to one mesh with colours; "shade" darkens the hollow parts a little, as light does in a basin
export function bake(parts, M = null) { const P = [], N = [], C = [], I = [], v = new T.Vector3(), cc = new T.Color(), mm = new T.Matrix4(), nm = new T.Matrix3();
  for (const [g, col, m] of parts) { const o = P.length / 3, p = g.attributes.position, n = g.attributes.normal, s = g.attributes.shade; cc.set(col); mm.copy(m); if (M) mm.premultiply(M); nm.getNormalMatrix(mm);
    for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(mm); P.push(v.x, v.y, v.z); v.fromBufferAttribute(n, i).applyMatrix3(nm).normalize(); N.push(v.x, v.y, v.z); const k = s ? s.getX(i) : 1; C.push(cc.r * k, cc.g * k, cc.b * k); }
    if (g.index) for (let i = 0; i < g.index.count; i++) I.push(g.index.getX(i) + o); else for (let i = 0; i < p.count; i++) I.push(i + o); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(N, 3)); g.setAttribute('color', new T.Float32BufferAttribute(C, 3)); g.setIndex(I); return g; }

// the basin: a counter with a hole in it and a bowl that goes down to the drain. Seen from the person: x right, y up, z out from the back wall
const NA = 72, PROF = {
  soft: [[1, 0, 0, 1], [.985, .003, 0, 1], [.965, .012, 0, .98], [.93, .035, .05, .95], [.86, .065, .15, .92], [.74, .09, .35, .9], [.55, .106, .6, .89], [.32, .115, .9, .88], [.1, .119, 1, .8]],
  square: [[1, 0, 0, 1], [.988, .003, 0, 1], [.978, .012, 0, .97], [.962, .05, 0, .92], [.94, .078, .02, .89], [.88, .093, .08, .9], [.7, .101, .25, .93], [.4, .11, .7, .92], [.11, .119, 1, .82]],
  rimmed: [[1.07, 0, 0, 1], [1.055, -.008, 0, 1], [1.02, -.01, 0, 1], [.985, -.002, 0, .99], [.95, .02, 0, .96], [.88, .055, .1, .92], [.75, .088, .3, .9], [.55, .106, .6, .89], [.3, .116, .9, .88], [.1, .119, 1, .8]] };
const profOf = s => PROF[s.kind === 'e' ? 'square' : s.kind === 's8' ? 'rimmed' : 'soft'];
function rimAt(s, hw, a, k, mix) { const sx = Math.sin(a), sz = Math.cos(a), hd = (sz >= 0 ? s.hf : s.hb) * k, n = lerp(sz >= 0 ? s.nf : s.nb, 2, mix), r = 1 / Math.pow(Math.pow(Math.abs(sx) / (hw * k), n) + Math.pow(Math.abs(sz) / hd, n), 1 / n); return [sx * r, sz * r]; }
export function basin(s, W, ht = s.ht) { const hw = Math.min(s.hw, W / 2 - .075), prof = profOf(s), zf = x => s.dc + (Math.abs(x) < s.bw ? s.bulge * Math.cos(PI * x / 2 / Math.min(s.bw, W / 2)) ** 2 : 0), half = W / 2;
  const loops = prof.map(([k, d, mix, sh]) => { const r = []; for (let i = 0; i < NA; i++) { const [x, z] = rimAt(s, hw, i / NA * PI * 2, k, mix); r.push([x, ht - d, s.cz + z, sh]); } return r; });
  // where the line from the middle through each rim point leaves the counter
  const out = loops[0].map(([x, , z]) => { const dx = x, dz = z - s.cz; let t = Math.min(half / (Math.abs(dx) || 1e-9), dz < 0 ? s.cz / -dz : 1e9); if (dz > 0) { let lo = 0, hi = Math.min(t, 60); for (let i = 0; i < 24; i++) { const m = (lo + hi) / 2; s.cz + m * dz < zf(m * dx) ? lo = m : hi = m; } t = Math.min(t, lo); } return [dx * t, ht, s.cz + dz * t]; });
  for (const [cx, cz] of [[half, 0], [-half, 0], [half, zf(half)], [-half, zf(half)]]) { let b = 0, bd = 9; out.forEach((q, i) => { const d = Math.hypot(q[0] - cx, q[2] - cz); if (d < bd) { bd = d; b = i; } }); out[b] = [cx, ht, cz]; }
  const top = net([out, loops[0]], { closed: true, flip: true }), bowl = net(loops, { closed: true, flip: true });
  // the front of the counter, wrapping under the bulge
  const ah = s.kind === 'n7' ? .18 : s.kind === 'e' ? .075 : s.kind === 's5' ? .11 : .055, VR = s.kind === 'n7' ? [0, .04, .12, .3, .5, .7, .88, 1] : [0, .12, .5, 1], NX = 24, rows = VR.map(v => { const r = []; for (let i = 0; i <= NX; i++) { const x = lerp(-half, half, i / NX), b = zf(x) - s.dc, e = v === 0 ? 0 : .004; r.push([x, ht - ah * v, s.kind === 'n7' ? s.dc + b * (1 - v * v) - .035 * v * v + e : zf(x) + e, 1 - .12 * v]); } return r; });
  const apron = net(rows), under = s.kind === 'n7' ? null : net([rows[rows.length - 1].map(q => [q[0], q[1], q[2], .6]), rows[0].map(q => [q[0], ht - ah, 0, .5])]);
  const [dx, dz] = [0, s.cz]; return { top, bowl, apron, under, hw, zf, ah, drain: [dx, ht - .119, dz], depth: .119 }; }
// height of the bowl straight below a point (for where the water lands)
export function floorAt(g, x, z) { const p = g.attributes.position, I = g.index; let best = -1; for (let t = 0; t < I.count; t += 3) { const [a, b, c] = [I.getX(t), I.getX(t + 1), I.getX(t + 2)], ax = p.getX(a), az = p.getZ(a), bx = p.getX(b), bz = p.getZ(b), cx = p.getX(c), cz = p.getZ(c), d = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz); if (Math.abs(d) < 1e-12) continue;
    const u = ((bz - cz) * (x - cx) + (cx - bx) * (z - cz)) / d, v = ((cz - az) * (x - cx) + (ax - cx) * (z - cz)) / d, w = 1 - u - v; if (u >= -1e-4 && v >= -1e-4 && w >= -1e-4) best = Math.max(best, u * p.getY(a) + v * p.getY(b) + w * p.getY(c)); } return best; }

// ---------- one alcove ----------
// W: inside width, D: from the back wall to the passage side of the opening, H: ceiling. Returns parts by material; the caller places them in the car
export function alcove(key, W, D, H, { low = false } = {}) { const s = washLook(key), h = low ? s.ht - .05 : s.ht, w2 = W / 2, O = { look: s, W, wall: [], grain: [], lamps: [], chrome: [], ceramic: [], prints: [] };
  const id = new T.Matrix4(), box = (a, w, hh, d, col, x, y, z, rx = 0, ry = 0, rz = 0) => a.push([BX, col, M4(x, y, z, rx, ry, rz, w, hh, d)]), cyl = (a, r, len, col, x, y, z, rx = 0, rz = 0, r2 = r) => a.push([CY, col, M4(x, y, z, rx, 0, rz, r, len, r2)]);
  const print = (c, w, hh, m) => O.prints.push({ c, x: 0, y: 0, z: 0, w, h: hh, m }), wl = s.grain ? O.grain : O.wall, CR = 0xffffff;
  // walls: back, both sides (woodgrain pillar next to the passage on the N700 family), ceiling lamp, black plinth
  const dp = s.kind === 'n7' ? .3 : 0; box(wl, W + .02, H, .05, s.wall, 0, H / 2, -.025); for (const e of [-1, 1]) { box(wl, .05, H, D - .06 - dp, s.wall, e * (w2 + .025), H / 2, (D - .06 - dp) / 2); if (dp) box(O.grain, .05, H, dp, s.pillar, e * (w2 + .025), H / 2, D - .06 - dp / 2); }
  O.lamps.push([CY, 0xfff6e6, M4(0, H - .075, Math.min(.5, D * .5), 0, 0, 0, .06, .012, .06)]); cyl(O.chrome, .075, .01, 0xe8eaec, 0, H - .07, Math.min(.5, D * .5));
  // basin, front and what is under it
  const b = basin(s, W, h), bowlC = s.bowl || s.counter; O.b = b; const K = O.ceramic; K.push([b.top, s.counter, id], [b.bowl, bowlC, id], [b.apron, s.counter, id]); if (b.under) K.push([b.under, s.counter, id]);
  const fz = s.kind === 'n7' ? s.dc - .035 : s.dc - .018, fy = h - b.ah; const cabF = s.kind === 'n7' ? K : O.wall;
  if (s.kind === 's5') { box(O.wall, W, fy, .02, s.cab, 0, fy / 2, .05); box(O.wall, W, .02, .012, 0x9a988c, 0, fy * .55, .066); // open under the counter, a waste bin on the right
    const bx = w2 - .1; box(O.wall, .15, .36, .19, 0xc6c4b4, bx, fy - .22, .2, -.12); box(O.wall, .085, .13, .012, 0x17181a, bx, fy - .15, .3, -.12); print('bin', .034, .034, M4(bx + .02, h - .05, b.zf(bx) + .006)); }
  else { box(cabF, W, fy - .07, .02, s.cab, 0, (fy + .07) / 2, fz - .01); const dw = W - (s.kind === 'n7' ? .12 : .02), dh = fy - .07 - (s.kind === 'n7' ? .06 : .02), dy = .07 + dh / 2 + .012, sm = s.kind === 'e' ? 0x0e0d0c : 0xb9b3a7; // cabinet door: a thin seam, lock and finger pull
    for (const e of [-1, 1]) { box(O.wall, dw, .003, .002, sm, 0, dy + e * dh / 2, fz + .001); box(O.wall, .003, dh, .002, sm, e * dw / 2, dy, fz + .001); }
    if (s.kind === 'e') box(O.wall, .003, dh, .002, sm, 0, dy, fz + .001);
    const lx = s.kind === 'e' ? .06 : -dw / 2 + .05, ly = dy + dh / 2 - (s.kind === 'e' ? .09 : .05); cyl(O.chrome, .013, .008, 0xd9dcdf, lx, ly, fz + .003, PI / 2); box(O.wall, .022, .036, .004, s.kind === 'e' ? 0x9a9da1 : 0xcfc8b8, lx + .045, ly, fz + .002); box(O.wall, .014, .022, .004, 0x3a3733, lx + .045, ly - .004, fz + .0035); }
  box(O.wall, W, .07, .02, s.plinth, 0, .035, fz - .005); for (const e of [-1, 1]) box(O.wall, .008, .07, D - .06, s.plinth, e * (w2 - .004), .035, (D - .06) / 2);
  // drain: metal strainer, printed holes
  const [dx, dyy, dz] = b.drain; cyl(O.chrome, .023, .004, 0xdfe2e5, dx, dyy + .001, dz); print('drain', .038, .038, M4(dx, dyy + .0036, dz, -PI / 2));
  // tap, soap and the mirror wall
  const y0 = h, tapAt = (r, len, z0, up) => { cyl(O.chrome, r * 1.25, .012, CR, 0, y0 + .006, z0); cyl(O.chrome, r, .05, CR, 0, y0 + .03, z0); O.chrome.push([PILL, CR, M4(0, y0 + up, z0 + len * .42, PI / 2 + .12, 0, 0, r * .95, len / 12, r * .95)]); box(O.wall, r * .9, r * .5, .003, 0x1a1c1f, 0, y0 + up - .006, z0 + len * .92 + r * .55); return [0, y0 + up - r * 1.05, z0 + len * .84]; };
  const m0 = h + (s.kind === 'n7' ? .34 : s.kind === 'e' ? .19 : .06), m1 = Math.min(H - .28, 1.84), mw = s.kind === 'n7' ? Math.min(.7, W - .05) : s.kind === 'e' ? Math.min(.52, W - .16) : W - .03, my = (m0 + m1) / 2, mh = m1 - m0, mz = s.kind === 'e' ? .062 : .022;
  if (s.kind === 'n7') { O.spout = tapAt(.0165, .085, .09, .062); const sx = -Math.min(.165, w2 - .07); cyl(O.chrome, .0145, .085, CR, sx, y0 + .043, .1); cyl(O.chrome, .016, .008, CR, sx, y0 + .06, .1); cyl(O.chrome, .0048, .085, CR, sx + .034, y0 + .083, .125, .75, -1.25); // soap on the left
    box(O.grain, W, m0 - h - .17, .012, 0xe9e4da, 0, (h + .17 + m0) / 2, .006); // light wood band, then the wavy green glass shelf on two brackets
    const sy = h + .165, edge = x => .115 - .045 * Math.cos(PI * x / W) ** 2, xs = [...Array(17)].map((_, i) => lerp(-w2 + .012, w2 - .012, i / 16)); K.push([net([xs.map(x => [x, sy, 0]), xs.map(x => [x, sy, edge(x)])]), 0xa9c9bd, id], [net([xs.map(x => [x, sy, edge(x)]), xs.map(x => [x, sy - .009, edge(x)])]), 0x1f4c41, id], [net([xs.map(x => [x, sy - .009, edge(x)]), xs.map(x => [x, sy - .009, 0])]), 0x7fa396, id]);
    for (const e of [-1, 1]) box(O.chrome, .012, .022, .125, 0xc9ccd0, e * (w2 - .006), sy - .006, .06);
    if (s.cup) { const cx = w2 - .075; cyl(O.wall, .042, .1, 0x77777a, cx, y0 + .05, .13); cyl(O.wall, .034, .002, 0x101113, cx, y0 + .101, .13); O.chrome.push([new T.TorusGeometry(.039, .004, 6, 24), CR, M4(cx, y0 + .101, .13, PI / 2)]); } }
  else if (s.kind === 'e') { const X = [-w2, w2], pr = [[0, .15], [.055, .15], [.125, .088], [.119, .062], [.06, .046], [.05, 0]].map(([z, y]) => X.map(x => [x, y0 + y, z])), lg = net(pr, { flat: true }); (s.steel ? O.chrome : K).push([lg, s.steel ? 0xd4d7da : s.ledge, id]); // ledge with the three nozzles in a row
    const ny = y0 + .05, nz = .098; cyl(O.chrome, .0115, .035, CR, 0, ny, nz, .25); cyl(O.chrome, .009, .03, CR, -.09, ny + .002, nz, .25); box(O.wall, .06, .012, .03, 0x24262a, .095, ny + .004, nz, .25); O.spout = [0, ny - .016, nz + .004]; O.throw = .1;
    [['pSoap', -.09], ['pWater', 0], ['pAir', .095]].forEach(([c, x]) => print(c, .042, .042, M4(x, y0 + .1198, .0908, -.846))); print('nodrink', .07, .035, M4(Math.min(w2 - .05, .17), y0 + .1198, .0908, -.846)); }
  else if (s.kind === 's5') { O.spout = tapAt(.0125, .08, .075, .06); const sx = .12; cyl(O.chrome, .009, .07, CR, sx, y0 + .035, .1); O.chrome.push([PILL, CR, M4(sx - .012, y0 + .075, .112, PI / 2 - .4, 0, 0, .008, .005, .008)]); // soap: a clear bottle standing on its spout, green inside
    cyl(K, .021, .05, 0x4fc08a, sx - .01, y0 + .115, .1); cyl(K, .0212, .03, 0xcfe9dc, sx - .01, y0 + .155, .1); K.push([BALL, 0xd9efe4, M4(sx - .01, y0 + .17, .1, 0, 0, 0, .0212, .016, .0212)]); const kx = -Math.min(.24, w2 - .07); cyl(O.chrome, .024, .018, 0xe4e6e8, kx, y0 + .009, .24); cyl(O.chrome, .019, .022, CR, kx, y0 + .026, .24); cyl(K, .003, .002, 0xc8281e, kx, y0 + .037, .24); print('nodrink', .09, .045, M4(-.09, m0 + .03, .0245)); }
  else { O.spout = tapAt(.0165, .085, .085, .06); print('soapL', .1, .033, M4(-.11, m0 + .03, .0245)); print('nodrink', .085, .0425, M4(.05, m0 + .032, .0245)); const sx = -Math.min(.17, w2 - .07); cyl(O.chrome, .012, .055, CR, sx, m0 - .035, .055); cyl(O.chrome, .006, .03, CR, sx, m0 - .06, .075, .9); }
  // mirror with its lights: tubes, small bars, square cells, a lattice, or lit columns beside it
  O.mirror = { x: 0, y: my, z: mz, w: mw, h: mh }; const L = (g, col, x, y, w, hh, z = mz + .003) => O.lamps.push([g, col, M4(x, y, z, 0, 0, 0, w, hh, g === PILL ? .006 : 1)]), glow = 0xfffaf0;
  box(O.chrome, mw + .008, mh + .008, .012, 0xb9bdc2, 0, my, mz - .0075);
  if (s.light === 'tube') for (const e of [-1, 1]) L(PILL, glow, e * (mw / 2 - .085), my + .01, .019, Math.min(.42, mh * .72) / 12);
  else if (s.light === 'bars') for (const e of [-1, 1]) for (let i = 0; i < 15; i++) L(TILE, 0xfff1cf, e * (mw / 2 - .065), my + (i - 7) * mh / 16, .062, mh / 16 * .62);
  else if (s.light === 'cells') { for (const e of [-1, 1]) { const x = e * (mw / 2 - .07); box(O.chrome, .004, mh, .014, 0x9fb0a8, e * (mw / 2 - .14), my, mz); for (let i = 0; i < 14; i++) for (const c of [-1, 1]) L(TILE, 0xffffff, x + c * .0145, my + .02 + (i - 6.5) * .034, .024, .029); } }
  else if (s.light === 'lattice') for (const e of [-1, 1]) for (let i = 0; i < 16; i++) for (let c = 0; c < 4; c++) L(TILE, 0xfffbf0, e * (mw / 2 - .09) + (c - 1.5) * .028, my + .02 + (i - 7.5) * .029, .0195, .0205);
  else { box(O.wall, mw + .02, mh + .02, .05, 0xdedbd4, 0, my, .026); for (const e of [-1, 1]) { O.lamps.push([BX, 0xffffff, M4(e * (mw / 2 + .034), my, .04, 0, 0, 0, .04, mh, .036)]); box(O.chrome, .006, mh + .02, .05, 0xc4c8cc, e * (mw / 2 + .058), my, .038); } box(O.chrome, mw + .12, .01, .05, 0xc4c8cc, 0, m0 - .012, .038); box(O.chrome, mw + .12, .01, .05, 0xc4c8cc, 0, m1 + .012, .038); }
  // on the side walls: socket, "not for drinking", a coat hook
  const R = (c, w, hh, y, z) => print(c, w, hh, M4(w2 - .0015, y, z, 0, -PI / 2)), Lf = (c, w, hh, y, z) => print(c, w, hh, M4(-w2 + .0015, y, z, 0, PI / 2));
  if (s.kind === 'n7') Lf('nodrink', .12, .06, h + .12, .2); box(O.wall, .006, .055, .04, 0xf2efe6, w2 - .003, h + .2, .22); for (const e of [-1, 1]) box(O.wall, .002, .014, .003, 0x222426, w2 - .0065, h + .2, .22 + e * .007); R('ac100', .066, .025, h + .155, .22);
  const hz = Math.min(.5, D - .4); box(O.chrome, .008, .05, .02, CR, w2 - .004, 1.62, hz); O.chrome.push([PILL, CR, M4(w2 - .024, 1.605, hz, 0, 0, PI / 2 - .35, .005, .0035, .005)]);
  for (const a of [O.wall, O.grain]) for (const q of a) q[1] = new T.Color(q[1]).multiplyScalar(1.6); // the lights by the mirror make an alcove brighter than the passage
  O.throw = O.throw || .02; O.hit = floorAt(b.bowl, O.spout[0], O.spout[2] + O.throw); O.solid = b.zf(0); return O; }

// ---------- materials that read as polished metal and glazed ceramic without lights of their own ----------
const cv = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t; };
let MM = null;
export function washMats() { if (MM) return MM;
  const chrome = cv(128, 128, (g, w) => { const l = g.createLinearGradient(0, 0, 0, w); for (const [k, c] of [[0, '#ffffff'], [.2, '#e9edf0'], [.36, '#b4bcc3'], [.47, '#f6f8f9'], [.52, '#5d656d'], [.6, '#343a40'], [.74, '#8d959c'], [.9, '#d4d9dd'], [1, '#9aa1a7']]) l.addColorStop(k, c); g.fillStyle = l; g.fillRect(0, 0, w, w); const r = g.createLinearGradient(0, 0, w, 0); r.addColorStop(0, 'rgba(20,24,28,.55)'); r.addColorStop(.25, 'rgba(20,24,28,0)'); r.addColorStop(.38, 'rgba(255,255,255,.55)'); r.addColorStop(.5, 'rgba(255,255,255,0)'); r.addColorStop(.8, 'rgba(20,24,28,0)'); r.addColorStop(1, 'rgba(20,24,28,.5)'); g.fillStyle = r; g.fillRect(0, 0, w, w); });
  const ceramic = cv(128, 128, (g, w) => { const l = g.createLinearGradient(0, 0, 0, w); l.addColorStop(0, '#ffffff'); l.addColorStop(.45, '#efefee'); l.addColorStop(.75, '#cfd1d2'); l.addColorStop(1, '#a9acae'); g.fillStyle = l; g.fillRect(0, 0, w, w); for (const [x, y, r, a] of [[46, 34, 20, .95], [84, 30, 9, .6]]) { const q = g.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, `rgba(255,255,255,${a})`); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, w, w); } });
  return (MM = { chrome: new T.MeshMatcapMaterial({ matcap: chrome, vertexColors: true }), ceramic: new T.MeshMatcapMaterial({ matcap: ceramic, vertexColors: true }) }); }
export function washLit(l) { if (MM) { MM.chrome.color.setScalar(l); MM.ceramic.color.setScalar(l); } }

// ---------- curtains ----------
const CLOTH = {}; // [base, weave and pattern]
function clothTex(k) { if (CLOTH[k]) return CLOTH[k]; const S = 256, rnd = (i => () => { i = Math.imul(i ^ i >>> 15, 1 | i) + 0x6D2B79F5 | 0; return ((i ^ i >>> 14) >>> 0) / 4294967296; })(k.length * 911 + k.charCodeAt(0));
  const base = { green: '#6c7a6d', leaf: '#55564f', check: '#5b6068', violet: '#8c8bb8', cream: '#efe4d4', grey: '#e2ddd2', brown: '#54463f', wine: '#8e2b3c' }[k];
  const t = cv(S, S, g => { g.fillStyle = base; g.fillRect(0, 0, S, S); const line = (x, w, c) => { g.fillStyle = c; g.fillRect(x, 0, w, S); }, row = (y, h, c) => { g.fillStyle = c; g.fillRect(0, y, S, h); };
    if (k === 'cream') for (let x = 0; x < S; x += 16) { line(x, 5, 'rgba(196,150,138,.5)'); line(x + 9, 2, 'rgba(255,252,244,.6)'); }
    if (k === 'grey') for (let x = 0; x < S; x += 21.33) { line(x, 7, 'rgba(150,146,138,.5)'); line(x + 11, 2, 'rgba(255,255,250,.6)'); }
    if (k === 'violet') { for (let x = 0; x < S; x += 64) { line(x, 22, 'rgba(66,62,124,.45)'); line(x + 36, 5, 'rgba(206,150,190,.5)'); line(x + 50, 3, 'rgba(225,222,240,.4)'); } for (let y = 0; y < S; y += 64) { row(y, 20, 'rgba(66,62,124,.35)'); row(y + 38, 4, 'rgba(206,150,190,.45)'); } }
    if (k === 'check') for (let x = 0; x < S; x += 16) for (let y = 0; y < S; y += 16) if ((x + y) / 16 & 1) { g.fillStyle = 'rgba(150,154,162,.42)'; g.fillRect(x, y, 16, 16); }
    if (k === 'leaf') for (let x = 0; x < S; x += 64) for (let y = 0; y < S; y += 64) { if (rnd() < .22) continue; const r = 2.5 + rnd() * 4.5, n = 150 / r; g.fillStyle = rnd() < .5 ? '#a9a896' : '#87877a'; for (let i = 0; i < n; i++) { g.beginPath(); g.ellipse(x + 4 + rnd() * 56, y + 4 + rnd() * 56, r, r * (.55 + rnd() * .4), rnd() * 3, 0, 7); g.fill(); } }
    if (k === 'green' || k === 'brown' || k === 'wine') for (let x = 0; x < S; x += 8) line(x, 2, `rgba(${k === 'wine' ? '200,100,112' : k === 'brown' ? '140,118,102' : '160,176,158'},${.1 + rnd() * .14})`);
    for (let i = 0; i < S; i += 2) { row(i, 1, 'rgba(0,0,0,.05)'); line(i, 1, 'rgba(255,255,255,.035)'); } });
  t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 4; return (CLOTH[k] = t); }
const CM = {}, NY = 5;
// the cloth hangs in folds: the same length of cloth on a shorter rail makes deeper ones. W: opening, y0..y1: hem and rail, side: the end it is pushed to
export function curtain(look, W, y0, y1, side = look.side || -1) { const pl = !!look.pleat, per = pl ? .1 : .165, cloth = W * (pl ? 1.3 : 1.45), n = Math.max(4, Math.round(cloth / per)), NX = n * (pl ? 6 : 12), g = new T.BufferGeometry(), N = (NX + 1) * (NY + 1), I = [];
  for (let j = 0; j < NY; j++) for (let i = 0; i < NX; i++) { const a = j * (NX + 1) + i, b = a + NX + 1; side < 0 ? I.push(a, b, a + 1, b, b + 1, a + 1) : I.push(a, a + 1, b, b, a + 1, b + 1); }
  const uv = new Float32Array(N * 2); for (let j = 0; j <= NY; j++) for (let i = 0; i <= NX; i++) { uv[(j * (NX + 1) + i) * 2] = i / NX * cloth * 2.2; uv[(j * (NX + 1) + i) * 2 + 1] = lerp(y1, y0, j / NY) * 2.2; }
  for (const k of ['position', 'normal', 'color']) g.setAttribute(k, new T.BufferAttribute(new Float32Array(N * 3), 3).setUsage(T.DynamicDrawUsage)); g.setAttribute('uv', new T.BufferAttribute(uv, 2)); g.setIndex(I);
  const m = new T.Mesh(g, CM[look.cloth] || (CM[look.cloth] = new T.MeshStandardMaterial({ map: clothTex(look.cloth), vertexColors: true, roughness: .95, side: T.DoubleSide }))); m.frustumCulled = false;
  const c = { m, W, side, n, cloth, w: 0, min: Math.min(W * .34, n * (pl ? .017 : .02)) }; c.set = o => pose(c, g, { NX, n, cloth, W, y0, y1, side, pl, w: lerp(c.min, W - .012, o) }); c.set(0); return c; }
function pose(c, g, { NX, n, cloth, W, y0, y1, side, pl, w }) { c.w = w; const P = g.attributes.position.array, N = g.attributes.normal.array, C = g.attributes.color.array, leg = cloth / n / 2, A = Math.sqrt(Math.max(0, leg * leg - (w / n / 2) ** 2)) / 2 * (pl ? 1 : .86), full = w / W, xs = [], zs = [];
  for (let j = 0; j <= NY; j++) { const v = j / NY, y = lerp(y1, y0, v), k = pl ? .92 + .12 * v : .72 + .42 * v; xs.length = zs.length = 0;
    for (let i = 0; i <= NX; i++) { const s = i / NX, ph = s * n + (pl ? 0 : .16 * Math.sin(s * 14 + 1) * Math.min(1, s * 8) * Math.min(1, (1 - s) * 8)), f = ph - Math.floor(ph); // sharp pressed pleats, or soft uneven folds
      const z = (pl ? 1 - 4 * Math.abs(f - .5) : Math.sin(ph * PI * 2) + .18 * Math.sin(ph * PI * 4 + .6)) * A * k * (pl ? 1 : .8 + .28 * Math.sin(s * 23 + 2)), lean = pl ? 0 : Math.sin(ph * PI * 4) * w / n * .1 * (1 - full * .5); xs.push(side * (W / 2 - s * w - lean)); zs.push(z + (pl ? 0 : .008 * v * Math.sin(s * 9))); }
    for (let i = 0; i <= NX; i++) { const o = (j * (NX + 1) + i) * 3, a = Math.max(0, i - 1), b = Math.min(NX, i + 1), tz = zs[b] - zs[a], tx = xs[b] - xs[a], l = Math.hypot(tx, tz) || 1, nx = side * tz / l, nz = Math.abs(tx) / l; const sh = .4 + .6 * nz + .1 * Math.sign(zs[i]) * Math.min(1, Math.abs(zs[i]) / .02);
      P[o] = xs[i]; P[o + 1] = y; P[o + 2] = zs[i]; N[o] = nx; N[o + 1] = .05; N[o + 2] = nz; C[o] = C[o + 1] = C[o + 2] = Math.max(.35, Math.min(1.05, sh)); } }
  for (const k of ['position', 'normal', 'color']) g.attributes[k].needsUpdate = true; }
// 800: cords of twisted rush from Yatsushiro hang in the opening, longer toward one side; they part when you walk through
let NMAT = null; const NU = { p: { value: new T.Vector3(0, 0, 99) }, t: { value: 0 } };
export function noren(W, y1) { const n = Math.round(W / .0118), P = [], N = [], U = [], C = [], A = [], I = [], SEG = 9, SD = 5;
  for (let k = 0; k < n; k++) { const s = (k + .5) / n, x = lerp(-W / 2, W / 2, s), y0 = .5 + .2 * Math.pow(s, 1.7) + .025 * Math.sin(k * 7.1), r = .0062, tone = .84 + .16 * Math.abs(Math.sin(k * 12.9)), z0 = .004 * Math.sin(k * 4.3);
    for (let j = 0; j <= SEG; j++) { const v = j / SEG, y = lerp(y1, y0, v); for (let i = 0; i <= SD; i++) { const a = i / SD * PI * 2, o = P.length / 3; P.push(x + Math.cos(a) * r, y, z0 + Math.sin(a) * r); N.push(Math.cos(a), 0, Math.sin(a)); U.push(i / SD, y * 14); C.push(tone, tone, tone); A.push(x, v); if (j < SEG && i < SD) I.push(o, o + SD + 1, o + 1, o + 1, o + SD + 1, o + SD + 2); } } }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(U, 2)); g.setAttribute('color', new T.Float32BufferAttribute(C, 3)); g.setAttribute('cord', new T.Float32BufferAttribute(A, 2)); g.setIndex(I);
  if (!NMAT) { const t = cv(32, 32, (q, w) => { q.fillStyle = '#c9ad7a'; q.fillRect(0, 0, w, w); q.lineWidth = 5; for (let k = -w; k < w * 2; k += 16) { q.strokeStyle = '#8d7043'; q.beginPath(); q.moveTo(k, 0); q.lineTo(k + w, w); q.stroke(); q.strokeStyle = 'rgba(240,220,170,.7)'; q.lineWidth = 2; q.beginPath(); q.moveTo(k + 8, 0); q.lineTo(k + 8 + w, w); q.stroke(); q.lineWidth = 5; } }); t.wrapS = t.wrapT = T.RepeatWrapping;
    NMAT = new T.MeshStandardMaterial({ map: t, vertexColors: true, roughness: .95, side: T.DoubleSide }); NMAT.onBeforeCompile = s => { s.uniforms.uP = NU.p; s.uniforms.uT = NU.t; s.vertexShader = 'attribute vec2 cord; uniform vec3 uP; uniform float uT;\n' + s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
      { float hang = smoothstep(0., .35, cord.y), dx = cord.x - uP.x, near = exp(-dx * dx / .05) * (1. - smoothstep(.08, .36, abs(uP.z))); // someone in the opening: the cords slide aside and swing with them
        transformed.x += (dx < 0. ? -1. : 1.) * near * hang * .2; transformed.z += near * hang * .09 * (uP.z > 0. ? -1. : 1.) + sin(uT * 1.7 + cord.x * 9.) * .004 * cord.y; }`); }; }
  const m = new T.Mesh(g, NMAT); m.frustumCulled = false; return m; }
export function norenStep(p, t) { NU.p.value.copy(p); NU.t.value = t; }

// ---------- running water ----------
const hr = v => { const s = Math.sin(v * 127.1) * 43758.5453; return s - Math.floor(s); };
const VS = `varying vec2 q; varying vec3 P, N, l; void main(){ q = uv; l = position; vec4 w = modelMatrix * vec4(position, 1.); P = w.xyz; N = normalize(mat3(modelMatrix) * normal); gl_Position = projectionMatrix * viewMatrix * w; }`;
const HEAD = `varying vec2 q; varying vec3 P, N, l; uniform float t, to, ph, lit; uniform vec3 I, D, lamp, tint;
float h1(vec2 p){ vec3 a = fract(vec3(p.xyx) * .1031); a += dot(a, a.yzx + 33.33); return fract((a.x + a.y) * a.z); }
float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h1(i), h1(i + vec2(1., 0.)), f.x), mix(h1(i + vec2(0., 1.)), h1(i + vec2(1., 1.)), f.x), f.y); }
float sat(float v){ return clamp(v, 0., 1.); }
vec3 bump(vec3 n, float h, float k){ vec3 dx = dFdx(P), dy = dFdy(P); float a = dFdx(h), b = dFdy(h); vec3 r1 = cross(dy, n), r2 = cross(n, dx); float det = dot(dx, r1); return normalize(abs(det) * n - k * sign(det) * (a * r1 + b * r2)); }
float glint(vec3 n, vec3 V, float s){ vec3 L = normalize(lamp - P); return pow(max(0., dot(reflect(-V, n), L)), s); }
`;
// the jet: a clear rod with a wavering surface that lets the basin show through and carries bright and dark lines at its edges
const FJ = HEAD + `void main(){ float v = q.y; if (v > t / .11 || v < to / .09) discard; vec3 V = normalize(cameraPosition - P); float a = vn(vec2(q.x * 9., v * 5. - ph * 5.)), b = vn(vec2(q.x * 17., v * 13. - ph * 9.)); vec3 n = bump(normalize(N), a * .6 + b * .4, .0016 * (.4 + v));
  float f = max(0., dot(n, V)), rimL = pow(1. - f, 2.2), s = glint(n, V, 26.); vec3 c = mix(tint, vec3(1.), sat(rimL * .5 + a * a * .35)) * lit; float dark = smoothstep(.25, .5, f) * (1. - smoothstep(.5, .8, f)); c *= 1. - .42 * dark; gl_FragColor = vec4(c + s * lit, sat(.34 + .5 * rimL + .34 * dark + .3 * a * a + s));
  #include <colorspace_fragment>
}`;
// where it lands: a smooth sheet spreading from the jet to a ring where it piles up, then a stream along the bottom to the drain
const FF = HEAD + `void main(){ vec3 n0 = normalize(N), V = normalize(cameraPosition - P); vec2 a = l.xz - I.xz, b = D.xz - I.xz; float L = max(length(b), .002); vec2 e = b / L; float s = dot(a, e), w = a.x * e.y - a.y * e.x, d = length(a), an = atan(a.y, a.x), dr = length(l.xz - D.xz);
  float wob = vn(vec2(an * 2.6 + 9., ph * .9)) * .6 + vn(vec2(an * 6. + 40., ph * 2.1)) * .4, run = 1. - exp(-t * 7.), die = sat(to / .22), R = .062 * run * (1. - die) * (.82 + .36 * wob);
  float sheet = 1. - smoothstep(R * .86, R + .001, d), ring = smoothstep(R * .55, R * .93, d) * sheet;
  float g1 = vn(vec2(w * 90. + 7., s * 34. - ph * 3.4)), g2 = vn(vec2(w * 190., s * 70. - ph * 6.)), wd = mix(.044, .026, sat(s / L)) * (.8 + .45 * g1), gone = sat((to - .15) / 1.5);
  float stream = (1. - smoothstep(wd * .6, wd, abs(w))) * smoothstep(-.03, .01, s) * (1. - smoothstep(L * .98, L * 1.1, s)) * smoothstep(s / L - .3, s / L + .02, (t - .1) * 3.2) * (1. - smoothstep(.15, .95, gone + .35 * (g1 - .5)));
  float pool = (1. - smoothstep(.02, .034 + .012 * g1, dr)) * smoothstep(.25, .55, t) * (1. - smoothstep(.55, 1., gone)), wet = (1. - smoothstep(R * 1.3, R * 1.3 + .03, d)) * run * .1 * (1. - gone);
  float rip = sin(d * 420. - ph * 26.) * exp(-d * 24.) * sheet * .35, swirl = sin(atan(l.z - D.z, l.x - D.x) * 2. + dr * 260. + ph * 9.) * pool * .4, h = rip + ring * .55 + stream * (g1 * .6 + g2 * .3) + swirl; float cover = max(max(sheet * .55, stream), max(pool, 0.)); vec3 n = bump(n0, h, .0075);
  float foam = ring * smoothstep(.45, .8, vn(vec2(an * 9., d * 300. - ph * 4.))) * .8 + smoothstep(.74, .95, g2) * stream * .35 + pool * smoothstep(.6, .9, g1) * .35, sl = dot(n - n0, vec3(.4, .5, .35)), sp = glint(n, V, 60.) * cover, fr = pow(1. - max(0., dot(n, V)), 3.) * cover;
  float al = cover * (.24 + .62 * foam + .75 * min(abs(sl), .6) + .16 * ring) + wet; vec3 c = mix(tint, vec3(1.), sat(foam + max(0., sl) * 1.6)) * (1. + min(0., sl) * 1.3) * lit; float A = sat(al + sp * .9 + fr * .22); if (A < .004) discard; gl_FragColor = vec4((c * al + vec3(1.05) * lit * (sp * .9 + fr * .22)) / max(al + sp * .9 + fr * .22, .001), A);
  #include <colorspace_fragment>
}`;
let WM = null; const wmat = k => { WM = WM || [FJ, FF].map(f => new T.ShaderMaterial({ vertexShader: VS, fragmentShader: f, transparent: true, depthWrite: false, side: T.DoubleSide, extensions: { derivatives: true }, uniforms: { t: { value: 0 }, to: { value: 0 }, ph: { value: 0 }, lit: { value: 1 }, I: { value: new T.Vector3() }, D: { value: new T.Vector3() }, lamp: { value: new T.Vector3() }, tint: { value: new T.Color(0x6f9bb0) } } })); return WM[k].clone(); };
// q: { spout, hit, b (basin), m (place in the car), dark } from alcove(); the meshes are made the first time you stand there
const ND = 22; let DPM = null; // small drops thrown up where the jet lands
export function tapWater(g, q) { const [x, y, z] = q.spout, z1 = z + (q.fwd || .02), y1 = q.hit, P = [], N = [], U = [], I = [], SA = 10, SV = 14;
  for (let j = 0; j <= SV; j++) { const v = j / SV, yy = lerp(y, y1 + .001, v), zz = lerp(z, z1, Math.sqrt(v)), r = lerp(.0092, .0070, Math.sqrt(v)) * (v > .93 ? 1 + (v - .93) * 9 : 1); for (let i = 0; i <= SA; i++) { const a = i / SA * PI * 2; P.push(x + Math.cos(a) * r, yy, zz + Math.sin(a) * r); N.push(Math.cos(a), 0, Math.sin(a)); U.push(i / SA, v); } }
  for (let j = 0; j < SV; j++) for (let i = 0; i < SA; i++) { const a = j * (SA + 1) + i, b = a + SA + 1; I.push(a, a + 1, b, b, a + 1, b + 1); }
  const jet = new T.BufferGeometry(); jet.setAttribute('position', new T.Float32BufferAttribute(P, 3)); jet.setAttribute('normal', new T.Float32BufferAttribute(N, 3)); jet.setAttribute('uv', new T.Float32BufferAttribute(U, 2)); jet.setIndex(I);
  const film = push(q.b.bowl, .0014); if (!film.attributes.uv) film.setAttribute('uv', new T.BufferAttribute(new Float32Array(film.attributes.position.count * 2), 2));
  const dp = new T.Points(new T.BufferGeometry().setAttribute('position', new T.Float32BufferAttribute(new Float32Array(ND * 3), 3)), DPM || (DPM = new T.PointsMaterial({ color: 0xe9f6fc, size: .0075, transparent: true, opacity: .85, depthWrite: false }))); dp.matrixAutoUpdate = false; dp.matrix.copy(q.m); dp.frustumCulled = false; dp.visible = false; dp.renderOrder = 6; g.add(dp);
  const o = { on: false, t: 0, to: 0, ph: 0, live: false, dp, hit: [x, y1, z1], ms: [jet, film].map((geo, k) => { const m = new T.Mesh(geo, wmat(k)), u = m.material.uniforms; m.matrixAutoUpdate = false; m.matrix.copy(q.m); m.renderOrder = 5 - k; m.visible = false; u.I.value.set(x, y1, z1); u.D.value.set(...q.b.drain); u.lamp.value.set(x, 1.9, .25).applyMatrix4(q.m); if (q.dark) u.tint.value.set(0x9db4c0); g.add(m); return m; }) }; return o; }
export function tapStep(w, on, dt, lit) { if (on && !w.on) { w.t = 0; w.to = 0; w.live = true; } w.on = on; if (!w.live) return; w.t += dt; if (!on) w.to += dt; w.ph += dt * 2.4; if (w.to > 1.8) { w.live = false; for (const m of w.ms) m.visible = false; w.dp.visible = false; return; }
  w.dp.visible = w.t > .15 && w.to < .12; if (w.dp.visible) { const A = w.dp.geometry.attributes.position; for (let k = 0; k < ND; k++) { const u = w.t / .17 + k / ND * 1.7, n = Math.floor(u), f = (u - n) * .17, r1 = hr(k * 3.1 + n * 7.7), r2 = hr(k * 5.3 + n * 1.9), a = r1 * PI * 2, v = .1 + .22 * r2; A.setXYZ(k, w.hit[0] + Math.cos(a) * (.008 + v * f), w.hit[1] + .004 + (.35 + .4 * hr(n + k)) * f - 4.9 * f * f, w.hit[2] + Math.sin(a) * (.008 + v * f)); } A.needsUpdate = true; }
  w.ms.forEach((m, k) => { m.visible = k === 1 || w.to < .1; const u = m.material.uniforms; u.t.value = k ? Math.max(0, w.t - .1) : w.t; u.to.value = k ? Math.max(0, w.to - .08) : w.to; u.ph.value = w.ph; u.lit.value = lit; }); }

// ---------- mirror ----------
// A real reflection of the car, drawn only for the mirror you stand at and only when something in it has changed. The others show a plain silvery sheen.
const MVS = `uniform mat4 tm; varying vec4 r; varying vec2 q; void main(){ q = uv; r = tm * vec4(position, 1.); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }`;
const MFS = `uniform sampler2D map; uniform float on, lit; varying vec4 r; varying vec2 q; void main(){ gl_FragColor = vec4(mix(vec3(.12, .135, .145), vec3(.36, .385, .40), smoothstep(0., 1., q.y * .7 + q.x * .3)) * lit, 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  float e = min(min(q.x, 1. - q.x), min(q.y, 1. - q.y)); gl_FragColor.rgb = mix(mix(gl_FragColor.rgb, texture2DProj(map, r).rgb * vec3(.965, .98, .975), on), vec3(.9, .94, .93) * (.45 + .55 * lit), (1. - smoothstep(.004, .009, e)) * .5);
}`; // the picture is already in screen colours (see mirrorPass)
let MR = null; const mrInit = () => MR || (MR = { cam: (c => (c.layers.enable(5), c))(new T.PerspectiveCamera()) /* layer 5: your own head */, rt: null, act: null, key: '', t: 0, all: new Set(), geo: new T.PlaneGeometry(1, 1), v: [...Array(6)].map(() => new T.Vector3()), pl: new T.Plane(), cp: new T.Vector4(), q: new T.Vector4(), m: new T.Matrix4() });
export function mirror(q, M) { const R = mrInit(), m = new T.Mesh(R.geo, new T.ShaderMaterial({ vertexShader: MVS, fragmentShader: MFS, uniforms: { tm: { value: new T.Matrix4() }, map: { value: null }, on: { value: 0 }, lit: { value: 1 } } })); m.matrixAutoUpdate = false; m.matrix.copy(M).multiply(M4(q.x, q.y, q.z, 0, 0, 0, q.w, q.h, 1)); m.userData.asp = q.w / q.h; R.all.add(m); return m; }
// over: a second scene drawn on top with its own origin T (your body, at a station);
// m: the mirror to draw (null for none); key changes when something other than the view has moved in it; px: height of the picture
export function mirrorPass(renderer, scene, cam, m, { key = '', px = 512, lit = 1, hide = [], over = null } = {}) { const R = mrInit(); if (R.act && R.act !== m) { R.act.material.uniforms.on.value = 0; R.act = null; R.key = ''; } if (!m) return false;
  const u = m.material.uniforms; u.lit.value = lit; m.updateWorldMatrix(true, false); cam.updateMatrixWorld(); const [c, n, e, d, tg, up] = R.v; c.setFromMatrixPosition(m.matrixWorld); n.setFromMatrixColumn(m.matrixWorld, 2).normalize(); e.setFromMatrixPosition(cam.matrixWorld); if (d.copy(e).sub(c).dot(n) < .02) return false;
  const W = Math.max(64, Math.round(px * m.userData.asp)), k = key + '|' + px + '|' + cam.matrixWorld.elements.map(v => v.toFixed(4)).join() + cam.projectionMatrix.elements[0].toFixed(3); if (R.act === m && k === R.key) return false; R.key = k;
const lin = over ? over.type ?? null : null; if (!R.rt || R.rt.width !== W || R.rt.height !== px || R.lin !== lin) { if (R.rt) R.rt.dispose(); R.lin = lin; R.rt = new T.WebGLRenderTarget(W, px, lin == null ? {} : { type: lin }); if (lin == null) { R.rt.texture.colorSpace = T.SRGBColorSpace; R.rt.isXRRenderTarget = true; } /* over.type: this mirror is itself drawn into a picture that gets its tone later, so what is in it stays raw too */ } // drawn like the screen itself (same tone and colour space), so every material keeps its one shader instead of switching twice a frame
  // the eye behind the glass, and a near plane that lies in the glass so the wall behind it stays out
  const mc = R.cam, dist = d.dot(n); mc.position.copy(e).addScaledVector(n, -2 * dist); mc.up.set(0, 1, 0); tg.copy(c).sub(mc.position); // look straight through the middle, with a frustum that just holds the mirror
  const hw = m.matrixWorld.elements, X = up.set(hw[0], hw[1], hw[2]).length() / 2, Y = tg.set(hw[4], hw[5], hw[6]).length() / 2; const rx = new T.Vector3(hw[0], hw[1], hw[2]).normalize(), ry = new T.Vector3(hw[4], hw[5], hw[6]).normalize(), rel = new T.Vector3().copy(c).sub(mc.position), cx = -rel.dot(rx), cy = rel.dot(ry), nr = rel.dot(n);
  mc.matrixAutoUpdate = false; mc.matrix.makeBasis(rx.clone().negate(), ry, n.clone().negate()).setPosition(mc.position); mc.matrixWorld.copy(mc.matrix); mc.matrixWorldInverse.copy(mc.matrix).invert(); mc.projectionMatrix.makePerspective(cx - X, cx + X, cy + Y, cy - Y, nr, 40); mc.projectionMatrixInverse.copy(mc.projectionMatrix).invert(); mc.matrixWorldAutoUpdate = false;
  u.tm.value.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(mc.projectionMatrix).multiply(mc.matrixWorldInverse).multiply(m.matrixWorld);
  const vis = hide.map(o => o.visible); hide.forEach(o => o.visible = false); m.visible = false; const old = renderer.getRenderTarget(); renderer.setRenderTarget(R.rt); renderer.clear(); { const sm = renderer.shadowMap, au = sm.autoUpdate; if (over) sm.autoUpdate = false; renderer.render(scene, mc); if (over) { mc.matrixWorld.elements[12] -= over.T.x; mc.matrixWorld.elements[13] -= over.T.y; mc.matrixWorld.elements[14] -= over.T.z; mc.matrixWorldInverse.copy(mc.matrixWorld).invert(); renderer.render(over.scene, mc); } sm.autoUpdate = au; } renderer.setRenderTarget(old); m.visible = true; hide.forEach((o, i) => o.visible = vis[i]);
  u.map.value = R.rt.texture; u.on.value = 1; R.act = m; return true; }
