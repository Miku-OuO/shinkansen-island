// 新幹線島：車身外殼。車門開口、門扇、門口裡面看得到的走道、車廂間的外罩，還有看得進去的車窗。
// The outside of a car, in the car's own frame (x toward the front, y up from the rails, z across; the floor is at F).
//   squash()   the body drawn in three3d.js / nose.js stood 75 cm too high round the inside: brought down so that doors and windows sit where they are inside
//   patchCar() the body's material: windows, doors and windscreen are not painted, they are cut in the shader. Behind the glass a ray is followed into the car:
//              rows of seats in the car's own colours, the people who sit there just now (texture OCC, one line for each car), walls, lamps, and the windows opposite
//   wayGeo()   what is seen through an open door from any distance: the deck with its walls, floor and lamps
import * as THREE from 'https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js';
export const TOP = 3.85, F = 1.35, DY0 = 1.28, DY1 = 3.3, DR = .13, WY = F + 1.27; // top of the roof, floor, lower and upper edge of the doors, their corners, middle of the windows
const BOT = .2, NB = .444, N0 = 2 / 4.2;
export const sqK = Hb => (TOP - BOT) / (.95 + Hb - NB), sqY = (y, Hb) => TOP - (.95 + Hb - y) * sqK(Hb), unY = (y, Hb) => .95 + Hb - (TOP - y) / sqK(Hb);
export function squash(g, Hb) { if (g.userData.sq) return g; g.userData.sq = 1; const k = sqK(Hb), P = g.attributes.position, N = g.attributes.normal; for (let i = 0; i < P.count; i++) P.setY(i, sqY(P.getY(i), Hb));
  if (N) for (let i = 0; i < N.count; i++) { const x = N.getX(i), y = N.getY(i) / k, z = N.getZ(i), l = Math.hypot(x, y, z) || 1; N.setXYZ(i, x / l, y / l, z / l); } g.boundingSphere = g.boundingBox = null; return g; }
// how far out the side of the body is at height y: on the body's own flat pieces (carGeo has 44 round the section), not on the ideal curve, so nothing laid on it sinks in or stands off
const ZT = {}; export function zAt(y, Wd, Hb) { const k = Wd + '|' + Hb; let T = ZT[k]; if (!T) { T = ZT[k] = []; for (let j = -11; j <= 11; j++) { const th = j / 44 * Math.PI * 2, c = Math.cos(th), s = Math.sin(th), lower = s < 0 ? 1 - .06 * (-s) ** 3 : 1; T.push([sqY(.95 + Hb / 2 + Hb / 2 * Math.sign(s) * Math.abs(s) ** (s < 0 ? N0 * .6 : N0), Hb), Wd / 2 * lower * Math.max(0, c) ** N0]); } }
  let i = 0; while (i < T.length - 2 && T[i + 1][0] < y) i++; const [a, b] = [T[i], T[i + 1]], u = Math.max(0, Math.min(1, (y - a[0]) / (b[0] - a[0]))); return a[1] + (b[1] - a[1]) * u; }

const geo = (P, I, U, C) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); if (U) g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); if (C) g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); g.computeVertexNormals(); return g; };
// a sheet with round corners that follows the side of the body: w wide round x = xc, from y0 to y1, d out from the body's surface
function sheet(xc, w, y0, y1, r, side, Wd, Hb, d, uv) { const ys = [], n = 4; for (let i = 0; i <= n; i++) { const a = i / n * Math.PI / 2; ys.push([y0 + r - r * Math.cos(a), w / 2 - r + r * Math.sin(a)]); } for (let i = 1; i < 12; i++) ys.push([y0 + r + (y1 - y0 - 2 * r) * i / 12, w / 2]); for (let i = 0; i <= n; i++) { const a = i / n * Math.PI / 2; ys.push([y1 - r + r * Math.sin(a), w / 2 - r + r * Math.cos(a)]); }
  const P = [], I = [], U = []; for (const [y, h] of ys) { const z = side * (zAt(y, Wd, Hb) + d); for (const e of [-1, 1]) { P.push(xc + e * h, y, z); if (uv) U.push(...uv(xc + e * h, y)); } }
  for (let i = 0; i < ys.length - 1; i++) { const a = i * 2; side > 0 ? I.push(a, a + 1, a + 3, a, a + 3, a + 2) : I.push(a, a + 3, a + 1, a, a + 2, a + 3); } return geo(P, I, uv ? U : null); }
export const leafGeo = (d, Wd, Hb, uv) => sheet(d.xc, d.w - .004, DY0 + .004, DY1 - .004, DR, d.side, Wd, Hb, 0, uv);
export const maskGeo = (d, Wd, Hb) => sheet(d.xc, d.w, DY0, DY1, DR, d.side, Wd, Hb, .02);
// all windows of one car, both sides, as one sheet each: L = [x, ...]
export function paneGeo(L, W, Wd, Hb, out) { const P = [], I = [], z = zAt(WY, Wd, Hb) + out, n = 5; for (const s of [-1, 1]) for (const x of L) { const o = P.length / 3; for (let c = 0; c < 4; c++) for (let i = 0; i <= n; i++) { const a = (c + i / n) * Math.PI / 2, ex = c === 0 || c === 3 ? 1 : -1, ey = c < 2 ? 1 : -1; P.push(x + ex * (W.w - W.r) + Math.cos(a) * W.r, WY + ey * (W.h - W.r) + Math.sin(a) * W.r, s * z); }
  const m = 4 * (n + 1); for (let i = 1; i < m - 1; i++) s > 0 ? I.push(o, o + i, o + i + 1) : I.push(o, o + i + 1, o + i); } return geo(P, I); }
