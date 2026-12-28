// 流暢度：所有動畫共用的時鐘、依手機快慢自動調整畫質、畫面更新率（fps）顯示
// 沒有任何 fps 上限：螢幕多快就畫多快。
(() => {
  const doc = document, now = () => performance.now();
  // ---------- one clock for every animation ----------
  // Chrome on Android (since about version 145) lets a page draw only every second screen refresh on screens of 120 Hz and up, except while a
  // finger is moving. A worker's own requestAnimationFrame is not slowed down, and a canvas handed over with transferControlToOffscreen reaches
  // the screen without waiting for the page. So when the worker is seen to tick clearly faster than the page, the 3D view runs on its ticks.
  let Q = [], id = 0, raf = 0, tickT = -1e9, lastT = 0, W = null, fast = false, tested = 0, hits = 0, touch = 0; const nd = [], rd = []; let wt = 0;
  let own = 0, idle = 0, bz = 0; // what a picture cost: own = ms of our own code, idle = ms the page stood ready but the graphics chip was still busy with the pictures before
  const run = t => { const t1 = now(); bz = 0; try { run_(t); } finally { own += now() - t1; } };
  const run_ = t => { if (t <= lastT) t = lastT + .01; lastT = t; const q = Q, R = window.SKREC; Q = []; if (R) R.begin(t); for (const [, f] of q) try { f(t); } catch (e) { setTimeout(() => { throw e; }); } if (R) R.end(); };
  const useW = () => fast && C.off && !!window.__3don && !doc.hidden;
  function nat(t) { raf = 0; if (wt) { nd.push(t - wt); if (nd.length > 24) nd.shift(); } wt = t; if (!(useW() && now() - tickT < 120)) { const a = now(); run(t); rd.push(now() - a); if (rd.length > 24) rd.shift(); } post(); if (Q.length && !raf) raf = requestAnimationFrame(nat); }
  let sent = null; const post = () => { const on = useW(); if (W && on !== sent) { sent = on; W.postMessage({ on }); } };
  window.SKRAF = f => { Q.push([++id, f]); if (!raf) raf = requestAnimationFrame(nat); return id; };
  window.SKCAF = i => { Q = Q.filter(q => q[0] !== i); };
  const p20 = a => [...a].sort((x, y) => x - y)[Math.floor(a.length * .2)];
  const C = window.SKCLK = { off: false, busy: null, fast: () => fast,
    // whether the 3D canvas should be handed over when it is made: once it is known to help, or while still unknown on the browsers that do this
    want: () => fast || (W && !tested && /Android/.test(navigator.userAgent) && +(/Chrome\/(\d+)/.exec(navigator.userAgent) || [])[1] >= 145 && !/; wv\)/.test(navigator.userAgent)) };
  const SRC = `let on=0,smp=1,busy=0,A=[],go=0;const O=performance.timeOrigin,f=t=>{go=0;if(smp){A.push(t);if(A.length>24){const d=A.slice(1).map((v,i)=>v-A[i]).sort((a,b)=>a-b);postMessage({p:d[4]});A=[]}}if(on&&!busy){busy=1;postMessage({t:O+t})}k()},k=()=>{if((on||smp)&&!go){go=1;requestAnimationFrame(f)}};
onmessage=e=>{const m=e.data;if(m.ok)busy=0;if('on' in m){on=m.on;busy=0}if('smp' in m){smp=m.smp;A=[]}k()};k()`;
  function startW() { try { if (W || !navigator.maxTouchPoints || !HTMLCanvasElement.prototype.transferControlToOffscreen || !window.Worker) return;
      W = new Worker(URL.createObjectURL(new Blob([SRC], { type: 'text/javascript' }))); W.onerror = () => { W = null; fast = false; };
      W.onmessage = e => { const m = e.data; if (m.p) { // both clocks measured over the same moments, with no finger on the screen
          if (touch || doc.hidden || nd.length < 24) return; const n = p20(nd); if (n > 9.5 && m.p * 1.35 < n && p20(rd) < m.p * .6) { /* and not simply a page that is busy */ if (++hits >= 2) { fast = true; tested = 9; } } else { hits = 0; tested++; } if (tested > 5) W && W.postMessage({ smp: 0 }); return; }
        const w = W; try { if (useW()) { const t = tickT = now(); if (bz) { const w = Math.min(50, t - bz); idle += w; if (window.SKREC) SKREC.wait(w); } if (C.busy && C.busy()) bz = t; else if (window.SKREC) SKREC.wait(0); if (bz !== t) run(m.t - performance.timeOrigin); } } finally { w && w.postMessage({ ok: 1 }); } };
    } catch (e) { W = null; } }
  addEventListener('pointerdown', () => { touch++; }, true); for (const k of ['pointerup', 'pointercancel']) addEventListener(k, () => { touch = Math.max(0, touch - 1); nd.length = 0; }, true);
  setTimeout(startW, 1200);

  // ---------- picture quality that follows the phone ----------
  // s: sharpness of the outside world (share of the full number of pixels each way; the cab, the instruments and all text stay sharp),
  // sh: size of the sun's shadow picture, smp: edge smoothing, lod: how far away trees and train undersides keep all their detail
  // pr: on the lowest step the whole 3D picture, the inside of the car included, has fewer pixels too: in a full car the inside is the greater part of the work
  const L = [{ s: .62, pr: .8, sh: 1024, smp: 2, lod: .5 }, { s: .62, sh: 1024, smp: 2, lod: .65 }, { s: .72, sh: 1024, smp: 2, lod: .7 }, { s: .8, sh: 1536, smp: 2, lod: .8 }, { s: .87, sh: 2048, smp: 4, lod: 1 }, { s: 1, sh: 2048, smp: 4, lod: 1 }], TOP = L.length - 1, FIX = { high: TOP, mid: 3, low: 0 };
  const st = { lv: TOP, sum: [], t0: 0, bad: 0, good: 0, need: 8, upAt: -1e9, hold: 0, wait: 60000, ev: false, from: null, futile: 0, quick: false };
  try { const v = localStorage.getItem('si_q3'); /* a new name since 12-27: the older rule could leave a phone on the lowest step for half an hour, so everybody starts from the top once */ if (v !== null && L[+v]) st.lv = +v; else if ((navigator.deviceMemory && navigator.deviceMemory <= 4) || (navigator.hardwareConcurrency && navigator.hardwareConcurrency <= 4)) st.lv = 3; } catch (e) { }
  const pick = () => { const q = window.SISET && window.SISET.qual; return q in FIX ? FIX[q] : -1; };
  const level = () => { const f = pick(); return f >= 0 ? f : st.lv; };
  const setLv = v => { v = Math.max(0, Math.min(TOP, v)); if (v === st.lv) return; st.lv = v; try { localStorage.setItem('si_q3', v); } catch (e) { } };
  // One second at a time. Fewer pixels help only when the graphics chip is what the picture waits for, so only then does it step down, after two such seconds.
  // It climbs again as soon as the chip has time to spare (nothing waited for it for a few seconds), and a little later on phones where that can't be seen. A step up that was
  // too much makes it wait longer before the next try, two minutes at most.
  // mean: ms a picture; own, wait: ms of it that our code took and that went by waiting for the chip (wait < 0: not known on this phone)
  function judge(mean, t, own = 0, wait = -1) { const lim = st.quick ? 15.3 : 17.9; // on a fast screen keep a margin above 60
    if (mean > lim) { st.good = 0; if (wait >= 0 ? wait < mean * .15 : own > mean * .6) { st.bad = 0; return; } st.bad++; if (t < st.hold) return; if (st.bad >= 2 || mean > 30) { st.bad = 0;
        if (st.ev) { st.ev = false; if (mean > st.from.mean * .95) { if (++st.futile >= 2 && !st.lv) { /* only after the last step too: inside a car that one does the most */ setLv(st.from.lv); st.hold = t + st.wait; st.wait = Math.min(600000, st.wait * 2); st.from = null; st.futile = 0; return; } } else { st.futile = 0; st.from.mean = mean; } } // a softer picture didn't help (say, battery saver holds the screen at 30): give the sharp one back
        const back = t - st.upAt < 15000; if (back) st.need = Math.min(120, st.need * 2); if (st.lv > 0) { if (!st.from) st.from = { mean, lv: st.lv }; st.ev = true; setLv(st.lv - (mean > 30 && !back ? 2 : 1)); } } }
    else { st.bad = 0; st.from = null; st.ev = false; st.futile = 0; st.good += wait >= 0 && wait < .8 && mean < lim * .8 ? 2 : 1; if (st.lv < TOP && st.good >= st.need) { st.good = 0; st.upAt = t; setLv(st.lv + 1); } else if (st.lv === TOP && st.good > 60) st.need = 8; } }
  let fT = 0, skip = 0, wm = 0; const F = []; let mq = 0; // mq: how clearly the light 2D map has shown that the screen refreshes faster than 60 times a second
  // called once for every picture drawn; d3 = it was the 3D view
  window.SKPERF = { q: () => L[level()], level, judge, st, levels: L, TOP,
    fresh: () => { skip = now() + 2500; if (window.SKREC) SKREC.fresh(); }, // just opened: loading, not a sign of a slow phone
    drawn(t, d3) { const d = t - fT; fT = t; if (d <= 0 || d > 1000) { st.sum.length = 0; st.t0 = t; F.length = 0; return; } F.push([t, d]); while (F.length && t - F[0][0] > 1000) F.shift();
      if (!d3 && !st.quick && !doc.hidden) { mq = Math.max(0, mq + (d < 14 ? 1 : -2)); if (mq > 60) st.quick = true; }
      if (d3 && !doc.hidden && t > skip) { if (useW() && now() - tickT < 120) wm++; st.sum.push(d); if (t - st.t0 >= 1000) { const a = st.sum.sort((x, y) => x - y), n = Math.max(1, Math.floor(a.length * .85)); let s = 0; for (let i = 0; i < n; i++) s += a[i]; if (a.length > 8 && a[Math.floor(a.length * .1)] < 12) st.quick = true; if (pick() < 0 && a.length > 5) judge(s / n, t, own / a.length, wm > a.length * .8 ? idle / a.length : -1); st.sum = []; st.t0 = t; own = idle = wm = 0; } } else { st.sum.length = 0; st.t0 = t; own = idle = wm = 0; }
      meter(t, d3); } };

  // ---------- fps display (off unless switched on in the settings) ----------
  let box = null, mT = 0; function meter(t, d3) { const on = !!(window.SISET && window.SISET.fps); if (!on) { if (box) box.hidden = true; return; }
    if (!box) { const c = doc.createElement('style'); c.textContent = '#fps{position:fixed;left:8px;top:var(--fpt,62px);z-index:25;pointer-events:none;height:15px;padding:0 7px;border-radius:8px;background:#0b1728b8;color:#dbe6f2;font:600 10.5px/15px system-ui,sans-serif;white-space:nowrap;font-variant-numeric:tabular-nums}#fps[hidden]{display:none}#fps b{font-size:11.5px;font-weight:800;color:#fff}#fps i{font-style:normal}#fps span{margin-left:7px}'; doc.head.appendChild(c);
      box = doc.createElement('div'); box.id = 'fps'; box.innerHTML = '<b></b> fps<span>最慢一格</span> <i></i> ms<em class="q" style="font-style:normal"><span>畫質</span> <i></i>%</em>'; doc.body.appendChild(box); }
    // one small line: in the 3D view it has a row of its own right under the top bar (layTop in three3d.js moves everything below down by that row),
    // on the map it sits under the name and the clock
    if (box.hidden || box.d3 !== d3) { box.hidden = false; box.d3 = d3; mT = 0; box.style.zIndex = d3 ? '' : 1; if (d3) box.style.top = ''; } // on the map an open card goes over it
    if (t - mT < 500 || F.length < 2) return; mT = t; if (!d3) { const q = doc.querySelector('.top'); box.style.top = (q ? Math.round(q.getBoundingClientRect().bottom) + 5 : 90) + 'px'; }
    const T = F[F.length - 1][0] - F[0][0] + F[0][1]; let mx = 0; for (const f of F) mx = Math.max(mx, f[1]);
    box.querySelector('b').textContent = Math.round(F.length / T * 1000); const I = box.querySelectorAll('i'); I[0].textContent = Math.round(mx); I[1].textContent = Math.round(L[level()].s * (L[level()].pr || 1) * 100); box.querySelector('.q').hidden = !d3; }
})();
