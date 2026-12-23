// "Kau tekan flush. Ke mana dia pergi?"  One long cut through the ground along x: house (-72), sewer, treatment plant (22..104), river (120).
import {
  THREE, voice, world, grounds, box3, drone, film3d, followShadows, put, block, tube, paint, size, COLOR, flash, streaks, burst, foam, groundCut, group, Parts, move, boxG, tubeG, rods, tinted, pit, water,
  trees, grass, forest, kedai, teres, lampu, orang, random, fleet, boat, grow, ramp, mix, clamp, label, board, noise,
} from 'dron';

// 1. BEATS
const say = await voice();
const END = 40.75;
const T = {
  flush: 0.28, where: say('mana'), go: say('pergi'), notRiver: say('bukan'), river1: say('sungai'), down: say('turun'), under: say('bawah'), pipe: say('paip'), slope: say('condong'), flows: say('mengalir'),
  net: say('semenanjung'), long: say('panjang'), km: say('kilometer') - 1, but: say('tapi'), thing: say('benda'), wipe: say('tisu'), oil: say('minyak'), stuck: say('tersumbat'), pass: say('lepas'), plant: say('loji'), trash: say('sampah'), screened: say('ditapis'), sand: say('pasir'), sinks: say('tenggelam'),
  then: say('lepas', 2), bugs: say('bakteria'), eat: say('makan'), hours: say('sampai', 2), dirty: say('yang', 3), settle: say('mendap'), clear: say('jernih'), top: say('kekal'), free: say('baru'), out: say('dilepaskan'), river: say('sungai', 2), so: say('jadi', 2), honest: say('jujur'), who: say('siapa'),
};

// 2. WORLD.  G = street level. Everything behind z = 0 is whole, everything in front of it is cut away.
const G = 3, HX = -72, F1 = G + 0.25, F2 = G + 3.45, SCREEN = 42.5, CLOG = -1;
world({ ground: grounds.sungai({ half: 40, centre: 160 }), water: 'sungai', flow: [0, 1], mood: 'siang', shadowReach: 70 });
followShadows(); water.material.uniforms.dryX.value = 105;
const sewer = (x) => G - 3.7 - 5.6 * (x + 58) / 80;                                   // centre line of the main sewer, falling to the right
const WELL = [22, 30.2], CHAN = [38, 47], GRIT = [47, 57], AIR = [60, 82], CL = { x: 95, r: 9 }, LEVEL = { well: G - 8.1, chan: G - 0.35, air: G - 0.45, cl: G - 0.6 };
const SCREW = [[26, G - 9.7], [37.4, G + 0.3]];
const f = (n) => Number(n).toFixed(3), inBox = (x0, x1, y) => `if (wP.x > ${f(x0)} && wP.x < ${f(x1)} && wP.y > ${f(y)}) discard;`;
const near = ([ax, ay], [bx, by], r) => `{ vec2 a = vec2(${f(ax)}, ${f(ay)}), d = vec2(${f(bx - ax)}, ${f(by - ay)}); float k = clamp(dot(wP.xy - a, d) / dot(d, d), 0., 1.); if (length(wP.xy - a - d * k) < ${f(r)}) discard; }`;
const R0 = 0.27, R1 = 1.2;
const round = (pts, r) => { const out = [pts[0]]; for (let i = 1; i < pts.length - 1; i++) { const [a, b, c] = [pts[i - 1], pts[i], pts[i + 1]], la = Math.hypot(a[0] - b[0], a[1] - b[1]), lc = Math.hypot(c[0] - b[0], c[1] - b[1]), q = Math.min(r, la / 2, lc / 2), p = [b[0] + (a[0] - b[0]) * q / la, b[1] + (a[1] - b[1]) * q / la], s = [b[0] + (c[0] - b[0]) * q / lc, b[1] + (c[1] - b[1]) * q / lc]; for (let k = 0; k <= 8; k++) { const u = k / 8; out.push([(1 - u) ** 2 * p[0] + 2 * u * (1 - u) * b[0] + u * u * s[0], (1 - u) ** 2 * p[1] + 2 * u * (1 - u) * b[1] + u * u * s[1]]); } } out.push(pts.at(-1)); return out; };
const HOUSE = round([[HX + 1.24, F2 + 0.36], [HX + 1.24, F2 - 0.68], [HX + 3.0, F2 - 0.8], [HX + 3.0, G - 1.3], [-63.4, G - 1.75], [-63.4, G - 1.85], [-59, G - 2.1], [-58, G - 2.6], [-58, sewer(-58) + 0.2]], 0.42);
const MAIN = [[-124, sewer(-124)], [22.4, sewer(22.4)]], OUT = round([[104, G - 0.95], [108, G - 1.1], [115.6, G - 1.75]], 1);
const cut = groundCut({ x: -6, half: 118, z0: 0, z1: 320, top: G + 0.05, depth: 30, soft: 2,
  layers: [[0.9, '#4a3a2a'], [3.2, '#8c7152'], [8.6, '#9a8468'], [13.5, '#77654f'], [19, '#8a6f50'], [31, '#5c4c3d']],
  carve: [...HOUSE.slice(0, -1).map((p, i) => near(p, HOUSE[i + 1], R0 + 0.02)).filter((_, i) => HOUSE[i + 1][1] < G + 0.4), near(...MAIN, R1 + 0.02), ...OUT.slice(0, -1).map((p, i) => near(p, OUT[i + 1], 0.55)), inBox(-64.4, -62.4, G - 2.4), inBox(WELL[0], WELL[1], G - 11), near(SCREW[0], SCREW[1], 1.75), inBox(CHAN[0] - 1, CHAN[1], G - 2.6), inBox(GRIT[0], GRIT[1], G - 6), inBox(AIR[0], AIR[1], G - 7.8), inBox(CL.x - CL.r, CL.x + CL.r, G - 8.2)].join('\n') });
[[WELL[0], 38, -4, 1], [CHAN[0] - 1, GRIT[1], -4, 1], [AIR[0], AIR[1], -12, 1], [CL.x - CL.r - 0.4, CL.x + CL.r + 0.4, -CL.r - 0.4, 1], [-64.4, -62.4, -1.2, 1]].forEach((h, i) => pit.holes.value[i].set(...h));

// 3. OBJECTS
const inst = (geo, mat, n, cast = false) => { const m = new THREE.InstancedMesh(geo, mat, n), M = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), p = new THREE.Vector3(), s = new THREE.Vector3(); m.frustumCulled = false; m.userData.traffic = true; m.castShadow = cast; m.receiveShadow = true; m.at = (i, x, y, z, k = 1, rx = 0, ry = 0, rz = 0, ky = k, kz = k) => m.setMatrixAt(i, M.compose(p.set(x, y, z), q.setFromEuler(e.set(rx, ry, rz)), k > 0.001 ? s.set(k, ky, kz) : s.set(0, 0, 0))); m.done = () => { m.instanceMatrix.needsUpdate = true; }; put(m); m.castShadow = cast; return m; };
const conc = paint('#c4bfb1', { skin: 'plaster', rough: 0.92 }), concCut = paint('#d9d4c6', { rough: 0.9, emissive: '#5c584e', emissiveIntensity: 0.35 }), steel = paint('#9aa0a3', { skin: 'logam', rough: 0.4, metal: 0.6 }), dark = paint('#2a2e32', { rough: 0.5, metal: 0.3 }), white = paint('#efeee8', { rough: 0.35 }), pvc = paint('#d9dcd8', { rough: 0.45, side: THREE.DoubleSide, emissive: '#6d706c', emissiveIntensity: 0.3 }), rail = paint('#d2a63c', { rough: 0.5 }), wood = paint(COLOR.kayu, { skin: 'kayu', rough: 0.7 });

