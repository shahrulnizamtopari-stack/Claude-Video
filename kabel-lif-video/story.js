// "Kabel lif kau putus": what really happens when the ropes of a lift break, and why it may "fall" up instead. One take through a tower at night: the cabin, six ropes, the governor, the jaws on the rails, the counterweight, and an open door with nothing behind it.
import { THREE, voice, box3 as B, drone, film3d, followShadows, clamp, mix, ramp, camera, pen, W, H, scene, gaya, cross, arrow, onScreen } from 'dron';
import './dunia.js';
import { U, lv, P, ROOF, KH, CX, HW, REL, WX, SY, GOV, YB0, letakLif, gigit, bukaLif, bukaKabin, brekMesin, percik, zarah, org, taruh, ubah, letak, fon, susun } from './menara.js';
import { bilikU } from './model.js';
followShadows(); gaya.mode = 'tebal'; gaya.mid = 1470;

// 1. BEATS
const say = await voice();
const T = { cable: say('kabel'), snap: say('putus'), now: say('sekarang'), jump: say('lompat'), lie: say('baring'), no: say('tak'), both: say('dua-dua'), roof: say('cuba'), top: say('atas'), notOne: say('kabel', 2), four: say('empat'), five: say('lima'), six: say('enam'), one: say('satu', 2), hold: say('tahan'), full: say('penuh'), okay: say('okay'), cutAll: say('semua'), fall: say('jatuh'), fast: say('laju'), wheel: say('roda'), feel: say('perasan'), pull: say('tarik'), feet: say('kaki'), iron: say('besi'), bite: say('gigit'), left: say('kiri'), right: say('kanan'), stop: say('berhenti'), so: say('habis'), kl: say('kl'), eight: say('lapan'), hurt: say('cedera'), brake: say('brek', 2), when: say('bila'), odd: say('pelik'), beside: say('sebelah'), weight: say('pemberat'), heavy: say('berat'), empty: say('kosong'), alone: say('sorang-sorang'), notDown: say('tak', 2), down: say('bawah', 2), up: say('jatuh', 3), chile: say('chile'), f31: say('tiga'), sec: say('lima', 2), hit: say('hentam'), alive: say('hidup'), new_: say('sebab'), up3: say('naik'), fear: say('takut'), notCable: say('bukan', 2), door: say('pintu'), open: say('terbuka'), phone: say('telefon'), step: say('melangkah'), sure: say('pasti'), there: say('ada', 5), END: 0 };
const END = T.END = 62.1;
const hump = (t, a, b, e = 0.25) => ramp(t, a, a + e) * (1 - ramp(t, b - e, b)), within = (t, a, b) => t >= a && t < b;
const lin = (t, K) => { let i = 0; while (i < K.length - 1 && t >= K[i + 1][0]) i++; const a = K[i], b = K[i + 1]; return b ? mix(a[1], b[1], clamp((t - a[0]) / (b[0] - a[0]))) : a[1]; };
const key = (t, K) => { let i = 0; while (i < K.length - 1 && t >= K[i + 1][0]) i++; const a = K[i], b = K[i + 1]; return b ? mix(a[1], b[1], ramp(t, a[0], b[0])) : a[1]; };

