// BAHAYA DALAM RUMAH #2: tong gas dapur. Dark studio teardown look (see the bongkar-style skill), plus a night
// kitchen that builds up round the tank, a 3D hand, a gas leak that creeps along the floor, a light-switch spark, a flash fire and a rewind.
// Everything on screen is a pure function of canonical time t.
import * as THREE from "three";
import { EffectComposer } from "./lib/jsm/postprocessing/EffectComposer.js";
import { RenderPass } from "./lib/jsm/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "./lib/jsm/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "./lib/jsm/postprocessing/OutputPass.js";
import { RoundedBoxGeometry } from "./lib/jsm/geometries/RoundedBoxGeometry.js";
import { RoomEnvironment } from "./lib/jsm/environments/RoomEnvironment.js";
import { mergeGeometries } from "./lib/jsm/utils/BufferGeometryUtils.js";
import { T, DURATION } from "./beats.js";

// ---------- helpers ----------
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const lerp = (a, b, u) => a + (b - a) * u;
const ss = (e0, e1, x) => { const u = clamp((x - e0) / (e1 - e0)); return u * u * (3 - 2 * u); };
const win = (a, b, x, f = 0.3) => ss(a, a + f, x) * (1 - ss(b - f, b, x)); // 0→1→0 window
function mulberry32(a) { return function () { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const V = (x, y, z) => new THREE.Vector3(x, y, z);


export const PAL = {
  accent: 0xff7a1a, // UI orange: ring, sweep plane, key words
  paint: 0xa3261d, paintCut: 0xb9bdc3, steel: 0xb9bdc3, brass: 0xe3b24a, brassCut: 0xf2d27c,
  hoseNew: 0xc4542a, hoseOld: 0x8e4a33, hoseCut: 0xd9774c, hoseOldCut: 0xb0694a,
  lpg: 0xd8c47c, lpgCut: 0xeadb98, plastic: 0xeeebe5, plasticCut: 0xd2cdc4, brown: 0x7a4a2a, blue: 0x2f6fd0,
  gas: [0.3, 0.58, 1.0],
};
const FLOOR = 0;
const SPX = 40;                       // world x of the hose samples
const TX = -1, TZ = -2.5;             // tank centre on the floor (main group coords)
const WZ = -8;                        // kitchen back wall, front face
const SWP = [-10, 27, WZ];            // light switch box on the wall
const LP = [1.55, 12.75, -2.5];       // the leaking hose clamp (regulator end)
const XW = -16, DZ0 = 4, DZ1 = 20;    // left wall x, doorway (in the left wall) z range

export function createWorld(canvas, W, H, scale = 1, opts = {}) {
  const realRandom = Math.random; Math.random = mulberry32(1234); // addons seed noise with Math.random
  const rnd = mulberry32(77);

  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1);
  const RW = Math.round(W * scale), RH = Math.round(H * scale);
  renderer.setSize(RW, RH, false);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 0.92;
  renderer.localClippingEnabled = true;
  renderer.shadowMap.enabled = opts.shadow ?? true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;

  const scene = new THREE.Scene();
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.6;
  const camera = new THREE.PerspectiveCamera(30, W / H, 0.1, 800);

  // ---------- backdrop ----------
  {
    const c = document.createElement("canvas"); c.width = 270; c.height = 480; const g = c.getContext("2d");
    const lg = g.createLinearGradient(0, 0, 0, 480);
    lg.addColorStop(0, "#2f3440"); lg.addColorStop(0.34, "#626877"); lg.addColorStop(0.62, "#4a403d"); lg.addColorStop(0.82, "#2a1c16"); lg.addColorStop(1, "#0c0908");
    g.fillStyle = lg; g.fillRect(0, 0, 270, 480);
    const rg = g.createRadialGradient(135, 190, 0, 135, 190, 300);
    rg.addColorStop(0, "rgba(0,0,0,0)"); rg.addColorStop(0.55, "rgba(0,0,0,0.08)"); rg.addColorStop(1, "rgba(0,0,0,0.5)");
    g.fillStyle = rg; g.fillRect(0, 0, 270, 480);
    const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; scene.background = tex;
  }

  // ---------- light ----------
  scene.add(new THREE.HemisphereLight(0xdfe6ff, 0x3a2a22, 0.5));
  const key = new THREE.DirectionalLight(0xffffff, 1.9); key.position.set(-16, 36, 28); scene.add(key); scene.add(key.target); key.target.position.set(2, 9, -1);
  key.castShadow = true; key.shadow.mapSize.set(scale < 1 ? 1024 : 2048, scale < 1 ? 1024 : 2048); key.shadow.bias = -0.0005; key.shadow.normalBias = 0.03; key.shadow.radius = 6;
  { const c = key.shadow.camera; c.left = -30; c.right = 30; c.top = 34; c.bottom = -22; c.near = 1; c.far = 120; }
  const fill = new THREE.DirectionalLight(0xbfd4ff, 0.7); fill.position.set(18, 8, 20); scene.add(fill);
  const rim = new THREE.DirectionalLight(0xffa25c, 1.4); rim.position.set(16, 10, -16); scene.add(rim);

  // ---------- floor: grid, shadow blob, orange ring ----------
  const grid = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), new THREE.ShaderMaterial({
    transparent: true, depthWrite: false,
    vertexShader: `varying vec2 vP; void main(){ vP = position.xy; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
    fragmentShader: `varying vec2 vP;
      float line(vec2 p, float s){ vec2 g = abs(fract(p/s - 0.5) - 0.5) / fwidth(p/s); return 1.0 - min(min(g.x, g.y), 1.0); }
      void main(){ float a = line(vP, 4.8)*0.55 + line(vP, 24.0)*0.35; a *= 1.0 - smoothstep(20.0, 110.0, length(vP)); gl_FragColor = vec4(vec3(0.92,0.94,1.0), a*0.24); }`,
  }));
  grid.rotation.x = -Math.PI / 2; grid.rotation.z = 0.62; grid.position.y = FLOOR; scene.add(grid);
  const blob = new THREE.Mesh(new THREE.CircleGeometry(6, 48), new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, uniforms: { k: { value: 1 } },
    vertexShader: `varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
    fragmentShader: `uniform float k; varying vec2 vU; void main(){ float d = length(vU-0.5)*2.0; gl_FragColor = vec4(0.0,0.0,0.0,(1.0-smoothstep(0.0,1.0,d))*0.35*k); }`,
  }));
  blob.rotation.x = -Math.PI / 2; blob.position.set(0, FLOOR + 0.02, 0); scene.add(blob);
  const shadowFloor = new THREE.Mesh(new THREE.PlaneGeometry(160, 160), new THREE.ShadowMaterial({ opacity: 0.5 })); shadowFloor.rotation.x = -Math.PI / 2; shadowFloor.position.y = FLOOR + 0.01; shadowFloor.receiveShadow = true; scene.add(shadowFloor);
  const hot = (c, m = 2.2) => new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(m), transparent: true, depthWrite: false, toneMapped: false, side: THREE.DoubleSide });
  const ring = new THREE.Group(); ring.position.y = FLOOR + 0.03; ring.rotation.x = -Math.PI / 2; scene.add(ring);
  const ringLine = new THREE.Mesh(new THREE.RingGeometry(6.0, 6.1, 128), hot(PAL.accent, 1.6)); ring.add(ringLine);
  const dots = new THREE.Group(); ring.add(dots);
  for (let i = 0; i < 110; i++) { const a = (i / 110) * Math.PI * 2; const d = new THREE.Mesh(new THREE.CircleGeometry(0.07, 8), ringLine.material); d.position.set(Math.cos(a) * 6.9, Math.sin(a) * 6.9, 0); dots.add(d); }

  // ---------- dust ----------
  const dustN = 70, dustSeed = []; const dustGeo = new THREE.BufferGeometry(); dustGeo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(dustN * 3), 3));
  for (let i = 0; i < dustN; i++) dustSeed.push([lerp(-16, 20, rnd()), lerp(1, 26, rnd()), lerp(-12, 10, rnd()), rnd() * 6.28, 0.2 + rnd() * 0.3]);
  const dust = new THREE.Points(dustGeo, new THREE.PointsMaterial({ color: 0xffffff, size: 0.1, transparent: true, opacity: 0.35, depthWrite: false })); scene.add(dust);

  // ---------- cut planes ----------
  const L = new THREE.Group(); scene.add(L);                                   // tank, hose, stove, kitchen, switch, hand
  const TK = new THREE.Group(); TK.position.set(TX, 0, TZ); L.add(TK);         // the tank (its own cut)
  const SWR = new THREE.Group(); SWR.position.set(...SWP); SWR.rotation.y = Math.PI / 2; L.add(SWR); // switch: local z = world x (side cut)
  const SWI = new THREE.Group(); SWI.rotation.y = -Math.PI / 2; SWR.add(SWI);
  const S = new THREE.Group(); S.position.set(SPX, 1.6, 0); scene.add(S);      // the two hose samples
  const mkPlane = (root) => { const p = new THREE.Plane(V(0, 0, -1), 99); p.userData = { root, capRoot: new THREE.Group(), c: 99 }; root.add(p.userData.capRoot); return p; };
  const planeTank = mkPlane(TK), planeSw = mkPlane(SWR), planeSpec = mkPlane(S);
  const capGeo = new THREE.PlaneGeometry(1, 1), stencilMeshes = [];
  let order = 1;
  const phys = (o) => new THREE.MeshPhysicalMaterial({ roughness: 0.4, metalness: 0, ...o });
  const metal = (c, r = 0.28, o = {}) => phys({ color: c, metalness: 1, roughness: r, ...o });

  function solid(parent, geo, mat, capOpts, plane, pos) {
    const g = new THREE.Group(); if (pos) g.position.copy(pos); parent.add(g);
    mat.clippingPlanes = [plane];
    const m = new THREE.Mesh(geo, mat); m.castShadow = !mat.transparent; m.receiveShadow = !mat.transparent; g.add(m);
    const sBase = { depthWrite: false, depthTest: false, colorWrite: false, stencilWrite: true, stencilFunc: THREE.AlwaysStencilFunc, clippingPlanes: [plane] };
    const inc = THREE.IncrementWrapStencilOp, dcr = THREE.DecrementWrapStencilOp;
    const sb = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ ...sBase, side: THREE.BackSide, stencilFail: inc, stencilZFail: inc, stencilZPass: inc }));
    const sf = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ ...sBase, side: THREE.FrontSide, stencilFail: dcr, stencilZFail: dcr, stencilZPass: dcr }));
    sb.renderOrder = sf.renderOrder = order; g.add(sb, sf);
    const rep = THREE.ReplaceStencilOp;
    const cap = new THREE.Mesh(capGeo, phys({ roughness: 0.55, ...capOpts, polygonOffset: true, polygonOffsetFactor: 0, polygonOffsetUnits: -4 * order, stencilWrite: true, stencilRef: 0, stencilFunc: THREE.NotEqualStencilFunc, stencilFail: rep, stencilZFail: rep, stencilZPass: rep }));
    cap.renderOrder = order + 0.5; cap.receiveShadow = true;
    const root = plane.userData.root;
    geo.computeBoundingSphere(); root.updateMatrixWorld(true); const c = g.localToWorld(geo.boundingSphere.center.clone()); root.worldToLocal(c);
    cap.position.set(c.x, c.y, 0); cap.scale.setScalar(geo.boundingSphere.radius * 2.3);
    plane.userData.capRoot.add(cap);
    stencilMeshes.push([sb, sf, cap, plane, g]); order += 1;
    g.userData.mat = mat; g.userData.capMat = cap.material; g.userData.mesh = m;
    return g;
  }
  const deco = (parent, geo, mat, plane, pos) => { if (plane) mat.clippingPlanes = [plane]; const m = new THREE.Mesh(geo, mat); m.castShadow = m.receiveShadow = true; if (pos) m.position.copy(pos); parent.add(m); return m; };
  const flip = (geo) => { const g = geo.index ? geo.toNonIndexed() : geo; for (const k of ["position", "normal", "uv"]) { const a = g.attributes[k]; if (!a) continue; const n = a.itemSize, arr = a.array;
      for (let i = 0; i < arr.length; i += 3 * n) for (let j = 0; j < n; j++) { const x = arr[i + n + j]; arr[i + n + j] = arr[i + 2 * n + j]; arr[i + 2 * n + j] = x; }
      if (k === "normal") for (let i = 0; i < arr.length; i++) arr[i] = -arr[i]; } return g; };
  const ni = (g) => (g.index ? g.toNonIndexed() : g);
  const rb = (w, h, d, r = 0.05, s = 3) => new RoundedBoxGeometry(w, h, d, s, r);
  const hollowBox = (w, h, d, r, th) => mergeGeometries([ni(rb(w, h, d, r, 6)), flip(rb(w - 2 * th, h - 2 * th, d - 2 * th, Math.max(0.02, r - th), 6))]);
  const box = (w, h, d) => new THREE.BoxGeometry(w, h, d);
  const curve = (pts) => new THREE.CatmullRomCurve3(pts.map((p) => V(p[0], p[1], p[2])), false, "centripetal");
  const cyl = (r, h, s = 28) => new THREE.CylinderGeometry(r, r, h, s);
  const lathe = (pts, seg = 64) => new THREE.LatheGeometry(pts.map(([r, y]) => new THREE.Vector2(r, y)), seg);
  // closed shell of revolution: outer profile up the outside, inner profile back down the inside
  const shell = (outer, th, seg = 72) => { const inner = outer.map(([r, y], i) => [Math.max(0.001, r - th), y + (i === 0 ? th : i === outer.length - 1 ? -th : 0)]).reverse(); return lathe([...outer, ...inner], seg); };

  // ---------- the LPG tank (14 kg): foot ring, welded body, shroud, valve, regulator ----------
  const paint = () => phys({ color: PAL.paint, roughness: 0.32, metalness: 0.25, clearcoat: 0.7, clearcoatRoughness: 0.25 });
  const steelCap = { color: PAL.paintCut, metalness: 1, roughness: 0.35 };
  const body = []; for (let a = 0; a <= 10; a++) { const u = (a / 10) * Math.PI / 2; body.push([0.001 + 3 * Math.sin(u), 2.2 - 1.2 * Math.cos(u)]); }
  for (let a = 0; a <= 10; a++) { const u = (a / 10) * Math.PI / 2; body.push([0.001 + 3 * Math.cos(u), 10.2 + 1.3 * Math.sin(u)]); }
  solid(TK, shell(body, 0.14), paint(), steelCap, planeTank);
  solid(TK, shell([[2.5, 0], [2.62, 0], [2.62, 1.6], [2.5, 1.6]].map(([r, y]) => [r, y]), 0.0001), paint(), steelCap, planeTank);
  solid(TK, lathe([[2.18, 10.6], [2.34, 10.6], [2.34, 12.3], [2.44, 12.42], [2.44, 12.62], [2.18, 12.62], [2.18, 10.6]]), paint(), steelCap, planeTank);
  // white "LPG 14 KG" band (decal, clipped with the tank)
  { const c = document.createElement("canvas"); c.width = 512; c.height = 160; const g = c.getContext("2d");
    g.fillStyle = "#f2efe8"; g.font = "bold 92px sans-serif"; g.textAlign = "center"; g.fillText("LPG 14 KG", 256, 104);
    g.fillRect(40, 128, 432, 8);
    const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
    const dg = new THREE.CylinderGeometry(3.015, 3.015, 2.0, 48, 1, true, -0.95 + Math.PI / 2 - 0.35, 1.9);
    deco(TK, dg, phys({ map: tex, transparent: true, roughness: 0.4, clearcoat: 0.6, depthWrite: false }), planeTank, V(0, 6.6, 0)).castShadow = false; }
  // valve (brass) and regulator (silver body, black knob, outlet to +x)
  solid(TK, lathe([[0.001, 11.3], [0.55, 11.3], [0.55, 11.9], [0.75, 11.95], [0.75, 12.45], [0.001, 12.45]], 32), metal(PAL.brass, 0.25), { color: PAL.brassCut, metalness: 1, roughness: 0.35 }, planeTank);
  solid(TK, rb(1.4, 0.6, 0.7, 0.1), metal(PAL.brass, 0.25), { color: PAL.brassCut, metalness: 1, roughness: 0.35 }, planeTank, V(0.9, 12.0, 0));
  const reg = new THREE.Group(); TK.add(reg);
  solid(reg, lathe([[0.001, 12.45], [1.35, 12.45], [1.45, 12.7], [1.45, 13.3], [1.2, 13.6], [0.001, 13.6]], 40), metal(0xc9ced6, 0.3), { color: 0xaab1bb, metalness: 1, roughness: 0.35 }, planeTank);
  const knob = new THREE.Group(); knob.position.y = 13.6; reg.add(knob);
  solid(knob, rb(1.5, 0.55, 0.55, 0.18), phys({ color: 0x1c1d21, roughness: 0.35, clearcoat: 0.6 }), { color: 0x34363c }, planeTank, V(0, 0.28, 0));
  solid(knob, cyl(0.45, 0.3), phys({ color: 0x1c1d21, roughness: 0.35 }), { color: 0x34363c }, planeTank, V(0, 0.08, 0));
  solid(reg, cyl(0.24, 1.3).rotateZ(Math.PI / 2), metal(PAL.brass, 0.25), { color: PAL.brassCut, metalness: 1 }, planeTank, V(1.95, 12.75, 0));
  // inside: liquid LPG at about 80 %, vapour above
  const liq = []; for (let a = 0; a <= 10; a++) { const u = (a / 10) * Math.PI / 2; liq.push([0.001 + 2.84 * Math.sin(u), 2.34 - 1.06 * Math.cos(u)]); }
  liq.push([2.84, 8.6], [0.001, 8.6]);
  const liquid = solid(TK, lathe(liq), phys({ color: PAL.lpg, roughness: 0.08, clearcoat: 1, emissive: 0x3a2a08, emissiveIntensity: 0.4 }), { color: PAL.lpgCut, roughness: 0.15, emissive: 0x2a2008, emissiveIntensity: 0.4 }, planeTank);
  const VAP = 70, vapSeed = []; for (let i = 0; i < VAP; i++) vapSeed.push([rnd(), rnd(), rnd(), rnd()]);
  const vap = new THREE.InstancedMesh(new THREE.SphereGeometry(0.07, 8, 6), hot(0x9fd0ff, 1.8), VAP); vap.frustumCulled = false; TK.add(vap);

  // ---------- the hose (regulator outlet → stove inlet) ----------
  const toL = (x, y, z) => [TX + x, y, TZ + z];
  const HOSE = curve([toL(2.55, 12.75, 0), toL(3.3, 12.5, 0.6), toL(3.35, 13.8, 1.7), toL(2.9, 16.4, 1.4), toL(2.95, 18.3, 0.9), toL(3.6, 18.75, 1.0)]);
  const hoseMat = phys({ color: PAL.hoseOld, roughness: 0.62, clearcoat: 0.15, transparent: true, emissive: 0xffffff, emissiveIntensity: 0 });
  const hoseMesh = deco(L, new THREE.TubeGeometry(HOSE, 120, 0.34, 16), hoseMat, null);
  for (const u of [0.02, 0.985]) { const p = HOSE.getPointAt(u), tg = HOSE.getTangentAt(u); const cl = deco(L, new THREE.TorusGeometry(0.4, 0.09, 8, 24), metal(0xd0d4da, 0.25), null, p); cl.quaternion.setFromUnitVectors(V(0, 0, 1), tg); }

  // ---------- the stove (two burners) ----------
  const STV = V(9.5, 18.9, -1.5);
  const stove = new THREE.Group(); stove.position.copy(STV); L.add(stove);
  deco(stove, rb(13, 1.3, 7.6, 0.3), metal(0xb9bdc2, 0.32), null);
  deco(stove, rb(12.5, 0.14, 7.1, 0.06), phys({ color: 0x101114, roughness: 0.08, clearcoat: 1 }), null, V(0, 0.66, 0));
  const BURN = [V(-3.1, 0.8, 0.2), V(3.1, 0.8, 0.2)];
  for (const b of BURN) {
    deco(stove, cyl(1.45, 0.24, 36), metal(0x2a2a2e, 0.45), null, V(b.x, b.y, b.z));
    deco(stove, cyl(1.0, 0.3, 32), phys({ color: 0x18181b, roughness: 0.5 }), null, V(b.x, b.y + 0.2, b.z));
    for (let k = 0; k < 4; k++) { const a = (k / 4) * Math.PI * 2 + Math.PI / 4; const m = deco(stove, box(1.2, 0.18, 0.2), phys({ color: 0x141416, roughness: 0.6 }), null, V(b.x + Math.cos(a) * 1.75, b.y + 0.45, b.z + Math.sin(a) * 1.75)); m.rotation.y = -a; }
    deco(stove, cyl(0.5, 0.5).rotateX(Math.PI / 2), phys({ color: 0x1c1d21, roughness: 0.4 }), null, V(b.x, -0.05, 4.0));
  }
  deco(stove, cyl(0.2, 0.7).rotateZ(Math.PI / 2), metal(PAL.brass, 0.25), null, V(-6.75, -0.15, 0.4)); // inlet nozzle
  const drop = (w, h) => new THREE.LatheGeometry([0, 0.04, 0.12, 0.22, 0.36, 0.5, 0.64, 0.78, 0.9, 1].map((u) => new THREE.Vector2(w * Math.sin(Math.PI * Math.pow(u, 0.62)) * (1 - 0.25 * u) + 0.001, u * h)), 16);
  const addMat = (c, m, o) => { const k = hot(c, m); k.blending = THREE.AdditiveBlending; k.opacity = o; return k; };
  const flames = [];
  for (const b of BURN) for (let k = 0; k < 14; k++) { const a = (k / 14) * Math.PI * 2, g = new THREE.Group(); g.position.set(b.x + Math.cos(a) * 1.05, b.y + 0.32, b.z + Math.sin(a) * 1.05); g.rotation.set(Math.sin(a) * 0.5, 0, -Math.cos(a) * 0.5); stove.add(g);
    g.add(new THREE.Mesh(drop(0.2, 0.9), addMat(0x2a6bff, 1.3, 0.55)), new THREE.Mesh(drop(0.1, 0.5), addMat(0x9fd8ff, 1.6, 0.7))); g.userData.k = k; flames.push(g); }
  const flameLight = new THREE.PointLight(0x5a8cff, 0, 30, 1.5); flameLight.position.set(STV.x, STV.y + 3, STV.z + 2); L.add(flameLight);

  // ---------- the light switch (surface box on the kitchen wall), built facing +z inside SWI ----------
  const swCap = { color: PAL.plasticCut, roughness: 0.5 };
  solid(SWI, hollowBox(2.0, 2.0, 1.3, 0.16, 0.1), phys({ color: PAL.plastic, roughness: 0.35, clearcoat: 0.5 }), swCap, planeSw, V(0, 0, 0.65));
  const rocker = new THREE.Group(); rocker.position.set(0, 0, 1.3); SWI.add(rocker);
  solid(rocker, rb(0.95, 1.35, 0.3, 0.09), phys({ color: 0xf6f4ef, roughness: 0.3, clearcoat: 0.7 }), swCap, planeSw, V(0, 0, 0.12));
  solid(rocker, box(0.16, 0.16, 0.7), phys({ color: 0xd8d3ca, roughness: 0.4 }), swCap, planeSw, V(0, 0, -0.3));
  const brassM = () => metal(PAL.brass, 0.25), brassCap = { color: PAL.brassCut, metalness: 1, roughness: 0.35 };
  solid(SWI, box(0.5, 0.42, 0.5), brassM(), brassCap, planeSw, V(0, 0.55, 0.38));
  solid(SWI, box(0.5, 0.42, 0.5), brassM(), brassCap, planeSw, V(0, -0.55, 0.38));
  const arm = new THREE.Group(); arm.position.set(0, 0.45, 0.66); SWI.add(arm);   // moving contact, pivots at the top terminal
  solid(arm, box(0.28, 1.05, 0.1), brassM(), brassCap, planeSw, V(0, -0.5, 0));
  solid(arm, cyl(0.13, 0.12, 16).rotateX(Math.PI / 2), metal(0xe2e4e8, 0.2), { color: 0xf0f0f0, metalness: 1 }, planeSw, V(0, -0.98, -0.08));
  solid(SWI, cyl(0.13, 0.1, 16).rotateX(Math.PI / 2), metal(0xe2e4e8, 0.2), { color: 0xf0f0f0, metalness: 1 }, planeSw, V(0, -0.52, 0.66));
  for (const [y, col] of [[0.55, PAL.brown], [-0.55, PAL.blue]]) deco(SWI, new THREE.TubeGeometry(curve([[0, y, 0.2], [0.25, y * 1.2, 0.15], [0.35, -0.85, 0.2], [0.3, -1.4, 0.25]]), 20, 0.08, 8), phys({ color: col, roughness: 0.4 }), planeSw);
  const ARC = V(0, -0.52, 0.72); // where the spark jumps (SWI local)
  const arcMat = hot(0xbfe0ff, 3.2); arcMat.blending = THREE.AdditiveBlending;
  const arcLine = new THREE.Mesh(new THREE.SphereGeometry(0.12, 12, 8), arcMat); arcLine.position.copy(ARC); SWI.add(arcLine);
  const arcLight = new THREE.PointLight(0x9fd0ff, 0, 8, 1.5); arcLight.position.copy(ARC).add(V(0, 0, 0.6)); SWI.add(arcLight);

  // ---------- the hand ----------
  const skin = phys({ color: 0xc58b66, roughness: 0.55, sheen: 0.7, sheenColor: 0xffc4a0, sheenRoughness: 0.5, clearcoat: 0.08 });
  const nailMat = phys({ color: 0xe9c3b0, roughness: 0.25, clearcoat: 0.6 });
  const hand = new THREE.Group(); hand.scale.setScalar(0.8); L.add(hand);
  const handM = new THREE.Group(); handM.scale.x = -1; hand.add(handM);
  const palm = new THREE.Group(); handM.add(palm);
  deco(palm, rb(2.1, 2.05, 0.62, 0.28, 4), skin, null, V(0, 0, 0));
  const capsX = (r, len) => { const g = new THREE.CapsuleGeometry(r, len, 6, 14); g.rotateZ(Math.PI / 2); g.translate(-len / 2 - r * 0.6, 0, 0); return g; };
  const fingers = [];
  for (const [y, s] of [[0.74, 0.84], [0.25, 1.0], [-0.24, 1.06], [-0.7, 1.0]]) {
    let parent = palm; const joints = []; let x = -1.0;
    for (const [len, r] of [[0.72 * s, 0.205], [0.46 * s, 0.19], [0.34 * s, 0.175]]) {
      const j = new THREE.Group(); j.position.set(x, x === -1.0 ? y : 0, 0); parent.add(j); joints.push(j);
      deco(j, capsX(r, len), skin, null); x = -(len + r * 1.2); parent = j;
    }
    deco(joints[2], rb(0.26, 0.3, 0.08, 0.04), nailMat, null, V(-0.42 * s, 0, 0.15));
    fingers.push(joints);
  }
  const thumb = new THREE.Group(); thumb.position.set(0.35, -0.95, -0.15); palm.add(thumb);
  const thumbJ = [];
  { let parent = thumb, x = 0; for (const [len, r] of [[0.7, 0.25], [0.5, 0.23]]) { const j = new THREE.Group(); j.position.set(x, 0, 0); parent.add(j); thumbJ.push(j); deco(j, capsX(r, len), skin, null); x = -(len + r * 1.2); parent = j; } }
  const wrist = new THREE.Group(); wrist.position.set(1.05, -0.05, 0); palm.add(wrist);
  { const g = new THREE.CapsuleGeometry(0.66, 6.5, 6, 18); g.rotateZ(Math.PI / 2); g.translate(3.5, 0, 0); deco(wrist, g, skin, null);
    const sl = new THREE.CylinderGeometry(0.86, 0.9, 6, 24, 1, true); sl.rotateZ(Math.PI / 2); sl.translate(8.2, 0, 0); deco(wrist, sl, phys({ color: 0x3b4f6b, roughness: 0.85, side: THREE.DoubleSide }), null); }
  wrist.rotation.set(0, -0.55, -0.2);
  function poseHand(curl, point = 0) {
    fingers.forEach((j, i) => { const c = i === 3 ? curl * (1 - point) : curl; j[0].rotation.y = -1.25 * c - 0.1; j[1].rotation.y = -0.5 * c - 0.05; j[2].rotation.y = -0.3 * c; });
    thumb.rotation.set(0.0, -0.7 * curl, -1.05); thumbJ[1].rotation.y = -0.4 * curl;
  }

  // ---------- the two hose samples: same outside, the old one cracked inside ----------
  function hoseSection(cracks) {
    const sh = new THREE.Shape(); sh.absarc(0, 0, 1.3, 0, Math.PI * 2, false);
    const hole = new THREE.Path(); const n = 180;
    for (let i = 0; i <= n; i++) { const a = (i / n) * Math.PI * 2; let r = 0.72;
      for (const [ca, depth, w] of cracks) { let d = Math.abs(((a - ca + Math.PI * 3) % (Math.PI * 2)) - Math.PI); if (d < w) r += depth * (1 - d / w) ** 2.2; }
      const x = Math.cos(a) * r, y = Math.sin(a) * r; i === 0 ? hole.moveTo(x, y) : hole.lineTo(x, y); }
    sh.holes.push(hole);
    return new THREE.ExtrudeGeometry(sh, { depth: 5, bevelEnabled: false, curveSegments: 64, steps: 1 }).translate(0, 0, -2.5);
  }
  const CRACKS = [[0.3, 0.38, 0.09], [1.25, 0.3, 0.08], [2.1, 0.42, 0.1], [2.9, 0.26, 0.07], [3.8, 0.4, 0.09], [4.7, 0.33, 0.08], [5.6, 0.36, 0.09]];
  solid(S, hoseSection([]), phys({ color: PAL.hoseNew, roughness: 0.55, clearcoat: 0.25 }), { color: PAL.hoseCut, roughness: 0.75 }, planeSpec, V(-1.75, 0, 0));
  const oldSpec = solid(S, hoseSection(CRACKS), phys({ color: PAL.hoseOld, roughness: 0.75, clearcoat: 0.05 }), { color: PAL.hoseOldCut, roughness: 0.85, emissive: 0xff3a10, emissiveIntensity: 0 }, planeSpec, V(1.75, 0, 0));
  // crack glow lines on the cut face of the old hose (drawn just in front of the cap)
  const crackMat = hot(0xff5a1a, 2.4); crackMat.opacity = 0;
  const crackG = new THREE.Group(); S.add(crackG);
  for (const [ca, depth] of CRACKS) { const m = new THREE.Mesh(new THREE.PlaneGeometry(depth + 0.1, 0.035), crackMat); m.position.set(1.75 + Math.cos(ca) * (0.72 + depth / 2), Math.sin(ca) * (0.72 + depth / 2), 0); m.rotation.z = ca; crackG.add(m); }
  const SEEP = 60, seepSeed = []; for (let i = 0; i < SEEP; i++) seepSeed.push([Math.floor(rnd() * CRACKS.length), rnd(), rnd(), rnd()]);
  const seep = new THREE.InstancedMesh(new THREE.SphereGeometry(0.06, 8, 6), hot(0x8fc8ff, 1.8), SEEP); seep.frustumCulled = false; S.add(seep);

  // ---------- the kitchen (night) ----------
  const room = new THREE.Group(); L.add(room);
  const pieces = [];
  const piece = (geo, mat, pos, delay, axis = "y") => { const pv = new THREE.Group(); pv.position.set(pos.x, 0, pos.z); room.add(pv);
    const m = deco(pv, geo, mat, null, V(0, pos.y, 0)); pv.userData = { delay, axis }; pieces.push(pv); return m; };
  const canvasTex = (w, h, draw, rep) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; if (rep) t.repeat.set(...rep); return t; };
  const tile = (base, grout, n, rep) => canvasTex(512, 512, (g, w) => { const r2 = mulberry32(5); const s = w / n;
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { const v = r2() * 10; g.fillStyle = `rgb(${base[0] + v},${base[1] + v},${base[2] + v})`; g.fillRect(i * s, j * s, s, s); }
    g.strokeStyle = grout; g.lineWidth = 4; for (let i = 0; i <= n; i++) { g.beginPath(); g.moveTo(i * s, 0); g.lineTo(i * s, w); g.stroke(); g.beginPath(); g.moveTo(0, i * s); g.lineTo(w, i * s); g.stroke(); } }, rep);
  piece(box(140, 0.6, 90), new THREE.MeshStandardMaterial({ map: tile([150, 140, 128], "#5d554c", 4, [14, 9]), roughness: 0.35 }), V(-5, -0.28, WZ + 45), 0, "xz");
  const wallMat = new THREE.MeshStandardMaterial({ color: 0x8f9a8a, roughness: 0.92 });
  piece(box(140, 56, 1), wallMat, V(-5, 28, WZ - 0.5), 0.05);
  piece(box(1, 56, 90), wallMat, V(XW - 0.5, 28, WZ + 45), 0.1);
  // doorway: frame, the night outside, and the door leaf on a hinge
  const frameMat = new THREE.MeshStandardMaterial({ color: 0xe8e2d6, roughness: 0.6 });
  piece(box(0.7, 41.8, 0.9), frameMat, V(XW + 0.3, 20.9, DZ0 - 0.45), 0.14); piece(box(0.7, 41.8, 0.9), frameMat, V(XW + 0.3, 20.9, DZ1 + 0.45), 0.14);
  piece(box(0.7, 0.9, 17.8), frameMat, V(XW + 0.3, 41.4, (DZ0 + DZ1) / 2), 0.16);
  piece(box(0.1, 41, 16), new THREE.MeshStandardMaterial({ color: 0x0a1428, emissive: 0x0b1a3a, emissiveIntensity: 0.6, roughness: 1 }), V(XW + 0.06, 20.5, (DZ0 + DZ1) / 2), 0.15);
  const doorPv = new THREE.Group(); doorPv.position.set(XW + 0.4, 0, DZ0); room.add(doorPv); doorPv.userData = { delay: 0.18, axis: "y" }; pieces.push(doorPv);
  const hinge = new THREE.Group(); doorPv.add(hinge);
  deco(hinge, rb(0.6, 41, 16, 0.1), new THREE.MeshStandardMaterial({ color: 0x7a5236, roughness: 0.55 }), null, V(0, 20.5, 8));
  deco(hinge, cyl(0.25, 1.6, 12).rotateX(Math.PI / 2), metal(0xc9ccd0, 0.3), null, V(0.6, 20, 14.5));
  // counter, top, splashback, window, kettle
  const cab = new THREE.MeshStandardMaterial({ color: 0xe6e1d7, roughness: 0.5 });
  piece(rb(19.4, 16.4, 12, 0.25), cab, V(12.3, 8.4, -2), 0.22);
  for (const x of [7.45, 12.3, 17.15]) piece(box(0.12, 14.4, 0.1), new THREE.MeshStandardMaterial({ color: 0x8a857c }), V(x, 9.3, 4.03), 0.25);
  for (const x of [6.3, 8.6, 11.2, 13.4, 16.0, 18.3]) piece(rb(0.35, 2.6, 0.45, 0.1), metal(0x9a9ea4, 0.3), V(x, 14.2, 4.2), 0.27);
  piece(box(19.4, 1.2, 0.2), new THREE.MeshStandardMaterial({ color: 0x2a2724 }), V(12.3, 0.6, 3.6), 0.24);
  piece(rb(20.4, 1.2, 12.8, 0.2), phys({ color: 0x2e2d31, roughness: 0.3, clearcoat: 0.8 }), V(12.3, 17.6, -1.8), 0.3);
  piece(box(19.4, 12, 0.3), new THREE.MeshStandardMaterial({ map: tile([222, 226, 228], "#a9adb2", 8, [2.2, 1.3]), roughness: 0.2 }), V(12.3, 24.2, WZ + 0.15), 0.34);
  piece(rb(14, 13, 0.8, 0.2), frameMat, V(12.5, 38, WZ + 0.3), 0.38);
  const night = canvasTex(256, 256, (g, w) => { const lg = g.createLinearGradient(0, 0, 0, w); lg.addColorStop(0, "#1b2f58"); lg.addColorStop(1, "#0a1226"); g.fillStyle = lg; g.fillRect(0, 0, w, w);
    const rg = g.createRadialGradient(180, 70, 0, 180, 70, 60); rg.addColorStop(0, "rgba(230,240,255,0.95)"); rg.addColorStop(0.25, "rgba(200,220,255,0.5)"); rg.addColorStop(1, "rgba(120,150,220,0)"); g.fillStyle = rg; g.fillRect(0, 0, w, w); });
  piece(box(12.6, 11.6, 0.2), new THREE.MeshStandardMaterial({ map: night, emissive: 0xffffff, emissiveMap: night, emissiveIntensity: 0.5, roughness: 0.1 }), V(12.5, 38, WZ + 0.75), 0.4);
  piece(box(0.4, 11.6, 0.3), frameMat, V(12.5, 38, WZ + 0.9), 0.42);
  piece(lathe([[0.001, 0], [2.0, 0], [2.2, 0.5], [2.2, 3.6], [1.6, 4.4], [0.001, 4.5]], 32), phys({ color: 0xdfe2e6, roughness: 0.25, metalness: 0.6 }), V(19.6, 18.2, -4.5), 0.45);
  const moon = new THREE.DirectionalLight(0x8fb0ff, 0); moon.position.set(30, 50, 40); L.add(moon);
  const hoodLight = new THREE.PointLight(0xffc27a, 0, 60, 1.3); hoodLight.position.set(12, 32, 2); L.add(hoodLight);
  room.visible = false;

  // ---------- sweep sheets ----------
  function sheet(root, w, h, x, y) {
    const g = new THREE.Group(); root.add(g);
    const fl = new THREE.Mesh(new THREE.PlaneGeometry(w, h), hot(PAL.accent, 1.0)); g.add(fl);
    const edge = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.PlaneGeometry(w, h)), new THREE.LineBasicMaterial({ color: new THREE.Color(PAL.accent).multiplyScalar(2.4), transparent: true, toneMapped: false })); g.add(edge);
    g.userData = { fill: fl, edge, x, y }; return g;
  }
  const sheetTank = sheet(TK, 7.4, 14.4, 0, 6.8), sheetSpec = sheet(S, 7.0, 3.4, 0, 0), sheetSw = sheet(SWR, 3.0, 2.9, -0.7, 0);
  function showSheet(s, k, c) { s.visible = k > 0.01; s.userData.fill.material.opacity = 0.18 * k; s.userData.edge.material.opacity = k; s.position.set(s.userData.x, s.userData.y, c + 0.012); }

  // ---------- effects: gas flow dots, sparks, gas haze, fire ----------
  const FLOWP = new THREE.CatmullRomCurve3([V(TX, 9.4, TZ - 0.6), V(TX, 11.6, TZ - 0.3), V(TX, 12.9, TZ - 0.2), V(TX + 2.2, 12.75, TZ - 0.1), ...HOSE.getSpacedPoints(30).slice(1), V(STV.x - 6.4, STV.y - 0.15, STV.z + 0.4), V(STV.x - 3.1, STV.y + 0.3, STV.z + 0.2), V(STV.x + 3.1, STV.y + 0.3, STV.z + 0.2)]);
  const FLOW = 90, flow = new THREE.InstancedMesh(new THREE.SphereGeometry(0.11, 8, 6), hot(0x8fc8ff, 2.2), FLOW); flow.frustumCulled = false; L.add(flow);
  const SPARKS = 50, sparkSeed = []; for (let i = 0; i < SPARKS; i++) sparkSeed.push([rnd(), rnd(), rnd(), rnd()]);
  const sparks = new THREE.InstancedMesh(new THREE.SphereGeometry(0.025, 6, 4), hot(0xd8ecff, 3.4), SPARKS); sparks.frustumCulled = false; SWI.add(sparks);
  const BUB = 26, bubSeed = []; for (let i = 0; i < BUB; i++) bubSeed.push([rnd(), rnd(), rnd(), rnd()]);
  const bubbles = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 20, 14), phys({ color: 0xffffff, roughness: 0.05, transparent: true, opacity: 0.45, iridescence: 1, iridescenceIOR: 1.3, clearcoat: 1, depthWrite: false }), BUB); bubbles.frustumCulled = false; L.add(bubbles);
  const softTex = (() => { const c = document.createElement("canvas"); c.width = c.height = 64; const g = c.getContext("2d"); const rg = g.createRadialGradient(32, 32, 0, 32, 32, 32); rg.addColorStop(0, "rgba(255,255,255,1)"); rg.addColorStop(0.45, "rgba(255,255,255,0.45)"); rg.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = rg; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
  function particles(n, additive) {
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(n * 3), 3)); geo.setAttribute("aSize", new THREE.BufferAttribute(new Float32Array(n), 1)); geo.setAttribute("aCol", new THREE.BufferAttribute(new Float32Array(n * 4), 4));
    const mat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: additive ? THREE.AdditiveBlending : THREE.NormalBlending, uniforms: { map: { value: softTex }, uScale: { value: 1 } },
      vertexShader: `attribute float aSize; attribute vec4 aCol; uniform float uScale; varying vec4 vC; void main(){ vec4 mv = modelViewMatrix * vec4(position, 1.0); gl_Position = projectionMatrix * mv; gl_PointSize = aSize * uScale / -mv.z; vC = aCol; }`,
      fragmentShader: additive ? `uniform sampler2D map; varying vec4 vC; void main(){ float a = texture2D(map, gl_PointCoord).a * vC.a; gl_FragColor = vec4(vC.rgb * a, 1.0); }`
        : `uniform sampler2D map; varying vec4 vC; void main(){ float a = texture2D(map, gl_PointCoord).a * vC.a; gl_FragColor = vec4(vC.rgb, a); }` });
    const pts = new THREE.Points(geo, mat); pts.frustumCulled = false; L.add(pts); return pts;
  }
  const GAS = 700, gas = particles(GAS, false), STREAM = 70, stream = particles(STREAM, false), fire = particles(GAS, true);
  gas.renderOrder = 18; stream.renderOrder = 18; fire.renderOrder = 20;
  const hsh = (a, b) => { const x = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return x - Math.floor(x); };
  const FT = 46, ftongues = [];
  for (let i = 0; i < FT; i++) { const g = new THREE.Group(); const x = lerp(XW + 2, 21, hsh(i, 21)), z = lerp(WZ + 1.5, 18, hsh(i, 22)); g.position.set(x, x > 2.6 && z < 4.2 ? 18.3 : 0, z); L.add(g);
    const sz = 0.7 + 0.6 * hsh(i, 23); g.add(new THREE.Mesh(drop(1.5 * sz, 9 * sz), addMat(0xff4a0a, 1.0, 0.45)), new THREE.Mesh(drop(0.8 * sz, 5.5 * sz), addMat(0xffb040, 1.4, 0.6))); g.userData = { i, d: 0 }; g.visible = false; ftongues.push(g); }
  const fireLight = new THREE.PointLight(0xff7a2a, 0, 160, 1.1); fireLight.position.set(-8, 14, 6); L.add(fireLight);

  // ---------- post ----------
  const rt = new THREE.WebGLRenderTarget(RW, RH, { type: THREE.HalfFloatType, stencilBuffer: true, samples: opts.msaa ?? (scale < 1 ? 0 : 4) });
  const composer = new EffectComposer(renderer, rt); composer.setPixelRatio(1); composer.setSize(RW, RH);
  composer.addPass(new RenderPass(scene, camera));
  if (opts.bloom ?? true) composer.addPass(new UnrealBloomPass(new THREE.Vector2(RW, RH), 0.3, 0.5, 1.6));
  composer.addPass(new OutputPass());
  Math.random = realRandom;

  // ---------- story curves (see beats.js) ----------
  const rw = (t) => ss(T.rewind[0], T.rewind[1], t);
  const cutTank = (t) => ss(T.cutTank[0], T.cutTank[1], t) * (1 - ss(T.uncutTank[0], T.uncutTank[1], t));
  const cutSpec = (t) => ss(T.cutSpec[0], T.cutSpec[1], t);
  const cutSw = (t) => ss(T.cutSwitch[0], T.cutSwitch[1], t) * (1 - ss(T.ignite - 0.1, T.ignite + 0.3, t));
  const roomK = (t) => (1 - ss(T.roomOut[0], T.roomOut[1], t)) + ss(T.roomIn[0], T.roomIn[1], t) * (1 - ss(T.roomOut2[0], T.roomOut2[1], t));
  const specK = (t) => ss(T.toSpec[0], T.toSpec[1], t) * (1 - ss(T.toLeak[0], T.toLeak[1], t));
  const fireK = (t) => ss(T.ignite, T.ignite + 0.25, t) * (1 - rw(t));
  const flash = (t) => (t < T.ignite ? 0 : Math.exp(-(t - T.ignite) * 3.2) * ss(T.ignite, T.ignite + 0.06, t)) * (1 - rw(t));
  const leaking = (t) => ss(T.leak, T.leak + 0.6, t) * (1 - ss(T.tipReg + 0.2, T.tipReg + 0.8, t));
  // gas haze: amount, footprint radius, layer height, how much it fills the room box (0 = a pool round the leak)
  function gasState(t) {
    const hook = 1 - ss(T.roomOut[0], T.roomOut[1], t);
    if (t < T.leak) return { a: hook, R: 60, H: 6.5, room: 1 };
    const out = 1 - ss(T.door + 0.4, T.door + 2.6, t), end = 1 - ss(T.roomOut2[0] - 0.6, T.roomOut2[0] + 0.4, t);
    const a = ss(T.leak, T.leak + 1.2, t) * out * end;
    const R = lerp(lerp(1.5, 13, ss(T.leak, T.spread[1], t)), 60, ss(T.rise[0], T.rise[1], t));
    let Hh = lerp(lerp(0.8, 2.6, ss(T.leak, T.spread[1], t)), 4.2, ss(T.meter[0], T.meter[1], t));
    Hh = lerp(Hh, 31, ss(T.rise[0], T.rise[1], t));
    Hh = lerp(Hh, 9, rw(t));
    return { a: a * lerp(1, 0.7, rw(t)), R, H: Hh, room: ss(T.rise[0], T.rise[1] - 0.8, t) };
  }

  // ---------- camera ----------
  const fr = (t, c, h, frac, yc, dir = [0.3, 0.16, 1]) => { const d = h / frac / (2 * Math.tan((15 * Math.PI) / 180)), v = V(...dir).normalize();
    return [t, [c[0] + v.x * d, c[1] + v.y * d, c[2] + v.z * d], c, 0.5 - yc]; };
  const ROOM = [1, 21, 0], WHOLE = [4.6, 11.6, -1.5], TANKC = [TX, 7.6, TZ], SPEC = [SPX, 1.6, 0], SWC = [SWP[0], SWP[1] - 0.3, SWP[2] + 0.7], LEAKC = [2, 6, -1], REGC = [TX + 0.6, 13.2, TZ];
  const KEYS = [
    fr(0, ROOM, 66, 1.0, 0.4, [-0.06, 0.24, 1]), fr(3.4, [-5, 22, -4], 30, 0.9, 0.42, [-0.05, 0.12, 1]),
    fr(5.6, SWC, 10, 0.55, 0.38, [-0.2, 0.04, 1]), fr(T.roomOut[0], SWC, 11, 0.55, 0.38, [-0.2, 0.04, 1]),
    fr(T.toWhole[1], WHOLE, 24, 0.55, 0.38), fr(T.cutTank[0], WHOLE, 24, 0.56, 0.38),
    fr(T.cutTank[1] + 0.4, TANKC, 20, 0.55, 0.38, [0.25, 0.14, 1]), fr(T.flow[0], TANKC, 20, 0.56, 0.38, [0.22, 0.14, 1]),
    fr(T.flow[0] + 1.4, WHOLE, 24, 0.56, 0.38), fr(T.toSpec[0], [2.4, 15.6, -1.5], 12, 0.6, 0.46),
    fr(T.toSpec[1], SPEC, 9, 0.72, 0.34, [0.32, 0.28, 1]), fr(T.toLeak[0], SPEC, 9, 0.72, 0.34, [0.28, 0.26, 1]),
    fr(T.toLeak[1], LEAKC, 17, 0.62, 0.36, [0.45, 0.32, 1]), fr(T.spread[0], LEAKC, 17, 0.62, 0.36, [0.42, 0.4, 1]),
    fr(T.spread[1], [3, 4, 0], 30, 0.8, 0.38, [0.42, 0.62, 1]), fr(T.roomIn[0], [3, 4, 0], 30, 0.8, 0.38, [0.42, 0.62, 1]),
    fr(T.roomIn[1] + 0.4, ROOM, 66, 1.0, 0.4, [-0.06, 0.24, 1]), fr(T.toSwitch[0], ROOM, 66, 1.0, 0.4, [-0.02, 0.24, 1]),
    fr(T.toSwitch[1], SWC, 10, 0.55, 0.38, [0.32, 0.04, 1]), fr(T.cutSwitch[0], SWC, 10, 0.55, 0.38, [0.36, 0.04, 1]),
    fr(T.cutSwitch[1] + 0.2, [SWP[0], SWP[1] - 0.1, SWP[2] + 0.7], 4.6, 0.62, 0.36, [1.0, 0.12, 0.55]), fr(T.ignite - 0.05, [SWP[0], SWP[1] - 0.1, SWP[2] + 0.7], 4.4, 0.62, 0.36, [1.0, 0.12, 0.6]),
    fr(T.ignite + 0.7, ROOM, 66, 1.0, 0.4, [-0.06, 0.24, 1]), fr(T.rewind[1], ROOM, 66, 1.0, 0.4, [-0.02, 0.24, 1]),
    fr(T.tipSwitch, SWC, 11, 0.55, 0.38, [0.32, 0.04, 1]), fr(T.tipReg - 0.9, SWC, 11, 0.55, 0.38, [0.32, 0.04, 1]),
    fr(T.tipReg - 0.1, REGC, 8, 0.5, 0.38, [-0.7, 0.8, 1]), fr(T.door - 0.9, REGC, 8, 0.5, 0.38, [-0.7, 0.8, 1]),
    fr(T.door, [-10, 18, 8], 46, 0.9, 0.42, [1, 0.2, 0.5]), fr(T.soap[0] - 0.6, [-10, 18, 8], 46, 0.9, 0.42, [1, 0.2, 0.55]),
    fr(T.soap[0] + 0.3, LP, 5.5, 0.5, 0.38, [-0.15, 0.25, 1]), fr(T.newHose - 0.4, LP, 5.5, 0.5, 0.38, [-0.2, 0.25, 1]),
    fr(T.newHose + 0.4, [2.2, 15.6, -1.5], 15, 0.6, 0.38, [-0.35, 0.2, 1]), fr(T.toEnd[0], [2.2, 15.6, -1.5], 15, 0.6, 0.38, [-0.3, 0.2, 1]),
    fr(T.toEnd[1], WHOLE, 24, 0.5, 0.42), fr(DURATION, WHOLE, 24, 0.52, 0.42, [0.4, 0.16, 1]),
  ];
  let camO = 0.2; const camP = V(0, 0, 0), camL = V(0, 0, 0), a3 = V(0, 0, 0), b3 = V(0, 0, 0);
  function cam(t) {
    let i = 0; while (i < KEYS.length - 2 && t >= KEYS[i + 1][0]) i++;
    const k0 = KEYS[i], k1 = KEYS[i + 1], u = ss(k0[0], k1[0], t);
    camP.lerpVectors(a3.fromArray(k0[1]), b3.fromArray(k1[1]), u); camL.lerpVectors(a3.fromArray(k0[2]), b3.fromArray(k1[2]), u); camO = lerp(k0[3], k1[3], u);
    const d = camP.distanceTo(camL); camP.x += Math.sin(t * 0.33) * 0.03 * d; camP.y += Math.sin(t * 0.27 + 1) * 0.012 * d;
    const f = flash(t); camP.x += Math.sin(t * 61) * 0.012 * d * f; camP.y += Math.sin(t * 47 + 1) * 0.012 * d * f;
  }

  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), zhat = V(0, 0, 1), tmp = V(0, 0, 0), vel = V(0, 0, 0), xAxis = V(1, 0, 0), s3 = V(1, 1, 1), wq = new THREE.Quaternion(), wp = V(0, 0, 0);
  const put = (mesh, i, p, s) => { m4.compose(p, q.identity(), s3.setScalar(Math.max(1e-4, s))); mesh.setMatrixAt(i, m4); };
  function setPlane(plane, c) {
    const root = plane.userData.root; plane.userData.c = c ?? 99;
    root.getWorldQuaternion(wq); root.getWorldPosition(wp); zhat.set(0, 0, 1).applyQuaternion(wq);
    plane.normal.copy(zhat).negate(); plane.constant = (c ?? 99) + zhat.dot(wp); plane.userData.capRoot.position.z = c ?? 99;
  }
  // hand poses: [where the palm sits (L coords), rotation, curl]
  const SWF = V(SWP[0] + 0.12, SWP[1] - 2.1, SWP[2] + 1.95); // palm under the switch, fingertips on the rocker
  function placeHand(t) {
    hand.visible = false;
    const show = (p, rot, curl, away, awayDir) => { hand.visible = away < 2.8; hand.position.copy(p).addScaledVector(awayDir, away); hand.rotation.set(...rot); poseHand(curl); };
    const up = V(0.6, -1.4, 4.5);
    // hook: reach for the switch and stop just short; later the real press (held through the cut)
    if (t > T.reach[0] - 0.2 && t < T.roomOut[0] + 0.2) return show(SWF, [0.25, 0, Math.PI / 2], 0.18, 1.6 - 1.2 * ss(T.reach[0], T.reach[1], t) + 3 * ss(T.roomOut[0] - 0.6, T.roomOut[0] + 0.2, t), up);
    if (t > T.press - 1.6 && t < T.cutSwitch[0] + 0.4) return show(SWF, [0.25, 0, Math.PI / 2], 0.18, 1.2 * (1 - ss(T.press - 1.4, T.press, t)) + 4 * ss(T.cutSwitch[0] - 0.5, T.cutSwitch[0] + 0.3, t), up);
    if (t > T.rewind[1] && t < T.tipSwitch + 1.2) return show(SWF, [0.25, 0, Math.PI / 2], 0.18, 0.4 + 4 * ss(T.tipSwitch, T.tipSwitch + 1.0, t), up);
    if (t > T.tipReg - 1.2 && t < T.tipReg + 1.4) { const k = ss(T.tipReg - 0.3, T.tipReg + 0.5, t);
      return show(V(TX + 0.2, 15.3, TZ + 0.2), [-Math.PI / 2, -0.4 - 1.2 * k, 0], 0.75, 3 * (1 - ss(T.tipReg - 1.2, T.tipReg - 0.4, t)) + 3 * ss(T.tipReg + 0.6, T.tipReg + 1.4, t), V(0.6, 1, 0.6)); }
  }

  function render(t) {
    const ct = cutTank(t), cs = cutSpec(t), csw = cutSw(t), rk = roomK(t), rwk = rw(t);
    L.rotation.y = lerp(-0.32 + 0.12 * Math.sin(t * 0.35), -0.3 + 0.04 * Math.sin(t * 0.4), ct) * (1 - clamp(rk * 1.5));
    S.rotation.y = -0.36 + 0.06 * Math.sin(t * 0.5); S.position.y = 1.6 + 0.08 * Math.sin(t * 0.8);
    S.visible = t > T.toSpec[0] - 0.3 && t < T.toLeak[1] + 0.3;
    L.updateMatrixWorld(true); S.updateMatrixWorld(true);
    setPlane(planeTank, ct > 0.01 ? lerp(3.4, -0.05, ct) : null);
    setPlane(planeSpec, cs > 0.01 ? lerp(2.8, 1.2, cs) : null);
    setPlane(planeSw, csw > 0.01 ? lerp(1.4, 0.0, csw) : null);
    for (const [sb, sf, cap, plane] of stencilMeshes) sb.visible = sf.visible = cap.visible = plane.userData.c < 50;
    const sw = (a, b) => win(a - 0.3, b + 0.35, t, 0.25);
    showSheet(sheetTank, Math.max(sw(...T.cutTank), sw(...T.uncutTank)), planeTank.userData.c < 50 ? planeTank.userData.c : 3.4);
    showSheet(sheetSpec, sw(...T.cutSpec), planeSpec.userData.c < 50 ? planeSpec.userData.c : 2.8);
    showSheet(sheetSw, sw(...T.cutSwitch), planeSw.userData.c < 50 ? planeSw.userData.c : 1.4);
    // kitchen grows out of the floor
    room.visible = rk > 0.001;
    for (const pv of pieces) { const k = ss(pv.userData.delay, pv.userData.delay + 0.45, rk); if (pv.userData.axis === "xz") pv.scale.set(Math.max(1e-3, k), 1, Math.max(1e-3, k)); else pv.scale.set(1, Math.max(1e-3, k), 1); pv.visible = k > 0.002; }
    const swk = ss(0.45, 0.7, rk); SWR.visible = swk > 0.01; SWR.scale.setScalar(Math.max(1e-3, swk));
    moon.intensity = 0.45 * rk; hoodLight.intensity = 110 * rk; key.intensity = 1.9 * (1 - 0.75 * rk); fill.intensity = 0.7 * (1 - 0.5 * rk); scene.environmentIntensity = 0.6 * (1 - 0.72 * rk);
    hinge.rotation.y = -1.25 * ss(T.door - 0.3, T.door + 0.9, t) * (1 - ss(T.roomOut2[0] - 0.8, T.roomOut2[0], t));
    // regulator knob: turned off in the tip
    knob.rotation.y = -1.2 * ss(T.tipReg - 0.3, T.tipReg + 0.5, t) * (1 - ss(T.roomOut2[0], T.roomOut2[1], t));
    // switch: rocker and contact (off → touch → on at the spark)
    const on = ss(T.arc - 0.25, T.arc, t) * (1 - ss(T.ignite + 0.3, T.ignite + 0.6, t)) + ss(T.rewind[0], T.rewind[1], t) * 0;
    rocker.rotation.x = lerp(0.16, -0.16, on); arm.rotation.x = lerp(-0.32, 0, on);
    placeHand(t);
    // spark across the contacts
    const ak = t >= T.arc - 0.05 ? Math.exp(-(t - T.arc + 0.05) * 5) : 0;
    arcLine.visible = ak > 0.02; arcLine.scale.setScalar(0.6 + 1.6 * ak * (0.8 + 0.2 * Math.sin(t * 90))); arcLight.intensity = 30 * ak;
    for (let i = 0; i < SPARKS; i++) {
      const [r0, r1, r2, r3] = sparkSeed[i], age = t - (T.arc + r0 * 0.15), life = 0.45;
      if (age < 0 || age > life) { put(sparks, i, tmp.set(0, -99, 0), 0); continue; }
      const ang = r1 * Math.PI * 2, v = 1.2 + r2 * 1.6;
      tmp.set(ARC.x + Math.cos(ang) * v * age * 0.5, ARC.y + Math.sin(ang) * v * age - 2 * age * age, ARC.z + (0.3 + r3) * v * age * 0.6);
      vel.set(Math.cos(ang), Math.sin(ang) - 3 * age, 0.5).normalize(); q.setFromUnitVectors(xAxis, vel);
      const k = 1 - age / life; m4.compose(tmp, q, s3.set(3 * k + 0.6, 0.9 * k + 0.3, 0.9 * k + 0.3)); sparks.setMatrixAt(i, m4);
    }
    sparks.instanceMatrix.needsUpdate = true;
    // hose: x-ray while the gas flows, a fresh shine for "tukar hos"
    const fl = win(T.flow[0], T.flow[1], t, 0.5), nh = ss(T.newHose - 0.2, T.newHose + 0.3, t) * (1 - ss(T.roomOut2[1], T.toEnd[1], t));
    hoseMat.opacity = 1 - 0.7 * fl; hoseMat.depthWrite = fl < 0.05; hoseMat.color.set(PAL.hoseOld).lerp(new THREE.Color(PAL.hoseNew), nh); hoseMat.emissiveIntensity = 0.5 * win(T.newHose - 0.2, T.newHose + 0.7, t, 0.3);
    for (let i = 0; i < FLOW; i++) { const u = (t * 0.16 + i / FLOW) % 1; put(flow, i, FLOWP.getPointAt(u), fl * (u < 0.06 ? u / 0.06 : 1)); }
    flow.instanceMatrix.needsUpdate = true;
    const bk = win(T.burner[0], T.burner[1], t, 0.4);
    for (const g of flames) { const k = bk * (0.85 + 0.15 * Math.sin(t * (21 + g.userData.k) + g.userData.k)); g.visible = k > 0.01; g.scale.set(k, k * (1 + 0.15 * Math.sin(t * 25 + g.userData.k * 2)), k); }
    flameLight.intensity = 40 * bk;
    // inside the tank: vapour drifting above the liquid
    vap.visible = ct > 0.05;
    for (let i = 0; i < VAP; i++) { const [a, b, c, d] = vapSeed[i]; const ang = a * Math.PI + Math.PI + t * 0.2 * (c - 0.5), r = 0.4 + 2.2 * Math.sqrt(b);
      tmp.set(Math.cos(ang) * r, 8.9 + ((c * 2.2 + t * (0.15 + 0.2 * d)) % 2.4), -Math.abs(Math.sin(ang) * r) - 0.15); put(vap, i, tmp, ct); }
    vap.instanceMatrix.needsUpdate = true;
    // old hose sample: cracks glow, then gas seeps out through them
    const ck = win(T.crack[0], T.crack[1] + 3, t, 0.5); crackMat.opacity = ck; oldSpec.userData.capMat.emissiveIntensity = 0.0;
    const sk = ss(T.seep[0], T.seep[0] + 0.6, t) * (1 - ss(T.toLeak[0], T.toLeak[1], t));
    for (let i = 0; i < SEEP; i++) { const [ci, r1, r2, r3] = seepSeed[i], ca = CRACKS[ci][0], age = (t * 0.5 + r1) % 1;
      const rr = 0.9 + age * 2.4; tmp.set(1.75 + Math.cos(ca + (r2 - 0.5) * 0.3) * rr, Math.sin(ca + (r2 - 0.5) * 0.3) * rr + age * 0.6, 1.15 + (r3 - 0.5) * 0.3 - age * 0.5); put(seep, i, tmp, sk * (1 - age) * 1.2); }
    seep.instanceMatrix.needsUpdate = true;
    // soap bubbles on the leaking clamp
    const bub = win(T.soap[0], T.soap[1] + 0.6, t, 0.4);
    for (let i = 0; i < BUB; i++) { const [a, b, c, d] = bubSeed[i], grow = clamp((t - T.soap[0] - 0.3 - a * 1.6) / 0.9);
      const ang = b * Math.PI * 2; tmp.set(LP[0] + 0.15 + (c - 0.5) * 0.6, LP[1] + Math.sin(ang) * 0.4, LP[2] + 0.4 + Math.abs(Math.cos(ang)) * 0.25); put(bubbles, i, tmp, bub * grow * (0.15 + 0.22 * d)); }
    bubbles.instanceMatrix.needsUpdate = true; bubbles.visible = bub > 0.01;
    // gas haze, the falling stream from the clamp, and the flash fire through it
    const G = gasState(t), fk = fireK(t), rf = 95 * ss(T.ignite, T.ignite + 1.0, t), fl2 = flash(t);
    const scaleU = RH * 0.5 * camera.projectionMatrix.elements[5];
    gas.material.uniforms.uScale.value = stream.material.uniforms.uScale.value = fire.material.uniforms.uScale.value = scaleU;
    { const gp = gas.geometry.attributes.position, gs = gas.geometry.attributes.aSize, gc = gas.geometry.attributes.aCol;
      const fp = fire.geometry.attributes.position, fs = fire.geometry.attributes.aSize, fc = fire.geometry.attributes.aCol;
      const cx = LP[0] + 0.6, cz = LP[2] + 1.0, inRoom = G.room;
      for (let i = 0; i < GAS; i++) {
        const u = hsh(i, 1), v = hsh(i, 2), w = hsh(i, 3), s = hsh(i, 4), ph = hsh(i, 5) * 6.28;
        const dx = cx + G.R * Math.sqrt(u) * Math.cos(v * 6.28), dz = cz + G.R * Math.sqrt(u) * Math.sin(v * 6.28) * 0.85;
        const rx = lerp(XW + 1, 22, u), rz = lerp(WZ + 1, 20, v);
        let x = lerp(dx, rx, inRoom), z = lerp(dz, rz, inRoom), y = 0.3 + G.H * Math.pow(w, 1.5);
        x += Math.sin(t * 0.3 + ph) * 1.2 * (0.3 + inRoom); z += Math.cos(t * 0.25 + ph) * 0.9 * (0.3 + inRoom);
        if (t > T.door) { const dk = ss(T.door, T.door + 2.4, t + s * 0.6); x = lerp(x, XW - 3, dk); z = lerp(z, (DZ0 + DZ1) / 2, dk * 0.8); }
        const size = lerp(lerp(1.6, 3.4, clamp(G.R / 13)), 9, inRoom) * (0.7 + 0.6 * s);
        const edge = 1 - ss(0.75, 1, Math.sqrt(u) * (1 - inRoom));
        gp.setXYZ(i, x, y, z); gs.setX(i, size);
        const dd = Math.hypot(x - SWP[0], y - SWP[1], z - SWP[2]), burnt = fk > 0 && dd < rf ? 1 : 0, bAge = burnt ? clamp((rf - dd) / 40) : 0;
        gc.setXYZW(i, PAL.gas[0], PAL.gas[1], PAL.gas[2], G.a * lerp(0.1, 0.045, inRoom) * (0.6 + 0.6 * (1 - w)) * edge * (1 - burnt));
        fp.setXYZ(i, x, y + bAge * 7 + bAge * bAge * 6, z); fs.setX(i, size * (0.22 + 0.3 * bAge));
        const fa = burnt ? fk * (1 - 0.7 * bAge) * 0.3 : 0;
        fc.setXYZW(i, 1, lerp(0.75, 0.25, bAge), lerp(0.35, 0.04, bAge), fa);
      }
      gp.needsUpdate = gs.needsUpdate = gc.needsUpdate = fp.needsUpdate = fs.needsUpdate = fc.needsUpdate = true;
      gas.visible = G.a > 0.01; fire.visible = fk > 0.01; }
    { const sp = stream.geometry.attributes.position, ssz = stream.geometry.attributes.aSize, sc = stream.geometry.attributes.aCol, lk = leaking(t);
      for (let i = 0; i < STREAM; i++) { const life = 1.6, ph = hsh(i, 9), age = (t / life + ph) % 1, r1 = hsh(i, Math.floor(t / life + ph));
        const y = LP[1] - age * (LP[1] - 0.3) - 0.2, spread = age * age * 2.2;
        sp.setXYZ(i, LP[0] + 0.5 + age * 1.2 + (r1 - 0.5) * spread, Math.max(0.4, y), LP[2] + 0.8 + age * 0.8 + (hsh(i, 11) - 0.5) * spread);
        ssz.setX(i, 0.6 + 2.4 * age); sc.setXYZW(i, PAL.gas[0], PAL.gas[1], PAL.gas[2], 0.22 * lk * Math.sin(Math.PI * age)); }
      sp.needsUpdate = ssz.needsUpdate = sc.needsUpdate = true; stream.visible = leaking(t) > 0.01; }
    for (const g of ftongues) { const i = g.userData.i, dd = Math.hypot(g.position.x - SWP[0], 12 - SWP[1], g.position.z - SWP[2]);
      const k = fk * clamp((rf - dd) / 12) * (0.8 + 0.25 * Math.sin(t * (17 + i % 7) + i)); g.visible = k > 0.01;
      g.scale.set(k * (1 + 0.1 * Math.sin(t * 23 + i)), k * (1 + 0.2 * Math.sin(t * 19 + i * 1.7)), k); g.rotation.z = 0.12 * Math.sin(t * 7 + i); }
    fireLight.intensity = 260 * fk * (0.75 + 0.25 * Math.sin(t * 17) * Math.sin(t * 9.3)) * (0.4 + 0.6 * ss(0, 0.6, rf / 95));
    renderer.toneMappingExposure = 0.92 + 0.45 * fl2;
    // floor dressing follows the subject
    const sx = SPX * specK(t);
    ring.position.x = TX + sx; ring.position.z = TZ; blob.position.set(TX + sx, FLOOR + 0.02, TZ); ring.visible = dots.visible = rk < 0.5;
    ring.rotation.z = t * 0.08; dots.rotation.z = -t * 0.2; ringLine.scale.setScalar(1 + 0.03 * Math.sin(t * 1.6));
    const pa3 = dustGeo.attributes.position; for (let i = 0; i < dustN; i++) { const d = dustSeed[i]; pa3.setXYZ(i, d[0] + sx + Math.sin(t * d[4] + d[3]) * 0.8, d[1] + ((t * d[4] * 0.4) % 2), d[2] + Math.cos(t * d[4] * 0.7 + d[3]) * 0.6); } pa3.needsUpdate = true;
    cam(t); camera.position.copy(camP); camera.lookAt(camL);
    camera.setViewOffset(W, H, 0, H * camO, W, H); camera.updateProjectionMatrix();
    composer.render();
  }

  // label anchors: [group that carries it, local point]
  const ANCH = {
    tank: [TK, V(2.9, 4.0, 0.8)], reg: [TK, V(-0.9, 13.2, 0.5)], hose: [L, HOSE.getPointAt(0.55)],
    liquid: [TK, V(-1.2, 5.0, -0.05)], vapour: [TK, V(-1.0, 9.8, -0.6)],
    baru: [S, V(-1.75, 1.35, 1.2)], lama: [S, V(1.75, 1.35, 1.2)], crack: [S, V(1.75 + Math.cos(5.6) * 0.95, Math.sin(5.6) * 0.95, 1.2)],
    leak: [L, V(...LP)],
    switch: [L, V(SWP[0] + 1, SWP[1] + 0.3, SWP[2] + 1.3)], arc: [SWI, ARC],
  };
  function project(name) { const [g, pt] = ANCH[name]; tmp.copy(pt); g.localToWorld(tmp); tmp.project(camera); return { x: (tmp.x * 0.5 + 0.5) * W, y: (-tmp.y * 0.5 + 0.5) * H }; }
  function debug(t) { render(t); return Object.fromEntries(Object.keys(ANCH).map((k) => [k, project(k)])); }
  return { render, project, debug, scene, composer };
}
