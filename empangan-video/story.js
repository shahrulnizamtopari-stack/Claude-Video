// "Tengah banjir, empangan lepas air lagi?"  Why a dam lets water out during a flood, told in one drone take.
// See dunia.js (valley, lake, forest, rain), empang.js (dam, spillway, gates, torrent), kampung.js (village).
import { THREE, voice, box3, drone, film3d, followShadows, clamp, mix, ramp, camera, pen, W, H, label, sunAt, dust, blink, cross, scene, sky, mood, hazeU } from 'dron';
import { tasik, banjir, airU, jatuh, landU, streamU, tiraiU, hujanU, awan, bumi, alurY, CREST, SILL, SX, SW, ZEND } from './dunia.js';
import { hakis, puncak, bankU, empangan, atasEmpangan, pintu, limpahan, lapisan, arus, alirU, semburan, butang, BUTANG, SIREN, XB, empangY } from './empang.js';
import { kenderaan, bot, hanyutkan } from './kampung.js';
followShadows();

// 1. BEATS
const say = await voice(), END = 47.2;
const T = { but: say('tapi'), again: say('lagi'), mad: say('gila'), wait: say('kejap'), look: say('tengok'), up: say('atas'), rain: say('hujan'), mount: say('gunung'), into: say('masuk'), hold: say('tahan'), dam: say('empangan', 2), none: say('kalau'), gone: say('ada'), water: say('air', 3), kg: say('kampung', 2), lake: say('tapi', 2), limit: say('had'), over: say('melimpah'), soil: say('tanah'), wear: say('terhakis'), s1: say('sikit'), s2: say('sikit', 2), brk: say('pecah'), all: say('air', 5), rush: say('turun', 3),
  so: say('jadi'), before: say('sebelum'), out: say('keluar'), via: say('ikut'), special: say('khas'), many: say('yang', 2), kenyir: say('kenyir'), sill: say('laluan', 2), nogate: say('pintu'), past: say('lepas', 3), m145: say('seratus'), meter: say('meter'), itself: say('sendiri'), nobody: say('siapa'), press: say('tekan'), button: say('butang'), other: say('tapi', 3), gate: say('pintu', 2), story: say('cerita'), late: say('lambat'), nowarn: say('tak', 5), alarm: say('amaran'), below: say('bawah'), hit: say('kena', 2), you: say('jadi', 2), guard: say('jaga'), early: say('awal'), waitq: say('tunggu') };
const hump = (t, a, b, e = 0.3) => ramp(t, a, a + e) * (1 - ramp(t, b - e, b)), key = (t, K) => { let i = 0; while (i < K.length - 1 && t >= K[i + 1][0]) i++; const a = K[i], b = K[i + 1]; return b ? mix(a[1], b[1], ramp(t, a[0], b[0])) : a[1]; };
const B1 = T.lake - 0.1, B2 = T.so - 0.08;                                     // the two imagined accidents are rewound here
const masa = (t) => (t < T.wait ? t : t < T.look ? T.wait + 0.12 * (1 - Math.exp(-(t - T.wait) * 9)) : t - (T.look - T.wait - 0.12));   // "kejap": the whole world stops

