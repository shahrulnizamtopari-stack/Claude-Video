// "Bulatan atau traffic light: mana lagi cepat?"  Two junctions one behind the other, fed with the same cars. The traffic is a real simulation (lalu.js).
import {
  THREE, voice, world, box3, drone, film3d, followShadows, put, block, tube, paint, size, COLOR, flash, streaks, Parts, move, boxG, tubeG, rods, W, H, pen, camera, scene,
  trees, grass, forest, kedai, rumah, lampu, orang, layered, random, fleet, motosikal, bas, lori, bangunan, grow, ramp, mix, clamp, label, blink,
} from 'dron';
import { armAt, laneAt, route } from '/dron/trafik.js';
import { plan } from './lalu.js';

// 1. BEATS
const say = await voice();
const END = 40.65;
const T = {
  fight: say('lawan'), two: say('dua'), same: say('sama'), go: say('mula'), ring: say('bulatan', 2), empty: say('kosong'), enter: say('masuk'), red: say('merah'), bare: say('simpang', 2), wait: say('tunggu'),
  sofar: say('setakat'), win: say('menang'), now: say('sekarang'), peak: say('puncak'), more: say('tambah'), oneWay: say('arah'), many: say('ramai'), others: say('arah', 2), blocked: say('dapat'), stuck: say('tersekat'),
  lights: say('lampu', 2), turn: say('semua'), turns: say('giliran'), but: say('tapi'), strong: say('kuat'), safe: say('keselamatan'), study: say('kajian'), swap: say('tukar'), becomes: say('jadi'), crash: say('kemalangan'), down: say('turun'), pct: say('sampai'),
  so: say('jadi', 2), ringQ: say('bulatan', 7), lightQ: say('lampu', 4),
};
const { A, B, B2, simA, simB, green, amber } = plan({ mula: T.go, puncak: T.more, tukar: T.swap });

// 2. WORLD
const G = 3, ROAD = G + 0.15, BZ = -105, ARMS = [0, 1, 2, 3];
world({ ground: (x, z) => { const d = Math.max(Math.abs(x) * 1.1, z > 0 ? Math.hypot(x, z) : Math.hypot(x, z + 105) * 0.9); return G + ramp(d, 330, 800) * (6 + 95 * layered(x / 210 + 4, z / 210) ** 1.6); }, water: false, mood: 'siang', shadowReach: 88 });
followShadows();

