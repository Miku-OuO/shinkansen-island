// End cars whose nose was modelled in Blender (tools/nose/, run once by hand; the page only loads the result).
// trains/<key>.glb holds the nose in two versions, near and far, and the wipers; three small pictures hold paint, lamps and gloss.
// The straight part of the car behind the nose stays the page's own, so doors, windows and the gangway work as before.
// series: which shape, which paint, and the body colours that go with that paint
export const NOSES = { E5: { geo: 'e5', paint: 'e5', look: { roof: '#0a9288', body: '#f1f2f0', skirt: '#aeb5ba', stripes: [[.47, .51, '#e6489a']] } } };
const V = 1, BODY = .25; // the body's strip takes the lowest quarter of the picture, the nose the rest
const pic = async f => { const i = new Image(); i.src = new URL(f + '?v=' + V, import.meta.url).href; await i.decode(); return i; };
export async function noseParts(key, { THREE, carGeo, detailGeo, texFor, len, Ln, gltf }) {
  const { geo, paint: pt, look } = NOSES[key], p = './trains/' + pt, [G, paint, lamp, rough] = await Promise.all([gltf.loadAsync(new URL('./trains/' + geo + '.glb?v=' + V, import.meta.url).href), pic(p + '.webp'), pic(p + '-lamp.webp'), pic(p + '-rough.webp')]);
  const part = {}; G.scene.updateMatrixWorld(true); G.scene.traverse(o => { if (o.isMesh) part[o.name.split('.')[0]] = o.geometry; });
  return { make: () => { // the heavy part, called by the page when it has a frame to spare
  const back = carGeo(key, true, true);
  const join = nose => { const P = [], N = [], U = [], I = []; for (const [g, v0, vh] of [[back, 0, BODY], ...nose.map(g => [g, BODY, 1 - BODY])]) { const o = P.length / 3, a = g.attributes, ix = g.index.array;
      for (let i = 0; i < a.position.count; i++) { P.push(a.position.getX(i), a.position.getY(i), a.position.getZ(i)); N.push(a.normal.getX(i), a.normal.getY(i), a.normal.getZ(i)); const v = a.uv.getY(i); U.push(a.uv.getX(i), g === back ? v0 + vh * Math.min(.97, Math.max(.03, v)) : v0 + vh * Math.max(.004, 1 - v)); } // glTF counts a picture from its top edge
      for (let i = 0; i < ix.length; i++) I.push(ix[i] + o); }
    // the last ring of the body and the first of the nose are the same corners: give both the straight body's normals, so no line shows in the light
    const x = len / 2 - Ln, nr = back.attributes.position.count, near = []; for (let i = 0; i < nr; i++) if (Math.abs(P[i * 3] - x) < .01) near.push(i);
    for (let i = nr; i < P.length / 3; i++) if (Math.abs(P[i * 3] - x) < .01) { let b = 0, bd = 9; for (const j of near) { const d = Math.hypot(P[j * 3 + 1] - P[i * 3 + 1], P[j * 3 + 2] - P[i * 3 + 2]); if (d < bd) { bd = d; b = j; } } if (bd < .02) for (let k = 0; k < 3; k++) N[i * 3 + k] = N[b * 3 + k]; }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); return g; };
  const strip = texFor(key, true, look), W = 2048, H = 1024;
  const sheet = (img, s, k, tint) => { const c = document.createElement('canvas'); c.width = W / k; c.height = H / k; const g = c.getContext('2d'); g.drawImage(img, 0, 0, W / k, H / k * (1 - BODY)); if (tint) { g.globalCompositeOperation = 'multiply'; g.fillStyle = tint; g.fillRect(0, 0, c.width, c.height); g.globalCompositeOperation = 'source-over'; }
    g.drawImage(s.image, 0, H / k * (1 - BODY), W / k, H / k * BODY); const t = new THREE.CanvasTexture(c); t.anisotropy = 8; s.dispose(); return t; };
  const lead = [sheet(paint, strip[0], 1), sheet(lamp, strip[1], 2, '#fff2c0'), sheet(rough, strip[2], 2)]; lead[0].colorSpace = THREE.SRGBColorSpace;
  return { lead, mid: texFor(key, false, look), geo: { lead: join([part.near, part.wipers]), leadF: join([part.far]), leadC: null, doordl: null, vs: BODY, dl: detailGeo(key, true, 0, true), dlL: detailGeo(key, true, 1, true) } }; } };
}
