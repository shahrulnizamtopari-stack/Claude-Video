// Building kit: detailed parts, merged into few meshes so a whole street stays cheap to draw.
import * as THREE from 'three';
import { surface, scene, pit, W } from './look.js';
import { random, mix, ramp } from './maths.js';
import { groundAt } from './land.js';

// Natural paint colours. RED and ORANGE are only for flashes.
export const COLOR = {
  kapur: '#e9e0cc', krim: '#e3cfa4', putih: '#ece9e1', kelabu: '#b3b1a9', gelap: '#33363a', kayu: '#6b4a30', kayuTua: '#46301f', genting: '#a3523a', gentingTua: '#7d4231',
  batu: '#b9ab93', granit: '#8d8a84', kaca: '#1d2a33', besi: '#5a6064', tembaga: '#b98a4a', daun: '#4d6a4f', biruTua: '#3f5f73', kunyit: '#cf9f4d', bata: '#9a4f3b',
  tanah: '#7a5a3e', merah: '#ff2d1f', oren: '#ff8c1a', air: '#2f7f9c',
};
export const paint = (hex, o) => surface(hex, o);
const solid = (o) => { o.traverse((c) => { if (c.isMesh && !c.userData.ghost) c.castShadow = c.receiveShadow = true; }); return o; };
export const put = (o, x = 0, y = 0, z = 0, parent = scene) => { o.position.set(x, y, z); parent.add(solid(o)); return o; };
export const block = (w, h, d, mat) => new THREE.Mesh(boxG(w, h, d), mat);
export const tube = (rBase, rTop, h, mat, sides = 40) => new THREE.Mesh(tubeG(rBase, rTop, h, sides), mat);
export const group = (...kids) => { const g = new THREE.Group(); kids.forEach((k) => g.add(k)); return g; };
/** Scale safely (never exactly 0). */
export const size = (o, k) => { o.visible = k > 0.002; o.scale.setScalar(Math.max(0.002, k)); };

// geometry makers: everything stands on y = 0
export const boxG = (w, h, d) => new THREE.BoxGeometry(w, h, d).translate(0, h / 2, 0);
export const tubeG = (rBase, rTop, h, sides = 24) => new THREE.CylinderGeometry(rTop, rBase, h, sides).translate(0, h / 2, 0);
/** Straight-sided prism (flat shaded), a flat face towards +z. */
export const prismG = (rBase, rTop, h, sides = 8) => { const g = tubeG(rBase, rTop, h, sides).rotateY(Math.PI / sides).toNonIndexed(); g.computeVertexNormals(); return g; };
const archShape = (w, h) => { const s = new THREE.Shape(), r = w / 2; s.moveTo(-r, 0); s.lineTo(r, 0); s.lineTo(r, h - r); s.absarc(0, h - r, r, 0, Math.PI); s.lineTo(-r, 0); return s; };
export const archG = (w, h, d) => new THREE.ExtrudeGeometry(archShape(w, h), { depth: d, bevelEnabled: false, curveSegments: 10 });
export const archFrameG = (w, h, d, edge) => { const s = archShape(w + edge * 2, h + edge); s.holes.push(new THREE.Path(archShape(w, h).getPoints(10))); return new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: false, curveSegments: 10 }); };
const ONE = new THREE.Vector3(1, 1, 1);
export const move = (x = 0, y = 0, z = 0, ry = 0, rx = 0, rz = 0) => new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz, 'YXZ')), ONE);

