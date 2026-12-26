// REAL SEA: wind waves from a wave spectrum (two sizes of tile, inverse FFT every frame), sky and object reflections, sun glitter, bridge and ship shadows, foam.
// First used in jambatan-video. Use it with world({ water: false, mood: { sky: { ..., horizon: true } } }). Every frame is a pure function of t: call sea3.set(t) in update().
// Lakes and floods (empangan-video): level = height of the water (change it live with sea3.level(y)), clip = GLSL that may `discard` from p (world x, z), share = another laut that lends its waves, sea3.mirror(0..1) = reflections of objects.
//   const sea3 = laut({ height: 0.7, wind: 7, toward: [1, 0.3], pars, foam, uniforms });    foam (GLSL): may raise `fo` (0..1 white) and `calm` (0..1 smooths the waves) from `p` (world x, z)
import * as THREE from 'three';
import { gl, scene, sky, W, H, pit, NOISE, hazeU, HAZE_GLSL } from './look.js';
import { random } from './maths.js';

const N = 256, G = 9.81, REV = new Uint16Array(N), COS = new Float32Array(N / 2), SIN = new Float32Array(N / 2);
for (let i = 0; i < N; i++) { let r = 0; for (let b = 0; b < 8; b++) r |= ((i >> b) & 1) << (7 - b); REV[i] = r; }
for (let i = 0; i < N / 2; i++) { COS[i] = Math.cos(2 * Math.PI * i / N); SIN[i] = Math.sin(2 * Math.PI * i / N); }
function line(re, im, o, s) {   // one row or column, inverse transform without scaling
  for (let i = 0; i < N; i++) { const j = REV[i]; if (j > i) { const a = o + i * s, b = o + j * s; let v = re[a]; re[a] = re[b]; re[b] = v; v = im[a]; im[a] = im[b]; im[b] = v; } }
  for (let len = 2; len <= N; len <<= 1) { const half = len >> 1, step = N / len; for (let i = 0; i < N; i += len) for (let k = 0; k < half; k++) { const c = COS[k * step], d = SIN[k * step], a = o + (i + k) * s, b = a + half * s, x = re[b] * c - im[b] * d, y = re[b] * d + im[b] * c; re[b] = re[a] - x; im[b] = im[a] - y; re[a] += x; im[a] += y; } }
}
function ifft(re, im) { for (let j = 0; j < N; j++) line(re, im, j * N, 1); for (let i = 0; i < N; i++) line(re, im, i, N); }

