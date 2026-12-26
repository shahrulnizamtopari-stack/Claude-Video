// The Second Penang Bridge: concrete viaducts with 55 m spans and a cable-stayed middle (117.5 + 240 + 117.5 m, H-shaped towers, 30 m over the water).
// It is modelled straight along x; `lentur` (0..1) bends the whole thing into its S on the graphics card, so it can be straightened and bent back in front of the camera.
import { THREE, foto, paint, surface, Parts, move, boxG, tubeG, scene, mix, clamp, ramp, random, camera } from 'dron';
import { tex, HALF, f } from './dunia.js';

export const lentur = { value: 1 }, garis = { value: 0 }, garisHex = { value: new THREE.Color('#ff8c1a') };
const A = 150, K = 2 * Math.PI / 1500, U0 = 240;
export const S1 = (x) => { const u = Math.abs(x), w = ramp(u, U0, 620) * (1 - ramp(u, 2150, 2560)); return Math.sign(x) * A * w * Math.sin(K * (u - U0)); };
/** A point of the bridge: x along it, z across it -> where that is in the world, and the heading. */
export function jalan(x, z = 0, k = lentur.value) { const a = Math.atan(k * (S1(x + 1) - S1(x - 1)) / 2); return { x: x - Math.sin(a) * z, z: k * S1(x) + Math.cos(a) * z, turn: a }; }
export const BENT_GLSL = `uniform float lentur; float bS(float x){ float u = abs(x), w = smoothstep(${f(U0)}, 620., u) * (1. - smoothstep(2150., 2560., u)); return sign(x) * ${f(A)} * w * sin(${K.toFixed(8)} * (u - ${f(U0)})); }`;
const warp = { uniforms: { lentur }, pars: `uniform float lentur; float bS(float x){ float u = abs(x), w = smoothstep(${f(U0)}, 620., u) * (1. - smoothstep(2150., 2560., u)); return sign(x) * ${f(A)} * w * sin(${K.toFixed(8)} * (u - ${f(U0)})); }`,
  code: 'float bx = p.x, sl = lentur * (bS(bx + 1.) - bS(bx - 1.)) * .5, bc = 1. / sqrt(1. + sl * sl), bs = sl * bc; turn = mat3(bc, 0., bs, 0., 1., 0., -bs, 0., bc); p = vec3(bx - bs * p.z, p.y, lentur * bS(bx) + bc * p.z);' };
