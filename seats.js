// Seats modelled in Blender (tools/seat): one file for each kind, with the soft parts, the plastics and a map of the light that falls on
// the cloth, folds and seams included. A row of seats is put together here from an end seat, a middle seat and the armrests; the parts keep
// the numbers that moves.js moves them by, and near and far versions carry the same things under the same light.
import * as T from 'https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js';
const V = 4, url = f => new URL('./seats/' + f + '?v=' + V, import.meta.url).href;
// which kinds there are: the file of the shape and the light, the cloths; w: another colour for the wood, h: for the piece at the head
const S8 = { file: '800', w: [1.2, 1.2, 1.25] }, SK = { file: 'KM', w: [1.25, 1.27, 1.4] };
export const KIT = { N700S: { cloth: ['n7s'] }, KMn: { cloth: ['kmY'] }, 'KM:C': { ...SK, cloth: ['kmC', 'wood'] }, 'KM:G': { ...SK, cloth: ['kmG', 'wood'] }, 'KM:B': { ...SK, cloth: ['kmB', 'wood'] },
  N700Kr: { cloth: ['kGold'] }, N700Kn: { cloth: ['kRed'] }, 'N700Kn:N': { file: 'N700Kn', cloth: ['kNavy'] }, 500: { cloth: ['s5'] },
  800: { ...S8, cloth: ['flora', 'wood'] }, '800:red': { ...S8, cloth: ['plainR', 'wood'] }, '800:check': { ...S8, cloth: ['check', 'wood'] }, '800:ivy': { ...S8, cloth: ['ivy', 'wood'] }, '800:hide': { ...S8, cloth: ['hideB', 'wood'], w: [.98, .72, .50], h: [.93, .72, .50] },
  E5: { cloth: ['e5a', 'e5b'] }, E6: { cloth: ['e6'] }, E7: { cloth: ['e7r', 'e7d'] }, E8: { cloth: ['e8'] },
  N700Sg: { cloth: ['n7g'] }, N700Kg: { cloth: ['kgA', 'kgB'] }, E5g: { cloth: ['e5gA', 'e5gB'] }, E6g: { cloth: ['e6g'] }, E7g: { cloth: ['e7gA', 'e7gB'] }, E8g: { cloth: ['e8g'] }, E5s: { cloth: ['e5sA'] }, E7s: { cloth: ['e7sA'] } };
// all colours go a little toward the middle (the power .88, in the pictures of the cloths already), so that dark cloth keeps its threads and folds in the dim light of a car
const LIN = Float32Array.from({ length: 256 }, (_, i) => { const c = i / 255; return (c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4) ** .88; }), hexL = c => new T.Color(LIN[c >> 16 & 255], LIN[c >> 8 & 255], LIN[c & 255]);
const got = new Map(), files = new Map(), tiles = new Map(), mats = {}, once = (M, k, f) => { let p = M.get(k); if (!p) { p = f(); p.catch(() => M.delete(k)); M.set(k, p); } return p; };
const pic = (f, o = {}) => new Promise((ok, no) => new T.TextureLoader().load(url(f), t => { t.colorSpace = o.srgb ? T.SRGBColorSpace : T.NoColorSpace; if (o.srgb) t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = o.srgb ? 8 : 4; ok(t); }, undefined, no));
const cloth = k => once(tiles, k, () => pic(k + '.webp', { srgb: 1 }));
const shape = f => once(files, f, () => Promise.all([fetch(url(f + '.bin')).then(r => { if (!r.ok) throw Error(r.status); return r.arrayBuffer(); }), pic(f + '.webp')]).then(async ([b, light]) => { const n = new DataView(b).getUint32(0, true), h = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))), o = 4 + n, S = {};
  for (const [near, name, nv, nt, at] of h.sets) { let a = o + at; const g = (C, k) => { const r = new C(b, a, k); a += r.byteLength + (-r.byteLength & 3); return r; }; S[(near ? 'n' : 'f') + name] = { nv, nt, p: g(Int16Array, nv * 3), l: g(Uint16Array, nv * 2), t: g(Int16Array, nv * 2), i: g(Uint16Array, nt * 3), n: g(Int8Array, nv * 3), c: g(Uint8Array, nv * 3), pt: g(Uint8Array, nv), k: g(Uint8Array, nv) }; }
  return { S, light, mask: h.mask ? await pic(f + 'm.webp') : null, h }; }));
export const kitOf = k => { const q = got.get(k); return q && q.K || null; };
export function loadKit(k) { const D = KIT[k]; if (!D) return Promise.resolve(null); let q = got.get(k); if (q) return q.p; q = { K: null }; got.set(k, q); const fail = e => { got.delete(k); console.warn('seats', k, e); return null; };
  q.p = Promise.all([shape(D.file || k), ...D.cloth.map(cloth)]).then(([G, map, mapB]) => (q.K = { k, ...G.h, ...G, map, mapB, w: D.w, hd: D.h })).catch(fail); return q.p; }
