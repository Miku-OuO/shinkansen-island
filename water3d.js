// Water in the 3D view: rivers and lakes drawn by the ground's own shader, and the sheet of the sea, both alike.
// The worker (wet.js) sends a picture of how far every spot is from the water's edge, so the edge stays sharp however near one stands. The water takes
// its light and shadows like the ground; what it mirrors (the sky, darker towards the hills and under the banks) and its ripples are laid over it.
import * as THREE from 'https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js';
const FN = `uniform float uT; uniform sampler2D uDtN; uniform vec3 uSunD, uSunC;
vec2 rvSlope(vec2 p, float cd) { vec2 g = texture2D(uDtN, p / 41. + vec2(uT * .011, uT * .007)).rg - .502; if (cd < 900.) g += (texture2D(uDtN, p / 29. - vec2(uT * .009, -uT * .013)).rg - .502) * (1. - smoothstep(600., 900., cd)); g *= .16;
  if (cd < 420.) g += (texture2D(uDtN, p / 7.3 + vec2(uT * .05, -uT * .04)).rg + texture2D(uDtN, p / 5.1 - vec2(uT * .06, uT * .035)).rg - 1.004) * .13 * (1. - smoothstep(90., 420., cd)); return g * (1. - .75 * smoothstep(300., 2500., cd)); }
// xyz: what is mirrored, w: how much of it
vec4 rvMirror(vec3 wp, float edge, vec3 sky) { vec3 V = cameraPosition - wp; float cd = length(V); V /= cd; vec2 g = rvSlope(wp.xz, cd); vec3 N = normalize(vec3(-g.x, 1., -g.y)); float c = max(dot(N, V), .02), F = .02 + .9 * pow(1. - c, 5.); vec3 Q = reflect(-V, N); Q.y = abs(Q.y);
  vec3 col = mix(mix(sky * vec3(.36, .42, .4), sky * vec3(.93, .97, 1.), smoothstep(.03, .22, Q.y + g.x * .3)), sky * vec3(.52, .68, .92), smoothstep(.15, .8, Q.y)); col = mix(col * vec3(.42, .5, .45), col, smoothstep(0., 9., edge + g.y * 6.) * .75 + .25);
  return vec4(col + uSunC * pow(max(dot(Q, uSunD), 0.), 420.) * .4 / max(F, .05), F); }
`;
// gl2: older browsers know no one-colour picture but the grey one. w null: a dry piece of ground by the sea, one spot far from any river
let DRY = null; export function wetTex(w, gl2) { if (!w && DRY) return DRY; const t = new THREE.DataTexture(w ? w.tex : new Uint8Array([255]), w ? w.S : 1, w ? w.S : 1, gl2 ? THREE.RedFormat : THREE.LuminanceFormat); if (!w) { t.needsUpdate = true; return DRY = t; } t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t; }
// U: the shared uniforms (uT, uSunD, uSunC). Goes on last, after everything else that changes the ground's shader
export function rivPatch(m, tex, U) { const p = m.onBeforeCompile, k = m.customProgramCacheKey(); m.onBeforeCompile = (s, r) => { p.call(m, s, r); s.uniforms.uWetT = { value: tex }; for (const q of ['uT', 'uSunD', 'uSunC']) s.uniforms[q] = U[q];
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vRv;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvRv = uv;');
    s.fragmentShader = s.fragmentShader.replace('uniform sampler2D uDet, uDtN;', 'uniform sampler2D uDet;').replace('#include <common>', '#include <common>\nuniform sampler2D uWetT; varying vec2 vRv; float rvK = 0., rvE = 0.;\n' + FN)
      .replace('/*water*/', `float rvS = (texture2D(uWetT, vRv).r * 255. - 128.) * .25, rvD = distance(vDW, cameraPosition), rvJ = 0.;
        #if __VERSION__ >= 300
        float rvA = clamp(fwidth(rvS) * .7, .12, 12.);
        #else
        float rvA = max(.35, rvD * .0016);
        #endif
        if (rvS < 6. || vDW.y < -.55) { if (rvD < 500. && rvS > -6.) rvJ = (texture2D(uDet, vDW.xz / 9.).r - .5) * 1.5 * (1. - smoothstep(200., 500., rvD)); // no bank is drawn with a ruler
          rvS += rvJ; rvK = max(1. - smoothstep(-rvA, rvA, rvS), 1. - smoothstep(-.8, -.6, vDW.y)); rvE = vDW.y < -.8 ? 30. : max(-rvS, 0.); open = rvK > .995 && rvE > 9.; if (open) diffuseColor.rgb = vec3(.016, .05, .055); } // out on the open water nothing of the ground shows: its colours need no working out
        `)
      .replace('#include <color_fragment>', `#include <color_fragment>
      if (!open && rvS < 6.) { diffuseColor.rgb *= 1. - .42 * (1. - rvK) * (1. - smoothstep(.4, 3.5, rvS)) * (1. - smoothstep(400., 1500., rvD)); // wet stones and earth beside it
        if (rvK > 0.) { vec3 bed = diffuseColor.rgb * .5, wc = mix(mix(bed, vec3(.05, .075, .06), .45), mix(bed, vec3(.016, .05, .055), smoothstep(3., 9., rvE) * .35 + .65), smoothstep(0., 5., rvE)); diffuseColor.rgb = mix(diffuseColor.rgb, wc, rvK); } }`)
      .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nif (rvK > 0.) normal = normalize(mix(normal, (viewMatrix * vec4(0., 1., 0., 0.)).xyz, rvK));')
      .replace('#include <fog_fragment>', `#ifdef USE_FOG
      if (rvK > .01) { vec4 q = rvMirror(vDW, rvE, fogColor); gl_FragColor.rgb = mix(gl_FragColor.rgb, q.rgb, clamp(q.w, 0., 1.) * rvK); }
      #endif
      #include <fog_fragment>`); }; m.customProgramCacheKey = () => k + 'riv'; return m; }
// the sheet of the sea: the same water, through which the bed shows a little
// far: the wide sheet round the near map; where the near map lies over it, it stops at once
export function seaPatch(m, U, noise, far) { m.onBeforeCompile = s => { for (const q of ['uT', 'uSunD', 'uSunC']) s.uniforms[q] = U[q]; s.uniforms.uDtN = { value: noise }; if (far) s.uniforms.uNearB = U.uNearB; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vDW;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvDW = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vDW;\n' + (far ? 'uniform vec4 uNearB;\n' : '') + FN).replace('#include <clipping_planes_fragment>', far ? '#include <clipping_planes_fragment>\nif (vDW.x > uNearB.x + 40. && vDW.z > uNearB.y + 40. && vDW.x < uNearB.z - 40. && vDW.z < uNearB.w - 40.) discard;' : '#include <clipping_planes_fragment>').replace('#include <fog_fragment>', `#ifdef USE_FOG
      { vec4 q = rvMirror(vDW, 30., fogColor); float F = clamp(q.w, 0., 1.), a = 1. - (1. - gl_FragColor.a) * (1. - F); gl_FragColor.rgb = mix(gl_FragColor.rgb, q.rgb, F / max(a, .01)); gl_FragColor.a = a; }
      #endif
      #include <fog_fragment>`); }; m.customProgramCacheKey = () => 'sea' + (far ? 'far' : ''); return m; }
