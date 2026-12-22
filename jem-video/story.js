// "Dah tambah lorong, kenapa makin jem?"  Highway going away from the camera along -z, elevated rail on its right, homes on its left.
import {
  THREE, voice, world, box3, drone, film3d, followShadows, put, block, paint, surface, size, COLOR, flash, dust, Parts, move, boxG, rods, W,
  trees, grass, forest, kedai, lampu, orang, layered, random, camera,
  fleet, motosikal, bas, lori, pagarJalan, lampuJalan, gerbang, jejambatTren, tren, stesen, teres, TERES, bangunan,
  grow, ramp, mix, clamp, label, blink,
} from 'dron';

// 1. BEATS, taken from the voice
const say = await voice();
const END = 38.2;
const T = {
  jem: say('jem'), open: say('tambah') - 0.1, lega: say('lega'), short: say('sekejap'), jem2: say('balik'), why: say('kenapa'), again: say('sebab') - 0.12, people: say('orang'), train1: say('tren'), take: say('bawa'),
  early: say('awal'), together: say('sekali'), newLane: say('lorong', 2), full: say('penuh'), study: say('kajian'), more: say('bertambah'), moreCars: say('bertambah', 2) - 0.45, same: say('hampir'),
  look: say('sekarang'), mrt: say('mrt'), seats: say('muat'), all: say('kalau'), cars: say('sendiri'), count: say('ratus', 2) - 0.25, but: say('tapi'), station: say('stesen'), far: say('jauh'), home: say('rumah'),
  choose: say('pilih'), roadQ: say('tambah', 2), railQ: say('tambah', 3),
};

// 2. WORLD
const G = 3, ROAD = G + 0.15, S = 5.65, MERGE = 20.9, LANES = [1.8, -1.8, -5.4, -9, -12.6], RAIL = 28, TOP = 9.5, STATION = -92, FAR = -1335;
world({ ground: (x, z) => { const d = Math.max(Math.abs(x) * 1.05, z > 0 ? Math.hypot(x, z) : 0); return G + ramp(d, 330, 800) * (8 + 100 * layered(x / 210 + 4, z / 210) ** 1.6); }, water: false, mood: 'siang', shadowReach: 82 });
followShadows();

