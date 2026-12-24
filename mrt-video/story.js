// "Korek bawah KL"  One long cut through the ground along x, at z = 0. The machine digs towards +x under a row of old shophouses.
// x = 0 the opened house, x = 27 the road over the big cave, x = 62 / 78 the two roads that are compared.
import {
  THREE, voice, world, grounds, box3, drone, film3d, followShadows, put, block, paint, size, COLOR, flash, blink, dust, Parts, move, boxG, tubeG, rods, pit, pen, W,
  trees, forest, kedai, teres, bangunan, jalan, car, tren, lampu, orang, random, fleet, grow, ramp, mix, clamp, label, board,
} from 'dron';

// 1. BEATS
const say = await voice(), END = 39.1;
const T = {
  above: say('bangunan'), crack: say('retak'), below: say('bawah', 2), rock: say('batu'), inside: say('dalam'), cave: say('rongga'), slip: say('silap'), run: say('lari'), road: say('jalan'), hole: say('berlubang'),
  so: say('jadi'), build: say('cipta'), machine: say('mesin'), first: say('pertama'), tall: say('tinggi'), house: say('rumah'), front: say('depan'), back: say('belakang'), fix: say('pasang'), ring: say('gelang'), push: say('tolak'), go: say('gerak'),
  secret: say('rahsia'), mud: say('lumpur'), hold: say('tahan'), plug: say('sumbat'), result: say('hasilnya'), holes: say('lubang'), down: say('turun'), num: say('sembilan'), end: say('jadi', 2), under: say('bawah', 3), sleep: say('berani'),
};
const BACK = T.so + 0.06;                       // the example is rewound here

// 2. WORLD.  G = street, Y0 = axis of the machine, Y1 = axis of the finished tunnel below it.
const G = 3, R = 3.31, Y0 = G - 11.5, Y1 = Y0 - 8.6, HOLE = 27, RW = 1.6;
world({ ground: grounds.darat(), water: false, mood: 'siang', shadowReach: 70 }); followShadows();
pit.min.value.set(-160, -99, 0); pit.max.value.set(160, G + 2.6, 320); pit.floor = -60;

// caves: [x, y, half width, half height, water level -1..1, opens after T.inside]
const CAVES = [[HOLE, Y0 + 2.1, 4.3, 3, -0.7, 0], [37.2, Y0 - 1.6, 3.6, 2.5, -0.15, 0.25], [18.6, Y0 - 6.2, 3.3, 1.9, 0.1, 0.45], [31, Y0 - 5.9, 2.6, 1.7, -0.1, 0.6], [43.6, Y0 + 2.6, 2.5, 1.7, -0.6, 0.75], [44.6, Y0 - 5.4, 3, 2, 0.15, 0.9], [36, Y0 + 3.9, 1.5, 1, -2, 1.0], [25, Y0 - 9.4, 2.2, 1.3, 0.2, 1.1], [38, Y0 - 9.2, 2.6, 1.5, 0.1, 1.2], [51, Y0 - 1, 2.6, 1.8, -0.2, 1.3]];
const N = CAVES.length;
const U = { cave: { value: CAVES.map((c) => new THREE.Vector4(...c.slice(0, 4))) }, open: { value: new Array(N).fill(0) }, face: { value: 0 }, train: { value: 0 }, win: { value: 0 }, voidTop: { value: -99 }, voidLow: { value: -99 }, hit: { value: 0 }, loose: { value: 0 } };
const CAVE = `float cv(vec2 p, vec4 c, float o){ return o < .01 ? 9. : length((p - c.xy) / (c.zw * o)) + (n_v(p * .6) - .5) * .3; }`;
const f = (n) => Number(n).toFixed(3);
{ // the section: pavement, soil, limestone
  const m = paint('#ffffff', { rough: 0.96, uniforms: U, extraPars: `uniform vec4 cave[${N}]; uniform float open[${N}]; uniform float face, train, win, voidTop, voidLow, hit, loose; ${CAVE}`, extra: `
    vec2 p = wP.xy; if (abs(p.y - ${f(Y0)}) < 3.36 && p.x < face) discard; if (abs(p.y - ${f(Y1)}) < 3.3 && abs(p.x - train) < win) discard;
    float e = 9.; for (int i = 0; i < ${N}; i++) e = min(e, cv(p, cave[i], open[i])); if (e < 1.) discard;
    float dp = ${f(G)} - p.y, off = abs(p.x - ${f(HOLE)}) - 2.1 - 1.1 * smoothstep(3.4, 0., dp) - (n_v(vec2(p.x * .2, p.y * .7)) - .5) * 1.1; if (off < 0. && p.y < voidTop && p.y > voidLow) discard;
    float top = 5.3 + 2.6 * (n_v(vec2(p.x * .24, 3.)) - .5) + 1.7 * (n_v(vec2(p.x * .8, 9.)) - .5) + 1.4 * exp(-pow((p.x - ${f(HOLE)}) / 3.2, 2.));
    float rock = smoothstep(-.07, .07, dp - top);
    float bed = n_f(vec2(p.x * .05, dp * 1.7)), g = n_f(p * vec2(1., 2.2));
    vec3 soil = mix(vec3(.13, .085, .055), vec3(.215, .125, .075), smoothstep(.8, 2.6, dp + g)); soil = mix(soil, vec3(.25, .165, .1), smoothstep(3., 5., dp + g)); soil *= .66 + .5 * g + .28 * bed; soil *= 1. + .3 * smoothstep(.78, .9, n_v(p * 3.1 + 7.)) * smoothstep(.4, .6, n_v(p * .7));
    vec2 q = p + 1.6 * vec2(n_v(p * .3), n_v(p * .3 + 9.)); float joint = smoothstep(.045, .0, abs(fract(q.y * .42 + .1 * n_v(p * .2)) - .5)) * smoothstep(.3, .6, n_v(p * vec2(.25, .8) + 4.)), split = smoothstep(.035, .0, abs(n_v(q * vec2(.5, .22)) - .5)) * smoothstep(.35, .7, n_v(p * .22 + 2.));
    soil = mix(vec3(dot(soil, vec3(.4))), soil, .8) * .86; vec3 lime = vec3(.33, .315, .28) * (.5 + .5 * n_f(p * .8) + .34 * bed + .16 * n_f(p * vec2(.9, 4.))); lime = mix(lime, vec3(.2, .15, .1), clamp(joint * .7 + split * .85, 0., .9)); lime *= mix(.62, 1., smoothstep(.0, .5, dp - top)); lime *= mix(.55, 1., smoothstep(1., 1.22, e));
    vec3 c = mix(soil, lime, rock); c = mix(c, vec3(.33, .32, .31) * (.8 + .4 * g), smoothstep(.34, .3, dp));
    float lo = smoothstep(.5, -.2, off) * smoothstep(${f(Y0 + 4.4)}, ${f(Y0 + 5)}, p.y); c = mix(c, vec3(.36, .2, .1) * (.6 + .7 * n_f(p * 2.4)), lo * loose);
    c = mix(c, vec3(1., .16, .1) * (.45 + .5 * g), hit * max(smoothstep(1.35, 1., e), lo * loose) * .8);
    c *= mix(1., .5, smoothstep(9., 34., dp)); diffuseColor.rgb = c;` });
  const wall = put(new THREE.Mesh(new THREE.PlaneGeometry(320, 62).translate(0, -31, 0), m), 0, G + 0.04, 0); wall.castShadow = false; wall.userData.stay = true;
}
const quiet = (o) => { o.traverse((c) => { c.castShadow = false; }); return o; };
const stone = paint('#8f887a', { rough: 0.95, side: THREE.BackSide, extra: 'float a = n_f(wP.xy * .9 + wP.z * .7); diffuseColor.rgb *= .55 + .75 * a; diffuseColor.rgb *= mix(1., .5, smoothstep(0., -4.5, wP.z));' });
const loam = paint('#7d5231', { rough: 1, side: THREE.BackSide, extra: 'diffuseColor.rgb *= .5 + .9 * n_f(wP.xy * vec2(.9, 1.5) + wP.z * .8);' });
const fillU = CAVES.map((c, i) => ({ me: { value: i }, cave: U.cave, open: U.open, level: { value: 0 }, hot: { value: 0 }, clock: { value: 0 }, tone: { value: new THREE.Color('#3b8296') } }));
const bowls = CAVES.map(([x, y, a, b], i) => {
  const bowl = quiet(put(new THREE.Mesh(new THREE.SphereGeometry(1, 40, 28, Math.PI, Math.PI).rotateY(Math.PI), stone), x, y, 0));
  bowl.geometry = new THREE.SphereGeometry(1, 40, 28); bowl.userData.skip = true; bowl.material = stone;
  const m = paint('#ffffff', { rough: 0.35, uniforms: fillU[i], extraPars: `uniform vec4 cave[${N}]; uniform float open[${N}]; uniform float me, level, hot, clock; uniform vec3 tone; ${CAVE}`, extra: `int k = int(me + .5); vec2 p = wP.xy; float L = level + .05 * (n_v(vec2(p.x * 1.4 + clock, 1.)) - .5); if (p.y > L || cv(p, cave[k], open[k]) > 1.) discard;
    vec3 c = tone * (.6 + .6 * n_f(p * vec2(.8, 1.7) + vec2(-clock * .4, clock * .2))); c += .16 * smoothstep(.16, .0, L - p.y); c = mix(c, vec3(1., .3, .03) * (.45 + .55 * n_f(p * 1.4)), hot * .8); diffuseColor.rgb = c; totalEmissiveRadiance += c * (.1 + hot * .1);` });
  const sheet = quiet(put(new THREE.Mesh(new THREE.PlaneGeometry(a * 2.5, b * 2.5), m), x, y, -0.06)); return { bowl, sheet };
});
stone.onBeforeCompile = ((old) => (s, r) => { old(s, r); s.fragmentShader = s.fragmentShader.replace('vec2 sk = skin();', 'if (wP.z > -.02) discard; vec2 sk = skin();'); })(stone.onBeforeCompile);
{ const b = quiet(put(new THREE.Mesh(new THREE.BoxGeometry(8.6, 8.2, 6).translate(0, -4.1, -3), [loam, loam, null, null, null, loam].map((m) => m ?? new THREE.MeshBasicMaterial({ visible: false }))), HOLE, G - 0.02, -0.04)); b.userData.skip = true; }

