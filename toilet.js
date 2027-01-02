// Toilets on the trains: the round fixtures, the push-button door panels and the flushing water.
// Real ones looked at: Tokaido car 11 (label plate, green ring "あける" with ＜＞, red ring "しめる" with ＞＜), E7 (white box beside the door with round
// buttons and small navy squares), Tokaido toilet (dark coated bowl, no standing water, small drain). Sizes and timings are estimates.
import * as T from 'https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js';
const PI = Math.PI, lerp = (a, b, k) => a + (b - a) * k, V2 = (r, y) => new T.Vector2(r, y), cl = v => Math.max(0, Math.min(1, v));
const M4 = (x, y, z, rx = 0, ry = 0, rz = 0, sx = 1, sy = 1, sz = 1) => new T.Matrix4().compose(new T.Vector3(x, y, z), new T.Quaternion().setFromEuler(new T.Euler(rx, ry, rz)), new T.Vector3(sx, sy, sz));

// ---------- fixtures ----------
// a surface from f(a, v): a goes once round, v runs across it; uv = (a, v)
function surf(f, na, nv, flip) { const P = [], U = [], I = []; for (let i = 0; i <= na; i++) for (let j = 0; j <= nv; j++) { P.push(...f(i / na * PI * 2, j / nv)); U.push(i / na, j / nv); }
  for (let i = 0; i < na; i++) for (let j = 0; j < nv; j++) { const a = i * (nv + 1) + j, b = a + nv + 1; flip ? I.push(a, a + 1, b, b, a + 1, b + 1) : I.push(a, b, a + 1, b, b + 1, a + 1); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(U, 2)); g.setIndex(I); g.computeVertexNormals();
  const n = g.attributes.normal; for (let j = 0; j <= nv; j++) { const a = j, b = na * (nv + 1) + j, x = n.getX(a) + n.getX(b), y = n.getY(a) + n.getY(b), z = n.getZ(a) + n.getZ(b), l = Math.hypot(x, y, z) || 1; n.setXYZ(a, x / l, y / l, z / l); n.setXYZ(b, x / l, y / l, z / l); } return g; } // no seam
const push = (g, d) => { const q = g.clone(), p = q.attributes.position, n = q.attributes.normal; for (let i = 0; i < p.count; i++) p.setXYZ(i, p.getX(i) + n.getX(i) * d, p.getY(i) + n.getY(i) * d, p.getZ(i) + n.getZ(i) * d); return q; };
// inside of the bowl, rim to drain: [radius, height]; the plan is 1.28 times longer than wide
const LONG = 1.28, BIN = [[.168, .404], [.158, .386], [.146, .35], [.124, .3], [.094, .254], [.066, .22], [.046, .198], [.036, .182]], DRAIN = .182;
const binAt = v => { const k = v * (BIN.length - 1), i = Math.min(BIN.length - 2, Math.floor(k)), u = k - i, a = BIN[i], b = BIN[i + 1]; return [lerp(a[0], b[0], u), lerp(a[1], b[1], u)]; };
export const bowlR = y => { for (let i = BIN.length - 1; i > 0; i--) if (y <= BIN[i - 1][1]) return lerp(BIN[i][0], BIN[i - 1][0], cl((y - BIN[i][1]) / (BIN[i - 1][1] - BIN[i][1]))); return BIN[0][0]; };
// wall-hung urinal, seen from the wall outwards: x across, y up from its lowest point, z out from the wall. The rim is a leaning oval, low at the front
const bez = (a, b, c, d, v) => { const w = 1 - v; return [0, 1, 2].map(i => w * w * w * a[i] + 3 * w * w * v * b[i] + 3 * w * v * v * c[i] + v * v * v * d[i]); };
const rim = a => { const s = (1 - Math.cos(a)) / 2; return [.165 * Math.sin(a) * (1 - .1 * s), .2 + .47 * s, .335 - .225 * Math.pow(s, .85)]; };
export const UDR = [0, .078, .175];
const uin = (a, v) => { const s = (1 - Math.cos(a)) / 2, r = rim(a), k = Math.pow(s, .55); return bez(r, [r[0] * .95, r[1] - .05 - .05 * k, lerp(r[2] - .012, .03, k * .92)], [r[0] * .8, .088 + .03 * s, lerp(.285, .034, k)], UDR, v); };
const uout = (a, v) => { const s = (1 - Math.cos(a)) / 2, r = rim(a), c = Math.sin(a), w = [.2 * c, .01 + .72 * s, 0]; return bez(r, [r[0] * 1.17, r[1] + .012 + .02 * (s * 2 - 1), r[2] + .03 * (1 - s * .4)], [.205 * c, lerp(.03, r[1] + .05, Math.min(1, s * 1.15)), lerp(.2, .1, s)], w, v); };
let GEO = null;
export function fixtures() { if (GEO) return GEO;
  const outer = new T.LatheGeometry([V2(.13, 0), V2(.14, .03), V2(.115, .13), V2(.13, .24), V2(.175, .32), V2(.2, .37), V2(.205, .395), V2(.19, .41), V2(.168, .404)], 28); outer.scale(LONG, 1, 1);
  const inner = new T.LatheGeometry(BIN.map(q => V2(...q)), 36); inner.scale(LONG, 1, 1);
  const flap = new T.CircleGeometry(.037, 20); flap.rotateX(-PI / 2); flap.scale(LONG, 1, 1);
  const seat = new T.TorusGeometry(.16, .022, 8, 30); seat.rotateX(PI / 2); seat.scale(LONG, .55, 1);
  const lid = new T.CylinderGeometry(.175, .175, .022, 30); lid.scale(1.3, 1, 1);
  const film = push(surf((a, v) => { const [r, y] = binAt(v); return [Math.sin(a) * r * LONG, y, Math.cos(a) * r]; }, 40, 21), .0022); // the running water lies on the same surface
  const uo = surf(uout, 32, 8, true), ui = surf(uin, 32, 12), ufilm = push(surf(uin, 48, 24), .002);
  const hole = new T.CylinderGeometry(.026, .026, .004, 18), pool = new T.CircleGeometry(1, 36); pool.rotateX(-PI / 2);
  return (GEO = { outer, inner, flap, seat, lid, film, uo, ui, ufilm, hole, pool, hinge: new T.CapsuleGeometry(.055, .3, 4, 10), cap: new T.CylinderGeometry(.1, .1, .5, 12, 1, false, PI / 2, PI) }); }