// -- pipes: the back half of a tube, its cut edge, and the water seen from the side
function stations(pts, step = 0.2) { const out = []; let s = 0; for (let i = 0; i < pts.length - 1; i++) { const [a, b] = [pts[i], pts[i + 1]], L = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.ceil(L / step)); for (let k = i ? 1 : 0; k <= n; k++) out.push([a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n, s + L * k / n]); s += L; } return out.map((p, i) => { const a = out[Math.max(0, i - 1)], b = out[Math.min(out.length - 1, i + 1)], L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return { x: p[0], y: p[1], s: p[2], nx: -(b[1] - a[1]) / L, ny: (b[0] - a[0]) / L }; }); }
const strip = (list, rows, point, mat) => { const P = [], U = [], I = []; list.forEach((p) => { for (let j = 0; j <= rows; j++) { const [x, y, z, v] = point(p, j / rows); P.push(x, y, z); U.push(p.s, v); } }); const w = rows + 1; for (let i = 0; i < list.length - 1; i++) for (let j = 0; j < rows; j++) { const a = i * w + j; I.push(a, a + w, a + 1, a + 1, a + w, a + w + 1); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); g.computeVertexNormals(); const m = new THREE.Mesh(g, mat); m.userData.skip = true; return m; };
const rimMat = paint('#eceae2', { rough: 0.6, side: THREE.DoubleSide, emissive: '#77746b', emissiveIntensity: 0.35 });
function pipe(pts, R, wall, mat, u, z = 0) {
  const list = stations(pts, Math.max(0.12, R * 0.5));
  put(strip(list, 14, (p, k) => { const a = (k - 0.5) * Math.PI; return [p.x + p.nx * Math.sin(a) * R, p.y + p.ny * Math.sin(a) * R, z - Math.cos(a) * R, 0]; }, mat));
  for (const s of [-1, 1]) { const m = put(strip(list, 1, (p, k) => { const r = s * (R + k * wall); return [p.x + p.nx * r, p.y + p.ny * r, z + 0.03, 0]; }, rimMat)); m.castShadow = false; }
  const m = put(strip(list, 6, (p, k) => { const v = k * 2 - 1; return [p.x + p.nx * v * R, p.y + p.ny * v * R, z - 0.06, v]; }, flowMat(u))); m.castShadow = false; m.receiveShadow = false; return { list, water: m, length: list.at(-1).s };
}
/** Water in a pipe. level -1 = empty, 1 = full. A surge of length `len` ends at `head`; behind `clogAt` the pipe can fill up. */
function flowMat(u) {
  const m = paint('#ffffff', { rough: 0.25, side: THREE.DoubleSide, uniforms: u, extraPars: 'uniform float run, level, head, len, bump, clogAt, clog, hit; uniform vec3 tone, hitCol;',
    extra: `float s = vUv.x, v = vUv.y; float back = head - s; float surge = smoothstep(-.35, .25, back) * smoothstep(len, len * .55, back);
      float L = mix(level, max(level, bump), surge); L = mix(L, 1.05, clog * smoothstep(clogAt + .2, clogAt - .8, s) * smoothstep(clogAt - 26. * clog, clogAt - 26. * clog + 9., s)); L = mix(L, max(-1., L - .5), clog * smoothstep(clogAt + .2, clogAt + 1.4, s));
      float wave = (n_f(vec2(s * 1.3 - run * 1.1, 2.)) - .5) * .34 * smoothstep(-1.02, -.7, L); if (v > L + wave) discard;
      float edge = smoothstep(.2, .02, L + wave - v), st = n_f(vec2(s * .75 - run, v * 3.2)), fine = n_v(vec2(s * 2.4 - run * 2.2, v * 7.));
      vec3 c = tone * (.62 + .55 * st + .18 * fine); c = mix(c, tone * 1.5 + .12, edge * .75); c += .16 * smoothstep(.68, .86, st) ; c = mix(c, hitCol * (.55 + .5 * st), hit * .5 * smoothstep(clogAt + 1., clogAt - .5, s));
      diffuseColor.rgb = c; totalEmissiveRadiance += c * .42;` });
  m.defines = { ...m.defines, USE_UV: '' }; return m;
}
const MURK = '#6e6148', flow = (o) => Object.fromEntries(Object.entries({ run: 0, level: -1.2, head: -9, len: 5, bump: 1, clogAt: -999, clog: 0, hit: 0, tone: new THREE.Color(MURK), hitCol: new THREE.Color(COLOR.merah), ...o }).map(([k, v]) => [k, { value: v }]));
const uHouse = flow({ len: 6.5 }), uMain = flow({ level: -0.42, len: 11, bump: 0.35 }), uOut = flow({ level: 0.35, tone: new THREE.Color('#4a92a4') });
const pHouse = pipe(HOUSE, R0, 0.07, pvc, uHouse, 0.3), pMain = pipe(MAIN, R1, 0.22, conc, uMain, 0), pOut = pipe(OUT, 0.55, 0.14, conc, uOut, 0);
const onMain = (x) => (x + 124) * Math.hypot(1, 5.6 / 80); uMain.clogAt.value = onMain(CLOG);
put(tube(0.68, 0.68, 6, conc, 26), 111, G - 1.4, -0.3).rotation.z = -1.65;
{ const p = new Parts(), st = paint('#a39b8b', { skin: 'plaster', rough: 0.95 }), hole = paint('#3b4a4c', { rough: 0.6 }), r = random(3); // outfall on the river bank
  p.add(boxG(0.9, 4.2, 5.6), conc, move(115, -1, -0.3)).add(boxG(1.2, 0.3, 6), concCut, move(115, 3.2, -0.3)).add(new THREE.CylinderGeometry(0.85, 0.85, 0.9, 30, 1, true).rotateZ(Math.PI / 2), conc, move(115.7, G - 1.6, -0.3)).add(new THREE.TorusGeometry(0.8, 0.13, 12, 32).rotateY(Math.PI / 2), concCut, move(116.15, G - 1.6, -0.3)).add(new THREE.CircleGeometry(0.75, 30).rotateY(Math.PI / 2), hole, move(115.6, G - 1.6, -0.3));
  for (let i = 0; i < 46; i++) { const z = -6.5 + r() * 12.5, s = 0.35 + r() * 0.55; p.add(new THREE.IcosahedronGeometry(s, 1).scale(1.2, 0.8, 1), st, move(115.8 + r() * 2.2, Math.abs(z + 0.3) < 1.1 ? -0.5 : 0.1 + r() * 0.8, z, r() * 3, r() * 3, 0)); }
  put(p.build()).userData.skip = true; }

// -- the house, cut open: four homes in a row, ours is the last one
const HOME = { w: 7, d: 6.5, wall: ['#e6dcc6', '#d3d8cf', '#e3cdb4', '#e9e0cc'] };
const glass = paint('#bcd8e0', { rough: 0.1, emissive: '#cfe6ea', emissiveIntensity: 0.5 }), tile = paint('#a9c8c6', { rough: 0.35, emissive: '#35504f', emissiveIntensity: 0.35, extra: 'vec2 tq = abs(fract(oP.xy / .42) - .5); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.93), step(.465, max(tq.x, tq.y)) * .8);' }), floorMat = paint('#b48d63', { skin: 'kayu', rough: 0.6 }), roofMat = paint('#8f4a35', { skin: 'genting', rough: 0.85 });
{ const p = new Parts(), slab = paint('#d6d0c2', { rough: 0.9, emissive: '#55514a', emissiveIntensity: 0.3 });
  for (let i = 0; i < 4; i++) { const x = HX - (3 - i) * HOME.w, wall = paint(HOME.wall[i], { rough: 0.9, emissive: '#5a5140', emissiveIntensity: 0.4 }), W2 = HOME.w / 2, D = HOME.d;
    p.at(move(x, 0, 0), () => {
      p.add(boxG(HOME.w, 0.35, D), slab, move(0, G - 0.1, -D / 2)).add(boxG(HOME.w, 0.3, D), slab, move(0, F2 - 0.3, -D / 2)).add(boxG(HOME.w, 0.22, D), slab, move(0, G + 6.6, -D / 2));
      p.add(boxG(HOME.w, 6.6, 0.2), wall, move(0, G, -D + 0.1)); for (const s of i === 3 ? [-1, 1] : [-1]) p.add(boxG(0.22, 6.7, D), slab, move(s * (W2 - 0.11), G, -D / 2));
      p.add(boxG(0.14, 2.9, D * 0.8), wall, move(-0.15, F2, -D * 0.6)).add(boxG(0.14, 2.85, D * 0.55), wall, move(0.3, F1, -D * 0.7));
      p.add(boxG(3.1, 0.04, D - 0.3), floorMat, move(-1.75, F2, -D / 2)).add(boxG(HOME.w - 0.3, 0.04, D - 0.3), floorMat, move(0, F1, -D / 2));
      for (const [wx, wy] of [[-1.9, F2 + 0.9], [-1.9, F1 + 0.9], [2, F1 + 1.3]]) p.add(boxG(1.5, 1.35, 0.1), glass, move(wx, wy, -D + 0.24)).add(boxG(1.7, 0.1, 0.24), white, move(wx, wy - 0.08, -D + 0.28)).add(boxG(0.07, 1.35, 0.14), white, move(wx, wy, -D + 0.27));
      const run = D, rise = 2.5, len = Math.hypot(run + 0.8, rise); p.at(move(0, G + 6.8 + rise, 0, Math.PI, Math.atan2(rise, run)), () => { p.add(boxG(HOME.w, 0.16, len), roofMat, move(0, -0.12, len / 2)); for (let k = 0; k < 15; k++) p.add(boxG(0.14, 0.09, len), roofMat, move(-W2 + 0.24 + k * 0.466, 0.04, len / 2)); });
      p.add(boxG(HOME.w, 0.2, 0.35), roofMat, move(0, G + 6.8 + rise - 0.1, -0.15)).add(boxG(0.18, 2.3, 0.18), wood, move(0, G + 6.8, -0.3)).add(boxG(HOME.w, 0.14, 0.16), wood, move(0, G + 6.82, -0.2));
      if (i === 3) for (const s of [1]) { const g = new THREE.Shape([[-D, 0], [0, 0], [0, rise]].map(([a, b]) => new THREE.Vector2(a, b))); p.add(new THREE.ExtrudeGeometry(g, { depth: 0.2, bevelEnabled: false }).rotateY(-Math.PI / 2), wall, move(s * W2, G + 6.75, 0)); }
      const c = ['#7d8f7a', '#a5674f', '#5f7f92', '#b08d57'][i], cloth = paint(c, { rough: 0.95 }), linen = paint('#e9e4d8', { rough: 0.95 });
      p.add(boxG(1.7, 0.4, 2), wood, move(-2, F2, -2.6)).add(boxG(1.65, 0.24, 1.9), linen, move(-2, F2 + 0.4, -2.6)).add(boxG(1.67, 0.1, 1.2), cloth, move(-2, F2 + 0.62, -2.2)).add(boxG(0.6, 2, 0.6), wood, move(-0.62, F2, -4.6));     // bed, wardrobe
      p.add(boxG(2.1, 0.45, 0.9), cloth, move(-1.9, F1, -2.8)).add(boxG(2.1, 0.55, 0.25), cloth, move(-1.9, F1 + 0.4, -3.15)).add(boxG(0.9, 0.36, 0.6), wood, move(-1.8, F1, -1.4)).add(boxG(0.06, 0.8, 1.3), dark, move(-0.1 + 0.3, F1 + 0.9, -1.2));     // sofa, table, tv
      p.add(boxG(1.9, 0.85, 0.65), white, move(1.75, F1, -3.4)).add(boxG(2, 0.07, 0.75), wood, move(1.75, F1 + 0.85, -3.4)).add(boxG(0.65, 1.75, 0.7), steel, move(0.85, F1, -4.4)).add(boxG(1.8, 0.6, 0.35), white, move(1.75, F1 + 1.95, -D + 0.5));   // kitchen
      p.add(boxG(3.15, 2.85, 0.06), tile, move(1.68, F2, -2.4)).add(boxG(0.06, 2.85, 2.3), tile, move(0.0, F2, -1.25)).add(boxG(3.2, 0.05, 2.4), tile, move(1.68, F2, -1.2));       // bathroom
      if (i < 3) p.add(boxG(0.5, 0.42, 0.6), white, move(1.9, F2, -1.2)).add(boxG(0.25, 0.9, 0.55), white, move(2.4, F2, -1.2));
    }); }
  // our bathroom: basin, mirror, shower, lamp, a pack of wet wipes on the cistern
  p.at(move(HX, F2, 0), () => { p.add(boxG(0.12, 0.75, 0.12), white, move(0.42, 0, -1.7)).add(new THREE.CylinderGeometry(0.36, 0.22, 0.24, 24), white, move(0.45, 0.85, -1.7)).add(boxG(0.05, 0.26, 0.05), steel, move(0.35, 0.97, -2)).add(boxG(0.62, 0.85, 0.05), glass, move(0.5, 1.35, -2.34)).add(boxG(0.5, 0.05, 0.5), white, move(1.7, 2.75, -1.4));
    p.add(boxG(0.95, 1.0, 0.06), glass, move(1.75, 1.5, -2.36)).add(boxG(1.05, 0.07, 0.16), white, move(1.75, 1.44, -2.3)); });
  put(p.build(), 0, 0, 0.03).userData.skip = true; }
