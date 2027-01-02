// The driver's cab made in Blender (KITS: which series have one): shapes, light and photographed surfaces from cabs/ (tools/cab). Everything that stands still is one drawing with one shader:
// the light was worked out beforehand in three parts (daylight through the windows, the ceiling lamp, the screens' glow) and is only mixed here; the surfaces lie in one stack of pictures.
import * as T from 'https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js';
const V = 4, url = f => new URL('./cabs/' + f + '?v=' + V, import.meta.url).href, wait = t => new Promise(r => setTimeout(r, t));
const NMV = 60; export const CR = { uSky: { value: new T.Vector3(1, 1, 1) }, uLamp: { value: new T.Vector3(.3, .29, .27) }, uScr: { value: new T.Vector3(.03, .045, .06) }, uM: { value: new T.Matrix4() }, uEye: { value: new T.Vector3() },
  uMvP: { value: Array.from({ length: NMV }, () => new T.Vector4(0, 0, 0, 0)) }, uMvA: { value: Array.from({ length: NMV }, () => new T.Vector4(0, 0, 0, 0)) } }; // small parts that move: what they turn about (w: 0 the car's length, 1 upright) and how far they are moved (w: turned)
const VS = `
uniform mat4 uM; uniform vec4 uMvP[${NMV}], uMvA[${NMV}]; attribute vec2 uvL; attribute vec4 col; attribute float pn; varying vec3 vP, vN, vC; varying vec2 vL; varying vec2 vT; flat varying int vK; flat varying float vO;
void main() { vO = 0.; vec4 p = vec4(position * 4., 1.); vec3 n0 = normal; int a = int(col.a * 255. + .5), m = int(pn + .5);
  if (m > 0) { vec4 P = uMvP[m], A = uMvA[m]; float c = cos(A.w), s = sin(A.w); vec3 r = p.xyz - P.xyz; if (P.w < .5) { r.xy = mat2(c, s, -s, c) * r.xy; n0.xy = mat2(c, s, -s, c) * n0.xy; } else { vO = smoothstep(.85, 1.4, abs(A.w)); r.xz = mat2(c, -s, s, c) * r.xz; n0.xz = mat2(c, -s, s, c) * n0.xz; } p.xyz = P.xyz + r + A.xyz; }
  vec4 q = uM * p; vP = q.xyz; vN = mat3(uM) * n0; vL = uvL; vC = pow(col.rgb, vec3(2.2)); vK = a; vT = uv;
  gl_Position = projectionMatrix * modelViewMatrix * p; }`, FS = `
precision highp sampler2DArray; uniform sampler2DArray surf; uniform sampler2D light; uniform samplerCube env; uniform vec3 uSky, uLamp, uScr, uEye, uG; varying vec3 vP, vN, vC; varying vec2 vL; varying vec2 vT; flat varying int vK; flat varying float vO;
#ifdef SHEET
uniform sampler2D map;
#endif
const float RG[7] = float[7](.50, .36, .95, .80, .42, .72, .5);
void main() { vec3 l = texture2D(light, vL).rgb; l *= l * uG; l.rg = pow(l.rg, vec2(.50)) * vec2(.60, .56); /* eyes get used to the dark corners */ l = max(l, vec3(.15, .19, .03) * vO); /* a cabinet's door that stands open: its back was in the dark when the light was worked out */ vec3 N = normalize(vN), v = normalize(uEye - vP); if (dot(N, v) < 0.) N = -N; vec3 c = vC; float ro = .55, me = 0.; vec3 n = N;
#ifdef SHEET
  c = texture2D(map, vT).rgb; ro = .28; float lit = 0.;
  #ifdef LIVE
  lit = smoothstep(.34, .6, max(c.r, max(c.g, c.b)) - min(c.r, min(c.g, c.b))); // what is lit in a full colour shines by itself
  #endif
#else
  vec4 s = texture(surf, vec3(vT, float(vK))); c *= min(s.r * 2., 1.7); ro = clamp(RG[vK] * s.a * 2., .12, 1.); me = vK == 4 ? 1. : 0.;
  // the surface's small bumps: which way the pattern runs is read from how it changes across the screen
  vec3 dx = dFdx(vP), dy = dFdy(vP); vec2 tx = dFdx(vT), ty = dFdy(vT); vec3 a = cross(dy, N), b = cross(N, dx), t = a * tx.x + b * ty.x, w = a * tx.y + b * ty.y; float k = max(dot(t, t), dot(w, w)); if (k > 0.) { vec2 h = (s.gb * 2. - 1.) * 1.1; n = normalize(N + (t * h.x + w * h.y) / sqrt(k)); }
#endif
  { vec3 q = fwidth(N); ro = min(1., sqrt(ro * ro + dot(q, q) * .8)); } // on a sharp bend the shine is spread, or its edge sparkles
  // daylight comes from the windscreen, the lamp from above: bumps turned toward them are brighter
  const vec3 D = vec3(0., .42, -.907), U = vec3(0., .94, .34); vec3 I = uSky * (l.r * clamp(1. + 1.5 * (dot(n, D) - dot(N, D)), .4, 1.7)) + uLamp * (l.g * clamp(1. + 1.5 * (dot(n, U) - dot(N, U)), .4, 1.7)) + uScr * l.b;
  if (vK == 6) { gl_FragColor = vec4(c * (uLamp * 2.6 + .12) + c * I * .3, 1.); } else {
  vec3 e = textureLod(env, reflect(-v, n), 1. + ro * 4.2).rgb; e *= e * 4. * uG; float f = pow(1. - max(dot(n, v), .12), 5.); vec3 F = mix(vec3(.04), c, me) + (1. - ro) * (1. - ro) * f * .85, S = uSky * e.r + uLamp * e.g + uScr * e.b; float oc = clamp(dot(I, vec3(.6)) * 3. + .12, 0., 1.); // where little light gets in, little is mirrored
  gl_FragColor = vec4(c * I * (1. - .75 * me) + S * F * oc, 1.);
  #ifdef SHEET
  gl_FragColor.rgb += c * lit * .36;
  #endif
  }
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`;
const KITS = { N700S: 'n700s', N700K: 'n700s', N700A: 'n700s', N700KM: 'n700s', E5: 'e5', H5: 'e5', E8: 'e8', E6: 'e6', E7: 'e7', W7: 'e7', '500': '500', '800': '800' }, CLOTH = { e5: 'e5', e6: 'e5', e7: 'e7', e8: 'e8', '500': 'e8', '800': 'e8' }; // the N700 of Kyushu and Sanyo and the kamome have the N700S's cab. CLOTH: seats and floors of their own (tools/cab/surf2.py)
export const kitName = ser => KITS[ser] || ''; let SHT = null; // the drawn labels are the same picture for all
export function loadCab(renderer, name) { if (!renderer.capabilities.isWebGL2) return null; const pic = f => fetch(url(f)).then(r => r.blob()).then(b => createImageBitmap(b, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }));
  return Promise.all([fetch(url(name + '.bin')).then(r => new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()), pic(name + 'L.webp'), pic('surf.webp'), SHT ? null : pic('sheet.webp'), CLOTH[name] ? pic(CLOTH[name] + 's.webp') : null]).then(async ([B, li, su, sh, s2]) => {
    const n = new DataView(B).getUint32(0, true), J = JSON.parse(new TextDecoder().decode(new Uint8Array(B, 4, n))), o = 4 + n;
    const N = 512, L = su.height / N, D = new Uint8Array(N * N * 4 * L), cv = document.createElement('canvas'); cv.width = N * 4; cv.height = N; const g = cv.getContext('2d', { willReadFrequently: true }); // four grey pictures side by side become the four parts of one
    for (let k = 0; k < L; k++) { await wait(6); if (s2 && k > 0 && k < 4) g.drawImage(s2, 0, -(k - 1) * N); else g.drawImage(su, 0, -k * N); const p = g.getImageData(0, 0, N * 4, N).data; for (let y = 0; y < N; y++) for (let x = 0, q = (k * N + y) * N * 4, r = y * N * 16; x < N; x++, q += 4, r += 4) { D[q] = p[r]; D[q + 1] = p[r + N * 4]; D[q + 2] = p[r + N * 8]; D[q + 3] = p[r + N * 12]; } } su.close();
    const A = new T.DataArrayTexture(D, N, N, L); A.format = T.RGBAFormat; A.type = T.UnsignedByteType; A.wrapS = A.wrapT = T.RepeatWrapping; A.generateMipmaps = true; A.minFilter = T.LinearMipmapLinearFilter; A.magFilter = T.LinearFilter; A.anisotropy = 2; A.needsUpdate = true;
    const tex = (b, srgb) => { const t = new T.Texture(b); t.flipY = false; t.colorSpace = srgb ? T.SRGBColorSpace : T.NoColorSpace; t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; t.anisotropy = srgb ? 4 : 1; t.needsUpdate = true; return t; }, lt = tex(li), st = SHT || (SHT = tex(sh, 1));
    const [cn, co] = J.cube, cb = new T.CubeTexture(Array.from({ length: 6 }, (_, f) => { const p = new Uint8Array(cn * cn * 4), q = new Uint8Array(B, o + co + f * cn * cn * 3, cn * cn * 3); for (let i = 0; i < cn * cn; i++) { p[i * 4] = q[i * 3]; p[i * 4 + 1] = q[i * 3 + 1]; p[i * 4 + 2] = q[i * 3 + 2]; p[i * 4 + 3] = 255; } const t = new T.DataTexture(p, cn, cn, T.RGBAFormat); t.needsUpdate = true; return t; })); cb.format = T.RGBAFormat; cb.type = T.UnsignedByteType; cb.colorSpace = T.NoColorSpace; cb.generateMipmaps = true; cb.minFilter = T.LinearMipmapLinearFilter; cb.magFilter = T.LinearFilter; cb.flipY = false; cb.needsUpdate = true;
    const lc = document.createElement('canvas'); [lc.width, lc.height] = LIVE; const live = { c: lc, t: new T.CanvasTexture(lc) }; live.t.flipY = false; live.t.colorSpace = T.SRGBColorSpace; live.t.anisotropy = 4;
    const U = { ...CR, surf: { value: A }, light: { value: lt }, env: { value: cb }, uG: { value: new T.Vector3(...J.gain) } }, mk = d => { const m = new T.ShaderMaterial({ uniforms: d.LIVE ? { ...U, map: { value: live.t } } : d.SHEET ? { ...U, map: { value: st } } : U, vertexShader: VS, fragmentShader: FS, defines: d.LIVE ? { SHEET: 1, LIVE: 1 } : d, side: T.DoubleSide }); m.userData = { keep: 1, cab: 1 }; return m; }, M = mk({}), MS = mk({ SHEET: 1 }), ML = mk({ SHEET: 1, LIVE: 1 }), G = {};
    for (const [k, c, ix, p, big] of J.sets) { await wait(1); const q = new T.BufferGeometry(); let a = o + p; const at = (nm, X, s, w, nr) => { q.setAttribute(nm, new T.BufferAttribute(new X(B.slice(a, a + c * s * w)), s, nr)); a += c * s * w; }; at('position', Int16Array, 4, 2, true); { const A = q.attributes.position.array, k = new Uint8Array(c); for (let i = 0; i < c; i++) k[i] = A[i * 4 + 3]; q.setAttribute('pn', new T.BufferAttribute(k, 1)); } /* which moving part a point belongs to */ at('normal', Int8Array, 4, 1, true); at('uvL', Uint16Array, 2, 2, true); /* cloth and boards in tiles, the sheet in parts of the whole */ at('uv', Uint16Array, 2, 2, false); at('col', Uint8Array, 4, 1, true); q.setIndex(new T.BufferAttribute(big ? new Uint32Array(B.slice(a, a + ix * 4)) : new Uint16Array(B.slice(a, a + ix * 2)), 1));
      const u = q.attributes.uv, f = new Float32Array(c * 2), d = /_/.test(k) ? 32767 : 512; for (let i = 0; i < c * 2; i++) f[i] = u.array[i] / d; q.setAttribute('uv', new T.BufferAttribute(f, 2)); { const p = q.attributes.position.array, lo = [9e9, 9e9, 9e9], hi = [-9e9, -9e9, -9e9]; for (let i = 0; i < p.length; i += 4) for (let k = 0; k < 3; k++) { const v = p[i + k] / 32767 * 4; if (v < lo[k]) lo[k] = v; if (v > hi[k]) hi[k] = v; } const b = new T.Box3(new T.Vector3(...lo), new T.Vector3(...hi)); q.boundingSphere = b.getBoundingSphere(new T.Sphere()); } q.userData.sh = 1; G[k] = q; }
    return { G, M, MS, ML, live, name, occ: J.occ && J.occ.desk ? J.occ : null, parts: new Parts(J.parts || [], J.doors), tex: [A, lt, st, cb, live.t], dispose() { for (const t of [A, lt, cb, live.t]) t.dispose(); for (const q in G) G[q].dispose(); for (const m of [M, MS, ML]) m.dispose(); } }; }).catch(e => { console.warn('cab kit', e); return null; }); }