// 3. OBJECTS
// -- the highway: two lanes, a third that is rolled out, then two more
const aspal = (hex) => paint(hex, { skin: 'aspal', rough: 0.95, envMapIntensity: 0.8 }), lineMat = paint('#e4e2d8', { skin: 'aspal', rough: 0.8 });
const rolled = (hex, front) => surface(hex, { skin: 'aspal', rough: 0.9, uniforms: { front }, extraPars: 'uniform float front;', extra: 'if (wP.z < front) discard;' });
const frontA = { value: 0 }, frontB = { value: 0 }, lane3 = rolled('#4a4b50', frontA), lanes45 = rolled('#47484d', frontB), line3 = rolled('#e4e2d8', frontA), line45 = rolled('#e4e2d8', frontB);
// long strips are cut into short pieces: very long thin triangles leave hairlines over the cars
const strip = (w, h, len, mat) => new THREE.Mesh(new THREE.BoxGeometry(w, h, len, 1, 1, Math.max(1, Math.round(len / 25))).translate(0, h / 2, 0), mat);
const slab = (x0, x1, z0, z1, mat, h = 0.15) => put(strip(x1 - x0, h, z0 - z1, mat), (x0 + x1) / 2, G, (z0 + z1) / 2);
slab(-3.6, 3.9, 260, FAR, aspal('#5a5b5f'));
slab(6.4, 18.2, 260, FAR, aspal('#5a5b5f'));
const strip3 = slab(-7.2, -3.6, 260, FAR, lane3), strip45 = slab(-14.4, -7.2, MERGE + 0.5, FAR, lanes45);
const dashes = (x, z0, mat) => { const p = new Parts(); for (let z = z0; z > -700; z -= 11) p.add(boxG(0.15, 0.02, 4.2), mat, move(x, 0.15, z)); return put(p.build(), 0, G, 0); };
const solidLine = (x, z0, z1, mat) => put(strip(0.15, 0.02, z0 - z1, mat), x, ROAD, (z0 + z1) / 2);
dashes(0, 160, lineMat); dashes(10.3, 160, lineMat); dashes(14.2, 160, lineMat); solidLine(3.55, 260, FAR, lineMat); solidLine(6.75, 260, FAR, lineMat); solidLine(17.9, 260, FAR, lineMat);
const edge2 = solidLine(-3.42, 260, FAR, lineMat), dash3 = dashes(-3.6, 160, line3), edge3 = solidLine(-7.02, 260, FAR, line3), dash4 = dashes(-7.2, MERGE - 8, line45), dash5 = dashes(-10.8, MERGE - 2, line45), edge5 = solidLine(-14.2, MERGE, FAR, line45);
// -- bare soil that shows for a moment before the new lanes are laid
const soilMat = paint('#8f7350', { skin: 'plaster', rough: 1 }), soil3 = slab(-7.6, -3.6, 260, -700, soilMat, 0.05), soil45 = slab(-15, -7.2, MERGE, -700, soilMat, 0.05);
// -- median, rails, lights, signs
slab(3.9, 6.4, 260, FAR, paint('#b5aa92', { skin: 'plaster', rough: 0.95, envMapIntensity: 0.4 }), 0.32); put(strip(0.5, 0.95, 1500, paint('#cbbfa6', { skin: 'plaster', rough: 0.95, envMapIntensity: 0.45 })), 5.15, G + 0.3, -550);
put(lampuJalan(150, -520), 5.15, G + 0.3, 0);
const railFar = put(pagarJalan(-64, -900), 0, G, 0), railNear = put(pagarJalan(230, 58), 0, G, 0); put(pagarJalan(230, -900), 18.9, G, 0);
put(gerbang(-16, 4.9, [1.8, -1.8, -5.4, -9, -12.6]), 0, G, -78); 
// -- slip road from the homes: a street along x, a quarter circle, then a taper into the highway
const ARC = { x: -40, z: 20.9 }, slipMat = aspal('#5f6063');
slab(-330, -40, 53.7, 46.3, slipMat, 0.13);
{ const s = new THREE.Shape(); s.absarc(0, 0, 32.8, 0, Math.PI / 2, false); s.absarc(0, 0, 25.4, Math.PI / 2, 0, true); put(new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth: 0.13, bevelEnabled: false, curveSegments: 48 }).rotateX(Math.PI / 2).translate(0, 0.13, 0), slipMat), ARC.x, G, ARC.z); }
{ const s = new THREE.Shape(); [[-3.6, MERGE + 0.2], [-14.6, MERGE + 0.2], [-14.6, MERGE - 12], [-3.6, MERGE - 78]].forEach(([x, z], i) => s[i ? 'lineTo' : 'moveTo'](x, -z)); put(new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth: 0.12, bevelEnabled: false }).rotateX(-Math.PI / 2), slipMat), 0, G, 0); }
{ const p = new Parts(); for (let x = -150; x < -42; x += 9) p.add(boxG(3, 0.02, 0.14), lineMat, move(x, 0.13, 50)); for (const z of [45.4, 54.6]) p.add(boxG(290, 0.24, 1.7), paint(COLOR.kelabu, { skin: 'batu', rough: 0.95 }), move(-185, 0, z)); put(p.build(), 0, G, 0); }
// -- the homes, two rows facing each other
const HOMES = 16, homeX = (h) => -49 - h * TERES;
for (const [a, seed] of [[0, 3], [8, 7]]) {
  const mid = (homeX(a) + homeX(a + 7)) / 2; put(teres(8, { seed }), mid, G, 34.2); put(teres(8, { seed: seed + 2 }), mid, G, 65.8).rotation.y = Math.PI;
}
// -- rail, station, train
put(jejambatTren(230, -760, TOP), RAIL, G, 0); put(stesen({ top: TOP }), RAIL, G, STATION);
const metro = put(tren(), RAIL - 2.1, G + TOP, 0), metro2 = put(tren(), RAIL + 2.1, G + TOP, 0);
// -- the town and the skyline
for (const [z, n, s] of [[36, 9, 3], [-12, 7, 8], [-60, 8, 2], [-190, 9, 5], [-250, 8, 6]]) put(kedai(n, { seed: s }), 54, G, z).rotation.y = -Math.PI / 2;
for (const [z, n, s] of [[-60, 7, 12], [-105, 7, 15], [-170, 9, 4], [-225, 8, 9]]) put(kedai(n, { seed: s }), -42, G, z).rotation.y = Math.PI / 2;
{ const r = random(12), glassy = ['#5b7f95', '#6b8a93', '#4d6b80', '#7d9399', '#8a8f86'], flat = ['#d8cfbf', '#c9cfc8', '#dcc9b0', '#cfd3d6'];
  for (const [x, z, w, d, h, k] of [[-92, -90, 34, 13, 44, 1], [-108, -150, 34, 13, 50, 1], [-90, -215, 30, 13, 41, 1], [96, -70, 30, 14, 47, 1], [104, -130, 32, 14, 56, 1], [92, 30, 30, 14, 41, 1]]) put(bangunan(w, d, h, { style: 'pangsa', hex: flat[Math.floor(r() * 4)], seed: x }), x, G, z);
  for (let i = 0; i < 54; i++) { const far = 300 + r() * 620, side = r() > 0.5 ? 1 : -1, x = side * (48 + r() * (60 + far * 0.28)), w = 20 + r() * 16; put(bangunan(w, w * (0.75 + r() * 0.4), 55 + r() * 95 + (Math.abs(x) < 120 ? 60 * r() : 0), { hex: glassy[Math.floor(r() * 5)], seed: i }), x, G - 0.5, -far); } }
