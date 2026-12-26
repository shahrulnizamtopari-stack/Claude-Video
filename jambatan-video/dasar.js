// Under the sea: the cut through water and seabed, the long piles, the 40-storey building beside them, and the pier head with its rubber bearings.
import { THREE, foto, paint, Parts, move, boxG, tubeG, random, mix, clamp, ramp, scene, pit, put } from 'dron';
import { tex, bumi, f } from './dunia.js';
import { PYLON, HERO, DECK, PILES_X, roadY, jalan } from './jambatan.js';
export const BED = -11.8, CUT = 22, DEPTH = 121, PX = -PYLON, still = (g) => { g.userData.skip = true; g.traverse((o) => { o.raycast = () => {}; if (o.isMesh) o.castShadow = o.receiveShadow = true; }); return g; };

// ---------------------------------------------------------------- the cut
const section = still(new THREE.Group()); scene.add(section);
const soil = foto(tex.lumpur, { world: true, size: 9, second: 41, bump: 0.75, gain: 2.1, rough: 0.92, extra: `
  float dp = ${f(BED)} - wP.y + 5. * (n_f(vec2(wP.x * .011, 3.)) - .5) + 1.6 * n_f(wP.xy * .09), g0 = n_f(wP.xy * vec2(.03, .5)); vec3 mud = vec3(.50, .60, .70), clay = vec3(.80, .74, .62), red = vec3(.80, .60, .50), rock = vec3(.66, .72, .78);
  vec3 tn = mix(mud, clay, smoothstep(38., 41., dp)); tn = mix(tn, vec3(1.02, .96, .82), smoothstep(.58, .66, n_f(vec2(wP.x * .012, dp * .17))) * smoothstep(20., 30., dp) * .7); tn = mix(tn, red, smoothstep(82., 85., dp)); tn = mix(tn, rock, smoothstep(150., 158., dp));
  { float lm = dot(diffuseColor.rgb, vec3(.3, .6, .1)), sat = mix(.12, .62, smoothstep(38., 41., dp)); sat = mix(sat, .85, smoothstep(82., 85., dp)); diffuseColor.rgb = mix(vec3(lm), diffuseColor.rgb, sat); } diffuseColor.rgb *= tn * (.80 + .36 * g0); float seam = smoothstep(.05, .0, abs(fract(dp * .11 + .3 * n_f(wP.xy * .02)) - .5)); diffuseColor.rgb *= 1. - .12 * seam; float ly = n_f(vec2(wP.x * .02, dp * .9)); diffuseColor.rgb *= .84 + .34 * ly;
  diffuseColor.rgb *= mix(1., .45, smoothstep(1.6, 0., dp)) ; fRough = mix(fRough, .45, smoothstep(30., 0., dp) * .7);` });
{
  const g = new THREE.PlaneGeometry(1900, 420, 1, 1).translate(0, BED - 210, 0); section.add(new THREE.Mesh(g, soil));
  const bed = foto(tex.lumpur, { world: true, size: 7, second: 29, bump: 0.9, gain: 1.2, rough: 0.9, extra: 'diffuseColor.rgb *= vec3(.45, .72, .70);' }); section.add(new THREE.Mesh(new THREE.PlaneGeometry(1900, 500).rotateX(-Math.PI / 2).translate(0, BED, -250), bed));
  const lantai = new THREE.Mesh(new THREE.PlaneGeometry(1900, 1200).rotateX(-Math.PI / 2).translate(0, -330, 600), soil); section.add(lantai);
  const back = new THREE.Mesh(new THREE.PlaneGeometry(1900, 12).translate(0, -6.4, -46), paint('#1f6b70', { rough: 1, emissive: '#123f45', emissiveIntensity: 0.25 })); section.add(back);
}
/** The face of the water: light rays, a bright waterline that follows the real waves. */
let glass = null;
export function kaca(sea3) {
  const n = 700, P = [], I = []; for (let i = 0; i <= n; i++) { const x = -350 + 560 * i / n - 60; P.push(x, 0, 0, x, 1, 0); if (i < n) I.push(i * 2, i * 2 + 2, i * 2 + 1, i * 2 + 1, i * 2 + 2, i * 2 + 3); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I);
  glass = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { mA: sea3.u.mA, mB: sea3.u.mB, sizeA: sea3.u.sizeA, sizeB: sea3.u.sizeB, seaT: sea3.u.seaT, zc: { value: CUT } }, vertexShader: `uniform sampler2D mA, mB; uniform float sizeA, sizeB, zc; varying vec2 v; varying float top; void main(){ vec2 p = vec2(position.x, zc); top = textureLod(mA, p / sizeA, 0.).y + textureLod(mB, p / sizeB, 0.).y; v = vec2(position.x, mix(${f(BED)}, top, position.y)); gl_Position = projectionMatrix * modelViewMatrix * vec4(v, 0., 1.); }`,
    fragmentShader: `uniform float seaT; varying vec2 v; varying float top; float h(float a){ return fract(sin(a * 91.7) * 437.5); } float n(float a){ float i = floor(a), f = fract(a); f = f * f * (3. - 2. * f); return mix(h(i), h(i + 1.), f); }
      void main(){ float d = top - v.y, s = v.x + v.y * .5, ray = n(s * .30 + seaT * .3) * n(s * .83 - seaT * .4), k = pow(ray, 1.5) * exp(-d / 7.); vec3 c = mix(vec3(.030, .112, .125), vec3(.010, .048, .062), smoothstep(0., 12., d)) + vec3(.11, .19, .18) * k; float line = smoothstep(.16, .03, d); c = mix(c, vec3(.42, .55, .54), line * .8); gl_FragColor = vec4(c, clamp(.66 + .2 * smoothstep(0., 10., d) + line, 0., .95)); }` })); glass.renderOrder = 6; glass.castShadow = false; glass.raycast = () => {}; section.add(glass);
}
/** Open the sea in front of the plane z = zc. */
export function buka(zc) { const on = zc < 690; pit.min.value.set(-900, -400, zc); pit.max.value.set(900, on ? 899 : -399, 900); pit.floor = -300; section.visible = on; section.position.z = zc + 0.02; if (glass) glass.material.uniforms.zc.value = zc; }

