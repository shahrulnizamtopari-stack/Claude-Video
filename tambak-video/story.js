// "Tambak Johor ni, dulu boleh dibuka."  How the causeway got a door for ships, and how it lost it, told in one drone take.
// See dunia.js (strait, shores, sea), tambak.js (causeway, lock, lifting bridge, today's road), kapal.js (ships, trains).
import { THREE, voice, box3, drone, film3d, followShadows, clamp, mix, ramp, camera, pen, W, H, label, sunAt, dust, blink, cross, scene, sky, mood, hazeU, random, noise, Parts, move, boxG, tubeG, foto } from 'dron';
import { sea3, lautU, buka, kotaU, pekan, tex, bumi, BED, FAR } from './dunia.js';
import { bentuk, irisan, tU, relU, landasan, kunci, pondok, kunciU, pintu, jambatan, angkat, moden, papak, LAMPU, modenU, sesak, batuM, tinggi, TOP, GAP } from './tambak.js';
import { wap, tongkang, tongkangBatu, keretapi, barisan, feri } from './kapal.js';
followShadows();

// 1. BEATS
const say = await voice(), END = 53.8;
const T = { open: say('boleh'), opened: say('dibuka'), ships: say('kapal'), past: say('lalu'), before: say('sebelum'), train: say('keretapi'), ferry: say('feri'), six: say('enam'), short: say('memang'), y1919: say('sembilan'), they: say('mereka'), close: say('tambak', 3), rock: say('batu'), tons: say('berjuta'), but: say('tapi'), sea: say('laut', 2), shut: say('tertutup'), want: say('nak'), where: say('mana'), so: say('jadi', 2), side: say('johor', 2), door: say('pintu'), over: say('atas'), bridge: say('jambatan'), t570: say('lima'), lift: say('boleh', 2), up: say('angkat'), year: say('setahun'), n13: say('tiga'), ship3: say('kapal', 3), after: say('lepas'), war: say('perang'), jan: say('januari'), japan: say('jepun'), near: say('dekat'), blown: say('letup'), twice: say('kali'), not: say('bukan'), brit: say('british'), wreck: say('jambatan', 2), gone: say('hancur'), cut: say('putus'), m21: say('dua', 3), meter: say('meter'), after2: say('lepas', 2), road: say('jalan', 2), fixed: say('dibaiki'), but2: say('tapi', 2), door2: say('pintu', 2), never: say('pernah'), back: say('balik'), until: say('sampai'), stuck: say('tersekat'), so3: say('jadi', 3), you: say('kau'), openq: say('buka'), leave: say('biar') };
const hump = (t, a, b, e = 0.3) => ramp(t, a, a + e) * (1 - ramp(t, b - e, b)), key = (t, K) => { let i = 0; while (i < K.length - 1 && t >= K[i + 1][0]) i++; const a = K[i], b = K[i + 1]; return b ? mix(a[1], b[1], ramp(t, a[0], b[0])) : a[1]; };
const lin = (t, K) => { let i = 0; while (i < K.length - 1 && t >= K[i + 1][0]) i++; const a = K[i], b = K[i + 1]; return b ? mix(a[1], b[1], clamp((t - a[0]) / (b[0] - a[0]))) : a[1]; };
const B1 = T.before - 0.1, E1 = T.blown - 0.02, E2 = T.twice - 0.02, ZC = 38;       // back to 1909; the two blasts; where the sea is cut open

// 2. STATE OF THE CAUSEWAY
const depan = (t) => (t < B1 ? FAR + 60 : lin(t, [[B1, -90], [T.they - 0.1, -90], [T.close + 0.4, -46], [T.rock, 14], [T.tons, 34], [T.tons + 1.5, 66], [T.but + 0.1, 210], [T.sea + 0.1, FAR + 60]]));
const keadaan = (t) => ({ depan: depan(t), lubang: t < B1 ? 1 : t > T.openq - 0.9 ? 1 : ramp(t, T.side - 0.3, T.door - 0.2) * (1 - ramp(t, T.road - 0.2, T.fixed)), celah: t < E2 ? 0 : ramp(t, E2, E2 + 0.35), isi: ramp(t, T.after2 + 0.1, T.road + 0.45), lebar: t < B1 ? 1 : ramp(t, T.until - 0.1, T.until + 0.7) });