// ---------- water ----------
// A thin sheet that follows the ceramic: streaks run down the surface, the front edge is ragged, it glints under the ceiling lamp, and it thins out
// into a few rivulets once the supply stops. The toilet adds a small pool at the drain that the vacuum pulls away.
const VS = `varying vec2 q; varying vec3 P, N; void main(){ q = uv; vec4 w = modelMatrix * vec4(position, 1.); P = w.xyz; N = normalize(mat3(modelMatrix) * normal); gl_Position = projectionMatrix * viewMatrix * w; }`;
const FS = `varying vec2 q; varying vec3 P, N; uniform float t, ph, t1, te, suck, lit; uniform vec3 lamp, tint; uniform int kind;
float h1(vec2 p){ vec3 a = fract(vec3(p.xyx) * .1031); a += dot(a, a.yzx + 33.33); return fract((a.x + a.y) * a.z); }
float vn(vec2 p, float per){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); float x0 = mod(i.x, per), x1 = mod(i.x + 1., per); return mix(mix(h1(vec2(x0, i.y)), h1(vec2(x1, i.y)), f.x), mix(h1(vec2(x0, i.y + 1.)), h1(vec2(x1, i.y + 1.)), f.x), f.y); }
void main(){ float cover = 0., h = 0., foam = 0., slope = 0.; vec3 n = normalize(N); vec3 V = normalize(cameraPosition - P);
  if (kind < 2) {
    float v = q.y, sw = kind == 0 ? v * v * (.35 + .5 * suck) + v * .12 : 0., u = q.x + sw, a = vn(vec2(u * 24., v * 2.6 - ph), 24.), b = vn(vec2(u * 53., v * 4.2 - ph * 1.55), 53.), c = vn(vec2(u * 13., v * 11. - ph * 2.1), 13.);
    h = a * .5 + b * .27 + c * .23;
    float wide = kind == 0 ? 1. : smoothstep(.02, .3 - .1 * v, (1. - cos(q.x * 6.2832)) * .5 * (1. + v * .9) - .24 + .16 * b);
    float far = .5 - .5 * cos(q.x * 6.2832); // 1 at the back of a urinal, where the water comes in first
    float front = (kind == 0 ? t * 2.1 : t * 1.7 - .55 * (1. - far)) - .34 * vn(vec2(q.x * 9., 3.), 9.) - .1 * vn(vec2(q.x * 21., 7.), 21.), on = smoothstep(0., .13, front - v), top = smoothstep(.0, .07, v - .02 - .03 * a);
    float gone = (t - t1) * 1.15 - .45 * vn(vec2(q.x * 12., 11.), 12.), off = 1. - smoothstep(0., .3, gone - v * .8), rv = smoothstep(.6, .78, a) * (1. - smoothstep(te - 1.6, te - .3, t));
    cover = on * wide * top * max(off, rv * .55); foam = (1. - smoothstep(.0, .2, front - v)) * on * (kind == 0 ? .5 : .3) + smoothstep(.66, .86, h) * .35 + smoothstep(.8, 1., v) * (kind == 1 ? .25 : .12);
    float wet = on * wide * top * (1. - smoothstep(te - 1.4, te, t));
    vec3 dx = dFdx(P), dy = dFdy(P); float hx = dFdx(h), hy = dFdy(h); vec3 r1 = cross(dy, n), r2 = cross(n, dx); float det = dot(dx, r1); vec3 g = sign(det) * (hx * r1 + hy * r2); n = normalize(abs(det) * n - .010 * (.25 + .75 * cover) * (1. - .85 * smoothstep(.55, .95, v)) * g); slope = clamp(dot(n - normalize(N), vec3(.35, .8, .3)), -.5, .5);
    cover = max(cover, wet * .16);
  } else { // the pool at the drain
    vec2 c = (q - .5) * 2.; float r = length(c), an = atan(c.y, c.x), arm = an * 3. / 6.2832 + log(r + .06) * (.9 + 1.6 * suck) + ph * .5, s = vn(vec2(arm * 4., r * 5. - ph * (.4 + 2. * suck)), 12.), f = vn(vec2(an * 2.5465 + ph * .7, r * 9. + ph), 16.);
    h = s; float hole = smoothstep(.0, .22, r - .75 * suck * suck); cover = (1. - smoothstep(.86, 1., r)) * hole * (.75 + .25 * s); foam = smoothstep(.5, .85, s) * .5 + smoothstep(.55, .95, r) * .35 * f + .25 * suck; n = normalize(vec3((s - .5) * .35, 1., (f - .5) * .35)); }
  vec3 R = reflect(-V, n); float k = R.y > .02 ? (lamp.y - P.y) / R.y : 99.; vec2 o = abs(P.xz + R.xz * k - lamp.xz); float gl = R.y > .02 ? (1. - smoothstep(.25, .5, o.x)) * (1. - smoothstep(.12, .3, o.y)) : 0.; // the ceiling lamp, broken up by the ripples
  float fr = pow(1. - max(0., dot(n, V)), 3.), sp = cover * (gl * .8 * (kind < 2 ? 1. - .8 * smoothstep(.5, .9, q.y) : 1.) + fr * .28), al = cover * ((kind == 1 ? .15 : .2) + .4 * h * h + .55 * foam + (kind == 1 ? .9 : .5) * abs(slope)); vec3 col = mix(tint, vec3(.95, .98, 1.), cl(foam * 1.1 + max(0., slope) * 1.2)) * (1. + min(0., slope) * 1.1) * lit;
  float A = clamp(al + sp, 0., .96); if (A < .004) discard; gl_FragColor = vec4((col * al + vec3(1.) * lit * 1.1 * sp) / max(al + sp, .001), A);
  #include <colorspace_fragment>
}`.replace('cl(foam * 1.1 + max(0., slope) * 1.2)', 'clamp(foam * 1.1 + max(0., slope) * 1.2, 0., 1.)');
let WM = null;
const waterMat = kind => { WM = WM || [0, 1, 2].map(k => new T.ShaderMaterial({ vertexShader: VS, fragmentShader: FS, transparent: true, depthWrite: false, extensions: { derivatives: true }, uniforms: { t: { value: -1 }, ph: { value: 0 }, t1: { value: 1 }, te: { value: 4 }, suck: { value: 0 }, lit: { value: 1 }, lamp: { value: new T.Vector3() }, tint: { value: new T.Color() }, kind: { value: k } } })); return WM[kind].clone(); };
// timings in seconds: rinse, then the valve opens and the vacuum takes it all at once; the urinal just rinses and drains
export const FLUSH = { rinse: 1.55, valve: 1.45, gone: 1.95, end: 3.9 }, UFLUSH = { rinse: 2.7, end: 5.2 };
// one flush: meshes made the first time they are needed. kind 'wc' or 'ur'; m places the fixture, lamp is the ceiling light above it
export function water(kind, g, m, lamp) { const G = fixtures(), wc = kind === 'wc', out = { t: -1, kind, ms: [] };
  const add = (geo, k, tint) => { const q = new T.Mesh(geo, waterMat(k)); q.matrixAutoUpdate = false; q.matrix.copy(m); q.visible = false; q.renderOrder = 4 + k; const u = q.material.uniforms; u.lamp.value.copy(lamp); u.tint.value.set(tint); u.t1.value = wc ? FLUSH.rinse : UFLUSH.rinse; u.te.value = wc ? FLUSH.end : UFLUSH.end; g.add(q); out.ms.push(q); return q; };
  add(wc ? G.film : G.ufilm, wc ? 0 : 1, wc ? 0x9fb9c6 : 0x7796a6); if (wc) out.pool = add(G.pool, 2, 0x8fb0bf); out.m = m.clone(); return out; }