// the deck behind an open door. pal: wall, floor, ceiling, trim
export function wayGeo(d, Wd, Hb, pal) { const P = [], C = [], I = [], c = new THREE.Color(), s = d.side, WI = Wd / 2 - .15, x = d.xc, h = d.w / 2, D = 1.02, yc = F + 2.3;
  const q = (col, k, ...v) => { const o = P.length / 3; P.push(...v); c.set(col).multiplyScalar(k); for (let i = 0; i < 4; i++) C.push(c.r, c.g, c.b); I.push(o, o + 1, o + 2, o, o + 2, o + 3); };
  const z1 = s * WI, z0 = -z1, zo = y => s * (zAt(y, Wd, Hb) - .004), L = x - D, R = x + D;
  const yw = F + 2.02, zc = 1.12; // the walls lean in under the roof
  q(pal.floor, .62, L, F, z1, R, F, z1, R, F, z0, L, F, z0); q(pal.ceil, .8, L, yc, zc, R, yc, zc, R, yc, -zc, L, yc, -zc); q(0xfffaf0, 1.5, L + .15, yc - .01, .14, R - .15, yc - .01, .14, R - .15, yc - .01, -.14, L + .15, yc - .01, -.14); for (const e of [1, -1]) q(pal.ceil, .7, L, yw, e * WI, R, yw, e * WI, R, yc, e * zc, L, yc, e * zc);
  for (const e of [L, R]) { const k = e === L ? .86 : .78; q(pal.wall, k, e, F, z1, e, yw, z1, e, yw, z0, e, F, z0); q(pal.wall, k, e, yw, WI, e, yc, zc, e, yc, -zc, e, yw, -WI); } q(pal.wall, .9, L, F, z0, R, F, z0, R, yw, z0, L, yw, z0);
  { const z = z0 + s * .012, zz = z0 + s * .02; q(pal.trim, .7, x - h - .04, F, z, x + h + .04, F, z, x + h + .04, F + 1.99, z, x - h - .04, F + 1.99, z); q(0xd9dadb, .8, x - h, F, zz, x + h, F, zz, x + h, F + 1.95, zz, x - h, F + 1.95, zz); q(0x20262c, 1, x - .16, F + 1.1, zz + s * .006, x + .16, F + 1.1, zz + s * .006, x + .16, F + 1.62, zz + s * .006, x - .16, F + 1.62, zz + s * .006); } // the door on the other side, with its window
  for (const e of [-1, 1]) { const X = x + e * h; q(0xb7bbc1, .72, X, DY0, zo(DY0), X, DY0, z1, X, 2.6, z1, X, 2.6, zo(2.6)); q(0xb7bbc1, .72, X, 2.6, zo(2.6), X, 2.6, z1, X, DY1, z1, X, DY1, zo(DY1)); } q(0xb7bbc1, .5, x - h, DY1, zo(DY1), x + h, DY1, zo(DY1), x + h, DY1, z1, x - h, DY1, z1); q(0x8e9196, .7, x - h, DY0 + .012, s * (Wd / 2 + .03), x + h, DY0 + .012, s * (Wd / 2 + .03), x + h, F, z1, x - h, F, z1);
  for (const [a, b, y0, y1] of [[L, x - h, F, yw], [x + h, R, F, yw], [x - h, x + h, DY1, yw]]) q(pal.wall, .7, a, y0, z1, b, y0, z1, b, y1, z1, a, y1, z1);
  return geo(P, I, null, C); }
// the cover between two cars, 1 m long (it is stretched to the gap): the N700 family wears light fabric in one piece round the whole section, the others dark rubber
export function hoodGeo(kind, Wd, Hb) { const P = [], I = [], C = [], c = new THREE.Color(), M = 40, light = kind === 'n', R = light ? [[-.5, .972, 0x3b3f44], [-.42, .975, 0x3b3f44], [-.419, .975, 0x8f8a80], [-.36, .985, 0x8f8a80], [-.12, .982, 0x9a948a], [-.02, .976, 0x86817a], [0, .966, 0x5e5b56], [.02, .976, 0x86817a], [.12, .982, 0x9a948a], [.36, .985, 0x8f8a80], [.419, .975, 0x8f8a80], [.42, .975, 0x3b3f44], [.5, .972, 0x3b3f44]]
  : [[-.5, .972, 0x2b2e32], [-.34, .975, 0x33373b], [-.1, .972, 0x3a3e43], [-.03, .955, 0x23262a], [0, .945, 0x17191c], [.03, .955, 0x23262a], [.1, .972, 0x3a3e43], [.34, .975, 0x33373b], [.5, .972, 0x2b2e32]];
  const yc = (unY(TOP, Hb) + .95) / 2; for (const [x, sc, col] of R) for (let j = 0; j <= M; j++) { const th = j / M * Math.PI * 2, u = Math.cos(th), s = Math.sin(th), lower = s < 0 ? 1 - .06 * (-s) ** 3 : 1, y = yc + Hb / 2 * sc * Math.sign(s) * Math.abs(s) ** (s < 0 ? N0 * .6 : N0); P.push(x, sqY(y, Hb), Wd / 2 * sc * lower * Math.sign(u) * Math.abs(u) ** N0); const seam = light && j % 4 === 0 ? .82 : 1; c.set(col).multiplyScalar(seam); C.push(c.r, c.g, c.b); }
  for (let i = 0; i < R.length - 1; i++) for (let j = 0; j < M; j++) { const a = i * (M + 1) + j, b = a + M + 1; I.push(a, b, a + 1, a + 1, b, b + 1); } return geo(P, I, null, C); }

