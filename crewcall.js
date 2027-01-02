// The emergency button in the toilets: a member of staff (always a woman) walks down the car to that door, knocks, asks if you are all right, is there when the door
// opens, and goes back once you have answered. She moves in the frame of the car the toilet is in and is drawn with that car.
import { Walker, FolkWalker, prep } from './body.js?v=25';
import { FOLK } from './folk.js?v=10';
const SIZE = .95, SP = 1.55, WAIT = 22, wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), cl = v => Math.max(0, Math.min(1, v));
export const T = { call: '已按下非常按鈕，站務員正在過來', cancel: '已取消，站務員不過來了', here: '站務員已經在門外了', ask: '站務員敲門：「請問您還好嗎？」', ask2: '站務員又敲了敲門：「您聽得到嗎？還好嗎？」', met: '站務員：「剛才是您按的嗎？還好嗎？」', open: '站務員：「不好意思，我開門確認一下。」', helped: '站務員：「門開了，請慢慢來。還好嗎？」', bye: '站務員：「好的，有需要請再按按鈕。」', empty: '站務員看了看，裡面沒有人，按鈕已復位', fine: '我沒事，謝謝', help: '請幫我開門' };
// api: { msg(text), ask(text or null, withHelp), knock(gain), blocked(v, x, z, I), openDoor(st), CL, F }
export class CrewCall { constructor(api) { this.a = api; this.c = null; this.W = null; }
  // the button was pressed in room st of car I (index ci)
  press(cs, ci, I, st) { this.last = performance.now(); const c = this.c; if (c && c.cs === cs && c.ci === ci && c.st === st) { if (c.ph === 'at') { this.a.msg(T.here); return; } if (c.ph === 'call' || c.ph === 'walk') { this.a.msg(T.cancel); this.leave(c); return; } st.sos = 1; c.ph = 'walk'; c.t = 0; this.a.msg(T.call); return; } // pressed again: before she is there it calls her off; while she is leaving she turns round
    const v = I.v; if (c) { c.st.sos = 0; if (c.cs !== cs || c.ci !== ci) this.end(); } const s = Math.sign(st.R.dX) || 1, crew = v.crew && v.crew.t === -s, x0 = crew ? v.crew.x + s * .45 : -s * (this.a.CL / 2 + 2.4); st.sos = 1; this.a.msg(T.call); this.a.ask(null);
    this.c = { cs, ci, I, st, v, ph: c && this.c ? 'walk' : 'call', t: 0, x: this.c ? this.c.x : x0, z: this.c ? this.c.z : 0, x0, n: 0, kt: 9, hold: 0, bow: 0, k: 0, yaw: this.c ? this.c.yaw : 0 }; }
  get active() { return !!this.c; }
  near(ci, x, z, dx, dz) { const c = this.c; return !!c && this.W && c.ci === ci && Math.abs(c.x - x) < dx && Math.abs(c.z - z) < dz; } // so the automatic doors open for her too
  answer(k) { const c = this.c; if (!c || c.ph !== 'at') return; if (k === 'help') { this.a.openDoor(c.st); c.t = 0; c.said = T.helped; this.a.ask(T.helped, false); return; } this.a.msg(T.bye); this.leave(c); }
  leave(c) { c.st.sos = 0; c.ph = 'bye'; c.t = 0; this.a.ask(null); }
  end() { if (this.c) this.c.st.sos = 0; this.c = null; if (this.W) { this.W.dispose(); this.W = null; } this.a.ask(null); }
  zAt(v, x) { const u = v.parts.some(p => Math.sign(p.x) === Math.sign(x)) ? cl((10.9 - Math.abs(x)) / .8) : 1; return v.zAis * u * u * (3 - 2 * u); } // along the aisle and the passage behind the glass door, then to the middle of the gangway
  blocks(ci, x, z, x0, z0) { const c = this.c; if (!c || !this.W || !this.W.P.G.visible || c.ci !== ci) return false; const d = Math.hypot(x - c.x, z - c.z); return d < .36 && d < Math.hypot(x0 - c.x, z0 - c.z); } // you do not walk through her
  // S: the player's state in the car, inside: whether they are in the calling room
  step(cs, S, dt) { const c = this.c; if (!c) return; const now = performance.now(); if (c.cs !== cs || c.cs.crId || Math.abs(S.ci - c.ci) > 1 || (this.last && now - this.last > 1500)) { this.last = now; this.end(); return; } this.last = now; c.t += dt; const { v, st, I } = c, R = st.R, same = S.ci === c.ci, px = S.p.x, pz = S.p.z, inn = same && this.a.inRoom(R, px, pz), tx = R.dX, tz = v.zAis - R.sd * .16;
    if (!this.W) { if (!FOLK.M && !prep('s')) return; this.W = FOLK.M ? new FolkWalker(SIZE) : new Walker('s', SIZE); I.g.add(this.W.P.G); this.a.warm(this.W.P.G); } const G = this.W.P.G;
    let vx = 0, yaw = c.yaw, look = null; const eye = same ? S.p : null, go = to => { const d = to - c.x, dir = Math.sign(d); if (same && !inn && Math.abs(pz - c.z) < .5 && (px - c.x) * dir > 0 && Math.abs(px - c.x) < .75 && c.hold < 3.5) { c.hold += dt; look = eye; yaw = dir > 0 ? -Math.PI / 2 : Math.PI / 2; return false; } // you are in her way: she waits a moment
      if (c.hold > 0 && !(c.hold >= 3.5 && Math.abs(px - c.x) < .75)) c.hold = 0; yaw = dir > 0 ? -Math.PI / 2 : Math.PI / 2; if (Math.abs(wrap(yaw - (this.W.y ?? yaw))) > .9) return false; if (this.a.shut && this.a.shut(I, c.x, dir)) return false; /* the door is still opening */ const s = Math.min(Math.abs(d), SP * dt); c.x += dir * s; vx = SP; c.z += (this.zAt(v, c.x) - c.z) * (1 - Math.exp(-dt * 6)); return Math.abs(d) <= SP * dt + 1e-4; };
    if (c.ph === 'call') { G.visible = false; if (c.t > 2.2) { c.ph = 'walk'; c.t = 0; c.z = this.zAt(v, c.x); } return; } G.visible = this.a.gl2;
    if (c.ph === 'walk') { if (go(tx)) { c.ph = 'at'; c.t = 0; c.kt = -.45; c.n = 1; c.said = null; } }
    else if (c.ph === 'at') { c.z += (tz - c.z) * (1 - Math.exp(-dt * 5)); const op = st.o > .5, out = same && !inn, gone = !inn && (!same || Math.hypot(px - c.x, pz - c.z) > 4.5); yaw = out && !gone && !op ? Math.atan2(-(px - c.x), -(pz - c.z)) : R.sd > 0 ? Math.PI : 0; look = eye && (op || out) ? eye : null; c.kt += dt;
      if (gone) { if (c.t > 2.4) { if (same) this.a.msg(T.empty); this.leave(c); } }
      else { const say = (t, h) => { if (c.said !== t) { c.said = t; this.a.ask(t, h); } }; const told = c.said === T.helped || c.said === T.open; if (told || out || op) { if (!told) say(out ? T.met : T.helped, false); if (c.t > (told ? 25 : 45)) { this.a.msg(T.bye); this.leave(c); } }
        else { if (c.kt >= 0 && c.kt < 3 && !c.said) say(T.ask, true); if (c.t > WAIT * c.n) { c.n++; if (c.n <= 3) { c.kt = -.2; say(T.ask2, true); } else { this.a.openDoor(st); say(T.open, false); c.t = 0; } } } }
      const kn = !out && !op && c.said !== T.helped && c.said !== T.open && c.kt > -.45 && c.kt < 1.35; c.k += ((kn ? 1 : 0) - c.k) * (1 - Math.exp(-dt * 9)); const b = kn && c.kt > 0 ? Math.floor(c.kt / .3) : -1; if (b >= 0 && b < 3 && b !== c.kb) this.a.knock(inn ? 1 : .6); c.kb = b; c.tap = b >= 0 && b < 3 ? Math.max(0, Math.sin((c.kt / .3 % 1) * Math.PI)) ** 2 : 0; }
    else if (c.ph === 'bye') { const B = 1.7; c.k *= Math.exp(-dt * 9); c.tap = 0; if (c.t < B) { c.bow = Math.sin(cl(c.t / B) * Math.PI) ** .7 * (Math.abs(c.x - tx) < .3 ? 1 : 0); } else { c.bow = 0; if (go(c.x0)) { this.end(); return; } } }
    if (c.said !== c.s0) { c.s0 = c.said; c.tk = c.said ? Math.min(3.6, .7 + (Array.isArray(c.said) ? String(c.said[0]) : String(c.said)).length * .085) : 0; } c.tk = Math.max(0, (c.tk || 0) - dt); // her mouth moves as long as the line takes to say
    c.yaw = yaw; this.W.update({ talk: c.tk > 0, x: c.x, z: c.z, floor: this.a.F, yaw, v: vx, look, knock: c.k, tap: c.tap, bow: c.bow }, dt); } }
