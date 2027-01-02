// Scanned furniture (Poly Haven) and people (MakeHuman), all CC0, in a small json + bin format made by alat/gltf.cjs and alat/orang.py.
// BILIK_PARS is the light inside the tower at night: some flats lit, the lobby on, the lift shaft in cold work light, and the lamp of the cabin.
import { THREE, surface, paint } from 'dron';
const loader = new THREE.TextureLoader(), texs = new Map();
const tekstur = (url, srgb, size) => { if (!url) return null; if (!texs.has(url)) texs.set(url, loader.loadAsync(url).then((t) => { t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.flipY = size === 'v0'; t.anisotropy = 4; return t; })); return texs.get(url); };
export const bilikU = { lampu: { value: 1 }, siang: { value: 0 }, bunga: { value: new THREE.Vector4(5.2, 0, -1, 0) }, kabin: { value: new THREE.Vector2(0, 1) }, lorong: { value: 1 }, aci: { value: 0.60 } };   // bunga: place and strength of the sparks; kabin: floor height and lamp of the cabin; lorong: lobby lamps; aci: work light in the shaft
/** wP = place in the world, N = normal in the world. Floors are 3.2 m apart; the walls stand at XS. Outside the tower nothing is added. */
export const BILIK_PARS = `uniform float lampu, siang, lorong, aci; uniform vec4 bunga; uniform vec2 kabin;
  float bl_h(float n){ return fract(sin(n * 12.9898) * 43758.5453); }
  vec3 bilik(vec3 p, vec3 N){
    if (abs(p.x) > 13.3 || p.z > .2 || p.z < -8.6 || p.y > 132.) return vec3(0.);
    if (p.y > 127.95) { if (p.x < 3.9 || p.x > 6.9 || p.z < -4.3) return vec3(0.); vec3 q = vec3(5.0, 130.9, -.2) - p; float q2 = dot(q, q); q /= sqrt(q2); return vec3(.95, .97, .92) * (max(dot(N, q) * .6 + .4, 0.) * 2.0 / (1. + q2 * .30) + .07); }
    float x0, x1, top = 2.9, y0, zb = -5., i;
    if (p.x > 4.08 && p.x < 6.46 && p.z > -2.5 && p.y > -10.) { float yk = p.y - kabin.x, lt = fract((p.y + .6) / 6.4) * 6.4 - 3.2; vec3 w = vec3(5.3, p.y - lt, -2.2) - p; float w2 = dot(w, w); w /= sqrt(w2);
      vec3 e = vec3(.50, .66, .88) * aci * ((.16 + .34 * max(N.z, 0.) + .16 * (1. - abs(N.y)) + .10 * max(N.y, 0.)) * exp(p.z * .32) + .55 * max(dot(N, w) * .6 + .4, 0.) / (1. + w2 * .42));
      if (step(-.02, yk) * step(yk, 2.37) * step(4.36, p.x) * step(p.x, 6.01) > .5) { vec3 Q = vec3(5.2, kabin.x + 2.2, -.9), d = Q - p; float r2 = dot(d, d); d /= sqrt(r2); e *= mix(.30, .22, kabin.y); e += vec3(1., .90, .74) * kabin.y * (max(dot(N, d) * .6 + .4, 0.) * 2.1 / (1. + r2 * .42) + .20); e += vec3(.95, .10, .04) * max(0., .45 - kabin.y) * (.9 * max(dot(N, d) * .5 + .5, 0.) / (1. + r2 * .5) + .08); }
      else e += vec3(1., .88, .70) * kabin.y * .20 * exp(-abs(yk - 1.2) * .55);
      vec3 s = bunga.xyz - p; float s2 = dot(s, s); s /= sqrt(s2); e += vec3(1., .46, .12) * bunga.w * (max(dot(N, s) * .6 + .4, 0.) * 2.6 / (.35 + s2 * 1.5)); return e; }
    if (p.y < -.2) { i = 77.; y0 = p.y < -3.8 ? -10.15 : -3.6; top = p.y < -3.8 ? 6. : 3.3; zb = -8.3; x0 = floor((p.x + 13.3) / 6.65) * 6.65 - 13.3; x1 = x0 + 6.65; }
    else { i = min(floor((p.y + .28) / 3.2), 39.); y0 = i * 3.2; x0 = p.x < -7.3 ? -12.85 : p.x < -2.7 ? -7.3 : p.x < 1.1 ? -2.7 : p.x < 4.1 ? 1.1 : 6.5; x1 = x0 < -12. ? -7.3 : x0 < -7. ? -2.7 : x0 < -2. ? 1.1 : x0 < 2. ? 4.1 : 12.9; if (x0 > -3. && x0 < -2.) zb = -2.75; }
    float rn = bl_h(i * 7. + x0 * 3.1); vec3 L = vec3((x0 + x1) * .5, y0 + top - .25, zb * .48), d = L - p; float r2 = dot(d, d); d /= sqrt(r2);
    vec3 warna = mix(vec3(1., .66, .36), vec3(1., .88, .72), bl_h(i * 3. + x0)); if (x0 > -3. && x0 < 2.) warna = vec3(1., .95, .86); if (p.y < -.2) warna = vec3(.88, 1., .95);
    float on = p.y < -.2 ? .6 : rn < .30 ? mix(.55, .95, bl_h(rn * 91.)) : rn < .40 ? .25 : .03; if (x0 > -3. && x0 < -2.) on = .55; if (x0 > 1. && x0 < 2.) on = .72 * lorong;
    float k = max(dot(N, d) * .62 + .38, 0.);
    vec3 e = warna * on * k * 2.3 / (1. + r2 * .30);
    float buka = exp(p.z * .30); e += mix(vec3(.050, .085, .175), vec3(.62, .74, .92), siang) * buka * (.60 * max(N.z, 0.) + .34 * (1. - abs(N.y)) + .44 * max(N.y, 0.) + .16) * 1.5;        // moon through the open side
    e += vec3(.16, .135, .11) * on;
    float sd = .45, a = smoothstep(-.05, sd, p.x - x0) , b = smoothstep(-.05, sd, x1 - p.x), c = smoothstep(-.05, sd, p.z - zb), f = smoothstep(-.04, sd * .8, p.y - y0), g = smoothstep(-.04, sd, y0 + top - p.y);
    a = mix(1., a, 1. - abs(N.x)); b = mix(1., b, 1. - abs(N.x)); c = mix(1., c, 1. - abs(N.z)); f = mix(1., f, 1. - abs(N.y)); g = mix(1., g, 1. - abs(N.y));
    return e * lampu * mix(.50, 1., a) * mix(.50, 1., b) * mix(.48, 1., c) * mix(.45, 1., f) * mix(.55, 1., g); }`;
