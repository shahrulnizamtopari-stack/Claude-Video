// DRON 3D engine: a bright toy-like world filmed by one drone that never cuts.
// A story imports from 'dron', builds objects, gives camera shots, and sets every object's state from t (seconds).
// Every frame is a pure function of t: never use Math.random() or Date.now() in a story, use random(seed).
import * as THREE from 'three';
import { Reflector } from './vendor/Reflector.js';
import { drawCaptions, captionKey, loadCaptions } from './captions.js';
export { THREE };

const query = new URLSearchParams(location.search);
export const W = +(query.get('w') || 1080), H = +(query.get('h') || 1920);
const CAPTURE = query.has('capture');

// ---------------------------------------------------------------- maths
export const clamp = (x, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, x));
export const mix = (a, b, k) => a + (b - a) * k;
/** 0 before a, 1 after b, smooth in between. */
export const ramp = (t, a, b) => { const k = clamp((t - a) / (b - a)); return k * k * (3 - 2 * k); };
/** 0 -> 1 with a small overshoot: things that are built. */
export const grow = (t, at, dur = 0.45) => {
  const k = clamp((t - at) / dur);
  return k === 0 ? 0 : 1 - Math.exp(-6 * k) * Math.cos(5.2 * k) * (1 - k);
};
/** 1 -> 0: things that go away. */
export const shrink = (t, at, dur = 0.35) => 1 - ramp(t, at, at + dur);
/** Damped shake after an impact. */
export const shake = (t, at, amp = 1, hz = 7, fade = 4) => t < at ? 0 : amp * Math.exp(-fade * (t - at)) * Math.sin((t - at) * hz * Math.PI * 2);
export function random(seed = 1) {
  let s = (seed * 2654435761) >>> 0 || 1;
  return () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; };
}
const lattice = (x, z) => { const s = Math.sin(x * 127.1 + z * 311.7) * 43758.5453; return s - Math.floor(s); };
function noise(x, z) {
  const xi = Math.floor(x), zi = Math.floor(z);
  const u = ramp(x - xi, 0, 1), v = ramp(z - zi, 0, 1);
  return mix(mix(lattice(xi, zi), lattice(xi + 1, zi), u), mix(lattice(xi, zi + 1), lattice(xi + 1, zi + 1), u), v);
}
const layered = (x, z) => noise(x, z) * 0.55 + noise(x * 2.1 + 7, z * 2.1) * 0.29 + noise(x * 4.3, z * 4.3 + 3) * 0.16;

// ---------------------------------------------------------------- renderer, light, sky
const film = document.getElementById('film');
film.width = W; film.height = H;
export const pen = film.getContext('2d');
const gl = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
gl.setSize(W, H, false);
gl.toneMapping = THREE.NeutralToneMapping;
gl.shadowMap.enabled = true;
gl.shadowMap.type = THREE.PCFSoftShadowMap;

export const scene = new THREE.Scene();
export const camera = new THREE.PerspectiveCamera(50, W / H, 1, 5000);
const MOODS = {
  siang: { top: '#1f6fd8', low: '#bfe3fb', sun: '#fff3dc', power: 2.7, dir: [-0.55, 0.78, 0.5], sky: '#cfe6ff', ground: '#8f9a78', amb: 1.25, fill: 0.55 },
  senja: { top: '#4c5fae', low: '#ffc48f', sun: '#ffc890', power: 2.6, dir: [-0.8, 0.42, 0.45], sky: '#ffd9bd', ground: '#8a7a78', amb: 1.2, fill: 0.7 },
};
const sun = new THREE.DirectionalLight();
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.08;
const ambient = new THREE.HemisphereLight();
// Rides with the camera and gets stronger when the drone looks towards the sun, so the subject never goes dark.
const fill = new THREE.DirectionalLight('#ffffff', 0.5);
scene.add(sun, sun.target, ambient, fill, fill.target);
const skyU = { top: { value: new THREE.Color() }, low: { value: new THREE.Color() }, sunDir: { value: new THREE.Vector3(0, 1, 0) } };
const sky = new THREE.Mesh(new THREE.SphereGeometry(3000, 32, 20), new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, fog: false, uniforms: skyU,
  vertexShader: 'varying vec3 d; void main(){ d = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
  fragmentShader: `uniform vec3 top, low, sunDir; varying vec3 d;
    void main(){ vec3 n = normalize(d); vec3 c = mix(low, top, smoothstep(-.02, .75, n.y));
      c += vec3(1., .93, .8) * pow(max(dot(n, sunDir), 0.), 90.) * .3;
      gl_FragColor = vec4(c, 1.);
      #include <colorspace_fragment>
    }`,
}));
sky.renderOrder = -1;
scene.add(sky);

