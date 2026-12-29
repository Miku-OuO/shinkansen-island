// Sharp ground round the viewer. Every block of the near map carries an aerial photo of about 2 m a dot. Over it lie two windows that move along
// with the viewer, 8 x 8 photo tiles each: zoom 17 (about 1 m a dot, 2 km wide) and zoom 18 (about .5 m, 1 km wide), the finest the map has too.
// A tile always goes to the same place in its texture (its number modulo 8), so moving on only replaces the tiles that fell behind, one small picture
// at a time, and nothing is ever built again. Only tiles in view and near enough to show more than the photo below are asked for. A new tile fades
// in, one that falls behind fades out first, and towards a missing neighbour a tile thins out, so no edge and no jump shows.
import * as THREE from 'https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js';
const N = 8, S = N * 256, URL_ = 'https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/', mod = (a, n) => ((a % n) + n) % n;
const U = { uF17: { value: null }, uF18: { value: null }, uFI: { value: null } }; let R = null, LV = [], idx = null, live = 0, moved = false, lastT = 0, stats = { got: 0, bytes: 0, up: 0, mips: 0 };
const frus = new THREE.Frustum(), pm = new THREE.Matrix4(), sph = new THREE.Sphere(), dir = new THREE.Vector3();
class Level { constructor(z, tex) { this.z = z; this.tex = tex; this.ox = this.oy = null; this.S = [...Array(N * N)].map((_, i) => ({ i, x: -1, y: -1, a: 0, ok: false, on: false, wx: 0, wy: 0, d: 1e9, want: false, job: null, bm: null })); this.dirty = 0; this.dt = 0; this.bad = new Map(); } }
export function fineInit(renderer) { if (R || !renderer.capabilities.isWebGL2 || renderer.capabilities.maxTextureSize < S || !window.createImageBitmap) return; R = renderer;
  const tex = () => { const t = new THREE.FramebufferTexture(S, S); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = Math.min(matchMedia('(pointer: coarse)').matches ? 4 : 8, renderer.capabilities.getMaxAnisotropy()); return t; };
  LV = [new Level(17, U.uF17.value = tex())]; if (!(navigator.deviceMemory && navigator.deviceMemory <= 3)) LV.push(new Level(18, U.uF18.value = tex())); for (const l of LV) renderer.initTexture(l.tex);
  idx = new THREE.DataTexture(new Uint32Array(2 * N * N * 4), 2 * N, N, THREE.RGBAIntegerFormat, THREE.UnsignedIntType); idx.internalFormat = 'RGBA32UI'; idx.needsUpdate = true; U.uFI.value = idx; }
const GL = `uniform sampler2D uF17, uF18; uniform highp usampler2D uFI; uniform vec2 uFck;
// what the window holds at this spot: u the place in its texture, x the number of the texture, id the block; answers how much of it to use
float fnA(vec2 u, int x, uvec2 id) { vec2 t = u * 8.; ivec2 s = ivec2(t); uvec4 b = texelFetch(uFI, ivec2(s.x + x * 8, s.y), 0); if (b.y != (id.x | id.y << 8) + 65536u) return 0.; if (b.x == 4294967295u) return 1.;
  vec4 c = vec4((uvec4(b.x) >> uvec4(0, 8, 16, 24)) & 255u) / 255.; vec2 f = t - vec2(s); return min(1., 4. * mix(mix(c.r, c.g, f.x), mix(c.b, c.a, f.x), f.y)); }
// only what is seen gets fetched: the finest photo alone where it is there (u and v are worked out before any branch, so neighbouring pixels agree on how fast they change)
vec3 fnMap(sampler2D m, vec2 uv) { vec2 dx = dFdx(uv), dy = dFdy(uv); float fp = sqrt(min(dot(dx, dx), dot(dy, dy))) * 1024., w7 = 0., w8 = 1. - smoothstep(1., 1.4, fp); vec2 v = clamp(uv, .0001, .9999), u = (mod(uFck, 2.) + v) * .5; vec3 c = vec3(0.); uvec2 k = uvec2(uFck);
  if (w8 > 0.) w8 *= fnA(v, 1, k & 255u); if (w8 < 1.) { w7 = 1. - smoothstep(2., 2.8, fp); if (w7 > 0.) w7 *= fnA(u, 0, (k >> 1) & 255u); if (w7 < 1.) c = texture(m, uv).rgb; if (w7 > 0.) c = mix(c, texture(uF17, u).rgb, w7); }
  return w8 > 0. ? mix(c, texture(uF18, v).rgb, w8) : c; }
`;
// m: a material whose map is the photo of the zoom 15 block x, y (the ground, and flat roofs seen from the air)
export function finePatch(m, x, y) { if (!R) return; const p = m.onBeforeCompile, k = m.customProgramCacheKey(), ck = { value: new THREE.Vector2(x % 512, y % 512) };
  m.onBeforeCompile = (s, r) => { p.call(m, s, r); for (const q in U) s.uniforms[q] = U[q]; s.uniforms.uFck = ck;
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + GL).replace('#include <map_fragment>', 'diffuseColor.rgb *= fnMap(map, vMapUv);'); };
  m.customProgramCacheKey = () => k + 'fine'; m.needsUpdate = true; }
