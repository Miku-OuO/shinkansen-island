// 新幹線島：光影先在 Blender 算好的地方（目前是名古屋站月台上的一段：駅弁店、地板、柱子、屋頂）。成品在 real/，做法在 tools/real/。
//
// Nothing here is lit by the page's lamps. How much light reaches a place was worked out beforehand (Cycles, bounces included) and is kept apart by where
// it comes from: r the sky, g the tubes under the roof, b the lamps of the shop. The page only mixes the three after the time of day. Sunshine is worked
// out from the shape of the roof, reflections come from one picture of the surroundings kept in the same three parts. No shadow map is read.
import * as THREE from 'https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js';

const V = 1, url = f => new URL('./real/' + f + '?v=' + V, import.meta.url).href;
export const RU = { uSky: { value: new THREE.Vector3(1, 1, 1) }, uLamp: { value: new THREE.Vector3(.5, .5, .46) }, uShop: { value: new THREE.Vector3(1, .9, .74) }, uSunC: { value: new THREE.Vector3() }, uSunW: { value: new THREE.Vector3(0, 1, 0) } };
Object.defineProperty(RU, 'feet', { value: [] }); Object.defineProperty(RU, 'on', { value: 0, writable: true }); for (const k of ['ok', 'gate']) Object.defineProperty(RU, k, { value: null, writable: true }); // where people stand near the eye, for the shade at their feet; on: such a place is in sight

