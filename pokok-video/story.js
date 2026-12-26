// "RM430 ribu untuk sebatang pokok"  How Menara KL was moved to save one jelutong tree, told in one drone take.
// The tree stands at the origin; the tower at (TX, TZ). See dunia.js (hill, city, soil), pokok.js (tree), menara.js (tower, its plan, plaza), tapak.js (site).
import { THREE, voice, box3, drone, film3d, followShadows, clamp, mix, ramp, camera, pen, W, H, label, flash, sunAt, dust, blink, cross, scene, sky, mood, random, hazeU } from 'dron';
import { buka, gali, muka, tanahU, kotaU, bandarU, kembar, bumi, tex, ranting, CUT, LUB, TX, TZ, BASE } from './dunia.js';
import { rangka, daun, kulit, kulitU, Dahan } from './pokok.js';
import { menara, naikkan, tinggiU, hantu, hantuU, cincin, cincinM, kini, TINGGI } from './menara.js';
import { akar, akarU, tiang, pasang, cerucuk, jengkaut, jentera, bancuh, pam, tetulang, konkrit, basahU, curah, lampu, tanahRuntuh, longgok } from './tapak.js';
followShadows();

// 1. BEATS
const say = await voice(), END = 50;
const T = { save: say('selamatkan'), this: say('pokok', 2), foot: say('kaki'), kl: say('menara'), age: say('umur'), hundred: say('seratus'), notyet: say('menara', 2), had: say('ada', 2), y91: say('tahun', 2), plan: say('menara', 3), n421: say('satu'), up: say('naik'), hill: say('bukit'), but: say('masalahnya'), block: say('pokok', 3), easy: say('senang'), fell: say('tebang'), done: say('habis'), no: say('tapi'), nofell: say('tebang', 2), shift: say('alihkan'), shifted: say('menara', 4),
  more: say('belum', 2), base: say('asas'), dig: say('tanah'), deep: say('dalam'), slide: say('runtuh'), root: say('akar'), snap: say('putus'), tree4: say('pokok', 4), fall: say('tumbang'), so: say('jadi'), plant: say('tanam'), row: say('tiang'), wall: say('dinding'), here: say('sebelah'), dig2: say('korek', 2), there: say('sebelah', 2), safe: say('akar', 2), then: say('lepas'), pour: say('tuang'), h31: say('tiga'), nonstop: say('berhenti'), ready: say('siap'), stand: say('pokok', 5), upright: say('berdiri'), end: say('jadi', 3), rm: say('empat', 2), one: say('sebatang', 2), worth: say('berbaloi'), waste: say('membazir') };
const hump = (t, a, b, e = 0.3) => ramp(t, a, a + e) * (1 - ramp(t, b - e, b)), BACK = T.so - 0.12;   // BACK: the accident is rewound

// 2. THE TREE, ITS NEIGHBOURS, THE UNDERGROWTH
const hero = new THREE.Group(), badan = new THREE.Group(), PIV = new THREE.Vector3(-1.3, -0.5, 0); hero.position.copy(PIV); scene.add(hero);
const KU = kulitU(), J = rangka({ seed: 4 }), kayu = new THREE.Mesh(J.wood.build(true), kulit(tex.kulit, KU)), rimbun = daun(ranting, [{ cards: J.cards, m: new THREE.Matrix4(), mid: J.mid }]);
kayu.castShadow = kayu.receiveShadow = true; kayu.userData.skip = true; badan.add(kayu, rimbun); badan.position.copy(PIV).negate(); hero.add(badan); akar.tetap.position.copy(PIV).negate(); hero.add(akar.tetap);
const hutanDekat = (spots, seed) => { const r = random(seed), G = new THREE.Group(), wood = new Dahan(), lists = [], kinds = [0, 1, 2].map((k) => rangka({ seed: 30 + k, tall: 33, bole: 0.42, spread: 8.5, limbs: 10, girth: 0.62, per: 5, twigs: 4, card: 3.1 })); spots.forEach(([x, z, s = 1], i) => { const k = kinds[i % 3], m = new THREE.Matrix4().compose(new THREE.Vector3(x, bumi(x, z) - 0.3, z), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), r() * 6.28), new THREE.Vector3(s, s * (0.9 + 0.25 * r()), s)); wood.join(k.wood, m); lists.push({ cards: k.cards, m, mid: k.mid, tone: 0.72 + 0.35 * r() }); });
  const o = new THREE.Mesh(wood.build(), kulit(tex.kulit, kulitU(), { gain: 0.8 })); o.castShadow = o.receiveShadow = true; o.userData.skip = true; o.raycast = () => {}; G.add(o, daun(ranting, lists)); scene.add(G); return G; };
