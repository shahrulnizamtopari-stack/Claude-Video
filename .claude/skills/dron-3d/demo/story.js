// DEMO: Menara Condong Teluk Intan (no voice recorded: caption times are spread evenly, see script.txt).
// Order to copy for a new film: beats -> world -> objects -> camera -> update -> sound.
import {
  THREE, voice, world, grounds, groundAt, box3, drone, film3d, put, block, tube, group, paint, size, COLOR, flash, rods, foam, dust, Parts, move,
  boxG, tubeG, prismG, archG, archFrameG, archWindow, curvedRoof, groundCut, trees, grass, forest, kedai, rumah, jalan, car, boat, lampu, orang, scatter,
  grow, shrink, ramp, mix, shake, arrow, label, blink,
} from 'dron';

// 1. BEATS: named moments, taken from the spoken words so they move with the voice
const say = await voice();
const END = 25.5;
const T = {
  rewind: say('tahun', 2) - 0.35, build: say('tahun', 2) - 0.1, fillTank: say('simpan') - 0.2, heavy: say('berat'), dig: say('tanah') - 0.5, soft: say('lembut'),
  sink: say('mendap'), lean: say('condong', 2), today: say('hari'), clock: say('jam'), stand: say('masih'),
};

// 2. WORLD: a river town, the tower on flat land at the origin
const G = 3;
world({ ground: grounds.sungai({ centre: 108, half: 42, height: G }), water: 'sungai' });