export function waterStep(w, dt, lit) { if (w.t < 0) return; w.t += dt; const t = w.t, wc = w.kind === 'wc', F = FLUSH; if (t > (wc ? F.end : UFLUSH.end)) { w.t = -1; for (const q of w.ms) q.visible = false; return; }
  const sk = wc ? cl((t - F.valve) / (F.gone - F.valve)) : 0; w.ph = (w.ph || 0) + dt * (wc ? 4.2 + 6 * sk * (1 - cl((t - F.gone) / .5)) : 3.4); // the pull speeds the streaks up for a moment
  for (const q of w.ms) { const u = q.material.uniforms; q.visible = true; u.t.value = t; u.ph.value = w.ph; u.suck.value = sk; u.lit.value = lit; }
  if (w.pool) { const fill = cl((t - .3) / 1.1), d = .042 * fill * (2 - fill) * (1 - sk * sk), y = DRAIN + .002 + d, r = bowlR(y) * .99; w.pool.visible = d > .003; w.pool.matrix.copy(w.m).multiply(M4(0, y, 0, 0, 0, 0, r * LONG, 1, r)); w.pool.matrixWorldNeedsUpdate = true; } }

// ---------- door buttons ----------
// one picture sheet for every label, ring, button and lamp; cells: [x, y, w, h]
const CELL = { head: [0, 0, 512, 208], gring: [0, 216, 256, 256], rring: [256, 216, 256, 256], aring: [0, 480, 256, 256], sign: [512, 0, 512, 176], ko: [512, 184, 128, 128], kc: [640, 184, 128, 128], kl: [768, 184, 128, 128],
  open1: [512, 320, 160, 160], open0: [672, 320, 160, 160], close1: [832, 320, 160, 160], close0: [512, 488, 160, 160], lock1: [672, 488, 160, 160], lock0: [832, 488, 160, 160], hit: [512, 656, 160, 160], free: [0, 744, 400, 128], busy: [0, 880, 400, 128], call: [512, 880, 400, 128],
  nodrink: [672, 656, 220, 110], ac100: [896, 656, 128, 48], drain: [900, 708, 100, 100], pSoap: [672, 770, 72, 72], pWater: [748, 770, 72, 72], pAir: [824, 770, 72, 72], bin: [900, 812, 64, 64], soapL: [672, 844, 200, 34],
  bMan: [260, 484, 88, 88], bCan: [352, 484, 88, 88], bPush: [440, 484, 70, 50], tTrash: [258, 576, 124, 76], tTrashW: [386, 576, 124, 76], tCans: [258, 656, 124, 76], tCansW: [386, 656, 124, 76], bManB: [406, 748, 88, 88], bCanB: [406, 840, 88, 88], tBin: [404, 932, 104, 62] }; // then the labels of the washrooms, and of the waste bins
