// 彎道限速與超速出軌：只管不照時刻表跑的列車（駕駛模式、調度員模式接管的列車，都經過 drive.js 的 SKDRV）。
// 照時刻表跑的列車不會超速，不用檢查。
//
// 彎道半徑：從地圖上的路線（index.html 平滑過的 RAIL）算每 25 公尺的曲率。
// 限速：日本鐵道的曲線通過速度公式 V = √((C + Cd) × R / 11.8)
//   C 是實際超高（カント，mm），新幹線最多 200、迷你新幹線（山形、秋田，在來線規格）最多 105；
//   Cd 是容許的超高不足量，一般車 110 mm（東海道 R2500 彎道一般車限速 255 km/h 就是這樣來的），
//   有車體傾斜的車（N700 系列、E5、H5、E6）放寬到 180 mm（N700A 在 R2500 跑 285 km/h）。
// 出軌：離心力扣掉超高抵銷的部分，剩下的橫向加速度超過 2.6 m/s² 就翻車。
//   這個門檻是照 JR 福知山線事故（R304、超高 97 mm、限速 70 km/h，約 105 km/h 翻車）換算成新幹線的標準軌距得來的，
//   大約是限速的 1.5 倍；新幹線主線的大半徑彎道要開到 300 多 km/h 才會翻。
//
// 給別的檔案用的介面（window.SKCURVE）：
//   SKCURVE.at(tr, km)        這班車路徑上 km 處的彎道：{ R 公尺, lim 限速, der 出軌速度, turn 左彎 +1／右彎 -1 } 或 null（直線）
//   SKCURVE.ahead(tr, km, d)  前方 d 公里內最緊的彎道：{ dist 公里, R, lim, der, turn }
(() => {
  const SK = window.SK, DRV = window.SKDRV; if (!SK || !SK.RAIL || !DRV) return;
  const STEP = .025, G = 9.8, GAUGE = 1.5, AMAX = 2.6, CD = 110, CD_TILT = 180;
  const LINEMAX = { tokaido: 285, sanyo: 300, kyushu: 260, nishi: 260, tohoku: 320, hokkaido: 260, joetsu: 275, hokuriku: 260, yamagata: 130, akita: 130 };
  const TILT = new Set(['N700S', 'N700A', 'N700K', 'N700KM', 'E5', 'H5', 'E6']);
  const KX = lat => 111320 * Math.cos(lat * Math.PI / 180);

  // ---------- 每條線的曲率（第一次用到才算） ----------
  const PROF = {};
  function profile(k) {
    if (PROF[k]) return PROF[k]; const ln = SK.RAIL[k]; if (!ln || !ln.km) return null;
    const xy = ln.xy, K = ln.km, L = K[K.length - 1], n = Math.floor(L / STEP) + 1;
    const at = s => { let lo = 0, hi = K.length - 1; s = Math.max(0, Math.min(L, s)); while (lo < hi - 1) { const m = (lo + hi) >> 1; if (K[m] <= s) lo = m; else hi = m; }
      const u = (s - K[lo]) / ((K[hi] - K[lo]) || 1), A = xy[lo], B = xy[hi]; return [A[0] + (B[0] - A[0]) * u, A[1] + (B[1] - A[1]) * u]; };
    // radius of the circle through the points h km behind and ahead; the larger of two spans, so a kink in the surveyed line doesn't read as a hairpin
    const rad = (s, h) => { const a = at(s - h), b = at(s), c = at(s + h), kx = KX(b[1]), A = [(a[0] - b[0]) * kx, (a[1] - b[1]) * 110574], C = [(c[0] - b[0]) * kx, (c[1] - b[1]) * 110574];
      const cr = A[0] * C[1] - A[1] * C[0]; if (Math.abs(cr) < 1e-6) return [1e6, 0];
      return [Math.hypot(A[0], A[1]) * Math.hypot(C[0], C[1]) * Math.hypot(C[0] - A[0], C[1] - A[1]) / (2 * Math.abs(cr)), cr < 0 ? 1 : -1]; }; // (b-a)×(c-b) = -(A×C): positive is a left turn
    const R = new Float32Array(n), T = new Int8Array(n);
    for (let i = 0; i < n; i++) { const s = i * STEP, r1 = rad(s, .3), r2 = rad(s, .6); R[i] = Math.min(1e5, Math.max(r1[0], r2[0])); T[i] = r1[1] || r2[1]; if (ln.sw && s > K[ln.sw[0]] - .62 && s < K[ln.sw[2]] + .62) { R[i] = 1e5; T[i] = 0; } } // where the line turns back at a platform (Omagari) it is no curve
    return (PROF[k] = { R, T, n, mini: !!ln.mini, vmax: LINEMAX[k] || 260 });
  }
  // cant laid on a curve: enough to balance the line's top speed, no more than the line allows (less on the tight curves by the big stations)
  function curve(k, lkm, ser) {
    const P = profile(k); if (!P) return null; const i = Math.round(lkm / STEP); if (i < 0 || i >= P.n) return null;
    const R = P.R[i]; if (R > 6000) return null;
    const cm = P.mini ? 105 : Math.max(100, Math.min(200, 100 + 100 * (R - 400) / 1600)), C = Math.min(cm, 11.8 * P.vmax * P.vmax / R);
    const lim = Math.floor(Math.sqrt((C + (TILT.has(ser) ? CD_TILT : CD)) * R / 11.8) / 5) * 5;
    const der = Math.sqrt(R * (AMAX + G * C / 1000 / GAUGE)) * 3.6;
    return { R: Math.round(R), C: Math.round(C), lim: Math.min(lim, P.vmax), der: Math.floor(der), turn: P.T[i], posted: lim < P.vmax };
  }
  const bs = (p, kmv) => { let lo = 0, hi = p.km.length - 1; while (lo < hi - 1) { const m = (lo + hi) >> 1; if (p.km[m] <= kmv) lo = m; else hi = m; } return lo; };
  function lkAt(P, kmv) { const lo = bs(P, kmv), hi = Math.min(P.km.length - 1, lo + 1), u = (kmv - P.km[lo]) / ((P.km[hi] - P.km[lo]) || 1), a = P.lk[lo], b = P.lk[hi];
    if (a && b && a[0] === b[0]) return [a[0], a[1] + (b[1] - a[1]) * u]; return a || b || null; }
  // the curve under a point of a train's path, with the turn seen in the train's direction of travel
  function at(tr, km) {
    const P = tr.path; if (!P || !P.lk) return null; const m = lkAt(P, km); if (!m) return null; const c = curve(m[0], m[1], tr.ser); if (!c) return null;
    const a = lkAt(P, km + .03), b = lkAt(P, km - .03), fwd = a && b && a[0] === b[0] ? (a[1] >= b[1] ? 1 : -1) : 1;
    c.turn *= fwd; c.k = m[0]; return c;
  }
  function ahead(tr, km, d) { let best = null;
    for (let x = 0; x <= d; x += .05) { const c = at(tr, km + x); if (!c || !c.posted) { if (best && x - best.dist > .4) break; continue; } if (!best || c.lim < best.lim) { best = c; best.dist = x; } }
    return best; }

  // ---------- 出軌判定：列車車頭進入彎道時太快 ----------
  // the head has to stay over the derailing speed for 30 m: a lone sharp spot in the map data doesn't throw a train off
  const over = new Map(), warned = new Map(); // tr -> {m metres over the derailing speed, h last head km}; tr -> the curve already warned about
  const COL = () => window.SKCOL;
  DRV.on('tick', c => {
    const col = COL(); if (!col || !col.derail || c.state !== 'run' || c.dir < 0 || c.v < 30 || col.crashOf(c.tr)) { over.delete(c.tr); return; }
    const head = c.km + c.len / 2, cv = at(c.tr, head), o = over.get(c.tr);
    if (cv && c.v > cv.der) { const m = (o ? o.m + Math.max(0, head - o.h) * 1000 : 0); over.set(c.tr, { m, h: head });
      if (m >= 30) { over.delete(c.tr); const tight = ahead(c.tr, head, .6); // name the curve by its tightest part
        col.derail(c.tr, { kmh: Math.round(c.v), lim: Math.min(cv.lim, tight ? tight.lim : 999), R: Math.min(cv.R, tight ? tight.R : 1e9), out: cv.turn > 0 ? 1 : -1 }); } }
    else over.delete(c.tr);
  });
  // warnings: the player gets a line in the cab display, a dispatcher gets a toast for a train it runs
  const fresh = (tr, km) => { const w = warned.get(tr); if (w != null && Math.abs(w - km) < 1.5) return false; warned.set(tr, km); return true; }; // one warning per curve
  let hudEl = null, last = 0;
  function hud() {
    const pl = DRV.player(), dp = document.querySelector('#drv .dp'); if (!dp) return;
    if (!hudEl || !dp.contains(hudEl)) { hudEl = document.createElement('div'); hudEl.className = 'cv'; hudEl.style.cssText = 'display:none';
      const atc = dp.querySelector('.atc'); dp.insertBefore(hudEl, atc ? atc.nextSibling : null); }
    const c = pl && pl.state === 'run' && pl.dir > 0 ? ahead(pl.tr, pl.km + pl.len / 2, 2) : null;
    if (!c) { hudEl.style.display = 'none'; return; }
    const danger = pl.v > c.der - 8, fast = pl.v > c.lim + 2;
    hudEl.style.display = ''; hudEl.innerHTML = `${c.dist < .05 ? '彎道中' : '前方 ' + (c.dist >= 1 ? c.dist.toFixed(1) + ' km' : Math.round(c.dist * 1000) + ' m') + ' 彎道'}　限速 <b style="font-size:16px;color:${danger ? '#ff6b5a' : fast ? '#ffb21e' : '#fff'}">${c.lim}</b>`
      + `${danger ? '　<b style="color:#ff6b5a">太快了，會出軌！</b>' : ''}`;
    const at0 = pl.km + pl.len / 2 + c.dist;
    if (c.dist < .9 && pl.v > c.lim + 15 && fresh(pl.tr, at0)) { DRV.toast(pl.v > c.der - 8 ? `彎道限速 ${c.lim} km/h，這個速度會出軌` : `前方彎道限速 ${c.lim} km/h`, 'bad'); }
  }
  function dispatch() {
    for (const c of DRV.all()) { if (c.player || c.state !== 'run' || c.dir < 0 || c.v < 30) continue; const col = COL(); if (col && col.crashOf(c.tr)) continue;
      const cv = ahead(c.tr, c.km + c.len / 2, 1.5); if (!cv || c.v <= cv.der - 5) continue;
      if (!fresh(c.tr, c.km + c.len / 2 + cv.dist)) continue;
      SK.toast(`⚠ ${c.tr.kana} ${c.tr.no}號 進彎道太快會出軌`, `時速 ${Math.round(c.v)} km/h，前方彎道限速 ${cv.lim} km/h`); }
  }
  setInterval(() => { const t = performance.now(); if (t - last < 180) return; last = t; try { hud(); dispatch(); } catch (e) { console.warn(e); } }, 200);

  window.SKCURVE = { at, ahead, curve, profile, AMAX };
})();