function drop(l, q) { if (q.job) { q.job.ac.abort(); q.job = null; live--; } if (q.bm) { q.bm.close && q.bm.close(); q.bm = null; } }
function load(l, q) { const x = q.wx, y = q.wy, j = q.job = { ac: new AbortController() }; live++; const end = () => { if (q.job !== j) return false; q.job = null; live--; return true; };
  fetch(`${URL_}${l.z}/${x}/${y}.jpg`, { signal: j.ac.signal }).then(r => { if (!r.ok) throw r.status; return r.blob(); }).then(b => { stats.got++; stats.bytes += b.size; return createImageBitmap(b, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }); })
    .then(b => { if (end() && b.width === 256) q.bm = b; else b.close(); }).catch(e => { if (end()) { l.bad.set(x + '_' + y, performance.now() + (typeof e === 'number' ? 6e5 : 8000)); if (l.bad.size > 400) l.bad.clear(); } }); }
function put(l, q) { const gl = R.getContext(), t = R.properties.get(l.tex).__webglTexture; R.state.bindTexture(gl.TEXTURE_2D, t); for (const [k, v] of [[gl.UNPACK_FLIP_Y_WEBGL, false], [gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false], [gl.UNPACK_ALIGNMENT, 4], [gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE], [gl.UNPACK_ROW_LENGTH, 0], [gl.UNPACK_SKIP_PIXELS, 0], [gl.UNPACK_SKIP_ROWS, 0]]) gl.pixelStorei(k, v);
  gl.texSubImage2D(gl.TEXTURE_2D, 0, q.i % N * 256, (q.i / N | 0) * 256, gl.RGBA, gl.UNSIGNED_BYTE, q.bm); q.bm.close(); q.bm = null; q.x = q.wx; q.y = q.wy; q.ok = true; q.on = false; q.a = 0; l.dirty++; stats.up++; }
