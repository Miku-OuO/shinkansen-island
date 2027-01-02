// 新幹線島：下車走在月台上。停車、車門開著的時候可以從車門走出去，在月台上走動，再走進任何一班開著門的車。
// 車開走了人就留在月台上；月台邊、柱子、牆和其他乘客都會擋住。
//
// Foot keeps where you stand (la, lo, y and the same in the world's metres), moves you, and says what is drawn close by:
//   the platform itself is the mesh made from the real outlines (userData.plat), looked up through platDown(), never by ray casts
//   an open side door is a short corridor between the car floor and the platform edge; outside the platform only such a corridor holds you
//   the inside of the nearest open car is drawn through its doorway: the world's depth is put on the screen, the doorway is cut out of it
// Everything that belongs to three3d.js comes in through D (see `new Foot({...})` there).
import * as THREE from 'https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js';

const R = .26, EDGE = .32, RD = .16, EYE = 1.6, TURN = [0, .18, -.18, .36, -.36, .55, -.55, .75, -.75, .95, -.95, 1.15, -1.15, 1.35, -1.35];
const RING = [...Array(8)].map((_, i) => [Math.cos(i * Math.PI / 4) * EDGE, Math.sin(i * Math.PI / 4) * EDGE]);
const ez = (dt, k) => 1 - Math.pow(1 - Math.min(.95, k / 60), dt * 60), wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const segD = (x, z, s) => { const dx = s[2] - s[0], dz = s[3] - s[1], u = clamp(((x - s[0]) * dx + (z - s[1]) * dz) / (dx * dx + dz * dz || 1), 0, 1); return Math.hypot(x - s[0] - dx * u, z - s[1] - dz * u); };
export const yawOf = H => Math.atan2(-H.elements[2], H.elements[0]); // which way a car's own +x points, as a view angle
const TURN2 = new THREE.Matrix4().makeRotationY(Math.PI);
// walking and hurrying, m/s (times the walk setting). Hurrying you take longer steps, not only quicker ones: bob() says how far the step goes on for each metre
export const WALK = 1.4, FAST = 5, FASTC = 4, bob = v => v <= 1.8 ? 1 : (1.8 + (v - 1.8) * .34) / v;
export const DOPEN = .55; // a side door this far open lets you through

export class Foot {
  constructor(D) { this.D = D; this.down = 0; /* m the eyes are lower, crouching */ this.clear(); this.T = new THREE.Vector3(); this.inv = new THREE.Matrix4(); this.tm = new THREE.Matrix4(); this.t2 = new THREE.Matrix4(); this.wins = null; this.tail = false; this.v = new THREE.Vector3(); }
  clear() { Object.assign(this, { on: false, here: false, name: '', x: 0, y: 0, z: 0, la: 0, lo: 0, org: null, yaw: 0, pitch: 0, ph: 0, eyeY: 0, auto: null, people: [], side: 1, push: 0, rn: 0, vx: 0, vz: 0, car: null, S: null, from: null, go: null, want: null, obs: null, pose: null, nx: null, nxT: -1e9, doors: [], left: null, roof: false, rp: null, polyT: 0 }); }

