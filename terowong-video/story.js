// "Bawah Genting ada tren"  The ECRL tunnel under Genting, told in one drone take.
// The mountain is cut open at z = 0; the tunnel runs along x from LEFT to RIGHT. See gunung.js for the two scales.
import { THREE, voice, box3, drone, film3d, followShadows, clamp, mix, ramp, grow, random, mist, camera, pen, W, H, label, flash, blink, size, pit, scene, dust, sunAt, COLOR } from 'dron';
import { air, slice, cable, rock, clearRamp, RAMP, AZ, RAIL, LEFT, RIGHT, SURFACE, TOWER, R, VALLEY } from './gunung.js';
import { train, spin, WHEEL, climb, TILT, lining, bare, roof, tube, lampu, TRAIN } from './tren.js';
import { machine, head, belt, trailers, crew } from './mesin.js';
import { tower, shelf, cars, men, STOP } from './luar.js';
import { rubble, grind, flood, scrape, route, plan, plug } from './kesan.js';
followShadows();

// 1. BEATS
const say = await voice(), END = 42.5;
const T = {
  top: say('atas'), below: say('bawah'), train: say('tren'), pass: say('lalu'), km: say('enam'), belly: say('perut'), why: say('kenapa'), climb: say('panjat'), wheel: say('roda'), steel: say('besi'), rail: say('landasan'), steep: say('curam'), slip: say('tergelincir'),
  so: say('jadi'), pierce: say('tembus'), where: say('mana'), deep: say('dalam', 3), put: say('letak'), tower: say('merdeka'), roof: say('bumbung'), out: say('keluar'), send: say('mereka'), machine: say('mesin'), long: say('panjang'), num: say('dua'), work: say('kerja'), eat: say('makan'), granite: say('granit'),
  fight: say('melawan'), water: say('air'), rock: say('batu', 2), burst: say('meletup'), self: say('sendiri'), years: say('tiga'), open: say('tembus', 2), now: say('sekarang'), you: say('lalu', 2), six: say('enam', 3), end: say('jadi', 2), home: say('kampung'), stop: say('stesen'),
};
const hump = (t, a, b, e = 0.3) => ramp(t, a, a + e) * (1 - ramp(t, b - e, b)), ease = (k, p) => 1 - (1 - clamp(k)) ** p;

// 2. WHERE THINGS ARE
const CT = Math.cos(TILT), ST = Math.sin(TILT), onRamp = (s, h = 0) => [RAMP.x0 + s * CT - h * ST, RAMP.y0 + s * ST + h * CT];
const HOLD = 60, slow = (t) => HOLD - 1.0 + 0.62 * (t - 9.3), STALL = 11.75;             // place of the train on the climb
const climbAt = (t) => { const up = 26 + (slow(9.3) - 26) * ease((t - 7.3) / 2.0, 1.7); if (t < 9.3) return up; const s = slow(Math.min(t, STALL)); return s - 13 * Math.max(0, t - T.slip + 0.25) ** 1.8; };
const FACE = 74, WET = FACE + 4;                                                       // rock face at the first bite, and where the machine is stopped
const headAt = (t) => (t < T.work - 0.35 ? FACE - 12 : t < T.eat ? mix(FACE - 12, FACE, ramp(t, T.work - 0.35, T.eat)) : t < T.burst + 0.75 ? FACE + 4 * ramp(t, T.eat, T.fight + 0.2) : mix(WET, RIGHT + 5.4, ramp(t, T.burst + 0.75, T.open + 0.32)));
const DONE0 = T.open + 0.82, DONE1 = T.open + 1.14;                                       // the finished tunnel sweeps in
const RUN0 = T.now - 0.3, runAt = (t) => STOP - (STOP - 18) * (1 - clamp((t - RUN0) / 3.0)) ** 1.65;
const passAt = (t) => -26 + (t - T.train) * 42;