// 3. OBJECTS
// -- flat ribbons that follow the roads: offsets are metres left of the outward direction (+ = the lane coming in)
const pick = (v, r) => (typeof v === 'function' ? v(r) : v);
function ribbon(j, k, r0, r1, a, b, h, mat, step = 3) {
  const n = Math.max(1, Math.ceil((r1 - r0) / step)), P = [], N = [];
  for (let i = 0; i < n; i++) { const p = r0 + (r1 - r0) * i / n, q = r0 + (r1 - r0) * (i + 1) / n, [x0, z0] = laneAt(j, k, p, 1, pick(a, p)), [x1, z1] = laneAt(j, k, p, 1, pick(b, p)), [x2, z2] = laneAt(j, k, q, 1, pick(b, q)), [x3, z3] = laneAt(j, k, q, 1, pick(a, q)); for (const [x, z] of [[x0, z0], [x1, z1], [x2, z2], [x0, z0], [x2, z2], [x3, z3]]) { P.push(x, h, z); N.push(0, 1, 0); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3));
  // make every triangle face up
  const p = g.attributes.position; for (let i = 0; i < p.count; i += 3) { const ax = p.getX(i + 1) - p.getX(i), az = p.getZ(i + 1) - p.getZ(i), bx = p.getX(i + 2) - p.getX(i), bz = p.getZ(i + 2) - p.getZ(i); if (az * bx - ax * bz < 0) { const x = p.getX(i + 1), z = p.getZ(i + 1); p.setXYZ(i + 1, p.getX(i + 2), h, p.getZ(i + 2)); p.setXYZ(i + 2, x, h, z); } }
  if (mat instanceof Parts) return g;
  const m = new THREE.Mesh(g, mat); m.userData.skip = true; put(m, 0, G, 0); m.castShadow = false; return m;
}
const disc = (r0, r1, h, mat, [x, z], from = 0, arc = Math.PI * 2) => { const m = put(new THREE.Mesh(new THREE.RingGeometry(r0, r1, 96, 1, from, arc).rotateX(-Math.PI / 2), mat), x, G + h, z); m.castShadow = false; m.userData.skip = true; return m; };
const aspal = paint('#5b5c60', { skin: 'aspal', rough: 0.95, envMapIntensity: 0.8 }), white = paint('#e6e4da', { skin: 'aspal', rough: 0.8 }), yellow = paint('#d9a92f', { skin: 'aspal', rough: 0.8 }), kerbMat = paint('#c9c3b4', { skin: 'plaster', rough: 0.95 }), turap = paint('#b3a68f', { skin: 'turap', rough: 0.95 }), lawn = paint('#6f8a45', { skin: 'plaster', rough: 1 }), black = paint('#2b2d30', { rough: 0.8 });
const FAR = 340, flareA = (r) => 4.35 + 5.6 * (1 - ramp(r, 15, 30)) ** 1.5, flareB = (r) => 4.35 + 4.4 * (1 - ramp(r, 5, 13.5)) ** 1.6;
for (const [j, flare, r0] of [[A, flareA, 13], [B, flareB, 0]]) for (const k of ARMS) {
  ribbon(j, k, r0, FAR, (r) => flare(r) + 4, (r) => -flare(r) - 4, 0.06, turap); ribbon(j, k, r0, FAR, (r) => flare(r) + 0.5, (r) => -flare(r) - 0.5, 0.105, kerbMat); ribbon(j, k, r0, FAR, flare, (r) => -flare(r), 0.15, aspal, 2);
  const nose = j.line + (j === A ? 0.2 : 1.6), wide = (r) => (j === A ? 0.42 + 1.5 * (1 - ramp(r, nose, nose + 11)) : 0.42);
  ribbon(j, k, nose, FAR, (r) => wide(r) + 0.18, (r) => -wide(r) - 0.18, 0.3, kerbMat, 1.5); ribbon(j, k, nose + 0.3, FAR, (r) => wide(r) - 0.05, (r) => 0.05 - wide(r), 0.33, lawn, 1.5);
  for (const s of [-1, 1]) ribbon(j, k, nose + (j === A ? 11 : 3), FAR, s * 3.95, s * 4.08, 0.165, white);
}
{ // kerb sides of the medians, black and white
  const p = new Parts();
  for (const j of [A, B]) for (const k of ARMS) { const nose = j.line + (j === A ? 0.2 : 1.6), wide = (r) => (j === A ? 0.42 + 1.5 * (1 - ramp(r, nose, nose + 11)) : 0.42) + 0.19;
    for (let r = nose, i = 0; r < nose + 60; r += 1.5, i++) for (const s of [-1, 1]) p.rod([...laneAt(j, k, r, 1, s * wide(r))].reduce((q, v, n) => (n ? [q[0], 0.21, v] : [v]), []), [...laneAt(j, k, r + 1.5, 1, s * wide(r + 1.5))].reduce((q, v, n) => (n ? [q[0], 0.21, v] : [v]), []), 0.2, i % 2 ? white : black); }
  put(p.build(), 0, G, 0).userData.skip = true;
}
disc(9, 21.4, 0.06, turap, A.at); disc(9, 17.9, 0.105, kerbMat, A.at); disc(9, 17.4, 0.15, aspal, A.at);
// -- the island in the big roundabout: striped kerb, lawn, flower beds, a stone fountain
function island(R, big) {
  const g = new THREE.Group(), p = new Parts(), n = Math.round(R * 4.4) * 2 & ~1, stone = paint(COLOR.batu, { skin: 'batu', rough: 0.95 }), flower = [paint('#b4524a', { rough: 0.9 }), paint('#c98a3a', { rough: 0.9 }), paint('#d8cfc0', { rough: 0.9 })];
  for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2; p.add(boxG(2 * Math.PI * R / n + 0.03, 0.34, 0.42), i % 2 ? white : black, move(Math.sin(a) * R, 0.1, Math.cos(a) * R, a)); }
  p.add(new THREE.SphereGeometry(R * 2.2, 60, 16, 0, Math.PI * 2, 0, Math.asin(1 / 2.2)).translate(0, -Math.sqrt((R * 2.2) ** 2 - R * R) + 0.36, 0), lawn);
  const top = R * 2.2 - Math.sqrt((R * 2.2) ** 2 - R * R) + 0.36, r = random(4), lift = (d) => Math.sqrt((R * 2.2) ** 2 - d * d) - Math.sqrt((R * 2.2) ** 2 - R * R) + 0.36;
  for (let i = 0; i < (big ? 260 : 90); i++) { const a = r() * 6.28, d = R * (big ? 0.6 : 0.62) + r() * R * 0.17; p.add(new THREE.IcosahedronGeometry(0.2 + r() * 0.16, 0), flower[Math.floor(((a + 0.3) / 1.05)) % 3], move(Math.sin(a) * d, lift(d) + 0.1, Math.cos(a) * d)); }
  if (big) {
    p.add(tubeG(3.4, 3.4, 0.75, 40), stone, move(0, top - 0.5, 0)).add(tubeG(3.62, 3.62, 0.2, 40), stone, move(0, top + 0.2, 0)).add(tubeG(0.55, 0.36, 2, 18), stone, move(0, top + 0.2, 0)).add(tubeG(0.5, 1.7, 0.42, 30), stone, move(0, top + 2.1, 0)).add(tubeG(0.3, 0.2, 1.1, 14), stone, move(0, top + 2.4, 0)).add(tubeG(0.25, 0.85, 0.3, 24), stone, move(0, top + 3.4, 0)).add(new THREE.SphereGeometry(0.24, 16, 12), stone, move(0, top + 3.85, 0));
    p.add(tubeG(3.2, 3.2, 0.05, 40), paint('#8fb6bf', { rough: 0.08, metal: 0.25 }), move(0, top + 0.27, 0));
  } else p.add(tubeG(1.5, 1.4, 0.5, 30), stone, move(0, top - 0.25, 0));
  g.add(p.build()); g.userData.top = top; return g;
}
const isleA = put(island(10.2, true), ...[A.at[0], G + 0.05, A.at[1]]);
const spray = streaks(120, { hex: '#eef4f5', width: 0.06, length: 0.05 });
// -- paint on the road
{ const p = new Parts(), flat = (x, z, w, d, a, m, h = 0.166) => p.add(boxG(w, 0.012, d), m, move(x, h, z, a));
  for (const j of [A, B]) for (const k of ARMS) { const [, , ox, oz] = armAt(j, k, j.line), a = Math.atan2(ox, oz);
    if (j === A) for (let i = 0; i < 4; i++) { const [x, z] = laneAt(j, k, j.line + 0.2, 1, 1.95 + i * 1.0); flat(x, z, 0.62, 0.42, a, white); }
    else { const [x, z] = laneAt(j, k, j.line, 1, 2.3); flat(x, z, 3.5, 0.45, a, white); for (let i = 0; i < 9; i++) { const [u, v] = laneAt(j, k, 11.6, 1, -4 + i); flat(u, v, 0.5, 2.4, a, white); } }
  }
  for (let i = -4; i <= 4; i++) { const c = i * 1.5, L = (8.4 - Math.abs(c)) * Math.SQRT2 / 1.05; for (const s of [-1, 1]) flat(c * 0.5, BZ + c * 0.5 * s, 0.14, L * 0.86, s > 0 ? Math.PI / 4 : -Math.PI / 4, yellow); }
  for (const s of [-1, 1]) { flat(s * 4.3, BZ, 0.16, 8.7, 0, yellow); flat(0, BZ + s * 4.3, 8.7, 0.16, 0, yellow); }
  put(p.build(), 0, G, 0).userData.skip = true; }