/** Collect many small pieces and merge them, one mesh per material. */
export class Parts {
  constructor() { this.bins = new Map(); this.base = new THREE.Matrix4(); }
  /** Everything added inside fn is placed by matrix m. */
  at(m, fn) { const old = this.base; this.base = old.clone().multiply(m); fn(this); this.base = old; return this; }
  add(geo, mat, m) {
    const g = geo.index ? geo.toNonIndexed() : geo.clone();
    g.applyMatrix4(m ? this.base.clone().multiply(m) : this.base);
    if (!this.bins.has(mat)) this.bins.set(mat, []); this.bins.get(mat).push(g); return this;
  }
  rod(a, b, w, mat) {
    const A = new THREE.Vector3(...a), d = new THREE.Vector3(...b).sub(A), len = d.length();
    return this.add(boxG(w, len, w), mat, new THREE.Matrix4().compose(A, new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()), ONE));
  }
  build() {
    const out = new THREE.Group();
    for (const [mat, list] of this.bins) {
      const total = list.reduce((n, g) => n + g.attributes.position.count, 0), pos = new Float32Array(total * 3), nor = new Float32Array(total * 3); let o = 0;
      for (const g of list) { pos.set(g.attributes.position.array, o); nor.set(g.attributes.normal.array, o); o += g.attributes.position.array.length; }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
      out.add(new THREE.Mesh(g, mat));
    }
    return solid(out);
  }
}

/** Curved many-sided roof with tile ribs and lifted corners, from radius rIn (top) out to rOut, falling by drop. */
export function curvedRoof(parts, { rIn, rOut, drop, lift = 0.35, y = 0, sides = 8, tile, under, ribs = 9, curve = 2 }) {
  const step = Math.PI * 2 / sides, inner = Math.cos(step / 2);
  const point = (s, a, off = 0) => {
    const phi = ((a + step / 2) % step + step) % step - step / 2, corner = (Math.abs(phi) / (step / 2)) ** 3, r = mix(rIn, rOut, s) * inner / Math.cos(phi);
    return new THREE.Vector3(Math.sin(a) * r, y - drop * (1 - (1 - s) ** curve) + lift * s ** 3 * corner + off, Math.cos(a) * r);
  };
  const S = 7, A = sides * 8, top = [], low = [];
  for (let i = 0; i < S; i++) for (let j = 0; j < A; j++) {
    const a0 = j / A * Math.PI * 2, a1 = (j + 1) / A * Math.PI * 2, s0 = i / S, s1 = (i + 1) / S;
    const q = (o) => [point(s0, a0, o), point(s1, a0, o), point(s1, a1, o), point(s0, a1, o)];
    const t = q(0), u = q(-0.16); for (const k of [0, 1, 2, 0, 2, 3]) top.push(...t[k].toArray()); for (const k of [2, 1, 0, 3, 2, 0]) low.push(...u[k].toArray());
    if (i === S - 1) for (const p of [t[1], u[1], u[2], t[1], u[2], t[2]]) low.push(...p.toArray());
  }
  const mesh = (arr) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(arr, 3)); g.computeVertexNormals(); return g; };
  parts.add(mesh(top), tile); parts.add(mesh(low), under);
  for (let k = 0; k < sides * ribs; k++) {
    const a = (k + 0.5) / (sides * ribs) * Math.PI * 2 + step / 2;
    for (let i = 0; i < 4; i++) parts.rod(point(i / 4, a, 0.02).toArray(), point((i + 1) / 4, a, 0.02).toArray(), 0.13, tile);
  }
  for (let k = 0; k < sides; k++) { const a = (k + 0.5) * step; for (let i = 0; i < 5; i++) parts.rod(point(i / 5, a, 0.06).toArray(), point((i + 1) / 5, a, 0.06).toArray(), 0.26, tile); }
}
/** Arched window with frame, glass, sill and open louvred shutters, in the wall plane z = 0 facing +z. */
export function archWindow(parts, { w = 1, h = 1.7, frame, glass, shutter }) {
  parts.add(archG(w, h, 0.04), glass, move(0, 0, 0.02)).add(archFrameG(w, h, 0.16, 0.13), frame).add(boxG(w + 0.5, 0.12, 0.34), frame, move(0, -0.12, 0.1)).add(boxG(0.06, h - w * 0.2, 0.06), frame, move(0, 0, 0.07)).add(boxG(w, 0.06, 0.06), frame, move(0, h - w / 2, 0.07));
  if (shutter) for (const s of [-1, 1]) parts.at(move(s * (w / 2 + 0.1), 0.02, 0.13, s * -0.45), (p) => {
    const sw = w * 0.46, x = s * sw / 2; p.add(boxG(sw, h - w / 2, 0.05), shutter, move(x, 0, 0));
    for (let k = 0; k < 7; k++) p.add(boxG(sw * 0.8, 0.05, 0.05), shutter, move(x, 0.12 + k * (h - w / 2 - 0.2) / 6.5, 0.035, 0, 0.5));
  });
}