// 2. THE LIFT: height of its floor. FL = the floor of the open door, three above the cabin of the first picture, so the last shot can dive back to it
const Y0 = lv(28) + 0.75, FL = 31, VJ = 6.2, YM = YB0 / 2 - 0.2, YT = ROOF - 0.2 - KH - 0.80, Y8 = YT - 31 * P;
const sentak = (t, a, s = 0.05, f = 30) => (t < a ? 0 : s * Math.exp(-5 * (t - a)) * Math.sin((t - a) * f));
const SNAP = [T.one + 0.34, T.one + 0.06, T.snap, T.one + 0.62, T.cutAll + 0.12, T.one + 0.20], lastSnap = T.cutAll + 0.12, rem = T.stop - 0.1;
const jatuhY = (t) => { const d = t - lastSnap, ta = VJ / 9; return d <= 0 ? 0 : d < ta ? 4.5 * d * d : 4.5 * ta * ta + VJ * (d - ta); };
const YS = Y0 - jatuhY(rem - 0.45) - VJ * 0.22;
const naikY = (t) => YM + 7 * Math.max(0, t - T.up + 0.1) ** 2;
const yk = (t) => t < lastSnap ? Y0 - 0.32 * ramp(t, T.snap, T.snap + 0.10) + SNAP.reduce((s, a) => s + sentak(t, a, 0.035), 0) : t < rem - 0.45 ? Y0 - 0.32 - jatuhY(t) : t < T.so + 0.6 ? key(t, [[rem - 0.45, Y0 - 0.32 - jatuhY(rem - 0.45)], [rem, YS - 0.32]]) + sentak(t, rem, 0.04, 36)
  : t < T.up - 0.1 ? YM : t < T.chile + 0.25 ? naikY(t) : t < T.fear - 0.05 ? mix(Y8, YT, clamp((t - T.f31) / (T.hit - T.f31 + 0.1)) ** 1.25) - 0.10 * ramp(t, T.hit + 0.1, T.hit + 0.5) : Y0;
const KEDIP = [T.jump - 0.22, T.lie - 0.12, T.alone - 0.35, T.up - 0.02];      // the lamp blinks when the pose changes
const lampK = (t) => KEDIP.some((a) => Math.abs(t - a) < 0.055) ? 0.04 : within(t, T.snap, T.now + 0.9) ? (Math.sin(t * 61) * Math.sin(t * 23) > -0.1 ? 0.8 : 0.12) : within(t, lastSnap, T.so) ? (Math.sin(t * 47) * Math.sin(t * 19) > -0.35 ? 0.75 : 0.2) : within(t, T.hit, T.new_) ? (Math.sin(t * 53) * Math.sin(t * 17) > 0 ? 0.55 : 0.15) : 1;