const VS = `#include <common>
#include <fog_pars_vertex>
attribute vec4 lit; varying vec2 vU; varying vec3 vP, vN, vE; varying vec4 vL; uniform vec3 uEye;
void main() { vec4 p = vec4(position, 1.); vec3 n = normal;
#ifdef USE_INSTANCING
p = instanceMatrix * p; n = mat3(instanceMatrix) * n;
#endif
vP = p.xyz; vN = n; vU = uv; vL = lit; vec4 mvPosition = viewMatrix * modelMatrix * p; gl_Position = projectionMatrix * mvPosition; vE = uEye;
#include <fog_vertex>
}`;
const FS = `#include <common>
#include <fog_pars_fragment>
precision highp float; varying vec2 vU; varying vec3 vP, vN, vE; varying vec4 vL;
uniform sampler2D map, nmap, lmap; uniform samplerCube emap; uniform vec3 uSky, uLamp, uShop, uSunC, uCap, uSun, uEc; uniform float uEcap; uniform vec2 uZone, uSteel; uniform vec4 uNb;
vec3 mixL(vec3 e) { return e.r * uSky + e.g * uLamp + e.b * uShop; }
// the surroundings seen from p along r, blurred after how rough the surface is; the picture was taken before the shop, the other side of the platform is the same turned round
vec3 round1(vec3 p, vec3 r, float lod) { vec3 a = (vec3(16., 4.75, 5.9) - p) / r, b = (vec3(-16., -.02, -5.9) - p) / r, m = max(a, b); vec3 d = normalize(p + r * min(min(m.x, m.y), m.z) - uEc); vec3 c = textureLod(emap, d, lod).rgb; return mixL(c * c * uEcap); }
vec3 around(vec3 p, vec3 r, float rough) { float lod = log2(1. + 300. * rough * rough); r += step(abs(r), vec3(1e-4)) * 1e-4; vec3 f = vec3(-1., 1., -1.); float k = smoothstep(-.7, .7, p.z); vec3 c = vec3(0.); if (k > .002) c += k * round1(p, r, lod); if (k < .998) c += (1. - k) * round1(p * f, r * f, lod); return c; }
// does the sun reach p: out under our roof's edge, over the roof across the track, past the shop and the pillars
float sunny(vec3 p) { if (uSun.y < .02) return 0.; float z = abs(uSun.z) + 1e-4, sd = sign(uSun.z), d = 5.78 - p.z * sd, y0 = p.y + uSun.y * d / z; vec2 nb = sd > 0. ? uNb.xy : uNb.zw; float y1 = p.y + uSun.y * (nb.x - p.z * sd) / z, w = .02 + .012 * d / z; float v = (1. - smoothstep(4.28 - w, 4.28 + w, y0)) * smoothstep(nb.y - .12, nb.y + .12, y1); if (v < .004) return 0.;
  vec3 q = p + uSun * .02, i = 1. / (uSun + step(abs(uSun), vec3(1e-4)) * 1e-4), a = (vec3(-3.14, -.1, -1.34) - q) * i, b = (vec3(3.14, 3.02, 1.34) - q) * i, lo = min(a, b), hi = max(a, b); if (max(max(lo.x, lo.y), lo.z) < min(min(hi.x, hi.y), hi.z) && min(min(hi.x, hi.y), hi.z) > .03) return 0.;
  vec2 u = normalize(uSun.xz); for (int k = 0; k < 4; k++) { vec2 c = vec2(k < 2 ? -6.25 : 6.25, (k == 0 || k == 2) ? -2.45 : 2.45) - p.xz; float t = dot(c, u); if (t > .3) v *= smoothstep(.15, .19 + .01 * t, abs(c.x * u.y - c.y * u.x)); } return v; }
void main() {
  vec3 n0 = normalize(vN), v = vE - vP, base, lt; float far1 = length(v); v /= far1; float rough, em = 0., cav = 1.;
#ifdef FLOOR
  vec2 uv = vP.xz / 1.2; vec4 t = texture2D(map, uv), l = texture2D(lmap, vec2(vP.x / uZone.x * .5 + .5, vP.z / uZone.y * .5 + .5)); vec3 nt = texture2D(nmap, uv).rgb; float row = floor(vP.z / .1), id = floor((vP.x + mod(row, 2.) * .1) / .2); float h = fract(sin(dot(vec2(id, row), vec2(12.9898, 78.233))) * 43758.5453);
  base = t.rgb * (.90 + .15 * h) * mix(vec3(.84, .82, .79), vec3(1.03), l.a); base = mix(base, base * vec3(1.06, 1.05, 1.02), step(.965, h)); rough = clamp(t.a + .10 * (.5 - l.a) + .08 * (h - .5), .2, 1.); vec2 g = (nt.rg * 2. - 1.) * 1.05; vec3 n = normalize(vec3(g.x + (h - .5) * .010, 1., -g.y + (fract(h * 7.3) - .5) * .010)); cav = nt.b; lt = mixL(l.rgb * l.rgb * uCap); float f0 = .045; vec3 sp = vec3(f0);
#else
  vec4 t = texture2D(map, vU); base = t.rgb; rough = t.a; em = vL.a; vec3 n = n0; vec3 sp = vec3(.04);
#ifdef BANDS
  { vec3 a = dFdx(vP), b = dFdy(vP); vec2 c = dFdx(vU), d = dFdy(vU); if (far1 < 9.) { float fd = smoothstep(9., 6., far1); vec3 nt = textureGrad(nmap, vU, c, d).rgb; cav = mix(1., nt.b, fd); float D = c.x * d.y - c.y * d.x; vec3 T = (a * d.y - b * c.y) * sign(D), B = (b * c.x - a * d.x) * sign(D); float lT = length(T), lB = length(B); if (lT > 1e-9 && lB > 1e-9) { vec2 g = (nt.rg * 2. - 1.) * fd; n = normalize(n0 + T / lT * g.x - B / lB * g.y); } } }
  if (vU.y > uSteel.x && vU.y < uSteel.y) { sp = min(vec3(1.), base * 1.1 + .06); base *= .5; }
#endif
  lt = mixL(vL.rgb * vL.rgb * uCap);
#endif
  lt *= cav; vec3 dl = n0 * .5 + vec3(0., .75, 0.); lt *= clamp(1. + .8 * dot(n - n0, dl), .3, 1.6);
  if (uSunC.r > .001) { float nl = dot(n, uSun) * step(0., dot(n0, uSun)); if (nl > 0.) lt += uSunC * nl * sunny(vP); }
  float nv = clamp(dot(n, v), 0., 1.), k = pow(1. - nv, 5.) * (1. - .75 * rough); vec3 F = sp + (max(vec3(1. - rough), sp) - sp) * k; float oc = smoothstep(0., .55, dot(vec3(.5), sqrt(max(lt, 0.)))) * cav;
  vec3 c = base * lt; if (rough < .6 || k > .12) c += F * around(vP, reflect(-v, n), rough) * oc; /* what is dull shows no picture of the surroundings worth looking up */ c = mix(c, t.rgb * 1.5, em);
  gl_FragColor = vec4(c, 1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
#include <fog_fragment>
}`;
const GS = FS.replace(/void main\(\) \{[\s\S]*/, `void main() { vec3 n = normalize(vN), v = normalize(vE - vP); float f = .04 + .96 * pow(1. - abs(dot(n, v)), 5.); vec3 c = around(vP, reflect(-v, n), .06) * min(1., f * .75 + .005); gl_FragColor = vec4(c, .03 + f * .5);
#include <tonemapping_fragment>
#include <colorspace_fragment>
#include <fog_fragment>
}`);

let KIT = null;
// the round picture of the surroundings becomes the six sides of a cube: looking something up in it then takes no angles
async function cube(im) { const W = im.width, H = im.height, N = W / 4, c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0); const P = g.getImageData(0, 0, W, H).data, F = [(a, b) => [1, b, -a], (a, b) => [-1, b, a], (a, b) => [a, 1, -b], (a, b) => [a, -1, b], (a, b) => [a, b, 1], (a, b) => [-a, b, -1]];
  const T = []; for (const f of F) { await new Promise(q => setTimeout(q, 4)); /* one side at a time, or the picture stops */ const o = new Uint8Array(N * N * 4); for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const [x, y, z] = f((i + .5) / N * 2 - 1, 1 - (j + .5) / N * 2), u = (.5 + Math.atan2(x, -z) / (2 * Math.PI)) * W - .5, v = (.5 - Math.asin(y / Math.hypot(x, y, z)) / Math.PI) * H - .5, x0 = Math.floor(u), y0 = Math.floor(v), fx = u - x0, fy = v - y0, q = (j * N + i) * 4, X = [(x0 + W) % W, (x0 + 1 + W) % W], Y = [Math.max(0, y0), Math.min(H - 1, y0 + 1)]; for (let k = 0; k < 3; k++) o[q + k] = (P[(Y[0] * W + X[0]) * 4 + k] * (1 - fx) + P[(Y[0] * W + X[1]) * 4 + k] * fx) * (1 - fy) + (P[(Y[1] * W + X[0]) * 4 + k] * (1 - fx) + P[(Y[1] * W + X[1]) * 4 + k] * fx) * fy; o[q + 3] = 255; } T.push(new THREE.DataTexture(o, N, N)); }
  const t = new THREE.CubeTexture(T); t.format = THREE.RGBAFormat; t.type = THREE.UnsignedByteType; t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.flipY = false; t.needsUpdate = true; return t; }
