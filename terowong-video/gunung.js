// The land: a Titiwangsa mountain shaped from real height data, its rainforest, the hotels on top, and the rock inside it when it is cut open at z = zc.
// 1 unit = 1 m for the tunnel, the train and the machine. The mountain is a small model: 110 units = the 750 m of rock above the tunnel. Merdeka 118 stands at that same mountain scale.
import {
  THREE, world, daratan, hutan, foto, fotoSet, fotoSky, fotoHeights, fotoTrees, paint, put, Parts, move, boxG, tubeG, crease, pit, mist, camera, random, noise, layered, mix, clamp, ramp, scene,
} from 'dron';
export const AZ = -1.75;            // axis of the tunnel: a little behind the cut, so the whole train sits inside the opened tube
export const R = 4.5, RAIL = -2.6, LEFT = -138, RIGHT = 150, SURFACE = 105.5, TOWER = 110 * 678.9 / 750, VALLEY = -11.6;
export const RAMP = { x0: -131, y0: 7, x1: -40, y1: 48.5, z: -4.2 };                      // the climb that never works
export const rampY = (x) => mix(RAMP.y0, RAMP.y1, (x - RAMP.x0) / (RAMP.x1 - RAMP.x0));
export const f = (x) => x.toFixed(4);
const at = 'assets/tex/';
const [tex, langit, gunung, rabung, pokok] = await Promise.all([fotoSet({ granit: at + 'granit', tanah: at + 'tanah', kerikil: at + 'kerikil', konkrit: at + 'konkrit' }), fotoSky(at + 'langit.jpg'), fotoHeights(at + 'gunung.png', 0, 2000), fotoHeights(at + 'rabung.png', -700, 700), fotoTrees(at + 'pokok')]);
export { tex };
camera.near = 1.2; camera.updateProjectionMatrix();

// ---------------------------------------------------------------- shape of the land
const HOTEL = [22, -34];
const rel = (x, z) => rabung(0.44 + x / 2300, 0.41 + z / 2300), big = (x, z) => gunung(0.44 + x / 2300, 0.41 + z / 2300);
function raw(x, z) {
  const d = x - 6 - 16 * Math.sin(z / 95) * ramp(Math.abs(z), 0, 90), L = d < 0 ? 168 : 163, p = clamp(1 - Math.abs(d) / L), s = p * p * (3 - 2 * p), k = mix(p, s, 0.62);
  const tall = 104 + 34 * (layered(z / 150 + 3.1, 1.7) - 0.45) * ramp(Math.abs(z), 40, 160), mask = 4 * k * (1 - k);
  let y = -3.2 + tall * k + rel(x, z) * 0.13 * mask + (0.55 - Math.abs(2 * layered(x / 62 + 2, z / 74) - 1) * 2.2) * 24 * mask * ramp(Math.hypot(x, z * 0.8), 14, 60) + (layered(x / 34 + 2, z / 34) - 0.45) * 12 * mask + (noise(x / 9, z / 9) - 0.5) * 2.6 * Math.min(1, mask * 2);
  // the far country: ridge after ridge, from the same height data
  const far = ramp(Math.abs(d), 300, 620); if (far > 0) y += far * (4 + Math.max(0, big(x * 1.15, z * 1.15) - 380) * 0.075 + 46 * layered(x / 170, z / 170) ** 1.5 + rel(x * 1.7, z * 1.7) * 0.05);
  return y;
}
const lift = SURFACE - raw(0, 0), padY = raw(...HOTEL) + lift * Math.exp(-(HOTEL[0] ** 2 + HOTEL[1] ** 2) / 3600);
export function tanah(x, z) {
  let y = raw(x, z) + lift * Math.exp(-(x * x + z * z) / 3600);
  y = mix(padY + 0.5, y, ramp(Math.hypot((x - HOTEL[0]) / 1.25, z - HOTEL[1]), 17, 31));
  if (x < -30 && x > -170) { const k = ramp(Math.abs(z - RAMP.z - 1), z < RAMP.z ? 30 : 11, 5) * ramp(x, -150, -134) * (1 - ramp(x, -39, -30)); y = mix(y, rampY(x) - 0.75, k); }
  const side = x > 0 ? ramp(z, -31, -21) * (1 - ramp(z, 62, 80)) : ramp(Math.abs(z + 7), 24, 14);                                           // level ground outside both ends of the tunnel
  if (x > RIGHT) y = mix(y, -3.2, Math.max(side, ramp(x, 176, 196)) * ramp(x, RIGHT, RIGHT + 0.6)); if (x < LEFT) y = mix(y, -3.2, Math.max(side, 0) * ramp(x, LEFT, LEFT - 0.6));
  if (x > 160 && x < 420) y += (VALLEY + 3.2 + (layered(x / 40, z / 40) - 0.45) * 2.4 * ramp(Math.abs(z + 2), 14, 40)) * ramp(x, 163, 190) * (1 - ramp(x, 330, 420));
  return y;
}
// how much forest grows at a point: 0 none .. 1 full
const woods = (x, z) => {
  if (Math.hypot((x - HOTEL[0]) / 1.3, z - HOTEL[1]) < 15.5) return 0;
  if (x < LEFT + 1.5 && Math.abs(z + 7) < 17) return 0; if (x > RIGHT - 1.5 && x < 176 && z > -25 && z < 66) return 0;
  if (x > 168 && x < 345 && z > -175 && z < 90) return 0.05 + 0.6 * ramp(layered(x / 28 + 5, z / 28), 0.52, 0.7) * ramp(Math.abs(z + 2), 16, 30);
  return 1;
};

