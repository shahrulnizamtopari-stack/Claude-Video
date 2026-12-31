// The picture: light, sky, surfaces, and the camera-like finishing (contact shadow, lens blur, glow, film colour).
import * as THREE from 'three';
const query = new URLSearchParams(location.search);
export const W = +(query.get('w') || 1080), H = +(query.get('h') || 1920);
export const CAPTURE = query.has('capture');

export const gl = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
gl.setSize(W, H, false);
gl.shadowMap.enabled = true;
gl.shadowMap.type = THREE.PCFSoftShadowMap;
export const scene = new THREE.Scene();
export const camera = new THREE.PerspectiveCamera(30, W / H, 4, 6000);
camera.layers.enable(1);        // layer 1: fine detail that the water mirror skips

export const NOISE = `
  float n_h(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
  float n_v(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(n_h(i), n_h(i+vec2(1,0)), f.x), mix(n_h(i+vec2(0,1)), n_h(i+vec2(1,1)), f.x), f.y); }
  float n_f(vec2 p){ return n_v(p)*.5 + n_v(p*2.07+3.1)*.27 + n_v(p*4.3+7.7)*.15 + n_v(p*8.9+1.3)*.08; }`;

// ---------------------------------------------------------------- light and sky
const MOODS = {
  // late-afternoon sun from the left, pale hazy tropical sky
  siang: { top: '#2f73c0', mid: '#62a2da', low: '#c6dcea', haze: '#aecbdf', sun: '#ffe0b4', power: 4.6, dir: [-0.72, 0.6, 0.55], env: 0.72, exposure: 1.18, cloud: 0.6 },
  senja: { top: '#3c4a7c', mid: '#c98f86', low: '#ffc27e', haze: '#dfb49a', sun: '#ffa860', power: 4.6, dir: [-0.88, 0.27, 0.4], env: 0.7, exposure: 1.0, cloud: 0.9 },
};
export let mood = MOODS.siang;
export const sun = new THREE.DirectionalLight();
sun.castShadow = true;
sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.05; sun.shadow.radius = 2.5;
sun.shadow.mapSize.setScalar(W >= 1000 ? 3584 : 2048);
// Rides with the camera and strengthens when the drone faces the sun, so the subject never goes dark.
export const fill = new THREE.DirectionalLight('#dfe9f5', 0.3);
scene.add(sun, sun.target, fill, fill.target);
const skyU = { top: { value: new THREE.Color() }, mid: { value: new THREE.Color() }, low: { value: new THREE.Color() }, haze: { value: new THREE.Color() }, sunDir: { value: new THREE.Vector3() }, sunCol: { value: new THREE.Color() }, cloud: { value: 0 }, drift: { value: 0 } };
export const sunDir = skyU.sunDir.value;
/** Move the sun (a time-lapse). Call it only from film3d's light(t), so every frame stays a pure function of t. */
export const sunAt = (x, y, z, power = mood.power) => { sunDir.set(x, y, z).normalize(); sun.intensity = power; };
export const sky = new THREE.Mesh(new THREE.SphereGeometry(4000, 48, 32), new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, fog: false, uniforms: skyU,
  vertexShader: 'varying vec3 d; void main(){ d = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
  fragmentShader: `uniform vec3 top, mid, low, haze, sunDir, sunCol; uniform float cloud, drift; varying vec3 d; ${NOISE}
    void main(){ vec3 n = normalize(d); float y = max(n.y, 0.);
      vec3 c = mix(mix(haze, low, smoothstep(0., .05, y)), mix(mid, top, smoothstep(.06, .6, y)), smoothstep(.0, .12, y));
      vec2 q = n.xz / (y + .16);
      float a = n_f(q * vec2(.9, 1.5) + drift), b = n_f(q * 2.6 + a * 1.6 + drift * 1.4);
      float k = smoothstep(.46, .78, a * .62 + b * .42) * smoothstep(.01, .1, y) * cloud;
      float s = max(dot(n, sunDir), 0.);
      c = mix(c, mix(vec3(.80, .84, .90), vec3(1.12, 1.05, .96), .45 + .55 * b), k * .8);
      c += sunCol * (pow(s, 12.) * .10 + pow(s, 220.) * .8);
      gl_FragColor = vec4(c, 1.); }`,
}));
/** Haze that takes the colour of the horizon in the direction you look (warm under the sun, blue away from it). On when the mood has sky.horizon. range: distance at which about two thirds is lost. */
export const hazeU = { hazeMap: { value: null }, hazeShift: { value: 0 }, hazeRange: { value: 5200 }, hazeTop: { value: 420 }, sunD: skyU.sunDir };
export const HAZE_GLSL = `uniform sampler2D hazeMap; uniform float hazeShift, hazeRange, hazeTop; uniform vec3 sunD;
  vec3 hazed(vec3 c, vec3 v){ float d = length(v); vec3 w = normalize((vec4(v, 0.) * viewMatrix).xyz); vec3 h = textureLod(hazeMap, vec2(fract(hazeShift - atan(w.x, w.z) / 6.2831853), .5), 0.).rgb;
    float y0 = max(cameraPosition.y, 0.) / hazeTop, dy = w.y * d / hazeTop, thin = exp(-y0) * (abs(dy) < .001 ? 1. : (1. - exp(-dy)) / dy); return mix(h, c, exp(-pow(d / hazeRange, 1.25) * thin)); }`;
