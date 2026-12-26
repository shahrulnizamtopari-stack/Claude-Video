// "Sengaja bengkok"  Why the Second Penang Bridge is not straight, told in one drone take.
// Modelled along x (Penang island at -x, mainland at +x), bent into its S by `lentur`. See dunia.js, jambatan.js, dasar.js.
import { THREE, voice, box3, drone, film3d, followShadows, laut, fleet, clamp, mix, ramp, camera, pen, W, H, label, flash, sunAt, dust, scene, mist } from 'dron';
import { HALF, bumi } from './dunia.js';
import { lentur, garis, garisHex, jalan, kemas, roadY, S1, BENT_GLSL, HERO, DECK, HIGH, PYLON, LAMA, LAMAX, TOP } from './jambatan.js';
import { kereta, pandu, belah, brek } from './kereta.js';
import { kapal, LEN } from './kapal.js';
import { kaca, buka, naik, menara, TOWER, BED, DEPTH, CUT, PX, dunia, BY, BZ, GH, getah, gegar, cerucuk } from './dasar.js';
followShadows();

// 1. BEATS
const say = await voice(), END = 51.3;
const T = { name: say('kedua'), n24: say('dua'), n17: say('tujuh'), sea: say('laut'), straight: say('lurus'), near: say('dekat'), cheap: say('jimat'), but: say('masalahnya'), long: say('panjang'), eye: say('mata'), same: say('sama'), slow: say('lama-lama'), nod: say('mengantuk'), so: say('jadi'), bend: say('bengkokkan'), curve: say('selekoh'), hand: say('tangan'), steer: say('stereng'), awake: say('celik'),
  mid: say('tengah-tengah'), up: say('naik'), high: say('tinggi'), m30: say('meter'), under: say('bawah'), ship: say('kapal'), pass: say('lalu'), wild: say('gila'), hidden: say('nampak'), pile: say('tiang'), into: say('masuk'), bed: say('dasar'), n120: say('seratus'), m120: say('meter', 2), like: say('macam'), tower: say('bangunan'), n40: say('empat', 2), sunk: say('tertanam'),
  top: say('atas', 2), rubber: say('getah'), made: say('buatan'), quake: say('gempa'), move: say('goyang'), end: say('jadi', 2), team: say('team'), one: say('pertama'), two: say('kedua', 2) };
const hump = (t, a, b, e = 0.3) => ramp(t, a, a + e) * (1 - ramp(t, b - e, b));

// 2. THINGS THAT MOVE
const bentAt = (t) => 1 - ramp(t, T.straight - 0.35, T.straight + 0.95) + ramp(t, T.bend - 0.35, T.bend + 1.0);
const V = 25, carX = (t) => 1010 - V * (t - 12), LANE = 8.3;
const drift = (t) => 1.85 * ramp(t, T.slow - 0.2, T.nod + 0.35) * (1 - ramp(t, T.so - 0.1, T.so + 0.95)), nodAt = (t) => clamp(0.35 * hump(t, T.same - 0.5, T.same + 0.15, 0.28) + 0.65 * hump(t, T.slow, T.slow + 0.6, 0.28) + ramp(t, T.nod - 0.25, T.nod + 0.35) * (1 - ramp(t, T.so - 0.12, T.so + 0.12)));
const lid = (t) => clamp(0.42 * hump(t, T.same - 0.5, T.same + 0.15, 0.28) + 0.66 * hump(t, T.slow, T.slow + 0.6, 0.28) + 0.7 * ramp(t, T.nod - 0.2, T.nod + 0.4) * (1 - ramp(t, T.so - 0.14, T.so + 0.06)));
/** Where the car is, and which way it points. */
function car(t) {
  const x = carX(t), z = LANE + drift(t), p = jalan(x, z), a = jalan(carX(t + 0.05), LANE + drift(t + 0.05)), k = lentur.value, turn = p.turn, side = (LANE + drift(t + 0.05) - z) / (V * 0.05), c2 = k * (S1(x + 14) - 2 * S1(x) + S1(x - 14)) / 196;
  return { ...p, y: roadY(x) + 0.05, turn, side, pitch: Math.atan((roadY(x + 1) - roadY(x - 1)) / 2), steer: clamp(c2 * 330 + side * 7 + 0.03 * Math.sin(t * 2.1), -1.1, 1.1), x0: x };
}
const ride = (t) => { const c = car(t), z = jalan(c.x0, LANE + drift(t) * 0.5); return { x: z.x, y: c.y, z: z.z, turn: -c.turn * 180 / Math.PI }; };
const shipZ = (t) => 6 - 15 * (t - T.ship), openZ = (t) => (t < T.top + 0.2 ? mix(700, CUT, 1 - (1 - clamp((t - T.wild + 0.35) / 1.45)) ** 3) : mix(CUT, 700, clamp((t - T.top - 0.35) / 0.9) ** 2.2));
const quake = (t) => { const k = ramp(t, T.quake, T.quake + 0.3) * (1 - ramp(t, T.end - 0.75, T.end - 0.05)); return k * (0.25 * Math.sin((t - T.quake) * 11.5) + 0.07 * Math.sin((t - T.quake) * 23 + 1)); };