// -- green
const inBox = (x, z, a, b, c, d) => x > a && x < b && z > c && z < d;
const open = (x, z) => !inBox(x, z, -17, 39, -1500, 300) && !inBox(x, z, -340, -14, 42, 58) && !inBox(x, z, -162, -43, 22, 77) && !inBox(x, z, 46, 64, -290, 78) && !inBox(x, z, -50, -33, -260, -34) && !(Math.hypot(x - ARC.x, z - ARC.z) < 36 && x > -44 && z > 16) && !inBox(x, z, -130, -72, -230, -78) && !inBox(x, z, 74, 124, -145, 45);
const view = (x, z) => open(x, z) && !(z > 60 && x > -46 && x < 70);
trees('payung', 60, { seed: 12, near: 24, far: 300, keep: (x, z) => view(x, z) && z < 40, scale: [0.8, 1.2] });
trees('rimbun', 90, { seed: 8, near: 22, far: 300, keep: (x, z) => view(x, z) && z < 44, scale: [0.75, 1.15] });
trees('kelapa', 26, { seed: 5, near: 40, far: 220, keep: (x, z) => view(x, z) && x < -40, scale: [0.8, 1.05] });
trees('rimbun', 0, { seed: 33, at: Array.from({ length: 16 }, (_, i) => [-22 - (i % 2) * 5, -12 - i * 15, 0.72 + 0.1 * (i % 3)]).concat(Array.from({ length: 14 }, (_, i) => [43, 34 - i * 24, 0.6])) });
trees('renek', 0, { seed: 19, at: Array.from({ length: 70 }, (_, i) => [22.4 + (i % 3) * 0.6, 120 - i * 4.6, 0.8 + 0.25 * (i % 2)]).filter(([, z]) => Math.abs(z - STATION) > 50) });
trees('rimbun', 0, { seed: 41, at: Array.from({ length: 22 }, (_, i) => [-46 - i * 5.4, 82 + 5 * ((i * 7) % 3), 0.62 + 0.12 * ((i * 5) % 4)]) });
trees('renek', 0, { seed: 43, at: Array.from({ length: 60 }, (_, i) => [-44 - i * 2, 78.4 + ((i * 7) % 5) * 0.4, 0.7 + 0.1 * (i % 4)]) });
trees('rimbun', 0, { seed: 47, at: [[-30, 88, 0.7], [-22, 80, 0.62], [-34, 100, 0.72], [-18, 94, 0.6], [-52, 100, 0.7], [-66, 104, 0.75], [-27, 68, 0.6]] });
trees('renek', 90, { seed: 23, near: 20, far: 120, keep: view, scale: [0.7, 1.2] });
forest(1100, { near: 300, far: 900, keep: (x, z) => Math.abs(x) > 130 && (z > -260 || Math.abs(x) > 330) });
grass(30000, { near: 6, far: 125, keep: (x, z) => open(x, z) || inBox(x, z, -17, -15, -120, 14) || inBox(x, z, 19.6, 39, -44, 90) || (Math.hypot(x - ARC.x, z - ARC.z) < 24 && z > 12 && x > -40) });
for (const [i, [x, z]] of [[-52, 44.6], [-63.5, 55.2], [-79, 44.6], [-96, 55.2], [18.8, -72], [20.4, -73], [19.6, -78]].entries()) put(orang(i + 2), x, G + 0.2, z).rotation.y = i * 1.7;
for (let x = -146; x < -44; x += 20) put(lampu(5), x, G + 0.2, 45.2);
// -- traffic
const cars = fleet(1400), bikes = motosikal(16), buses = [bas(), lori(), bas('#8a6a3f'), lori('#b7b3a8', '#5c3f35')].map((o) => put(o));
const puffs = dust(Array.from({ length: 9 }, (_, i) => ({ t: T.open + 0.12 + i * 0.09, x: -5.4, z: 40 - i * 22, y: G, n: 9, spread: 5, rise: 2.4, life: 1.2 })).concat(Array.from({ length: 9 }, (_, i) => ({ t: T.more + 0.12 + i * 0.07, x: -11, z: 12 - i * 24, y: G, n: 9, spread: 7, rise: 2.6, life: 1.2 }))), { opacity: 0.24 });
// -- the long way home: a red dashed arc from the station to a house
const from = [RAIL - 9, G + TOP + 6, STATION + 30], to = [homeX(1), G + 9.5, 34.2], wayPoint = (k) => [mix(from[0], to[0], k), mix(from[1], to[1], k) + 26 * 4 * k * (1 - k) * 0.5, mix(from[2], to[2], k)];
const wayMat = paint('#ff3a2a', { rough: 0.6, emissive: '#ff2d1f', emissiveIntensity: 0.55 }), way = rods(Array.from({ length: 38 }, (_, i) => [wayPoint(i / 38), wayPoint((i + 0.62) / 38), 1.15]), wayMat); way.castShadow = false; way.userData.traffic = true;

