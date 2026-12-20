// Streaming world worker: builds one map chunk at a time (terrain, aerial photo, buildings,
// roads, trees, rail structures, stations) entirely off the main thread.
import { VectorTile } from 'https://cdn.jsdelivr.net/npm/@mapbox/vector-tile@2.0.3/+esm';
import Pbf from 'https://cdn.jsdelivr.net/npm/pbf@4.0.1/+esm';
const R2 = Math.PI / 180, ky = 110574, N12 = 4096 * 256;
let RAIL = null, TRACK = null, STATIONS = [], BUCKET15 = new Map(), BUCKET13 = new Map(), SAMP = {};
// ---------- DEM (bundled z12, fallback AWS) ----------
const DEM = new Map();
const bmp = async u => { const r = await fetch(u); if (!r.ok) throw 0; return createImageBitmap(await r.blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }); };
const pix = bm => { const c = new OffscreenCanvas(bm.width, bm.height), g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(bm, 0, 0); return g.getImageData(0, 0, bm.width, bm.height).data; };
function demTile(x, y) { const k = x + '_' + y; if (!DEM.has(k)) DEM.set(k, (async () => {
  try { const p = pix(await bmp(`dem12/${k}.png`)), a = new Float32Array(65536); for (let i = 0; i < 65536; i++) a[i] = p[i * 4] * 256 + p[i * 4 + 1] - 200; return a; } catch (e) { }
  try { const p = pix(await bmp(`https://s3.amazonaws.com/elevation-tiles-prod/terrarium/12/${x}/${y}.png`)), a = new Float32Array(65536); for (let i = 0; i < 65536; i++) a[i] = p[i * 4] * 256 + p[i * 4 + 1] + p[i * 4 + 2] / 256 - 32768; return a; } catch (e) { }
  return null; })()); return DEM.get(k); }