function horizonStrip(map, gain) {   // average colour just over the horizon, 128 directions, blurred round the circle
  const im = map.image, c = document.createElement('canvas'); c.width = 128; c.height = 64; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0, 128, 64);
  const d = g.getImageData(0, 57, 128, 5).data, o = new Float32Array(128 * 4), raw = Array.from({ length: 128 }, (_, x) => [0, 1, 2].map((k) => { let s = 0; for (let y = 0; y < 5; y++) s += (d[(y * 128 + x) * 4 + k] / 255) ** 2.4; return s; }));
  for (let x = 0; x < 128; x++) { for (let k = 0; k < 3; k++) { let s = 0, w = 0; for (let j = -9; j <= 9; j++) { const e = Math.exp(-j * j / 28); s += raw[(x + j + 128) % 128][k] * e; w += e; } o[x * 4 + k] = s / w * gain; } const l = o[x * 4] * 0.3 + o[x * 4 + 1] * 0.6 + o[x * 4 + 2] * 0.1, m = l > 0.42 ? (0.42 + (l - 0.42) * 0.25) / l : 1; for (let k = 0; k < 3; k++) o[x * 4 + k] *= m; o[x * 4 + 3] = 1; }
  const t = new THREE.DataTexture(o, 128, 1, THREE.RGBAFormat, THREE.FloatType); t.wrapS = THREE.RepeatWrapping; t.magFilter = t.minFilter = THREE.LinearFilter; t.needsUpdate = true; return t;
}
/** A photographed sky (upper half of a panorama, stored as (light / 5) ^ (1 / 2.4)). sunAt: where its sun is, 0..1 across the picture; it is turned to match the real sun of the scene. */
function photoSky({ map, sunAt = 0.5, gain = 1, horizon = false, glare = 1 }) {
  if (horizon) { hazeU.hazeMap.value = horizonStrip(map, gain); hazeU.hazeShift.value = sunAt + Math.atan2(sunDir.x, sunDir.z) / (Math.PI * 2); }
  const u = { pic: { value: map }, shift: { value: sunAt + Math.atan2(sunDir.x, sunDir.z) / (Math.PI * 2) }, gain: { value: gain }, haze: skyU.haze, sunDir: skyU.sunDir, sunCol: skyU.sunCol };
  return new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { ...u, ...hazeU }, vertexShader: 'varying vec3 d; void main(){ d = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: `${horizon ? 'uniform sampler2D hazeMap;' : ''} uniform sampler2D pic; uniform float shift, gain; uniform vec3 haze, sunDir, sunCol; varying vec3 d;
      void main(){ vec3 n = normalize(d); float y = max(n.y, 0.); vec2 q = vec2(fract(shift - atan(n.x, n.z) / 6.2831853), clamp(asin(y) / 1.5707963, .002, .998));
        vec3 c = pow(textureLod(pic, q, 0.).rgb, vec3(2.4)) * 5. * gain; c = mix(${horizon ? 'textureLod(hazeMap, vec2(q.x, .5), 0.).rgb' : 'haze'}, c, smoothstep(${horizon ? '.0, .075' : '-.005, .13'}, n.y)); float s = max(dot(n, sunDir), 0.); c += sunCol * (pow(s, 24.) * .12 + pow(s, 260.) * 1.2) * ${glare.toFixed(2)}; gl_FragColor = vec4(c, 1.); }` });
}
sky.renderOrder = -1; sky.frustumCulled = false;
scene.add(sky);
export function setMood(name, reach) {
  mood = MOODS[name] ?? (typeof name === 'object' ? { ...MOODS[name.base ?? 'siang'], ...name } : MOODS.siang);
  for (const k of ['top', 'mid', 'low', 'haze']) skyU[k].value.set(mood[k]);
  skyU.sunCol.value.set(mood.sun); skyU.cloud.value = mood.cloud;
  sunDir.set(...mood.dir).normalize();
  sun.color.set(mood.sun); sun.intensity = mood.power; sun.position.copy(sunDir).multiplyScalar(300);
  Object.assign(sun.shadow.camera, { left: -reach, right: reach, top: reach, bottom: -reach, near: 20, far: 620 });
  scene.fog = new THREE.Fog(mood.haze, 170, 1500);
  if (mood.sky) sky.material = photoSky(mood.sky);
  // the sky itself lights the scene
  const dome = new THREE.Scene(), land = new THREE.Mesh(new THREE.CircleGeometry(3500, 32).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#6d7355' }));
  land.position.y = -60; const copy = new THREE.Mesh(sky.geometry, sky.material); dome.add(copy, land);
  const pm = new THREE.PMREMGenerator(gl); scene.environment = pm.fromScene(dome, 0.01, 1, 8000).texture; scene.environmentIntensity = mood.env;
}

// ---------------------------------------------------------------- surfaces
// Every material gets a procedural skin worked out from the object's own shape: no texture files, no UVs.
const SKINS = {
  polos: 'h = 0.; tint = 1.;',
  plaster: 'float a = n_f(q * .55), st = n_f(vec2(q.x * 1.6, q.y * .16)); h = n_f(q * 5.) * .02; tint = .86 + .2 * a - .2 * smoothstep(.5, .85, st) * vertical;',
  kayu: 'float g = n_f(vec2(q.x * 7., q.y * .5)); h = g * .03; tint = .72 + .5 * g;',
  genting: 'float g = n_f(q * 1.3), s = n_v(q * 2.4); h = n_f(q * 6.) * .012; tint = .7 + .36 * g + .16 * s;',
  batu: 'vec2 c = q * .62; c.x += .5 * mod(floor(c.y), 2.); vec2 f = abs(fract(c) - .5); float j = smoothstep(.5, .455, max(f.x, f.y)); h = j * .012 + n_f(q * 4.) * .008; tint = (.8 + .3 * n_h(floor(c)) ) * mix(.62, 1., j) * (.88 + .24 * n_f(q * .5));',
  turap: 'float r = length(oP.xz), ring = floor(r / 1.45), seg = floor(6. + ring * 5.); float an = atan(oP.z, oP.x) / 6.28318 * seg + ring * .37; vec2 f = vec2(abs(fract(r / 1.45) - .5), abs(fract(an) - .5)); float w = .035; float j = smoothstep(.5, .5 - w, f.x) * smoothstep(.5, .5 - w * 1.6, f.y); h = j * .01 + n_f(oP.xz * 4.) * .006; tint = (.84 + .2 * n_h(vec2(ring, floor(an)))) * mix(.66, 1., j) * (.88 + .24 * n_f(oP.xz * .22));',
  aspal: 'vec2 a = mat2(.8, .6, -.6, .8) * q; h = n_v(a * 27.) * .004; tint = .82 + .28 * n_f(a * .35) + .1 * n_v(a * 31.) + .06 * n_v(mat2(.6, .8, -.8, .6) * a * 17.);',
  logam: 'h = n_f(q * 3.) * .006; tint = .85 + .25 * n_f(q * vec2(.8, .3));',
};
/** The ground cut: anything marked cut disappears inside this box, so the soil below can be seen. */
export const pit = { floor: -99, min: { value: new THREE.Vector3(0, -99, 0) }, max: { value: new THREE.Vector3(0, -98, 0) }, holes: { value: Array.from({ length: 6 }, () => new THREE.Vector4()) } };   // holes: [x0, x1, z0, z1] open to the sky (tanks, wells)
/** The sea as a volume, cut open at z = cut like an aquarium. Things under y = 0 fade into the water with distance and get light ripples. sea.on.value = 1 switches it on. */
export const sea = { on: { value: 0 }, cut: { value: 0 }, clear: { value: 46 }, depth: { value: 22 }, near: { value: new THREE.Color('#3f9db0') }, deep: { value: new THREE.Color('#0d4159') }, time: { value: 0 }, dry: { value: Array.from({ length: 5 }, () => new THREE.Vector4(1, 0, 0, 0)) }, dryZ: { value: [-1e4, -1e4, -1e4, -1e4, -1e4] } };   // dry: [x0, x1, y0, y1] boxes of air under the sea (inside a tunnel), reaching back to z = dryZ
export function surface(hex, { skin = 'polos', rough = 0.8, metal = 0, cut = false, vertexColors = false, side = THREE.FrontSide, extra = '', extraRough = '', extraNormal = '', basis = false, warp = null, extraPars = '', uniforms = {}, ...rest } = {}) {   // warp: { pars, code } GLSL that moves the vertex p and may turn the normal by the matrix `turn` (see bentang)
  const haze = hazeU.hazeMap.value !== null;
  const m = new THREE.MeshStandardMaterial({ color: hex, roughness: rough, metalness: metal, vertexColors, side, ...rest });
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, { pitMin: pit.min, pitMax: pit.max, pitHoles: pit.holes, seaOn: sea.on, seaCut: sea.cut, seaClear: sea.clear, seaDepth: sea.depth, seaNear: sea.near, seaDeep: sea.deep, seaTime: sea.time, seaDry: sea.dry, seaDryZ: sea.dryZ }, haze ? hazeU : {}, warp?.uniforms ?? {}, uniforms);
    if (warp) s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\n${warp.pars}`).replace('#include <beginnormal_vertex>', `vec3 p = position; mat3 turn = mat3(1.); ${warp.code}\n vec3 objectNormal = turn * normal;`).replace('#include <begin_vertex>', 'vec3 transformed = p;');
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nvarying vec3 oP, oN, wP;${basis ? ' varying mat3 oM;' : ''}`)
      .replace('#include <fog_vertex>', `#include <fog_vertex>
        oP = position; oN = normal; vec4 wq = vec4(transformed, 1.);
        #ifdef USE_INSTANCING
          wq = instanceMatrix * wq;
        #endif
        wP = (modelMatrix * wq).xyz;
        ${basis ? `mat3 bm = mat3(1.);
        #ifdef USE_INSTANCING
          bm = mat3(instanceMatrix);
        #endif
        oM = normalMatrix * mat3(normalize(bm[0]), normalize(bm[1]), normalize(bm[2]))${warp ? ' * turn' : ''};` : ''}`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
        varying vec3 oP, oN, wP; ${basis ? 'varying mat3 oM;' : ''} uniform vec3 pitMin, pitMax; uniform vec4 pitHoles[6]; uniform float seaOn, seaCut, seaClear, seaDepth, seaTime; uniform vec3 seaNear, seaDeep; uniform vec4 seaDry[5]; uniform float seaDryZ[5]; ${NOISE} ${haze ? HAZE_GLSL : ''} ${extraPars}
        vec2 skin(){ vec3 ax = abs(oN); float vertical = step(ax.y, .7); vec2 q = ax.y > .7 ? oP.xz : ax.x > ax.z ? oP.zy : oP.xy; float h, tint; ${SKINS[skin]} return vec2(h, tint); }`)
      .replace('#include <color_fragment>', `#include <color_fragment>
        ${cut ? 'if (all(greaterThan(wP, pitMin)) && all(lessThan(wP, pitMax))) discard; for (int i = 0; i < 6; i++) if (wP.x > pitHoles[i].x && wP.x < pitHoles[i].y && wP.z > pitHoles[i].z && wP.z < pitHoles[i].w) discard;' : ''}
        vec2 sk = skin(); diffuseColor.rgb *= sk.y; ${extra}`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>\n${extraRough}`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        { vec3 vx = dFdx(-vViewPosition), vy = dFdy(-vViewPosition); vec3 r1 = cross(vy, normal), r2 = cross(normal, vx); float det = dot(vx, r1);
          float far = 1. - smoothstep(60., 190., length(vViewPosition));
          vec3 g = sign(det) * (dFdx(sk.x) * r1 + dFdy(sk.x) * r2) * 3. * far; normal = normalize(abs(det) * normal - g); } ${extraNormal}`)
      .replace('#include <fog_fragment>', `${haze ? 'gl_FragColor.rgb = hazed(gl_FragColor.rgb, -vViewPosition);' : '#include <fog_fragment>'}
        bool seaWet = seaOn > .5 && wP.y < 0. && wP.z < seaCut; if (seaWet) for (int i = 0; i < 5; i++) if (wP.x > seaDry[i].x && wP.x < seaDry[i].y && wP.y > seaDry[i].z && wP.y < seaDry[i].w && wP.z > seaDryZ[i]) seaWet = false;
        if (seaWet) {
          vec3 up = normalize(cross(dFdx(wP), dFdy(wP))); vec2 cq = wP.xz * .42 + wP.y * .1; float ca = n_v(cq + seaTime * .32), cb = n_v(cq * 1.7 - seaTime * .4 + 5.); float rip = pow(1. - abs(ca - cb), 9.);
          gl_FragColor.rgb *= 1. + rip * .95 * abs(up.y) * exp(wP.y / seaDepth * .55);
          float through = cameraPosition.z > seaCut ? (seaCut - wP.z) / (cameraPosition.z - wP.z) : 1.; float run = through * length(wP - cameraPosition);
          vec3 tone = mix(seaDeep, seaNear, smoothstep(-seaDepth * 1.15, 0., wP.y)); gl_FragColor.rgb = mix(gl_FragColor.rgb, tone, 1. - exp(-run / seaClear)); }`);
  };
  m.customProgramCacheKey = () => [skin, cut, extra, extraPars, extraRough, extraNormal, basis, warp?.code].join('|');
  return m;
}