// -- traffic lights: one pole at each stop line, one on the far corner
const LAMP = ['#ff2a1a', '#ffb21f', '#25d66a'], lamps = ARMS.map(() => LAMP.map((hex) => paint('#241f1d', { rough: 0.35, emissive: hex, emissiveIntensity: 0 })));
const signals = [];
{ const steel = paint('#8f9598', { skin: 'logam', rough: 0.45, metal: 0.6 }), box = paint('#1b1d20', { rough: 0.5 }), rim = paint('#e9e6dc', { rough: 0.6 });
  for (const k of ARMS) for (const [r, off] of [[B.line + 0.4, 5.5], [-12.6, 6.6]]) {
    const [dx, dz] = [armAt(B, k, 10)[2], armAt(B, k, 10)[3]], x = B.at[0] + dx * r - dz * off, z = B.at[1] + dz * r + dx * off, p = new Parts();
    p.add(tubeG(0.14, 0.1, 5.2, 12), steel).add(boxG(0.6, 0.2, 0.6), steel).add(boxG(1.5, 3.7, 0.08), rim, move(0, 3.75, 0.12)).add(boxG(1.32, 3.52, 0.46), box, move(0, 3.84, 0.2));
    for (let i = 0; i < 3; i++) { const y = 6.75 - i * 1.13; p.add(new THREE.CylinderGeometry(0.43, 0.43, 0.1, 24).rotateX(Math.PI / 2), lamps[k][i], move(0, y, 0.45)).add(new THREE.CylinderGeometry(0.5, 0.5, 0.42, 20, 1, true, -Math.PI / 2, Math.PI).rotateX(Math.PI / 2).rotateZ(Math.PI), paint('#1b1d20', { rough: 0.5, side: THREE.DoubleSide }), move(0, y, 0.6)); }
    const g = put(p.build(), x, G + 0.1, z); g.rotation.y = Math.atan2(dx, dz); signals.push(g);
  } }
// -- the roundabout that replaces the lights
const newRing = new THREE.Group(); put(newRing, B.at[0], G, B.at[1]);
{ const flat = (r0, r1, h, mat) => { const m = new THREE.Mesh(new THREE.RingGeometry(r0, r1, 80).rotateX(-Math.PI / 2), mat); m.position.y = h; newRing.add(m); m.receiveShadow = true; };
  flat(0, 13.1, 0.176, kerbMat); flat(0, 12.6, 0.19, paint('#54555a', { skin: 'aspal', rough: 0.95, envMapIntensity: 0.8 })); const isle = island(6.1, false); isle.position.y = 0.05; newRing.add(isle);
  isle.traverse((o) => { if (o.isMesh) o.castShadow = o.receiveShadow = true; }); }