const DEMS = new Map(); // resolved
async function ensureDem(px0, py0, px1, py1) { const jobs = []; for (let x = px0 >> 8; x <= px1 >> 8; x++) for (let y = py0 >> 8; y <= py1 >> 8; y++) { const k = x + '_' + y; if (!DEMS.has(k)) jobs.push(demTile(x, y).then(a => DEMS.set(k, a))); } await Promise.all(jobs); }
const hPix = (X, Y) => { const a = DEMS.get((X >> 8) + '_' + (Y >> 8)); return a ? a[(Y & 255) * 256 + (X & 255)] : 0; };
const mercPx = (lat, lon) => { const r = lat * R2; return [(lon + 180) / 360 * N12, (1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2 * N12]; };
const pxLL = (X, Y) => [Math.atan(Math.sinh(Math.PI * (1 - 2 * Y / N12))) / R2, X / N12 * 360 - 180];
function hLL(lat, lon) { const [px, py] = mercPx(lat, lon), x0 = Math.floor(px), y0 = Math.floor(py), fx = px - x0, fy = py - y0;
  return hPix(x0, y0) * (1 - fx) * (1 - fy) + hPix(x0 + 1, y0) * fx * (1 - fy) + hPix(x0, y0 + 1) * (1 - fx) * fy + hPix(x0 + 1, y0 + 1) * fx * fy; }
// ---------- photos ----------
async function photo(z, x, y, sub) { // sub=1 -> compose 2x2 tiles of zoom z+1 into 512px
  const n = sub ? 2 : 1, S = 256 * n, c = new OffscreenCanvas(S, S), g = c.getContext('2d', { willReadFrequently: true }); let ok = 0;
  await Promise.all([...Array(n * n).keys()].map(async i => { const dx = i % n, dy = (i / n) | 0, zz = z + (sub ? 1 : 0), tx = x * n + dx, ty = y * n + dy;
    try { const b = await bmp(`https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/${zz}/${tx}/${ty}.jpg`); g.drawImage(b, dx * 256, dy * 256); ok++; } catch (e) { g.fillStyle = '#6f8460'; g.fillRect(dx * 256, dy * 256, 256, 256); } }));
  if (!ok) return null; const data = g.getImageData(0, 0, S, S).data; return { bitmap: c.transferToImageBitmap(), data, S };
}
// ---------- OSM vector tiles (z14) ----------
let VURL = null; const VT = new Map();
async function vurl() { if (!VURL) VURL = (await (await fetch('https://tiles.openfreemap.org/planet')).json()).tiles[0]; return VURL; }
const tileLL = (x, y, z) => { const n = 2 ** z; return [Math.atan(Math.sinh(Math.PI * (1 - 2 * y / n))) / R2, x / n * 360 - 180]; };
function vtile(x, y) { const k = x + '/' + y; if (!VT.has(k)) VT.set(k, (async () => {
  try { const r = await fetch((await vurl()).replace('{z}', 14).replace('{x}', x).replace('{y}', y)); if (!r.ok) return null; const t = new VectorTile(new Pbf(new Uint8Array(await r.arrayBuffer()))), ll = p => tileLL(x + p.x / 4096, y + p.y / 4096, 14);
    const B = [], Rd = []; const bl = t.layers.building;
    if (bl) for (let f = 0; f < bl.length; f++) { const ft = bl.feature(f); if (ft.type !== 3) continue; const h = Math.max(3, +ft.properties.render_height || 7), mh = +ft.properties.render_min_height || 0; let outer = null;
      for (const r of ft.loadGeometry()) { let a = 0; for (let i = 0; i < r.length - 1; i++) a += r[i].x * r[i + 1].y - r[i + 1].x * r[i].y; if (a > 0) { if (outer) B.push(mkB(outer, h, mh)); outer = r.map(ll); } } if (outer) B.push(mkB(outer, h, mh)); }
    const tl = t.layers.transportation; const RW = { motorway: 10, trunk: 8, primary: 7, secondary: 6, tertiary: 5, minor: 3.6, service: 2.6 };
    if (tl) for (let f = 0; f < tl.length; f++) { const ft = tl.feature(f); if (ft.type !== 2) continue; const w = RW[ft.properties.class]; if (!w || ft.properties.brunnel === 'tunnel') continue; for (const l of ft.loadGeometry()) Rd.push({ w, br: ft.properties.brunnel === 'bridge', pts: l.map(ll) }); }
    return { B, Rd }; } catch (e) { return null; } })()); if (VT.size > 80) VT.delete(VT.keys().next().value); return VT.get(k); }
function mkB(ring, h, mh) { let la = 0, lo = 0; for (const p of ring) { la += p[0]; lo += p[1]; } return { ring, h, mh, c: [la / ring.length, lo / ring.length] }; }
// ---------- geometry helpers ----------
class Geo { constructor() { this.p = []; this.c = []; this.i = []; } quad(a, b, c, d, col) { const s = this.p.length / 3; this.p.push(...a, ...b, ...c, ...d); for (let k = 0; k < 4; k++) this.c.push(...col); this.i.push(s, s + 2, s + 1, s, s + 3, s + 2); }
  out() { const p = new Float32Array(this.p), i = new Uint32Array(this.i), n = new Float32Array(p.length);
    for (let k = 0; k < i.length; k += 3) { const a = i[k] * 3, b = i[k + 1] * 3, c = i[k + 2] * 3, ux = p[b] - p[a], uy = p[b + 1] - p[a + 1], uz = p[b + 2] - p[a + 2], vx = p[c] - p[a], vy = p[c + 1] - p[a + 1], vz = p[c + 2] - p[a + 2], nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
      for (const q of [a, b, c]) { n[q] += nx; n[q + 1] += ny; n[q + 2] += nz; } }
    for (let k = 0; k < n.length; k += 3) { const l = Math.hypot(n[k], n[k + 1], n[k + 2]) || 1; n[k] /= l; n[k + 1] /= l; n[k + 2] /= l; }
    return { p, n, c: new Float32Array(this.c), i }; } }
function earcut(pts) { const ring = pts.map((_, i) => i); let area = 0; for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length]; area += a[0] * b[1] - b[0] * a[1]; } if (area < 0) ring.reverse();
  const cr = (a, b, c) => (pts[b][0] - pts[a][0]) * (pts[c][1] - pts[a][1]) - (pts[b][1] - pts[a][1]) * (pts[c][0] - pts[a][0]), out = []; let g = 0;
  while (ring.length > 3 && g++ < 3000) { let cut = false; for (let i = 0; i < ring.length; i++) { const a = ring[(i + ring.length - 1) % ring.length], b = ring[i], c = ring[(i + 1) % ring.length]; if (cr(a, b, c) <= 0) continue; let ok = true;
      for (const p of ring) { if (p === a || p === b || p === c) continue; if (cr(a, b, p) >= 0 && cr(b, c, p) >= 0 && cr(c, a, p) >= 0) { ok = false; break; } } if (ok) { out.push(a, b, c); ring.splice(i, 1); cut = true; break; } } if (!cut) break; }
  if (ring.length === 3) out.push(...ring); return out; }
