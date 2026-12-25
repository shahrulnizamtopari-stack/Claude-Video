// Scene, sky, river, haze and the film-look pass. render(state) draws one frame from a plain state object.
import { THREE, V, clamp, lerp, rng, canvas } from "./util.js";
import { makeMats } from "./mats.js";
import { buildBridge } from "./bridge.js";
import { buildLand, onLand } from "./land.js";
import { buildSite } from "./site.js";

// Height haze replaces the stock fog: thick near the ground, thinner up high, warmer towards the sun.
const HAZE = `
uniform vec3 hzCol, hzSun, hzDir; uniform vec4 hzP;
vec3 hazeColor(vec3 d){ float s = pow(max(dot(normalize(d), hzDir), 0.0), 5.0); return mix(hzCol, hzSun, s * 0.65); }
float hazeAmt(vec3 a, vec3 b){ vec3 d = b - a; float L = length(d); float k = d.y / hzP.y; float f = abs(k) < 1e-3 ? 1.0 : (1.0 - exp(-k)) / k; float od = L * (hzP.x * exp(-max(a.y, 0.0) / hzP.y) * f + hzP.z); return clamp(1.0 - exp(-od), 0.0, hzP.w); }`;
const hz = { hzCol: { value: new THREE.Color(0.6, 0.63, 0.62) }, hzSun: { value: new THREE.Color(0.95, 0.86, 0.7) }, hzDir: { value: V(0, 0, 1) }, hzP: { value: new THREE.Vector4(0.00042, 130, 0.00007, 0.985) } };
THREE.ShaderChunk.fog_pars_vertex = "#ifdef USE_FOG\nvarying vec3 vHz;\n#endif";
THREE.ShaderChunk.fog_vertex = "#ifdef USE_FOG\nvHz = (inverse(viewMatrix) * mvPosition).xyz;\n#endif";
THREE.ShaderChunk.fog_pars_fragment = `#ifdef USE_FOG\nvarying vec3 vHz;\n${HAZE}\n#endif`;
THREE.ShaderChunk.fog_fragment = "#ifdef USE_FOG\n{ gl_FragColor.rgb = mix(gl_FragColor.rgb, hazeColor(vHz - cameraPosition), hazeAmt(cameraPosition, vHz)); }\n#endif";

const NOISE = `
float h21(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(h21(i), h21(i+vec2(1,0)), f.x), mix(h21(i+vec2(0,1)), h21(i+vec2(1,1)), f.x), f.y); }`;
const SKY = `${NOISE}
uniform vec3 top, mid, hor, sunC, sunDir; uniform float ct, cover;
float fbm(vec2 p){ float a = 0.5, s = 0.0; for(int i=0;i<6;i++){ s += a * vn(p); p = mat2(0.8,0.6,-0.6,0.8) * p * 2.13 + vec2(3.1, 1.7); a *= 0.5; } return s; }
vec3 skyCol(vec3 d){ float y = max(d.y, 0.0); vec3 c = mix(hor, mid, smoothstep(0.02, 0.22, y)); c = mix(c, top, smoothstep(0.16, 0.7, y));
  float s = max(dot(d, sunDir), 0.0); c += sunC * (pow(s, 6.0) * 0.12 + pow(s, 90.0) * 0.35);
  if (d.y > 0.015) { vec2 p = d.xz / (d.y + 0.3) * 1.9 + vec2(ct, ct * 0.35); float n = fbm(p * 1.15 + fbm(p * 2.3) * 0.35), k = smoothstep(cover, cover + 0.2, n); float lit = clamp(0.62 + (n - fbm(p * 1.15 + sunDir.xz * 0.16 + fbm(p * 2.3) * 0.35)) * 3.2, 0.0, 1.0); vec3 cl = mix(vec3(0.5, 0.54, 0.56), vec3(1.12, 1.07, 0.99), lit); c = mix(c, cl, k * 0.92 * smoothstep(0.03, 0.2, d.y)); }
  float az = atan(d.z, d.x); float hills = 0.012 + 0.02 * vn(vec2(az * 7.0, 1.0)) + 0.014 * vn(vec2(az * 19.0, 4.0)); hills *= smoothstep(0.5, 0.0, d.x + 0.1); if (d.y < hills) c = mix(c, vec3(0.38, 0.45, 0.47), 0.42 * smoothstep(hills, hills - 0.004, d.y));
  return c; }`;