world({ ground: tanah, water: false, terrain: false, shadowReach: 78, mood: { top: '#2f6fb4', mid: '#6ba3d2', low: '#cfdde6', haze: '#bccfdc', sun: '#ffdcae', power: 5.2, dir: [-0.74, 0.56, 0.52], env: 0.62, exposure: 1.1, sky: { map: langit, sunAt: 0.595, gain: 0.62 } } });
scene.fog = new THREE.Fog('#b4cadb', 210, 1750);
Object.assign(mist, { amount: 0.02, top: 34, fall: 34, size: 95, near: 70, reach: 1500 }); mist.color.set('#d9e4ec');

// ---------------------------------------------------------------- ground surface
const BARE = new THREE.Color('#8a6a48'), GREEN = new THREE.Color('#6f8a3c'), DEEP = new THREE.Color('#1c2c14'), PADI = new THREE.Color('#93a848'), tmp = new THREE.Color();
const land = foto(tex.tanah, { size: 7, second: 31, bump: 0.8, rough: 0.96, vertexColors: true, cut: true, gain: 3.1, envMapIntensity: 0.7,
  extra: `float gd = length(vViewPosition), green = smoothstep(.0, .12, vColor.g - vColor.r); vec3 own = vColor * (.62 + .5 * n_f(wP.xz * .35) + .35 * n_f(wP.xz * 2.7));
    diffuseColor.rgb = mix(vec3(dot(diffuseColor.rgb, vec3(.33))), diffuseColor.rgb, .58) * .86; if (wP.x > 144. && wP.x < 153. && wP.y > -3.12 && (length(vec2(wP.y, wP.z - (-1.75))) < 4.35 || length(vec2(wP.y, wP.z - (-1.75) + 14.)) < 4.35)) discard;
    diffuseColor.rgb = mix(diffuseColor.rgb, own * .92, clamp(green * 1.2, 0., 1.)); float cr = n_v(wP.xz * .16) * .6 + n_v(wP.xz * .41) * .4; float far = smoothstep(260., 620., gd) * green; diffuseColor.rgb *= mix(1., .55 + .95 * cr, far); fBent *= 1. - far;` });
daratan(tanah, [[-2000, -440, 32], [-440, -200, 6], [-200, 300, 1.7], [300, 480, 6], [480, 2000, 32]], [[-2900, -760, 34], [-760, -220, 8], [-220, -60, 3.2], [-60, 0, 1.5], [0, 15, 1.5], [15, 240, 4], [240, 760, 20]], land, (x, y, z, slope, c) => {
  const w = woods(x, z), r = Math.hypot(x - HOTEL[0], z - HOTEL[1]); c.copy(BARE);
  if (w > 0.9) c.copy(DEEP).lerp(tmp.set('#33491f'), noise(x / 11, z / 11)); else if (x > 150) c.copy(GREEN).lerp(PADI, ramp(layered(x / 45, z / 45 + 4), 0.45, 0.6)).lerp(BARE, ramp(Math.abs(z + 7), 15, 7) * (1 - ramp(x, 172, 196)) + ramp(slope, 0.25, 0.5));
  if (x < -20 && x > -160 && z < 4 && z > -36) c.lerp(tmp.set('#6b4a30'), ramp(slope, 0.42, 0.6) * 0.8);
  if (x > RIGHT - 1 && x < 180 && z > -25 && z < 66) c.lerp(tmp.set('#9a8a70'), 1 - ramp(x, 168, 180));
  if (r < 24) c.lerp(tmp.set('#7d7a6c'), 0.5);
}).userData.stay = true;