hutanDekat([[15, -17], [25, -5, 0.85], [33, -22, 1.05], [19, -34], [4, -31, 0.9], [-1, -46, 1.1], [44, -8, 0.95], [-65, -34], [-69, -10, 0.9], [-20, -56], [-44, -58, 1.1], [52, -30], [38, -44], [16, -56, 1.1], [60, -8]], 3);
const tapakHutan = hutanDekat([[-16, -14, 0.9], [-31, -24], [-43, -9, 0.95], [-27, 6, 0.8], [-13, -27, 0.95], [-50, 12, 0.85], [-41, -33], [-55, -20]], 5);
const semak = (n, seed, ok) => { const r = random(seed), cards = []; for (let i = 0; i < n; i++) { const a = r() * 6.283, d = 3.6 + 84 * r() ** 0.8, x = Math.cos(a) * d - 8 * ramp(d, 10, 40), z = Math.sin(a) * d; if (!ok(x, z)) continue; const y = bumi(x, z), s = 0.7 + 1.3 * r() * r() + 0.4 * ramp(d, 20, 50) - 0.75 * ramp(d, 58, 70); for (let k = 0; k < 6; k++) { const b = k / 6 * 6.283 + r(), e = 0.35 + 0.5 * r(); cards.push([x + Math.cos(b) * 0.25 * s, y - 0.05, z + Math.sin(b) * 0.25 * s, Math.cos(b) * e, 1, Math.sin(b) * e, s * (0.7 + 0.5 * r()), 0.5 + 0.45 * r()]); } } for (const c of cards) { const l = Math.hypot(c[3], c[4], c[5]); c[3] /= l; c[4] /= l; c[5] /= l; } const m = daun(ranting, [{ cards, m: new THREE.Matrix4(), mid: new THREE.Vector3(0, -400, 0) }], { ikutTanah: true }); scene.add(m); return m; };
const inPlaza = (x, z) => Math.hypot(x - TX, z - TZ) < 35.5 || (x > -30 && x < 1.5 && z > 8 && z < 21.5) || Math.hypot(x, z) < 7.2, inSite = (x, z) => x > LUB.x0 - 9 && x < LUB.x1 + 3.6 && z > LUB.z0 - 18 && z < LUB.z1 + 24;
const semakTetap = semak(3600, 8, (x, z) => !inPlaza(x, z) && !inSite(x, z)), semakTapak = semak(1500, 9, inSite), semakKaki = semak(900, 10, (x, z) => !inSite(x, z) && inPlaza(x, z));
const daunan = [rimbun, semakTetap, semakTapak, semakKaki, ...scene.children.flatMap((g) => g.children?.filter((o) => o.userData.u) ?? [])].filter(Boolean);

