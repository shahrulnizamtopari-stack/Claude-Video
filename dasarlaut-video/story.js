// "Terowong bawah laut ni, tak dikorek pun."  How a tunnel is built on land, floated out, sunk and pushed shut by the sea, told in one drone take.
// See dunia.js (sea, trench, cuts), ketul.js (element, joint, traffic), kapal.js (work ships), kilang.js (factory, dock).
import { THREE, voice, arrow, blink, box3, drone, film3d, followShadows, clamp, mix, ramp, camera, pen, W, H, label, scene, random, hazeU } from 'dron';
import { sea3, dok3, lautU, buka, dasar, KTK, TUTUP, BED, LANTAI, DOK, FAR, batuS } from './dunia.js';
import { ketul, tutup, sambungan, lalu, ketulU, LZ, LY, XC } from './ketul.js';
import { pengorek, ponton, tunda, kargo, kapalBatu } from './kapal.js';
import { pintuDok } from './kilang.js';
followShadows();

// 1. BEATS
const say = await voice(), END = 58.4;
const T = { bored: say('dikorek'), sink: say('dia'), sunk: say('ditenggelamkan'), first: say('mula-mula'), dig: say('gali'), trench: say('parit'), not: say('bukan'), top: say('atas'), tun: say('terowong', 2), made: say('dibuat'), land: say('darat'), fac: say('kilang'), one: say('satu'), m217: say('dua'), meter: say('meter'), long: say('panjang'), field: say('padang'), heavy: say('berat'), t73: say('tujuh'), tan: say('tan'), con: say('konkrit'), then: say('lepas'), both: say('dua-dua'), shut: say('ditutup'), tight: say('rapat'), and: say('dan'), float: say('terapung'), because: say('sebab'), empty: say('kosong'), like: say('macam'), tug: say('bot'), pull: say('tarik'), sea: say('laut', 3), water: say('air'), fill: say('dimasukkan'), tank: say('tangki'), slow: say('pelan-pelan'), down: say('turun'), but: say('tapi'), join: say('sambung'), leak: say('bocor'), crazy: say('gila'), end: say('hujung', 2), rubber: say('getah'), thick: say('tebal'), w2: say('air', 3), pump: say('dipam'), out: say('keluar'), at: say('terus'), itself: say('sendiri'), push: say('tolak'), closed: say('rapat', 2), then2: say('lepas', 2), bury: say('timbus'), stone: say('batu'), open: say('buka'), wall: say('dinding'), again: say('sambung', 2), n89: say('sembilan'), times: say('kali'), done: say('siap'), n18: say('lapan'), km: say('kilometer'), den: say('denmark'), ger: say('jerman'), so: say('jadi'), above: say('atas', 2), dare: say('berani') };
const hump = (t, a, b, e = 0.3) => ramp(t, a, a + e) * (1 - ramp(t, b - e, b));
const lin = (t, K) => { let i = 0; while (i < K.length - 1 && t >= K[i + 1][0]) i++; const a = K[i], b = K[i + 1]; return b ? mix(a[1], b[1], clamp((t - a[0]) / (b[0] - a[0]))) : a[1]; };
const key = (t, K) => { let i = 0; while (i < K.length - 1 && t >= K[i + 1][0]) i++; const a = K[i], b = K[i + 1]; return b ? mix(a[1], b[1], ramp(t, a[0], b[0])) : a[1]; };
const DUDUK = LANTAI + 0.55, APUNG = -8.45, D0 = DOK.x, DZ = -521, F = 60, ZJ = F - LZ;              // resting height, floating height; F: front of the element at sea; ZJ: its joint
const B1 = T.sink - 0.12, B2 = T.first - 0.1, X1 = T.but + 0.02, X2 = T.then2 - 0.12, XS = T.so + 0.42;       // two rewinds; the drone dives to the joint and comes back

