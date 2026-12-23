// Menara Condong Teluk Intan: looks like eight storeys, but there are only three inside.
import {
  THREE, voice, world, grounds, groundAt, box3, drone, film3d, put, block, tube, group, paint, size, COLOR, flash, rods, foam, dust, streaks, surface, Parts, move,
  boxG, tubeG, prismG, archG, archFrameG, archWindow, curvedRoof, groundCut, trees, grass, forest, kedai, rumah, jalan, car, boat, lampu, orang, scatter,
  grow, shrink, ramp, mix, shake, arrow, label, blink,
} from 'dron';

// 1. BEATS: named moments, taken from the spoken words so they move with the voice
const say = await voice();
const END = 35.5;
const T = {
  count: say('menara') - 0.05, eight: say('lapan'), wrong: say('salah'), inside: say('dalam'), three: say('tiga'), look: say('tengok'), tilt: say('condong'),
  past: say('tahun') - 0.12, store: say('simpan'), tank: say('besi'), heavy: say('berat'), dig: say('tanah') - 0.35, soft: say('lembut'), rain: say('lepas'), flood: say('banjir'), slowly: say('sikit'), sink: say('mendap'), lean: say('condong', 2),
  atLast: say('akhirnya'), drain: say('dikosongkan') - 0.35, less: say('kurang'), today: say('seratus') - 0.25, stand: say('masih'), honest: say('jujur'), ask: say('baru'),
};

// 2. WORLD: a river town, the tower on flat land at the origin
const G = 3;
world({ ground: grounds.sungai({ centre: 108, half: 42, height: G }), water: 'sungai' });