// the switches, buttons, knobs and the telephone: each eases to where it is told to be
class Parts { constructor(L, doors) { this.D = { ...DOORS, ...doors }; this.L = L.map(([k, x, y, z, r, ...d], i) => ({ k, i: i + 1, p: new T.Vector3(x, y, z), r, w: /^(knob|cd|hd|rl)/.test(k) ? 1 : 0, d: d.length ? d : null, to: new T.Vector4(0, 0, 0, 0), hold: 0 })); this.at = Object.fromEntries(this.L.map(q => [q.k, q])); }
  use() { for (const q of this.L) CR.uMvP.value[q.i].set(q.p.x, q.p.y, q.p.z, q.w || 0); this.snap = 2; } // this cab is the one you are in now: its places go into the shader, everything stands at once where it belongs
  extra(k, p, r) { if (!this.at[k]) this.L.push(this.at[k] = { k, i: this.L.length + 1, p, r, to: new T.Vector4(0, 0, 0, 0), hold: 0 }); } // one that the page itself draws
  set(k, x, y, z, w) { const q = this.at[k]; if (q) q.to.set(x, y, z, w); }
  push(k, x, y, z) { const q = this.at[k]; if (q) { q.hold = .16; q.dn = q.d || [x, y, z]; } } // down for a moment, then up again
  open(k) { return (this.D[k] || [0, 0, 1, 0])[3]; } // how far a cabinet's door turns
  step(dt) { if (this.snap && this.snap--) { for (const q of this.L) { q.hold = 0; CR.uMvA.value[q.i].copy(q.to); } return; } for (const q of this.L) { const A = CR.uMvA.value[q.i]; if (q.hold > 0) { q.hold -= dt; A.set(...q.dn, 0); } else if (!A.equals(q.to)) { A.lerp(q.to, 1 - Math.exp(-dt * (q.k === 'phone' ? 9 : /^(cd|hd|rl)/.test(q.k) ? 6 : 26))); if (A.distanceTo ? 0 : Math.abs(A.x - q.to.x) + Math.abs(A.y - q.to.y) + Math.abs(A.z - q.to.z) + Math.abs(A.w - q.to.w) < 1e-4) A.copy(q.to); } } }
  // the part a ray in the cab's own frame comes nearest to. The doors of the cabinets count by their whole leaf (D), as it stands now; flip: the rear wall is turned left for right
  hit(ray, far = 1.7, flip = 0) { let b = null; for (const q of this.L) { if (this.D[q.k]) continue; const p = flip && /^swk/.test(q.k) ? _p.set(flip - q.p.x, q.p.y, q.p.z) : q.p, d = p.distanceTo(ray.origin); if (d > far || ray.direction.dot(_q.copy(p).sub(ray.origin)) < 0) continue; const e = ray.distanceToPoint(p) / Math.max(q.r, d * .035); if (e < 1 && (!b || e < b.e)) b = { e, k: q.k, d }; }
    for (const k in this.D) { const q = this.at[k]; if (!q) continue; const [w, h, dir] = this.D[k], a = CR.uMvA.value[q.i].w, c = Math.cos(a), s = Math.sin(a); // the leaf's own direction, turned as the shader turns it
      const v0 = dir === 'x' ? [1, 0] : [0, dir], vx = c * v0[0] + s * v0[1], vz = -s * v0[0] + c * v0[1]; const nx = -vz, nz = vx, o = ray.origin, r = ray.direction, dn = r.x * nx + r.z * nz; if (Math.abs(dn) < 1e-4) continue; const t = ((q.p.x - o.x) * nx + (q.p.z - o.z) * nz) / dn; if (!(t > 0) || t > far + .5) continue; const x = o.x + r.x * t - q.p.x, z = o.z + r.z * t - q.p.z, u = x * vx + z * vz, yy = o.y + r.y * t - q.p.y; if (u > -.01 && u < w && Math.abs(yy) < h / 2 && (!b || t < b.d - .02)) b = { e: 0, k, d: t }; }
    this.far = b ? b.d : 0; return b && b.k; } }
