// "Terowong bawah laut ni, tak dikorek pun", version 2: the camera stays close, runs along the tunnel, and the world is sliced open from the side.
import { THREE, voice, blink, box3 as B, drone, film3d, followShadows, clamp, mix, ramp, camera, pen, W, H, scene, random, hazeU, sea, gaya, cross } from 'dron';
import { sea3, dok3, lautU, buka, dasar, garisU, TUTUP, BED, LANTAI, DUDUK, DOK, FAR, ZC, batuS, lantai } from './dunia.js';
import { ketul, letak, sendi, dinding, U, LZ, LY, JALAN, Y0, cat, TANGKI } from './ketul.js';
import { pengorek, ponton, tunda, kargo, kapalBatu } from './kapal.js';
import './kilang.js';
import { kereta, robot, pam, tbm, buih, pancut, tekan, batu, lumpur, ikan, camar } from './watak.js';
followShadows(); gaya.mode = 'tebal';

// 1. BEATS
const say = await voice(), END = 58.4;
const T = { sea0: say('laut'), bored: say('dikorek'), sink: say('dia'), sunk: say('ditenggelamkan'), first: say('mula-mula'), dig: say('gali'), trench: say('parit'), not: say('bukan'), top: say('atas'), tun: say('terowong', 2), made: say('dibuat'), fac: say('kilang'), one: say('satu'), m217: say('dua'), meter: say('meter'), long: say('panjang'), field: say('padang'), heavy: say('berat'), t73: say('tujuh'), tan: say('tan'), con: say('konkrit'), then: say('lepas'), both: say('dua-dua'), shut: say('ditutup'), tight: say('rapat'), and: say('dan'), float: say('terapung'), because: say('sebab'), empty: say('kosong'), like: say('macam'), tug: say('bot'), pull: say('tarik'), sea: say('laut', 3), water: say('air'), fill: say('dimasukkan'), tank: say('tangki'), slow: say('pelan-pelan'), down: say('turun'), but: say('tapi'), join: say('sambung'), leak: say('bocor'), crazy: say('gila'), end: say('hujung', 2), rubber: say('getah'), thick: say('tebal'), w2: say('air', 3), pump: say('dipam'), out: say('keluar'), at: say('terus'), itself: say('sendiri'), push: say('tolak'), closed: say('rapat', 2), then2: say('lepas', 2), bury: say('timbus'), stone: say('batu'), open: say('buka'), wall: say('dinding'), again: say('sambung', 2), n89: say('sembilan'), times: say('kali'), done: say('siap'), n18: say('lapan'), km: say('kilometer'), den: say('denmark'), ger: say('jerman'), so: say('jadi'), above: say('atas', 2), dare: say('berani') };
const hump = (t, a, b, e = 0.3) => ramp(t, a, a + e) * (1 - ramp(t, b - e, b));
const lin = (t, K) => { let i = 0; while (i < K.length - 1 && t >= K[i + 1][0]) i++; const a = K[i], b = K[i + 1]; return b ? mix(a[1], b[1], clamp((t - a[0]) / (b[0] - a[0]))) : a[1]; };
const key = (t, K) => { let i = 0; while (i < K.length - 1 && t >= K[i + 1][0]) i++; const a = K[i], b = K[i + 1]; return b ? mix(a[1], b[1], ramp(t, a[0], b[0])) : a[1]; };
const APUNG = -8.45, ROAD = DUDUK + JALAN, DX = 712, V = 21, s0 = (t) => (t > 30 ? t - END : t), keretaX = (t) => -130 + V * s0(t);

