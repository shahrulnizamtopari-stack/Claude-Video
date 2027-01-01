// PHOTO MATERIALS: photographed rock, soil and concrete, photographed trees, real terrain heights and a photographed sky.
// Use it when the user wants a film to look as real as possible (first used in terowong-video). Everything must be loaded before the world is built:
//   const tex = await fotoSet({ granit: 'assets/tex/granit', ... });       each name = <file>_c.jpg (colour) + <file>_n.jpg (normal x, y, roughness)
// Pictures are CC0 (Poly Haven); see terowong-video/SUMBER.md for where each one comes from.
import * as THREE from 'three';
import { surface, scene, pit, W, hazeU, HAZE_GLSL } from './look.js';
import { mix } from './maths.js';

const loader = new THREE.TextureLoader();
const load = async (url, srgb, { repeat = true, mip = true, aniso = 4 } = {}) => {
  const t = await loader.loadAsync(url); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
  if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping; if (mip) t.anisotropy = aniso; else { t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; }
  return t;
};
export const fotoSet = async (names) => Object.fromEntries(await Promise.all(Object.entries(names).map(async ([k, p]) => { const [c, n] = await Promise.all([load(`/${p}_c.jpg`, true), load(`/${p}_n.jpg`, false)]); return [k, { c, n }]; })));
export const fotoSky = (path) => load(`/${path}`, false, { mip: false });
/** Heights from a picture whose red and green hold a 16-bit number. Returns h(u, v), smooth, u and v in 0..1 (mirrored outside). */
export async function fotoHeights(path, lo, hi) {
  const img = await loader.loadAsync(`/${path}`), c = document.createElement('canvas'), w = c.width = img.image.width, h = c.height = img.image.height, g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(img.image, 0, 0);
  const d = g.getImageData(0, 0, w, h).data, a = new Float32Array(w * h); for (let i = 0; i < a.length; i++) a[i] = lo + (hi - lo) * (d[i * 4] * 256 + d[i * 4 + 1]) / 65535;
  const fold = (x, n) => { x = Math.abs(x) % (2 * n - 2); return x < n ? x : 2 * n - 2 - x; }, at = (x, y) => a[fold(y, h) * w + fold(x, w)], cub = (p, q, r, s, k) => q + 0.5 * k * (r - p + k * (2 * p - 5 * q + 4 * r - s + k * (3 * (q - r) + s - p)));
  return (u, v) => { const x = u * (w - 1), y = v * (h - 1), i = Math.floor(x), j = Math.floor(y), k = x - i, row = (n) => cub(at(i - 1, n), at(i, n), at(i + 1, n), at(i + 2, n), k); return cub(row(j - 1), row(j), row(j + 1), row(j + 2), y - j); };
}

export const FOTO_GLSL = `
  uniform sampler2D ftC, ftN;
  // one photograph laid on from three sides; w = weights, returns colour, and the bent normal in o
  vec3 ftPick(sampler2D c, sampler2D n, vec3 p, vec3 w, vec3 N, inout vec3 bent, inout float rough){
    vec3 col = vec3(0.), b = vec3(0.); float r = 0.;
    if (w.x > .02) { vec2 q = p.zy; vec3 m = texture2D(n, q).rgb; col += texture2D(c, q).rgb * w.x; b += vec3(0., m.g - .5, m.r - .5) * w.x; r += m.b * w.x; }
    if (w.y > .02) { vec2 q = p.xz; vec3 m = texture2D(n, q).rgb; col += texture2D(c, q).rgb * w.y; b += vec3(m.r - .5, 0., .5 - m.g) * w.y; r += m.b * w.y; }
    if (w.z > .02) { vec2 q = p.xy; vec3 m = texture2D(n, q).rgb; col += texture2D(c, q).rgb * w.z; b += vec3(m.r - .5, m.g - .5, 0.) * w.z; r += m.b * w.z; }
    bent += b; rough = r; return col; }
  vec3 ftW(vec3 n){ vec3 w = pow(abs(n), vec3(5.)); return w / (w.x + w.y + w.z); }`;
/** A photographed surface. size: how many units one picture covers; bump: strength of its relief; world: true = pattern stays still while the object moves; second: size of a larger layer that hides the repeat.
 *  extra (GLSL) may change diffuseColor afterwards, fRough and fBent, as in surface(). */