// ---------------------------------------------------------------- the piles
export const cerucuk = foto(tex.konkrit, { size: 4, second: 17, bump: 0.8, gain: 1.75, rough: 0.9, extra: 'float yy = oP.y; diffuseColor.rgb *= vec3(1.02, 1., .95) * (.86 + .24 * n_f(vec2(atan(oN.z, oN.x) * 2., yy * .35))); diffuseColor.rgb *= 1. - .25 * smoothstep(.47, .5, abs(fract(yy / 6.) - .5)); diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(.42, .48, .42), smoothstep(-14., -9., yy) * .8);' });
{ const p = new Parts(); for (const a of PILES_X()) p.add(tubeG(1.15, 1.15, DEPTH + 11.4, 40), cerucuk, move(PX + a, BED - DEPTH, CUT)); scene.add(still(p.build())); }

// ---------------------------------------------------------------- forty storeys, as deep as the piles
export const naik = { value: 0 }; export const TOWER = [-161, 24, 40];      // x, width, z of its middle
export const menara = new THREE.Group(); scene.add(menara);
{
  const FL = 3, N = 40, w = TOWER[1], d = 15, cut = { uniforms: { naik }, extraPars: 'uniform float naik;' }, up = 'if (oP.y > naik) discard; ';
  const wall = paint('#ddd6c8', { rough: 0.8, ...cut, extra: `${up} diffuseColor.rgb *= .86 + .2 * n_f(vec2(oP.x + oP.z, oP.y * .2)); diffuseColor.rgb *= 1. - .18 * smoothstep(.45, .5, abs(fract(oP.y / 3.) - .5));` }), slab = paint('#b9b3a7', { rough: 0.85, ...cut, extra: up }), rail = paint('#5d666b', { rough: 0.4, metal: 0.6, ...cut, extra: up });
  const kacaT = paint('#3c505b', { rough: 0.14, metal: 0.3, envMapIntensity: 1.3, ...cut, extra: `${up} float rm = n_h(floor(vec2((oP.x + 40.) / 2.9, oP.y / 3.)) + 7.); totalEmissiveRadiance += vec3(1., .66, .32) * step(.62, rm) * (.35 + .5 * fract(rm * 13.)); float fr = max(smoothstep(.45, .47, abs(fract((oP.x + 40.) / 1.45) - .5)), 0.); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.6), fr); totalEmissiveRadiance *= 1. - fr;` });
  const p = new Parts(); p.add(boxG(w - 0.8, N * FL, d - 1.6), kacaT, move(0, 0, 0)); for (const x of [-w / 2 + 0.4, -4.1, 4.1, w / 2 - 0.4]) p.add(boxG(1.3, N * FL, d), wall, move(x, 0, 0)); for (const s of [-1, 1]) p.add(boxG(0.5, N * FL, d - 0.4), wall, move(s * (w / 2 - 0.05), 0, 0));
  for (let k = 0; k <= N; k++) { p.add(boxG(w + 0.3, 0.32, d + 0.3), slab, move(0, k * FL - 0.16, 0)); if (k < N) for (const x of [-7.8, 0, 7.8]) p.add(boxG(5.6, 0.2, 1.5), slab, move(x, k * FL, d / 2 + 0.6)).add(boxG(5.6, 0.07, 0.07), rail, move(x, k * FL + 1.1, d / 2 + 1.3)).add(boxG(5.6, 0.95, 0.1), wall, move(x, k * FL + 0.1, d / 2 + 1.28)); }
  p.add(boxG(9, 0.01, 6), slab, move(0, N * FL, 0)); menara.add(still(p.build())); menara.position.set(TOWER[0], BED - N * FL, TOWER[2]);
}

