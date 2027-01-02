// The world at three in the morning: moonlight, stars, a few lit windows.
// The world: a city street with the soil sliced open at z = 0. Everything in front of that plane is gone, so the camera (at +z) looks straight into the building.
// 1 unit = 1 m, the street is y = 0.
import { THREE, world, hutan, foto, fotoSet, fotoSky, fotoTrees, paint, mist, camera, random, mix, scene, hazeU, bangunan, teres, jalan, sky, sun, gl, malamU } from 'dron';
const at = 'assets/tex/';
const [tex, langit, pokok] = await Promise.all([fotoSet(Object.fromEntries(['konkrit', 'aspal', 'lumpur', 'rumput', 'plaster', 'lantai', 'jubin', 'lantaik', 'veneer', 'kayu'].map((k) => [k, at + k]))), fotoSky(at + 'langit.jpg'), fotoTrees(at + 'pokok')]);
export { tex };
camera.near = 0.12; camera.far = 9000; camera.updateProjectionMatrix();
export const BX = 13.4, BASE = -10.2;          // half width of the building, floor of the basement
world({ ground: (x, z) => (z > -0.5 ? -400 : 0), water: false, terrain: false, shadowReach: 70, mood: { top: '#0c1a36', mid: '#1b2f55', low: '#3a4a66', haze: '#26334c', sun: '#a9c4ff', power: 0.35, dir: [-0.42, 0.66, 0.78], env: 0.38, exposure: 1.12, sky: { map: langit, sunAt: 0.20, gain: 0.09, horizon: true, glare: 0 } } });
scene.fog = null; hazeU.hazeRange.value = 2600; hazeU.hazeTop.value = 260; Object.assign(mist, { amount: 0 });
const skip = (o) => { o.traverse((c) => { c.userData.skip = true; c.raycast = () => {}; }); return o; };

// street level
const tanahM = foto(tex.rumput, { size: 5, second: 23, bump: 1, gain: 1.35, rough: 0.95, uniforms: { tA: { value: tex.aspal.c }, tK: { value: tex.konkrit.c } }, extraPars: 'uniform sampler2D tA, tK;', extra: `
  vec2 g = wP.xz; float n1 = n_f(g * .06); diffuseColor.rgb *= vec3(.72, 1., .48) * (.8 + .5 * n1); vec3 kk = mix(texture2D(tK, g / 6.).rgb, texture2D(tK, g / 27.).rgb, .5) * 1.75; vec2 jo = abs(fract(g / 3.) - .5); kk *= 1. - .25 * smoothstep(.47, .49, max(jo.x, jo.y));
  vec3 as = mix(texture2D(tA, g / 4.).rgb, texture2D(tA, g / 19.).rgb, .5) * 1.1; float zz = -g.y; float kaki = step(zz, 3.2) + step(abs(g.x), 24.) * step(zz, 17.); diffuseColor.rgb = mix(diffuseColor.rgb, kk, min(kaki, 1.));
  float jl = step(19., zz) * step(zz, 33.); diffuseColor.rgb = mix(diffuseColor.rgb, as, jl); float c = abs(zz - 26.); float ln = max(smoothstep(.12, .07, abs(c - 6.6)), smoothstep(.1, .06, abs(c - .15))); ln = max(ln, smoothstep(.1, .06, abs(c - 3.4)) * step(.5, fract(g.x / 7.))); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.78), ln * jl);
  float bd = step(60., zz); diffuseColor.rgb = mix(diffuseColor.rgb, mix(kk * .8, as, step(.5, fract(g.x / 90.))), bd * .35);` });
{ const g = new THREE.PlaneGeometry(7000, 3500).rotateX(-Math.PI / 2).translate(0, 0, -1750), m = new THREE.Mesh(g, tanahM); m.receiveShadow = true; scene.add(skip(m)); }