// 3. THE TUNNELS: the back half of the bored rock, the concrete lining, and what stands in it
const halfTube = (r, x0, x1, mat) => { const g = new THREE.CylinderGeometry(r, r, x1 - x0, 48, 1, true, Math.PI / 2, Math.PI).rotateZ(Math.PI / 2).translate((x0 + x1) / 2, 0, 0); const p = g.attributes.position; return new THREE.Mesh(g, mat); };
// a half tube whose points all have z <= 0, built by hand so the side never depends on three's angle order
const trough = (r, x0, x1, mat, n = 40) => { const P = [], No = [], I = []; for (let i = 0; i <= n; i++) { const a = (i / n - 0.5) * Math.PI, y = Math.sin(a), z = -Math.cos(a); for (const x of [x0, x1]) { P.push(x, y * r, z * r); No.push(0, -y, -z); } } for (let i = 0; i < n; i++) { const a = i * 2; I.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(No, 3)); g.setIndex(I); return new THREE.Mesh(g, mat); };
const bored = paint('#8a8374', { rough: 0.97, side: THREE.DoubleSide, uniforms: { face: U.face }, extraPars: 'uniform float face;', extra: 'if (wP.x > face + .01) discard; float a = n_f(wP.xy * .8 + wP.z); diffuseColor.rgb *= (.6 + .6 * a) * (.88 + .12 * sin(wP.x * 9. + wP.y)); ' });
quiet(put(trough(3.36, -160, 60, bored), 0, Y0, 0)); const endRock = quiet(put(new THREE.Mesh(new THREE.CircleGeometry(3.36, 40, 0, Math.PI).rotateZ(-Math.PI / 2).rotateY(Math.PI / 2), bored), 0, Y0, 0));
const lineU = { end: { value: 0 }, phase: { value: 0 }, near: { value: 0 } };
const joints = (y) => `float ang = atan(wP.y - ${f(y)}, -wP.z), rx = (wP.x - phase) / ${f(RW)}, id = floor(rx); float j = max(smoothstep(.472, .488, abs(fract(rx) - .5)), smoothstep(.485, .495, abs(fract(ang / .8976 + .28 * mod(id, 2.)) - .5))); diffuseColor.rgb *= mix(1., .5, j) * (.86 + .2 * n_h(vec2(id, floor(ang / .8976 + .28 * mod(id, 2.)))));`;
const concrete = (y, moving) => paint('#c9c5ba', { skin: 'plaster', rough: 0.9, side: THREE.DoubleSide, emissive: '#5b574c', emissiveIntensity: 0.5, uniforms: lineU, extraPars: 'uniform float end, phase, near;', extra: `${moving ? 'if (wP.x > end) discard;' : 'if (abs(wP.x - near) > 25.) discard;'} ${joints(y)}` });
const cutEdge = (moving) => paint('#e3dfd2', { rough: 0.85, side: THREE.DoubleSide, emissive: '#6d695e', emissiveIntensity: 0.5, uniforms: lineU, extraPars: 'uniform float end, phase, near;', extra: `${moving ? 'if (wP.x > end) discard;' : 'if (abs(wP.x - near) > 25.) discard;'} float rx = (wP.x - phase) / ${f(RW)}; diffuseColor.rgb *= mix(1., .45, smoothstep(.465, .485, abs(fract(rx) - .5)));` });
const lower = put(new THREE.Group());
for (const [y, moving] of [[Y0, true], [Y1, false]]) { const into = moving ? undefined : lower;
  const edge = cutEdge(moving); quiet(put(trough(2.95, -160, 60, concrete(y, moving)), 0, y, 0, into));
  for (const s of [-1, 1]) quiet(put(new THREE.Mesh(new THREE.PlaneGeometry(220, 0.36), edge), -50, y + s * 3.12, 0.02, into));
  const inside = (hex, o = {}) => paint(hex, { ...o, uniforms: lineU, extraPars: 'uniform float end, phase;', extra: moving ? 'if (wP.x > end) discard;' : '' });
  const p = new Parts(), deck = inside('#9b978c', { skin: 'plaster', rough: 0.95 }), rail = inside('#8d9296', { rough: 0.35, metal: 0.6 }), pipe = inside('#7a5f43', { rough: 0.5 }), lamp = inside('#fff3d6', { emissive: '#ffe2a6', emissiveIntensity: 1.6 });
  p.add(boxG(220, 0.85, 2.5), deck, move(-50, -2.95, -1.25)); for (const z of [-0.75, -2.05]) p.add(boxG(220, 0.16, 0.12), rail, move(-50, -2.1, z));
  if (moving) for (const yy of [0.75, 1.35]) p.add(new THREE.CylinderGeometry(0.22, 0.22, 220, 14).rotateZ(Math.PI / 2), pipe, move(-50, yy, -2.45));
  else p.add(boxG(220, 0.12, 0.7), deck, move(-50, -1.1, -2.6));
  for (let x = -120; x < 50; x += 4.8) p.add(boxG(1.5, 0.1, 0.16), lamp, move(x, 2.2, -1.75)); quiet(put(p.build(), 0, y, 0, into));
}

