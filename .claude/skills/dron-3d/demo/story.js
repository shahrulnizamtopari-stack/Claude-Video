// DEMO: Menara Condong Teluk Intan (no voice recorded: caption times are spread evenly, see script.txt).
// Order to copy for a new film: beats -> world -> objects -> camera -> update -> sound.
import {
  THREE, voice, world, grounds, groundAt, box3, drone, film3d, put, block, tube, group, paint, size, COLOR, flash, rods, foam, burst,
  tree, house, car, boat, scatter, grow, shrink, ramp, mix, shake, arrow, blink,
} from 'dron';

// 1. BEATS: named moments, taken from the spoken words so they move with the voice
const say = await voice();
const END = 25.5;
const T = {
  rewind: say('tahun', 2) - 0.35, build: say('tahun', 2) - 0.1, fillTank: say('simpan'), heavy: say('berat'), soft: say('lembut'),
  sink: say('mendap'), lean: say('condong', 2), today: say('hari'), clock: say('jam'), stand: say('masih'),
};

// 2. WORLD: river town, tower on flat land at the origin
const G = 3;
world({ ground: grounds.sungai({ centre: 92, half: 38, height: G }) });

// 3. OBJECTS
const paving = new THREE.Shape().absarc(0, 0, 19, 0, Math.PI * 2); paving.holes.push(new THREE.Path().absarc(0, 0, 11.6, 0, Math.PI * 2));
put(new THREE.Mesh(new THREE.ExtrudeGeometry(paving, { depth: 0.9, bevelEnabled: false, curveSegments: 32 }).rotateX(-Math.PI / 2), paint('#e4d9c3')), 0, G, 0);
const clay = paint('#a87b4f', { rough: 1 });
const soil = put(tube(11.5, 11.5, 1.6, clay, 48), 0, G - 0.6, 0);
const tower = put(new THREE.Group(), 0, G + 0.4, 0);
const wall = paint('#f7f1e4'), roof = paint(COLOR.bata, { rough: 0.8 }), trim = paint(COLOR.kayu), dark = paint(COLOR.kaca);
const FLOORS = 8, STEP = 3, floors = [];
const radius = (i) => 6.6 - i * 0.42;
for (let i = 0; i < FLOORS; i++) {
  const r = radius(i), f = group(tube(r, r - 0.2, STEP, wall, 8), tube(r + 1.3, r - 0.1, 0.8, roof, 8));
  f.children[1].position.y = STEP - 0.75;
  for (let k = 0; k < 8; k++) {
    const a = ((k + 0.5) / 8) * Math.PI * 2, w = block(1.1, 1.5, 0.3, dark), d = (r - 0.05) * Math.cos(Math.PI / 8);
    w.position.set(Math.sin(a) * d, 0.55, Math.cos(a) * d); w.rotation.y = a; f.add(w);
  }
  f.position.y = i * STEP; tower.add(put(f, 0, i * STEP, 0, tower)); floors.push(f);
}
const TOP = FLOORS * STEP;
const cap = put(group(tube(3.9, 0.3, 3, roof, 8), tube(0.18, 0.05, 2.6, trim, 6)), 0, TOP + 0.1, 0, tower); cap.children[1].position.y = 2.8;
// the water tank stands on top during the story, then the clock storey replaces it
const water = paint(COLOR.biru, { rough: 0.25 });
const tank = put(group(tube(4.1, 4.1, 0.5, trim), tube(3.7, 3.7, 4.4, water), ...[0, 1, 2, 3, 4, 5].map((k) => { const p = block(0.35, 5, 0.35, trim); p.position.set(4 * Math.sin(k * Math.PI / 3), 0, 4 * Math.cos(k * Math.PI / 3)); return p; })), 0, TOP, 0, tower);
const face = paint('#ffffff', { rough: 0.3 }), clocks = [];
for (let k = 0; k < 4; k++) {
  const c = group(new THREE.Mesh(new THREE.CylinderGeometry(1.75, 1.75, 0.4, 32).rotateX(Math.PI / 2), trim), new THREE.Mesh(new THREE.CylinderGeometry(1.5, 1.5, 0.5, 32).rotateX(Math.PI / 2), face));
  const hands = [block(0.16, 1.15, 0.1, dark), block(0.2, 0.8, 0.1, dark)]; hands.forEach((h, i) => { h.position.z = 0.3; h.rotation.z = [-1.05, 0.95][i]; c.add(h); });
  const a = (k + 0.5) * Math.PI / 2 - Math.PI / 8 , r = radius(6) + 0.25; c.position.set(Math.sin(a) * r, 6 * STEP + 1.2, Math.cos(a) * r); c.rotation.y = a;
  tower.add(put(c, c.position.x, c.position.y, c.position.z, tower)); clocks.push(c);
}
// scaffold while it is being built
const poles = [];
for (let k = 0; k < 8; k++) {
  const p = (j) => [9.2 * Math.sin(j * Math.PI / 4), 0, 9.2 * Math.cos(j * Math.PI / 4)], [x, , z] = p(k), [x2, , z2] = p(k + 1);
  for (let y = 0; y < 24; y += 6) poles.push([[x, G + y, z], [x, G + y + 6, z], 0.28], [[x, G + y + 6, z], [x2, G + y + 6, z2], 0.22]);
}
const scaffold = rods(poles, trim);
// the town
const clear = (x, z) => Math.hypot(x, z) > 30 && !(z > 0 && x < 60 && x > -20 && z > Math.abs(x)) && Math.abs(z + 27) > 7;
const roofs = [COLOR.bata, '#c77a4a', '#8d5a48', '#5d7f8c'];
scatter(22, (r) => house(6 + r() * 3, 3.6 + r() * 2.4, 6, roofs[Math.floor(r() * 4)]), { seed: 4, near: 36, far: 85, keep: clear });
scatter(46, (r) => tree(0.9 + r() * 0.7, r() > 0.55), { seed: 8, near: 32, far: 120, keep: clear });
put(block(110, 0.12, 7, paint('#4a4e55')), -10, G + 0.02, -27);
const bush = paint('#4f9a3a', { rough: 0.9 }), petals = ['#ffd21f', '#ff6f91', '#ffffff'].map((c) => paint(c));
scatter(130, (r) => { const leafy = r() > 0.4, k = leafy ? 0.5 + r() * 0.7 : 0.22 + r() * 0.12, b = new THREE.Mesh(new THREE.IcosahedronGeometry(k, 1).scale(1.3, 0.8, 1), leafy ? bush : petals[Math.floor(r() * 3)]); return group(b); }, { seed: 12, near: 21, far: 60, keep: (x, z) => Math.abs(z + 27) > 5 });
const traffic = ['#e23b32', '#f4f4f2', '#2f6bff', '#ffc928'].map((c) => put(car(c), 0, G + 0.14, -27));
const ferry = put(boat(1.3), 78, 0, 0);
const dust = burst([{ t: T.lean + 0.5, x: -6, z: 0, y: G, n: 140, spread: 7, up: 6 }], { hex: '#cdb48a', dot: 0.35 });