// ---------------------------------------------------------------- pier head with rubber bearings; it stands still in the bridge's own bend
const q = jalan(HERO, 0, 1), yR = roadY(HERO), SOFFIT = yR - 3.15; export const GH = 0.62, geser = { value: 0 };
export const hero = new THREE.Group(); hero.position.set(q.x, 0, q.z); hero.rotation.y = -q.turn; scene.add(hero);
export const dunia = (x, y, z) => { const c = Math.cos(q.turn), s = Math.sin(q.turn); return [q.x + x * c - z * s, y, q.z + x * s + z * c]; };      // hero -> world
export const BY = SOFFIT - 0.12 - GH, BZ = DECK + 2.0;                        // foot of a bearing, and its place across
const kon = foto(tex.konkrit, { size: 3.2, second: 14, bump: 0.7, gain: 1.6, rough: 0.9, extra: 'float dr2 = smoothstep(.45, .8, n_f(vec2(oP.x * 1.1 + oP.z * .8, oP.y * .1))) * step(abs(oN.y), .7); diffuseColor.rgb *= 1. - .3 * dr2; float wt = smoothstep(3.4, 1.2, oP.y + n_f(oP.xz) * 1.5); diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(.34, .37, .3), wt);' });
const lean = { uniforms: { geser }, pars: 'uniform float geser;', code: `p.x += geser * (1. - smoothstep(0., 1., (p.y - ${f(BY)}) / ${f(GH)}));` };
export const getah = paint('#1b1c1e', { rough: 0.62, warp: lean, extra: 'diffuseColor.rgb *= .8 + .5 * n_f(vec2(oP.x + oP.z, oP.y) * 7.); diffuseColor.rgb += .02 * n_v(oP.xz * 30.);' });
const plat = paint('#9aa0a3', { skin: 'logam', rough: 0.34, metal: 0.85, warp: lean }), plate2 = paint('#7f8688', { skin: 'logam', rough: 0.45, metal: 0.75 }), bolt = paint('#6d6a63', { rough: 0.4, metal: 0.8 });
const kaki = new THREE.Group(); hero.add(kaki);
{
  const p = new Parts(), top = BY - 0.16;
  for (const s of [-1, 1]) {
    p.add(new THREE.CylinderGeometry(1.5, 1.35, top - 3.6, 40).scale(0.95, 1, 1.7).translate(0, (top - 1.2 + 2.4) / 2, 0), kon, move(0, 0, s * DECK)).add(boxG(3.3, 1.35, 7.8), kon, move(0, top - 1.35, s * DECK)).add(boxG(3.36, 0.12, 7.86), kon, move(0, top - 0.6, s * DECK));
    for (const e of [-1, 1]) for (const g of [-0.86, 0.86]) { const x = g, z = s * DECK + e * 2.0; p.add(boxG(1.25, 0.12, 1.25), kon, move(x, top, z)).add(boxG(1.12, 0.04, 1.12), plate2, move(x, top + 0.12, z)); for (const a of [-1, 1]) for (const b of [-1, 1]) p.add(tubeG(0.035, 0.035, 0.05, 6), bolt, move(x + a * 0.5, top + 0.16, z + b * 0.5)); }
    for (const x of [-1.5, 1.5]) for (const z of [-3.2, 0, 3.2]) p.rod([x, top, s * DECK + z], [x, top + 0.3, s * DECK + z], 0.03, bolt);
  }
  p.add(boxG(7.5, 2.3, 27), kon, move(0, 0.3, 0)); for (const a of [-2.4, 2.4]) for (let i = 0; i < 7; i++) p.add(tubeG(0.55, 0.55, 14.5, 12), kon, move(a, -14, -11.4 + i * 3.8)); kaki.add(still(p.build()));
  const r = new Parts(), nL = 8, lay = GH / nL; for (const s of [-1, 1]) for (const e of [-1, 1]) for (const g of [-0.86, 0.86]) { const z = s * DECK + e * 2.0; for (let k = 0; k < nL; k++) { const y = BY + k * lay; r.add(new THREE.CylinderGeometry(0.5, 0.5, lay * 0.98, 56, 4).translate(0, lay / 2, 0), getah, move(g, y, z)).add(new THREE.TorusGeometry(0.497, lay * 0.36, 8, 56).rotateX(Math.PI / 2), getah, move(g, y + lay / 2, z)); if (k) r.add(new THREE.CylinderGeometry(0.515, 0.515, 0.013, 56), plat, move(g, y, z)); } r.add(boxG(1.12, 0.06, 1.12), plate2, move(g, BY + GH, z)).add(boxG(1.3, 0.07, 1.3), kon, move(g, BY + GH + 0.06, z)); for (const a of [-1, 1]) for (const b of [-1, 1]) r.add(tubeG(0.035, 0.035, 0.05, 6), bolt, move(g + a * 0.5, BY + GH - 0.05, z + b * 0.5)); }
  hero.add(still(r.build()));
}
/** The ground shakes: the pier goes with it, the deck does not. */
export const gegar = (dx) => { geser.value = dx; kaki.position.x = dx; };