const toilet = { bowl: null, tank: null };
{ const z = -0.5, cer = paint('#f4f3ee', { rough: 0.18, emissive: '#8a8a86', emissiveIntensity: 0.25 }), sh = new THREE.Shape(), X = HX + 1.0, Y = F2 + 0.05;
  sh.moveTo(X - 0.34, Y + 0.78); sh.bezierCurveTo(X - 0.36, Y + 0.4, X - 0.1, Y + 0.24, X + 0.02, Y); sh.lineTo(X + 1.42, Y); sh.lineTo(X + 1.42, Y + 0.76); sh.lineTo(X - 0.34, Y + 0.78);
  const hole = new THREE.Path(); hole.moveTo(X - 0.24, Y + 0.74); hole.bezierCurveTo(X - 0.22, Y + 0.46, X + 0.04, Y + 0.32, X + 0.12, Y + 0.3); hole.lineTo(X + 0.36, Y + 0.3); hole.bezierCurveTo(X + 0.46, Y + 0.4, X + 0.52, Y + 0.6, X + 0.52, Y + 0.74); hole.lineTo(X - 0.24, Y + 0.74); sh.holes.push(hole);
  const g = new THREE.ExtrudeGeometry(sh, { depth: 0.34, bevelEnabled: true, bevelSize: 0.03, bevelThickness: 0.03, bevelSegments: 3, curveSegments: 16 }), p = new Parts(); p.add(g, cer, move(0, 0, -0.36));
  p.add(boxG(1.0, 0.56, 0.5), cer, move(X + 0.14, Y + 0.24, -0.86)).add(boxG(0.98, 0.07, 0.75), white, move(X + 0.12, Y + 0.8, -0.45)).add(new THREE.BoxGeometry(0.07, 0.86, 0.72), white, move(X + 0.68, Y + 1.24, -0.45, 0, 0, -0.14));
  p.add(boxG(0.56, 0.08, 0.7), cer, move(X + 1.12, Y + 0.78, -0.42)).add(boxG(0.07, 0.9, 0.7), cer, move(X + 0.87, Y + 0.8, -0.42)).add(boxG(0.07, 0.9, 0.7), cer, move(X + 1.38, Y + 0.8, -0.42)).add(boxG(0.56, 0.9, 0.06), cer, move(X + 1.12, Y + 0.8, -0.76)).add(boxG(0.66, 0.09, 0.8), cer, move(X + 1.12, Y + 1.7, -0.42)).add(boxG(0.18, 0.05, 0.18), steel, move(X + 1.12, Y + 1.79, -0.42));
  put(p.build()).userData.skip = true;
  const pack = new Parts(), blue = paint('#4f8fb0', { rough: 0.5 }); pack.add(boxG(0.5, 0.2, 0.3), blue).add(boxG(0.3, 0.03, 0.2), white, move(0, 0.2, 0)).add(new THREE.ConeGeometry(0.1, 0.2, 7), white, move(0, 0.32, 0)); put(pack.build(), HX + 0.62, F2 + 1.13, -1.72);
  const wet = (w, h, hex) => new THREE.Mesh(new THREE.PlaneGeometry(w, h).translate(0, h / 2, 0), paint(hex, { rough: 0.1, emissive: hex, emissiveIntensity: 0.45 }));
  toilet.tank = put(wet(0.44, 0.72, '#7fb9c6'), X + 1.12, Y + 0.87, -0.1); toilet.bowl = put(wet(0.42, 0.24, '#8fb7b5'), X + 0.22, Y + 0.31, -0.2); toilet.bowlMat = toilet.bowl.material; [toilet.tank, toilet.bowl].forEach((m) => { m.castShadow = false; }); }
// -- inspection box and manhole by the house
{ const p = new Parts(); for (const x of [-64.3, -62.5]) p.add(boxG(0.16, 2.4, 1), concCut, move(x, G - 2.4, -0.5)); p.add(boxG(2, 0.16, 1), concCut, move(-63.4, G - 2.5, -0.5)).add(boxG(1.7, 2.3, 0.1), conc, move(-63.4, G - 2.4, -0.95)).add(boxG(2.1, 0.14, 1.2), dark, move(-63.4, G + 0.05, -0.55)); put(p.build()).userData.skip = true; }

// -- treatment plant: concrete, cut open
{ const p = new Parts(), wall = (x, y0, y1, d, w = 0.45) => p.add(boxG(w, y1 - y0, d), concCut, move(x, y0, -d / 2 + 0.05)), floor = (x0, x1, y, d) => p.add(boxG(x1 - x0, 0.5, d), concCut, move((x0 + x1) / 2, y - 0.5, -d / 2 + 0.05)), back = (x0, x1, y0, y1, d) => p.add(boxG(x1 - x0, y1 - y0, 0.3), conc, move((x0 + x1) / 2, y0, -d)), up = G + 0.75;
  // inlet well
  wall(WELL[0] + 0.1, G - 11, sewer(22) - R1, 4); wall(WELL[0] + 0.1, sewer(22) + R1, up, 4); floor(WELL[0], WELL[1], G - 10.5, 4); back(WELL[0], WELL[1], G - 11, up, 4);
  // sloping trough under the screw
  { const [[ax, ay], [bx, by]] = SCREW, L = Math.hypot(bx - ax, by - ay), a = Math.atan2(by - ay, bx - ax); p.at(new THREE.Matrix4().makeTranslation(ax, ay, 0).multiply(new THREE.Matrix4().makeRotationZ(a)), () => { p.add(new THREE.BoxGeometry(L + 1.2, 0.5, 4), concCut, move(L / 2, -1.68, -1.95)).add(new THREE.BoxGeometry(L + 1.2, 4.2, 0.3), conc, move(L / 2, 0.2, -3.6)); }); wall(30.3, G - 11, G - 7.7, 4); back(29, 38.6, G - 4, up, 4); }
  floor(CHAN[0] - 1, CHAN[1], G - 2.1, 4); back(CHAN[0] - 1, CHAN[1], G - 2.6, up, 4); wall(CHAN[0] - 0.8, G - 2.6, G - 0.55, 4, 0.4);
  // grit chamber with a hopper
  back(GRIT[0], GRIT[1], G - 6, up, 4); for (const s of [-1, 1]) { const g = new THREE.Shape([[0, 0], [3.9, 0], [0, 3.3]].map(([a, b]) => new THREE.Vector2(a, b))); p.add(new THREE.ExtrudeGeometry(g, { depth: 4, bevelEnabled: false }).applyMatrix4(new THREE.Matrix4().makeScale(-s, 1, 1)), concCut, move(s < 0 ? GRIT[0] : GRIT[1], G - 5.5, -3.95)); } floor(GRIT[0], GRIT[1], G - 5.5, 4); wall(GRIT[1], G - 6, G - 0.7, 4); 
  // aeration tank
  for (const x of [AIR[0] + 0.1, AIR[1] - 0.1]) wall(x, G - 7.8, up, 12, 0.55); floor(AIR[0], AIR[1], G - 7.3, 12); back(AIR[0], AIR[1], G - 7.8, up, 12);
  for (let k = 0; k < 9; k++) { const x = AIR[0] + 2.1 + k * 2.25; p.add(tubeG(0.1, 0.1, 0.5, 10), steel, move(x, G - 7.3, -0.8)).add(new THREE.CylinderGeometry(0.62, 0.5, 0.16, 24), dark, move(x, G - 6.75, -0.8)); } p.add(boxG(20.5, 0.2, 0.2), steel, move((AIR[0] + AIR[1]) / 2, G - 7.2, -0.8));
  // catwalks and hand rails
  const walk = (x0, x1, z) => { p.add(boxG(x1 - x0, 0.14, 1.3), steel, move((x0 + x1) / 2, up + 0.05, z)); for (const s of [-0.62, 0.62]) { for (const h of [0.55, 1.05]) p.add(boxG(x1 - x0, 0.06, 0.06), rail, move((x0 + x1) / 2, up + 0.15 + h, z + s)); for (let x = x0; x <= x1 + 0.01; x += (x1 - x0) / Math.round((x1 - x0) / 1.8)) p.add(boxG(0.06, 1.1, 0.06), rail, move(x, up + 0.15, z + s)); } }; walk(AIR[0], AIR[1], -6.3); walk(CHAN[0], GRIT[1], -4.6);
  put(p.build()).userData.skip = true; put(orang(3), 70, up + 0.2, -6.3).rotation.y = 0.4; put(orang(9), 72.2, up + 0.2, -6.4).rotation.y = -0.9; put(orang(5), 45.5, up + 0.2, -4.6).rotation.y = 0.3; }