// 3. CAMERA: R(x, y, w, z) = a piece w wide that fills the frame; K = the same, riding with the cabin
const R = (x, y, w, z = 0) => B(x - w / 2, x + w / 2, y - w * 0.84, y + w * 0.84, z, z), S = (t, see, turn, tilt, fov = 40, lens = 0) => ({ t, see, turn, tilt, fill: 1, min: 0.4, fov, lens }), K = (t, x, dy, w, turn, tilt, z = 0, fov = 40, lens = 0) => ({ ...S(t, R(x, dy, w, z), turn, tilt, fov, lens), on: true });
const A = (t) => K(t, 5.2, 1.22, 2.35, -4, 2);
const shots = [
  A(0), K(T.snap - 0.05, 5.2, 1.2, 2.2, 3, 2), K(T.now, 5.2, 1.2, 2.15, 5, 2), K(T.jump - 0.1, 5.2, 1.2, 2.1, -3, 2), K(T.lie - 0.1, 5.2, 1.05, 2.1, 2, 7), K(T.both + 0.1, 5.2, 1.1, 2.15, 6, 6),
  K(T.roof + 0.1, 5.2, 1.5, 2.3, 8, 4), K(T.top + 0.25, 5.2, KH + 0.85, 1.75, 24, 13, -0.9), K(T.notOne, 5.2, KH + 0.95, 1.55, 30, 10, -1), K(T.four, 5.2, KH + 0.95, 1.35, 26, 8, -1.1), K(T.six + 0.2, 5.2, KH + 1.05, 1.35, 16, 6, -1.1), K(T.one, 5.2, KH + 1.1, 1.5, 8, 4, -1.1), K(T.one + 0.7, 5.2, KH + 1.1, 1.7, 2, 3, -1), K(T.hold + 0.1, 5.2, 1.9, 3.3, -4, 1), K(T.full + 0.1, 5.2, 1.55, 2.8, -7, 1),
  K(T.okay - 0.05, 5.2, 1.6, 2.7, -4, 2), K(T.okay + 0.45, 5.2, KH + 1.2, 1.3, 20, 6, -1.1), K(T.cutAll, 5.2, KH + 1.2, 1.15, 14, 4, -1.1), K(T.fall - 0.05, 5.2, 1.9, 3.6, 4, 9), K(T.fall + 0.5, 5.2, 1.6, 4.4, -4, 2), K(T.fast + 0.15, 5.3, 1.6, 4.2, -8, -2), K(T.wheel - 0.58, 5.25, 1.45, 3.3, -13, -4),
  S(T.wheel - 0.1, R(5.95, ROOF + 1.75, 1.8, -0.5), 14, 4), S(T.feel, R(6.15, ROOF + 2.1, 0.95, -0.45), 6, 2), S(T.pull - 0.05, R(6.15, ROOF + 1.95, 1.05, -0.45), -4, 0), K(T.pull + 0.5, 5.25, -0.1, 2.5, 10, -5), K(T.feet + 0.1, 5.2, -0.15, 2.3, 2, -6),
  K(T.iron, 4.55, -0.25, 1.15, -12, -5, -1.0), K(T.bite, 4.36, -0.34, 0.62, -8, -3, -1.2), K(T.left + 0.1, 4.34, -0.34, 0.56, 2, -2, -1.2), K(T.right + 0.05, 6.04, -0.34, 0.60, 6, -2, -1.2), K(T.stop - 0.1, 5.3, 0.6, 3.0, 2, 1), K(T.stop + 0.5, 5.2, 1.2, 2.7, -4, 2),
  S(T.so + 0.55, B(-13, 13, 20, 118, 0, 0), -22, -5, 56), S(T.hurt + 0.2, B(-12, 13, 26, 116, 0, 0), -14, -3, 56), S(T.brake, R(5.755, SY + 0.02, 1.55, -0.7), 12, 3), S(T.brake + 0.5, R(5.755, SY + 0.02, 1.4, -0.7), 5, 2), S(T.when + 0.3, R(5.755, SY + 0.02, 1.6, -0.7), -4, 2), S(T.odd, R(5.755, SY + 0.02, 1.75, -0.7), -9, 2),
  S(T.beside + 0.2, R(5.45, YM + 1.2, 3.5), -12, 2), S(T.weight, R(5.75, YM + 1.25, 2.7), -18, 2), S(T.heavy, R(5.6, YM + 1.25, 3.0), -8, 2), S(T.empty + 0.2, R(5.4, YM + 1.25, 3.1), 2, 2), K(T.alone, 5.2, 1.2, 2.3, 4, 2), K(T.notDown, 5.3, 0.35, 2.9, -2, 1), K(T.up - 0.1, 5.4, 0.45, 3.3, -5, 1), K(T.up + 0.6, 5.4, 0.9, 3.8, -6, -3), K(T.chile - 0.2, 5.3, 1.0, 4.2, -2, -5),
  S(T.chile + 0.3, B(-13, 13, 14, 128, 0, 0), 16, -6, 56), S(T.f31 - 0.35, B(-13, 13, 18, 124, 0, 0), 10, -5, 56), K(T.f31 + 0.25, 5.3, 1.3, 4.3, 2, -4), K(T.sec, 5.3, 1.4, 3.9, -3, -6), K(T.hit - 0.1, 5.3, 2.0, 3.6, -7, -7), K(T.hit + 0.5, 5.3, 1.9, 3.2, -8, -4), K(T.alive, 5.2, 0.95, 2.1, 2, 5), K(T.new_ - 0.1, 5.2, 1.0, 2.2, 4, 4),
  S(T.new_ + 0.6, R(5.755, SY + 0.05, 1.75, -0.7), 10, 3), S(T.up3 + 0.2, R(5.755, SY + 0.02, 1.35, -0.7), 2, 2), S(T.fear + 0.08, R(5.755, SY + 0.02, 1.5, -0.7), -4, 2), K(T.notCable + 0.02, 5.2, KH + 1.15, 1.5, 12, 5, -1.1), K(T.door - 0.5, 5.2, KH + 1.2, 1.4, 8, 4, -1.1),
  S(T.door - 0.12, R(3.05, lv(FL) + 1.25, 3.3, -0.5), -32, 3), S(T.door + 0.6, R(3.05, lv(FL) + 1.25, 3.1, -0.5), -33, 3), S(T.open + 0.45, R(3.0, lv(FL) + 1.25, 3.0, -0.5), -32, 3), S(T.phone, R(2.75, lv(FL) + 1.3, 2.1, -0.6), -26, 2), S(T.step, R(3.3, lv(FL) + 1.15, 2.4, -0.5), -16, 3), S(T.sure, R(3.95, lv(FL) + 0.7, 2.0, -0.5), 9, 10), S(T.there - 0.1, R(4.6, lv(FL) - 0.3, 3.0, -0.6), 6, 21, 46), S(T.there + 0.45, R(4.75, lv(FL) - 1.5, 4.2, -0.6), 0, 14, 46), A(END)];
