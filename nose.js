// End cars whose nose was modelled in Blender (tools/nose/, run once by hand; the page only loads the result).
// trains/<key>.glb holds the nose in two versions, near and far, and the wipers; three small pictures hold paint, lamps and gloss.
// The straight part of the car behind the nose stays the page's own, so doors, windows and the gangway work as before.
// series: which shape, which paint, and the body colours that go with that paint
export const NOSES = { E5: { geo: 'e5', paint: 'e5', look: { roof: '#0a9288', body: '#f1f2f0', skirt: '#aeb5ba', stripes: [[.47, .51, '#e6489a']] } },
  E6: { geo: 'e6', paint: 'e6', look: { roof: '#bf1838', roofTo: .12, body: '#f1f1ef', skirt: '#a9afb4', stripes: [[.12, .165, '#b4b9be'], [.53, .54, '#7d858c']] } },
  E7: { geo: 'e7', paint: 'e7', look: { roof: '#2248bf', roofTo: .17, body: '#f0ede6', skirt: '#b3b6b6', stripes: [[.17, .235, '#a96f4c'], [.5, .55, '#a96f4c'], [.575, .605, '#2248bf']] } },
  E8: { geo: 'e8', paint: 'e8', look: { roof: '#251c78', roofTo: .13, body: '#f2f0ec', skirt: '#a9afb4', stripes: [[.13, .195, '#ee8f2c']] } },
  N700S: { geo: 'n700s', paint: 'n700s', look: { body: '#f4f5f7', roof: '#f4f5f7', skirt: '#a3a9b0', stripes: [[.475, .56, '#17489f'], [.59, .615, '#17489f']] } },
  N700K: { geo: 'n700s', paint: 'n700k', look: { body: '#e3e9ec', roof: '#e3e9ec', skirt: '#98a2a8', stripes: [[.482, .558, '#b3925a'], [.49, .55, '#26355f']] } },
  N700KM: { geo: 'n700s', paint: 'n700km', look: { body: '#f6f6f4', roof: '#f6f6f4', skirt: '#c01526', stripes: [[.586, .598, '#a8142c'], [.865, .9, '#c01526']] } },
  500: { geo: 's500', paint: 's500', look: { body: '#d3d6d9', roof: '#5a72ad', roofTo: .08, skirt: '#8b9096', stripes: [[.29, .49, '#43464c'], [.49, .585, '#1f62b0']] } },
  800: { geo: 's800', paint: 's800', look: { body: '#f5f5f2', roof: '#b81f2c', roofTo: .045, skirt: '#b9bcbd', stripes: [[.603, .621, '#bf1f2b']] } } };