// 4. TRAFFIC. Distance driven D(t) is one shared number, so gaps never close by accident.
const STEP = 1 / 240, table = (v) => { const out = [0]; for (let i = 1; i <= END / STEP + 2; i++) out.push(out[i - 1] + v(i * STEP) * STEP); return (t) => { const k = clamp(t / STEP, 0, out.length - 2), i = Math.floor(k); return mix(out[i], out[i + 1], k - i); }; };
const run1 = table((t) => 1.3 + 15 * ramp(t, T.open + 0.5, T.lega + 0.2) * (1 - ramp(t, T.short, T.jem2 + 0.1)) - 0.5 * ramp(t, T.jem2, T.jem2 + 0.4));
const run2 = table((t) => t < T.again ? 0 : mix(28, 0.8, ramp(t, T.newLane - 0.4, T.full + 0.35)));
const busy = (t, i, lane) => 0.4 * Math.sin(i * 0.42 - t * 2.4 + lane * 1.7);   // stop-and-go wave
const softStep = (d, k = 5) => Math.log(1 + Math.exp(clamp(d / k, -30, 30))) * k;
// the slip road, measured backwards from the merge: d metres to go. lane 0 = right (x -9), 1 = left (x -12.6)
const Q = Math.PI / 2, slip = (lane, d) => {
  const r = lane ? 27.4 : 31, arc = r * Q;
  if (d < arc) { const a = d / r; return [ARC.x + r * Math.cos(a), ARC.z + r * Math.sin(a), -a]; }
  return [ARC.x - (d - arc), ARC.z + r, -Q];
};
// each home's car: porch -> turn into the street -> slip road
const TURN = 3.6, OUT = lane => lane ? 48.3 : 51.9, porch = (h, lane) => ({ x: homeX(h) + (lane ? -0.9 : 0.9), z: lane ? 42.2 : 57.8 });
const homeLength = (h, lane) => { const p = porch(h, lane), straight = Math.abs(OUT(lane) - p.z) - TURN; return (ARC.x - p.x - TURN) + (lane ? 27.4 : 31) * Q + straight + TURN * Q; };
const fromHome = (h, lane, gone) => {
  const p = porch(h, lane), s = lane ? 1 : -1, straight = Math.abs(OUT(lane) - p.z) - TURN;
  if (gone < straight) return [p.x, p.z + s * gone, lane ? Math.PI : 0];
  const a = (gone - straight) / TURN; if (a < Q) return [p.x + TURN * (1 - Math.cos(a)), p.z + s * (straight + TURN * Math.sin(a)), lane ? -Math.PI + a : -a];
  return null;
};
// rows of the second act: which home (if any) feeds row k behind the merge point
const D_AT = (t) => 28 * (t - T.again), feeder = new Map();
{ const used = new Set(), claim = (from, until, homes) => { for (let k = Math.ceil(D_AT(from) / S); k < 75; k++) for (const lane of [0, 1]) {
    if (feeder.has(k * 2 + lane)) continue;
    const h = homes.find((q) => !used.has(q * 2 + lane) && k * S - homeLength(q, lane) >= D_AT(from) && k * S - homeLength(q, lane) <= D_AT(until)); if (h === undefined) continue;
    used.add(h * 2 + lane); feeder.set(k * 2 + lane, h); } };
  claim(T.take - 0.75, T.take + 0.7, [0, 1, 2, 3, 4, 5, 6, 7]); claim(T.together - 0.9, T.together + 1.1, [...Array(HOMES).keys()]); }
