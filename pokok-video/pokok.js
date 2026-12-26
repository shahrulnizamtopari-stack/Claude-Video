// The jelutong (Dyera costulata): a straight grey trunk, limbs only near the top, crown of real leaves on cards. The same generator grows the forest beside it.
// Everything is one deterministic model; it can grow (tumbuh), lean and flash. 1 unit = 1 m.
import { THREE, foto, paint, put, random, mix, clamp, scene, pit } from 'dron';
const V = (x, y, z) => new THREE.Vector3(x, y, z), UP = V(0, 1, 0);

/** Tubes along bent lines, collected in one geometry. */
export class Dahan {
  constructor() { this.p = []; this.n = []; this.i = []; }
  tube(path, radius, sides = 8, shape = null) {
    const rings = path.length, base = this.p.length / 3; let side = null;
    for (let k = 0; k < rings; k++) {
      const d = path[Math.min(k + 1, rings - 1)].clone().sub(path[Math.max(k - 1, 0)]).normalize(); side = (side ?? (Math.abs(d.y) > 0.9 ? V(1, 0, 0) : UP.clone())).clone().addScaledVector(d, -(side ?? (Math.abs(d.y) > 0.9 ? V(1, 0, 0) : UP)).dot(d)).normalize(); const up = d.clone().cross(side), r = typeof radius === 'function' ? radius(k / (rings - 1)) : mix(radius[0], radius[1], k / (rings - 1));
      for (let s = 0; s <= sides; s++) { const a = s / sides * Math.PI * 2, q = side.clone().multiplyScalar(Math.cos(a)).addScaledVector(up, Math.sin(a)), R = r * (shape ? shape(a, path[k].y) : 1); this.p.push(path[k].x + q.x * R, path[k].y + q.y * R, path[k].z + q.z * R); this.n.push(q.x, q.y, q.z); }
    }
    for (let k = 0; k < rings - 1; k++) for (let s = 0; s < sides; s++) { const a = base + k * (sides + 1) + s, b = a + sides + 1; this.i.push(a, a + 1, b, b, a + 1, b + 1); }
    return this;
  }
  /** Add another set of tubes, moved by m. */
  join(o, m) { const base = this.p.length / 3, q = V(), N = new THREE.Matrix3().getNormalMatrix(m); for (let k = 0; k < o.p.length; k += 3) { q.set(o.p[k], o.p[k + 1], o.p[k + 2]).applyMatrix4(m); this.p.push(q.x, q.y, q.z); q.set(o.n[k], o.n[k + 1], o.n[k + 2]).applyMatrix3(N).normalize(); this.n.push(q.x, q.y, q.z); } for (const k of o.i) this.i.push(k + base); return this; }
  build(smooth = false) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3)); g.setIndex(this.i); if (smooth) g.computeVertexNormals(); return g; }
}

