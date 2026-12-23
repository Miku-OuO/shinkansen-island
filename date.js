// The date and time dialog, and 看雪景: one tap to a window seat in snow country, whatever the season is today.
(() => {
  const css = document.createElement('style');
  css.textContent = `#dt{position:fixed;inset:0;z-index:55;display:none;align-items:center;justify-content:center;background:#0008;padding:12px}#dt.on{display:flex}
#dt .card{display:block;width:min(420px,100%);max-height:100%;overflow:auto}#dt .r{display:flex;gap:6px;margin:8px 0}#dt input{height:44px;border-radius:10px;border:1px solid #0003;padding:0 8px;font:inherit;font-size:16px;background:#fff;color:#1c2230;color-scheme:light}
#dt .d{flex:1 1 58%}#dt .t{flex:1 1 42%}#dt .tpb{height:44px}#dt .tpb small{display:block;font-size:11px;font-weight:500;color:#5d6475;line-height:1.1}#dt .go{flex:2}#dt .go3d{height:46px}
.snb{background:linear-gradient(180deg,#f7fbff,#cfe3f6)!important;color:#17324f!important;border:1px solid #9dbcd8!important;font-weight:800}#dt .snb{margin-top:8px;width:100%;height:56px;border-radius:12px;font-size:17px;line-height:1.2}#dt .snb small{display:block;font-size:12px;font-weight:500}
#dt p{font-size:12px;opacity:.75;margin:8px 0 0;line-height:1.5}
#sgo{position:fixed;inset:0;z-index:70;display:none;align-items:center;justify-content:center;flex-direction:column;gap:10px;background:linear-gradient(180deg,#aebccc,#e9eef3 60%,#f7f9fb);color:#1d3148;font-weight:800;font-size:19px;text-align:center;padding:20px;opacity:1;transition:opacity .8s}#sgo.on{display:flex}#sgo.out{opacity:0;pointer-events:none}#sgo small{font-weight:500;font-size:14px;color:#43566b}`;
  document.head.appendChild(css);
  const el = document.createElement('div'); el.id = 'dt'; el.innerHTML = `<div class="card" role="dialog" aria-modal="true" aria-label="日期和時間"><div class="in"><h2>日期和時間<button class="x" aria-label="關閉">×</button></h2>
    <button class="snb">看雪景<small>坐到雪國的窗邊，一年四季都看得到</small></button>
    <div class="r"><input type="date" class="d" aria-label="日期"><input type="time" class="t" aria-label="時間"></div>
    <div class="r"><button class="tpb" data-md="04-20">春<small>4/20</small></button><button class="tpb" data-md="08-01">夏<small>8/1</small></button><button class="tpb" data-md="11-08">秋<small>11/8</small></button><button class="tpb" data-md="02-10">冬<small>2/10</small></button></div>
    <div class="r"><button data-dh="-3600" class="tpb">−1 小時</button><button data-dh="-600" class="tpb">−10 分</button><button data-dh="600" class="tpb">+10 分</button><button data-dh="3600" class="tpb">+1 小時</button></div>
    <div class="r"><button class="tpb nw">回到現在</button><button class="go3d go">跳到這個時間</button></div>
    <p>季節、日出日落和積雪會跟著日期變。今天以外的日期沒有即時天氣，用的是同一天的過去紀錄；積雪依氣象廳 1991–2020 年平均。平日、週六、週日／假日各用對應的時刻表。</p></div></div>`;
  document.body.appendChild(el);
  const sg = document.createElement('div'); sg.id = 'sgo'; sg.innerHTML = '<span></span><small></small>'; document.body.appendChild(sg);
  const q = s => el.querySelector(s), D = q('.d'), T = q('.t'), two = n => String(n).padStart(2, '0'), hm = s => two(Math.floor(s / 3600)) + ':' + two(Math.floor(s / 60) % 60), fill = () => { D.value = SK.ds(); T.value = hm(SK.simSec()); };
  let back = null; const open = () => { back = document.activeElement; fill(); el.classList.add('on'); }, close = () => { el.classList.remove('on'); back && back.focus && back.focus(); };
  // the date with this month and day nearest to today that still lies ahead (or is today)
  const nextMD = md => { const t = new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 10), y = +t.slice(0, 4), a = y + '-' + md; return a >= t ? a : (y + 1) + '-' + md; };
  const go = ds => { const [h, m] = (T.value || '12:00').split(':').map(Number); if (ds) SK.setTime(ds, h * 3600 + m * 60); };
  el.onclick = e => { if (e.target === el) { close(); return; } const b = e.target.closest('button'); if (!b) return; if (b.classList.contains('x')) close();
    else if (b.classList.contains('snb')) { el.classList.remove('on'); snow(); } else if (b.dataset.md) { D.value = nextMD(b.dataset.md); go(D.value); } else if (b.dataset.dh) { SK.step(+b.dataset.dh); fill(); }
    else if (b.classList.contains('nw')) { SK.goLive(); close(); } else if (b.classList.contains('go')) { if (!D.value) return; go(D.value); close(); } };
  addEventListener('keydown', e => { if (el.classList.contains('on')) { if (e.key === 'Escape') close(); e.stopPropagation(); } }, true);
  window.openDate = open; const ck = document.querySelector('.clock'); ck.style.cursor = 'pointer'; ck.onclick = open;

  // ---------- 看雪景 ----------
  // Stretches in the open where the snow lies deep and a real train passes in daylight. a: line km where you arrive (at the first one still
  // in the tunnel, a few seconds before it ends), dir: +1 away from Tokyo; side: which window, seen looking forward (-1 left, 1 right)
  const SPOT = [
    { n: '浦佐', p: '新潟縣魚沼盆地', k: 'joetsu', a: 175.9, dir: 1, side: 1, wx: { weather_code: 71, cloud_cover: 88, precipitation: .4, rain: 0, snowfall: .45 } },
    { n: '大曲', p: '秋田縣仙北平野', k: 'akita', a: 62, dir: 1, side: -1, wx: { weather_code: 1, cloud_cover: 18, precipitation: 0, rain: 0, snowfall: 0 } },
    { n: '長岡', p: '新潟縣越後平野', k: 'joetsu', a: 219, dir: 1, side: 1, wx: { weather_code: 73, cloud_cover: 100, precipitation: 1.6, rain: 0, snowfall: 1.9 } },
    { n: '米澤', p: '山形縣置賜盆地', k: 'yamagata', a: 35, dir: 1, side: 1, wx: { weather_code: 2, cloud_cover: 45, precipitation: 0, rain: 0, snowfall: 0 } }];
  const wait = (f, ms) => new Promise(res => { const t0 = Date.now(), k = () => { if (f() || Date.now() - t0 > ms) res(); else setTimeout(k, 60); }; k(); });
  // the train that passes the spot nearest to half past ten, and when (seconds of the day)
  function pass(s) { let best = null; for (const tr of SK.TRAINS()) { const h0 = (s.h || 10.5) - 2, h1 = (s.h || 10.5) + 4.3; if (tr.t0 > h1 * 3600 || tr.t1 < h0 * 3600 || tr.rogue) continue; if (!tr.path) { if (!SK.lineOf(tr).includes(s.k)) continue; SK.build(tr); }
      const P = tr.path; let km = null; for (let i = 1; i < P.lk.length; i++) { const A = P.lk[i - 1], B = P.lk[i]; if (!A || !B || A[0] !== s.k || B[0] !== s.k || Math.sign(B[1] - A[1]) !== s.dir) continue; const u = (s.a - A[1]) / (B[1] - A[1]); if (u >= 0 && u <= 1) { km = P.km[i - 1] + (P.km[i] - P.km[i - 1]) * u; break; } } if (km == null) continue;
      let a = tr.t0, b = tr.t1; for (let i = 0; i < 30; i++) { const m = (a + b) / 2, p = SK.posTT(tr, m); if (p && p.km < km) a = m; else b = m; } const p = SK.posTT(tr, b); if (!p || p.kmh < 60) continue; const q = SK.posTT(tr, b + 55), c = Math.abs(b - (s.h || 10.5) * 3600) + (!q || q.kmh < p.kmh * .75 ? 5400 : 0); /* rather one that runs through than one about to stop */ if (b > h0 * 3600 && b < h1 * 3600 && (!best || c < best.c)) best = { tr, t: b, c }; }
    return best; }
  let at = -1, busy = false;
  async function snow(i) { if (busy) return; busy = true; const n0 = at; at = i ?? (at + 1) % SPOT.length; const s = SPOT[at], ds = nextMD('02-10'); sg.firstChild.textContent = '前往雪國的窗邊'; sg.lastChild.textContent = s.n + '・' + s.p; sg.classList.remove('out'); sg.classList.add('on');
    try { SK.setTime(ds, 10.5 * 3600, 0); await wait(SK.ttReady, 15000); await SK.load3D(); if (!window.has3D()) throw new Error('WebGL 無法使用'); const b = pass(s); if (!b) throw new Error('no train');
      SK.setTime(ds, b.t, 0); SK.setWxView({ ...s.wx, temperature_2m: -1, view: 1 }); SK.setFollow(false); SK.select(b.tr); SK.setFollow(true); document.getElementById('info').style.visibility = 'hidden'; window.open3D(b.tr, {}); window.__3d.seat(s.side); await window.__3d.settled(16000); SK.setRate(1); }
    catch (e) { at = n0; SK.goLive(); if (window.__3don && !SK.sel()) { } SK.fail3D(e); }
    busy = false; sg.classList.add('out'); setTimeout(() => { if (sg.classList.contains('out')) sg.classList.remove('on'); }, 850); }
  window.snowView = snow; window.__SPOT = SPOT;
  const sb = document.getElementById('snowb'); if (sb) sb.onclick = () => snow();
})();