// 3. CAMERA
const B = box3, tun = (x0, x1, z1 = 1) => B(x0, x1, -4.3, 4.3, -4, z1);
const HOOK = { see: B(-16, 58, 84, 134, -48, 0), turn: 42, tilt: 7, fill: 1, lens: 0.5 };
// the wheels let go: back off along the train, still looking at it
const trainShot = (t) => { const [x, y] = onRamp(climbAt(t) + WHEEL[0] - 4, 1.8), w = t < T.slip - 0.3 ? 6 : 13; return { t, see: B(x - w, x + w, y - w * 0.5, y + w * 0.5, RAMP.z - 1, RAMP.z + 1), turn: 38, tilt: 6, fill: 1, min: 5 }; };
const wheelShot = (t, extra) => { const [x, y] = onRamp(climbAt(t) + WHEEL[0], 0.45); return { t, see: B(x - 0.72, x + 0.72, y - 0.62, y + 0.62, RAMP.z + 0.85, RAMP.z + 0.9), turn: 22, tilt: 5, fill: 1, min: 3.6, lens: 0.8, ...extra }; };
drone([
  { t: 0, ...HOOK },
  { t: T.below - 0.25, see: B(-20, 58, 78, 132, -46, 4), turn: 36, tilt: 7, fill: 1, lens: 0.6 },
  { t: T.below + 0.55, see: B(-22, 56, 40, 122, -10, 0), turn: 32, tilt: 6, fill: 1 },
  { t: T.train + 0.1, see: tun(-4, 20), turn: 50, tilt: 7, fill: 1 },
  { t: T.pass + 0.2, see: tun(26, 58), turn: 56, tilt: 7, fill: 1 },
  { t: T.belly + 0.1, see: B(LEFT, RIGHT, -8, 112, 0, 0), turn: 42, tilt: 7, fill: 1 },
  { t: T.why - 0.35, see: B(LEFT, RIGHT, -8, 112, 0, 0), turn: 34, tilt: 7, fill: 1 },
  { t: T.climb + 0.35, see: B(-120, -52, 8, 48, -7, 0), turn: 34, tilt: 9, fill: 1 },
  wheelShot(9.45), wheelShot(T.rail + 0.2, { turn: 30 }), wheelShot(STALL + 0.45, { turn: 38, tilt: 6 }),
  trainShot(STALL + 0.95), trainShot(T.slip - 0.15),
  { t: T.slip + 0.1, see: B(-112, -52, 12, 48, -7, 0), turn: 38, tilt: 7, fill: 1 },
  { t: T.pierce - 0.2, see: B(LEFT, RIGHT, -8, 112, 0, 0), turn: 26, tilt: 7, fill: 1 },
  { t: T.deep, see: B(-52, 62, -8, 118, 0, 6), turn: 16, tilt: 6, fill: 1 },
  { t: T.tower + 0.9, see: B(-34, 44, -8, 116, 0, 10), turn: 24, tilt: 6, fill: 1 },
  { t: T.roof + 0.55, see: B(-18, 34, 62, 116, 0, 10), turn: 33, tilt: 5, fill: 1 },
  { t: T.out + 0.35, see: B(-24, 36, 48, 114, 0, 10), turn: 26, tilt: 5, fill: 1 },
  { t: T.machine + 0.35, see: tun(-96, -58, 2.5), turn: -58, tilt: 12, fill: 1 },
  { t: T.num + 0.2, see: tun(-20, 2, 2.5), turn: -44, tilt: 9, fill: 1 },
  { t: T.num + 1.25, see: tun(44, 56, 2.5), turn: 2, tilt: 7, fill: 1 },
  { t: T.work + 0.1, see: B(66, 69, -4.4, 4.4, -6, 2.7), turn: 70, tilt: 4, fill: 1 },
  { t: T.eat + 0.45, see: tun(66, 77, 2.5), turn: 60, tilt: 7, fill: 1 },
  { t: T.fight, see: tun(64, 80, 2.5), turn: 50, tilt: 8, fill: 1 },
  { t: T.water + 0.55, see: tun(47, 74, 3), turn: 40, tilt: 11, fill: 1 },
  { t: T.burst, see: B(44, 66, -4.4, 13, -3, 2), turn: 20, tilt: 7, fill: 1 },
  { t: T.self + 0.25, see: B(46, 70, -4.4, 13, -3, 2), turn: 26, tilt: 8, fill: 1 },
  { t: T.years + 0.2, see: tun(88, 108, 2.5), turn: 38, tilt: 12, fill: 1 },
  { t: T.open - 0.1, see: B(141, 161, -4.5, 9.5, -8, 3), turn: 58, tilt: 10, fill: 1 },
  { t: T.open + 0.8, see: B(141, 166, -4.5, 9.5, -10, 4), turn: 55, tilt: 9, fill: 1 },
  { t: T.you + 0.15, see: B(146, 192, -8, 9, -10, 4), turn: 56, tilt: 12, fill: 1 },
  { t: T.end, see: B(240, 284, -8, 8, -10, 8), turn: 46, tilt: 13, fill: 1 },
  { t: T.stop + 0.1, see: B(236, 284, -10, 10, -10, 8), turn: 42, tilt: 12, fill: 1 },
  { t: END, ...HOOK },
]);