// 4. THE MACHINE.  Local x = 0 is its face; it is opened by discarding z > 0 up to x = cutX.
const cutU = { cutX: { value: -999 } }, OPEN = 'if (wP.z > .015 && wP.x < cutX) discard;';
const mp = (hex, o = {}) => paint(hex, { ...o, side: THREE.DoubleSide, uniforms: { ...cutU, ...(o.uniforms ?? {}) }, extraPars: `uniform float cutX; ${o.extraPars ?? ''}`, extra: OPEN + (o.extra ?? '') });
const tbm = put(new THREE.Group(), 0, Y0, 0), white = mp('#e4e3dc', { skin: 'logam', rough: 0.42, metal: 0.15, extra: 'float an = atan(oP.y, oP.z) / 6.28318 * 12.; vec2 pq = vec2(fract(oP.x / 1.36), fract(an + .5 * mod(floor(oP.x / 1.36), 2.))); float seam = max(smoothstep(.483, .497, abs(pq.x - .5)), smoothstep(.488, .497, abs(pq.y - .5))); vec2 bq = vec2((abs(pq.x - .5) - .43) * 1.36, (fract(an * 6.) - .5) * .28); diffuseColor.rgb *= 1. - .5 * seam; diffuseColor.rgb *= 1. - .45 * smoothstep(.055, .035, length(bq)); diffuseColor.rgb *= mix(vec3(.72, .64, .54), vec3(1.), smoothstep(.2, .62, n_f(vec2(oP.x * .7, an * 2.)) + .22 * oP.y / 3.3 + .08));' }), teal = mp('#2f667c', { skin: 'logam', rough: 0.45, metal: 0.25 }), steel = mp('#a4a9ab', { skin: 'logam', rough: 0.36, metal: 0.6 }), dark = mp('#2b3035', { rough: 0.55, metal: 0.35 }), yellow = mp('#cfa23c', { rough: 0.5 }), hose = mp('#7a5f43', { rough: 0.5 }), capM = paint('#c3c7c6', { rough: 0.5, metal: 0.2 });
const wheel = new THREE.Group(), body = new THREE.Group(); tbm.add(body, wheel);
{ // cutter head: eight spokes, openings between them, steel discs that crush the rock
  const s = new THREE.Shape().absarc(0, 0, 3.3, 0, Math.PI * 2), p = new Parts(), at = (r, a) => [Math.cos(a) * r, Math.sin(a) * r];
  for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4, h = new THREE.Path(), w0 = 0.17, w1 = 0.25; h.moveTo(...at(1.25, a - w0)); for (let k = 0; k <= 8; k++) h.lineTo(...at(2.85, a - w1 + 2 * w1 * k / 8)); h.lineTo(...at(1.25, a + w0)); h.closePath(); s.holes.push(h); }
  const turnX = new THREE.Matrix4().makeRotationY(Math.PI / 2), tx = (m) => turnX.clone().multiply(m);      // drawn in the xy plane, facing +z, then turned to face +x
  p.add(new THREE.ExtrudeGeometry(s, { depth: 0.5, bevelEnabled: true, bevelSize: 0.05, bevelThickness: 0.06, bevelSegments: 2, curveSegments: 64 }), teal, tx(move(0, 0, -0.55)));
  p.add(new THREE.TorusGeometry(3.22, 0.13, 10, 72), steel, tx(move(0, 0, -0.04))).add(new THREE.CylinderGeometry(0.95, 1.15, 0.22, 8).rotateX(Math.PI / 2), white, tx(move(0, 0, 0.08)));
  const disc = (r, a) => { const [x, y] = at(r, a); p.at(tx(move(x, y, 0.06, 0, 0, a)), () => { p.add(new THREE.BoxGeometry(0.4, 0.5, 0.12), dark).add(new THREE.CylinderGeometry(0.24, 0.24, 0.1, 22).rotateZ(Math.PI / 2), steel, move(0, 0, 0.1)); }); };
  for (let i = 0; i < 8; i++) { const a = (i + 0.5) * Math.PI / 4; for (const r of i % 2 ? [1.55, 2.2, 2.85] : [1.85, 2.5]) disc(r, a); for (const q of [-0.09, 0.09]) for (const r of [1.6, 2.1, 2.6]) { const [x, y] = at(r, a + q * 2.4 / r * 1.6); p.add(new THREE.BoxGeometry(0.16, 0.26, 0.2), yellow, tx(move(x, y, 0.1, 0, 0, a))); } }
  for (const [x, y] of [[0.32, 0.32], [-0.32, -0.32], [0.32, -0.32], [-0.32, 0.32]]) p.add(new THREE.CylinderGeometry(0.2, 0.2, 0.1, 20).rotateZ(Math.PI / 2), steel, tx(move(x, y, 0.26)));
  p.add(new THREE.CylinderGeometry(3.05, 3.05, 0.06, 48).rotateX(Math.PI / 2), hose, tx(move(0, 0, -0.62))); wheel.add(p.build());
}
{ // shield, bulkhead, drive, jacks' barrels, working platform
  const p = new Parts(), ring = (r0, r1, l, x, m) => p.add(new THREE.CylinderGeometry(r0, r1, l, 72, 1, true).rotateZ(Math.PI / 2), m, move(x, 0, 0));
  ring(3.28, 3.28, 8.2, -4.95, white); ring(3.295, 3.295, 0.5, -1.35, teal); ring(3.295, 3.295, 0.22, -6.2, teal); ring(3.08, 3.08, 8.2, -4.95, steel);
  p.add(new THREE.RingGeometry(3.08, 3.28, 72).rotateY(-Math.PI / 2), steel, move(-9.05, 0, 0)).add(new THREE.CylinderGeometry(3.07, 3.07, 0.4, 60).rotateZ(Math.PI / 2), teal, move(-2.4, 0, 0)).add(new THREE.CylinderGeometry(1.7, 1.7, 0.9, 40).rotateZ(Math.PI / 2), steel, move(-2.93, 0, 0)).add(new THREE.CylinderGeometry(0.75, 0.75, 1.3, 30).rotateZ(Math.PI / 2), dark, move(-1.5, 0, 0));
  for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4 + 0.2; p.add(new THREE.CylinderGeometry(0.27, 0.27, 0.8, 18).rotateZ(Math.PI / 2), yellow, move(-3.7, Math.sin(a) * 1.25, -Math.cos(a) * 1.25)); }
  for (const s of [-1, 1]) p.add(new THREE.PlaneGeometry(8.2, 0.2), capM, move(-4.95, s * 3.18, 0.012));
  p.add(new THREE.PlaneGeometry(0.4, 6.1), capM, move(-2.4, 0, 0.012)); body.add(p.build());
}
const JACKS = Array.from({ length: 9 }, (_, i) => (i - 4) * 0.36), jackRods = new THREE.Group(), jackM = mp('#e9ebea', { rough: 0.2, metal: 0.5 });
{ const p = new Parts(), q = new Parts(); for (const a of JACKS) { const y = Math.sin(a) * 2.78, z = -Math.cos(a) * 2.78 - (Math.abs(a) > 1.4 ? 0.1 : 0); p.add(new THREE.CylinderGeometry(0.2, 0.2, 0.9, 16).rotateZ(Math.PI / 2), yellow, move(-3.05, y, z)); q.add(new THREE.CylinderGeometry(0.12, 0.12, 1, 14).rotateZ(Math.PI / 2).translate(-0.5, 0, 0), jackM, move(0, y, z)); }
  body.add(p.build()); jackRods.add(q.build()); jackRods.position.x = -3.45; body.add(jackRods); }
const shoes = new THREE.Group(); { const p = new Parts(); for (const a of JACKS) p.add(new THREE.BoxGeometry(0.16, 0.7, 0.36), dark, move(0, Math.sin(a) * 2.95, -Math.cos(a) * 2.95, 0, -a)); shoes.add(p.build()); body.add(shoes); }
// the arm that lifts the wall pieces, and the seven pieces of one ring
const arm = put(new THREE.Group(), 0, Y0, 0); { const p = new Parts(); p.add(new THREE.CylinderGeometry(0.5, 0.5, 0.7, 28).rotateZ(Math.PI / 2), yellow).add(boxG(0.4, 2.05, 0.5), yellow).add(boxG(0.8, 0.16, 1.3), dark, move(0, 1.98, 0)).add(boxG(0.4, 0.8, 0.7), dark, move(0, -0.95, 0)); arm.add(p.build()); }
const beam = put(new THREE.Group(), 0, Y0, 0); { const p = new Parts(); p.add(new THREE.CylinderGeometry(0.28, 0.28, 3, 20).rotateZ(Math.PI / 2), steel); beam.add(p.build()); }
const SEG = Math.PI * 2 / 7, segHide = { value: 9 }, segM = paint('#d5d1c5', { rough: 0.85, emissive: '#5b574c', emissiveIntensity: 0.4, uniforms: { segHide }, extraPars: 'uniform float segHide;', extra: 'if (wP.z > segHide) discard; diffuseColor.rgb *= .84 + .24 * n_f(oP.xz * 1.6);', side: THREE.DoubleSide });
const pieces = Array.from({ length: 7 }, (_, i) => { const s = new THREE.Shape(), g0 = -SEG / 2 + 0.008, g1 = SEG / 2 - 0.008; s.absarc(0, 0, 3.24, g0, g1, false); s.absarc(0, 0, 2.93, g1, g0, true); const g = new THREE.ExtrudeGeometry(s, { depth: RW - 0.04, bevelEnabled: false, curveSegments: 14 }).translate(0, 0, 0.02).rotateY(Math.PI / 2).rotateX(-Math.PI / 2); // now: axis x, middle of the piece points to +y
  const o = new THREE.Group(); o.add(new THREE.Mesh(g, segM)); for (const k of [-0.24, 0.24]) o.add(new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.03, 0.22).translate(RW / 2, Math.cos(k) * 2.93, Math.sin(k) * 2.93), dark)); put(o, 0, Y0, 0); return { o, a: -Math.PI + i * SEG }; });