// 2. STATE OF THE WATER
const tasikY = (t) => (t < T.none ? key(t, [[0, 39.6], [T.look, 39.6], [T.rain, 33.2], [T.into - 0.2, 33.6], [T.dam, 35.0], [T.none, 36.6]]) : t < B1 ? key(t, [[T.none, 36.6], [T.water, 36.6], [B1, 29]]) : t < B2 ? key(t, [[B1, 35.5], [T.lake + 0.1, 35.5], [T.limit + 0.35, 43.3], [T.over + 0.1, 44.35], [T.brk, 44.35], [B2, 35.5]]) : key(t, [[B2, 34.5], [T.before, 34.5], [T.out - 0.35, 38.2], [T.out + 0.6, 39.5], [T.many, 39.5], [T.kenyir + 0.2, 35.6], [T.past, 35.8], [T.meter + 0.1, 38.0], [T.itself, 39.2], [T.button + 0.5, 39.4], [T.gate, 40.0], [T.late - 0.2, 40.6], [T.late + 0.65, 43.5], [T.alarm + 0.1, 43.4], [T.hit + 0.5, 41.4], [T.guard + 0.5, 39.8], [END, 39.6]]));
const banjirY = (t) => (t < 20 ? key(t, [[0, 1.72], [T.look, 1.72], [T.rain - 0.1, -2.2], [40, -2.2]]) : key(t, [[24, -2.2], [T.out, -2.2], [T.special, -1.5], [T.many, -1.4], [T.kenyir, -2.2], [T.itself, -2.0], [T.gate, -1.6], [T.alarm + 0.5, -1.4], [T.you + 0.1, 1.72], [END, 1.72]]));
const alur = (t) => { if (t < T.rain) return [1.2 * (1 - ramp(t, T.look, T.rain - 0.4)), 120]; if (t < T.out - 0.5) return [0, -9]; if (t < T.nogate) return [1.2 * (1 - ramp(t, T.many, T.kenyir)), mix(-6, 120, clamp((t - T.out + 0.3) / 1.45) ** 1.25)]; if (t < T.gate - 0.3) return [0.85 * ramp(t, T.meter + 0.2, T.itself + 0.3) * (1 - ramp(t, T.other - 0.05, T.gate - 0.35)), mix(-6, 120, clamp((t - T.meter - 0.35) / 1.9) ** 1.2)]; const a = T.alarm - 0.42; return t < a ? [0, -9] : [mix(1.9, 1.2, ramp(t, T.you, T.early)), mix(-6, 120, clamp((t - a) / 0.8) ** 1.2)]; };
const gelombang = (t) => { if (t > T.water - 0.1 && t < B1) return { lake: tasikY(t), dalam: 6.5, front: mix(-34, 192, clamp((t - T.water + 0.1) / (B1 - T.water + 0.1)) ** 0.9) }; if (t > T.brk - 0.02 && t < B2) return { lake: tasikY(t) + 0.2, dalam: 7.5, front: mix(8, 206, clamp((t - T.brk + 0.02) / (B2 - T.brk)) ** 0.72) }; if (t > T.alarm + 0.28 && t < T.you + 0.6) return { lake: 0, dalam: 3.3 * (1 - 0.62 * ramp(t, T.hit, T.you + 0.55)), front: mix(98, 268, clamp((t - T.alarm - 0.28) / 1.8)), from: 98 }; return null; };
const bank = (t) => { if (t < T.over || t > B2) return null; const p = clamp((t - T.brk) / 0.75); return { alur: 0.35 * ramp(t, T.over + 0.5, T.soil + 0.2) + 0.65 * ramp(t, T.soil + 0.2, T.s2 + 0.2), dalam: 2.2 * ramp(t, T.wear, T.s1 + 0.25) + 2.8 * ramp(t, T.s2 - 0.05, T.s2 + 0.35) + 3 * ramp(t, T.s2 + 0.5, T.brk) + 34 * p ** 1.3, lebar: 3 + 5 * ramp(t, T.wear, T.brk) + 44 * p ** 1.1 }; };