// b: the bag (interior.js) that collects the row; set: one part of the kit at height 0, place z, mirrored for the other end of a row
export function put(b, K, near, set, z, mir, pt, cellUV) { const s = K.S[(near ? 'n' : 'f') + set]; if (!s) return; const o = b.P.length / 3, f = mir ? -1 : 1, arm = set.startsWith('arm'); // (the post an armrest hangs on stays when it folds up)
 
  for (let v = 0; v < s.nv; v++) { const a = v * 3, k = s.k[v]; b.P.push(s.p[a] / 1e4, s.p[a + 1] / 1e4, f * s.p[a + 2] / 1e4 + z); b.N.push(s.n[a] / 127, s.n[a + 1] / 127, f * s.n[a + 2] / 127); const hd = K.hd && s.pt[v] === 2 ? K.hd : null; b.C.push(LIN[s.c[a]] * (hd ? hd[0] : 1), LIN[s.c[a + 1]] * (hd ? hd[1] : 1), LIN[s.c[a + 2]] * (hd ? hd[2] : 1));
    if (k > 1) { const [u0, v0, u1, v1] = cellUV(k); b.U.push(u0 + (u1 - u0) * s.t[v * 2] / 8192, v0 + (v1 - v0) * s.t[v * 2 + 1] / 8192); b.B.push(2); } else { b.U.push(f * s.t[v * 2] / 8192, s.t[v * 2 + 1] / 8192); b.B.push(k); }
    const l = s.l[v * 2]; if (l > 65500) b.L.push(l - 65536, l - 65536); /* -1: a hard part, -2: one covered with the second cloth */ else b.L.push(l / 65000, s.l[v * 2 + 1] / 65000); if (b.T) b.T.push(s.pt[v] === 101 || arm && !s.pt[v] ? 0 : s.pt[v] === 100 ? pt : pt + s.pt[v]); }
  for (let t = 0; t < s.nt * 3; t += 3) mir ? b.I.push(o + s.i[t], o + s.i[t + 2], o + s.i[t + 1]) : b.I.push(o + s.i[t], o + s.i[t + 1], o + s.i[t + 2]); }
// the light that was worked out in Blender takes the place of most of the page's own: the shape of the shadows comes from the map, how
// bright and what colour it is (day, night, tunnel) still from the lamps of the car
export function kitMat(K, sheet) { if (mats[K.k]) return mats[K.k]; const m = new T.MeshLambertMaterial({ vertexColors: true, map: K.map }), B = K.mapB ? 1 : 0, M = K.mask ? 1 : 0, u = { tPrint: { value: sheet }, tLit: { value: K.light }, tB: { value: K.mapB || null }, tMask: { value: K.mask }, rB: { value: K.mt[0] / K.mt[1] }, wB: { value: new T.Vector3(...(K.w || [1, 1, 1])) }, c1: { value: hexL(K.c1 || 0) }, c2: { value: hexL(K.c2 || 0) }, kGn: { value: +K.gain.toFixed(2) } /* a number of the kit's, not text in the shader: all kits share theirs */ };
  m.onBeforeCompile = s => { Object.assign(s.uniforms, u); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float fb; attribute vec2 lu; varying float vFb; varying vec2 vLu;').replace('#include <uv_vertex>', '#include <uv_vertex>\nvFb = fb; vLu = lu;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vFb; varying vec2 vLu; uniform sampler2D tPrint, tLit, tB, tMask; uniform float rB, kGn; uniform vec3 wB, c1, c2;').replace('#include <map_fragment>', `vec4 tx2 = vec4( 0.0 ); if ( vFb > 1.5 ) tx2 = texture2D( tPrint, vMapUv ); else if ( vFb > 0.5 ) { vec3 cA; vec2 uB = vMapUv * rB;
${M ? 'vec3 mk = texture2D( tMask, vLu ).rgb * step( 0.0, vLu.x );' : ''}${B ? ` if ( vLu.x < -1.5${M ? ' || mk.r > 0.5' : ''} ) cA = texture2D( tB, uB ).rgb * wB; else` : ''} cA = texture2D( map, vMapUv ).rgb; // one of the two cloths, never both
${M ? 'cA = mix( mix( cA, c1, mk.g ), c2, mk.b );' : ''} diffuseColor.rgb *= cA; }`)
      .replace('#include <color_fragment>', '#include <color_fragment>\nif ( vFb > 1.5 ) { if ( tx2.a < 0.35 ) discard; diffuseColor.rgb = tx2.rgb * vColor; }')
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>\n{ float sl = 1.0; if ( vLu.x > -0.5 ) { sl = texture2D( tLit, vLu ).r; sl *= sl * kGn; } vec3 up = ambientLightColor;
#if NUM_HEMI_LIGHTS > 0
up += mix( hemisphereLights[ 0 ].groundColor, hemisphereLights[ 0 ].skyColor, 0.9 );
#endif
#if NUM_DIR_LIGHTS > 0
up += directionalLights[ 0 ].color * 0.8;
#endif
reflectedLight.indirectDiffuse = up * BRDF_Lambert( diffuseColor.rgb ) * sl; reflectedLight.directDiffuse *= 0.22; }`); };
  m.userData.tl = K.mt[0]; m.customProgramCacheKey = () => 'seatkit' + B + M; return (mats[K.k] = m); }