// 3. OBJECTS
const people = [];   // only there today, not in 1885
// -- the tower
// The front of the tower can be opened: a wedge of the shell disappears above the height `level`, and the shell is hollow inside.
const cutU = { level: { value: 99 }, isOpen: { value: 0 }, tInv: { value: new THREE.Matrix4() } }, WEDGE = 1.08, cutPars = 'uniform float level, isOpen; uniform mat4 tInv;';
const shell = (hex, o = {}) => paint(hex, { ...o, uniforms: cutU, extraPars: cutPars, extra: `if (isOpen > .5) { vec3 q = (tInv * vec4(wP, 1.)).xyz; float fl = clamp(floor((q.y - .9) / 3.), 0., 7.); if (q.y > .92 && q.y < 24.88 && (length(q.xz) < (6.5 - .44 * fl) * .924 - .45 || (q.y > level && abs(atan(q.x, q.z)) < ${WEDGE}))) discard; }` });
const wall = shell('#ece3cf', { skin: 'plaster', rough: 0.9 }), trim = shell('#f4efe2', { skin: 'plaster', rough: 0.85 }), roof = shell(COLOR.genting, { skin: 'genting', rough: 0.8 }), roofs = Array.from({ length: 8 }, () => shell(COLOR.genting, { skin: 'genting', rough: 0.8 }));
const beam = shell(COLOR.kayu, { skin: 'kayu', rough: 0.7 }), shutter = shell('#5c4030', { skin: 'kayu', rough: 0.7 }), glass = shell(COLOR.kaca, { rough: 0.12, metal: 0.3 }), stone = paint(COLOR.batu, { skin: 'batu', rough: 0.95 }), brass = paint(COLOR.tembaga, { skin: 'logam', rough: 0.35, metal: 0.8 });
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
  curvedRoof(p, { rIn: r - 0.42, rOut: r + 1.45, drop: 0.95, lift: 0.34, y: STEP + 0.12, tile: roofs[i], under: beam, ribs: i > 5 ? 6 : 8 });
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
const cone = (y) => 5.55 - 0.1355 * (y - 0.9), LEVELS = [0.94, 8.7, 16.6];
const inner = put(new THREE.Group(), 0, 0, 0, tower), tank = put(group(tankParts.build(), fluid, pane), 0, LEVELS[2] + 0.62, 0, inner); tank.scale.set(0.66, 1.14, 0.66);
// -- inside: a round brick shell with only three floors
const lining = new THREE.Mesh(new THREE.CylinderGeometry(cone(24.9), cone(0.9), 24, 64, 12, true).translate(0, 12.9, 0), surface('#e6d6b8', { skin: 'plaster', rough: 0.95, side: THREE.BackSide, emissive: '#e6cfa2', emissiveIntensity: 0.3 })); put(lining, 0, 0, 0, inner); lining.castShadow = false;
const slabs = LEVELS.map((y) => { const m = paint('#b98c5c', { skin: 'kayu', rough: 0.8, emissive: '#4a3018' }); put(tube(cone(y) + 0.25, cone(y) + 0.25, 0.42, m, 64), 0, y - 0.42 + 0.02, 0, inner); return m; });
{ const p = new Parts(), wood = paint('#7a5636', { skin: 'kayu', rough: 0.7, emissive: '#7a5636', emissiveIntensity: 0.15 }), light = paint('#dfeaf0', { emissive: '#e8f0f2', emissiveIntensity: 0.75, rough: 0.6 }), pale = paint('#f1e7d2', { skin: 'plaster', rough: 0.9 });
  LEVELS.forEach((y, i) => {
    const top = LEVELS[i + 1] ?? 24, high = top - y;
    for (const a of [Math.PI - 0.8, Math.PI, Math.PI + 0.8]) p.at(move(Math.sin(a) * (cone(y + 1.5) - 0.2), y + 1.5, Math.cos(a) * (cone(y + 1.5) - 0.2), a + Math.PI, 0.134), () => p.add(archG(1.15, 2.7, 0.05), light).add(archFrameG(1.15, 2.7, 0.14, 0.16), pale).add(boxG(0.07, 2.6, 0.09), wood).add(boxG(1.1, 0.07, 0.09), wood, move(0, 1.4, 0)));
    for (let k = 0; k < 12; k++) { const a = k / 12 * Math.PI * 2; p.rod([0, y - 0.55, 0], [Math.sin(a) * cone(y), y - 0.55, Math.cos(a) * cone(y)], 0.24, wood); }        // joists under the floor
    if (i < 2) {
      const n = 30, step = (k) => { const a = 1.75 + k / n * 3.2, q = y + (k + 1) / n * high, R = cone(q) - 0.75; return [a, q, R]; };
      for (let k = 0; k < n; k++) { const [a, q, R] = step(k); p.add(boxG(1.35, 0.13, 0.62), wood, move(Math.sin(a) * R, q - 0.13, Math.cos(a) * R, a + Math.PI / 2 - Math.PI / 2)); if (k) { const [b, e, S] = step(k - 1); p.rod([Math.sin(b) * (S - 0.7), e + 0.95, Math.cos(b) * (S - 0.7)], [Math.sin(a) * (R - 0.7), q + 0.95, Math.cos(a) * (R - 0.7)], 0.08, wood); } if (k % 3 === 0) p.add(boxG(0.06, 0.95, 0.06), wood, move(Math.sin(a) * (R - 0.7), q, Math.cos(a) * (R - 0.7))); }
      p.add(tubeG(0.3, 0.26, high - 0.7, 16), pale, move(0, y, 0));
    }
  });
  for (const a of [0.4, 1.4, 2.4, 3.4, 4.4, 5.4]) p.add(boxG(0.3, 0.62, 0.3), wood, move(Math.sin(a) * 1.9, LEVELS[2], Math.cos(a) * 1.9));
  put(p.build(), 0, 0, 0, inner); }
