// City kit: traffic, highway furniture, elevated rail, terrace houses, towers. Everything is built from maths, no models or textures.
import * as THREE from 'three';
import { surface, scene, camera } from './look.js';
import { random, mix } from './maths.js';
import { Parts, paint, move, boxG, tubeG, COLOR, rods, archWindow } from './kit.js';

/** Smooth normals wherever two faces meet at less than `deg`. */
export function crease(geo, deg = 38) {
  const g = geo.index ? geo.toNonIndexed() : geo, p = g.attributes.position, n = p.count, faces = [], at = new Map(), a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), lim = Math.cos(deg * Math.PI / 180);
  const key = (i) => `${Math.round(p.getX(i) * 500)},${Math.round(p.getY(i) * 500)},${Math.round(p.getZ(i) * 500)}`;
  for (let i = 0; i < n; i += 3) {
    a.fromBufferAttribute(p, i); b.fromBufferAttribute(p, i + 1).sub(a); c.fromBufferAttribute(p, i + 2).sub(a);
    const f = b.clone().cross(c); faces.push({ f, u: f.clone().normalize() });
    for (let k = 0; k < 3; k++) { const q = key(i + k); if (!at.has(q)) at.set(q, []); at.get(q).push(i / 3); }
  }
  const out = new Float32Array(n * 3), s = new THREE.Vector3();
  for (let i = 0; i < n; i++) { const me = faces[Math.floor(i / 3)].u; s.set(0, 0, 0); for (const j of at.get(key(i))) if (faces[j].u.dot(me) > lim) s.add(faces[j].f); s.normalize().toArray(out, i * 3); }
  g.setAttribute('normal', new THREE.BufferAttribute(out, 3)); return g;
}
/** Merge [[geometry, colour, matrix], ...] into one vertex-coloured geometry. */
export function tinted(list) {
  const P = [], N = [], C = [], c = new THREE.Color();
  for (const [geo, hex, m] of list) { const g = geo.index ? geo.toNonIndexed() : geo.clone(); if (m) g.applyMatrix4(m); c.set(hex); for (const v of g.attributes.position.array) P.push(v); for (const v of g.attributes.normal.array) N.push(v); for (let i = 0; i < g.attributes.position.count; i++) C.push(c.r, c.g, c.b); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); return g;
}
const V2 = (l) => l.map(([x, y]) => new THREE.Vector2(x, y));

