// Shared shader pieces: height haze, noise, and a helper that adds code to the stock lit material (keeps shadows and sky light).
import { THREE, V } from "./util.js";
export const HAZE = `
uniform vec3 hzCol, hzSun, hzDir; uniform vec4 hzP;
vec3 hazeColor(vec3 d){ float s = pow(max(dot(normalize(d), hzDir), 0.0), 5.0); return mix(hzCol, hzSun, s * 0.65); }
float hazeAmt(vec3 a, vec3 b){ vec3 d = b - a; float L = length(d); float k = d.y / hzP.y; float f = abs(k) < 1e-3 ? 1.0 : (1.0 - exp(-k)) / k; float od = L * (hzP.x * exp(-max(a.y, 0.0) / hzP.y) * f + hzP.z); return clamp(1.0 - exp(-od), 0.0, hzP.w); }`;
export const hz = { hzCol: { value: new THREE.Color(0.55, 0.63, 0.68) }, hzSun: { value: new THREE.Color(0.95, 0.86, 0.7) }, hzDir: { value: V(0, 0, 1) }, hzP: { value: new THREE.Vector4(0.0003, 150, 0.00006, 0.985) } };
THREE.ShaderChunk.fog_pars_vertex = "#ifdef USE_FOG\nvarying vec3 vHz;\n#endif";
THREE.ShaderChunk.fog_vertex = "#ifdef USE_FOG\nvHz = (inverse(viewMatrix) * mvPosition).xyz;\n#endif";
THREE.ShaderChunk.fog_pars_fragment = `#ifdef USE_FOG\nvarying vec3 vHz;\n${HAZE}\n#endif`;
THREE.ShaderChunk.fog_fragment = "#ifdef USE_FOG\n{ gl_FragColor.rgb = mix(gl_FragColor.rgb, hazeColor(vHz - cameraPosition), hazeAmt(cameraPosition, vHz)); }\n#endif";
export const NOISE = `
float h21(vec2 p){ vec3 q = fract(mod(p, 1021.0).xyx * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(h21(i), h21(i+vec2(1,0)), f.x), mix(h21(i+vec2(0,1)), h21(i+vec2(1,1)), f.x), f.y); }`;
// p: { u, vPars, vNorm, vPos, fPars, fCol, fRough, fMetal, fNorm, fLit } ; each string goes after the matching stock chunk
export function patch(m, p = {}) {
  m.userData.hz = 1; m.onBeforeCompile = (s) => { Object.assign(s.uniforms, hz, p.u || {});
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\n" + (p.vPars || "")).replace("#include <beginnormal_vertex>", "#include <beginnormal_vertex>\n" + (p.vNorm || "")).replace("#include <begin_vertex>", "#include <begin_vertex>\n" + (p.vPos || ""));
    s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\n" + (p.fPars || "")).replace("#include <color_fragment>", "#include <color_fragment>\n" + (p.fCol || "")).replace("#include <roughnessmap_fragment>", "#include <roughnessmap_fragment>\n" + (p.fRough || "")).replace("#include <metalnessmap_fragment>", "#include <metalnessmap_fragment>\n" + (p.fMetal || "")).replace("#include <normal_fragment_maps>", "#include <normal_fragment_maps>\n" + (p.fNorm || "")).replace("#include <opaque_fragment>", (p.fLit || "") + "\n#include <opaque_fragment>"); };
  if (p.key) m.customProgramCacheKey = () => p.key; return m; }
export function depthOf(p) { const d = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, alphaTest: p.alphaTest || 0, map: p.map || null, side: THREE.DoubleSide }); d.onBeforeCompile = (s) => { Object.assign(s.uniforms, p.u || {}); s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\n" + (p.vPars || "")).replace("#include <begin_vertex>", "#include <begin_vertex>\n" + (p.vPos || "")); if (p.fKill) s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\n" + (p.fPars || "")).replace("#include <map_fragment>", "#include <map_fragment>\n" + p.fKill); }; if (p.key) d.customProgramCacheKey = () => p.key + "d"; return d; }