// ---------------------------------------------------------------- finishing
const half = { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter };
const target = (k, o = {}) => new THREE.WebGLRenderTarget(Math.round(W * k), Math.round(H * k), { ...half, depthBuffer: false, ...o });
const shot = target(1, { samples: 4, depthBuffer: true, depthTexture: new THREE.DepthTexture(W, H, THREE.UnsignedIntType) });
const aoA = target(0.5), aoB = target(0.5), softA = target(0.5), glowA = target(0.25), glowB = target(0.25);
const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), flat = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), stage = new THREE.Scene();
quad.frustumCulled = false; stage.add(quad);
const pass = (uniforms, fragmentShader) => new THREE.ShaderMaterial({ uniforms: Object.fromEntries(Object.entries(uniforms).map(([k, v]) => [k, { value: v }])), depthTest: false, depthWrite: false, toneMapped: false,
  vertexShader: 'varying vec2 uv0; void main(){ uv0 = uv; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: `varying vec2 uv0; ${fragmentShader}` });
// Positions are read at exact pixel centres; reading between two pixels gives false contact shadows (vertical stripes on flat walls).
const DEPTH = `
  #define SIZE vec2(${W}., ${H}.)
  uniform sampler2D depth; uniform mat4 inv; vec3 at(vec2 p){ p = (floor(p * SIZE) + .5) / SIZE; vec4 v = inv * vec4(vec3(p, texture2D(depth, p).r) * 2. - 1., 1.); return v.xyz / v.w; }`;
const aoPass = pass({ depth: shot.depthTexture, inv: new THREE.Matrix4(), px: new THREE.Vector2(1 / W, 1 / H), scale: 1 }, `${DEPTH} uniform vec2 px; uniform float scale;
  void main(){
    vec2 c0 = uv0 + px * .25; vec3 p = at(c0); if (p.z < -1400.) { gl_FragColor = vec4(1.); return; }
    vec3 r = at(c0 + vec2(px.x, 0.)) - p, l = p - at(c0 - vec2(px.x, 0.)), u = at(c0 + vec2(0., px.y)) - p, d = p - at(c0 - vec2(0., px.y));
    vec3 n = normalize(cross(abs(r.z) < abs(l.z) ? r : l, abs(u.z) < abs(d.z) ? u : d));
    float spin = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) * 6.28318, occ = 0.;
    for (int i = 0; i < 14; i++) {
      float k = (float(i) + .5) / 14., a = spin + float(i) * 2.39996, R = mix(.35, 3.6, k * k);
      vec2 o = vec2(cos(a), sin(a)) * R * scale / -p.z; o.x *= float(${(H / W).toFixed(5)});
      vec3 v = at(c0 + o) - p; float len = length(v);
      occ += max(dot(v, n) - .03 - .0012 * -p.z, 0.) / (len * len + .15) * len * smoothstep(5., 1.5, len);
    }
    gl_FragColor = vec4(vec3(clamp(1. - occ / 14. * 2.1, 0., 1.)), 1.);
  }`);
const aoBlur = pass({ map: aoA.texture, depth: shot.depthTexture, inv: aoPass.uniforms.inv.value, px: new THREE.Vector2(2 / W, 2 / H) }, `${DEPTH} uniform sampler2D map; uniform vec2 px;
  void main(){ float z = at(uv0).z, s = 0., w = 0.;
    for (int x = -2; x <= 2; x++) for (int y = -2; y <= 2; y++) { vec2 q = uv0 + vec2(x, y) * px; float k = exp(-abs(at(q).z - z) * .9); s += texture2D(map, q).r * k; w += k; }
    gl_FragColor = vec4(vec3(s / w), 1.); }`);
/** Mist with real depth: clouds lying in the valleys and round the peaks. amount 0 = off (nothing is drawn). It fills everything under `top` (soft over `fall` units) and stays out of the opened ground. */
export const mist = { amount: 0, top: 40, fall: 40, size: 70, reach: 1300, near: 30, color: new THREE.Color('#dfe7ee'), drift: new THREE.Vector2(), clear: new THREE.Vector3(0, 0, 0) };
const NO_MIST = new THREE.DataTexture(new Float32Array([0, 0, 0, 1]), 1, 1, THREE.RGBAFormat, THREE.FloatType); NO_MIST.needsUpdate = true;
let mistA = null, mistB = null;
const mistPass = pass({ depth: shot.depthTexture, inv: aoPass.uniforms.inv.value, world: new THREE.Matrix4(), amount: 0, top: 0, fall: 1, size: 70, reach: 1300, near: 30, color: new THREE.Color(), sunCol: new THREE.Color(), sunDir: new THREE.Vector3(), drift: new THREE.Vector2(), clear: new THREE.Vector3(), pitMin: pit.min.value, pitMax: pit.max.value }, `${DEPTH} ${NOISE}
  uniform mat4 world; uniform float amount, top, fall, size, reach, near; uniform vec3 color, sunCol, sunDir, pitMin, pitMax, clear; uniform vec2 drift;
  void main(){ vec3 v = at(uv0), o = world[3].xyz, e = (world * vec4(v, 1.)).xyz, d = e - o; float len = length(d); d /= len; len = min(len, reach); float spin = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715))));
    float T = 1., was = 0.; vec3 S = vec3(0.); float s = max(dot(d, sunDir), 0.); vec3 lit = mix(color, sunCol, .25 + .45 * pow(s, 6.));
    for (int i = 0; i < 20; i++) { float k = (float(i) + spin) / 20.; k = k * k * .6 + k * .4; float r = k * len, stepLen = r - was; was = r; vec3 q = o + d * r;
      if (all(greaterThan(q, pitMin)) && all(lessThan(q, pitMax))) continue;
      if (q.y > top + size * .5) continue;
      vec2 p = q.xz / size + drift; float a = n_f(p + q.y * .006), b = n_f(p * 2.9 - drift * 1.7 + vec2(q.y * .021, 7.));
      float h = top + (a - .5) * size * 1.1 + (b - .5) * size * .35, m = smoothstep(h, h - fall, q.y) * smoothstep(.22, .62, a * .6 + b * .4) * smoothstep(near * .4, near, r);
      if (clear.z > 0.) m *= smoothstep(clear.z * .55, clear.z, length(q.xz - clear.xy));
      float f = exp(-m * amount * stepLen); S += T * (1. - f) * lit * mix(.62, 1.12, smoothstep(h - fall * 1.2, h, q.y)); T *= f; }
    gl_FragColor = vec4(S, T); }`);
const mistBlur = pass({ map: null, px: new THREE.Vector2(3 / W, 3 / H) }, `uniform sampler2D map; uniform vec2 px; void main(){ vec4 s = vec4(0.); for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) s += texture2D(map, uv0 + vec2(x, y) * px); gl_FragColor = s / 9.; }`);
const COC = `uniform float focus, blur; float coc(float z){ float d = -z; float k = (d - focus) / d; return clamp(abs(k) - .13, 0., .62) * blur; }`;
const VEIL = 'uniform sampler2D veil; vec3 seen(vec3 c, vec2 q){ vec4 m = texture2D(veil, q); return c * m.a + m.rgb; }';
const softPass = pass({ veil: NO_MIST, map: shot.texture, ao: aoB.texture, depth: shot.depthTexture, inv: aoPass.uniforms.inv.value, focus: 100, blur: 1 }, `${DEPTH} ${COC} ${VEIL} uniform sampler2D map, ao;
  void main(){ float z = at(uv0).z, me = coc(z); vec3 s = vec3(0.); float w = 0.; float spin = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) * 6.28318;
    for (int i = 0; i < 22; i++) { float k = sqrt((float(i) + .5) / 22.), a = float(i) * 2.39996 + spin; vec2 o = vec2(cos(a), sin(a)) * k * max(me, .002); o.y *= float(${(W / H).toFixed(5)});
      vec2 q = uv0 + o; float zq = at(q).z, c = coc(zq); float g = zq < z - 1. ? 1. : smoothstep(0., 1., c / max(k * me, 1e-4)); g = max(g, .02);
      vec3 col = min(seen(texture2D(map, q).rgb * mix(1., texture2D(ao, q).r, .85), q), vec3(6.)); g *= 1. + .35 * dot(col, vec3(.33)); s += col * g; w += g; }
    gl_FragColor = vec4(s / w, me); }`);
const bright = pass({ map: softA.texture }, `uniform sampler2D map; void main(){ vec3 c = texture2D(map, uv0).rgb; float l = max(c.r, max(c.g, c.b)); gl_FragColor = vec4(min(c * smoothstep(.85, 1.8, l), vec3(4.)), 1.); }`);
const blurPass = pass({ map: null, dir: new THREE.Vector2() }, `uniform sampler2D map; uniform vec2 dir; void main(){ vec3 s = vec3(0.); float w = 0.; for (int i = -9; i <= 9; i++) { float g = exp(-float(i * i) / 32.); s += texture2D(map, uv0 + dir * float(i)).rgb * g; w += g; } gl_FragColor = vec4(s / w, 1.); }`);
const finish = pass({ veil: NO_MIST, map: shot.texture, soft: softA.texture, ao: aoB.texture, glow: glowA.texture, depth: shot.depthTexture, inv: aoPass.uniforms.inv.value, focus: 100, blur: 1, toneMappingExposure: 1, time: 0 }, `${DEPTH} ${COC} ${VEIL} uniform sampler2D map, soft, ao, glow; uniform float time; ${NOISE}
  #define saturate(a) clamp(a, 0., 1.)
  #include <tonemapping_pars_fragment>
  void main(){
    float k = smoothstep(.0012, .0035, coc(at(uv0).z));
    vec3 c = mix(seen(texture2D(map, uv0).rgb * mix(vec3(1.), pow(vec3(texture2D(ao, uv0).r), vec3(1., 1.06, 1.1)), .85), uv0), texture2D(soft, uv0).rgb, k);
    c += texture2D(glow, uv0).rgb * .32;
    c = AgXToneMapping(c * 1.42);
    c = pow(max(c, 0.), vec3(1. / 2.2));
    float l = dot(c, vec3(.2126, .7152, .0722));
    float blue = smoothstep(.0, .16, c.b - max(c.r, c.g)) * (1. - smoothstep(.2, .62, l));
    c = mix(vec3(l), c, mix(1.36, .62, blue));                             // colour back after the film curve, but shade stays grey, not blue
    c = mix(c, c * c * (3. - 2. * c), .42);                                // contrast
    c += mix(vec3(-.012, .002, .018), vec3(.008, .003, -.006), smoothstep(.15, .8, l)); // cool shadows, warm light
    vec2 v = uv0 - vec2(.5, .56); c *= 1. - .2 * smoothstep(.14, .62, dot(v, v) * 1.5);
    c += (n_h(gl_FragCoord.xy + fract(time * 7.13) * 91.) - .5) * .009;
    gl_FragColor = vec4(c, 1.); }`);
const draw = (mat, to) => { quad.material = mat; gl.setRenderTarget(to); gl.render(stage, flat); };
/** Render one finished frame. focus = distance to the subject; lens = blur amount (0 = none). */
export function develop(t, focus, lens) {
  skyU.drift.value = t * 0.004;
  gl.setRenderTarget(shot); gl.render(scene, camera);
  aoPass.uniforms.inv.value.copy(camera.projectionMatrixInverse);
  aoPass.uniforms.scale.value = 0.5 / Math.tan(camera.fov * Math.PI / 360);
  for (const p of [softPass, finish]) { p.uniforms.inv.value = aoPass.uniforms.inv.value; p.uniforms.focus.value = focus; p.uniforms.blur.value = 0.012 * lens; }
  finish.uniforms.toneMappingExposure.value = mood.exposure; finish.uniforms.time.value = t;
  draw(aoPass, aoA); draw(aoBlur, aoB);
  if (mist.amount > 0) {
    mistA ??= target(1 / 3); mistB ??= target(1 / 3); const u = mistPass.uniforms;
    for (const k of ['amount', 'top', 'fall', 'size', 'reach', 'near', 'drift', 'color', 'clear']) u[k].value = mist[k];
    u.world.value.copy(camera.matrixWorld); u.sunCol.value.copy(skyU.sunCol.value); u.sunDir.value.copy(sunDir); draw(mistPass, mistA); mistBlur.uniforms.map.value = mistA.texture; draw(mistBlur, mistB);
  }
  softPass.uniforms.veil.value = finish.uniforms.veil.value = mist.amount > 0 ? mistB.texture : NO_MIST;
  draw(softPass, softA); draw(bright, glowA);
  for (const s of [1, 2.2]) {
    blurPass.uniforms.map.value = glowA.texture; blurPass.uniforms.dir.value.set(4 * s / W, 0); draw(blurPass, glowB);
    blurPass.uniforms.map.value = glowB.texture; blurPass.uniforms.dir.value.set(0, 4 * s / H); draw(blurPass, glowA);
  }
  draw(finish, null);
  return gl.domElement;
}
aoBlur.uniforms.inv.value = softPass.uniforms.inv.value = finish.uniforms.inv.value = aoPass.uniforms.inv.value;