/** Many thin rods [[from, to, thickness], ...]. rods.set((i, rod) => 0..1) grows each from its first end. */
export function rods(list, mat) {
  const m = new THREE.InstancedMesh(boxG(1, 1, 1), mat, list.length), up = new THREE.Vector3(0, 1, 0), a = new THREE.Vector3(), d = new THREE.Vector3(), q = new THREE.Quaternion(), s = new THREE.Vector3(), M = new THREE.Matrix4();
  m.castShadow = m.receiveShadow = true; m.frustumCulled = false;
  m.set = (fn = () => 1) => {
    list.forEach((rod, i) => {
      const k = fn(i, rod); a.set(...rod[0]); d.set(...rod[1]).sub(a);
      const len = d.length(), w = k > 0.002 ? rod[2] : 0; q.setFromUnitVectors(up, d.normalize());
      m.setMatrixAt(i, M.compose(a, q, s.set(w, len * k, w)));
    });
    m.instanceMatrix.needsUpdate = true;
  };
  m.set(); scene.add(m); return m;
}
/** Bend any finely divided mesh. fn(x, y, z, out) sets out from the ORIGINAL vertex position. */
export function bend(mesh, fn) {
  const p = mesh.geometry.attributes.position, o = new THREE.Vector3(), rest = (mesh.userData.rest ??= p.array.slice());
  for (let i = 0; i < p.count; i++) { fn(rest[i * 3], rest[i * 3 + 1], rest[i * 3 + 2], o); p.setXYZ(i, o.x, o.y, o.z); }
  p.needsUpdate = true; mesh.geometry.computeVertexNormals(); mesh.frustumCulled = false;
}
/** Colour flash: list of [time, colour, hold]. The object glows in one colour, then goes back. */
export function flash(mat, t, hits) {
  mat.userData.base ??= mat.color.clone(); mat.userData.glow ??= mat.emissive.clone(); let k = 0, c = null;
  for (const [at, hex, hold = 0.6] of hits) { const v = ramp(t, at, at + 0.12) * (1 - ramp(t, at + hold, at + hold + 0.4)); if (v > k) { k = v; c = hex; } }
  mat.color.copy(mat.userData.base); mat.emissive.copy(mat.userData.glow);
  if (c) { const hot = new THREE.Color(c); mat.color.lerp(hot, k * 0.9); mat.emissive.lerp(hot.multiplyScalar(0.5), k); }
}