// 2. CAMERA
const B = box3, IN = { see: B(-20, -8.4, DUDUK, DUDUK + 11, -3, 0), turn: 5, tilt: 3, fill: 1, lens: 0.1, fov: 50 };
drone([
  { t: 0, ...IN },
  { t: T.bored + 0.1, see: B(-19.5, 19.5, -29, 5, -2, 0), turn: 13, tilt: 5, fill: 1, lens: 0.15, fov: 42 },
  { t: B1 + 0.05, see: B(-22, 22, -29, 9, -8, 0), turn: 16, tilt: 6, fill: 1, lens: 0.15, fov: 42 },
  { t: T.sunk + 0.9, see: B(-28, 28, -28, 13, -20, 0), turn: 21, tilt: 7, fill: 1, lens: 0.15, fov: 42 },
  { t: T.trench, see: B(-29, 29, -28, 30, -12, 2), turn: 16, tilt: 7, fill: 1, lens: 0.15, fov: 42 },
  { t: T.top + 0.3, see: B(-26, 26, -29, 14, -12, 2), turn: 10, tilt: 9, fill: 1, lens: 0.2, fov: 42 },
  { t: T.made, see: B(-130, 20, 0, 30, -640, -260), turn: 24, tilt: 24, fill: 1, lens: 0, fov: 42 },
  { t: T.one, see: B(-142, 0, 0, 20, -645, -410), turn: 32, tilt: 27, fill: 1, lens: 0.1, fov: 42 },
  { t: T.field, see: B(-146, 8, 0, 20, -640, -405), turn: 40, tilt: 30, fill: 1, lens: 0.1, fov: 42 },
  { t: T.t73 + 0.6, see: B(D0 - 30, D0 + 30, -9, 16, -510, -412), turn: 30, tilt: 20, fill: 1, lens: 0.1, fov: 42 },
  { t: T.shut + 0.2, see: B(D0 - 21, D0 + 22, -10, 10, -436, -406), turn: 19, tilt: 16, fill: 1, lens: 0.2, fov: 42 },
  { t: T.float + 0.1, see: B(D0 - 21, D0 + 23, -9, 11, -446, -398), turn: 14, tilt: 17, fill: 1, lens: 0.2, fov: 42 },
  { t: T.empty, see: B(-27, 27, -18, 18, F - 30, F), turn: 20, tilt: 9, fill: 1, lens: 0.2, fov: 42 },
  { t: T.like + 0.5, see: B(-28, 28, -16, 19, F - 30, F), turn: 25, tilt: 11, fill: 1, lens: 0.2, fov: 42 },
  { t: T.pull + 0.5, see: B(-38, 38, 0, 14, F - 170, F + 40), turn: 34, tilt: 20, fill: 1, lens: 0.1, fov: 42 },
  { t: T.fill + 0.2, see: B(-24, 24, -14, 15, F - 20, F), turn: 24, tilt: 9, fill: 1, lens: 0.25, fov: 42 },
  { t: T.slow + 0.2, see: B(-27, 27, -26, 13, F - 20, F), turn: 19, tilt: 7, fill: 1, lens: 0.15, fov: 42 },
  { t: T.down + 0.45, see: B(-26, 26, -30, 9, F - 20, F), turn: 17, tilt: 6, fill: 1, lens: 0.15, fov: 42 },
  { t: X1 + 0.6, see: B(XC - 7, XC, -31, -15, ZJ - 10, ZJ + 10), turn: 74, tilt: 6, fill: 1, lens: 0.15, fov: 38 },
  { t: T.leak + 0.1, see: B(XC - 7, XC, -29.4, -17.4, ZJ - 6.8, ZJ + 6.8), turn: 78, tilt: 5, fill: 1, lens: 0.2, fov: 38 },
  { t: T.rubber + 0.2, see: B(XC - 5, XC, -22.4, -16.6, ZJ - 3.4, ZJ + 3.4), turn: 70, tilt: 7, fill: 1, lens: 0.3, fov: 38 },
  { t: T.pump, see: B(XC - 7, XC, -29, -17.6, ZJ - 6.4, ZJ + 6.4), turn: 76, tilt: 5, fill: 1, lens: 0.2, fov: 38 },
  { t: T.closed + 0.1, see: B(XC - 7, XC, -29.6, -17, ZJ - 7.2, ZJ + 7.2), turn: 81, tilt: 5, fill: 1, lens: 0.2, fov: 38 },
  { t: X2 - 0.3, see: B(XC - 7, XC, -29.6, -17, ZJ - 7.2, ZJ + 7.2), turn: 82, tilt: 5, fill: 1, lens: 0.2, fov: 38 },
  { t: X2 + 0.55, see: B(-29, 31, -28, 14, F - 40, F), turn: 20, tilt: 8, fill: 1, lens: 0.15, fov: 42 },
  { t: T.wall + 0.2, see: B(-25, 25, -29, 8, F - 10, F), turn: 12, tilt: 7, fill: 1, lens: 0.15, fov: 42 },
  { t: T.again + 0.1, see: B(-34, 34, -28, 20, F - 60, F), turn: 8, tilt: 14, fill: 1, lens: 0.1, fov: 42 },
  { t: T.times + 0.1, see: B(-330, 330, 0, 10, -1000, 1300), turn: 6, tilt: 52, fill: 1, lens: 0, fov: 44 },
  { t: T.km, see: B(-420, 420, 0, 10, -2500, FAR + 100), turn: 4, tilt: 64, fill: 1, lens: 0, fov: 46 },
  { t: T.ger + 0.2, see: B(-420, 420, 0, 10, -2400, FAR + 100), turn: 4, tilt: 62, fill: 1, lens: 0, fov: 46 },
  { t: T.above + 0.35, see: B(-24, 24, -30, 12, -8, 0), turn: 9, tilt: 7, fill: 1, lens: 0.15, fov: 44 },
  { t: END, ...IN },
]);

