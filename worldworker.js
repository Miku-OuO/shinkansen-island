// Streaming world worker: builds one map chunk at a time (terrain, aerial photo, buildings,
// roads, trees, rail structures, stations) entirely off the main thread.
import { VectorTile } from 'https://cdn.jsdelivr.net/npm/@mapbox/vector-tile@2.0.3/+esm';
import Pbf from 'https://cdn.jsdelivr.net/npm/pbf@4.0.1/+esm';
import { wetIn } from './wet.js?v=1';
import { setBed, bedAt } from './bed.js?v=1';
import { Side, trussOn } from './lineside.js?v=1';
const R2 = Math.PI / 180, ky = 110574, N12 = 4096 * 256;
// On a phone that changes cells or comes back from the background a download can hang for minutes without ever failing. Six of those took all the places
// in the queue and no ground came any more. So every download has an end by time, and what belongs to the site itself is asked for up to three times.
const F0 = self.fetch.bind(self), once = (u, ms) => { const a = new AbortController(); setTimeout(() => a.abort(), ms); return F0(u, { signal: a.signal }); };
self.fetch = async u => { const own = !/^https?:/.test(String(u)); for (let i = 0; ; i++) try { return await once(u, own ? 15000 : 9000); } catch (e) { if (!own || i >= 2) throw e; } };
const lost = e => e !== 0; // a tile that does not exist is an answer, a line that broke is not: that one is asked for again later
let RAIL = null, TRACK = null, STATIONS = [], BUCKET15 = new Map(), BUCKET13 = new Map(), SAMP = {};
// ---------- DEM (bundled z12, fallback AWS; Tokyo area is GSI bare ground, see tools/gsi_dem.py) ----------
const DEM = new Map();
const bmp = async u => { const r = await fetch(u); if (!r.ok) throw 0; return createImageBitmap(await r.blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }); };
const pix = bm => { const c = new OffscreenCanvas(bm.width, bm.height), g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(bm, 0, 0); return g.getImageData(0, 0, bm.width, bm.height).data; };
function demTile(x, y) { const k = x + '_' + y; if (!DEM.has(k)) DEM.set(k, (async () => {
  try { const p = pix(await bmp(`dem12/${k}.png`)), a = new Float32Array(65536); for (let i = 0; i < 65536; i++) a[i] = p[i * 4] * 256 + p[i * 4 + 1] - 200 + p[i * 4 + 2] / 256; return a; } catch (e) { if (lost(e)) { DEM.delete(k); throw e; } }
  try { const p = pix(await bmp(`https://s3.amazonaws.com/elevation-tiles-prod/terrarium/12/${x}/${y}.png`)), a = new Float32Array(65536); for (let i = 0; i < 65536; i++) a[i] = p[i * 4] * 256 + p[i * 4 + 1] + p[i * 4 + 2] / 256 - 32768; return a; } catch (e) { }
  return null; })()); return DEM.get(k); }
const DEMS = new Map(); // resolved
async function ensureDem(px0, py0, px1, py1) { const jobs = []; for (let x = px0 >> 8; x <= px1 >> 8; x++) for (let y = py0 >> 8; y <= py1 >> 8; y++) { const k = x + '_' + y; if (!DEMS.has(k)) jobs.push(demTile(x, y).then(a => DEMS.set(k, a))); } await Promise.all(jobs); }
const hPix = (X, Y) => { const a = DEMS.get((X >> 8) + '_' + (Y >> 8)); return a ? a[(Y & 255) * 256 + (X & 255)] : 0; };
const hPixF = (X, Y) => { const x0 = Math.floor(X), y0 = Math.floor(Y), fx = X - x0, fy = Y - y0; if (!fx && !fy) return hPix(x0, y0);
  return hPix(x0, y0) * (1 - fx) * (1 - fy) + hPix(x0 + 1, y0) * fx * (1 - fy) + hPix(x0, y0 + 1) * (1 - fx) * fy + hPix(x0 + 1, y0 + 1) * fx * fy; };
const mercPx = (lat, lon) => { const r = lat * R2; return [(lon + 180) / 360 * N12, (1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2 * N12]; };
const pxLL = (X, Y) => [Math.atan(Math.sinh(Math.PI * (1 - 2 * Y / N12))) / R2, X / N12 * 360 - 180];
function hLL(lat, lon) { const [px, py] = mercPx(lat, lon), x0 = Math.floor(px), y0 = Math.floor(py), fx = px - x0, fy = py - y0;
  return hPix(x0, y0) * (1 - fx) * (1 - fy) + hPix(x0 + 1, y0) * fx * (1 - fy) + hPix(x0, y0 + 1) * (1 - fx) * fy + hPix(x0 + 1, y0 + 1) * fx * fy; }
// ---------- photos ----------
async function photo(z, x, y, sub, m) { // sub=1 -> compose 2x2 tiles of zoom z+1 into 512px
  const n = sub ? 2 : 1, S = 256 * n, c = new OffscreenCanvas(S, S), g = c.getContext('2d', { willReadFrequently: true }); let ok = 0;
  await Promise.all([...Array(n * n).keys()].map(async i => { const dx = i % n, dy = (i / n) | 0, zz = z + (sub ? 1 : 0), tx = x * n + dx, ty = y * n + dy;
    try { const b = await bmp(`https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/${zz}/${tx}/${ty}.jpg`); g.drawImage(b, dx * 256, dy * 256); ok++; } catch (e) { if (lost(e) && m) m.part = 1; const q = 2 ** (12 - zz) * 256; g.fillStyle = hPix(Math.floor((tx + .5) * q), Math.floor((ty + .5) * q)) < -.8 ? '#1f4358' : '#6f8460'; /* out at sea there is no photo: the bed under the water sheet is dark, not green */ g.fillRect(dx * 256, dy * 256, 256, 256); } }));
  if (!ok) return null; const data = g.getImageData(0, 0, S, S).data; return { bitmap: c.transferToImageBitmap(), data, S };
}
// ---------- OSM vector tiles (z14) ----------
let VURL = null; const VT = new Map();
async function vurl() { if (!VURL) VURL = (await (await fetch('https://tiles.openfreemap.org/planet')).json()).tiles[0]; return VURL; }
const tileLL = (x, y, z) => { const n = 2 ** z; return [Math.atan(Math.sinh(Math.PI * (1 - 2 * y / n))) / R2, x / n * 360 - 180]; };
function vtile(x, y) { const k = x + '/' + y; if (!VT.has(k)) VT.set(k, (async () => {
  try { const r = await fetch((await vurl()).replace('{z}', 14).replace('{x}', x).replace('{y}', y)); if (!r.ok) return null; const t = new VectorTile(new Pbf(new Uint8Array(await r.arrayBuffer()))), ll = p => tileLL(x + p.x / 4096, y + p.y / 4096, 14);
    const B = [], Rd = []; const bl = t.layers.building; let far = 0; // how far past its edge the tile's buildings are kept
    if (bl) for (let f = 0; f < bl.length; f++) { const ft = bl.feature(f); if (ft.type === 3) for (const r of ft.loadGeometry()) for (const p of r) far = Math.max(far, -p.x, -p.y, p.x - 4096, p.y - 4096); }
    const add = (r, h, mh) => { const [q, key] = far > 4 ? atEdge(r, far) : [r]; if (q.length < 4) return; const b = mkB(q.map(ll), h, mh); if (key) b.hc = ll(key); B.push(b); };
    if (bl) for (let f = 0; f < bl.length; f++) { const ft = bl.feature(f); if (ft.type !== 3) continue; const h = Math.max(3, +ft.properties.render_height || 7), mh = +ft.properties.render_min_height || 0; let outer = null;
      for (const r of ft.loadGeometry()) { let a = 0; for (let i = 0; i < r.length - 1; i++) a += r[i].x * r[i + 1].y - r[i + 1].x * r[i].y; if (a > 0) { if (outer) add(outer, h, mh); outer = r; } } if (outer) add(outer, h, mh); }
    const tl = t.layers.transportation; const RW = { motorway: 10, trunk: 8, primary: 7, secondary: 6, tertiary: 5, minor: 3.6, service: 2.6 };
    if (tl) for (let f = 0; f < tl.length; f++) { const ft = tl.feature(f); if (ft.type !== 2) continue; const w = RW[ft.properties.class]; if (!w || ft.properties.brunnel === 'tunnel') continue; for (const l of ft.loadGeometry()) Rd.push({ w, br: ft.properties.brunnel === 'bridge', pts: l.map(ll) }); }
    const poly = (n, f) => { const L = t.layers[n], O = []; if (L) for (let i = 0; i < L.length; i++) { const ft = L.feature(i); if (ft.type === f[0] && f[1](ft.properties)) O.push(...ft.loadGeometry().map(r => r.map(ll))); } return O; };
    const Wd = poly('landcover', [3, q => q.class === 'wood']), Wa = poly('water', [3, q => q.class !== 'ocean']), Ww = poly('waterway', [2, q => q.brunnel !== 'tunnel']);
    return { B, Rd, Wd, Wa, Ww }; } catch (e) { VT.delete(k); return { lost: 1 }; } })()); if (VT.size > 80) VT.delete(VT.keys().next().value); return VT.get(k); }
// A long building over the edge of a tile comes in two pieces, one in either tile, that overlap. Each is cut at the edge itself, so that they meet and
// no wall stands twice; key: a place on the cut, the same in both, so that both choose the same kind and colour. r: closed ring in the tile's units
function atEdge(r, far) { let key = null; for (const [k, side] of [['x', -1], ['x', 1], ['y', -1], ['y', 1]]) { const o = k === 'x' ? 'y' : 'x', lim = side < 0 ? 0 : 4096, over = p => (p[k] - lim) * side, n = r.length - 1; let cut = false; for (let i = 0; i < n; i++) if (over(r[i]) > far - 1.5 && over(r[i + 1]) > far - 1.5) cut = true; if (!cut) continue;
    const q = [], at = []; for (let i = 0; i < n; i++) { const a = r[i], b = r[i + 1], u = over(a), v = over(b); if (u <= 0) q.push(a); if ((u < 0 && v > 0) || (u > 0 && v < 0)) { const c = { [k]: lim, [o]: a[o] + (b[o] - a[o]) * u / (u - v) }; q.push(c); at.push(c[o]); } }
    if (q.length < 3) return [[]]; q.push(q[0]); r = q; if (at.length) key = { [k]: lim, [o]: Math.round((Math.min(...at) + Math.max(...at)) / 16) * 8 }; } return [r, key]; }
function mkB(ring, h, mh) { let la = 0, lo = 0; for (const p of ring) { la += p[0]; lo += p[1]; } return { ring, h, mh, c: [la / ring.length, lo / ring.length] }; }
// ---------- geometry helpers ----------
class Geo { constructor() { this.p = []; this.c = []; this.i = []; this.u = []; } quadU(a, b, c, d, col, uv) { this.u.push(...uv); this.quad(a, b, c, d, col); } quad(a, b, c, d, col) { const s = this.p.length / 3; this.p.push(...a, ...b, ...c, ...d); for (let k = 0; k < 4; k++) this.c.push(...col); this.i.push(s, s + 2, s + 1, s, s + 3, s + 2); }
  out(q) { // q: a building layer, sent as bytes where floats are not needed (about 40% less to hold and draw)
    const p = new Float32Array(this.p), i = new Uint32Array(this.i), n = new Float32Array(p.length);
    for (let k = 0; k < i.length; k += 3) { const a = i[k] * 3, b = i[k + 1] * 3, c = i[k + 2] * 3, ux = p[b] - p[a], uy = p[b + 1] - p[a + 1], uz = p[b + 2] - p[a + 2], vx = p[c] - p[a], vy = p[c + 1] - p[a + 1], vz = p[c + 2] - p[a + 2], nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
      for (const q of [a, b, c]) { n[q] += nx; n[q + 1] += ny; n[q + 2] += nz; } }
    for (let k = 0; k < n.length; k += 3) { const l = Math.hypot(n[k], n[k + 1], n[k + 2]) || 1; n[k] /= l; n[k + 1] /= l; n[k + 2] /= l; }
    let x0 = 1e9, y0 = 1e9, z0 = 1e9, x1 = -1e9, y1 = -1e9, z1 = -1e9; for (let k = 0; k < p.length; k += 3) { const x = p[k], y = p[k + 1], z = p[k + 2]; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; if (z < z0) z0 = z; if (z > z1) z1 = z; }
    const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, cz = (z0 + z1) / 2; let r2 = 0; for (let k = 0; k < p.length; k += 3) r2 = Math.max(r2, (p[k] - cx) ** 2 + (p[k + 1] - cy) ** 2 + (p[k + 2] - cz) ** 2);
    const r = { p, n, c: new Float32Array(this.c), i, bb: [x0, y0, z0, x1, y1, z1], bs: [cx, cy, cz, Math.sqrt(r2)] }; /* the size is worked out here, not on the main thread */ if (this.u.length) r.uv = new Float32Array(this.u);
    if (q) { const nq = new Int8Array(n.length), cq = new Uint8Array(this.c.length); for (let k = 0; k < n.length; k++) nq[k] = Math.round(n[k] * 127); for (let k = 0; k < cq.length; k++) cq[k] = Math.max(0, Math.min(255, Math.round(this.c[k] * 255)));
      r.n = nq; r.c = cq; if (p.length / 3 < 65536) r.i = Uint16Array.from(i); }
    return r; } }
// several layers in one: lay says which picture each corner uses, grp where each picture's triangles are (for browsers without WebGL 2)
function joined(list, q) { const G = new Geo(), lay = [], grp = []; list.forEach((g, t) => { if (!g.i.length) return; const o = G.p.length / 3; grp.push([t, G.i.length, g.i.length]); for (const k of ['p', 'c', 'u']) { const a = k === 'u' && g.noUV ? Array(g.p.length / 3 * 2).fill(0) : g[k], b = G[k]; for (let i = 0; i < a.length; i++) b.push(a[i]); } for (let i = 0; i < g.i.length; i++) G.i.push(g.i[i] + o); for (let i = g.p.length / 3; i > 0; i--) lay.push(t); });
  if (!G.i.length) return null; return { ...G.out(q), lay: Uint8Array.from(lay), grp }; }
function earcut(pts) { const ring = pts.map((_, i) => i); let area = 0; for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length]; area += a[0] * b[1] - b[0] * a[1]; } if (area < 0) ring.reverse();
  const cr = (a, b, c) => (pts[b][0] - pts[a][0]) * (pts[c][1] - pts[a][1]) - (pts[b][1] - pts[a][1]) * (pts[c][0] - pts[a][0]), out = []; let g = 0;
  while (ring.length > 3 && g++ < 6000) { let cut = false; for (let i = 0; i < ring.length; i++) { const a = ring[(i + ring.length - 1) % ring.length], b = ring[i], c = ring[(i + 1) % ring.length]; if (cr(a, b, c) <= 0) continue; let ok = true;
      for (const p of ring) { if (p === a || p === b || p === c) continue; if (cr(a, b, p) >= 0 && cr(b, c, p) >= 0 && cr(c, a, p) >= 0) { ok = false; break; } } if (ok) { out.push(a, b, c); ring.splice(i, 1); cut = true; break; } } if (cut) continue;
    // stuck (a corner twice in one place, or lying on another edge: platforms pulled to a curving track have them): the flattest corner goes, with
    // its triangle when it is a real one, so the surface never stays open from here on
    let f = -1, fa = 1e18; for (let i = 0; i < ring.length; i++) { const a = ring[(i + ring.length - 1) % ring.length], b = ring[i], c = ring[(i + 1) % ring.length], w = cr(a, b, c), s = w > 1e-4 && ring.some(p => p !== a && p !== b && p !== c && cr(a, b, p) > 1e-4 && cr(b, c, p) > 1e-4 && cr(c, a, p) > 1e-4) ? 1e9 : Math.abs(w); if (s < fa) { fa = s; f = i; } }
    { const a = ring[(f + ring.length - 1) % ring.length], b = ring[f], c = ring[(f + 1) % ring.length]; if (cr(a, b, c) > 1e-4) out.push(a, b, c); ring.splice(f, 1); } }
  if (ring.length === 3) out.push(...ring); return out; }
// ---------- rail data ----------
const SM = {}; const sst = x => x * x * (3 - 2 * x);
function stInfl(k, i) { const L = SM[k]; if (!L) return null; let best = null, bb = 0; for (const q of L) { const d = Math.abs(i - q[2]) - q[7] - 1, b = d <= 0 ? 1 : d >= 12 ? 0 : sst(1 - d / 12); if (b > bb) { bb = b; best = q; } } return best ? [best, bb] : null; }
let PLS = []; 
// places with a real ground of their own (ground.js): its streets, yard tracks, platforms and trees come from ground/*.json, so the photo ground sinks a little below it and what stood for them before stays away
const GRD = []; let grReady = null, ahReady = null; const grUW = (g, la, lo) => { const x = (lo - g.lon) * g.kx, z = -(la - g.lat) * ky; return [x * g.dir[0] + z * g.dir[1], -x * g.dir[1] + z * g.dir[0]]; };
const grAt = (la, lo) => { for (const g of GRD) { const [u, w] = grUW(g, la, lo), d = Math.min(u - g.box[0], g.box[2] - u, w - g.box[1], g.box[3] - w); if (d > 0) return [g, d, u, w]; } return null; }, inRing = (R, u, w) => { let c = false; for (let i = 0, j = R.length - 1; i < R.length; j = i++) { const a = R[i], b = R[j]; if ((a[1] > w) !== (b[1] > w) && u < (b[0] - a[0]) * (w - a[1]) / (b[1] - a[1]) + a[0]) c = !c; } return c; };
// the stretch whose view ahead is made by ahead.js (ahead/ground.json): walls, portals, wires and the ground beside the track come from there, houses from the survey's outlines
let AHD = null; const initAhead = on => on ? fetch('ahead/ground.json?v=1').then(r => r.json()).then(g => { const kx = 111320 * Math.cos(g.lat * R2), ll = (x, z) => [g.lat - z / ky, g.lon + x / kx]; g.kx = kx; g.M = g.mid.map(q => [...ll(q[0], q[1]), ...q.slice(2)]);
  g.B = g.h.map(q => { let r = []; for (let i = 1; i < q.length; i += 2) r.push([q[i], q[i + 1]]); if (areaP(r) < 0) r.reverse(); r.push(r[0]); return mkB(r.map(p => ll(...p)), q[0], 0); }); AHD = g; }).catch(() => { }) : null;
const ahIn = (k, i) => !!AHD && k === 'tokaido' && i * .025 >= AHD.km[0] - .001 && i * .025 < AHD.km[1] - .001;
// how far from that line, and the nearest place on it: [metres, height of the street, how far out the slope reaches]
const ahAt = (la, lo) => { let b = 1e12, n = null; const c = AHD.kx * Math.cos(la * R2) / Math.cos(AHD.lat * R2); for (const q of AHD.M) { const dx = (q[1] - lo) * c, dz = (q[0] - la) * ky, d = dx * dx + dz * dz; if (d < b) { b = d; n = q; } } const s = (lo - n[1]) * c * n[2] - (la - n[0]) * ky * n[3] < 0 ? 1 : 0; return [Math.sqrt(b), n[4 + s], n[6 + s]]; };
const ahBox = (la0, lo0, la1, lo1, m = .0016) => !!AHD && AHD.M.some(q => q[0] < Math.max(la0, la1) + m && q[0] > Math.min(la0, la1) - m && q[1] > Math.min(lo0, lo1) - m && q[1] < Math.max(lo0, lo1) + m);
const ahHouses = V => { if (!V || V.ah || !AHD) return; V.ah = 1; if (!V.B.length) return; let a0 = 1e9, a1 = -1e9, o0 = 1e9, o1 = -1e9; for (const b of V.B) { a0 = Math.min(a0, b.c[0]); a1 = Math.max(a1, b.c[0]); o0 = Math.min(o0, b.c[1]); o1 = Math.max(o1, b.c[1]); } if (!ahBox(a0, o0, a1, o1)) return; V.B = V.B.filter(b => ahAt(...b.c)[0] > 150).concat(AHD.B); };
const inYard = (la, lo) => { const q = grAt(la, lo); return !!q && q[0].yard.some(R => inRing(R, q[2], q[3])); };
function initGround(ks) { grReady = Promise.all((ks || []).map(k => fetch(`ground/${k}.json?v=3`).then(r => r.json()).then(async g => { g.kx = 111320 * Math.cos(g.lat * R2); await depReady; for (const [k2, L] of DEPB) { const M = L.filter(([a, b]) => !grIn(g, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2)); if (M.length < L.length) DEPB.set(k2, M); }
  for (const P of g.tracks) for (let i = 0; i < P.length - 1; i++) { const a = [P[i][0], P[i][1], P[i][2], P[i][2]], b = [P[i + 1][0], P[i + 1][1], P[i + 1][2], P[i + 1][2]], [px, py] = mercPx((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), key = Math.floor(px / 32) + ',' + Math.floor(py / 32); (DEPB.get(key) || DEPB.set(key, []).get(key)).push([a, b, g.gauge]); } GRD.push(g); }).catch(() => { }))); }
const grIn = (g, la, lo) => { const [u, w] = grUW(g, la, lo); return u > g.box[0] && u < g.box[2] && w > g.box[1] && w < g.box[3]; };
const inPL = (la, lo) => PLS.some(p => Math.hypot((lo - p[1]) * 111320 * Math.cos(p[0] * R2), (la - p[0]) * ky) < p[2]) || GRD.some(g => g.own && grIn(g, la, lo)); // own: every building there stands in ground/*_b.bin
let OKA = 1e9; const SLAB = (k, i) => k === 'tokaido' || RAIL[k].mini ? false : k === 'sanyo' ? i > OKA : true;
function initRail(m) { RAIL = m.rail; TRACK = {}; STATIONS = m.stations; PLS = m.plateau || []; for (const q of m.meta || []) (SM[q[0]] = SM[q[0]] || []).push(q); for (const s of m.stations) if (s[0] === 'sanyo' && s[1] === '岡山') OKA = s[2];
  for (const k in m.track) { const t = m.track[k]; TRACK[k] = { n: t.n, step: t.step, z: new Int16Array(t.z), t: new Uint8Array(t.t) }; }
  for (const k in RAIL) { const ln = RAIL[k], T = TRACK[k]; if (!T) continue; const la = new Float64Array(T.n), lo = new Float64Array(T.n); let vi = 0;
    for (let i = 0; i < T.n; i++) { const s = i * T.step; while (vi < ln.km.length - 2 && ln.km[vi + 1] < s) vi++; const a = ln.xy[vi], b = ln.xy[vi + 1], u = Math.min(1, Math.max(0, (s - ln.km[vi]) / ((ln.km[vi + 1] - ln.km[vi]) || 1)));
      lo[i] = a[0] + (b[0] - a[0]) * u; la[i] = a[1] + (b[1] - a[1]) * u;
      const [px, py] = mercPx(la[i], lo[i]); for (const [z, M] of [[15, BUCKET15], [13, BUCKET13]]) { const sh = 2 ** (z - 12) / 256, key = Math.floor(px * sh) + ',' + Math.floor(py * sh); let L = M.get(key); if (!L) M.set(key, L = new Map()); let A = L.get(k); if (!A) L.set(k, A = []); A.push(i); } }
    SAMP[k] = { la, lo }; setBed(k, T.t, nm => { const s = STATIONS.find(s => s[0] === k && s[1] === nm); return s && s[2]; }, ln.mini); } }
// ---------- real station buildings, platforms and canopies (OSM, prepared offline) ----------
const STF = new Map(), STP = new Map(), OSMST = new Set();
// ---------- depot yards and the empty-run tracks to them (OSM, prepared offline with heights) ----------
const DEPB = new Map();
const depReady = fetch('depots.json?v=2').then(r => r.json()).then(j => { const N = j.nodes; for (const P of j.lines) for (let i = 0; i < P.length - 1; i++) { const a = N[P[i]], b = N[P[i + 1]]; if (a[4] && b[4]) continue;
  const [px, py] = mercPx((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), key = Math.floor(px / 32) + ',' + Math.floor(py / 32); (DEPB.get(key) || DEPB.set(key, []).get(key)).push([a, b]); } }).catch(() => { });
const stReady = fetch('stations3d.json?v=2').then(r => r.json()).then(j => { for (const n of j.osm) OSMST.add(n);
  for (const f of j.f) { if (f.k === 'p' && !f.x) (STPL.get(f.s) || STPL.set(f.s, []).get(f.s)).push(f); let la = 0, lo = 0, a0 = 90, a1 = -90, o0 = 180, o1 = -180; const R = f.r; for (const p of R) { la += p[0]; lo += p[1]; a0 = Math.min(a0, p[0]); a1 = Math.max(a1, p[0]); o0 = Math.min(o0, p[1]); o1 = Math.max(o1, p[1]); }
    f.c = [la / R.length, lo / R.length]; const [px, py] = mercPx(f.c[0], f.c[1]), key = Math.floor(px / 32) + ',' + Math.floor(py / 32); if (!STF.has(key)) STF.set(key, []); STF.get(key).push(f);
    const [x0, y1] = mercPx(a0, o0), [x1, y0] = mercPx(a1, o1); for (let x = Math.floor(x0 / 32); x <= Math.floor(x1 / 32); x++) for (let y = Math.floor(y0 / 32); y <= Math.floor(y1 / 32); y++) { const k = x + ',' + y; if (!STP.has(k)) STP.set(k, []); STP.get(k).push(f); } } }).catch(() => { });
// platforms: the edge facing a stopping track sits 1.8 m from the track centre, 1.25 m above the rail
function snapPlat(W, f, TW) { const qs = []; for (const k in SM) for (const q of SM[k]) if (q[1] === f.s && TRACK[k] && SAMP[k]) qs.push([k, q]); if (!qs.length) return null;
  const FR = []; for (const [k, q] of qs) { const S = SAMP[k], T = TRACK[k], n = T.n;
    // one level for the whole platform: the track height along the stopping window (a platform top is flat, and corners near a sloping
    // approach or another line's track must not tilt it away from the train floor)
    const zs_ = []; for (let i = Math.max(0, q[2] - q[7]); i <= Math.min(n - 1, q[2] + q[7]); i++) zs_.push(T.z[i] / 10); zs_.sort((a, b) => a - b); const lvl = zs_[zs_.length >> 1];
    for (let i = Math.max(0, q[2] - q[7] - 8); i <= Math.min(n - 1, q[2] + q[7] + 8); i++) { const a = Math.max(0, i - 1), b = Math.min(n - 1, i + 1), [wx, wz] = TW(S.la[i], S.lo[i]), [ax, az] = TW(S.la[a], S.lo[a]), [bx, bz] = TW(S.la[b], S.lo[b]), dx = bx - ax, dz = bz - az, L = Math.hypot(dx, dz) || 1;
      FR.push([wx, lvl, wz, -dz / L, dx / L, dx / L, dz / L, q[8] ? q[8] : RAIL[k].mini ? [q[3]] : [q[3], -q[4]], q[8] ? [] : RAIL[k].mini ? [] : [q[5], -q[6]]]); } }
  if (!FR.length) return null;
  // the OSM outline has few corners, so a long platform edge cut straight across a curving track and left gaps beside the train:
  // add a corner every 4 m first, so the whole edge follows the track
  const D = []; for (let i = 0; i < W.length - 1; i++) { const a = W[i], b = W[i + 1], m = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 4)); for (let j = 0; j < m; j++) D.push([a[0] + (b[0] - a[0]) * j / m, a[1] + (b[1] - a[1]) * j / m]); } D.push(W[W.length - 1]);
  const area = R => { let a = 0; for (let i = 0; i < R.length - 1; i++) a += R[i][0] * R[i + 1][1] - R[i + 1][0] * R[i][1]; return Math.abs(a) / 2; };
  const snap = tol => { let moved = 0, zs = 0; const out = D.map(([vx, vz]) => { let fb = null, db = 1e9; for (const F of FR) { const d = Math.hypot(vx - F[0], vz - F[2]); if (d < db) { db = d; fb = F; } } if (!fb || db > 60) return [vx, vz];
    const s = (vx - fb[0]) * fb[3] + (vz - fb[2]) * fb[4]; let bt = null, bd = 1e9; for (const t of fb[7]) { const d = s - t; if (Math.abs(d) < Math.abs(bd)) { bd = d; bt = t; } } if (Math.abs(bd) > tol) return [vx, vz];
    // which side of the track the platform lies on: decided by the platform body around this corner (its corners within 40 m), not by
    // the corner itself, so an outline that strays across the track is pushed back to its own side instead of being stretched over it
    let cx = 0, cz = 0, cn = 0; for (const q of D) if ((q[0] - vx) ** 2 + (q[1] - vz) ** 2 < 1600) { cx += q[0]; cz += q[1]; cn++; } const sc = (cx / cn - fb[0]) * fb[3] + (cz / cn - fb[2]) * fb[4];
    const sg = Math.abs(sc - bt) > .3 ? Math.sign(sc - bt) : Math.abs(bd) < .05 ? Math.sign(bt) || 1 : Math.sign(bd), tgt = bt + sg * 1.8, dl = tgt - s; moved++; zs += fb[1]; return [vx + fb[3] * dl, vz + fb[4] * dl]; }); return { out, moved, zs }; };
  // reach edges that stand up to 4.5 m off the track, unless that squeezes a narrow platform (both edges in reach): then keep to 3.2 m
  let r = snap(4.5); if (!r.moved || area(r.out) < .8 * area(D)) r = snap(3.2); const { out, moved, zs } = r;
  if (!moved) { // no corner close enough to pull in, but the outline still lies right beside a stopping track: give it the platform level
    let best = null, bd = 12; for (const [vx, vz] of D) { let fb = null, db = 1e9; for (const F of FR) { const d = Math.hypot(vx - F[0], vz - F[2]); if (d < db) { db = d; fb = F; } } if (!fb || db > 60) continue;
      const s = (vx - fb[0]) * fb[3] + (vz - fb[2]) * fb[4]; for (const t of fb[7]) if (Math.abs(s - t) < bd) { bd = Math.abs(s - t); best = fb; } }
    return best ? { W: D, top: best[1] + 1.59 } : null; }
  const W2 = clearTracks(out, FR); // an outline that ends up between two tracks too close for a platform (Komatsu, Oyama): not drawn there
  { let no = 0, all = 0; for (const [vx, vz] of W2) { let fb = null, db = 1e9; for (const F of FR) { const d = Math.hypot(vx - F[0], vz - F[2]); if (d < db) { db = d; fb = F; } } if (!fb || db > 30) continue; let cx = 0, cz = 0, cn = 0; for (const q of W2) if ((q[0] - vx) ** 2 + (q[1] - vz) ** 2 < 1600) { cx += q[0]; cz += q[1]; cn++; }
      const sc = (cx / cn - fb[0]) * fb[3] + (cz / cn - fb[2]) * fb[4]; let lo = -1e9, hi = 1e9; for (const t of [...fb[7], ...fb[8]]) { if (t <= sc) lo = Math.max(lo, t); if (t >= sc) hi = Math.min(hi, t); } all++; if (hi - lo < 5.6 || sc - lo < 1.7 || hi - sc < 1.7) no++; } if (all && no > all * .6) return { W: null }; }
  return { W: W2, top: zs / moved + 1.59 }; }