drone(shots, { frame: [0.01, 0.99], ride: (t) => ({ x: 0, y: yk(t), z: 0, turn: 0 }) });

// 4. EVERY FRAME
const langkah = (t, f = 1) => 0.5 - 0.5 * Math.cos(t * Math.PI * 2 * f);
const F = (k) => lv(k) + 0.02;
const habuk = zarah(150, new THREE.DodecahedronGeometry(0.03), new THREE.MeshStandardMaterial({ color: '#8d887f', roughness: 1 }), 11);
function update(t) {
  const y = yk(t), L = lampK(t), falling = within(t, lastSnap, rem), grip = ramp(t, T.bite - 0.15, T.bite + 0.08) * (t < T.so + 0.6 ? 1 : 0), bunga = within(t, T.bite, rem + 0.05) ? 1 : 0; U.t.value = t;
  const spin = within(t, T.wheel - 0.6, T.pull + 0.4) ? -(t - T.wheel) * 26 : null, lontar = within(t, T.wheel - 0.6, T.so) ? ramp(t, T.wheel, T.feel + 0.1) : 0;
  const rosak = within(t, T.when + 0.1, T.beside) ? (t - T.when) * (t - T.when) * 2.2 : 0;
  letakLif({ y, lamp: L, putus: t < T.so + 0.6 ? SNAP.map((a) => t - a) : t > END - 2.2 ? [] : [], yb: within(t, lastSnap, T.so + 0.6) ? 30 : undefined, lontar, gov: spin, pusing: rosak, getar: falling ? 0.006 * Math.sin(t * 71) : within(t, T.up, T.hit) ? 0.004 * Math.sin(t * 67) : 0, miring: 0.012 * ramp(t, T.snap, T.snap + 0.2) * (t < T.so ? 1 : 0) * Math.sin(t * 3.1) });
  bilikU.aci.value = key(t, [[0, 0.5], [T.phone, 0.5], [T.sure, 0.17], [T.there + 0.1, 0.17], [END - 0.25, 0.5]]); gigit(grip, 0); bukaKabin(0); brekMesin(within(t, T.when + 0.05, T.new_ + 0.9) ? 0 : 1);
  bilikU.bunga.value.set(camera.position.x < 5.2 ? REL[0] : REL[1], y - 0.3, TZs, bunga * (0.7 + 0.3 * Math.sin(t * 57) * Math.sin(t * 31)) * 0.55);
  U.merahK.value = hump(t, T.cutAll - 0.35, lastSnap + 0.05, 0.12); U.orenR.value = hump(t, T.wheel - 0.05, T.pull + 0.3); U.orenB.value = hump(t, T.pull + 0.3, rem + 0.5) * (0.75 + 0.25 * Math.sin(t * 12)); U.merahB.value = hump(t, T.brake - 0.08, T.beside) * (0.8 + 0.2 * Math.sin(t * 11)); U.orenM.value = hump(t, T.up3 - 0.25, T.door - 0.2); U.orenW.value = hump(t, T.weight - 0.1, T.notDown) * 0.8 + 0.6 * hump(t, T.up, T.chile);
  percik.set(bunga > 0, (i, r, o) => { const n = i % 4, x = REL[n >> 1] + (n % 2 ? 0.014 : -0.014), a = (t * (2.6 + 1.6 * r[0]) + r[1]) % 1, s = n % 2 ? 1 : -1; o.x = x + s * a * (0.10 + 0.34 * r[2]); o.y = y - 0.30 + a * (1.5 + 1.6 * r[3]) * (within(t, T.bite, rem - 0.3) ? 1 : 0.4) - 0.9 * a * a; o.z = TZs + 0.06 + 0.22 * a * r[4]; o.s = (1 - a) * (0.5 + 0.8 * r[2]); o.rz = -s * (0.15 + 0.5 * r[2]); o.sy = 1 + 1.4 * r[0]; });
  habuk.set(within(t, T.hit, T.hit + 1.1), (i, r, o) => { const a = t - T.hit; o.x = CX + (r[0] - 0.5) * 2.1; o.y = ROOF - 0.25 - 4.9 * a * a * (0.6 + 0.6 * r[1]); o.z = -0.1 - 1.8 * r[2]; o.s = 0.3 + 1.1 * r[3]; o.rx = a * 9 * r[4]; if (o.y < y + KH + 0.1) return false; });
  // doors: only the landing of the last scene opens
  const pk = ramp(t, T.open - 0.15, T.open + 0.55) * (t > T.door ? 1 : 0); bukaLif(FL, pk);
  // "kau" and the crowd
  const YF = y + 0.005, melayang = within(t, lastSnap + 0.1, rem) ? 0.05 + 0.02 * Math.sin(t * 9) : 0;
  const mode = t < T.jump - 0.22 || t > END - 1.2 ? 'gayut' : t < T.lie - 0.12 ? 'lompat' : t < T.top + 0.2 ? 'baring' : t < T.one + 0.9 ? 'gayut' : t < T.okay + 0.5 ? 'ramai' : t < T.so + 0.6 ? 'gayut' : t < T.alone - 0.35 ? 'kosong' : t < T.up ? 'gayut' : t < T.new_ + 0.2 ? 'himpit' : 'kosong';
  taruh('gayut', mode === 'gayut' || mode === 'ramai', 5.2, YF + melayang, mode === 'ramai' ? -0.62 : -0.95, 0.05, t < T.roof ? ramp(t, T.snap, T.snap + 0.16) : t > END - 1.2 ? 0 : mode === 'ramai' ? 0 : t < T.so ? 1 : ramp(t, T.notDown, T.notDown + 0.25));
  { const a = clamp((t - T.jump + 0.1) / 0.62), h = 4 * 0.34 * a * (1 - a); taruh('lompat', mode === 'lompat', 5.2, YF + h, -0.95, 0.1, ramp(a, 0.05, 0.4) * (1 - 0.6 * ramp(a, 0.8, 1))); }
  taruh('baring', mode === 'baring', 5.2, YF + 0.12, -1.02, 0.5, 1, true);
  taruh('himpit', mode === 'himpit', 5.2, YF, -0.95, 0.05, key(t, [[T.up, 0], [T.chile, 0.35], [T.sec, 0.5], [T.hit, 1], [T.alive - 0.3, 1], [T.alive + 0.2, 0.45]]));
  const rm = mode === 'ramai'; taruh('lif1', rm, 4.72, YF, -0.72, 0.25, 0); taruh('lif2', rm, 5.68, YF, -0.66, -0.2, 0); taruh('lif3', rm, 4.78, YF, -1.38, 0.1, 0); taruh('dara', rm, 5.62, YF, -1.42, -0.3, 0); taruh('telefon', rm, 5.20, YF, -1.30, 0.0, 0); taruh('jalan', false);
  { const on = t > T.fear, x = mix(1.75, 3.72, ramp(t, T.phone - 0.5, T.sure + 0.25)), k = t < T.sure + 0.2 ? langkah(t, 0.95) : 1, o = taruh('leka', on, x, F(FL), -0.56, Math.PI / 2, k); fon.on = on; if (on) { const h = o.titik(k, 'tangan', 'r'); ubah(fon, h.x + 0.05, h.y + 0.015, h.z + 0.01, Math.PI / 2, 1, -0.95); } }
  susun();
}
const TZs = -1.30, u = () => W / 1080;
const besar = (t, text, t0, t1, y = 330, size = 150, sub = '', x = 540, fill = '#fff') => { const k = hump(t, t0, t1, 0.16); if (k <= 0) return; const z = 1 + 0.14 * (1 - ramp(t, t0, t0 + 0.22)); pen.save(); pen.scale(u(), u()); pen.translate(x, y); pen.scale(z, z); pen.globalAlpha = k; pen.textAlign = 'center'; pen.textBaseline = 'middle'; pen.lineJoin = 'round'; pen.shadowColor = 'rgba(0,0,0,.4)'; pen.shadowBlur = 22 * u(); pen.font = `800 ${size}px Inter, sans-serif`; pen.letterSpacing = '-3px'; pen.strokeStyle = 'rgba(12,16,20,.92)'; pen.lineWidth = size * 0.13; pen.strokeText(text, 0, 0); pen.shadowColor = 'transparent'; pen.fillStyle = fill; pen.fillText(text, 0, 0); if (sub) { pen.font = '700 44px Inter, sans-serif'; pen.letterSpacing = '0px'; pen.lineWidth = 9; pen.strokeText(sub, 0, size * 0.78); pen.fillStyle = '#fff'; pen.fillText(sub, 0, size * 0.78); } pen.restore(); };
function overlay(t) {
  besar(t, 'Lompat?', T.jump - 0.1, T.lie - 0.1, 310, 150); besar(t, 'Baring?', T.lie - 0.05, T.no + 0.1, 310, 150); cross(t, [5.2, yk(t) + 0.9, -0.8], 190, T.both - 0.1, T.roof + 0.1);
  besar(t, t < T.five - 0.03 ? '4' : t < T.six - 0.03 ? '5' : '6', T.four - 0.03, T.one - 0.05, 320, 230, 'kabel'); besar(t, '1', T.one + 0.68, T.okay, 320, 230, 'kabel je');
  cross(t, [5.2, yk(t) + KH + 1.5, -1.3], 190, T.notCable + 0.02, T.door - 0.46);
  besar(t, 'KL, 2019', T.kl - 0.1, T.eight - 0.02, 320, 150); besar(t, '8 cedera', T.eight, T.brake - 0.05, 320, 160);
  arrow(t, [5.2, yk(t) + 0.3, 0], [5.2, yk(t) - 1.3, 0], T.down - 0.2, T.up - 0.15); cross(t, [5.2, yk(t) - 0.5, 0], 150, T.down + 0.15, T.up);
  besar(t, `${Math.round(31 * clamp((yk(t) - Y8) / (YT - 0.1 - Y8)))}`, T.f31 + 0.02, T.hit + 0.6, 320, 230, within(t, 0, T.sec) ? 'tingkat' : 'tingkat, 15 saat'); besar(t, 'Chile, 2014', T.chile + 0.05, T.f31 - 0.05, 320, 140);
}
const h = (type, at, gain = 1) => ({ type, at, gain }), b = (type, from, to, gain = 1) => ({ type, from, to, gain });
film3d({ duration: END, update, overlay, shutter: 0.55, sfx: [
  b('seram', 0, T.snap + 0.2, 0.7), b('enjin', 0, T.snap, 0.5), h('tang', T.snap, 2.0), h('hentak', T.snap + 0.02, 1.6), h('retak', T.now - 0.1, 0.8), b('derit', T.snap + 0.1, T.jump, 1.0), h('desir', T.jump - 0.15, 0.9), h('tok', T.jump + 0.55, 1.1), h('retak', T.lie - 0.12, 0.7), h('hentak', T.both, 1.2), h('desir', T.roof + 0.2, 1.1), b('derit', T.top, T.four, 0.8), ...[T.four, T.five, T.six].map((a) => h('dentum', a, 0.9)),
  ...SNAP.filter((a) => a > T.one && a < T.cutAll).map((a) => h('tang', a, 1.6)), b('derit', T.one + 0.7, T.cutAll, 1.2), h('hentak', T.hold, 0.9), h('desir', T.okay + 0.05, 0.9), b('seram', T.okay, T.cutAll, 0.8), h('tang', lastSnap, 2.3), h('hentak', lastSnap, 1.8), b('angin', lastSnap, T.wheel - 0.3, 1.4), b('enjin', lastSnap, T.wheel, 0.8), h('desir', T.wheel - 0.7, 1.3), b('ketuk', T.wheel - 0.1, T.pull, 0.9), h('dentum', T.pull, 1.4), h('desir', T.pull + 0.1, 1.3), b('angin', T.pull + 0.3, rem, 1.2),
  h('hentak', T.bite - 0.05, 1.4), b('gesek', T.bite - 0.1, rem, 1.5), h('hentak', rem, 2.0), h('gemuruh', rem, 1.0), b('derit', rem + 0.1, T.so, 0.8), h('desir', T.so, 1.3), b('jengkerik', T.so + 0.3, T.hurt, 0.9), h('hentak', T.eight, 1.3), h('desir', T.brake - 0.35, 1.2), h('hentak', T.brake, 1.7), h('dentum', T.when + 0.05, 1.2), b('enjin', T.when + 0.1, T.beside, 1.0), h('desir', T.beside - 0.25, 1.1), b('rel', T.beside + 0.2, T.alone, 0.5), h('hentak', T.weight, 1.2), h('dentum', T.heavy, 0.9), h('retak', T.alone - 0.35, 0.7), b('seram', T.alone, T.up, 0.9),
  h('hentak', T.up, 1.8), h('gemuruh', T.up, 1.0), b('angin', T.up, T.chile, 1.4), h('desir', T.chile - 0.05, 1.2), h('desir', T.f31 - 0.2, 1.3), b('angin', T.f31, T.hit + 0.2, 1.5), b('enjin', T.f31, T.hit, 1.2), h('hentak', T.hit, 2.4), h('gemuruh', T.hit, 1.5), h('retak', T.hit + 0.05, 1.6), b('derit', T.hit + 0.2, T.new_, 0.9), h('ting', T.alive, 0.8), h('desir', T.new_ + 0.1, 1.1), h('dentum', T.up3 - 0.2, 1.3), h('ting', T.up3, 0.8), h('desir', T.fear + 0.1, 1.1), h('tang', T.notCable + 0.15, 0.8), h('desir', T.door - 0.35, 1.2), h('hentak', T.door, 1.1),
  h('ting', T.open - 0.2, 1.3), b('rel', T.open - 0.1, T.open + 0.6, 0.6), b('ketuk', T.phone, T.step, 0.16), ...[0, 1, 2].map((i) => h('tok', T.step - 0.9 + i * 0.52, 0.6)), b('seram', T.step, END, 1.5), h('desir', T.there - 0.5, 0.9), b('angin', T.sure + 0.2, END, 1.4), h('gemuruh', T.there, 1.3), h('desir', END - 0.75, 1.2)] });
