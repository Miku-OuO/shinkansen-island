// 駕駛模式：玩家自己開列車（操作桿加速、煞車，停準月台的停止位置）。
// 任何一班車都可以交給一個「控制器」：交出去之後，SK.posOf / SK.posAt 改回傳控制器算出來的位置，
// 地圖、3D、車門、上下車乘客、音效都直接跟著走。之後的「列車碰撞」和「調度員模式」也用同一套：
//   SKDRV.take(tr, { player })   接手一班車（player:true 會顯示駕駛畫面；調度員可以一次接手好幾班，不顯示）
//   SKDRV.release(tr)            交還給時刻表
//   SKDRV.get(tr) / SKDRV.all()  取得控制器（km、v、dir、notch、state…）
//   ctl.setNotch(n) / ctl.closeDoors() / ctl.setDir(d) / ctl.halt(reason)
//   SKDRV.on(事件, fn)            'take' 'release' 'arrive' 'depart' 'atc' 'eb' 'miss' 'crash' 'end' 'tick'
(() => {
  const SK = window.SK; if (!SK || !SK.posOf) return;
  const base = SK.posOf, baseAt = SK.posAt;
  const LINEMAX = { tokaido: 285, sanyo: 300, kyushu: 260, nishi: 260, tohoku: 320, hokkaido: 260, joetsu: 275, hokuriku: 260, yamagata: 130, akita: 130 };
  const SERMAX = { N700S: 300, N700A: 300, N700K: 300, N700KM: 260, '500': 300, '800': 260, E5: 320, H5: 320, E6: 320, E7: 260, E8: 300, E2: 275, E3: 275 };
  // Handling per series. ACCP: starting acceleration (km/h/s), published figures. ACCV: the speed (km/h) up to which it can be held; above it the motors
  // give constant power, so the pull fades as 1/v. It follows from motor output over train weight (N700 17,080 kW / 715 t, 500 18,240 kW / 688 t, E5 9,600 kW / 453 t).
  // Checks: N700 reaches 270 km/h in about 3 minutes; E5 now gets to 320 and the 500 to 300. E3 and E8 corner speeds are estimates.
  const ACCP = { N700S: 2.6, N700A: 2.6, N700K: 2.6, N700KM: 2.6, '800': 2.5, '500': 1.6, E5: 1.71, H5: 1.71, E6: 1.71, E7: 1.6, E8: 1.6, E2: 1.6, E3: 1.6 };
  const ACCV = { N700S: 107, N700A: 107, N700K: 107, N700KM: 107, '800': 111, '500': 193, E5: 145, H5: 145, E6: 134, E7: 162, E8: 140, E2: 158, E3: 145 };
  const steps = ser => /^[EHW]/.test(ser) ? 8 : 13; // power notches: 13 on the Tokaido, Sanyo and Kyushu trains, 8 on the JR East ones (as on the E5 simulator)
  // brakes bite less at speed, because the grip between wheel and rail falls. Emergency: about 4,000 m from 320 km/h and 3,000 m from 285 km/h, the published stopping distances
  const fade = (lo, hi, v) => v <= 70 ? lo : lo - (lo - hi) * Math.min(1, (v - 70) / 250), svcBrk = v => fade(2.7, 1.9, v), emgBrk = v => fade(4.2, 2.6, v);
  const REV = 15; // reverse speed limit (km/h)
  const EB = -8, NMIN = -8, NMAX = 13;
  const nLabel = n => n === EB ? 'EB' : n < 0 ? 'B' + -n : n > 0 ? 'P' + n : 'N';
  const nCars = tr => { const s = tr.ser, n = tr.st.map(x => x[0]); if (s === 'N700S' || s === 'N700A') return n.includes('東京') || n.includes('名古屋') || n.includes('品川') ? 16 : 8; if (s === 'N700K' || s === '500') return 8; if (s === 'N700KM' || s === '800') return 6; if (s === 'E5' || s === 'H5' || s === 'E2') return 10; if (s === 'E6' || s === 'E8' || s === 'E3') return 7; return 12; };
  const bs = (p, kmv) => { let lo = 0, hi = p.km.length - 1; while (lo < hi - 1) { const m = (lo + hi) >> 1; if (p.km[m] <= kmv) lo = m; else hi = m; } return lo; };
  const locate = (p, kmv) => { const lo = bs(p, kmv), hi = Math.min(p.km.length - 1, lo + 1), A = p.pts[lo], B = p.pts[hi], u = Math.max(0, Math.min(1, (kmv - p.km[lo]) / ((p.km[hi] - p.km[lo]) || 1))); return [A[1] + (B[1] - A[1]) * u, A[0] + (B[0] - A[0]) * u]; };
  const lineAt = (p, kmv) => { const i = bs(p, kmv), a = p.lk[i] || p.lk[i + 1]; return a ? a[0] : null; };
  const wrap = d => { d %= 86400; if (d > 43200) d -= 86400; if (d < -43200) d += 86400; return d; };
  const fmt = (s, o) => s.replace(/\{(\w+)\}/g, (_, k) => o[k]);
  const mmss = s => { s = Math.round(Math.abs(s)); return s >= 60 ? `${Math.floor(s / 60)} 分 ${s % 60} 秒` : `${s} 秒`; };
  const SET = () => window.SISET || {};
  const atcOn = () => SET().atc !== false;

  // ---------- messages ----------
  const T = {
    over: '停過頭 {m} 公尺，可切到「後退」退回停止位置（最快 15 km/h）',
    under: '離停止位置還差 {m} 公尺',
    atc: 'ATC 自動煞車：超過限速（扣 10 分）',
    eb: '緊急煞車（扣 15 分）',
    doors: '車門開著，關門後才能加速',
    early: '提早 {s} 發車（扣分）',
    miss: '{st} 過站未停（扣 50 分）',
    buffer: '撞上車擋（扣 100 分）',
    conductor: '已到發車時間，車門已關',
    back: '後方已沒有路線',
    ends: '大曲要換方向：請按「換到另一頭」，到另一端的駕駛室',
    turned: '已換到另一頭的駕駛室，關門後往反方向開',
    turnAuto: '到發車時間了，已自動換到另一頭的駕駛室',
    cut: '「制御」開關關著，沒有動力，先到左邊配電盤打開',
    stay: '「戸閉」開關關著，門關不起來，先到左邊配電盤打開',
    ff: '駕駛中不能倒轉，已回到 1 倍速（可以快轉或暫停）',
  };

  // ---------- events ----------
  const H = {}; const on = (n, f) => { (H[n] = H[n] || []).push(f); }; const emit = (n, d) => { (H[n] || []).forEach(f => { try { f(d); } catch (e) { console.error(e); } }); };
  const sfx = (k) => { const S = window.__3d; if (!S || !S.tone) return; if (k === 'atc') S.tone([1320, 990], .32, 'sine', .07, .2); else if (k === 'door') S.tone([880, 740, 880, 740], .22, 'triangle', .06, .26); else if (k === 'good') S.tone([660, 880, 1320], .25, 'sine', .07, .14); else if (k === 'bad') S.tone([330, 250], .35, 'square', .04, .3); else if (k === 'click') S.tone([2100, 1500], .025, 'square', .03, .018); else if (k === 'clack') S.tone([900, 640], .035, 'square', .035, .022); };

  // ---------- one controlled train ----------
  class Ctl {
    constructor(tr, o) {
      this.tr = tr; this.player = !!o.player; this.np = steps(tr.ser); if (!tr.path) SK.build(tr); const P = this.P = tr.path, p0 = base(tr);
      this.len = nCars(tr) * 25 / 1000; this.ev = P.ev; // the end stations must always be reachable, even where the line's stub past them is short
      this.kmin = Math.min(P.km[0] + this.len / 2, this.ev[0].km - .04); this.kmax = Math.max(P.km[P.km.length - 1] - this.len / 2, this.ev[this.ev.length - 1].km + .04);
      this.done = new Set(); this.v = 0; this.a = 0; this.acc = 0; this.dir = 1; this.notch = 0; this.atcBrk = false; this.atc = 0; this.score = 0; this.log = []; this.pen = []; this.sa = null; this.sd = null; this.cur = -1;
      this.sw = P.sw || null; this.tw = this.sw ? !!p0.tw : false; // a switchback on the way (Omagari): tw = the driver has changed ends
      const sim = SK.simSec();
      if (p0.stop) { // standing at a station: carry on from its dwell
        this.km = p0.km; let j = this.ev.findIndex(e => tr.st[e.i][0] === p0.stop && Math.abs(e.km - p0.km) < .02); if (j < 0) j = 0;
        this.ev.forEach((e, k) => { if (k < j) this.done.add(k); }); this.cur = j; this.state = 'dwell'; this.sa = p0.sa != null ? p0.sa : sim; this.sched = p0.sd != null ? p0.sd : sim + 30; this.sd = p0.sd != null ? p0.sd : sim + 34; this.first = j === 0;
      } else { this.km = p0.km; this.v = p0.kmh || 0; this.state = 'run'; this.ev.forEach((e, k) => { if (e.km < this.km - .001) this.done.add(k); }); }
      this.km = Math.max(this.kmin, Math.min(this.kmax, this.km)); this.sig = this.calcAtc();
    }
    next() { for (let j = 0; j < this.ev.length; j++) if (!this.done.has(j) && j !== this.cur) return j; return -1; }
    // how far the train can go: at the switchback the track ends a little past the platform until the driver has changed ends
    get hi() { return this.sw && !this.tw ? this.sw.km + this.sw.len - this.len / 2 - .003 : this.kmax; }
    get lo() { return this.sw && this.tw ? this.sw.km - this.sw.len + this.len / 2 + .003 : this.kmin; }
    get mustTurn() { return !!this.sw && !this.tw && this.state === 'dwell' && this.ev[this.cur] && this.ev[this.cur].i === this.sw.i; }
    turn(auto) { if (!this.mustTurn) return false; this.tw = true; this.km = 2 * this.sw.km - this.km; if (this.player) { this.say(auto ? T.turnAuto : T.turned, 'good'); sfx('click'); } emit('turn', this); return true; } // the same place, seen from the other end
    calcAtc() {
      if (this.state !== 'run') return 0; if (this.dir < 0) return REV; const lim = Math.min(LINEMAX[lineAt(this.P, this.km)] || 260, SERMAX[this.tr.ser] || 300);
      let sig = lim; const j = this.next();
      // a continuous braking pattern toward the stop, like the digital ATC on today's lines, never under 30 along the platform
      if (j >= 0) { const d = (this.ev[j].km - this.km) * 1000; if (d < -40) sig = 0; else sig = Math.min(sig, Math.max(30, Math.floor(Math.sqrt(2 * .5 * (Math.max(0, d) + 50)) * 3.6 / 5) * 5)); }
      const db = (this.hi - this.km) * 1000; if (db < 2000) sig = Math.min(sig, db < (this.hi < this.kmax ? 8 : 30) ? 0 : Math.max(30, Math.floor(Math.sqrt(2 * .55 * db) * 3.6 / 10) * 10)); // the buffer stop at the end of the line
      return sig;
    }
    setNotch(n) { n = Math.max(NMIN, Math.min(this.np, Math.round(n))); if (n === this.notch) return; if (n === EB && this.v > 1) { this.pen.push(['EB', -15]); this.score -= 15; this.say(T.eb, 'bad'); emit('eb', this); } const br = n < 0 || this.notch < 0; this.notch = n; if (this.player) sfx(br ? 'clack' : 'click'); if (n > 0 && this.cut) this.say(T.cut, 'bad'); }
    brk() { return svcBrk(this.v); } // full service brake (B7) at this speed, km/h/s
    setDir(d) { if (this.v > .1) return false; this.dir = d < 0 ? -1 : 1; this.sig = this.calcAtc(); return true; }
    closeDoors() { if (this.state !== 'dwell') return; if (this.stay) { this.say(T.stay, 'bad'); return; } const sim = SK.simSec(); if (wrap(sim - this.sa) < 2) return; const sd = this.sa + Math.max(wrap(sim - this.sa) + 8, 21); if (wrap(sd - this.sd) < 0) { this.sd = sd; this.user = true; } }
    halt(reason) { this.v = 0; this.a = 0; this.notch = EB; emit('crash', { ctl: this, reason }); }
    say(t, kind) { if (this.player) toast(t, kind); }
    arrive(j) { // the train came to rest within reach of a stop
      const e = this.ev[j], err = (this.km - e.km) * 1000, ae = Math.abs(err), sim = SK.simSec(), late = wrap(sim - e.a);
      const ap = ae <= .5 ? 100 : ae <= 1 ? 90 : ae <= 3 ? 75 : ae <= 7 ? 55 : ae <= 15 ? 35 : 15, tp = Math.abs(late) <= 15 ? 30 : Math.abs(late) <= 60 ? 20 : Math.abs(late) <= 180 ? 5 : -10;
      this.score += ap + tp; this.log.push({ st: this.tr.st[e.i][0], err, late, pts: ap + tp });
      const msg = `${this.tr.st[e.i][0]}　停車誤差 ${ae.toFixed(1)} 公尺｜${late > 60 ? '晚 ' + mmss(late) : late < -60 ? '早 ' + mmss(late) : '準點'}（${ap + tp} 分）`;
      this.say(msg, ae <= 3 ? 'good' : ae <= 15 ? '' : 'bad'); sfx(ae <= 3 ? 'good' : 'door');
      this.cur = j; this.state = j === this.ev.length - 1 ? 'end' : 'dwell'; this.sa = sim; this.first = false; this.user = false; this.notch = Math.min(this.notch, -3); this.dir = 1;
      this.sched = e.d; this.sd = this.state === 'end' ? sim + 3600 : this.sa + Math.max(wrap(e.d - this.sa) + 4, 29); emit('arrive', { ctl: this, st: this.log[this.log.length - 1] });
      if (this.mustTurn && this.player) setTimeout(() => this.mustTurn && this.say(T.ends), 2600);
      if (this.state === 'end') { emit('end', this); if (this.player) setTimeout(() => showSum(this), 1800); }
    }
    step(dt) {
      const sim = SK.simSec(); if (this.state === 'end') { this.v = 0; this.acc = 0; return; }
      if (this.state === 'dwell') { this.v = 0; this.acc = 0; if ((this.hold || this.stay) && wrap(this.sd - sim) < 12) { this.sd = sim + 12; this.user = false; } /* the driver has got off: the train waits */ if (this.notch > 0 && !this.warned) { this.warned = 1; this.say(T.doors, 'bad'); }
        if (wrap(sim - (this.sd - 4)) >= 0) { const tn = this.mustTurn && this.turn(true); // doors are shut: away we go
          const early = wrap(this.sched - (this.sd - 4)); if (this.user && early > 10) { const pts = -Math.min(30, Math.round(early / 2)); this.score += pts; this.pen.push(['早發', pts]); this.say(fmt(T.early, { s: mmss(early) }), 'bad'); } else if (!this.user && this.player && !tn) this.say(T.conductor);
          this.done.add(this.cur); this.cur = -1; this.state = 'run'; this.warned = 0; emit('depart', this); }
        return; }
      // ATC: signal from the next stop's braking pattern and the line's speed limit; over it, the brakes come on by themselves
      const sig = this.calcAtc(); if (this.player && this.v > 0 && this.v > sig - 6 && !this.near && !this.noAtc) sfx('atc'); this.near = this.v > sig - 8; this.sig = sig; // chime when closing in on the limit
      if (this.noAtc) this.atcBrk = false; if (atcOn() && !this.noAtc) { if (!this.atcBrk && this.v > sig + 3) { this.atcBrk = true; const sim = SK.simSec(); if (!(Math.abs(wrap(sim - (this.atcT || -1e9))) < 10)) { this.atcT = sim; this.score -= 10; this.pen.push(['ATC', -10]); this.say(T.atc, 'bad'); } emit('atc', this); } if (this.atcBrk && (this.v <= Math.max(0, sig - 3) || this.v < .1)) this.atcBrk = false; }
      else if (this.v > sig + 5 && sig > 0) { this.ot = (this.ot || 0) + dt; if (this.ot > 10) { this.ot = 0; this.score -= 5; this.pen.push(['超速', -5]); this.say(this.noAtc ? '超速（駕駛室的 ATC 開關關著，扣 5 分）' : '超速（ATC 自動煞車已在設定裡關掉，扣 5 分）', 'bad'); } }
      const n = this.notch, v = this.v, aP = ACCP[this.tr.ser] || 2;
      const vc = ACCV[this.tr.ser] || 120; let tgt = n === EB ? -emgBrk(v) : n < 0 ? -svcBrk(v) * -n / 7 : n > 0 && !this.cut ? aP * n / this.np * Math.min(1, vc / Math.max(v, 1)) : 0; if (this.atcBrk) tgt = Math.min(tgt, -svcBrk(v));
      this.a += (tgt - this.a) * (1 - Math.exp(-dt / (tgt < this.a ? .7 : .5))); // brakes and motors take a moment to build up
      const res = v > 0 ? .04 + .0000055 * v * v : 0; let acc = this.a - res; if (v <= 0 && acc < 0) acc = 0; const was = v;
      this.v = Math.max(0, v + acc * dt); if (was > 0 && this.v === 0) this.a = 0; this.acc = this.v > 0 || acc > 0 ? acc : 0;
      const dk = this.dir * (was + this.v) / 2 / 3600 * dt; this.km += dk;
      if (this.km >= this.hi) { this.km = this.hi; if (this.v > 8) { this.score -= 100; this.pen.push(['車擋', -100]); this.say(T.buffer, 'bad'); emit('crash', { ctl: this, reason: 'buffer' }); } this.v = 0; this.a = 0; }
      if (this.km <= this.lo) { this.km = this.lo; if (this.v > 0) this.say(T.back, 'bad'); this.v = 0; this.a = 0; }
      // missed a stop altogether
      const j = this.next(); if (j >= 0 && this.dir > 0 && (this.km - this.ev[j].km) * 1000 > 400) { this.done.add(j); this.score -= 50; this.pen.push(['過站', -50]); this.log.push({ st: this.tr.st[this.ev[j].i][0], miss: 1, pts: -50 }); this.say(fmt(T.miss, { st: this.tr.st[this.ev[j].i][0] }), 'bad'); sfx('bad'); emit('miss', this); }
      // came to rest: at a platform, short of it, past it, or out in the country
      if (was > 0 && this.v === 0) { const k = this.next(); if (k >= 0) { const err = (this.km - this.ev[k].km) * 1000, ae = Math.abs(err);
          if (ae <= 30) this.arrive(k); else if (err > 0 && err < 600) this.say(fmt(T.over, { m: ae.toFixed(0) }), 'bad'); else if (err < 0 && ae < 1000) this.say(fmt(T.under, { m: ae.toFixed(0) })); } }
      emit('tick', this);
    }
    pos() {
      const at = this.state !== 'run', e = at ? this.ev[this.cur] : null, j = this.next(), nx = j >= 0 ? this.ev[j] : null;
      const w = this.sw; return { ll: locate(this.P, w && (this.tw ? this.km < w.km : this.km > w.km) ? w.km : this.km), km: this.km, kmh: Math.round(this.v), stop: at && e ? this.tr.st[e.i][0] : null, ni: nx ? nx.i : null, arr: nx ? nx.a : null,
        sa: at ? this.sa : undefined, sd: at ? this.sd : undefined, first: at && this.first ? 1 : 0, last: this.state === 'end' ? 1 : 0, drv: 1, ...(this.sw ? { tw: this.tw, rv: this.sw.out ? this.tw : !this.tw } : null) };
    }
  }

  // ---------- registry, and the wrapped position lookups ----------
  const CTL = new Map(); let player = null, raf = 0, lastT = 0;
  // ---------- coupled sets: はやぶさ+こまち (E5+E6), やまびこ+つばさ (E2/E5+E3/E8) ----------
  // The timetable lists the two halves as separate trains. They are the same train wherever both stop at the same times,
  // the mini on the Tokyo side: going toward Tokyo it leads, going away from Tokyo the big set leads.
  const MINI = ['E6', 'E8', 'E3'], BIG = ['E5', 'H5', 'E2'];
  const sameStop = (x, y) => x && y && x[0] === y[0] && ((x[1] != null && x[1] === y[1]) || (x[2] != null && x[2] === y[2]));
  const shared = (a, b) => { const m = new Map(a.st.map(x => [x[0], x])); return b.st.filter(y => sameStop(m.get(y[0]), y)).map(y => y[0]); };
  let MATES = null;
  const mateOf = tr => {
    if (!MATES) { MATES = new Map(); const all = SK.TRAINS ? SK.TRAINS() : [], bigs = all.filter(t => BIG.includes(t.ser));
      const at = new Map(), put = (k, b) => { const L = at.get(k); L ? L.push(b) : at.set(k, [b]); }; for (const b of bigs) for (const x of b.st) { if (x[1] != null) put(x[0] + 'a' + x[1], b); if (x[2] != null) put(x[0] + 'd' + x[2], b); } // who is where, and when
      for (const m of all) { if (!MINI.includes(m.ser)) continue; let best = null, bn = 1; const c = new Set(); for (const x of m.st) { for (const b of x[1] != null && at.get(x[0] + 'a' + x[1]) || []) c.add(b); for (const b of x[2] != null && at.get(x[0] + 'd' + x[2]) || []) c.add(b); }
        for (const b of bigs) { if (!c.has(b)) continue; const n = shared(m, b).length; if (n > bn) { bn = n; best = b; } }
        if (best && !MATES.has(best)) { MATES.set(m, best); MATES.set(best, m); } } }
    return MATES.get(tr) || null; };
  const upbound = tr => { const S = SK.S || {}, a = S[tr.st[0][0]], b = S[tr.st[tr.st.length - 1][0]]; return !!(a && b && b.ll[0] < a.ll[0]); };
  // coupled right now: both halves in service at the same spot. lead: this half runs in front
  const pairNow = (tr, p) => { const m = mateOf(tr); if (!m) return null; p = p || SK.posOf(tr); const q = SK.posOf(m);
    if (!p || !q || p.dead || q.dead || !p.ll || !q.ll) return null; if (Math.hypot(p.ll[0] - q.ll[0], (p.ll[1] - q.ll[1]) * .82) > .0025) return null;
    const up = upbound(tr); return { mate: m, lead: MINI.includes(tr.ser) ? up : !up, p, q }; };
  SK.mateOf = mateOf; SK.pairNow = pairNow;

  // a driven half carries its coupled partner along with it, until the two split
  const RIDE = new Map();
  const ridePos = (m, R) => { const c = R.c, q = c.pos(), o = Object.assign({}, q); o.km = q.km + R.dk; delete o.tw; delete o.rv; if (SK.swPos && m.path && m.path.sw) { o.tw = o.km > m.path.sw.km; SK.swPos(m, o); }
    if (q.ni != null) { const nm = c.tr.st[q.ni][0], k = m.st.findIndex(x => x[0] === nm); o.ni = k >= 0 ? k : null; } return o; };
  const ctlOf = tr => CTL.get(tr) || (RIDE.get(tr) || {}).c || null;
  SK.posOf = tr => { const c = CTL.get(tr); if (c) return c.pos(); const R = RIDE.get(tr); return R ? ridePos(tr, R) : base(tr); };
  if (baseAt) SK.posAt = (tr, t) => { const c = ctlOf(tr); if (!c) return baseAt(tr, t); const R = RIDE.get(tr), q = R ? ridePos(tr, R) : c.pos(); q.kmh = Math.max(0, Math.round(c.v + c.acc * (t - SK.simSec()))); return q; };
  function addRider(c) { const pr = pairNow(c.tr, base(c.tr)); if (!pr || CTL.has(pr.mate) || RIDE.has(pr.mate)) return;
    const names = new Set(shared(c.tr, pr.mate)), ks = c.ev.filter(e => names.has(c.tr.st[e.i][0])).map(e => e.km); if (!ks.length) return;
    RIDE.set(pr.mate, { c, dk: pr.q.km - c.km, lo: Math.min(...ks), hi: Math.max(...ks) }); }
  function dropRiders(c, split) { for (const [m, R] of RIDE) if (R.c === c && (!split || (c.state === 'run' && (c.km < R.lo - .4 || c.km > R.hi + .4)))) RIDE.delete(m); }
  function take(tr, o = {}) {
    if (CTL.has(tr) || RIDE.has(tr)) { const c = ctlOf(tr); if (o.player) setPlayer(c); return c; } // a coupled half is driven from its partner's controller
    const p0 = base(tr); if (!p0) return { err: '這班車現在不在路上' }; if (p0.dead) return { err: '這班車正在回送或停放在車輛基地，等它開始載客再來開' };
    if (p0.stop && (p0.last || p0.svc === 'post')) return { err: '這班車已經到終點了，換一班還在路上的車吧' };
    const c = new Ctl(tr, o); CTL.set(tr, c); addRider(c); if (o.player) setPlayer(c); emit('take', c); loop(); return c;
  }
  function release(tr) { if (!CTL.has(tr) && RIDE.has(tr)) tr = RIDE.get(tr).c.tr; const c = CTL.get(tr); if (!c) return; CTL.delete(tr); dropRiders(c); if (c === player) { player = null; hud(false); } emit('release', c); }
  const ladder = np => { const ol = D.querySelector('.ns'); if (+ol.dataset.np === np) return; ol.dataset.np = np; const ns = []; for (let n = np; n >= NMIN; n--) ns.push(`<li data-n="${n}" class="${n > 0 ? 'p' : n === EB ? 'e' : n < 0 ? 'b' : ''}">${nLabel(n)}</li>`); ol.innerHTML = ns.join(''); D.classList.toggle('np13', np > 8); };
  function setPlayer(c) { player = c; c.player = true; mkHud(); ladder(c.np); hud(true); const R = SK.rate && SK.rate(); if (R < 0 && SK.setRate) SK.setRate(1); if (!seenHelp()) setTimeout(() => toast(HELP, '', 7000), 600); }
  const RAF = f => (window.SKRAF || requestAnimationFrame)(f);
  function loop() { if (raf) return; lastT = performance.now(); const f = t => { const dt = Math.max(0, Math.min(.1, (t - lastT) / 1000)); lastT = t; const R = SK.rate ? SK.rate() : 1;
      if (player && R < 0 && SK.setRate) { SK.setRate(1); toast(T.ff); } // the train can't run its own physics backwards; fast-forward runs it faster
      if (R !== 0) { const ds = dt * Math.max(1, R); // with the clock fast-forwarded, the driven trains run that much faster too
        for (const c of CTL.values()) { // fine steps so a hard brake near the platform lands where it should
          const n = Math.max(1, Math.ceil(ds / (R > 1 ? .05 : .02))); for (let i = 0; i < n; i++) c.step(ds / n); dropRiders(c, true); } }
      if (player) { hud(true); updHud(); } raf = CTL.size ? RAF(f) : 0; }; raf = RAF(f); }

  // ---------- player HUD (messages sit low, under the cab's instrument screen, so they never cover the view ahead) ----------
  const HELP = '操作：左手的制動桿往外轉是煞車、轉回「運轉」放開；右手的主控桿往自己拉是加速，一格一格拉。鍵盤 ↑↓ 推拉，空白鍵緊急煞車，Enter 關門，R 前進／後退。停在月台中央的停止位置，誤差越小分數越高！';
  const seenHelp = () => { try { if (localStorage.getItem('si_drvhelp')) return true; localStorage.setItem('si_drvhelp', '1'); } catch (e) { } return false; };
  let D = null;
  function mkHud() {
    if (D) return;
    const css = document.createElement('style');
    css.textContent = `#drv{position:fixed;inset:0;z-index:24;pointer-events:none;font-variant-numeric:tabular-nums}#drv:not(.on) :is(.dp,.lv,.gg,.door,.sum){display:none!important}
#drv .dp{position:absolute;top:var(--dpt,44px);left:var(--dpl,8px);right:8px;background:var(--g);color:var(--tx);border:1px solid var(--ln);border-radius:0 0 14px 14px;padding:5px 12px 6px;box-shadow:var(--gs);display:flex;flex-wrap:wrap;align-items:center;gap:0 10px;line-height:1.2;white-space:nowrap}
.h3.dv .t3{border-radius:14px 14px 0 0;border-bottom-color:transparent}.h3.dv .st{display:none}
.dvw #drv .dp{right:auto;border-radius:14px;min-height:var(--dph)}.wd .h3.dv .t3{border-radius:14px;border-color:var(--ln)}
#drv .r1{display:flex;align-items:baseline;gap:3px}#drv .v{font-size:30px;font-weight:900;line-height:1.1;min-width:52px;text-align:right}#drv .r1 small{color:var(--tx2);font-size:10.5px}
#drv .nt{font-size:17px;line-height:28px;min-width:38px;text-align:center;font-weight:900;padding:0 6px;border-radius:8px;background:#ffffff1f}#drv .nt.p{background:#1f8a4d}#drv .nt.b{background:#a86f06}#drv .nt.e{background:#d0342a}
#drv .atc{position:relative;display:flex;flex-direction:column;align-items:center;font-size:10px;font-weight:700;color:var(--tx2)}#drv .atc b{font-size:16px;line-height:1.15;color:#ffc02e}#drv .atc .z{color:#ff7565}#drv .atc i{position:absolute;top:-1px;font-style:normal;font-size:10px;line-height:14px;padding:0 5px;border-radius:5px;background:#d0342a;color:#fff;display:none}#drv .atc i.on{display:block}
#drv .r2{flex:1;border-left:1px solid var(--ln);padding-left:10px;overflow:hidden}#drv .r2>*{overflow:hidden;text-overflow:ellipsis}
#drv .nx{font-size:13px;color:#d5e0ed}#drv .nx b{color:#fff;font-size:15px;margin-right:5px}#drv .tt{font-size:11.5px;color:var(--tx2)}#drv .ok{color:#4fe08f}#drv .lt{color:#ffa06e}#drv .sc{color:#ffdc85;margin-left:6px}
#drv .cv{order:9;flex:1 0 100%;margin-top:4px;padding-top:4px;border-top:1px solid var(--ln);font-size:12.5px;color:#d5e0ed}
#drv .lv{position:absolute;right:8px;bottom:calc(var(--bb) + 44px);width:60px;display:flex;flex-direction:column;gap:4px;align-items:stretch;pointer-events:auto;touch-action:none}
#drv.l .lv{right:auto;left:8px}#drv.l .gg{left:80px;right:8px}
#drv .lv button{height:38px;padding:0;font-size:15px}
#drv .lv .eb{background:#d0342a;border-color:#ffffff40;font-size:14px;font-weight:800}#drv .lv .dir{font-size:13px;height:34px}#drv .lv .dir.r{background:#a86f06}
#drv .ns{list-style:none;margin:0;padding:3px;background:var(--g);border:1px solid var(--ln);border-radius:12px;display:flex;flex-direction:column;gap:1px}
#drv .ns li{height:14px;line-height:14px;font-size:11px;font-weight:800;text-align:center;color:#8aa0bb;border-radius:5px;cursor:pointer}
#drv.np13 .ns li{height:10.5px;line-height:10.5px;font-size:9.5px}#drv .ns li.p{color:#7fe0a6}#drv .ns li.b{color:#ffd57a}#drv .ns li.e{color:#ff8a80}#drv .ns li.on{background:#fff;color:#0b1626}
#drv .gg{position:absolute;left:8px;right:76px;bottom:calc(var(--bb) + 46px);max-width:420px;margin:0 auto;background:var(--g);color:var(--tx);border:1px solid var(--ln);border-radius:12px;padding:5px 10px 8px;display:none}#drv .gg.on{display:block}
#drv .gg .gt{font-size:12.5px;display:flex;align-items:baseline}#drv .gg .gt b{margin-left:auto;font-size:15px}
#drv .gg .bar{position:relative;height:10px;margin-top:4px;border-radius:5px;background:#ffffff24;overflow:hidden}#drv .gg .bar i{position:absolute;top:0;bottom:0;left:50%;width:2px;background:#ffc02e}#drv .gg .bar s{position:absolute;top:1px;bottom:1px;width:22px;margin-left:-11px;border-radius:4px;background:#3ddc84}
#drv .door{position:absolute;left:50%;bottom:calc(var(--bb) + 46px);transform:translateX(-50%);height:42px;padding:0 20px;background:var(--blue);font-size:15px;font-weight:800;pointer-events:auto;display:none}#drv .door.on{display:block}#drv .door:disabled{opacity:.6}
#drv .tst{position:absolute;left:8px;right:76px;bottom:calc(var(--bb) + 46px);margin:0 auto;width:fit-content;max-width:440px;box-sizing:border-box;background:#0b1728ec;color:#fff;border:1px solid var(--ln);border-radius:12px;padding:6px 12px;font-size:13px;line-height:1.45;font-weight:600;text-align:center;opacity:0;transition:opacity .25s}#drv.l .tst{left:76px;right:8px}#drv .tst.on{opacity:1}#drv .tst.good{background:#0f5a32ee}#drv .tst.bad{background:#8a1f17ee}#drv .gg.on~.tst,#drv .door.on~.tst{bottom:calc(var(--bb) + 102px)}
/* in the cab the handles do the work: only 緊急 stays, in the bottom row, and messages move up against the sky, clear of the handles and the track */
#drv.hl .lv :is(.up,.ns,.dn,.dir){display:none}#drv.hl .lv{bottom:22px;width:66px}#drv.hl .lv .eb{height:44px}
#drv.hl :is(.gg,.door,.tst){bottom:auto;top:calc(var(--th) + 8px)}#drv.hl :is(.gg,.tst),#drv.hl.l :is(.gg,.tst){left:8px;right:108px}#drv.hl .door{height:38px;left:8px;transform:none;padding:0 14px;white-space:nowrap}.dvw #drv .cv{flex:0 0 auto;margin:0;padding:0 0 0 10px;border:0;border-left:1px solid var(--ln)}.dvw #drv.hl .gg{left:auto;right:108px;width:240px}#drv.hl .gg.on~.tst,#drv.hl .door.on~.tst{bottom:auto;top:calc(var(--th) + 62px)}
/* away from the cab, walking through the train: the driving controls are put away, one button takes you back to the seat */
#drv .bk{display:none;position:absolute;right:8px;bottom:calc(var(--bb) + 46px);height:44px;padding:0 16px;font-size:14px;font-weight:800;border-radius:12px;border:1px solid var(--ln);background:var(--blue);color:#fff;box-shadow:var(--gs);pointer-events:auto}#drv.l .bk{right:auto;left:8px}@media(max-height:560px){#drv .bk{right:108px}}
#drv.aw.on .bk{display:block}#drv.aw :is(.lv,.gg,.door){display:none!important}#drv.aw .tst{bottom:calc(var(--bb) + 176px);right:108px}
#drv .sum{position:absolute;inset:0;display:none;align-items:center;justify-content:center;background:#0007;pointer-events:auto;padding:12px}#drv .sum.on{display:flex}
#drv .sum .bx{width:100%;max-width:380px;max-height:100%;overflow:auto;background:var(--card);color:var(--cardink);border-radius:16px;padding:14px 16px;box-shadow:0 8px 30px #000a}
#drv .sum h2{margin:0;font-size:18px}#drv .sum .rk{display:flex;align-items:center;gap:12px;margin:8px 0}#drv .sum .rk b{font-size:54px;line-height:1;color:var(--red)}#drv .sum .rk span{font-weight:800}
#drv .sum table{width:100%;border-collapse:collapse;font-size:13px}#drv .sum td,#drv .sum th{padding:4px 2px;border-top:1px solid #e1d8c2;text-align:right}#drv .sum td:first-child,#drv .sum th:first-child{text-align:left}
#drv .sum .ft{display:flex;gap:8px;margin-top:12px}#drv .sum .ft button{flex:1;height:42px;border-radius:12px;font-weight:800;background:#e4dcc8;color:#444}#drv .sum .ft .x{background:var(--red);color:#fff}
@media (max-width:380px){#drv .dp{gap:0 8px;padding:5px 10px 6px}#drv .r1 small{display:none}#drv .sc{margin-left:4px}}@media (max-height:620px){#drv .lv button{height:32px}#drv .ns li{height:11px;line-height:11px;font-size:9.5px}}@media (max-height:520px){#drv .ns{display:none}}`;
    document.head.appendChild(css);
    D = document.createElement('div'); D.id = 'drv';
    D.innerHTML = `<div class="dp" aria-live="off"><div class="r1"><b class="v">0</b><small>km/h</small></div><span class="nt">N</span><div class="atc"><span>ATC</span><b class="ac">0</b><i class="ab">自動煞車</i></div><div class="r2"><div class="nx"></div><div class="tt"></div></div></div>
<div class="lv" role="group" aria-label="操作桿"><button class="up" aria-label="操作桿往加速">▲</button><ol class="ns"></ol><button class="dn" aria-label="操作桿往煞車">▼</button><button class="eb" aria-label="緊急煞車">緊急</button><button class="dir" aria-label="切換前進後退">前進</button></div>
<div class="gg"><div class="gt"><span class="gl">停止位置</span><b class="gd"></b></div><div class="bar"><i></i><s></s></div></div>
<button class="door">關門發車</button><button class="bk">回駕駛座</button><div class="tst" role="status"></div>
<div class="sum" role="dialog" aria-modal="true" aria-label="駕駛成績"><div class="bx"></div></div>`;
    document.body.appendChild(D);
    const q = s => D.querySelector(s);
    q('.up').onclick = () => player && player.setNotch(player.notch === EB ? -7 : player.notch + 1);
    q('.dn').onclick = () => player && player.setNotch(player.notch <= -7 ? EB : player.notch - 1);
    q('.eb').onclick = () => player && player.setNotch(EB);
    q('.dir').onclick = () => { if (!player) return; if (!player.setDir(-player.dir)) toast('要先完全停下來才能切換前進／後退', 'bad'); };
    q('.door').onclick = () => { if (player && !player.turn()) player.closeDoors(); }; q('.bk').onclick = () => window.__3d && window.__3d.setMode(3);
    // tap or slide along the notch ladder
    const ol = q('.ns'); let drag = false; const at = e => { const li = document.elementFromPoint(e.clientX, e.clientY); if (li && li.dataset && li.dataset.n != null && player) player.setNotch(+li.dataset.n); };
    ol.addEventListener('pointerdown', e => { drag = true; ol.setPointerCapture(e.pointerId); at(e); e.preventDefault(); }); ol.addEventListener('pointermove', e => { if (drag) at(e); }); ['pointerup', 'pointercancel'].forEach(t => ol.addEventListener(t, () => { drag = false; }));
    addEventListener('keydown', e => {
      if (!player || !D.classList.contains('on') || /input|textarea|select/i.test((e.target && e.target.tagName) || '') || document.querySelector('#sett.on')) return;
      const cam = window.__3d && window.__3d.cam ? window.__3d.cam() : null; if (cam && cam.mode === 5) return; // walking around inside a car uses the same keys
      const k = e.key.toLowerCase(); let used = true;
      if (k === 'arrowup' || k === 'w') q('.up').onclick(); else if (k === 'arrowdown' || k === 's') q('.dn').onclick(); else if (k === ' ') q('.eb').onclick(); else if (k === 'enter') q('.door').onclick(); else if (k === 'r') q('.dir').onclick(); else if (k === 'n') player.setNotch(0); else used = false;
      if (used) { e.preventDefault(); e.stopPropagation(); } }, true);
    (window.SISET_HOOKS = window.SISET_HOOKS || []).push(() => D.classList.toggle('l', !!SET().drvL)); D.classList.toggle('l', !!SET().drvL);
  }
  let layK = '', layT = 0; // the layout is measured again only when something was switched and now and then, not on every frame: measuring makes the browser lay out the page at once
  function hud(on) { if (!D) return; const v3 = document.getElementById('v3d'); D.classList.toggle('on', !!on && !!v3 && v3.classList.contains('on')); { const c = window.__3d && window.__3d.cam ? window.__3d.cam() : null; D.classList.toggle('aw', !!c && c.mode === 5); } const k = D.className, t = performance.now(); if (window.__3dLay && (!on || k !== layK || t - layT > 400)) { layK = k; layT = t; window.__3dLay(); } }
  let tT = 0;
  function toast(t, kind = '', ms) { if (!D) mkHud(); const e = D.querySelector('.tst'); e.textContent = t; e.className = 'tst on ' + (kind || ''); clearTimeout(tT); tT = setTimeout(() => e.classList.remove('on'), ms || Math.max(2600, t.length * 110)); if (kind === 'bad') sfx('bad'); }
  function updHud() {
    const c = player; if (!c || !D || !D.classList.contains('on')) return; const q = s => D.querySelector(s), sim = SK.simSec();
    q('.v').textContent = Math.round(c.v); const nt = q('.nt'); nt.textContent = nLabel(c.notch); nt.className = 'nt ' + (c.notch > 0 ? 'p' : c.notch === EB ? 'e' : c.notch < 0 ? 'b' : '');
    const ac = q('.ac'); ac.textContent = c.noAtc ? '關' : c.state === 'run' ? (c.sig ? c.sig : '停止') : '—'; ac.classList.toggle('z', c.state === 'run' && (!c.sig || c.v > c.sig - 6)); q('.ab').classList.toggle('on', c.atcBrk);
    D.querySelectorAll('.ns li').forEach(li => li.classList.toggle('on', +li.dataset.n === c.notch));
    const dir = q('.dir'); dir.textContent = c.dir > 0 ? '前進' : '後退'; dir.classList.toggle('r', c.dir < 0);
    const j = c.state === 'run' ? c.next() : c.cur, e = j >= 0 ? c.ev[j] : null, nm = e ? c.tr.st[e.i][0] : '';
    const sc = `<span class="sc">得分 ${c.score}</span>`;
    if (c.state === 'end') { q('.nx').innerHTML = `終點 <b>${nm}</b> 到了`; q('.tt').innerHTML = sc; }
    else if (c.state === 'dwell') { const left = wrap(c.sched - sim); q('.nx').innerHTML = `停靠 <b>${nm}</b>`; q('.tt').innerHTML = `發車 ${SK.hm(c.sched)}　${left > 0 ? '還有 ' + mmss(left) : '<span class="ok">可以發車</span>'}${sc}`; }
    else if (e) { const d = (e.km - c.km), dl = wrap(sim - e.a); q('.nx').innerHTML = `<b>${nm}</b>${d >= 1 ? d.toFixed(1) + ' km' : Math.round(d * 1000) + ' m'}`; q('.tt').innerHTML = `${SK.hm(e.a)} 到　<span class="${dl > 60 ? 'lt' : 'ok'}">${dl > 60 ? '晚 ' + mmss(dl) : '準點'}</span>${sc}`; }
    else { q('.nx').textContent = ''; q('.tt').innerHTML = sc; }
    // stopping gauge over the last stretch: green block is the train, yellow line the stop marker; ±50 m across
    const gg = q('.gg'), dm = e && c.state === 'run' ? (e.km - c.km) * 1000 : null;
    if (dm != null && dm < 800 && dm > -300) { gg.classList.add('on'); const a = Math.abs(dm); q('.gd').textContent = a < .05 ? '剛好' : (dm > 0 ? '還有 ' : '超過 ') + (a < 10 ? a.toFixed(2) : a.toFixed(0)) + ' m'; q('.gd').style.color = a <= 1 ? '#3ddc84' : a <= 30 ? '#ffe08a' : '#fff'; q('.bar s').style.left = (50 - Math.max(-50, Math.min(50, dm)) ) + '%'; }
    else gg.classList.remove('on');
    const door = q('.door'); door.classList.toggle('on', c.state === 'dwell'); door.disabled = c.state !== 'dwell' || !!c.user || wrap(sim - c.sa) < 2; door.textContent = c.user ? '關門中…' : c.mustTurn ? '換到另一頭' : '關門發車';
  }
  function showSum(c) {
    if (!D || c !== player) return; const n = c.log.filter(x => !x.miss).length || 1, avg = c.log.reduce((s, x) => s + (x.miss ? 0 : x.pts), 0) / n + c.pen.reduce((s, x) => s + x[1], 0) / n;
    const rk = avg >= 110 ? 'S' : avg >= 90 ? 'A' : avg >= 65 ? 'B' : avg >= 40 ? 'C' : 'D';
    const rows = c.log.map(x => x.miss ? `<tr><td>${x.st}</td><td colspan="2">過站不停</td><td>${x.pts}</td></tr>` : `<tr><td>${x.st}</td><td>${Math.abs(x.err).toFixed(1)} m</td><td>${Math.abs(x.late) <= 60 ? '準點' : (x.late > 0 ? '晚 ' : '早 ') + mmss(x.late)}</td><td>${x.pts}</td></tr>`).join('');
    const pen = c.pen.length ? `<p style="font-size:12px;margin:8px 0 0">扣分：${Object.entries(c.pen.reduce((o, [k, v]) => (o[k] = (o[k] || 0) + v, o), {})).map(([k, v]) => `${k} ${v}`).join('、')}</p>` : '';
    const bx = D.querySelector('.sum .bx'); bx.innerHTML = `<h2>${c.tr.kana} ${c.tr.no}號 駕駛成績</h2><div class="rk"><b>${rk}</b><span>評等<br><small>總分 ${c.score}</small></span></div>
<table><tr><th>車站</th><th>停車誤差</th><th>時間</th><th>分數</th></tr>${rows}</table>${pen}<div class="ft"><button class="k">留在這裡</button><button class="x">結束駕駛</button></div>`;
    const sm = D.querySelector('.sum'); sm.classList.add('on'); bx.querySelector('.k').onclick = () => sm.classList.remove('on'); bx.querySelector('.x').onclick = () => { sm.classList.remove('on'); release(c.tr); window.__3d && window.__3d.drvUI && window.__3d.drvUI(); };
  }

  window.SKDRV = { take, release, get: ctlOf, all: () => [...CTL.values()], player: () => player, pos: tr => { const c = CTL.get(tr); if (c) return c.pos(); const R = RIDE.get(tr); return R ? ridePos(tr, R) : null; }, mateOf, pairNow, on, toast, steps, label: nLabel, EB, NMIN, NMAX };
})();