// last check on a snapped outline: an OSM outline that lies askew across a track (more than the snapping reach past it) would still
// stand under the trains. Any corner on the wrong side of a stopping or passing track, or inside its clearance, goes back to 1.8 m
// on its own side (the side the platform body lies on)
function clearTracks(out, FR) { return out.map(([vx, vz]) => { let fb = null, db = 1e9; for (const F of FR) { const d = Math.hypot(vx - F[0], vz - F[2]); if (d < db) { db = d; fb = F; } } if (!fb || db > 60) return [vx, vz];
    let cx = 0, cz = 0, cn = 0; for (const q of out) if ((q[0] - vx) ** 2 + (q[1] - vz) ** 2 < 1600) { cx += q[0]; cz += q[1]; cn++; }
    const s = (vx - fb[0]) * fb[3] + (vz - fb[2]) * fb[4], sc = (cx / cn - fb[0]) * fb[3] + (cz / cn - fb[2]) * fb[4];
    for (const t of [...fb[7], ...fb[8]]) { if (Math.abs(sc - t) < 1) continue; const sg = Math.sign(sc - t), e = (s - t) * sg; if (e < 1.78 && e > -10) { const dl = t + sg * 1.8 - s; return [vx + fb[3] * dl, vz + fb[4] * dl]; } }
    return [vx, vz]; }); }
// a platform of another line at the same station (Tokyo's conventional platforms beside the Shinkansen): never pulled to a Shinkansen
// track and no doors open onto it, but any corner that reaches into a track's clearance is pushed back out to 1.9 m
function clearPlat(W, f, TW) { const FR = []; for (const k in SM) for (const q of SM[k]) if (q[1] === f.s && TRACK[k] && SAMP[k]) { const S = SAMP[k], n = TRACK[k].n;
    for (let i = Math.max(0, q[2] - q[7] - 8); i <= Math.min(n - 1, q[2] + q[7] + 8); i++) { const a = Math.max(0, i - 1), b = Math.min(n - 1, i + 1), [wx, wz] = TW(S.la[i], S.lo[i]), [ax, az] = TW(S.la[a], S.lo[a]), [bx, bz] = TW(S.la[b], S.lo[b]), dx = bx - ax, dz = bz - az, L = Math.hypot(dx, dz) || 1;
      FR.push([wx, wz, -dz / L, dx / L, q[8] ? q[8] : RAIL[k].mini ? [q[3]] : [q[3], -q[4]]]); } }
  if (!FR.length) return W; const D = []; for (let i = 0; i < W.length - 1; i++) { const a = W[i], b = W[i + 1], m = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 4)); for (let j = 0; j < m; j++) D.push([a[0] + (b[0] - a[0]) * j / m, a[1] + (b[1] - a[1]) * j / m]); } D.push(W[W.length - 1]);
  let cx = 0, cz = 0; for (const q of D) { cx += q[0]; cz += q[1]; } cx /= D.length; cz /= D.length;
  return D.map(([vx, vz]) => { let fb = null, db = 1e9; for (const F of FR) { const d = Math.hypot(vx - F[0], vz - F[1]); if (d < db) { db = d; fb = F; } } if (!fb || db > 60) return [vx, vz];
    const s = (vx - fb[0]) * fb[2] + (vz - fb[1]) * fb[3], sc = (cx - fb[0]) * fb[2] + (cz - fb[1]) * fb[3]; for (const t of fb[4]) if (Math.abs(s - t) < 1.9) { const tgt = t + Math.sign(sc - t || 1) * 1.9, dl = tgt - s; return [vx + fb[2] * dl, vz + fb[3] * dl]; } return [vx, vz]; }); }
// a platform for the whole length of the train beside every stopping track: where the drawn outline ends short of the train, or stands too far from the
// track for anybody to step across, the platform is carried on up to the track's edge (never over another track). q: the station's track layout
const TLEN = { tokaido: 400, sanyo: 400, kyushu: 200, nishi: 150, tohoku: 426, hokkaido: 250, joetsu: 300, hokuriku: 300, yamagata: 176, akita: 176 }, STPL = new Map();
// does this outline lie across the tracks its trains stop at (or the platforms beside them), at their height? z: the rail's height there
function overTrack(f, W, TW, y0, y1) { for (const k in SM) for (const q of SM[k]) { if (q[1] !== f.s || !TRACK[k] || !SAMP[k]) continue; const S = SAMP[k], T = TRACK[k], c = RAIL[k].sw && q[1] === '大曲' ? Math.round(RAIL[k].sw / T.step) : q[2], z = T.z[c] / 10; if (y0 > z + 5.4 || y1 < z + 1.6) continue;
    const t0 = q[8] ? Math.min(...q[8]) : Math.min(q[3], -q[4]), t1 = q[8] ? Math.max(...q[8]) : Math.max(q[3], -q[4]), L = []; for (let i = Math.max(0, c - 9); i < Math.min(T.n - 1, c + 9); i++) { const a = TW(S.la[i], S.lo[i]), b = TW(S.la[i + 1], S.lo[i + 1]), l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; L.push([a[0], a[1], (b[0] - a[0]) / l, (b[1] - a[1]) / l, l]); }
    const lat = (x, z) => { let best = null, bd = 1e9; for (const g of L) { const u = (x - g[0]) * g[2] + (z - g[1]) * g[3], v = -(x - g[0]) * g[3] + (z - g[1]) * g[2], e = Math.max(0, -u, u - g[4]); if (e + Math.abs(v) * .001 < bd) { bd = e + Math.abs(v) * .001; best = e > 1 ? null : v; } } return best; };
    const near = (x, z) => { const v = lat(x, z); return v != null && v > t0 - 9 && v < t1 + 9; }, inW = (x, z) => { let c = false; for (let i = 0, j = W.length - 1; i < W.length; j = i++) if ((W[i][1] > z) !== (W[j][1] > z) && x < (W[j][0] - W[i][0]) * (z - W[i][1]) / (W[j][1] - W[i][1]) + W[i][0]) c = !c; return c; };
    for (const g of L) for (let u = 0; u < g[4]; u += 2.5) for (const v of [t0 - 3, t0, t1, t1 + 3]) if (inW(g[0] + g[2] * u - g[3] * v, g[1] + g[3] * u + g[2] * v)) return { z, near }; } return null; }
// The platforms the Shinkansen stop at are fitted out with the parts made in Blender (station.js), so each is one clean slab of an even width that
// follows its track, as wide as the outline in the map says; what the page needs to know is where they run. SECOND: another line's name for tracks
// that are there already, or trains that stop beside them. HALF: half the length where only short trains call (else TLEN)
const SECOND = { 大宮: 'joetsu', 高崎: 'hokuriku', 福島: 'yamagata', 盛岡: 'akita' }, HALF = { 岩手沼宮內: 131, 二戶: 131, 八戶: 131, 七戶十和田: 131, 新青森: 131 }, dressed = (k, nm) => SECOND[nm] !== k, SLABS = new Map();
function fillPlat(G, k, q, TW, out) { const S = SAMP[k], T = TRACK[k], PL = [], EDG = [];
  if (q[2] < 3 || q[2] > T.n - 4) for (const k2 in SM) for (const u of SM[k2]) if (k2 !== k && u[1] === q[1] && SAMP[k2]) { const a = TW(S.la[q[2]], S.lo[q[2]]), b = TW(SAMP[k2].la[u[2]], SAMP[k2].lo[u[2]]); if (Math.hypot(a[0] - b[0], a[1] - b[1]) > 60) return; } // the line ends short of the station: the trains stand on the other line's tracks (Shin-Osaka)
  const c0 = RAIL[k].sw && q[1] === '大曲' ? RAIL[k].sw / T.step : q[1] === '敦賀' ? (RAIL[k].km[RAIL[k].km.length - 1] - .1523) / T.step : dressed(k, q[1]) && RAIL[k].st[q[1]] > 0 ? RAIL[k].st[q[1]] / T.step : q[2]; // Tsuruga: the line ends 70 m on, the trains stand right at its end. // Omagari: they stand where they turn back. Where there are platform doors, the very spot counts, not the nearest point of the line
  for (const f of STPL.get(q[1]) || []) { const sp = snapPlat(f.r.map(p => TW(p[0], p[1])), f, TW); if (sp && sp.W) { let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (const [x, z] of sp.W) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); } const pts = sp.W.slice(0, -1); PL.push({ top: sp.top, x0, x1, z0, z1, pts, tri: earcut(pts) }); } }
  const zs = []; for (let i = Math.max(0, q[2] - q[7]); i <= Math.min(T.n - 1, q[2] + q[7]); i++) zs.push(T.z[i] / 10); zs.sort((a, b) => a - b); const lvl = zs[zs.length >> 1] + 1.59;
  const stop = (q[8] || [q[3], -q[4]]).filter((t, i, A) => A.findIndex(u => Math.abs(u - t) < 1) === i), all = [...stop, ...(q[8] ? [] : [q[5], -q[6]])], half = HALF[q[1]] || (TLEN[k] || 250) / 2 + 3, sub = 5, n = Math.ceil(half / sub), P = [];
  const E_ = RAIL[k].km[RAIL[k].km.length - 1], e2 = (T.n - 2) * T.step, le = Math.min(T.step, E_ - e2); // the last piece of a line is shorter than the others
  const at = j => { const m = c0 * T.step + j * sub / 1000, f0 = m > e2 ? T.n - 2 + (m - e2) / le : m / T.step, f = Math.max(0, Math.min(T.n - 1, f0)), i = Math.min(T.n - 2, Math.floor(f)), u = f - i, a = TW(S.la[i], S.lo[i]), b = TW(S.la[i + 1], S.lo[i + 1]), dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz) || 1; return [a[0] + dx * u, a[1] + dz * u, -dz / L, dx / L, f0 > -.02 && f0 < T.n - .98]; };
  for (let j = -n; j <= n; j++) P.push(at(j)); // directions change a little from piece to piece of the line: smoothed, so neighbouring strips meet
  const N = P.map((p, i) => { const a = P[Math.max(0, i - 2)], b = P[Math.min(P.length - 1, i + 2)], dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz) || 1; return [-dz / L, dx / L]; });
  const inside = (x, z) => { for (const p of PL) { if (x < p.x0 || x > p.x1 || z < p.z0 || z > p.z1) continue; const { pts: Q, tri: I } = p; for (let i = 0; i < I.length; i += 3) { const a = Q[I[i]], b = Q[I[i + 1]], c = Q[I[i + 2]], u = (b[0] - a[0]) * (z - a[1]) - (b[1] - a[1]) * (x - a[0]), v = (c[0] - b[0]) * (z - b[1]) - (c[1] - b[1]) * (x - b[0]), w = (a[0] - c[0]) * (z - c[1]) - (a[1] - c[1]) * (x - c[0]); if (u >= 0 && v >= 0 && w >= 0 || u <= 0 && v <= 0 && w <= 0) return p; } } return null; }; // asked of the triangles that are drawn: an outline that crosses itself leaves holes in them
  for (const t of stop) { const side = [1, -1].map(sg => { let lim = 99; for (const u of all) if ((u - t) * sg > 1) lim = Math.min(lim, (u - t) * sg - 1.8); const far = Math.min(14, lim), g = [], tops = [], e = []; let adj = 0, hit = 0, sum = 0; for (let j = 0; j < P.length; j++) { const p = P[j]; let w = null; if (p[4]) for (let o = 1.9; o <= far; o += .3) { const pl = inside(p[0] + N[j][0] * (t + sg * o), p[1] + N[j][1] * (t + sg * o)); if (pl) { w = o - 1.9; tops.push(pl.top); break; } } g.push(w); { let l = null; if (w != null && w < 3) for (let o = 1.9 + w; o < 5; o += .3) { if (!inside(p[0] + N[j][0] * (t + sg * o), p[1] + N[j][1] * (t + sg * o))) { l = o - 2.1; break; } } e.push(l); } if (w != null) { hit++; sum += w; if (w < .7) adj++; } } return { sg, lim, g, e, adj, hit, mean: hit ? sum / hit : 99, tops }; });
    // the side(s) with a platform along most of the train; else the one side that has most of one, or the nearest, or simply room for one
    const room = side.filter(e => e.lim > (out && dressed(k, q[1]) ? 5.2 : 3.6)); let use = (out && dressed(k, q[1]) ? room : side).filter(q => q.adj > P.length * .5); if (!use.length) use = room.filter(q => q.hit > 2).sort((a, b) => b.hit + b.adj - a.hit - a.adj || a.mean - b.mean).slice(0, 1); if (!use.length) use = room.sort((a, b) => b.lim - a.lim || Math.sign(t) * (b.sg - a.sg)).slice(0, 1);
    for (const { sg, lim, g, e: ends, tops } of use) { tops.sort((a, b) => a - b); const top = tops.length ? tops[tops.length >> 1] : lvl;
      if (out && dressed(k, q[1])) { const D = []; for (let j = 0; j < P.length; j += 2) { if (!P[j][4] || g[j] == null || g[j] > 2.2) continue; let w = g[j], miss = 0; for (let o = 1.9 + g[j]; o < Math.min(16, lim + 1.8); o += .3) { if (inside(P[j][0] + N[j][0] * (t + sg * o), P[j][1] + N[j][1] * (t + sg * o))) { w = o - 1.8; miss = 0; } else if (++miss > 2) break; } D.push(w); } D.sort((a, b) => a - b); EDG.push({ t, sg, lim, top, w: D.length > P.length * .1 ? D[Math.floor(D.length * .6)] : 4.8 }); continue; }
      const wd = P.map((p, j) => !p[4] ? 0 : g[j] == null ? Math.min(4, lim - 1.8) : g[j - 1] === null || g[j + 1] === null ? Math.max(g[j] + .15, Math.min(4, lim - 1.8)) : g[j] < .7 ? 0 : g[j] + .15); // where the drawn platform begins the strip runs on over it, or it would come to a point there
      const pt = (j, w, y) => [P[j][0] + N[j][0] * (t + sg * (1.8 + w)), y, P[j][1] + N[j][1] * (t + sg * (1.8 + w))], tc = [.74, .74, .72], wc = [.62, .62, .6];
      const wm = Math.min(3, lim - 1.8); for (let j = 0; j < P.length - 1; j++) { const a = ends[j], b = ends[j + 1]; if (a == null || b == null || a > wm && b > wm || !P[j][4] || !P[j + 1][4]) continue; const a1 = Math.max(a, wm), b1 = Math.max(b, wm), y0 = top - 1.6; // narrower than people need: carried on to 3 m
        G.quad(pt(j, a, top), pt(j + 1, b, top), pt(j + 1, b1, top), pt(j, a1, top), tc); G.quad(pt(j, a1, y0), pt(j + 1, b1, y0), pt(j + 1, b1, top), pt(j, a1, top), wc); }
      for (let j = 0; j < P.length - 1; j++) { const a = wd[j], b = wd[j + 1]; if (!(a > .1 || b > .1) || !P[j][4] || !P[j + 1][4]) continue; const y0 = top - 1.6; G.quad(pt(j, 0, top), pt(j + 1, 0, top), pt(j + 1, b, top), pt(j, a, top), tc); G.quad(pt(j, 0, y0), pt(j + 1, 0, y0), pt(j + 1, 0, top), pt(j, 0, top), wc); if (g[j] == null || g[j + 1] == null) G.quad(pt(j, a, y0), pt(j + 1, b, y0), pt(j + 1, b, top), pt(j, a, top), wc); G.quad(pt(j, 0, y0), pt(j + 1, 0, y0), pt(j + 1, b, y0), pt(j, a, y0), wc);
        for (const [e, i, w] of [[j === 0, j, a], [j === P.length - 2, j + 1, b]]) if (e && w > .1) G.quad(pt(i, 0, y0), pt(i, w, y0), pt(i, w, top), pt(i, 0, top), wc); } } }
  if (!EDG.length) return;
  // an island between two stopping tracks, or a platform beside one: w0 to w1 across, counted from the line's middle to its right
  const isl = [], done = new Set(); for (const a of EDG) if (a.sg > 0) { const b = EDG.filter(b => b.sg < 0 && b.t > a.t).sort((x, y) => x.t - y.t)[0], W = b && b.t - a.t - 3.6; if (b && a.lim >= b.t - a.t - 1.81 && W > 3 && W < 15 && Math.abs(a.top - b.top) < .3) { done.add(a).add(b); isl.push({ w0: a.t + 1.8, w1: b.t - 1.8, top: Math.max(a.top, b.top), e: [[1, a.t, stop.indexOf(a.t)], [-1, b.t, stop.indexOf(b.t)]] }); } }
  for (const a of EDG) if (!done.has(a)) { const room = a.lim > 90 ? 9 : a.lim - 1.8 - .4, W = Math.max(2.4, Math.min(room, 9, Math.max(4, a.w))), e = a.t + a.sg * 1.8; isl.push({ w0: Math.min(e, e + a.sg * W), w1: Math.max(e, e + a.sg * W), top: a.top, e: [[a.sg, a.t, stop.indexOf(a.t)]] }); }
  let j0 = 0, j1 = P.length - 1; while (j0 < j1 && !P[j0][4]) j0++; while (j1 > j0 && !P[j1][4]) j1--; if (j1 - j0 < 6) return;
  const S_ = out.slab || (out.slab = new Geo()), tc = [.74, .74, .72], wc = [.62, .62, .6], pt = (j, w, y) => [P[j][0] + N[j][0] * w, y, P[j][1] + N[j][1] * w], gnd = j => { const f = Math.max(0, Math.min(T.n - 1, Math.round(c0 + (j - n) * sub / (T.step * 1000)))); return Math.max(0, hLL(S.la[f], S.lo[f])); };
  for (const I of isl) { const mid = gnd((j0 + j1) >> 1), up = I.top - mid > 3, y0 = up ? I.top - 1.6 : Math.min(mid - .5, I.top - 1.6), { w0, w1, top } = I; for (let j = j0; j < j1; j++) { const u0 = (j - n) * sub / 1.2, u1 = (j + 1 - n) * sub / 1.2; S_.quadU(pt(j, w0, top), pt(j + 1, w0, top), pt(j + 1, w1, top), pt(j, w1, top), tc, [u0, w0 / 1.2, u1, w0 / 1.2, u1, w1 / 1.2, u0, w1 / 1.2]); for (const w of [w0, w1]) S_.quadU(pt(j, w, y0), pt(j + 1, w, y0), pt(j + 1, w, top), pt(j, w, top), wc, FLATU); if (up) S_.quadU(pt(j, w0, y0), pt(j + 1, w0, y0), pt(j + 1, w1, y0), pt(j, w1, y0), wc, FLATU); }
    for (const j of [j0, j1]) S_.quadU(pt(j, w0, y0), pt(j, w1, y0), pt(j, w1, top), pt(j, w0, top), wc, FLATU);
    for (const [j, d] of [[j0, -.6], [j1, .6]]) if (!P[j + Math.sign(d)] || !P[j + Math.sign(d)][4]) { const o = (w, y) => { const q = pt(j, w, y), c = pt(j, 0, y), k = d; return [q[0] + N[j][1] * k, y, q[2] - N[j][0] * k]; }, A = [pt(j, w0, top - .01), o(w0, top - .01), o(w1, top - .01), pt(j, w1, top - .01)]; if (d < 0) A.reverse(); S_.quadU(...A, tc, [0, w0 / 1.2, .5, w0 / 1.2, .5, w1 / 1.2, 0, w1 / 1.2]); } // where a line ends and another goes on at a slight angle, no slit between the two halves
    if (up) for (let j = j0 + 1; j < j1; j += 3) { const b = gnd(j), p = pt(j, (w0 + w1) / 2, 0); if (y0 - b > 1) (out.inst.rcol = out.inst.rcol || []).push([p[0], b - .5, p[2], y0 - b + .5]); } }
  const x0 = Math.min(...isl.map(I => I.w0)), x1 = Math.max(...isl.map(I => I.w1)); (out.pf = out.pf || []).push({ s: q[1], k, sub, n, j0, j1, x0: Math.min(x0, ...all.map(t => t - 2.6)), x1: Math.max(x1, ...all.map(t => t + 2.6)), pts: new Float32Array(P.flatMap((p, i) => [p[0], p[1], N[i][0], N[i][1]])), isl }); }
const FLATU = [.004, .004, .004, .004, .004, .004, .004, .004];
// where those slabs lie, for other chunks: whatever else is drawn there gives way (the outlines from the map, plain roofs)
function slabsOf(name, TW) { let C = SLABS.get(name); if (!C) { C = []; for (const k in SM) for (const q of SM[k]) if (q[1] === name && SAMP[k] && TRACK[k] && dressed(k, name)) { const S = SAMP[k], la = S.la[q[2]], lo = S.lo[q[2]], mx = 111320 * Math.cos(la * Math.PI / 180), o = { inst: {} }; fillPlat(new Geo(), k, q, (a, b) => [(b - lo) * mx, -(a - la) * ky], o); if (o.pf) for (const f of o.pf) { f.ll = []; for (let i = 0; i < f.pts.length; i += 4) f.ll.push([la - f.pts[i + 1] / ky, lo + f.pts[i] / mx]); C.push(f); } } SLABS.set(name, C); }
  return C.map(f => { const pts = f.pts.slice(); f.ll.forEach((p, i) => { [pts[i * 4], pts[i * 4 + 1]] = TW(p[0], p[1]); }); return { ...f, pts }; }); }
// a house of the map that would stand on a platform or under its edge
function onSlab(R, Q) { let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (const [x, z] of R) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); } for (const q of Q) { if (x1 < q.x0 || x0 > q.x1 || z1 < q.z0 || z0 > q.z1) continue; let out = 0; const ax = (A, B) => { for (let i = 0; i < A.length && !out; i++) { const a = A[i], b = A[(i + 1) % A.length], nx = -(b[1] - a[1]), nz = b[0] - a[0], l = Math.hypot(nx, nz); if (l < .05) continue; const pr = P => { let lo = 1e9, hi = -1e9; for (const p of P) { const v = (p[0] * nx + p[1] * nz) / l; lo = Math.min(lo, v); hi = Math.max(hi, v); } return [lo, hi]; }, u = pr(A), v = pr(B); if (u[1] < v[0] + .1 || v[1] < u[0] + .1) out = 1; } }; ax(q.P, R); ax(R, q.P); if (!out) return true; } return false; }
// a station building whose outline runs under or over the platforms: beside them it keeps its height, below them it ends under their floor
function besideSlab(W, y0, y1, L) { let P = [[W, y0, y1]]; for (const f of L) { const N = []; for (const [V, a, b] of P) { const Q = slabRoom([f]), top = Math.min(...f.isl.map(I => I.top)); if (b < top - 1.5 || a > top + 5 || !onSlab(V.slice(0, -1), Q)) { N.push([V, a, b]); continue; }
      let cx = 0, cz = 0; for (const p of V) { cx += p[0] / V.length; cz += p[1] / V.length; } let j = f.j0, bd = 1e18; for (let i = f.j0; i <= f.j1; i++) { const d = Math.hypot(f.pts[i * 4] - cx, f.pts[i * 4 + 1] - cz); if (d < bd) { bd = d; j = i; } } const [px, pz, nx, nz] = f.pts.subarray(j * 4, j * 4 + 4), w = p => (p[0] - px) * nx + (p[1] - pz) * nz;
      const lo = Math.min(f.x0, ...f.isl.map(I => I.w0)) - .5, hi = Math.max(f.x1, ...f.isl.map(I => I.w1)) + .5; for (const [s, e] of [[1, hi], [-1, lo]]) { const O = []; for (let i = 0; i < V.length - 1; i++) { const p = V[i], q = V[i + 1], u = (w(p) - e) * s, v = (w(q) - e) * s; if (u >= 0) O.push(p); if (u >= 0 !== v >= 0) { const t = u / (u - v); O.push([p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t]); } } if (O.length > 2) { let A = 0; for (let i = 0; i < O.length; i++) { const p = O[i], q = O[(i + 1) % O.length]; A += p[0] * q[1] - q[0] * p[1]; } if (Math.abs(A) > 60) N.push([[...O, O[0]], a, b]); } }
      if (top - 1.7 - a > 2.5) N.push([V, a, top - 1.7]); } P = N; } return P; }
// stations whose platforms may reach into a chunk
function nearStations(m, o) { const L = new Set(); for (const k in SM) for (const q of SM[k]) if (SAMP[k] && Math.hypot((SAMP[k].la[q[2]] - o.lat) * ky, (SAMP[k].lo[q[2]] - o.lon) * m.kx) < 1200) L.add(q[1]); return [...L]; }
function slabRoom(L) { const Q = []; for (const f of L) for (const I of f.isl) for (let j = f.j0; j < f.j1; j += 2) { const b = Math.min(f.j1, j + 2), p = (j, w) => [f.pts[j * 4] + f.pts[j * 4 + 2] * w, f.pts[j * 4 + 1] + f.pts[j * 4 + 3] * w], P = [p(j, I.w0 - .05), p(b, I.w0 - .05), p(b, I.w1 + .05), p(j, I.w1 + .05)], X = P.map(p => p[0]), Z = P.map(p => p[1]); Q.push({ id: 'slab', P, y: I.top - 1.25, x0: Math.min(...X), x1: Math.max(...X), z0: Math.min(...Z), z1: Math.max(...Z), top: I.top }); } return Q; }
// the space the trains need: along every track of a station, 1.78 m to each side, as short four-cornered pieces that follow the track as it is drawn
function trackRoom(name, TW) { const Q = []; for (const k in SM) for (const q of SM[k]) { if (q[1] !== name || !TRACK[k] || !SAMP[k]) continue; const S = SAMP[k], T = TRACK[k], base = RAIL[k].mini ? 0 : 2.3, ts = q[8] ? [...q[8]] : [q[3], -q[4]]; if (!q[8] && !RAIL[k].mini) ts.push(q[5], -q[6]);
    const lo = Math.max(0, q[2] - q[7] - 13), hi = Math.min(T.n - 1, q[2] + q[7] + 13), M = 3, C = []; for (let i = lo; i < hi; i++) { const a = TW(S.la[i], S.lo[i]), b = TW(S.la[i + 1], S.lo[i + 1]); for (let m = 0; m < M || i === hi - 1 && m === M; m++) { const u = m / M; C.push([a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, (T.z[i] * (1 - u) + T.z[i + 1] * u) / 10, i + u]); } }
    if (C.length < 2) continue; if (!lo) C.unshift([2 * C[0][0] - C[1][0], 2 * C[0][1] - C[1][1], C[0][2], 0]); if (hi === T.n - 1) { const a = C[C.length - 1], b = C[C.length - 2]; C.push([2 * a[0] - b[0], 2 * a[1] - b[1], a[2], a[3]]); } // the end of a line: the train stands on over it
    for (const c of C) { const r = stInfl(k, c[3]); c[4] = r && r[0] === q ? r[1] : 0; }
    const N = C.map((c, i) => { const a = C[Math.max(0, i - 1)], b = C[Math.min(C.length - 1, i + 1)], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1; return [-dz / l, dx / l]; }), seen = [];
    const all = [...new Set(ts)].sort((a, b) => a - b); for (let i = 1; i < all.length; i++) if (all[i] - all[i - 1] > 1 && all[i] - all[i - 1] < 5.2) ts.push([all[i - 1], all[i]]); // two tracks with no room for a platform between them: no sliver of one is left there
    for (const t_ of ts) { const two = Array.isArray(t_), t = two ? (t_[0] + t_[1]) / 2 : t_; if (!two && seen.some(v => Math.abs(v - t) < .05)) continue; if (!two) seen.push(t); const id = k + t_, sb = base * (Math.sign(t) || 1), W = two ? (t_[1] - t_[0]) / 2 : 1.78, at = (i, w) => two ? ((s1, s2) => { const o = w < 0 ? s1 : s2; return [C[i][0] + N[i][0] * o, C[i][1] + N[i][1] * o]; })(...t_.map(v => { const b = base * (Math.sign(v) || 1); return b + (v - b) * C[i][4]; })) : (o => [C[i][0] + N[i][0] * o, C[i][1] + N[i][1] * o])(sb + (t - sb) * C[i][4] + w);
      for (let i = 0; i < C.length - 1; i++) { if (!C[i][4] && !C[i + 1][4]) continue; const P = [at(i, -W), at(i + 1, -W), at(i + 1, W), at(i, W)], X = P.map(p => p[0]), Z = P.map(p => p[1]); Q.push({ id, P, y: (C[i][2] + C[i + 1][2]) / 2, x0: Math.min(...X), x1: Math.max(...X), z0: Math.min(...Z), z1: Math.max(...Z) }); } } }
  return Q; }
