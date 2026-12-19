// 3D follow view: real terrain, track structures and procedurally modelled trains.
import * as THREE from 'https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js';
const SK = window.SK;
const R2 = Math.PI / 180;
// ---------- data access ----------
const TRACK = {};
for (const k in SK.TRACKRAW) {
  const t = SK.TRACKRAW[k], zb = Uint8Array.from(atob(t.z), c => c.charCodeAt(0)), tb = Uint8Array.from(atob(t.t), c => c.charCodeAt(0));
  TRACK[k] = { n: t.n, step: t.step, z: new Int16Array(zb.buffer), t: tb };
}
let OVR = {};
const trackZ = (k, lkm) => { const T = TRACK[k]; if (!T) return { z: 10, t: 1 }; const f = Math.max(0, Math.min(T.n - 1, lkm / T.step)), i = Math.round(f), O = OVR[k];
  if (O && i >= O.i0 && i < O.i0 + O.z.length) { const j0 = Math.floor(f) - O.i0, u = f - Math.floor(f), za = O.z[Math.max(0, Math.min(O.z.length - 1, j0))], zb = O.z[Math.max(0, Math.min(O.z.length - 1, j0 + 1))]; return { z: (isNaN(za) ? zb : za) + ((isNaN(zb) ? za : zb) - (isNaN(za) ? zb : za)) * u, t: O.t[i - O.i0] }; }
  return { z: T.z[i], t: T.t[i] }; };
