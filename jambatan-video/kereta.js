// The car we follow: a small hatchback whose roof can be sliced off, with a driver who nods off and wakes up. Front towards -x.
import { THREE, paint, Parts, move, boxG, tubeG, scene, put, mix, clamp, ramp } from 'dron';
import { f } from './dunia.js';
export const belah = { value: 2 };            // everything of the shell above this height is cut away
const curve = (list) => (x) => { let i = 0; while (i < list.length - 2 && x > list[i + 1][0]) i++; const [a, b] = [list[i], list[i + 1]], k = clamp((x - a[0]) / (b[0] - a[0])), m = (j) => (j <= 0 || j >= list.length - 1 ? 0 : (list[j + 1][1] - list[j - 1][1]) / (list[j + 1][0] - list[j - 1][0])), h = b[0] - a[0], k2 = k * k, k3 = k2 * k; return (2 * k3 - 3 * k2 + 1) * a[1] + (k3 - 2 * k2 + k) * h * m(i) + (3 * k2 - 2 * k3) * b[1] + (k3 - k2) * h * m(i + 1); };
const top = curve([[-1.96, 0.62], [-1.9, 0.78], [-1.6, 0.93], [-1.02, 1.04], [-0.62, 1.24], [-0.2, 1.43], [0.25, 1.505], [0.9, 1.5], [1.4, 1.435], [1.62, 1.34], [1.82, 1.03], [1.9, 0.9], [1.96, 0.66]]);
const wide = curve([[-1.96, 0.56], [-1.88, 0.7], [-1.6, 0.81], [-1.1, 0.855], [0, 0.868], [1.1, 0.862], [1.6, 0.83], [1.86, 0.765], [1.96, 0.66]]), roofW = curve([[-1.96, 0.45], [-1.6, 0.68], [-1.02, 0.7], [-0.2, 0.575], [0.6, 0.59], [1.4, 0.57], [1.7, 0.58], [1.9, 0.62], [1.96, 0.56]]), under = curve([[-1.96, 0.36], [-1.8, 0.22], [1.7, 0.24], [1.96, 0.42]]);
function shell() {
  const xs = Array.from({ length: 97 }, (_, i) => { const k = i / 48 - 1; return Math.sign(k) * (1 - (1 - Math.abs(k)) ** 1.25) * 1.96; }), P = [], I = []; let n = 0;
  for (const x of xs) {
    const w = wide(x), t = top(x), b = under(x), belt = Math.min(0.97 + 0.03 * x, t - 0.03), r = roofW(x), half = [[0, b], [w * 0.7, b], [w * 0.94, mix(b, belt, 0.1)], [w * 0.995, mix(b, belt, 0.33)], [w, mix(b, belt, 0.56)], [w * 0.985, mix(b, belt, 0.82)], [w * 0.955, belt], [mix(w * 0.94, r, 0.55), mix(belt, t, 0.52)], [r, t - 0.05 * clamp((t - belt) * 4, 0.3, 1)], [r * 0.72, t - 0.008], [0, t + 0.012]];
    const c = new THREE.CatmullRomCurve3([...half, ...half.slice(1, -1).reverse().map(([z, y]) => [-z, y])].map(([z, y]) => new THREE.Vector3(x, y, z)), true, 'catmullrom', 0.35).getPoints(88); n = c.length; for (const p of c) P.push(p.x, p.y, p.z);
  }
  for (let j = 0; j < xs.length - 1; j++) for (let i = 0; i < n - 1; i++) { const a = j * n + i, b = a + n; I.push(a, b, a + 1, a + 1, b, b + 1); }
  for (const j of [0, xs.length - 1]) { const o = P.length / 3; P.push(xs[j], j ? 0.66 : 0.52, 0); for (let i = 0; i < n - 1; i++) j ? I.push(o, j * n + i + 1, j * n + i) : I.push(o, i, i + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return g;
}
export const brek = { value: 0 };
const PILLAR = 'float seg(vec2 p, vec2 a, vec2 b){ vec2 d = b - a; return length(p - a - d * clamp(dot(p - a, d) / dot(d, d), 0., 1.)); }';
const cat = paint('#a81f1b', { rough: 0.22, metal: 0.25, side: THREE.DoubleSide, envMapIntensity: 1.3, uniforms: { belah, brek }, extraPars: `uniform float belah, brek; ${PILLAR}`, extra: `
  float X = oP.x, Y = oP.y, Z = abs(oP.z); if (Y > belah && X > -.99) discard; for (int i = -1; i <= 1; i += 2) { vec2 wc = vec2(X - float(i) * 1.225, Y - .305); if (length(wc) < .355 && Z > .52) discard; }
  float side0 = step(.45, abs(oN.z)), belt = .995 + .03 * X, g = 0.; vec2 s2 = vec2(X, Y);
  float roofL = X < -.2 ? mix(1.03, 1.375, clamp((X + 1.) / .8, 0., 1.)) : X > 1.3 ? mix(1.385, 1.12, clamp((X - 1.3) / .42, 0., 1.)) : 1.385 + .03 * smoothstep(-.2, .2, X) * (1. - smoothstep(1., 1.3, X));
  if (Z > .5) { g = smoothstep(belt, belt + .012, Y) * (1. - smoothstep(roofL - .012, roofL, Y)) * step(-.86, X) * step(X, 1.6); g *= smoothstep(.028, .04, abs(X - .16 - (Y - 1.) * .05)) * smoothstep(.02, .03, abs(X - 1.14)); }
  float ws = step(Z, mix(.70, .52, clamp((X + 1.) / .8, 0., 1.))) * smoothstep(-.985, -.965, X) * (1. - smoothstep(-.27, -.25, X)) * step(.96, Y), rw = step(Z, .56) * step(1.56, X) * smoothstep(1.045, 1.06, Y) * (1. - smoothstep(1.335, 1.35, Y)); g = max(g, max(ws, rw));
  vec3 c = diffuseColor.rgb; float gl0 = .22, line = 1.;
  line = min(line, smoothstep(.004, .011, abs(X - .17)) + step(belt, Y) + step(Y, .3)); line = min(line, smoothstep(.004, .011, abs(X + .86)) + step(belt, Y) + step(Y, .3)); line = min(line, smoothstep(.004, .011, abs(X - 1.1)) + step(belt, Y) + step(Y, .45)); if (Z < .6) line = 1.;
  if (X > 1.5) line = min(line, smoothstep(.004, .012, abs(Y - .56)) + step(.62, Z)); if (X > 1.5) line = min(line, smoothstep(.004, .012, abs(Z - .62)) + step(Y, .56) + step(1.36, Y));
  c *= mix(.12, 1., line); if (Y < .34) { c = vec3(.025); gl0 = .7; }
  vec3 up = vec3(0.); if (X > 1.62 && Z > .53 && Y > .74 && Y < 1.03) { c = vec3(.32, .012, .01); gl0 = .12; float rib = .6 + .4 * smoothstep(.2, .3, abs(fract(Y * 18.) - .5)); up = vec3(1.1, .05, .03) * (.35 + 2.6 * brek) * rib * smoothstep(.53, .57, Z); }
  if (X > 1.8 && Z < .27 && Y > .60 && Y < .715) { c = vec3(.02); gl0 = .4; if (Z < .245 && Y > .618 && Y < .697) c = vec3(.055); } if (X < -1.55 && Z > .4 && Y > .66 && Y < .84) { c = vec3(.8); gl0 = .1; up = vec3(.6, .58, .5); }
  if (g > .5) { c = vec3(.012, .016, .02); gl0 = .05; } if (!gl_FrontFacing) { c = vec3(.035, .036, .04); gl0 = .8; up = vec3(0.); }
  diffuseColor.rgb = c; totalEmissiveRadiance += up;`, extraRough: 'roughnessFactor = gl0;' });
const kain = 'float w0 = sin(oP.x * 420.) * sin((oP.y + oP.z) * 420.); diffuseColor.rgb *= .92 + .035 * w0 + .26 * (n_f(oP.xy * 7. + oP.z * 6.) - .35);';
const dark = paint('#2b2a29', { rough: 0.8, envMapIntensity: 0.5 }), seatM = paint('#5a5147', { rough: 0.95, envMapIntensity: 0.4, extra: kain }), tyre = paint('#141516', { rough: 0.85 }), rim = paint('#c3c7ca', { rough: 0.25, metal: 0.85 }), dash = paint('#2a2826', { rough: 0.7, envMapIntensity: 0.45, extra: 'diffuseColor.rgb *= .85 + .3 * n_v(oP.xz * 60.);' }), skin = paint('#a9744f', { rough: 0.62, extra: 'diffuseColor.rgb *= .9 + .2 * n_f(oP.xy * 24.);' }), hair = paint('#1a1512', { rough: 0.72, extra: 'float st = n_f(vec2(atan(oP.z, oP.x) * 26., oP.y * 14.)); diffuseColor.rgb *= .35 + 1.7 * st; sk.x = st * .012;' }), shirt = paint('#7d8a86', { rough: 0.95, envMapIntensity: 0.4, extra: kain }), screen = paint('#10202a', { rough: 0.2, emissive: '#5fb0d6', emissiveIntensity: 0.35 });
const pill = (r, len) => new THREE.CapsuleGeometry(r, len, 8, 18), ball = (r, x = 1, y = 1, z = 1) => new THREE.SphereGeometry(r, 28, 20).scale(x, y, z);
const limb = (p, a, b, r0, r1, mat) => { const A = new THREE.Vector3(...a), d = new THREE.Vector3(...b).sub(A), q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize()); p.add(tubeG(r0, r1, d.length(), 16), mat, new THREE.Matrix4().compose(A, q, new THREE.Vector3(1, 1, 1))); p.add(ball(r0 * 1.01), mat, move(...a)).add(ball(r1 * 1.01), mat, move(...b)); };

export const kereta = put(new THREE.Group()); kereta.userData.skip = true;
const DZ = -0.36, wheels = [];
{
  const body = new THREE.Mesh(shell(), cat); kereta.add(body);
  const p = new Parts();
  p.add(boxG(3.3, 0.06, 1.42), dark, move(0, 0.27, 0)).add(boxG(0.5, 0.36, 1.46), dash, move(-0.93, 0.62, 0)).add(new THREE.CylinderGeometry(0.13, 0.13, 1.44, 20).rotateX(Math.PI / 2), dash, move(-0.76, 0.93, 0)).add(boxG(0.03, 0.15, 0.27), screen, move(-0.665, 0.86, 0)).add(boxG(0.7, 0.2, 0.2), dark, move(-0.2, 0.3, 0)).add(boxG(0.05, 0.2, 0.05), dark, move(-0.36, 0.5, 0));
  for (const s of [-1, 1]) p.add(boxG(2.3, 0.62, 0.05), dark, move(0.1, 0.32, s * 0.79)).add(boxG(0.75, 0.05, 0.07), seatM, move(-0.1, 0.74, s * 0.75));
  const seat = (x, z, w) => { p.add(new THREE.BoxGeometry(0.5, 0.17, w, 6, 3, 6), seatM, move(x, 0.44, z)).at(move(x + 0.25, 0.48, z, 0, 0, -0.24), () => { p.add(pill(0.1, w - 0.2).rotateX(Math.PI / 2).scale(0.75, 1, 1), seatM, move(0, 0.56, 0)).add(boxG(0.14, 0.56, w - 0.04), seatM); for (const e of [-1, 1]) p.add(pill(0.055, 0.4), seatM, move(-0.05, 0.3, e * (w / 2 - 0.05))); }); };
  seat(-0.14, DZ, 0.5); seat(-0.14, -DZ, 0.5); seat(0.82, 0, 1.3); for (const z of [DZ, -DZ]) p.at(move(0.11, 0.48, z, 0, 0, -0.24), () => p.add(pill(0.075, 0.14).rotateX(Math.PI / 2).scale(0.65, 1.25, 1), seatM, move(0.02, 0.76, 0)).add(boxG(0.02, 0.2, 0.02), rim, move(0.02, 0.6, -0.06)).add(boxG(0.02, 0.2, 0.02), rim, move(0.02, 0.6, 0.06)));
  for (const s of [-1, 1]) p.add(new THREE.CapsuleGeometry(0.062, 0.1, 10, 24).rotateX(Math.PI / 2).scale(0.72, 1, 1), cat2(), move(-0.62, 1.0, s * 0.95)).add(new THREE.CapsuleGeometry(0.05, 0.095, 6, 20).rotateX(Math.PI / 2).scale(0.2, 1, 1), rim, move(-0.572, 1.0, s * 0.95)).rod([-0.62, 1.0, s * 0.82], [-0.62, 1.02, s * 0.92], 0.04, dark);
  // body of the driver
  p.add(pill(0.15, 0.3).scale(0.78, 1, 1.18), shirt, move(-0.02, 0.76, DZ, 0, 0, -0.14)).add(pill(0.075, 0.28).rotateX(Math.PI / 2), shirt, move(-0.005, 0.985, DZ)).add(tubeG(0.055, 0.052, 0.12, 14), skin, move(-0.015, 1.02, DZ)).add(new THREE.TorusGeometry(0.06, 0.016, 10, 24).rotateX(Math.PI / 2), shirt, move(-0.012, 1.055, DZ, 0, 0, -0.12)); limb(p, [-0.05, 0.55, DZ - 0.1], [-0.5, 0.6, DZ - 0.12], 0.085, 0.07, dark); limb(p, [-0.05, 0.55, DZ + 0.1], [-0.5, 0.6, DZ + 0.12], 0.085, 0.07, dark);
  kereta.add(p.build());
  for (const x of [-1.225, 1.225]) for (const s of [-1, 1]) { const w = new Parts(); w.add(new THREE.TorusGeometry(0.235, 0.075, 16, 40).scale(1, 1, 1.35), tyre).add(new THREE.CylinderGeometry(0.2, 0.2, 0.12, 32).rotateX(Math.PI / 2), dark).add(new THREE.TorusGeometry(0.19, 0.016, 8, 36), rim, move(0, 0, s * 0.085)); for (let i = 0; i < 5; i++) w.at(move(0, 0, s * 0.075, 0, 0, i * Math.PI * 0.4), () => w.add(boxG(0.045, 0.19, 0.03), rim)); w.add(ball(0.045, 1, 1, 0.5), rim, move(0, 0, s * 0.09)); const o = w.build(); o.position.set(x, 0.305, s * 0.735); o.rotation.order = 'YXZ'; kereta.add(o); wheels.push(o); }
}
function cat2() { return (cat2.m ??= paint('#a81f1b', { rough: 0.25, metal: 0.25 })); }
// head, wheel and arms move
const kepala = new THREE.Group(); kepala.position.set(-0.02, 1.13, DZ); kereta.add(kepala);
{ const p = new Parts(); p.add(ball(0.09, 1.02, 1.28, 0.84), skin, move(-0.02, 0.09, 0)).add(tubeG(0.055, 0.05, 0.12, 18), skin, move(0.012, -0.07, 0)); { const h = new THREE.SphereGeometry(0.1, 90, 70), v = h.attributes.position, r = (a, b) => Math.sin(a * 41 + 3 * Math.sin(b * 23)) * Math.sin(b * 31 + a * 7); for (let i = 0; i < v.count; i++) { const x = v.getX(i), y = v.getY(i), z = v.getZ(i), n = 1 + 0.014 * r(Math.atan2(z, x), y * 10), low = y < -0.02 ? 1 - 0.32 * Math.min(1, (-0.02 - y) / 0.08) : 1; v.setXYZ(i, x * n * low, y * n * 1.05, z * n * 0.93 * low); } h.computeVertexNormals(); p.add(h, hair, move(0.006, 0.122, 0)); } p.add(ball(0.026, 1, 1.4, 0.5), skin, move(0, 0.085, 0.082)).add(ball(0.03, 1, 1.4, 0.6), skin, move(0, 0.09, -0.086)); kepala.add(p.build()); }
const stereng = new THREE.Group(); stereng.position.set(-0.53, 0.93, DZ); stereng.rotation.z = -0.42; kereta.add(stereng); const roda = new THREE.Group(); stereng.add(roda);
{ const p = new Parts(); p.add(new THREE.TorusGeometry(0.178, 0.0155, 12, 48).rotateY(Math.PI / 2), dark).add(ball(0.055, 0.5, 1, 1), dark); for (const a of [0, 2.1, 4.2]) p.at(move(0, 0, 0, 0, a + Math.PI), () => p.add(boxG(0.016, 0.17, 0.03), dark)); roda.add(p.build()); }
const arms = [-1, 1].map((s) => { const u = new THREE.Mesh(pill(0.047, 0.2), shirt), l = new THREE.Mesh(pill(0.038, 0.19), shirt), h = new THREE.Mesh(ball(0.046, 1.05, 0.95, 0.8), skin); kereta.add(u, l, h); return { s, u, l, h }; });
const UP = new THREE.Vector3(0, 1, 0), between = (m, a, b, len) => { const d = b.clone().sub(a), L = d.length(); m.position.copy(a).add(b).multiplyScalar(0.5); m.quaternion.setFromUnitVectors(UP, d.normalize()); m.scale.y = L / len; };
kereta.traverse((o) => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; o.raycast = () => {}; } });
/** steer: angle of the steering wheel; nod 0..1 head falls; roll: distance travelled */
export function pandu({ steer = 0, nod = 0, roll = 0, tilt = 0 }) {
  roda.rotation.x = steer; kepala.rotation.set(nod * 0.28, 0, nod * 0.85); kepala.position.x = -0.02 - nod * 0.05; kepala.position.y = 1.13 - nod * 0.03; wheels.forEach((w, i) => { w.rotation.z = roll / 0.31; w.rotation.y = i < 2 ? steer * 0.2 : 0; });
  for (const { s, u, l, h } of arms) { const a = steer + s * (1.15 - nod * 0.25), hand = new THREE.Vector3(0, Math.cos(a) * 0.178, Math.sin(a) * 0.178).applyEuler(stereng.rotation).add(stereng.position), sh = new THREE.Vector3(-0.01, 0.975, DZ + s * 0.185), el = sh.clone().lerp(hand, 0.5).add(new THREE.Vector3(0.05, -0.13, s * 0.075)); between(u, sh, el, 0.29); between(l, el, hand, 0.26); h.position.copy(hand); }
}
pandu({});
