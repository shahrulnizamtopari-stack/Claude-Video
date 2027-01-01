// Shared shader pieces: height haze, noise, and a helper that adds code to the stock lit material (keeps shadows and sky light).
import { THREE, V } from "./util.js";
export const HAZE = `
uniform vec3 hzCol, hzSun, hzDir; uniform vec4 hzP;
vec3 hazeColor(vec3 d){ float s = pow(max(dot(normalize(d), hzDir), 0.0), 5.0); return mix(hzCol, hzSun, s * 0.65); }
float hazeAmt(vec3 a, vec3 b){ vec3 d = b - a; float L = length(d); float k = d.y / hzP.y; float f = abs(k) < 1e-3 ? 1.0 : (1.0 - exp(-k)) / k; float od = L * (hzP.x * exp(-max(a.y, 0.0) / hzP.y) * f + hzP.z); return clamp(1.0 - exp(-od), 0.0, hzP.w); }`;
export const hz = { hzCol: { value: new THREE.Color(0.55, 0.63, 0.68) }, hzSun: { value: new THREE.Color(0.95, 0.86, 0.7) }, hzDir: { value: V(0, 0, 1) }, hzP: { value: new THREE.Vector4(0.0003, 150, 0.00006, 0.985) } };
// wP: x on, y density, z front face of the water (nothing beyond it is wet), w caustics; the sea level is y = 0
export const WATER = `
uniform vec4 wP; uniform vec3 wA, wB; uniform float wT, wE, wD;
float wLen(vec3 C, vec3 P){ vec3 d = P - C; float a = 0.0, b = 1.0; float ey = wE; if (abs(d.y) < 1e-4) { if (C.y > ey) return 0.0; } else { float t = (ey - C.y) / d.y; if (d.y < 0.0) a = max(a, t); else b = min(b, t); } if (abs(d.z) < 1e-4) { if (C.z > wP.z) return 0.0; } else { float t = (wP.z - C.z) / d.z; if (d.z < 0.0) a = max(a, t); else b = min(b, t); } return max(b - a, 0.0) * length(d); }
float wCa(vec2 p){ p *= 0.22; float c = 0.0; for (int i = 0; i < 3; i++) { float a = float(i) * 2.1 + 0.4; vec2 q = mat2(cos(a), sin(a), -sin(a), cos(a)) * p * (1.0 + 0.5 * float(i)); q += 0.7 * sin(q.yx * 1.3 + wT * (0.5 + 0.2 * float(i))); c += pow(1.0 - abs(sin(q.x + 0.6 * sin(q.y))), 3.0); } return c / 3.0; }
vec3 wCol(vec3 c, vec3 C, vec3 P){ if (wP.x < 0.5) return c; float L = wLen(C, P); if (P.y < wE && P.z < wP.z) { float dp = wE - P.y; c *= exp(-dp * vec3(0.040, 0.0085, 0.0065) * wP.y) * (0.72 + wP.w * 1.5 * wCa(P.xz + P.y * 0.35) * exp(-dp * 0.022)); } if (L <= 0.0) return c; vec3 tr = exp(-L * vec3(0.042, 0.0125, 0.0105) * wP.y); vec3 M = normalize(P - C); float e0 = C.z > wP.z && M.z < 0.0 ? (wP.z - C.z) / M.z : C.y > wE && M.y < 0.0 ? (wE - C.y) / M.y : 0.0; float dm = clamp((wE - C.y - M.y * (e0 + min(L, 85.0) * 0.5)) / wD, 0.0, 1.0); vec3 S = mix(wA, wB, pow(dm, 0.8)); S *= 1.0 + 0.9 * smoothstep(-0.2, 0.9, M.y); return c * tr + S * (1.0 - tr); }`;
export const wat = { wP: { value: new THREE.Vector4(1, 1, 1e6, 0) }, wA: { value: new THREE.Color(0.055, 0.30, 0.34) }, wB: { value: new THREE.Color(0.008, 0.075, 0.115) }, wT: { value: 0 }, wE: { value: -0.02 }, wD: { value: 13 } };
THREE.ShaderChunk.fog_pars_vertex = "#ifdef USE_FOG\nvarying vec3 vHz;\n#endif";
THREE.ShaderChunk.fog_vertex = "#ifdef USE_FOG\nvHz = (inverse(viewMatrix) * mvPosition).xyz;\n#endif";
THREE.ShaderChunk.fog_pars_fragment = `#ifdef USE_FOG\nvarying vec3 vHz;\n${HAZE}\n${WATER}\n#endif`;
THREE.ShaderChunk.fog_fragment = "#ifdef USE_FOG\n{ \n#ifdef SEA_SURF\nvec3 hp = vec3(vHz.x, max(vHz.y, wE + 0.02), vHz.z);\n#else\nvec3 hp = vHz;\n#endif\nfloat wl = wP.x > 0.5 ? wLen(cameraPosition, hp) / max(length(hp - cameraPosition), 0.01) : 0.0; gl_FragColor.rgb = mix(gl_FragColor.rgb, hazeColor(hp - cameraPosition), hazeAmt(cameraPosition, hp) * (1.0 - wl)); gl_FragColor.rgb = wCol(gl_FragColor.rgb, cameraPosition, hp); }\n#endif";
export const NOISE = `
float h21(vec2 p){ vec3 q = fract(mod(p, 1021.0).xyx * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(h21(i), h21(i+vec2(1,0)), f.x), mix(h21(i+vec2(0,1)), h21(i+vec2(1,1)), f.x), f.y); }`;
// p: { u, vPars, vNorm, vPos, fPars, fCol, fRough, fMetal, fNorm, fLit } ; each string goes after the matching stock chunk
export function patch(m, p = {}) {
  m.userData.hz = 1; m.onBeforeCompile = (s) => { Object.assign(s.uniforms, hz, wat, p.u || {});
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\n" + (p.vPars || "")).replace("#include <beginnormal_vertex>", "#include <beginnormal_vertex>\n" + (p.vNorm || "")).replace("#include <begin_vertex>", "#include <begin_vertex>\n" + (p.vPos || ""));
    s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\n" + (p.fPars || "")).replace("#include <color_fragment>", "#include <color_fragment>\n" + (p.fCol || "")).replace("#include <roughnessmap_fragment>", "#include <roughnessmap_fragment>\n" + (p.fRough || "")).replace("#include <metalnessmap_fragment>", "#include <metalnessmap_fragment>\n" + (p.fMetal || "")).replace("#include <normal_fragment_maps>", "#include <normal_fragment_maps>\n" + (p.fNorm || "")).replace("#include <opaque_fragment>", (p.fLit || "") + "\n#include <opaque_fragment>"); };
  if (p.key) m.customProgramCacheKey = () => p.key; return m; }
export function depthOf(p) { const d = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, alphaTest: p.alphaTest || 0, map: p.map || null, side: THREE.DoubleSide }); d.onBeforeCompile = (s) => { Object.assign(s.uniforms, p.u || {}); s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\n" + (p.vPars || "")).replace("#include <begin_vertex>", "#include <begin_vertex>\n" + (p.vPos || "")); if (p.fKill) s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\n" + (p.fPars || "")).replace("#include <map_fragment>", "#include <map_fragment>\n" + p.fKill); }; if (p.key) d.customProgramCacheKey = () => p.key + "d"; return d; }
