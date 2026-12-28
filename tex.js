// 圖檔在背景解碼：three.js 的 TextureLoader 會等到要畫的那一格才解壓縮圖檔（手機上一張 2048 的圖 50 到 100 毫秒），這裡改成先在別的執行緒解好。
import * as THREE from 'https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js';
// Only in Chrome and its relatives, where createImageBitmap from a file decodes off the page's thread and knows how to turn the picture over
const P = THREE.TextureLoader.prototype, old = P.load, can = /Chrome\/(\d+)/.exec(navigator.userAgent), go = typeof createImageBitmap === 'function' && can && +can[1] >= 100;
const bmp = (b, flip) => createImageBitmap(b, { premultiplyAlpha: 'none', colorSpaceConversion: 'none', imageOrientation: flip ? 'flipY' : 'none' });
if (go && !P.__bmp) { P.__bmp = 1; P.load = function (url, ok, prog, no) {
  const t = new THREE.Texture(), set = im => { t.image = im; t.needsUpdate = true; }; if (this.flip !== undefined) t.flipY = this.flip;
  fetch(this.manager.resolveURL((this.path || '') + url)).then(r => { if (!r.ok) throw Error(r.status + ' ' + url); return r.blob(); }).then(async b => { let f = t.flipY; set(await bmp(b, f)); if (ok) ok(t);
    await new Promise(r => setTimeout(r)); if (t.flipY !== f) set(await bmp(b, t.flipY)); /* turned over only after it had come */ }).catch(e => { if (no) no(e); else console.warn('texture', e); });
  return t; }; }