// 3. CAMERA
const B = box3, HOOK = { see: B(-6.7, 23.7, 1.1, 10.9, -12.7, 7.7), turn: 60, tilt: 17, fill: 1, lens: 0.25, fov: 40 };
drone([
  { t: 0, ...HOOK },
  { t: T.opened, see: B(-6.9, 23.9, 1.2, 13.8, -13.8, 7.8), turn: 63, tilt: 13, fill: 1, lens: 0.25, fov: 40 },
  { t: T.past + 0.1, see: B(-8.5, 26.5, 1.2, 13.8, -11.8, 9.8), turn: 58, tilt: 11, fill: 1, lens: 0.25, fov: 40 },
  { t: T.before + 0.4, see: B(-19.1, 19.1, 0.9, 13.1, -25.7, 31.7), turn: 30, tilt: 14, fill: 1, lens: 0.2, fov: 40 },
  { t: T.ferry, see: B(-10.7, 12.7, 0.8, 9.2, -2.7, 30.7), turn: 36, tilt: 12, fill: 1, lens: 0.3, fov: 38 },
  { t: T.six + 1.2, see: B(-10, 10, 0.8, 8.2, -22.7, 10.7), turn: 26, tilt: 14, fill: 1, lens: 0.3, fov: 38 },
  { t: T.short + 0.4, see: B(-16.4, 18.4, 0.7, 9.3, -97.3, -60.7), turn: 14, tilt: 15, fill: 1, lens: 0.3, fov: 38 },
  { t: T.they, see: B(-20.9, 20.9, 0.7, 9.3, -77.6, -18.4), turn: 14, tilt: 16, fill: 1, lens: 0.2, fov: 40 },
  { t: T.rock, see: B(-18, 22, -10.1, 8.1, 11.5, 42.5), turn: 17, tilt: 9, fill: 1, lens: 0.2, fov: 40 },
  { t: T.tons + 1.2, see: B(-20, 20, -12, 7, 30.5, 39.5), turn: 12, tilt: 6, fill: 1, lens: 0.2, fov: 40 },
  { t: T.but + 0.2, see: B(-26.1, 26.1, -3, 11, 5.2, 74.8), turn: 10, tilt: 19, fill: 1, lens: 0.1, fov: 42 },
  { t: T.shut + 0.3, see: B(-38.8, 32.8, 1.2, 12.8, -14.2, 44.2), turn: 2, tilt: 24, fill: 1, lens: 0.1, fov: 42 },
  { t: T.where + 0.1, see: B(-49, 1, 1.2, 12.8, -11.2, 17.2), turn: -24, tilt: 14, fill: 1, lens: 0.25, fov: 40 },
  { t: T.side, see: B(-11.4, 23.4, 0.5, 7.5, -12.2, 12.2), turn: 34, tilt: 25, fill: 1, lens: 0.2, fov: 40 },
  { t: T.door + 0.5, see: B(5.8, 30.2, -1.4, 6.4, -8.7, 8.7), turn: 58, tilt: 22, fill: 1, lens: 0.3, fov: 38 },
  { t: T.t570, see: B(-10.2, 14.2, 0.8, 12.2, -14.2, 10.2), turn: 48, tilt: 12, fill: 1, lens: 0.3, fov: 38 },
  { t: T.up + 0.5, see: B(-9.7, 21.7, 1.4, 19.6, -14.3, 8.3), turn: 56, tilt: 10, fill: 1, lens: 0.25, fov: 40 },
  { t: T.n13 + 0.3, see: B(-11, 29, 1.2, 17.8, -12.3, 10.3), turn: 60, tilt: 12, fill: 1, lens: 0.25, fov: 42 },
  { t: T.after + 0.2, see: B(-26, 28, 1.3, 18.7, -14, 40), turn: 26, tilt: 14, fill: 1, lens: 0.1, fov: 42 },
  { t: T.jan + 0.8, see: B(-43.5, 43.5, 3.3, 46.7, -107.6, 57.6), turn: 12, tilt: 8, fill: 1, lens: 0, fov: 42 },
  { t: T.near, see: B(-20, 20, 1.8, 20.2, -11.8, 49.8), turn: 22, tilt: 12, fill: 1, lens: 0.1, fov: 42 },
  { t: T.blown + 0.2, see: B(-20, 20, 2.3, 25.7, -11.7, 51.7), turn: 27, tilt: 12, fill: 1, lens: 0.1, fov: 42 },
  { t: T.not + 0.6, see: B(-27.8, 27.8, 2.6, 37.4, -12.8, 56.8), turn: 32, tilt: 12, fill: 1, lens: 0, fov: 42 },
  { t: T.wreck, see: B(-11.2, 17.2, 1.2, 12.8, -15.5, 9.5), turn: 50, tilt: 13, fill: 1, lens: 0.2, fov: 40 },
  { t: T.gone + 0.3, see: B(-7.7, 15.7, 0.9, 10.1, -12.9, 7.9), turn: 56, tilt: 15, fill: 1, lens: 0.3, fov: 40 },
  { t: T.cut + 0.5, see: B(-8.8, 12.8, -1.2, 6.2, 32.7, 59.3), turn: 50, tilt: 24, fill: 1, lens: 0.3, fov: 40 },
  { t: T.meter + 0.2, see: B(-8.6, 10.6, -1.1, 6.1, 34, 58), turn: 58, tilt: 22, fill: 1, lens: 0.3, fov: 40 },
  { t: T.road + 0.3, see: B(-13.2, 15.2, 0.7, 7.3, -4.2, 54.2), turn: 44, tilt: 20, fill: 1, lens: 0.2, fov: 40 },
  { t: T.door2 + 0.4, see: B(-16.1, 23.1, 1.2, 12.8, -11.7, 11.7), turn: 40, tilt: 21, fill: 1, lens: 0.2, fov: 40 },
  { t: T.back, see: B(-16.1, 23.1, 1.2, 12.8, -11.7, 11.7), turn: 35, tilt: 22, fill: 1, lens: 0.2, fov: 40 },
  { t: T.stuck, see: B(-34.8, 34.8, 2, 28, -50.2, 80.2), turn: 20, tilt: 19, fill: 1, lens: 0, fov: 42 },
  { t: T.you, see: B(-14.2, 24.2, 1.2, 12.8, -15, 15), turn: 44, tilt: 19, fill: 1, lens: 0.2, fov: 40 },
  { t: END, ...HOOK },
]);

