// The time of year at a place: how deep the snow lies, how warm it is, what the trees and rice fields look like.
// Snow and temperature: Japan Meteorological Agency monthly normals 1991-2020 (deepest snow of the month, mean temperature) at about 30
// stations, blended by distance and height. Live days use the snow depth JMA stations are reporting now (AMeDAS) when it can be read.
// Between stations, and on mountains, the depth is an estimate.
(() => {
  // lat, lon, height m, deepest snow in cm Jan Feb Mar Apr Nov Dec, mean temperature Jan..Dec
  const ST = [
    [36.938, 138.817, 340, [173, 202, 159, 52, 6, 92], [-.4, -.1, 3, 9.2, 15.7, 19.9, 23.5, 24.7, 20.5, 14.3, 7.9, 2.3]], // Yuzawa
    [40.822, 140.769, 3, [83, 97, 70, 9, 14, 51], [-.9, -.4, 2.8, 8.5, 13.7, 17.6, 21.8, 23.5, 19.9, 13.5, 7.2, 1.4]],
    [38.908, 139.843, 3, [25, 23, 8, 0, 2, 15], [1.9, 2.2, 5.1, 10.2, 15.7, 20, 23.8, 25.5, 21.6, 15.6, 9.7, 4.5]],
    [39.698, 141.165, 155, [27, 32, 21, 3, 4, 19], [-1.6, -.9, 2.6, 8.7, 14.5, 18.8, 22.4, 23.5, 19.3, 12.6, 6.2, .8]],
    [37.893, 139.018, 4, [23, 23, 5, 0, 0, 8], [2.5, 3.1, 6.2, 11.3, 16.7, 20.9, 24.9, 26.5, 22.5, 16.7, 10.5, 5.3]],
    [37.107, 138.247, 13, [79, 95, 54, 2, 0, 32], [2.5, 2.7, 5.8, 11.7, 17, 20.9, 25, 26.4, 22.3, 16.4, 10.5, 5.3]],
    [38.262, 140.897, 39, [10, 9, 6, 1, 0, 6], [2, 2.4, 5.5, 10.7, 15.6, 19.2, 22.9, 24.4, 21.2, 15.7, 9.8, 4.5]],
    [37.759, 140.47, 67, [20, 15, 7, 1, 0, 12], [1.9, 2.5, 5.9, 11.7, 17.2, 20.7, 24.3, 25.5, 21.6, 15.6, 9.5, 4.3]],
    [38.255, 140.345, 153, [40, 47, 22, 2, 3, 26], [-.1, .4, 4, 10.2, 16.2, 20.3, 23.9, 25, 20.6, 14.1, 7.7, 2.4]],
    [39.717, 140.099, 6, [30, 32, 14, 1, 3, 19], [.4, .8, 4, 9.6, 15.2, 19.6, 23.4, 25, 21, 14.5, 8.3, 2.8]],
    [36.662, 138.192, 418, [26, 23, 8, 1, 1, 16], [-.4, .4, 4.3, 10.6, 16.4, 20.4, 24.3, 25.4, 21, 14.4, 7.9, 2.3]],
    [36.709, 137.202, 9, [40, 39, 10, 0, 0, 23], [3, 3.4, 6.9, 12.3, 17.5, 21.4, 25.5, 26.9, 22.8, 17, 11.2, 5.7]],
    [36.589, 136.633, 6, [27, 22, 7, 0, 0, 11], [4, 4.2, 7.3, 12.6, 17.7, 21.6, 25.8, 27.3, 23.2, 17.6, 11.9, 6.8]],
    [36.056, 136.222, 9, [39, 34, 10, 0, 0, 14], [3.2, 3.7, 7.2, 12.8, 18.1, 22, 26.1, 27.4, 23.1, 17.1, 11.3, 5.9]],
    [41.817, 140.753, 35, [34, 41, 28, 1, 9, 22], [-2.4, -1.8, 1.9, 7.3, 12.3, 16.2, 20.3, 22.1, 18.8, 12.5, 6, -.1]],
    [40.527, 141.522, 27, [15, 21, 17, 2, 1, 9], [-.7, -.2, 3.1, 8.6, 13.5, 16.7, 20.7, 22.6, 19.4, 13.5, 7.3, 1.7]],
    [35.276, 136.244, 87, [19, 15, 4, 0, 0, 8], [3.9, 4.2, 7.3, 12.4, 17.6, 21.8, 26.1, 27.5, 23.6, 17.7, 11.7, 6.5]],
    [35.692, 139.75, 25, [3, 3, 0, 0, 0, 0], [5.4, 6.1, 9.4, 14.3, 18.8, 21.9, 25.7, 26.9, 23.3, 18, 12.5, 7.7]],
    [33.582, 130.375, 3, [1, 1, 0, 0, 0, 0], [6.9, 7.8, 10.8, 15.4, 19.9, 23.3, 27.4, 28.4, 24.7, 19.6, 14.2, 9.1]],
    [36.342, 138.547, 999, [25, 28, 21, 6, 1, 12], [-3.3, -2.6, 1.1, 7, 12.3, 16, 20.1, 20.8, 16.7, 10.5, 4.8, -.5]],
    [37.08, 138, 55, [83, 91, 49, 1, 0, 30], [2.2, 2.1, 4.9, 10.4, 15.8, 19.8, 23.9, 25.1, 21.1, 15.5, 9.9, 4.8]],
    [37.132, 140.215, 355, [18, 15, 8, 2, 1, 7], [.6, 1.2, 4.5, 10.2, 15.5, 19.1, 22.8, 23.7, 19.8, 14, 8.1, 3.1]],
    [38.757, 140.312, 105, [108, 126, 92, 19, 8, 58], [-.8, -.5, 2.4, 8.5, 14.8, 19.3, 23, 24.2, 19.9, 13.2, 6.7, 1.5]],
    [35.167, 136.965, 51, [3, 3, 0, 0, 0, 3], [4.8, 5.5, 9.2, 14.6, 19.4, 23, 26.9, 28.2, 24.5, 18.6, 12.6, 7.2]],
    [34.398, 132.462, 4, [3, 3, 0, 0, 0, 2], [5.4, 6.2, 9.5, 14.8, 19.6, 23.2, 27.2, 28.5, 24.7, 18.8, 12.9, 7.5]],
    [31.555, 130.547, 4, [2, 0, 0, 0, 0, 1], [8.7, 9.9, 12.8, 17.1, 21, 24, 28.1, 28.8, 26.3, 21.6, 16.2, 10.9]],
    [36.405, 139.06, 112, [5, 7, 1, 0, 0, 1], [3.7, 4.5, 7.9, 13.4, 18.6, 22.1, 25.8, 26.8, 22.9, 17.1, 11.2, 6.1]],
    // depth here is our own estimate (no normal found when this was made): Yokote, Nagaoka, Yonezawa, Koide, Iiyama, Shizuoka
    [39.32, 140.555, 59, [83, 107, 72, 10, 4, 42], [-1.3, -.8, 2.4, 8.9, 15.2, 19.7, 23.5, 24.7, 20.4, 13.6, 6.9, 1.1]],
    [37.45, 138.823, 22, [60, 74, 36, 1, 0, 23], [1.6, 1.8, 4.9, 11, 16.9, 21, 24.8, 26.2, 22, 15.9, 9.6, 4.2]],
    [37.912, 140.143, 247, [78, 96, 67, 8, 3, 37], [-.8, -.5, 2.7, 9.3, 15.6, 19.8, 23.4, 24.5, 20.1, 13.5, 7.1, 1.7]],
    [37.227, 138.963, 98, [148, 178, 137, 38, 2, 72], [.3, .5, 3.2, 9.2, 16.3, 20.7, 24.5, 25.7, 21.4, 14.9, 8.3, 2.8]],
    [36.875, 138.375, 311, [110, 139, 101, 18, 2, 53], [-1.6, -1.2, 2.4, 9.3, 15.7, 19.9, 23.7, 24.7, 20.4, 13.8, 7.2, 1.4]],
    [34.975, 138.4, 14, [0, 0, 0, 0, 0, 0], [6.9, 7.7, 10.7, 15.2, 19.2, 22.4, 26.1, 27.4, 24.5, 19.4, 14.3, 9.3]]];
  const R = Math.PI / 180, cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), sm = (a, b, v) => { const t = cl((v - a) / (b - a)); return t * t * (3 - 2 * t); };
  const doyOf = ds => Math.round((Date.parse(ds + 'T00:00:00Z') - Date.UTC(+ds.slice(0, 4), 0, 1)) / 864e5); // 0 = 1 January
  const snowOn = (S, doy) => { const d = (doy + 184) % 365, P = [[118, 0], [147, S[4]], [178, S[5]], [208, S[0]], [228, S[1]], [250, S[2]], [277, S[3]], [300, 0]]; if (d <= 118 || d >= 300) return 0; let i = 0; while (P[i + 1][0] < d) i++; const [a, x] = P[i], [b, y] = P[i + 1], v = x + (y - x) * (d - a) / (b - a); return v * v / (v + 15); }; // cm; the ordinary depth is under the month's deepest, and where little falls it is gone again in a day or two
  const tempOn = (T, doy) => { const u = ((doy - 14.5) / 30.42 + 12) % 12, i = Math.floor(u), f = u - i; return T[i] + (T[(i + 1) % 12] - T[i]) * f; };
  const W = (la, lo, alt, list, k) => { let s = 0; const w = list.map(q => { const dx = (q[1] - lo) * 111 * Math.cos(la * R), dy = (q[0] - la) * 111, dz = (alt - q[2]) * k, v = 1 / (dx * dx + dy * dy + dz * dz + 30) ** 1.8; s += v; return v; }); return w.map(v => v / s); };
  const memo = new Map();
  let OBS = null, obsT = 0, obsP = null;
  // depth (m) on the ground at a height of y metres is d + (y - y0) * dg; below zero there is none
  const altAt = (la, lo) => { const w = W(la, lo, 0, ST, 0); return ST.reduce((a, s, i) => a + w[i] * s[2], 0); }; // height of the towns round about, when the caller does not know its own
  function at(la, lo, alt, ds, live) { if (alt == null) alt = altAt(la, lo); const key = la.toFixed(2) + lo.toFixed(2) + Math.round(alt / 20) + ds + !!live + (live && OBS ? obsT : 0); let r = memo.get(key); if (r) return r;
    const doy = doyOf(ds), ST2 = ST, w = W(la, lo, alt, ST2, .12), wt = W(la, lo, alt, ST, .06), T = d => ST.reduce((a, s, i) => a + wt[i] * (tempOn(s[4], (d + 365) % 365) - (alt - s[2]) * .006), 0);
    let d = 0, peak = 0; const lg = v => Math.log(v + 1.5); ST2.forEach((s, i) => { d += w[i] * lg(snowOn(s[3], doy)); peak += w[i] * lg(s[3][1]); }); d = (Math.exp(d) - 1.5) / 100; peak = (Math.exp(peak) - 1.5) / 100; if (d < .012) d = 0; // blended in proportion, so one very snowy valley does not whiten the far side of the mountains
    if (live && OBS) { const O = OBS.map(o => [o[0], o[1], o[2], o[3]]), wo = W(la, lo, alt, O, .12); d = O.reduce((a, o, i) => a + wo[i] * o[3], 0) / 100; if (d < .015) d = 0; }
    const t = T(doy), lag = Math.min(t, .5 * t + .3 * T(doy - 30) + .2 * T(doy - 60)), hs = Math.max(alt + 60, alt + (lag + 1) / .006 - peak * 450); // height above which snow lies: colder air, and in snow country the winter's deep pack lasting into spring
    const dg = .0004 + cl(d, 0, 2) * .0014; r = { t, y0: alt, d: d > .004 ? d : -(hs - alt) * dg, dg, doy }; if (memo.size > 400) memo.clear(); memo.set(key, r); return r; }
  // plants: bare 0..1 (leaves gone), aut 0..1 (autumn colours), new growth, and what a rice field looks like: colour and how much of it to use
  function veg(la, lo, alt, ds) { if (alt == null) alt = altAt(la, lo); const vk = la.toFixed(2) + lo.toFixed(2) + Math.round(alt / 50) + ds; if (vk === veg.k) return veg.v; veg.k = vk; const doy = doyOf(ds), now = at(la, lo, alt, ds).t, back = n => { const d = new Date(Date.parse(ds + 'T00:00:00Z') - n * 864e5).toISOString().slice(0, 10); return at(la, lo, alt, d).t; };
    const spring = doy < 200, lag = spring ? back(8) : back(12), bare = spring ? 1 - sm(8, 13, lag) : 1 - sm(7, 11, lag), aut = spring ? 0 : sm(16.5, 11.5, lag) * (1 - bare);
    let fld, fa; // the aerial photos were mostly taken in the green months
    if (doy >= 112 && doy < 160) { fld = [.16, .2, .21]; fa = .75 * sm(112, 124, doy) * (1 - sm(140, 160, doy)); if (fa < .3) { fld = [.12, .2, .05]; fa = .3; } } // flooded and planted
    else if (doy >= 160 && doy < 232) { fld = [.1, .22, .04]; fa = .4; }
    else if (doy >= 232 && doy < 290) { fld = [.42, .33, .08]; fa = .65 * sm(232, 252, doy) * (1 - sm(266, 290, doy)); if (doy > 262) { fld = [.3, .25, .12]; fa = Math.max(fa, .5); } } // ripe, then stubble
    else { fld = [.24, .2, .125]; fa = .62; } // stubble and dry grass through the cold months
    return veg.v = { bare, aut, fld, fa, t: now }; }
  // what JMA's AMeDAS stations report right now: snow depth, and temperature, rain or snow and sky for when Open-Meteo does not answer
  let AMT = null, NOW = null; function observe() { if (obsP || Date.now() - obsT < 6e5) return obsP || Promise.resolve(); const B = 'https://www.jma.go.jp/bosai/amedas/'; obsT = Date.now();
    return obsP = (async () => { try { const t = (await (await fetch(B + 'data/latest_time.txt')).text()).trim(), h = t.slice(0, 13).replace(/[-T]/g, '') + '0000', /* snow depth is reported on the hour */ [T, M] = await Promise.all([AMT || fetch(B + 'const/amedastable.json').then(r => r.json()), fetch(B + 'data/map/' + h + '.json').then(r => r.json())]), L = [], N = []; AMT = T;
      const ok = v => v && v[0] != null && v[1] === 0; for (const k in M) { const m = M[k], q = T[k]; if (!q) continue; const la = q.lat[0] + q.lat[1] / 60, lo = q.lon[0] + q.lon[1] / 60; if (ok(m.snow)) L.push([la, lo, q.alt, m.snow[0]]); if (ok(m.temp)) N.push([la, lo, q.alt, m.temp[0], ok(m.precipitation1h) ? m.precipitation1h[0] : 0, ok(m.weather) ? m.weather[0] : null]); } if (L.length > 40) { OBS = L; memo.clear(); } if (N.length > 100) NOW = N; } catch (e) { } obsP = null; })(); }
  // the nearest station's weather in the form Open-Meteo gives it; null when nothing was read
  function nowAt(la, lo) { if (!NOW) return null; const c = Math.cos(la * R), D = (o, sky) => { let b = null, bd = 1e9; for (const q of NOW) { if (sky && q[5] == null) continue; const d = Math.hypot((q[0] - la) * 111, (q[1] - lo) * 111 * c) + Math.max(0, q[2] - 300) / 20; if (d < bd) { bd = d; b = q; } } return b; }, n = D(), s = D(0, 1), pr = n[4], sn = pr > 0 && n[3] < 1.6, sky = s ? s[5] : 1;
    return { temperature_2m: n[3], precipitation: pr, rain: sn ? 0 : pr, snowfall: sn ? pr : 0, weather_code: pr > 0 ? (sn ? (pr > 2 ? 73 : 71) : pr > 3 ? 63 : 61) : sky === 0 ? 1 : sky === 3 ? 45 : 3, cloud_cover: pr > 0 ? 95 : sky === 0 ? 15 : 90 }; }
  // sun: declination on that day, degrees above the horizon, and the times it rises and sets there (JST hours)
  const dec = ds => 23.44 * Math.sin(360 / 365 * (284 + doyOf(ds) + 1) * R) * R;
  const riseSet = (la, lo, ds) => { const D = dec(ds), c = (Math.sin(-.833 * R) - Math.sin(la * R) * Math.sin(D)) / (Math.cos(la * R) * Math.cos(D)), H = Math.acos(cl(c, -1, 1)) / R / 15, n = 12 - (lo - 135) / 15; return [n - H, n + H]; };
  window.SKSEA = { at, veg, observe, nowAt, dec, doyOf, riseSet, get obs() { return !!OBS; } };
})();