// ---------- who sits where: one line of the picture for each car near the camera ----------
// two dots for each seat (row * 5 + column from the -z side): clothes + height, hair + skin; from 200 on the blinds of each window
const OW = 256, OH = 96, OD = new Uint8Array(OW * OH * 4); export const OCC = new THREE.DataTexture(OD, OW, OH, THREE.RGBAFormat, THREE.UnsignedByteType); OCC.minFilter = OCC.magFilter = THREE.NearestFilter; OCC.needsUpdate = true;
const free = [...Array(OH).keys()].reverse(), hold = new Map(); export function occRow(c) { let r = hold.get(c); if (r != null) return r; if (!free.length) return -1; r = free.pop(); hold.set(c, r); OD.fill(0, r * OW * 4, (r + 1) * OW * 4); return r; }
export function occFree(c) { const r = hold.get(c); if (r == null) return; hold.delete(c); free.push(r); } export const occCars = () => hold;
// L = [[row, column, person], ...], bl = [[row, side (0: -z, 1: +z), how far down 0..1], ...]
export function occWrite(r, L, bl) { const o = r * OW * 4; OD.fill(0, o, o + OW * 4); for (const [i, c, p] of L) { const k = o + (i * 5 + c) * 8, [sk, hc, top] = p.col; OD[k] = top >> 16; OD[k + 1] = top >> 8 & 255; OD[k + 2] = top & 255; OD[k + 3] = Math.max(60, Math.min(255, p.h / 1.9 * 255)); OD[k + 4] = hc >> 16; OD[k + 5] = hc >> 8 & 255; OD[k + 6] = hc & 255; OD[k + 7] = (sk >> 16) * .3 + (sk >> 8 & 255) * .59 + (sk & 255) * .11; }
  for (const [i, s, h] of bl) OD[o + (200 + i * 2 + s) * 4] = h * 255; OCC.needsUpdate = true; }

// ---------- the material ----------
// w, h: half the width and height of the glass; r: its corners; dw: the window in the door (half width, half height, middle over the floor, corners)
const WE = { w: .21, h: .285, r: .11, dw: [.15, .30, 1.36, .13] }, WE7 = { ...WE, dw: [.205, .31, 1.39, .09] }, WN = { w: .26, h: .25, r: .085, dw: [.15, .20, 1.42, .07] }; export const winOf = key => /^[EW]7/.test(key) ? WE7 : key[0] === 'E' || key[0] === 'W' || key[0] === 'H' ? WE : key === '800' ? { ...WN, w: .28, h: .26 } : WN;
const CABU = { E5: [.36, .575], E6: [.36, .60], E7: [.445, .70], E8: [.365, .615], N700S: [.43, .612], 500: [.43, .637], 800: [.36, .572] };
export const CU = { tOcc: { value: OCC }, uIn: { value: .4 }, uNt: { value: 0 }, uSkyC: { value: new THREE.Color(.5, .6, .7) }, uAx: { value: new THREE.Vector4(0, 0, 1, 0) }, uAl: { value: new THREE.Vector4(0, 0, 0, 0) }, uIs: { value: [0, 1, 2].map(() => new THREE.Vector4()) } };
// The platforms beside the viewer, for what the trains mirror and how much sky they see: a line (uAx: a point and its direction), where it begins and ends (uAl.xy; z: how much of it counts, w: the lamps), and up to three platforms across it (uIs: middle, half width, height of the floor, height of the roof over it)
const RH = { bay: 4.95, bay1: 4.8, bayS: 4.7, hall: 8.5 }; export function besideFrame(L, cam) { const A = CU.uAx.value, B = CU.uAl.value, I = CU.uIs.value; let best = null, bd = 240; for (const f of L) { if (!f.g.parent || !f.pf.isl.length) continue; const g = f.g, x = (cam.x - g.position.x) / g.scale.x, z = cam.z - g.position.z, q = f.find(x, z), d = Math.max(q.d, Math.abs(q.w - (f.pf.x0 + f.pf.x1) / 2)); if (d < bd) { bd = d; best = [f, q.u]; } }
  if (!best) { B.z = 0; return; } const [f, u0] = best, g = f.g, u = Math.min(f.hi, Math.max(f.lo, u0)), a = f.at(u), k = g.scale.x, n = Math.hypot(a[2] * k, a[3]) || 1, nx = a[2] * k / n, nz = a[3] / n; A.set(g.position.x + a[0] * k, g.position.z + a[1], nz, -nx); B.set(f.lo - u, f.hi - u, 1 - Math.min(1, Math.max(0, (bd - 160) / 80)), 1);
  const w = u0 === u ? (cam.x - A.x) * nx + (cam.z - A.y) * nz : 0, S = [...f.pf.isl].sort((p, q) => Math.abs(p.c - w) - Math.abs(q.c - w)); I.forEach((v, i) => { const q = S[i]; if (q) v.set(q.c * n, q.hw * n, g.position.y + q.top, RH[q.kind] || 0); else v.set(0, 0, 0, 0); }); }