[[0, -1.6, 2.1, 0.5], [0, 1.9, 1.4, 3.6], [1, 1.4, 1.9, 5.6]].forEach(([l, x, z, a], i) => { const o = put(orang(i + 5), x, LEVELS[l] + 0.02, z, inner); o.rotation.y = a; people.push(o); });
// -- the cut faces of the wall: brick
{ const brick = paint('#a5573f', { skin: 'batu', rough: 0.95, side: THREE.DoubleSide, uniforms: cutU, extraPars: cutPars, extra: 'if ((tInv * vec4(wP, 1.)).y < level) discard;' });
  for (const s of [-1, 1]) { const p = new Parts(); for (let i = 0; i < FLOORS; i++) { const y = BASE_H + i * STEP, o = radius(i) * 0.966 - 0.02, g = new THREE.Shape([[cone(y), y], [o, y], [o, y + STEP], [cone(y + STEP), y + STEP]].map(([a, b]) => new THREE.Vector2(a, b))); p.add(new THREE.ShapeGeometry(g), brick); } put(p.build(), 0, 0, 0, inner).rotation.y = s * WEDGE - Math.PI / 2; } }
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
for (const [i, [x, z, a]] of [[-11, 9, 2.2], [-12.2, 8.2, -0.9], [13, 3, 1.2], [14, 4.4, 3.4], [10, -13, 0.4], [-15, -6, 1.8], [-16, -4.9, 2.6], [17, -8, 5], [3, 17.4, 3.3], [-5, 18.2, 2.9]].entries()) { const o = put(orang(i + 1), x, G + 0.16, z); o.rotation.y = a; people.push(o); }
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
// -- the flood: a brown sheet over the square, with its own edge where the ground is cut open
const wave = { value: 0 }, mud = paint('#94703f', { rough: 0.3, cut: true, transparent: true, opacity: 0.93, envMapIntensity: 0.45, uniforms: { wave }, extraPars: 'uniform float wave;', extra: `float s1 = n_f(wP.xz * vec2(.16, .42) + wave * vec2(.9, .3)), s2 = n_v(wP.xz * vec2(1.1, 2.4) - wave * vec2(1.6, .5));
  diffuseColor.rgb *= .62 + .6 * s1 + .16 * s2; diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.86, .8, .68), .55 * smoothstep(.62, .7, s1 * .7 + s2 * .3) * smoothstep(.4, .7, s2) + .5 * smoothstep(1.3, .2, abs(length(wP.xz) - 8.6 - .5 * s2)) * smoothstep(.25, .6, s2)); sk.x = s2 * .12 + s1 * .1;` });
const sheet = put(new THREE.Mesh(new THREE.PlaneGeometry(420, 420).rotateX(-Math.PI / 2), mud), -20, G, 0), rim = paint('#7a5a30', { rough: 0.4, transparent: true, opacity: 0.9 }), edges = [[34, 0.03, 0, 7.36], [0.03, 57, -17, 35.7], [0.03, 57, 17, 35.7]].map(([w, d, x, z]) => put(block(w, 1, d, rim), x, G, z));
[sheet, ...edges].forEach((o) => { o.castShadow = false; o.userData.skip = true; });
const rain = streaks(260, { hex: '#e6edf0', width: 0.11, length: 0.07 });
// -- a true vertical next to the tower's own line
const plumbMat = paint('#ffffff', { emissive: '#ffffff', emissiveIntensity: 0.7 }), leanMat = paint('#ffc22e', { emissive: '#ffb31a', emissiveIntensity: 0.9 }), LINE = 31, tiltBy = 6 * Math.PI / 180;
const plumb = rods(Array.from({ length: 22 }, (_, i) => [[0, G + 0.3 + i * LINE / 22, 9.6], [0, G + 0.3 + (i + 0.6) * LINE / 22, 9.6], 0.24]), plumbMat), slant = rods([[[0, G + 0.3, 9.5], [-Math.sin(tiltBy) * LINE, G + 0.3 + Math.cos(tiltBy) * LINE, 9.5], 0.34]], leanMat);
[plumb, slant].forEach((o) => { o.castShadow = false; o.userData.traffic = true; });
const traffic = ['#a63f30', '#e4e0d4', '#41637a', '#c7a045', '#59605a'].map((c) => put(car(c), 0, G + 0.14, -34));
const ferry = put(boat(1.25), 92, 0, 0), ferry2 = put(boat(1, '#7a4a35'), 120, 0, -60);
const cut = groundCut({ half: 17, z0: 7.35, z1: 64, top: G + 0.05, depth: 13 });
const clouds = dust([{ t: T.lean + 0.55, x: -7, z: 3, y: G, n: 22, spread: 7, rise: 2.6, life: 2.2 }]);

