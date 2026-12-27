// 調度員模式：從現實中的新幹線指令所遠端操縱列車，兩班車快相撞時跳出警告。
// 列車被接管後交給駕駛模式的控制器（drive.js），由這裡自動推拉操作桿；交還後回到時刻表上的位置。
(() => {
  const SK = window.SK, $ = i => document.getElementById(i);
  if (!SK || !SK.select) return;
  const RAIL = SK.RAIL;

  // ===== 指令所：位置與分工依公開報導（確切地址各社都不公開，地圖上的點只標在所在城市）
  // 東海道・山陽：JR東海與JR西日本共用東京的「新幹線總合指令所」，以新大阪為界分工；大阪市內新大阪附近有備援的「第 2 總合指令所」
  // 九州・西九州：JR九州「博多總合指令所」；北海道：JR北海道「札幌總合指令所」
  // 東北・上越・山形・秋田・北陸（東京～上越妙高）：JR東日本的新幹線指令（東京）；北陸 上越妙高～敦賀：JR西日本（位置沒查到公開資料）
  const CENTERS = [
    { id: 'tokyo', off: [-34, 22], name: '新幹線總合指令所', co: 'JR東海・JR西日本', city: '東京', ll: [35.672, 139.752], lines: ['tokaido', 'sanyo'],
      note: '負責東海道、山陽新幹線。JR東海和JR西日本的指令員在同一個房間，以新大阪為界分工；JR九州也派人常駐協調。確切地址不公開。' },
    { id: 'osaka', off: [-30, -24], name: '第 2 總合指令所', co: '備援', city: '大阪（新大阪附近）', ll: [34.733, 135.497], lines: ['tokaido', 'sanyo'],
      note: '東京指令所萬一不能用時的備援，設備跟東京一樣、平常開著待命，每年 12 月會切換過來演練一次。' },
    { id: 'hakata', off: [-30, -22], name: '博多總合指令所', co: 'JR九州', city: '福岡（博多）', ll: [33.589, 130.42], lines: ['kyushu', 'nishi'],
      note: '九州新幹線（博多～鹿兒島中央）和西九州新幹線（武雄溫泉～長崎）。' },
    { id: 'east', off: [-34, -22], name: '新幹線指令', co: 'JR東日本', city: '東京', ll: [35.695, 139.78], lines: ['tohoku', 'joetsu', 'yamagata', 'akita', 'hokuriku-e'],
      note: '東北、上越、山形、秋田新幹線，以及北陸新幹線東京～上越妙高。確切地址不公開。' },
    { id: 'west', off: [-30, 24], name: '北陸新幹線指令', co: 'JR西日本', city: '金澤（推定）', ll: [36.582, 136.652], lines: ['hokuriku-w'],
      note: '北陸新幹線上越妙高～敦賀由JR西日本管理，但指令所設在哪裡沒有找到公開資料，這裡先放在金澤。' },
    { id: 'sapporo', off: [0, 0], name: '札幌總合指令所', co: 'JR北海道', city: '札幌', ll: [43.066, 141.35], lines: ['hokkaido'],
      note: '北海道新幹線（新青森～新函館北斗）。運行管理系統 CYGNUS 的中央裝置就裝在這裡。' },
  ];
  const LINE_NAME = { tokaido: '東海道', sanyo: '山陽', kyushu: '九州', nishi: '西九州', tohoku: '東北', hokkaido: '北海道', joetsu: '上越', hokuriku: '北陸', yamagata: '山形', akita: '秋田', 'hokuriku-e': '北陸（東京～上越妙高）', 'hokuriku-w': '北陸（上越妙高～敦賀）' };
  const stKm = (k, n) => { const ln = RAIL[k]; const i = ln.idx[n]; return i == null ? null : ln.km[ln.st[i][2]]; };
  const JOETSUMYOKO = stKm('hokuriku', '上越妙高');

  // ===== 位置在路線上的哪裡：路線代號、路線里程、這條軌道朝路線里程增加還是減少
  function lineAt(tr, km) {
    const p = tr.path; if (!p || !p.lk) return null; const K = p.km; let lo = 0, hi = K.length - 1;
    if (km <= K[0] || km >= K[hi]) return null;
    while (lo < hi - 1) { const m = (lo + hi) >> 1; if (K[m] <= km) lo = m; else hi = m; }
    const a = p.lk[lo], b = p.lk[hi]; if (!a || !b || a[0] !== b[0]) { const c = a || b; return c ? { k: c[0], x: c[1], d: 0 } : null; }
    const u = (km - K[lo]) / ((K[hi] - K[lo]) || 1), d = Math.sign(b[1] - a[1]);
    return { k: a[0], x: a[1] + (b[1] - a[1]) * u, d };
  }
  const zoneOf = la => !la ? null : la.k === 'hokuriku' ? (la.x < JOETSUMYOKO ? 'hokuriku-e' : 'hokuriku-w') : la.k;
  const centerOf = (tr, p) => { const z = zoneOf(lineAt(tr, p.km)); return z ? CENTERS.filter(c => c.lines.includes(z)) : []; };

  // ===== 遠端操縱：用駕駛模式的控制器（drive.js 的 SKDRV）接手列車，這裡當「自動駕駛」：
  // 調度員只給目標速度、停車、緊急煞車、倒車；操作桿由這裡自動推拉。ATC 照樣有效，
  // 所以列車會在每個停靠站自己停好、開關門，時間到了再照目標速度出發。碰撞由 collide.js（SKCOL）判定。
  const DRV = window.SKDRV, COL = window.SKCOL;
  const lenOf = tr => COL && COL.lenKm ? COL.lenKm(tr) : (tr.len || 200) / 1000;
  const LINEMAX = { tokaido: 285, sanyo: 300, kyushu: 260, nishi: 260, tohoku: 320, hokkaido: 260, joetsu: 275, hokuriku: 260, yamagata: 130, akita: 130 };
  const maxV = tr => { const c = DRV && DRV.get(tr), la = c ? lineAt(tr, c.km) : null; return la ? LINEMAX[la.k] || 260 : 260; };
  const CTL = new Map(); // tr -> { center, target, mode: 'run' | 'hold' | 'emg' }
  const ctlOf = tr => DRV && DRV.get(tr);

  function takeOver(tr, opts = {}) {
    if (CTL.has(tr)) return CTL.get(tr);
    if (!DRV) { SK.toast('調度員模式需要駕駛模式的控制器', '請重新整理頁面'); return null; }
    if (COL && COL.crashOf(tr)) { SK.toast(COL.crashOf(tr).derail ? '這班車剛出軌' : '這班車剛發生碰撞', '現場清除後才能接管'); return null; }
    const p = SK.posOf(tr);
    const c = DRV.take(tr, {}); if (!c || c.err) { SK.toast(c && c.err ? c.err : '這班車現在不能接管', ''); return null; }
    const cs = p ? centerOf(tr, p) : [], center = opts.center || (cur && cs.includes(cur) ? cur : cs[0]) || null;
    const v = Math.round(c.v || 0), m = { center, target: v > 30 ? Math.round(v / 10) * 10 : Math.min(maxV(tr), 200), mode: c.state === 'run' && v < 1 ? 'hold' : 'run' };
    CTL.set(tr, m);
    const R = SK.rate && SK.rate(); if (R && R !== 1 && R !== 0 && SK.setRate) { SK.setRate(1); SK.toast('調度中時間改成 1 倍速', '列車照真實時間開'); }
    else if (!opts.quiet) SK.toast(`${nameOf(tr)} 改由${center ? center.name : '調度員'}遠端操縱`, c.state === 'dwell' ? '正在月台停車，發車時間到會照目標速度出發' : '已離開時刻表運行');
    render(true); return m;
  }
  function release(tr, quiet) {
    if (!CTL.has(tr)) return; CTL.delete(tr); const c = ctlOf(tr); if (c && !c.player && DRV) DRV.release(tr);
    for (const k of [...ack.keys()]) if (k.includes(tr.kana + tr.no)) ack.delete(k);
    if (!quiet) SK.toast(`${nameOf(tr)} 交還時刻表`, '列車回到時刻表上的位置');
    render(true);
  }
  // 自動推拉操作桿：每一個物理小步（drive.js 的 tick）後決定下一步的檔位
  const B7 = -7, EB = DRV ? DRV.EB : -8;
  function pilot(c) {
    const m = CTL.get(c.tr); if (!m || c.player) return; // 駕駛模式的玩家自己開的時候不插手
    if (COL && COL.crashOf(c.tr)) { m.mode = 'hold'; c.setNotch(EB); return; }
    const v = c.v;
    if (m.mode === 'emg') { c.setNotch(EB); if (v <= 0) m.mode = 'hold'; return; }
    if (m.mode === 'hold') { c.setNotch(v > 0 ? B7 : B7); return; }
    let want = c.dir < 0 ? Math.min(m.target, 14) : m.target;
    if (c.sig != null && c.state === 'run') want = Math.min(want, Math.max(0, c.sig - 2));
    // 停站：像 TASC 一樣，算出剛好停在停止位置需要的減速度，換成煞車檔位
    const stopAt = d => { const vs = v / 3.6, need = vs * vs / (2 * Math.max(d, .05)); if (d <= .4 || (vs < .4 && d < 1.5)) return B7; if (need > .42) return -Math.min(7, Math.ceil(need * 1.12 / ((c.brk ? c.brk() : 2.7) / 3.6 / 7))); return null; };
    let brake = null;
    if (c.dir > 0) { const j = c.next(); if (j >= 0) { const d = (c.ev[j].km - c.km) * 1000; if (d > -30) { brake = stopAt(d); if (brake == null && d < 400) want = Math.min(want, Math.max(25, Math.sqrt(2 * .38 * d) * 3.6)); } } }
    const end = (c.dir > 0 ? c.hi - c.km : c.km - c.lo) * 1000 - 3, be = stopAt(end); if (be != null && (brake == null || be < brake)) brake = be;
    if (brake != null) { c.setNotch(brake); return; }
    const e = want - v, np = c.np || 5;
    c.setNotch(want <= 0 && v < 6 ? B7 : e > 12 ? np : e > 5 ? Math.round(np * .6) : e > 1.5 ? Math.round(np * .2) : e > -1.5 ? 0 : e > -4 ? -2 : e > -8 ? -4 : B7);
  }
  if (DRV) {
    DRV.on('tick', pilot);
    DRV.on('release', c => { if (CTL.has(c.tr)) { CTL.delete(c.tr); render(true); } });
    DRV.on('arrive', d => { const m = CTL.get(d.ctl.tr); if (m && !d.ctl.player && d.st && on) { const cm = Math.round(Math.abs(d.st.err) * 100); SK.toast(`${nameOf(d.ctl.tr)} 停在 ${d.st.st}`, cm < 100 ? `停車誤差 ${cm} 公分` : `停車誤差 ${(cm / 100).toFixed(1)} 公尺`); } });
  }

  // ===== 快相撞偵測：被調度員接管的列車跟同一條軌道上的列車比距離（真的撞上由 collide.js 處理）
  const ack = new Map(); let warnPairs = [];
  function stateOf(r) {
    const tr = r.tr, p = r.p; if (!p || p.dead || p.km == null || !tr.path) return null;
    if (COL && COL.occ) { const o = COL.occ(tr, p); if (!o) return null; return { tr, trk: o.trk, lo: o.lo, hi: o.hi, c: o.c, u: o.v / 3600, mine: CTL.has(tr), stop: p.stop || p.wait, crashed: COL.crashOf(tr) }; }
    const la = lineAt(tr, p.km); if (!la || !la.d) return null; const L = lenOf(tr);
    return { tr, trk: la.k + la.d, lo: la.x - L / 2, hi: la.x + L / 2, c: la.x, u: la.d * (p.kmh || 0) / 3600, mine: CTL.has(tr), stop: p.stop || p.wait };
  }
  function check() {
    if (!CTL.size) { if (warnPairs.length) { warnPairs = []; showWarn(); } return; }
    const all = []; for (const r of SK.running()) { const s = stateOf(r); if (s) all.push(s); }
    const out = [];
    for (const A of all) {
      if (!A.mine || A.crashed) continue;
      for (const B of all) {
        if (A === B || A.trk !== B.trk || B.crashed || (B.mine && B.tr.kana + B.tr.no < A.tr.kana + A.tr.no)) continue;
        if (Math.abs(B.c - A.c) > 8) continue;
        if (A.stop && B.stop) continue; // 都停在車站：各停各的月台
        const aLow = A.c < B.c, gap = aLow ? B.lo - A.hi : A.lo - B.hi, close = aLow ? A.u - B.u : B.u - A.u;
        if (close * 3600 < 5 || gap <= 0) continue;
        const ttc = gap / close;
        if (ttc < 75) out.push({ A, B, gap, ttc, close, red: ttc < 25 || gap < .8, key: [A.tr.kana + A.tr.no, B.tr.kana + B.tr.no].sort().join('×') });
      }
    }
    out.sort((a, b) => a.ttc - b.ttc); warnPairs = out.filter(w => !(ack.get(w.key) > performance.now())); showWarn();
  }
  setInterval(check, 150);
  if (COL) COL.on('crash', rec => {
    const mine = [rec.a, rec.b, rec.pile].filter(t => t && CTL.has(t)); if (!mine.length) return;
    for (const t of mine) { const m = CTL.get(t); if (m) m.mode = 'hold'; }
    if (!window.__3don && !rec.pile) { if (rec.derail) derailMsg(rec); else bang(rec.a, rec.b, rec.closing); }
    render(true);
  });

  // ===== 介面
  const css = document.createElement('style');
  css.textContent = `
.dsp{position:fixed;left:10px;top:78px;z-index:12;width:min(330px,calc(100vw - 88px));max-height:calc(100vh - 150px);display:none;flex-direction:column;background:var(--card);color:var(--cardink);border-radius:16px;box-shadow:0 6px 24px #000a;overflow:hidden}
.dsp.on{display:flex}.dsp.min .db{display:none}
.dsp .dh{display:flex;align-items:center;gap:6px;padding:8px 10px 8px 14px;background:#1c2a3c;color:#fff}
.dsp .dh b{font-size:16px;font-weight:800;flex:1}
.dsp .dh button{width:34px;height:34px;border-radius:10px;background:#ffffff22;color:#fff;font-size:17px;flex:none}
.dsp .db{overflow-y:auto;padding:8px 12px 12px;touch-action:pan-y;-webkit-user-select:none;user-select:none}
.dsp .cn{display:block;width:100%;text-align:left;background:var(--chip);border-radius:12px;padding:8px 10px;margin-top:6px;color:var(--cardink)}
.dsp .cn b{font-size:15px}.dsp .cn small{display:block;font-size:12px;color:var(--sub)}.dsp .cn em{float:right;font-style:normal;font-weight:800;color:#1d5bc4}
.dsp p{margin:6px 0 0;font-size:12.5px;color:#3c4354}
.dsp h4{margin:10px 0 2px;font-size:13px;color:var(--sub);font-weight:800}
.dsp .bk{background:#e4dcc8;border-radius:10px;height:34px;padding:0 12px;font-weight:800;color:#444}
.dsp ul{list-style:none;margin:4px 0 0;padding:0}
.dsp li{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:6px;align-items:center;padding:6px 2px;border-top:1px solid #e1d8c2;cursor:pointer;font-size:13.5px}
.dsp li:first-child{border-top:0}.dsp li i{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:5px}
.dsp li small{display:block;color:var(--sub);font-size:11.5px}.dsp li em{font-style:normal;font-weight:800;font-variant-numeric:tabular-nums;font-size:13px}
.dsp li.on{background:#fff4c8}.dsp li.ct em{color:#c0392b}
.dsp .pnl{background:#1c2a3c;color:#fff;border-radius:14px;padding:10px;margin-top:4px}
.dsp .pnl .nm{display:flex;align-items:baseline;gap:6px;font-weight:800}.dsp .pnl .nm small{color:#b9c6d6;font-weight:500;font-size:12px}
.dsp .spdo{font-size:34px;font-weight:800;font-variant-numeric:tabular-nums;line-height:1.1}.dsp .spdo small{font-size:14px;color:#b9c6d6;margin-left:4px}
.dsp .pnl p{color:#d6dfe9;margin:2px 0 6px}
.dsp .tg{display:flex;align-items:center;gap:8px;font-size:13px}.dsp .tg input{flex:1;accent-color:#ffcf3f;touch-action:pan-x}.dsp .tg output{width:64px;text-align:right;font-weight:800}
.dsp .bt{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px;margin-top:8px}
.dsp .bt button{height:42px;border-radius:10px;background:#ffffff1c;color:#fff;font-weight:800;font-size:13.5px}
.dsp .bt button.go{background:#1fbf5c}.dsp .bt button.emg{background:#e8473b}.dsp .bt button.rl{grid-column:span 3;background:#ffcf3f;color:#1c2230}
.dsp .bt button[aria-pressed=true]{outline:2px solid #ffcf3f}
.dsp .tk{width:100%;height:44px;border-radius:12px;background:#e8473b;color:#fff;font-weight:800;margin-top:6px}
#dspW{position:fixed;left:50%;top:84px;transform:translateX(-50%);z-index:45;width:min(420px,calc(100vw - 20px));display:none;background:#ffcf3f;color:#1c2230;border-radius:16px;box-shadow:0 8px 30px #000c;padding:10px 14px 12px;border:3px solid #1c2230}
#dspW.on{display:block}#dspW.red{background:#e8473b;color:#fff;animation:dspShake .35s infinite}
#dspW b{display:block;font-size:19px;font-weight:800}#dspW p{margin:4px 0 0;font-size:14px}#dspW small{display:block;font-size:12px;opacity:.85;margin-top:2px}
#dspW .wb{display:flex;gap:8px;margin-top:8px}#dspW .wb button{flex:1;height:42px;border-radius:10px;font-weight:800;background:#1c2230;color:#fff}#dspW .wb button+button{background:#ffffffcc;color:#1c2230}
#dspBang{position:fixed;inset:0;z-index:46;display:none;align-items:center;justify-content:center;pointer-events:none}
#dspBang.on{display:flex}#dspBang div{background:#fff;color:#1c2230;border:4px solid #1c2230;border-radius:22px;padding:14px 22px;text-align:center;box-shadow:0 10px 40px #000c;animation:dspPop .5s ease-out;pointer-events:auto;max-width:min(420px,calc(100vw - 30px))}
#dspBang b{display:block;font-size:44px;line-height:1}#dspBang p{margin:8px 0 0;font-size:15px;font-weight:800}#dspBang small{display:block;margin-top:4px;color:#5d6475}
#dspBang button{margin-top:10px;height:40px;padding:0 18px;border-radius:10px;background:#1c2230;color:#fff;font-weight:800}
@keyframes dspShake{0%,100%{transform:translateX(-50%) rotate(0)}25%{transform:translateX(calc(-50% - 4px)) rotate(-1deg)}75%{transform:translateX(calc(-50% + 4px)) rotate(1deg)}}
@keyframes dspPop{0%{transform:scale(.3) rotate(-8deg)}60%{transform:scale(1.15) rotate(3deg)}100%{transform:scale(1)}}
@media(max-width:899px){.dsp{top:70px;max-height:42vh}}@media(min-width:900px){.dsp{left:auto;right:78px;top:10px;max-height:calc(100vh - 20px)}}`;
  document.head.appendChild(css);
  const box = document.createElement('div'); box.className = 'dsp'; box.id = 'dsp';
  box.innerHTML = `<div class="dh"><b>🎛 調度員模式</b><button id="dspMin" aria-label="收起">－</button><button id="dspX" aria-label="關閉調度員模式">×</button></div><div class="db" id="dspBody"></div>`;
  document.body.appendChild(box);
  const warn = document.createElement('div'); warn.id = 'dspW'; warn.setAttribute('role', 'alert'); document.body.appendChild(warn);
  const bangEl = document.createElement('div'); bangEl.id = 'dspBang'; document.body.appendChild(bangEl);

  let on = false, cur = null, lastHtml = '';
  const btn = $('dspB');
  function setOn(v) {
    on = v; box.classList.toggle('on', v); btn && btn.setAttribute('aria-pressed', v);
    if (v && !cur) { lastHtml = ''; render(true); SK.toast('調度員模式', '選一個指令所，就能遠端操縱它管轄的列車'); }
    if (v) render(true);
  }
  btn && (btn.onclick = () => setOn(!on));
  $('dspX').onclick = () => setOn(false);
  $('dspMin').onclick = () => { box.classList.toggle('min'); $('dspMin').textContent = box.classList.contains('min') ? '＋' : '－'; };

  const nameOf = tr => `${tr.kana} ${tr.no}號`;
  const D = (id, v) => `<span data-d="${id}">${v}</span>`;
  function trainsOf(c) {
    const out = []; for (const r of SK.running()) { const p = r.p; if (p.dead || p.svc === 'park' || !r.tr.path) continue; const cs = centerOf(r.tr, p); if (cs.includes(c) || (CTL.get(r.tr) && CTL.get(r.tr).center === c)) out.push(r); }
    return out.sort((a, b) => (CTL.has(b.tr) - CTL.has(a.tr)) || a.tr.kana.localeCompare(b.tr.kana) || a.tr.no - b.tr.no);
  }
  function countAll() { const m = new Map(CENTERS.map(c => [c, 0])); for (const r of SK.running()) { if (r.p.dead || r.p.svc === 'park' || !r.tr.path) continue; for (const c of centerOf(r.tr, r.p)) m.set(c, m.get(c) + 1); } return m; }

  function panelFor(tr, r) {
    const c = CTL.get(tr), p = r ? r.p : SK.posOf(tr);
    if (!c) return `<div class="pnl"><div class="nm"><i style="display:inline-block;width:10px;height:10px;border-radius:50%;background:${tr.c}"></i>${nameOf(tr)}<small>${tr.from} → ${tr.to}</small></div>
      <p>${D('ts', p ? `時速 ${p.kmh} km/h，照時刻表行駛中` : '現在不在路上')}</p><button class="tk" data-a="take">🎛 接管這班車</button></div>`;
    const k = ctlOf(tr), nn = p && p.ni != null ? tr.st[p.ni][0] : null, mv = maxV(tr), w = warnPairs.find(w => w.A.tr === tr || w.B.tr === tr), rev = k && k.dir < 0;
    const st = (COL && COL.crashOf(tr) ? (COL.crashOf(tr).derail ? '在彎道出軌，等待現場清除' : '💥 發生碰撞，等待現場清除') : p && p.stop ? (k && k.state === 'dwell' ? `停在 ${p.stop}，開門上下客中` : `停在 ${p.stop}`) : nn ? `${rev ? '倒車中' : '下一個停靠站'} ${rev ? '' : nn}` : '前方沒有停靠站')
      + (c.mode === 'emg' ? '｜🛑 緊急煞車' : c.mode === 'hold' && p && p.kmh > 0 ? '｜停車中' : c.mode === 'hold' ? '｜待命（按出發）' : '')
      + (k && k.atcBrk ? '｜ATC 自動煞車' : '') + (w ? `｜⚠️ 跟 ${nameOf(w.A.tr === tr ? w.B.tr : w.A.tr)} 只差 ${w.gap < 1 ? Math.round(w.gap * 1000) + ' m' : w.gap.toFixed(1) + ' km'}` : '');
    return `<div class="pnl"><div class="nm"><i style="display:inline-block;width:10px;height:10px;border-radius:50%;background:${tr.c}"></i>${nameOf(tr)}<small>${c.center ? c.center.name : '調度員'}操縱中</small></div>
      <div class="spdo">${D('kmh', p ? p.kmh : 0)}<small>km/h ${rev ? '（倒車，最快 15）' : ''}</small></div>
      <p>${D('st', st)}</p>
      <div class="tg">目標<input type="range" id="dspTg" min="0" max="400" step="10" aria-label="目標時速"><output>${D('tg', c.target + ' km/h')}</output></div>
      <p style="font-size:11.5px;margin:2px 0 0">${D('mv', `這段路線最高約 ${mv} km/h，ATC 會擋住超速${c.target > mv ? '（設定裡關掉 ATC 就能真的超速）' : ''}；每個停靠站會自己停好、開關門`)}</p>
      <div class="bt"><button class="go" data-a="go">▶ 出發</button><button data-a="down">－30</button><button data-a="up">＋30</button>
      <button data-a="door">🚪 關門發車</button><button data-a="stop">⏸ 停車</button><button class="emg" data-a="emg">🛑 緊急</button>
      <button data-a="rev">↩ 倒車</button><button data-a="watch">👀 跟著看</button><button data-a="v3d">🎥 3D 跟車</button>
      <button class="rl" data-a="release">交還時刻表（瞬間回到原本位置）</button></div></div>`;
  }

  function render(force) {
    if (!on) return; const body = $('dspBody'); let html;
    const sel = SK.sel(), selR = sel ? SK.running().find(r => r.tr === sel) : null;
    if (!cur) {
      const m = countAll();
      html = `<p>選一個指令所當你的辦公室。位置照現實中各家JR的指令所（確切地址都不公開，地圖上標在所在城市）。</p>` +
        CENTERS.map(c => `<button class="cn" data-c="${c.id}"><em>${D('n' + c.id, m.get(c) + ' 班')}</em><b>${c.name}</b><small>${c.co}｜${c.city}｜${c.lines.map(l => LINE_NAME[l]).join('、')}</small></button>`).join('') +
        (CTL.size ? `<h4>操縱中的列車 ${CTL.size} 班</h4><button class="bk" data-a="releaseAll" style="width:100%">全部交還時刻表</button>` : '');
    } else {
      const L = trainsOf(cur), selIn = sel && (L.some(r => r.tr === sel) || CTL.has(sel));
      html = `<div style="display:flex;gap:6px;align-items:center"><button class="bk" data-a="back">← 指令所</button><button class="bk" data-a="fly">📍 地圖</button>${CTL.size ? `<button class="bk" data-a="releaseAll">全部交還</button>` : ''}</div>
        <h4 style="font-size:16px;color:var(--cardink);margin-top:8px">${cur.name}<small style="font-weight:500;color:var(--sub);font-size:12px"> ${cur.co}・${cur.city}</small></h4><p>${cur.note}</p>` +
        (selIn ? panelFor(sel, selR) : sel ? (() => { const o = selR ? centerOf(sel, selR.p)[0] : null; return `<p style="color:#b8452f">選中的 ${nameOf(sel)} 不歸這個指令所管。</p>` + (o ? `<button class="tk" data-c="${o.id}" style="background:#1c2a3c">切換到 ${o.name}（${o.co}）</button>` : ''); })() : `<p><b>點清單或地圖上的列車</b>，再按「接管」就能遠端操縱。</p>`) +
        `<h4>管轄中的列車 ${D('ln', L.length)} 班（點一下選取）</h4><ul id="dspL">` +
        L.slice(0, 80).map(r => { const tr = r.tr, c = CTL.get(tr), nn = r.p.ni != null ? tr.st[r.p.ni][0] : null; return `<li data-k="${tr.kana}|${tr.no}" class="${tr === sel ? 'on ' : ''}${c ? 'ct' : ''}"><div><i style="background:${tr.c}"></i>${nameOf(tr)}${c ? ' 🎛' : ''}<small>${D('s' + tr.kana + tr.no, (r.p.stop ? '停在 ' + r.p.stop : nn ? '往 ' + nn : '') + '・終點 ' + tr.to)}</small></div><em>${D('k' + tr.kana + tr.no, r.p.kmh + ' km/h')}</em></li>`; }).join('') + `</ul>`;
    }
    // 只有數字變了：就地更新文字，不重畫（免得手指下的按鈕被換掉）
    const skel = html.replace(/<span data-d="([^"]*)">[\s\S]*?<\/span>/g, '<span data-d="$1"></span>');
    if (!force && skel === lastHtml) {
      for (const m of html.matchAll(/<span data-d="([^"]*)">([\s\S]*?)<\/span>/g)) { const el = body.querySelector(`[data-d="${CSS.escape(m[1])}"]`); if (el && el.innerHTML !== m[2]) el.innerHTML = m[2]; }
    } else if (force || !dragging) {
      const keep = resetScroll ? 0 : body.scrollTop; resetScroll = false;
      lastHtml = skel; body.innerHTML = html; body.scrollTop = keep;
    }
    const tg = $('dspTg'), c = sel && CTL.get(sel); if (tg && c && !dragging && +tg.value !== c.target) tg.value = c.target;
  }
  let dragging = false, resetScroll = false;
  setInterval(() => { if (on && !window.__3don) render(false); }, 500);

  $('dspBody').addEventListener('click', e => {
    const b = e.target.closest('[data-c],[data-a],li[data-k]'); if (!b) return;
    if (b.dataset.c) { cur = CENTERS.find(c => c.id === b.dataset.c); if (!SK.sel()) SK.flyTo(cur.ll[0], cur.ll[1], 2.2); resetScroll = true; render(true); return; }
    if (b.dataset.k) { const [kana, no] = b.dataset.k.split('|'); const tr = SK.TRAINS().find(t => t.kana === kana && String(t.no) === no); if (tr) { SK.select(tr); SK.follow(true); } resetScroll = true; render(true); return; }
    const a = b.dataset.a, tr = SK.sel(), c = tr && CTL.get(tr);
    if (a === 'back') { cur = null; resetScroll = true; }
    else if (a === 'fly') SK.flyTo(cur.ll[0], cur.ll[1], 2.2);
    else if (a === 'releaseAll') { for (const t of [...CTL.keys()]) release(t, true); SK.toast('全部交還時刻表', '所有列車回到時刻表上的位置'); }
    else if (a === 'take' && tr) takeOver(tr);
    else if (c) {
      const k = ctlOf(tr); if (!k) { release(tr, true); render(true); return; }
      if (a === 'go') { if (!c.target) c.target = Math.min(maxV(tr), 200); c.mode = 'run'; if (k.state === 'dwell') k.closeDoors(); }
      else if (a === 'up') { c.target = Math.min(400, c.target + 30); if (c.target > maxV(tr)) SK.toast('目標速度超過路線最高速', 'ATC 開著時會自動限速'); }
      else if (a === 'down') { c.target = Math.max(0, c.target - 30); }
      else if (a === 'door') { if (k.state !== 'dwell') SK.toast('現在沒有停在月台', '停靠時才能提早關門'); else { k.closeDoors(); c.mode = 'run'; SK.toast('車門關閉，準備發車', ''); } }
      else if (a === 'stop') { c.mode = 'hold'; }
      else if (a === 'emg') { c.mode = 'emg'; SK.toast('🛑 緊急煞車', ''); }
      else if (a === 'rev') { if (k.v > .1) SK.toast('要先停車才能換方向', ''); else if (k.state !== 'run') SK.toast('停靠中不能倒車', '先關門發車'); else { k.setDir(-k.dir); c.mode = 'hold'; SK.toast(k.dir < 0 ? '切換成倒車（最快 15 km/h）' : '切換回前進', k.dir < 0 ? '按「出發」開始倒車' : ''); } }
      else if (a === 'watch') SK.follow(true);
      else if (a === 'v3d') { const g = $('go3d'); if (g) g.click(); }
      else if (a === 'release') release(tr);
    }
    render(true);
  });
  $('dspBody').addEventListener('input', e => { if (e.target.id !== 'dspTg') return; dragging = true; const c = CTL.get(SK.sel()); if (!c) return; c.target = +e.target.value; const o = e.target.parentNode.querySelector('[data-d=tg]'); if (o) o.textContent = c.target + ' km/h'; });
  $('dspBody').addEventListener('change', e => { if (e.target.id === 'dspTg') { dragging = false; render(true); } });

  // ===== 警告視窗
  let warnKey = '';
  function showWarn() {
    const w = warnPairs[0];
    if (!w) { if (warn.classList.contains('on')) { warn.classList.remove('on', 'red'); warnKey = ''; } alarm(false); return; }
    const a = nameOf(w.A.tr), b = nameOf(w.B.tr), key = w.key + (w.red ? 'r' : 'y');
    warnKey = key; const more = warnPairs.length > 1 ? `（另外還有 ${warnPairs.length - 1} 組列車太接近）` : '';
    const html = `<b>${w.red ? '🚨 即將相撞' : '⚠️ 列車接近警告'}</b><p>${a} 和 ${b} 在同一條軌道上越來越近</p><small>距離 ${w.gap < 1 ? Math.round(w.gap * 1000) + ' 公尺' : w.gap.toFixed(1) + ' 公里'}・照目前速度約 ${Math.max(1, Math.round(w.ttc))} 秒後相撞${more}</small>
      <div class="wb"><button data-w="emg">🛑 緊急煞車</button><button data-w="ok">先不理（30 秒）</button></div>`;
    if (warn.dataset.h !== html) { warn.dataset.h = html; warn.innerHTML = html; }
    warn.classList.add('on'); warn.classList.toggle('red', w.red); alarm(w.red ? 2 : 1);
  }
  warn.addEventListener('click', e => {
    const b = e.target.closest('[data-w]'); if (!b) return; const w = warnPairs[0]; if (!w) return;
    if (b.dataset.w === 'emg') { for (const s of [w.A, w.B]) { const m = CTL.get(s.tr); if (m) m.mode = 'emg'; } SK.toast('🛑 緊急煞車', '被接管的列車開始緊急煞車'); }
    else ack.set(w.key, performance.now() + 30000);
    showWarn();
  });
  function derailMsg(rec) {
    alarm(false);
    bangEl.innerHTML = `<div><b>列車出軌</b><p>${nameOf(rec.a)} 以時速 ${rec.kmh} km/h 進入彎道，彎道限速 ${rec.lim} km/h（半徑 ${rec.R} 公尺），出軌停下來了。</p><small>現場清除後可以再操縱，或交還時刻表。</small><button>關閉</button></div>`;
    bangEl.classList.add('on'); clearTimeout(bang.t); bang.t = setTimeout(() => bangEl.classList.remove('on'), 7000);
    bangEl.querySelector('button').onclick = () => bangEl.classList.remove('on');
    render(true);
  }
  function bang(a, b, kmh) {
    alarm(false);
    bangEl.innerHTML = `<div><b>💥 列車相撞</b><p>${nameOf(a)} 撞上了 ${nameOf(b)}（相對時速 ${kmh} km/h）</p><small>兩班車都停下來了。現場清除後可以再操縱，或交還時刻表。</small><button>關閉</button></div>`;
    bangEl.classList.add('on'); clearTimeout(bang.t); bang.t = setTimeout(() => bangEl.classList.remove('on'), 7000);
    bangEl.querySelector('button').onclick = () => bangEl.classList.remove('on');
    render(true);
  }

  // ===== 音效（跟著設定選單的音效音量）
  let AC = null, alarmT = 0, alarmLv = 0;
  const vol = () => Math.max(0, Math.min(1, ((window.SISET || {}).sfxVol ?? 100) / 100));
  function ac() { if (!AC) { try { AC = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) { } } if (AC && AC.state === 'suspended') AC.resume(); return AC; }
  function beep(f, d, type = 'square', g = .08) { const A = ac(); if (!A || !vol()) return; const o = A.createOscillator(), G = A.createGain(); o.type = type; o.frequency.value = f; G.gain.setValueAtTime(g * vol(), A.currentTime); G.gain.exponentialRampToValueAtTime(.0001, A.currentTime + d); o.connect(G).connect(A.destination); o.start(); o.stop(A.currentTime + d); }
  function alarm(lv) { alarmLv = lv || 0; if (!alarmLv) return; const now = performance.now(), gap = alarmLv === 2 ? 450 : 1400; if (now - alarmT < gap) return; alarmT = now; beep(alarmLv === 2 ? 1320 : 880, .18); if (alarmLv === 2) setTimeout(() => beep(990, .18), 200); }
  function boom() { const A = ac(); if (!A || !vol()) return; const n = A.sampleRate * .7, buf = A.createBuffer(1, n, A.sampleRate), d = buf.getChannelData(0); for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / n, 3); const s = A.createBufferSource(), G = A.createGain(), F = A.createBiquadFilter(); F.type = 'lowpass'; F.frequency.value = 900; G.gain.value = .6 * vol(); s.buffer = buf; s.connect(F).connect(G).connect(A.destination); s.start(); beep(70, .6, 'sine', .3); }
  document.addEventListener('pointerdown', () => { if (AC && AC.state === 'suspended') AC.resume(); }, { passive: true });

  // ===== 地圖上畫指令所、被操縱的列車、快相撞的兩班車
  const PHONE = '#ffcf3f';
  (window.SKDRAW = window.SKDRAW || []).push((cx, P, t, zr) => {
    if (on) for (const c of CENTERS) {
      const [px, py] = P(c.ll[0], c.ll[1]), x = px + c.off[0], y = py + c.off[1], sel = c === cur;
      cx.save(); cx.strokeStyle = '#ffffffaa'; cx.lineWidth = 1.2; cx.beginPath(); cx.moveTo(px, py); cx.lineTo(x, y); cx.stroke();
      cx.fillStyle = sel ? PHONE : '#1c2a3c'; cx.strokeStyle = sel ? '#1c2a3c' : '#ffffffcc'; cx.lineWidth = 2;
      cx.beginPath(); cx.roundRect(x - 12, y - 12, 24, 24, 7); cx.fill(); cx.stroke();
      cx.font = '800 14px "Noto Sans TC",sans-serif'; cx.textAlign = 'center'; cx.textBaseline = 'middle'; cx.fillStyle = sel ? '#1c2a3c' : '#fff'; cx.fillText('指', x, y + 1);
      if (zr > 2.5 || sel) { cx.font = '800 12px "Noto Sans TC",sans-serif'; const s = c.name; cx.lineWidth = 3.5; cx.strokeStyle = '#04101cdd'; cx.strokeText(s, x, y + 22); cx.fillStyle = sel ? PHONE : '#fff'; cx.fillText(s, x, y + 22); }
      cx.restore();
    }
    if (!CTL.size) return;
    const R = SK.running();
    for (const r of R) {
      const c = CTL.get(r.tr); if (!c || r.x == null) continue;
      const k = .6 + .4 * Math.sin(t / 180); cx.save(); cx.strokeStyle = COL && COL.crashOf(r.tr) ? '#8d97a6' : PHONE; cx.lineWidth = 2.5; cx.setLineDash([4, 3]);
      cx.beginPath(); cx.arc(r.x, r.y, 11 + 3 * k, 0, 7); cx.stroke(); cx.restore();
      if (on && c.center && cur === c.center) { const [x0, y0] = P(c.center.ll[0], c.center.ll[1]), x = x0 + c.center.off[0], y = y0 + c.center.off[1]; cx.save(); cx.strokeStyle = '#ffcf3f66'; cx.lineWidth = 1.2; cx.setLineDash([2, 6]); cx.beginPath(); cx.moveTo(x, y); cx.lineTo(r.x, r.y); cx.stroke(); cx.restore(); }
    }
    for (const w of warnPairs) {
      const a = R.find(r => r.tr === w.A.tr), b = R.find(r => r.tr === w.B.tr); if (!a || !b || a.x == null || b.x == null) continue;
      cx.save(); cx.strokeStyle = w.red ? '#ff3b30' : '#ffcf3f'; cx.lineWidth = 4; cx.globalAlpha = .6 + .4 * Math.sin(t / 90);
      cx.beginPath(); cx.moveTo(a.x, a.y); cx.lineTo(b.x, b.y); cx.stroke();
      cx.font = '18px sans-serif'; cx.textAlign = 'center'; cx.textBaseline = 'middle'; cx.fillText('⚠️', (a.x + b.x) / 2, (a.y + b.y) / 2 - 14); cx.restore();
    }
  });
  window.SKTAP = (x, y) => {
    if (!on) return false; const P = SK.project; if (!P) return false;
    for (const c of CENTERS) { const [cx_, cy] = P(c.ll[0], c.ll[1]); if (Math.abs(cx_ + c.off[0] - x) < 15 && Math.abs(cy + c.off[1] - y) < 15) { cur = c; box.classList.remove('min'); resetScroll = true; render(true); SK.toast(c.name, c.co + '｜' + c.city); return true; } }
    return false;
  };
  // 選中的列車換了就重畫面板
  let lastSel = null; setInterval(() => { const s = SK.sel(); if (s !== lastSel) { lastSel = s; resetScroll = true; if (on && s && !cur) { const r = SK.running().find(r => r.tr === s); const cs = r ? centerOf(s, r.p) : []; if (cs[0]) cur = cs[0]; } render(true); } }, 250);

  window.SKDSP = { get on() { return on; }, CENTERS, takeOver, release, has: tr => CTL.has(tr), controlled: () => [...CTL.keys()], centerOf, setOn, lineAt, warnings: () => warnPairs };
})();