export function foto(tex, { hex = '#ffffff', size = 6, bump = 1, world = false, second = 0, gain = 1, extra = '', extraPars = '', uniforms = {}, ...rest } = {}) {
  const P = world ? 'wP' : 'oP';
  return surface(hex, { ...rest, basis: true, uniforms: { ftC: { value: tex.c }, ftN: { value: tex.n }, ...uniforms }, extraPars: `${FOTO_GLSL} ${extraPars}`,
    extra: `vec3 fBent = vec3(0.); float fRough = .9; vec3 fw = ftW(oN), fc = ftPick(ftC, ftN, ${P} / ${size.toFixed(3)}, fw, oN, fBent, fRough);
      ${second ? `{ vec3 b2 = vec3(0.); float r2; vec3 c2 = ftPick(ftC, ftN, ${P} / ${second.toFixed(3)} + .37, fw, oN, b2, r2); float k2 = .5; fc = mix(fc, c2, k2) ; fBent = fBent * .7 + b2 * .6; }` : ''}
      diffuseColor.rgb *= fc * ${gain.toFixed(3)}; ${extra}`,
    extraRough: 'roughnessFactor = clamp(roughnessFactor * mix(.75, 1.15, fRough), .05, 1.);',
    extraNormal: `{ vec3 nb = normalize(oN + fBent * ${(bump * 1.7).toFixed(3)}); vec3 vb = normalize(oM * nb); normal = normalize(${rest.side !== undefined && rest.side !== THREE.FrontSide ? 'gl_FrontFacing ? vb : -vb' : 'vb'}); } ${rest.extraNormal ?? ''}` });
}

// ---------------------------------------------------------------- photographed trees
const SPECIES = 3, ROWS = 9, COLS = 8;
export const fotoTrees = async (path) => { const o = { repeat: false, aniso: 2 }; const [c, n] = await Promise.all([load(`/${path}_warna.jpg`, true, o), load(`/${path}_arah.jpg`, false, o)]); return { c, n }; };
/** Trees made of photographs taken from 24 sides; each always turns to the camera. spots: [[x, y, z, size, kind 0..2, tint 0..1, flag], ...]; y = foot of the tree, size = its height.
 *  hide: { value: 0..1 } shrinks the flagged trees. Trees inside the opened ground (pit) disappear by themselves. */
export function hutan(atlas, spots, { hide = { value: 0 }, shadow = true, gain = 1, tone = '#ffffff' } = {}) {
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
  const a = new Float32Array(spots.length * 4), b = new Float32Array(spots.length * 4), FOOT = [0.971, 0.838, 0.708], R = [0.515, 0.53, 0.6];   // foot of the trunk below the middle of the picture; half size of the picture for a tree 1 high
  spots.forEach(([x, y, z, s, kind = 0, tint = 0.5, flag = 0], i) => { const k = Math.floor(kind); a.set([x, y + s * R[k] * FOOT[k], z, s * R[k]], i * 4); b.set([k, (i * 7 + Math.floor(x * 13 + z * 7)) & 7, tint, flag], i * 4); });
  g.setAttribute('spot', new THREE.InstancedBufferAttribute(a, 4)); g.setAttribute('kind', new THREE.InstancedBufferAttribute(b, 4)); g.instanceCount = spots.length;
  const HEAD = `attribute vec4 spot, kind; uniform float hide; uniform vec3 pitMin, pitMax; varying vec2 tu; varying float tRow, tMix, tTint, tUp;`;
  // picture row from the height of the eye: 8, 34 and 62 degrees were photographed
  const PLACE = `vec3 back = vec3(viewMatrix[0][2], viewMatrix[1][2], viewMatrix[2][2]); if (projectionMatrix[2][3] < -.5) back = normalize(cameraPosition - spot.xyz);
    float el = clamp((degrees(asin(clamp(back.y, -1., 1.))) - 8.) / 27., 0., 1.999); float row = floor(el); tMix = smoothstep(.25, .75, el - row); if (row > 1.5) { row = 1.; tMix = 1.; }
    vec3 rt = normalize(cross(vec3(0., 1., 0.), back) + vec3(1e-5, 0., 0.)), up = cross(back, rt); float big = spot.w * (1. - hide * kind.w);
    if (all(greaterThan(spot.xyz, pitMin)) && all(lessThan(spot.xyz, pitMax))) big = 0.;
    tu = vec2((kind.y + position.x * .5 + .5) / ${COLS}., (position.y * .5 + .5) / ${ROWS}.); tRow = kind.x * 3. + row; tTint = kind.z; tUp = position.y;
    vec3 at = spot.xyz + (rt * position.x + up * position.y) * big;`;
  const LOOK = `uniform sampler2D tC, tN; varying vec2 tu; varying float tRow, tMix, tTint, tUp; vec2 cell(float r){ return vec2(tu.x, tu.y + (${ROWS - 1}. - r) / ${ROWS}.); }`;
  const u = { hide, pitMin: pit.min, pitMax: pit.max, tC: { value: atlas.c }, tN: { value: atlas.n } };
  const m = new THREE.MeshStandardMaterial({ color: tone, roughness: 0.78, metalness: 0, alphaToCoverage: true, envMapIntensity: 0.9 });
  m.onBeforeCompile = (s) => {
    const haze = hazeU.hazeMap.value !== null; Object.assign(s.uniforms, u, haze ? hazeU : {});
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\n${HEAD}`).replace('#include <beginnormal_vertex>', `${PLACE} vec3 objectNormal = vec3(0., 1., 0.);`).replace('#include <begin_vertex>', 'vec3 transformed = at;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\n${LOOK} ${haze ? HAZE_GLSL : ''}`).replace('#include <fog_fragment>', haze ? 'gl_FragColor.rgb = hazed(gl_FragColor.rgb, -vViewPosition);' : '#include <fog_fragment>')
      .replace('#include <color_fragment>', `vec2 q0 = cell(tRow), q1 = cell(tRow + 1.); vec4 n0 = texture2D(tN, q0), n1 = texture2D(tN, q1); vec3 tn = mix(n0.rgb, n1.rgb, tMix); float al = tn.b; al = clamp((al - .42) / max(fwidth(al), .02) + .5, 0., 1.); if (al < .04) discard; diffuseColor.a = al;
        vec3 leaf = mix(texture2D(tC, q0).rgb, texture2D(tC, q1).rgb, tMix); float lm = dot(leaf, vec3(.3, .6, .1)); vec3 warm = mix(leaf, vec3(lm), .25) * vec3(1.02, 1.14, .5), cool = mix(leaf, vec3(lm), .3) * vec3(.46, .92, .52); leaf = mix(cool, warm, tTint) * (.72 + .5 * fract(tTint * 7.31)); diffuseColor.rgb *= leaf * ${gain.toFixed(2)};`)
      .replace('#include <normal_fragment_maps>', 'vec2 nxy = tn.rg * 2. - 1.; normal = normalize(vec3(nxy, sqrt(max(1. - dot(nxy, nxy), .04))) + vec3(0., .12, 0.));')
      .replace('#include <opaque_fragment>', 'outgoingLight += diffuseColor.rgb * vec3(.55, .62, .22) * .1 * (1. - tn.b * .5); gl_FragColor = vec4(outgoingLight, diffuseColor.a);');
  };
  const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.receiveShadow = true; mesh.castShadow = shadow; mesh.userData.skip = true; mesh.raycast = () => {};
  mesh.customDepthMaterial = new THREE.ShaderMaterial({ uniforms: { ...u, ...{} }, side: THREE.DoubleSide, vertexShader: `${HEAD} void main(){ ${PLACE} gl_Position = projectionMatrix * viewMatrix * vec4(at - back * big * .35, 1.); }`,
    fragmentShader: `#include <packing>\n${LOOK} void main(){ float al = mix(texture2D(tN, cell(tRow)).b, texture2D(tN, cell(tRow + 1.)).b, tMix); if (al < .4) discard; gl_FragColor = packDepthToRGBA(gl_FragCoord.z); }` });
  scene.add(mesh); return mesh;
}