// 4. CAMERA: what must be in frame at each moment; the engine works out the distance
const ALL = box3(-12, 9, G, G + 32, -8, 8), HEAD = box3(-9, 6, G + 17, G + 32, -5, 5), BASE = box3(-13, 13, G - 1, G + 13, -10, 10);
drone([
  { t: 0, see: ALL, turn: 24, tilt: 8, fill: 1 },
  { t: 2.6, see: ALL, turn: 8, tilt: 12 },
  { t: T.build + 1.4, see: ALL, turn: -22, tilt: 20, fill: 0.85 },
  { t: T.fillTank + 0.5, see: HEAD, turn: -48, tilt: 24, fill: 0.8 },
  { t: T.heavy + 0.6, see: ALL, turn: -40, tilt: 16 },
  { t: T.soft + 0.5, see: BASE, turn: -12, tilt: 24, fill: 0.95 },
  { t: T.lean + 0.9, see: ALL, turn: 4, tilt: 9 },
  { t: T.today + 1, see: box3(-15, 13, G, G + 32, -13, 13), turn: 42, tilt: 20 },
  { t: T.clock + 0.5, see: HEAD, turn: 32, tilt: 12, fill: 0.85 },
  { t: END, see: ALL, turn: 24, tilt: 8, fill: 1 },
]);