// ---------------------------------------------------------------- rainforest from photographed trees
export const clearRamp = { value: 0 };
{ const r = random(41), S = [], add = (x0, x1, z0, z1, step, lo, hi, skip = () => false) => { for (let x = x0; x < x1; x += step) for (let z = z0; z < z1; z += step) {
    const a = x + r() * step, b = z + r() * step, k = r(), kind = r(), tint = r(), s = mix(lo, hi, r() ** 1.8); if (skip(a, b) || k > woods(a, b)) continue; const y = tanah(a, b), e = Math.abs(tanah(a + 1.5, b) - y) + Math.abs(tanah(a, b + 1.5) - y); if (e > 8.5) continue;
    const onRamp = a > -138 && a < -30 && b > RAMP.z - 4.6 && b < 5 ? 1 : 0, sp = kind < 0.14 ? 0 : kind < 0.44 ? 1 : 2, valley = a > 168 && a < 345 ? 1.5 : 1;
    S.push([a, y - 0.5, b, s * valley * (sp === 0 ? 1.3 : sp === 1 ? 0.95 : 1), sp, clamp(tint * 0.55 + 0.45 * noise(a / 26, b / 26)), onRamp]); } };
  add(-215, 215, -200, 170, 3.05, 3.9, 6.6); add(215, 360, -190, 110, 4.4, 4, 7);
  const near = (x, z) => x > -215 && x < 360 && z > -200; add(-700, 760, -760, 130, 7.6, 8, 12, near);
  S.sort((a, b) => b[2] - a[2]); hutan(pokok, S, { hide: clearRamp, gain: 2.0 }); }

// ---------------------------------------------------------------- the inside of the mountain
const NX = 1400, NZ = 128, X0 = -420, X1 = 480, Z1 = 230; let heightMap;
{ const a = new Float32Array(NX * NZ); for (let j = 0; j < NZ; j++) for (let i = 0; i < NX; i++) a[j * NX + i] = tanah(mix(X0, X1, i / (NX - 1)), mix(0, Z1, j / (NZ - 1))); const h = new Uint16Array(a.length); a.forEach((v, i) => { h[i] = THREE.DataUtils.toHalfFloat(v); });
  heightMap = new THREE.DataTexture(h, NX, NZ, THREE.RedFormat, THREE.HalfFloatType); heightMap.magFilter = heightMap.minFilter = THREE.LinearFilter; heightMap.needsUpdate = true; }