// 3. MACHINES
const J1 = jengkaut(), J2 = jengkaut(), lori = Array.from({ length: 14 }, (_, i) => bancuh(i));
const debu = dust([...[0, 0.12, 0.28, 0.5].flatMap((d) => [-20, -10, -3, 1].map((z) => ({ t: T.slide + d, x: LUB.x1 - 1 + d * -6, y: -11, z, n: 7, spread: 6, rise: 8, life: 1.9 }))), ...[0, 0.4, 0.8].map((d) => ({ t: T.dig + 0.15 + d, x: -28 - 8 * d, y: -4 - 9 * d, z: -8, n: 8, spread: 8, rise: 3, life: 1.3 })), ...[0, 0.35, 0.7].map((d) => ({ t: T.dig2 + 0.05 + d, x: -28 - 6 * d, y: -4 - 11 * d, z: -8, n: 8, spread: 8, rise: 3, life: 1.3 }))], { hex: '#b98f6c', dot: 4.2, opacity: 0.3 });
const dalamAt = (t) => (t < BACK ? LUB.deep * ramp(t, T.dig - 0.05, T.deep + 0.4) : t < T.nonstop ? LUB.deep * (0.52 * ramp(t, T.wall - 0.42, T.here - 0.1) + 0.48 * ramp(t, T.here + 0.1, T.there + 0.1)) : LUB.deep * (1 - ramp(t, T.nonstop + 0.35, T.ready - 0.25)));
const bukaAt = (t) => (t < 33 ? mix(76, CUT, 1 - (1 - clamp((t - T.more - 0.02) / 1.0)) ** 2.4) : mix(CUT, 900, clamp((t - T.nonstop - 0.32) / 0.7) ** 2.6));
const sandar = (t) => (t > BACK || t < T.slide ? 0 : 0.15 * ramp(t, T.slide + 0.15, T.tree4 - 0.05) + 1.12 * clamp((t - T.tree4 + 0.15) / 0.98) ** 2.1);
const jam = (t) => 31 * clamp((t - T.h31 + 0.15) / (T.nonstop + 0.35 - T.h31 + 0.15)), malam = (t) => { const h = 8 + jam(t); return ramp(h, 17.5, 20.5) * (1 - ramp(h, 28.5, 31)); };