const VP = `
attribute vec4 aW; attribute vec4 aS; attribute vec4 aD; varying vec3 vGP; varying vec3 vGC; flat varying vec4 vW; flat varying vec4 vS; flat varying vec4 vD; flat varying vec3 vSc; flat varying vec3 vHc;
vec3 unp(float v) { vec3 c = vec3(floor(v / 65536.), mod(floor(v / 256.), 256.), mod(v, 256.)) / 255.; return c * c * (c * .305 + .682) + c * .0125; }`;
const VM = `
{ mat4 cM = modelMatrix;
#ifdef USE_INSTANCING
  cM = modelMatrix * instanceMatrix;
#endif
  vGP = position; vGC = transpose(mat3(cM)) * (cameraPosition - cM[3].xyz); vW = aW; vS = aS; vD = aD; vSc = unp(aS.z); vHc = unp(aS.w); }`;
const FP = `
varying vec3 vGP; varying vec3 vGC; flat varying vec4 vW; flat varying vec4 vS; flat varying vec4 vD; flat varying vec3 vSc; flat varying vec3 vHc;
uniform sampler2D tOcc; uniform float uIn; uniform float uNt; uniform vec3 uSkyC; uniform vec4 uB; uniform vec3 uWin; uniform vec4 uDw; uniform vec3 uDx; uniform vec3 uWall; uniform vec3 uFlo; uniform vec4 uCab; uniform vec2 uCabU; uniform float uLit; uniform vec4 uAx; uniform vec4 uAl; uniform vec4 uIs[3]; uniform vec4 uSt[4]; uniform vec4 uStv;
float gG = 0., gL = 0., gLc = 0.; vec3 gI = vec3(0.);
float rbx(vec2 p, vec2 b, float r) { vec2 q = abs(p) - b + r; return length(max(q, 0.)) + min(max(q.x, q.y), 0.) - r; }
vec3 unp(float v) { return vec3(floor(v / 65536.), mod(floor(v / 256.), 256.), mod(v, 256.)) / 128.; } // a stripe's colour as a share of the body's
vec3 lin(vec3 c) { return c * c * (c * .305 + .682) + c * .0125; }
// a ray against a box and against an egg, both round the origin: the distance, or 1e3
float hbox(vec3 o, vec3 d, vec3 b, out vec3 n) { vec3 m = 1. / d, k = abs(m) * b, a = -m * o - k, e = -m * o + k; float t = max(max(a.x, a.y), a.z), f = min(min(e.x, e.y), e.z); n = -sign(d) * step(a.yzx, a) * step(a.zxy, a); return t > f || f < 0. ? 1e3 : max(t, 0.); }
float hegg(vec3 o, vec3 d, vec3 r) { o /= r; d /= r; float a = dot(d, d), b = dot(o, d), c = dot(o, o) - 1., h = b * b - a * c; return h < 0. ? 1e3 : (-b - sqrt(h)) / a; }
vec3 outSide(vec3 d) { return uSkyC * (d.y > 0. ? 1. : mix(.42, 1., exp(d.y * 9.))); }
// where a dot of the car is in the world, and what is mirrored there in direction R: the platforms' floors and roofs with their lamps, else the sky and the ground; b: how blurred
vec3 wAt() { return cameraPosition - (vec4(vViewPosition, 0.) * viewMatrix).xyz; } vec3 wDir(vec3 v) { return (vec4(v, 0.) * viewMatrix).xyz; }
float bar(float x, float w, float b) { return clamp((w + b - abs(x)) / (2. * b), 0., 1.) * min(1., (w + .5 * b) / (b + .5 * w)); }
vec3 surr(vec3 W, vec3 R, float b) { vec3 c = uSkyC * (R.y > 0. ? vec3(mix(1.28, .80, sqrt(R.y))) : mix(vec3(.44, .44, .40), vec3(1.28), exp(R.y * mix(22., 7., min(1., b * 28.))))); if (uAl.z <= 0.) return c; vec2 q = W.xz - uAx.xy, a = vec2(uAx.w, -uAx.z) * -1.; float s = dot(q, uAx.zw), w = dot(q, a), ds = dot(R.xz, uAx.zw), dw = dot(R.xz, a), day = 1. - uNt, T = 90.; vec3 o = c;
  for (int i = 0; i < 3; i++) { vec4 I = uIs[i]; if (I.w <= 0.) continue; float up = step(0., R.y), t = ((up > .5 ? I.z + I.w : I.z) - W.y) / R.y; if (t <= 0. || t > T) continue; float x = abs(w + dw * t - I.x), z = s + ds * t, e = .05 + b * t, k = smoothstep(I.y + .3 * up + e, I.y + .3 * up - e, x) * step(uAl.x, z) * step(z, uAl.y); if (k <= 0.) continue;
    vec3 f = up > .5 ? vec3(.055, .058, .056) * (.35 + day) : mix(vec3(.40, .385, .36), vec3(.62, .46, .07), bar(x - I.y + 1.05, .2, e)) * mix(.32, .62, day); // sheet roof; paving with its yellow line
    if (up > .5) { float l = I.y / 5.45, g = mix(.52, bar(fract(z / 2.5) - .5, .26, .04 + e / 2.5), smoothstep(1.4, .3, e)); f += vec3(5.2, 5.0, 4.6) * (bar(x - 1.15 * l, .06, e) + bar(x - 3.95 * l, .06, e)) * g * mix(1.2, .8, day); f = mix(f, vec3(.62, .63, .62) * mix(.35, 1., day), bar(x - I.y - .2, .1, e)); }
    o = mix(c, f, k * smoothstep(90., 45., t)); T = t; }
  return mix(c, o, uAl.z); }
// how much of the sky and of the lamps a side of the car sees: x of the open sky, y of the platform's lamps
vec2 seen(vec3 W, vec3 N) { if (uAl.z <= 0.) return vec2(1., 0.); vec2 q = W.xz - uAx.xy, a = vec2(uAx.w, -uAx.z) * -1.; float s = dot(q, uAx.zw), w = dot(q, a), nw = dot(N.xz, a), in_ = smoothstep(uAl.x - 6., uAl.x + 6., s) * smoothstep(uAl.y + 6., uAl.y - 6., s) * uAl.z; vec2 r = vec2(1., 0.);
  for (int i = 0; i < 3; i++) { vec4 I = uIs[i]; if (I.w <= 0.) continue; float to = I.x - w, near = smoothstep(I.y + 7., I.y + 2., abs(to)) * smoothstep(-.1, .55, sign(to) * nw); float h = W.y - I.z; r.x *= 1. - near * (1. - mix(.16, mix(.60, .80, clamp(h / 2.6, 0., 1.)), smoothstep(-.35, .5, h))); r.y += near * smoothstep(-.4, .7, h) * (.75 + .35 * clamp(N.y, -.5, 1.)); }
  return mix(vec2(1., 0.), r, in_); }
// the pane itself: green-grey tint, and what stands outside mirrored in it, stronger at a flat angle
vec3 glaze(vec3 c, vec3 D, vec3 n) { float f = pow(1. - clamp(abs(dot(D, n)), 0., 1.), 4.), r = .06 + .64 * f; vec3 W = wAt(), N = normalize(wDir(normalize(vNormal))), V = normalize(W - cameraPosition); return c * vec3(.70, .82, .78) * (1. - r) * uLit + surr(W, reflect(V, N), .004) * r * (uAl.z > 0. ? 1. : 1. - uNt * .5); }
// the windscreen: curved glass, so the body's own smooth normals
vec3 glazeW(vec3 c) { vec3 W = wAt(), N = normalize(wDir(normalize(vNormal))), V = normalize(W - cameraPosition); float r = .09 + .66 * pow(1. - clamp(abs(dot(V, N)), 0., 1.), 4.); return c * vec3(.70, .82, .78) * (1. - r) * uLit + surr(W, reflect(V, N), .004) * r * (uAl.z > 0. ? 1. : 1. - uNt * .5); }
// what the ray sees from the pane at P (car's inside frame) in direction D; far: how much of this is finer than a pixel
vec3 saloonIn(vec3 P, vec3 D, float px) {
  float WI = uB.x - .15, FL = 1.35, CE = FL + 2.3, xr0 = vW.x - .08, N = vW.z, pit = vW.y;
  D.z = abs(D.z) < .04 ? (D.z < 0. ? -.04 : .04) : D.z; D.y = abs(D.y) < 1e-3 ? 1e-3 : D.y; D.x = abs(D.x) < 1e-3 ? 1e-3 : D.x;
  float na = floor(vS.y / 10000.), nb = floor(mod(vS.y, 10000.) / 1000.), sw = mod(vS.y, 1000.) / 1000., sd = sign(P.z);
  float tw = (-sd * WI - P.z) / D.z, ty = ((D.y > 0. ? CE : FL) - P.y) / D.y, xe = D.x > 0. ? xr0 + (N - .35) * pit : xr0 - .7, tx = max((xe - P.x) / D.x, 0.), t = min(min(tw, ty), tx); vec3 h = P + D * t, col;
  if (t == tw) { col = uWall * .98; float i = clamp(floor((h.x - vW.x) / pit + .5), 0., N - 1.); if (rbx(vec2(h.x - vW.x - i * pit, h.y - ${WY.toFixed(3)}), vec2(.32, .4), .15) < 0.) col = outSide(D) / max(uIn, .05); else if (h.y > FL + 1.8) col = uWall * .62; }
  else if (t == ty) col = D.y > 0. ? mix(uWall * .85, vec3(1.7, 1.62, 1.45), smoothstep(.2, .12, abs(abs(h.z) - .3))) : uFlo * .5;
  else col = uWall * .7;
  vec3 n; for (float e = -1.; e < 2.; e += 2.) { float q = hbox(P - vec3(P.x, FL + 1.78, e * (WI - .21)), D, vec3(60., .035, .21), n); if (q < t) { t = q; col = uWall * (n.y < -.5 ? .30 : n.y > .5 ? .8 : .62); } } // the racks
  for (int k = 0; k < 5; k++) { float fk = float(k); if (fk >= na + nb) break; float zc = fk < na ? -WI + .075 + sw * (fk + .5) : WI - .075 - sw * (na + nb - fk - .5), th = (zc - P.z) / D.z, w2 = sw * .5 - .015; if (th < 0.) continue;
    float i = floor((P.x + D.x * th + .25 - xr0) / pit + .5); if (i < 0. || i >= N) continue; vec3 O = P - vec3(xr0 + i * pit, FL, zc);
    vec3 o = O - vec3(-.33, .78, 0.), d = D; o.x += o.y * .27; d.x += d.y * .27; float q = hbox(o, d, vec3(.065, .40, w2), n); // the back, leaning
    float y = o.y + d.y * q, z = o.z + d.z * q; if (q < t && rbx(vec2(y, z), vec2(.40, w2), .075) < .004) { t = q; col = vSc; if (n.x > 0. && y > .16 && abs(z) < w2 * .85 || n.x < 0. && y > .27 && abs(z) < w2 * .85) col = vHc; col *= n.y > .5 ? 1.35 : n.x > 0. ? 1.15 : n.x < 0. ? .95 : .7; if (n.x < 0.) { float g = rbx(vec2(y + .06, z), vec2(.17, w2 * .80), .03); col = mix(col, vec3(.30, .305, .31), smoothstep(px, -px, g)); col *= 1. - .55 * smoothstep(.012 + px, .004, abs(g)); } else col *= .82 + .18 * smoothstep(w2, w2 * .55, abs(z)); }
    q = hbox(O - vec3(-.02, .40, 0.), D, vec3(.25, .08, w2), n); if (q < t) { t = q; col = vSc * (n.y > .5 ? .95 : .5); }
    vec4 A, B; if (vS.x < 0.) { float r = fract(sin(i * 12.9 + fk * 78.2 + vW.x * 3.7) * 43758.5); A = r < .34 ? vec4(fract(r * 37.), fract(r * 71.), fract(r * 113.), .88) : vec4(0.); A.rgb = A.rgb * .6 + .1; B = vec4(.12, .09, .08, .8); }
    else { ivec2 c = ivec2(int(i) * 10 + k * 2, int(vS.x + .5)); A = texelFetch(tOcc, c, 0); B = texelFetch(tOcc, c + ivec2(1, 0), 0); }
    if (A.a > .1) { float H = A.a * 1.9, hy = .42 + H * .42; vec3 c = vec3(-.21, hy, 0.), e = vec3(-.17, hy - .42, 0.); q = hegg(O - e, D, vec3(.13, .30, .205)); if (q > 0. && q < t) { t = q; float u = (O.y + D.y * q - e.y) / .3; col = lin(A.rgb) * (.5 + .4 * u); }
      q = hegg(O - c, D, vec3(.105, .135, .09)); if (q > 0. && q < t) { t = q; vec3 m = O + D * q - c; col = m.y > .035 || m.x < .02 ? lin(B.rgb) * (.75 + 2.5 * max(m.y, 0.)) + .01 : mix(vec3(.30, .16, .10), vec3(1., .72, .56), B.a * 1.35 - .35) * .82; } } }
  { float hy = P.y + D.y * t - FL; col *= mix(.30, 1., smoothstep(-.1, 1.15, hy)); } // darker towards the floor, between the rows
  vec3 avg = mix(uWall * .55, vSc * .38, .45); return mix(col, avg, smoothstep(.035, .13, px)); }
// behind the windscreen: ceiling, back wall with its door, desk, and who sits at it
vec3 cabIn(vec3 P, vec3 D) { float ex = uCab.x, yd = uCab.y - .52; D.y = abs(D.y) < 1e-3 ? 1e-3 : D.y; D.x = abs(D.x) < 1e-3 ? 1e-3 : D.x; D.z = abs(D.z) < 1e-3 ? 1e-3 : D.z; float t = D.x < 0. ? (ex - 1.35 - P.x) / D.x : 30., q = ((D.z > 0. ? 1.3 : -1.3) - P.z) / D.z; vec3 c = vec3(.40, .39, .36), h = P + D * t;
  if (abs(h.z - .1) < .36) c = vec3(.27, .27, .26); if (q > 0. && q < t) { t = q; c = vec3(.30, .30, .29); } q = ((D.y > 0. ? max(uCab.y + .85, P.y) : yd) - P.y) / D.y; if (q < t) { t = q; c = D.y > 0. ? vec3(.34, .34, .33) : P.x + D.x * q > ex + .15 ? vec3(.035, .038, .042) : vec3(.09, .09, .1); }
  vec3 n, s = vec3(ex - .22, uCab.y - .28, -uCab.z); q = hbox(P - s, D, vec3(.06, .38, .24), n); if (q < t) { t = q; c = vec3(.05, .055, .07); }
  if (uCab.w > .5) { vec3 b = vec3(ex + .02, uCab.y - .50, -uCab.z), e = vec3(ex + .03, uCab.y, -uCab.z); q = hegg(P - b, D, vec3(.16, .34, .24)); if (q > 0. && q < t) { t = q; c = vec3(.025, .035, .075); } q = hegg(P - e, D, vec3(.11, .14, .095)); if (q > 0. && q < t) { t = q; c = P.y + D.y * q > e.y + .045 ? vec3(.03, .04, .08) : vec3(.62, .42, .32); } }
  return c * .6; }`;