export const rock = { heightMap: { value: heightMap }, face: { value: RIGHT + 1 }, hot: { value: new THREE.Vector4(0, 0, 1, 0) }, wet: { value: 0 }, glow: { value: 0 }, dark: { value: 0 }, near: { value: 0 }, clock: { value: 0 } };   // face: the tunnel is open for x < face. hot: x, y, radius, strength of the red flash
const BORE = `float bz = wP.z - (${f(AZ)}); if (abs(bz) < ${f(R)} && abs(wP.y) < sqrt(${f(R * R)} - bz * bz) && wP.x < min(face, ${f(RIGHT)}) && wP.x > ${f(LEFT)}) discard;`;
const wall = foto(tex.granit, { world: true, size: 21, second: 64, bump: 1.25, rough: 0.92, uniforms: rock, envMapIntensity: 0.85, extraPars: 'uniform sampler2D heightMap; uniform float face, wet, glow, dark, near, clock; uniform vec4 hot;', extra: `
  float top = texture2D(heightMap, vec2((wP.x - ${f(X0)}) / ${f(X1 - X0)}, wP.z / ${f(Z1)})).r; float dp = top - wP.y; if (dp < -.4) discard; ${BORE}
  vec2 p = wP.xy; float g = n_f(p * .55), g2 = n_f(p * .09 + 4.);
  vec3 c = mix(vec3(dot(diffuseColor.rgb, vec3(.33))), diffuseColor.rgb, .22) * mix(vec3(.94, .97, 1.02), vec3(.80, .91, 1.07), smoothstep(.35, .65, g2)) * (.70 + .66 * g2);
  vec2 q = p + 5. * vec2(n_v(p * .07), n_v(p * .07 + 9.)); float j1 = abs(fract(q.x * .052 + q.y * .021) - .5), j2 = abs(fract(q.y * .047 - q.x * .012) - .5); float joint = max(smoothstep(.022, .002, j1) * smoothstep(.35, .6, n_v(p * .11)), smoothstep(.02, .002, j2) * smoothstep(.35, .6, n_v(p * .1 + 5.))); c *= 1. - .5 * joint;
  // tropical weathering: topsoil, red laterite, then rounded boulders before the fresh granite
  float deep = 7. + 5. * n_v(vec2(p.x * .045, 2.)) + 2.5 * (n_v(vec2(p.x * .2, 6.)) - .5); vec2 bc = vec2(p.x * .34, dp * .42), bi = floor(bc), bf = fract(bc) - .5; float cs = n_h(bi + 3.), stone = smoothstep(.02, -.05, length((bf - (vec2(n_h(bi), n_h(bi + 7.)) - .5) * .4) * vec2(1., 1.25)) - (.12 + .26 * cs) * smoothstep(1.5, deep, dp));
  vec3 soil = mix(vec3(.29, .15, .08), vec3(.38, .28, .19), smoothstep(1., deep, dp + 2. * g)) * (.55 + .75 * g) * (.8 + .4 * n_f(p * 2.3)); soil = mix(vec3(.10, .07, .045) * (.7 + .6 * g), soil, smoothstep(.5, 1.3, dp + .5 * g)); soil = mix(soil, c * vec3(1.05, .96, .86), stone);
  c = mix(soil, c, smoothstep(deep - .5, deep + .6, dp + 1.6 * (g - .5)));
  c *= mix(1., .62, wet * smoothstep(.42, .6, n_f(vec2(p.x * .5, p.y * .08))));
  float rim = length(vec2(max(0., wP.x - face), wP.y)) - ${f(R)}; c *= mix(1., .55, smoothstep(1.1, .0, rim) * step(wP.x, face + 1.) * .8);
  float heat = hot.w * smoothstep(hot.z, hot.z * .25, length((p - hot.xy) * vec2(.8, 1.))); float cr = smoothstep(.055, .0, abs(n_v(p * .55 + 2.) - .5)) + smoothstep(.05, .0, abs(n_v(p * 1.3 + 7.) - .5)) * .7; vec3 fire = vec3(1., .09, .035) * heat * (.20 + .85 * cr); 
  float line = exp(-max(0., rim) * .35) * glow * step(wP.x, face + 1.); totalEmissiveRadiance += c * vec3(1., .78, .5) * line * .55 + fire;
  c *= mix(1., mix(.62, .26, smoothstep(5., 26., abs(p.y))), near) * mix(1., .3, smoothstep(-8., -70., p.y)) * (.8 + .4 * n_v(p * .021 + 11.)); diffuseColor.rgb = c * (1. - dark);` });
export const section = put(new THREE.Mesh(new THREE.PlaneGeometry(X1 - X0, 960).translate((X0 + X1) / 2, -330, 0), wall)); section.castShadow = false; section.userData.skip = true;
/** Haze and mist start behind the subject, however far the drone is. */
export const air = (d) => { scene.fog.near = 150 + d * 1.15; scene.fog.far = 1650 + d * 1.4; mist.near = 40 + d * 0.8; };
/** Slice the mountain at z = zc (230 = whole). */
export const slice = (zc) => { pit.min.value.set(-900, -400, zc); pit.max.value.set(900, 899, 900); section.position.z = zc + 0.02; section.visible = zc < Z1 - 1; pit.floor = -300; };

