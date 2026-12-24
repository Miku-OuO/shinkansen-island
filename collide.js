// 列車碰撞：判定哪些列車撞在一起，撞了就讓兩班車停住，3D 畫面（three3d.js）再播碰撞效果。
// 照時刻表跑的列車本來就不會相撞，所以只檢查「不照時刻表跑」的列車：暴走列車、被駕駛模式或調度員模式接手的列車。
//
// 給駕駛模式、調度員模式用的介面（window.SKCOL）：
//   被 SKDRV（drive.js：駕駛模式，之後的調度員模式）接手的列車會自動被檢查碰撞，撞了會 halt('collision')。
//   SKCOL.control(tr, fn)   另一種接手方式：fn(p) 收到時刻表位置 p，回傳要用的位置（至少 km、kmh、ll），回傳放手的函式。
//   SKCOL.release(tr)       放手，回到時刻表。
//   SKCOL.on('near', cb)    快相撞：cb({a, b, gap 公尺, ttc 秒, closing km/h})，同一對車每 2 秒最多一次。
//   SKCOL.on('crash', cb)   撞了：cb({id, a, b, ll, closing, hitA, hitB})，hitA/hitB 是 'front' 或 'back'。
//   SKCOL.on('clear', cb)   殘局收拾好：cb({id})。
//   SKCOL.crashOf(tr)       這班車撞了沒（回傳碰撞紀錄或 null）。
//   SKCOL.occ(tr, p)        這班車占用的軌道：{k 路線, lo, hi 路線公里, dir 行進方向 ±1, trk 軌道代號}。
//   SKCOL.summon(tr, kind)  叫一班暴走列車來撞 tr：kind 'head' 正面、'rear' 追撞。
//   SKCOL.clear(id)         清除碰撞（不給 id 就全部）。
(() => {
  const SK = window.SK; if (!SK) return;
  const CL = 25, KEEP = 30000; // car length (m); a wreck stays this long (ms) before it is put back on the timetable
  const nCars = tr => { const s = tr.ser, n = tr.st.map(x => x[0]); if (s === 'N700S' || s === 'N700A') return n.includes('東京') || n.includes('名古屋') || n.includes('品川') ? 16 : 8; if (s === 'N700K' || s === '500') return 8; if (s === 'N700KM' || s === '800') return 6; if (s === 'E5' || s === 'H5' || s === 'E2') return 10; if (s === 'E6' || s === 'E8' || s === 'E3') return 7; return 12; };
  const lenKm = tr => nCars(tr) * CL / 1000;
  const ctl = new Map(), frozen = new Map(), rogues = [], crashes = [], hooks = { near: [], crash: [], clear: [] }, nearAt = new Map();
  let seq = 0;
  const emit = (t, o) => { for (const f of hooks[t]) { try { f(o); } catch (e) { console.warn(e); } } };
  const R2 = Math.PI / 180;
  const hav = (a, b) => { const x = Math.sin((b[1] - a[1]) * R2 / 2) ** 2 + Math.cos(a[1] * R2) * Math.cos(b[1] * R2) * Math.sin((b[0] - a[0]) * R2 / 2) ** 2; return 12742 * Math.asin(Math.sqrt(x)); };
  function idx(P, kmv) { let lo = 0, hi = P.km.length - 1; kmv = Math.max(P.km[0], Math.min(P.km[hi], kmv)); while (lo < hi - 1) { const m = (lo + hi) >> 1; if (P.km[m] <= kmv) lo = m; else hi = m; } return [lo, hi, (kmv - P.km[lo]) / ((P.km[hi] - P.km[lo]) || 1)]; }
  function llAt(P, kmv) { const [lo, hi, u] = idx(P, kmv), A = P.pts[lo], B = P.pts[hi]; return [A[1] + (B[1] - A[1]) * u, A[0] + (B[0] - A[0]) * u]; }
  function lkAt(P, kmv) { const [lo, hi, u] = idx(P, kmv), a = P.lk[lo], b = P.lk[hi]; if (a && b && a[0] === b[0]) return [a[0], a[1] + (b[1] - a[1]) * u]; return a || b || null; }

  // track occupancy on a line: which line, the line-km span, which way the train runs and which of the two tracks it is on
  function occ(tr, p) {
    if (!p) return null; const P = p.dead ? p.path : tr.path; if (!P || !P.lk) return null;
    // a coupled half sits in front of or behind the timetable point, nose to nose with its partner (same as the 3D view)
    const pr = !p.dead && SK.pairNow ? SK.pairNow(tr, p) : null, sh = pr ? (pr.lead ? 1 : -1) * (lenKm(pr.mate) + .0004) / 2 : 0;
    const c = (p.dead ? p.dk : p.km) + sh, L = lenKm(tr), m = lkAt(P, c); if (!m) return null;
    const a = lkAt(P, c + .05), b = lkAt(P, c - .05); let dir = 1; if (a && b && a[0] === b[0] && a[1] !== b[1]) dir = a[1] > b[1] ? 1 : -1;
    const tdir = tr.trkDir || dir; // a runaway train coming head-on sits on the other train's track
    const dv = p.drv && window.SKDRV ? SKDRV.get(tr) : null, mv = dv && dv.dir < 0 ? -1 : 1;
    return { k: m[0], lo: m[1] - L / 2, hi: m[1] + L / 2, c: m[1], dir, trk: m[0] + (tdir > 0 ? '+' : '-'), v: (p.kmh || 0) * dir * mv };
  }

  // coupled pairs (E5+E6 and the like) run as one train and must not crash into each other
  const MINI = ['E6', 'E8', 'E3'], BIG = ['E5', 'H5', 'E2'];
  const coupled = (a, b) => SK.mateOf ? SK.mateOf(a) === b : ((MINI.includes(a.ser) && BIG.includes(b.ser)) || (MINI.includes(b.ser) && BIG.includes(a.ser))) && Math.abs(a.t0 - b.t0) < 90; // same stops at the same times

  // the position every caller sees: a wreck stays put, a train someone drives goes where they drive it
  function pos(tr, p) {
    const f = frozen.get(tr); if (f) return f;
    if (tr.rogue) return roguePos(tr);
    const c = ctl.get(tr); if (c) { try { const q = c(p); if (q) return q; } catch (e) { console.warn(e); } }
    return p;
  }

  // ---------- runaway trains ----------
  const SERS = ['N700S', 'N700A', '500', '800', 'E5', 'E7', 'E2', 'E6', 'H5', 'N700K'];
  function reversed(P) { const n = P.km.length, L0 = P.km[0], L1 = P.km[n - 1], r = i => n - 1 - i;
    const Q = { pts: [], km: [], lk: [], skm: [], ev: [], mv: [] }; for (let i = 0; i < n; i++) { Q.pts.push(P.pts[r(i)]); Q.km.push(L0 + L1 - P.km[r(i)]); Q.lk.push(P.lk[r(i)]); }
    if (P.z) Q.z = Array.from(P.z).reverse(); Q.skm = (P.skm || []).map(k => L0 + L1 - k).reverse(); return Q; }
  function roguePos(R) { const g = R.rg, now = performance.now(), P = R.path, end = P.km[P.km.length - 1] - lenKm(R) / 2 - .01;
    let km = g.km0 + g.v / 3600 * (now - g.t0) / 1000; if (km > end) km = end; return { ll: llAt(P, km), km, kmh: km >= end ? 0 : g.v, stop: null, ni: null, rogue: 1 }; }
  function summon(tr, kind) {
    if (!tr) return { ok: false, why: '先選一班列車' };
    if (frozen.has(tr)) return { ok: false, why: '這班車已經發生碰撞' };
    if (rogues.some(r => r.rg.target === tr)) return { ok: false, why: '暴走列車已經在路上了' };
    const p = SK.posOf(tr); if (!p || p.dead) return { ok: false, why: '這班車現在不在正線上' };
    if (!tr.path) SK.build(tr); const P = tr.path, L0 = P.km[0], L1 = P.km[P.km.length - 1], len = lenKm(tr), tv = Math.max(0, p.kmh || 0);
    const ser = SERS[Math.floor(Math.random() * SERS.length)], R = Object.assign({}, tr, { ser, kana: '暴走列車', no: '???', c: '#ff2a2a', rogue: true, t0: -1e6, t1: -1e6, pre: null, post: null, latAs: tr });
    const rl = lenKm(R), want = s => Math.max(.7, Math.min(3, s / 3600 * 13)); // about 13 s until impact
    const tryHead = () => { const v = 270, km = p.km + len / 2 + want(v + tv) + rl / 2; if (km + rl / 2 > L1 - .02 || (P.sw && !p.tw && km > P.sw.km)) return false; // not through a switchback the train has yet to turn round in
      R.path = reversed(P); R.mirror = true; R.trkDir = -1; R.rg = { target: tr, kind: 'head', v, km0: L0 + L1 - km, t0: performance.now() }; return true; };
    const tryRear = () => { const v = Math.max(tv + 200, 300), km = p.km - len / 2 - want(v - tv) - rl / 2; if (km - rl / 2 < L0 + .02 || (P.sw && p.tw && km < P.sw.km)) return false;
      R.path = P; R.mirror = false; R.rg = { target: tr, kind: 'rear', v, km0: km, t0: performance.now() }; return true; };
    const ok = kind === 'rear' ? (tryRear() || tryHead()) : (tryHead() || tryRear());
    if (!ok) return { ok: false, why: '這裡太靠近終點，沒有空間讓暴走列車開進來' };
    // a head-on runaway sits on the target's track: give it the target's direction so the check puts them on one track
    if (R.mirror) { const o = occ(tr, p); R.trkDir = o ? o.dir : 1; }
    rogues.push(R); return { ok: true, kind: R.rg.kind, tr: R };
  }
  function dropRogue(R) { const i = rogues.indexOf(R); if (i >= 0) rogues.splice(i, 1); }

  // ---------- the check ----------
  function crash(A, pa, oa, B, pb, ob) {
    const id = ++seq, aLow = oa.c < ob.c, closing = Math.round(Math.abs(oa.v - ob.v));
    // the back that leads (after the switchback at Omagari) is still the back of the set: the front and back here are the ends the train runs with
    const hitA = (aLow ? oa.dir > 0 : oa.dir < 0) ? 'front' : 'back', hitB = (aLow ? ob.dir < 0 : ob.dir > 0) ? 'front' : 'back';
    const rec = { id, a: A, b: B, t: performance.now(), ll: [(pa.ll[0] + pb.ll[0]) / 2, (pa.ll[1] + pb.ll[1]) / 2], closing: Math.max(closing, 40), hitA, hitB, line: oa.k };
    crashes.push(rec); for (const t of [A, B]) { const c = window.SKDRV && SKDRV.get(t); if (c && c.halt) try { c.halt('collision'); } catch (e) { } }
    frozen.set(A, Object.assign({}, pa, { kmh: 0, crash: rec })); frozen.set(B, Object.assign({}, pb, { kmh: 0, crash: rec })); stopMates(rec, [A, B], 'collision');
    emit('crash', rec); setTimeout(() => clear(id, true), KEEP);
  }
  // coupled sets (はやぶさ+こまち and the like) are one train: when one half is hit or derails, the other half stops on the spot with it,
  // instead of running on through the wreck on its own timetable
  function stopMates(rec, hit, why) { rec.mates = [];
    for (const t of hit) { if (!t || t.rogue) continue; const p = frozen.get(t); for (const r of SK.running()) { const m = r.tr; if (m === t || frozen.has(m) || !coupled(t, m)) continue;
        const pm = SK.posOf(m); if (!pm || !pm.ll || Math.abs(pm.ll[0] - p.ll[0]) + Math.abs(pm.ll[1] - p.ll[1]) > .01) continue;
        const c = window.SKDRV && SKDRV.get(m); if (c && c.halt) try { c.halt(why); } catch (e) { }
        frozen.set(m, Object.assign({}, pm, { kmh: 0, crash: rec })); rec.mates.push(m); } } }
  // a train going round a curve too fast leaves the rails by itself (curve.js decides when); it shows like a crash with one train
  function derail(A, o) {
    if (frozen.has(A)) return null; const pa = SK.posOf(A); if (!pa || !pa.ll) return null;
    const id = ++seq, rec = { id, a: A, b: null, derail: true, t: performance.now(), ll: pa.ll.slice(), closing: Math.max(40, o.kmh || 0), kmh: o.kmh, lim: o.lim, R: o.R, side: o.out || 1, hitA: 'front', hitB: 'front', line: (occ(A, pa) || {}).k };
    crashes.push(rec); const c = window.SKDRV && SKDRV.get(A); if (c && c.halt) try { c.halt('derail'); } catch (e) { }
    frozen.set(A, Object.assign({}, pa, { kmh: 0, crash: rec })); stopMates(rec, [A], 'derail'); emit('crash', rec); setTimeout(() => clear(id, true), KEEP); return rec;
  }
  function clear(id, auto) {
    for (let i = crashes.length - 1; i >= 0; i--) { const c = crashes[i]; if (id != null && c.id !== id) continue; crashes.splice(i, 1);
      for (const t of [c.a, c.b, ...(c.mates || [])]) { if (!t) continue; frozen.delete(t); if (t.rogue) dropRogue(t); } emit('clear', { id: c.id, auto: !!auto }); }
  }
  function check() {
    // runaways that reached the end of their run without hitting anything just go away
    for (const R of rogues.slice()) { if (frozen.has(R)) continue; const p = roguePos(R); if (p.kmh === 0 || performance.now() - R.rg.t0 > 90000) dropRogue(R); }
    const drv = window.SKDRV ? SKDRV.all() : []; for (const c of drv) if (frozen.has(c.tr)) { c.v = 0; c.a = 0; }
    const free = [...new Set([...rogues, ...ctl.keys(), ...drv.map(c => c.tr)])].filter(t => !frozen.has(t)); if (!free.length) return;
    const isFree = t => t.rogue || ctl.has(t) || (window.SKDRV && SKDRV.get(t));
    const all = SK.running(); const done = new Set();
    for (const A of free) { if (frozen.has(A)) continue; const pa = SK.posOf(A), oa = occ(A, pa); if (!oa) continue;
      const cand = [...free.filter(t => t !== A).map(t => ({ tr: t })), ...all.filter(r => !isFree(r.tr))];
      for (const r of cand) { const B = r.tr; if (B === A || done.has(B) || coupled(A, B)) continue;
        if (r.p && r.p.ll && Math.abs(r.p.ll[0] - pa.ll[0]) + Math.abs(r.p.ll[1] - pa.ll[1]) > .08) continue; // far away (about 8 km)
        const pb = SK.posOf(B), ob = occ(B, pb); if (!ob || ob.trk !== oa.trk) continue;
        const aimed = (A.rg && A.rg.target === B) || (B.rg && B.rg.target === A); if (!aimed && (pa.stop || pb.stop || pa.wait || pb.wait || pb.dead || pa.dead)) continue;
        if (oa.hi >= ob.lo && ob.hi >= oa.lo) { if (frozen.has(B)) { const c = frozen.get(B).crash; frozen.set(A, Object.assign({}, pa, { kmh: 0, crash: c })); emit('crash', Object.assign({}, c, { pile: A })); } else crash(A, pa, oa, B, pb, ob); done.add(A); done.add(B); break; }
        const aLow = oa.c < ob.c, gap = (aLow ? ob.lo - oa.hi : oa.lo - ob.hi) * 1000, cl = aLow ? oa.v - ob.v : ob.v - oa.v;
        if (cl > 5 && gap < 4000) { const ttc = gap / (cl / 3.6); if (ttc < 20) { const kk = (A.id || A.no) + '|' + (B.id || B.no) + '|' + A.kana; const last = nearAt.get(kk) || 0;
            if (performance.now() - last > 2000) { nearAt.set(kk, performance.now()); emit('near', { a: A, b: B, gap: Math.round(gap), ttc: Math.round(ttc * 10) / 10, closing: Math.round(cl) }); } } } }
      done.add(A); }
  }
  { const b = SK.posOf, ba = SK.posAt; SK.posOf = tr => frozen.get(tr) || b(tr); if (ba) SK.posAt = (tr, t) => frozen.get(tr) || ba(tr, t); }
  setInterval(check, 50);
  // on the 2D map a crash or a near miss shows as a toast (the 3D view has its own banner)
  hooks.crash.push(c => { const t = window.toast || (SK && SK.toast); if (window.__3don || !t || c.pile) return;
    if (c.derail) t(`${c.a.kana} ${c.a.no}號 在彎道出軌了`, `時速 ${c.kmh} km/h，彎道限速 ${c.lim} km/h。約 30 秒後回到時刻表`); else t('列車相撞了', '約 30 秒後回到時刻表'); });
  hooks.clear.push(c => { if (c.auto && !window.__3don && window.toast) toast('列車已回到時刻表'); });

  // ---------- 2D map: a fire glow where trains crashed, a red ring around runaways ----------
  function draw2d(cx, P, t, rz) {
    for (const R of rogues) { if (frozen.has(R)) continue; const p = roguePos(R), [x, y] = P(p.ll[0], p.ll[1]); cx.strokeStyle = '#ff2a2a'; cx.lineWidth = 2; cx.globalAlpha = .5 + .5 * Math.sin(t / 90); cx.beginPath(); cx.arc(x, y, (8 + 3 * Math.sin(t / 120)) * (rz || 1), 0, 7); cx.stroke(); cx.globalAlpha = 1; }
    for (const c of crashes) { if (c.derail) { // a derailment: a grey dust cloud, no burst
        const [x, y] = P(c.ll[0], c.ll[1]), age = (performance.now() - c.t) / 1000, s = Math.min(22, 6 + age * 30) * Math.min(1.4, rz || 1); cx.save(); cx.globalAlpha = .55; cx.fillStyle = '#8d8a80';
        for (let i = 0; i < 5; i++) { const a = i / 5 * Math.PI * 2 + t / 900; cx.beginPath(); cx.arc(x + Math.cos(a) * s * .45, y + Math.sin(a) * s * .45, s * .55, 0, 7); cx.fill(); }
        cx.globalAlpha = 1; cx.strokeStyle = '#d11'; cx.lineWidth = 2; cx.beginPath(); cx.arc(x, y, s, 0, 7); cx.stroke(); cx.restore(); continue; }
      drawFire(cx, P(c.ll[0], c.ll[1]), t, Math.min(1.5, rz || 1), (performance.now() - c.t) / 1000); }
  }
  // the crash on the map: a flash and two shock rings at the moment of impact, then flames, a smoke plume and a slow red pulse until it is cleared
  function drawFire(cx, [x, y], t, k, age) { cx.save();
    if (age < 2.4) for (const d of [0, .35]) { const u = (age - d) / 1.8; if (u <= 0 || u >= 1) continue; cx.globalAlpha = 1 - u; cx.strokeStyle = d ? '#ffb347' : '#ffffff'; cx.lineWidth = 5 * (1 - u) + 1; cx.beginPath(); cx.arc(x, y, 90 * k * Math.sqrt(u), 0, 7); cx.stroke(); }
    if (age < .5) { cx.globalAlpha = 1 - age / .5; cx.fillStyle = '#fff3d0'; cx.beginPath(); cx.arc(x, y, 34 * k, 0, 7); cx.fill(); }
    for (let i = 0; i < 9; i++) { const u = (t / 3600 + i / 9) % 1; if (u * 3.6 > age) continue; const r = (5 + 15 * u) * k; cx.globalAlpha = .6 * (1 - u) * Math.min(1, u * 6); cx.fillStyle = i % 2 ? '#8a857f' : '#b0aaa2'; cx.beginPath(); cx.arc(x + (26 * u * u + Math.sin(i * 2.4) * 3) * k, y - (8 + 58 * u) * k, r, 0, 7); cx.fill(); } // smoke drifting up
    cx.globalAlpha = 1; const f = .85 + .15 * Math.sin(t / 70) * Math.sin(t / 113), R = 30 * k, g = cx.createRadialGradient(x, y, 0, x, y, R); g.addColorStop(0, `rgba(255,238,190,${.95 * f})`); g.addColorStop(.3, `rgba(255,140,40,${.85 * f})`); g.addColorStop(1, 'rgba(200,40,0,0)'); cx.fillStyle = g; cx.beginPath(); cx.arc(x, y, R, 0, 7); cx.fill();
    const flame = (h, w, col) => { cx.fillStyle = col; cx.beginPath(); cx.moveTo(x, y - h); cx.bezierCurveTo(x + w * .35, y - h * .5, x + w, y - h * .25, x + w * .75, y + w * .45); cx.quadraticCurveTo(x, y + w * 1.05, x - w * .75, y + w * .45); cx.bezierCurveTo(x - w, y - h * .2, x - w * .15, y - h * .4, x, y - h); cx.fill(); };
    const j = 1 + .12 * Math.sin(t / 90), j2 = 1 + .15 * Math.sin(t / 63 + 1); flame(20 * k * j, 10 * k, '#e8431a'); flame(14 * k * j2, 7 * k, '#ff9d2e'); flame(8 * k * j, 4 * k, '#fff0b0');
    const u = (t / 1500) % 1; cx.globalAlpha = .8 * (1 - u); cx.strokeStyle = '#ff3a22'; cx.lineWidth = 2.5; cx.beginPath(); cx.arc(x, y, (16 + 26 * u) * k, 0, 7); cx.stroke(); cx.restore(); }

  const line = () => ''; // kept for callers; the crash banner shows no extra line

  window.SKCOL = {
    control(tr, fn) { ctl.set(tr, fn); return () => ctl.delete(tr); }, release(tr) { ctl.delete(tr); },
    on(t, cb) { (hooks[t] = hooks[t] || []).push(cb); return () => { const a = hooks[t], i = a.indexOf(cb); if (i >= 0) a.splice(i, 1); }; },
    crashOf: tr => (frozen.get(tr) || {}).crash || null, occ, pos, summon, clear, derail, draw2d, line, lenKm,
    extra: () => rogues.map(tr => ({ tr, p: pos(tr) })), get crashes() { return crashes; }, get rogues() { return rogues; }, KEEP,
  };
})();