const sideOf = (a, b, p) => (b[0] - a[0]) * (p[2] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]); // the pieces run round their own middle the same way, so inside is > 0
function halves(P, a, b) { const I = [], O = []; for (let i = 0; i < P.length; i++) { const p = P[i], q = P[(i + 1) % P.length], u = sideOf(a, b, p), v = sideOf(a, b, q); if (u >= 0) I.push(p); if (u <= 0) O.push(p); if (u > 0 && v < 0 || u < 0 && v > 0) { const k = u / (u - v), m = [p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k, p[2] + (q[2] - p[2]) * k]; I.push(m); O.push(m); } } return [I, O]; }
const area3 = P => { let x = 0, y = 0, z = 0; for (let i = 1; i < P.length - 1; i++) { const a = P[0], b = P[i], c = P[i + 1], ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2]; x += uy * vz - uz * vy; y += uz * vx - ux * vz; z += ux * vy - uy * vx; } return Math.hypot(x, y, z) / 2; };
// platform outlines run a little across the tracks at many stations (a corner too far off to be pulled in, a curve, the end where the tracks draw
// together): a train then had the platform sticking through its nose. Whatever lies in the trains' space is cut away, with a clean edge along the cut
function cutPlat(G, Q) { if (!Q.length || !G.i.length) return G; const R = new Geo(), walls = [], put = (P, c) => { const s = R.p.length / 3; for (const p of P) { R.p.push(p[0], p[1], p[2]); R.c.push(c[0], c[1], c[2]); } for (let i = 1; i < P.length - 1; i++) R.i.push(s, s + i, s + i + 1); };
  const n = Q.length, BB = new Float32Array(n * 4); Q.forEach((q, i) => { BB[i * 4] = q.x0; BB[i * 4 + 1] = q.x1; BB[i * 4 + 2] = q.z0; BB[i * 4 + 3] = q.z1; });
  const cut = (P0, c, skip) => { let y1 = -1e9, x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (const p of P0) { y1 = Math.max(y1, p[1]); x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); z0 = Math.min(z0, p[2]); z1 = Math.max(z1, p[2]); } let L = [P0], hit = false;
    for (let j = 0, k = 0; j < n; j++, k += 4) { if (BB[k + 1] < x0 || BB[k] > x1 || BB[k + 3] < z0 || BB[k + 2] > z1) continue; const q = Q[j]; if (q.id === skip || y1 < q.y - 1.2 || y1 > q.y + 4.6) continue; const N = []; for (const P of L) { let I = P; const O_ = []; for (let e = 0; e < 4 && I.length > 2; e++) { const [i, o] = halves(I, q.P[e], q.P[(e + 1) % 4]); if (o.length > 2 && area3(o) > 1e-4) O_.push(o); I = i; }
          if (I.length < 3 || area3(I) < 1e-3) { N.push(P); continue; } hit = true; N.push(...O_); if (!skip && c[0] > .7) for (let i = 0; i < I.length; i++) { const a = I[i], b = I[(i + 1) % I.length]; for (const e of [0, 2]) { const A = q.P[e], B = q.P[(e + 1) % 4], l = Math.hypot(B[0] - A[0], B[1] - A[1]) || 1; if (Math.abs(sideOf(A, B, a)) < .004 * l && Math.abs(sideOf(A, B, b)) < .004 * l && Math.hypot(a[0] - b[0], a[2] - b[2]) > .02) walls.push([a, b, q.id]); } } }
      L = N; if (!L.length) break; } return hit ? L : null; };
  for (let i = 0; i < G.i.length; i += 3) { const v = [0, 1, 2].map(j => G.i[i + j] * 3), P = v.map(a => [G.p[a], G.p[a + 1], G.p[a + 2]]), c = G.c.slice(v[0], v[0] + 3), L = cut(P, c, ''); for (const x of L || [P]) put(x, c); }
  const wc = [.62, .62, .6]; for (const [a, b, id] of walls) { const P = [[a[0], a[1] - 1.6, a[2]], [b[0], b[1] - 1.6, b[2]], b, a]; for (const x of cut(P, wc, id) || [P]) put(x, wc); } return R; }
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
// ---------- per-station look: material, wall colour, roof form; plus hand-built landmarks ----------
// m: b brick, s stone, g glass curtain wall, p white panels, c concrete, w timber louvres; r: f flat, g gable, v barrel vault
const STY = { 東京: ['#b4563f', 'b', 'f'], 品川: ['#dfe3e6', 'g', 'f'], 新橫濱: ['#c9d3da', 'g', 'f'], 小田原: ['#e6e1d6', 'p', 'f'], 熱海: ['#e4d9c4', 'p', 'f'], 三島: ['#e8e6e0', 'p', 'g'], 新富士: ['#cfcfcb', 'c', 'f'], 靜岡: ['#e2e0da', 'p', 'f'],
  掛川: ['#9a7a55', 'w', 'g'], 濱松: ['#c8c6c0', 'c', 'f'], 豐橋: ['#e3e1dc', 'p', 'f'], 三河安城: ['#e6e4de', 'p', 'f'], 名古屋: ['#c6d0d8', 'g', 'f'], 岐阜羽島: ['#cfcdc6', 'c', 'f'], 米原: ['#e6e3dc', 'p', 'f'],
  京都: ['#aeb8c0', 'g', 'f'], 新大阪: ['#d5dade', 'g', 'v'], 新神戶: ['#cbc8c0', 'c', 'f'], 西明石: ['#e4e2dc', 'p', 'f'], 姬路: ['#d9e0e4', 'g', 'f'], 相生: ['#e4e2dc', 'p', 'f'], 岡山: ['#e2ded4', 'p', 'f'], 新倉敷: ['#e6e3dc', 'p', 'f'],
  福山: ['#d2cfc8', 'c', 'f'], 新尾道: ['#e8e6e1', 'p', 'v'], 三原: ['#cdcac2', 'c', 'f'], 東廣島: ['#e6e4de', 'p', 'f'], 廣島: ['#d3dbe1', 'g', 'f'], 新岩國: ['#e3e1db', 'p', 'v'], 德山: ['#b9c6cf', 'g', 'f'], 新山口: ['#b08a5e', 'w', 'f'],
  厚狹: ['#e5e3dd', 'p', 'f'], 新下關: ['#cdcac2', 'c', 'f'], 小倉: ['#d0cdc5', 'c', 'f'], 博多: ['#e7dfcf', 's', 'f'], 新鳥栖: ['#e8e6e1', 'p', 'v'], 久留米: ['#c5d1d9', 'g', 'f'], 筑後船小屋: ['#a8875f', 'w', 'f'], 新大牟田: ['#e6e4de', 'p', 'v'],
  新玉名: ['#e6e4de', 'p', 'f'], 熊本: ['#ecebe7', 'p', 'f'], 新八代: ['#e6e4de', 'p', 'f'], 新水俁: ['#d5dde2', 'g', 'v'], 出水: ['#cfccc4', 'c', 'f'], 川内: ['#e6e4de', 'p', 'f'], 鹿兒島中央: ['#d4dbe0', 'g', 'f'],
  武雄溫泉: ['#9d7b52', 'w', 'g'], 嬉野溫泉: ['#e8e6e1', 'p', 'v'], 新大村: ['#e6e4de', 'p', 'g'], 諫早: ['#cad5dc', 'g', 'f'], 長崎: ['#d6dde2', 'g', 'v'], 上野: ['#d9cfbd', 's', 'f'], 大宮: ['#cfccc5', 'c', 'f'], 小山: ['#cdcbc4', 'c', 'f'],
  宇都宮: ['#d2d0c9', 'c', 'f'], 那須鹽原: ['#e6e3dc', 'p', 'f'], 新白河: ['#e6e3dc', 'p', 'f'], 郡山: ['#e3e1db', 'p', 'f'], 福島: ['#cfccc4', 'c', 'f'], 白石藏王: ['#e6e3dc', 'p', 'f'], 仙台: ['#d6d3cb', 'c', 'f'], 古川: ['#e6e3dc', 'p', 'f'],
  栗駒高原: ['#e6e3dc', 'p', 'g'], 一之關: ['#e3e1db', 'p', 'f'], 水澤江刺: ['#e6e3dc', 'p', 'g'], 北上: ['#e3e1db', 'p', 'f'], 新花卷: ['#e6e3dc', 'p', 'g'], 盛岡: ['#b9a184', 's', 'f'], 岩手沼宮內: ['#e6e3dc', 'p', 'g'], 二戶: ['#e6e3dc', 'p', 'g'],
  八戶: ['#cfd8de', 'g', 'f'], 七戶十和田: ['#e6e3dc', 'p', 'g'], 新青森: ['#eceae6', 'p', 'g'], 奧津輕今別: ['#e6e3dc', 'p', 'g'], 木古內: ['#e6e3dc', 'p', 'g'], 新函館北斗: ['#e9e9e6', 'p', 'g'], 熊谷: ['#cfccc5', 'c', 'f'],
  本庄早稻田: ['#e6e3dc', 'p', 'f'], 高崎: ['#d0cdc6', 'c', 'f'], 上毛高原: ['#e6e3dc', 'p', 'g'], 越後湯澤: ['#e3e1db', 'p', 'g'], 浦佐: ['#e6e3dc', 'p', 'f'], 長岡: ['#cfccc5', 'c', 'f'], 燕三條: ['#cfccc5', 'c', 'f'], 新潟: ['#d2dbe1', 'g', 'f'],
  安中榛名: ['#e6e3dc', 'p', 'g'], 輕井澤: ['#a48460', 'w', 'g'], 佐久平: ['#e6e3dc', 'p', 'f'], 上田: ['#5e5a55', 'c', 'f'], 長野: ['#9c7b53', 'w', 'f'], 飯山: ['#a38359', 'w', 'g'], 上越妙高: ['#a68660', 'w', 'f'], 糸魚川: ['#e6e3dc', 'p', 'f'],
  黑部宇奈月溫泉: ['#e6e3dc', 'p', 'g'], 富山: ['#d5dde2', 'g', 'f'], 新高岡: ['#e6e3dc', 'p', 'f'], 金澤: ['#d3dbe0', 'g', 'f'], 小松: ['#cfd8de', 'g', 'f'], 加賀溫泉: ['#e3e1db', 'p', 'g'], 蘆原溫泉: ['#a8875f', 'w', 'g'], 福井: ['#d6dde2', 'g', 'f'],
  越前武生: ['#a48460', 'w', 'g'], 敦賀: ['#d2dbe1', 'g', 'f'], 米澤: ['#d9cfbd', 's', 'g'], 高畠: ['#e6e3dc', 'p', 'g'], 赤湯: ['#e6e3dc', 'p', 'g'], 上山溫泉: ['#e6e3dc', 'p', 'g'], 山形: ['#d0d9df', 'g', 'f'], 天童: ['#e6e3dc', 'p', 'g'],
  櫻桃東根: ['#e6e3dc', 'p', 'g'], 村山: ['#e6e3dc', 'p', 'f'], 大石田: ['#e6e3dc', 'p', 'g'], 新庄: ['#e6e3dc', 'p', 'f'], 雫石: ['#e6e3dc', 'p', 'g'], 田澤湖: ['#d4dce1', 'g', 'g'], 角館: ['#5a4a3c', 'w', 'g'], 大曲: ['#e6e3dc', 'p', 'f'], 秋田: ['#d3dbe0', 'g', 'f'] };
const HOV = { 京都駅ビル: [0, 60], 東京駅丸の内駅舎: [0, 22] };
const rgb = h => hexC(h, [.85, .84, .8]);
const MATS = { b: { win: [.22, .24, .27], ratio: .32, trim: [.93, .92, .88] }, s: { win: [.3, .34, .38], ratio: .38, trim: [.95, .94, .9] }, g: { win: [.34, .46, .56], ratio: .82, trim: null }, p: { win: [.32, .4, .48], ratio: .45, trim: null }, c: { win: [.3, .36, .42], ratio: .4, trim: null }, w: { win: [.3, .34, .38], ratio: .5, trim: null } };
function axisOf(W) { let cx = 0, cz = 0, n = W.length - 1; for (let i = 0; i < n; i++) { cx += W[i][0]; cz += W[i][1]; } cx /= n; cz /= n; let a = 0, b = 0, c = 0; for (let i = 0; i < n; i++) { const x = W[i][0] - cx, z = W[i][1] - cz; a += x * x; b += x * z; c += z * z; }
  const th = .5 * Math.atan2(2 * b, a - c), ux = Math.cos(th), uz = Math.sin(th); let l0 = 1e9, l1 = -1e9, w0 = 1e9, w1 = -1e9; for (let i = 0; i < n; i++) { const x = W[i][0] - cx, z = W[i][1] - cz, l = x * ux + z * uz, w = -x * uz + z * ux; l0 = Math.min(l0, l); l1 = Math.max(l1, l); w0 = Math.min(w0, w); w1 = Math.max(w1, w); }
  const P = (l, w) => [cx + ux * l - uz * w, cz + uz * l + ux * w]; return { cx, cz, ux, uz, l0, l1, w0, w1, P }; }
function styledBuilding(G, W, y0, y1, sty) { const [hex, m] = sty, wc = rgb(hex), M_ = MATS[m] || MATS.p, n = Math.max(1, Math.round((y1 - y0) / 4.2)), fh = (y1 - y0) / n;
  for (let i = 0; i < W.length - 1; i++) { const a = W[i], b = W[i + 1], L = Math.hypot(b[0] - a[0], b[1] - a[1]); if (L < .1) continue;
    if (m === 'w' || m === 'g') { // vertical rhythm: louvres / mullions every ~1.8 m
      const k = Math.max(1, Math.round(L / 1.8)); for (let j = 0; j < k; j++) { const u0 = j / k, u1 = (j + .78) / k, u2 = (j + 1) / k, A = [a[0] + (b[0] - a[0]) * u0, a[1] + (b[1] - a[1]) * u0], B = [a[0] + (b[0] - a[0]) * u1, a[1] + (b[1] - a[1]) * u1], C = [a[0] + (b[0] - a[0]) * u2, a[1] + (b[1] - a[1]) * u2];
        G.quad([A[0], y0, A[1]], [B[0], y0, B[1]], [B[0], y1, B[1]], [A[0], y1, A[1]], m === 'w' ? wc.map((v, q) => v * (.9 + .1 * (j % 2))) : M_.win); G.quad([B[0], y0, B[1]], [C[0], y0, C[1]], [C[0], y1, C[1]], [B[0], y1, B[1]], m === 'w' ? M_.win : wc); }
      if (m === 'g') for (let f = 1; f < n; f++) { const y = y0 + f * fh; G.quad([a[0], y - .25, a[1]], [b[0], y - .25, b[1]], [b[0], y + .25, b[1]], [a[0], y + .25, a[1]], wc); }
      continue; }
    for (let f = 0; f < n; f++) { const ya = y0 + f * fh, yw0 = ya + fh * (1 - M_.ratio) * .55, yw1 = yw0 + fh * M_.ratio, yb = ya + fh;
      G.quad([a[0], ya, a[1]], [b[0], ya, b[1]], [b[0], yw0, b[1]], [a[0], yw0, a[1]], wc);
      // individual windows for masonry, ribbon windows otherwise
      if (m === 'b' || m === 's') { const k = Math.max(1, Math.round(L / 3.2)); for (let j = 0; j < k; j++) { const u0 = j / k, u1 = (j + .35) / k, u2 = (j + .75) / k, u3 = (j + 1) / k, p = u => [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u], A = p(u0), B = p(u1), C = p(u2), D = p(u3);
          G.quad([A[0], yw0, A[1]], [B[0], yw0, B[1]], [B[0], yw1, B[1]], [A[0], yw1, A[1]], wc); G.quad([B[0], yw0, B[1]], [C[0], yw0, C[1]], [C[0], yw1, C[1]], [B[0], yw1, B[1]], M_.win); G.quad([C[0], yw0, C[1]], [D[0], yw0, D[1]], [D[0], yw1, D[1]], [C[0], yw1, C[1]], wc); } }
      else G.quad([a[0], yw0, a[1]], [b[0], yw0, b[1]], [b[0], yw1, b[1]], [a[0], yw1, a[1]], M_.win);
      G.quad([a[0], yw1, a[1]], [b[0], yw1, b[1]], [b[0], yb, b[1]], [a[0], yb, a[1]], M_.trim && f % 1 === 0 ? M_.trim : wc); } }
  // parapet + roof
  const ax = axisOf(W), rc = sty[3] ? rgb(sty[3]) : (m === 'g' ? [.62, .66, .7] : [.58, .58, .57]);
  const pts = W.slice(0, -1), tri = earcut(pts), s0 = G.p.length / 3; for (const p of pts) { G.p.push(p[0], y1, p[1]); G.c.push(...rc); } for (let i = 0; i < tri.length; i += 3) G.i.push(s0 + tri[i], s0 + tri[i + 2], s0 + tri[i + 1]);
  const r = sty[2], len = ax.l1 - ax.l0, wid = ax.w1 - ax.w0;
  if ((r === 'g' || r === 'v') && wid > 4 && wid < 120) { const H = r === 'g' ? Math.min(9, wid * .28) : Math.min(14, wid * .35), seg = r === 'g' ? 2 : 10, col = r === 'v' ? [.62, .72, .8] : rgb(sty[3] || (m === 'w' ? '#5b5550' : '#6c7278')), sec = [];
    for (let i = 0; i <= seg; i++) { const t = i / seg, w = ax.w0 + wid * t, h = r === 'g' ? H * (1 - Math.abs(2 * t - 1)) : H * Math.sin(Math.PI * t); sec.push([w, h]); }
    for (let i = 0; i < seg; i++) { const [w0, h0] = sec[i], [w1, h1] = sec[i + 1], A = ax.P(ax.l0, w0), B = ax.P(ax.l1, w0), C = ax.P(ax.l1, w1), D = ax.P(ax.l0, w1);
      G.quad([A[0], y1 + h0, A[1]], [B[0], y1 + h0, B[1]], [C[0], y1 + h1, C[1]], [D[0], y1 + h1, D[1]], col); }
    for (const l of [ax.l0, ax.l1]) for (let i = 0; i < seg; i++) { const [w0, h0] = sec[i], [w1, h1] = sec[i + 1], A = ax.P(l, w0), B = ax.P(l, w1); G.quad([A[0], y1, A[1]], [B[0], y1, B[1]], [B[0], y1 + h1, B[1]], [A[0], y1 + h0, A[1]], m === 'g' || r === 'v' ? [.5, .6, .68] : wc); } }
  return ax; }
function dome(G, cx, cz, y, r, h, col, seg = 12) { const rings = 6; for (let i = 0; i < rings; i++) { const a0 = i / rings * Math.PI / 2, a1 = (i + 1) / rings * Math.PI / 2;
    for (let j = 0; j < seg; j++) { const b0 = j / seg * Math.PI * 2, b1 = (j + 1) / seg * Math.PI * 2, p = (a, b) => [cx + Math.cos(b) * Math.cos(a) * r, y + Math.sin(a) * h, cz + Math.sin(b) * Math.cos(a) * r]; G.quad(p(a0, b0), p(a0, b1), p(a1, b1), p(a1, b0), col); } } }
function box(G, cx, cz, y0, y1, hw, hd, ang, col) { const c = Math.cos(ang), s = Math.sin(ang), P = (x, z) => [cx + x * c - z * s, cz + x * s + z * c], Q = [P(-hw, -hd), P(hw, -hd), P(hw, hd), P(-hw, hd), P(-hw, -hd)]; extrude(G, Q.map(q => [q[0], q[1]]), y0, y1, col, col.map(v => v * 1.05), 0, 0); }
function landmark(G, f, W, y0, y1) { const n = f.n;
  if (n === '東京駅丸の内駅舎') { const ax = axisOf(W), ends = [ax.l0 + 22, ax.l1 - 22]; for (const l of ends) { const [x, z] = ax.P(l, 0); box(G, x, z, y1, y1 + 6, 13, 13, Math.atan2(ax.uz, ax.ux), [.71, .34, .25]); dome(G, x, z, y1 + 6, 13.5, 14, [.26, .3, .28], 8); }
    const [x, z] = ax.P((ax.l0 + ax.l1) / 2, 0); box(G, x, z, y1, y1 + 5, 16, 10, Math.atan2(ax.uz, ax.ux), [.71, .34, .25]); dome(G, x, z, y1 + 5, 9, 7, [.26, .3, .28], 4); return true; }
  if (n === 'もてなしドーム') { const ax = axisOf(W), wid = ax.w1 - ax.w0, len = ax.l1 - ax.l0, seg = 14, col = [.66, .78, .86];
    for (let i = 0; i < seg; i++) for (let j = 0; j < seg; j++) { const p = (a, b) => { const t = a / seg, s = b / seg, l = ax.l0 + len * t, w = ax.w0 + wid * s, h = 29 * Math.sqrt(Math.max(0, Math.sin(Math.PI * t) * Math.sin(Math.PI * s))), q = ax.P(l, w); return [q[0], y0 - 4.6 + h, q[1]]; };
      G.quad(p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1), (i + j) % 2 ? col : col.map(v => v * .93)); } return true; }
  if (n === '鼓門') { const ax = axisOf(W), [cx, cz] = ax.P((ax.l0 + ax.l1) / 2, (ax.w0 + ax.w1) / 2), ang = Math.atan2(ax.uz, ax.ux), wood = [.45, .28, .16], base = y0 - 4.6;
    for (const sd of [-1, 1]) { const px = cx + Math.cos(ang) * 9 * sd, pz = cz + Math.sin(ang) * 9 * sd; for (let k = 0; k < 8; k++) { const tw = k / 8 * Math.PI * 2; for (let q = 0; q < 6; q++) { const y = base + q * 2.3, r = 2.6 - Math.sin(q / 5 * Math.PI) * .9, t2 = tw + q * .25; box(G, px + Math.cos(t2) * r, pz + Math.sin(t2) * r, y, y + 2.35, .3, .3, t2, wood); } } }
    box(G, cx, cz, base + 13.7, base + 14.6, 13, 3.4, ang, wood); box(G, cx, cz, base + 14.6, base + 15.2, 11, 2.6, ang, [.3, .2, .12]); return true; }
  return false; }
const LANDMARKS = [{ la: 31.584109, lo: 130.542662, fn: (G, x, z, g) => { // Amu Plaza Kagoshima Ferris wheel (diameter 60 m, top 91 m)
    const hub = g + 61, R = 30, n = 36, red = [.78, .16, .14], ang = 1.2, c = Math.cos(ang), s = Math.sin(ang), P = (u, v) => [x + u * c, hub + v, z + u * s];
    for (let i = 0; i < n; i++) { const a0 = i / n * Math.PI * 2, a1 = (i + 1) / n * Math.PI * 2; for (const d of [-1.2, 1.2]) { const A = P(Math.cos(a0) * R, Math.sin(a0) * R), B = P(Math.cos(a1) * R, Math.sin(a1) * R), off = [-s * d, 0, c * d];
        G.quad([A[0] + off[0], A[1] - .5, A[2] + off[2]], [B[0] + off[0], B[1] - .5, B[2] + off[2]], [B[0] + off[0], B[1] + .5, B[2] + off[2]], [A[0] + off[0], A[1] + .5, A[2] + off[2]], red); }
      if (i % 2 === 0) { const E = P(Math.cos(a0) * R, Math.sin(a0) * R); G.quad([x, hub - .2, z], [E[0], E[1] - .2, E[2]], [E[0], E[1] + .2, E[2]], [x, hub + .2, z], [.85, .85, .85]); box(G, E[0], E[2], E[1] - 3.4, E[1] - .6, 1.3, 1.3, ang, i % 6 ? [.9, .9, .9] : [.9, .3, .25]); } }
    for (const sd of [-1, 1]) box(G, x + Math.cos(ang) * 16 * sd, z + Math.sin(ang) * 16 * sd, g + 31, hub, .8, .8, ang, [.8, .8, .8]); } }];
function dSeg(px, pz, ax, az, bx, bz) { const dx = bx - ax, dz = bz - az, L = dx * dx + dz * dz || 1, t = Math.max(0, Math.min(1, ((px - ax) * dx + (pz - az) * dz) / L)); return Math.hypot(px - ax - dx * t, pz - az - dz * t); }
function segX(a, b, c, d) { const o = (p, q, r) => Math.sign((q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])); return o(a, b, c) !== o(a, b, d) && o(c, d, a) !== o(c, d, b); }
function hitsTrack(W, CORR) { let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (const p of W) { x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); z0 = Math.min(z0, p[1]); z1 = Math.max(z1, p[1]); }
  for (const s of CORR) { const r = s[4]; if (Math.max(s[0], s[2]) < x0 - r || Math.min(s[0], s[2]) > x1 + r || Math.max(s[1], s[3]) < z0 - r || Math.min(s[1], s[3]) > z1 + r) continue;
    let inA = false, inB = false; for (let i = 0, j = W.length - 2; i < W.length - 1; j = i++) { const a = W[i], b = W[j]; if ((a[1] > s[1]) !== (b[1] > s[1]) && s[0] < (b[0] - a[0]) * (s[1] - a[1]) / (b[1] - a[1]) + a[0]) inA = !inA; if ((a[1] > s[3]) !== (b[1] > s[3]) && s[2] < (b[0] - a[0]) * (s[3] - a[1]) / (b[1] - a[1]) + a[0]) inB = !inB; }
    if (inA || inB) return true;
    for (let i = 0; i < W.length - 1; i++) { const a = W[i], b = W[i + 1]; if (segX(a, b, [s[0], s[1]], [s[2], s[3]]) || dSeg(a[0], a[1], s[0], s[1], s[2], s[3]) < r || dSeg(s[0], s[1], a[0], a[1], b[0], b[1]) < r || dSeg(s[2], s[3], a[0], a[1], b[0], b[1]) < r) return true; } }
  return false; }
// ---------- shaping the ground to the line ----------
// which track samples run within reach of a z15 chunk (its own bucket and the eight round it), and whether a tunnel mouth is near
function trackNear(x, y) { const lines = new Map(); let portal = false;
  for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) { const L = BUCKET15.get((x + a) + ',' + (y + b)); if (!L) continue;
    for (const [k, list] of L) { const T = TRACK[k]; if (!T) continue; let set = lines.get(k); if (!set) lines.set(k, set = new Set());
      for (const i of list) { for (let d = -2; d <= 2; d++) if (i + d >= 0 && i + d < T.n) set.add(i + d);
        if (!a && !b && i + 1 < T.n && (T.t[i] === 2) !== (T.t[i + 1] === 2)) portal = true; } } }
  if (!lines.size) return null; for (const [k, set] of lines) lines.set(k, [...set].sort((p, q) => p - q)); return { lines, portal }; }
// cut the ground away in front of every open stretch (cuttings with sloping sides), lay earth over every tunnel and up to the top of
// each portal's headwall, then walk the drawn triangles and push any that still cover the track or cut through a tunnel tube
function conform(pos, hs, G, TN, TW) {
  const NG = G - 1, p0x = pos[0], p0z = pos[2], di = (pos[NG * 3] - p0x) / NG, dj = (pos[NG * G * 3 + 2] - p0z) / NG, cs = Math.min(Math.abs(di), Math.abs(dj));
  const OPEN = [], TUBE = [];
  for (const [k, ids] of TN.lines) { const T = TRACK[k], S = SAMP[k], mini = RAIL[k].mini, W = mini ? 2.6 : 6.2, R = mini ? 2.95 : 4.85, crown = mini ? 5.15 : 7.4;
    const fd = i => { let d = 1e9; for (let q = 0; q <= 40; q++) { if (i - q >= 0 && T.t[i - q] !== 2) { d = Math.min(d, q); break; } } for (let q = 0; q <= 40; q++) { if (i + q < T.n && T.t[i + q] !== 2) { d = Math.min(d, q); break; } } return d * T.step * 1000; };
    for (const i of ids) { if (i + 1 >= T.n) continue; const [ax, az] = TW(S.la[i], S.lo[i]), [bx, bz] = TW(S.la[i + 1], S.lo[i + 1]), sg = { ax, az, ay: T.z[i] / 10, bx, bz, by: T.z[i + 1] / 10, W, R, crown };
      if (T.t[i] === 2 && T.t[i + 1] === 2) { sg.fa = fd(i) - 25; sg.fb = fd(i + 1) - 25; sg.faceA = T.t[i - 1] !== 2 && i > 0; sg.faceB = i + 2 < T.n && T.t[i + 2] !== 2; TUBE.push(sg); }
      else { sg.faceB = T.t[i + 1] === 2; sg.faceA = T.t[i] === 2; OPEN.push(sg); } } }
  conform.tubes = TUBE; if (!OPEN.length && !TUBE.length) return null;
  const segPt = (g, px, pz) => { const dx = g.bx - g.ax, dz = g.bz - g.az, L2 = dx * dx + dz * dz || 1, t = ((px - g.ax) * dx + (pz - g.az) * dz) / L2, u = Math.max(0, Math.min(1, t)), qx = g.ax + dx * u, qz = g.az + dz * u;
    return { t, u, d: Math.hypot(px - qx, pz - qz), y: g.ay + (g.by - g.ay) * u }; };
  // 1. by distance: earth over tunnels (to the headwall top near a mouth, never in front of it), then cuttings, which win
  const nat = Float32Array.from(hs), around = (g, r, fn) => { const x0 = Math.min(g.ax, g.bx) - r, x1 = Math.max(g.ax, g.bx) + r, z0 = Math.min(g.az, g.bz) - r, z1 = Math.max(g.az, g.bz) + r;
    let i0 = Math.floor((x0 - p0x) / di), i1 = Math.ceil((x1 - p0x) / di), j0 = Math.floor((z0 - p0z) / dj), j1 = Math.ceil((z1 - p0z) / dj); if (i0 > i1) [i0, i1] = [i1, i0]; if (j0 > j1) [j0, j1] = [j1, j0];
    for (let j = Math.max(0, j0); j <= Math.min(NG, j1); j++) for (let i = Math.max(0, i0); i <= Math.min(NG, i1); i++) fn(j * G + i); };
  for (const g of TUBE) around(g, g.R + 30, v => { const q = segPt(g, pos[v * 3], pos[v * 3 + 2]); if (q.d > g.R + 30) return; if ((g.faceA && q.t < 0) || (g.faceB && q.t > 1)) return; // in front of the mouth
    const f = Math.max(0, g.fa + (g.fb - g.fa) * q.u); let need = -1e9;
    if (nat[v] > q.y - 1.5 || f < 40) need = q.y + g.crown + 1 - Math.max(0, q.d - g.R - 2) * .7;
    if (f < 40) need = Math.max(need, q.y + 11.3 - Math.max(0, q.d - 10) * .7 - Math.max(0, f - 25) * .3);
    if (need > hs[v]) hs[v] = need; });
  for (const g of OPEN) around(g, g.W + 60, v => { const q = segPt(g, pos[v * 3], pos[v * 3 + 2]); if (q.d > g.W + 60) return; if ((g.faceB && q.t > 1) || (g.faceA && q.t < 0)) return; /* past the headwall: that is the hill */ const lim = q.y - .6 + Math.max(0, q.d - g.W - 4) * .45; if (lim < hs[v]) hs[v] = lim; });
  // 2. by triangle: no drawn triangle over the track bed, none through a tube
  const pin = new Uint8Array(G * G), tri = (px, pz) => { const fi = (px - p0x) / di, fj = (pz - p0z) / dj; if (!(fi >= 0 && fj >= 0 && fi <= NG && fj <= NG)) return null;
    const i = Math.min(NG - 1, Math.floor(fi)), j = Math.min(NG - 1, Math.floor(fj)), u = fi - i, w = fj - j, a = j * G + i;
    const V = u + w <= 1 ? [a, a + 1, a + G] : [a + G + 1, a + G, a + 1], h = u + w <= 1 ? hs[a] + u * (hs[a + 1] - hs[a]) + w * (hs[a + G] - hs[a]) : hs[a + G + 1] + (1 - u) * (hs[a + G] - hs[a + G + 1]) + (1 - w) * (hs[a + 1] - hs[a + G + 1]); return { V, h }; };
  const pts = (g, half, fn) => { const dx = g.bx - g.ax, dz = g.bz - g.az, L = Math.hypot(dx, dz) || 1, rx = -dz / L, rz = dx / L, na = Math.max(2, Math.ceil(L / (cs * .4))), nw = Math.max(2, Math.ceil(2 * half / (cs * .4)));
    for (let a = 0; a <= na; a++) { const u = a / na, cx = g.ax + dx * u, cz = g.az + dz * u, y = g.ay + (g.by - g.ay) * u; for (let b = 0; b <= nw; b++) { const w = -half + 2 * half * b / nw; fn(cx + rx * w, cz + rz * w, y, u); } } };
  for (let it = 0; it < 8; it++) { let ch = 0;
    for (const g of TUBE) pts(g, g.R, (px, pz, y, u) => { const t = tri(px, pz); if (!t || t.h <= y - .3 || t.h >= y + g.crown + .2) return; const f = Math.max(0, g.fa + (g.fb - g.fa) * u);
      for (const v of t.V) if (!pin[v] && hs[v] < y + g.crown + 1) { hs[v] = y + g.crown + 1; ch++; } });
    for (const g of OPEN) pts(g, g.W - .1, (px, pz, y) => { const t = tri(px, pz); if (!t || t.h <= y + .3) return; for (const v of t.V) if (hs[v] > y - .6) { hs[v] = y - .6; pin[v] = 1; ch++; } });
    if (!ch) break; }
  for (let v = 0; v < G * G; v++) pos[v * 3 + 1] = hs[v];
  // what is left (a triangle that must stay low for the track in front of a mouth but reaches a few metres past the headwall) is cut
  // out of the ground when drawn: tube stretches whose volume the terrain shader discards [ax, ay, az, R, bx, by, bz, wall height]
  const cut = []; let last = null; for (const g of TUBE) { let bad = false; pts(g, g.R, (px, pz, y) => { if (bad) return; const t = tri(px, pz); if (t && t.h > y - .3 && t.h < y + g.crown + .2) bad = true; });
    if (!bad) { last = null; continue; }
    // join a run of bad stretches along one straight-ish tube into one, so a whole chunk fits the shader's 24 slots
    if (last && last.bx === g.ax && last.bz === g.az && last.R === g.R) { const d1x = last.bx - last.ax, d1z = last.bz - last.az, d2x = g.bx - g.ax, d2z = g.bz - g.az, L1 = Math.hypot(d1x, d1z), L2 = Math.hypot(d2x, d2z);
      if ((d1x * d2x + d1z * d2z) / (L1 * L2 || 1) > .9995 && L1 + L2 < 160) { last.bx = g.bx; last.by = g.by; last.bz = g.bz; continue; } }
    last = { ...g }; cut.push(last); }
  if (!cut.length) return null; const out = new Float32Array(Math.min(24, cut.length) * 8); cut.slice(0, 24).forEach((g, q) => out.set([g.ax, g.ay, g.az, g.R, g.bx, g.by, g.bz, g.crown - g.R], q * 8)); return out; }