// 3. THINGS THAT MOVE
const A = ketul(), C = ketul(), D = ketul(), KO = pengorek(), P1 = ponton(), P2 = ponton(), T1 = tunda(), T2 = tunda('#6b2a22'), T3 = tunda('#23463a'), KG = kargo(), KB = kapalBatu(batuS);
const NK = 89, STEP = (FAR + 20 + 330) / NK, rantai = (() => { const g = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial({ color: '#ffb45a', transparent: true, opacity: 0.9, depthWrite: false }), NK); g.frustumCulled = false; g.layers.set(1); g.userData.skip = true; g.raycast = () => {}; g.setColorAt(0, new THREE.Color('#fff')); scene.add(g); const M = new THREE.Matrix4(), c = new THREE.Color(); return { o: g, set(n, k) { g.visible = n > 0 && k > 0.01; if (!g.visible) return; g.material.opacity = 0.9 * k; for (let i = 0; i < NK; i++) { const on = clamp(n - i); g.setMatrixAt(i, M.makeScale(50 * on + 1e-3, 1, (STEP - 7) * on + 1e-3).setPosition(0, 2.5, -330 + (i + 0.5) * STEP)); g.setColorAt(i, c.setRGB(1, 1, 1).lerp(new THREE.Color(2.2, 2, 1.7), clamp(1 - (n - i) / 9) * (n < NK + 8 ? 1 : 0))); } g.instanceMatrix.needsUpdate = g.instanceColor.needsUpdate = true; } }; })();
const hujung = new THREE.Mesh(new THREE.PlaneGeometry(40, 7), new THREE.MeshBasicMaterial({ color: '#b9ab8d' })); hujung.userData.skip = true; hujung.raycast = () => {}; scene.add(hujung);   // the tube goes on: no hole at its far end
// stones pouring out of the pipe, and mud falling from the grab
const curah = (n, seed, mat, size) => { const r = random(seed), L = Array.from({ length: n }, () => ({ a: r(), x: r() - 0.5, z: r() - 0.5, s: size * (0.5 + r()), w: r() * 6 })), m = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 0), mat, n), M = new THREE.Matrix4(), q = new THREE.Quaternion(), ax = new THREE.Vector3(0.6, 0.6, 0.5).normalize(), v = new THREE.Vector3(), s = new THREE.Vector3(); m.frustumCulled = false; m.userData.skip = true; m.raycast = () => {}; scene.add(m); return (t, k, x, y0, y1, z, wide) => { m.visible = k > 0.01; if (!m.visible) return; L.forEach((p, i) => { const u = (t * 1.1 + p.a) % 1, y = mix(y0, y1, u), w = 1.2 + wide * u ** 1.4; m.setMatrixAt(i, M.compose(v.set(x + p.x * w, y, z + p.z * w * 0.5), q.setFromAxisAngle(ax, u * p.w * 2), s.setScalar(i < n * k ? p.s : 1e-4))); }); m.instanceMatrix.needsUpdate = true; }; };
const batuJatuh = curah(260, 6, batuS, 0.42), lumpurJatuh = curah(90, 9, new THREE.MeshStandardMaterial({ color: '#6d5a42', roughness: 1 }), 0.3);
const show = (o, on, x = 0, y = 0, z = 0, h = 0) => { o.visible = on; o.position.set(x, y, z); o.rotation.y = h; };
let J = 0; const jejak = (o, k) => { if (J < 7 && k > 0.02) lautU.jejak.value[J++].set(o.position.x, o.position.z, o.rotation.y, k); }, RANGE = hazeU.hazeRange.value, TOPH = hazeU.hazeTop.value;