// ---------- rail data ----------
const SM = {}; const sst = x => x * x * (3 - 2 * x);
function stInfl(k, i) { const L = SM[k]; if (!L) return null; let best = null, bb = 0; for (const q of L) { const d = Math.abs(i - q[2]) - q[7] - 1, b = d <= 0 ? 1 : d >= 12 ? 0 : sst(1 - d / 12); if (b > bb) { bb = b; best = q; } } return best ? [best, bb] : null; }
function initRail(m) { RAIL = m.rail; TRACK = {}; STATIONS = m.stations; for (const q of m.meta || []) (SM[q[0]] = SM[q[0]] || []).push(q);
  for (const k in m.track) { const t = m.track[k]; TRACK[k] = { n: t.n, step: t.step, z: new Int16Array(t.z), t: new Uint8Array(t.t) }; }
  for (const k in RAIL) { const ln = RAIL[k], T = TRACK[k]; if (!T) continue; const la = new Float64Array(T.n), lo = new Float64Array(T.n); let vi = 0;
    for (let i = 0; i < T.n; i++) { const s = i * T.step; while (vi < ln.km.length - 2 && ln.km[vi + 1] < s) vi++; const a = ln.xy[vi], b = ln.xy[vi + 1], u = Math.min(1, Math.max(0, (s - ln.km[vi]) / ((ln.km[vi + 1] - ln.km[vi]) || 1)));
      lo[i] = a[0] + (b[0] - a[0]) * u; la[i] = a[1] + (b[1] - a[1]) * u;
      const [px, py] = mercPx(la[i], lo[i]); for (const [z, M] of [[15, BUCKET15], [13, BUCKET13]]) { const sh = 2 ** (z - 12) / 256, key = Math.floor(px * sh) + ',' + Math.floor(py * sh); let L = M.get(key); if (!L) M.set(key, L = new Map()); let A = L.get(k); if (!A) L.set(k, A = []); A.push(i); } }
    SAMP[k] = { la, lo }; } }
// ---------- real station buildings, platforms and canopies (OSM, prepared offline) ----------
const STF = new Map(), STP = new Map(), OSMST = new Set();
const stReady = fetch('stations3d.json').then(r => r.json()).then(j => { for (const n of j.osm) OSMST.add(n);
  for (const f of j.f) { let la = 0, lo = 0, a0 = 90, a1 = -90, o0 = 180, o1 = -180; const R = f.r; for (const p of R) { la += p[0]; lo += p[1]; a0 = Math.min(a0, p[0]); a1 = Math.max(a1, p[0]); o0 = Math.min(o0, p[1]); o1 = Math.max(o1, p[1]); }
    f.c = [la / R.length, lo / R.length]; const [px, py] = mercPx(f.c[0], f.c[1]), key = Math.floor(px / 32) + ',' + Math.floor(py / 32); if (!STF.has(key)) STF.set(key, []); STF.get(key).push(f);
    const [x0, y1] = mercPx(a0, o0), [x1, y0] = mercPx(a1, o1); for (let x = Math.floor(x0 / 32); x <= Math.floor(x1 / 32); x++) for (let y = Math.floor(y0 / 32); y <= Math.floor(y1 / 32); y++) { const k = x + ',' + y; if (!STP.has(k)) STP.set(k, []); STP.get(k).push(f); } } }).catch(() => { });