// ---------- ordinary buildings: Japanese houses, flats, shops, offices, factories, farmhouses ----------
// A facade texture is one bay wide and one storey high; every wall gets a whole number of bays and every building a whole number of
// storeys, so each window sits inside its floor and never runs round a corner or into the eaves. Low buildings get pitched roofs:
// 切妻 gable, 寄棟 hip, 片流れ shed, 入母屋 hip-and-gable on farmhouses, a hip laid round any footprint that is not a rectangle.
// facades: 0 house siding, 1 house render, 2 front door, 3 apartment balcony, 4 mansion balcony, 5 office / small building,
// 6 shopfront, 7 glass curtain wall, 8 factory sheeting, 9 farmhouse (boards and plaster). roofs: 0 clay tile, 1 slate, 2 metal
const c3 = h => [parseInt(h.slice(1, 3), 16) / 255, parseInt(h.slice(3, 5), 16) / 255, parseInt(h.slice(5, 7), 16) / 255];
const HSH = (h, k) => (Math.imul((h ^ Math.imul(k + 1, 0x9e3779b1)) >>> 0, 0x85ebca6b) >>> 0) % 100003 / 100003;
const pickL = (L, r) => L[Math.min(L.length - 1, Math.floor(r * L.length))];
const pickW = (W, r) => { let s = 0; for (const [w, v] of W) { s += w; if (r < s) return v; } return W[W.length - 1][1]; };
// roof finishes [texture, colours]; the textures are near white, so a colour here is what is seen
const RFN = { kgrey: [0, ['#5d6267', '#686c71', '#55595e', '#62615e']], kblack: [0, ['#2c2f33', '#33363a', '#282b2f']], kblue: [0, ['#3e4f62', '#47596b']],
  youga: [0, ['#9b5b3d', '#a76b47', '#8a5038']], slate: [1, ['#3e4145', '#4a4038', '#3c4944', '#46505c', '#595048', '#36383b']],
  mdark: [2, ['#3a3d41', '#4a4c4f', '#524e48', '#2f3438']], msilver: [2, ['#8b9197', '#9aa0a5']], mcolor: [2, ['#8d3a2e', '#3c5e85', '#3e6d4e', '#6a4935', '#7b2e29', '#2e567d', '#55606b']],
  mfact: [2, ['#9aa3a8', '#7f95a3', '#8ba08f', '#a9adb0', '#b4b0a6']] };
// which finishes each region uses (weights); north of the Tsugaru strait coloured metal and almost no tile, Tohoku and the snow
// country mostly metal too, Hokuriku black glazed tile, the rest grey tile, slate and metal
const RMIX = { std: [[.3, 'kgrey'], [.31, 'slate'], [.2, 'mdark'], [.07, 'youga'], [.05, 'msilver'], [.07, 'kblue']],
  hkr: [[.58, 'kblack'], [.15, 'slate'], [.15, 'mdark'], [.12, 'kgrey']], snow: [[.42, 'mcolor'], [.22, 'mdark'], [.14, 'slate'], [.1, 'kgrey'], [.12, 'kblack']],
  hok: [[.62, 'mcolor'], [.26, 'mdark'], [.12, 'slate']] };
const FMIX = { std: [[.62, 'kgrey'], [.12, 'kblack'], [.26, 'mcolor']], hkr: [[.85, 'kblack'], [.15, 'kgrey']], snow: [[.62, 'mcolor'], [.38, 'kblack']], hok: [[1, 'mcolor']] };
const WALL = { house: ['#f3f0ea', '#ece4d4', '#ded7cb', '#cdc8bf', '#c2b198', '#93806b', '#6a6865', '#e6ddcc', '#d8cfbf', '#f7f5f0', '#b9b2a6', '#e9d9c0'],
  apt: ['#f0ece4', '#e7dece', '#d9d0c1', '#cbbca6', '#c3c8ca', '#e2d6c3'], man: ['#ebe7df', '#dfd8cb', '#cfc1ab', '#c2bcb3', '#e4ded2', '#ad9a86', '#d5d2cc'],
  com: ['#dcd7ce', '#cbb9a1', '#b8b5ae', '#e2ded6', '#a3a09a', '#c9cdce', '#d8c9b4'], off: ['#cad7e1', '#b9cad6', '#d6dee4', '#acbbc6', '#c4cbcf'],
  fac: ['#d6d8d5', '#bcc7cd', '#cbd1c8', '#e2dfd7', '#aab8c0', '#c9c2b4'], farm: ['#f2ede2', '#ebe3d2', '#f6f2ea'] };
// bay width, storey height, ground-floor facade, facade
const KIND = { house: [3, 2.8, -1, 0], house2: [3, 2.8, -1, 1], apt: [3.4, 2.85, -1, 3], man: [3.3, 3, -1, 4], com: [3.2, 3.4, 6, 5], off: [3, 3.8, -1, 7],
  shop: [3.2, 3.6, 6, 5], fac: [6, 6, -1, 8], farm: [3.2, 3, -1, 9], shed: [3, 2.3, -1, 0] };
function regionOf(la, lo) { if (la > 41.3) return 'hok'; if (la > 37.7 || (la > 36.55 && lo > 137.6 && lo < 139.6)) return 'snow';
  if (la > 35.55 && la < 37.3 && lo > 135.7 && lo < 137.6) return 'hkr'; return 'std'; }
// how built-up the neighbourhood is (about 450 m square): 2 city centre, 1 town and suburb, 0 countryside
function densOf(V, la, lo) { if (!V.den) { const D = V.den = new Map(); for (const b of V.B) { const [px, py] = mercPx(b.c[0], b.c[1]), k = Math.floor(px / 5) + ',' + Math.floor(py / 5); let e = D.get(k); if (!e) D.set(k, e = [0, 0]); e[0]++; if (b.h - b.mh > 12) e[1]++; } }
  const [px, py] = mercPx(la, lo), X = Math.floor(px / 5), Y = Math.floor(py / 5); let n = 0, t = 0; for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) { const e = V.den.get((X + i) + ',' + (Y + j)); if (e) { n += e[0]; t += e[1]; } }
  return t >= 25 || (t >= 10 && n >= 600) ? 2 : n >= 200 ? 1 : 0; }
// footprint helpers (world x,z; open rings)
const areaP = P => { let a = 0; for (let i = 0; i < P.length; i++) { const p = P[i], q = P[(i + 1) % P.length]; a += p[0] * q[1] - q[0] * p[1]; } return a / 2; };
function simpP(P) { let Q = P.slice(); for (let pass = 0; pass < 3; pass++) { const R = []; for (let i = 0; i < Q.length; i++) { const a = Q[(i + Q.length - 1) % Q.length], b = Q[i], c = Q[(i + 1) % Q.length];
      const ux = b[0] - a[0], uz = b[1] - a[1], vx = c[0] - b[0], vz = c[1] - b[1], la = Math.hypot(ux, uz), lb = Math.hypot(vx, vz); if (la < .35) continue; if (la * lb > 0 && Math.abs(ux * vz - uz * vx) / (la * lb) < .06 && ux * vx + uz * vz > 0) continue; R.push(b); }
    if (R.length < 3 || R.length === Q.length) { if (R.length >= 3) Q = R; break; } Q = R; } return Q; }
function obbOf(P) { let best = null; for (let i = 0; i < P.length; i++) { const a = P[i], b = P[(i + 1) % P.length], L = Math.hypot(b[0] - a[0], b[1] - a[1]); if (L < .4) continue; const ux = (b[0] - a[0]) / L, uz = (b[1] - a[1]) / L;
    let s0 = 1e9, s1 = -1e9, t0 = 1e9, t1 = -1e9; for (const p of P) { const s = p[0] * ux + p[1] * uz, t = -p[0] * uz + p[1] * ux; s0 = Math.min(s0, s); s1 = Math.max(s1, s); t0 = Math.min(t0, t); t1 = Math.max(t1, t); }
    const ar = (s1 - s0) * (t1 - t0); if (!best || ar < best.ar) best = { ar, ux, uz, s0, s1, t0, t1 }; }
  if (!best) return null; let { ux, uz, s0, s1, t0, t1 } = best; const cs = (s0 + s1) / 2, ct = (t0 + t1) / 2, cx = cs * ux - ct * uz, cz = cs * uz + ct * ux; let L = s1 - s0, W = t1 - t0;
  if (W > L) { [L, W] = [W, L]; [ux, uz] = [-uz, ux]; } return { cx, cz, ux, uz, L, W, ar: best.ar }; }
// inward offset by d (outward for d < 0), mitred; null when the ring would fold over itself
function insetP(P, d) { const s = Math.sign(areaP(P)) || 1, n = P.length, N = []; for (let i = 0; i < n; i++) { const a = P[i], b = P[(i + 1) % n], L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; N.push([-(b[1] - a[1]) / L * s, (b[0] - a[0]) / L * s]); }
  const Q = []; for (let i = 0; i < n; i++) { const n1 = N[(i + n - 1) % n], n2 = N[i], k = 1 + n1[0] * n2[0] + n1[1] * n2[1]; if (k < .3) return null; Q.push([P[i][0] + (n1[0] + n2[0]) / k * d, P[i][1] + (n1[1] + n2[1]) / k * d]); }
  for (let i = 0; i < n; i++) { const a = P[i], b = P[(i + 1) % n], c = Q[i], e = Q[(i + 1) % n], ex = b[0] - a[0], ez = b[1] - a[1], fx = e[0] - c[0], fz = e[1] - c[1]; if (ex * fx + ez * fz < .05 * (ex * ex + ez * ez)) return null; }
  return Q; }
// a convex polygon, its normal turned toward dir; uv (optional) from a plane basis: u along e1, v across it, 1 unit per sc metres
// ---------- snow lying on roofs, wall tops and road sides ----------
// Shapes are made once with a share of the snow depth at every corner (sw); the picture card lifts them by the depth of the day, so the
// snow on a roof is as thick as it should be at that height and date. Edges are rounded and bulge a little over the eaves
class Snow { constructor() { this.p = []; this.i = []; this.w = []; this.f = []; } // f: height used only to work out the shading
  v(x, y, z, w) { this.p.push(x, y, z); this.w.push(w); return this.w.length - 1; }
  tri(a, b, c, dx, dy, dz) { const p = this.p, w = this.w, q = k => [p[k * 3], p[k * 3 + 1] + w[k] * .8, p[k * 3 + 2]], A = q(a), B = q(b), C = q(c), ux = B[0] - A[0], uy = B[1] - A[1], uz = B[2] - A[2], vx = C[0] - A[0], vy = C[1] - A[1], vz = C[2] - A[2];
    if ((uy * vz - uz * vy) * dx + (uz * vx - ux * vz) * dy + (ux * vy - uy * vx) * dz < 0) this.i.push(a, c, b); else this.i.push(a, b, c); }
  quad(a, b, c, d, dx, dy, dz) { this.tri(a, b, c, dx, dy, dz); this.tri(a, c, d, dx, dy, dz); }
  out() { const n = this.w.length, d = new Float32Array(this.p), g = { p: [], c: [], i: this.i, u: [] }; for (let k = 0; k < n; k++) d[k * 3 + 1] += this.w[k] * .8; const G = new Geo(); G.p = Array.from(d); G.i = this.i; const o = G.out(), N = new Int8Array(n * 3), W = new Uint8Array(n); for (let k = 0; k < n * 3; k++) N[k] = Math.round(o.n[k] * 127); for (let k = 0; k < n; k++) W[k] = Math.max(0, Math.min(255, Math.round(this.w[k] / 1.6 * 255)));
    o.bb[4] += 1; o.bs[3] += 1.5; return { p: new Float32Array(this.p), n: N, sw: W, i: n < 65536 ? Uint16Array.from(this.i) : new Uint32Array(this.i), bb: o.bb, bs: o.bs }; } }
// caps on the roof polygons of one building; an edge that belongs to one polygon only is a free edge (eaves, gable), the others are ridges and hips
function capRoof(SG, polys, w0) { const K = p => Math.round(p[0] * 20) + ',' + Math.round(p[1] * 20) + ',' + Math.round(p[2] * 20), cnt = new Map(), ek = (a, b) => { const x = K(a), y = K(b); return x < y ? x + '|' + y : y + '|' + x; };
  for (const P of polys) for (let i = 0; i < P.length; i++) { const k = ek(P[i], P[(i + 1) % P.length]); cnt.set(k, (cnt.get(k) || 0) + 1); }
  for (const P of polys) { const n = P.length; let nx = 0, ny = 0, nz = 0, ar = 0; for (let i = 0; i < n; i++) { const a = P[i], b = P[(i + 1) % n]; nx += (a[1] - b[1]) * (a[2] + b[2]); ny += (a[2] - b[2]) * (a[0] + b[0]); nz += (a[0] - b[0]) * (a[1] + b[1]); ar += a[0] * b[2] - b[0] * a[2]; } const l = Math.hypot(nx, ny, nz); if (l < .5) continue; if (ny < 0) { nx = -nx; ny = -ny; nz = -nz; } if (ny / l < .4) continue;
    const s = Math.sign(ar) || 1, free = P.map((a, i) => cnt.get(ek(a, P[(i + 1) % n])) === 1), mx = Math.min(1, Math.sqrt(Math.abs(ar) / 2) * .22 / .5), Y = (x, z) => P[0][1] - (nx * (x - P[0][0]) + nz * (z - P[0][2])) / ny;
    const ring = e => P.map((a, i) => { const h = P[(i + n - 1) % n], b = P[(i + 1) % n], e0 = free[(i + n - 1) % n] ? e : 0, e1 = free[i] ? e : 0; if (!e0 && !e1) return [a[0], a[2]]; let ax = a[0] - h[0], az = a[2] - h[2], bx = b[0] - a[0], bz = b[2] - a[2]; const la = Math.hypot(ax, az) || 1, lb = Math.hypot(bx, bz) || 1; ax /= la; az /= la; bx /= lb; bz /= lb; // inward normal of an edge (dx,dz): (-dz,dx)*s
      const D = ax * bz - az * bx; if (Math.abs(D) < .08) return [a[0] - az * s * Math.max(e0, e1), a[2] + ax * s * Math.max(e0, e1)]; const px = a[0] - az * s * e0, pz = a[2] + ax * s * e0, qx = a[0] - bz * s * e1, qz = a[2] + bx * s * e1, t = ((qx - px) * bz - (qz - pz) * bx) / D; return Math.abs(t) > 3 ? [a[0], a[2]] : [px + ax * t, pz + az * t]; });
    const touch = P.map((_, i) => free[i] || free[(i + n - 1) % n]), R = [[-.05, 0, -.03], [-.09, .6, 0], [.14 * mx, .9, 0], [.5 * mx, 1, 0]].map(([e, w, dy]) => ring(e).map((q, i) => SG.v(q[0], Y(q[0], q[1]) + dy, q[1], (touch[i] ? w : 1) * w0)));
    for (let i = 0; i < n; i++) if (free[i]) { const j = (i + 1) % n, ex = P[j][0] - P[i][0], ez = P[j][2] - P[i][2], ox = ez * s, oz = -ex * s; for (let k = 0; k < 3; k++) SG.quad(R[k][i], R[k][j], R[k + 1][j], R[k + 1][i], ox, k ? Math.hypot(ox, oz) * k : 0, oz); }
    const T = earcut(R[3].map(k => [SG.p[k * 3], SG.p[k * 3 + 2]])); for (let i = 0; i < T.length; i += 3) SG.tri(R[3][T[i]], R[3][T[i + 1]], R[3][T[i + 2]], 0, 1, 0); } }
// a ridge of snow along a line: prof = [across m, height m added, share of the depth]; at(j) gives centre, unit across, height of station j
function capLine(SG, n, at, prof, wf) { let prev = null; for (let j = 0; j <= n; j++) { const q = at(j); if (!q) { prev = null; continue; } const row = prof.map((v, m) => { const x = q[0] + q[3] * v[0], z = q[2] + q[4] * v[0]; return SG.v(x, q[1] + v[1], z, v[2] * (wf ? wf(x, z, j, m) : 1)); }); if (prev) for (let m = 0; m < prof.length - 1; m++) SG.quad(prev[m], row[m], row[m + 1], prev[m + 1], 0, 1, 0); prev = row; } }
const RGC = []; // roof polygons set aside before the ridge tiles are added
function polyF(g, P, col, dir, e1, sc) { if (g.cap) g.cap.push(P); let nx = 0, ny = 0, nz = 0; for (let i = 0; i < P.length; i++) { const a = P[i], b = P[(i + 1) % P.length]; nx += (a[1] - b[1]) * (a[2] + b[2]); ny += (a[2] - b[2]) * (a[0] + b[0]); nz += (a[0] - b[0]) * (a[1] + b[1]); }
  if (nx * dir[0] + ny * dir[1] + nz * dir[2] > 0) P = P.slice().reverse(); // the fan below faces against Newell's normal of the order given
  const s = g.p.length / 3; for (const p of P) { g.p.push(p[0], p[1], p[2]); g.c.push(col[0], col[1], col[2]); }
  if (e1) { const l = Math.hypot(nx, ny, nz) || 1, Nn = [nx / l, ny / l, nz / l]; let e2 = [Nn[1] * e1[2] - Nn[2] * e1[1], Nn[2] * e1[0] - Nn[0] * e1[2], Nn[0] * e1[1] - Nn[1] * e1[0]]; if (e2[1] < 0) e2 = e2.map(v => -v);
    for (const p of P) g.u.push((p[0] * e1[0] + p[1] * e1[1] + p[2] * e1[2]) / sc, (p[0] * e2[0] + p[1] * e2[1] + p[2] * e2[2]) / sc); }
  for (let i = 1; i < P.length - 1; i++) g.i.push(s, s + i + 1, s + i); }
// a wall quad with explicit uv (u along the wall, v up)
function wallQ(g, A, B, ya, yb, u0, u1, va, vb, col, out) { const s = g.p.length / 3, P = [[A[0], ya, A[1]], [B[0], ya, B[1]], [B[0], yb, B[1]], [A[0], yb, A[1]]], U = [u0, va, u1, va, u1, vb, u0, vb];
  const ex = B[0] - A[0], ez = B[1] - A[1], flip = ez * out[0] - ex * out[1] < 0; // the quad below faces (ez, -ex)
  const o = flip ? [0, 3, 2, 1] : [0, 1, 2, 3]; for (const k of o) { g.p.push(...P[k]); g.c.push(...col); if (!g.noUV) g.u.push(U[k * 2], U[k * 2 + 1]); } g.i.push(s, s + 2, s + 1, s, s + 3, s + 2); }
// style of one building from its size, height, neighbourhood and region; r(k) is a stable random number per building
function jpStyle(A, ht, low, dens, reg, r) { let kind, roof = 'flat', fin = null, n = 1, pitch = .5, door = false, noWin = false;
  const rm = RMIX[reg];
  if (low) {
    if (A < 24) { kind = 'shed'; roof = 'shed'; fin = pickW([[.4, 'msilver'], [.35, 'mdark'], [.25, 'mcolor']], r(1)); pitch = .18; noWin = true; }
    else if (A < 165 && !(dens === 0 && A > 105 && r(2) < .55)) { kind = r(3) < .62 ? 'house' : 'house2'; door = true;
      n = dens === 2 ? (r(4) < .3 ? 3 : 2) : dens === 0 && r(4) < .22 ? 1 : A < 40 && dens === 2 ? 3 : 2;
      const rr = r(5); fin = pickW(rm, r(6));
      if (reg === 'hok') { roof = rr < .38 ? 'flat' : rr < .85 ? 'gable' : 'shed'; pitch = .6; }
      else if (reg === 'snow') { roof = rr < .62 ? 'gable' : rr < .82 ? 'hip' : rr < .92 ? 'shed' : 'irimoya'; pitch = .55; }
      else if (dens === 2 && n === 3) { roof = rr < .45 ? 'shed' : rr < .75 ? 'flat' : 'gable'; pitch = .3; }
      else { roof = rr < .44 ? 'gable' : rr < .8 ? 'hip' : rr < .93 ? 'shed' : 'irimoya'; pitch = roof === 'shed' ? .25 : RFN[fin][0] === 0 ? .5 : .42; } }
    else if (A < 480 && (dens === 0 || (dens === 1 && A < 300 && r(7) < .25))) { kind = 'farm'; n = r(8) < .45 ? 1 : 2; roof = r(9) < .62 ? 'irimoya' : r(9) < .88 ? 'hip' : 'gable'; fin = pickW(FMIX[reg], r(10)); pitch = reg === 'hok' || reg === 'snow' ? .62 : .55; }
    else if (A < 480) { if (dens === 2 && r(11) < .55) { kind = 'shop'; n = r(12) < .5 ? 2 : 3; }
      else { kind = 'apt'; n = r(12) < .7 ? 2 : 3; const rr = r(13); roof = reg === 'hok' ? (rr < .6 ? 'flat' : 'gable') : rr < .4 ? 'flat' : rr < .7 ? 'hip' : 'gable'; fin = pickW([[.5, 'slate'], [.3, 'mdark'], [.2, reg === 'hkr' ? 'kblack' : 'kgrey']], r(14)); pitch = .35; } }
    else if (A < 1600) { if (dens === 2) { kind = 'com'; n = r(15) < .4 ? 2 : 3; }
      else if (r(16) < .55) { kind = 'fac'; n = 1; roof = 'gable'; fin = pickW([[.8, 'mfact'], [.2, 'msilver']], r(17)); pitch = .12; }
      else { kind = r(18) < .55 ? 'apt' : 'shop'; n = kind === 'apt' ? 3 : 1; } }
    else { kind = dens === 2 && r(19) < .7 ? 'com' : 'fac'; n = kind === 'fac' ? 1 : 2; if (kind === 'fac') { roof = 'gable'; fin = pickW([[.8, 'mfact'], [.2, 'msilver']], r(17)); pitch = .1; } } }
  else if (ht <= 21) kind = dens === 2 ? (r(20) < .55 ? 'com' : 'man') : r(20) < .75 ? 'man' : 'com';
  else kind = (dens === 2 && r(21) < .6) || A > 3000 ? 'off' : 'man';
  const [bw, fh, gf, fac] = KIND[kind], wc = c3(pickL(WALL[kind === 'house2' || kind === 'shed' ? 'house' : kind === 'shop' ? 'com' : kind], r(22)));
  return { kind, bw, fh, gf: kind === 'com' ? (dens === 2 || r(23) < .5 ? 6 : -1) : gf, fac, n, roof, fin, pitch, door, noWin, wc, rc: fin ? c3(pickL(RFN[fin][1], r(24))) : null, rt: fin ? RFN[fin][0] : 0 }; }
// ---------- houses modelled in Blender (houses/, houses.js): which one stands on this outline, which way it looks, in what colours ----------
// ---------- the track (drawn by track.js, whose pictures are 4.6 m across) ----------
let T3K = false; const TW_ = 4.6, FOOT = -.3, RT = .34, PAT = [43 / 8, 5, 5, 5, 5]; // FOOT: the floor the track stands on, against the line's height; RT: top of the rails; PAT: patterns in 25 m (ballast), metres (slabs, deck)
// corners: p, across-the-track direction td, tk = [across 0..1, along in patterns, what (0-3 kind of bed, 4 deck, 8 + part + 8 * bed the rails), metres from the middle of the rail]
const FARD = [.5, .5, .5], FARB = [[.13, .112, .095], [.2, .18, .15], [.27, .25, .22], [.26, .245, .218]]; // from far away: the pictures' own mean colours
class Track { constructor() { this.p = []; this.i = []; this.k = []; this.d = []; this.seg = []; }
  // a strip from cross-section A to B (back: its good side is the other one; it must be right, the shadows start there); [wa, ya] and [wb, yb] are its two edges there, u0 and u1 where in the picture they lie, o0 and o1 for rails
  strip(A, B, a0, y0, a1, y1, b0, z0, b1, z1, ly, u0, u1, va, vb, o0 = 0, o1 = 0, back = false) { const s = this.p.length / 3; for (const [Q, w, y, u, v, o] of [[A, a0, y0, u0, va, o0], [B, b0, z0, u0, vb, o0], [B, b1, z1, u1, vb, o1], [A, a1, y1, u1, va, o1]]) { this.p.push(Q[0] + Q[3] * w, Q[1] + y, Q[2] + Q[4] * w); this.k.push(u, v, ly, o); this.d.push(Q[3], Q[4]); } back ? this.i.push(s, s + 1, s + 2, s, s + 2, s + 3) : this.i.push(s, s + 2, s + 1, s, s + 3, s + 2); }
  // both rails (60 kg, 174 mm high, 65 mm head) of a track whose middle runs from wa to wb; guard: the angle irons against derailment on the Tokaido Shinkansen
  rails(A, B, wa, wb, bed, m, guard, gw = .75) { for (const s of [1, -1]) { const q = (o0, h0, o1, h1, part, e) => this.strip(A, B, wa + s * gw + o0, RT + h0, wa + s * gw + o1, RT + h1, wb + s * gw + o0, RT + h0, wb + s * gw + o1, RT + h1, 8 + part + 8 * bed, -s * Math.sign(o0 || 1), -s * Math.sign(o1 || 1), m, m + 25, o0, o1, e < 0);
      q(-.0325, 0, .0325, 0, 0); if (gw < .7) { for (const e of [1, -1]) q(.0325 * e, 0, .055 * e, -.16, 2, e); continue; } /* the other lines' yard tracks, never seen from close by */ for (const e of [1, -1]) { q(.0325 * e, 0, .0325 * e, -.038, 1, e); q(.0325 * e, -.038, .009 * e, -.05, 1, e); q(.009 * e, -.05, .009 * e, -.148, 2, e); q(.009 * e, -.148, .0725 * e, -.166, 3, e); }
      if (guard) { const g = (o0, h0, o1, h1, part, e) => this.strip(A, B, wa + s * (.75 - o0), RT + h0, wa + s * (.75 - o1), RT + h1, wb + s * (.75 - o0), RT + h0, wb + s * (.75 - o1), RT + h1, 8 + part + 8 * bed, 0, 0, m, m + 25, 0, 0, e * s < 0); g(.1125, .02, .2, .02, 4, -1); g(.1125, .02, .1125, -.12, 5, 1); g(.2, .02, .2, -.004, 5, -1); } } }
  // the bed of one track; ha, hb: room to the left and right of it (half the way to the next track), at A and at B
  bed(A, B, wa, wb, la, ra, lb, rb, bed, va, vb) { let back = false; const P = (x0, y0, x1, y1, X0, Y0, X1, Y1, u0, u1) => this.strip(A, B, wa + x0, y0, wa + x1, y1, wb + X0, Y0, wb + X1, Y1, bed, .5 + u0 / TW_, .5 + u1 / TW_, va, vb, 0, 0, back);
    for (const [s, ha, hb] of [[1, ra, rb], [-1, la, lb]]) { back = s < 0; if (!bed) { const T = .135, f = h => { const e = Math.min(h, 2.35), k = Math.max(0, Math.min(1, (h - 2.3) / .7)); return [Math.min(h, 1.65), e, -.05 + (FOOT + .05) * k]; }, [a, ea, ya] = f(ha), [b, eb, yb] = f(hb); P(0, T, s * a, T, 0, T, s * b, T, 0, s * 1.65 * Math.max(a, b) / 1.65); if (ea > a || eb > b) P(s * a, T, s * ea, ya, s * b, T, s * eb, yb, s * 1.65, s * 2.3); }
      else { const t = .126, l = -.114, a = Math.min(ha, 1.17), b = Math.min(hb, 1.17); P(0, t, s * a, t, 0, t, s * b, t, 0, s * 1.17); if (ha <= 1.2 || hb <= 1.2) continue; P(s * a, t, s * a, l, s * b, t, s * b, l, s * 1.155, s * 1.10); const c = Math.min(ha, 1.5), d = Math.min(hb, 1.5); P(s * a, l, s * c, l, s * b, l, s * d, l, s * 1.17, s * 1.5); if (c === 1.5 && d === 1.5) P(s * c, l, s * c, FOOT, s * d, l, s * d, FOOT, s * 1.56, s * 1.68); } } }
  flat(A, B, a0, a1, b0, b1, y, u0, u1, v) { this.strip(A, B, a0, y, a1, y, b0, y, b1, y, 4, u0, u1, v, v + 5, 0, 0, a1 + b1 < a0 + b0); }
  wall(A, B, a, b, y0, y1, v, side, u0 = .92, u1 = .985) { this.strip(A, B, a, y0, a, y1, b, y0, b, y1, 4, u0, u1, v, v + 5, 0, 0, side * (y0 - y1) < 0); } // side: which way it looks
  // 25 m of a line: OA, OB = { o: where its tracks lie, b: how far into a station }, D: how far out its deck reaches, i: which piece
  piece(A, B, OA, OB, DA, DB, i, bed, mini, guard) { const J = []; for (let t = 0; t < Math.min(OA.o.length, OB.o.length); t++) { const a = OA.o[t], b = OB.o[t]; if (!J.some(q => Math.abs(q[0] - a) < .03 && Math.abs(q[1] - b) < .03)) J.push([a, b]); } J.sort((p, q) => p[0] + p[1] - q[0] - q[1]);
    const n = J.length, v = (i % 64) * PAT[bed], w = (i % 32) * 5, edge = bed ? 1.5 : 2.35, room = (j, e) => j < 0 || j >= n - 1 ? 99 : Math.max(0, J[j + 1][e] - J[j][e]) / 2;
    J.forEach(([a, b], j) => { this.bed(A, B, a, b, room(j - 1, 0), room(j, 0), room(j - 1, 1), room(j, 1), bed, v, v + PAT[bed]); this.rails(A, B, a, b, bed, (i % 64) * 25, guard); this.seg.push(...A.slice(0, 5), ...B.slice(0, 5), a, b, bed, v); });
    for (let j = 0; j < n - 1; j++) { const [a, b] = J[j], [c, d] = J[j + 1], ga = c - a, gb = d - b; if (ga > 2 * edge || gb > 2 * edge) { const x0 = Math.min(a + edge, (a + c) / 2), x1 = Math.max(c - edge, (a + c) / 2), y0 = Math.min(b + edge, (b + d) / 2), y1 = Math.max(d - edge, (b + d) / 2), k = Math.min(.45, Math.max(x1 - x0, y1 - y0) / TW_); this.flat(A, B, x0, x1, y0, y1, FOOT, .48, .48 + k, w); }
      const ka = Math.max(0, ga / 2 - 1.86 - .44 * (1 - OA.b)), kb = Math.max(0, gb / 2 - 1.86 - .44 * (1 - OB.b)); if (ka > .05 || kb > .05) { const ma = (a + c) / 2, mb = (b + d) / 2; this.flat(A, B, ma - ka, ma + ka, mb - kb, mb + kb, 0, .48, .9, w); for (const s of [1, -1]) this.wall(A, B, ma + s * ka, mb + s * kb, FOOT, 0, w, s); } } // room for a platform: raised, its edge stands on it
    for (const s of [1, -1]) { const q = s > 0 ? J[n - 1] : J[0], a = q[0] * s, b = q[1] * s, tr = e => 2.05 - .19 * e, ta = mini && !OA.b ? DA : Math.min(DA, a + tr(OA.b)), tb = mini && !OB.b ? DB : Math.min(DB, b + tr(OB.b)), f = Math.min(.42, (ta - a - edge) / TW_); if (ta > a + edge || tb > b + edge) this.flat(A, B, s * (a + edge), s * Math.max(a + edge, ta), s * (b + edge), s * Math.max(b + edge, tb), FOOT, .9 - Math.max(.02, f), .9, w);
      const up = !mini || OA.b || OB.b; if (up) { this.wall(A, B, s * ta, s * tb, FOOT, 0, w, -s, .44, .405); const lids = DA - ta < 2.6 && DB - tb < 2.6 && !mini; this.flat(A, B, s * ta, s * DA, s * tb, s * DB, 0, lids ? .4 : .48, lids ? 0 : .9, w); } this.wall(A, B, s * DA, s * DB, up ? 0 : FOOT, -2.4, w, s); } }
  out() { const g = new Geo(); g.p = this.p; g.i = this.i; const q = g.out(), n = new Int8Array(q.n.length); for (let k = 0; k < n.length; k++) n[k] = Math.round(q.n[k] * 127); return { p: q.p, n, i: q.p.length / 3 < 65536 ? Uint16Array.from(q.i) : q.i, bb: q.bb, bs: q.bs, tk: Float32Array.from(this.k), td: Float32Array.from(this.d) }; } }