// 4. EVERY FRAME
/** Where the sea is cut open: along z (z), along x at the joint (x), or closed (null). */
const potongan = (t) => { if (t >= X1 && t < X2) return { x: XC, mid: ZJ }; const z = lin(t, [[0, 0], [T.tun - 0.45, 0], [T.tun + 0.35, TUTUP], [T.because - 0.25, TUTUP], [T.because + 0.4, F], [T.tug + 0.0, F], [T.tug + 0.55, TUTUP], [T.water - 0.55, TUTUP], [T.water + 0.05, F], [T.again + 0.1, F], [T.again + 0.95, TUTUP], [XS, TUTUP], [XS + 0.001, 0], [END, 0]]); return z > TUTUP - 1 ? null : { z }; };
function update(t) {
  J = 0; lautU.jejak.value.forEach((v) => v.set(0, 0, 0, 0)); KTK.forEach((v) => v.set(0, 0, 0, 0));
  const cut = potongan(t), hook = t < B1, turunkan = t >= B1 && t < B2, gali = t >= B2 && t < T.made + 0.1, kilang = t >= B2 && t < T.because + 0.5, laut = t >= T.float - 0.2 && t < T.n89 + 0.3, tamat = t >= T.n89 + 0.3, s = t > 30 ? t - END : t;
  // the trench
  const S = { gali: gali ? ramp(t, T.dig - 0.1, T.not + 0.9) : 1, dari: -300 }; dasar(hook || tamat ? { gali: 0, dari: -300 } : S);
  const batuK = [ramp(t, T.stone - 0.05, T.wall + 0.15), ramp(t, T.bury - 0.15, T.stone + 0.1)]; buka(cut, S, { timbus: hook || tamat ? 1 : t > X2 ? batuK : 0, dasarBatu: gali ? 0 : 1 });
  // the element at sea (A) and the one behind it (C); the element in the dock (D)
  const siap = hook || tamat, turun = ramp(t, T.slow + 0.1, T.down + 0.5), ay = siap ? DUDUK : turunkan ? mix(-9.5, -19.5, ramp(t, B1, B2 + 0.2)) : mix(APUNG - 0.5 * ramp(t, T.fill, T.slow), DUDUK, turun), af = siap || turunkan ? 0 : F;
  show(A, siap || turunkan || (laut && !(t >= X1 && t < X2)), 0, ay + (laut && turun < 0.02 ? 0.10 * Math.sin(t * 1.3) : 0), af - LZ / 2 + 0.05); const maju = !tamat && t > T.again && cut && cut.z > F + 0.5 ? cut.z : 0; show(C, siap || maju > 0, 0, DUDUK, maju ? maju - LZ / 2 + 0.05 : -LZ * 1.5); C.lug.visible = C.getah.visible = false; tutup(C, 0); hujung.visible = siap || t > T.open - 0.1; hujung.position.set(0, DUDUK + 4.4, siap ? -433 : F - LZ + 0.5);
  const buka2 = t > X2 ? 1 - ramp(t, T.open - 0.05, T.wall + 0.2) : 1, jernih = Math.max(hump(t, T.empty - 0.3, T.like + 0.25, 0.3), hump(t, T.water + 0.1, T.slow + 0.1, 0.3)); tutup(A, siap ? 0 : buka2, 1 - 0.84 * jernih, !siap && t > T.because - 0.3 && t < X1 ? 0.92 * ramp(t, T.fill, T.tank + 0.6) : -1); A.dinding.visible = A.dinding.visible && t < T.open - 0.1;
  A.getah.visible = A.lug.visible = !siap; A.isi.visible = siap || jernih > 0.02 || t > T.open - 0.1;
  show(D, kilang, D0, DOK.y + 0.5 + Math.max(0, lin(t, [[T.tight - 0.2, DOK.y], [T.float, -0.02]]) - (DOK.y + 0.5 - APUNG)), DZ); tutup(D, ramp(t, T.both - 0.1, T.shut + 0.25)); D.getah.visible = t > T.both - 0.3; D.isi.visible = t < T.tight;
  ketulU.lampuU.value = siap ? 1 : t > T.open - 0.1 && t > X2 ? ramp(t, T.open + 0.1, T.wall + 0.4) : jernih > 0.02 ? 0.35 * jernih : 0.03;
  ketulU.merah.value = hump(t, T.leak - 0.2, T.crazy - 0.1, 0.3); ketulU.oren.value = 0.9 * hump(t, T.closed - 0.12, T.then2 - 0.05, 0.22) + 0.5 * hump(t, T.rubber - 0.1, T.w2 - 0.1, 0.3);
  if (A.visible && cut && cut.z !== undefined && Math.abs(cut.z - af) < 1) KTK[0].set(-21, 21, A.position.y, A.position.y + LY);
  if (maju) KTK[0].set(-21, 21, DUDUK, DUDUK + LY);
  // traffic
  lalu(s, siap && !!cut, DUDUK, 0); show(KG, hook || (t > T.and && t < T.pull) || t > T.so, hook || t > T.so ? -18 + 3.2 * s : mix(200, -120, clamp((t - T.and) / (T.tug - T.and + 0.6))), 0, hook || t > T.so ? -135 + 5 * s : -330, hook || t > T.so ? 0.42 : -Math.PI / 2 + 0.1); if (KG.visible) jejak(KG, 1);
  // digging: the grab goes down open, bites, comes up shut
  show(KO, gali, 6, 0, -13); const c = (t - B2) / 1.42, u = ((c % 1) + 1) % 1, lantai = BED - 11.6 * S.gali; KO.cakup(u < 0.45 ? mix(-4, lantai + 0.5, ramp(u, 0, 0.42)) : mix(lantai + 0.5, -4, ramp(u, 0.55, 1)), u < 0.42 ? 1 : 1 - ramp(u, 0.42, 0.55)); KO.position.x = 6 + 13 * Math.sin(Math.floor(c) * 2.2 + ramp(u, 0.85, 1) * 2.2) * 0.8; lumpurJatuh(t, gali && u > 0.5 ? 1 : 0, KO.position.x, lerpY(u, lantai), lantai, 0.6, 4);
  // lowering pontoons and tugs
  const tiba = ramp(t, T.like - 0.2, T.pull + 0.2), adaP = turunkan || (t > T.like - 0.3 && t < X2 + 0.1); show(P1, adaP, 0, 0, turunkan ? -LZ / 2 + 70 : mix(-520, F - LZ / 2 + 70, tiba)); show(P2, adaP, 0, 0, turunkan ? -LZ / 2 - 70 : mix(-700, F - LZ / 2 - 70, tiba)); if (adaP) for (const p of [P1, P2]) p.wayar(turunkan || tiba > 0.98 ? A.position.y + LY + 1.5 : 6);
  const tk = ramp(t, T.like + 0.1, T.pull + 0.15), pergi = ramp(t, T.sea + 0.1, T.fill + 0.2), adaT = t > T.like && t < T.slow; show(T1, adaT, mix(95, 13, tk) + 60 * pergi, 0, F + mix(-20, 30, tk) + 90 * pergi, mix(-0.9, 0.12, tk) + 0.5 * pergi); show(T2, adaT, mix(-95, -13, tk) - 60 * pergi, 0, F + mix(-10, 36, tk) + 90 * pergi, mix(0.9, -0.12, tk) - 0.5 * pergi); show(T3, adaT || (t > T.float && t < T.like + 0.2), mix(-46, 4, tk), 0, F + mix(-66, -LZ - 34, tk), 0.4 * (1 - tk)); for (const b of [T1, T2]) if (cut && b.position.z + 16 > cut.z) b.visible = false; if (adaT) { jejak(T1, 1); jejak(T2, 1); jejak(T3, 0.8); lautU.jejak.value[J++].set(0, F + 6, 0, 0.8 * tk * (1 - pergi)); }
  // the joint
  const gap = lin(t, [[X1, 4.2], [T.join, 1.35], [T.w2 + 0.1, 1.35], [T.w2 + 0.9, 0.92], [T.push - 0.05, 0.92], [T.push + 0.42, 0.36]]), sisa = 1 - 0.93 * ramp(t, T.pump, T.at + 0.1); sambungan(t >= X1 && t < X2, ZJ, DUDUK, gap, sisa); if (t >= X1 && t < X2) KTK[0].set(-60, 60, DUDUK, DUDUK + LY);
  // rock
  const kx = mix(27.5, -27.5, ramp(t, T.stone - 0.15, T.open + 0.05)), adaB = t > X2 && t < T.n89 + 0.2; show(KB, adaB, kx, 0, F - 36.5); batuJatuh(t, adaB && t < T.wall + 0.25 ? 1 : 0, kx, -18, mix(LANTAI + 1, BED, t < T.stone + 0.2 ? batuK[1] : batuK[0]), F + 1.4, 6);
  rantai.set(lin(t, [[T.n89 + 0.05, 0], [T.times + 0.35, NK + 10]]), 1 - ramp(t, T.so - 0.2, T.so + 0.35)); if (t > T.so + 0.4 || t < T.n89) rantai.o.visible = false;
  // water in the dock
  const lv = lin(t, [[T.tight - 0.2, DOK.y - 0.4], [T.float, -0.02]]), kering = t >= B2 && t < T.float + 0.05; lautU.dokU.value = kering ? 0 : 1; dok3.mesh.visible = kering && lv > DOK.y; dok3.level(lv);
  const atas = ramp(camera.position.y, 300, 2200); hazeU.hazeRange.value = mix(RANGE, 26000, atas); hazeU.hazeTop.value = mix(TOPH, 900, atas); sea3.level(-1.2 * atas); const near = mix(1, 60, atas); if (camera.near !== near) { camera.near = near; camera.updateProjectionMatrix(); } sea3.set(t, camera); if (dok3.mesh.visible) dok3.set(t, camera); sea3.mirror(1);
}
function lerpY(u, lantai) { return u > 0.55 ? mix(lantai + 0.5, -4, ramp(u, 0.55, 1)) : lantai + 1; }