/** Land from a height function on a grid that is fine where the story happens. xs, zs: [[from, to, step], ...] joined end to end. paint(x, y, z, slope, colour) sets the tone of each point. */
export function daratan(h, xs, zs, mat, paintAt) {
  const line = (parts) => { const o = [parts[0][0]]; for (const [a, b, d] of parts) { const n = Math.max(1, Math.round((b - a) / d)); for (let i = 1; i <= n; i++) o.push(mix(a, b, i / n)); } return o; }, X = line(xs), Z = line(zs), w = X.length, n = w * Z.length;
  const P = new Float32Array(n * 3), C = new Float32Array(n * 3), I = new Uint32Array((w - 1) * (Z.length - 1) * 6); let o = 0;
  Z.forEach((z, j) => X.forEach((x, i) => P.set([x, h(x, z), z], (j * w + i) * 3)));
  for (let j = 0; j < Z.length - 1; j++) for (let i = 0; i < w - 1; i++) { const a = j * w + i, b = a + 1, c = a + w, d = c + 1; I.set([a, c, b, b, c, d], o); o += 6; }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setIndex(new THREE.BufferAttribute(I, 1)); g.computeVertexNormals();
  const N = g.attributes.normal, c = new THREE.Color(); for (let i = 0; i < n; i++) { paintAt(P[i * 3], P[i * 3 + 1], P[i * 3 + 2], 1 - N.getY(i), c); c.toArray(C, i * 3); } g.setAttribute('color', new THREE.BufferAttribute(C, 3));
  const m = new THREE.Mesh(g, mat); m.receiveShadow = m.castShadow = true; m.frustumCulled = false;
  // the shadow of the land leaves out the part that is cut away
  m.customDepthMaterial = new THREE.ShaderMaterial({ uniforms: { pitMin: pit.min, pitMax: pit.max }, side: THREE.DoubleSide, vertexShader: 'varying vec3 wP; void main(){ vec4 w = modelMatrix * vec4(position, 1.); wP = w.xyz; vec4 v = viewMatrix * w; v.z -= .8; gl_Position = projectionMatrix * v; }',
    fragmentShader: '#include <packing>\nuniform vec3 pitMin, pitMax; varying vec3 wP; void main(){ if (all(greaterThan(wP, pitMin)) && all(lessThan(wP, pitMax))) discard; gl_FragColor = packDepthToRGBA(gl_FragCoord.z); }' });
  scene.add(m); return m;
}