// 3. SEA AND TRAFFIC
const shipU = { shipP: { value: new THREE.Vector2(0, 500) }, lentur };
const sea3 = laut({ height: 0.8, wind: 7.5, toward: [0.9, 0.45], deep: '#0a2b31', shoal: '#1c4b48', uniforms: shipU, pars: `uniform vec2 shipP; ${BENT_GLSL}`, foam: `
  { vec2 w = p - shipP; float back = ${(LEN / 2 + 4).toFixed(1)} + w.y, ax = abs(w.x);   // bow towards -z: water behind the bow
    if (back > 0. && back < 700.) { float arm = 7. + back * .30, along = exp(-back / 170.); fo = max(fo, .95 * along * smoothstep(3.5 + back * .035, 0., abs(ax - arm)) * smoothstep(0., 12., back)); fo = max(fo, .8 * smoothstep(5., 0., ax - 11.5) * step(back, ${(LEN + 6).toFixed(1)}) * smoothstep(0., 10., back) * (.45 + .4 * exp(-back / 40.)));
      float st = back - ${(LEN - 2).toFixed(1)}; if (st > 0.) { float half0 = 9. + st * .05; fo = max(fo, .95 * exp(-st / 150.) * smoothstep(half0, half0 - 5., ax)); calm = max(calm, .8 * exp(-st / 260.) * smoothstep(half0 + 4., half0 - 3., ax)); } }
    float bx = abs(p.x), k = max(0., floor((bx - 237.5) / 55. + .5)), px = bx < 200. ? 120. : 237.5 + 55. * k; vec2 hs = bx < 200. ? vec2(9.5, 26.) : vec2(3.75, 13.5); vec2 e = abs(vec2(bx - px, p.y - lentur * bS(p.x))) - hs; float sd = length(max(e, 0.)) + min(max(e.x, e.y), 0.); if (bx < 2560.) fo = max(fo, .62 * smoothstep(1.5, 0., sd)); }` });
kaca(sea3); kapal.rotation.y = Math.PI;
const cars = fleet(420), LANES = [[8.3, -1, 14, 0.10], [4.6, -1, 16, 0.42], [-8.3, 1, 13, 0.3], [-4.6, 1, 15, 0.7]].map(([z, dir, m, ph], i) => { const gap = V * END / (i === 0 ? 14 : 13 + (i % 3)), v = m * gap / END; return { z, dir, m, gap, ph, v: i === 0 ? V : v, m0: i === 0 ? 14 : m, i }; });
{ // keep the lane beside the hero car free: put the first car in the fast lane 12 m ahead of it when the ride begins
  const L = LANES[1], want = carX(13.2) - 14, now = -L.v * 13.2; L.ph = (((want - now) / L.gap) % 1 + 1) % 1; const A = LANES[0], w0 = carX(0) + A.gap / 2; A.ph = ((w0 / A.gap) % 1 + 1) % 1; }