// -- glowing overlays: red = the problem, orange = the answer
const glowMat = (hex) => paint(hex, { emissive: hex, emissiveIntensity: 0.55, rough: 0.8, transparent: true, opacity: 0, depthWrite: false });
const glow = (mesh) => { mesh.renderOrder = 2; mesh.receiveShadow = false; return { set(k, hex) { mesh.visible = k > 0.01; mesh.material.opacity = 0.62 * k; if (hex) { mesh.material.color.set(hex); mesh.material.emissive.set(hex); } } }; };
const hot = { queueA: glow(ribbon(A, 0, A.line + 0.6, A.line + 72, 0.65, 4, 0.18, glowMat(COLOR.merah))), streamA: glow(ribbon(A, 3, A.line - 1, A.line + 72, 0.65, 4, 0.18, glowMat(COLOR.merah))), waitB: ARMS.map((k) => glow(ribbon(B, k, B.line + 0.5, B.line + 34, 0.65, 4, 0.18, glowMat(COLOR.merah)))) };
{ const m = new THREE.Mesh(new THREE.RingGeometry(11.8, 16.2, 60, 1, -Math.PI, Math.PI).rotateX(-Math.PI / 2), glowMat(COLOR.merah)); put(m, 0, G + 0.18, 0); m.castShadow = false; hot.ringA = glow(m); }
function arrows(R, w) {   // four curved arrows that run clockwise
  const P = [], at = (p, r) => [-Math.sin(p) * r, 0, Math.cos(p) * r];
  for (let q = 0; q < 4; q++) { const a = q * Math.PI / 2, n = 12, L = 0.95; for (let i = 0; i < n; i++) { const p = a + L * i / n, s = a + L * (i + 1) / n; P.push(...at(p, R - w), ...at(p, R + w), ...at(s, R + w), ...at(p, R - w), ...at(s, R + w), ...at(s, R - w)); } P.push(...at(a + L, R - w * 2.3), ...at(a + L, R + w * 2.3), ...at(a + L + 2.9 * w / R, R)); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(P.map((_, i) => (i % 3 === 1 ? 1 : 0)), 3));
  const mat = glowMat(COLOR.oren); mat.side = THREE.DoubleSide; const m = new THREE.Mesh(g, mat); m.castShadow = false; return m;
}
const spinA = put(arrows(14, 0.6), 0, G + 0.19, 0), spinB = put(arrows(9.4, 0.5), 0, G + 0.22, BZ), goA = glow(spinA), goB = glow(spinB);
// -- where paths cross at the lights
const crossMat = paint(COLOR.merah, { emissive: COLOR.merah, emissiveIntensity: 0.7, rough: 0.7 }), cross = [];
for (const k of ARMS) for (const o of [2, 3]) { const p = route(B, k, (k + o) % 4), i0 = Math.round((p.line + 1) / 0.5), i1 = Math.round((p.outS - 14) / 0.5); for (let i = i0; i < i1; i += 3) cross.push([[p.P[i][0], G + 0.24, p.P[i][1]], [p.P[Math.min(i1, i + 3)][0], G + 0.24, p.P[Math.min(i1, i + 3)][1]], 0.34, (i - i0) / (i1 - i0)]); }
const paths = rods(cross.map(([a, b, w]) => [a, b, w]), crossMat); paths.castShadow = false; paths.userData.traffic = true;