// 4. CAMERA: what must be in frame at each moment; the engine works out the distance
const ALL = box3(-11, 9, G, G + 32, -8, 8), INNER = box3(-7, 6, G, G + 27, -4, 4), HIGH = box3(-6, 5, G + 13, G + 30, -4, 4), BASE = box3(-13, 13, G - 11, G + 11, 0, 9), BOTH = box3(-11, 10, G - 7, G + 30, -8, 9);
drone([
  { t: 0, see: ALL, turn: 30, tilt: 6, fill: 1 },
  { t: T.eight, see: box3(-10, 8, G + 1, G + 31, -7, 7), turn: 14, tilt: 9, fill: 1 },
  { t: T.three + 0.1, see: INNER, turn: 3, tilt: 9, fill: 0.98 },
  { t: T.look - 0.1, see: INNER, turn: -7, tilt: 11, fill: 1 },
  { t: T.tilt + 0.1, see: box3(-8, 7, G, G + 32, 2, 9.6), turn: 0, tilt: 5, fill: 1 },
  { t: T.past + 1.5, see: ALL, turn: -24, tilt: 16, fill: 0.95 },
  { t: T.store + 0.3, see: box3(-8, 7, G + 4, G + 31, -5, 5), turn: -14, tilt: 13, fill: 1 },
  { t: T.tank + 0.7, see: HIGH, turn: -10, tilt: 12, fill: 0.92 },
  { t: T.heavy + 0.35, see: HIGH, turn: 4, tilt: 10, fill: 0.96 },
  { t: T.soft + 0.1, see: BASE, turn: 9, tilt: 11, fill: 1 },
  { t: T.flood + 0.75, see: box3(-15, 15, G - 6, G + 16, -4, 9), turn: 6, tilt: 21, fill: 1 },
  { t: T.sink, see: box3(-13, 12, G - 9, G + 20, -4, 9), turn: -6, tilt: 11, fill: 1 },
  { t: T.lean + 0.9, see: BOTH, turn: 0, tilt: 9, fill: 1 },
  { t: T.drain + 0.4, see: box3(-8, 5, G + 11, G + 31, -4, 4), turn: 10, tilt: 11, fill: 0.92 },
  { t: T.less + 0.6, see: box3(-10, 9, G - 3, G + 31, -7, 8), turn: 4, tilt: 9, fill: 1 },
  { t: T.stand, see: box3(-14, 12, G, G + 31, -12, 12), turn: 40, tilt: 15, fill: 1 },
  { t: T.honest + 0.7, see: box3(-13, 7, G, G + 22, 3, 11), turn: 44, tilt: 5, fill: 1 },
  { t: END, see: ALL, turn: 30, tilt: 6, fill: 1 },
]);