// 4. CAMERA
const B = box3, C = CUT, HOOK = { see: B(-8, 8, 0, 59, -6, 6), turn: 48, tilt: -14, fill: 1, lens: 0.25, fov: 58 };
drone([
  { t: 0, ...HOOK },
  { t: T.this + 0.1, see: B(-8, 8, 0, 56, -6, 6), turn: 40, tilt: -9, fill: 1, lens: 0.25, fov: 50 },
  { t: T.foot + 0.15, see: B(TX - 14, 12, 0, 150, -12, 6), turn: 35, tilt: -2, fill: 1, lens: 0.1, fov: 40 },
  { t: T.kl + 0.6, see: B(TX - 18, 14, 0, 424, -20, 8), turn: 30, tilt: 3, fill: 1, lens: 0, fov: 32 },
  { t: T.age + 0.2, see: B(TX - 18, 14, 0, 424, -20, 8), turn: 27, tilt: 3, fill: 1, lens: 0, fov: 32 },
  { t: T.age + 0.7, see: B(TX - 14, 14, 0, 140, -14, 8), turn: 24, tilt: 4, fill: 1, lens: 0.1, fov: 31 },
  { t: T.hundred + 0.1, see: B(-14, 14, 0, 50, -10, 10), turn: 20, tilt: 6, fill: 1, lens: 0.3 },
  { t: T.notyet - 0.05, see: B(-1.4, 1.4, 0, 2.1, -1, 1), turn: 12, tilt: 14, fill: 1, min: 6, lens: 0.8 },
  { t: T.had - 0.15, see: B(-1.8, 1.8, 0, 2.8, -1, 1), turn: 8, tilt: 13, fill: 1, min: 6, lens: 0.8 },
  { t: T.y91, see: B(-16, 16, 0, 56, -12, 12), turn: 16, tilt: 7, fill: 1, lens: 0.3 },
  { t: T.plan, see: B(-22, 20, 0, 62, -16, 12), turn: 22, tilt: 8, fill: 1, lens: 0.2 },
  { t: T.n421 + 0.5, see: B(-22, 20, 0, 170, -16, 14), turn: 25, tilt: 7, fill: 1, lens: 0.1 },
  { t: T.up - 0.3, see: B(-26, 24, -6, 424, -20, 20), turn: 27, tilt: 6, fill: 1, lens: 0 },
  { t: T.but - 0.1, see: B(-34, 30, -4, 66, -24, 20), turn: 16, tilt: 15, fill: 1, lens: 0.2 },
  { t: T.block + 0.5, see: B(-20, 18, 0, 54, -18, 18), turn: 8, tilt: 17, fill: 1, lens: 0.3 },
  { t: T.easy + 0.1, see: B(-13, 13, 0, 40, -10, 10), turn: 14, tilt: 12, fill: 1, lens: 0.4 },
  { t: T.fell + 0.15, see: B(-4.2, 4.2, 0, 7.6, -2, 2), turn: 24, tilt: 9, fill: 1, lens: 0.8 },
  { t: T.no + 0.1, see: B(-4.6, 4.6, 0, 8.4, -2, 2), turn: 18, tilt: 9, fill: 1, lens: 0.8 },
  { t: T.shift - 0.1, see: B(-30, 18, 0, 56, -18, 18), turn: 8, tilt: 18, fill: 1, lens: 0.2 },
  { t: T.shifted + 0.35, see: B(TX - 18, 14, 0, 56, -24, 12), turn: 3, tilt: 21, fill: 1, lens: 0.2 },
  { t: T.base - 0.1, see: B(-54, 14, -13, 26, -10, C), turn: -10, tilt: 19, fill: 1, lens: 0.2 },
  { t: T.deep + 0.2, see: B(-50, 13, -17, 24, -10, C), turn: -17, tilt: 17, fill: 1, lens: 0.2 },
  { t: T.root - 0.05, see: B(-19, 8, -16, 12, -4, C), turn: -15, tilt: 11, fill: 1, lens: 0.4 },
  { t: T.tree4, see: B(-26, 12, -16, 38, -6, C), turn: -12, tilt: 9, fill: 1, lens: 0.2 },
  { t: BACK, see: B(-48, 14, -16, 48, -6, C), turn: -10, tilt: 9, fill: 1, lens: 0.2 },
  { t: T.plant + 0.1, see: B(-24, 8, -10, 32, -26, C), turn: -26, tilt: 14, fill: 1, lens: 0.3 },
  { t: T.wall, see: B(-24, 9, -20, 8, -20, C), turn: -34, tilt: 15, fill: 1, lens: 0.3 },
  { t: T.dig2 + 0.3, see: B(-36, 11, -17, 14, -14, C), turn: -26, tilt: 14, fill: 1, lens: 0.3 },
  { t: T.safe + 0.2, see: B(-11, 13, -11, 9, 0, C), turn: -9, tilt: 7, fill: 1, lens: 0.5 },
  { t: T.pour + 0.1, see: B(-54, 6, -16, 18, -26, C), turn: -16, tilt: 22, fill: 1, lens: 0.2 },
  { t: T.nonstop, see: B(-54, 8, -15, 22, -26, C), turn: 2, tilt: 25, fill: 1, lens: 0.2 },
  { t: T.ready + 0.2, see: B(TX - 20, 14, 0, 424, -20, 8), turn: 18, tilt: 4, fill: 1, lens: 0, fov: 32 },
  { t: T.stand + 0.05, see: B(TX - 14, 13, 0, 140, -12, 8), turn: 23, tilt: 2, fill: 1, lens: 0.1, fov: 35 },
  { t: T.upright - 0.02, see: B(-13, 13, 0, 56, -9, 9), turn: 28, tilt: 1, fill: 1, lens: 0.25, fov: 38 },
  { t: T.one, see: B(-9, 9, 0, 58, -7, 7), turn: 40, tilt: -8, fill: 1, lens: 0.25, fov: 50 },
  { t: END, ...HOOK },
]);