let FLAT = null, KIT = null; // [{ box: [x0, x1, z0, z1], roofs }] from the page, null where they cannot be drawn
const KWALL = [[.2, '#ece5d6'], [.16, '#f1eee8'], [.14, '#e2d6c0'], [.12, '#dcd9d2'], [.1, '#d3c4a9'], [.1, '#cfccc4'], [.07, '#c9b08e'], [.06, '#b8a68c'], [.05, '#a8a49c']];
const RTL = v => 255 * (Math.min(255, v) / 255) ** 1.1; // for the shader, which only squares it
const pk3 = (a, b, c) => Math.max(0, Math.min(255, Math.round(a))) + Math.max(0, Math.min(255, Math.round(b))) * 256 + Math.max(0, Math.min(255, Math.round(c))) * 65536;
// what each house of the kit is for, by its letter; the numbers: how far it may shrink and grow. TILE: roofs of clay tiles, the others slate or metal
const KTILE = 'ABCDL', KNEW = 'GHIJM', KFIT = { E: [.8, 1.33], F: [.8, 1.36], K: [.78, 1.25], N: [.72, 1.35], P: [.5, 1.8], Q: [.62, 1.35], R: [.6, 1.75], T: [.72, 1.4] };
// O: the rectangle round the outline. Every house that may stand here (its letters in S) is tried both ways round; it may grow or shrink by about a fifth, and its front looks as far south as it can
function kitPick(O, r, S, wide = 1) { const e = Math.min(.3, O.W * .05), L = O.L - e, W = O.W - e, D = [[O.ux, O.uz, 0], [-O.ux, -O.uz, 0], [-O.uz, O.ux, 1], [O.uz, -O.ux, 1]]; let b = null, bs = 1.1; // the outline on the map follows the eaves more than the walls
  KIT.forEach((k, i) => { if (!S.includes(k.name)) return; const kx = k.box[1] - k.box[0], kz = k.box[3] - k.box[2], [lo, hi] = KFIT[k.name] || [.8 / wide, 1.27 * wide]; for (const [fx, fz, s] of D) { const sx = (s ? L : W) / kx, sz = (s ? W : L) / kz; if (sx < lo || sx > hi || sz < lo || sz > hi) continue; const c = Math.abs(Math.log(sx)) + Math.abs(Math.log(sz)) + Math.abs(Math.log(sx / sz)) * .5 + (1 - fz) * .22 + r(30 + i) * .1; if (c < bs) { bs = c; b = { i, fx, fz, sx, sz }; } } });
  return b; }
// which houses may stand on an outline: st from jpStyle, A its area, c the colour of its roof on the photo (a strong colour that is not that of fired clay means painted metal)
function kitFor(st, A, O, c, dens, r) { const mx = Math.max(...c), mn = Math.min(...c), clay = c[0] > c[2] * 1.25 && c[0] > c[1] * 1.08, paint = mx - mn > 26 && !clay; let metal = st.rt === 2 || paint, L = null; const T = S => L = kitPick(O, r, S);
  if (st.kind === 'shed' || A < 34) { T('PQ'); metal = true; }
  else if (st.kind === 'house' || st.kind === 'house2' || st.kind === 'farm') { const tile = st.rt === 0 && !paint, one = st.n === 1 || (dens === 0 && tile && r(50) < .22);
    if (st.n === 3 && A < 90) T('K'); if (!L && A < 42) T('Q'); if (!L && one) T('F'); if (!L) T(tile ? A > 105 ? 'EF' + KTILE : KTILE : KNEW); if (!L) T(A > 105 ? 'EFM' + KTILE : KTILE + KNEW); if (!L) L = kitPick(O, r, KTILE + KNEW, 1.09); }
  else if (st.kind === 'apt' && st.n === 2) T('N'); else if (st.kind === 'shop' && A < 230) { T('T'); metal = true; } else if (st.kind === 'fac' && A < 420) { T('R'); metal = true; }
  if (L) L.metal = metal; return L; }
// the colour of the roof as the aerial photo shows it: the middle one of the spots well inside the outline. f: a place in the chunk -> where it is on the photo, 0 to 1
function roofRGB(ph, O, f, cast) { const C = []; for (const a of [-.27, -.09, .09, .27]) for (const c of [-.22, 0, .22]) { const x = O.cx + O.ux * O.L * a - O.uz * O.W * c, z = O.cz + O.uz * O.L * a + O.ux * O.W * c, [u, v] = f(x, z), i = u * ph.S | 0, j = v * ph.S | 0; if (i < 0 || j < 0 || i >= ph.S || j >= ph.S) continue; const k = (j * ph.S + i) * 4, d = ph.data; C.push([d[k] + d[k + 1] + d[k + 2], d[k], d[k + 1], d[k + 2]]); }
  if (!C.length) return null; C.sort((a, b) => a[0] - b[0]); const m = C.length >> 1, q = C.slice(Math.max(0, m - 1), m + 2); const c = [1, 2, 3].map(i => q.reduce((s, c) => s + c[i], 0) / q.length), R = c[0] / cast[0], B = c[2] / cast[1], g = Math.max(c[1], Math.min(R, B) * .99) /* no roof is purple */, l = (c[0] * .3 + c[1] * .59 + c[2] * .11) / (R * .3 + g * .59 + B * .11); const y = (R * .3 + g * .59 + B * .11) * l, mx = Math.max(R, g, B) * l, mn = Math.min(R, g, B) * l, t = .65 * Math.max(0, Math.min(1, 1.6 - (mx - mn) / Math.max(1, mx) * 7)); /* nearly grey is grey: the blue is the sky in the photo */ return [R * l + (y * .99 - R * l) * t, g * l + (y - g * l) * t, B * l + (y * 1.012 - B * l) * t].map(v => Math.min(255, v * .9)); }
// walls of one building: FG facade geos, BG plain geo (plinth); P open ring, fb floor level, ye eave, y0 footing
// set: puts down one piece of the kit (a whole balcony, a window frame) where the picture alone would be flat: its letter, the middle of its foot, outward direction, how far it is stretched
const PIECE = { 0: 'u0', 1: 'u1', 2: 'u2', 5: 'u5', 6: 'u6', 8: 'u8' }, PSIZE = { u0: [3, 2.8], u1: [3, 2.8], u2: [3, 2.8], u5: [3.2, 3.4], u6: [3.2, 3.5], u8: [6, 6], w1: [3.4, 2.85], w2: [3.4, 2.85], x1: [3.3, 3], x2: [3.3, 3], y1: [3.4, 2.9] };
function jpWalls(FG, BG, P, y0, fb, ye, st, h, plinth, set) { const sa = Math.sign(areaP(P)) || 1, n = Math.max(1, Math.round((ye - fb) / st.fh)), fh = (ye - fb) / n, kv = h % 8;
  let lw = -1, li = 0; for (let i = 0; i < P.length; i++) { const a = P[i], b = P[(i + 1) % P.length], L = Math.hypot(b[0] - a[0], b[1] - a[1]); if (L > lw) { lw = L; li = i; } }
  if (plinth) { for (let i = 0; i < P.length; i++) { const a = P[i], b = P[(i + 1) % P.length], ex = b[0] - a[0], ez = b[1] - a[1]; wallQ(BG.x, a, b, y0, fb, 0, 0, 0, 0, [.66, .65, .62], [ez * sa, -ex * sa]); } y0 = fb; }
  for (let i = 0; i < P.length; i++) { const a = P[i], b = P[(i + 1) % P.length], ex = b[0] - a[0], ez = b[1] - a[1], L = Math.hypot(ex, ez); if (L < .05) continue;
    const out = [ez * sa, -ex * sa], nb = st.noWin ? 0 : Math.round(L / st.bw), ku = (h >> 3) % 16 + i * 3, V = y => (y - fb) / fh + kv, col = st.wc;
    if (!nb) { wallQ(FG[st.fac], a, b, y0, ye, .03, .03 + Math.min(.14, .14 * L / st.bw), V(y0), V(ye), col, out); continue; }
    const ox = out[0] / L, oz = out[1] / L, fac = set && (st.kind === 'man' || st.kind === 'apt') && L < lw * .62 ? 11 : st.fac, put = (k, i, n, j, m = 0, lot) => { const [w, t] = PSIZE[k], u = (i + .5) / n; set(k, a[0] + ex * u, fb + j * fh, a[1] + ez * u, ox, oz, L / n / w, fh / t, m, st.wc, h + i * 31 + j * 977, lot); };
    if (set && fac !== 11 && (st.kind === 'man' || st.kind === 'apt')) { // flats: the doors on the north side, balconies on the others. Every bay of every floor is a piece with a real recess
      // that is drawn near by, and one picture of the same pieces, four by four, on the whole wall for far away (tools/house/flats.py, FLAT). c, r: column and floor in that picture
      const t = oz < -.55 ? 3 : st.kind === 'man' ? HSH(h, 60) < .7 ? 0 : 1 : 2, c0 = h & 31, r0 = (h >> 5) & 63, back = ex * oz - ez * ox < 0; for (let j = 0; j < n; j++) for (let k = 0; k < nb; k++) { const c = (c0 + (back ? nb - 1 - k : k)) & 31, r = (r0 + j) & 63; put(FLAT[t][(r & 3) * 4 + (c & 3)], k, nb, j, t === 3 ? 0 : c & 1, c + r * 32); }
      wallQ(FG[12 + t], [a[0] + ox * .03, a[1] + oz * .03], [b[0] + ox * .03, b[1] + oz * .03], fb, ye, back ? c0 + nb : c0, back ? c0 : c0 + nb, r0, r0 + n, col, out);
      wallQ(BG.x, [a[0] - ox * 1.62, a[1] - oz * 1.62], [b[0] - ox * 1.62, b[1] - oz * 1.62], fb, ye, 0, 0, 0, 0, col.map(v => v ** 2.2 * .5), out); // behind the balconies, for the chinks between two blocks
      wallQ(BG.x, a, b, y0, fb + .02, 0, 0, 0, 0, [.42, .41, .39], out); continue; }
    const gfTop = Math.min(ye, fb + fh), door = st.door && i === li && n >= 1, shop = st.gf >= 0;
    if (set) for (let j = 0; j < n; j++) for (let k = 0; k < nb; k++) { const q = j === 0 && shop ? PIECE[st.gf] : j === 0 && door && k === (h >> 5) % nb ? 'u2' : PIECE[fac]; if (q) put(q, k, nb, j, ex * oz - ez * ox < 0 ? 1 : 0); /* the picture runs from a to b */ }
    if (door || shop) { if (shop) wallQ(FG[st.gf], a, b, y0, gfTop, ku, ku + nb, V(y0), V(gfTop), col, out);
      else { const d = (h >> 5) % nb, pt = t => [a[0] + ex * t, a[1] + ez * t], A1 = pt(d / nb), B1 = pt((d + 1) / nb);
        if (d > 0) wallQ(FG[fac], a, A1, y0, gfTop, ku, ku + d, V(y0), V(gfTop), col, out);
        wallQ(FG[2], A1, B1, y0, gfTop, 0, 1, V(y0), V(gfTop), col, out);
        if (d + 1 < nb) wallQ(FG[fac], B1, b, y0, gfTop, ku + d + 1, ku + nb, V(y0), V(gfTop), col, out); }
      if (ye > gfTop + .01) wallQ(FG[fac], a, b, gfTop, ye, ku, ku + nb, V(gfTop), V(ye), col, out); }
    else wallQ(FG[fac], a, b, y0, ye, ku, ku + nb, V(y0), V(ye), col, out); } }
// pitched roof over the oriented rectangle O (centre, long axis u, length L, width W) whose walls stop at ye; RG roof geos, BG gables
function jpRoof(RG, BG, O, ye, st, h) { const g = RG[st.rt], p = st.pitch, ov = st.kind === 'farm' ? .8 : st.kind === 'fac' ? .3 : .5, hl = O.L / 2, hw = O.W / 2, X = hl + ov, Z = hw + ov, yl = ye - ov * p,
    W3 = (x, z, y) => [O.cx + O.ux * x - O.uz * z, y, O.cz + O.uz * x + O.ux * z], U = [O.ux, 0, O.uz], Vv = [-O.uz, 0, O.ux], dirS = s => [Vv[0] * s, 1, Vv[2] * s], dirE = s => [O.ux * s, 1, O.uz * s], rc = st.rc,
    gc = st.kind === 'farm' && !KIT ? [.36, .28, .21] : st.wc.map(v => KIT ? v ** 2.2 * .95 : v * .96), yr = yl + Z * p;
  const ridge = (x0, x1, y) => { if (g.cap) { RGC.push(...g.cap); g.cap = null; } if (st.rt !== 0 || st.kind !== 'farm') return; /* the tiled ridge (棟) only where it shows: big farmhouse roofs */ const k = .22, t = .14; for (const s of [-1, 1]) polyF(g, [W3(x0, 0, y + t), W3(x1, 0, y + t), W3(x1, k * s, y - k * p + .02), W3(x0, k * s, y - k * p + .02)], rc.map(v => v * .8), dirS(s), U, 2); };
  if (st.roof === 'shed') { const yh = ye + O.W * p, yt = yh + ov * p; // low side at -z, high at +z
    polyF(g, [W3(-X, -Z, yl), W3(X, -Z, yl), W3(X, Z, yt), W3(-X, Z, yt)], rc, [0, 1, 0], U, 2);
    for (const s of [-1, 1]) polyF(BG, [W3(hl * s, -hw, ye), W3(hl * s, hw, ye), W3(hl * s, hw, yh)], gc, dirE(s));
    polyF(BG, [W3(-hl, hw, ye), W3(hl, hw, ye), W3(hl, hw, yh), W3(-hl, hw, yh)], gc, dirS(1)); return; }
  if (st.roof === 'gable') { const GX = X - ov * .3;
    for (const s of [-1, 1]) polyF(g, [W3(-GX, Z * s, yl), W3(GX, Z * s, yl), W3(GX, 0, yr), W3(-GX, 0, yr)], rc, dirS(s), U, 2);
    for (const s of [-1, 1]) polyF(BG, [W3(hl * s, -hw, ye), W3(hl * s, hw, ye), W3(hl * s, 0, ye + hw * p)], gc, dirE(s));
    ridge(-GX, GX, yr); return; }
  if (st.roof === 'hip' || (st.roof === 'irimoya' && O.L < O.W * 1.15)) { const rx = Math.max(0, hl - hw);
    for (const s of [-1, 1]) polyF(g, [W3(-X, Z * s, yl), W3(X, Z * s, yl), W3(rx, 0, yr), W3(-rx, 0, yr)].filter((q, i, a) => i < 3 || rx > .01), rc, dirS(s), U, 2);
    for (const s of [-1, 1]) polyF(g, [W3(X * s, -Z, yl), W3(X * s, Z, yl), W3(rx * s, 0, yr)], rc, dirE(s), Vv, 2);
    ridge(-rx, rx, yr); return; }
  // 入母屋: hip up to 55% of the rise, a vertical gable above it, the ridge running between the two gables
  const f = .55, yk = yl + f * Z * p, zk = Z * (1 - f), xk = X - f * Z;
  for (const s of [-1, 1]) polyF(g, [W3(-X, Z * s, yl), W3(X, Z * s, yl), W3(xk, zk * s, yk), W3(xk, 0, yr), W3(-xk, 0, yr), W3(-xk, zk * s, yk)], rc, dirS(s), U, 2);
  for (const s of [-1, 1]) { polyF(g, [W3(X * s, -Z, yl), W3(X * s, Z, yl), W3(xk * s, zk, yk), W3(xk * s, -zk, yk)], rc, dirE(s), Vv, 2);
    polyF(BG, [W3((xk - .05) * s, -zk, yk), W3((xk - .05) * s, zk, yk), W3((xk - .05) * s, 0, yr)], gc, dirE(s)); }
  ridge(-xk - .2, xk + .2, yr); }
// hip roof laid round any footprint (eaves out by the overhang, a flat top where the slopes would cross); false if it cannot be
// two blocks whose outlines lie over each other: where the balconies of one stand right behind (or in the same place as) those of the other, only the front ones stay
function oneFront(PB, DS) { const G = new Map(), key = (x, z) => Math.floor(x / 6) + ',' + Math.floor(z / 6); for (const p of PB) { const k = key(p[2], p[4]), a = G.get(k); a ? a.push(p) : G.set(k, [p]); } const gone = new Set();
  for (const p of PB) { const [at, b, x, y, z, ox, oz, w, h] = p; let c = 0; for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) for (const q of G.get(key(x + i * 6, z + j * 6)) || []) { if (q[1] === b || q[5] * ox + q[6] * oz < .97 || Math.abs(q[3] - y) > h * .6) continue; const dx = q[2] - x, dz = q[4] - z, d = dx * ox + dz * oz; if (d > 1.4 || d < -.04 || d < .04 && q[1] > b) continue; c += Math.max(0, (w + q[7]) / 2 - Math.max(Math.abs(dx * oz - dz * ox), Math.abs(w - q[7]) / 2)); } if (c > w * .8) gone.add(at); }
  return gone.size ? DS.filter((_, i) => !gone.has(i - i % 8)) : DS; }
function jpHipAny(RG, P, ye, st) { { const n = P.length, s = Math.sign(areaP(P)) || 1; let c = 0; for (let i = 0; i < n; i++) { const a = P[i], b = P[(i + 1) % n], q = P[(i + 2) % n], x = b[0] - a[0], z = b[1] - a[1], u = q[0] - b[0], v = q[1] - b[1]; if ((x * v - z * u) * s < -.2 * Math.hypot(x, z) * Math.hypot(u, v)) c++; } if (c > 2) return false; } /* too many corners turn inwards: its slopes would run into each other, so it keeps a flat roof */ const g = RG[st.rt], p = st.pitch, ov = .45, outer = insetP(P, -ov); if (!outer) return false;
  let w = Math.abs(areaP(P)) * 2 / P.reduce((s, a, i) => s + Math.hypot(P[(i + 1) % P.length][0] - a[0], P[(i + 1) % P.length][1] - a[1]), 0), d = .45 * w, inner = null;
  for (let k = 0; k < 3 && !inner; k++, d *= .6) inner = d > .3 ? insetP(P, d) : null; if (!inner) return false; d /= .6;
  const yl = ye - ov * p, yt = ye + d * p, sa = Math.sign(areaP(P)) || 1;
  for (let i = 0; i < P.length; i++) { const j = (i + 1) % P.length, ex = P[j][0] - P[i][0], ez = P[j][1] - P[i][1], L = Math.hypot(ex, ez) || 1;
    polyF(g, [[outer[i][0], yl, outer[i][1]], [outer[j][0], yl, outer[j][1]], [inner[j][0], yt, inner[j][1]], [inner[i][0], yt, inner[i][1]]], st.rc, [ez * sa, 1, -ex * sa], [ex / L, 0, ez / L], 2); }
  if (g.cap) g.cap.push(inner.map(q => [q[0], yt, q[1]])); const tri = earcut(inner), s0 = g.p.length / 3; for (const q of inner) { g.p.push(q[0], yt, q[1]); g.c.push(...st.rc); g.u.push(q[0] / 2, q[1] / 2); }
  for (let i = 0; i < tri.length; i += 3) g.i.push(s0 + tri[i], s0 + tri[i + 2], s0 + tri[i + 1]); return true; }
// the bed of the wide water, laid level at the height the water stands (its edge is then drawn by the shader, exactly where it is), and
// banks that rise from it to the ground as measured. Beside a track that runs on the ground the ground stays, or the deck would hang in the air
// is the open sea beside this spot? In the heights both the sea and low river water are far down; the sea is what lies away from every river's outline
const seaBy = (X, Y, f) => { const a = Math.round(X), b = Math.round(Y); for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) if (hPix(a + i, b + j) < -.8 && f(a + i, b + j) > 16) return true; return false; };
function bedIn(pos, hs, G, wet, X0, Y0, step, mpp, TN, TW) { const R = 1.42 * step * mpp, B = Math.min(40, 55 - R), T0 = []; if (TN) for (const [k, ids] of TN.lines) { const T = TRACK[k], S = SAMP[k], w = RAIL[k].mini ? 8 : 12; for (const i of ids) if (i + 1 < T.n && T.t[i] === 0) { const [ax, az] = TW(S.la[i], S.lo[i]), [bx, bz] = TW(S.la[i + 1], S.lo[i + 1]); T0.push([ax, az, bx, bz, T.z[i] / 10, w]); } }
  for (let v = 0; v < G * G; v++) { const X = X0 + v % G * step, Y = Y0 + (v / G | 0) * step, d = wet.wide(X, Y); if (d > R + B) continue; let l = wet.lev(X, Y), n = hs[v]; if (l == null) continue; for (const q of T0) if (l > q[4] - 1.8 && dSeg(pos[v * 3], pos[v * 3 + 2], q[0], q[1], q[2], q[3]) < 60) l = q[4] - 1.8; /* never above a track beside it */ if (n < -.8) { if (d > 0 && seaBy(X, Y, wet.wide)) continue; n = Math.max(.4, l + .6); } const t = Math.max(0, Math.min(1, (d - R) / B)), low = l < .6;
    let h = d < R ? low ? -.4 : l : Math.max(low ? .3 : l + .5, (l + 1.2) + (n - l - 1.2) * t * t * (3 - 2 * t)); if (d > 1 && h < n) { const px = pos[v * 3], pz = pos[v * 3 + 2]; for (const q of T0) if (dSeg(px, pz, q[0], q[1], q[2], q[3]) < q[5]) h = Math.max(h, Math.min(n, q[4] - .7)); }
    hs[v] = h; pos[v * 3 + 1] = h; } }
// the triangles of the ground: where it is level or slopes evenly, one large pair stands for up to 512 small ones (never more than `tol` metres off). The spots left
// out are moved onto the large pair, so there is no gap beside smaller ones and whatever asks for the ground's height gets what is drawn
function thin(pos, hs, G, tol) { const N = G - 1, idx = [], done = new Uint8Array(N * N);
  for (let b = 16; b >= 1; b >>= 1) for (let j = 0; j < N; j += b) for (let i = 0; i < N; i += b) { if (done[j * N + i]) continue; const a = j * G + i, c = a + b, d = a + b * G, e = d + b, A = hs[a], C = hs[c], D = hs[d], E = hs[e];
    if (b > 1) { const at = (x, y) => x + y <= b ? A + ((C - A) * x + (D - A) * y) / b : E + ((D - E) * (b - x) + (C - E) * (b - y)) / b; let ok = true; for (let y = 0; y <= b && ok; y++) for (let x = 0; x <= b; x++) if (Math.abs(hs[a + y * G + x] - at(x, y)) > tol) { ok = false; break; } if (!ok) continue;
      let cut = false; for (let y = 0; y < b && !cut; y++) for (let x = 0; x < b; x++) if (done[(j + y) * N + i + x]) { cut = true; break; } if (cut) continue;
      for (let y = 0; y <= b; y++) for (let x = 0; x <= b; x++) { const k = a + y * G + x, h = at(x, y); hs[k] = h; pos[k * 3 + 1] = h; done[Math.min(j + y, j + b - 1) * N + Math.min(i + x, i + b - 1)] = 1; } }
    idx.push(a, d, c, c, d, e); }
  return idx; }
// a road bridge over wide water: level from one end to the other and clear of the water, not down over the banks and up again. null: no such water under it
function spanOver(P, wideAt, levAt, gnd) { const S = [0]; for (let i = 1; i < P.length; i++) S.push(S[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])); const T = S[S.length - 1]; if (T < 6 || T > 2500) return null; let top = -1e9;
  for (let i = 1; i < P.length; i++) { const l = S[i] - S[i - 1], n = Math.max(1, Math.ceil(l / 12)); for (let q = 0; q <= n; q++) { const x = P[i - 1][0] + (P[i][0] - P[i - 1][0]) * q / n, z = P[i - 1][1] + (P[i][1] - P[i - 1][1]) * q / n; if (wideAt(x, z) < 0) { const v = levAt(x, z); if (v != null && v > top) top = v; } } }
  if (top < -1e8) return null; const a = Math.max(.3, gnd(P[0])) + .45, b = Math.max(.3, gnd(P[P.length - 1])) + .45, up = Math.max(0, top + 3.6 - Math.min(a, b)); return (i, d) => { const s = S[i] + d; return a + (b - a) * s / T + up * Math.min(1, s / 25, (T - s) / 25); }; }