// 4. THINGS THAT MOVE
const kapal0 = wap('#e9e7df', '#2f5d8a'), W1 = wap(), W2 = wap('#2c3a33', '#c9a24a'), TK = [tongkang(true), tongkang(false), tongkang(true)], BR = [tongkangBatu(batuM), tongkangBatu(batuM)], FE = feri(), KA = keretapi(3), YARD = [-13, -6.5, 6.5, 13].map((x, i) => { const o = barisan(6 + i % 2); o.position.set(x, 3.35, -76 - 49 + (i % 3) * 2); return o; });
const jeti = (() => { const p = new Parts(), k = foto(tex.papan, { hex: '#7a6048', size: 2, bump: 0.8, gain: 1.4 }); p.add(boxG(12, 0.35, 34), k, move(0, 2.4, -62)); for (let i = 0; i < 9; i++) for (const x of [-5.4, -1.8, 1.8, 5.4]) p.add(tubeG(0.24, 0.22, 12, 10), k, move(x, -9.6, -77 + i * 4)); for (const s of [-1, 1]) for (let i = 0; i < 4; i++) p.add(tubeG(0.3, 0.26, 14, 10), k, move(s * 6.6, -9, -50 + i * 2.2)); for (const c of [-2.1, 2.1]) for (const s of [-0.5, 0.5]) p.add(boxG(0.08, 0.15, 34), k, move(c + s, 2.75, -62)); const o = p.build(); scene.add(o); o.traverse((c) => { c.userData.skip = true; c.raycast = () => {}; }); return o; })();
// one billow of smoke, lit from the upper left, with soft edges that never reach the border of the picture
const lembut = (() => { const r = random(3), n = 256, c = document.createElement('canvas'); c.width = c.height = n; const g = c.getContext('2d'); for (let i = 0; i < 150; i++) { const a = r() * 6.28, d = 62 * r() ** 0.6, x = 128 + Math.cos(a) * d, y = 128 + Math.sin(a) * d, R = 10 + r() * 26, v = Math.round(120 + 135 * clamp(0.5 - (Math.cos(a) * 0.6 + Math.sin(a) * 0.8) * d / 90 + (r() - 0.5) * 0.7)), f = g.createRadialGradient(x - R * 0.25, y - R * 0.3, 0, x, y, R); f.addColorStop(0, `rgba(${v},${v},${v},.30)`); f.addColorStop(0.55, `rgba(${v},${v},${v},.17)`); f.addColorStop(1, `rgba(${v},${v},${v},0)`); g.fillStyle = f; g.fillRect(0, 0, n, n); }
  g.globalCompositeOperation = 'destination-in'; const f = g.createRadialGradient(128, 128, 30, 128, 128, 122); f.addColorStop(0, 'rgba(0,0,0,1)'); f.addColorStop(0.6, 'rgba(0,0,0,.75)'); f.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = f; g.fillRect(0, 0, n, n); return new THREE.CanvasTexture(c); })();
/** Puffs born one after another: at(l, u) = [x, y, z, size, drift x, drift z]. shade(l, u) tints each puff. */
function asap(n, seed, hex, { opacity = 0.3, add = false } = {}) { const r = random(seed), G = new THREE.Group(), L = Array.from({ length: n }, () => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: lembut, color: hex, transparent: true, depthWrite: false, blending: add ? THREE.AdditiveBlending : THREE.NormalBlending })); s.layers.set(1); s.raycast = () => {}; G.add(s); return { s, a: r(), b: r(), c: r(), d: r(), rot: r() * 6.28 }; }); scene.add(G); const base = new THREE.Color(hex);
  return { set(t, k, at, rise = 9, life = 1.7, t0 = -99) { G.visible = k > 0.005; if (!G.visible) return; for (const l of L) { const q = t / life + l.a, u = q % 1, born = t - u * life, [x, y, z, w, dx = 0, dz = 0] = at(l, u); l.s.visible = born >= t0; l.s.position.set(x + dx * u, y + rise * u * (0.6 + 0.8 * l.c), z + dz * u); l.s.scale.setScalar(w * (0.5 + 1.8 * u)); l.s.material.rotation = (l.rot - 3.14) * 0.22 + u * (l.b - 0.5); l.s.material.color.copy(base).multiplyScalar(0.7 + 0.6 * l.d); l.s.material.opacity = Math.min(1, opacity * k * Math.min(1, u * 6) * (1 - u) ** 1.1); } } }; }