const deepMat = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking }); deepMat.onBeforeCompile = (s) => { s.uniforms.lentur = lentur; s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\n${warp.pars}`).replace('#include <begin_vertex>', `vec3 p = position; mat3 turn = mat3(1.); ${warp.code} vec3 transformed = p;`); };

export const MAIN = 237.5, PYLON = 120, SPAN = 55, LOW = 9.6, HIGH = 33.2;
/** Height of the road. */
export const roadY = (x) => mix(LOW, HIGH, 1 - ramp(Math.abs(x), 262, 1080)) - 4.6 * ramp(Math.abs(x), HALF - 260, HALF + 60);
const N_SIDE = Math.floor((HALF + 40 - MAIN) / SPAN);

// ---------------------------------------------------------------- materials
const stain = 'float drip = smoothstep(.42, .8, n_f(vec2(oP.x * .9 + oP.z * .7, oP.y * .09))) * step(abs(oN.y), .7); diffuseColor.rgb *= 1. - .30 * drip; diffuseColor.rgb *= vec3(1.02, 1., .955);';
export const konkrit = foto(tex.konkrit, { size: 5, second: 23, bump: 0.5, gain: 1.55, rough: 0.9, warp, extra: `${stain} float sj = abs(fract(oP.x / 3.44) - .5); if (abs(oP.x) > 237.) diffuseColor.rgb *= 1. - .4 * smoothstep(.492, .4985, sj) * step(abs(oN.x), .6); float wet = smoothstep(3.4, 1.2, oP.y + n_f(oP.xz * .7) * 1.6); diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(.34, .37, .30), wet);` });
const MARK = `float az = abs(oP.z), W1 = fwidth(az) * .7 + .001; float ln = 0.; ln = max(ln, 1. - smoothstep(.075, .075 + W1, abs(az - 2.75))); ln = max(ln, 1. - smoothstep(.075, .075 + W1, abs(az - 10.15))); ln = max(ln, 1. - smoothstep(.075, .075 + W1, abs(az - 12.35))); ln = max(ln, (1. - smoothstep(.065, .065 + W1, abs(az - 6.45))) * smoothstep(.0, .02, fract(oP.x / 12.) ) * (1. - smoothstep(.375, .395, fract(oP.x / 12.))));`;
export const aspal = foto(tex.aspal, { size: 4.2, second: 19, bump: 0.55, gain: 0.78, rough: 0.92, warp, uniforms: { garis, garisHex }, extraPars: 'uniform float garis; uniform vec3 garisHex;', extra: `${MARK} float track = 0.; for (int i = 0; i < 2; i++) { float c0 = i == 0 ? 4.6 : 8.3; track += exp(-pow((abs(az - c0) - .78) / .34, 2.)); } diffuseColor.rgb *= 1. - .16 * track; diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.80, .80, .77) * (.82 + .3 * n_f(oP.xz * 6.)), ln * (.8 + .2 * n_f(oP.xz * 2.)));
  float lit = garis * (1. - smoothstep(.12, .34, min(abs(az - 2.75), abs(az - 10.15)))); diffuseColor.rgb = mix(diffuseColor.rgb, garisHex, lit * .8); totalEmissiveRadiance += garisHex * lit * 1.8;` });
export const besi = paint('#b9bec0', { skin: 'logam', rough: 0.38, metal: 0.7, warp }), cat = paint('#e9e7df', { rough: 0.55, warp, extra: stain }), kabel = paint('#eceae2', { rough: 0.35, metal: 0.1, warp }), getahKecil = paint('#1d1e20', { rough: 0.7, warp }), mata = surface('#fff2d8', { rough: 0.3, warp, emissive: '#ffe1ae', emissiveIntensity: 0.25 });

// ---------------------------------------------------------------- geometry
const flat = (P) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.computeVertexNormals(); return g; };
/** Pull a closed outline [[z, y], ...] (counter-clockwise seen from +x) along the bridge, following the road. */
function sweep(ring, x0, x1, n, { y = roadY, caps = false } = {}) {
  const P = [], m = ring.length, at = (x, [z, h]) => [x, y(x) + h, z];
  for (let i = 0; i < n; i++) { const a = mix(x0, x1, i / n), b = mix(x0, x1, (i + 1) / n); for (let j = 0; j < m; j++) { const p = ring[j], q = ring[(j + 1) % m]; P.push(...at(a, p), ...at(a, q), ...at(b, q), ...at(a, p), ...at(b, q), ...at(b, p)); } }
  if (caps) for (const [x, s] of [[x0, -1], [x1, 1]]) for (let j = 1; j < m - 1; j++) P.push(...at(x, ring[0]), ...at(x, ring[s > 0 ? j : j + 1]), ...at(x, ring[s > 0 ? j + 1 : j]));
  return flat(P);
}
const shift = (ring, dz, flip = 1) => { const r = ring.map(([z, y]) => [z * flip + dz, y]); return flip < 0 ? r.reverse() : r; };
const BOX = [[-7.05, -0.28], [-7.05, -0.02], [7.05, -0.02], [7.05, -0.28], [3.9, -0.62], [2.9, -3.15], [-2.9, -3.15], [-3.9, -0.62]].reverse().map(([z, y]) => [-z, y]).reverse();
const area = (r) => r.reduce((s, [z, y], i) => { const [z2, y2] = r[(i + 1) % r.length]; return s + z * y2 - z2 * y; }, 0);
const ccw = (r) => (area(r) > 0 ? r.slice().reverse() : r);   // outward faces for sweep()
const PARA = [[-0.24, -0.02], [-0.24, 0.12], [-0.1, 0.42], [-0.08, 0.86], [0.12, 0.86], [0.14, -0.02]];
export const DECK = 8.6;
const root = new THREE.Group(); scene.add(root); const parts = [];
function finish(p, x0, x1, reach) {
  const g = p.build(); g.traverse((c) => { if (c.isMesh) { c.customDepthMaterial = deepMat; c.geometry.boundingSphere = new THREE.Sphere(new THREE.Vector3((x0 + x1) / 2, 30, 0), Math.abs(x1 - x0) / 2 + 190); c.userData.skip = true; c.raycast = () => {}; } }); g.userData.skip = true;
  root.add(g); parts.push({ g, x: (x0 + x1) / 2, reach }); return g;
}
const tiang = (p, x, z, r, y0, y1, mat, n = 14) => p.add(tubeG(r, r, y1 - y0, n), mat, move(x, y0, z));

export const HERO = -MAIN - SPAN * 2;                       // the pier with the rubber bearings (own model, in getah.js)
for (const side of [-1, 1]) for (let c = 0; c < N_SIDE; c += 5) {
  const p = new Parts(), d = new Parts(), n1 = Math.min(N_SIDE, c + 5), X = (k) => side * (MAIN + k * SPAN), x0 = X(c), x1 = X(n1), [a, b] = x0 < x1 ? [x0, x1] : [x1, x0], seg = (n1 - c) * 5;
  for (const s of [-1, 1]) {
    p.add(sweep(ccw(shift(BOX, s * DECK)), a, b, seg, { caps: true }), konkrit).add(sweep(ccw([[s * DECK - 6.8, 0], [s * DECK + 6.8, 0], [s * DECK + 6.8, 0.05], [s * DECK - 6.8, 0.05]]), a, b, seg), aspal);
    for (const e of [-1, 1]) { p.add(sweep(ccw(shift(PARA, s * DECK + e * 6.92, e)), a, b, seg), cat); d.add(sweep(ccw([[-0.05, 1.12], [0.05, 1.12], [0.05, 1.2], [-0.05, 1.2]].map(([z, y]) => [z + s * DECK + e * 6.92, y])), a, b, seg), besi); for (let x = a + 1; x < b; x += 2.5) d.add(boxG(0.07, 0.3, 0.07), besi, move(x, roadY(x) + 0.84, s * DECK + e * 6.92)); }
  }
  for (let k = c + (side > 0 && c === 0 ? 0 : 0); k <= n1 - (n1 === N_SIDE ? 0 : 1); k++) {
    const x = X(k), y = roadY(x); if (Math.abs(x) > HALF + 30) continue; if (k > 0 && Math.abs(x - HERO) > 1) pier(p, x, y);
  }
  for (let k = c; k < n1; k++) { const x = X(k + 0.5), y = roadY(x); lampu(d, x, y); }
  finish(p, a, b, 1e9); finish(d, a, b, 900);
}
function pier(p, x, y) {
  for (const s of [-1, 1]) { const top = y - 3.6; p.add(new THREE.CylinderGeometry(1.5, 1.35, top - 2.4, 20).scale(0.95, 1, 1.7).translate(0, (top + 2.4) / 2, 0), konkrit, move(x, 0, s * DECK)); p.add(boxG(3.1, 1.3, 7.4), konkrit, move(x, top - 1.3, s * DECK)); for (const e of [-1, 1]) for (const g of [-0.8, 0.8]) p.add(boxG(0.95, 0.42, 0.95), getahKecil, move(x + g, top, s * DECK + e * 2.1)); }
  p.add(boxG(7.5, 2.3, 27), konkrit, move(x, 0.3, 0)); for (const a of [-2.4, 2.4]) for (let i = 0; i < 7; i++) tiang(p, x + a, -11.4 + i * 3.8, 0.55, -14, 0.5, konkrit, 10);
}
function lampu(p, x, y) { p.add(tubeG(0.16, 0.09, 11.5, 8), besi, move(x, y - 0.5, 0)).add(boxG(1.2, 0.4, 3.6), konkrit, move(x, y - 0.75, 0)); for (const s of [-1, 1]) { p.rod([x, y + 10.9, 0], [x, y + 11.5, s * 3.1], 0.1, besi).add(boxG(0.34, 0.12, 1.1), besi, move(x, y + 11.45, s * 3.5)).add(boxG(0.26, 0.03, 0.8), mata, move(x, y + 11.42, s * 3.5)); } }

// ---------------------------------------------------------------- the cable-stayed middle
export const TOP = 97, CAP = 4.2;
{
  const p = new Parts(), d = new Parts(), n = 48;
  p.add(sweep(ccw([[-17.3, -0.3], [-17.3, -0.02], [17.3, -0.02], [17.3, -0.3]]), -MAIN, MAIN, n, { caps: true }), konkrit);
  for (const s of [-1, 1]) {
    p.add(sweep(ccw([[s * 16.4 - 0.95, -2.55], [s * 16.4 - 0.95, -0.28], [s * 16.4 + 0.95, -0.28], [s * 16.4 + 0.95, -2.55]]), -MAIN, MAIN, n, { caps: true }), konkrit).add(sweep(ccw([[s * DECK - 6.8, 0], [s * DECK + 6.8, 0], [s * DECK + 6.8, 0.05], [s * DECK - 6.8, 0.05]]), -MAIN, MAIN, n), aspal);
    for (const e of [-1, 1]) { p.add(sweep(ccw(shift(PARA, s * DECK + e * 6.92, e)), -MAIN, MAIN, n), cat); d.add(sweep(ccw([[-0.05, 1.12], [0.05, 1.12], [0.05, 1.2], [-0.05, 1.2]].map(([z, y]) => [z + s * DECK + e * 6.92, y])), -MAIN, MAIN, n), besi); for (let x = -MAIN + 1; x < MAIN; x += 2.5) d.add(boxG(0.07, 0.3, 0.07), besi, move(x, roadY(x) + 0.84, s * DECK + e * 6.92)); }
  }
  for (let x = -MAIN + 4; x < MAIN; x += 8) p.add(boxG(0.42, 1.9, 31), konkrit, move(x, HIGH - 2.2, 0));
  for (let x = -200; x <= 200; x += 40) lampu(d, x, HIGH);
  for (const px of [-PYLON, PYLON]) {
    for (const s of [-1, 1]) {   // legs of the H: a little slimmer to the top, edges cut off
      const leg = (y0, y1, w0, w1, d0, d1) => { const q = (y, w, e) => { const c = 0.45; return [[-w + c, -e], [w - c, -e], [w, -e + c], [w, e - c], [w - c, e], [-w + c, e], [-w, e - c], [-w, -e + c]].map(([x, z]) => [px + x, y, s * 19.6 + z]); }, a = q(y0, w0, d0), b = q(y1, w1, d1), P = []; for (let i = 0; i < 8; i++) { const j = (i + 1) % 8; P.push(...a[i], ...b[i], ...b[j], ...a[i], ...b[j], ...a[j]); } for (let i = 1; i < 7; i++) P.push(...b[0], ...b[i + 1], ...b[i]); return flat(P); };
      p.add(leg(CAP, HIGH - 5.5, 3.5, 3.1, 2.3, 2.0), konkrit).add(leg(HIGH - 5.5, TOP, 3.1, 2.4, 2.0, 1.7), konkrit).add(boxG(3.4, 0.5, 2.4), konkrit, move(px, TOP, s * 19.6));
      for (const dir of [-1, 1]) for (let k = 0; k < 14; k++) { const x = px + dir * (9 + k * (dir * Math.sign(px) > 0 ? 7.9 : 7.95)), yT = 70 + k * 1.85; p.rod([x, HIGH - 0.2, s * 17.0], [px + dir * 1.6, yT, s * 18.6], 0.24, kabel).add(boxG(0.7, 1.1, 0.6), konkrit, move(x, HIGH - 0.1, s * 17.0)); }
    }
    p.add(boxG(5.2, 4, 38), konkrit, move(px, HIGH - 8, 0)).add(boxG(4.2, 4.4, 36), konkrit, move(px, 74, 0));
    p.add(boxG(19, 5, 52), konkrit, move(px, CAP - 5, 0));
    for (const e of [-1, 1]) for (let i = 0; i < 9; i++) p.add(boxG(0.7, 4, 1.6), getahKecil, move(px + e * 9.8, -0.4, -22 + i * 5.5));       // fenders
    for (const a of PILES_X()) for (const z of PILES_Z()) if (z < 20 || px > 0) tiang(p, px + a, z, 1.1, -16, 0, konkrit, 14);
  }
  for (const s of [-1, 1]) pier(p, s * MAIN, HIGH);
  finish(p, -MAIN, MAIN, 1e9); finish(d, -MAIN, MAIN, 900);
}
export function PILES_X() { return [-6.6, 0, 6.6]; }
export function PILES_Z() { return [-22, -15.7, -9.4, -3.1, 3.1, 9.4, 15.7, 22]; }
{ // approach banks on land
  const p = new Parts(); for (const [s, len] of [[-1, 420], [1, 3000]]) for (const z of [-DECK, DECK]) p.add(boxG(len, 3, 13.6), konkrit, move(s * (HALF + 2 + len / 2), 2.1, z)).add(boxG(len, 0.05, 13.4), aspal, move(s * (HALF + 2 + len / 2), 5.1, z)); finish(p, -HALF - 3100, HALF + 3100, 1e9);
}
/** Hide small parts far from the eye. */
export const kemas = () => parts.forEach(({ g, x, reach }) => { const q = jalan(x); g.visible = Math.hypot(q.x - camera.position.x, q.z - camera.position.z) < reach; });

// ---------------------------------------------------------------- the first bridge, far to the north
export const LAMA = -1750, LAMAX = -1230;
{
  const c = paint('#cfc9bb', { skin: 'plaster', rough: 0.9 }), dark = paint('#7f8286', { rough: 0.9 }), p = new Parts(), yb = (x) => 8 + 24 * (1 - ramp(Math.abs(x), 160, 900));
  const L = HALF + 1700; p.add(sweep(ccw([[-10, -2.2], [-10, 0], [10, 0], [10, -2.2]]), -L, L, 120, { y: yb }), c).add(sweep(ccw([[-9, 0], [-9, 0.1], [9, 0.1], [9, 0]]), -L, L, 120, { y: yb }), dark);
  for (let x = -L; x <= L; x += 40) if (Math.abs(x) > 225) p.add(boxG(2, yb(x) - 2, 15), c, move(x, 0, 0)).add(boxG(6, 2, 18), c, move(x, 0, 0));
  for (const px of [-112, 112]) { for (const s of [-1, 1]) { p.add(boxG(4.5, 101, 3.4), c, move(px, 0, s * 13)); for (const e of [-1, 1]) for (let k = 0; k < 10; k++) p.rod([px + e * (10 + k * 10), 31, s * 10.5], [px, 92 - k * 2, s * 12.5], 0.28, c); } p.add(boxG(4, 4, 26), c, move(px, 24, 0)).add(boxG(4, 4, 26), c, move(px, 74, 0)).add(boxG(18, 4, 36), c, move(px, 0, 0)); }
  const g = p.build(); g.position.set(LAMAX, 0, LAMA); g.rotation.y = 0.05; g.traverse((o) => { o.castShadow = false; }); g.userData.skip = true; scene.add(g);
}