let mood = MOODS.siang;
function setMood(name, reach) {
  mood = MOODS[name] || MOODS.siang;
  skyU.top.value.set(mood.top); skyU.low.value.set(mood.low);
  scene.fog = new THREE.Fog(mood.low, 380, 1500);
  const dir = new THREE.Vector3(...mood.dir).normalize();
  skyU.sunDir.value.copy(dir);
  sun.color.set(mood.sun); sun.intensity = mood.power;
  sun.position.copy(dir).multiplyScalar(320);
  Object.assign(sun.shadow.camera, { left: -reach, right: reach, top: reach, bottom: -reach, near: 10, far: 700 });
  ambient.color.set(mood.sky); ambient.groundColor.set(mood.ground); ambient.intensity = mood.amb;
}

// ---------------------------------------------------------------- ground
// A ground is a function (x, z) -> height. Water sits at y = 0.
const hill = (x, z, cx, cz, r, h) => h * Math.exp(-((x - cx) ** 2 + (z - cz) ** 2) / (r * r));
const farHills = (x, z, from = 170) => {
  const d = Math.hypot(x, z);
  return ramp(d, from, from + 230) * (14 + 60 * layered(x / 150 + 4, z / 150)) + hill(x, z, 70, -330, 120, 95) + hill(x, z, -230, -260, 90, 60);
};
export const grounds = {
  /** Flat dry land at y = height. */
  darat: ({ height = 3, flat = 120 } = {}) => (x, z) => height + farHills(x, z, flat) + ramp(Math.hypot(x, z), flat * 0.6, flat) * layered(x / 30, z / 30) * 2,
  /** River running along z (left-right banks at |x - centre| = half). */
  sungai: ({ half = 60, centre = 0, height = 3 } = {}) => (x, z) => {
    const off = Math.abs(x - centre - 14 * Math.sin(z / 170)) - half;
    return mix(-9, height + farHills(x, z) * ramp(off, 15, 190), ramp(off, -9, 7));
  },
  /** Flat land for z < shore, open sea in front. */
  pantai: ({ shore = 20, height = 3 } = {}) => (x, z) => mix(height + farHills(x, z) * ramp(shore - z, 15, 190), -9, ramp(z - shore - 6 * Math.sin(x / 60), -6, 8)),
  /** Sea with islands [[x, z, radius, height], ...]. */
  pulau: ({ islands = [[0, 0, 60, 6]] } = {}) => (x, z) => {
    let y = -9;
    for (const [cx, cz, r, h] of islands) {
      const d = Math.hypot(x - cx, z - cz) + (layered(x / 25, z / 25) - 0.5) * r * 0.25;
      y = Math.max(y, mix(h, -9, ramp(d, r * 0.72, r * 1.1)));
    }
    return y;
  },
};
let groundFn = () => 0;
export const groundAt = (x, z) => groundFn(x, z);

