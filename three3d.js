// 3D follow view: real terrain, track structures and procedurally modelled trains.
import * as THREE from 'https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js';
import './tex.js?v=1';
import { View, level, sole } from './detail.js?v=3';
import { rivPatch, seaPatch, wetTex } from './water3d.js?v=5';
import { fineInit, finePatch, fineStep, fineBusy } from './fine.js?v=2';
import { fixtures, panel, quads, setCell, panelMats, water, waterStep, UDR } from './toilet.js?v=20';
import { deckBin } from './bin.js?v=22';
import { Me, prep, prepped, loadHands, SITH, RESTY, RESTZ, holdLever, holdTable, mixHold, FLATH, pose as bodyPose } from './body.js?v=24';
import { CrewCall } from './crewcall.js?v=24';
import { alcove, basin, floorAt, washLook, bake, washMats, washLit, curtain, noren, norenStep, tapWater, tapStep, mirror, mirrorPass } from './washroom.js?v=24';
import { PS, seatLook, seatRow, seatKit, carLook, trimG, gangway, bagMat, plate, mx, surfOf } from './interior.js?v=14';
import { LITE, initLite, loadLite, litTree, folkLit, liteFrame, liteOff, liteWant, liteHas, litGlass, liteCam, carMat, shades } from './carlight.js?v=10';
import { partMat, Row, WallTabs, Blinds, Bins, Folds, hat, junk, newRow, rowHit, placeOf, specOf } from './moves.js?v=12';
import { cabSteps, cabWall, floorY as cabFloorY, SOLIDS as CABSOL, XC as CABX, EYE as CABY, ZB as CABZ } from './cab.js?v=11'; import { loadCab, kitMesh, cabShine } from './cabreal.js?v=3'; import { Panel, Radio, feed } from './cabpanel.js?v=1';
import { Gear } from './cabgear.js?v=8';
import { Crowd, pack, walkPose, POSE as PPOSE, PHONE as PPHONE, rng as pRng, tick as pTick, reach as pReach, makePerson, sitY, seatHip } from './people.js?v=38';
import * as RID from './riders.js?v=43';
import { FolkCrowd, Folk, FOLK, startFolk, PX as FPX } from './folk.js?v=9';
import { Foot, yawOf, DOPEN, WALK, FASTC, bob } from './platform.js?v=10';
import { TOP, DY0, squash, zAt, unY, leafGeo, maskGeo, wayGeo, paneGeo, hoodGeo, patchCar, CARM, CU, carInfo, stripesTo, besideFrame, winOf, occRow, occFree, occWrite, occCars } from './shell.js?v=4';
import { CarSigns } from './carsign.js?v=2';
import { Dress, bent, loadKit, floorMat, uPL, uTop, cutting, hallOf, loadHall } from './station.js?v=28'; import { RU } from './real.js?v=11';
import { noseParts, NOSES } from './nose.js?v=4';
import { Houses, load as loadHouses, plan as housePlan, flats, flatShadow, wallMat, arrive, arriving, veils, settled } from './houses.js?v=4';
import { AH, aheadSky, aheadGrade, aheadTrack, aheadGround, aheadFar, aheadLight, aheadFrame, aheadBusy, aheadOn } from './ahead.js?v=1';
import { groundInit, groundCan, groundHas, groundKeys, groundFrame, groundBusy } from './ground.js?v=5';
import { U as TKU, ready as trackReady, material as trackMat, Near as TrackNear } from './track.js?v=3';
import { setBed, bedAt } from './bed.js?v=1';
const SK = window.SK;
const GLOK = (() => { try { const c = document.createElement('canvas'); return !!(c.getContext('webgl2') || c.getContext('webgl')); } catch (e) { return false; } })();
const R2 = Math.PI / 180;
// ---------- cheaper lighting, same picture ----------
// three.js works out every lamp for every pixel even while the lamp is off (station lamps, headlights and fire by day), and reads the
// shadow map 16 times per pixel. A lamp that is off is skipped, and the same 3x3 soft shadow is read with 4 hardware-filtered comparisons.
const SC = THREE.ShaderChunk, SUNSH = { ok: false };
{ const wrap = (s, get, v) => { const i = s.indexOf(get), e = 'RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );', j = s.indexOf(e, i); return i < 0 || j < 0 ? s : s.slice(0, i) + `if ( ${v}.color.r + ${v}.color.g > 0.0 ) {\n` + s.slice(i, j + e.length) + '\n}' + s.slice(j + e.length); };
  SC.lights_fragment_begin = wrap(wrap(SC.lights_fragment_begin, 'getPointLightInfo( pointLight', 'pointLight'), 'getSpotLightInfo( spotLight', 'spotLight'); }
function hwShadows() { // needs WebGL 2; called once, before any material is compiled
  if (!renderer.capabilities.isWebGL2) return; const P = SC.shadowmap_pars_fragment, i = P.indexOf('float getShadow( sampler2D shadowMap'); if (i < 0) return;
  SC.shadowmap_pars_fragment = P.slice(0, i).replace('uniform sampler2D directionalShadowMap', 'uniform highp sampler2DShadow directionalShadowMap') + `float getShadow( highp sampler2DShadow shadowMap, vec2 shadowMapSize, float shadowBias, float shadowRadius, vec4 shadowCoord ) {
		shadowCoord.xyz /= shadowCoord.w; shadowCoord.z += shadowBias;
		if ( shadowCoord.x < 0.0 || shadowCoord.x > 1.0 || shadowCoord.y < 0.0 || shadowCoord.y > 1.0 || shadowCoord.z > 1.0 ) return 1.0;
		vec2 px = 1.0 / shadowMapSize, f = fract( shadowCoord.xy * shadowMapSize + 0.5 ), uv = shadowCoord.xy - f * px, wa = 2.0 - f, wb = 1.0 + f, a = uv + ( 1.0 / wa - 1.0 ) * px, b = uv + ( 1.0 + f / wb ) * px;
		return ( wa.x * wa.y * texture( shadowMap, vec3( a, shadowCoord.z ) ) + wb.x * wa.y * texture( shadowMap, vec3( b.x, a.y, shadowCoord.z ) )
			+ wa.x * wb.y * texture( shadowMap, vec3( a.x, b.y, shadowCoord.z ) ) + wb.x * wb.y * texture( shadowMap, vec3( b, shadowCoord.z ) ) ) / 9.0; }
	` + P.slice(P.indexOf('vec2 cubeToUV', i));
  SUNSH.ok = true; DEPTHM.colorWrite = DEPTHI.colorWrite = false; }
// the shadow map itself: only depth is written (no colour), into a texture the sampler above can compare against
function sunShadow(size) { if (!SUNSH.ok) { if (sun.shadow.map) { sun.shadow.map.dispose(); sun.shadow.map = null; } sun.shadow.mapSize.set(size, size); return; }
  const o = sun.shadow.map; if (o) { o.texture = SUNSH.col; o.dispose(); } sun.shadow.mapSize.set(size, size);
  const d = new THREE.DepthTexture(size, size, THREE.UnsignedIntType); d.compareFunction = THREE.LessEqualCompare; d.minFilter = d.magFilter = THREE.LinearFilter;
  const rt = new THREE.WebGLRenderTarget(size, size, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthTexture: d }); renderer.setRenderTarget(rt); renderer.setRenderTarget(null); // sets up the framebuffer
  SUNSH.col = rt.texture; rt.texture = d; sun.shadow.map = rt; sun.shadow.camera.updateProjectionMatrix(); }
// one depth material for all shadow casters, one more for the instanced ones (sharing one made three.js look its program up again on every switch)
const depthMat = () => { const m = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking }); for (const k of ['map', 'alphaMap', 'displacementMap']) Object.defineProperty(m, k, { get: () => null, set() { } }); return m; }, DEPTHM = depthMat(), DEPTHI = depthMat(); DEPTHI.onBeforeCompile = bent;
THREE.Mesh.prototype.customDepthMaterial = DEPTHM; THREE.InstancedMesh.prototype.customDepthMaterial = DEPTHI;
// ---------- data access ----------
const TJ = SK.TRACKRAW, TRACK = {};
const b64 = s => { const q = atob(s), u = new Uint8Array(q.length); for (let i = 0; i < u.length; i++) u[i] = q.charCodeAt(i); return u; };
for (const k in TJ.lines) { const t = TJ.lines[k]; TRACK[k] = { n: t.n, step: t.step, z: new Int16Array(b64(t.z).buffer), t: b64(t.t) }; }
// precomputed track profile (decimetres): height and type (0 ground, 1 viaduct, 2 tunnel, 3 bridge)
const trackZ = (k, lkm) => { const T = TRACK[k]; if (!T) return { z: 10, t: 1 }; const f = Math.max(0, Math.min(T.n - 1.001, lkm / T.step)), i = Math.floor(f), u = f - i;
  return { z: (T.z[i] + (T.z[i + 1] - T.z[i]) * u) / 10, t: T.t[Math.round(f)] }; };
// station track layout: stopping / passing track offsets from the real OSM track layout
const SMETA = {}; let SMETA_RAW = [];
const smReady = fetch('stmeta.json').then(r => r.json()).then(m => { SMETA_RAW = m; for (const q of m) (SMETA[q[0]] = SMETA[q[0]] || []).push({ nm: q[1], i: q[2], op: q[3], om: q[4], pp: q[5], pm: q[6], hs: q[7], tk: q[8] || null, pref: q[9] || null }); }).catch(() => { });
const sstep = x => x * x * (3 - 2 * x);
function stInfl(k, i) { const L = SMETA[k]; if (!L) return null; let best = null, bb = 0; for (const q of L) { const d = Math.abs(i - q.i) - q.hs - 1, b = d <= 0 ? 1 : d >= 12 ? 0 : sstep(1 - d / 12); if (b > bb) { bb = b; best = q; } } return best ? [best, bb] : null; }
function lateral(k, lkm, plus, stops, tr) { const base = SK.RAIL[k].mini ? 0 : 2.3, r = stInfl(k, lkm / .025); if (!r) return base; const [q, b] = r;
  // a station with several platform tracks (Tokyo): each train that stops gets a track of its own, kept while it is there; offsets are
  // measured to the right of the line's direction, so a train running the other way (plus) sees them mirrored
  const T = stops(q.nm) ? (q.tk && tr ? (plus ? 1 : -1) * q.tk[trackFor(k, q, tr, plus)] : plus ? q.op : q.om) : (plus ? q.pp : q.pm); return base + (T - base) * b; }
const TRK = new Map(), TRKOF = new WeakMap();
// a through station (q.pref): each direction takes its own tracks first ([plus, minus], plus = running down the km); the same track
// list on two lines (Shin-Osaka, Tokaido and Sanyo) is one set of tracks, so a train standing across the junction keeps one track
function trackFor(k, q, tr, plus) { const key = q.nm + '|' + q.tk.join(','), now = performance.now(), n = q.tk.length; let A = TRK.get(key); if (!A) TRK.set(key, A = new Array(n).fill(null));
  const mate = [tr.pre && tr.pre.type === 'turn' && tr.pre.prev, tr.post && tr.post.type === 'turn' && tr.post.next].filter(Boolean); // the same set, arriving or leaving after it turns round
  const held = j => A[j] && A[j].tr !== tr && !mate.includes(A[j].tr) && now - A[j].t < 4000, mine = TRKOF.get(tr);
  let idx = mine && mine.key === key && !held(mine.idx) ? mine.idx : -1;
  if (idx < 0) for (const o of mate) { const m = TRKOF.get(o); if (m && m.key === key && A[m.idx] && A[m.idx].tr === o && now - A[m.idx].t < 4000) { idx = m.idx; break; } }
  if (idx < 0) { const P = q.pref ? q.pref[plus ? 0 : 1] : null, ord = P ? [...P, ...q.tk.map((_, j) => j).filter(j => !P.includes(j))] : q.tk.map((_, j) => j), m = P ? P.length : n, h = P ? ((tr.no | 0) >> 1) % m : Math.abs((tr.no | 0) * 7) % m; /* numbers one way are all odd, the other way all even: their halves share the trains out over both tracks */
    const cand = [...ord.slice(h, m), ...ord.slice(0, h), ...ord.slice(m)]; for (const j of cand) if (!held(j)) { idx = j; break; } if (idx < 0) idx = cand[0]; }
  if (!mine || mine.key !== key || mine.idx !== idx) TRKOF.set(tr, { key, idx }); if (!held(idx)) { A[idx] = { tr, t: now }; OVER.delete(tr); } else OVER.set(tr, { by: A[idx].tr, t: now }); return idx; }
// more trains than tracks (Tokyo at busy times): two of them would stand inside each other. Only one is shown, yours if it is one of them
const OVER = new Map(), yours = tr => tr === followTr || tr === FT.left || !!(FT.S && FT.S.tr === tr) || !!(window.SKDRV && SKDRV.player() && SKDRV.player().tr === tr);
function offStage(tr) { if (!OVER.size) return false; const now = performance.now(), o = OVER.get(tr); if (o && now - o.t < 1500) return !yours(tr); for (const [a, q] of OVER) { if (now - q.t > 1500) OVER.delete(a); else if (q.by === tr && yours(a)) return true; } return false; }
// ---------- train models ----------
const DIM = { // body width, height, nose length (m), nose kind, cars per default
  N700S: [3.38, 3.6, 10.7, 'duck'], N700A: [3.38, 3.6, 10.7, 'duck'], N700K: [3.38, 3.6, 10.7, 'duck'], N700KM: [3.38, 3.6, 10.7, 'duck'],
  '500': [3.38, 3.4, 15, 'cone'], '800': [3.38, 3.65, 9, 'round'], E5: [3.35, 3.65, 15, 'long'], H5: [3.35, 3.65, 15, 'long'],
  E6: [2.95, 3.6, 13, 'long'], E7: [3.38, 3.65, 9.1, 'wedge'], E8: [2.95, 3.6, 9, 'wedge'], E2: [3.38, 3.7, 9.1, 'round'], E3: [2.95, 3.6, 6, 'round']
};
function cars(tr) {
  const s = tr.ser, names = tr.st.map(x => x[0]);
  if (s === 'N700S' || s === 'N700A') return names.includes('東京') || names.includes('名古屋') || names.includes('品川') ? 16 : 8;
  if (s === 'N700K' || s === '500') return 8; if (s === 'N700KM' || s === '800') return 6; if (s === 'E5' || s === 'H5' || s === 'E2') return 10;
  if (s === 'E6' || s === 'E8' || s === 'E3') return 7; return 12;
}
const CL = 25; // car length m
const CPL = .4; // the gap between the two noses of a coupled set (m)
function sectionShape(kind, t) { // t 0 = nose base, 1 = tip -> [widthScale, top(0..1 of H), bottom(0..1), exponent]
  const s = x => x * x * (3 - 2 * x);
  if (kind === 'cone') return [1 - 0.88 * Math.pow(t, 1.3), 1 - 0.62 * s(Math.min(1, t * 1.05)), 0.02 + 0.3 * Math.pow(t, 2), 5 - 2.8 * t];
  if (kind === 'long') { const top = t < .28 ? 1 - .2 * s(t / .28) : t < .62 ? .8 - .34 * s((t - .28) / .34) : .46 - .2 * s((t - .62) / .38); return [1 - .82 * Math.pow(t, 2.1), top, .02 + .2 * Math.pow(t, 3), 5 - 2.2 * t]; }
  if (kind === 'duck') { const top = t < .4 ? 1 - .3 * s(t / .4) : .7 - .42 * s((t - .4) / .6); return [1 - .8 * Math.pow(t, 2.4), top, .02 + .22 * Math.pow(t, 3), 5 - 2.3 * t]; }
  if (kind === 'round') return [1 - .75 * Math.pow(t, 2.8), 1 - .62 * Math.pow(t, 1.5), .02 + .25 * Math.pow(t, 3), 5 - 2 * t];
  return [1 - .7 * Math.pow(t, 2.6), 1 - .6 * Math.pow(t, 1.2), .02 + .25 * Math.pow(t, 3), 5 - 1.8 * t]; // wedge
}
const GEO = {}, MAT = {}, MATX = {};
let ENV = null, DET = null;
function envMap() { // soft sky environment so painted bodies and glass reflect like the real thing
  if (ENV || !renderer) return ENV; const s = ENVJ ? ENVJ.s : envScene(), pm = ENVJ && ENVJ.pm || new THREE.PMREMGenerator(renderer); ENV = pm.fromScene(s, .02).texture; pm.dispose(); return ENV; }
// its shaders ahead of time, made in the background; true when they are there
let ENVJ = null; function envReady() { if (ENV) return true; if (!ENVJ) { const s = envScene(), old = renderer.getRenderTarget(), rt = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType }); s.add(new THREE.Mesh(new THREE.BoxGeometry(), new THREE.MeshBasicMaterial({ name: 'PMREM.Background', side: THREE.BackSide, depthWrite: false, depthTest: false }))); renderer.setRenderTarget(rt); const w = { L: [], t: performance.now() }; let pm = null; try { pm = new THREE.PMREMGenerator(renderer); pm._setSize(256); pm._allocateTargets().dispose(); s.add(new THREE.Mesh(pm._lodPlanes[0], pm._blurMaterial)); } catch (e) { pm = null; } const nx = pm ? 2 : 1; /* the one that blurs it is asked for as well */ for (const m of renderer.compile(s, camera)) { const p = renderer.properties.get(m).currentProgram; if (p && !w.L.includes(p)) w.L.push(p); } w.U = [...w.L]; renderer.setRenderTarget(old); rt.dispose(); for (let i = 0; i < nx; i++) s.remove(s.children[s.children.length - 1]); ENVJ = { s, w, pm }; return false; } return !warming(ENVJ.w) && !askProgs(ENVJ.w, 1); }
function envScene() { const s = new THREE.Scene(), g = new THREE.SphereGeometry(50, 32, 16), col = [], p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const y = p.getY(i) / 50, c = new THREE.Color(); if (y > 0) c.setRGB(.55 + .3 * (1 - y), .7 + .2 * (1 - y), .95); else c.setRGB(.33 + .2 * (1 + y), .35 + .2 * (1 + y), .3 + .16 * (1 + y)); col.push(c.r, c.g, c.b); }
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); s.add(new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide })));
  const sn = new THREE.Mesh(new THREE.SphereGeometry(4, 12, 8), new THREE.MeshBasicMaterial({ color: new THREE.Color(6, 6, 5.5) })); sn.position.set(20, 30, 25); s.add(sn);
  return s; }
const GL1 = () => !renderer.capabilities.isWebGL2; // without WebGL 2 the windows are painted on, as before
function texFor(key, lead, look) {
  const sp = { ...(SK.SERIES[key] || SK.SERIES.N700S), ...look }, dim = DIM[key] || DIM.N700S, W = 2048, H = 256;
  const mk = () => { const c = document.createElement('canvas'); c.width = W; c.height = H; return [c, c.getContext('2d')]; };
  const [c, g] = mk(), [e, ge] = mk(), [r, gr] = mk();
  ge.fillStyle = '#000'; ge.fillRect(0, 0, W, H); gr.fillStyle = 'rgb(0,90,0)'; gr.fillRect(0, 0, W, H); // roughness in green channel
  g.fillStyle = sp.body; g.fillRect(0, 0, W, H);
  if (GL1()) { if (sp.roof !== sp.body) { g.fillStyle = sp.roof; g.fillRect(0, 0, W, H * (sp.roofTo || .2)); }
  for (const [a, b, col] of sp.stripes) { g.fillStyle = col; g.fillRect(0, H * a, W, H * (b - a)); } } // else the graphics chip draws them (stripesTo in shell.js), sharp from any distance
  // soft shading: slightly darker toward the bottom, grime on roof edge and lower body
  let gd = g.createLinearGradient(0, 0, 0, H); gd.addColorStop(0, 'rgba(0,0,0,.10)'); gd.addColorStop(.12, 'rgba(255,255,255,.06)'); gd.addColorStop(.5, 'rgba(0,0,0,0)'); gd.addColorStop(.86, 'rgba(0,0,0,.10)'); gd.addColorStop(1, 'rgba(0,0,0,.22)'); g.fillStyle = gd; g.fillRect(0, 0, W, H);
  g.fillStyle = sp.skirt; g.fillRect(0, H * .9, W, H * .1); g.fillStyle = 'rgba(0,0,0,.25)'; g.fillRect(0, H * .9, W, 2); gr.fillStyle = 'rgb(0,170,0)'; gr.fillRect(0, H * .9, W, H * .1);
  const noseU = lead ? dim[2] / CL : 0, end = W * (1 - noseU), wy = H * (sp.roofTo && sp.roofTo > .35 ? sp.roofTo - .19 : .31), wh = H * .15;
  // doors (one at each end, lead car only behind the cab)
  const doors = lead ? [W * .055] : [W * .03, W * .935], dw = W * .036;
  if (GL1()) for (const x of doors) { g.strokeStyle = 'rgba(0,0,0,.35)'; g.lineWidth = 2; g.strokeRect(x, H * .17, dw, H * .72); g.strokeStyle = 'rgba(255,255,255,.35)'; g.strokeRect(x + 2, H * .17 + 2, dw - 4, H * .72 - 4);
    const gx = x + dw * .22, gw = dw * .56; glass(gx, wy - H * .02, gw, wh * 1.1); }
  function glass(x, y, w, h) { g.fillStyle = 'rgba(20,24,30,.55)'; rr(g, x - 3, y - 3, w + 6, h + 6, 6); g.fill();
    const gg = g.createLinearGradient(0, y, 0, y + h); gg.addColorStop(0, '#5b6c7d'); gg.addColorStop(.35, sp.win); gg.addColorStop(1, '#0c1016'); g.fillStyle = gg; rr(g, x, y, w, h, 5); g.fill();
    g.fillStyle = 'rgba(255,255,255,.18)'; g.beginPath(); g.moveTo(x + w * .15, y); g.lineTo(x + w * .45, y); g.lineTo(x + w * .2, y + h); g.lineTo(x, y + h); g.lineTo(x, y + h * .4); g.fill();
    ge.fillStyle = '#ffe0a0'; rr(ge, x, y, w, h, 5); ge.fill(); gr.fillStyle = 'rgb(0,15,0)'; rr(gr, x, y, w, h, 5); gr.fill(); }
  // passenger windows
  const x0 = lead ? W * .11 : W * .085, x1 = (lead ? end - W * .03 : W * .915), pitch = W * .0345;
  if (GL1()) for (let x = x0; x + W * .022 < x1; x += pitch) glass(x, wy, W * .022, wh);
  // panel seams
  g.strokeStyle = 'rgba(0,0,0,.08)'; g.lineWidth = 1; for (let x = W * .12; x < end - W * .02; x += W * .11) { g.beginPath(); g.moveTo(x, H * .12); g.lineTo(x, H * .9); g.stroke(); }
  if (lead) { // cab windscreen and headlights
    const u0 = end; g.fillStyle = '#0d1218'; g.beginPath(); g.moveTo(u0 - W * .004, H * .1); g.quadraticCurveTo(u0 + W * noseU * .3, H * .12, u0 + W * noseU * .46, H * .32); g.lineTo(u0 + W * noseU * .4, H * .5); g.quadraticCurveTo(u0 + W * noseU * .15, H * .52, u0 - W * .004, H * .47); g.fill();
    g.fillStyle = 'rgba(255,255,255,.22)'; g.fillRect(u0 + W * noseU * .05, H * .16, W * noseU * .15, H * .05);
    gr.fillStyle = 'rgb(0,10,0)'; gr.fillRect(u0, H * .1, W * noseU * .48, H * .42);
    g.fillStyle = '#fff8d8'; rr(g, W - W * noseU * .3, H * .6, W * noseU * .12, H * .05, 6); g.fill(); ge.fillStyle = '#fff2c0'; rr(ge, W - W * noseU * .3, H * .6, W * noseU * .12, H * .05, 6); ge.fill();
    g.fillStyle = '#c0161c'; rr(g, W - W * noseU * .16, H * .62, W * noseU * .05, H * .03, 4); g.fill(); }
  const T = [c, e, r].map(x => { const t = new THREE.CanvasTexture(x); t.anisotropy = 8; return t; }); T[0].colorSpace = THREE.SRGBColorSpace; return T;
}
function rr(g, x, y, w, h, r) { g.beginPath(); g.roundRect(x, y, w, h, r); }
function carGeo(key, lead, cut) { // cut: only the straight part behind the nose (the nose itself comes from Blender, nose.js)
  const dim = DIM[key] || DIM.N700S, [Wd, Hb, Ln, kind] = dim, M = 44, xs = [], len = CL - 0.5;
  const endS = [[0, .975, .985], [.06, .992, .996], [.18, 1, 1], [.7, 1, 1]]; // rounded car ends: [dx, widthScale, heightScale]
  for (const [d, a, b] of endS) xs.push([d, 0, a, b]);
  if (lead) { for (const i of [1, 7, 8]) xs.push([i / 8 * (len - Ln), 0, 1, 1]); if (!cut) for (let i = 1; i <= 30; i++) { const t = i / 30; xs.push([len - Ln + Ln * t, Math.min(t, .995), 1, 1]); } if (!cut) for (const w of [.3, .6, .85, 1]) { const c = Math.sqrt(1 - w * w); xs.push([len + .17 * w, .995, c, c]); } /* the very tip closes in a small dome: it was left open, and one could see straight through the nose */ }
  else { for (const i of [1, 8]) xs.push([.7 + i / 9 * (len - 1.4), 0, 1, 1]); /* the straight middle needs no rings in between: same shape, same shading */ for (const [d, a, b] of [...endS].reverse()) xs.push([len - d, 0, a, b]); }
  const pos = [], uv = [], idx = [];
  for (const [x, t, sw, sh] of xs) {
    const [ws, top, bot, ex] = t > 0 ? sectionShape(kind, t) : [1, 1, 0, 4.2]; const a = Wd / 2 * ws * sw, zc = (top + bot) / 2 * Hb, b = (top - bot) / 2 * Hb * sh, n = 2 / ex;
    for (let j = 0; j <= M; j++) { const th = j / M * Math.PI * 2, c = Math.cos(th), s = Math.sin(th);
      // flatter bottom and slight tumblehome below the waist like a real car body
      const lower = s < 0 ? 1 - .06 * Math.pow(-s, 3) : 1;
      const y = a * lower * Math.sign(c) * Math.pow(Math.abs(c), n), z = zc + b * Math.sign(s) * Math.pow(Math.abs(s), s < 0 ? n * .6 : n);
      pos.push(x - len / 2, z + 0.95, y); uv.push(x / len, z / Hb); }
  }
  const R = M + 1; for (let i = 0; i < xs.length - 1; i++) for (let j = 0; j < M; j++) { const a = i * R + j, b = a + R; idx.push(a, b, a + 1, b, b + 1, a + 1); }
  const capS = pos.length / 3; pos.push(-len / 2, 0.95 + Hb / 2, 0); uv.push(0, .5); for (let j = 0; j < M; j++) idx.push(capS, j + 1, j);
  if (!lead) { const last = (xs.length - 1) * R, ce = pos.length / 3; pos.push(len / 2, 0.95 + Hb / 2, 0); uv.push(1, .5); for (let j = 0; j < M; j++) idx.push(ce, last + j, last + j + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals();
  return g;
}
function tube(key, sc, w, M = 44) { // a short ring with the car's own cross-section
  const [Wd, Hb] = DIM[key] || DIM.N700S, P = [], I = []; const a = Wd / 2 * sc, zc = Hb / 2, b = Hb / 2 * sc, n = 2 / 4.2;
  for (const x of [-w / 2, w / 2]) for (let j = 0; j <= M; j++) { const th = j / M * Math.PI * 2, c = Math.cos(th), s = Math.sin(th), lower = s < 0 ? 1 - .06 * Math.pow(-s, 3) : 1;
    P.push(x, zc + b * Math.sign(s) * Math.pow(Math.abs(s), s < 0 ? n * .6 : n) + .95, a * lower * Math.sign(c) * Math.pow(Math.abs(c), n)); }
  for (let j = 0; j < M; j++) I.push(j, j + M + 1, j + 1, j + 1, j + M + 1, j + M + 2);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); squash(g, Hb); g.computeVertexNormals(); return g; }
// merge simple parts into one vertex-coloured geometry (one draw call per car)
const merge = (parts, surf) => { const g = mergeG(parts, surf); let q; while (!(q = g.next()).done); return q.value; };
// one shape as two that share their corners: between xa and xb, and the ends beyond
function cutX(g, xa, xb) { const p = g.attributes.position.array, ix = g.index.array, A = [], B = []; for (let i = 0; i < ix.length; i += 3) { const x = (p[ix[i] * 3] + p[ix[i + 1] * 3] + p[ix[i + 2] * 3]) / 3; (x > xa - .001 && x < xb + .001 ? A : B).push(ix[i], ix[i + 1], ix[i + 2]); } return [A, B].map(I => { const q = new THREE.BufferGeometry(); for (const k in g.attributes) q.setAttribute(k, g.attributes[k]); q.setIndex(I); return q; }); }
function* mergeG(parts, surf) { let k = 0; const P = [], N = [], C = [], I = [], S = surf ? [] : null; /* surf: tells what a colour is made of (interior.js) */ for (const [geo, col, mtx] of parts) { const g = geo.index ? geo : geo; const off = P.length / 3, p = g.attributes.position, n = g.attributes.normal, nm = new THREE.Matrix3().getNormalMatrix(mtx), v = new THREE.Vector3(), cc = new THREE.Color(col), sf = S && surf(col); if (++k % 90 === 0) yield;
    for (let i = 0; i < p.count; i++) { if (S) S.push(sf); v.fromBufferAttribute(p, i).applyMatrix4(mtx); P.push(v.x, v.y, v.z); v.fromBufferAttribute(n, i).applyMatrix3(nm).normalize(); N.push(v.x, v.y, v.z); C.push(cc.r, cc.g, cc.b); }
    if (g.index) for (let i = 0; i < g.index.count; i++) I.push(g.index.getX(i) + off); else for (let i = 0; i < p.count; i++) I.push(i + off); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); if (S) g.setAttribute('sf', new THREE.Float32BufferAttribute(S, 1)); g.setIndex(I); return g; }
const MX = (x, y, z, rx = 0, ry = 0, rz = 0, sx = 1, sy = 1, sz = 1) => new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), new THREE.Vector3(sx, sy, sz));
function detailGeo(key, lead, lo, cut) { // lo: seen from far away: rounder parts with fewer corners, without what is under a pixel there. bogies, wheels, underfloor covers, bellows
  const Wd = (DIM[key] || DIM.N700S)[0], len = CL - .5, B = new THREE.BoxGeometry(1, 1, 1), Wh = new THREE.CylinderGeometry(.43, .43, .13, lo ? 8 : 18), Ax = new THREE.CylinderGeometry(.09, .09, 1.6, 8), parts = [];
  const dark = 0x2a2d31, steel = 0x4a4f55, wheel = 0x3b3e42, skirt = 0x6b7076;
  const BX = lead ? [-8.75, len / 2 - 7.5] : [-8.75, 8.75];
  for (const bx of BX) {
    for (const s of [1, -1]) { parts.push([B, dark, MX(bx, .62, s * .98, 0, 0, 0, 3.1, .34, .2)]); parts.push([B, steel, MX(bx, .55, s * 1.12, 0, 0, 0, .7, .45, .08)]);
      for (const wx of [-1.25, 1.25]) { parts.push([Wh, wheel, MX(bx + wx, .43, s * .72, Math.PI / 2)]); parts.push([B, dark, MX(bx + wx, .5, s * 1.0, 0, 0, 0, .42, .3, .26)]); } }
    if (!lo) for (const wx of [-1.25, 1.25]) parts.push([Ax, steel, MX(bx + wx, .43, 0, Math.PI / 2)]);
    parts.push([B, dark, MX(bx, .82, 0, 0, 0, 0, .7, .22, 2.3)]); }
  // the skirts under the body, the whole length of the car as on the real ones; lower edge higher in front of the wheels
  const Hb = (DIM[key] || DIM.N700S)[1], yb = TOP - (Hb * (TOP - .2) / (.95 + Hb - .444)), x1 = lead ? (cut ? len / 2 - (DIM[key] || DIM.N700S)[2] + 1.7 : len / 2 - (DIM[key] || DIM.N700S)[2]) : len / 2 - .12, x0 = -len / 2 + .12, sk = (NOSES[key] && NOSES[key].look.skirt) || skirt, zs = Wd / 2 * .94 - .05;
  { const cuts = [x0]; for (const bx of BX) if (bx + 1.95 < x1) cuts.push(bx - 1.95, bx + 1.95); else if (bx - 1.95 < x1) cuts.push(bx - 1.95, x1); if (cuts[cuts.length - 1] < x1) cuts.push(x1);
    for (let i = 0; i + 1 < cuts.length; i++) { const a = cuts[i], b = cuts[i + 1], bog = i % 2 === 1, lo2 = bog ? .47 : .25; if (b - a < .02) continue; const yt = yb + .22, ym = lo2 + (yt - lo2) * .42, tl = .16, hl = (ym - lo2) / Math.cos(tl); /* two strips: the lower one turns in under the car */ for (const sd of [1, -1]) { parts.push([B, sk, MX((a + b) / 2, (yt + ym) / 2, sd * zs, 0, 0, 0, b - a, yt - ym, .05)], [B, sk, MX((a + b) / 2, (ym + lo2) / 2 - .002, sd * (zs - .003 - Math.tan(tl) * (ym - lo2) / 2), sd * tl, 0, 0, b - a, hl + .004, .05)]);
        if (lo || b - a < 1) continue; const n = Math.max(1, Math.round((b - a) / (bog ? 1.3 : 1.65))), w = (b - a) / n, ln = (x, w, y, h, c) => { /* something thin on the cover, following its bend */ if (y > ym) parts.push([B, c, MX(x, y, sd * (zs + .0255), 0, 0, 0, w, h, .003)]); else parts.push([B, c, MX(x, y, sd * (zs + .0265 - Math.tan(tl) * (ym - y)), sd * tl, 0, 0, w, h, .003)]); };
        for (let k = 0; k <= n; k++) { const x = Math.min(b - .01, Math.max(a + .01, a + k * w)); ln(x, .014, (yt + ym) / 2, yt - ym, 0x33373b); ln(x, .014, (ym + lo2) / 2, ym - lo2, 0x33373b); } // the joints between the covers
        for (let k = 0; k < n; k++) { const x = a + (k + .5) * w, t = (k * 7 + i * 3 + (lead ? 2 : 0) + (sd > 0 ? 1 : 0)) % 5; if (!bog && (t === 1 || t === 3)) for (let j = 0; j < 7; j++) ln(x, w * .62, lo2 + .07 + j * (ym - lo2 - .1) / 7, .016, 0x26292d); /* the louvres of the coolers */ else if (t === 2) for (const [dx, dy, ww, hh] of [[0, .075, .34, .008], [0, -.075, .34, .008], [-.17, 0, .008, .15], [.17, 0, .008, .15], [.11, 0, .05, .02]]) ln(x + dx, ww, (yt + ym) / 2 - .02 + dy, hh, 0x44494e); /* a hatch */ for (const dx of [-w / 2 + .06, w / 2 - .06]) for (const y of [lo2 + .05, ym + .04]) ln(x + dx, .022, y, .022, 0x5a5f64); /* bolts */ } } if (!bog) parts.push([B, 0x3a3e44, MX((a + b) / 2, (yb + .1 + .28) / 2, 0, 0, 0, 0, b - a, yb + .1 - .28, zs * 2 - .04)]); } }
  // front skirt / snowplough under the nose of the leading car, and the end skirt of the other cars
  if (lead && !cut) { const Ln = (DIM[key] || DIM.N700S)[2], x0 = len / 2 - Ln; for (let k = 0; k < 6; k++) { const t = (k + .5) / 6, w = Wd * (.92 - .55 * t * t); parts.push([B, skirt, MX(x0 + Ln * .55 * t + 1.2, .62, 0, 0, 0, 0, Ln * .55 / 6 + .05, .62, w)]); }
    parts.push([B, 0x2c2f33, MX(x0 + Ln * .62, .38, 0, 0, 0, 0, .25, .3, Wd * .55)]); }

  return merge(parts); }
// single-arm pantograph: feet on the roof, knee, head at the height of the wire
function pantoGeo() { const B = new THREE.BoxGeometry(1, 1, 1), y = TOP, P = [], st = 0x9ea4aa, ins = 0x6b4a3a, arm = (x0, y0, x1, y1, w, z = 0) => P.push([B, st, MX((x0 + x1) / 2, (y0 + y1) / 2, z, 0, 0, Math.atan2(y1 - y0, x1 - x0), Math.hypot(x1 - x0, y1 - y0), w, w)]), H = 5.93;
  P.push([B, 0x8d939a, MX(0, y + .05, 0, 0, 0, 0, 2.6, .1, 1.4)]); for (const s of [-1, 1]) for (const q of [-1, 1]) P.push([B, ins, MX(s * .9, y + .2, q * .45, 0, 0, 0, .15, .3, .15)]); P.push([B, st, MX(0, y + .37, 0, 0, 0, 0, 2, .06, 1)]);
  arm(.75, y + .4, -.85, y + 1.12, .1); arm(-.85, y + 1.12, .1, H - .06, .075); arm(.55, y + .4, -.78, y + 1.02, .035); 
  P.push([B, 0x5b5f63, MX(0, H, 0, 0, 0, 0, .26, .06, 1.9)]); P.push([B, st, MX(.05, H - .05, 0, 0, 0, 0, .06, .1, 1.5)]);
  for (const s of [-1, 1]) P.push([B, 0xdfe2e5, MX(0, y + .12, s * .95, 0, 0, 0, 3.4, .38, .06)]); // side covers
  return merge(P); }
const carInfoOf = (key, lead) => { const [Wd, Hb, Ln] = DIM[key] || DIM.N700S, D = doorDefs(key, lead).filter(d => d.side > 0), lk = carLook(key, 'o'); return carInfo(key, lead, { Wd, Hb, dx: D.map(d => d.xc), dw2: D[0].w / 2, wall: lk.wall, floor: ipal(key).floor, cab: [cabEx(key), CABY, CABX] }); };
function partsFor(key) { if (!GEO[key] || !GEO[key].lead) run(partsG(key)); return GEO[key]; }
// a step at a time, for a series that is not on the screen yet; true when it is all there
const PJ = new Map(); let PST = false; /* a step at a time: waiting for shaders is allowed */ function partsStep(key) { if (GEO[key] && GEO[key].lead) return true; let g = PJ.get(key); if (!g) PJ.set(key, g = partsG(key)); PST = true; try { if (g.next().done) PJ.delete(key); } finally { PST = false; } return !!(GEO[key] && GEO[key].lead); }
function* partsG(key) {
  if (!GEO[key] || !GEO[key].lead) { const Hb = (DIM[key] || DIM.N700S)[1], q = {}; q.lead = squash(carGeo(key, true), Hb); yield; q.mid = squash(carGeo(key, false), Hb); yield; q.dl = detailGeo(key, true); q.dm = detailGeo(key, false); yield; q.dlL = detailGeo(key, true, 1); q.dmL = detailGeo(key, false, 1); q.panto = pantoGeo(); yield; q.link = hoodGeo(/^N700/.test(key) ? 'n' : 'e', ...(DIM[key] || DIM.N700S)); yield; while (PST && !envReady()) yield; envMap(); yield; const tl = texFor(key, true); yield; const tm = texFor(key, false); yield; if (GEO[key] && GEO[key].lead) return;
    Object.assign(GEO[key] || (GEO[key] = {}), q);
    const env = envMap(); const mat = ([t, e, r]) => new THREE.MeshStandardMaterial({ map: t, emissiveMap: e, emissive: 0xffffff, emissiveIntensity: 0, roughnessMap: r, roughness: 1, metalness: .25, envMap: env, envMapIntensity: 1 });
    MAT[key] = { lead: mat(tl), mid: mat(tm) }; const gl2 = !GL1(), CI = gl2 && [carInfoOf(key, true), carInfoOf(key, false)]; if (gl2) { for (const C of CI) stripesTo(C, SK.SERIES[key] || SK.SERIES.N700S, 1); patchCar(MAT[key].lead, CI[0]); patchCar(MAT[key].mid, CI[1]); }
    MAT[key].burnt = MAT[key].lead.clone(); if (gl2) patchCar(MAT[key].burnt, { ...CI[0], burnt: 1 }); MAT[key].burnt.color.set(0x6d665f); MAT[key].burnt.emissiveMap = null; MAT[key].burnt.emissive.set(0); MATX[key] = { lead: MAT[key].lead.clone(), mid: MAT[key].mid.clone() }; for (const k in MATX[key]) { const m = MATX[key][k]; m.depthTest = false; m.transparent = true; m.opacity = .55; if (gl2) patchCar(m, CI[k === 'lead' ? 0 : 1]); }
  }
}
// The noses made in Blender (nose.js): a series starts with the plain nose drawn here and gets the modelled one, with its paint, as soon as its files are in; at most one series a frame, so nothing stutters
const NOSED = new Map(), NOSEF = {}, inTime = (p, ms) => Promise.race([p, new Promise((_, no) => setTimeout(() => no(new Error('too slow')), ms))]);
function noseStep() { for (const key in GEO) { if (!MAT[key] || !NOSES[key]) continue; let N = NOSED.get(key); if (N && N.again && performance.now() > N.again) { NOSED.delete(key); N = null; } /* could not be had last time (a bad connection): asked for again */ if (N && !N.on && dryWait()) return;
    if (!N) { NOSED.set(key, { on: true }); inTime(gltfLoader().then(gltf => noseParts(key, { THREE, carGeo, detailGeo, texFor, len: CL - .5, Ln: DIM[key][2], gltf })), 20000).then(n => NOSED.set(key, n), e => { const n = NOSEF[key] = (NOSEF[key] || 0) + 1; NOSED.set(key, { on: true, make: 1, again: performance.now() + Math.min(60000, 2000 * 2 ** n) }); console.warn('nose', key, e); }); continue; }
    if (late()) { DRYMORE = true; return; } if (N.on) { if (!N.make) DRYMORE = true; /* still on its way */ continue; } DRYMORE = true; if (N.make === 1) { N.on = true; continue; } N.it = N.it || N.make(); const t0 = performance.now(); let nq; do nq = N.it.next(); while (!nq.done && performance.now() - t0 < (DRYON ? DRY.ms : 2.5)); if (!nq.done) return; N.on = true; const N0 = nq.value; const g = GEO[key], M_ = MAT[key], all = [M_.lead, M_.burnt, MATX[key].lead], mids = [M_.mid, MATX[key].mid]; for (const m of [...all, ...mids]) { const U = INSTM.get(m); if (U) (all.includes(m) ? all : mids).push(...Object.values(U)); }
    const was = [M_.lead, M_.mid].flatMap(m => [m.map, m.emissiveMap, m.roughnessMap]); Object.assign(g, N0.geo); squash(g.lead, DIM[key][1]); squash(g.leadF, DIM[key][1]); g.doordl = null; g.doordl = doorDefs(key, true);
    const tex = (m, t) => { m.map = t[0]; if (m.emissiveMap) m.emissiveMap = t[1]; m.roughnessMap = t[2]; }; for (const [m, v] of [[M_.lead, N0.geo.vs], [M_.mid, 1]]) { const C = CARM.get(m); if (C) stripesTo(C, { ...(SK.SERIES[key] || SK.SERIES.N700S), ...NOSES[key].look }, v); } all.forEach(m => tex(m, N0.lead)); mids.forEach(m => tex(m, N0.mid)); was.forEach(t => t && t.dispose());
    for (const [id, P] of TPOOL) if (/^[BODEQWF]1/.test(id) && id.replace(/^[BODEF]1|^[QW]1\d/, '').replace('*', '') === key) { root.remove(P.im); P.im.dispose(); TPOOL.delete(id); }
    for (const cs of consists.values()) if (cs.key === key) for (const c of cs.list) if (c.lead) { c.mesh.geometry = g.lead; c.holder.children[1].geometry = g.dl; addDoors(c, key); }
    return; } }
const DETM = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .85, metalness: .05, envMapIntensity: .25 });
function pantoCars(n) { return n >= 16 ? [4, 12] : n >= 10 ? [3, n - 4] : n >= 8 ? [2, 6] : n >= 6 ? [2] : [1]; }
const LINKM = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .95, metalness: 0, side: THREE.DoubleSide }), LINKMX = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .95, side: THREE.DoubleSide, depthTest: false, transparent: true, opacity: .55 }), _la = new THREE.Vector3(), _lb = new THREE.Vector3();
function makeConsist(tr) {
  const key = SK.SERIES[tr.ser] ? tr.ser : 'N700S', n = cars(tr), geo = partsFor(key), grp = new THREE.Group(), list = [], pc = pantoCars(n);
  if (ENV) DETM.envMap = ENV;
  for (let i = 0; i < n; i++) { const isLead = i === 0, isTail = i === n - 1; const m = new THREE.Mesh(isLead || isTail ? geo.lead : geo.mid, isLead || isTail ? MAT[key].lead : MAT[key].mid); m.castShadow = true; m.receiveShadow = true;
    const holder = new THREE.Group(); holder.matrixAutoUpdate = false; if (isTail && !isLead) m.rotation.y = Math.PI; holder.add(m);
    const d = new THREE.Mesh(isLead || isTail ? geo.dl : geo.dm, DETM); d.rotation.y = m.rotation.y; d.castShadow = true; holder.add(d);
    const car = { holder, mesh: m, lead: isLead || isTail, tail: isTail && !isLead, panto: pc.includes(i), solo: false, tun: false }; if (car.panto) { const p = new THREE.Mesh(geo.panto, DETM); holder.add(p); } addDoors(car, key, m); list.push(car); }
  // (a car's holder joins the scene only while it is drawn on its own, see trainInst)
  // rubber gangway bellows stretched between every pair of cars, so no gap ever opens on curves or crossovers
  const G = GEO[key] || (GEO[key] = {}); if (!G.link) G.link = hoodGeo(/^N700/.test(key) ? 'n' : 'e', ...(DIM[key] || DIM.N700S)); const links = []; for (let i = 0; i < n - 1; i++) { const l = new THREE.Mesh(G.link, LINKM); l.castShadow = true; l.matrixAutoUpdate = false; links.push(l); }
  grp.matrixAutoUpdate = false; return { grp, list, links, key, n, len: n * CL };
}
// ---------- drawing the trains: every ordinary car on screen goes into one instanced draw per part (bodies, bogies, pantographs, bellows),
// so 20 trains at Tokyo take about as many draws as one. A car in a special state (door open, wrecked, seen through a hill) is drawn on its own.
const TPOOL = new Map(), INSTM = new WeakMap(), ROT180 = new THREE.Matrix4().makeRotationY(Math.PI), _tm = new THREE.Matrix4(), _t2 = new THREE.Matrix4(), _t3 = new THREE.Matrix4(), _fr = new THREE.Frustum(), _pm = new THREE.Matrix4(), _sph = new THREE.Sphere();
// the instanced copy of a material shares its textures and colours; own: the followed train, which writes alpha 0 so the speed blur leaves it sharp
function instMat(m, own, kind) { const k = (own ? 'own' : 'all') + (kind || ''), C = CARM.get(m); let U = INSTM.get(m); if (!U) INSTM.set(m, U = {}); if (U[k]) return U[k]; const c = m.clone(); for (const q of ['color', 'emissive']) if (m[q]) c[q] = m[q]; if (m.envMap) c.envMap = m.envMap; Object.defineProperty(c, 'emissiveIntensity', { get: () => m.emissiveIntensity, set() { } }); Object.defineProperty(c, 'envMapIntensity', { get: () => m.envMapIntensity, set() { } });
  if (C) patchCar(c, C, kind || 'b', own); else if (own) { c.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', '#include <opaque_fragment>\ngl_FragColor.a = 0.0;'); }; c.customProgramCacheKey = () => 'own'; }
  return (U[k] = c); }
const CAT = ['aW', 'aS', 'aD'];
function tpool(id, geo, mat, own, cast, recv, kind) { let P = TPOOL.get(id); if (P && P.n < P.cap) return P; const cap = P ? P.cap * 2 : 32, G = kind ? new THREE.BufferGeometry() : geo; if (kind) { for (const k in geo.attributes) G.setAttribute(k, geo.attributes[k]); G.setIndex(geo.index); for (const k of CAT) { const a = new THREE.InstancedBufferAttribute(new Float32Array(cap * 4), 4); a.setUsage(THREE.DynamicDrawUsage); if (P) a.array.set(P.im.geometry.attributes[k].array); G.setAttribute(k, a); } } const im = new THREE.InstancedMesh(G, instMat(mat, own, kind), cap); im.instanceMatrix.setUsage(THREE.DynamicDrawUsage); im.frustumCulled = false; im.castShadow = cast; im.receiveShadow = recv; im.matrixAutoUpdate = false; im.count = 0; if (!im.material.transparent) im.renderOrder = -1;
  const Q = { im, kind, n: 0, cap, last: P ? P.last : 0 }; if (P) { im.instanceMatrix.array.set(P.im.instanceMatrix.array); Q.n = P.n; root.remove(P.im); P.im.dispose(); } TPOOL.set(id, Q); if (DRYON || anim) gateAdd(im); root.add(im); return Q; }
const tput = (id, geo, mat, own, cast, recv, mx, kind, A) => { if (GL1()) kind = undefined; const P = tpool(id, geo, mat, own, cast, recv, kind); if (kind) for (let i = 0; i < 3; i++) P.im.geometry.attributes[CAT[i]].array.set(A[i], P.n * 4); mx.toArray(P.im.instanceMatrix.array, P.n++ * 16); };
const inHere = (cs, i) => { const S = !FT.on && camState.mode === 5 && IN_.st; return !!S && S.cs === cs && Math.abs(i - S.ci) < 3; }; // the car you are in and its neighbours have their real inside: the plain deck that stands for it from outside would show through their door windows
let SIGNS = null; const signDoors = (key, lead) => doorDefs(key, lead).filter(d => d.side > 0); // boards and numbers beside the doors (carsign.js)
const SEE = 260, SEEN = [], LEAFA = [[0, 1, 0, 1], [-1, 22440, 0, 0], [0, 0, 0, 0]]; // SEEN: the cars whose seats and people are looked up (occStep)
function trainInst(own) { // after the camera is placed: own = the consists that ride along with it (left out of the speed blur)
  noseStep();
  for (const P of TPOOL.values()) P.n = 0; SEEN.length = 0; const SG = GL1() ? null : SIGNS || (SIGNS = new CarSigns(root, im => { if (DRYON || anim) gateAdd(im); })), now = performance.now(); if (SG) SG.begin(CU.uNt.value);
  _fr.setFromProjectionMatrix(_pm.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse)); FPX.value = renderer.domElement.height * QL().s / 2; const pxm = FPX.value / Math.tan(camera.fov * R2 / 2), cp = camera.position, st = sun.target.position, shR = FT.on ? 190 : 385, shL = 14 + Math.min(60, 4 * Math.hypot(sun.position.x - st.x, sun.position.z - st.z) / Math.max(1, sun.position.y - st.y)); // shL: how far round a car its shadow can fall
  for (const cs of consists.values()) { if (!cs.grp.visible) continue; const key = cs.key, g = GEO[key], ow = own.includes(cs), t = key + (ow ? '*' : ''), M_ = MAT[key];
    for (let i = 0; i < cs.n; i++) { const c = cs.list[i], h = c.holder, solo = !!(cs.crId || c.xr); if (solo !== c.solo) { c.solo = solo; if (solo) cs.grp.add(h); else cs.grp.remove(h); }
      const l = cs.links && cs.links[i], ls = !!(cs.crId || (l && l.material !== LINKM)); if (l && ls !== !!l.parent) { if (ls) cs.grp.add(l); else cs.grp.remove(l); }
      if (cs.crId) continue; const p = h.position, d = Math.hypot(p.x - cp.x, p.y - cp.y, p.z - cp.z); _sph.center.copy(p); _sph.center.y += 2.5; _sph.radius = sun.castShadow && Math.hypot(p.x - st.x, p.z - st.z) < shR ? shL : 14; if (!_fr.intersectsSphere(_sph)) continue;
      if (l && !ls) tput('L' + key + (ow ? '*' : ''), g.link, LINKM, ow, true, false, l.matrix);
      if (solo || h === HID) continue; const mx = c.tail ? _tm.multiplyMatrices(h.matrixWorld, ROT180) : h.matrixWorld;
      const A = carFace(cs, i), od = c.doorOpen && .9 * pxm > d, dv = d / DW.zoom / DW.focus(p.x, p.y + 2, p.z) /* how far it looks: nearer through the zoom, further towards the edge (detail.js) */, fr = c.lead && g.leadF && !od && (c.plain = dv > 90 * QL().lod * (c.plain ? .9 : 1)), bm = c.lead ? M_.lead : M_.mid; if (d < SEE) SEEN.push(c, cs, i, d); if (od) c.doors.forEach((dd, k) => { A[2][k] = dd.o; });
      tput((od ? 'O' : fr ? 'F' : 'B') + (c.lead ? '1' : '0') + t, fr ? g.leadF : c.lead ? g.lead : g.mid, bm, ow, true, true, mx, od ? 'o' : 'b', A);
      if (od) c.doors.forEach((dd, k) => { if (!(dd.o > 0)) return; const D = dd.d, id = (c.lead ? '1' : '0') + k + t; LEAFA[0][0] = D.xc; tput('Q' + id, D.pg, bm, ow, false, false, _t2.multiplyMatrices(mx, _t3.makeTranslation(dd.px, 0, dd.pz)), 'q', LEAFA); if (!inHere(cs, i)) tput('W' + id, D.vg, WAYM, ow, false, false, mx); });
      if (c.fine = dv < (FT.on ? 45 : 140) * QL().lod * (c.fine ? 1.1 : 1)) tput((c.lead ? 'D1' : 'D0') + t, c.lead ? g.dl : g.dm, DETM, ow, true, false, mx); else if (.5 * pxm > .7 * d) tput((c.lead ? 'E1' : 'E0') + t, c.lead ? g.dlL : g.dmL, DETM, ow, false, false, mx); // bogies and wheels: left out once half a metre is under a pixel
      if (SG && dv < 90 * QL().lod && !cs.crId) { const no = carNoOf(cs.tr, cs.n, i); SG.put(key + (c.lead ? 1 : 0), ow, () => signDoors(key, c.lead), ...(DIM[key] || DIM.N700S).slice(0, 2), mx, cs.tr, no, carClass(key, cs.n, no) !== 'o', now); }
      if (c.panto && 2 * pxm > .7 * d) tput('P' + t, g.panto, DETM, ow, false, false, h.matrixWorld); } }
  if ((DRYON || anim) && !GL1()) for (const cs of consists.values()) { const key = cs.key, g = GEO[key], M_ = MAT[key], t = key + (own.includes(cs) ? '*' : ''); if (TPOOL.has('Q10' + t)) continue; for (const [l, b, G, D] of [['1', M_.lead, g.lead, doorDefs(key, true)], ['0', M_.mid, g.mid, doorDefs(key, false)]]) { tpool('O' + l + t, G, b, own.includes(cs), true, true, 'o'); tpool('Q' + l + '0' + t, D[0].pg, b, own.includes(cs), false, false, 'q'); } tpool('W10' + t, doorDefs(key, true)[0].vg, WAYM, own.includes(cs), false, false); } // an open door is drawn by programs of its own: made ready while the view opens
  for (const [id, P] of TPOOL) if (id[0] === 'D') P.im.castShadow = !FT.on; // from a platform the shade of the wheels is hidden under the car's own
  if (SG) SG.end();
  for (const P of TPOOL.values()) { P.im.count = P.n; P.im.visible = P.n > 0; if (P.n) { sendNew(P.im.instanceMatrix, P.n * 16); if (P.kind) for (const k of CAT) sendNew(P.im.geometry.attributes[k], P.n * 4); } } }
// only the numbers that changed go to the graphics chip: at Tokyo nearly all of the 300 cars in reach stand still, and all of them were sent again in every picture
const SENT = new WeakMap(); function sendNew(a, n) { let p = SENT.get(a); const q = a.array; if (!p) SENT.set(a, p = new Float32Array(q.length).fill(NaN)); let i = 0, j = n - 1; while (i < n && p[i] === q[i]) i++; if (i === n) return; while (p[j] === q[j]) j--; for (let k = i; k <= j; k++) p[k] = q[k];
  const w = a.updateRanges[0]; if (w) { const e = Math.max(w.start + w.count, j + 1); i = Math.min(i, w.start); j = e - 1; } a.clearUpdateRanges(); a.addUpdateRange(i, j - i + 1); a.needsUpdate = true; } // (a range still waiting was never sent: it stays in)
// ---------- shadows: most of what throws one stands still, on a platform and from a train too ----------
// Ground, stations and buildings are drawn into a shadow picture of their own, which is kept: anew only after 12 m of walking (30 m in a train, a third of a second at full speed), when the sun has moved, when something has come, or every few seconds.
// What moves (people, trains) is drawn on a copy of it, some 25 times a second. Before, all of it was drawn again in every picture while you walked
const SHC = { on: false, rt: null, size: 0, at: -1e9, c: new THREE.Vector3(1e9, 0, 0), d: new THREE.Vector3(0, 1, 0), sig: '', new: true, v: new THREE.Vector3() };
function shadowCopy(from, to) { const gl = renderer.getContext(), P = renderer.properties, a = P.get(from).__webglFramebuffer, b = P.get(to).__webglFramebuffer, n = SHC.size, S = renderer.state, sc = gl.isEnabled(gl.SCISSOR_TEST); S.bindFramebuffer(gl.DRAW_FRAMEBUFFER, b); gl.bindFramebuffer(gl.READ_FRAMEBUFFER, a); /* asked for directly: three.js forgets that binding a target for drawing binds it for reading too, and skipped this */ if (sc) gl.disable(gl.SCISSOR_TEST); gl.blitFramebuffer(0, 0, n, n, 0, 0, n, n, gl.DEPTH_BUFFER_BIT, gl.NEAREST); if (sc) gl.enable(gl.SCISSOR_TEST); S.bindFramebuffer(gl.READ_FRAMEBUFFER, null); gl.bindFramebuffer(gl.READ_FRAMEBUFFER, null); }
function footShadow(sm, f, args) { const now = performance.now(), T = sun.target.position, n = sun.shadow.mapSize.x, D = SHC.v.subVectors(sun.position, T);
  if (!SHC.rt || SHC.size !== n) { if (SHC.rt) SHC.rt.dispose(); const d = new THREE.DepthTexture(n, n, THREE.UnsignedIntType); d.minFilter = d.magFilter = THREE.NearestFilter; SHC.rt = new THREE.WebGLRenderTarget(n, n, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthTexture: d }); const r = renderer.getRenderTarget(); renderer.setRenderTarget(SHC.rt); renderer.setRenderTarget(r); SHC.size = n; SHC.new = true; }
  const still = new Set(); let sig = (HDN ? 1e6 : 0) + (root.visible ? 0 : 1e7); for (const c of CH.values()) if (c.grp && c.grp.visible) { still.add(c.grp); sig += c.id; } for (const e of PLL.values()) if (e.grp && e.grp.visible) { still.add(e.grp); sig += .5; } if (HOUSE) for (const P of [...HOUSE.P, HOUSE.S]) still.add(P.m); for (const o of root.children) if (o.userData.still && o.visible) { still.add(o); sig += .25; }
  const age = now - SHC.at, fresh = SHC.new || sig !== SHC.sig || T.distanceTo(SHC.c) > (SHC.r > 200 ? 30 : 12) || D.angleTo(SHC.d) > .003 && age > 100 || SHC.dirty && age > 500 || age > 4000;
  if (fresh) { SHC.c.copy(T); SHC.d.copy(D); } const a = sun.matrixWorld.elements.slice(12, 15), b = sun.target.matrixWorld.elements.slice(12, 15); sun.matrixWorld.setPosition(SHC.c.x + SHC.d.x, SHC.c.y + SHC.d.y, SHC.c.z + SHC.d.z); sun.target.matrixWorld.setPosition(SHC.c.x, SHC.c.y, SHC.c.z);
  const off = [], hide = o => { if (o.visible) { o.visible = false; off.push(o); } }, show = () => { for (const o of off) o.visible = true; off.length = 0; };
  if (fresh) { SHC.new = SHC.dirty = false; SHC.sig = sig; SHC.at = now; for (const o of root.children) if (!still.has(o)) hide(o); for (const o of scene.children) if (o !== root && !o.isLight) hide(o); sm.needsUpdate = true; f.apply(sm, args); show(); shadowCopy(sun.shadow.map, SHC.rt); }
  for (const o of still) hide(o); const clear = renderer.clear; renderer.clear = () => shadowCopy(SHC.rt, sun.shadow.map); try { sm.needsUpdate = true; f.apply(sm, args); } finally { renderer.clear = clear; show(); }
  sun.matrixWorld.setPosition(...a); sun.target.matrixWorld.setPosition(...b); }
// ---------- streamed world: 1 km chunks near the camera, 4 km chunks far away ----------
let HL = null, STL = [], cabOn = false, renderer, scene, farScene, camera, sun, hemi, fsun, fhemi, root, froot, waterMesh, nearWater, snowPts, rainSeg, el, hud, cv3;
let origin = null, KXF = 0, followTr = null, consists = new Map(), camState = { yaw: 2.6, pitch: .42, dist: 260, mode: 0, px: 0, pz: 0 }, tgt = new THREE.Vector3(), tgtInit = false, heading = 0;
const ky = 110574; const kx = () => KXF;
const toW = (lat, lon) => [(lon - origin.lon) * KXF, -(lat - origin.lat) * ky];
const fromW = (x, z) => [origin.lat - z / ky, origin.lon + x / KXF];
const tileF = (lat, lon, z) => { const n = 2 ** z, r = lat * R2; return [(lon + 180) / 360 * n, (1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2 * n]; };
const CH = new Map(), upQ = []; let WK = null, cid = 0;
const M = {}; // shared materials / geometries
let SHG = null; // its steps, a few milliseconds each: taken one per frame while the map is shown, all at once when something needs them now
const kitMats = () => { if (M.flat || !housePlan()) return; M.facA = wxPatch(wallMat()); M.flat = [wxPatch(wallMat(1)), M.facA]; M.flatS = flatShadow(); };
function sharedStep() { if (M.ok) return false; if ((SHG = SHG || shared0()).next().done) sharedEnd(); return true; }
function shared() { while (sharedStep()); }
function sharedEnd() { M.ok = 1; wxPatch(M.bld); wxPatch(M.road, 'road'); for (const k of ['bed', 'slab', 'deck', 'trk']) if (M[k]) wxPatch(M[k], 'trk'); for (const k of ['bar', 'stM', 'hoodM', 'pierM']) if (M[k]) wxPatch(M[k]); }
// Trees seen from the side are pictures that turn to the camera, single trees or whole clumps, one draw for each chunk. The pictures (trees.webp,
// drawn by tools/trees.py) hold how open each spot is to the sky, where snow settles first (red), light and shade (green) and the outline (blue),
// so one picture serves every season. Upper row: 3 cedars, 3 bare and 2 leafy trees; below: clumps of the same, and shrubs.
let TBB = false;
const TREE_LIT = `uniform float uBare, uAut, uLoad;
vec3 leafCol(float con, float r, float r2) { return con > .5 ? mix(vec3(.052, .1, .036), vec3(.036, .052, .036), uBare) * (.8 + .4 * r) : mix(vec3(.066, .108, .036) * (.72 + .56 * r), mix(vec3(.25, .085, .03), vec3(.29, .185, .055), r2) * (.6 + .6 * r), uAut * smoothstep(.0, .35, uAut * 1.3 - r * .35)); }`;
const TREE_AT = 'attribute vec4 aP; attribute vec3 aQ; uniform float uBare; uniform vec4 uNearB;\n', TREE_CELL = `float kd = floor(aQ.x), r1 = fract(aP.x * .713 + aP.z * .37), r2 = fract(aP.x * .291 + aP.z * .517), cl = step(4., kd); kd -= cl * 4.; float bare = step(r1 * .8 + .1, uBare), flip = step(.5, r2) * 2. - 1.;
      vec4 ce; vec2 sz; // the cell in the picture (x, y, width, height) and its size in metres
      vec4 ky = vec4(0., .4, .78, 1.), kw = vec4(.5, .5, .48, .3); // outline of the drawn part, heights and half widths: empty corners of a picture cost as much as the tree
      if (cl > .5) { float q = step(.5, r1); sz = vec2(34., 17.5); ce = kd < .5 ? vec4(q * .25, .5, .25, .25) : bare > .5 ? vec4(.5 + q * .25, .5, .25, .25) : vec4(q * .25, .75, .25, .25); }
      else if (kd < .5) { sz = vec2(10.8, 21.6); ky.yz = vec2(.3, .7); kw = vec4(.43, .42, .25, .08); ce = vec4(floor(r1 * 2.999) * .125, 0., .125, .5); }
      else if (kd < 1.5) { sz = vec2(10., 14.); ky = vec4(0., .2, .7, .885); kw = vec4(.36, .49, .49, .36); ce = vec4(bare > .5 ? .375 + floor(r2 * 2.999) * .125 : .75 + step(.5, r2) * .125, 0., .125, .5); }
      else if (bare > .5) { sz = vec2(8.6, 4.); ky.w = .89; kw.w = .39; ce = vec4(.5 + step(.5, r2) * .125, .75, .125, .25); } else { sz = vec2(5., 4.4); ce = vec4(.75 + step(.5, r2) * .125, 0., .125, .5); }
      vec4 lv = step(abs(vec4(0., 1., 2., 3.) - position.y), vec4(.5)); float py = dot(ky, lv), px = position.x * 2. * dot(kw, lv), sc = aP.w; if (position.z > .5) { py = position.y / 3.; px = position.x; vec2 w = (modelMatrix * vec4(aP.xyz, 1.)).xz; if (w.x > uNearB.x && w.y > uNearB.y && w.x < uNearB.z && w.y < uNearB.w) sc = 0.; } // the far map: plain cards, and none where the near map stands in front
      vMapUv = vec2(ce.x + (.5 + px * flip * .992) * ce.z, ce.y + (1. - py * .996 - .002) * ce.w);\n`,
  // turned to the eye (or, for the shadow, to the sun) about its foot, and leaning back a little when seen from above
  treeUp = to => `vec3 bc = (modelMatrix * vec4(aP.xyz, 1.)).xyz, bv = normalize(${to}); vec2 bd = bv.xz / max(length(bv.xz), .001), br = vec2(bd.y, -bd.x); vec3 bu = normalize(vec3(0., 1., 0.) - bv * bv.y * .6);\n`,
  TREE_POS = `vec2 bo = br * px * sz.x * sc; vec3 transformed = aP.xyz + vec3(bo.x, dot(aQ.yz, bo), bo.y) + bu * py * sz.y * sc * (.9 + .2 * r2);\n`;
const treeShadow = tex => { const m = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: tex, side: THREE.DoubleSide }); m.onBeforeCompile = s => { s.uniforms.uBare = WXU.uBare; s.uniforms.uSunD = WXU.uSunD; s.uniforms.uNearB = WXU.uNearB;
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform vec3 uSunD;\n' + TREE_AT).replace('#include <uv_vertex>', TREE_CELL).replace('#include <begin_vertex>', treeUp('uSunD') + TREE_POS);
    s.fragmentShader = s.fragmentShader.replace('#include <map_fragment>', 'if (texture2D(map, vMapUv).b < .45) discard;'); }; m.customProgramCacheKey = () => 'bbsh'; return m; };
// lit at the corners, not in every pixel: a forest is many layers of cards, so what one pixel of it costs decides the frame rate
function bbMat(tex) { const m = new THREE.MeshBasicMaterial({ map: tex }); m.side = THREE.DoubleSide; m.extensions = { derivatives: true }; m.onBeforeCompile = s => { bindWX(s);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + SNF + TREE_LIT + TREE_AT.replace('uniform float uBare;', '') + 'uniform vec3 uSunD, uSunC, uHemS, uHemG; varying vec4 vTC; varying vec4 vLt;').replace('#include <uv_vertex>', TREE_CELL)
      .replace('#include <begin_vertex>', treeUp('cameraPosition - bc') + TREE_POS + `float bk = kd < .5 ? 0. : bare, ns = cl > .5 ? .25 : kd > .5 && bare > .5 ? .4 : 1.5; // a single round crown has a bright and a dark side, a row of them does not
      vec3 bn = normalize(vec3(br.x * px * ns + bd.x * .45, .8, br.y * px * ns + bd.y * .45)); vLt = vec4(uSunC * max(dot(bn, uSunD), 0.) + mix(uHemG, uHemS, .5 * bn.y + .5), uLoad * smoothstep(.0, .25, snDep(bc.y)));
      vTC = vec4(mix(leafCol(kd < .5 ? 1. : 0., r1, r2), vec3(.125, .106, .094) * (.75 + .5 * r1), bk), bk);`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uGain; varying vec4 vTC; varying vec4 vLt;').replace('#include <map_fragment>', `vec4 tx = texture2D(map, vMapUv, -.6); vec2 mp = vMapUv * vec2(2048., 1024.); float ml = max(0., .5 * log2(max(dot(dFdx(mp), dFdx(mp)), dot(dFdy(mp), dFdy(mp)))) - .6), bk = vTC.w, load = vLt.w;
      float cut = .5; if (bk > .5 && ml > .4) cut = mix(.5, .28 + .5 * fract(sin(dot(floor(mp / exp2(floor(ml + .5))), vec2(12.99, 78.23))) * 43758.5), min(1., ml - .4)); // twigs finer than a pixel: a crown one can see through
      if (tx.b * (1. + ml * mix(.3, .08, bk)) < cut) discard; float sk = smoothstep(1. - load, 1.24 - load, tx.r + .1 * load) * step(.01, load);
      vec3 snw = vec3(.86, .89, .94) * uGain; diffuseColor.rgb = mix(vTC.rgb * mix(.22 + 1.75 * tx.g, .05 + 2.3 * tx.g, bk), snw * (.5 + .5 * smoothstep(.1, .6, tx.g)), sk);
      diffuseColor.rgb = mix(diffuseColor.rgb, snw * .8, bk * .05 * smoothstep(.3, 2.2, ml) * step(.01, load)) * vLt.rgb; // bare twigs too fine to draw: the snow behind shows through`); };
  m.customProgramCacheKey = () => 'bb'; return m; }
// the roof of the forest, for the view from above: crowns from a picture laid over the sheet, lit by its own slopes
function canoMat(tex) { const m = new THREE.MeshLambertMaterial({ map: tex }); m.onBeforeCompile = s => { bindWX(s);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float uRoof; varying vec3 vWP; varying vec2 vCE;').replace('#include <uv_vertex>', 'vCE = uv;').replace('#include <begin_vertex>', '#include <begin_vertex>\ntransformed.y -= (1. - uRoof) * 4.5; vWP = (modelMatrix * vec4(transformed, 1.)).xyz; vMapUv = vWP.xz / 30.;').replace('#include <beginnormal_vertex>', 'vec3 objectNormal = normalize(normal + vec3(0., .5, 0.));');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + SNF + TREE_LIT + 'uniform float uRoof; varying vec3 vWP; varying vec2 vCE;').replace('#include <map_fragment>', `vec3 tx = texture2D(map, vMapUv).rgb; vec3 t2 = texture2D(map, vMapUv * .23 + .4).rgb; float con = smoothstep(.5, .6, vCE.x + (t2.b - .3) * .5), g = mix(tx.b, tx.r, con), load = uLoad * smoothstep(.0, .25, snDep(vWP.y));
      if (vCE.y + (g - .4) * .5 < .62 || (1. - con) * uBare > .5) discard; // ragged edge; bare woods have no roof, their trees and the snowy floor show
      float bare = uBare * (1. - con); vec3 tc = mix(leafCol(con, t2.r * 1.6, tx.g), vec3(.125, .106, .094), bare) * (.18 + 1.9 * g); float sk = mix(smoothstep(1. - load, 1.45 - load, tx.g * .75 + .1 + .2 * t2.g) * .8, smoothstep(.0, .3, snDep(vWP.y)) * clamp(.12 + .75 * (1. - g * 1.6), 0., 1.), bare) * step(.01, load);
      tc *= mix(.42, 1., uRoof); // seen from the side it is the shade under and between the crowns that stand before it
      diffuseColor.rgb = mix(tc, vec3(.86, .89, .94) * uGain * (.55 + .45 * smoothstep(.1, .6, g)), sk);`); };
  m.customProgramCacheKey = () => 'cano'; return m; }
const treePic = (f, rep) => { const t = new THREE.TextureLoader().load(f + '?v=20'); t.flipY = false; if (rep) t.anisotropy = 4; if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; };
function* shared0() {
  { const tx = treePic('trees.webp'); M.bbM = bbMat(tx); M.bbS = treeShadow(tx); } M.canM = canoMat(treePic('crown.webp', 1)); M.bbP = new THREE.Float32BufferAttribute([0, 1, 2, 3].flatMap(y => [-.5, y, 0, .5, y, 0]), 3); M.bbI = new THREE.Uint16BufferAttribute([0, 2, 4].flatMap(a => [a, a + 1, a + 3, a, a + 3, a + 2]), 1); M.bbF = new THREE.Float32BufferAttribute([-.5, 0, 1, .5, 0, 1, -.5, 3, 1, .5, 3, 1], 3); M.bbJ = new THREE.Uint16BufferAttribute([0, 1, 3, 0, 3, 2], 1);
  // the snow shapes made in the worker, lifted by the depth of the day
  M.cap = new THREE.MeshLambertMaterial({ color: 0xffffff, side: THREE.DoubleSide }); M.cap.onBeforeCompile = s => { bindWX(s); s.uniforms.uDet = { value: DET_T };
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + SNF + 'attribute float sw; varying vec3 vWP; varying float vD;').replace('#include <begin_vertex>', `#include <begin_vertex>
      vWP = (modelMatrix * vec4(transformed, 1.)).xyz; vD = snDep(vWP.y); transformed.y += vD < .03 ? -.6 : sw * 1.6 * min(vD, 1.7) * (vD < 1. ? 1. : mix(1., .8, vD - 1.));`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + SNF + 'uniform sampler2D uDet; varying vec3 vWP; varying float vD;').replace('#include <map_fragment>', 'if (vD < .03) discard; { float d1 = texture2D(uDet, vWP.xz / 6.3).r, d2 = texture2D(uDet, vWP.xz / 1.1).r; diffuseColor.rgb = vec3(.905, .925, .955) * uGain * (.955 + .05 * d1 + .03 * d2); }'); }; M.cap.customProgramCacheKey = () => 'cap';
  M.vc = nightTop(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }), 'vc');
  M.bld = nightTop(new THREE.MeshLambertMaterial({ vertexColors: true }), 'bld');
  { const L = []; for (let t = 0; t < 10; t++) { yield; const map = facadeTex(t); yield; L.push(facPatch(new THREE.MeshLambertMaterial({ map, emissiveMap: facadeTex(t, 1), emissive: 0x000000, vertexColors: true }), t === 6 ? 2 : t === 5 || t === 7 || t === 8 ? 1 : 0)); } M.fac = L; } yield;
  M.rf = [0, 1, 2].map(t => wxPatch(new THREE.MeshLambertMaterial({ map: roofTex(t), vertexColors: true, side: THREE.DoubleSide })));
  yield; if (!housePlan() && renderer.capabilities.isWebGL2) { const a = arrayTex(M.fac.map(m => m.map)); yield; M.facA = facPatch(arrayMat(a, arrayTex(M.fac.map(m => m.emissiveMap))), 'array'); yield; M.rfA = wxPatch(arrayMat(arrayTex(M.rf.map(m => m.map)), null, { side: THREE.DoubleSide })); M.fac.push(M.facA); }
  M.road = new THREE.MeshLambertMaterial({ vertexColors: true, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 });
  M.bed = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 });
  if (trackReady(renderer)) { M.trk = aheadTrack(trackMat()); TUNMAT.defines = { TK: 1 }; TUNMAT.needsUpdate = true; }
  M.deck = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  yield; { // viaduct deck (u across, v = 5 m along): concrete cable-trough lids on both edges, one lid every 1 m, and a joint line per metre
    const c = document.createElement('canvas'); c.width = 128; c.height = 320; const g = c.getContext('2d'); g.fillStyle = '#c2c3c4'; g.fillRect(0, 0, 128, 320);
    for (let i = 0; i < 900; i++) { const v = 150 + Math.random() * 70 | 0; g.fillStyle = `rgba(${v},${v},${v},.4)`; g.fillRect(Math.random() * 128, Math.random() * 320, 2, 2); }
    for (const x0 of [4, 100]) { g.fillStyle = '#d8d8d6'; g.fillRect(x0, 0, 24, 320); for (let k = 0; k < 5; k++) { g.fillStyle = '#5c5d5f'; g.fillRect(x0, k * 64, 24, 5); g.fillStyle = '#8b8c8e'; g.fillRect(x0 + 10, k * 64 + 28, 4, 8); } }
    g.fillStyle = 'rgba(70,70,72,.45)'; for (let k = 0; k < 5; k++) g.fillRect(28, k * 64, 72, 2);
    const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; M.deck.map = t; M.deck.needsUpdate = true; }
  M.pierG = new THREE.BoxGeometry(2.6, 1, 6); M.pierM = new THREE.MeshLambertMaterial({ color: 0xaeb1b4 });
  M.poleG = new THREE.CylinderGeometry(.18, .22, 8.5, 6); M.poleG.translate(0, 4.25, 0); M.poleM = new THREE.MeshLambertMaterial({ color: 0x8d9298 }); M.armG = new THREE.BoxGeometry(.2, .2, 4.4);
  M.colG = new THREE.CylinderGeometry(.25, .25, 4, 6); M.colG.translate(0, 2, 0); M.colM = new THREE.MeshLambertMaterial({ color: 0x9aa1a8 });
  { const c = document.createElement('canvas'); c.width = 128; c.height = 64; const g = c.getContext('2d'); g.fillStyle = '#7d756c'; g.fillRect(0, 0, 128, 64);
    for (let i = 0; i < 1400; i++) { const v = 70 + Math.random() * 90 | 0; g.fillStyle = `rgb(${v},${v - 6},${v - 12})`; g.fillRect(Math.random() * 128, Math.random() * 64, 2 + Math.random() * 2, 2 + Math.random() * 2); }
    g.fillStyle = '#a9a8a3'; g.fillRect(8, 22, 112, 20); g.fillStyle = 'rgba(0,0,0,.25)'; g.fillRect(8, 40, 112, 2); g.fillStyle = '#5a5550'; for (const x of [34, 90]) g.fillRect(x, 26, 6, 12);
    const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; M.bed.map = t; M.bed.needsUpdate = true; }
  yield; { // slab track: 4.95 m precast slab, mortar joint, rail fastenings every 0.625 m
    const c = document.createElement('canvas'); c.width = 128; c.height = 256; const g = c.getContext('2d'); g.fillStyle = '#a7a59f'; g.fillRect(0, 0, 128, 256);
    for (let i = 0; i < 700; i++) { const v = 150 + Math.random() * 30 | 0; g.fillStyle = `rgba(${v},${v},${v - 4},.35)`; g.fillRect(Math.random() * 128, Math.random() * 256, 2, 2); }
    g.fillStyle = '#6d6a64'; g.fillRect(0, 0, 128, 5); g.fillStyle = '#8f8c86'; g.fillRect(0, 5, 128, 3); g.fillStyle = 'rgba(0,0,0,.12)'; g.fillRect(52, 20, 24, 210);
    for (let k = 0; k < 8; k++) { const y = 12 + k * 31; for (const x of [28, 94]) { g.fillStyle = '#4b4a48'; g.fillRect(x - 9, y, 18, 10); g.fillStyle = '#2f2e2c'; g.fillRect(x - 3, y + 2, 6, 6); } }
    const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
    M.slab = new THREE.MeshLambertMaterial({ map: t, vertexColors: true, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }); }
  yield; { // viaduct sound barrier: 8 m of wall (u) by its 1.8 m height (v); the seams sliding past the window are what show the real speed
    const c = document.createElement('canvas'); c.width = 512; c.height = 128; const g = c.getContext('2d'); g.fillStyle = '#d9d9d4'; g.fillRect(0, 0, 512, 128);
    for (let i = 0; i < 2600; i++) { const v = 196 + Math.random() * 40 | 0; g.fillStyle = `rgba(${v},${v},${v - 6},.45)`; g.fillRect(Math.random() * 512, Math.random() * 128, 2, 2); }
    for (let k = 0; k < 9; k++) { const x = Math.random() * 512, w = 6 + Math.random() * 22, gr = g.createLinearGradient(0, 18, 0, 128); gr.addColorStop(0, 'rgba(90,88,80,.22)'); gr.addColorStop(1, 'rgba(90,88,80,0)'); g.fillStyle = gr; g.fillRect(x, 18, w, 110); }
    for (let k = 0; k < 4; k++) { g.fillStyle = k % 2 ? 'rgba(120,118,110,.18)' : 'rgba(255,255,255,.12)'; g.fillRect(k * 128, 0, 128, 128); }
    g.fillStyle = '#f2f2ee'; g.fillRect(0, 0, 512, 14); g.fillStyle = 'rgba(0,0,0,.28)'; g.fillRect(0, 14, 512, 4);
    for (let k = 0; k < 4; k++) { const x = k * 128; g.fillStyle = '#4a4a48'; g.fillRect(x, 0, k ? 6 : 9, 128); g.fillStyle = 'rgba(255,255,255,.5)'; g.fillRect(x + (k ? 6 : 9), 0, 3, 128); }
    g.fillStyle = 'rgba(60,60,58,.3)'; for (let k = 0; k < 4; k++) for (const y of [44, 96]) g.fillRect(k * 128 + 60, y, 8, 5);
    const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
    M.bar = new THREE.MeshLambertMaterial({ map: t, vertexColors: true, side: THREE.DoubleSide }); }
  yield; const mergeG = parts => { const P = [], N = [], C = [], I = []; for (const [geo, col, m] of parts) { const g = geo.clone().applyMatrix4(m), o = P.length / 3, cc = new THREE.Color(col); P.push(...g.attributes.position.array); N.push(...g.attributes.normal.array); for (let i = 0; i < g.attributes.position.count; i++) C.push(cc.r, cc.g, cc.b); for (const v of g.index.array) I.push(v + o); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); return g; };
  const Mx = (x, y, z, rz = 0, sx = 1, sy = 1, sz = 1) => new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, 0, rz)), new THREE.Vector3(sx, sy, sz));
  const B1 = new THREE.BoxGeometry(1, 1, 1), steel = 0x8e959c;
  { const P = [[B1, steel, Mx(0, 8.9, 0, 0, 1, .14, .14)], [B1, steel, Mx(0, 8.1, 0, 0, 1, .12, .12)]]; for (let k = 0; k < 16; k++) { const x = -.5 + (k + .5) / 16; P.push([B1, steel, Mx(x, 8.5, 0, k % 2 ? .9 : -.9, .06, .9, .05)]); }
    M.portalG = mergeG(P); M.portalM = new THREE.MeshLambertMaterial({ vertexColors: true }); }
  { const C1 = new THREE.CylinderGeometry(.13, .13, .05, 10), P = [[B1, 0x6f767d, Mx(0, 7.95, 0, 0, .05, .5, .05)]]; for (let k = 0; k < 6; k++) P.push([C1, 0x7a4a32, Mx(0, 7.6 - k * .07, 0)]);
    P.push([B1, 0x6f767d, Mx(0, 6.9, 0, 0, .04, 1.1, .04)], [B1, 0x6f767d, Mx(.25, 6.45, 0, .9, .04, .6, .04)]); M.hangG = mergeG(P); }
  M.boxG = new THREE.BoxGeometry(1, 1, 1); M.stM = new THREE.MeshLambertMaterial({ color: 0xd9d2c3 });
  yield; { // tunnel portal: concrete headwall with a horseshoe opening, wing walls, and a cut-and-cover hood reaching out of the hill
    const C = 0x9c9890, horse = (sh, r, yc, w) => { sh.moveTo(-w, 0); sh.lineTo(-w, yc); sh.absarc(0, yc, r, Math.PI, 0, true); sh.lineTo(w, 0); sh.lineTo(-w, 0); };
    const wall = new THREE.Shape(); wall.moveTo(-9, -1.5); wall.lineTo(9, -1.5); wall.lineTo(9, 10.5); wall.lineTo(-9, 10.5); wall.lineTo(-9, -1.5); const hole = new THREE.Path(); horse(hole, 5.8, 4.2, 5.8); wall.holes.push(hole);
    const head = new THREE.ExtrudeGeometry(wall, { depth: 1.2, bevelEnabled: false }); head.rotateY(-Math.PI / 2); head.translate(.6, 0, 0); // face plane spans local z (across) and y
    const ring = new THREE.Shape(); horse(ring, 6.6, 4.2, 6.6); const rh = new THREE.Path(); horse(rh, 5.8, 4.2, 5.8); ring.holes.push(rh); const hoodEnd = new THREE.ExtrudeGeometry(ring, { depth: 14, bevelEnabled: false }); hoodEnd.rotateY(-Math.PI / 2); hoodEnd.translate(-.6, 0, 0);
    const wing = new THREE.BoxGeometry(10, 6, .8); const wings = [wing.clone().rotateY(.55).translate(-3.5, 2, 11.5), wing.clone().rotateY(-.55).translate(-3.5, 2, -11.5)];
    const cap = new THREE.BoxGeometry(1.6, .8, 19); cap.translate(0, 10.9, 0);
    const parts = [head, hoodEnd, ...wings, cap].map(g => g.index ? g.toNonIndexed() : g); const P = [], N = [], Cc = [], c3 = new THREE.Color(C);
    for (const g of parts) { g.computeVertexNormals(); P.push(...g.attributes.position.array); N.push(...g.attributes.normal.array); for (let i = 0; i < g.attributes.position.count; i++) { const k = .92 + .08 * Math.random(); Cc.push(c3.r * k, c3.g * k, c3.b * k); } }
    M.hoodG = new THREE.BufferGeometry(); M.hoodG.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); M.hoodG.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); M.hoodG.setAttribute('color', new THREE.Float32BufferAttribute(Cc, 3));
    M.hoodM = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide });
    const dark = new THREE.Shape(); horse(dark, 5.8, 4.2, 5.8); M.holeG = new THREE.ShapeGeometry(dark, 12); M.holeG.rotateY(-Math.PI / 2); M.holeG.translate(3, 0, 0); M.holeM = new THREE.MeshBasicMaterial({ color: 0x07080a, side: THREE.DoubleSide }); } }
// facade tiles: one bay (u 0..1) by one storey (v 0..1); canvas row 0 is the ceiling, row 256 the floor. The strip u < .17 is plain
// wall in every tile (walls too short for a window use it). Walls are near white: the building's colour comes from its vertex colour.
// all ten facades (and the three roofs) in one array texture, so the walls of a whole chunk are one draw instead of up to ten. The
// attribute lay picks the picture. Without WebGL 2 each picture keeps its own material and the merged walls are drawn in groups
let WHITE = null;
function arrayTex(list) { const S = 256, D = new Uint8Array(S * S * 4 * list.length); list.forEach((t, k) => { const c = t.image, q = c.getContext('2d').getImageData(0, 0, S, S).data; for (let y = 0; y < S; y++) D.set(q.subarray((S - 1 - y) * S * 4, (S - y) * S * 4), (k * S + y) * S * 4); });
  const a = new THREE.DataArrayTexture(D, S, S, list.length); a.format = THREE.RGBAFormat; a.type = THREE.UnsignedByteType; a.colorSpace = THREE.SRGBColorSpace; a.wrapS = a.wrapT = THREE.RepeatWrapping; a.magFilter = THREE.LinearFilter; a.minFilter = THREE.LinearMipmapLinearFilter; a.generateMipmaps = true; a.anisotropy = 8; a.unpackAlignment = 4; a.needsUpdate = true; return a; }
function arrayMat(tex, lit, o) { if (!WHITE) { WHITE = new THREE.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1); WHITE.needsUpdate = true; }
  const m = new THREE.MeshLambertMaterial({ map: WHITE, ...(lit ? { emissiveMap: WHITE, emissive: 0x000000 } : {}), vertexColors: true, ...o });
  m.onBeforeCompile = s => { s.uniforms.uArr = { value: tex }; if (lit) s.uniforms.uArrL = { value: lit };
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float lay; varying float vLay;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvLay = lay;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nuniform mediump sampler2DArray uArr${lit ? ', uArrL' : ''}; varying float vLay;`).replace('#include <map_fragment>', 'float lay = floor( vLay + .5 ); diffuseColor *= texture( uArr, vec3( vMapUv, lay ) );\n#include <map_fragment>'); };
  m.customProgramCacheKey = () => 'arr' + !!lit; return m; }
function facadeTex(t, lit) { const S = 256, c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d', { willReadFrequently: true }); /* read back for the array texture: fetching it from the graphics chip took most of a second for all of them */ let sd = 11 + t * 37; const R = () => { sd = (sd * 16807) % 2147483647; return sd / 2147483647; };
  const F = (col, x, y, w, h) => { g.fillStyle = col; g.fillRect(x, y, w, h); }, W = (col, x, y, w, h) => { if (!lit) F(col, x, y, w, h); }, L = (col, x, y, w, h) => { if (lit) F(col, x, y, w, h); };
  const noise = (a, n = 1400) => { if (lit) return; for (let i = 0; i < n; i++) { g.fillStyle = `rgba(0,0,0,${R() * a})`; g.fillRect(R() * S, R() * S, 2, 2); } };
  const glass = (x, y, w, h, warm = '#ffd8a0') => { if (lit) { F(warm, x, y, w, h); return; } const gr = g.createLinearGradient(0, y, 0, y + h); gr.addColorStop(0, '#aebfcc'); gr.addColorStop(.55, '#55636f'); gr.addColorStop(1, '#3a444d'); F(gr, x, y, w, h); F('rgba(255,255,255,.14)', x, y, w * .28, h); };
  const curtain = (x, y, w, h) => W('rgba(236,232,222,.8)', x, y, w, h);
  F(lit ? '#000' : '#fbfaf7', 0, 0, S, S);
  if (t === 0) { // house, horizontal siding, sliding window (引き違い窓) under its shutter box
    if (!lit) for (let y = 0; y < S; y += 14) { F('rgba(0,0,0,.07)', 0, y, S, 2); F('rgba(255,255,255,.5)', 0, y + 2, S, 1); } noise(.04);
    W('#b9bec3', 54, 56, 148, 14); W('#9ea4aa', 54, 68, 148, 2); W('#c9cdd1', 54, 70, 148, 110); glass(60, 76, 66, 98); glass(130, 76, 66, 98); W('#c9cdd1', 124, 72, 8, 106); curtain(60, 76, 30, 98); W('#9aa1a7', 50, 180, 156, 4); }
  if (t === 1) { // house, rendered wall, two tall casement windows
    noise(.07, 2600); for (const x of [64, 140]) { W('#4c4038', x - 5, 66, 62, 120); glass(x, 71, 52, 110); } curtain(140, 71, 24, 110); W('#8a8178', 58, 186, 140, 4); }
  if (t === 2) { // front door (玄関) with its little canopy and porch light, on siding
    if (!lit) for (let y = 0; y < S; y += 14) { F('rgba(0,0,0,.07)', 0, y, S, 2); F('rgba(255,255,255,.5)', 0, y + 2, S, 1); } noise(.04);
    W('#5d6064', 66, 50, 124, 10); W('#4a4d50', 70, 60, 116, 3); W('#3d3a37', 84, 66, 88, 190); W('#7b5a3e', 90, 72, 76, 184); if (!lit) for (let x = 96; x < 166; x += 10) F('rgba(0,0,0,.12)', x, 76, 2, 176);
    glass(150, 82, 8, 150, '#ffcf8a'); W('#c9a96a', 150, 160, 4, 10); W('#ece7d8', 182, 92, 12, 18); L('#fff0c8', 180, 88, 16, 26); }
  if (t === 3) { // apartment (アパート): sliding glass door to a balcony, metal railing, outdoor unit of the air conditioner
    noise(.04); W('#e9e8e4', 0, 0, S, 14); W('rgba(0,0,0,.15)', 0, 14, S, 3); W('#babfc3', 40, 34, 176, 222); glass(46, 40, 80, 216); glass(130, 40, 80, 216); curtain(46, 40, 34, 120);
    W('#6f767c', 30, 154, 196, 7); if (!lit) for (let x = 34; x < 226; x += 9) F('#80878d', x, 161, 3, 95); W('#e4e5e3', 176, 214, 38, 34); W('#9aa0a4', 182, 222, 26, 18); }
  if (t === 4) { // mansion (マンション): slab edge, deep balcony with frosted panel, sliding doors behind
    noise(.03); W('#efeeea', 0, 0, S, 26); W('rgba(0,0,0,.22)', 0, 26, S, 6); W('#8e959b', 0, 32, 6, 224); glass(26, 40, 98, 112); glass(132, 40, 98, 112); W('#a9b0b6', 124, 40, 8, 112); curtain(132, 40, 40, 112);
    W('#d7dde0', 0, 150, S, 106); W('rgba(0,0,0,.08)', 0, 150, S, 4); W('#7d848a', 0, 146, S, 5); }
  if (t === 5) { // small office / mixed-use building: tiled wall, aluminium window with a transom
    if (!lit) { for (let y = 0; y < S; y += 9) F('rgba(0,0,0,.05)', 0, y, S, 1); for (let y = 0; y < S; y += 18) for (let x = (y / 18 % 2) * 12; x < S; x += 24) F('rgba(0,0,0,.05)', x, y, 1, 9); } noise(.04);
    W('#aeb4b9', 44, 52, 168, 150); glass(50, 58, 156, 36, '#fff4dc'); glass(50, 98, 76, 98, '#fff4dc'); glass(130, 98, 76, 98, '#fff4dc'); W('#aeb4b9', 50, 94, 156, 4); W('#80868b', 40, 202, 176, 5); }
  if (t === 6) { // shopfront: sign band, awning edge, glazed front with goods inside
    W('#f3f2ee', 0, 6, S, 50); for (let i = 0; i < 4; i++) W(['#c8423a', '#2f5d9c', '#2b7a4b', '#d58a1e'][(i + t) % 4], 22 + i * 56, 18, 36 + R() * 10, 26); L('#fff6dc', 0, 6, S, 50);
    W('#8a8f94', 0, 56, S, 12); W('#5c6166', 0, 68, S, 6); W('#6f7479', 14, 74, 228, 182); glass(20, 80, 104, 176, '#fff1cf'); glass(132, 80, 104, 176, '#fff1cf');
    if (!lit) { for (const y of [130, 180, 226]) F('rgba(240,226,200,.35)', 24, y, 208, 5); F('rgba(0,0,0,.25)', 20, 236, 216, 20); } }
  if (t === 7) { // glass curtain wall: spandrel band, two panes per bay
    W('#3e4852', 0, 0, S, 36); W('#56616b', 0, 32, S, 4); if (!lit) { const gr = g.createLinearGradient(0, 36, S, S); gr.addColorStop(0, '#9fb6c8'); gr.addColorStop(.5, '#6e8597'); gr.addColorStop(1, '#8fa6b8'); F(gr, 0, 36, S, 220); F('rgba(255,255,255,.12)', 0, 36, 60, 220); }
    else { F('#ffe9c4', 6, 40, 118, 216); F('#fff3dc', 132, 40, 118, 216); } W('#4d5862', 0, 36, 6, 220); W('#4d5862', 125, 36, 6, 220); }
  if (t === 8) { // factory / warehouse: corrugated sheeting, a strip of small windows high up
    if (!lit) for (let x = 0; x < S; x += 10) { F('rgba(0,0,0,.1)', x, 0, 3, S); F('rgba(255,255,255,.35)', x + 5, 0, 2, S); } noise(.03);
    W('#8d9398', 34, 26, 188, 38); for (let x = 38; x < 218; x += 30) glass(x, 30, 26, 30, '#f6e6c2'); W('rgba(0,0,0,.12)', 0, 248, S, 8); }
  if (t === 9) { // farmhouse: clapboard (下見板) below, plaster above, wooden glazed doors with a lattice
    noise(.05, 2000); W('#5a4535', 0, 150, S, 106); if (!lit) for (let y = 156; y < S; y += 12) { F('rgba(0,0,0,.3)', 0, y, S, 2); F('rgba(255,255,255,.08)', 0, y + 2, S, 1); }
    W('#4a3a2c', 46, 62, 164, 112); glass(52, 68, 152, 100, '#ffe2a8'); if (!lit) { F('rgba(240,236,224,.55)', 52, 68, 152, 100); for (let x = 52; x <= 204; x += 38) F('#4a3a2c', x - 2, 68, 4, 100); for (let y = 68; y <= 168; y += 25) F('#4a3a2c', 52, y - 1, 152, 3); }
    else for (let x = 52; x <= 204; x += 38) F('#000', x - 2, 68, 4, 100); W('#4a3a2c', 0, 146, S, 6); }
  const tx = new THREE.CanvasTexture(c); tx.wrapS = tx.wrapT = THREE.RepeatWrapping; tx.anisotropy = 8; if (!lit) tx.colorSpace = THREE.SRGBColorSpace; return tx; }
// roof tiles, 1 unit = 2 m of roof: u along the eaves, v up the slope (canvas row 0 is the ridge side)
function roofTex(t) { const S = 256, c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d', { willReadFrequently: true }); let sd = 5 + t * 13; const R = () => { sd = (sd * 16807) % 2147483647; return sd / 2147483647; };
  g.fillStyle = '#e4e4e4'; g.fillRect(0, 0, S, S);
  if (t === 0) { // clay tile (桟瓦): rolls down the slope every 32 px, a shadow at each course
    for (let x = 0; x < S; x += 32) { const gr = g.createLinearGradient(x, 0, x + 32, 0); gr.addColorStop(0, '#9a9a9a'); gr.addColorStop(.35, '#f2f2f2'); gr.addColorStop(.75, '#d8d8d8'); gr.addColorStop(1, '#8c8c8c'); g.fillStyle = gr; g.fillRect(x, 0, 32, S); }
    for (let y = 0; y < S; y += 32) { g.fillStyle = 'rgba(0,0,0,.28)'; g.fillRect(0, y + 28, S, 4); g.fillStyle = 'rgba(255,255,255,.18)'; g.fillRect(0, y, S, 3); } }
  if (t === 1) { // slate shingles (化粧スレート): courses of 21 px, staggered joints
    for (let r = 0, y = 0; y < S; r++, y += 21.33) { for (let x = (r % 2) * 24 - 48; x < S; x += 48) { const v = 205 + R() * 40 | 0; g.fillStyle = `rgb(${v},${v},${v})`; g.fillRect(x + 1, y, 46, 21); g.fillStyle = 'rgba(0,0,0,.35)'; g.fillRect(x, y, 2, 21); }
      g.fillStyle = 'rgba(0,0,0,.4)'; g.fillRect(0, y + 18, S, 3); } }
  if (t === 2) { // standing-seam metal: a seam every 32 px
    for (let x = 0; x < S; x += 32) { g.fillStyle = 'rgba(255,255,255,.7)'; g.fillRect(x, 0, 3, S); g.fillStyle = 'rgba(0,0,0,.28)'; g.fillRect(x + 3, 0, 3, S); }
    for (let i = 0; i < 600; i++) { g.fillStyle = `rgba(0,0,0,${R() * .04})`; g.fillRect(R() * S, R() * S, 3, 3); } }
  const tx = new THREE.CanvasTexture(c); tx.wrapS = tx.wrapT = THREE.RepeatWrapping; tx.anisotropy = 8; tx.colorSpace = THREE.SRGBColorSpace; return tx; }
// at night only some windows are lit: each whole bay (the integer part of the uv) draws its own lot, and its own light: Japanese homes
// mostly cool daylight or neutral ceiling lights, some warm 電球色 or old incandescent, now and then the blue of a TV; offices mostly
// fluorescent white. Each lit bay is a little brighter or dimmer than the next. kind: 0 home, 1 office, 2 shop (keeps its sign colours)
// lamps light walls, floors and the underside of a roof; what faces the night sky stays dark
const uNit = { value: 0 }; function nightTop(m, key) { m.onBeforeCompile = s => { s.uniforms.uNit = uNit; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying float vNy, vHy;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvHy = (modelMatrix * vec4(transformed, 1.)).y;').replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\nvNy = normalize((modelMatrix * vec4(objectNormal, 0.)).xyz).y;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vNy, vHy; uniform float uNit;').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n{ float tp = uNit * smoothstep(.3, .8, abs(vNy)) * step(vHy, cameraPosition.y); totalEmissiveRadiance *= (1. - .85 * tp) * (1. - .35 * uNit * (1. - abs(vNy))); diffuseColor.rgb *= 1. - .45 * tp * smoothstep(.05, .5, dot(diffuseColor.rgb, vec3(.3, .59, .11))); }'); }; m.customProgramCacheKey = () => key; return m; }
function facPatch(m, kind = 0) { m.extensions = { derivatives: true }; /* fwidth on WebGL 1 */ const prev = m.onBeforeCompile, arr = kind === 'array'; m.onBeforeCompile = (s, r) => { if (prev) prev.call(m, s, r); if (!arr) s.uniforms.uFacK = { value: kind };
    s.fragmentShader = s.fragmentShader.replace('#include <common>', arr ? '#include <common>' : '#include <common>\nuniform float uFacK;').replace('#include <emissivemap_fragment>', `#ifdef USE_EMISSIVEMAP
      ${arr ? 'float uFacK = lay == 6. ? 2. : lay == 5. || lay == 7. || lay == 8. ? 1. : 0.; vec4 emissiveColor = texture( uArrL, vec3( vEmissiveMapUv, lay ) );' : 'vec4 emissiveColor = texture2D( emissiveMap, vEmissiveMapUv );'} vec2 bay = floor( vEmissiveMapUv + 1e-3 );
      float h1 = fract( sin( dot( bay, vec2( 12.9898, 78.233 ) ) ) * 43758.5453 ), h2 = fract( sin( dot( bay, vec2( 39.3468, 11.135 ) ) ) * 24634.6345 ), h3 = fract( sin( dot( bay, vec2( 73.156, 52.235 ) ) ) * 12345.6789 );
      vec3 tint; bool home = uFacK < .5;
      if ( h2 < ( home ? .12 : .2 ) ) tint = vec3( .72, .86, 1. ); // daylight 昼光色
      else if ( h2 < ( home ? .4 : .78 ) ) tint = vec3( 1., .92, .76 ); // neutral white 昼白色
      else if ( h2 < ( home ? .95 : 1. ) ) tint = vec3( 1., .7, .4 ); // warm white 電球色
      else tint = vec3( .35, .5, 1. ) * .75; // a television
      float lum = dot( emissiveColor.rgb, vec3( .299, .587, .114 ) );
      vec3 e = uFacK > 1.5 ? emissiveColor.rgb * mix( vec3( 1. ), tint, .4 ) : lum * tint;
      float far = smoothstep( .3, .9, max( fwidth( vEmissiveMapUv.x ), fwidth( vEmissiveMapUv.y ) ) ); totalEmissiveRadiance *= mix( e * step( home ? .66 : .68, h1 ) * ( .5 + .4 * h3 ), lum * vec3( 1., .82, .6 ) * .2, uFacK > 1.5 ? 0. : far );
      #endif`); };
  m.customProgramCacheKey = () => 'fac' + arr; m.needsUpdate = true; return m; }
function wworker() { if (WK) return WK; const W = WK = new Worker(new URL('./worldworker.js?v=40', import.meta.url), { type: 'module' }); WD.n = 0; WD.w = 0; W.onerror = e => { if (W === WK) { console.warn('worker', e.message || ''); WD.n = Math.max(WD.n, 27); } }; const soon = (p, ms, v) => Promise.race([p, new Promise(r => setTimeout(r, ms, v))]);
  const rail = {}, track = {}; for (const k in SK.RAIL) { const r = SK.RAIL[k]; rail[k] = { xy: r.xy, km: r.km, mini: r.mini, sw: r.sw ? r.km[r.sw[0]] : null, st: Object.fromEntries(r.st.map(s => [s[0], r.km[s[2]]])) }; }
  for (const k in TRACK) { const T = TRACK[k]; track[k] = { n: T.n, step: T.step, z: T.z.slice().buffer, t: T.t.slice().buffer }; }
  for (const k in TRACK) setBed(k, TRACK[k].t, nm => { const s = TJ.stations.find(s => s[0] === k && s[1] === nm); return s && s[2]; }, SK.RAIL[k].mini);
  Promise.all([soon(smReady, 15000), soon(fetch('plateau/index.json').then(r => r.json()).catch(() => ({})), 10000, {}), soon(loadHouses(renderer), 25000)]).then(([, px]) => W.postMessage({ type: 'init', trk: trackReady(renderer), kit: housePlan(), flats: flats(), ground: groundKeys(renderer), ahead: aheadOn(renderer), rail, track, stations: TJ.stations, meta: SMETA_RAW, plateau: Object.values(px).map(s => [s.lat, s.lon, 420]) }));
  W.onmessage = e => { const r = e.data; if (W !== WK) return; WD.n = 0; WD.w = 0; if (r.pong) return; const c = CH.get(r.key); if (!c || c.id !== r.id) { r.photo && r.photo.close && r.photo.close(); return; } if (r.err) { console.warn('chunk', r.err); c.state = 'err'; c.t = performance.now(); return; } c.state = 'built'; c.part = r.part ? 1 : 0; if (r.part) { c.np = (c.np || 0) + 1; c.t = performance.now(); } upQ.push(r); kick(); }; return WK; }
// The worker that makes the ground is asked now and then whether it still answers. One that never came up (its files did not arrive) or was stopped by the phone is
// started anew: before, the view then stayed without any ground, a train over open sea. WD.n: seconds without an answer while the view was running
let BARE = false; /* the view is open and there is no ground yet: the line at the top says so */ const WD = { n: 0, t: 0, w: 0 }; function watchWorker() { if (!WK) return; const now = performance.now(), d = now - WD.t; if (d < 1000) return; WD.t = now; WD.n += Math.min(d, 2000) / 1000; if (!WD.w && WD.n > 4) { WD.w = 1; WK.postMessage({ type: 'ping' }); } if (WD.n < 30) return;
  console.warn('worker started anew'); WK.terminate(); WK = null; WD.n = WD.w = 0; for (const c of [...CH.values()]) if (!c.grp && c.state !== 'built') CH.delete(c.key); else if (c.nco && c.state === 'ok') { c.id = ++cid; c.nco = null; c.lod = -1; } }
const keyOf = (z, x, y) => z + '/' + x + '/' + y;
// lod: 1 full buildings (pitched roofs, doors, footings), 0 far away (same walls, flat roofs from the aerial photo, no sheds). A chunk
// that should change level is built again in the background and swapped in when ready, so nothing disappears meanwhile.
// sn: with the shapes of deep snow (roof caps, banks along roads and track); changes with the date and place like the level of detail does
let SNON = false; function request(z, x, y, lod = 1) { const key = keyOf(z, x, y), sn = z === 15 && SNON; let c = CH.get(key); if (c && c.state === 'err' && performance.now() - c.t >= 8000) { dropChunk(c); c = null; }
  if (c) { const again = c.part && c.np < 5 && performance.now() - c.t > 12000; /* a photo or the map of the houses did not arrive: once more, the ground stays meanwhile */ if ((c.lod !== lod || c.sn !== sn || again) && c.state === 'ok') { c.part = 0; c.id = ++cid; c.lod = lod; c.sn = sn; c.nco = { ...origin }; c.nkx = KXF; wworker().postMessage({ type: 'chunk', id: c.id, key, z, x, y, o: c.nco, kx: KXF, lod, sn }); } return c; }
  c = { key, z, x, y, id: ++cid, state: 'q', lod, sn, co: { ...origin }, kx: KXF }; CH.set(key, c); wworker().postMessage({ type: 'chunk', id: c.id, key, z, x, y, o: c.co, kx: KXF, lod, sn }); return c; }
function freeGrp(grp) { if (grp.userData.pf) { grp.userData.gone = 1; for (const f of grp.userData.pf) { f.dispose(); DRESSES.delete(f); HALLS_.delete(f.inn); } } grp.parent && grp.parent.remove(grp); grp.traverse(o => { if (o.geometry && !o.userData.sh) o.geometry.dispose(); if (o.isInstancedMesh) o.dispose(); if (o.material && o.userData.own) { o.material.map && o.material.map.dispose(); o.material.userData.wet && o.material.userData.wet.dispose(); o.material.dispose(); } }); }
function dropChunk(c) { CH.delete(c.key); if (WK && (c.state === 'q' || c.state === 'built')) WK.postMessage({ type: 'cancel', key: c.key }); if (c.grp) freeGrp(c.grp); }
// a chunk never moves by itself: its matrices are worked out when it is put in place and left alone after that
const freeze = g => { g.traverse(o => { o.updateMatrix(); o.matrixAutoUpdate = false; }); g.matrixWorldAutoUpdate = false; };
// KXF, the metres in a degree of longitude, follows the latitude you are at; a chunk made a little further north or south is stretched to fit (by less than .2 %)
const place = c => { if (!c.grp) return; c.grp.position.set((c.co.lon - origin.lon) * KXF, 0, -(c.co.lat - origin.lat) * ky); c.grp.scale.x = KXF / c.kx; c.grp.updateMatrix(); c.grp.updateMatrixWorld(true); };
// chunks wholly out of sight, and out of reach of the shadows round the train, are skipped in one test
const _bx = new THREE.Box3();
// Seen from a platform or a train, roads and flat roofs more than 1.2 km off on level ground are thinner than a dot of the screen (the photo on the ground shows the roads
// anyway): five or six orders to the graphics chip less for every two blocks. From higher up, or where the land rises, they are drawn
function lowView(c) { if (c.lg !== c.grp) { c.lg = c.grp; c.lv = false; let a = 1e9, b = -1e9; const P = c.hs, n = (c.G || 33) ** 2; if (P) for (let i = 0; i < n; i += 3) { const h = P[i * 3 + 1]; if (h < a) a = h; if (h > b) b = h; } c.lh = P ? [a, b] : null; c.ll = c.grp.children.filter(m => m.isMesh && !m.isInstancedMesh && (m.material === M.road || m.userData.bk && m.material.map)); }
  if (!c.lh || !c.ll.length || !c.tb) return; const p = c.grp.position, q = c.grp.scale.x, e = camera.position, d = Math.hypot(Math.max(c.tb[0] * q + p.x - e.x, 0, e.x - c.tb[2] * q - p.x), Math.max(c.tb[1] + p.z - e.z, 0, e.z - c.tb[3] - p.z)) / (zmIn() ? zmGet() : 1), on = d > (c.lv ? 1150 : 1200) && c.lh[1] - c.lh[0] < 14 && e.y - c.lh[0] < .014 * d; if (on !== c.lv) { c.lv = on; for (const m of c.ll) m.visible = !on; } }
function cullChunks() { const T = sun.target.position;
  WXU.uRoof.value = TBB ? 0 : 1; let m = null; { for (const c of CH.values()) if (c.z === 15 && c.grp && c.tb) { const p = c.grp.position, q = c.grp.scale.x; if (T.x >= c.tb[0] * q + p.x && T.x < c.tb[2] * q + p.x && T.z >= c.tb[1] + p.z && T.z < c.tb[3] + p.z) { m = c; break; } } // the block of near map round the train that is all there
    const B = WXU.uNearB.value.set(0, 0, 0, 0); for (const R of m ? [2, 1, 0] : []) { let ok = true; for (let i = -R; i <= R && ok; i++) for (let j = -R; j <= R; j++) { const c = CH.get(keyOf(15, m.x + i, m.y + j)); if (!c || !c.grp) { ok = false; break; } } if (!ok) continue; const q = m.grp.scale.x, w = (m.tb[2] - m.tb[0]) * q, h = m.tb[3] - m.tb[1], p = m.grp.position; B.set(m.tb[0] * q + p.x - R * w, m.tb[1] + p.z - R * h, m.tb[2] * q + p.x + R * w, m.tb[3] + p.z + R * h); break; } }
  for (const c of CH.values()) { if (!c.grp || !c.bb) continue; if (c.z === 15) lowView(c); const p = c.grp.position, q = c.grp.scale.x; _bx.copy(c.bb); _bx.min.x = _bx.min.x * q + p.x; _bx.max.x = _bx.max.x * q + p.x; _bx.min.z += p.z; _bx.max.z += p.z;
    c.grp.visible = _fr.intersectsBox(_bx) || (c.z === 15 && Math.max(_bx.min.x - T.x, T.x - _bx.max.x, _bx.min.z - T.z, T.z - _bx.max.z) < (FT.on ? 190 : 385)); if (HDN) c.grp.visible = c.grp === HDN.g;
    if (c.grp.visible && c.bbm !== undefined) { const kq = Math.min(1, QL().lod), leaf = WXU.uBare.value < .5, roof = !TBB || leaf, thin = leaf || (c.z === 15 && m && Math.max(Math.abs(c.x - m.x), Math.abs(c.y - m.y)) > 1), st = (roof ? 2 : 0) + (thin ? 1 : 0) + kq * 16; /* in leaf the roof of the forest does most of the work; far off half the clumps will do */ if (st === c.tlo) continue; c.tlo = st;
      if (c.bbm) { c.bbm.geometry.instanceCount = Math.ceil(c.bbm.userData.n0 + (thin ? 0 : (c.bbm.userData.n - c.bbm.userData.n0) * Math.max(0, kq * 1.4 - .4))); c.bbm.castShadow = !TBB && c.z === 15; } if (c.can) c.can.visible = roof; } } }
// the far scene has its own lights, so it needs its own copy of each shared material: one copy lit by two scenes in turn made
// three.js look up every program again on every frame
const FARM = new WeakMap(); function farMat(m) { let c = FARM.get(m); if (!c) { c = m.clone(); if (m.extensions) c.extensions = m.extensions; c.onBeforeCompile = m.onBeforeCompile; c.customProgramCacheKey = m.customProgramCacheKey; for (const q of ['color', 'emissive']) if (m[q]) c[q] = m[q]; FARM.set(m, c); } return c; }
const BA = (a, n) => new THREE.BufferAttribute(a, n);
const BQ = (a, n) => new THREE.BufferAttribute(a, n, !(a instanceof Float32Array)); // building layers come as bytes (normalised)
const FREE = function () { this.array = null; }; // static building geometry: once on the GPU the copy in memory is not needed
function geom(L) { const g = new THREE.BufferGeometry(); g.setAttribute('position', BA(L.p, 3)); g.setAttribute('normal', BQ(L.n, 3)); if (L.c) g.setAttribute('color', BQ(L.c, 3)); if (L.uv) g.setAttribute('uv', BA(L.uv, 2)); if (L.tk) { g.setAttribute('tk', BA(L.tk, 4)); g.setAttribute('td', BA(L.td, 2)); } if (L.sw) g.setAttribute('sw', new THREE.BufferAttribute(L.sw, 1, true)); if (L.lay) g.setAttribute('lay', BA(L.lay, 1)); if (L.wv) g.setAttribute('wv', new THREE.BufferAttribute(L.wv, 2, true)); g.setIndex(BA(L.i, 1)); if (L.bs) { g.boundingSphere = new THREE.Sphere(new THREE.Vector3(L.bs[0], L.bs[1], L.bs[2]), L.bs[3]); g.boundingBox = new THREE.Box3(new THREE.Vector3(L.bb[0], L.bb[1], L.bb[2]), new THREE.Vector3(L.bb[3], L.bb[4], L.bb[5])); } else { g.computeBoundingBox(); g.computeBoundingSphere(); } return g; }
const dummy = new THREE.Object3D();
function inst(geo, mat, list, fn, shadow) { if (!list || !list.length) return null; const im = sole(new THREE.InstancedMesh(geo, mat, list.length)); im.userData.sh = 1; list.forEach((q, i) => { fn(q, i, im); dummy.updateMatrix(); im.setMatrixAt(i, dummy.matrix); }); im.computeBoundingSphere(); im.castShadow = !!shadow; im.receiveShadow = true; return im; }

// ---------- the season on surfaces: snow lies on whatever faces up, by the depth at that height; rain darkens; fields and woods change with the date ----------
// depth of snow (m) at height y = uDep + (y - uY0) * uDg, below 0 there is none. uGain: how bright snow is drawn, since eyes and cameras settle on it
const WXU = { uDep: { value: -1 }, uY0: { value: 0 }, uDg: { value: .0004 }, uGain: { value: 1.25 }, uWet: { value: 0 }, uFld: { value: new THREE.Vector4(0, 0, 0, 0) }, uBare: { value: 0 }, uAut: { value: 0 }, uTrk: { value: 0 }, uLoad: { value: .4 }, uSunD: { value: new THREE.Vector3(0, 1, 0) }, uSunC: { value: new THREE.Vector3() }, uHemS: { value: new THREE.Vector3() }, uHemG: { value: new THREE.Vector3() }, uNearB: { value: new THREE.Vector4() }, uRoof: { value: 1 }, uT: { value: 0 }, uLift: { value: 0 } }; // uLift: by day the ground is brought nearer to how bright the photo is on the map
const SNF = 'uniform float uDep, uY0, uDg, uGain, uWet;\nfloat snDep(float y) { return uDep + (y - uY0) * uDg; }\n', bindWX = s => { for (const k in WXU) s.uniforms[k] = WXU[k]; };
function wxPatch(m, kind = '') { if (!m || m.userData.wx) return m; m.userData.wx = 1; const prev = m.onBeforeCompile; // kind: '' roofs and buildings, 'road' (ploughed), 'trk' (slab, ballast and deck beside the rails)
  m.onBeforeCompile = (s, r) => { if (prev) prev(s, r); bindWX(s);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying float vUp; varying vec3 vWP;').replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\nvUp = normalize((modelMatrix * vec4(objectNormal, 0.0)).xyz).y;').replace('#include <begin_vertex>', `#include <begin_vertex>
      { vec4 wq = vec4(transformed, 1.0);
      #ifdef USE_INSTANCING
      wq = instanceMatrix * wq;
      #endif
      vWP = (modelMatrix * wq).xyz; }`);
    const f = { '': 'vec3 sc = vec3(.9, .92, .95) * uGain * (.86 + .22 * min(lum, .6)); float sk = smoothstep(.0, .05, sd + (lum - .3) * .05) * smoothstep(.45, .8, vUp);',
      road: 'float rn = texture2D(uDet, vWP.xz / 7.0).r, r2 = texture2D(uDet, vWP.xz / 1.3).r; vec3 sc = mix(vec3(.55, .56, .58), vec3(.86, .88, .91), rn) * uGain; float sk = smoothstep(.0, .5, sd) * smoothstep(.28, .72, rn * .6 + r2 * .4 + min(sd, 1.) * .12) * .85; diffuseColor.rgb *= 1. - .45 * smoothstep(.0, .1, sd);',
      trk: 'vec3 sc = vec3(.88, .91, .95) * uGain; float sk = smoothstep(.0, .2, sd) * smoothstep(.6, .9, vUp) * uTrk * smoothstep(.12, .42, lum + texture2D(uDet, vWP.xz / 1.7).r * .25);' }[kind];
    if (kind === 'road' || kind === 'trk') s.uniforms.uDet = { value: DET_T };
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + SNF + 'varying float vUp; varying vec3 vWP; uniform float uTrk;' + (kind === 'road' || kind === 'trk' ? 'uniform sampler2D uDet;' : '')).replace('#include <color_fragment>', `#include <color_fragment>
      { float lum = dot(diffuseColor.rgb, vec3(.3, .59, .11)), sd = snDep(vWP.y); ${f}
        diffuseColor.rgb *= 1.0 - uWet * .35 * (1.0 - sk); diffuseColor.rgb = mix(diffuseColor.rgb, sc, sk); }`); };
  const pk = m.customProgramCacheKey(); m.customProgramCacheKey = () => 'wx' + kind + m.type + (pk.length < 9 ? pk : ''); m.needsUpdate = true; return m; }
// the ground: the aerial photo in season colours, then snow. The photo tells woods (dark, or on a slope) from open fields: under snow the
// fields go smooth and white, woods stay dark with white between the crowns, and rivers stay dark
function groundPatch(m) { const prev = m.onBeforeCompile;
  m.onBeforeCompile = (s, r) => { if (prev) prev(s, r); bindWX(s); s.uniforms.uDet = { value: DET_T }; s.uniforms.uDtN = { value: DET_N };
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vDW; varying vec3 vGN; attribute vec2 wv; varying vec2 vWv;').replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\nvGN = objectNormal; vWv = wv;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvDW = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + SNF + `uniform vec4 uFld; uniform float uBare, uAut, uLift; uniform sampler2D uDet, uDtN; varying vec3 vDW; varying vec3 vGN; varying vec2 vWv;`).replace('#include <map_fragment>', `
      vec3 mn = vec3(.2), mw = vec3(.2); bool open = false; /*water*/ if (!open) {
      #ifdef USE_MAP
      mn = texture2D(map, vMapUv, 3.0).rgb; if (dot(mn, vec3(.3, .59, .11)) < .16 && vWv.x < .6) mw = texture2D(map, vMapUv, 5.0).rgb;
      #endif
      #include <map_fragment>
      { const vec3 LW = vec3(.3, .59, .11); float cd = distance(vDW, cameraPosition), dF = 1.0 - smoothstep(80.0, 700.0, cd), mF = 1.0 - smoothstep(700.0, 3500.0, cd);
        float sd = snDep(vDW.y), d1 = texture2D(uDet, vDW.xz / 24.0).r, d2 = .5, d3 = .5; bool deep = sd > .3; // under deep snow nothing of the bare ground shows: its colours need no working out
        if (dF > 0.) { d2 = texture2D(uDet, vDW.xz / 3.1 + .37).r; if (!deep) d3 = texture2D(uDet, vDW.xz / .9).g; }
        float L = dot(diffuseColor.rgb, LW), Lm = dot(mn, LW), ny = normalize(vGN).y, slope = smoothstep(.02, .1, 1.0 - ny), grn = mn.g / max(.001, mn.r);
        float wood = (1.0 - smoothstep(.07 + .1 * slope, .13 + .16 * slope, Lm)) * smoothstep(.72, .9, grn), water = (1.0 - smoothstep(.1, .15, max(Lm, dot(mw, LW)))) * smoothstep(1.02, 1.14, mw.b / max(.001, mw.g)) * (1.0 - slope); // only where it is dark and blue over a wide patch, so a dark roof or a shadow in the photo is no pond
        wood *= 1. - .85 * smoothstep(.075, .125, dot(mw, LW)) * (1. - slope); // a small dark spot on open ground (a shed's shadow, a hedge) is not a wood
        wood = clamp(max(wood * (.35 + .65 * vWv.x), vWv.x * 1.25 - .15), 0., 1.); // the woods found for the trees
        // the season: fields take the colour of the rice at that date, leaf-dropping woods turn and go bare (cedar stays green)
        float decid = wood * mix(smoothstep(.035, .085, Lm + (d1 - .5) * .07), 1. - smoothstep(.35, .65, vWv.y + (d1 - .5) * .3), vWv.x); if (!deep) {
        float field = (1.0 - wood) * (1.0 - slope) * (1.0 - water) * smoothstep(.02, .1, max(mn.g, mn.r) - mn.b) * (1.0 - smoothstep(.4, .55, Lm));
        vec3 hp = mn / max(.001, mn.r + mn.g + mn.b) - uFld.rgb / max(.001, uFld.r + uFld.g + uFld.b); // where the photo has the colour of the season already, its own shades stay
        diffuseColor.rgb = mix(diffuseColor.rgb, uFld.rgb * (.35 + .65 * L / max(Lm, .02)), uFld.a * field * (.3 + .7 * smoothstep(.04, .12, length(hp))));
        vec3 autc = mix(vec3(.3, .13, .03), vec3(.34, .22, .05), d2) * (.3 + 1.6 * L / max(Lm, .02) * .4); diffuseColor.rgb = mix(diffuseColor.rgb, autc, decid * uAut * .75); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.135, .115, .1) * (.5 + .5 * L / max(Lm, .02)), decid * uBare * .8);
        diffuseColor.rgb *= (mix(1.0, .74 + .3 * d1 + .16 * d2 + .08 * d3, dF) + (d2 - .5) * .55 * (1.0 - smoothstep(30., 160., cd))) * (1.0 + uLift * (1.0 - .5 * wood));
        #ifndef FLAT_WET
        diffuseColor.rgb *= 1.0 - uWet * .3;
        #endif
        }
        if (sd > -.05) {
          float hf = clamp(L / max(Lm, .01), 0., 2.) - 1.0; // what the photo shows at this spot against its surroundings: ridges, ditches, single crowns
          float nz = d1 * .65 + d2 * .35 - .5, cov = smoothstep(.0, .035 + .05 * sd, sd + nz * .07 + hf * .02 - .012); // thin snow lies in patches
          // open ground: smooth, its ridges showing less the deeper it is; drifts and wind marks close by
          float w1 = texture2D(uDet, vec2(vDW.x * .8 + vDW.z * .6, vDW.z * .8 - vDW.x * .6) * vec2(.0052, .021)).r; // hollows and wind-packed ridges, long along the wind
          vec3 sn = mix(vec3(.83, .87, .93), vec3(.93, .94, .955), smoothstep(.12, .85, w1 * .65 + d1 * .35)) * (1.0 + clamp(hf, -.7, .5) * .3 * (.45 + .55 * exp(-sd * 1.6))); sn *= mix(1.0, .955 + .09 * d2, dF);
          if (dF > 0.) { float tk = abs(texture2D(uDet, vDW.xz / 230. + .11).r - .52); sn *= 1. - .2 * (1. - smoothstep(.002, .0065, tk)) * dF * step(.52, w1) * (1. - slope); } // here and there a line of footprints or ski tracks
          // woods: trunks and dark crowns seen from the side, snow on top and on the floor between them
          float spk = .5; if (mF > 0. && wood > .01) spk = mix(.5, d1 * .6 + d2 * .4, mF);
          float evg = 1.0 - decid / max(wood, .01), wf = mix(.36, .1, evg) * (.55 + .9 * smoothstep(.3, .75, spk + hf * .3)) * smoothstep(0., .3, sd + .1) + .0;
          vec3 fl = mix(vec3(.105, .098, .092), vec3(.02, .028, .024), evg); vec3 wd = mix(fl, vec3(.8, .84, .9), clamp(wf + .62 * (1. - smoothstep(60., 420., cd)) * smoothstep(0., .3, sd), 0., 1.)); // close by, the trees themselves stand on it and the floor is mostly snow
          vec3 c = mix(sn, wd, wood); c = mix(c, vec3(.05, .075, .09), water * .92);
          diffuseColor.rgb = mix(diffuseColor.rgb, c * uGain, cov); } } }`);
  };
  const pv = m.onBeforeCompile; m.onBeforeCompile = (s, r) => { pv(s, r); s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', `#include <normal_fragment_begin>
      { float cd = distance(vDW, cameraPosition), am = smoothstep(.05, .3, snDep(vDW.y)) * (1. - smoothstep(500., 2200., cd)); if (am > .01) { // drifts
          vec2 gr = (texture2D(uDtN, vDW.xz / 61.0).rg - .502) * .34; if (cd < 500.) gr += (texture2D(uDtN, vDW.xz / 13.0).rg - .502) * .07 * (1. - smoothstep(100., 500., cd));
          normal = normalize(normal - mat3(viewMatrix) * vec3(gr.x, 0., gr.y) * am); } }`); };
  m.customProgramCacheKey = () => 'grd' + m.type; m.needsUpdate = true; return m; }
// the ground is cut away inside a tunnel tube where it could not be shaped round it (the first metres behind a headwall, whose
// triangle must stay low for the track in front): up to 24 stretches per chunk, [a.xyz, radius] [b.xyz, wall height], chunk frame
function cutPatch(m, cut) { const n = Math.min(24, cut.length / 8), A = [], B = []; for (let q = 0; q < 24; q++) { const o = q * 8; A.push(q < n ? new THREE.Vector4(cut[o], cut[o + 1], cut[o + 2], cut[o + 3]) : new THREE.Vector4()); B.push(q < n ? new THREE.Vector4(cut[o + 4], cut[o + 5], cut[o + 6], cut[o + 7]) : new THREE.Vector4()); }
  const prev = m.onBeforeCompile; m.onBeforeCompile = (s, r) => { prev.call(m, s, r); s.uniforms.uCutA = { value: A }; s.uniforms.uCutB = { value: B }; s.uniforms.uCutN = { value: n };
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vCutP;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvCutP = transformed;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec4 uCutA[24], uCutB[24]; uniform int uCutN; varying vec3 vCutP;').replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>
      for (int i = 0; i < 24; i++) { if (i >= uCutN) break; vec4 A = uCutA[i], B = uCutB[i]; vec2 ab = B.xz - A.xz; float L2 = max(dot(ab, ab), 1e-4), t0 = dot(vCutP.xz - A.xz, ab) / L2, ex = 4.0 / sqrt(L2);
        if (t0 < -ex || t0 > 1.0 + ex) continue; float t = clamp(t0, 0.0, 1.0); float w = length(vCutP.xz - A.xz - ab * t), hg = vCutP.y - mix(A.y, B.y, t), R = A.w + .25;
        if (w < R && hg > -.6 && (hg < B.w || length(vec2(w, hg - B.w)) < R)) discard; }`); };
  m.customProgramCacheKey = () => 'grdcut' + m.type; m.needsUpdate = true; }
// the far ground lies under the near map too, where it is drawn over again: those pixels stop at once
function farPatch(m) { const p = m.onBeforeCompile, k = m.customProgramCacheKey(); m.onBeforeCompile = (s, r) => { p.call(m, s, r); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec4 uNearB;').replace('#include <clipping_planes_fragment>', '#include <clipping_planes_fragment>\nif (vDW.x > uNearB.x + 40. && vDW.z > uNearB.y + 40. && vDW.x < uNearB.z - 40. && vDW.z < uNearB.w - 40.) discard;'); }; m.customProgramCacheKey = () => k + 'far'; }
let DET_V = null; const DET_T = (() => { const S = 256, c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d'), im = g.createImageData(S, S), v = new Float32Array(S * S);
  for (const [n, a] of [[8, .5], [32, .3], [96, .2]]) { const G = []; for (let i = 0; i <= n; i++) { G.push([]); for (let j = 0; j <= n; j++) G[i].push(Math.random()); } for (let i = 0; i <= n; i++) G[i][n] = G[i][0]; G[n] = G[0];
    for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const fx = x / S * n, fy = y / S * n, i = fx | 0, j = fy | 0, u = fx - i, w = fy - j, s = q => q * q * (3 - 2 * q); v[y * S + x] += a * ((G[j][i] * (1 - s(u)) + G[j][i + 1] * s(u)) * (1 - s(w)) + (G[j + 1][i] * (1 - s(u)) + G[j + 1][i + 1] * s(u)) * s(w)); } }
  for (let k = 0; k < S * S; k++) { const q = Math.max(0, Math.min(255, (v[k] - .5) * 2.4 * 128 + 128)), r = Math.random() * 255; im.data.set([q, r, q, 255], k * 4); } g.putImageData(im, 0, 0); DET_V = v;
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 2 /* read several times for every pixel of ground */; return t; })();
// slopes of the same noise (red: along x, green: along z), for drifts in the snow: one look-up instead of three
const DET_N = (() => { const S = 256, D = new Uint8Array(S * S * 4), v = DET_V; for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const k = y * S + x, c = q => Math.max(0, Math.min(255, Math.round(128 + q * 900))); D[k * 4] = c(v[y * S + (x + 3) % S] - v[y * S + (x + S - 3) % S]); D[k * 4 + 1] = c(v[((y + 3) % S) * S + x] - v[((y + S - 3) % S) * S + x]); D[k * 4 + 3] = 255; }
  const t = new THREE.DataTexture(D, S, S, THREE.RGBAFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t; })();
// turns a worker result into scene objects, one small part after the other (mount does it in one go, pumpUploads spreads it over several frames);
// answers { g, done }: done() puts the finished group in the place of the old one, so until then nothing changes in the picture
function mount(r) { const M_ = mountParts(r); let q; while (!(q = M_.next()).done); if (q.value) q.value.done(); }
// the fittings of a station's platforms (station.js)
let DRDT = 0; const DRESSES = new Set(), DRESSQ = [], HALLQ = [], DRESSL = { loadAsync: async u => (await gltfLoader()).loadAsync(u) };
const smOf = (k, nm) => (SMETA[k] || []).find(q => q.nm === nm);
// the way of a train at the station nm: 1 away from the line's beginning, 0 back toward it; to is where it stops next (or came from, with rev)
const wayAt = (k, nm, to) => { const J = SK.RAIL[k].st, a = J.findIndex(s => s[0] === nm), z = J.findIndex(s => s[0] === to); return z < 0 ? a === 0 ? 0 : 1 : z > a ? 1 : 0; };
const MAJOR = [['東京', '新橫濱', '名古屋', '京都', '新大阪', '岡山', '廣島', '博多'], ['東京', '大宮', '仙台', '盛岡', '新青森', '新函館北斗'], ['東京', '大宮', '高崎', '新潟'], ['東京', '大宮', '長野', '金澤', '敦賀'], ['博多', '熊本', '鹿兒島中央'], ['武雄溫泉', '長崎'], ['東京', '福島', '山形', '新庄'], ['東京', '盛岡', '秋田']], MJK = { tokaido: 0, sanyo: 0, tohoku: 1, hokkaido: 1, joetsu: 2, hokuriku: 3, kyushu: 4, nishi: 5, yamagata: 6, akita: 7 };
const THRU = [['tokaido', 'sanyo', '新大阪'], ['sanyo', 'kyushu', '博多'], ['tohoku', 'hokkaido', '新青森'], ['tohoku', 'joetsu', '大宮'], ['joetsu', 'hokuriku', '高崎'], ['tohoku', 'yamagata', '福島'], ['tohoku', 'akita', '盛岡']];
const DRESSD = { names: n => STN[n] || [n, '', ''], joins: (pf, u) => (pf.s === '博多' || pf.s === '新青森') && Math.abs(u) < 10,
  nbr: (k, nm, d) => { const st = SK.RAIL[k].st, i = st.findIndex(s => s[0] === nm); if (st[i + d]) return st[i + d][0]; const T = THRU.find(t => t[2] === nm && t[d > 0 ? 0 : 1] === k); if (!T) return null; const k2 = T[d > 0 ? 1 : 0], s2 = SK.RAIL[k2].st, j = s2.findIndex(s => s[0] === nm); return s2[j + d] ? s2[j + d][0] : null; },
  // 「京都・新大阪・博多 方面」: the next great station and the ones after it
  load: u => DRESSL.loadAsync(u),
  toward: (k, nm, d) => { const at = (k, s) => { const q = SK.RAIL[k].st.find(x => x[0] === s); return q ? SK.RAIL[k].km[q[2]] : null; }, here = at(k, nm), line = MAJOR[MJK[k]], own = line.map(s => at(k, s)); const L = line.filter((s, i) => { if (s === nm) return false; if (own[i] != null) return (own[i] - here) * d > 0; const f = own.findIndex(v => v != null), after = f < 0 ? true : i > f; return d > 0 ? after : !after; }); if (d < 0) L.reverse(); const P = L.length > 3 ? [L[0], L[1], L[L.length - 1]] : L; if (!P.length) return d > 0 ? DRESSD.toward(k, nm, -1) : ['', '']; const N = P.map(s => STN[s] || [s, '', s]); return [N.map(n => n[0]).join('・') + ' 方面', 'for ' + (N.length > 1 ? N.slice(0, -1).map(n => n[2]).join(', ') + ' & ' : '') + N[N.length - 1][2]]; },
  plus: (k, nm, i) => { const q = smOf(k, nm); if (q && q.pref) return q.pref[1].includes(i); if (q && q.tk) return SK.RAIL[k].st[0][0] === nm; return i === 1 || !(q && Math.abs(q.om + q.op) > 1); }, // the second track is for the trains that run away from the line's beginning
  // every departure of the day, for the timetable on the platform: at 東京 the Tokaido and the northern lines have platforms and boards of their own
  day: pf => { const nm = pf.s, L = [], J = n => (STN[n] || [n])[0]; for (const tr of SK.TRAINS()) { const st = tr.st, i = st.findIndex(x => x[0] === nm); if (i < 0 || i === st.length - 1 || st[i][2] == null) continue; const to = st[i + 1][0]; if (nm === '東京' && (to === '品川') !== (pf.k === 'tokaido')) continue; L.push({ at: Math.round(st[i][2]) % 1440, kana: tr.kana, no: tr.no, to: J(st[st.length - 1][0]), d: wayAt(pf.k, nm, to) ? 1 : -1, col: /のぞみ|はやぶさ|かがやき|みずほ/.test(tr.kana) ? '#c27400' : /ひかり|こまち|はくたか|さくら/.test(tr.kana) ? '#c42f28' : /つばさ|たにがわ|つばめ|かもめ/.test(tr.kana) ? '#23804a' : /あさま|なすの/.test(tr.kana) ? '#7a3f98' : '#2456a6' }); } return L; },
  // the next train at one track: [name, time, for, second line, colour]. One that stands there comes first; the others are shown at the track they usually get. A train that ends here is shown too
  next: (pf, e) => { const nm = pf.s, q = smOf(pf.k, nm), key = q && q.tk ? nm + '|' + q.tk.join(',') : '', sim = SK.simSec(); let b = null, bd = 18000; for (const tr of SK.TRAINS()) { const st = tr.st, i = st.findIndex(x => x[0] === nm); if (i < 0) continue; const end = i === st.length - 1, at = end ? st[i][1] : st[i][2]; if (at == null) continue; let d = at * 60 - sim; if (d < -43200) d += 86400; if (d < 0 || d > bd) continue; const m = TRKOF.get(tr); let t = m && m.key === key ? m.idx : -1;
      if (t < 0) { const w = end ? 1 - wayAt(pf.k, nm, st[i - 1][0]) : wayAt(pf.k, nm, st[i + 1][0]), P = q && q.pref ? q.pref[w] : null; t = P ? P[((tr.no | 0) >> 1) % P.length] : q && q.tk ? Math.abs((tr.no | 0) * 7) % q.tk.length : pf.tracks.length > 1 ? w : e.i; } if (t === e.i) { b = [tr, i, end, at]; bd = d; } }
    if (!b) return null; const [tr, i, end, at] = b, J = n => (STN[n] || [n])[0], rest = tr.st.slice(i + 1).filter(x => x[1] != null || x[2] != null).map(x => J(x[0])); return [`${tr.kana} ${tr.no}`, hmm3(at), end ? '当駅止まり' : J(tr.st[tr.st.length - 1][0]), end ? 'この列車には ご乗車になれません' : '停車駅　' + rest.slice(0, 6).join('・') + (rest.length > 6 ? ' …' : ''), /のぞみ|はやぶさ|かがやき|みずほ/.test(tr.kana) ? '#ffc83a' : /ひかり|こまち|はくたか|さくら/.test(tr.kana) ? '#ff6a5a' : '#7db8ff']; } };
// the PLATEAU models give way to the platforms, one mesh in a frame; again when they have been moved up or down, or another platform has come
let CUTT = 0, CUTJ = null; function cutPL() { const now = performance.now(); if (CUTJ) { const { o, it, e, key } = CUTJ; let q; do q = it.next(); while (!q.done && performance.now() - now < (DRYON ? 12 : 2)); if (!q.done && e.grp && e.cutK === key) return; CUTJ = null; if (!q.done) return; if (e.grp && e.cutK === key) { const g = q.value; if (o.geometry !== o.userData.g0) o.geometry.dispose(); o.geometry = g || o.userData.g0; } return; } if (now - CUTT < 60) return; CUTT = now; for (const e of PLL.values()) { if (!e.grp || !e.pd) continue; const p = e.grp.position, L = [...DRESSES].filter(f => { const q = f.pf.pts, k = f.pf.n * 4; return Math.hypot(q[k] * f.g.scale.x + f.g.position.x - p.x, q[k + 1] + f.g.position.z - p.z) < 1500; }); if (!L.length) continue; const key = (e.off || 0).toFixed(2) + '|' + L.map(f => f.id || (f.id = ++CUTN)).join(); if (e.cutK !== key) { partPL(e); e.cutK = key; e.cutQ = []; e.grp.traverse(o => { if (o.isMesh) e.cutQ.push(o); }); } const o = e.cutQ.shift(); if (!o) { if (e.mgK === key) continue; e.mg = e.mg || joinPL(e); if (e.mg.next().done) { e.mg = null; e.mgK = key; } return; } o.updateMatrixWorld(); if (!o.userData.g0) { o.userData.g0 = o.geometry; o.userData.o0 = new THREE.Vector3().setFromMatrixPosition(o.matrixWorld).sub(p); } CUTJ = { o, e, key, it: cutting(o.userData.g0, o.userData.o0.clone().add(p), L) }; return; } }
let CUTN = 0;
// A model has some seventy parts. Once they are cut, those with the drawn front become one drawing, and all of them cast their shadow as one
function partPL(e) { e.mg = e.mgK = null; if (!e.join) return; for (const o of e.join) { e.grp.remove(o); o.geometry.dispose(); } e.join = null; e.grp.traverse(o => { if (o.isMesh) o.visible = o.castShadow = true; }); }
function* joinPL(e) { const all = []; e.grp.updateMatrixWorld(true); const inv = e.grp.matrixWorld.clone().invert(), V = new THREE.Vector3(); for (let w = 1; w;) { w = 0; e.grp.traverse(o => { if (o.userData.gq || SHQ.includes(o)) w = 1; }); if (w) yield; } e.grp.traverse(o => { if (o.isMesh && o.geometry.attributes.position.count) all.push(o); }); let t0 = performance.now();
  const join = function* (L, full) { let nv = 0, ni = 0; for (const o of L) { const g = o.geometry, n = g.attributes.position.count; nv += n; ni += g.index ? g.index.count : n; } const P = new Float32Array(nv * 3), N = full && new Float32Array(nv * 3), U = full && new Float32Array(nv * 2), I = new Uint32Array(ni); let v = 0, i = 0;
    for (const o of L) { const g = o.geometry, p = g.attributes.position, q = g.attributes.normal, u = g.attributes.uv, m = inv.clone().multiply(o.matrixWorld); for (let k = 0; k < p.count; k++) { V.fromBufferAttribute(p, k).applyMatrix4(m).toArray(P, (v + k) * 3); if (full) { V.fromBufferAttribute(q, k).transformDirection(m).toArray(N, (v + k) * 3); U[(v + k) * 2] = u.getX(k); U[(v + k) * 2 + 1] = u.getY(k); } if (!(k & 511) && performance.now() - t0 > (DRYON ? 12 : 2)) { yield; t0 = performance.now(); } }
      if (g.index) for (let k = 0; k < g.index.count; k++) I[i++] = v + g.index.getX(k); else for (let k = 0; k < p.count; k++) I[i++] = v + k; v += p.count; }
    const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.BufferAttribute(P, 3)); if (full) { G.setAttribute('normal', new THREE.BufferAttribute(N, 3)); G.setAttribute('uv', new THREE.BufferAttribute(U, 2)); } G.setIndex(new THREE.BufferAttribute(I, 1)); G.computeBoundingSphere(); return G; };
  if (all.length < 4) return; const F = all.filter(o => o.userData.fac), f = F.length > 1 ? yield* join(F, true) : null, d = yield* join(all, false), put = (g, m) => { const o = new THREE.Mesh(g, m); o.matrixAutoUpdate = false; o.userData.join = o.userData.fac = 1; e.grp.add(o); o.updateMatrixWorld(true); return o; }; while (flying()) yield;
  const S = put(d, M.plS || (M.plS = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false }))), n = d.index.count; S.castShadow = true; d.setDrawRange(0, 0); S.onBeforeShadow = () => d.setDrawRange(0, n); S.onAfterShadow = () => d.setDrawRange(0, 0); // (only its shadow is wanted)
  e.join = [S]; if (f) { const o = put(f, M.plF); o.receiveShadow = true; e.join.push(o); } for (const o of all) { o.castShadow = false; if (f && o.userData.fac) o.visible = false; } }
// one platform, or a few ms of the stairs and the hall below it
function dressStep(ms) { if (dryWait() || late()) return; if (DRESSQ.length) { const q = DRESSQ[0], [g, K, f] = q; if (g.userData.gone) { DRESSQ.shift(); return; } try { const had = new Set(g.children), t0 = performance.now(); q[3] = q[3] || f.steps(K); let z; do z = q[3].next(); while (!z.done && performance.now() - t0 < ms); if (!z.done) { for (const m of [...g.children]) if (!had.has(m)) gateAdd(m); return; } DRESSQ.shift(); for (const m of [...g.children]) if (!had.has(m)) gateAdd(m); DRESSES.add(f); if (f.inn && renderer.capabilities.isWebGL2) f.hallBuild().then(Q => { if (!g.userData.gone) { HALLQ.push([g, f, f.inn.steps(Q)]); kick(); } }, e => console.warn('hall', e)); for (const cs of consists.values()) cs.sides = null; /* where people stand depends on it */ } catch (e) { DRESSQ.shift(); console.error('DRESS', e); } return; }
  if (!HALLQ.length) return; const [g, f, it] = HALLQ[0]; if (g.userData.gone) { HALLQ.shift(); return; } const had = new Set(g.children), t0 = performance.now(); let q; try { do q = it.next(); while (!q.done && performance.now() - t0 < ms); if (q.done) { HALLQ.shift(); HALLS_.add(f.inn); } } catch (e) { HALLQ.shift(); console.error('HALL', e && e.stack || e); } for (const m of g.children) if (!had.has(m)) gateAdd(m); }
function dressFrame(dt) { if (WALKIN) walkIn(); if (COVER && !WALKIN && !DRYON) uncover(); if (DRESSQ.length || HALLQ.length) DRYMORE = true; if (calmly()) { if (turn(2)) DRESSQ.length || HALLQ.length ? dressStep(3) : DRESSES.size && PLL.size && cutPL(); } else { dressStep(DRYON ? DRY.ms : WALKIN ? 14 : Math.max(3, DRDT * 200)); if (DRESSES.size && PLL.size) cutPL(); } HDN = null; const me = FT.on ? FT : null; for (const f of DRESSES) if (f.inn && f.g.parent) { const mine = me && f.pf.s === FT.name; f.inn.sound = wcSound; f.inn.sim = SK.simSec(); if (f.g.visible || mine) f.inn.frame(camera.position, mine ? me : null, dt, 1 - uTop.value, 1.05 / renderer.toneMappingExposure); if (f.inn.below) HDN = f; } froot.visible = !HDN; if (waterMesh) waterMesh.visible = nearWater.visible = !HDN; for (const e of PLL.values()) if (e.grp) e.grp.visible = !HDN; for (const f of DRESSES) if (f.g.visible && f.g.parent) f.frame(camera.position, dt, consists.values(), SK.simSec()); besideFrame(DRESSES, camera.position); }
const HI_Y = I => I.D.g.position.y + I.top - I.H; const HALLS_ = new Set(), HI_ = new THREE.Matrix4(); let HDN = null; // the station whose hall you are in, below its platforms
const dressRoom = (x, z) => { for (const f of DRESSES) { const r = f.room(x, z); if (r) return r; } return null; };
let HOUSE = null, HNI = 0; const HLS = [];
let HSOFF = false; function houseFrame() { arriving(); if (!HOUSE) return; const off = !!HDN; if (off !== HSOFF) { HSOFF = off; for (const P of [...HOUSE.P, HOUSE.S]) P.m.visible = !off && P.n > 0; } if (off) return; /* below ground no house is seen */ HLS.length = 0; for (const c of CH.values()) if (c.grp && c.grp.userData.hsm) HLS.push(c.grp); const k = .52 / Math.tan(camera.fov * R2 / 2) * Math.min(1.1, QL().lod); HOUSE.frame(HLS, origin, camera, sun.target.position, Math.max(.6, Math.min(2.6, k)) * (FT.on ? .6 : 1), HNI, FT.on ? 120 : 290, FT.on ? 1200 : 1e9); }
const FSH = { t: -1e9, k: [], on: false }; // on a platform the sun stands still: the shadows are drawn anew 30 times a second, not in every frame
let TKN = null; const TKL = []; function trackFrame(dt) { if (!M.trk) return; const run = MB.cs ? MB.d.length() : 0; TKU.uRun.value = run; TKU.uPx.value = 2 * Math.tan(camera.fov * R2 / 2) / renderer.getDrawingBufferSize(_mv).y; TKU.uSky.value.copy(scene.fog.color); TKL.length = 0; let n = 0; for (const c of CH.values()) if (c.grp && c.grp.userData.seg) { TKL.push(c.grp); n += c.id || 1; }
  if (!TKN) TKN = new TrackNear(root, gateAdd); TKN.frame(TKL, camera.position, run, dt, n + '|' + TKL.length + '|'); }
function* mountParts(r) {
  const c = CH.get(r.key); if (!c) return null; shared(); kitMats(); const g = new THREE.Group(), near = r.z === 15;
  const T = { bbm: null, can: null };
  const tg = geom(r.terrain); let tx = null;
  if (r.photo) { tx = new THREE.Texture(r.photo); tx.flipY = false; tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 4; tx.generateMipmaps = true; tx.needsUpdate = true; r.tx = tx; renderer.initTexture(tx); yield; }
  const tm = groundPatch(new THREE.MeshLambertMaterial({ map: tx, color: tx ? 0xdcdcdc : tg.attributes.position.getY(tg.attributes.position.count >> 1) < -.8 ? 0x1f4358 : 0x6b8a5c }));
  if (renderer.capabilities.isWebGL2) near ? aheadGround(tm) : aheadFar(tm); const tmesh = new THREE.Mesh(tg, tm); tmesh.userData.own = 1; tmesh.receiveShadow = near; g.add(tmesh);
  if (r.cut) cutPatch(tm, r.cut);
  if (!near) farPatch(tm); else if (tx) finePatch(tm, c.x, c.y);
  if (tx && (r.wet || r.low)) { const wt = wetTex(r.wet, renderer.capabilities.isWebGL2); if (r.wet) { tm.userData.wet = wt; renderer.initTexture(wt); yield; } rivPatch(tm, wt, WXU); }
  for (const L of r.layers) { yield; if (L.kind === 'cap') { const m = new THREE.Mesh(geom(L), M.cap); m.receiveShadow = near; m.userData.bk = 1; g.add(m); continue; } if (L.kind === 'roof' || L.kind === 'fac' || L.kind === 'rf') { const ge = geom(L), many = L.kind === 'rf' ? M.rfA || M.rf : M.facA || M.fac; if (L.grp && Array.isArray(many)) for (const [t, a, n] of L.grp) ge.addGroup(a, n, t); const m = new THREE.Mesh(ge, L.kind === 'roof' ? (tx ? wxPatch(new THREE.MeshLambertMaterial({ map: tx, color: 0xf8f8f8 })) : M.bld) : many); if (L.kind === 'roof' && tx) { m.userData.own = 1; if (near) finePatch(m.material, c.x, c.y); } m.castShadow = near; m.receiveShadow = near; m.userData.bk = 1; if (L.kind === 'fac' && M.flat) { g.userData.flat = m; m.userData.mt = M.flat; { const x = L.grp.find(q => q[0] === 20); m.userData.far = x ? x[1] : Infinity; } if (near) m.customDepthMaterial = M.flatS; } g.add(m); continue; }
    const m = new THREE.Mesh(geom(L), L.kind === 'road' ? M.road : L.kind === 'trk' ? M.trk : L.kind === 'bed' ? M.bed : L.kind === 'slab' ? M.slab : L.kind === 'deck' ? M.deck : L.kind === 'bar' ? M.bar : L.kind === 'bld' ? M.bld : L.kind === 'plat' && L.uv ? floorMat() : M.vc); if (L.kind === 'plat') m.userData.plat = 1; if (L.kind === 'bld' || L.kind === 'road') m.userData.bk = 1; m.castShadow = near && L.kind !== 'road' && L.kind !== 'bed' && L.kind !== 'slab'; m.receiveShadow = near; g.add(m); }
  yield; const I = r.inst, add = o => o && g.add(o); let hsm = null; if (I.houses) { if (!HOUSE) { HOUSE = new Houses(root, wxPatch); for (const P of [...HOUSE.P, HOUSE.S]) gateAdd(P.m); } hsm = g.userData.hsm = HOUSE.chunk(I.houses, I.decor); g.add(hsm); yield; }
  yield; add(inst(M.pierG, M.pierM, I.piers, q => { dummy.position.set(q[0], q[1] - q[4] / 2, q[2]); dummy.rotation.set(0, -q[3], 0); dummy.scale.set(1, q[4], 1); }, true));
  yield; add(inst(M.poleG, M.poleM, I.poles, q => { dummy.position.set(q[0], q[1], q[2]); dummy.rotation.set(0, -q[3], 0); dummy.scale.set(1, 1, 1); }, true));
  yield; add(inst(M.armG, M.poleM, (I.poles || []).filter(q => !I.portal || !I.portal.length), q => { const L = q[5] || 4.4; dummy.position.set(q[0], q[1] + 8.2, q[2]); dummy.rotation.set(0, -q[3], 0); dummy.scale.set(1, 1, L / 4.4); dummy.translateZ(-L / 2 * q[4]); }, false));
  yield; add(inst(M.colG, M.colM, I.rcol, q => { dummy.position.set(q[0], q[1], q[2]); dummy.rotation.set(0, 0, 0); dummy.scale.set(1.3, Math.max(.2, q[3] / 4), 1.3); }, true));
  yield; add(inst(M.colG, M.colM, I.cols, q => { dummy.position.set(q[0], q[1], q[2]); dummy.rotation.set(0, 0, 0); dummy.scale.set(1, 1, 1); }, false));
  yield; add(inst(M.boxG, M.stM, I.station, q => { dummy.position.set(q[0], q[1], q[2]); dummy.rotation.set(0, -q[3], 0); dummy.scale.set(q[4], q[5], q[6]); }, true));
  yield; if (I.bb) { const n = I.bb.length / 7, ge = new THREE.InstancedBufferGeometry(), ib = new THREE.InstancedInterleavedBuffer(I.bb, 7, 1); ge.setAttribute('position', (near ? M.bbP : M.bbF).clone()); ge.setIndex((near ? M.bbI : M.bbJ).clone()); ge.setAttribute('aP', new THREE.InterleavedBufferAttribute(ib, 4, 0)); ge.setAttribute('aQ', new THREE.InterleavedBufferAttribute(ib, 3, 4)); ge.instanceCount = n; const b = new THREE.Box3(), v = new THREE.Vector3(); for (let k = 0; k < n; k++) { b.expandByPoint(v.fromArray(I.bb, k * 7)); if (k % 4000 === 3999) yield; } b.expandByScalar(20); ge.boundingBox = b; ge.boundingSphere = b.getBoundingSphere(new THREE.Sphere());
    const mh = T.bbm = new THREE.Mesh(ge, M.bbM); mh.userData.n = n; mh.userData.n0 = near ? I.n0 : Math.ceil(n / 2); mh.customDepthMaterial = M.bbS; if (near) { mh.onBeforeShadow = () => { mh.userData.ic = ge.instanceCount; ge.instanceCount = Math.min(ge.instanceCount, I.ns); }; mh.onAfterShadow = () => { ge.instanceCount = mh.userData.ic; }; } mh.renderOrder = -1; /* before the ground, whose shader costs more: what a tree covers is then not worked out twice */ g.add(mh); }
  if (I.canopy) { const mh = T.can = new THREE.Mesh(geom(I.canopy), M.canM); mh.castShadow = mh.receiveShadow = near; mh.visible = !TBB; g.add(mh); }
  yield; add(inst(M.portalG, M.portalM, I.portal, q => { dummy.position.set(q[0], q[1], q[2]); dummy.rotation.set(0, -q[3] + Math.PI / 2, 0); dummy.scale.set(q[4], 1, 1); }, true));
  yield; add(inst(M.hangG, M.portalM, I.hang, q => { dummy.position.set(q[0], q[1] + (q[4] ? -.3 : 0), q[2]); dummy.rotation.set(0, -q[3], 0); dummy.scale.set(1, 1, 1); }, false));
  for (const q of r.portals) { for (const [G, Mt] of [[M.hoodG, M.hoodM], [M.holeG, M.holeM]]) { const m = new THREE.Mesh(G, Mt); m.userData.sh = 1; m.position.set(q[0], q[1] - .2, q[2]); m.rotation.y = -q[3]; if (q[4]) m.scale.set(1, .7, .6); m.castShadow = true; m.receiveShadow = true; g.add(m); } }
  yield; boards(g, r.signs); yield;
  if (I.seg) g.userData.seg = I.seg;
  if (r.pf && near) { g.userData.pf = r.pf.map(f => new Dress(DRESSD, f, g)); loadKit(DRESSL, WXU).then(K => { if (!g.userData.gone) for (const f of g.userData.pf) DRESSQ.push([g, K, f]); }, e => console.warn('platform', e)); }
  if (!near) for (const m of g.children) if (!m.userData.own) m.material = Array.isArray(m.material) ? m.material.map(farMat) : farMat(m.material);
  const bb = new THREE.Box3(); for (const m of g.children) { if (m.isInstancedMesh) { const b = m.boundingSphere; _bx.setFromCenterAndSize(b.center, new THREE.Vector3(1, 1, 1).multiplyScalar(b.radius * 2)); bb.union(_bx); } else if (m.geometry && m.geometry.boundingBox && !m.userData.sh) bb.union(m.geometry.boundingBox); else { _bx.setFromCenterAndSize(m.position, new THREE.Vector3(60, 60, 60)); bb.union(_bx); } }
  freeze(g);
  for (const m of g.children) if (m.userData.bk) { if (r.lod === 0) m.castShadow = false; const G = m.geometry; for (const k in G.attributes) G.attributes[k].onUpload(FREE); if (G.index) G.index.onUpload(FREE); }
  return { g, near, done: () => { const first = near && !c.grp; if (c.grp) { freeGrp(c.grp); c.grp = null; } if (c.nco) { c.co = c.nco; c.kx = c.nkx; c.nco = null; } // a rebuilt chunk (other level of detail) replaces the old one
    c.hs = r.terrain.p; c.G = r.terrain.G || 33; { const e = (c.G * c.G - 1) * 3; c.tb = [c.hs[0], c.hs[2], c.hs[e], c.hs[e + 2]]; } // keep heights for ground queries
    c.tlo = undefined; c.bbm = T.bbm; c.can = T.can; if (T.can) T.can.visible = !TBB; c.bb = bb; c.grp = g; c.state = 'ok'; place(c); (near ? root : froot).add(g); if (first && housePlan()) fadeIn(g, m => m.userData.hs || m === T.bbm || m === T.can ? 1 : m.userData.bk && m.material !== M.road ? m.userData.own ? 2 : 1 : 0, near ? scene : farScene); } }; }
// a new piece of map comes in dot by dot, once the shaders for that have been compiled in the background; while the view opens nobody sees it and it is simply there
let FADEW = null; const FADEK = new Set(); function fadeIn(g, pick, S) { if (FADEW && warming(FADEW)) return; FADEW = null; const L = veils(g, pick).filter(m => !FADEK.has(m.material)); if (L.length) { for (const m of L) FADEK.add(m.material); FADEW = warmGpu({ traverse: f => L.forEach(f), traverseVisible() { } }, S); return; } if (!DRYON && !anim) arrive(g, pick); }
let STN = {}; fetch('stnames.json').then(r => r.json()).then(j => { STN = j; }).catch(() => { });
const BOARD = new Map(); const LCOL = { tokaido: '#f08300', sanyo: '#0072bc', kyushu: '#e60012', nishi: '#e60012', tohoku: '#008803', hokkaido: '#3bb54a', joetsu: '#008803', hokuriku: '#008803', yamagata: '#008803', akita: '#008803' };
function boardTex(name, k) { const key = name + '|' + k; if (BOARD.has(key)) return BOARD.get(key);
  const W = 1024, H = 330, c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d'), J = STN[name] || [name, '', ''], ln = SK.RAIL[k], i = ln ? ln.st.findIndex(s => s[0] === name) : -1;
  const nb = d => { let s = ln && ln.st[i + d]; if (!s) for (const k2 in SK.RAIL) { const st2 = SK.RAIL[k2].st; if (k2 === k) continue; if (d < 0 && st2.at(-1)[0] === name) s = st2.at(-2); if (d > 0 && st2[0][0] === name) s = st2[1]; } return s ? (STN[s[0]] || [s[0], '', ''])[0] : ''; }, col = LCOL[k] || '#0072bc';
  g.fillStyle = '#fbfbf8'; g.fillRect(0, 0, W, H); g.strokeStyle = '#c9cbcc'; g.lineWidth = 8; g.strokeRect(4, 4, W - 8, H - 8);
  g.textAlign = 'center'; g.fillStyle = '#1a1a1a'; g.font = '700 100px "Noto Sans JP","Noto Sans TC",sans-serif'; g.fillText(J[0], W / 2, 166);
  g.fillStyle = '#444'; g.font = '500 36px "Noto Sans JP",sans-serif'; g.fillText(J[1], W / 2, 50); g.font = '600 32px sans-serif'; g.fillText(J[2], W / 2, 208);
  g.fillStyle = col; g.fillRect(8, 222, W - 16, 64); g.fillStyle = '#fff'; g.font = '700 36px "Noto Sans JP",sans-serif'; g.textAlign = 'left'; if (nb(-1)) g.fillText('◀ ' + nb(-1), 30, 267); g.textAlign = 'right'; if (nb(1)) g.fillText(nb(1) + ' ▶', W - 30, 267);
  g.fillStyle = '#666'; g.font = '500 26px sans-serif'; g.textAlign = 'center'; g.fillText('新幹線', W / 2, 314);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; const m = new THREE.MeshLambertMaterial({ map: t }); BOARD.set(key, m); return m; }
const BG = { p: new THREE.PlaneGeometry(2.6, .84), post: new THREE.BoxGeometry(.08, 2.1, .08), postM: new THREE.MeshLambertMaterial({ color: 0x7c8288 }) };
window.__boardTex = boardTex;
// station name boards of a chunk: all faces with the same name in one draw, all posts in another
function boards(g, list) { if (!list.length) return; const by = new Map(), posts = []; const G = new THREE.Matrix4(), T = new THREE.Matrix4();
  for (const [name, x, y, z, ang, , k] of list) { G.makeRotationY(-ang).setPosition(x, y, z); const mt = boardTex(name, k); if (!by.has(mt)) by.set(mt, []); for (const f of [0, Math.PI]) by.get(mt).push(G.clone().multiply(T.makeRotationY(f).setPosition(0, 2.25, 0))); for (const dx of [-1.15, 1.15]) posts.push(G.clone().multiply(T.makeTranslation(dx, 1.05, 0))); }
  const add = (geo, mat, L) => { const im = sole(new THREE.InstancedMesh(geo, mat, L.length)); im.userData.sh = 1; L.forEach((q, i) => im.setMatrixAt(i, q)); im.computeBoundingSphere(); g.add(im); }; for (const [mt, L] of by) add(BG.p, mt, L); add(BG.post, BG.postM, posts); }
// While the view is loading, whole chunks at a time. Once there is ground all round the train, one chunk is prepared a little on every frame, then its
// buffers go to the graphics chip a few at a time (drawn with nothing in them, which only sends them), and only then does it appear.
let MJ = null; const bytesOf = m => { let n = 0; const G = m.geometry; for (const k in G.attributes) { const a = G.attributes[k]; n += ((a.data || a).array || '').byteLength || 0; } return n + (G.index && G.index.array ? G.index.array.byteLength : 0) + (m.isInstancedMesh ? m.instanceMatrix.array.byteLength : 0); };
function mjDrop() { const J = MJ; MJ = null; if (J.o) freeGrp(J.o.g); else if (J.r.tx) J.r.tx.dispose(); }
function mjBatch(on) { for (const q of MJ.b) { const m = q.m; m.visible = on ? true : q.v; m.frustumCulled = on ? false : q.f; if (m.isInstancedMesh) { if (on) { q.c = m.count; m.count = 0; } else m.count = q.c; } /* its shape is shared with other chunks */ else m.geometry.setDrawRange(0, on ? 0 : Infinity); } }
// shaders a new part of the world needs for the first time are compiled in the background before it is shown
function warmGpu(g, S, tex) { if (!renderer.properties || !renderer.capabilities.isWebGL2) return null; const w = { L: [], t: performance.now() }, rt = renderer.getRenderTarget(), into = MB.ok && MB.ok !== false && MB.rt && (tex || MB.cs || followSt); try { if (into) renderer.setRenderTarget(MB.rt); for (const m of renderer.compile(g, camera, S)) { const p = renderer.properties.get(m).currentProgram; if (p && !w.L.includes(p)) w.L.push(p); } } catch (e) { w.L = []; } w.U = [...w.L]; if (into) renderer.setRenderTarget(rt); return w; }
// asking a finished program for its inputs takes the browser a few milliseconds each time: a few programs a frame, before the picture needs them all at once. true: not done yet
function askProgs(w, ms = 2) { if (!w || !w.U) return false; const t0 = performance.now(); while (w.U.length) { const p = w.U.shift(); try { if (p.program) { p.getUniforms(); p.getAttributes(); } } catch (e) { } if (w.U.length && performance.now() - t0 > ms) return true; } return false; }
let PARC = false; const warming = w => { if (!w || performance.now() - w.t > (PARC ? 12000 : 3000)) return false; /* where the browser can say when a shader is done, it does come */ while (w.L.length) { try { if (w.L[0].program && !w.L[0].isReady()) return true; } catch (e) { /* thrown away meanwhile */ } w.L.shift(); } return false; };
// Things that come new into the picture (blocks made ready beforehand, trains, platform fittings, city models) first wait in GQ, unseen: their shaders are compiled
// in the background, then their data goes to the graphics chip a few MB a frame, drawn into a single pixel, and only then do they show. Without this the
// first picture after opening the view did all of it at once and stood still for half a second.
// The net under it: whatever reaches the drawing with a shader that is not there yet is left out of this picture and sent through the same gate (new things), or shown with the
// material it had until then (things already seen). Asking the chip for a shader and drawing with it at once held up the first picture in a big station for over two seconds.
const NET = { on: false, sh: new Set(), sw: [], cs: new Set() }, vbit = o => 1 << ((o.isInstancedMesh ? 1 : 0) | (o.isSkinnedMesh ? 4 : 0) | (o.instanceColor ? 8 : 0));
function shaderThere(m, o, b) { const P = renderer.properties.get(m), p = P.currentProgram; if (!p || m.__rd && !m.__rb /* known only for shadows so far */ || P.instancing !== !!o.isInstancedMesh || !!P.instancingColor !== !!o.instanceColor || P.skinning !== !!o.isSkinnedMesh) return false; try { if (p.program && !p.isReady()) return false; } catch (e) { return true; } m.__rb |= b; return true; }
// a shadow has a shader of its own (m.__wd: asked for by shadeWarm), also where the same material is drawn in the picture
function shadeThere(m, b) { const p = m.__wd && m.__wd[b]; if (!p) return false; try { if (p.program && !p.isReady()) return false; } catch (e) { } m.__rd |= b; SHC.dirty = true; return true; }
function netFit() { const f = renderer.renderBufferDirect; renderer.renderBufferDirect = function (cam, S, g, m, o, grp) { if (NET.on) { if (m.__rv !== m.version) { m.__rv = m.version; m.__rb = m.__rd = 0; m.__wd = null; } const b = vbit(o); if (S === null) { if (o.customDepthMaterial === m && !(m.__rd & b) && !shadeThere(m, b)) { NET.sh.add(o); return; } f(cam, S, g, m, o, grp); return; } if (!(m.__rb & b)) { if (S === scene || S === farScene || S === cabScene && FT.on) if (!shaderThere(m, o, b)) {
  if (!o.__lm) { if (S === cabScene) NET.cs.add(o); else if (!o.userData.gq) gateOne(o); return; } if (o.__lm !== m && !grp && renderer.properties.get(o.__lm).currentProgram) { if (!m.__q) { m.__q = 1; NET.sw.push([o, m]); } f(cam, S, g, o.__lm, o, grp); return; } m.__rb |= b; } } if (o.__lm !== m) o.__lm = m; } f(cam, S, g, m, o, grp); }; }
function gateOne(o) { o.userData.gq = o.layers.mask || 1; o.layers.mask = 0; GQ.push(o); }
const GQ = [], GW = [], GL_ = 31, SHQ = []; // SHQ: new things whose shadow has not been drawn yet
function shadeStep(max) { let n = 0; while (SHQ.length && n < max) { const o = SHQ.shift(); o.castShadow = true; SHC.dirty = true; n += bytesOf(o) + 1e5; } }
function gateAdd(g) { g.traverse(o => { if (o.isLight) o.layers.enable(GL_); if (!o.geometry || !o.material || o.userData.gq) return; gateOne(o); }); }
const texBytes = m => { let n = 0; for (const x of Array.isArray(m) ? m : [m]) for (const k of ['map', 'emissiveMap', 'normalMap']) { const t = x[k], i = t && t.image; if (i && !renderer.properties.get(t).__webglTexture) n += (i.width || 0) * (i.height || 0) * 4; } return n; };
// a picture that has not gone to the graphics chip yet, of any kind of material. They go one big one a frame, before the thing that shows them
const texNew = o => { const ok = t => t && t.isTexture && t.version > 0 && !t.isRenderTargetTexture && !renderer.properties.get(t).__webglTexture && (Array.isArray(t.image) ? t.image.length : t.image && t.image.complete !== false); for (const m of Array.isArray(o.material) ? o.material : [o.material]) { for (const k of ['map', 'emissiveMap', 'normalMap', 'alphaMap', 'roughnessMap']) if (ok(m[k])) return m[k]; if (m.uniforms) for (const k in m.uniforms) if (ok(m.uniforms[k].value)) return m.uniforms[k].value; } return null; };
function texStep(L) { for (const l of L) if (l.length) { let n = 0, t; while ((t = texNew(l[0]))) { if (n > 1e6) return true; renderer.initTexture(t); if (!renderer.properties.get(t).__webglTexture) return false; const i = Array.isArray(t.image) ? t.image[0] : t.image; n += ((i.image || i).width || 0) * ((i.image || i).height || 0) * 4 * (Array.isArray(t.image) ? 6 : 1); } if (n > 1e6) return true; } return false; }
// The phone's chip shows nothing new while it makes a shader (about .06 s each, thirteen asked for at once: .8 s). While somebody is looking, everybody who wants one asks here first:
// yes only when the last one is done and a moment has passed
const CHIP = { t: 0 }; function chipFree() { if (!window.__3don || DRYON || !PARC) return true; const L = renderer.info.programs; for (const p of L) { if (p.done || !p.program) continue; if (!p.isReady()) { CHIP.t = performance.now(); return false; } p.done = 1; CHIP.t = performance.now(); } return performance.now() - CHIP.t > 45; }
// one thing for every shader still missing in these
function needed(roots) { const L = [], K = new Map(); for (const r of roots) r.traverse(o => { if (!o.material) return; const b = vbit(o); for (const m of Array.isArray(o.material) ? o.material : [o.material]) if (m && !((K.get(m) || 0) & b)) { K.set(m, (K.get(m) || 0) | b); if (!L.includes(o)) L.push(o); } }); return L; }
const only = o => ({ traverse: f => f(o), traverseVisible() { } });
// the same as renderer.compileAsync, but one after the other
async function inTurn(g, cam, S, rt) { for (const o of needed([g])) { for (let i = 0; i < 600 && !chipFree(); i++) await new Promise(f => setTimeout(f, 16)); const old = renderer.getRenderTarget(), n = renderer.info.programs.length; try { renderer.setRenderTarget(rt ? rt() : null); renderer.compile(only(o), cam, S); } catch (e) { console.warn('TURN', e); } renderer.setRenderTarget(old); if (renderer.info.programs.length > n && !window.__3don) await new Promise(f => setTimeout(f, 0)); }
  const L = needed([g]).flatMap(o => Array.isArray(o.material) ? o.material : [o.material]).map(m => renderer.properties.get(m).currentProgram).filter(Boolean); for (let i = 0; i < 600 && L.some(p => p.program && !p.isReady()); i++) await new Promise(f => setTimeout(f, 16)); }
// how many shaders are asked for at a time: the phone's chip makes them one after the other and shows nothing new meanwhile. One while somebody is looking, a few while the view is still unseen
const newMat = o => { const b = vbit(o); for (const m of Array.isArray(o.material) ? o.material : [o.material]) if (m && !(m.__rb & b)) return m; return null; };
function gateWarm() { const calm = DRY && DRY.idle, seen = window.__3don && !DRYON; if (!GQ.length && !NET.sh.size && !NET.sw.length && !NET.cs.size) return; let fly = 0; for (const g of GW) for (const w of g.w) if (warming(w)) fly += w.L.length; if (!mbTest()) return; if (calm ? GW.length : seen ? !chipFree() : fly >= 6) return;
  if (NET.sh.size) { const L = [...NET.sh].slice(0, seen ? 1 : 6), w = { L: [], U: [], t: performance.now() }; for (const o of L) NET.sh.delete(o); shadeWarm(L, w, true); if (w.L.length) { GW.push({ L: [[], []], w: [null, w] }); if (seen) return; } }
  if (NET.cs.size) { const r = renderer.getRenderTarget(), w = { L: [], U: [], t: performance.now() }; renderer.setRenderTarget(null); let i = 0; for (const o of NET.cs) { NET.cs.delete(o); let q = o; while (q.parent) q = q.parent; if (q !== cabScene || !newMat(o)) continue; for (const m of renderer.compile({ traverse: f => f(o), traverseVisible() { } }, cabCam, cabScene)) { const p = renderer.properties.get(m).currentProgram; if (p && !w.L.includes(p)) w.L.push(p); } if (++i >= 3) break; } renderer.setRenderTarget(r); w.U = [...w.L]; if (w.L.length) { GW.push({ L: [[], []], w: [null, w] }); if (seen) return; } }
  if (NET.sw.length) { const [o, m] = NET.sw.shift(); let q = o; while (q.parent) q = q.parent; m.__q = 0; if (q === cabScene) NET.cs.add(o); else if (o.material === m && (q === scene || q === farScene)) { GW.push({ L: [[], []], w: [null, warmGpu({ traverse: f => f(o), traverseVisible() { } }, q, true)] }); if (seen) return; } }
  const L = [[], []], w = [null, null], all = renderer.info.programs, n0 = all.length, max = seen ? 1 : calm ? 3 : 8, t0 = performance.now(), old = renderer.getRenderTarget(); let k = 0; if (MB.ok && MB.rt) renderer.setRenderTarget(MB.rt);
  for (const n = calm ? 8 : 1e9; k < GQ.length && k < n && all.length - n0 < max && performance.now() - t0 < (seen ? 2 : 12); k++) { const o = GQ[k]; let q = o; while (q.parent) q = q.parent; const i = q === farScene ? 0 : q === scene ? 1 : -1; if (i < 0) { o.layers.mask = o.userData.gq; o.userData.gq = 0; continue; } L[i].push(o); w[i] = w[i] || { L: [], U: [], t: t0 }; if (!newMat(o)) continue;
    try { for (const m of renderer.compile({ traverse: f => f(o), traverseVisible() { } }, camera, slim(q))) { const p = renderer.properties.get(m).currentProgram; if (p && !w[i].U.includes(p)) { w[i].L.push(p); w[i].U.push(p); } } } catch (e) { console.warn('WARM', e); } }
  renderer.setRenderTarget(old); GQ.splice(0, k); if (L[0].length || L[1].length) { GW.push({ L, w }); shadeWarm(L[1], w[1]); } }
// a scene with nothing in it but its lamps, all a shader has to know of it
const SLIMS = new Map(), slim = S => { let q = SLIMS.get(S); if (!q) { SLIMS.set(S, q = Object.create(S)); q.traverseVisible = f => { for (const o of S.children) if (o.isLight && o.visible) f(o); }; } return q; };
// the shadows have programs of their own: asked for along with the thing's
let SHS = null; function shadeWarm(L, w, all) { if (!w || !scene || !sun || !sun.shadow.map) return; if (!SHS) { SHS = Object.create(scene); SHS.fog = null; SHS.environment = null; } const old = renderer.getRenderTarget(), SD = [THREE.BackSide, THREE.FrontSide, THREE.DoubleSide]; renderer.setRenderTarget(sun.shadow.map);
  try { for (const o of L) { const D = (all || o.castShadow) && o.customDepthMaterial, m = Array.isArray(o.material) ? o.material[0] : o.material; if (!D || !m) continue; const p = Object.create(o); Object.defineProperty(p, 'material', { value: D }); Object.defineProperty(p, 'children', { value: [] }); D.side = m.shadowSide ?? SD[m.side]; D.alphaMap = m.alphaMap; D.alphaTest = m.alphaTest; D.map = m.map; renderer.compile(p, sun.shadow.camera, SHS); const q = renderer.properties.get(D).currentProgram; if (D.__rv !== D.version) { D.__rv = D.version; D.__rb = D.__rd = 0; D.__wd = null; } if (q) (D.__wd = D.__wd || {})[vbit(o)] = q; if (q && !w.U.includes(q)) { w.L.push(q); w.U.push(q); } } } catch (e) { console.warn('SHADE', e); } renderer.setRenderTarget(old); }
let QUIET = 0, QN = 0; const calmly = () => !DRYON && performance.now() < QUIET, turn = k => !calmly() || DRDT > .06 || QN % 4 === k; // just opened: what is left to do comes bit by bit, each picture does one kind of it
function gateStep(rt, max) { if (late() || flying()) return; if (calmly()) { if (!turn(0)) return; max = 1e6; } gateWarm(); const k = GW.findIndex(g => !warming(g.w[0]) && !warming(g.w[1])); if (k < 0) return; // the first group whose shaders are there
  const { L } = GW[k]; if (askProgs(GW[k].w[0], max / 1.5e6) || askProgs(GW[k].w[1], max / 1.5e6) || texStep(L)) return; const sh = renderer.shadowMap.autoUpdate, lm = camera.layers.mask, sc = [], old = renderer.getRenderTarget(); let n = 0; renderer.shadowMap.autoUpdate = false; camera.layers.set(GL_);
  if (rt) { sc.push(MB.rt.scissorTest, MB.rt.scissor.clone()); MB.rt.scissorTest = true; MB.rt.scissor.set(0, 0, 1, 1); renderer.setRenderTarget(MB.rt); } else { renderer.setScissor(0, 0, 1, 1); renderer.setScissorTest(true); }
  for (let i = 0; i < 2; i++) { const B = []; while (L[i].length && n < max) { const o = L[i].shift(); n += bytesOf(o) + texBytes(o.material) + 2e4; B.push([o, o.frustumCulled]); if (o.frustumCulled && !o.isInstancedMesh && o.geometry && !o.geometry.boundingSphere) o.geometry.computeBoundingSphere(); /* else all of them are measured in the first picture that shows them */ o.frustumCulled = false; o.layers.mask = 1 << GL_; } if (!B.length) continue;
    try { renderer.render(i ? scene : farScene, camera); } catch (e) { console.error('GATE', e); } for (const [o, f] of B) { { const b = vbit(o); for (const m of Array.isArray(o.material) ? o.material : [o.material]) { if (m.__rv !== m.version) { m.__rv = m.version; m.__rb = m.__rd = 0; m.__wd = null; } m.__rb |= b; } } o.frustumCulled = f; o.layers.mask = o.userData.gq; o.userData.gq = 0; if (o.castShadow) SHC.dirty = true; if (DRYON && o.castShadow) { o.castShadow = false; SHQ.push(o); } } }
  if (rt) { MB.rt.scissorTest = sc[0]; MB.rt.scissor.copy(sc[1]); } else renderer.setScissorTest(false); renderer.setRenderTarget(old); renderer.shadowMap.autoUpdate = sh; camera.layers.mask = lm; if (!L[0].length && !L[1].length) GW.splice(k, 1); }
// answers true when the next step has to wait for a frame to be drawn. gpu: the picture is being drawn, so the chunk can go to the graphics chip piece by piece here
function mjStep(rush, gpu) { const J = MJ, r = J.r, c = CH.get(r.key); if (!c || c.id !== r.id) { if (J.b) mjBatch(false); mjDrop(); return false; }
  if (!J.o) { const t0 = performance.now(); do { const q = J.it.next(); if (q.done) { if (!q.value) { MJ = null; return false; } J.o = q.value; if (!gpu) { MJ = null; gateAdd(J.o.g); J.o.done(); return false; } J.L = J.o.g.children.filter(m => m.geometry && !(m.userData.sh && !m.isInstancedMesh)).map(m => ({ m, v: m.visible, f: m.frustumCulled })); J.b = null; for (const x of J.o.g.children) x.visible = false; { const S = J.o.near ? scene : farScene; for (const x of J.o.g.children) x.visible = true; J.w = warmGpu(J.o.g, S); for (const x of J.o.g.children) x.visible = false; S.add(J.o.g); } J.o.g.updateMatrixWorld(true); return true; } } while (performance.now() - t0 < (rush ? 3 : 1.2)); return false; }
  if (warming(J.w) || askProgs(J.w)) return true; if (J.b) { mjBatch(false); for (const q of J.b) q.m.visible = false; } J.b = []; let n = 0; while (J.L.length && n < (rush ? 2e6 : 6e5)) { const q = J.L.shift(); J.b.push(q); n += bytesOf(q.m); J.all.push(q); }
  if (J.b.length) { mjBatch(true); return true; } for (const x of J.o.g.children) x.visible = true; for (const q of J.all) q.m.visible = q.v; MJ = null; J.o.done(); return true; }
function pumpUploads(budgetMs) { if (!upQ.length && !MJ || late()) return; let calm = false; if (followTr || followSt) { let n = 0; for (const c of CH.values()) if (c.z === 15 && c.grp) n++; calm = n >= 9 || !!HDN; }
  const on = window.__3don, t0 = performance.now(); do { try { if (!MJ) { if (!upQ.length) return; const r = upQ.shift(); MJ = { r, it: mountParts(r), o: null, b: null, L: null, all: [] }; } if (mjStep(!on || !calm || upQ.length > 3, on && calm)) return; } catch (e) { MJ = null; console.error('MOUNT', e); } } while ((!calm || !on) && performance.now() - t0 < budgetMs); }
// ground height from loaded chunks (near first, then far)
function groundAt(lat, lon) { for (const z of [15, 13]) { const [fx, fy] = tileF(lat, lon, z), c = CH.get(keyOf(z, Math.floor(fx), Math.floor(fy))); if (!c || !c.hs) continue;
    const G = c.G || 33, N = G - 1, u = (fx - c.x) * N, v = (fy - c.y) * N, i = Math.max(0, Math.min(N - 1, Math.floor(u))), j = Math.max(0, Math.min(N - 1, Math.floor(v))), a = u - i, b = v - j, p = c.hs, h = (q, w) => p[((j + w) * G + i + q) * 3 + 1];
    // the triangle as drawn (the grid is split along the same diagonal), so whatever stands on the ground meets it exactly
    return a + b <= 1 ? h(0, 0) + a * (h(1, 0) - h(0, 0)) + b * (h(0, 1) - h(0, 0)) : h(1, 1) + (1 - a) * (h(0, 1) - h(1, 1)) + (1 - b) * (h(1, 0) - h(1, 1)); } return 0; }
// ---------- PLATEAU textured LOD2 buildings around stations (MLIT open data) ----------
let PLX = null, GLTFL = null; const PLL = new Map();
fetch('plateau/index.json').then(r => r.json()).then(j => { PLX = j; }).catch(() => { PLX = {}; });
async function gltfLoader() { if (!GLTFL) { const m = await import('https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/loaders/GLTFLoader.js'); GLTFL = new m.GLTFLoader(); } return GLTFL; }
function groundOpt(lat, lon) { for (const z of [15, 13]) { const [fx, fy] = tileF(lat, lon, z), c = CH.get(keyOf(z, Math.floor(fx), Math.floor(fy))); if (c && c.hs) return groundAt(lat, lon); } return null; }
async function loadPL(n, s) { const e = { s }; PLL.set(n, e);
  try { const L = await gltfLoader(), grp = new THREE.Group(); let smp = [];
    for (const f of s.files) { const g = await L.loadAsync('plateau/' + encodeURIComponent(f)); smp = smp.concat(g.scene.userData.samples || []);
      const Q = []; g.scene.traverse(o => { if (o.isMesh) Q.push(o); }); let tq = performance.now(); for (const o of Q) { if (performance.now() - tq > 3) { await new Promise(f => requestAnimationFrame(f)); tq = performance.now(); } (o => { if (o.isMesh && !o.material.map) { // untextured PLATEAU: wrap walls with the generic facade texture
        shared(); let ge = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry; ge.computeVertexNormals(); const P = ge.attributes.position, N = ge.attributes.normal, uv = new Float32Array(P.count * 2);
        for (let i = 0; i < P.count; i++) { const nx = N.getX(i), ny = N.getY(i), nz = N.getZ(i); if (Math.abs(ny) < .5) { const L = Math.hypot(nx, nz) || 1; uv[i * 2] = (P.getX(i) * -nz / L + P.getZ(i) * nx / L) / 3.2; uv[i * 2 + 1] = P.getY(i) / 3.6; } else { uv[i * 2] = .02; uv[i * 2 + 1] = .5; } }
        ge.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); if (ge !== o.geometry) o.geometry.dispose(); o.geometry = ge; o.material.dispose(); o.material = M.plF || (M.plF = facPatch(new THREE.MeshLambertMaterial({ map: M.fac[5].map, emissiveMap: M.fac[5].emissiveMap, emissive: 0 }), 1)); /* one for all of them */ o.userData.fac = 1; o.castShadow = true; o.receiveShadow = true; return; }
      if (o.isMesh) { if (!o.geometry.attributes.normal) o.geometry.computeVertexNormals(); o.castShadow = true; o.receiveShadow = true; const m = o.material; o.material = wxPatch(new THREE.MeshLambertMaterial({ map: m.map || null, color: m.map ? 0xffffff : 0xd6d4ce })); if (m.map) { m.map.anisotropy = 4; m.map.colorSpace = THREE.SRGBColorSpace; } m.dispose(); } })(o); } grp.add(g.scene); }
    if (!PLL.has(n)) return; e.grp = grp; e.smp = smp; gateAdd(grp); root.add(grp); placePL(); } catch (err) { console.warn('PLATEAU', n, err); } }
function placePL() { for (const [n, e] of PLL) { if (!e.grp) continue; const ck = origin.lat + '|' + [...CH.values()].reduce((a, c) => a + (c.hs ? c.id : 0), 0); if (e.ck === ck) continue; e.ck = ck; const s = e.s, [x, z] = toW(s.lat, s.lon), kx0 = 111320 * Math.cos(s.lat * R2), d = [];
    for (const q of e.smp) { const g = groundOpt(s.lat - q[1] / ky, s.lon + q[0] / kx0); if (g != null) d.push(Math.max(0, g) - q[2]); }
    if (d.length > 5) { d.sort((a, b) => a - b); e.off = d[d.length >> 1]; } const y = e.off ?? -1e4, q = e.grp.position; if (!e.fz) { freeze(e.grp); e.fz = 1; } if (q.x !== x || q.y !== y || q.z !== z || !e.pd) { e.pd = 1; q.set(x, y, z); e.grp.updateMatrix(); e.grp.updateMatrixWorld(true); } } }
function plateauNear(lat, lon) { if (!PLX) return; for (const n in PLX) { const s = PLX[n], d = Math.hypot((s.lon - lon) * KXF, (s.lat - lat) * ky); if (d < 2500 && !PLL.has(n) && !groundHas(n, renderer)) loadPL(n, s); }
  for (const [n, e] of PLL) { const s = e.s; if (Math.hypot((s.lon - lon) * KXF, (s.lat - lat) * ky) > 6000) { if (e.grp) { root.remove(e.grp); e.grp.traverse(o => { if (o.isMesh) { o.geometry.dispose(); if (o.userData.g0) o.userData.g0.dispose(); if (!o.userData.fac) { o.material.map && o.material.map.dispose(); o.material.dispose(); } } }); } PLL.delete(n); } }
  placePL(); }
// which chunks we want, most important first
function stream(lat, lon, tr, p, few) { // few: how far from the place the blocks may lie, while the view is not open yet
  if (!origin || (followTr && Math.hypot((lon - origin.lon) * KXF, (lat - origin.lat) * ky) > 60000)) { for (const c of [...CH.values()]) dropChunk(c); origin = { lat, lon }; KXF = 111320 * Math.cos(lat * R2); weather(lat, lon); }
  const dx = (lon - origin.lon) * KXF, dz = -(lat - origin.lat) * ky;
  if (Math.hypot(dx, dz) > 3000) { const oo = origin, ok = KXF; origin = { lat, lon }; KXF = 111320 * Math.cos(lat * R2); tunnelMove(oo, KXF / ok, -dx * KXF / ok, -dz); for (const c of CH.values()) place(c); if (camera) { camera.position.x -= dx; camera.position.z -= dz; tgt.x -= dx; tgt.z -= dz; FOL.p.x -= dx; FOL.p.z -= dz; } weather(lat, lon); }
  watchWorker(); BARE = !DRYON && window.__3don && !around([lat, lon]); const want = new Map(), add = (z, x, y, s) => { const k = keyOf(z, x, y); if (!want.has(k) || want.get(k)[3] > s) want.set(k, [z, x, y, s]); };
  let hx = 0, hy = 0; if (tr && tr.path && p) { const a = pathMap(tr, p.km + .6); const [ax, ay] = tileF(a.la, a.lon, 15), [bx, by] = tileF(lat, lon, 15); const L = Math.hypot(ax - bx, ay - by) || 1; hx = (ax - bx) / L; hy = (ay - by) / L;
    for (const d of [1.2, 2.2, 3.2, 4.2, 5.4].filter(d => d < 2.5 || (p.kmh || 0) > 120)) { const q = pathMap(tr, p.km + d), [qx, qy] = tileF(q.la, q.lon, 15); add(15, Math.floor(qx), Math.floor(qy), 3 + d); } }
  const [cx, cy] = tileF(lat, lon, 15); for (let j = -2; j <= 2; j++) for (let i = -2; i <= 2; i++) { const X = Math.floor(cx) + i, Y = Math.floor(cy) + j, ddx = X + .5 - cx, ddy = Y + .5 - cy, d = Math.hypot(ddx, ddy); add(15, X, Y, d * 2 - (ddx * hx + ddy * hy) * .8); }
  const [fx, fy] = tileF(lat, lon, 13); for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) { const X = Math.floor(fx) + i, Y = Math.floor(fy) + j, d = Math.hypot(X + .5 - fx, Y + .5 - fy); add(13, X, Y, d < .8 ? .5 : 2.5 + d); }
  // full buildings only within reach (less on a phone, whose memory and GPU fill up first); a little slack before a chunk goes back to far
  const fine = matchMedia('(pointer: coarse)').matches ? .5 : 1, lodOf = (X, Y) => { const ex = Math.max(X - cx, 0, cx - X - 1), ey = Math.max(Y - cy, 0, cy - Y - 1), d = Math.hypot(ex, ey), o = CH.get(keyOf(15, X, Y)); if (!SNON && housePlan()) return 1; /* the buildings are the same near and far; only deep snow has more shape near by */
    return d < fine || (o && o.lod === 1 && d < fine + .25) ? 1 : 0; };
  { const a = SK.seaAt(lat, lon, Math.max(0, groundAt(lat, lon) || 0)), d = p && p.z != null ? SK.seaAt(lat, lon, Math.max(0, p.z - 6)).d : a.d; SNON = d > (SNON ? .07 : .1); }
  const order = {}; for (const [k, v] of [...want].sort((a, b) => a[1][3] - b[1][3])) { if (few && v[3] > few) continue; request(v[0], v[1], v[2], v[0] === 15 ? lodOf(v[1], v[2]) : 1); order[k] = v[3]; }
  WK && WK.postMessage({ type: 'prio', order });
  if (few !== HFEW && !(PLW && !window.__3don && !(DRY && DRY.on))) plateauNear(lat, lon); /* on the way in the line is kept free for what you will stand on */
  for (const c of [...CH.values()]) if (!want.has(c.key)) { const [tx, ty] = tileF(lat, lon, c.z), d = Math.max(Math.abs(c.x + .5 - tx), Math.abs(c.y + .5 - ty)); if (d > (c.z === 15 ? 4 : 2.6) || c.state === 'q') dropChunk(c); }
  if (nearWater) { const [wx, wz] = toW(lat, lon); nearWater.position.set(wx, -1, wz); }
}
const ready = (lat, lon) => { const [a, b] = tileF(lat, lon, 15), [c, d] = tileF(lat, lon, 13), n = CH.get(keyOf(15, Math.floor(a), Math.floor(b))), f = CH.get(keyOf(13, Math.floor(c), Math.floor(d))); return n && n.state === 'ok' && (!f || f.state === 'ok' || f.state === 'err'); };
let WX = null, wxAt = 0, wxChk = 0, wxKey = ''; const WXT = { inTun: false };
// weather mode: 'live' follows Open-Meteo at the train; the others let you pick sunshine, rain or snow yourself
const WXL = { live: '即時天氣', sun: '☀️ 晴天', rain: '🌧️ 下雨', snow: '❄️ 下雪' };
const wxLive = () => (followTr && SK.wxOf && SK.wxOf(followTr)) || SK.wxVal(WX);
const wxNow = () => SK.wxEff(wxLive());
let layT = 0; const wxShort = () => { if (BARE) return '｜地面下載中'; const m = SK.wxMode(), L = wxLive(), t = SK.wxView() ? '' : m !== 'live' ? WXL[m] : L ? SK.wxText(L) : ''; return t ? '｜' + t : ''; };
function wxLabel() { const m = SK.wxMode(), L = wxLive(); if (SK.wxView()) return SK.wxTag(SK.wxView()) + ' ▾'; if (m !== 'live') return WXL[m] + '（手動）▾'; return (L ? SK.wxTag(L) + (L.pd || L.norm ? '（非即時）' : '') : '天氣讀取中') + ' ▾'; }
// ---------- falling rain: every drop is a thin streak drawn from where it was to where it is while the eye takes it in (about 1/28 s),
// seen from the moving train, so standing still it falls almost straight, at 230 km/h it slants back nearly flat. How many there are and how
// fast they fall follow the rainfall in mm per hour (drizzle ~4 m/s, a downpour ~9 m/s); the far layer is the rain seen falling on the train from the air
function rainLayer(n, box) { const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([0, -1, 0, 1, -1, 0, 1, 1, 0, 0, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
  const O = new Float32Array(n * 4); for (let i = 0; i < n; i++) { O[i * 4] = Math.random() * box[0]; O[i * 4 + 1] = Math.random() * box[1]; O[i * 4 + 2] = Math.random() * box[2]; O[i * 4 + 3] = Math.random(); } g.setAttribute('o', new THREE.InstancedBufferAttribute(O, 4)); g.instanceCount = n;
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor,
    uniforms: { uT: { value: 0 }, uC: { value: new THREE.Vector3() }, uB: { value: new THREE.Vector3(...box) }, uV: { value: new THREE.Vector3() }, uW: { value: new THREE.Vector3() }, uF: { value: 6 }, uE: { value: 1 / 28 }, uSz: { value: .001 }, uRes: { value: new THREE.Vector2(1, 1) }, uA: { value: 1 }, uCol: { value: new THREE.Color(1, 1, 1) }, uCarInv: { value: new THREE.Matrix4() }, uCarOn: { value: 0 }, uK: { value: new THREE.Vector3() }, uD: { value: new THREE.Vector3() }, uRP: { value: new THREE.Vector3() }, uRD: { value: new THREE.Vector2(1, 0) }, uRS: { value: new THREE.Vector3() }, uROn: { value: 0 } },
    vertexShader: `uniform float uT, uSz, uCarOn, uA, uF, uE, uROn; uniform vec3 uC, uB, uV, uW, uK, uD, uRP, uRS; uniform vec2 uRes, uRD; uniform mat4 uCarInv; attribute vec4 o; varying float vA; varying vec2 vQ; varying float vL;
      void main() { float r = o.w, r2 = fract(r * 57.31); vec3 fall = vec3(uW.x, -uF * (.8 + .4 * r), uW.z);
        vec3 w = mod(o.xyz + fall * uT + uD - uC + .5 * uB, uB) - .5 * uB + uC, e = abs(w - uC) / uB; vA = uA * (.55 + .45 * r2) * (1. - smoothstep(.4, .5, max(max(e.x, e.z), e.y)));
        if (uROn > .5) { vec2 d = w.xz - uRP.xz; float cx = dot(d, uRD), cz = dot(d, vec2(-uRD.y, uRD.x)); if (abs(cx) < uRS.x && abs(cz) < uRS.z && w.y < uRP.y + uRS.y) vA = 0.; }
        if (uCarOn > .5) { vec3 c = (uCarInv * vec4(w, 1.)).xyz; if (abs(c.z) < 1.75 && c.y < 5. && c.y > -3. && abs(c.x) < 220.) vA = 0.; }
        vec3 mv = (fall + uK - uV) * uE; vec4 a = viewMatrix * vec4(w - .5 * mv, 1.), b = viewMatrix * vec4(w + .5 * mv, 1.); vA *= smoothstep(1.2, 3.2, -(a.z + b.z) * .5);
        if (a.z > -.2 || b.z > -.2) vA = 0.; vec4 A = projectionMatrix * a, B = projectionMatrix * b; vec2 sa = A.xy / A.w * uRes * .5, sb = B.xy / B.w * uRes * .5, d = sb - sa; float L = length(d); d = L > .01 ? d / L : vec2(0., 1.);
        vec4 q = position.x < .5 ? A : B; float px = uSz * (.6 + r2 * .8) * projectionMatrix[1][1] * uRes.y * .5 / q.w, hw = max(px, .65); vA *= pow(min(1., px / hw), .5) * pow((2. * hw) / (2. * hw + L), .12);
        if (vA < .01) { gl_Position = vec4(2., 2., 2., 1.); return; }
        vec2 off = d * (position.x < .5 ? -hw : hw) + vec2(-d.y, d.x) * position.y * hw; vL = L / hw * .5 + 1.; vQ = vec2((position.x * 2. - 1.) * vL, position.y); q.xy += off / uRes * 2. * q.w; gl_Position = q; }`,
    fragmentShader: `uniform vec3 uCol; varying float vA; varying vec2 vQ; varying float vL; void main() { float t = length(vec2(max(0., abs(vQ.x) - vL + 1.), vQ.y)), a = vA * (1. - smoothstep(.2, 1., t)) * (.75 + .25 * smoothstep(-vL, vL, vQ.x)); if (a < .005) discard; gl_FragColor = vec4(uCol, a); }` });
  const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = 5; o.userData.n = n; return o; }
// near: the drops right outside the window (hidden under a platform roof), mid: the rain a few dozen metres out, far: the rain around the train seen from the air
function makePrecip() { const G = new THREE.Group(); G.L = [rainLayer(2400, [22, 14, 22]), rainLayer(9000, [90, 40, 90]), rainLayer(6000, [360, 150, 360])]; G.near = new THREE.Group(); G.near.add(G.L[0], G.L[1]); G.add(G.near, G.L[2]); G.visible = false; return G; }
// mm: rainfall in mm per hour; light: colour of the daylight on a drop; inside: seen from the cab or a seat
function rainFrame(G, on, dt, carH, mm, light, inside, carry, roof) { G.visible = on; if (!on) return; renderer.getDrawingBufferSize(_dbs).multiplyScalar(MB.ok ? QL().s : 1); const far = camera.position.distanceTo(tgt) > 140 && !inside, k = Math.min(1, Math.sqrt(Math.max(.05, mm) / 8));
  if (carH) _ci.copy(carH.matrixWorld).invert();
  G.L.forEach((o, i) => { const u = o.material.uniforms; u.uT.value = (u.uT.value + dt * Math.min(1, Math.abs(SK.rate ? SK.rate() : 1) || 1)) % 3000; u.uRes.value.copy(_dbs); u.uA.value = [.6, .55, .42][i] * (.55 + .45 * k); u.uCol.value.copy(light); u.uCarOn.value = carH ? 1 : 0; if (carH) u.uCarInv.value.copy(_ci);
    u.uV.value.copy(MB.d).multiplyScalar(1 / MB.sh).clampLength(0, 130); u.uK.value.copy(u.uV.value).multiplyScalar(carry || 0); u.uD.value.addScaledVector(u.uK.value, dt * Math.min(1, Math.abs(SK.rate ? SK.rate() : 1) || 1)); for (const a of ['x', 'y', 'z']) u.uD.value[a] %= u.uB.value[a]; u.uROn.value = roof ? 1 : 0; if (roof) { u.uRP.value.copy(roof.p); u.uRD.value.set(Math.cos(roof.h), Math.sin(roof.h)); u.uRS.value.set(160, 14, 7); } u.uF.value = 4 + 5 * k; u.uW.value.set(.6 + k * 1.6, 0, .3 + k * .8);
    o.geometry.instanceCount = Math.round(o.userData.n * (.12 + .88 * k) * Math.min(1, .4 + .6 * QL().lod)); if (i < 2 || !far) u.uC.value.copy(camera.position); else u.uC.value.set(tgt.x, tgt.y + 50, tgt.z); u.uSz.value = [.0015, .003, far ? .03 : .008][i]; }); }
// falling snow: every flake is a small quad drawn from where it was to where it is during the exposure, seen from the moving camera, so at
// speed it streaks past the way it does outside a train window, close ones long and soft, far ones short; the longer the streak the fainter
function snowLayer(n, box, size) { const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([0, -1, 0, 1, -1, 0, 1, 1, 0, 0, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
  const O = new Float32Array(n * 4); for (let i = 0; i < n; i++) { O[i * 4] = Math.random() * box[0]; O[i * 4 + 1] = Math.random() * box[1]; O[i * 4 + 2] = Math.random() * box[2]; O[i * 4 + 3] = Math.random(); } g.setAttribute('o', new THREE.InstancedBufferAttribute(O, 4)); g.instanceCount = n;
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor,
    uniforms: { uT: { value: 0 }, uC: { value: new THREE.Vector3() }, uB: { value: new THREE.Vector3(...box) }, uV: { value: new THREE.Vector3() }, uW: { value: new THREE.Vector3() }, uSz: { value: size }, uRes: { value: new THREE.Vector2(1, 1) }, uA: { value: 1 }, uCol: { value: new THREE.Color(1, 1, 1) }, uCarInv: { value: new THREE.Matrix4() }, uCarOn: { value: 0 }, uRP: { value: new THREE.Vector3() }, uRD: { value: new THREE.Vector2(1, 0) }, uRS: { value: new THREE.Vector3() }, uROn: { value: 0 } },
    vertexShader: `uniform float uT, uSz, uCarOn, uA, uROn; uniform vec3 uC, uB, uV, uW, uRP, uRS; uniform vec2 uRes, uRD; uniform mat4 uCarInv; attribute vec4 o; varying float vA; varying vec2 vQ; varying float vL;
      void main() { float r = o.w, r2 = fract(r * 57.31), tu = uT * (.6 + r2 * .8) + r * 40.;
        vec3 fall = vec3(uW.x + .35 * sin(tu), -(.9 + r * .9), uW.z + .35 * cos(tu * .8));
        vec3 p = o.xyz + vec3(uW.x * uT, -(.9 + r * .9) * uT, uW.z * uT) + vec3(.4 * sin(tu), .12 * sin(tu * 1.7), .4 * cos(tu * .8));
        vec3 w = mod(p - uC + .5 * uB, uB) - .5 * uB + uC, e = abs(w - uC) / uB; vA = uA * (1. - smoothstep(.4, .5, max(max(e.x, e.z), e.y)));
        if (uROn > .5) { vec2 rd = w.xz - uRP.xz; if (abs(dot(rd, uRD)) < uRS.x && abs(dot(rd, vec2(-uRD.y, uRD.x))) < uRS.z && w.y < uRP.y + uRS.y) vA = 0.; }
        if (uCarOn > .5) { vec3 c = (uCarInv * vec4(w, 1.)).xyz; if (abs(c.z) < 1.75 && c.y < 5. && c.y > -3. && abs(c.x) < 220.) vA = 0.; }
        vec3 mv = (fall - uV) * (1. / 200.); vec4 a = viewMatrix * vec4(w - .5 * mv, 1.), b = viewMatrix * vec4(w + .5 * mv, 1.); vA *= smoothstep(.5, 1.6, -(a.z + b.z) * .5);
        if (a.z > -.3 || b.z > -.3) vA = 0.; vec4 A = projectionMatrix * a, B = projectionMatrix * b; vec2 sa = A.xy / A.w * uRes * .5, sb = B.xy / B.w * uRes * .5, d = sb - sa; float L = length(d); d = L > .01 ? d / L : vec2(1., 0.);
        vec4 q = position.x < .5 ? A : B; float px = uSz * (.55 + r2 * .9) * projectionMatrix[1][1] * uRes.y * .5 / q.w, hw = max(px, .75); vA *= min(1., px / hw) * pow((2. * hw) / (2. * hw + L), .42);
        if (vA < .012) { gl_Position = vec4(2., 2., 2., 1.); return; }
        vec2 off = d * (position.x < .5 ? -hw : hw) + vec2(-d.y, d.x) * position.y * hw; vL = L / hw * .5 + 1.; vQ = vec2((position.x * 2. - 1.) * vL, position.y); q.xy += off / uRes * 2. * q.w; gl_Position = q; }`,
    fragmentShader: `uniform vec3 uCol; varying float vA; varying vec2 vQ; varying float vL; void main() { float t = length(vec2(max(0., abs(vQ.x) - vL + 1.), vQ.y)), a = vA * (1. - smoothstep(.25, 1., t)); if (a < .006) discard; gl_FragColor = vec4(uCol, a); }` });
  const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = 5; o.userData.n = n; return o; }
function makeSnow() { const G = new THREE.Group(); G.L = [snowLayer(2600, [26, 16, 26], .009), snowLayer(6000, [90, 44, 90], .02), snowLayer(6000, [360, 150, 360], .075)]; G.add(...G.L); G.visible = false; return G; }
const _dbs = new THREE.Vector2();
// k: how hard it snows, 0..1; light: colour of the daylight on a flake
// coming out of a tunnel the eye is still set for the dark: the white outside is blinding for a moment, then settles
function flashFrame(dt, tun, day) { MB.tn = tun; if (tun) { MB.dk = Math.min(1, (MB.dk || 0) + dt / 2.5); MB.fl = 1; } else { MB.dk = (MB.dk || 0) * (1 - ez(dt, 2.1)); MB.fl = 1 + MB.dk * day * (1.1 + 1.9 * Math.min(1, Math.max(0, WXU.uDep.value) / .1)); } }
function snowFrame(G, on, dt, carH, k, light, inside, roof) { G.visible = on; if (!on) return; renderer.getDrawingBufferSize(_dbs).multiplyScalar(MB.ok ? QL().s : 1); const far = camera.position.distanceTo(tgt) > 140 && !inside;
  if (carH) _ci.copy(carH.matrixWorld).invert();
  G.L.forEach((o, i) => { const u = o.material.uniforms; u.uT.value = (u.uT.value + dt * Math.min(1, Math.abs(SK.rate ? SK.rate() : 1) || 1)) % 3000; u.uRes.value.copy(_dbs); u.uA.value = [.95, .95, .8][i]; u.uCol.value.copy(light); u.uCarOn.value = carH ? 1 : 0; if (carH) u.uCarInv.value.copy(_ci); u.uROn.value = roof ? 1 : 0; if (roof) { u.uRP.value.copy(roof.p); u.uRD.value.set(Math.cos(roof.h), Math.sin(roof.h)); u.uRS.value.set(160, 14, 7); } u.uV.value.copy(MB.d).multiplyScalar(1 / MB.sh).clampLength(0, 130); u.uW.value.set(.8 + k * 2.2, 0, .5 + k);
    o.geometry.instanceCount = Math.round(o.userData.n * (.25 + .75 * k) * Math.min(1, .4 + .6 * QL().lod)); if (i < 2 || !far) u.uC.value.copy(camera.position); else u.uC.value.set(tgt.x, tgt.y + 50, tgt.z); u.uSz.value = [.013, .03, far ? .3 : .1][i]; }); }
// ---------- the window glass from inside: droplets that sit, droplets the wind drives back along the pane, a breath of fog in the lower corners ----------
// Each droplet is a small lens: it shows the scene behind it upside down. The glass itself is the faint tint it always was
let GLM = null; const GLU = { uAmt: { value: 0 }, uFog: { value: 0 }, uRun: { value: 0 }, uDn: { value: 0 }, uV: { value: 0 }, uRain: { value: 0 }, tBg: { value: null }, uBg: { value: 0 }, uRes: { value: new THREE.Vector2(1, 1) }, uL: { value: new THREE.Color(1, 1, 1) } };
function glassMat() { return GLM || (GLM = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: GLU, vertexShader: 'varying vec3 vP; varying vec2 vU; void main() { vU = uv; vec4 w = modelMatrix * vec4(position, 1.); vP = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }',
  fragmentShader: `uniform float uAmt, uFog, uRun, uDn, uV, uBg, uRain; uniform sampler2D tBg; uniform vec2 uRes; uniform vec3 uL; varying vec3 vP; varying vec2 vU;
    float h1(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); } vec2 h2(vec2 p) { float n = h1(p); return vec2(n, h1(p + n + 3.1)); }
    // one layer of still droplets: slope of the surface (xy) and how much of the point is covered (z)
    vec3 beads(vec2 p, float c, float den, float r0, float r1) { vec2 g = p / c, i = floor(g), f = fract(g) - .5, r = h2(i), o = (r - .5) * .5; float k = h1(i + 17.); if (k > den) return vec3(0.); float R = mix(r0, r1, r.x * r.x) / c; vec2 d = (f - o) / R; d.x *= 1. + .25 * sin(k * 90.); d.y *= .92; float q = length(d); return q > 1. ? vec3(0.) : vec3(d * (.35 + .65 * q * q), smoothstep(1., .82, q)); }
    // droplets on the move: heads with a thinning wet trail, blown back at speed, running down when the train is slow
    vec3 runs(vec2 p, float rowH, float len, float sp, float den) { float row = floor(p.y / rowH), rr = h1(vec2(row, 7.)); vec2 q = vec2(p.x / len + uRun * sp * (.6 + .8 * rr) / len + rr * 13., 0.); float id = floor(q.x), fx = fract(q.x), k = h1(vec2(id, row)); if (k > den) return vec3(0.);
      float cy = (row + .5 + .28 * sin(id * 3. + fx * 5. + rr * 20.)) * rowH, dy = (p.y - cy), R = rowH * (.1 + .12 * k), x = fx * len, xh = .012; if (x < xh) { vec2 d = vec2((x - R * 1.2) / (R * 1.25), dy / R); float l = length(d); return l > 1. ? vec3(0.) : vec3(d * (.35 + .65 * l * l), smoothstep(1., .8, l)); }
      float w = R * .55 * (1. - fx) ; float t = abs(dy) / max(w, 1e-5), br = step(.35, h1(vec2(floor(x / .006), row + id * 7.))); return t > 1. ? vec3(0.) : vec3(0., dy / max(w, 1e-5) * .7, (1. - t * t) * .75 * br * (1. - fx)); }
    void main() { vec3 col = vec3(.35, .47, .57); float al = .1;
      if (uAmt > .01) { vec2 p = vP.xy; p.y += uDn * .02; vec3 b = beads(p, .034, .30 * uAmt, .0018, .0052); vec3 c = beads(p + 3.7, .013, .34 * uAmt, .0007, .0018); if (c.z > b.z) b = c; c = beads(p * 1.0 + 9.1, .0062, .22 * uAmt, .0004, .0009); c.z *= .7; if (c.z > b.z) b = c;
        c = runs(vP.xy, .043, .62, 1., (.16 + .2 * uRain) * uAmt * uV); if (c.z > b.z) b = c; c = runs(vP.xy + 5.3, .027, .37, .7, .14 * uAmt * uV); if (c.z > b.z) b = c;
        if (b.z > .02) { vec2 n = b.xy; vec3 g = mix(uL * .42, uL * 1.05, smoothstep(.75, -.85, n.y)); if (uBg > .5) { vec2 q = gl_FragCoord.xy / uRes - n * vec2(.2, .17); g = mix(texture2D(tBg, clamp(q, .003, .997)).rgb, g, .22); } float e = dot(n, n); g *= 1. - .5 * smoothstep(.35, 1., e); g += uL * .8 * smoothstep(.2, 0., length(n - vec2(-.25, .5))); col = g; al = max(al, b.z * .9); } }
      if (uFog > .01) { vec2 e = min(vU, 1. - vU); float n = h1(floor(vP.xy * 900.)) * .1, f = exp(-vU.y * 5.5) * .75 + exp(-e.x * 16.) * exp(-vU.y * 2.2) * .5 + exp(-(1. - vU.y) * 22.) * .18; f = clamp(f * uFog * (.94 + n), 0., .5) * (1. - step(.3, al)); col = mix(col, uL * .82, f / max(f + al, .001)); al = al + f * (1. - al); }
      gl_FragColor = vec4(col, al);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }` })); }
function glassFrame(dt, on, snowing, raining, W, kmh, light, snap) { const w = raining ? .45 + .55 * Math.min(1, Math.sqrt(((W && W.precipitation) || .5) / 4)) : snowing ? .72 : W && W.precipitation > 0 ? .5 : 0, u = GLU; u.uAmt.value = snap ? w * .9 : u.uAmt.value + (w - u.uAmt.value) * ez(dt, w > u.uAmt.value ? .12 : .035); if (!on) return; const v = Math.min(1, Math.max(0, kmh - 25) / 110), rt = Math.min(1, Math.abs(SK.rate ? SK.rate() : 1));
  u.uV.value = v; u.uRun.value = (u.uRun.value + dt * rt * v * (.12 + kmh * .0022)) % 1e3; u.uDn.value += dt * 0; u.uRain.value = raining ? 1 : 0; const T = SK.seaAt(origin.lat, origin.lon).t, fg = Math.max(0, Math.min(1, (9 - T) / 10)) * (snowing || raining ? 1 : .55); u.uFog.value += (fg - u.uFog.value) * (snap ? 1 : ez(dt, .3)); u.uL.value.copy(light); const bg = MB.ok && MB.rt && (MB.cs || followSt) && QL().lod > .55; u.uBg.value = bg ? 1 : 0; if (bg) u.tBg.value = MB.rt.texture; renderer.getDrawingBufferSize(u.uRes.value); }
// is this spot under a station roof (a canopy over the platform, a train hall)? Looked at again only when the camera has moved a few metres
const RF = { x: 1e9, z: 1e9, on: false }; function roofAt(x, z) { if (Math.hypot(x - RF.x, z - RF.z) < 2.5) return RF.on; RF.x = x; RF.z = z; const [la, lo] = fromW(x, z);
  RF.on = [[0, 0], [4, 0], [-4, 0], [0, 4], [0, -4]].some(([a, b]) => [...DRESSES].some(f => f.g.parent && f.under(x + a, z + b))) || ROOFS.some(f => inPolyLL(la, lo, f.r)); return RF.on; }
// ---------- the cab windscreen in rain: drops strike the glass and at speed are blown up over it, trailing a thin wet line; standing still they
// sit and creep down. The wipers clear what their blades have swept since a drop landed. Glass coordinates: a, degrees round the cab shell (90 ahead),
// z, from the top edge (-0.08) down to the nose (-1.74), as cab.js builds the windscreen; the blade paths follow cabgear.js
let WSM = null; const WS = { ph0: null }, WSU = { uT: { value: 0 }, uOff: { value: 0 }, uAmt: { value: 0 }, uMist: { value: 0 }, uV: { value: 0 }, uK: { value: 0 }, uP: { value: 0 }, uPT: { value: -1e4 }, uL: { value: new THREE.Color(1, 1, 1) }, uTint: { value: new THREE.Color(0x8899aa) } };
function wsMat() { return WSM || (WSM = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: WSU, vertexShader: 'varying vec2 vU; void main() { vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
  fragmentShader: `uniform float uT, uOff, uAmt, uMist, uV, uK, uP, uPT; uniform vec3 uL, uTint; varying vec2 vU;
    float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f *= f * (3. - 2. * f); return mix(mix(fract(sin(dot(i, vec2(12.99, 78.23))) * 4375.5), fract(sin(dot(i + vec2(1., 0.), vec2(12.99, 78.23))) * 4375.5), f.x), mix(fract(sin(dot(i + vec2(0., 1.), vec2(12.99, 78.23))) * 4375.5), fract(sin(dot(i + vec2(1.), vec2(12.99, 78.23))) * 4375.5), f.x), f.y); }
    float h1(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); } vec2 h2(vec2 p) { float n = h1(p); return vec2(n, h1(p + n + 3.1)); }
    // the clock time the blade last passed blade position wd (0 parked .. 1 the far end); the wiper goes w = (1 - cos 2 pi ph) / 2, 1.7 s a round
    float lastPass(float wd) { if (wd < 0. || wd > 1.) return -1e4; float ph1 = acos(clamp(1. - 2. * wd, -1., 1.)) / 6.28318, ph2 = 1. - ph1, n = floor(uP), f = uP - n, L = f >= ph2 ? n + ph2 : f >= ph1 ? n + ph1 : n - 1. + ph2; return L < 0. ? -1e4 : uPT - (uP - L) * 1.7; }
    float wiped(float a, float z) { if (uK < .5) return -1e4;
      if (uK < 1.5) return z < -1.7 || z > -1.02 ? -1e4 : lastPass(((a - 90.) / 27. + 1.) / 2.); // one blade standing upright, carried across
      float best = -1e4; for (int i = 0; i < 2; i++) { float S = i == 0 ? -1. : 1., o = uK < 2.5 ? 90. + S * 31. : 90. + S * 3., d = uK < 2.5 ? -S : S; vec2 v = vec2((a - o) * .0165 * d, (z + 1.672) / .8); float r = length(v), th = atan(v.y, v.x), r1 = uK < 2.5 ? .5 + .28 * sin(th) : .5 + .2 * sin(th);
        if (r > .08 && r < r1 + .02 && th > .05 && th < 1.45) best = max(best, lastPass((th - .07) / 1.36)); } return best; }
    // one layer of drops riding the air over the glass: cell size c (m), how far up the flow has carried them, how many
    vec4 drops(vec2 G, float a, float z, float c, float fl, float den, float seed) { vec2 q = vec2(G.x, G.y - uOff * fl) / c, id = floor(q), f = fract(q) - .5; vec2 r = h2(id + seed); float P = 1.1 + 2.6 * r.x, ph = uT / P + r.y, cy = floor(ph), age = fract(ph) * P;
      if (h1(id + cy * 1.37 + seed) > den) return vec4(0.); vec2 o = (h2(id + cy + seed * 3.) - .5) * vec2(.5, .3); float R = mix(.0022, .0055, r.y * r.y) / c; vec2 d = (f - o) / R; d.x *= 1. + .3 * sin(r.x * 70.);
      float tr = min(1. + uV * 6., max(1., (.46 + o.y) / R - .3)); if (d.y < 0.) d.y /= tr; // the wet line left behind as it is blown up the glass, kept inside its cell
      float l = length(d); if (l > 1.) return vec4(0.); if (wiped(a, z) > uT - age) return vec4(0.);
      float cov = smoothstep(1., .78, l) * smoothstep(0., .05, age) * (d.y < 0. && tr > 1.2 ? mix(1., .45, uV) * (1. + d.y * .85) : 1.); return vec4(d * (.35 + .65 * l * l), cov, 0.); }
    void main() { float a = 5. + vU.x * 170., z = -.08 - 1.66 * vU.y; vec2 G = vec2((a - 90.) * .0165, z + 1.74); vec3 col = uTint; float al = .07;
      if (uAmt > .003) { vec4 b = drops(G, a, z, .05, 1., .36 * uAmt, 1.7), c = drops(G, a, z, .028, .85, .3 * uAmt, 7.3); if (c.z > b.z) b = c; c = drops(G, a, z, .014, .7, .22 * uAmt, 13.1); c.z *= .75; if (c.z > b.z) b = c;
        if (b.z > .02) { vec2 n = b.xy; vec3 g = mix(uL * .38, uL * 1.05, smoothstep(.75, -.85, n.y)); g *= 1. - .45 * smoothstep(.35, 1., dot(n, n)); g += uL * .7 * smoothstep(.22, 0., length(n - vec2(-.25, .5))); col = g; al = max(al, b.z * .85); } }
      if (uMist > .003) { float n = vn(G * 5.) * .6 + vn(G * 17.) * .28 + vn(G * 60.) * .12, e = max(vU.y * vU.y, max(smoothstep(.55, 1., abs(vU.x - .5) * 2.) * .8, .0)), k = .55 * n + .45 * e, m = smoothstep(1. - uMist * 1.28, 1.42 - uMist * 1.28, k) * (.80 + .12 * vn(G * 240.)); col = mix(col, uL * .80, m / max(m + al * (1. - m), .001)); al = m + al * (1. - m); } // breath on the inside: from the lower edge and the corners inwards, in uneven patches
      gl_FragColor = vec4(col, al);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }` })); }
// the windscreen of the cab you sit in: its glass gets the rain material (found once per cab: the faint see-through sheet cab.js lays over the frames)
function wsGlass() { if (!CAB || !CAB.G) return null; if (CAB.wsG) return CAB.wsG; let gl = null; CAB.G.traverse(o => { if (!gl && o.isMesh && o.renderOrder === 2 && o.material && o.material.isMeshBasicMaterial && o.material.transparent && Math.abs(o.material.opacity - .07) < 1e-3) gl = o; });
  if (gl) { WSU.uTint.value.copy(gl.material.color); gl.material = wsMat(); } return CAB.wsG = gl || false; }
// mm: rain (snow counts a little: flakes melt on the warm glass); kmh: the train's speed; light: daylight colour
function wsFrame(dt, mm, kmh, light, snap, rear, tun) { if (!wsGlass()) return; const u = WSU, rt = Math.min(1, Math.abs(SK.rate ? SK.rate() : 1)), k = mm > 0 ? Math.min(1, Math.sqrt(mm / 6) + .12) * (rear ? .3 : .45 + .55 * Math.min(1, kmh / 150)) : 0;
  u.uAmt.value = snap ? k : u.uAmt.value + (k - u.uAmt.value) * ez(dt, k > u.uAmt.value ? .3 : tun ? .9 : .04); const vUp = kmh < 30 || rear ? -.012 : .03 + (kmh - 30) * .004;
  u.uT.value += dt * rt; u.uOff.value = (u.uOff.value + dt * rt * vUp) % 1e4; u.uV.value = rear ? 0 : Math.min(1, Math.max(0, (kmh - 30) / 200)); u.uL.value.copy(light);
  const G = CAB.gear; u.uK.value = !G ? 0 : G.kind === 'one' ? 1 : G.kind === 'ends' ? 2 : 3; if (G) { const ph = G.ph || 0, d = WS.ph0 == null ? 0 : ph - WS.ph0; WS.ph0 = ph; if (d !== 0) { u.uP.value += d < -.5 ? d + 1 : d; u.uPT.value = u.uT.value; } } }
// ---------- loose snow whirled up by a train on lines where snow lies beside the rails ----------
let DUST = null; function makeDust() { const n = 150, g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); const O = new Float32Array(n * 4); for (let i = 0; i < n * 4; i++) O[i] = Math.random(); g.setAttribute('o', new THREE.InstancedBufferAttribute(O, 4)); g.instanceCount = n;
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor, uniforms: { uD: { value: 0 }, uT: { value: 0 }, uLen: { value: 100 }, uA: { value: 0 }, uP: { value: new THREE.Vector3() }, uDir: { value: new THREE.Vector3(1, 0, 0) }, uCol: { value: new THREE.Color(1, 1, 1) }, uDet: { value: DET_T } },
    vertexShader: `uniform float uD, uT, uLen, uA; uniform vec3 uP, uDir; attribute vec4 o; varying vec2 vQ; varying float vA, vR; void main() { const float TR = 130.; float tot = uLen + TR, x = fract(o.x - uD / tot * (.75 + .25 * o.w)) * tot - 0.; x = tot - x; float b = max(0., x - uLen) / TR, a = min(1., x / 25.);
        float sz = mix(.7, 1.1, o.z) + b * 4.5, y = .15 + o.z * .7 + b * 3.4 * o.y, w = (o.y < .5 ? -1. : 1.) * mix(1.75, 2.1, o.w) * (1. - b) + (o.w - .5) * 7. * b; vec3 sd = vec3(-uDir.z, 0., uDir.x), p = uP - uDir * x + sd * w + vec3(0., y, 0.);
        vA = uA * a * (1. - b) * (1. - b) * mix(.5, 1., smoothstep(0., .08, b)); vQ = position.xy; vR = o.w * 7.; vec4 mv = viewMatrix * vec4(p, 1.); vA *= smoothstep(2., 9., -mv.z); mv.xy += position.xy * sz * vec2(1.7, 1.); gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `uniform vec3 uCol; uniform sampler2D uDet; varying vec2 vQ; varying float vA, vR; void main() { float r = dot(vQ, vQ); if (r > 1.) discard; float n = texture2D(uDet, vQ * .13 + vR).r; float a = vA * (1. - r) * (1. - r) * smoothstep(.25, .8, n); if (a < .004) discard; gl_FragColor = vec4(uCol, a); }` });
  DUST = new THREE.Mesh(g, m); DUST.frustumCulled = false; DUST.renderOrder = 6; DUST.visible = false; scene.add(DUST); }
function dustFrame(cs, p, dt, light) { if (!DUST) return; const v = p && !followSt ? p.kmh || 0 : 0, dp = WXU.uDep.value, k = cs && cs.head && cs.len && !cs.tun && v > 70 && dp > .05 && WXU.uTrk.value ? Math.min(1, (v - 70) / 130) * Math.min(1, dp / .25) : 0; DUST.visible = k > .02 && !(cabOn && camState.mode === 5); if (!DUST.visible) return; const u = DUST.material.uniforms;
  u.uD.value = (u.uD.value + v / 3.6 * dt * (SK.rate ? SK.rate() : 1)) % 1e6; u.uLen.value = cs.len; u.uA.value = .34 * k; u.uP.value.set(...cs.head); u.uDir.value.set(Math.cos(cs.heading), 0, Math.sin(cs.heading)); u.uCol.value.copy(light); }
// ---------- the sky: one big dome, pale at the horizon where the haze is, deeper overhead; even grey under cloud ----------
let SKYD = null; function makeSky() { const m = new THREE.ShaderMaterial({ depthWrite: false, depthTest: false, side: THREE.BackSide, uniforms: { uTop: { value: new THREE.Color() }, uHor: { value: new THREE.Color() }, uGlow: { value: new THREE.Color(0, 0, 0) }, uSun: { value: new THREE.Vector3(0, 1, 0) }, uCl: { value: 0 }, uDet: { value: DET_T }, uT: { value: 0 } },
    vertexShader: 'varying vec3 vD; void main() { vD = position; vec4 p = projectionMatrix * vec4(mat3(viewMatrix) * position, 1.); gl_Position = p.xyww; }',
    fragmentShader: `uniform vec3 uTop, uHor, uGlow, uSun; uniform float uCl, uT; uniform sampler2D uDet; varying vec3 vD;
      void main() { vec3 d = normalize(vD); float h = max(d.y, 0.); vec3 c = mix(uHor, uTop, 1. - exp(-h * 3.6)); float s = max(dot(d, uSun), 0.); c += uGlow * (pow(s, 6.) * .5 + pow(s, 40.) * .8) * exp(-h * 2.);
        if (uCl > .02) { vec2 q = d.xz / (h + .16) * .055; float n = texture2D(uDet, q + uT).r * .6 + texture2D(uDet, q * 2.7 - uT).r * .4; c *= 1. + (n - .5) * .22 * uCl * smoothstep(.0, .25, h); }
        gl_FragColor = vec4(c, 1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }` });
  aheadSky(m, renderer.capabilities.isWebGL2); SKYD = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 16), m); SKYD.frustumCulled = false; SKYD.renderOrder = -100; farScene.add(SKYD); }
const _ci = new THREE.Matrix4(), _sd = new THREE.Vector3(), _rc = new THREE.Color(), _rp = new THREE.Vector3();
// the sun in the sky: a bright disc with a wide glow, where the sunlight really comes from
let SUNSP = null;
function makeSun() { const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'), gr = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(.1, 'rgba(255,255,248,1)'); gr.addColorStop(.135, 'rgba(255,246,214,.75)'); gr.addColorStop(.2, 'rgba(255,236,190,.38)'); gr.addColorStop(.45, 'rgba(255,224,170,.12)'); gr.addColorStop(1, 'rgba(255,214,160,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  SUNSP = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, transparent: true, depthWrite: false, fog: false, toneMapped: false, blending: THREE.AdditiveBlending })); SUNSP.renderOrder = 10; SUNSP.visible = false; farScene.add(SUNSP); }
// direction to the sun (x east, y up, z south), same date and solar time as the map's sun altitude
function sunDir(lat, lon) { const dec = SKSEA.dec(SK.ds()),
    H = ((SK.simSec() / 3600 + (lon - 135) / 15) - 12) * 15 * R2, la = lat * R2;
  return _sd.set(-Math.cos(dec) * Math.sin(H), Math.sin(la) * Math.sin(dec) + Math.cos(la) * Math.cos(dec) * Math.cos(H), -(Math.cos(la) * Math.sin(dec) - Math.sin(la) * Math.cos(dec) * Math.cos(H))).normalize(); }
async function weather(lat, lon) {
  const key = lat.toFixed(1) + ',' + lon.toFixed(1) + SK.ds(); if (key === wxKey && Date.now() - wxAt < 6e5) return; wxKey = key; wxAt = Date.now();
  try { const R = await SK.wxGet(lat, lon); if (key === wxKey) WX = R; } catch (e) { wxAt = Date.now() - 57e4; }
}
// ---------- train placement ----------
function pathMap(tr, kmv, P) { // position on train path (or an empty-run path) -> lat,lon,line,lineKm
  const p = P || tr.path, w = P ? null : p.sw; if (w) { const d = kmv - w.km; if (w.tw ? d < -1e-7 && d >= -w.len : d > 1e-7 && d <= w.len) return swMap(w, Math.abs(d)); } let lo = 0, hi = p.km.length - 1; kmv = Math.max(p.km[0], Math.min(p.km[hi], kmv)); const K = p.km, h0 = p.hint | 0; if (h0 < hi && K[h0] <= kmv && kmv < K[h0 + 1]) { lo = h0; hi = h0 + 1; } while (lo < hi - 1) { const m = (lo + hi) >> 1; if (K[m] <= kmv) lo = m; else hi = m; } p.hint = lo;
  const u = (kmv - p.km[lo]) / ((p.km[hi] - p.km[lo]) || 1), A = p.pts[lo], B = p.pts[hi], la = A[1] + (B[1] - A[1]) * u, lon = A[0] + (B[0] - A[0]) * u;
  const ka = p.lk[lo], kb = p.lk[hi]; let k = null, lkm = 0; if (ka && kb && ka[0] === kb[0]) { k = ka[0]; lkm = ka[1] + (kb[1] - ka[1]) * u; } else if (ka) { k = ka[0]; lkm = ka[1]; }
  return { la, lon, k, lkm, z: p.z ? p.z[lo] + (p.z[hi] - p.z[lo]) * u : null };
}
// the track past the platform where a train turns back (path.sw, Omagari): d km beyond the stop, reached from the way in or, once turned, from the way out
function swMap(w, d) { const ln = SK.RAIL[w.k], lkm = w.la < w.lb === !w.tw ? w.a0 + d : w.b0 - d, K = ln.km; let lo = 0, hi = K.length - 1; while (lo < hi - 1) { const m = (lo + hi) >> 1; if (K[m] <= lkm) lo = m; else hi = m; } const u = (lkm - K[lo]) / ((K[hi] - K[lo]) || 1), A = ln.xy[lo], B = ln.xy[hi]; return { la: A[1] + (B[1] - A[1]) * u, lon: A[0] + (B[0] - A[0]) * u, k: w.k, lkm, z: null }; }
const JOINS = new WeakMap(); // the places along a path where it goes over to another line; joinNear: the one within 80 m
function joinNear(tr, km) { let L = JOINS.get(tr.path); if (!L) { L = []; const { lk, km: K } = tr.path; for (let i = 1; i < lk.length; i++) if (lk[i] && lk[i - 1] && lk[i][0] !== lk[i - 1][0]) L.push((K[i] + K[i - 1]) / 2); JOINS.set(tr.path, L); } for (const q of L) if (Math.abs(km - q) < .08) return q; return null; }
const STOPS = new WeakMap();
function stopsOf(tr) { let f = STOPS.get(tr); if (!f) { const set = new Set(tr.st.filter(x => x[1] != null || x[2] != null).map(x => x[0])); f = n => set.has(n); STOPS.set(tr, f); } return f; }
function placeConsist(cs, tr, p, offsetKm) {
  // a train that stands still (at a platform, parked in a depot) keeps its place: worked out again twice a second, in case the ground under it has just loaded
  const now = performance.now(), at = P0 => P0 ? p.dk : p.km, pk = p.dead ? p.path : null, dk0 = at(pk); if (cs.pl && !cs.crId && cs.pl.km === dk0 && cs.pl.P === pk && cs.pl.org === origin && cs.pl.off === offsetKm && cs.pl.rv === !!p.rv && now - cs.pl.t < 500) return cs.inTun;
  // another train far away is moved on once it would show: a third of a dot on the screen (DW: detail.js), or a third of a second
  if (cs.pl && cs.head && !cs.crId && !cs.near && !tr.rogue && DW.on && !DRYON && cs.pl.P === pk && cs.pl.org === origin && cs.pl.off === offsetKm && cs.pl.rv === !!p.rv && now - cs.pl.t < 330) { const h = cs.head, d = Math.max(1, Math.hypot(h[0] - DW.eye.x, h[1] - DW.eye.y, h[2] - DW.eye.z) - cs.n * CL); if (Math.abs(dk0 - cs.pl.km) * 1000 / d * DW.k < .15) return cs.inTun; }
  const rv = !p.dead && !!p.rv, W = p.dead ? null : tr.path.sw; if (W) W.tw = p.tw != null ? p.tw : p.km > W.km; cs.rv = rv; // rv: the set runs with its rear end leading (Omagari - Akita)
  cs.pl = { km: dk0, P: pk, org: origin, off: offsetKm, rv: !!p.rv, t: now }; let inTunnel = false;
  const P = p.dead ? p.path : null, PK = (P || tr.path).km, endKm = PK[PK.length - 1], len = cs.n * CL / 1000, head = Math.max(PK[0] + .003 + len, Math.min(endKm - .003, (P ? p.dk : p.km) + len / 2)) - (P ? 0 : offsetKm); // the path runs on past the first and last stop, so the train stands centred on the platform
  // The train is a chain: the points between the cars lie on the track and each car hangs between two of them, so the ends of two
  // cars always meet, whatever the track does (a car turned about its own middle left its end up to 2 m beside the next one).
  const jk = d => rv ? head - len + d * CL / 1000 : head - d * CL / 1000; // where the point d cars from the set's own front end is on the path
  const J = [], zOf = m => m.z != null ? m.z : m.k ? trackZ(m.k, m.lkm).z : groundAt(m.la, m.lon) + 1, zT = tr.latAs || tr, stp = stopsOf(zT);
  for (let i = 0; i <= cs.n; i++) { const m = pathMap(tr, jk(i), P); J.push({ m, w: toW(m.la, m.lon), y: zOf(m), x: 0, z: 0 }); }
  // (with the rear end leading, 'fwd' still means toward the set's own front end)
  const fwdAt = i => { for (const [a, b] of [[i, i + 1], [i - 1, i], [i - 1, i + 1]]) { const p1 = J[a] && J[a].m, p2 = J[b] && J[b].m; if (p1 && p2 && p1.k && p1.k === p2.k && p1.lkm !== p2.lkm) return p1.lkm > p2.lkm; } return cs.down !== false; };
  const latOf = (m, fwd) => m.k ? lateral(m.k, m.lkm, tr.mirror ? fwd : !fwd, stp, zT) : 2.3; // a head-on runaway runs the other way along a reversed path: its left is the target's right, so flip the offset to keep it on the target's own track
  for (let i = 0; i <= cs.n; i++) { const q = J[i], a = J[Math.max(0, i - 1)].w, b = J[Math.min(cs.n, i + 1)].w, hx = a[0] - b[0], hz = a[1] - b[1], hl = Math.hypot(hx, hz) || 1; let lat = 0;
    if (!P) { const km = jk(i), fwd = fwdAt(i), jn = joinNear(tr, km); lat = latOf(q.m, fwd);
      if (jn != null) { const u = Math.max(0, Math.min(1, (km - jn) / .16 + .5)), dir = kk => { const p1 = pathMap(tr, kk + .004), p2 = pathMap(tr, kk - .004); return latOf(p1, p1.k === p2.k ? p1.lkm >= p2.lkm : fwd); }, l0 = dir(jn - .08), l1 = dir(jn + .08); lat = l0 + (l1 - l0) * u * u * (3 - 2 * u); } // where two lines meet with different track spacing, move over gradually
      lat *= tr.mirror ? -1 : 1; }
    q.lat = lat; q.x = q.w[0] + hz / hl * lat; q.z = q.w[1] - hx / hl * lat; }
  // as on real bogies, half of the bow of a curve lies inside the track at the middle of the car and half outside it at the ends
  const bow = J.map((q, i) => { const k = Math.max(1, Math.min(cs.n - 1, i)), a = J[k - 1], b = J[k + 1], c = J[k]; if (!a || !b) return [0, 0]; const x = -(a.x + b.x - 2 * c.x) / 16, z = -(a.z + b.z - 2 * c.z) / 16, l = Math.hypot(x, z), f = l > .3 ? .3 / l : 1; return [x * f, z * f]; }); J.forEach((q, i) => { q.x += bow[i][0]; q.z += bow[i][1]; });
  let yaw = null; for (let i = 0; i < cs.n; i++) { const a = J[i], b = J[i + 1], m = pathMap(tr, jk(i + .5), P), tz = m.z != null ? { z: m.z, t: 0 } : m.k ? trackZ(m.k, m.lkm) : { z: groundAt(m.la, m.lon) + 1, t: 0 }, dx = a.x - b.x, dz = a.z - b.z, L = Math.hypot(dx, dz); if (L > 1 || yaw == null) yaw = Math.atan2(dz, dx);
    const h = cs.list[i].holder, y = (a.y + b.y) / 2, tun = tz.t === 2 && groundAt(m.la, m.lon) > tz.z + 3; cs.list[i].tun = tun;
    h.position.set((a.x + b.x) / 2, y + .34, (a.z + b.z) / 2); h.rotation.set(0, -yaw, Math.atan2(a.y - b.y, Math.max(L, CL / 2)), 'YZX'); h.updateMatrix(); h.matrixWorld.copy(h.matrix);
    if (i === 0) { if (m.k) { cs.line = m.k; cs.down = fwdAt(0) !== rv; } cs.lat0 = (a.lat + b.lat) / 2; cs.hk = head; cs.tk = head - len; cs.yaw0 = yaw; } // down: which way the set faces, so the car numbers stay on their cars
    if (i === (rv ? cs.n - 1 : 0)) { inTunnel = tun; cs.head = [h.position.x, y, h.position.z]; cs.heading = rv ? yaw + Math.PI : yaw; } }
  if (cs.links) { const L2 = (CL - .5) / 2; for (let i = 0; i < cs.links.length; i++) { const A = cs.list[i].holder, B = cs.list[i + 1].holder; _la.set(-L2, 0, 0).applyMatrix4(A.matrix); _lb.set(L2, 0, 0).applyMatrix4(B.matrix);
      const lk = cs.links[i]; lk.position.copy(_la).add(_lb).multiplyScalar(.5); lk.quaternion.copy(A.quaternion).slerp(B.quaternion, .5); _la.sub(_lb); lk.position.y -= 0; lk.scale.set(_la.length() + .1, 1, 1); lk.updateMatrix(); lk.matrixWorld.copy(lk.matrix); } }
  return cs.inTun = inTunnel;
}
// ---------- tunnel interior: a lined tube built around the followed train while riding in the cab ----------
const TUN = { grp: null, k0: 0, k1: 0, tr: null, org: null, runs: [] };
const TUNMAT = new THREE.ShaderMaterial({
  uniforms: { hlP: { value: new THREE.Vector3() }, hlD: { value: new THREE.Vector3(1, 0, 0) }, hlC: { value: new THREE.Color(1, 1, 1) }, uDay: { value: 1 }, uFog: { value: .0028 }, uTC: { value: 2.3 }, uRr: { value: 4.85 }, uLH: { value: 1.75 }, uPE: { value: -3.62 }, uBed: { value: 1 }, uTk: TKU.uTk, uTs: TKU.uTs, uRun: TKU.uRun, uPx: TKU.uPx },
  vertexColors: true, side: THREE.DoubleSide,
  vertexShader: `attribute vec4 aux; varying vec3 vC; varying vec4 vA; varying vec3 vW;
    #ifdef TK
    attribute vec4 rl; uniform float uPx; varying vec3 vR; // rl: the rail's way across times the distance from its middle, that distance, metres along
    #endif
    void main(){ vC = color; vA = aux; vec4 w = modelMatrix * vec4(position, 1.0);
    #ifdef TK
      float wd = color.r < 0.0 ? max(1.0, distance(w.xyz, cameraPosition) * uPx * 0.55 / 0.0325) : 1.0; w.xz += rl.xy * (wd - 1.0); vR = vec3(rl.z, rl.w, 1.0 / wd);
    #endif
      vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
  fragmentShader: `uniform vec3 hlP, hlD, hlC; uniform float uDay, uFog, uTC, uRr, uLH, uPE; varying vec3 vC; varying vec4 vA; varying vec3 vW;
    #ifdef TK
    uniform mediump sampler2DArray uTk, uTs; uniform float uBed, uRun; varying vec3 vR;
    #endif
    float hs(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
    float ns(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hs(i), hs(i + vec2(1, 0)), f.x), mix(hs(i + vec2(0, 1)), hs(i + vec2(1, 1)), f.x), f.y); }
    void main(){
      float s = vA.x, h = vA.y, x = vA.z, pd = vA.w;
      // fine detail fades with distance, so the 0.6 m and 1 m patterns below shimmer neither far ahead nor in the motion blur
      float hf = 1.0 - smoothstep(18.0, 55.0, length(vW - cameraPosition));
      vec3 alb = vC * (0.78 + 0.22 * ns(vec2(s * 0.4, h * 1.7 + x * 0.9)) + 0.12 * ns(vec2(s * 3.1, h * 6.0)));
      if (h > 0.44) // sprayed concrete as in the Seikan tunnel: big pale and dark blotches, and streaks where water ran down the lining
        alb *= (0.55 + 0.6 * ns(vec2(s * 0.09, h * 0.33 + x * 0.21))) * (0.62 + 0.55 * ns(vec2(s * 0.42 + 7.0, h * 0.9 + x * 0.5))) * (0.88 + 0.2 * ns(vec2(s * 2.3, h * 0.12)) * hf);
      if (h > 0.44) { // cables and pipes clipped along both walls and the crown, held every 1.5 m
        float cb = 0.0, cl = x < 0.0 ? 1.4 : 0.0; // on the left the cables run above the lamp row
        for (int k = 0; k < 5; k++) { float hb = k == 0 ? 1.05 + cl : k == 1 ? 1.25 + cl : k == 2 ? 1.45 + cl : k == 3 ? 4.3 : 6.4; cb = max(cb, 1.0 - smoothstep(0.015, 0.035, abs(h - hb))); }
        float clip = (1.0 - smoothstep(0.04, 0.08, abs(fract(s / 1.5) - 0.5) * 1.5)) * step(abs(h - 1.25 - cl), 0.3) * hf;
        alb *= 1.0 - 0.6 * max(cb, clip); }
      if (h > 0.44) { // concrete lining cast in 10.5 m spans: each span its own shade, a dark ring joint between spans and a pale formwork lip beside it
        float sp = floor(s / 10.5), j = (0.5 - abs(fract(s / 10.5) - 0.5)) * 10.5;
        alb *= 0.84 + 0.3 * hs(vec2(sp, 3.7));
        alb *= mix(0.22, 1.0, smoothstep(0.05, 0.16, j)) * (1.0 + 0.18 * (smoothstep(0.16, 0.22, j) - smoothstep(0.32, 0.5, j)));
        if (h > 0.55 && h < 1.6) alb *= 0.8 + 0.2 * ns(vec2(s * 0.8, 3.0)); } // damp band above the walkway
      if (abs(h - 1.0) < 0.012 && x > uPE - 0.18 && x < uPE - 0.03) alb = mix(alb, vec3(0.8, 0.74, 0.52), 0.6); // pale edge line along the platform
      if (abs(h - 0.45) < 0.012 && abs(x) < uRr - 0.02) { float d = 0.5 - abs(fract(s) - 0.5); alb *= mix(1.0, 0.45, (1.0 - smoothstep(0.02, 0.05, d)) * hf); } // cable trough lids, 1 m each
      float own = 0.0;
      #ifdef TK
      if (vC.r < 0.0 || h < 0.2 && h > -0.31 && abs(x) < uTC + 2.3 && vR.x < 5.0) { // the same track as outside (track.js)
        float cx = x - (uTC > 0.5 ? sign(x) * uTC : 0.0), len = uBed < 0.5 ? 4.65116 : 5.0, b = uRun / 0.42, keep = max(1.0 / (1.0 + b * b), 0.5 * smoothstep(5.0, 26.0, length(vW - cameraPosition))); own = 1.0; if (uRun < 0.001) keep = 1.0;
        bool ra = vC.r < 0.0; vec2 q = vec2(ra ? 0.06 : 0.5 + cx / 4.6, vR.y / len); vec3 tx = texture(uTk, vec3(q, uBed)).rgb, st = texture(uTs, vec3(ra ? 0.5 + 0.2 * sign(cx) : q.x, 0.5, uBed)).rgb; alb = mix(st, tx, keep) * 1.05;
        if (ra) { float pt = floor(vC.g * 4.0 + 0.5); alb = mix(st, pt < 0.5 ? mix(vec3(0.10, 0.07, 0.05), vec3(0.62, 0.6, 0.57), clamp((0.0275 - abs(vR.x * -sign(cx) - 0.005)) / max(0.007, fwidth(vR.x)) + 0.5, 0.0, 1.0) * min(1.0, 0.055 / max(0.007, fwidth(vR.x)))) : vec3(0.1, 0.066, 0.046) * (0.7 + 0.35 * tx.r / 0.18 * keep + 0.35 * (1.0 - keep)) * (pt > 1.5 ? 0.7 : 1.0), vR.z); } }
      #else
      if (h > -0.31 && h < 0.17 && abs(x) < uTC + 1.3) { // slab track: 4.93 m slabs with a gap every 5 m, rail fastenings every 0.625 m
        float cx = x - (uTC > 0.5 ? sign(x) * uTC : 0.0), ax = abs(cx);
        if (ax < 1.25) { float g = abs(fract(s / 5.0 + 0.5) - 0.5) * 5.0; alb *= mix(1.0, mix(0.35, 1.0, smoothstep(0.035, 0.07, g)), hf * step(h, -0.04));
          float r = abs(ax - 0.7175), fq = abs(fract(s / 0.625) - 0.5) * 0.625;
          if (h < -0.04 && r < 0.17 && fq < 0.1) alb = mix(alb, vec3(0.16, 0.16, 0.17) + 0.12 * step(r, 0.05), hf * 0.9);
          if (h > 0.14) alb = mix(alb, vec3(0.62, 0.6, 0.58), 0.7); } } // polished rail heads
      #endif
      // lamps: a continuous row along the left wall just above the platform (uLH), one every 5 m, as in the
      // Seikan tunnel, and the same row on the right wall, half a lamp apart from the left. Each lamp throws a bright pool on the wall round it, the row washes
      // its wall evenly, and the light spills across the floor and up the crown, so the whole tube reads as lit, as in the photos
      float pL = mod(s - 1.25 + 2.5, 5.0) - 2.5, pR = mod(s - 3.75 + 2.5, 5.0) - 2.5, wL = 1.0 - smoothstep(-2.8, -2.0, x), wRw = smoothstep(2.0, 2.8, x), vh = exp(-pow(h - 3.2, 2.0) / 0.9), vhL = exp(-pow(h - uLH, 2.0) / 0.9);
      float lamp = exp(-pL * pL / 0.5) * vhL * wL * 2.6 + exp(-pL * pL / 1.4) * exp(-pow(h - uLH, 2.0) / 0.35) * wL * 2.2 + exp(-pL * pL / 3.0) * exp(-pow(h - uLH, 2.0) / 3.0) * wL * 0.7
                 + (exp(-pR * pR / 0.5) * vhL * 2.6 + exp(-pR * pR / 1.4) * exp(-pow(h - uLH, 2.0) / 0.35) * 2.2 + exp(-pR * pR / 3.0) * exp(-pow(h - uLH, 2.0) / 3.0) * 0.7) * wRw
                 + 0.5 * exp(-pow(h - uLH, 2.0) / 14.0) + 0.21 + 0.1 * smoothstep(5.0, 7.0, h);
      vec3 L = vec3(0.03, 0.032, 0.036) + vec3(1.0, 0.95, 0.8) * lamp;
      vec3 d = vW - hlP; float a = dot(d, hlD), r = length(d), c = a / max(r, 0.001);
      L += hlC * smoothstep(0.9, 0.985, c) * clamp(110.0 / (a * a + 140.0), 0.0, 0.9) * step(0.0, a) * (0.25 + 0.75 * (1.0 - smoothstep(0.2, 3.5, h)));
      L += vec3(0.9, 0.95, 1.0) * uDay * exp(-pd / 24.0);
      vec3 col = alb * L;
      float f = 1.0 - exp(-pow(uFog * length(vW - cameraPosition), 2.0)); col = mix(col, vec3(0.004, 0.004, 0.005), f);
      gl_FragColor = vec4(col, 1.0 - own); // 0: the speed blur leaves the track alone, it has its own
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`
});
const LAMPM = new THREE.MeshBasicMaterial({ color: new THREE.Color(2.2, 2.15, 2.0), fog: true }), BRKB = new THREE.BoxGeometry(1, 1, 1), BRKM = new THREE.MeshBasicMaterial({ vertexColors: true, fog: true }), WIREM = new THREE.LineBasicMaterial({ color: 0x15171a, fog: true });
// the next stretch is made in small parts while the train still has 1.7 km of the last one ahead, and takes over when it is complete
// the scene's zero moves along with the train every 3 km: the tunnel goes with it instead of being made anew
function tunnelMove(o, k, x, z) { TUNJ = null; if (TUN.org !== o) return; TUN.org = origin; if (TUN.grp) { TUN.grp.scale.x *= k; TUN.grp.position.x = TUN.grp.position.x * k + x; TUN.grp.position.z += z; TUN.grp.updateMatrix(); TUN.grp.updateMatrixWorld(true); } }
let TUNJ = null; function buildTunnel(tr, kc, lenKm) { TUNJ = null; const g = tunnelParts(tr, kc, lenKm); while (!g.next().done); }
function tunnelStep(tr, kc, lenKm) { if (TUNJ && (TUNJ.tr !== tr || TUNJ.org !== origin)) TUNJ = null; if (!TUNJ) TUNJ = { tr, org: origin, g: tunnelParts(tr, kc, lenKm) }; const t0 = performance.now(); do { const q = TUNJ.g.next(); if (q.done) { TUNJ = null; return; } if (q.value) return; } while (performance.now() - t0 < 1); }
function* tunnelParts(tr, kc, lenKm) { const N = { runs: [] }, UV = [], swap = grp => { if (TUN.grp) { scene.remove(TUN.grp); TUN.grp.traverse(o => o.geometry && o.geometry !== BOXG && o.geometry.dispose()); } for (const f of UV) f(); Object.assign(TUN, N); TUN.grp = grp; if (grp) scene.add(grp); };
  const endKm = tr.path.km[tr.path.km.length - 1], k0 = Math.max(tr.path.km[0], kc - lenKm - 1.2), k1 = Math.min(endKm, kc + 2.2), st = .0025;
  N.k0 = k0; N.k1 = k1; N.kc = kc; N.tr = tr; N.org = origin; let cnt = 0;
  const S = []; for (let km = k0; km <= k1 + 1e-9; km += st) { if (++cnt % 60 === 0) yield; const m = pathMap(tr, km); if (!m.k) { S.push(null); continue; } const tz = trackZ(m.k, m.lkm), [x, z] = toW(m.la, m.lon); S.push({ km, x, z, y: tz.z, t: tz.t, mini: !!SK.RAIL[m.k].mini, bed: bedAt(m.k, Math.round(m.lkm / .025)) }); }
  // line the whole tunnel, portal to portal: the world draws no track inside a tunnel at all, so a stretch left unlined where the
  // hill above is thin (near the mouths, under valleys) showed the train running into an empty tube or straight into the hillside
  for (let i = 0; i < S.length;) { if (!S[i] || S[i].t !== 2) { i++; continue; } let j = i; while (j + 1 < S.length && S[j + 1] && S[j + 1].t === 2) j++; if (j > i) N.runs.push({ a: i, b: j, ka: S[i].km, kb: S[j].km, openA: i > 0, openB: j < S.length - 1 }); i = j + 1; }
  if (!N.runs.length) { swap(null); return; }
  const P = [], C = [], A = [], I = [], RL = [], grp = new THREE.Group(), lamps = [], wires = [], brk = [];
  for (const R of N.runs) {
    const mini = S[R.a].mini, Rr = mini ? 2.95 : 5.3, hc = mini ? 2.2 : 2.55, n = R.b - R.a + 1, tracks = mini ? [0] : [-2.3, 2.3];
    UV.push(() => { TUNMAT.uniforms.uTC.value = mini ? 0 : 2.3; TUNMAT.uniforms.uRr.value = Rr; });
    // sample frames (position, right vector, distance along, distance to the nearest portal)
    const F = []; for (let i = R.a; i <= R.b; i++) { const a = S[Math.max(R.a, i - 1)], b = S[Math.min(R.b, i + 1)], dx = b.x - a.x, dz = b.z - a.z, l = Math.hypot(dx, dz) || 1, s = (S[i].km - R.ka) * 1000;
      F.push({ x: S[i].x, y: S[i].y, z: S[i].z, rx: -dz / l, rz: dx / l, s: S[i].km * 1000, pd: Math.min(R.openA ? s : 1e4, R.openB ? (R.kb - S[i].km) * 1000 : 1e4) }); }
    const s0 = Math.floor(F[0].s / 200) * 200, sA = Math.floor(F[0].s / 42000) * 42000 /* small numbers, or the graphics card rounds them and the joints turn ragged; every pattern below fits a whole number of times */, strip = function* (poly, col, rc) { yield; const c = rc != null ? { r: -1, g: poly.part / 4, b: 0 } : new THREE.Color(col), base = P.length / 3, m = poly.length;
      let u = 0; for (const f of F) { if (++u % 250 === 0) yield; for (const [px, ph] of poly) { P.push(f.x + f.rx * px, f.y + ph, f.z + f.rz * px); C.push(c.r, c.g, c.b); A.push(f.s - sA, ph, px, f.pd); if (M.trk) { const o = rc != null ? px - rc : 0; RL.push(f.rx * o, f.rz * o, poly.side ? 9 : o, f.s - s0); } } }
      for (let i = 0; i < n - 1; i++) { if (i % 400 === 399) yield; for (let j = 0; j < m - 1; j++) { const q = base + i * m + j, w = q + m; I.push(q, w, q + 1, w, w + 1, q + 1); } } };
    // lining: walls rise from the walkways and close in a round crown
    const lin = [[-Rr, .45], [-Rr, hc]]; for (let i = 1; i < 18; i++) { const a = Math.PI - i / 18 * Math.PI; lin.push([Math.cos(a) * Rr, hc + Math.sin(a) * Rr]); } lin.push([Rr, hc], [Rr, .45]);
    yield* strip(lin, 0x8a877f);
    // walkways / cable troughs along both walls, invert floor, slab track and rails
    // the left side is a wide raised platform running the whole tunnel, as in the Seikan photos, its edge just clear of the cars; the
    // right keeps a narrow walkway
    const wkL = mini ? .7 : Rr - 3.62, wk = mini ? .7 : 1.0, lx = -4.1, lh = 1.0; // ledge 1 m up, stepped back past the car sides
    const aside = q => { q.side = 1; return q; }, uLH = mini ? 1.75 : lh + 1.0; UV.push(() => { TUNMAT.uniforms.uPE.value = mini ? -9 : lx; TUNMAT.uniforms.uLH.value = uLH; });
    if (mini) yield* strip(aside([[-Rr, .45], [-Rr + wkL, .45], [-Rr + wkL, -.3]]), 0x84817a);
    else yield* strip(aside([[-Rr, lh], [lx, lh], [lx, .45], [-Rr + wkL, .45], [-Rr + wkL, -.3]]), 0x84817a);
    yield* strip(aside([[Rr - wk, -.3], [Rr - wk, .45], [Rr, .45]]), 0x7d7b75);
    yield* strip([[-Rr + wkL, -.3], [Rr - wk, -.3]], 0x55544f);
    if (M.trk) { const bed = S[(R.a + R.b) >> 1].bed; UV.push(() => { TUNMAT.uniforms.uBed.value = bed; }); for (const c of tracks) { yield* strip((bed ? [[-1.5, -.3], [-1.5, -.114], [-1.17, -.114], [-1.17, .126], [1.17, .126], [1.17, -.114], [1.5, -.114], [1.5, -.3]] : [[-2.3, -.28], [-1.65, .135], [1.65, .135], [2.3, -.28]]).map(([x, y]) => [c + x, y]), 0x6e6d68);
      for (const r of [-.75, .75]) for (const [pt, L] of [[0, [[-.0325, .34], [.0325, .34]]], [1, [[-.0325, .34], [-.0325, .302], [-.009, .29]]], [1, [[.0325, .34], [.0325, .302], [.009, .29]]], [2, [[-.009, .29], [-.009, .192], [-.0725, .174]]], [2, [[.009, .29], [.009, .192], [.0725, .174]]]]) { const q = L.map(([x, y]) => [c + r + x, y]); q.part = pt; yield* strip(q, 0, c + r); } } }
    else for (const c of tracks) { yield* strip([[c - 1.25, -.3], [c - 1.17, -.05], [c + 1.17, -.05], [c + 1.25, -.3]], 0x6e6d68);
      for (const r of [-.7175, .7175]) yield* strip([[c + r - .07, -.05], [c + r - .035, .16], [c + r + .035, .16], [c + r + .07, -.05]], 0x6a625a); }
    if (!R.openA || !R.openB) { // the tube carries on beyond what is built: close it with darkness
      for (const [end, f] of [[R.openA, F[0]], [R.openB, F[n - 1]]]) { if (end) continue; const base = P.length / 3; P.push(f.x, f.y + hc, f.z); C.push(0, 0, 0); A.push(f.s - sA, 50, 0, 1e4); if (M.trk) RL.push(0, 0, 0, 0);
        for (const [px, ph] of lin) { P.push(f.x + f.rx * px, f.y + ph, f.z + f.rz * px); C.push(0, 0, 0); A.push(f.s - sA, 50, 0, 1e4); if (M.trk) RL.push(0, 0, 0, 0); } for (let j = 1; j < lin.length; j++) I.push(base, base + j, base + j + 1); } }
    // lamps every 50 m, alternating walls; contact wire with hangers from the crown
    for (let i = 0; i < n; i++) { const f = F[i]; for (const sd of [-1, 1]) { const P0 = 5, ph = ((f.s + (sd > 0 ? 2.5 : 0)) % P0 + P0) % P0; if (ph < 2.5) lamps.push([f.x + f.rx * sd * (Rr - .08), f.y + uLH, f.z + f.rz * sd * (Rr - .08), Math.atan2(f.rz, f.rx)]); } }
    for (const c of tracks) { const wh0 = mini ? 4.9 : 5.05, whF = i => { const d = F[i].pd; return d < 40 ? wh0 + (6.3 - wh0) * (1 - d / 40) : wh0; }; const zg = i => { const u = (((i % 40) + 40) % 40) / 20; return u < 1 ? -.15 + .3 * u : .45 - .3 * u; }; // stagger moves smoothly between supports 50 m apart
      const top = hc + Math.sqrt(Math.max(0, Rr * Rr - c * c)) - .05, msg = i => Math.min(top - .35, whF(i) + .9);
      yield; for (let i = 0; i < n - 1; i += 2) { const f = F[i], j = Math.min(n - 1, i + 2), g = F[j]; wires.push(f.x + f.rx * (c + zg(i)), f.y + whF(i), f.z + f.rz * (c + zg(i)), g.x + g.rx * (c + zg(j)), g.y + whF(j), g.z + g.rz * (c + zg(j)));
        wires.push(f.x + f.rx * c, f.y + msg(i), f.z + f.rz * c, g.x + g.rx * c, g.y + msg(j), g.z + g.rz * c); // messenger wire
        if (i % 2 === 0) wires.push(f.x + f.rx * (c + zg(i)), f.y + whF(i), f.z + f.rz * (c + zg(i)), f.x + f.rx * c, f.y + msg(i), f.z + f.rz * c); // droppers every 5 m
        if (i % 20 === 0) brk.push([f.x + f.rx * c, f.y, f.z + f.rz * c, Math.atan2(-f.rz, f.rx), top, whF(i), msg(i), zg(i)]); } }
  }
  yield; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); yield; g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setAttribute('aux', new THREE.Float32BufferAttribute(A, 4)); if (RL.length) g.setAttribute('rl', new THREE.Float32BufferAttribute(RL, 4)); g.setIndex(I);
  const mesh = new THREE.Mesh(g, TUNMAT); mesh.frustumCulled = false; grp.add(mesh);
  yield; if (lamps.length) { const im = new THREE.InstancedMesh(BOXG, LAMPM, lamps.length); lamps.forEach((q, i) => { dummy.position.set(q[0], q[1], q[2]); dummy.rotation.set(0, -q[3], 0); dummy.scale.set(.14, .34, 1.2); dummy.updateMatrix(); im.setMatrixAt(i, dummy.matrix); }); im.rotation.set(0, 0, 0); im.frustumCulled = false; grp.add(im); }
  const wg = new THREE.BufferGeometry(); wg.setAttribute('position', new THREE.Float32BufferAttribute(wires, 3)); const wl = new THREE.LineSegments(wg, WIREM); wl.frustumCulled = false; grp.add(wl);
  yield; if (brk.length) { let parts = [], bi = 0; const bgs = []; // one cantilever per support: drop post from the crown, a stack of insulators, the arm out over the wires and its brace
    for (const [x, y, z, a, top, wh, ms, zg] of brk) { const m = new THREE.Matrix4().makeRotationY(a).setPosition(x, y, z), post = top - ms - .25;
      const at = (bx, by, bz, sx, sy, sz, col, rz = 0) => parts.push([BRKB, col, new THREE.Matrix4().compose(new THREE.Vector3(bx, by, bz), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, 0, rz)), new THREE.Vector3(sx, sy, sz)).premultiply(m)]);
      at(0, top - .08, 0, 1.0, .16, .4, 0x232528); // base plate on the crown
      at(0, top - post / 2, 0, .22, post, .22, 0x26282b); // drop post
      at(0, top - .3, 0, 1.3, .1, .1, 0x26282b); // yoke for the insulators
      for (const sx of [-.55, .55]) for (let k = 0; k < 7; k++) at(sx, top - .42 - k * .09, 0, .3, .055, .3, 0x4a3a30); // insulator stacks
      at(0, ms + .02, 0, 2.4, .1, .1, 0x26282b); // arm carrying the messenger
      for (const sx of [-1.1, 1.1]) at(sx, ms - .12, 0, .1, .24, .1, 0x26282b);
      at(zg * .5, (ms + wh) / 2 + .1, 0, .06, ms - wh - .1, .06, 0x2e3033); // dropper bar to the steady arm
      at(zg, wh + .12, 0, .9, .05, .05, 0x3a3c3f, .25); // steady arm holding the contact wire
      at(-.55, ms + .32, 0, .06, .75, .06, 0x2e3033, .7); if (++bi % 2 === 0) { bgs.push(merge(parts)); parts = []; yield; } }
    if (parts.length) bgs.push(merge(parts)); const bg = joinGeo(bgs), bm = new THREE.Mesh(bg, BRKM); bm.frustumCulled = false; grp.add(bm); }
  freeze(grp); grp.updateMatrixWorld(true); if (TUNJ) { const w = warmGpu(grp, scene); while (warming(w)) yield 1; } swap(grp);
}
function joinGeo(L) { const g = new THREE.BufferGeometry(); let off = 0, ni = 0; for (const q of L) ni += q.index.count; const I = new Uint32Array(ni); ni = 0; for (const q of L) { const a = q.index.array; for (let i = 0; i < a.length; i++) I[ni++] = a[i] + off; off += q.attributes.position.count; }
  for (const k of ['position', 'normal', 'color']) { const A = new Float32Array(off * 3); let o = 0; for (const q of L) { A.set(q.attributes[k].array, o); o += q.attributes[k].array.length; } g.setAttribute(k, new THREE.BufferAttribute(A, 3)); } g.setIndex(new THREE.BufferAttribute(I, 1)); return g; }
const BOXG = new THREE.BoxGeometry(1, 1, 1);
// lamp boxes are laid out with their long side along the track: rotate the unit box so z runs along the wall
BOXG.rotateY(Math.PI / 2);
function tunnelAt(km) { for (const R of TUN.runs) if (km >= R.ka && km <= R.kb) return R; return null; }

// ---------- driver's cab: a fixed interior drawn over the world, with live screens ----------
let cabScene = null, cabCam = null, CAB = null;
const LINEMAX = { tokaido: 285, sanyo: 300, kyushu: 260, nishi: 260, tohoku: 320, hokkaido: 260, joetsu: 275, hokuriku: 260, yamagata: 130, akita: 130 };
const SERMAX = { N700S: 300, N700A: 300, N700K: 300, N700KM: 260, '500': 300, '800': 260, E5: 320, H5: 320, E6: 320, E7: 260, E8: 300, E2: 275, E3: 275 };
const ATCSTEP = [0, 30, 70, 110, 120, 160, 170, 210, 230, 255, 270, 275, 285, 300, 320];
function screenTex(w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return { c, g: c.getContext('2d'), t }; }
// ---------- rounded parts shared by the cab and the saloon seats ----------
// a box with every edge rounded (radius r), smooth-shaded; w along x, h along y, d along z, centred
function smoothGeo(g) { const p = g.attributes.position, map = new Map(), P = [], I = []; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), k = Math.round(x * 2e4) + ',' + Math.round(y * 2e4) + ',' + Math.round(z * 2e4);
    let j = map.get(k); if (j == null) { j = P.length / 3; map.set(k, j); P.push(x, y, z); } I.push(j); }
  const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); o.setIndex(I); o.computeVertexNormals(); g.dispose(); return o; }
const RBC = new Map();
function rbox(w, h, d, r, seg = 3) { const ck = [w, h, d, r, seg].map(v => +(+v).toFixed(4)).join('|'); if (RBC.has(ck)) return RBC.get(ck);
  r = Math.max(.002, Math.min(r, w / 2 - .001, h / 2 - .001, d / 2 - .001)); const a = w / 2 - r, b = h / 2 - r, c = .0008, s = new THREE.Shape();
  s.moveTo(-a + c, -b); s.lineTo(a - c, -b); s.absarc(a - c, -b + c, c, -Math.PI / 2, 0); s.lineTo(a, b - c); s.absarc(a - c, b - c, c, 0, Math.PI / 2); s.lineTo(-a + c, b); s.absarc(-a + c, b - c, c, Math.PI / 2, Math.PI); s.lineTo(-a, -b + c); s.absarc(-a + c, -b + c, c, Math.PI, Math.PI * 1.5);
  const g = new THREE.ExtrudeGeometry(s, { depth: Math.max(.0004, d - 2 * r), bevelEnabled: true, bevelThickness: r, bevelSize: r, bevelSegments: seg, curveSegments: 3 }); g.translate(0, 0, -Math.max(.0004, d - 2 * r) / 2);
  const o = smoothGeo(g); o.userData.sh = 1; RBC.set(ck, o); return o; }
// a padded seat back: rounded slab (thickness t along x, height h, width w), its sides wrapping forward a little and its top
// shoulders rounded and narrowed, the way a real Shinkansen seat back is shaped (local origin at the middle of the slab)
const SBC = new Map();
function seatBack(t, h, w, wing = .045) { const ck = [t, h, w, wing].map(v => v.toFixed(3)).join('|'); if (SBC.has(ck)) return SBC.get(ck);
  const g = rbox(t, h, w, Math.min(.06, t * .45), 4).clone(), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { let x = p.getX(i), y = p.getY(i), z = p.getZ(i); const u = Math.min(1, Math.abs(z) / (w / 2)), v = (y + h / 2) / h;
    x += wing * Math.pow(u, 3) * (1 - .4 * v); // side bolsters
    x -= .018 * Math.sin(Math.PI * Math.min(1, v * 1.15)) * (1 - u * u); // lumbar curve: the middle of the back is a little hollow
    if (v > .78) { const k = (v - .78) / .22; z *= 1 - .1 * k * k; } // shoulders draw in toward the top
    p.setXYZ(i, x, y, z); }
  g.computeVertexNormals(); g.userData.sh = 1; SBC.set(ck, g); return g; }

// ---------- seat fabrics and wall finishes drawn on canvases (from photos of each series), mapped by a box projection ----------
// flora: 800 series red Nishijin-style flower fabric; gold: JR Kyushu N700 gold-brown moquette; quilt: Gran Class diamond-quilted leather (tinted by the seat colour);
// moq: plain moquette weave (tinted); check: N700 driver's seat brown-red check; carpetK: JR Kyushu green-car patterned carpet; grain: white woodgrain wall panels (E7 decks)
const FABT = {}, FABM = {}, FABT_SET = new Set();
function fabTex(kind) { if (FABT[kind]) return FABT[kind]; const S = 256, c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d'), R = crRnd(kind.length * 977 + kind.charCodeAt(0) * 31), rn = () => R();
  const dots = (n, cols, r0, r1) => { for (let i = 0; i < n; i++) { g.fillStyle = cols[Math.floor(rn() * cols.length)]; const x = rn() * S, y = rn() * S, r = r0 + rn() * (r1 - r0); for (const dx of [-S, 0, S]) for (const dy of [-S, 0, S]) { g.beginPath(); g.arc(x + dx, y + dy, r, 0, Math.PI * 2); g.fill(); } } };
  if (kind === 'flora') { g.fillStyle = '#a3302a'; g.fillRect(0, 0, S, S); dots(260, ['#7c1f1c', '#b8432f', '#8e2723'], 3, 9);
    for (let i = 0; i < 90; i++) { const x = rn() * S, y = rn() * S, r = 3.5 + rn() * 4.5, col = ['#e98a3a', '#f2c05c', '#f4e3c4', '#d9605a', '#c9a45a'][Math.floor(rn() * 5)];
      for (const dx of [-S, 0, S]) for (const dy of [-S, 0, S]) { g.fillStyle = col; for (let k = 0; k < 5; k++) { const a = k * 1.2566 + i; g.beginPath(); g.arc(x + dx + Math.cos(a) * r * .8, y + dy + Math.sin(a) * r * .8, r * .55, 0, Math.PI * 2); g.fill(); } g.fillStyle = '#6a1712'; g.beginPath(); g.arc(x + dx, y + dy, r * .35, 0, Math.PI * 2); g.fill(); } } }
  else if (kind === 'gold') { g.fillStyle = '#b08a4e'; g.fillRect(0, 0, S, S); dots(700, ['#8a6a3a', '#c9a565', '#6e5230', '#d8bd84'], 1, 3);
    g.strokeStyle = 'rgba(80,58,30,.35)'; g.lineWidth = 2; for (let y = 0; y < S; y += 32) { g.beginPath(); for (let x = 0; x <= S; x += 8) g.lineTo(x, y + 6 * Math.sin(x / S * Math.PI * 4)); g.stroke(); } }
  else if (kind === 'quilt') { g.fillStyle = '#f3f1ec'; g.fillRect(0, 0, S, S); g.strokeStyle = 'rgba(120,100,80,.28)'; g.lineWidth = 2; for (let k = -S; k < 2 * S; k += 32) { g.beginPath(); g.moveTo(k, 0); g.lineTo(k + S, S); g.stroke(); g.beginPath(); g.moveTo(k, S); g.lineTo(k + S, 0); g.stroke(); }
    g.fillStyle = 'rgba(110,90,70,.5)'; for (let x = 0; x < S; x += 32) for (let y = 0; y < S; y += 32) { g.beginPath(); g.arc(x, y, 2.2, 0, Math.PI * 2); g.fill(); } }
  else if (kind === 'check') { g.fillStyle = '#4a2c26'; g.fillRect(0, 0, S, S); for (let k = 0; k < S; k += 32) { g.fillStyle = 'rgba(150,62,52,.75)'; g.fillRect(k, 0, 10, S); g.fillRect(0, k, S, 10); g.fillStyle = 'rgba(200,170,150,.35)'; g.fillRect(k + 18, 0, 2, S); g.fillRect(0, k + 18, S, 2); } dots(500, ['rgba(30,18,16,.35)', 'rgba(120,70,60,.3)'], .6, 1.4); }
  else if (kind === 'carpetK') { g.fillStyle = '#5a3a2c'; g.fillRect(0, 0, S, S); for (let x = 0; x < S; x += 32) for (let y = 0; y < S; y += 32) { g.fillStyle = (x + y) % 64 ? '#7a5238' : '#3e2820'; g.beginPath(); g.moveTo(x + 16, y + 3); g.lineTo(x + 29, y + 16); g.lineTo(x + 16, y + 29); g.lineTo(x + 3, y + 16); g.fill(); g.fillStyle = '#c9a26a'; g.fillRect(x + 14, y + 14, 4, 4); } }
  else if (kind === 'grain') { g.fillStyle = '#eeebe6'; g.fillRect(0, 0, S, S); for (let i = 0; i < 280; i++) { const y = rn() * S; g.strokeStyle = `rgba(120,110,100,${.03 + rn() * .075})`; g.lineWidth = .5 + rn() * 1.1; g.beginPath(); g.moveTo(0, y); for (let x = 0; x <= S; x += 16) g.lineTo(x, y + Math.sin(x * .02 + i) * 1.2); g.stroke(); } }
  else if (kind === 'steel') { g.fillStyle = '#eceae6'; g.fillRect(0, 0, S, S); for (let i = 0; i < 1100; i++) { const y = Math.floor(rn() * S), x = rn() * S, w = 60 + rn() * 190; g.fillStyle = `rgba(${rn() < .5 ? '90,88,84' : '255,255,255'},${.015 + rn() * .04})`; for (const dx of [-S, 0]) g.fillRect(x + dx, y, w, 1); } } // brushed metal
  else if (kind === 'dot') { g.fillStyle = '#3d375a'; g.fillRect(0, 0, S, S); for (let r = 0; r < 16; r++) for (let q = 0; q < 16; q++) { g.fillStyle = '#c9c6d2'; g.beginPath(); g.arc(q * 16 + (r & 1 ? 12 : 4), r * 16 + 8, 1.5, 0, 7); g.fill(); } } // 800 decks: indigo with a fine dot pattern
  else { g.fillStyle = '#ececec'; g.fillRect(0, 0, S, S); dots(900, ['#d4d4d4', '#ffffff', '#c6c6c6'], .6, 1.6); for (let y = 0; y < S; y += 4) { g.fillStyle = 'rgba(0,0,0,.035)'; g.fillRect(0, y, S, 1); } } // moq
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; FABT_SET.add(t); return (FABT[kind] = t); }
const FABS = { flora: 3.2, gold: 4, quilt: 4.2, check: 7, carpetK: 1.6, grain: 1.2, dot: 1.6, steel: 1.9, moq: 5 }; // texture repeats per metre
function fabMat(kind) { return FABM[kind] || (FABM[kind] = new THREE.MeshStandardMaterial({ vertexColors: true, map: fabTex(kind), roughness: kind === 'quilt' ? .55 : kind === 'grain' ? .6 : .92, metalness: .02 })); }
// uv from the side a face looks to (box projection), in metres times the fabric's repeat
function boxUV(P, N, s) { const uv = new Float32Array(P.length / 3 * 2); for (let i = 0, j = 0; i < P.length; i += 3, j += 2) { const ax = Math.abs(N[i]), ay = Math.abs(N[i + 1]), az = Math.abs(N[i + 2]);
    if (ax >= ay && ax >= az) { uv[j] = P[i + 2] * s; uv[j + 1] = P[i + 1] * s; } else if (ay >= az) { uv[j] = P[i] * s; uv[j + 1] = P[i + 2] * s; } else { uv[j] = P[i] * s; uv[j + 1] = P[i + 1] * s; } } return uv; }
function mergeUV(parts, kind) { const g = merge(parts), p = g.attributes.position.array, n = g.attributes.normal.array; g.setAttribute('uv', new THREE.BufferAttribute(boxUV(p, n, FABS[kind] || 4), 2)); return g; }
const withUV = (geo, kind) => { const g = geo.clone(); g.setAttribute('uv', new THREE.BufferAttribute(boxUV(g.attributes.position.array, g.attributes.normal.array, FABS[kind] || 4), 2)); g.userData.sh = 0; return g; };

// ---------- the driver's cab (model in cab.js), one look per series; it is drawn in the same scene as the saloon ----------
const powerSteps = key => { const D = window.SKDRV; return D && D.steps ? D.steps(key) : 13; };
const buildCab = k => run(cabG(k)); let CABJ = null;
// the same a few steps at a time; true when it is there
function cabStep(k, ms) { if (CAB) return true; if (!CABJ) CABJ = cabG(k); const t0 = performance.now(); do { if (CABJ.next().done) { CABJ = null; return true; } } while (performance.now() - t0 < ms); return false; }
const CKIT = { k: null, p: null }; function cabKit() { if (!CKIT.p && renderer) CKIT.p = Promise.resolve(loadCab(renderer)).then(k => { CKIT.k = k; }); } // the N700S's cab made in Blender; until it is here the plain one stands in
// the plain cab makes way for it: pictures to the graphics chip one at a time, the shader beforehand, the parts a few milliseconds a picture
function cabSwap(ms = 4) { const k = CKIT.k; if (!k || !CAB || CAB.kit || CAB.ser !== 'N700S') return; if (!CKIT.up) CKIT.up = [...k.tex]; if (CKIT.up.length) { renderer.initTexture(CKIT.up.shift()); return; }
  if (!CKIT.cp) { CKIT.cp = 1; const g = new THREE.Scene(); for (const n of ['static', 'seat', 'back', 'fold']) for (const m of kitMesh(k, n, () => g)) g.add(m); inTurn(g, cabCam, cabScene).catch(() => { }).then(() => { CKIT.cp = 2; }); } if (CKIT.cp < 2) return;
  if (!CKIT.job) CKIT.job = cabG('N700S'); const t0 = performance.now(); do { if (CKIT.job.next().done) { CKIT.job = null; return; } } while (performance.now() - t0 < ms); }
function* cabG(ckey = 'N700S') {
  if (!cabScene) { cabScene = new THREE.Scene(); cabScene.onBeforeRender = (r, s, c) => liteCam(c); cabCam = new THREE.PerspectiveCamera(70, 1, .03, 80);
    CABL.amb = new THREE.HemisphereLight(0xeef2f6, 0x9a9ea3, .9); CABL.key = new THREE.DirectionalLight(0xffffff, 1.4); CABL.key.position.copy(KEYP); CABL.lamp = new THREE.PointLight(0xfff1dc, 0, 2.6, 1.3); CABL.lamp.position.set(.1, .5, -.3); /* over the desk; dark whenever the cab is not where you are */ cabScene.add(CABL.amb, CABL.key, CABL.lamp); }
  const kit = ckey === 'N700S' && CKIT.k ? { mesh: (n, g) => kitMesh(CKIT.k, n, g) } : null; const m = yield* cabSteps(ckey, { kit, rbox, seatBack, screenTex, narrow: (DIM[ckey] || DIM.N700S)[0] < 3.1, np: powerSteps(ckey) });
  if (CAB) { if (CAB.G.parent) CAB.G.parent.remove(CAB.G); CAB.dispose(); }
  cabScene.add(m.G); CAB = { ser: ckey, ...m, ...CABL, t: 0, acc: 0 }; if (kit && CAB.ack) { CAB.G.updateMatrixWorld(true); CAB.ack0 = CAB.ack.position.clone(); CKIT.k.parts.extra('ack', CAB.G.worldToLocal(CAB.ack.getWorldPosition(new THREE.Vector3())), .034); } CAB.gear = new Gear(CAB, ckey, { rbox }); if (hud) updInsideUI();
}
const CABL = {}, cabEx = key => (CL - .5) / 2 - (DIM[key] || DIM.N700S)[2] * .8; // where the driver's head is along the end car
// the cab belongs to the end car: put it at that end of the car's own interior (t = 1 front, -1 rear), or back on its own for the driver's view
function cutFade() { const q = hud && hud.querySelector('.fd3'); if (q) { q.classList.remove('on'); void q.offsetWidth; q.classList.add('on'); } } // a short dark blink when the view goes over to the other cab
function cabHome(I, t, key) { const G = CAB.G; if (!I) { if (G.parent !== cabScene) cabScene.add(G); G.position.set(0, 0, 0); G.rotation.set(0, 0, 0); CAB.wallAt(t || 1, 0, false); return; }
  if (G.parent !== I.g) I.g.add(G); G.position.set(t * cabEx(key), CABY, -t * CABX); G.rotation.set(0, -t * Math.PI / 2, 0); { const D = I.crew, q = D && D.q; if (q) CAB.wallAt(t, D.o, true, cabEx(key) - Math.abs(q.x), q.z * t * Math.sign(t), q.w); } }
// position in the cab's own frame of somebody walking in an end car: [x, z] (z under CABZ means through the crew door)
function cabAt(S) { const n = S.cs.list.length, t = S.ci === 0 ? 1 : S.ci === n - 1 ? -1 : 0; if (!t) return null; const z = cabEx(S.cs.key) - t * S.p.x; return z < CABZ + .3 ? { t, x: t * S.p.z + CABX, z, in: z < CABZ - .12 } : null; }
// leave the driver's seat (either end, either half of a coupled set) and stand beside it, facing the door to the cars
function leaveSeat() { let tr = followTr, cs = consists.get(tr); if (!cs || !cs.list) return; const rear = camState.mode === 4, p = SK.posOf(tr), pr = p && SK.pairNow ? SK.pairNow(tr, p) : null, mcs = pr ? consists.get(pr.mate) : null;
  if (mcs && mcs.list && (rear ? pr.lead : !pr.lead)) { tr = followTr = pr.mate; cs = mcs; hud.querySelector('.nm').textContent = `${tr.kana} ${tr.no}號`; hud.querySelector('.sr').textContent = (SK.SERIES[tr.ser] || SK.SERIES.N700S).label + `・${cars(tr)} 節`; drvUI(); }
  const n = cs.list.length, tail = rear !== !!cs.rv, ci = tail ? n - 1 : 0, t = tail ? -1 : 1; camState.car = carNoOf(tr, n, ci); setMode(5);
  IN_.st = { tr, cs, ci, I: saloonInst(cs, ci, tr), p: new THREE.Vector3(t * (cabEx(cs.key) - .42), CABY, t * (.62 - CABX)), yaw: t > 0 ? Math.PI : 0, pitch: -.12, seat: null, ph: 0, eyeY: CABY }; IN_.hintT = performance.now() + 9000; updCarUI(); updInsideUI(); }
function takeSeat() { const S = IN_.st, c = S && cabAt(S); if (!c) return; const D = window.SKDRV, q = D && D.get(S.tr); if (q && q === D.player() && q.mustTurn && c.t > 0 === !!S.cs.rv) { q.turn(); S.cs.rv = !S.cs.rv; } setMode(c.t > 0 !== !!S.cs.rv ? 3 : 4); } // sitting down at the other end of a train that has to turn back is changing ends

// ---------- passenger saloon: a walkable car interior built in the car's own frame (x toward the train's front, y up, z across) ----------
// Every car gets its saloon (seats facing the direction of travel, luggage racks, windows per row, partition with sliding glass door,
// LED display, vestibule with the side doors, gangway). It is drawn over the world like the cab; the world is seen only through the windows.
const IPAL = {
  N700S: { seat: 0x2656a8, g: 0x5a4a3a, gCarpet: 0x4a3b33, gHead: 0x3b302a, gWood: 0x6e4c32,  head: 0xf3f1ec, wall: 0xeceae4, ceil: 0xf6f5f1, floor: 0x8a8d93, aisle: 0x5f6573, part: 0xd8d2c4, arm: 0x5f636b, frame: 0xb7bbc1 },
  E5: { seat: 0x4f78a6, g: 0x7a2c30, gCarpet: 0x3f2a2b, gHead: 0xd9ccb5, gWood: 0x6e4a2e,  gran: 0xe2d4ba, head: 0xf2efe8, wall: 0xefe9de, ceil: 0xf4f2ee, floor: 0x7d8189, aisle: 0x4d6074, part: 0xc9b08a, arm: 0x63676e, frame: 0xbfc2c6, wood: 0x6e4a2e },
  // E7 / W7 from photos: dark red ordinary seats with white covers on a red-brown floor; navy-black Green seats with cream covers on navy carpet;
  // Gran Class cream quilted leather on dark red carpet between dark red walls; decks in white woodgrain with black trim, black toilet doors, yellow wood side doors
  E7: { seat: 0x8c1f2c, g: 0x1f2431, gCarpet: 0x222838, gHead: 0xe7dcc3, gWood: 0x3b302a,  gran: 0xeddcc2, granCarpet: 0x6d1a27, granWall: 0x6b2b31, head: 0xf3f0ea, wall: 0xf2efea, ceil: 0xf6f4ef, floor: 0x7a4536, aisle: 0x6a3529, part: 0xd8d1c4, arm: 0x5d5a57, frame: 0xc4bfb5, wood: 0x6a4a30,
    grain: 1, deckWall: 0xf1eee9, deckFloor: 0x6b3a30, deckTrim: 0x2a2624, wcDoor: 0x2a2623, sideDoor: 0xc09364, sidePlain: 1, doorPost: 0x39322d },
  // 800: flower-pattern fabric seats in wooden shells and wooden armrests, white walls, gold-leaf end walls and doors
  '800': { seat: 0xa3302a, head: 0xf0e6d2, wall: 0xf3efe7, ceil: 0xf6f2ea, floor: 0xb3a792, aisle: 0x8c7a62, part: 0xc9a25c, arm: 0xc8873f, frame: 0xc9bfae, back: 0xc8873f },
  // 500: purple seats with grey headrest covers
  '500': { seat: 0x5a3e8e, head: 0xa9abb3, wall: 0xeceaf0, ceil: 0xf4f4f6, floor: 0x8c8d93, aisle: 0x77757f, part: 0xd4d1da, arm: 0x5d5f66, frame: 0xbfc1c7 },
  mini: { seat: 0x4e6a8a, g: 0x6b2f36, gCarpet: 0x4a2f33, gHead: 0xd9ccb5, gWood: 0x6e4c32,  head: 0xf1efe9, wall: 0xece7dd, ceil: 0xf4f2ee, floor: 0x83858a, aisle: 0x5d6470, part: 0xcdbb9c, arm: 0x63676e, frame: 0xbcbfc3 },
  gen: { seat: 0x3d5a8a, g: 0x6b4a3a, gCarpet: 0x45403a, gHead: 0x3b302a, gWood: 0x6e4c32,  head: 0xf1efe9, wall: 0xebe8e1, ceil: 0xf4f2ee, floor: 0x85878c, aisle: 0x5a6170, part: 0xd2c8b6, arm: 0x63676e, frame: 0xbcbfc3 }
};
// what the deck walls look like on series that share a seat palette: warm grey metal (N700S and Kamome), brown woodgrain (N700-7000/8000), indigo with white dots (800), light beige wood (E5 family)
const IDECK = {
  N700S: { deckWall: 0xc2bfb6, deckFloor: 0x9da09e, deckTrim: 0x5c5d5b, wcDoor: 0xaba8a0, grain: 'steel' }, N700K: { deckWall: 0xb98a66, deckTrim: 0x3d2e25, wcDoor: 0x8f6446, grain: 1 }, '800': { deckWall: 0xffffff, deckFloor: 0x6d6448, deckTrim: 0x1d1a2a, wcDoor: 0x39345a, grain: 'dot' },
  E5: { deckWall: 0xe3d3ba, grain: 1 }, E6: { deckWall: 0xd8c9ab, grain: 1 }, E8: { deckWall: 0xd8c9ab, deckTrim: 0x2a2624, grain: 1 } };
IDECK.N700KM = { ...IDECK.N700S, deckFloor: 0xd8d2bd };
const IPALC = {}, ipal = key => IPALC[key] || (IPALC[key] = { ...ipal0(key), ...(IDECK[key] || IDECK[{ N700A: 'N700S', H5: 'E5' }[key]]) }), ipal0 = key => IPAL[{ N700A: 'N700S', N700K: 'N700S', N700KM: 'N700S', H5: 'E5', W7: 'E7', E6: 'mini', E8: 'mini', E3: 'mini' }[key] || key] || IPAL.gen;
// green cars and Gran Class by car number, as on the real sets
function carClass(key, n, no) {
  if ((key === 'N700S' || key === 'N700A') && n === 16) return no >= 8 && no <= 10 ? 'g' : 'o';
  if ((key === 'N700K' || key === 'N700S' || key === 'N700A') && n === 8) return no === 6 ? 'g' : 'o';
  if (key === 'E5' || key === 'H5') return no === 10 ? 'gran' : no === 9 ? 'g' : 'o';
  if (key === 'E7' || key === 'W7') return no === 12 ? 'gran' : no === 11 ? 'g' : 'o';
  if (key === 'E2') return no === 9 ? 'g' : 'o';
  if (key === 'E6' || key === 'E8' || key === 'E3') return no === 1 ? 'g' : 'o';
  return 'o';
}
// deck facilities by car number, from the operators' own car guides and train-guide sites (see README): 'wc' toilets + washroom, 'wcw' the same with a women-only toilet, 'mp' multipurpose toilet + 多目的室 (+ wheelchair space);
// hi / lo = at the end toward the next higher / lower car number. Vending machines only on the Kyushu/Sanyo N700 8-car sets (cars 3 and 7).
function carFac(key, n, no) { const odd = no % 2 === 1, f = { hi: null, lo: null };
  if ((key === 'N700S' || key === 'N700A') && n === 16) { if (odd) f.hi = no === 11 ? 'mp' : 'wcw'; }
  else if (key === 'N700K' || key === 'N700S' || key === 'N700A') { if (odd) f.hi = no === 7 ? 'mp' : 'wc'; f.vend = no === 3 || no === 7; f.ab2 = no >= 4; f.seat = no === 6 ? 0x1e2a4a : no >= 4 ? 0xc0952c : 0x8b2e2a; if (no <= 3) f.alt = 0x22365e; if (no === 6) { f.gHead = 0xf1efea; f.carpet = 'carpetK'; } else if (no >= 4) f.fab = 'gold'; } // Kyushu: gold-brown moquette; the green car navy with white covers on a patterned carpet
  else if (key === 'N700KM') { if (no === 3) f.hi = 'mp'; if (no === 4) f.lo = 'wc'; if (no <= 3) { f.ab2 = 1; f.kit = ['C', 'G', 'B'][no - 1]; f.seat = [0x4a4644, 0x5d6b38, 0xa58f5e][no - 1]; } } // Kamome: reserved seats two by two in wood and wool (charcoal, green, beige), open seats yellow
  else if (key === '800') { if (no === 1) f.hi = 'wc'; if (no === 5) f.hi = 'mp'; const k8 = ['', 'red', 'check', 'hide', 'ivy', 'red'][(no - 1) % 6]; if (!k8) f.fab = 'flora'; else { f.kit = k8; f.seat = { red: 0xc5472c, check: 0x9d6656, hide: 0x4a2b1f, ivy: 0x8f5747 }[k8]; if (k8 === 'hide') { f.head = 0xd98a3a; f.fab = 'none'; } } } // flowers, plain red, red and grey checks, brown leather, ivy (which car has which is a guess)
  else if (key === 'E5' || key === 'H5' || key === 'E2') { if (odd) f.hi = no === (key === 'E2' ? 9 : 5) ? 'mp' : key !== 'E2' && no <= 7 ? 'wcw' : 'wc'; }
  else if (key === 'E7' || key === 'W7') { if (odd) f.hi = no === 7 ? 'mp' : no <= 9 ? 'wcw' : 'wc'; if (no === 12) f.lo = 'wcw'; }
  else if (key === 'E6' || key === 'E3') { if (no === 2) f.lo = 'mp'; if (no === 3 || no === 4 || no === 6) f.hi = 'wc'; }
  else if (key === 'E8') { if (no === 2) f.lo = 'mp'; if (no === 4 || no === 5) f.lo = 'wc'; if (no === 6) f.hi = 'wc'; }
  else if (odd) f.hi = 'wc'; // 500 V sets: toilets in the odd cars
  return f; }
const BOXG0 = new THREE.BoxGeometry(1, 1, 1), CYL0 = new THREE.CylinderGeometry(1, 1, 1, 18), CYL1 = new THREE.CylinderGeometry(1, 1, 1, 40);
const IFY = 1.35; // saloon floor height in the car frame (the side doors start here)
const IN_ = { G: null, cache: new Map(), st: null, keys: new Set(), joy: [0, 0], hintT: 0, dn: 0 };
// decks of the cars with worked-out light, after photographs: dark brown brushed metal, round lamps in the ceiling, mottled beige floor
const LITPAL = { N700S: { deckWall: 0x776b60, deckFloor: 0x9a917f, deckTrim: 0x3f3a37, deckCeil: 0xc9bfb6, sideDoor: 0xb9b4ac },
  N700KM: { deckWall: 0xb1b3b4, deckTrim: 0x55575a, deckCeil: 0xf1e7de, sideDoor: 0xc3c6c9 }, // brushed silver, pale floor
  E5: { deckFloor: 0x625c4c, deckTrim: 0x77736c, deckCeil: 0xf1ede5 }, E6: { deckWall: 0xdccfb5, deckFloor: 0x6d666b, deckTrim: 0x2d2522, deckCeil: 0xe9e6e0 } };
// one saloon variant: geometry plus what the walking needs (solid boxes, seats, door positions)
// run: all the steps of a generator at once
const run = g => { let q; while (!(q = g.next()).done); return q.value; };
const salKey = (key, nose, cls, o) => key + '|' + nose + '|' + cls + '|' + JSON.stringify(o), SALG = new Map(); // cars being made a little at a time
function saloon(key, nose, cls, o = {}) { const ck = salKey(key, nose, cls, o); if (IN_.cache.has(ck)) return IN_.cache.get(ck); const g = SALG.get(ck) || saloonG(key, nose, cls, o, ck); SALG.delete(ck); let q; while (!(q = g.next()).done); return q.value; }
function* salG(key, nose, cls, o) { const ck = salKey(key, nose, cls, o); if (IN_.cache.has(ck)) return IN_.cache.get(ck); let g = SALG.get(ck); if (!g) SALG.set(ck, g = saloonG(key, nose, cls, o, ck)); let q; while (!(q = g.next()).done) yield; SALG.delete(ck); return IN_.cache.get(ck) || q.value; }
// while you still look at the train from outside: one car with the new light is made and its shaders with it, so that it is there when you go in
const flying = () => !!anim && !DRYON; // the camera is on its way in: nothing else is done meanwhile
function litAhead() { const tr = followTr, cs = tr && consists.get(tr); if (!LITE.on || LITE.go || LITE.cmp || DRYON && !DRY.tr || flying() || !cabCam || !cs || !litSet(cs.key, cs.list.length)) return; const j = camState.car ? carIndex(tr, cs.list.length, camState.car) : Math.ceil(cs.list.length / 2) - 1; if (LITE.ready) liteWant([carKey(cs, j, tr)]); else loadLite(); carAhead(cs, j, tr); } /* the car the view opens in */
function* saloonG(key, nose, cls, o, ck) {
  const [Wd, , Ln] = DIM[key] || DIM.N700S, pal = o.lit ? { ...ipal(key), ...LITPAL[key] } : ipal(key), len = CL - .5, h = len / 2, WI = Wd / 2 - .15, F = IFY, mini = Wd < 3.1;
  const P = [], L = [], GL = [], B = BOXG0, solid = [], seats = [], box = (w, hh, d, col, x, y, z, rx = 0, ry = 0, rz = 0) => P.push([B, col, MX(x, y, z, rx, ry, rz, w, hh, d)]);
  const lamp = (w, hh, d, col, x, y, z) => L.push([B, col, MX(x, y, z, 0, 0, 0, w, hh, d)]), rp = (g, col, x, y, z, rx = 0, ry = 0, rz = 0) => P.push([g, col, MX(x, y, z, rx, ry, rz)]);
  // textured parts (seat fabric, patterned carpet, woodgrain walls) go into one bucket per texture; full-colour textures take white so the picture shows as drawn
  const FPk = {}, fp = (kind, g, col, m) => (FPk[kind] = FPk[kind] || []).push([g, col, m]), FULL = { flora: 1, gold: 1, carpetK: 1 };
  const gbox = (w, hh, d, col, x, y, z) => fp(pal.grain === 1 ? 'grain' : pal.grain, B, col, MX(x, y, z, 0, 0, 0, w, hh, d)), wbox = pal.grain ? gbox : box;
  const fabK = o.fab === 'none' ? null : o.fab || (cls === 'gran' && (key === 'E7' || key === 'W7') ? 'quilt' : 'moq'), sp = (g, col, x, y, z, rx = 0, ry = 0, rz = 0) => fabK ? fp(fabK, g, FULL[fabK] ? 0xffffff : col, MX(x, y, z, rx, ry, rz)) : rp(g, col, x, y, z, rx, ry, rz);
  // layout along the car: vestibule(s) with the side doors, partitions, the seating between them; the lead/tail end stops at a wall behind the cab
  const BL = { wc: 2.8, wcw: 2.8, mp: 2.7 }, lead = nose !== 0, xv = 9.6, xn = cabEx(key) - CABZ - .12, xvP = xv - (o.pE ? BL[o.pE] : 0), xvN = xv - (o.nE ? BL[o.nE] : 0);
  const xa = nose === -1 ? -xn : -xvN, xb = nose === 1 ? xn : xvP; // toilets, washrooms and the multipurpose room sit in the deck, between the saloon and the doors
  // abreast and pitch by class
  const ab = cls === 'gran' ? [2, 1] : cls === 'g' || mini || key === '800' || o.ab2 ? [2, 2] : [3, 2], sw = cls === 'gran' ? .62 : cls === 'g' ? (mini ? .48 : .55) : key === '800' || o.ab2 ? .5 : mini ? .43 : .44, pitch = cls === 'gran' ? 1.3 : cls === 'g' ? 1.16 : 1.04;
  const seatC = o.seat || (cls === 'gran' ? pal.gran || pal.g || pal.seat : cls === 'g' ? pal.g || pal.seat : pal.seat), bwA = ab[0] * sw + .05, bwB = ab[1] * sw + .05;
  const zA0 = -WI + .05, zA1 = zA0 + bwA, zB1 = WI - .05, zB0 = zB1 - bwB, zAis = (zA1 + zB0) / 2;
  // floor, aisle carpet, ceiling (flat centre, coves down to the luggage racks), light strip
  const GR = cls === 'g', wood = pal.gWood || pal.wood || 0x6e4c32;
  box(xb - xa, .04, 2 * WI + .1, pal.floor, (xa + xb) / 2, F - .02, 0);
  const yc = F + 2.32, yr = F + 1.84, zr = WI - .44;
  const cx0 = nose === -1 ? xa : -h - .05, cx1 = nose === 1 ? xb : h + .05, cxm = (cx0 + cx1) / 2, cxl = cx1 - cx0; // the ceiling stops at the bulkhead in the end cars: the cab has its own
  box(cxl, .04, 2 * (zr - .12), pal.ceil, cxm, yc, 0);
  for (const s of [-1, 1]) { const dz = WI - (zr - .12), dy = yc - (yr + .2), Lc = Math.hypot(dz, dy); box(cxl, .035, Lc, pal.ceil, cxm, (yc + yr + .2) / 2, s * ((zr - .12) + WI) / 2, s * Math.atan2(dy, dz), 0, 0); }
  // side walls with one window per row; window frames with depth, sills, roller blinds
  const rows = []; for (let x = xa + (nose === -1 ? .95 : .62); x + .32 < xb - (nose === 1 ? .5 : 0); x += pitch) rows.push(x);
  const wy0 = F + .86, wy1 = F + (cls === 'gran' ? 1.72 : 1.68), ww = cls === 'gran' ? .9 : key.startsWith('N700') ? .62 : .7, wins = rows.map(x => x + .08);
  const blinds = [], LK = seatLook(key, cls, o), wallC = carLook(key, cls).wall;
  for (const s of [-1, 1]) { const zw = s * (WI + .03);
    box(xb - xa, wy0 - F, .06, wallC, (xa + xb) / 2, (F + wy0) / 2, zw); box(xb - xa, yr - wy1 + .24, .06, wallC, (xa + xb) / 2, (wy1 + yr + .24) / 2, zw);
    let x0 = xa; for (const wx of wins) { const a = wx - ww / 2, b = wx + ww / 2; if (a > x0) box(a - x0, wy1 - wy0 + .012, .06, wallC, (x0 + a) / 2, (wy0 + wy1) / 2, zw); x0 = b;
      const hb = hsh(wx * 7.1 + s * 3) < .35 ? .12 + hsh(wx * 3.3 + s) * .35 : .035; blinds.push({ x: wx, y1: wy1, H: wy1 - wy0, w: ww, z: s * (WI + .07), h0: hb <= .035 ? 0 : hb / (wy1 - wy0) }); // roller blinds (moves.js)
      GL.push([wx, (wy0 + wy1) / 2, s * (WI + .16), ww, wy1 - wy0, s]); }
    if (xb > x0) box(xb - x0, wy1 - wy0 + .012, .06, wallC, (x0 + xb) / 2, (wy0 + wy1) / 2, zw);
  }
  yield;
  // seats: all rows face the direction of travel (+x), like the real cars after the seats are turned at the terminus
  // (the seats themselves are drawn as instances of a few modelled rows: near ones in full, the rest simplified; see saloonInst)
  const rowsets = new Map(), block = (x, z0, n, side) => { const bw = n * sw + .05, alt = o.alt && side > 0 ? o.alt : null, k = side + '|' + alt; let q = rowsets.get(k); if (!q) rowsets.set(k, q = { id: rowsets.size, side, xs: [], row: seatRow(LK, n, sw, z0, side, alt) }); q.xs.push(x);
    for (let i = 0; i < n; i++) seats.push({ x, z: z0 + .05 / 2 + sw * (i + .5), win: i === 0 && z0 < 0 || i === n - 1 && z0 > 0, rk: q.id + ':' + (q.xs.length - 1), i, n });
    solid.push([x - .47, x + .32, z0, z0 + bw]); };
  const wrow = o.wheel ? (o.wheel > 0 ? rows[rows.length - 1] : rows[0]) : null, marks = [];
  for (const x of rows) { block(x, zA0, ab[0], -1); if (x !== wrow) block(x, zB0, ab[1], 1); else { const zm = (zB0 + zB1) / 2, wz = bwB - .1, bl = 0x2f6db5; // wheelchair space: no seats, its place outlined on the floor, a handrail and the sign on the car's wall under the window
      for (const e of [-1, 1]) { box(1.0, .004, .04, bl, x, F + .0125, zm + e * (wz / 2 - .02)); box(.04, .004, wz - .08, bl, x + e * .48, F + .0125, zm); box(.03, .03, .06, 0xc4c8cd, x + e * .36, F + .74, WI - .03); }
      P.push([CYL0, 0xc4c8cd, MX(x, F + .74, WI - .06, 0, 0, Math.PI / 2, .016, .86, .016)]); marks.push({ x, y: F + .56, z: WI - .012, ry: Math.PI, t: '♿ 車いすスペース', w: .5 }); } }
  // partitions between saloon and vestibules: wall with an automatic glass door on the aisle, LED display above it
  const parts = [], walls = [], frames = [], vends = [], DSL = zAis > 0 ? -1 : 1; // DSL: the way the doors slide, into the wider piece of wall; the grip is on the other edge (interior.js)
  const gsign = [], partition = (xp, toward) => { const dw = .86, z0 = zAis - dw / 2, z1 = zAis + dw / 2, dh = F + 1.95; if (GR) gsign.push({ x: xp - toward * .06, z: zAis + (zAis > 0 ? -1 : 1) * .75, s: -toward });
    const pc = carLook(key, cls).end[1]; box(.1, yc - F, z0 + WI, pc, xp, (F + yc) / 2, (-WI + z0) / 2); box(.1, yc - F, WI - z1, pc, xp, (F + yc) / 2, (z1 + WI) / 2); box(.1, yc - dh, dw, pc, xp, (dh + yc) / 2, zAis);
    solid.push([xp - .06, xp + .06, -WI - 1, z0], [xp - .06, xp + .06, z1, WI + 1]); parts.push({ x: xp, z: zAis, w: dw, h: 1.95, s: toward, sl: DSL });
    for (const [a, b, y0, y1] of [[-WI, z0, F, yc], [z1, WI, F, yc], [z0, z1, dh, yc]]) wbox(.008, y1 - y0, b - a, pal.deckWall || pal.wall, xp - toward * .054, (y0 + y1) / 2, (a + b) / 2); // the deck side wears the deck's own finish
    for (const e of [z0, z1]) box(.02, 1.97, .035, pal.deckTrim || 0xb7bbc1, xp - toward * .064, F + .985, e + (e < zAis ? -.012 : .012)); box(.02, .035, dw + .06, pal.deckTrim || 0xb7bbc1, xp - toward * .064, dh + .014, zAis);
    for (const q of [-1, 1]) { for (const e of [-1, 1]) box(.028, 1.95, .012, 0x3a3b3e, xp + q * .037, F + .975, zAis + e * (dw / 2 - .006)); box(.028, .012, dw - .024, 0x3a3b3e, xp + q * .037, dh - .006, zAis); } for (const e of [-1, 1]) box(.05, 1.95, .003, 0x1d1e20, xp, F + .975, zAis + e * (dw / 2 - .0015)); box(.05, .003, dw - .006, 0x1d1e20, xp, dh - .0015, zAis); // lining of the doorway: the leaf runs in a groove, no light shows round it
    walls.push({ x: xp + toward * .05, s: toward, dw, wc: toward < 0 ? o.pE : o.nE, front: toward < 0 }); };
  const rooms = [], dsol = [], fx = [], bowls = [], urinals = [], taps = [], wash = [], mirs = [], CHR = [], CER = [], folds = [], pfix = [], plit = [], pstyle = /^(N700|800|500)/.test(key) ? 'c' : 'e';
  // deck facilities between the saloon partition (x0 or x1) and the doors: rooms you can open and walk into on both sides of a central passage.
  // Toilet rooms, the multipurpose toilet and the 多目的室 each get a sliding door, their own walls, light and fittings; the washrooms are open alcoves with a curtain.
  // The passage has the doorway of the saloon in its middle, so with 3+2 seats it lies off the centre line like the aisle. PZ(sd): from the centre line to its wall on side sd.
  // rooms[]: one entry per door or curtain; dsol[]: the closed door leaves (block only while shut); seats[] also gets the toilets and the 多目的室 couch.
  const PZ = sd => .45 + sd * zAis, wcol = pal.deckWall || 0xe4e1da, dfl = pal.deckFloor || 0x6e7177, dtr = pal.deckTrim || pal.frame, chrome = 0xc9ccd1, ceramic = 0xf6f6f3;
  const spot = (x, z) => { L.push([CYL1, 0xffffff, MX(x, yc - .0735, z, 0, 0, 0, .052, .006, .052)]); P.push([CYL1, 0xd9d2ca, MX(x, yc - .0715, z, 0, 0, 0, .068, .006, .068)]); }; // a round lamp in the ceiling: rim and glass
  const facBlock = (x0, x1, s, kind) => { if (!kind) return; const Lb = x1 - x0, xm = (x0 + x1) / 2, dE = s > 0 ? x1 : x0;
    box(Lb, .04, 2 * WI + .1, dfl, xm, F - .02, 0); box(Lb, .04, 2 * WI, o.lit && pal.deckCeil || pal.ceil, xm, yc - .05, 0); if (o.lit) for (const k of [-1, 0, 1]) spot(xm + k * Lb * .31, zAis); else lamp(Lb - .3, .02, .25, 0xfffaf0, xm, yc - .08, 0);
    // one room: r0..r1 along the car, on side sd (-1 / +1) of the passage, door of width dw centred at dX
    const room = (t, r0, r1, sd, dw, dX, o2 = {}) => { const pz = PZ(sd), dep = WI - pz, zc = sd * (WI + pz) / 2, zw = sd * (pz + .03), d0 = dX - dw / 2, d1 = dX + dw / 2, rm = (r0 + r1) / 2,
        Z = d => sd * (WI - d), zband = (a, b) => [Math.min(sd * a, sd * b), Math.max(sd * a, sd * b)];
      if (d0 > r0 + .01) wbox(d0 - r0, yc - F, .06, wcol, (r0 + d0) / 2, (F + yc) / 2, zw); if (r1 > d1 + .01) wbox(r1 - d1, yc - F, .06, wcol, (d1 + r1) / 2, (F + yc) / 2, zw);
      wbox(dw, yc - F - 1.95, .06, wcol, dX, (F + 1.95 + yc) / 2, zw); for (const e of [d0, d1]) box(.035, 1.95, .09, 0xb7bbc1, e, F + .975, zw); box(dw + .07, .035, .09, 0xb7bbc1, dX, F + 1.96, zw);
      for (const e of [r0, r1]) wbox(.06, yc - F, WI - pz, wcol, e, (F + yc) / 2, sd * (WI + pz) / 2); wbox(r1 - r0, yc - F, .06, wcol, rm, (F + yc) / 2, sd * (WI + .03)); // side walls, the car's outer wall at the back
      box(r1 - r0 - .06, .012, dep - .06, o2.floor || 0xbdb7ab, rm, F + .006, zc); lamp(Math.min(.7, r1 - r0 - .3), .02, .3, 0xfffaf0, rm, yc - .07, zc); // non-slip floor, ceiling light
      const fb = zband(pz, pz + .06); solid.push([r0 - .04, d0, ...fb], [d1, r1 + .04, ...fb]); for (const e of [r0, r1]) solid.push([e - .04, e + .04, ...zband(pz, WI + 1)]);
      const k = rooms.length; rooms.push({ t, r0, r1, sd, dw, dX, d0, d1, zf: sd * pz, sl: (d0 - r0) >= (r1 - d1) ? -1 : 1, lock: !!o2.lock, auto: !!o2.auto, el: !o2.lock, k }); dsol.push([d0, d1, ...fb, k]);
      marks.push({ x: dX, y: F + 2.06, z: sd * (pz - .02), ry: sd > 0 ? Math.PI : 0, t });
      if (!o2.lock) { const sl = rooms[k].sl, xp = (sl < 0 ? d1 : d0) - sl * .1; for (const ins of [false, true]) { const q = panel(pstyle, ins), py = F + (ins ? 1.13 : 1.15), m = MX(xp, py, sd * (ins ? pz + .06 : pz), 0, (sd > 0) !== ins ? Math.PI : 0), w = new THREE.Vector3(); // electric door: buttons outside and inside
          for (const [g2, c2, m2] of q.parts) P.push([g2, c2, m.clone().multiply(m2)]); for (const a of q.fix) pfix.push({ ...a, m }); for (const a of q.lit) plit.push({ ...a, m, room: k, out: !ins });
          for (const a of q.hit) { w.set(a.x, a.y, a.z).applyMatrix4(m); fx.push({ k, t: 'd' + a.k, door: true, out: !ins, x: w.x, y: w.y, z: w.z, r: a.r }); } } }
      const sign = (t2, x, y, w = .34) => marks.push({ x, y, z: Z(.006), ry: sd > 0 ? Math.PI : 0, t: t2, w }); // label on the back wall
      return { r0, r1, rm, zc, Z, zband: (a, b) => zband(WI - a, WI - b), sign, k, dep, d0, d1 }; }; // zband here: from the back wall
    // a toilet against a side wall of the room at x=e, facing along the car (dir = +1 / -1): open bowl with rim and seat rings, washlet with a nozzle,
    // wall remote (おしり / ビデ / 止 / 流す), flush plate, paper, grab bars, call button; the remote buttons, the flush plate and the call button can be pressed
    const toilet = (R, e, dir, sd) => { const x = v => e + dir * v, zc = R.zc, bk = bowls.length;
      const TG = fixtures(), ry = dir > 0 ? 0 : Math.PI, part = (g2, col, px, py, pzz, rx = 0, ry2 = 0, rz = 0) => P.push([g2, col, MX(px, py, pzz, rx, ry2, rz)]);
      box(.2, .62, .5, ceramic, x(.1), F + .31, zc); part(TG.cap, ceramic, x(.1), F + .62, zc, Math.PI / 2); // vacuum unit cover against the wall, rounded top
      box(.03, .14, .26, 0xb3b8bf, x(.205), F + .5, zc); box(.032, .05, .1, 0x7d838b, x(.207), F + .5, zc); // flush plate and its button
      part(TG.outer, ceramic, x(.45), F, zc, 0, ry); part(TG.inner, 0x6b7076, x(.45), F, zc, 0, ry); part(TG.flap, 0x17181b, x(.45), F + .183, zc, 0, ry); // elongated bowl; the inside has the dark non-stick coating of the train toilets, with a small drain and no standing water
      part(TG.seat, 0xf1efea, x(.46), F + .425, zc, 0, ry); part(TG.hinge, 0xe6e4df, x(.22), F + .45, zc, Math.PI / 2); // heated seat ring, washlet unit across the back
      box(.18, .05, .06, 0xdcdde0, x(.3), F + .47, zc - sd * .24); // washlet side arm
      const rz = R.Z(.02), rx = x(.6); box(.16, .22, .03, 0xe9eaec, rx, F + .88, rz); // wall remote
      const btn = (t, bx, by, w, col) => { box(w, .028, .012, col, bx, by, R.Z(.037)); fx.push({ k: R.k, b: bk, t, x: bx, y: by, z: R.Z(.04), r: .045 }); };
      btn('stop', rx, F + .95, .07, 0xe08a2a); btn('oshiri', x(.565), F + .89, .04, 0x2f6db5); btn('bidet', x(.635), F + .89, .04, 0xd76a9c); btn('flush', rx, F + .815, .07, 0x6f7a86);
      fx.push({ k: R.k, b: bk, t: 'flush', x: x(.207), y: F + .5, z: zc, r: .08 }); fx.push({ k: R.k, b: bk, t: 'lid', x: x(.36), y: F + .55, z: zc, r: .16 });
      box(.16, .12, .13, 0xc4c8cd, x(.82), F + .7, R.Z(.065)); box(.08, .1, .1, 0xfbfbf8, x(.784), F + .68, R.Z(.088)); box(.08, .1, .1, 0xfbfbf8, x(.856), F + .68, R.Z(.088)); // twin paper holder
      box(.6, .035, .035, chrome, x(.45), F + .74, R.Z(.08)); box(.035, .6, .035, chrome, x(.92), F + 1.05, R.Z(.08)); // L grab bar
      box(.09, .09, .02, 0xd8352a, x(.75), F + 1.1, R.Z(.012)); R.sign('非常ボタン', x(.75), F + 1.21, .22); fx.push({ k: R.k, t: 'sos', x: x(.75), y: F + 1.1, z: R.Z(.02), r: .07 });
      solid.push([Math.min(x(0), x(.7)) - .02, Math.max(x(0), x(.7)) + .02, ...R.zband(0, R.dep - .05)]);
      bowls.push({ k: R.k, x: x(.45), z: zc, dir, y: F + .3, m: MX(x(.45), F, zc, 0, ry), lamp: [R.rm, yc - .07, zc], hx: x(.22), hy: F + .46 });
      seats.push({ x: x(.42), z: zc, room: R.k, px: x(.62), pz: zc, yaw: dir > 0 ? 0 : Math.PI, ux: x(.98), uz: R.Z(R.dep - .3), bb: [Math.min(x(.15), x(.66)), Math.max(x(.15), x(.66)), zc - .25, zc + .25, .9] }); };
    // a baby chair: its back on the wall, the seat folded up against it until you pull it down
    const babyChair = (R, xc, yb, sd, plate, col) => { const tz = -sd; box(.34, .42, .1, plate, xc, F + yb + .16, R.Z(.05)); box(.25, .3, .012, col, xc, F + yb + .18, R.Z(.106)); for (const e of [-1, 1]) box(.03, .05, .02, 0x8d9094, xc + e * .15, F + yb + .02, R.Z(.105));
      folds.push({ k: R.k, n: 'chair', p: [xc, F + yb, R.Z(.115)], ax: 'x', a: tz * 1.53, T: .6, solid: [xc - .16, xc + .16, ...R.zband(0, .42)], parts: [[BOXG0, plate, MX(0, .15, tz * .024, 0, 0, 0, .28, .3, .03)], [BOXG0, col, MX(0, .15, tz * .004, 0, 0, 0, .23, .26, .012)], [BOXG0, plate, MX(0, .285, tz * -.004, 0, 0, 0, .28, .03, .05)], [BOXG0, 0x3a3d42, MX(0, .1, tz * -.004, 0, 0, 0, .035, .2, .006)], [BOXG0, 0x3a3d42, MX(0, .19, tz * .041, 0, 0, 0, .1, .03, .006)]] }); };
    // one western toilet room (shared, or women only) with the toilet at the far end from its door
    const wRoom = (t, a, b, toEnd, o2 = {}) => { const dw = .6, sd = -1, R = room(t, a, b, sd, dw, toEnd > 0 ? b - dw / 2 - .19 : a + dw / 2 + .19, o2), e = toEnd > 0 ? a : b, dir = toEnd > 0 ? 1 : -1;
      toilet(R, e, dir, sd); const xb2 = toEnd > 0 ? b - .16 : a + .16; box(.18, .3, .14, 0xdcdad4, xb2, F + .15, R.Z(.09)); solid.push([xb2 - .1, xb2 + .1, ...R.zband(0, .18)]); // sanitary bin
      if (o2.women) { const xc = toEnd > 0 ? b - .21 : a + .21, xm = e + dir * .48; babyChair(R, xc, .86, sd, 0xf2e6e8, 0xe8a1b6); R.sign('ベビーチェア', xc, F + 1.37, .3); solid.push([xc - .2, xc + .2, ...R.zband(0, .2)]); // baby chair, past the grab bar and the call button
        box(.32, .44, .012, 0xdde5ea, xm, F + 1.57, R.Z(.006)); mirs.push({ q: { x: 0, y: 0, z: .008, w: .31, h: .43 }, M: MX(xm, F + 1.57, R.Z(.006), 0, sd > 0 ? Math.PI : 0) }); box(.3, .02, .1, 0xd9d4c8, xm, F + 1.31, R.Z(.05)); } // small mirror and shelf
      return R; };
    // men's room: wall-hung urinal with its sensor (flushes when you step away, or tap it), grab bars, call button
    const mRoom = (a, b, sd) => { const dw = .6, M = room('男性用トイレ', a, b, sd, dw, s > 0 ? a + .86 : b - .86), um = M.rm, UG = fixtures(), um4 = MX(um, F + .38, sd * WI, 0, sd > 0 ? Math.PI : 0), part = (g2, col, m2) => P.push([g2, col, m2 ? um4.clone().multiply(m2) : um4]);
part(UG.uo, ceramic); part(UG.ui, 0xf1f2f1); part(UG.hole, 0x6d7278, MX(0, UDR[1] + .004, UDR[2])); part(UG.hole, 0x1c1e21, MX(0, UDR[1] + .006, UDR[2], 0, 0, 0, .7, 1, .7)); part(BOXG0, 0xc4c8cd, MX(0, .635, .07, 0, 0, 0, .07, .022, .05)); // wall-hung urinal with a leaning oval rim, drain and the water spreader at the top
      box(.12, .07, .04, 0xc4c8cd, um, F + 1.2, M.Z(.02)); box(.05, .025, .006, 0x24262a, um, F + 1.2, M.Z(.042)); box(.01, .01, .006, 0xd8352a, um + .018, F + 1.2, M.Z(.044)); fx.push({ k: M.k, u: urinals.length, t: 'uflush', x: um, y: F + 1.2, z: M.Z(.05), r: .07 }); // flush sensor
      box(.55, .035, .035, chrome, um, F + 1.3, M.Z(.08)); for (const g of [-1, 1]) box(.035, .7, .035, chrome, um + g * .3, F + 1.0, M.Z(.12)); // grab bars round the urinal
      box(.4, .02, .14, 0xd9d4c8, um, F + 1.42, M.Z(.07)); box(.6, .004, .4, 0x9ea2a8, um, F + .012, M.Z(.3)); // shelf, drip tray
      box(.09, .09, .02, 0xd8352a, um + .42, F + 1.1, M.Z(.012)); M.sign('非常ボタン', um + .42, F + 1.21, .22); fx.push({ k: M.k, t: 'sos', x: um + .42, y: F + 1.1, z: M.Z(.02), r: .07 });
      urinals.push({ k: M.k, x: um, z: M.Z(.305), sd, y: F + .7, m: um4, lamp: [um, yc - .07, M.zc] }); solid.push([um - .36, um + .36, ...M.zband(0, .36)]); };
    // toilets on the passage side opposite the washroom: shared western toilet by the partition end, men's room by the doors (and on the Tokaido 16-car
    // sets, E5 and E7 a women-only toilet too: western toilets on one side, the men's room beside the washroom on the other)
    const wc = (women) => { const sd = -1, half = Lb / 2, pE = s > 0 ? x0 : x1, toward = s > 0 ? 1 : -1; // pE: partition end
      const A = s > 0 ? [x0, x0 + half] : [x1 - half, x1], B = s > 0 ? [x0 + half, x1] : [x0, x1 - half];
      wRoom('洋式トイレ', A[0], A[1], toward); if (women) { wRoom('女性専用トイレ', B[0], B[1], toward, { women: true }); const mL = 1.4, mA = s > 0 ? [x1 - mL, x1] : [x0, x0 + mL]; mRoom(mA[0], mA[1], 1); washroom(s > 0 ? x0 : x0 + mL, s > 0 ? x1 - mL : x1, 2, false); }
      else { mRoom(B[0], B[1], sd); washroom(x0, x1, 2, true); } void pE; };
    // washroom: one alcove per basin (washroom.js), open to the passage, with the curtain or the cords of its series; the walls between and beside the alcoves are closed
    const washroom = (a, b, nb, endWall = true) => { const pz = PZ(1), L2 = b - a, cell = L2 / nb, iw = Math.min(.98, cell - .072), D = WI - pz, cz = D < .9 ? .085 : .12, x = []; for (let k = 0; k < nb; k++) x.push(a + cell * (k + .5));
      const ed = [a, ...x.flatMap(c => [c - iw / 2, c + iw / 2]), b]; for (let k = 0; k < ed.length; k += 2) { const e0 = ed[k], e1 = ed[k + 1]; if (e1 - e0 > .004) wbox(e1 - e0, yc - F, .06, wcol, (e0 + e1) / 2, (F + yc) / 2, pz + .03); solid.push([e0 - (k ? 0 : .02), e1 + (k + 2 < ed.length ? 0 : .02), pz, WI + 1]); }
      wbox(L2, yc - F, .06, wcol, (a + b) / 2, (F + yc) / 2, WI + .08); if (endWall) { wbox(.06, yc - F, D, wcol, dE, (F + yc) / 2, (WI + pz) / 2); solid.push([dE - .04, dE + .04, pz, WI + 1]); } // the car's outer wall, and the wall on the vestibule side
      x.forEach(c => { const M = MX(c, F, WI, 0, Math.PI), O = alcove(key, iw, D, yc - F, { low: kind === 'mp' }), mul = m => M.clone().multiply(m); wbox(iw, yc - F - 1.95, .06, wcol, c, (F + 1.95 + yc) / 2, pz + .03);
        for (const e of [-1, 1]) box(.03, 1.95, .08, dtr, c + e * (iw / 2 - .005), F + .975, pz + .03); box(iw - .006, .03, .086, dtr, c, F + 1.943, pz + .03); box(iw, .012, .03, 0x3a3d41, c, F + 1.924, pz + cz); // frame of the opening, curtain rail
        for (const [g2, c2, m2] of O.wall) P.push([g2, c2, mul(m2)]); for (const [g2, c2, m2] of O.grain) fp('grain', g2, c2, mul(m2)); for (const [g2, c2, m2] of O.lamps) L.push([g2, c2, mul(m2)]); for (const q of O.prints) pfix.push({ ...q, m: mul(q.m) });
        for (const [g2, c2, m2] of O.chrome) CHR.push([g2, c2, mul(m2)]); for (const [g2, c2, m2] of O.ceramic) CER.push([g2, c2, mul(m2)]);
        const sp = new THREE.Vector3(...O.spout).applyMatrix4(M), w = { M, O, c, iw, room: null }; taps.push({ x: sp.x, y: sp.y, z: sp.z, w }); solid.push([c - iw / 2, c + iw / 2, WI - O.solid - .01, WI + 1]);
        if (!O.look.noren) { w.room = rooms.length; rooms.push({ t: '洗面所', curtain: true, a: c - iw / 2, b: c + iw / 2, z: pz + cz, w, k: rooms.length }); } wash.push(w); });
      marks.push({ x: (a + b) / 2, y: F + 2.06, z: pz - .002, ry: Math.PI, t: '洗面所' }); };
    // multipurpose toilet: wheelchair size, automatic door, toilet with fold-up bar, ostomate sink, baby chair, nappy table, basin
    const mpToilet = (a, b) => { const sd = -1, pz = PZ(sd), dw = 1.0, R = room('多機能トイレ', a, b, sd, dw, (a + b) / 2 + (s > 0 ? .25 : -.25), { auto: true, floor: 0xb9b4a8 }), e = s > 0 ? a : b, dir = s > 0 ? 1 : -1, x = v => e + dir * v;
      toilet(R, e, dir, sd); box(.05, .3, .07, chrome, x(.1), F + .66, R.zc + .3);
      folds.push({ k: R.k, n: 'bar', p: [x(.13), F + .72, R.zc + .3], ax: 'z', a: dir * 1.5, T: .7, parts: [[BOXG0, chrome, MX(dir * .3, 0, 0, 0, 0, 0, .6, .034, .034)], [BOXG0, chrome, MX(dir * .3, -.15, 0, 0, 0, 0, .6, .03, .03)], [BOXG0, chrome, MX(dir * .6, -.075, 0, 0, 0, 0, .034, .184, .034)]] }); // fold-up grab bar on the open side
      box(.42, .1, .34, ceramic, x(1.2), F + .74, R.Z(.19)); box(.3, .02, .24, 0xe3e3e0, x(1.2), F + .8, R.Z(.19)); box(.05, .6, .05, 0xc4c8cd, x(1.2), F + .4, R.Z(.06)); box(.03, .22, .03, chrome, x(1.32), F + 1.0, R.Z(.04)); // ostomate sink with its shower
      R.sign('オストメイト', x(1.2), F + 1.32, .3); solid.push([Math.min(x(.98), x(1.42)), Math.max(x(.98), x(1.42)), ...R.zband(0, .38)]);
      babyChair(R, x(1.72), .84, sd, 0xeee8d8, 0xf3d36b); R.sign('ベビーチェア', x(1.72), F + 1.34, .3); solid.push([Math.min(x(1.54), x(1.9)), Math.max(x(1.54), x(1.9)), ...R.zband(0, .2)]);
      const xs = x(b - a - .38), bl = basin({ ...washLook('N700S'), ht: .76, dc: .36, cz: .235, hf: .16, hb: .11 }, .54), BM = MX(xs, F, sd * WI, 0, sd > 0 ? Math.PI : 0), dz = bl.drain; for (const g2 of [bl.top, bl.bowl, bl.apron]) CER.push([g2, 0xf4f1ea, BM]); box(.5, .18, .3, 0xe4e0d6, xs, F + .5, R.Z(.15)); CHR.push([CYL0, 0xffffff, BM.clone().multiply(MX(0, .785, .075, 0, 0, 0, .017, .05, .017))], [CYL0, 0xffffff, BM.clone().multiply(MX(0, .815, .115, Math.PI / 2 + .1, 0, 0, .014, .1, .014))], [CYL0, 0xdfe2e5, BM.clone().multiply(MX(...dz, 0, 0, 0, .023, .004, .023))]); pfix.push({ c: 'drain', x: 0, y: 0, z: 0, w: .038, h: .038, m: BM.clone().multiply(MX(dz[0], dz[1] + .003, dz[2], -Math.PI / 2)) }); { const O = { spout: [0, .803, .162], throw: .015, b: bl, look: washLook('N700S') }, sp = new THREE.Vector3(...O.spout).applyMatrix4(BM); O.hit = floorAt(bl.bowl, 0, .177); taps.push({ x: sp.x, y: sp.y, z: sp.z, w: { M: BM, O } }); } // basin at wheelchair height
      box(.5, .7, .012, 0xdde5ea, xs, F + 1.35, R.Z(.006), .04); mirs.push({ q: { x: 0, y: 0, z: .008, w: .49, h: .69 }, M: MX(xs, F + 1.35, R.Z(.006), .04, 0) }); solid.push([xs - .28, xs + .28, ...R.zband(0, .46)]); // tilted mirror
      const xe = s > 0 ? b - .075 : a + .075, zz = sd * (pz + .38); box(.05, .56, .66, 0xd9d3c5, xe + dir * .012, F + 1.05, zz);
      folds.push({ k: R.k, n: 'nappy', p: [xe - dir * .022, F + .8, zz], ax: 'z', a: dir * 1.54, T: .9, solid: [Math.min(xe, xe - dir * .56), Math.max(xe, xe - dir * .56), zz - .32, zz + .32], parts: [[BOXG0, 0xe8e2d4, MX(-dir * .02, .26, 0, 0, 0, 0, .03, .52, .62)], [BOXG0, 0x9fb7a8, MX(0, .26, 0, 0, 0, 0, .014, .46, .54)], ...[-1, 1].map(e => [BOXG0, 0xe8e2d4, MX(dir * .012, .26, e * .295, 0, 0, 0, .04, .52, .03)]), [BOXG0, 0xe8e2d4, MX(dir * .012, .505, 0, 0, 0, 0, .04, .03, .62)], [BOXG0, 0x3a3d42, MX(dir * .009, .26, 0, 0, 0, 0, .006, .04, .5)], [BOXG0, 0xc9b88f, MX(-dir * .037, .28, 0, 0, 0, 0, .004, .3, .4)], [BOXG0, 0x6f7376, MX(-dir * .04, .47, 0, 0, 0, 0, .014, .03, .12)]] }); // nappy table, folded up on the end wall
      marks.push({ x: xe - dir * .06, y: F + 1.42, z: zz, ry: -dir * Math.PI / 2, t: 'おむつ交換台', w: .34 }); solid.push([Math.min(xe + dir * .05, xe - dir * .06), Math.max(xe + dir * .05, xe - dir * .06), sd * (pz + .7), -pz]);
      box(.09, .09, .02, 0xd8352a, x(.7), F + .45, R.Z(.012)); R.sign('呼出ボタン', x(.7), F + .57, .22); fx.push({ k: R.k, t: 'sos', x: x(.7), y: F + .45, z: R.Z(.02), r: .07 }); }; // low call button you can reach from the floor
    // 多目的室: a small lockable room with a couch that folds out into a bed, mirror and a folding seat for a helper; normally locked, the conductor opens it
    const mpRoom = (a, b) => { const sd = 1, pz = PZ(sd), dw = .9, R = room('多目的室', a, b, sd, dw, (a + b) / 2, { lock: true, floor: 0x8f939a }), L2 = b - a - .16, xm2 = (a + b) / 2, dc = Math.min(.5, R.dep - .47), zh = Math.min(.78, R.dep - .26), ex = Math.min(.33, R.dep - dc - .14); // couch, helper's seat and bed as deep as the room allows
      box(L2, .34, dc, 0x4f545c, xm2, F + .17, R.Z(dc / 2 + .02)); box(L2 - .04, .1, dc - .02, 0x3f6189, xm2, F + .4, R.Z(dc / 2 + .02)); // couch base and cushion
      box(L2 - .04, .52, .1, 0x3f6189, xm2, F + .72, R.Z(.1), -sd * .18); for (const e of [a + .1, b - .1]) box(.08, .2, dc, 0x4f545c, e, F + .55, R.Z(dc / 2 + .02)); // backrest (lies flat to make the bed), arms
      { const tz = -sd, w = L2 - .2; folds.push({ k: R.k, n: 'bed', p: [xm2, F + .35, R.Z(dc + .02)], ax: 'x', a: -tz * Math.PI / 2, T: 1.1, solid: [a + .1, b - .1, ...R.zband(0, dc + .03 + ex)], parts: [[BOXG0, 0x3f6189, MX(0, -ex / 2, tz * .06, 0, 0, 0, w, ex, .08)], [BOXG0, 0x4f545c, MX(0, -ex / 2, tz * .012, 0, 0, 0, w, ex, .02)], ...[-1, 1].map(e => [BOXG0, 0x8d9094, MX(e * (w / 2 - .08), .03 - ex, -tz * .165, 0, 0, 0, .04, .03, .33)]), [BOXG0, 0x23262a, MX(0, -.03, tz * .102, 0, 0, 0, .12, .02, .006)]] }); } // the front of the couch swings up on its legs and makes it a bed
      box(.3, .08, .2, 0xe8e4da, a + .32, F + .5, R.Z(.18)); R.sign('ベッドになります', xm2, F + 1.2, .4); // pillow
      box(.012, .55, .38, 0xdde5ea, a + .035, F + 1.35, R.Z(.62)); box(.05, .05, .05, 0x9a9690, b - .04, F + 1.65, R.Z(.6)); // mirror, coat hook
      box(.04, .32, .36, 0x4f545c, b - .045, F + 1.1, R.Z(zh)); box(.03, .1, .3, 0x6f7376, b - .04, F + .44, R.Z(zh));
      folds.push({ k: R.k, n: 'help', p: [b - .055, F + .47, R.Z(zh)], ax: 'z', a: 1.54, T: .7, solid: [b - .5, b, ...R.zband(zh - .2, zh + .2)], parts: [[BOXG0, 0x4f545c, MX(-.026, .2, 0, 0, 0, 0, .03, .4, .38)], [BOXG0, 0x3f6189, MX(.003, .2, 0, 0, 0, 0, .03, .36, .34)]] }); // helper's seat, folded up on the wall
      solid.push([a, b, ...R.zband(0, dc + .06)], [b - .12, b, ...R.zband(zh - .23, zh + .22)]);
      seats.push({ x: xm2, z: R.Z(.28), room: R.k, px: xm2, pz: R.Z(.26), yaw: Math.PI / 2, ux: xm2, uz: R.Z((dc + R.dep) / 2), bb: [a + .1, b - .1, ...R.zband(0, dc), .8] });
      marks.push({ x: (R.d1 + b - .06) / 2, y: F + 1.5, z: pz - .002, ry: Math.PI, t: 'ご利用は乗務員へ', w: Math.min(.36, b - R.d1 - .15) }); }; // whole on the strip of wall beside the door
    if (kind === 'wc' || kind === 'wcw') wc(kind === 'wcw');
    else { mpToilet(x0, x1); const xr = s > 0 ? x0 + Lb * .55 : x1 - Lb * .55; if (s > 0) { mpRoom(x0, xr); washroom(xr, x1, 1); } else { washroom(x0, xr, 1); mpRoom(xr, x1); } } };
  // vestibule: floor, plain walls with the side door openings, a gangway opening in the end wall
  const doors = doorDefs(key, lead).filter(d => d.side > 0).map(d => { const tail = nose === -1; return { x: tail ? -d.xc : d.xc, w: d.w, sl: tail ? -d.sl : d.sl }; });
  const vW = pal.deckWall || pal.wall, binsAt = [], vest = (x0, x1, endX) => { const xm = (x0 + x1) / 2; box(x1 - x0, .04, 2 * WI + .1, dfl, xm, F - .02, 0); box(x1 - x0, .04, 2 * WI, o.lit && pal.deckCeil || pal.ceil, xm, yc - .05, 0);
    if (o.lit) for (const k of [-1, 0, 1]) spot(xm + k * (x1 - x0) * .32, 0);
    else lamp(x1 - x0 - .3, .02, .3, 0xfffaf0, xm, yc - .08, 0);
    for (const s of [-1, 1]) { let a0 = x0; for (const d of doors) { const a = d.x - d.w / 2, b = d.x + d.w / 2; if (b < x0 || a > x1) continue; if (a > a0) wbox(a - a0, yc - F, .06, vW, (a0 + a) / 2, (F + yc) / 2, s * (WI + .03)); wbox(d.w, yc - F - 1.95, .06, vW, d.x, (F + 1.95 + yc) / 2, s * (WI + .03));
        for (const e of [a, b]) { box(.04, 1.8, .13, dtr, e, F + .9, s * (WI + .04)); box(.04, .15, .09, dtr, e, F + 1.875, s * (WI + .02)); } box(d.w + .08, .044, .09, dtr, d.x, F + 1.966, s * (WI + .02)); box(d.w - .04, .03, .22, 0x9ea2a8, d.x, F + .01, s * (WI + .08)); // the frame stands 2.5 cm proud of the wall: two faces in one plane flicker
        if (pal.doorPost) { const P0 = pal.doorPost, z = s * (WI - .008), t = .02, top = 2.03; for (const e of [-1, 1]) { const x = d.x + e * (d.w / 2 + .115); box(.19, top, t, P0, x, F + top / 2, z); box(.062, .92, .004, 0x0c0b0b, x, F + 1.14, s * (WI - .0195)); for (const k of [-1, 1]) box(.02, .03, .045, 0x8f9397, x, F + 1.14 + k * .42, s * (WI - .035)); P.push([CYL0, 0xc9cdd1, MX(x, F + 1.14, s * (WI - .055), 0, 0, 0, .014, .9, .014)]); } box(d.w + .06, top - 1.985, t - .002, P0, d.x, F + (1.985 + top) / 2, z); } /* E7: dark posts and lintel round the door, a rail in a slot on either side */
        else box(.03, 1.1, .03, 0xc4c8cd, d.x + (a < xm ? -1 : 1) * (d.w / 2 + .12), F + 1.0, s * (WI - .04)); a0 = b; }
      if (x1 > a0) wbox(x1 - a0, yc - F, .06, vW, (a0 + x1) / 2, (F + yc) / 2, s * (WI + .03)); }
    // end wall with the gangway opening, rubber bellows ribs through to the next car
    const gw = .9, gh = 1.95, eS = Math.sign(endX); wbox(.1, yc - F, WI - gw / 2, vW, endX, (F + yc) / 2, -(WI + gw / 2) / 2); wbox(.1, yc - F, WI - gw / 2, vW, endX, (F + yc) / 2, (WI + gw / 2) / 2); wbox(.1, yc - F - gh, gw + .006, vW, endX, (F + gh + yc) / 2, 0);
    for (let k = 0; k < 4; k++) { const gx = endX + eS * (.07 + k * .06); for (const s of [-1, 1]) box(.035, gh + .1, .08, 0x26282c, gx, F + gh / 2, s * (gw / 2 + .04)); box(.035, .08, gw + .16, 0x26282c, gx, F + gh + .04, 0); }
    box(.3, .02, gw, 0x8e9196, endX + eS * .15, F, 0); for (const s of [-1, 1]) box(.3, gh + .1, .02, 0x1c1d20, endX + eS * .15, F + gh / 2, s * (gw / 2 + .09)); box(.3, .02, gw + .2, 0x1c1d20, endX + eS * .15, F + gh + .09, 0);
    frames.push(b => gangway(b, key, MX(endX - eS * .05, F, 0, 0, -eS * Math.PI / 2), gw, gh));
    solid.push([Math.min(endX, endX + eS * .4) - .06, Math.max(endX, endX + eS * .4) + .06, -WI - 1, -gw / 2], [Math.min(endX, endX + eS * .4) - .06, Math.max(endX, endX + eS * .4) + .06, gw / 2, WI + 1]);
    if (o.vend === eS) { const xvm = endX - eS * .4; box(.62, 1.83, .6, 0x2a3442, xvm, F + .915, -WI + .3); vends.push({ x: xvm, y: F + 1.05, z: -WI + .61 }); solid.push([xvm - .32, xvm + .32, -WI - 1, -WI + .62]); }
    // the waste bin (bin.js), in the wall between the saloon end and the side door; on the end cars the wider piece of wall past the door
    const dn = doors.find(d => d.x > x0 && d.x < x1), inn = endX > 0 ? x0 : x1, W2 = .8, near = !dn || Math.abs(dn.x - inn) - dn.w / 2 > W2 + .16, bx = near ? inn + eS * .02 : endX - eS * .05, d2 = near ? eS : -eS, bw0 = Math.min(bx, bx + d2 * W2), Q = deckBin(key, W2, yc - F, d2, { wall: vW, trim: dtr, cls }), QM = MX(bw0, F, -WI);
    for (const [g2, c2, m2] of Q.body) (Q.oak || pal.grain) ? fp(Q.oak || pal.grain === 1 ? 'grain' : pal.grain, g2, c2, QM.clone().multiply(m2)) : P.push([g2, c2, QM.clone().multiply(m2)]); for (const [g2, c2, m2] of Q.paint) P.push([g2, c2, QM.clone().multiply(m2)]); for (const [g2, c2, m2] of Q.chrome) CHR.push([g2, c2, QM.clone().multiply(m2)]); for (const q of Q.prints) pfix.push({ ...q, m: QM.clone().multiply(q.m) });
    solid.push([bw0 - .02, bw0 + W2 + .02, -WI - 1, -WI + Q.solid]); binsAt.push({ x: bw0 + W2 / 2, w: W2, s: eS, mv: Q.mv, m: QM }); };
  yield; if (nose !== 1) { vest(xv, h, h); yield; facBlock(xvP, xv, 1, o.pE); yield; partition(xvP, -1); }
  yield; if (nose !== -1) { vest(-h, -xv, -h); yield; facBlock(-xv, -xvN, -1, o.nE); yield; partition(-xvN, 1); } yield;
  let crew = null; if (lead) { // bulkhead with the crew door: it opens by itself when you walk up, and the cab is behind it
    const xw = nose === 1 ? xn : -xn, t = nose, xm = xw + t * .06, dw = .68, z0 = zAis - dw / 2, z1 = zAis + dw / 2, dh = F + 1.95, cw = cabWall(key);
    for (const [a, b, y0, y1] of [[-WI - .05, z0, F - .1, yc], [z1, WI + .05, F - .1, yc], [z0, z1, dh, yc]]) { box(.1, y1 - y0, b - a, pal.part, xm - t * .01, (y0 + y1) / 2, (a + b) / 2); box(.02, y1 - y0 + (y1 === yc ? .5 : 0), b - a, cw, xw + t * .115, (y0 + y1) / 2 + (y1 === yc ? .25 : 0), (a + b) / 2); }
    for (const z of [z0, z1]) box(.15, 1.95, .03, 0xb7bbc1, xm, F + .975, z); box(.15, .03, dw, 0xb7bbc1, xm, dh, zAis); box(.3, .02, dw, 0x8e9196, xm, F - .004, zAis);
    const bx = [Math.min(xw, xw + t * .13), Math.max(xw, xw + t * .13)]; solid.push([...bx, -WI - 1, z0], [...bx, z1, WI + 1]); crew = { x: xw - t * .03, z: zAis, w: dw, t };
    const ex = cabEx(key); for (const [a, b, c, d] of CABSOL) solid.push(t > 0 ? [ex - d, ex - c, a - CABX, b - CABX] : [c - ex, d - ex, CABX - b, CABX - a]);
    walls.push({ x: xw, s: -t, dw, front: t > 0 }); marks.push({ x: xw - t * .017, y: F + 1.64, z: zAis + (zAis > 0 ? -1 : 1) * .62, ry: -t * Math.PI / 2, t: '乗務員室', w: .3 }); }
  // the saloon ends, sealed between ceiling and racks above the partitions and between floor and seats below: nothing of the world shows through
  const geo = yield* mergeG(P, o.lit ? surfOf : null), lgeo = L.length ? merge(L) : null; yield; const fab = Object.entries(FPk).map(([k, parts]) => [k, mergeUV(parts, k)]); const part = G => cutX(G, xa, xb), [geoS, geoD] = part(geo), fabD = []; /* saloon and decks apart: standing in a deck, its walls are drawn first (deckFirst) */ for (const q of fab) { const d = part(q[1]); q[1] = d[0]; if (d[1]) fabD.push([q[0], d[1]]); }
  for (const q of gsign) { const x = q.x + q.s * .16, inB = (b, z) => x > b[0] && x < b[1] && z + .2 > b[2] && z - .2 < b[3], hid = z => solid.some(b => inB(b, z)) || rooms.some(R => inB([R.r0, R.r1, R.sd > 0 ? PZ(1) : -9, R.sd > 0 ? 9 : -PZ(-1)], z)) || wash.some(w => inB([w.c - w.iw / 2 - .06, w.c + w.iw / 2 + .06, PZ(1), 9], z)); if (hid(q.z)) { const o = 2 * zAis - q.z; if (!hid(o)) q.z = o; else { q.z = zAis; q.top = 1; } } } // a room right behind the door would hide the sign: the other side, else above the door
  yield; const TR = yield* trimG({ key, cls, lit: !!o.lit, floor: key === 'N700K' && o.fab === 'gold' ? 'fKr' : null, F, WI, xa, xb, yc, yr, zr, zA1, zB0, zAis, wins, wy0, wy1, ww, ab, sw, pitch, dw: .86, sl: DSL, walls, seed: Math.floor(hsh(xa * 3.1 + xb * 7.7 + (o.seat || 0) % 97) * 1e6) + 3, zc: [...Array(ab[0]).keys()].map(i => zA0 + .025 + sw * (i + .5)).concat([...Array(ab[1]).keys()].map(i => zB0 + .025 + sw * (i + .5))), extra: b => frames.forEach(f => f(b)) });
  yield; const glg = new THREE.BufferGeometry(); { const p = [], u = [], ix = []; for (const [x, y, z, w, hh, s] of GL) { const k = p.length / 3, f = s > 0 ? -1 : 1; p.push(x - f * w / 2, y - hh / 2, z, x + f * w / 2, y - hh / 2, z, x + f * w / 2, y + hh / 2, z, x - f * w / 2, y + hh / 2, z); u.push(0, 0, 1, 0, 1, 1, 0, 1); ix.push(k, k + 1, k + 2, k, k + 2, k + 3); } glg.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); glg.setAttribute('uv', new THREE.Float32BufferAttribute(u, 2)); glg.setIndex(ix); }
  const v = { ck, skey: key, dw: winOf(key).dw, TR, blinds, wood: LK.k === '800', glg, rowsets: [...rowsets.values()], ...(cls === 'gran' ? { rackY: -9 } : null), /* Gran Class has closed bins, no bag shows */ geo: geoS, lgeo, fab, gl: GL, solid, seats, parts, doors, pas: [o.pE && xv, o.nE && -xv].filter(Boolean), WI, zAis, xa, xb, cls, pal, gsign, marks, vends, folds: folds.concat(TR.hats.map(q => hat(q, BOXG0, MX))), bins: binsAt, rooms, dsol, pz: PZ(1), fx, bowls, urinals, taps, wash, mirs, chr: CHR.length ? bake(CHR) : null, cer: CER.length ? bake(CER) : null, geoD, fabD, trD: cutX(TR.geo, xa, xb), crew, pfix: pfix.length ? quads(pfix) : null, plit };
  if (IN_.cache.has(ck)) return IN_.cache.get(ck); IN_.cache.set(ck, v); return v; }
const INM = new THREE.MeshLambertMaterial({ vertexColors: true }), INL = new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false }),
  ING = new THREE.MeshBasicMaterial({ color: 0x9fb6c6, transparent: true, opacity: .1, depthWrite: false }), INDR = new THREE.MeshStandardMaterial({ color: 0xc4c9d0, roughness: .55, metalness: .15 }), INDR2 = new THREE.MeshStandardMaterial({ color: 0xa9b4c2, roughness: .55, metalness: .15 }),
  INCH = new THREE.MeshStandardMaterial({ color: 0xd2d5da, roughness: .3, metalness: .7 }), INGR = new THREE.MeshStandardMaterial({ color: 0x3a3f45, roughness: .7 }), INDG = new THREE.MeshStandardMaterial({ color: 0x14181c, transparent: true, opacity: .5, roughness: .12, metalness: .2, depthWrite: false, side: THREE.DoubleSide }), INGD = new THREE.MeshStandardMaterial({ color: 0xc9d7df, transparent: true, opacity: .22, roughness: .1, metalness: .1, depthWrite: false, side: THREE.DoubleSide });
// doors of the deck rooms: plain metal, or per series (E7: black toilet doors, the 多目的室 in white woodgrain)
const DDM = {}; function deckDoorMat(pal, R) { if (!pal.wcDoor && !pal.deckWall) return R.lock ? INDR2 : INDR; const tx = R.lock && pal.deckWall && pal.grain ? pal.grain === 1 ? 'grain' : pal.grain : '', col = tx ? pal.deckWall : pal.wcDoor || 0xc4c9d0, k = tx + col;
  return DDM[k] || (DDM[k] = new THREE.MeshStandardMaterial(tx ? { color: col, map: fabTex(tx), roughness: .6 } : { color: col, roughness: .5, metalness: .12 })); }
// the LED board above the saloon doors (orange on black like the real ones): train and destination, then the next stop, then the time, each shown whole
function ledBoard(tr) { if (IN_.led && IN_.led.tr === tr) return IN_.led; const c = document.createElement('canvas'); c.width = 768; c.height = 132; const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  IN_.led = { tr, c, g: c.getContext('2d'), t, txt: '', two: /^E/.test(tr.ser) }; return IN_.led; } // JR East trains: two lines in colour; the N700 family, 500 and 800: one large orange line
function ledText(tr, p) { const L = ledBoard(tr), last = tr.st[tr.st.length - 1][0], nx = p && p.stop ? `ただいま ${p.stop}` : p && p.ni != null ? `次は ${tr.st[p.ni][0]}` : '',
    pages = [`${tr.kana} ${tr.no}号  ${last} 行`, nx, `ただいまの時刻 ${SK.hm(SK.simSec())}`].filter(Boolean).slice(L.two ? 1 : 0), s = pages[Math.floor(performance.now() / 4500) % pages.length];
  if (s === L.txt) return; L.txt = s; const { g, c } = L, W = c.width, H = c.height; g.fillStyle = '#060606'; g.fillRect(0, 0, W, H); g.textAlign = 'center'; g.textBaseline = 'middle';
  if (L.two) { g.fillStyle = '#7dff9a'; fitText(g, `${tr.kana}  ${tr.no}号  ${last}行`, W / 2, H * .28, W * .96, 58); g.fillStyle = '#f2ecff'; fitText(g, s, W / 2, H * .76, W * .96, 58); } else { g.fillStyle = '#ffa21e'; fitText(g, s, W / 2, H * .53, W * .95, 92); }
  g.fillStyle = 'rgba(0,0,0,.42)'; for (let x = 0; x < W; x += 4) g.fillRect(x, 0, 1, H); for (let y = 0; y < H; y += 4) g.fillRect(0, y, W, 1); L.t.needsUpdate = true; } // the dots of the real boards
// a line of text that always fits its place: the letters get smaller until they do (fonts are wider on some phones), never cut off
function fitText(g, s, x, y, max, px, weight = 'bold') { for (; px > 8; px--) { g.font = `${weight} ${px}px sans-serif`; if (g.measureText(s).width <= max) break; } g.fillText(s, x, y); }
function greenSign() { if (IN_.gs) return IN_.gs; const c = document.createElement('canvas'); c.width = 1024; c.height = 512; const g = c.getContext('2d'); g.scale(2, 2); g.fillStyle = '#f4f1ea'; g.fillRect(0, 0, 512, 256);
  g.fillStyle = '#1e8a3c'; for (const [dx, dy] of [[-1, 0], [1, 0], [0, -1], [0, 1]]) { g.beginPath(); g.arc(104 + dx * 34, 116 + dy * 34, 34, 0, Math.PI * 2); g.fill(); } g.fillRect(100, 116, 8, 78);
  g.fillStyle = '#1d2a3a'; g.textAlign = 'center'; g.textBaseline = 'middle'; fitText(g, 'グリーン車', 340, 108, 284, 56); fitText(g, 'Green Car', 340, 172, 284, 38, '');
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return (IN_.gs = t); }
function facSign(t) { IN_.fs = IN_.fs || {}; if (IN_.fs[t]) return IN_.fs[t]; const c = document.createElement('canvas'); c.width = 1024; c.height = 256; const g = c.getContext('2d'); g.scale(4, 4);
  g.fillStyle = /非常|呼出/.test(t) ? '#c8281e' : /女性/.test(t) ? '#c4426c' : /多機能|多目的|車いす|乗務員|オストメイト|ベビー|おむつ|ベッド/.test(t) ? '#1f5fae' : '#2d3440'; g.fillRect(0, 0, 256, 64); g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; fitText(g, t, 128, 34, 236, t.length > 7 ? 26 : 30);
  const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8; return (IN_.fs[t] = tx); }
function vendTex() { if (IN_.vt) return IN_.vt; const c = document.createElement('canvas'); c.width = 512; c.height = 1024; const g = c.getContext('2d'); g.scale(4, 4); g.fillStyle = '#e9edf1'; g.fillRect(0, 0, 128, 256);
  g.fillStyle = '#1f5fae'; g.fillRect(0, 0, 128, 26); g.fillStyle = '#fff'; g.font = 'bold 15px sans-serif'; g.textAlign = 'center'; fitText(g, 'つめた～い', 64, 18, 112, 15);
  const cols = ['#c8102e', '#1f7a3a', '#f2a900', '#6b3a1f', '#1f5fae', '#e8e8e8']; for (let r = 0; r < 3; r++) for (let k = 0; k < 5; k++) { g.fillStyle = '#cfd6dc'; g.fillRect(8 + k * 23, 34 + r * 46, 20, 38); g.fillStyle = cols[(r * 5 + k * 2) % 6]; g.fillRect(12 + k * 23, 38 + r * 46, 12, 26); g.fillStyle = '#2a2d31'; g.fillRect(12 + k * 23, 66 + r * 46, 12, 4); }
  g.fillStyle = '#2a2d31'; g.fillRect(14, 176, 100, 22); g.fillStyle = '#7ee08a'; fitText(g, 'IC ・ 現金', 64, 191, 92, 13, ''); g.fillStyle = '#1b1d20'; g.fillRect(20, 214, 88, 30);
  const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8; return (IN_.vt = tx); }
function carNoSign(no, lk) { const c = document.createElement('canvas'); c.width = c.height = 384; const g = c.getContext('2d'), n = lk.plate === 'n', hex = '#' + lk.arch.toString(16).padStart(6, '0'); g.scale(4, 4); g.fillStyle = hex; g.fillRect(0, 0, 96, 96); if (!n) { g.fillStyle = '#6c7274'; g.fillRect(4, 4, 88, 88); } g.fillStyle = '#f4f2ec'; g.textAlign = 'center'; g.textBaseline = 'middle'; fitText(g, no, 48, 52, 84, 80); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
// seats within a few metres of you are drawn in full, all others simplified; x is where you are along this car
const SEATBS = new THREE.Sphere(new THREE.Vector3(0, IFY + .7, 0), 14), SEATR = 5.4, _sm = new THREE.Matrix4();
function seatLod(I, x, z = 0, k = 1) { const R0 = SEATR * k * Math.max(.67, QL().lod) * Math.max(1, ZM.L.car.c), R = Math.sqrt(Math.max(0, R0 * R0 - z * z)); /* z: how far to the side of the car you stand, on a platform */ /* the simplified seats carry the same things and look alike from here on */ if (I.lx != null && Math.abs(I.lr - R) < .3 && Math.abs(x - I.lx) < .35) return; I.lx = x; I.lr = R; for (const r of I.rows) { let a = 0, b = 0; for (const [q, xi] of r.q.xs.map((q, k) => [q, k]).sort((a, b) => Math.abs(a[0] - x) - Math.abs(b[0] - x))) { /* the nearest first: what they hide is then never coloured */ if (I.mv.live.size && I.mv.live.has(r.q.id + ':' + xi)) continue; _sm.makeTranslation(q, IFY, 0); Math.abs(q - x) < R ? r.near.setMatrixAt(a++, _sm) : r.far.setMatrixAt(b++, _sm); } r.near.count = a; r.far.count = b; r.near.visible = a > 0; r.far.visible = b > 0; r.near.instanceMatrix.needsUpdate = r.far.instanceMatrix.needsUpdate = true; } }
let LGM = null; const ledGlow = () => { LGM = LGM || new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexShader: 'varying vec2 u; void main() { u = uv * 2. - 1.; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: 'varying vec2 u; void main() { vec2 d = max(abs(u) - vec2(.42, .1), 0.) / vec2(.58, .9); float k = 1. - min(1., length(d)); gl_FragColor = vec4(vec3(1., .42, .06) * k * k * .13, 1.); }' }); const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), LGM); m.renderOrder = 4; return m; }; // the characters of the board throw a little orange light round them
function litKind(q, m) { const tl = m.userData.tl ? { u: { cTl: { value: m.userData.tl / .27 } } } : undefined; if (q.userData.car) return [q.userData.car, tl]; if (m === INM) return ['body']; if (m.isMeshStandardMaterial) return [m.metalness > .3 ? 'steel' : 'plain']; if (m.userData.blind) return ['blind']; return [q.geometry.attributes.fb ? (q.isInstancedMesh || m.userData.u ? 'cloth' : 'trim') : 'plain', tl]; }
// The new light goes on in one go once everything it needs has arrived and its shaders are ready: until then the car keeps the plain light, and nothing stops for it
const LITI = new Set(), LSH = { m: null }; function litCar(I) { LITI.add(I); if (!LITE.ready || !cabCam) return; if (LITE.go) { const cab = CAB && CAB.G.parent === I.g ? CAB.G : null; if (cab) I.g.remove(cab); /* the driver's cab hangs in the end car while you walk there, but keeps its own surfaces: swapped, its window glass turned solid black for good */ litTree(I.g, litKind); if (cab) I.g.add(cab); for (const q of I.sd || []) if (q.gp) q.gp.material = litGlass(); if (!I.gl) { I.gl = new THREE.Mesh(I.v.glg, litGlass()); I.gl.renderOrder = 3; I.g.add(I.gl); } return; } if (LITE.cmp || !liteHas(I.v.ck)) return; LITE.cmp = true;
  const Q = [], had = new Set(), add = (q, c) => { const k = c.uuid + !!q.isInstancedMesh; if (had.has(k)) return; had.add(k); Q.push(q.isInstancedMesh ? new THREE.InstancedMesh(q.geometry, c, 1) : new THREE.Mesh(q.geometry, c)); }; for (const [q, c] of litTree(I.g, litKind, [])) add(q, c); const r = I.rows[0]; if (r) { const m = partMat(r.q.row.mat), q = new THREE.Mesh(r.near.geometry, m); add(q, carMat(m, ...litKind(q, m))); } LSH.m = shades(); add({ geometry: LSH.m.geometry }, LSH.m.material); add({ geometry: I.v.glg }, litGlass());
  (async () => { for (const m of Q) { const P = new THREE.Group(); m.frustumCulled = false; P.add(m); try { await inTurn(P, cabCam, cabScene); const p = renderer.properties.get(m.material).currentProgram; if (p) { p.getUniforms(); p.getAttributes(); } } catch (e) { console.warn('carlight', e); } await new Promise(f => setTimeout(f, 30)); } /* one shader at a time */ LITE.go = true; cabScene.add(LSH.m); for (const i of LITI) litCar(i); })(); }
const folkMats = g => g.traverse(q => { const m = q.material; if (m && (m.isMeshLambertMaterial || m.isMeshStandardMaterial)) folkLit(m); });
// what the inside gets from outside right now, for the cars whose light is worked out
const LTW = { sky: new THREE.Vector3(), sunW: new THREE.Vector3(), sunC: new THREE.Vector3(), tube: [0, 0, 0], roof: 0, near: 0, dim: 1, lf: 1, t: 0, r1: 0 };
function litFrame(L, H, V, dt, lf, nt, stop) { if (!LITE.on) return; if (!L.length) return liteOff(); const W = LTW, now = performance.now(); W.sky.copy(RU.uSky.value); W.sunW.copy(RU.uSunW.value); W.sunC.copy(RU.uSunC.value);
  if (now - W.t > 300) { W.t = now; W.r1 = [...DRESSES].some(f => f.g.parent && f.under(camera.position.x, camera.position.z)) || FT.on && FT.roof ? 1 : 0; for (const q of L) litCar(q.I); if (IN_.st || FT.S) { const S = FT.on ? FT.S : IN_.st; if (S && S.cs) liteWant([0, 1, -1, 2, -2].filter(k => S.cs.list[S.ci + k]).map(k => carKey(S.cs, S.ci + k, S.tr))); } }
  W.roof += (W.r1 - W.roof) * ez(dt, 3); W.near += ((stop ? 1 : 0) - W.near) * ez(dt, 1.2); W.lf = lf; W.dim = CRX.dim ? Math.max(.12, INL.color.r / Math.max(.01, CRX.inl.r)) : 1; const t = W.roof * (.10 + .12 * nt); W.tube[0] = t; W.tube[1] = t * .99; W.tube[2] = t * .95; const S = FT.on ? null : IN_.st; liteFrame(L, H, W, S && L[0].I !== S.I ? [] : S ? [...RID.PLACES, [V.x, IFY, V.z, S.seat != null, S.yaw]] : RID.PLACES, V, dt); }
// the trains whose cars have light worked out beforehand (carlight.js, tools/carlight): series and how many cars
const LITSETS = { N700S: [16], N700K: [8], N700KM: [6], E7: [12], 800: [6], E5: [10], E8: [7], E6: [7], 500: [8], all: false }, litSet = (key, n) => LITE.on && (LITSETS.all || (LITSETS[key] || []).includes(n)), carKey = (cs, i, tr) => { const c = carOpts(cs, i, tr); return salKey(cs.key, c.nose, c.cls, c.o); };
// what one car of a train is like inside: which end it is, its number, class and fittings
function carOpts(cs, i, tr) { const n = cs.list.length, nose = i === 0 ? 1 : i === n - 1 ? -1 : 0, no = carNoOf(tr, n, i), f = carFac(cs.key, n, no), hiS = carNoOf(tr, n, 0) === 1 ? -1 : 1;
  let pE = hiS > 0 ? f.hi : f.lo, nE = hiS > 0 ? f.lo : f.hi; if (nose === 1 && pE) { nE = nE || pE; pE = null; } if (nose === -1 && nE) { pE = pE || nE; nE = null; }
  const o = { pE, nE, vend: f.vend ? (nose === 1 ? -1 : 1) : 0, ab2: f.ab2, seat: f.seat, alt: f.alt, fab: f.fab, head: f.head, kit: f.kit, gHead: f.gHead, carpet: f.carpet, wheel: pE === 'mp' ? 1 : nE === 'mp' ? -1 : 0, lit: litSet(cs.key, n) }; for (const k in o) if (!o[k]) delete o[k];
  return { nose, no, cls: carClass(cs.key, n, no), o }; }
// ---------- looking into the cars from outside (shell.js) ----------
// the places of the seats, doors and windows as saloon() puts them, without building anything: for cars nobody has been in
const LAY = new Map(); function carLay(key, nose, cls, o) { const ck = key + '|' + nose + '|' + cls + '|' + JSON.stringify(o); let v = LAY.get(ck); if (v) return v; const [Wd] = DIM[key] || DIM.N700S, WI = Wd / 2 - .15, mini = Wd < 3.1, BL = { wc: 2.8, wcw: 2.8, mp: 2.7 }, xv = 9.6, xn = cabEx(key) - CABZ - .12, xvP = xv - (o.pE ? BL[o.pE] : 0), xvN = xv - (o.nE ? BL[o.nE] : 0), xa = nose === -1 ? -xn : -xvN, xb = nose === 1 ? xn : xvP;
  const ab = cls === 'gran' ? [2, 1] : cls === 'g' || mini || key === '800' || o.ab2 ? [2, 2] : [3, 2], sw = cls === 'gran' ? .62 : cls === 'g' ? (mini ? .48 : .55) : key === '800' || o.ab2 ? .5 : mini ? .43 : .44, pitch = cls === 'gran' ? 1.3 : cls === 'g' ? 1.16 : 1.04, bA = ab[0] * sw + .05, bB = ab[1] * sw + .05, zA0 = -WI + .05, zB0 = WI - .05 - bB, seats = [], rows = [];
  for (let x = xa + (nose === -1 ? .95 : .62); x + .32 < xb - (nose === 1 ? .5 : 0); x += pitch) rows.push(x); const wrow = o.wheel ? (o.wheel > 0 ? rows[rows.length - 1] : rows[0]) : null; rows.forEach((x, r) => { for (const [n, z0, c0] of [[ab[0], zA0, 0], [ab[1], zB0, ab[0]]]) if (c0 === 0 || x !== wrow) for (let i = 0; i < n; i++) seats.push({ x, z: z0 + .05 / 2 + sw * (i + .5), r, c: c0 + i }); });
  const D = doorDefs(key, nose !== 0).filter(d => d.side > 0).map(d => ({ x: nose === -1 ? -d.xc : d.xc, w: d.w })), parts = [], xs = [...(nose !== 1 ? [xvP] : []), ...(nose !== -1 ? [-xvN] : [])]; for (const x of xs) parts.push({ x });
  const L = seatLook(key, cls, o), c = SEATC[L.kit] || SEATC[L.k] || [L.col || o.seat || ipal(key).seat, 0xf1efe9], ex = (CL - .5) / 2 - (DIM[key] || DIM.N700S)[2] + .5, wx = rows.map(x => x + .08), hw = winOf(key).w + .1, vis = nose ? wx.filter(x => x * nose + hw < ex) : wx, bl = []; // on the nose there are no windows
  rows.forEach((x, r) => { for (const s of [-1, 1]) if (hsh((x + .08) * 7.1 + s * 3) < .35) bl.push([r, s > 0 ? 1 : 0, .12 + hsh((x + .08) * 3.3 + s) * .35]); });
  v = { seats, doors: D, parts, WI, zAis: (zA0 + bA + zB0) / 2, xa, xb, cls, rows, wx: vis, bl, r0: nose === -1 ? wx.length - vis.length : 0, W: [vis[0] ?? 0, pitch, vis.length], S: [ab[0] * 1e4 + ab[1] * 1e3 + Math.round(sw * 1000), c[0], c[1]] }; LAY.set(ck, v); return v; }
// colour of the cloth and of the headrest as the modelled seats show them (seats/): seen through the windows from outside
const SEATC = { N700S: [0x1c62c4, 0xf2f0ea], N700Sg: [0x3e231b, 0xf0ede6], 'KM:C': [0x4a4644, 0xbd9466], 'KM:G': [0x4f6030, 0xb98f60], 'KM:B': [0xa58f5e, 0xc09a70], KMn: [0xc4980e, 0xb98a62], N700Kn: [0x8e2422, 0xd9b08a], N700Kr: [0x8d6224, 0xc79a72], N700Kg: [0x202c48, 0xcfc3a6], 500: [0x6246a4, 0xf2f0ea], 800: [0xa83226, 0xd9c39a], '800:red': [0xc5472c, 0xe6d8bc], '800:check': [0x9a5a50, 0xd9c39a], '800:hide': [0x4a2b1f, 0xd98a3a], '800:ivy': [0x8f5747, 0xe6d8bc],
  E5: [0x7f766a, 0xefeae0], E5g: [0x6b5142, 0xece4d6], E5s: [0xd2c4aa, 0xf4efe4], E6: [0xd09a12, 0xefece4], E6g: [0x4a3a30, 0x86b3dd], E7: [0xa3182a, 0xf0ece4], E7g: [0x12333d, 0xece6d8], E7s: [0xdccfb4, 0xf6f2e8], E8: [0xd8701c, 0xb9b1a2], E8g: [0x125a38, 0xdcdcd0] };
const layOf = (cs, i) => { const c = cs.list[i]; if (c.lay && c.layT === cs.tr) return c.lay; const q = carOpts(cs, i, cs.tr); c.layT = cs.tr; c.occ = null; return c.lay = carLay(cs.key, q.nose, q.cls, q.o); };
// the numbers of one car for its body's material
function carFace(cs, i) { const c = cs.list[i], v = layOf(cs, i), A = c.face || (c.face = [[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]), W = A[0], S = A[1]; W[0] = v.W[0] - v.r0 * v.W[1]; W[1] = v.W[1]; W[2] = v.W[2] + v.r0; W[3] = (c.tail ? -1 : 1) * (1 + v.r0); S[0] = c.occ ? c.occ.r : -1; S[1] = v.S[0]; S[2] = v.S[1]; S[3] = v.S[2]; A[2].fill(0); return A; }
// who sits in the cars near the camera: the same seating plans as inside. One plan a frame at most, each car looked at again about once a second
function seatPlan(cs, ci) { const tr = cs.tr, q0 = tr.__rp && tr.__rp.m.get(ci); if (q0 && tr.__rp.ds === SK.ds()) return q0; const v = layOf(cs, ci); return planOf(tr, cs, ci, v, tr.__sp && tr.__sp.ds === SK.ds() ? tr.__sp : (tr.__sp = { ds: SK.ds(), m: new Map() })); }
let OCCN = 0; function occStep() { OCCN++; const now = performance.now(), L = []; for (let k = 0; k < SEEN.length; k += 4) { const c = SEEN[k]; c.seen = OCCN; L.push([SEEN[k + 3], c, SEEN[k + 1], SEEN[k + 2]]); } if (GL1() || !L.length) return; if (OCCN % 60 === 0) for (const c of occCars().keys()) if (OCCN - c.seen > 600) { occFree(c); c.occ = null; }
  let made = 0, wrote = 0, b = null; for (const q of L) { const c = q[1]; layOf(q[2], q[3]); const w = c.occ ? now - c.occ.t : 1e6 - q[0] * 1e3; if (w > 900 && (c.occ || OCCN % 3 === 0) && (!b || w > b.w)) b = { w, q }; } if (!b) return; const [, c, cs, ci] = b.q, tr = cs.tr, p = tr && SK.posOf(tr), can = p && tr.path && !tr.rogue && !cs.crId && Object.keys(PAX).length; if (!can) { if (c.occ) c.occ.t = now; return; }
  const K = riderClock(tr, p); if (!K) return; const P = seatPlan(cs, ci), v = layOf(cs, ci), r = c.occ ? c.occ.r : occRow(c); if (r < 0) return; const O = c.occ || (c.occ = { r, h: '' }); O.t = now; const S = P.v === v ? v.seats : null, out = []; let h = '' + tr.no;
  for (const q of P.recs) { if (q.gone || q.b > K.e0 || !(K.e1 == null ? q.a >= K.e0 : q.a >= K.e1 || q.a === K.e0 && K.t0 <= K.len0)) continue; const s = S ? S[q.s.k] : v.seats.find(s => Math.abs(s.x - q.s.x) < .1 && Math.abs(s.z - q.s.z) < .1); if (s) { out.push([s.r, s.c, q.p]); h += ',' + s.r + '.' + s.c + '.' + q.p.seed; } } if (h !== O.h) { O.h = h; occWrite(r, out, v.bl); } }
// the inside face of a side door: one leaf with the window cut out where the outside has it, a metal or rubber rim round the glass, the grip for a power cut and the two feelers at the closing edge. Looks along +z into the car; e: the side its edge closes on
const SLEAF = new Map(), SMAT = new Map(), sideMat = c => { let m = SMAT.get(c); if (!m) SMAT.set(c, m = new THREE.MeshStandardMaterial({ color: c, roughness: .6 })); return m; };
function sideLeaf(key, pw, sl) { const e = sl > 0 ? -1 : 1, id = key + '|' + pw.toFixed(3) + '|' + e; let q = SLEAF.get(id); if (q) return q; const [w, h, yc, r] = winOf(key).dw, e7 = /^[EW]7/.test(key), ph = 1.95;
  const rr = (S, w, h, r, x = 0, y = 0) => { S.moveTo(x - w + r, y - h); S.lineTo(x + w - r, y - h); S.absarc(x + w - r, y - h + r, r, -Math.PI / 2, 0); S.lineTo(x + w, y + h - r); S.absarc(x + w - r, y + h - r, r, 0, Math.PI / 2); S.lineTo(x - w + r, y + h); S.absarc(x - w + r, y + h - r, r, Math.PI / 2, Math.PI); S.lineTo(x - w, y - h + r); S.absarc(x - w + r, y - h + r, r, Math.PI, Math.PI * 1.5); return S; }, hole = (w, h, r, x, y) => rr(new THREE.Path(), w, h, r, x, y), ex = (S, d, z) => new THREE.ExtrudeGeometry(S, { depth: d, bevelEnabled: false, curveSegments: 7 }).translate(0, 0, z);
  const L = new THREE.Shape([[-pw / 2, 0], [pw / 2, 0], [pw / 2, ph], [-pw / 2, ph]].map(a => new THREE.Vector2(...a))); L.holes.push(hole(w, h, r, 0, yc)); const leaf = ex(L, .04, -.02);
  const ring = (w, h, r, t, x, y, d, z) => { const S = rr(new THREE.Shape(), w + t, h + t, r + t, x, y); S.holes.push(hole(w, h, r, x, y)); return ex(S, d, z); }, I4 = new THREE.Matrix4(), B = BOXG0, gx = e * (pw / 2 - .085), rim = e7 ? 0xb9bdc1 : 0x24272a, P = [[ring(w - .004, h - .004, r, .024, 0, yc, .012, .018), rim, I4], [ring(w - .006, h - .006, r, .012, 0, yc, .03, -.014), 0x17191b, I4]];
  P.push([ring(.011, .038, .011, .006, gx, 1.03, .006, .018), 0xb9bdc1, I4], [B, 0x1b1c1e, MX(gx, 1.03, .0205, 0, 0, 0, .02, .066, .002)]); // the grip
  for (const y of [.42, 1.5]) P.push([B, 0x26282b, MX(e * (pw / 2 - .07), y, .022, 0, 0, 0, .07, .038, .006)], [B, 0xc9ccd0, MX(e * (pw / 2 - .022), y, .022, 0, 0, 0, .022, .03, .008)]); // the feelers
  P.push([B, 0x9ea2a8, MX(0, .012, .021, 0, 0, 0, pw - .01, .024, .004)]); const pane = new THREE.ShapeGeometry(rr(new THREE.Shape(), w, h, r, 0, yc), 7); SLEAF.set(id, q = { leaf, trim: merge(P), pane }); return q; }
// one car's saloon placed in the scene: shared geometry plus the moving parts (glass doors, side door panels)
const saloonInst = (cs, i, tr) => cs.ins && cs.ins[i] || run(saloonInstG(cs, i, tr));
function* saloonInstG(cs, i, tr) { cs.ins = cs.ins || []; if (cs.ins[i]) return cs.ins[i];
  const { nose, no, cls, o } = carOpts(cs, i, tr), v = yield* salG(cs.key, nose, cls, o), g = new THREE.Group(); yield;
  const late = (...L) => { for (const m of L) { m.renderOrder = 2; g.add(m); } }; // walls, floor and ceiling after the seats (0) and the people (1): what those hide is then never coloured
  const DK = [], dk = m => { m.userData.deck = 1; DK.push(m); return m; }; late(new THREE.Mesh(v.geo, INM)); if (v.geoD) late(dk(new THREE.Mesh(v.geoD, INM))); if (v.lgeo) g.add(new THREE.Mesh(v.lgeo, INL)); for (const [L, d] of [[v.fab, 0], [v.fabD, 1]]) for (const [k, fg] of L) { const m = new THREE.Mesh(fg, fabMat(k)); if (o.lit) m.userData.car = k === 'grain' ? 'steel' : 'plain'; if (d) dk(m); g.add(m); } if (v.chr) g.add(dk(new THREE.Mesh(v.chr, washMats().chrome))); if (v.cer) g.add(dk(new THREE.Mesh(v.cer, washMats().ceramic)));
  { const R = v.TR; if (v.trD) late(dk(new THREE.Mesh(v.trD[1], bagMat(R.kind)))); late(new THREE.Mesh(v.trD ? v.trD[0] : R.geo, bagMat(R.kind)), new THREE.Mesh(R.floor, bagMat(R.fk))); g.children[g.children.length - 1].userData.car = R.fk === 'fS' ? 'floor' : R.fk[0] === 'c' ? 'carpet' : 'lino'; g.add(new THREE.Mesh(R.lamp, INL), new THREE.Mesh(v.glg, glassMat())); }
  const rows = v.rowsets.map(q => { const f = (geo, k) => { const m = new THREE.InstancedMesh(geo, bagMat(q.row.mat), q.xs.length); m.userData.car = k; m.boundingSphere = SEATBS; m.count = 0; g.add(m); return m; }; return { q, near: f(q.row.near, 'cloth'), far: f(q.row.far, 'far') }; });
  yield;
  const ms = mvState(tr, no), mv = { st: ms, live: new Map(), blinds: new Blinds(v.blinds, v.wood, ms.bl, g), tabs: v.TR.tabs ? new WallTabs(v.TR.tabs, ms.tab, g) : null, bins: null };
  yield; // the automatic doors: a leaf in the style of the series that slides into the wall beside the opening
  const gd = v.parts.map(pp => { const m = new THREE.Group(), R = v.TR; m.add(new THREE.Mesh(R.leaf, bagMat(R.leafK))); if (R.glass) { R.glg = R.glg || (() => { const q = plate(R.glass), G2 = new THREE.BufferGeometry(); G2.setAttribute('position', new THREE.Float32BufferAttribute(q.p, 3)); G2.setAttribute('normal', new THREE.Float32BufferAttribute(q.n, 3)); G2.setIndex(q.i); G2.rotateY(Math.PI / 2); return G2; })(); m.add(new THREE.Mesh(R.glg, INDG)); }
    m.position.set(pp.x, IFY, pp.z); g.add(m); return { m, pp, o: 0 }; });
  const led = ledBoard(tr), nm = new THREE.MeshBasicMaterial({ map: carNoSign('' + no, v.TR.lk), toneMapped: false }), lm = new THREE.MeshBasicMaterial({ map: led.t, toneMapped: false });
  for (const d of v.TR.leds) { const m = new THREE.Mesh(new THREE.PlaneGeometry(d.w, d.h), lm), sg = new THREE.Mesh(new THREE.PlaneGeometry(.12, .12), nm); m.position.set(d.x, d.y, d.z); sg.position.set(...d.no); m.rotation.y = sg.rotation.y = d.s > 0 ? Math.PI / 2 : -Math.PI / 2; g.add(m, sg); if (o.lit) { const q = ledGlow(); q.scale.set(d.w * 1.7, d.h * 4.2, 1); q.position.set(d.x + d.s * .012, d.y, d.z); q.rotation.y = m.rotation.y; g.add(q); } }
  for (const q of v.gsign) { const m = new THREE.Mesh(new THREE.PlaneGeometry(q.top ? .32 : .44, q.top ? .16 : .22), new THREE.MeshBasicMaterial({ map: greenSign(), toneMapped: false })); m.position.set(q.x, IFY + (q.top ? 2.05 : 1.55), q.z); m.rotation.y = q.s > 0 ? Math.PI / 2 : -Math.PI / 2; g.add(m); }
  for (const q of v.marks) { const m = new THREE.Mesh(new THREE.PlaneGeometry(q.w || .5, (q.w || .5) * .24), new THREE.MeshBasicMaterial({ map: facSign(q.t), toneMapped: false })); m.position.set(q.x, q.y, q.z); m.rotation.y = q.ry; g.add(m); }
  for (const q of v.vends) { const m = new THREE.Mesh(new THREE.PlaneGeometry(.56, 1.6), new THREE.MeshBasicMaterial({ map: vendTex(), toneMapped: false })); m.position.set(q.x, q.y, q.z); g.add(m); }
  yield; // inside face of each side door: slides with the real door panel at stops, opening onto the platform
  const sd = []; for (const d of v.doors) for (const s of [-1, 1]) { const m = new THREE.Group(), q = sideLeaf(v.skey, d.w, d.sl * s), b = new THREE.Mesh(q.leaf, sideMat(v.pal.sideDoor || 0xc9ccd0)), c = new THREE.Mesh(q.trim, INM), gp = new THREE.Mesh(q.pane, o.lit && LITE.go ? litGlass() : ING);
    if (o.lit) b.userData.car = v.pal.sidePlain ? 'plain' : 'steel'; gp.userData.pane = 1; gp.renderOrder = 3; m.add(b, c, gp); m.rotation.y = s > 0 ? Math.PI : 0; m.position.set(d.x, IFY, s * (v.WI + .1)); g.add(m); sd.push({ m, d, s, gp }); }
  yield; // doors of the toilets and rooms (slide along the wall), the washroom curtain, and the 空き / 使用中 lamp by each door
  const rd = v.rooms.map(R => { const st = { R, o: 0, q: 0, open: false, unl: false, ot: 0, pr: null };
    if (R.curtain) { st.c = curtain(R.w.O.look, R.w.iw, .3, 1.918); st.c.m.position.set(R.w.c, IFY, R.z); st.c.m.rotation.y = Math.PI; g.add(st.c.m); return st; }
    const m = new THREE.Group(), leaf = new THREE.Mesh(BOXG0, deckDoorMat(v.pal, R)); leaf.scale.set(R.dw - .02, 1.93, .035); leaf.position.y = .965; m.add(leaf);
    const hd = new THREE.Mesh(BOXG0, R.el ? INGR : INCH); hd.scale.set(R.el ? .05 : .03, R.el ? .2 : .32, R.el ? .037 : .05); hd.position.set(-R.sl * (R.dw / 2 - .09), 1.0, 0); m.add(hd); // an electric leaf only has a recessed grip, for a power cut
    if (R.el) { const w = new THREE.Mesh(new THREE.PlaneGeometry(.36, .36 * .24), new THREE.MeshBasicMaterial({ map: facSign(R.auto ? '♿ 自動ドア' : '自動ドア'), toneMapped: false })); w.position.set(0, 1.5, -R.sd * .02); w.rotation.y = R.sd > 0 ? Math.PI : 0; m.add(w); }
    m.position.set(R.dX, IFY, R.zf - R.sd * .025); g.add(m); st.m = m;
    return st; });
  let pl = null; if (v.pfix) { const M = panelMats(), a = new THREE.Mesh(v.pfix, M.fix), geo = quads(v.plit), b = new THREE.Mesh(geo, M.glow); a.renderOrder = 1; b.renderOrder = 2; g.add(a, b); pl = { geo, c: v.plit.map(q => q.c) }; } // printed labels in one draw, everything that lights up in another
  let crew = null; if (v.crew) { const q = v.crew, m = new THREE.Group(), lf = new THREE.Mesh(BOXG0, new THREE.MeshStandardMaterial({ color: v.TR.lk.door.c, roughness: .6, metalness: .05 })), hd = new THREE.Mesh(BOXG0, INCH), wn = new THREE.Mesh(BOXG0, new THREE.MeshStandardMaterial({ color: 0x2b3138, roughness: .2 }));
    lf.scale.set(.035, 1.94, q.w); lf.position.y = .97; hd.scale.set(.07, .22, .03); hd.position.set(0, 1.0, -q.w / 2 + .09); wn.scale.set(.04, .3, .22); wn.position.set(0, 1.55, 0); m.add(lf, hd, wn); m.position.set(q.x, IFY, q.z); g.add(m); crew = { m, q, o: 0 }; }
  yield; const M = wcMats();
  const bw = v.bowls.map(b => {
    const nz = new THREE.Mesh(BOXG0, INCH); nz.scale.set(.001, .014, .022); nz.position.set(b.x - b.dir * .13, b.y + .03, b.z); nz.visible = false; g.add(nz);
    const pts = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array(WCN * 3), 3)), M.drop); pts.frustumCulled = false; pts.visible = false; g.add(pts);
    const lg = new THREE.Group(), lid = new THREE.Mesh(fixtures().lid, M.lid); lid.position.set(.23, -.012, 0); lg.add(lid); lg.position.set(b.hx, b.hy, b.z); lg.rotation.set(0, b.dir > 0 ? 0 : Math.PI, Math.PI / 2 + .12); g.add(lg);
    return { b, w: null, nz, pts, jet: null, jt: 0, snd: null, lg, lidUp: true, la: 1 }; });
  const ur = v.urinals.map(u => ({ u, w: null, nearT: 0 }));
  const tp = v.taps.map(t => ({ t, w: null, on: false, snd: null }));
  const wash = v.wash.map(w => { const m = mirror(w.O.mirror, w.M); g.add(m); const q = { w, m, cords: null }; if (w.O.look.noren) { q.cords = noren(w.iw, 1.93); q.cords.position.set(w.c, IFY, v.pz + .1); g.add(q.cords); } return q; });
  const mirs = v.mirs.map(q => { const m = mirror(q.q, q.M); g.add(m); return m; });
  mv.folds = new Folds(v.folds, bake, INM, ms.fold, g); mv.vend = v.vends.map(q => { const c = junk('can'); c.rotation.set(0, 0, Math.PI / 2); c.visible = false; g.add(c); return { q, c, t: 0 }; });
  yield; mv.bins = new Bins(v.bins, { bake, quads, paint: INM, chrome: washMats().chrome, print: panelMats().fix }, g);
  const I = { mv, rows, g, v, gd, sd, no, nose, rd, bw, ur, tp, wash, mirs, crew, pl, lit: o.lit ? 1 : 0, DK, pre: null, df: false }; if (cs.ins[i]) return cs.ins[i]; cs.ins[i] = I;
  for (const r of rows) if (!r.q.row.mat.startsWith('kit:')) seatKit(r.q.row.L, r.q.row.col).then(K => K && cs.ins && cs.ins[i] === I && kitSwap(I)); // the seats made in Blender, if they were not here in time
  for (const k in ms.rows) mvRow(I, k); if (I.lit) { loadLite().then(() => litCar(I)); } return I; }
// A car you are not in yet: made in small steps, its shaders compiled in the background and its pictures sent one a frame. Until all of that is done it is not drawn
// (null), and the gangway towards it is closed. Before this, walking into the next car stood still for up to half a second.
// things of the near scene made ready before they are drawn: their shaders one after the other in the background, then their pictures, one a frame. J keeps where it is; true: all done
function warmSet(J, list, ms, rush) { const t0 = performance.now(), over = () => performance.now() - t0 > ms; if (!J.L) { const l = list(); J.a = l; J.L = needed(l); J.w = { L: [], U: [], t: 0 }; J.x = J.a; J.k = []; }
  while (J.L.length) { if (!rush && (warming(J.w) || !chipFree())) return false; const o = J.L.pop(); try { for (const m of renderer.compile(only(o), cabCam, cabScene)) { const p = renderer.properties.get(m).currentProgram; if (p && !J.w.U.includes(p) && !J.k.includes(p)) { J.k.push(p); if (p.usedTimes < 2 || !p.asked) { J.w.L.push(p); J.w.U.push(p); p.asked = 1; } } } } catch (e) { } J.w.t = performance.now(); if (over()) return false; }
  if (warming(J.w) || askProgs(J.w)) return false; if (!J.y) { J.y = []; for (const o of J.x) o.traverse(q => q.material && J.y.push(q)); } while (J.y.length) { const t = texNew(J.y[0]); if (!t) { J.y.shift(); continue; } renderer.initTexture(t); if (!renderer.properties.get(t).__webglTexture) J.y.shift(); if (over()) return false; } return true; }
// the driver's cab after a walk into a station: its shaders one at a time, while you stand still
let CLJ = null, CLS = null; function cabLater(dt) { if (!FT.on || !CAB || CAB.ok || DRYON || calmly() || GQ.length || GW.length) return; const p = camera.position, q = camera.quaternion, C = CLS || (CLS = { p: p.clone(), q: q.clone(), t: 0 }); if (p.distanceToSquared(C.p) > 1e-4 || 1 - Math.abs(q.dot(C.q)) > 1e-6) { C.p.copy(p); C.q.copy(q); C.t = 0; return; } if ((C.t += dt) < .6) return;
  if (!CLJ || CLJ.C !== CAB) CLJ = { C: CAB }; if (warmSet(CLJ, () => { const L = []; L.push(CAB.G); return L; }, 2)) { CAB.ok = 1; CLJ = null; } }
let CRJ = null; function cabReady() { if (!CRJ) CRJ = { t: performance.now() }; if (performance.now() - CRJ.t > 6000 || !warmSet(CRJ, () => { const L = []; for (const o of cabScene.children) if (o.visible && !o.isLight) o.traverseVisible(q => q.material && L.push(q)); return L; }, DRY.idle ? 3 : 8, !DRY.idle)) return performance.now() - CRJ.t > 6000; CRJ = null; return true; }
let AHJ = null; function carAhead(cs, j, tr) { let I = cs.ins && cs.ins[j]; const calm = DRYON; if (I && !I.pre) return I; if (calm) { DRYMORE = true; if (late()) return null; } else if (!turn(3)) return null; if (AHJ && (AHJ.cs !== cs || AHJ.j !== j || AHJ.tr !== tr)) { if (performance.now() - AHJ.t < 400 && AHJ.cs === cs) return null; AHJ = null; }
  const J = AHJ || (AHJ = { cs, j, tr, g: null, L: null, w: null }); J.t = performance.now(); const t0 = J.t;
  if (!I) { J.g = J.g || saloonInstG(cs, j, tr); do { const q = J.g.next(); if (q.done) { I = q.value; I.pre = 1; break; } } while (performance.now() - t0 < 3); return null; }
  if (!warmSet(J, () => [...I.g.children], 3)) return null;
  if (!J.M) { J.M = []; I.g.traverse(o => { if (o.isMesh && !o.isInstancedMesh && !o.isSkinnedMesh && !o.geometry.boundingSphere) J.M.push(o.geometry); }); } while (J.M.length) { const g = J.M.pop(); if (!g.boundingSphere) g.computeBoundingSphere(); if (performance.now() - t0 > (calm ? 12 : 2)) return null; } // how large every piece is: else all are measured in the first picture that shows them
  I.pre = 0; AHJ = null; return I; }
// ---------- what you can move in the car (moves.js) ----------
// seats that have arrived take the places of the ones drawn in the meantime
// the seats of the train you are looking at, one kind after the other, the most common first
async function seatsOf(tr) { const n = cars(tr), L = []; if (litSet(tr.ser, n)) loadLite(); for (const c of ['o', 'g', 'gran']) for (let no = 1; no <= n; no++) if (carClass(tr.ser, n, no) === c) L.push([c, carFac(tr.ser, n, no)]);
  for (const [c, f] of L) { const k = seatLook(tr.ser, c, f); await seatKit(k); if (f.alt) await seatKit(k, f.alt); if (followTr !== tr) return; } }
function kitSwap(I) { for (const r of I.rows) { const o = r.q.row; if (!o.mat.startsWith('kit:')) r.q.row = seatRow(o.L, o.n, o.sw, o.z0, o.side, o.col); if (r.near.geometry === r.q.row.near) continue; r.near.geometry = r.q.row.near; r.far.geometry = r.q.row.far; r.near.material = r.far.material = bagMat(r.q.row.mat); } for (const [k, R] of [...I.mv.live]) { R.dispose(); I.mv.live.delete(k); mvRow(I, k); } I.lx = null; if (I.lit) litCar(I); }
// How everything stands is kept with the train and the car number, so you find it the way you left it: rows (turned, backs, tables, ..), blinds, wall tables
function mvState(tr, no) { const m = tr.__mv || (tr.__mv = {}); return m[no] || (m[no] = { rows: {}, bl: {}, tab: {}, fold: {} }); }
const rowAt = (I, k) => { const [a, b] = k.split(':'); return [I.v.rowsets[a], I.v.rowsets[a].xs[b]]; };
// the row as a mesh of its own (made the first time somebody touches it)
function mvRow(I, k) { let R = I.mv.live.get(k); if (R) return R; const [q, x] = rowAt(I, k), st = I.mv.st.rows[k] || (I.mv.st.rows[k] = newRow(q.row.n)); R = new Row(q.row, x, IFY, st, I.g); for (let i = 0; i < q.row.n; i++) if (st.s[i].side) { R.addBoard(i); R.pose(); } I.mv.live.set(k, R); if (I.lit) litCar(I); I.lx = null; seatLod(I, I.lx0 || 0); return R; }
const seatDir = (I, s) => { const st = s.rk && I.mv.st.rows[s.rk]; return st && st.turn ? -1 : 1; };
const seatSt = (I, s) => { const st = s.rk && I.mv.st.rows[s.rk]; return st ? st.s[placeOf(st, s.i, s.n)] : null; };
// the seat whose back you look at from seat s, if it faces the same way; null in the first row
function seatAhead(I, s) { const f = seatDir(I, s), L = I.v.seats; let b = null; for (const q of L) { if (!q.rk || Math.abs(q.z - s.z) > .12) continue; const d = (q.x - s.x) * f; if (d > .3 && d < 1.45 && (!b || d < b.d)) b = { d, q }; } return b && seatDir(I, b.q) === f ? b.q : null; }
const seatOthers = (S, s) => { const k = S.I.v.seats.indexOf(s); return k !== S.seat && seatTaken(S, k); }, rowSeats = (I, rk) => I.v.seats.filter(q => q.rk === rk);
const LEVEL = { r: [0, .5, 1], tr: [0, 1], pl: [0, 1, 2], leg: [0, .5, 1], ft: [0, 1], lamp: [0, 1], side: [0, 1] };
// one thing one step further; false when it can't be (and it says why)
function mvSeat(S, s, what, silent) { const I = S.I, [q] = rowAt(I, s.rk), sp = specOf(q.row.L), R = mvRow(I, s.rk), st = R.st.s[placeOf(R.st, s.i, s.n)], L = what === 'tr' && sp.near ? [0, 1, 2] : LEVEL[what], n = L[(L.indexOf(st[what]) + 1) % L.length];
  if (what === 'tr' || what === 'ft') { const f = seatDir(I, s), b = I.v.seats.find(p => p.rk && Math.abs(p.z - s.z) < .12 && (s.x - p.x) * f > .3 && (s.x - p.x) * f < 1.45); if (b && seatOthers(S, b)) return inMsg('後面的位子有人坐，留給他用'), false; }
  else if (seatOthers(S, s)) return inMsg('這個位子有人坐了'), false;
  st[what] = n; if (what === 'tr' || what === 'side') handJob(S, what, R, placeOf(R.st, s.i, s.n)); if (!silent && what !== 'tr') wcSound(what === 'r' && !/^N700(S|A)?$/.test(q.row.L.k) && q.row.L.g || what === 'leg' ? 'door' : what === 'lamp' ? 'btn' : 'clack', .5); I.lx = null; updInsideUI(); return true; }
function mvArm(S, rk, j) { const R = mvRow(S.I, rk), n = R.n, by = rowSeats(S.I, rk).filter(s => { const g = placeOf(R.st, s.i, n); return g === j || g === j - 1; }); if (by.some(s => seatOthers(S, s))) return inMsg('旁邊有人坐，扶手先不動'); R.st.arm[j] = R.st.arm[j] ? 0 : 1; wcSound('clack', .5); updInsideUI(); }
function mvTurn(S, rk) { const R = mvRow(S.I, rk), L = rowSeats(S.I, rk); if (L.some(s => S.I.v.seats[S.seat] === s)) return inMsg('先站起來才能轉椅子'); if (L.some(s => seatOthers(S, s))) return inMsg('這排有人坐，不能轉'); 
  // everything on the row folds up first, and the tables of the rows on both sides that reach into its way
  const clear = st => { st.arm.fill(0); for (const s of st.s) s.r = s.tr = s.leg = s.side = 0; }; clear(R.st); for (const k in S.I.mv.st.rows) { const [q, x] = rowAt(S.I, k); if (k !== rk && q.side === rowAt(S.I, rk)[0].side && Math.abs(x - R.x) < 1.45) for (const s of S.I.mv.st.rows[k].s) { s.tr = 0; s.r = 0; s.leg = 0; } }
  R.st.turn = R.st.turn ? 0 : 1; wcSound('latch'); setTimeout(() => wcSound('clack'), 1750); updInsideUI(); }
const bstep = v => v < .25 ? .5 : v < .75 ? 1 : 0;
function mvBlind(S, k) { const B = S.I.mv.blinds; B.to(k, bstep(B.now(k))); wcSound('cloth', 1); updInsideUI(); }
function mvTab(S, k) { const st = S.I.mv.st.tab; st[k] = st[k] ? 0 : 1; handJob(S, 'wall', S.I.mv.tabs, k); wcSound('clack', .5); updInsideUI(); }
function mvBin(S, f) { const from = new THREE.Vector3(.12, -.32, -.38).applyQuaternion(cabCam.quaternion).add(cabCam.position); if (S.I.mv.bins.push(f, from, f.q.hole || f.q.item === 'bottle' ? IN_.held : null)) { if (f.q.item === 'bottle') IN_.held = null; inMsg(f.q.item === 'paper' ? '垃圾丟進去了' : '瓶罐丟進去了'); } }
const FOLDT = { bar: ['扶手收起', '扶手放下'], chair: ['打開嬰兒椅', '收起嬰兒椅'], nappy: ['放下尿布台', '收起尿布台'], bed: ['拉出床', '收起床'], help: ['放下陪同椅', '收起陪同椅'], hat: ['打開行李架', '關上行李架'] };
function mvFold(S, i) { const F = S.I.mv.folds, f = F.L[i].f, st = S.I.mv.st.fold, b = f.solid; if (!st[i] && b && f.n !== 'bed' && S.seat == null && S.p.x > b[0] - .17 && S.p.x < b[1] + .17 && S.p.z > b[2] - .17 && S.p.z < b[3] + .17) return inMsg('往旁邊站一點才打得開'); st[i] = st[i] ? 0 : 1; wcSound('clack', .7); if (f.n === 'bed' && (st[i] || S.seat != null)) { const k = S.I.v.seats.findIndex(s => s.room === f.k), y = S.yaw, a = S.pitch; if (k >= 0) { sitAt(S, k); if (!st[i]) { S.yaw = y; S.pitch = a; } } } /* the room is so small that you sit down on the bed as it comes out */ updInsideUI(); }
// the drinks machine: press it, a can drops into the tray; tap again to take it, and later it goes into the bin for bottles and cans
function mvVend(S, q) { if (q.t > 0 && q.t < 1.3) return; if (q.can) { q.can = 0; q.c.visible = false; IN_.held = 'can'; wcSound('clack', .4); return inMsg('拿到飲料了，喝完可以丟進瓶罐孔'); } if (IN_.held) return inMsg('手上已經有一罐了，喝完丟進瓶罐孔'); q.t = 1e-4; wcSound('btn'); }
function vendStep(I, dt) { for (const q of I.mv.vend) if (q.t > 0 && q.t < 1.3) { const a = q.t; q.t += dt; const u = Math.min(1, Math.max(0, (q.t - .75) / .25)), b = q.t > 1 ? Math.abs(Math.sin((q.t - 1) * 14)) * Math.max(0, 1.3 - q.t) * .06 : 0; q.c.visible = q.t > .75; q.c.position.set(q.q.x + .06 * Math.min(1, Math.max(0, (q.t - .95) * 3)), q.q.y - .63 + .1 * (1 - u * u) + b, q.q.z + .012); if (a < .98 && q.t >= .98) wcSound('bottle'); if (q.t >= 1.3) { q.can = 1; q.t = 2; q.c.position.y = q.q.y - .63; if (I === (IN_.st && IN_.st.I)) inMsg('飲料掉下來了，再點一下拿起來'); } } }
// the call button on the wall by the glass door: a member of staff comes to you, as for the one in the toilet
function mvCall(S, c) { const I = S.I; wcSound('beep'); const st = c.st && c.st.I === I ? c.st : (c.st = { I, o: 0, sos: 0, R: { dX: c.x - c.s * -.62, sd: 0, r0: 99, r1: 99, t: '' } }); CREW.press(S.cs, S.ci, I, st); }
// what the finger is on, nearest first; run: what a tap does. Parts that only stand in the way come back without run
function mvHit(S, ray) { const o = ray.origin, d = ray.direction, I = S.I, v = I.v; let best = null; const put = (h, run, reach = 1.9) => { if (h != null && (!best || h < best.d)) best = { d: h, run: run && h < reach ? run : null }; };
  const rm = curRoom(S); if (rm) { const h = I.mv.folds.hit(rm.R.k, o, d); return h && { d: h.d, run: h.d < 2 ? () => mvFold(S, h.o.i) : null }; }
  { const h = I.mv.folds.hit('hat', o, d); if (h) put(h.d, () => mvFold(S, h.o.i)); }
  I.gd.forEach(({ pp, o: op }) => { const t = (pp.x - o.x) / d.x; if (!(t > 0) || t > 6) return; const z = o.z + d.z * t, y = o.y + d.y * t - IFY; if (Math.abs(z - pp.z) < pp.w / 2 && y < pp.h && op > .5) return; put(t + .02, null); }); // the wall between the seats and the deck
  for (const q of v.rowsets) for (let xi = 0; xi < q.xs.length; xi++) { const x = q.xs[xi]; if (Math.abs(x - o.x) > 3.2) continue; const rk = q.id + ':' + xi, R = I.mv.live.get(rk), h = rowHit(q.row, x, IFY, R, o, d); if (!h) continue; const n = q.row.n, sp = specOf(q.row.L), pl = i => rowSeats(I, rk).find(s => placeOf(R && R.st, s.i, n) === i), mine = S.seat != null && v.seats[S.seat].rk === rk;
      let run = null; const low = !mine && S.seat == null && (h.part === 'arm' ? h.y < .56 && !(h.i > 0 && h.i < n) : h.y < .36 && /base|leg|foot/.test(h.part)); /* the side panel and the foot, where the pedal is */ if (low) run = () => mvTurn(S, rk); else if (h.part === 'arm') { const mid = h.i > 0 && h.i < n; if (mid && sp.arm) run = () => mvArm(S, rk, h.i); else if (mine) { const s = v.seats[S.seat], g = placeOf(R && R.st, s.i, n); if (h.i === g || h.i === g + 1) run = () => mvSeat(S, s, sp.side && !q.row.kin[1 + g * PS] ? 'side' : 'r'); } }
      else if (h.part === 'side') run = () => mvSeat(S, pl(h.i), 'side'); else if (h.part === 'tray') run = q.row.kin[1 + h.i * PS] ? () => mvSeat(S, pl(h.i), 'tr') : null; else if (h.part === 'back' && h.from === 'rear' && !mine && q.row.kin[1 + h.i * PS] && h.y > .62 && h.y < 1.2) run = () => mvSeat(S, pl(h.i), 'tr');
      else if (h.part === 'leg' && sp.leg) run = () => mvSeat(S, pl(h.i), 'leg'); else if (h.part === 'foot' && sp.foot) run = () => mvSeat(S, pl(h.i), 'ft');
      if (!(mine && h.d < .3 && !run)) put(h.d, run); }
  I.mv.vend.forEach(q => { const t = (q.q.z - o.z) / d.z, x = o.x + d.x * t, y = o.y + d.y * t; if (t > 0 && Math.abs(x - q.q.x) < .3 && Math.abs(y - q.q.y) < .85) put(t, () => mvVend(S, q), 2.2); });
  for (const c of v.TR.calls || []) { const t = (c.x - o.x) / d.x; if (t > 0 && t < 2 && Math.abs(o.z + d.z * t - c.z) < .06 && Math.abs(o.y + d.y * t - c.y) < .13) put(t - .02, () => mvCall(S, c)); }
  { const h = I.mv.blinds.hit(o, d); if (h) put(h.d, () => mvBlind(S, h.k), 2.1); } if (I.mv.tabs) { const h = I.mv.tabs.hit(o, d); if (h) put(h.d, () => mvTab(S, h.k)); } { const h = I.mv.bins.hit(o, d); if (h) put(h.d, () => mvBin(S, h.f), 2.4); }
  return best; }
// the list beside the picture: everything within reach of the seat you sit in, or the row you stand at
const MVP = { open: false, k: '', L: [] }, MVK = { t: 'tr', r: 'r', b: 'bl', c: 'turn', g: 'lamp', p: 'pl', h: 'leg', n: 'side' };
function mvActs(S) { const I = S.I, v = I.v, L = [], add = (m, t, key, f) => L.push({ m, t, key, f }); if (!I.mv) return L;
  { const rm = curRoom(S); if (rm) { I.mv.folds.L.forEach(q => { if (q.f.k === rm.R.k) add('f' + q.i, FOLDT[q.f.n][I.mv.st.fold[q.i] ? 1 : 0], '', () => mvFold(S, q.i)); }); return L; } }
  if (S.seat != null) { const s = v.seats[S.seat]; if (s.room != null) return L; const [q] = rowAt(I, s.rk), sp = specOf(q.row.L), st = seatSt(I, s) || newRow(1).s[0], a = seatAhead(I, s), rs = I.mv.st.rows[s.rk], g = placeOf(rs, s.i, s.n);
    if (a && rowAt(I, a.rk)[0].row.kin[1]) { const t = (seatSt(I, a) || {}).tr || 0, nr = specOf(rowAt(I, a.rk)[0].row.L).near; add('tr', !t ? '放下餐盤' : nr && t === 1 ? '餐盤拉近' : '收起餐盤', 'T', () => mvSeat(S, a, 'tr')); }
    else if (!a && I.mv.tabs) { let b = -1, bd = .3; I.mv.tabs.at.forEach((t, k) => { const e = Math.abs(t.z - s.z), dx = (t.x - s.x) * seatDir(I, s); if (e < bd && dx > 0 && dx < 1.6) { bd = e; b = k; } }); if (b >= 0) add('tr', I.mv.st.tab[b] ? '收起牆上餐盤' : '放下牆上餐盤', 'T', () => mvTab(S, b)); }
    if (sp.side) add('side', st.side ? '收起扶手餐盤' : '拉出扶手餐盤', 'N', () => mvSeat(S, s, 'side')); add('r', !st.r ? '椅背放倒' : st.r < 1 ? '椅背倒到底' : '椅背立起', 'R', () => mvSeat(S, s, 'r')); if (sp.pil) add('pl', ['枕頭調高', '枕頭調低', '枕頭回中間'][st.pl], 'P', () => mvSeat(S, s, 'pl'));
    if (sp.leg) add('leg', !st.leg ? '腿靠抬起' : st.leg < 1 ? '腿靠抬到底' : '腿靠放下', 'H', () => mvSeat(S, s, 'leg')); if (sp.foot && a) add('ft', (seatSt(I, a) || {}).ft ? '放下腳踏' : '收起腳踏', '', () => mvSeat(S, a, 'ft')); if (q.row.L.lamp) add('lamp', st.lamp ? '關閱讀燈' : '開閱讀燈', 'G', () => mvSeat(S, s, 'lamp'));
    if (sp.arm) for (const j of [g, g + 1]) if (j > 0 && j < s.n) { add('arm' + j, rs && rs.arm[j] ? '中間扶手放下' : '中間扶手收起', '', () => mvArm(S, s.rk, j)); } }
  else if (!curRoom(S)) { let b = null, bd = .75; const sd = -Math.sin(S.yaw) >= 0 ? 1 : -1; for (const s of v.seats) if (s.rk && Math.abs(s.x - S.p.x - .6 * Math.cos(S.yaw)) < bd && Math.sign(s.z - v.zAis) === sd) { bd = Math.abs(s.x - S.p.x - .6 * Math.cos(S.yaw)); b = s; } if (b) { const rs = I.mv.st.rows[b.rk]; add('turn', rs && rs.turn ? '椅子轉回來' : '把椅子轉向', 'C', () => mvTurn(S, b.rk)); } }
  { const sd = S.seat != null ? Math.sign(v.seats[S.seat].z) : -Math.sin(S.yaw) >= 0 ? 1 : -1; let b = null, bd = .9; for (const q of I.mv.folds.L) if (q.f.n === 'hat' && q.f.s === sd && Math.abs(q.f.x - S.p.x) < bd) { bd = Math.abs(q.f.x - S.p.x); b = q; } if (b && (S.seat != null || L.length)) add('hat', FOLDT.hat[I.mv.st.fold[b.i] ? 1 : 0], '', () => mvFold(S, b.i)); }
  { let b = -1, bd = 1.05; const f = S.seat != null ? .2 * seatDir(I, v.seats[S.seat]) : 0, sd = S.seat != null ? Math.sign(v.seats[S.seat].z) : -Math.sin(S.yaw) >= 0 ? 1 : -1; if (S.seat != null || L.length) v.blinds.forEach((w, k) => { const e = Math.abs(w.x - S.p.x - f); if (Math.sign(w.z) === sd && e < bd) { bd = e; b = k; } }); if (b >= 0) { const n = I.mv.blinds.now(b); add('bl', n < .25 ? '窗簾拉下一半' : n < .75 ? '窗簾拉到底' : '窗簾拉上去', 'B', () => mvBlind(S, b)); } }
  return L; }
function mvKey(S) { const t = performance.now(); if (S.mk == null || t - S.mkT > 120) { S.mkT = t; S.mk = mvActs(S).map(a => a.m + a.t).join(); } return S.mk; } // looked up eight times a second
const cabYaw = v => Math.max(-2.35, Math.min(2.35, v)), cabPitch = v => Math.max(-1.15, Math.min(.95, v)); // how far the driver's head turns, the shoulders going with it
const cabV = () => (camState.mode === 3 || camState.mode === 4) && !followSt && !!CAB && !!followTr;
const cabSt = () => { const tr = followTr, m = tr.__mv || (tr.__mv = {}); return m.cab || (m.cab = { shade: 0, wip: 0, seat: 0, turn: 0, light: 1 }); };
function cabActs(foot) { const st = cabSt(), L = [], add = (m, t, key, f) => L.push({ m, t, key, f }); if (!CAB || !CAB.gear) return L; const lit = () => updInsideUI(), noAux = () => { if (CAB.kit && !cabBr(st)[9]) inMsg('輔助電源關著，這個沒有電'); };
  if (!foot) { add('wip', st.wip ? '關雨刷' : '開雨刷', 'T', () => { st.wip = st.wip ? 0 : 1; wcSound('btn'); lit(); if (st.wip) noAux(); }); add('shade', !st.shade ? '遮陽簾拉下一半' : st.shade < 1 ? '遮陽簾拉到底' : '遮陽簾收起', 'B', () => { st.shade = !st.shade ? .5 : st.shade < 1 ? 1 : 0; wcSound('cloth'); lit(); }); add('light', st.light ? '關駕駛室燈' : '開駕駛室燈', 'G', () => { st.light = st.light ? 0 : 1; wcSound('btn'); lit(); if (st.light) noAux(); }); add('horn', '鳴警笛', 'H', hornSound); }
  else add('turn', st.turn ? '駕駛座轉回來' : '駕駛座轉開', 'C', () => { st.turn = st.turn ? 0 : 1; wcSound('latch'); lit(); }); if (CAB.gear.seat2) add('seat', st.seat ? '收起折疊椅' : '放下折疊椅', '', () => { st.seat = st.seat ? 0 : 1; if (st.seat && st.dr) st.dr.cd1 = 0; /* its pan comes down before that door */ wcSound('clack', .7); lit(); }); return L; }
// the horn: two notes together, made here (no recording)
function hornSound() { if (!SND.on || !SND.ctx || !SND.out) return; const C = SND.ctx, t = C.currentTime, g = C.createGain(), f = C.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 2100; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(.34, t + .07); g.gain.setValueAtTime(.34, t + 1.05); g.gain.setTargetAtTime(0, t + 1.05, .16); f.connect(g).connect(SND.out); for (const [hz, a] of [[311, .5], [370, .5], [622, .16], [740, .14]]) { const o = C.createOscillator(), q = C.createGain(); o.type = hz < 400 ? 'sawtooth' : 'triangle'; o.frequency.setValueAtTime(hz * .97, t); o.frequency.linearRampToValueAtTime(hz, t + .09); q.gain.value = a; o.connect(q).connect(f); o.start(t); o.stop(t + 2); } }
const mvNow = S => cabV() ? cabActs(false) : S && S.I ? (c => c && c.in && cabOnFoot ? cabActs(true) : mvActs(S))(cabAt(S)) : [];
function mvDo(m) { const S = IN_.st, on = camState.mode === 5 && !followSt; if (!on && !cabV()) return false; const a = mvNow(on ? S : null).find(q => q.m === m || q.key === m); if (a) a.f(); return !!a; }
function mvPanel(S) { const P = hud.querySelector('.sp'), cb = cabV(), L = S || cb ? mvNow(S) : [], rm = !cb && S && S.I && !!curRoom(S), pc = !IN_.touch && LOOK.mouse, k = L.map(a => a.m + a.t).join() + MVP.open + pc + cb + rm; P.hidden = !L.length; if (k === MVP.k) return; MVP.k = k; const one = L.length === 1; P.classList.toggle('op', MVP.open || one || rm); P.classList.toggle('rm', rm); P.firstElementChild.hidden = one || rm; P.firstElementChild.setAttribute('aria-expanded', MVP.open); P.firstElementChild.textContent = MVP.open ? '收合' : cb || L.some(q => q.m === 'turn' && /駕駛座/.test(q.t)) ? '設備' : '座椅';
  const B = P.lastElementChild; while (B.children.length > L.length) B.lastElementChild.remove(); L.forEach((a, i) => { let b = B.children[i]; if (!b) { b = document.createElement('button'); b.append(document.createElement('span'), document.createElement('kbd')); B.append(b); } b.dataset.m = a.m; txt(b.firstElementChild, a.t); b.lastElementChild.hidden = !pc || !a.key; txt(b.lastElementChild, a.key); }); }
// the switches on the board at the driver's left, the buttons and knobs under the screens, the telephone: some do something, the others only move, and the message says so
// the N700S cab's 16 breakers and what each one feeds (feed() in cabpanel.js): what it says when it goes on and off. Nothing here stops a train you only ride in: the timetable drives that one
const CABSW = [['空調：開，開始送風', '空調：關，送風停了，室溫會慢慢變'], ['前燈：開', '前燈：關（隧道裡和晚上看得出來）'], ['尾燈：開', '尾燈：關（隧道裡和晚上從車尾看得出來）'], ['駕駛室燈：開', '駕駛室燈：關'], ['ATC1：開', 'ATC1：關，改由 ATC2 接手'], ['ATC2：開', 'ATC2：關，改由 ATC1 接手'], ['無線電：開', '無線電：關，螢幕和按鍵都沒電了'], ['廣播：開', '廣播：關'], ['控制電源：開', '控制電源：關，螢幕都暗了'], ['輔助電源：開', '輔助電源：關，空調、燈、雨刷、除霧都停了'], ['關門電路：接通', '關門電路：切斷，關門燈熄了'], ['保護：開，警報解除', '保護：關，警報燈在閃'], ['車窗除霧：開，霧會慢慢散掉', '車窗除霧：關，車窗會慢慢起霧'], null, ['指示燈：開', '指示燈：關'], ['備用開關，沒有接任何設備', '備用開關，沒有接任何設備']], _cr = new THREE.Ray(), _cm = new THREE.Matrix4();
const CABDR = { cd0: [1.62, '打開工具櫃', '關上工具櫃'], cd1: [-1.6, '打開備品櫃', '關上備品櫃'], hd0: [1.6, '打開電池櫃', '關上電池櫃'], hd1: [1.6, '打開機器櫃', '關上機器櫃'], rl0: [1.5, '打開置物櫃', '關上置物櫃'] };
const cabBr = st => st.br || (st.br = CABSW.map((_, i) => i === 15 || i === 13 ? 0 : 1)), cabE = st => CAB && CAB.kit ? feed(cabBr(st), st.light) : null;
// what stands between your eyes and a cabinet's door: the folding seat, the desk, on foot the driver's seat too
const CABOC = [new THREE.Box3(new THREE.Vector3(.88, -.92, .42), new THREE.Vector3(1.28, -.13, .56)), new THREE.Box3(new THREE.Vector3(-.3, -1.1, -.12), new THREE.Vector3(.3, -.05, .5))], _co = new THREE.Vector3();
const cabPart = ray => { if (!CAB || !CAB.kit || !CKIT.k) return null; CAB.G.updateWorldMatrix(true, false); const r = _cr.copy(ray).applyMatrix4(_cm.copy(CAB.G.matrixWorld).invert()), k = CKIT.k.parts.hit(r, 1.7, CAB.back.scale.x < 0 ? 2 * CABX : 0); if (!k || !CABDR[k]) return k; if (r.intersectBox(CABOC[0], _co) || camState.mode === 5 && r.intersectBox(CABOC[1], _co)) return null; const t = (-.46 - r.origin.y) / r.direction.y; if (t > 0 && r.origin.z + r.direction.z * t < -.33 && r.origin.x + r.direction.x * t < 1.27) return null; return k; };
if (window.SKDRV) SKDRV.on('take', c => { const m = c.player && c.tr.__mv && c.tr.__mv.cab, b = m && m.br; if (b) b[4] = b[5] = b[8] = b[10] = 1; }); // whoever takes the controls finds a train that can go
let CPN = null, CRD = null; const CSOS = { t: 0 }; // the live panel, the radio, the emergency call (seconds left)
// the radio's sounds: a key's two tones, ringing, the click of the carrier, a voice nobody could make out (no recording)
function radioSnd(kind, v) { if (!SND.on || !SND.ctx || !SND.out) return; const C = SND.ctx, t = C.currentTime, out = C.createGain(); out.connect(SND.out); const osc = (hz, a, t0, t1, type = 'sine') => { const o = C.createOscillator(), g = C.createGain(); o.type = type; o.frequency.value = hz; g.gain.setValueAtTime(0, t + t0); g.gain.linearRampToValueAtTime(a, t + t0 + .008); g.gain.setValueAtTime(a, t + t1); g.gain.linearRampToValueAtTime(0, t + t1 + .02); o.connect(g).connect(out); o.start(t + t0); o.stop(t + t1 + .04); return o; };
  if (kind === 'dtmf') { osc([697, 770, 852, 941][Math.floor(v / 3)], .12, 0, .13); osc([1209, 1336, 1477][v % 3], .12, 0, .13); return; } if (kind === 'ring') { osc(400, .1, 0, .75); osc(416, .1, 0, .75); return; }
  const n = C.createBufferSource(), f = C.createBiquadFilter(), g = C.createGain(); n.buffer = WCB || (WCB = noiseBuf(C, false)); n.loop = true; f.type = 'bandpass'; f.frequency.value = 1700; f.Q.value = .8; n.connect(f).connect(g).connect(out); const L = kind === 'voice' ? v : .16; g.gain.setValueAtTime(kind === 'voice' ? .035 : .2, t); g.gain.setValueAtTime(kind === 'voice' ? .035 : .2, t + L); g.gain.linearRampToValueAtTime(0, t + L + .03); n.start(t); n.stop(t + L + .08);
  if (kind === 'voice') { const q = C.createBiquadFilter(), q2 = C.createBiquadFilter(), m = C.createGain(); q.type = q2.type = 'bandpass'; q.Q.value = 5; q2.Q.value = 7; m.gain.value = 0; const o = C.createOscillator(); o.type = 'sawtooth'; o.connect(q).connect(m); o.connect(q2).connect(m); m.connect(out); for (let a = .12, i = 0; a < L - .15; a += .13 + .07 * ((i * 7) % 3) / 2, i++) { const h = (i * 37 % 11) / 11; o.frequency.setValueAtTime(128 + 34 * h, t + a); q.frequency.setTargetAtTime(420 + 420 * h, t + a, .02); q2.frequency.setTargetAtTime(1150 + 900 * ((i * 53) % 7) / 7, t + a, .02); m.gain.setTargetAtTime(i % 5 === 4 ? .02 : .5, t + a, .018); m.gain.setTargetAtTime(.04, t + a + .09, .02); } o.start(t); o.stop(t + L); } }
const radioMsg = r => { const t = { answer: '指令所接通了', over: '通話結束', end: '通話結束', call: '正在呼叫指令所', clear: '號碼已清除', empty: '先按號碼，再按 #', ch: `無線電切到 CH ${CRD.ch}` }[r] || (r === 'key' && CRD.m === 'dial' ? `撥號：${CRD.buf}` : ''); if (t) inMsg(t); };
// five times a second, and at once after a press: the lamps and meters follow
function cabPanel(dt, tr, p, acc) { if (!CAB.kit || !CKIT.k || !CKIT.k.live) return; if (!CPN) { CPN = new Panel(CKIT.k.live); CRD = new Radio(radioSnd); } const st = cabSt(), E = cabE(st), W = wxNow(), kmh = p ? p.kmh : 0; if (E.radio) { const r = CRD.step(dt); if (r) { radioMsg(r); if (r === 'over') st.phone = 0; } } else if (CRD.m !== 'idle') CRD.end(); CSOS.t = Math.max(0, CSOS.t - dt);
  CPN.step(dt, { E, b: cabBr(st), doors: !(p && p.stop && kmh === 0), run: kmh, pull: Math.max(-1, Math.min(1, acc / 2)), set: [22, 24, 26][(st.kn || [1, 1, 1])[1]], out: W && W.temperature_2m != null ? W.temperature_2m : SK.seaAt(origin.lat, origin.lon).t, sos: CSOS.t > 0, flash: Math.floor(performance.now() / 400) % 2 === 0, R: CRD }); }
function cabPose(dt) { const P = CKIT.k.parts, st = cabSt(), b = cabBr(st), E = cabE(st); b[3] = st.light ? 1 : 0; for (let i = 0; i < 16; i++) P.set('brk' + i, 0, 0, 0, b[i] ? .42 : -.42); P.set('phone', 0, st.phone ? .11 : 0, st.phone ? .03 : 0, st.phone ? .55 : 0); for (let i = 0; i < 3; i++) P.set('knob' + i, 0, 0, 0, -(((st.kn || [1, 1, 1])[i]) - 1) * .8); for (const k in CABDR) P.set(k, 0, 0, 0, st.dr && st.dr[k] ? CABDR[k][0] : 0); P.set('swk0', 0, 0, st.light ? 0 : .004, 0); P.set('swk1', 0, 0, b[0] ? 0 : .004, 0); P.step(dt); if (CAB.ack0) CAB.ack.position.copy(CAB.ack0).addScaledVector(_fv.set(0, 0, 1).applyQuaternion(CAB.ack.quaternion), P.at.ack.hold > 0 ? -.007 : 0);
  // without warm air on the glass the windows mist over, sooner and thicker in the cold
  const W = wxNow(), T = W && W.temperature_2m != null ? W.temperature_2m : 12, to = E.defog ? 0 : .72 + .28 * cl01((16 - T) / 12), m = st.mist || 0; st.mist = to > m ? Math.min(to, m + dt / 20) : Math.max(to, m - dt / 6);
  // the train you drive feels it: no control power, no traction; both ATC sets off, no brake of its own; the door circuit cut, the doors stay open
  const D = window.SKDRV && SKDRV.get(followTr); if (D) { D.cut = !E.ctl; D.noAtc = !E.atc; D.stay = !E.door; } }
function cabPress(k) { const st = cabSt(), b = cabBr(st), P = CKIT.k.parts, n = +k.slice(-1), sw = t => inMsg(t), drv = window.SKDRV && SKDRV.player() && SKDRV.get(followTr) === SKDRV.player(); if (k === 'swk0') { P.push(k, 0, 0, .006); k = 'brk3'; } else if (k === 'swk1') { P.push(k, 0, 0, .006); k = 'brk0'; }
  if (k.startsWith('brk')) { const i = +k.slice(3); wcSound('latch', .7); if (i === 13) { P.push(k, 0, -.002, 0); hornSound(); sw('鳴警笛'); return; } b[i] = b[i] ? 0 : 1; if (i === 3) { st.light = b[i]; updInsideUI(); } const E = cabE(st), M = CABSW[i]; CAB.t = 1; // the panel follows at once
    if (i === 7 && b[i]) wcSound('beep'); if (i === 6 && b[i]) radioSnd('burst'); if (i === 11 && !b[i]) tone([1180, 1180, 1180, 1180], .14, 'square', .05, .22); if (i === 4 || i === 5) { if (!b[4] && !b[5]) { tone([1320, 990], .32, 'sine', .08, .2); sw(drv ? 'ATC 兩組都關了，不顯示限速，也不會自動煞車' : 'ATC 兩組都關了，不顯示限速'); return; } tone([1320], .2, 'sine', .07); }
    if (b[i] && !b[9] && (i === 0 || i === 3 || i === 12)) { sw('輔助電源關著，這個沒有電'); return; } if (drv && !b[i] && (i === 8 || i === 10)) { sw(i === 8 ? '控制電源：關，螢幕都暗了，也不能加速' : '關門電路：切斷，門不會關，也不能發車'); return; } sw(M[b[i] ? 0 : 1]); return; }
  if (CABDR[k]) { const d = st.dr || (st.dr = {}); if (k === 'cd1' && !d[k] && st.seat) { sw('先收起折疊椅，櫃門才打得開'); return; } d[k] = d[k] ? 0 : 1; wcSound(d[k] ? 'latch' : 'clack', .7); sw(CABDR[k][d[k] ? 1 : 2]); return; }
  if (k === 'pedal') { P.push(k, 0, -.012, -.006); hornSound(); sw('鳴警笛'); return; }
  if (k.startsWith('key')) { P.push(k, .0035, 0, 0); CAB.t = 1; if (!b[6]) { wcSound('btn', .5); sw('無線電沒開，按鍵沒反應'); return; } if (CRD) { const r = CRD.key(+k.slice(3)); radioMsg(r); if (r === 'end') st.phone = 0; } return; }
  if (k === 'phone') { st.phone = st.phone ? 0 : 1; wcSound('clack', .5); CAB.t = 1; if (!st.phone) { if (CRD) CRD.end(); sw('掛回列車電話'); } else if (b[6] && CRD) { CRD.call(); sw('拿起列車電話，正在呼叫指令所'); } else sw('拿起列車電話，但無線電沒開，沒有聲音'); return; }
  if (k === 'alarm' || k === 'sos') { P.push(k, k === 'sos' ? .004 : .003, 0, k === 'sos' ? 0 : -.004); CAB.t = 1; wcSound('btn'); if (!b[6]) { sw('無線電沒開，發不出去'); return; } CSOS.t = CSOS.t > 0 ? 0 : 7; if (CSOS.t) tone([1480, 1110, 1480, 1110, 1480, 1110, 1480, 1110], .2, 'square', .045, .22); sw(CSOS.t ? '緊急無線電發報中（只是模擬，車照常開）' : '緊急無線電已停止'); return; }
  wcSound('btn'); if (k === 'green' || k === 'ack') { P.push(k, -.003, 0, -.008); if (CSOS.t > 0) { CSOS.t = 0; CAB.t = 1; sw('緊急無線電已停止'); return; } sw('確認鈕：已按'); return; }
  if (k.startsWith('push')) { P.push(k, 0, -.005, 0); mvDo(['wip', 'shade', 'light'][n]); return; }
  const kn = st.kn || (st.kn = [1, 1, 1]); kn[n] = (kn[n] + 1) % 3; sw(n === 0 ? `儀表亮度：${['暗', '一般', '亮'][kn[0]]}` : n === 1 ? `空調溫度：${[22, 24, 26][kn[1]]}°C` : `駕駛室燈亮度：${['暗', '一般', '亮'][kn[2]]}`); }
// a tap in the driver's seat on the shade or a wiper
function cabTap(cx, cy, dry) { if (!cabV() || !CAB.gear) return false; const rc = levRay(cx, cy), k = cabPart(rc.ray); if (k) { if (!dry) cabPress(k); return true; } const h = CAB.gear.hit(rc, false); if (!h) return false; if (!dry) mvDo(h.k); return true; }
// per frame: everything that is on its way, in the car you are in and the two beside it
// ---------- your hand on a table: it goes to the lever, turns it aside, takes the edge and leads the table down; on the way up it pushes the table home and turns the lever back ----------
// S.hj: { kind: 'tr' | 'side' | 'wall', T (the row or the wall tables), i, h: which hand, st: what it holds now, k: 0 at rest .. 1 there, x: on its way from one hold to the next, g: the hold }
const _hj = new THREE.Vector3(), meOn = () => !!(ME && ME.ready !== false && ME.P.G.visible);
function handNeed(J) { if (J.kind === 'wall') return J.T.q[J.i] !== (J.T.st[J.i] || 0) ? 'edge' : ''; const s = J.T.q.s[J.i], t = J.T.st.s[J.i]; if (J.kind === 'side') return s.side !== t.side ? 'side' : ''; const lev = J.T.row.kin[1 + J.i * PS + 8]; return t.tr > 0 ? (lev && s.lt < 1 && !s.tr ? 'lev' : s.tr !== t.tr ? 'edge' : '') : s.tr > 0 ? 'edge' : lev && s.lt > 0 ? 'lev' : ''; }
function handTo(J, st) { const v = _hj; if (J.kind === 'wall') J.T.edge(J.i, v, J.fx * J.hx * .05); else if (!J.T.grab(J.i, st, v, st === 'edge' ? (J.T.q.turn > .5 ? -1 : 1) * J.fx * J.hx * .055 : 0)) return null; return holdTable(st, v, J.fx, J.hx, J.kind === 'wall' ? J.T.q[J.i] : Math.min(1, J.T.q.s[J.i].tr)); }
function handJob(S, kind, T, i) { const J0 = S.hj; if (J0 && J0.T === T && J0.i === i && J0.kind === kind && J0.seat === S.seat) return; if (J0) { if (J0.T.hand && J0.T.hand.i === J0.i) J0.T.hand = null; } if (!meOn() || (S.seat == null && S.mvs > .08)) { S.hj = null; return; }
  const s = S.seat != null ? S.I.v.seats[S.seat] : null; if (s && s.room != null) return; const fx = s ? seatDir(S.I, s) : Math.cos(S.yaw) >= 0 ? 1 : -1, J = { kind, T, i, fx, hx: 1, h: 'R', st: '', k: 0, x: 1, g: null, seat: S.seat, I: S.I }, st = handNeed(J) || 'edge'; if (kind === 'side') { const za = T.row.z0 + .025 + T.row.sw * T.armOf(i) - T.zm, zs = T.row.z0 + .025 + T.row.sw * (i + .5) - T.zm; J.hx = (za - zs) > 0 ? 1 : -1; }
  else { const g = handTo(J, st), sx = s ? s.x - .13 * fx : S.p.x, sz = s ? s.z : S.p.z, dx = (g.at.x - sx) * fx, rz = (g.at.z - sz) * fx; if (rz < -.16) J.hx = -1; const d = Math.hypot(dx, rz - J.hx * .16, g.at.y - IFY - (s ? 1.075 : 1.4)); if (dx < .1 || Math.abs(rz) > .6 || d > (s ? 1.02 : .66)) { S.hj = null; return; } }
  J.h = J.hx > 0 ? 'R' : 'L'; if (J0 && J0.h === J.h && J0.g) { J.k = J0.k; J.g = J0.g; } S.hj = J; T.hand = { i, ok: false }; }
function handStep(S, dt) { const J = S.hj; if (!J) { S.hk = (S.hk || 0) * (1 - ez(dt, 6)); if (S.hk < .002) S.hk = 0; return; } const live = J.seat === S.seat && J.I === S.I && meOn() && !(S.seat == null && S.mvs > .08), need = live ? handNeed(J) : '';
  if (need && need !== J.st) { J.from = J.k > .05 && J.g ? J.g : null; J.st = need; J.x = J.from ? 0 : 1; } if (need) { J.k = Math.min(1, J.k + dt / .26); J.x = Math.min(1, J.x + dt / .15); } else J.k = live ? J.k - dt / .4 : 0;
  const ok = !!need && J.k >= 1 && J.x >= 1 && (S.fw || 0) > (J.lean || 0) - .05; if (J.T.hand && J.T.hand.i === J.i || need) J.T.hand = need ? { i: J.i, ok } : null; S.hk = (S.hk || 0) + (1 - (S.hk || 0)) * ez(dt, need ? 7 : 0); if (J.k <= 0) S.hj = null; }
// how far you lean out of your seat for it, and the hold itself, once everything has moved
function handHold(S, dt) { const J = S.hj; let to = 0, hands = null; if (J) { let g = J.st && handTo(J, J.st); if (g) { if (J.x < 1 && J.from) g = mixHold(J.from, g, J.x); J.g = g; hands = { [J.h]: { ...g, k: J.k } }; if (S.seat != null) { const s = S.I.v.seats[S.seat], d = Math.hypot(g.at.x - s.x + .13 * J.fx, g.at.y - IFY - 1.075, g.at.z - s.z - J.fx * J.hx * .155); J.lean = Math.min(.42, Math.max(0, d - .535) / .46); to = J.lean * Math.min(1, J.k * 1.6); } } }
  S.fw = (S.fw || 0) + (to - (S.fw || 0)) * ez(dt, 9); if (!J && S.fw < .001) S.fw = 0; return hands; }
function mvFrame(S, cs, dt) { handStep(S, dt); const now = performance.now(), chk = now - (IN_.mvT || 0) > 600; if (chk) IN_.mvT = now;
  for (const j of [S.ci - 1, S.ci, S.ci + 1]) { const I = cs.ins && cs.ins[j]; if (!I || !I.mv || I.g.parent !== IN_.G) continue; const px = j === S.ci ? S.p.x : (j > S.ci ? CL / 2 : -CL / 2), M = I.mv; I.lx0 = px;
    M.blinds.step(dt); if (M.tabs) M.tabs.step(dt); M.bins.step(dt, px, (k, g) => wcSound(k, g)); if (M.folds.L.length) { const rm = j === S.ci && curRoom(S); M.folds.step(dt, k => k === 'hat' || rm && rm.R.k === k || (I.rd[k] && I.rd[k].o > .01)); } if (M.vend.length) vendStep(I, dt);
    let back = false; for (const [k, R] of M.live) { R.step(dt); if (R.snd) { if (j === S.ci) wcSound(R.snd, .5); R.snd = ''; } if (R.idle && j === S.ci) { M.live.delete(k); delete M.st.rows[k]; R.dispose(); back = true; } } if (back) { I.lx = null; seatLod(I, px); } // the shared seats take the row back in this very frame: seatLod has already run, so waiting for the next one leaves a hole for a frame
    if (chk && j === S.ci && M.live.size) for (const [k, R] of M.live) for (const s of rowSeats(I, k)) if (seatOthers(S, s)) { const st = R.st; if (st.turn) st.turn = 0; const q = st.s[placeOf(st, s.i, s.n)]; q.r = q.side = q.leg = 0; } // somebody sits down there: they put their seat right
    if (chk && j === S.ci) for (const [k, R] of M.live) for (const s of rowSeats(I, k)) { const q = R.st.s[placeOf(R.st, s.i, s.n)]; if (!q.tr) continue; const f = seatDir(I, s), b = I.v.seats.find(p => p.rk && Math.abs(p.z - s.z) < .12 && (s.x - p.x) * f > .3 && (s.x - p.x) * f < 1.45); if (b && seatOthers(S, b)) q.tr = 0; } } }
// your eyes when the back leans: they swing round the same axis as the back; S.eye0 is where they would be sitting up, for the body
function mvEye(S) { const e = S.p.clone(), s = S.seat != null ? S.I.v.seats[S.seat] : null; S.lean = 0; S.eye0 = null; if (!s || !s.rk) return e; const R = S.I.mv.live.get(s.rk); if (!R) return e; const g = placeOf(R.st, s.i, s.n), P = R.P[1 + g * PS], D0 = Math.atan2(P[1], P[0]), D = D0 * (1 - (S.hk || 0)), f = seatDir(S.I, s), sl = P[2] - (-.25 - Math.cos(D0) * -.25 + Math.sin(D0) * .47); if (Math.abs(D0) < 1e-4) return e;
  S.lean = D; e.x += f * sl; S.eye0 = e.clone(); const rx = (e.x - f * sl - s.x) * f + .25, ry = e.y - IFY - .47; e.x = s.x + f * (-.25 + sl + Math.cos(D) * rx - Math.sin(D) * ry); e.y = IFY + .47 + Math.sin(D) * rx + Math.cos(D) * ry; return e; }
const mvHead = (S, e) => { const s = S.seat != null ? S.I.v.seats[S.seat] : null; return s && s.rk ? new THREE.Vector3(e.x, e.y, s.z) : e; }; // you lean a little out of the middle to see more, your body stays between the armrests
// your body leans back with the seat, turned about the hips, and the legrest lifts your legs
function mvBody(M, S, lean) { const G = M.P.G, s = S.I.v.seats[S.seat], R = s && s.rk && S.I.mv.live.get(s.rk); const leg = R ? R.q.s[placeOf(R.st, s.i, s.n)].leg : 0;
  if (leg > .01) { const a = leg * leg * (3 - 2 * leg) * 1.02, feet = {}, rest = x => ({ at: [x * .115, RESTY, RESTZ], pole: [x * .6, -.6, .5], f: [-x * .25, -.2, -1], p: [0, -1, 0], curl: .3 }), w = Math.atan2(Math.sin(S.yaw - Math.PI / 2 - G.rotation.y), Math.cos(S.yaw - Math.PI / 2 - G.rotation.y)); for (const [n, x] of [['R', 1], ['L', -1]]) feet[n] = [x * .1, .53 - .47 * Math.cos(a) - .06 * (1 - a), -.4 - .46 * Math.sin(a), a * .9, -x * .12]; bodyPose(M.P, { head: [Math.max(-1.25, Math.min(1.25, w)), S.pitch], hands: S.hj ? M.hs : { R: rest(1), L: rest(-1) }, feet, hip: [0, SITH, 0], lean: -.2 + (S.fw || 0), knee: .12 }); }
  if (lean > .002) { const c = Math.cos(lean), n = Math.sin(lean), y = G.rotation.y; G.rotation.x = lean; G.position.y += SITH * (1 - c); G.position.x -= Math.sin(y) * SITH * n; G.position.z -= Math.cos(y) * SITH * n; } }
// ---------- toilets you can use: flush, washlet spray, urinal sensor, auto faucets, call button, door lock ----------
const WCN = 70; let WCM = null;
function wcMats() { return WCM || (WCM = { lid: new THREE.MeshStandardMaterial({ color: 0xf4f2ed, roughness: .35, metalness: .02 }), drop: new THREE.PointsMaterial({ color: 0xcfeeff, size: .016, transparent: true, opacity: .9, depthWrite: false }) }); }
// start the water of one bowl or urinal (its meshes are made when you first come in, so pressing never waits for them)
const wcWater = (I, q, kind) => q.w || (q.w = water(kind, I.g, (q.b || q.u).m, new THREE.Vector3(...(q.b || q.u).lamp))), wcFlush = (I, q, kind) => { const w = wcWater(I, q, kind); w.t = 0; w.ph = 0; };
let WCB = null;
function wcSound(kind, g = 1) { if (!SND.on || !SND.ctx || !SND.out) return null; const C = SND.ctx, t = C.currentTime, src = C.createBufferSource(), f = C.createBiquadFilter(), g2 = C.createGain();
  src.buffer = WCB || (WCB = noiseBuf(C, false)); src.loop = true; g2.gain.value = 0; src.connect(f).connect(g2).connect(SND.out);
  if (kind === 'flush') { // the rinse, then the valve opens with the loud pull of the vacuum
    f.type = 'bandpass'; f.Q.value = .5; f.frequency.setValueAtTime(2600, t); g2.gain.setTargetAtTime(.2, t, .06); g2.gain.setValueAtTime(.2, t + 1.42); g2.gain.linearRampToValueAtTime(1, t + 1.5); f.frequency.setValueAtTime(2600, t + 1.42); f.frequency.exponentialRampToValueAtTime(520, t + 1.52); f.frequency.linearRampToValueAtTime(1500, t + 1.95);
    g2.gain.setTargetAtTime(.1, t + 1.95, .1); g2.gain.setTargetAtTime(0, t + 2.5, .25); src.start(t); src.stop(t + 4); return null; }
  if (kind === 'uflush') { f.type = 'lowpass'; f.frequency.value = 2400; g2.gain.setTargetAtTime(.24, t, .12); g2.gain.setTargetAtTime(0, t + 2.7, .45); src.start(t); src.stop(t + 5); return null; }
  if (kind === 'btn' || kind === 'latch') { f.type = 'bandpass'; f.Q.value = 2; f.frequency.value = kind === 'btn' ? 2100 : 900; g2.gain.linearRampToValueAtTime(kind === 'btn' ? .5 : .9, t + .004); g2.gain.setTargetAtTime(0, t + .012, .012); src.start(t); src.stop(t + .12); return null; }
  if (kind === 'flap' || kind === 'bottle' || kind === 'clack') { // a steel flap falling shut, something hard dropping into the bin, a table or armrest reaching its stop
    f.type = 'bandpass'; f.Q.value = kind === 'flap' ? .9 : 2.2; const hz = kind === 'flap' ? 520 : kind === 'bottle' ? 1500 : 760; for (const [d, a] of kind === 'bottle' ? [[0, 1], [.09, .55], [.15, .3]] : [[0, 1], [.05, .35]]) { f.frequency.setValueAtTime(hz * 1.4, t + d); f.frequency.exponentialRampToValueAtTime(hz * .6, t + d + .05); g2.gain.setValueAtTime(1.1 * g * a, t + d + .002); g2.gain.setTargetAtTime(0, t + d + .006, .02); } src.start(t); src.stop(t + .4); return null; }
  if (kind === 'paper' || kind === 'cloth') { f.type = 'highpass'; f.frequency.value = kind === 'paper' ? 2600 : 900; const n = kind === 'paper' ? 5 : 12; for (let k = 0; k < n; k++) { const d = k * .045; g2.gain.setValueAtTime((kind === 'paper' ? .22 : .09) * g * (.5 + .5 * ((k * 7) % 3) / 2), t + d); g2.gain.setTargetAtTime(.01, t + d + .01, .016); } g2.gain.setTargetAtTime(0, t + n * .045, .03); src.start(t); src.stop(t + n * .045 + .3); return null; }
  if (kind === 'knock') { f.type = 'bandpass'; f.Q.value = 1.4; f.frequency.setValueAtTime(420, t); f.frequency.exponentialRampToValueAtTime(190, t + .06); g2.gain.linearRampToValueAtTime(2.2 * g, t + .003); g2.gain.setTargetAtTime(0, t + .008, .022); src.start(t); src.stop(t + .25); return null; }
  if (kind === 'door') { f.type = 'lowpass'; f.frequency.setValueAtTime(260, t); f.frequency.linearRampToValueAtTime(520, t + .4); g2.gain.setTargetAtTime(.5, t, .08); g2.gain.setTargetAtTime(0, t + 1.2, .14); src.start(t); src.stop(t + 2.2); return null; } // the small door motor
  if (kind === 'beep') { src.disconnect(); for (let k = 0; k < 3; k++) { const o = C.createOscillator(), og = C.createGain(); o.frequency.value = k % 2 ? 660 : 880; og.gain.setValueAtTime(0, t + k * .35); og.gain.linearRampToValueAtTime(.25, t + k * .35 + .02); og.gain.linearRampToValueAtTime(0, t + k * .35 + .3); o.connect(og).connect(SND.out); o.start(t + k * .35); o.stop(t + k * .35 + .32); } return null; }
  f.type = 'highpass'; f.frequency.value = kind === 'jet' ? 2600 : 1700; g2.gain.setTargetAtTime(kind === 'jet' ? .16 : .1, t, .08); src.start(t);
  return { stop: () => { const n = C.currentTime; g2.gain.setTargetAtTime(0, n, .06); src.stop(n + .4); } }; }
const curRoom = S => S && S.I.rd ? S.I.rd.find(st => inRoom(st.R, S.p.x, S.p.z)) : null;
// what a press does: a remote button, the flush plate, the urinal sensor or a call button (from a tap in 3D or the panel on screen)
function wcAct(a, f) { if (FT.here) { if (FT.on && FWC.n) footWcAct(a); return; } const S = IN_.st; if (!S || !S.I.bw) return; if (a === 'wash') { washHands(); return; } if (a === 'loo') { useLoo(); return; } const rin = f ? S.I.rd[f.k] : curRoom(S); if (!rin) return; if (f && f.door) { doorPress(rin, a.slice(1)); return; } const k = rin.R.k, now = performance.now();
  if (a === 'sos') { wcSound(CREW.c && CREW.c.st === rin ? 'btn' : 'beep'); CREW.press(S.cs, S.ci, S.I, rin); return; }
  const u = S.I.ur.find(q => q.u.k === k); if (u && (a === 'flush' || a === 'uflush')) { if (!u.w || u.w.t < 0 || u.w.t > 2.4) { wcFlush(S.I, u, 'ur'); wcSound('uflush'); if (S.ur) S.fl = 0; } return; }
  const B = S.I.bw.find(q => q.b.k === k); if (!B) return;
  if (a === 'lid') { B.lidUp = !B.lidUp; return; }
  if (a === 'flush') { if (B.w && B.w.t >= 0 && B.w.t < 2.2) return; if (B.jet) wcJet(B, null); wcFlush(S.I, B, 'wc'); wcSound('flush'); return; }
  if (a === 'stop') { if (B.jet) { wcJet(B, null); inMsg('已停止'); } return; }
  if (a === 'oshiri' || a === 'bidet') { wcJet(B, B.jet === a ? null : a); if (B.jet) inMsg(a === 'oshiri' ? 'おしり洗淨中（按「止」停止）' : 'ビデ洗淨中（按「止」停止）'); } }
function wcJet(B, kind) { B.jet = kind; B.jt = performance.now(); B.pts.visible = B.nz.visible = !!kind; if (kind && !B.snd) B.snd = wcSound('jet'); if (!kind && B.snd) { B.snd.stop(); B.snd = null; } }
// the tap within reach; washing hands runs the water for a few seconds and turns your eyes to the basin
function nearTap(S) { if (!S || S.seat != null || !S.I || !S.I.tp) return null; let b = null, bd = 1.1; for (const q of S.I.tp) { const dx = Math.abs(S.p.x - q.t.x), dz = Math.abs(S.p.z - q.t.z), d = Math.hypot(dx, dz); if (dx < .62 && d < bd && Math.sign(q.t.z) * S.p.z > S.I.v.pz - .25) { bd = d; b = q; } } return b; }
function washHands(q) { const S = IN_.st; q = q || nearTap(S); if (!q) return; const now = performance.now(); if (q.hold > now + 800) { q.hold = 0; return; } DOWN.on = false; q.hold = now + 8000; const t = q.t, n = Math.sign(t.z), v = S.I.v; // you step up to the basin, straight in front of the tap, as close as it lets you
  let d = .46; while (d < .9 && inBlocked(v, t.x, t.z - n * d, FRR + .02, S.I)) d += .02; S.ws = d < .9 ? { x: t.x, z: t.z - n * d, q } : null; const dz = S.ws ? d : Math.max(.3, Math.abs(t.z - S.p.z)); IN_.look = { yaw: S.ws ? -n * Math.PI / 2 : Math.atan2(S.p.z - t.z, t.x - S.p.x), pitch: Math.max(-1, Math.atan2(t.y - .1 - S.p.y + .13, dz - .1)), t: now }; }
function washStep(S, mv, dt) { const w = S.ws; if (!w) return; const off = mv > .08 || S.seat != null || (!IN_.look && -Math.sin(S.yaw) * Math.sign(w.q.t.z) < .25); if (off || w.q.hold < performance.now()) { if (off) w.q.hold = 0; /* you walk off or turn away: done */ S.ws = null; return; } const k = ez(dt, 6), x = S.p.x + (w.x - S.p.x) * k, z = S.p.z + (w.z - S.p.z) * k; if (!inBlocked(S.I.v, x, S.p.z, FRR, S.I)) S.p.x = x; if (!inBlocked(S.I.v, S.p.x, z, FRR, S.I)) S.p.z = z; }
// the toilet: sit down on it or get up again; the urinal: step up to it, holding the bars, or step away (it rinses by itself)
function useLoo() { const S = IN_.st, rin = curRoom(S); if (!rin) return; const k = rin.R.k, B = S.I.bw.find(q => q.b.k === k), U = S.I.ur.find(q => q.u.k === k), v = S.I.v;
  if (B) { if (S.seat != null) standUp(S); else { B.lidUp = true; const i = v.seats.findIndex(s => s.room === k); if (i >= 0) sitAt(S, i); } }
  else if (U) { const n = Math.sign(U.u.z), Z = d => n * (v.WI - d); S.fl = null; if (S.ur) leaveUr(S, U); else { S.p.x = U.u.x; S.p.z = Z(.53); S.yaw = n > 0 ? -Math.PI / 2 : Math.PI / 2; S.pitch = -.12; S.ur = U; } }
  updInsideUI(); }
function leaveUr(S, U) { S.ur = null; if (S.p.z) { const z = Math.sign(U.u.z) * (S.I.v.WI - .86); if (!inBlocked(S.I.v, S.p.x, z, .16, S.I)) S.p.z = z; } if (!U.w || U.w.t < 0 || U.w.t > 2.4) { wcFlush(S.I, U, 'ur'); wcSound('uflush'); } U.done = true; updInsideUI(); }
function toggleLock() { if (FT.here) { if (FT.on && FWC.n && FWC.n.room) wcDoor('lock'); return; } const S = IN_.st; if (!S) return; const rin = curRoom(S); if (rin && !rin.R.curtain) doorPress(rin, 'lock'); }
// per frame, the car you are in: water in the bowls, the spray, urinal film, faucets, call buttons
function wcFrame(I, S, dt) { const now = performance.now(), tS = now / 1000, lit = Math.min(1, .35 + .6 * CAB.amb.intensity), rin = curRoom(S);
  if (rin && !rin.warm) { rin.warm = true; const q = I.bw.find(q => q.b.k === rin.R.k) || I.ur.find(q => q.u.k === rin.R.k); if (q) { const w = wcWater(I, q, q.b ? 'wc' : 'ur'); for (const m of w.ms) m.visible = true; inTurn(I.g, cabCam, cabScene).catch(() => { }); for (const m of w.ms) m.visible = false; } }
  for (const B of I.bw || []) { const b = B.b; const lt = B.lidUp ? 1 : 0; if (Math.abs(lt - B.la) > .001) { B.la += (lt - B.la) * ez(dt, 6); B.lg.rotation.z = B.la * (Math.PI / 2 + .12); }
    if (B.w) waterStep(B.w, dt, lit);
    if (B.jet) { if (now - B.jt > 30000) wcJet(B, null); else { const bid = B.jet === 'bidet', ext = Math.min(1, (now - B.jt) / 600), nx = b.x - b.dir * (.13 - (bid ? .1 : .07) * ext);
        B.nz.scale.x = .02 + .12 * ext; B.nz.position.x = b.x - b.dir * (.19 - .06 * ext - (bid ? .03 : 0) * ext);
        const P = B.pts.geometry.attributes.position, A = P.array, T = .4, vy = 1.9 * ext, vx = b.dir * (bid ? .22 : -.12);
        for (let k = 0; k < WCN; k++) { const tt = ((tS / T + k / WCN) % 1) * T, j = hsh(k * 3.7) - .5; A[k * 3] = nx + vx * tt + j * .01; A[k * 3 + 1] = b.y + .04 + vy * tt - 4.9 * tt * tt; A[k * 3 + 2] = b.z + j * .02 * tt * 6; }
        P.needsUpdate = true; } } }
  for (const U of I.ur || []) { const u = U.u, d = Math.hypot(S.p.x - u.x, S.p.z - u.z);
    if (d < .8 && S.seat == null) U.nearT += dt; else { if (U.nearT > 1.5 && !U.done) { wcFlush(I, U, 'ur'); wcSound('uflush'); } U.nearT = 0; U.done = false; } // the sensor flushes once you step away
    if (U.w) waterStep(U.w, dt, lit); }
  washLit(lit); for (const Tp of I.tp || []) { const t = Tp.t, dx = Math.abs(S.p.x - t.x), dz = Math.abs(S.p.z - t.z), hold = Tp.hold > now && dx < .7 && dz < 1.2, on = S.seat == null && (hold || dx < .32 && dz < .62); if (!Tp.w && dx < .7 && dz < 1.2) { const O = t.w.O; Tp.w = tapWater(I.g, { spout: O.spout, hit: O.hit, fwd: O.throw, b: O.b, m: t.w.M, dark: O.look.kind === 's5' }); } // the sensor tap runs while you stand at it
    if (Tp.w) tapStep(Tp.w, on, dt, lit); if (on !== Tp.on) { Tp.on = on; if (on) Tp.snd = wcSound('tap'); else if (Tp.snd) { Tp.snd.stop(); Tp.snd = null; } } }
  if (I.wash) { const q = I.wash.find(q => q.cords && Math.abs(S.p.x - q.w.c) < 1.2); if (q) norenStep(new THREE.Vector3(S.p.x - q.w.c, 0, S.p.z - q.cords.position.z), tS % 1000); }
  }
// the member of staff who answers the call button (crewcall.js), and the question she asks you, with its answers
const CREW = new CrewCall({ CL, F: IFY, shut: (I, x, dir) => { for (const D of I.gd) { const d = (D.pp.x - x) * dir; if (d > .1 && d < .5 && D.o < .8) return true; } const D = I.crew, d = D ? (D.q.x - x) * dir : 9; return d > .1 && d < .5 && D.o < .8; }, get gl2() { return renderer.capabilities.isWebGL2; }, msg: t => inMsg(t), ask: (t, help) => { IN_.ask = t ? { t, help } : null; updInsideUI(); }, inRoom: (R, x, z) => inRoom(R, x, z), warm: G => { if (renderer.capabilities.isWebGL2) inTurn(G, cabCam, cabScene).catch(() => { }); },
  knock: g => wcSound('knock', g), openDoor: st => { const R = st.R; if (st.locked) { st.locked = false; wcSound('latch'); } st.want = false; st.ot = performance.now(); if (!st.open) { st.open = true; if (R.el) wcSound('door'); } updInsideUI(); } });
function roomPose(st) { const R = st.R; if (R.curtain) { st.c.set(st.o); return; }
  st.m.position.x = R.dX + st.o * R.sl * (R.dw - .06); }
const inRoom = (R, x, z) => !R.curtain && x > R.r0 && x < R.r1 && R.sd * z > Math.abs(R.zf) + .03;
// the door or curtain you are at: the one of the room you are in, else the nearest within reach
function doorNear(S) { if (!S || S.seat != null || !S.I.rd) return null; let best = null, bd = 9;
  for (const st of S.I.rd) { const R = st.R; if (inRoom(R, S.p.x, S.p.z)) return st; const c = R.curtain ? (R.a + R.b) / 2 : R.el ? R.dX - R.sl * .1 : R.dX, w = R.curtain ? (R.b - R.a) / 2 - .2 : R.el ? .3 : 0, dx = Math.sign(c - S.p.x) * Math.max(0, Math.abs(S.p.x - c) - w), dz = (R.curtain ? R.z : R.zf) - S.p.z,
      l = Math.hypot(dx, dz), cv = l > .02 ? (Math.cos(S.yaw) * dx - Math.sin(S.yaw) * dz) / l : 1, d = l * (1.5 - .9 * cv), inA = R.curtain && S.p.z > R.z - .05 && S.p.x > R.a && S.p.x < R.b; if (inA) return st; if (l < (R.curtain ? .95 : 1.3) && (cv > .3 || l < .12) && d < bd) { bd = d; best = st; } } // only one in front of you, and the one you look at counts as nearer; in an alcove it is its own curtain
  return best; }
function inMsg(t) { IN_.msg = { t, until: performance.now() + 3500 }; updInsideUI(); }
const inDoorway = (R, x, z, e = 0) => x > R.d0 - e && x < R.d1 + e && Math.abs(z - R.zf - R.sd * .03) < .18; // standing in the opening itself
// the electric toilet doors: the green button opens, the red one closes; closed from inside it also locks (as on the Tokaido cars), and the lock button locks or unlocks a shut door.
// A door nobody closes shuts by itself after a while but stays unlocked, and it opens again if someone is in the way.
const DOOR_AUTO = 10000;
function doorPress(st, a) { const S = IN_.st; if (!S || !st) return; const R = st.R, ins = inRoom(R, S.p.x, S.p.z), now = performance.now(); st.pr = { a, out: !ins, t: now }; wcSound('btn');
  const move = o => { st.open = o; if (o) st.ot = now; wcSound('door'); };
  if (a === 'open') { if (st.locked && !ins) inMsg('使用中（裡面有人上鎖）'); else { if (st.locked) { st.locked = false; wcSound('latch'); } st.want = false; if (!st.open) move(true); else st.ot = now; } }
  else if (a === 'lock' && !ins) { }
  else if (a === 'lock' && st.locked) { st.locked = false; wcSound('latch'); inMsg('已開鎖'); }
  else { if (st.open) { if (inDoorway(R, S.p.x, S.p.z)) { inMsg('站在門口關不了門，往裡面或外面走一步'); return; } move(false); } if (ins) { st.want = true; doorShut(st); } }
  updInsideUI(); }
function doorShut(st) { if (st.want && !st.open && st.q === 0 && !st.locked) { st.want = false; st.locked = true; wcSound('latch'); inMsg('門關好了，已上鎖，門外亮「使用中」'); updInsideUI(); } }
// each frame: the leaf slides at an even pace with a soft start and stop, the same at any frame rate
function doorStep(st, dt, x, z, here, inside) { const R = st.R, now = performance.now(), T = .75 + (R.dw - .06) * 1.45;
  if (st.open && here && now - st.ot > DOOR_AUTO) { if (inDoorway(R, x, z, .05)) st.ot = now - DOOR_AUTO + 2500; else { st.open = false; wcSound('door'); if (inside) inMsg('門自動關上了，還沒上鎖（按「閉」或「鍵」上鎖）'); } }
  if (!st.open && st.q > 0 && here && inDoorway(R, x, z)) { st.open = true; st.ot = now; st.want = false; wcSound('door'); inMsg('感應到門口有人，門重新打開'); }
  const q = Math.max(0, Math.min(1, st.q + (st.open ? dt : -dt) / T)); if (q !== st.q) { st.q = q; st.o = q * q * (3 - 2 * q); roomPose(st); if (q === 0) doorShut(st); } }
// which buttons and lamps are lit
function doorLights(I) { const now = performance.now(); I.v.plit.forEach((q, i) => { const st = I.rd[q.room], shut = !st.open && st.q === 0, hint = st.hint > now && Math.floor(now / 220) % 2 === 0; let c;
    if (q.k === 'lamp') c = st.sos && Math.floor(now / 400) % 2 ? 'call' : st.locked || st.sos ? 'busy' : 'free';
    else if (st.pr && st.pr.a === q.k && st.pr.out === q.out && now - st.pr.t < 260) c = 'hit';
    else { const on = q.k === 'open' ? !st.open && !(q.out && st.locked) : q.k === 'close' ? st.open : !!st.locked; c = q.k + (on && !hint ? '1' : '0'); }
    if (c !== I.pl.c[i]) { I.pl.c[i] = c; setCell(I.pl.geo, i, c); } }); }
function toggleDoor(st) { const S = IN_.st; if (!st || !S) return; const R = st.R; if (R.el) { doorPress(st, st.open ? 'close' : 'open'); return; }
  if (!R.curtain && st.open && S.p.x > R.d0 - .18 && S.p.x < R.d1 + .18 && Math.abs(S.p.z - R.zf) < .26) { inMsg('站在門口關不了門，往裡面或外面走一步'); return; }
  if (!R.curtain && R.lock && !st.unl) { st.unl = true; inMsg('多目的室平常是鎖著的，車掌幫你開鎖了'); }
  st.open = !st.open; updInsideUI(); }
function doorLabel(st) { const R = st.R; return R.curtain ? (st.open ? '拉開簾子' : '拉上簾子') : st.open ? '關門' : st.locked ? (inRoom(R, IN_.st.p.x, IN_.st.p.z) ? '開鎖開門' : '使用中') : R.lock && !st.unl ? '請車掌開門' : '開門'; }
function insideAct() { if (FT.here) { const q = FT.on && FT.nearDoor(8), w = FT.on && FWC.n; if (FSE.act) { FT.rise(); updInsideUI(); } else if (FSE.n) sitDown(FSE.n); else if (w && w.door) wcDoor('open'); else if (q) FT.board(q); return; } if (camState.mode === 3 || camState.mode === 4) { leaveSeat(); return; } const cb = IN_.st && cabAt(IN_.st); if (cb && cb.in) { takeSeat(); return; } const od = outDoor(IN_.st); if (od) { IN_.st.auto = { di: od.di, t: 0 }; return; } const st = doorNear(IN_.st); if (st) toggleDoor(st); else toggleSit(); }
function carNoOf(tr, n, i) { const cs = consists.get(tr), west = cs && /^(tokaido|sanyo|kyushu|nishi)$/.test(cs.line || ''), down = cs ? cs.down !== false : true; return (west ? down : !down) ? i + 1 : n - i; }
// move with collision: clamp to the walls, push out of seats, partitions and end walls one axis at a time
function inBlocked(v, x, z, r, I) { if (Math.abs(z) > v.WI - r) return true; for (const b of v.solid) if (x > b[0] - r && x < b[1] + r && z > b[2] - r && z < b[3] + r) return true;
  if (I && I.mv && I.mv.folds.blocks(x, z, r, IN_.st && IN_.st.I === I ? IN_.st.p : null)) return true; if (v.dsol) for (const b of v.dsol) if ((!I || !I.rd || I.rd[b[4]].o < .8) && x > b[0] - r && x < b[1] + r && z > b[2] - r && z < b[3] + r) return true; return false; }
// The seat under the finger: by its real shape, so a window seat seen past the one at the aisle is the window seat. [its number or null, how far]
const SEATLOOK = c => c === -1 || c === 3 || c === 5 || c === 9; // looked through: the base, tables, footrests, armrests
function seatAt(S, ray) { const v = S.I.v, o = ray.origin, d = ray.direction, bx = new THREE.Box3(), p = new THREE.Vector3(); let best = null, bd = 6; const put = (k, h) => { if (k != null && k >= 0 && h < bd) { bd = h; best = k; } }, box = (k, a, b, c, e, f, g) => { bx.min.set(a, b, c); bx.max.set(e, f, g); if (ray.intersectBox(bx, p)) put(k, p.distanceTo(o)); };
  const far = (s, k) => { for (const [x, y] of [[-.05, .5], [-.3 * seatDir(S.I, s), .85]]) { p.set(s.x + x, IFY + y, s.z); const t = p.clone().sub(o).dot(d), e = ray.distanceToPoint(p); if (t > 0 && t < 6 && e < .27 && e < fd) { fd = e; fb = k; ft = t; } } }; let fd = 1, fb = null, ft = 0;
  v.rowsets.forEach(q => q.xs.forEach((x, xi) => { if (Math.abs(x - o.x) > 6.5) return; const rk = q.id + ':' + xi, R = S.I.mv.live.get(rk), n = q.row.n; let h = rowHit(q.row, x, IFY, R, o, d); if (!h) return; const edge = h.part === 'arm' && (h.i === 0 || h.i === n); if (edge) h = { d: h.d, i: h.i ? n - 1 : 0 }; else h = rowHit(q.row, x, IFY, R, o, d, SEATLOOK); if (h) put(v.seats.findIndex(s => s.rk === rk && placeOf(R && R.st, s.i, n) === h.i), h.d); }));
  v.seats.forEach((s, k) => { if (!s.rk) { const b = s.bb; if (b) box(k, b[0], IFY, b[2], b[1], IFY + b[4], b[3]); else box(k, s.x - .45, IFY, s.z - .24, s.x + .32, IFY + 1.3, s.z + .24); return; } if (Math.abs(s.x - o.x) > 6.5) return; if (k !== S.seat && seatTaken(S, k)) box(k, s.x - .25, IFY + .5, s.z - .2, s.x + .25, IFY + 1.25, s.z + .2); /* whoever sits there */ else far(s, k); });
  return best == null && fb != null ? [fb, ft] : [best, bd]; }
function sitAt(S, k) { const s = S.I.v.seats[k]; S.seat = k; DOWN.on = false; DOWN.k = 0; if (s.room != null) { const bd = S.I.mv.folds.L.find(q => q.f.k === s.room && q.f.n === 'bed'), out = bd && S.I.mv.st.fold[bd.i] ? .3 * -Math.sign(s.pz) : 0; S.p.set(s.px, IFY + 1.17, s.pz + out); S.yaw = s.yaw; S.pitch = -.1; return; } const f = seatDir(S.I, s), w = s.win ? (s.z < 0 ? .85 : -.85) : 0; S.p.set(s.x - .12 * f, IFY + 1.17, s.z + (s.win ? (s.z < 0 ? .08 : -.08) : 0)); S.yaw = f > 0 ? w : Math.PI - w; S.pitch = -.04; }
// the window seat with the clearest view on one side of the train (1 right, -1 left, looking the way it runs), turned to the glass
function viewSeat(side) { const S = IN_.st; if (!S || !S.I) return; const v = S.I.v; let b = null; v.seats.forEach((s, k) => { if (!s.win || s.room != null || Math.sign(s.z) !== side) return; const tk = seatTaken(S, k) ? 9 : 0, ex = s.x - .12; for (const g of v.gl) { if (Math.sign(g[2]) !== side || g[3] < .4) continue; const c = Math.abs(g[0] - ex - .38) + Math.abs(s.x) * .02 + tk; if (!b || c < b.c) b = { c, k, g, s }; } }); if (!b) return;
  sitAt(S, b.k); const dx = b.g[0] - S.p.x, dz = Math.abs(b.g[2] - S.p.z), hw = b.g[3] / 2 - .05; S.yaw = -side * (Math.atan2(dz, dx - hw) + Math.atan2(dz, dx + hw)) / 2; S.pitch = -.05; updInsideUI(); }
function standUp(S) { if (S.seat == null) return; const s = S.I.v.seats[S.seat], v = S.I.v; S.seat = null; if (s.room != null) { S.p.set(s.ux, IFY + 1.6, s.uz); S.pitch = -.05; return; } const f = seatDir(S.I, s); S.p.set(s.x + .1 * f, IFY + 1.6, v.zAis); S.yaw = f > 0 ? 0 : Math.PI; S.pitch = -.05; }
function updInsideUI() { if (!hud) return; updInside0(); downUI(); }
function updInside0() { { const ft = FT.here; hud.querySelector('.wt').hidden = hud.querySelector('.pf').hidden = true; if (ft) { mvPanel(null); const D = window.SKDRV; hud.querySelector('.wt').hidden = !FT.on || !!(D && D.player()) || FT.doors.some(d => d.o > 0 && !d.no); hud.querySelector('.pf').hidden = !FT.on || !FT.others(); footHud(); return; } } const S = IN_.st, on = camState.mode === 5 && !followSt, sb = hud.querySelector('.sit'), jy = hud.querySelector('.joy'), ht = hud.querySelector('.ih');
  if (sb && ht && !sb.ro && window.ResizeObserver) { sb.ro = new ResizeObserver(() => { if (sb.offsetWidth) ht.style.maxWidth = `calc(100% - ${Math.max(130, sb.offsetWidth + 38)}px)`; }); sb.ro.observe(sb); } // the hint keeps clear of the button beside it in every language
  const rin = on && S && S.I ? curRoom(S) : null, lk = hud.querySelector('.lk'), wp = hud.querySelector('.wcp');
  { const q = hud.querySelector('.ask'), A = on ? IN_.ask : null; q.hidden = !A; hud.classList.toggle('asks', !!A); /* on a small screen the question takes the place of the room's buttons */ if (A) { q.firstElementChild.textContent = A.t; q.lastElementChild.hidden = !A.help; } }
  if (lk) { lk.hidden = !(rin && rin.R.el && !rin.open && rin.q === 0); lk.textContent = rin && rin.locked ? '開鎖' : '上鎖'; }
  if (wp) { const hasB = rin && S.I.bw && S.I.bw.some(q => q.b.k === rin.R.k), hasU = rin && S.I.ur && S.I.ur.some(q => q.u.k === rin.R.k); const tap = on && !!nearTap(S); wp.hidden = !(hasB || hasU || tap); for (const b of wp.querySelectorAll('button')) { const a = b.dataset.a; b.hidden = a === 'wash' ? !tap : /flush|sos|loo/.test(a) ? !(hasB || hasU) : !hasB; if (a === 'loo' && !b.hidden) b.textContent = hasB ? (S.seat != null ? '起身' : '坐下') : S.ur ? '離開小便斗' : '站到小便斗前'; } }
  mvPanel(on ? S : null); const nd = on ? doorNear(S) : null, cv = (camState.mode === 3 || camState.mode === 4) && !followSt, cb = on && S ? cabAt(S) : null; if (sb) { sb.hidden = !on && !cv; sb.textContent = cv ? '離開座位' : cb && cb.in ? '坐上駕駛座' : S && S.seat != null ? '起身走動' : on && outDoor(S) ? '下車' : nd ? doorLabel(nd) : '坐下'; } if (jy) jy.hidden = !on || !(IN_.touch || matchMedia('(pointer:coarse)').matches); if (ht) { const msg = IN_.msg && performance.now() < IN_.msg.until; ht.hidden = !on && !(cv && msg) || (!msg && (performance.now() > IN_.hintT || !!rin || (wp && !wp.hidden))); ht.textContent = msg ? IN_.msg.t : IN_.touch || matchMedia('(pointer:coarse)').matches ? '搖桿走動，推到底是快走・拖曳轉頭・雙指放大縮小・點座位坐下・點餐盤、窗簾、垃圾桶會動・按門邊的按鈕開關門・右上 ⋯ 設定可改方向與速度' : 'WASD／方向鍵走動・Shift 快走・X 蹲下・滑鼠轉頭・點座位坐下・點餐盤、窗簾、垃圾桶會動・F 開關門・L 上鎖・空白鍵 坐下／起身／開門・右上 ⋯ 設定可改方向與速度'; } }
// how car i+1 sits against car i for someone inside: the two gangways always meet in the middle, and the next car only turns and tips a
// little about that point, eased, as the rubber gangway and the dampers between real cars allow
const JYAW = .085, JPIT = .012, _jm = new THREE.Matrix4(), _jq = new THREE.Quaternion(), _je = new THREE.Euler();
function linkStep(cs, i, dt) { const Q = cs.jn || (cs.jn = []), A = cs.list[i].holder, B = cs.list[i + 1].holder; _je.setFromQuaternion(_jq.copy(A.quaternion).invert().multiply(B.quaternion), 'YZX'); const y = Math.max(-JYAW, Math.min(JYAW, _je.y)), z = Math.max(-JPIT, Math.min(JPIT, _je.z)), now = performance.now(); let q = Q[i];
  if (!q || now - q.t > 500) q = Q[i] = { y, z, t: now }; else { const k = ez(dt, 5), m = .1 * dt, c = (v, l) => Math.max(-l, Math.min(l, v)); q.y += c((y - q.y) * k, m); q.z += c((z - q.z) * k, m / 5); q.t = now; } /* at most 6 degrees a second */ return q; }
function linkM(cs, i, out) { const q = cs.jn && cs.jn[i] || linkStep(cs, i, .016); out.makeRotationFromEuler(_je.set(0, q.y, q.z, 'YZX')); return out.setPosition(-CL / 2, IFY, 0).multiply(_jm.makeTranslation(-CL / 2, -IFY, 0)); } // from car i+1 to car i
const apart = cs => !!cs.crId; // after a crash the cars really lie where they lie
function relM(cs, ci, j, out) { if (j === ci) return out.identity(); if (apart(cs)) return out.copy(cs.list[ci].holder.matrixWorld).invert().multiply(cs.list[j].holder.matrixWorld); return j > ci ? linkM(cs, ci, out) : linkM(cs, j, out).invert(); } // from car j to the car you are in
// Everywhere in a car you can walk to (with the doors open), on a 10 cm grid; made only when someone has to be put back
const FRR = .16; function walkable(v) { if (v.free) return v.free; const st = .1, nx = Math.round(CL / st), nz = Math.floor(v.WI / st), W = nz * 2 + 1, ok = new Uint8Array((nx + 1) * W), X = i => i * st - CL / 2, Z = k => (k - nz) * st, open = { rd: v.rooms.map(() => ({ o: 1 })) }, q = [];
  for (let i = 0; i <= nx; i++) { const k = nz + Math.round(v.zAis / st); if (X(i) > v.xa + .5 && X(i) < v.xb - .5 && !inBlocked(v, X(i), Z(k), FRR, open)) { ok[i * W + k] = 1; q.push([i, k]); } }
  while (q.length) { const [i, k] = q.pop(); for (const [a, b] of [[i + 1, k], [i - 1, k], [i, k + 1], [i, k - 1]]) if (a >= 0 && b >= 0 && a <= nx && b < W && !ok[a * W + b] && !inBlocked(v, X(a), Z(b), FRR, open)) { ok[a * W + b] = 1; q.push([a, b]); } }
  const L = []; for (let i = 0; i <= nx; i++) for (let k = 0; k < W; k++) if (ok[i * W + k]) L.push([X(i), Z(k)]); return v.free = L; }
// nobody stays inside a wall: whatever put you there (a door that shut, a jolt, a new car), you are back on the nearest free spot at once
function unstick(S) { if (!Number.isFinite(S.yaw)) S.yaw = 0; const v = S.I.v, p = S.p, out = !(Math.abs(p.x) <= CL / 2 + .02 && Math.abs(p.z) <= v.WI); if (!out && !inBlocked(v, p.x, p.z, FRR - .01, S.I)) return false; let b = null, bd = 1e9; for (const c of walkable(v)) { const d = Number.isFinite(p.x + p.z) ? Math.hypot(c[0] - p.x, c[1] - p.z) : Math.abs(c[0]); if (d < bd && !inBlocked(v, c[0], c[1], FRR, S.I)) { bd = d; b = c; } } if (!b) return false; p.x = b[0]; p.z = b[1]; return true; }
function sidePanels(I, car) { const tail = car.tail; for (const sd of I.sd) { const dd = car.doors.find(x => (tail ? -x.d.xc : x.d.xc) === sd.d.x && (tail ? -x.d.side : x.d.side) === sd.s), o = dd ? dd.o || 0 : 0, e2 = cl01((o - .25) / .75); sd.m.position.x = sd.d.x + sd.d.sl * sd.d.w * .98 * e2; } } // the inside faces of the side doors slide with the real ones
// a saloon door opens for you, for the staff and for any passenger on the way to it; while the clock runs fast it keeps up with them
// Standing in a deck, one looks at walls with a whole saloon, its seats and people behind them, and the little rooms have walls behind walls. So the deck comes first then, before it only its depth: whatever is hidden never gets its colour
let PREM = null; function deckFirst(I, on) { if (I.df === on) return; I.df = on; if (on && !I.dfg) { PREM = PREM || new THREE.MeshBasicMaterial({ colorWrite: false, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 2 }); I.dfg = new THREE.Group(); for (const m of I.DK) if (!m.material.transparent) { const q = new THREE.Mesh(m.geometry, PREM); q.renderOrder = -2; q.userData.deck = 0; I.dfg.add(q); } I.g.add(I.dfg); }
  if (I.dfg) I.dfg.visible = on; for (const m of I.DK) m.renderOrder = on ? -1 : 2; for (const D of I.gd) D.m.traverse(q => { if (q.isMesh && !q.material.transparent) q.renderOrder = on ? -1 : 0; }); }
function gdStep(I, j, D, pl, dt) { const k = I.gd.indexOf(D), P = I.rp, live = P && performance.now() - I.rpT < 2500, hur = !FT.on && IN_.st && IN_.st.mvs > .08 && IN_.st.vw > 1.5 ? IN_.st.vw - 1.5 : 0, /* whoever hurries is seen from further off, and the door is quicker */ near = Math.abs(pl.x - D.pp.x) < 1.7 + .5 * hur && Math.abs(pl.z - D.pp.z) < 1.3 || CREW.near(j, D.pp.x, D.pp.z, 1.5, 1.3) || !!(live && P.want && P.want[k]); if (live && P.snap && near) D.o = 1; else D.o += ((near ? 1 : 0) - D.o) * ez(dt * Math.max(1, Math.min(60, Math.abs(SK.rate ? SK.rate() : 1))), 5 + 1.2 * hur); D.m.position.z = D.pp.z + D.o * (D.pp.w - .05) * D.pp.sl; }
// down on your heels and up again, in the cars, their rooms and on the platforms: the button by the stick, or X. k goes evenly from 0 to 1, the eyes follow it softly; walking like that is half as fast
const DOWN = { on: false, k: 0 }, LOW = .66, lowNow = () => LOW * DOWN.k * DOWN.k * (3 - 2 * DOWN.k), lowOK = () => walking() && (FT.on || !FT.here && !!IN_.st && IN_.st.seat == null && !IN_.st.ur);
function downStep(dt) { if (DOWN.on && !lowOK()) DOWN.on = false; DOWN.k = Math.max(0, Math.min(1, DOWN.k + (DOWN.on ? dt : -dt) / .42)); }
function toggleDown() { if (!lowOK()) return; DOWN.on = !DOWN.on; buzz(8); updInsideUI(); }
function downUI() { const b = hud.querySelector('.cr'), on = lowOK(); if (!on) DOWN.on = false; b.hidden = !on; b.classList.toggle('on', DOWN.on); b.setAttribute('aria-pressed', DOWN.on); b.firstElementChild.textContent = DOWN.on ? '站起來' : '蹲下'; b.lastElementChild.hidden = IN_.touch || !LOOK.mouse; hud.querySelector('.joy').hidden ? b.classList.add('nj') : b.classList.remove('nj'); }
let cabOnFoot = false; // the cab model is in view behind the bulkhead of the car you walk in
function shutEnd(I, ci, j, n) { const e = Math.sign(ci - j), far = j - e >= 0 && j - e < n; if (e && far && !I.shut) { I.shut = new THREE.Mesh(BOXG0, new THREE.MeshLambertMaterial({ color: I.v.pal.deckWall || I.v.pal.wall })); I.shut.scale.set(.02, 2.1, 1.1); I.g.add(I.shut); } if (I.shut) { I.shut.visible = !!(e && far); if (e) I.shut.position.set(e * 12.42, IFY + 1.03, 0); } }
// a wall in the gangway of your own car while the car behind it is still being made
function shutGap(I, e, on) { const G = I.gapW || (I.gapW = {}); let m = G[e]; if (!m) { if (!on) return; m = G[e] = new THREE.Mesh(BOXG0, new THREE.MeshLambertMaterial({ color: I.v.pal.deckWall || I.v.pal.wall })); m.scale.set(.02, 2.1, 1.1); m.position.set(e * 12.42, IFY + 1.03, 0); I.g.add(m); } m.visible = on; }
function insideFrame(tr, cs, dt, p) { cabOnFoot = false; CAB.G.visible = false;
  const n = cs.list.length; let S = IN_.st;
  if (S && S.tr === tr && S.cs === cs && !camState.car) { camState.car = carNoOf(tr, n, S.ci); updCarUI(); } // "全編成" means nothing inside a car: stay where you are
  if (S && S.tr === tr && S.cs === cs && camState.car === S.no && carNoOf(tr, n, S.ci) !== S.no) { camState.car = carNoOf(tr, n, S.ci); updCarUI(); } // the numbering turned round (the train changed lines): you stay in your car
  const want = camState.car ? carIndex(tr, n, camState.car) : Math.ceil(n / 2) - 1;
  if (!S || S.tr !== tr || S.cs !== cs || (camState.car && want !== S.ci)) { const ci = Math.max(0, Math.min(n - 1, want)), I = saloonInst(cs, ci, tr); S = IN_.st = { tr, cs, ci, I, p: new THREE.Vector3(), yaw: 0, pitch: 0, seat: null, ph: 0, eyeY: IFY + 1.17 };
    const ws = I.v.seats.map((s, k) => [s, k]).filter(([s]) => s.win && s.z < 0); sitAt(S, (ws[Math.floor(ws.length / 2)] || [0, 0])[1]); viewSeat(IN_.want || -1); IN_.want = 0; camState.car = carNoOf(tr, n, ci); IN_.hintT = performance.now() + 9000; updCarUI(); updInsideUI(); }
  // walking: keys (WASD / arrows, Shift to hurry) and the on-screen stick
  S.gt = carGates(S); if (S.dm !== cs.sk) { if (S.gt.some(q => q.o >= DOPEN)) { S.dm = cs.sk; if (p.kmh === 0 && !p.last && IN_.dn++ < 3) inMsg(S.seat != null ? '車門開了，起身走到門口就能下車' : '車門開了，走出去就是月台'); } } if (S.seat != null) S.auto = null; const K = IN_.keys; let f = (K.has('w') || K.has('arrowup') ? 1 : 0) - (K.has('s') || K.has('arrowdown') ? 1 : 0) - IN_.joy[1], st = (K.has('d') ? 1 : 0) - (K.has('a') ? 1 : 0) + IN_.joy[0];
  S.yaw += ((K.has('arrowleft') ? 1 : 0) - (K.has('arrowright') ? 1 : 0)) * dt * 1.8 * (SETV().sens || 100) / 100;
  if (S.auto) { const a = autoWalk(S, dt, Math.hypot(f, st)); if (a) [f, st] = a; } const mv = Math.hypot(f, st); if (mv > .08 && S.seat != null) { standUp(S); updInsideUI(); } if (mv > .08 && S.ur) leaveUr(S, S.ur);
  downStep(dt); S.run = (S.run || 0) + ((mv > .08 && !DOWN.on && (K.has('shift') || IN_.run) ? 1 : 0) - (S.run || 0)) * ez(dt, 10); // hurrying: the same on a phone and a computer
  for (let i = Math.max(0, S.ci - 1); i <= Math.min(n - 2, S.ci); i++) linkStep(cs, i, dt);
  if (mv > .08 && S.seat == null) { const vw = S.vw = (WALK + (FASTC - WALK) * S.run) * (1 - .5 * DOWN.k) * walkK() * Math.min(1, mv), all = vw * Math.min(dt, .1), bb = bob(vw), N = Math.ceil(all / .07); for (let step = 0; step < N; step++) { const sp = all / N, // short steps, so a slow frame never jumps through a wall
      fx = Math.cos(S.yaw), fz = -Math.sin(S.yaw), rx = Math.sin(S.yaw), rz = Math.cos(S.yaw), dx = (fx * f + rx * st) / mv * sp, dz = (fz * f + rz * st) / mv * sp;
    const v0 = S.I.v, I0 = S.I, RR = .16, shut = x => { for (const D of I0.gd) { const d = Math.abs(x - D.pp.x); if (D.o < .5 && d < .16 && d < Math.abs(S.p.x - D.pp.x)) return true; } const C = I0.crew; if (C && C.o < .5) { const d = Math.abs(x - C.q.x); if (d < .16 && d < Math.abs(S.p.x - C.q.x)) return true; } return false; }, /* a door that has not got out of your way yet */ blk = (x, z) => !sideGate(S, x, z) && inBlocked(v0, x, z, RR, I0) || shut(x) || CREW.active && CREW.blocks(S.ci, x, z, S.p.x, S.p.z);
    if (!blk(S.p.x + dx, S.p.z)) S.p.x += dx;
    else if (Math.abs(dx) > Math.abs(dz)) { // a door frame in the way: slide sideways toward the nearest opening, like stepping round it
      for (let k = 1; k <= 10; k++) { const sg = [1, -1].find(g => !blk(S.p.x + dx, S.p.z + g * k * .05) && !blk(S.p.x, S.p.z + g * .02)); if (sg) { S.p.z += sg * Math.min(.05 * k, Math.abs(dx)); break; } } }
    if (!blk(S.p.x, S.p.z + dz)) S.p.z += dz;
    else if (Math.abs(dz) > Math.abs(dx)) { // walking at a room door a little off centre: slide along the wall into the doorway
      for (let k = 1; k <= 10; k++) { const sg = [1, -1].find(g => !blk(S.p.x + g * k * .05, S.p.z + dz) && !blk(S.p.x + g * .02, S.p.z)); if (sg) { S.p.x += sg * Math.min(.05 * k, Math.abs(dz)); break; } } }
    S.ph += sp * 5.5 * bb;
    // through the gangway into the next car: you keep your place and the way you look, now measured in that car
    if (Math.abs(S.p.x) > CL / 2) { const e = Math.sign(S.p.x), j = S.ci - e, gap = j >= 0 && j < n && apart(cs) ? _la.set(e * CL / 2, IFY, 0).applyMatrix4(cs.list[S.ci].holder.matrixWorld).distanceTo(_lb.set(-e * CL / 2, IFY, 0).applyMatrix4(cs.list[j].holder.matrixWorld)) : 0;
      if (j < 0 || j >= n || gap > .5) S.p.x = e * CL / 2; else { const M = relM(cs, S.ci, j, new THREE.Matrix4()).invert(), q = S.p.clone().applyMatrix4(M); _je.setFromRotationMatrix(M, 'YZX'); S.yaw += _je.y; S.p.x = -e * Math.min(CL / 2 - .005, Math.abs(q.x)); S.p.z = Math.max(-.28, Math.min(.28, q.z)); S.ci = j; S.I = saloonInst(cs, j, tr); S.gt = carGates(S); camState.car = carNoOf(tr, n, j); updCarUI(); if (j > 0) linkStep(cs, j - 1, dt); if (j < n - 1) linkStep(cs, j, dt); break; } } } }
  if (S.seat == null) footOut(S); S.no = camState.car; if (S.seat == null && !sideGate(S, S.p.x, S.p.z) && !gateBack(S, dt)) unstick(S);
  if (S.seat == null) for (const t of S.I.rd || []) { const R = t.R, d = S.p.z - R.z; if (R.curtain && t.o > .3 && Math.abs(d) < .11 && S.p.x > R.a && S.p.x < R.b) S.p.z += Math.sign(d || 1) * Math.min(dt * .35, .11 - Math.abs(d)); } // never stop with your face in a drawn curtain
  const inC = cabAt(S), ey = S.seat != null ? IFY + 1.17 : inC && inC.in ? CABY + cabFloorY(inC.z) + 1.6 - lowNow() : IFY + 1.6 - lowNow(); S.eyeY += (ey - S.eyeY) * ez(dt, DOWN.k ? 14 : 6); S.p.y = S.eyeY + (S.seat == null ? Math.sin(S.ph) * .018 * (1 - .6 * DOWN.k) : 0);
  S.mvs = mv; washStep(S, mv, dt); if (IN_.look) { const L = IN_.look; if (ptrs.size || mv > .08 || performance.now() - L.t > 1600) IN_.look = null; else { const k = ez(dt, 7), d = Math.atan2(Math.sin(L.yaw - S.yaw), Math.cos(L.yaw - S.yaw)); S.yaw += d * k; S.pitch += (L.pitch - S.pitch) * k; } }
  // place this car's saloon at the origin and its neighbours where they really are, relative to it
  const h = cs.list[S.ci].holder; h.updateMatrixWorld(true); if (!IN_.G) { IN_.G = new THREE.Group(); cabScene.add(IN_.G); }
  IN_.G.visible = true; IN_.G.children.slice().forEach(c => IN_.G.remove(c));
  if (S.seat == null && Math.abs(S.p.x) > 2) { const e = S.p.x > 0 ? 1 : -1, j = S.ci - 2 * e, q = cs.ins && cs.ins[S.ci - e]; if (j >= 0 && j < n && q && !q.pre) carAhead(cs, j, tr); } // the car after the next, before you are in the next
  for (const j of [S.ci - 1, S.ci, S.ci + 1]) { if (j < 0 || j >= n) continue; const I = j === S.ci ? saloonInst(cs, j, tr) : carAhead(cs, j, tr), H = cs.list[j].holder; if (j === S.ci) I.pre = 0; else shutGap(S.I, S.ci - j, !I); if (!I) continue; H.updateMatrixWorld(true); I.g.matrixAutoUpdate = false; relM(cs, S.ci, j, I.g.matrix); IN_.G.add(I.g);
    const car = cs.list[j], pl = j === S.ci ? S.p : S.p.clone().applyMatrix4(I.g.matrix.clone().invert());
    seatLod(I, pl.x, 0, j === S.ci && (pl.x < I.v.xa - .1 || pl.x > I.v.xb + .1) && !I.gd.some(D => D.o > .02) ? .65 : 1); shutEnd(I, S.ci, j, n); // two cars ahead nothing is drawn: a wall closes the gangway there, so through the little window in the last door you see the train and not the open country
    for (const D of I.gd) { gdStep(I, j, D, pl, dt); } deckFirst(I, j === S.ci && (pl.x < I.v.xa - .1 || pl.x > I.v.xb + .1));
    if (I.crew) { const D = I.crew, hur = S.seat == null && mv > .08 ? Math.max(0, (S.vw || 0) - 1.5) : 0, near = Math.abs(pl.x - D.q.x) < 1.15 + .5 * hur && Math.abs(pl.z - D.q.z) < .95 || CREW.near(j, D.q.x, D.q.z, 1.3, 1.1); D.o += ((near ? 1 : 0) - D.o) * ez(dt, 5 + 1.2 * hur); D.m.position.z = D.q.z + D.o * (D.q.w - .03) * (D.q.z > 0 ? -1 : 1);
      if (CAB.ser !== cs.key) buildCab(cs.key); cabHome(I, I.nose, cs.key); CAB.G.visible = true; cabOnFoot = true; }
    for (const st of I.rd || []) { const R = st.R, inside = j === S.ci && inRoom(R, pl.x, pl.z);
      if (R.el) { if (j !== S.ci) st.open = false; doorStep(st, dt, pl.x, pl.z, j === S.ci, inside); if (st.locked && !inside) st.locked = false; continue; } // nobody left inside: the lock is free again
      if (!R.curtain && st.open && j === S.ci && !inside && Math.hypot(pl.x - R.dX, pl.z - R.zf) > 2.6) st.open = false; // doors left open close behind you
      if (!R.curtain && st.open && j !== S.ci) st.open = false;
      const to = st.open ? 1 : 0; if (Math.abs(to - st.o) > .001) { st.o += (to - st.o) * ez(dt, 4.5); roomPose(st); }
    }
    if (I.pl) doorLights(I);
    if (j === S.ci) wcFrame(I, S, dt);
    sidePanels(I, car); }
  if (CREW.active) CREW.step(cs, S, dt);
  ledText(tr, p); ridersFrame(tr, cs, S, dt, p);
  if (performance.now() > Math.max(IN_.hintT, IN_.msg ? IN_.msg.until : 0) && hud.querySelector('.ih') && !hud.querySelector('.ih').hidden) { IN_.msg = null; updInsideUI(); }
  mvFrame(S, cs, dt); { const nd = doorNear(S), rin = curRoom(S), key = (inC && inC.in ? 'c' : '') + (nd ? nd.R.k + ':' + doorLabel(nd) : '') + '|' + (rin ? rin.R.k + ':' + rin.open + ':' + (rin.o < .05 && rin.q === 0) + ':' + !!rin.locked : '') + (S.seat != null) + !!nearTap(S) + !!S.ur + mvKey(S) + !!outDoor(S); if (key !== IN_.ndk) { IN_.ndk = key; updInsideUI(); } }
  const ql = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), -Math.PI / 2 + S.yaw).multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(S.pitch, 0, 0)));
  const eye = mvEye(S), tapQ = S.I.tp && S.I.tp.find(q => q.on && q.hold > performance.now()); S.li = (S.li || 0) + ((tapQ ? 1 : 0) - (S.li || 0)) * ez(dt, 6); if (S.li > .002) { eye.x += Math.cos(S.yaw) * .17 * S.li; eye.z -= Math.sin(S.yaw) * .17 * S.li; eye.y -= .13 * S.li; } // you lean over the basin
  const hh = handHold(S, dt); if (S.fw && S.seat != null) { const a = S.fw, dx = seatDir(S.I, S.I.v.seats[S.seat]) * (.595 * Math.sin(a) + .055 * (1 - Math.cos(a))), dy = .595 * (Math.cos(a) - 1); for (const q of [eye, S.eye0]) if (q) { q.x += dx; q.y += dy; } } // you lean out of the seat to reach it
  cabCam.position.copy(eye); cabCam.quaternion.copy(ql); meInside(S, inC, eye, tapQ, dt, hh);
  return { h, inCab: !!(inC && inC.z < 1.2), eye: eye.clone().applyMatrix4(h.matrixWorld), tq: h.getWorldQuaternion(new THREE.Quaternion()).multiply(ql) }; }
// ---------- your own body (body.js): drawn under your eyes in the cars and the cab, with its head in the mirrors only ----------
let ME = null, meKind = null, meT = 0, MEN = null;
// It is made as soon as a train is on the screen, whatever the view, so that it is there when you sit down. A new look (the setting changed, or the clothes made in Blender have arrived) takes the
// old one's place only once it can be drawn: your hands never go away in between. The skinning needs WebGL 2
function meGet() { const k0 = renderer.capabilities.isWebGL2 ? SETV().me || 'm' : 'off', off = k0 === 'off' || !cabScene, k = off ? 'off' : k0 + (FOLK.M ? '+' : ''), drop = m => { if (m) m.dispose(); };
  if (off) { drop(ME); drop(MEN); ME = MEN = meKind = null; return null; }
  if (MEN && MEN.ready) { drop(ME); ME = MEN; meKind = ME.key; MEN = null; }
  const now = performance.now(), cur = MEN || ME; if (cur && cur.key === k) { if (!prepped(k0) && !late() && now - meT > (FT.on && !DRYON ? 1200 : 60)) { /* the grips on the levers: nobody needs them on a platform */ meT = now; prep(k0); } return ME; }
  loadHands(); if (DRYON && DRY.idle && (late() || !FOLK.M && now - DRY.t0 < 15000)) { DRYMORE = true; return ME; } let ok = prep(k0); if (!ME && cabOn) for (let i = 0; i < 3 && !ok; i++) ok = prep(k0); /* you are already sitting there: no spreading out */ if (!ok) return ME; drop(MEN); const m = MEN = new Me(k0), G = m.P.G; m.key = k; if (ME) { m.y = ME.y; m.t = ME.t; } folkMats(G); cabScene.add(G); G.visible = false;
  if (!renderer.compileAsync) m.ready = true; else inTurn(G, cabCam, cabScene).then(() => { m.ready = true; }, () => { m.ready = true; }); return ME; }
// At the urinal you simply stand there with your arms down; only when you press 沖水 the right hand goes to the sensor and straight back
function flushHand(S, dt) { if (S.fl == null) return null; S.fl += dt; const t = S.fl, k = t < .4 ? sstep(t / .4) : t < .6 ? 1 : t < 1.05 ? sstep((1.05 - t) / .45) : 0; if (t > 1.05) { S.fl = null; return null; } const u = S.ur.u, n = Math.sign(u.z); return { R: { at: new THREE.Vector3(u.x - n * .012, IFY + 1.185, n * (S.I.v.WI - .235)), f: [n * .10, .12, n], p: [0, -1, .1 * n], hp: FLATH, pole: [.55, -.8, .3], k } }; }
function meInside(S, inC, eye, tapQ, dt, hh) { const M = meGet(); if (!M) return; const T90 = Math.PI / 2, s = S.seat != null ? S.I.v.seats[S.seat] : null, bowl = s && s.room != null && S.I.bw.some(q => q.b.k === s.room), q = S.mp && S.mc === S.ci ? [(S.p.x - S.mp[0]) / Math.max(dt, .004), (S.p.z - S.mp[1]) / Math.max(dt, .004)] : [0, 0], sp = Math.hypot(...q); S.mp = [S.p.x, S.p.z]; S.mc = S.ci; if (s || sp > 6) q[0] = q[1] = 0;
  const lean = S.lean || 0, act = s ? (bowl ? 'loo' : 'sit') : S.ur ? 'urinal' : tapQ || S.wk > .3 ? 'wash' : 'stand'; const hands = S.ur ? flushHand(S, dt) : hh;
  if (tapQ) S.wt = tapQ.t; S.wk = Math.max(0, Math.min(1, (S.wk || 0) + (tapQ && (!S.ws || Math.abs(S.p.z - S.ws.z) < .12) ? dt / .45 : tapQ ? 0 : -dt / .4))); const wt = S.wk > 0 && S.wt, wash = wt ? { at: new THREE.Vector3(wt.x, wt.y - .075, wt.z - Math.sign(wt.z) * (wt.w.O.throw || .02)), k: S.wk } : null;
  M.P.G.visible = M.ready; M.P.G.rotation.set(0, M.P.G.rotation.y, 0, 'YXZ'); M.update({ eye: mvHead(S, S.eye0 && lean > .002 ? S.eye0 : eye), yaw: S.yaw - T90, pitch: S.pitch, floor: inC && inC.in ? CABY + cabFloorY(inC.z) : IFY, act, seatYaw: (s ? s.room != null ? s.yaw || 0 : seatDir(S.I, s) > 0 ? 0 : Math.PI : S.ur ? (S.ur.u.z > 0 ? -T90 : T90) : S.yaw) - T90, move: q, ph: S.ph / 5.5, hands, wash, fwd: act === 'sit' ? S.fw || 0 : 0, far: act === 'sit' && S.I.v.cls === 'gran', reach: hh ? S.hj && S.hj.kind === 'wall' ? 1.34 : 1.17 : 0 }, dt); if (act === 'sit') mvBody(M, S, lean); }
const _g1 = new THREE.Vector3(), _g2 = new THREE.Vector3(); function meCab(dt, yaw, pitch, CZ, drive) { const M = meGet(); if (!M) return; let hands = null; CAB.G.updateMatrixWorld(true);
  if (drive) { const k = CAB.gM.scale.x; hands = {}; if (GRIP.p.k > 0) hands.R = Object.assign(holdLever(ME.kind, 'p', CAB.mascon.localToWorld(_g1.set(...CAB.hold.p)), k), { k: GRIP.p.k }); if (GRIP.b.k > 0) hands.L = Object.assign(holdLever(ME.kind, 'b', CAB.brake.localToWorld(_g2.set(...CAB.hold.b)), k, CAB.brake.rotation.y), { k: GRIP.b.k }); }
  M.P.G.visible = M.ready; M.update({ eye: _lc.set(0, 0, -CZ), yaw, pitch, floor: -1.15, act: 'drive', seatYaw: 0, lean: .02 + CZ * .8, hands, rest: drive ? DREST[cabCam.aspect < 1 ? 1 : 0] : null }, dt); }
const meKey = () => { if (!ME || !ME.P.G.visible) return ''; const p = ME.P.G.position, S = IN_.st; return '|me' + p.x.toFixed(2) + p.z.toFixed(2) + ME.y.toFixed(2) + S.yaw.toFixed(2) + S.pitch.toFixed(2) + ME.act + (ME.w > .03 || ME.turn ? S.ph.toFixed(1) + (ME.t * 20 | 0) : '') + (ME.act === 'wash' ? ME.t * 25 | 0 : ''); };
// tap on a seat to sit down
function insideTap(cx, cy, dry) { /* dry: only say whether there is a button, a door or the driver's seat there */ if (FT.on) return footTap(cx, cy, dry); const S = IN_.st; if (!S || !cabCam) return; const r = cv3.getBoundingClientRect(), nd = new THREE.Vector2((cx - r.left) / r.width * 2 - 1, -(cy - r.top) / r.height * 2 + 1), rc = new THREE.Raycaster(); rc.setFromCamera(nd, cabCam);
  if (cabOnFoot && CAB && CAB.kit) { const c = cabAt(S); if (c && c.in) { const k = cabPart(rc.ray); if (k) { if (dry) return true; cabPress(k); return; } } }
  { const q = nearTap(S); if (q) { const v = new THREE.Vector3(q.t.x, q.t.y - .06, q.t.z); if (rc.ray.distanceToPoint(v) < .17) { if (dry) return true; washHands(q); return; } } } // the tap or its basin
  // what the finger is on: the button whose centre is nearest to the ray, a little more forgiving from further away. Only what you can see from here: the outside panels, and a room's own things from inside it or through its open door
  let fbd = 1, fbest = null; const rm = curRoom(S), v3 = new THREE.Vector3(); for (const f of S.I.v.fx || []) { const st = S.I.rd[f.k]; if (rm ? f.k !== rm.R.k || f.out : !f.out && st && !st.R.curtain && st.o < .5) continue; if (f.door && !f.out && !rm) continue;
    v3.set(f.x, f.y, f.z); const d = v3.distanceTo(rc.ray.origin); if (d > (f.door ? 2.2 : 2.5)) continue; const e = rc.ray.distanceToPoint(v3) / Math.max(f.r, d * .05); if (e < fbd) { fbd = e; fbest = f; } }
  if (fbest && dry) return true; if (fbest) { wcAct(fbest.t === 'uflush' ? 'flush' : fbest.t, fbest); return; }
  let bdd = 3, bst = null; for (const st of S.I.rd || []) { const R = st.R, xc = R.curtain ? null : R.dX + st.o * R.sl * (R.dw - .06),
      cx = R.curtain && !st.open ? R.w.c + (R.w.iw / 2 - st.c.w / 2) * -st.c.side : 0, cw = cx ? st.c.w / 2 + .05 : 0, // pushed aside, only the bunch of cloth takes the tap
      bx = R.curtain ? new THREE.Box3(new THREE.Vector3(cx ? cx - cw : R.a, IFY + .3, R.z - .1), new THREE.Vector3(cx ? cx + cw : R.b, IFY + 1.95, R.z + .1)) : new THREE.Box3(new THREE.Vector3(xc - R.dw / 2, IFY, R.zf - .12), new THREE.Vector3(xc + R.dw / 2, IFY + 1.95, R.zf + .12)), hit = rc.ray.intersectBox(bx, new THREE.Vector3());
    if (hit) { const d = hit.distanceTo(rc.ray.origin); if (d < bdd) { bdd = d; bst = st; } } }
  if (S.seat == null) for (const q of S.gt || []) { if (q.o < DOPEN) continue; const h = rc.ray.intersectBox(new THREE.Box3(new THREE.Vector3(q.x - q.w / 2, IFY, q.s * q.a - .3), new THREE.Vector3(q.x + q.w / 2, IFY + 1.95, q.s * q.a + .1)), new THREE.Vector3()); if (h && h.distanceTo(rc.ray.origin) < Math.min(3.4, bdd)) { if (dry) return true; S.auto = { di: q.di, t: 0 }; return; } } // an open side door: out onto the platform
  { const cb = cabAt(S); if (cb) { const c = new THREE.Vector3(cb.t * (cabEx(S.cs.key) - .2), CABY - .55, -cb.t * CABX), hit = rc.ray.intersectBox(new THREE.Box3(c.clone().addScalar(-.55), c.clone().addScalar(.55)), new THREE.Vector3()); if (hit && hit.distanceTo(rc.ray.origin) < (cb.in ? 4 : 2.2)) { if (dry) return true; takeSeat(); return; } } } // the driver's seat
  { const h = mvHit(S, rc.ray), dr = bst ? bdd : 99; if (h && h.run && h.d < dr) { if (dry) return true; h.run(); return; } }
  const [best, bd] = seatAt(S, rc.ray);
  if (dry) return !!bst && S.seat == null && (best == null || bdd < bd);
  if (bst && (best == null || bdd < bd)) { if (S.seat == null) { if (bst.R.el) { bst.hint = performance.now() + 1800; inMsg(bst.open ? '請按門邊的「閉」按鈕關門' : '請按門邊的「開」按鈕開門'); } else toggleDoor(bst); } return; }
  if (best != null) { if (best !== S.seat && S.I.v.seats[best].room == null && seatTaken(S, best)) { inMsg('這個位子有人坐了'); return; } sitAt(S, best); updInsideUI(); } }
function toggleSit() { const S = IN_.st; if (!S) return; if (S.seat != null) standUp(S); else { const rin = (S.I.rd || []).find(st => inRoom(st.R, S.p.x, S.p.z)), rk = rin ? rin.R.k : null; let best = null, bd = 1e9; S.I.v.seats.forEach((s, k) => { if ((s.room ?? null) !== rk || (rk == null && seatTaken(S, k))) return; const d = Math.hypot(s.x - S.p.x, s.z - S.p.z); if (d < bd) { bd = d; best = k; } }); if (best != null) sitAt(S, best); } updInsideUI(); }
const ATCcolor = '#ffb21e';
function cabScreens(tr, p, acc, line) {
  const [c0, c1, c2] = CAB.scr, kmh = p ? p.kmh : 0, lim = Math.min(LINEMAX[line] || 260, SERMAX[tr.ser] || 300), dv = window.SKDRV && SKDRV.get(tr);
  let atc = lim; if (acc < -.25 && kmh > 0) atc = ATCSTEP.find(v => v >= kmh + 8) || lim; if (p && p.stop) atc = 0; atc = Math.min(atc, lim); if (dv) atc = dv.sig;
  // each screen is drawn and sent to the graphics chip only when something on it has changed
  const E = cabE(cabSt()), noA = !!E && !E.atc; if (noA) atc = 0;
  const nw = (c, ...a) => { const k = a.join('|'); if (c.k === k) return false; c.k = k; return true; };
  if (nw(c0, kmh, atc, SK.hm(SK.simSec()), ATCcolor, p && p.ni, p && p.stop, p && p.arr && SK.hm(p.arr), tr.kana + tr.no, noA)) { const { g, c } = c0, W = c.width, H = c.height; g.fillStyle = '#04080f'; g.fillRect(0, 0, W, H);
    g.fillStyle = '#0d1a2c'; g.fillRect(0, 0, W, 38); g.fillStyle = '#9fc1e8'; g.font = 'bold 22px sans-serif'; g.textBaseline = 'middle'; g.fillText('速度・ATC', 12, 20); g.textAlign = 'right'; g.fillText(SK.hm(SK.simSec()), W - 12, 20); g.textAlign = 'left';
    // horizontal bar speedometer 0–330 with ATC limit marker
    const x0 = 22, x1 = W - 22, yb = 150, sx = v => x0 + (x1 - x0) * Math.min(1, v / 330);
    g.fillStyle = '#16243a'; g.fillRect(x0, yb, x1 - x0, 26); g.fillStyle = kmh > atc && atc > 0 ? '#ff4b3a' : '#3ddc84'; g.fillRect(x0, yb, sx(kmh) - x0, 26);
    g.strokeStyle = '#8aa0bb'; g.lineWidth = 2; g.fillStyle = '#c9d6e6'; g.font = '17px sans-serif'; g.textAlign = 'center';
    for (let v = 0; v <= 330; v += 10) { const x = sx(v); g.beginPath(); g.moveTo(x, yb + 26); g.lineTo(x, yb + (v % 50 ? 33 : 40)); g.stroke(); if (v % 50 === 0) g.fillText(v, x, yb + 54); }
    const ax = sx(atc); g.fillStyle = noA ? '#04080f' : ATCcolor; g.beginPath(); g.moveTo(ax, yb - 2); g.lineTo(ax - 11, yb - 20); g.lineTo(ax + 11, yb - 20); g.fill();
    g.font = 'bold 22px sans-serif'; g.fillStyle = ATCcolor; if (!noA) g.fillText(atc, Math.max(40, Math.min(W - 40, ax)), yb - 30);
    g.textAlign = 'right'; g.fillStyle = '#fff'; g.font = 'bold 78px sans-serif'; g.fillText(kmh, W - 120, 80); g.font = 'bold 26px sans-serif'; g.fillStyle = '#9fc1e8'; g.textAlign = 'left'; g.fillText('km/h', W - 112, 92);
    g.fillStyle = atc ? '#163d24' : '#4a1616'; g.fillRect(16, 52, 120, 56); g.fillStyle = atc ? '#3ddc84' : '#ff6b5a'; g.font = 'bold 22px sans-serif'; g.fillText('ATC 信號', 24, 68); g.font = 'bold 30px sans-serif'; g.fillText(noA ? '切' : atc ? String(atc) : '停止', 26, 96);
    const ni = p && p.ni != null ? tr.st[p.ni] : null; g.fillStyle = '#c9d6e6'; g.font = '22px sans-serif'; g.fillText(p && p.stop ? `停車中　${p.stop}` : ni ? `次　${ni[0]}　${p.arr ? SK.hm(p.arr) + ' 着' : ''}` : '', 16, H - 22); c0.t.needsUpdate = true; }
  if (nw(c1, tr.kana + tr.no + tr.ser, cars(tr), !!(p && p.stop && kmh === 0), E && E.door, E && E.aux, E && E.prot)) { const { g, c } = c1, W = c.width, H = c.height, n = cars(tr), doors = p && p.stop && kmh === 0; g.fillStyle = '#06101a'; g.fillRect(0, 0, W, H);
    g.fillStyle = '#0d1a2c'; g.fillRect(0, 0, W, 36); g.fillStyle = '#9fc1e8'; g.font = 'bold 21px sans-serif'; g.textBaseline = 'middle'; g.fillText('列車情報', 12, 19);
    g.fillStyle = '#fff'; g.font = 'bold 30px sans-serif'; g.fillText(`${tr.kana} ${tr.no}號`, 14, 66); g.fillStyle = '#c9d6e6'; g.font = '20px sans-serif'; g.fillText(`${(SK.SERIES[tr.ser] || SK.SERIES.N700S).label}・${n} 両`, 14, 98);
    const bw = Math.min(28, (W - 28) / n - 3); for (let i = 0; i < n; i++) { const x = 14 + i * (bw + 3); g.fillStyle = doors ? '#ff9f2e' : '#2fbf6a'; g.fillRect(x, 120, bw, 30); g.fillStyle = '#04080f'; g.font = 'bold 13px sans-serif'; g.textAlign = 'center'; g.fillText(i + 1, x + bw / 2, 136); } g.textAlign = 'left';
    g.fillStyle = '#c9d6e6'; g.font = '19px sans-serif'; if (E && !E.door) g.fillStyle = '#ff6b5a'; g.fillText(E && !E.door ? '戸閉回路　切' : doors ? '戸　開' : '戸閉　全車', 14, 172); g.fillStyle = '#c9d6e6'; if (E && !E.aux) g.fillStyle = '#ffcf4a'; g.fillText(E && !E.aux ? '補助電源　切（蓄電池）' : '架線電圧　25.0 kV', 14, 200); g.fillStyle = E && !E.prot ? '#ff6b5a' : '#c9d6e6'; g.fillText(E && !E.prot ? '保護　切　要確認' : 'パンタ　上昇', 14, 228); c1.t.needsUpdate = true; }
  const mr = 870 + Math.round(10 * Math.sin(performance.now() / 4000)) * 2;
  if (nw(c2, acc.toFixed(1), acc < -.25, acc > .25, !!kmh, mr, dv && dv.notch)) { const { g, c } = c2, W = c.width, H = c.height; g.fillStyle = '#06101a'; g.fillRect(0, 0, W, H); g.fillStyle = '#0d1a2c'; g.fillRect(0, 0, W, 36); g.fillStyle = '#9fc1e8'; g.font = 'bold 21px sans-serif'; g.textBaseline = 'middle'; g.fillText('運転状況', 12, 19);
    const bn = dv ? (dv.notch < 0 ? Math.min(7, -dv.notch) : 0) : acc < -.25 ? Math.max(1, Math.min(7, Math.round(-acc / .38))) : 0, pw = dv ? dv.notch > 0 : acc > .25;
    g.font = 'bold 44px sans-serif'; g.fillStyle = bn ? '#ffcf4a' : pw ? '#3ddc84' : '#c9d6e6'; g.fillText(dv ? SKDRV.label(dv.notch) : bn ? `B${bn}` : pw ? '力行' : (kmh ? '惰行' : 'B7'), 14, 78);
    g.font = '18px sans-serif'; g.fillStyle = '#9fc1e8'; g.fillText(bn ? '制動（回生）' : pw ? '加速中' : kmh ? 'ノッチオフ' : '停車保持', 150, 78);
    g.fillStyle = '#c9d6e6'; g.fillText(`加速度　${(acc >= 0 ? '+' : '')}${acc.toFixed(1)} km/h/s`, 14, 118);
    const bar = (lab, v, mx, y, col) => { g.fillStyle = '#c9d6e6'; g.font = '17px sans-serif'; g.fillText(lab, 14, y + 10); g.fillStyle = '#16243a'; g.fillRect(84, y, W - 170, 20); g.fillStyle = col; g.fillRect(84, y, (W - 170) * Math.min(1, v / mx), 20); g.fillStyle = '#fff'; g.fillText(Math.round(v) + ' kPa', W - 80, y + 10); };
    bar('BC', bn ? 60 + bn * 40 : kmh ? 0 : 380, 500, 146, '#ffcf4a'); bar('MR', mr, 1000, 182, '#45a6ff'); c2.t.needsUpdate = true; }
  const fl = Math.floor(performance.now() / 400) % 2 === 0, on = [atc > 0, !(p && p.stop && kmh === 0) && (!E || E.door), acc < -.25, !!E && (!E.prot || CSOS.t > 0) && fl, !!E && (!E.aux || !E.ctl)]; const lampOn = !E || E.ind; cabPanel(CAB.t0 || .2, tr, p, acc); CAB.lampsM.forEach((l, i) => l.m.color.set(on[i] && lampOn ? l.c : 0x1d1e20));
  CAB.lv = dv ? null : { b: acc < -.25 ? Math.min(7, Math.round(-acc / .38)) : kmh ? 0 : 7, p: acc > .25 ? Math.round(CAB.np * .8) : 0 }; // without a driver the handles follow the timetable's braking and power
}

// ---------- doors and passengers at stops (crowd size from each station's daily ridership) ----------
let PAX = {}; fetch('pax.json').then(r => r.json()).then(j => { PAX = j; }).catch(() => { });
let PLAT = null, ROOFS = [];
function platforms() { if (PLAT === null) { PLAT = []; fetch('stations3d.json?v=2').then(r => r.json()).then(j => { PLAT = j.f.filter(f => f.k === 'p' && f.r.length >= 4).map(f => { let la = 0, lo = 0; for (const p of f.r) { la += p[0]; lo += p[1]; } return { r: f.r, c: [la / f.r.length, lo / f.r.length], s: f.s, x: f.x }; }); ROOFS = j.f.filter(f => f.k === 'r' && f.r.length >= 4); }).catch(() => { }); } return PLAT; }
const inPolyLL = (la, lo, R) => { let c = false; for (let i = 0, j = R.length - 1; i < R.length; j = i++) { const a = R[i], b = R[j]; if ((a[0] > la) !== (b[0] > la) && lo < (b[1] - a[1]) * (la - a[0]) / (b[0] - a[0]) + a[1]) c = !c; } return c; };
const DOORU = [[.055], [.03, .935]], DWU = .036, WAYM = new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide }); // WAYM: the deck seen through an open door
const hsh = n => { const s = Math.sin(n * 12.9898 + 78.233) * 43758.5453; return s - Math.floor(s); };
function doorDefs(key, lead) { // the door leaf carries the body's own texture; pg: the leaf, wg: the opening, vg: the deck behind it (all three where they belong on the car)
  const g = GEO[key] || (GEO[key] = {}), k = lead ? 'dl' : 'dm'; if (g['door' + k]) return g['door' + k];
  const [Wd, Hb] = DIM[key] || DIM.N700S, len = CL - .5, a = Wd / 2, out = [], vs = (lead && g.vs) || 1, uv = (x, y) => [x / len + .5, (unY(y, Hb) - .95) / Hb * vs], pal = ipal(key), P = { wall: pal.deckWall || pal.wall, floor: pal.deckFloor || 0x6e7177, ceil: pal.ceil, trim: pal.deckTrim || pal.frame };
  for (const u of DOORU[lead ? 0 : 1]) { const x0 = u * len - len / 2, x1 = (u + DWU) * len - len / 2, xc = (x0 + x1) / 2, w = x1 - x0;
    for (const side of [1, -1]) { const d = { xc, side, a, sl: xc > 0 ? -1 : 1, w }; d.pg = leafGeo(d, Wd, Hb, uv); d.wg = maskGeo(d, Wd, Hb); d.vg = wayGeo(d, Wd, Hb, P); out.push(d); } }
  return (g['door' + k] = out);
}
function addDoors(car, key) { car.doors = doorDefs(key, car.lead).map(d => ({ d, px: 0, pz: 0, o: 0, e: 0 })); } // px, pz: how far the leaf has moved; e: how much of the opening it has left free
// people on the platforms: the same figures as inside the cars (people.js), simpler the further away they are
let WCR = null, ICR = null, pn = 0, pNear = 99; const PSPOT = new Map(); /* which train's people stand at a car's place: at a terminus the timetable can hold two trains at one platform */ const PMAX = 1600, WPP = new Map(), P36 = new Float32Array(40), WPO = [];
const pTime = p => p.now ?? SK.simSec(); // the train's own clock: the timetable's, less the delay it runs with
// the people made in Blender (folk.js) come in quietly; until they are here, and without WebGL 2, the ones of people.js are drawn
function folkStart() { if (FOLK.on || !renderer.capabilities.isWebGL2) return; FOLK.on = true; Folk.renderer = renderer; startFolk(3); }
const PGL = { value: .4 }; // people of the platforms stand under a roof: its lamps light their faces
function peopleMeshes() { folkStart(); if (!WCR) { WCR = new FolkCrowd(new Crowd(scene, { shadow: true, order: 2.2, glow: PGL }), { shadow: true, order: 2.2, glow: PGL, rows: 256, far: 3, warm: g => inTurn(g, camera, scene, () => renderer.capabilities.isWebGL2 && mbInit() ? MB.rt : null) /* the picture they are drawn into decides which shader it is */ }); WCR.warm(['fara']); } }
// who waits or gets off at one door of a train whose cars have no seating plan (made up from its number, always the same people)
function doorCrowd(seed, n) { const k = seed + '|' + n; let L = WPP.get(k); if (L) return L; if (WPP.size > 900) WPP.clear(); const R = pRng(seed), cold = RID.coldOf(SK.ds()); L = []; while (L.length < n) { const g = RID.party(R, cold, SK.simSec() / 3600 % 24).L; if (L.length + g.length <= n) L.push(...g); else if (g.length === 1) break; } WPP.set(k, L); return L; }
// one figure at (x, y, z) of a car, facing yaw there. v: how fast it walks (m/s), w: how far it has walked
// who stands or walks at the doors of one car: [person, x, y, z, yaw, speed, walked]. A walker goes round the ones who stand still, two walkers give way to each other
function platPut(H, L, lim, pxm) { const R = .56; for (const o of L) { let ax = 0, az = 0; if (o[5] > .05 && o[7]) { const c = Math.cos(o[4]), s = -Math.sin(o[4]); for (const q of L) { if (q === o || !q[7]) continue; const rx = o[1] - q[1], rz = o[3] - q[3]; if (Math.abs(rx) > 1.2 || Math.abs(rz) > 1.2) continue; if (q[5] > .05) { const d = Math.hypot(rx, rz); if (c * Math.cos(q[4]) - s * Math.sin(q[4]) < -.3) { const k = -s * rx + c * rz, need = R - Math.abs(k), g = need > 0 ? (k < 0 ? -.5 : .5) * need * (1 - cl01((d - .55) / .65)) : 0; ax += -s * g; az += c * g; } /* face to face: each keeps to the side it is on */ else if (d < R && d > .001) { ax += rx / d * (R - d) * .5; az += rz / d * (R - d) * .5; } continue; }
        const k = -s * rx + c * rz, f = Math.abs(c * rx + s * rz), need = R - Math.abs(k); if (need > 0) { const g = (k < 0 ? -1 : 1) * need * (1 - cl01((f - .35) / .75) ** 2 * (3 - 2 * cl01((f - .35) / .75))); ax += -s * g; az += c * g; } } } o[8] = ax; o[9] = az; }
  for (const o of L) { if (!o[0]) continue; let z = o[3]; if (o[7]) { const sg = Math.sign(z); z = sg * Math.max(lim[0], Math.min(lim[1], Math.abs(z + o[9]))); if (Math.abs(o[3]) > lim[1] || Math.abs(o[3]) < lim[0]) z = o[3]; } putPerson(H, o[0], o[1] + o[8], o[2], z, o[4], o[5], o[6], pxm); } }
function spotFree(cs, H, first) { const e = H.elements, i = Math.round(e[12] / 14), j = Math.round(e[14] / 14); if (!first) for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) { const L = PSPOT.get((i + a) * 4e5 + j + b); if (L) for (const q of L) if (q[0] !== cs && Math.hypot(q[1] - e[12], q[2] - e[14]) < 12 && Math.abs(q[3] - e[13]) < 2) return false; } const k = i * 4e5 + j, L = PSPOT.get(k); L ? L.push([cs, e[12], e[14], e[13]]) : PSPOT.set(k, [[cs, e[12], e[14], e[13]]]); return true; }
// people inside a station (stfolk.js): the parties who come and go, and the staff of the shops in the shop's colour
const HWHO = new Map(); function hallWho(k) { let L = HWHO.get(k); if (!L) HWHO.set(k, L = RID.party(pRng(9001 + k * 37), RID.coldOf(SK.ds()), SK.simSec() / 3600 % 24).L.slice(0, 4)); return L; }
const SHOPC = { eki: [0xf2efe8, 0x8c1f1c], gift: [0x7c1f2a, 0x24262b], bento: [0xc2461e, 0x24262b], deli: [0x3f6b4a, 0x24262b], cafe: [0x2b2320, 0x3a2c24], conv: [0x17617a, 0x24262b] };
function hallStaff(s) { const R = pRng(700 + s.i * 11), p = makePerson(5200 + s.i * 7, { age: 21 + Math.floor(R() * 34), sex: R() < .7 ? 'f' : 'm', cold: .5, biz: 0 }), c = SHOPC[s.k] || SHOPC.gift; p.out = 'blouse'; p.bag = null; p.cane = false; p.car = []; p.wear = p.wear.filter(w => w === 'glasses' || w === 'mask'); if (/cap|beanie/.test(p.hair)) p.hair = p.sex === 'f' ? 'low' : 'crop'; p.col = p.col.slice(); p.col[2] = c[0]; p.col[3] = c[1]; p.mood = .8; return p; }
// what they do standing there: [pose, name of the pose where many share one far off]. Looking at the shelf, taking something out, reading the packet, handing the money over, pressing the machine's buttons, behind the counter, under the board
const upP = (o, L, R) => { const P = PPOSE.stand.slice(); for (const j in o) P[j] = o[j]; if (L) pReach(P, -1, L, false); if (R) pReach(P, 1, R, false); return P; };
const ACTP = { stand: PPOSE.stand, look: upP({ 13: -.20, 14: -.05 }), reach: upP({ 13: -.12, 14: -.10, 17: .9, 19: .5 }, null, [.44, 1.20, .12]), read: upP({ 13: -.42, 14: -.03, 16: -.7, 17: -.7, 18: .7, 19: .7 }, [.30, 1.12, -.07], [.30, 1.12, .08]), give: upP({ 13: -.22, 14: -.05, 17: .4, 19: .6 }, null, [.42, 1.08, .06]), press: upP({ 13: -.16, 17: 1.2, 19: .3 }, null, [.42, 1.22, .08]), serve: upP({ 13: -.28, 14: -.10, 16: 1.1, 17: 1.1 }, [.36, 1.06, -.12], [.38, 1.06, .12]), staff: upP({ 16: .5, 17: .5 }, [.16, .92, -.03], [.18, .93, .04]), board: upP({ 13: .34, 14: .04 }) };
function putPerson(H, p, x, y, z, yaw, v, w, pxm, dy = 0, act = null, seat = 0) { if (pn >= PMAX) return; const e = H.elements, wx = e[0] * x + e[4] * y + e[8] * z + e[12], wy = e[1] * x + e[5] * y + e[9] * z + e[13], wz = e[2] * x + e[6] * y + e[10] * z + e[14], d = Math.hypot(wx - camera.position.x, wy + 1 - camera.position.y, wz - camera.position.z), px = 1.6 * pxm / Math.max(.3, d) * QL().lod, L = px > 330 ? 0 : px > 100 ? 1 : px > 38 ? 2 : 3; if (d < 26 && RU.on && RU.feet.length < 300) RU.feet.push(wx, wy, wz); if (FT.on && Math.abs(wy - FT.y) < 1.5) { FT.meet(wx, wz); if (Math.abs(wx - FT.x) < .3 && Math.hypot(wx - FT.x, wz - FT.z) < .3) return; } if (d < 3) pNear = Math.min(pNear, Math.hypot(wx - camera.position.x, wz - camera.position.z));
  const ph = w / (.70 * p.S * p.ls) * Math.PI, sp = Math.min(1.1, v / 1.1); let ex = p.car || (p.car = p.with || [p.bag, p.cane ? 'cane' : null].filter(Boolean)); if (v > .05) walkPose(WPO, ph, sp, p, { roll: p.bag === 'roll', cane: p.cane, pack: p.bag === 'pack', hold: !!(p.baby || p.with) }); else { const ph1 = !p.baby && !p.with && p.age > 12 && p.age < 60 && (act ? act === 'phone' : p.ph < .4) && L < 3, S = p.baby || p.with ? PPOSE.hold : ph1 ? PPHONE : PPOSE.stand; for (let j = 0; j < S.length; j++) WPO[j] = j < 4 ? 0 : S[j]; WPO[12] = Math.sin(performance.now() / 4100 + p.ph * 40) * (ph1 ? 0 : .45); WPO[14] = -p.stoop; if (ph1) { if (L < 2) ex = [...ex.filter(k => k !== 'tote'), 'phone']; } }
  let sit = 0, fl = null; if (act && v <= .05 && act !== 'phone') { const s = act === 'sit' || act === 'sitphone', S = s ? act === 'sit' ? PPOSE.rest : PPOSE.phone : p.baby || p.with ? PPOSE.hold : ACTP[act] || PPOSE.stand; for (let j = 0; j < S.length; j++) WPO[j] = S[j]; WPO[12] = act === 'staff' || act === 'look' || act === 'board' || act === 'stand' || act === 'sit' ? Math.sin(performance.now() / (2600 + p.ph * 1900) + p.ph * 40) * (act === 'staff' ? .5 : .28) : 0; if (!s) WPO[14] -= p.stoop; ex = ex.filter(k => k !== 'phone'); if (act === 'sitphone' && L < 2) ex = [...ex.filter(k => k !== 'tote'), 'phone']; if (s) { fl = wy + Math.max(0, seat - .46); /* on a high stool the feet rest on its bar */ sit = sitY(p, seat + seatHip(p)); if (ex.includes('roll')) { ex = ex.filter(k => k !== 'roll'); const a = yaw + Math.atan2(-e[2], e[0]), c = Math.cos(a), n = -Math.sin(a); if (L < 3) WCR.put('roll', 0, pack(p, wx + c * .62 - n * .12, wy, wz + n * .62 + c * .12, a, PPOSE.stand, undefined, P36)); } /* the suitcase stands in front of them */ } }
  if (act && v <= .05 && act !== 'phone') WCR.hint = act === 'sit' || act === 'sitphone' ? { k: act === 'sit' ? 'rest' : 'phone', floor: fl, share: act } : { k: '=' + (p.baby || p.with ? 'hold' : act), share: p.baby || p.with ? 'h' : act }; else WCR.hint = v > .05 ? L === 2 ? { share: 'w' + (Math.floor(ph / Math.PI * 8) & 15) + (sp > .6 ? 'f' : 's') } : null : { k: '=' + (p.baby || p.with ? 'hold' : L < 3 && WPO[7] > 1 ? 'phone' : 'stand'), share: p.baby || p.with ? 'h' : WPO[7] > 1 ? 'p' : 's' };
  const yw = yaw + Math.atan2(-e[2], e[0]); pack(p, wx, wy + (v > .05 ? Math.abs(Math.sin(ph)) * .022 * sp : 0) + dy + sit, wz, yw, WPO, undefined, P36); WCR.add(p, P36, L, L < 3 ? ex : null); pn++;
  if (p.baby && L < 3) { const b = p.baby, c = Math.cos(yw), s = -Math.sin(yw); pack(b, wx + c * .17, wy + 1.02 * p.S - .9 * b.ls * b.S, wz + s * .17, yw + Math.PI, PPOSE.baby, { apart: .3 }, P36); WCR.hint = { k: '=baby', share: 'b' }; WCR.add(b, P36, L); } }
const lerp = (a, b, u) => a + (b - a) * u, cl01 = u => Math.max(0, Math.min(1, u));
// platform surface straight below a point (the highest within far): the same answer as a ray cast down, but each platform mesh keeps
// its triangles in 4 m cells, so a probe looks at a handful of triangles instead of every one in the chunk. A station such as Tokyo
// probes thousands of points along all its stopped trains, and casting rays through whole chunks took the phone a minute or more.
function platGrid(m) { if (m.userData.pg) return m.userData.pg; const G = m.geometry, P = G.attributes.position.array, I = G.index ? G.index.array : null, n = I ? I.length : P.length / 3, cs = 4, cells = new Map();
  for (let t = 0; t < n; t += 3) { const a = (I ? I[t] : t) * 3, b = (I ? I[t + 1] : t + 1) * 3, c = (I ? I[t + 2] : t + 2) * 3;
    if (Math.abs((P[b] - P[a]) * (P[c + 2] - P[a + 2]) - (P[c] - P[a]) * (P[b + 2] - P[a + 2])) < 1e-4) continue; // a wall: no top to stand on
    const i0 = Math.floor(Math.min(P[a], P[b], P[c]) / cs), i1 = Math.floor(Math.max(P[a], P[b], P[c]) / cs), j0 = Math.floor(Math.min(P[a + 2], P[b + 2], P[c + 2]) / cs), j1 = Math.floor(Math.max(P[a + 2], P[b + 2], P[c + 2]) / cs);
    for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) { const k = i + ',' + j; let L = cells.get(k); if (!L) cells.set(k, L = []); L.push(a, b, c); } }
  return m.userData.pg = { cells, cs, P }; }
function platDown(objs, wx, wy, wz, far) { let best = null;
  for (const m of objs) { const e = m.matrixWorld.elements; if (e[10] !== 1 || e[1] || e[2]) { const r = new THREE.Raycaster(new THREE.Vector3(wx, wy, wz), new THREE.Vector3(0, -1, 0), 0, far).intersectObject(m, false)[0]; if (r && (best == null || r.point.y > best)) best = r.point.y; continue; }
    const g = platGrid(m), x = (wx - e[12]) / e[0], y = wy - e[13], z = wz - e[14], L = g.cells.get(Math.floor(x / g.cs) + ',' + Math.floor(z / g.cs)); if (!L) continue; const P = g.P;
    for (let q = 0; q < L.length; q += 3) { const a = L[q], b = L[q + 1], c = L[q + 2], x1 = P[b] - P[a], z1 = P[b + 2] - P[a + 2], x2 = P[c] - P[a], z2 = P[c + 2] - P[a + 2], dn = x1 * z2 - x2 * z1, px = x - P[a], pz = z - P[a + 2];
      const u = (px * z2 - x2 * pz) / dn, v = (x1 * pz - px * z1) / dn; if (u < -1e-6 || v < -1e-6 || u + v > 1 + 1e-6) continue;
      const h = P[a + 1] + u * (P[b + 1] - P[a + 1]) + v * (P[c + 1] - P[a + 1]); if (h <= y && y - h <= far && (best == null || h + e[13] > best)) best = h + e[13]; } }
  return best; }
// which side of the train faces a platform: test just outside both sides against the real platform outlines
// in steps, a few doors a frame: all of a long train at once took 40 ms whenever one stopped nearby
function* platformSides(cs) { const pd = [];
  // look for a platform surface beside every door, on both sides, among the platform meshes only (never another train, a roof or a
  // wall): a door with no platform under it stays shut and nobody stands there, so no one is ever left standing in the air
  const objs = []; root.traverse(o => { if (o.isMesh && o.userData.plat) objs.push(o); }); for (const m of objs) m.updateMatrixWorld();
  const o = new THREE.Vector3();
  const probe = (H, x, s) => { let near = 0, last = 0, y0 = null; // walk out from the body: where the platform starts, where it ends, how high it is
    for (let d = 1.8; d <= 12; d += .3) { o.set(x, 3.2, s * d).applyMatrix4(H); const hy = platDown(objs, o.x, o.y, o.z, 7);
      const yl = hy != null ? hy - o.y + 3.2 : null, ok = yl != null && yl > .3 && yl < 2.6 && (y0 == null || Math.abs(yl - y0) < .35);
      if (ok) { if (!near) { near = d; y0 = yl; } last = d; } else if (near) break; if (!near && d > 4.5) break; }
    return near ? { near, last, y: y0 } : null; };
  const out = new Set();
  for (let ci = 0; ci < cs.list.length; ci++) { const car = cs.list[ci], tail = car.tail; car.holder.updateMatrixWorld(true); const H = car.holder.matrixWorld; pd[ci] = [];
    for (let di = 0; di < car.doors.length; di++) { const d = car.doors[di].d, hs = tail ? -d.side : d.side, hx = tail ? -d.xc : d.xc; if (di % 2 === 0) { yield; car.holder.updateMatrixWorld(true); }
      // the door itself and 6 m either side of it (where people queue and walk off): all must stand over the platform
      const c = probe(H, hx, hs); if (!c) { pd[ci][di] = null; continue; } const a = probe(H, hx - 6, hs), b = probe(H, hx + 6, hs);
      const rm = DRESSES.size ? dressRoom(o.set(hx, 0, hs * 2.6).applyMatrix4(H).x, o.z) : null; // platform doors in front, stalls and benches in the middle
      pd[ci][di] = { near: c.near + .35, depth: Math.max(c.near + .6, Math.min(c.last, a ? a.last : c.last, b ? b.last : c.last, rm ? rm.max : 99) - .5), q0: rm ? rm.q0 : 0, posts: rm ? rm.post : 0, lw: rm ? rm.lw : 99, ways: rm && rm.ways ? rm.ways.map(q => { const [a, b] = q.map(p => o.set(p[0], H.elements[13], p[1]).applyMatrix4(new THREE.Matrix4().copy(H).invert()).toArray()); return { x: a[0], l: a[2] * hs, d: Math.sign(b[0] - a[0]), inn: rm.inn }; }) : null, y: c.y, xa: a ? -6 : 0, xb: b ? 6 : 0 }; out.add(hs); } }
  cs.pd = pd; cs.sideT = performance.now(); cs.pAny = out.size > 0; cs.pMiss = cs.list.some((car, ci) => car.doors.some((dd, di) => !cs.pd[ci][di] && out.has(car.tail ? -dd.d.side : dd.d.side)));
  return [...out]; }
// ---------- the passengers inside (riders.js) ----------
const RCLK = { tr: null, t: -1, K: null }; // where the train is in its run, worked out once a frame
function riderClock(tr, p) { const n = pTime(p); if (RCLK.tr === tr && RCLK.t === n) return RCLK.K; RCLK.tr = tr; RCLK.t = n; try { RCLK.K = RID.clock(tr, p, n); } catch (e) { RCLK.K = null; } return RCLK.K; }
// the seating plan of a car whose inside has been built; cars nobody has looked into have none
function riderPlan(cs, ci) { const I = cs.ins && cs.ins[ci], tr = cs.tr; if (!I || !tr || tr.rogue || !tr.path || !Object.keys(PAX).length || cs.crId) return null; const ds = SK.ds(); let M = tr.__rp; if (!M || M.ds !== ds) M = tr.__rp = { ds, m: new Map() }; return planOf(tr, cs, ci, I.v, M); }
function planOf(tr, cs, ci, v, M) { const ds = M.ds; let q = M.m.get(ci); if (!q || q.v !== v) { const nm = tr.path.ev.map(e => tr.st[e.i][0]), old = q; M.m.set(ci, q = RID.makePlan(ds + tr.kana + tr.no + '#' + ci, v, tr.path.ev, nm, { cls: v.cls, pax: s => PAX[s] ? PAX[s][2] : 20, cold: RID.coldOf(ds), slow: /こだま|なすの|たにがわ|つるぎ/.test(tr.kana), guests: (M.g || (M.g = RID.guestCars(ds + tr.kana + tr.no, cs.list.length, /はやぶさ|はやて|やまびこ|なすの|こまち|つばさ/.test(tr.kana))))[ci] })); if (old) q.was = old.was || old.me; } return q; }
const ridersShown = (cs, ci) => { if (FT.on) return !!FT.S && FT.S.cs === cs && FT.S.ci === ci; const S = IN_.st; return cabOn && camState.mode === 5 && S && S.cs === cs && Math.abs(S.ci - ci) < 2 && (S.ci === ci || nearEnd(S, ci)); }, nearEnd = (S, ci) => Math.abs(S.p.x) > CL / 2 - 7 && (S.p.x > 0) === (ci < S.ci);
const RCAR = { value: [new THREE.Matrix4(), new THREE.Matrix4(), new THREE.Matrix4()] };
function ridersFrame(tr, cs, S, dt, p) { folkStart(); if (!ICR) { ICR = new FolkCrowd(new Crowd(cabScene, { cars: RCAR, order: 1 }), { cars: RCAR, order: 1, rows: 192, warm: g => (folkMats(g), inTurn(g, cabCam, cabScene)) }); folkMats(ICR.g); } const K = !p || cs.crId ? null : riderClock(tr, p), q = K && riderPlan(cs, S.ci); if (!q) { ICR.g.visible = false; return; } ICR.g.visible = true; const now = performance.now(); if (q.was) { for (const k of q.was) if (q.Y.S[k]) RID.claim(q, k, K); q.was = null; } // the car was built again: your seats stay yours
  if (S.seat != null && S.I.v.seats[S.seat].room == null && (S.cl !== S.seat || S.clp !== q)) { S.cl = S.seat; S.clp = q; RID.claim(q, S.seat, K); } else if (S.seat == null) S.cl = null;
  const rt_ = SK.rate ? SK.rate() : 1, L = []; for (const [j, i] of [[S.ci, 0], [S.ci - 1, 1], [S.ci + 1, 2]]) { if (j < 0 || j >= cs.list.length || i && !(cs.ins && cs.ins[j] && !cs.ins[j].pre) || (i && !(FT.on ? S.next && nearEnd(S, j) : ridersShown(cs, j)))) continue; const P = i ? riderPlan(cs, j) : q; if (!P) continue; if (i) { relM(cs, S.ci, j, RCAR.value[i]); if (FT.on) RCAR.value[i].premultiply(FTM); } const pd = p.stop && cs.sides && cs.pd && cs.pd[j], sd0 = cs.sides && cs.sides.length ? cs.sides[0] : cs.rsd || 1, t = cs.list[j].tail; cs.rsd = sd0; const side = !pd ? [sd0, sd0] : [0, 1].map(k => { for (const di of [2 * k, 2 * k + 1]) if (pd[di]) { const s = cs.list[j].doors[di].d.side; return t ? -s : s; } return pd[2 * k] === undefined ? sd0 : 0; }); if (P.se && !P.snap && dt < .5) side.forEach((s1, k) => { const s0 = P.se[k]; if (s1 && s0 && s0 !== s1) side[k] = s0 + Math.sign(s1 - s0) * Math.min(Math.abs(s1 - s0), dt * 1.3 * Math.max(1, Math.abs(rt_))) || 1e-3; }); P.se = side; /* the platform turned out to be on the other side: those by the door go across */ RID.step(P, K, side, k => { const D = K.len0; let o = 0; for (const di of [2 * k, 2 * k + 1]) { const dd = cs.list[j].doors[di]; if (dd && (t ? -dd.d.side : dd.d.side) === side[k]) o = dd.o || 0; } return { o, cut: RID.cutOf(D) }; }, m => { const D = cs.ins[j].gd[m]; return D ? D.o : 1; }, Math.abs(rt_) > 10 || rt_ < 0); cs.ins[j].rp = P; cs.ins[j].rpT = now; L.push({ P, i, dx: i ? (i === 1 ? CL : -CL) : 0, side, own: !i, reach: 60 }); }
  const as = cabCam.aspect || 1, tan = Math.tan(cabCam.fov * R2 / 2) * as, C = { now: K.now, hour: K.now / 3600 % 24, rt: now / 1000, dt, ease: ez(dt, 4), snap: S.rs !== q || Math.abs(SK.rate ? SK.rate() : 1) > 10 }; S.rs = q;
  RID.draw(ICR, L, K, C, { x: S.p.x, y: S.p.y, z: S.p.z, yaw: S.yaw, tan, free: Math.abs(S.pitch) > .7, stand: S.seat == null, seat: S.seat, q: Math.max(.8, Math.sqrt(QL().lod)) }, IFY); }
const seatTaken = (S, k) => { const q = S && S.I && riderPlan(S.cs, S.ci), p = q && SK.posOf(S.tr), K = p && riderClock(S.tr, p); return !!K && RID.taken(q, k, K); };
function stopScene(cs, r) {
  const p = r.p, stopped = p.stop && p.kmh === 0 && p.sa != null, t = pTime(p) - (p.sa || 0); let D = (p.sd || 0) - (p.sa || 0); if (D < 0) D += 86400;
  const key = stopped ? r.tr.no + '|' + r.tr.kana + '|' + p.stop + '|' + p.sa : ''; if (cs.sk !== key) { cs.sk = key; cs.sides = null; cs.pTry = 0; }
  if (stopped && cs.sides && (!cs.pAny || (cs.pMiss && cs.pTry < 3)) && performance.now() - (cs.sideT || 0) > 2500) { cs.sides = null; cs.pTry = (cs.pTry || 0) + 1; } // platform chunks may still be streaming in: look again a few times // platform chunk may not have streamed in yet: look again
  if (!stopped || cs.sides) cs.sj = null; else if (PLAT !== null && (PLAT.length || platforms())) { if (!cs.sj || cs.sj.k !== key) cs.sj = { k: key, g: platformSides(cs) }; const t0 = performance.now(); let q; do q = cs.sj.g.next(); while (!q.done && performance.now() - t0 < (DRYON ? 4 : 1)); if (q.done) { cs.sides = q.value; cs.sj = null; } else DRYMORE = true; } if (stopped) platforms();
  if (!stopped) cs.go = 0; if (!stopped && !cs.doorsOut) return; // running with the doors shut: nothing to do
  const sides = cs.sides || [], short = D < 20, oOpen = short ? cl01((t - .5) / 1.5) : cl01((t - 1) / 3), oClose = short ? cl01((D - 1 - t) / 2) : cl01((D - 4 - t) / 4), o = stopped && !(p.first && t < 0) ? Math.min(oOpen, oClose) : 0; cs.go = stopped && !(p.first && t < 0) ? short ? Math.min(cl01((t - .1) / 1.4), cl01((D - .2 - t) / 2)) : Math.min(cl01((t - .2) / 2.6), cl01((D - 2 - t) / 4)) : 0; // go: the platform doors, open before the train's and shut after them
  const pax = PAX[p.stop] ? PAX[p.stop][2] : 20, nDoorsSide = cs.list.reduce((s, c) => s + c.doors.length / 2, 0) || 1, mean = Math.min(9, pax / nDoorsSide), avail = Math.max(6, (short ? D - 4 : D - 12) - 4);
  const pxm = camera ? renderer.domElement.height / 2 / Math.tan(camera.fov * R2 / 2) : 1e3; cs.doorsOut = false;
  for (let ci = 0; ci < cs.list.length; ci++) { const car = cs.list[ci], tail = car.tail, H = car.holder.matrixWorld; let any = false, spot = null; const PL = {}; const few = DW.on && !DRYON && !DW.sees(H.elements[12], H.elements[13] + 1, H.elements[14], 20) || camera && .45 * pxm < .7 * Math.hypot(H.elements[12] - camera.position.x, H.elements[13] - camera.position.y, H.elements[14] - camera.position.z); // people this far away are thinner than a pixel
    if (few && car.oo === o && car.osd === cs.sides && car.ost === stopped) { if (car.doorOpen) cs.doorsOut = true; continue; } car.oo = o; car.osd = cs.sides; car.ost = stopped; /* nothing here moves and nobody is seen */
    for (let di = 0; di < car.doors.length; di++) { const dd = car.doors[di], d = dd.d, hs = tail ? -d.side : d.side, pdd = cs.pd && cs.pd[ci] ? cs.pd[ci][di] : null, open = stopped && sides.includes(hs) && !!pdd, oo = open ? o : 0;
      if (oo !== dd.o) { dd.o = oo; const e1 = cl01(oo / .25), e2 = cl01((oo - .25) / .75); dd.e = e2; dd.px = d.sl * d.w * .99 * e2; dd.pz = -d.side * .062 * e1; } /* the leaf goes into the wall, then along inside it */ if (oo > 0) any = true;
      if (!open || !WCR || few || (spot ??= spotFree(cs, H)) === false) continue;
      // passengers for this door: counts vary door to door around the station's mean
      const LM = pdd.depth, PN = pdd.near, PL_ = PL[hs] || (PL[hs] = { L: pdd.posts ? [-18.75, -6.25, 6.25, 18.75].map(x => [null, x, pdd.y, hs * pdd.posts, 0, 0, 0, true]) : [], lim: [PN, LM + .35] }), PY = pdd.y, XA = pdd.xa, XB = pdd.xb, seed = (r.tr.no * 131 + ci * 17 + di * 7 + (p.sa | 0)) % 100003, hx = tail ? -d.xc : d.xc, a = d.a;
      const q = cs.late && cs.late[ci] === cs.sk ? null : riderPlan(cs, ci), K = q && riderClock(r.tr, p), sq = K && K.t0 >= 0 ? RID.scheduleOf(q, K).doors[di >> 1] : null, inn = sq && ridersShown(cs, ci), lIn = inn ? a + .1 : -9; // with a seating plan the same people walk out of the car and onto the platform
      const nA = sq ? sq.A.length : p.first ? 0 : Math.round(mean * (.3 + 1.4 * hsh(seed))), nB = sq ? sq.B.length : p.last ? 0 : Math.round(mean * (.3 + 1.4 * hsh(seed + 1)));
      const LA = sq ? sq.A.map(o => o.r.p) : nA ? doorCrowd(seed * 2 + 1, nA) : [], LB = sq ? sq.B.map(o => o.r.p) : nB ? doorCrowd(seed * 2 + 2, nB) : [];
      const ga = Math.min(1.8, avail * .35 / Math.max(1, nA)), tb0 = 4 + nA * ga + 1.2, gb = Math.max(.45, Math.min(1.5, (avail * .5 - nA * ga) / Math.max(1, nB)));
      const nQ = Math.ceil(nB * .65), tq = tb0 + nQ * gb, span = Math.max(4, (short ? D - 3 : D - 14) - tq), q0 = Math.max(a + .9, PN, pdd.q0), per = Math.max(1, Math.floor((LM - .75 - q0) / .78) + 1); let kq = 0, kl = 0;
      const lq = Math.min(LM + .3, q0 + (Math.min(per, Math.ceil((sq ? sq.B.filter(o => !o.late).length : nQ) / 2)) - 1) * .78 + .75); // where the queue ends
      for (let j = 0; j < LA.length; j++) { if (sq && sq.A[j].r.a !== K.e0) continue; const e = t - (sq ? sq.A[j].t + RID.lagOf(sq.A[j].r, K.e0) : 4 + j * ga); if (e < 0) { if (!sq) break; continue; } const r1 = hsh(seed + 10 + j), Wy = pdd.ways && hsh(seed + 60 + j) < .9 ? pdd.ways[r1 < .72 ? 0 : pdd.ways.length - 1] : null, dx = Wy && Math.abs(Wy.x - hx) > 1.6 ? Wy.x - hx : Math.max(XA * 1.5, Math.min(XB * 1.5, (r1 - .5) * 18)), dl = Math.min(LM + .3, pdd.lw, Math.max(2.4 + hsh(seed + 30 + j) * 3.2, lq + .1 + hsh(seed + 30 + j) * .8));
        let x, l, y, yaw, w; if (e < 1) { x = hx; l = lerp(a - .4, a + .7, e); if (l < lIn) continue; y = lerp(Math.max(1.32, PY), PY, cl01(e * 1.6)); yaw = -hs * Math.PI / 2; w = e * 1.1; } // straight out between the two lines of people waiting, then round the corner and away
        else { const go = (e - 1) * 1.2, r0 = Math.min(.8, Math.abs(dx) * .5, (dl - a - .7) * .8), L1 = Math.max(0, dl - r0 - a - .7), arc = r0 * Math.PI / 2, sx = Math.sign(dx) || 1; if (go > L1 + arc + Math.abs(dx) + (Wy ? 45 : 4)) continue; y = PY; w = 1.1 + go; const rest = Wy ? go - L1 - arc - Math.abs(Wy.x - hx) + r0 : -1; if (rest > 0 && dx === Wy.x - hx) { /* to the head of the stairs, across to them, down */ const c = Math.abs(Wy.l - dl); if (rest < c) { x = Wy.x; l = dl + Math.sign(Wy.l - dl) * rest; yaw = -hs * Math.sign(Wy.l - dl) * Math.PI / 2; } else { const m = (rest - c) * (rest - c > 1.1 ? .62 : 1), D_ = Wy.inn.drop(Math.max(0, m - 1.1)); if (D_ == null) continue; x = Wy.x + Wy.d * m; l = Wy.l; y = PY + D_; yaw = Wy.d < 0 ? Math.PI : 0; } PL_.L.push([LA[j], x, y, hs * l, yaw, 1.05, w, false]); continue; } if (go < L1) { x = hx; l = a + .7 + go; yaw = -hs * Math.PI / 2; } else if (go < L1 + arc) { const u = (go - L1) / r0; x = hx + sx * r0 * (1 - Math.cos(u)); l = dl - r0 + r0 * Math.sin(u); yaw = Math.atan2(-hs * Math.cos(u), sx * Math.sin(u)); } else { x = hx + sx * (r0 + go - L1 - arc); l = dl; yaw = sx < 0 ? Math.PI : 0; } }
        PL_.L.push([LA[j], x, y, hs * l, yaw, 1.15, w, l > a + .75]); }
      for (let k = 0; k < LB.length; k++) { const late = sq ? sq.B[k].late : k >= nQ, i = late ? (sq ? sq.B.length - 1 - kl++ : k) : kq++, sg = i % 2 ? 1 : -1, rank = i >> 1, col = Math.floor(rank / per); let sx = hx + sg * (.60 + col * .95), sl = q0 + (rank % per) * .78; const L1 = Math.hypot(sx - hx, sl - a - .45), tw = L1 / 1.25, ts = sq ? sq.B[k].t - .9 - tw + RID.lagOf(sq.B[k].r, K.e0) : late ? tq + (k - nQ + hsh(seed + 70 + k)) * span / Math.max(1, nB - nQ) : tb0 + k * gb, e = t - ts; let x, l, y, yaw = hs * Math.PI / 2, v = 0, w = 0;
        if (late) { const fx = Math.max(XA * 2.5, Math.min(XB * 2.5, (hsh(seed + 90 + k) - .5) * 30)), fl = Math.min(LM, pdd.lw, q0 + 1.5 + hsh(seed + 95 + k) * 2), qx = sx, ql = sl, L0 = Math.hypot(hx + fx - qx, fl - ql), tw0 = L0 / 1.3; if (e < -tw0) continue; if (e < 0) { const u = 1 + e / tw0; sx = lerp(hx + fx, qx, u); sl = lerp(fl, ql, u); v = 1.3; w = L0 * u; yaw = Math.atan2(-hs * (ql - fl), qx - hx - fx); } }
        if (e < 0) { x = sx; l = sl; y = PY; } else { v = 1.2; if (e < tw) { const u = e / tw; x = lerp(sx, hx, u); l = lerp(sl, a + .45, u); y = PY; w = u * L1; yaw = Math.atan2(hs * (sl - a - .45), hx - sx); } else { const u = (e - tw) / .9; if (u > 1) continue; x = hx; l = lerp(a + .45, a - .45, u); if (l < lIn) continue; w = L1 + u * .9; y = lerp(PY, Math.max(1.32, PY), cl01(u * 1.5)); } }
        PL_.L.push([LB[k], x, y, hs * Math.min(l, LM), yaw, v, w, e < 0 || l > a + .75]); } }
    for (const k in PL) platPut(H, PL[k].L, PL[k].lim, pxm);
    if (any) cs.doorsOut = true; car.doorOpen = any; }
}


// ---------- getting off and on (platform.js): out through an open side door, round the platform, into any train standing there ----------
let FCH = { list: [] }; function footChunks() { const L = []; for (const c of CH.values()) { if (c.z !== 15 || !c.grp || !c.tb) continue; const p = c.grp.position, q = c.grp.scale.x; if (FT.x > c.tb[0] * q + p.x - 260 && FT.x < c.tb[2] * q + p.x + 260 && FT.z > c.tb[1] + p.z - 260 && FT.z < c.tb[3] + p.z + 260) L.push(c.grp); } // a platform belongs to the piece its middle lies in
  if (L.length !== FCH.list.length || L.some((g, i) => g !== FCH.list[i])) FCH = { list: L }; return FCH; }
const skinAt = (cs, y) => { const D = DIM[cs.key] || DIM.N700S; return zAt(y, D[0], D[1]); };
const FT = new Foot({ skin: skinAt, consists: () => consists.values(), chunks: footChunks, origin: () => origin, toW: (a, b) => toW(a, b), fromW: (x, z) => fromW(x, z), platDown, colG: () => M.colG, postG: BG.post, wallM: () => M.vc, walkK: () => walkK(), PLAT: () => PLAT, fast: () => Math.abs(SK.rate ? SK.rate() : 1) > 10, gl2: () => renderer.capabilities.isWebGL2, last: tr => { const p = SK.posOf(tr); return !p || !!p.last || !!p.dead; } });
const walking = () => camState.mode === 5 && (!followSt || FT.on), eyeS = () => FT.on ? FT : IN_.st;
// the side doors of the car you are in, where there is a platform outside
function carGates(S) { const cs = S.cs, c = cs.list[S.ci], P = cs.pd && cs.sk && cs.sides && !cs.crId && cs.pd[S.ci]; return P ? c.doors.map((dd, di) => { const t = c.tail ? -1 : 1; return P[di] && { cs, ci: S.ci, di, H: c.holder.matrixWorld, x: t * dd.d.xc, s: t * dd.d.side, a: dd.d.a, w: dd.d.w, o: dd.o, dd }; }).filter(Boolean) : []; }
const sideGate = (S, x, z) => !!S.gt && S.gt.some(q => q.o >= DOPEN && Math.abs(x - q.x) <= q.w / 2 - .16 && z * q.s > S.I.v.WI - .55 && z * q.s < q.a + .4);
function gateBack(S, dt) { const m = S.I.v.WI - .165, e = Math.abs(S.p.z); if (!(e > m && e < m + .9) || cabAt(S)) return false; S.p.z -= Math.sign(S.p.z) * Math.min(1.5 * dt, e - m + .001); return true; } // a door closing with you in it moves you back into the car
function footOut(S) { let b = null; const k = skinAt(S.cs, S.p.y) + .05; for (const q of S.gt || []) if (q.o >= DOPEN && S.p.z * q.s > Math.min(q.a + .12, k) && (!b || Math.abs(q.x - S.p.x) < Math.abs(b.x - S.p.x))) b = q; if (b) FT.go = { out: b, S }; } // the door you stand in, not the one at the car's other end
// the open side door in front of you
function outDoor(S) { if (!S || S.seat != null || !S.gt || S.ur) return null; let b = null, bd = 1.6; for (const q of S.gt) { if (q.o < DOPEN) continue; const dx = q.x - S.p.x, dz = q.s * S.I.v.WI - S.p.z, l = Math.hypot(dx, dz); if (l < bd && (l < .5 || (Math.cos(S.yaw) * dx - Math.sin(S.yaw) * dz) / l > .25)) { bd = l; b = q; } } return b; }
// 「下車」「上車」 pressed: you walk through the door by yourself; any key or the stick takes over again
function autoWalk(S, dt, user) { const A = S.auto, q = S.gt.find(q => q.di === A.di), e = q ? S.p.z * q.s : 0; if (user > .08 || !q || q.o < DOPEN || (A.t += dt) > 7 || A.in && e < .5) { S.auto = null; return null; }
  const line = Math.abs(S.p.x - q.x) < .1, tx = q.x - S.p.x, tz = (A.in ? .2 : line ? q.a + .6 : Math.min(e, .85)) * q.s - S.p.z, a = Math.atan2(-tz, tx), d = Math.atan2(Math.sin(a - S.yaw), Math.cos(a - S.yaw)); S.yaw += d * ez(dt, 6); return Math.abs(d) > 1.2 && !A.in ? [0, 0] : [Math.cos(a - S.yaw), -Math.sin(a - S.yaw)]; }
function footNames(a, b) { hud.querySelector('.nm').textContent = a; hud.querySelector('.sr').textContent = b; }
function footUI() { if (CREW.active) CREW.end(); footNames(FT.name + ' 站', '月台'); FT.sub = '月台'; hud.querySelector('.cam').textContent = '視角：' + (FT.on ? '走路' : ['空拍', '全景'][camState.si | 0]); drvUI(); updCarUI(); updInsideUI(); FT.nxT = -1e9; }
function footLeave({ out: q, S }) { const tr = S.tr, p = SK.posOf(tr), nm = p && p.stop, s = nm && stationAt(nm); if (!s) return; const D = window.SKDRV, c = D && D.get(tr);
  if (c && c === D.player()) { c.hold = true; if (c.notch > -7) c.setNotch(-7); } // the train you drive waits for you with its brakes on and its doors open
  const th = FT.enter(nm, q, S); if (ME && ME.y != null) ME.y += th; followTr = null; followSt = { ...s, p: { ll: [FT.la, FT.lo], km: 0, kmh: 0, stop: nm } }; camState.px = camState.pz = camState.si = camState.car = 0; camState.mode = 5; IN_.st = null; IN_.look = null; IN_.hintT = performance.now() + 9000; if (S.auto) FT.auto = { cs: q.cs, ci: q.ci, di: q.di, t: 0, out: true }; footUI(); }
function footBoard(q) { const cs = q.cs, tr = cs.tr, th = yawOf(q.H), l = FT.at(q, FT.x, FT.z), D = window.SKDRV, c = D && D.get(tr), auto = FT.auto ? { di: q.di, t: 0, in: true } : null; if (D && D.player()) { if (c === D.player()) c.hold = false; else D.release(D.player().tr); }
  const I = saloonInst(cs, q.ci, tr), S = { tr, cs, ci: q.ci, I, p: new THREE.Vector3(l.x, IFY + 1.6, l.z), yaw: FT.yaw - th, pitch: FT.pitch, seat: null, ph: FT.ph, eyeY: FT.eyeY - q.H.elements[13], auto }; FT.clear(); RCAR.value[0].identity(); if (ME && ME.y != null) ME.y -= th;
  followSt = null; followTr = tr; tgtInit = false; camState.mode = 5; S.no = camState.car = carNoOf(tr, cs.list.length, q.ci); S.gt = carGates(S); IN_.st = S; trainNames(tr); hud.querySelector('.cam').textContent = '視角：' + MODES[5]; IN_.hintT = performance.now() + 5000; drvUI(); updCarUI(); updInsideUI(); mapFollow(tr); }
function trainNames(tr) { footNames(`${tr.kana} ${tr.no}號`, (SK.SERIES[tr.ser] || SK.SERIES.N700S).label + `・${cars(tr)} 節`); }
function mapFollow(tr) { if (!SK.select || SK.sel() === tr) return; SK.setFollow(false); SK.select(tr); SK.setFollow(true); const i = document.getElementById('info'); if (i) i.style.visibility = 'hidden'; }
// the windows of the car beside you: cut out of the world like an open door, so the real inside shows, with a pane of tinted glass before it
const PANES = new Map(); function paneOf(cs, ci) { const v = layOf(cs, ci); let g = PANES.get(v); if (!g) { const D = DIM[cs.key] || DIM.N700S, W = winOf(cs.key), L = v.wx; PANES.set(v, g = { cut: paneGeo(L, W, D[0], D[1], .02), glass: paneGeo(L, W, D[0], D[1], .02) }); } return g; }
const PNM = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { k: { value: .5 }, sky: CU.uSkyC, r: { value: 1 } }, vertexShader: 'varying vec3 n, e; void main() { vec4 p = modelViewMatrix * vec4(position, 1.); n = normalize(normalMatrix * normal); e = p.xyz; gl_Position = projectionMatrix * p; }',
  fragmentShader: 'varying vec3 n, e; uniform float k, r; uniform vec3 sky; void main() { float c = clamp(-dot(normalize(e), normalize(n)), 0., 1.), f = (.05 + .95 * pow(1. - c, 5.)) * r; gl_FragColor = vec4(sky * f, 1. - k * (1. - f)); \n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}', blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor });
// from the platform the inside is drawn only where a window or an open door lets you see it (stencil 1, set by FT.cutOut): its walls are not cut to the curve of the roof
const STM = new Set(); let stmN = 0; function onlyThrough(on) { if (!on) { if (STM.size) { for (const m of STM) m.stencilWrite = false; STM.clear(); } stmN = 0; return; } if (stmN++ % 20) return; const own = new Set(), mats = (o, f) => o && o.traverse(q => { if (q.material) (Array.isArray(q.material) ? q.material : [q.material]).forEach(f); }), Me_ = meGet(); if (Me_) mats(Me_.P.G, m => own.add(m));
  for (const G of [IN_.G, ICR && ICR.g]) mats(G, m => { if (STM.has(m) || own.has(m)) return; STM.add(m); m.stencilWrite = true; m.stencilWriteMask = 0; m.stencilFunc = THREE.EqualStencilFunc; m.stencilRef = 1; }); }
let GLP = null; function glassPane(w, day) { if (!GLP) { if (!w) return; GLP = new THREE.Mesh(w.glass, PNM); GLP.matrixAutoUpdate = false; GLP.frustumCulled = false; GLP.renderOrder = 60; cabScene.add(GLP); } GLP.visible = !!w; if (!w) return; GLP.geometry = w.glass; GLP.matrix.copy(FT.M); GLP.matrixWorldNeedsUpdate = true; PNM.uniforms.k.value = .92 - .37 * day; PNM.uniforms.r.value = .25 + .75 * day; }
// close to an open door the two cars beside it are there too, as they will be once you are in: through the gangway you see the same before and after your step. Made one a frame while you walk up to it
function nextCars(S) { const { cs, ci, tr } = S, q = FT.doors.find(q => q.cs === cs && q.ci === ci && q.o >= DOPEN), d = q ? q.d : 9, on = d < 1.5; S.next = on; for (const j of [ci - 1, ci + 1]) { if (j < 0 || j >= cs.list.length) continue; let I = cs.ins && cs.ins[j];
    if (!I) { if (d > 4) continue; (cs.late = cs.late || {})[j] = cs.sk; if (!(I = carAhead(cs, j, tr))) continue; } else if (I.pre && !(I = carAhead(cs, j, tr))) continue; if (!on) { if (I.g.parent === IN_.G) IN_.G.remove(I.g); continue; }
    if (I.g.parent !== IN_.G) { IN_.G.add(I.g); stmN = 0; } const H = cs.list[j].holder; H.updateMatrixWorld(true); linkStep(cs, Math.min(ci, j), DRDT); I.g.matrixAutoUpdate = false; relM(cs, ci, j, I.g.matrix).premultiply(FTM); const p = _fl.copy(S.p).applyMatrix4(relM(cs, ci, j, _fm).invert()); seatLod(I, p.x); shutEnd(I, ci, j, cs.list.length); sidePanels(I, cs.list[j]); for (const D of I.gd) gdStep(I, j, D, p, DRDT); } }
const _fm = new THREE.Matrix4(), _fl = new THREE.Vector3(), KEYP = new THREE.Vector3(.2, 1, -1.5);
const FTM = new THREE.Matrix4(), FTQ = new THREE.Quaternion(), FTE = new THREE.Euler();
// one frame on the platform: you move, the camera is your eyes, and the inside of the open car beside you is made ready. The near scene (your body, that car) is laid out round FT.T
function footFrame(dt, day) { const K = IN_.keys, f = (K.has('w') || K.has('arrowup') ? 1 : 0) - (K.has('s') || K.has('arrowdown') ? 1 : 0) - IN_.joy[1], st = (K.has('d') ? 1 : 0) - (K.has('a') ? 1 : 0) + IN_.joy[0]; FT.yaw += ((K.has('arrowleft') ? 1 : 0) - (K.has('arrowright') ? 1 : 0)) * dt * 1.8 * (SETV().sens || 100) / 100;
  if (IN_.look) { const L = IN_.look; if (ptrs.size || Math.hypot(f, st) > .08 || performance.now() - L.t > 1600) IN_.look = null; else { const k = ez(dt, 7); FT.yaw += Math.atan2(Math.sin(L.yaw - FT.yaw), Math.cos(L.yaw - FT.yaw)) * k; FT.pitch += (L.pitch - FT.pitch) * k; } }
  downStep(dt); FT.down = lowNow(); FT.move(dt, f, st, !DOWN.on && (K.has('shift') || IN_.run)); const q = FT.boarded(); if (q) FT.go = { in: q };
  FT.eye(camera.position); FTQ.setFromAxisAngle(_g1.set(0, 1, 0), -Math.PI / 2 + FT.yaw).multiply(_jq.setFromEuler(FTE.set(FT.pitch, 0, 0))); camera.quaternion.copy(FTQ); cabCam.position.copy(camera.position).sub(FT.T); cabCam.quaternion.copy(FTQ); tgt.copy(camera.position);
  if (!IN_.G) { IN_.G = new THREE.Group(); cabScene.add(IN_.G); } CAB.G.visible = false; const v = FT.pick(); let show = false;
  if (v) { const { cs, ci } = v, tr = cs.tr, H = cs.list[ci].holder.matrixWorld, th = yawOf(H); if (!FT.S || FT.S.cs !== cs || FT.S.ci !== ci) { if (!(cs.ins && cs.ins[ci]) && FT.doors.some(d => d.cs === cs && d.o > .02)) (cs.late = cs.late || {})[ci] = cs.sk; const I0 = carAhead(cs, ci, tr); /* made a few ms a frame; till it is there the plain inside of the far-away trains shows */ if (I0) { FT.S = { tr, cs, ci, I: I0, p: new THREE.Vector3(), seat: null }; FT.car = { cs, ci }; IN_.G.children.slice().forEach(c => IN_.G.remove(c)); IN_.G.add(FT.S.I.g); } else FT.S = null; }
    show = !cs.crId && !!FT.S; FT.wins = paneOf(cs, ci); FT.tail = cs.list[ci].tail; if (show) { const S = FT.S, I = S.I; FT.M = FTM.copy(H); FTM.elements[12] -= FT.T.x; FTM.elements[13] -= FT.T.y; FTM.elements[14] -= FT.T.z; I.g.matrixAutoUpdate = false; I.g.matrix.copy(FTM); RCAR.value[0].copy(FTM); S.p.copy(camera.position).applyMatrix4(v.inv); S.yaw = FT.yaw - th; S.pitch = FT.pitch; seatLod(I, S.p.x, Math.max(0, Math.abs(S.p.z) - 1.2)); sidePanels(I, cs.list[ci]); shutEnd(I, ci, ci, cs.list.length); for (const D of I.gd) gdStep(I, ci, D, S.p, dt); if (I.pl) doorLights(I); ledText(tr, SK.posOf(tr) || {}); nextCars(S); CAB.key.position.copy(KEYP).applyAxisAngle(camera.up, th); /* the lamps shine the same way through the car as when you are in it */ ridersFrame(tr, cs, S, dt, SK.posOf(tr) || {}); } }
  else { FT.S = FT.car = null; }
  if (!show) { FT.car = null; if (ICR) ICR.g.visible = false; } else FT.car = { cs: FT.S.cs, ci: FT.S.ci }; IN_.G.visible = show;
  const Me_ = meGet(), li = .25 + .75 * day; if (Me_) { Me_.P.G.visible = Me_.ready; Me_.update({ eye: cabCam.position, yaw: FT.yaw - Math.PI / 2, pitch: FT.pitch, floor: FT.y - FT.T.y, act: 'stand', seatYaw: 0, move: [FT.vx, FT.vz], ph: FT.ph / 5.5, hands: null, ...footPose(dt) }, dt); }
  CAB.amb.intensity = 1.3 + .25 * li; CAB.key.intensity = .35 + .55 * li; CAB.amb.groundColor.setHex(0xddd8ce); CAB.lamp.intensity = 0; { const I = show && FT.S.I; litFrame(I && I.lit ? [{ I, M: FTM }] : [], FTM, FT.S ? FT.S.p : FT, dt, 1, 1 - day, true); }
  glassPane(show && FT.wins, day); onlyThrough(show);
  if (FT.left) { const p = SK.posOf(FT.left); if (!p || !p.stop) { if (p && !p.dead) inMsg(`${FT.left.kana} ${FT.left.no}號 開走了`); FT.left = null; } }
  { const r = FT.rp; if (!r || Math.hypot(r[0] - FT.x, r[1] - FT.z) > .8) { FT.rp = [FT.x, FT.z]; FT.roof = !!HDN || [...DRESSES].some(f => f.g.parent && f.under(FT.x, FT.z)) || ROOFS.some(f => f.s === FT.name && inPolyLL(FT.la, FT.lo, f.r)); } }
  { const I = FT.low(), a = I && I.below && I.at(FT.x, FT.z), q = a && I.area(a.u, a.w), s = !a ? '月台' : !q || FT.y > HI_Y(I) + .3 ? '樓梯' : q[4] === 4 ? '廁所' : q[4] && I.inside(q) ? '剪票口內' : '剪票口外大廳'; if (s !== FT.sub) { FT.sub = s; hud.querySelector('.sr').textContent = s; } }
  const nd = FT.nearDoor(8), key = !!nd + '|' + FT.others() + footWc(dt) + footSeat(); if (key !== IN_.ndk) { IN_.ndk = key; updInsideUI(); } if (performance.now() > Math.max(IN_.hintT, IN_.msg ? IN_.msg.until : 0) && !hud.querySelector('.ih').hidden) { IN_.msg = null; updInsideUI(); } footWant(); }
// ---------- the toilets of a station (stwc.js): the door, tap, bowl or urinal in reach, what the buttons do with it, and how your own body stands there ----------
const FSE = { n: null, act: null }; // the seat in reach on foot (waiting rooms of station.js) and the one you sit on
function footSeats(r, f) { const I = FT.low(); if (I) { if (I.eachSeat) I.eachSeat(FT.x, FT.z, r, (s, c, d, o) => f(s, c, d, o, null, I)); return; } for (const q of FT.around().fit) if (q.eachSeat) q.eachSeat(FT.x, FT.y, FT.z, r, (s, c, d, o, R) => f(s, c, d, o, R, q)); }
function footSeat() { if (FSE.act && !FT.pose) { if (FSE.act.s && FSE.act.s.by === FSE) FSE.act.s.by = null; FSE.act = null; } let b = null; if (FT.on && !FT.pose) { let bd = 1e9; const cx = Math.cos(FT.yaw), cz = -Math.sin(FT.yaw); footSeats(1.25, (s, c, d, o, R, q) => { if (s.by || !q.inWait(R, FT.x, FT.z)) return; const x = c[0] - FT.x, z = c[2] - FT.z, l = Math.hypot(x, z), k = (x * cx + z * cz) / l; if (k < .2) return; const v = l * (1.6 - k); if (v < bd) { bd = v; b = { s, c, d, o }; } }); } FSE.n = b; return '|' + (FSE.act ? 'up' : b ? 'sit' : ''); }
function sitDown(n) { const y = Math.atan2(n.c[2] - n.d[2], n.d[0] - n.c[0]); DOWN.on = false; FT.hold({ x: n.c[0], z: n.c[2], h: 1.19 + (n.s.h || .43) - .43, out: [n.o[0], n.o[2]] }); FT.yaw = y; FT.pitch = -.04; if (FSE.act && FSE.act.s && FSE.act.s.by === FSE) FSE.act.s.by = null; if (n.s.by === null) n.s.by = FSE; FSE.act = { y, s: n.s }; FSE.n = null; updInsideUI(); }
const FWC = { n: null, w: null, I: null, act: null, k: 0 };
function footWc(dt) { const I = FT.on && FT.low(); let n = null; if (I && I.wc && I.wc.length && I.below) { const a = I.at(FT.x, FT.z), b = a && I.at(FT.x + Math.cos(FT.yaw), FT.z - Math.sin(FT.yaw)); if (a && b) for (const w of I.wc) { const [x, z] = w.P.F.in(a.u, a.w); if (Math.abs(x) > w.P.L / 2 + 1 || z < -.5 || z > w.P.D + 1) continue; const l = Math.hypot(b.u - a.u, b.w - a.w) || 1; n = w.near(a.u, a.w, (b.u - a.u) / l, (b.w - a.w) / l); FWC.w = w; FWC.I = I; n.at = [a.u, a.w]; } }
  FWC.n = n; if (FWC.act && !FT.pose) { const A = FWC.act; FWC.act = null; if (FWC.w) FWC.w.pose = null; if (A.k === 'wash') A.t.hold = 0; if (A.k === 'loo') { if (A.s.jet) wcJ(A.s, null); } } if (FWC.act && FWC.act.k === 'wash' && FWC.act.t.hold < performance.now()) FT.rise();
  if (!n) return ''; const s = n.door; return '|' + [s ? s.id + '.' + s.to + s.lock + (s.o < .03) : '', !!n.shut, !!n.room, n.tap && n.tap.id, n.ur && n.ur.id, FWC.act && FWC.act.k].join(); }
const wcW = (f, a, b) => { const [u, w] = f.at(a, b), I = FWC.I, p = I.D.g.position, v = I.v(u, w, -I.H); return [v[0] * I.D.g.scale.x + p.x, v[1] + p.y, v[2] + p.z]; }, wcYaw = (f, s) => { const A = wcW(f, 0, 0), B = wcW(f, 0, s); return Math.atan2(A[2] - B[2], B[0] - A[0]); };
function wcDoor(a) { const n = FWC.n; if (!n || !n.door || FT.pose) return; const s = n.door; if (a === 'open' && s.slide) wcSound('btn'); const r = FWC.w.press(s, a); if (r === 'knock') { wcSound('knock'); inMsg('使用中（裡面有人上鎖）'); } else if (r) wcSound(r); if (a === 'lock' && !r) inMsg('先把門關上再上鎖'); updInsideUI(); }
function wcJ(s, kind) { FWC.w.jet(s, kind, performance.now()); if (kind && !s.snd) s.snd = wcSound('jet'); if (!kind && s.snd) { s.snd.stop(); s.snd = null; } }
function footWcAct(a) { const n = FWC.n, w = FWC.w, now = performance.now(), A = FWC.act; DOWN.on = false;
  if (a === 'wash') { if (!n.tap) return; const t = n.tap; if (t.hold > now + 800) { t.hold = 0; FT.rise(); updInsideUI(); return; } w.wash(t, now); const p = wcW(t.f, 0, .74); FT.hold({ x: p[0], z: p[2], h: 1.5 }); const y = wcYaw(t.f, -1); IN_.look = { yaw: y, pitch: -.72, t: now }; FWC.act = { k: 'wash', t, y }; w.pose = FWC.act; }
  else if (a === 'loo') { if (A && A.k !== 'wash') { FT.rise(); if (A.k === 'ur') { if (w.flush(A.q, 'ur')) wcSound('uflush'); A.q.done = true; } } else if (n.room) { const s = n.room, p = wcW(s.f, s.seat[0], s.seat[1] + .10), y = wcYaw(s.f, 1), o = wcW(s.f, ...s.out); FT.hold({ x: p[0], z: p[2], h: 1.17, out: [o[0], o[2]] }); FT.yaw = y; FT.pitch = -.1; FWC.act = { k: 'loo', s, y }; w.pose = FWC.act; } else if (n.ur) { const q = n.ur, p = wcW(q.f, 0, .68), y = wcYaw(q.f, -1), o = wcW(q.f, 0, 1.05); FT.hold({ x: p[0], z: p[2], h: 1.6, out: [o[0], o[2]] }); FT.yaw = y; FT.pitch = -.12; FWC.act = { k: 'ur', q, y }; w.pose = FWC.act; } }
  else if (a === 'flush' && n.room) { if (n.room.jet) wcJ(n.room, null); if (w.flush(n.room, 'wc')) wcSound('flush'); }
  else if (n.room && /oshiri|bidet|stop/.test(a)) { const s = n.room, k = a === 'stop' || s.jet === a ? null : a, had = s.jet; wcJ(s, k); if (k) inMsg(k === 'oshiri' ? 'おしり洗淨中（按「止」停止）' : 'ビデ洗淨中（按「止」停止）'); else if (had) inMsg('已停止'); }
  updInsideUI(); }
function wcHud(q) { const n = FWC.n, s = n.door, A = FWC.act; if (s) { q('.sit').hidden = !!A; q('.sit').textContent = n.shut ? '使用中' : s.to ? '關門' : '開門'; if (n.room && !A) { q('.lk').hidden = !!s.to || s.o > .03; q('.lk').textContent = s.lock ? '開鎖' : '上鎖'; } }
  const P = q('.wcp'); let any = false; for (const b of P.querySelectorAll('button')) { const a = b.dataset.a, on = a === 'wash' ? !!n.tap && (!A || A.k === 'wash') : a === 'loo' ? !!(n.room || n.ur || A) && !(A && A.k === 'wash') : a === 'flush' ? !!n.room : a !== 'sos' && !!n.room; b.hidden = !on; any = any || on; if (a === 'loo' && on) b.textContent = A ? (A.k === 'ur' ? '離開小便斗' : '起身') : n.room ? '坐下' : '站到小便斗前'; } P.hidden = !any; }
// what your body does there: sitting on the bowl, standing at the urinal, hands under the tap
function footPose(dt) { const A = FWC.act, w = A && A.k === 'wash' && FT.pose; FWC.k = Math.max(0, Math.min(1, FWC.k + (w ? dt / .45 : -dt / .4))); if (w) FWC.at = wcW(A.t.f, 0, .245); const o = FWC.k > 0 && FWC.at ? { wash: { at: new THREE.Vector3(FWC.at[0] - FT.T.x, FT.y - FT.T.y + .875, FWC.at[2] - FT.T.z), k: FWC.k }, act: 'wash' } : {}; if (A && A.k !== 'wash' && FT.pose) { o.act = A.k === 'loo' ? 'loo' : 'urinal'; o.seatYaw = A.y - Math.PI / 2; } if (FSE.act && FT.pose) { o.act = 'sit'; o.seatYaw = FSE.act.y - Math.PI / 2; } return o; }
function footMirror() { const n = FWC.n; let b = null, bd = 2.6; if (FT.on && n && FWC.w) for (const t of FWC.w.P.mirs) { const [x, z] = t.f.in(...n.at), c0 = Math.max(-t.h, Math.min(t.h, x)), l = Math.hypot(x - c0, z); if (z < .1 || l > bd) continue; const v = wcW(t.f, c0, 0), c = Math.cos(FT.yaw) * (v[0] - FT.x) - Math.sin(FT.yaw) * (v[2] - FT.z); if (c / l < .25) continue; bd = l; b = t; }
  if (!b) { if (mirrorOn && !cabOn) mirrorOn = mirrorPass(renderer, scene, camera, null); return; } mirrorOn = true; camera.updateMatrixWorld(); mirrorPass(renderer, scene, camera, b.mir, { key: 'st' + Math.floor(performance.now() / 66), px: QL().mir || 512, lit: 1, over: { scene: cabScene, T: FT.T, type: MB.ok ? MB.rt.texture.type : null } }); }
function footHud() { const on = FT.on, q = c => hud.querySelector(c), nd = on && FT.nearDoor(8), msg = IN_.msg && performance.now() < IN_.msg.until, tc = IN_.touch || matchMedia('(pointer:coarse)').matches; q('.lk').hidden = q('.wcp').hidden = q('.ask').hidden = true; hud.classList.remove('asks'); q('.sit').hidden = !nd; q('.sit').textContent = '上車'; if (on && FWC.n) wcHud(q); if (on && (FSE.act || FSE.n)) { q('.sit').hidden = false; q('.sit').textContent = FSE.act ? '起身' : '坐下'; } q('.joy').hidden = !on || !tc;
  const h = q('.ih'); h.hidden = !on || !msg && performance.now() > IN_.hintT; h.textContent = msg ? IN_.msg.t : tc ? '搖桿走動，推到底是快走・拖曳轉頭・車門開著就能走進去，或按「上車」' : 'WASD／方向鍵走動・Shift 快走・X 蹲下・滑鼠轉頭・車門開著就能走進去，或按空白鍵上車'; }
// the next train that stops here (not the ones standing here now): [train, minutes of its departure, arrival in seconds from now]
function footNext() { const now = performance.now(); if (now - FT.nxT < 1000) return FT.nx; FT.nxT = now; let b = null; const sim = SK.simSec(); for (const tr of SK.TRAINS()) { const x = tr.st.find(x => x[0] === FT.name); if (!x || x[2] == null) continue; const w = m => { let d = m * 60 - sim; if (d < -43200) d += 86400; return d; }, a = w(x[1] ?? x[2] - 1), d = w(x[2]); if (a > 0 && d > 0 && (!b || d < b[2])) b = [tr, x[2], d, a]; } return FT.nx = b; }
const hmm3 = m => { m = (m + 1440) % 1440; return String(Math.floor(m / 60)).padStart(2, '0') + ':' + String(Math.floor(m) % 60).padStart(2, '0'); };
function footLine() { const g = FT.on && FT.doors.find(d => d.o > 0 && !d.no), n = footNext(), D = window.SKDRV, me = D && D.player() && D.player().hold; if (me) return '你開的車在等你'; if (g) return `${g.cs.tr.kana} ${g.cs.tr.no}號 停車中｜往 ${g.cs.tr.to}`; return n ? `下一班 ${n[0].kana} ${n[0].no}號 ${hmm3(n[1])}｜往 ${n[0].to}` : '今天沒有下一班車了'; }
// 「等下一班」: the clock goes on to shortly before the next train comes in; if it stops at another platform you are taken there
function footWait() { const n = footNext(); if (!n) { inMsg('今天沒有下一班車了'); return; } if (n[3] > 32) { SK.step(n[3] - 25); for (const A of TRK.values()) A.forEach((q, i) => { const p = q && SK.posOf(q.tr); if (q && !(p && p.stop)) A[i] = null; }); /* the trains that left in the time jumped over no longer keep their track */ if (SK.rate() !== 1) SK.setRate(1); cutFade(); } FT.want = { tr: n[0], t: performance.now() + 350 }; updTB(); inMsg(`${n[0].kana} ${n[0].no}號 快進站了`); }
// where a train will stand at this station: the middle of the train and the way out to each side with a platform
function footStand(tr) { if (!tr.path) SK.build(tr); const e = tr.path.ev.find(e => tr.st[e.i][0] === FT.name); if (!e) return []; for (const d of [0, .05, -.05, .1, -.1]) { const L = footBeside(tr, e.km + d); if (L.length) return L; } return []; } // beside the middle of the train; where two lines meet in the station (Morioka, Hakata) or the platform ends early, beside another car
function footBeside(tr, km) { const m = pathMap(tr, km), a = pathMap(tr, km + .02), b = pathMap(tr, km - .02), A = toW(a.la, a.lon), B = toW(b.la, b.lon), w = toW(m.la, m.lon), hx = A[0] - B[0], hz = A[1] - B[1], l = Math.hypot(hx, hz) || 1, lat = m.k ? lateral(m.k, m.lkm, !(a.lkm >= b.lkm), stopsOf(tr), tr) : 2.3, x = w[0] + hz / l * lat, z = w[1] - hx / l * lat, y = (m.k ? trackZ(m.k, m.lkm).z : 0) + 1.59, L = [];
  for (const s of [1, -1]) { const nx = -hz / l * s, nz = hx / l * s; const f = FT.floor(x + nx * 3.2, z + nz * 3.2, y); if (f != null && Math.abs(f - y) < 1.2) L.push({ x: x + nx * 3.6, z: z + nz * 3.6, y: f, yaw: Math.atan2(nz, -nx) }); } return L; }
function footGo(q, msg) { const s = FT.spot(q.x, q.z, q.y); if (!s) return false; cutFade(); FT.y = q.y; FT.obs = null; FT.place(s[0], s[1], q.y); FT.eyeY = q.y + 1.6; if (q.yaw != null) { FT.yaw = q.yaw; FT.pitch = -.05; } FT.S = FT.car = FT.auto = null; if (msg) inMsg(msg); return true; }
function footWant() { const w = FT.want; if (!w || performance.now() < w.t) return; FT.want = null; const L = footStand(w.tr); if (!L.length) return; const me = FT.polyAt(FT.x, FT.z); if (L.some(q => FT.polyAt(q.x, q.z) === me)) return; footGo(L[0], `${w.tr.kana} ${w.tr.no}號 停在另一個月台，已經帶你過去`); }
// 「換月台」: to the platform where a train stands with its doors open, else the next one in turn
function footOther() { const P = FT.polys(), me = FT.polyAt(FT.x, FT.z); for (const cs of consists.values()) { if (!cs.doorsOut || !cs.sides || !cs.tr || cs.tr === FT.left) continue; const p = SK.posOf(cs.tr); if (!p || p.last || p.stop !== FT.name) continue; const q = footStand(cs.tr).find(q => { const i = FT.polyAt(q.x, q.z); return i >= 0 && i !== me; }); if (q && footGo(q)) return; }
  for (let k = 1; k < P.length; k++) { const f = P[(me + k) % P.length], [x, z] = toW(...f.c), y = FT.floor(x, z, FT.y); if (footGo({ x, z, y: y ?? FT.y })) return; } }
function footTap(cx, cy, dry) { const r = cv3.getBoundingClientRect(), rc = new THREE.Raycaster(); rc.setFromCamera(new THREE.Vector2((cx - r.left) / r.width * 2 - 1, -(cy - r.top) / r.height * 2 + 1), camera); let b = null, bd = 14; for (const q of FT.doors) { if (q.o < DOPEN || q.no) continue; const k = rc.ray.clone().applyMatrix4(q.inv), h = k.intersectBox(new THREE.Box3(new THREE.Vector3(q.x - q.w / 2, IFY, q.s * q.a - .12), new THREE.Vector3(q.x + q.w / 2, IFY + 1.95, q.s * q.a + .12)), new THREE.Vector3()); if (h) { const d = h.distanceTo(k.origin); if (d < bd) { bd = d; b = q; } } }
  let s = null, bs = 1e9; footSeats(5, (a, c, d, o, R, q) => { if (a.by || !q.inWait(R, FT.x, FT.z)) return; const h = rc.ray.intersectBox(new THREE.Box3(new THREE.Vector3(c[0] - .27, c[1] + .1, c[2] - .27), new THREE.Vector3(c[0] + .27, c[1] + .86, c[2] + .27)), new THREE.Vector3()); if (h) { const p = new THREE.Vector3(c[0], c[1] + (a.h || .43) + .06, c[2]), l = rc.ray.distanceToPoint(p) + .02 * p.distanceTo(rc.ray.origin); if (h.distanceTo(rc.ray.origin) < bd && l < bs) { bs = l; s = { s: a, c, d, o }; } } }); // the seat you tap is the one you get
  if ((b || s) && dry) return true; if (s) sitDown(s); else if (b) FT.board(b); }
// 視角 on the platform: your own eyes, from the air, the whole station, and back
function footCam() { if (FT.on) { FT.on = false; FT.S = FT.car = null; camState.si = 0; } else if ((camState.si | 0) === 0) camState.si = 1; else { FT.on = true; camState.si = 0; } if (FT.on) camState.mode = 5; else { camState.mode = 0; [camState.yaw, camState.pitch, camState.dist] = [[2.2, .55, 260], [2.6, .9, 1100]][camState.si]; tgtInit = false; ZM.d0 = camState.dist; ZM.L.out.z = 1; } camState.px = camState.pz = 0; IN_.keys.clear(); footUI(); }
// a station opened from the map: once the flight down has ended you stand in it. Where its inside is made (halls.js) that is the hall outside the ticket gates,
// elsewhere the platform the next train leaves from. The view from the air stays one tap away (視角)
let WALKIN = null;
// the light of the places in real.js: how bright the sky, the platform's tubes and the shop's lamps are now, and the sunshine
function realLight(day, nt, ovc, hor, sa) { RU.zoom = zmOf().c; camera.getWorldDirection(RU.look); { const q = Math.tan(camera.fov * Math.PI / 360); RU.cone = Math.atan(q * Math.hypot(1, camera.aspect)); } const g = (hor.r + hor.g + hor.b) / 3, k = 3.1; RU.uSky.value.set(lerp(hor.r, g, .62), lerp(hor.g, g, .62), lerp(hor.b, g, .62)).multiplyScalar(k); RU.uLamp.value.set(1, .985, .94).multiplyScalar(1.35 + .25 * nt); RU.uShop.value.set(1, .885, .72).multiplyScalar(.95); RU.uSunW.value.copy(WXU.uSunD.value); RU.uSunC.value.set(sun.color.r, sun.color.g, sun.color.b).multiplyScalar(sa > 1 ? 2.6 * Math.min(1, (sa - 1) / 6) * (1 - ovc) : 0); }
const hallPeople = I => { const F = I.crowd(SK.simSec() / 3600 % 24, hallWho, hallStaff); F.work(30); return F.ready; }; // the people are at their places before you come in
function walkIn() { const q = WALKIN; if (!q || anim) return; if (!followSt || FT.here || followSt.p.stop !== q.nm) { WALKIN = null; return; } const now = performance.now(); q.t = q.t || now; const L = [...DRESSES].filter(f => f.pf.s === q.nm && f.g.parent); let D = L.find(f => f.inn) || L[0]; const I = D && D.inn; if ((!D || !D.ready || D.g.children.some(m => m.userData.gq)) && now - q.t < (DRYON ? 1e9 : 20000) || I && renderer.capabilities.isWebGL2 && now - q.t < (DRYON ? 20000 : 12000) && !(I.ready && hallPeople(I)) || camState.px || camState.pz) { if (camState.px || camState.pz) WALKIN = null; return; } WALKIN = null; const st = followSt;
  FT.clear(); FT.on = FT.here = true; FT.name = q.nm; let ok = false; FT.nxT = -1e9;
  if (I && I.ready && I.T.start) { const p = D.g.position, S = D.g.scale.x, [u, w, u1, w1] = I.T.start, a = I.v(u, w, -I.H), b = I.v(u1, w1, -I.H); FT.y = a[1] + p.y; FT.place(a[0] * S + p.x, a[2] + p.z, FT.y); FT.eyeY = FT.y + 1.6; FT.yaw = Math.atan2(a[2] - b[2], (b[0] - a[0]) * S); FT.pitch = 0; ok = true; if (!DRYON) cutFade(); }
  if (!ok) { const n = footNext(), L = []; if (n) L.push(n[0]); for (const cs of consists.values()) if (cs.tr && cs.tr.st.some(x => x[0] === q.nm) && (SK.posOf(cs.tr) || {}).stop === q.nm) L.push(cs.tr); for (const t of SK.TRAINS()) { if (L.length > 6) break; if (t.st.some(x => x[0] === q.nm)) L.push(t); } for (const t of L) { const S = footStand(t)[0]; if (S) { FT.y = S.y; if (footGo(S)) { ok = true; break; } } } }
  if (ok && D) { D = L.reduce((b, f) => Math.abs(f.find((FT.x - f.g.position.x) / f.g.scale.x, FT.z - f.g.position.z).w) < Math.abs(b.find((FT.x - b.g.position.x) / b.g.scale.x, FT.z - b.g.position.z).w) ? f : b); const p = D.g.position, S = D.g.scale.x, a = D.find((FT.x - p.x) / S, FT.z - p.z), I0 = D.pf.isl.reduce((b, i) => Math.abs(i.c - a.w) < Math.abs(b.c - a.w) ? i : b), d = a.u > ((D.lo ?? -200) + (D.hi ?? 200)) / 2 ? -1 : 1; // on the platform's middle, looking along it, with the train on one side
    for (const k of [.15, .4, .7, 1]) { const w = I0.c + (a.w - I0.c) * k, [x, z, nx, nz] = D.at(a.u), [x1, z1] = D.at(a.u + d * 10), q = FT.spot((x + nx * w) * S + p.x, z + nz * w + p.z, FT.y, .4); if (!q) continue; FT.place(q[0], q[1], FT.y); const t = [(x1 - x) * S, z1 - z], n = Math.hypot(...t), e = Math.sign(a.w - I0.c) * .16; FT.yaw = Math.atan2(-(t[1] / n + nz * e), t[0] / n + nx * e); FT.pitch = -.03; break; } }
  if (!ok && D) { const I0 = D.pf.isl[0], u = (Math.max(D.lo ?? -200, -200) + Math.min(D.hi ?? 200, 200)) / 2, p = D.g.position, [x, z, nx, nz] = D.at(u), y = I0.top + p.y; FT.y = y; ok = footGo({ x: (x + nx * I0.c) * D.g.scale.x + p.x, z: z + nz * I0.c + p.z, y }); }
  if (!ok) { FT.clear(); followSt = st; return; } // nowhere to stand: the view from the air stays
  followSt = { ...st, p: { ll: [FT.la, FT.lo], km: 0, kmh: 0, stop: q.nm } }; camState.px = camState.pz = camState.si = camState.car = 0; camState.mode = 5; ZM.d0 = 0; tgtInit = false; IN_.st = null; IN_.look = null; IN_.hintT = now + 9000; footUI(); }
// back to the train you were driving, straight to its cab
function footCab(m) { const D = window.SKDRV, c = D && D.player(); if (!c) return; const tr = c.tr; c.hold = false; FT.clear(); RCAR.value[0].identity(); followSt = null; followTr = tr; tgtInit = false; camState.car = 0; trainNames(tr); setMode(m); drvUI(); updCarUI(); }

// ---------- sound: synthesized in the browser. Running sound (motor, wheels, wind, tunnels, passing trains) is in sound.js; chimes and switches are here ----------
const SND = { on: false, ctx: null };
try { SND.on = localStorage.getItem('si_snd') === '1'; } catch (e) { }
// each visitor's own settings (settings.js): look direction, look speed, walk speed, sound volume
const SETV = () => window.SISET || {}, lookX = () => (SETV().invX ? -1 : 1) * (SETV().sens || 100) / 100 * zmLook(), lookY = () => (SETV().invY ? -1 : 1) * (SETV().sens || 100) / 100 * zmLook(), walkK = () => (SETV().walk || 100) / 100, sfxGain = () => .8 * (SETV().sfxVol ?? 100) / 100;
function sndToggle(on) { SND.on = on; if (on) { sndInit(); SND.ctx.resume(); } else if (SND.ctx) SND.ctx.suspend(); const b = hud && hud.querySelector('.snd'); setIco(b, on ? 'snd' : 'mute'); }
(window.SISET_HOOKS = window.SISET_HOOKS || []).push(() => { let on = SND.on; try { on = localStorage.getItem('si_snd') === '1'; } catch (e) { } if (on !== SND.on) { if (!el || !el.classList.contains('on')) { SND.on = on; const b = hud && hud.querySelector('.snd'); setIco(b, on ? 'snd' : 'mute'); } else sndToggle(on); } if (SND.out) SND.out.gain.value = sfxGain(); });
function noiseBuf(ctx, brown) { const n = ctx.sampleRate * 2, b = ctx.createBuffer(1, n, ctx.sampleRate), d = b.getChannelData(0); let l = 0; for (let i = 0; i < n; i++) { const w = Math.random() * 2 - 1; if (brown) { l = (l + .02 * w) / 1.02; d[i] = l * 3.5; } else d[i] = w; } return b; }
function sndInit() { if (SND.ctx) return; const C = SND.ctx = new (window.AudioContext || window.webkitAudioContext)(), out = C.createGain(); out.gain.value = sfxGain(); out.connect(C.destination); SND.out = out; if (window.SISOUND) SND.eng = SISOUND.create(C, out); } // running sound: sound.js
function tone(freqs, dur, type = 'sine', vol = .12, gap = 0) { if (!SND.on || !SND.ctx) return; const C = SND.ctx; let t0 = C.currentTime + .02;
  for (const f of freqs) { const o = C.createOscillator(), g = C.createGain(); o.type = type; o.frequency.value = f; g.gain.setValueAtTime(0, t0); g.gain.linearRampToValueAtTime(vol, t0 + .02); g.gain.exponentialRampToValueAtTime(.0005, t0 + dur); o.connect(g).connect(SND.out); o.start(t0); o.stop(t0 + dur + .05); t0 += gap || dur * .8; } }
const SST = { door: 0, dep: '', pd: 0, pt: 0, ptr: null }, SV = new THREE.Vector3();
const carDist = c => { let d = 1e9; if (c.list) for (const x of c.list) d = Math.min(d, camera.position.distanceTo(x.holder.position)); if (d === 1e9 && c.head) d = camera.position.distanceTo(SV.set(...c.head)); return d; }; // camera to the nearest car of a train
function sndFrame(cs, p, near, raining) { if (!SND.on || !SND.ctx) return; const kmh = p ? Math.abs(p.kmh || 0) : 0, inn = camState.mode >= 3 && !followSt, now = performance.now();
  if (SND.eng) { let pass = 0, best = null, bd = 0; if (camera) for (const r of near) { const c2 = consists.get(r.tr); if (!c2 || c2 === cs || !c2.head || !c2.grp.visible || !(r.p.kmh > 30) || (cs && SK.mateOf && SK.mateOf(r.tr) === followTr)) continue; const d = carDist(c2), q = r.p.kmh / 300 * Math.exp(-Math.max(0, d - 8) / 60); if (q > pass) { pass = q; best = r; bd = d; } }
    const sec = (now - SST.pt) / 1000, rate = best && best.tr === SST.ptr && sec > 0 && sec < .5 ? (bd - SST.pd) / sec : 0; SST.pt = now; SST.pd = bd; SST.ptr = best && best.tr; // how fast the other train closes in: its pitch
    const cars = cs && cs.list, me = !cars || !inn ? null : camState.mode === 5 && IN_.st ? cars[IN_.st.ci] : camState.mode === 4 ? cars[cars.length - 1] : cars[0], DR = window.SKDRV, ctl = followTr && !followSt && DR && DR.get ? DR.get(followTr) : null;
    const inC = inn && CAB && CAB.kit && (camState.mode !== 5 ? CAB.ser === (cs && cs.key) : cabOnFoot && IN_.st && (c => c && c.in)(cabAt(IN_.st))), fan = inC ? cabE(cabSt()).ac ? 1 : 0 : null; // the cab's own air conditioning
    SND.eng.frame({ fan, id: followTr, kmh, ser: followTr ? followTr.ser : '', view: !inn ? 'out' : camState.mode === 5 ? 'car' : 'cab', near: inn || !cs || !camera ? 1 : Math.max(.5, Math.min(.9, Math.pow(70 / Math.max(20, carDist(cs)), .4))), tun: !!(me ? me.tun : cs && cs.tun) && !followSt,
      km: p ? p.km : 0, raining: !!raining, atStop: !!(p && p.stop && kmh === 0), pass, passRel: best ? best.p.kmh + kmh : 0, passDop: 343 / (343 + Math.max(-150, Math.min(150, rate))), rate: SK.rate ? SK.rate() : 1, ctl: ctl && ctl.a != null ? ctl : null }); }
  // door chime when the doors start to open or close, and a short original melody 30 s before departure
  if (p && p.stop && p.sa != null) { const t = SK.simSec() - p.sa, D = (p.sd - p.sa + 86400) % 86400, ph = t < 4 ? 1 : t > D - 8 ? 2 : 0; if (ph && ph !== SST.door) tone(ph === 1 ? [880, 698] : [698, 880, 698], .5, 'sine', .1, .35); SST.door = ph;
    const key = p.stop + p.sd; if (D > 50 && t > D - 32 && t < D - 25 && SST.dep !== key) { SST.dep = key; tone([784, 988, 1175, 1568, 1175, 1318], .45, 'triangle', .07, .3); } } else SST.door = 0;
}
// ---------- crashes (collide.js decides who hit whom): cars bounce, flip and jackknife, with fire, smoke and a shake ----------
const CRX = { fx: [], seen: new Set(), shake: 0, warnT: 0, beepT: 0, hudId: 0 };
function crRnd(seed) { let s = Math.floor(seed) % 2147483647; if (s <= 0) s += 2147483646; return () => (s = s * 16807 % 2147483647) / 2147483647; }
const G9 = 9.8; // real gravity
// where every car ends up: the cars stay joined end to end and fold like a real pile-up. d counts cars from the impact, u runs from the
// impact back along the track, L[d] is how far sideways the joint behind car d ends up. The cars behind slide forward into the room the fold frees.
const crHalf = (C, tr) => (C.mates || []).includes(tr) ? [C.a, C.b].find(t => t && SK.mateOf && SK.mateOf(tr) === t) || C.a : tr; // the half of a coupled set that was hit
function crashPlan(cs, C, tr) { if (C.derail && C.a === tr) return derailPlan(cs, C);
  const mate = !C.derail && (C.mates || []).includes(tr), T = crHalf(C, tr), d0 = mate ? cars(T) : 0; // the other half of a coupled set folds on from where the first half ends
  const hit = C.a === T ? C.hitA : C.b === T ? C.hitB : 'front', R = crRnd(C.id * 7919 + (T.rogue ? 17 : 3)), S = Math.max(.5, Math.min(1.6, C.closing / 300)), end = (hit === 'front') !== !!cs.rv ? 1 : -1, K = Math.min(1, .55 + .4 * S), nT = d0 + cs.n, out = [];
  const ci = d => end > 0 ? d - d0 : cs.n - 1 - (d - d0), at = d => cs.list[Math.max(0, Math.min(cs.n - 1, ci(d)))], o = (cs.lat0 || 2.3) > 0 ? -1 : 1; // o: the side of the track away from the other track
  const c1 = d0 ? null : at(1), h1 = c1 && !c1.tun && cs.n > 2 ? c1.holder.position : null, drop = h1 ? h1.y - .34 - groundAt(...fromW(h1.x, h1.z)) : 0, hang = drop > 3.5 && S > .7; // on a viaduct the second car swings out over the edge
  const A = [3, -5.2, 3.1, -4, 2, -1.1], L = [], tilt = [], over = []; for (let d = 0; d < nT; d++) { const r = R(), r2 = R(), tn = d >= d0 && at(d).tun ? .22 : 1; L.push(o * (d < 6 ? A[d] : (d % 2 ? -1 : 1) * .55) * (.85 + .3 * r) * K * tn); tilt.push((d % 2 ? -1 : 1) * (.1 + .09 * r2) * K * (tn < 1 ? .5 : 1)); over.push(!d0 && S > .9 && tn === 1 && d === 3); }
  if (hang) { L[0] = o * 1.2; L[1] = -o * 1.5; }
  let u = -2.5 * Math.min(1, S), prev = 0; for (let d = 0; d < nT; d++) { const dl = prev - L[d], len = CL * (d ? 1 : .86), du = Math.sqrt(len * len - dl * dl), uc = u + du / 2, first = !d, q = { d, dz: (prev + L[d]) / 2, dx: end * (CL * (d + .5) - uc), ry: -end * Math.asin(dl / len), sx: first ? .86 : 1, roll: over[d] ? Math.sign(L[d]) * 1.45 : first ? tilt[d] * .8 : tilt[d], lift: over[d] ? 1.7 : 0, up: 0, tl: 0, vy: first ? 3 * S : d < 4 ? 1.6 * K : .5 * K, dl: d * .09, hard: d < 6 };
    if (first) { const tn = at(d).tun; q.up = (tn ? .4 : 1.9) * K; q.tl = end * (tn ? .05 : .2) * K; } // the impact car crumples and rides up over the other train
    if (hang && d === 1) { const ps = .62, pt = Math.min(.5, Math.asin(Math.min(.9, drop / 17.5))), e = 3.7 / Math.sin(ps), r = CL / 2 - e; // pivots on the edge of the deck, the far end down toward the ground
      q.dx = end * (CL * 1.5 - (u + CL - e * Math.cos(ps)) + r * Math.cos(ps) * Math.cos(pt)); q.dz = o * (3.7 + r * Math.sin(ps) * Math.cos(pt)); q.up = -r * Math.sin(pt); q.ry = -end * o * ps; q.tl = -end * pt; q.roll = o * .12; q.lift = 0; q.vy = 2.5; }
    u += du; prev = L[d]; if (d >= d0) out[ci(d)] = q; }
  return { hit, end, cars: out }; }
// a derailment on a curve: the train runs on, the lead car is thrown to the outside of the curve and rolls over, the cars behind fold in a zigzag
function derailPlan(cs, C) { const R = crRnd(C.id * 7919 + cs.n * 31), S = Math.max(.6, Math.min(1.6, C.kmh / C.lim - .3)), out = C.side > 0 ? 1 : -1, cars = [];
  for (let i = 0; i < cs.n; i++) { const A = Math.pow(.7, i) * S, sg = i === 0 ? out : (i % 2 ? -out : out) * (R() < .8 ? 1 : -1);
    cars.push({ vy: (i === 0 ? 3 : 1.8) * A + R() * A * .5, flip: 0, roll: i === 0 ? out * Math.min(Math.PI / 2, 1.3 * A) : sg * (.15 + .25 * R()) * A, ry: sg * (.2 + .25 * R()) * Math.min(1, A * 1.4), dz: sg * (i === 0 ? 5 + 3 * R() : 1.5 + 2.5 * R()) * A, dx: 6 * A, tl: (R() - .5) * .3 * A, lift: 1.7 }); } // lift: a car on its side rests on its flank, half its width up
  if (cs.rv) { cars.reverse(); for (const q of cars) for (const k of ['dx', 'dz', 'roll', 'tl']) q[k] = -q[k]; } // the rear end was leading
  return { hit: 'front', cars }; }
const csEach = (cs, f) => { for (const c of cs.list) c.holder.traverse(f); for (const l of cs.links || []) f(l); }; // every part of a train, whether or not it is in the scene by itself just now
const CRL = 3; // render layer for a wreck in a tunnel: drawn again over the hill, so outside views still show it
function crSet(cs, on) { if (cs.links) cs.links.forEach(l => { l.visible = !on; }); if (!on) { for (const c of cs.list) { c.holder.scale.set(1, 1, 1); if (c.caps) c.holder.remove(c.caps); c.caps = null; c.burnt = false; } csEach(cs, m => m.layers.disable(CRL)); for (const I of cs.ins || []) if (I && I.wr) { I.g.remove(I.wr); I.wr = null; } return; }
  cs.list.forEach((c, i) => { c.caps = crCaps(cs.key, i === 0 ? 1 : i === cs.n - 1 ? -1 : 0); c.holder.add(c.caps); }); }
// the end walls of the cars, seen once the train has come apart: a dark gangway opening in a grey wall
function crCaps(key, lead) { const g = GEO[key], [Wd, Hb] = DIM[key] || DIM.N700S; if (!g.capW) { const sh = tube(key, .97, .02), p = sh.attributes.position, P = [0, TOP - Hb / 2 * .9, 0], I = [], M = 44; for (let j = 0; j <= M; j++) P.push(0, p.getY(j), p.getZ(j)); for (let j = 0; j < M; j++) I.push(0, j + 1, j + 2); g.capW = new THREE.BufferGeometry(); g.capW.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.capW.setIndex(I); g.capW.computeVertexNormals(); g.capD = new THREE.PlaneGeometry(1.05, 2.05); g.capD.rotateY(Math.PI / 2); }
  const W = CRX.capM || (CRX.capM = new THREE.MeshStandardMaterial({ color: 0x8b9096, roughness: .9, side: THREE.DoubleSide })), D = CRX.capK || (CRX.capK = new THREE.MeshBasicMaterial({ color: 0x0b0c0e, side: THREE.DoubleSide })), G = new THREE.Group();
  for (const s of [1, -1]) { if (s === lead) continue; const w = new THREE.Mesh(g.capW, W), k = new THREE.Mesh(g.capD, D); w.position.x = s * ((CL - .5) / 2 + .03); k.position.set(s * ((CL - .5) / 2 + .06), 2.25, 0); G.add(w, k); } return G; }
function crashPose(cs, tr) { const C = window.SKCOL && SKCOL.crashOf(tr);
  if (!C) { if (cs.crId) { cs.crId = 0; cs.cr = null; crSet(cs, false); } return; }
  if (cs.crId !== C.id) { if (cs.crId) crSet(cs, false); cs.crId = C.id; cs.cr = crashPlan(cs, C, tr); crSet(cs, true); if (C.a === tr || C.b === tr) crashFx(C, cs, tr); crDust(C, cs, tr);
    if (!C.derail) cs.list.forEach((c, i) => { c.burnt = cs.cr.cars[i].d === 0; }); if (CRX.fx.some(f => f.C === C && f.tun)) csEach(cs, m => m.layers.enable(CRL)); }
  const tau = (performance.now() - C.t) / 1000;
  for (let i = 0; i < cs.n; i++) { const q = cs.cr.cars[i], h = cs.list[i].holder, tq = Math.max(0, tau - (q.dl || 0)), first = 2 * q.vy / G9; let y = 0, t = tq, v = q.vy;
    for (let b = 0; b < 4; b++) { const tf = 2 * v / G9; if (t < tf) { y = v * t - G9 * t * t / 2; break; } t -= tf; v *= .25; }
    const e = sstep(Math.min(1, tq / Math.max(q.d == null ? .35 : .8, first)));
    h.translateX(q.dx * e); h.translateZ(q.dz * e); h.position.y += y + (q.up || 0) * e + (q.lift ? q.lift * Math.abs(Math.sin(q.roll * e)) : 0); h.scale.x = 1 - (1 - (q.sx || 1)) * e; h.rotateY(q.ry * e); h.rotateZ(q.tl * e); h.rotateX(q.roll * e); h.updateMatrix(); } }
function crTex(k, draw) { CRX[k] = CRX[k] || (() => { const c = document.createElement('canvas'); c.width = c.height = 512; draw(c.getContext('2d')); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })(); return CRX[k]; }
// textures for a real-looking fire: soft blotchy smoke, a hot flame core, and tiny embers
const smokeTex = () => crTex('sm', g => { const R = crRnd(911); for (let k = 0; k < 26; k++) { const x = 256 + (R() - .5) * 220, y = 256 + (R() - .5) * 220, r = 70 + R() * 110, q = g.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, `rgba(255,255,255,${.16 + R() * .12})`); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 512, 512); }
  const m = g.createRadialGradient(256, 256, 120, 256, 256, 256); m.addColorStop(0, 'rgba(0,0,0,0)'); m.addColorStop(1, 'rgba(0,0,0,1)'); g.globalCompositeOperation = 'destination-out'; g.fillStyle = m; g.fillRect(0, 0, 512, 512); });
const fireTex = () => crTex('fi', g => { const R = crRnd(377); for (let k = 0; k < 18; k++) { const x = 256 + (R() - .5) * 150, y = 270 + (R() - .5) * 170, r = 60 + R() * 90, q = g.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, 'rgba(255,240,200,.55)'); q.addColorStop(.35, 'rgba(255,170,60,.35)'); q.addColorStop(1, 'rgba(255,80,10,0)'); g.fillStyle = q; g.fillRect(0, 0, 512, 512); }
  const m = g.createRadialGradient(256, 256, 110, 256, 256, 256); m.addColorStop(0, 'rgba(0,0,0,0)'); m.addColorStop(1, 'rgba(0,0,0,1)'); g.globalCompositeOperation = 'destination-out'; g.fillStyle = m; g.fillRect(0, 0, 512, 512); });
const emberTex = () => crTex('em', g => { const q = g.createRadialGradient(256, 256, 0, 256, 256, 256); q.addColorStop(0, 'rgba(255,250,220,1)'); q.addColorStop(.25, 'rgba(255,190,90,.8)'); q.addColorStop(1, 'rgba(255,90,0,0)'); g.fillStyle = q; g.fillRect(0, 0, 512, 512); });
function crSprite(tex, col, op, add) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, color: col, transparent: true, opacity: op, depthWrite: false, fog: !add, blending: add ? THREE.AdditiveBlending : THREE.NormalBlending })); s.material.rotation = Math.random() * 6.28; s.layers.enable(CRL); scene.add(s); return s; }
const FIRE_C = [new THREE.Color(1, .95, .8), new THREE.Color(1, .62, .22), new THREE.Color(.85, .22, .05), new THREE.Color(.2, .05, .02)];
function fireCol(c, u) { u = Math.max(0, Math.min(.999, u)) * 3; const i = Math.floor(u); return c.copy(FIRE_C[i]).lerp(FIRE_C[i + 1], u - i); }
function crashFx(C, cs, tr) { if (CRX.seen.has(C.id + '|' + cs.crId + '|' + (tr.rogue ? 'r' : 't'))) return; const first = !CRX.fx.some(f => f.C.id === C.id); CRX.seen.add(C.id + '|' + cs.crId + '|' + (tr.rogue ? 'r' : 't'));
  const front = (cs.cr.hit === 'front') !== !!cs.rv, h = cs.list[front ? 0 : cs.n - 1].holder; h.updateMatrixWorld(true); const w = new THREE.Vector3((front ? 1 : -1) * CL / 2, 2.5, 0).applyMatrix4(h.matrixWorld), ll = fromW(w.x, w.z);
  if (!first) return; // one fire per crash, started by whichever of the two trains is drawn first
  const R = crRnd(C.id * 104729), f = { C, ll, y: w.y, tun: cs.list.some(c => c.tun), t0: performance.now(), parts: [], fireT: 0, smokeT: 0 };
  if (C.derail) { // a derailment doesn't burn: a cloud of dust and ballast thrown up along the curve
    for (let i = 0; i < 16; i++) { const v = .42 + R() * .15; f.parts.push({ s: crSprite(smokeTex(), new THREE.Color(v, v * .9, v * .76), .8), o: [(R() - .5) * 10, 0, (R() - .5) * 10], v: [(R() - .5) * 18, 1.5 + R() * 4, (R() - .5) * 18], g: 0, drag: 1.4, life: 4 + R() * 2.5, sz: 7 + R() * 6, grow: 5, op: .7 }); }
    f.dust = 1; CRX.fx.push(f); const d = camera.position.distanceTo(w); CRX.shake = Math.max(CRX.shake, 1.1 * Math.max(0, 1 - d / 1500));
    if (crMine(C)) { crJolt(); crHud(C); } return; }
  // the impact: a short fireball, a ring of dust and smoke thrown out, and embers
  for (let i = 0; i < 12; i++) f.parts.push({ s: crSprite(fireTex(), 0xffffff, 1, 1), fire: 1, o: [(R() - .5) * 6, R() * 2, (R() - .5) * 6], v: [(R() - .5) * 16, 3 + R() * 7, (R() - .5) * 16], g: 0, life: .9 + R() * .7, sz: 9 + R() * 7, grow: 20, op: .95 });
  for (let i = 0; i < 12; i++) { const v = .22 + R() * .18; f.parts.push({ s: crSprite(smokeTex(), new THREE.Color(v, v * .96, v * .92), .8), o: [0, 0, 0], v: [(R() - .5) * 22, 2 + R() * 6, (R() - .5) * 22], g: 0, drag: 1.4, life: 4 + R() * 2, sz: 7 + R() * 5, grow: 6, op: .75 }); }
  for (let i = 0; i < 24; i++) f.parts.push({ s: crSprite(emberTex(), 0xffffff, 1, 1), fire: 1, ember: 1, o: [0, 1, 0], v: [(R() - .5) * 30, 6 + R() * 16, (R() - .5) * 30], g: 18, life: .9 + R() * 1.1, sz: .35 + R() * .4, grow: 0, op: 1 });
  // panels and splinters thrown out: they land on the deck, or fall to the ground beside it
  const DG = CRX.dg || (CRX.dg = new THREE.BoxGeometry(1, 1, 1)), DM = CRX.dm || (CRX.dm = [0xe8ebee, 0x9aa1a8, 0x3a3f45].map(c => new THREE.MeshStandardMaterial({ color: c, roughness: .7, metalness: .3 }))), nx = -Math.sin(cs.heading), nz = Math.cos(cs.heading), lat = cs.lat0 || 0, tk = f.tun ? .25 : 1, SP = Math.min(1.2, C.closing / 300 + .3); f.deb = [];
  for (let i = 0; i < 46; i++) { const m = new THREE.Mesh(DG, DM[i % 3]), sz = .25 + R() * (i < 8 ? 1.6 : .6); m.scale.set(sz * (1 + R() * 2), sz * (.15 + R() * .3), sz * (.6 + R())); m.castShadow = true; m.layers.enable(CRL); scene.add(m);
    const o = [(R() - .5) * 4, R() * 2, (R() - .5) * 4], v = [(R() - .5) * 34 * tk * SP, (5 + R() * 11) * (f.tun ? .4 : 1), (R() - .5) * 34 * tk * SP], land = fl => (v[1] + Math.sqrt(v[1] * v[1] + 2 * G9 * Math.max(0, o[1] - fl))) / G9; let fl = -2.75, tl = land(fl); const gx = o[0] + v[0] * tl, gz = o[2] + v[2] * tl;
    if (!f.tun && Math.abs(gx * nx + gz * nz - lat) > 5.8) { fl = Math.min(fl, groundAt(...fromW(w.x + gx, w.z + gz)) + .15 - w.y); tl = land(fl); }
    f.deb.push({ m, o, v, w: [(R() - .5) * 14, (R() - .5) * 14, (R() - .5) * 14], r0: [R() * 6, R() * 6, R() * 6], fl, tl }); }
  CRX.fx.push(f); const d = camera.position.distanceTo(w), mine = crMine(C); CRX.shake = Math.max(CRX.shake, mine ? 1.4 : 1.6 * Math.max(0, 1 - d / 1500)); f.end = front ? 1 : -1; f.of = tr;
  if (mine) { crJolt(); crHud(C); } }
// is the train being watched part of this crash (either train, or the other half of a coupled set)?
const crMine = C => !!followTr && (C.a === followTr || C.b === followTr || C.pile === followTr || (C.mates || []).includes(followTr));
function crJolt() { CRX.kick = 1; const fl = hud && hud.querySelector('.crf'); if (fl) { fl.classList.remove('on'); void fl.offsetWidth; fl.classList.add('on'); } }
// dust and smoke thrown up along every car that left the rails, so the wreck reads from far away too
function crDust(C, cs, tr) { const f = CRX.fx.find(q => q.C === C); if (!f || !cs.cr || C.derail) return; const [fx, fz] = toW(f.ll[0], f.ll[1]), age = (performance.now() - f.t0) / 1000, R = crRnd(C.id * 31 + cs.n + (tr.rogue ? 5 : 0));
  cs.cr.cars.forEach((q, i) => { if (Math.abs(q.dz) < 1.5) return; const h = cs.list[i].holder; for (let k = 0; k < 2; k++) { const v = .38 + R() * .14;
    f.parts.push({ s: crSprite(smokeTex(), new THREE.Color(v, v * .92, v * .8), .7), o: [h.position.x - fx + (R() - .5) * 14, h.position.y - f.y + 1, h.position.z - fz + (R() - .5) * 14], v: [(R() - .5) * 8, 1.5 + R() * 3, (R() - .5) * 8], g: 0, drag: 1, life: 5 + R() * 3, sz: 8 + R() * 6, grow: 4, op: .6, born: age }); } }); }
// outside views turn to the end of the train that is hit, just before the impact, so the crash is never off screen; a drag or a picked car takes over again
const crEnd = (cs, o) => { const q = consists.get(o); if (!q || !q.head) return 1; const m = [0, 2].map(k => (cs.list[0].holder.position.getComponent(k) + cs.list[cs.n - 1].holder.position.getComponent(k)) / 2); return (q.head[0] - m[0]) * Math.cos(cs.yaw0) + (q.head[2] - m[1]) * Math.sin(cs.yaw0) > 0 ? 1 : -1; };
function crCam(cs, dt) { const now = performance.now(), C = !followSt && followTr && window.SKCOL ? SKCOL.crashOf(followTr) : null, f = C && CRX.fx.find(q => q.C === C), live = !followSt && followTr && ((C && f) || (CRX.pre && CRX.pre.tr === followTr && now < CRX.pre.until)); let V = CRX.cam;
  if (V && V.tr !== followTr) V = CRX.cam = null;
  if (!live) { if (V) { if (camState.mode < 3) { V.to = V.mode === camState.mode && V.was ? V.was : PRE[camState.mode]; if (V.car && !camState.car) { camState.car = V.car; updCarUI(); } CRX.back = { to: V.to, t: now, mode: camState.mode }; } CRX.cam = null; }
    const B = CRX.back; if (B) { if (ptrs.size || B.mode !== camState.mode || now - B.t > 8000 || Math.abs(Math.log(camState.dist / B.to[2])) < .01) CRX.back = null; else crEase(B.to, dt); } return null; }
  if (!V) { V = CRX.cam = { tr: followTr, mode: -2, car: camState.car, was: null, end: 1 }; if (camState.car && camState.mode < 3) { camState.car = 0; updCarUI(); } CRX.back = null; }
  V.end = f ? ((crHalf(C, followTr) === C.b ? C.hitB : C.hitA) === 'front' ? 1 : -1) * ((consists.get(followTr) || {}).rv ? -1 : 1) : CRX.pre.end;
  if (camState.mode >= 3) { V.mode = camState.mode; return null; }
  if (V.mode !== camState.mode) { const quick = V.mode !== -2; V.was = quick ? null : [camState.yaw, camState.pitch, camState.dist]; V.mode = camState.mode; V.ease = quick ? 0 : now + 1800; const wide = camera.aspect < 1 ? 1 : .6;
    V.go = [[2.5, .5, 215 * wide], [V.end > 0 ? Math.PI - .5 : .5, .3, 105 * wide], [Math.PI / 2, .16, 95 * wide]][V.mode]; if (quick) [camState.yaw, camState.pitch, camState.dist] = V.go; }
  if (now < V.ease) { if (ptrs.size) V.ease = 0; else crEase(V.go, dt); }
  if (camState.car) return null;
  if (f) { const [x, z] = toW(f.ll[0], f.ll[1]); return new THREE.Vector3(x, f.y, z); }
  const h = cs.list[V.end > 0 ? 0 : cs.n - 1].holder.position; return new THREE.Vector3(h.x, h.y + 2.5, h.z); }
function crEase(to, dt) { const k = ez(dt, 3.5); camState.yaw += Math.atan2(Math.sin(to[0] - camState.yaw), Math.cos(to[0] - camState.yaw)) * k; camState.pitch += (to[1] - camState.pitch) * k; camState.dist *= Math.exp(Math.log(to[2] / camState.dist) * k); }
// sitting in a car: the car stays tilted off the rails while your head stays upright, and the lights flicker, then only the emergency lights stay on
function crInside(tr) { const C = window.SKCOL && SKCOL.crashOf(tr), S = IN_.st; if (!C || !S || !S.cs.cr) { if (CRX.dim) { CRX.dim = 0; INL.color.copy(CRX.inl); } return; }
  const age = (performance.now() - C.t) / 1000, k = .8 * Math.min(1, age / .8), rt = new THREE.Vector3(1, 0, 0).applyQuaternion(camera.quaternion), a = -Math.asin(Math.max(-1, Math.min(1, rt.y))) * k; camera.rotateZ(a); cabCam.rotateZ(a);
  const L = age < 2.6 ? (Math.sin(age * 41) * Math.sin(age * 17) > -.1 ? 1 : .15) : .5; CAB.amb.intensity *= L; CAB.key.intensity *= L; if (!CRX.dim) { CRX.dim = 1; CRX.inl = INL.color.clone(); } INL.color.copy(CRX.inl).multiplyScalar(L * L);
  for (const j of [S.ci - 1, S.ci, S.ci + 1]) { const I = S.cs.ins[j]; if (I && !I.wr && age > .25) I.g.add(I.wr = crMess(I, C.id * 131 + j)); } }
// inside after a crash: cracked windows, and bags, papers and pieces of trim on the floor
const crackTex = () => crTex('ck', g => { const R = crRnd(4177); for (const [cx, cy, n] of [[190, 210, 17], [380, 360, 9]]) { g.lineCap = 'round'; const A = []; for (let i = 0; i < n; i++) { const a = (i + R() * .7) / n * 6.283; let x = cx, y = cy; const P = [[x, y]], len = 6 + R() * 12; for (let k = 0; k < len; k++) { const aa = a + (R() - .5) * .7, st = 14 + R() * 20; x += Math.cos(aa) * st; y += Math.sin(aa) * st; P.push([x, y]); } A.push(P); const lw = 1.2 + R() * 1.8; for (const [c, w] of [['rgba(18,26,34,.6)', lw + 3], ['rgba(248,252,255,.95)', lw]]) { g.strokeStyle = c; g.lineWidth = w; g.beginPath(); P.forEach((p, k) => k ? g.lineTo(...p) : g.moveTo(...p)); g.stroke(); } }
    for (const q of [1, 2, 4]) for (let i = 0; i < n; i++) { const p = A[i][q], r = A[(i + 1) % n][q]; if (!p || !r || R() < .25) continue; g.strokeStyle = 'rgba(240,247,255,.5)'; g.lineWidth = 1.6; g.beginPath(); g.moveTo(...p); g.lineTo(...r); g.stroke(); }
    const q = g.createRadialGradient(cx, cy, 0, cx, cy, 60); q.addColorStop(0, 'rgba(255,255,255,.75)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(cx - 60, cy - 60, 120, 120); } });
function crMess(I, seed) { const G = new THREE.Group(), R = crRnd(seed), v = I.v, CM = CRX.ckm || (CRX.ckm = new THREE.MeshBasicMaterial({ map: crackTex(), transparent: true, depthWrite: false, side: THREE.DoubleSide })), CG = CRX.ckg || (CRX.ckg = new THREE.PlaneGeometry(1, 1)),
    BM = CRX.bm || (CRX.bm = [0x23364f, 0x7a2430, 0x2b2d31, 0x5d6a4a, 0xd9d6cc].map(c => new THREE.MeshStandardMaterial({ color: c, roughness: .8 }))), PM = CRX.pm || (CRX.pm = new THREE.MeshStandardMaterial({ color: 0xf0efe9, roughness: .9, side: THREE.DoubleSide }));
  for (const [x, y, z, w, hh, s] of v.gl) { if (R() * 7 % 1 < .1) continue; const m = new THREE.Mesh(CG, CM); m.position.set(x, y, z + (s > 0 ? -.012 : .012)); m.scale.set(w * (R() < .5 ? -1 : 1), hh * (R() < .5 ? -1 : 1), 1); G.add(m); }
  const xs = v.seats.filter(q => q.room == null).map(q => q.x), x0 = Math.min(...xs), x1 = Math.max(...xs);
  for (let i = 0; i < 9; i++) { const m = new THREE.Mesh(BOXG0, BM[Math.floor(R() * 5)]), w = .4 + R() * .25, h = .2 + R() * .06, d = .3 + R() * .12; m.scale.set(w, h, d); m.position.set(x0 + (x1 - x0) * (i + R()) / 9, IFY + h / 2 + .01, v.zAis + (R() - .5) * .3); m.rotation.y = R() * 3; G.add(m); }
  for (let i = 0; i < 26; i++) { const m = new THREE.Mesh(CG, PM); m.scale.set(.21, .29, 1); m.position.set(x0 + (x1 - x0) * R(), IFY + .012 + i * .0004, v.zAis + (R() - .5) * .8); m.rotation.set(-Math.PI / 2, 0, R() * 6); G.add(m); } return G; }
const CRC = new THREE.Color();
function crashFrame(dt) { const now = performance.now(), live = window.SKCOL ? SKCOL.crashes : [];
  let lit = null;
  for (let k = CRX.fx.length - 1; k >= 0; k--) { const f = CRX.fx[k], age = (now - f.t0) / 1000, on = live.includes(f.C), [x, z] = toW(f.ll[0], f.ll[1]), r = Math.random;
    if (on && f.dust) { f.smokeT -= dt; if (age < 5 && f.smokeT <= 0 && f.parts.length < 60) { f.smokeT = .35; const v = .4 + r() * .15; f.parts.push({ s: crSprite(smokeTex(), new THREE.Color(v, v * .9, v * .76), .55), o: [(r() - .5) * 12, 1, (r() - .5) * 12], v: [(r() - .5) * 2, 1.5 + r() * 2, (r() - .5) * 2], g: -.2, life: 4 + r() * 2, sz: 6 + r() * 3, grow: 3.5, op: .5, born: age }); } }
    else if (on) { // the wreck keeps burning: flames licking up and a column of dark smoke drifting off
      // (by the clock, not per frame, so a slow phone shows the same fire as a fast one)
      f.fireT = Math.max(f.fireT, age - 1); f.smokeT = Math.max(f.smokeT, age - 9);
      while (f.fireT <= age) { const q = f.fireT; f.fireT += .07; f.parts.push({ s: crSprite(fireTex(), 0xffffff, 1, 1), fire: 1, o: [(r() - .5) * 11, r() * 1.5, (r() - .5) * 11], v: [(r() - .5) * 1.5, 3 + r() * 4, (r() - .5) * 1.5], g: -1, life: .7 + r() * .7, sz: 3.5 + r() * 4.5, grow: 3, op: .9, born: q }); }
      while (f.smokeT <= age) { const q = f.smokeT, v = .07 + r() * .12; f.smokeT += .3; f.parts.push({ s: crSprite(smokeTex(), new THREE.Color(v, v, v * .97), 0), o: [(r() - .5) * 8, 4 + r() * 2, (r() - .5) * 8], v: [1.6 + (r() - .5) * 1.5, 6 + r() * 3.5, .8 + (r() - .5) * 1.5], g: -.3, life: 6 + r() * 2.5, sz: 8 + r() * 5, grow: 5.5, op: .85, born: q }); }
      if (!lit) lit = [x, f.y + 3, z]; }
    for (let i = f.parts.length - 1; i >= 0; i--) { const q = f.parts[i], a = age - (q.born || 0); if (a > q.life) { scene.remove(q.s); q.s.material.dispose(); f.parts.splice(i, 1); continue; }
      const u = a / q.life, dr = q.drag ? (1 - Math.exp(-q.drag * a)) / q.drag : a; const px = q.o[0] + q.v[0] * dr, py = Math.max(0, q.o[1] + q.v[1] * dr - q.g * a * a / 2), pz = q.o[2] + q.v[2] * dr;
      q.s.position.set(x + px, f.y + py, z + pz); q.s.scale.setScalar(q.sz + q.grow * a);
      if (q.fire) { q.s.material.color.copy(fireCol(CRC, q.ember ? u * .8 : u)); q.s.material.opacity = q.op * (1 - u * u) * Math.max(.1, Math.min(1, (q.s.position.distanceTo(camera.position) - 5) / 16)); } // flames right against the cab window would hide everything
      else q.s.material.opacity = q.op * Math.min(1, a * 3) * (1 - u); }
    if (f.deb) for (const q of f.deb) { const a = Math.min(age, q.tl), fr = age > q.tl;
      q.m.position.set(x + q.o[0] + q.v[0] * a, f.y + Math.max(q.fl, q.o[1] + q.v[1] * a - 4.9 * a * a), z + q.o[2] + q.v[2] * a); q.m.rotation.set(fr ? 0 : q.r0[0] + q.w[0] * a, q.r0[1] + q.w[1] * a, fr ? 0 : q.r0[2] + q.w[2] * a); q.m.visible = on; }
    if (!on && !f.parts.length) { if (f.deb) for (const q of f.deb) scene.remove(q.m); CRX.fx.splice(k, 1); } }
  // a flickering orange glow from the fire on the wreck and the ground around it
  if (lit) { CRX.light.position.set(...lit); CRX.light.intensity = 40 * (.75 + .25 * Math.sin(now / 47) * Math.sin(now / 83)); } else CRX.light.intensity = 0;
  if (CRX.shake > .01) { camera.position.x += (Math.random() - .5) * CRX.shake; camera.position.y += (Math.random() - .5) * CRX.shake; camera.position.z += (Math.random() - .5) * CRX.shake; CRX.shake *= Math.exp(-dt * 4); }
  if (CRX.kick > .01) { const k = CRX.kick, rz = Math.sin(now / 31) * .1 * k, rx = Math.sin(now / 43) * .06 * k; camera.rotateZ(rz); camera.rotateX(rx); if (cabOn && cabCam) { cabCam.rotateZ(rz); cabCam.rotateX(rx); } CRX.kick *= Math.exp(-dt * (camState.mode === 5 ? 1.2 : 2.2)); }
  // banner and warning for the followed train
  const w = hud.querySelector('.crw'), x = hud.querySelector('.crx'), b = hud.querySelector('.crb');
  if (w && now > CRX.warnT) w.hidden = true; if (b) b.hidden = !!followSt;
  if (x && !x.hidden && !(followTr && SKCOL.crashOf(followTr))) x.hidden = true; }
function crHud(C) { const x = hud.querySelector('.crx'); if (!x) return; CRX.hudId = C.id; x.querySelector('h4').textContent = C.derail ? '列車出軌' : '列車相撞'; x.querySelector('.k').textContent = C.derail ? `時速 ${C.kmh} km/h，彎道限速 ${C.lim} km/h（半徑 ${C.R} m）` : `相對時速 ${C.closing} km/h`; x.classList.toggle('dr', !!document.querySelector('#drv.on')); x.hidden = false; hud.querySelector('.crw').hidden = true; }
function crWarn(t) { const w = hud.querySelector('.crw'); if (!w) return; w.textContent = t; w.hidden = false; CRX.warnT = performance.now() + 2600; }
function crInit() { if (!window.SKCOL) return;
  const css = document.createElement('style'); css.textContent = `.h3 .crf{position:absolute;inset:0;background:#fff;opacity:0;pointer-events:none;z-index:4}.h3 .crf.on{animation:crf .9s ease-out}@keyframes crf{0%{opacity:.6}100%{opacity:0}}
.h3 .crm{position:absolute;left:8px;top:calc(var(--th) + 6px);z-index:6;display:flex;flex-direction:column;gap:6px;pointer-events:auto;background:#0b1728f0;border:1px solid var(--ln);border-radius:14px;padding:8px;box-shadow:var(--gs)}
.h3 .crm b{font-size:13px;padding:0 4px}.h3 .crm button{height:42px;padding:0 14px;border-radius:10px;background:#ffffff1c;text-align:left}
.h3 .crw{position:absolute;z-index:5;top:calc(var(--th) + 52px);left:50%;transform:translateX(-50%);background:#d11;color:#fff;font-weight:900;font-size:17px;border-radius:12px;padding:8px 16px;box-shadow:0 4px 18px #000a;animation:crw .5s steps(2) infinite;white-space:nowrap}
@keyframes crw{50%{background:#ffd23f;color:#5a0000}}
.h3 .crx{position:absolute;z-index:7;left:10px;right:10px;bottom:calc(var(--bb) + 46px);margin:0 auto;width:fit-content;max-width:calc(100% - 20px);box-sizing:border-box;display:flex;align-items:center;gap:10px;pointer-events:auto;background:#0b1626e6;color:#fff;border-left:4px solid #e0241a;border-radius:12px;padding:5px 6px 5px 12px;box-shadow:0 4px 14px #0007;font-size:14px}
.h3 .crx.dr{right:84px}.h3.hl .crx.dr{right:10px;bottom:auto;top:calc(var(--th) + 104px)}.h3 .crx h4{margin:0;flex:none;font-size:15px;font-weight:800;white-space:nowrap}.h3 .crx .k{font-size:12px;color:#c9d6e6;min-width:0;line-height:1.3}
.h3 .crx button{flex:none;height:34px;padding:0 12px;border-radius:9px;background:#1d5bc4;color:#fff;font-weight:800;font-size:13px;white-space:nowrap}`; document.head.appendChild(css);
  const add = h => { const d = document.createElement('div'); d.innerHTML = h; const e = d.firstElementChild; hud.appendChild(e); return e; };
  const tb = hud.querySelector('.tb3'), b = document.createElement('button'); b.className = 'crb'; b.setAttribute('aria-label', '叫暴走列車來撞'); b.setAttribute('aria-expanded', 'false'); b.title = '叫暴走列車來撞'; b.innerHTML = ICO.crash; tb.insertBefore(b, tb.querySelector('.set') || null); add('<div class="crf"></div>'); const m = add('<div class="crm" hidden><b>叫一班暴走列車來撞</b><button data-k="head">正面對撞</button><button data-k="rear">從後面追撞</button></div>');
  add('<div class="crw" hidden></div>'); const x = add('<div class="crx" hidden role="status"><h4>列車相撞</h4><span class="k"></span><button>回到時刻表</button></div>');
  b.onclick = e => { e.stopPropagation(); m.hidden = !m.hidden; if (!m.hidden) { const B = b.getBoundingClientRect(), H = hud.getBoundingClientRect(); m.style.left = Math.max(10, Math.min(H.width - m.offsetWidth - 10, B.left - H.left + B.width / 2 - m.offsetWidth / 2)) + 'px'; } // opens right under the button
    b.setAttribute('aria-expanded', String(!m.hidden)); };
  m.onclick = e => { const k = e.target.closest('button'); if (!k) return; m.hidden = true; b.setAttribute('aria-expanded', 'false'); trayOn = false; layTop(); const r = SKCOL.summon(followTr, k.dataset.k);
    if (!r.ok) crWarn(r.why); else crWarn(r.kind === 'head' ? '⚠ 前方有暴走列車衝過來了！' : '⚠ 後面有暴走列車追上來了！'); };
  x.querySelector('button').onclick = () => { SKCOL.clear(CRX.hudId || undefined); x.hidden = true; };
  SKCOL.on('near', n => { if (!el || !el.classList.contains('on') || !followTr || (n.a !== followTr && n.b !== followTr)) return; const o = n.a === followTr ? n.b : n.a; if (n.ttc < 4) { const c0 = consists.get(followTr); if (c0) CRX.pre = { tr: followTr, end: crEnd(c0, o), until: performance.now() + 1000 * n.ttc + 2500 }; }
    crWarn(`⚠ ${o.rogue ? '暴走列車' : (o.kana || '列車')}${n.ttc < 6 ? '就要撞上了！' : '快撞上了！'}還有 ${Math.max(0, Math.ceil(n.ttc))} 秒`);
    if (SND.on && performance.now() - CRX.beepT > 900) { CRX.beepT = performance.now(); tone([960, 720], .14, 'square', .05, .18); } });
  SKCOL.on('clear', c => { if (c.id === CRX.hudId) { const x2 = hud.querySelector('.crx'); if (x2) x2.hidden = true; if (c.auto) crWarn('列車已回到時刻表'); } }); }

// ---------- main ----------
let prewarmTr = null, prewarmT = 0, anim = null, idleRaf = 0;
// on the worker's clock nothing else holds back a graphics chip that can't keep up: wait while two pictures are still being drawn
// the recorder of late frames (drops.js): which view this is, what is on the graphics chip, and now and then how long that chip needs for a picture
const REC = window.SKREC, GTQ = { n: 0, x: null, q: null, on: false };
function gpuT(b) { if (!REC.on() || DRYON) return; const gl = renderer.getContext(); if (GTQ.x === null) GTQ.x = renderer.capabilities.isWebGL2 && gl.getExtension('EXT_disjoint_timer_query_webgl2') || false; const X = GTQ.x; if (!X) return;
  if (b) { if (GTQ.q) { if (gl.getQueryParameter(GTQ.q, gl.QUERY_RESULT_AVAILABLE)) { if (!gl.getParameter(X.GPU_DISJOINT_EXT)) REC.gpu(gl.getQueryParameter(GTQ.q, gl.QUERY_RESULT) / 1e6); gl.deleteQuery(GTQ.q); GTQ.q = null; } } else if (++GTQ.n > 12) { GTQ.n = 0; GTQ.q = gl.createQuery(); gl.beginQuery(X.TIME_ELAPSED_EXT, GTQ.q); GTQ.on = true; } } else if (GTQ.on) { gl.endQuery(X.TIME_ELAPSED_EXT); GTQ.on = false; } }
REC.where = () => { const s = followSt && followSt.name || '', t = followTr; if (FT.on) return (FT.name || s) + (HDN ? '站內' : '月台'); if (s) return s + '空拍'; if (!t) return '3D'; let m = MODES[camState.mode]; if (camState.mode === 5 && IN_.st) { const cs = IN_.st.cs; m = `車內${cs && cs.list ? carNoOf(t, cs.n, IN_.st.ci) : '？'}號車`; } return `${t.ser} ${m}${WXT.inTun ? '隧道' : ''}`; };
REC.probe = () => renderer ? [renderer.info.programs.length, renderer.info.memory.textures, renderer.info.memory.geometries] : null;
REC.chip = () => { try { const gl = renderer.getContext(), x = gl.getExtension('WEBGL_debug_renderer_info'); return String(gl.getParameter(x ? x.UNMASKED_RENDERER_WEBGL : gl.RENDERER)).replace(/ANGLE \(|\)$/g, '').slice(0, 60) + (MB.why ? `，合成畫面 ${MB.ok ? '不平滑' : '關'}（${MB.why}）` : ''); } catch (e) { return ''; } };
REC.ver = () => 'three3d ' + (new URL(import.meta.url).searchParams.get('v') || '');
const GPUQ = []; function gpuBusy() { const gl = renderer.getContext(); while (GPUQ.length && (gl.getSyncParameter(GPUQ[0][0], gl.SYNC_STATUS) === gl.SIGNALED || performance.now() - GPUQ[0][1] > 300)) gl.deleteSync(GPUQ.shift()[0]); return GPUQ.length >= 2; }
// Before the view opens the blocks round the place are put together in small steps while the map is still shown (every result of the worker starts the loop).
// Once the 3D button is pressed the coming view also runs unseen (DRY): its frames set everything up and send it to the graphics chip, one pixel wide,
// so the first picture that is really shown costs no more than any other
let DRY = null, DRYON = false, DRYMORE = false;
// on the map each picture gets one piece of the work: what comes later in the frame waits for the next one
const late = () => DRYON && DRY.idle && performance.now() - DRY.f0 > 5;
const dryWait = () => DRYON && !DRY.idle && performance.now() - DRY.t0 < 1650; // while the map is still gliding toward the place, only small steps
const kick = () => { if (!idleRaf && !window.__3don) idleRaf = requestAnimationFrame(idlePump); };
function idlePump() { const t = performance.now(); idlePump_(); REC.task('背景準備', performance.now() - t); }
let PACE = 0; function idlePump_() { idleRaf = 0; if (window.__3don) return; const dry = DRY && !DRY.ok; if ((!dry || DRY.idle) && !resting()) { setTimeout(kick, 250); return; } if (dry && DRY.idle) { if (++PACE % (DRY.tr ? 2 : 3)) { kick(); return; } const kd = DRY.tr && SK.SERIES[DRY.tr.ser] ? DRY.tr.ser : 'N700S'; if (!(M.ok && ENV && (DRY.tr ? CAB || ++DRY.cb % 3 : cabStep('N700S', 4))) && !(DRY.tr && M.ok && ENV && cabStep(kd, 4))) { if (M.ok || settled(renderer) && !sharedStep()) if (envReady()) envMap(); kick(); return; } } /* the map keeps two pictures out of three for itself */ if (dry) { DRY.ms = DRY.idle ? 3 : performance.now() - DRY.t0 < 1600 ? 5 : 14; if (!CAB && DRY.n > 1 && ENV && (DRY.tr || DRY.walk) && ++DRY.cb % 2) { try { if (cabStep(DRY.tr && SK.SERIES[DRY.tr.ser] ? DRY.tr.ser : 'N700S', 7) && renderer.compileAsync && DRY.tr) /* on foot nobody sees the driver's cab: cabLater */ renderer.compileAsync(cabScene, cabCam).catch(() => { }); } catch (e) { console.warn('cab', e); } } else dryFrame(); if (DRY && DRY.idle && (DRY.ok || performance.now() - DRY.t0 > REH.max)) rehearsed(); } else if (!(!M.ok && !settled(renderer) || sharedStep()) && !(!ENV && (!envReady() || envMap() && false))) { pumpUploads(4); dressStep(4); if (renderer.capabilities.isWebGL2 && (drySize(), mbInit())) gateWarm(); } if (!M.ok || !ENV || upQ.length || MJ || DRESSQ.length || HALLQ.length || DRY && !DRY.ok) kick(); }
// before a view is asked for, work goes on only while nobody moves the map
const resting = () => !SK.rest || SK.rest(DRY && DRY.tr ? 500 : 1500); // (with a train's card open the map is only looked at)
// Rehearsal: with the map lying still, the way into a station is gone through once, unseen: programs for the graphics chip, pictures, people, trains, your own body and the station
// itself are there before anybody taps. It stops as soon as the map is touched and goes on afterwards. The programs are kept (usedTimes), so other stations and trains open faster too
const REH = { done: new Set(), max: 60000 };
function dryStop() { if (DRY && DRY.idle) { if (DRY.on) footEnd(); DRY = null; } }
function warm3D(name, near) { if (!GLOK || window.__3don || DRY && !DRY.ok || followTr || REH.done.has(name)) return false; if ((navigator.deviceMemory || 4) < 6) { if (near) prewarmStation(name); REH.done.add(name); return true; } if (!el) { init(); return false; } if (!renderer.capabilities.isWebGL2) return false; dryStop(); prewarmStation(name, true, true); if (DRY) DRY.idle = 1; return true; }
function rehearsed() { if (DRY.st) { REH.done.clear(); REH.done.add(DRY.st.name); } for (const p of renderer.info.programs) if (!p.kept) { p.kept = 1; p.usedTimes++; } if (DRY.tr) DRY.ok = true; else dryStop(); }
window.warm3D = warm3D;
// the browser looks for the fonts of all signs the first time something is written with them, which holds up a picture: done one by one while the map lies still
{ const L = [], idle = window.requestIdleCallback || (f => setTimeout(f, 200)); let g = null; for (const f of ['"Hiragino Sans","Noto Sans JP","Noto Sans CJK JP",sans-serif', 'sans-serif', '"Noto Sans JP",sans-serif']) for (const w of [400, 500, 600, 700, 800]) L.push(`${w} 24px ${f}`); const go = () => { const f = L.shift(); if (!f) return; if (window.__3don || SK.rest && !SK.rest(600)) { L.unshift(f); setTimeout(go, 500); return; } g = g || document.createElement('canvas').getContext('2d'); g.font = f; g.fillText('号車非常口洗面所のりば東京 Exit 12', 0, 20); idle(go, { timeout: 1500 }); }; idle(go, { timeout: 3000 }); }
function dryFrame() { DRY.f0 = performance.now(); const K = [followTr, followSt, anim, last, heading, tgtInit, raf], C = { ...camState }; DRYON = true; const W = DRY.on; try { followTr = DRY.tr || null; followSt = W ? W.st : DRY.st || null; camState.mode = 0; camState.car = 0; DRY.n++; anim = DRY.walk || DRY.tr && DRY.n % 5 ? null : { t0: performance.now(), dur: 2600, abs: 0, dist0: 3000, st: DRY.st ? 1 : 0, h0: 1 }; tgtInit = false; if (DRY.st) stHome(); else if (DRY.tr) [camState.yaw, camState.pitch, camState.dist] = PRE[0]; if (W) Object.assign(camState, W.cam); else WALKIN = DRY.walk;
    drySize(); frame(performance.now()); if (DRY.walk && !W && CAB && !dryWait()) meGet(); if (DRY.walk && !W && !WALKIN) { if (FT.here) DRY.on = { st: followSt, cam: { ...camState }, n: 0 }; else DRY.walk = null; } WALKIN = null; } catch (e) { console.error('DRY', e); DRY.ok = true; }
  DRYON = false; [followTr, followSt, anim, last, heading, tgtInit, raf] = K; Object.assign(camState, C); }
// done: the ground at the place itself is there and on the graphics chip; the blocks round about may follow while you are already looking
const meThere = () => { const k = SETV().me || 'm'; return k === 'off' || ME && ME.ready && (!DRY.idle || prepped(k)); };
// before a train: everything the flight and its end show, the inside of one car, the driver's cab and your own body. After OPEN ms it opens with what there is
const OPEN = 4900, tHere = () => { const c = followTr && consists.get(followTr); return !(c && litSet(c.key, c.list.length)) || !c.list.some((_, i) => carOpts(c, i, followTr).o.lit) || c.list.some((_, i) => c.ins && c.ins[i] && !c.ins[i].pre); };
const around = ll => { const [x, y] = tileF(...ll, 15); let ok = 0, all = 0; for (const c of CH.values()) if (c.z === 15 && Math.hypot(c.x + .5 - x, c.y + .5 - y) < 2.2) { all++; if (c.grp || c.state === 'err') ok++; } return all ? ok / all : 0; };
function dryTrain(t) { const more = DRYMORE, ll = DRY.at(); DRYMORE = false; if (!ll) return true; const q = [around(ll), !more ? 1 : 0, 1 - Math.min(1, (GQ.length + GW.length * 20 + upQ.length * 6) / 120), CAB && meThere() ? 1 : 0, tHere() ? 1 : 0, ready(...ll) ? 1 : 0]; DRY.q = q; DRY.pr = Math.max(DRY.pr, q.reduce((a, b) => a + b, 0) / 6);
  if (DRY.idle) return q.every(v => v === 1) && !MJ && (!fineBusy() || t > 20000); return q.every(v => v === 1) && !MJ && DRY.n > 6 && (t < 1600 || !fineBusy() || t > 3600) || t > OPEN && ready(...ll); }
const lim = () => DRY.on ? Math.max(OPEN, (DRY.onT = DRY.onT || performance.now() - DRY.t0) + 1300) : OPEN + 1500; // on foot: from the moment there is a place to stand, what is round it still gets its time
window.load3D_ = () => DRY ? DRY.ok ? 1 : DRY.pr : 0; // how far it has come, 0 to 1
const realWait = () => [...DRESSES].some(f => f.real && f.real.some(r => r && !r.g) || f.wide && !f.wide.g); // the shops and roofs with their own light are still on their way
function dryDone() { if (DRY.ok) return false; if (DRY.tr) return dryTrain(performance.now() - DRY.t0); const t = performance.now() - DRY.t0, more = DRYMORE && t < (DRY.idle ? REH.max : DRY.walk ? lim() : 3000); DRYMORE = false; if (DRY.walk) DRY.q = [!!DRY.on, !more, GQ.length, GW.length, upQ.length, !!MJ, meThere(), !!CAB]; if (DRY.walk) DRY.pr = Math.max(DRY.pr, (around(DRY.at()) + (DRY.on ? 1 : 0) + (!more ? 1 : 0) + (DRY.on ? 1 - Math.min(1, (GQ.length + GW.length * 20 + upQ.length * 6) / 120) : 0) + (meThere() ? 1 : 0)) / 5); if (more) return false; if (DRY.walk) return !!DRY.on && ++DRY.on.n > 2 && !GQ.length && !GW.length && (t > (DRY.idle ? 15000 : lim() + 1500) || !realWait()) && (t > (DRY.idle ? 15000 : lim()) || !upQ.length && !MJ && meThere()); const ll = DRY.at(); return !ll || ready(...ll) && [15, 13].every(z => { const [x, y] = tileF(...ll, z), c = CH.get(keyOf(z, Math.floor(x), Math.floor(y))); return !c || !c.grp || !c.grp.children.some(o => o.userData.gq); }); }
const drySize = () => { const v = renderer.getSize(_hs); if (v.x !== innerWidth || v.y !== innerHeight) { renderer.setSize(innerWidth, innerHeight, false); camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); } };
// the first cab takes a quarter of a second to put together
function cabFirst(tr) { if (!CAB) try { buildCab(SK.SERIES[tr.ser] ? tr.ser : 'N700S'); if (renderer.compileAsync) renderer.compileAsync(cabScene, cabCam).catch(() => { }); } catch (e) { console.warn('cab', e); } }
const dryStart = o => { DRY = { t0: performance.now(), ms: 5, ok: !renderer.capabilities.isWebGL2, n: 0, cb: 0, pr: 0, ...o }; kick(); };
function prewarm3D(tr, go) { if (!GLOK) return; if (!el) init(); if (go && tr.ser === 'N700S') cabKit(); const was = DRY && DRY.idle && DRY.tr === tr && DRY; dryStop(); prewarmTr = tr; if (!tr.path) SK.build(tr); clearInterval(prewarmT);
  const at = () => { const p = SK.posOf(tr); return p && p.ll; }, run = () => { if (followTr || prewarmTr !== tr) return; const p = SK.posOf(tr); if (p) stream(p.ll[0], p.ll[1], tr, p); kick(); }; run(); prewarmT = setInterval(run, 1000); if (go) { if (was) { DRY = was; DRY.idle = 0; DRY.ok = false; DRY.n = 3; DRY.t0 = performance.now(); kick(); } else dryStart({ tr, at }); } else if (renderer && renderer.capabilities.isWebGL2 && (navigator.deviceMemory || 4) >= 6 && !(navigator.connection && navigator.connection.saveData)) dryStart({ tr, at, idle: 1 }); }
function ready3D(tr) { return new Promise(res => { const t0 = performance.now(); const chk = () => { const p = SK.posOf(tr); if (!p || ready(p.ll[0], p.ll[1]) && (!DRY || DRY.ok) || performance.now() - t0 > (ready(p.ll[0], p.ll[1]) ? OPEN + 150 : 9000)) res(); /* without any ground there is nothing to look at yet */ else setTimeout(chk, 50); }; chk(); }); }
window.prewarm3D = prewarm3D; window.ready3D = ready3D;
let lastStream = -1e9, last = performance.now(), raf = 0, ptrs = new Map(), pinch = null, tap = null;
const ez = (dt, k) => 1 - Math.pow(1 - Math.min(.95, k / 60), dt * 60); // how far a smooth movement gets in dt seconds: the same path on a 30, 60, 120 or 165 Hz screen
const FOL = { p: new THREE.Vector3(), k: '' }, _fv = new THREE.Vector3();
const txt = (e, s) => { if (e && e.__s !== s) { e.__s = s; e.textContent = s; } }, att = (e, k, v) => { if (e && e.getAttribute(k) !== String(v)) e.setAttribute(k, v); }; // the page is touched only when something changes
const NEAR = { run: null, org: null, list: [] };
const SEAS = { ds: '', key: '', m: '' }, _c1 = new THREE.Color(), _c2 = new THREE.Color(), _c3 = new THREE.Color(), _sky1 = new THREE.Color(); // the season at the train, glided
function frame(t) {
  if (!DRYON) { QN++; raf = SKRAF(frame); if (performance.now() - layT > 250) { layT = performance.now(); layTop(); lookTip(); } /* measured before anything on the page is touched: afterwards the browser would have to lay it all out for the question alone */ } const dt = DRDT = Math.max(0, Math.min(.1, (t - last) / 1000)); last = t;
  MB.cs = null; // set again below once the followed train is placed; until then nothing is blurred
  if (FT.go) { const g = FT.go; FT.go = null; if (g.out) { if (followTr === g.S.tr && IN_.st === g.S) footLeave(g); } else if (FT.on) footBoard(g.in); } FT.people.length = 0;
  const tr = followTr; if (!tr && !followSt) return; const p = followSt ? followSt.p : SK.posOf(tr); if (!p) { txt(hud.querySelector('.st'), '這班車現在不在路上'); draw(); return; }
  REC.at('載入'); if (!origin || t - lastStream > 250) { stream(p.ll[0], p.ll[1], tr, p, DRYON && DRY.walk ? DRY.few : t < HOLD.t ? HOLD.few : 0); lastStream = t; } if (DRYON) pumpUploads(DRY.ms); else { const got = around(p.ll) >= 1; /* the ground round about comes before everything */ if (!flying() || !ready(...p.ll)) (!got || turn(1)) && pumpUploads(got && calmly() ? 2 : 6); } if (!origin) return;
  REC.at('列車'); // trains near
  const RN = SK.running(); if (NEAR.run !== RN || NEAR.org !== origin) { NEAR.run = RN; NEAR.org = origin; NEAR.list = RN.filter(r => Math.hypot((r.p.ll[1] - origin.lon) * 91, (r.p.ll[0] - origin.lat) * 111) < 7); } const near = NEAR.list; // the list of trains is renewed 5 times a second, their places on every frame
  const seen = new Set(); peopleMeshes(); pn = 0; pNear = 99; PSPOT.clear(); { const c = consists.get(tr); if (c && c.list && !followSt) for (const q of c.list) spotFree(c, q.holder.matrixWorld, true); } WCR.begin(Math.min(.1, (performance.now() - (WCR.at || 0)) / 1000)); WCR.at = performance.now(); pTick(performance.now() / 1000);
  const fpr = tr && !followSt && SK.pairNow ? SK.pairNow(tr, p) : null, isF = t => t === tr || (fpr && t === fpr.mate) || (t.rogue && t.rg.target === tr); // the followed train, both halves of a coupled set
  let mk = 0, pj = 0; for (const r0 of near) { const r = { tr: r0.tr, p: r0.tr === tr ? p : (SK.posOf(r0.tr) || r0.p) }; if (!r.tr.path) continue; let cs = consists.get(r.tr); if (!cs && (dryWait() || !isF(r.tr) && (DRYON || anim) && mk++)) { DRYMORE = true; continue; } if (!cs && !(isF(r.tr) && !DRYON)) { const k = SK.SERIES[r.tr.ser] ? r.tr.ser : 'N700S'; if (!GEO[k] || !GEO[k].lead) { if (!pj) { pj = 1; partsStep(k); } DRYMORE = true; continue; } } /* while the view opens, one new train a frame */ seen.add(r.tr); if (!cs) { cs = makeConsist(r.tr); cs.tr = r.tr; consists.set(r.tr, cs); gateAdd(cs.grp); root.add(cs.grp); }
    // a coupled set (はやぶさ+こまち, やまびこ+つばさ) is one train: the two halves sit nose to nose with no gap, centred where the
    // timetable puts the train, the mini on the Tokyo side (in front going to Tokyo, behind going away from it)
    let off = 0; const pr = SK.pairNow ? SK.pairNow(r.tr, r.p) : null;
    if (pr && near.some(o => o.tr === pr.mate)) { const lm = (cars(pr.mate) * CL + CPL) / 1000; off = pr.lead ? -lm / 2 : lm / 2; }
    cs.near = isF(r.tr); const tun = placeConsist(cs, r.tr, r.p, off); crashPose(cs, r.tr); cs.tun = tun; const offs = offStage(r.tr); if (!offs) stopScene(cs, r); cs.grp.visible = !offs && !(tun && !isF(r.tr) && !cs.crId) && !(HDN && HDN.inn.deep);
    const xr0 = isF(r.tr) && !(camState.mode >= 3 && !followSt); if (!xr0 && cs.plain && !cs.crId) continue; cs.plain = !xr0 && !cs.crId; for (const c of cs.list) { const xr = c.xr = xr0 && c.tun && !cs.crId, want = c.burnt && c.lead ? MAT[cs.key].burnt : c.lead ? (xr ? MATX[cs.key].lead : MAT[cs.key].lead) : (xr ? MATX[cs.key].mid : MAT[cs.key].mid); if (c.mesh.material !== want) c.mesh.material = want; c.mesh.renderOrder = xr ? 5 : 0; } if (cs.links) cs.links.forEach((l, i) => { const x = xr0 && cs.list[i].tun && cs.list[i + 1].tun; l.material = x ? LINKMX : LINKM; l.renderOrder = x ? 5 : 0; }); }
  for (const [k, cs] of consists) if (!seen.has(k)) { root.remove(cs.grp); consists.delete(k); }
  REC.at('站內人物'); if (HALLS_.size) { const hr = SK.simSec() / 3600 % 24, pxm = renderer.domElement.height / 2 / Math.tan(camera.fov * R2 / 2); { const q = camera.matrixWorld.elements, eye = { x: camera.position.x, z: camera.position.z, dx: -q[8], dz: -q[10], tan: Math.tan(camera.fov * R2 / 2) * camera.aspect / Math.max(.3, Math.hypot(q[8], q[10])) }; for (const I of HALLS_) if (I.D.g.parent) I.folk(dt, hr, (p, x, y, z, yaw, v, w, act, seat) => putPerson(HI_, p, x, y, z, yaw, v, w, pxm, 0, act, seat), hallWho, hallStaff, FT.on ? FT : null, eye); } }
  WCR.end(); // only the people who are there are sent to the GPU
  { const n = FT.on || pNear < (camera.near < .5 ? 2.2 : 2) || cabOn && camState.mode === 5 && IN_.st && (IN_.st.gt || []).some(q => q.o > 0 && Math.hypot(q.x - IN_.st.p.x, q.s * 1.5 - IN_.st.p.z) < 2.5) ? .12 : 1; if (camera.near !== n) { camera.near = n; camera.updateProjectionMatrix(); } } // the picture outside starts 1 m from your eyes, which cut a hole in the head of anybody closer than that
  const cs = followSt ? stSubject() : consists.get(tr); if (!cs || !cs.head) { draw(); return; }
  REC.at('光線天氣'); // lighting by sun
  const sa = SK.sunAlt(p.ll[0], p.ll[1]), day = Math.max(0, Math.min(1, (sa + 5) / 14)), night = 1 - day;
  const W = wxNow(), WS = SK.wxState(W, p.ll[0], p.ll[1]), snowing = WS.snowing, raining = WS.raining, cl = W ? (W.cloud_cover || 0) / 100 : .3;
  // snow, season: the place's own values glide in, so nothing jumps from one kilometre to the next
  const A = SK.seaAt(p.ll[0], p.ll[1], Math.max(0, cs.head[1] - 6)), VG = SK.veg(p.ll[0], p.ll[1], Math.max(0, cs.head[1] - 6)), snapS = SEAS.ds !== SK.ds() || SEAS.key !== (tr ? tr.kana + tr.no : followSt.name) || SEAS.m !== SK.wxMode(), kS = snapS ? 1 : ez(dt, .8); SEAS.ds = SK.ds(); SEAS.key = tr ? tr.kana + tr.no : followSt.name; SEAS.m = SK.wxMode();
  for (const [u, v] of [['uDep', A.d], ['uY0', A.y0], ['uDg', A.dg], ['uBare', VG.bare], ['uAut', VG.aut], ['uWet', raining ? 1 : W && W.precipitation > 0 && !snowing ? .6 : 0], ['uLoad', snowing ? .5 + .3 * Math.min(1, (W.snowfall || .3) / 1.5) : W && W.temperature_2m > 1.5 ? .22 : .4]]) WXU[u].value += (v - WXU[u].value) * (u === 'uWet' ? ez(dt, .5) : kS); { const f = WXU.uFld.value, q = VG.fld; f.x += (q[0] - f.x) * kS; f.y += (q[1] - f.y) * kS; f.z += (q[2] - f.z) * kS; f.w += (VG.fa - f.w) * kS; }
  const ovc = Math.max(0, Math.min(1, (cl - .6) / .35)), cov = Math.max(0, Math.min(1, WXU.uDep.value / .06)), sfk = snowing ? Math.max(.12, Math.min(1, (W.snowfall || .3) / 2.5)) : 0, dusk = sa > -9 && sa < 7 ? 1 - Math.abs(sa + 1) / 8 : 0;
  WXU.uT.value = (WXU.uT.value + dt) % 1000; // the ripples; after 1000 s every one of them is back where it began
  WXU.uTrk.value = /^(joetsu|hokuriku)$/.test(cs.line || '') ? 0 : 1; // sprinklers keep these two lines clear and wet; elsewhere snow lies beside the rails
  // sky and haze (linear light): clear blue, or flat pale grey about as bright as the snow under it
  const hor = _c1.setRGB(.40, .57, .78).lerp(_c2.setRGB(.60, .635, .68), Math.max(ovc, cl * .45)), top = _c3.setRGB(.085, .2, .47).lerp(_c2.setRGB(.44, .475, .53), Math.max(ovc, cl * .35)); if (raining) { hor.multiplyScalar(.62); top.multiplyScalar(.6); }
  if (snowing) { hor.lerp(_c2.setRGB(.60, .625, .66), .8); top.lerp(_c2.setRGB(.53, .555, .60), .8); }
  const dl1 = Math.pow(day, 1.35); hor.multiplyScalar(dl1).add(_c2.setRGB(.014, .02, .042).multiplyScalar(night * (1 + cl * .8))); top.multiplyScalar(dl1 * dl1).add(_c2.setRGB(.006, .01, .026).multiplyScalar(night * (1 + cl)));
  if (dusk > 0) { hor.lerp(_c2.setRGB(.34, .2, .15), .5 * dusk * (1 - ovc) * Math.min(1, (sa + 9) / 6)); hor.lerp(_c2.setRGB(.075, .115, .22), .45 * dusk * ovc); top.lerp(_c2.setRGB(.05, .095, .24), .4 * dusk); }
  scene.background = _sky1.copy(hor); scene.fog.color.copy(hor); CU.uSkyC.value.copy(hor);
  let fogD = .00013 + .00005 * night + .00004 * cl + .0001 * cov * ovc; if (raining) fogD *= 1.7; if (sfk) fogD = Math.max(fogD, .00026 + .0021 * Math.pow(sfk, 1.2)); if (WS.fog) fogD = Math.max(fogD, .0011); fogD *= AH.fog; scene.fog.density += (fogD - scene.fog.density) * (snapS ? 1 : ez(dt, .6));
  if (WS.fog) { hor.lerp(_c2.setRGB(.5, .52, .55).multiplyScalar(dl1), .6); scene.fog.color.copy(hor); scene.background.copy(hor); }
  const sd = sunDir(p.ll[0], p.ll[1]), sh = Math.hypot(sd.x, sd.z) || 1; sun.position.set(cs.head[0] + sd.x / sh * 400, cs.head[1] + Math.max(60, Math.sin(Math.max(sa, 5) * R2) * 600), cs.head[2] + sd.z / sh * 400); sun.target.position.set(...cs.head); WXU.uSunD.value.subVectors(sun.position, sun.target.position).normalize(); sun.intensity = (.8 + 1.25 * day) * (1 - .35 * cl - .55 * ovc) * (sfk ? .6 : 1); sun.color.set(sa < -4 ? 0x9fb4e0 : sa < 8 ? 0xffc890 : 0xffffff); renderer.toneMappingExposure = 1.05 + .45 * night;
  hemi.intensity = .95 + (.55 * ovc + .3 * cl + .35 * cov) * day; hemi.color.set(0x9db2d8).lerp(_c2.set(0xdfefff), Math.min(1, day * 2.4)).lerp(_c2.set(0xf4f6fa), ovc * day); if (dusk > 0) hemi.color.lerp(_c2.set(0x7d9ae0), .55 * dusk);
  hemi.groundColor.set(0x2a3448).lerp(_c2.set(0x3a4a30), Math.min(1, day * 2.4)).lerp(_c2.set(0xa9b6c8), cov * .85 * (.25 + .75 * day)); // light thrown back up by the snow
  aheadLight({ renderer, det: DET_T, lat: p.ll[0], lon: p.ll[1], dt, snap: snapS || DRYON, sun, hemi, hor, top, fog: scene.fog, cl, ovc, day, sa, sd, raining, snowing: snowing || sfk > 0 }); if (AH.k > .002) { scene.background.copy(scene.fog.color); CU.uSkyC.value.copy(hor); }
  WXU.uLift.value = .45 * day; WXU.uGain.value = 1.12 + .5 * ovc * day + .1 * day; if (night > .4) hemi.intensity *= 1 - .45 * cov * (night - .4); // the eye takes the snow as white: under cloud it is lifted so it stays as bright as the sky
  if (SKYD) { const u = SKYD.material.uniforms; u.uHor.value.copy(hor); u.uTop.value.copy(top).lerp(hor, Math.min(1, scene.fog.density / .0016)); u.uSun.value.copy(sd); u.uCl.value = Math.max(cl, .15) * (1 - sfk) * day; u.uT.value = (performance.now() / 1e6) % 1; u.uGlow.value.setRGB(1, .62, .32).multiplyScalar((1 - ovc) * (1 - sfk) * Math.max(0, Math.min(1, (sa + 7) / 8)) * (sa > 14 ? .12 : .12 + .5 * (1 - Math.max(0, sa) / 14))); }
  { const nk = Math.round(night * 1e3) + '|' + Object.keys(MAT).length + '|' + !!M.fac + '|' + [...PLL.values()].filter(e => e.grp).length; if (nk !== NEAR.nk) { NEAR.nk = nk; // only when the light has changed, or something new has loaded
  for (const k in MAT) for (const m of Object.values(MAT[k])) { m.emissiveIntensity = Math.pow(night, 1.6) * .75; m.envMapIntensity = 1 - night * .85; } CU.uIn.value = .5 + .08 * night; CU.uNt.value = night; WAYM.color.setScalar(.62 + .2 * night); DETM.envMapIntensity = .25 * (1 - night * .85);
  HNI = night * .85; if (M.bld) M.bld.emissive.setRGB(.045 * night, .04 * night, .03 * night); if (M.fac) for (const m of M.fac) m.emissive.setScalar(night * .85); for (const e of PLL.values()) if (e.grp) e.grp.traverse(o => { if (o.userData.fac && o.material.emissive) o.material.emissive.setScalar(night * .85); }); } } // the colour of each window comes from facPatch
  {
    // night: the lead car's headlights light the track ahead; stations nearby glow with platform lighting
    const nt = Math.max(0, Math.min(1, (2 - sa) / 8)), hc = !followSt && cs.list ? cs.list[cs.rv ? cs.n - 1 : 0].holder : null, hx = cs.rv ? -1 : 1;
    const hb = tr && tr.__mv && tr.__mv.cab && tr.__mv.cab.br, back = camState.mode === 4 && !followSt && cs.list; // from the rear cab: the red glow of the tail lights on the track
    if (HL) { HL.color.setHex(back ? 0xff2410 : 0xfff4e0); if (back && (nt > 0 || cs.tun)) { const t = cs.list[cs.rv ? 0 : cs.n - 1].holder, k = -hx; t.updateMatrixWorld(true); HL.position.set(k * (CL - .5) / 2, 1.2, 0).applyMatrix4(t.matrixWorld); HL.target.position.set(k * ((CL - .5) / 2 + 60), -2, 0).applyMatrix4(t.matrixWorld); HL.intensity = 30 * Math.max(nt, cs.tun ? 1 : 0) * (hb && !hb[2] ? 0 : 1); } else if (hc && (nt > 0 || cs.tun)) { hc.updateMatrixWorld(true); HL.position.set(hx * (CL - .5) / 2, 1.2, 0).applyMatrix4(hc.matrixWorld); HL.target.position.set(hx * ((CL - .5) / 2 + 120), -2, 0).applyMatrix4(hc.matrixWorld); HL.intensity = (camState.mode === 3 ? 60 : 4) * Math.max(nt, cs.tun ? 1 : 0) * (hb && !hb[1] ? .01 : 1); } else HL.intensity = 0; }
    if (M.vc) M.vc.emissive.setRGB(.2 * nt, .18 * nt, .13 * nt); uPL.value = .3 + .22 * nt; PGL.value = .5 + .1 * nt; uTop.value = nt; uNit.value = nt; realLight(day, nt, ovc, hor, sa); groundInit(renderer, WXU, DET_T); groundFrame({ root, gate: gateAdd, toW, kx: KXF, lat: origin.lat - camera.position.z / ky, lon: origin.lon + camera.position.x / KXF, cam: camera, px: TKU.uPx.value, nt, hr: SK.simSec() / 3600 % 24, hor, top, sun, hide: !!HDN }); if (groundBusy()) DRYMORE = true; aheadFrame({ root, gate: gateAdd, toW, kx: KXF, cam: camera, px: TKU.uPx.value, nt, sun, hemi, det: DET_T, WXU, hide: !!HDN }); if (aheadBusy()) DRYMORE = true; if (HDN) { const k = cl01((HDN.g.position.y + HDN.inn.top - camera.position.y) / 3); sun.intensity *= 1 - .85 * k; hemi.intensity = lerp(hemi.intensity, 2.1, k); PGL.value *= 1 - .8 * k; hemi.color.lerp(_c2.setRGB(1, .98, .94), k); hemi.groundColor.lerp(_c2.setRGB(.55, .52, .48), k); } // lit by the lamps down there
    const st = p.stop ? p.stop : null; if (STL.length) { const ps = st && !followSt ? cs.head : followSt ? cs.head : null;
      for (let i = 0; i < STL.length; i++) { const l = STL[i]; if (ps && nt > 0) { l.position.set(ps[0] + Math.cos(cs.heading) * (i ? 90 : -90), ps[1] + 7, ps[2] + Math.sin(cs.heading) * (i ? 90 : -90)); l.intensity = 30 * nt; } else l.intensity = 0; } } }
  REC.at('鏡頭車內'); // camera
  const head = new THREE.Vector3(...cs.head), back = new THREE.Vector3(-Math.cos(cs.heading), 0, -Math.sin(cs.heading));
  let focus = head.clone().addScaledVector(back, camState.mode >= 3 ? -40 : (window.__fo ?? Math.min(cs.len * .25, 120))); focus.y += 3;
  if (camState.car && camState.mode < 3 && !followSt && cs.list) { const n = cs.list.length, i = carIndex(tr, n, camState.car); if (cs.list[i]) { focus = cs.list[i].holder.position.clone(); focus.y += 2.5; } }
  const crW = crCam(cs, dt); if (crW) focus = crW;
  if (!tgtInit) { tgt.copy(focus); tgtInit = true; } { // the view trails the train by the same distance whatever the frame rate, and one late frame no longer nudges the camera against the train
    const k = (followSt ? followSt.name : tr.id || tr.kana + tr.no) + camState.mode + '|' + camState.car + '|' + !!crW + (SK.rate ? SK.rate() : 1), a = 1 - ez(dt, 4); if (FOL.k !== k || !(dt > 0)) { FOL.k = k; tgt.lerp(focus, 1 - a); }
    else { const lag = 14 / 60 * (1 - a) / dt; _fv.copy(focus).sub(FOL.p); tgt.sub(FOL.p).multiplyScalar(a).addScaledVector(_fv, -lag).add(focus); } FOL.p.copy(focus); }
  heading += (Math.atan2(Math.sin(cs.heading - heading), Math.cos(cs.heading - heading))) * ez(dt, 1.5);
  let yaw = heading + camState.yaw, pitch = camState.pitch, dist = camState.dist;
  if (anim) { if (!anim.h0) { anim.h0 = 1; heading = cs.heading; tgt.copy(head); } const u = Math.min(1, (performance.now() - anim.t0) / anim.dur), e = u < .5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
    const T0 = anim.st ? [camState.yaw, camState.pitch, camState.dist] : PRE[0], y0 = anim.abs, y1 = heading + T0[0]; let dy = Math.atan2(Math.sin(y1 - y0), Math.cos(y1 - y0)); yaw = y0 + dy * e; pitch = 1.52 + (T0[1] - 1.52) * e; dist = Math.exp(Math.log(anim.dist0) + (Math.log(T0[2]) - Math.log(anim.dist0)) * e); if (u >= 1) anim = null; }
  cabOn = !followSt && camState.mode >= 3; if (TUN.grp) TUN.grp.visible = cabOn; if (M.holeM) M.holeM.visible = farMat(M.holeM).visible = !cabOn; /* the dark plug in tunnel mouths is for outside views; in the cab the lined tube takes over, so the train no longer runs into a black wall */ let fv = FT.on ? (camera.aspect < 1 ? 78 : 66) : 45; if (FT.on && !CAB) buildCab('N700S');
  if (cs && cs.key === 'N700S') cabKit(); if (CKIT.k && !flying()) cabSwap(); if (CAB && !cabOn && !FT.on && !flying()) meGet(); if (cabOn) { if (!CAB) buildCab(cs.key); const seatV = camState.mode === 5; if (!seatV) CAB.G.visible = true; if (IN_.G) IN_.G.visible = seatV; if (ICR && !seatV) ICR.g.visible = false;
    const rear = camState.mode === 4, pr = SK.pairNow ? SK.pairNow(tr, p) : null, mcs = pr ? consists.get(pr.mate) : null,
      ccs = mcs && mcs.list && (rear ? pr.lead : !pr.lead) ? mcs : cs, // in a coupled set the cab at that end may be in the other half
      xk = ccs === cs ? 0 : (ccs.n * CL + CPL) / 1000, nC = (!seatV && CAB.ser !== ccs.key && (buildCab(ccs.key), CAB.G.visible = true), ccs.list.length), /* each series has its own cab */ ex = cabEx(ccs.key), tail = !seatV && rear !== !!ccs.rv; /* tail: the set's own rear end, wherever the train is going */ if (!seatV) cabHome(null, tail ? -1 : 1); let h;
    if (seatV) { // inside a car: the passenger's own position and look, in that car's frame; world and saloon share it exactly
      const r = insideFrame(tr, cs, dt, p); h = r.h; endHide(r.inCab ? h : null); camera.position.copy(r.eye); camera.quaternion.copy(r.tq); CAB.qi = null; }
    else { h = ccs.list[tail ? nC - 1 : 0].holder;
    h.updateMatrixWorld(true); endHide(h); // the end car's own body is not drawn round your head: from inside only scraps of it would show
    // the driver's head sits close to the windscreen, so the glass fills most of a phone screen and the track right in front of the nose
    // (what really shows the speed) is in view; on a wide screen a little less. CZ moves the head forward in both the world and the cab model.
    // after looking around, the view drifts back to straight ahead, so the windscreen never stays half off the screen
    if (!ptrs.size && !LEV.drag && !LOOK.on && ZM.L.cab.z < 1.15 && performance.now() - LEV.lookT > (Math.abs(camState.yaw) > .8 || camState.pitch < -.65 ? 9000 : 3500)) { const k = ez(dt, .9); camState.yaw -= camState.yaw * k; camState.pitch -= camState.pitch * k; }
    const port = camera.aspect < 1, cz = cabZoom(), dvK = LEV.k += ((LEV.on ? 1 : 0) - LEV.k) * ez(dt, 4), CZ = cz * ((port ? CABV.zP : CABV.zL) * (1 - dvK) + CABV.dz * dvK), dF = (port ? CABV.dfP - CABV.dfzP * cz : CABV.dfL - CABV.dfzL * cz), CP = (port ? CABV.pP : CABV.pL) * (1 - dvK) + levPitch(dF, CABV.dz * cz) * dvK; // while you drive, the view tips down and opens a little so both handles are in it
    const eye = new THREE.Vector3(tail ? -ex - CZ : ex + CZ, CABY, tail ? CABX : -CABX).applyMatrix4(h.matrixWorld);
    const lookE = new THREE.Euler(camState.pitch + CP, camState.yaw, 0, 'YXZ'), tq = h.getWorldQuaternion(new THREE.Quaternion()).multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), tail ? Math.PI / 2 : -Math.PI / 2)).multiply(new THREE.Quaternion().setFromEuler(lookE));
    camera.position.copy(eye); const lq = new THREE.Quaternion().setFromEuler(lookE); if (!CAB.qi || CAB.qi !== tr || CAB.qt !== tail) { if (CAB.qi === tr && CAB.qt !== tail) cutFade(); camera.quaternion.copy(tq); CAB.qi = tr; CAB.qt = tail; } else { if (LOOK.on && CAB.lq) camera.quaternion.multiply(CAB.lq.invert()).multiply(lq); /* with the mouse, the world outside turns at once with the cab; only the track's shaking is smoothed */ camera.quaternion.slerp(tq, ez(dt, 9)); } CAB.lq = lq; cabCam.position.set(0, 0, -CZ); cabCam.quaternion.setFromEuler(lookE); CAB.me = [camState.yaw, camState.pitch + CP, CZ, LEV.on && !rear]; if (window.__cabPeek) { const k = window.__cabPeek; cabCam.position.set(k[0], k[1], k[2]); cabCam.quaternion.setFromEuler(new THREE.Euler(k[3], k[4] || 0, 0, 'YXZ')); } }
    fv = seatV ? (camera.aspect < 1 ? 78 : 66) : (camera.aspect < 1 ? CABV.fP - CABV.fzP * cabZoom() : CABV.fL - CABV.fzL * cabZoom()) * (1 - LEV.k) + (camera.aspect < 1 ? CABV.dfP - CABV.dfzP * cabZoom() : CABV.dfL - CABV.dfzL * cabZoom()) * LEV.k;
    // tunnel lining around the train, darkness inside, daylight back near the portal ahead
    if (!p.dead) { const far = Math.abs(p.km - TUN.kc); if (TUN.tr !== tr || TUN.org !== origin || far > 1.1) buildTunnel(tr, p.km, cs.n * CL / 1000 + (pr ? (cars(pr.mate) * CL + CPL) / 1000 : 0)); else if (far > .5 || TUNJ) tunnelStep(tr, p.km, cs.n * CL / 1000 + (pr ? (cars(pr.mate) * CL + CPL) / 1000 : 0)); }
    const kmE = seatV && IN_.st ? (cs.rv ? cs.tk + (IN_.st.ci + .5) * CL / 1000 : cs.hk - (IN_.st.ci + .5) * CL / 1000) : rear ? cs.tk - xk : cs.hk + xk, /* from a seat, dark and light come when your own car reaches the portal */ R = p.dead ? null : tunnelAt(kmE), ahead = R ? (rear ? kmE - R.ka : R.kb - kmE) * 1000 : 0, open = R ? (rear ? R.openA : R.openB) : true, lf = R ? .08 + .92 * Math.max(0, Math.min(1, 1 - ahead / 260)) : 1;
    root.visible = froot.visible = !(R && (ahead > 380 || !open)); WXT.inTun = !!R; if (R) { sun.intensity *= lf; hemi.intensity *= lf; rainSeg.visible = false; snowPts.visible = false; }
    const hr = seatV ? !!cs.rv : tail, hh = seatV ? cs.list[hr ? cs.n - 1 : 0].holder : h, fw = new THREE.Vector3(hr ? -1 : 1, -.04, 0).transformDirection(hh.matrixWorld); TUNMAT.uniforms.hlP.value.set(hr ? -(CL - .5) / 2 : (CL - .5) / 2, 1.1, 0).applyMatrix4(hh.matrixWorld); TUNMAT.uniforms.hlD.value.copy(fw);
    TUNMAT.uniforms.hlC.value.setRGB(rear ? .5 : 1, rear ? .03 : 1, rear ? .02 : .97); if (CAB.kit && !cabBr(cabSt())[rear ? 2 : 1]) TUNMAT.uniforms.hlC.value.multiplyScalar(.03); TUNMAT.uniforms.uDay.value = .15 + .85 * day;
    const li = (.25 + .75 * day) * lf; CAB.amb.intensity = seatV ? 1.3 + .25 * li : .72 + .42 * li; CAB.key.intensity = seatV ? .35 + .55 * li : .5 + 1.2 * li; CAB.amb.groundColor.setHex(seatV ? 0xddd8ce : 0x9a9ea3); /* light walls and floor throw the lamps back up at the ceiling */ CAB.lamp.intensity = seatV ? 0 : 1.6 * (1 - li); { const D = window.SKDRV; levLayout(!seatV && camState.mode === 3 && D && D.player() && D.get(tr) === D.player()); } if (seatV && IN_.st) { const S = IN_.st, L = []; for (const j of [S.ci, S.ci - 1, S.ci + 1]) { const I = cs.ins && cs.ins[j]; if (I && I.lit && I.g.parent) L.push({ I, M: I.g.matrix }); } litFrame(L, L.length ? cs.list[S.ci].holder.matrixWorld : null, S.p, dt, lf, 1 - day, !!p.stop); } else liteOff(); cabLevers(tr, dt); if ((!seatV || cabOnFoot) && CAB.gear && !cs.crId) { const c = cabSt(); if (!seatV) { c.turn = 0; if (IN_.msg && performance.now() > IN_.msg.until) { IN_.msg = null; updInsideUI(); } } const E = cabE(c), lit = E ? E.light : c.light; CAB.gear.step(dt, E && !E.aux && c.wip ? { ...c, wip: 0 } : c, () => wcSound('cloth', .5)); CAB.lamp.intensity = seatV ? 0 : lit ? CAB.lamp.intensity : 0; WSU.uMist.value = E ? c.mist || 0 : 0; if (CAB.kit) { const kn = c.kn || [1, 1, 1]; cabPose(dt); cabShine(day, lf, lit ? (seatV ? 1.7 : 1.5 - 1. * li) * [.45, 1, 1.6][kn[2]] : .04, hemi.color, E.ctl ? [.5, 1, 1.5][kn[0]] : .03); const ks = E.ctl ? kn[0] : 9; if (CAB.knS !== ks) { CAB.knS = ks; for (const s of CAB.scr) { if (s.m) s.m.material.color.setScalar(E.ctl ? [.45, 1, 1.35][ks] : .012); } } if (!seatV) { CAB.amb.intensity *= .5 + .5 * li; CAB.key.intensity *= .6 + .4 * li; } } if (!seatV && !lit) CAB.amb.intensity *= .55 + .45 * li; } if (CAB.me) { meCab(dt, ...CAB.me); CAB.me = null; } /* a real cab is lit at night: instruments, desk and handles stay readable */ // the saloon lights stay on, daylight adds a little
    CAB.t += dt; if ((!seatV || cabOnFoot) && CAB.t > .2) { CAB.t0 = Math.min(.5, performance.now() / 1000 - (CAB.tw || 0)); CAB.tw = performance.now() / 1000; CAB.t = 0; const pn = SK.posAt ? SK.posAt(tr, SK.simSec() + 1) : null, dv = window.SKDRV && SKDRV.get(tr), a = dv ? dv.acc : pn ? pn.kmh - p.kmh : 0; CAB.acc += (a - CAB.acc) * .6; cabScreens(tr, p, CAB.acc, cs.line); } }
  else { root.visible = froot.visible = true; endHide(null); if (LEV.on) levLayout(false); CAB && (CAB.qi = null); }
  fv += speedFov(dt, p, fv); fv = zmFov(fv, dt); if (Math.abs(camera.fov - fv) > .01) { camera.fov = fv; camera.updateProjectionMatrix(); } if (cabCam) { cabCam.fov = fv; cabCam.aspect = camera.aspect; cabCam.updateProjectionMatrix(); }
  if (cabCam) { const n = FT.on ? .12 : .03, far = FT.on ? camera.far : 80; if (cabCam.near !== n || cabCam.far !== far) { cabCam.near = n; cabCam.far = far; cabCam.updateProjectionMatrix(); } } // on the platform both pictures share one depth
  if (cabOn) { }
  else if (FT.on) footFrame(dt, day);
  else { litAhead(); const cp = new THREE.Vector3(tgt.x + Math.cos(yaw) * Math.cos(pitch) * dist, tgt.y + Math.sin(pitch) * dist, tgt.z + Math.sin(yaw) * Math.cos(pitch) * dist);
    const [gl, go] = fromW(cp.x, cp.z), gh = Math.max(0, groundAt(gl, go)) + 6; if (cp.y < gh) cp.y = gh; camera.position.copy(cp); camera.lookAt(tgt); }
  if (cabOn && camState.mode === 5) crInside(tr);
  crashFrame(dt); speedFx(cs, p);
  REC.at('雨雪'); // rain, snow and the sun, now that the camera is placed (they hide inside tunnels)
  { const nt0 = night; const tun = cabOn && WXT.inTun, carH = cabOn && camState.mode === 5 && IN_.st && IN_.st.cs === cs && cs.list[IN_.st.ci] ? cs.list[IN_.st.ci].holder : null, dl = .35 + .65 * day;
    const rearV = cabOn && camState.mode === 4, roof = (raining || snowing) && !tun && !FT.on && cs.head && roofAt(camera.position.x, camera.position.z) ? { p: _rp.set(camera.position.x, cs.head[1], camera.position.z), h: cs.heading || 0 } : null; /* looking back from the rear cab the rain is seen nearly as it falls: drops carried almost with the train never seem to fly up */
    if (carH) carH.updateMatrixWorld(true); rainFrame(rainSeg, !!raining && !tun, dt, carH, (W && W.precipitation) || 1.2, _rc.copy(hor).multiplyScalar(1.35).addScalar(.03 + .05 * nt0), cabOn, rearV ? .95 : 0, roof);
    const fc = camState.mode === 5 && cabOnFoot && CAB && CAB.kit && IN_.st; if (cabOn && (camState.mode !== 5 || fc) && CAB) wsFrame(dt, raining && !tun && !roof ? (W && W.precipitation) || 1.2 : snowing && !tun ? .3 : 0, p.kmh || 0, _c2.copy(_c1).multiplyScalar(tun ? .12 : 1), snapS, fc ? (fc.ci !== 0) !== !!cs.rv : camState.mode === 4, tun); snowFrame(snowPts, !!snowing && !tun, dt, carH, sfk, _c1.copy(hor).multiplyScalar(1.5).addScalar(.02 + .05 * nt0), cabOn, roof);
    if (cabOn && camState.mode === 5) glassFrame(dt, true, snowing, raining, W, p.kmh || 0, _c2.copy(_c1).multiplyScalar(tun ? .12 : 1), snapS); dustFrame(cs, p, dt, _c1.multiplyScalar(.8)); flashFrame(dt, tun, day);
    const clear = !raining && !snowing && !(W && (W.weather_code === 45 || W.weather_code === 48)) ? Math.max(0, 1 - cl * 1.15) : 0, sdir = sunDir(p.ll[0], p.ll[1]);
    if (SUNSP) { const vis = clear * Math.max(0, Math.min(1, (sa + 1.5) / 4)) * (tun ? 0 : 1); SUNSP.visible = vis > .02;
      if (SUNSP.visible) { SUNSP.position.copy(camera.position).addScaledVector(sdir, 15000); SUNSP.scale.setScalar(15000 * (sa < 10 ? .42 : .34)); SUNSP.material.opacity = vis; SUNSP.material.color.set(sa < 6 ? 0xffc890 : sa < 14 ? 0xffe6c0 : 0xffffff); } }
    WXT.inTun = false; }
  if (DRYON) { draw(); return; }
  REC.at('介面'); // HUD
  if (rainSeg && rainSeg.near) rainSeg.near.visible = !(FT.on && FT.roof); // under the platform roof it stays dry
  txt(hud.querySelector('.st'), FT.here ? footLine() : followSt ? `附近列車 ${near.length} 班｜${LOOK.mouse ? '滑鼠旋轉／滾輪縮放／按住 Shift 移動' : '單指旋轉／雙指縮放、移動、轉向'}` : p.dead ? (p.svc === 'park' ? `停放中｜${p.dn}` : `${p.kmh} km/h｜回送｜${p.svc === 'in' ? '往 ' : '從 '}${p.dn}`) : `${p.kmh} km/h｜${p.stop ? '停靠 ' + p.stop : '開往 ' + (p.ni != null ? tr.st[p.ni][0] : '')}${cs.tun ? '｜隧道中' : wxShort()}`);
  txt(hud.querySelector('.tm'), SK.hm(SK.simSec())); updTB(); sndFrame(followSt ? null : cs, followSt ? null : p, near, raining); txt(hud.querySelector('.wx'), wxLabel()); if (performance.now() - wxChk > 1000) { wxChk = performance.now(); if (origin) weather(p.ll[0], p.ll[1]); }
  draw(); SKPERF.drawn(t, true);
}
function onResize() { const w = el.clientWidth, h = LEV.H = el.clientHeight; renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix(); layTop(); }
const MODES = ['空拍', '追車', '側拍', '駕駛室', '車尾駕駛室', '車廂內'], PRE = [[2.6, .62, 520], [Math.PI, .14, 70], [Math.PI / 2, .05, 30], [0, 0, 0], [0, 0, 0], [0, 0, 0]];
// JR car numbers: Tokaido/Sanyo/Kyushu/Nishi-Kyushu have car 1 at the west end (Hakata, Kagoshima, Nagasaki side); the other lines have car 1 at the Tokyo end.
// Line km grows away from Tokyo on every line, so a train running +km is a down train.
function carIndex(tr, n, no) { const cs = consists.get(tr), west = cs && /^(tokaido|sanyo|kyushu|nishi)$/.test(cs.line || ''), down = cs ? cs.down !== false : true;
  const headIsOne = west ? down : !down; return headIsOne ? no - 1 : n - no; }
function updCarUI() { const c = hud.querySelector('.cars'); if (!c) return; c.hidden = !!followSt || camState.mode === 3 || camState.mode === 4; const n = followTr && consists.get(followTr) ? consists.get(followTr).list.length : 0; hud.querySelector('.cn').textContent = camState.car ? `${camState.car} 號車（共 ${n} 節）` : '全編成'; }
function stepCar(d) { const cs = followTr && consists.get(followTr); if (!cs) return; const n = cs.list.length; let c = (camState.car || 0) + d; if (c > n) c = 0; if (c < 0) c = n; if (camState.mode === 5) { if (c < 1) c = d > 0 ? 1 : n; } camState.car = c; if (c && camState.mode < 3) { camState.dist = Math.min(camState.dist, 70); } updCarUI(); }
const md8 = ds => ds.replace(/^(\d+)-0?(\d+)-0?(\d+)$/, '$1/$2/$3');
function updTB() { if (!SK.rate) return; const r = SK.rate(), lv = SK.isLive(), dy = SK.dayOff(), k = r + '|' + lv + '|' + SK.ds() + dy; if (updTB.k === k) return; updTB.k = k; const tb = hud.querySelector('.tb3'); setIco(tb.querySelector('.pp'), r === 0 ? 'play' : 'pause'); tb.querySelector('.pp').setAttribute('aria-label', r === 0 ? '繼續' : '暫停');
  tb.children[0].setAttribute('aria-pressed', r < 0); tb.children[2].setAttribute('aria-pressed', r > 1);
  const md = hud.querySelector('.md'); md.classList.toggle('x', !lv); md.textContent = lv ? 'LIVE' : r === 0 ? '暫停' : r < 0 ? '倒轉 ' + (-r) + '×' : r === 1 ? (dy ? md8(SK.ds()) : '指定時間') : r + '× 快轉'; txt(tb.querySelector('.dt'), '日期 ' + md8(SK.ds())); }
function setMode(m) { camState.mode = m; [camState.yaw, camState.pitch, camState.dist] = PRE[m]; if (camState.car && m < 3) camState.dist = Math.min(camState.dist, 70); ZM.d0 = camState.dist; ZM.L.out.z = 1; hud.querySelector('.cam').textContent = '視角：' + MODES[m]; if (m === 5) { IN_.st = null; IN_.keys.clear(); } updCarUI(); updInsideUI(); if (CRX.cam) { CRX.cam.mode = -1; } }
// icons drawn as lines in the text colour, so every button in the 3D view looks like one set
const ico = (d, f = '') => `<svg viewBox="0 0 24 24" aria-hidden="true">${d ? `<path d="${d}"/>` : ''}${f ? `<path class="f" d="${f}"/>` : ''}</svg>`;
const ICO = { more: ico('', 'M5 10a2 2 0 1 0 0 4 2 2 0 0 0 0-4zm7 0a2 2 0 1 0 0 4 2 2 0 0 0 0-4zm7 0a2 2 0 1 0 0 4 2 2 0 0 0 0-4z'), rew: ico('', 'M12 5v14L3 12zm9 0v14l-9-7z'), ff: ico('', 'M3 5l9 7-9 7zm9 0l9 7-9 7z'), play: ico('', 'M7 4l13 8-13 8z'), pause: ico('', 'M6 4h4v16H6zm8 0h4v16h-4z'),
  snd: ico('M15.5 8.5a5 5 0 0 1 0 7M18.5 5.5a9 9 0 0 1 0 13', 'M3 9h4l5-4.5v15L7 15H3z'), mute: ico('M16 9.5l5 5m0-5l-5 5', 'M3 9h4l5-4.5v15L7 15H3z'), set: ico('M10.0 5.3L10.4 2.5L13.6 2.5L14.0 5.3L15.3 5.8L17.5 4.2L19.8 6.5L18.2 8.7L18.7 10.0L21.5 10.4L21.5 13.6L18.7 14.0L18.2 15.3L19.8 17.5L17.5 19.8L15.3 18.2L14.0 18.7L13.6 21.5L10.4 21.5L10.0 18.7L8.7 18.2L6.5 19.8L4.2 17.5L5.8 15.3L5.3 14.0L2.5 13.6L2.5 10.4L5.3 10.0L5.8 8.7L4.2 6.5L6.5 4.2L8.7 5.8zM12 9a3 3 0 1 0 0 6 3 3 0 0 0 0-6z'),
  crash: ico('', 'M12.0 1.5L13.6 7.7L17.1 5.9L16.0 9.7L22.3 10.2L16.5 12.8L18.9 16.0L15.0 15.5L15.6 21.9L12.0 16.6L9.3 19.5L9.0 15.5L2.9 17.3L7.5 12.8L4.1 10.6L8.0 9.7L5.3 4.0L10.4 7.7z'), lever: ico('M12 15V9M5 20h14M8 20a4 4.5 0 0 1 8 0', 'M12 2.5a3.200 3.200 0 1 0 0 6.400 3.200 3.200 0 0 0 0-6.400z') };
const setIco = (b, k) => { if (b && b.dataset.i !== k) { b.dataset.i = k; b.innerHTML = ICO[k]; } };
// the bars at the top: name and clock, the driving strip right under it (beside it on a wide screen), then the tools when they are open.
// --th tells everything below where the free picture starts
let trayOn = false; const layV = {};
function layTop() { if (!hud || !el.classList.contains('on')) return; const W = el.clientWidth, t = hud.querySelector('.t3'), tr = hud.querySelector('.tb3'), dp = document.querySelector('#drv.on .dp'), wide = W >= 700, xl = W >= 1100, set = (k, v) => { if (layV[k] !== v) { layV[k] = v; document.documentElement.style.setProperty(k, v + 'px'); } };
  el.classList.toggle('wd', wide); el.classList.toggle('xl', xl); hud.classList.toggle('dv', !!dp); hud.classList.toggle('jr', !!dp && !!(window.SISET && window.SISET.drvL)); document.body.classList.toggle('dvw', wide); const op = xl || trayOn; tr.classList.toggle('op', op); hud.querySelector('.mo').setAttribute('aria-expanded', op);
  const a = t.getBoundingClientRect(); set('--dpt', wide ? a.top : a.bottom - 1); set('--dpl', wide ? a.right + 6 : a.left); set('--dph', wide ? a.height : 0);
  const b = Math.max(a.bottom, dp ? dp.getBoundingClientRect().bottom : 0); const fl = window.SISET && window.SISET.fps ? 17 : 0; set('--fpt', b + 3); // the fps line, when it is on, has its own row here
  set('--ty', xl ? a.top : b + 6 + (fl && fl - 1)); set('--th', op && !xl ? tr.getBoundingClientRect().bottom : b + fl);
  LEV.res = el.clientHeight - hud.querySelector('.b3').getBoundingClientRect().top; }
window.__3dLay = layTop;
// ---------- zoom ----------
// Pinch or wheel, in every 3D view. Inside (driving, cab, walking, seated, the rooms) it works like a lens: the way you look is magnified or widened and you stay where you are.
// Outside it moves the camera nearer or further, and past the nearest place it goes on as a lens. A small button shows how far you are zoomed and takes you back to 1x.
// c follows z over a few frames; one lens for the seats and rooms, one for the cab, one for outside
const ZLO = .65, ZHI = 8, ZM = { L: { cab: { z: 1, c: 1 }, car: { z: 1, c: 1 }, out: { z: 1, c: 1 } }, d0: 0 };
const zmIn = () => (!followSt || FT.on) && camState.mode >= 3, zmOf = () => ZM.L[followSt && !FT.on || camState.mode < 3 ? 'out' : camState.mode === 5 ? 'car' : 'cab'], zmNear = () => followSt ? 8 : 25;
// one number for the whole range of the view you are in, bigger = closer
const zmGet = () => zmIn() ? zmOf().z : zmOf().z / camState.dist;
function zmSet(v) { const q = zmOf(); if (!(v > 0)) return; if (zmIn()) { v = Math.max(ZLO, Math.min(ZHI, v)); q.z = Math.abs(v - 1) < .03 ? 1 : v; } else { const d = 1 / v, lo = zmNear(); camState.dist = Math.max(lo, Math.min(4000, d)); q.z = d < lo ? Math.min(ZHI, lo / d) : 1; } LEV.lookT = performance.now(); }
function zmHome() { const q = zmOf(); q.z = 1; if (zmIn()) { if (camState.mode !== 5) LEV.lookT = -1e9; } else if (ZM.d0) camState.dist = ZM.d0; }
// this frame's lens on top of the view's own field of view
function zmFov(fv, dt) { const q = zmOf(); for (const k in ZM.L) if (ZM.L[k] !== q) ZM.L[k].c = ZM.L[k].z; const r = Math.log(q.z / q.c); q.c = Math.abs(r) < 1e-3 ? q.z : q.c * Math.exp(r * ez(dt, 16)); zmTip(q); return q.c === 1 ? fv : Math.min(108, 2 / R2 * Math.atan(Math.tan(fv * R2 / 2) / q.c)); }
const zmLook = () => 1 / Math.max(1, zmOf().c); // zoomed in, the same finger or hand movement turns the view less, so what you look at stays under it
function zmTip(q) { const b = hud && hud.querySelector('.zm'); if (!b) return; const v = zmIn() ? q.z : (ZM.d0 || camState.dist) / camState.dist * q.z, on = zmIn() ? Math.abs(v - 1) > .02 : !anim && !CRX.cam && Math.abs(Math.log(v)) > .3; if (b.hidden === on) { b.hidden = !on; hud.classList.toggle('zmd', on); } if (on) txt(b.firstElementChild, (v < 9.95 ? v.toFixed(1) : Math.round(v)) + '×'); }
window.__zm = () => ({ v: zmOf(), two: !!ZM.two }); // tests
// ---------- mouse look on a computer ----------
// The mouse turns the view by itself, no button held. The browser hands the mouse over (pointer lock) only after a click or a key, so opening
// the 3D view asks at once and a click on the picture asks again; the right button or Esc gives the cursor back for the buttons on screen.
// Fingers and pens never come here. Where the browser refuses, dragging works as it always did.
const LOOK = { on: false, mouse: matchMedia('(hover: hover) and (pointer: fine)').matches, ask: 0, off: -1e9, no: false, bad: 0, x: 0, y: 0, m: 0, acc: 0, pend: null, t: 0, k: '' };
const lookBusy = () => !!document.querySelector('#sett.on,#dt.on,#sgo.on,#drv .sum.on,#dspBang.on'); // a window that needs the cursor
const lookMid = () => { const r = cv3.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; };
function lookOn() { if (!cv3 || LOOK.on || LOOK.no || !LOOK.mouse || (LOOK.ask && performance.now() - LOOK.ask < 1500) || !el.classList.contains('on') || lookBusy()) return; if (!cv3.requestPointerLock) { LOOK.no = true; return; }
  LOOK.ask = performance.now(); try { const r = cv3.requestPointerLock(); if (r && r.catch) r.catch(() => { }); } catch (e) { lookFail(); } }
function lookOff() { if (document.pointerLockElement) document.exitPointerLock(); }
function lookFail() { if (!LOOK.ask) return; LOOK.ask = 0; const w = performance.now() - LOOK.off, q = LOOK.pend; LOOK.pend = null;
  if (w < 1600) { setTimeout(() => { if (!ptrs.size && !LEV.drag && cv3.matches(':hover')) lookOn(); }, 1650 - w); return; } // right after Esc the browser makes you wait a moment
  if (LOOK.click) { LOOK.no = ++LOOK.bad > 1; if (q) { if (walking()) insideTap(...q); else if (!followSt) cabTap(...q); } } lookTip(); }
function lookChange() { const on = !!cv3 && document.pointerLockElement === cv3; LOOK.ask = 0; LOOK.pend = null; if (on === LOOK.on) return; LOOK.on = on; LOOK.t = performance.now();
  if (on) { LOOK.bad = 0; ptrs.clear(); pinch = null; tap = null; if (!el.classList.contains('on') || lookBusy()) lookOff(); } else { LOOK.off = LOOK.t; tap = null; if (LEV.drag) { LEV.drag = null; LEV.id = null; } } lookTip(); }
// the same turn for the same hand movement at any frame rate: every movement counts once, whatever is on screen
function lookBy(dx, dy, shift) { if (anim) return; const kx = lookX(), ky = lookY(); LEV.lookT = performance.now();
  if (walking()) { const S = eyeS(); if (!S) return; if (IN_.look) { if ((LOOK.acc += Math.abs(dx) + Math.abs(dy)) < 60) return; IN_.look = null; } LOOK.acc = 0; S.yaw -= dx * .0024 * kx; S.pitch = Math.max(-1.35, Math.min(.9, S.pitch - dy * .0022 * ky)); return; }
  if (!followSt && camState.mode >= 3) { camState.yaw = cabYaw(camState.yaw - dx * .0024 * kx); camState.pitch = cabPitch(camState.pitch - dy * .0022 * ky); return; }
  if (followSt && shift) { panBy(dx, dy); return; }
  const V = CRX.cam, ez0 = V && performance.now() < V.ease; if (ez0 || CRX.back) { if ((LOOK.acc += Math.abs(dx) + Math.abs(dy)) < 90) return; if (V) V.ease = 0; CRX.back = null; } LOOK.acc = 0; // the view turning to a crash is not stopped by a nudge of the mouse
  camState.yaw += dx * .0034 * kx; camState.pitch = Math.max(.03, Math.min(1.45, camState.pitch + dy * .0026 * ky)); }
function lookMove(e) { if (!LOOK.on) return; const dx = e.movementX || 0, dy = e.movementY || 0; if (Math.abs(dx) > 300 || Math.abs(dy) > 300) return; // now and then a browser reports one huge jump that no hand made
  if (LEV.drag) { LOOK.x += dx; LOOK.y += dy; levMove(LOOK.y, LOOK.x); return; } LOOK.m += Math.abs(dx) + Math.abs(dy); lookBy(dx, dy, e.shiftKey); }
function lookDown(e) { if (e.button === 2) { lookOff(); return; } if (e.button) return; const [x, y] = lookMid(), w = levHit(x, y); LOOK.x = x; LOOK.y = y; LOOK.m = 0;
  if (w && levStart(w, y, x)) { LEV.id = e.pointerId; return; } tap = { x, y, t: performance.now(), id: e.pointerId }; }
// the line that says how to turn and how to get the cursor back, and the dot in the middle that the left button works on
function lookTip() { if (!hud) return; const q = hud.querySelector('.mt'), d = hud.querySelector('.dot'), now = performance.now(), m = followSt && !FT.on ? 0 : camState.mode; if (LOOK.on && lookBusy()) lookOff();
  const k = !LOOK.mouse ? '' : LOOK.on ? (now - LOOK.t > 9000 ? 'mini' : m === 5 ? 'car' : m === 3 ? 'cab' : 'view') : LOOK.no ? 'no' : 'free'; q.hidden = !k; q.classList.toggle('mini', k === 'mini'); d.hidden = !(LOOK.on && (m === 3 || m === 5));
  if (k) txt(q, { mini: '右鍵 叫回游標・V 換視角', car: '滑鼠轉頭・滾輪放大縮小，Z 還原・左鍵按中間白點對準的東西・右鍵或 Esc 叫回游標・V 換視角', cab: '滑鼠轉頭・滾輪放大縮小，Z 還原・白點對準桿子按住左鍵就能拉・右鍵或 Esc 叫回游標・V 換視角', view: '滑鼠轉視角・滾輪放大縮小，Z 還原・右鍵或 Esc 叫回游標・V 換視角', no: '這個瀏覽器不能鎖定滑鼠，按住左鍵拖曳來轉視角', free: '點一下畫面，滑鼠移動就會轉視角' }[k]);
  if (!d.hidden) { const [x, y] = lookMid(); d.classList.toggle('hot', !!(LEV.drag || (m === 5 ? insideTap(x, y, true) : (m === 3 && levHit(x, y)) || cabTap(x, y, true)))); } }
document.addEventListener('pointerlockchange', lookChange); document.addEventListener('pointerlockerror', lookFail);
for (const t of ['pointerdown', 'pointermove']) addEventListener(t, e => { const m = e.pointerType === 'mouse'; if (m !== LOOK.mouse) { LOOK.mouse = m; lookTip(); } }, true);
window.__look = LOOK; // tests
function init() {
  if (!GLOK) throw new Error('WebGL 無法使用');
  el = document.createElement('div'); el.id = 'v3d'; el.innerHTML = `<canvas></canvas><div class="h3"><div class="t3"><div class="tl"><div class="l1"><b class="nm"></b><small class="sr"></small></div><div class="st"></div></div><button class="tc" aria-label="時間、天氣、音效和設定"><b class="tm"></b><span class="md"></span></button><button class="mo" aria-label="時間、天氣、音效和設定" aria-expanded="false">${ICO.more}</button></div><div class="ld"></div><div class="tb3"><button data-r="-60" aria-label="倒轉">${ICO.rew}</button><button class="pp" aria-label="暫停">${ICO.pause}</button><button data-r="60" aria-label="快轉">${ICO.ff}</button><button class="lv">現在</button><button class="dt" aria-label="日期和時間"></button><button class="sv snb">看雪景</button><button class="wx" aria-label="切換天氣"></button><button class="snd" aria-label="音效"></button><button class="set" aria-label="設定">${ICO.set}</button></div>
  <div class="fd3"></div><div class="cars"><button class="cp" aria-label="前一節">◀</button><button class="cn">全編成</button><button class="cx" aria-label="後一節">▶</button></div><button class="sit" hidden>坐下</button><button class="lk" hidden>上鎖</button><div class="sp" hidden><button class="spt" aria-expanded="false">座椅</button><div class="spl"></div></div><div class="wcp" hidden><button data-a="wash">洗手</button><button data-a="loo">坐下</button><button data-a="oshiri">おしり</button><button data-a="bidet">ビデ</button><button data-a="stop">止</button><button data-a="flush">沖水</button><button data-a="sos">非常按鈕</button></div><div class="joy" hidden aria-label="移動搖桿"><i></i><em>快走</em></div><button class="cr" hidden aria-pressed="false"><span>蹲下</span><kbd>X</kbd></button><button class="zm" hidden aria-label="回到正常大小"><b></b><span>還原</span></button><div class="ih" hidden></div><div class="ask" role="alertdialog" aria-label="站務員" hidden><p></p><button data-k="ok"><kbd>1</kbd><span>我沒事，謝謝</span></button><button data-k="help"><kbd>2</kbd><span>請幫我開門</span></button></div><div class="mt" hidden></div><i class="dot" hidden></i><div class="b3"><button class="cam">視角：空拍</button><button class="drv" hidden></button><button class="wt" hidden>等下一班</button><button class="pf" hidden>換月台</button><button class="cl">回到地圖</button></div><div class="nt" role="button" aria-label="資料來源"><span class="ns">© OpenStreetMap・國土地理院・PLATEAU ⓘ</span><span class="nl">地面：國土地理院航空照片｜建築道路：© OpenStreetMap／OpenFreeMap、國土交通省 PLATEAU｜天氣：Open-Meteo｜積雪、氣溫：氣象廳 1991–2020 年平均與AMeDAS 觀測（站間為推估）｜上下車人數：國土數值情報（駅別乗降客数）｜延誤：JR東海「東海道新幹線旅客案内」｜高架與隧道依地形推算</span></div></div>`;
  document.body.appendChild(el); cv3 = el.querySelector('canvas'); hud = el.querySelector('.h3');
  let cvo = cv3; if (SKCLK.want()) try { cvo = cv3.transferControlToOffscreen(); cvo.style = {}; SKCLK.off = true; SKCLK.busy = gpuBusy; } catch (e) { cvo = cv3; SKCLK.off = false; }
  // the picture is never see-through: pixels the graphics chip leaves empty must not let the blue of the page behind shine through, and the browser need not blend it
  let gl2 = null; try { gl2 = cvo.getContext('webgl2', { alpha: false, depth: true, stencil: true, antialias: true, premultipliedAlpha: true, preserveDrawingBuffer: false, powerPreference: 'default' }); } catch (e) { }
  renderer = new THREE.WebGLRenderer({ canvas: cvo, antialias: true, alpha: false, ...(gl2 ? { context: gl2 } : {}) }); initLite(renderer); PARC = renderer.extensions.has('KHR_parallel_shader_compile'); netFit(); renderer.setOpaqueSort(byProgram); { const sm = renderer.shadowMap, f = sm.render; sm.render = function (...a) { const o = REC.at('影子'); if (SHC.on && a[0].length === 1 && a[0][0] === sun && (this.autoUpdate || this.needsUpdate)) footShadow(this, f, a); else f.apply(this, a); REC.at(o); }; } renderer.debug.checkShaderErrors = !!window.__glerr; /* asking for each program's error text makes the page wait for the graphics chip */ renderer.setClearColor(0x9cc3e6); renderer.clear(); fineInit(renderer); renderer.setPixelRatio(Math.min(1.75, devicePixelRatio || 1)); hwShadows(); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
  scene = new THREE.Scene(); scene.fog = new THREE.FogExp2(0xbcd4ea, 0.00012); farScene = new THREE.Scene(); farScene.fog = scene.fog; froot = new THREE.Group(); farScene.add(froot); renderer.autoClear = false; camera = new THREE.PerspectiveCamera(45, 1, 1, 30000);
  root = new THREE.Group(); scene.add(root); for (const o of [scene, farScene, root, froot]) o.matrixAutoUpdate = false; scene.matrixWorldAutoUpdate = farScene.matrixWorldAutoUpdate = false; // brought up to date once per frame, in draw()
  HL = new THREE.SpotLight(0xfff4e0, 0, 420, .3, .6, 1); HL.castShadow = false; scene.add(HL, HL.target); STL = [0, 1].map(() => { const l = new THREE.PointLight(0xfff0d8, 0, 160, 1.2); scene.add(l); return l; });
  CRX.light = new THREE.PointLight(0xff7a2a, 0, 140, 1.6); scene.add(CRX.light);
  hemi = new THREE.HemisphereLight(0xdfefff, 0x3a4a30, .9); scene.add(hemi); fhemi = hemi.clone(); fsun = new THREE.DirectionalLight(0xffffff, 2); farScene.add(fhemi, fsun, fsun.target);
  sun = new THREE.DirectionalLight(0xffffff, 2); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); const sc = sun.shadow.camera; sc.left = -260; sc.right = 260; sc.top = 260; sc.bottom = -260; sc.near = 10; sc.far = 1600; sunShadow(2048); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.8; scene.add(sun, sun.target); RU.ok = renderer.capabilities.isWebGL2; RU.gate = gateAdd;
  waterMesh = new THREE.Mesh(new THREE.PlaneGeometry(60000, 60000), seaPatch(new THREE.MeshLambertMaterial({ color: 0x254f58, transparent: true, opacity: .62 }), WXU, DET_N, true)); waterMesh.rotation.x = -Math.PI / 2; waterMesh.position.y = -1; farScene.add(waterMesh); nearWater = new THREE.Mesh(new THREE.PlaneGeometry(5200, 5200), seaPatch(new THREE.MeshLambertMaterial({ color: 0x254f58, transparent: true, opacity: .62 }), WXU, DET_N)); nearWater.rotation.x = -Math.PI / 2; root.add(nearWater);
  rainSeg = makePrecip(); snowPts = makeSnow(); scene.add(rainSeg, snowPts); makeSun(); makeSky(); makeDust(); gateAdd(scene); gateAdd(farScene);
  hud.querySelector('.wx').onclick = () => { const M = SK.WXM; SK.setWxMode(M[(M.indexOf(SK.wxMode()) + 1) % M.length]); hud.querySelector('.wx').textContent = wxLabel(); };
  const tb = hud.querySelector('.tb3'); tb.onclick = e => { const b = e.target.closest('button'); if (b && b.classList.contains('snd')) { try { localStorage.setItem('si_snd', SND.on ? '0' : '1'); } catch (er) { } sndToggle(!SND.on); return; } if (b && b.classList.contains('dt')) { IN_.keys.clear(); IN_.joy = [0, 0]; window.openDate && window.openDate(); return; } if (b && b.classList.contains('sv')) { window.snowView && window.snowView(); return; } if (b && b.classList.contains('set')) { IN_.keys.clear(); IN_.joy = [0, 0]; if (window.openSettings) window.openSettings(); return; } if (!b || !SK.setRate) return; const r = SK.rate();
    if (b.classList.contains('pp')) SK.setRate(r === 0 ? 1 : 0); else if (b.classList.contains('lv')) SK.goLive(); else { const d = +b.dataset.r, seq = d < 0 ? [-60, -300] : [10, 60, 300], i = seq.indexOf(r); SK.setRate(seq[(i + 1) % seq.length]); } updTB(); };
  hud.querySelector('.cl').onclick = close3D; hud.querySelector('.drv').onclick = toggleDrive; hud.querySelector('.nt').onclick = e => e.currentTarget.classList.toggle('open'); setIco(hud.querySelector('.snd'), SND.on ? 'snd' : 'mute'); hud.querySelector('.mo').onclick = hud.querySelector('.tc').onclick = () => { trayOn = !trayOn; if (!trayOn) { const m = hud.querySelector('.crm'); if (m) m.hidden = true; const c = hud.querySelector('.crb'); if (c) c.setAttribute('aria-expanded', 'false'); } layTop(); }; hud.querySelector('.cp').onclick = () => stepCar(-1); hud.querySelector('.cx').onclick = () => stepCar(1); hud.querySelector('.cn').onclick = () => { camState.car = 0; updCarUI(); }; hud.querySelector('.wt').onclick = footWait; hud.querySelector('.pf').onclick = footOther; hud.querySelector('.cam').onclick = () => { if (FT.here) footCam(); else if (followSt) { const P = [[2.2, .55, 420, '空拍'], [1.6, .12, 160, '月台'], [2.6, .9, 1100, '全景']], i = ((camState.si || 0) + 1) % 3; camState.si = i; [camState.yaw, camState.pitch, camState.dist] = P[i]; ZM.d0 = camState.dist; ZM.L.out.z = 1; hud.querySelector('.cam').textContent = '視角：' + P[i][3]; } else setMode((camState.mode + 1) % MODES.length); };
  addEventListener('resize', () => { if (el.classList.contains('on')) { onResize(); layTop(); } });
  // inside a car: sit/stand button, on-screen stick, keys
  hud.querySelector('.sit').onclick = insideAct; hud.querySelector('.cr').onclick = toggleDown; hud.querySelector('.lk').onclick = toggleLock; hud.querySelectorAll('.wcp button').forEach(b => { b.onclick = () => wcAct(b.dataset.a); }); hud.querySelectorAll('.ask button').forEach(b => { b.onclick = () => CREW.answer(b.dataset.k); });
  { const J = hud.querySelector('.joy'), knob = J.querySelector('i'); let jid = null; const jset = e => { const r = J.getBoundingClientRect(), R = r.width / 2; let x = (e.clientX - r.left - R) / R, y = (e.clientY - r.top - R) / R; const L = Math.hypot(x, y), run = L > (IN_.run ? .84 : .98); if (L > 1) { x /= L; y /= L; } IN_.joy = [x, y]; if (run !== !!IN_.run) { IN_.run = run; J.classList.toggle('run', run); if (run) buzz(10); } const k = R * (run ? .72 : .55); knob.style.transform = `translate(${x * k}px,${y * k}px)`; }; // pushed right to the edge you hurry, eased back a little you walk again
    J.addEventListener('pointerdown', e => { jid = e.pointerId; J.setPointerCapture(jid); jset(e); e.stopPropagation(); }); J.addEventListener('pointermove', e => { if (e.pointerId === jid) jset(e); });
    const jend = e => { if (e.pointerId !== jid) return; jid = null; IN_.joy = [0, 0]; IN_.run = false; J.classList.remove('run'); knob.style.transform = ''; }; J.addEventListener('pointerup', jend); J.addEventListener('pointercancel', jend); }
  const KEYS = ['w', 'a', 's', 'd', 'arrowup', 'arrowdown', 'arrowleft', 'arrowright', 'shift'];
  addEventListener('keydown', e => { if (!el.classList.contains('on') || !walking() || /input|textarea|select/i.test((e.target && e.target.tagName) || '')) return; const k = e.key.toLowerCase(); if (KEYS.includes(k)) { IN_.keys.add(k); if (k.startsWith('arrow')) e.preventDefault(); } else if (k === ' ' || k === 'enter') { insideAct(); e.preventDefault(); } else if (k === 'f') { if (FT.here) wcDoor('open'); else { const st = doorNear(IN_.st); if (st) toggleDoor(st); } } else if (k === 'l') toggleLock(); else if (k === 'x') { if (!e.repeat && !e.ctrlKey && !e.metaKey && !e.altKey) toggleDown(); } else if (MVK[k] && !e.repeat && !FT.here) mvDo(MVK[k]); else if ((k === '1' || k === '2') && IN_.ask && !e.repeat) { if (k === '1') CREW.answer('ok'); else if (IN_.ask.help) CREW.answer('help'); } });
  addEventListener('keydown', e => { if (el.classList.contains('on') && !e.repeat && (camState.mode === 3 || camState.mode === 4) && !followSt && e.key.toLowerCase() === 'f' && !/input|textarea|select/i.test((e.target && e.target.tagName) || '')) { leaveSeat(); e.preventDefault(); e.stopImmediatePropagation(); } }, true); // F: leave the driver's seat
  addEventListener('keydown', e => { if (el.classList.contains('on') && !e.repeat && !e.ctrlKey && !e.metaKey && !e.altKey && cabV() && /^[tbgh]$/i.test(e.key) && !lookBusy() && !/input|textarea|select/i.test((e.target && e.target.tagName) || '')) mvDo(e.key.toUpperCase()); }); // things in the cab
  addEventListener('keydown', e => { if (e.key.toLowerCase() === 'z' && !e.repeat && !e.ctrlKey && !e.metaKey && !e.altKey && el.classList.contains('on') && !lookBusy() && !/input|textarea|select/i.test((e.target && e.target.tagName) || '')) zmHome(); }); // Z: back to normal size
  addEventListener('keyup', e => IN_.keys.delete(e.key.toLowerCase())); addEventListener('blur', () => IN_.keys.clear());
  const grab = id => { try { cv3.setPointerCapture(id); } catch (e) { } }; // refused while the mouse is still captured
  hud.querySelector('.zm').onclick = zmHome; hud.querySelector('.spt').onclick = () => { MVP.open = !MVP.open; updInsideUI(); }; hud.querySelector('.spl').onclick = e => { const b = e.target.closest('button'); if (b) mvDo(b.dataset.m); }; cv3.addEventListener('mousedown', e => { if (e.button === 1) { e.preventDefault(); zmHome(); } }); cv3.addEventListener('mousemove', lookMove); cv3.addEventListener('contextmenu', e => e.preventDefault());
  addEventListener('keydown', e => { if (e.key.toLowerCase() === 'v' && !e.repeat && !e.ctrlKey && !e.metaKey && !e.altKey && LOOK.mouse && el.classList.contains('on') && !lookBusy() && !/input|textarea|select/i.test((e.target && e.target.tagName) || '')) hud.querySelector('.cam').click(); });
  // two fingers on the picture: where the pinch starts from. A thumb on the stick or on a handle is not one of them, so you can walk or drive and zoom at the same time.
  // ZM.two: until every finger is off again, nothing here counts as a tap
  const pinchFrom = () => { if (ptrs.size < 2) { pinch = null; return; } const [a, b] = [...ptrs.values()]; ZM.two = true; tap = null; pinch = { d: Math.max(24, Math.hypot(a[0] - b[0], a[1] - b[1])), v: zmGet(), m: [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], ang: Math.atan2(b[1] - a[1], b[0] - a[0]) }; };
  const levTake = q => { clearTimeout(q.t); if (LEV.pend !== q) return; LEV.pend = null; if (levStart(q.w, q.y, q.x)) LEV.id = q.id; };
  cv3.addEventListener('pointerdown', e => { if (e.pointerType === 'touch' && !IN_.touch) { IN_.touch = true; updInsideUI(); } if (LOOK.on) { if (e.pointerType === 'mouse') { lookDown(e); return; } lookOff(); LOOK.skip = e.pointerId; } if (LEV.pend) { const q = LEV.pend; clearTimeout(q.t); LEV.pend = null; ptrs.set(q.id, [q.x, q.y]); } // a second finger right after the first one came down on a handle: that is a pinch, the handle stays where it is
    else if (!ptrs.size && !LEV.drag) { const w = levHit(e.clientX, e.clientY); if (w && e.pointerType === 'touch') { grab(e.pointerId); const q = LEV.pend = { w, id: e.pointerId, x: e.clientX, y: e.clientY, t: setTimeout(() => levTake(q), 180) }; return; } if (w && levStart(w, e.clientY, e.clientX)) { grab(e.pointerId); LEV.id = e.pointerId; return; } } tap = { x: e.clientX, y: e.clientY, t: performance.now(), id: e.pointerId }; if (e.pointerType === 'mouse') { LOOK.click = true; lookOn(); } grab(e.pointerId); ptrs.set(e.pointerId, [e.clientX, e.clientY]); pinchFrom(); });
  cv3.addEventListener('pointermove', e => { if (LOOK.on && e.pointerType === 'mouse') return; if (LEV.drag && e.pointerId === LEV.id) { levMove(e.clientY, e.clientX); return; } if (LEV.pend && LEV.pend.id === e.pointerId) { if (Math.hypot(e.clientX - LEV.pend.x, e.clientY - LEV.pend.y) < 7) return; levTake(LEV.pend); levMove(e.clientY, e.clientX); return; } if (!ptrs.has(e.pointerId)) return; if (LOOK.skip === e.pointerId) { LOOK.skip = null; ptrs.set(e.pointerId, [e.clientX, e.clientY]); return; } /* a finger that ended the capture: its first place is not to be trusted */ LEV.lookT = performance.now(); const q = ptrs.get(e.pointerId), dx = e.clientX - q[0], dy = e.clientY - q[1]; ptrs.set(e.pointerId, [e.clientX, e.clientY]);
    if (ptrs.size === 1 && walking() && eyeS()) { const S = eyeS(); S.yaw += dx * .004 * lookX(); S.pitch = Math.max(-1.35, Math.min(.9, S.pitch - dy * .003 * lookY())); } // inside a car: left/right as before, up/down follows the finger (drag up looks up)
    else if (ptrs.size === 1 && camState.mode >= 3 && !followSt) { camState.yaw = cabYaw(camState.yaw + dx * .004 * lookX()); camState.pitch = cabPitch(camState.pitch + dy * .003 * lookY()); }
    else if (ptrs.size === 1) { if (followSt && e.shiftKey) panBy(dx, dy); else { camState.yaw += dx * .006 * lookX(); camState.pitch = Math.max(.03, Math.min(1.45, camState.pitch + dy * .004 * lookY())); } }
    else if (pinch) { const [a, b] = [...ptrs.values()]; zmSet(pinch.v * Math.max(24, Math.hypot(a[0] - b[0], a[1] - b[1])) / pinch.d);
      if (followSt) { const m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], ang = Math.atan2(b[1] - a[1], b[0] - a[0]); panBy(m[0] - pinch.m[0], m[1] - pinch.m[1]); let da = ang - pinch.ang; da = Math.atan2(Math.sin(da), Math.cos(da)); camState.yaw -= da; pinch.m = m; pinch.ang = ang; } } });
  const up = e => { if (LEV.pend && LEV.pend.id === e.pointerId) { if (e.type === 'pointerup') levTake(LEV.pend); else { clearTimeout(LEV.pend.t); LEV.pend = null; } } if (e.pointerId === LEV.id) { LEV.drag = null; LEV.id = null; return; } if (LOOK.on && e.pointerType === 'mouse') { const q = tap; tap = null; if (q && q.id === e.pointerId && e.button === 0 && LOOK.m < 14 && performance.now() - q.t < 450) { if (walking()) insideTap(q.x, q.y); else if (!followSt) cabTap(q.x, q.y); } return; }
    if (tap && tap.id === e.pointerId && e.type === 'pointerup' && ptrs.size === 1 && !ZM.two && Math.hypot(e.clientX - tap.x, e.clientY - tap.y) < 8 && performance.now() - tap.t < 450 && (walking() || cabV() && !followSt)) { if (LOOK.ask) LOOK.pend = [e.clientX, e.clientY]; else if (walking()) insideTap(e.clientX, e.clientY); else cabTap(e.clientX, e.clientY); } tap = null; ptrs.delete(e.pointerId); pinchFrom(); if (!ptrs.size) ZM.two = false; }; cv3.addEventListener('pointerup', up); cv3.addEventListener('pointercancel', up);
  crInit();
  cv3.addEventListener('wheel', e => { e.preventDefault(); zmSet(zmGet() * Math.exp(-Math.max(-240, Math.min(240, e.deltaY * (e.deltaMode ? 33 : 1))) * (e.ctrlKey ? .01 : .0012))); /* ctrl: a pinch on a laptop's touch pad */ }, { passive: false });
}
function open3D(tr, opt = {}) { footEnd(); camState.car = 0; { const DR = window.SKDRV; if (DR && DR.player() && DR.get(tr) !== DR.player()) DR.release(DR.player().tr); } if (SND.on) { try { sndInit(); SND.ctx.resume(); } catch (e) { } }
  if (!el) init(); window.__3don = true; followTr = tr; prewarmTr = null; DRY = null; clearInterval(prewarmT); tgtInit = false; if (!tr.path) SK.build(tr); el.classList.add('on'); onResize();
  hud.querySelector('.nm').textContent = `${tr.kana} ${tr.no}號`; hud.querySelector('.sr').textContent = (SK.SERIES[tr.ser] || SK.SERIES.N700S).label + `・${cars(tr)} 節`;
  loadHands(); folkStart(); seatsOf(tr); QUIET = performance.now() + 9000; window.__fly = performance.now() + 3200; // normally built just before the view opens, so stepping into the cab later doesn't stop the picture
  setMode(0); for (const k in ZM.L) ZM.L[k].z = ZM.L[k].c = 1; heading = 0; last = performance.now(); anim = opt.fromMap ? { t0: performance.now(), dur: 2600, abs: Math.PI / 2 - (opt.rot || 0), dist0: opt.alt || 3000 } : null; el.style.opacity = 0; requestAnimationFrame(() => { el.style.transition = 'opacity .35s'; el.style.opacity = 1; }); SKPERF.fresh(); SKCAF(raf); raf = SKRAF(frame); drvUI(); LOOK.no = LOOK.click = false; LOOK.bad = 0; lookOn(); lookTip();
}
// ---------- driving mode (drive.js): hand the followed train to the player, who works the lever from the cab ----------
function drvUI() { const b = hud && hud.querySelector('.drv'); if (!b) return; const D = window.SKDRV, me = D && followTr && D.player() && D.get(followTr) === D.player(); // either half of a coupled set
  b.hidden = !D || !!followSt || !followTr; if (b.dataset.me !== String(!!me)) { b.dataset.me = String(!!me); b.innerHTML = me ? '<span>結束駕駛</span>' : ICO.lever + '<span>駕駛</span>'; } b.classList.toggle('on', !!me); b.setAttribute('aria-pressed', !!me); layTop(); }
function toggleDrive() { const D = window.SKDRV; if (!D || !followTr) return;
  if (D.player() && D.get(followTr) === D.player()) { D.release(followTr); D.toast('已結束駕駛，列車回到時刻表上的位置'); }
  else { const c = D.take(followTr, { player: true }); if (c && c.err) D.toast(c.err, 'bad'); else if (camState.mode !== 3) setMode(3); else camState.yaw = camState.pitch = 0; } // face the handles
  drvUI(); }
window.__3d = { cam: () => camState, setMode: m => { if (FT.here) footCab(m); else setMode(m); }, tone, drvUI, train: () => followTr, tun: () => [!!MB.tn, MB.fl || 1], seat: side => { setMode(5); IN_.want = side; },
  // resolves once the ground round the train is there (or after ms)
  settled: ms => new Promise(res => { const t0 = Date.now(), k = () => { const p = followTr && SK.posOf(followTr); const ok = p && !upQ.length && !MJ && [...CH.values()].length > 20 && ![...CH.values()].some(c => c.state === 'q' && Math.hypot((c.z === 15 ? c.x + .5 - tileF(p.ll[0], p.ll[1], 15)[0] : 0), (c.z === 15 ? c.y + .5 - tileF(p.ll[0], p.ll[1], 15)[1] : 0)) < 2.6); if (ok || Date.now() - t0 > ms || !window.__3don) res(); else setTimeout(k, 120); }; setTimeout(k, 400); }), swap: (a, b) => { if (followTr === a && window.__3don) { if (!b.path) SK.build(b); followTr = b; IN_.st = null; const c = camState.car; tgtInit = false; hud.querySelector('.nm').textContent = `${b.kana} ${b.no}號`; hud.querySelector('.sr').textContent = (SK.SERIES[b.ser] || SK.SERIES.N700S).label + `・${cars(b)} 節`; camState.car = Math.min(c || 0, cars(b)); updCarUI(); drvUI(); } } };
function footEnd() { if (FT.here || FT.go) { FT.clear(); followSt = null; RCAR.value[0].identity(); } }
function close3D() { COVER = 0; const at = FT.here ? [FT.la, FT.lo] : null; footEnd(); const DR = window.SKDRV; if (DR && DR.player()) DR.release(DR.player().tr); if (SND.ctx) SND.ctx.suspend(); window.__3don = false; anim = null; window.on3DClose && window.on3DClose(); el.classList.remove('on'); lookOff(); SKCAF(raf); followTr = null; followSt = null; setMode(0); if (at && SK.flyTo) { SK.closeAll && SK.closeAll(); SK.flyTo(...at, 12); } }
// ---------- station view: orbit around a station ----------
let followSt = null;
function stationAt(name) { for (const k in SK.RAIL) { const ln = SK.RAIL[k], s = ln.st.find(x => x[0] === name); if (!s) continue; const vi = s[2], a = ln.xy[Math.max(0, vi - 1)], b = ln.xy[Math.min(ln.xy.length - 1, vi + 1)];
    return { name, k, lkm: ln.km[vi], lat: ln.xy[vi][1], lon: ln.xy[vi][0], dir: [b[0] - a[0], b[1] - a[1]] }; } return null; }
function stSubject() { const s = followSt, [x0, z0] = FT.here ? toW(FT.la, FT.lo) : toW(s.lat, s.lon), x = x0 + camState.px, z = z0 + camState.pz, far = Math.hypot(camState.px, camState.pz) > 80, ll = fromW(x, z), tz = far ? Math.max(0, groundAt(ll[0], ll[1])) + 2 : trackZ(s.k, s.lkm).z, h = Math.atan2(-s.dir[1] * ky, s.dir[0] * KXF);
  s.p.ll = ll; return { head: [x, tz, z], heading: h, len: 0, tun: false }; }
// move the station view around: the ground follows the fingers
function panBy(dx, dy) { if (!camera) return; const d = new THREE.Vector3(); camera.getWorldDirection(d); let fx = d.x, fz = d.z, L = Math.hypot(fx, fz) || 1; fx /= L; fz /= L; const rx = -fz, rz = fx, k = camState.dist * .0018 + .05;
  camState.px -= (rx * dx - fx * dy) * k; camState.pz -= (rz * dx - fz * dy) * k; const r = Math.hypot(camState.px, camState.pz); if (r > 3000) { camState.px *= 3000 / r; camState.pz *= 3000 / r; } }
const stHome = () => { camState.px = 0; camState.pz = 0; camState.yaw = 2.2; camState.pitch = .55; camState.dist = 420; };
const stState = (s, name) => ({ ...s, p: { ll: [s.lat, s.lon], km: 0, kmh: 0, stop: name } });
// walk: straight in on foot. Everything you see from where you will stand is made ready unseen, the blocks further off come once you are inside
let PLW = false; const HFEW = 1.5, HOLD = { t: 0, few: 0 }; /* just walked in: the world further off waits a moment longer */ function prewarmStation(name, go, walk) { if (!GLOK) return; if (!el) init(); const s = stationAt(name); if (!s) return; dryStop(); prewarmTr = null; clearInterval(prewarmT); const hall = renderer.capabilities.isWebGL2 && hallOf({ s: name }), few = walk && hall ? HFEW : 3.3; PLW = !!(go && walk); if (hall) loadKit(DRESSL, WXU).then(K => loadHall(DRESSL, K, bent)).catch(() => { }); stream(s.lat, s.lon, null, null, walk || !go ? few : 0); kick(); if (go) dryStart({ st: stState(s, name), at: () => [s.lat, s.lon], walk: walk ? { nm: name } : null, few }); }
// answers 'ok', 'slow' (you can stand there, the rest is still coming), or 'none': nowhere to stand in half a minute. The view from the air is never shown on the way in
function readyStation(name, stop) { const s = stationAt(name); return new Promise(res => { const t0 = performance.now(); const chk = () => { const t = performance.now() - t0; if (!s || !DRY || DRY.ok) res('ok'); else if (stop && stop() || t > 30000) { if (DRY.on) footEnd(); DRY = null; res('none'); } else if (DRY.on && (t > lim() && GW.length + upQ.length < 4 && GQ.length < 30 && !realWait() || t > lim() + 2000)) res('slow'); /* nearly done: a second more beats a view that stutters */ else setTimeout(chk, 50); }; chk(); }); }
let COVER = 0; const uncover = () => { if (COVER && window.onStand) window.onStand(); COVER = 0; el.style.transition = 'opacity .35s'; el.style.opacity = 1; };
function open3DStation(name, opt = {}) { const s = stationAt(name); if (!s) return; const W = DRY && DRY.on && DRY.st.name === name && FT.here ? DRY.on : null; if (!W) footEnd(); if (!el) init(); window.__3don = true; followTr = null; prewarmTr = null; clearInterval(prewarmT); tgtInit = false; QUIET = performance.now() + 5000;
  followSt = W ? W.st : stState(s, name); HOLD.t = W ? performance.now() + 1500 : 0; HOLD.few = W ? DRY.few : 0; const DRY0 = DRY; DRY = null; el.classList.add('on'); onResize();
  hud.querySelector('.nm').textContent = name + ' 站'; hud.querySelector('.sr').textContent = '車站 3D'; setMode(0); stHome(); ZM.d0 = 420; if (W) { Object.assign(camState, W.cam); ZM.d0 = 0; IN_.st = null; IN_.look = null; IN_.hintT = performance.now() + 9000; footUI(); } heading = 0; last = performance.now();
  const cover = !W && opt.fromMap && !(DRY0 && !DRY0.walk); /* without the unseen run (WebGL 1) the map stays until you stand there */ anim = opt.fromMap && !W && !cover ? { t0: performance.now(), dur: 2600, abs: Math.PI / 2 - (opt.rot || 0), dist0: opt.alt || 3000, st: 1 } : null; WALKIN = opt.fromMap && !W ? { nm: name } : null; el.style.transition = ''; el.style.opacity = 0; if (cover) COVER = 1; else requestAnimationFrame(uncover); SKPERF.fresh(); SKCAF(raf); raf = SKRAF(frame); drvUI(); LOOK.no = LOOK.click = false; LOOK.bad = 0; lookOn(); lookTip(); return cover; }
window.prewarmStation = prewarmStation; window.readyStation = readyStation; window.open3DStation = open3DStation;
window.open3D = open3D; window.has3D = () => GLOK;
window.__cam = () => camState; window.__TUNMAT = TUNMAT;
window.__tun = () => ({ runs: TUN.runs.map(r => [r.ka.toFixed(3), r.kb.toFixed(3), r.openA, r.openB]), grp: !!TUN.grp, vis: TUN.grp && TUN.grp.visible, kc: TUN.kc, root: root.visible, cs: (() => { const c = consists.get(followTr); return c ? [c.hk, c.tk] : null })(), n: TUN.grp ? TUN.grp.children[0].geometry.attributes.position.count : 0 });
window.__chunks = () => [...CH.values()].map(c => c.key + ':' + c.state);
// the washroom mirror in front of you: a picture of the car from behind the glass, made before the world is drawn and only while you can see it
function washMirror() { const S = IN_.st; if (camState.mode !== 5 || !S || !S.I || !(S.I.wash.length + S.I.mirs.length)) { if (mirrorOn) mirrorOn = mirrorPass(renderer, cabScene, cabCam, null); return; }
  let best = null, bd = 2.7; for (const q of S.I.wash) { const dz = q.m.matrix.elements[14] - S.p.z, dx = q.w.c - S.p.x, st = q.w.room == null ? null : S.I.rd[q.w.room], l = Math.hypot(dx, dz); if (dz < .05 || l > bd || (st && st.o > .97 && S.p.z < st.R.z) || (Math.cos(S.yaw) * dx - Math.sin(S.yaw) * dz) / l < .2 || Math.abs(dx) > .75) continue; bd = l; best = q; }
  const rm = curRoom(S); if (!best && rm) { const m = S.I.mirs.find(m => { const e = m.matrix.elements; return e[12] > rm.R.r0 && e[12] < rm.R.r1 && Math.sign(e[14]) === rm.R.sd; }), e = m && m.matrix.elements; if (m && (Math.cos(S.yaw) * (e[12] - S.p.x) - Math.sin(S.yaw) * (e[14] - S.p.z)) > .05) best = { m, w: { room: null } }; } // the mirrors in the toilet rooms
  if (!best) { if (mirrorOn) mirrorOn = mirrorPass(renderer, cabScene, cabCam, null); return; } mirrorOn = true; const st = best.w.room == null ? null : S.I.rd[best.w.room], near = IN_.G.children.filter(c => c !== S.I.g), tw = S.I.tp.find(t => t.t.w === best.w), q = QL();
  mirrorPass(renderer, cabScene, cabCam, best.m, { key: (st ? st.o.toFixed(3) : Math.floor(performance.now() / 200)) + S.I.rd.map(r => r.o.toFixed(2)).join() + (tw && tw.w && tw.w.live ? 'w' + Math.floor(performance.now() / 66) : '') + CAB.amb.intensity.toFixed(2) + meKey(), px: q.mir || 512, lit: Math.min(1, .35 + .6 * CAB.amb.intensity), hide: near }); }
let mirrorOn = false;
// Inside the car the walls hide most of the world, and drawing it is by far the dearest part of the picture. So only the part of the screen where a window, a side door,
// the gangway at the far ends or the crew door can be is drawn: [x0, y0, x1, y1] from 0 to 1, y up. null = all of it (in the cab, on a torn-apart train), 0 = no opening in view.
let holeOn = true; const HPL = [q => q[2] - .02, q => q[2] + q[0], q => q[2] - q[0], q => q[2] + q[1], q => q[2] - q[1]], _hs = new THREE.Vector2(), _hq = [0, 1, 2, 3].map(() => new THREE.Vector4()), _hm = new THREE.Matrix4();
function worldHole() { const S = IN_.st; if (!holeOn || camState.mode !== 5 || !S || !S.I || !IN_.G || !IN_.G.visible || apart(S.cs) || Math.abs(S.p.x) > CL / 2 - 1 || Math.abs(S.p.z) > S.I.v.WI - .3) return null; const inC = cabAt(S); if (inC && inC.in) return null;
  let x0 = 9, y0 = 9, x1 = -9, y1 = -9; cabCam.updateMatrixWorld(); const VP = _pm.multiplyMatrices(cabCam.projectionMatrix, cabCam.matrixWorldInverse);
  const quad = (...P) => { let L = []; for (let i = 0; i < 4; i++) { const q = _hq[i].set(P[i * 3], P[i * 3 + 1], P[i * 3 + 2], 1).applyMatrix4(_hm); L.push([q.x, q.y, q.w]); } // cut to the screen first, then see how far what is left reaches
    for (const f of HPL) { const M = []; for (let i = 0; i < L.length; i++) { const a = L[i], b = L[(i + 1) % L.length], da = f(a), db = f(b); if (da >= 0) M.push(a); if (da >= 0 !== db >= 0) { const t = da / (da - db); M.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]); } } if (!M.length) return; L = M; }
    PL.push(L); }, PL = [], box = L => { const B = [9, 9, -9, -9]; for (const [x, y, w] of L) { B[0] = Math.min(B[0], x / w); B[2] = Math.max(B[2], x / w); B[1] = Math.min(B[1], y / w); B[3] = Math.max(B[3], y / w); } return B; },
    cutTo = (L, b) => { for (const f of [q => q[0] - b[0] * q[2], q => b[2] * q[2] - q[0], q => q[1] - b[1] * q[2], q => b[3] * q[2] - q[1]]) { const M = []; for (let i = 0; i < L.length; i++) { const a = L[i], c = L[(i + 1) % L.length], da = f(a), db = f(c); if (da >= 0) M.push(a); if (da >= 0 !== db >= 0) { const t = da / (da - db); M.push([a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t, a[2] + (c[2] - a[2]) * t]); } } if (!M.length) return null; L = M; } return L; };
  // What lies beyond a doorway is seen through that doorway only: the saloon's doors (shut: their little window), the end of the passage past the washrooms, the gangways. at: along the train, seen from this car
  const PT = [], at = (j, x) => x - (j - S.ci) * CL, me = S.p.x; for (const j of [S.ci - 1, S.ci, S.ci + 1]) { const I = S.cs.ins[j]; if (!I || I.g.parent !== IN_.G) continue; const v = I.v, F = IFY, add = (x, a, b, c, d, shut) => { if (Math.abs(at(j, x) - me) < .15) return; if (c > a) { _hm.multiplyMatrices(VP, I.g.matrix); quad(x, b, a, x, b, c, x, d, c, x, d, a); } PT.push([at(j, x), PL.length ? box(PL.pop()) : null, shut]); };
    for (const D of I.gd) { const q = D.pp, G = v.TR.glass; if (D.o > .004) add(q.x, q.z - q.w / 2 - .05, F - .05, q.z + q.w / 2 + .05, F + 2.02); else if (G) add(q.x, q.z + Math.min(...G.map(u => u[0])) - .004, F + Math.min(...G.map(u => u[1])) - .004, q.z + Math.max(...G.map(u => u[0])) + .004, F + Math.max(...G.map(u => u[1])) + .004, 1); else add(q.x, 0, 0, 0, 0, 1); }
    for (const x of v.pas) add(x, v.zAis - .5, F - .05, v.zAis + .5, F + 2.4); for (const e of [-1, 1]) if (!v.crew || Math.sign(v.crew.x) !== e) add(e * (CL - .5) / 2, -.55, F - .1, .55, F + 2.1); }
  const see = (j, a, c, gw) => { const lo = Math.min(at(j, a), at(j, c)), hi = Math.max(at(j, a), at(j, c)); while (PL.length) { let L = PL.pop(); for (const [x, b, shut] of PT) if (x > me && x < lo - .02 || x < me && x > hi + .02) { L = b && !(gw && shut) && cutTo(L, b); if (!L) break; } if (!L) continue; const q = box(L); x0 = Math.min(x0, q[0]); y0 = Math.min(y0, q[1]); x1 = Math.max(x1, q[2]); y1 = Math.max(y1, q[3]); } }; // gw: the joint to the next car, closed all round: through the little window of a shut door it needs no country behind it
  for (const j of [S.ci - 1, S.ci, S.ci + 1]) { const I = S.cs.ins[j]; if (!I || I.g.parent !== IN_.G) continue; const v = I.v, h = (CL - .5) / 2, F = IFY; _hm.multiplyMatrices(VP, I.g.matrix);
    if (!v.holes) { v.holes = []; for (const s of [-1, 1]) { const g = v.gl.filter(q => Math.sign(q[2]) === s); if (g.length) v.holes.push([Math.min(...g.map(q => q[0] - q[3] / 2)) - .06, Math.min(...g.map(q => q[1] - q[4] / 2)) - .06, Math.max(...g.map(q => q[0] + q[3] / 2)) + .06, Math.max(...g.map(q => q[1] + q[4] / 2)) + .06, s * v.WI]); for (const d of v.doors) v.holes.push([d.x - d.w / 2 - .08, F - .05, d.x + d.w / 2 + .08, F + 2.02, s * v.WI]); } }
    for (const [a, b, c, d, z] of v.holes) for (const zz of [z, z + Math.sign(z) * .2]) { quad(a, b, zz, c, b, zz, c, d, zz, a, d, zz); see(j, a, c); } // the inner and outer edge of the opening
    for (const e of [-1, 1]) for (const x of [h, h + .5]) { quad(e * x, F - .1, -.62, e * x, F - .1, .62, e * x, F + 2.15, .62, e * x, F + 2.15, -.62); see(j, e * x, e * x, 1); } if (v.crew) { const c = v.crew; quad(c.x, F - .1, c.z - c.w / 2 - .1, c.x, F - .1, c.z + c.w / 2 + .1, c.x, F + 2.05, c.z + c.w / 2 + .1, c.x, F + 2.05, c.z - c.w / 2 - .1); see(j, c.x, c.x); } }
  return x1 - x0 < 1e-4 || y1 - y0 < 1e-4 ? 0 : [x0, y0, x1, y1].map(q => q * .5 + .5); }
// the sharper photos round the viewer (fine.js)
let fineT = 0; function fineGround() { if (!origin) return; const now = performance.now(), dt = Math.max(0, Math.min(.1, (now - fineT) / 1000)); fineT = now; const c = camera.position, la = origin.lat - c.z / ky, lo = origin.lon + c.x / KXF, gy = Math.max(0, groundAt(la, lo));
  fineStep(dt, { camera, tf: z => tileF(la, lo, z), m17: 40075016.7 * Math.cos(la * R2) / 131072, gy, h: Math.max(2, c.y - gy), px: 2 * Math.tan(camera.getEffectiveFOV() * R2 / 2) / (renderer.domElement.height * QL().s), fast: MB.cs ? MB.d.length() / MB.sh : 0, inn: cabOn || FT.on, hold: flying(), rush: !!anim, save: !!(navigator.connection && navigator.connection.saveData) }); }
let LD = null; REC.load = () => LD && LD[0] ? `畫 ${LD[0]} 次 ${Math.round(LD[1] / 1e4)} 萬面` : undefined; // what the last picture consisted of
// what nobody can see is not drawn, and what is too small to make out from here neither (detail.js)
const DW = new View(), DC = new View(); let SMALL = null;
function seenOnly() { const h = el.clientHeight || 700, on = cabScene && (cabOn || FT.on), all = DRYON || mirrorOn; DW.frame(camera, h, Math.max(.7, QL().lod), zmOf().c); if (WCR) all ? WCR.F && WCR.F.pack() : DW.people(WCR, 5); if (on) { DC.frame(cabCam, h, Math.max(.7, QL().lod), zmOf().c); if (ICR) all ? ICR.F && ICR.F.pack() : DC.people(ICR); }
  const r = FT.on && FT.S && !DRYON ? FT.S.I.g : null; if (SMALL && SMALL !== r) DC.all(SMALL); SMALL = r; if (r) DC.small(r, 11); }
// What is drawn with the same shader is drawn in one go: every change of shader hands over all lamps and the camera again. A shader stands where its first material stood, so the order stays much the same
const PRK = new WeakMap(); function rankOf(m) { if (m.__rk !== undefined) return m.__rk; const p = renderer.properties.get(m).currentProgram; if (!p) return m.id; const r = PRK.get(p); if (r === undefined || r > m.id) PRK.set(p, m.id); return m.__rk = PRK.get(p); }
const byProgram = (a, b) => a.groupOrder - b.groupOrder || a.renderOrder - b.renderOrder || (a.material !== b.material ? rankOf(a.material) - rankOf(b.material) || a.material.id - b.material.id : 0) || a.z - b.z || a.id - b.id;
function draw() { let nocab = false; { const q = renderer.info; q.autoReset = false; if (!DRYON) LD = [q.render.calls, q.render.triangles]; q.reset(); } REC.at('畫前準備'); for (const [u, c, l] of [['uSunC', sun.color, sun], ['uHemS', hemi.color, hemi], ['uHemG', hemi.groundColor, hemi]]) WXU[u].value.set(c.r, c.g, c.b).multiplyScalar(l.intensity / Math.PI);
  const bg = scene.background; scene.background = null; renderer.setClearColor(bg || 0x9fb8d0); fhemi.color.copy(hemi.color); fhemi.groundColor.copy(hemi.groundColor); fhemi.intensity = hemi.intensity; fsun.color.copy(sun.color); fsun.intensity = sun.intensity; fsun.position.copy(sun.position); fsun.target.position.copy(sun.target.position);
  { const r = FT.on ? 125 : 260, c = sun.shadow.camera; if (c.right !== r) { c.left = c.bottom = -r; c.right = c.top = r; c.updateProjectionMatrix(); sun.shadow.normalBias = FT.on ? .35 : .8; FSH.on = false; } } // on a platform the shadows reach less far and are twice as sharp
  const q = QL(); if (sun.shadow.mapSize.x !== q.sh) sunShadow(q.sh); const pr = Math.min(1.75, devicePixelRatio || 1) * (q.pr || 1); if (Math.abs(renderer.getPixelRatio() - pr) > .001) renderer.setPixelRatio(pr);
  if (cabOn && cabScene) washMirror(); else if (cabScene) footMirror();
  seenOnly(); cabLater(DRDT);
  const rt = MB.ok !== false && (MB.cs || followSt) && mbInit(); // the world goes through a texture, sharp when nothing moves, so starting and stopping never switches shaders
  const hole = cabOn ? worldHole() : null, cut = (m, w, h) => { const x = Math.max(0, Math.floor((hole[0] - m) * w)), y = Math.max(0, Math.floor((hole[1] - m) * h)); return [x, y, Math.min(w, Math.ceil((hole[2] + m) * w)) - x, Math.min(h, Math.ceil((hole[3] + m) * h)) - y]; };
  let win = null; if (rt) { const w = MB.rt.width, h = MB.rt.height; win = hole ? cut(GLU.uAmt.value > .01 ? .21 : .08, w, h) : [0, 0, w, h]; MB.rt.scissorTest = !!hole; MB.rt.scissor.set(...win); MB.rt.viewport.set(...win); if (hole) camera.setViewOffset(w, h, win[0], h - win[1] - win[3], win[2], win[3]); } // same picture, only that window of it: what lies outside is not even sent to the graphics chip. The margin is what the blur and the raindrops fetch from beside a window
  TBB = FT.on || !followSt && camState.mode > 0 && camera.position.distanceTo(tgt) < 260 || cabOn; camera.updateMatrixWorld(); if (!HDN && !(DRYON && DRY.walk && !DRY.on)) fineGround(); trainInst(rt && MB.cs ? [MB.cs, MB.mate] : []); occStep(); cullChunks(); trackFrame(DRDT); houseFrame(); if (!FT.on && STM.size) onlyThrough(false); if (!FT.on && GLP && GLP.visible) { GLP.visible = false; CAB.key.position.copy(KEYP); } dressFrame(Math.min(.1, DRDT)); scene.updateMatrixWorld(); farScene.updateMatrixWorld(); scene.matrixWorldAutoUpdate = farScene.matrixWorldAutoUpdate = false; // (once a picture is enough)
  REC.at('新物件'); if (SHQ.length && !DRYON) shadeStep(1e9); { const g0 = performance.now(); let k; do { k = GW.length; gateStep(rt, DRYON && !DRY.idle ? 6e6 : 3e6); } while (DRYON && !DRY.idle && GW.length && GW.length < k && performance.now() - g0 < 12); } gpuT(1); if (DRYON && !dryDone()) { scene.background = bg; scene.matrixWorldAutoUpdate = farScene.matrixWorldAutoUpdate = true; return; } if (DRYON) { DRY.dn = (DRY.dn || 0) + 1; const cr = !cabScene || !DRY.walk || cabReady(); if (SHQ.length) shadeStep(DRY.idle ? 5e5 : 3e6); if (!DRY.walk || DRY.dn > 2 && cr && !SHQ.length) DRY.ok = true; /* drawn a few times: things ask for each other */ if (!cr) nocab = true; win = [0, 0, 1, 1]; if (rt) { MB.rt.scissorTest = true; MB.rt.scissor.set(...win); } }
  if (rt && HDN && HDN.inn.lit && !hole) HDN.inn.mirror(renderer, camera, MB.rt.width, MB.rt.height, scene, WCR && WCR.F && WCR.F.O && WCR.F.O.visible ? [WCR.F.O] : null); // the polished floor of a hall
  if (rt) renderer.setRenderTarget(MB.rt); else if (hole) { renderer.clear(); const z = renderer.getSize(_hs); renderer.setScissor(...cut(.01, z.x, z.y)); renderer.setScissorTest(true); }
  if (hole !== 0) { renderer.clear(); const sm = rt ? MB.rt.samples : 0; if (rt) MB.rt.samples = 0; /* the edge-smoothed picture is put together once, after the near map, not already after the far one */ REC.at('遠景'); NET.on = renderer.capabilities.isWebGL2 && GLOK; renderer.render(farScene, camera); if (rt) MB.rt.samples = sm; REC.at('近景'); renderer.clearDepth(); { const sm = renderer.shadowMap, on = sm.autoUpdate; SHC.on = SUNSH.ok && sun.castShadow; { const r = sun.shadow.camera.right; if (SHC.r !== r) { SHC.r = r; SHC.new = true; } } if (FT.on && sun.castShadow) { const p = sun.position, t = sun.target.position, now = performance.now(), k = FSH.k; const was = FSH.was; FSH.was = false; FSH.f = (FSH.f || 16) * .9 + DRDT * 100; /* a slow phone renews them less often */ if (!sun.shadow.map || !FSH.on || now - FSH.t > Math.max(31, FSH.f * 2.2) && !was || !SHC.on && (Math.abs(p.x - k[0]) + Math.abs(p.y - k[1]) + Math.abs(p.z - k[2]) > .5 || t.x !== k[3] || t.z !== k[4])) { FSH.t = now; FSH.was = true; /* never in two pictures running: a slow phone gets its rest */ FSH.k = [p.x, p.y, p.z, t.x, t.z]; sm.needsUpdate = true; } sm.autoUpdate = false; } FSH.on = FT.on; renderer.render(scene, camera); sm.autoUpdate = on; SHC.on = false; } }
  if (!cabOn && CRX.fx.some(f => f.tun && SKCOL.crashes.includes(f.C))) { const sm = renderer.shadowMap.autoUpdate; if (!CRX.lit) { CRX.lit = 1; scene.traverse(o => { if (o.isLight) o.layers.enable(CRL); }); } renderer.shadowMap.autoUpdate = false; renderer.clearDepth(); camera.layers.set(CRL); renderer.render(scene, camera); camera.layers.set(0); renderer.shadowMap.autoUpdate = sm; } // a wreck inside a tunnel: draw it once more on top of the hill
  if (rt) { if (hole) camera.clearViewOffset(); renderer.setRenderTarget(null); renderer.clear(); if (hole) { const z = renderer.getSize(_hs); renderer.setScissor(...cut(.01, z.x, z.y)); renderer.setScissorTest(true); } if (hole !== 0) { if (DRYON) { renderer.setScissor(0, 0, 1, 1); renderer.setScissorTest(true); } mbPass(); if (DRYON) renderer.setScissorTest(false); } } else if (hole === 0) renderer.clear(); if (hole) renderer.setScissorTest(false);
  REC.at('車廂畫面'); if (nocab); else if (cabOn && cabScene) { renderer.clearDepth(); renderer.render(cabScene, cabCam); } else if (FT.on && cabScene) { FT.cutOut(renderer, rt ? MB.rt : null, cabCam); renderer.render(cabScene, cabCam); } NET.on = false; scene.background = bg; scene.matrixWorldAutoUpdate = farScene.matrixWorldAutoUpdate = true; gpuT(0); if (SKCLK.off && SKCLK.fast()) { const gl = renderer.getContext(); if (gl.fenceSync) { GPUQ.push([gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0), performance.now()]); gl.flush(); } } REC.at('其他'); }
// ---------- speed feel ----------
// The world is at true scale and trains run at their real speed, but a screen hides most of the cues the eye uses: there is no
// peripheral vision and no blur. So: the view widens a little with speed, the cab and the seat ride with a small vibration,
// and near things smear the way a real camera (1/90 s exposure) shows them, from the depth of every pixel, so a wall a few metres
// away streaks and the mountains stay sharp, and 60, 140 and 300 km/h each look like themselves.
// ---------- the driver's handles, worked where they really are ----------
// left hand: the brake handle turns on its shaft, away from you brakes harder (B1-B7, then a stiffer step into 非常); right hand: the
// master controller is pulled toward you notch by notch; the small knob beside it is the reverser. On a narrow screen they sit a little closer in.
const LEV = { drag: null, lookT: 0, k: 0, on: false, p: 0, b: 7, d: 1, fp: 0, fb: 0 };
const lvOf = n => n == null ? { p: 0, b: 0 } : n > 0 ? { p: n, b: 0 } : n < 0 ? { p: 0, b: Math.min(8, -n) } : { p: 0, b: 0 }; // EB (-8) is the 8th brake step
let HID = null; function endHide(h) { if (HID && HID !== h) HID.visible = true; HID = h; if (h) h.visible = false; }
// your hands lie in your lap; the one whose handle you move reaches for it, holds it while it moves and lets go a moment later. The handle waits until the hand is there. Right: master controller, left: brake
const DREST = [[.275, -.27, -.46], [.20, -.185, -.455]].map(([r, l, z]) => ({ R: new THREE.Vector3(r, -.523, z), L: new THREE.Vector3(l, -.523, z) })); // where the wrists rest on the desk: wide, tall screen
const GRIP = { p: { k: 0, t: 0 }, b: { k: 0, t: 0 } };
function gripStep(w, moved, dt) { const g = GRIP[w]; if (!(LEV.on && ME && ME.ready)) { g.k = g.t = 0; return true; } if (moved) GRIP[w === 'p' ? 'b' : 'p'].t = Math.min(GRIP[w === 'p' ? 'b' : 'p'].t, .25); /* the other hand lets go sooner */ g.t = moved ? .9 : g.t - dt; g.k = Math.max(0, Math.min(1, g.k + (g.t > 0 ? dt / .2 : -dt / .55))); return g.k > .97; }
function cabLevers(tr, dt) { if (!CAB) return; const D = window.SKDRV, c = D && D.get(tr), v = c ? lvOf(c.notch) : CAB.lv || { p: 0, b: 7 }, k = ez(dt, 22), L = LEV.drag;
  // the handle follows the finger a little way out of its notch, then drops into the next one
  { const p = v.p + (L && L.which === 'p' ? LEV.fp : 0), b = v.b + (L && L.which === 'b' ? LEV.fb : 0); if (gripStep('p', L && L.which === 'p' || Math.abs(p - LEV.p) > .03, dt)) LEV.p += (p - LEV.p) * k; if (gripStep('b', L && L.which === 'b' || Math.abs(b - LEV.b) > .03, dt)) LEV.b += (b - LEV.b) * k; } LEV.d += ((c ? c.dir : 1) - LEV.d) * ez(dt, 12); CAB.pose(LEV.p, LEV.b, LEV.d); CAB.marks(v.p, v.b); }
function levLayout(on) { if (!CAB) return; LEV.on = on; const dh = document.getElementById('drv'); if (dh) dh.classList.toggle('hl', !!on); if (hud) { hud.classList.toggle('hl', !!on); hud.classList.toggle('lh', !!(window.SISET && window.SISET.drvL)); } /* the on-screen notch ladder gives way to the handles */ CAB.place(cabCam.aspect < 1); }
// while driving, tip the view just far enough that the near edge of the handles sits right above the bottom bar, whatever the size of the
// screen and the 駕駛室視野 setting (which used to push the head forward until the handles fell off the bottom of a phone)
function levPitch(fov, cz) { const H = LEV.H || (LEV.H = el.clientHeight) || 700, q = CAB.gB.getWorldPosition(_lc), th = Math.atan2(-q.y, Math.max(.2, -q.z - .1 - cz)), f = Math.max(.1, 1 - 2 * ((LEV.res || 66) + 12) / H);
  return Math.max(-.5, Math.min(-.12, Math.atan(f * Math.tan(fov * Math.PI / 360)) - th)); }
const levRay = (cx, cy) => { const r = cv3.getBoundingClientRect(), rc = new THREE.Raycaster(); cabCam.updateMatrixWorld(true); CAB.G.updateMatrixWorld(true); rc.setFromCamera(new THREE.Vector2((cx - r.left) / r.width * 2 - 1, -(cy - r.top) / r.height * 2 + 1), cabCam); return rc; };
function levHit(cx, cy) { if (!CAB || !cabCam || camState.mode !== 3 || followSt) return null; const rc = levRay(cx, cy), k = cabPart(rc.ray); if (k && /^(knob|push)/.test(k)) return null; /* the buttons under the screens stand close behind the levers' wide touch boxes */ const h = rc.intersectObjects([CAB.hitM, CAB.hitB, CAB.hitR], false)[0]; return h ? (h.object === CAB.hitM ? 'p' : h.object === CAB.hitB ? 'b' : 'r') : null; }
const _lp = new THREE.Plane(new THREE.Vector3(0, 1, 0)), _lc = new THREE.Vector3();
function brakeAng(cx, cy) { CAB.gB.getWorldPosition(_lc); _lp.constant = -(_lc.y + .06); const q = levRay(cx, cy).ray.intersectPlane(_lp, new THREE.Vector3()); if (!q) return null; const x = q.x - _lc.x, z = q.z - _lc.z; return Math.hypot(x, z) < .025 ? null : Math.atan2(-z, x); } // where round the shaft the finger is
const buzz = p => { try { navigator.vibrate && navigator.vibrate(p); } catch (e) { } };
function levStart(which, y, x) { const D = window.SKDRV; if (!D || !followTr) return false; let c = D.get(followTr);
  if (!c || c !== D.player()) { toggleDrive(); c = D.get(followTr); if (!c || c.err || c !== D.player()) return true; } // grabbing a handle takes the controls
  if (which === 'r') { if (!c.setDir(-c.dir)) D.toast('要先完全停下來才能切換前進／後退', 'bad'); else buzz(12); return true; }
  const v = lvOf(c.notch); LEV.drag = { which, y0: y, p0: v.p, b0: v.b, c, a: which === 'b' ? brakeAng(x, y) : 0, f: v.b }; LEV.fp = LEV.fb = 0; return true; }
function levMove(y, x) { const L = LEV.drag; if (!L) return; const c = L.c, D = window.SKDRV, v = lvOf(c.notch), np = c.np || 5;
  if (L.which === 'p') { const px = Math.max(12, Math.min(22, 176 / np)), f = Math.max(0, Math.min(np, L.p0 + (y - L.y0) / px)), n = Math.abs(f - v.p) > .6 ? Math.round(f) : v.p; // pull toward you (drag down) for more power, one notch at a time
    if (v.b > 0) { if (f > .6 && !L.warned) { L.warned = 1; buzz([15, 40, 15]); D.toast('先把左手的制動桿轉回「運轉」才能加速', 'bad'); } LEV.fp = Math.min(.3, f * .2); return; }
    if (n !== v.p) { c.setNotch(n); buzz(8); } LEV.fp = Math.max(-.5, Math.min(.5, f - n)) * .6; return; }
  const a = brakeAng(x, y); if (a == null) return; if (L.a == null) { L.a = a; return; } let da = a - L.a; da = Math.atan2(Math.sin(da), Math.cos(da)); L.a = a; L.f = Math.max(-.4, Math.min(8.3, L.f + da * 1.15 / CAB.brakeA)); // turn it round its shaft
  const f = Math.max(0, Math.min(8, L.f)); let n = Math.abs(f - v.b) > .6 ? Math.round(f) : v.b; if (n === 8 && v.b < 8 && L.f < 7.95) n = 7; // the step into 非常 takes a firmer turn
  if (n !== v.b) { c.setNotch(n === 8 ? D.EB : n > 0 ? -n : 0); buzz(n === 8 ? [25, 30, 25] : 10); } LEV.fb = Math.max(-.5, Math.min(.5, f - n)) * .6; }
window.__inSt = () => IN_.st; // tests
window.__levPt = () => { if (!CAB || !cabCam) return null; const r = cv3.getBoundingClientRect(), f = o => { const v = o.getWorldPosition(new THREE.Vector3()).project(cabCam); return [r.left + (v.x + 1) / 2 * r.width, r.top + (1 - v.y) / 2 * r.height]; }; return { p: f(CAB.hitM), b: f(CAB.hitB), r: f(CAB.hitR) }; }; // where the handles are on screen (tests)
window.__lev = () => ({ p: LEV.p, b: LEV.b, d: LEV.d, ser: CAB && CAB.ser }); window.__leaveSeat = leaveSeat; window.__cabAt = () => IN_.st && cabAt(IN_.st);
const CABV = { zP: .42, zL: .3, pP: -.19, pL: -.2, fP: 92, fzP: 22, fL: 66, fzL: 6, vF: 80, bL: 6, dfP: 94, dfzP: 10, dfL: 73, dfzL: 6, dz: .1 }; // cab view at full zoom: head forward (m); look pitch; field of view and how much zoom narrows it; speed widening. P phone (portrait), L wide, d.. while driving
// cab view 0..100 (設定 › 駕駛室視野; pinch and wheel are the lens in ZM): 0 sits back with the whole desk in view, 100 has the head at the glass
const cabZoom = () => { const S = window.SISET, v = S ? +S.cabZ : NaN; return (isFinite(v) ? Math.max(0, Math.min(100, v)) : 40) / 100; };
const _mv = new THREE.Vector2(), QL = () => SKPERF.q(); // the picture quality chosen for this phone (perf.js)
const MB = { ok: null, rt: null, d: new THREE.Vector3(), cs: null, sh: 1 / 90, fov: 0, L: 7 }, RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
function speedFov(dt, p, base) { const kmh = followSt || !p || camState.mode === 0 ? 0 : Math.abs(p.kmh || 0), k = Math.min(1, kmh / 320);
  // from the driver's seat on a portrait screen the view opens out towards about 80 degrees as the train passes 60 and nears 221 km/h,
  // whatever the 駕駛室視野 setting, so walls, lamps and the track stream past the edges of the windscreen. A landscape screen already
  // sees about 90 degrees across, and widening it more only shrinks the windscreen, so it opens by a few degrees. Seats and outside
  // views keep their small widening
  let c = Math.max(0, Math.min(1, (kmh - 60) / 161)); c = c * c * (3 - 2 * c);
  const want = cabOn && camState.mode !== 5 ? (camera.aspect < 1 ? Math.max(0, CABV.vF - (base || 0)) : CABV.bL) * c : (cabOn ? 8 : 11) * Math.pow(k, 1.1);
  MB.fov += (want - MB.fov) * ez(dt, 1.2); return MB.fov; }
function speedFx(cs, p) { const kmh = followSt || !p ? 0 : (p.kmh || 0), r = SK.rate ? SK.rate() : 1;
  MB.cs = followSt || !cs.grp ? null : cs; { const pr = MB.cs && SK.pairNow ? SK.pairNow(followTr, p) : null; MB.mate = pr ? consists.get(pr.mate) : null; } MB.d.set(Math.cos(cs.heading || 0), 0, Math.sin(cs.heading || 0)).multiplyScalar(kmh / 3.6 * r * MB.sh);
  if (!cabOn || RM || !kmh) return; // ride vibration: slow body sway plus fast track buzz, growing with speed; only the world moves, as it does from a seat
  const a = Math.min(1, kmh / 300), t = performance.now() / 1000, Q = camera.quaternion;
  const y = a * .0018 * Math.sin(t * 2.1) + a * a * (.0008 * Math.sin(t * 17.3) + .0005 * Math.sin(t * 29.1 + 2)), x = a * .0012 * Math.sin(t * 1.3 + .5) + a * a * .0004 * Math.sin(t * 23.7);
  camera.position.y += y; camera.position.add(new THREE.Vector3(1, 0, 0).applyQuaternion(Q).multiplyScalar(x)); }
function mbInit() { if (MB.ok) return mbSize(), true;
  try { if (!renderer.capabilities.isWebGL2) throw 0; const ex = renderer.extensions, hf = ex.has('EXT_color_buffer_float') || ex.has('EXT_color_buffer_half_float');
    MB.rt = new THREE.WebGLRenderTarget(4, 4, { type: hf ? THREE.HalfFloatType : THREE.UnsignedByteType, samples: Math.min(4, renderer.capabilities.maxSamples || 0), stencilBuffer: true, depthTexture: new THREE.DepthTexture(4, 4, THREE.UnsignedInt248Type, undefined, undefined, undefined, undefined, undefined, undefined, THREE.DepthStencilFormat) }); // stencil: the openings of the stairs are cut only where they can be seen (halls.js)
    MB.mat = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false,
      uniforms: { tCol: { value: MB.rt.texture }, tDep: { value: MB.rt.depthTexture }, pInv: { value: new THREE.Matrix4() }, proj: { value: new THREE.Matrix4() }, dV: { value: new THREE.Vector3() }, res: { value: new THREE.Vector2() }, uFl: { value: 1 } },
      vertexShader: 'varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }',
      fragmentShader: `uniform sampler2D tCol; uniform sampler2D tDep; uniform mat4 pInv; uniform mat4 proj; uniform vec3 dV; uniform vec2 res; uniform float uFl; varying vec2 vUv;
        void main() { vec4 c0 = texture2D(tCol, vUv); vec2 vel = vec2(0.); float z = texture2D(tDep, vUv).x;
          if (c0.a > .5 && z < 1.) { vec4 v = pInv * vec4(vUv * 2. - 1., z * 2. - 1., 1.); v.xyz /= v.w; vec4 q = proj * vec4(v.xyz + dV, 1.);
            if (q.w > .05) vel = vUv - (q.xy / q.w * .5 + .5); float L = length(vel * res), mx = .07 * res.x; if (L > mx) vel *= mx / L; }
          vec3 acc = c0.rgb; float w = 1.;
          if (dot(vel * res, vel * res) > .6) { float n = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715))));
            for (int i = 0; i < 12; i++) { float t = (float(i) + n) / 12. - .5; vec4 s = texture2D(tCol, vUv + vel * t); if (s.a > .5) { acc += s.rgb; w += 1.; } } }
          gl_FragColor = vec4(acc / w * uFl, 1.);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }` });
    aheadGrade(MB.mat); const q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), MB.mat); q.frustumCulled = false; MB.scene = new THREE.Scene(); MB.scene.add(q); MB.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    MB.ok = true; mbSize(); { const r = renderer.getRenderTarget(); renderer.setRenderTarget(null); renderer.compile(MB.scene, MB.cam); { const K = FT.masks(), g = new THREE.Scene(), b = new THREE.BufferGeometry(); g.add(K.cp.clone(), new THREE.Mesh(b, K.A), new THREE.Mesh(b, K.B)); renderer.compile(g, MB.cam); } renderer.setRenderTarget(r); } /* asked for early, there when the first picture is */ return true; } catch (e) { MB.ok = false; return false; } }
function mbSize() { const v = renderer.getDrawingBufferSize(_mv), q = QL(), w = Math.max(4, Math.round(v.x * q.s)), h = Math.max(4, Math.round(v.y * q.s)), n = MB.flat ? 0 : Math.min(q.smp, renderer.capabilities.maxSamples || 0); if (MB.rt.samples !== n) { MB.rt.dispose(); MB.rt.samples = n; } if (MB.rt.width !== w || MB.rt.height !== h) MB.rt.setSize(w, h); MB.mat.uniforms.res.value.copy(v); }
// the followed train (both halves of a coupled set) is left out of the blur, since it moves with the camera: its materials write alpha 0, see instMat
// Tried out once, before anything else is made ready for it: whether the world can go through that texture decides which kind of every shader is needed. Found out in the first real picture,
// all of them had to be made a second time on the spot. true: known now
function mbTest() { if (MB.ok !== true) return true; const p = renderer.properties.get(MB.mat).currentProgram; try { if (p && p.program && !p.isReady()) return false; } catch (e) { } const gl = renderer.getContext(), old = renderer.getRenderTarget(), S = new THREE.Scene(); let e = 0;
  for (let k = 0; k < 2; k++) { for (let i = 0; i < 9 && gl.getError(); i++); renderer.setRenderTarget(MB.rt); renderer.clear(); renderer.render(S, MB.cam); renderer.setRenderTarget(null); e = gl.getError(); if (!e || MB.flat) break; MB.flat = true; MB.why = e; mbSize(); } /* without edge smoothing rather than not at all */
  renderer.setScissor(0, 0, 1, 1); renderer.setScissorTest(true); mbPass(); renderer.setScissorTest(false); if (e) { MB.ok = false; MB.why = e; } renderer.setRenderTarget(old); return true; }
function mbPass() { const U = MB.mat.uniforms; camera.updateMatrixWorld(); U.proj.value.copy(camera.projectionMatrix); U.pInv.value.copy(camera.projectionMatrixInverse);
  const fa = Math.max(0, Math.min(1, (camera.position.distanceTo(tgt) - 80) / 220)); U.dV.value.copy(MB.d).multiplyScalar(cabOn || FT.on ? 1 : 1 - .75 * fa * fa * (3 - 2 * fa)) /* from high up a short exposure: there the smear is only a few dots, which shows as a soft ground, not as speed */.applyMatrix3(new THREE.Matrix3().setFromMatrix4(camera.matrixWorldInverse)); U.uFl.value = MB.fl || 1; renderer.render(MB.scene, MB.cam);
  if (MB.ok === true) { MB.ok = 'checked'; const pr = renderer.properties.get(MB.mat).currentProgram, d = pr && pr.diagnostics, e = renderer.getContext().getError(); if (!pr || (d && d.runnable === false) || e) { console.warn('speed blur off', e); MB.ok = false; MB.why = e || -1; } } }
window.__three_ok = true;