  // ---------- what there is to stand on and to walk into ----------
  // the platform meshes, pillars and walls of the pieces of the world round you: listed again only when a piece has come or gone, or you have walked on
  around() { const D = this.D, k = D.chunks(), o = this.obs; if (o && o.k === k && o.org === D.origin() && Math.hypot(this.x - o.x, this.z - o.z) < 12 && Math.abs(this.y - o.y) < .6) return o;
    const q = this.obs = { k, org: D.origin(), x: this.x, y: this.y, z: this.z, plat: [], posts: [], segs: [], fit: [] }, m4 = new THREE.Matrix4(), y = this.y;
    for (const g of k.list) { for (const f of g.userData.pf || []) { f.solids(q, this.x, y, this.z); q.fit.push(f); } for (const m of g.children) { if (m.userData.pfk) continue; const e = m.matrixWorld.elements;
      if (m.userData.plat) { m.updateMatrixWorld(); q.plat.push(m); continue; }
      const post = m.isInstancedMesh && ((m.geometry.src || m.geometry) === D.colG() ? .33 : (m.geometry.src || m.geometry) === D.postG ? .06 : 0);
      if (post) { for (let i = 0; i < m.count; i++) { m.getMatrixAt(i, m4); const t = m4.elements, X = t[12] * e[0] + e[12], Y = t[13] + e[13], Z = t[14] + e[14]; if (Math.hypot(X - this.x, Z - this.z) > 34) continue; const h = post > .1 ? t[5] * 4 : 2.1, y0 = post > .1 ? Y : Y - 1.05; if (y0 < y + 1.7 && y0 + h > y + .3) q.posts.push([X, Z, post * (post > .1 ? t[0] / 1.3 : 1)]); } continue; }
      if (m.material === D.wallM() && m.geometry.index) this.cut(m, q); } }
    return q; }
  // walls: where the triangles of the plain structures (station buildings, columns, other platforms) cross knee and chest height, as short lines on the ground
  cut(m, q) { const P = m.geometry.attributes.position.array, I = m.geometry.index.array, e = m.matrixWorld.elements, ox = (this.x - e[12]) / e[0], oz = this.z - e[14], hs = [this.y + .5 - e[13], this.y + 1.4 - e[13]];
    for (let t = 0; t < I.length; t += 3) { const a = I[t] * 3, b = I[t + 1] * 3, c = I[t + 2] * 3, ya = P[a + 1], yb = P[b + 1], yc = P[c + 1], lo = Math.min(ya, yb, yc), hi = Math.max(ya, yb, yc); if (lo > hs[1] || hi < hs[0] || hi - lo < .3) continue;
      if (Math.min(P[a], P[b], P[c]) > ox + 34 || Math.max(P[a], P[b], P[c]) < ox - 34 || Math.min(P[a + 2], P[b + 2], P[c + 2]) > oz + 34 || Math.max(P[a + 2], P[b + 2], P[c + 2]) < oz - 34) continue;
      for (const h of hs) { if (lo > h || hi < h) continue; const L = []; for (const [i, j] of [[a, b], [b, c], [c, a]]) { const u = P[i + 1] - h, w = P[j + 1] - h; if (u >= 0 !== w >= 0) { const k = u / (u - w); L.push((P[i] + (P[j] - P[i]) * k) * e[0] + e[12], P[i + 2] + (P[j + 2] - P[i + 2]) * k + e[14]); } } if (L.length === 4 && Math.hypot(L[0] - L[2], L[1] - L[3]) > .02) q.segs.push(L); } } }
  floor(x, z, y = this.y) { const o = this.around(); for (const f of o.fit) if (f.inn && f.inn.ready) { const h = f.inn.under(x, z, y); if (h !== undefined) return h; } return this.D.platDown(o.plat, x, y + 1.3, z, 2.4); }
  // on the stairs or in the hall below (halls.js): its own floor says where you can go, nothing up there is in the way
  low() { for (const f of this.around().fit) if (f.inn && f.inn.ready && f.inn.isDown(this.y)) return f.inn; return null; }
  // on the platform, with the whole foot: the ground runs on at the same height all round
  onPlat(x, z, y = this.y) { const f = this.floor(x, z, y); if (f == null || Math.abs(f - y) > .6) return false; for (const [a, b] of RING) { const g = this.floor(x + a, z + b, f); if (g == null || Math.abs(g - f) > .3) return false; } return true; }
  // the open doors of the trains standing beside you, each with the car's own frame
  gates() { const L = this.doors; L.length = 0; for (const cs of this.D.consists()) { if (!cs.pd || !cs.sk || !cs.sides || cs.crId || !cs.grp.visible) continue; let no = null; for (let ci = 0; ci < cs.list.length; ci++) { const c = cs.list[ci], h = c.holder; if (Math.hypot(h.position.x - this.x, h.position.z - this.z) > 24 || Math.abs(h.position.y + 1.3 - this.y) > 1.8 || !cs.pd[ci]) continue; let inv = null;
        c.doors.forEach((dd, di) => { const pd = cs.pd[ci][di]; if (!pd) return; inv = inv || new THREE.Matrix4().copy(h.matrixWorld).invert(); const t = c.tail ? -1 : 1, q = { cs, ci, di, H: h.matrixWorld, inv, x: t * dd.d.xc, s: t * dd.d.side, a: dd.d.a, w: dd.d.w, near: pd.near, y: pd.y, o: dd.o, dd, no: no ?? (no = !!this.D.last(cs.tr)) }; const l = this.at(q, this.x, this.z); q.d = Math.hypot(l.x - q.x, l.z * q.s - q.a); q.dc = Math.hypot(Math.max(0, Math.abs(l.x) - 12.25), Math.abs(l.z) - q.a); L.push(q); /* dc: from the nearest place on the car's side */ }); } }
    return L.sort((a, b) => a.d - b.d); }
  at(q, x, z, out = new THREE.Vector3()) { return out.set(x, q.H.elements[13] + 1.35, z).applyMatrix4(q.inv); } // a place in the world, in the car's frame
  // in the corridor of an open door: how far out from the car's middle, or null
  gate(x, z, q) { if (q.o < DOPEN || q.no) return null; const l = this.at(q, x, z, this.v), e = l.z * q.s; return Math.abs(l.x - q.x) <= q.w / 2 - RD && e > q.a - .4 && e < q.near + .15 ? e : null; }
  gateAt(x, z) { for (const q of this.doors) { if (q.d > 6) break; const e = this.gate(x, z, q); if (e != null) return { q, e }; } return null; }
  // may you stand here?
  free(x, z, solo) { if (this.gateAt(x, z)) return true; if (!this.onPlat(x, z)) return false; const o = this.around(), low = this.low(); if (!low) for (const f of o.fit) if (f.inBox(x, this.y, z)) return false;
    let door = false; for (const q of this.doors) { if (q.d > 6) break; if (q.o < DOPEN) continue; const l = this.at(q, x, z, this.v); if (Math.abs(l.x - q.x) < q.w / 2 && l.z * q.s < q.near + .9) door = true; } // nothing is allowed to stand in front of a door
    if (!door && !low) { for (const p of o.posts) if (Math.hypot(x - p[0], z - p[1]) < p[2] + R - .04) return false; for (const s of o.segs) if (Math.abs(s[0] - x) < 20 && !(s.e && s.e.o > .6) && segD(x, z, s) < R) return false; } // s.e: a platform door, open or shut
    if (!solo) { const rr = this.push > .5 ? .14 : door ? .24 : .36; for (const p of this.people) { const d = Math.hypot(x - p[0], z - p[1]); if (d < rr && d < Math.hypot(this.x - p[0], this.z - p[1]) - 1e-4) return false; } } // you can always step back from somebody; keep pushing and they make room
    return true; }
  height(x, z) { const g = this.gateAt(x, z), f = this.floor(x, z); if (!g) return f == null ? this.y : f; const { q, e } = g, E = q.H.elements, yl = u => E[13] + E[1] * q.x + E[5] * u + E[9] * q.s * e, edge = Math.max(q.a + .1, q.near - .35), u = clamp((e - q.a) / (edge - q.a), 0, 1); return u >= 1 && f != null ? f : yl(1.35 + (q.y - 1.35) * u); }
  // the free spot nearest to (x, z), looked for in rings
  get v_() { return Math.hypot(this.vx, this.vz); } // how fast you go, m/s: doors that open by themselves see you coming from further off
  spot(x, z, y, far = 14) { const y0 = this.y, x0 = this.x, z0 = this.z; this.y = y; this.x = x; this.z = z; let r = null; for (let d = 0; d <= far && !r; d += .4) for (let i = 0, n = d ? Math.ceil(d * 6) : 1; i < n && !r; i++) { const a = i / n * Math.PI * 2, X = x + Math.cos(a) * d, Z = z + Math.sin(a) * d; if (this.free(X, Z, true)) r = [X, Z]; } this.x = x0; this.z = z0; this.y = y0; return r; }