/** One blast: fireball, black smoke thrown up, water and stones, light on everything near. */
function letupan(t0, [x, y, z], big, seed) { const r = random(seed), G = new THREE.Group(), L = []; scene.add(G); const add = (n, hex, kind, blending) => { for (let i = 0; i < n; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: lembut, color: hex, transparent: true, depthWrite: false, blending })); s.layers.set(1); s.raycast = () => {}; G.add(s); const a = r() * 6.28, v = 0.35 + 0.75 * r(); L.push({ s, kind, vx: Math.cos(a) * v, vz: Math.sin(a) * v, vy: r() ** 0.7 * (1.12 - 0.62 * v * v) * (0.8 + 0.4 * r()), w: 0.6 + r() * 0.8, d: r() * 0.12, rot: r() * 6.28, c0: new THREE.Color(hex) }); } }; add(96, '#5a4f47', 'asap', THREE.NormalBlending); add(26, '#cfd6d4', 'air', THREE.NormalBlending); add(38, '#ff8a2c', 'api', THREE.AdditiveBlending);
  const P = Array.from({ length: 150 }, () => { const a = r() * 6.28, v = (4 + 17 * r()) * big; return { vx: Math.cos(a) * v, vz: Math.sin(a) * v, vy: (13 + 26 * r()) * big, s: 0.16 + 0.55 * r() ** 2, w: r() * 9 }; }), m = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 0), batuM, P.length), M = new THREE.Matrix4(), q = new THREE.Quaternion(), ax = new THREE.Vector3(0.5, 0.7, 0.5).normalize(), v3 = new THREE.Vector3(), sc = new THREE.Vector3(); m.frustumCulled = false; m.userData.skip = true; m.raycast = () => {}; m.castShadow = true; scene.add(m);
  const cahaya = new THREE.PointLight('#ff9a4a', 0, 130, 1.4); cahaya.position.set(x, y + 7, z); scene.add(cahaya);
  return (t) => { const k = t - t0, on = k > 0 && k < 6; G.visible = m.visible = on; cahaya.intensity = k > 0 ? 5200 * big * Math.exp(-k * 7) : 0; if (!on) return; for (const l of L) { const j = Math.max(0, k - l.d), api = l.kind === 'api', air = l.kind === 'air', e = 1 - Math.exp(-j * (api ? 7 : 3)), R = (api ? 7.5 : air ? 15 : 10) * big; l.s.position.set(x + l.vx * R * e + (api ? 0 : 1.6 * j), y + (api ? 12 : air ? 9 : 30) * big * l.vy * e + (api ? 0 : 2.2 * j * (air ? -0.6 : 1)), z + l.vz * R * e); l.s.scale.setScalar(big * l.w * (api ? 3 + 7 * e : 3.5 + 8.5 * e + 1.6 * j)); l.s.material.rotation = (l.rot - 3.14) * 0.22 + j * 0.08; l.s.visible = j > 0;
      if (api) { l.s.material.opacity = Math.min(1, j * 25) * Math.exp(-j * 3.2) * 0.9; l.s.material.color.setRGB(3.6, 1.7 * Math.exp(-j * 2.2) + 0.25, 0.6 * Math.exp(-j * 4)); } else { l.s.material.opacity = (air ? 0.45 : 0.8) * Math.min(1, j * 9) * Math.max(0, 1 - j / (air ? 1.8 : 5.6)) ** 1.2; const w = Math.exp(-j * 3.4); l.s.material.color.copy(l.c0).lerp(new THREE.Color(1.5, 0.55, 0.15), air ? 0 : 0.8 * w * (1 - l.vy * 0.4)); } }
    P.forEach((p, i) => { const h = y + p.vy * k - 14 * k * k, s = h > -0.6 ? p.s : 0; M.compose(v3.set(x + p.vx * k, h, z + p.vz * k), q.setFromAxisAngle(ax, k * p.w), sc.setScalar(Math.max(s, 1e-4))); m.setMatrixAt(i, M); }); m.instanceMatrix.needsUpdate = true; }; }
const L1 = letupan(E1, [0, 3, -3], 1, 3), L2 = letupan(E2, [0, 2, GAP], 1.25, 8), wasap = asap(54, 2, '#55504b', { opacity: 0.6 }), wasapK = asap(44, 5, '#dedbd5', { opacity: 0.6 }), perang = asap(130, 9, '#4a413b', { opacity: 0.7 }), kilat = asap(14, 12, '#ff9a4a', { opacity: 0.8, add: true }), buih = asap(70, 14, '#eef2f0', { opacity: 0.22 }), bara = asap(70, 15, '#5c524a', { opacity: 0.6 });
// rocks tipped over the front of the causeway
const RUNTUH = (() => { const r = random(6), L = Array.from({ length: 190 }, () => ({ a: r(), x: (r() - 0.5) * 15, b: r(), s: 0.35 + 0.6 * r() ** 1.6, w: r() * 6 })), m = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 0), batuM, L.length), M = new THREE.Matrix4(), q = new THREE.Quaternion(), ax = new THREE.Vector3(0.7, 0.5, 0.5).normalize(), v = new THREE.Vector3(), c = new THREE.Vector3(); m.frustumCulled = false; m.userData.skip = true; m.raycast = () => {}; m.castShadow = true; scene.add(m); return (t, S, on) => { m.visible = on; if (!on) return; L.forEach((p, i) => { const u = (t * 0.95 + p.a) % 1, k = u * 1.05, z = S.depan + 1 + p.b * 9 + 5 * k, y = TOP + 2.2 + 2 * k - 9 * k * k, g = Math.max(BED, tinggi(p.x, z, S)); M.compose(v.set(p.x, Math.max(y, g), z), q.setFromAxisAngle(ax, k * p.w), c.setScalar(y > g - 0.4 ? p.s : 1e-4)); m.setMatrixAt(i, M); }); m.instanceMatrix.needsUpdate = true; }; })();
let J = 0; const jejak = (o, h, k) => { if (J < 7) lautU.jejak.value[J++].set(o.position.x, o.position.z, h, k); };
/** Put a ship on the water. h: heading (0 = towards +z, PI/2 = +x), v 0..1: how much wake. */
const apung = (t, o, x, z, h, v = 0, on = 1) => { o.visible = on > 0.02 && Math.abs(x) < 420; if (!o.visible) return; const s = o.id * 1.7; o.position.set(x, 0.10 * Math.sin(t * 1.1 + s), z); o.rotation.set(0.012 * Math.sin(t * 0.9 + s), h, 0.022 * Math.sin(t * 1.2 + s), 'YXZ'); o.scale.setScalar(on); if (v > 0.02) jejak(o, h, v); };
const EXPO = mood.exposure, GAIN = sky.material.uniforms.gain.value, R = Math.PI / 2;