/** Skeleton of a tall forest tree. tall: metres, bole: height of the first limb (share). Returns { wood, cards: [[x,y,z, dx,dy,dz, size, shade], ...] }. */
export function rangka({ seed = 1, tall = 52, bole = 0.6, spread = 13, limbs = 13, girth = 1.18, per = 7, twigs = 7, card = 2.0 } = {}) {
  const r = random(seed), wood = new Dahan(), cards = [], H1 = tall * bole, top = tall * 0.87, bendX = (r() - 0.5) * 1.6, bendZ = (r() - 0.5) * 1.6, ph = r() * 6;
  const trunkAt = (y) => { const k = y / top; return V(bendX * Math.sin(k * 3.1) + 0.12 * Math.sin(y * 0.33 + ph), y, bendZ * Math.sin(k * 2.6) + 0.12 * Math.cos(y * 0.29 + ph)); };
  const thick = (y) => girth * (0.54 + 0.46 * Math.exp(-y / (tall * 0.11))) * (y < H1 ? 1 - 0.14 * y / H1 : 0.86 * (1 - 0.86 * (y - H1) / (top - H1)));
  const n = 46, path = Array.from({ length: n + 1 }, (_, i) => trunkAt(top * (i / n) ** 1.35 - (i === 0 ? 0.8 : 0)));
  wood.tube(path, (k) => thick(top * k ** 1.35), 28, (a, y) => { const f = Math.exp(-Math.max(y, 0) / (tall * 0.034)); return 1 + f * (0.42 * Math.max(0, Math.sin(a * 5 + 0.7)) ** 1.6 + 0.22 * Math.max(0, Math.sin(a * 3 + 2)) + 0.12) + 0.035 * Math.sin(a * 4 + y * 0.4) + 0.02 * Math.sin(a * 9 - y * 0.9); });
  const mid = V(0, tall * (bole + 1) / 2, 0), rad = V(spread, tall * (1 - bole) * 0.62, spread);
  const leaf = (p, d, s) => { const q = p.clone().sub(mid), e = Math.hypot(q.x / rad.x, q.y / rad.y, q.z / rad.z); cards.push([p.x, p.y, p.z, d.x, d.y, d.z, s, clamp(0.42 + 0.62 * e * (0.72 + 0.28 * clamp(q.y / rad.y + 0.5))) * (0.82 + 0.3 * r())]); };
  const bough = (from, dir, len, r0, bend, segs) => { const pts = [from.clone()], d = dir.clone(); for (let i = 1; i <= segs; i++) { d.y += bend / segs; d.x += (r() - 0.5) * 0.34; d.z += (r() - 0.5) * 0.34; d.normalize(); pts.push(pts[i - 1].clone().addScaledVector(d, len / segs)); } wood.tube(pts, [r0, r0 * 0.3], r0 > 0.12 ? 9 : r0 > 0.05 ? 5 : 3); return pts; };
  for (let i = 0; i < limbs; i++) {
    const k = i / (limbs - 1), y = mix(H1, top * 0.985, k ** 0.8), a = i * 2.399 + r() * 0.7, rise = mix(0.42, 1.7, k), len = spread * mix(1.02, 0.42, k) * (0.8 + r() * 0.4), d = V(Math.cos(a), rise, Math.sin(a)).normalize();
    const main = bough(trunkAt(y), d, len, thick(y) * mix(0.42, 0.75, k), 0.55, 8);
    for (let j = 0; j < per; j++) {
      const at = 0.34 + 0.66 * (j + 0.6 * r()) / per, s = Math.min(7, Math.floor(at * 8)), p = main[s].clone().lerp(main[s + 1], at * 8 - s), a2 = a + (j % 2 ? 1 : -1) * (0.5 + r() * 0.75), sub = bough(p, V(Math.cos(a2), 0.35 + r() * 0.6, Math.sin(a2)).normalize(), len * (0.46 - 0.16 * at) * (0.8 + r() * 0.5), 0.075 * tall / 52, 0.5, 4);
      for (let q = 0; q < twigs; q++) { const u = 0.25 + 0.75 * (q + r()) / twigs, w = Math.min(3, Math.floor(u * 4)), o = sub[w].clone().lerp(sub[w + 1], u * 4 - w), a3 = r() * 6.283, e = V(Math.cos(a3), 0.5 + r() * 0.9, Math.sin(a3)).normalize(), tip = o.clone().addScaledVector(e, 0.5 + r() * 0.9); if (tall > 40) wood.tube([o, tip], [0.03, 0.015], 3); for (let c = 0; c < 2; c++) leaf(tip.clone().add(V((r() - 0.5) * 1.1, (r() - 0.4) * 0.7, (r() - 0.5) * 1.1)), V(e.x * 0.8 + (r() - 0.5) * 0.9, 0.55 + r() * 0.8, e.z * 0.8 + (r() - 0.5) * 0.9).normalize(), card * (0.75 + 0.5 * r())); }
    }
  }
  return { wood, cards, mid, rad };
}

