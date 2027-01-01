// Smoke and fire with real volume: every room is filled with thin sheets, one behind the other, that all read the same 3D noise. People and furniture stand between the sheets, so they sink into the smoke by themselves.
import { THREE, scene, camera, random } from 'dron';
import { bilikU } from './model.js';
// ---------------------------------------------------------------- a block of noise that repeats: red = billows, green = soft
const NG = 64, kotak = (() => {
  const d = new Uint8Array(NG ** 3 * 2), A = new Float32Array(NG ** 3), B = new Float32Array(NG ** 3), oct = [[4, 0.5], [8, 0.3], [16, 0.2]];
  for (const [n, w] of oct) { const r = random(n * 7 + 1), P = new Float32Array(n ** 3 * 3).map(() => r()), V = new Float32Array(n ** 3).map(() => r()), c = NG / n, id = (x, y, z) => ((x + n) % n) + n * (((y + n) % n) + n * ((z + n) % n));
    for (let k = 0, q = 0; k < NG; k++) for (let j = 0; j < NG; j++) for (let i = 0; i < NG; i++, q++) { const x = i / c, y = j / c, z = k / c, X = Math.floor(x), Y = Math.floor(y), Z = Math.floor(z), fx = x - X, fy = y - Y, fz = z - Z; let m = 9; for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) for (let e = -1; e < 2; e++) { const h = id(X + a, Y + b, Z + e) * 3, u = a + P[h] - fx, v = b + P[h + 1] - fy, s = e + P[h + 2] - fz, l = u * u + v * v + s * s; if (l < m) m = l; } A[q] += w * (1 - Math.min(1, Math.sqrt(m)));
      const S = (f) => f * f * (3 - 2 * f), sx = S(fx), sy = S(fy), sz = S(fz), L = (a, b, t) => a + (b - a) * t, g = (a, b, e) => V[id(X + a, Y + b, Z + e)]; B[q] += w * L(L(L(g(0, 0, 0), g(1, 0, 0), sx), L(g(0, 1, 0), g(1, 1, 0), sx), sy), L(L(g(0, 0, 1), g(1, 0, 1), sx), L(g(0, 1, 1), g(1, 1, 1), sx), sy), sz); } }
  for (let i = 0; i < A.length; i++) { d[i * 2] = 255 * Math.min(1, Math.max(0, (A[i] - 0.18) * 1.7)); d[i * 2 + 1] = 255 * B[i]; }
  const t = new THREE.Data3DTexture(d, NG, NG, NG); t.format = THREE.RGFormat; t.type = THREE.UnsignedByteType; t.minFilter = t.magFilter = THREE.LinearFilter; t.wrapS = t.wrapT = t.wrapR = THREE.RepeatWrapping; t.unpackAlignment = 1; t.needsUpdate = true; return t; })();
