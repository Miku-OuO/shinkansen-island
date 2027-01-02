// 設定選單：每個人自己的操作方向、視角靈敏度、走路速度與聲音，存在自己的瀏覽器（localStorage）
(() => {
  const KEY = 'si_set', DEF = { invX: false, invY: false, sens: 100, walk: 100, sfxVol: 100, musVol: 55, atc: true, drvL: false, cabZ: 40, qual: 'auto', fps: false, me: 'm' };
  const S = Object.assign({}, DEF);
  try { Object.assign(S, JSON.parse(localStorage.getItem(KEY) || '{}')); } catch (e) { }
  for (const k of ['sens', 'walk', 'sfxVol', 'musVol', 'cabZ']) { const v = +S[k]; S[k] = isFinite(v) ? v : DEF[k]; }
  delete S.nose; S.invX = !!S.invX; S.invY = !!S.invY; S.atc = S.atc !== false; S.drvL = !!S.drvL; S.fps = !!S.fps; if (!['auto', 'high', 'mid', 'low'].includes(S.qual)) S.qual = 'auto'; if (!['m', 'f', 'off'].includes(S.me)) S.me = 'm';
  // the 3D sound switch already had its own key; keep it so earlier choices still count
  const sndOn = () => { try { return localStorage.getItem('si_snd') === '1'; } catch (e) { return false; } };
  window.SISET = S;
  const save = () => { try { const o = {}; for (const k in DEF) o[k] = S[k]; localStorage.setItem(KEY, JSON.stringify(o)); } catch (e) { } };
  const changed = () => { save(); (window.SISET_HOOKS || []).forEach(f => { try { f(S); } catch (e) { } }); };
  window.SISET_HOOKS = window.SISET_HOOKS || [];

  const css = document.createElement('style');
  css.textContent = `#sett{position:fixed;inset:0;z-index:60;display:none;align-items:center;justify-content:center;background:#0008;padding:12px}#sett.on{display:flex}
#sett .bx{width:100%;max-width:400px;max-height:calc(100% - 8px);overflow:auto;background:var(--card);color:var(--cardink);border-radius:16px;box-shadow:0 8px 30px #000a;padding:12px 16px 14px;-webkit-user-select:none;user-select:none;touch-action:pan-y}
#sett h2{margin:0 0 4px;font-size:19px;font-weight:800;display:flex;align-items:center}
#sett h2 button{margin-left:auto;background:#e4dcc8;border-radius:10px;width:38px;height:38px;font-size:18px;color:#444}
#sett h3{margin:12px 0 2px;font-size:13px;color:var(--sub);font-weight:800;letter-spacing:.05em}
#sett .r{display:flex;align-items:center;gap:10px;padding:7px 0;border-top:1px solid #e1d8c2;font-size:15px}
#sett h3+.r{border-top:0}
#sett .r>span{flex:1}#sett .r small{display:block;font-size:12px;color:var(--sub)}
#sett .r output{width:48px;text-align:right;font-weight:800;font-variant-numeric:tabular-nums}
#sett select{height:36px;border-radius:10px;border:1px solid #cfc6b0;background:#fff;color:#222;font:700 15px/1 inherit;font-family:inherit;padding:0 8px}
#sett input[type=range]{width:132px;accent-color:#1d5bc4;touch-action:pan-x}
#sett .sw{appearance:none;-webkit-appearance:none;width:48px;height:28px;border-radius:999px;background:#cfc6b0;position:relative;cursor:pointer;flex:none;margin:0;transition:background .15s}
#sett .sw::after{content:'';position:absolute;top:3px;left:3px;width:22px;height:22px;border-radius:50%;background:#fff;box-shadow:0 1px 3px #0005;transition:left .15s}
#sett .sw:checked{background:#1d5bc4}#sett .sw:checked::after{left:23px}
#sett .sw:focus-visible,#sett input[type=range]:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
#sett .ft{display:flex;gap:8px;margin-top:12px}#sett .ft button{flex:1;height:42px;border-radius:12px;font-weight:800}
#sett .cp{background:#1d5bc4;color:#fff;height:38px;min-width:84px;padding:0 14px;border-radius:10px;font-weight:800}#sett .rs{background:#e4dcc8;color:#444}#sett .ok{background:#1d5bc4;color:#fff}
#sett p{margin:10px 0 0;font-size:12px;color:var(--sub)}#sett p a{color:#1d5bc4;font-weight:700}`;
  document.head.appendChild(css);

  const el = document.createElement('div'); el.id = 'sett'; el.setAttribute('role', 'dialog'); el.setAttribute('aria-modal', 'true'); el.setAttribute('aria-label', '設定');
  const sw = (k, t, sub) => `<label class="r"><span>${t}${sub ? `<small>${sub}</small>` : ''}</span><input type="checkbox" class="sw" data-k="${k}"></label>`;
  const sl = (k, t, min, max, step, sub) => `<label class="r"><span>${t}${sub ? `<small>${sub}</small>` : ''}</span><input type="range" data-k="${k}" min="${min}" max="${max}" step="${step}"><output data-o="${k}"></output></label>`;
  el.innerHTML = `<div class="bx"><h2>設定<button class="x" aria-label="關閉">×</button></h2>
<h3>操作方向</h3>${sw('invY', '上下反轉', '看上看下的方向相反，手指和滑鼠都適用')}${sw('invX', '左右反轉', '轉左轉右的方向相反，手指和滑鼠都適用')}
<h3>視角與走路</h3>${sl('sens', '視角靈敏度', 30, 250, 5, '手指拖動或滑鼠移動時畫面轉多快')}${sl('walk', '走路速度', 50, 200, 5, '車廂、月台和車站裡走動的速度')}${sl('cabZ', '駕駛室視野', 0, 100, 5, '數字越大越靠近車窗；在駕駛室也能用雙指或滑鼠滾輪縮放')}
<h3>自己的樣子</h3><label class="r"><span>在車裡看得到自己<small>低頭和照鏡子時看得到，坐下、走路、駕駛都會跟著動</small></span><select data-k="me"><option value="m">男生</option><option value="f">女生</option><option value="off">不顯示</option></select></label>
<h3>畫面</h3><label class="r"><span>3D 畫質<small>自動：畫面變慢時先降低遠景的清晰度，順了再調回來</small></span><select data-k="qual"><option value="auto">自動</option><option value="high">高</option><option value="mid">中</option><option value="low">低</option></select></label>${sw('fps', '顯示 fps', '在上方用一小行顯示每秒畫了幾格')}
<div class="r" id="rec" hidden><span>掉格紀錄<small>開著 fps 顯示時，變慢的時刻會記在這支手機裡，不會傳出去</small></span><button class="cp">複製</button></div>
<h3>聲音</h3>${sw('sfx', '3D 音效', '跟車時的行駛聲、車門鈴聲')}${sl('sfxVol', '音效音量', 0, 100, 5)}${sl('musVol', '鋼琴配樂音量', 0, 100, 5)}
<h3>駕駛模式</h3>${sw('atc', 'ATC 自動煞車', '超速時自動幫你煞車；關掉就要自己小心，可能會過站或撞車擋')}${sw('drvL', '操作桿放左邊', '加速煞車的操作桿改放在畫面左邊')}
<div class="ft"><button class="rs">恢復預設</button><button class="ok">完成</button></div>
<p>設定只存在這個瀏覽器，換手機或電腦要再設一次。</p>
<h3>角色出處</h3>
<p>車上偶爾會遇到東北ずん子、ずんだもん和初音ミク。這是個人做的非營利網站，不是官方作品。</p>
<p><span>東北ずん子、ずんだもん：依照東北ずん子・ずんだもんプロジェクト的使用規範繪製</span> <a href="https://zunko.jp/guideline.html" target="_blank" rel="noopener">zunko.jp</a></p>
<p><span>初音ミク：這個作品依照 Piapro Character License，描繪 Crypton Future Media, INC. 的角色「初音ミク」</span> <a href="https://piapro.jp/license/pcl/summary" target="_blank" rel="noopener">PCL</a></p></div>`;
  document.body.appendChild(el);

  const fill = () => {
    el.querySelectorAll('[data-k]').forEach(i => { const k = i.dataset.k; if (i.type === 'checkbox') i.checked = k === 'sfx' ? sndOn() : !!S[k]; else i.value = S[k]; });
    el.querySelector('#rec').hidden = !S.fps || !window.SKREC;
    el.querySelectorAll('[data-o]').forEach(o => { o.textContent = S[o.dataset.o] + '%'; });
  };
  el.addEventListener('input', e => { const i = e.target, k = i.dataset && i.dataset.k; if (!k) return;
    if (k === 'sfx') { try { localStorage.setItem('si_snd', i.checked ? '1' : '0'); } catch (er) { } }
    else S[k] = i.type === 'checkbox' ? i.checked : i.tagName === 'SELECT' ? i.value : +i.value;
    fill(); changed(); });
  let back = null;
  const close = () => { el.classList.remove('on'); if (back && back.focus) back.focus(); };
  window.openSettings = () => { back = document.activeElement; fill(); el.classList.add('on'); const f = el.querySelector('.ok'); f && f.focus(); };
  // the record of late frames (drops.js), copied as text
  const cp = el.querySelector('.cp'), cpSay = t => { cp.textContent = t; clearTimeout(cp.t); cp.t = setTimeout(() => { cp.textContent = '複製'; }, 2500); };
  const cpText = async s => { try { await navigator.clipboard.writeText(s); return true; } catch (e) { } const a = document.createElement('textarea'); a.value = s; a.style.cssText = 'position:fixed;left:0;top:0;opacity:0;user-select:text;-webkit-user-select:text'; el.appendChild(a); a.select(); a.setSelectionRange(0, s.length); let ok = false; try { ok = document.execCommand('copy'); } catch (e) { } a.remove(); return ok; };
  cp.onclick = async () => cpSay(await cpText(window.SKREC.text()) ? '已複製' : '複製失敗');
  el.querySelector('.x').onclick = close; el.querySelector('.ok').onclick = close;
  el.querySelector('.rs').onclick = () => { Object.assign(S, DEF); fill(); changed(); };
  el.addEventListener('pointerdown', e => { if (e.target === el) close(); });
  addEventListener('keydown', e => { if (el.classList.contains('on') && e.key === 'Escape') { e.preventDefault(); close(); } }, true);
  // keys typed while the panel is open must not walk the passenger around behind it
  ['keydown', 'keyup'].forEach(t => el.addEventListener(t, e => e.stopPropagation()));
  const b = document.getElementById('set'); if (b) b.onclick = () => window.openSettings();
})();
