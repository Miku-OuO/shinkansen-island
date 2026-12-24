// Everything in the cars that a passenger can move with a tap: tables on the seat backs, in the armrests and on the wall in front of the first row, reclining
// backs, pillows, legrests, footrests, reading lamps, middle armrests, whole rows that turn round, blinds and the flaps of the waste bins.
// Which series has what follows seat reviews and the operators' pages (README); where none said so the part stays fixed. Angles, speeds and reach are estimates.
// How it stays cheap: untouched rows are drawn together as before. A row somebody has touched leaves that group and becomes one mesh of its own, drawn from the
// same geometry: every corner knows its part, and the shader turns and shifts each part (one vec4 a part), so a moving row is still a single draw.
import * as T from 'https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js';
import { bagMat } from './interior.js?v=4';
const PI = Math.PI, cl = v => Math.max(0, Math.min(1, v)), sst = v => { v = cl(v); return v * v * (3 - 2 * v); }, NP = 27;
// arm: the middle armrests fold up; sink / slide: what the cushion does when you lean back; rec: how far the back leans (radians); pil: pillow goes up and down;
// near: the back table can be pulled closer; side: table in the armrest
const SPEC = { N700S: { arm: 1, sink: 1, rec: .19 }, KM: { sink: 1, rec: .19, side: 1 }, N700A: { arm: 1, rec: .17 }, N700Kr: { arm: 1, sink: 1, rec: .19 }, N700Kn: { arm: 1, sink: 1, rec: .17 }, 500: { arm: 1, rec: .17 }, 800: { side: 1, rec: .17, round: 1 },
  E5: { pil: 1, slide: 1, rec: .19 }, E6: { pil: 1, slide: 1, rec: .15 }, E8: { slide: 1, rec: .17 }, E7: { pil: 1, sink: 1, rec: .19 }, E2: { slide: 1, rec: .17 }, E3: { arm: 1, slide: 1, rec: .17 },
  N700Sg: { side: 1, near: 1, sink: 1, rec: .26, foot: 1 }, N700Ag: { side: 1, near: 1, sink: 1, rec: .26, foot: 1 }, N700Kg: { side: 1, near: 1, sink: 1, rec: .26, foot: 1, leg: 1, pil: 1 }, E5g: { side: 1, near: 1, sink: 1, rec: .28, leg: 1, pil: 1 }, E7g: { sink: 1, rec: .28, leg: 1, pil: 1 },
  E6g: { side: 1, near: 1, rec: .24, leg: 1, pil: 1 }, E8g: { side: 1, near: 1, rec: .24, leg: 1, pil: 1 }, E2g: { rec: .24, leg: 1, pil: 1 }, E3g: { side: 1, rec: .24, leg: 1 }, E5s: { side: 1, big: 1, rec: .42, leg: 1, pil: 1 }, E7s: { side: 1, big: 1, rec: .42, leg: 1, pil: 1 } };
