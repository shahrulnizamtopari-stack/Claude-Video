// The strait: afternoon sky, real sea, Penang island in the west (-x), the mainland in the east (+x). 1 unit = 1 m for everything built; the 24 km is shown shorter ("Tak ikut skala").
import { THREE, world, daratan, hutan, laut, foto, fotoSet, fotoSky, fotoTrees, paint, surface, put, Parts, move, boxG, pit, mist, camera, random, noise, layered, mix, clamp, ramp, scene, hazeU } from 'dron';
export const at = 'assets/tex/', f = (x) => x.toFixed(4);
const [tex, langit, pokok] = await Promise.all([fotoSet({ konkrit: at + 'konkrit', aspal: at + 'aspal', lumpur: at + 'lumpur', tanah: at + 'tanah', granit: at + 'granit' }), fotoSky(at + 'langit.jpg'), fotoTrees(at + 'pokok')]);
export { tex };
camera.near = 1.2; camera.far = 24000; camera.updateProjectionMatrix();
export const HALF = 2600;                       // the bridge reaches land at x = -HALF and +HALF
const FLOOR = -12;

// ---------------------------------------------------------------- land
const shoreW = (z) => -HALF + 70 + 190 * (layered(z / 420 + 3, 1) - 0.5) * ramp(Math.abs(z), 60, 260) - 0.16 * Math.max(0, Math.abs(z + 200) - 900), shoreE = (z) => HALF - 60 + 160 * (layered(z / 380 + 8, 4) - 0.5) * ramp(Math.abs(z), 60, 260);
export function bumi(x, z) {
  let y = FLOOR + 1.6 * (layered(x / 90, z / 90) - 0.5);
  if (x < -1500) { const d = shoreW(z) - x; y = mix(y, 3.2 + 2 * layered(x / 60, z / 60), ramp(d, -26, 14)); if (d > 0) { const h = ramp(d, 420, 1900), r = 1 - Math.abs(2 * layered(x / 760 + 1.3, z / 900 + 2) - 1); y += h * (30 + 190 * r ** 1.7 + 90 * layered(x / 300, z / 300)) * (0.55 + 0.75 * layered(z / 1500 + 2, 6)) + ramp(d, 200, 520) * 26 * layered(x / 210 + 5, z / 210) ** 2; } }
  if (x > 1500) { const d = x - shoreE(z); y = mix(y, 3 + 1.2 * layered(x / 60, z / 60), ramp(d, -26, 14)); if (d > 0) y += ramp(d, 2600, 5200) * 260 * layered(x / 900, z / 900) ** 1.6; }
  return y;
}
world({ ground: bumi, water: false, terrain: false, shadowReach: 120, mood: { top: '#54779f', mid: '#86a5c4', low: '#d9cbb6', haze: '#c3bfb6', sun: '#ffcf94', power: 5.0, dir: [-0.90, 0.33, 0.27], env: 0.72, exposure: 0.98, sky: { map: langit, sunAt: 0.595, gain: 0.38, horizon: true, glare: 0.4 } } });
scene.fog = null; hazeU.hazeRange.value = 21000; hazeU.hazeTop.value = 420;
Object.assign(mist, { amount: 0 });