export const asapU = { kb: { value: kotak }, t: { value: 0 }, api: bilikU.api, kabin: bilikU.kabin, merahL: { value: 0 }, merahT: { value: 0 }, halus: { value: 0 } };
const MAX = 900, a = new Float32Array(MAX * 4), b = new Float32Array(MAX * 4), c = new Float32Array(MAX * 4), e = new Float32Array(MAX * 4);
const geo = new THREE.InstancedBufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0], 3)); geo.setIndex([0, 1, 2, 0, 2, 3]); const AT = [['kA', a], ['kB', b], ['kC', c], ['kD', e]].map(([n, v]) => { const q = new THREE.InstancedBufferAttribute(v, 4); q.setUsage(THREE.DynamicDrawUsage); geo.setAttribute(n, q); return q; });
const mat = new THREE.ShaderMaterial({ uniforms: asapU, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendEquation: THREE.AddEquation,
  vertexShader: 'attribute vec4 kA, kB, kC, kD; varying vec3 p; varying vec2 u; flat varying vec4 vA, vB, vC, vD; void main(){ vA = kA; vB = kB; vC = kC; vD = kD; u = position.xy; p = vec3(mix(kA.x, kA.y, position.x), mix(kA.z, kA.w, position.y), kB.x); gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }',
  fragmentShader: `precision highp sampler3D; uniform sampler3D kb; uniform float t, merahL, merahT, halus; uniform vec4 api; uniform vec2 kabin; varying vec3 p; varying vec2 u; flat varying vec4 vA, vB, vC, vD;
  // vA: x0 x1 y0 y1   vB: z, thickness, kind, speed upwards   vC: source x, source y (column: foot), reach (column: top of the smoke), lower edge   vD: density, light, warmth, seed
  float gf;
  void pekat(vec3 q, out float n, out vec3 sg){ vec3 s = q; s.y -= t * vB.w; s += vec3(0., 0., t * .10 + vD.w);
    vec2 w = texture(kb, s * vec3(.15, .125, .15) + vec3(0., t * .012, 0.)).rg; vec3 s2 = s * vec3(.47, .40, .47) + (w.g - .5) * .35; s2.y -= t * vB.w * .18; vec2 f = texture(kb, s2).rg; n = w.r * .45 + f.r * .55; sg = vec3(s2); gf = f.r; if (halus > .01) n = mix(n, n * .72 + texture(kb, s2 * 3.3 + f.g * .3).r * .28, halus); }
  void main(){
    float z = vB.x, dz = vB.y, n; vec3 col; float al;
    if (vB.z > 2.5) {          // flames: vA is wider than the fire; vC: middle x, foot y, half width, height
      vec2 q = vec2((p.x - vC.x) / vC.z, (p.y - vC.y) / vC.w); if (abs(q.x) > 1.8 || q.y > 1.8) discard; vec3 s = vec3(p.x * .55, p.y * .34 - t * 1.15, z * .6 + vD.w + t * .13); vec2 w = texture(kb, s).rg; vec2 f = texture(kb, s * vec3(2.3, 1.9, 2.3) + vec3((w.g - .5) * .7, -t * .9, 0.)).rg; vec2 g = texture(kb, s * vec3(5.5, 3.6, 5.5) + vec3((f.g - .5) * .8, -t * 1.9, 0.)).rg;
      q.x += (w.g - .5) * 1.3 * clamp(q.y, 0., 1.) + (f.g - .5) * .5 * clamp(q.y * 2., 0., 1.); float lid = smoothstep(.55, 0., vA.w - p.y) ; q.x *= mix(1., .55, lid);
      float sh = .92 - q.x * q.x * 1.25 - max(q.y, 0.) * 1.15 + (w.r - .45) * .9 + (f.g - .5) * 2.1 + (g.g - .5) * 1.1; sh *= smoothstep(-.02, .03, q.y); float k = clamp(sh, 0., 1.); k *= vD.x; float tip = smoothstep(.0, .22, k), core = smoothstep(.30, .95, k * (1.15 - .55 * clamp(q.y, 0., 1.)));
      col = vec3(1.7, .20, .012) * tip * .55 + vec3(1.9, .62, .07) * core * .85 + vec3(1.3, .95, .42) * smoothstep(.72, 1.15, k) * .75; al = tip * .16; gl_FragColor = vec4(col * .42, al); return; }
    if (vB.z < .5 && p.y < vC.w - .78) discard; if (vB.z > .5 && vB.z < 1.5 && (p.y > vC.z + 2. || (vD.w < 50. && p.y > kabin.x - .10 && p.y < kabin.x + 2.55))) discard; vec3 sg; pekat(p, n, sg); float dens;
    if (vB.z < .5) {           // a room: smoke comes from the source, rolls along the ceiling, then the layer sinks
      float R = vC.z, r = length((p.xy - vC.xy) * vec2(1., .8)) + (n - .5) * 1.5; dens = smoothstep(R, R - 1.3, r); float lo = vC.w + (n - .45) * .95; dens *= smoothstep(lo - .30, lo + .42, p.y); dens *= mix(.62, 1.25, smoothstep(.16, .62, n)); }
    else if (vB.z < 1.5) {     // a column (lift shaft, stairs): vC.x = foot, vC.z = top of the smoke; nothing inside the cabin
      float top = vC.z + (n - .5) * 3.2, ft = vC.x + (n - .5) * 1.2; dens = smoothstep(top + .2, top - 2.2, p.y) * smoothstep(ft - .3, ft + .6, p.y) * mix(.60, 1.25, smoothstep(.16, .66, n)); }
    else {                     // smoke that wells up from the floor (the cabin): vC.y = floor, vC.z = height it has reached
      float h = (p.y - vC.y), R = vC.z; dens = smoothstep(R + .10, R - .55, h + (n - .5) * 1.1) * mix(.25, 1.5, smoothstep(.18, .62, n)) * mix(1., .55, smoothstep(0., 2.2, h)); }
    if (dens < .004) discard; float n2 = texture(kb, sg + vec3(.075, .168, .10)).r; float lit = clamp(.40 + (gf - n2) * 1.05, 0., 1.) * mix(.5, 1., smoothstep(.15, .75, n));
    al = 1. - exp(-dens * vD.x * dz * 2.3); col = mix(vec3(.011, .0105, .011), vec3(.105, .100, .098), lit) * vD.y;
    vec3 q = api.xyz - p; col += vec3(1., .26, .045) * vD.z * api.w * (.25 + 1.3 * lit) / (1. + dot(q, q) * .42);
    float mr = vB.z > .5 && vB.z < 1.5 ? (p.x > 3. ? merahL : merahT) : 0.; col = mix(col, vec3(.42, .016, .008) * (.35 + 1.5 * lit), mr * .8);
    gl_FragColor = vec4(col * al, al); }` });