// 4. ONE-OFF EVENTS
const floorIn = (x, z) => (z > -0.2 ? -40 : -4.2);
const bang = rubble(150, T.burst + 0.02, (r) => { const a = r() * 6.28, q = Math.sqrt(r()); return { p: [55 + Math.cos(a) * 5.5 * q, 8.4 + Math.sin(a) * 3.2 * q, 0.2 + r() * 0.5], v: [(r() - 0.45) * 7 + Math.cos(a) * 3, 1 + r() * 6 + Math.sin(a) * 3, 3 + r() * 10], s: 0.12 + 0.75 * r() ** 2.6 }; }, floorIn, 5);
const fall = rubble(190, T.open - 0.06, (r) => { const a = r() * 6.28, q = Math.sqrt(r()) * 3.9; return { p: [RIGHT + 0.8 + r() * 0.6, Math.sin(a) * q, AZ + Math.cos(a) * q], v: [3 + r() * 13, r() * 5, (r() - 0.5) * 7], s: 0.16 + 1.0 * r() ** 2.4 }; }, () => -3.15, 9);
const smoke = dust([
  { t: T.burst, x: 55, y: 8, z: 1.5, n: 26, spread: 7, rise: 5, life: 1.5 }, { t: T.open - 0.05, x: RIGHT + 2, y: -1, z: AZ, n: 24, spread: 8, rise: 6, life: 1.5 }, { t: T.open + 0.12, x: RIGHT + 6, y: -3, z: AZ + 1, n: 16, spread: 9, rise: 4, life: 1.4 }, { t: DONE0 - 0.05, x: RIGHT + 2.5, y: -2, z: AZ, n: 30, spread: 6, rise: 7, life: 0.95 },
], { hex: '#cfc4b2', dot: 4.6, opacity: 0.3 });
const haze = dust([0, 0.35, 0.7, 1.05, 1.4, 1.75, 2.1].map((d) => ({ t: T.eat + d, x: FACE + 1 + d * 1.4, y: -1.5, z: 0.6, n: 9, spread: 4.5, rise: 3.5, life: 1.2 })), { hex: '#c9c2b6', dot: 3.4, opacity: 0.22, seed: 8 });
const spray = dust([0.15, 0.45, 0.75, 1.05, 1.4, 1.8, 2.2].flatMap((d) => [[60.7, 1.8], [52.7, 3.2], [45.4, 0.6], [65.6, 2.6]].map(([x, z]) => ({ t: T.water + d, x, y: -3.6, z, n: 5, spread: 2.4, rise: 1.6, life: 0.8 }))), { hex: '#e8f0f3', dot: 1.9, opacity: 0.3, seed: 14 });
const glowIn = [0, 1].map((i) => { const l = new THREE.PointLight('#ffd9a0', 0, 26, 1.5); scene.add(l); return l; });
const steelTrack = []; climb.traverse((o) => { if (o.isMesh && o.material.metalness > 0.7) steelTrack.push(o.material); });