const parked = []; for (let h = 0; h < HOMES; h++) for (const lane of [0, 1]) if (![...feeder].some(([k, q]) => q === h && k % 2 === lane)) parked.push([h, lane]);

const add = (x, z, turn, id, brake, sz = 1, lift = 0) => cars.add({ x, y: ROAD + lift, z, turn, id, brake, size: sz });
function actOne(t) {
  const D = run1(t), loose = 0.9 * ramp(t, T.open + 0.45, T.lega + 0.35), shut = ramp(t, T.short - 0.1, T.jem2 + 0.1), HOLD = 24, brake = 1 - 0.95 * ramp(t, T.open + 0.5, T.lega) * (1 - ramp(t, T.short + 0.25, T.jem2));
  for (const lane of [0, 1]) for (let i = -48; i < 190; i++) {
    let z = 52 - i * S * (i > 0 ? 1 + loose : 1); if (shut > 0 && i < HOLD) z = mix(z, 52 - HOLD * S * 1.9 + (HOLD - i) * S, shut);
    add(LANES[lane], z - D + busy(t, i, lane) * brake, 0, i * 2 + lane + 400, brake * (0.55 + 0.45 * Math.sin(i * 1.7 + t * 2) ** 2));
  }
  if (t > T.open + 0.9) { const E = 200 * (1 - ramp(t, T.open + 1, T.jem2 + 0.15)); for (let i = -45; i < 26; i++) add(LANES[2], 20 - i * S + E - (D - run1(T.jem2)) * ramp(t, T.jem2 - 0.4, T.jem2) + busy(t, i, 2) * shut, 0, i + 77, 0.15 + 0.85 * shut); }
  for (const [h, lane] of parked.concat([...feeder].map(([k, h]) => [h, k % 2]))) { const p = porch(h, lane); add(p.x, p.z, lane ? Math.PI : 0, h * 2 + lane + 50, 0); }
}
const b2 = (t, k, jam) => 0.05 + jam * (0.5 + 0.45 * Math.sin(k * 1.3 + t * 2) ** 2);
function actTwo(t) {
  const D = run2(t), jam = ramp(t, T.newLane, T.full + 0.2), quick = t > T.newLane + 0.1;
  for (let k = -235; k < 75; k++) {
    const kind = ((k % 3) + 3) % 3, z0 = MERGE + k * S, z = z0 - D, m = k > 0 ? ramp(-(z - MERGE), 0, 26) : 0, w = busy(t, -k, 0) * jam, b = 0.05 + jam * (0.5 + 0.45 * Math.sin(k * 1.3 + t * 2) ** 2);
    const joins = [k > 0 && (kind !== 2) && (k * S > D_AT(T.take + 0.3) || feeder.has(k * 2)), k > 0 && (k % 3 === 0 || k * S > D_AT(T.take + 0.3) || feeder.has(k * 2 + 1))];
    const late = t > T.together - 0.6 ? ramp(-z, 62, 96) : 0;                 // far away the road simply fills up
    if (kind !== 1) add(LANES[0], z + w, 0, k * 5 + 1, b); else { add(mix(LANES[1], LANES[0], joins[0] ? m : 0), z + w, 0, k * 5 + 2, b); if (!joins[0]) add(LANES[1], z + w, 0, k * 5 + 9, b, late); }
    if (kind === 2) add(LANES[1], z + w, 0, k * 5 + 2, b); else if (kind === 0 && !joins[0]) add(LANES[1], z + w, 0, k * 5 + 9, b, late);
    if (!joins[1]) add(LANES[2], z + w, 0, k * 5 + 4, b, k > 0 || quick || late ? late : 0);
    for (const lane of [0, 1]) if (joins[lane]) {
      const id = k * 5 + 11 + lane, target = lane ? LANES[2] : LANES[1], home = feeder.get(k * 2 + lane);
      if (z <= MERGE) { add(mix(lane ? -12.6 : -9, target, m), z + w * m, 0.16 * Math.sin(Math.PI * m), id, b); continue; }
      let d = z - MERGE;
      if (home !== undefined) { const L = homeLength(home, lane), gone = softStep(D - (k * S - L)), p = fromHome(home, lane, gone); if (p) { add(p[0], p[1], p[2], home * 2 + lane + 50, gone > 0.4 ? 0.1 : 0); continue; } d = Math.max(0, L - gone); }
      const [x, q, a] = slip(lane, d); if (x > -320) add(x, q, a, home !== undefined ? home * 2 + lane + 50 : id, b);
    }
    if (t > T.more && k <= 0) for (const lane of [3, 4]) if (z < MERGE - 30) { const at = T.moreCars + 0.05 + 1.35 * clamp((-z - 5) / 260) ** 0.75 + 0.08 * (lane - 3), g = grow(t, at, 0.45); add(LANES[lane], z, 0, k * 5 + lane * 31, b, g, 1.6 * (1 - ramp(t, at, at + 0.22))); }
    if (t > T.more && k > 0 && z < MERGE - 30) for (const lane of [3, 4]) { const at = T.moreCars + 0.05 + 1.35 * clamp((-z - 5) / 260) ** 0.75 + 0.08 * (lane - 3), g = grow(t, at, 0.45); add(LANES[lane], z, 0, k * 5 + lane * 31, b, g, 1.6 * (1 - ramp(t, at, at + 0.22))); }
  }
  if (t > T.newLane - 0.5) {   // the new lane also fills from behind, with cars that never reach the merge point
    const E = 150 * (1 - ramp(t, T.newLane - 0.45, T.full + 0.1)), last = run2(T.all) + 2;
    for (let k = Math.ceil(last / S); k < last / S + 34; k++) add(LANES[2], MERGE + k * S - D + E + busy(t, -k, 2) * jam, 0, k * 5 + 23, b2(t, k, jam));
  }
  for (const [h, lane] of parked) { const p = porch(h, lane); add(p.x, p.z, lane ? Math.PI : 0, h * 2 + lane + 50, 0); }
}
/** Act three: exactly 1,200 cars. */
function actThree(t) {
  const D = 0.35 * Math.max(0, t - T.count);
  for (let lane = 0; lane < 5; lane++) for (let i = 0, rows = lane < 3 ? 248 : 228, ahead = lane < 3 ? 20 : 0; i < rows; i++) {   // 3 x 248 + 2 x 228 = 1,200
    const at = T.cars - 0.25 + 1.75 * (i / 248) ** 0.55 + 0.05 * lane, g = grow(t, at, 0.45);
    add(LANES[lane], MERGE - 0.5 * S - (i - ahead) * S - D + 0.5 * busy(t, i, lane), 0, i * 5 + lane + 9, 0.45 + 0.45 * Math.sin(i * 0.9 + lane + t * 1.8) ** 2, g, 2.2 * (1 - ramp(t, at, at + 0.22)));
  }
}
const oncoming = Array.from({ length: 46 }, (_, i) => { const r = random(i + 60); return { lane: i % 3, gap: Math.floor(i / 3) * 62 + r() * 26, id: Math.floor(r() * 900) }; });