// 5. UPDATE: every state is worked out from t alone
const LEAN = 6 * Math.PI / 180;   // a little more than real life, so it reads on a phone
const SAND = '#ffd98a';
function update(t) {
  const past = t >= T.past && t < T.today, now = !past, k = now ? 1 : ramp(t, T.sink - 0.2, T.lean + 0.9);
  tower.rotation.z = LEAN * k + shake(t, T.lean + 0.9, 0.008, 1.8, 2.5);
  tower.position.set(0, G + 0.1 - 0.35 * k, 0); tower.updateMatrixWorld(); cutU.tInv.value.copy(tower.matrixWorld).invert();
  // the opening: a wipe from the top down, closed again the same way
  const first = ramp(t, T.wrong + 0.45, T.inside + 0.35) * (1 - ramp(t, T.look - 0.05, T.look + 0.5)), second = ramp(t, T.store - 0.35, T.store + 0.55) * (1 - ramp(t, T.today - 0.75, T.today - 0.1)), open = Math.max(first, second), level = mix(25.2, 0.9, open);
  cutU.isOpen.value = open > 0.002 ? 1 : 0; cutU.level.value = level; inner.visible = open > 0.002;
  floors.forEach((f, i) => size(f, now ? 1 : grow(t, T.past + 0.2 + i * 0.21)));
  size(cap, now ? 1 : grow(t, T.past + 1.95));
  fluid.scale.y = Math.max(0.01, now ? 0.02 : ramp(t, T.store, T.tank + 0.5) * (1 - ramp(t, T.drain, T.less + 0.3))); fluid.visible = past && fluid.scale.y > 0.012;
  clocks.forEach((c, i) => size(c, (t >= T.today ? grow(t, T.today + 0.3 + i * 0.05) : now ? 1 : 0) * (i === 0 || i === 3 ? (open > 0.002 && level < BASE_H + 6 * STEP + 2.6 ? 0 : 1) : 1)));
  scaffold.visible = past && t < T.store; if (scaffold.visible) scaffold.set((i, [a]) => grow(t, T.past + 0.1 + (a[1] - G) * 0.055, 0.4) * shrink(t, T.store - 0.75));
  cut.set(past ? ramp(t, T.dig, T.dig + 1.1) * (1 - ramp(t, T.today - 0.8, T.today - 0.05)) : 0, { sag: 1.9 * k, sagAt: -4.5, hit: ramp(t, T.soft, T.soft + 0.15) * (1 - 0.8 * ramp(t, T.soft + 0.9, T.soft + 1.5)), hitColour: COLOR.merah });
  // eight roofs light up one by one, then all turn red: wrong
  roofs.forEach((m, i) => flash(m, t, [[T.count + 0.12 + i * CLICK, SAND, T.wrong - T.count - 0.3 - i * CLICK], [T.wrong + 0.02, COLOR.merah, 0.4]]));
  slabs.forEach((m, i) => flash(m, t, [[T.three - 0.1 + i * 0.2, COLOR.oren, 1.4 - i * 0.2]]));
  flash(water, t, [[T.heavy, COLOR.merah, 0.7]]); flash(steel, t, [[say('beban'), COLOR.oren, 0.6]]); flash(dial, t, [[T.stand + 0.1, COLOR.oren, 0.6]]);
  // rain and flood
  const deep = ramp(t, T.flood - 0.5, T.flood + 0.8) * (1 - ramp(t, T.slowly + 0.2, T.sink + 0.4)), high = 2.3 * deep; wave.value = t;
  sheet.visible = deep > 0.01; sheet.position.y = G - 0.15 + high; edges.forEach((e) => { e.visible = deep > 0.05; e.scale.y = Math.max(0.01, high - 0.2); e.position.y = G + 0.05; });
  rain.set(t * 3, ramp(t, T.rain, T.rain + 0.4) * (1 - ramp(t, T.slowly - 0.3, T.slowly + 0.4)), (u, l, o) => o.set(mix(-34, 34, l.a) - u * 3, G + 42 * (1 - u), mix(-26, 30, l.b)));
  // the two lines
  plumb.visible = slant.visible = t > T.look - 0.2 && t < T.past; if (plumb.visible) { plumb.set((i) => ramp(t, T.look + 0.3 + i * 0.022, T.look + 0.42 + i * 0.022)); slant.set(() => ramp(t, T.tilt - 0.6, T.tilt - 0.1)); }
  people.forEach((o) => { o.visible = now; });
  traffic.forEach((c, i) => { const go = i % 2 ? 1 : -1; c.position.x = ((t * 7 + i * 37) % 180 - 90) * go - 25; c.position.z = -34 + go * 2; c.rotation.y = go > 0 ? 0 : Math.PI; c.visible = now; });
  ferry.position.set(92, 0.3 + 0.06 * Math.sin(t * 1.7), 34 - t * 2.4); ferry.rotation.set(0.02 * Math.sin(t * 1.3), Math.PI / 2, 0);
  ferry2.position.set(118, 0.3 + 0.06 * Math.sin(t * 1.5 + 1), -90 + t * 1.8); ferry2.rotation.set(0.02 * Math.sin(t * 1.4), -Math.PI / 2, 0);
  foam(0, 92, ferry.position.z + 9, 3.4, 0.6); foam(1, 118, ferry2.position.z - 8, 3, 0.5);
  clouds.set(t);
}
const CLICK = 0.185, onTower = (x, y, z) => tower.localToWorld(new THREE.Vector3(x, y, z)).toArray();
function overlay(t) {
  blink(t, T.past - 0.17); blink(t, T.today - 0.17);
  const n = Math.min(7, Math.max(0, Math.floor((t - T.count - 0.12) / CLICK))), eave = radius(n) + 1.2;
  label(t, onTower(eave * 0.85, BASE_H + n * STEP + 2.6, eave * 0.5), String(n + 1), T.count + 0.12, T.wrong + 0.35, [110, -30]);
  LEVELS.forEach((y, i) => label(t, onTower(cone(y) * 0.55, y + 0.2, 2.2), `Tingkat ${i + 1}`, T.three - 0.1 + i * 0.2, T.look, [190, -90]));
  label(t, [0, G + LINE * 0.93, 9.6], 'Tegak', T.look + 0.6, T.past - 0.2, [110, -20]);
  label(t, onTower(1.7, LEVELS[2] + 5, 1.5), 'Tangki air', T.tank, T.heavy + 0.7, [170, -150]);
  label(t, [8, G - 4.4, 7.4], 'Tanah lembut', T.soft - 0.1, T.rain + 0.75, [70, 120]);
  arrow(t, [16, G + 17, 8], [7.5, G + 15, 8], T.stand + 0.1, T.honest + 0.1);
}