// ---------------------------------------------------------------- cars
// side outlines, nose towards +x, metres
const KINDS = {
  hatch: { L: 3.8, wide: 1.7, belt: 0.95, wheels: [-1.2, 1.18], body: [[-1.86, 0.34], [-1.9, 0.56], [-1.84, 0.95], [0.86, 0.97], [1.4, 0.88], [1.76, 0.73], [1.88, 0.52], [1.86, 0.3]], cab: [[-1.8, 0.92], [-1.52, 1.4], [-1, 1.5], [-0.1, 1.5], [0.28, 1.41], [0.95, 0.93]], roof: [[-1.68, 1.3], [-1.54, 1.46], [-1, 1.56], [-0.1, 1.56], [0.32, 1.45], [0.2, 1.42], [-1.45, 1.4]] },
  sedan: { L: 4.25, wide: 1.74, belt: 0.92, wheels: [-1.32, 1.3], body: [[-2.08, 0.34], [-2.12, 0.6], [-2.06, 0.92], [-1.4, 0.96], [0.9, 0.95], [1.55, 0.84], [1.95, 0.7], [2.1, 0.5], [2.06, 0.28]], cab: [[-1.62, 0.92], [-0.98, 1.34], [-0.5, 1.42], [0.05, 1.42], [0.4, 1.33], [1.05, 0.92]], roof: [[-1.06, 1.33], [-0.94, 1.4], [-0.5, 1.48], [0.05, 1.48], [0.44, 1.37], [0.32, 1.34], [-0.9, 1.33]] },
  suv: { L: 4.15, wide: 1.8, belt: 1.05, wheels: [-1.28, 1.26], body: [[-2.02, 0.42], [-2.07, 0.66], [-2.02, 1.05], [0.95, 1.07], [1.6, 0.98], [1.93, 0.82], [2.05, 0.6], [2.02, 0.36]], cab: [[-1.97, 1.02], [-1.78, 1.56], [-1.3, 1.68], [0.05, 1.68], [0.42, 1.57], [1.05, 1.03]], roof: [[-1.9, 1.44], [-1.8, 1.62], [-1.3, 1.74], [0.05, 1.74], [0.47, 1.61], [0.34, 1.58], [-1.65, 1.56]] },
};
function carGeometry({ L, wide, belt, wheels, body, cab, roof }) {
  const R = 0.31, squeeze = (g, extra = 0) => { const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i); p.setZ(i, p.getZ(i) * (1 - 0.3 * Math.max(0, y - belt)) * (1 - 0.13 * Math.abs(x / (L / 2)) ** 5) + Math.sign(p.getZ(i)) * extra); } return g; };
  const solid = (shape, w, b) => crease(squeeze(new THREE.ExtrudeGeometry(shape, { depth: w - 2 * b, bevelEnabled: true, bevelSize: b, bevelOffset: -b, bevelThickness: b, bevelSegments: 3, curveSegments: 10 }).translate(0, 0, -(w - 2 * b) / 2)));
  const low = new THREE.Shape(); low.moveTo(...body[0]); new THREE.SplineCurve(V2(body)).getPoints(26).forEach((p) => low.lineTo(p.x, p.y));
  for (const x of [...wheels].reverse()) { low.lineTo(x + R + 0.07, 0.26); low.absarc(x, 0.31, R + 0.07, 0, Math.PI, false); low.lineTo(x - R - 0.07, 0.26); }
  low.closePath();
  const rear = Math.min(...new THREE.SplineCurve(V2(body)).getPoints(60).map((q) => q.x)), half = (y) => wide / 2 * (1 - 0.3 * Math.max(0, y - belt)), paintwork = [[solid(low, wide, 0.12), '#fff'], [solid(new THREE.Shape(V2(roof)), wide - 0.1, 0.05), '#fff']], trim = [[solid(new THREE.Shape(V2(cab)), wide - 0.14, 0.05), '#141c22']];
  const rod = (a, b, w, hex, to) => { const p = new Parts(), m = {}; p.rod(a, b, w, m); to.push([p.bins.get(m)[0], hex]); };
  const [c0, c1, , , c4, c5] = cab, midX = mix(c1[0], c4[0], 0.52);
  for (const s of [-1, 1]) {
    const q = (x, y, o = -0.07) => [x, y, s * (half(y) + o)];
    rod(q(c5[0] - 0.02, c5[1]), q(c4[0], c4[1] + 0.03), 0.075, '#fff', paintwork); rod(q(c0[0] + 0.12, c0[1]), q(c1[0] + 0.1, c1[1] + 0.02), 0.17, '#fff', paintwork); rod(q(midX, belt), q(midX - 0.04, cab[2][1] - 0.02), 0.08, '#0b0e10', trim);
    trim.push([new THREE.SphereGeometry(0.1, 10, 8).scale(0.6, 0.75, 1), '#22262a', move(c5[0] - 0.14, belt + 0.07, s * (half(belt) + 0.05))]);   // mirror
    for (const x of wheels) { trim.push([new THREE.CylinderGeometry(R, R, 0.2, 20).rotateX(Math.PI / 2), '#17181a', move(x, R, s * (wide / 2 - 0.13))], [new THREE.CylinderGeometry(0.2, 0.2, 0.22, 12).rotateX(Math.PI / 2), '#a9adb0', move(x, R, s * (wide / 2 - 0.13))], [new THREE.CylinderGeometry(0.07, 0.07, 0.235, 8).rotateX(Math.PI / 2), '#33373a', move(x, R, s * (wide / 2 - 0.13))]); }
    trim.push([boxG(0.1, 0.13, 0.36), '#f4f4ee', move(L / 2 - 0.13, body.at(-3)[1] - 0.13, s * wide * 0.33)], [boxG(L * 0.42, 0.035, 0.02), '#22262a', move(-0.1, belt - 0.17, s * (wide / 2 - 0.005))]);
    for (const x of [-0.75, 0.2]) trim.push([boxG(0.015, 0.5, 0.012), '#2b2f33', move(x, 0.4, s * (wide / 2 + 0.001))]);
  }
  trim.push([boxG(0.02, 0.022, wide * 0.8), '#2b2f33', move(-L / 2 + 0.005, 0.47, 0)], [boxG(0.02, 0.022, wide * 0.72), '#2b2f33', move(-L / 2 + 0.05, belt - 0.07, 0)], [boxG(0.03, 0.05, 0.42), '#c9ccce', move(-L / 2 + 0.0, belt - 0.24, 0)]);
  trim.push([boxG(0.08, 0.13, wide * 0.62), '#1c1f22', move(-L / 2 + 0.05, 0.3, 0)], [boxG(0.05, 0.12, 0.46), '#0a0a0b', move(rear + 0.01, 0.5, 0)], [boxG(0.02, 0.055, 0.34), '#e8e8e4', move(rear - 0.017, 0.53, 0)], [boxG(0.1, 0.16, wide * 0.5), '#1c1f22', move(L / 2 - 0.08, 0.36, 0)], [boxG(L * 0.86, 0.16, wide * 0.8), '#101214', move(0, 0.2, 0)]);
  const tail = [-1, 1].flatMap((s) => [[boxG(0.1, 0.17, 0.34), '#fff', move(rear + 0.022, belt - 0.32, s * wide * 0.32)]]); tail.push([boxG(0.03, 0.035, 0.4), '#fff', move(cab[1][0] - 0.1, cab[1][1] - 0.02, 0)]);
  const face = (l) => tinted(l).rotateY(Math.PI / 2);   // nose now towards -z
  return { body: face(paintwork), trim: face(trim), tail: face(tail) };
}
const farCar = () => ({
  body: tinted([[boxG(1.68, 0.6, 3.95), '#fff', move(0, 0.3, 0)], [boxG(1.35, 0.08, 1.7), '#fff', move(0, 1.4, 0.3)]]),
  trim: tinted([[boxG(1.42, 0.52, 2.3), '#141c22', move(0, 0.9, 0.2)], [boxG(1.8, 0.3, 3.6), '#0c0d0e', move(0, 0.02, 0)]]),
  tail: tinted([-1, 1].map((s) => [boxG(0.34, 0.18, 0.06), '#fff', move(s * 0.62, 0.64, 1.97)])),
});
const PAINTS = ['#e9e9e6', '#e9e9e6', '#e9e9e6', '#dfe0de', '#dfe0de', '#a9aeb2', '#a9aeb2', '#a9aeb2', '#7f868c', '#7f868c', '#54595e', '#54595e', '#22252a', '#22252a', '#22252a', '#2f4f74', '#35506b', '#5e2c2b', '#a39572', '#4f5f5a'];
/** Thousands of cars. Each frame: begin(); add({ x, y, z, turn, id, brake 0..1, size }) ...; end().  turn 0 = nose towards -z. */
export function fleet(max = 1600, { detail = 105, seed = 4 } = {}) {
  const r = random(seed), looks = Array.from({ length: 997 }, () => ({ kind: Math.floor(r() * 3), hex: new THREE.Color(PAINTS[Math.floor(r() * PAINTS.length)]), dx: (r() - 0.5) * 0.3, dz: (r() - 0.5) * 0.5 }));
  const bodyMat = surface('#ffffff', { rough: 0.24, metal: 0.18, vertexColors: true, envMapIntensity: 1.15 }), trimMat = surface('#ffffff', { rough: 0.3, metal: 0.1, vertexColors: true }), tailMat = new THREE.MeshBasicMaterial({ vertexColors: true });
  const sets = [...Object.values(KINDS).map(carGeometry), farCar()].map((g, k) => {
    const make = (geo, mat, colour) => { const m = new THREE.InstancedMesh(geo, mat, max); if (colour) m.setColorAt(0, new THREE.Color('#fff')); m.frustumCulled = false; m.castShadow = k < 3 && mat !== tailMat; m.receiveShadow = mat !== tailMat; m.userData.traffic = true; m.count = 0; scene.add(m); return m; };
    return { n: 0, all: [make(g.body, bodyMat, true), make(g.trim, trimMat), make(g.tail, tailMat, true)] };
  });
  const M = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), p = new THREE.Vector3(), s = new THREE.Vector3(), look = new THREE.Vector3(), to = new THREE.Vector3(), glow = new THREE.Color(); let count = 0;
  return {
    begin() { sets.forEach((k) => { k.n = 0; }); count = 0; camera.getWorldDirection(look); },
    add({ x, y, z, turn = 0, id = 0, brake = 0, size = 1 }) {
      if (size < 0.02) return; count++;
      const l = looks[((Math.imul(id + 7919, 2654435761) >>> 0) >>> 9) % 997], c = Math.cos(turn), n = Math.sin(turn); p.set(x + l.dx * c + l.dz * n, y, z - l.dx * n + l.dz * c);
      const ahead = to.copy(p).sub(camera.position).dot(look), away = to.length(); if (ahead < -30 || (away > 90 && ahead < away * 0.6)) return;
      const k = sets[away > detail ? 3 : l.kind], i = k.n++; if (i >= max) return;
      M.compose(p, q.setFromAxisAngle(up, turn), s.setScalar(size)); k.all.forEach((m) => m.setMatrixAt(i, M));
      k.all[0].setColorAt(i, l.hex); k.all[2].setColorAt(i, glow.setRGB(mix(0.32, 3.4, brake), mix(0.02, 0.12, brake), mix(0.015, 0.07, brake)));
    },
    end() { sets.forEach((k) => k.all.forEach((m) => { m.count = Math.min(max, k.n); m.visible = k.n > 0; m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; })); return count; },
  };
}
/** Motorbikes with riders: m.set([[x, y, z, turn], ...]) every frame. */
export function motosikal(max = 40) {
  const r = random(8), tops = ['#c9c4b4', '#40566b', '#7a4038', '#5f6b52', '#2c2f33'], kinds = tops.map((top, i) => new THREE.InstancedMesh(tinted([
    ...[-0.62, 0.62].flatMap((z) => [[new THREE.TorusGeometry(0.26, 0.06, 8, 20).rotateY(Math.PI / 2), '#17181a', move(0, 0.32, z)], [new THREE.CylinderGeometry(0.1, 0.1, 0.1, 10).rotateZ(Math.PI / 2), '#8d9296', move(0, 0.32, z)]]),
    [boxG(0.24, 0.3, 0.8), ['#7f2f2b', '#2b4a6b', '#26292d'][i % 3], move(0, 0.4, 0.1)], [boxG(0.28, 0.1, 0.72), '#141517', move(0, 0.72, 0.3)], [boxG(0.3, 0.42, 0.14), ['#7f2f2b', '#2b4a6b', '#26292d'][i % 3], move(0, 0.55, -0.5, 0, 0.3)], [boxG(0.62, 0.05, 0.05), '#26292d', move(0, 1.0, -0.42)], [boxG(0.16, 0.08, 0.05), '#ff4030', move(0, 0.66, 0.68)],
    [tubeG(0.17, 0.21, 0.5, 14).scale(1, 1, 0.68), top, move(0, 0.8, 0.2, 0, -0.2)], [new THREE.SphereGeometry(0.21, 14, 10).scale(1.06, 0.5, 0.7), top, move(0, 1.29, 0.1)], ...[-1, 1].flatMap((s) => [[tubeG(0.065, 0.05, 0.56, 8), top, move(s * 0.23, 1.25, 0.06, s * -0.12, -1.95)], [tubeG(0.1, 0.075, 0.46, 8), '#2f3440', move(s * 0.13, 0.8, 0.2, s * -0.2, -1.62)], [tubeG(0.055, 0.08, 0.48, 8), '#2f3440', move(s * 0.2, 0.32, -0.16)], [boxG(0.1, 0.08, 0.24), '#1b1c1f', move(s * 0.2, 0.28, -0.22)]]), [tubeG(0.06, 0.06, 0.12, 8), '#9c6b4b', move(0, 1.34, 0.07)], [new THREE.SphereGeometry(0.17, 16, 12), ['#e4e2dc', '#22252a', '#8f3a32'][Math.floor(r() * 3)], move(0, 1.53, 0.04)], [new THREE.SphereGeometry(0.172, 14, 8, 0, 6.3, 1.2, 0.5), '#15181b', move(0, 1.53, 0.035)],
  ]), surface('#ffffff', { rough: 0.45, vertexColors: true }), max));
  kinds.forEach((m) => { m.castShadow = m.receiveShadow = true; m.frustumCulled = false; m.count = 0; m.userData.traffic = true; scene.add(m); });
  const M = new THREE.Matrix4();
  return { set(list) { kinds.forEach((m) => { m.count = 0; }); list.forEach(([x, y, z, a = 0], i) => { const m = kinds[i % kinds.length]; m.setMatrixAt(m.count++, M.makeRotationY(a).setPosition(x, y, z)); }); kinds.forEach((m) => { m.visible = m.count > 0; m.instanceMatrix.needsUpdate = true; }); } };
}
const own = {}; const mat = (k, f) => (own[k] ??= f());
const white = () => mat('white', () => paint('#e6e5df', { skin: 'plaster', rough: 0.8 })), concrete = () => mat('concrete', () => paint('#b9b6ac', { skin: 'plaster', rough: 0.92 })), dark = () => mat('dark', () => paint('#2a2e32', { rough: 0.5, metal: 0.3 })), glass = () => mat('glass', () => paint('#1d2a33', { rough: 0.1, metal: 0.35 })), steel = () => mat('steel', () => paint('#9aa0a3', { skin: 'logam', rough: 0.4, metal: 0.7 }));
const wheel = (p, x, y, z, r = 0.48) => p.add(new THREE.CylinderGeometry(r, r, 0.3, 20).rotateZ(Math.PI / 2), dark(), move(x, y, z)).add(new THREE.CylinderGeometry(r * 0.55, r * 0.55, 0.32, 12).rotateZ(Math.PI / 2), steel(), move(x, y, z));
/** City bus and box lorry, nose towards -z. */
export function bas(hex = '#3f6f7a') {
  const p = new Parts(), body = paint(hex, { rough: 0.35, metal: 0.1 });
  p.add(boxG(2.5, 1.15, 10.6), body, move(0, 0.38, 0)).add(boxG(2.44, 1.1, 10.5), glass(), move(0, 1.5, 0)).add(boxG(2.5, 0.42, 10.6), white(), move(0, 2.58, 0)).add(boxG(1.7, 0.24, 3), white(), move(0, 3, 1.5)).add(boxG(2.52, 0.12, 10.62), white(), move(0, 1.1, 0));
  for (let k = 0; k < 8; k++) for (const s of [-1, 1]) p.add(boxG(0.05, 1.1, 0.12), body, move(s * 1.225, 1.5, -4.6 + k * 1.32));
  for (const s of [-1, 1]) { for (const z of [-3.4, 3]) wheel(p, s * 1.12, 0.48, z); p.add(boxG(0.4, 0.2, 0.06), mat('lampu', () => paint('#fff6df', { emissive: '#fff0cc', emissiveIntensity: 0.7 })), move(s * 0.85, 0.7, -5.31)); }
  return p.build();
}
export function lori(hex = '#c9c6bd', cabHex = '#33566f') {
  const p = new Parts(), cab = paint(cabHex, { rough: 0.35, metal: 0.1 }), box = paint(hex, { skin: 'logam', rough: 0.5, metal: 0.2 });
  p.add(boxG(2.3, 0.3, 7.6), dark(), move(0, 0.65, 0.1)).add(boxG(2.4, 2.4, 5.4), box, move(0, 0.95, 1.2)).add(boxG(2.2, 1.25, 1.75), cab, move(0, 0.6, -2.85)).add(boxG(2.1, 0.85, 1.5), glass(), move(0, 1.8, -2.8)).add(boxG(2.2, 0.16, 1.7), cab, move(0, 2.6, -2.72));
  for (let k = 0; k < 9; k++) for (const s of [-1, 1]) p.add(boxG(0.05, 2.3, 0.08), steel(), move(s * 1.21, 1, -1.35 + k * 0.63));
  for (const s of [-1, 1]) for (const z of [-2.7, 1.6, 2.8]) wheel(p, s * 1.02, 0.48, z);
  return p.build();
}