/** The leaves: every card is a sprig from the photographed sheet. lists: [{ cards, m: Matrix4, tone }]. */
export function daun(tex, lists, { shadow = true, u = {}, ikutTanah = false } = {}) {   // ikutTanah: plants on the ground, gone where the ground is cut open
  const total = lists.reduce((s, l) => s + l.cards.length, 0), A = new Float32Array(total * 4), B = new Float32Array(total * 4), C = new Float32Array(total * 4), g = new THREE.InstancedBufferGeometry(); let o = 0; const p = V(), d = V(), c = V();
  for (const { cards, m, mid, tone = 1, up = 0 } of lists) { const s0 = Math.hypot(m.elements[0], m.elements[1], m.elements[2]); c.copy(mid ?? V(0, 0, 0)).applyMatrix4(m); for (const k of cards) { p.set(k[0], k[1], k[2]).applyMatrix4(m); d.set(k[3], k[4], k[5]).transformDirection(m); A.set([p.x, p.y, p.z, k[6] * s0], o * 4); B.set([d.x, d.y, d.z, (o * 0.61803) % 1], o * 4); const n = p.clone().sub(c).normalize(); n.y += 0.35 + up; n.addScaledVector(d, 0.45).normalize(); C.set([n.x, n.y, n.z, k[7] * tone], o * 4); o++; } }
  const Q = [], I = [], S = 3; for (let q = 0; q < 2; q++) { for (let i = 0; i <= S; i++) for (const x of [-0.5, 0.5]) Q.push(x, i / S, q); const b = q * (S + 1) * 2; for (let i = 0; i < S; i++) { const a = b + i * 2; I.push(a, a + 1, a + 2, a + 2, a + 1, a + 3); } }
  g.setAttribute('position', new THREE.Float32BufferAttribute(Q, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(Q.map((_, i) => (i % 3 === 2 ? 1 : 0)), 3)); g.setIndex(I); g.setAttribute('ka', new THREE.InstancedBufferAttribute(A, 4)); g.setAttribute('kb', new THREE.InstancedBufferAttribute(B, 4)); g.setAttribute('kc', new THREE.InstancedBufferAttribute(C, 4)); g.instanceCount = total;
  const U = { rC: { value: tex.c }, rA: { value: tex.a }, masa: { value: 0 }, hotLeaf: { value: new THREE.Vector4(1, 0, 0, 0) }, pitMin: pit.min, pitMax: pit.max, ...u };
  const pars = `attribute vec4 ka, kb, kc; uniform float masa; varying vec3 lu; ${ikutTanah ? 'uniform vec3 pitMin, pitMax;' : ''} `;
  const place = `vec3 dir = kb.xyz; float an = kb.w * 6.28318 + position.z * 1.5708; vec3 ref = abs(dir.y) > .95 ? vec3(1., 0., 0.) : vec3(0., 1., 0.); vec3 s1 = normalize(cross(dir, ref)), s2 = cross(dir, s1); vec3 sd = s1 * cos(an) + s2 * sin(an), ou = cross(sd, dir);
    float cel = floor(kb.w * 3.999); lu = vec3((mod(cel, 2.) + position.x + .5) * .5, (floor(cel / 2.) + .06 + position.y * .94) * .5, kc.w);
    float sway = sin(masa * 1.3 + ka.x * .35 + ka.z * .28) * .5 + sin(masa * 2.3 + ka.x * .9 + ka.y * .5) * .5; vec3 pp = ka.xyz + (sd * position.x + dir * (position.y - .12) + ou * (.22 * position.y * position.y - .25 * position.x * position.x)) * ka.w + vec3(.05, .02, .04) * sway * (1. + position.y); ${ikutTanah ? 'if (ka.z > pitMin.z - .4 && pitMax.y > 0.) pp = vec3(0., -300., 0.);' : ''}`;
  const mat = paint('#ffffff', { rough: 0.62, side: THREE.DoubleSide, alphaToCoverage: true, uniforms: U, warp: { uniforms: U, pars, code: `${place} p = pp; turn = mat3(vec3(1., 0., 0.), vec3(0., 1., 0.), kc.xyz);` },
    extraPars: 'uniform sampler2D rC, rA; uniform vec4 hotLeaf; varying vec3 lu;',
    extra: `float al = texture2D(rA, lu.xy).r; al = clamp((al - .38) / max(fwidth(al), .06) + .5, 0., 1.); if (al < .05) discard; diffuseColor.a = al; vec3 lc = texture2D(rC, lu.xy).rgb; float lm = dot(lc, vec3(.3, .6, .1)); lc = mix(vec3(lm), lc, .86) * vec3(1.10, 1.02, .72); diffuseColor.rgb *= lc * 2.6 * lu.z; diffuseColor.rgb = mix(diffuseColor.rgb, hotLeaf.rgb * (.10 + 3.2 * lm * lu.z), hotLeaf.w); totalEmissiveRadiance += lc * vec3(.62, .8, .16) * .16 * lu.z * (1. - hotLeaf.w) + hotLeaf.rgb * hotLeaf.w * .05;`,
    extraNormal: 'if (!gl_FrontFacing) normal = -normal;' });
  const mesh = new THREE.Mesh(g, mat); mesh.frustumCulled = false; mesh.castShadow = shadow; mesh.receiveShadow = true; mesh.userData.skip = true; mesh.raycast = () => {}; mesh.userData.u = U;
  mesh.customDepthMaterial = new THREE.ShaderMaterial({ uniforms: U, side: THREE.DoubleSide, vertexShader: `${pars} void main(){ ${place} gl_Position = projectionMatrix * modelViewMatrix * vec4(pp, 1.); }`, fragmentShader: '#include <packing>\nuniform sampler2D rA; varying vec3 lu; void main(){ if (texture2D(rA, lu.xy).r < .4) discard; gl_FragColor = packDepthToRGBA(gl_FragCoord.z); }' });
  return mesh;
}
export async function rantingTex(path) { const L = new THREE.TextureLoader(), [c, a] = await Promise.all([L.loadAsync(`/${path}_c.jpg`), L.loadAsync(`/${path}_a.jpg`)]); c.colorSpace = THREE.SRGBColorSpace; c.anisotropy = a.anisotropy = 2; return { c, a }; }

/** Bark: photographed, grey, with moss low down and pale scars. cut = height of a glowing saw line. */
export const kulitU = () => ({ potong: { value: -9 }, potongHex: { value: new THREE.Color('#ff2a1c') }, panas: { value: new THREE.Vector4(1, 0, 0, 0) } });
export const kulit = (tex, u, o = {}) => foto(tex, { size: 2.6, second: 9, bump: 1.25, rough: 0.92, gain: 0.92, uniforms: u, extraPars: 'uniform float potong; uniform vec3 potongHex; uniform vec4 panas;', ...o,
  extra: `float bl = dot(diffuseColor.rgb, vec3(.33)); diffuseColor.rgb = mix(vec3(bl), diffuseColor.rgb, .62) * vec3(.98, .97, .93); float mo = smoothstep(.45, .7, n_f(vec2(atan(oP.z, oP.x) * 2.2, oP.y * .35))) * smoothstep(16., 0., oP.y); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.13, .17, .07) * (.5 + 2.4 * bl), mo * .55); diffuseColor.rgb *= mix(.55, 1., smoothstep(-.2, 2.2, oP.y));
    diffuseColor.rgb = mix(diffuseColor.rgb, panas.rgb * (.06 + 1.6 * bl), panas.w * .9); totalEmissiveRadiance += panas.rgb * panas.w * .10; ${o.extra ?? ''} { float cd = abs(oP.y - potong); totalEmissiveRadiance += potongHex * (smoothstep(.13, .05, cd) * 3.2 + exp(-cd * 1.6) * .35); }` });