// 5. EVERY FRAME
const GAIN = sky.material.uniforms.gain.value, EXPO = mood.exposure, M4 = [], red = new THREE.Vector4(1, 0.13, 0.07, 0);
function update(t) {
  const now = t < T.y91 ? 1 - ramp(t, T.age + 0.25, T.hundred + 0.1) : ramp(t, T.ready - 0.3, T.upright), tua = t < T.y91 - 0.3 ? 1 - ramp(t, T.age + 0.3, T.hundred + 0.55) : t < T.ready ? 0.5 * ramp(t, T.y91 + 0.1, T.plan + 0.1) : 0.5 + 0.5 * ramp(t, T.upright, T.one);
  buka(t > T.more && t < T.ready + 0.3 ? bukaAt(t) : 900); const dep = dalamAt(t), bad = t < BACK ? ramp(t, T.slide - 0.05, T.slide + 0.55) : 0; gali(t > T.more && t < T.ready ? dep : 0, bad);
  const site = t < 20 ? ramp(t, T.plan - 0.3, T.plan + 0.5) : 1 - ramp(t, T.ready + 0.1, T.upright); tanahU.kini.value = now; tanahU.tapak.value = site;
  bandarU.umur.value = tua; kotaU.value = ramp(tua, 0.0, 0.2); kembar.visible = tua > 0.72; kembar.scale.y = Math.max(0.001, ramp(tua, 0.72, 0.98)); kini.visible = now > 0.02; kini.scale.y = Math.max(0.001, now);
  const tall = t < 20 ? TINGGI * (1 - ramp(t, T.age + 0.2, T.hundred + 0.5)) : TINGGI * ramp(t, T.nonstop + 0.45, T.ready + 0.22); naikkan(tall);
  // the tree: seedling, grown, red, leaning
  const g = t < T.notyet + 0.3 ? 1 - ramp(t, T.age + 0.45, T.notyet - 0.15) : ramp(t, T.had - 0.1, T.y91 - 0.05), s = mix(0.032, 1, g ** 1.5); badan.scale.set(s ** 0.93, s, s ** 0.93); badan.position.set(-PIV.x, -PIV.y, 0); hero.rotation.z = sandar(t); hero.position.y = PIV.y - 2.2 * ramp(sandar(t), 0.2, 1.2); akar.tetap.visible = muka.visible;
  const hot = hump(t, T.block - 0.05, T.easy - 0.05, 0.2), hot2 = hump(t, T.fall - 0.05, BACK, 0.12) * 0.7, k = Math.max(hot, hot2), org = hump(t, T.stand + 0.1, T.end + 0.1, 0.25) * 0; rimbun.userData.u.hotLeaf.value.set(1, k > org ? 0.13 : 0.5, k > org ? 0.07 : 0.1, Math.max(k * 0.9, org * 0.8)); KU.panas.value.set(1, k > org ? 0.13 : 0.5, k > org ? 0.07 : 0.1, Math.max(k, org) * 0.85);
  const cut = hump(t, T.fell - 0.12, T.nofell + 0.1, 0.16); KU.potong.value = cut > 0 ? 3.1 / s : -99; KU.potongHex.value.set('#ff2a1c').multiplyScalar(cut);
  tapakHutan.visible = semakTapak.visible = site < 0.98 && now < 0.05 && t < 20; tapakHutan.scale.y = Math.max(0.01, (1 - site) * (1 - now)); semakTapak.scale.y = tapakHutan.scale.y; semakKaki.visible = now < 0.05; for (const o of daunan) o.userData.u.masa.value = t;
  // the plan of the tower
  const gx = mix(-2, TX, ramp(t, T.shift - 0.12, T.shifted + 0.3)), gz = mix(-2, TZ, ramp(t, T.shift - 0.12, T.shifted + 0.3)), hk = hump(t, T.plan - 0.2, T.more + 0.4, 0.3); hantu.visible = cincin.visible = hk > 0; hantu.position.set(gx, 0, gz); cincin.position.set(gx, 0.24, gz); hantuU.kuat.value = 0.75 * hk * (1 - 0.72 * hump(t, T.fell - 0.6, T.shift, 0.4)); hantuU.atas.value = 424 * ramp(t, T.plan, T.up - 0.3);
  const oren = ramp(t, T.shifted + 0.05, T.shifted + 0.25); cincinM.opacity = 0.95 * hk; cincinM.color.set('#cfe6f7').lerp(new THREE.Color('#ff2a1c'), hot).lerp(new THREE.Color('#ff8c1a'), oren).multiplyScalar(1 + 1.2 * Math.max(hot, oren)); hantuU.nada.value.set('#b5d8f2').lerp(new THREE.Color('#ff9a3c'), oren * 0.7);
  // the accident
  const s0 = t < BACK ? t - T.slide : -1; tanahRuntuh.set(s0 > 0 ? s0 : -1); longgok.set(s0 > 0 ? ramp(s0, 0.15, 0.8) : 0); akar.putus(t < BACK ? Math.max(0, t - T.snap + 0.08) : 0); akar.luar.visible = muka.visible; akarU.hotAkar.value.set(1, t < BACK ? 0.13 : 0.5, t < BACK ? 0.07 : 0.1, t < BACK ? hump(t, T.root - 0.05, T.tree4, 0.15) * 0.8 : hump(t, T.safe - 0.1, T.then + 0.25, 0.2) * 0.75);
  // piles, machines
  const n = (tiang.n + 2.4) * ramp(t, T.plant - 0.4, T.wall - 0.55); pasang(t > BACK ? (t > T.wall - 0.55 ? 99 : n) : 0, t < T.ready); flash(cerucuk, t, [[T.wall - 0.15, '#ff8c1a', 0.6]]);
  const e1 = hump(t, T.base - 0.4, BACK + 0.02, 0.02) + hump(t, T.wall - 0.25, T.then + 0.4, 0.3), dig = (o, x, z, a, p) => { o.visible = e1 > 0.03; o.scale.setScalar(Math.max(0.02, Math.min(1, e1))); o.position.set(x, -dep + 0.15, z); o.rotation.y = a; const c = (t * 0.55 + p) % 1, d = Math.sin(c * 6.283); o.set(0.9 * Math.sin(c * 6.283 + 1.2), 0.18 + 0.28 * d, 0.55 - 0.55 * Math.cos(c * 6.283), 0.4 + 0.9 * Math.max(0, Math.sin(c * 6.283 + 2))); }; dig(J1, -22, -7, 0.9, 0); dig(J2, -38, -14, -0.4, 0.45); if (bad > 0) J1.position.x -= 3 * bad;
  const rg = hump(t, BACK + 0.05, T.wall - 0.2, 0.26); jentera.visible = rg > 0.02; jentera.scale.setScalar(Math.max(0.02, rg)); jentera.position.set(LUB.x1 - 0.35 - 5.35, 0, mix(tiang.zAt(0), tiang.zAt(tiang.n - 1), clamp((n - 1.1) / (tiang.n - 1)))); jentera.tukul.position.y = 9.5 + 3 * Math.abs(Math.sin(t * 9));
  // concrete day and night
  const wk = hump(t, T.then - 0.1, T.nonstop + 0.7, 0.3), pk = ramp(t, T.pour, T.nonstop + 0.35); for (const o of pam) { o.visible = wk > 0.02; o.scale.y = Math.max(0.02, wk); } tetulang.visible = t > T.there + 0.5 && t < T.nonstop + 0.5; tetulang.scale.y = Math.max(0.01, ramp(t, T.there + 0.5, T.then + 0.2)); konkrit.set(t < T.ready ? pk : 0); basahU.masaK.value = t; for (const o of curah) { o.visible = pk > 0 && pk < 1; const y = mix(-14.8, -3.4, pk); o.position.y = -3.4; o.scale.y = Math.max(0.01, -3.4 - y); }
  lori.forEach((o, i) => { const lane = i % 2, u = ((i * 0.5 / 7 + t * 0.13) % 1 + 1) % 1; o.visible = wk > 0.02; o.scale.setScalar(Math.max(0.02, wk)); o.position.set(mix(-104, 44, lane ? u : 1 - u), 0, lane ? -45.5 : -40); o.position.y = bumi(o.position.x, o.position.z); o.rotation.y = lane ? Math.PI / 2 : -Math.PI / 2; o.drum.rotation.z = t * 3; });
  const night = malam(t); lampu.o.visible = wk > 0.02; lampu.o.scale.y = Math.max(0.02, wk); lampu.set(night * wk); bandarU.malam.value = night; tinggiU.malamT.value = 0; debu.set(t);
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

function overlay(t) {
  { const v = 430 * ramp(t, 0.05, T.save - 0.95); const money = `RM${Math.round(v < 1 ? 430 : v)},000`; big(t, money, '', -0.5, T.this - 0.1); }
  label(t, [0.4, 20, 1], 'Pokok jelutong', T.this, T.age - 0.1, [150, -40]);
  big(t, '421', 'meter', T.kl + 0.1, T.age + 0.2, 'Menara KL');
  { const y = Math.round(mix(2026, 1900, ramp(t, T.age + 0.2, T.notyet - 0.15))); tahun(t, y < 1905 ? 'Lebih 100 tahun lalu' : `${y}`, T.age + 0.2, T.had - 0.1); const y2 = Math.round(mix(1900, 1991, ramp(t, T.had - 0.1, T.y91 + 0.5))); tahun(t, `${y2}`, T.had - 0.1, T.plan - 0.1); }
  big(t, `${Math.round(Math.min(421, hantuU.atas.value))}`, 'meter', T.n421 - 0.15, T.hill + 0.45, 'pelan Menara KL');
  draw(hump(t, T.plan + 0.2, T.hill + 0.45, 0.25), () => pill(540, 1210, 'Kedudukan asal: gambaran, tak ikut skala', { font: 26, back: 'rgba(18,22,28,.55)' }));
  tag(t, 'Pokok dalam tapak menara', T.block, T.easy - 0.1);
  cross(t, [0, 3.1, 1.2], 150, T.nofell - 0.2, T.shift - 0.15); tag(t, 'Tapak baru', T.shifted + 0.05, T.more + 0.15);
  tag(t, 'Kalau tak dijaga', T.slide - 0.2, BACK + 0.02); label(t, [-4.6, -1.6, CUT + 0.3], 'Akar', T.root - 0.1, T.tree4 - 0.1, [120, 230]); blink(t, BACK - 0.18, 0.36, 0.75);
  label(t, [LUB.x1 - 0.4, -6, CUT], 'Dinding tiang', T.wall - 0.1, T.here + 0.35, [120, 150]); label(t, [LUB.x1 - 7, -11, CUT - 3], 'Kawasan korek', T.dig2 - 0.15, T.there + 0.05, [-90, 210]); label(t, [4.6, -2.6, CUT + 0.2], 'Akar selamat', T.safe - 0.1, T.then + 0.3, [60, 210]);
  if (t > T.pour) big(t, `${Math.round(jam(t))}`, 'jam', T.h31 - 0.3, T.nonstop + 0.55, 'tuang konkrit tanpa henti');
  label(t, [0.4, 20, 1], 'Pokok jelutong', T.stand + 0.15, T.end + 0.1, [150, -40]);
  big(t, 'RM430,000', '', T.rm - 0.1, END + 1, 'kos tambahan');
}
const tahun = (t, text, t0, t1) => draw(hump(t, t0, t1, 0.15), () => pill(540, 206, text, { font: 54 }));
const light = (t) => { const n = malam(t), c = hump(t, T.more, T.nonstop + 0.5, 1.0), h = clamp((t - T.h31 + 0.15) / 1.9), sw = hump(t, T.h31 - 0.1, T.nonstop + 0.5, 0.3); sunAt(mix(-0.62, -0.50, c) + 0.5 * sw * Math.sin(h * 12.6), mix(0.56, 0.60, c), mix(0.56, 0.72, c), mix(5.2, 0.55, n)); scene.environmentIntensity = mix(0.66, 0.10, n); sky.material.uniforms.gain.value = GAIN * mix(1, 0.028, n); hazeU.hazeRange.value = mix(7200, 90000, n); mood.exposure = EXPO; };
film3d({ duration: END, update, overlay, light, sfx: [
  { type: 'angin', from: 0, to: T.age, gain: 0.6 }, { type: 'ting', at: T.save - 0.95, gain: 0.8 }, { type: 'desir', at: T.foot - 0.1, gain: 0.9 }, { type: 'desir', at: T.age + 0.3, gain: 0.9 }, { type: 'gemuruh', at: T.age + 0.4, gain: 0.7 }, { type: 'pop', at: T.notyet - 0.1, gain: 0.7 }, { type: 'angin', from: T.hundred, to: T.plan, gain: 0.7 }, { type: 'desir', at: T.had - 0.1, gain: 0.8 }, { type: 'derit', from: T.had, to: T.y91, gain: 0.25 },
  { type: 'desir', at: T.plan, gain: 0.9 }, { type: 'ting', at: T.up - 0.35, gain: 0.7 }, { type: 'hentak', at: T.block, gain: 0.9 }, { type: 'rel', from: T.fell - 0.1, to: T.done + 0.5, gain: 0.5 }, { type: 'pop', at: T.nofell - 0.15, gain: 0.9 }, { type: 'desir', at: T.shift - 0.1, gain: 1 }, { type: 'ting', at: T.shifted + 0.1, gain: 0.8 },
  { type: 'desir', at: T.more + 0.1, gain: 0.9 }, { type: 'enjin', from: T.base - 0.3, to: T.slide, gain: 0.6 }, { type: 'gemuruh', at: T.dig, gain: 0.8 }, { type: 'gemuruh', at: T.slide - 0.05, gain: 1.4 }, { type: 'retak', at: T.snap - 0.05, gain: 1.1 }, { type: 'derit', from: T.root, to: BACK - 0.1, gain: 0.6 }, { type: 'retak', at: T.tree4 + 0.05, gain: 1 }, { type: 'hentak', at: T.fall + 0.35, gain: 1.1 }, { type: 'desir', at: BACK - 0.1, gain: 0.9 },
  { type: 'ketuk', from: T.plant - 0.25, to: T.wall - 0.3, gain: 0.7 }, { type: 'enjin', from: T.so, to: T.wall, gain: 0.5 }, { type: 'ting', at: T.wall, gain: 0.8 }, { type: 'enjin', from: T.here, to: T.then, gain: 0.55 }, { type: 'gemuruh', at: T.dig2, gain: 0.7 }, { type: 'ting', at: T.safe, gain: 0.7 }, { type: 'enjin', from: T.then, to: T.nonstop + 0.4, gain: 0.7 }, { type: 'air', from: T.pour, to: T.nonstop + 0.3, gain: 0.6 }, { type: 'desir', at: T.nonstop + 0.4, gain: 1 }, { type: 'gemuruh', at: T.nonstop + 0.5, gain: 0.8 }, { type: 'ting', at: T.ready + 0.45, gain: 0.9 }, { type: 'desir', at: T.stand, gain: 0.7 }, { type: 'pop', at: T.rm, gain: 0.7 }, { type: 'angin', from: T.stand, to: END, gain: 0.6 },
] });