function traffic(t) {
  cars.begin();
  for (const L of LANES) for (let k = -36; k <= 36; k++) {
    const n = Math.round(L.dir * L.v * END / L.gap), slot = ((k % L.m0) + L.m0) % L.m0, wob = ((slot * 37 + L.i * 11) % 17 / 17 - 0.5) * L.gap * (L.i < 2 ? 0.12 : 0.5), x = (k + L.ph) * L.gap + L.dir * L.v * t + wob;
    if (Math.abs(x) > HALF - 40) continue; const p = jalan(x, L.z); cars.add({ x: p.x, y: roadY(x) + 0.05, z: p.z, turn: -L.dir * Math.PI / 2 - p.turn, id: slot + L.i * 50, size: ramp(HALF - 40 - Math.abs(x), 0, 30) });
  }
  cars.end();
}
const debu = dust([0.1, 0.45, 0.9, 1.3].flatMap((d) => [[-1.2, DECK + 4], [1.4, DECK - 3.4], [0.6, DECK + 3.6]].map(([x, z]) => { const [a, b, c] = dunia(x, BY - 0.1, z); return { t: T.quake + d, x: a, y: b, z: c, n: 5, spread: 0.7, rise: -1.6, life: 1.1 }; })), { hex: '#d8cfbd', dot: 0.5, opacity: 0.35 });