export const BILIK_N = 'totalEmissiveRadiance += diffuseColor.rgb * bilik(wP, normalize((vec4(normal, 0.) * viewMatrix).xyz));';
/** surface() for anything that stands inside the building */
export const dalamS = (hex, o = {}) => surface(hex, { envMapIntensity: 0.28, ...o, extraPars: `${BILIK_PARS} ${o.extraPars ?? ''}`, uniforms: { ...bilikU, ...(o.uniforms ?? {}) }, extraNormal: `${o.extraNormal ?? ''} ${BILIK_N}` });
const JENIS = {
  kulit: { rough: 0.52, extraNormal: 'totalEmissiveRadiance += diffuseColor.rgb * vec3(.10, .025, .012) * pow(1. - abs(dot(normal, normalize(vViewPosition))), 2.);' },
  kain: { rough: 0.88 }, mata: { rough: 0.10, alphaTest: 0.5 }, rambut: { rough: 0.5, side: THREE.DoubleSide, alphaTest: 0.35 }, buih: { hex: '#ffffff', rough: 0.55 },
  tudung: { rough: 0.85, side: THREE.DoubleSide, extra: 'float wv = n_h(floor(oP.xy * 900.)); diffuseColor.rgb *= .93 + .1 * wv;' },
  tuala: { rough: 0.98, side: THREE.DoubleSide, extra: 'float lp = n_v(tuv * vec2(90., 420.)); diffuseColor.rgb *= .78 + .36 * lp; float jl = smoothstep(.012, .006, abs(abs(tuv.y - .5) - .44)) + smoothstep(.012, .006, abs(abs(tuv.y - .5) - .465)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.95), jl * .8);' },
  rompi: { hex: '#c9f01a', rough: 0.7, extra: 'float yy = tuv.y; if (yy < uY.x) discard; vec3 pita = vec3(.82); float h1 = smoothstep(.030, .026, abs(yy - (uY.x + .16))), h2 = smoothstep(.030, .026, abs(yy - (uY.x + .30))), v1 = smoothstep(.028, .024, abs(abs(tuv.x) - .105)) * step(uY.x + .3, yy); float pt = max(max(h1, h2), v1); diffuseColor.rgb = mix(diffuseColor.rgb, pita, pt); totalEmissiveRadiance += diffuseColor.rgb * .06;' },
};
/** One model. dir: folder of json, bin and pictures. Returns { lo, hi, parts: [[geometry, material]], tangan, kepala, make(opts) }. Geometry keeps its own origin. */
export async function muat(dir, name, { luar = false, tint = null, gain = 1 } = {}) {
  const [j, b] = await Promise.all([fetch(`/${dir}/${name}.json`).then((r) => r.json()), fetch(`/${dir}/${name}.bin`).then((r) => r.arrayBuffer())]), orang = j.parts.some((p) => p.jenis);
  const parts = await Promise.all(j.parts.map(async (p) => { const g = new THREE.BufferGeometry(), at = (o, n) => new THREE.BufferAttribute(new Float32Array(b, o, n * 3), 3), nr = (o, n) => new THREE.BufferAttribute(new Int8Array(b, o, n * 4), 4, true);
    g.setAttribute('position', at(p.p, p.n)); g.setAttribute('normal', nr(p.nr, p.n)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(b, p.u, p.n * 2), 2)); g.setIndex(new THREE.BufferAttribute(new Uint32Array(b, p.i, p.ni), 1)); if (p.p2 !== undefined) { g.morphAttributes.position = [at(p.p2, p.n)]; g.morphAttributes.normal = [nr(p.nr2, p.n)]; }
    const v0 = orang ? 'v0' : 0, J = JENIS[p.jenis] ?? {}, [map, normalMap, arm] = await Promise.all([tekstur(p.map && `/${dir}/${p.map}`, true, v0), tekstur(p.nor && `/${dir}/${p.nor}`, false, v0), tekstur(p.arm && `/${dir}/${p.arm}`, false, v0)]), { hex, extra = '', extraPars = '', ...jo } = J; const col = new THREE.Color(p.color ? (typeof p.color === 'string' ? p.color : new THREE.Color(...p.color)) : hex ?? '#ffffff'); if (tint) col.multiply(new THREE.Color(tint)); col.multiplyScalar(gain);
    const opt = { rough: arm ? 1 : p.rough ?? 0.8, metal: arm ? 1 : 0, ...(map ? { map } : {}), ...(normalMap ? { normalMap } : {}), ...(arm ? { roughnessMap: arm, metalnessMap: arm } : {}), ...(p.alpha === 'MASK' || p.dua ? { side: THREE.DoubleSide } : {}), ...(p.alpha === 'MASK' ? { alphaTest: 0.5 } : {}), ...(p.alpha === 'BLEND' ? { transparent: true, opacity: p.map ? 1 : 0.25, depthWrite: false } : {}), ...jo };
    const tuv = /tuv/.test(extra), m = (luar ? surface : dalamS)('#ffffff', { ...opt, extra: extra.replaceAll('uY.x', (p.y0 ?? 0).toFixed(3)), extraPars }); m.color.copy(col); if (tuv) { m.defines = { ...m.defines, USE_UV: '' }; const o = m.onBeforeCompile; m.onBeforeCompile = (s, r) => { o(s, r); s.fragmentShader = s.fragmentShader.replaceAll('tuv', 'vUv'); }; } if (p.map?.endsWith('.png')) m.alphaToCoverage = true;
    return [g, m, p]; }));
  const make = (o = {}) => { const G = new THREE.Group(); for (const [g, m, p] of parts) { const x = new THREE.Mesh(g, m); x.castShadow = p.alpha !== 'BLEND' && o.bayang !== false; x.receiveShadow = true; if (g.morphAttributes.position) x.morphTargetInfluences = [0]; G.add(x); } return G; };
  return { ...j, parts, make };
}
