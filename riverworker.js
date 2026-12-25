// rivers and lakes for the map, read and unpacked away from the page's own thread. In: 0 for the country-wide file, 1 for its small rivers, else the name of a close-up cell.
// Out: Float32Arrays, x = degrees east of the piece's own origin times K, y = degrees south of it (what geoAt in index.html expects)
const K = Math.cos(36.5 * Math.PI / 180);
const pts = (q, p, lo, la) => { const A = new Float32Array(q.length); let x = 0, y = 0; for (let i = 0; i < q.length; i += 2) { x += q[i]; y += q[i + 1]; A[i] = (x * p - lo) * K; A[i + 1] = la - y * p; } return A; };
const cell = (lo, la) => ({ lo, la, x0: 9, x1: -9, y0: 9, y1: -9 });
const box = (c, A) => { for (let i = 0; i < A.length; i += 2) { c.x0 = Math.min(c.x0, A[i]); c.x1 = Math.max(c.x1, A[i]); c.y0 = Math.min(c.y0, A[i + 1]); c.y1 = Math.max(c.y1, A[i + 1]); } };
const country = d => { const p = 5e-4; return { c: d.c,
  r: d.r.map((L, i) => { const M = new Map(), w = i > 4 ? 2 : .5; for (const q of L) { const a = (Math.floor(q[0] * p / w) + .5) * w, b = (Math.floor(q[1] * p / w) + .5) * w, k = a + ',' + b; let c = M.get(k); if (!c) M.set(k, c = Object.assign(cell(a, b), { L: [], S: {} })); const A = pts(q, p, a, b); c.L.push(A); box(c, A); } return [...M.values()]; }),
  k: (d.k || []).map(q => { const c = Object.assign(cell(q[1][0] * p, q[1][1] * p), { a: q[0], S: {} }); c.L = q.slice(1).map(r => pts(r, p, c.lo, c.la)); box(c, c.L[0]); return c; }) }; };
// a close-up cell comes in handy bundles, each with its own box: what is off the screen is left out, and no single one takes long to paint. w: how wide the
// water in it is, in km (area against banks, in four steps), so shapes far thinner than a pixel can be left to the lines
const width = R => { let a = 0, l = 0; for (const A of R) for (let i = 0, j = A.length - 2; i < A.length; j = i, i += 2) { a += A[j] * A[i + 1] - A[i] * A[j + 1]; l += Math.hypot(A[i] - A[j], A[i + 1] - A[j + 1]); } return Math.abs(a) / l * 110.6; };
const near = d => { const c = cell(...d.o), f = L => { const M = new Map(), O = []; for (const q of L) { const R = q.map(r => pts(r, 2e-5, 0, 0)), A = R[0], v = width(R), w = v < .012 ? .006 : v < .025 ? .012 : v < .05 ? .025 : .05, k = Math.floor(A[0] / .14) + ',' + Math.floor(A[1] / .14) + ',' + w; let g = M.get(k);
  if (!g || g.n > 2500) { M.set(k, g = Object.assign(cell(...d.o), { L: [], S: {}, n: 0, w })); O.push(g); } for (const r of R) { g.L.push(r); g.n += r.length / 2; } box(g, A); box(c, A); } return O; }; c.P = f(d.p); c.W = f(d.w); c.L = f(d.l.map(r => [r])); return c; };
onmessage = async e => { const k = e.data; try { const d = await (await fetch(k === 1 ? 'rivers-small.json' : k ? 'rivers/' + k + '.json' : 'rivers.json')).json(), o = k && k !== 1 ? near(d) : country(d), T = []; const all = v => { for (const c of v) for (const A of c.L) T.push(A.buffer); };
  if (o.P) [o.P, o.W, o.L].forEach(all); else { o.r.forEach(all); all(o.k); } postMessage([k, o], T); } catch (x) { postMessage([k, null]); } };