// DEM tiles (z10, own files): v = R*256+G-200 metres
const DEM = {}, Z = 10, NT = 1 << Z;
function demTile(x, y) {
  const k = x + '_' + y; let d = DEM[k];
  if (!d) { d = DEM[k] = { ok: false, miss: false }; fetch('dem/' + k + '.png').then(r => r.ok ? r.blob() : Promise.reject()).then(b => createImageBitmap(b, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' })).then(bm => { const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'); g.drawImage(bm, 0, 0); const px = g.getImageData(0, 0, 256, 256).data; const a = new Float32Array(65536); for (let i = 0; i < 65536; i++) a[i] = px[i * 4] * 256 + px[i * 4 + 1] - 200; d.h = a; d.ok = true; }).catch(() => { d.miss = true; }); }
  return d;
}
function merc(lat, lon) { const r = lat * R2; return [(lon + 180) / 360 * NT * 256, (1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2 * NT * 256]; }
const D12 = {};
const decode = (bm, f) => { const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'); g.drawImage(bm, 0, 0); const px = g.getImageData(0, 0, 256, 256).data, a = new Float32Array(65536); for (let i = 0; i < 65536; i++) a[i] = f(px[i * 4], px[i * 4 + 1], px[i * 4 + 2]); return a; };
const bmOf = u => fetch(u).then(r => r.ok ? r.blob() : Promise.reject()).then(b => createImageBitmap(b, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }));
function d12(x, y) { const k = x + '_' + y; let d = D12[k]; if (!d) { d = D12[k] = { ok: false, miss: false };
  bmOf(`dem12/${k}.png`).then(bm => { d.h = decode(bm, (r, g) => r * 256 + g - 200); d.ok = true; })
    .catch(() => bmOf(`https://s3.amazonaws.com/elevation-tiles-prod/terrarium/12/${x}/${y}.png`).then(bm => { d.h = decode(bm, (r, g, b) => r * 256 + g + b / 256 - 32768); d.ok = true; }))
    .catch(() => { d.miss = true; }); } return d; }
function h12(lat, lon) { const r = lat * R2, n = 4096 * 256, px = (lon + 180) / 360 * n, py = (1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2 * n, x0 = Math.floor(px), y0 = Math.floor(py), fx = px - x0, fy = py - y0; let v = 0;
  for (const [dx, dy, w] of [[0, 0, (1 - fx) * (1 - fy)], [1, 0, fx * (1 - fy)], [0, 1, (1 - fx) * fy], [1, 1, fx * fy]]) { const X = x0 + dx, Y = y0 + dy, t = d12(X >> 8, Y >> 8); if (!t.ok) return null; v += w * t.h[(Y & 255) * 256 + (X & 255)]; } return v; }
async function demLoad(o) { const KX = 111320 * Math.cos(o.lat * R2), r = 7500, z = 12, n = 4096; const t0 = performance.now();
  const ax = Math.floor((o.lon - r / KX + 180) / 360 * n), bx = Math.floor((o.lon + r / KX + 180) / 360 * n), yy = l => { const q = l * R2; return Math.floor((1 - Math.log(Math.tan(q) + 1 / Math.cos(q)) / Math.PI) / 2 * n); }, ay = yy(o.lat + r / 110574), by = yy(o.lat - r / 110574);
  for (;;) { let pend = false; for (let x = ax; x <= bx; x++) for (let y = ay; y <= by; y++) { const t = d12(x, y); if (!t.ok && !t.miss) pend = true; }
    const okz10 = demReady(o.lat, o.lon, .075); if ((!pend && okz10) || performance.now() - t0 > 7000) return; await new Promise(r => setTimeout(r, 150)); } }
function hAt(lat, lon) { const v = h12(lat, lon); if (v != null) return v; return h10(lat, lon); }
function h10(lat, lon) {
  const [px, py] = merc(lat, lon), x0 = Math.floor(px), y0 = Math.floor(py), fx = px - x0, fy = py - y0; let v = 0;
  for (const [dx, dy, w] of [[0, 0, (1 - fx) * (1 - fy)], [1, 0, fx * (1 - fy)], [0, 1, (1 - fx) * fy], [1, 1, fx * fy]]) {
    const X = x0 + dx, Y = y0 + dy, t = demTile(X >> 8, Y >> 8); v += w * (t.ok ? t.h[(Y & 255) * 256 + (X & 255)] : 0);
  }
  return v;
}
function demReady(lat, lon, rad) { // ensure tiles around are loaded
  const a = merc(lat + rad, lon - rad * 1.3), b = merc(lat - rad, lon + rad * 1.3); let ok = true;
  for (let x = a[0] >> 8; x <= b[0] >> 8; x++) for (let y = a[1] >> 8; y <= b[1] >> 8; y++) { const t = demTile(x, y); if (!t.ok && !t.miss) ok = false; }
  return ok;
}
// urban density from night-light tiles (level 2)
const NL = {}; const TER = SK.TER, L2 = TER.levels[2], RES2 = (TER.lon1 - TER.lon0) / L2.w;
function nlTile(i, j) { const k = i + '_' + j; let d = NL[k]; if (!d) { d = NL[k] = { ok: false }; const im = new Image(); im.onload = () => { const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const g = c.getContext('2d'); g.drawImage(im, 0, 0); d.px = g.getImageData(0, 0, im.width, im.height).data; d.w = im.width; d.ok = true; }; im.onerror = () => { d.ok = true; d.px = null; }; im.src = 'tiles/n2_' + k + '.webp'; } return d; }
function urban(lat, lon) {
  const u = (lon - TER.lon0) / RES2, v = (TER.lat1 - lat) / RES2; if (u < 0 || v < 0 || u >= L2.w || v >= L2.h) return 0;
  const i = Math.floor(u / 512), j = Math.floor(v / 512), t = nlTile(i, j); if (!t.ok || !t.px) return 0;
  const p = ((Math.floor(v) - j * 512) * t.w + (Math.floor(u) - i * 512)) * 4, b = (t.px[p] + t.px[p + 1] + t.px[p + 2]) / 765;
  return Math.max(0, Math.min(1, (b - 0.1) / 0.45));
}
// ---------- train models ----------
const DIM = { // body width, height, nose length (m), nose kind, cars per default
  N700S: [3.38, 3.6, 10.7, 'duck'], N700A: [3.38, 3.6, 10.7, 'duck'], N700K: [3.38, 3.6, 10.7, 'duck'], N700KM: [3.38, 3.6, 10.7, 'duck'],
  '500': [3.38, 3.4, 15, 'cone'], '800': [3.38, 3.65, 9, 'round'], E5: [3.35, 3.65, 15, 'long'], H5: [3.35, 3.65, 15, 'long'],
  E6: [2.95, 3.6, 13, 'long'], E7: [3.38, 3.65, 9.1, 'wedge'], E8: [2.95, 3.6, 9, 'wedge'], E2: [3.38, 3.7, 9.1, 'round'], E3: [2.95, 3.6, 6, 'round']
};
function cars(tr) {
  const s = tr.ser, names = tr.st.map(x => x[0]);
  if (s === 'N700S' || s === 'N700A') return names.includes('東京') || names.includes('名古屋') || names.includes('品川') ? 16 : 8;
  if (s === 'N700K' || s === '500') return 8; if (s === 'N700KM' || s === '800') return 6; if (s === 'E5' || s === 'H5' || s === 'E2') return 10;
  if (s === 'E6' || s === 'E8' || s === 'E3') return 7; return 12;
}
const CL = 25; // car length m
function sectionShape(kind, t) { // t 0 = nose base, 1 = tip -> [widthScale, top(0..1 of H), bottom(0..1), exponent]
  const s = x => x * x * (3 - 2 * x);
  if (kind === 'cone') return [1 - 0.88 * Math.pow(t, 1.3), 1 - 0.62 * s(Math.min(1, t * 1.05)), 0.02 + 0.3 * Math.pow(t, 2), 5 - 2.8 * t];
  if (kind === 'long') { const top = t < .28 ? 1 - .2 * s(t / .28) : t < .62 ? .8 - .34 * s((t - .28) / .34) : .46 - .2 * s((t - .62) / .38); return [1 - .82 * Math.pow(t, 2.1), top, .02 + .2 * Math.pow(t, 3), 5 - 2.2 * t]; }
  if (kind === 'duck') { const top = t < .4 ? 1 - .3 * s(t / .4) : .7 - .42 * s((t - .4) / .6); return [1 - .8 * Math.pow(t, 2.4), top, .02 + .22 * Math.pow(t, 3), 5 - 2.3 * t]; }
  if (kind === 'round') return [1 - .75 * Math.pow(t, 2.8), 1 - .62 * Math.pow(t, 1.5), .02 + .25 * Math.pow(t, 3), 5 - 2 * t];
  return [1 - .7 * Math.pow(t, 2.6), 1 - .6 * Math.pow(t, 1.2), .02 + .25 * Math.pow(t, 3), 5 - 1.8 * t]; // wedge
}
const GEO = {}, MAT = {}, MATX = {};
function texFor(key, lead) {
  const sp = SK.SERIES[key] || SK.SERIES.N700S, dim = DIM[key] || DIM.N700S, W = 1024, H = 128, c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d');
  const e = document.createElement('canvas'); e.width = W; e.height = H; const ge = e.getContext('2d'); ge.fillStyle = '#000'; ge.fillRect(0, 0, W, H);
  g.fillStyle = sp.body; g.fillRect(0, 0, W, H);
  if (sp.roof !== sp.body) { g.fillStyle = sp.roof; g.fillRect(0, 0, W, H * (sp.roofTo || .2)); }
  for (const [a, b, col] of sp.stripes) { g.fillStyle = col; g.fillRect(0, H * a, W, H * (b - a)); }
  g.fillStyle = sp.skirt; g.fillRect(0, H * .92, W, H * .08);
  const noseU = lead ? dim[2] / CL : 0, wy = H * (sp.roofTo && sp.roofTo > .35 ? sp.roofTo - .2 : .30), wh = H * .16;
  for (let x = W * .06; x < W * (1 - noseU) - W * .05; x += W * .034) { g.fillStyle = sp.win; g.fillRect(x, wy, W * .02, wh); ge.fillStyle = '#ffd98a'; ge.fillRect(x, wy, W * .02, wh); }
  g.strokeStyle = '#00000030'; g.lineWidth = 2; for (const dx of lead ? [.04] : [.04, .93]) g.strokeRect(W * dx, H * .18, W * .03, H * .66);
  if (lead) { g.fillStyle = sp.win; const u0 = W * (1 - noseU); g.beginPath(); g.moveTo(u0 - W * .01, H * .08); g.lineTo(u0 + W * noseU * .42, H * .30); g.lineTo(u0 + W * noseU * .38, H * .52); g.lineTo(u0 - W * .01, H * .48); g.fill(); g.fillStyle = '#fff6c8'; g.fillRect(W - W * noseU * .25, H * .62, W * noseU * .1, H * .06); }
  const tx = new THREE.CanvasTexture(c), te = new THREE.CanvasTexture(e); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 4; return [tx, te];
}
function carGeo(key, lead) {
  const dim = DIM[key] || DIM.N700S, [Wd, Hb, Ln, kind] = dim, M = 28, xs = [];
  const len = CL - 0.4; // gap
  if (lead) { for (let i = 0; i <= 6; i++) xs.push([i / 6 * (len - Ln), 0]); for (let i = 1; i <= 22; i++) { const t = i / 22; xs.push([len - Ln + Ln * t, Math.min(t, .995)]); } }
  else for (let i = 0; i <= 6; i++) xs.push([i / 6 * len, 0]);
  const pos = [], uv = [], idx = [];
  for (const [x, t] of xs) {
    const [ws, top, bot, ex] = t > 0 ? sectionShape(kind, t) : [1, 1, 0, 5]; const a = Wd / 2 * ws, zc = (top + bot) / 2 * Hb, b = (top - bot) / 2 * Hb, n = 2 / ex;
    for (let j = 0; j <= M; j++) { const th = j / M * Math.PI * 2, c = Math.cos(th), s = Math.sin(th); const y = a * Math.sign(c) * Math.pow(Math.abs(c), n), z = zc + b * Math.sign(s) * Math.pow(Math.abs(s), n);
      pos.push(x - len / 2, z + 0.9, y); uv.push(x / len, z / Hb); }
  }
  const R = M + 1; for (let i = 0; i < xs.length - 1; i++) for (let j = 0; j < M; j++) { const a = i * R + j, b = a + R; idx.push(a, b, a + 1, b, b + 1, a + 1); }
  // caps
  const capS = pos.length / 3; pos.push(-len / 2, 0.9 + Hb / 2, 0); uv.push(0, .5); for (let j = 0; j < M; j++) idx.push(capS, j + 1, j);
  if (!lead) { const last = (xs.length - 1) * R, ce = pos.length / 3; pos.push(len / 2, 0.9 + Hb / 2, 0); uv.push(1, .5); for (let j = 0; j < M; j++) idx.push(ce, last + j, last + j + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals();
  return g;
}
const BOGIE = new THREE.BoxGeometry(3.2, 0.9, 2.4), BOGM = new THREE.MeshLambertMaterial({ color: 0x24272c });
function partsFor(key) {
  if (!GEO[key]) { GEO[key] = { lead: carGeo(key, true), mid: carGeo(key, false) };
    const [tl, el] = texFor(key, true), [tm, em] = texFor(key, false);
    MAT[key] = { lead: new THREE.MeshStandardMaterial({ map: tl, emissiveMap: el, emissive: 0xffffff, emissiveIntensity: 0, roughness: .35, metalness: .15 }), mid: new THREE.MeshStandardMaterial({ map: tm, emissiveMap: em, emissive: 0xffffff, emissiveIntensity: 0, roughness: .35, metalness: .15 }) };
    MATX[key] = { lead: MAT[key].lead.clone(), mid: MAT[key].mid.clone() }; for (const m of Object.values(MATX[key])) { m.depthTest = false; m.transparent = true; m.opacity = .55; }
  }
  return GEO[key];
}
function makeConsist(tr) {
  const key = SK.SERIES[tr.ser] ? tr.ser : 'N700S', n = cars(tr), geo = partsFor(key), grp = new THREE.Group(), list = [];
  for (let i = 0; i < n; i++) { const isLead = i === 0, isTail = i === n - 1; const m = new THREE.Mesh(isLead || isTail ? geo.lead : geo.mid, isLead || isTail ? MAT[key].lead : MAT[key].mid); m.castShadow = true; m.receiveShadow = true;
    const holder = new THREE.Group(); if (isTail && !isLead) m.rotation.y = Math.PI; holder.add(m);
    for (const bx of [-8.5, 8.5]) { const b = new THREE.Mesh(BOGIE, BOGM); b.position.set(bx, 0.5, 0); holder.add(b); }
    if (i % 4 === 2) { const p = new THREE.Mesh(new THREE.BoxGeometry(2.4, .12, .12), BOGM); p.position.set(0, 4.75, 0); p.rotation.z = .3; holder.add(p); }
    grp.add(holder); list.push({ holder, mesh: m, lead: isLead || isTail }); }
  return { grp, list, key, n, len: n * CL };
}
// ---------- world (terrain, structures, scenery) ----------
let renderer, scene, camera, sun, hemi, root, worldGrp, waterMesh, snowPts, rainSeg, el, hud, cv3;
let origin = null, building = false, followTr = null, consists = new Map(), camState = { yaw: 2.6, pitch: .42, dist: 260, mode: 0 }, tgt = new THREE.Vector3(), tgtInit = false, heading = 0;
const ky = 110574; const kx = () => 111320 * Math.cos(origin.lat * R2);
const toW = (lat, lon) => [(lon - origin.lon) * kx(), -(lat - origin.lat) * ky];
const fromW = (x, z) => [origin.lat - z / ky, origin.lon + x / kx()];
const AREA = 6500, GRID = 130, INNER = 2600, IGRID = 110, VEC = 2100;
// live sources (work on GitHub Pages; inside the Claude artifact they are blocked and we fall back)
function loadImg(src) { return new Promise(res => { const im = new Image(); im.crossOrigin = 'anonymous'; let done = false; const fin = v => { if (!done) { done = true; res(v); } }; im.onload = () => fin(im); im.onerror = () => fin(null); setTimeout(() => fin(null), 9000); im.src = src; }); }
const tileF = (lat, lon, z) => { const n = 2 ** z, r = lat * R2; return [(lon + 180) / 360 * n, (1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2 * n]; };
const tileLL = (x, y, z) => { const n = 2 ** z; return [Math.atan(Math.sinh(Math.PI * (1 - 2 * y / n))) / R2, x / n * 360 - 180]; };
async function photoCanvas(o, half, z, size) {
  const KX = 111320 * Math.cos(o.lat * R2), c = document.createElement('canvas'); c.width = c.height = size; const g = c.getContext('2d'); g.fillStyle = '#7d936a'; g.fillRect(0, 0, size, size);
  const la0 = o.lat + half / ky, la1 = o.lat - half / ky, lo0 = o.lon - half / KX, lo1 = o.lon + half / KX;
  const [ax, ay] = tileF(la0, lo0, z), [bx, by] = tileF(la1, lo1, z), jobs = [];
  for (let x = Math.floor(ax); x <= Math.floor(bx); x++) for (let y = Math.floor(ay); y <= Math.floor(by); y++) jobs.push((async () => {
    const im = await loadImg(`https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/${z}/${x}/${y}.jpg`); if (!im) return 0;
    const [n1, w1] = tileLL(x, y, z), [n2, w2] = tileLL(x + 1, y + 1, z), px = l => ((l - o.lon) * KX + half) / (2 * half) * size, py = l => (-(l - o.lat) * ky + half) / (2 * half) * size;
    g.drawImage(im, px(w1), py(n1), px(w2) - px(w1) + .6, py(n2) - py(n1) + .6); return 1; })());
  const got = (await Promise.all(jobs)).reduce((a, b) => a + b, 0); let px = null; try { px = g.getImageData(0, 0, size, size).data; } catch (e) { }
  return { c, ok: got > 0, px, size, half };
}
let WX = null, wxAt = 0, wxKey = '';
async function weather(lat, lon) {
  const key = lat.toFixed(1) + ',' + lon.toFixed(1); if (key === wxKey && Date.now() - wxAt < 6e5) return; wxKey = key; wxAt = Date.now();
  try { const d = await (await fetch(`https://api.open-meteo.com/v1/forecast?latitude=${lat.toFixed(3)}&longitude=${lon.toFixed(3)}&current=temperature_2m,precipitation,rain,snowfall,weather_code,cloud_cover`)).json(); WX = d.current; SK.setWX && SK.setWX(WX, lat, lon); } catch (e) { }
}
const yieldF = () => new Promise(r => setTimeout(r, 0));
let worker = null, wid = 0; const wcb = new Map();
function vworker() { if (!worker) { try { worker = new Worker(new URL('./vtworker.js', import.meta.url), { type: 'module' }); worker.onmessage = e => { const cb = wcb.get(e.data.id); if (cb) { wcb.delete(e.data.id); cb(e.data); } }; worker.onerror = () => { for (const [, cb] of wcb) cb(null); wcb.clear(); worker = null; }; } catch (e) { worker = null; } } return worker; }
function vectorBuild(o, half, grid, occ) { const w = vworker(); if (!w) return Promise.resolve(null); const id = ++wid; return new Promise(res => { wcb.set(id, res); w.postMessage({ type: 'build', id, o, half, grid, occ }); setTimeout(() => { if (wcb.has(id)) { wcb.delete(id); res(null); } }, 30000); }); }
function prefetch(o) { // warm the caches for the next area so the switch is quick
  const KX = 111320 * Math.cos(o.lat * R2);
  for (const [z, half] of [[13, AREA], [15, INNER]]) { const [ax, ay] = tileF(o.lat + half / ky, o.lon - half / KX, z), [bx, by] = tileF(o.lat - half / ky, o.lon + half / KX, z);
    for (let x = Math.floor(ax); x <= Math.floor(bx); x++) for (let y = Math.floor(ay); y <= Math.floor(by); y++) loadImg(`https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/${z}/${x}/${y}.jpg`); }
  const w = vworker(); if (w) w.postMessage({ type: 'prefetch', o, half: VEC }); demLoad(o);
}
function lineRange(k, TW) { // samples on the profile grid (25 m) inside the area
  const ln = SK.RAIL[k], T = TRACK[k]; if (!T) return null; const out = []; let vi = 0, i0 = -1;
  for (let i = 0; i < T.n; i++) { const s = i * T.step; while (vi < ln.km.length - 2 && ln.km[vi + 1] < s) vi++;
    const a = ln.xy[vi], b = ln.xy[vi + 1], u = (s - ln.km[vi]) / ((ln.km[vi + 1] - ln.km[vi]) || 1), lon = a[0] + (b[0] - a[0]) * u, lat = a[1] + (b[1] - a[1]) * u, [x, z] = TW(lat, lon);
    const inside = Math.abs(x) < AREA + 300 && Math.abs(z) < AREA + 300; if (inside) { if (i0 < 0) i0 = i; out[i - i0] = [x, z, T.z[i], T.t[i]]; } else if (i0 >= 0) out[i - i0] = null; }
  if (i0 < 0) return null; while (out.length && !out[out.length - 1]) out.pop(); return { i0, s: out };
}
async function buildWorld(o, progress) {
  const KX = 111320 * Math.cos(o.lat * R2), TW = (lat, lon) => [(lon - o.lon) * KX, -(lat - o.lat) * ky], FW = (x, z) => [o.lat - z / ky, o.lon + x / KX];
  const H = (x, z) => hAt(...FW(x, z)); weather(o.lat, o.lon); const winter = SK.winter(), north = o.lat;
  progress && progress('地形');
  // height grids = exactly the terrain mesh vertices
  const mkGrid = (half, n) => { const N = n + 1, h = new Float32Array(N * N), st = 2 * half / n; for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const v = H(-half + i * st, -half + j * st); h[j * N + i] = v > -.8 ? Math.max(v, .3) : Math.min(v, -3); } return { half, n, N, st, h }; };
  const GO = mkGrid(AREA, GRID); await yieldF(); const GI = mkGrid(INNER, IGRID); await yieldF();
  const meshH = (x, z) => { const g = Math.abs(x) < INNER - 1 && Math.abs(z) < INNER - 1 ? GI : GO, fx = (x + g.half) / g.st, fz = (z + g.half) / g.st, i = Math.max(0, Math.min(g.n - 1, Math.floor(fx))), j = Math.max(0, Math.min(g.n - 1, Math.floor(fz))), u = fx - i, v = fz - j;
    const a = g.h[j * g.N + i], b = g.h[j * g.N + i + 1], c = g.h[(j + 1) * g.N + i], d = g.h[(j + 1) * g.N + i + 1]; return a * (1 - u) * (1 - v) + b * u * (1 - v) + c * (1 - u) * v + d * u * v + Math.abs(a + d - b - c) * .5; };
  // track profile corrected against the real terrain mesh: continuous deck, tunnels only where the ground is really above
  const ovr = {}, lines = {}, occ = new Set(), cell = 30, mark = (x, z, r) => { for (let a = -r; a <= r; a++) for (let b = -r; b <= r; b++) occ.add((Math.floor(x / cell) + a) + ',' + (Math.floor(z / cell) + b)); };
  const avg = (arr, w, ok) => { const n = arr.length, out = new Float32Array(n), cs = new Float64Array(n + 1), cn = new Float64Array(n + 1);
    for (let i = 0; i < n; i++) { const v = ok[i] ? arr[i] : 0; cs[i + 1] = cs[i] + v; cn[i + 1] = cn[i] + (ok[i] ? 1 : 0); }
    for (let i = 0; i < n; i++) { const lo = Math.max(0, i - w), hi = Math.min(n, i + w + 1), c = cn[hi] - cn[lo]; out[i] = c ? (cs[hi] - cs[lo]) / c : arr[i]; } return out; };
  const envelope = (z, req, sl) => { const n = z.length; for (let i = 0; i < n; i++) z[i] = Math.max(z[i], req[i]); for (let i = 1; i < n; i++) z[i] = Math.max(z[i], z[i - 1] - sl); for (let i = n - 2; i >= 0; i--) z[i] = Math.max(z[i], z[i + 1] - sl); };
  for (const k in SK.RAIL) { const R = lineRange(k, TW); if (!R) continue; const S = R.s, n = S.length, mini = SK.RAIL[k].mini, ok = new Uint8Array(n), gr = new Float32Array(n), t = new Uint8Array(n);
    // ground under the track = the drawn terrain mesh (centre and both sides)
    for (let i = 0; i < n; i++) { const q = S[i]; if (!q) continue; ok[i] = 1; const a = S[i - 1] || q, b = S[i + 1] || q, dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz) || 1, nx = -dz / L * 6, nz = dx / L * 6;
      gr[i] = Math.max(meshH(q[0], q[1]), meshH(q[0] + nx, q[1] + nz), meshH(q[0] - nx, q[1] - nz)); }
    for (let i = 0; i < n; i++) if (!ok[i]) gr[i] = gr[i - 1] ?? 0;
    const G0 = Float32Array.from(gr, v => Math.max(v, 0)), SL = (mini ? .035 : .016) * 25; // max grade per 25 m sample
    // 1. smooth design line through the landscape
    const movmin = (a, w) => { const o = new Float32Array(a.length); for (let i = 0; i < a.length; i++) { let m = 1e9; for (let d = -w; d <= w; d++) { const v = a[i + d]; if (v !== undefined && v < m) m = v; } o[i] = m; } return o; };
    let tgt = avg(movmin(G0, mini ? 2 : 10), mini ? 6 : 40, ok); for (let i = 0; i < n; i++) tgt[i] += mini ? 1 : 7;
    // 2. tunnels: long stretches where the hill stands well above the design line
    const above = Float32Array.from(gr, (g, i) => g - tgt[i]);
    for (let i = 0; i < n;) { if (!(above[i] > 1.4)) { i++; continue; } let j = i, mx = -1e9; while (j < n && above[j] > 1.4) { mx = Math.max(mx, above[j]); j++; } if (!mini && mx > 3 && (j - i) >= 5) for (let m = i; m < j; m++) t[m] = 2; i = j; }
    // special long undersea / mountain tunnels from the offline profile
    for (let i = 0; i < n; i++) if (S[i] && S[i][3] === 2 && gr[i] - S[i][2] > 25) t[i] = 2;
    // 3. drop tunnels where the design line is not really under the hill (open cut instead)
    for (let i = 0; i < n; i++) if (t[i] === 2 && gr[i] - tgt[i] < 3) t[i] = 0;
    for (let i = 0; i < n;) { let j = i; while (j < n && t[j] === t[i]) j++; if (t[i] === 2 && j - i < 5) for (let m = i; m < j; m++) t[m] = 0; i = j; }
    // stations: level platforms, never in a tunnel
    const HALF = { tokaido: 210, sanyo: 210, kyushu: 105, nishi: 80, tohoku: 210, hokkaido: 170, joetsu: 160, hokuriku: 160, yamagata: 80, akita: 80 }[k] || 160, sts = [];
    for (const st of SK.RAIL[k].st) { const idx = Math.round(SK.RAIL[k].km[st[2]] / TRACK[k].step) - R.i0, hs = Math.ceil(HALF / 25); if (idx + hs < 0 || idx - hs >= n || !S[idx]) continue; sts.push({ name: st[0], idx, hs }); for (let m = Math.max(0, idx - hs - 4); m <= Math.min(n - 1, idx + hs + 4); m++) t[m] = 0; }
    // 4. clearance outside tunnels, then smooth and grade-limit (the envelope is always the last step)
    const req = new Float32Array(n); for (let i = 0; i < n; i++) req[i] = t[i] === 2 ? -1e9 : Math.max(tgt[i], gr[i] + 1.4);
    let z = Float32Array.from(tgt); envelope(z, req, SL); z = avg(z, mini ? 3 : 10, ok); envelope(z, req, SL); z = avg(z, mini ? 2 : 5, ok); envelope(z, req, SL); z = avg(z, mini ? 2 : 6, ok); envelope(z, req, SL);
    for (const st of sts) { let m = -1e9; const a = Math.max(0, st.idx - st.hs - 2), b = Math.min(n - 1, st.idx + st.hs + 2); for (let i = a; i <= b; i++) m = Math.max(m, z[i]); for (let i = a; i <= b; i++) { z[i] = m; req[i] = m; } } envelope(z, req, SL);
    for (let i = 0; i < n; i++) { if (t[i] === 2 && gr[i] - z[i] < 3) t[i] = 0; if (t[i] !== 2) t[i] = !mini && z[i] - gr[i] > 3.5 ? (gr[i] < 1 ? 3 : 1) : 0; }
    for (let i = 0; i < n; i++) if (!ok[i]) z[i] = NaN;
    ovr[k] = { i0: R.i0, z, t }; lines[k] = { S, z, t, mini, sts, gr }; for (const q of S) if (q) mark(q[0], q[1], 1); }
  await yieldF();
  // start OSM buildings / roads in the background worker while we build the rest
  const VN = 100, vg = new Float32Array((VN + 1) * (VN + 1)); for (let j = 0; j <= VN; j++) for (let i = 0; i <= VN; i++) { const x = -VEC + i * 2 * VEC / VN, zz = -VEC + j * 2 * VEC / VN; vg[j * (VN + 1) + i] = meshH(x, zz); }
  const vjob = vectorBuild(o, VEC, { n: VN + 1, half: VEC, h: vg }, [...occ]);
  progress && progress('航空照片');
  const [outer, inner] = await Promise.all([photoCanvas(o, AREA, 13, 1024), photoCanvas(o, INNER, 15, 2048)]);
  const grp = new THREE.Group(), photo = outer.ok, innerOK = inner.ok;
  const terrain = (G, ph, lift) => { const g = new THREE.PlaneGeometry(G.half * 2, G.half * 2, G.n, G.n); g.rotateX(-Math.PI / 2); const p = g.attributes.position, uv = g.attributes.uv, col = new Float32Array(p.count * 3), c = new THREE.Color();
    for (let i = 0; i < p.count; i++) { const x = p.getX(i), zz = p.getZ(i), h = G.h[i]; p.setY(i, h + lift - (G === GO && innerOK && Math.abs(x) < INNER - 120 && Math.abs(zz) < INNER - 120 ? 60 : 0)); uv.setXY(i, (x + G.half) / (2 * G.half), 1 - (zz + G.half) / (2 * G.half));
      if (ph) { c.setRGB(.86, .86, .86); if (winter && (north > 37.6 || h > 900)) c.setRGB(.98, .99, 1); }
      else if (h <= -.8) c.set(0x1d3b52); else { c.setRGB(.42, .55, .36); if (winter && (h > 900 || north > 37.6)) c.lerp(new THREE.Color(.93, .95, .97), .8); }
      col.set([c.r, c.g, c.b], i * 3); }
    g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.computeVertexNormals();
    const tex = ph ? new THREE.CanvasTexture(ph.c) : null; if (tex) { tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8; }
    const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ vertexColors: true, map: tex, polygonOffset: !!lift, polygonOffsetFactor: lift ? -1 : 0, polygonOffsetUnits: lift ? -1 : 0 })); m.receiveShadow = true; return m; };
  grp.add(terrain(GO, photo ? outer : null, 0)); if (inner.ok) grp.add(terrain(GI, inner, .05)); await yieldF();
  progress && progress('高架與隧道');
  const deckPos = [], deckIdx = [], wallPos = [], wallIdx = [], bedPos = [], bedIdx = [], piers = [], poles = [], portals = [];
  const quadStrip = (P, I, pts, wHalf, yOff, yOff2) => { const base = P.length / 3; for (const q of pts) P.push(q[0] + q[3] * wHalf, q[2] + yOff, q[1] + q[4] * wHalf, q[0] - q[3] * wHalf, q[2] + (yOff2 ?? yOff), q[1] - q[4] * wHalf);
    for (let i = 0; i < pts.length - 1; i++) { const a = base + i * 2; I.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); } };
  for (const k in lines) { const { S, z, t, mini, sts } = lines[k], DW = mini ? 2.6 : 6.2, inSt = new Uint8Array(S.length); for (const st of sts) for (let m = Math.max(0, st.idx - st.hs); m <= Math.min(S.length - 1, st.idx + st.hs); m++) inSt[m] = 1; let run = [], wall = [];
    const flush = () => { if (run.length < 2) { run = []; return; }
      quadStrip(deckPos, deckIdx, run, DW, 0); for (const sd of [1, -1]) quadStrip(deckPos, deckIdx, run.map(q => [q[0] + q[3] * DW * sd, q[1] + q[4] * DW * sd, q[2], q[3], q[4]]), 0, sd > 0 ? 0 : -2.4, sd > 0 ? -2.4 : 0);
      if (!mini) { const segs = []; let cur = []; run.forEach((q, j) => { if (q[5]) { if (cur.length > 1) segs.push(cur); cur = []; } else cur.push(q); }); if (cur.length > 1) segs.push(cur); for (const sg of segs) for (const sd of [1, -1]) quadStrip(wallPos, wallIdx, sg.map(q => [q[0] + q[3] * 6 * sd, q[1] + q[4] * 6 * sd, q[2], q[3], q[4]]), 0, 0, 1.8); }
      for (const off of mini ? [0] : [2.3, -2.3]) quadStrip(bedPos, bedIdx, run.map(q => [q[0] + q[3] * off, q[1] + q[4] * off, q[2] + .12, q[3], q[4]]), 1.6, 0); run = []; };
    for (let i = 0; i < S.length; i++) { const q = S[i]; if (!q) { flush(); continue; } const a = S[i - 1] || q, b = S[i + 1] || q, dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz) || 1, nx = -dz / L, nz = dx / L, zz = z[i];
      if (t[i] === 2) { if (run.length) { run.push([q[0], q[1], zz, nx, nz]); portals.push([q[0], q[1], zz, Math.atan2(dz, dx)]); } flush(); if (S[i + 1] && t[i + 1] !== 2) portals.push([q[0], q[1], zz, Math.atan2(dz, dx) + Math.PI]); continue; }
      run.push([q[0], q[1], zz, nx, nz, inSt[i]]);
      if (i % 2 === 0 && (t[i] === 1 || t[i] === 3)) { const g = meshH(q[0], q[1]); piers.push([q[0], q[1], zz, Math.atan2(dz, dx), Math.max(1, zz - 2.4 - Math.max(-30, g - 1))]); }
      if (i % 2 === 0) { const off = inSt[i] ? (mini ? 8 : 12.2) : DW + .4; for (const sd of mini ? [1] : [1, -1]) poles.push([q[0] + nx * off * sd, q[1] + nz * off * sd, zz, Math.atan2(dz, dx), sd]); } }
    flush(); }
  const mk = (P, I, mat, C) => { const gg = new THREE.BufferGeometry(); gg.setAttribute('position', P instanceof Float32Array ? new THREE.BufferAttribute(P, 3) : new THREE.Float32BufferAttribute(P, 3)); if (C) gg.setAttribute('color', C instanceof Float32Array ? new THREE.BufferAttribute(C, 3) : new THREE.Float32BufferAttribute(C, 3)); gg.setIndex(I instanceof Uint32Array ? new THREE.BufferAttribute(I, 1) : I); gg.computeVertexNormals(); const m = new THREE.Mesh(gg, mat); m.receiveShadow = true; m.castShadow = true; grp.add(m); return m; };
  mk(deckPos, deckIdx, new THREE.MeshLambertMaterial({ color: 0xc2c4c6, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2 }));
  if (wallPos.length) mk(wallPos, wallIdx, new THREE.MeshLambertMaterial({ color: 0xd8dadc, side: THREE.DoubleSide }));
  mk(bedPos, bedIdx, new THREE.MeshLambertMaterial({ color: 0x5b5f66, polygonOffset: true, polygonOffsetFactor: -4 }));
  const dummy = new THREE.Object3D();
  if (piers.length) { const im = new THREE.InstancedMesh(new THREE.BoxGeometry(2.6, 1, 6), new THREE.MeshLambertMaterial({ color: 0xaeb1b4 }), piers.length);
    piers.forEach((q, i) => { dummy.position.set(q[0], q[2] - 2.4 - q[4] / 2, q[1]); dummy.rotation.set(0, -q[3], 0); dummy.scale.set(1, q[4], 1); dummy.updateMatrix(); im.setMatrixAt(i, dummy.matrix); }); im.castShadow = true; grp.add(im); }
  if (poles.length) { const pg = new THREE.CylinderGeometry(.18, .22, 8.5, 6); pg.translate(0, 4.25, 0); const pm = new THREE.MeshLambertMaterial({ color: 0x8d9298 }), im = new THREE.InstancedMesh(pg, pm, poles.length), am = new THREE.InstancedMesh(new THREE.BoxGeometry(.15, .15, 4.6), pm, poles.length);
    poles.forEach((q, i) => { dummy.scale.set(1, 1, 1); dummy.rotation.set(0, -q[3], 0); dummy.position.set(q[0], q[2], q[1]); dummy.updateMatrix(); im.setMatrixAt(i, dummy.matrix); dummy.position.set(q[0], q[2] + 8.2, q[1]); dummy.translateZ(-2.2 * q[4]); dummy.updateMatrix(); am.setMatrixAt(i, dummy.matrix); }); grp.add(im, am); }
  for (const q of portals) { const pg = new THREE.Group(), hood = new THREE.Mesh(new THREE.BoxGeometry(14, 11, 18), new THREE.MeshLambertMaterial({ color: 0xb7b9bb })); hood.position.set(0, 5, -4);
    const hole = new THREE.Mesh(new THREE.PlaneGeometry(10.5, 8.5), new THREE.MeshBasicMaterial({ color: 0x050607 })); hole.position.set(0, 4.3, 5.05); pg.add(hood, hole); pg.position.set(q[0], q[2] - 1, q[1]); pg.rotation.y = -q[3] + Math.PI / 2; grp.add(pg); }
  // ---- stations: platforms, canopies, concourse and name boards
  const SP = [], SI = [], SC = [], cols = [], signs = [];
  const box = (pts, w0, w1, y0, y1, c) => { // strip between lateral offsets w0..w1 along pts, from height y0 to y1 (top + outer faces)
    const top = pts.map(q => [q[0], q[1], q[2] + y1, q[3], q[4]]), mid = (w0 + w1) / 2, hw = Math.abs(w1 - w0) / 2;
    const add = (P2, off, hwid, yA, yB) => { const b = SP.length / 3; for (const q of P2) { SP.push(q[0] + q[3] * (off + hwid), q[2] + yA, q[1] + q[4] * (off + hwid), q[0] + q[3] * (off - hwid), q[2] + yB, q[1] + q[4] * (off - hwid)); SC.push(...c, ...c); } for (let i = 0; i < P2.length - 1; i++) { const a = b + i * 2; SI.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); } };
    add(pts, mid, hw, y1, y1); add(pts, w0, 0, y0, y1); add(pts, w1, 0, y0, y1); };
  for (const k in lines) { const { S, z, mini, sts, gr } = lines[k];
    for (const st of sts) { const pts = []; for (let i = Math.max(0, st.idx - st.hs); i <= Math.min(S.length - 1, st.idx + st.hs); i++) { const q = S[i]; if (!q) continue; const a = S[i - 1] || q, b = S[i + 1] || q, dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz) || 1; pts.push([q[0], q[1], z[i], -dz / L, dx / L]); }
      if (pts.length < 3) continue; const c = pts[Math.floor(pts.length / 2)], g = Math.max(0, gr[st.idx] || 0);
      const sides = mini ? [1] : [1, -1];
      for (const sd of sides) { const p0 = mini ? 2.9 : 4.0, p1 = mini ? 7.5 : 10.8;
        if (!mini) box(pts, 6.2 * sd, 11.6 * sd, -2.4, 0, [.76, .77, .78]);
        box(pts, p0 * sd, p1 * sd, 0, mini ? .9 : 1.1, [.80, .80, .79]);
        box(pts, (p0 + .5) * sd, (p0 + .85) * sd, 0, (mini ? .9 : 1.1) + .03, [.93, .78, .15]);
        box(pts, (p0 + .2) * sd, (p1 + .3) * sd, 5.0, 5.35, [.62, .66, .70]);
        if (!mini) box(pts, 11.5 * sd, 11.8 * sd, 0, 2.6, [.86, .9, .93]);
        for (let i = 0; i < pts.length; i += 1) if (i % 1 === 0) { const q = pts[i]; cols.push([q[0] + q[3] * (p0 + p1) / 2 * sd, q[2] + (mini ? .9 : 1.1), q[1] + q[4] * (p0 + p1) / 2 * sd]); } }
      // concourse building under or beside the platforms
      const hgt = c[2] - g - 2.6; const bx = new THREE.Mesh(new THREE.BoxGeometry(mini ? 30 : 90, 1, mini ? 14 : 30), new THREE.MeshLambertMaterial({ color: 0xd9d2c3 }));
      if (hgt > 6 && !mini) { bx.scale.y = hgt; bx.position.set(c[0], g + hgt / 2, c[1]); } else { bx.scale.y = 9; bx.position.set(c[0] + c[3] * (mini ? 16 : 30), g + 4.5, c[1] + c[4] * (mini ? 16 : 30)); }
      bx.rotation.y = -Math.atan2(c[4], c[3]) + Math.PI / 2; bx.castShadow = bx.receiveShadow = true; grp.add(bx);
      signs.push([st.name, c[0], c[2] + 10, c[1]]); } }
  if (SP.length) mk(SP, SI, new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }), SC);
  if (cols.length) { const cg = new THREE.CylinderGeometry(.25, .25, 4, 6); cg.translate(0, 2, 0); const im = new THREE.InstancedMesh(cg, new THREE.MeshLambertMaterial({ color: 0x9aa1a8 }), cols.length); cols.forEach((q, i) => { dummy.rotation.set(0, 0, 0); dummy.scale.set(1, 1, 1); dummy.position.set(q[0], q[1], q[2]); dummy.updateMatrix(); im.setMatrixAt(i, dummy.matrix); }); grp.add(im); }
  for (const [nm, x, y, zz] of signs) { const cv = document.createElement('canvas'); cv.width = 512; cv.height = 128; const g2 = cv.getContext('2d'); g2.fillStyle = '#1d3a8a'; g2.beginPath(); g2.roundRect(4, 4, 504, 120, 18); g2.fill(); g2.fillStyle = '#fff'; g2.font = '800 72px "Noto Sans TC",sans-serif'; g2.textAlign = 'center'; g2.textBaseline = 'middle'; g2.fillText(nm, 256, 68);
    const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tx, depthWrite: false })); sp.position.set(x, y, zz); sp.scale.set(40, 10, 1); grp.add(sp); }
  await yieldF();
  progress && progress('建築與道路');
  const V = await vjob;
  if (V && V.BP.length) { const m = mk(V.BP, V.BI, new THREE.MeshLambertMaterial({ vertexColors: true, emissive: 0x000000 }), V.BC); grp.userData.bm = m.material; }
  if (V && V.RP.length) { const m = mk(V.RP, V.RI, new THREE.MeshLambertMaterial({ vertexColors: true, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }), V.RC); m.castShadow = false; for (let i = 0; i < V.roadPts.length; i += 2) mark(V.roadPts[i], V.roadPts[i + 1], 0); }
  await yieldF();
  // trees where the aerial photo shows forest
  const isOcc = (x, z) => occ.has(Math.floor(x / cell) + ',' + Math.floor(z / cell));
  const trees = []; let sd = (Math.floor(o.lat * 1e4) ^ Math.floor(o.lon * 1e4)) & 0x7fffffff || 7; const rnd = () => { sd = (sd * 16807) % 2147483647; return (sd & 0xffffff) / 0xffffff; };
  const green = (ph, x, z) => { if (!ph.ok || !ph.px) return -1; const u = Math.floor((x + ph.half) / (2 * ph.half) * ph.size), v = Math.floor((z + ph.half) / (2 * ph.half) * ph.size); if (u < 0 || v < 0 || u >= ph.size || v >= ph.size) return -1; const i = (v * ph.size + u) * 4, r = ph.px[i], g = ph.px[i + 1], b = ph.px[i + 2]; return (g > r * 1.04 && g >= b * .95 && r + g + b < 330) ? 1 : 0; };
  for (let i = 0; i < 70000 && trees.length < 16000; i++) { const lim = i < 50000 ? INNER : AREA * .95, x = (rnd() * 2 - 1) * lim, z = (rnd() * 2 - 1) * lim; if (isOcc(x, z)) continue; const h = meshH(x, z) - .3; if (h < 1) continue;
    let gq = Math.abs(x) < INNER && Math.abs(z) < INNER ? green(inner, x, z) : green(outer, x, z); if (gq < 0) gq = h > 120 && rnd() < .5 ? 1 : 0; if (gq) trees.push([x, z, h]); }
  if (trees.length) { const tg = new THREE.ConeGeometry(4.2, 12, 5); tg.translate(0, 6, 0); const im = new THREE.InstancedMesh(tg, new THREE.MeshLambertMaterial({ color: 0xffffff }), trees.length);
    trees.forEach((q, i) => { const s = .6 + rnd() * .8; dummy.position.set(q[0], q[2] - .8, q[1]); dummy.rotation.set(0, rnd() * 6, 0); dummy.scale.set(s, s * (.8 + rnd() * .6), s); dummy.updateMatrix(); im.setMatrixAt(i, dummy.matrix);
      im.setColorAt(i, new THREE.Color().setHSL(.28 + rnd() * .07, .42, (winter && north > 37.3 ? .72 : .2) + rnd() * .08)); }); im.castShadow = true; grp.add(im); }
  grp.userData.o = o; grp.userData.photo = photo; grp.userData.ovr = ovr; return grp;
}
// ---------- train placement ----------
function pathMap(tr, kmv) { // position on train path -> lat,lon,line,lineKm,heading
  const p = tr.path; let lo = 0, hi = p.km.length - 1; kmv = Math.max(0, Math.min(p.km[hi], kmv)); while (lo < hi - 1) { const m = (lo + hi) >> 1; if (p.km[m] <= kmv) lo = m; else hi = m; }
  const u = (kmv - p.km[lo]) / ((p.km[hi] - p.km[lo]) || 1), A = p.pts[lo], B = p.pts[hi], la = A[1] + (B[1] - A[1]) * u, lon = A[0] + (B[0] - A[0]) * u;
  const ka = p.lk[lo], kb = p.lk[hi]; let k = null, lkm = 0; if (ka && kb && ka[0] === kb[0]) { k = ka[0]; lkm = ka[1] + (kb[1] - ka[1]) * u; } else if (ka) { k = ka[0]; lkm = ka[1]; }
  return { la, lon, k, lkm };
}
function placeConsist(cs, tr, p, offsetKm) {
  let inTunnel = false;
  const endKm = tr.path.km[tr.path.km.length - 1], len = cs.n * CL / 1000, head = Math.max(len, Math.min(endKm - .003, p.km + len / 2)) - offsetKm;
  for (let i = 0; i < cs.n; i++) { const kmc = head - (i * CL + CL / 2) / 1000, a = pathMap(tr, kmc + .006), b = pathMap(tr, kmc - .006), m = pathMap(tr, kmc);
    const [x, z] = toW(m.la, m.lon), [x1, z1] = toW(a.la, a.lon), [x2, z2] = toW(b.la, b.lon), tz = m.k ? trackZ(m.k, m.lkm) : { z: hAt(m.la, m.lon) + 1, t: 0 };
    const tza = a.k ? trackZ(a.k, a.lkm).z : tz.z, tzb = b.k ? trackZ(b.k, b.lkm).z : tz.z;
    const lat2 = m.k && SK.RAIL[m.k].mini ? 0 : 2.3, hx = x1 - x2, hz = z1 - z2, hl = Math.hypot(hx, hz) || 1, ox = hz / hl * lat2, oz = -hx / hl * lat2;
    const h = cs.list[i].holder; h.position.set(x + ox, tz.z + .15, z + oz); h.rotation.set(0, -Math.atan2(z1 - z2, x1 - x2), Math.atan2(tza - tzb, Math.hypot(x1 - x2, z1 - z2)), 'YZX');
    if (i === 0) { inTunnel = tz.t === 2; cs.head = [x + ox, tz.z, z + oz]; cs.heading = Math.atan2(z1 - z2, x1 - x2); } }
  return inTunnel;
}
// ---------- main ----------
let lastPre = null, prewarmTr = null, prewarmT = 0, anim = null;
function prewarm3D(tr) { if (!el) init(); prewarmTr = tr; if (!tr.path) SK.build(tr); clearInterval(prewarmT); const go = () => { if (followTr || prewarmTr !== tr) return; const p = SK.posOf(tr); if (p) ensureOrigin(p.ll[0], p.ll[1]); }; go(); prewarmT = setInterval(go, 2500); }
function ready3D(tr) { return new Promise(res => { const t0 = performance.now(); const chk = () => { const p = SK.posOf(tr); if (!p || (origin && !building && Math.abs((p.ll[1] - origin.lon) * 111 * Math.cos(p.ll[0] * R2)) < 1.6 && Math.abs((p.ll[0] - origin.lat) * 111) < 1.6) || performance.now() - t0 > 15000) res(); else setTimeout(chk, 100); }; chk(); }); }
window.prewarm3D = prewarm3D; window.ready3D = ready3D;
function ensureOrigin(lat, lon) {
  const far = !origin || Math.abs((lon - origin.lon) * 111 * Math.cos(lat * R2)) > 1.6 || Math.abs((lat - origin.lat) * 111) > 1.6;
  if (!far || building) return; building = true; const o = { lat, lon }, first = !origin, ld = hud.querySelector('.ld');
  const progress = step => { if (first) ld.textContent = '載入中：' + step + '…'; };
  (async () => { progress('地形'); await demLoad(o); const grp = await buildWorld(o, progress); if (!followTr && !prewarmTr) { building = false; return; }
    const old = origin; origin = o; OVR = grp.userData.ovr; if (old) { const dx = (old.lon - o.lon) * kx(), dz = -(old.lat - o.lat) * ky; tgt.x += dx; tgt.z += dz; camera.position.x += dx; camera.position.z += dz; }
    if (worldGrp) { root.remove(worldGrp); worldGrp.traverse(x => { if (x.geometry) x.geometry.dispose(); if (x.material && x.material.map) x.material.map.dispose(); }); }
    worldGrp = grp; root.add(grp); for (const [, cs] of consists) root.remove(cs.grp); consists.clear(); building = false;
    ld.textContent = grp.userData.photo ? '' : '航空照片無法載入，暫用示意地面'; })().catch(e => { building = false; console.error('BUILD ' + e + ' ' + (e.stack || '').slice(0, 400)); });
}
function aheadPrefetch(tr, p) { if (!origin || !tr.path) return; const a = pathMap(tr, p.km + 2.2); const key = a.la.toFixed(2) + a.lon.toFixed(2); if (key === lastPre) return; lastPre = key; prefetch({ lat: a.la, lon: a.lon }); }
let last = performance.now(), raf = 0, ptrs = new Map(), pinch = null;
function frame(t) {
  raf = requestAnimationFrame(frame); const dt = Math.min(.1, (t - last) / 1000); last = t;
  const tr = followTr; if (!tr) return; const p = SK.posOf(tr); if (!p) { hud.querySelector('.st').textContent = '這班車現在不在路上'; renderer.render(scene, camera); return; }
  ensureOrigin(p.ll[0], p.ll[1]); if (Math.random() < .02) aheadPrefetch(tr, p); if (!origin || building && !worldGrp) { return; }
  // trains near
  const near = SK.running().filter(r => { const d = Math.hypot((r.p.ll[1] - origin.lon) * 91, (r.p.ll[0] - origin.lat) * 111); return d < 7; });
  const seen = new Set();
  for (const r of near) { if (!r.tr.path) continue; seen.add(r.tr); let cs = consists.get(r.tr); if (!cs) { cs = makeConsist(r.tr); consists.set(r.tr, cs); root.add(cs.grp); }
    let off = 0; // coupled mini-shinkansen trails / leads its partner
    if (['E6', 'E8', 'E3'].includes(r.tr.ser)) { const mate = near.find(o => o !== r && ['E5', 'H5', 'E2'].includes(o.tr.ser) && Math.abs(o.tr.t0 - r.tr.t0) < 90 && Math.hypot(o.p.ll[0] - r.p.ll[0], o.p.ll[1] - r.p.ll[1]) < .003); if (mate) off = r.tr.st[0][0] === '東京' ? (cars(mate.tr) * CL + 1) / 1000 : 0; }
    if (['E5', 'H5', 'E2'].includes(r.tr.ser)) { const mate = near.find(o => o !== r && ['E6', 'E8', 'E3'].includes(o.tr.ser) && Math.abs(o.tr.t0 - r.tr.t0) < 90 && Math.hypot(o.p.ll[0] - r.p.ll[0], o.p.ll[1] - r.p.ll[1]) < .003); if (mate && mate.tr.st[0][0] !== '東京') off = (cars(mate.tr) * CL + 1) / 1000; }
    const tun = placeConsist(cs, r.tr, r.p, off); cs.tun = tun; cs.grp.visible = !(tun && r.tr !== tr);
    const xr = r.tr === tr && tun; for (const c of cs.list) { const want = c.lead ? (xr ? MATX[cs.key].lead : MAT[cs.key].lead) : (xr ? MATX[cs.key].mid : MAT[cs.key].mid); if (c.mesh.material !== want) c.mesh.material = want; c.mesh.renderOrder = xr ? 5 : 0; } }
  for (const [k, cs] of consists) if (!seen.has(k)) { root.remove(cs.grp); consists.delete(k); }
  const cs = consists.get(tr); if (!cs || !cs.head) { renderer.render(scene, camera); return; }
  // lighting by sun
  const sa = SK.sunAlt(p.ll[0], p.ll[1]), day = Math.max(0, Math.min(1, (sa + 5) / 14)), night = 1 - day;
  const sky = new THREE.Color().setHSL(.6, .45, .26 + .38 * day); if (sa > -6 && sa < 6) sky.lerp(new THREE.Color(0xf0a070), .35 * (1 - Math.abs(sa) / 6));
  scene.background = sky; scene.fog.color.copy(sky); scene.fog.density = 0.00016 + 0.00006 * night;
  const az = (SK.simSec() / 3600 - 12) * 15 * R2; sun.position.set(cs.head[0] + Math.sin(az) * 400, cs.head[1] + Math.max(60, Math.sin(Math.max(sa, 5) * R2) * 600), cs.head[2] + Math.cos(az) * 400 + 200); sun.target.position.set(...cs.head); sun.intensity = .8 + 1.25 * day; sun.color.set(sa < -4 ? 0x9fb4e0 : sa < 8 ? 0xffc890 : 0xffffff); renderer.toneMappingExposure = 1.05 + .45 * night;
  hemi.intensity = .95; hemi.color.set(day > .3 ? 0xdfefff : 0x9db2d8); hemi.groundColor.set(day > .3 ? 0x3a4a30 : 0x2a3448);
  for (const k in MAT) for (const m of Object.values(MAT[k])) m.emissiveIntensity = night * .9;
  if (worldGrp?.userData.bm) worldGrp.userData.bm.emissive.setRGB(.1 * night, .08 * night, .04 * night);
  // snow
  const W = WX, code = W ? W.weather_code : -1, snowing = W ? (W.snowfall > 0 || (code >= 71 && code <= 77) || code === 85 || code === 86) : SK.snowAt(p.ll[0], p.ll[1]), raining = W && !snowing && (W.rain > 0 || W.precipitation > 0 || (code >= 51 && code <= 67) || (code >= 80 && code <= 82) || code >= 95);
  if (W) { const cl = (W.cloud_cover || 0) / 100; scene.background.lerp(new THREE.Color(0x8a9099).multiplyScalar(.35 + .65 * day), cl * .55 + (raining ? .25 : 0)); scene.fog.color.copy(scene.background); if (raining) scene.fog.density *= 1.6; sun.intensity *= 1 - cl * .55; }
  rainSeg.visible = !!raining; if (raining) { const a = rainSeg.geometry.attributes.position, sp = dt * 55; for (let i = 0; i < a.count; i += 2) { let y = a.getY(i) - sp; if (y < -30) y += 260; a.setY(i, y); a.setY(i + 1, y + 2.6); } a.needsUpdate = true; rainSeg.position.copy(camera.position).setY(camera.position.y - 120); rainSeg.material.opacity = Math.min(.55, .2 + (W.precipitation || 1) * .08); }
  snowPts.visible = !!snowing; if (snowPts.visible) { const a = snowPts.geometry.attributes.position; for (let i = 0; i < a.count; i++) { let y = a.getY(i) - dt * 6; if (y < -20) y += 220; a.setY(i, y); } a.needsUpdate = true; snowPts.position.set(tgt.x, tgt.y, tgt.z); }
  // camera
  const head = new THREE.Vector3(...cs.head), back = new THREE.Vector3(-Math.cos(cs.heading), 0, -Math.sin(cs.heading));
  const focus = head.clone().addScaledVector(back, camState.mode === 3 ? -40 : Math.min(cs.len * .25, 120)); focus.y += 3;
  if (!tgtInit) { tgt.copy(focus); tgtInit = true; } tgt.lerp(focus, Math.min(1, dt * 4)); heading += (Math.atan2(Math.sin(cs.heading - heading), Math.cos(cs.heading - heading))) * Math.min(1, dt * 1.5);
  let yaw = heading + camState.yaw, pitch = camState.pitch, dist = camState.dist;
  if (anim) { if (!anim.h0) { anim.h0 = 1; heading = cs.heading; tgt.copy(head); } const u = Math.min(1, (performance.now() - anim.t0) / anim.dur), e = u < .5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
    const y0 = anim.abs, y1 = heading + PRE[0][0]; let dy = Math.atan2(Math.sin(y1 - y0), Math.cos(y1 - y0)); yaw = y0 + dy * e; pitch = 1.52 + (PRE[0][1] - 1.52) * e; dist = Math.exp(Math.log(anim.dist0) + (Math.log(PRE[0][2]) - Math.log(anim.dist0)) * e); if (u >= 1) anim = null; }
  if (camState.mode === 3) { const eye = head.clone().addScaledVector(back, -2); eye.y += 4.2; camera.position.copy(eye); camera.lookAt(head.clone().addScaledVector(back, -200).setY(head.y + 2)); }
  else { const cp = new THREE.Vector3(tgt.x + Math.cos(yaw) * Math.cos(pitch) * dist, tgt.y + Math.sin(pitch) * dist, tgt.z + Math.sin(yaw) * Math.cos(pitch) * dist);
    const [gl, go] = fromW(cp.x, cp.z), gh = Math.max(0, hAt(gl, go)) + 6; if (cp.y < gh) cp.y = gh; camera.position.copy(cp); camera.lookAt(tgt); }
  sun.shadow.camera.updateProjectionMatrix();
  // HUD
  hud.querySelector('.st').textContent = `${p.kmh} km/h｜${p.stop ? '停靠 ' + p.stop : '開往 ' + (p.ni != null ? tr.st[p.ni][0] : '')}${cs.tun ? '｜隧道中' : ''}`;
  el.classList.toggle('tun', !!cs.tun && camState.mode === 3);
  hud.querySelector('.tm').textContent = SK.hm(SK.simSec()); hud.querySelector('.wx').textContent = W ? SK.wxText(W) : '';
  renderer.render(scene, camera);
}
function onResize() { const w = el.clientWidth, h = el.clientHeight; renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix(); }
const MODES = ['空拍', '追車', '側拍', '車頭'], PRE = [[2.6, .62, 520], [Math.PI, .22, 140], [Math.PI / 2, .08, 75], [0, 0, 0]];
function setMode(m) { camState.mode = m; [camState.yaw, camState.pitch, camState.dist] = PRE[m]; hud.querySelector('.cam').textContent = '視角：' + MODES[m]; }
function init() {
  el = document.createElement('div'); el.id = 'v3d'; el.innerHTML = `<canvas></canvas><div class="h3"><div class="t3"><b class="nm"></b><small class="sr"></small><span class="tm"></span></div><div class="st"></div><div class="wx"></div><div class="ld"></div>
  <div class="b3"><button class="cam">視角：空拍</button><button class="cl">回到地圖</button></div><div class="nt">地面：國土地理院航空照片｜建築道路：© OpenStreetMap／OpenFreeMap｜天氣：Open-Meteo｜高架與隧道依地形推算</div></div>`;
  document.body.appendChild(el); cv3 = el.querySelector('canvas'); hud = el.querySelector('.h3');
  renderer = new THREE.WebGLRenderer({ canvas: cv3, antialias: true }); renderer.setPixelRatio(Math.min(1.75, devicePixelRatio || 1)); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
  scene = new THREE.Scene(); scene.fog = new THREE.FogExp2(0xbcd4ea, 0.00012); camera = new THREE.PerspectiveCamera(45, 1, 1, 30000);
  root = new THREE.Group(); scene.add(root);
  hemi = new THREE.HemisphereLight(0xdfefff, 0x3a4a30, .9); scene.add(hemi);
  sun = new THREE.DirectionalLight(0xffffff, 2); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); const sc = sun.shadow.camera; sc.left = -260; sc.right = 260; sc.top = 260; sc.bottom = -260; sc.near = 10; sc.far = 1600; sun.shadow.bias = -0.0006; scene.add(sun, sun.target);
  waterMesh = new THREE.Mesh(new THREE.PlaneGeometry(60000, 60000), new THREE.MeshPhongMaterial({ color: 0x2a6497, shininess: 80, specular: 0x6688aa, transparent: true, opacity: .92 })); waterMesh.rotation.x = -Math.PI / 2; waterMesh.position.y = -1; root.add(waterMesh);
  const rp = new Float32Array(3000 * 6); for (let i = 0; i < 3000; i++) { const x = (Math.random() - .5) * 360, y = Math.random() * 260 - 30, z = (Math.random() - .5) * 360; rp.set([x, y, z, x + .25, y + 2.6, z], i * 6); }
  const rg = new THREE.BufferGeometry(); rg.setAttribute('position', new THREE.BufferAttribute(rp, 3)); rainSeg = new THREE.LineSegments(rg, new THREE.LineBasicMaterial({ color: 0xc8d6e6, transparent: true, opacity: .4 })); rainSeg.visible = false; scene.add(rainSeg);
  const sp = new Float32Array(1800 * 3); for (let i = 0; i < 1800; i++) { sp[i * 3] = (Math.random() - .5) * 400; sp[i * 3 + 1] = Math.random() * 220 - 20; sp[i * 3 + 2] = (Math.random() - .5) * 400; }
  const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.BufferAttribute(sp, 3)); snowPts = new THREE.Points(sg, new THREE.PointsMaterial({ color: 0xffffff, size: 1.6, transparent: true, opacity: .85 })); scene.add(snowPts);
  hud.querySelector('.cl').onclick = close3D; hud.querySelector('.cam').onclick = () => setMode((camState.mode + 1) % 4);
  addEventListener('resize', () => el.classList.contains('on') && onResize());
  cv3.addEventListener('pointerdown', e => { cv3.setPointerCapture(e.pointerId); ptrs.set(e.pointerId, [e.clientX, e.clientY]); if (ptrs.size === 2) { const [a, b] = [...ptrs.values()]; pinch = { d: Math.hypot(a[0] - b[0], a[1] - b[1]), dist: camState.dist }; } });
  cv3.addEventListener('pointermove', e => { if (!ptrs.has(e.pointerId)) return; const q = ptrs.get(e.pointerId), dx = e.clientX - q[0], dy = e.clientY - q[1]; ptrs.set(e.pointerId, [e.clientX, e.clientY]);
    if (ptrs.size === 1 && camState.mode !== 3) { camState.yaw += dx * .006; camState.pitch = Math.max(.03, Math.min(1.45, camState.pitch + dy * .004)); }
    else if (ptrs.size === 2 && pinch) { const [a, b] = [...ptrs.values()]; camState.dist = Math.max(25, Math.min(4000, pinch.dist * pinch.d / Math.hypot(a[0] - b[0], a[1] - b[1]))); } });
  const up = e => { ptrs.delete(e.pointerId); if (ptrs.size < 2) pinch = null; }; cv3.addEventListener('pointerup', up); cv3.addEventListener('pointercancel', up);
  cv3.addEventListener('wheel', e => { e.preventDefault(); camState.dist = Math.max(25, Math.min(4000, camState.dist * Math.exp(e.deltaY * .0012))); }, { passive: false });
}
function open3D(tr, opt = {}) {
  if (!el) init(); window.__3don = true; followTr = tr; prewarmTr = null; clearInterval(prewarmT); tgtInit = false; if (!tr.path) SK.build(tr); el.classList.add('on'); onResize();
  hud.querySelector('.nm').textContent = `${tr.kana} ${tr.no}號`; hud.querySelector('.sr').textContent = (SK.SERIES[tr.ser] || SK.SERIES.N700S).label + `・${cars(tr)} 節`;
  setMode(0); heading = 0; last = performance.now(); anim = opt.fromMap ? { t0: performance.now(), dur: 2600, abs: Math.PI / 2 - (opt.rot || 0), dist0: opt.alt || 3000 } : null; el.style.opacity = 0; requestAnimationFrame(() => { el.style.transition = 'opacity .35s'; el.style.opacity = 1; }); cancelAnimationFrame(raf); raf = requestAnimationFrame(frame);
}
function close3D() { window.__3don = false; anim = null; window.on3DClose && window.on3DClose(); el.classList.remove('on'); cancelAnimationFrame(raf); followTr = null; }
window.open3D = open3D;
window.__ovr = () => OVR;
window.__three_ok = true;