// 2. CAMERA: R(x, y, w) = a piece of the cut face, w wide, that fills the frame
const R = (x, y, w, z = 0) => B(x - w / 2, x + w / 2, y - w * 0.84, y + w * 0.84, z, z), HOOK = { on: true, see: R(1.2, 1.6, 10.5), turn: 3, tilt: 3, fill: 1, lens: 0.25, fov: 38 };
const E0 = 6, ATAP = DUDUK + LY;
drone([
  { t: 0, ...HOOK },
  { t: T.sea0 - 0.1, on: true, see: R(3.2, 3.2, 13), turn: 1, tilt: 3, fill: 1, lens: 0.2, fov: 38 },
  { t: T.bored - 0.1, see: R(-82, -19, 50), turn: 0, tilt: 4, fill: 1, lens: 0, fov: 40 },
  { t: T.sink - 0.2, see: R(-76, -20, 53), turn: 2, tilt: 5, fill: 1, lens: 0, fov: 40 },
  { t: T.sunk + 0.35, see: R(17, -9, 44), turn: -14, tilt: 6, fill: 1, lens: 0.1, fov: 44 },
  { t: T.first - 0.1, see: R(18, -13, 41), turn: -20, tilt: 5, fill: 1, lens: 0.1, fov: 44 },
  { t: T.first + 0.6, see: R(300, -5, 50), turn: 10, tilt: 6, fill: 1, lens: 0.1, fov: 44 },
  { t: T.trench, see: R(300, -9, 42), turn: 4, tilt: 5, fill: 1, lens: 0.1, fov: 44 },
  { t: T.top, see: R(302, -14, 34), turn: -8, tilt: 5, fill: 1, lens: 0.1, fov: 44 },
  { t: T.tun - 0.12, see: R(304, -13, 35), turn: -12, tilt: 6, fill: 1, lens: 0.1, fov: 44 },
  { t: T.tun + 0.95, see: B(700, 790, -10, 12, -40, 11), turn: -58, tilt: 13, fill: 1, lens: 0, fov: 48 },
  { t: T.fac + 0.15, see: B(710, 780, -10, 10, -38, 9), turn: -72, tilt: 10, fill: 1, lens: 0, fov: 50 },
  { t: T.one + 0.4, see: B(732, 752, -4.6, 1, -27, -2), turn: -86, tilt: 10, fill: 1, lens: 0.1, fov: 58 },
  { t: T.meter + 0.1, see: B(896, 916, -4.6, 1, -27, -2), turn: -88, tilt: 11, fill: 1, lens: 0.1, fov: 58 },
  { t: T.long + 0.75, see: B(712, 929, -4, 3, -138, 6), turn: -64, tilt: 40, fill: 1, lens: 0, fov: 46 },
  { t: T.heavy - 0.15, see: B(714, 929, -4, 3, -138, 6), turn: -60, tilt: 37, fill: 1, lens: 0, fov: 46 },
  { t: T.heavy + 0.65, see: B(DX, DX + 1, -14, 2, -33, 4), turn: -80, tilt: 10, fill: 1, lens: 0.1, fov: 60 },
  { t: T.then, see: B(DX, DX + 1, -14, 0, -30, 2), turn: -72, tilt: 9, fill: 1, lens: 0.1, fov: 60 },
  { t: T.shut + 0.35, see: B(DX, DX + 1, -14, -2, -26, 1), turn: -60, tilt: 9, fill: 1, lens: 0.1, fov: 60 },
  { t: T.and + 0.15, see: R(DX + 7, -7, 38), turn: -16, tilt: 6, fill: 1, lens: 0.1, fov: 44 },
  { t: T.because, see: R(DX + 11, -4, 30), turn: -12, tilt: 5, fill: 1, lens: 0.1, fov: 44 },
  { t: T.empty + 0.1, see: R(DX + 20, -4, 18), turn: -4, tilt: 4, fill: 1, lens: 0.1, fov: 44 },
  { t: T.like - 0.1, see: R(DX + 23, -4, 17), turn: -2, tilt: 4, fill: 1, lens: 0.1, fov: 44 },
  { t: T.like + 0.6, see: B(-6, 26, -1, 11, -30, 6), turn: -52, tilt: 7, fill: 1, lens: 0, fov: 48 },
  { t: T.tug + 0.3, see: B(-44, -20, -1, 10, -20, 5), turn: -52, tilt: 5, fill: 1, lens: 0, fov: 50 },
  { t: T.sea + 0.35, see: B(-34, -8, -1, 10, -20, 5), turn: -36, tilt: 5, fill: 1, lens: 0, fov: 50 },
  { t: T.fill + 0.05, see: R(E0 + 38, -3, 33), turn: -6, tilt: 4, fill: 1, lens: 0.1, fov: 44 },
  { t: T.tank + 0.35, see: R(E0 + 38, -4, 28), turn: 2, tilt: 3, fill: 1, lens: 0.1, fov: 44 },
  { t: T.slow + 0.65, see: B(4, 16, -21, -4, -24, 2), turn: -38, tilt: 5, fill: 1, lens: 0, fov: 52 },
  { t: T.down + 0.4, see: B(4, 14, -26, -10, -24, 2), turn: -32, tilt: 14, fill: 1, lens: 0, fov: 52 },
  { t: T.but + 0.8, see: R(5, -19.5, 33), turn: -8, tilt: 4, fill: 1, lens: 0.1, fov: 44 },
  { t: T.leak - 0.1, see: R(1, -20.6, 19), turn: 4, tilt: 3, fill: 1, lens: 0.15, fov: 44 },
  { t: T.crazy, see: R(3, -20.4, 21), turn: -8, tilt: 3, fill: 1, lens: 0.15, fov: 44 },
  { t: T.rubber - 0.05, see: B(8, 9, -26.2, -16, -14, -1), turn: -48, tilt: 6, fill: 1, lens: 0.2, fov: 44 },
  { t: T.w2 - 0.1, see: B(8, 9, -24, -16, -10, -1), turn: -42, tilt: 9, fill: 1, lens: 0.2, fov: 44 },
  { t: T.pump - 0.3, see: R(-0.6, -21.2, 15), turn: 3, tilt: 3, fill: 1, lens: 0.15, fov: 44 },
  { t: T.out + 0.35, see: R(-0.4, -21.3, 13.5), turn: 6, tilt: 3, fill: 1, lens: 0.15, fov: 44 },
  { t: T.itself, see: R(6, -19.5, 25), turn: -6, tilt: 4, fill: 1, lens: 0.1, fov: 44 },
  { t: T.push + 0.42, see: R(0.6, -17.45, 3.3), turn: 4, tilt: 3, fill: 1, min: 2, lens: 0.3, fov: 44 },
  { t: T.then2 - 0.2, see: R(0.3, -17.45, 2.9), turn: 0, tilt: 3, fill: 1, min: 2, lens: 0.3, fov: 44 },
  { t: T.then2 + 0.55, see: R(20, -11, 46), turn: 6, tilt: 6, fill: 1, lens: 0.1, fov: 44 },
  { t: T.stone + 0.15, see: R(48, -12, 44), turn: -4, tilt: 6, fill: 1, lens: 0.1, fov: 44 },
  { t: T.open + 0.25, see: R(2, -21, 19), turn: -5, tilt: 3, fill: 1, lens: 0.1, fov: 44 },
  { t: T.wall + 0.45, see: R(4, -21, 18), turn: 2, tilt: 3, fill: 1, lens: 0.1, fov: 44 },
  { t: T.again + 0.42, see: R(224, -19, 34), turn: -8, tilt: 5, fill: 1, lens: 0.1, fov: 44 },
  { t: T.n89 - 0.2, see: R(219, -20, 30), turn: -3, tilt: 4, fill: 1, lens: 0.1, fov: 44 },
  { t: T.times, see: B(-700, 300, 0, 10, -170, 150), turn: 66, tilt: 30, fill: 1, lens: 0, fov: 46 },
  { t: T.km - 0.2, see: B(FAR - 2600, 2000, 0, 10, -420, 420), turn: 82, tilt: 46, fill: 1, lens: 0, fov: 46 },
  { t: T.ger + 0.25, see: B(FAR - 2500, 2000, 0, 10, -400, 400), turn: 85, tilt: 44, fill: 1, lens: 0, fov: 46 },
  { t: T.so - 0.12, see: B(FAR - 2500, 2000, 0, 10, -400, 400), turn: 85.5, tilt: 44, fill: 1, lens: 0, fov: 46 },
  { t: T.above, on: true, see: R(8, 13, 46), turn: 2, tilt: 4, fill: 1, lens: 0, fov: 40 },
  { t: T.dare, on: true, see: R(3, 6.5, 24), turn: 2, tilt: 4, fill: 1, lens: 0.1, fov: 38 },
  { t: END, ...HOOK },
], { ride: (t) => ({ x: keretaX(t), y: ROAD, z: -2 }), frame: [0.01, 0.99] });