// mud: in the chamber behind the cutter head, and pressed against the rock
const mudU = { clock: { value: 0 }, hot: { value: 0 }, rise: { value: -9 } }, mudM = paint('#ffffff', { rough: 0.4, uniforms: mudU, extraPars: 'uniform float clock, hot, rise;', extra: `if (wP.y > rise + .1 * n_v(vec2(wP.x * 2., clock))) discard; float a = n_f(wP.xy * vec2(1.3, .9) + vec2(-clock * .7, 0.)); vec3 c = vec3(.2, .11, .05) * (.5 + 1. * a); c = mix(c, vec3(1., .3, .03) * (.4 + .6 * a), hot * .8); diffuseColor.rgb = c; totalEmissiveRadiance += c * (.1 + .1 * hot);` });
const mud = quiet(put(new THREE.Mesh(new THREE.PlaneGeometry(2.75, 6.14), mudM), 0, Y0, 0.03)), headCap = put(new THREE.Group(), 0, Y0, 0); { const p = new Parts(); for (const [y, h] of [[-3.25, 0.55], [-1.7, 0.55], [-0.95, 1.9], [1.2, 0.55], [2.7, 0.55]]) p.add(boxG(0.5, h, 0.04), capM, move(-0.3, y, 0.05)); p.add(boxG(1.2, 0.9, 0.04), capM, move(-1.5, -0.45, 0.05)); headCap.add(quiet(p.build())); }
// trailing frames and two workers
const gantry = put(new THREE.Group(), 0, Y0, 0); { const p = new Parts(), y = paint('#cfa23c', { rough: 0.5 }), d = paint('#3a4147', { rough: 0.5, metal: 0.3 }), w = paint('#d9dad4', { rough: 0.5 }); for (let k = 0; k < 3; k++) { const x = -13.5 - k * 6; for (const dx of [-2.2, 2.2]) { p.add(boxG(0.2, 3.1, 0.2), y, move(x + dx, -2.1, -0.5)).add(boxG(0.2, 0.2, 1.7), y, move(x + dx, 0.95, -1.2)); } p.add(boxG(4.8, 0.16, 0.2), y, move(x, 0.98, -0.5)).add(boxG(4.8, 0.12, 0.16), y, move(x, -0.9, -0.5)).add(boxG(1.7, 1.5, 1), k % 2 ? w : d, move(x - 0.9, -2, -1.7)).add(boxG(1.4, 1.1, 1), k % 2 ? d : w, move(x + 1, -2, -1.7)); } gantry.add(p.build()); }
const crew = [[-9.9, -1.1, 1.3], [-11.1, -1.5, 1.9]].map(([x, z, r], i) => { const o = orang(i + 3); o.add(new THREE.Mesh(new THREE.SphereGeometry(0.17, 14, 8, 0, 6.3, 0, 1.6).translate(0, 1.68, 0), paint(i ? '#e9e6da' : '#d8b13f', { rough: 0.4 }))); o.position.set(x, -2.1, z); o.rotation.y = r; gantry.add(o); return o; });
const chips = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 0), paint('#9b9383', { rough: 0.95 }), 90); chips.frustumCulled = false; chips.userData.traffic = true; put(chips);