// ---------------------------------------------------------------- highway furniture
/** Steel guardrail along z from z0 to z1 (z0 > z1), facing +x or -x. Move the group to shift it. */
export function pagarJalan(z0, z1) {
  const p = new Parts(), len = z0 - z1, mid = (z0 + z1) / 2;
  for (const y of [0.5, 0.68]) p.add(boxG(0.09, 0.12, len), steel(), move(0, y, mid)); p.add(boxG(0.03, 0.26, len), steel(), move(-0.02, 0.5, mid));
  for (let z = z0; z > Math.max(z1, z0 - 420); z -= 4) p.add(boxG(0.1, 0.62, 0.14), steel(), move(-0.1, 0, z));
  return p.build();
}
/** Tall double street lights down the middle of a highway. */
export function lampuJalan(z0, z1, gap = 34, h = 11) {
  const p = new Parts(), lens = mat('lens', () => paint('#f3efe0', { rough: 0.4 }));
  for (let z = z0; z > z1; z -= gap) { p.add(tubeG(0.17, 0.09, h, 10), steel(), move(0, 0, z)); for (const s of [-1, 1]) { p.rod([0, h - 0.1, z], [s * 2.6, h + 0.55, z], 0.1, steel()); p.add(boxG(1.1, 0.14, 0.36), steel(), move(s * 3, h + 0.5, z)).add(boxG(0.9, 0.05, 0.28), lens, move(s * 3, h + 0.46, z)); } }
  return p.build();
}
/** Overhead sign frame from x0 to x1 with green boards (arrows only) centred on the given lane positions. */
export function gerbang(x0, x1, lanes, h = 7.4) {
  const p = new Parts(), green = mat('sign', () => paint('#1f5c43', { rough: 0.5 })), line = mat('signLine', () => paint('#eef0ea', { rough: 0.5 }));
  for (const x of [x0, x1]) for (const z of [-0.45, 0.45]) p.add(boxG(0.26, h + 1.2, 0.26), steel(), move(x, 0, z));
  for (const y of [h, h + 1.1]) for (const z of [-0.45, 0.45]) p.add(boxG(x1 - x0, 0.14, 0.14), steel(), move((x0 + x1) / 2, y, z));
  const n = Math.round((x1 - x0) / 1.2), w = (x1 - x0) / n; for (let i = 0; i < n; i++) for (const z of [-0.45, 0.45]) p.rod([x0 + i * w, h + (i % 2) * 1.1, z], [x0 + (i + 1) * w, h + ((i + 1) % 2) * 1.1, z], 0.07, steel());
  const arrow = new THREE.Shape(V2([[-0.14, 0], [0.14, 0], [0.14, 0.75], [0.42, 0.75], [0, 1.3], [-0.42, 0.75], [-0.14, 0.75]]));
  for (const x of lanes) p.add(boxG(3.1, 2.5, 0.1), green, move(x, h - 0.7, 0.62)).add(boxG(2.95, 0.05, 0.03), line, move(x, h + 1.66, 0.68)).add(boxG(2.95, 0.05, 0.03), line, move(x, h - 0.6, 0.68)).add(new THREE.ExtrudeGeometry(arrow, { depth: 0.03, bevelEnabled: false }), line, move(x, h - 0.1, 0.67));
  return p.build();
}