// -- the town
const roads = []; for (const j of [A, B]) for (const k of ARMS) for (let r = 0; r <= FAR; r += 4) { const [x, z] = armAt(j, k, r); roads.push([x, z]); }
const rects = [], row = (n, x, z, seed, turn = 0) => { put(kedai(n, { seed }), x, G, z).rotation.y = turn; const w = n * 2.6 + 1, d = 7; rects.push(turn % Math.PI ? [x - d, x + d, z - w, z + w] : [x - w, x + w, z - d, z + d]); };
row(10, -53, -15.2, 3); row(10, 53, -15.2, 8); row(12, -45, -67.4, 5); row(12, 46, -70.2, 2); row(10, -49, -120.4, 7); row(10, 49, -120.4, 4); row(9, -15.4, -161, 6, Math.PI / 2); row(9, 15.4, -161, 9, -Math.PI / 2); row(8, -15.4, -213, 12, Math.PI / 2); row(8, 15.4, -213, 15, -Math.PI / 2);
row(8, -16.6, 62, 11, Math.PI / 2);
// a car park and a few old houses fill the fields
const LOT = [17, 47, 30, 64]; rects.push([15.5, 48.5, 28.5, 65.5]); put(block(32, 0.1, 36, kerbMat), 32, G, 47); put(block(31, 0.13, 35, aspal), 32, G, 47);
{ const p = new Parts(); for (const z of [35, 47, 59]) for (let i = 0; i <= 10; i++) p.add(boxG(0.12, 0.012, 4.8), white, move(18.5 + i * 2.7, 0.14, z)); put(p.build(), 0, G, 0).userData.skip = true; }
const parked = []; { const r = random(31); for (const z of [35, 47, 59]) for (let i = 0; i < 10; i++) if (r() > 0.24) parked.push({ x: 19.85 + i * 2.7, y: G + 0.13, z, turn: r() > 0.4 ? 0 : Math.PI, id: Math.floor(r() * 900), brake: 0 }); }
for (const [x, z, a, s] of [[-30, -34, 0.2, 2], [-46, -35, -0.1, 5], [-64, -33, 0.3, 8], [32, -33, -0.3, 4], [50, -35, 0.15, 7], [68, -33, 0.1, 9], [-31, -87, 0.1, 3], [-52, -86, 0.2, 6], [36, -88, -0.2, 12], [58, -87, 0.1, 10], [62, 26, -0.4, 14], [64, 46, -0.2, 15], [-52, 34, 0.5, 16], [-46, 66, 1.2, 17], [-66, 50, 0.4, 18], [24, 80, -0.3, 19], [44, 84, 0.2, 21], [62, 72, -0.4, 22], [34, 104, 0.3, 23]]) { put(rumah({ seed: s }), x, G, z).rotation.y = a; rects.push([x - 6, x + 6, z - 6, z + 7]); }
{ const r = random(12), glassy = ['#5b7f95', '#6b8a93', '#4d6b80', '#7d9399', '#8a8f86'], flats = ['#d8cfbf', '#c9cfc8', '#dcc9b0', '#cfd3d6'];
  for (const [x, z, w, d, h] of [[-62, -175, 34, 13, 40], [64, -171, 34, 13, 46], [-58, -237, 30, 13, 48], [62, -245, 32, 14, 42], [-104, -145, 30, 13, 38], [108, -150, 30, 13, 44]]) { put(bangunan(w, d, h, { style: 'pangsa', hex: flats[Math.floor(r() * 4)], seed: Math.abs(x) }), x, G, z); rects.push([x - w / 2 - 2, x + w / 2 + 2, z - d / 2 - 2, z + d / 2 + 2]); }
  for (let i = 0; i < 40; i++) { const far = 380 + r() * 520, side = i % 2 ? 1 : -1, x = side * (18 + r() * (90 + far * 0.24)), w = 20 + r() * 16; put(bangunan(w, w * (0.75 + r() * 0.4), 50 + r() * 100, { hex: glassy[Math.floor(r() * 5)], seed: i }), x, G - 0.5, -far); } }
const clear = (x, z, m) => roads.every(([a, b]) => (a - x) ** 2 + (b - z) ** 2 > m * m) && Math.hypot(x, z) > 21.5 + m - 8.6 && Math.hypot(x, z - BZ) > 18 + m - 8.6 && !(Math.abs(x) < 8.6 && z > -400 && z < -105);
const open = (x, z, m = 8.8) => clear(x, z, m) && rects.every(([a, b, c, d]) => x < a || x > b || z < c || z > d);
const sight = (x, z) => open(x, z, 12) && !(z > 24 && Math.abs(x) < 15) && !(z > 70 && Math.abs(x) < 60) && !(z > -105 && z < -72 && x > -20 && x < 20);
trees('payung', 46, { seed: 12, near: 30, far: 320, keep: (x, z) => sight(x, z) && z < 30, scale: [0.75, 1.1] });
trees('rimbun', 110, { seed: 8, near: 26, far: 320, keep: (x, z) => sight(x, z) && z < 50, scale: [0.65, 1.05] });
trees('kelapa', 30, { seed: 5, near: 30, far: 260, keep: (x, z) => sight(x, z) && z < 20, scale: [0.75, 1] });
trees('rimbun', 0, { seed: 33, at: [[22, -30, 0.6], [41, -30, 0.7], [41, -40, 0.62], [59, -38, 0.7], [24, -40, 0.5], [-21, -30, 0.6], [-38, -30, 0.6], [-38, -39, 0.6], [-55, -38, 0.6], [-22, -86, 0.6], [-42, -84, 0.6], [26, -84, 0.6], [47, -84, 0.6], [22, 26, 0.55], [34, 25, 0.6], [46, 24, 0.55], [51, 34, 0.6], [51, 56, 0.6], [-32, 45, 0.7], [-30, 58, 0.65], [-34, 70, 0.7], [-44, 52, 0.7], [-27, 24, 0.5], [-38, 23, 0.55], [-58, 44, 0.7], [-38, 34, 0.6], [-60, 62, 0.7], [-34, 84, 0.6], [15, 74, 0.5], [34, 74, 0.6], [53, 76, 0.65], [16, 92, 0.6], [31, 92, 0.6], [54, 92, 0.7], [22, 108, 0.6], [46, 100, 0.6], [68, 84, 0.7], [74, 60, 0.7]].filter(([x, z]) => open(x, z, 10)) });
trees('kelapa', 0, { seed: 9, at: [[-24, 22, 0.62], [25, 21, 0.66], [23, -24.5, 0.6], [-22.5, -24, 0.62], [20, -121, 0.5], [-20, -89, 0.55], [19.5, -88, 0.58]].filter(([x, z]) => open(x, z, 9.4)) });
{ const hedge = []; for (const j of [A, B]) for (const k of ARMS) for (let r = j.line + 14; r < 120; r += 2.6) { const [x, z] = armAt(j, k, r); hedge.push([x, z, 0.26 + 0.06 * ((r * 7) % 3)]); } trees('renek', 0, { seed: 19, at: hedge }); }
trees('renek', 120, { seed: 23, near: 22, far: 150, keep: (x, z) => open(x, z, 10), scale: [0.5, 1] });
forest(1000, { near: 300, far: 900, keep: (x, z) => Math.abs(x) > 120 || z > 200 });
grass(34000, { near: 18, far: 150, keep: (x, z) => open(x, z) });
{ const r = random(21); for (let i = 0; i < 34; i++) { const j = i % 2 ? A : B, k = Math.floor(r() * 4), [x, z] = laneAt(j, k, j.line + 6 + r() * 44, 1, (r() > 0.5 ? 1 : -1) * (6 + r() * 1.6)); put(orang(i + 1), x, G + 0.08, z).rotation.y = r() * 6.28; } }
for (const j of [A, B]) for (const k of ARMS) for (let r = j.line + 12; r < 110; r += 23) for (const s of [-1, 1]) { const [x, z] = laneAt(j, k, r + (s > 0 ? 0 : 11), 1, s * 5.3); put(lampu(5.4), x, G + 0.06, z); }