const inPoly = (la, lo, R) => { let c = false; for (let i = 0, j = R.length - 1; i < R.length; j = i++) { const a = R[i], b = R[j]; if ((a[0] > la) !== (b[0] > la) && lo < (b[1] - a[1]) * (la - a[0]) / (b[0] - a[0]) + a[1]) c = !c; } return c; };
const hexC = (s, d) => { if (!s) return d; const N = { white: '#eeeeee', grey: '#9a9a9a', gray: '#9a9a9a', silver: '#c0c4c8', black: '#333333', brown: '#8a6a4a', beige: '#d8cdb5', red: '#b84a40', blue: '#5c7aa8', green: '#6c8a64', yellow: '#d8c070', orange: '#c88a50' }; s = N[s.toLowerCase()] || s;
  const m = /^#?([0-9a-f]{6}|[0-9a-f]{3})$/i.exec(s); if (!m) return d; let h = m[1]; if (h.length === 3) h = h.split('').map(c => c + c).join(''); return [0, 2, 4].map(i => parseInt(h.substr(i, 2), 16) / 255); };
function extrude(G, W, y0, y1, wc, tc, bands, bottom) { // W: closed ring of [x,z]
  for (let i = 0; i < W.length - 1; i++) { const a = W[i], b = W[i + 1];
    if (bands) { const fh = (y1 - y0) / bands; for (let f = 0; f < bands; f++) { const ya = y0 + f * fh, ym = ya + fh * .5, yb = ya + fh;
        G.quad([a[0], ya, a[1]], [b[0], ya, b[1]], [b[0], ym, b[1]], [a[0], ym, a[1]], wc); G.quad([a[0], ym, a[1]], [b[0], ym, b[1]], [b[0], yb, b[1]], [a[0], yb, a[1]], [.36, .45, .53]); } }
    else G.quad([a[0], y0, a[1]], [b[0], y0, b[1]], [b[0], y1, b[1]], [a[0], y1, a[1]], wc); }
  let ar = 0; for (let i = 0; i < W.length - 1; i++) ar += W[i][0] * W[i + 1][1] - W[i + 1][0] * W[i][1];
  const pts = W.slice(0, -1), tri = earcut(pts); for (const [yy, up] of bottom ? [[y1, 1], [y0, 0]] : [[y1, 1]]) { const s0 = G.p.length / 3; for (const p of pts) { G.p.push(p[0], yy, p[1]); G.c.push(...(up ? tc : wc.map(v => v * .7))); }
    for (let i = 0; i < tri.length; i += 3) if (up) G.i.push(s0 + tri[i], s0 + tri[i + 2], s0 + tri[i + 1]); else G.i.push(s0 + tri[i], s0 + tri[i + 1], s0 + tri[i + 2]); } }
// ---------- chunk builder ----------
async function buildChunk(m) {
  const { z, x, y, o } = m, near = z === 15, KX = m.kx, TW = (lat, lon) => [(lon - o.lon) * KX, -(lat - o.lat) * ky];
  const span = 2 ** (12 - z) * 256, step = near ? span / 32 : span / 32, X0 = x * span, Y0 = y * span; // z12 pixels
  await ensureDem(Math.floor(X0) - 1, Math.floor(Y0) - 1, Math.ceil(X0 + span) + 1, Math.ceil(Y0 + span) + 1);
  const photoP = photo(z, x, y, true), vtP = near ? vtile(x >> 1, y >> 1) : null;
  if (near) await stReady;
  // terrain grid 33x33 at DEM pixels (+ skirt)
  const G = 33, pos = new Float32Array(G * G * 3 + 4 * G * 3), uv = new Float32Array(G * G * 2 + 4 * G * 2), hs = new Float32Array(G * G);
  for (let j = 0; j < G; j++) for (let i = 0; i < G; i++) { const X = Math.round(X0 + i * step), Y = Math.round(Y0 + j * step); let h = hPix(X, Y); h = h > -.8 ? Math.max(h, .3) : Math.min(h, -3); const [la, lo] = pxLL(X, Y), [wx, wz] = TW(la, lo), k = j * G + i;
    pos.set([wx, h, wz], k * 3); uv.set([i / 32, j / 32], k * 2); hs[k] = h; }
  const idx = []; for (let j = 0; j < G - 1; j++) for (let i = 0; i < G - 1; i++) { const a = j * G + i; idx.push(a, a + G, a + 1, a + 1, a + G, a + G + 1); }
  const skirtD = near ? 12 : 40; let sk = G * G; const edges = [[...Array(G).keys()].map(i => i), [...Array(G).keys()].map(i => (G - 1) * G + i), [...Array(G).keys()].map(j => j * G), [...Array(G).keys()].map(j => j * G + G - 1)];
  for (const e of edges) { const s0 = sk; for (const v of e) { pos.set([pos[v * 3], pos[v * 3 + 1] - skirtD, pos[v * 3 + 2]], sk * 3); uv.set([uv[v * 2], uv[v * 2 + 1]], sk * 2); sk++; } for (let q = 0; q < G - 1; q++) { const a = e[q], b = e[q + 1], c = s0 + q, d = s0 + q + 1; idx.push(a, c, b, b, c, d, a, b, c, b, d, c); } }
  const nor = new Float32Array(pos.length); for (let j = 0; j < G; j++) for (let i = 0; i < G; i++) { const k = j * G + i, l = hs[j * G + Math.max(0, i - 1)], r = hs[j * G + Math.min(G - 1, i + 1)], u = hs[Math.max(0, j - 1) * G + i], d = hs[Math.min(G - 1, j + 1) * G + i];
    const dx = Math.hypot(pos[(j * G + Math.min(G - 1, i + 1)) * 3] - pos[(j * G + Math.max(0, i - 1)) * 3], 1), dz = Math.hypot(pos[(Math.min(G - 1, j + 1) * G + i) * 3 + 2] - pos[(Math.max(0, j - 1) * G + i) * 3 + 2], 1), nx = -(r - l) / dx, nz = -(d - u) / dz, L = Math.hypot(nx, 1, nz); nor.set([nx / L, 1 / L, nz / L], k * 3); }
  for (let v = G * G; v < sk; v++) nor.set([0, 1, 0], v * 3);
  const res = { id: m.id, key: m.key, z, terrain: { p: pos, n: nor, uv, i: new Uint32Array(idx) }, layers: [], inst: {}, portals: [], signs: [] };
  // rail structures in this chunk
  const deck = new Geo(), wall = new Geo(), bed = new Geo(), rail = new Geo(), stg = new Geo(), piers = [], poles = [], cols = [];
  const L15 = (near ? BUCKET15 : BUCKET13).get(x + ',' + y); const occ = new Set(), cell = 15, mark = (wx, wz, r) => { for (let a = -r; a <= r; a++) for (let b = -r; b <= r; b++) occ.add((Math.floor(wx / cell) + a) + ',' + (Math.floor(wz / cell) + b)); };
  if (L15) for (const [k, list] of L15) { const T = TRACK[k], S = SAMP[k], mini = RAIL[k].mini, DW = mini ? 2.6 : 6.2; const lo = Math.max(0, list[0] - 1), hi = Math.min(T.n - 1, list[list.length - 1] + 1);
    const stIn = new Set(); for (const s of STATIONS) if (s[0] === k && s[2] + s[3] >= lo && s[2] - s[3] <= hi) for (let q = s[2] - s[3]; q <= s[2] + s[3]; q++) stIn.add(q);
    const P = i => { const [wx, wz] = TW(S.la[i], S.lo[i]), a = Math.max(0, i - 1), b = Math.min(T.n - 1, i + 1), [ax, az] = TW(S.la[a], S.lo[a]), [bx, bz] = TW(S.la[b], S.lo[b]), dx = bx - ax, dz = bz - az, L = Math.hypot(dx, dz) || 1; return [wx, T.z[i] / 10, wz, -dz / L, dx / L, Math.atan2(dz, dx)]; };
    const base = mini ? 0 : 2.3, offsAt = (i, full) => { const r = stInfl(k, i); if (!r && !full) return { o: mini ? [0] : [2.3, -2.3], b: 0 }; const [q, b] = r || [[0, 0, 0, base, base, base, base, 0], 0], f = T => base + (T - base) * b;
      return { o: mini ? [f(q[3]), -f(q[4])] : [f(q[3]), f(q[5]), -f(q[4]), -f(q[6])], b }; };
    for (let i = lo; i < hi; i++) { if (T.t[i] === 2 && T.t[i + 1] === 2) continue; const A = P(i), B = P(i + 1), full = !!(stInfl(k, i) || stInfl(k, i + 1)), OA = offsAt(i, full), OB = offsAt(i + 1, full), DWa = Math.max(DW, ...OA.o.map(v => Math.abs(v) + 2)), DWb = Math.max(DW, ...OB.o.map(v => Math.abs(v) + 2)); if (!near && (i % 2)) { }
      const off = (q, w, y) => [q[0] + q[3] * w, q[1] + y, q[2] + q[4] * w];
      const dc = [.76, .77, .78];
      deck.quad(off(A, DWa, 0), off(B, DWb, 0), off(B, -DWb, 0), off(A, -DWa, 0), dc);
      if (near) { for (const sd of [1, -1]) deck.quad(off(A, DWa * sd, 0), off(B, DWb * sd, 0), off(B, DWb * sd, -2.4), off(A, DWa * sd, -2.4), [.7, .71, .72]);
        if (!mini && !stIn.has(i) && OA.b === 0 && OB.b === 0) for (const sd of [1, -1]) wall.quad(off(A, 6 * sd, 0), off(B, 6 * sd, 0), off(B, 6 * sd, 1.8), off(A, 6 * sd, 1.8), [.85, .86, .87]);
        for (let ti = 0; ti < Math.min(OA.o.length, OB.o.length); ti++) { const wa = OA.o[ti], wb = OB.o[ti], offB = (q, w, y) => q === A ? off(A, wa + w, y) : off(B, wb + w, y); { const w0 = 0, off = offB; bed.quad(off(A, w0 + 1.3, .2), off(B, w0 + 1.3, .2), off(B, w0 - 1.3, .2), off(A, w0 - 1.3, .2), [.55, .56, .57]);
          for (const sd of [1, -1]) bed.quad(off(A, w0 + 1.3 * sd, 0), off(B, w0 + 1.3 * sd, 0), off(B, w0 + 1.3 * sd, .2), off(A, w0 + 1.3 * sd, .2), [.48, .49, .5]);
          for (const rw of [.7175, -.7175]) { const c = w0 + rw; rail.quad(off(A, c + .036, .34), off(B, c + .036, .34), off(B, c - .036, .34), off(A, c - .036, .34), [.78, .79, .8]);
            for (const sd of [1, -1]) rail.quad(off(A, c + .036 * sd, .2), off(B, c + .036 * sd, .2), off(B, c + .036 * sd, .34), off(A, c + .036 * sd, .34), [.32, .27, .23]); } } }
        if (i % 2 === 0) { const g = hLL(S.la[i], S.lo[i]); if ((T.t[i] === 1 || T.t[i] === 3)) piers.push([A[0], A[1] - 2.4, A[2], A[5], Math.max(1, A[1] - 2.4 - Math.max(-30, g - 1))]);
          const po = stIn.has(i) ? (mini ? 8 : 12.2) : DW + .4; for (const sd of mini ? [1] : [1, -1]) poles.push([A[0] + A[3] * po * sd, A[1], A[2] + A[4] * po * sd, A[5], sd]); }
        mark(A[0], A[2], 1); }
      if (T.t[i] !== 2 && T.t[i + 1] === 2) res.portals.push([B[0], B[1], B[2], B[5]]); if (T.t[i] === 2 && T.t[i + 1] !== 2) res.portals.push([A[0], A[1], A[2], A[5] + Math.PI]); }
    // stations centred in this chunk
    if (near) for (const s of STATIONS) { if (s[0] !== k || s[2] < list[0] || s[2] > list[list.length - 1]) continue; const pts = []; for (let q = Math.max(0, s[2] - s[3]); q <= Math.min(T.n - 1, s[2] + s[3]); q++) pts.push(P(q));
      const off = (q, w, yy) => [q[0] + q[3] * w, q[1] + yy, q[2] + q[4] * w];
      const strip = (w0, w1, y0, y1, col) => { for (let q = 0; q < pts.length - 1; q++) { const A = pts[q], B = pts[q + 1]; stg.quad(off(A, w0, y1), off(B, w0, y1), off(B, w1, y1), off(A, w1, y1), col); stg.quad(off(A, w0, y0), off(B, w0, y0), off(B, w0, y1), off(A, w0, y1), col); stg.quad(off(A, w1, y1), off(B, w1, y1), off(B, w1, y0), off(A, w1, y0), col); } };
      const osm = OSMST.has(s[1]);
      for (const sd of mini ? [1] : [1, -1]) { const p0 = mini ? 2.9 : 4.0, p1 = mini ? 7.5 : 10.8, ph = mini ? .9 : 1.1;
        if (!mini) strip(6.2 * sd, 11.6 * sd, -2.4, 0, [.76, .77, .78]); if (osm) continue;
        strip(p0 * sd, p1 * sd, 0, ph, [.80, .80, .79]); strip((p0 + .5) * sd, (p0 + .85) * sd, 0, ph + .03, [.93, .78, .15]); strip((p0 + .2) * sd, (p1 + .3) * sd, 5.0, 5.35, [.62, .66, .70]);
        if (!mini) strip(11.5 * sd, 11.8 * sd, 0, 2.6, [.86, .9, .93]);
        for (let q = 0; q < pts.length; q++) { const A = pts[q]; cols.push([A[0] + A[3] * (p0 + p1) / 2 * sd, A[1] + ph, A[2] + A[4] * (p0 + p1) / 2 * sd]); } }
      const c = pts[pts.length >> 1], g = Math.max(0, hLL(S.la[s[2]], S.lo[s[2]])), hh = c[1] - g - 2.6;
      res.signs.push([s[1], c[0], c[1] + 10, c[2]]);
      if (!osm) (res.inst.station = res.inst.station || []).push(hh > 6 && !mini ? [c[0], g + hh / 2, c[2], c[5], mini ? 30 : 90, hh, mini ? 14 : 30] : [c[0] + c[3] * (mini ? 16 : 30), g + 4.5, c[2] + c[4] * (mini ? 16 : 30), c[5], mini ? 30 : 90, 9, mini ? 14 : 30]); } }
  if (near) { const SF = STF.get(x + ',' + y); if (SF) for (const f of SF) { const W = f.r.map(p => TW(p[0], p[1])), base = Math.max(0, hLL(f.c[0], f.c[1]));
      if (f.k === 'p') { const y0 = f.a ? f.y0 : base + f.y0, y1 = f.a ? f.y1 : base + f.y1; extrude(stg, W, y0, y1, [.62, .62, .6], [.74, .74, .72], 0, 0); }
      else if (f.k === 'r') { const y0 = f.a ? f.y0 : base + f.y0, y1 = f.a ? f.y1 : base + f.y1, cb = f.a ? f.c : base, rc = hexC(f.rc || f.col, [.6, .64, .68]); extrude(stg, W, y0, y1, rc.map(v => v * .85), rc, 0, 1);
        const n = W.length - 1, st = Math.max(1, Math.floor(n / 14)); for (let i = 0; i < n; i += st) (res.inst.rcol = res.inst.rcol || []).push([W[i][0], cb, W[i][1], y0 - cb]); }
      else { let y0 = base + f.y0, y1 = base + f.y1; if (f.over && f.over > y0) { y0 = f.over; y1 = Math.max(y1, y0 + 4); }
        const wc = hexC(f.col, [.84, .83, .80]); extrude(stg, W, y0, y1, wc, hexC(f.rc, [.55, .57, .6]), Math.min(40, Math.max(1, Math.round((y1 - y0) / 4.2))), y0 > base + 1); } } }
  for (const [g, kind] of [[deck, 'deck'], [wall, 'wall'], [bed, 'bed'], [rail, 'rail'], [stg, 'station']]) if (g.i.length) res.layers.push({ kind, ...g.out() });
  res.inst.piers = piers; res.inst.poles = poles; res.inst.cols = cols;
  // OSM buildings and roads (near chunks)
  const ph = await photoP;
  if (near) { const V = await vtP; if (V) { const [la0, lo0] = tileLL(x, y, 15), [la1, lo1] = tileLL(x + 1, y + 1, 15), inC = (la, lo) => la <= la0 && la > la1 && lo >= lo0 && lo < lo1;
      const bg = new Geo(), rg = new Geo();
      const SP = STP.get(x + ',' + y) || [];
      for (const b of V.B) { if (!inC(b.c[0], b.c[1])) continue; if (SP.some(f => inPoly(b.c[0], b.c[1], f.r))) continue; const [cx0, cz0] = TW(b.c[0], b.c[1]); if (occ.has(Math.floor(cx0 / cell) + ',' + Math.floor(cz0 / cell)) && b.h < 40) continue; const base = hLL(b.c[0], b.c[1]) - .5; if (base < -1) continue;
        const sh = .78 + ((Math.abs(cx0 * 7 + cz0 * 13) | 0) % 17) / 80, y0 = base + b.mh, y1 = base + b.h, W = b.ring.map(p => TW(p[0], p[1]));
        for (let i = 0; i < W.length - 1; i++) { const a = W[i], q = W[i + 1]; bg.quad([a[0], y0, a[1]], [q[0], y0, q[1]], [q[0], y1, q[1]], [a[0], y1, a[1]], [sh * .88, sh * .87, sh * .85]); }
        const pts = W.slice(0, -1), tri = earcut(pts), s0 = bg.p.length / 3; for (const p of pts) { bg.p.push(p[0], y1, p[1]); bg.c.push(sh, sh * .99, sh * .96); } for (let i = 0; i < tri.length; i += 3) bg.i.push(s0 + tri[i], s0 + tri[i + 2], s0 + tri[i + 1]);
        mark(cx0, cz0, 0); }
      for (const r of V.Rd) { const P2 = r.pts.map(p => [...TW(p[0], p[1]), p]); for (let i = 0; i < P2.length - 1; i++) { const [ax, az, pa] = P2[i], [bx, bz, pb] = P2[i + 1]; if (!inC((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2)) continue;
          const L = Math.hypot(bx - ax, bz - az) || 1, nx = -(bz - az) / L * r.w / 2, nz = (bx - ax) / L * r.w / 2, n = Math.max(1, Math.ceil(L / 40)), c = .3 + .02 * (10 - r.w);
          for (let s = 0; s < n; s++) { const u0 = s / n, u1 = (s + 1) / n, x0 = ax + (bx - ax) * u0, z0 = az + (bz - az) * u0, x1 = ax + (bx - ax) * u1, z1 = az + (bz - az) * u1, la_0 = pa[0] + (pb[0] - pa[0]) * u0, lo_0 = pa[1] + (pb[1] - pa[1]) * u0, la_1 = pa[0] + (pb[0] - pa[0]) * u1, lo_1 = pa[1] + (pb[1] - pa[1]) * u1;
            const y0 = Math.max(.3, hLL(la_0, lo_0)) + (r.br ? 1.5 : .45), y1 = Math.max(.3, hLL(la_1, lo_1)) + (r.br ? 1.5 : .45);
            rg.quad([x0 + nx, y0, z0 + nz], [x1 + nx, y1, z1 + nz], [x1 - nx, y1, z1 - nz], [x0 - nx, y0, z0 - nz], [c, c, c * 1.01]); mark(x0, z0, 0); } } }
      if (bg.i.length) res.layers.push({ kind: 'bld', ...bg.out() }); if (rg.i.length) res.layers.push({ kind: 'road', ...rg.out() }); }
    // trees where the aerial photo is forest-green
    const tr = []; let sd = (x * 73856093 ^ y * 19349663) & 0x7fffffff || 1; const rnd = () => { sd = (sd * 16807) % 2147483647; return (sd & 0xffffff) / 0xffffff; };
    for (let n = 0; n < 2200 && tr.length < 420; n++) { const fi = rnd() * 32, fj = rnd() * 32, i0 = Math.floor(fi), j0 = Math.floor(fj), k = j0 * G + i0, wx = pos[k * 3] + (pos[(k + 1) * 3] - pos[k * 3]) * (fi - i0), wz = pos[k * 3 + 2] + (pos[(k + G) * 3 + 2] - pos[k * 3 + 2]) * (fj - j0);
      if (occ.has(Math.floor(wx / cell) + ',' + Math.floor(wz / cell))) continue; const h = hs[k]; if (h < 1) continue; let green = h > 150 && !ph;
      if (ph) { const u = Math.floor(fi / 32 * ph.S), v = Math.floor(fj / 32 * ph.S), q = (v * ph.S + u) * 4, r = ph.data[q], g = ph.data[q + 1], b = ph.data[q + 2]; green = g > r * 1.04 && g >= b * .95 && r + g + b < 330; }
      if (green) tr.push([wx, h - .8, wz, .6 + rnd() * .8, rnd() * 6, .28 + rnd() * .07, rnd()]); }
    res.inst.trees = tr; }
  if (ph) res.photo = ph.bitmap;
  return res;
}
const queue = []; let busy = 0;
self.onmessage = async e => { const m = e.data;
  if (m.type === 'init') { initRail(m); return; }
  if (m.type === 'chunk') { queue.push(m); pump(); }
  if (m.type === 'cancel') { const i = queue.findIndex(q => q.key === m.key); if (i >= 0) queue.splice(i, 1); }
  if (m.type === 'prio') { queue.sort((a, b) => (m.order[a.key] ?? 1e9) - (m.order[b.key] ?? 1e9)); } };
async function pump() { while (busy < 6 && queue.length) { const m = queue.shift(); busy++; buildChunk(m).then(r => { const tr = [r.terrain.p.buffer, r.terrain.n.buffer, r.terrain.uv.buffer, r.terrain.i.buffer]; for (const l of r.layers) tr.push(l.p.buffer, l.n.buffer, l.c.buffer, l.i.buffer); if (r.photo) tr.push(r.photo); self.postMessage(r, tr); })
    .catch(err => self.postMessage({ id: m.id, key: m.key, err: String(err) })).finally(() => { busy--; pump(); }); } }