// 3. CAMERA
const B = box3, HOOK = { see: B(-16, 26, 0, 12, 256, 300), turn: -19, tilt: 7.5, fill: 1, lens: 0.25, fov: 42 };
drone([
  { t: 0, ...HOOK },
  { t: T.but - 0.05, see: B(-4, 36, 0, 13, 236, 284), turn: -20, tilt: 8, fill: 1, lens: 0.25, fov: 40 },
  { t: T.again, see: B(62, 106, 0, 46, 10, 108), turn: -22, tilt: 9, fill: 1, lens: 0.2, fov: 38 },
  { t: T.mad + 0.35, see: B(70, 102, 0, 42, 40, 108), turn: -20, tilt: 10, fill: 1, lens: 0.2, fov: 38 },
  { t: T.look - 0.05, see: B(68, 104, 0, 42, 40, 108), turn: -17, tilt: 11, fill: 1, lens: 0.2, fov: 38 },
  { t: T.rain - 0.05, see: B(-150, 150, 0, 50, -260, 220), turn: -24, tilt: 33, fill: 1, lens: 0, fov: 44 },
  { t: T.mount + 0.1, see: B(-240, 240, 36, 170, -620, -230), turn: -8, tilt: 17, fill: 1, lens: 0, fov: 40 },
  { t: T.into + 0.3, see: B(-150, 150, 34, 74, -330, -40), turn: 8, tilt: 16, fill: 1, lens: 0, fov: 38 },
  { t: T.hold, see: B(-88, 72, 0, 48, -8, 80), turn: 26, tilt: 13, fill: 1, lens: 0.1, fov: 36 },
  { t: T.gone, see: B(-96, 90, 0, 50, -40, 110), turn: 20, tilt: 19, fill: 1, lens: 0.1, fov: 38 },
  { t: T.kg + 0.2, see: B(-96, 70, 0, 40, -20, 215), turn: 4, tilt: 22, fill: 1, lens: 0.1, fov: 40 },
  { t: T.lake + 0.45, see: B(-20, 12, 37, 49, -18, 8), turn: 44, tilt: 21, fill: 1, lens: 0.2, fov: 36 },
  { t: T.limit + 0.1, see: B(-18, 10, 38, 49, -16, 7), turn: 52, tilt: 19, fill: 1, lens: 0.3, fov: 36 },
  { t: T.soil - 0.25, see: B(-52, 26, 6, 48, -6, 62), turn: 28, tilt: 15, fill: 1, lens: 0.2, fov: 36 },
  { t: T.s1, see: B(-34, 6, 24, 47, -4, 34), turn: 17, tilt: 17, fill: 1, lens: 0.4, fov: 34 },
  { t: T.s2 + 0.3, see: B(-31, 3, 28, 47, -5, 28), turn: 11, tilt: 19, fill: 1, lens: 0.4, fov: 34 },
  { t: T.brk + 0.3, see: B(-56, 30, 0, 48, -20, 80), turn: 4, tilt: 17, fill: 1, lens: 0.2, fov: 38 },
  { t: T.rush, see: B(-92, 66, 0, 46, -20, 190), turn: -6, tilt: 22, fill: 1, lens: 0.1, fov: 40 },
  { t: B2, see: B(-92, 66, 0, 36, 0, 225), turn: -9, tilt: 21, fill: 1, lens: 0.1, fov: 40 },
  { t: T.out - 0.35, see: B(52, 104, 26, 48, -22, 30), turn: 14, tilt: 20, fill: 1, lens: 0.2, fov: 36 },
  { t: T.via + 0.35, see: B(68, 104, 0, 46, 0, 110), turn: -14, tilt: 16, fill: 1, lens: 0.2, fov: 38 },
  { t: T.many - 0.05, see: B(60, 108, 0, 46, 0, 118), turn: -20, tilt: 18, fill: 1, lens: 0.2, fov: 38 },
  { t: T.kenyir, see: B(-130, 150, 30, 74, -330, 10), turn: -8, tilt: 18, fill: 1, lens: 0, fov: 38 },
  { t: T.sill + 0.45, see: B(72, 100, 30, 47, -9, 14), turn: -6, tilt: 20, fill: 1, lens: 0.2, fov: 36 },
  { t: T.nogate + 0.3, see: B(74, 98, 32, 47, -8, 10), turn: -3, tilt: 20, fill: 1, lens: 0.2, fov: 36 },
  { t: T.meter, see: B(74.5, 97.5, 32, 45, -7, 7), turn: 9, tilt: 21, fill: 1, lens: 0.2, fov: 35 },
  { t: T.itself + 0.1, see: B(72, 100, 30, 46, -8, 16), turn: 14, tilt: 19, fill: 1, lens: 0.2, fov: 35 },
  { t: T.press + 0.05, see: B(BUTANG[0] - 0.95, BUTANG[0] + 0.95, CREST + 0.35, CREST + 2.1, BUTANG[2] - 0.6, BUTANG[2] + 0.6), turn: -34, tilt: 15, fill: 1, min: 4, lens: 0.7, fov: 36 },
  { t: T.button + 0.35, see: B(BUTANG[0] - 1.0, BUTANG[0] + 1.0, CREST + 0.35, CREST + 2.2, BUTANG[2] - 0.6, BUTANG[2] + 0.6), turn: -28, tilt: 15, fill: 1, min: 4, lens: 0.7, fov: 36 },
  { t: T.gate, see: B(71, 101, 31, 51, -8, 14), turn: 6, tilt: 15, fill: 1, lens: 0.2, fov: 36 },
  { t: T.late, see: B(70, 102, 31, 51, -18, 12), turn: 22, tilt: 24, fill: 1, lens: 0.2, fov: 36 },
  { t: T.alarm - 0.25, see: B(66, 104, 18, 51, -8, 60), turn: 4, tilt: 16, fill: 1, lens: 0.2, fov: 38 },
  { t: T.alarm + 0.45, see: B(50, 100, 0, 46, 20, 120), turn: -14, tilt: 13, fill: 1, lens: 0.2, fov: 40 },
  { t: T.hit, see: B(-30, 34, 0, 14, 200, 280), turn: -15, tilt: 13, fill: 1, lens: 0.2, fov: 40 },
  { t: T.guard, see: B(-84, 104, 0, 48, -10, 190), turn: -14, tilt: 17, fill: 1, lens: 0.1, fov: 42 },
  { t: T.early, see: B(-24, 36, 0, 18, 226, 290), turn: -16, tilt: 9, fill: 1, lens: 0.2, fov: 42 },
  { t: END, ...HOOK },
]);