/** One square of sea, `size` metres wide, holding only waves between two lengths. */
function tile(size, longest, shortest, { wind, toward, seed }) {
  const r = random(seed), gauss = () => Math.sqrt(-2 * Math.log(Math.max(1e-9, r()))) * Math.cos(6.2831853 * r()), L = wind * wind / G, [dx, dz] = toward, dl = Math.hypot(dx, dz);
  const KX = new Float32Array(N * N), KZ = new Float32Array(N * N), K = new Float32Array(N * N), OM = new Float32Array(N * N), A = new Float32Array(N * N), B = new Float32Array(N * N); let power = 0;
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const o = j * N + i, kx = (i < N / 2 ? i : i - N) * 2 * Math.PI / size, kz = (j < N / 2 ? j : j - N) * 2 * Math.PI / size, k = Math.hypot(kx, kz); KX[o] = kx; KZ[o] = kz; K[o] = k; OM[o] = Math.sqrt(G * k + 7.4e-5 * k ** 3); const g1 = gauss(), g2 = gauss();
    if (k < 2 * Math.PI / longest || k >= 2 * Math.PI / shortest || i === N / 2 || j === N / 2) continue;
    const along = (kx * dx + kz * dz) / (k * dl), P = Math.exp(-1 / (k * L) ** 2) / k ** 4 * (0.06 + 0.94 * along * along) * (along < 0 ? 0.12 : 1), a = Math.sqrt(P / 2) * 2 * Math.PI / size; A[o] = g1 * a; B[o] = g2 * a; power += (A[o] ** 2 + B[o] ** 2) * 2;
  }
  const half = () => { const t = new THREE.DataTexture(new Uint16Array(N * N * 4), N, N, THREE.RGBAFormat, THREE.HalfFloatType); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 6; return t; };
  return { size, KX, KZ, K, OM, A, B, power, move: half(), tilt: half(), f: Array.from({ length: 6 }, () => new Float32Array(N * N)) };
}
const toHalf = THREE.DataUtils.toHalfFloat;
function setTile(T, t, scale, chop) {
  const [r1, i1, r2, i2, r3, i3] = T.f, { KX, KZ, K, OM, A, B } = T;
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const o = j * N + i, m = ((N - j) % N) * N + (N - i) % N, k = K[o]; if (!k || (!A[o] && !A[m])) { r1[o] = i1[o] = r2[o] = i2[o] = r3[o] = i3[o] = 0; continue; }
    const c = Math.cos(OM[o] * t), s = -Math.sin(OM[o] * t), hr = (A[o] * c - B[o] * s + (A[m] * c - B[m] * s)) * scale, hi = (A[o] * s + B[o] * c - (A[m] * s + B[m] * c)) * scale, ux = KX[o] / k, uz = KZ[o] / k;
    // height + i * push along x;  push along z + i * slope x;  slope z + i * squeeze (push = -i k/|k| h, slope = i k h, squeeze = |k| h)
    const pxr = ux * hi, pxi = -ux * hr, pzr = uz * hi, pzi = -uz * hr, sxr = -KX[o] * hi, sxi = KX[o] * hr, szr = -KZ[o] * hi, szi = KZ[o] * hr, qr = k * hr, qi = k * hi;
    r1[o] = hr - pxi; i1[o] = hi + pxr; r2[o] = pzr - sxi; i2[o] = pzi + sxr; r3[o] = szr - qi; i3[o] = szi + qr;
  }
  ifft(r1, i1); ifft(r2, i2); ifft(r3, i3);
  const a = T.move.image.data, b = T.tilt.image.data;
  for (let o = 0, q = 0; o < N * N; o++, q += 4) { a[q] = toHalf(-chop * i1[o]); a[q + 1] = toHalf(r1[o]); a[q + 2] = toHalf(-chop * r2[o]); a[q + 3] = 0; const sx = i2[o], sz = r3[o]; b[q] = toHalf(sx); b[q + 1] = toHalf(sz); b[q + 2] = toHalf(chop * i3[o]); b[q + 3] = toHalf(sx * sx + sz * sz); }
  T.move.needsUpdate = T.tilt.needsUpdate = true;
}