// 3. THINGS
const A = [ketul(), ketul()], E1 = ketul(), E2 = ketul(), D = ketul(), KO = pengorek(), P1 = ponton(), P2 = ponton(), T1 = tunda('#14243a'), T2 = tunda('#7a1f1a'), KG = kargo(), KB = kapalBatu(batuS);
for (const o of [P1, P2, KO, T1, T2, KG, KB]) o.rotation.order = 'YXZ';
const NOMBOR = [0, 50, 100, 150, 217].map((m, i) => { const o = cat(m === 0 ? '0' : `${m} m`, m === 0 ? 7 : m === 217 ? 26 : 20, m === 217 ? 9 : 7); o.children; o.rotation.y = -Math.PI / 2; o.position.set(m === 217 ? 210 : m + 4, LY + 0.03, 0); scene.add(o); return o; });
const garisan = NOMBOR.map((_, i) => { const o = new THREE.Mesh(new THREE.PlaneGeometry(0.7, 38).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: '#f4f1e8', roughness: 0.8, polygonOffset: true, polygonOffsetFactor: -2 })); o.receiveShadow = true; o.userData.skip = true; o.raycast = () => {}; scene.add(o); return o; }), METER = [0, 50, 100, 150, 217];
const hitam = new THREE.MeshStandardMaterial({ color: '#1b1d20', roughness: 0.6 }), tali = Array.from({ length: 4 }, () => { const o = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 1, 8).translate(0, 0.5, 0), hitam); o.userData.skip = true; o.raycast = () => {}; scene.add(o); return o; }), UP = new THREE.Vector3(0, 1, 0);
const ikat = (o, on, a, b) => { o.visible = on; if (!on) return; const p = new THREE.Vector3(...a), d = new THREE.Vector3(...b).sub(p); o.position.copy(p); o.scale.set(1, d.length(), 1); o.quaternion.setFromUnitVectors(UP, d.normalize()); };
const wayarD = Array.from({ length: 10 }, () => { const o = new THREE.Mesh(new THREE.BoxGeometry(0.22, 40, 0.22).translate(0, 20, 0), hitam); o.userData.skip = true; o.raycast = () => {}; scene.add(o); return o; });
// the water caught between the two steel walls
const airM = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 5.4).translate(0, 0.5, -2.75), new THREE.MeshStandardMaterial({ color: '#0a4a57', roughness: 0.4, transparent: true, opacity: 0.72, emissive: '#07515c', emissiveIntensity: 0.5, depthWrite: false })); airM.renderOrder = 5; airM.userData.skip = true; airM.raycast = () => {}; scene.add(airM);
const NK = 89, STEP = (640 - FAR - 20) / NK, rantai = (() => { const g = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial({ color: '#ffffff', transparent: true, opacity: 0.9, depthWrite: false }), NK), M = new THREE.Matrix4(), c = new THREE.Color(), p = new THREE.Color('#ffa63d'), q = new THREE.Color(2.4, 2.1, 1.6); g.frustumCulled = false; g.layers.set(1); g.userData.skip = true; g.raycast = () => {}; g.setColorAt(0, c); scene.add(g); return (n, k) => { g.visible = n > 0 && k > 0.01; if (!g.visible) return; g.material.opacity = 0.92 * k; for (let i = 0; i < NK; i++) { const on = clamp(n - i); g.setMatrixAt(i, M.makeScale((STEP - 7) * on + 1e-3, 1, 46 * on + 1e-3).setPosition(612 - (i + 0.5) * STEP, 2.5, ZC)); g.setColorAt(i, c.copy(p).lerp(q, n < NK + 6 ? clamp(1 - (n - i) / 8) : 0)); } g.instanceMatrix.needsUpdate = g.instanceColor.needsUpdate = true; }; })();
const show = (o, on, x = 0, y = 0, z = ZC, h = 0) => { o.visible = on; if (on) { o.position.set(x, y, z); o.rotation.y = h; } };
let J = 0, K = 0; const jejak = (o, k = 1) => { if (J < 7) lautU.jejak.value[J++].set(o.position.x, o.position.z, o.rotation.y, k); }, ring = (x, z, a, b) => { if (K < 6) lautU.buih.value[K++].set(x, z, a, b); };
const RANGE = hazeU.hazeRange.value, TOPH = hazeU.hazeTop.value, CUT = [[0, 0], [T.tun - 0.1, 0], [T.tun + 0.3, TUTUP], [T.shut + 0.14, TUTUP], [T.shut + 0.34, 0], [T.like - 0.12, 0], [T.like + 0.2, TUTUP], [T.water - 0.3, TUTUP], [T.water + 0.15, 0], [T.slow - 0.15, 0], [T.slow + 0.2, TUTUP], [T.but - 0.15, TUTUP], [T.but + 0.35, 0], [T.n89 - 0.1, 0], [T.n89 + 0.25, TUTUP], [T.so + 0.42, TUTUP], [T.so + 0.68, 0], [END, 0]];