// 4. EVERY FRAME
const kabus1 = semburan(46, 4), kabus2 = semburan(54, 7, '#cfc6b6'), EXPO = mood.exposure, GAIN = sky.material.uniforms.gain.value;
const debu = dust([0, 0.12, 0.26, 0.42, 0.6].flatMap((d) => [-34, -14, 6].map((x) => ({ t: T.brk + d, x: x * (0.4 + d), y: 38 - 40 * d, z: 6 + 60 * d, n: 7, spread: 10, rise: 12, life: 1.5 }))), { hex: '#b08e6c', dot: 6, opacity: 0.34 });
function update(t) {
  const s = masa(t), L = tasikY(t), F = banjirY(t), S = bank(t), [q, front] = alur(t), g = gelombang(t), bocor = g && !g.from, tiada = t > T.none && t < B1;
  tasik.level(L); banjir.level(F); landU.tasik.value = L; landU.banjir.value = F; tasik.set(s, camera); banjir.set(s, camera);
  // which sheet of water shows mirror images: the flood when the drone is low over the village, else the lake
  const m = clamp((camera.position.z - 235) / 40) * (camera.position.y < 70 ? 1 : 0); banjir.mirror(m); tasik.mirror(1 - m);
  airU.limpah.value = q; jatuh.value = q * ramp(front, 100, 118); airU.deras.value = Math.max(hump(t, -1, T.rain - 0.3, 0.3), ramp(t, T.alarm, T.you)); airU.lubang.value.set(XB, bocor ? (tiada ? 200 : 42) : 0, bocor ? 1 : 0, 0);
  // the bank: sinks away when "there is no dam", wears down, breaks
  hakis(S); puncak(S); const turun = tiada ? ramp(t, T.gone - 0.25, T.water + 0.05) : 0; empangan.position.y = -56 * turun; empangan.visible = turun < 0.99; for (const o of atasEmpangan) { o.position.y = (o.isInstancedMesh ? 0 : o.position.y) - 56 * turun; if (turun > 0.98) o.visible = false; else if (o.isInstancedMesh) o.visible = true; }
  bankU.merah.value = 0.5 * hump(t, T.wear - 0.05, T.s2 + 0.1, 0.25); bankU.basahB.value = S ? ramp(t, T.over, T.soil) : 0; lapisan.set(S, S ? 0.80 * ramp(t, T.over - 0.1, T.soil) * (1 - ramp(t, T.brk + 0.05, T.brk + 0.45)) : 0, L);
  alirU.masa.value = s; alirU.hujung.value = mix(-6, 82, clamp((t - T.over) / 0.85) ** 1.5);
  // spillway, gates, torrent
  limpahan.set(s, q, front, F, L); const pg = hump(t, T.other + 0.05, T.guard + 0.35, 0.5); pintu.G.visible = pg > 0.01; pintu.G.position.y = -20 * (1 - pg); pintu.buka(ramp(t, T.alarm - 0.45, T.alarm + 0.15)); arus.set(s, !!g, g ?? {});
  butang.visible = t > T.past && t < T.other + 0.4;
  kabus1.set(s, clamp(q) * ramp(front, 96, 116), (l) => [SX + (l.a - 0.5) * 24, F + 0.5, 104 + (l.b - 0.5) * 16, 3.5 + 4 * l.c, (l.d - 0.5) * 10, 7], 10);
  kabus2.set(s, g ? 0.9 : S ? ramp(t, T.over + 0.8, T.soil) : 0, (l) => (!g ? [mix(-84, 58, (l.a * 7.3 + l.b) % 1), 1.2, 79, 3 + 3 * l.c, 0, 5] : g.from ? [mix(-90, 90, l.a), 2, g.front - 6 - 16 * l.b, 5 + 5 * l.c, 0, 10] : [mix(-1, 1, l.a) * mix(24, 86, ramp(g.front, 60, 170)) - 6, Math.max(3, mix(30, 4, ramp(g.front, 0, 60))), g.front - 4 - 22 * l.b, 7 + 7 * l.c, 0, 12]), 9, 1.1);
  // rain: over everything in the flood, over the mountains only when the story explains it
  const lebat = Math.max(1 - ramp(t, T.look - 0.05, T.rain - 0.2), ramp(t, T.alarm - 0.3, T.you)); hujanU.masa.value = s; hujanU.mata.value.copy(camera.position); hujanU.kuat.value = lebat * 0.9; landU.basah.value = lebat; tiraiU.masa.value = s; tiraiU.kuat.value = Math.max(0.55 * lebat, 0.9 * hump(t, T.look + 0.5, T.none + 0.3, 0.7));
  streamU.masa.value = s; streamU.sampai.value = 760 * (t < T.rain - 0.3 ? 1 : ramp(t, T.rain - 0.1, T.into + 0.1)); for (const o of awan.children) o.position.x = o.userData.x + s * 2.2;
  kenderaan(); hanyutkan(s, F); bot.forEach((o, i) => { const x = [2, 32][i], z = [288, 196][i], y = Math.max(F, bumi(x, z)); o.position.set(x, y + 0.35 + (F > 0 ? 0.14 * Math.sin(s * 1.7 + i * 2) : 0), z); o.rotation.set(0.03 * Math.sin(s * 1.3 + i), -1.2 + i * 0.5, F > 0 ? 0.035 * Math.sin(s * 1.9 + i) : 0.1); }); debu.set(t);
}