// 4. CAMERA
const B = box3, HOOK = { see: B(-1500, 300, 0, 40, -160, 160), turn: 78, tilt: 9, fill: 1, lens: 0.7 };
const herB = (x0, x1, y0, y1, z0, z1) => B(x0, x1, y0, y1, z0, z1).map((p) => dunia(...p));
drone([
  { t: 0, ...HOOK },
  { t: T.name - 0.4, see: B(-1450, 180, 0, 60, -160, 160), turn: 84, tilt: 11, fill: 1, lens: 0.6 },
  { t: T.n24 + 0.35, see: [...B(-2700, 2560, 0, 60, -170, 170), [-2700, 640, 0]], turn: 91, tilt: 22, fill: 1, lens: 0 },
  { t: T.sea + 0.2, see: [...B(-2700, 2500, 0, 60, -170, 170), [-2700, 640, 0]], turn: 94, tilt: 20, fill: 1, lens: 0 },
  { t: T.near, see: B(-2650, 2300, 0, 60, -170, 170), turn: 92, tilt: 20, fill: 1, lens: 0 },
  { t: T.but - 0.1, see: B(100, 1100, 0, 40, -40, 40), turn: 90, tilt: 14, fill: 1, lens: 0.4 },
  { on: true, t: T.but + 1.45, see: B(-16, 3, 0, 4.5, -5, 3), turn: 93, tilt: 11, fill: 1, lens: 0.8 },
  { on: true, t: T.long + 0.2, see: B(-6, 2.2, 0, 2.2, -2.2, 2.2), turn: 84, tilt: 17, fill: 1, min: 4 },
  { on: true, t: T.eye + 0.5, see: B(-0.95, 0.45, 0.55, 1.45, -0.95, 0.35), turn: 70, tilt: 34, fill: 1, min: 2.6, lens: 0.6 },
  { on: true, t: T.slow + 0.1, see: B(-1.3, 0.8, 0.4, 1.45, -1, 0.7), turn: 74, tilt: 33, fill: 1, min: 3, lens: 0.6 },
  { on: true, t: T.nod + 0.3, see: B(-5, 1.8, 0, 1.45, -1.6, 2.6), turn: 80, tilt: 27, fill: 1, min: 4, lens: 0.6 },
  { on: true, t: T.so + 0.2, see: B(-13, 2, 0, 3, -4, 4), turn: 88, tilt: 17, fill: 1, lens: 0.6 },
  { on: true, t: T.bend + 0.4, see: B(-38, 16, 0, 8, -14, 14), turn: 91, tilt: 24, fill: 1, lens: 0.3 },
  { on: true, t: T.curve + 0.2, see: B(-5, 2.5, 0, 2, -2.6, 2.6), turn: 80, tilt: 29, fill: 1, lens: 0.5, min: 4 },
  { on: true, t: T.hand + 0.05, see: B(-0.82, 0.2, 0.62, 1.32, -0.75, 0.05), turn: 66, tilt: 38, fill: 1, min: 2.1, lens: 0.7 },
  { on: true, t: T.steer + 0.2, see: B(-0.85, 0.25, 0.6, 1.32, -0.8, 0.1), turn: 60, tilt: 36, fill: 1, min: 2.2, lens: 0.7 },
  { on: true, t: T.awake + 0.05, see: B(-14, 2.5, 0, 4, -4, 4), turn: 74, tilt: 16, fill: 1, lens: 0.5 },
  { t: T.up + 0.15, see: B(-200, 330, 0, 97, -30, 30), turn: 56, tilt: 9, fill: 1, lens: 0.4 },
  { t: T.m30 + 0.1, see: B(-140, 140, 0, 99, -20, 20), turn: 36, tilt: 5, fill: 1, lens: 0.4 },
  { t: T.ship + 0.1, see: B(-70, 70, 0, 52, -40, 50), turn: 27, tilt: 6, fill: 1, lens: 0.4 },
  { t: T.wild - 0.35, see: B(-150, 20, -6, 99, -20, 26), turn: 22, tilt: 11, fill: 1, lens: 0.3 },
  { t: T.pile + 0.15, see: B(PX - 27, PX + 27, -26, 37, 0, 26), turn: 19, tilt: 7, fill: 1, lens: 0.4 },
  { t: T.bed + 0.35, see: B(PX - 16, PX + 16, -48, -12, CUT, CUT), turn: 24, tilt: 2, fill: 1, lens: 0.6 },
  { t: T.m120 + 0.1, see: B(PX - 14, PX + 14, BED - DEPTH - 3, BED - DEPTH + 30, CUT, CUT), turn: 25, tilt: 2, fill: 1, lens: 0.6 },
  { t: T.n40 - 0.05, see: B(TOWER[0] - 14, PX + 22, BED - DEPTH - 3, 38, 0, 48), turn: 20, tilt: 3, fill: 1, lens: 0.2 },
  { t: T.sunk + 0.35, see: B(TOWER[0] - 14, PX + 20, BED - DEPTH - 1, 38, 0, 48), turn: 16, tilt: 4, fill: 1, lens: 0.2 },
  { t: T.rubber - 0.15, see: herB(-3, 3, BY - 4, BY + 2, 5, 13), turn: 30, tilt: 2, fill: 1, min: 6, lens: 0.7 },
  { t: T.made + 0.3, see: herB(-1.45, 1.45, BY - 0.5, BY + 1.0, BZ - 0.6, BZ + 0.6), turn: 25, tilt: 1, fill: 1, min: 3.6, lens: 0.7 },
  { t: T.quake + 0.35, see: herB(-1.45, 1.45, BY - 0.5, BY + 1.0, BZ - 0.6, BZ + 0.6), turn: 17, tilt: 1, fill: 1, min: 3.6, lens: 0.7 },
  { t: T.move + 0.45, see: herB(-9, 9, BY - 13, BY + 7, 0, 16), turn: 20, tilt: 3, fill: 1, lens: 0.7 },
  { t: T.team + 0.2, see: B(-620, 20, 0, 97, -60, 30), turn: 27, tilt: 13, fill: 1, lens: 0.3 },
  { t: T.two - 0.1, see: B(-1150, 60, 0, 97, -160, 160), turn: 35, tilt: 14, fill: 1, lens: 0.2 },
  { t: END, ...HOOK },
], { ride });

// 5. EVERY FRAME
function update(t) {
  lentur.value = bentAt(t); buka(openZ(t)); sea3.set(t, camera); kemas(); traffic(t);
  const c = car(t); kereta.position.set(c.x, c.y, c.z); kereta.rotation.set(0, -c.turn + Math.atan(c.side), c.pitch, 'YXZ'); pandu({ steer: c.steer, nod: nodAt(t), roll: V * t }); belah.value = mix(1.62, 1.0, ramp(t, T.eye - 0.45, T.eye + 0.05) * (1 - ramp(t, T.steer + 0.35, T.awake + 0.1))); brek.value = 0;
  const red = hump(t, T.nod - 0.1, T.so + 0.25, 0.14), org = hump(t, T.bend - 0.05, T.curve + 0.75, 0.2); garis.value = Math.max(red, org); garisHex.value.set(red > org ? '#ff2a1c' : '#ff8c1a');
  const z = shipZ(t), on = t > T.mid - 4 && t < T.top + 1; kapal.visible = on; kapal.position.set(0, -1.6 + 0.1 * Math.sin(t * 0.9), z); kapal.rotation.z = 0.006 * Math.sin(t * 0.8); shipU.shipP.value.set(0, on ? z : 9000);
  const up = ramp(t, T.tower - 0.2, T.n40 + 0.45); naik.value = 121 * up; menara.visible = up > 0 && t < T.top + 1.2;
  gegar(quake(t)); flash(getah, t, [[T.rubber, '#ff8c1a', 0.55], [T.move, '#ff8c1a', 0.3]]); flash(cerucuk, t, [[T.n120, '#ff8c1a', 0.7]]); debu.set(t);
}