export async function createWorld(W, H, opt = {}) {
  const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true, powerPreference: "high-performance" }); renderer.setPixelRatio(1); renderer.setSize(W, H, false);
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; renderer.localClippingEnabled = true; renderer.toneMapping = THREE.NoToneMapping; renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
  const scene = new THREE.Scene(); scene.fog = new THREE.FogExp2(0xffffff, 0.0001); const camera = new THREE.PerspectiveCamera(40, W / H, 0.8, 24000);
  const M = makeMats(); const land = buildLand(scene, M), bridge = buildBridge(scene, M), site = buildSite(scene, M);
  // share the haze uniforms with every built-in material
  const hook = (m) => { if (m.userData.hz || !m.isMeshStandardMaterial) return; m.userData.hz = 1; m.onBeforeCompile = (s) => { Object.assign(s.uniforms, hz); }; }; scene.traverse((o) => { if (o.material) (Array.isArray(o.material) ? o.material : [o.material]).forEach(hook); });

  const sunDir = V(0.62, 0.62, 0.48).normalize(); const sun = new THREE.DirectionalLight(0xfff0da, 3.75); sun.castShadow = true; sun.shadow.mapSize.set(opt.shadow || 4096, opt.shadow || 4096); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.25; sun.shadow.radius = 2.2; scene.add(sun, sun.target);
  scene.add(new THREE.HemisphereLight(0xb9d2de, 0x7a705a, 0.75));

  const skyU = { top: { value: new THREE.Color(0.055, 0.175, 0.25) }, mid: { value: new THREE.Color(0.25, 0.42, 0.5) }, hor: { value: new THREE.Color(0.72, 0.735, 0.715) }, sunC: { value: new THREE.Color(1, 0.86, 0.66) }, sunDir: { value: sunDir }, ct: { value: 0 }, cover: { value: 0.5 } };
  const dome = new THREE.Mesh(new THREE.SphereGeometry(15000, 48, 32), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: skyU, vertexShader: "varying vec3 vD; void main(){ vD = (modelMatrix * vec4(position,0.0)).xyz; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }", fragmentShader: `varying vec3 vD; ${SKY} void main(){ gl_FragColor = vec4(skyCol(normalize(vD)), 1.0); }` })); dome.renderOrder = -10; dome.frustumCulled = false; scene.add(dome);
  { const s2 = new THREE.Scene(); const d2 = dome.clone(); d2.scale.setScalar(0.01); s2.add(d2); const gnd = new THREE.Mesh(new THREE.CircleGeometry(140, 24).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0x5e6a5c })); gnd.position.y = -3; s2.add(gnd); const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(s2, 0.01, 0.1, 400).texture; scene.environmentIntensity = 0.62; }

  // ---- river ----
  const RS = opt.refl || 0.5; const rRT = new THREE.WebGLRenderTarget(Math.round(W * RS), Math.round(H * RS), { type: THREE.HalfFloatType, samples: 2 }); const vcam = new THREE.PerspectiveCamera(), texM = new THREE.Matrix4();
  const WM = 5200; const shore = (() => { const N = 1024, c = document.createElement("canvas"); c.width = c.height = N; const g = c.getContext("2d"); g.fillStyle = "#000"; g.fillRect(0, 0, N, N); g.filter = `blur(${N / WM * 26}px)`; g.fillStyle = "#fff"; for (const l of land.lands) { g.beginPath(); l.forEach(([x, z], i) => g[i ? "lineTo" : "moveTo"]((x / WM + 0.5) * N, (z / WM + 0.5) * N)); g.closePath(); g.fill(); } return new THREE.CanvasTexture(c); })(); shore.flipY = false;
  const wU = { ...hz, tR: { value: rRT.texture }, tM: { value: texM }, tS: { value: shore }, time: { value: 0 }, sunDir: { value: sunDir }, ship: { value: new THREE.Vector4(9999, 0, 0, 0) }, boat: { value: new THREE.Vector4(9999, 0, 0, 0) }, isl: { value: 1 }, amp: { value: 1 } };
  const water = new THREE.Mesh(new THREE.CircleGeometry(16000, 64).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({ uniforms: wU, vertexShader: "varying vec3 vW; varying vec4 vP; uniform mat4 tM; void main(){ vec4 w = modelMatrix * vec4(position,1.0); vW = w.xyz; vP = tM * w; gl_Position = projectionMatrix * viewMatrix * w; }", fragmentShader: `
    varying vec3 vW; varying vec4 vP; uniform sampler2D tR, tS; uniform float time, isl, amp; uniform vec3 sunDir; uniform vec4 ship, boat; ${HAZE} ${NOISE}
    vec2 grad(vec2 p, float e){ float a = vn(p); return vec2(vn(p + vec2(e, 0.0)) - a, vn(p + vec2(0.0, e)) - a) / e; }
    float wake(vec4 s, vec2 p, float len, float wd, out float edge){ vec2 d = p - s.xy; vec2 f = vec2(cos(s.z), sin(s.z)); float a = -dot(d, f), b = abs(dot(d, vec2(-f.y, f.x))); edge = 0.0; if (a < -wd * 4.5 || s.w <= 0.0) return 0.0; float n = vn(p * 0.55 + time * 0.2) * 0.55 + vn(p * 1.9 - time * 0.3) * 0.45; float aft = max(a, 0.0); float core = (1.0 - smoothstep(wd * 0.35, wd * 0.7 + aft * 0.045, b)) * exp(-aft / len) * smoothstep(-wd * 3.0, wd * 1.0, a); float arm = wd * 0.45 + (a + wd * 4.0) * 0.21; edge = exp(-pow((b - arm) / (0.55 + aft * 0.02), 2.0)) * exp(-max(a, 0.0) / (len * 0.8)); return s.w * clamp(core * smoothstep(0.25, 0.75, n) * 1.25 + edge * smoothstep(0.35, 0.8, n) * 0.9, 0.0, 1.0); }
    float isle(vec2 p, vec2 c){ vec2 q = abs(p - c); q.x = max(q.x - 24.4, 0.0); return length(q) - 14.6; }
    void main(){
      vec3 v = vW - cameraPosition; float D = length(v); v /= D;  vec2 p = vW.xz; float fade = 1.0 / (1.0 + D * 0.006);
      // ripples: rotated octaves from swell to chop, each fading out before it would alias
      vec2 g = vec2(0.0); float fr = 0.11, am = 0.05; mat2 rot = mat2(0.80, 0.60, -0.60, 0.80); mat2 acc = mat2(1.0); vec2 q = p; for (int i = 0; i < 6; i++) { float vis = exp(-D * fr * 0.0042); if (vis < 0.03) break; vec2 dr = vec2(time * (0.35 + 0.09 * float(i)), -time * 0.22); vec2 gg = grad(q * vec2(fr, fr * 1.55) + dr * fr * 3.2, 0.12); g += transpose(acc) * gg * am * vis; q = rot * q; acc = rot * acc; fr *= 1.92; am *= 0.93; }
      float gust = 0.6 + 0.75 * vn(p * 0.013 + time * 0.02); g *= gust;
      float e1, e2; float wk = max(wake(ship, p, 120.0, 10.5, e1), wake(boat, p, 26.0, 2.9, e2)); g += (e1 + e2 * 0.5) * 0.12 * vec2(sin(p.x * 0.9 + p.y), cos(p.y * 0.8)); g *= amp;
      vec3 n = normalize(vec3(-g.x, 1.0, -g.y)); float cosv = max(dot(-v, n), 0.0); float F = 0.025 + 0.975 * pow(1.0 - cosv, 5.0); F = min(F, 0.72);
      vec2 uv = vP.xy / vP.w; uv += n.xz * vec2(0.22, 0.5) * clamp(20.0 / D, 0.07, 0.42); vec3 R = texture2D(tR, clamp(uv, 0.002, 0.998)).rgb;
      float sh = texture2D(tS, p / ${WM.toFixed(1)} + 0.5).r; if (abs(p.x) > ${(WM / 2).toFixed(1)} || abs(p.y) > ${(WM / 2).toFixed(1)}) sh = 0.0;
      vec3 river = vec3(0.05, 0.118, 0.092), sea = vec3(0.016, 0.088, 0.112); float out2 = smoothstep(420.0, 1500.0, p.x - p.y * 0.1); vec3 body = mix(river, sea, out2); body = mix(body, vec3(0.17, 0.2, 0.13), smoothstep(0.02, 0.55, sh) * 0.75); body *= 0.86 + 0.3 * vn(p * 0.011 + 7.0);
      float spec = pow(max(dot(reflect(v, n), sunDir), 0.0), 240.0) * 5.0 * smoothstep(1800.0, 100.0, D);
      vec3 c = body * (0.92 + 3.4 * dot(n.xz, sunDir.xz) + 0.5 * length(n.xz)) * (1.0 - F) + R * F + vec3(1.0, 0.9, 0.72) * spec;
      float id = min(isle(p, vec2(2.0, 39.2)), isle(p, vec2(2.0, -39.2))); float fo = isl * step(-0.6, id) * max(0.0, 1.0 - id / 1.7) * smoothstep(0.35, 0.75, vn(p * 1.3 + time * 0.35)); fo = max(fo, smoothstep(0.4, 0.62, sh) * smoothstep(0.5, 0.8, vn(p * 0.6 + time * 0.12)) * 0.4);
      c = mix(c, vec3(0.86, 0.88, 0.84), clamp(max(wk * 0.92, fo * 0.75), 0.0, 1.0));
      gl_FragColor = vec4(mix(c, hazeColor(v), hazeAmt(cameraPosition, vW)), 1.0); }` })); scene.add(water); water.frustumCulled = false;

  // ---- post ----
  const depthTex = new THREE.DepthTexture(W, H); depthTex.type = THREE.UnsignedIntType; const SM = opt.samples ?? 4; const mk = (w, h, o = {}) => new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, depthBuffer: false, ...o });
  const rt = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: SM, depthTexture: depthTex }), hw = W >> 1, hh = H >> 1, aoRT = mk(hw, hh), aoB = mk(hw, hh), b1 = mk(W >> 2, H >> 2), b2 = mk(W >> 2, H >> 2), b3 = mk(W >> 4, H >> 4), b4 = mk(W >> 4, H >> 4);
  const fsq = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), fsS = new THREE.Scene(), fsC = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); fsS.add(fsq); fsq.frustumCulled = false;
  const pass = (frag, u) => new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: u, vertexShader: "varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }", fragmentShader: "varying vec2 vUv;\n" + frag }); const run = (m, target) => { fsq.material = m; renderer.setRenderTarget(target); renderer.render(fsS, fsC); };
  const T = () => ({ value: null }), px = (w, h) => ({ value: new THREE.Vector2(1 / w, 1 / h) });
  const LINZ = "uniform sampler2D tD; uniform mat4 iP; vec3 vp(vec2 uv){ float d = texture2D(tD, uv).x; vec4 q = iP * vec4(vec3(uv, d) * 2.0 - 1.0, 1.0); return q.xyz / q.w; }";
  const aoM = pass(`${LINZ} uniform vec2 px; uniform float fy; uniform mat4 cW; float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
    void main(){ vec3 P = vp(vUv); float wy = (cW * vec4(P, 1.0)).y; if (-P.z > 1400.0 || wy < 0.25 + P.z * -0.0012) { gl_FragColor = vec4(1.0); return; } vec3 a = vp(vUv + vec2(px.x, 0.0)) - P, a2 = P - vp(vUv - vec2(px.x, 0.0)), b = vp(vUv + vec2(0.0, px.y)) - P, b2_ = P - vp(vUv - vec2(0.0, px.y)); if (abs(a2.z) < abs(a.z)) a = a2; if (abs(b2_.z) < abs(b.z)) b = b2_; vec3 N = normalize(cross(a, b));
      float R = clamp(-P.z * 0.03, 1.1, 9.0), rad = clamp(R * fy / -P.z * 0.5, 0.004, 0.075), occ = 0.0, rot = h(gl_FragCoord.xy) * 6.283; for (int i = 0; i < 14; i++) { float f = (float(i) + 0.5) / 14.0, an = rot + f * 24.0; vec2 o = vec2(cos(an), sin(an) * ${(W / H).toFixed(4)} ) * rad * sqrt(f); vec3 S = vp(vUv + o) - P; float l = length(S); occ += max(0.0, dot(S / l, N) - 0.09) * smoothstep(R * 1.6, R * 0.2, l); } gl_FragColor = vec4(vec3(clamp(1.0 - occ / 14.0 * 2.5, 0.0, 1.0)), 1.0); }`, { tD: { value: depthTex }, iP: { value: new THREE.Matrix4() }, cW: { value: new THREE.Matrix4() }, px: px(W, H), fy: { value: 1 } });
  const blurM = pass(`uniform sampler2D t; uniform vec2 d; void main(){ vec3 s = texture2D(t, vUv).rgb * 0.227; s += (texture2D(t, vUv + d * 1.385).rgb + texture2D(t, vUv - d * 1.385).rgb) * 0.316; s += (texture2D(t, vUv + d * 3.231).rgb + texture2D(t, vUv - d * 3.231).rgb) * 0.0703; gl_FragColor = vec4(s, 1.0); }`, { t: T(), d: { value: new THREE.Vector2() } });
  const brightM = pass(`uniform sampler2D t; void main(){ vec3 c = min(texture2D(t, vUv).rgb, vec3(4.0)); float l = max(c.r, max(c.g, c.b)); gl_FragColor = vec4(c * smoothstep(0.72, 1.35, l), 1.0); }`, { t: T() }); const copyM = pass(`uniform sampler2D t; void main(){ gl_FragColor = texture2D(t, vUv); }`, { t: T() });
  const fin = pass(`${LINZ} uniform sampler2D tC, tA, tB, tB2; uniform vec2 px; uniform float seed, foc, dof, flash, sat, dbgAO; 
    vec3 aces(vec3 x){ return clamp((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0.0, 1.0); }
    float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
    vec3 tap(vec2 uv){ return min(texture2D(tC, uv).rgb, vec3(6.0)); }
    void main(){ vec2 q = vUv - 0.5; float r2 = dot(q, q); float z = -vp(vUv).z; float coc = dof * clamp(abs(z - foc) / z, 0.0, 1.0);
      vec2 ca = q * (0.0009 + 0.0062 * r2); // lens fringing grows towards the corners
      float bl = 0.62 + coc * 5.0 + r2 * 1.7; vec3 c = vec3(0.0); float ws = 0.0; for (int i = 0; i < 9; i++) { float f = float(i), a = f * 2.39996, rr = sqrt(f / 9.0) * bl; vec2 o = vec2(cos(a), sin(a)) * rr * px; float w = 1.0 - 0.055 * f; c += w * vec3(tap(vUv + o + ca).r, tap(vUv + o).g, tap(vUv + o - ca).b); ws += w; } c /= ws;
      float ao = texture2D(tA, vUv).r; ao = mix(1.0, ao, smoothstep(1300.0, 250.0, z)); c *= mix(vec3(0.3, 0.36, 0.4), vec3(1.0), ao); 
      vec3 B = texture2D(tB, vUv).rgb, B2 = texture2D(tB2, vUv).rgb; c = c + B * 0.16 + B2 * 0.2; // soft halation round bright edges
      c = aces(c * 0.8); c = pow(c, vec3(1.0 / 2.2)); 
      float l = dot(c, vec3(0.299, 0.587, 0.114)); c = mix(vec3(l), c, sat); vec3 sh = vec3(0.9, 1.03, 1.07), hi = vec3(1.012, 1.0, 0.972); c *= mix(sh, hi, smoothstep(0.15, 0.85, l)); c = mix(c, c * c * (3.0 - 2.0 * c), 0.5); c = c * 0.965 + vec3(0.012, 0.02, 0.022);
      c *= 1.0 - 0.34 * pow(r2 * 1.5, 1.6); c += (h(vUv * 917.0 + seed) - 0.5) * 0.02; c = mix(c, vec3(0.93, 0.95, 0.93), flash); if (dbgAO > 0.5) c = vec3(ao); gl_FragColor = vec4(c, 1.0); }`, { tC: { value: rt.texture }, tA: { value: aoB.texture }, tB: { value: b1.texture }, tB2: { value: b3.texture }, tD: { value: depthTex }, iP: aoM.uniforms.iP, px: px(W, H), seed: { value: 0 }, foc: { value: 150 }, dof: { value: 0 }, flash: { value: 0 }, sat: { value: 0.8 }, dbgAO: { value: 0 } });
  const blur2 = (a, b, w, h, k = 1) => { blurM.uniforms.t.value = a.texture; blurM.uniforms.d.value.set(k / w, 0); run(blurM, b); blurM.uniforms.t.value = b.texture; blurM.uniforms.d.value.set(0, k / h); run(blurM, a); };

  const clip0 = new THREE.Plane(V(0, 1, 0), 0.03);
  function render(s) {
    camera.position.copy(s.pos); camera.fov = s.fov; camera.up.set(Math.sin(s.roll || 0), Math.cos(s.roll || 0), 0); camera.near = clamp(s.pos.y * 0.05, 0.4, 6); camera.updateProjectionMatrix(); camera.lookAt(s.look); camera.updateMatrixWorld(); dome.position.set(s.pos.x, 0, s.pos.z);
    if (s.sun) sunDir.copy(s.sun).normalize(); hz.hzDir.value.copy(sunDir); const R = s.shR || 170, f = s.shC || V(0, 20, 0); sun.target.position.copy(f); sun.position.copy(f).addScaledVector(sunDir, 900); const sc = sun.shadow.camera; sc.left = sc.bottom = -R; sc.right = sc.top = R; sc.near = 200; sc.far = 1700; sc.updateProjectionMatrix(); sun.shadow.normalBias = R / 900; sun.updateMatrixWorld(); sun.target.updateMatrixWorld();
    hz.hzP.value.x = 0.00042 * (s.haze ?? 1); hz.hzP.value.z = 0.00007 * (s.haze ?? 1); skyU.ct.value = s.cloud || 0; skyU.cover.value = s.cover ?? 0.5; wU.time.value = s.time || 0; wU.isl.value = s.isl ?? 1; wU.ship.value.set(...(s.wake || [9999, 0, 0, 0])); wU.boat.value.set(...(s.wake2 || [9999, 0, 0, 0]));
    // mirrored view for reflections
    vcam.copy(camera); vcam.position.y *= -1; vcam.up.set(camera.up.x, -camera.up.y, camera.up.z); vcam.lookAt(s.look.x, -s.look.y, s.look.z); vcam.updateMatrixWorld(); vcam.projectionMatrix.copy(camera.projectionMatrix);
    // lookAt with a flipped up vector gives a proper mirrored basis once x is negated in the projection
    texM.set(-0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1).multiply(vcam.projectionMatrix).multiply(vcam.matrixWorldInverse); texM.elements[0] *= 1;
    { // texture lookup must match the un-negated render, so rebuild without the flip
      texM.set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1).multiply(vcam.projectionMatrix).multiply(vcam.matrixWorldInverse); }
    water.visible = false; renderer.clippingPlanes = [clip0]; renderer.setRenderTarget(rRT); renderer.shadowMap.autoUpdate = true; renderer.render(scene, vcam); renderer.clippingPlanes = []; water.visible = true; renderer.shadowMap.autoUpdate = false;
    renderer.setRenderTarget(rt); renderer.render(scene, camera); renderer.shadowMap.autoUpdate = true;
    aoM.uniforms.iP.value.copy(camera.projectionMatrixInverse); aoM.uniforms.cW.value.copy(camera.matrixWorld); aoM.uniforms.fy.value = camera.projectionMatrix.elements[5]; run(aoM, aoRT); blurM.uniforms.t.value = aoRT.texture; blurM.uniforms.d.value.set(1 / hw, 0); run(blurM, aoB); blurM.uniforms.t.value = aoB.texture; blurM.uniforms.d.value.set(0, 1 / hh); run(blurM, aoRT); copyM.uniforms.t.value = aoRT.texture; run(copyM, aoB);
    brightM.uniforms.t.value = rt.texture; run(brightM, b1); blur2(b1, b2, W >> 2, H >> 2); blur2(b1, b2, W >> 2, H >> 2, 1.6); copyM.uniforms.t.value = b1.texture; run(copyM, b3); blur2(b3, b4, W >> 4, H >> 4); blur2(b3, b4, W >> 4, H >> 4, 2);
    fin.uniforms.seed.value = (s.seed || 0) % 97; fin.uniforms.foc.value = s.foc || 150; fin.uniforms.dof.value = s.dof || 0; fin.uniforms.flash.value = s.flash || 0; fin.uniforms.sat.value = s.sat ?? 0.8; fin.uniforms.dbgAO.value = s.dbgAO || 0; run(fin, null);
  }
  return { renderer, scene, camera, render, land, bridge, site, sunDir, M };
}
