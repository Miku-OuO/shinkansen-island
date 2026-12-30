// How finely a thing is drawn, one rule for the whole page. What counts is how large it is on the screen (distance and zoom together) and how near it lies
// to the middle of the picture, now or a moment from now: nobody looks straight at the edges, but whatever comes to the middle is clear by the time the view
// stops. Nothing is ever blurred; the edges only lose detail too fine to notice. In three3d.js: DW = the world outside, DC = the inside of a car.
//
//   DW.px(x, y, z, r)      width on the screen, in points of the page, of a thing r metres in radius; less towards the edge; 0 behind you
//   DW.focus(x, y, z)      1 in the middle of the picture, down to .45 at its edge; for rules that go by metres: distance / DW.zoom / DW.focus(...)
//   level(px, [90, 30, 8], was)   which of the finer shapes to show: 0 finest, 3 below the last limit. was = the one shown now; it changes back later than it changed
//   DW.sees(x, y, z, r)    whether anything of it can be in the picture
//   DW.people(crowd, m)    leaves out the parts of people nobody can see (m metres more, for their shadows)
//   sole(instancedMesh)    for a shape drawn in several instanced drawings: always use it there
//   DW.small(root, lim)    leaves out single small pieces under root narrower than lim points; DW.all(root) brings them back
import * as THREE from 'https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js';
const S = new THREE.Sphere(), M = new THREE.Matrix4(), V = new THREE.Vector3(), W = new THREE.Vector3();
const AHEAD = .3, EDGE = .55; // seconds the view is thought on; how much less counts at the edge
export function level(px, lim, was = -1) { let i = 0; while (i < lim.length && px < lim[i] * (was >= 0 && was <= i ? .85 : 1)) i++; return i; }
export class View {
  constructor() { this.eye = new THREE.Vector3(); this.look = new THREE.Vector3(0, 0, -1); this.next = new THREE.Vector3(0, 0, -1); this.turn = new THREE.Vector3(); this.half = .5; this.k = 600; this.zoom = 1; this.F = new THREE.Frustum(); this.t = 0; this.on = false; }
  // once per picture, when the camera stands where it will be drawn from. h: height of the picture in points, q: 1 or less when the graphics chip has too much to do, zoom: how many times nearer the view has been drawn
  frame(cam, h, q = 1, zoom = cam.zoom || 1) { const t = performance.now(), dt = (t - this.t) / 1000; this.t = t; cam.updateMatrixWorld(); this.eye.setFromMatrixPosition(cam.matrixWorld); cam.getWorldDirection(V); const f = cam.getEffectiveFOV() * Math.PI / 360;
    if (dt > 0 && dt < .2) { W.copy(V).sub(this.look).divideScalar(dt); this.turn.lerp(W, 1 - Math.exp(-dt * 12)); } else this.turn.set(0, 0, 0); this.look.copy(V); W.copy(this.turn).multiplyScalar(AHEAD).clampLength(0, .6); this.next.copy(V).add(W).normalize();
    this.half = f; this.zoom = Math.max(1, zoom); this.k = h / (2 * Math.tan(f)) * (cam.zoom || 1) * q; this.F.setFromProjectionMatrix(M.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); this.on = true; }
  focus(x, y, z) { const a = x - this.eye.x, b = y - this.eye.y, c = z - this.eye.z, d = Math.sqrt(a * a + b * b + c * c) || 1, l = this.look, n = this.next, q = Math.max(a * l.x + b * l.y + c * l.z, a * n.x + b * n.y + c * n.z) / d; let s = (Math.acos(Math.max(-1, Math.min(1, q))) / this.half - .4) / .6; s = s < 0 ? 0 : s > 1 ? 1 : s * s * (3 - 2 * s); return 1 - EDGE * s; }
  px(x, y, z, r) { const a = x - this.eye.x, b = y - this.eye.y, c = z - this.eye.z, d = Math.sqrt(a * a + b * b + c * c); return d < r * 1.2 ? 1e4 : 2 * r / d * this.k * this.focus(x, y, z); }
  sees(x, y, z, r) { S.center.set(x, y, z); S.radius = r; return this.F.intersectsSphere(S); }
  // crowd: a FolkCrowd (folk.js), with the things people carry (people.js) in crowd.old. A part of the body is one drawing for everybody who has it: it is skipped when none of them is in the picture
  people(C, more = 0) { const g = C.g; if (!g.visible) return; const cars = C.old.cars.value, go = (o, n, a, st, car) => { let see = false; for (let i = 0; i < n && !see; i++) { const k = i * st; V.set(a[k], a[k + 1] + .85, a[k + 2]).applyMatrix4(cars[car(a, k)] || cars[0]).applyMatrix4(g.matrixWorld); see = this.sees(V.x, V.y, V.z, 1.15 + more); } o.visible = see; };
    const see = (x, y, z, c) => { V.set(x, y + .85, z).applyMatrix4(cars[c] || cars[0]).applyMatrix4(g.matrixWorld); return this.sees(V.x, V.y, V.z, 1.15 + more); };
    if (C.F && C.F.many) C.F.pack(see); else if (C.F) for (const l of C.F.L.values()) if (l.n) go(l.o, l.n, l.a, 12, FCAR); for (const q of C.old.k.values()) if (q.n) go(q.m, q.n, q.a, 40, OCAR); }
  small(root, lim) { let L = root.userData.small; const now = performance.now(); if (!L || now - L.t > 1500) { const old = L; L = root.userData.small = []; L.t = now; root.traverse(o => { if (!o.isMesh || o.isInstancedMesh || o.isSkinnedMesh || o.userData.gq || !o.frustumCulled) return; const g = o.geometry; if (!g.boundingSphere) { if (performance.now() - now > 1.5) { L.t = 0; return; } g.computeBoundingSphere(); } /* the rest in the next picture */ if (g.boundingSphere.radius * o.matrixWorld.getMaxScaleOnAxis() < .6) L.push(o); }); if (old) for (const o of old) if (o.userData.lm !== undefined && !L.includes(o)) show(o); }
    for (const o of L) { S.copy(o.geometry.boundingSphere).applyMatrix4(o.matrixWorld); const c = S.center, hid = o.userData.lm !== undefined, p = this.px(c.x, c.y, c.z, S.radius); if (hid ? p > lim * 1.15 : p < lim) hid ? show(o) : (o.userData.lm = o.layers.mask, o.layers.mask = 0); } }
  all(root) { const L = root.userData.small; if (!L) return; for (const o of L) show(o); root.userData.small = null; } }
// Several instanced drawings of one shape share its numbers, but each needs a list of its own of where they lie: with one list for all, it is written anew for every drawing in every picture
export function sole(im) { const g = im.geometry, o = new THREE.BufferGeometry(); if (!g.boundingSphere) g.computeBoundingSphere(); o.index = g.index; Object.assign(o.attributes, g.attributes); o.groups = g.groups; o.drawRange = g.drawRange; o.boundingSphere = g.boundingSphere; o.boundingBox = g.boundingBox; o.userData = g.userData; o.src = g; im.geometry = o;
  const all = () => o.dispose(); g.addEventListener('dispose', all); /* the shape itself is given back: for all of them */ im.addEventListener('dispose', () => { g.removeEventListener('dispose', all); o.index = null; o.attributes = {}; o.dispose(); }); /* only this drawing: the numbers belong to the shape and stay */ return im; }
const show = o => { if (o.userData.lm !== undefined) { o.layers.mask = o.userData.lm; delete o.userData.lm; } }, FCAR = (a, k) => Math.floor(a[k + 4] / 1024), OCAR = (a, k) => Math.floor(a[k + 5]);
