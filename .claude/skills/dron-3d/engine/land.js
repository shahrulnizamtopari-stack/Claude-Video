// Ground, water, grass, trees.
import * as THREE from 'three';
import { Reflector } from './vendor/Reflector.js';
import { W, H, scene, surface, setMood, mood, sunDir, pit, NOISE } from './look.js';
import { ramp, mix, layered, noise, random } from './maths.js';

// A ground is a function (x, z) -> height. Water sits at y = 0.
const farHills = (x, z, from = 420) => { const d = Math.hypot(x, z); return ramp(d, from, from + 420) * (6 + 95 * layered(x / 210 + 4, z / 210) ** 1.6); };
export const grounds = {
  /** Flat dry land at y = height. */
  darat: ({ height = 3, flat = 420 } = {}) => (x, z) => height + farHills(x, z, flat) + ramp(Math.hypot(x, z), 70, 200) * (layered(x / 60, z / 60) - 0.4) * 3,
  /** River running along z, water from centre - half to centre + half. */
  sungai: ({ half = 60, centre = 0, height = 3 } = {}) => (x, z) => {
    const off = Math.abs(x - centre - 14 * Math.sin(z / 170)) - half + (layered(x / 18, z / 18) - 0.5) * 5;
    return mix(-9, height + farHills(x, z) * ramp(off, 15, 260), ramp(off, -9, 7));
  },
  /** Flat land for z < shore, open sea in front. */
  pantai: ({ shore = 20, height = 3 } = {}) => (x, z) => mix(height + farHills(x, z) * ramp(shore - z, 15, 260), -9, ramp(z - shore - 6 * Math.sin(x / 60), -6, 8)),
  /** Sea with islands [[x, z, radius, height], ...]. */
  pulau: ({ islands = [[0, 0, 60, 6]] } = {}) => (x, z) => {
    let y = -9;
    for (const [cx, cz, r, h] of islands) y = Math.max(y, mix(h, -9, ramp(Math.hypot(x - cx, z - cz) + (layered(x / 25, z / 25) - 0.5) * r * 0.25, r * 0.72, r * 1.1)));
    return y;
  },
};
let groundFn = () => 0;
export const groundAt = (x, z) => groundFn(x, z);
const GRASS = { a: '#6d8a3a', b: '#4a6d2e', dry: '#9a9c55' };
const grassTone = (x, z, c, tmp) => c.set(GRASS.a).lerp(tmp.set(GRASS.b), layered(x / 26, z / 26)).lerp(tmp.set(GRASS.dry), ramp(layered(x / 48 + 9, z / 48), 0.55, 0.85) * 0.4);

function groundMesh(fn) {
  const size = 2600, cells = 320, g = new THREE.PlaneGeometry(size, size, cells, cells).rotateX(-Math.PI / 2), p = g.attributes.position;
  const squeeze = (v) => { const k = v / (size / 2); return Math.sign(k) * (0.2 * Math.abs(k) + 0.8 * Math.abs(k) ** 2.4) * (size / 2); };
  for (let i = 0; i < p.count; i++) { const x = squeeze(p.getX(i)), z = squeeze(p.getZ(i)); p.setXYZ(i, x, fn(x, z), z); }
  g.computeVertexNormals();
  const n = g.attributes.normal, col = new Float32Array(p.count * 3), c = new THREE.Color(), tmp = new THREE.Color();
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
    grassTone(x, z, c, tmp).lerp(tmp.set('#36562b'), ramp(Math.hypot(x, z), 260, 420) * 0.85);   // far land is forest
    c.lerp(tmp.set('#8b7f6a'), ramp(1 - n.getY(i), 0.3, 0.55)).lerp(tmp.set('#a08d68'), 1 - ramp(y, 0.8, 2.2));
    c.toArray(col, i * 3);
  }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  const m = new THREE.Mesh(g, surface('#ffffff', { rough: 0.95, vertexColors: true, cut: true, envMapIntensity: 0.8,
    extra: 'float gd = length(vViewPosition); diffuseColor.rgb *= .74 + .3 * n_f(oP.xz * .3) + .24 * n_f(oP.xz * 2.1) * (1. - smoothstep(120., 420., gd)) + .5 * (n_f(oP.xz * .11) - .5) * smoothstep(200., 500., gd);' }));
  m.receiveShadow = true;
  return m;
}