// ---------- chunk builder ----------
// ---------- woods, single trees and shrubs ----------
// The aerial photo (with the map's woods and the slope) says where forest is and whether it is dark evergreen (cedar) or leaf-dropping.
// Out of it come: bb = pictures of trees turned to the camera (single trees near the line, whole clumps farther off), and
// canopy = the roof of the forest for the view from above.
function woods({ near, ph, V, pos, G, NG, hs, meshH, occ, cell, TW, x, y, wetAt, onSt }) { const FM = 128, N = FM * FM, x0 = pos[0], z0 = pos[2], W = pos[NG * 3] - x0, D = pos[NG * G * 3 + 2] - z0, cw = Math.abs(W) / FM;
  let sd = (x * 73856093 ^ y * 19349663) & 0x7fffffff || 1; const rnd = () => { sd = (sd * 16807) % 2147483647; return (sd & 0xffffff) / 0xffffff; };
  const blur = a => { const o = new Float32Array(N), t = new Float32Array(N), c = i => i < 0 ? 0 : i >= FM ? FM - 1 : i; for (let j = 0; j < FM; j++) for (let i = 0; i < FM; i++) t[j * FM + i] = (a[j * FM + c(i - 1)] + a[j * FM + i] + a[j * FM + c(i + 1)]) / 3; for (let j = 0; j < FM; j++) for (let i = 0; i < FM; i++) o[j * FM + i] = (t[c(j - 1) * FM + i] + t[j * FM + i] + t[c(j + 1) * FM + i]) / 3; return o; };
  const F = new Float32Array(N), C = new Float32Array(N), sl = new Float32Array(N), sum = new Float32Array(N), dev = new Float32Array(N), gr = new Float32Array(N), hg = (i, j) => hs[Math.min(NG, Math.max(0, Math.round(j / FM * NG))) * G + Math.min(NG, Math.max(0, Math.round(i / FM * NG)))], d2 = Math.max(2, Math.round(32 / cw));
  for (let j = 0; j < FM; j++) for (let i = 0; i < FM; i++) { const a = Math.max(0, i - d2 / 2 | 0), b = Math.min(FM, a + d2), c = Math.max(0, j - d2 / 2 | 0), d = Math.min(FM, c + d2); sl[j * FM + i] = Math.hypot(hg(b, j) - hg(a, j), hg(i, d) - hg(i, c)) / (d2 * cw); }
  const wd = new Uint8Array(N); if (V && V.Wd && V.Wd.length) for (const ring of V.Wd) { const P = ring.map(p => { const q = TW(p[0], p[1]); return [(q[0] - x0) / W * FM, (q[1] - z0) / D * FM]; }); let j0 = 1e9, j1 = -1e9; for (const q of P) { j0 = Math.min(j0, q[1]); j1 = Math.max(j1, q[1]); } // rows of the ring; a hole (its own ring) turns cells back
      for (let j = Math.max(0, Math.ceil(j0 - .5)); j < Math.min(FM, j1); j++) { const X = [], yy = j + .5; for (let a = 0, b = P.length - 1; a < P.length; b = a++) if ((P[a][1] > yy) !== (P[b][1] > yy)) X.push(P[a][0] + (P[b][0] - P[a][0]) * (yy - P[a][1]) / (P[b][1] - P[a][1])); X.sort((a, b) => a - b); for (let q = 0; q + 1 < X.length; q += 2) for (let i = Math.max(0, Math.ceil(X[q] - .5)); i < Math.min(FM, X[q + 1] - .5); i++) wd[j * FM + i] ^= 1; } }
  if (ph) { const n = ph.S / FM, A = ph.data; for (let j = 0; j < FM; j++) for (let i = 0; i < FM; i++) { let r = 0, g = 0, b = 0, q = 0; for (let v = 0; v < n; v++) for (let u = 0; u < n; u++) { const k = ((j * n + v) * ph.S + i * n + u) * 4, t = A[k] + A[k + 1] + A[k + 2]; r += A[k]; g += A[k + 1]; b += A[k + 2]; q += t * t; } const c = n * n, k = j * FM + i; r /= c; g /= c; b /= c; sum[k] = r + g + b; dev[k] = Math.sqrt(Math.max(0, q / c - (r + g + b) ** 2)); gr[k] = g / Math.max(1, r) * (b > g * 1.08 ? .8 : 1); } }
  const S = blur(sum), E = blur(dev), GR = blur(gr), SL = blur(sl), far = !near;
  for (let k = 0; k < N; k++) { const s = S[k], e = E[k] + (far ? 8 : 0), h = SL[k], w = wd[k]; if (hg(k % FM, k / FM | 0) < -.5 || wetAt && wetAt(x0 + (k % FM + .5) / FM * W, z0 + ((k / FM | 0) + .5) / FM * D) < 1) { F[k] = 0; continue; } /* dark water in the photo is not a wood */ if (!ph) { F[k] = h > .12 ? 1 : 0; continue; }
    F[k] = w ? (s < 390 && (e > 11 || s < 250) ? 1 : .2) : h > .14 ? (s < 345 && GR[k] > .86 && (e > 15 || s < 240) ? 1 : 0) : s < 222 && GR[k] > 1.01 && e > 13 && !occ.has(Math.floor((x0 + (k % FM + .5) / FM * W) / cell) + ',' + Math.floor((z0 + ((k / FM | 0) + .5) / FM * D) / cell)) ? 1 : 0; }
  const F1 = blur(blur(F)), fr = k => F1[k] > .5; let n = 0, mu = 0, v2 = 0; for (let k = 0; k < N; k++) if (fr(k)) { n++; mu += S[k]; v2 += S[k] * S[k]; } mu /= n || 1; const sg = Math.sqrt(Math.max(0, v2 / (n || 1) - mu * mu)), th = Math.max(105, Math.min(270, mu - .3 * sg)); for (let k = 0; k < N; k++) C[k] = Math.max(0, Math.min(1, .5 + (th - S[k]) / Math.max(24, sg)));
  // how far from the line each cell is (the lines of the next chunks count too)
  const dT = new Float32Array(N).fill(1e4), T = []; if (near) for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) { const L = BUCKET15.get((x + a) + ',' + (y + b)); if (L) for (const [k, list] of L) for (let q = 0; q < list.length; q += 2) T.push(TW(SAMP[k].la[list[q]], SAMP[k].lo[list[q]])); }
  if (T.length) for (let j = 0; j < FM; j += 2) for (let i = 0; i < FM; i += 2) { const X = x0 + (i + 1) / FM * W, Z = z0 + (j + 1) / FM * D; let b = 1e8; for (const t of T) { const q = (t[0] - X) ** 2 + (t[1] - Z) ** 2; if (q < b) b = q; } b = Math.sqrt(b); for (const o of [0, 1, FM, FM + 1]) if (j * FM + i + o < N) dT[j * FM + i + o] = b; }
  const bb = [], at = (wx, wz) => { const i = Math.floor((wx - x0) / W * FM), j = Math.floor((wz - z0) / D * FM); return i < 0 || j < 0 || i >= FM || j >= FM ? -1 : j * FM + i; }, isO = (wx, wz) => occ.has(Math.floor(wx / cell) + ',' + Math.floor(wz / cell)), gx = (wx, wz, r) => { const a = meshH(wx - r, wz), b = meshH(wx + r, wz), c = meshH(wx, wz - r), d = meshH(wx, wz + r); return [a == null || b == null ? 0 : (b - a) / 2 / r, c == null || d == null ? 0 : (d - c) / 2 / r]; };
  // kind: 0 cedar 1 leaf-dropping 2 shrub, +4 a whole clump
  const put = (wx, wz, kind, sc) => { const h = meshH(wx, wz); if (h == null || h < .3 || onSt(wx, wz, kind > 3 ? 7 : 2.5) || wetAt && wetAt(wx, wz) < (kind > 3 ? 6 : 1.5)) return; const q = kind > 3 ? gx(wx, wz, 12) : [0, 0]; bb.push(wx, h - .3, wz, sc, kind + rnd() * .98, q[0], q[1]); };
  // clumps, single trees at the ragged edges, and near the line single trees throughout
  // (the far map, more than two or three kilometres off, gets few and large ones: its ground already carries the colour of the woods)
  const st = near ? 3 : 2.6, cl = near ? 1 : 2.1, NEAR = 85, CAP = near ? 3200 : 2600; for (let j = 0; j < FM; j += st) for (let i = 0; i < FM; i += st) { const u = i + rnd() * st, v = j + rnd() * st, wx = x0 + u / FM * W, wz = z0 + v / FM * D, k = at(wx, wz); if (k < 0 || !fr(k) || bb.length > CAP * 7) continue; if (dT[k] < NEAR) continue; const con = rnd() < .06 + .88 * C[k] ? 0 : 1;
      let open = 0; if (near) { const r = 13 / cw | 0; for (const [a, b] of [[r, 0], [-r, 0], [0, r], [0, -r]]) { const q = k + a + b * FM; if (q < 0 || q >= N || !fr(q) || dT[q] < NEAR - 20 || isO(wx + a * cw * Math.sign(W), wz + b * cw * Math.sign(D))) open++; } }
      if (open < 2) { put(wx, wz, 4 + con, cl * (.7 + rnd() * .4)); if (near && rnd() < .6) put(wx + (rnd() - .5) * 26 * cl, wz + (rnd() - .5) * 26 * cl, 4 + con, cl * (.5 + rnd() * .4)); } else for (let q = 0; q < 4; q++) { const X = wx + (rnd() - .5) * 26, Z = wz + (rnd() - .5) * 26, w = at(X, Z); if (w >= 0 && F1[w] > .42 && !isO(X, Z)) put(X, Z, rnd() < .8 ? con : 1 - con, .5 + rnd() * .5); } }
  if (T.length) { const L = []; for (let k = 0; k < N; k++) if (fr(k) && dT[k] < NEAR + 12 && dT[k] > 9) L.push(k); const want = Math.min(1500, L.length * cw * cw / 34); for (let q = 0; q < want; q++) { const k = L[rnd() * L.length | 0], wx = x0 + (k % FM + rnd()) / FM * W, wz = z0 + ((k / FM | 0) + rnd()) / FM * D; if (isO(wx, wz)) continue; put(wx, wz, rnd() < .08 + .84 * C[k] ? 0 : 1, .55 + rnd() * .5); } }
  if (near && V) { // open country: bare trees and shrubs along streams and river banks, by houses, and wherever the photo has a lone dark spot
    const H = new Map(), hk = (X, Z) => Math.floor(X / 40) + ',' + Math.floor(Z / 40); for (const b of V.B) { let r = 0; const c = TW(b.c[0], b.c[1]); for (const p of b.ring) { const q = TW(p[0], p[1]); r = Math.max(r, Math.hypot(q[0] - c[0], q[1] - c[1])); } const k = hk(c[0], c[1]); if (!H.has(k)) H.set(k, []); H.get(k).push([c[0], c[1], r]); }
    const RN = 256, rx = RN / W, rz = RN / D, R = new Uint8Array(RN * RN); for (const r of V.Rd) for (let i = 0; i < r.pts.length - 1; i++) { const a = TW(...r.pts[i]), b = TW(...r.pts[i + 1]), l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; // where the roads run, in cells of about 4 m and one beside
      for (let d = 0; d <= l; d += 3) { const u = Math.floor((a[0] + (b[0] - a[0]) * d / l - x0) * rx), v = Math.floor((a[1] + (b[1] - a[1]) * d / l - z0) * rz); if (u < 1 || v < 1 || u > RN - 2 || v > RN - 2) continue; const k = v * RN + u; R[k] = R[k - 1] = R[k + 1] = R[k - RN] = R[k + RN] = 1; } }
    const clear = (X, Z, g) => { const k = at(X, Z); if (k < 0 || dT[k] < 11 || R[Math.floor((Z - z0) * rz) * RN + Math.floor((X - x0) * rx)]) return false; for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) for (const q of H.get(hk(X + a * 40, Z + b * 40)) || []) if (Math.hypot(q[0] - X, q[1] - Z) < q[2] * .9 + g) return false; return true; };
    let left = 420; const lone = (X, Z, g, ks, sc) => { if (left <= 0 || !clear(X, Z, g)) return; left--; put(X, Z, ks, sc); };
    for (const [L, off, pr] of [[V.Ww || [], 3.2, .5], [V.Wa || [], 2.5, .55]]) for (const r of L) for (let i = 0; i < r.length - 1; i++) { const a = TW(...r[i]), b = TW(...r[i + 1]), l = Math.hypot(b[0] - a[0], b[1] - a[1]); if (l < .5) continue; for (let d = rnd() * 6; d < l; d += 5 + rnd() * 7) for (const s of L === V.Wa ? [1] : [1, -1]) { const X = a[0] + (b[0] - a[0]) * d / l, Z = a[1] + (b[1] - a[1]) * d / l; if (Math.sin(X * .021) + Math.sin(Z * .027 + 1.3) + rnd() * 1.4 < 1.5 - pr) continue; const o = (off + rnd() * 3) * s; lone(X - (b[1] - a[1]) / l * o, Z + (b[0] - a[0]) / l * o, 2, rnd() < .68 ? 2 : 1, .6 + rnd() * .6); } }
    left = Math.max(left, 0) + 200; for (const L of H.values()) for (const b of L) { if (b[2] > 26) continue; for (let q = 0; q < 2; q++) { if (rnd() > .33) continue; const a = rnd() * 6.283, d = b[2] + 2 + rnd() * 5, X = b[0] + Math.cos(a) * d, Z = b[1] + Math.sin(a) * d, u = rnd(); lone(X, Z, 1.6, u < .34 ? 2 : u < .8 ? 1 : 0, u < .34 ? .7 + rnd() * .5 : .32 + rnd() * .3); } }
    if (ph) { left = Math.max(left, 0) + 260; for (let j = 2; j < FM - 2; j++) for (let i = 2; i < FM - 2; i++) { const k = j * FM + i; if (F1[k] > .4 || !(sum[k] < 250 && gr[k] > 1.02 && sum[k] < .8 * (sum[k - 2] + sum[k + 2] + sum[k - 2 * FM] + sum[k + 2 * FM]) / 4)) continue; if (rnd() > .5) continue; const u = rnd(); lone(x0 + (i + rnd()) / FM * W, z0 + (j + rnd()) / FM * D, 2, sum[k] < 170 && u < .45 ? 0 : u < .75 ? 1 : 2, .4 + rnd() * .4); } } }
  // nearest to the line first: seen from a train, what stands in front is drawn first and hides the rest
  // every other clump of the hills comes last, so it can be left out where it hardly shows; ns: how many stand close enough to the line to cast a shadow one sees
  let BB = null, n0 = 0, ns = 0; if (bb.length) { const n = bb.length / 7, o = [...Array(n).keys()], d = o.map(q => { const k = at(bb[q * 7], bb[q * 7 + 2]); return k < 0 ? 0 : dT[k]; }); if (far) for (let i = n - 1; i > 0; i--) { const j = rnd() * (i + 1) | 0; [o[i], o[j]] = [o[j], o[i]]; } else { const g = o.map(q => d[q] > 120 && bb[q * 7 + 4] >= 4 && rnd() < .5 ? 1e5 : 0); g.forEach((v, q) => { if (!v) { n0++; if (d[q] < 380) ns++; } }); o.sort((a, b) => d[a] + g[a] - d[b] - g[b]); } BB = new Float32Array(n * 7); o.forEach((q, i) => { for (let c = 0; c < 7; c++) BB[i * 7 + c] = bb[q * 7 + c]; }); }
  // the same woods for the ground's own colouring: how much forest and how evergreen, at each corner of the terrain
  const wv = new Uint8Array(pos.length / 3 * 2); for (let j = 0; j < G; j++) for (let i = 0; i < G; i++) { const k = Math.min(FM - 1, Math.round(j / NG * FM)) * FM + Math.min(FM - 1, Math.round(i / NG * FM)), q = (j * G + i) * 2; wv[q] = Math.max(0, Math.min(255, (F1[k] - .3) / .4 * 255)); wv[q + 1] = C[k] * 255; }
  const out = { n0, ns, bb: BB, canopy: null, wv };
  if (near) { // the roof of the forest, a sheet over its cells that comes down to the ground at the edges
    const M = 64, q = M + 1, V2 = new Int32Array(q * q).fill(-1), P = [], K = [], I = [], f = (i, j) => { let s = 0; for (const [a, b] of [[0, 0], [-1, 0], [0, -1], [-1, -1]]) { const u = Math.max(0, Math.min(FM - 1, i * 2 + a)), v = Math.max(0, Math.min(FM - 1, j * 2 + b)); s += F1[v * FM + u]; } return s / 4; }, c = (i, j) => C[Math.min(FM - 1, j * 2) * FM + Math.min(FM - 1, i * 2)];
    const vt = (i, j) => { const k = j * q + i; if (V2[k] < 0) { const X = x0 + i / M * W, Z = z0 + j / M * D, g = f(i, j), w = c(i, j), o = isO(X, Z) || isO(X + 6, Z + 6) || isO(X - 6, Z - 6) || (T.length && dT[Math.min(FM - 1, j * 2) * FM + Math.min(FM - 1, i * 2)] < 16) ? 0 : 1, h = meshH(Math.min(Math.max(X, Math.min(x0, x0 + W) + .01), Math.max(x0, x0 + W) - .01), Math.min(Math.max(Z, Math.min(z0, z0 + D) + .01), Math.max(z0, z0 + D) - .01)); V2[k] = P.length / 3; const e = o * Math.max(0, Math.min(1, (g - .42) / .25)), t = hash1(i + x * M, j + y * M); P.push(X, (h ?? 0) - 1.2 + e * (10 + 2.5 * w + 2.4 * t), Z); K.push(w, e); } return V2[k]; };
    for (let j = 0; j < M; j++) for (let i = 0; i < M; i++) { if (Math.max(f(i, j), f(i + 1, j), f(i, j + 1), f(i + 1, j + 1)) < .44) continue; const a = vt(i, j), b = vt(i, j + 1), d = vt(i + 1, j), e = vt(i + 1, j + 1); if (!(K[a * 2 + 1] || K[b * 2 + 1] || K[d * 2 + 1] || K[e * 2 + 1])) continue; I.push(a, b, d, d, b, e); }
    if (I.length) { const g = new Geo(); g.p = P; g.i = I; g.noUV = true; g.c = []; const o = g.out(); out.canopy = { p: o.p, n: o.n, i: o.i, uv: new Float32Array(K) }; } }
  return out; }