// clarifier: half a round tank with a cone floor
{ const p = new Parts(), half = (r0, r1, h) => { const s = new THREE.Shape(); s.absarc(0, 0, r1, 0, Math.PI, false); s.absarc(0, 0, r0, Math.PI, 0, true); return new THREE.ExtrudeGeometry(s, { depth: h, bevelEnabled: false, curveSegments: 40 }).rotateX(-Math.PI / 2); }, R = CL.r;
  p.at(move(CL.x, 0, 0), () => { p.add(half(R - 0.45, R, 8.95), concCut, move(0, G - 8.2, 0)).add(half(R - 1.35, R - 1.2, 0.5), concCut, move(0, G - 0.95, 0));
    const cone = new THREE.LatheGeometry([[0.01, -8.2], [R - 0.4, -8.2], [R - 0.4, -4.4], [1.3, -7.2], [0.01, -7.2]].map(([a, b]) => new THREE.Vector2(a, b)), 40, Math.PI / 2, Math.PI); p.add(cone, conc, move(0, G, 0));
    const face = new THREE.Shape([[-R, -8.2], [R, -8.2], [R - 0.4, -4.4], [1.3, -7.2], [-1.3, -7.2], [-R + 0.4, -4.4]].map(([a, b]) => new THREE.Vector2(a, b))); p.add(new THREE.ShapeGeometry(face), concCut, move(0, G, 0.04)); });
  put(p.build()).userData.skip = true;
  const s = new THREE.Shape([[-R - 0.6, 0], [R + 0.6, 0], [R + 0.6, R + 0.6], [-R - 0.6, R + 0.6]].map(([a, b]) => new THREE.Vector2(a, b))), h = new THREE.Path(); h.absarc(0, 0, R - 0.1, 0, Math.PI, false); s.holes.push(h); put(new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth: 0.16, bevelEnabled: false, curveSegments: 40 }).rotateX(-Math.PI / 2), conc), CL.x, G, 0).userData.skip = true; }
const bridge = (() => { const p = new Parts(); p.add(boxG(0.7, 7.2, 0.7), steel, move(0, G - 6.6, 0)).add(new THREE.CylinderGeometry(1.7, 1.7, 2.4, 30, 1, true), paint('#b9c0c0', { rough: 0.5, metal: 0.3, side: THREE.DoubleSide }), move(0, G - 1.4, 0)); p.add(boxG(1.2, 0.14, CL.r), steel, move(0, G + 0.95, -CL.r / 2)); for (const s of [-0.55, 0.55]) p.add(boxG(0.06, 0.06, CL.r), rail, move(s, G + 2, -CL.r / 2)); for (let z = 0; z < CL.r; z += 1.5) for (const s of [-0.55, 0.55]) p.add(boxG(0.06, 1.1, 0.06), rail, move(s, G + 0.95, -z)); return put(p.build(), CL.x, 0, -0.9); })(); bridge.userData.skip = true;
const scraper = put(new THREE.Group(), CL.x, 0, -0.45); { const p = new Parts(); for (const s of [-1, 1]) { p.rod([s * 0.4, G - 6.7, 0], [s * 7.9, G - 4.1, 0], 0.14, steel); for (let k = 1; k < 7; k++) p.rod([s * (0.6 + k * 1.15), G - 6.65 + k * 0.4, 0], [s * (0.35 + k * 1.15), G - 7.15 + k * 0.41, 0], 0.16, dark); } scraper.add(p.build()); } scraper.userData.skip = true;
// -- the lifting screw
const screw = put(new THREE.Group(), SCREW[0][0], SCREW[0][1], -1.5); { const L = Math.hypot(SCREW[1][0] - SCREW[0][0], SCREW[1][1] - SCREW[0][1]), P = [], N = 260, turns = 9, r0 = 0.42, r1 = 1.36; for (let i = 0; i < N; i++) { const q = (k) => { const a = k / N * turns * Math.PI * 2, y = k / N * L; return [[Math.cos(a) * r0, y, Math.sin(a) * r0], [Math.cos(a) * r1, y, Math.sin(a) * r1]]; }, [a, b] = q(i), [c, d] = q(i + 1); P.push(...a, ...b, ...d, ...a, ...d, ...c); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.computeVertexNormals(); const spin = new THREE.Group(); spin.add(new THREE.Mesh(g, paint('#5d8791', { rough: 0.45, metal: 0.25, side: THREE.DoubleSide })), tube(r0, r0, L + 0.8, steel, 20)); spin.traverse((o) => { o.castShadow = o.receiveShadow = true; }); screw.add(spin); screw.rotation.z = Math.atan2(SCREW[1][1] - SCREW[0][1], SCREW[1][0] - SCREW[0][0]) - Math.PI / 2; screw.userData.spin = spin; } screw.userData.skip = true;
{ const p = new Parts(); p.add(boxG(2.4, 1.7, 2.6), paint('#7c8f86', { rough: 0.5 }), move(38.4, G + 0.8, -1.6)).add(boxG(2.7, 0.14, 2.9), steel, move(38.4, G + 2.5, -1.6)); put(p.build()).userData.skip = true; }

// -- standing water: a lit back plane and a shiny top
const waveT = { value: 0 };
function body(x0, x1, y0, y1, hexA, hexB, { depth = 4, z = -1.7, shape = null, froth = 0 } = {}) {
  const u = { cA: { value: new THREE.Color(hexA) }, cB: { value: new THREE.Color(hexB) }, waveT, x0: { value: x0 }, x1: { value: x1 }, y1: { value: y1 }, clean: { value: 0 }, froth: { value: froth }, glow: { value: 0 }, glowCol: { value: new THREE.Color(COLOR.oren) } };
  const pars = 'uniform vec3 cA, cB, glowCol; uniform float waveT, x0, x1, y1, clean, froth, glow;';
  const face = paint('#ffffff', { rough: 0.5, uniforms: u, extraPars: pars, side: THREE.DoubleSide, extra: `float k = clamp((wP.x - x0) / (x1 - x0), 0., 1.); vec3 c = mix(cA, cB, max(smoothstep(.0, 1., k), clean)); float n1 = n_f(wP.xy * .35 + vec2(waveT * .22, -waveT * .12)), n2 = n_f(wP.xy * 1.1 - vec2(waveT * .3, waveT * .2)); float dp = clamp((y1 - wP.y) / 7., 0., 1.);
      c *= 1.12 - .5 * dp + .38 * (n1 - .5) + .2 * (n2 - .5); c += (.16 + .1 * clean) * pow(1. - abs(n_v(vec2(wP.x * .8 + wP.y * .35, waveT * .5)) * 2. - 1.), 6.) * (1. - dp) * (.4 + n1); c = mix(c, glowCol, glow * (1. - smoothstep(.05, .2, dp)) * .8); diffuseColor.rgb = c; totalEmissiveRadiance += c * .5;` });
  const lid = paint('#ffffff', { rough: 0.12, uniforms: u, extraPars: pars, extra: `float k = clamp((wP.x - x0) / (x1 - x0), 0., 1.); vec3 c = mix(cA, cB, max(k, clean)) * 1.05; float b = n_f(wP.xz * 1.6 + waveT * .5), b2 = n_v(wP.xz * 4.2 - waveT * 1.2); c *= .8 + .4 * b; c = mix(c, vec3(.93, .9, .82), froth * smoothstep(.42, .68, b * .6 + b2 * .4)); diffuseColor.rgb = c; totalEmissiveRadiance += c * .2; sk.x = b * .12 + b2 * .05;` });
  const a = put(new THREE.Mesh(shape ?? new THREE.PlaneGeometry(x1 - x0, y1 - y0).translate((x0 + x1) / 2, (y0 + y1) / 2, 0), face), 0, 0, z), b = put(new THREE.Mesh(shape ? new THREE.CircleGeometry(CL.r - 1.2, 48, 0, Math.PI).rotateX(-Math.PI / 2).translate(CL.x, 0, 0) : new THREE.PlaneGeometry(x1 - x0, depth).rotateX(-Math.PI / 2).translate((x0 + x1) / 2, 0, -depth / 2), lid), 0, y1, 0);
  const line = put(block(x1 - x0, 0.07, 0.04, paint('#f3ead2', { rough: 0.3, emissive: '#f3ead2', emissiveIntensity: 0.5 })), (x0 + x1) / 2, y1 - 0.03, 0.02);
  [a, b, line].forEach((m) => { m.castShadow = false; m.receiveShadow = m === b; m.userData.skip = true; }); return { u, face: a, lid: b };
}
const wWell = body(WELL[0] + 0.3, WELL[1], G - 10.5, LEVEL.well, MURK, MURK), wChan = body(CHAN[0] - 0.6, CHAN[1], G - 2.1, LEVEL.chan, '#75674b', '#75674b'), wGrit = body(GRIT[0], GRIT[1] - 0.2, G - 5.5, LEVEL.chan, '#75674b', '#7a6e50');
const wAir = body(AIR[0] + 0.35, AIR[1] - 0.35, G - 7.3, LEVEL.air, '#6d6144', '#7a7152', { depth: 11.9, z: -2.4, froth: 1 });
const clShape = new THREE.ShapeGeometry(new THREE.Shape([[-CL.r + 0.45, -4.4], [-1.3, -7.2], [1.3, -7.2], [CL.r - 0.45, -4.4], [CL.r - 0.45, LEVEL.cl - G], [-CL.r + 0.45, LEVEL.cl - G]].map(([a, b]) => new THREE.Vector2(a + CL.x, b + G)))), wCl = body(CL.x - CL.r + 0.45, CL.x + CL.r - 0.45, G - 7.2, LEVEL.cl, '#7d7355', '#7d7355', { z: -2, shape: clShape });
const sludge = put(new THREE.Mesh(new THREE.BufferGeometry(), paint('#5b4326', { skin: 'plaster', rough: 0.9, emissive: '#2f2212', emissiveIntensity: 0.6 })), CL.x, G - 7.2, -0.7); sludge.castShadow = false; sludge.userData.skip = true;
{ const n = 40, P = [], I = []; for (let i = 0; i <= n; i++) { const x = -8.5 + 17 * i / n, floor = Math.max(0, (Math.abs(x) - 1.3) / 7.25 * 2.8); P.push(x, floor, 0, x, floor, 0); if (i < n) I.push(i * 2, i * 2 + 2, i * 2 + 1, i * 2 + 1, i * 2 + 2, i * 2 + 3); } sludge.geometry.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); sludge.geometry.setAttribute('normal', new THREE.Float32BufferAttribute(P.map((_, i) => (i % 3 === 2 ? 1 : 0)), 3)); sludge.geometry.setIndex(I); sludge.frustumCulled = false; }