// 5. EVERY FRAME
let headNow = 0, runNow = 0;
function update(t) {
  const far = camera.position.distanceTo(new THREE.Vector3(camera.position.x, camera.position.y, 0)); air(Math.max(20, Math.hypot(camera.position.z, Math.max(0, camera.position.y - 60) * 0.6)));
  const a = t / END * Math.PI * 2; mist.drift.set(0.16 * Math.sin(a), 0.16 * (1 - Math.cos(a))); cable.set(t / END * 2); const cloud = 1 - ramp(t, T.below - 0.5, T.train) + ramp(t, T.stop - 0.2, END); mist.top = mix(34, 74, cloud); mist.amount = mix(0.02, 0.034, cloud);
  // the mountain opens and closes
  const openK = ramp(t, T.below - 0.25, T.train - 0.35), shut = ramp(t, T.home - 0.1, T.stop + 0.35); slice(t > T.home - 0.15 ? mix(0, 232, shut * shut) : mix(200, 0, openK)); if (t > 33.4) pit.max.value.x = mix(260, RIGHT + 0.3, ramp(t, T.years + 0.1, T.open - 0.5)); mist.clear.set(235, 10, t > 33.4 ? 330 * (1 - ramp(t, T.stop + 0.3, END)) : 0);
  // 0 finished tunnel, 1 no tunnel yet (the climb, the tower), 2 machine, 3 finished again
  const none = t > T.why - 0.45 && t < T.send - 0.35, dig = t >= T.send - 0.35 && t < DONE1 + 0.02; headNow = headAt(t);
  const close = mix(RIGHT + 1, LEFT - 1, ramp(t, T.why - 0.45, T.why + 0.35)), reveal = mix(LEFT - 1, 999, ramp(t, T.send - 0.2, T.send + 0.6) ** 3), fin = mix(LEFT, RIGHT + 8, ramp(t, DONE0, DONE1));
  const face = dig ? Math.min(Math.max(t < T.eat ? FACE : 0, headNow + 0.06), reveal) : none ? close : 999; rock.face.value = face; tube.face.value = dig ? face : -999; tube.fin.value = dig ? (t < DONE0 ? -999 : fin) : none ? close : 999;
  lining.visible = !dig ? !none || close > LEFT : t >= DONE0; bare.visible = dig; roof.visible = true; roof.scale.x = 1; roof.visible = !none;
  machine.visible = dig && t > T.send - 0.2; machine.position.x = headNow; trailers.forEach((g) => { const x = headNow + g.position.x; g.visible = x + 5 < reveal && x - 5 > (t < DONE0 ? -999 : fin); }); head.rotation.x = -(t * 0.55 + 2.2 * Math.max(0, t - T.eat) * (t < T.water ? 1 : 0) + (t > T.water ? 2.2 * (T.water - T.eat) : 0) + 9 * ramp(t, T.burst + 0.75, T.open + 0.3)); belt(t * 2.4 + 40 * ramp(t, T.years, T.open));
  grind(t, headNow, hump(t, T.eat - 0.05, T.water + 0.2, 0.25) + 1.4 * hump(t, T.years - 0.2, T.open, 0.2)); haze.set(t); spray.set(t); smoke.set(t);
  flood(t, T.water - 0.08, T.years + 0.25); rock.wet.value = ramp(t, T.water, T.water + 0.8) * (t < 36.5 ? 1 : 0); tube.wetT.value = rock.wet.value; rock.clock.value = t;
  // the rock breaks by itself
  const h = 0.95 * hump(t, T.rock + 0.1, T.burst + 0.85, 0.45); rock.hot.value.set(55, 8.4, 11, h); bang(t, T.years + 0.35); fall(t, DONE1 + 0.25); plug.visible = t > 30 && t < T.open - 0.04;
  rock.near.value = Math.max(hump(t, T.below + 0.4, T.km + 0.9, 0.7), hump(t, T.send + 0.1, T.years + 0.5, 0.6)); rock.glow.value = none ? 0 : 0.9; tube.lamp.value = dig && t < DONE0 ? 0.95 : 1.1 + 0.5 * hump(t, T.km, T.why - 0.3);
  // trees on the climb step aside; the train tries
  const trying = t > T.why - 0.1 && t < T.pierce - 0.35; clearRamp.value = hump(t, T.why - 0.35, T.pierce + 0.6, 0.45); climb.visible = trying;
  let spinA = 0, hot = 0; train.visible = true;
  if (trying) { const s = climbAt(t), [x, y] = onRamp(s); train.position.set(x, y, RAMP.z); train.rotation.z = TILT; const slipA = 26 * Math.max(0, Math.min(t, 14) - STALL) ** 1.25; spinA = s / 0.46 + slipA; hot = 0.9 * hump(t, STALL + 0.15, T.pierce - 0.2, 0.4); const w = [-1.25, 1.25].map((o) => { const [a1, b1] = onRamp(s + WHEEL[0] + 1.25 + o, 0.02); return [a1, b1, RAMP.z + 0.79]; }); scrape(t, w, TILT, hump(t, STALL, T.so - 0.1, 0.15)); }
  else { scrape(t, [[0, 0, 0]], 0, 0); train.rotation.z = 0; if (t < T.why - 0.1) { runNow = passAt(t); train.visible = t > T.below; } else { runNow = runAt(t); train.visible = t > DONE1 - 0.1; } train.position.set(runNow, RAIL, AZ); spinA = runNow / 0.46; }
  spin(spinA, hot); lampu.cabin.value = trying ? 0.12 : t > T.you + 0.5 ? 0.25 : 0.95; lampu.head.value = trying ? 0.35 : 1; steelTrack.forEach((mm) => flash(mm, t, [[T.slip - 0.05, COLOR.merah, 0.55]]));
  // light carried by the train and by the machine
  const inT = train.visible && !trying && t < T.why; glowIn[0].position.set(dig ? headNow - 9 : runNow + TRAIN / 2 + 3, dig ? 3 : 0.6, dig ? 1.5 : 0.2); glowIn[0].intensity = inT ? 30 : dig && t < T.open ? 46 : 0; glowIn[1].position.set(dig ? headNow + 1.6 : runNow, 2.6, dig ? 2.8 : 0.4); glowIn[1].intensity = inT ? 22 : dig && t < T.open ? 30 : 0;
  // the planned line and the tower
  route.visible = t > T.so - 0.1 && t < T.send + 0.4; plan(mix(LEFT - 24, RIGHT + 24, ramp(t, T.so + 0.05, T.pierce + 0.12)), mix(1, 0.55, ramp(t, T.where, T.deep)) * (1 - ramp(t, T.send, T.send + 0.4)) + 0.7 * hump(t, T.pierce, T.pierce + 0.7, 0.15));
  const up = ramp(t, T.tower - 0.15, T.tower + 1.0), away = 1 - ramp(t, T.send - 0.45, T.send + 0.05); tower.visible = up > 0.004 && away > 0.004; tower.scale.set(Math.min(1, up * 4) * away || 0.001, Math.max(up * away, 0.001), Math.min(1, up * 4) * away || 0.001); size(shelf, ramp(t, T.put - 0.2, T.tower) * away);
  // life outside
  cars.begin(); for (let i = 0; i < 8; i++) { const d = ((i / 8 + t / END * 3) % 1) * 140 - 70, u = i % 2; cars.add({ x: 207 + (u ? 1.5 : -1.5), y: VALLEY + 0.18, z: u ? d : -d, turn: u ? Math.PI : 0, id: i * 37 + 5 }); } cars.end();
  men.forEach((o, i) => { o.position.y = -3.2 + (t > T.open && t < T.now ? 0.28 * Math.abs(Math.sin((t - T.open) * 9 + i)) : 0); o.visible = t > T.open - 0.5 && t < T.now + 0.4; });
  // the ground shakes
  const q = (at, amp, dur) => (t < at ? 0 : amp * Math.exp(-(t - at) * dur)), k = q(T.burst, 0.34, 4) + q(T.open - 0.05, 0.42, 3.5) + 0.05 * hump(t, T.eat, T.water, 0.2) + 0.09 * hump(t, T.years - 0.2, T.open, 0.2); if (k > 0.002) { camera.position.x += k * Math.sin(t * 71); camera.position.y += k * Math.sin(t * 93 + 1); camera.updateMatrixWorld(); }
}

