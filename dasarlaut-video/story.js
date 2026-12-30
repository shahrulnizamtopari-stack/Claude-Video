// "Terowong bawah laut ni, tak dikorek pun."  STORYBOARD: one still per beat, at t = 1, 2, 3 ... The film's own timing comes with the voice.
import { THREE, arrow, dust, box3, drone, film3d, followShadows, clamp, mix, ramp, camera, pen, W, H, label, scene, paint, random } from 'dron';
import { sea3, dok3, lautU, buka, dasar, KTK, BED, LANTAI, DOK, FAR, batuS } from './dunia.js';
import { ketul, sambungan, lalu, ketulU, LZ, LY, XC } from './ketul.js';
import { pengorek, ponton, tunda, kargo, kapalBatu } from './kapal.js';
import { pintuDok } from './kilang.js';
followShadows();
const B = box3, DUDUK = LANTAI + 0.55, D0 = DOK.x, DZ = -521, N = 12;
drone([
  { t: 1, see: B(-21, 21, -30, 6, -2, 0), turn: 13, tilt: 5, fill: 1.08, lens: 0.15, fov: 42 },
  { t: 2, see: B(-31, 31, -28, 15, -20, 0), turn: 20, tilt: 7, fill: 1.1, lens: 0.15, fov: 42 },
  { t: 3, see: B(-32, 32, -28, 34, -12, 2), turn: 18, tilt: 8, fill: 1.1, lens: 0.15, fov: 42 },
  { t: 4, see: B(-150, 8, 0, 22, -660, -405), turn: 34, tilt: 27, fill: 1.15, lens: 0.1, fov: 42 },
  { t: 5, see: B(D0 - 23, D0 + 25, -10, 14, -440, -404), turn: 17, tilt: 17, fill: 1.15, lens: 0.2, fov: 42 },
  { t: 6, see: B(-29, 29, -18, 20, -30, 0), turn: 22, tilt: 9, fill: 1.1, lens: 0.2, fov: 42 },
  { t: 7, see: B(-44, 44, 0, 14, -190, 105), turn: 33, tilt: 21, fill: 1.15, lens: 0.1, fov: 42 },
  { t: 8, see: B(XC - 7, XC, -30, -16, -8, 8), turn: 78, tilt: 6, fill: 1.0, lens: 0.2, fov: 38 },
  { t: 9, see: B(XC - 7, XC, -30, -16, -8, 8), turn: 78, tilt: 6, fill: 1.0, lens: 0.2, fov: 38 },
  { t: 10, see: B(-32, 32, -28, 16, -40, 0), turn: 16, tilt: 8, fill: 1.1, lens: 0.15, fov: 42 },
  { t: 11, see: B(-140, 140, 0, 50, -420, 900), turn: 196, tilt: 17, fill: 1, lens: 0, fov: 46 },
  { t: 12, see: B(-20, -8.4, DUDUK, DUDUK + 11, -3, 0), turn: 5, tilt: 3, fill: 1, lens: 0.1, fov: 50 },
]);
const A = ketul(), C = ketul(), KO = pengorek(), P1 = ponton(), P2 = ponton(), T1 = tunda(), T2 = tunda('#6b2a22'), T3 = tunda('#23463a'), KG = kargo(), KB = kapalBatu(batuS);
const rantai = (() => { const g = new THREE.InstancedMesh(new THREE.BoxGeometry(42, 1, 62), new THREE.MeshBasicMaterial({ color: '#ffb45a', transparent: true, opacity: 0.72, depthWrite: false }), 89), M = new THREE.Matrix4(); for (let i = 0; i < 89; i++) g.setMatrixAt(i, M.makeTranslation(0, 1.4, -300 + i * 73)); g.frustumCulled = false; g.layers.set(1); g.userData.skip = true; g.raycast = () => {}; scene.add(g); return g; })();
const hujung = new THREE.Mesh(new THREE.PlaneGeometry(40, 7), new THREE.MeshBasicMaterial({ color: '#b9ab8d' })); hujung.position.set(0, DUDUK + 4.4, -433); hujung.userData.skip = true; hujung.raycast = () => {}; scene.add(hujung);   // the tube goes on: no hole at its far end
const show = (o, on, x = 0, y = 0, z = 0, h = 0) => { o.visible = on; o.position.set(x, y, z); o.rotation.y = h; };
let J = 0; const jejak = (o, k) => lautU.jejak.value[J++].set(o.position.x, o.position.z, o.rotation.y, k);
function update(t) {
  const k = Math.round(t), S = { gali: k === 3 ? 0.62 : 1, dari: -300 }; J = 0; lautU.jejak.value.forEach((v) => v.set(0, 0, 0, 0)); KTK.forEach((v) => v.set(0, 0, 0, 0));
  const SZ = k <= 3 || k === 6 || k === 10 || k === 12, SX = k === 8 || k === 9, DK = k === 4 || k === 5; dasar(k === 1 || k >= 11 ? { gali: 0, dari: -300 } : S); buka(SZ ? { z: 0 } : SX ? { x: XC, mid: 0 } : null, S, { timbus: k === 1 || k === 12 ? 1 : k === 10 ? 0.55 : 0, dasarBatu: k === 3 ? 0 : 1 });
  const siap = k === 1 || k === 10 || k === 12; show(A, k !== 3 && !SX && k !== 11, DK ? D0 : 0, siap ? DUDUK : k === 2 ? -17.5 : DK ? DOK.y + 0.5 : -8.45, DK ? DZ : k === 7 ? -70 : -LZ / 2 + 0.05);
  A.dinding.visible = !siap && k !== 4; A.getah.visible = !siap; A.lug.visible = !siap; A.isi.visible = DK || siap; ketulU.lampuU.value = k === 1 || k === 12 ? 1 : 0.03; ketulU.merah.value = k === 8 ? 1 : 0; ketulU.oren.value = k === 9 ? 1 : 0;
  show(C, siap, 0, DUDUK, -LZ * 1.5); C.dinding.visible = false; C.lug.visible = false; if (A.visible && SZ) KTK[0].set(-21, 21, A.position.y, A.position.y + LY);
  lalu(t, k === 1 || k === 12, DUDUK, 0); show(KG, k === 1, -14, 0, -135, 0.42);
  show(KO, k === 3, 6, 0, -13); KO.cakup(-22.5, 0.75);
  show(P1, k === 2 || k === 7, 0, 0, k === 2 ? -LZ / 2 + 70 : 0); show(P2, k === 2 || k === 7, 0, 0, k === 2 ? -LZ / 2 - 70 : -140); if (k === 2 || k === 7) for (const p of [P1, P2]) p.wayar(A.position.y + LY + 1.5);
  show(T1, k === 7, 13, 0, 84, 0.12); show(T2, k === 7, -13, 0, 90, -0.12); show(T3, k === 7 || k === 5 || k === 6, k === 5 ? D0 + 60 : k === 6 ? -44 : 4, 0, k === 5 ? -330 : k === 6 ? -60 : -212, k === 6 ? 0.5 : 0); if (k === 7) { jejak(T1, 1); jejak(T2, 1); jejak(T3, 0.7); lautU.jejak.value[J++].set(0, 40, 0, 0.8); } if (k === 1) jejak(KG, 1);
  show(KB, k === 10, 27.5, 0, -36.5); RUNTUH(k === 10); rantai.visible = k === 11; hujung.visible = siap; sambungan(SX, 0, DUDUK, k === 8 ? 1.3 : 0.36, k === 8 ? 1 : 0.1); if (SX) KTK[0].set(-60, 60, DUDUK, DUDUK + LY);
  lautU.dokU.value = DK ? 0 : 1; dok3.mesh.visible = k === 5; dok3.level(-6.4); pintuDok.visible = true; sea3.set(t, camera); dok3.set(t, camera); sea3.mirror(1);
}
// stones pouring out of the pipe
const RUNTUH = (() => { const r = random(6), m = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 0), batuS, 240), M = new THREE.Matrix4(), q = new THREE.Quaternion(), v = new THREE.Vector3(), s = new THREE.Vector3(); for (let i = 0; i < 240; i++) { const h = r(), y = -18 - 6.4 * h, w = 1 + 5.5 * h ** 1.5; m.setMatrixAt(i, M.compose(v.set(27.5 + (r() - 0.5) * w * 1.6, y, 1.5 + (r() - 0.5) * w * 0.7), q.setFromEuler(new THREE.Euler(r() * 6, r() * 6, 0)), s.setScalar(0.18 + 0.34 * r()))); } m.frustumCulled = false; m.userData.skip = true; m.raycast = () => {}; scene.add(m); return (on) => { m.visible = on; }; })();
const at2 = (p) => { const v = new THREE.Vector3(...p).project(camera); return [(v.x + 1) / 2 * 1080, (1 - v.y) / 2 * 1920]; };
const draw = (k, fn) => { if (k <= 0) return; const u = W / 1080; pen.save(); pen.scale(u, u); pen.globalAlpha = k; pen.textBaseline = 'middle'; fn(u); pen.restore(); };
const pill = (x, y, text, { font = 32, ink = '#f6f0e4', back = 'rgba(18,22,28,.80)' } = {}) => { pen.font = `600 ${font}px Inter, sans-serif`; const w = pen.measureText(text).width + 44, h = font * 1.95; pen.fillStyle = back; pen.beginPath(); pen.roundRect(x - w / 2, y - h / 2, w, h, h / 2); pen.fill(); pen.fillStyle = ink; pen.textAlign = 'center'; pen.fillText(text, x, y + 2); };
const big = (value, unit, note = '') => draw(1, () => { pen.font = '700 124px Inter, sans-serif'; const w = pen.measureText(value).width; pen.font = '600 50px Inter, sans-serif'; const w2 = pen.measureText(unit).width, x = 540 - (w + 18 + w2) / 2, pw = Math.max(w + 18 + w2, note ? 500 : 0) + 70; pen.fillStyle = 'rgba(18,22,28,.62)'; pen.beginPath(); pen.roundRect(540 - pw / 2, 150, pw, note ? 226 : 176, 30); pen.fill(); pen.textAlign = 'left'; pen.fillStyle = '#fbf6ea'; pen.font = '700 124px Inter, sans-serif'; pen.fillText(value, x, 236); pen.font = '600 50px Inter, sans-serif'; pen.fillStyle = '#f0c987'; pen.fillText(unit, x + w + 18, 262); if (note) { pen.textAlign = 'center'; pen.font = '600 30px Inter, sans-serif'; pen.fillStyle = 'rgba(246,240,228,.86)'; pen.fillText(note, 540, 336); } });
const ukur = (a, b, text) => draw(1, (u) => { const A = at2(a), Z = at2(b), L = Math.hypot(Z[0] - A[0], Z[1] - A[1]) || 1, n = [-(Z[1] - A[1]) / L * 22, (Z[0] - A[0]) / L * 22]; pen.strokeStyle = '#fff'; pen.lineWidth = 6; pen.lineCap = 'round'; pen.shadowColor = 'rgba(0,0,0,.6)'; pen.shadowBlur = 10 * u; pen.beginPath(); pen.moveTo(...A); pen.lineTo(...Z); for (const p of [A, Z]) { pen.moveTo(p[0] - n[0], p[1] - n[1]); pen.lineTo(p[0] + n[0], p[1] + n[1]); } pen.stroke(); pen.shadowColor = 'transparent'; pill((A[0] + Z[0]) / 2, (A[1] + Z[1]) / 2 - 70, text, { font: 44 }); });
function overlay(t) { const k = Math.round(t), L = (p, s, d) => label(1, p, s, 0, 9, d);
  if (k === 3) L([14, -26, 0], 'Parit', [120, 330]); if (k === 4) { ukur([D0 + 21, DOK.y + LY + 1, DZ - LZ / 2], [D0 + 21, DOK.y + LY + 1, DZ + LZ / 2], '217 meter'); L([-34, 2.6, -470], 'Dua padang bola', [60, 330]); } if (k === 5) big('73,500', 'tan', 'satu ketul biasa'); if (k === 5) L([D0 + 1, DOK.y + 5, DZ + LZ / 2], 'Dinding penutup', [140, 380]);
  if (k === 6) { L([-14, -4, 0], 'Kosong di dalam', [60, 420]); } if (k === 8) { L([XC, DUDUK + 0.5, 0], 'Getah tebal', [150, 260]); L([XC, DUDUK + 5, 0], 'Air laut', [-150, -330]); } if (k === 9) { arrow(0.7, [XC, DUDUK + 4.4, 13], [XC, DUDUK + 4.4, 4.2], 0, 1, '#e8791a'); L([XC, DUDUK + 8.4, 0], 'Getah terkemam', [150, -300]); } if (k === 10) L([-27, -23, 0], 'Batu', [60, 330]); if (k === 11) big('89', 'ketul', '18 kilometer, Denmark ke Jerman'); }
film3d({ duration: N + 1, update, overlay, sfx: [] });