// 5. EVERY FRAME
function update(t) {
  const S = keadaan(t), kini = t < B1, s = t > T.until - 0.5 ? t - END : t, akhir = t > T.openq - 0.95; J = 0; lautU.jejak.value.forEach((v) => v.set(0, 0, 0, 0));
  // the sea opened in front of the plane ZC while the rock goes in
  const cut = t > T.they && t < T.but + 0.9 ? mix(190, ZC, ramp(t, T.close + 0.1, T.rock + 0.1)) + 190 * ramp(t, T.tons + 1.0, T.but + 0.6) : 900, zc = cut < 188 ? cut : 900; buka(zc); bentuk(S); irisan(zc, S); sea3.set(t, camera);
  RUNTUH(t, S, t > T.close - 0.1 && t < T.but);
  // today's road, Johor Bahru
  const kota = kini ? 1 : ramp(t, T.until - 0.2, T.stuck - 0.3); kotaU.umur.value = kota; pekan.visible = kota < 0.6; pekan.scale.y = 1 - 0.98 * ramp(kota, 0.2, 0.6);
  const siap = kini ? 2000 : t < T.until ? -200 : lin(t, [[T.until - 0.05, -110], [T.until + 0.7, 120], [T.stuck - 0.2, 1100]]); modenU.siap.value = siap; moden.visible = siap > -190; moden.children[0].children.forEach((o) => { o.castShadow = siap > 1000; }); LAMPU.forEach((o, i) => { o.scale.y = i ? ramp(siap, -10, 40) + 1e-3 : ramp(siap, 240, 400) + 1e-3; }); modenU.celahM.value = kini || akhir ? 1 : 0;
  const buka0 = kini ? ramp(t, 0.12, T.opened + 0.1) : 0; papak.visible = siap > 10; papak.rotation.x = -1.22 * buka0; modenU.garisan.value = kini ? 1 : ramp(t, T.openq - 0.4, T.openq);
  if (siap > -100) sesak(s, siap, kini ? 0 : 1 - ramp(t, T.you - 0.1, T.openq - 0.2)); else sesak(s, -999);
  // lock and lifting bridge
  const naik = kini || akhir ? 1 : ramp(t, T.side - 0.1, T.door + 0.15) * (1 - ramp(t, T.road - 0.1, T.fixed + 0.1)); kunci.visible = naik > 0.01; kunci.position.y = -13.5 * (1 - naik); const lama = t > T.so && t < T.road; pondok.visible = lama && naik > 0.86; pondok.scale.y = Math.max(0.01, ramp(naik, 0.86, 1));
  pintu(kini || akhir ? 1 : lin(t, [[T.door + 0.25, 1], [T.door + 0.6, 0], [T.over + 0.1, 0], [T.bridge, 1]]));
  const pasang = ramp(t, T.bridge - 0.55, T.bridge + 0.05), jatuh = clamp((t - T.wreck - 0.55) / 0.85) ** 2; jambatan.visible = pasang > 0.01 && t < T.road - 0.1; jambatan.position.y = 26 * (1 - pasang) - 12 * ramp(t, T.after2 + 0.05, T.road - 0.1);
  angkat(lin(t, [[T.up - 0.12, 0], [T.up + 0.85, 1], [T.after + 0.35, 1], [T.war + 0.3, 0]]) ** 1.2, ramp(t, E1, E1 + 0.12), jatuh);
  kunciU.oren.value = 0.85 * hump(t, T.door - 0.1, T.door + 0.8, 0.22) + 0.6 * hump(t, T.up - 0.1, T.up + 0.7, 0.25); kunciU.luluh.value = ramp(t, E1, E1 + 0.5); tU.merah.value = 0.52 * hump(t, T.sea, T.where + 0.25, 0.3); tU.gosong.value = ramp(t, E1, E1 + 0.2) * (1 - ramp(t, T.after2, T.fixed));
  relU.depan.value = S.depan; relU.celahU.value = S.celah * (1 - ramp(t, T.road, T.fixed)); relU.lubangU.value = S.lubang; landasan.visible = S.lebar < 0.5 && S.depan > -70;
  // ships
  apung(t, kapal0, kini ? mix(-66, 34, clamp((t - 0.2) / 4.9) ** 1.1) : mix(-90, -66, ramp(t, T.you, END)), 0, R, 0.9, kini || t > T.you ? 1 : 0);
  const fz = lin(t, [[B1, 36], [T.six + 1.4, -6], [T.y1919 + 0.3, -29]]); apung(t, FE, 0, fz, Math.PI, 0.9, t > B1 && t < T.they + 0.1 ? 1 : 0); YARD.forEach((o) => { o.visible = t > B1 && t < T.close; }); jeti.visible = t > B1 && t < T.close;
  const br = t > T.they - 0.4 && t < T.but + 0.2; BR.forEach((o, i) => apung(t, o, (i ? 1 : -1) * mix(120, 25 + 3 * i, ramp(t, T.they - 0.3 + i * 0.3, T.close + 0.5 + i * 0.3)), mix(-30, 14, ramp(t, T.close, T.rock)) + i * 6, i ? -0.15 : 0.12, 0, br ? 1 : 0));
  // ships find the way shut, wait, then pass one behind another through the lock
  const jam = t > T.but - 0.2 && t < T.after + 1.1, henti = (d) => 1 - (1 - clamp((t - T.but - d) / 2.1)) ** 2, laju = 22 * Math.max(0, t - T.up - 0.35) * ramp(t, T.up + 0.3, T.up + 0.8), masuk = ramp(t, T.so, T.door + 0.4);
  [[W1, -28, -3, 0, -31], [TK[0], -41, 19, 0.15, -62], [W2, -57, -17, 0.3, -92]].forEach(([o, xj, z, d, xq]) => { const v = (1 - henti(d)) * 0.9, x1 = mix(xj - 80, mix(xj, xq - 4, masuk), henti(d)) + laju; apung(t, o, x1, z * (1 - masuk), R + 0.25 * Math.sign(z) * (1 - masuk) * (Math.abs(z) > 5 ? 1 : 0), Math.max(v, laju > 0.5 ? 0.8 : 0), jam ? 1 : 0); });
  [[TK[1], 38, 24, 0.1], [TK[2], 62, 4, 0.25]].forEach(([o, x, z, d], i) => apung(t, o, mix(x + 90, x + 6, henti(d)) + 130 * masuk, z - (i ? 26 : -18) * masuk, -R + 0.2 * (i ? 1 : -1), (1 - henti(d)) * 0.8, jam ? 1 : 0));
  // the train: over the flat bridge, then gone before it lifts
  KA.visible = t > T.over - 0.6 && t < T.lift + 0.6; KA.position.set(-2.7, TOP + 0.2, lin(t, [[T.over - 0.6, 74], [T.bridge + 0.1, 36], [T.lift + 0.1, -44], [T.lift + 0.6, -62]]));
  wasapK.set(t, KA.visible ? 1 : 0, (l) => [KA.position.x, TOP + 4.6, KA.position.z - 3.7 + 26 * l.d * 0.2, 1.8, 1.5, 16], 5, 1.2);
  const W_ = [W1, W2, kapal0].filter((o) => o.visible); wasap.set(t, W_.length ? 0.8 : FE.visible ? 0.8 : 0, (l) => { const o = W_.length ? W_[Math.floor(l.d * 0.999 * W_.length)] : null; if (!o) return [(l.d < 0.5 ? -3.4 : 3.4), 10, FE.position.z + 15, 1.6, 6, 4]; return [o.position.x - 5, 9.6, o.position.z, 1.6, -7, 3]; }, 6, 1.9);
  // war far behind the hills, then the two blasts
  const p1 = ramp(t, T.war - 0.1, T.jan) * (1 - ramp(t, T.after2, T.after2 + 0.5)); perang.set(t * 0.35 + 7, p1, (l) => { const c = Math.floor(l.d * 5), x = [-170, 70, 300, -420, 560][c]; return [x + 30 * (l.b - 0.5), 34, -820 - 50 * c, 26 + 22 * l.c, 80, 0]; }, 150, 2.6);
  kilat.set(t, p1 * (0.4 + 0.6 * (noise(t * 6, 3) > 0.5 ? 1 : 0)) * (t < T.blown ? 1 : 0), (l) => [[-170, 70, 300, -420, 560][Math.floor(l.d * 5)], 34, -815 - 50 * Math.floor(l.d * 5), 60, 0, 0], 20, 0.5);
  L1(t); L2(t); bara.set(t, ramp(t, E2, E2 + 0.4) * mix(1, 0.4, ramp(t, T.brit, T.wreck)) * (1 - ramp(t, T.cut - 0.4, T.m21)), (l) => (l.d < 0.5 ? [8 * (l.b - 0.5), 4, -6 + 6 * l.c, 4.5, 9, 0] : [10 * (l.b - 0.5), 2, GAP - 9 + 18 * l.c, 4.5, 9, 0]), 24, 2.4, E1);
  const deras = S.celah * (1 - S.isi); lautU.arus.value = deras; buih.set(t, deras, (l) => [-7 + 16 * l.d, 0.2, GAP - 6 + 12 * l.b, 2.4 + 2 * l.c, 10, 0], 1.3, 0.9); lautU.percik.value.set(0, t < T.wreck ? GAP : 0, t < T.wreck ? 26 : 13, t < T.wreck ? ramp(t, E2, E2 + 0.3) * (1 - ramp(t, T.not, T.brit)) : ramp(t, T.gone - 0.2, T.gone + 0.1) * (1 - ramp(t, T.gone + 0.5, T.cut + 0.4)));
}