// the soil on the cut plane
const soil = foto(tex.lumpur, { size: 5, second: 27, bump: 1.1, rough: 0.92, extra: `
  vec2 q = oP.xy; float lum = dot(diffuseColor.rgb, vec3(.3, .6, .1)) * 3.2, w1 = n_f(vec2(q.x * .03, 1.)) - .5, w2 = n_f(vec2(q.x * .11, 9.)) - .5, w3 = n_f(vec2(q.x * .6, 5.)) - .5; float y = q.y - 3. * w1 - 1.1 * w2 - .25 * w3; float gr = n_f(q * vec2(.8, 2.4)), fi = n_f(q * vec2(4., 11.));
  vec3 c = vec3(.085, .06, .035); c = mix(c, vec3(.42, .27, .135), smoothstep(-.55, -.8, q.y)); c = mix(c, vec3(.255, .150, .072), smoothstep(-3.2, -3.5, y)); c = mix(c, vec3(.56, .33, .145), smoothstep(-8.0, -8.2, y)); c = mix(c, vec3(.27, .098, .042), smoothstep(-9.6, -9.9, y)); c = mix(c, vec3(.205, .215, .225), smoothstep(-14.6, -14.9, y)); c = mix(c, vec3(.17, .15, .145), smoothstep(-24., -24.5, y));
  c *= (.62 + .5 * gr + .28 * fi) * mix(1., lum, .55); vec2 i2 = floor(q / .9), p2 = fract(q / .9) - .5; float rn = n_h(i2 + 3.); vec2 o2 = (vec2(n_h(i2 + 11.), n_h(i2 + 23.)) - .5) * .6, e2 = (p2 - o2) * vec2(1., 1.6 + rn); float sz = .05 + .13 * n_h(i2 + 31.), st = step(.78, rn) * smoothstep(sz, sz * .75, length(e2)); c = mix(c, mix(vec3(.12, .09, .07), vec3(.55, .47, .36), n_h(i2 + 41.)) * (.7 + .6 * smoothstep(-sz, sz, e2.y)), st);
  diffuseColor.rgb = c * 1.15;` });
for (const [x0, x1, y0, y1] of [[-400, -BX, -90, 0], [BX, 400, -90, 0], [-BX, BX, -90, BASE - 0.5]]) { const m = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, y1 - y0).translate((x0 + x1) / 2, (y0 + y1) / 2, 0), soil); scene.add(skip(m)); }

// the city behind
const r = random(11), H = ['#5f7f92', '#6f8790', '#4f6f86', '#8a949a', '#54707a'], F = ['#d8cdb8', '#c9d2d4', '#d9b9a0', '#cfd3c2'];
for (let i = 0; i < 58; i++) { const far = r() ** 0.8, z = -mix(90, 760, far), x = (r() - 0.5) * 2 * mix(150, 560, far); if (Math.abs(x) < 26 && z > -150) continue; const k = r() > 0.5, h = k ? mix(60, 190, r()) : mix(36, 110, r()); const b = bangunan(mix(18, 34, r()), mix(16, 26, r()), h, { style: k ? 'kaca' : 'pangsa', hex: (k ? H : F)[Math.floor(r() * (k ? 5 : 4))], seed: i + 2, malam: true }); b.position.set(x, 0, z); scene.add(skip(b)); }
for (let i = 0; i < 8; i++) { const b = teres(6, { seed: i + 1 }); b.position.set(-150 + i * 43, 0, -52); if (Math.abs(b.position.x) < 21) continue; scene.add(skip(b)); }
const S = []; for (let i = 0; i < 1100; i++) { const z = -[6, 15.5, 38, 64 + r() * 420][i % 4] - r() * 3, x = (r() - 0.5) * (i % 4 === 3 ? 800 : 300); if (Math.abs(x) < 21 && z > -20) continue; S.push([x, -0.2, z, mix(5, 11, r()), Math.floor(r() * 3), r(), 0]); } hutan(pokok, S.sort((a, b) => a[2] - b[2]), { gain: 1.15 });

/** 0 = three in the morning, 1 = a bright day (the same moonlit sky, turned up: a moonlit sky has the colours of a day sky). */
const malamS = { sun: new THREE.Color('#a9c4ff'), hari: new THREE.Color('#fff0d8') };
export const siang = (k) => { sky.material.uniforms.gain.value = mix(0.09, 3.4, k); sun.intensity = mix(0.35, 3.6, k); sun.color.copy(malamS.sun).lerp(malamS.hari, k); scene.environmentIntensity = mix(0.38, 3.0, k); malamU.value = 1 - k; };