const F1 = `
#include <map_fragment>
{ vec3 Pg = vGP; vec2 fd = fwidth(Pg.xy); float px = max(max(fd.x, fd.y), 1e-4), az = abs(Pg.z);
#ifdef USE_MAP
  { float v = vMapUv.y / uStv.x, y = 1. - v, w = max(fwidth(y), 1e-5); if (v < 1.) for (int i = 0; i < 4; i++) { vec4 S = uSt[i]; if (S.y <= S.x) break; diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * unp(S.z), clamp((y - S.x) / w + .5, 0., 1.) * clamp((S.y - y) / w + .5, 0., 1.)); } } // the stripes, sharp from any distance
#endif
#ifdef CARLEAF
  float dd = -1.; vec2 dc = Pg.xy - vec2(vW.x, ${((DY0 + DY1) / 2).toFixed(3)});
#else
  float dx1 = abs(Pg.x - uDx.x), dx2 = abs(Pg.x - uDx.y), k = dx1 < dx2 ? 0. : 1.; vec2 dc = vec2(Pg.x - (k < .5 ? uDx.x : uDx.y), Pg.y - ${((DY0 + DY1) / 2).toFixed(3)}); float dd = az > uB.x * .8 ? rbx(dc, vec2(uDx.z, ${((DY1 - DY0) / 2).toFixed(3)}), ${DR}) : 1.;
#ifdef CAROPEN
  { float o = k < .5 ? (Pg.z > 0. ? vD.x : vD.y) : (Pg.z > 0. ? vD.z : vD.w); if (dd < 0. && o > 0.) discard; }
#endif
  if (az > uB.x * .8) { diffuseColor.rgb *= 1. - .62 * (1. - smoothstep(.005, .005 + max(px, .004), abs(dd))) * min(1., .012 / px); // the rubber round the door
    vec2 sl = abs(dc - vec2(0., -${((DY1 - DY0) / 2 + .03).toFixed(3)})); if (sl.x < uDx.z * .8 && sl.y < .022) diffuseColor.rgb = vec3(.03); // the step under it
  }
#endif
  if (az > uB.x * .8 && gl_FrontFacing) { float fl = vW.w < 0. ? -1. : 1., g = 9., xi = Pg.x * fl, i = 0.; bool win = false;
#ifndef CARLEAF
    i = clamp(floor((xi - vW.x) / vW.y + .5), abs(vW.w) - 1., vW.z - 1.); g = rbx(vec2(xi - vW.x - i * vW.y, Pg.y - ${WY.toFixed(3)}), uWin.xy, uWin.z); win = true;
#endif
    if (dd < 0.) { g = rbx(dc - vec2(0., uDw.z + 1.35 - ${((DY0 + DY1) / 2).toFixed(3)}), uDw.xy, uDw.w); win = false; }
    float rim = 1. - smoothstep(0., max(px, .003), g - .022); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.022, .024, .027), rim); gG = clamp(.5 - g / px, 0., 1.);
    if (gG > 0.) { vec3 D = normalize(Pg - vGC); D.xz *= fl; vec3 P = vec3(Pg.x * fl, Pg.y, Pg.z * fl); float sh = smoothstep(0., -.05, g + .012); // the edge of the opening lies in its own shade
      if (win) { if (px < .03) { vec3 ax = dFdx(Pg), ay = dFdy(Pg); ax.xz *= fl; ay.xz *= fl; vec3 C = vGC; C.xz *= fl; gI = vec3(0.); int n = px < .012 ? 4 : 2; for (int k = 0; k < n; k++) { vec2 o = k == 0 ? vec2(-.125, -.375) : k == 1 ? vec2(.125, .375) : k == 2 ? vec2(.375, -.125) : vec2(-.375, .125); vec3 p = P + ax * o.x + ay * o.y; gI += saloonIn(p, normalize(p - C), px); } gI /= float(n); } else gI = saloonIn(P, D, px); // smooth edges: several looks for every dot
        if (vS.x >= 0.) { float bl = texelFetch(tOcc, ivec2(200 + int(i) * 2 + (P.z > 0. ? 1 : 0), int(vS.x + .5)), 0).r * .82, yb = 3.03 - bl; if (P.y > yb) gI = uWall * .5; } }
      else { vec3 h = P + D * ((D.z > 0. ? 1.4 : -1.4) - P.z) / D.z; gI = uWall * (h.y > 3.3 ? 1.2 : .55); }
      gI = glaze(gI * uIn * mix(.35, 1., sh), D, vec3(0., 0., sign(Pg.z) * fl)); } } }
diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.012, .016, .017), gG);`;
const F2 = `
#include <roughnessmap_fragment>
#ifdef CARLEAD
#ifdef USE_ROUGHNESSMAP
{ vec2 nu = vec2(vRoughnessMapUv.x, (1. - vRoughnessMapUv.y) / .75); if (uCabU.y > 0. && nu.y < 1. && texelRoughness.g < .11 && (nu.x > uCabU.x && nu.x < uCabU.y && nu.y < .235 || nu.x > .1 && nu.x < .23 && nu.y > .3 && nu.y < .55) && gl_FrontFacing) { gG = 1.; vec3 D = normalize(vGP - vGC); gI = glazeW(cabIn(vGP, D) * mix(uIn, .16, uNt)); diffuseColor.rgb = vec3(.012, .016, .017); } }
#endif
#endif
#ifdef CARLEAD
#ifdef USE_EMISSIVEMAP
if (vMapUv.y / uStv.x > 1.) { float m = texture2D(emissiveMap, vEmissiveMapUv).r, c = 0.; if (m > .01) { for (int k = 0; k < 8; k++) { float q = float(k) * .785398; c += textureLod(emissiveMap, vEmissiveMapUv + vec2(cos(q) * 5.2 / 1024., sin(q) * 4. / 512.), 1.).r; } c = smoothstep(.42, .97, c / 8.); gL = m; gLc = c; diffuseColor.rgb = mix(diffuseColor.rgb, mix(vec3(.07, .075, .08), vec3(.80, .80, .76), c * c), m); roughnessFactor = mix(roughnessFactor, .08, m); } } // a headlamp: a dark bowl, bright in the middle, behind clear glass
#endif
#endif
roughnessFactor = mix(roughnessFactor, .045, gG);`;
// the light round the car: less sky under a roof, next to nothing in the gap beside the platform; the lamps; and the paint's own mirror, with the slight waves of the sheet
const F3 = `
vec3 gW = wAt(), gN = normalize(wDir(geometryNormal)); vec2 gS = seen(gW, gN); iblIrradiance *= gS.x; irradiance *= mix(1., gS.x, .7); radiance *= 0.; iblIrradiance += vec3(1., .97, .92) * PI * gS.y * mix(.10, .20, uNt);`;
const F4 = `
{ vec3 V = normalize(gW - cameraPosition), N = normalize(gN + vec3(0., 1., 0.) * (.0032 * sin(vGP.x * 1.7 + sin(vGP.y * 2.1)) + .0012 * sin(vGP.x * 5.3 + vGP.y * 1.7)) * smoothstep(-.8, .2, -abs(gN.y))); float F = (.045 + .955 * pow(1. - clamp(-dot(V, N), 0., 1.), 5.)) * (1. - gG) * smoothstep(.75, .4, roughnessFactor); outgoingLight = outgoingLight * (1. - F) + min(surr(gW, reflect(V, N), .035), vec3(6.)) * F * uLit; }
`;
// kind: 'b' closed car, 'o' car with a door open (the openings are cut), 'q' a door leaf. own: writes alpha 0, so the speed blur leaves it sharp
export const CARM = new WeakMap();
export function patchCar(m, C, kind = 'b', own = false) { CARM.set(m, C); const U = { ...CU, ...C.U }; if (C.burnt) U.uLit = { value: 0 };
  m.defaultAttributeValues = { aW: [-8, 1.04, 0, 1], aS: [-1, 22440, 0x4e6a8a, 0xf1efe9], aD: [0, 0, 0, 0] }; m.defines = { ...(m.defines || {}), ...(C.lead ? { CARLEAD: 1 } : {}), ...(kind === 'o' ? { CAROPEN: 1 } : kind === 'q' ? { CARLEAF: 1 } : {}) };
  m.onBeforeCompile = s => { Object.assign(s.uniforms, U); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>' + VP).replace('#include <project_vertex>', '#include <project_vertex>' + VM);
    s.fragmentShader = s.fragmentShader.replace('#include <clipping_planes_pars_fragment>', '#include <clipping_planes_pars_fragment>' + FP).replace('#include <map_fragment>', F1).replace('#include <roughnessmap_fragment>', F2).replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\nmetalnessFactor *= 1. - gG;').replace('#include <lights_fragment_maps>', '#include <lights_fragment_maps>' + F3).replace('#include <opaque_fragment>', F4 + '#include <opaque_fragment>').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance = mix(totalEmissiveRadiance, gI, gG); totalEmissiveRadiance = mix(totalEmissiveRadiance, totalEmissiveRadiance * mix(.3, 1.5, gLc) + vec3(.95, .93, .84) * gLc * gLc * .7, gL);');
    if (own) s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', '#include <opaque_fragment>\ngl_FragColor.a = 0.0;'); }; m.customProgramCacheKey = () => 'car' + (C.lead ? 1 : 0) + kind + (own ? 'own' : ''); return m; }
// the numbers of one series. dx: middles of its doors (one or two), dw2: half their width, cab: [x and height of the driver's eyes, how far left]
export function carInfo(key, lead, { Wd, Hb, dx, dw2, wall, floor, cab }) { const W = winOf(key), V = (...a) => ({ value: a.length === 2 ? new THREE.Vector2(...a) : a.length === 3 ? new THREE.Vector3(...a) : new THREE.Vector4(...a) }), c = CABU[{ N700A: 'N700S', N700K: 'N700S', N700KM: 'N700S', H5: 'E5' }[key] || key];
  return { lead, U: { uB: V(Wd / 2, 0, 0, 0), uWin: V(W.w, W.h, W.r), uDw: V(...W.dw), uDx: V(dx[0], dx[1] ?? 99, dw2), uWall: { value: new THREE.Color(wall) }, uFlo: { value: new THREE.Color(floor) }, uCab: V(cab[0], cab[1], cab[2], 1), uCabU: c ? V(...c) : V(0, 0), uLit: { value: 1 }, uSt: { value: [0, 1, 2, 3].map(() => new THREE.Vector4()) }, uStv: V(1, 0, 0, 0) } }; }
// the stripes of a series, from the numbers texFor used to paint them with; vs: how much of the picture's height is the body's
export function stripesTo(C, sp, vs) { const c = new THREE.Color(), b = new THREE.Color(sp.body), L = [...(sp.roof !== sp.body ? [[0, sp.roofTo || .2, sp.roof]] : []), ...sp.stripes]; C.U.uStv.value.x = vs; C.U.uSt.value.forEach((v, i) => { const q = L[i]; if (!q) return v.set(0, 0, 0, 0); c.set(q[2]); const k = m => Math.min(255, Math.round(c[m] / Math.max(b[m], .02) * 128)); v.set(q[0], q[1], k('r') * 65536 + k('g') * 256 + k('b'), 0); }); }