  // ---------- moving ----------
  place(x, z, y) { this.x = x; this.z = z; this.y = y ?? this.height(x, z); this.org = this.D.origin(); [this.la, this.lo] = this.D.fromW(x, z); }
  meet(x, z) { if (Math.abs(x - this.x) < 4 && Math.abs(z - this.z) < 4) this.people.push([x, z]); }
  // out of a car: q is the doorway you went through
  enter(name, q, S) { const w = new THREE.Vector3(S.p.x, 1.35, S.p.z).applyMatrix4(q.H), th = yawOf(q.H); this.clear(); this.on = this.here = true; this.name = name; this.T.copy(w).round(); this.y = w.y; this.place(w.x, w.z, w.y); this.yaw = S.yaw + th; this.pitch = S.pitch; this.ph = S.ph; this.eyeY = S.p.y - 1.35 + w.y; this.from = this.left = q.cs.tr; this.gates(); return th; }
  move(dt, f, st, fast) { const D = this.D; if (this.pose && this.org === D.origin()) { if (Math.hypot(f, st) < .3) { this.gates(); this.vx = this.vz = 0; const ey = this.y + this.pose.h; this.eyeY += (ey - this.eyeY) * ez(dt, 7); return; } this.rise(); }
    if (this.org !== D.origin()) { [this.x, this.z] = D.toW(this.la, this.lo); this.org = D.origin(); this.T.set(this.x, this.y, this.z).round(); this.obs = null; }
    this.gates(); const x0 = this.x, z0 = this.z; let mv = Math.hypot(f, st); if (mv > .08) this.auto = null;
    if (this.auto) { const A = this.auto, q = this.doors.find(d => d.cs === A.cs && d.ci === A.ci && d.di === A.di); if (!q || q.o < DOPEN || (A.t += dt) > 9) this.auto = null; else if (A.out && (A.t > (A.cs.gd ? 5 : 2.5) || this.at(q, this.x, this.z).z * q.s > q.near + (A.cs.gd ? 2.3 : .7))) this.auto = null; /* past the platform doors, where there are any */ else { const l = this.at(q, this.x, this.z), e = l.z * q.s, line = Math.abs(l.x - q.x) < .12, g = A.out ? [q.x, q.near + (A.cs.gd ? 2.6 : 1)] : line || e < q.near - .1 ? [q.x, 0] : [q.x, Math.max(q.near + .3, Math.min(e, q.near + 1))], w = this.v.set(g[0], 1.35, g[1] * q.s).applyMatrix4(q.H), dx = w.x - this.x, dz = w.z - this.z, a = Math.atan2(-dz, dx); this.yaw += wrap(a - this.yaw) * ez(dt, 6); if (Math.abs(wrap(a - this.yaw)) < 1.2) { f = Math.cos(a - this.yaw); st = -Math.sin(a - this.yaw); mv = 1; } } }
    this.rn += ((mv > .08 && fast && !this.auto ? 1 : 0) - this.rn) * ez(dt, 10); if (this.rn < .002) this.rn = 0;
    if (mv > .08) { const sp = (WALK + (FAST - WALK) * this.rn) * D.walkK() * (1 - .75 * this.down) * Math.min(1, mv), all = sp * Math.min(dt, .1), N = Math.ceil(all / .07), a = Math.atan2(f * -Math.sin(this.yaw) + st * Math.cos(this.yaw), f * Math.cos(this.yaw) + st * Math.sin(this.yaw)); let got = 0;
      for (let i = 0; i < N; i++) { const s = all / N; let ok = false; for (const t of TURN) { const b = a + t * this.side, k = s * Math.cos(t), X = this.x + Math.cos(b) * k, Z = this.z + Math.sin(b) * k; if (!this.free(X, Z)) continue; this.x = X; this.z = Z; got += k; if (t) this.side = t * this.side > 0 ? 1 : -1; ok = true; break; } if (!ok) break; if (i % 3 === 2) this.y = this.height(this.x, this.z); } /* on stairs the next step starts from the height you have reached */ // along whatever is in the way, the smallest turn that gets past it
      if (got < all * .5) for (const h of this.around().fit) { const g = h.inn && h.inn.ready && h.inn.guide(this.x, this.z, this.y); if (g) { const k = Math.min(.9 * Math.min(dt, .1), all), X = this.x + g[0] * k, Z = this.z + g[1] * k; if (this.free(X, Z)) { this.x = X; this.z = Z; } } }
      this.push = got < all * .6 && this.people.some(p => Math.hypot(p[0] - this.x, p[1] - this.z) < .7) ? Math.min(1.2, this.push + dt) : Math.max(0, this.push - dt * .5); this.ph += got * 5.5 * bob(sp); }
    for (const f of this.around().fit) { const c = f.inn && f.inn.ready && f.inn.carry(this.x, this.z, this.y); if (c) { const X = this.x + c[0] * Math.min(dt, .1), Z = this.z + c[1] * Math.min(dt, .1); if (this.free(X, Z)) { this.x = X; this.z = Z; } } } // an escalator takes you along
    // somebody walks into you: you give way a little. A door that closes with you in it moves you out onto the platform
    for (const p of this.people) { const dx = this.x - p[0], dz = this.z - p[1], d = Math.hypot(dx, dz); if (d > .005 && d < .36) { const k = Math.min(.9 * dt, .36 - d) / d; const g = this.gateAt(this.x + dx * k, this.z + dz * k); if ((!g || g.e > g.q.a + .15) && this.free(this.x + dx * k, this.z + dz * k, true)) { this.x += dx * k; this.z += dz * k; } } }
    if (!this.free(this.x, this.z, true)) this.settle(dt);
    this.y = this.height(this.x, this.z); const jump = Math.hypot(this.x - x0, this.z - z0) > 2; this.vx = jump ? 0 : (this.x - x0) / Math.max(dt, .004); this.vz = jump ? 0 : (this.z - z0) / Math.max(dt, .004); [this.la, this.lo] = D.fromW(this.x, this.z);
    const ey = this.y + EYE - this.down; this.eyeY += (ey - this.eyeY) * (Math.abs(ey - this.eyeY) > 1.5 ? 1 : ez(dt, 7)); }
  // you stay at one place, sitting or standing at a basin or a urinal, and only the stick gets you away: { x, z: there, h: height of the eyes, out: [x, z] where you get up to }
  hold(p) { const b = this.pose ? this.back : [this.x, this.z]; this.auto = null; this.pose = p; this.back = b; this.place(p.x, p.z, this.y); }
  rise() { const p = this.pose; this.pose = null; if (!p) return; const o = p.out || this.back, s = this.spot(o[0], o[1], this.y, 1.6); if (s) this.place(s[0], s[1], this.y); }
  settle(dt) { const q = this.doors[0]; if (q && q.d < 3.2) { const l = this.at(q, this.x, this.z), e = l.z * q.s; if (Math.abs(l.x - q.x) < q.w && e < q.near + .5) { const k = this.D.fast() ? 3 : 1.5 * dt, w = this.v.set(l.x, 1.35, (e + Math.min(k, q.near + .5 - e)) * q.s).applyMatrix4(q.H); this.x = w.x; this.z = w.z; return; } }
    const s = this.spot(this.x, this.z, this.y); if (!s) return; const d = Math.hypot(s[0] - this.x, s[1] - this.z), k = d > 2 ? 1 : Math.min(1, 2.2 * dt / (d || 1)); this.x += (s[0] - this.x) * k; this.z += (s[1] - this.z) * k; }
  // how far out the side of the car is at the height of your eyes: it leans in towards the roof
  skin(q) { return Math.min(q.a, this.D.skin(q.cs, this.eyeY - q.H.elements[13])); }
  // the doorway you have just stepped through into a car: your eyes are inside its side, from here on nothing of the outside is seen
  boarded() { const g = this.gateAt(this.x, this.z); return g && g.e < this.skin(g.q) - .02 ? g.q : null; }
  board(q) { this.auto = { cs: q.cs, ci: q.ci, di: q.di, t: 0 }; }
  others() { return this.polys().length > 1; }
  nearDoor(m) { const q = this.doors.find(d => d.o >= DOPEN && !d.no); return q && q.d < m ? q : null; }
  eye(out) { return out.set(this.x, this.eyeY + Math.sin(this.ph) * .018, this.z); }