NOSES.N700A = NOSES.N700S;
const V = 1, BODY = .25; // the body's strip takes the lowest quarter of the picture, the nose the rest
const pic = async f => { const i = new Image(); i.src = new URL(f + '?v=' + V, import.meta.url).href; await i.decode(); return i; };
export async function noseParts(key, { THREE, carGeo, detailGeo, texFor, len, Ln, gltf }) {
  const { geo, paint: pt, look } = NOSES[key], p = './trains/' + pt, [G, paint, lamp, rough] = await Promise.all([gltf.loadAsync(new URL('./trains/' + geo + '.glb?v=' + V, import.meta.url).href), pic(p + '.webp'), pic(p + '-lamp.webp'), pic(p + '-rough.webp')]);
  const part = {}; G.scene.updateMatrixWorld(true); G.scene.traverse(o => { if (o.isMesh) part[o.name.split('.')[0]] = o.geometry; });
  return { make: function* () { // the heavy part, called by the page when it has a frame to spare
  const back = carGeo(key, true, true); yield;
  const join = function* (nose) { const P = [], N = [], U = [], I = []; for (const [g, v0, vh] of [[back, 0, BODY], ...nose.map(g => [g, BODY, 1 - BODY])]) { const o = P.length / 3, a = g.attributes, ix = g.index.array;
      for (let i = 0; i < a.position.count; i++) { P.push(a.position.getX(i), a.position.getY(i), a.position.getZ(i)); N.push(a.normal.getX(i), a.normal.getY(i), a.normal.getZ(i)); const v = a.uv.getY(i); U.push(a.uv.getX(i), g === back ? v0 + vh * Math.min(.97, Math.max(.03, v)) : v0 + vh * Math.max(.004, 1 - v)); } // glTF counts a picture from its top edge
      for (let i = 0; i < ix.length; i++) I.push(ix[i] + o); yield; }
    // the last ring of the body and the first of the nose are the same corners: give both the straight body's normals, so no line shows in the light
    const x = len / 2 - Ln, nr = back.attributes.position.count, near = []; for (let i = 0; i < nr; i++) if (Math.abs(P[i * 3] - x) < .01) near.push(i);
    for (let i = nr; i < P.length / 3; i++) if (Math.abs(P[i * 3] - x) < .01) { let b = 0, bd = 9; for (const j of near) { const d = Math.hypot(P[j * 3 + 1] - P[i * 3 + 1], P[j * 3 + 2] - P[i * 3 + 2]); if (d < bd) { bd = d; b = j; } } if (bd < .02) for (let k = 0; k < 3; k++) N[i * 3 + k] = N[b * 3 + k]; }
    yield; // above the floor the light then runs over to the nose's own curve within 1.8 m
    { let c = 0; for (const j of near) c += P[j * 3 + 1] / near.length; const ang = i => Math.atan2(P[i * 3 + 2], P[i * 3 + 1] - c), R = near.map(j => [ang(j), j]).sort((a, b) => a[0] - b[0]);
      for (let i = nr; i < P.length / 3; i++) { const u = (P[i * 3] - x) / 1.8; if (u > 1 || u < -.01 || P[i * 3 + 1] < c - .6) continue; const t = ang(i); let k = R.findIndex(r => r[0] >= t); if (k < 1) continue; const [a0, a] = R[k - 1], [b0, b] = R[k], f = b0 - a0 < 1e-5 ? 0 : (t - a0) / (b0 - a0), w = 1 - u * u * (3 - 2 * u);
        const n = [0, 1, 2].map(k => N[i * 3 + k] * (1 - w) + (N[a * 3 + k] * (1 - f) + N[b * 3 + k] * f) * w), l = Math.hypot(...n) || 1; for (let k = 0; k < 3; k++) N[i * 3 + k] = n[k] / l; } }
    yield; // the two rings are cut into different pieces, so pinholes could show between them: a narrow band just inside closes them
    const on = new Set(near), ib = back.index.array, y0 = near.reduce((t, i) => t + P[i * 3 + 1], 0) / near.length;
    for (let i = 0; i < ib.length; i += 3) for (let e = 0; e < 3; e++) { const a = ib[i + e], b = ib[i + (e + 1) % 3]; if (!on.has(a) || !on.has(b) || on.has(ib[i + (e + 2) % 3])) continue; const o = P.length / 3;
      for (const [q, d] of [[a, .12], [b, .12], [b, -.12], [a, -.12]]) { P.push(x + d, y0 + (P[q * 3 + 1] - y0) * .994, P[q * 3 + 2] * .994); N.push(N[q * 3], N[q * 3 + 1], N[q * 3 + 2]); U.push(U[q * 2], U[q * 2 + 1]); } I.push(o, o + 1, o + 2, o, o + 2, o + 3); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); return g; };
  const strip = texFor(key, true, look); yield; const W = 2048, H = 1024;
  const sheet = (img, s, k, tint, fade) => { const c = document.createElement('canvas'); c.width = W / k; c.height = H / k; const g = c.getContext('2d'); g.drawImage(img, 0, 0, W / k, H / k * (1 - BODY)); if (tint) { g.globalCompositeOperation = 'multiply'; g.fillStyle = tint; g.fillRect(0, 0, c.width, c.height); g.globalCompositeOperation = 'source-over'; }
    if (fade) { const w = c.width * .16, h = H / k * (1 - BODY), q = g.createLinearGradient(w * .06, 0, w, 0); q.addColorStop(0, 'rgb(0,90,0)'); q.addColorStop(1, 'rgba(0,90,0,0)'); g.fillStyle = q; g.fillRect(0, 0, w, h * .84); } // the gloss runs into the body's own (the nose's base is the left edge)
    g.drawImage(s.image, 0, H / k * (1 - BODY), W / k, H / k * BODY); const t = new THREE.CanvasTexture(c); t.anisotropy = 8; s.dispose(); return t; };
  const lead = [sheet(paint, strip[0], 1)]; yield; lead.push(sheet(lamp, strip[1], 2, '#fff2c0')); yield; lead.push(sheet(rough, strip[2], 2, null, true)); yield; const mid = texFor(key, false, look); yield; const g1 = yield* join([part.near, part.wipers]); yield; const g2 = yield* join([part.far]); yield; const d1 = detailGeo(key, true, 0, true); yield; lead[0].colorSpace = THREE.SRGBColorSpace;
  return { lead, mid, geo: { lead: g1, leadF: g2, leadC: null, doordl: null, vs: BODY, dl: d1, dlL: detailGeo(key, true, 1, true) } }; } };
}
