// What lies under the rails, for every 25 m of every line: 0 ballast with concrete sleepers, 1 flat slabs with 8 fastenings a side, 2 the newer ones
// with 7, 3 slabs with a hole in the middle. Used by the page and by the worker that builds the landscape.
// Known (track-km, hosenwiki.com): Tokaido all ballast; Sanyo ballast 95 % to Okayama and 31 % beyond; Tohoku to Morioka 10 %, Joetsu 5 %; the lines built later slabs.
// Where on those lines the ballast lies was not to be found. It is laid where slabs were avoided, on earthworks (t = 0), as much of it as the figures say: an estimate.
const KIND = {};
// the stretches on the ground: joined over short viaducts until they make up the share, or only the longest ones when there are more than that
function ground(t, a, b, share) { const run = gap => { const R = []; let s = -1, e = -1; for (let i = a; i < b; i++) if (t[i] === 0) { if (s < 0) s = i; else if (i - e > 1 && (i - e > gap + 1 || t.slice(e + 1, i).includes(2))) { R.push([s, e]); s = i; } e = i; } if (s >= 0) R.push([s, e]); return R; }, len = R => R.reduce((n, r) => n + r[1] - r[0] + 1, 0), want = share * (b - a);
  let R = run(0), g = 0; while (len(R) < want && g < 400) R = run(g += 2); if (len(R) > want * 1.1) { R.sort((p, q) => q[1] - q[0] - p[1] + p[0]); let n = 0; R = R.filter(r => n < want && (n += r[1] - r[0] + 1)); } return R; }
// t: how the line runs (0 ground, 1 viaduct, 2 tunnel, 3 bridge) every 25 m; at(name): where a station lies in it
export function setBed(k, t, at, mini) { const n = t.length, K = KIND[k] = new Uint8Array(n), put = (a, b, v) => K.fill(v, Math.max(0, a), Math.min(n, b)), lay = (a, b, s) => { for (const [p, q] of ground(t, a, b, s)) put(p, q + 1, 0); }, tunnels = (a, v) => { for (let i = a; i < n; i++) if (t[i] === 2) K[i] = v; };
  if (k === 'tokaido' || mini) return; put(0, n, 1);
  if (k === 'sanyo') { const o = at('岡山') || 0; put(0, o, 0); lay(o, n, .31); }
  else if (k === 'joetsu') lay(0, n, .05);
  else if (k === 'tohoku') { const m = at('盛岡') || n, h = at('八戶') || n; lay(0, m, .10); put(h, n, 2); tunnels(h, 3); }
  else if (k === 'hokuriku') { put(at('長野') || n, n, 2); tunnels(0, 3); }
  else put(0, n, 3); } // Kyushu, Nishi-Kyushu, Hokkaido
export const bedAt = (k, i) => { const K = KIND[k]; return K ? K[Math.max(0, Math.min(K.length - 1, i))] : 0; };