// 5. THE STREET ABOVE
const Z = -6.1; put(kedai(2, { seed: 4 }), -7.8, G, Z); put(kedai(3, { seed: 9 }), 10.4, G, Z); put(kedai(4, { seed: 2 }), -23.4, G, Z); put(kedai(5, { seed: 7 }), -53, G, Z); put(kedai(3, { seed: 12 }), 43, G, Z);
const slab = paint('#aaa599', { skin: 'batu', rough: 0.92, cut: true }); for (let x = -120; x < 20; x += 20) put(block(20, 0.16, 24, slab), x + 10, G - 0.02, -10); put(block(17.4, 0.16, 24, slab), 42.8, G - 0.02, -10);
{ // the opened house between them: a shop below, a bedroom above
  const p = new Parts(), w1 = paint('#e8dcc0', { skin: 'plaster', rough: 0.9, emissive: '#7a6544', emissiveIntensity: 0.28 }), w2 = paint('#a9c0bd', { skin: 'plaster', rough: 0.9, emissive: '#50625f', emissiveIntensity: 0.3 }), cutW = paint('#d8cdb6', { rough: 0.9 }), floor = paint('#8a5f3d', { skin: 'kayu', rough: 0.7 }), wood = paint(COLOR.kayu, { skin: 'kayu', rough: 0.65 }), tile = paint(COLOR.genting, { skin: 'genting', rough: 0.85 }), cloth = paint('#e9e4d8', { rough: 0.95 }), sheet = paint('#4f7489', { rough: 0.95 }), skinM = paint('#a5714f', { rough: 0.8 }), hair = paint('#1e1a18'), jar = ['#b98a4a', '#7b3f34', '#4d6a4f', '#d9b79a'].map((h) => paint(h, { rough: 0.35 }));
  p.add(boxG(5.2, 0.2, 5.6), paint('#b7a88f', { skin: 'batu' }), move(0, 0.02, 2.7)).add(boxG(5.2, 0.24, 5.6), floor, move(0, 3.25, 2.7)).add(boxG(5.2, 6.9, 0.2), w1, move(0, 0, 0));
  p.add(boxG(4.8, 3.03, 0.05), w2, move(0, 0.22, 0.13)); for (const s of [-1, 1]) p.add(boxG(0.2, 6.9, 11), w1, move(s * 2.5, 0, 0)).add(boxG(0.22, 6.9, 0.04), cutW, move(s * 2.5, 0, 5.52));
  p.add(boxG(5.2, 0.2, 0.05), cutW, move(0, 3.28, 5.51)).add(boxG(5.2, 0.2, 0.62), cutW, move(0, 0, 5.78));
  // shop: shelf with jars, counter, table and stools
  for (let k = 0; k < 4; k++) { p.add(boxG(2.6, 0.06, 0.4), wood, move(-0.9, 0.7 + k * 0.6, 0.4)); for (let i = 0; i < 8; i++) p.add(tubeG(0.1, 0.1, 0.3, 10), jar[(i * 3 + k) % 4], move(-2.05 + i * 0.32, 0.76 + k * 0.6, 0.42)); }
  p.add(boxG(1.5, 1, 0.7), wood, move(1.4, 0.2, 1.6)).add(tubeG(0.06, 0.06, 0.75, 8), wood, move(-0.4, 0.2, 4)).add(tubeG(0.6, 0.6, 0.06, 24), cloth, move(-0.4, 0.95, 4)); for (const [x, z] of [[-1.4, 4], [0.6, 4.1], [-0.4, 3.1]]) p.add(tubeG(0.17, 0.2, 0.5, 10), jar[1], move(x, 0.2, z));
  // bedroom: bed, sleeper, lamp, wardrobe, picture
  p.add(boxG(2.6, 0.32, 1.5), wood, move(-0.7, 3.5, 3.6)).add(boxG(0.12, 1, 1.5), wood, move(-2.02, 3.5, 3.6)).add(boxG(2.45, 0.24, 1.4), cloth, move(-0.7, 3.8, 3.6)).add(boxG(0.5, 0.16, 0.9), cloth, move(-1.65, 4.04, 3.6)).add(new THREE.SphereGeometry(0.19, 18, 14), skinM, move(-1.55, 4.32, 3.65)).add(new THREE.SphereGeometry(0.2, 16, 12, 0, 6.3, 0, 1.5), hair, move(-1.6, 4.33, 3.63, 0, 0, 0.9));
  p.add(boxG(0.5, 0.6, 0.5), wood, move(1.1, 3.49, 3.4)).add(boxG(1, 2, 0.6), wood, move(1.75, 3.49, 0.6)).add(boxG(0.9, 0.7, 0.05), cloth, move(-0.9, 5.2, 0.13)).add(boxG(0.75, 0.55, 0.05), jar[2], move(-0.9, 5.27, 0.15));
  const rise = 2.5, run = 6.2, len = Math.hypot(rise, run), tilt = Math.atan2(rise, run); for (const s of [0, Math.PI]) p.at(move(0, 6.9 + rise, 0, s, tilt), () => { p.add(boxG(5.18, 0.14, len), tile, move(0, -0.14, len / 2)); for (let k = 0; k < 13; k++) p.add(boxG(0.15, 0.1, len), tile, move(-2.4 + k * 0.4, 0, len / 2)); }); p.add(boxG(5.2, 0.22, 0.4), tile, move(0, 9.35, 0));
  put(p.build(), 0, G, Z);
  var blanket = put(new THREE.Mesh(new THREE.SphereGeometry(1, 26, 16), sheet), -0.35, G + 4.08, Z + 3.6), shade = paint('#ffe9bd', { emissive: '#ffcf7a', emissiveIntensity: 0 }), nightLamp = put(new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.24, 0.34, 18), shade), 1.1, G + 4.42, Z + 3.4); put(block(0.06, 0.2, 0.06, wood), 1.1, G + 4.08, Z + 3.4);
}
const roomLight = new THREE.PointLight('#ffc876', 0, 7, 1.6); roomLight.position.set(0.7, G + 5.1, Z + 4.4); put(roomLight, 0.7, G + 5.1, Z + 4.4);
const crackM = paint('#3a1712', { rough: 0.9 }), crack = []; { const pts = [[4.3, 0.3], [4.6, 1.3], [4.15, 2.2], [4.6, 3.1], [4.25, 4.0], [4.75, 5.0], [4.35, 5.8], [4.7, 7.0]], side = [[[4.75, 5.0], [5.5, 5.4], [5.7, 6.2]], [[4.6, 3.1], [5.4, 3.5], [5.8, 3.2]], [[4.15, 2.2], [3.5, 2.7], [3.3, 3.3]]]; const z = Z + 5.86; [pts, ...side].forEach((l, b) => l.slice(1).forEach((q, i) => { const [a, c] = [l[i], q], g = block(Math.hypot(c[0] - a[0], c[1] - a[1]) + 0.08, b ? 0.12 : 0.22, 0.05, crackM), o = put(new THREE.Group(), a[0], G + a[1], z); g.geometry.translate(Math.hypot(c[0] - a[0], c[1] - a[1]) / 2, 0, 0); o.add(g); o.rotation.z = Math.atan2(c[1] - a[1], c[0] - a[0]); crack.push({ o, at: (b ? 0.18 : 0) + i * 0.045 }); })); }
// roads: one over the cave, two to compare
for (const x of [HOLE, 62, 78]) for (let k = 0; k < (x === HOLE ? 6 : 5); k++) put(jalan(30, x === HOLE ? 8.4 : 7), x, G + 0.02, -15 - k * 30).rotation.y = Math.PI / 2;
const HX0 = HOLE - 3.5, HX1 = HOLE + 3.5, HZ = -5.4, tarM = paint('#55565a', { skin: 'aspal', rough: 0.95 }), slabs = []; { const r = random(5); for (let i = 0; i < 5; i++) for (let j = 0; j < 4; j++) { const w = 7 / 5, d = 5.4 / 4, o = put(block(w - 0.02, 0.32, d - 0.02, tarM), HX0 + (i + 0.5) * w, G - 0.16, HZ + (j + 0.5) * d); slabs.push({ o, x: o.position.x, z: o.position.z, a: r() - 0.5, b: r() - 0.5, d: r() * 0.22 }); } }
const victim = put(new THREE.Group()); { const c = car('#c9ccd0'); c.rotation.y = -Math.PI / 2; victim.add(c); }
const grains = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 0), paint('#7d5231', { rough: 1 }), 150); grains.frustumCulled = false; grains.userData.traffic = true; put(grains);
const puff = dust([{ t: T.hole + 0.12, x: HOLE, y: G + 0.3, z: -2.4, n: 26, spread: 7, rise: 5, life: 1.5 }], { hex: '#cbb596', dot: 2.2, opacity: 0.34 });
// road holes: seventeen on one road, one on the other (4.6 against 0.27 for every km)
const holeM = paint('#ffffff', { rough: 1, extra: 'float r = length(oP.xz) + (n_v(wP.xz * 1.3) - .5) * .34; if (r > .96) discard; float lit = smoothstep(-.5, .7, -oP.z); vec3 c = mix(vec3(.04, .028, .02), vec3(.36, .22, .125) * (.45 + .8 * lit) * (.7 + .6 * n_f(wP.xz * 2.)), smoothstep(.42, .78, r)); c = mix(c, vec3(.27, .27, .28), smoothstep(.86, .9, r)); diffuseColor.rgb = c;' });
const pits = []; { const r = random(12), add = (x, z, k, at) => { const o = put(new THREE.Mesh(new THREE.CircleGeometry(1, 40).rotateX(-Math.PI / 2), holeM), x, G + 0.175, z); o.castShadow = false; pits.push({ o, k, at }); for (let i = 0; i < 5; i++) { const a = r() * 6.28, b = put(block(0.3 + r() * 0.4, 0.16, 0.3 + r() * 0.3, tarM), x + Math.cos(a) * k * 1.02, G + 0.14, z + Math.sin(a) * k * 1.02); b.rotation.set(r() * 0.6, r() * 3, 0); pits.push({ o: b, k: 1, at: at + 0.05 }); } }; for (let i = 0; i < 17; i++) add(62 + (i % 2 ? 1.6 : -1.6) + (r() - 0.5) * 1.2, -5 - i * 4.3 - r() * 1.2, 1.2 + r() * 0.75, T.holes - 0.25 + i * 0.07); add(79.4, -31, 1.3, T.down + 0.1); }
// backdrop: more rows, flats, towers, the KL skyline in the haze
for (const [x, z, n, s, t] of [[-20, -34, 7, 21, 0], [5, -36, 4, 25, 0], [44, -34, 3, 31, 0], [-60, -40, 6, 33, 0], [-36, -62, 8, 41, 0], [8, -66, 5, 43, 0], [96, -20, 5, 51, -1], [96, -50, 5, 53, -1]]) put(kedai(n, { seed: s }), x, G, z).rotation.y = t * Math.PI / 2;
{ const r = random(7), hex = ['#5f7f92', '#6c8791', '#4f6d7c', '#7f8f94', '#8a8f8a'], ok = (x) => Math.abs(x - HOLE) > 26 && Math.abs(x - 62) > 22 && Math.abs(x - 78) > 22; for (let i = 0; i < 46; i++) { const z = -120 - r() * 520, x = (r() - 0.5) * (260 - z * 1.0), w = 15 + r() * 14; if (z > -330 && !ok(x) || Math.abs(x - z * 0.53) < 62 - z * 0.02) continue; put(bangunan(w, w * 0.8, 26 + r() * 36 - z * 0.03, { style: r() > 0.7 ? 'pangsa' : 'kaca', hex: hex[Math.floor(r() * 5)], seed: i }), x, G, z); } }
{ // the twin towers and the telecom tower, as far silhouettes
  const lobe = (r) => new THREE.Shape(Array.from({ length: 64 }, (_, i) => { const a = i / 64 * Math.PI * 2, k = r * (0.9 + 0.1 * Math.abs(Math.cos(a * 4))); return new THREE.Vector2(Math.cos(a) * k, Math.sin(a) * k); })), p = new Parts(), glass = paint('#a9bcc6', { rough: 0.25, metal: 0.35, extra: 'diffuseColor.rgb *= .72 + .4 * step(.42, fract(wP.y / 2.6));' }), tip = paint('#d5dde0', { rough: 0.3, metal: 0.4 });
  for (const s of [-1, 1]) { let y = 0; for (const [r, h] of [[11, 58], [9.8, 16], [8.4, 12], [6.6, 9], [4.6, 7], [2.6, 5]]) { p.add(new THREE.ExtrudeGeometry(lobe(r), { depth: h, bevelEnabled: false }).rotateX(-Math.PI / 2), glass, move(s * 17, y, 0)); y += h; } p.add(tubeG(0.9, 0.15, 19, 10), tip, move(s * 17, y, 0)); }
  p.add(boxG(18, 3, 4), tip, move(0, 40, 0)); { const o = put(p.build(), -232, G, -430); o.scale.setScalar(0.44); }
  const q = new Parts(), shaft = paint('#d3cfc4', { rough: 0.8 }); q.add(tubeG(4.4, 2.8, 62, 28), shaft).add(tubeG(3, 9, 6, 32), shaft, move(0, 60, 0)).add(tubeG(9, 9, 5, 32), glass, move(0, 66, 0)).add(tubeG(9, 3, 5, 32), shaft, move(0, 71, 0)).add(tubeG(1.5, 0.3, 28, 10), tip, move(0, 76, 0)); { const o = put(q.build(), -176, G, -430); o.scale.setScalar(0.46); }
}
const lane = (x, z) => z < -1 && Math.abs(x - HOLE) > 9 && Math.abs(x - 62) > 8 && Math.abs(x - 78) > 8;
trees('payung', 34, { seed: 12, near: 60, far: 330, keep: (x, z) => lane(x, z) && z < -78, scale: [0.8, 1.2] }); trees('rimbun', 60, { seed: 8, near: 60, far: 330, keep: (x, z) => lane(x, z) && z < -78, scale: [0.6, 1] });
trees('rimbun', 0, { seed: 33, at: [[-34, -19, 0.55], [-21, -21, 0.5], [-10, -20, 0.55], [4, -21, 0.5], [16, -20, 0.55], [36, -20, 0.5], [50, -20, 0.55], ...Array.from({ length: 9 }, (_, i) => [70, -6 - i * 9.5, 0.42 + 0.06 * (i % 3)]), ...Array.from({ length: 7 }, (_, i) => [53.6, -26 - i * 10, 0.5]), ...Array.from({ length: 7 }, (_, i) => [87, -8 - i * 11, 0.45])] });
trees('renek', 0, { seed: 19, at: Array.from({ length: 30 }, (_, i) => [70 + (i % 3 - 1) * 1.2, -4 - i * 2.9, 0.5]) }); forest(700, { near: 340, far: 900, keep: (x, z) => z < 0 });
for (const [x, z] of [[20.8, -2], [33.2, -9], [20.8, -22], [33.2, -30], [55.8, -3], [68.2, -14], [71.8, -3], [84.2, -14], [55.8, -32], [84.2, -36]]) put(lampu(5), x, G, z);
[[-4.4, -1.2, 0.4], [7.6, -1.3, 2.2], [8.4, -1.5, 4.4], [15.2, -1.2, 1], [-11.4, -1.3, 0], [19.4, -8, 1.4], [35.6, -7.2, 3], [-17, -1.4, 2.7]].forEach(([x, z, a], i) => { put(orang(i + 1), x, G + 0.16, z).rotation.y = a; });
const cars = fleet(90, { detail: 200 }), plinth = put(new THREE.Group()), LIKE = 24.4; { const h = teres(1, { seed: 3 }), base = block(8.4, 0.7, 17, paint('#6f5a40', { skin: 'plaster', rough: 0.95 })); h.position.set(0, 0, 6); base.position.set(0, -0.7, 9); plinth.add(h, base); plinth.position.set(LIKE, Y0 - 3.3, 0.4); }
const train = put(new THREE.Group(), 0, Y1 - 2.0, -1.4); { const o = tren({ cars: 2 }); o.rotation.y = Math.PI / 2; train.add(o); }