function groundMesh(fn) {
  const size = 1500, cells = 300, g = new THREE.PlaneGeometry(size, size, cells, cells).rotateX(-Math.PI / 2);
  const p = g.attributes.position;
  // squeeze the grid so the middle, where the story happens, gets finer triangles
  for (let i = 0; i < p.count; i++) {
    const s = (v) => { const k = v / (size / 2); return Math.sign(k) * (0.3 * Math.abs(k) + 0.7 * Math.abs(k) ** 2.2) * (size / 2); };
    const x = s(p.getX(i)), z = s(p.getZ(i));
    p.setXYZ(i, x, fn(x, z), z);
  }
  g.computeVertexNormals();
  const n = g.attributes.normal, col = new Float32Array(p.count * 3), c = new THREE.Color();
  const grass = new THREE.Color('#6fae3a'), deep = new THREE.Color('#4c8f35'), dry = new THREE.Color('#b9b566'), sand = new THREE.Color('#e6d6a4'), rock = new THREE.Color('#a39a86');
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
    c.copy(grass).lerp(deep, layered(x / 45, z / 45)).lerp(dry, ramp(layered(x / 70 + 9, z / 70), 0.58, 0.8) * 0.7);
    c.lerp(rock, ramp(1 - n.getY(i), 0.28, 0.5) * ramp(y, 12, 30));
    c.lerp(sand, 1 - ramp(y, 0.9, 2.3));
    c.toArray(col, i * 3);
  }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1 });
  // fine mottling, so close-up grass is not one flat green
  mat.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 gp;').replace('#include <begin_vertex>', '#include <begin_vertex>\ngp = position.xz;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
      varying vec2 gp;
      float gh(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
      float gn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(gh(i), gh(i+vec2(1,0)), f.x), mix(gh(i+vec2(0,1)), gh(i+vec2(1,1)), f.x), f.y); }`)
      .replace('#include <color_fragment>', `#include <color_fragment>
      float near = 1. - smoothstep(60., 260., length(vViewPosition));
      diffuseColor.rgb *= 1. + ((gn(gp * .13) - .5) * .34 + (gn(gp * .7) - .5) * .2 + (smoothstep(.72, .9, gn(gp * 1.9)) * .16)) * mix(.35, 1., near);`);
  };
  const m = new THREE.Mesh(g, mat);
  m.receiveShadow = true;
  return m;
}

// ---------------------------------------------------------------- water
const FOAM_MAX = 6;
const waterShader = {
  name: 'DronWater',
  uniforms: {
    color: { value: null }, tDiffuse: { value: null }, textureMatrix: { value: null },
    time: { value: 0 }, sunDir: { value: new THREE.Vector3() }, flow: { value: new THREE.Vector2(0, 1) }, fogTint: { value: new THREE.Color() },
    foam: { value: Array.from({ length: FOAM_MAX }, () => new THREE.Vector4()) },
  },
  vertexShader: `uniform mat4 textureMatrix; varying vec4 uvR; varying vec3 wp;
    void main(){ uvR = textureMatrix * vec4(position, 1.); vec4 w = modelMatrix * vec4(position, 1.); wp = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
  fragmentShader: `uniform sampler2D tDiffuse; uniform float time; uniform vec3 sunDir, fogTint; uniform vec2 flow; uniform vec4 foam[${FOAM_MAX}];
    varying vec4 uvR; varying vec3 wp;
    float h(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
    float n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(h(i), h(i+vec2(1,0)), f.x), mix(h(i+vec2(0,1)), h(i+vec2(1,1)), f.x), f.y); }
    float wave(vec2 p){ return n(p) * .6 + n(p * 2.3 + 11.) * .4; }
    void main(){
      vec2 q = wp.xz - flow * time * 2.2;
      float dist = length(cameraPosition - wp), calm = 1. / (1. + dist * .012);
      vec2 e = vec2(.35, 0.);
      float a = wave(q * .22);
      vec2 slope = vec2(wave((q + e.xy) * .22) - a, wave((q + e.yx) * .22) - a) * 3.2 * calm;
      vec3 N = normalize(vec3(-slope.x, 1., -slope.y)), V = normalize(cameraPosition - wp);
      vec4 r = uvR; r.xy += slope * .35 * r.w;
      vec3 mirror = texture2DProj(tDiffuse, r).rgb;
      float edge = .1 + .75 * pow(1. - max(dot(N, V), 0.), 3.5);
      vec3 body = mix(vec3(.012, .22, .52), vec3(.03, .42, .66), wave(q * .035));
      vec3 c = mix(body, mirror, edge);
      c += vec3(1., .95, .82) * pow(max(dot(reflect(-V, N), sunDir), 0.), 180.) * .8;
      vec2 across = vec2(-flow.y, flow.x), s = vec2(dot(q, across), dot(q, flow) * .22);
      float line = abs(wave(s * .16 + wave(s * .5)) - .5);
      c = mix(c, vec3(.93, .98, 1.), smoothstep(.022, .004, line) * smoothstep(.45, .75, n(s * .09 + 3.)) * .75 * calm);
      for (int i = 0; i < ${FOAM_MAX}; i++) {
        float d = length(wp.xz - foam[i].xy) / max(foam[i].z, .01);
        float f = foam[i].w * smoothstep(1., .25, d + (wave(wp.xz * .5 + time * .6) - .5) * .9);
        c = mix(c, vec3(.96, .99, 1.), clamp(f, 0., 1.) * .92);
      }
      gl_FragColor = vec4(mix(c, fogTint, smoothstep(380., 1500., dist)), 1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
};
let water = null;
/** White foam patch number i (0-5) at x, z. amount 0..1 */
export function foam(i, x, z, radius, amount) { if (water) water.material.uniforms.foam.value[i].set(x, z, radius, amount); }

/** Call once, first. ground: grounds.sungai(...) etc. mood: 'siang' | 'senja'. flow: current direction [x, z]. */
export function world({ ground = grounds.darat(), water: wet = true, mood: m = 'siang', flow = [0, 1], shadowReach = 130 } = {}) {
  setMood(m, shadowReach);
  groundFn = ground;
  scene.add(groundMesh(ground));
  if (!wet) return;
  water = new Reflector(new THREE.PlaneGeometry(5000, 5000), { textureWidth: W >> 1, textureHeight: H >> 1, clipBias: 0.003, shader: waterShader });
  water.rotation.x = -Math.PI / 2;
  const u = water.material.uniforms;
  u.sunDir.value.copy(skyU.sunDir.value); u.fogTint.value.set(mood.low); u.flow.value.set(...flow).normalize();
  scene.add(water);
}

// ---------------------------------------------------------------- building kit
export const paint = (hex, { rough = 0.6, metal = 0.03 } = {}) => new THREE.MeshStandardMaterial({ color: hex, roughness: rough, metalness: metal });
export const COLOR = { putih: '#f1f2f0', kelabu: '#c9ced3', gelap: '#3b4048', kayu: '#96683f', bata: '#b9543f', batu: '#cdc5b4', kaca: '#2c3b4a', merah: '#ff2d1f', oren: '#ff8c1a', kuning: '#ffd21f', biru: '#2f6bff', hijau: '#35c46a' };
const solid = (o) => { o.traverse((c) => { if (c.isMesh) c.castShadow = c.receiveShadow = true; }); return o; };
/** Place an object: y is its base for block/tube (they stand on y). */
export const put = (o, x = 0, y = 0, z = 0, parent = scene) => { o.position.set(x, y, z); parent.add(solid(o)); return o; };
export const block = (w, h, d, mat) => new THREE.Mesh(new THREE.BoxGeometry(w, h, d).translate(0, h / 2, 0), mat);
export const tube = (rBase, rTop, h, mat, sides = 28) => new THREE.Mesh(new THREE.CylinderGeometry(rTop, rBase, h, sides).translate(0, h / 2, 0), mat);
export const group = (...kids) => { const g = new THREE.Group(); kids.forEach((k) => g.add(k)); return g; };
/** Scale safely (never exactly 0). */
export const size = (o, k) => { o.visible = k > 0.002; o.scale.setScalar(Math.max(0.002, k)); };

/** Colour flash: list of [time, colour, hold]. The whole object turns one colour, then goes back. */
export function flash(mat, t, hits) {
  mat.userData.base ??= mat.color.clone();
  let k = 0, c = null;
  for (const [at, hex, hold = 0.45] of hits) {
    const v = ramp(t, at, at + 0.08) * (1 - ramp(t, at + hold, at + hold + 0.25));
    if (v > k) { k = v; c = hex; }
  }
  mat.color.copy(mat.userData.base); mat.emissive.set('#000000');
  if (c) { mat.color.lerp(new THREE.Color(c), k); mat.emissive.set(c).multiplyScalar(0.45 * k); }
}

/** Many thin rods [[from, to, thickness], ...]. rods.set((i, rod) => 0..1) grows each from its first end. */
export function rods(list, mat) {
  const m = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1).translate(0, 0.5, 0), mat, list.length);
  const up = new THREE.Vector3(0, 1, 0), a = new THREE.Vector3(), d = new THREE.Vector3(), q = new THREE.Quaternion(), s = new THREE.Vector3(), M = new THREE.Matrix4();
  m.castShadow = m.receiveShadow = true; m.frustumCulled = false;
  m.set = (fn = () => 1) => {
    list.forEach((rod, i) => {
      const k = fn(i, rod);
      a.set(...rod[0]); d.set(...rod[1]).sub(a);
      const len = d.length(); q.setFromUnitVectors(up, d.normalize());
      const w = k > 0.002 ? rod[2] : 0;
      m.setMatrixAt(i, M.compose(a, q, s.set(w, len * k, w)));
    });
    m.instanceMatrix.needsUpdate = true;
  };
  m.set(); scene.add(m); return m;
}

/** Bend any finely divided mesh. fn(x, y, z, out) sets out from the ORIGINAL vertex position. */
export function bend(mesh, fn) {
  const p = mesh.geometry.attributes.position, o = new THREE.Vector3();
  const rest = (mesh.userData.rest ??= p.array.slice());
  for (let i = 0; i < p.count; i++) { fn(rest[i * 3], rest[i * 3 + 1], rest[i * 3 + 2], o); p.setXYZ(i, o.x, o.y, o.z); }
  p.needsUpdate = true; mesh.geometry.computeVertexNormals(); mesh.frustumCulled = false;
}

// ---------------------------------------------------------------- small props
export function tree(scale = 1, palm = false) {
  const trunk = tube(0.35, 0.22, palm ? 7 : 2.2, paint(COLOR.kayu), 7), leaf = paint(palm ? '#4f9a3a' : '#3f8a35', { rough: 0.9 });
  const g = group(trunk);
  if (palm) for (let i = 0; i < 7; i++) {
    const f = new THREE.Mesh(new THREE.ConeGeometry(0.55, 4.2, 4).scale(1, 1, 0.25).translate(0, 2.1, 0), leaf);
    f.position.y = 7; f.rotation.set(0, (i / 7) * Math.PI * 2, 0); f.rotateX(1.9); g.add(f);
  } else for (const [y, r] of [[2.8, 1.9], [4.3, 1.5], [5.5, 1]]) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(r, 1), leaf); b.position.y = y; g.add(b); }
  g.scale.setScalar(scale); return g;
}
export function house(w = 7, h = 4, d = 6, roofHex = COLOR.bata, wallHex = '#f6ecd9') {
  const roof = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 1, 1, 4, 1).rotateY(Math.PI / 4).translate(0, 0.5, 0), paint(roofHex, { rough: 0.85 }));
  roof.scale.set(w * 0.82, h * 0.6, d * 0.82); roof.position.y = h;
  const door = block(1.2, 2, 0.15, paint(COLOR.kayu)); door.position.z = d / 2;
  return group(block(w, h, d, paint(wallHex)), roof, door);
}
export function car(hex = '#e23b32') {
  const g = group(block(3.4, 0.8, 1.6, paint(hex, { rough: 0.35 })), block(1.8, 0.7, 1.4, paint(COLOR.kaca, { rough: 0.2 })));
  g.children[0].position.y = 0.35; g.children[1].position.y = 1.1;
  for (const x of [-1.05, 1.05]) for (const z of [-0.8, 0.8]) { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.4, 0.25, 12).rotateX(Math.PI / 2), paint('#22252a')); w.position.set(x, 0.4, z); g.add(w); }
  return g;
}
/** Small wooden river boat, bow towards +x. */
export function boat(scale = 1, hullHex = '#7c4a2a') {
  const hull = new THREE.Shape([[-5, 1.6], [-4.4, 0], [3.4, 0], [6, 1.9]].map(([x, y]) => new THREE.Vector2(x, y)));
  const body = new THREE.Mesh(new THREE.ExtrudeGeometry(hull, { depth: 3, bevelEnabled: false }).translate(0, -0.6, -1.5), paint(hullHex));
  const cabin = block(3.6, 1.7, 2.2, paint(COLOR.putih)); cabin.position.set(-1.6, 1, 0);
  const top = block(4.4, 0.3, 2.8, paint(COLOR.bata)); top.position.set(-1.6, 2.7, 0);
  const g = group(body, cabin, top); g.scale.setScalar(scale); return g;
}
/** Place n copies on dry land in a ring, skipping spots where keep(x, z) is false. */
export function scatter(n, make, { seed = 1, near = 40, far = 130, keep = () => true } = {}) {
  const r = random(seed); let done = 0;
  for (let tries = 0; done < n && tries < n * 30; tries++) {
    const a = r() * Math.PI * 2, d = mix(near, far, Math.sqrt(r())), x = Math.cos(a) * d, z = Math.sin(a) * d, y = groundAt(x, z);
    if (y < 1.6 || y > 25 || !keep(x, z)) continue;
    const o = put(make(r), x, y - 0.1, z); o.rotation.y = r() * Math.PI * 2; done++;
  }
}

// ---------------------------------------------------------------- effects
/** Burst of droplets / dust. bursts: [{ t, x, z, y, n, spread, up }] */
export function burst(bursts, { hex = '#ffffff', dot = 0.45, seed = 5 } = {}) {
  const r = random(seed), parts = [];
  for (const b of bursts) for (let i = 0; i < (b.n ?? 200); i++) {
    const a = r() * Math.PI * 2, v = (b.spread ?? 6) * (0.3 + r());
    parts.push({ b, x: b.x + (r() - 0.5) * 3, z: b.z + (r() - 0.5) * 3, vx: Math.cos(a) * v, vz: Math.sin(a) * v, vy: (b.up ?? 14) * (0.4 + r() * 0.8), s: dot * (0.5 + r()) });
  }
  const m = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 0), paint(hex, { rough: 0.8 }), parts.length), M = new THREE.Matrix4();
  m.frustumCulled = false; scene.add(m);
  m.set = (t) => {
    parts.forEach((p, i) => {
      const k = t - p.b.t, y = (p.b.y ?? 0) + p.vy * k - 11 * k * k, s = k > 0 && y > (p.b.y ?? 0) - 0.5 ? p.s : 0;
      m.setMatrixAt(i, M.makeScale(s, s, s).setPosition(p.x + p.vx * k, y, p.z + p.vz * k));
    });
    m.instanceMatrix.needsUpdate = true;
  };
  m.set(-1); return m;
}
/** Wind or current lines. set(t, amount, path) with path(u 0..1, line, out): line = {a, b, c} random 0..1 values. */
export function streaks(n = 40, { hex = '#ffffff', width = 0.12, length = 0.16, seed = 9 } = {}) {
  const r = random(seed), SEG = 14, A = new THREE.Vector3(), B = new THREE.Vector3();
  const lines = Array.from({ length: n }, () => ({ a: r(), b: r(), c: r(), speed: 0.25 + r() * 0.15, shift: r() }));
  const g = new THREE.BufferGeometry(), pos = new Float32Array(n * SEG * 18);
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const mat = new THREE.MeshBasicMaterial({ color: hex, transparent: true, side: THREE.DoubleSide, depthWrite: false });
  const m = new THREE.Mesh(g, mat); m.frustumCulled = false; scene.add(m);
  m.set = (t, amount, path) => {
    m.visible = amount > 0.01; if (!m.visible) return;
    mat.opacity = 0.75 * amount; let o = 0;
    for (const l of lines) {
      const head = ((t * l.speed + l.shift) % 1) * (1 + length);
      for (let s = 0; s < SEG; s++) {
        const u0 = clamp(head - length * (s / SEG)), u1 = clamp(head - length * ((s + 1) / SEG));
        path(u0, l, A); path(u1, l, B);
        const w0 = width * Math.sin(Math.PI * s / SEG), w1 = width * Math.sin(Math.PI * (s + 1) / SEG);
        for (const [p, w] of [[A, w0], [A, -w0], [B, w1], [B, w1], [A, -w0], [B, -w1]]) { pos[o++] = p.x; pos[o++] = p.y + w; pos[o++] = p.z; }
      }
    }
    g.attributes.position.needsUpdate = true;
  };
  return m;
}

// ---------------------------------------------------------------- drone camera
// A shot says WHAT to see, not where to stand: { t, see: [[x,y,z], ...], turn, tilt, fill }.
//   see   points that must be inside the frame (box(...) gives the corners of a box)
//   turn  degrees around the subject (0 = from +z, 90 = from +x)     tilt  degrees above the horizon
//   fill  how much of the free width/height the subject takes (0.9 = tight)
// The distance is worked out from `see`, so nothing is cut off, and turn / tilt / distance are blended (a real orbit).
const FREE = { width: 0.92, top: 0.10, bottom: 0.64 };      // subject band; the caption sits under it
const BAND_MID = (FREE.top + FREE.bottom) / 2;
camera.setViewOffset(W, H, 0, H * (0.5 - BAND_MID), W, H);
export const box3 = (x0, x1, y0, y1, z0, z1) => [x0, x1].flatMap((x) => [y0, y1].flatMap((y) => [z0, z1].map((z) => [x, y, z])));
let shots = [];
function aim(turn, tilt) {
  const a = turn * Math.PI / 180, b = tilt * Math.PI / 180;
  const back = new THREE.Vector3(Math.sin(a) * Math.cos(b), Math.sin(b), Math.cos(a) * Math.cos(b));
  const right = new THREE.Vector3(Math.cos(a), 0, -Math.sin(a));
  return { back, right, up: back.clone().cross(right) };
}
function solve({ t, see, turn = 30, tilt = 15, fill: tight = 0.9 }) {
  const { back, right, up } = aim(turn, tilt), pts = see.map((p) => new THREE.Vector3(...p));
  const tanV = Math.tan(camera.fov * Math.PI / 360), ky = tanV * (FREE.bottom - FREE.top) * tight, kx = tanV * (W / H) * FREE.width * tight;
  const mid = pts.reduce((s, p) => s.add(p), new THREE.Vector3()).divideScalar(pts.length);
  let dist = 10;
  for (let pass = 0; pass < 12; pass++) {
    const rel = pts.map((p) => { const d = p.clone().sub(mid); return [d.dot(right), d.dot(up), d.dot(back)]; });
    dist = Math.max(...rel.map(([x, y, z]) => z + Math.max(Math.abs(x) / kx, Math.abs(y) / ky)), 8);
    const sx = rel.map(([x, , z]) => x / (dist - z)), sy = rel.map(([, y, z]) => y / (dist - z));
    mid.addScaledVector(right, (Math.max(...sx) + Math.min(...sx)) / 2 * dist * 0.8).addScaledVector(up, (Math.max(...sy) + Math.min(...sy)) / 2 * dist * 0.8);
  }
  return { t, see, v: [turn, tilt, Math.log(dist), mid.x, mid.y, mid.z] };
}
/** The whole film's camera, in time order. First and last shots alike make the film loop. */
export function drone(list) {
  shots = list.map(solve);
  // monotone slopes: the drone never swings past a shot and comes back
  shots.forEach((s, i) => {
    s.m = s.v.map((_, c) => {
      if (i === 0 || i === shots.length - 1) return 0;
      const a = shots[i - 1], b = shots[i + 1], d0 = (s.v[c] - a.v[c]) / (s.t - a.t), d1 = (b.v[c] - s.v[c]) / (b.t - s.t);
      return d0 * d1 <= 0 ? 0 : 2 * d0 * d1 / (d0 + d1);
    });
  });
}
function fly(t) {
  let i = 0; while (i < shots.length - 2 && t >= shots[i + 1].t) i++;
  const a = shots[i], b = shots[i + 1] ?? a, h = b.t - a.t || 1, k = clamp((t - a.t) / h), k2 = k * k, k3 = k2 * k;
  const v = a.v.map((p, c) => (2 * k3 - 3 * k2 + 1) * p + (k3 - 2 * k2 + k) * h * a.m[c] + (3 * k2 - 2 * k3) * b.v[c] + (k3 - k2) * h * b.m[c]);
  const { back } = aim(v[0], v[1]), mid = new THREE.Vector3(v[3], v[4], v[5]);
  camera.position.copy(mid).addScaledVector(back, Math.exp(v[2]));
  const floor = groundAt(camera.position.x, camera.position.z) + 2;
  if (camera.position.y < floor) camera.position.y = floor;
  camera.lookAt(mid); camera.updateMatrixWorld();
  sky.position.copy(camera.position);
  fill.position.copy(camera.position).setY(camera.position.y + 30); fill.target.position.copy(mid);
  const against = -back.clone().setY(0).normalize().dot(skyU.sunDir.value.clone().setY(0).normalize());
  fill.intensity = mood.fill + 1.5 * ramp(against, -0.2, 0.9);
}

// ---------------------------------------------------------------- 2D overlay
const onScreen = (p) => { const v = new THREE.Vector3(...p).project(camera); return [(v.x + 1) / 2 * W, (1 - v.y) / 2 * H]; };
/** Red arrow moving along from -> to (3D points) between t0 and t1. */
export function arrow(t, from, to, t0, t1, hex = COLOR.merah) {
  if (t < t0 || t > t1) return;
  const a = onScreen(from), b = onScreen(to), k = ramp(t, t0, t0 + (t1 - t0) * 0.7), u = W / 1080;
  pen.save();
  pen.globalAlpha = ramp(t, t0, t0 + 0.15) * (1 - ramp(t, t1 - 0.25, t1));
  pen.translate(mix(a[0], b[0], k), mix(a[1], b[1], k)); pen.rotate(Math.atan2(b[1] - a[1], b[0] - a[0])); pen.scale(u * 1.7, u * 1.7);
  pen.beginPath(); [[0, 0], [-34, -30], [-34, -12], [-96, -12], [-96, 12], [-34, 12], [-34, 30]].forEach(([x, y], i) => pen[i ? 'lineTo' : 'moveTo'](x, y)); pen.closePath();
  pen.shadowColor = 'rgba(0,0,0,.3)'; pen.shadowBlur = 14 * u; pen.lineJoin = 'round';
  pen.strokeStyle = '#fff'; pen.lineWidth = 9; pen.stroke(); pen.shadowBlur = 0; pen.fillStyle = hex; pen.fill();
  pen.restore();
}
/** Short white blink, for a rewind or an impact. */
export function blink(t, at, dur = 0.35, peak = 0.65) {
  const k = (t - at) / dur; if (k <= 0 || k >= 1) return;
  pen.fillStyle = `rgba(255,255,255,${peak * (1 - Math.abs(2 * k - 1))})`; pen.fillRect(0, 0, W, H);
}

// ---------------------------------------------------------------- film
/** Beat times straight from the voice: const say = await voice(); say('condong', 2) = when that word is spoken the 2nd time. */
export async function voice() {
  const words = (await loadCaptions()).flatMap((c) => c.words);
  return (word, nth = 1) => {
    const hit = words.filter((w) => w.say.includes(word.toLowerCase()))[nth - 1];
    if (!hit) throw new Error(`"${word}" (number ${nth}) is not in captions.json`);
    return hit.start;
  };
}
/** film3d({ duration, update(t), overlay(t), sfx: [...] }) starts everything. Must be the last call in story.js. */
export async function film3d({ duration, update, overlay = () => {}, sfx = [] }) {
  await document.fonts.load('700 60px Inter');
  const caps = await loadCaptions();
  const paintFrame = (t, layer = 'full') => {
    if (layer === 'captions') { pen.clearRect(0, 0, W, H); drawCaptions(pen, caps, t, W); return; }
    update(t); fly(t);
    if (water) water.material.uniforms.time.value = t;
    gl.render(scene, camera);
    pen.drawImage(gl.domElement, 0, 0); overlay(t);
    if (layer === 'full') drawCaptions(pen, caps, t, W);
  };
  const problems = () => {
    const out = [];
    for (const s of shots) {
      update(s.t); fly(s.t);
      const cut = s.see.filter((p) => { const [x, y] = onScreen(p); return x < 0 || x > W || y < 0 || y > H; });
      if (cut.length) out.push(`${s.t}s: ${cut.length} of ${s.see.length} subject points are outside the frame`);
    }
    for (let t = 0; t <= duration; t += 0.25) {
      update(t); scene.updateMatrixWorld(); fly(t); const p = camera.position;
      if (p.y < groundAt(p.x, p.z) + 2.05) out.push(`${t}s: the ground is pushing the camera up`);
      const ray = new THREE.Raycaster(p, camera.getWorldDirection(new THREE.Vector3()), 0, 4);
      if (ray.intersectObjects(scene.children.filter((o) => o !== sky && o !== water), true).length) out.push(`${t}s: something is right in front of the camera`);
    }
    if (shots[0]?.t !== 0 || shots.at(-1)?.t !== duration) out.push(`shots must start at 0 and end at ${duration}`);
    if (caps.length && caps.at(-1).out > duration + 0.05) out.push(`captions run to ${caps.at(-1).out}s, past the end`);
    return out;
  };
  window.DRON = { duration, sfx, problems, captionKey: (t) => captionKey(caps, t), captionCount: caps.length,
      frame: (t, layer) => { paintFrame(t, layer); return film.toDataURL(layer === 'captions' ? 'image/png' : 'image/jpeg', 0.95); } };
  if (CAPTURE) return;
  paintFrame(0);
  const voice = new Audio('/assets/voiceover.mp3'); let from = null;
  film.onclick = () => { from = performance.now(); voice.currentTime = 0; voice.play().catch(() => {}); };
  const tick = () => { if (from !== null) paintFrame(Math.min(duration, voice.paused ? (performance.now() - from) / 1000 : voice.currentTime)); requestAnimationFrame(tick); };
  tick();
}
