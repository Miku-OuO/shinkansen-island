// 掉格紀錄：開著「顯示 fps」時，把畫面變慢的時刻記在這支手機裡，設定 → 畫面可以複製成文字。不會傳到任何地方。
// For every frame it knows how long our own code took and in which part (at), what the graphics chip needed (gpu), what was new on it (probe) and
// which other code of the page was busy meanwhile (the browser's own list of long frames). What it writes down: single late frames and slow spells.
(() => {
  const now = () => performance.now(), KEY = 'si_rec', MAX = 70, MIN = 45, ver = (document.currentScript || {}).src || '';
  let on = false, cur = '', curT = 0, acc = {}, t0 = 0, busy = 0, last = 0, dirty = false, saved = 0, LO = [], T = [], med = [], md = 16, sec = null, spell = null, mn = null, late = null, gpu = 0, wt = -1, wn = -1, P = null, freshT = 0;
  let D = { v: 1, e: [], m: [] }; try { const o = JSON.parse(localStorage.getItem(KEY) || 'null'); if (o && o.v === 1 && Array.isArray(o.e) && Array.isArray(o.m)) D = o; } catch (e) { }
  const save = () => { if (!dirty) return; dirty = false; saved = now(); try { localStorage.setItem(KEY, JSON.stringify(D)); } catch (e) { } };
  addEventListener('visibilitychange', () => { if (document.hidden) { close(); save(); } last = 0; }); addEventListener('pagehide', save);
  const hhmm = t => new Date(t).toTimeString().slice(0, 8), r1 = v => Math.round(v * 10) / 10, qual = () => { const q = window.SKPERF && SKPERF.q(); return q ? Math.round(q.s * (q.pr || 1) * 100) : 0; };
  const top = (a, k = 1, n = 4, min = 1) => Object.entries(a).map(([x, v]) => [x, v / k]).filter(x => x[1] >= min).sort((x, y) => y[1] - x[1]).slice(0, n).map(([x, v]) => x + ' ' + r1(v)).join('、');
  const where = () => { try { return window.__3don && R.where && R.where() || '地圖'; } catch (e) { return '？'; } };
  const file = s => { const f = String(s || '').split('/').pop().split('?')[0]; return f || '網頁'; };
  // the browser's own word on what ran during a long frame (Chrome 123 and up)
  try { new PerformanceObserver(l => { for (const e of l.getEntries()) { if (!on) continue; const s = (e.scripts || []).filter(x => x.duration > 4).sort((a, b) => b.duration - a.duration).slice(0, 3).map(x => `${file(x.sourceURL)} ${x.sourceFunctionName || x.invoker && file(x.invoker) || x.invokerType || ''} ${Math.round(x.duration)}${x.forcedStyleAndLayoutDuration > 3 ? '（排版 ' + Math.round(x.forcedStyleAndLayoutDuration) + '）' : ''}`); LO.push({ a: e.startTime, b: e.startTime + e.duration, s }); if (LO.length > 20) LO.shift(); if (late && late.at > e.startTime - 5 && late.at - late.ms < e.startTime + e.duration && s.length) { late.e.o = s.join('、'); dirty = true; } } }).observe({ type: 'long-animation-frame' }); } catch (e) { }
  const push = e => { D.e.push(e); if (D.e.length > MAX) D.e.splice(0, D.e.length - MAX); dirty = true; return e; };
  function close() { if (spell && spell.n) { const s = spell; if (s.ms > 700) push({ t: s.t, w: s.w, k: 's', f: Math.round(s.n * 1000 / s.ms), d: r1(s.ms / 1000), x: Math.round(s.x), q: qual(), c: r1(s.c / s.n), g: r1(s.g), i: s.i == null ? undefined : r1(s.i / s.n), dc: R.load ? R.load() : undefined, b: top(s.a, s.n, 5, .4), o: top(s.tk, s.n, 3, .3), z: s.z }); } spell = null; }
  const plus = (a, b) => { for (const k in b) a[k] = (a[k] || 0) + b[k]; };
  // one frame is over: d = how long it stood on the screen, a = which part of our code took how long, c = all of it together
  function judge(t, d, a, c, tk) {
    if (med.push(d) >= 90) { md = med.sort((x, y) => x - y)[45]; med = []; } const w = where(), wall = Date.now(), z = now() - freshT < 4000 ? 1 : 0;
    let nw = ''; if (R.probe) { const p = R.probe(); if (P && p) nw = p.map((v, i) => v - P[i] > 0 ? `${['程式', '貼圖', '模型'][i]}+${v - P[i]}` : '').filter(Boolean).join(' '); P = p; }
    if (d > Math.max(30, md * 2.2)) { const e = { t: wall, w, k: 'x', x: Math.round(d), q: qual(), c: r1(c), g: r1(gpu), i: wt < 0 ? undefined : Math.round(wt), dc: R.load ? R.load() : undefined, b: top(a, 1, 4, 1.5), o: top(tk, 1, 3, 1), nw, z, n: 1, f: Math.round(1000 / md) };
      const l = late; if (l && wall - l.e.t < 1500 && l.e.w === w) { l.e.n++; if (d > l.e.x) { const n = l.e.n; Object.assign(l.e, e, { n }); l.at = t; l.ms = d; } dirty = true; } else late = { at: t, ms: d, e: push(e) };
      const o = LO.find(o => o.b > t - d && o.a < t); if (o && o.s.length && late.at === t) late.e.o = o.s.join('、'); }
    // seconds, slow spells and one line a minute (that line shows a phone that gets hot)
    if (!sec) sec = { ms: 0, n: 0, c: 0, a: {}, tk: {}, x: 0 }; sec.ms += d; sec.n++; sec.c += c; sec.x = Math.max(sec.x, d); if (wt >= 0) sec.i = (sec.i || 0) + wt; plus(sec.a, a); plus(sec.tk, tk);
    if (sec.ms < 1000) return; const s = sec; sec = null; const f = s.n * 1000 / s.ms;
    if (f < 58) { if (spell && spell.w !== w) close(); if (!spell) spell = { t: wall - s.ms, w, ms: 0, n: 0, c: 0, a: {}, tk: {}, x: 0, g: 0, z }; const p = spell; p.ms += s.ms; p.n += s.n; p.c += s.c; p.x = Math.max(p.x, s.x); p.g = gpu; if (s.i != null) p.i = (p.i || 0) + s.i; plus(p.a, s.a); plus(p.tk, s.tk); if (p.ms > 60000) close(); } else close();
    if (!mn || wall - mn.t > 60000 || mn.w !== w && wall - mn.t > 15000) { if (mn && mn.ms > 5000) { D.m.push({ t: mn.t, w: mn.w, f: Math.round(mn.n * 1000 / mn.ms), lo: Math.round(mn.lo), c: r1(mn.c / mn.n), g: r1(mn.g / Math.max(1, mn.gn)), q: mn.q, i: mn.i == null ? undefined : r1(mn.i / mn.n), dc: mn.dc, b: top(mn.a, mn.n, 3, .3) }); if (D.m.length > MIN) D.m.shift(); dirty = true; } mn = { t: wall, w, ms: 0, n: 0, c: 0, g: 0, gn: 0, lo: 999, a: {}, q: 0 }; }
    if (mn.w === w) { mn.ms += s.ms; mn.n += s.n; mn.c += s.c; if (s.i != null) mn.i = (mn.i || 0) + s.i; mn.lo = Math.min(mn.lo, f); mn.q = qual(); if (R.load) mn.dc = R.load(); if (gpu) { mn.g += gpu; mn.gn++; } plus(mn.a, s.a); }
    if (dirty && now() - saved > 20000) save(); }
  const R = window.SKREC = { where: null, probe: null, on: () => on,
    // perf.js: every tick of the shared clock starts with begin and ends with end
    begin(t) { const w = !!(window.SISET && window.SISET.fps); if (w !== on) { on = w; last = 0; if (!on) { close(); save(); } } if (!on) return; const d = t - last; if (last && d > 0 && d < 3000 && !document.hidden) { wt = wn; judge(t, d, acc, busy, T); } last = t; wn = -1; acc = {}; T = {}; cur = ''; t0 = curT = now(); busy = 0; },
    end() { if (on) { R.at(''); busy = now() - t0; } },
    // from here on the frame works on part n
    at(n) { if (!on) return ''; const t = now(), o = cur; if (cur) acc[cur] = (acc[cur] || 0) + t - curT; cur = n; curT = t; return o; },
    // work outside the frames: answers of a worker, timers
    task(n, ms) { if (on && ms > .2) T[n] = (T[n] || 0) + ms; },
    fresh() { freshT = now(); }, gpu(ms) { gpu = ms; },
    // ms this frame could not start because the graphics chip was still at work on the ones before; fresh ones start at 0 where that can be seen (perf.js)
    wait(ms) { wn = Math.max(0, wn) + ms; }, count: () => D.e.length,
    clear() { D = { v: 1, e: [], m: [] }; late = spell = null; dirty = true; save(); },
    text() { close(); const gx = e => (e.i != null ? e.i : '？') + (e.g ? '（晶片 ' + e.g + '）' : ''); const c = (/Chrome\/(\d+)/.exec(navigator.userAgent) || [])[1], L = [`新幹線島 掉格紀錄 ${new Date().toLocaleDateString('sv')} ${hhmm(Date.now())}`, `畫面 ${innerWidth}×${innerHeight}×${r1(devicePixelRatio)}｜Chrome ${c || '？'}｜記憶體 ${navigator.deviceMemory || '？'} GB｜${R.chip ? R.chip() : ''}｜畫質設定 ${window.SISET ? SISET.qual : ''}｜版本 ${[...document.scripts].map(s => file(s.src) + '?' + (s.src.split('?')[1] || '')).filter(s => /^drops/.test(s)).join('')}${R.ver ? ' ' + R.ver() : ''}`, '', '每分鐘：時間 地點 平均fps 最低 程式ms 等圖形晶片ms 畫質'];
      for (const m of D.m.slice(-25)) L.push(`${hhmm(m.t).slice(0, 5)} ${m.w} ${m.f} ${m.lo} ${m.c} ${gx(m)} ${m.q}%${m.dc ? ' ' + m.dc : ''}${m.b ? '｜' + m.b : ''}`); L.push('', '掉格：');
      const E = [...D.e].sort((a, b) => a.t - b.t).slice(-45).map(e => `${hhmm(e.t)} ${e.w}${e.z ? '（剛進來）' : ''}｜` + (e.k === 's' ? `${e.f} fps 持續 ${e.d} 秒，最慢 ${e.x}` : `卡 ${e.x} ms${e.n > 1 ? ' 等 ' + e.n + ' 次' : ''}`) + `｜畫質 ${e.q}%｜程式 ${e.c} 等圖形 ${gx(e)}${e.dc ? '｜' + e.dc : ''}${e.b ? '｜' + e.b : ''}${e.nw ? '｜新 ' + e.nw : ''}${e.o ? '｜其他 ' + e.o : ''}`);
      let n = L.join('\n').length, k = E.length; while (k > 0 && n + E[k - 1].length < 7600) n += E[--k].length + 1; return L.concat(E.slice(k)).join('\n') || ''; } };
})();