// 6. STATE OF THE MACHINE.  H(t) = where its face is.
const HB = 13.6, E0 = HB - 5.2, STOP = 23.1, SWAP = T.holes + 1, SPIN = Math.PI * 2 * 7 / END; lineU.phase.value = E0 % RW;
const H = (t) => {
  if (t > SWAP) return 0.5 - 0.5 * (END - t);
  if (t < T.below - 0.3) return 0.5 + 0.5 * t;
  if (t < BACK) return mix(0.5 + 0.5 * (T.below - 0.3), 20.6, ramp(t, T.below - 0.3, T.slip - 0.2)) + 2.2 * ramp(t, T.slip, T.run + 0.4);
  if (t < T.push) return 12 + 1.6 * ramp(t, T.front, T.back + 0.1);
  return HB + RW * ramp(t, T.push + 0.25, T.go + 0.75) + (STOP - HB - RW) * ramp(t, T.secret - 0.2, T.mud + 0.5);
};
const order = [0, 1, 6, 2, 5, 3, 4], placeAt = (n) => mix(T.fix - 0.15, T.ring + 0.05, n / 6.6);

// 7. CAMERA
const B = (x0, x1, y0, y1, z0 = -3.4, z1 = 3.4) => box3(x0, x1, y0, y1, z0, z1), low = Y0 - 3.5;
const HOOK = { see: B(-7.5, 8, low, G + 12, -4, 1), turn: 28, tilt: 6, fill: 1 };
drone([
  { t: 0, ...HOOK },
  { t: T.above, see: B(-6.5, 8, low, G + 10.4, -4, 1), turn: 12, tilt: 6 },
  { t: T.crack + 0.1, see: B(-3, 9, G - 1.5, G + 10, -4, 0), turn: 2, tilt: 8, fill: 0.95 },
  { t: T.rock, see: B(14, 38, Y0 - 5, G + 3, -1, 0), turn: -10, tilt: 5, fill: 1 },
  { t: T.cave, see: B(20, 46, Y0 - 9, G - 3, -1, 0), turn: -22, tilt: 4, fill: 1 },
  { t: T.run, see: B(18, 34, low, G + 2, -2, 1), turn: 4, tilt: 5, fill: 1 },
  { t: T.hole + 0.15, see: B(20, 34, Y0 + 0.5, G + 4, -6, 0), turn: 18, tilt: 15, fill: 1 },
  { t: T.machine, see: B(5.5, 12.5, Y0 - 3.4, Y0 + 3.4), turn: 50, tilt: 5, fill: 0.98 },
  { t: T.first + 0.5, see: B(4, 12.8, Y0 - 3.4, Y0 + 3.4), turn: 38, tilt: 7, fill: 0.95 },
  { t: T.house + 0.4, see: B(4, 28, Y0 - 3.6, Y0 + 5.4, -2, 10), turn: 17, tilt: 5, fill: 1 },
  { t: T.front + 0.6, see: B(8.5, 14.2, Y0 - 3.4, Y0 + 3.4), turn: 46, tilt: 5, fill: 1 },
  { t: T.fix + 0.2, see: B(5, 14, Y0 - 3.4, Y0 + 3.4), turn: -30, tilt: 6, fill: 1 },
  { t: T.ring + 0.1, see: B(6.5, 12.5, Y0 - 3.4, Y0 + 3.4), turn: -44, tilt: 7, fill: 1 },
  { t: T.push + 0.5, see: B(6, 15.6, Y0 - 3.4, Y0 + 3.4), turn: -14, tilt: 5, fill: 1 },
  { t: T.mud + 0.3, see: B(17, 29, Y0 - 3.5, Y0 + 5, -3, 0), turn: 10, tilt: 5, fill: 1 },
  { t: T.plug + 0.5, see: B(19, 34, Y0 - 2.5, G + 3.5, -3, 0), turn: 2, tilt: 6, fill: 1 },
  { t: T.holes + 0.65, see: B(56, 84, G, G + 2, -52, -6), turn: 10, tilt: 32, fill: 1 },
  { t: T.num + 0.35, see: B(57, 83, G, G + 2, -46, -6), turn: 3, tilt: 36, fill: 1 },
  { t: T.end + 1.45, see: B(-9, 9, Y1 - 3.4, G + 9, -3, 0), turn: -12, tilt: 4, fill: 1 },
  { t: T.under + 0.55, see: B(-5, 5, Y0 - 1, G + 8, -4, 0), turn: 4, tilt: 6, fill: 1 },
  { t: END, ...HOOK },
]);