export function loadReal() {
  if (KIT) return KIT; const tex = (f, srgb, rep, o = {}) => new Promise((ok, no) => Object.assign(new THREE.TextureLoader(), { flip: !!o.flip }).load(url(f), t => { t.flipY = !!o.flip; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; if (o.wrapX) t.wrapS = THREE.RepeatWrapping; t.anisotropy = o.an ?? 4; t.premultiplyAlpha = false; ok(t); }, undefined, no));
  return KIT = Promise.all([fetch(url('real.json')).then(r => r.json()), fetch(url('real.bin')).then(r => r.arrayBuffer()), tex('tile.webp', 1, 1), tex('tileN.webp', 0, 1, { an: 2 }), tex('trim.webp', 1, 1), tex('trimN.webp', 0, 1, { an: 1 }), tex('goods.webp', 1, 0, { an: 2 }), tex('floorL.webp', 0, 0, { flip: 1, an: 1 }), fetch(url('envL.webp')).then(r => r.blob()).then(b => createImageBitmap(b, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' })).then(cube)]).then(([J, B, tile, tileN, trim, trimN, goods, fl, env]) => {
    const G = {}; for (const [n, m] of Object.entries(J.mesh)) { const g = new THREE.BufferGeometry(), s = m.scale; const p = new THREE.BufferAttribute(new Int16Array(B, m.pos, m.count * 4), 4, true); g.setAttribute('position', p); g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(B, m.nor, m.count * 4), 4, true)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(B, m.uv, m.count * 2), 2)); g.setAttribute('lit', new THREE.BufferAttribute(new Uint8Array(B, m.lit, m.count * 4), 4, true)); g.setIndex(new THREE.BufferAttribute(new (m.wide ? Uint32Array : Uint16Array)(B, m.idx, m.index), 1)); if (m.split) g.addGroup(0, m.split, 0); if (m.index > m.split) g.addGroup(m.split, m.index - m.split, 1); g.userData.s = s; G[n] = g; }
    const own = { uSun: { value: new THREE.Vector3(0, 1, 0) }, uEye: { value: new THREE.Vector3() }, uCap: { value: new THREE.Vector3(...J.cap) }, uEcap: { value: J.envcap }, uEc: { value: new THREE.Vector3(...J.env) }, uZone: { value: new THREE.Vector2(...J.zone) }, uSteel: { value: new THREE.Vector2(...J.steel) }, uNb: { value: new THREE.Vector4(34, 12, 13.4, 4.8) }, emap: { value: env }, ...RU };
    const mk = (def, u, o = {}) => { const m = new THREE.ShaderMaterial({ uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), ...own, ...u }, vertexShader: VS, fragmentShader: o.fs || FS, defines: def, fog: true, ...o.p }); return m; };
    const bands = mk({ BANDS: 1 }, { map: { value: trim }, nmap: { value: trimN } }), things = mk({}, { map: { value: goods } });
    const shade = new THREE.ShaderMaterial({ vertexShader: 'varying vec2 q; void main() { q = position.xz * 2.; gl_Position = projectionMatrix * viewMatrix * modelMatrix * instanceMatrix * vec4(position, 1.); }', fragmentShader: 'varying vec2 q; void main() { float d = dot(q, q); if (d > 1.) discard; float a = .34 * pow(1. - d, 2.) + .42 * smoothstep(.10, .0, d); gl_FragColor = vec4(vec3(1. - a), 1.); }', blending: THREE.MultiplyBlending, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: 0, polygonOffsetUnits: -2, toneMapped: false });
    return { J, G, own, shade, tex: [tile, tileN, trim, trimN, goods, fl, env], mat: [bands, things], floor: mk({ FLOOR: 1 }, { map: { value: tile }, nmap: { value: tileN }, lmap: { value: fl } }, {}), edge: [mk({ BANDS: 1 }, { map: { value: trim }, nmap: { value: trimN } })], glass: mk({}, {}, { fs: GS, p: { transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor } }) };
  });
}
// one such place: M puts it into the station's group
export class Real {
  constructor(K, M, g) { this.K = K; this.g = new THREE.Group(); const G = this.g; G.matrixAutoUpdate = false; G.matrix.copy(M); G.userData.real = 1; const { J } = K, T = (x, r, s) => new THREE.Matrix4().makeTranslation(x, 0, 0).multiply(new THREE.Matrix4().makeRotationY(r)).multiply(new THREE.Matrix4().makeScale(s, s, s));
    const add = (n, mat, L, o = 0) => { const m = new THREE.InstancedMesh(K.G[n], mat, L.length); L.forEach((q, i) => m.setMatrixAt(i, q)); m.matrixAutoUpdate = false; m.renderOrder = o; m.frustumCulled = true; m.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 2.2, 0), n === 'bay' || n === 'edge' ? 14.5 : 3.8); G.add(m); return m; }, two = s => [T(0, 0, s), T(0, Math.PI, s)]; this.sides = two(4);
    add('stall', K.mat, two(4), -4); this.near = add('near', K.mat, two(4), -4); this.far = add('far', K.mat, two(4), -4); add('glass', K.glass, two(4), 3); add('bay', K.mat, [T(-6.25, 0, 8), T(6.25, 0, 8)], -4); add('edge', K.edge[0], [T(0, 0, 16).setPosition(0, .012, 0)], -3);
    const f = new THREE.PlaneGeometry(J.zone[0] * 2, J.zone[1] * 2).rotateX(-Math.PI / 2); f.setAttribute('lit', new THREE.BufferAttribute(new Uint8Array(16), 4, true)); const q = new THREE.Mesh(f, K.floor); q.renderOrder = -3; q.position.y = .008; /* thin layers lie millimetres above one another; a slope offset would let them show through walls when seen from the side */ q.matrixAutoUpdate = false; q.updateMatrix(); G.add(q); g.add(G); this.inv = new THREE.Matrix4(); this.v = new THREE.Vector3(); this.m = new THREE.Matrix4();
    const s = this.feet = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), K.shade, 48); s.frustumCulled = false; s.count = 0; s.renderOrder = 1; G.add(s); G.updateMatrixWorld(true); }
  frame(eye) { const o = this.K.own, G = this.g; this.inv.copy(G.matrixWorld).invert(); o.uEye.value.copy(eye).applyMatrix4(this.inv); o.uSun.value.copy(RU.uSunW.value).transformDirection(this.inv); const d = Math.hypot(Math.max(0, Math.abs(o.uEye.value.x) - 3), o.uEye.value.z, o.uEye.value.y - 1.5); G.visible = d < 260; this.near.visible = d < 11; if (d < 11) { const z = o.uEye.value.z, one = Math.abs(z) > 1.35 && Math.abs(o.uEye.value.x) < 40; if (one !== this.one || one && z > 0 !== this.front) { this.one = one; this.front = z > 0; const M = this.sides; this.near.setMatrixAt(0, M[one && z < 0 ? 1 : 0]); this.near.setMatrixAt(1, M[one && z < 0 ? 0 : 1]); this.near.count = one ? 1 : 2; this.near.instanceMatrix.needsUpdate = true; } } /* the goods on the far side are behind the wall */ this.far.visible = d >= 11; RU.on = d < 45;
    const F = RU.feet, q = this.v, S = this.feet; let n = 0; for (let i = 0; i < F.length && n < 48; i += 3) { q.set(F[i], F[i + 1], F[i + 2]).applyMatrix4(this.inv); if (Math.abs(q.y) > .3 || Math.abs(q.x) > 12.6 || Math.abs(q.z) > 5.5) continue; S.setMatrixAt(n++, this.m.makeScale(1.05, 1, 1.05).setPosition(q.x, .026, q.z)); } F.length = 0; S.count = n; S.visible = n > 0; if (n) S.instanceMatrix.needsUpdate = true; }
  dispose() { RU.on = 0; RU.feet.length = 0; const K = this.K; for (const t of K.tex) t.dispose(); for (const k in K.G) K.G[k].dispose(); for (const m of this.g.children) m.dispose && m.dispose(); } // the pictures go up to the graphics chip again when you come back
}