// ---------------------------------------------------------------- elevated rail
/** Viaduct along z at x = 0, rail level y = top. */
export function jejambatTren(z0, z1, top = 9, gap = 30) {
  const p = new Parts(), len = z0 - z1, mid = (z0 + z1) / 2, girder = new THREE.ExtrudeGeometry(new THREE.Shape(V2([[-1.7, -2.3], [1.7, -2.3], [2.7, -1], [4.7, -0.65], [4.7, -0.35], [-4.7, -0.35], [-4.7, -0.65], [-2.7, -1]])), { depth: len, bevelEnabled: false });
  p.add(girder, concrete(), move(0, top, z1));
  for (const s of [-1, 1]) { p.add(boxG(0.22, 1.15, len), concrete(), move(s * 4.6, top - 0.4, mid)).add(boxG(0.34, 0.12, len), white(), move(s * 4.6, top + 0.72, mid)); for (const r of [-0.72, 0.72]) p.add(boxG(0.09, 0.16, len), steel(), move(s * 2.1 + r, top - 0.18, mid)).add(boxG(0.5, 0.18, len), concrete(), move(s * 2.1 + r, top - 0.36, mid)); }
  for (let z = z0 - 8; z > z1; z -= gap) p.add(tubeG(1.15, 1.05, top - 3.4, 24), concrete(), move(0, 0, z)).add(new THREE.ExtrudeGeometry(new THREE.Shape(V2([[-1.1, 0], [1.1, 0], [3, 1.2], [3, 1.75], [-3, 1.75], [-3, 1.2]])), { depth: 2.4, bevelEnabled: false }), concrete(), move(0, top - 4.05, z - 1.2));
  return p.build();
}
/** Four-car metro train, 88 m long, centred on z = 0, wheels on y = 0. Its paint is returned as .userData.skin for flash(). */
export function tren({ cars = 4, stripe = '#1f5f73' } = {}) {
  const p = new Parts(), W = 3, L = 21.4, skin = paint('#eceeed', { rough: 0.32, metal: 0.12 }), band = paint(stripe, { rough: 0.35 }), pane = paint('#26343c', { rough: 0.08, metal: 0.3, emissive: '#ffdca0', emissiveIntensity: 0.16 }), door = paint('#cfd4d5', { rough: 0.3, metal: 0.25 });
  const hull = new THREE.Shape(V2([[-1.36, 0.55], [1.36, 0.55], [1.5, 0.95], [1.5, 2.9], [1.32, 3.4], [0.8, 3.68], [-0.8, 3.68], [-1.32, 3.4], [-1.5, 2.9], [-1.5, 0.95]]));
  for (let c = 0; c < cars; c++) p.at(move(0, 0, (c - (cars - 1) / 2) * 22), () => {
    const end = c === 0 ? -1 : c === cars - 1 ? 1 : 0;
    const g = new THREE.ExtrudeGeometry(hull, { depth: L, bevelEnabled: false, steps: 24 }).translate(0, 0, -L / 2), q = g.attributes.position;
    if (end) for (let i = 0; i < q.count; i++) { const k = Math.max(0, (q.getZ(i) * end - (L / 2 - 2.4)) / 2.4), y = q.getY(i); q.setX(i, q.getX(i) * (1 - 0.2 * k * k)); q.setZ(i, q.getZ(i) - end * k * k * Math.max(0, y - 1.3) * 0.62); q.setY(i, y - 0.32 * k * k * Math.max(0, y - 2.4)); }
    p.add(crease(g, 32), skin).add(boxG(2.3, 0.6, L - 2), dark(), move(0, 0.12, 0)).add(boxG(1.8, 0.3, 5), door, move(0, 3.64, -4)).add(boxG(1.8, 0.3, 5), door, move(0, 3.64, 4)).add(boxG(2.2, 2.5, 0.9), dark(), move(0, 0.8, L / 2 + 0.3 - (end > 0 ? 3 : 0)));
    for (const s of [-1, 1]) {
      p.add(boxG(0.03, 0.34, L - (end ? 4 : 0.4)), band, move(s * 1.5, 1.02, -end * 1.6));
      for (let k = 0; k < 4; k++) { const z = -7.5 + k * 5; p.add(boxG(0.05, 2.15, 1.7), door, move(s * 1.5, 0.75, z)).add(boxG(0.05, 1.1, 0.62), pane, move(s * 1.52, 1.65, z - 0.4)).add(boxG(0.05, 1.1, 0.62), pane, move(s * 1.52, 1.65, z + 0.4)).add(boxG(0.055, 2.15, 0.05), dark(), move(s * 1.505, 0.75, z)); if (k < 3) p.add(boxG(0.05, 1.05, 2.7), pane, move(s * 1.5, 1.7, z + 2.5)); }
      for (const z of [-7, 7]) p.add(boxG(0.5, 0.5, 3.4), dark(), move(s * 0.8, 0.02, z));
    }
    if (end) { p.add(boxG(2.1, 1.35, 0.12), pane, move(0, 1.72, end * (L / 2 - 0.72), 0, end * -0.5)).add(boxG(2.5, 0.5, 0.1), band, move(0, 0.95, end * (L / 2 + 0.0))); for (const s of [-1, 1]) p.add(boxG(0.42, 0.13, 0.08), mat('lampu', () => paint('#fff6df', { emissive: '#fff0cc', emissiveIntensity: 0.7 })), move(s * 0.88, 1.52, end * (L / 2 - 0.02))); }
  });
  const g = p.build(); g.userData.skin = skin; return g;
}
/** Elevated station around the viaduct (x = 0, centred z = 0, rail level y = top), with the entrance on the -x side. */
export function stesen({ length = 96, top = 9 } = {}) {
  const p = new Parts(), L = length, roof = mat('stesenRoof', () => paint('#d9dcda', { skin: 'logam', rough: 0.45, metal: 0.25, side: THREE.DoubleSide })), clear = mat('clear', () => paint('#a9c4cc', { rough: 0.08, metal: 0.2, transparent: true, opacity: 0.45, depthWrite: false })), teal = mat('teal', () => paint('#2d6f7c', { rough: 0.5 }));
  for (const s of [-1, 1]) {
    p.add(boxG(3.8, 0.5, L), concrete(), move(s * 5.9, top + 0.45, 0)).add(boxG(0.3, 0.06, L), mat('kuning', () => paint('#d8b64a', { rough: 0.7 })), move(s * 4.3, top + 0.95, 0)).add(boxG(0.1, 1.5, L), clear, move(s * 7.75, top + 0.95, 0)).add(boxG(0.16, 0.1, L), steel(), move(s * 7.75, top + 2.45, 0));
    for (let z = -L / 2 + 4; z <= L / 2 - 3; z += 8) { p.add(boxG(0.32, 5.6, 0.32), white(), move(s * 7.5, top + 0.9, z)); p.rod([s * 7.5, top + 5.2, z], [s * 4, top + 7.9, z], 0.2, white()); }
    for (let z = -L / 2 + 12; z < L / 2 - 6; z += 16) p.add(boxG(0.5, 0.45, 2.4), teal, move(s * 6.6, top + 0.95, z));
    for (let z = -L / 2 + 6; z < L / 2; z += 16) p.add(boxG(0.9, top - 4.6, 0.9), concrete(), move(s * 6.6, 0, z));
  }
  const arc = new THREE.Shape(), N = 18, at = (k, o) => { const a = mix(-1, 1, k); return [a * (9.6 + o), top + 8.6 - 2.9 * a * a + o]; };
  for (let i = 0; i <= N; i++) arc[i ? 'lineTo' : 'moveTo'](...at(i / N, 0)); for (let i = N; i >= 0; i--) arc.lineTo(...at(i / N, 0.22));
  p.add(crease(new THREE.ExtrudeGeometry(arc, { depth: L + 6, bevelEnabled: false }).translate(0, 0, -L / 2 - 3)), roof);
  for (let z = -L / 2 - 2; z <= L / 2 + 2; z += 4) for (let i = 0; i < 12; i++) p.rod([...at(i / 12, 0.26), z], [...at((i + 1) / 12, 0.26), z], 0.12, steel());
  p.add(boxG(15.5, 0.4, L * 0.5), concrete(), move(0, top - 6.1, 0)).add(boxG(15, 2.6, L * 0.48), glass(), move(0, top - 5.7, 0)).add(boxG(15.6, 0.5, L * 0.5), white(), move(0, top - 3.1, 0));
  for (let z = -L * 0.24; z <= L * 0.24; z += 3) for (const s of [-1, 1]) p.add(boxG(0.12, 2.6, 0.12), white(), move(s * 7.55, top - 5.7, z));
  p.at(move(-9.2, 0, L * 0.18), () => { p.add(boxG(3, top + 0.6, 3), clear).add(boxG(3.3, 0.3, 3.3), white(), move(0, top + 0.6, 0)); for (const a of [-1.5, 1.5]) for (const b of [-1.5, 1.5]) p.add(boxG(0.18, top + 0.6, 0.18), steel(), move(a, 0, b)); });
  p.at(move(-9.4, 0, -4), () => { const run = 14, rise = top - 5.8; for (let k = 0; k < 16; k++) p.add(boxG(3, 0.2 + (k + 1) * rise / 16, run / 16), concrete(), move(0, 0, run / 2 - (k + 0.5) * run / 16)); for (const s of [-1, 1]) p.rod([s * 1.5, 1.1, run / 2], [s * 1.5, rise + 1.1, -run / 2], 0.1, steel()); p.add(new THREE.BoxGeometry(3.8, 0.16, Math.hypot(run, rise) + 1), roof, move(0, rise / 2 + 3.3, 0, 0, Math.atan2(rise, run))); for (const z of [-6, 0, 6]) for (const s of [-1, 1]) p.add(boxG(0.14, 3.2 + rise / 2 - z * rise / run, 0.14), white(), move(s * 1.75, 0, z)); });
  return p.build();
}