export const specOf = L => SPEC[L.k2 || L.k] || { rec: .17 };
// ---------- parts that turn and shift in the shader ----------
// a part: [cos, sin, tx, ty] about the axis across the car; twice as long a cos/sin means "lit"
const about = (x, y, a) => { const c = Math.cos(a), s = Math.sin(a); return [c, s, x - c * x + s * y, y - s * x - c * y]; }, shift = (x, y) => [1, 0, x, y], ONE = [1, 0, 0, 0];
const mul = (A, B) => [A[0] * B[0] - A[1] * B[1], A[1] * B[0] + A[0] * B[1], A[0] * B[2] - A[1] * B[3] + A[2], A[1] * B[2] + A[0] * B[3] + A[3]];
export function partMat(kind) { const base = bagMat(kind), m = new T.MeshLambertMaterial({ vertexColors: true, map: base.map }), u = Array.from({ length: NP }, () => new T.Vector4(1, 0, 0, 0)); m.userData.u = u;
  m.onBeforeCompile = (s, r) => { base.onBeforeCompile(s, r); s.uniforms.uM = { value: u };
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nattribute float pt; uniform vec4 uM[${NP}]; varying float vLit;`).replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\nvec4 mq = uM[int(pt + .5)]; float ml = length(mq.xy); mq.xy /= ml; vLit = ml - 1.; objectNormal.xy = vec2(mq.x * objectNormal.x - mq.y * objectNormal.y, mq.y * objectNormal.x + mq.x * objectNormal.y);')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\ntransformed.xy = vec2(mq.x * transformed.x - mq.y * transformed.y, mq.y * transformed.x + mq.x * transformed.y) + mq.zw;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vLit;').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += diffuseColor.rgb * vLit * 1.6;'); };
  m.customProgramCacheKey = () => 'saloonparts'; return m; }
const setPart = (u, k, q, lit = 0) => { const s = lit ? 2 : 1; u[k].set(q[0] * s, q[1] * s, q[2], q[3]); };
// the box round every part at rest, to find what a finger is on
function boxes(geo) { if (geo.userData.bx) return geo.userData.bx; const p = geo.attributes.position, t = geo.attributes.pt, B = []; for (let i = 0; i < p.count; i++) { const k = t.getX(i), b = B[k] || (B[k] = [9, 9, 9, -9, -9, -9]), x = p.getX(i), y = p.getY(i), z = p.getZ(i); if (x < b[0]) b[0] = x; if (y < b[1]) b[1] = y; if (z < b[2]) b[2] = z; if (x > b[3]) b[3] = x; if (y > b[4]) b[4] = y; if (z > b[5]) b[5] = z; } return (geo.userData.bx = B); }
function rayBox(o, d, b, e) { let t0 = 0, t1 = 1e9; for (let i = 0; i < 3; i++) { const a = b[i] - e, c = b[i + 3] + e; if (Math.abs(d[i]) < 1e-7) { if (o[i] < a || o[i] > c) return null; continue; } let p = (a - o[i]) / d[i], q = (c - o[i]) / d[i]; if (p > q) [p, q] = [q, p]; if (p > t0) t0 = p; if (q < t1) t1 = q; if (t0 > t1) return null; } return t0; }
// the ray seen from a part that has been moved by q
const back2 = (o, d, q) => { const x = o[0] - q[2], y = o[1] - q[3]; return [[q[0] * x + q[1] * y, -q[1] * x + q[0] * y, o[2]], [q[0] * d[0] + q[1] * d[1], -q[1] * d[0] + q[0] * d[1], d[2]]]; };

// ---------- one row of seats ----------
const PVX = -.06, BKX = -.25, BKY = .47, TT = { r: .9, tr: .55, pl: .4, leg: 1.1, ft: .5, side: 1.0, arm: .45, turn: 1.7 };
export const newRow = n => ({ turn: 0, s: Array.from({ length: n }, () => ({ r: 0, tr: 0, pl: 0, leg: 0, ft: 0, lamp: 0, side: 0 })), arm: Array(n + 1).fill(0) });
const rest0 = s => !s.turn && s.arm.every(a => !a) && s.s.every(q => !q.r && !q.tr && !q.pl && !q.leg && !q.ft && !q.lamp && !q.side);
const toward = (v, t, d) => v < t ? Math.min(t, v + d) : Math.max(t, v - d);
export class Row { constructor(row, x, F, st, parent) { const { L, n, sw, z0 } = row; this.row = row; this.x = x; this.F = F; this.st = st; this.n = n; this.sp = specOf(L); this.L = L; this.zm = z0 + (n * sw + .05) / 2; this.q = JSON.parse(JSON.stringify(st)); this.P = Array(NP).fill(ONE);
    this.G = new T.Group(); this.mat = partMat(row.mat); this.mesh = new T.Mesh(row.near, this.mat); this.mesh.frustumCulled = false; this.mesh.position.set(-PVX, 0, -this.zm); this.G.position.set(x + PVX, F, this.zm); this.G.add(this.mesh); this.bd = []; parent.add(this.G); this.pose(); }
  get idle() { return rest0(this.st) && !this.moving; }
  // the pose of every part from the numbers in q
  pose() { const { q, sp, L, n } = this, u = this.mat.userData.u, rb = L.s ? .24 : .2, H = L.s ? .86 : L.g ? .83 : .8, up = this.turning ? 1 : 0; this.G.rotation.y = PI * sst(q.turn);
    for (let i = 0; i < n; i++) { const s = q.s[i], b = 1 + i * 7, r = sst(s.r), D = sp.rec * r - .12 * up * Math.sin(PI * q.turn), sl = L.s ? .27 * r : sp.slide ? .05 * r : 0, B = mul(shift(sl, 0), about(BKX, BKY, D)); this.set(b, B);
      this.set(b + 1, mul(shift(sl, 0), sp.sink || L.s ? about(.2, .4, (L.s ? .1 : .06) * r) : ONE)); this.set(b + 2, sp.pil ? mul(B, shift(-Math.sin(rb) * (s.pl - (s.pl > 1.5 ? 2.6 : 0)) * .045, Math.cos(rb) * (s.pl - (s.pl > 1.5 ? 2.6 : 0)) * .045)) : B);
      const k = this.row.kin[b]; if (k) { const o = sst(Math.min(1, s.tr)); this.set(b + 3, mul(mul(shift(-.1 * sst(s.tr - 1), 0), B), about(k[0], k[1], o * (PI / 2 - rb - .02 - D)))); } else this.set(b + 3, B);
      this.set(b + 4, mul(shift(sl, 0), about(L.s ? .3 : .235, .39, sst(s.leg) * 1.1))); this.set(b + 5, about(-.38, .28, sst(s.ft) * .62)); this.set(b + 6, B, s.lamp > .5); }
    for (let j = 0; j <= n; j++) this.set(1 + n * 7 + j, q.arm[j] ? about(-.255, .645, sst(q.arm[j]) * (PI / 2 + rb)) : ONE); for (const b of this.bd) this.board(b); void u; }
  set(k, m, lit = 0) { this.P[k] = m; setPart(this.mat.userData.u, k, m, lit); }
  // the table that comes up out of the armrest and folds over your lap
  armOf(i) { return this.L.s ? (this.n > 1 ? 1 : 0) : i === this.n - 1 && i > 0 ? this.n : i; }
  board(b) { const s = this.q.s[b.i], t = s.side, { sw, z0 } = this.row, za = z0 + .025 + sw * this.armOf(b.i), sg = Math.sign(z0 + .025 + sw * (b.i + .5) - za), up = sst(t / .45), dn = sst((t - .45) / .55); b.m.visible = t > .01; b.m.position.set(-PVX + (this.L.s ? .33 : .27), .42 + .29 * up, za - this.zm + sg * .028); b.m.rotation.set(sg * (dn - 1) * PI / 2, 0, 0); b.m.scale.set(1, 1, sg); }
  addBoard(i) { if (this.bd.some(b => b.i === i)) return; const sp = this.sp, w = sp.big ? .34 : .26, d = this.row.sw * (sp.big ? .72 : .74), sh = new T.Shape(); if (sp.round) { sh.moveTo(-w / 2, 0); sh.lineTo(w / 2, 0); sh.absellipse(0, 0, w / 2, d, 0, PI); } else { const r = .025; sh.moveTo(-w / 2, 0); sh.lineTo(w / 2, 0); sh.lineTo(w / 2, d - r); sh.quadraticCurveTo(w / 2, d, w / 2 - r, d); sh.lineTo(-w / 2 + r, d); sh.quadraticCurveTo(-w / 2, d, -w / 2, d - r); }
    const g = new T.ExtrudeGeometry(sh, { depth: .008, bevelThickness: .003, bevelSize: .003, bevelSegments: 2, curveSegments: 14 }).rotateX(PI / 2), c = this.L.tbl != null ? this.L.tbl : this.L.k === 'E7s' ? 0x4a3a33 : 0x8a6a4a, m = new T.Mesh(g, new T.MeshLambertMaterial({ color: c, side: T.DoubleSide })), st = new T.Mesh(new T.BoxGeometry(.03, .012, .05), new T.MeshLambertMaterial({ color: 0x55585c })); st.position.set(0, -.012, .02); m.add(st); this.G.add(m); this.bd.push({ i, m }); }
  step(dt) { const { q, st } = this; let mv = false; const go = (o, t, k, T1, f = 1) => { if (o[k] !== t[k]) { o[k] = toward(o[k], t[k], dt * f / T1); mv = true; } };
    const wait = st.turn !== q.turn && q.s.some(s => s.r > .02 || s.tr > .02 || s.leg > .02 || s.side > .02); // first everything folds up, then the row turns
    if (!wait) go(q, st, 'turn', TT.turn); this.turning = q.turn > 0 && q.turn < 1; q.s.forEach((s, i) => { const t = st.s[i]; go(s, t, 'r', TT.r); go(s, t, 'tr', TT.tr); go(s, t, 'pl', TT.pl); go(s, t, 'leg', TT.leg); go(s, t, 'ft', TT.ft); go(s, t, 'lamp', .01); if (t.side) this.addBoard(i); go(s, t, 'side', TT.side); }); q.arm.forEach((a, j) => { if (a !== st.arm[j]) { q.arm[j] = toward(a, st.arm[j], dt / TT.arm); mv = true; } });
    if (mv) this.pose(); this.moving = mv; return mv; }
  dispose() { this.G.removeFromParent(); this.mat.dispose(); for (const b of this.bd) { b.m.geometry.dispose(); b.m.material.dispose(); } } }
// which seat of the row stands at place i now, and the other way round
export const placeOf = (st, i, n) => st && st.turn ? n - 1 - i : i;
// the nearest part of one row under the ray (o, d in the car's frame); R: the row as it is moved, or null
export function rowHit(row, x, F, R, o, d) { const zm = row.z0 + (row.n * row.sw + .05) / 2, f = R && R.q.turn > .5 ? -1 : 1, o2 = [f * (o.x - x - PVX) + PVX, o.y - F, f * (o.z - zm) + zm], d2 = [f * d.x, d.y, f * d.z], B = boxes(row.near); let best = null;
  if (rayBox(o2, d2, [-1.05, 0, row.z0 - .1, 1.0, 1.55, row.z0 + row.n * row.sw + .15], 0) == null) return null;
  B.forEach((b, k) => { const c = k ? (k - 1) % 7 : -1, seat = k >= 1 && k <= row.n * 7; if (seat && c === 6) return; const q = R ? R.P[k] : ONE, [a, e] = back2(o2, d2, q), h = rayBox(a, e, b, seat && c === 3 ? .015 : 0); if (h == null) return; if (!best || h < best.d) best = { d: h, k, part: !k ? 'base' : seat ? ['back', 'cush', 'pil', 'tray', 'leg', 'foot'][c] : 'arm', i: seat ? Math.floor((k - 1) / 7) : k - 1 - row.n * 7, from: d2[0] > 0 ? 'rear' : 'front', y: a[1] + e[1] * h, x: a[0] + e[0] * h }; });
  if (R) for (const b of R.bd) if (b.m.visible) { const p = b.m.position, h = rayBox([o2[0], o2[1], o2[2]], d2, [p.x + PVX - .16, p.y - .03, zm + p.z + Math.min(0, b.m.scale.z * .34), p.x + PVX + .16, p.y + .03, zm + p.z + Math.max(0, b.m.scale.z * .34)], .01); if (h != null && (!best || h < best.d + .02)) best = { d: h, part: 'side', i: b.i }; }
  return best; }

// ---------- tables on the wall in front of the first row ----------
export class WallTabs { constructor(tabs, st, parent) { this.at = tabs.at; this.st = st; this.q = tabs.at.map((_, k) => st[k] || 0); this.mat = partMat(''); this.m = new T.Mesh(tabs.geo, this.mat); this.m.frustumCulled = false; parent.add(this.m); this.pose(); }
  pose() { this.at.forEach((t, k) => setPart(this.mat.userData.u, k + 1, about(t.x, t.y, -t.s * sst(this.q[k]) * PI / 2))); }
  step(dt) { let mv = false; this.at.forEach((t, k) => { const to = this.st[k] || 0; if (this.q[k] !== to) { this.q[k] = toward(this.q[k], to, dt / TT.tr); mv = true; } }); if (mv) this.pose(); return mv; }
  hit(o, d) { let b = null; this.at.forEach((t, k) => { const on = this.q[k] > .5, bx = on ? [Math.min(t.x, t.x + t.s * t.h), t.y - .03, t.z - t.w / 2, Math.max(t.x, t.x + t.s * t.h), t.y + .03, t.z + t.w / 2] : [t.x - .03, t.y, t.z - t.w / 2, t.x + .03, t.y + t.h + .06, t.z + t.w / 2], h = rayBox([o.x, o.y, o.z], [d.x, d.y, d.z], bx, .01); if (h != null && (!b || h < b.d)) b = { d: h, k }; }); return b; } }

// ---------- blinds: one for every window, drawn together ----------
const _m = new T.Matrix4(), ropes = {};
function blindMat(wood) { if (ropes[wood]) return ropes[wood]; const m = new T.MeshLambertMaterial({ color: wood ? 0xc59a5e : 0xe3dccd, side: T.DoubleSide });
  m.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying float vDrop, vAl;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvDrop = (0.5 - position.y) * instanceMatrix[1][1]; vAl = position.x * instanceMatrix[0][0];');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vDrop, vAl;').replace('#include <color_fragment>', wood ? '#include <color_fragment>\nfloat sl = fract(vDrop / .012); if (vDrop > .33 && vDrop < .43 && sl > .45) discard; diffuseColor.rgb *= mix(.55, 1.08, smoothstep(.0, .3, sl) * (1. - smoothstep(.75, 1., sl))); if (abs(abs(vAl) - .2) < .004) diffuseColor.rgb *= .5;' : '#include <color_fragment>\ndiffuseColor.rgb *= .965 + .035 * sin(vDrop * 900.) + .02 * sin(vAl * 700.);'); };
  m.customProgramCacheKey = () => 'blind' + (wood ? 1 : 0); return (ropes[wood] = m); }
export class Blinds { constructor(list, wood, st, parent) { this.L = list; this.st = st; const g = new T.BoxGeometry(1, 1, 1); this.c = new T.InstancedMesh(g, blindMat(wood ? 1 : 0), list.length); this.b = new T.InstancedMesh(g, ropes.bar || (ropes.bar = new T.MeshLambertMaterial({ color: 0x9a9690 })), list.length); this.q = list.map((w, k) => st[k] != null ? st[k] : w.h0); for (const m of [this.c, this.b]) { m.frustumCulled = false; parent.add(m); } this.mv = new Set(); list.forEach((_, k) => this.put(k)); }
  put(k) { const w = this.L[k], h = Math.max(.035, this.q[k] * w.H); this.c.setMatrixAt(k, _m.makeScale(w.w - .02, h, .012).setPosition(w.x, w.y1 - h / 2, w.z)); this.b.setMatrixAt(k, _m.makeScale(w.w - .04, .02, .022).setPosition(w.x, w.y1 - h, w.z)); this.c.instanceMatrix.needsUpdate = this.b.instanceMatrix.needsUpdate = true; }
  now(k) { return this.st[k] != null ? this.st[k] : this.L[k].h0; }
  to(k, v) { this.st[k] = v; this.mv.add(k); }
  step(dt) { for (const k of this.mv) { const t = this.st[k]; this.q[k] = toward(this.q[k], t, dt / .9); if (this.q[k] === t) this.mv.delete(k); this.put(k); } }
  hit(o, d) { let b = null; this.L.forEach((w, k) => { const h = rayBox([o.x, o.y, o.z], [d.x, d.y, d.z], [w.x - w.w / 2, w.y1 - w.H, w.z - .03, w.x + w.w / 2, w.y1, w.z + .03], 0); if (h != null && (!b || h < b.d)) b = { d: h, k }; }); return b; } }

// ---------- waste bins: the flap swings in, something drops, it springs back ----------
const JUNK = {}; export function junk(kind) { if (JUNK[kind]) return JUNK[kind].clone(); let m; const M = (c, o = {}) => new T.MeshLambertMaterial({ color: c, ...o });
  if (kind === 'paper') { const g = new T.IcosahedronGeometry(.034, 2), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const k = .78 + .3 * Math.abs(Math.sin(p.getX(i) * 210 + p.getY(i) * 330) * Math.cos(p.getZ(i) * 270)); p.setXYZ(i, p.getX(i) * k, p.getY(i) * k, p.getZ(i) * k); } g.computeVertexNormals(); m = new T.Mesh(g, M(0xf4f1ea, { flatShading: true })); }
  else if (kind === 'can') { m = new T.Mesh(new T.CylinderGeometry(.026, .026, .1, 18), M(0xc8202c)); for (const y of [-1, 1]) { const e = new T.Mesh(new T.CylinderGeometry(.022, .026, .006, 18), M(0xd9dcdf)); e.position.y = y * .053; if (y < 0) e.rotation.x = PI; m.add(e); } }
  else { m = new T.Mesh(new T.LatheGeometry([[0, -.1], [.028, -.1], [.031, -.09], [.031, .02], [.026, .05], [.012, .078], [.012, .1], [0, .1]].map(q => new T.Vector2(...q)), 18), M(0xbfe0ea, { transparent: true, opacity: .55 })); const c = new T.Mesh(new T.CylinderGeometry(.0135, .0135, .016, 14), M(0xf2f2f2)), l = new T.Mesh(new T.CylinderGeometry(.0316, .0316, .05, 18, 1, true), M(0x2f8f5a)); c.position.y = .1; l.position.y = -.02; m.add(c, l); }
  JUNK[kind] = m; return m.clone(); }
export class Bins { constructor(list, mats, parent) { this.F = []; this.fly = []; this.parent = parent;
    for (const B of list) for (const q of B.mv) { const f = { q, a: 0, v: 0, t: 0, at: new T.Vector3(q.x, q.y, q.z).applyMatrix4(B.m), x: B.x }; if (!q.hole) { const G = f.G = new T.Group(), back = new T.Matrix4().makeTranslation(-q.x, -(q.y + q.h / 2), -q.z); G.applyMatrix4(B.m.clone().multiply(new T.Matrix4().makeTranslation(q.x, q.y + q.h / 2, q.z)));
        const mk = (L, m) => { if (!L.length) return; const g = mats.bake(L.map(([a, c, M]) => [a, c, back.clone().multiply(M)])); G.add(new T.Mesh(g, m)); }; mk(q.paint, mats.paint); mk(q.chrome, mats.chrome); if (q.prints.length) { const p = new T.Mesh(mats.quads(q.prints.map(a => ({ ...a, m: back }))), mats.print); p.renderOrder = 1; G.add(p); } parent.add(G); } this.F.push(f); } }
  // from: where your hand is; what: something you are carrying, else what belongs in there
  push(f, from, what) { if (f.t > 0) return false; f.t = 1e-4; const m = junk(what || f.q.item); m.position.copy(from); this.parent.add(m); this.fly.push({ m, f, t: 0, from: from.clone(), sp: Math.random() * 4 + 3 }); return true; }
  step(dt, px, snd) { for (const f of this.F) { if (f.G) f.G.visible = Math.abs(px - f.x) < 8; if (!f.t) continue; const t0 = f.t; f.t += dt; const lean = f.q.lean || 0, MAX = .56 - lean * .6; // pushed in, held while it drops, then the spring brings it back with a small bounce
      if (f.t < .62) f.a = MAX * sst(f.t / .22); else { const u = f.t - .62; f.a = MAX * Math.exp(-u * 7) * Math.abs(Math.cos(u * 11)); } if (t0 < .02 && !f.q.hole) snd('flap', .6); if (t0 < .66 && f.t >= .66 && !f.q.hole) snd('flap', 1); if (f.t > 1.35) { f.t = 0; f.a = 0; } if (f.G) f.G.children.forEach(c => { c.rotation.x = f.a; }); }
    for (let i = this.fly.length - 1; i >= 0; i--) { const j = this.fly[i]; j.t += dt; const a = j.f.at, u = cl(j.t / .46), e = u * u * (3 - 2 * u), deep = j.t > .46 ? (j.t - .46) : 0; j.m.position.lerpVectors(j.from, a, e); j.m.position.y += .16 * 4 * u * (1 - u) * .6 - .1 * deep / .16; j.m.position.z -= .075 * cl(deep / .1); j.m.rotation.set(j.t * j.sp, 0, PI / 2 * (j.f.q.hole ? 1 - .1 * u : j.t)); if (j.f.q.hole) j.m.rotation.set(-PI / 2, 0, 0); if (j.t > .62) { snd(j.f.q.item === 'paper' ? 'paper' : 'bottle', 1); j.m.removeFromParent(); this.fly.splice(i, 1); } } }
  hit(o, d) { let b = null; for (const f of this.F) { const a = f.at, w = f.q.w / 2, h = f.q.h / 2, r = rayBox([o.x, o.y, o.z], [d.x, d.y, d.z], [a.x - w, a.y - h, a.z - .05, a.x + w, a.y + h, a.z + .03], f.q.hole || f.q.w < .15 ? .025 : .01); if (r != null && (!b || r < b.d)) b = { d: r, f }; } return b; } }

// ---------- things in the rooms that fold: the grab bar, the baby chair, the nappy table, the bed, the helper's seat ----------
// list items: { k: room, n: name, p: pivot, ax: 'x' or 'z', a: angle when it is open, T: seconds, parts: [shape, colour, matrix from the pivot], solid: floor it takes when open, on: open to begin with }
// the lid of a closed luggage rack: it follows the slope of the rack and swings up round its top edge
export const hat = (q, box, M) => ({ k: 'hat', n: 'hat', x: q.x, s: q.s, p: [q.x, q.y, q.z], ax: 'x', a: q.s * 1.35, T: .8, parts: [...[[.405, .046, .38, .1], [.38, .1, .345, .2], [.345, .2, .33, .3]].map(([u0, y0, u1, y1]) => [box, q.c, M(0, (y0 + y1) / 2 - .3, -q.s * ((u0 + u1) / 2 - .33), Math.atan2(q.s * (u0 - u1), y1 - y0), 0, 0, q.w, Math.hypot(u1 - u0, y1 - y0) + .004, .014)]), [box, 0xc7b89f, M(0, -.215, -q.s * (.394 - .33 + .012), 0, 0, 0, .16, .016, .012)]] });
export class Folds { constructor(list, bake, mat, st, parent) { this.L = list.map((f, i) => { const g = bake(f.parts); g.computeBoundingBox(); const m = new T.Mesh(g, mat), b = g.boundingBox; m.position.set(...f.p); parent.add(m); if (st[i] == null && f.on) st[i] = 1; const o = { f, i, m, q: st[i] || 0, b: [b.min.x, b.min.y, b.min.z, b.max.x, b.max.y, b.max.z] }; this.put(o); return o; }); this.st = st; }
  put(o) { const u = o.q, e = u * u * (3 - 2 * u); o.m.rotation[o.f.ax] = o.f.a * e; o.m.updateMatrix(); }
  step(dt, show) { for (const o of this.L) { const t = this.st[o.i] || 0; if (o.q !== t) { o.q = toward(o.q, t, dt / o.f.T); this.put(o); } o.m.visible = show(o.f.k); } }
  blocks(x, z, r, p) { for (const o of this.L) { const b = o.f.solid; if (p && b && p.x > b[0] - r && p.x < b[1] + r && p.z > b[2] - r && p.z < b[3] + r) continue; /* you were already standing there: you may always walk out */ if (b && this.st[o.i] && x > b[0] - r && x < b[1] + r && z > b[2] - r && z < b[3] + r) return true; } return false; }
  hit(k, o, d) { let best = null; for (const q of this.L) { if (q.f.k !== k) continue; const M = q.m.matrix.clone().invert(), a = o.clone().applyMatrix4(M), e = d.clone().transformDirection(M), h = rayBox([a.x, a.y, a.z], [e.x, e.y, e.z], q.b, .015); if (h != null && (!best || h < best.d)) best = { d: h, o: q }; } return best; } }