// once per frame. o: camera, tf(z) -> [x, y] the tile coordinates under the camera, m17: width of a zoom 17 tile in metres, h: height above the ground, gy: height of the ground,
// px: width of one pixel at 1 m, fast: metres per second the view travels, inn: seen from inside the train
export function fineStep(dt, o) { if (!R || !LV.length) return; const now = performance.now(); let ch = false;
  if (!o.hold && now - lastT > 120 || now < lastT) { /* hold: the camera flies toward the place the photos were made ready for */ lastT = now; const c = o.camera; frus.setFromProjectionMatrix(pm.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse)); c.getWorldDirection(dir); const hz = Math.hypot(dir.x, dir.z) || 1e-6;
    for (const l of LV) { const hi = l.z === 18, m = hi ? o.m17 / 2 : o.m17, [tx, ty] = o.tf(l.z), far = Math.min(m * (o.inn ? 1.6 : 2.7), dir.y < 0 ? o.h * hz / -dir.y : 1e9), cx = tx + dir.x / hz * far / m, cy = ty + dir.z / hz * far / m; // the middle of the window: what the viewer looks at, or somewhat ahead
      if (l.ox === null || Math.abs(cx - l.ox - N / 2) > .8 || Math.abs(cy - l.oy - N / 2) > .8) { l.ox = Math.round(cx) - N / 2; l.oy = Math.round(cy) - N / 2; moved = true; }
      const off = o.fast > (hi ? 200 : 700) || hi && (o.inn && o.fast > 33 || o.save), lim = (hi ? 1.4 : 2.8) * o.m17 / 256 / o.px; // beyond this distance the coarser photo already fills the pixels
      for (const q of l.S) { const wx = l.ox + mod(q.i % N - l.ox, N), wy = l.oy + mod((q.i / N | 0) - l.oy, N); if (wx !== q.wx || wy !== q.wy) { drop(l, q); q.wx = wx; q.wy = wy; }
        if (q.ok && q.x === wx && q.y === wy) { q.want = false; continue; } const dx = (wx + .5 - tx) * m, dz = (wy + .5 - ty) * m, r = m * .71, d = Math.hypot(Math.max(0, Math.hypot(dx, dz) - r), o.h); q.d = d; sph.center.set(c.position.x + dx, o.gy, c.position.z + dz); sph.radius = r + 25;
        q.want = !off && d < lim && (d < r || frus.intersectsSphere(sph)); if (!q.want && q.job && off) drop(l, q); } }
    if (live < 8) { const W = []; for (const l of LV) for (const q of l.S) if (q.want && !q.job && !q.bm) { const b = l.bad.get(q.wx + '_' + q.wy); if (b && now < b) continue; W.push([q.d + (l.z === 18 ? o.m17 * .7 : 0), l, q]); } W.sort((a, b) => a[0] - b[0]); for (const [, l, q] of W.slice(0, 8 - live)) load(l, q); } }
  let up = o.rush ? 6 : 2, mip = 1; /* of the two textures one a frame gets its smaller sizes made anew */ for (const l of LV) { let more = false;
    for (const q of l.S) { const here = q.ok && q.x === q.wx && q.y === q.wy; if (!here && q.a > 0 || here && q.on && q.a < 1) { q.a = Math.max(0, Math.min(1, q.a + dt / (here ? .45 : -.2))); ch = true; }
      if (q.bm && q.a <= 0) { if (up > 0) { up--; put(l, q); ch = true; } else more = true; } }
    if (l.dirty) { l.dt += dt; if (mip && (l.dirty >= 12 || l.dt > .15 && !more)) { mip = 0; const gl = R.getContext(); R.state.bindTexture(gl.TEXTURE_2D, R.properties.get(l.tex).__webglTexture); gl.generateMipmap(gl.TEXTURE_2D); stats.mips++; l.dirty = 0; l.dt = 0; for (const q of l.S) if (q.ok) q.on = true; } } }
  if (ch || moved) { moved = false; const D = idx.image.data; LV.forEach((l, n) => { const at = (x, y) => { if (x < l.ox || y < l.oy || x >= l.ox + N || y >= l.oy + N) return 0; const q = l.S[mod(y, N) * N + mod(x, N)]; return q.ok && q.x === x && q.y === y ? q.a : 0; };
      for (const q of l.S) { const k = ((q.i / N | 0) * 2 * N + q.i % N + n * N) * 4; if (!q.ok || q.a <= 0) { D[k + 1] = 0; continue; } // x: how much is there at each corner, y: which block it belongs to
        if (q.x === q.wx && q.y === q.wy) q.c = [[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([a, b]) => Math.min(q.a, at(q.x + a, q.y), at(q.x, q.y + b), at(q.x + a, q.y + b))); const f = q.x === q.wx && q.y === q.wy ? 1 : q.a, c = (q.c || [0, 0, 0, 0]).map(v => Math.round(255 * Math.min(1, v * f)));
        D[k] = (c[0] | c[1] << 8 | c[2] << 16 | c[3] << 24) >>> 0; D[k + 1] = ((q.x >> 3) & 255 | ((q.y >> 3) & 255) << 8) + 65536; } }); idx.needsUpdate = true; } }
export function fineStat() { return { ...stats, live, lv: LV.map(l => [l.z, l.S.filter(q => q.ok && q.x === q.wx && q.y === q.wy && q.a >= 1).length, l.S.filter(q => q.want).length]) }; }
export const fineBusy = () => live > 0 || LV.some(l => l.dirty || l.S.some(q => q.bm || q.want || q.ok && q.on && q.a < 1 && q.x === q.wx));