// ---------------------------------------------------------------- homes and towers
export const TERES = 6.6;
/** Row of two-storey terrace houses facing +z, n units of 6.6 wide centred on x = 0; the porch floor runs from z = 5 to z = 10.5. */
export function teres(n = 6, { seed = 1 } = {}) {
  const r = random(seed), p = new Parts(), U = TERES, walls = ['#e6dcc6', '#d8cdb8', '#d3d8cf', '#e3cdb4', '#dcd9d0'], tile = ['#8f4a35', '#7c4333', '#6a4a40'].map((h, i) => mat('teresTile' + i, () => paint(h, { skin: 'genting', rough: 0.85 }))), roof = tile[seed % 3], timber = mat('teresTimber', () => paint(COLOR.kayu, { skin: 'kayu', rough: 0.7 })), slab = mat('slab', () => paint('#a9a397', { skin: 'batu', rough: 0.95 }));
  for (let i = 0; i < n; i++) {
    const wi = Math.floor(r() * 5), wall = mat('teresWall' + wi, () => paint(walls[wi], { skin: 'plaster', rough: 0.9 })), awning = r() > 0.45;
    p.at(move((i - (n - 1) / 2) * U, 0, 0), () => {
      p.add(boxG(U - 0.02, 6.3, 10), wall).add(boxG(0.2, 6.7, 11.4), wall, move(-U / 2 + 0.1, 0, 0.7)).add(boxG(U, 0.16, 5.6), slab, move(0, 0, 7.75)).add(boxG(0.16, 1.5, 5.5), wall, move(-U / 2 + 0.08, 0, 7.75));
      p.add(boxG(U - 0.3, 0.2, 1.5), white(), move(0, 3.05, 5.7)).add(boxG(U - 0.4, 0.85, 0.08), glass(), move(0, 3.3, 6.35)).add(boxG(U - 0.3, 0.07, 0.14), steel(), move(0, 4.15, 6.35));
      p.add(boxG(2.5, 2.3, 0.08), glass(), move(-1.1, 0.2, 5.03)).add(boxG(2.7, 0.1, 0.2), white(), move(-1.1, 2.5, 5.05)).add(boxG(0.08, 2.3, 0.12), white(), move(-1.1, 0.2, 5.05)).add(boxG(1.05, 2.3, 0.1), timber, move(1.9, 0.2, 5.03));
      p.add(boxG(2.4, 1.9, 0.08), glass(), move(-1, 3.6, 5.03)).add(boxG(0.08, 1.9, 0.12), white(), move(-1, 3.6, 5.05)).add(boxG(2.6, 0.1, 0.2), white(), move(-1, 5.5, 5.05)); p.at(move(1.9, 4.1, 5.01), () => archWindow(p, { w: 0.9, h: 1.3, frame: white(), glass: glass() }));
      p.at(move(0, 0, -5.01, Math.PI), () => {                                  // the back: kitchen door, windows, pipes, wash yard
        for (const [x, y, w, h] of [[-1.7, 3.9, 1.5, 1.5], [1.5, 3.9, 1.5, 1.5], [1.5, 1.1, 1.7, 1.2]]) p.add(boxG(w, h, 0.06), glass(), move(x, y, 0.02)).add(boxG(w + 0.2, 0.1, 0.22), white(), move(x, y - 0.1, 0.06)).add(boxG(0.06, h, 0.1), white(), move(x, y, 0.03)).add(boxG(w + 0.3, 0.08, 0.7), white(), move(x, y + h + 0.05, 0.3));
        p.add(boxG(0.95, 2.1, 0.08), timber, move(-1.7, 0.1, 0.02)).add(boxG(0.1, 6, 0.1), white(), move(-3, 0, 0.08)).add(boxG(0.8, 0.55, 0.36), white(), move(0, 3.4, 0.2)).add(boxG(U, 1.5, 0.14), wall, move(0, 0, 2.9)).add(boxG(0.14, 1.5, 2.9), wall, move(U / 2 - 0.07, 0, 1.45)).add(boxG(U, 0.1, 2.8), slab, move(0, 0, 1.45)); });
      if (awning) { p.add(new THREE.BoxGeometry(U - 1, 0.1, 5), mat('awning', () => paint('#8f979a', { skin: 'logam', rough: 0.5, metal: 0.4 })), move(0, 2.86, 7.7, 0, 0.05)); for (const s of [-1, 1]) p.add(boxG(0.1, 2.7, 0.1), steel(), move(s * (U / 2 - 0.65), 0, 10)); }
      p.add(boxG(1.3, 1.35, 0.24), wall, move(U / 2 - 0.72, 0, 10.4)).add(boxG(0.36, 1.7, 0.36), white(), move(U / 2 - 1.42, 0, 10.4)).add(boxG(0.36, 1.7, 0.36), white(), move(-U / 2 + 0.2, 0, 10.4));
      if (r() > 0.4) p.add(tubeG(0.28, 0.36, 0.5, 10), timber, move(2.5, 0.16, 9.5)).add(new THREE.IcosahedronGeometry(0.55, 1), mat('pasu', () => paint('#55743a', { rough: 0.95 })), move(2.5, 1.05, 9.5));
      if (r() > 0.6) p.add(tubeG(0.55, 0.55, 1.1, 14), mat('tangki', () => paint('#c9c6bd', { rough: 0.6 })), move(1.5, 8.2, -1.2));
      for (const s of [0, Math.PI]) p.at(move(0, 8.5, 0, s, Math.atan2(2.3, 6)), () => { const len = Math.hypot(2.3, 6.2); p.add(boxG(U, 0.13, len), roof, move(0, -0.1, len / 2)); for (let k = 0; k < 14; k++) p.add(boxG(0.13, 0.08, len), roof, move(-U / 2 + 0.24 + k * 0.47, 0.03, len / 2)); });
      p.add(boxG(U, 0.2, 0.4), roof, move(0, 8.45, 0));
    });
  }
  for (const s of [-1, 1]) p.add(new THREE.ExtrudeGeometry(new THREE.Shape(V2([[-5, 0], [5, 0], [0, 2.1]])), { depth: 0.2, bevelEnabled: false }), mat('teresWall0', () => paint(walls[0], { skin: 'plaster', rough: 0.9 })), move(s * (n * U / 2 - 0.1) - 0.1, 6.25, 0, Math.PI / 2));
  return p.build();
}
/** Windows with their lights on: bangunan(..., { malam: true }); malamU.value = how bright (0 = day). */
export const malamU = { value: 1 };
const NYALA = {
  kaca: 'if (abs(oN.y) < .5) { float u = abs(oN.x) > abs(oN.z) ? oP.z : oP.x; vec2 c = vec2(u / 1.6, oP.y / 3.7), f = fract(c), k = floor(c); float r1 = n_h(floor(k / vec2(4., 1.)) + 5.), r2 = n_h(k + 11.); float on = step(.84, r1) * step(.25, r2) * step(f.x, .9) * step(f.y, .78); totalEmissiveRadiance += mix(vec3(1., .70, .36), vec3(.62, .80, 1.), step(.55, n_h(floor(k / vec2(4., 1.)) + 31.))) * on * (.35 + .5 * r2) * malamK; }',
  pangsa: 'if (abs(oN.y) < .5) { float u = abs(oN.x) > abs(oN.z) ? oP.z : oP.x; vec2 c = vec2(u / 3.6, oP.y / 3.1), f = fract(c), k = floor(c); float w = step(.2, f.x) * step(f.x, .72) * step(.32, f.y) * step(f.y, .82), r2 = n_h(k + 17.); totalEmissiveRadiance += mix(vec3(1., .66, .32), vec3(.75, .88, 1.), step(.7, n_h(k + 41.))) * w * step(.84, r2) * (.3 + 2.4 * (r2 - .84)) * malamK; }',
};
const FACADE = { // windows drawn from the shape of the building itself
  kaca: `if (abs(oN.y) < .5) { float u = abs(oN.x) > abs(oN.z) ? oP.z : oP.x; vec2 c = vec2(u / 1.6, oP.y / 3.7), f = fract(c); float line = max(step(.93, f.x), step(.8, f.y)); float lit = n_h(floor(c) + 3.); diffuseColor.rgb = mix(diffuseColor.rgb * (.55 + .6 * lit), vec3(.62, .66, .68), line * .7); }`,
  pangsa: `if (abs(oN.y) < .5) { float u = abs(oN.x) > abs(oN.z) ? oP.z : oP.x; vec2 c = vec2(u / 3.6, oP.y / 3.1), f = fract(c); float w = step(.2, f.x) * step(f.x, .72) * step(.32, f.y) * step(f.y, .82); float lit = n_h(floor(c)); diffuseColor.rgb = mix(diffuseColor.rgb * (1. - .3 * step(.94, f.y)), vec3(.07, .1, .13) + .1 * lit, w * .92); }`,
};
/** A tower block. style 'kaca' (glass office) or 'pangsa' (flats). */
export function bangunan(w, d, h, { style = 'kaca', hex = '#5f7f92', seed = 1, malam = false } = {}) {
  const r = random(seed), p = new Parts(), key = style + hex + (malam ? 'm' : ''), wall = mat(key, () => paint(hex, { rough: style === 'kaca' ? 0.18 : 0.9, metal: style === 'kaca' ? 0.35 : 0, extra: FACADE[style] + (malam ? NYALA[style] : ''), ...(malam ? { extraPars: 'uniform float malamK;', uniforms: { malamK: malamU } } : {}) }));
  p.add(boxG(w, h, d), wall).add(boxG(w + 5, 7, d + 5), concrete());
  if (style === 'kaca') { p.add(boxG(w * 0.72, h * 0.12, d * 0.72), wall, move(0, h, 0)); if (r() > 0.4) p.add(tubeG(0.5, 0.1, h * 0.16, 8), steel(), move(0, h * 1.12, 0)); for (const x of [-1, 1]) for (const z of [-1, 1]) p.add(boxG(0.9, h + 1, 0.9), white(), move(x * w / 2, 0, z * d / 2)); }
  else { for (const s of [-1, 1]) for (let y = 9; y < h - 2; y += 3.1) p.add(boxG(w * 0.86, 0.95, 0.9), white(), move(0, y, s * (d / 2 + 0.4))); p.add(boxG(w * 0.3, 3.4, d * 0.6), concrete(), move(0, h, 0)).add(boxG(w + 0.8, 0.6, d + 0.8), white(), move(0, h, 0)); }
  return p.build();
}