// 5. CAMERA
const N = MERGE;
drone([
  { t: 0, see: box3(-3.4, 3.4, G, G + 5.5, 12, 34), turn: -8, tilt: 8, fill: 1, lens: 1 },
  { t: T.jem + 0.2, see: box3(-4.5, 4, G, G + 6, -4, 36), turn: -5, tilt: 12, fill: 1 },
  { t: T.lega + 0.1, see: box3(-9, 5, G, G + 5, -40, 36), turn: -11, tilt: 24, fill: 1 },
  { t: T.jem2 + 0.4, see: box3(-9, 5, G, G + 5, -34, 34), turn: 4, tilt: 21, fill: 1 },
  { t: T.again + 0.35, see: box3(-18, 5, G, G + 5, -40, 40), turn: 16, tilt: 26, fill: 1 },
  { t: T.people + 1.25, see: box3(-82, -50, G, G + 9, 38, 62), turn: 54, tilt: 25, fill: 1 },
  { t: T.take + 0.9, see: box3(-84, -50, G, G + 9, 38, 62), turn: 46, tilt: 28, fill: 1 },
  { t: T.together - 0.1, see: box3(-100, -38, G, G + 9, 34, 66), turn: 34, tilt: 35, fill: 1 },
  { t: T.newLane + 0.3, see: box3(-18, 4, G, G + 4, -44, 34), turn: -6, tilt: 29, fill: 1 },
  { t: T.full + 0.2, see: box3(-17, 4, G, G + 4, -46, 30), turn: -12, tilt: 26, fill: 1 },
  { t: T.study + 1.3, see: box3(-20, 24, G, G + 12, -130, 24), turn: -8, tilt: 32, fill: 1 },
  { t: T.moreCars + 0.2, see: box3(-17, 6, G, G + 6, -96, 6), turn: 5, tilt: 29, fill: 1 },
  { t: T.same + 0.3, see: box3(-17, 8, G, G + 6, -84, 8), turn: 9, tilt: 24, fill: 1 },
  { t: T.seats + 0.1, see: box3(22, 32, G + 6, G + 14, -32, 34), turn: -47, tilt: 12, fill: 0.98 },
  { t: T.cars, see: box3(-16, 6, G, G + 8, -60, 22), turn: -14, tilt: 17, fill: 1 },
  { t: T.count + 0.9, see: box3(-16, 32, G, G + 14, -190, 22), turn: -6, tilt: 21, fill: 1 },
  { t: T.far + 0.1, see: [...box3(20, 36, G + 4, G + 18, -70, -50), ...box3(-60, -46, G, G + 9, 28, 42)], turn: -30, tilt: 31, fill: 1, lens: 0.5 },
  { t: say('jadi', 2) - 0.2, see: [...box3(20, 36, G + 4, G + 18, -70, -50), ...box3(-60, -46, G, G + 9, 28, 42)], turn: -26, tilt: 29, fill: 1, lens: 0.5 },
  { t: T.roadQ + 0.1, see: box3(-15, 33, G, G + 15, -60, 24), turn: 5, tilt: 15, fill: 1 },
  { t: END, see: box3(-15, 33, G, G + 14, -44, 22), turn: 0, tilt: 11, fill: 1 },
]);