// 6. SOUND, then start
film3d({
  duration: END, update, overlay,
  sfx: [
    { type: 'angin', from: 0, to: END, gain: 0.22 }, ...Array.from({ length: 8 }, (_, i) => ({ type: 'pop', at: T.count + 0.12 + i * CLICK, gain: 0.6 + i * 0.04 })), { type: 'hentak', at: T.wrong, gain: 0.9 },
    { type: 'desir', at: T.wrong + 0.45 }, ...[0, 1, 2].map((i) => ({ type: 'ting', at: T.three - 0.1 + i * 0.2, gain: 0.7 })), { type: 'desir', at: T.look - 0.05, gain: 0.7 }, { type: 'derit', from: T.tilt - 0.3, to: T.tilt + 0.8, gain: 0.6 },
    { type: 'desir', at: T.past - 0.35 }, { type: 'ketuk', from: T.past + 0.2, to: T.past + 2.1, gain: 0.55 }, { type: 'air', from: T.store, to: T.tank + 0.7, gain: 0.9 }, { type: 'hentak', at: T.heavy, gain: 0.9 },
    { type: 'gemuruh', at: T.dig, dur: 1.4, gain: 0.6 }, { type: 'ting', at: T.soft }, { type: 'air', from: T.rain, to: T.slowly + 0.9, gain: 1.2 }, { type: 'percik', at: T.flood - 0.2, gain: 0.7 },
    { type: 'gemuruh', at: T.sink - 0.2 }, { type: 'derit', from: T.sink, to: T.lean + 1 }, { type: 'hentak', at: T.lean + 0.8 },
    { type: 'air', from: T.drain, to: T.less + 0.4, gain: 0.9 }, { type: 'ting', at: say('beban') }, { type: 'desir', at: T.today - 0.35 }, { type: 'pop', at: T.today + 0.3 }, { type: 'ting', at: T.stand + 0.1 },
  ],
});