// -- loose things in the water
const R = random(5), cloth = (seed) => { const g = new THREE.PlaneGeometry(1.25, 0.9, 12, 9), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i); p.setZ(i, 0.42 * (noise(x * 2 + seed * 7, y * 2.3 + seed) - 0.5) + 0.16 * Math.sin(x * 5 + seed)); p.setY(i, y + 0.12 * Math.sin(x * 4 + seed * 2)); } g.computeVertexNormals(); return g; };
const clothMat = paint('#f3f1ea', { rough: 0.9, side: THREE.DoubleSide, emissive: '#8e8b82', emissiveIntensity: 0.4 }), wipes = [1, 2, 3].map((k) => inst(cloth(k), clothMat, 7)), wipeSpots = Array.from({ length: 21 }, (_, i) => ({ a: (R() - 0.35) * 1.7, b: -0.85 + R() * 1.6, z: -0.15 - R() * 0.7, r: [R() * 3, R() * 3, R() * 6], at: T.thing - 0.4 + i * 0.15 }));
const fat = paint('#e0b349', { rough: 0.22, emissive: '#7d5a14', emissiveIntensity: 0.4 }), blobs = inst(new THREE.IcosahedronGeometry(0.5, 3), fat, 60), blobSpots = Array.from({ length: 60 }, (_, i) => ({ a: (R() - 0.45) * 3.2, b: 0.2 + 0.75 * R() - (i % 3 === 0 ? 0.9 : 0), z: -0.1 - R() * 0.75, s: 0.35 + R() * 0.75, at: T.oil - 0.7 + i * 0.022 }));
const junk = [];
{ const p = (fn) => { const q = new Parts(); fn(q); return put(q.build()); }, clear = paint('#a9d0d6', { rough: 0.12, transparent: true, opacity: 0.75 }), red = paint('#b5483a', { rough: 0.5 }), bag = paint('#e8e6de', { rough: 0.5, side: THREE.DoubleSide, transparent: true, opacity: 0.85 });
  junk.push([p((q) => q.add(tubeG(0.17, 0.17, 0.6, 16), clear).add(tubeG(0.17, 0.06, 0.18, 16), clear, move(0, 0.6, 0)).add(tubeG(0.075, 0.075, 0.09, 12), red, move(0, 0.78, 0))), -0.5, 0.2, 1.2], [p((q) => q.add(cloth(4), clothMat)), -0.35, 0.95, 0.3], [p((q) => q.add(cloth(7), clothMat)), -0.75, 0.35, 0.5], [p((q) => q.add(new THREE.SphereGeometry(0.42, 14, 10).scale(1, 0.75, 0.7), bag)), -0.6, 1.25, 0.2], [p((q) => q.add(boxG(0.05, 0.75, 0.05), white).add(new THREE.SphereGeometry(0.07, 8, 6), white).add(new THREE.SphereGeometry(0.07, 8, 6), white, move(0, 0.75, 0))), -0.25, 0.55, 0.9], [p((q) => q.add(cloth(2), clothMat)), -0.5, 1.45, 0.8], [p((q) => q.add(boxG(0.5, 0.34, 0.06), red)), -0.3, 0.05, 0.4]); junk.forEach(([o]) => { o.userData.skip = true; }); }
const bars = new Parts(); for (let k = 0; k < 9; k++) bars.rod([SCREEN - 0.75, G - 2.1, -0.12 - k * 0.42], [SCREEN + 0.55, G + 1.5, -0.12 - k * 0.42], 0.11, steel); bars.add(boxG(0.25, 0.25, 3.8), rail, move(SCREEN + 0.55, G + 1.45, -1.9)); put(bars.build()).userData.skip = true;
const sand = inst(new THREE.IcosahedronGeometry(0.075, 0), paint('#e3c78c', { rough: 0.9, emissive: '#6b5a34', emissiveIntensity: 0.5 }), 260), sandSpots = Array.from({ length: 260 }, (_, i) => ({ x: GRIT[0] + 0.6 + R() * 8.6, z: -0.15 - R() * 1.2, k: R(), s: 0.7 + R() * 0.9, at: T.sand - 0.7 + R() * 1.5 }));
const heap = put(new THREE.Mesh(new THREE.SphereGeometry(1, 30, 14, 0, Math.PI * 2, 0, Math.PI / 2), paint('#cdae72', { skin: 'plaster', rough: 1, emissive: '#5c4a28', emissiveIntensity: 0.4 })), 52, G - 5.5, -0.5); heap.userData.skip = true;
const bubbles = inst(new THREE.IcosahedronGeometry(1, 1), paint('#f6f1e2', { rough: 0.15, transparent: true, opacity: 0.62, emissive: '#c9c2ac', emissiveIntensity: 0.35 }), 420), bubbleSpots = Array.from({ length: 420 }, (_, i) => ({ x: AIR[0] + 2.1 + (i % 9) * 2.25 + (R() - 0.5) * 0.9, z: -0.25 - R() * 1.7, v: 0.42 + R() * 0.3, o: R(), w: (R() - 0.5) * 1.3, s: 0.05 + R() * 0.11 }));
// bacteria: little rods with a tail
const germGeo = tinted([[new THREE.CapsuleGeometry(0.2, 0.46, 8, 16).rotateZ(Math.PI / 2), '#7fae62'], [new THREE.SphereGeometry(0.1, 10, 8), '#4d7a3e', move(0.1, 0.05, 0.14)], [new THREE.SphereGeometry(0.06, 8, 6), '#c8e0a0', move(-0.16, 0.08, 0.16)], ...Array.from({ length: 7 }, (_, i) => [boxG(0.14, 0.035, 0.035), '#a9cc86', move(-0.48 - i * 0.12, 0.07 * Math.sin(i * 1.5), 0, 0, 0, 0.5 * Math.cos(i * 1.5))])]);
const germs = inst(germGeo, paint('#ffffff', { rough: 0.45, vertexColors: true, emissive: '#4a6a34', emissiveIntensity: 0.5 }), 64), germSpots = Array.from({ length: 64 }, (_, i) => ({ x: AIR[0] + 1.2 + R() * 19.4, y: G - 6.4 + R() * 5.2, z: -0.25 - R() * 1.3, p: R() * 6.28, q: R() * 6.28, s: 0.75 + R() * 0.55, at: T.bugs - 0.2 + R() * 0.9 }));
const crumbs = inst(new THREE.IcosahedronGeometry(0.13, 0), paint('#4f3518', { rough: 0.9, emissive: '#2a1b0a', emissiveIntensity: 0.5 }), 190), crumbSpots = Array.from({ length: 190 }, () => ({ x: AIR[0] + 0.9 + R() * 20, y: G - 6.6 + R() * 5.8, z: -0.2 - R() * 1.4, p: R() * 6.28, s: 0.6 + R() * 1, gone: T.eat + 0.3 + R() * (T.dirty - T.eat - 0.9) }));
const falling = inst(new THREE.IcosahedronGeometry(0.12, 0), paint('#5a4020', { rough: 0.9, emissive: '#2f1f0c', emissiveIntensity: 0.5 }), 260), fallSpots = Array.from({ length: 260 }, () => { const x = (R() - 0.5) * 16.6; return { x, y0: G - 1 - R() * 4.6, floor: G - 7.1 + Math.max(0, (Math.abs(x) - 1.3) / 7.25 * 2.8), z: -0.2 - R() * 1.3, s: 0.6 + R() * 1, d: R() }; });
// -- stones, roots and other pipes in the soil
{ const r = random(17), stone = [paint('#a59a86', { rough: 0.95 }), paint('#85796a', { rough: 0.95 })], rock = (s, k) => { const g = new THREE.IcosahedronGeometry(1, 3), q = g.attributes.position; for (let i = 0; i < q.count; i++) { const a = q.getX(i), b = q.getY(i), c = q.getZ(i), f = 0.72 + 0.5 * noise(a * 1.4 + k * 5, b * 1.4 + c + k); q.setXYZ(i, a * f * s * 1.3, b * f * s * 0.85, c * f * s * 0.5); } g.computeVertexNormals(); return g; }, p = new Parts(); let n = 0;
  for (let i = 0; i < 400 && n < 120; i++) { const x = -118 + r() * 228, y = G - 1.6 - r() * 24, s = 0.2 + r() ** 2 * 0.95; if (Math.abs(y - sewer(x)) < 2.6 && x < 24 || (x > 20 && y > G - 12.5) || (x > -76 && x < -56 && y > G - 4.5)) continue; p.add(rock(s, n), stone[n++ % 2], move(x, y, 0, 0, 0, r() * 3)); }
  const blue = paint('#4a7d9a', { rough: 0.5 }); for (const x of [-50, -29, -10, 12]) p.add(new THREE.TorusGeometry(0.34, 0.09, 10, 26), blue, move(x, G - 1.7, 0.02)).add(new THREE.CircleGeometry(0.3, 24), dark, move(x, G - 1.7, 0.01));
  put(p.build()).userData.skip = true; }