// 6. UPDATE
const show = (list, on) => list.forEach((o) => { o.visible = on; });
function update(t) {
  const first = t < T.again, third = t >= T.all;
  frontA.value = first ? mix(262, -1340, ramp(t, T.open + 0.28, T.open + 1.45) ** 2.2 * 0.999 + (t > T.open + 1.45 ? 0.001 : 0)) : -9999;
  frontB.value = t < T.more ? 999 : third ? -9999 : mix(MERGE + 1, -1340, ramp(t, T.more + 0.2, T.more + 1.35) ** 2.2);
  const wide = first ? ramp(t, T.open, T.open + 0.4) : 1, wider = t < T.more ? 0 : third ? 1 : ramp(t, T.more - 0.05, T.more + 0.35);
  show([strip3, dash3, edge3], !first || t > T.open); show([strip45, dash4, dash5, edge5], t > T.more); edge2.visible = first && t < T.open + 0.35;
  soil3.visible = first && t > T.open; soil3.scale.x = Math.max(0.01, wide); soil3.position.x = -3.6 - 2 * wide; soil45.visible = t > T.more && !third; soil45.scale.x = Math.max(0.01, wider); soil45.position.x = -7.2 - 3.9 * wider;
  railNear.position.x = -4.4 - 3.6 * wide; railFar.position.x = -4.4 - 3.6 * wide - 7.2 * wider;
  cars.begin();
  if (first) actOne(t); else if (!third) actTwo(t); else actThree(t);
  if (!third || t > 0) oncoming.forEach(({ lane, gap, id }, i) => { const z = ((gap + t * (15 + lane * 2.5)) % 980) - 800; if (i % 11 === 5) { const b = buses[Math.floor(i / 11) % 4]; b.position.set([8.4, 12.2, 16.1][lane], ROAD, z); b.rotation.y = Math.PI; } else add([8.4, 12.2, 16.1][lane], z, Math.PI, id, 0.05); });
  cars.end();
  bikes.set(t < T.open + 0.6 || (t > T.full && t < T.all) ? Array.from({ length: 12 }, (_, i) => [0.05 + 0.12 * Math.sin(i + t), ROAD, 62 - i * 17 - ((t * 9) % 60), 0]) : []);
  // trains
  metro.position.z = t < T.again + 0.5 ? 210 - t * 34 : t < T.study ? 260 - (t - T.again) * 46 : t < T.all ? mix(128, -14, ramp(t, T.same - 0.3, T.mrt + 0.5)) - 5 * (t - T.mrt) : t < T.but ? -60 - (t - T.all) * 9 : mix(150, -18, ramp(t, T.choose - 1.6, END + 0.3));
  metro2.position.z = -420 + ((t * 30 + 90) % 760);
  flash(metro.userData.skin, t, [[T.seats + 0.05, COLOR.oren, 0.95], [T.railQ + 0.12, COLOR.oren, 0.75]]);
  flash(lane3, t, [[T.newLane + 0.05, COLOR.merah, 1.35], [T.roadQ + 0.12, COLOR.oren, 0.7]]);
  flash(lanes45, t, [[T.more + 0.25, COLOR.oren, 0.7], [T.roadQ + 0.12, COLOR.oren, 0.7]]);
  way.visible = t > T.but + 0.6 && t < say('jadi', 2) + 0.4; if (way.visible) way.set((i) => ramp(t, T.station - 0.5 + i * 0.034, T.station - 0.35 + i * 0.034) * (1 - ramp(t, say('jadi', 2), say('jadi', 2) + 0.3)));
  puffs.set(t);
}
function overlay(t) {
  blink(t, T.again - 0.17); blink(t, T.all - 0.17);
  label(t, [-5.4, ROAD, -8], 'Lorong baru', T.open + 0.95, T.short + 0.25, [-60, -210]);
  label(t, [homeX(2), G + 9, 34], 'Rumah', T.people + 0.35, T.take + 0.9, [90, -150]);
  label(t, [-5.4, ROAD, -14], 'Lorong baru', T.newLane, T.full + 0.7, [-70, -210]);
  label(t, [-1.8, G + 1.6, -70], 'Kajian di Amerika, 2011', T.study + 0.35, T.more - 0.1, [40, -230]);
  label(t, [RAIL - 2.1, G + TOP + 3.6, -4], '1,200 orang', T.seats, T.all - 0.25, [60, -190]);
  label(t, [-5.4, G + 1.6, -110], '1,200 kereta', T.count, T.but + 0.15, [-40, -230]);
  label(t, [RAIL - 6, G + TOP + 7.6, STATION + 34], 'Stesen', T.but + 0.75, say('jadi', 2) + 0.05, [-130, -50]);
  label(t, to, 'Rumah', T.far, say('jadi', 2) + 0.05, [-60, -150]);
  label(t, [-9, ROAD + 1.5, -26], 'Jalan?', T.roadQ, END + 1, [-30, -260]);
  label(t, [RAIL - 2.1, G + TOP + 3.6, -30], 'Tren?', T.railQ + 0.05, END + 1, [40, -170]);
}