// ---------------------------------------------------------------- town
const M = {}; // shared materials
const mat = (name, make) => (M[name] ??= make());
const timber = () => mat('timber', () => paint(COLOR.kayu, { skin: 'kayu', rough: 0.7 })), tiles = () => mat('tiles', () => paint(COLOR.genting, { skin: 'genting', rough: 0.85 })), oldTiles = () => mat('oldTiles', () => paint(COLOR.gentingTua, { skin: 'genting', rough: 0.9 }));
const glass = () => mat('glass', () => paint(COLOR.kaca, { rough: 0.12, metal: 0.3 })), trim = () => mat('trim', () => paint(COLOR.putih, { skin: 'plaster', rough: 0.85 })), iron = () => mat('iron', () => paint(COLOR.gelap, { skin: 'logam', rough: 0.45, metal: 0.6 }));
/** A row of old two-storey shophouses facing +z, n units of 5.2 wide, centred on x = 0. */
export function kedai(n = 5, { seed = 1 } = {}) {
  const r = random(seed), p = new Parts(), U = 5.2, D = 11, walls = [COLOR.krim, '#cfd3c0', '#d9b79a', COLOR.kapur, '#a9bcbc', '#d8c8a6', '#c7a48c'], woods = [COLOR.daun, COLOR.biruTua, COLOR.kayu, '#7b3f34'];
  for (let i = 0; i < n; i++) {
    const x = (i - (n - 1) / 2) * U, tall = 6.9 + Math.floor(r() * 3) * 0.35, wi = Math.floor(r() * walls.length), wo = Math.floor(r() * woods.length);
    const wall = mat('wall' + wi, () => paint(walls[wi], { skin: 'plaster', rough: 0.92 })), wood = mat('wood' + wo, () => paint(woods[wo], { skin: 'kayu', rough: 0.7 }));
    p.at(move(x, 0, 0), () => {
      p.add(boxG(U - 0.04, tall, D - 2.4), wall, move(0, 0, -1.2)).add(boxG(U - 0.04, tall - 3.3, 2.4), wall, move(0, 3.3, D / 2 - 1.2));      // body, upper floor over the five-foot way
      for (const s of [-1, 1]) p.add(boxG(0.42, 3.3, 0.42), wall, move(s * (U / 2 - 0.23), 0, D / 2 - 0.21)).add(boxG(0.56, 0.2, 0.56), trim(), move(s * (U / 2 - 0.28), 3, D / 2 - 0.25)).add(boxG(0.3, tall - 3.3, 0.14), trim(), move(s * (U / 2 - 0.17), 3.3, D / 2 + 0.03));
      p.add(boxG(U - 1.1, 2.7, 0.1), wood, move(0, 0.1, D / 2 - 2.36)).add(boxG(U, 0.16, 2.6), trim(), move(0, 0, D / 2 - 1.2));
      for (let k = 0; k < 6; k++) p.add(boxG(0.05, 2.6, 0.06), iron(), move(-1.7 + k * 0.68, 0.12, D / 2 - 2.29));
      p.add(boxG(U - 0.5, 0.62, 0.12), wood, move(0, 3.34, D / 2 + 0.06)).add(boxG(U, 0.16, 0.34), trim(), move(0, 4.05, D / 2 + 0.1)).add(boxG(U, 0.22, 0.46), trim(), move(0, tall - 0.22, D / 2 + 0.12));
      for (const k of [-1, 0, 1]) p.at(move(k * 1.5, 4.45, D / 2 + 0.01), () => archWindow(p, { w: 0.74, h: 1.65, frame: trim(), glass: glass(), shutter: wood }));
      // pitched roof, ridge along x
      const rise = 2.5, run = D / 2 + 0.7, tilt = Math.atan2(rise, run), len = Math.hypot(rise, run), roof = r() > 0.5 ? tiles() : oldTiles();
      for (const s of [-1, 1]) p.at(move(0, tall + rise, 0, s > 0 ? 0 : Math.PI, tilt), () => { p.add(boxG(U - 0.02, 0.14, len), roof, move(0, -0.14, len / 2)); for (let k = 0; k < 13; k++) p.add(boxG(0.15, 0.1, len), roof, move(-U / 2 + 0.2 + k * 0.4, 0, len / 2)); });
      p.add(boxG(U, 0.22, 0.4), roof, move(0, tall + rise - 0.05, 0));
      for (const s of [-1, 1]) { const g = new THREE.Shape([[-D / 2, 0], [D / 2, 0], [0, rise]].map(([a, b]) => new THREE.Vector2(a, b))); p.add(new THREE.ExtrudeGeometry(g, { depth: 0.2, bevelEnabled: false }), wall, move(s * (U / 2 - 0.12) - 0.1, tall - 0.1, 0, Math.PI / 2)); }
    });
  }
  return p.build();
}
/** Wooden village house on posts, front towards +z. */
export function rumah({ seed = 1 } = {}) {
  const r = random(seed), p = new Parts(), w = 7 + r() * 2, d = 6, wall = r() > 0.5 ? timber() : mat('limewash', () => paint(COLOR.kapur, { skin: 'kayu', rough: 0.9 })), roof = r() > 0.4 ? oldTiles() : mat('zinc', () => paint('#8b9294', { skin: 'logam', rough: 0.55, metal: 0.4 }));
  for (const x of [-1, 0, 1]) for (const z of [-1, 1]) p.add(boxG(0.28, 1.5, 0.28), timber(), move(x * (w / 2 - 0.3), 0, z * (d / 2 - 0.3)));
  p.add(boxG(w, 0.18, d + 1.4), timber(), move(0, 1.4, 0.7)).add(boxG(w, 2.7, d - 0.4), wall, move(0, 1.55, 0));
  for (const x of [-1, 1]) p.at(move(x * w * 0.29, 2.3, d / 2 - 0.19), () => archWindow(p, { w: 0.9, h: 1.35, frame: trim(), glass: glass(), shutter: timber() }));
  p.add(boxG(1, 2.1, 0.1), timber(), move(0, 1.58, d / 2 - 0.16)); for (let k = 0; k < 5; k++) p.add(boxG(1.6, 0.12, 0.34), timber(), move(0, k * 0.3, d / 2 + 3 - k * 0.32));
  const rise = 2.6, run = d / 2 + 1.5, tilt = Math.atan2(rise, run), len = Math.hypot(rise, run);
  for (const s of [0, Math.PI]) p.at(move(0, 4.2 + rise, 0, s, tilt), () => { p.add(boxG(w + 1.4, 0.12, len), roof, move(0, 0, len / 2)); for (let k = 0; k * 0.42 < w + 1.2; k++) p.add(boxG(0.1, 0.08, len), roof, move(-w / 2 - 0.6 + k * 0.42, 0.12, len / 2)); });
  for (const s of [-1, 1]) { const g = new THREE.Shape([[-d / 2, 0], [d / 2, 0], [0, rise * 0.83]].map(([a, b]) => new THREE.Vector2(a, b))); p.add(new THREE.ExtrudeGeometry(g, { depth: 0.15, bevelEnabled: false }), wall, move(s * (w / 2 - 0.1), 4.2, 0, Math.PI / 2)); }
  return p.build();
}
const sideShape = (pts) => new THREE.Shape().setFromPoints(new THREE.SplineCurve(pts.map(([x, y]) => new THREE.Vector2(x, y))).getPoints(40));
/** Small rounded car, nose towards +x. */
export function car(hex = '#b9422f') {
  const body = paint(hex, { rough: 0.28, metal: 0.25 }), p = new Parts(), soft = (shape, w) => new THREE.ExtrudeGeometry(shape, { depth: w - 0.24, bevelEnabled: true, bevelSize: 0.12, bevelThickness: 0.12, bevelSegments: 3 }).translate(0, 0, -(w - 0.24) / 2);
  const low = new THREE.Shape([[-2, 0.35], [2, 0.35], [2.05, 0.75], [1.9, 0.95], [0.95, 1.08], [-1.95, 1.1], [-2.05, 0.8]].map(([x, y]) => new THREE.Vector2(x, y))), cab = new THREE.Shape([[-1.6, 1.08], [0.9, 1.08], [0.3, 1.62], [-1.15, 1.64]].map(([x, y]) => new THREE.Vector2(x, y)));
  p.add(soft(low, 1.75), body).add(soft(cab, 1.45), glass()).add(boxG(1.35, 0.07, 1.36), body, move(-0.42, 1.72, 0));
  for (const x of [-1.25, 1.25]) for (const z of [-0.82, 0.82]) p.add(new THREE.CylinderGeometry(0.38, 0.38, 0.24, 20).rotateX(Math.PI / 2), iron(), move(x, 0.38, z)).add(new THREE.CylinderGeometry(0.2, 0.2, 0.26, 12).rotateX(Math.PI / 2), trim(), move(x, 0.38, z));
  return p.build();
}
/** Wooden river boat, bow towards +x. */
export function boat(scale = 1, hex = COLOR.biruTua) {
  const p = new Parts(), hull = paint(hex, { skin: 'kayu', rough: 0.6 }), N = 14, pts = [];
  const rim = (k, s, y) => { const x = mix(-6, 7, k), wide = 1.7 * Math.sin(Math.PI * Math.min(1, 0.22 + k * 0.78)) ** 0.7 * (1 - k ** 6), sheer = 1.1 + 1.3 * k ** 3 + 0.4 * (1 - k) ** 4; return [x, y ? sheer : -0.5 + 0.7 * k ** 4, s * wide * (y ? 1 : 0.6)]; };
  for (let i = 0; i < N; i++) for (const s of [-1, 1]) { const a = rim(i / N, s, 0), b = rim((i + 1) / N, s, 0), c = rim((i + 1) / N, s, 1), d = rim(i / N, s, 1); pts.push(...(s > 0 ? [a, b, c, a, c, d] : [c, b, a, d, c, a]).flat()); }
  for (const [a, b, c] of [[rim(0, -1, 0), rim(0, 1, 0), rim(0, 1, 1)], [rim(0, -1, 0), rim(0, 1, 1), rim(0, -1, 1)]]) pts.push(...a, ...b, ...c);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3)); g.computeVertexNormals(); hull.side = THREE.DoubleSide;
  p.add(g, hull); for (let i = 0; i < N; i++) for (const s of [-1, 1]) p.rod(rim(i / N, s, 1), rim((i + 1) / N, s, 1), 0.16, trim());
  p.add(boxG(9, 0.1, 2.5), timber(), move(-0.6, 0.75, 0)).add(boxG(3.4, 1.7, 2), trim(), move(-3, 0.8, 0)).add(boxG(4.6, 0.16, 2.8), oldTiles(), move(-2.8, 2.7, 0));
  for (const x of [-1.6, -2.7, -3.8]) for (const s of [-1, 1]) p.add(boxG(0.7, 0.7, 0.06), glass(), move(x, 1.45, s * 1.01));
  for (let k = 0; k < 4; k++) p.add(boxG(0.9, 0.7, 0.9), timber(), move(0.4 + (k % 2) * 1.1, 0.85, k < 2 ? -0.55 : 0.55));
  const b = p.build(); b.scale.setScalar(scale); return b;
}
/** Street lamp. */
export function lampu(h = 4.6) {
  const p = new Parts(), glow = mat('glow', () => paint('#fff1d0', { rough: 0.4, emissive: '#ffdf9e', emissiveIntensity: 0.5 }));
  p.add(tubeG(0.22, 0.14, 0.7, 10), iron()).add(tubeG(0.08, 0.055, h, 8), iron()).add(new THREE.SphereGeometry(0.27, 16, 12).translate(0, h + 0.2, 0), glow).add(tubeG(0.16, 0.05, 0.2, 8), iron(), move(0, h + 0.42, 0));
  return p.build();
}
/** Standing person, 1.7 tall: gives a sense of size. */
export function orang(seed = 1) {
  const r = random(seed * 13 + 3), tops = ['#8f4a3a', '#e6ddc8', '#3f5f73', '#c79a4a', '#5d6b52', '#6d5a76'], p = new Parts(), a = Math.floor(r() * 6);
  const top = mat('top' + a, () => paint(tops[a], { rough: 0.95 })), low = mat('low', () => paint('#3a3a40', { rough: 0.95 })), skin = mat('skin', () => paint('#9c6b4b', { rough: 0.8 })), hair = mat('hair', () => paint('#1e1a18', { rough: 0.7 }));
  for (const s of [-1, 1]) p.add(tubeG(0.09, 0.11, 0.82, 8), low, move(s * 0.11, 0, 0, 0, s * 0.1)).add(tubeG(0.055, 0.07, 0.6, 8), top, move(s * 0.29, 0.78, 0, 0, 0, s * -0.12)).add(new THREE.SphereGeometry(0.065, 8, 6), skin, move(s * 0.31, 0.76, 0));
  p.add(tubeG(0.19, 0.23, 0.62, 12), top, move(0, 0.8, 0)).add(new THREE.SphereGeometry(0.22, 12, 8).scale(1, 0.5, 0.8), top, move(0, 1.42, 0)).add(new THREE.SphereGeometry(0.135, 14, 12), skin, move(0, 1.63, 0)).add(new THREE.SphereGeometry(0.148, 14, 10, 0, 6.3, 0, 1.5), hair, move(0, 1.65, -0.02));
  return p.build();
}
/** Asphalt road with kerbs and centre line, along x, centred at the origin. */
export function jalan(length = 160, width = 8) {
  const p = new Parts(), road = mat('road', () => paint('#55565a', { skin: 'aspal', rough: 0.95, cut: true })), kerb = mat('kerb', () => paint(COLOR.kelabu, { skin: 'plaster', rough: 0.9, cut: true })), line = mat('line', () => paint('#d9d6cc', { skin: 'aspal', rough: 0.9, cut: true }));
  p.add(boxG(length, 0.14, width), road); for (const s of [-1, 1]) p.add(boxG(length, 0.3, 0.35), kerb, move(0, 0, s * (width / 2 + 0.17))).add(boxG(length, 0.26, 2.2), kerb, move(0, 0, s * (width / 2 + 1.4)));
  for (let x = -length / 2 + 2; x < length / 2; x += 6) p.add(boxG(2.6, 0.02, 0.18), line, move(x, 0.14, 0));
  return p.build();
}
/** Place n copies on dry land in a ring, skipping spots where keep(x, z) is false. */
export function scatter(n, make, { seed = 1, near = 40, far = 130, keep = () => true, face = null } = {}) {
  const r = random(seed); let done = 0;
  for (let tries = 0; done < n && tries < n * 30; tries++) {
    const a = r() * Math.PI * 2, d = mix(near, far, Math.sqrt(r())), x = Math.cos(a) * d, z = Math.sin(a) * d, y = groundAt(x, z);
    if (y < 1.6 || y > 25 || !keep(x, z)) continue;
    const o = put(make(r, done), x, y - 0.05, z); o.rotation.y = face ? face(x, z, r) : r() * Math.PI * 2; done++;
  }
}