// the cabinets' doors: how wide and high, and which way the shut leaf runs from its hinge (1 / -1 along the car, x across it), how far it turns: the N700S's, a kit may bring its own
const DOORS = { cd0: [.43, .555, -1, 1.62], cd1: [.37, .555, 1, -1.6], hd0: [.565, .52, -1, 1.6], hd1: [.565, .80, -1, 1.6], rl0: [.32, 1.5, 'x', 1.5] }, _p = new T.Vector3(), _q = new T.Vector3();
import { LIVE } from './cabpanel.js?v=2';
const m1 = new T.Matrix4();
// one group's drawing; cab(): the cab itself, whose frame the light and the reflections are in
export function kitMesh(k, name, cab) { const out = []; for (const [n, m] of [[name, k.M], ...(name === 'static' ? [['rear', k.M]] : []), [name + '_sheet', k.MS], [name + '_live', k.ML]]) if (k.G[n]) { const o = new T.Mesh(k.G[n], m); o.onBeforeRender = (r, s, c) => { m1.copy(cab().matrixWorld).invert(); CR.uEye.value.setFromMatrixPosition(c.matrixWorld).applyMatrix4(m1); CR.uM.value.multiplyMatrices(m1, o.matrixWorld); m.uniformsNeedUpdate = true; }; out.push(o); } return out; }
// how strong each light is now. day 0..1, open 0..1 (in a tunnel little), lamp: the ceiling lamp 0..1, sky: its colour
export function cabShine(day, open, lamp, sky, glow = 1) { const s = day * open, q = CR.uSky.value; q.set(1, 1, 1); if (sky) q.set(sky.r, sky.g, sky.b).multiplyScalar(1 / Math.max(.05, (sky.r + sky.g + sky.b) / 3)).lerp(new T.Vector3(1, 1, 1), .82); q.multiplyScalar(1.9 * s + .035); if (open < .99) q.add(new T.Vector3(.105, .092, .068).multiplyScalar(1 - open)); CR.uLamp.value.set(1, .965, .90).multiplyScalar(lamp); CR.uScr.value.set(.10, .15, .19).multiplyScalar(glow); }