// 8. EVERY FRAME
const hump = (t, a, b, e = 0.3) => ramp(t, a, a + e) * (1 - ramp(t, b - e, b)), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), EU = new THREE.Euler(), V = new THREE.Vector3(), S = new THREE.Vector3();
const spot = (m, i, x, y, z, k, a = 0) => m.setMatrixAt(i, M.compose(V.set(x, y, z), Q.setFromEuler(EU.set(a, a * 1.7, a * 0.6)), S.setScalar(Math.max(k, 0))));
const rnd = random(77), grain = Array.from({ length: 150 }, () => [rnd(), rnd(), rnd(), rnd()]), traffic = Array.from({ length: 22 }, (_, i) => ({ road: [HOLE, 78, 78][i % 3], up: i % 2, at: i / 22 + (i % 2) * 0.5 + rnd() * 0.02, id: Math.floor(rnd() * 900), laps: 2 }));
let headNow = 0;
function update(t) {
  const h = H(t), bad = t < BACK ? t : 0, late = t > SWAP; headNow = h;
  // machine: taken apart on the rewind and put together on "cipta"
  const made = t > BACK && t < T.first, k1 = made ? ramp(t, T.build - 0.55, T.build + 0.25) : 1, k2 = made ? ramp(t, T.build + 0.05, T.machine + 0.1) : 1;
  tbm.position.x = h; body.visible = k1 > 0.01; body.position.x = -11 * (1 - k1); wheel.visible = k2 > 0.01; wheel.position.set(8 * (1 - k2), 0, 0); wheel.rotation.x = -(SPIN * t + 1.5 * ramp(t, T.front, T.back) * 3.2);
  cutU.cutX.value = late ? -999 : mix(mix(-999, h - 9.2, t > T.front + 0.3 ? 1 : 0), h - 0.95, ramp(t, T.back - 0.25, T.fix + 0.1)) + 3 * ramp(t, T.mud - 0.35, T.mud + 0.15); if (t < T.back - 0.25) cutU.cutX.value = -999;
  const clear = t > BACK && t < T.back ? 7.2 * (1 - ramp(t, T.front - 0.45, T.front + 0.1)) : 0; U.face.value = h + 0.16 + clear; endRock.position.x = U.face.value;
  // lining, ring, jacks
  const during = t > T.back - 0.3 && t < T.go + 0.95, end = during ? E0 : h - 5.2; lineU.end.value = made ? 12 - 5.2 - 4 * (1 - k1) : end;
  let turn = 0; pieces.forEach((s) => { s.o.visible = false; }); order.forEach((id, n) => { const at = placeAt(n), k = ramp(t, at - 0.22, at + 0.1), out = ramp(t, at, at + 0.14), s = pieces[id]; s.o.visible = during && k > 0.01; const a = mix(-Math.PI, s.a, k); if (s.o.visible && out < 1 || t > at) turn = a; const lift = mix(0.62, 1, Math.max(out, 0)); s.o.position.x = E0 - 3 * (1 - k); s.o.rotation.x = a; s.o.scale.set(1, lift, lift); });
  segHide.value = mix(3.6, 0.03, ramp(t, T.go + 0.1, T.go + 0.7)); arm.visible = beam.visible = !late && t > T.front && t < T.mud + 1; arm.position.x = (during ? E0 : h - 5.2) + RW / 2; arm.rotation.x = turn; beam.position.x = h - 4.6;
  const ringOn = ramp(t, T.ring + 0.15, T.push), shoe = during ? mix(h - 4.4, E0 + RW + 0.1, t < T.push ? ringOn * 0 + ramp(t, T.ring + 0.2, T.push + 0.2) : 1) : h - 3.6 + 0.0; const rod = Math.max(0.05, h - 3.45 - (during ? Math.max(shoe, E0 + RW + 0.1) : h - 5.1)); jackRods.scale.x = rod; shoes.position.x = -3.45 - rod;
  gantry.position.x = made ? 12 - 5 * (1 - k1) : during ? HB : h; gantry.visible = true;
  // mud
  const m = late ? 0 : ramp(t, T.mud - 0.1, T.mud + 0.8); mud.visible = headCap.visible = !late && t > T.mud - 0.1; mud.position.x = h - 0.83; headCap.position.x = h; mudU.rise.value = Y0 - 3.2 + 6.4 * m; mudU.clock.value = t; mudU.hot.value = 0.9 * hump(t, T.hold, T.plug + 1.1, 0.25);
  // chips from the cutter head
  for (let i = 0; i < 90; i++) { const g = grain[i], u = (t * (0.9 + g[2]) + g[3]) % 1, on = t < BACK ? (t < 4 ? 0.7 : 0) : hump(t, T.front + 0.1, T.back + 0.2); const a = g[0] * 6.28; spot(chips, i, h + 0.15 + 0.5 * u * g[1], Y0 + Math.sin(a) * 3 * Math.sqrt(g[1]) - 3 * u * u, 0.15 + Math.abs(Math.cos(a)) * 2.6 * u, on * (0.05 + 0.09 * g[2]) * (1 - u), u * 6); } chips.instanceMatrix.needsUpdate = true;
  // caves
  CAVES.forEach(([x, y, a, b, lv, d], i) => { const o = late ? 0 : grow(t, T.inside + d * 0.95, 0.5), F = fillU[i]; U.open.value[i] = Math.min(o, 1.04); size(bowls[i].bowl, o); bowls[i].bowl.scale.set(a * 1.2 * o || 0.001, b * 1.2 * o || 0.001, a * 0.85 * o || 0.001); bowls[i].sheet.visible = o > 0.3; F.clock.value = t; F.level.value = y + b * lv; F.hot.value = 0; F.tone.value.set('#3b8296'); });
  const c1 = CAVES[0], F = fillU[0]; if (bad > T.slip) { const s = ramp(bad, T.run - 0.1, T.road + 0.5); if (s > 0) { F.tone.value.set('#59371f'); F.level.value = mix(c1[1] - c1[3] * 0.95, c1[1] + 1.9, s); } }
  if (t > T.hold && !late) { const s = ramp(t, T.plug - 0.35, T.plug + 0.75); if (s > 0) { F.tone.value.set('#4a2c17'); F.level.value = mix(c1[1] - c1[3], c1[1] + c1[3] * 1.3, s); F.hot.value = 0.95 * hump(t, T.plug - 0.1, T.plug + 1.5, 0.3); } }
  U.hit.value = 0.9 * hump(t, T.cave, T.cave + 0.65, 0.18) + (t < BACK ? hump(t, T.run - 0.1, T.hole - 0.3, 0.3) : 0);
  // the example: soil runs into the cave, the hollow climbs, the road falls in
  const climb = ramp(bad, T.run, T.road + 0.25), fell = Math.max(0, bad - T.hole); U.loose.value = ramp(bad, T.run - 0.3, T.run + 0.2); U.voidLow.value = bad > T.run ? Y0 + 4 + 0.4 * climb : 99; U.voidTop.value = bad > T.run ? mix(Y0 + 4.4, fell > 0 ? G + 1 : G - 0.75, climb) : -99;
  const broken = bad > T.road - 0.1; pit.holes.value[0].set(HX0, broken ? HX1 : HX0, HZ, 0.5);
  slabs.forEach(({ o, x, z, a, b, d }) => { o.visible = broken; const mid = 1 - ((x - HOLE) / 3.5) ** 2, u = Math.max(0, fell - d), y = Math.max(G - 6.4 + 1.6 * Math.abs(a) + 0.3 * Math.abs(x - HOLE), G - 0.16 - 0.55 * mid * ramp(bad, T.road, T.hole) - 11 * u * u); const sp = clamp((G - y) / 5); o.position.set(x * (1 - 0.25 * sp) + HOLE * 0.25 * sp, y, z); o.rotation.set(a * 2.4 * sp, b * 2 * sp, (x - HOLE) * -0.06 * ramp(bad, T.road, T.hole) + b * 2.6 * sp); });
  { const u = Math.max(0, fell - 0.1), k = clamp(u / 0.55), e = k * k; victim.position.set(HOLE - 1.9, G + 0.16 - 3.1 * e - 0.4 * ramp(bad, T.road, T.hole) * 0.6, -3.2 + 0.7 * e); victim.rotation.set(0.72 * e, 0, 0.16 * e); victim.visible = true; }
  for (let i = 0; i < 150; i++) { const g = grain[i], on = hump(bad, T.run - 0.05, T.hole + 0.7, 0.2), u = (bad * 1.5 + g[3]) % 1, top = U.voidTop.value, foot = F.level.value; spot(grains, i, HOLE + (g[0] - 0.5) * 3.2, mix(top, foot, u * u), -0.1 - g[1] * 1.6, on * (0.07 + 0.17 * g[2]), u * 5 + g[0] * 6); } grains.instanceMatrix.needsUpdate = true; puff.set(t < BACK ? t : -1);
  flash(tarM, t, [[T.hole - 0.1, COLOR.merah]]);
  // house, crack, lamp, sleeper
  const cr = hump(t, T.crack - 0.12, T.crack + 0.85, 0.2); crack.forEach(({ o, at }) => { const k = ramp(t, T.crack - 0.1 + at, T.crack + 0.02 + at) * (1 - ramp(t, T.crack + 0.6, T.crack + 0.85)); o.visible = k > 0.01; o.scale.set(Math.max(k, 0.01), 1, 1); }); flash(crackM, t, [[T.crack, COLOR.merah]]);
  const lit = hump(t, T.under, END, 0.35); shade.emissiveIntensity = 2.6 * lit; roomLight.intensity = 16 * lit; const br = 1 + 0.07 * Math.sin(t * Math.PI * 2 * 10 / END); blanket.scale.set(1.02, 0.3 * br, 0.62);
  // comparison house, two roads, traffic, train
  const like = Math.min(ramp(t, T.tall + 0.35, T.tall + 0.95), 1 - ramp(t, T.front - 0.25, T.front + 0.25)); size(plinth, 0.92 * grow(t, T.tall + 0.3, 0.7) * (1 - ramp(t, T.front - 0.3, T.front + 0.15))); if (like <= 0.001) plinth.visible = false;
  pits.forEach(({ o, k, at }) => { const g = t > T.end + 0.8 ? 0 : grow(t, at, 0.35); size(o, g * k); });
  cars.begin(); traffic.forEach((c) => { const L = c.road === HOLE ? 150 : 120, d = ((c.at + (c.laps * t) / END) % 1) * L, z = c.up ? -8 - d : -8 - L + d; cars.add({ x: c.road + (c.up ? -2 : 2), y: G + 0.16, z, turn: c.up ? 0 : Math.PI, id: c.id, size: ramp(d, 0, 4) * (1 - ramp(d, L - 4, L)) }); }); [[60, -13.5, 1], [60, -31, 5], [64, -22, 9], [64, -45, 14]].forEach(([x, z, id]) => cars.add({ x, y: G + 0.16, z, turn: x === 60 ? 0 : Math.PI, id, brake: 1 })); cars.end();
  const run = clamp((t - T.end - 0.1) / 2.5), tx = mix(-46, 56, run); train.visible = run > 0 && run < 1; train.position.x = tx; U.train.value = tx; U.win.value = train.visible ? 25 : 0; lineU.near.value = tx; lower.visible = train.visible;
}