// 4. TRAFFIC
const cars = fleet(420, { detail: 230 }), bikes = motosikal(24), pool = { bas: ['#3f6f7a', '#8a6a3f', '#3f6f7a', '#7a4038', '#3f6f7a', '#8a6a3f'].map((h) => put(bas(h))), lori: ['#c9c6bd', '#b7b3a8', '#c9c6bd', '#aeb4b6', '#c9c6bd', '#b7b3a8', '#c9c6bd', '#c4b9a0'].map((h, i) => put(lori(h, ['#33566f', '#5c3f35', '#4c5a48'][i % 3]))) };
function traffic(t) {
  const used = { bas: 0, lori: 0 }, moto = []; cars.begin(); for (const c of parked) cars.add(c);
  for (const [sim, shift] of [[simA, 0], [simB, 0]]) for (const c of sim.cars(t)) {
    if (c.kind === 'motor') moto.push([c.x, ROAD, c.z, c.turn]);
    else if (c.kind === 'kereta') cars.add({ x: c.x, y: ROAD, z: c.z, turn: c.turn, id: c.id * 3 + 5, brake: c.brake });
    else { const g = pool[c.kind][used[c.kind]++]; if (g) { g.position.set(c.x, ROAD, c.z); g.rotation.y = c.turn; g.visible = true; } }
  }
  cars.end(); bikes.set(moto); for (const k of ['bas', 'lori']) for (let i = used[k]; i < pool[k].length; i++) pool[k][i].visible = false;
}
[...pool.bas, ...pool.lori].forEach((g) => { g.userData.skip = true; });

// 5. CAMERA
const BOTH = box3(-17, 17, G, G + 5, BZ - 14, 20), RING = box3(-18, 18, G, G + 4, -17, 20), QUEUE = box3(-17, 18, G, G + 4, -14, 52), LIGHT = box3(-14, 14, G, G + 7, BZ - 13, BZ + 25), CROSS = box3(-15, 15, G, G + 6, BZ - 14, BZ + 16);
drone([
  { t: 0, see: BOTH, turn: 9, tilt: 25, fill: 1 },
  { t: T.two + 0.3, see: BOTH, turn: 15, tilt: 28, fill: 1 },
  { t: T.go + 0.2, see: BOTH, turn: 19, tilt: 29, fill: 1 },
  { t: T.empty, see: RING, turn: 27, tilt: 24, fill: 1 },
  { t: T.enter + 0.6, see: RING, turn: 33, tilt: 21, fill: 1 },
  { t: T.red, see: LIGHT, turn: 12, tilt: 19, fill: 1 },
  { t: T.wait + 0.3, see: LIGHT, turn: -8, tilt: 16, fill: 1 },
  { t: T.win, see: BOTH, turn: 3, tilt: 29, fill: 1 },
  { t: T.more, see: BOTH, turn: 9, tilt: 28, fill: 1 },
  { t: T.many + 0.2, see: box3(-17, 27, G, G + 4, -16, 26), turn: 16, tilt: 27, fill: 1 },
  { t: T.blocked + 0.3, see: QUEUE, turn: 22, tilt: 27, fill: 1 },
  { t: T.stuck + 0.5, see: QUEUE, turn: 12, tilt: 31, fill: 1 },
  { t: T.turn, see: box3(-14, 14, G, G + 6, BZ - 13, BZ + 34), turn: -8, tilt: 28, fill: 1 },
  { t: T.turns + 0.7, see: box3(-14, 14, G, G + 6, BZ - 13, BZ + 34), turn: -18, tilt: 25, fill: 1 },
  { t: T.strong, see: RING, turn: -8, tilt: 33, fill: 1 },
  { t: T.safe + 0.15, see: RING, turn: 10, tilt: 29, fill: 1 },
  { t: T.study + 0.8, see: CROSS, turn: 16, tilt: 32, fill: 1 },
  { t: T.crash, see: CROSS, turn: 2, tilt: 30, fill: 1 },
  { t: T.pct + 1.2, see: CROSS, turn: -14, tilt: 24, fill: 1 },
  { t: T.so + 0.5, see: BOTH, turn: 15, tilt: 29, fill: 1 },
  { t: END, see: BOTH, turn: 9, tilt: 25, fill: 1 },
]);

