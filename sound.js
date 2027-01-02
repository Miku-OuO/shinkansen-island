// 列車行駛音效：全部在瀏覽器即時合成，沒有用任何錄音。three3d.js 每一格把車速、車種、所在位置交給 frame()，這裡只負責聲音。
//
// Every source gets its own band, so nothing covers anything else and a phone speaker (weak below roughly 500 Hz) still plays all of them:
//   body   100-300 Hz   air around the bogies and floor boom
//   motor  narrow tones inverter carrier and its sidebands, motor torque ripple, gear mesh; follows speed and pulling/braking force
//   roll   500-1800 Hz  wheel on rail, swelling with every wheel turn; plus the "singing" of ground rail, a narrow band that climbs with speed
//   wind   above 2.5 kHz
// Where the numbers come from:
//  - which source rules which band outside (air 100-300 Hz, wheel/rail above 500 Hz, car bodies above 2.5 kHz; wheel turns heard as a beat; wheel/rail grows
//    more slowly with speed than the air noise): pass-by measurements at up to 350 km/h, eprints.soton.ac.uk/506960
//  - singing rail f = 8.8758 V - 86.293 Hz, sticking out by 3-10 dB on some stretches and missing on others: Nagoya City's measurements along the Tokaido Shinkansen
//  - inside an N700: level falls about 6 dB per octave, tunnels hardly change the tone colour: J. of Environmental Laboratories Assoc. 46-1 (2021)
//  - gears 82:31, wheels 860 mm (E5), 3.04 (E2), 2.79 (N700), 6-pole motors with SiC and quieter gears (N700S), GTO inverters (500): ja.wikipedia
//  - inverter pitch: 3-level IGBT sets on other JR lines hold about 880-1050 Hz, Hitachi's GTO sets for Shinkansen start at 400 Hz and step down 15-9-5-3-1 pulses: vvvfdb.stars.ne.jp.
//    The exact figure for each Shinkansen series isn't published; fc below is an estimate in that range.
//  - how loud the inverter is (N700 hardly heard in the saloon, E2 and E3 clearly heard, JR East's air conditioning a little louder): trainmotorsound.com
(() => {
  // teeth: large gear wheel, gr: gear ratio, pp: pole pairs, fc: inverter carrier (Hz), gto: pulse pattern steps, inv/gear: loudness, lead: motors under the leading car, ac: air conditioning
  const N7 = { teeth: 78, gr: 2.79, pp: 2, fc: 950, inv: .55, gear: .8, a: 2.6, vc: 107, ac: 1 }, E = { teeth: 82, gr: 2.65, pp: 2, fc: 1000, inv: .75, gear: .85, a: 1.71, vc: 145, ac: 1.3 };
  const SER = {
    N700S: { ...N7, pp: 3, fc: 1500, inv: .4, gear: .55 }, N700A: N7, N700K: { ...N7, lead: 1 }, N700KM: { ...N7, lead: 1 },
    '500': { ...N7, fc: 400, gto: 1, inv: 1, gear: 1, a: 1.6, vc: 193, lead: 1 }, '800': { ...N7, fc: 1050, inv: .8, gear: 1, a: 2.5, vc: 111, lead: 1 },
    E5: E, H5: E, E6: { ...E, vc: 134 }, E8: { ...E, fc: 1050, a: 1.6, vc: 140 }, E7: { ...E, fc: 900, a: 1.6, vc: 162 },
    E2: { ...E, teeth: 76, gr: 3.04, fc: 850, inv: 1, gear: 1, a: 1.6, vc: 158 }, E3: { ...E, teeth: 76, gr: 3.04, fc: 1050, inv: 1, gear: 1, a: 1.6 } };
  const cl = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;
  // stereo noise that loops without a seam or a gap (the end is faded into the start)
  function noise(C, secs, pink) {
    const R = C.sampleRate, n = Math.floor(R * secs), f = Math.floor(R * .25), b = C.createBuffer(2, n, R);
    for (let ch = 0; ch < 2; ch++) { const raw = new Float32Array(n + f); let b0 = 0, b1 = 0, b2 = 0;
      for (let i = 0; i < n + f; i++) { const w = Math.random() * 2 - 1; if (!pink) raw[i] = w * .58; else { b0 = .99765 * b0 + w * .099046; b1 = .963 * b1 + w * .2965164; b2 = .57 * b2 + w * 1.0526913; raw[i] = (b0 + b1 + b2 + w * .1848) * .16; } }
      const d = b.getChannelData(ch); for (let i = 0; i < n; i++) d[i] = raw[i]; for (let i = 0; i < f; i++) { const u = i / f; d[i] = raw[i] * Math.sqrt(u) + raw[n + i] * Math.sqrt(1 - u); } }
    return b;
  }
  // inverter: carrier for the motor's electrical frequency f1, and how much of the switching is still heard (at speed the inverter goes to one pulse and the carrier is gone)
  function carrier(S, f1) {
    if (!S.gto) return [S.fc, 1 - cl((f1 - 80 * S.pp / 2) / (25 * S.pp / 2))];
    const n = f1 < 27 ? 0 : f1 < 34 ? 15 : f1 < 52 ? 9 : f1 < 84 ? 5 : f1 < 125 ? 3 : 1; return [n ? n * f1 : S.fc, n === 1 ? 0 : n === 3 ? .7 : 1];
  }

  function create(C, out) {
    const G = (v, to) => { const g = C.createGain(); g.gain.value = v; if (to) g.connect(to); return g; };
    const F = (type, f, Q, to) => { const n = C.createBiquadFilter(); n.type = type; n.frequency.value = f; n.Q.value = Q; if (to) n.connect(to); return n; };
    // bus: cut what phone speakers can't play, then a gentle limiter so loud moments never crackle
    const lim = C.createDynamicsCompressor(); lim.threshold.value = -9; lim.knee.value = 6; lim.ratio.value = 12; lim.attack.value = .003; lim.release.value = .18; lim.connect(out);
    const bus = F('highpass', 85, .7, lim);
    const W = noise(C, 6.1, false), P = noise(C, 7.3, true), src = (b, at) => { const s = C.createBufferSource(); s.buffer = b; s.loop = true; s.start(0, at); return s; };
    const w1 = src(W, 0), w2 = src(W, 2.9), pk = src(P, 0);
    const layer = (s, fs, to = bus) => { const g = G(0, to); let n = g; for (const f of fs.slice().reverse()) { f.connect(n); n = f; } s.connect(n); return { g: g.gain, f: fs.map(x => x.frequency) }; };
    // tunnel: two short echoes off the lining (a hollow colour, not a long reverb that would smear everything)
    const echo = G(0), eLP = F('lowpass', 3000, .5), dA = C.createDelay(.1), dB = C.createDelay(.1), fb = G(.38); dA.delayTime.value = .019; dB.delayTime.value = .031;
    echo.connect(dA); echo.connect(dB); dA.connect(eLP); dB.connect(eLP); eLP.connect(fb); fb.connect(dA); eLP.connect(bus);
    const run = G(.88, bus); run.connect(echo);
    const body = layer(pk, [F('bandpass', 190, .6)], run);
    const beat = G(1, run), roll = layer(src(P, 3.6), [F('highpass', 300, .7), F('bandpass', 900, .6), F('lowpass', 4000, .5)], beat), sing = layer(w1, [F('bandpass', 900, 11), F('bandpass', 900, 11)], beat);
    const gust = G(1, run), wind = layer(w2, [F('highpass', 1900, .6), F('lowpass', 8500, .5)], gust);
    const lfo = (f, d, p) => { const o = C.createOscillator(), g = G(d, p); o.frequency.value = f; o.connect(g); o.start(); return { f: o.frequency, g: g.gain }; };
    const turn = lfo(1, 0, beat.gain); lfo(.23, .1, gust.gain); lfo(.61, .06, gust.gain); // one swell per wheel turn; slow gusts
    const mot = G(1, bus); mot.connect(echo);
    const osc = (type) => { const o = C.createOscillator(), g = G(0, mot); if (typeof type === 'string') o.type = type; else o.setPeriodicWave(type); o.connect(g); o.start(); return { f: o.frequency, g: g.gain }; };
    const mesh = C.createPeriodicWave(new Float32Array(5), new Float32Array([0, 1, .38, .16, .07]));
    const gear = osc(mesh), rip = osc('sine'), pwm = [0, 1, 2, 3, 4].map(() => osc('sine'));
    const pbeat = G(1, bus), pass = layer(w2, [F('highpass', 350, .7), F('bandpass', 1300, .45)], pbeat), pcar = lfo(4, 0, pbeat.gain);
    const rub = layer(w1, [F('bandpass', 3300, 1.4)]), air = layer(w2, [F('highpass', 2300, .7)]), ac = layer(pk, [F('bandpass', 620, .45)]), hump = layer(pk, [F('bandpass', 420, .7)]);
    const fan = layer(src(P, 1.7), [F('bandpass', 760, .55), F('lowpass', 2600, .5)]); // the cab's air conditioning, close to your ears
    const rain = layer(w1, [F('highpass', 4000, .7)]), crowd = layer(pk, [F('bandpass', 700, 1)]);

    const last = new Map(), set = (p, v, k = .2) => { const o = last.get(p); if (o !== undefined && Math.abs(o - v) < 1e-5 + Math.abs(v) * 1e-3) return; last.set(p, v); p.setTargetAtTime(v, C.currentTime, k); };
    // one short swell on a layer nothing else drives
    const puff = (L, v, up, hold, down) => { const t = C.currentTime; L.g.cancelScheduledValues(t); L.g.setTargetAtTime(v, t, up); L.g.setTargetAtTime(0, t + hold, down); };
    const M = { id: null, v: 0, va: 0, acc: 0, tun: null, moved: false, t: C.currentTime };
    // s: { id (the train), kmh, ser, view: 'out' | 'cab' | 'car', near (0-1, how close the camera is), tun, km, raining, atStop, pass, passRel, passDop, rate, ctl: { v, a, notch } }
    function frame(s) {
      const now = C.currentTime, dt = cl(now - M.t, 0, .2); if (now - M.t < .012) return; M.t = now;
      const S = SER[s.ser] || N7, inn = s.view !== 'out', cab = s.view === 'cab', k0 = s.ctl ? s.ctl.v : s.kmh;
      if (s.id !== M.id || Math.abs(k0 - M.v) > 40) { M.id = s.id; M.v = M.va = k0; M.acc = 0; } // another train, or the clock jumped
      M.v += (k0 - M.v) * (1 - Math.exp(-dt / .25)); if (k0 === 0 && M.v < .3) M.v = 0; const p0 = M.va; M.va += (M.v - M.va) * (1 - Math.exp(-dt / .5));
      if (dt > 0) M.acc += ((M.va - p0) / dt / Math.max(1, Math.abs(s.rate || 1)) - M.acc) * (1 - Math.exp(-dt / .4));
      const V = M.v, v = V / 300, go = cl(V / 6), near = inn ? 1 : s.near;
      // pulling or braking force, 0-1: the driver's own notch, or worked out from how the train speeds up and what it takes to hold its speed
      const top = S.a * Math.min(1, S.vc / Math.max(V, 1)), drag = V > 1 ? .04 + .0000055 * V * V : 0, want = s.ctl ? s.ctl.a : M.acc + (M.acc > -.12 ? drag : 0);
      const tq = V > .4 || want > .1 ? cl(Math.abs(want) / (want < 0 ? 2.4 : top), 0, 1) : 0;

      // air and floor, wheel and rail, wind
      const tl = s.tun ? (inn ? 1.35 : 1.5) : 1, r15 = Math.pow(cl(v, 0, 1.15), 1.15), r3 = Math.pow(cl(v, 0, 1.15), 2.6);
      set(body.g, (inn ? .36 : .45) * (.35 * r15 + .65 * r3) * tl * near); set(body.f[0], 150 + V * .35);
      set(roll.g, (inn ? .42 : 1.15) * r15 * tl * near); set(roll.f[1], (inn ? 560 : 640) + V * (inn ? 1.6 : 1.9)); set(roll.f[2], inn ? 2600 : 5200);
      const wh = V / 3.6 / (Math.PI * .86); set(turn.f, Math.max(.5, wh), .1); set(turn.g, .22 * go * (1 - .45 * cl(v)));
      const km = s.km || 0, rough = .5 + .5 * Math.sin(km * .9) * Math.sin(km * .37 + 1.3), fs = Math.max(260, 8.8758 * V - 86.3); // ground and unground stretches take turns every few km
      for (const f of sing.f) set(f, fs, .08); set(sing.g, (inn ? .38 : 1.25) * r15 * cl((V - 40) / 60) * (.25 + .75 * rough) * tl * near, .4);
      set(wind.g, (cab ? .1 : inn ? .045 : .17) * r3 * (s.tun ? 1.25 : 1) * near); set(wind.f[0], 2600 - 500 * cl(v)); set(wind.f[1], inn ? 6500 : 9000);
      set(echo.gain, s.tun ? (inn ? .28 : .5) : 0, .12);

      // motor: gears, torque ripple and the inverter's switching
      const rps = wh * S.gr, f1 = rps * S.pp, [fc, sw] = carrier(S, f1), mg = (cab && !S.lead ? .4 : inn ? .75 : 1) * near, on = cl(V / 3, .25), fade = 1 - .55 * cl((V - 120) / 180);
      set(gear.f, Math.max(30, wh * S.teeth), .06); set(gear.g, .05 * S.gear * mg * go * (.22 + .78 * tq) * fade);
      set(rip.f, Math.max(30, 6 * f1), .06); set(rip.g, .035 * S.inv * mg * tq * go * (.35 + .65 * (1 - sw)) * fade);
      const pf = [fc, fc + 2 * f1, Math.abs(fc - 2 * f1), 2 * fc + f1, 2 * fc - f1], pa = S.gto ? [.6, .6, .5, .8, .7] : [.5, 1, .8, .35, .3];
      for (let i = 0; i < 5; i++) { set(pwm[i].f, cl(pf[i], 40, 9000), .05); set(pwm[i].g, .024 * pa[i] * S.inv * mg * sw * on * Math.pow(tq, .6), .12); }

      // brakes rubbing just before the stop, then the air let out
      set(rub.g, (inn ? .02 : .05) * near * cl((38 - V) / 20) * cl(V / 4) * cl(-want - .4), .15);
      if (V > 8) M.moved = true; else if (M.moved && V === 0) { M.moved = false; puff(air, (inn ? .035 : .09) * near, .04, .3, .22); }
      if (M.tun !== null && !!s.tun !== M.tun && V > 60) { const h = cl(v) * (inn ? .75 : .9); puff(hump, s.tun ? h : h * .4, .05, .16, .22); } // pressure push going into a tunnel, a lighter one coming out
      M.tun = !!s.tun;
      set(ac.g, s.fan === 0 ? 0 : (inn ? .024 * S.ac : .012 * near) * (1 - .7 * cl(v)), .5); set(fan.g, s.fan ? .085 : 0, .45);

      // a train going by: the cars beat past and the pitch falls as it leaves
      set(pass.g, (inn ? .55 : 1.1) * (s.pass || 0), .05); set(pass.f[1], 1300 * cl(s.passDop || 1, .6, 1.6), .06); set(pcar.f, cl((s.passRel || 0) / 3.6 / 25, .5, 12)); set(pcar.g, .3);
      set(rain.g, s.raining && !s.tun ? (inn ? .035 : .1) : 0, .8); set(crowd.g, s.atStop ? (inn ? .03 : .1) : 0, .8);
    }
    return { frame, parts: { body, roll, sing, wind, gear, rip, pwm, pass, rub, air, ac, hump, rain, crowd } };
  }
  window.SISOUND = { create, SER, carrier };
})();