let TX = null, TXG = null;
const sheet = () => { if (!TX) { TXG = TXG || sheetG(); while (!TXG.next().done); } return TX; };
export function* sheetSteps(up) { while (!TX) { TXG = TXG || sheetG(); TXG.next(); yield; } if (up && !TX.__up) { const q = TX.__ug = TX.__ug || up(TX); /* whoever comes next goes on where the last one stopped */ while (q && q.next && !q.next().done) yield; TX.__up = 1; yield; } } // a few labels at a time
function* sheetG() { const c = document.createElement('canvas'); c.width = c.height = 1024; const g = c.getContext('2d', { willReadFrequently: true }), at = (n, f) => { const [x, y, w, h] = CELL[n]; g.save(); g.translate(x, y); f(w, h); g.restore(); };
  const txt = (s, x, y, px, col, w, b = 'bold') => { g.font = `${b} ${px}px "Hiragino Sans","Noto Sans JP","Noto Sans CJK JP",sans-serif`; g.fillStyle = col; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, x, y, w); }, rr = (x, y, w, h, r) => { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); };
  at('head', (w, h) => { g.fillStyle = '#f4f4f1'; g.fillRect(0, 0, w, h); txt('自動ドア', w / 2, 50, 74, '#16181b', w - 30); txt('開閉ボタン', w / 2, 122, 74, '#16181b', w - 30); txt('Door operation buttons', w / 2, 180, 36, '#33373c', w - 30, ''); });
  yield; at('sign', (w, h) => { g.fillStyle = '#22314f'; g.fillRect(0, 0, w, h); txt('ドア開閉ボタン', w / 2, 44, 60, '#fff', w - 30); txt('Door open / close', w / 2, 94, 34, '#dfe6f2', w - 30, ''); g.fillStyle = '#fff'; g.beginPath(); g.moveTo(w / 2, 166); g.lineTo(w / 2 - 30, 136); g.lineTo(w / 2 - 11, 136); g.lineTo(w / 2 - 11, 116); g.lineTo(w / 2 + 11, 116); g.lineTo(w / 2 + 11, 136); g.lineTo(w / 2 + 30, 136); g.fill(); });
  const ring = (n, col, dk, s, s2, tc) => at(n, (w, h) => { const m = w / 2, gr = g.createRadialGradient(m, m * .7, 10, m, m, m); gr.addColorStop(0, col); gr.addColorStop(1, dk); g.fillStyle = gr; g.beginPath(); g.arc(m, m, m - 3, 0, 7); g.fill(); g.strokeStyle = 'rgba(255,255,255,.35)'; g.lineWidth = 4; g.beginPath(); g.arc(m, m, m - 6, 0, 7); g.stroke(); txt(s, m, 36, 46, tc, 170); txt(s2, m, h - 32, 34, tc, 130); });
  yield; ring('gring', '#22b366', '#0d7a41', 'あける', 'Open', '#fff'); yield; ring('rring', '#e8483c', '#a81a18', 'しめる', 'Close', '#fff'); yield; ring('aring', '#50565f', '#2b2f36', 'カギ', 'Lock', '#fff');
  const sq = (n, s) => at(n, (w, h) => { g.fillStyle = '#22314f'; rr(2, 2, w - 4, h - 4, 14); g.fill(); txt(s, w / 2, h / 2 + 4, 92, '#fff'); }); sq('ko', '開'); sq('kc', '閉'); sq('kl', '鍵');
  // a silver push button with its light: a glowing collar and symbol when lit
  yield; const btn = (n, kind, lit) => at(n, (w, h) => { const m = w / 2; if (lit) { const gl = g.createRadialGradient(m, m, 40, m, m, m); gl.addColorStop(0, lit); gl.addColorStop(.55, lit + 'cc'); gl.addColorStop(1, lit + '00'); g.fillStyle = gl; g.fillRect(0, 0, w, h); }
    g.fillStyle = lit || '#4c5157'; g.beginPath(); g.arc(m, m, 57, 0, 7); g.fill(); const gr = g.createLinearGradient(0, m - 48, 0, m + 48); gr.addColorStop(0, lit ? '#ffffff' : '#e2e5e8'); gr.addColorStop(.5, lit ? '#f2f6f4' : '#c3c8cd'); gr.addColorStop(1, lit ? '#d9e2df' : '#9da3a9'); g.fillStyle = gr; g.beginPath(); g.arc(m, m, 47, 0, 7); g.fill();
    g.fillStyle = g.strokeStyle = '#17191c'; const tri = (x, d) => { g.beginPath(); g.moveTo(m + x, m - 19); g.lineTo(m + x, m + 19); g.lineTo(m + x + d * 24, m); g.fill(); }, bar = () => g.fillRect(m - 2.5, m - 24, 5, 48);
    if (kind === 'open') { tri(-10, -1); tri(10, 1); bar(); } else if (kind === 'close') { tri(-33, 1); tri(33, -1); bar(); } else if (kind === 'lock') { g.lineWidth = 7; g.beginPath(); g.arc(m, m - 8, 13, PI, 0); g.stroke(); g.fillRect(m - 21, m - 6, 42, 30); } });
  yield; btn('open1', 'open', '#35e07f'); btn('open0', 'open'); yield; btn('close1', 'close', '#ff5a48'); btn('close0', 'close'); yield; btn('lock1', 'lock', '#ffb42e'); btn('lock0', 'lock'); btn('hit', '', '#ffffff');
  const lamp = (n, bg, col, s, s2) => at(n, (w, h) => { g.fillStyle = '#101214'; rr(0, 0, w, h, 16); g.fill(); g.fillStyle = bg; rr(8, 8, w - 16, h - 16, 10); g.fill(); txt(s, w / 2, 50, 62, col, w - 40); txt(s2, w / 2, 100, 28, col, w - 40, ''); });
  yield; lamp('free', '#1a2a21', '#63e79a', '空　き', 'Vacant'); yield; lamp('busy', '#e23a2c', '#ffffff', '使用中', 'Occupied'); lamp('call', '#ffb42e', '#201400', '呼出中', 'Calling crew');
  // washroom labels: "not for drinking", the three pictures over the nozzles (soap, water, warm air), 100 V socket, strainer, waste bin
  yield; at('nodrink', (w, h) => { g.fillStyle = '#23262b'; rr(0, 0, w, h, 10); g.fill(); g.strokeStyle = '#e8392e'; g.lineWidth = 8; g.beginPath(); g.arc(50, h / 2, 34, 0, 7); g.stroke(); g.fillStyle = '#fff'; g.fillRect(36, 44, 22, 28); g.fillRect(44, 30, 18, 6); g.fillRect(56, 34, 6, 8); g.beginPath(); g.moveTo(26, 31); g.lineTo(74, 79); g.stroke(); txt('飲めません', 154, 42, 25, '#fff', 120); txt('Not for drinking', 154, 74, 15, '#dfe3e8', 120, ''); });
  at('ac100', (w, h) => { g.fillStyle = '#23262b'; g.fillRect(0, 0, w, h); txt('AC100V', w / 2, h / 2 + 1, 27, '#fff', w - 12); });
  at('soapL', (w, h) => { g.fillStyle = '#23262b'; g.fillRect(0, 0, w, h); txt('水石けん Soap', w / 2, h / 2 + 1, 21, '#fff', w - 12); });
  yield; at('drain', (w, h) => { const m = w / 2; g.fillStyle = '#aab0b5'; g.beginPath(); g.arc(m, m, m - 2, 0, 7); g.fill(); g.strokeStyle = '#6e757b'; g.lineWidth = 3; g.beginPath(); g.arc(m, m, m - 8, 0, 7); g.stroke(); g.fillStyle = '#1c1f22'; for (const [n, r] of [[1, 0], [6, 15], [12, 30]]) for (let i = 0; i < n; i++) { g.beginPath(); g.arc(m + Math.cos(i / n * PI * 2) * r, m + Math.sin(i / n * PI * 2) * r, 4.6, 0, 7); g.fill(); } });
  yield; const pic = (n, f) => at(n, w => { g.strokeStyle = g.fillStyle = '#4a4f55'; g.lineWidth = 3.4; g.lineCap = g.lineJoin = 'round'; g.beginPath(); g.moveTo(12, 56); g.quadraticCurveTo(24, 44, 38, 50); g.lineTo(60, 50); g.moveTo(38, 50); g.quadraticCurveTo(48, 58, 60, 56); g.moveTo(12, 64); g.lineTo(52, 64); g.stroke(); f(w / 2); }); // an open hand with something above it
  yield; pic('pSoap', m => { for (const [x, y, r] of [[28, 26, 7], [42, 18, 5], [44, 33, 6]]) { g.beginPath(); g.arc(x, y, r, 0, 7); g.stroke(); } void m; }); pic('pWater', m => { for (const x of [24, 36, 48]) { g.beginPath(); g.moveTo(x, 10); g.quadraticCurveTo(x + 8, 24, x, 28); g.quadraticCurveTo(x - 8, 24, x, 10); g.fill(); } void m; }); pic('pAir', m => { for (const x of [22, 36, 50]) { g.beginPath(); g.moveTo(x, 8); g.bezierCurveTo(x + 9, 16, x - 9, 24, x, 34); g.stroke(); } void m; });
  at('bin', (w, h) => { g.fillStyle = '#23262b'; g.fillRect(0, 0, w, h); g.strokeStyle = g.fillStyle = '#fff'; g.lineWidth = 4; g.beginPath(); g.moveTo(16, 30); g.lineTo(21, 56); g.lineTo(43, 56); g.lineTo(48, 30); g.stroke(); g.fillRect(27, 8, 10, 14); });
  yield; // waste bins: a person throwing something away, a bottle and a can, "push", and the words beside them (all rubbish but cans and bottles / cans and bottles)
  const man = () => { g.fillStyle = '#fff'; g.strokeStyle = '#fff'; g.lineCap = g.lineJoin = 'round'; g.beginPath(); g.arc(50, 17, 7.5, 0, 7); g.fill(); g.lineWidth = 11; g.beginPath(); g.moveTo(54, 33); g.lineTo(57, 50); g.stroke(); g.lineWidth = 7; g.beginPath(); g.moveTo(55, 52); g.lineTo(51, 76); g.moveTo(59, 52); g.lineTo(65, 76); g.stroke(); g.lineWidth = 5; g.beginPath(); g.moveTo(51, 32); g.lineTo(38, 40); g.lineTo(28, 37); g.stroke(); g.fillRect(22, 43, 5, 5); g.fillRect(29, 46, 4, 4);
    g.beginPath(); g.moveTo(15, 54); g.lineTo(37, 54); g.lineTo(34, 77); g.lineTo(18, 77); g.closePath(); g.fill(); }, can = () => { g.fillStyle = '#fff'; g.save(); g.translate(30, 44); g.rotate(.5); g.beginPath(); g.moveTo(-4, -30); g.lineTo(4, -30); g.lineTo(4, -20); g.quadraticCurveTo(10, -14, 10, -7); g.lineTo(10, 25); g.lineTo(-10, 25); g.lineTo(-10, -7); g.quadraticCurveTo(-10, -14, -4, -20); g.fill(); g.restore(); g.save(); g.translate(60, 46); g.rotate(.5); rr(-10, -20, 20, 40, 4); g.fill(); g.strokeStyle = '#23262b'; g.lineWidth = 2.5; g.beginPath(); g.ellipse(0, -14, 7, 2.6, 0, 0, 7); g.stroke(); g.restore(); };
  yield; for (const [n, f] of [['bMan', man], ['bCan', can]]) { at(n, (w, h) => { g.fillStyle = '#f3f3f0'; rr(0, 0, w, h, 9); g.fill(); g.fillStyle = '#23262b'; rr(5, 5, w - 10, h - 10, 5); g.fill(); f(); }); at(n + 'B', (w, h) => { g.fillStyle = '#23262b'; g.fillRect(0, 0, w, h); f(); }); }
  yield; at('bPush', (w, h) => { g.fillStyle = '#5a636c'; g.fillRect(0, 0, w, h); txt('押す', w / 2, 18, 25, '#fff', w - 8); txt('PUSH', w / 2, 39, 14, '#fff', w - 8); }); at('tBin', (w, h) => { g.fillStyle = '#23262b'; g.fillRect(0, 0, w, h); txt('くずもの入れ', w / 2, 23, 16, '#fff', w - 8); txt('Trash', w / 2, 46, 15, '#e3e6ea', w - 8, ''); });
  yield; const words = (n, a) => { for (const [s, bg, col] of [['', '#17181b', '#fff'], ['W', '#f6f6f3', '#1b1d20']]) at(n + s, (w, h) => { g.fillStyle = bg; g.fillRect(0, 0, w, h); a.forEach(([t, y, px, b]) => txt(t, w / 2, y, px, col, w - 8, b ?? 'bold')); }); }; words('tTrash', [['ゴミ', 18, 25], ['カン・ビン以外', 41, 15], ['Except cans and bottles', 61, 12, '']]); yield; words('tCans', [['カン・ビン', 17, 21], ['ペットボトル', 40, 18], ['Cans and bottles', 61, 13, '']]);
  TX = new T.CanvasTexture(c); TX.colorSpace = T.SRGBColorSpace; TX.anisotropy = 4; }