const DEEP = new THREE.Color('#1f3018'), FIELD = new THREE.Color('#5d6b38'), SAND = new THREE.Color('#a8926a'), tmp = new THREE.Color();
const land = foto(tex.tanah, { size: 9, second: 47, bump: 0.6, rough: 0.96, vertexColors: true, gain: 3.0, envMapIntensity: 0.7, extra: `float gd = length(vViewPosition); vec3 own = vColor * (.6 + .5 * n_f(wP.xz * .03) + .3 * n_f(wP.xz * .4)); float cr = n_v(wP.xz * .05) * .5 + n_v(wP.xz * .13) * .5; diffuseColor.rgb = mix(own, own * (.45 + 1.1 * cr), smoothstep(300., 900., gd)); if (wP.x > 0. && wP.y > 1.5) { vec2 pq = wP.xz + 34. * vec2(n_f(wP.zx * .004), n_f(wP.xz * .005)); vec2 cell = vec2(pq.x / 74., pq.y / 46. + .5 * floor(mod(pq.x / 74., 2.))), id = floor(cell), e = abs(fract(cell) - .5); float h = n_h(id * 1.7 + 3.); vec3 crop = h > .72 ? vec3(.125, .12, .055) : h > .45 ? vec3(.055, .085, .030) : h > .2 ? vec3(.075, .105, .035) : vec3(.10, .078, .045); crop *= .72 + .55 * n_f(wP.xz * .05) + .12 * sin(wP.x * .9); float edge = smoothstep(.455, .485, max(e.x, e.y)); diffuseColor.rgb = mix(crop * 1.25, vec3(.035, .05, .02), edge * .8); } fBent *= 1. - smoothstep(200., 700., gd);` });
const tone = (x, y, z, slope, c) => { c.copy(FIELD).lerp(DEEP, ramp(y, 5, 22) * 0.9 + 0.35 * noise(x / 60, z / 60)); c.lerp(tmp.set('#3a5226'), 0.5 * layered(x / 160, z / 160)); if (y < 2.6) c.lerp(SAND, 1 - ramp(y, 0.6, 2.6)); };
daratan(bumi, [[-9500, -5200, 160], [-5200, -3300, 40], [-3300, -2300, 14]], [[-6000, -2200, 110], [-2200, -700, 34], [-700, 700, 14], [700, 2200, 34], [2200, 6000, 110]], land, tone);
daratan(bumi, [[2300, 3300, 14], [3300, 5200, 40], [5200, 9500, 160]], [[-6000, -2200, 110], [-2200, -700, 34], [-700, 700, 14], [700, 2200, 34], [2200, 6000, 110]], land, tone);
const kilang = []; { const r = random(9); for (let a = 0; a < 5; a++) for (let b = -9; b <= 9; b++) { if (Math.abs(b) < 1 || r() < 0.62) continue; kilang.push({ z: b * 118 + 20 * r(), x: 2720 + a * 170 + 30 * r(), w: 46 + r() * 60, e: 28 + r() * 34, h: 8 + r() * 5, m: Math.floor(r() * 5), turn: 0.06 * (r() - 0.5) }); } }
{ // forest on the shores and hills
  const r = random(5), spots = [];
  for (let k = 0; k < 90000 && spots.length < 22000; k++) { const w = r() < 0.5, d = r() ** 1.7 * (w ? 2300 : 1100), z = (r() * 2 - 1) * (w ? 900 + d * 0.9 : 560 + d * 0.6), x = w ? shoreW(z) - 6 - d : shoreE(z) + 6 + d; if (Math.abs(z) < 30 && (!w || d < 480)) continue; if (!w && kilang.some((k) => Math.abs(x - k.x) < k.w / 2 + 9 && Math.abs(z - k.z) < k.e / 2 + 9)) continue; const y = bumi(x, z); if (y < 2.4) continue; if (r() > 0.35 + 0.65 * ramp(y, 6, 30) && layered(x / 90, z / 90) > 0.42) continue; spots.push([x, y - 0.4, z, (9 + 9 * r()) * (1 + Math.min(1.1, d / 1500)), Math.floor(r() * 3), r(), 0]); }
  hutan(pokok, spots, { shadow: false, gain: 1.05 });
}
{ // towns: blocks of flats on the island shore, low factories on the mainland
  const r = random(9), walls = ['#e8e2d6', '#d9d3c6', '#cfd6da', '#e6d9c2', '#c9c5bd'].map((h) => paint(h, { rough: 0.8, extra: 'vec3 an = abs(oN); float hx = an.x > an.z ? oP.z : oP.x; vec2 q = abs(fract(vec2(hx / 3.4, oP.y / 3.1)) - .5); float win = smoothstep(.34, .3, q.x) * smoothstep(.32, .28, q.y) * step(an.y, .5); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.09, .12, .15), win * .85);', extraRough: 'roughnessFactor = mix(roughnessFactor, .15, win);' })), p = new Parts();
  for (let i = 0; i < 150; i++) { const z = (r() * 2 - 1) * 2300, d = 60 + r() * 420, x = shoreW(z) - d; if (Math.abs(z) < 90) continue; const h = 14 + r() ** 2.4 * 92, w = 14 + r() * 22; p.add(boxG(w, h, 14 + r() * 10), walls[i % 5], move(x, bumi(x, z) - 1, z, r() * 3)); }
  const roofs = ['#8d999e', '#5f7f93', '#9c5a45', '#b9b7ae', '#6f7d74'].map((h) => paint(h, { rough: 0.55, extra: 'float ax = abs(oN.x) > .5 ? oP.z : oP.x; diffuseColor.rgb *= .84 + .2 * smoothstep(.2, .8, abs(fract(ax / 1.6) - .5) * 2.) * step(.5, oN.y) + .2 * (n_f(oP.xz * .05) - .3);' }));
  for (const { x, z, w, e, h, m, turn } of kilang) { p.at(move(x, bumi(x, z) - 0.6, z, turn), () => p.add(boxG(w, h, e), walls[m]).add(boxG(w + 2, 1.1, e + 2), roofs[m], move(0, h, 0)).add(boxG(w * 0.94, 1.4, 3), roofs[m], move(0, h + 1.1, 0))); }
  scene.add(p.build());
}