// 6. NAMES ON SCREEN
const at2 = (p) => { const v = new THREE.Vector3(...p).project(camera); return [(v.x + 1) / 2 * 1080, (1 - v.y) / 2 * 1920]; };
const draw = (k, fn) => { if (k <= 0) return; const u = W / 1080; pen.save(); pen.scale(u, u); pen.globalAlpha = k; pen.textBaseline = 'middle'; fn(u); pen.restore(); };
const pill = (x, y, text, { font = 32, ink = '#f6f0e4', back = 'rgba(18,22,28,.80)' } = {}) => { pen.font = `600 ${font}px Inter, sans-serif`; const w = pen.measureText(text).width + 44, h = font * 1.95; pen.fillStyle = back; pen.beginPath(); pen.roundRect(x - w / 2, y - h / 2, w, h, h / 2); pen.fill(); pen.fillStyle = ink; pen.textAlign = 'center'; pen.fillText(text, x, y + 2); };
const tag = (t, text, t0, t1) => draw(hump(t, t0, t1, 0.2), () => pill(540, 186, text));
/** Measuring line between two points of the world, with its value. */
function ruler(t, a, b, text, t0, t1, off = [0, 0], hex = '#fff', where = 0.5) { draw(1 - ramp(t, t1 - 0.25, t1), (u) => { const k = ramp(t, t0, t0 + 0.7); if (k <= 0) return; const [x0, y0] = at2(a), [x1, y1] = at2(b), X = mix(x0, x1, k), Y = mix(y0, y1, k), L = Math.hypot(x1 - x0, y1 - y0) || 1, nx = -(y1 - y0) / L * 14, ny = (x1 - x0) / L * 14; pen.strokeStyle = hex; pen.lineWidth = 3.5; pen.shadowColor = 'rgba(0,0,0,.55)'; pen.shadowBlur = 10 * u; pen.beginPath(); pen.moveTo(x0 - nx, y0 - ny); pen.lineTo(x0 + nx, y0 + ny); pen.moveTo(x0, y0); pen.lineTo(X, Y); pen.moveTo(X - nx, Y - ny); pen.lineTo(X + nx, Y + ny); pen.stroke(); pen.shadowColor = 'transparent'; pen.globalAlpha *= ramp(t, t0 + 0.2, t0 + 0.5); pill(clamp(mix(x0, x1, where) + off[0], 150, 930), clamp(mix(y0, y1, where) + off[1], 150, 1230), text, { font: 36 }); }); }
/** One big number at the top. */
const big = (t, value, unit, t0, t1, note = '') => draw(hump(t, t0, t1, 0.22), (u) => { pen.textAlign = 'center'; pen.shadowColor = 'rgba(0,0,0,.6)'; pen.shadowBlur = 26 * u; pen.font = '700 124px Inter, sans-serif'; const w = pen.measureText(value).width; pen.font = '600 50px Inter, sans-serif'; const w2 = pen.measureText(unit).width, x = 540 - (w + 18 + w2) / 2, pw = Math.max(w + 18 + w2, note ? 500 : 0) + 70; pen.shadowBlur = 0; pen.fillStyle = 'rgba(18,22,28,.62)'; pen.beginPath(); pen.roundRect(540 - pw / 2, 150, pw, note ? 226 : 176, 30); pen.fill(); pen.textAlign = 'left'; pen.fillStyle = '#fbf6ea'; pen.font = '700 124px Inter, sans-serif'; pen.fillText(value, x, 236); pen.font = '600 50px Inter, sans-serif'; pen.fillStyle = '#f0c987'; pen.fillText(unit, x + w + 18, 262); if (note) { pen.textAlign = 'center'; pen.font = '600 30px Inter, sans-serif'; pen.fillStyle = 'rgba(246,240,228,.86)'; pen.fillText(note, 540, 336); } });
const MONTHS = ['Jan', 'Feb', 'Mac', 'Apr', 'Mei', 'Jun', 'Jul', 'Ogos', 'Sep', 'Okt', 'Nov', 'Dis'];
function overlay(t) {
  tag(t, 'Genting Highlands', T.top, T.below + 0.1);
  ruler(t, [LEFT, -10, 0], [RIGHT, -10, 0], `${(16.39 * ramp(t, T.km + 0.2, T.belly)).toFixed(2)} km`, T.km + 0.25, T.why - 0.3, [0, 74]);
  tag(t, 'Tak ikut skala', T.km + 0.3, T.why - 0.3); tag(t, 'Kalau panjat gunung…', T.why, T.steep + 0.1);
  { const [wx, wy] = onRamp(climbAt(t) + WHEEL[0] + 0.2, 0.42); label(t, [wx, wy, RAMP.z + 0.84], 'Roda besi', T.wheel + 0.15, STALL + 0.3, [120, 330]); const [rx, ry] = onRamp(climbAt(t) + WHEEL[0] - 0.42, -0.07); label(t, [rx, ry, RAMP.z + 0.79], 'Landasan besi', T.rail + 0.05, STALL + 0.3, [-120, -170]); }
  tag(t, 'Hilang cengkaman', T.steep + 0.15, T.so);
  ruler(t, [30, 0, 1], [30, SURFACE - 3, 1], '750 m', T.where + 0.2, T.send - 0.4, [118, 0], '#fff', 0.6);
  tag(t, 'Tak ikut skala · nisbah tinggi betul', T.deep, T.put + 0.3);
  if (t > T.tower) label(t, [6.5, -R + TOWER * 0.44 * ramp(t, T.tower - 0.15, T.tower + 1), 12], 'Merdeka 118 · 678.9 m', T.tower + 0.35, T.roof + 0.1, [-60, 190]);
  ruler(t, [9, -R + TOWER, 8.6], [9, SURFACE + 0.6, 8.6], '71 m lagi', T.roof + 0.3, T.send - 0.4, [-140, 0], '#f0c987');
  big(t, `${Math.round(266 * ramp(t, T.long, T.num + 0.95))}`, 'meter', T.long - 0.05, T.work - 0.1, 'panjang mesin korek (TBM)');
  label(t, [headNow - 0.4, 2.6, AZ + 3.4], 'Mata pemotong', T.work + 0.2, T.granite, [-140, -230]); label(t, [FACE + 8, 5.4, 0], 'Granit', T.granite - 0.1, T.fight + 0.3, [40, -170]);
  label(t, [60.7, 3.2, 0], 'Air bawah tanah', T.water + 0.2, T.rock + 0.2, [-40, -250]); label(t, [57, 10.6, 0.4], 'Letupan batu', T.burst + 0.05, T.years - 0.05, [70, -190]);
  { const m = Math.round(mix(5, 42, ramp(t, T.years, T.open - 0.05))); draw(hump(t, T.years - 0.15, T.now + 0.05, 0.2), () => pill(540, 200, `${MONTHS[m % 12]} ${2022 + Math.floor(m / 12)}`, { font: 46 })); }
  big(t, `${Math.max(0, Math.min(6, Math.floor(6.99 * ramp(t, T.now + 0.1, T.six + 0.2))))}`, 'minit', T.now + 0.12, T.end + 0.05, 'dalam terowong, pada 160 km/j');
}
// the sun crosses the sky while the years go by, so the machine breaks out into daylight
const light = (t) => { const k = ramp(t, T.years - 0.1, T.open - 0.05) - ramp(t, T.stop - 0.1, END); sunAt(mix(-0.74, 0.62, k), 0.56 + 0.35 * Math.sin(Math.PI * k), 0.52, mix(5.2, 4.1, k)); };
film3d({ duration: END, update, overlay, light, sfx: [
  { type: 'angin', from: 0, to: 2.6, gain: 0.8 }, { type: 'gemuruh', at: T.below - 0.2, gain: 0.9 }, { type: 'desir', at: T.below, gain: 0.7 }, { type: 'rel', from: T.train - 0.6, to: T.km + 1.6, gain: 0.9 }, { type: 'desir', at: T.train + 0.3, gain: 0.7 }, { type: 'ting', at: T.belly + 0.4, gain: 0.7 },
  { type: 'rel', from: T.why, to: 9.4, gain: 0.7 }, { type: 'derit', from: 9.2, to: STALL + 0.1, gain: 0.35 }, { type: 'ting', at: T.wheel + 0.2, gain: 0.5 }, { type: 'derit', from: STALL, to: T.so, gain: 0.95 }, { type: 'retak', at: STALL + 0.05, gain: 0.35 }, { type: 'gemuruh', at: T.slip - 0.15, gain: 0.8 }, { type: 'hentak', at: T.slip, gain: 0.9 },
  { type: 'desir', at: T.so + 0.1 }, { type: 'hentak', at: T.pierce + 0.02, gain: 0.7 }, { type: 'ting', at: T.pierce + 0.05, gain: 0.7 }, { type: 'gemuruh', at: T.tower - 0.15, gain: 0.8 }, { type: 'pop', at: T.tower + 1.0 }, { type: 'ting', at: T.roof + 0.3, gain: 0.7 },
  { type: 'desir', at: T.send - 0.2 }, { type: 'enjin', from: T.send, to: T.work + 0.2, gain: 0.7 }, { type: 'ting', at: T.num + 0.9, gain: 0.7 }, { type: 'enjin', from: T.eat - 0.7, to: T.water, gain: 1 }, { type: 'gemuruh', at: T.eat, gain: 1.1 }, ...[0, 0.35, 0.8, 1.2, 1.7, 2.2].map((d) => ({ type: 'retak', at: T.eat + d, gain: 0.3 })),
  { type: 'air', from: T.water - 0.1, to: T.years + 0.1, gain: 1.1 }, { type: 'percik', at: T.water, gain: 0.9 }, { type: 'retak', at: T.rock + 0.4, gain: 0.5 }, { type: 'retak', at: T.rock + 0.65, gain: 0.6 }, { type: 'retak', at: T.burst, gain: 1 }, { type: 'hentak', at: T.burst, gain: 1 }, { type: 'gemuruh', at: T.burst, gain: 1 },
  { type: 'enjin', from: T.years - 0.3, to: T.open + 0.5, gain: 1 }, { type: 'hentak', at: T.open - 0.03, gain: 1.1 }, { type: 'gemuruh', at: T.open, gain: 1.1 }, { type: 'retak', at: T.open + 0.05, gain: 0.8 }, { type: 'desir', at: DONE0 }, { type: 'rel', from: T.now, to: T.end + 0.1, gain: 1 }, { type: 'desir', at: T.you, gain: 0.9 }, { type: 'ting', at: T.six + 0.2, gain: 0.8 }, { type: 'pop', at: T.stop, gain: 0.7 }, { type: 'angin', from: T.end, to: END, gain: 0.7 },
] });
