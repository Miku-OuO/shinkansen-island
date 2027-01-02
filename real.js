// 新幹線島：光影先在 Blender 算好的地方（目前是名古屋站月台上的一段：駅弁店、地板、柱子、屋頂）。成品在 real/，做法在 tools/real/。
//
// Nothing here is lit by the page's lamps. How much light reaches a place was worked out beforehand (Cycles, bounces included) and is kept apart by where
// it comes from: r the sky, g the tubes under the roof, b the lamps of the shop. The page only mixes the three after the time of day. Sunshine is worked
// out from the shape of the roof, reflections come from one picture of the surroundings kept in the same three parts. No shadow map is read.
import * as THREE from 'https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js';
import { sole } from './detail.js?v=3';

const V = 5, NEW = { 'press.ktx2': 6, 'trim.webp': 6 }, url = f => new URL('./real/' + f + '?v=' + (NEW[f] || V), import.meta.url).href; // a file changed under its old name gets a number of its own
export const RU = { uSky: { value: new THREE.Vector3(1, 1, 1) }, uLamp: { value: new THREE.Vector3(.5, .5, .46) }, uShop: { value: new THREE.Vector3(1, .9, .74) }, uSunC: { value: new THREE.Vector3() }, uSunW: { value: new THREE.Vector3(0, 1, 0) } }; RU.look = new THREE.Vector3(0, 0, -1); RU.cone = 1; RU.zoom = 1; // which way the eye looks, how wide (half, to the corner of the picture)
Object.defineProperty(RU, 'feet', { value: [] }); Object.defineProperty(RU, 'on', { value: 0, writable: true }); Object.defineProperty(RU, 'zoom', { value: 1, writable: true }); for (const k of ['ok', 'gate']) Object.defineProperty(RU, k, { value: null, writable: true }); // where people stand near the eye, for the shade at their feet; on: such a place is in sight

const VS = `#include <common>
#include <fog_pars_vertex>
attribute vec4 lit; varying vec2 vU; varying vec3 vP, vN, vE; varying vec4 vL; uniform vec3 uEye;
#if defined(WIDE) && defined(FLOOR)
attribute float aU; varying float vFu;
#endif
#ifdef WIDE
// many pieces of platform in one go, each with a frame of its own: the light is looked up in that frame, so the eye is brought into it
void main() { vec4 p = vec4(position * WIDE, 1.); vP = p.xyz; vN = normal; vU = uv; vL = lit; vec4 mvPosition = viewMatrix * modelMatrix * instanceMatrix * p; gl_Position = projectionMatrix * mvPosition; vE = transpose(mat3(instanceMatrix)) * (uEye - instanceMatrix[3].xyz);
#ifdef FLOOR
vFu = aU;
#endif
#elif defined(ROOM)
void main() { vec4 p = vec4(position * 16., 1.); vP = p.xyz; vN = normal; vU = uv; vL = lit; vE = uEye; vec4 mvPosition = viewMatrix * modelMatrix * p; gl_Position = projectionMatrix * mvPosition;
#else
void main() { vec4 p = vec4(position, 1.); vec3 n = normal;
#ifdef USE_INSTANCING
p = instanceMatrix * p; n = mat3(instanceMatrix) * n;
#endif
vP = p.xyz; vN = n; vU = uv; vL = lit; vec4 mvPosition = viewMatrix * modelMatrix * p; gl_Position = projectionMatrix * mvPosition; vE = uEye;

#endif
#include <fog_vertex>
}`;
const FS = `#include <common>
#include <fog_pars_fragment>
precision highp float; varying vec2 vU; varying vec3 vP, vN, vE; varying vec4 vL;
uniform sampler2D map, nmap, lmap; uniform samplerCube emap; uniform vec3 uSky, uLamp, uShop, uSunC, uCap, uSun, uEc; uniform float uEcap; uniform vec2 uZone, uSteel; uniform vec4 uNb; uniform vec3 uTs, uTc;
#ifdef WIDE
varying float vFu;
#define FU vFu
#else
uniform float uFu;
#define FU uFu
#endif
vec3 mixL(vec3 e) { return e.r * uSky + e.g * uLamp + e.b * uShop; }
// the surroundings seen from p along r, blurred after how rough the surface is; the picture was taken before the shop, the other side of the platform is the same turned round
vec3 round1(vec3 p, vec3 r, float lod) { vec3 a = (vec3(16., 4.75, 5.9) - p) / r, b = (vec3(-16., -.02, -5.9) - p) / r, m = max(a, b); vec3 d = normalize(p + r * min(min(m.x, m.y), m.z) - uEc); vec3 c = textureLod(emap, d, lod).rgb; return mixL(c * c * uEcap); }
#ifdef ROOM
// a shop inside the station: one picture taken in the shop the light was worked out in, stretched to this one's size (uRB: half its length, its height, half its depth)
uniform vec3 uRB; vec3 around(vec3 p, vec3 r, float rough) { r += step(abs(r), vec3(1e-4)) * 1e-4; vec3 m = max((uRB - p) / r, (vec3(-uRB.x, -.02, -uRB.z) - p) / r), h = p + r * max(0., min(min(m.x, m.y), m.z)); h.xz *= vec2(6., 3.6) / uRB.xz; vec3 c = textureLod(emap, normalize(h - vec3(-.2, 1.6, .15)), log2(1. + 300. * rough * rough)).rgb; return mixL(c * c * uEcap); }
#else
vec3 around(vec3 p, vec3 r, float rough) { float lod = log2(1. + 300. * rough * rough); r += step(abs(r), vec3(1e-4)) * 1e-4; vec3 f = vec3(-1., 1., -1.); float k = smoothstep(-.7, .7, p.z); vec3 c = vec3(0.); if (k > .002) c += k * round1(p, r, lod); if (k < .998) c += (1. - k) * round1(p * f, r * f, lod); return c; }
#endif
// does the sun reach p: out under our roof's edge, over the roof across the track, past the shop and the pillars
float sunny(vec3 p) { if (uSun.y < .02) return 0.; float z = abs(uSun.z) + 1e-4, sd = sign(uSun.z), d = 5.78 - p.z * sd, y0 = p.y + uSun.y * d / z; vec2 nb = sd > 0. ? uNb.xy : uNb.zw; float y1 = p.y + uSun.y * (nb.x - p.z * sd) / z, w = .02 + .012 * d / z; float v = (1. - smoothstep(4.28 - w, 4.28 + w, y0)) * smoothstep(nb.y - .12, nb.y + .12, y1); if (v < .004) return 0.;
#ifndef WIDE
  vec3 q = p + uSun * .02, i = 1. / (uSun + step(abs(uSun), vec3(1e-4)) * 1e-4), a = (vec3(-3.14, -.1, -1.34) - q) * i, b = (vec3(3.14, 3.02, 1.34) - q) * i, lo = min(a, b), hi = max(a, b); if (max(max(lo.x, lo.y), lo.z) < min(min(hi.x, hi.y), hi.z) && min(min(hi.x, hi.y), hi.z) > .03) return 0.;
#endif
  vec2 u = normalize(uSun.xz); for (int k = 0; k < 4; k++) { vec2 c = vec2(k < 2 ? -6.25 : 6.25, (k == 0 || k == 2) ? -2.45 : 2.45) - p.xz; float t = dot(c, u); if (t > .3) v *= smoothstep(.15, .19 + .01 * t, abs(c.x * u.y - c.y * u.x)); } return v; }
void main() {
  vec3 n0 = normalize(vN), v = vE - vP, base, lt; float far1 = length(v); v /= far1; float rough, em = 0., cav = 1.;
#ifdef RFLOOR
  // the floor of a shop: a photo of stone in polished squares, or boards
  vec2 uv = vP.xz / uTs.x; vec4 t = vec4(texture2D(map, uv).rgb, 1.); vec3 nt = texture2D(nmap, uv).rgb, l = texture2D(lmap, vP.xz / uRB.xz * .5 + .5).rgb; base = t.rgb; rough = clamp(nt.b * uTs.z, .10, 1.); if (uTs.y > 0.) { base = mix(textureLod(map, uv, 9.).rgb, base, .62); vec2 c = vP.xz / uTs.y, q = abs(fract(c) - .5), w = fwidth(c); vec2 g = smoothstep(.5 - .003 / uTs.y - w, vec2(.5 - .001 / uTs.y), q) * min(vec2(1.), .004 / uTs.y / w); base *= (1. - .45 * max(g.x, g.y)) * (.95 + .09 * fract(sin(dot(floor(c), vec2(12.99, 78.23))) * 43758.5)); } base *= uTc; vec2 g = (nt.rg * 2. - 1.) * .35; vec3 n = normalize(vec3(g.x, 1., -g.y)); lt = mixL(l * l * uCap); vec3 sp = vec3(.045);
#elif defined(FLOOR)
  vec2 fp = vP.xz + vec2(FU, 0.), uv = fp / 1.2; /* counted from the station's middle, so the bricks run on from piece to piece */ vec4 t = vec4(texture2D(map, uv).rgb, 0.), l = texture2D(lmap, vec2(vP.x / uZone.x * .5 + .5, vP.z / uZone.y * .5 + .5)); vec3 nt = texture2D(nmap, uv).rgb; t.a = nt.b; float row = floor(vP.z / .1), id = floor((fp.x + mod(row, 2.) * .1) / .2); float h = fract(sin(dot(vec2(id, row), vec2(12.9898, 78.233))) * 43758.5453);
  vec3 av = textureLod(map, uv, 9.).rgb; float wd = dot(textureLod(map, fp / 27. + .37, 3.).rgb, vec3(.34)) / max(dot(av, vec3(.34)), .01); base = mix(av, t.rgb, .66) * (.93 + .10 * h) * mix(.90, 1.04, clamp(wd * 2.2 - 1.55, 0., 1.)) * mix(vec3(.84, .82, .79), vec3(1.03), l.a); base = mix(base, base * vec3(1.06, 1.05, 1.02), step(.965, h)); rough = clamp(t.a + .10 * (.5 - l.a) + .08 * (h - .5), .2, 1.); vec2 g = (nt.rg * 2. - 1.) * 1.05; vec3 n = normalize(vec3(g.x + (h - .5) * .010, 1., -g.y + (fract(h * 7.3) - .5) * .010)); lt = mixL(l.rgb * l.rgb * uCap); float f0 = .045; vec3 sp = vec3(f0);
#else
  vec4 t = texture2D(map, vU); base = t.rgb; rough = t.a; em = vL.a;
#ifdef PHOTO
  rough = texture2D(nmap, vU).b;
#endif
 vec3 n = n0; vec3 sp = vec3(.04);
#ifdef VEND
  if (t.a < .5) { rough = t.a * 2.; sp = base * .95 + .05; base *= .4; } else rough = t.a * 2. - 1.; /* the sheet's alpha: bare metal below the middle, paint and plastic above it */
#endif
#ifdef BANDS
  { vec3 a = dFdx(vP), b = dFdy(vP); vec2 c = dFdx(vU), d = dFdy(vU); if (far1 < 9.) { float fd = smoothstep(9., 6., far1); vec3 nt = textureGrad(nmap, vU, c, d).rgb; 
#ifndef PHOTO
  cav = mix(1., nt.b, fd);
#endif
  float D = c.x * d.y - c.y * d.x; vec3 T = (a * d.y - b * c.y) * sign(D), B = (b * c.x - a * d.x) * sign(D); float lT = length(T), lB = length(B); if (lT > 1e-9 && lB > 1e-9) { vec2 g = (nt.rg * 2. - 1.) * fd; n = normalize(n0 + T / lT * g.x - B / lB * g.y); } } }
#ifndef PHOTO
  if (vU.y > uSteel.x && vU.y < uSteel.y) { sp = min(vec3(1.), base * 1.1 + .06); base *= .5; }
#endif
#endif
  lt = mixL(vL.rgb * vL.rgb * uCap);
#endif
  lt *= cav; vec3 dl = n0 * .5 + vec3(0., .75, 0.); 
#ifdef PHOTO
  lt *= clamp(1. + .5 * dot(n - n0, dl), .66, 1.4); /* the photo already holds some of the shade in its grain */
#else
  lt *= clamp(1. + .8 * dot(n - n0, dl), .3, 1.6);
#endif

  if (uSunC.r > .001) { float nl = dot(n, uSun) * step(0., dot(n0, uSun)); if (nl > 0.) lt += uSunC * nl * sunny(vP); }
  float nv = clamp(dot(n, v), 0., 1.), k = pow(1. - nv, 5.) * (1. - .75 * rough); vec3 F = sp + (max(vec3(1. - rough), sp) - sp) * k; float oc = smoothstep(0., .55, dot(vec3(.5), sqrt(max(lt, 0.)))) * cav;
  vec3 c = base * lt; 
#if !defined(FLOOR) && !defined(RFLOOR)
  if (far1 > 7. && sp.r < .2) c += F * lt * .45; else
#endif
  if (rough < .6 || k > .12) c += F * around(vP, reflect(-v, n), rough) * oc; /* what is dull, or far off and no metal, shows no picture of the surroundings worth looking up */
 c = mix(c, t.rgb * 1.5, em);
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

// ---- the goods: every bottle, can and lunch box is a shape of its own, laid many times over. Places are given for the front half of the stall (uHalf = -1: the same turned round)
const HEAD = FS.slice(0, FS.indexOf('void main() {')), TAIL = `
#include <tonemapping_fragment>
#include <colorspace_fragment>
#include <fog_fragment>
}`;
const L4 = `attribute vec4 iA, iB, iC, l0, l1, l2, l3; uniform float uHalf; uniform vec3 uEye, uCap, uSky, uLamp, uShop; vec3 lx(vec4 a, vec4 b, float s) { return mix(a.rgb * a.rgb, b.rgb * b.rgb, s); } vec3 mixV(vec3 e) { e *= uCap; return e.r * uSky + e.g * uLamp + e.b * uShop; }
#ifdef ROOM
// furniture standing anywhere in a shop, turned by quarters: iM = where (x, z) and which way (cos, sin). Everything is worked out in the piece's own frame
attribute vec4 iM; varying vec3 vEy; varying vec4 vM; vec3 eyeL() { vec3 d = uEye - vec3(iM.x, 0., iM.y); return vec3(iM.z * d.x - iM.w * d.z, d.y, iM.w * d.x + iM.z * d.z); } vec3 putL(vec3 v) { return vec3(iM.z * v.x + iM.w * v.z + iM.x, v.y, iM.z * v.z - iM.w * v.x + iM.y); }
#else
vec3 eyeL() { return uEye * vec3(uHalf, 1., uHalf); } vec3 putL(vec3 v) { return v * vec3(uHalf, 1., uHalf); }
#endif
`;
const OUT1 = `
#ifdef ROOM
varying vec3 vEy; varying vec4 vM;
#define EYE vEy
vec3 out1(vec3 p, vec3 d, float rough) { return around(vec3(vM.z * p.x + vM.w * p.z + vM.x, p.y, vM.z * p.z - vM.w * p.x + vM.y), vec3(vM.z * d.x + vM.w * d.z, d.y, vM.z * d.z - vM.w * d.x), rough); }
#else
#define EYE (uEye * vec3(uHalf, 1., uHalf))
vec3 out1(vec3 p, vec3 d, float rough) { vec3 f = vec3(uHalf, 1., uHalf); return around(p * f, d * f, rough); }
#endif
`;
// bottles and cans: the shell is turned toward the eye, so half of it is enough; what the turn hides (the label's front, the square's corners) follows the bottle's own angle
const BVS = `#include <common>
#include <fog_pars_vertex>
${L4} uniform float uTop; varying vec3 vB, vLt, vLm; centroid varying vec3 vN, vH; varying vec4 vI; varying vec2 vS; varying vec3 vC;
void main() { vec3 c = iA.xyz, e = eyeL();
#ifdef ROOM
 vEy = e; vM = iM;
#endif
  float a = position.x + atan(e.x - c.x, e.z - c.z), y = position.y, r = position.z, b = a - iA.w; vec2 nn = normal.xy; float dr = 0.;
#ifdef SQUARE
  { float k = smoothstep(.150, .138, y), q = b * 2.; float w = k * .085, f = 1. - w * cos(q * 2.); dr = w * 4. * sin(q * 2.) / f; r *= f * (1. - .02 * k); }
#endif
#ifdef PET
  { float k = smoothstep(.011, .002, y); r *= 1. - k * .10 * (.5 + .5 * cos(b * 5.)); }
#endif
  vec3 o = vec3(sin(a), 0., cos(a)); vB = vec3(o.x * r, y, o.z * r); vN = normalize(o * nn.x + vec3(0., nn.y, 0.) - vec3(cos(a), 0., -sin(a)) * dr * nn.x); vH = c + vB; vC = c; vI = vec4(iB.y, iB.z, iB.w, iC.y); vS = vec2(b, iC.x);
  float s = clamp(vB.x / .062 + .5, 0., 1.); vLt = mixV(mix(lx(l0, l1, s), lx(l2, l3, s), clamp(y / uTop, 0., 1.))); vLm = mixV(mix(lx(l0, l1, .5), lx(l2, l3, .5), .6));
  vec4 mvPosition = viewMatrix * modelMatrix * vec4(putL(vH), 1.); gl_Position = projectionMatrix * mvPosition;
#include <fog_vertex>
}`;
const BFS = HEAD.replace('varying vec2 vU; varying vec3 vP, vN, vE; varying vec4 vL;', 'varying vec3 vB, vLt, vLm, vC; centroid varying vec3 vN, vH; varying vec4 vI; varying vec2 vS; uniform vec3 uEye; uniform float uHalf, uTop; uniform sampler2D lab; uniform vec4 uLiq[22], uPl[22], uBox; uniform vec3 uCapC[22];') + OUT1 + `
float gDot = 0.; // how much of the lamp's plane one dot of the screen covers, seen by way of the round bottle: a line thinner than that is drawn as wide and that much weaker, else it breaks up into white specks
// one of the case's upright lamps, seen along d from p: a bright line w wide
float strip(vec3 p, vec3 d, float x, float w0) { float w = max(w0, gDot); vec2 o = vec2(x, uBox.w) - p.xz; float l = dot(d.xz, d.xz) + 1e-6, t = dot(o, d.xz) / l; if (t < 0.) return 0.; float y = p.y + d.y * t, q = abs(o.x * d.z - o.y * d.x) / sqrt(l); return w0 / w * smoothstep(w, w * .35, q) * smoothstep(.24, .34, y) * smoothstep(2.06, 1.96, y); }
float lamps(vec3 p, vec3 d, float w) { return vI.y == vI.z ? 0. : strip(p, d, vI.y, w) + strip(p, d, vI.z, w); }
vec2 cell(float k, vec2 u) { return (vec2(mod(k, 4.), floor(k / 4.)) + vec2(clamp(u.x, .004, .996), clamp(u.y, .006, .994))) * vec2(.25, .166015625); }
float gRim = 1.; // toward the rim a lamp shrinks to less than a dot of the screen and would show as a row of white specks: it fades there
// what a ray meets inside the lit case: the shelf below and above, the next bottles in the row, the back, or the platform through the door
vec3 inside(vec3 p, vec3 d, float k) { vec3 r = 1. / (d + step(abs(d), vec3(1e-4)) * 1e-4); float tf = d.y < 0. ? (vC.y - p.y) * r.y : (vC.y + .278 - p.y) * r.y, tz = d.z < 0. ? ((vI.w > 1.5 || vI.w > 2.5 ? uBox.z : vC.z - .050) - p.z) * r.z : 9.; vec3 led = uShop * 7. * lamps(p, d, .014) * gRim; if (d.z >= 0. && tf > (uBox.w - p.z) * r.z) return out1(p, d, .05) * .8 + led;
  if (tf < tz) { vec3 h = p + d * tf; return vLm * (d.y < 0. ? vec3(.80, .81, .80) : vec3(.50)) * clamp(1.15 - 2.2 * (vC.z + .06 - h.z), .35, 1.1) + led; }
  vec3 h = p + d * tz; vec3 bk = vLm * vec3(.52, .53, .54); if (vI.w > 1.5) return bk; float u = (h.x - vC.x) / vS.y, f = (u - floor(u + .5)) * vS.y / .0315, y = h.y - vC.y; vec4 q = uLiq[int(k)], pl = uPl[int(k)]; if (abs(f) > 1. || y > uTop) return bk; float e = sqrt(1. - f * f);
  if (y > pl.x && y < pl.y) return textureLod(lab, cell(k, vec2(.5 + asin(f) / 6.2832, (pl.y - y) / (pl.y - pl.x))), 1.5).rgb * vLm * (.35 + .55 * e); if (y > pl.w) return uCapC[int(k)] * vLm * .6; return q.a > .5 ? exp(-q.rgb * 5. * e) * vLm * (.30 + .42 * e) : q.rgb * vLm * (.3 + .5 * e); }