// 3. OBJECTS
// -- the tower
const wall = paint('#ece3cf', { skin: 'plaster', rough: 0.9 }), trim = paint('#f4efe2', { skin: 'plaster', rough: 0.85 }), roof = paint(COLOR.genting, { skin: 'genting', rough: 0.8 });
const beam = paint(COLOR.kayu, { skin: 'kayu', rough: 0.7 }), shutter = paint('#5c4030', { skin: 'kayu', rough: 0.7 }), glass = paint(COLOR.kaca, { rough: 0.12, metal: 0.3 }), stone = paint(COLOR.batu, { skin: 'batu', rough: 0.95 }), brass = paint(COLOR.tembaga, { skin: 'logam', rough: 0.35, metal: 0.8 });
const FLOORS = 8, STEP = 3, BASE_H = 0.9, tower = put(new THREE.Group(), 0, G, 0), radius = (i) => 6.5 - i * 0.44, edge = Math.PI / 4;
tower.add(new Parts().add(prismG(8.1, 8.1, 2.7), paint(COLOR.granit, { skin: 'batu', rough: 0.95 }), move(0, -2.7, 0)).add(boxG(14, 1.7, 1), paint(COLOR.granit, { skin: 'batu', rough: 0.95 }), move(0, -2.6, 6.95)).add(boxG(16, 0.9, 1.2), paint(COLOR.granit, { skin: 'batu', rough: 0.95 }), move(0, -3.4, 6.88)).add(prismG(8.2, 8.2, 0.45), stone).add(prismG(7.5, 7.5, 0.45), stone, move(0, 0.45, 0)).build());
const floors = Array.from({ length: FLOORS }, (_, i) => {
  const p = new Parts(), r = radius(i), face = r * Math.cos(edge / 2);
  p.add(prismG(r, r - 0.12, STEP), wall).add(prismG(r + 0.16, r + 0.16, 0.22), trim).add(prismG(r + 0.12, r + 0.2, 0.26), trim, move(0, STEP - 0.75, 0));
  for (let k = 0; k < 8; k++) {
    const a = k * edge, v = a + edge / 2;
    p.add(tubeG(0.2, 0.18, STEP - 0.5, 10), trim, move(Math.sin(v) * (r - 0.06), 0, Math.cos(v) * (r - 0.06)));
    p.at(move(Math.sin(a) * face, 0, Math.cos(a) * face, a), () => {
      if (i === 0 && k % 2 === 0) p.add(archG(1.5, 2.1, 0.06), shutter, move(0, 0.05, 0.02)).add(archFrameG(1.5, 2.1, 0.24, 0.2), trim, move(0, 0.05, 0)).add(boxG(0.06, 2, 0.12), beam, move(0, 0.05, 0.04));
      else if (!(i === 6 && k % 2 === 1)) p.at(move(0, 0.62, 0), () => archWindow(p, { w: 0.86 - i * 0.02, h: 1.35, frame: trim, glass, shutter }));
      for (const j of [-2, -1, 1, 2]) p.add(boxG(0.13, 0.18, 0.5), beam, move(j * face * 0.17, STEP - 1, 0.2));   // brackets under the eaves
    });
  }
  curvedRoof(p, { rIn: r - 0.42, rOut: r + 1.45, drop: 0.95, lift: 0.34, y: STEP + 0.12, tile: roof, under: beam, ribs: i > 5 ? 6 : 8 });
  return put(p.build(), 0, BASE_H + i * STEP, 0, tower);
});
const TOP = BASE_H + FLOORS * STEP;
const capParts = new Parts().add(prismG(2.75, 2.7, 1.3), wall);
curvedRoof(capParts, { rIn: 0.12, rOut: 4.1, drop: 2.5, lift: 0.4, y: 3.6, tile: roof, under: beam, ribs: 6, curve: 1.7 });
capParts.add(tubeG(0.14, 0.05, 2.2, 10), brass, move(0, 3.5, 0)).add(new THREE.SphereGeometry(0.3, 20, 14), brass, move(0, 4, 0)).add(new THREE.SphereGeometry(0.19, 20, 14), brass, move(0, 4.7, 0));
const cap = put(capParts.build(), 0, TOP, 0, tower);
// -- the water tank, see-through so the load can be seen
const water = paint('#1f7fa8', { rough: 0.08, transparent: true, opacity: 0.92 }), steel = paint('#6b6f70', { skin: 'logam', rough: 0.42, metal: 0.75 });
const tankParts = new Parts().add(tubeG(3.75, 3.75, 0.22, 48), steel);
for (const y of [0.2, 1.65, 3.1, 4.5]) tankParts.add(new THREE.TorusGeometry(3.55, 0.09, 8, 64).rotateX(Math.PI / 2), steel, move(0, y, 0));
for (let k = 0; k < 12; k++) tankParts.add(boxG(0.13, 4.4, 0.13), steel, move(3.55 * Math.sin(k * Math.PI / 6), 0.15, 3.55 * Math.cos(k * Math.PI / 6), k * Math.PI / 6));
const fluid = tube(3.36, 3.36, 4, water, 64), pane = new THREE.Mesh(new THREE.CylinderGeometry(3.5, 3.5, 4.3, 64, 1, true).translate(0, 2.35, 0), paint('#dfeef2', { rough: 0.06, metal: 0, transparent: true, opacity: 0.16, depthWrite: false }));
fluid.position.y = 0.25; pane.userData.ghost = true;
const tank = put(group(tankParts.build(), fluid, pane), 0, TOP - 0.05, 0, tower);
// -- the clocks
const dial = paint('#fbf7ea', { rough: 0.35 }), iron = paint('#25272b', { rough: 0.5 });
const clocks = [0, 1, 2, 3].map((k) => {
  const p = new Parts(), a = edge + k * Math.PI / 2, d = radius(6) * Math.cos(edge / 2) + 0.05;
  p.add(new THREE.CylinderGeometry(1.32, 1.32, 0.22, 48).rotateX(Math.PI / 2), beam).add(new THREE.CylinderGeometry(1.16, 1.16, 0.3, 48).rotateX(Math.PI / 2), dial).add(new THREE.TorusGeometry(1.2, 0.07, 10, 48), brass, move(0, 0, 0.14));
  for (let h = 0; h < 12; h++) p.at(move(0, 0, 0.15, 0, 0, h * Math.PI / 6), () => p.add(boxG(h % 3 ? 0.05 : 0.1, h % 3 ? 0.14 : 0.24, 0.03), iron, move(0, 0.82, 0)));
  p.add(boxG(0.09, 0.88, 0.04), iron, move(0, 0, 0.19, 0, 0, -1.05)).add(boxG(0.13, 0.6, 0.04), iron, move(0, 0, 0.22, 0, 0, 0.95)).add(new THREE.SphereGeometry(0.1, 12, 8), brass, move(0, 0, 0.2));
  const c = put(p.build(), Math.sin(a) * d, BASE_H + 6 * STEP + 1.18, Math.cos(a) * d, tower); c.rotation.y = a; return c;
});
// -- bamboo scaffold while it is being built
const poles = [];
for (let k = 0; k < 8; k++) {
  const at = (j, y) => { const q = 9 - y * 0.09, a = (j + 0.5) * edge; return [q * Math.sin(a), G + y, q * Math.cos(a)]; };
  for (let y = 0; y < 24; y += 4) poles.push([at(k, y), at(k, y + 4), 0.17], [at(k, y + 4), at(k + 1, y + 4), 0.12], [at(k, y), at(k + 1, y + 4), 0.09]);
}
const scaffold = rods(poles, paint('#b08d57', { skin: 'kayu', rough: 0.7 }));
// -- the square around it
const paving = put(tube(23, 23, 0.16, paint('#c9baa0', { skin: 'turap', rough: 0.92, cut: true }), 96), 0, G, 0), kerb = paint(COLOR.kelabu, { skin: 'plaster', cut: true });
put(new THREE.Mesh(new THREE.TorusGeometry(23, 0.22, 8, 128).rotateX(Math.PI / 2), kerb), 0, G + 0.12, 0);
put(block(7, 0.13, 70, paint('#bfae92', { skin: 'batu', rough: 0.95, cut: true })), 0, G, 56);
for (let k = 0; k < 10; k++) { const a = (k + 0.5) / 10 * Math.PI * 2; put(lampu(), Math.sin(a) * 21, G + 0.1, Math.cos(a) * 21); }
for (const [i, [x, z, a]] of [[-11, 9, 2.2], [-12.2, 8.2, -0.9], [13, 3, 1.2], [14, 4.4, 3.4], [10, -13, 0.4], [-15, -6, 1.8], [-16, -4.9, 2.6], [17, -8, 5], [3, 17.4, 3.3], [-5, 18.2, 2.9]].entries()) { const o = put(orang(i + 1), x, G + 0.16, z); o.rotation.y = a; }
// -- the town: shophouses along the road and on the west side
const road = put(jalan(230, 8), -35, G, -34);
for (const [x, n, s] of [[-92, 7, 3], [-48, 8, 5], [0, 9, 1], [46, 6, 8]]) put(kedai(n, { seed: s }), x, G, -48);
for (const [z, n, s] of [[-6, 6, 11], [30, 6, 4]]) { const k = put(kedai(n, { seed: s }), -52, G, z); k.rotation.y = Math.PI / 2; }
const near = (x, z, x0, x1, z0, z1) => x > x0 && x < x1 && z > z0 && z < z1;
const built = (x, z) => Math.hypot(x, z) < 25 || near(x, z, -152, 82, -56, -27) || near(x, z, -60, -44, -26, 50) || near(x, z, -4.2, 4.2, 20, 92);
const open = (x, z) => !built(x, z);
scatter(16, (r, i) => rumah({ seed: i + 1 }), { seed: 14, near: 66, far: 150, keep: (x, z) => open(x, z) && z < -64 && x < 60 });
const aside = (x, z) => open(x, z) && !(z > 0 && Math.abs(Math.atan2(x, z)) < 1.0);
trees('rimbun', 60, { seed: 8, near: 30, far: 170, keep: aside, scale: [0.8, 1.35] });
trees('payung', 26, { seed: 12, near: 36, far: 170, keep: aside, scale: [0.9, 1.4] });
trees('kelapa', 40, { seed: 5, near: 34, far: 160, keep: (x, z) => aside(x, z) && (x > 40 || z < -58), scale: [0.85, 1.15] });
trees('rimbun', 0, { seed: 31, at: [[-25, 40, 0.7], [26, 42, 0.66], [-24, 58, 0.66], [25, 60, 0.62], [-27, 22, 0.8], [29, 20, 0.75], [-28, -14, 0.8], [28, -13, 0.85]] });
trees('renek', 170, { seed: 19, near: 25, far: 80, keep: (x, z) => open(x, z) && !(z > 0 && Math.abs(x) < 19), scale: [0.7, 1.3] });
forest(1500, { near: 172, far: 600, keep: (x) => x > 160 || x < 55 });
grass(30000, { near: 23, far: 92, keep: open });
const traffic = ['#a63f30', '#e4e0d4', '#41637a', '#c7a045', '#59605a'].map((c) => put(car(c), 0, G + 0.14, -34));
const ferry = put(boat(1.25), 92, 0, 0), ferry2 = put(boat(1, '#7a4a35'), 120, 0, -60);
const cut = groundCut({ half: 17, z0: 7.35, z1: 64, top: G + 0.05, depth: 13 });
const clouds = dust([{ t: T.lean + 0.55, x: -7, z: 3, y: G, n: 22, spread: 7, rise: 2.6, life: 2.2 }]);