// 6. UPDATE
const hump = (t, a, b, i = 0.25, o = 0.35) => ramp(t, a, a + i) * (1 - ramp(t, b, b + o));
function update(t) {
  const last = t >= T.so, u = last ? t - END : t, swapped = last ? 0 : grow(t, T.swap, 0.7);     // the last part is the start again, so the film loops
  traffic(u);
  size(newRing, swapped); newRing.position.y = G; signals.forEach((g, i) => size(g, last ? 1 : 1 - ramp(t, T.swap - 0.35 + i * 0.02, T.swap + 0.05 + i * 0.02)));
  const on = green(u), wait = amber(u), pulse = 1 + 0.9 * hump(t, T.red, T.red + 0.8);
  lamps.forEach((l, k) => { const s = on.includes(k) ? 2 : wait.includes(k) ? 1 : 0; l.forEach((m, i) => { m.emissiveIntensity = i === s ? 1.7 * (i ? 1 : pulse) : 0; }); });
  hot.waitB.forEach((g, k) => { const red = k === 0 ? hump(t, T.red, T.red + 0.8) : 0, turn = t > T.lights && t < T.but + 0.6 && on.includes(k) ? hump(t, T.lights + 0.2, T.but + 0.1) : 0; g.set(Math.max(red, turn), turn > red ? COLOR.oren : COLOR.merah); });
  hot.streamA.set(hump(t, T.oneWay, T.many + 0.7)); hot.ringA.set(hump(t, T.oneWay + 0.25, T.many + 0.7)); hot.queueA.set(Math.max(hump(t, T.blocked - 0.1, T.blocked + 0.4), hump(t, T.stuck, T.stuck + 0.6)));
  goA.set(Math.max(1.3 * hump(t, T.strong - 0.5, T.safe + 0.7), 1.3 * hump(t, T.enter - 0.7, T.enter + 0.4))); goB.set(1.3 * hump(t, T.becomes + 0.3, T.down + 0.2)); spinA.rotation.y = -t * 1.05; spinB.rotation.y = -t * 1.4;
  paths.visible = t > T.study - 0.2 && t < T.swap + 0.5; if (paths.visible) paths.set((i) => ramp(t, T.study + 0.05 + cross[i][3] * 0.5, T.study + 0.2 + cross[i][3] * 0.5) * (1 - ramp(t, T.swap - 0.05, T.swap + 0.25)));
  const top = isleA.userData.top; spray.set(t * 1.4, 1, (k, l, o) => { const a = l.a * 6.283, d = k * 2.5; o.set(Math.sin(a) * d, G + top + 3.9 + 1.5 * k - 5.2 * k * k, Math.cos(a) * d); });
}
/** Score board next to a junction: a name, one big number, one small line. */
const seen = (p) => { const v = new THREE.Vector3(...p).project(camera); return [(v.x + 1) / 2 * W, (1 - v.y) / 2 * H]; };
function scores(t, at, [dx, dy], name, value, unit, t0, t1, hot = false, z = 1) {
  if (t < t0 || t > t1) return;
  const [x, y] = seen(at), u = W / 1080, k = ramp(t, t0, t0 + 0.3) * (1 - ramp(t, t1 - 0.25, t1));
  pen.save(); pen.scale(u, u); pen.font = '700 78px Inter, sans-serif'; const big = pen.measureText(value).width; pen.font = '600 30px Inter, sans-serif'; const w = Math.max(big, pen.measureText(name).width, pen.measureText(unit).width) + 56, h = 178;
  const X = clamp(x / u + dx, 36, 1044 - w * z), Y = clamp(y / u + dy, 40, 1112); pen.translate(X * (1 - z), Y * (1 - z)); pen.scale(z, z); pen.globalAlpha = k; pen.shadowColor = 'rgba(0,0,0,.3)'; pen.shadowBlur = 24; pen.shadowOffsetY = 6; pen.fillStyle = 'rgba(18,22,28,.84)'; pen.beginPath(); pen.roundRect(X, Y, w, h, 20); pen.fill(); pen.shadowColor = 'transparent';
  pen.textBaseline = 'alphabetic'; pen.textAlign = 'left'; pen.fillStyle = 'rgba(246,240,228,.8)'; pen.fillText(name, X + 28, Y + 46); pen.font = '700 78px Inter, sans-serif'; pen.fillStyle = hot ? '#ffb45e' : '#fff'; pen.fillText(value, X + 27, Y + 118); pen.font = '600 26px Inter, sans-serif'; pen.fillStyle = 'rgba(246,240,228,.66)'; pen.fillText(unit, X + 28, Y + 154); pen.restore();
}
function overlay(t) {
  blink(t, T.so - 0.17);
  label(t, [0, G + 5, 0], 'Bulatan', 0.05, T.two, [150, -120]); label(t, [6.6, G + 7, BZ + 13], 'Traffic light', say('light'), T.two, [130, -130]);
  const a = simA.passed(T.go, t), b = simB.passed(T.go, t), lead = t > T.win;
  for (const [t0, t1] of [[T.go, T.enter + 0.7], [T.sofar + 0.15, T.oneWay]]) scores(t, [8, G, 21], [30, -30], 'Bulatan', String(a), 'kereta lepas', t0, t1, lead);
  for (const [t0, t1] of [[T.go, T.ring + 0.5], [T.red - 0.3, T.oneWay]]) scores(t, [13, G, BZ + 8], [0, -10], 'Traffic light', String(b), 'kereta lepas', t0, t1);
  scores(t, [6, G, 34], [40, -90], 'Bulatan', String(simA.queue(0, t)), 'kereta tersangkut', T.others, T.lights + 0.2, false);
  scores(t, [6, G, BZ + 26], [40, -90], 'Traffic light', String(simB.queue(0, t)), 'kereta menunggu', T.lights + 0.2, T.but + 0.5, false);
  label(t, [0, G + 0.3, BZ], 'Laluan bersilang', T.study + 0.2, T.swap + 0.1, [150, -210]);
  label(t, [-9.4, G + 0.3, BZ], 'Satu arah, perlahan', T.becomes + 0.5, T.crash + 1, [-60, -230]);
  scores(t, [8, G, BZ - 8], [0, -330], 'Kemalangan cedera', '−78%', 'kajian di Amerika', T.pct, T.so - 0.1, true, 1.35);
  label(t, [0, G + 5, 0], 'Team bulatan', T.ringQ, END + 1, [150, -120]); label(t, [6.6, G + 7, BZ + 13], 'Team lampu', T.lightQ, END + 1, [130, -130]);
  if (t > T.go && t < T.but) { pen.save(); pen.scale(W / 1080, W / 1080); pen.globalAlpha = 0.75 * ramp(t, T.go, T.go + 0.3) * (1 - ramp(t, T.but - 0.3, T.but)); pen.font = '600 26px Inter, sans-serif'; pen.fillStyle = '#fff'; pen.shadowColor = 'rgba(0,0,0,.5)'; pen.shadowBlur = 8; pen.fillText('Simulasi', 48, 1262); pen.restore(); }
}