// 6. NAMES ON SCREEN
const at2 = (p) => { const v = new THREE.Vector3(...p).project(camera); return [(v.x + 1) / 2 * 1080, (1 - v.y) / 2 * 1920]; };
const draw = (k, fn) => { if (k <= 0) return; const u = W / 1080; pen.save(); pen.scale(u, u); pen.globalAlpha = k; pen.textBaseline = 'middle'; fn(u); pen.restore(); };
const pill = (x, y, text, { font = 32, ink = '#f6f0e4', back = 'rgba(18,22,28,.80)' } = {}) => { pen.font = `600 ${font}px Inter, sans-serif`; const w = pen.measureText(text).width + 44, h = font * 1.95; pen.fillStyle = back; pen.beginPath(); pen.roundRect(x - w / 2, y - h / 2, w, h, h / 2); pen.fill(); pen.fillStyle = ink; pen.textAlign = 'center'; pen.fillText(text, x, y + 2); };
const tag = (t, text, t0, t1, o) => draw(hump(t, t0, t1, 0.2), () => pill(540, 186, text, o)), MERAH = { back: 'rgba(150,24,14,.88)' };
const big = (t, value, unit, t0, t1, note = '') => draw(hump(t, t0, t1, 0.22), () => { pen.font = '700 124px Inter, sans-serif'; const w = pen.measureText(value).width; pen.font = '600 50px Inter, sans-serif'; const w2 = pen.measureText(unit).width, x = 540 - (w + 18 + w2) / 2, pw = Math.max(w + 18 + w2, note ? 500 : 0) + 70; pen.fillStyle = 'rgba(18,22,28,.62)'; pen.beginPath(); pen.roundRect(540 - pw / 2, 150, pw, note ? 226 : 176, 30); pen.fill(); pen.textAlign = 'left'; pen.fillStyle = '#fbf6ea'; pen.font = '700 124px Inter, sans-serif'; pen.fillText(value, x, 236); pen.font = '600 50px Inter, sans-serif'; pen.fillStyle = '#f0c987'; pen.fillText(unit, x + w + 18, 262); if (note) { pen.textAlign = 'center'; pen.font = '600 30px Inter, sans-serif'; pen.fillStyle = 'rgba(246,240,228,.86)'; pen.fillText(note, 540, 336); } });
const ukur = (t, a, b, text, t0, t1) => draw(hump(t, t0, t1, 0.25), (u) => { const A = at2(a), Z = at2(b), k = ramp(t, t0, t0 + 0.5), E = [mix(A[0], Z[0], k), mix(A[1], Z[1], k)], L = Math.hypot(Z[0] - A[0], Z[1] - A[1]) || 1, n = [-(Z[1] - A[1]) / L * 22, (Z[0] - A[0]) / L * 22]; pen.strokeStyle = '#fff'; pen.lineWidth = 6; pen.lineCap = 'round'; pen.shadowColor = 'rgba(0,0,0,.6)'; pen.shadowBlur = 10 * u; pen.beginPath(); pen.moveTo(...A); pen.lineTo(...E); for (const p of [A, E]) { pen.moveTo(p[0] - n[0], p[1] - n[1]); pen.lineTo(p[0] + n[0], p[1] + n[1]); } pen.stroke(); pen.shadowColor = 'transparent'; pill((A[0] + Z[0]) / 2, (A[1] + Z[1]) / 2 - 76, text, { font: 44 }); });
const bayang = (t, t0, t1) => draw(hump(t, t0, t1, 0.3), (u) => { const k = ramp(t, t0, t0 + 0.8); pen.strokeStyle = '#fff'; pen.lineWidth = 5; pen.setLineDash([18, 13]); pen.shadowColor = 'rgba(0,0,0,.6)'; pen.shadowBlur = 9 * u; const line = (P) => { pen.beginPath(); P.forEach((p, i) => pen[i ? 'lineTo' : 'moveTo'](...at2(p))); pen.stroke(); }, y = TOP + 0.4, X = 27 * k; for (const z of [-5, 5]) line([[-X, y, z], [X, y, z]]); if (k > 0.7) for (const x of [-22.4, 22.4]) line([[x, y, -5], [x - Math.sign(x) * 1.8, y, 0], [x, y, 5]]); const h = 13 * k; line([[-9.5, y, -7.7], [-9.5, y + h, -10.8], [9.5, y + h, -10.8], [9.5, y, -7.7]]); });
function overlay(t) {
  tag(t, 'Gambaran: kalau pintu masih ada', 0.0, B1 - 0.05); blink(t, B1 - 0.16, 0.34, 0.8);
  tag(t, '1909', T.before + 0.15, T.six + 0.1, { font: 46 }); big(t, '6', 'gerabak', T.six - 0.05, T.short - 0.15, 'maksimum, satu perjalanan'); label(t, [-6.5, 7, -92], 'Gerabak beratur', T.short, T.y1919 - 0.1, [-60, -230]);
  tag(t, '1919', T.y1919 - 0.05, T.close + 0.4, { font: 46 }); label(t, [3, -4, ZC], 'Batu granit', T.rock + 0.1, T.but - 0.1, [150, -330]);
  label(t, [0, TOP + 0.4, 30], 'Laluan tertutup', T.shut, T.where - 0.15, [150, -260]);
  label(t, [22.4, 2.8, 2], 'Pintu air', T.door + 0.05, T.over + 0.05, [-120, -300]);
  big(t, `${Math.round(570 * ramp(t, T.t570 - 0.1, T.t570 + 0.75))}`, 'tan', T.t570 - 0.12, T.year - 0.15, 'berat bahagian yang diangkat');
  big(t, Math.round(13513 * ramp(t, T.year + 0.35, T.ship3)).toLocaleString('en-US'), 'kapal', T.year + 0.3, T.after - 0.05, 'dan bot, sepanjang 1923');
  tag(t, '31 Januari 1942', T.jan - 0.05, T.near + 0.25, { font: 42 }); blink(t, E1, 0.2, 0.22); blink(t, E2, 0.2, 0.26);
  cross(t, [0, 26, 20], 130, T.japan + 3.3, T.not - 0.2); tag(t, 'Jurutera tentera British', T.brit - 0.05, T.wreck - 0.05, { font: 38, ...MERAH });
  ukur(t, [9, TOP + 0.3, GAP - 11], [9, TOP + 0.3, GAP + 11], '21 meter', T.m21 - 0.1, T.after2 + 0.1);
  bayang(t, T.but2 + 0.2, T.until - 0.1); cross(t, [0, 7, 0], 150, T.never - 0.15, T.until - 0.2);
  label(t, [-22, 0.5, 0], 'Tiada laluan kapal', T.stuck - 0.35, T.so3 + 0.3, [-40, -330]);
  bayang(t, T.you + 0.1, T.openq + 0.3);
  const pick = (x, text, t0, hex) => draw(ramp(t, t0, t0 + 0.22) * (1 - ramp(t, END - 0.12, END)), () => pill(x, 210, text, { font: 46, back: hex })); pick(306, 'Buka balik', T.openq - 0.1, 'rgba(196,104,20,.92)'); pick(786, 'Biar je', T.leave - 0.1, 'rgba(38,70,104,.92)'); draw(ramp(t, T.leave - 0.3, T.leave) * (1 - ramp(t, END - 0.12, END)), () => { pen.font = '600 38px Inter, sans-serif'; pen.textAlign = 'center'; pen.fillStyle = '#fff'; pen.fillText('atau', 566, 212); });
}
const light = (t) => { const g = ramp(t, T.after + 0.1, T.jan) * (1 - ramp(t, T.after2 - 0.1, T.road)); sunAt(-0.80, mix(0.42, 0.30, g), 0.34, mix(4.6, 1.35, g)); sky.material.uniforms.gain.value = GAIN * mix(1, 0.32, g); scene.environmentIntensity = mix(0.74, 0.36, g); hazeU.hazeRange.value = mix(5200, 3000, g); mood.exposure = EXPO; };
film3d({ duration: END, update, overlay, light, sfx: [
  { type: 'enjin', from: 0, to: B1, gain: 0.7 }, { type: 'derit', from: 0.1, to: T.opened + 0.1, gain: 0.8 }, { type: 'hon', at: T.past - 0.1, gain: 0.8 }, { type: 'air', from: 1.5, to: B1, gain: 0.5 }, { type: 'desir', at: B1 - 0.1, gain: 1 }, { type: 'air', from: B1, to: T.they, gain: 0.7 }, { type: 'hon', at: T.ferry, gain: 0.7 }, { type: 'ting', at: T.six, gain: 0.6 }, { type: 'desir', at: T.y1919, gain: 0.8 },
  { type: 'percik', at: T.close, gain: 0.9 }, { type: 'gemuruh', at: T.rock - 0.3, gain: 1 }, { type: 'percik', at: T.rock + 0.2, gain: 1 }, { type: 'gemuruh', at: T.tons, gain: 1.1 }, { type: 'percik', at: T.tons + 0.5, gain: 0.9 }, { type: 'desir', at: T.but, gain: 0.9 }, { type: 'pop', at: T.shut, gain: 1 }, { type: 'hon', at: T.want, gain: 0.9 }, { type: 'hon', at: T.where + 0.1, gain: 0.7 },
  { type: 'gemuruh', at: T.side, gain: 0.9 }, { type: 'hentak', at: T.door + 0.15, gain: 1 }, { type: 'ting', at: T.door + 0.2, gain: 0.8 }, { type: 'rel', from: T.over - 0.4, to: T.lift, gain: 0.8 }, { type: 'hentak', at: T.bridge + 0.05, gain: 1 }, { type: 'derit', from: T.up - 0.1, to: T.up + 1, gain: 1 }, { type: 'air', from: T.up, to: T.after, gain: 0.6 }, { type: 'hon', at: T.year + 0.2, gain: 0.7 }, { type: 'ting', at: T.ship3, gain: 0.8 },
  { type: 'gemuruh', at: T.war, gain: 1.2 }, { type: 'gemuruh', at: T.jan + 0.9, gain: 1 }, { type: 'gemuruh', at: T.japan, gain: 1.2 }, { type: 'angin', from: T.after, to: T.after2, gain: 0.8 }, { type: 'hentak', at: E1, gain: 1.7 }, { type: 'gemuruh', at: E1, gain: 1.8 }, { type: 'hentak', at: E2, gain: 1.9 }, { type: 'gemuruh', at: E2, gain: 2 }, { type: 'percik', at: E2 + 0.7, gain: 1 },
  { type: 'derit', from: T.wreck + 0.3, to: T.gone + 0.4, gain: 1 }, { type: 'hentak', at: T.gone + 0.3, gain: 1.3 }, { type: 'percik', at: T.gone + 0.35, gain: 1.2 }, { type: 'air', from: T.cut - 0.2, to: T.road, gain: 1.2 }, { type: 'pop', at: T.m21, gain: 0.8 }, { type: 'gemuruh', at: T.after2 + 0.2, gain: 0.8 }, { type: 'hentak', at: T.fixed, gain: 0.8 }, { type: 'pop', at: T.never - 0.1, gain: 0.9 }, { type: 'desir', at: T.until, gain: 0.9 }, { type: 'enjin', from: T.until, to: END, gain: 0.7 }, { type: 'hon', at: T.stuck, gain: 0.6 }, { type: 'pop', at: T.openq - 0.1, gain: 0.8 }, { type: 'pop', at: T.leave - 0.1, gain: 0.8 },
] });