// 4. EVERY FRAME
function update(t) {
  J = K = 0; for (const v of lautU.jejak.value) v.set(0, 0, 0, 0); for (const v of lautU.buih.value) v.set(0, 0, 0, 0); garisU.ktk.value.forEach((v) => v.set(1, 0)); sea.time.value = t; sea.dry.value.forEach((v) => v.set(1, 0, 0, 0));
  const zc = lin(t, CUT), cut = zc < 1, s = s0(t), akhir = t > T.so, demo = t < T.tun, laut = t >= T.empty - 0.2 && t < T.so, dok = t >= T.tun - 0.2 && t < T.like + 0.4, udara = t > T.n89 && t < T.so + 0.5; let n = 0; const kering = (x0, x1, y0, y1, z = -34.4) => { sea.dry.value[n].set(x0, x1, y0, y1); sea.dryZ.value[n++] = z; };
  // the trench: dug by the grab, filled by the rock ship
  const S = { gali: demo ? 285 + 26 * ramp(t, T.first, T.tun) : 560, timbus: laut && t > T.then2 - 0.2 ? lin(t, [[T.then2 + 0.1, -26], [T.stone + 0.3, 62], [T.open, 62], [T.open + 0.05, 214]]) : -26 }; dasar(S);
  // elements
  const jauh = t > T.fac && t < T.empty - 0.3; letak(A[0], !jauh, -LZ); letak(A[1], !jauh, -LZ * 2); A.forEach((o, i) => { o.air(null); o.getah.visible = false; o.kiri.visible = false; dinding(o.kanan, i ? 1 : 0); o.isi.visible = true; o.lug.visible = false; o.kerja.visible = false; });
  const gap = lin(t, [[0, 4], [T.tun, 4], [T.tun + 0.1, 7.6], [T.w2 - 0.05, 7.6], [T.pump - 0.35, 1.35], [T.out + 0.5, 1.2], [T.push - 0.1, 1.05], [T.closed + 0.1, 0.55]]), hanyut = t > T.empty - 0.3 && t < T.water ? 14 * (1 - (t - T.tug) / (T.water - T.tug)) : 0;
  const ey = demo ? mix(-10.5, -19, ramp(t, T.sink - 0.5, T.first + 0.3)) : t < T.slow ? APUNG - 0.35 * ramp(t, T.fill, T.slow) + 0.08 * Math.sin(t * 1.5) : key(t, [[T.slow - 0.1, APUNG - 0.35], [T.down + 0.75, DUDUK]]), ex = t < T.water && !demo ? E0 + hanyut : gap;
  const naik = ramp(t, T.open - 0.1, T.wall + 0.35); letak(E1, demo || laut || akhir, akhir ? gap : ex, akhir ? DUDUK : ey); dinding(A[0].kanan, laut ? naik : 0, 0); if (laut && naik > 0) { A[0].kanan.position.y = 0; A[0].kanan.scale.y = 1; A[0].kanan.visible = naik < 0.98; A[0].kanan.position.z = -26 * naik ** 2; } dinding(E1.kiri, 0); E1.kiri.visible = naik < 0.98 && !udara; E1.kiri.position.z = 26 * naik ** 2; E1.kanan.visible = naik < 0.9;
  E1.getah.visible = true; E1.himpit(clamp(gap / 0.98, 0.5, 1)); E1.isi.visible = naik > 0.3; E1.kerja.visible = naik < 0.3 && t < T.tun; E1.lug.visible = true; E1.air(!demo && t > T.because && t < T.but + 0.3 ? ramp(t, T.fill - 0.1, T.tank + 0.75) : null); U.siapX.value = naik > 0 && t < T.so ? mix(0, 230, ramp(t, T.open + 0.1, T.again)) : 0;
  sendi.visible = (laut && naik > 0.45) || akhir; sendi.position.set(gap / 2, DUDUK, ZC);
  letak(E2, laut && t > T.wall, 218.6 + 9 * (1 - ramp(t, T.again + 0.2, T.again + 0.8)), DUDUK + 3 * (1 - ramp(t, T.again, T.again + 0.6))); E2.air(null); E2.isi.visible = false; E2.kerja.visible = false; dinding(E2.kiri, 0); dinding(E2.kanan, 0); E2.himpit(0.9);
  // the dock: dry, then flooded
  const lv = lin(t, [[T.tight - 0.15, DOK.y - 0.5], [T.float + 0.45, -0.02]]), dy = Math.max(DOK.y + 0.5, lv + APUNG + 0.05 * Math.sin(t * 2) * ramp(t, T.float, T.because)); letak(D, dok, DX, dy); D.isi.visible = false; D.getah.visible = t > T.both; D.himpit(1); D.air(t > T.and - 0.4 ? 0 : null); D.lug.visible = true; D.orang.visible = t < T.and; D.kerja.visible = true; const tutup = [ramp(t, T.both - 0.35, T.shut + 0.12), 0][0]; D.kiri.visible = D.kanan.visible = t > T.then - 0.2; D.kiri.position.y = D.kanan.position.y = 22 * (1 - tutup) ** 1.3; const baris = t > T.tun && t < T.because; wayarD.forEach((o, i) => { o.visible = t > T.then - 0.2 && t < T.and - 0.2; o.position.set(DX + 0.6, dy + 7.9 + D.kiri.position.y, ZC + [14.2, -0.8, -10.3, -16.8, 6.7][i % 5] + (i > 4 ? 1.8 : -1.8) * (i % 5 > 1 ? 0.6 : 1)); });
  NOMBOR.forEach((o, i) => { o.visible = garisan[i].visible = baris; o.position.set(DX + (i === 4 ? 206 : METER[i] + (i ? 6 : 6)), dy + LY + 0.03, ZC); garisan[i].position.set(DX + clamp(METER[i], 0.5, 216.5), dy + LY + 0.02, ZC); });
  lautU.dokU.value = dok ? 0 : 1; dok3.mesh.visible = dok && lv > DOK.y; dok3.level(lv); garisU.dokY.value = lv;
  // air inside things under the sea
  if (cut || zc < 40 || dok) { if (akhir || demo) { kering(-LZ * 2 - 1, -1.75, DUDUK + 0.95, DUDUK + 7.98); kering(-160, 5, -52, -40, -9); kering(ex + 1.8, ex + LZ - 1.8, ey + 0.95, ey + 7.98); } else if (dok) { kering(DOK.x0, DOK.x1 + 3, Math.max(lv, -30), 4, -45); kering(DX + 1.8, DX + LZ - 1.8, dy + 0.95, dy + 7.98); } else { kering(-LZ * 2 - 1, naik > 0.1 ? 5 : -1.75, DUDUK + 0.95, DUDUK + 7.98); kering(ex + (naik > 0.1 ? -3 : 1.8), ex + LZ + (naik > 0.9 ? 0 : -1.8), ey + 0.95, ey + 7.98); } }
  const pamK = ramp(t, T.pump - 0.1, T.out + 0.35), baki = 1 - 0.94 * pamK, terkurung = t > T.pump - 0.4 && t < T.open; if (terkurung) kering(-1.9, gap + 1.9, DUDUK + 0.9 + 7 * baki, DUDUK + 8.8, -5.55);
  airM.visible = terkurung && t < T.then2 && cut; airM.position.set((gap) / 2, DUDUK + 1, 0); airM.scale.set(gap + 3.1, 6.95 * baki, 1);
  pam.visible = t < T.tun || t > T.but; pam.position.set(-1.9, ROAD, 0); if (laut && naik > 0.05) pam.visible = false;
  const roof = (x) => (x < 0 || (!demo && t > T.then2 - 0.2 && x < gap + LZ) || (!demo && !akhir && t > T.but && x > gap && x < gap + LZ) || (t > T.again + 0.5 && x > gap) ? ATAP : null); buka(zc, S, roof); if (cut && ey > -9.2 && !demo && t < T.slow + 0.1 && laut) garisU.ktk.value[0].set(ex, ex + LZ); if (cut && dok && t > T.and) garisU.ktk.value[0].set(DX, DX + LZ);
  // hook: the red car, the ship over it, the machine that did not dig it
  const HK = t < T.first || akhir; kereta.visible = HK; kereta.position.set(keretaX(t), ROAD, -2.1); kereta.roda.forEach((w) => { w.rotation.z = -s * V / 0.32; }); tbm.taruh(t < T.first, -70 + 1.2 * s, -46);
  show(KG, HK, -98 + 6 * s, 0, -24, Math.PI / 2); if (KG.visible) { jejak(KG, 1); ring(KG.position.x - 8, -24, 60, 11.5); }
  // the grab dredger
  show(KO, demo && t > T.sunk, 0, 0, -8, 0); if (KO.visible) { const c = (t - T.first - 0.15) / 1.42, u = ((c % 1) + 1) % 1, gx = S.gali - 6 + 5 * Math.sin(Math.floor(c) * 2.1), dasarY = lantai(gx, -1.5, S), y = u < 0.42 ? mix(-3, dasarY + 0.4, ramp(u, 0, 0.42)) : u < 0.55 ? dasarY + 0.4 : mix(dasarY + 0.4, -3, ramp(u, 0.55, 1)); KO.rotation.y = 0; KO.position.set(gx, 0, -17.2); KO.cakup(y, u < 0.42 ? 1 : 1 - ramp(u, 0.42, 0.55)); ring(gx, -17.2, 29, 10); KO.userData.g = [gx, y, u, dasarY]; } const g = KO.userData.g ?? [0, 0, 0, 0]; lumpur.set(KO.visible, (i, [a, b, c2, d, e], o) => { const k = (t * 0.8 + a) % 1; if (g[2] > 0.44) { o.x = g[0] + (b - 0.5) * 4; o.y = g[1] - 0.4 - 11 * k * k; o.z = -3.6 + (c2 - 0.5) * 4; o.s = 0.08 + 0.22 * d; if (o.y < g[3]) return false; } else return false; o.rx = e * 6; });
  // pontoons and tugs
  const adaP = demo ? t > 2 : t > T.empty && t < T.but + 0.6; for (const [p, dx] of [[P1, -72], [P2, 72]]) { show(p, adaP, ex + LZ / 2 + dx, 0, ZC, Math.PI / 2); if (adaP) { p.wayar(ey + LY + 1.4); ring(p.position.x, ZC - 27.5, 22, 4.5); ring(p.position.x, ZC + 27.5, 22, 4.5); } } if (laut && t < T.slow + 0.3) ring(ex + LZ / 2, ZC, LZ / 2, 21);
  const tk = t > T.like - 0.2 && t < T.water + 0.1, dx = -46 + hanyut * 1.2; show(T1, tk, dx, 0.15 * Math.sin(t * 2), ZC + 15, -Math.PI / 2 + 0.05); show(T2, tk, dx - 6, 0.15 * Math.sin(t * 2 + 2), ZC - 15, -Math.PI / 2 - 0.05); if (tk) { jejak(T1); jejak(T2); lautU.jejak.value[J++].set(ex - 6, ZC, -Math.PI / 2, 0.9); T1.rotation.z = 0.03 * Math.sin(t * 2.3); } [[T1, 9], [T2, -9], [T1, 15], [T2, -15]].forEach(([b, z], i) => ikat(tali[i], tk, [b.position.x + 12, 3.4, b.position.z + (i > 1 ? 1 : -1)], [ex + 1.5, ey + LY + 0.7, ZC + z]));
  // the robot looks on
  robot.visible = t > T.slow && t < T.open; robot.position.set(mix(-7, 3.6, ramp(t, T.slow, T.join)) - 9 * ramp(t, T.w2, T.pump), -13.5 + 0.35 * Math.sin(t * 1.3) - 0.9 * hump(t, T.crazy, T.w2, 1), -9 + 1.5 * Math.sin(t * 0.5)); robot.rotation.set(0.05 * Math.sin(t), 0.4 * Math.sin(t * 0.4), -0.12);
  // the rock ship and its pipe
  const bx = S.timbus + 5, adaB = laut && t > T.then2 - 0.3 && t < T.n89; show(KB, adaB, Math.min(bx, 67) - 38, 0, -4.2, Math.PI / 2); if (adaB) ring(KB.position.x, -4.2, 38, 9); batu.set(adaB && t < T.open + 0.1, (i, [a, b, c, d, e], o) => { const k = (t * 1.5 + a) % 1, u = 1 - (1 - k) * 1; o.x = Math.min(bx, 67) + (b - 0.5) * (1.4 + 9 * u * u); o.y = mix(-17.2, lantai(o.x, -4, S) + 0.2, 1) ; o.y = mix(-14.6, Math.max(o.y, -16.6), u ** 1.3); o.z = -4.2 + (c - 0.5) * (1.4 + 8 * u); if (o.z > -0.3) return false; o.s = 0.22 + 0.42 * d; o.rx = e * 6 + t * 3; o.ry = a * 6 + t * 2; });
  // jets, bubbles, the push of the sea, fish, gulls
  const bocor = hump(t, T.leak - 0.12, T.crazy + 0.05, 0.16); pancut.set(bocor > 0.02, (i, [a, b, c, d, e], o) => { const k = (t * 1.9 + a) % 1; if (b > bocor) return false; const h = c * 6.4, v = 7 + 5 * d; o.x = -1.6 - v * k * 0.75; o.y = ROAD + h - 0.2 + 1.2 * k - 9 * k * k * 0.75; o.z = -0.4 - 4.6 * e + (d - 0.5) * k; if (o.y < ROAD + 0.05) { o.y = ROAD + 0.08; o.s = 0.12; o.sx = 2.2; o.sy = 0.4; return; } o.s = 0.05 + 0.10 * k; o.sx = 3.4 * (1 - 0.6 * k); o.rz = 0.5 * k + 0.1; });
  const tol = hump(t, T.at + 0.1, T.closed + 0.1, 0.35); tekan.set(tol > 0.02 && cut, (i, [a, b, c, d, e], o) => { const k = (t * 0.95 + a) % 1; if (d > tol) return false; const luar = i % 3; o.x = mix(24, 1.5, k); o.y = luar ? ATAP + 0.5 + 5.5 * b * b : DUDUK - 0.7 + 8.9 * b; o.z = luar ? -0.6 - 22 * c : 0; if (!luar) return false; o.s = 0.05 + 0.06 * e; o.sx = 12; o.sy = 0.7; });
  const bk = Math.max(demo ? hump(t, T.sink - 0.3, T.first + 0.1) : 0, hump(t, T.slow - 0.1, T.but + 0.7)); buih.set(bk > 0.02, (i, [a, b, c, d, e], o) => { const k = (t * 0.45 + a) % 1; if (d > bk) return false; o.x = ex + (i % 4 ? (b < 0.4 ? -0.6 + 3 * b : b * 60) : 0) + 0.5 * Math.sin(t * 3 + a * 40) * k; o.y = ey + LY * c + (-0.5 - ey - LY * c) * k; o.z = ZC + 21 - 42 * e; if (o.y > -0.5) return false; o.s = 0.06 + 0.16 * a * (0.5 + k); });
  ikan.set((cut && t < T.first) || akhir || (t > T.slow && t < T.at) || (t > T.then2 && t < T.n89), (i, [a, b, c, d, e], o) => { const g2 = i % 2, bx2 = akhir || t < T.sink + 0.4 ? -110 + 5 * s : t < T.first ? 26 - 3 * t : t < T.at ? -14 + 3.2 * (t - T.slow) : 40 + 3 * (t - T.then2); o.x = bx2 + g2 * 22 + 9 * (a - 0.5) + 0.5 * Math.sin(t * 2 + a * 9); o.y = -8 - g2 * 2.5 + 3 * (b - 0.5) + 0.4 * Math.sin(t * 1.4 + b * 9); o.z = -12 - g2 * 12 - 7 * c; o.s = 0.13 + 0.07 * d; o.sx = 3; o.sy = 1.1; o.sz = 0.5; o.ry = 0.25 * Math.sin(t * 9 + e * 20); });
  camar.set(!udara, (i, [a, b, c, d, e], o) => { const px = t < T.first || akhir ? -60 : t < T.tun ? 300 : t < T.like ? 760 : 20, an = t * (0.16 + 0.1 * a) + b * 6.3, rr = 30 + 60 * c; o.x = px + Math.cos(an) * rr; o.z = -90 + Math.sin(an) * rr; o.y = 26 + 26 * d; o.s = 1.1; o.sy = 1.5 * Math.sin(t * (5 + 2 * a) + e * 9) + 0.4; o.ry = -an + 1.57; });
  // lights on the guilty part and the answer
  U.lampuU.value = 1; U.merah.value = hump(t, T.leak - 0.15, T.crazy, 0.2); U.oren.value = Math.max(0.9 * hump(t, T.rubber - 0.12, T.w2 - 0.05, 0.25), hump(t, T.closed - 0.05, T.then2 - 0.05, 0.18));
  rantai(lin(t, [[T.n89 - 0.05, 0], [T.times + 0.45, NK + 9]]), 1 - ramp(t, T.so - 0.1, T.so + 0.25));
  const atas = ramp(camera.position.y, 300, 2200); hazeU.hazeRange.value = mix(RANGE, 26000, atas); hazeU.hazeTop.value = mix(TOPH, 900, atas); sea3.set(t, camera); sea3.level(-1.2 * atas); const near = mix(0.8, 60, atas); if (camera.near !== near) { camera.near = near; camera.updateProjectionMatrix(); } if (dok3.mesh.visible) dok3.set(t, camera); sea3.mirror(1);
}