// -- the town behind the cut, and the part in front that comes back when the ground closes
const road = (z, x0, x1) => { const p = new Parts(), a = paint('#5b5c60', { skin: 'aspal', rough: 0.95, cut: true }), k = paint('#c2b8a3', { skin: 'plaster', rough: 0.95, cut: true }), l = paint('#e4e2d8', { skin: 'aspal', rough: 0.8, cut: true }); for (let x = x0; x < x1; x += 20) { p.add(boxG(20, 0.14, 8), a, move(x + 10, 0, 0)); for (const s of [-1, 1]) p.add(boxG(20, 0.2, 2), k, move(x + 10, 0, s * 5)); p.add(boxG(3, 0.02, 0.16), l, move(x + 5, 0.14, 0)).add(boxG(3, 0.02, 0.16), l, move(x + 15, 0.14, 0)); } const g = put(p.build(), 0, G, z); g.userData.skip = true; return g; };
const ROADX = [-130, 14]; road(-17, ...ROADX); const roadF = road(17, ...ROADX), roadB = road(-75, ...ROADX), roadF2 = road(75, ...ROADX);
const rects = [], home = (n, x, z, turn, seed) => { const o = put(teres(n, { seed }), x, G, z); o.rotation.y = turn; rects.push([x - n * 3.3 - 1, x + n * 3.3 + 1, z - 11.5, z + 11.5]); return o; }, front = [];
for (const [x, s] of [[-96, 3], [-42, 5], [-8, 9]]) { home(x < -90 ? 6 : 4, x, -34, 0, s); home(x < -90 ? 6 : 4, x, -58, Math.PI, s + 1); front.push(home(x < -90 ? 6 : 4, x, 34, Math.PI, s + 2), home(x < -90 ? 6 : 4, x, 58, 0, s + 4)); } home(3, -69, -34, 0, 7); home(3, -69, -58, Math.PI, 2); front.push(home(3, -69, 34, Math.PI, 8), home(3, -69, 58, 0, 1), home(6, -48, 92, Math.PI, 3), home(5, -8, 92, Math.PI, 6), home(5, -88, 92, Math.PI, 4)); home(6, -48, -92, 0, 6); home(5, -8, -92, 0, 2); home(5, -88, -92, 0, 9);
const half = (() => { const p = new Parts(); for (let i = 0; i < 4; i++) { const x = HX - (3 - i) * HOME.w, wall = paint(HOME.wall[i], { skin: 'plaster', rough: 0.9 }); p.add(boxG(HOME.w, 6.7, 5), wall, move(x, 0, 2.5)).add(boxG(2.4, 2, 0.1), dark, move(x - 1.3, 3.8, 5.02)).add(boxG(2.4, 2.2, 0.1), dark, move(x - 1.3, 0.3, 5.02)).add(boxG(1, 2.3, 0.12), wood, move(x + 1.8, 0.1, 5.02)); p.at(move(x, 9.3, 0, 0, Math.atan2(2.5, 6.5)), () => { p.add(boxG(HOME.w, 0.16, 6.7), roofMat, move(0, -0.12, 3.35)); for (let k = 0; k < 15; k++) p.add(boxG(0.14, 0.09, 6.7), roofMat, move(-3.26 + k * 0.466, 0.04, 3.35)); }); } const g = put(p.build(), 0, G, 0.1); g.userData.stay = true; return g; })();
front.forEach((o) => { o.userData.stay = true; }); [roadF, roadF2].forEach((o) => { o.userData.stay = true; });
{ // plant yard: sister tanks, a control house, paths
  const p = new Parts(), pave = paint('#b9b09c', { skin: 'turap', rough: 0.95, cut: true }), muddy = paint('#927a4a', { rough: 0.12 }), foamy = paint('#b7a377', { rough: 0.35, extra: 'diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.92, .88, .78), smoothstep(.45, .7, n_f(oP.xz * 1.4)));' }), clean = paint('#6fa2a4', { rough: 0.08 });
  p.add(boxG(90, 0.08, 54), pave, move(63, G, -27));
  for (const z of [-20, -36]) p.add(boxG(22.6, 1.3, 13), conc, move(71, G, z)).add(boxG(21.4, 0.05, 11.8), foamy, move(71, G + 1.29, z)).add(boxG(0.4, 0.5, 13), conc, move(71, G + 1.1, z));
  for (const [x, z] of [[96, -21], [96, -42]]) { p.add(tubeG(9, 9, 1.4, 48), conc, move(x, G, z)).add(tubeG(8.4, 8.4, 0.05, 48), clean, move(x, G + 1.4, z)).add(tubeG(1.4, 1.4, 0.9, 24), conc, move(x, G + 1.2, z)).add(boxG(18, 0.2, 1), steel, move(x, G + 2.2, z)); for (const s of [-0.45, 0.45]) p.add(boxG(18, 0.07, 0.07), rail, move(x, G + 3.2, z + s)); }
  p.add(boxG(13, 4.2, 8), paint('#dcd6c6', { skin: 'plaster', rough: 0.9 }), move(44, G, -20)).add(boxG(14, 0.35, 9), paint('#6d8077', { rough: 0.6 }), move(44, G + 4.2, -20)); for (let k = 0; k < 5; k++) p.add(boxG(1.5, 1.5, 0.1), dark, move(39.4 + k * 2.3, G + 1.5, -15.98)); p.add(tubeG(2.6, 2.6, 6.5, 30), paint('#8fa39a', { rough: 0.5, metal: 0.2 }), move(30, G, -19)).add(tubeG(2.7, 0.2, 1.1, 30), steel, move(30, G + 6.5, -19));
  for (let x = 20; x <= 108; x += 3) p.add(boxG(0.09, 2, 0.09), steel, move(x, G, -54)); for (const y of [0.6, 1.3, 1.9]) p.add(boxG(88, 0.05, 0.05), steel, move(64, G + y, -54));
  put(p.build()).userData.skip = true; rects.push([17, 109, -55, 4]); }
const openAt = (x, z, m = 0) => x < 108 && rects.every(([a, b, c, d]) => x < a - m || x > b + m || z < c - m || z > d + m) && [-17, 17, -75, 75].every((r) => x > ROADX[1] + m || Math.abs(z - r) > 6.6 + m) && !(x > -98 && x < -66 && z > -9 && z < 6);
const back = (x, z) => openAt(x, z, 2.4) && z < -8;
trees('rimbun', 90, { seed: 8, near: 14, far: 300, keep: back, scale: [0.6, 1] }); trees('payung', 40, { seed: 12, near: 60, far: 320, keep: (x, z) => back(x, z) && z < -60, scale: [0.8, 1.1] }); trees('kelapa', 26, { seed: 5, near: 40, far: 220, keep: back, scale: [0.7, 0.95] });
trees('rimbun', 0, { seed: 33, at: [[-52, -7, 0.55], [-36, -8.2, 0.6], [-22, -7, 0.5], [-5, -8, 0.6], [9, -7.4, 0.55], [17, -10, 0.6], [-62, -9.5, 0.45], [109, -14, 0.6], [110, -30, 0.7], [109, -48, 0.7]] }); trees('kelapa', 0, { seed: 9, at: [[-45, -8, 0.6], [-14, -8.5, 0.62], [111.5, -7, 0.55], [112, -22, 0.6]] });
trees('renek', 0, { seed: 19, at: Array.from({ length: 34 }, (_, i) => [-60 + i * 2.3, -4.4 - (i * 7 % 3), 0.45 + 0.15 * (i % 3)]) }); forest(900, { near: 260, far: 900, keep: (x, z) => z < 40 && (x < 108 || x > 215) });
grass(30000, { near: 2, far: 135, keep: (x, z) => z < -0.4 && openAt(x, z) });
trees('rimbun', 0, { seed: 61, at: [[205, -40, 1], [212, -70, 1.1], [208, -10, 0.9], [216, -100, 1.2], [214, 20, 1], [222, -30, 1.2]] });
for (let x = -120; x < 12; x += 16) put(lampu(5.2), x, G + 0.1, -11.4); for (const [i, x] of [-57, -48, -33, -30.6, -18, 3, 6].entries()) put(orang(i + 2), x, G + 0.15, -11.8 + (i % 3) * 0.4).rotation.y = i * 1.9;
const cars = fleet(120, { detail: 200 }), traffic = Array.from({ length: 34 }, (_, i) => { const r = random(i + 40); return { lane: i % 2, z: i % 4 < 2 ? -17 : 17, x: r() * 140, v: 9 + (i % 2) * 1.5, id: Math.floor(r() * 900) }; });
const spill = (() => { const P = [], I = [], n = 14, m = 8; for (let i = 0; i <= n; i++) for (let j = 0; j <= m; j++) { const u = i / n, a = (j / m - 0.5) * 2; P.push(115.7 + u * 2.7, G - 1.95 + 0.28 * a * a * (1 - u) - 1.35 * u * u, -0.3 + a * (0.62 + 0.25 * u)); if (i < n && j < m) { const k = i * (m + 1) + j; I.push(k, k + 1, k + m + 1, k + 1, k + m + 2, k + m + 1); } } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); const o = put(new THREE.Mesh(g, paint('#8cc6d2', { rough: 0.15, side: THREE.DoubleSide, emissive: '#3d7f8c', emissiveIntensity: 0.4, uniforms: { waveT }, extraPars: 'uniform float waveT;', extra: 'diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.93, .97, .97), smoothstep(.5, .72, n_f(vec2(wP.z * 5., wP.x * 1.2 - waveT * 4.))) * .8);' }))); o.userData.skip = true; return o; })();
const ferry = put(boat(1.1, '#6d4c36'), 142, 0.3, -20); ferry.userData.skip = true;
const fallW = streaks(70, { hex: '#dff0f2', width: 0.05, length: 0.18 }), swirl = streaks(26, { hex: '#eaf4f4', width: 0.012, length: 0.3, seed: 4 });

// -- the network, drawn over the ground
const lines = []; { const Y = G + 0.7, add = (a, b, w) => { const d = Math.hypot(a[0] - b[0], a[1] - b[1]), n = Math.max(1, Math.round(d / 4)); for (let i = 0; i < n; i++) lines.push([[mix(a[0], b[0], i / n), Y, mix(a[1], b[1], i / n)], [mix(a[0], b[0], (i + 1) / n), Y, mix(a[1], b[1], (i + 1) / n)], w]); };
  add([-116, 0], [22, 0], 1.25); for (const z of [-17, 17, -75, 75]) add([-116, z], [8, z], 0.7); for (const x of [-79.5, -56.5, -25, 8]) { add([x, 0], [x, 75], 0.8); add([x, 0], [x, -75], 0.8); }
  for (const s of [-1, 1]) for (const [x, n] of [[-96, 6], [-69, 3], [-42, 4], [-8, 4]]) for (let i = 0; i < n; i++) { const hx = x + (i - (n - 1) / 2) * 6.6; add([hx, s * 17], [hx, s * 32], 0.32); add([hx, s * 75], [hx, s * 60], 0.32); } }