const hash1 = (i, j) => { const s = Math.sin(i * 127.1 + j * 311.7) * 43758.5453; return s - Math.floor(s); };
async function buildChunk(m) {
  const { z, x, y, o } = m, near = z === 15, det = m.lod !== 0, SNG = m.sn && near ? new Snow() : null, KX = m.kx, TW = (lat, lon) => [(lon - o.lon) * KX, -(lat - o.lat) * ky];
  const span = 2 ** (12 - z) * 256, X0 = x * span, Y0 = y * span; // z12 pixels
  await ensureDem(Math.floor(X0) - 1, Math.floor(Y0) - 1, Math.ceil(X0 + span) + 1, Math.ceil(Y0 + span) + 1);
  const photoP = photo(z, x, y, true, m), vtP = near ? vtile(x >> 1, y >> 1).then(V => { if (V && V.lost) { m.part = 1; return null; } return V; }) : null;
  if (near) { await stReady; await depReady; await grReady; await ahReady; } else await ahReady; await Promise.all([photoP, vtP]); await turn(m); // six fetch at a time, but only two are worked out, the most wanted first and the place itself alone
  // terrain grid (+ skirt): 33x33 at DEM pixels, finer where the line runs and finest round a tunnel mouth, so the ground can be
  // cut away in front of every open stretch and laid over every tunnel instead of hanging over the track or through the tube
  const TN = near ? trackNear(x, y) : null, MPP = 156543.034 * Math.cos(tileLL(x + .5, y + .5, z)[0] * R2) / 4096, wet = await wetIn(X0, Y0, span, near && !TN ? 256 : 512, MPP, near);
  // a river or lake wider than a few metres runs here: the ground gets finer steps, so its bed can be laid level and its banks rise close to the water
  let river = false; if (wet && wet.wide) for (let a = 0; a <= 32 && !river; a++) for (let b = 0; b <= 32; b++) if (wet.wide(X0 + a * span / 32, Y0 + b * span / 32) < 55) { river = true; break; }
  const AHC = near && ahBox(...pxLL(X0, Y0), ...pxLL(X0 + span, Y0 + span)), GND = near && !!AHD && [...(BUCKET15.get(x + ',' + y) || [])].some(([k, L]) => L.some(i => TRACK[k].t[i] === 0)), G = TN && TN.portal ? 257 : TN ? river || AHC || GND ? 129 : 65 : AHC || GND ? 129 : river ? 65 : 33, NG = G - 1, step = span / NG;
  const pos = new Float32Array(G * G * 3 + 4 * G * 3), uv = new Float32Array(G * G * 2 + 4 * G * 2), hs = new Float32Array(G * G);
  for (let j = 0; j < G; j++) for (let i = 0; i < G; i++) { const X = X0 + i * step, Y = Y0 + j * step; let h = hPixF(X, Y); h = h > -.8 ? Math.max(h, .3) : Math.min(h, -3); const [la, lo] = pxLL(X, Y), [wx, wz] = TW(la, lo), k = j * G + i;
    pos.set([wx, h, wz], k * 3); uv.set([i / NG, j / NG], k * 2); hs[k] = h; }
  if (!near && wet) for (let v = 0; v < G * G; v++) if (hs[v] < -.8) { const X = X0 + v % G * step, Y = Y0 + (v / G | 0) * step; if (wet.at(X, Y) < 40 && !seaBy(X, Y, wet.at)) { hs[v] = -.4; pos[v * 3 + 1] = -.4; } } // low rivers seen from afar: the edge comes from the outline here too, not from these wide steps
  if (river) bedIn(pos, hs, G, wet, X0, Y0, step, MPP, TN, TW);
  const WPX = (wx, wz) => mercPx(o.lat - wz / ky, o.lon + wx / KX), wetAt = wet && ((wx, wz) => wet.at(...WPX(wx, wz))), wideAt = river ? (wx, wz) => wet.wide(...WPX(wx, wz)) : () => 99, levAt = (wx, wz) => wet.lev(...WPX(wx, wz));
  const res = { id: m.id, key: m.key, z, layers: [], inst: {}, portals: [], signs: [] };
  // rail structures in this chunk
  const CORR = [], GTR = [], SIDE = near && AHD && T3K ? new Side({}) : null;
  const slb = new Map(), slabs = nm => { if (!slb.has(nm)) slb.set(nm, slabsOf(nm, TW)); return slb.get(nm); };
  const roofGone = (f, W) => { const y = f.a ? f.y0 : 0; return onSlab(W.slice(0, -1), slabRoom(slabs(f.s).map(q => ({ ...q, isl: [{ w0: q.x0 - 3, w1: q.x1 + 3, top: q.isl[0].top }] }))).filter(q => y >= q.top + 2.4 && y <= q.top + 6.6)); };
  const platGone = (f, W) => { const L = slabRoom(slabs(f.s)); if (!L.length) return false; const p = W.slice(0, -1), I = earcut(p); let A = 0, H = 0; for (let i = 0; i < I.length; i += 3) { const [a, b, c] = [p[I[i]], p[I[i + 1]], p[I[i + 2]]], ar = Math.abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])), n = ar > 60 ? 4 : 2; for (let u = 0; u < n; u++) for (let v = 0; u + v < n; v++) { const r = (u + .33) / n, t = (v + .33) / n, x = a[0] + (b[0] - a[0]) * r + (c[0] - a[0]) * t, z = a[1] + (b[1] - a[1]) * r + (c[1] - a[1]) * t; A += ar; for (const q of L) { if (x < q.x0 || x > q.x1 || z < q.z0 || z > q.z1) continue; let s = 0; for (let e = 0; e < 4; e++) s += sideOf(q.P[e], q.P[(e + 1) % 4], [x, 0, z]) > 0 ? 1 : -1; if (Math.abs(s) === 4) { H += ar; break; } } } } return H > A * .3; };
  const rooms = new Set(), xpl = new Geo(); let plat = new Geo(); const deck = new Geo(), wall = new Geo(), bar = new Geo(), bed = new Geo(), slab = new Geo(), rail = new Geo(), wire = new Geo(), tube = new Geo(), stg = new Geo(), piers = [], poles = [], cols = [];
  const trk = near && T3K ? new Track() : null; const L15 = (near ? BUCKET15 : BUCKET13).get(x + ',' + y); const occ = new Set(), cell = 15, mark = (wx, wz, r) => { for (let a = -r; a <= r; a++) for (let b = -r; b <= r; b++) occ.add((Math.floor(wx / cell) + a) + ',' + (Math.floor(wz / cell) + b)); };
  const TRK = []; if (L15) for (const [k2, list2] of L15) { const S2 = SAMP[k2]; for (const q of list2) { const [wx, wz] = TW(S2.la[q], S2.lo[q]); TRK.push([wx, wz, k2]); } }
  const onOtherTrack = (px, pz, k) => { for (const q of TRK) if (q[2] !== k && (q[0] - px) * (q[0] - px) + (q[1] - pz) * (q[1] - pz) < 49) return true; return false; };
  if (L15) for (const [k, list] of L15) { const T = TRACK[k], S = SAMP[k], mini = RAIL[k].mini, DW = mini ? 2.6 : 6.2; const lo = Math.max(0, list[0] - 1), hi = Math.min(T.n - 1, list[list.length - 1] + 1);
    const stIn = new Set(); for (const s of STATIONS) if (s[0] === k && s[2] + s[3] >= lo && s[2] - s[3] <= hi) for (let q = s[2] - s[3]; q <= s[2] + s[3]; q++) stIn.add(q);
    const P = i => { const [wx, wz] = TW(S.la[i], S.lo[i]), a = Math.max(0, i - 1), b = Math.min(T.n - 1, i + 1), [ax, az] = TW(S.la[a], S.lo[a]), [bx, bz] = TW(S.la[b], S.lo[b]), dx = bx - ax, dz = bz - az, L = Math.hypot(dx, dz) || 1; return [wx, T.z[i] / 10, wz, -dz / L, dx / L, Math.atan2(dz, dx)]; };
    const base = mini ? 0 : 2.3, offsAt = (i, full) => { const r = stInfl(k, i); if (!r && !full) return { o: mini ? [0] : [2.3, -2.3], b: 0 }; const [q, b] = r || [[0, 0, 0, base, base, base, base, 0], 0], f = T => base + (T - base) * b;
      if (q[8]) return { o: q[8].map(v => v > 0 ? f(v) : -f(-v)), b }; // a station with its own list of platform tracks (Tokyo): they fan out from the two running lines
      return { o: mini ? [f(q[3]), -f(q[4])] : [f(q[3]), f(q[5]), -f(q[4]), -f(q[6])], b }; };
    const own = new Set(list); for (let i = lo; i < hi; i++) { if (T.t[i] === 2 && T.t[i + 1] === 2) { if (near) { // shallow tunnel: show the concrete tube where the ground cover is thin (it hides itself under real hills)
        const A = P(i), B = P(i + 1), cA = hLL(S.la[i], S.lo[i]) - A[1], cB = hLL(S.la[i + 1], S.lo[i + 1]) - B[1];
        if (Math.min(cA, cB) < 11) { const R_ = mini ? 3.4 : 5.8, Y_ = mini ? 2.6 : 4.2, n_ = 9, pt = (q, a, r) => [q[0] + q[3] * Math.cos(a) * r, q[1] + Y_ + Math.sin(a) * r, q[2] + q[4] * Math.cos(a) * r];
          for (let s_ = 0; s_ < n_; s_++) { const a0 = s_ / n_ * Math.PI, a1 = (s_ + 1) / n_ * Math.PI; tube.quad(pt(A, a0, R_), pt(B, a0, R_), pt(B, a1, R_), pt(A, a1, R_), [.6, .59, .56]); }
          for (const sd of [1, -1]) tube.quad([A[0] + A[3] * R_ * sd, A[1] - 1, A[2] + A[4] * R_ * sd], [B[0] + B[3] * R_ * sd, B[1] - 1, B[2] + B[4] * R_ * sd], [B[0] + B[3] * R_ * sd, B[1] + Y_, B[2] + B[4] * R_ * sd], [A[0] + A[3] * R_ * sd, A[1] + Y_, A[2] + A[4] * R_ * sd], [.56, .55, .52]); } }
        continue; } const A = P(i), B = P(i + 1), full = !!(stInfl(k, i) || stInfl(k, i + 1)), OA = offsAt(i, full), OB = offsAt(i + 1, full), DWa = Math.max(DW, ...OA.o.map(v => Math.abs(v) + 2)), DWb = Math.max(DW, ...OB.o.map(v => Math.abs(v) + 2)); if (!near && (i % 2)) { }
      const off = (q, w, y) => [q[0] + q[3] * w, q[1] + y, q[2] + q[4] * w];
      const dc = [.76, .77, .78];
      const dvA = (i % 32) * 5, dvB = dvA + 5; // deck texture repeats every 5 m along the line
      if (trk) trk.piece(A, B, OA, OB, DWa, DWb, i, bedAt(k, i), mini, k === 'tokaido');
      else deck.quadU(off(A, DWa, 0), off(B, DWb, 0), off(B, -DWb, 0), off(A, -DWa, 0), T3K ? FARD : dc, [1, dvA, 1, dvB, 0, dvB, 0, dvA]);
      if (!near) for (let ti = 0; ti < Math.min(OA.o.length, OB.o.length); ti++) { const wa = OA.o[ti], wb = OB.o[ti], sl_ = T3K ? bedAt(k, i) > 0 : SLAB(k, i), hw = sl_ ? 1.17 : T3K ? 2.3 : 1.5; // far chunks: plain track bed and rails so the line never looks empty
        bed.quad(off(A, wa + hw, .2), off(B, wb + hw, .2), off(B, wb - hw, .2), off(A, wa - hw, .2), T3K ? FARB[bedAt(k, i)] : sl_ ? [.62, .62, .6] : [.47, .44, .41]);
        if (!T3K) for (const rw of [.7175, -.7175]) rail.quad(off(A, wa + rw + .05, .34), off(B, wb + rw + .05, .34), off(B, wb + rw - .05, .34), off(A, wa + rw - .05, .34), [.6, .6, .62]); }
      if (near) { if (!trk) for (const sd of [1, -1]) deck.quadU(off(A, DWa * sd, 0), off(B, DWb * sd, 0), off(B, DWb * sd, -2.4), off(A, DWa * sd, -2.4), [.7, .71, .72], [.5, dvA, .5, dvB, .5, dvB, .5, dvA]);
        if (!SIDE && !mini && !ahIn(k, i) && !stIn.has(i) && OA.b === 0 && OB.b === 0) { const uA = (i % 32) * 25 / 8, uB = uA + 25 / 8; for (const sd of [1, -1]) bar.quadU(off(A, 6 * sd, 0), off(B, 6 * sd, 0), off(B, 6 * sd, 1.8), off(A, 6 * sd, 1.8), [.95, .95, .95], [uA, 0, uB, 0, uB, 1, uA, 1]); } // sound barrier, textured in 8 m repeats
        if (!trk) for (let ti = 0; ti < Math.min(OA.o.length, OB.o.length); ti++) { const wa = OA.o[ti], wb = OB.o[ti], offB = (q, w, y) => q === A ? off(A, wa + w, y) : off(B, wb + w, y); { const w0 = 0, off = offB; if (!SLAB(k, i)) { const vA = (i % 64) * 40, vB = vA + 40; bed.quadU(off(A, w0 + 1.5, .2), off(B, w0 + 1.5, .2), off(B, w0 - 1.5, .2), off(A, w0 - 1.5, .2), [1, 1, 1], [1, vA, 1, vB, 0, vB, 0, vA]);
          for (const sd of [1, -1]) bed.quadU(off(A, w0 + 2.05 * sd, 0), off(B, w0 + 2.05 * sd, 0), off(B, w0 + 1.5 * sd, .2), off(A, w0 + 1.5 * sd, .2), [.9, .88, .86], [.02, vA, .02, vB, .06, vB, .06, vA]); }
          else { const vA = (i % 64) * 5, vB = vA + 5; slab.quadU(off(A, w0 + 1.17, .2), off(B, w0 + 1.17, .2), off(B, w0 - 1.17, .2), off(A, w0 - 1.17, .2), [1, 1, 1], [1, vA, 1, vB, 0, vB, 0, vA]);
          for (const sd of [1, -1]) slab.quadU(off(A, w0 + 1.17 * sd, 0), off(B, w0 + 1.17 * sd, 0), off(B, w0 + 1.17 * sd, .2), off(A, w0 + 1.17 * sd, .2), [.8, .8, .8], [0, vA, 0, vB, .01, vB, .01, vA]); }
          for (const rw of [.7175, -.7175]) { const c = w0 + rw; rail.quad(off(A, c + .036, .34), off(B, c + .036, .34), off(B, c - .036, .34), off(A, c - .036, .34), [.78, .79, .8]);
            for (const sd of [1, -1]) rail.quad(off(A, c + .036 * sd, .2), off(B, c + .036 * sd, .2), off(B, c + .036 * sd, .34), off(A, c + .036 * sd, .34), [.32, .27, .23]); } } }
        const trs = SIDE && trussOn(k, i); if (trs) { const n = Math.max(1, Math.round(trs[1] / trs[2])), L = trs[1] / n, s0 = trs[0] * 1000 - trs[1] / 2, a0 = i * 25; for (let j = Math.max(0, Math.ceil((a0 - s0) / L)); j <= n && s0 + j * L < a0 + 25; j++) { const u = (s0 + j * L - a0) / 25, X = A[0] + (B[0] - A[0]) * u, Z = A[2] + (B[2] - A[2]) * u, Y = A[1] + (B[1] - A[1]) * u; let g = hLL(S.la[i], S.lo[i]); const l = wideAt(X, Z) < 2 ? levAt(X, Z) : null; if (l != null) g = Math.min(g, l - 1); piers.push([X, Y - 2.4, Z, A[5], Math.max(1, Y - 2.4 - Math.max(-30, g - 1))]); } }
        if (i % 2 === 0) { let g = hLL(S.la[i], S.lo[i]), over = false; if (wideAt(A[0], A[2]) < 2) { const l = levAt(A[0], A[2]); if (l != null) { g = Math.min(g, l - 1); over = l < A[1] - 3.2; } } if (!trs && (T.t[i] === 1 || T.t[i] === 3 || over && T.t[i] !== 2)) piers.push([A[0], A[1] - 2.4, A[2], A[5], Math.max(1, A[1] - 2.4 - Math.max(-30, g - 1))]);
          const po = DWa + .4; if (!SIDE && !stIn.has(i) && !ahIn(k, i)) for (const sd of mini ? [1] : [1, -1]) { const tr_ = OA.o.filter(v => v * sd > -.01).map(v => Math.abs(v)), near_ = tr_.length ? Math.min(...tr_) : 2.3, PX = A[0] + A[3] * po * sd, PZ = A[2] + A[4] * po * sd; if (onOtherTrack(PX, PZ, k)) continue; poles.push([A[0] + A[3] * po * sd, A[1], A[2] + A[4] * po * sd, A[5], sd, Math.max(2, po - near_ + .8)]); } }
        if (!SIDE && i % 2 === 0 && !mini && !ahIn(k, i)) { const po2 = DWa + .4; if (!stIn.has(i) && !onOtherTrack(A[0] + A[3] * po2, A[2] + A[4] * po2, k) && !onOtherTrack(A[0] - A[3] * po2, A[2] - A[4] * po2, k)) (res.inst.portal = res.inst.portal || []).push([A[0], A[1], A[2], A[5], po2 * 2]);
          for (const v of OA.o) { const hz = v + (i % 4 === 0 ? .2 : -.2); (res.inst.hang = res.inst.hang || []).push([A[0] + A[3] * hz, A[1], A[2] + A[4] * hz, A[5]]); } }
        if (!SIDE && i % 2 === 0 && mini) for (const v of OA.o) (res.inst.hang = res.inst.hang || []).push([A[0] + A[3] * v, A[1], A[2] + A[4] * v, A[5], 1]);
        // overhead line: contact wire (zig-zag) and messenger wire over every track
        if (SIDE && !ahIn(k, i) && own.has(i)) { const near_ = [...OA.o].filter(v => v > -.01), lat = (w, j) => { const q = j ? B : A; return [q[0] + q[3] * w, q[2] + q[4] * w]; }, free = w => !onOtherTrack(...lat(w, 0), k) && !onOtherTrack(...lat(w, 1), k), tun = [-3, -2, -1, 0, 1, 2, 3].some(d => T.t[i + d] === 2), q = { k, i, A, B, DA: DWa, DB: DWb, OA: [], OB: [], o: OA.o, b: OA.b, t: T.t[i], mini, side: 1, st: stIn.has(i), bal: !bedAt(k, i), tun: T.t[i] === 2 || i && T.t[i - 1] === 2, many: OA.o.length > 2 && !(OA.b === 0), ok: (w, sd) => free(w * sd) };
          for (let j = 0; j < Math.min(OA.o.length, OB.o.length); j++) if (!q.OA.some((v, n) => Math.abs(v - OA.o[j]) < .05 && Math.abs(q.OB[n] - OB.o[j]) < .05)) { q.OA.push(OA.o[j]); q.OB.push(OB.o[j]); } if (mini) q.po = (near_.length ? Math.min(...near_) : 0) + 2.75;
          q.okp = free(DWa + .4) && free(-DWa - .4); q.sl = T.t[i] === 0 && T.t[i + 1] === 0 && !q.st && OA.b === 0 && OB.b === 0 && !(TN && tun) && !(GRD.length && grAt(S.la[i], S.lo[i])); SIDE.Q.push(q); }
        if (!SIDE && !ahIn(k, i)) for (let ti = 0; ti < Math.min(OA.o.length, OB.o.length); ti++) { const zg = j => (j % 4 === 0 ? .2 : j % 4 === 2 ? -.2 : 0), wa = OA.o[ti] + zg(i), wb = OB.o[ti] + zg(i + 1);
          for (const [hy, th] of [[6.3, .022], [7.5, .018]]) { const P1 = off(A, wa, hy), P2 = off(B, wb, hy); wire.quad([P1[0] - A[3] * th, P1[1], P1[2] - A[4] * th], [P2[0] - B[3] * th, P2[1], P2[2] - B[4] * th], [P2[0] + B[3] * th, P2[1], P2[2] + B[4] * th], [P1[0] + A[3] * th, P1[1], P1[2] + A[4] * th], [.12, .12, .13]);
            wire.quad([P1[0], P1[1] - th, P1[2]], [P2[0], P2[1] - th, P2[2]], [P2[0], P2[1] + th, P2[2]], [P1[0], P1[1] + th, P1[2]], [.12, .12, .13]);}
          for (let d = 1; d < 5; d++) { const t = d / 5, Q = off(A, wa + (wb - wa) * t, 0), R_ = off(B, wa + (wb - wa) * t, 0), X = Q[0] + (R_[0] - Q[0]) * t, Z = Q[2] + (R_[2] - Q[2]) * t, Y = A[1] + (B[1] - A[1]) * t;
            wire.quad([X - .012, Y + 6.3, Z], [X + .012, Y + 6.3, Z], [X + .012, Y + 7.5, Z], [X - .012, Y + 7.5, Z], [.25, .25, .26]); } }
        mark(A[0], A[2], 1); CORR.push([A[0], A[2], B[0], B[2], Math.max(DWa, DWb) + 1.5]); }
      if (T.t[i] === 0 && !(SIDE && SIDE.Q.length && SIDE.Q[SIDE.Q.length - 1].i === i && SIDE.Q[SIDE.Q.length - 1].sl)) GTR.push([A[0], A[2], A[1], DWa]);
      if (T.t[i] !== 2 && T.t[i + 1] === 2) res.portals.push([B[0], B[1], B[2], B[5], mini ? 1 : 0]); if (T.t[i] === 2 && T.t[i + 1] !== 2) res.portals.push([A[0], A[1], A[2], A[5] + Math.PI, mini ? 1 : 0]); }
    if (near) for (const q of SM[k] || []) if (q[2] >= list[0] && q[2] <= list[list.length - 1] && list.includes(q[2])) { rooms.add(q[1]); fillPlat(plat, k, q, TW, res); }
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
      { const q = (SM[k] || []).find(q => q[1] === s[1]), mid = pts.length >> 1, step_ = Math.max(2, Math.floor(pts.length / 4));
        // name boards beside each stopping track; with a list of platform tracks, back to back down the middle of every island platform
        const isl = q && q[8] ? (() => { const t = [...q[8]].sort((a, b) => a - b), o = []; for (let i = 0; i < t.length - 1; i++) if (t[i + 1] - t[i] > 8) o.push([1, (t[i] + t[i + 1]) / 2], [-1, (t[i] + t[i + 1]) / 2]); return o; })() : null;
        for (const [sd, off_] of isl || [[1, q ? q[3] : 2.3], [-1, q ? q[4] : 2.3]]) { if (!isl && mini && off_ < .5) continue; for (const j of [mid - step_, mid, mid + step_]) { const Q = pts[Math.max(0, Math.min(pts.length - 1, j))], lat_ = isl ? off_ : (off_ + 3.4) * sd;
            if (!dressed(k, s[1])) res.signs.push([s[1], Q[0] + Q[3] * lat_, Q[1] + (mini ? 1 : 1.25), Q[2] + Q[4] * lat_, Q[5], sd, k]); } } }
      if (!osm) (res.inst.station = res.inst.station || []).push(hh > 6 && !mini ? [c[0], g + hh / 2, c[2], c[5], mini ? 30 : 90, hh, mini ? 14 : 30] : [c[0] + c[3] * (mini ? 16 : 30), g + 4.5, c[2] + c[4] * (mini ? 16 : 30), c[5], mini ? 30 : 90, 9, mini ? 14 : 30]); } }
  if (near) { const SF = STF.get(x + ',' + y); if (SF) for (const f of SF) { let W = f.r.map(p => TW(p[0], p[1])); const base = Math.max(0, hLL(f.c[0], f.c[1]));
      if (GRD.length && grAt(f.c[0], f.c[1]) && (!f.a || f.x || inYard(f.c[0], f.c[1]) || f.k === 'b')) continue; // stands there already, or another line's platform
      if (f.k === 'p' && f.x) { rooms.add(f.s); if (f.x !== 2) W = clearPlat(W, f, TW); /* x:2: another line's platform that crosses under the Shinkansen deck or lies well clear of it, kept as drawn */ const up = f.y0 > base + 3; extrude(xpl, W, up ? f.y1 - 1.6 : Math.min(f.y0, base - .5), f.y1, [.62, .62, .6], [.74, .74, .72], 0, up ? 1 : 0);
        if (up) { const ax = axisOf(W), L = ax.l1 - ax.l0, n = Math.max(1, Math.floor(L / 12)); for (let q = 0; q <= n; q++) { const [px, pz] = ax.P(ax.l0 + L * q / n, (ax.w0 + ax.w1) / 2); (res.inst.rcol = res.inst.rcol || []).push([px, base - .5, pz, f.y1 - 1.6 - base + .5]); } } continue; }
      if (f.k === 'p') { rooms.add(f.s); const sp = snapPlat(W, f, TW); if (sp && !sp.W) continue; if (platGone(f, sp ? sp.W : W)) continue; if (sp) { W = sp.W; const top = sp.top; if (top - base > 3) { extrude(plat, W, top - 1.6, top, [.62, .62, .6], [.74, .74, .72], 0, 1); const ax = axisOf(W), L = ax.l1 - ax.l0, n = Math.max(1, Math.floor(L / 12)); for (let q = 0; q <= n; q++) { const [px, pz] = ax.P(ax.l0 + L * q / n, (ax.w0 + ax.w1) / 2); (res.inst.rcol = res.inst.rcol || []).push([px, base - .5, pz, top - 1.6 - base + .5]); } } else extrude(plat, W, Math.min(base - .5, top - 1.6), top, [.62, .62, .6], [.74, .74, .72], 0, 0); continue; } }
      if (f.k === 'p' && f.a && f.y0 > base + 3) { // elevated platform: slab on pillars, not a solid block and not floating
        extrude(plat, W, f.y1 - 1.6, f.y1, [.62, .62, .6], [.74, .74, .72], 0, 1); const ax = axisOf(W), L = ax.l1 - ax.l0, n = Math.max(1, Math.floor(L / 12));
        for (let q = 0; q <= n; q++) for (const wv of [ax.w0 + 1.2, ax.w1 - 1.2]) { if (ax.w1 - ax.w0 < 3 && wv !== ax.w0 + 1.2) continue; const [px, pz] = ax.P(ax.l0 + L * q / n, (ax.w1 - ax.w0) < 3 ? (ax.w0 + ax.w1) / 2 : wv); (res.inst.rcol = res.inst.rcol || []).push([px, base - .5, pz, f.y1 - 1.6 - base + .5]); } }
      else if (f.k === 'p') { const y0 = f.a ? Math.min(f.y0, base - .5) : base + f.y0, y1 = f.a ? f.y1 : base + f.y1; extrude(plat, W, y0, y1, [.62, .62, .6], [.74, .74, .72], 0, 0); }
      else if (f.k === 'r' && (f.n === '鼓門' || f.n === 'もてなしドーム')) { landmark(stg, f, W, base + 4.6, base + 5.2); }
      else if (f.k === 'r' && f.a && roofGone(f, W)) { } // the plain roof over a platform that has a real one
      else if (f.k === 'r') { const y0 = f.a ? f.y0 : base + f.y0, y1 = f.a ? f.y1 : base + f.y1, cb = f.a ? f.c : base, rc = hexC(f.rc || f.col, [.6, .64, .68]); extrude(stg, W, y0, y1, rc.map(v => v * .85), rc, 0, 1);
        const n = W.length - 1, st = Math.max(1, Math.floor(n / 14)); for (let i = 0; i < n; i += st) (res.inst.rcol = res.inst.rcol || []).push([W[i][0], cb, W[i][1], y0 - cb]); }
      else if (inPL(f.c[0], f.c[1]) && f.n !== '鼓門' && f.n !== 'もてなしドーム') { }
      else { let y0 = base + f.y0, y1 = base + f.y1; const ho = HOV[f.n]; if (ho) { y0 = base + ho[0]; y1 = base + ho[1]; }
        if (f.n === '鼓門' || f.n === 'もてなしドーム') { landmark(stg, f, W, y0, y1); continue; }
        // a station building drawn from the ground up right across the tracks and platforms (Omagari, Akita): over them it starts above the trains,
        // and its walls come down to the ground only clear of them, so nothing stands in the way of a train or of anybody on the platform
        const zt = overTrack(f, W, TW, y0, y1); if (zt != null) { const yb = zt.z + 6.2, wc = hexC(f.col, [.84, .83, .80]); for (let i = 0; i < W.length - 1; i++) { const a = W[i], b = W[i + 1], m = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 2)), pt = u => [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u];
            let s0 = null; for (let j = 0; j <= m; j++) { const p_ = pt((j + .5) / m), free = j < m && !zt.near(...p_) && !onSlab([[p_[0] - .3, p_[1] - .3], [p_[0] + .3, p_[1] - .3], [p_[0] + .3, p_[1] + .3], [p_[0] - .3, p_[1] + .3]], slabRoom(slabs(f.s))); if (free && s0 == null) s0 = j; if (!free && s0 != null) { const c = pt(s0 / m), d = pt(j / m); stg.quad([c[0], y0, c[1]], [d[0], y0, d[1]], [d[0], yb, d[1]], [c[0], yb, c[1]], wc); s0 = null; } } }
          y0 = yb; y1 = Math.max(y1, yb + 4.2); extrude(stg, W, y0, y0 + .1, wc, wc, 0, 1); }
        for (const [W_, ya, yb] of zt != null ? [[W, y0, y1]] : besideSlab(W, y0, y1, slabs(f.s))) { const W = W_, y0 = ya, y1 = yb; if (f.st && STY[f.s]) { const sty = [...STY[f.s]]; if (f.rc && sty[2] === 'f') sty[3] = f.rc; styledBuilding(stg, W, y0, y1, sty); landmark(stg, f, W, y0, y1); }
        else if (KIT && y1 - y0 > 6.5 && y0 <= base + 1 && await vtP) (res.tall = res.tall || []).push([W.slice(0, -1), y0, y1, hexC(f.col, [.8, .78, .74]), hexC(f.rc, [.5, .51, .52]), Math.abs(Math.round(f.c[0] * 1e5) * 31 + Math.round(f.c[1] * 1e5) * 17)]); // given real walls with the other buildings
        else { const wc = hexC(f.col, [.84, .83, .80]); extrude(stg, W, y0, y1, wc, hexC(f.rc, [.55, .57, .6]), Math.min(40, Math.max(1, Math.round((y1 - y0) / 4.2))), y0 > base + 1); } } } }
    for (const L of LANDMARKS) { const [px, py] = mercPx(L.la, L.lo); if (Math.floor(px / 32) === x && Math.floor(py / 32) === y) { const [lx, lz] = TW(L.la, L.lo); try { L.fn(stg, lx, lz, Math.max(0, hLL(L.la, L.lo))); } catch (e) { } } } }
  if (rooms.size) { const Q = [...rooms].flatMap(n => [...trackRoom(n, TW), ...slabRoom(slabs(n))]); plat = cutPlat(plat, Q); const X = cutPlat(xpl, Q), o = stg.p.length / 3; for (const v of X.p) stg.p.push(v); for (const v of X.c) stg.c.push(v); for (const v of X.i) stg.i.push(v + o);
    const inQ = (x, z, y0, y1) => Q.some(q => x > q.x0 && x < q.x1 && z > q.z0 && z < q.z1 && y0 < q.y + 4.5 && y1 > q.y + .3 && [0, 1, 2, 3].every(e => sideOf(q.P[e], q.P[(e + 1) % 4], [x, 0, z]) > 0)); if (res.inst.rcol) res.inst.rcol = res.inst.rcol.filter(c => !inQ(c[0], c[2], c[1], c[1] + c[3])); } // no pillar on the rails either
  const DTR = []; if (near) { let DS = DEPB.get(x + ',' + y); const PQ = DS && slabRoom(nearStations(m, o).flatMap(n => slabs(n)).map(f => ({ ...f, isl: f.isl.map(I => ({ w0: I.w0 - 2.2, w1: I.w1 + 2.2, top: I.top })) })));
    if (PQ && PQ.length) DS = DS.flatMap(s => { const [a, b] = s, A = TW(a[0], a[1]), B = TW(b[0], b[1]); if (!PQ.some(q => Math.max(A[0], B[0]) > q.x0 && Math.min(A[0], B[0]) < q.x1 && Math.max(A[1], B[1]) > q.z0 && Math.min(A[1], B[1]) < q.z1)) return [s]; // a yard track the map leads over a platform ends in front of it
      const n = Math.max(1, Math.ceil(Math.hypot(B[0] - A[0], B[1] - A[1]) / 6)), at = t => a.map((v, i) => v + (b[i] - v) * t), O = []; for (let i = 0; i < n; i++) { const c = at((i + .5) / n), p = TW(c[0], c[1]); if (!PQ.some(q => c[2] > q.top - 1.4 && c[2] < q.top + 5 && p[0] > q.x0 && p[0] < q.x1 && p[1] > q.z0 && p[1] < q.z1 && onSlab([[p[0] - .1, p[1] - .1], [p[0] + .1, p[1] - .1], [p[0] + .1, p[1] + .1], [p[0] - .1, p[1] + .1]], [q]))) O.push([at(i / n), at((i + 1) / n)]); } return O.length === n ? [s] : O; });
    if (DS) for (const [a, b, gg = 1] of DS) { // ballast, sleepers (texture) and rails; an embankment where the yard track is raised
      const [ax, az] = TW(a[0], a[1]), [bx, bz] = TW(b[0], b[1]), dx = bx - ax, dz = bz - az, L = Math.hypot(dx, dz); if (L < .05) continue; const nx = -dz / L, nz = dx / L, A = [ax, a[2], az, nx, nz], B = [bx, b[2], bz, nx, nz], off = (q, w_, y_) => [q[0] + q[3] * w_, q[1] + y_, q[2] + q[4] * w_];
      if (trk) { const v = L / (200 / 43); for (const s of [gg, -gg]) { trk.strip(A, B, 0, .135, s * 1.5, .135, 0, .135, s * 1.5, .135, 0, .5, .5 + Math.sign(s) * 1.5 / TW_, 0, v, 0, 0, s < 0); trk.strip(A, B, s * 1.5, .135, s * 2.2, -.3, s * 1.5, .135, s * 2.2, -.3, 0, .5 + Math.sign(s) * 1.5 / TW_, .5 + Math.sign(s) * 2.2 / TW_, 0, v, 0, 0, s < 0); } trk.rails(A, B, 0, 0, 0, 0, false, .75 * gg); }
      const vA = 0, vB = L; if (!trk) { bed.quadU(off(A, 1.5, .2), off(B, 1.5, .2), off(B, -1.5, .2), off(A, -1.5, .2), [1, 1, 1], [1, vA, 1, vB, 0, vB, 0, vA]);
      for (const sd of [1, -1]) bed.quadU(off(A, 2.05 * sd, 0), off(B, 2.05 * sd, 0), off(B, 1.5 * sd, .2), off(A, 1.5 * sd, .2), [.9, .88, .86], [.02, vA, .02, vB, .06, vB, .06, vA]);
      for (const c of [.7175, -.7175]) { rail.quad(off(A, c + .036, .34), off(B, c + .036, .34), off(B, c - .036, .34), off(A, c - .036, .34), [.78, .79, .8]); for (const sd of [1, -1]) rail.quad(off(A, c + .036 * sd, .2), off(B, c + .036 * sd, .2), off(B, c + .036 * sd, .34), off(A, c + .036 * sd, .34), [.32, .27, .23]); } }
      const ha = a[2] - a[3], hb = b[2] - b[3]; if (Math.max(ha, hb) > 1.2) for (const sd of [1, -1]) wall.quad(off(A, 2.05 * sd, 0), off(B, 2.05 * sd, 0), off(B, 2.6 * sd, -hb - .3), off(A, 2.6 * sd, -ha - .3), [.62, .6, .55]);
      else if (gg === 1) DTR.push([ax, az, bx, bz, Math.min(a[2], b[2])]); } }
  if (SNG && L15) for (const [k, list] of L15) { const T = TRACK[k], S = SAMP[k], mini = RAIL[k].mini, clear = k === 'joetsu' || k === 'hokuriku', lo = Math.max(0, list[0] - 1), hi = Math.min(T.n - 1, list[list.length - 1] + 1);
    const P = i => { if (T.t[i] === 2 || stInfl(k, i)) return null; const [wx, wz] = TW(S.la[i], S.lo[i]), a = Math.max(0, i - 1), b = Math.min(T.n - 1, i + 1), [ax, az] = TW(S.la[a], S.lo[a]), [bx, bz] = TW(S.la[b], S.lo[b]), dx = bx - ax, dz = bz - az, L = Math.hypot(dx, dz) || 1; return [wx, T.z[i] / 10, wz, -dz / L, dx / L]; };
    const n = hi - lo, lump = (x, z, j) => .8 + .4 * HSH(j * 7 + 3, 5);
    if (!mini) for (const sd of [1, -1]) { capLine(SNG, n, j => { const q = P(lo + j); return q && [q[0] + q[3] * 6 * sd, q[1] + 1.8, q[2] + q[4] * 6 * sd, q[3], q[4]]; }, [[-.13, 0, 0], [-.12, 0, .16], [0, 0, .24], [.12, 0, .16], [.13, 0, 0]]);
      if (!clear) capLine(SNG, n, j => { const q = P(lo + j); return q && [q[0], q[1], q[2], q[3] * sd, q[4] * sd]; }, T3K ? [[3.75, FOOT + .02, 0], [4.25, FOOT + .02, .42], [5.2, .02, .5], [5.95, .02, .56]] : [[3.9, .02, 0], [4.35, .02, .3], [5.2, .02, .5], [5.95, .02, .56]], lump); }
    if (!mini && !clear) capLine(SNG, n, j => P(lo + j), T3K ? [[-1.05, FOOT + .02, 0], [-.6, FOOT + .02, .42], [0, FOOT + .02, .56], [.6, FOOT + .02, .42], [1.05, FOOT + .02, 0]] : [[-.95, .02, 0], [-.55, .02, .3], [0, .02, .38], [.55, .02, .3], [.95, .02, 0]], lump);
    if (mini) for (const sd of [1, -1]) capLine(SNG, n, j => { const q = P(lo + j); return q && [q[0], q[1], q[2], q[3] * sd, q[4] * sd]; }, [[1.55, .03, 0], [2, .02, .45], [2.7, -.05, .8], [3.6, -.3, .95], [5.2, -.7, .4], [6.4, -1, 0]], lump); }
  // ground-level / cutting sections: lower the terrain mesh so it never covers the track
  if (DTR.length) for (let v = 0; v < G * G; v++) { const vx = pos[v * 3], vz = pos[v * 3 + 2]; let best = 1e9; // yard tracks: keep the ground just under the ballast
    for (const q of DTR) { const dx = q[2] - q[0], dz = q[3] - q[1], L2 = dx * dx + dz * dz || 1, u = Math.max(0, Math.min(1, ((vx - q[0]) * dx + (vz - q[1]) * dz) / L2)), d = Math.hypot(vx - q[0] - u * dx, vz - q[1] - u * dz); if (d < (G > 65 ? 34 : 9)) best = Math.min(best, q[4] - .25 + Math.max(0, d - 11) * .6); }
    if (best < pos[v * 3 + 1]) { pos[v * 3 + 1] = best; hs[v] = best; } }
  if (!TN && GTR.length) for (let v = 0; v < G * G; v++) { const vx = pos[v * 3], vz = pos[v * 3 + 2]; let best = 1e9;
    for (const q of GTR) { const d = Math.hypot(vx - q[0], vz - q[1]); if (d < q[3] + 22) { const lim = q[2] - .6 - Math.max(0, d - q[3] - 4) * .45; if (lim < best) best = lim; } }
    if (best < pos[v * 3 + 1]) { pos[v * 3 + 1] = best; hs[v] = best; } }
  let TB = []; if (TN) { const cut = conform(pos, hs, G, TN, TW); if (cut) res.cut = cut; TB = conform.tubes; }
  else if (!near) for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) for (const [k, L] of BUCKET13.get((x + a) + ',' + (y + b)) || []) { const T = TRACK[k], S = SAMP[k]; for (const i of L) if (T.t[i] === 2 || T.t[i + 1] === 2) { const [ax, az] = TW(S.la[i], S.lo[i]); TB.push({ ax, az, bx: ax, bz: az, ay: 1e4, by: 1e4, R: 30, crown: 0 }); } } // the far ground: no apron at all there, its cells are wide
  if (SIDE) { const hr = (wx, wz) => hLL(o.lat - wz / ky, o.lon + wx / KX), L = []; for (const q of SIDE.Q) if (q.sl) for (const e of [0, 1]) { const Q = e ? q.B : q.A; if (e && SIDE.pr.has(q.i + 1 + '|1' + q.k)) continue; L.push([Q[0], Q[2], Q[3], Q[4], SIDE.prof(q, e, 1, hr), SIDE.prof(q, e, -1, hr)]); }
    const cell = Math.abs(pos[3] - pos[0]) * 1.05; if (L.length) for (let v = 0; v < G * G; v++) { const vx = pos[v * 3], vz = pos[v * 3 + 2]; let b = 2500, n = null; for (const q of L) { const d = (vx - q[0]) ** 2 + (vz - q[1]) ** 2; if (d < b) { b = d; n = q; } } if (!n) continue; const w = (vx - n[0]) * n[2] + (vz - n[1]) * n[3], r = n[w > 0 ? 4 : 5], h = Side.lid(r, w, cell); if (h < pos[v * 3 + 1]) { pos[v * 3 + 1] = h; hs[v] = h; } } }
  if (near && GRD.length) for (let v = 0; v < G * G; v++) { const X = X0 + v % G * step, Y = Y0 + (v / G | 0) * step, q = grAt(...pxLL(X, Y)); if (q) { const d = .75 * Math.min(1, q[1] / 24); pos[v * 3 + 1] -= d; hs[v] -= d; } }
  if (AHC) for (let v = 0; v < G * G; v++) { const X = X0 + v % G * step, Y = Y0 + (v / G | 0) * step, q = ahAt(...pxLL(X, Y)), e = q[2] + .8; if (q[0] < e + 5) { const h = Math.min(pos[v * 3 + 1], q[0] < e ? q[1] - .45 : q[1] - .2 + .35 * (q[0] - e)); pos[v * 3 + 1] = h; hs[v] = h; } }
  const idx = thin(pos, hs, G, near ? .12 : .4);
  const skirtD = near ? 12 : 40; let sk = G * G; const edges = [[...Array(G).keys()].map(i => i), [...Array(G).keys()].map(i => (G - 1) * G + i), [...Array(G).keys()].map(j => j * G), [...Array(G).keys()].map(j => j * G + G - 1)];
  // the apron hanging from the edge of a chunk ends above any tunnel that passes under it; hanging on down it closed the bore like a wall
  const cellW = Math.max(Math.abs(pos[NG * 3] - pos[0]), Math.abs(pos[NG * G * 3 + 2] - pos[2])) / NG, apron = v => { const X = pos[v * 3], h = pos[v * 3 + 1], Z = pos[v * 3 + 2]; let b = h - skirtD; for (const g of TB) { const y = Math.max(g.ay, g.by) + g.crown + .5; if (y > b && dSeg(X, Z, g.ax, g.az, g.bx, g.bz) < g.R + 1.5 * cellW) b = Math.min(h - .05, y); } return b; };
  for (const e of edges) { const s0 = sk; for (const v of e) { pos.set([pos[v * 3], apron(v), pos[v * 3 + 2]], sk * 3); uv.set([uv[v * 2], uv[v * 2 + 1]], sk * 2); sk++; } for (let q = 0; q < G - 1; q++) { const a = e[q], b = e[q + 1], c = s0 + q, d = s0 + q + 1; idx.push(a, c, b, b, c, d, a, b, c, b, d, c); } }
  const nor = new Float32Array(pos.length); for (let j = 0; j < G; j++) for (let i = 0; i < G; i++) { const k = j * G + i, l = hs[j * G + Math.max(0, i - 1)], r = hs[j * G + Math.min(G - 1, i + 1)], u = hs[Math.max(0, j - 1) * G + i], d = hs[Math.min(G - 1, j + 1) * G + i];
    const dx = Math.hypot(pos[(j * G + Math.min(G - 1, i + 1)) * 3] - pos[(j * G + Math.max(0, i - 1)) * 3], 1), dz = Math.hypot(pos[(Math.min(G - 1, j + 1) * G + i) * 3 + 2] - pos[(Math.max(0, j - 1) * G + i) * 3 + 2], 1), nx = -(r - l) / dx, nz = -(d - u) / dz, L = Math.hypot(nx, 1, nz); nor.set([nx / L, 1 / L, nz / L], k * 3); }
  for (let v = G * G; v < sk; v++) nor.set([0, 1, 0], v * 3);
  { const b = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]; for (let k = 0; k < pos.length; k++) { const j = k % 3, v = pos[k]; if (v < b[j]) b[j] = v; if (v > b[j + 3]) b[j + 3] = v; } const c = [0, 1, 2].map(j => (b[j] + b[j + 3]) / 2); // its size, worked out here and not on the main thread
    res.terrain = { p: pos, n: nor, uv, i: new Uint32Array(idx), G, bb: b, bs: [...c, Math.hypot(b[3] - c[0], b[4] - c[1], b[5] - c[2])] }; }
  // ground height on the finished mesh (the triangles as drawn), for whatever stands on it
  const di_ = (pos[NG * 3] - pos[0]) / NG, dj_ = (pos[NG * G * 3 + 2] - pos[2]) / NG, meshH = (wx, wz) => { const fi = (wx - pos[0]) / di_, fj = (wz - pos[2]) / dj_; if (!(fi >= 0 && fj >= 0 && fi <= NG && fj <= NG)) return null;
    const i = Math.min(NG - 1, Math.floor(fi)), j = Math.min(NG - 1, Math.floor(fj)), u = fi - i, v = fj - j, H = (a, b) => hs[(j + b) * G + i + a];
    return u + v <= 1 ? H(0, 0) + u * (H(1, 0) - H(0, 0)) + v * (H(0, 1) - H(0, 0)) : H(1, 1) + (1 - u) * (H(0, 1) - H(1, 1)) + (1 - v) * (H(1, 0) - H(1, 1)); };
  if (SIDE && SIDE.Q.length) { const V = await vtP, HB = V ? V.B.map(b => TW(b.c[0], b.c[1])) : []; // how many houses stand within 75 m on this side
    SIDE.build({ gh: meshH, houses: (q, sd) => { const X = (q.A[0] + q.B[0]) / 2, Z = (q.A[2] + q.B[2]) / 2; let n = 0; for (const [x, z] of HB) { const dx = x - X, dz = z - Z; if (dx * dx + dz * dz < 6400 && (dx * q.A[3] + dz * q.A[4]) * sd > 4) n++; } return n; }, okay: (q, sd) => q.t !== 2 && q.ok(q.DA + 1.2, sd), morio: (STATIONS.find(s => s[1] === '盛岡' && s[0] === 'tohoku') || [0, 0, 1e9])[2], kanazawa: (STATIONS.find(s => s[1] === '金澤') || [0, 0, 1e9])[2] }); if (V && det) { const QL_ = [...SIDE.Q].map(q => [q.A[0], q.A[2], q.DA]), BX = V.B.filter(b => { const c = TW(b.c[0], b.c[1]); return QL_.some(q => (q[0] - c[0]) ** 2 + (q[1] - c[1]) ** 2 < 32400); }).map(b => b.ring.map(p => TW(p[0], p[1]))), GR = new Map(); for (const R of BX) { let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (const [X, Z] of R) { x0 = Math.min(x0, X); x1 = Math.max(x1, X); z0 = Math.min(z0, Z); z1 = Math.max(z1, Z); } for (let a = Math.floor((x0 - 1) / 20); a <= Math.floor((x1 + 1) / 20); a++) for (let b = Math.floor((z0 - 1) / 20); b <= Math.floor((z1 + 1) / 20); b++) { const k_ = a + ',' + b; if (!GR.has(k_)) GR.set(k_, []); GR.get(k_).push(R); } }
      const hit = (X, Z, r) => { for (const R of GR.get(Math.floor(X / 20) + ',' + Math.floor(Z / 20)) || []) { if (inRing(R, X, Z)) return true; for (let i = 0; i + 1 < R.length; i++) if (dSeg(X, Z, ...R[i], ...R[i + 1]) < r) return true; } return false; }, bx = [Math.min(pos[0], pos[NG * 3]), Math.max(pos[0], pos[NG * 3]), Math.min(pos[2], pos[NG * G * 3 + 2]), Math.max(pos[2], pos[NG * G * 3 + 2])];
      SIDE.streets(V.Rd.filter(r => !r.br).map(r => [r.w / 2, r.pts.map(p => TW(p[0], p[1]))]), hit, (X, Z) => { if (X < bx[0] || X > bx[1] || Z < bx[2] || Z > bx[3] || wetAt && wetAt(X, Z) < 2.5) return false; let b = 1e9; for (const q of QL_) { const d = (q[0] - X) ** 2 + (q[1] - Z) ** 2; if (d < b) b = d; } return b < 19600 && b > 15.5 * 15.5 + 156 && !(GRD.length && grAt(o.lat - Z / ky, o.lon + X / KX)); }); }
    res.side = SIDE.out(); }
  if (trk && trk.i.length) { res.layers.push({ kind: 'trk', ...trk.out() }); if (trk.seg.length) res.inst.seg = new Float32Array(trk.seg); }
  const SLB = res.slab; delete res.slab; for (const [g, kind] of [[deck, 'deck'], [bar, 'bar'], [bed, 'bed'], [slab, 'slab'], [plat, 'plat'], ...(SLB ? [[SLB, 'plat']] : [])]) if (g.i.length) res.layers.push({ kind, ...g.out() });
  { const j = joined([wall, rail, tube, wire, stg].map(g => { g.u = []; return g; })); if (j) { delete j.lay; res.layers.push({ kind: 'plain', ...j }); } } // everything in plain vertex colours is one draw
  res.inst.piers = piers; res.inst.poles = poles; res.inst.cols = cols;
  // OSM buildings and roads (near chunks)
  const ph = await photoP;
  if (near) { const V = await vtP; ahHouses(V); if (V) { const [la0, lo0] = tileLL(x, y, 15), [la1, lo1] = tileLL(x + 1, y + 1, 15), inC = (la, lo) => la <= la0 && la > la1 && lo >= lo0 && lo < lo1;
      const PB = []; let SETB = 0; const HS = [], DS = [], KI = KIT && Object.fromEntries(KIT.map((k, i) => [k.name, i])), RY = (x, z) => Math.round((z * .5 + .5) * 4095) + 4096 * Math.round((x * .5 + .5) * 4095), // which way it looks: cosine and sine
        SET = KIT && ((k, x, y, z, ox, oz, sx, sy, m, wc, h, lot) => { const c = wc.map(v => RTL(v * 255)); if (k > 'v') PB.push([DS.length, SETB, x, y, z, ox, oz, sx * PSIZE[k][0], sy * PSIZE[k][1]]); (k > 'a' ? DS : HS).push(x, y, z, RY(ox, oz), pk3(sx * 128, sy * 128, 128), pk3(...c), pk3(...c), KI[k] + (m ? 64 : 0) + 256 * (lot ?? HSH(h, 45) * 2047 | 0)); }), PXY = (X, Z) => { const [mx, my] = WP(X, Z); return [(mx - X0) / span, (my - Y0) / span]; }; const bg = new Geo(), rg = new Geo(), FG = [...Array(16)].map(() => new Geo()), RG = [...Array(3)].map(() => new Geo()), roof = new Geo(); bg.noUV = true; const bx = KIT ? new Geo() : bg; bx.noUV = true; bg.x = bx; /* what is too small to be seen from far away: foundations and the rims of flat roofs */ const SG = m.sn && det ? SNG : null;
      if (res.tall) { for (const [P, y0, y1, wc, rc, h] of res.tall) { const [bw, fh, , fac] = KIND.off; jpWalls(FG, bg, P, y0, y0, y1, { kind: 'off', bw, fh, gf: -1, fac, door: 0, noWin: 0, wc }, h, 0, SET); const tri = earcut(P), s0 = bg.p.length / 3; for (const p of P) { bg.p.push(p[0], y1, p[1]); bg.c.push(...rc); } for (let i = 0; i < tri.length; i += 3) bg.i.push(s0 + tri[i], s0 + tri[i + 2], s0 + tri[i + 1]); } delete res.tall; }
      const [cla, clo] = tileLL(x + .5, y + .5, 15), reg = regionOf(cla, clo), WP = (wx, wz) => mercPx(o.lat - wz / ky, o.lon + wx / KX);
      const SP = STP.get(x + ',' + y) || [];
      // buildings left out here (our own station buildings, PLATEAU areas, the track corridor, water): a building:part that stood on one
      // of them must go too, or it hangs in the air; parts also take the ground height of the building they stand on, not their own centroid
      // the line's own space, also where it runs in the next chunk or underground: open track, and tunnel tubes up to their crown. A building
      // over a tunnel stays only when its foot is above the tube, or its wall would stand across the bore and close the mouth
      const OPN = [], TUB = []; if (TN) for (const [k, ids] of TN.lines) { const T = TRACK[k], S = SAMP[k], mini = RAIL[k].mini; for (const i of ids) { if (i + 1 >= T.n) continue; const [ax, az] = TW(S.la[i], S.lo[i]), [bx, bz] = TW(S.la[i + 1], S.lo[i + 1]), tu = T.t[i] === 2 && T.t[i + 1] === 2; (tu ? TUB : OPN).push([ax, az, bx, bz, mini ? (tu ? 3.6 : 4.1) : (tu ? 6.2 : 7.7), Math.max(T.z[i], T.z[i + 1]) / 10 + (mini ? 6 : 9), Math.min(T.z[i], T.z[i + 1]) / 10]); } }
      const CLR = [...OPN, ...TUB]; // roads and ploughed snow stay out of the same space: no road at ground level across the rails, in a cutting or through a tube
      const inTube = b => { if (!TUB.length) return false; const W = b.ring.map(p => TW(p[0], p[1])); let g = hLL(b.c[0], b.c[1]); b.ring.forEach((p, i) => { g = Math.min(g, hLL(p[0], p[1]), meshH(W[i][0], W[i][1]) ?? 1e9); }); const near = TUB.filter(q => g - .5 + (b.mh > .5 ? b.mh : 0) < q[5]); return near.length > 0 && hitsTrack(W, near); };
      // no house stands in a river: gone when its middle, or a third of its outline, lies out in the wide water
      const inRiver = b => { if (wideAt(...TW(b.c[0], b.c[1])) < -2) return true; let n = 0, k = 0; for (let i = 0; i < b.ring.length - 1; i++) { const p = TW(...b.ring[i]), q = TW(...b.ring[i + 1]); for (const u of [0, .5]) { n++; if (wideAt(p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u) < -1.5) k++; } } return k > n * .3; };
      const GONE = new Map(), SLQ = nearStations(m, o).flatMap(n => slabRoom(slabs(n))), isGone = b => { let g = GONE.get(b); if (g === undefined) { g = SP.some(f => inPoly(b.c[0], b.c[1], f.r)) || inPL(b.c[0], b.c[1]) || hLL(b.c[0], b.c[1]) - .5 < -1 || river && inRiver(b) || hitsTrack(b.ring.map(p => TW(p[0], p[1])), CORR) || hitsTrack(b.ring.map(p => TW(p[0], p[1])), OPN) || inTube(b) || SLQ.length && onSlab(b.ring.map(p => TW(p[0], p[1])), SLQ); GONE.set(b, g); } return g; };
      const under = b => { if (!(b.mh > .5)) return null; let lo = null; for (const o of V.B) if (o !== b && o.mh < b.mh - .5 && o.h >= b.mh - 3 && (!lo || o.mh < lo.mh) && inPoly(b.c[0], b.c[1], o.ring)) lo = o; return lo; };
      const foot = b => { const W = b.ring.map(p => TW(p[0], p[1])); let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (const p of W) { x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); z0 = Math.min(z0, p[1]); z1 = Math.max(z1, p[1]); }
        for (let i = Math.floor(x0 / cell); i <= Math.floor(x1 / cell); i++) for (let j = Math.floor(z0 / cell); j <= Math.floor(z1 / cell); j++) { const px = (i + .5) * cell, pz = (j + .5) * cell; let c = false;
          for (let a = 0, q = W.length - 1; a < W.length; q = a++) if ((W[a][1] > pz) !== (W[q][1] > pz) && px < (W[q][0] - W[a][0]) * (pz - W[a][1]) / (W[q][1] - W[a][1]) + W[a][0]) c = !c; if (c) occ.add(i + ',' + j); } };
      const TOPS = new Set(); for (const b of V.B) if (b.mh > .5 && inC(b.c[0], b.c[1])) { const u = under(b); if (u) TOPS.add(u); }
      // aerial photos have a cast of their own (greenish, bluish), and most roofs are grey: what the greyer ones have in common is taken off all of them
      let cast = [1, 1]; if (KIT && ph) { const G = []; for (const b of V.B) if (inC(b.c[0], b.c[1]) && b.mh < .5 && b.h < 9) { const [u, v] = PXY(...TW(b.c[0], b.c[1])), i = u * ph.S | 0, j = v * ph.S | 0; if (i < 0 || j < 0 || i >= ph.S || j >= ph.S) continue; const k = (j * ph.S + i) * 4, c = [ph.data[k], ph.data[k + 1], ph.data[k + 2]]; if (Math.max(...c) < Math.min(...c) * 1.3 + 6) G.push(c); }
        const md = f => { const a = G.map(f).sort((x, y) => x - y); return a.length > 12 ? Math.max(.88, Math.min(1.14, a[a.length >> 1])) : 1; }; cast = [md(c => c[0] / c[1]) / .985, md(c => c[2] / c[1]) / 1.03]; }
      for (const b of V.B) { if (!inC(b.c[0], b.c[1])) continue; foot(b); mark(...TW(b.c[0], b.c[1]), 0); // keep forest trees off every building footprint, drawn here or by PLATEAU
        if (isGone(b)) continue; let gb = b, orphan = false; for (let k = 0, u; k < 6 && (u = under(gb)); k++) { if (isGone(u)) { orphan = true; break; } gb = u; }
        if (orphan || gb.mh > 30) continue; // an upper part whose lower part was left out, or that has nothing under it at all
        const [cx0, cz0] = TW(b.c[0], b.c[1]); const [gx, gy] = mercPx(gb.c[0], gb.c[1]), gl = DEMS.get((gx >> 8) + '_' + (gy >> 8)) ? gb : b, base = Math.min(hLL(gl.c[0], gl.c[1]), ...b.ring.map(p => { const [qx, qz] = TW(p[0], p[1]); const h = meshH(qx, qz); return h == null ? 1e9 : h; })) - .5;
        const hc = b.hc || b.c, hh = Math.abs(Math.imul(Math.round(hc[0] * 1e5), 73856093) ^ Math.imul(Math.round(hc[1] * 1e5), 19349663)) >> 1, /* from its place on the map, so that it is the same house whenever this piece of map is built */ Wr = b.ring.map(p => TW(p[0], p[1])), P0 = simpP(Wr.slice(0, -1)); if (P0.length < 3) continue;
        const A = Math.abs(areaP(P0)), ht = b.h - b.mh, low = b.mh < .5 && ht <= 8.5 && !TOPS.has(b), st = jpStyle(A, ht, low, densOf(V, b.c[0], b.c[1]), reg, k => HSH(hh, k));
        if (KIT) { const O = obbOf(P0), pit = low || (st.kind === 'fac' && st.roof !== 'flat'), q = k => HSH(hh, k), c = O && pit ? (ph && roofRGB(ph, O, PXY, cast)) || (st.rc || [.42, .42, .42]).map(v => v * 255) : null, k = c && A / O.ar > .76 ? kitFor(st, A, O, c, densOf(V, b.c[0], b.c[1]), q) : null; if (c && st.rc) st.rc = c.map(v => v / 255);
          if (k) { let g1 = -1e9, g0 = 1e9; for (const p of P0) { const g = meshH(p[0], p[1]) ?? base + .5; g1 = Math.max(g1, g); g0 = Math.min(g0, g); } const y = Math.min(g1, g0 + 3) + (g1 - g0 > .45 ? .1 : .03), mir = q(41) < .5, sy = .97 + .07 * q(42), big = KIT[k.i].name === 'R' ? Math.min(1.5, Math.max(1, k.sx)) : 1;
            if (y - g0 > (A < 24 ? .5 : 1.1)) { const w = P0.map(p => [O.cx + (p[0] - O.cx) * .96, O.cz + (p[1] - O.cz) * .96]), sa = Math.sign(areaP(w)) || 1; w.forEach((a, i) => { const b = w[(i + 1) % w.length]; wallQ(bx, a, b, base, y + .05, 0, 0, 0, 0, [.62, .61, .58], [(b[1] - a[1]) * sa, -(b[0] - a[0]) * sa]); }); }
            const wl = c3(A < 34 || KIT[k.i].name === 'R' ? pickL(WALL.fac, q(43)) : pickW(KWALL, q(43))).map(v => v * 255 * (.97 + .04 * q(44)));
            HS.push(O.cx, y, O.cz, RY(k.fx, k.fz), pk3(k.sx * 128, sy * big * 128, k.sz * 128), pk3(...c.map(RTL)), pk3(...wl.map(RTL)), k.i + (mir ? 64 : 0) + (k.metal && KIT[k.i].roof === 3 ? 128 : 0) + 256 * (q(45) * 2047 | 0));
            if (SG) { const co = k.fz, si = k.fx, L = KIT[k.i].roofs.map(R => { const Q = R.map(([X, Y, Z]) => { X *= k.sx * (mir ? -1 : 1); Z *= k.sz; return [O.cx + co * X + si * Z, y + Y * sy * big, O.cz - si * X + co * Z]; }); const e = Q[2].every((v, i) => Math.abs(v - Q[3][i]) < .01) ? Q.slice(0, 3) : Q; return mir ? e.reverse() : e; }); try { capRoof(SG, L, .5 + .12 * ((hh >> 3) % 5) / 4); } catch (e) { } }
            mark(cx0, cz0, 0); continue; } }
        // far away (lod 0): the same walls and windows under a flat roof that shows the aerial photo, no sheds, doors or footings
        if (!det && !KIT) { if (A < 24) { mark(cx0, cz0, 0); continue; } st.roof = 'flat'; st.door = false; }
        let gmax = -1e9, gmin = 1e9; for (const p of P0) { const g0 = meshH(p[0], p[1]), q = g0 == null ? base + .5 : g0; gmax = Math.max(gmax, q); gmin = Math.min(gmin, q); }
        // on a slope the ground floor stands on a concrete footing; on flat ground the wall runs into the ground (the strip seen below
        // the floor line is the plain top of the facade tile)
        const y0 = base + b.mh, home = st.kind === 'house' || st.kind === 'house2' || st.kind === 'farm', pl = (det || KIT) && b.mh < .5 && gmax - gmin > .45, fb = b.mh > .5 ? y0 : pl ? Math.min(gmax, gmin + 3) + (home ? .45 : .12) : gmax + .1;
        if (SG) for (const g of RG) g.cap = []; let ye = low ? fb + st.n * st.fh + (home ? .2 : 0) : Math.max(base + b.h, fb + 2.4), done = false;
        if (st.roof !== 'flat') { const O = obbOf(P0);
          if (O && A / O.ar > .86 && O.W > 2.4 && O.W < (st.kind === 'fac' ? 70 : 26)) { const hl = O.L / 2, hw = O.W / 2, R = [[-hl, -hw], [hl, -hw], [hl, hw], [-hl, hw]].map(([a, c]) => [O.cx + O.ux * a - O.uz * c, O.cz + O.uz * a + O.ux * c]);
            jpWalls(FG, bg, R, y0, fb, ye, st, hh, pl, SET); jpRoof(RG, bg, O, ye, st, hh); done = true; }
          else if (st.kind !== 'fac' && jpHipAny(RG, P0, ye, { ...st, pitch: Math.min(st.pitch, .45) })) { jpWalls(FG, bg, P0, y0, fb, ye, st, hh, pl, SET); done = true; } }
        const wS = .5 + .12 * ((hh >> 3) % 5) / 4;
        if (SG) { const L = []; for (const g of RG) { if (g.cap) L.push(...g.cap); g.cap = null; } if (done && RGC.length) L.push(...RGC); RGC.length = 0; if (!done) L.length = 0, L.push(P0.map(p => [p[0], ye + .05, p[1]])); if (L.length) try { capRoof(SG, L, wS); } catch (e) { } }
        if (!done && KIT && b.mh < .5 && A > 60) { const sa = Math.sign(areaP(P0)) || 1, c = st.wc.map(v => v ** 2.2 * .8); P0.forEach((a, i) => { const b = P0[(i + 1) % P0.length], o = [(b[1] - a[1]) * sa, -(b[0] - a[0]) * sa]; wallQ(bx, a, b, ye, ye + .42, 0, 0, 0, 0, c, o); wallQ(bx, a, b, ye, ye + .42, 0, 0, 0, 0, c.map(v => v * .8), [-o[0], -o[1]]); }); } // the low wall round a flat roof
        SETB++; if (!done) { jpWalls(FG, bg, P0, y0, fb, ye, st, hh, pl, SET); const tri = earcut(P0), s0 = roof.p.length / 3;
          for (const p of P0) { const [mx, my] = WP(p[0], p[1]); roof.p.push(p[0], ye + .05, p[1]); roof.c.push(1, 1, 1); roof.u.push((mx - X0) / span, (my - Y0) / span); }
          for (let i = 0; i < tri.length; i += 3) roof.i.push(s0 + tri[i], s0 + tri[i + 2], s0 + tri[i + 1]); }
        mark(cx0, cz0, 0); }
      for (const r of V.Rd) { const P2 = r.pts.map(p => [...TW(p[0], p[1]), p]), BR = r.br && river ? spanOver(P2, wideAt, levAt, (q => meshH(q[0], q[1]) ?? hLL(q[2][0], q[2][1]))) : null; for (let i = 0; i < P2.length - 1; i++) { const [ax, az, pa] = P2[i], [bx, bz, pb] = P2[i + 1]; if (!inC((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2) || GRD.length && grAt((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2)) continue;
          const L = Math.hypot(bx - ax, bz - az) || 1, nx = -(bz - az) / L * r.w / 2, nz = (bx - ax) / L * r.w / 2, n = Math.max(1, Math.ceil(L / 40)), c = .3 + .02 * (10 - r.w);
          const way = CLR.filter(q => dSeg((ax + bx) / 2, (az + bz) / 2, q[0], q[1], q[2], q[3]) < L / 2 + r.w + 12), n2 = BR ? Math.max(1, Math.ceil(L / 20)) : n;
          const piece = (u0, u1, fine) => { const x0 = ax + (bx - ax) * u0, z0 = az + (bz - az) * u0, x1 = ax + (bx - ax) * u1, z1 = az + (bz - az) * u1, la_0 = pa[0] + (pb[0] - pa[0]) * u0, lo_0 = pa[1] + (pb[1] - pa[1]) * u0, la_1 = pa[0] + (pb[0] - pa[0]) * u1, lo_1 = pa[1] + (pb[1] - pa[1]) * u1;
            const g0 = meshH(x0, z0), g1 = meshH(x1, z1), gy = (g, la, lo, u) => { const h = Math.max(.3, g == null ? hLL(la, lo) : g); return BR ? Math.max(h + .45, BR(i, u * L)) : h + (r.br ? 1.5 : .45); }, y0 = gy(g0, la_0, lo_0, u0), y1 = gy(g1, la_1, lo_1, u1);
            if (way.length) { const lo = Math.min(y0, y1), hi = Math.max(y0, y1), near = way.filter(q => hi > q[6] - .3 && lo < q[5] - 2.5); if (near.length && hitsTrack([[x0 + nx, z0 + nz], [x1 + nx, z1 + nz], [x1 - nx, z1 - nz], [x0 - nx, z0 - nz], [x0 + nx, z0 + nz]], near)) {
              const m = Math.ceil((u1 - u0) * L / 6); if (fine || m < 2) return; for (let k = 0; k < m; k++) piece(u0 + (u1 - u0) * k / m, u0 + (u1 - u0) * (k + 1) / m, true); return; } }
            rg.quad([x0 + nx, y0, z0 + nz], [x1 + nx, y1, z1 + nz], [x1 - nx, y1, z1 - nz], [x0 - nx, y0, z0 - nz], [c, c, c * 1.01]); mark(x0, z0, 0);
            if (BR) { for (const e of [1, -1]) { const a = [x0 + nx * e, y0 + .5, z0 + nz * e], b = [x1 + nx * e, y1 + .5, z1 + nz * e], d = [b[0], b[1] - 1.7, b[2]], f = [a[0], a[1] - 1.7, a[2]]; rg.quad(a, b, d, f, [.5, .52, .52]); rg.quad(b, a, f, d, [.5, .52, .52]); } // its sides, and a pillar every other piece where it stands in the water
              if (u0 > 0 && Math.round(u0 * n2) % 2 === 0 && wideAt(x0, z0) < -4) { const l = levAt(x0, z0); if (l != null && y0 - l > 2) { const tx = (bx - ax) / L * .7, tz = (bz - az) / L * .7, k = .8, C = [[x0 + nx * k + tx, z0 + nz * k + tz], [x0 - nx * k + tx, z0 - nz * k + tz], [x0 - nx * k - tx, z0 - nz * k - tz], [x0 + nx * k - tx, z0 + nz * k - tz]]; for (let q = 0; q < 4; q++) { const s = C[q], t = C[(q + 1) % 4]; rg.quad([s[0], y0 - 1, s[1]], [t[0], y0 - 1, t[1]], [t[0], l - 2, t[1]], [s[0], l - 2, s[1]], [.56, .56, .54]); rg.quad([t[0], y0 - 1, t[1]], [s[0], y0 - 1, s[1]], [s[0], l - 2, s[1]], [t[0], l - 2, t[1]], [.56, .56, .54]); } } } } };
          for (let s = 0; s < n2; s++) piece(s / n2, (s + 1) / n2); } }
      if (SG) { // what the ploughs leave: walls of snow along both sides of a road, open where another road comes in
        const RC = new Map(), ck = (x, z) => Math.floor(x / 3) + ',' + Math.floor(z / 3), segs = []; V.Rd.forEach((r, id) => { if (r.br) return; const P2 = r.pts.map(p => TW(p[0], p[1])); for (let i = 0; i < P2.length - 1; i++) { const [ax, az] = P2[i], [bx, bz] = P2[i + 1], L = Math.hypot(bx - ax, bz - az); if (L < .5) continue; const mx = (ax + bx) / 2, mz = (az + bz) / 2; if (mx < pos[0] - 60 || mx > pos[NG * 3] + 60) continue;
            for (let d = 0; d <= L; d += 2) for (let w = -r.w / 2; w <= r.w / 2; w += 2) { const u = d / L, k = ck(ax + (bx - ax) * u - (bz - az) / L * w, az + (bz - az) * u + (bx - ax) / L * w), q = RC.get(k); if (q === undefined) RC.set(k, id); else if (q !== id) RC.set(k, -1); }
            segs.push([ax, az, bx, bz, L, r.w, id]); } });
        let left = 900; for (const [ax, az, bx, bz, L, w, id] of segs) { if (left <= 0) break; const n = Math.max(1, Math.round(L / 7)), ux = (bx - ax) / L, uz = (bz - az) / L; left -= n; for (const sd of [1, -1]) capLine(SG, n, j => { const u = j / n, X = ax + (bx - ax) * u, Z = az + (bz - az) * u, h = meshH(X, Z); return h == null || CLR.some(q => h > q[6] - .7 && h < q[5] - 2.5 && dSeg(X, Z, q[0], q[1], q[2], q[3]) < q[4] + w / 2 + 3) ? null : [X - uz * sd * w / 2, Math.max(.3, h) + .4, Z + ux * sd * w / 2, -uz * sd, ux * sd]; },
            [[-.15, 0, 0], [.1, 0, .55], [.55, -.05, 1.02], [1.3, -.2, .95], [2.6, -.42, .4], [4.2, -.6, 0]], (x, z) => { const q = RC.get(ck(x, z)); return q !== undefined && q !== id ? 0 : .8 + .45 * HSH(Math.abs(Math.round(x * 1.7) * 31 + Math.round(z * 1.7) * 17), 3); }); } }
      if (HS.length) res.inst.houses = new Float32Array(HS); if (DS.length) res.inst.decor = new Float32Array(oneFront(PB, DS)); if (!KIT && bg.i.length) res.layers.push({ kind: 'bld', ...bg.out(1) }); for (const [k, L] of KIT ? [['fac', [...FG, ...RG, bg, bx]]] /* walls, roofs (16 to 18) and what is only painted (19, 20) in one draw */ : [['fac', FG], ['rf', RG]]) { const j = joined(L, 1); if (j) res.layers.push({ kind: k, ...j }); } if (roof.i.length) res.layers.push({ kind: 'roof', ...roof.out(1) }); res.lod = det || KIT ? 1 : 0; if (rg.i.length) res.layers.push({ kind: 'road', ...rg.out() }); }
  }
  const STQ = slabRoom(nearStations(m, o).flatMap(n => slabs(n)).map(f => ({ ...f, isl: [{ w0: f.x0 - 2, w1: f.x1 + 2, top: f.isl[0].top }] }))), onSt = (X, Z, r) => STQ.some(q => X > q.x0 - r && X < q.x1 + r && Z > q.z0 - r && Z < q.z1 + r && onSlab([[X - r, Z - r], [X + r, Z - r], [X + r, Z + r], [X - r, Z + r]], [q])); // no tree in a station
  if (AHC) { const a = pos[0], b = pos[NG * 3], c = pos[2], d = pos[NG * G * 3 + 2]; for (let i = Math.floor(Math.min(a, b) / cell); i <= Math.max(a, b) / cell; i++) for (let j = Math.floor(Math.min(c, d) / cell); j <= Math.max(c, d) / cell; j++) if (ahAt(o.lat - (j + .5) * cell / ky, o.lon + (i + .5) * cell / KX)[0] < 155) occ.add(i + ',' + j); }
  const WDS = woods({ near, onSt, ph, V: vtP ? await vtP : null, pos, G, NG, hs, meshH, occ, cell, TW, x, y, wetAt }); if (near) for (const g of GRD) { // trees where the photo shows them, standing by the kerb, in place of the scattered ones
    const old = WDS.bb || [], N = [], [la0, lo0] = tileLL(x, y, 15), [la1, lo1] = tileLL(x + 1, y + 1, 15), ks = []; let n0 = WDS.n0, ns = WDS.ns; for (const [u, w, s] of g.trees) { const X = u * g.dir[0] - w * g.dir[1], Z = u * g.dir[1] + w * g.dir[0], la = g.lat - Z / ky, lo = g.lon + X / g.kx; if (la > la0 || la <= la1 || lo < lo0 || lo >= lo1) continue; const [a, b] = TW(la, lo), h = meshH(a, b); if (h == null) continue; N.push(a, h + .55, b, s, 1 + HSH(Math.round(u * 7 + w * 31), 2) * .98, 0, 0); ks.push(1); }
    for (let q = 0; q < old.length; q += 7) { if (grAt(o.lat - old[q + 2] / ky, o.lon + old[q] / KX)) { if (q / 7 < WDS.n0) n0--; if (q / 7 < WDS.ns) ns--; continue; } for (let c = 0; c < 7; c++) N.push(old[q + c]); } if (N.length || old.length) { WDS.bb = N.length ? new Float32Array(N) : null; WDS.n0 = n0 + ks.length; WDS.ns = ns + ks.length; } if (ks.length || n0 < WDS.n0) WDS.canopy = null; }
  Object.assign(res.inst, WDS); res.terrain.wv = res.inst.wv;
  if (SNG && SNG.i.length) res.layers.push({ kind: 'cap', ...SNG.out() });
  if (ph) res.photo = ph.bitmap; if (wet && wet.tex) res.wet = { tex: wet.tex, S: wet.S }; res.low = hs.some(h => h < -.5); if (m.part) res.part = 1;
  return res;
}
const queue = []; let busy = 0, ORD = {}, work = 0, top = 0; const waitQ = [];
const turn = m => new Promise(r => { waitQ.push([m, r]); next(); }), next = () => { while (work < (top ? 1 : 2) && waitQ.length) { let k = 0; for (let i = 1; i < waitQ.length; i++) if ((ORD[waitQ[i][0].key] ?? 1e9) < (ORD[waitQ[k][0].key] ?? 1e9)) k = i; const [[m, r]] = waitQ.splice(k, 1); m.on = (ORD[m.key] ?? 9) < 1.6 ? 2 : 1; if (m.on > 1) top++; work++; r(); } };
self.onmessage = async e => { const m = e.data; if (m.type === 'ping') { self.postMessage({ pong: 1 }); return; }
  if (m.type === 'init') { initGround(m.ground); ahReady = initAhead(m.ahead); T3K = !!m.trk; KIT = m.kit || null; if (KIT) FLAT = m.flats; initRail(m); pump(); return; }
  if (m.type === 'chunk') { queue.push(m); pump(); }
  if (m.type === 'cancel') { const i = queue.findIndex(q => q.key === m.key); if (i >= 0) queue.splice(i, 1); }
  if (m.type === 'prio') { ORD = m.order; queue.sort((a, b) => (m.order[a.key] ?? 1e9) - (m.order[b.key] ?? 1e9)); } };
// nothing is built before the line data is here: a chunk built without it had no track, no cutting and no tunnel mouth, only bare hillside across the bore
async function pump() { while (RAIL && busy < 6 && queue.length) { const m = queue.shift(); busy++; buildChunk(m).then(r => { const tr = new Set(); for (const l of [r.terrain, r.wet, r.side, r.inst.canopy, r.inst, ...r.layers]) if (l) for (const k in l) if (ArrayBuffer.isView(l[k])) tr.add(l[k].buffer); /* everything is handed over, nothing copied */ if (r.photo) tr.add(r.photo); self.postMessage(r, [...tr]); })
    .catch(err => self.postMessage({ id: m.id, key: m.key, err: String(err && err.stack || err) })).finally(() => { busy--; if (m.on) { work--; if (m.on > 1) top--; next(); } pump(); }); } }