const uvOf = n => { const [x, y, w, h] = CELL[n], e = 1; return [(x + e) / 1024, 1 - (y + h - e) / 1024, (x + w - e) / 1024, 1 - (y + e) / 1024]; };
let MT = null; export function panelMats() { return MT || (MT = { fix: new T.MeshStandardMaterial({ map: sheet(), roughness: .55, transparent: true, depthWrite: false, emissive: 0xffffff, emissiveMap: sheet(), emissiveIntensity: .22 }), glow: new T.MeshBasicMaterial({ map: sheet(), transparent: true, depthWrite: false, toneMapped: false }) }); }
const RIM = new T.CylinderGeometry(1, 1.06, 1, 28), BX = new T.BoxGeometry(1, 1, 1); RIM.rotateX(PI / 2);
// a panel on a wall: parts for the car's merged model, printed quads, lit quads and what can be pressed. Local frame: x right, y up, z out of the wall.
// jr 'c' = label plate and coloured rings (Tokaido / Sanyo / Kyushu), 'e' = white box with small squares (JR East); inside adds the lock button and leaves out the lamp
export function panel(style, inside) { const parts = [], fix = [], lit = [], hit = [], box = (w, h, d, col, x, y, z) => parts.push([BX, col, M4(x, y, z, 0, 0, 0, w, h, d)]), disc = (r, d, col, x, y, z) => parts.push([RIM, col, M4(x, y, z, 0, 0, 0, r, r, d)]), kinds = inside ? ['open', 'close', 'lock'] : ['open', 'close'], n = kinds.length;
  const quad = (a, c, x, y, z, w, h, k) => a.push({ c, x, y, z, w, h, k });
  if (style === 'c') { const st = .118, H = .066 + n * st + .012, y0 = H / 2; box(.142, H, .014, 0xf1f1ee, 0, 0, .007); box(.126, n * st + .002, .006, 0x23262b, 0, -y0 + .008 + n * st / 2, .015); quad(fix, 'head', 0, y0 - .037, .0152, .132, .0536);
    kinds.forEach((k, i) => { const y = y0 - .072 - st * (i + .5), c = { open: 0x178a4c, close: 0xc22a24, lock: 0x3a3f47 }[k]; disc(.054, .008, c, 0, y, .021); quad(fix, { open: 'gring', close: 'rring', lock: 'aring' }[k], 0, y, .0256, .107, .107); disc(.0265, .01, 0xc9cdd2, 0, y, .029); quad(lit, k + '0', 0, y, .0346, .076, .076, k); hit.push({ k, x: 0, y, z: .035, r: .058 }); });
    if (!inside) { box(.142, .05, .02, 0x15171a, 0, y0 + .037, .01); quad(lit, 'free', 0, y0 + .037, .0206, .134, .0429, 'lamp'); } }
  else { const st = .124, H = n * st + .02 + (inside ? .02 : 0), y0 = H / 2; box(.108, H, .042, 0xf3f2ee, 0, 0, .021); box(.142, .05, .006, 0x22314f, 0, y0 + .034, .003); quad(fix, 'sign', 0, y0 + .034, .0065, .14, .0481);
    kinds.forEach((k, i) => { const y = y0 - .01 - st * i - (k === 'lock' ? .02 : 0), up = k !== 'close', yb = up ? y - .083 : y - .041, ys = up ? y - .021 : y - .103; disc(.036, .008, 0x8f959c, 0, yb, .046); disc(.027, .01, 0xc9cdd2, 0, yb, .05); quad(lit, k + '0', 0, yb, .0556, .083, .083, k); quad(fix, { open: 'ko', close: 'kc', lock: 'kl' }[k], 0, ys, .0426, .036, .036); hit.push({ k, x: 0, y: yb, z: .055, r: .058 }); });
    if (!inside) { box(.142, .05, .02, 0x15171a, 0, y0 + .092, .01); quad(lit, 'free', 0, y0 + .092, .0206, .134, .0429, 'lamp'); } }
  return { parts, fix, lit, hit }; }
export function quads(list) { const P = [], N = [], U = [], I = [], v = new T.Vector3(); for (const q of list) { const o = P.length / 3, [u0, v0, u1, v1] = uvOf(q.c); for (const [sx, sy] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { v.set(q.x + sx * q.w / 2, q.y + sy * q.h / 2, q.z).applyMatrix4(q.m); P.push(v.x, v.y, v.z); U.push(sx < 0 ? u0 : u1, sy < 0 ? v0 : v1); const e = q.m.elements; N.push(e[8], e[9], e[10]); } I.push(o, o + 1, o + 2, o, o + 2, o + 3); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(U, 2)); g.setIndex(I); return g; }
export function setCell(geo, i, c) { const a = geo.attributes.uv, [u0, v0, u1, v1] = uvOf(c); a.setXY(i * 4, u0, v0); a.setXY(i * 4 + 1, u1, v0); a.setXY(i * 4 + 2, u1, v1); a.setXY(i * 4 + 3, u0, v1); a.needsUpdate = true; }