// 4. CAMERA: what must be in frame at each moment; the engine works out the distance
const ALL = box3(-11, 9, G, G + 32, -8, 8), HEAD = box3(-8, 6, G + 16, G + 31, -5, 5), BASE = box3(-13, 13, G - 11, G + 11, 0, 9);
drone([
  { t: 0, see: ALL, turn: 26, tilt: 6, fill: 1 },
  { t: 2.8, see: ALL, turn: 8, tilt: 8, fill: 0.98 },
  { t: T.build + 1.4, see: ALL, turn: -20, tilt: 15, fill: 0.92 },
  { t: T.fillTank + 0.7, see: HEAD, turn: -40, tilt: 15, fill: 0.85 },
  { t: T.heavy + 0.4, see: ALL, turn: -30, tilt: 11, fill: 0.95 },
  { t: T.soft + 0.4, see: BASE, turn: -9, tilt: 12, fill: 1 },
  { t: T.lean + 1.1, see: box3(-13, 10, G - 6, G + 31, -8, 9), turn: 5, tilt: 10, fill: 1 },
  { t: T.today + 1.1, see: box3(-13, 13, G, G + 31, -13, 13), turn: 36, tilt: 14, fill: 0.98 },
  { t: T.clock + 0.5, see: HEAD, turn: 40, tilt: 7, fill: 0.86 },
  { t: END, see: ALL, turn: 26, tilt: 6, fill: 1 },
]);