const netMat = paint('#f2b45a', { emissive: '#ff9d2e', emissiveIntensity: 0.8, rough: 0.6, transparent: true, depthTest: false }), net = rods(lines, netMat); net.castShadow = false; net.userData.traffic = true; net.renderOrder = 5;
const reachOf = lines.map(([a]) => Math.abs(a[2]) + 0.55 * Math.abs(a[0] + 25)), far = Math.max(...reachOf);
// -- level line against the falling pipe
const flatMat = paint('#ffffff', { emissive: '#ffffff', emissiveIntensity: 0.7 }), slopeMat = paint('#ffc22e', { emissive: '#ffb31a', emissiveIntensity: 0.9 }), S0 = -55, S1 = -21, top0 = sewer(S0) + R1 + 0.55;
const flat = rods(Array.from({ length: 24 }, (_, i) => [[mix(S0, S1, i / 24), top0, 0.35], [mix(S0, S1, (i + 0.6) / 24), top0, 0.35], 0.1]), flatMat), slope = rods(Array.from({ length: 24 }, (_, i) => [[mix(S0, S1, i / 24), sewer(mix(S0, S1, i / 24)) + R1 + 0.55, 0.36], [mix(S0, S1, (i + 1) / 24), sewer(mix(S0, S1, (i + 1) / 24)) + R1 + 0.55, 0.36], 0.13]), slopeMat); [flat, slope].forEach((o) => { o.castShadow = false; o.userData.traffic = true; });

// 4. CAMERA
const B = (x0, x1, y0, y1, z0 = -3, z1 = 0) => box3(x0, x1, G + y0, G + y1, z0, z1);
drone([
  { t: 0, see: B(HX - 1.6, HX + 3.4, 1.9, 6.8, -1.5), turn: 5, tilt: 3, fill: 1, lens: 0.7 },
  { t: T.go, see: B(HX - 3.6, HX + 4.2, -0.4, 6.9, -1.5), turn: -6, tilt: 5, fill: 1, lens: 0.7 },
  { t: T.river1, see: B(HX - 6.5, HX + 9, -3, 9.8), turn: -14, tilt: 9, fill: 1 },
  { t: T.under + 0.5, see: B(HX - 1.5, HX + 15.5, -6, 5), turn: -4, tilt: 7, fill: 1 },
  { t: T.slope, see: B(-55, -42, -7, 6), turn: 9, tilt: 6, fill: 1 },
  { t: T.flows + 0.8, see: B(-39, -25, -7.6, 6), turn: 2, tilt: 8, fill: 1 },
  { t: T.long + 1.1, see: box3(-78, 12, G, G + 8, -40, 48), turn: 16, tilt: 43, fill: 1, lens: 0.6 },
  { t: T.km + 0.9, see: box3(-82, 14, G, G + 8, -44, 50), turn: 24, tilt: 46, fill: 1, lens: 0.6 },
  { t: T.wipe - 0.1, see: B(-7, 2, -9.5, 0.5), turn: -9, tilt: 6, fill: 1 },
  { t: T.stuck - 0.35, see: B(-5.2, 2.2, -10, -3.4), turn: 1, tilt: 4, fill: 1, lens: 0.7 },
  { t: T.stuck + 0.6, see: B(-4.4, 2.2, -9.8, -3.8), turn: 6, tilt: 4, fill: 1, lens: 0.7 },
  { t: T.plant + 0.2, see: B(22.5, 38.5, -11, 6), turn: 10, tilt: 8, fill: 1 },
  { t: T.trash + 0.15, see: B(38.6, 46.2, -3, 4.6), turn: -9, tilt: 10, fill: 1 },
  { t: T.sand - 0.25, see: B(39.4, 46.4, -3, 4.2), turn: -13, tilt: 11, fill: 1 },
  { t: T.sinks + 0.6, see: B(47, 57, -6.4, 5), turn: 6, tilt: 8, fill: 1 },
  { t: T.bugs + 0.7, see: B(62, 80, -8.4, 9), turn: -9, tilt: 12, fill: 1 },
  { t: T.hours - 0.2, see: B(65, 74.5, -7.6, 3), turn: 5, tilt: 6, fill: 1 },
  { t: T.dirty, see: B(70, 84, -8.4, 6), turn: 10, tilt: 9, fill: 1 },
  { t: T.settle + 0.7, see: B(87, 103, -8.6, 8), turn: -8, tilt: 10, fill: 1 },
  { t: T.top + 0.6, see: B(88, 104, -8.4, 8), turn: 9, tilt: 13, fill: 1 },
  { t: T.river - 0.1, see: box3(108, 120, -0.6, G + 5.5, -5, 4), turn: 52, tilt: 10, fill: 1 },
  { t: T.so + 0.15, see: box3(20, 120, -2, G + 6, -30, 6), turn: 40, tilt: 17, fill: 1 },
  { t: T.who + 0.05, see: B(HX - 5, HX + 5.5, -2, 8.4), turn: -8, tilt: 6, fill: 1 },
  { t: END, see: B(HX - 1.6, HX + 3.4, 1.9, 6.8, -1.5), turn: 5, tilt: 3, fill: 1, lens: 0.7 },
]);