export function laut({ height = 0.7, wind = 7, toward = [1, 0.35], deep = '#0c3a40', shoal = '#2f7468', chop = 1.15, reach = 16000, pars = '', foam = '', uniforms = {}, seed = 11, level = 0, clip = '', share = null } = {}) {
  const o = { wind, toward }, big = share?.big ?? tile(311, 1e9, 9, { ...o, seed }), small = share?.small ?? tile(23, 9, 0.18, { ...o, seed: seed + 1 }), scale = height / 4 / Math.sqrt(big.power + small.power);
  // rings round the eye, wider and wider apart, so the sea is fine where the camera is and still reaches the horizon
  const R = W >= 1000 ? 250 : 190, S = W >= 1000 ? 420 : 300, P = new Float32Array((R + 1) * (S + 1) * 3), I = []; let q = 0;
  for (let i = 0; i <= R; i++) for (let j = 0; j <= S; j++) { const d = i === 0 ? 0 : 1.6 * (reach / 1.6) ** ((i - 1) / (R - 1)), a = j / S * Math.PI * 2; P[q++] = Math.sin(a) * d; P[q++] = d; P[q++] = Math.cos(a) * d; if (i < R && j < S) { const k = i * (S + 1) + j; I.push(k, k + S + 1, k + 1, k + 1, k + S + 1, k + S + 2); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(P.length).map((_, i) => i % 3 === 1 ? 1 : 0), 3)); g.setIndex(I);
  const mirror = new THREE.WebGLRenderTarget(W >> 1, H >> 1, { type: THREE.HalfFloatType, samples: 2, depthTexture: new THREE.DepthTexture(W >> 1, H >> 1, THREE.UnsignedIntType) }), MI = new THREE.Matrix4(), eye = new THREE.PerspectiveCamera(), M = new THREE.Matrix4();
  const u = { mA: { value: big.move }, tA: { value: big.tilt }, mB: { value: small.move }, tB: { value: small.tilt }, sizeA: { value: big.size }, sizeB: { value: small.size }, center: { value: new THREE.Vector2() }, ring: { value: Math.log(reach / 1.6) / (R - 1) }, tObj: { value: mirror.texture }, mirrorM: { value: M }, mirrorI: { value: MI }, tDep: { value: mirror.depthTexture }, deep: { value: new THREE.Color(deep) }, shoal: { value: new THREE.Color(shoal) }, pitMin: pit.min, pitMax: pit.max, seaT: { value: 0 }, lvl: { value: level }, seen: { value: 1 }, ...hazeU, ...uniforms };
  const mat = new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: 0.2, metalness: 0 });
  mat.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, u);
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
      uniform sampler2D mA, mB; uniform float sizeA, sizeB, ring, seaT, lvl; uniform vec2 center; varying vec3 wP; varying vec2 sP; ${NOISE} ${pars}`)
      .replace('#include <begin_vertex>', `vec2 p = position.xz + center; float gap = max(position.y * ring, .3), la = log2(max(gap * 256. / sizeA, 1.)), lb = log2(max(gap * 256. / sizeB, 1.)); float calm = 0., fo = 0.; ${foam}
        vec3 mv = (textureLod(mA, p / sizeA, la).xyz + textureLod(mB, p / sizeB, lb).xyz * (1. - smoothstep(40., 90., position.y))) * (1. - calm); mv *= 1. - smoothstep(900., 2500., position.y);
        vec3 transformed = vec3(p.x, 0., p.y) + mv; sP = p; wP = transformed + vec3(0., lvl, 0.);`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      uniform mat4 mirrorI; uniform sampler2D tA, tB, tObj, tDep; uniform float sizeA, sizeB, seaT, lvl, seen; uniform mat4 mirrorM; uniform vec3 deep, shoal, pitMin, pitMax; varying vec3 wP; varying vec2 sP; ${NOISE} ${HAZE_GLSL} ${pars}
      // how far past the water point is the thing seen in the mirror at q?
      float beyond(vec2 q, vec3 at){ float z = texture2D(tDep, q).r; if (z > .99999) return 1e5; vec4 h = mirrorI * vec4(q, z, 1.); return length(h.xyz / h.w - at); }
      float fo = 0., calm = 0., vary = 0.; vec2 slope = vec2(0.);`)
      .replace('#include <color_fragment>', `if (all(greaterThan(wP, pitMin)) && all(lessThan(wP, pitMax))) discard;
        vec2 p = sP; float dist = length(vViewPosition); ${clip} ${foam}
        vec4 a = texture2D(tA, p / sizeA), b = texture2D(tB, p / sizeB); mat2 tw = mat2(.809, .588, -.588, .809); vec4 c2 = texture2D(tB, tw * p / (sizeB * 3.7) + .31), a2 = texture2D(tA, tw * p / (sizeA * 2.9) + .17);
        float gust = .55 + .9 * n_f(p * .0021 + seaT * .004) ; gust *= .75 + .5 * n_f(p * .011 - seaT * .012);
        slope = a.xy + b.xy * gust; slope += .5 * vec2(dot(vec2(.809, -.588), c2.xy), dot(vec2(.588, .809), c2.xy)) * gust; slope += .35 * a2.xy;
        vary = max(0., a.w - dot(a.xy, a.xy)) + (max(0., b.w - dot(b.xy, b.xy)) + .25 * max(0., c2.w - dot(c2.xy, c2.xy))) * gust * gust + .0007;
        slope *= 1. - calm * .85; vary = mix(vary, .0012, calm * .8);
        float fold = a.z + b.z * .55 * gust, crest = smoothstep(.62, 1.05, fold) * smoothstep(.35, .75, n_f(p * 1.9 + seaT * .2)); fo = max(fo, crest * .8);
        float bub = n_f(p * 3.1 + slope * 1.4) * .6 + n_f(p * 9.7) * .4; float white = smoothstep(1. - fo, 1.25 - fo * .8, bub + .28) * smoothstep(0., .12, fo);
        vec3 body = mix(deep, shoal, .25 + .5 * n_f(p * .0016 + 3.) + .25 * clamp((wP.y - lvl) * .9, 0., 1.)); body = mix(body, shoal * 1.5 + .05, clamp(fo * .55, 0., 1.)); diffuseColor.rgb = mix(body, vec3(.78, .82, .82), white); fo = white;`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mix(clamp(pow(vary, .25), .13, .6), .85, fo);')
      .replace('#include <normal_fragment_maps>', `vec3 wN = normalize(vec3(-slope.x, 1., -slope.y)), wV = normalize((vec4(vViewPosition, 0.) * viewMatrix).xyz); float nv0 = dot(wN, wV); if (nv0 < .03) wN = normalize(wN + wV * (.03 - nv0)); normal = normalize((viewMatrix * vec4(wN, 0.)).xyz);`)
      .replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\n material.specularColor = vec3(.021) * (1. - fo);')
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
        { float sg = sqrt(vary), cv = clamp(dot(wN, wV), 0., 1.), F = (.021 + .979 * pow(1. - cv, 5. * exp(-2.69 * sg))) / (1. + 22.7 * pow(sg, 1.5)); F = clamp(F, 0., 1.) * (1. - fo);
          vec3 r = reflect(-wV, wN), r0 = reflect(-wV, vec3(0., 1., 0.)); r.y = abs(r.y) + .75 * sg * (1. - cv); r = normalize(r);
          vec3 back = vec3(0.);
          #ifdef USE_ENVMAP
            back = textureCubeUV(envMap, envMapRotation * r, clamp(roughnessFactor * .8, .06, .5)).rgb * envMapIntensity * 1.35;
          #endif
          // things standing in or over the water: seen in the mirror, broken up by the same waves
          vec4 m0 = mirrorM * vec4(sP.x, lvl, sP.y, 1.), d0 = mirrorM * vec4(r0, 0.); vec4 ob = vec4(0.); float jit = n_h(gl_FragCoord.xy) - .5; vec3 fw = normalize(vec3(-wV.x, 0., -wV.z));
          for (int i = 0; i < 5; i++) { float k = (float(i) - 2. + jit) * .55 * sg; vec3 rr = normalize(r + vec3(0., 1., 0.) * k * 1.6 + vec3(-fw.z, 0., fw.x) * k * .25); rr.y = max(rr.y, .002); vec4 dd = mirrorM * vec4(rr, 0.); vec2 q0 = m0.xy / m0.w, off = clamp(dd.xy / max(dd.w, .05) - d0.xy / max(d0.w, .05), -.4, .4), q = clamp(q0 + off * 30. / (30. + dist), .002, .998); float far = beyond(q, vec3(sP.x, lvl, sP.y)); if (far > 90.) { q = clamp(q0 + off * 160. / (160. + dist), .002, .998); far = beyond(q, vec3(sP.x, lvl, sP.y)); if (far > 420.) q = clamp(q0 + off, .002, .998); } ob += texture2D(tObj, q); } ob *= seen / 5.;
          reflectedLight.directSpecular /= 1. + .16 * max(reflectedLight.directSpecular.r, reflectedLight.directSpecular.g); reflectedLight.indirectSpecular = F * (back * (1. - ob.a) + ob.rgb);
          float glow = pow(max(dot(normalize(vec3(-wV.x, .0, -wV.z)), normalize(vec3(sunD.x, 0., sunD.z))), 0.), 3.) * clamp((wP.y - lvl) * .8 + .15, 0., 1.); reflectedLight.indirectDiffuse += shoal * glow * .22 * (1. - fo); }`)
      .replace('#include <fog_fragment>', 'gl_FragColor.rgb = hazed(gl_FragColor.rgb, -vViewPosition);');
  };
  mat.customProgramCacheKey = () => ['laut', foam, pars, clip].join('|');
  const mesh = new THREE.Mesh(g, mat); mesh.frustumCulled = false; mesh.receiveShadow = true; mesh.userData.skip = true; mesh.raycast = () => {}; mesh.layers.set(1); mesh.position.y = level; scene.add(mesh); eye.userData.mirror = true;
  const flip = new THREE.Matrix4().makeScale(1, -1, 1), BIAS = new THREE.Matrix4().set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1), up = new THREE.Vector3(), at = new THREE.Vector3(), plane = new THREE.Plane(), v4 = new THREE.Vector4(), q4 = new THREE.Vector4();
  mesh.onBeforeRender = (renderer, sc, cam) => {
    const y0 = u.lvl.value; if (cam.userData.mirror || cam.position.y < y0 || u.seen.value <= 0) return;
    eye.near = cam.near; eye.far = cam.far; eye.position.set(cam.position.x, 2 * y0 - cam.position.y, cam.position.z); at.set(0, 0, -1).applyQuaternion(cam.quaternion); at.y *= -1; up.set(0, 1, 0).applyQuaternion(cam.quaternion); up.y *= -1; eye.up.copy(up); eye.lookAt(at.add(eye.position)); eye.updateMatrixWorld(); eye.projectionMatrix.copy(cam.projectionMatrix);
    M.copy(BIAS).multiply(eye.projectionMatrix).multiply(eye.matrixWorldInverse);
    // clip everything under the water
    plane.setComponents(0, 1, 0, -y0 - 0.05).applyMatrix4(eye.matrixWorldInverse); v4.set(plane.normal.x, plane.normal.y, plane.normal.z, plane.constant); const e = eye.projectionMatrix.elements; q4.set((Math.sign(v4.x) + e[8]) / e[0], (Math.sign(v4.y) + e[9]) / e[5], -1, (1 + e[10]) / e[14]); v4.multiplyScalar(2 / v4.dot(q4)); e[2] = v4.x; e[6] = v4.y; e[10] = v4.z + 1; e[14] = v4.w; MI.copy(BIAS).multiply(eye.projectionMatrix).multiply(eye.matrixWorldInverse).invert();
    const old = renderer.getRenderTarget(), auto = renderer.shadowMap.autoUpdate, seen = sky.visible, col = renderer.getClearColor(new THREE.Color()), al = renderer.getClearAlpha(); renderer.shadowMap.autoUpdate = false; sky.visible = mesh.visible = false; renderer.setClearColor(0, 0);
    renderer.setRenderTarget(mirror); renderer.clear(); renderer.render(sc, eye);
    sky.visible = seen; mesh.visible = true; renderer.shadowMap.autoUpdate = auto; renderer.setClearColor(col, al); renderer.setRenderTarget(old);
  };
  return { mesh, u, big, small, level(y) { u.lvl.value = mesh.position.y = y; }, mirror(k) { u.seen.value = k; }, set(t, cam) { if (t !== big.was) { setTile(big, t, scale, chop); setTile(small, t, scale, chop); big.was = t; } u.seaT.value = t; u.center.value.set(Math.round(cam.position.x), Math.round(cam.position.z)); },
    /** Height of the water at x, z at the last set(t) (large waves only): boats float on it. */
    at: (x, z) => { const f = (v) => ((Math.round(v / big.size * N) % N) + N) % N; return THREE.DataUtils.fromHalfFloat(big.move.image.data[(f(z) * N + f(x)) * 4 + 1]); } };
}