// 5. UPDATE: every state is worked out from t alone
const LEAN = 6 * Math.PI / 180;   // a little more than real life, so it reads on a phone
function update(t) {
  const past = t >= T.rewind + 0.17 && t < T.today, now = !past, k = now ? 1 : ramp(t, T.sink - 0.2, T.lean + 0.9);
  tower.rotation.z = LEAN * k + shake(t, T.lean + 0.9, 0.008, 1.8, 2.5);
  tower.position.set(0, G + 0.1 - 0.35 * k, 0);
  floors.forEach((f, i) => size(f, now ? 1 : grow(t, T.build + i * 0.22)));
  size(tank, past ? grow(t, T.build + 1.95) : 0); fluid.scale.y = Math.max(0.01, ramp(t, T.fillTank, T.fillTank + 1.5)); fluid.visible = t > T.fillTank;
  size(cap, t >= T.today ? grow(t, T.today + 0.25) : now ? 1 : 0);
  clocks.forEach((c, i) => size(c, t >= T.today ? grow(t, T.clock - 0.2 + i * 0.05) : now ? 1 : 0));
  scaffold.visible = past && t < T.fillTank + 0.1;
  if (scaffold.visible) scaffold.set((i, [a]) => grow(t, T.build + (a[1] - G) * 0.055, 0.4) * shrink(t, T.fillTank - 0.7));
  cut.set(past ? ramp(t, T.dig, T.dig + 1) : 0, { sag: 1.9 * k, sagAt: -4.5, hit: ramp(t, T.soft, T.soft + 0.15) * (1 - 0.8 * ramp(t, T.soft + 1, T.soft + 1.6)), hitColour: COLOR.merah });
  flash(water, t, [[T.heavy, COLOR.merah]]);
  flash(dial, t, [[T.clock + 0.35, COLOR.oren]]);
  traffic.forEach((c, i) => { const go = i % 2 ? 1 : -1; c.position.x = ((t * 7 + i * 37) % 180 - 90) * go - 25; c.position.z = -34 + go * 2; c.rotation.y = go > 0 ? 0 : Math.PI; c.visible = now; });
  ferry.position.set(92, 0.3 + 0.06 * Math.sin(t * 1.7), 34 - t * 2.4); ferry.rotation.set(0.02 * Math.sin(t * 1.3), Math.PI / 2, 0);
  ferry2.position.set(118, 0.3 + 0.06 * Math.sin(t * 1.5 + 1), -90 + t * 1.8); ferry2.rotation.set(0.02 * Math.sin(t * 1.4), -Math.PI / 2, 0);
  foam(0, 92, ferry.position.z + 9, 3.4, 0.6); foam(1, 118, ferry2.position.z - 8, 3, 0.5);
  clouds.set(t);
}
function overlay(t) {
  blink(t, T.rewind); blink(t, T.today - 0.17);
  label(t, [0, TOP + G + 2.5, 0], 'Tangki air', T.fillTank + 0.4, T.heavy + 1, [190, -90]);
  label(t, [8, G - 4.4, 7.4], 'Tanah lembut', T.soft - 0.1, T.sink + 0.3, [70, 120]);
  arrow(t, [15, G + 16, 8], [7, G + 14, 8], T.stand, END - 0.4);
}

// 6. SOUND, then start
film3d({
  duration: END, update, overlay,
  sfx: [
    { type: 'angin', from: 0, to: END, gain: 0.25 }, { type: 'derit', from: 0.3, to: 1.8, gain: 0.5 },
    { type: 'desir', at: T.rewind - 0.2 }, { type: 'ketuk', from: T.build, to: T.build + 1.9, gain: 0.6 },
    { type: 'air', from: T.fillTank, to: T.fillTank + 1.7 }, { type: 'ting', at: T.heavy }, { type: 'gemuruh', at: T.dig, dur: 1.4, gain: 0.6 }, { type: 'ting', at: T.soft },
    { type: 'gemuruh', at: T.sink - 0.2 }, { type: 'derit', from: T.sink, to: T.lean + 1 }, { type: 'hentak', at: T.lean + 0.8 },
    { type: 'desir', at: T.today - 0.3 }, { type: 'pop', at: T.clock - 0.1 }, { type: 'ting', at: T.clock + 0.35 },
  ],
});