// 6. NAMES ON SCREEN
const at2 = (p) => { const v = new THREE.Vector3(...p).project(camera); return [(v.x + 1) / 2 * 1080, (1 - v.y) / 2 * 1920]; };
const draw = (k, fn) => { if (k <= 0) return; const u = W / 1080; pen.save(); pen.scale(u, u); pen.globalAlpha = k; pen.textBaseline = 'middle'; fn(u); pen.restore(); };
const pill = (x, y, text, { font = 32, ink = '#f6f0e4', back = 'rgba(18,22,28,.80)' } = {}) => { pen.font = `600 ${font}px Inter, sans-serif`; const w = pen.measureText(text).width + 44, h = font * 1.95; pen.fillStyle = back; pen.beginPath(); pen.roundRect(x - w / 2, y - h / 2, w, h, h / 2); pen.fill(); pen.fillStyle = ink; pen.textAlign = 'center'; pen.fillText(text, x, y + 2); };
const tag = (t, text, t0, t1) => draw(hump(t, t0, t1, 0.2), () => pill(540, 186, text));
/** Measuring line between two points of the world, with its value. */
function ruler(t, a, b, text, t0, t1, off = [0, 0], { hex = '#fff', where = 0.5, grow = 0.7 } = {}) { draw(1 - ramp(t, t1 - 0.25, t1), (u) => { const k = ramp(t, t0, t0 + grow); if (k <= 0) return; const [x0, y0] = at2(a), [x1, y1] = at2(b), X = mix(x0, x1, k), Y = mix(y0, y1, k), L = Math.hypot(x1 - x0, y1 - y0) || 1, nx = -(y1 - y0) / L * 14, ny = (x1 - x0) / L * 14; pen.strokeStyle = hex; pen.lineWidth = 3.5; pen.shadowColor = 'rgba(0,0,0,.55)'; pen.shadowBlur = 10 * u; pen.beginPath(); pen.moveTo(x0 - nx, y0 - ny); pen.lineTo(x0 + nx, y0 + ny); pen.moveTo(x0, y0); pen.lineTo(X, Y); pen.moveTo(X - nx, Y - ny); pen.lineTo(X + nx, Y + ny); pen.stroke(); pen.shadowColor = 'transparent'; pen.globalAlpha *= ramp(t, t0 + 0.2, t0 + 0.5); if (text) pill(clamp(mix(x0, x1, where) + off[0], 150, 930), clamp(mix(y0, y1, where) + off[1], 150, 1230), text, { font: 36 }); }); }
/** One big number at the top. */
const big = (t, value, unit, t0, t1, note = '') => draw(hump(t, t0, t1, 0.22), (u) => { pen.textAlign = 'center'; pen.shadowColor = 'rgba(0,0,0,.6)'; pen.shadowBlur = 26 * u; pen.font = '700 124px Inter, sans-serif'; const w = pen.measureText(value).width; pen.font = '600 50px Inter, sans-serif'; const w2 = pen.measureText(unit).width, x = 540 - (w + 18 + w2) / 2, pw = Math.max(w + 18 + w2, note ? 500 : 0) + 70; pen.shadowBlur = 0; pen.fillStyle = 'rgba(18,22,28,.62)'; pen.beginPath(); pen.roundRect(540 - pw / 2, 150, pw, note ? 226 : 176, 30); pen.fill(); pen.textAlign = 'left'; pen.fillStyle = '#fbf6ea'; pen.font = '700 124px Inter, sans-serif'; pen.fillText(value, x, 236); pen.font = '600 50px Inter, sans-serif'; pen.fillStyle = '#f0c987'; pen.fillText(unit, x + w + 18, 262); if (note) { pen.textAlign = 'center'; pen.font = '600 30px Inter, sans-serif'; pen.fillStyle = 'rgba(246,240,228,.86)'; pen.fillText(note, 540, 336); } });
/** Heavy eyelids closing over the picture. */
function eyelids(k) {
  if (k <= 0.01) return; pen.save(); pen.scale(W / 1080, H / 1920); pen.filter = `blur(${(26 * W / 1080).toFixed(1)}px)`; pen.fillStyle = 'rgba(10,6,5,.96)';
  for (const [y, s, share] of [[0, 1, 0.62], [1920, -1, 0.38]]) { const e = 1920 * share * k * 1.02, m = e * (1 - 0.0) + 40 * k; pen.beginPath(); pen.moveTo(-80, y - s * 90); pen.lineTo(1160, y - s * 90); pen.lineTo(1160, y + s * (e * 1.06 + 150 * k)); pen.quadraticCurveTo(540, y + s * (m - 170 * k), -80, y + s * (e * 1.06 + 150 * k)); pen.closePath(); pen.fill(); } pen.restore();
}
function overlay(t) {
  eyelids(lid(t));
  label(t, [-700, roadY(-700), jalan(-700).z], 'Jambatan Kedua', T.name - 0.15, T.n24 - 0.1, [110, -210]);
  big(t, `${Math.round(24 * ramp(t, T.n24 - 0.15, T.n24 + 0.6))}`, 'kilometer', T.n24 - 0.2, T.n17 - 0.45, 'panjang keseluruhan');
  big(t, (16.9 * ramp(t, T.n17 - 0.3, T.n17 + 0.75)).toFixed(1), 'kilometer', T.n17 - 0.4, T.sea + 0.55, 'atas laut');
  ruler(t, [HALF - 60, 2, 260], [-HALF + 60, 2, 260], '', T.n17 - 0.3, T.sea + 0.5, [0, 0], { grow: 1.1 });
  draw(hump(t, T.n24, T.sea + 0.5, 0.25), () => pill(540, 1210, 'Tak ikut skala', { font: 26, back: 'rgba(18,22,28,.55)' }));
  tag(t, 'Kalau lurus: lagi dekat', T.near - 0.1, T.cheap - 0.12); tag(t, 'Kalau lurus: lagi jimat', T.cheap - 0.08, T.but - 0.1);
  tag(t, 'Terkeluar lorong', T.nod + 0.15, T.so + 0.1); tag(t, 'Selekoh sengaja dibuat', T.bend + 0.2, T.hand - 0.25);
  ruler(t, [66, 0, 17.5], [66, HIGH - 2.6, 17.5], '30 m', T.high + 0.1, T.wild - 0.3, [-105, 0], { hex: '#f0c987' });
  label(t, [0, 24, shipZ(t) + 20], 'Kapal kontena', T.under + 0.1, T.wild - 0.7, [120, 250]);
  label(t, [PX + 6.6, -24, CUT + 1], 'Tiang cerucuk', T.into - 0.15, T.n120 - 0.1, [110, -150]);
  { const k = ramp(t, T.n120 - 0.25, T.m120 + 0.25); big(t, `${Math.round(120 * k)}`, 'meter', T.n120 - 0.3, T.like + 0.1, 'bawah dasar laut'); ruler(t, [PX + 11, BED, CUT], [PX + 11, mix(BED, BED - DEPTH, k), CUT], '', T.n120 - 0.3, T.top + 0.1, [0, 0], { hex: '#f0c987', grow: 0.05 }); }
  label(t, [TOWER[0] + 6, BED - 60, TOWER[2] + 8], `${Math.min(40, Math.round(naik.value / 3))} tingkat`, T.n40 - 0.35, T.top - 0.45, [-60, 260]);
  tag(t, 'Tiang di bahagian kabel tengah', T.n40 + 0.1, T.top - 0.3);
  label(t, dunia(0.86, BY + GH * 0.5, BZ + 0.5), 'Galas getah', T.rubber + 0.05, T.made + 0.9, [60, 270]);
  tag(t, 'Buatan Malaysia', T.made, T.quake - 0.3);
  { const g = quake(t); label(t, dunia(g, BY - 1.6, DECK + 3.9), 'Tiang goyang', T.quake + 0.35, T.end - 0.1, [90, 230]); label(t, dunia(1.2, BY + 1.7, DECK + 3), 'Jalan tenang', T.move - 0.1, T.end - 0.1, [90, -200]); }
  label(t, [LAMAX - 112, 100, LAMA], 'Jambatan Pertama', T.one - 0.2, T.two + 0.65, [40, -150]); label(t, [-400, roadY(-400), jalan(-400).z], 'Jambatan Kedua', T.two - 0.1, END - 0.2, [60, 210]);
}
// for the cut the sun comes round a little, so the wall of soil is lit
const light = (t) => { const k = hump(t, T.wild - 0.4, T.top + 0.9, 1.1), g = hump(t, T.top + 0.2, T.team, 0.8); sunAt(mix(-0.90, -0.62, Math.max(k, g)), mix(0.33, 0.5, k) - 0.08 * g, mix(0.27, 0.66, Math.max(k, g)), 5.0); };
film3d({ duration: END, update, overlay, light, sfx: [
  { type: 'angin', from: 0, to: T.but, gain: 0.7 }, { type: 'air', from: 0, to: 5, gain: 0.45 }, { type: 'desir', at: T.name, gain: 0.7 }, { type: 'ting', at: T.n24 + 0.5, gain: 0.7 }, { type: 'ting', at: T.n17 + 0.7, gain: 0.7 },
  { type: 'desir', at: T.straight - 0.3, gain: 1 }, { type: 'hentak', at: T.straight + 0.55, gain: 0.7 }, { type: 'pop', at: T.near }, { type: 'pop', at: T.cheap }, { type: 'desir', at: T.but + 0.2, gain: 0.8 }, { type: 'enjin', from: T.but + 0.5, to: T.mid + 0.4, gain: 0.75 }, { type: 'rel', from: T.nod - 0.05, to: T.so + 0.3, gain: 0.55 }, { type: 'gemuruh', at: T.nod - 0.2, gain: 0.9 }, { type: 'hon', at: T.so - 0.02, gain: 0.5 },
  { type: 'desir', at: T.bend - 0.3, gain: 1 }, { type: 'ting', at: T.bend + 0.2, gain: 0.8 }, { type: 'pop', at: T.hand }, { type: 'desir', at: T.awake + 0.3, gain: 0.8 }, { type: 'ting', at: T.high + 0.4, gain: 0.7 }, { type: 'air', from: T.m30, to: T.hidden, gain: 0.8 }, { type: 'enjin', from: T.m30, to: T.wild + 0.3, gain: 0.5 },
  { type: 'percik', at: T.wild - 0.1, gain: 0.9 }, { type: 'gemuruh', at: T.wild - 0.2, gain: 1 }, { type: 'desir', at: T.into - 0.2, gain: 0.8 }, { type: 'gemuruh', at: T.n120 - 0.3, gain: 0.9 }, { type: 'hentak', at: T.m120 + 0.2, gain: 0.9 }, { type: 'ketuk', from: T.tower - 0.15, to: T.n40 + 0.45, gain: 0.4 }, { type: 'hentak', at: T.sunk, gain: 0.8 },
  { type: 'desir', at: T.top + 0.15, gain: 1 }, { type: 'ting', at: T.rubber, gain: 0.8 }, { type: 'pop', at: T.made }, { type: 'gemuruh', at: T.quake - 0.05, gain: 1.3 }, { type: 'gemuruh', at: T.quake + 0.9, gain: 1.1 }, { type: 'derit', from: T.quake, to: T.end - 0.2, gain: 0.45 }, { type: 'desir', at: T.end, gain: 0.9 }, { type: 'pop', at: T.one }, { type: 'pop', at: T.two }, { type: 'angin', from: T.end, to: END, gain: 0.7 },
] });