// 5. UPDATE: every state is worked out from t alone
const LEAN = 7 * Math.PI / 180;   // a little more than real life, so it reads on a phone
function update(t) {
  const past = t >= T.rewind + 0.17 && t < T.today, now = !past;
  const k = now ? 1 : ramp(t, T.sink, T.lean + 0.9);
  tower.rotation.z = LEAN * k + shake(t, T.lean + 0.9, 0.012, 2.2, 2.5);
  tower.position.y = G + 0.95 - 0.55 * k; soil.position.y = G - 0.6 - 0.15 * k; soil.rotation.z = LEAN * 0.25 * k;
  floors.forEach((f, i) => size(f, now ? 1 : grow(t, T.build + i * 0.2)));
  size(tank, now ? shrink(t, T.today) * (t >= T.today ? 1 : 0) : grow(t, T.build + 1.75));
  tank.children[1].scale.y = Math.max(0.02, ramp(t, T.fillTank - 0.2, T.fillTank + 1.1));
  size(cap, t >= T.today ? grow(t, T.today + 0.3) : now ? 1 : 0);
  clocks.forEach((c, i) => size(c, t >= T.today ? grow(t, T.clock - 0.15 + i * 0.06) : now ? 1 : 0));
  scaffold.visible = past && t < T.fillTank;
  if (scaffold.visible) scaffold.set((i, [a]) => grow(t, T.build + a[1] * 0.05) * shrink(t, T.fillTank - 0.6));
  flash(water, t, [[T.heavy, COLOR.merah]]);
  flash(clay, t, [[T.soft, COLOR.merah, 0.7]]);
  flash(face, t, [[T.clock + 0.3, COLOR.oren]]);
  traffic.forEach((c, i) => { const go = i % 2 ? 1 : -1; c.position.x = ((t * 9 + i * 29) % 100 - 50) * go - 10; c.position.z = -27 + go * 1.7; c.rotation.y = go > 0 ? 0 : Math.PI; c.visible = now; });
  ferry.position.set(78, 0.15 * Math.sin(t * 2), 40 - t * 3.2); ferry.rotation.set(0.03 * Math.sin(t * 1.6), Math.PI / 2, 0);
  foam(0, 78, ferry.position.z + 9, 5, 0.6);
  dust.set(t);
}
function overlay(t) {
  blink(t, T.rewind); blink(t, T.today - 0.17);
  arrow(t, [13, G + 14, 8], [6, G + 12, 8], T.stand, END - 0.4);
}

// 6. SOUND, then start
film3d({
  duration: END, update, overlay,
  sfx: [
    { type: 'angin', from: 0, to: END, gain: 0.25 }, { type: 'derit', from: 0.3, to: 1.8, gain: 0.5 },
    { type: 'desir', at: T.rewind - 0.2 }, { type: 'ketuk', from: T.build, to: T.build + 1.7, gain: 0.6 },
    { type: 'air', from: T.fillTank - 0.2, to: T.fillTank + 1.3 }, { type: 'ting', at: T.heavy }, { type: 'ting', at: T.soft },
    { type: 'gemuruh', at: T.sink }, { type: 'derit', from: T.sink + 0.2, to: T.lean + 1 }, { type: 'hentak', at: T.lean + 0.8 },
    { type: 'desir', at: T.today - 0.3 }, { type: 'pop', at: T.clock - 0.1 }, { type: 'ting', at: T.clock + 0.3 },
  ],
});