// ---------------------------------------------------------------- water
const FOAM_MAX = 6;
const waterShader = {
  name: 'DronWater',
  uniforms: {
    color: { value: null }, tDiffuse: { value: null }, textureMatrix: { value: null }, time: { value: 0 }, sunDir: { value: new THREE.Vector3() }, flow: { value: new THREE.Vector2(0, 1) }, dryX: { value: -1e6 }, haze: { value: new THREE.Color() },
    pitMin: { value: null }, pitMax: { value: null }, deep: { value: new THREE.Color() }, shoal: { value: new THREE.Color() }, sunCol: { value: new THREE.Color() }, foam: { value: Array.from({ length: FOAM_MAX }, () => new THREE.Vector4()) },
  },
  vertexShader: `uniform mat4 textureMatrix; varying vec4 uvR; varying vec3 wp;
    void main(){ uvR = textureMatrix * vec4(position, 1.); vec4 w = modelMatrix * vec4(position, 1.); wp = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
  fragmentShader: `uniform sampler2D tDiffuse; uniform float time, dryX; uniform vec3 sunDir, haze, deep, shoal, sunCol; uniform vec2 flow; uniform vec4 foam[${FOAM_MAX}]; uniform vec3 pitMin, pitMax; varying vec4 uvR; varying vec3 wp; ${NOISE}
    float wave(vec2 p){ return n_v(p + time * .35) * .5 + n_v(p * 2.3 - time * .5) * .3 + n_v(p * 5.1 + time * .8) * .2; }
    void main(){
      if (all(greaterThan(wp, pitMin - 1.)) && all(lessThan(wp, pitMax + 1.)) || wp.x < dryX) discard;   // dryX: no water left of this line (open tanks below river level)
      vec2 q = wp.xz - flow * time * 1.6; float dist = length(cameraPosition - wp), calm = 1. / (1. + dist * .006); vec2 e = vec2(.3, 0.);
      float a = wave(q * .4); vec2 slope = vec2(wave((q + e.xy) * .4) - a, wave((q + e.yx) * .4) - a) * 1.5 * calm;
      vec3 N = normalize(vec3(-slope.x, 1., -slope.y)), V = normalize(cameraPosition - wp);
      vec4 r = uvR; r.xy += slope * vec2(.22, .5) * r.w;
      vec3 mirror = texture2DProj(tDiffuse, r).rgb;
      float fres = .06 + .94 * pow(1. - max(dot(N, V), 0.), 4.);
      vec3 body = mix(deep, shoal, n_f(q * .03));
      vec3 c = mix(body, mirror, clamp(fres * .85, 0., .8));
      c += sunCol * pow(max(dot(reflect(-V, N), sunDir), 0.), 260.) * 1.6;
      for (int i = 0; i < ${FOAM_MAX}; i++) { float d = length(wp.xz - foam[i].xy) / max(foam[i].z, .01); c = mix(c, vec3(.82, .86, .86), clamp(foam[i].w * smoothstep(1., .2, d + (n_f(wp.xz * .9 + time * .6) - .5) * 1.3), 0., 1.) * .8); }
      gl_FragColor = vec4(mix(c, haze, smoothstep(170., 1500., dist)), 1.);
    }`,
};
export let water = null;
/** White foam patch number i (0-5) at x, z. amount 0..1 */
export function foam(i, x, z, radius, amount) { if (water) water.material.uniforms.foam.value[i].set(x, z, radius, amount); }
const WATERS = { sungai: ['#24505a', '#4a7568'], laut: ['#0e3f55', '#1f6d7c'], tasik: ['#1f4a4e', '#3a6a62'] };

/** Call once, first. ground: grounds.sungai(...) etc. mood: 'siang' | 'senja'. water: 'sungai' | 'laut' | 'tasik' | false. */
export function world({ ground = grounds.darat(), water: wet = 'sungai', mood: m = 'siang', flow = [0, 1], shadowReach = 95, terrain = true } = {}) {
  setMood(m, shadowReach);
  groundFn = ground; if (terrain) scene.add(groundMesh(ground));   // terrain: false = the story brings its own land (foto.js: daratan)
  if (!wet) return;
  water = new Reflector(new THREE.PlaneGeometry(9000, 9000), { textureWidth: W >> 1, textureHeight: H >> 1, clipBias: 0.003, multisample: 0, shader: waterShader });
  water.rotation.x = -Math.PI / 2;
  const u = water.material.uniforms, [deep, shoal] = WATERS[wet] ?? WATERS.sungai;
  u.pitMin = pit.min; u.pitMax = pit.max; u.sunDir.value.copy(sunDir); u.haze.value.set(mood.haze); u.flow.value.set(...flow).normalize(); u.deep.value.set(deep); u.shoal.value.set(shoal); u.sunCol.value.set(mood.sun);
  scene.add(water);
}

// ---------------------------------------------------------------- plants (instanced, thousands at a time)
function shape(tris, colours, normals) {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(tris, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(colours, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(normals, 3));
  return g;
}
const culled = [], cone = new THREE.Frustum(), look = new THREE.Matrix4(), ball = new THREE.Sphere();
/** Grass and forest have no shadow or reflection, so only the plants the camera can see are drawn. */
export function cullPlants(camera) {
  cone.setFromProjectionMatrix(look.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse));
  for (const { m, spots, matrices, colours, reach } of culled) {
    let n = 0; ball.radius = reach;
    spots.forEach(([x, y, z], i) => {
      if (!cone.intersectsSphere(ball.set(ball.center.set(x, y, z), reach))) return;
      m.instanceMatrix.array.set(matrices.subarray(i * 16, i * 16 + 16), n * 16); m.instanceColor.array.set(colours.subarray(i * 3, i * 3 + 3), n * 3); n++;
    });
    m.count = n; m.visible = n > 0; m.instanceMatrix.needsUpdate = m.instanceColor.needsUpdate = true;
  }
}
function plant(geometry, spots, { shadow = true, fine = false, tint = () => 1 } = {}) {
  const m = new THREE.InstancedMesh(geometry, surface('#ffffff', { rough: 0.85, vertexColors: true, side: THREE.DoubleSide, cut: fine, envMapIntensity: 0.9 }), spots.length);
  // leaves are lit by the direction of the whole crown, not by each tiny face, so they look soft
  const old = m.material.onBeforeCompile;
  m.material.onBeforeCompile = (s) => { old(s); s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nnormal = normalize(vNormal);'); };
  m.material.customProgramCacheKey = () => `plant${fine}`;
  const M = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), c = new THREE.Color();
  spots.forEach(([x, y, z, s, a, tone], i) => { m.setMatrixAt(i, M.compose(new THREE.Vector3(x, y, z), q.setFromAxisAngle(up, a), new THREE.Vector3(s, s, s))); m.setColorAt(i, tone ?? c.setScalar(tint(i))); });
  m.castShadow = shadow; m.receiveShadow = true; m.frustumCulled = false;
  if (!shadow) { m.layers.set(1); culled.push({ m, spots, matrices: m.instanceMatrix.array.slice(), colours: m.instanceColor.array.slice(), reach: fine ? 1.5 : 16 }); }
  scene.add(m); return m;
}
const CROWNS = { // lumps [x, y, z, r], leaf colours light / dark, trunk height
  rimbun: { lumps: [[0, 6.4, 0, 2.7], [1.9, 5.4, 0.6, 2], [-1.7, 5.6, -0.8, 2.1], [0.3, 5.2, 1.9, 1.8], [-0.4, 5.3, -1.9, 1.8]], light: '#8aa348', dark: '#2f4a22', trunk: 4.8, leaves: 430, leaf: 0.94 },
  payung: { lumps: [[0, 6.6, 0, 3.1], [2.9, 5.7, 0.5, 2.4], [-2.8, 5.9, -0.6, 2.5], [0.6, 5.6, 2.8, 2.3], [-0.6, 5.8, -2.8, 2.3]], light: '#7d9a45', dark: '#2a4422', trunk: 4.6, leaves: 520, leaf: 1.0, flat: 0.8 },
  renek: { lumps: [[0, 0.7, 0, 0.9], [0.7, 0.5, 0.3, 0.65], [-0.6, 0.5, -0.2, 0.7]], light: '#7c8f45', dark: '#33481f', trunk: 0, leaves: 120, leaf: 0.4 },
};
function crown({ lumps, light, dark, trunk, leaves, flat = 0.85, leaf = 0.78 }, seed) {
  const r = random(seed), P = [], C = [], N = [], L = new THREE.Color(light), D = new THREE.Color(dark), c = new THREE.Color(), mid = lumps[0];
  const v = new THREE.Vector3(), n = new THREE.Vector3(), a = new THREE.Vector3(), b = new THREE.Vector3();
  for (let i = 0; i < leaves; i++) {
    const l = lumps[Math.floor(r() * lumps.length)], u = r() * 2 - 1, th = r() * Math.PI * 2, s = Math.sqrt(1 - u * u), deep = r() ** 3 * 0.5;
    n.set(s * Math.cos(th), u, s * Math.sin(th)); v.copy(n).multiplyScalar(l[3] * (1 - deep)); v.y *= flat; v.add(new THREE.Vector3(l[0], l[1], l[2]));
    a.set(r() - 0.5, r() - 0.5, r() - 0.5).cross(n).normalize(); b.crossVectors(n, a).addScaledVector(n, (r() - 0.5) * 1.4).normalize();
    const w = leaf * (0.6 + 0.7 * r()), tone = Math.min(1, Math.max(0, 0.42 + 0.42 * u + (r() - 0.5) * 0.5 - deep));
    c.copy(D).lerp(L, tone); n.set(v.x - mid[0], (v.y - mid[1]) * 1.1 + 1.2, v.z - mid[2]).normalize();
    const pt = (x, y) => [v.x + a.x * x * w + b.x * y * w, v.y + a.y * x * w + b.y * y * w, v.z + a.z * x * w + b.z * y * w];
    const [p0, p1, p2, p3] = [pt(-0.32, 0), pt(0, -0.75), pt(0.32, 0), pt(0, 0.75)];
    P.push(...p0, ...p1, ...p2, ...p0, ...p2, ...p3); for (let k = 0; k < 6; k++) { C.push(c.r, c.g, c.b); N.push(n.x, n.y, n.z); }
  }
  if (trunk) {
    const wood = new THREE.Color('#5d4a36');
    for (const [bx, by, bz] of [[0, trunk + 1, 0], ...lumps.slice(1, 5).map((l) => [l[0] * 0.8, l[1] - 0.3, l[2] * 0.8])]) {
      const from = bx || bz ? trunk * 0.62 : 0, g = new THREE.CylinderGeometry(bx || bz ? 0.07 : 0.16, bx || bz ? 0.15 : 0.36, 1, 7, 1, true).translate(0, 0.5, 0).toNonIndexed();
      const d = new THREE.Vector3(bx, by - from, bz), q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize());
      g.applyMatrix4(new THREE.Matrix4().compose(new THREE.Vector3(0, from, 0), q, new THREE.Vector3(1, d.length(), 1)));
      P.push(...g.attributes.position.array); N.push(...g.attributes.normal.array); for (let k = 0; k < g.attributes.position.count; k++) C.push(wood.r, wood.g, wood.b);
    }
  }
  return shape(P, C, N);
}
function palm(seed) {
  const r = random(seed), P = [], C = [], N = [], wood = new THREE.Color('#7a6a55'), c = new THREE.Color(), tall = 9 + r() * 2, leanX = (r() - 0.5) * 3;
  const trunk = (k) => new THREE.Vector3(leanX * k * k, tall * k, 0);
  for (let s = 0; s < 8; s++) for (let i = 0; i < 6; i++) {
    const p = (k, j) => { const a = j / 6 * Math.PI * 2, w = mix(0.3, 0.17, k) * (1 + 0.1 * (s % 2)); return trunk(k).add(new THREE.Vector3(Math.cos(a) * w, 0, Math.sin(a) * w)); };
    const q = [p(s / 8, i), p((s + 1) / 8, i), p((s + 1) / 8, i + 1), p(s / 8, i + 1)], a = (i + 0.5) / 6 * Math.PI * 2;
    for (const k of [0, 1, 2, 0, 2, 3]) { P.push(...q[k].toArray()); N.push(Math.cos(a), 0, Math.sin(a)); C.push(wood.r, wood.g, wood.b); }
  }
  const top = trunk(1);
  for (let f = 0; f < 17; f++) {
    const a = f * 2.39996, lift = mix(1.15, -0.35, f / 17) + (r() - 0.5) * 0.2, len = 3.6 + r() * 0.8, dir = new THREE.Vector3(Math.cos(a), 0, Math.sin(a)), side = new THREE.Vector3(-dir.z, 0, dir.x);
    const rib = (k) => top.clone().addScaledVector(dir, len * k * Math.cos(lift * 0.7)).add(new THREE.Vector3(0, len * (Math.sin(lift) * k - 0.75 * k * k), 0));
    for (let j = 1; j < 17; j++) for (const s of [-1, 1]) {
      const k = j / 17, base = rib(k), wide = 1.15 * Math.sin(Math.PI * Math.min(1, k * 0.86 + 0.12)), tip = rib(Math.min(1.08, k + 0.13)).addScaledVector(side, s * wide).add(new THREE.Vector3(0, -0.28 * wide, 0)), e = rib(Math.min(1, k + 0.075));
      P.push(...base.toArray(), ...tip.toArray(), ...e.toArray()); c.set('#48602c').lerp(new THREE.Color('#93a052'), mix(0.15, 0.8, k) * (0.6 + 0.5 * r()));
      for (let q = 0; q < 3; q++) { C.push(c.r, c.g, c.b); N.push(dir.x * 0.4, 0.85, dir.z * 0.4); }
    }
  }
  return shape(P, C, N);
}
const spotsFor = (n, { seed, near, far, keep, scale, from = [0, 0] }) => {
  const r = random(seed), out = [];
  for (let tries = 0; out.length < n && tries < n * 40; tries++) {
    const a = r() * Math.PI * 2, d = Math.sqrt(mix(near * near, far * far, r())), x = from[0] + Math.cos(a) * d, z = from[1] + Math.sin(a) * d, y = groundAt(x, z);
    if (y < 1.7 || !keep(x, z)) { r(); continue; }
    out.push([x, y - 0.08, z, mix(scale[0], scale[1], r()), r() * Math.PI * 2]);
  }
  return out;
};
/** Trees or bushes on dry land. kind: 'rimbun' | 'payung' (rain tree) | 'renek' (bush) | 'kelapa'. at: exact [[x, z, scale]] instead of random. */
export function trees(kind, n, { seed = 1, near = 40, far = 130, keep = () => true, scale = [0.8, 1.2], at = null } = {}) {
  const r = random(seed + 50), spots = at ? at.map(([x, z, s = 1]) => [x, groundAt(x, z) - 0.08, z, s, r() * 6.28]) : spotsFor(n, { seed, near, far, keep, scale });
  for (let v = 0; v < 3; v++) { const mine = spots.filter((_, i) => i % 3 === v); if (mine.length) plant(kind === 'kelapa' ? palm(seed + v) : crown(CROWNS[kind], seed + v), mine, { tint: (i) => 0.86 + 0.28 * noise(i * 7.3, v) }); }
}
/** Real grass blades around the story, and forest on the far land. */
export function grass(n = 26000, { seed = 3, near = 0, far = 95, keep = () => true } = {}) {
  const r = random(seed), P = [], C = [], N = [];
  for (let b = 0; b < 6; b++) {
    const a = r() * 6.28, x = (r() - 0.5) * 0.7, z = (r() - 0.5) * 0.7, w = 0.075, h = 0.42 + r() * 0.42, l = 0.25;
    P.push(x - Math.cos(a) * w, 0, z - Math.sin(a) * w, x + Math.cos(a) * w, 0, z + Math.sin(a) * w, x + (r() - 0.5) * l, h, z + (r() - 0.5) * l);
    C.push(0.6, 0.66, 0.55, 0.6, 0.66, 0.55, 1.22, 1.34, 0.95); for (let k = 0; k < 3; k++) N.push(0, 1, 0);
  }
  const tmp = new THREE.Color(), spots = spotsFor(n, { seed, near, far, keep, scale: [0.7, 1.35] });
  spots.forEach((s) => s.push(grassTone(s[0], s[2], new THREE.Color(), tmp).multiplyScalar(0.86 + 0.3 * noise(s[0], s[2]))));
  plant(shape(P, C, N), spots, { shadow: false, fine: true });
}
export function forest(n = 1500, { seed = 21, near = 190, far = 560, keep = () => true } = {}) {
  const r = random(seed), leaf = { ...CROWNS.payung, trunk: 0, leaves: 150, leaf: 2.4, lumps: [[0, 3.4, 0, 4], [3, 2.6, 1, 3], [-3, 2.8, -1, 3.1], [0, 2.6, 3, 3], [0.5, 2.6, -3, 3]] };
  const spots = spotsFor(n, { seed, near, far, keep, scale: [1, 1.9] });
  for (let v = 0; v < 3; v++) plant(crown(leaf, seed + v), spots.filter((_, i) => i % 3 === v), { shadow: false, tint: () => 0.7 + 0.5 * r() });
}