// 5. UPDATE
const keys = (t, list) => { let i = 0; while (i < list.length - 2 && t >= list[i + 1][0]) i++; const [a, p] = list[i], [b, q] = list[i + 1]; return mix(p, q, ramp(t, a, b) * 0.35 + 0.65 * clamp((t - a) / (b - a))); };
const sAt = (pred) => pHouse.list.find(pred)?.s ?? pHouse.length, sFloor = sAt((p) => p.y < F2 - 0.5), sGround = sAt((p) => p.y < G - 1.1), sBox = sAt((p) => p.x > -63.4);
const hump = (t, a, b, i = 0.2, o = 0.35) => ramp(t, a, a + i) * (1 - ramp(t, b, b + o));
function update(t) {
  waveT.value = t; const shut = ramp(t, T.net - 0.55, T.long + 0.5) * (1 - ramp(t, T.but - 0.55, T.but + 0.35)), edge = 150 * shut;
  cut.set(1, { front: edge });
  for (const o of front) size(o, clamp((edge - o.position.z - 8) / 12)); roadF.visible = edge > 23; roadF2.visible = edge > 82; size(half, clamp((edge - 5) / 8)); half.scale.set(1, half.scale.y, 1);
  // the flush
  const f1 = ramp(t, T.flush, T.flush + 0.75); toilet.tank.scale.y = mix(1, 0.12, f1 * (1 - ramp(t, 3, 6))) ; toilet.bowl.scale.y = mix(1, 1.75, hump(t, T.flush + 0.1, T.flush + 0.45, 0.25, 0.5)) * mix(1, 0.8, f1); toilet.bowlMat.color.set('#8fb7b5').lerp(new THREE.Color('#a98a5a'), 0.55 * hump(t, T.flush, T.flush + 0.6));
  uHouse.head.value = t < 9 ? keys(t, [[0, -2], [T.flush + 0.25, -1], [T.where + 0.35, sFloor], [T.notRiver + 0.1, sFloor + 3], [T.under - 0.1, sGround + 0.5], [T.pipe - 0.2, sBox + 1], [T.pipe + 0.75, pHouse.length + 7]]) : -20; uHouse.run.value = t * 5;
  swirl.set(t, hump(t, T.flush, T.flush + 0.9), (u, l, o) => { const a = l.a * 6.28 + u * 9, r = 0.2 * (1 - u * 0.75); o.set(HX + 1.24 + Math.cos(a) * r, F2 + 0.72 - u * 0.36, -0.2 + Math.sin(a) * 0.1); });
  // the sewer
  const hx = t < T.net + 1 ? keys(t, [[T.pipe + 0.35, -60], [T.slope, -48], [T.flows + 0.8, -28], [T.net + 1, -10]]) : keys(t, [[T.but - 0.6, -26], [T.thing + 0.6, -7], [T.wipe + 0.2, -1], [T.stuck + 0.5, 0], [T.pass + 0.2, 4], [T.plant + 0.2, 26]]);
  uMain.head.value = t < T.pipe + 0.3 ? -30 : onMain(hx); uMain.run.value = t * 3.4 - 2.4 * ramp(t, T.oil, T.stuck) * Math.min(1.4, Math.max(0, t - T.oil)); uMain.clog.value = ramp(t, T.wipe + 0.5, T.stuck + 0.25) * (1 - 0.35 * ramp(t, T.pass, T.pass + 0.8)) * (t < T.so + 0.6 ? 1 : 0); uMain.hit.value = hump(t, T.stuck, T.stuck + 0.55, 0.12); uOut.run.value = t * 4;
  const tangle = ramp(t, T.wipe - 0.3, T.stuck);
  wipeSpots.forEach((w, i) => { const k = ramp(t, w.at, w.at + 1.5), on = t > w.at && t < T.so + 0.6, x = mix(CLOG - 15, CLOG + w.a - 0.2, k), wob = 1 - 0.85 * k; wipes[i % 3].at(Math.floor(i / 3), x, sewer(x) + mix(-0.35, w.b * 0.95, k) + 0.12 * Math.sin(t * 5 + i) * wob, w.z, on ? 0.92 : 0, w.r[0] + t * 2 * wob, w.r[1], w.r[2] + t * 1.4 * wob); }); wipes.forEach((w) => w.done());
  blobSpots.forEach((b, i) => { const k = ramp(t, b.at, b.at + 1.3), on = t > b.at && t < T.so + 0.6, x = mix(CLOG - 14, CLOG + b.a, k); blobs.at(i, x, sewer(x) + mix(0.1, b.b, k), b.z, on ? b.s * (0.55 + 0.45 * tangle) : 0, 0, 0, i, b.s * 0.7 * (0.55 + 0.45 * tangle)); }); blobs.done();
  flash(fat, t, [[T.stuck, COLOR.merah, 0.35]]); flash(clothMat, t, [[T.stuck, COLOR.merah, 0.45], [T.screened, COLOR.oren, 0.6]]);
  // the plant
  screw.userData.spin.rotation.y = -t * 3.2; bridge.rotation.y = 0.35 * Math.sin(t * 0.25); scraper.position.x = CL.x; scraper.scale.x = Math.max(0.25, Math.abs(Math.cos(t * 0.5)));
  junk.forEach(([o, dx, dy, spin], i) => { const at = T.plant + 0.35 + i * 0.13, k = ramp(t, at, at + 0.9), x = mix(CHAN[0] - 0.3, SCREEN + dx + 0.36 * dy - 0.35, k); o.visible = t > at && t < T.free; o.position.set(x, G - 1.9 + dy * mix(0.75, 1, k) + 0.08 * Math.sin(t * 4 + i) * (1 - k), -0.35 - (i % 3) * 0.35); o.rotation.set(0, 0.3 * i, spin * 2 * (1 - k) + spin * 0.6); });
  const sunk = ramp(t, T.sand - 0.2, T.then); sandSpots.forEach((q, i) => { const k = clamp((t - q.at) / 1.3), xx = mix(q.x, 52 + (q.x - 52) * 0.35, k * k); sand.at(i, xx, mix(LEVEL.chan - 0.3 - q.k * 1.2, G - 5.2, k * k * 0.4 + k * 0.6), q.z, t > q.at && k < 1 ? q.s * 1.15 : 0, i, i); }); sand.done(); heap.scale.set(0.6 + 1.5 * sunk, 0.05 + 0.62 * sunk, 0.4);
  const eaten = ramp(t, T.eat, T.dirty - 0.3); wAir.u.clean.value = 0.75 * eaten; wAir.u.cB.value.set('#7a7152').lerp(new THREE.Color('#7f927a'), eaten);
  bubbleSpots.forEach((b, i) => { const k = (t * b.v + b.o) % 1, y = mix(G - 6.6, LEVEL.air - 0.05, k); bubbles.at(i, b.x + b.w * k + 0.16 * Math.sin(t * 3 + i), y, b.z, b.s * (0.6 + 0.9 * k)); }); bubbles.done();
  germSpots.forEach((g, i) => { const k = grow(t, g.at, 0.6) * (t < T.free ? 1 : 0), a = g.q + 0.7 * Math.sin(t * 0.9 + g.p); germs.at(i, g.x + 0.8 * Math.sin(t * 0.8 + g.p), g.y + 0.5 * Math.sin(t * 1.1 + g.q), g.z, g.s * k, 0.3 * Math.sin(t * 2 + g.p), 0, a + 0.16 * Math.sin(t * 9 + g.p)); }); germs.done();
  crumbSpots.forEach((c, i) => crumbs.at(i, c.x + 0.6 * Math.sin(t * 0.7 + c.p), c.y + 0.4 * Math.sin(t * 0.9 + c.p * 2), c.z, t < T.free ? c.s * (1 - ramp(t, c.gone, c.gone + 0.35)) : 0, t + i, i)); crumbs.done();
  const down = ramp(t, T.dirty - 0.4, T.clear); fallSpots.forEach((c, i) => { const k = clamp((t - (T.dirty - 0.5) - c.d * 1.1) / 1.5), y = mix(c.y0, c.floor + 0.1, k); falling.at(i, CL.x + c.x * (1 - 0.12 * k), y, c.z, k < 1 ? c.s : 0, t + i, i); }); falling.done();
  wCl.u.clean.value = down; wCl.u.cB.value.set('#7d7355').lerp(new THREE.Color('#4a92a4'), down); wCl.u.cA.value.copy(wCl.u.cB.value); wCl.u.glow.value = hump(t, T.clear, T.clear + 0.5);
  { const p = sludge.geometry.attributes.position; for (let i = 0; i <= 40; i++) { const x = -8.5 + 17 * i / 40, floor = Math.max(0, (Math.abs(x) - 1.3) / 7.25 * 2.8); p.setY(i * 2 + 1, floor + (0.12 + 1.05 * down) * (0.75 + 0.35 * noise(x * 1.1, 3)) * (1 - 0.55 * (Math.abs(x) / 8.5) ** 2)); } p.needsUpdate = true; }
  // out to the river
  fallW.set(t * 2.2, 1, (u, l, o) => o.set(115.9 + u * (2 + l.a * 0.9), G - 1.85 + (l.b - 0.5) * 0.7 * (1 - u * 0.6) - 1.3 * u * u, -0.3 + (l.c - 0.5) * 1.1)); foam(0, 118.6, 0, 3.6, 0.9); ferry.position.set(146, 0.3 + 0.06 * Math.sin(t * 1.7), -58 + (t - 30) * 3.4); ferry.rotation.set(0.02 * Math.sin(t * 1.3), -Math.PI / 2, 0); foam(1, 146, ferry.position.z - 8, 3, 0.4);
  // slope lines, network
  flat.visible = slope.visible = t > T.pipe + 0.4 && t < T.net; if (flat.visible) { const gone = 1 - ramp(t, T.net - 0.5, T.net - 0.1); flat.set((i) => ramp(t, T.pipe + 0.5 + i * 0.03, T.pipe + 0.65 + i * 0.03) * gone); slope.set((i) => ramp(t, T.slope - 0.35 + i * 0.03, T.slope - 0.2 + i * 0.03) * gone); }
  net.visible = t > T.net && t < T.but + 0.2; if (net.visible) { netMat.opacity = 0.92 * (1 - ramp(t, T.but - 0.35, T.but + 0.05)); net.set((i) => { const at = T.net + 0.35 + 2.3 * reachOf[i] / far; return ramp(t, at, at + 0.2); }); }
  cars.begin(); traffic.forEach((c) => { if (c.z > 0 && edge < 24) return; const x = ((c.x + t * c.v) % 140); cars.add({ x: c.lane ? 10 - x : x - 126, y: G + 0.14, z: c.z + (c.lane ? 2 : -2), turn: c.lane ? Math.PI / 2 : -Math.PI / 2, id: c.id }); }); cars.end();
}
function overlay(t) {
  label(t, [HX + 2.12, F2 + 1.9, -0.4], 'Flush', 0.12, T.go - 0.1, [-210, -130]);
  label(t, [-52, sewer(-52) + R1 + 0.55, 0.4], 'Lantai rata', T.pipe + 0.8, T.slope - 0.05, [90, -170]);
  label(t, [-36, sewer(-36) + R1 + 0.55, 0.4], 'Paip condong', T.slope + 0.55, T.net - 0.35, [60, -210]);
  board(t, [-30, G, 10], [60, -120], 'Paip kumbahan', '23,000 km', 'di Semenanjung', T.long + 0.7, T.but - 0.1, { zoom: 1.25 });
  label(t, [CLOG - 0.6, sewer(CLOG) + 0.3, 0], 'Tisu basah', T.wipe, T.oil - 0.05, [130, -190]); label(t, [CLOG + 0.4, sewer(CLOG) + 0.8, 0], 'Minyak masak', T.oil, T.stuck + 0.6, [90, -230]);
  label(t, [SCREEN + 0.1, G + 0.5, -0.1], 'Penapis', T.trash, T.sand - 0.05, [120, -170]); label(t, [52, G - 5, 0], 'Pasir', T.sand + 0.2, T.then + 0.2, [170, -150]);
  label(t, [69.8, G - 3, -0.3], 'Bakteria', T.bugs + 0.2, T.eat + 0.9, [-120, -300]);
  board(t, [72, G - 1, 0], [20, -330], 'Masa', `${Math.round(24 * ramp(t, T.eat + 0.9, T.hours + 0.75))} jam`, 'bakteria bekerja', T.eat + 0.95, T.dirty + 0.05, { zoom: 1.15, hot: t > T.hours + 0.6 });
  label(t, [CL.x - 2.6, G - 6.2, 0], 'Mendap', T.settle, T.clear + 0.2, [-110, 200]); label(t, [CL.x + 4.6, G - 1.9, 0], 'Jernih', T.clear, T.free, [60, -300]);
  label(t, [122, 0.2, 2], 'Sungai', T.river, T.honest, [60, -230]);
}

// 6. SOUND
film3d({
  duration: END, update, overlay,
  sfx: [
    { type: 'angin', from: 0, to: END, gain: 0.12 }, { type: 'air', from: T.flush, to: T.down, gain: 1.3 }, { type: 'percik', at: T.flush + 0.1, gain: 0.6 }, { type: 'pop', at: 0.15 }, { type: 'desir', at: T.where + 0.3 }, { type: 'air', from: T.down, to: T.net, gain: 0.7 }, { type: 'ting', at: T.slope },
    { type: 'gemuruh', at: T.net - 0.4, dur: 1.4, gain: 0.55 }, ...Array.from({ length: 8 }, (_, i) => ({ type: 'pop', at: T.net + 0.5 + i * 0.22, gain: 0.45 })), { type: 'ting', at: T.long + 0.7 }, { type: 'enjin', from: T.net, to: T.but, gain: 0.25 }, { type: 'gemuruh', at: T.but - 0.5, dur: 1, gain: 0.45 },
    { type: 'air', from: T.but, to: T.stuck, gain: 0.8 }, { type: 'pop', at: T.wipe }, { type: 'pop', at: T.oil }, { type: 'hentak', at: T.stuck, gain: 0.9 }, { type: 'derit', from: T.stuck, to: T.pass, gain: 0.5 }, { type: 'desir', at: T.pass + 0.2 }, { type: 'air', from: T.pass, to: T.bugs, gain: 0.8 }, { type: 'hentak', at: T.screened, gain: 0.5 }, { type: 'pop', at: T.sand + 0.2 },
    { type: 'air', from: T.bugs, to: T.dirty, gain: 1 }, { type: 'desir', at: T.then }, { type: 'pop', at: T.bugs + 0.2 }, { type: 'ting', at: T.hours + 0.7 }, { type: 'desir', at: T.dirty }, { type: 'ting', at: T.clear }, { type: 'air', from: T.free, to: T.honest, gain: 1.1 }, { type: 'percik', at: T.river - 0.3, gain: 0.5 }, { type: 'desir', at: T.so + 0.2, gain: 1.1 }, { type: 'pop', at: T.who },
  ],
});