void main() { float k = floor(vI.x + .5); int ki = int(k); vec4 lq = uLiq[ki], pl = uPl[ki]; float y = vB.y, r = length(vB.xz) + 1e-5; vec3 v = normalize(EYE - vH), n = normalize(vN), c, sp = vec3(.045); float rough = .28, nv = clamp(dot(n, v), .06, 1.) /* the last sliver before the rim is thinner than a dot of the screen: at full gloss it would be a dotted white line */, lit = 1.; gRim = smoothstep(.10, .48, nv); gDot = length(fwidth(vB)) * .7 * 9. / max(nv, .3); vec3 o = vec3(vB.x, 0., vB.z) / r, base; float u = vS.x * .159155 + .5; vec2 px = vec2(dFdx(u), dFdy(u)); vec2 py = vec2(dFdx(y), dFdy(y)); float fy = abs(py.x) + abs(py.y), w1;
  bool film = y > pl.x && y < pl.y, capped = y > pl.w; float ed = min(y - pl.x, pl.y - y);
  if (film) { float h = pl.y - pl.x; base = textureGrad(lab, cell(k, vec2(fract(u), (pl.y - y) / h)), vec2(px.x * .25, -py.x / h * .166), vec2(px.y * .25, -py.y / h * .166)).rgb;
#ifdef METAL
    sp = mix(vec3(.05), base * .5 + .1, .45); rough = .24;
#else
    rough = .30; base *= smoothstep(-.0002, .0006, ed) * .25 + .75; { float a = vS.x; n = normalize(n + vec3(0., .012 * sin(y * 900. + 3. * sin(a * 3.)), 0.)); }
#endif
  }
#ifdef METAL
  else { base = vec3(.36); sp = vec3(.72, .73, .74); rough = .22; float t = uTop - y;
#ifdef SCREWED
    if (capped) { base = uCapC[ki]; sp = base * .6 + .12; rough = .3; if (n.y < .7) { float a = vS.x * 34., g = smoothstep(9., 4., fwidth(a) * 6.2832); n = normalize(n + vec3(o.z, 0., -o.x) * sin(a) * .35 * g); base *= 1. - .18 * g * (.5 - .5 * cos(a)); base *= 1. - .6 * smoothstep(.0009, .0004, abs(y - pl.w - .0045)); } }
#else
    if (n.y > .75 && y > uTop - .004) { vec2 q = mat2(cos(vS.x - atan(vB.x, vB.z)), sin(vS.x - atan(vB.x, vB.z)), -sin(vS.x - atan(vB.x, vB.z)), cos(vS.x - atan(vB.x, vB.z))) * vB.xz; vec2 a = abs(q - vec2(0., .003)) - vec2(.0045, .0075); float d = length(max(a, 0.)) + min(max(a.x, a.y), 0.) - .003, hole = length((q - vec2(0., .0075)) * vec2(1., 1.25)) - .0042, ring = abs(r - uTop * .0 - .0205); float s1 = smoothstep(.0012, 0., abs(d)), s2 = smoothstep(.0008, 0., abs(hole)); base *= 1. - .55 * max(s1, s2) - .35 * smoothstep(.0014, 0., ring); n = normalize(n + vec3(q.x, 0., q.y) * (s1 - s2) * 60.); rough = .2 + .1 * step(d, 0.); }
#endif
  }
#else
  else if (capped) { base = uCapC[ki]; rough = .34; if (n.y < .7) { float a = vS.x * 60., g = smoothstep(1.9, .8, fwidth(a)); float up = smoothstep(pl.w + .0038, pl.w + .0045, y); n = normalize(n + vec3(o.z, 0., -o.x) * sin(a) * .55 * g * up); base *= 1. - .22 * up * mix(.5, .5 - .5 * cos(a), g); float seam = smoothstep(.0007, .0002, abs(y - pl.w - .0036)); base *= 1. - .55 * seam; base *= 1. - .3 * smoothstep(-.4, 1., cos(vS.x * 12.)) * smoothstep(.0009, .0003, abs(y - pl.w - .0036)); } else base *= 1. - .10 * smoothstep(.0008, .0002, abs(r - .0112)); }
  else { // clear plastic, and what is in it
    rough = .035; vec3 d = -v; vec3 wall = vLt * .55;
#ifdef LITE
    { vec3 T = y > pl.z ? vec3(1.) : lq.a > .5 ? exp(-lq.rgb * 200. * r * nv) : vec3(0.); vec3 bk = vLm * (vI.w > 1.5 ? .50 : .42); c = y <= pl.z && lq.a < .5 ? lq.rgb * (vLt * .8 + vLm * .3) : bk * T + vLm * (1. - T) * T * .26; if (y > pl.z || lq.a > .5) c = mix(c, wall * mix(vec3(1.), T, .6), .08 + .22 * pow(1. - nv, 2.)); }
#else
    if (y > pl.z) { vec3 far0 = vB - 2. * dot(vB.xz, d.xz) / max(dot(d.xz, d.xz), 1e-4) * d; c = inside(vC + far0, d, k) * .86; c = mix(c, wall, .10 + .55 * pow(1. - nv, 2.5)); float a = dot(normalize(vec3(-far0.x, 0., -far0.z)), v); c += uShop * lamps(vC + far0, reflect(d, -normalize(vec3(far0.x, 0., far0.z) + 1e-5)), .012) * .5 * gRim; c = mix(c, lq.a > .5 ? exp(-lq.rgb * 3.) * vLm * .7 : lq.rgb * vLm * .7, smoothstep(.0012, .0002, y - pl.z) * .7); }
    else if (lq.a > .5) { vec3 q = refract(d, n, .752); float h2 = max(dot(q.xz, q.xz), 1e-4), t = -2. * dot(vB.xz, q.xz) / h2; t = max(t, .001); float ty = q.y < 0. ? (.0015 - y) / q.y : q.y > 0. ? (pl.z - y) / q.y : 9.; bool cut = ty < t; t = min(t, ty); vec3 e = vB + q * t; vec3 ne = cut ? vec3(0., -sign(q.y), 0.) : -normalize(vec3(e.x, 0., e.z) + 1e-5); vec3 z = refract(q, ne, 1.33); float back = 0.; if (dot(z, z) < .01) { z = reflect(q, ne); back = 1.; } vec3 T = exp(-lq.rgb * t * 100.);
      c = inside(vC + e, z, k); if (back > .5) c = mix(c, vLm * .5, .35); /* the back of the label shows through what is clear */ if (e.y > pl.x && e.y < pl.y && !cut) c = vLm * vec3(.62, .64, .66) * .62; c = c * T + vLm * (1. - T) * T * .22; c = mix(c, wall * mix(vec3(1.), T, .6), .05 + .16 * pow(1. - nv, 2.)); }
    else { base = lq.rgb; c = base * (vLt * .8 + vLm * .3); }
#endif
    lit = 0.; }
#endif
  if (lit > .5) { float wrap = .62 + .38 * clamp(n.y * .4 + dot(n, vec3(0., .25, .97)) * .7 + .25, 0., 1.2); c = base * vLt * wrap; }
  vec3 rd = reflect(-v, n), F = sp + (max(vec3(1. - rough), sp) - sp) * pow(1. - max(nv, .26), 5.) * (1. - .6 * rough), p = vH + n * .002; 
#ifdef LITE
  vec3 rf = vec3(0.);
#else
  vec3 rf = rd.z > .05 ? (rough < .27 ? out1(p, rd, rough) : vLm * .35) * smoothstep(.05, .45, rd.z) : vec3(0.);
#endif
  rf += vLm * .42 * smoothstep(.45, -.1, rd.z); rf += uShop * (rough < .1 ? 9. : 1.7 / (rough * 4.)) * lamps(p, rd, .008 + rough * .11) * gRim; c += F * rf;
  gl_FragColor = vec4(c, 1.);` + TAIL;
// a lunch box: tray, dish and lid. The dish is a sheet of points standing as high as the food does; its picture says how each spot is tilted and how it shines
const DVS = `#include <common>
#include <fog_pars_vertex>
${L4} varying vec2 vU; varying vec3 vLt, vT; centroid varying vec3 vN, vH; varying vec3 vX; varying vec4 vI;
void main() {
#ifdef ROOM
 vEy = eyeL(); vM = iM;
#endif
 float c = cos(iA.w), s = sin(iA.w), ct = cos(iB.x), st = sin(iB.x); vec3 X = vec3(c, 0., -s), Z = vec3(s * ct, -st, c * ct), Y = cross(Z, X); mat3 M = mat3(X, Y, Z); vH = iA.xyz + M * position; vN = M * normal; vX = X; vI = vec4(iB.y, iB.z, iB.w, iA.w); vT = iC.rgb;
#ifdef FOOD
  vU = uv;
#else
  vU = position.xz;
#endif
  vec2 q = clamp(position.xz / vec2(.205, .147) + .5, 0., 1.); vLt = mixV(mix(lx(l2, l3, q.x), lx(l0, l1, q.x), q.y)); vec4 mvPosition = viewMatrix * modelMatrix * vec4(putL(vH), 1.); gl_Position = projectionMatrix * mvPosition;
#include <fog_vertex>
}`;
const DFS = HEAD.replace('varying vec2 vU; varying vec3 vP, vN, vE; varying vec4 vL;', 'varying vec2 vU; varying vec3 vLt, vT, vX; centroid varying vec3 vN, vH; varying vec4 vI; uniform vec3 uEye; uniform float uHalf;') + OUT1 + `
// the lamp under the shelf above, a line along the case
float gDot = 0.;
float tube(vec3 p, vec3 d, float w0) { float w = max(w0, gDot); vec2 o = vec2(vI.y, vI.z) - p.yz; float l = dot(d.yz, d.yz) + 1e-6, t = dot(o, d.yz) / l; if (t < 0.) return 0.; float x = p.x + d.x * t, q = abs(o.x * d.z - o.y * d.y) / sqrt(l); return w0 / w * smoothstep(w, w * .3, q) * smoothstep(-.56, -.46, x) * smoothstep(1.32, 1.22, x); }
void main() { vec3 v = normalize(EYE - vH), n0 = normalize(vN), n = n0, c; float rough = .3, a = 1.; gDot = length(fwidth(vU)) * 5.;
#ifdef FOOD
  vec3 t = texture2D(map, vU).rgb, q = texture2D(nmap, vU).rgb; vec2 g = q.rg * 2. - 1.; vec3 X = normalize(vX), Z = normalize(cross(X, vec3(0., 1., 0.))); vec3 Y = vec3(0., 1., 0.); n = normalize(X * g.x + Y * sqrt(max(.02, 1. - dot(g, g))) - Z * g.y); rough = q.b; vec3 L = normalize(vec3(0., vI.y - vH.y, vI.z - vH.z)); float w = clamp(.52 + .62 * dot(n, L), .16, 1.25); c = t * vLt * w * 1.12; vec3 sp = vec3(.04);
#elif defined(TRAY)
  c = vT * vLt * (.55 + .45 * clamp(n.y + n.z, 0., 1.)); vec3 sp = vec3(.045); rough = .26;
#else
  vec3 sp = vec3(.045); rough = .04; { vec2 e = abs(vU); float bow = .010; n = normalize(n0 + vec3(vU.x * bow * 9., 0., vU.y * bow * 9.) + .006 * vec3(sin(vU.x * 61. + vU.y * 23.), 0., sin(vU.y * 53. - vU.x * 31.))); } c = vec3(0.);
#endif
  float nv = clamp(dot(n, v), .06, 1.), rim = smoothstep(.04, .34, nv); vec3 F = sp + (max(vec3(1. - rough), sp) - sp) * pow(1. - max(nv, .16), 5.) * (1. - .7 * rough), rd = reflect(-v, n), p = vH + n * .003; float up = smoothstep(-.2, .5, rd.z);
#ifdef LITE
  vec3 rf = vLt * mix(.16, .30, up);
#else
  vec3 rf = (rd.z > -.2 ? out1(p, rd, rough) * up : vec3(0.)) + vLt * .16 * (1. - up);
#endif
#ifdef FOOD
  rf *= .8; rf += uShop * 5.5 / (1. + rough * 12.) * (tube(p, rd, .02 + rough * .42) + .35 * tube(p, normalize(rd + vec3(.25, .1, .2)), .03 + rough * .4)); c += F * rf * smoothstep(0., .3, dot(vLt, vec3(.5)));
#elif defined(TRAY)
  rf += uShop * 1.6 * tube(p, rd, .05) * rim; c += F * rf;
#else
  rf += uShop * (9. * tube(p, rd, .010) + 1.3 * tube(p, rd, .055)) * rim; float side = 1. - abs(n0.y); c = F * rf + vLt * (.030 * side + .008); a = clamp(max(F.r, F.g) * .8 + .10 * side + .02, 0., 1.);
#endif
  gl_FragColor = vec4(c, a);` + TAIL;

// ---- pictures packed for the graphics chip (tools/real/ktx.mjs): a quarter to an eighth of the room, and nothing to unpack while you walk. The unpacking runs beside the page
const BASIS = 'https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/libs/basis/'; let KTX = null;
function ktxOpen() { if (KTX) return KTX; const q = document.createElement('canvas').getContext('webgl2'), has = n => !!(q && q.getExtension(n)), F = [], T = THREE; // [the unpacker's number, three's] for fine pictures and for plain ones
  const s3 = has('WEBGL_compressed_texture_s3tc') && has('WEBGL_compressed_texture_s3tc_srgb'), et = has('WEBGL_compressed_texture_etc'), bc = has('EXT_texture_compression_bptc'), as = has('WEBGL_compressed_texture_astc'); F[1] = as ? [10, T.RGBA_ASTC_4x4_Format] : bc ? [6, T.RGBA_BPTC_Format] : et ? [1, T.RGBA_ETC2_EAC_Format] : [13, T.RGBAFormat]; F[0] = et ? [0, T.RGB_ETC2_Format] : bc ? [6, T.RGBA_BPTC_Format] : s3 ? [2, T.RGB_S3TC_DXT1_Format] : [13, T.RGBAFormat]; q && q.getExtension('WEBGL_lose_context') && q.getExtension('WEBGL_lose_context').loseContext();
  const src = `let ok, B; const up = new Promise(r => ok = r); onmessage = async e => { const m = e.data; if (m.wasm) { importScripts(m.js); BASIS({ wasmBinary: m.wasm }).then(b => { b.initializeBasis(); B = b; ok(); }); return; } await up; try { const k = new B.KTX2File(new Uint8Array(m.b)), u = k.isUASTC() ? 1 : 0, f = m.F[u], L = []; if (!k.isValid() || !k.startTranscoding()) throw 'bad'; for (let i = 0; i < k.getLevels(); i++) { const l = k.getImageLevelInfo(i, 0, 0), d = new Uint8Array(k.getImageTranscodedSizeInBytes(i, 0, 0, f[0])); if (!k.transcodeImage(d, i, 0, 0, f[0], 0, -1, -1)) throw 'bad'; L.push({ data: d, width: l.origWidth, height: l.origHeight }); } k.close(); k.delete(); postMessage({ id: m.id, L, f: f[1], raw: f[0] === 13 }, L.map(l => l.data.buffer)); } catch (x) { postMessage({ id: m.id, err: String(x) }); } };`;
  const w = new Worker(URL.createObjectURL(new Blob([src], { type: 'text/javascript' }))), wait = new Map(); let id = 0; w.onmessage = e => { const [ok, no] = wait.get(e.data.id); wait.delete(e.data.id); e.data.err ? no(e.data.err) : ok(e.data); if (!wait.size && KTX && KTX.end) { w.terminate(); KTX = null; } };
  const ready = Promise.all([fetch(BASIS + 'basis_transcoder.js').then(r => r.text()), fetch(BASIS + 'basis_transcoder.wasm').then(r => r.arrayBuffer())]).then(([js, wasm]) => w.postMessage({ js: URL.createObjectURL(new Blob([js], { type: 'text/javascript' })), wasm }, [wasm]));
  return KTX = { get: b => ready.then(() => new Promise((ok, no) => { wait.set(++id, [ok, no]); w.postMessage({ id, b, F }, [b]); })) }; }
export function ktx(u, srgb, o = {}) { return fetch(u).then(r => { if (!r.ok) throw r.status; return r.arrayBuffer(); }).then(b => ktxOpen().get(b)).then(d => { const l = d.L[0], t = d.raw ? new THREE.DataTexture(l.data, l.width, l.height, THREE.RGBAFormat) : new THREE.CompressedTexture(d.L, l.width, l.height, d.f); if (d.raw) t.mipmaps = d.L; t.generateMipmaps = false; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; if (o.rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = o.an ?? 4; t.flipY = false; t.needsUpdate = true; return t; }); }

let KIT = null; const SHOPS = {}, tex = (f, srgb, rep, o = {}) => new Promise((ok, no) => Object.assign(new THREE.TextureLoader(), { flip: !!o.flip }).load(url(f), t => { t.flipY = !!o.flip; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; if (o.wrapX) t.wrapS = THREE.RepeatWrapping; t.anisotropy = o.an ?? 4; t.premultiplyAlpha = false; ok(t); }, undefined, no)), K2 = (f, srgb, rep, an) => ktx(url(f + '.ktx2'), srgb, { rep, an }), json = f => fetch(url(f + '.json')).then(r => r.json()), bin = f => fetch(url(f + '.bin')).then(r => r.arrayBuffer());
// the round picture of the surroundings becomes the six sides of a cube: looking something up in it then takes no angles
async function cube(im) { const W = im.width, H = im.height, N = W / 4, c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0); const P = g.getImageData(0, 0, W, H).data, F = [(a, b) => [1, b, -a], (a, b) => [-1, b, a], (a, b) => [a, 1, -b], (a, b) => [a, -1, b], (a, b) => [a, b, 1], (a, b) => [-a, b, -1]];
  const T = []; for (const f of F) { await new Promise(q => setTimeout(q, 4)); /* one side at a time, or the picture stops */ const o = new Uint8Array(N * N * 4); for (let j = 0; j < N; j++) { if (j % 24 === 23) await new Promise(q => setTimeout(q, 4)); for (let i = 0; i < N; i++) { const [x, y, z] = f((i + .5) / N * 2 - 1, 1 - (j + .5) / N * 2), u = (.5 + Math.atan2(x, -z) / (2 * Math.PI)) * W - .5, v = (.5 - Math.asin(y / Math.hypot(x, y, z)) / Math.PI) * H - .5, x0 = Math.floor(u), y0 = Math.floor(v), fx = u - x0, fy = v - y0, q = (j * N + i) * 4, X = [(x0 + W) % W, (x0 + 1 + W) % W], Y = [Math.max(0, y0), Math.min(H - 1, y0 + 1)]; for (let k = 0; k < 3; k++) o[q + k] = (P[(Y[0] * W + X[0]) * 4 + k] * (1 - fx) + P[(Y[0] * W + X[1]) * 4 + k] * fx) * (1 - fy) + (P[(Y[1] * W + X[0]) * 4 + k] * (1 - fx) + P[(Y[1] * W + X[1]) * 4 + k] * fx) * fy; o[q + 3] = 255; } } T.push(new THREE.DataTexture(o, N, N)); }
  const t = new THREE.CubeTexture(T); t.format = THREE.RGBAFormat; t.type = THREE.UnsignedByteType; t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.flipY = false; t.needsUpdate = true; return t; }
// these are set again for each place just before it is drawn (Real.set)
let BASE = null, LAB = null; const base = () => { if (BASE) return BASE; const own = { uSun: { value: new THREE.Vector3(0, 1, 0) }, uEye: { value: new THREE.Vector3() }, uHalf: { value: 1 }, uFu: { value: 0 }, uCap: { value: new THREE.Vector3(1, 1, 1) }, uEcap: { value: 6 }, uEc: { value: new THREE.Vector3(0, 1.6, 3.35) }, uZone: { value: new THREE.Vector2(12.5, 5.475) }, uSteel: { value: new THREE.Vector2(0, 1) }, uNb: { value: new THREE.Vector4(34, 12, 13.4, 4.8) }, uBox: { value: new THREE.Vector4(0, 1, 0, 1) }, emap: { value: null }, ...RU };
  return BASE = { own, mk: (def, u, o = {}) => new THREE.ShaderMaterial({ uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), ...own, ...u }, vertexShader: o.vs || VS, fragmentShader: o.fs || FS, defines: def, fog: true, ...o.p }) }; }, labels1 = () => LAB || (LAB = K2('labels', 1, 0, 3));
const CLEAR = { transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor };
// the materials of bottles and cans: near ones bend the light, far ones only look as if
function bottles(mk, labels, D) { const v4 = l => l.map(q => new THREE.Vector4(...q)), top = { pet: .2054, sq: .2044, mini: .1429, can: .1052, tall: .1234, alu: .1614 }, lite = {}, dr = { lab: { value: labels }, uLiq: { value: v4(D.liq) }, uPl: { value: v4(D.pl) }, uCapC: { value: D.cap.map(q => new THREE.Vector3(...q)) } }, bottle = {};
  for (const k in top) for (const [L, q] of [[bottle, {}], [lite, { LITE: 1 }]]) L[k] = mk({ ...q, ...(k === 'pet' || k === 'sq' ? { PET: 1 } : 0), ...(k === 'sq' ? { SQUARE: 1 } : 0), ...(k === 'alu' ? { METAL: 1, SCREWED: 1 } : k === 'can' || k === 'tall' ? { METAL: 1 } : 0) }, { ...dr, uTop: { value: top[k] } }, { vs: BVS, fs: BFS }); return { bottle, lite }; }
// a shape's own points: one copy, whatever shop shows it
const shaper = (J, B, geo = {}) => n => { if (geo[n]) return geo[n]; const m = J.model[n], g = geo[n] = {}; g.position = new THREE.BufferAttribute(new Float32Array(B, m.pos, m.count * 3), 3); g.normal = new THREE.BufferAttribute(new Int8Array(B, m.nor, m.count * 4), 4, true); if (m.uv != null) g.uv = new THREE.BufferAttribute(new Float32Array(B, m.uv, m.count * 2), 2); g.idx = new THREE.BufferAttribute(new Uint16Array(B, m.idx, m.index), 1); return g; };
// what all the shops share: the pictures, the shapes of bottles and dishes, the materials
function loadKit() {
  const K = K2; return KIT || (KIT = json('real').then(J => Promise.all([J, bin('real'), K('ph_tile', 1, 1, 6), K('ph_tilen', 0, 1, 3), tex('trim.webp', 1, 1), tex('trimN.webp', 0, 1, { an: 1 }), K('goods', 1, 0, 3), K('paper', 1, 0, 3), labels1(), K('food', 1, 0, 3), K('foodn', 0, 0, 2), Promise.all(J.photos.map(n => K('ph_' + n, 1, 1, 4))), Promise.all(J.photos.map(n => K('ph_' + n + 'n', 0, 1, 2)))])).then(([J, B, tile, tileN, trim, trimN, goods, paper, labels, food, foodn, PC, PN]) => {
    const { own, mk } = base();
    const flat = t => mk({}, { map: { value: t } }), mats = [mk({ BANDS: 1 }, { map: { value: trim }, nmap: { value: trimN } }), flat(goods), flat(paper), ...PC.map((t, i) => mk({ BANDS: 1, PHOTO: 1 }, { map: { value: t }, nmap: { value: PN[i] } }))], clear = CLEAR, { bottle, lite } = bottles(mk, labels, J.drinks);
    const shade = new THREE.ShaderMaterial({ vertexShader: 'varying vec2 q; void main() { q = position.xz * 2.; gl_Position = projectionMatrix * viewMatrix * modelMatrix * instanceMatrix * vec4(position, 1.); }', fragmentShader: 'varying vec2 q; void main() { float d = dot(q, q); if (d > 1.) discard; float a = .34 * pow(1. - d, 2.) + .42 * smoothstep(.10, .0, d); gl_FragColor = vec4(vec3(1. - a), 1.); }', blending: THREE.MultiplyBlending, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: 0, polygonOffsetUnits: -2, toneMapped: false });
    const shape = shaper(J, B);
    return { J, own, mk, flat, shade, shape, mats, bottle, lite, tile, tileN, dish: mk({ FOOD: 1 }, { map: { value: food }, nmap: { value: foodn } }, { vs: DVS, fs: DFS }), dishL: mk({ FOOD: 1, LITE: 1 }, { map: { value: food }, nmap: { value: foodn } }, { vs: DVS, fs: DFS }), tray: mk({ TRAY: 1 }, {}, { vs: DVS, fs: DFS }), trayL: mk({ TRAY: 1, LITE: 1 }, {}, { vs: DVS, fs: DFS }), lid: mk({ LID: 1 }, {}, { vs: DVS, fs: DFS, p: clear }), glass: mk({}, {}, { fs: GS, p: clear }), tex: [tile, tileN, trim, trimN, goods, paper, labels, food, foodn, ...PC, ...PN] };
  }));
}
// several shapes [geometry, its scale, 1 or -1: turned round, along, up] become one, kept as sixteenths of a metre
async function melt(L) { const out = { position: [], normal: [], uv: [], lit: [] }, ix = {}; let n = 0, fl = false; for (const q of L) { if (!q || !q[0]) continue; await new Promise(q => setTimeout(q, 4)); const [g, s, turn, dx, dy] = q, P = g.attributes.position.array, N = g.attributes.normal.array, U = g.attributes.uv.array, F = g.attributes.lit.array, I = g.index.array, at = new Map(), k = s / 16; fl = U instanceof Float32Array;
    for (const { start, count, materialIndex: m } of g.groups) { const l = ix[m] || (ix[m] = []); for (let i = start; i < start + count; i++) { const v = I[i]; let q = at.get(v); if (q === undefined) { at.set(v, q = n++); out.position.push(P[v * 4] * k * turn + dx * 32767 / 16, P[v * 4 + 1] * k + dy * 32767 / 16, P[v * 4 + 2] * k * turn, 0); out.normal.push(N[v * 4] * turn, N[v * 4 + 1], N[v * 4 + 2] * turn, 0); out.uv.push(U[v * 2], U[v * 2 + 1]); out.lit.push(F[v * 4], F[v * 4 + 1], F[v * 4 + 2], F[v * 4 + 3]); } l.push(q); } } }
  await new Promise(q => setTimeout(q, 4)); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Int16Array(out.position), 4, true)); g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(out.normal), 4, true)); g.setAttribute('uv', fl ? new THREE.BufferAttribute(new Float32Array(out.uv), 2) : new THREE.BufferAttribute(new Uint16Array(out.uv), 2, true)); g.setAttribute('lit', new THREE.BufferAttribute(new Uint8Array(out.lit), 4, true)); let o = 0; const all = []; for (const m in ix) { g.addGroup(o, ix[m].length, +m); o += ix[m].length; for (const i of ix[m]) all.push(i); } g.setIndex(new THREE.BufferAttribute(n < 65536 ? new Uint16Array(all) : new Uint32Array(all), 1)); return g; }
let PRESS = null; // the sheet of papers and small things, only where a shop has them
// one kind of shop: what stands where, and the light on it
export function loadReal(kind = 'bento') {
  return SHOPS[kind] || (SHOPS[kind] = Promise.all([loadKit(), json(kind), bin(kind), tex(kind + 'L.webp', 0, 0, { flip: 1, an: 1 }), fetch(url(kind + 'E.webp')).then(r => r.blob()).then(b => createImageBitmap(b, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' })).then(cube)]).then(async ([K, J, B, fl, env]) => {
    const press = J.press ? await (PRESS || (PRESS = K2('press', 1, 0, 3).then(t => { K.tex.push(t); return K.flat(t); }))) : null;
    const G = {}; for (const [n, m] of Object.entries(J.mesh)) { const g = new THREE.BufferGeometry(), s = m.scale; const p = new THREE.BufferAttribute(new Int16Array(B, m.pos, m.count * 4), 4, true); g.setAttribute('position', p); g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(B, m.nor, m.count * 4), 4, true)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(B, m.uv, m.count * 2), 2)); g.setAttribute('lit', new THREE.BufferAttribute(new Uint8Array(B, m.lit, m.count * 4), 4, true)); g.setIndex(new THREE.BufferAttribute(new (m.wide ? Uint32Array : Uint16Array)(B, m.idx, m.index), 1)); for (const [a, c, k] of m.groups) g.addGroup(a, c, k); g.userData.s = s; G[n] = g; if (m.farn) { const q = G[n + 'F'] = new THREE.BufferGeometry(); for (const k of ['position', 'normal', 'lit']) q.setAttribute(k, g.getAttribute(k)); q.setAttribute('uv', new THREE.BufferAttribute(new Uint16Array(B, m.uvf, m.count * 2), 2, true)); q.setIndex(new THREE.BufferAttribute(new (m.wide ? Uint32Array : Uint16Array)(B, m.far, m.farn), 1)); for (const [a, c, k] of m.farg) q.addGroup(a, c, k); } }
    if (G.edge) { const p = G.edge.attributes.position.array, l = G.edge.attributes.lit.array; for (let i = 0; i < p.length; i += 4) { const z = Math.abs(p[i + 2]) / 32767 * G.edge.userData.s; if (z > 4.44 && z < 4.77) l[i + 1] = Math.min(255, l[i + 1] * 1.3); } } // the yellow blocks are paler in the photos than in the sheet, which shows by lamplight
    // from afar the shop, its two bays of roof and the platform's edges are one shape, drawn in one go (two where printed things are in it), with plain stand-ins for the goods
    G.farF = await melt([[G.stallF, J.sc || 4, 1, J.off || 0, 0], J.once ? null : [G.stallF, 4, -1, 0, 0], [G.proxF, J.sc || 4, 1, J.off || 0, 0], J.once ? null : [G.proxF, 4, -1, 0, 0], [G.bayF, 8, 1, -6.25, 0], [G.bayF, 8, 1, 6.25, 0], [G.edgeF, 16, 1, 0, .012]]);
    if (kind === 'plain') G.nearF = await melt([[G.bay, 8, 1, -6.25, 0], [G.bay, 8, 1, 6.25, 0], [G.edge, 16, 1, 0, .012]]);
    // the goods: for every kind its places, and how it is drawn from near to far: [shape, material, up to how many metres (at zoom 1)]
    const things = [], put = (n, order, ...L) => things.push({ n: J.inst[n].n, a: new Float32Array(B, J.inst[n].a, J.inst[n].n * 12), l: new Uint8Array(B, J.inst[n].l, J.inst[n].n * 16), order, L });
    for (const k in K.bottle) { const m = K.bottle[k], q = K.lite[k]; if (J.inst['b_' + k]) put('b_' + k, -4, ['b_' + k, m, 1.25], ['l_' + k, m, 2.4], ['l_' + k, q, 60]); if (J.inst['r_' + k]) put('r_' + k, -4, ['l_' + k, m, .7], ['l_' + k, q, 12]); }
    const D = { flat: [], round: [] }; for (const n in J.inst) if (n[0] === 'f') { const k = n.slice(2); put(n, -4, ['f_' + k, K.dish, 1.25], ['g_' + k, K.dishL, 40]); D[k.endsWith('kishi') || k.startsWith('kishi') ? 'round' : 'flat'].push(things[things.length - 1]); }
    // trays and lids are the same for every kind: one lot of each
    for (const k in D) if (D[k].length) { const n = D[k].reduce((q, t) => q + t.n, 0), a = new Float32Array(n * 12), l = new Uint8Array(n * 16); let i = 0; for (const t of D[k]) { a.set(t.a, i * 12); l.set(t.l, i * 16); i += t.n; } const all = (order, ...L) => things.push({ n, a, l, order, L }); if (k === 'round') all(-4, ['bowl', K.tray, 1.6], ['bowllo', K.trayL, 40]); else { all(-4, ['tray', K.tray, 1.6], ['traylo', K.trayL, 40]); all(2, ['lid', K.lid, 4.5]); } }
    return { K, J, G, env, fl, things, mat: press ? [...K.mats, press] : K.mats, cap: new THREE.Vector3(...J.cap), ec: new THREE.Vector3(...J.env), zone: new THREE.Vector2(...J.zone), steel: new THREE.Vector2(...J.steel), box: new THREE.Vector4(...J.box), floor: K.mk({ FLOOR: 1, PHOTO: 1 }, { map: { value: K.tile }, nmap: { value: K.tileN }, lmap: { value: fl } }) };
  }));
}
// one such place: M puts it into the station's group
export class Real {
  constructor(R, M, g, x0, door, u = 0) { this.u = u; /* how far its middle lies from the station's, along the platform */ const K = R.K; this.R = R; this.g = new THREE.Group(); const G = this.g; G.matrixAutoUpdate = false; G.matrix.copy(M); G.userData.real = 1; const { J } = R, T = (x, r, s) => new THREE.Matrix4().makeTranslation(x, 0, 0).multiply(new THREE.Matrix4().makeRotationY(r)).multiply(new THREE.Matrix4().makeScale(s, s, s));
    const add = (n, mat, L, o = 0) => { const m = sole(new THREE.InstancedMesh(R.G[n], mat, L.length)); L.forEach((q, i) => m.setMatrixAt(i, q)); m.matrixAutoUpdate = false; m.renderOrder = o; m.frustumCulled = true; const wide = n[0] === 'b' || n[0] === 'e' || n === 'farF'; m.boundingSphere = new THREE.Sphere(new THREE.Vector3(wide ? 0 : J.off || 0, 2.2, 0), wide ? 14.5 : J.door ? 4.9 : 3.8); G.add(m); return m; }, two = s => [T(0, 0, s), T(0, Math.PI, s)]; this.sides = two(4);
    const pair = J.once ? [T(J.off || 0, 0, J.sc || 4)] : two(4); this.near = [add('stall', R.mat, pair, -4)]; this.away = [add('farF', R.mat, [T(0, 0, 16)], -4)]; this.goods = R.things.map(t => ({ t, now: new Int8Array(t.n).fill(-1), was: new Int8Array(t.n).fill(-1), M: t.L.map(([shape, mat]) => { const s = K.shape(shape), g = new THREE.InstancedBufferGeometry(); for (const k in s) k === 'idx' ? g.setIndex(s.idx) : g.setAttribute(k, s[k]); const a = new THREE.InstancedInterleavedBuffer(new Float32Array(t.n * 12), 12).setUsage(THREE.DynamicDrawUsage), l = new THREE.InstancedInterleavedBuffer(new Uint8Array(t.n * 16), 16).setUsage(THREE.DynamicDrawUsage); ['iA', 'iB', 'iC'].forEach((k, i) => g.setAttribute(k, new THREE.InterleavedBufferAttribute(a, 4, i * 4))); ['l0', 'l1', 'l2', 'l3'].forEach((k, i) => g.setAttribute(k, new THREE.InterleavedBufferAttribute(l, 4, i * 4, true))); g.instanceCount = 0; const m = new THREE.Mesh(g, mat); m.matrixAutoUpdate = false; m.renderOrder = t.order; m.frustumCulled = false; m.userData.a = a; m.userData.l = l; m.visible = false; G.add(m); return m; }) }));
    this.look = new THREE.Vector3(9, 0, 0); this.at = new THREE.Vector3(1e9, 0, 0); if (R.G.glass) this.near.push(add('glass', K.glass, pair, 3)); this.door = R.G.doorl && (door || { o: 0 }); this.leaf = this.door ? [['doorl', -1], ['doorr', 1]].map(([n, s]) => [s, add(n, R.mat, pair, -4), add(n + 'g', K.glass, pair, 3)]) : []; for (const [, a, b] of this.leaf) this.near.push(a, b); { const L = [T(-6.25, 0, 8), T(6.25, 0, 8)]; this.near.push(add('bay', R.mat, L, -4)); } { const L = [T(0, 0, 16).setPosition(0, .012, 0)]; this.near.push(add('edge', R.mat, L, -3)); }
    const f = new THREE.PlaneGeometry(J.zone[0] * 2 + .03, J.zone[1] * 2).rotateX(-Math.PI / 2); if (x0 != null) for (const i of [0, 2]) f.attributes.position.setX(i, x0); /* a stairwell reaches into this piece */ f.setAttribute('lit', new THREE.BufferAttribute(new Uint8Array(16), 4, true)); const q = new THREE.Mesh(f, R.floor); q.renderOrder = -3; q.position.y = .008; /* thin layers lie millimetres above one another; a slope offset would let them show through walls when seen from the side */ q.matrixAutoUpdate = false; q.updateMatrix(); G.add(q); g.add(G); this.inv = new THREE.Matrix4(); this.v = new THREE.Vector3(); this.m = new THREE.Matrix4();
    const s = this.feet = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), K.shade, 48); s.frustumCulled = false; s.count = 0; s.renderOrder = 1; G.add(s); G.updateMatrixWorld(true);
    // several such places share their materials: each sets where the eye and the sun are, seen from itself, just before it is drawn
    this.eye = new THREE.Vector3(); this.sun = new THREE.Vector3(0, 1, 0); this.half = 1; const me = this, O = K.own, set = function (r, s, c, g, m) { O.uEye.value.copy(me.eye); O.uSun.value.copy(me.sun); O.uHalf.value = me.half; O.uFu.value = me.u; O.uCap.value.copy(R.cap); O.uEcap.value = J.envcap; O.uEc.value.copy(R.ec); O.uZone.value.copy(R.zone); O.uSteel.value.copy(R.steel); O.uBox.value.copy(R.box); O.emap.value = R.env; if (m.userData.at !== me) { m.userData.at = me; m.uniformsNeedUpdate = true; } }; for (const m of G.children) if (m !== s) m.onBeforeRender = set; }
  frame(eye) { const G = this.g, e = this.eye; this.inv.copy(G.matrixWorld).invert(); e.copy(eye).applyMatrix4(this.inv); this.sun.copy(RU.uSunW.value).transformDirection(this.inv); const d = Math.hypot(Math.max(0, Math.abs(e.x) - 3), e.z, e.y - 1.5); G.visible = d < 260; this.half = e.z < 0 ? -1 : 1; const afar = d / Math.max(1, RU.zoom) > (this.afar ? 20 : 22); if (afar !== this.afar) { this.afar = afar; for (const m of this.near) m.visible = !afar; for (const m of this.away) m.visible = afar; } this.sort(e, d); if (d < 45) RU.on = 1;
    if (this.door) { const t = performance.now(), dt = Math.min(.1, (t - (this.t || t)) / 1000), D = this.door, { sc = 4, off = 0 } = this.R.J, dx = (this.R.J.door || 3.2) - 3.2, by = p => p.x > 1.9 + dx && p.x < 4.7 + dx && Math.abs(p.z) < 1.0; this.t = t; let want = e.y > -.5 && e.y < 2.6 && by(e) ? 1 : 0; for (let i = 0; i < RU.feet.length && !want; i += 3) { const p = this.v.set(RU.feet[i], RU.feet[i + 1], RU.feet[i + 2]).applyMatrix4(this.inv); if (Math.abs(p.y) < .3 && p.x > 2.55 + dx && p.x < 3.75 + dx && Math.abs(p.z) < .6) want = 1; }
      if (D.o !== want) { D.o += Math.max(-dt / .9, Math.min(dt / .6, want - D.o)); const k = D.o * D.o * (3 - 2 * D.o) * .475; for (const [s, a, b] of this.leaf) for (const m of [a, b]) { m.setMatrixAt(0, this.m.makeScale(sc, sc, sc).setPosition(off, 0, s * k)); m.instanceMatrix.needsUpdate = true; } } }
    const F = RU.feet, q = this.v, S = this.feet; let n = 0; for (let i = 0; i < F.length && n < 48; i += 3) { q.set(F[i], F[i + 1], F[i + 2]).applyMatrix4(this.inv); if (Math.abs(q.y) > .3 || Math.abs(q.x) > 12.6 || Math.abs(q.z) > 5.5) continue; S.setMatrixAt(n++, this.m.makeScale(1.05, 1, 1.05).setPosition(q.x, .026, q.z)); } S.count = n; S.visible = n > 0; if (n) S.instanceMatrix.needsUpdate = true; }
  // which goods are drawn how: fine ones close to the eye, plain ones further off, none outside the view. Looked at again when the eye has moved or turned a little
  sort(e, d) { const h = this.R.J.once ? 1 : this.half, V = this.v.copy(RU.look).transformDirection(this.inv), z = Math.max(1, RU.zoom), off = !this.R.J.once && Math.abs(e.z) < 1.12 || this.afar; /* the goods of the side you stand on; the other side's are behind the wall */
    if (off) { if (!this.off) { this.off = true; for (const q of this.goods) for (const m of q.M) m.visible = false; } return; } if (!this.off && Math.abs(z / this.z - 1) < .08 && Math.abs(RU.cone - this.cone) < .02 && this.h === h && V.angleTo(this.look) * z < .10 && e.distanceTo(this.at) < .06 / z + d * .02) return; this.off = false; this.z = z; this.cone = RU.cone; /* the angle follows the zoom one picture later */ this.h = h; this.look.copy(V); this.at.copy(e);
    const x = e.x * h, y = e.y, w = e.z * h, vx = V.x * h, vy = V.y, vz = V.z * h, half = RU.cone + .14 / z + .02;
    for (const { t, now, was, M } of this.goods) { const A = t.a, L = t.L; let ch = false; for (let i = 0; i < t.n; i++) { const X = A[i * 12] - x, Y = A[i * 12 + 1] + .05 - y, Z = A[i * 12 + 2] - w, D = Math.sqrt(X * X + Y * Y + Z * Z); let k = -1; if (D < .35 || Math.acos(Math.min(1, (X * vx + Y * vy + Z * vz) / D)) < half + .13 / D) { const q = D / z; k = L.findIndex((l, j) => q < l[2] * (was[i] === j ? 1.12 : 1)); } now[i] = k; if (k !== was[i]) ch = true; }
      if (!ch) continue; was.set(now); M.forEach((m, k) => { const a = m.userData.a, l = m.userData.l; let n = 0; for (let i = 0; i < t.n; i++) if (now[i] === k) { a.array.set(A.subarray(i * 12, i * 12 + 12), n * 12); l.array.set(t.l.subarray(i * 16, i * 16 + 16), n * 16); n++; } m.geometry.instanceCount = n; m.visible = n > 0; if (n) { a.needsUpdate = l.needsUpdate = true; } }); } }
  dispose() { RU.on = 0; const { K, G, fl, env } = this.R; for (const t of [...K.tex, fl, env]) t.dispose(); for (const k in G) G[k].dispose(); for (const q of this.goods) for (const m of q.M) m.geometry.dispose(); for (const m of this.g.children) m.dispose && m.dispose(); } // the pictures go up to the graphics chip again when you come back
}
// the platform between the shops: every 25 m of it is the same piece, so all of them are drawn together. L: for each its place in the station's group
export class Wide {
  constructor(R, L, g, us = []) { const { K, J, G } = R, n = L.length; this.R = R; this.L = L.map(M => ({ M, inv: M.clone().invert(), d: 0, s: -1, on: true })); this.g = new THREE.Group(); this.g.matrixAutoUpdate = false; const wide = (m, k) => { const q = new THREE.ShaderMaterial({ vertexShader: m.vertexShader, fragmentShader: m.fragmentShader, defines: { ...m.defines, WIDE: k }, fog: true }); q.uniforms = m.uniforms; return q; }, use = new Set([...G.nearF.groups, ...G.farF.groups].map(q => q.materialIndex)), mats = K.mats.map((m, i) => use.has(i) ? wide(m, '16.') : m); this.own = [...use].map(i => mats[i]);
    const f = new THREE.PlaneGeometry(J.zone[0] * 2 + .03, J.zone[1] * 2).rotateX(-Math.PI / 2); f.translate(0, .008, 0); f.setAttribute('lit', new THREE.BufferAttribute(new Uint8Array(16), 4, true)); this.us = us; this.aU = new THREE.InstancedBufferAttribute(new Float32Array(n), 1).setUsage(THREE.DynamicDrawUsage); f.setAttribute('aU', this.aU); const fm = wide(R.floor, '1.'); this.own.push(fm); this.geo = f; this.eye = new THREE.Vector3(); this.sun = new THREE.Vector3(); this.v = new THREE.Vector3(); this.m = new THREE.Matrix4(); this.inv = new THREE.Matrix4(); this.dir = new THREE.Matrix4().extractRotation(L[n >> 1]).invert();
    const me = this, O = K.own, set = function (r, s, c, g, m) { O.uEye.value.copy(me.eye); O.uSun.value.copy(me.sun); O.uHalf.value = 1; O.uCap.value.copy(R.cap); O.uEcap.value = J.envcap; O.uEc.value.copy(R.ec); O.uZone.value.copy(R.zone); O.uSteel.value.copy(R.steel); O.uBox.value.copy(R.box); O.emap.value = R.env; if (m.userData.at !== me) { m.userData.at = me; m.uniformsNeedUpdate = true; } }, add = (geo, mat, o) => { const m = sole(new THREE.InstancedMesh(geo, mat, n)); m.count = 0; m.matrixAutoUpdate = false; m.renderOrder = o; m.frustumCulled = false; m.visible = false; m.onBeforeRender = set; this.g.add(m); return m; };
    this.near = add(G.nearF, mats, -4); this.far = add(G.farF, mats, -4); this.floor = add(f, fm, -3); const q = this.feet = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), K.shade, 64); q.frustumCulled = false; q.count = 0; q.renderOrder = 1; q.matrixAutoUpdate = false; this.g.add(q); g.add(this.g); this.g.updateMatrixWorld(true); }
  // which pieces are fine, which plain, which out of sight; true when a piece came into or went out of reach (its roof seen from the air is then the station's own again)
  frame(eye) { const v = this.v, z = Math.max(1, RU.zoom); this.inv.copy(this.g.matrixWorld).invert(); this.eye.copy(eye).applyMatrix4(this.inv); this.sun.copy(RU.uSunW.value).transformDirection(this.inv).transformDirection(this.dir); const V = this.look || (this.look = new THREE.Vector3()); V.copy(RU.look).transformDirection(this.inv); const half = RU.cone + .12; let ch = false, turn = false, on = 0, near = 1e9;
    for (const q of this.L) { v.copy(this.eye).applyMatrix4(q.inv); const d = Math.hypot(Math.max(0, Math.abs(v.x) - 12.5), Math.max(0, Math.abs(v.z) - 5.8), v.y - 1.5); near = Math.min(near, d); const out = d > (q.on ? 262 : 250); if (out === q.on) { q.on = !out; turn = true; } let s = -1; if (!out) { if (d > 4) { const e = q.M.elements, X = e[12] - this.eye.x, Y = e[13] + 2.2 - this.eye.y, Z = e[14] - this.eye.z, D = Math.hypot(X, Y, Z); if (D > 14.4 && Math.acos(Math.max(-1, Math.min(1, (X * V.x + Y * V.y + Z * V.z) / D))) > half + Math.asin(14.4 / D)) s = -2; } if (s === -1) s = d / z < (q.s === 1 ? 13 : 11) ? 1 : 0; } if (s !== q.s) { q.s = s; ch = true; } }
    if (near < 40) RU.on = 1; if (ch) { let a = 0, b = 0, c = 0; for (const q of this.L) { if (q.s < 0) continue; if (q.s) this.near.setMatrixAt(a++, q.M); else this.far.setMatrixAt(b++, q.M); this.aU.array[c] = this.us[this.L.indexOf(q)] || 0; this.floor.setMatrixAt(c++, q.M); } for (const [m, n] of [[this.near, a], [this.far, b], [this.floor, c]]) { m.count = n; m.visible = n > 0; m.instanceMatrix.needsUpdate = true; } this.aU.needsUpdate = true; }
    const F = RU.feet, S = this.feet; let n = 0; if (near < 40) for (let i = 0; i < F.length && n < 64; i += 3) { v.set(F[i], F[i + 1], F[i + 2]).applyMatrix4(this.inv); for (const q of this.L) { if (q.s < 0) continue; const e = q.inv.elements, x = e[0] * v.x + e[8] * v.z + e[12], zz = e[2] * v.x + e[10] * v.z + e[14]; if (Math.abs(x) > 12.5 || Math.abs(zz) > 5.5 || Math.abs(v.y - q.M.elements[13]) > .3) continue; S.setMatrixAt(n++, this.m.makeScale(1.05, 1, 1.05).setPosition(v.x, q.M.elements[13] + .026, v.z)); break; } } S.count = n; S.visible = n > 0; if (n) S.instanceMatrix.needsUpdate = true; return turn; }
  dispose() { const { fl, env, G } = this.R; fl.dispose(); env.dispose(); for (const k in G) G[k].dispose(); this.geo.dispose(); for (const m of this.own) m.dispose(); for (const m of this.g.children) m.dispose(); }
}
// ---------- the shops inside a station (tools/real/rooms.py): seventeen pieces of furniture with their goods and light; every shop is filled from them, whatever its size ----------
const ROOMS = {}; const LAMPS = { uSky: { value: new THREE.Vector3() }, uLamp: { value: new THREE.Vector3(1, .985, .95) }, uShop: { value: new THREE.Vector3(1, .95, .86) }, uSunC: { value: new THREE.Vector3() } }; // inside it is as bright by day as by night
export const roomLight = ex => { LAMPS.uLamp.value.set(1, .985, .95).multiplyScalar(1.12 * ex); LAMPS.uShop.value.set(1, .95, .86).multiplyScalar(1.12 * ex); };
// kit: 'rooms' the shops' furniture, 'rest' the fronts of the three restaurants (tools/real/rest.py)
export function loadRooms(kit = 'rooms') { return ROOMS[kit] || kit === 'vend' && (ROOMS.vend = loadVend()) || kit === 'fit' && (ROOMS.fit = loadFit()) || (ROOMS[kit] = loadKit().then(K => Promise.all([K, json(kit), bin(kit), fetch(url(kit + 'E.webp')).then(r => r.blob()).then(b => createImageBitmap(b, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' })).then(cube), PRESS || (PRESS = K2('press', 1, 0, 3).then(t => { K.tex.push(t); return K.flat(t); })), K2(kit === 'rest' ? 'rest' : 'gift', 1, 0, 3)])).then(([K, J, B, env, press, gift]) => {
  const u0 = { ...LAMPS, uRB: { value: new THREE.Vector3(6, 2.8, 3.6) }, emap: { value: env } }, own = u0.uRB, G = { ROOM: 1 }, mk = (m, d) => K.mk({ ...m.defines, ...G, ...d }, { ...Object.fromEntries(['map', 'nmap', 'lab', 'uLiq', 'uPl', 'uCapC', 'uTop'].filter(k => m.uniforms[k]).map(k => [k, m.uniforms[k]])), ...u0 }, { vs: m.vertexShader, fs: m.fragmentShader, p: m.transparent ? { transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor } : {} });
  const all = o => Object.fromEntries(Object.entries(o).map(([k, m]) => [k, mk(m)])), mats = [...K.mats, press, K.flat(gift)].map(m => mk(m)), R = { K, J, B, env, gift, mats, bottle: all(K.bottle), lite: all(K.lite), ...all({ dish: K.dish, dishL: K.dishL, tray: K.tray, trayL: K.trayL, lid: K.lid, glass: K.glass }), own, floor: (n, ts, tc, lm) => K.mk({ RFLOOR: 1, ...G }, { map: K.mats[3 + K.J.photos.indexOf(n)].uniforms.map, nmap: K.mats[3 + K.J.photos.indexOf(n)].uniforms.nmap, lmap: { value: lm }, uTs: { value: new THREE.Vector3(...ts) }, uTc: { value: new THREE.Vector3(...tc) }, ...u0 }) };
  return R; })); }
// the drinks machines (tools/real/vend.py): all they need is a sheet of their own, the labels and the shapes of the bottles, so that any station can have them without the shops' pictures
const VL = { uSky: { value: new THREE.Vector3() }, uLamp: { value: new THREE.Vector3() }, uShop: { value: new THREE.Vector3(1, .985, .95) }, uSunC: { value: new THREE.Vector3() } };
function loadVend() { return Promise.all([json('vendm'), bin('vend'), json('vendb'), bin('vendb'), K2('vend', 1, 0, 6), labels1(), fetch(url('vendE.webp')).then(r => r.blob()).then(b => createImageBitmap(b, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' })).then(cube)]).then(([J, B, JB, BB, map, lab, env]) => {
  const { own, mk } = base(), uRB = { value: new THREE.Vector3(6, 3.6, 3.6) }, u0 = { ...VL, uRB, emap: { value: env } }, m1 = (d, u, o) => mk({ ROOM: 1, ...d }, { ...u, ...u0 }, o), b = bottles(m1, lab, JB.drinks), m = m1({ VEND: 1 }, { map: { value: map } }); for (const p of Object.values(J.pieces)) for (const k of ['stall', 'prox']) if (p[k]) for (const q of [...(p[k].groups || []), ...(p[k].farg || [])]) q[2] = 0;
  return { K: { J: JB, own, mk, shape: shaper(JB, BB), tex: [map, lab] }, J, B, env, mats: [m], ...b, glass: m1({}, {}, { fs: GS, p: CLEAR }), own: uRB, light: out => { if (out) { VL.uSky.value.copy(RU.uSky.value).multiplyScalar(out.sky); VL.uLamp.value.copy(RU.uLamp.value).multiplyScalar(out.lamp); } VL.uShop.value.set(1, .985, .95).multiplyScalar(out ? out.shop : 1); if (!out) { VL.uSky.value.set(0, 0, 0); VL.uLamp.value.copy(LAMPS.uLamp.value).multiplyScalar(2.2); } } }; }); }
// the furniture of a hall (tools/real/fit.py): ticket machines, lockers, benches, the counter with staff: one sheet, no goods
function loadFit() { return Promise.all([json('fitm'), bin('fit'), K2('fit', 1, 0, 6), fetch(url('fitE.webp')).then(r => r.blob()).then(b => createImageBitmap(b, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' })).then(cube)]).then(([J, B, map, env]) => {
  const { own, mk } = base(), uRB = { value: new THREE.Vector3(9, 3.2, 6) }, u0 = { ...VL, uRB, emap: { value: env } }; for (const p of Object.values(J.pieces)) for (const k of ['stall']) if (p[k]) for (const q of [...(p[k].groups || []), ...(p[k].farg || [])]) q[2] = 0;
  return { K: { J: {}, own, mk, tex: [map] }, J, B, env, mats: [mk({ ROOM: 1, VEND: 1 }, { map: { value: map }, ...u0 })], bottle: {}, lite: {}, glass: mk({ ROOM: 1 }, u0, { fs: GS, p: CLEAR }), own: uRB, light: () => { VL.uSky.value.set(0, 0, 0); VL.uShop.value.set(1, .985, .95); VL.uLamp.value.copy(LAMPS.uLamp.value).multiplyScalar(FITK.lamp); } }; }); }
export const FITK = { lamp: 1.3 };
const QC = [[1, 0], [0, 1], [-1, 0], [0, -1]]; // quarter turns: cos, sin
// S: { kind, b: [u0, u1, w0, w1], q: the way its front faces, pieces: [name, x, z, q] from the middle }; M: the middle of its floor in the station's group
export class Room {
  constructor(R, S, M, g) { this.R = R; this.S = S; this.g = new THREE.Group(); this.g.matrixAutoUpdate = false; this.g.matrix.copy(M); g.add(this.g); this.g.updateMatrixWorld(true); this.g.userData.dr = 1; this.g.visible = false; this.inv = this.g.matrixWorld.clone().invert(); this.hx = (S.b[1] - S.b[0]) / 2; this.hz = (S.b[3] - S.b[2]) / 2; this.L = S.q % 2 ? this.hz : this.hx; this.D = S.q % 2 ? this.hx : this.hz; this.eye = new THREE.Vector3(); this.look = new THREE.Vector3(); this.v = new THREE.Vector3(); this.at = new THREE.Vector3(1e9, 0, 0); this.was = new THREE.Vector3(9, 0, 0); this.ready = false; }
  // built a piece at a time
  *steps() { const { R, S, g } = this, { K, J, B } = R, HC = 2.80, H = this.L, D = this.D, C = J.cap, enc = (v, k) => Math.round(255 * Math.sqrt(Math.min(1, Math.max(0, v) / C[k]))), [qc, qs] = QC[S.q], turn = (a, z) => [qc * a + qs * z, qc * z - qs * a];
    // the lamps in the ceiling, by the same rule as where the light was worked out
    const nx = Math.max(1, Math.round(2 * H / 2.2)), nz = Math.max(1, Math.round(2 * D / 1.75)), P = []; for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) P.push([(i - (nx - 1) / 2) * 2 * H / nx, 2 * D * (j + .5) / nz - D]);
    const light = (x, y, z, a, b, c) => { let v = 0; for (const [px, pz] of P) { const dx = px - x, dy = HC - y, dz = pz - z, r2 = dx * dx + dy * dy + dz * dz + .05, n = dx * a + dy * b + dz * c; if (n > 0 && dy > 0) v += 15 * .36 * n * dy / (Math.PI * r2 * r2); } return v; }, amb = .30 * light(0, 0, 0, 0, 1, 0);
    const N = J.pieces, parts = [], V = { n: 0 }, shell = { p: [], n: [], u: [], l: [], i: [], s: [] };
    // the room itself: walls, ceiling with its lamps, the inner side of the front
    const bare = S.kind === 'rest' || S.kind === 'vend' || S.kind === 'fit'; /* pieces that stand in a hall: no room round them */ const quad = bare ? () => 0 : (o, ux, uy, w, h, nn, name, div = 1, em = 0, k = 1) => { const [v0, v1] = J.trim[name], a = Math.max(1, Math.ceil(w / div)), b = Math.max(1, Math.ceil(h / div)), e = shell.p.length / 3; for (let j = 0; j <= b; j++) for (let i = 0; i <= a; i++) { const s = w * i / a, t = h * j / b, x = o[0] + ux[0] * s + uy[0] * t, y = o[1] + ux[1] * s + uy[1] * t, z = o[2] + ux[2] * s + uy[2] * t, [X, Z] = turn(x, z), [A, C_] = turn(nn[0], nn[2]), l = (light(x, y, z, ...nn) + amb * (nn[1] < 0 ? 1.5 : 1)) * k * (y < .3 ? .75 : 1) * (nn[1] < 0 ? 1 : Math.min(1, .75 + .5 * Math.min(H - Math.abs(x) + Math.abs(nn[0]) * 9, D - Math.abs(z) + Math.abs(nn[2]) * 9))); shell.p.push(X, y, Z); shell.n.push(A, nn[1], C_); shell.u.push(s / 2.4, v0 + (v1 - v0) * (.1 + .8 * (t / h))); shell.l.push(0, enc(l, 1), 0, Math.round(em * 255)); }
      for (let j = 0; j < b; j++) for (let i = 0; i < a; i++) { const q = e + j * (a + 1) + i; shell.i.push(q, q + 1, q + a + 2, q, q + a + 2, q + a + 1); } };
    const X = [1, 0, 0], Y = [0, 1, 0], Z = [0, 0, 1], nX = [-1, 0, 0], nZ = [0, 0, -1], e = .045; quad([-H, .08, -D + e], X, Y, 2 * H, HC - .08, Z, 'white', .8); quad([-H + e, .08, D], nZ, Y, 2 * D, HC - .08, X, 'white', .8); quad([H - e, .08, -D], Z, Y, 2 * D, HC - .08, nX, 'white', .8); quad([-H, 0, -D + e + .008], X, Y, 2 * H, .08, Z, 'black', 2); quad([-H + e + .008, 0, D], nZ, Y, 2 * D, .08, X, 'black', 2); quad([H - e - .008, 0, -D], Z, Y, 2 * D, .08, nX, 'black', 2);
    quad([H, 2.545, D - e], nX, Y, 2 * H, HC - 2.545, nZ, 'white', 1); for (const s of [-1, 1]) quad([s < 0 ? -H + .3 : H, 0, D - e], nX, Y, .3, 2.55, nZ, 'white', .8); quad([-H, HC, -D], X, Z, 2 * H, 2 * D, [0, -1, 0], 'white', 1); // seen from below
    for (const [x, z] of P) { quad([x - .62, HC - .006, z - .17], X, Z, 1.24, .34, [0, -1, 0], 'grey', 2); quad([x - .6, HC - .010, z - .15], X, Z, 1.2, .30, [0, -1, 0], 'white', 2, 1); } for (let x = -H + H * 2 / nx; x < H - .1; x += H * 2 / nx) quad([x - .006, HC - .003, -D], X, Z, .012, 2 * D, [0, -1, 0], 'grey', 4); for (let z = -D + D * 2 / nz; z < D - .1; z += D * 2 / nz) quad([-H, HC - .003, z - .006], X, Z, 2 * H, .012, [0, -1, 0], 'grey', 4);
    yield;
    // everything that stands here in one lot of points; which triangles are drawn is chosen anew as you walk (choose)
    const list = S.pieces.map(([n, x, z, q]) => ({ n, m: N[n], x, z, q, c: QC[q][0], s: QC[q][1] })); let nv = shell.p.length / 3; for (const p of list) for (const k of ['stall', 'prox']) if (p.m[k]) nv += p.m[k].count; const pos = new Int16Array(nv * 4), nor = new Int8Array(nv * 4), uv = new Float32Array(nv * 2), lit = new Uint8Array(nv * 4), F = 32767 / 16; { const n = shell.p.length / 3; for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) { pos[i * 4 + k] = Math.round(shell.p[i * 3 + k] * F); nor[i * 4 + k] = Math.round(shell.n[i * 3 + k] * 127); } uv.set(shell.u); lit.set(shell.l); V.n = n; }
    const lot = (a, g, o) => g.map(([s, c, m]) => { const q = new Uint32Array(c); for (let i = 0; i < c; i++) q[i] = a[s + i] + o; return [m, q]; }); this.shell = [[0, new Uint32Array(shell.i)]]; let cnt = shell.i.length;
    for (const p of list) { yield; p.r = 0; for (const k of ['stall', 'prox']) { const m = p.m[k]; if (!m) continue; const a = new Int16Array(B, m.pos, m.count * 4), b = new Int8Array(B, m.nor, m.count * 4), o = V.n; for (let i = 0; i < m.count; i++) { const x = a[i * 4] / 4, z = a[i * 4 + 2] / 4, j = (o + i) * 4; p.r = Math.max(p.r, x * x + z * z); pos[j] = Math.round(p.c * x + p.s * z + p.x * F); pos[j + 1] = Math.round(a[i * 4 + 1] / 4); pos[j + 2] = Math.round(p.c * z - p.s * x + p.z * F); const u = b[i * 4], w = b[i * 4 + 2]; nor[j] = p.c * u + p.s * w; nor[j + 1] = b[i * 4 + 1]; nor[j + 2] = p.c * w - p.s * u; } uv.set(new Float32Array(B, m.uv, m.count * 2), o * 2); lit.set(new Uint8Array(B, m.lit, m.count * 4), o * 4); V.n += m.count;
        if (k === 'stall') { p.fine = lot(new Uint16Array(B, m.idx, m.index), m.groups, o); p.plain = m.farn ? lot(new Uint16Array(B, m.far, m.farn), m.farg, o) : p.fine; cnt += Math.max(m.index, m.farn || 0); } else { p.card = lot(new Uint16Array(B, m.far, m.farn), m.farg, o); cnt += m.farn; } } p.r = Math.sqrt(p.r) / F + .1; p.lod = -9; }
    const G = this.geo = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.BufferAttribute(pos, 4, true)); G.setAttribute('normal', new THREE.BufferAttribute(nor, 4, true)); G.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); G.setAttribute('lit', new THREE.BufferAttribute(lit, 4, true)); this.ix = new THREE.BufferAttribute(new Uint32Array(cnt), 1).setUsage(THREE.DynamicDrawUsage); G.setIndex(this.ix); this.list = list;
    const me = this, O = K.own, set = function (r, s, c, g, m) { O.uEye.value.copy(me.eye); O.uHalf.value = 1; O.uCap.value.set(...J.cap); O.uEcap.value = J.envcap; O.uSteel.value.set(...J.steel); O.uBox.value.set(...J.box); if (R.light) R.light(S.out); else S.kind === 'rest' ? R.own.value.set(6, 3.2, 3.6) : R.own.value.set(me.hx, HC, me.hz); if (m.userData.at !== me) { m.userData.at = me; m.uniformsNeedUpdate = true; } }, add = (geo, mat, o) => { const m = new THREE.Mesh(geo, mat); m.matrixAutoUpdate = false; m.frustumCulled = false; m.renderOrder = S.out && o < 2 ? o - 7 : o; /* on a platform they come first: what they cover need not be drawn */ m.onBeforeRender = set; this.g.add(m); m.updateMatrixWorld(true); return m; };
    this.main = add(G, R.mats, S.out ? 1.95 : 1.9); yield;
    // the light on the floor: the lamps' own, less what every piece keeps from the floor round it
    if (!bare) { const st = J.step, w = Math.ceil(2 * this.hx / st), h = Math.ceil(2 * this.hz / st), px = new Uint8Array(w * h * 4), T = new Float32Array(w * h), c4 = 5, gw = Math.ceil(w / c4) + 1, gh = Math.ceil(h / c4) + 1, gr = new Float32Array(gw * gh); for (let j = 0; j < gh; j++) for (let i = 0; i < gw; i++) { const x = i * c4 * st - this.hx, z = j * c4 * st - this.hz, a = qc * x - qs * z, b = qs * x + qc * z, ed = Math.min(H - Math.abs(a), D + b); gr[j * gw + i] = (light(a, 0, b, 0, 1, 0) + amb) * Math.min(1, .72 + .5 * Math.max(0, ed)); }
      yield; for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const fx = i / c4, fz = j / c4, a = fx | 0, b = fz | 0, u = fx - a, v = fz - b, q = b * gw + a; T[j * w + i] = (gr[q] * (1 - u) + gr[q + 1] * u) * (1 - v) + (gr[q + gw] * (1 - u) + gr[q + gw + 1] * u) * v; }
      for (const p of list) { yield; const m = p.m.shade, a = new Uint8Array(B, m.a, m.w * m.h), r = Math.hypot(Math.max(-m.x, m.x + m.w * st), Math.max(-m.z, m.z + m.h * st)); for (let j = Math.max(0, Math.floor((p.z - r + this.hz) / st)); j < Math.min(h, (p.z + r + this.hz) / st); j++) for (let i = Math.max(0, Math.floor((p.x - r + this.hx) / st)); i < Math.min(w, (p.x + r + this.hx) / st); i++) { const x = (i + .5) * st - this.hx - p.x, z = (j + .5) * st - this.hz - p.z, u = (p.c * x - p.s * z - m.x) / st - .5, v = (p.s * x + p.c * z - m.z) / st - .5; if (u < 0 || v < 0 || u >= m.w - 1 || v >= m.h - 1) continue; const U = u | 0, W = v | 0, f = u - U, g = v - W, q = W * m.w + U, k = ((a[q] * (1 - f) + a[q + 1] * f) * (1 - g) + (a[q + m.w] * (1 - f) + a[q + m.w + 1] * f) * g) / 255; T[j * w + i] *= Math.pow(Math.min(1, k * 1.02), 1.7); } }
      for (let i = 0; i < w * h; i++) { px[i * 4 + 1] = enc(T[i], 1); px[i * 4 + 3] = 255; } const t = this.lm = new THREE.DataTexture(px, w, h); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; const f = this.fgeo = new THREE.PlaneGeometry(this.hx / 8, this.hz / 8).rotateX(-Math.PI / 2); f.translate(0, .006 / 16, 0); f.setAttribute('lit', new THREE.BufferAttribute(new Uint8Array(16), 4, true)); this.floorM = S.kind === 'cafe' ? R.floor('pwood', [1.6, 0, .55], [.62, .50, .40], t) : R.floor('stone', [1.5, .6, .26], S.kind === 'gift' ? [1.5, 1.42, 1.28] : [1.55, 1.52, 1.46], t); add(f, this.floorM, 1.95); }
    else if (S.kind !== 'vend' && S.kind !== 'fit') for (const p of list) { yield; const m = p.m.shade, a = new Uint8Array(B, m.a, m.w * m.h), px = new Uint8Array(m.w * m.h * 4); for (let i = 0; i < a.length; i++) px[i * 4 + 3] = Math.round((255 - a[i]) * .82); const t = new THREE.DataTexture(px, m.w, m.h); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; const g = new THREE.PlaneGeometry(m.w * J.step, m.h * J.step).rotateX(-Math.PI / 2).translate(m.x + m.w * J.step / 2, .010, m.z + m.h * J.step / 2), uv = g.attributes.uv; for (let i = 0; i < 4; i++) uv.setY(i, 1 - uv.getY(i)); const q = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, fog: false })); q.matrixAutoUpdate = false; q.matrix.makeRotationY(p.q * Math.PI / 2).setPosition(p.x, 0, p.z); q.renderOrder = 3; this.g.add(q); q.updateMatrixWorld(true); (this.soft = this.soft || []).push(t, g, q.material); (this.thin = this.thin || []).push(q); } // the hall's own floor lies there: only the shade of the front falls on it
    yield;
    // bottles and lunch boxes: all of a kind in the whole shop together, each chosen fine or plain by how near it is
    const T = new Map(); for (const p of list) for (const [t, m] of Object.entries(p.m.inst)) { if (!T.has(t)) T.set(t, []); T.get(t).push([p, m]); } const lots = [], join = (L, order, ...lod) => { const n = L.reduce((s, [, m]) => s + m.n, 0), a = new Float32Array(n * 16), l = new Uint8Array(n * 16), at = new Float32Array(n * 3), who = new Uint8Array(n); let i = 0; for (const [p, m] of L) { const s = new Float32Array(B, m.a, m.n * 12); l.set(new Uint8Array(B, m.l, m.n * 16), i * 16); for (let k = 0; k < m.n; k++, i++) { a.set(s.subarray(k * 12, k * 12 + 12), i * 16); a.set([p.x, p.z, p.c, p.s], i * 16 + 12); const x = s[k * 12], z = s[k * 12 + 2]; at[i * 3] = p.c * x + p.s * z + p.x; at[i * 3 + 1] = s[k * 12 + 1] + .05; at[i * 3 + 2] = p.c * z - p.s * x + p.z; who[i] = list.indexOf(p); } } lots.push({ n, a, l, at, who, order, lod }); };
    const flat = [], round = []; for (const [t, L] of T) { const k = t.slice(2); if (t[0] === 'b') join(L, 1.9, ['b_' + k, R.bottle[k], 1.25], ['l_' + k, R.bottle[k], 2.4], ['l_' + k, R.lite[k], 60]); else if (t[0] === 'r') join(L, 1.9, ['l_' + k, R.bottle[k], .7], ['l_' + k, R.lite[k], 12]); else { join(L, 1.9, ['f_' + k, R.dish, 1.25], ['g_' + k, R.dishL, 40]); flat.push(...L); } yield; }
    if (flat.length) { join(flat, 1.9, ['tray', R.tray, 1.6], ['traylo', R.trayL, 40]); join(flat, 3.2, ['lid', R.lid, 4.5]); }
    this.lots = []; for (const t of lots) { yield; this.lots.push({ ...t, now: new Int8Array(t.n).fill(-1), was: new Int8Array(t.n).fill(-1), M: t.lod.map(([shape, mat]) => { const s = K.shape(shape), g = new THREE.InstancedBufferGeometry(); for (const k in s) k === 'idx' ? g.setIndex(s.idx) : g.setAttribute(k, s[k]); const a = new THREE.InstancedInterleavedBuffer(new Float32Array(t.n * 16), 16).setUsage(THREE.DynamicDrawUsage), l = new THREE.InstancedInterleavedBuffer(new Uint8Array(t.n * 16), 16).setUsage(THREE.DynamicDrawUsage); ['iA', 'iB', 'iC', 'iM'].forEach((k, i) => g.setAttribute(k, new THREE.InterleavedBufferAttribute(a, 4, i * 4))); ['l0', 'l1', 'l2', 'l3'].forEach((k, i) => g.setAttribute(k, new THREE.InterleavedBufferAttribute(l, 4, i * 4, true))); g.instanceCount = 0; const m = add(g, mat, t.order); m.userData.a = a; m.userData.l = l; m.visible = false; return m; }) }); }
    { const q = [], ix = []; for (const p of list) if (p.m.glass) { const m = p.m.glass, a = new Int16Array(B, m.pos, m.count * 4), b = new Int8Array(B, m.nor, m.count * 4), o = q.length / 6; for (let i = 0; i < m.count; i++) { const x = a[i * 4] / 4 / F, z = a[i * 4 + 2] / 4 / F, u = b[i * 4] / 127, w = b[i * 4 + 2] / 127; q.push((p.c * x + p.s * z + p.x) / 16, a[i * 4 + 1] / 4 / F / 16, (p.c * z - p.s * x + p.z) / 16, p.c * u + p.s * w, b[i * 4 + 1] / 127, p.c * w - p.s * u); } for (const i of new Uint16Array(B, m.idx, m.index)) ix.push(o + i); }
      if (ix.length) { const g = this.ggeo = new THREE.BufferGeometry(), b = new THREE.InterleavedBuffer(new Float32Array(q), 6), n = q.length / 6; g.setAttribute('position', new THREE.InterleavedBufferAttribute(b, 3, 0)); g.setAttribute('normal', new THREE.InterleavedBufferAttribute(b, 3, 3)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(n * 2), 2)); g.setAttribute('lit', new THREE.BufferAttribute(new Uint8Array(n * 4), 4, true)); g.setIndex(ix); this.pane = add(g, R.glass, 3.4); } }
    this.ready = true; }
  // the eye: which pieces are drawn fine, plain or not at all, and the same for every bottle; looked at again when the eye has moved or turned a little
  frame(eye, on) { const e = this.eye.copy(eye).applyMatrix4(this.inv), z = Math.max(1, RU.zoom), [qc, qs] = QC[this.S.q], f = qs * e.x + qc * e.z, a = Math.abs(qc * e.x - qs * e.z), out = Math.hypot(Math.max(0, Math.abs(e.x) - this.hx), Math.max(0, Math.abs(e.z) - this.hz)), V = this.look.copy(RU.look).transformDirection(this.inv), half = RU.cone + .14 / z + .02; const all = this.S.kind === 'vend' || this.S.kind === 'fit'; this.near = on && this.ready && this.show && out < (all ? this.near ? 160 : 150 : 70) * (all ? Math.min(z, 3) : z); let see = this.near && (all || out === 0 || f > this.D); /* a shop is open only in front */
    if (see && out > 1) { const r = Math.hypot(this.hx, this.hz), d = Math.hypot(e.x, e.y - 1.4, e.z); if (d > r && Math.acos(Math.max(-1, Math.min(1, -(e.x * V.x + (e.y - 1.4) * V.y + e.z * V.z) / d))) > half + Math.asin(r / d)) see = false; } if (this.g.visible !== see) { this.g.visible = see; this.z = 0; } if (!see) return; void a; if (all) { const c = out < 26 * z; if (this.pane && this.pane.visible !== c) for (const m of [this.pane, ...(this.thin || [])]) m.visible = c; }
    if (Math.abs(z / this.z - 1) < .08 && Math.abs(RU.cone - this.cone) < .02 && V.angleTo(this.was) * z < .10 && e.distanceTo(this.at) < .06 / z + out * .03) return; this.z = z; this.cone = RU.cone; this.was.copy(V); this.at.copy(e); let ch = false;
    for (const p of this.list) { const dx = p.x - e.x, dy = 1.1 - e.y, dz = p.z - e.z, d = Math.hypot(dx, dz), D = Math.hypot(d, dy), near = Math.max(.1, d - p.r * .8) / z / (this.S.kind === 'fit' ? 1.1 : this.S.kind === 'rest' || all ? 1.8 : 1); let l = near < (p.lod >= 2 ? 4.6 : 4) ? 2 : 1; if (p.card) l += near < (p.lod === 1 ? 11 : 12) ? 0 : -1; const r = Math.hypot(p.r, 1.25); if (D > r && Math.acos(Math.max(-1, Math.min(1, (dx * V.x + dy * V.y + dz * V.z) / D))) > half + Math.asin(r / D)) l = -1; if (l !== p.lod) { p.lod = l; ch = true; } }
    if (ch) { const A = this.ix.array, G = this.geo, by = new Map(), put = L => { for (const [m, q] of L) { let l = by.get(m); l || by.set(m, l = []); l.push(q); } }; put(this.shell); for (const p of this.list) { if (p.lod < 0) continue; put(p.lod === 2 ? p.fine : p.plain); if (p.lod === 0 && p.card) put(p.card); } let o = 0; G.clearGroups(); for (const [m, L] of by) { const s = o; for (const q of L) { A.set(q, o); o += q.length; } G.addGroup(s, o - s, m); } this.ix.clearUpdateRanges(); this.ix.addUpdateRange(0, o); this.ix.needsUpdate = true; }
    const ok = this.list.map(p => p.lod > 0); for (const { n, a, l, at, who, lod, now, was, M } of this.lots) { let ch = false; for (let i = 0; i < n; i++) { let k = -1; if (ok[who[i]]) { const x = at[i * 3] - e.x, y = at[i * 3 + 1] - e.y, w = at[i * 3 + 2] - e.z, D = Math.sqrt(x * x + y * y + w * w); if (D < .35 || Math.acos(Math.min(1, (x * V.x + y * V.y + w * V.z) / D)) < half + .13 / D) { const q = D / z; k = lod.findIndex((l, j) => q < l[2] * (was[i] === j ? 1.12 : 1)); } } now[i] = k; if (k !== was[i]) ch = true; }
      if (!ch) continue; was.set(now); M.forEach((m, k) => { const A = m.userData.a, L = m.userData.l; let c = 0; for (let i = 0; i < n; i++) if (now[i] === k) { A.array.set(a.subarray(i * 16, i * 16 + 16), c * 16); L.array.set(l.subarray(i * 16, i * 16 + 16), c * 16); c++; } m.geometry.instanceCount = c; m.visible = c > 0; if (c) A.needsUpdate = L.needsUpdate = true; }); } }
  dispose() { const { R } = this; for (const t of [this.lm, R.env, R.gift, ...R.K.tex]) t && t.dispose(); for (const q of [this.geo, this.fgeo, this.ggeo, this.floorM, ...(this.soft || [])]) q && q.dispose(); for (const t of this.lots || []) for (const m of t.M) m.geometry.dispose(); }
}
// the railings round the stairwells and the lifts' towers of a platform (tools/real/deck.py): all of a kind in one go, each with its frame. They stand in for the plain ones of hall.glb as long as you are near
let DECK = null; const loadDeck = () => DECK || (DECK = Promise.all([json('deckm'), bin('deck'), K2('deck', 1, 0, 6), fetch(url('vendE.webp')).then(r => r.blob()).then(b => createImageBitmap(b, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' })).then(cube)]).then(([J, B, map, env]) => { const { own, mk } = base(), G = {}; for (const [n, p] of Object.entries(J.pieces)) for (const k of ['stall', 'glass']) { const m = p[k]; if (!m) continue; const g = G[n + (k === 'glass' ? 'G' : '')] = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Int16Array(B, m.pos, m.count * 4), 4, true)); g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(B, m.nor, m.count * 4), 4, true)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(B, m.uv, m.count * 2), 2)); g.setAttribute('lit', new THREE.BufferAttribute(new Uint8Array(B, m.lit, m.count * 4), 4, true)); g.setIndex(new THREE.BufferAttribute(new Uint16Array(B, m.idx, m.index), 1)); }
  const u = { ...VL, uRB: { value: new THREE.Vector3(6, 3.6, 3.6) }, emap: { value: env } }; return { J, G, own, env, map, mat: mk({ ROOM: 1, WIDE: '4.', VEND: 1 }, { map: { value: map }, ...u }), glass: mk({ ROOM: 1, WIDE: '4.' }, u, { fs: GS, p: CLEAR }) }; }));
export class Fit {
  // L: [kind, its frame, emptied (true or false): takes the plain one away or puts it back]; lifts: for the doors, [lift, its frame]; out: how much of the sky's and the lamps' light comes here
  constructor(g, L, lifts, out, y = 0) { this.p = g; this.y = y; /* the floor these lifts' doors belong to; out.hall: under the hall's own lamps */ this.L = L.map(([k, M, hide]) => ({ k, M, hide, inv: M.clone().invert(), on: false, s: false })); this.lifts = lifts; this.out = out; this.v = new THREE.Vector3(); }
  make(R) { this.R = R; const g = this.g = new THREE.Group(); g.matrixAutoUpdate = false; g.userData.dr = 1; const O = R.own, me = this, e = this.eye = new THREE.Vector3(), set = (r, s, c, q, m) => { O.uEye.value.copy(e); O.uCap.value.set(...R.J.cap); O.uEcap.value = R.J.envcap; if (me.out.hall) { VL.uSky.value.set(0, 0, 0); VL.uLamp.value.copy(LAMPS.uLamp.value).multiplyScalar(me.out.hall); } else { VL.uSky.value.copy(RU.uSky.value).multiplyScalar(me.out.sky); VL.uLamp.value.copy(RU.uLamp.value).multiplyScalar(me.out.lamp); } VL.uShop.value.set(0, 0, 0); if (m.userData.at !== me) { m.userData.at = me; m.uniformsNeedUpdate = true; } }; this.m = {}; for (const k of ['well', 'lift', 'leaf']) for (const s of ['', 'G']) { const G = R.G[k + s], n = k === 'leaf' ? this.lifts.length * 2 : this.L.filter(q => q.k === k).length; if (!G || !n) continue; const m = this.m[k + s] = sole(new THREE.InstancedMesh(G, s ? R.glass : R.mat, n)); m.count = 0; m.visible = false; m.matrixAutoUpdate = false; m.frustumCulled = false; m.renderOrder = s ? 3.4 : -5; m.userData.dr = 1; m.onBeforeRender = set; g.add(m); } this.p.add(g); g.updateMatrixWorld(true); this.inv = g.matrixWorld.clone().invert(); }
  frame(eye, on) { const z = Math.max(1, RU.zoom), v = this.v; if (!this.R) { if (!on || this.ask) return; const w = this.p.matrixWorld; if (this.L.some(q => v.setFromMatrixPosition(q.M).applyMatrix4(w).distanceTo(eye) < 90)) { this.ask = 1; loadDeck().then(R => { if (!this.gone) { this.make(R); RU.gate(this.g); } }, x => console.warn('deck', x)); } return; }
    if (!this.ok) { if (this.g.children.some(m => m.userData.gq)) return; this.ok = true; } const e = this.eye.copy(eye).applyMatrix4(this.inv), V = this.look || (this.look = new THREE.Vector3()); V.copy(RU.look).transformDirection(this.inv); const half = RU.cone + .14 / z + .02; let ch = false;
    for (const q of this.L) { const a = q.M.elements, x = a[12] - e.x, y = a[13] + 1.2 - e.y, w = a[14] - e.z, d = Math.hypot(x, y, w), on1 = on && d < (q.on ? 78 : 72) * Math.min(z, 3), r = q.k === 'well' ? 4.8 : 2.4; if (on1 !== q.on) { q.on = on1; q.hide(on1); ch = true; } const s = on1 && (d < r || Math.acos(Math.max(-1, Math.min(1, (x * V.x + y * V.y + w * V.z) / d))) < half + Math.asin(r / d)); if (s !== q.s) { q.s = s; ch = true; } }
    if (ch) for (const k of ['well', 'lift']) for (const t of ['', 'G']) { const m = this.m[k + t]; if (!m) continue; let n = 0; for (const q of this.L) if (q.k === k && q.s) m.setMatrixAt(n++, q.M); m.count = n; m.visible = n > 0; m.instanceMatrix.needsUpdate = true; }
    const D = this.m.leaf; if (D) { let n = 0, c = ch; for (const [l, M] of this.lifts) { const q = this.L.find(q => q.l === l || q.M === M), o = l.y === this.y ? l.o : 0; if (!q) continue; if (q.fo !== o) { q.fo = o; c = true; } if (!q.s) continue; if (c) for (const s of [-1, 1]) D.setMatrixAt(n++, (this.T || (this.T = new THREE.Matrix4())).makeTranslation(s * (.25 + .48 * o), 0, 1.13).premultiply(M)); else n += 2; } if (c) { D.count = n; D.visible = n > 0; D.instanceMatrix.needsUpdate = true; } } }
  has(M) { const q = this.ok && this.L.find(q => q.M === M); return !!(q && q.on); }
  dispose() { this.gone = true; for (const k in this.m || {}) this.m[k].dispose(); if (this.R) { this.R.env.dispose(); this.R.map.dispose(); for (const k in this.R.G) this.R.G[k].dispose(); } }
}