// 7. SOUND
film3d({
  duration: END, update, overlay,
  sfx: [
    { type: 'enjin', from: 0, to: T.all, gain: 0.8 }, { type: 'enjin', from: T.cars, to: END, gain: 0.75 }, { type: 'hon', at: 0.45, gain: 0.55 }, { type: 'hon', at: T.jem + 0.2, gain: 0.8 },
    { type: 'gemuruh', at: T.open, dur: 1.3, gain: 0.6 }, { type: 'desir', at: T.open + 0.3 }, { type: 'desir', at: T.short, gain: 0.8 }, { type: 'hon', at: T.jem2 + 0.35, gain: 0.8 }, { type: 'hon', at: T.jem2 + 0.62, gain: 0.5 },
    { type: 'desir', at: T.again - 0.35 }, { type: 'rel', from: T.train1 - 0.9, to: T.train1 + 1.1, gain: 0.5 }, { type: 'pop', at: T.take - 0.1 }, { type: 'pop', at: T.together, gain: 0.8 }, { type: 'pop', at: T.together + 0.2, gain: 0.8 },
    { type: 'ting', at: T.newLane + 0.05 }, { type: 'hon', at: T.full + 0.3, gain: 0.7 }, { type: 'gemuruh', at: T.more, dur: 1.2, gain: 0.6 }, ...Array.from({ length: 9 }, (_, i) => ({ type: 'pop', at: T.moreCars + 0.05 + i * 0.12, gain: 0.55 })),
    { type: 'rel', from: T.look + 0.2, to: T.all - 0.1, gain: 1 }, { type: 'ting', at: T.seats + 0.05 }, { type: 'desir', at: T.all - 0.35 }, ...Array.from({ length: 13 }, (_, i) => ({ type: 'pop', at: T.cars - 0.25 + i * 0.12, gain: 0.6 })), { type: 'hentak', at: T.count + 0.1, gain: 0.7 },
    { type: 'desir', at: T.station - 0.5 }, { type: 'ting', at: T.far }, { type: 'pop', at: T.roadQ + 0.1 }, { type: 'pop', at: T.railQ + 0.1 }, { type: 'rel', from: T.railQ - 0.3, to: END, gain: 0.6 },
  ],
});