const mesh = new THREE.Mesh(geo, mat); mesh.frustumCulled = false; mesh.userData.skip = true; mesh.raycast = () => {}; mesh.renderOrder = 7; scene.add(mesh);
/** zones: [{ x0, x1, y0, y1, z0, z1, n sheets, kind: 'bilik' | 'lajur' | 'lantai' | 'api', c: [4 numbers, see the shader], rapat, cahaya, bara, laju, seed }]. Call every frame, after the camera moved. */
const KIND = { bilik: 0, lajur: 1, lantai: 2, api: 3 }, L = [];
export function asap(zones) {
  const jarak = camera.position.z, f = Math.tan(camera.fov * Math.PI / 360) * (jarak + 5) * 1.35, lo = camera.position.y + camera.getWorldDirection(new THREE.Vector3()).y * (jarak + 3); L.length = 0;
  for (const q of zones) { if (q.y1 < lo - f - 4 || q.y0 > lo + f + 4) continue; const n = jarak > 45 ? Math.max(2, Math.ceil(q.n / 3)) : q.n, dz = (q.z1 - q.z0) / n; for (let i = 0; i < n; i++) L.push([q.z0 + (i + 0.5) * dz, dz, q, i]); }
  L.sort((p, q) => p[0] - q[0]); const m = Math.min(MAX, L.length);
  for (let i = 0; i < m; i++) { const [z, dz, q, k] = L[i]; a.set([q.x0, q.x1, q.y0, q.y1], i * 4); b.set([z, dz, KIND[q.kind], q.laju ?? 0.25], i * 4); c.set(q.c, i * 4); e.set([q.rapat ?? 1, q.cahaya ?? 1, q.bara ?? 0, (q.seed ?? 0) + (q.kind === 'api' ? k * 0.37 : 0)], i * 4); }
  geo.instanceCount = m; mesh.visible = m > 0; for (const q of AT) q.needsUpdate = true; }

// ---------------------------------------------------------------- puffs that always face the camera: smoke through gaps, under doors
/** kepul(n).set(on, (i, r, o) => ...): o.x y z = place, o.s = size, o.a = density 0..1, o.l = light, o.b = fire glow */
export function kepul(n, seed = 5) {
  const r = random(seed), R = Array.from({ length: n }, () => [r(), r(), r(), r(), r(), r()]), A = new Float32Array(n * 4), B = new Float32Array(n * 4), g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); const qa = new THREE.InstancedBufferAttribute(A, 4), qb = new THREE.InstancedBufferAttribute(B, 4); g.setAttribute('kA', qa); g.setAttribute('kB', qb);
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: asapU, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendEquation: THREE.AddEquation,
    vertexShader: 'attribute vec4 kA, kB; varying vec2 u; flat varying vec4 vB; void main(){ u = position.xy; vB = kB; vec4 v = viewMatrix * vec4(kA.xyz, 1.); v.xy += position.xy * kA.w; gl_Position = projectionMatrix * v; }',
    fragmentShader: 'precision highp sampler3D; uniform sampler3D kb; uniform float t; varying vec2 u; flat varying vec4 vB; void main(){ float r = length(u); if (r > 1.) discard; vec3 s = vec3(u * .085, vB.w + t * .045); vec2 w = texture(kb, s).rg, f = texture(kb, s * 2.3 + (w.g - .5) * .3).rg; float n = w.r * .5 + f.r * .5, n2 = texture(kb, (s + vec3(.02, .035, .015)) * 2.3 + (w.g - .5) * .3).r; float d = smoothstep(1., .15, r + (n - .45) * .7) * mix(.55, 1.05, n) * vB.x; float al = 1. - exp(-d * 2.2), lit = clamp(.45 + (f.r - n2) * 1.5 + u.y * .2, 0., 1.); vec3 col = mix(vec3(.012), vec3(.12, .116, .113), lit) * vB.y + vec3(1., .26, .045) * vB.z * (.3 + lit); gl_FragColor = vec4(col * al, al); }' }));
  m.frustumCulled = false; m.userData.skip = true; m.raycast = () => {}; m.renderOrder = 8; scene.add(m);
  m.set = (on, fn) => { m.visible = on; if (!on) return; let k = 0; for (let i = 0; i < n; i++) { const o = { x: 0, y: 0, z: 0, s: 1, a: 1, l: 1, b: 0 }; if (fn(i, R[i], o) === false || o.a < 0.004) continue; A.set([o.x, o.y, o.z, o.s], k * 4); B.set([o.a, o.l, o.b, R[i][5] * 7], k * 4); k++; } g.instanceCount = k; m.visible = k > 0; qa.needsUpdate = qb.needsUpdate = true; }; return m; }