// 9. NAMES ON SCREEN
const tag = (t, text, t0, t1) => { const k = hump(t, t0, t1, 0.2); if (k <= 0) return; const u = W / 1080; pen.save(); pen.scale(u, u); pen.globalAlpha = k; pen.font = '600 32px Inter, sans-serif'; const w = pen.measureText(text).width + 44; pen.fillStyle = 'rgba(18,22,28,.78)'; pen.beginPath(); pen.roundRect(540 - w / 2, 150, w, 62, 31); pen.fill(); pen.fillStyle = '#f6f0e4'; pen.textAlign = 'center'; pen.textBaseline = 'middle'; pen.fillText(text, 540, 183); pen.restore(); };
function overlay(t) {
  blink(t, BACK - 0.17);
  tag(t, 'Contoh', T.slip, BACK - 0.05);
  label(t, [24, G - 7.2, 0], 'Batu kapur', T.rock, T.cave - 0.1, [-150, -150]);
  label(t, [37.2, Y0 - 1, 0], 'Rongga', T.cave - 0.05, T.slip + 0.3, [130, -190]);
  label(t, [headNow - 4, Y0 + 2.6, 2], 'Variable Density TBM', T.first, T.tall + 0.1, [-60, -190]);
  label(t, [headNow - 3, Y0 + 3.28, 0.3], '6.6 meter', T.tall + 0.35, T.front - 0.2, [60, -150]);
  label(t, [headNow, Y0 + 1.6, 1.6], 'Kepala pemotong', T.front + 0.1, T.back - 0.05, [-120, -230]);
  label(t, [E0 + 0.8, Y0 + 3.05, 0], 'Dinding konkrit', T.fix + 0.1, T.push - 0.1, [-90, -120]);
  label(t, [headNow - 3.9, Y0, -2.7], 'Jek', T.push + 0.05, T.go + 0.8, [90, -330]);
  label(t, [headNow - 1.7, Y0 + 1.7, 0], 'Lumpur pekat', T.mud + 0.25, T.plug, [-130, -260]);
  label(t, [HOLE + 1.6, Y0 + 2.4, 0], 'Rongga disumbat', T.plug + 0.25, T.result + 0.35, [60, 230]);
  label(t, [62, G, -14], 'Cara lama', T.holes, T.end + 0.05, [-60, 230]); label(t, [78, G, -14], 'Mesin ni', T.holes + 0.3, T.end + 0.05, [60, 230]);
  board(t, [70, G, -48], [-190, -330], 'Lubang jalan', `−${Math.round(95 * ramp(t, T.down, T.num + 0.7))}%`, 'menurut kontraktor', T.down - 0.1, T.end + 0.15, { zoom: 1.15, hot: t > T.num });
}
film3d({ duration: END, update, overlay, sfx: [
  { type: 'gemuruh', at: 0.05, gain: 0.7 }, { type: 'angin', from: 0, to: 3, gain: 0.5 }, { type: 'retak', at: T.crack, gain: 0.9 }, { type: 'desir', at: T.below - 0.3 }, { type: 'pop', at: T.inside + 0.1 }, { type: 'pop', at: T.inside + 0.5, gain: 0.8 }, { type: 'pop', at: T.inside + 0.9, gain: 0.7 }, { type: 'ting', at: T.cave, gain: 0.7 },
  { type: 'gemuruh', at: T.run }, { type: 'retak', at: T.road, gain: 0.8 }, { type: 'hentak', at: T.hole }, { type: 'retak', at: T.hole + 0.1 }, { type: 'desir', at: BACK - 0.1 }, { type: 'desir', at: T.build - 0.4 }, { type: 'hentak', at: T.machine, gain: 0.9 }, { type: 'ting', at: T.first, gain: 0.8 }, { type: 'pop', at: T.tall + 0.4 },
  { type: 'gemuruh', at: T.front, gain: 0.9 }, { type: 'desir', at: T.back - 0.2 }, ...order.map((_, n) => ({ type: 'ketuk', from: placeAt(n) + 0.08, to: placeAt(n) + 0.2, gain: 0.9 })), { type: 'ting', at: T.ring + 0.1, gain: 0.8 }, { type: 'derit', from: T.push, to: T.go + 0.8, gain: 0.8 }, { type: 'hentak', at: T.go + 0.8, gain: 0.5 },
  { type: 'desir', at: T.secret }, { type: 'air', from: T.mud, to: T.plug + 1, gain: 0.8 }, { type: 'ting', at: T.plug + 0.7 }, { type: 'desir', at: T.result }, ...[0, 1, 2, 3, 4].map((i) => ({ type: 'pop', at: T.holes - 0.2 + i * 0.24, gain: 0.7 })), { type: 'ting', at: T.num + 0.3 }, { type: 'desir', at: T.end, gain: 0.8 }, { type: 'angin', from: T.end + 0.2, to: T.end + 2.6, gain: 1.1 }, { type: 'pop', at: T.under + 0.1, gain: 0.8 }, { type: 'gemuruh', at: T.under + 0.3, gain: 0.5 },
] });