// ---------------------------------------------------------------- hotels and cable car on the peak
const facade = (hex, warm = 0.12) => paint(hex, { skin: 'plaster', rough: 0.7, emissive: '#ffffff', extraPars: '', extra: `vec3 an = abs(oN); float hx = an.x > an.z ? oP.z : oP.x; vec2 cell = vec2(hx / .42, oP.y / .46), id = floor(cell), q = abs(fract(cell) - .5); float side = step(an.y, .5), win = smoothstep(.36, .33, q.x) * smoothstep(.31, .28, q.y) * side; float n = n_h(id + floor(oN.xz * 3.)); diffuseColor.rgb = mix(diffuseColor.rgb * (1. - .22 * smoothstep(.40, .47, q.y) * side), vec3(.07, .10, .13) * (.6 + .8 * n), win); totalEmissiveRadiance = vec3(1., .74, .4) * win * step(1. - ${warm.toFixed(2)}, n) * .9;`, extraRough: 'roughnessFactor = mix(roughnessFactor, .12, win);' });
{ const p = new Parts(), [hx, hz] = HOTEL, y = padY + 0.2, A = facade('#e6dfcf'), B = facade('#d9b99a'), C = facade('#c9d3d6'), D = facade('#e9e6de', 0.2), cap = paint('#cfcabd', { skin: 'plaster', rough: 0.85 }), dark = paint('#3a4046', { rough: 0.5 }), green = paint('#3f6f63', { rough: 0.6 });
  const slab = (x, z, w, h, d, ry, m, steps = 1) => p.at(move(x, 0, z, ry), () => { for (let i = 0; i < steps; i++) { const ww = w / steps, hh = h - Math.abs(i - (steps - 1) / 2) * 2.2; p.add(boxG(ww - 0.05, hh, d), m, move(-w / 2 + ww * (i + 0.5), 0, (i % 2) * 0.7)).add(boxG(ww + 0.1, 0.3, d + 0.25), cap, move(-w / 2 + ww * (i + 0.5), hh, (i % 2) * 0.7)).add(boxG(ww * 0.4, 0.9, d * 0.5), cap, move(-w / 2 + ww * (i + 0.5), hh, (i % 2) * 0.7)); } });
  slab(-9, 1, 15, 17.5, 3.4, 0.12, A, 3); slab(8, -3, 14, 21, 3.5, -0.2, B, 3); slab(19, 5, 9, 13, 3.2, -0.55, C, 2); slab(-20, 7, 7, 10.5, 3, 0.6, D, 2); slab(1, 7.5, 24, 3.6, 8, 0, D, 4);
  for (let i = 0; i < 5; i++) p.add(tubeG(1.5, 1.5, 0.5, 24), green, move(-8 + i * 4.2, 3.6, 9.5)); p.add(tubeG(2.6, 2.6, 5.2, 28), facade('#dfe6e8', 0.3), move(13.8, 0, 8.5)).add(tubeG(3, 0.4, 1.6, 28), green, move(13.8, 5.2, 8.5)); for (const [x, h] of [[-9, 22.5], [8, 26]]) p.add(tubeG(0.09, 0.04, 5, 6), dark, move(x, h - 4.6, x < 0 ? 1 : -3));
  put(p.build(), hx, y, hz); }
export const cable = (() => { const A = [HOTEL[0] + 9, padY + 4, HOTEL[1] + 13], B = [92, tanah(92, 58) + 9, 58], steel = paint('#c9cfd2', { rough: 0.4, metal: 0.5 }), dark = paint('#2a2f34', { rough: 0.5 }), red = paint('#e8ebec', { rough: 0.25, metal: 0.2 }), glass = paint('#1b2830', { rough: 0.08, metal: 0.3 }), T = [0, 0.34, 0.68, 1], P = T.map((k) => { const x = mix(A[0], B[0], k), z = mix(A[2], B[2], k); return [x, k === 0 ? A[1] : tanah(x, z) + 10, z]; });
  const on = (u) => { let i = 0; while (i < 2 && u > T[i + 1]) i++; const k = (u - T[i]) / (T[i + 1] - T[i]); return [0, 1, 2].map((c) => mix(P[i][c], P[i + 1][c], k) - (c === 1 ? 4 * k * (1 - k) * 2.2 : 0)); };
  const p = new Parts(), side = [0.5, -0.5].map((s) => [s * 1.6, s * 1.6]); for (const [dx, dz] of side) for (let i = 0; i < 48; i++) { const a = on(i / 48), b = on((i + 1) / 48); p.rod([a[0] + dx, a[1], a[2] - dz], [b[0] + dx, b[1], b[2] - dz], 0.07, dark); }
  P.slice(1).forEach(([x, y, z]) => { const g = tanah(x, z); p.add(tubeG(0.55, 0.3, y - g + 1.2, 10), steel, move(x, g - 1, z)); p.rod([x - 1.4, y + 0.2, z + 1.4], [x + 1.4, y + 0.2, z - 1.4], 0.32, steel); }); put(p.build());
  const cars = Array.from({ length: 12 }, () => { const q = new Parts(); q.add(new THREE.CapsuleGeometry(0.62, 0.5, 6, 16).scale(1, 1, 0.9), red, move(0, -1.9, 0)).add(boxG(1.29, 0.62, 0.9), glass, move(0, -2.05, 0)).add(boxG(0.8, 0.62, 1.16), glass, move(0, -2.05, 0)); q.rod([0, -1.1, 0], [0, 0, 0], 0.09, dark); return put(q.build()); });
  const L = Math.atan2(B[0] - A[0], B[2] - A[2]); return { set: (turns) => cars.forEach((o, i) => { const u = (i / cars.length + turns) % 1, k = u < 0.5 ? u * 2 : 2 - u * 2, s = u < 0.5 ? 0 : 1, [x, y, z] = on(clamp(k, 0.001, 0.999)); o.position.set(x + side[s][0], y, z - side[s][1]); o.rotation.y = L; }) }; })();