// 5. NAMES ON SCREEN
const at2 = (p) => { const v = new THREE.Vector3(...p).project(camera); return [(v.x + 1) / 2 * 1080, (1 - v.y) / 2 * 1920]; };
const draw = (k, fn) => { if (k <= 0) return; const u = W / 1080; pen.save(); pen.scale(u, u); pen.globalAlpha = k; pen.textBaseline = 'middle'; fn(u); pen.restore(); };
const pill = (x, y, text, { font = 32, ink = '#f6f0e4', back = 'rgba(18,22,28,.80)' } = {}) => { pen.font = `600 ${font}px Inter, sans-serif`; const w = pen.measureText(text).width + 44, h = font * 1.95; pen.fillStyle = back; pen.beginPath(); pen.roundRect(x - w / 2, y - h / 2, w, h, h / 2); pen.fill(); pen.fillStyle = ink; pen.textAlign = 'center'; pen.fillText(text, x, y + 2); };
const big = (t, value, unit, t0, t1, note = '') => draw(hump(t, t0, t1, 0.22), () => { pen.font = '700 124px Inter, sans-serif'; const w = pen.measureText(value).width; pen.font = '600 50px Inter, sans-serif'; const w2 = pen.measureText(unit).width, x = 540 - (w + 18 + w2) / 2, pw = Math.max(w + 18 + w2, note ? 500 : 0) + 70; pen.fillStyle = 'rgba(18,22,28,.62)'; pen.beginPath(); pen.roundRect(540 - pw / 2, 150, pw, note ? 226 : 176, 30); pen.fill(); pen.textAlign = 'left'; pen.fillStyle = '#fbf6ea'; pen.font = '700 124px Inter, sans-serif'; pen.fillText(value, x, 236); pen.font = '600 50px Inter, sans-serif'; pen.fillStyle = '#f0c987'; pen.fillText(unit, x + w + 18, 262); if (note) { pen.textAlign = 'center'; pen.font = '600 30px Inter, sans-serif'; pen.fillStyle = 'rgba(246,240,228,.86)'; pen.fillText(note, 540, 336); } });
const ukur = (t, a, b, text, t0, t1) => draw(hump(t, t0, t1, 0.25), (u) => { const A = at2(a), Z = at2(b), k = ramp(t, t0, t0 + 0.7), E = [mix(A[0], Z[0], k), mix(A[1], Z[1], k)], L = Math.hypot(Z[0] - A[0], Z[1] - A[1]) || 1, n = [-(Z[1] - A[1]) / L * 22, (Z[0] - A[0]) / L * 22]; pen.strokeStyle = '#fff'; pen.lineWidth = 6; pen.lineCap = 'round'; pen.shadowColor = 'rgba(0,0,0,.6)'; pen.shadowBlur = 10 * u; pen.beginPath(); pen.moveTo(...A); pen.lineTo(...E); for (const p of [A, E]) { pen.moveTo(p[0] - n[0], p[1] - n[1]); pen.lineTo(p[0] + n[0], p[1] + n[1]); } pen.stroke(); pen.shadowColor = 'transparent'; pill((A[0] + Z[0]) / 2, (A[1] + Z[1]) / 2 - 66, text, { font: 44 }); });
const buihR = random(12), BUIH = Array.from({ length: 70 }, () => [buihR(), buihR(), buihR(), buihR()]);
/** The drone dives through dark water: covers the jump to the joint and back. */
const selam = (t, at, half = 0.42) => { const k = clamp(1 - Math.abs(t - at) / half); if (k <= 0) return; const a = Math.min(1, k * 1.9), u = W / 1080; pen.save(); pen.scale(u, u); const g = pen.createLinearGradient(0, 0, 0, 1920); g.addColorStop(0, '#1d6a74'); g.addColorStop(1, '#0a2f3a'); pen.globalAlpha = a; pen.fillStyle = g; pen.fillRect(0, 0, 1080, 1920); for (const [x, y, s, w] of BUIH) { const Y = ((y - (t - at) * (0.8 + w)) % 1 + 1) % 1; pen.globalAlpha = a * 0.5 * (0.3 + 0.7 * s); pen.strokeStyle = '#d8f0ee'; pen.lineWidth = 2.5; pen.beginPath(); pen.arc(x * 1080, Y * 1920, 4 + 20 * s * s, 0, 7); pen.stroke(); } pen.restore(); };
function overlay(t) {
  selam(t, X1); selam(t, X2, 0.56); selam(t, XS, 0.46);
  blink(t, B1 - 0.14, 0.3, 0.8); blink(t, B2 - 0.14, 0.3, 0.7);
  label(t, [12, -26, 0], 'Parit', T.trench + 0.25, T.tun - 0.3, [110, -300]);
  ukur(t, [D0 + 21, DOK.y + LY + 1, DZ - LZ / 2], [D0 + 21, DOK.y + LY + 1, DZ + LZ / 2], '217 meter', T.m217 - 0.1, T.heavy - 0.05); label(t, [-34, 2.6, -470], 'Dua padang bola', T.long + 0.35, T.heavy, [60, 330]);
  big(t, Math.round(73500 * ramp(t, T.t73 - 0.05, T.tan)).toLocaleString('en-US'), 'tan', T.t73 - 0.1, T.then + 0.1, 'satu ketul biasa');
  label(t, [D0 + 1, DOK.y + 5, DZ + LZ / 2], 'Dinding penutup', T.shut + 0.1, T.float - 0.1, [140, 400]);
  label(t, [-14.2, A.position.y + 5, F], 'Kosong di dalam', T.empty - 0.15, T.like + 0.35, [60, 420]); label(t, [0.8, A.position.y + 4, F], 'Tangki air', T.fill + 0.1, T.slow + 0.1, [90, 420]);
  label(t, [XC, DUDUK + 5, ZJ], 'Air laut', T.join + 0.1, T.crazy, [-150, -330]); label(t, [XC, DUDUK + 8.4, ZJ - 0.3], 'Getah tebal', T.rubber, T.w2 + 0.1, [150, -300]); label(t, [XC, DUDUK + 5, ZJ], 'Dipam keluar', T.pump - 0.05, T.at + 0.05, [-150, -330]);
  for (const y of [2.6, 6.2]) arrow(t, [XC, DUDUK + y, ZJ + 6.6], [XC, DUDUK + y, ZJ + 3.0], T.itself - 0.1, T.closed + 0.1, '#e8791a'); label(t, [XC, DUDUK + 8.4, ZJ], 'Tertutup rapat', T.push + 0.45, X2 - 0.15, [150, -300]);
  big(t, `${Math.round(clamp(lin(t, [[T.n89 + 0.05, 0], [T.times + 0.1, 89]]), 0, 89))}`, 'ketul', T.n89 - 0.05, T.done - 0.05, 'disambung satu demi satu'); big(t, `${Math.round(18 * ramp(t, T.n18 - 0.1, T.km + 0.2))}`, 'kilometer', T.n18 - 0.15, T.so - 0.1, 'panjang terowong');
  label(t, [30, 3, -420], 'Denmark', T.den - 0.1, T.so + 0.05, [170, 100]); label(t, [30, 3, FAR + 20], 'Jerman', T.ger - 0.1, T.so + 0.05, [170, -260]);
}
film3d({ duration: END, update, overlay, sfx: [
  { type: 'enjin', from: 0, to: B1, gain: 0.8 }, { type: 'hon', at: 0.9, gain: 0.5 }, { type: 'desir', at: B1 - 0.1, gain: 1 }, { type: 'air', from: 1, to: T.tun, gain: 0.6 }, { type: 'derit', from: B1, to: B2, gain: 0.6 }, { type: 'desir', at: B2 - 0.1, gain: 0.8 }, { type: 'hentak', at: T.dig + 0.1, gain: 0.8 }, { type: 'gemuruh', at: T.trench, gain: 0.9 }, { type: 'percik', at: T.not + 0.2, gain: 0.8 }, { type: 'gemuruh', at: T.not + 0.8, gain: 0.7 }, { type: 'desir', at: T.tun - 0.2, gain: 1 },
  { type: 'angin', from: T.tun, to: T.then, gain: 0.7 }, { type: 'enjin', from: T.made, to: T.heavy, gain: 0.4 }, { type: 'ting', at: T.m217 + 0.6, gain: 0.7 }, { type: 'pop', at: T.long + 0.35, gain: 0.7 }, { type: 'hentak', at: T.tan, gain: 1 }, { type: 'derit', from: T.both - 0.1, to: T.shut + 0.2, gain: 0.8 }, { type: 'hentak', at: T.shut + 0.25, gain: 1.1 }, { type: 'air', from: T.tight - 0.2, to: T.because, gain: 1.1 }, { type: 'percik', at: T.tight, gain: 0.7 }, { type: 'ting', at: T.float + 0.1, gain: 0.8 }, { type: 'desir', at: T.because - 0.2, gain: 0.9 },
  { type: 'hon', at: T.like + 0.3, gain: 0.8 }, { type: 'enjin', from: T.tug - 0.2, to: T.water, gain: 0.9 }, { type: 'air', from: T.because, to: X1, gain: 0.7 }, { type: 'percik', at: T.fill, gain: 0.8 }, { type: 'derit', from: T.slow, to: T.down + 0.4, gain: 0.6 }, { type: 'gemuruh', at: T.down + 0.3, gain: 1 }, { type: 'percik', at: X1 - 0.25, gain: 1 }, { type: 'hentak', at: T.join, gain: 0.7 }, { type: 'pop', at: T.leak - 0.15, gain: 1 }, { type: 'pop', at: T.rubber, gain: 0.7 },
  { type: 'air', from: T.pump, to: T.at + 0.2, gain: 1.2 }, { type: 'gemuruh', at: T.itself, gain: 1.1 }, { type: 'hentak', at: T.push + 0.38, gain: 1.4 }, { type: 'ting', at: T.closed, gain: 1 }, { type: 'percik', at: X2 - 0.2, gain: 0.9 }, { type: 'gemuruh', at: T.bury - 0.1, gain: 1.2 }, { type: 'percik', at: T.stone, gain: 0.8 }, { type: 'gemuruh', at: T.stone + 0.3, gain: 0.9 }, { type: 'derit', from: T.open, to: T.wall + 0.2, gain: 0.7 }, { type: 'desir', at: T.again + 0.1, gain: 1 }, { type: 'ting', at: T.n89 + 0.1, gain: 0.6 }, { type: 'ting', at: T.times, gain: 0.9 }, { type: 'angin', from: T.again + 0.3, to: T.above, gain: 0.8 }, { type: 'pop', at: T.den, gain: 0.7 }, { type: 'pop', at: T.ger, gain: 0.7 }, { type: 'desir', at: T.so + 0.1, gain: 1 }, { type: 'enjin', from: T.above, to: END, gain: 0.8 },
] });