  // ---------- the other platforms ----------
  polys() { const L = this.D.PLAT(); if (!L) return []; if (this.pn !== this.name || this.pL !== L) { this.pn = this.name; this.pL = L; this.P = L.filter(f => f.s === this.name && !f.x).filter(f => { const [x0, z0] = this.D.toW(...f.r[0]); return f.r.some(p => { const [x, z] = this.D.toW(...p); return Math.hypot(x - x0, z - z0) > 60; }); }); } return this.P; }
  polyAt(x, z) { let b = -1, bd = 1e9; this.polys().forEach((f, i) => { const W = f.r.map(p => this.D.toW(...p)); let c = false, d = 1e9; for (let j = 0, k = W.length - 1; j < W.length; k = j++) { const A = W[j], B = W[k]; if (A[1] > z !== B[1] > z && x < (B[0] - A[0]) * (z - A[1]) / (B[1] - A[1]) + A[0]) c = !c; d = Math.min(d, segD(x, z, [...A, ...B])); } if (c) d = -d; if (d < bd) { bd = d; b = i; } }); return b; }

  // ---------- what is drawn close by ----------
  // the car whose inside you can see: the nearest one at this platform, kept until another is clearly nearer
  pick() { const v = this.D.gl2() ? this.doors.filter(q => q.dc < 9) : []; let b = null; for (const q of v) if (!b || q.dc < b.dc) b = q; const c = this.car; if (c && b && (c.cs !== b.cs || c.ci !== b.ci)) { const o = v.find(q => q.cs === c.cs && q.ci === c.ci); if (o && o.dc < b.dc + .8) b = o; } return b; }
  // (z is worked out for each pixel and never cut by the near plane: in a doorway the opening is closer to your eyes than that)
  masks() { if (this.mk) return this.mk; const V = 'varying float e; void main() { vec4 p = modelViewMatrix * vec4(position, 1.); e = p.z; gl_Position = projectionMatrix * p; gl_Position.z = 0.; }', Z = 'varying float e; uniform mat4 projectionMatrix; float zAt() { return e > -1e-4 ? 0. : clamp((projectionMatrix[2][2] * e + projectionMatrix[3][2]) / -e * .5 + .5, 0., 1.); }', S = { stencilWrite: true, stencilRef: 1, side: THREE.DoubleSide, colorWrite: false };
    const cp = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ colorWrite: false, depthFunc: THREE.AlwaysDepth, uniforms: { t: { value: null } }, vertexShader: 'varying vec2 u; void main() { u = uv; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: 'uniform highp sampler2D t; varying vec2 u; void main() { gl_FragDepth = texture2D(t, u).x; gl_FragColor = vec4(0.); }' })); cp.frustumCulled = false;
    const A = new THREE.ShaderMaterial({ ...S, depthWrite: false, stencilFunc: THREE.AlwaysStencilFunc, stencilZPass: THREE.ReplaceStencilOp, vertexShader: V, fragmentShader: Z + 'void main() { gl_FragDepth = zAt(); gl_FragColor = vec4(0.); }' }), B = new THREE.ShaderMaterial({ ...S, depthFunc: THREE.AlwaysDepth, stencilFunc: THREE.EqualStencilFunc, stencilZPass: THREE.KeepStencilOp, vertexShader: V, fragmentShader: 'void main() { gl_FragDepth = 1.; gl_FragColor = vec4(0.); }' });
    const s0 = new THREE.Scene(), s1 = new THREE.Scene(); s0.add(cp); return this.mk = { cp, A, B, s0, s1, L: [], cam: new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1) }; }
  // before the inside is drawn: the world's depth goes onto the screen, then the open doorways are cut out of it (only where nobody stands in front of them)
  cutOut(renderer, rt, cam) { const c = this.car; if (!rt && !c) return; const K = this.masks(); renderer.clearStencil(); if (rt) { K.cp.material.uniforms.t.value = rt.depthTexture; renderer.render(K.s0, K.cam); }
    let n = 0; const put = (g, m1, turn) => { for (const mt of [K.A, K.B]) { const m = K.L[n] || (K.L[n] = new THREE.Mesh(g, mt)); if (!m.parent) { m.matrixAutoUpdate = false; m.frustumCulled = false; m.renderOrder = n; K.s1.add(m); } m.geometry = g; m.matrix.copy(m1); if (turn) m.matrix.premultiply(TURN2); m.matrix.premultiply(this.M); m.matrixWorldNeedsUpdate = true; m.visible = true; n++; } };
    if (c) for (const q of this.doors) { if (q.cs !== c.cs || q.ci !== c.ci || !(q.o > 0)) continue; const e = q.dd.e; if (!(e > .01)) continue; const l = this.at(q, this.x, this.z, this.v), by = Math.abs(l.x - q.x) < q.w / 2 + .1 ? Math.min(0, l.z * q.s - this.skin(q) - .03) * q.dd.d.side : 0; /* you stand in it: the opening stays in front of your eyes until you are in the car */ put(q.dd.d.wg, this.tm.makeTranslation(q.dd.d.xc - q.dd.d.sl * q.w / 2, 0, by).scale(this.v.set(e, 1, 1)).multiply(this.t2.makeTranslation(-q.dd.d.xc + q.dd.d.sl * q.w / 2, 0, 0)), this.tail); /* as far as the leaf has gone aside */ } if (c && this.wins) put(this.wins.cut, this.tm.identity(), false);
    for (let i = n; i < K.L.length; i++) K.L[i].visible = false; if (n) renderer.render(K.s1, cam); }
}
