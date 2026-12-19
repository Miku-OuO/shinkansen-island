// Background worker: downloads OpenStreetMap vector tiles and builds building / road geometry.
import { VectorTile } from 'https://cdn.jsdelivr.net/npm/@mapbox/vector-tile@2.0.3/+esm';
import Pbf from 'https://cdn.jsdelivr.net/npm/pbf@4.0.1/+esm';
const R2 = Math.PI / 180, ky = 110574, CACHE = new Map();
let URL0 = null;
async function tileURL() { if (!URL0) URL0 = (await (await fetch('https://tiles.openfreemap.org/planet')).json()).tiles[0]; return URL0; }
async function getTile(z, x, y) {
  const k = z + '/' + x + '/' + y; if (CACHE.has(k)) return CACHE.get(k);
  const p = (async () => { try { const u = (await tileURL()).replace('{z}', z).replace('{x}', x).replace('{y}', y); const r = await fetch(u); if (!r.ok) return null; return new Uint8Array(await r.arrayBuffer()); } catch (e) { return null; } })();
  CACHE.set(k, p); if (CACHE.size > 160) CACHE.delete(CACHE.keys().next().value); return p;
}
const tileF = (lat, lon, z) => { const n = 2 ** z, r = lat * R2; return [(lon + 180) / 360 * n, (1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2 * n]; };
const tileLL = (x, y, z) => { const n = 2 ** z; return [Math.atan(Math.sinh(Math.PI * (1 - 2 * y / n))) / R2, x / n * 360 - 180]; };
function tilesFor(o, half) { const KX = 111320 * Math.cos(o.lat * R2), z = 14, [ax, ay] = tileF(o.lat + half / ky, o.lon - half / KX, z), [bx, by] = tileF(o.lat - half / ky, o.lon + half / KX, z), t = [];
  for (let x = Math.floor(ax); x <= Math.floor(bx); x++) for (let y = Math.floor(ay); y <= Math.floor(by); y++) t.push([z, x, y]); return t; }
// ear-clipping triangulation (outer ring, holes bridged)
function earcut(data, holeIdx) { // minimal earcut port for small polygons
  const n = data.length / 2; const idx = []; let ring = []; const outerLen = holeIdx.length ? holeIdx[0] : n;
  for (let i = 0; i < outerLen; i++) ring.push(i);
  let area = 0; for (let i = 0; i < ring.length; i++) { const a = ring[i], b = ring[(i + 1) % ring.length]; area += data[a * 2] * data[b * 2 + 1] - data[b * 2] * data[a * 2 + 1]; }
  if (area < 0) ring.reverse();
  const cross = (a, b, c) => (data[b * 2] - data[a * 2]) * (data[c * 2 + 1] - data[a * 2 + 1]) - (data[b * 2 + 1] - data[a * 2 + 1]) * (data[c * 2] - data[a * 2]);
  const inside = (p, a, b, c) => cross(a, b, p) >= 0 && cross(b, c, p) >= 0 && cross(c, a, p) >= 0;
  let guard = 0; while (ring.length > 3 && guard++ < 5000) { let cut = false;
    for (let i = 0; i < ring.length; i++) { const a = ring[(i + ring.length - 1) % ring.length], b = ring[i], c = ring[(i + 1) % ring.length]; if (cross(a, b, c) <= 0) continue; let ok = true;
      for (const p of ring) { if (p === a || p === b || p === c) continue; if (inside(p, a, b, c)) { ok = false; break; } } if (ok) { idx.push(a, b, c); ring.splice(i, 1); cut = true; break; } }
    if (!cut) break; }
  if (ring.length === 3) idx.push(ring[0], ring[1], ring[2]); return idx; }
self.onmessage = async e => {
  const m = e.data;
  if (m.type === 'prefetch') { for (const t of tilesFor(m.o, m.half)) getTile(...t); return; }
  if (m.type !== 'build') return;
  const { o, half, grid } = m, KX = 111320 * Math.cos(o.lat * R2), TW = (lat, lon) => [(lon - o.lon) * KX, -(lat - o.lat) * ky];
  const G = new Float32Array(grid.h), GN = grid.n, GH = grid.half, H = (x, z) => { const fx = (x + GH) / (2 * GH) * (GN - 1), fz = (z + GH) / (2 * GH) * (GN - 1); const i = Math.max(0, Math.min(GN - 2, Math.floor(fx))), j = Math.max(0, Math.min(GN - 2, Math.floor(fz))), u = Math.min(1, Math.max(0, fx - i)), v = Math.min(1, Math.max(0, fz - j));
    return G[j * GN + i] * (1 - u) * (1 - v) + G[j * GN + i + 1] * u * (1 - v) + G[(j + 1) * GN + i] * (1 - u) * v + G[(j + 1) * GN + i + 1] * u * v; };
  const occ = new Set(m.occ), isOcc = (x, z) => occ.has(Math.floor(x / 30) + ',' + Math.floor(z / 30));
  const BP = [], BI = [], BC = [], RP = [], RI = [], RC = [], roadPts = []; let nb = 0;
  const RW = { motorway: [10, .30], trunk: [8, .32], primary: [7, .34], secondary: [6, .36], tertiary: [5, .38], minor: [3.6, .42], service: [2.6, .44] };
  const tiles = tilesFor(o, half), bufs = await Promise.all(tiles.map(t => getTile(...t)));
  for (let ti = 0; ti < tiles.length; ti++) { const buf = bufs[ti]; if (!buf) continue; let vt; try { vt = new VectorTile(new Pbf(buf)); } catch (er) { continue; } const [z, tx, ty] = tiles[ti];
    const ext = 4096, ll = p => tileLL(tx + p.x / ext, ty + p.y / ext, z);
    const bl = vt.layers.building; if (bl) for (let f = 0; f < bl.length && nb < 60000; f++) { const ft = bl.feature(f); if (ft.type !== 3) continue; const rings = ft.loadGeometry(); const hgt = Math.max(3, +ft.properties.render_height || 7), mh = +ft.properties.render_min_height || 0;
      const W = rings.map(r => r.map(p => TW(...ll(p)))); let outer = null, holes = [];
      const flush = () => { if (outer) addB(outer, holes); outer = null; holes = []; };
      for (const r of W) { let a = 0; for (let i = 0; i < r.length - 1; i++) a += r[i][0] * r[i + 1][1] - r[i + 1][0] * r[i][1]; if (a >= 0) { flush(); outer = r; } else holes.push(r); } flush();
      function addB(r, hs) { const cx0 = r.reduce((s, p) => s + p[0], 0) / r.length, cz0 = r.reduce((s, p) => s + p[1], 0) / r.length; if (Math.abs(cx0) > half || Math.abs(cz0) > half) return; if (isOcc(cx0, cz0) && hgt < 40) return; const base = H(cx0, cz0) - .5; if (base < -1) return; nb++;
        const shade = .78 + ((Math.abs(cx0 * 7 + cz0 * 13) | 0) % 17) / 80, y0 = base + mh, y1 = base + hgt;
        for (const ring of [r, ...hs]) for (let i = 0; i < ring.length - 1; i++) { const s = BP.length / 3, a = ring[i], b = ring[i + 1]; BP.push(a[0], y0, a[1], b[0], y0, b[1], b[0], y1, b[1], a[0], y1, a[1]); BI.push(s, s + 2, s + 1, s, s + 3, s + 2); for (let k = 0; k < 4; k++) BC.push(shade * .88, shade * .87, shade * .85); }
        // roof: outer ring only (holes rare on buildings)
        const pts = r.slice(0, -1), flat = []; for (const p of pts) flat.push(p[0], p[1]); const tri = earcut(flat, []), s = BP.length / 3;
        for (const p of pts) { BP.push(p[0], y1, p[1]); BC.push(shade, shade * .99, shade * .96); } for (let i = 0; i < tri.length; i += 3) BI.push(s + tri[i], s + tri[i + 2], s + tri[i + 1]); } }
    const tl = vt.layers.transportation; if (tl) for (let f = 0; f < tl.length; f++) { const ft = tl.feature(f); if (ft.type !== 2) continue; const cl = ft.properties.class, w = RW[cl]; if (!w || ft.properties.brunnel === 'tunnel') continue; const br = ft.properties.brunnel === 'bridge';
      for (const line of ft.loadGeometry()) { const pts = line.map(p => TW(...ll(p))), dense = [];
        for (let i = 0; i < pts.length - 1; i++) { const [x1, z1] = pts[i], [x2, z2] = pts[i + 1], L = Math.hypot(x2 - x1, z2 - z1), n = Math.max(1, Math.ceil(L / 40)); for (let j = 0; j < n; j++) dense.push([x1 + (x2 - x1) * j / n, z1 + (z2 - z1) * j / n]); } if (pts.length) dense.push(pts[pts.length - 1]);
        if (dense.length < 2) continue; const s = RP.length / 3;
        dense.forEach((q, i) => { const a = dense[Math.max(0, i - 1)], b = dense[Math.min(dense.length - 1, i + 1)], dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz) || 1, nx = -dz / L * w[0] / 2, nz = dx / L * w[0] / 2, y = Math.max(.3, H(q[0], q[1])) + (br ? 1.5 : .45);
          RP.push(q[0] + nx, y, q[1] + nz, q[0] - nx, y, q[1] - nz); for (let k = 0; k < 2; k++) RC.push(w[1], w[1], w[1] * 1.01); if (i % 2 === 0) roadPts.push(q[0], q[1]); });
        for (let i = 0; i < dense.length - 1; i++) { const a = s + i * 2; RI.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); } } } }
  const out = { id: m.id, BP: new Float32Array(BP), BI: new Uint32Array(BI), BC: new Float32Array(BC), RP: new Float32Array(RP), RI: new Uint32Array(RI), RC: new Float32Array(RC), roadPts: new Float32Array(roadPts), nb };
  self.postMessage(out, [out.BP.buffer, out.BI.buffer, out.BC.buffer, out.RP.buffer, out.RI.buffer, out.RC.buffer, out.roadPts.buffer]);
};