// 5. WORDS ON THE PICTURE: only the numbers and the two countries
const besar = (t, text, t0, t1, y = 330, size = 150, sub = '', x = 540) => { const k = hump(t, t0, t1, 0.16); if (k <= 0) return; const u = W / 1080, z = 1 + 0.14 * (1 - ramp(t, t0, t0 + 0.22)); pen.save(); pen.scale(u, u); pen.translate(x, y); pen.scale(z, z); pen.globalAlpha = k; pen.textAlign = 'center'; pen.textBaseline = 'middle'; pen.lineJoin = 'round'; pen.shadowColor = 'rgba(0,0,0,.4)'; pen.shadowBlur = 22 * u; pen.font = `800 ${size}px Inter, sans-serif`; pen.letterSpacing = '-3px'; pen.strokeStyle = 'rgba(12,16,20,.92)'; pen.lineWidth = size * 0.13; pen.strokeText(text, 0, 0); pen.shadowColor = 'transparent'; pen.fillStyle = '#fff'; pen.fillText(text, 0, 0); if (sub) { pen.font = '700 44px Inter, sans-serif'; pen.letterSpacing = '0px'; pen.lineWidth = 9; pen.strokeText(sub, 0, size * 0.78); pen.fillText(sub, 0, size * 0.78); } pen.restore(); };
const at2 = (p) => { const v = new THREE.Vector3(...p).project(camera); return [(v.x + 1) / 2 * 1080, (1 - v.y) / 2 * 1920]; };
const bendera = (t, p, nama, t0, t1, warna) => { const k = hump(t, t0, t1, 0.25); if (k <= 0) return; const u = W / 1080, [x, y] = at2(p), h = 170 * ramp(t, t0, t0 + 0.35); pen.save(); pen.scale(u, u); pen.globalAlpha = k; pen.lineCap = 'round'; pen.shadowColor = 'rgba(0,0,0,.45)'; pen.shadowBlur = 14 * u; pen.strokeStyle = '#fff'; pen.lineWidth = 8; pen.beginPath(); pen.moveTo(x, y); pen.lineTo(x, y - h); pen.stroke(); pen.fillStyle = '#fff'; pen.beginPath(); pen.arc(x, y, 13, 0, 7); pen.fill(); const w0 = 150, h0 = 96, N = 26; for (let i = 0; i < N; i++) { const a = i / N, dy = 7 * a * Math.sin(a * 6 - t * 7), sx = x + 5 + a * w0; warna(sx, y - h + dy, w0 / N + 1, h0, a); } pen.shadowBlur = 8 * u; pen.font = '700 50px Inter, sans-serif'; pen.textAlign = 'left'; pen.textBaseline = 'middle'; pen.lineJoin = 'round'; pen.strokeStyle = 'rgba(12,16,20,.92)'; pen.lineWidth = 10; pen.strokeText(nama, x + 178, y - h + 48); pen.fillStyle = '#fff'; pen.fillText(nama, x + 178, y - h + 48); pen.restore(); };
const dk = (x, y, w, h, a) => { pen.shadowBlur = 0; pen.fillStyle = '#c8102e'; pen.fillRect(x, y, w, h); pen.fillStyle = '#fff'; if (a > 0.31 && a < 0.43) pen.fillRect(x, y, w, h); else pen.fillRect(x, y + h * 0.43, w, h * 0.14); }, de = (x, y, w, h) => { pen.shadowBlur = 0; ['#111111', '#d00000', '#ffce00'].forEach((c, i) => { pen.fillStyle = c; pen.fillRect(x, y + h * i / 3, w, h / 3 + 0.5); }); };
function overlay(t) {
  cross(t, [-84, -46, 0], 120, T.bored + 0.05, T.sink - 0.1);
  besar(t, `${Math.round(217 * ramp(t, T.m217 - 0.1, T.meter + 0.1))} m`, T.m217 - 0.1, T.field - 0.1); besar(t, '2 padang bola', T.field - 0.05, T.heavy - 0.05, 330, 112);
  besar(t, Math.round(73500 * ramp(t, T.t73 - 0.05, T.tan)).toLocaleString('en-US'), T.t73 - 0.1, T.then + 0.05, 300, 176, 'tan, satu ketul biasa');
  besar(t, `${Math.round(clamp(lin(t, [[T.n89 - 0.05, 0], [T.times + 0.35, 89]]), 0, 89))}`, T.n89 - 0.05, T.done - 0.02, 300, 210, 'ketul'); besar(t, `${Math.round(18 * ramp(t, T.n18 - 0.1, T.km + 0.2))} km`, T.n18 - 0.15, T.so - 0.05, 800, 150, '', 790);
  bendera(t, [640, 3, ZC], 'Denmark', T.den - 0.12, T.so - 0.08, dk); bendera(t, [FAR - 10, 3, ZC], 'Jerman', T.ger - 0.12, T.so - 0.08, de);
}
film3d({ duration: END, update, overlay, shutter: 0.55, sfx: [
  { type: 'enjin', from: 0, to: T.sink, gain: 1 }, { type: 'desir', at: T.sea0, gain: 0.9 }, { type: 'hon', at: 1.6, gain: 0.5 }, { type: 'gemuruh', at: T.bored - 0.2, gain: 0.8 }, { type: 'pop', at: T.bored + 0.05, gain: 1 }, { type: 'desir', at: T.sink - 0.15, gain: 1.1 }, { type: 'air', from: 1, to: T.tun, gain: 0.7 }, { type: 'derit', from: T.sink, to: T.first, gain: 0.7 }, { type: 'desir', at: T.first - 0.05, gain: 1.1 },
  { type: 'enjin', from: T.first, to: T.tun, gain: 0.5 }, { type: 'percik', at: T.first + 0.25, gain: 0.9 }, { type: 'hentak', at: T.dig + 0.05, gain: 0.8 }, { type: 'gemuruh', at: T.trench, gain: 0.8 }, { type: 'percik', at: T.not, gain: 0.6 }, { type: 'gemuruh', at: T.not + 0.8, gain: 0.7 }, { type: 'desir', at: T.tun - 0.15, gain: 1.3 }, { type: 'percik', at: T.tun, gain: 0.8 },
  { type: 'angin', from: T.tun, to: T.then, gain: 0.8 }, { type: 'desir', at: T.one, gain: 1 }, { type: 'angin', from: T.one, to: T.long, gain: 1 }, { type: 'ting', at: T.meter + 0.1, gain: 0.8 }, { type: 'desir', at: T.long, gain: 1 }, { type: 'pop', at: T.field, gain: 0.8 }, { type: 'desir', at: T.heavy, gain: 1 }, { type: 'hentak', at: T.tan, gain: 1.2 }, { type: 'derit', from: T.then, to: T.shut + 0.2, gain: 0.9 }, { type: 'hentak', at: T.shut + 0.1, gain: 1.5 }, { type: 'gemuruh', at: T.shut + 0.25, gain: 0.8 },
  { type: 'air', from: T.tight - 0.2, to: T.because, gain: 1.4 }, { type: 'percik', at: T.tight - 0.1, gain: 1 }, { type: 'desir', at: T.and - 0.1, gain: 0.8 }, { type: 'ting', at: T.float + 0.3, gain: 0.8 }, { type: 'desir', at: T.because + 0.2, gain: 0.8 }, { type: 'hon', at: T.like + 0.35, gain: 0.9 }, { type: 'desir', at: T.tug - 0.1, gain: 1.1 }, { type: 'enjin', from: T.tug - 0.2, to: T.water, gain: 1.1 }, { type: 'air', from: T.tug - 0.2, to: T.slow, gain: 1 },
  { type: 'desir', at: T.water - 0.15, gain: 0.9 }, { type: 'percik', at: T.fill, gain: 1 }, { type: 'air', from: T.fill, to: T.tank + 0.6, gain: 1.2 }, { type: 'percik', at: T.slow + 0.05, gain: 1.2 }, { type: 'derit', from: T.slow, to: T.down + 0.5, gain: 0.7 }, { type: 'air', from: T.slow, to: T.at, gain: 0.6 }, { type: 'gemuruh', at: T.down + 0.65, gain: 1.1 }, { type: 'percik', at: T.leak - 0.1, gain: 1.4 }, { type: 'air', from: T.leak - 0.1, to: T.crazy, gain: 1.6 }, { type: 'pop', at: T.rubber - 0.1, gain: 0.9 },
  { type: 'derit', from: T.w2, to: T.pump - 0.3, gain: 0.6 }, { type: 'hentak', at: T.pump - 0.35, gain: 0.8 }, { type: 'enjin', from: T.pump - 0.2, to: T.at, gain: 0.9 }, { type: 'air', from: T.pump, to: T.at, gain: 1.2 }, { type: 'gemuruh', at: T.at + 0.2, gain: 1.2 }, { type: 'gemuruh', at: T.itself, gain: 1.3 }, { type: 'desir', at: T.push, gain: 1.1 }, { type: 'derit', from: T.push, to: T.closed + 0.1, gain: 1 }, { type: 'hentak', at: T.closed + 0.05, gain: 1.6 }, { type: 'ting', at: T.closed + 0.1, gain: 0.8 },
  { type: 'desir', at: T.then2, gain: 1.1 }, { type: 'gemuruh', at: T.bury - 0.2, gain: 1.4 }, { type: 'gemuruh', at: T.stone, gain: 1.3 }, { type: 'desir', at: T.open - 0.1, gain: 1 }, { type: 'derit', from: T.open, to: T.wall + 0.3, gain: 0.9 }, { type: 'desir', at: T.again, gain: 1.1 }, { type: 'hentak', at: T.again + 0.75, gain: 1.2 }, { type: 'desir', at: T.n89 - 0.1, gain: 1.2 }, { type: 'ting', at: T.times + 0.3, gain: 1 }, { type: 'angin', from: T.n89, to: T.so, gain: 0.9 }, { type: 'pop', at: T.den, gain: 0.9 }, { type: 'pop', at: T.ger, gain: 0.9 }, { type: 'desir', at: T.so + 0.1, gain: 1.3 }, { type: 'percik', at: T.so + 0.4, gain: 1.1 }, { type: 'enjin', from: T.so + 0.4, to: END, gain: 1 },
] });