// 5. NAMES ON SCREEN
const at2 = (p) => { const v = new THREE.Vector3(...p).project(camera); return [(v.x + 1) / 2 * 1080, (1 - v.y) / 2 * 1920]; };
const draw = (k, fn) => { if (k <= 0) return; const u = W / 1080; pen.save(); pen.scale(u, u); pen.globalAlpha = k; pen.textBaseline = 'middle'; fn(u); pen.restore(); };
const pill = (x, y, text, { font = 32, ink = '#f6f0e4', back = 'rgba(18,22,28,.80)' } = {}) => { pen.font = `600 ${font}px Inter, sans-serif`; const w = pen.measureText(text).width + 44, h = font * 1.95; pen.fillStyle = back; pen.beginPath(); pen.roundRect(x - w / 2, y - h / 2, w, h, h / 2); pen.fill(); pen.fillStyle = ink; pen.textAlign = 'center'; pen.fillText(text, x, y + 2); };
const tag = (t, text, t0, t1, o) => draw(hump(t, t0, t1, 0.2), () => pill(540, 186, text, o));
/** One big number at the top. */
const big = (t, value, unit, t0, t1, note = '') => draw(hump(t, t0, t1, 0.22), (u) => { pen.font = '700 124px Inter, sans-serif'; const w = pen.measureText(value).width; pen.font = '600 50px Inter, sans-serif'; const w2 = pen.measureText(unit).width, x = 540 - (w + 18 + w2) / 2, pw = Math.max(w + 18 + w2, note ? 500 : 0) + 70; pen.fillStyle = 'rgba(18,22,28,.62)'; pen.beginPath(); pen.roundRect(540 - pw / 2, 150, pw, note ? 226 : 176, 30); pen.fill(); pen.textAlign = 'left'; pen.fillStyle = '#fbf6ea'; pen.font = '700 124px Inter, sans-serif'; pen.fillText(value, x, 236); pen.font = '600 50px Inter, sans-serif'; pen.fillStyle = '#f0c987'; pen.fillText(unit, x + w + 18, 262); if (note) { pen.textAlign = 'center'; pen.font = '600 30px Inter, sans-serif'; pen.fillStyle = 'rgba(246,240,228,.86)'; pen.fillText(note, 540, 336); } });
/** Dashed line in the world, drawn from a to b. */
const garis = (t, a, b, hex, t0, t1, name) => draw(hump(t, t0, t1, 0.25), (u) => { const [x0, y0] = at2(a), [x1, y1] = at2(b), k = ramp(t, t0, t0 + 0.55); pen.strokeStyle = hex; pen.lineWidth = 6; pen.setLineDash([26, 16]); pen.shadowColor = 'rgba(0,0,0,.5)'; pen.shadowBlur = 8 * u; pen.beginPath(); pen.moveTo(x0, y0); pen.lineTo(mix(x0, x1, k), mix(y0, y1, k)); pen.stroke(); pen.setLineDash([]); pen.shadowColor = 'transparent'; if (name) pill(clamp(mix(x0, x1, 0.5), 170, 910), Math.min(y0, y1) - 56, name, { font: 34, back: hex === '#ff3b2a' ? 'rgba(150,24,14,.88)' : 'rgba(18,22,28,.80)' }); });
/** Dashed outline of a gate that is not there. */
const bayangPintu = (t, t0, t1) => draw(hump(t, t0, t1, 0.25), (u) => { pen.strokeStyle = '#ffffff'; pen.lineWidth = 4.5; pen.setLineDash([16, 12]); pen.shadowColor = 'rgba(0,0,0,.6)'; pen.shadowBlur = 8 * u; const w = 2 * SW / 3; for (let i = 0; i < 3; i++) { const a = SX - SW + i * w + 0.35, b = a + w - 0.7; pen.beginPath(); [[a, SILL], [b, SILL], [b, SILL + 6.4], [a, SILL + 6.4]].forEach(([x, y], k) => { const [X, Y] = at2([x, y, 0]); pen[k ? 'lineTo' : 'moveTo'](X, Y); }); pen.closePath(); pen.stroke(); } });
function overlay(t) {
  label(t, [SX - 4, 22, 45], 'Air dilepaskan', T.but + 0.95, T.wait + 0.1, [-150, -200]);
  blink(t, T.wait - 0.06, 0.26, 0.5);
  tag(t, 'Hujan di kawasan tadahan', T.rain + 0.1, T.into + 0.15); label(t, [10, 36, -120], 'Tasik', T.into + 0.05, T.dam + 0.15, [160, -150]);
  label(t, [-20, 26, 30], 'Empangan', T.dam + 0.25, T.none + 0.2, [150, -330]);
  tag(t, 'Kalau tiada empangan', T.none + 0.1, B1 + 0.05); blink(t, B1 - 0.16, 0.34, 0.75);
  garis(t, [-74, CREST + 0.3, -5.2], [66, CREST + 0.3, -5.2], '#ff3b2a', T.lake + 0.75, T.over + 0.35, 'Had');
  tag(t, 'Contoh: kalau air melimpah', T.over + 0.1, B2 + 0.05); blink(t, B2 - 0.16, 0.34, 0.75);
  label(t, [SX + 2, 20, 48], 'Alur limpah', T.via, T.many + 0.15, [-190, -190]);
  tag(t, 'Empangan Kenyir (gambaran)', T.kenyir - 0.15, T.past - 0.05); tag(t, 'Empangan Kenyir (gambaran)', T.itself + 0.35, T.other + 0.05); bayangPintu(t, T.sill + 0.35, T.past + 0.1); cross(t, [SX, SILL + 3, 0], 120, T.nogate - 0.1, T.past + 0.1);
  if (t > T.past - 0.2) { const v = 145 - (SILL - tasikY(t)); big(t, `${Math.min(145, v).toFixed(1).replace(/\.0$/, t > T.meter ? '' : '.0')}`, 'meter', T.past - 0.1, T.itself + 0.3, 'aras air, Empangan Kenyir'); }
  cross(t, [BUTANG[0], BUTANG[1] + 0.28, BUTANG[2] + 0.1], 170, T.button - 0.12, T.other + 0.02);
  tag(t, 'Contoh: empangan berpintu', T.gate - 0.3, T.late - 0.1); tag(t, 'Dibuka lambat', T.late, T.alarm - 0.2, { back: 'rgba(150,24,14,.88)' }); label(t, [SIREN[0], bumi(...SIREN) + 10.4, SIREN[1]], 'Tiada amaran', T.alarm - 0.1, T.below + 0.45, [-90, -230]);
  const pick = (x, text, t0, hex) => draw(ramp(t, t0, t0 + 0.22), () => pill(x, 210, text, { font: 46, back: hex })); pick(306, 'Lepas awal', T.early - 0.28, 'rgba(196,104,20,.92)'); pick(786, 'Tunggu', T.waitq - 0.12, 'rgba(150,24,14,.90)'); draw(ramp(t, T.waitq - 0.3, T.waitq), () => { pen.font = '600 38px Inter, sans-serif'; pen.textAlign = 'center'; pen.fillStyle = '#fff'; pen.fillText('atau', 575, 212); });
}
const light = (t) => { const r = Math.max(1 - ramp(t, T.look, T.rain), ramp(t, T.alarm - 0.4, T.you)); sunAt(-0.74, 0.52, 0.18, mix(2.9, 1.8, r)); sky.material.uniforms.gain.value = GAIN * mix(1.08, 0.86, r); scene.environmentIntensity = mix(1.08, 0.92, r); hazeU.hazeRange.value = mix(2900, 1150, r); mood.exposure = EXPO; };
film3d({ duration: END, update, overlay, light, sfx: [
  { type: 'air', from: 0, to: T.wait, gain: 1 }, { type: 'gemuruh', at: T.but + 0.2, gain: 0.9 }, { type: 'gemuruh', at: T.mad - 0.2, gain: 0.8 }, { type: 'pop', at: T.wait - 0.02, gain: 1 }, { type: 'desir', at: T.look, gain: 1 }, { type: 'gemuruh', at: T.rain, gain: 1.1 }, { type: 'air', from: T.rain, to: T.none, gain: 0.7 }, { type: 'hentak', at: T.hold, gain: 0.7 }, { type: 'desir', at: T.gone - 0.2, gain: 0.8 }, { type: 'gemuruh', at: T.water - 0.1, gain: 1.4 }, { type: 'percik', at: T.water + 0.2, gain: 1 }, { type: 'desir', at: B1 - 0.1, gain: 0.8 },
  { type: 'air', from: T.lake, to: T.over, gain: 0.5 }, { type: 'ting', at: T.lake + 0.8, gain: 0.6 }, { type: 'air', from: T.over, to: T.brk, gain: 1 }, { type: 'retak', at: T.wear, gain: 0.8 }, { type: 'retak', at: T.s1, gain: 0.8 }, { type: 'retak', at: T.s2, gain: 1 }, { type: 'hentak', at: T.brk, gain: 1.3 }, { type: 'gemuruh', at: T.brk - 0.05, gain: 1.7 }, { type: 'percik', at: T.brk + 0.3, gain: 1.2 }, { type: 'gemuruh', at: T.rush - 0.4, gain: 1.4 }, { type: 'desir', at: B2 - 0.1, gain: 0.9 },
  { type: 'ting', at: T.out - 0.05, gain: 0.8 }, { type: 'air', from: T.out, to: T.kenyir, gain: 1.1 }, { type: 'percik', at: T.via + 0.6, gain: 0.8 }, { type: 'desir', at: T.many, gain: 0.8 }, { type: 'pop', at: T.nogate - 0.1, gain: 0.8 }, { type: 'ting', at: T.meter, gain: 0.8 }, { type: 'air', from: T.meter + 0.4, to: T.other + 0.2, gain: 0.8 }, { type: 'pop', at: T.button - 0.1, gain: 0.9 }, { type: 'hentak', at: T.gate - 0.15, gain: 0.8 }, { type: 'derit', from: T.late, to: T.alarm + 0.1, gain: 0.6 }, { type: 'gemuruh', at: T.alarm - 0.3, gain: 1.4 }, { type: 'percik', at: T.alarm + 0.35, gain: 1.1 }, { type: 'gemuruh', at: T.below, gain: 1.2 }, { type: 'air', from: T.alarm, to: END, gain: 1 }, { type: 'pop', at: T.early - 0.28, gain: 0.7 }, { type: 'pop', at: T.waitq - 0.12, gain: 0.7 },
] });
