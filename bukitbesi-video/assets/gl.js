// Shared shader pieces: layered haze, noise, and a small helper that adds code to the stock lit material (keeps shadows and sky light).
import { THREE, V } from "./util.js";
export const HAZE = `
uniform vec3 hzCol, hzSun, hzDir; uniform vec4 hzP; uniform vec2 hzH;
vec3 hazeColor(vec3 d){ float s = pow(max(dot(normalize(d), hzDir), 0.0), 4.0); return mix(hzCol, hzSun, s * 0.7); }
float hzLayer(float y0, float dy, float L, float H){ float k = dy / H; float e0 = max(y0, 0.0) / H; return L * (abs(k) < 1e-3 ? exp(-e0) : (exp(-e0) - exp(-min(e0 + k, 80.0) * step(-20.0, e0 + k))) / k); }
float hazeAmt(vec3 a, vec3 b){ vec3 d = b - a; float L = length(d); float od = hzP.x * hzLayer(a.y - hzP.y, d.y, L, hzH.x) + hzP.z * hzLayer(a.y, d.y, L, hzH.y); return clamp(1.0 - exp(-od), 0.0, hzP.w); }`;
export const TUN = `uniform vec4 tnA, tnB; uniform vec4 tnL;
float tunDark(vec3 w){ vec2 q = w.xz - tnA.xy; float u = dot(q, tnA.zw), v = dot(q, vec2(-tnA.w, tnA.z)); float fy = mix(tnB.y, tnB.z, clamp(u / tnB.x, 0.0, 1.0)); if (u < 0.0 || u > tnB.x || abs(v) > 2.6 || w.y > fy + 5.3 || w.y < fy - 2.0) return 1.0; float e = min(u, tnB.x - u); return clamp(0.012 + exp(-e / 7.0) + 0.6 * exp(-e / 2.0) + tnL.x * (0.16 + 0.3 * pow(0.5 + 0.5 * cos(u * 6.2832 / 12.0), 3.0)) + tnL.y * exp(-abs(u - tnL.z) / 16.0), 0.0, 1.0); }`;
export const tnU = { tnA: { value: new THREE.Vector4(0, 0, 1, 0) }, tnB: { value: new THREE.Vector4(1, 0, 0, 0) }, tnL: { value: new THREE.Vector4(0, 0, 0, 0) } };
export const hz = { hzCol: { value: new THREE.Color(0.6, 0.67, 0.7) }, hzSun: { value: new THREE.Color(1.0, 0.88, 0.7) }, hzDir: { value: V(0, 0, 1) }, hzP: { value: new THREE.Vector4(0.0003, 15, 0.00006, 0.985) }, hzH: { value: new THREE.Vector2(110, 1700) } };
THREE.ShaderChunk.fog_pars_vertex = "#ifdef USE_FOG\nvarying vec3 vHz;\n#endif";
THREE.ShaderChunk.fog_vertex = "#ifdef USE_FOG\nvHz = (inverse(viewMatrix) * mvPosition).xyz;\n#endif";
THREE.ShaderChunk.fog_pars_fragment = `#ifdef USE_FOG\nvarying vec3 vHz;\n${HAZE}\n${TUN}\n#endif`;
THREE.ShaderChunk.fog_fragment = "#ifdef USE_FOG\n{ float tk = tunDark(vHz); gl_FragColor.rgb *= tk; gl_FragColor.rgb = mix(gl_FragColor.rgb, hazeColor(vHz - cameraPosition), hazeAmt(cameraPosition, vHz) * smoothstep(0.0, 0.7, tk)); }\n#endif";
export const NOISE = `
float h21(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(h21(i), h21(i+vec2(1,0)), f.x), mix(h21(i+vec2(0,1)), h21(i+vec2(1,1)), f.x), f.y); }`;
// p: { u, vPars, vNorm, vPos, fPars, fCol, fNorm, fRough, fEnd } ; strings are placed after the matching stock chunk
export function patch(m, p = {}) {
  m.userData.hz = 1; m.onBeforeCompile = (s) => { Object.assign(s.uniforms, hz, tnU, p.u || {});
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\n" + (p.vPars || "")).replace("#include <beginnormal_vertex>", "#include <beginnormal_vertex>\n" + (p.vNorm || "")).replace("#include <begin_vertex>", "#include <begin_vertex>\n" + (p.vPos || ""));
    s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\n" + (p.fPars || "")).replace("#include <color_fragment>", "#include <color_fragment>\n" + (p.fCol || "")).replace("#include <roughnessmap_fragment>", "#include <roughnessmap_fragment>\n" + (p.fRough || "")).replace("#include <normal_fragment_maps>", "#include <normal_fragment_maps>\n" + (p.fNorm || "")).replace("#include <opaque_fragment>", (p.fLit || "") + "\n#include <opaque_fragment>"); };
  if (p.key) m.customProgramCacheKey = () => p.key; return m; }
export function depthOf(p) { const d = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, alphaTest: p.alphaTest || 0, map: p.map || null, side: p.side || THREE.FrontSide }); d.onBeforeCompile = (s) => { Object.assign(s.uniforms, p.u || {}); s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\n" + (p.vPars || "")).replace("#include <begin_vertex>", "#include <begin_vertex>\n" + (p.vPos || "")); if (p.fKill) s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\n" + (p.fPars || "")).replace("#include <map_fragment>", "#include <map_fragment>\n" + p.fKill); }; if (p.key) d.customProgramCacheKey = () => p.key + "d"; return d; }