// ---------------------------------------------------------------- the ground cut
/** Opens the ground in front of the subject to show the soil. layers: [[depth where it ends, colour], ...] from the top.
 *  carve: GLSL that discards soil where tanks and pipes are (uses wP). set(..., { front }) slides the wall towards the viewer, so the land closes again.
 *  set(open 0..1, { sag, sagAt, hit, hitColour }): sag = how far the layers are pressed down at x = sagAt; hit = flash of the soft layer. */
export function groundCut({ x = 0, half = 20, z0 = 8, z1 = 40, top = 3, depth = 12, layers = [[1.1, '#3f3125'], [7.2, '#85786a'], [13, '#8a6a44']], soft = 1, carve = '' } = {}) {
  const u = { cutTop: { value: top }, whole: { value: 0 }, sag: { value: 0 }, sagAt: { value: x }, hit: { value: 0 }, hitCol: { value: new THREE.Color('#ff2d1f') }, ends: { value: layers.map((l) => l[0]) }, cols: { value: layers.map((l) => new THREE.Color(l[1])) } }, n = layers.length;
  const soil = surface('#ffffff', { rough: 0.97, uniforms: u, side: THREE.DoubleSide,
    extraPars: `uniform float whole, cutTop, sag, sagAt, hit; uniform vec3 hitCol; uniform float ends[${n}]; uniform vec3 cols[${n}];`,
    extra: `if (wP.x < pitMin.x - .02 || wP.x > pitMax.x + .02) discard; ${carve ? `if (whole < .5) { ${carve} }` : ''}
      float level = step(.7, abs(oN.y)); vec2 sp = mix(vec2(wP.x + wP.z, wP.y), wP.xz * .8, level); float dp = cutTop - wP.y, dent = sag * exp(-pow((wP.x - sagAt) / 7.5, 2.)) * smoothstep(9., 0., dp); dp -= dent; dp += (n_f(sp * vec2(.35, .1)) - .5) * .7;
      vec3 sc = cols[${n - 1}]; float isSoft = 0.; ${layers.map((_, i) => i).reverse().map((i) => `{ float e = smoothstep(ends[${i}] + .12, ends[${i}] - .12, dp); sc = mix(sc, cols[${i}], e); isSoft = ${i === soft ? 'mix(isSoft, 1., e)' : i < soft ? 'mix(isSoft, 0., e)' : 'isSoft'}; }`).join(' ')}
      sc *= .72 + .42 * n_f(sp * vec2(1., 2.6)) + .22 * n_f(sp * 6.); float peb = smoothstep(.76, .84, n_v(sp * 5.5)) * (1. - isSoft) * (1. - level); sc *= 1. + .28 * peb;
      sc *= mix(1., .8, smoothstep(.0, 12., dp)); sc = mix(sc, hitCol * (.32 + .36 * n_f(sp * 1.5)), hit * isSoft * .72); float bed = n_f(vec2(sp.x * .06, dp * 1.9)); sc *= mix(.84 + .34 * bed, .3 + .22 * n_f(sp * .4), level); diffuseColor.rgb = sc;` });
  const wall = put(new THREE.Mesh(new THREE.PlaneGeometry(half * 2, depth, 1, 1).translate(0, -depth / 2, 0), soil), x, top, z0), wide = z1 - z0, sides = [-1, 1].map((s) => put(new THREE.Mesh(new THREE.PlaneGeometry(wide, depth).translate(0, -depth / 2, 0).rotateY(-s * Math.PI / 2), soil), x, top, z0 + wide / 2)), floor = put(new THREE.Mesh(new THREE.PlaneGeometry(half * 2, wide).rotateX(-Math.PI / 2), soil), x, top - depth, z0 + wide / 2);
  let standing = null; // people, lamps and so on that stand on the part that opens
  const all = [wall, ...sides, floor]; all.forEach((m) => { m.castShadow = m.receiveShadow = false; });   // evenly lit, like a drawing of a section
  return { set(open, { sag = 0, sagAt = x, hit = 0, hitColour, front = z0 } = {}) {
    const on = open > 0.002, w = half * open; pit.floor = top - depth; all.forEach((m) => { m.visible = on; });
    pit.min.value.set(x - w, on ? -99 : 999, front); wall.position.z = front; u.whole.value = front > z0 + 0.05 ? 1 : 0; pit.max.value.set(x + w, on ? top + 2.6 : 999, z1);
    sides.forEach((m, i) => { m.position.x = x + (i ? 1 : -1) * w; });
    standing ??= scene.children.filter((o) => o.isGroup && !o.userData.stay && o.position.z > z0 + 0.5 && o.position.z < z1 && Math.abs(o.position.x - x) < half);
    for (const o of standing) o.visible = !on || Math.abs(o.position.x - x) > w;
    u.sag.value = sag; u.sagAt.value = sagAt; u.hit.value = hit; if (hitColour) u.hitCol.value.set(hitColour);
  } };
}