// 7. SOUND
film3d({
  duration: END, update, overlay,
  sfx: [
    { type: 'enjin', from: 0, to: END, gain: 0.65 }, { type: 'angin', from: 0, to: END, gain: 0.15 }, { type: 'pop', at: 0.1 }, { type: 'pop', at: say('light') }, { type: 'ting', at: T.go }, { type: 'desir', at: T.go + 0.2 }, { type: 'desir', at: T.enter - 0.6, gain: 0.7 },
    { type: 'desir', at: T.enter + 0.6, gain: 0.7 }, { type: 'hentak', at: T.red, gain: 0.7 }, { type: 'hon', at: T.wait - 0.5, gain: 0.5 }, { type: 'desir', at: T.sofar - 0.3, gain: 0.7 }, { type: 'ting', at: T.win },
    { type: 'enjin', from: T.peak, to: T.but, gain: 0.7 }, { type: 'desir', at: T.oneWay - 0.2 }, { type: 'hon', at: T.blocked, gain: 0.8 }, { type: 'hon', at: T.blocked + 0.3, gain: 0.5 }, { type: 'hentak', at: T.stuck, gain: 0.8 }, { type: 'hon', at: T.stuck + 0.4, gain: 0.6 },
    { type: 'desir', at: T.lights - 0.2 }, { type: 'ting', at: T.turn, gain: 0.8 }, { type: 'desir', at: T.but }, { type: 'ting', at: T.strong }, { type: 'desir', at: T.study - 0.2 }, { type: 'pop', at: T.study + 0.6 }, { type: 'gemuruh', at: T.swap - 0.05, dur: 1, gain: 0.7 }, { type: 'ting', at: T.becomes + 0.3 },
    { type: 'hentak', at: T.pct, gain: 0.7 }, { type: 'desir', at: T.so - 0.35 }, { type: 'pop', at: T.ringQ }, { type: 'pop', at: T.lightQ },
  ],
});
