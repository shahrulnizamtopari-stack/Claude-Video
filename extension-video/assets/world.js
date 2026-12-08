// BAHAYA DALAM RUMAH #1: extension wire. Dark studio teardown look (see the bongkar-style skill).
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
  shell: 0xe8e6e1, shellCut: 0xc9c5bd, plate: 0xf3f1ec, slot: 0x15161a, switchRed: 0xd8321e,
  brass: 0xe3b24a, brassCut: 0xf2d27c, copper: 0xd9824a, copperCut: 0xf0a070,
  sheath: 0xeeece7, sheathCut: 0xd6d2ca, brown: 0x7a4a2a, blue: 0x2f6fd0, earth: 0x6aa84f,
  plugBlack: 0x232428, hot: 0xff3a12,
};
const FLOOR = -5;
const SPX = 17; // world x of the cable samples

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
  const camera = new THREE.PerspectiveCamera(30, W / H, 0.1, 500);

  // ---------- backdrop: cool grey top, warm dark bottom, soft light behind the subject ----------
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
  const key = new THREE.DirectionalLight(0xffffff, 1.9); key.position.set(-7, 13, 12); scene.add(key); scene.add(key.target); key.target.position.set(0, 3, 0);
  key.castShadow = true; key.shadow.mapSize.set(scale < 1 ? 1024 : 2048, scale < 1 ? 1024 : 2048); key.shadow.bias = -0.0005; key.shadow.normalBias = 0.02; key.shadow.radius = 6;
  { const c = key.shadow.camera; c.left = -12; c.right = 12; c.top = 14; c.bottom = -10; c.near = 1; c.far = 60; }
  const fill = new THREE.DirectionalLight(0xbfd4ff, 0.7); fill.position.set(9, 4, 10); scene.add(fill);
  const rim = new THREE.DirectionalLight(0xffa25c, 1.4); rim.position.set(8, 5, -8); scene.add(rim);

  // ---------- floor: grid, shadow blob, orange ring ----------
  const grid = new THREE.Mesh(new THREE.PlaneGeometry(240, 240), new THREE.ShaderMaterial({
    transparent: true, depthWrite: false,
    vertexShader: `varying vec2 vP; void main(){ vP = position.xy; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
    fragmentShader: `varying vec2 vP;
      float line(vec2 p, float s){ vec2 g = abs(fract(p/s - 0.5) - 0.5) / fwidth(p/s); return 1.0 - min(min(g.x, g.y), 1.0); }
      void main(){ float a = line(vP, 2.4)*0.55 + line(vP, 12.0)*0.35; a *= 1.0 - smoothstep(10.0, 58.0, length(vP)); gl_FragColor = vec4(vec3(0.92,0.94,1.0), a*0.24); }`,
  }));
  grid.rotation.x = -Math.PI / 2; grid.rotation.z = 0.62; grid.position.y = FLOOR; scene.add(grid);
  const blob = new THREE.Mesh(new THREE.CircleGeometry(4.2, 48), new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, uniforms: { k: { value: 1 } },
    vertexShader: `varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
    fragmentShader: `uniform float k; varying vec2 vU; void main(){ float d = length(vU-0.5)*2.0; gl_FragColor = vec4(0.0,0.0,0.0,(1.0-smoothstep(0.0,1.0,d))*0.3*k); }`,
  }));
  blob.rotation.x = -Math.PI / 2; blob.position.set(1.6, FLOOR + 0.02, -1.0); blob.scale.set(1, 0.55, 1); scene.add(blob);
  const shadowFloor = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), new THREE.ShadowMaterial({ opacity: 0.5 })); shadowFloor.rotation.x = -Math.PI / 2; shadowFloor.position.y = FLOOR + 0.01; shadowFloor.receiveShadow = true; scene.add(shadowFloor);
  const hot = (c, m = 2.2) => new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(m), transparent: true, depthWrite: false, toneMapped: false, side: THREE.DoubleSide });
  const ring = new THREE.Group(); ring.position.y = FLOOR + 0.03; ring.rotation.x = -Math.PI / 2; scene.add(ring);
  const ringLine = new THREE.Mesh(new THREE.RingGeometry(5.0, 5.09, 128), hot(PAL.accent, 1.6)); ring.add(ringLine);
  const dots = new THREE.Group(); ring.add(dots);
  for (let i = 0; i < 96; i++) { const a = (i / 96) * Math.PI * 2; const d = new THREE.Mesh(new THREE.CircleGeometry(0.055, 8), ringLine.material); d.position.set(Math.cos(a) * 5.75, Math.sin(a) * 5.75, 0); dots.add(d); }

  // ---------- dust ----------
  const dustN = 70, dustSeed = []; const dustGeo = new THREE.BufferGeometry(); dustGeo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(dustN * 3), 3));
  for (let i = 0; i < dustN; i++) dustSeed.push([lerp(-12, 12, rnd()), lerp(-4, 14, rnd()), lerp(-10, 8, rnd()), rnd() * 6.28, 0.2 + rnd() * 0.3]);
  const dust = new THREE.Points(dustGeo, new THREE.PointsMaterial({ color: 0xffffff, size: 0.07, transparent: true, opacity: 0.35, depthWrite: false })); scene.add(dust);

  // ---------- cut planes ----------
  // A plane cuts its root group at local z = c: everything in front is removed and every solid on that plane gets a
  // real, lit cut face there (stencil caps), so hollow parts show their inside with depth.
  const L = new THREE.Group(); scene.add(L);                                   // extension, lead, plugs
  const S = new THREE.Group(); S.position.set(SPX, 0.2, 0); scene.add(S);      // the two cable samples
  const mkPlane = (root) => { const p = new THREE.Plane(V(0, 0, -1), 99); p.userData = { root, capRoot: new THREE.Group(), c: 99 }; root.add(p.userData.capRoot); return p; };
  const planeBar = mkPlane(L), planeLead = mkPlane(L), planeSpec = mkPlane(S);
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
    stencilMeshes.push([sb, sf, cap, plane]); order += 1;
    g.userData.mat = mat; g.userData.capMat = cap.material;
    return g;
  }
  // plain parts: clipped by a plane (or not), no cut face
  const deco = (parent, geo, mat, plane, pos) => { if (plane) mat.clippingPlanes = [plane]; const m = new THREE.Mesh(geo, mat); m.castShadow = m.receiveShadow = true; if (pos) m.position.copy(pos); parent.add(m); return m; };
  const flip = (geo) => { const g = geo.index ? geo.toNonIndexed() : geo; for (const k of ["position", "normal", "uv"]) { const a = g.attributes[k]; if (!a) continue; const n = a.itemSize, arr = a.array;
      for (let i = 0; i < arr.length; i += 3 * n) for (let j = 0; j < n; j++) { const x = arr[i + n + j]; arr[i + n + j] = arr[i + 2 * n + j]; arr[i + 2 * n + j] = x; }
      if (k === "normal") for (let i = 0; i < arr.length; i++) arr[i] = -arr[i]; } return g; };
  const ni = (g) => (g.index ? g.toNonIndexed() : g);
  const rb = (w, h, d, r = 0.05, s = 3) => new RoundedBoxGeometry(w, h, d, s, r);
  const hollowBox = (w, h, d, r, th) => mergeGeometries([ni(rb(w, h, d, r, 6)), flip(rb(w - 2 * th, h - 2 * th, d - 2 * th, Math.max(0.02, r - th), 6))]);
  const hollowTube = (curve, r0, r1, seg = 160) => mergeGeometries([ni(new THREE.TubeGeometry(curve, seg, r0, 16)), flip(new THREE.TubeGeometry(curve, seg, r1, 16))]);
  const box = (w, h, d) => new THREE.BoxGeometry(w, h, d);
  const curve = (pts, z = 0) => new THREE.CatmullRomCurve3(pts.map((p) => V(p[0], p[1], p[2] ?? z)), false, "centripetal");
  const offCurve = (c, d, z) => { const pts = []; for (let i = 0; i <= 80; i++) { const u = i / 80, p = c.getPointAt(u), tg = c.getTangentAt(u); pts.push(V(p.x - tg.y * d, p.y + tg.x * d, z)); } return new THREE.CatmullRomCurve3(pts); };
  const cyl = (r, h, s = 28) => new THREE.CylinderGeometry(r, r, h, s);

  // ---------- the extension (local frame: bar standing up, sockets facing +z, lead out of the bottom) ----------
  const SOCK = [1.3, 3.0, 4.7, 6.4];             // socket centre heights
  const FZ = 0.7, BZ = -0.32, LZ = -0.15;        // front face, strip depth, lead depth
  const BX = { L: 0.45, N: -0.45, E: 0 };        // strip x (seen from the front: live right, neutral left)
  const PX = 3.6, PY = 0.2;                      // main plug centre
  const P = {};
  const part = (name, parent = L) => { const g = new THREE.Group(); parent.add(g); P[name] = g; return g; };

  const bar = part("bar");
  const shellMat = phys({ color: PAL.shell, roughness: 0.38, clearcoat: 0.5, clearcoatRoughness: 0.3 });
  solid(bar, hollowBox(2.3, 8.2, 1.4, 0.3, 0.12), shellMat, { color: PAL.shellCut, roughness: 0.5 }, planeBar, V(0, 3.95, 0));
  const plateMat = phys({ color: PAL.plate, roughness: 0.3, clearcoat: 0.6 }), slotMat = phys({ color: PAL.slot, roughness: 0.6 });
  function face(parent, plane, x0 = 0, y0 = 0, z0 = 0) {
    for (const sy of SOCK) {
      deco(parent, rb(1.8, 1.55, 0.06, 0.12), plateMat.clone(), plane, V(x0, y0 + sy, z0 + FZ + 0.02));
      deco(parent, box(0.13, 0.36, 0.05), slotMat.clone(), plane, V(x0, y0 + sy + 0.35, z0 + FZ + 0.05));
      for (const x of [BX.L, BX.N]) deco(parent, box(0.34, 0.13, 0.05), slotMat.clone(), plane, V(x0 + x, y0 + sy - 0.25, z0 + FZ + 0.05));
    }
    deco(parent, rb(1.0, 0.5, 0.1, 0.05), slotMat.clone(), plane, V(x0, y0 + 7.45, z0 + FZ + 0.03));
    return deco(parent, rb(0.82, 0.38, 0.16, 0.06), phys({ color: PAL.switchRed, roughness: 0.3, clearcoat: 0.8, emissive: 0xff2a10, emissiveIntensity: 0.35 }), plane, V(x0, y0 + 7.45, z0 + FZ + 0.1));
  }
  face(bar, planeBar);
  // inside: three brass strips with a contact clip at every socket
  const brass = () => metal(PAL.brass, 0.25), brassCap = { color: PAL.brassCut, metalness: 1, roughness: 0.35 };
  const strips = {};
  for (const k of ["L", "N", "E"]) strips[k] = solid(bar, box(0.16, 6.3, 0.06), brass(), brassCap, planeBar, V(BX[k], 3.75, BZ));
  const clips = [];
  for (const sy of SOCK) {
    for (const k of ["L", "N"]) clips.push(solid(bar, box(0.36, 0.24, 0.6), brass(), brassCap, planeBar, V(BX[k], sy - 0.25, BZ + 0.3)));
    clips.push(solid(bar, box(0.26, 0.38, 0.6), brass(), brassCap, planeBar, V(0, sy + 0.35, BZ + 0.3)));
  }
  // the lead: sheath + three cores (brown live, green earth, blue neutral), into a 13A plug
  const lead = part("lead");
  const leadC = curve([[0, 0.45], [0, -0.2], [0.1, -1.6], [0.9, -2.9], [2.3, -3.25], [3.4, -2.5], [3.6, -1.4], [3.6, -0.35]], LZ);
  const sheathMat = phys({ color: PAL.sheath, roughness: 0.45, clearcoat: 0.3, emissive: PAL.hot, emissiveIntensity: 0 });
  const sheath = solid(lead, hollowTube(leadC, 0.21, 0.165), sheathMat, { color: PAL.sheathCut, emissive: PAL.hot, emissiveIntensity: 0 }, planeLead);
  const copperMats = [];
  const CORES = [["L", -0.085, PAL.brown], ["E", 0, PAL.earth], ["N", 0.085, PAL.blue]];
  const coreC = {};
  for (const [k, d, col] of CORES) {
    const c = offCurve(leadC, d, LZ); coreC[k] = c;
    solid(lead, hollowTube(c, 0.07, 0.046), phys({ color: col, roughness: 0.4 }), { color: new THREE.Color(col).multiplyScalar(1.25) }, planeLead);
    const cu = solid(lead, new THREE.TubeGeometry(c, 160, 0.046, 10), metal(PAL.copper, 0.3, { emissive: PAL.hot, emissiveIntensity: 0 }), { color: PAL.copperCut, metalness: 1, roughness: 0.35, emissive: PAL.hot, emissiveIntensity: 0 }, planeLead);
    copperMats.push(cu.userData.mat, cu.userData.capMat);
    // inside the bar: the core fans out to its strip
    const s = c.getPointAt(0), fan = curve([[s.x, s.y, LZ], [s.x, 0.5, LZ], [BX[k], 0.62, BZ]]);
    deco(bar, new THREE.TubeGeometry(fan, 16, 0.05, 8), phys({ color: col, roughness: 0.4 }), planeBar);
  }
  const plugMat = phys({ color: PAL.plugBlack, roughness: 0.35, clearcoat: 0.6, emissive: PAL.hot, emissiveIntensity: 0 });
  const mainPlug = solid(lead, hollowBox(1.25, 1.5, 0.8, 0.16, 0.1), plugMat, { color: 0x3a3c42, emissive: PAL.hot, emissiveIntensity: 0 }, planeLead, V(PX, PY, LZ));
  const fuse = solid(lead, cyl(0.13, 0.62).rotateZ(Math.PI / 2), phys({ color: 0xf1ede4, roughness: 0.5, emissive: PAL.hot, emissiveIntensity: 0 }), { color: 0xffffff, emissive: PAL.hot, emissiveIntensity: 0 }, planeLead, V(PX, PY + 0.32, LZ));
  for (const s of [-1, 1]) solid(lead, cyl(0.14, 0.09).rotateZ(Math.PI / 2), metal(0xc9cdd3, 0.3), { color: 0xaab0b8, metalness: 1 }, planeLead, V(PX + s * 0.33, PY + 0.32, LZ));
  solid(lead, box(0.16, 0.66, 0.32), brass(), brassCap, planeLead, V(PX, PY + 1.05, LZ - 0.2));                       // earth pin
  for (const s of [-1, 1]) solid(lead, box(0.3, 0.6, 0.14), brass(), brassCap, planeLead, V(PX + s * 0.42, PY + 1.05, LZ + 0.05)); // live, neutral

  // appliance plugs (whole, never cut): pins point -z into a socket
  function plugGroup(parent, color, cablePts, pos) {
    const g = new THREE.Group(); g.position.copy(pos); parent.add(g);
    deco(g, rb(1.25, 1.5, 0.8, 0.16, 4), phys({ color, roughness: 0.35, clearcoat: 0.6 }), null, V(0, -0.05, 0));
    deco(g, box(0.16, 0.32, 0.7), metal(PAL.brass, 0.25), null, V(0, 0.35, -0.7));
    for (const x of [BX.L, BX.N]) deco(g, box(0.3, 0.13, 0.6), metal(PAL.brass, 0.25), null, V(x, -0.25, -0.68));
    deco(g, new THREE.TubeGeometry(curve(cablePts), 60, 0.16, 10), phys({ color, roughness: 0.45 }), null);
    return g;
  }
  const kettle = plugGroup(L, 0xf0eee9, [[0, -0.7], [0, -1.4, 0.2], [-1.0, -2.6, 0.8], [-2.4, -5.5, 1.8], [-3.0, -9, 2.6]], V(0, SOCK[0], FZ + 0.45));
  const iron = plugGroup(L, PAL.plugBlack, [[0, -0.7], [0.1, -1.5, 0.3], [-1.2, -2.6, 1.2], [-2.6, -5.5, 2.4], [-3.4, -9, 3.4]], V(0, SOCK[1], FZ + 0.45));
  // second extension (daisy chain): a plain copy, its plug in socket 3, a microwave plug in its own socket 1
  const bar2 = new THREE.Group(); L.add(bar2); P.bar2 = bar2;
  const B2 = V(-5.6, 1.2, -0.6);
  deco(bar2, rb(2.3, 8.2, 1.4, 0.3, 4), shellMat.clone(), null, V(B2.x, B2.y + 3.95, B2.z));
  face(bar2, null, B2.x, B2.y, B2.z);
  const p2 = plugGroup(bar2, PAL.plugBlack, [[0, -0.7], [-0.2, -1.8, 0.2], [-1.8, -3.8, 0], [-4.2, -4.8, -1.0], [-5.6, -4.3, -1.75], [-5.6, -3.75, -1.75]], V(0, SOCK[2], FZ + 0.45));
  plugGroup(bar2, 0xf0eee9, [[0, -0.7], [0, -1.6, 0.2], [-0.6, -3.2, 1.0], [-1.6, -6.5, 2.4], [-2.2, -9, 3.2]], V(B2.x, B2.y + SOCK[0], B2.z + FZ + 0.45));

  // ---------- the two cable samples: same outside, different copper ----------
  const specCu = {};
  for (const [name, x, cuR] of [["ori", -1.25, 0.2], ["murah", 1.25, 0.1]]) {
    solid(S, cyl(0.95, 5, 48).rotateX(Math.PI / 2), phys({ color: PAL.sheath, roughness: 0.45, clearcoat: 0.3 }), { color: PAL.sheathCut }, planeSpec, V(x, 0, 0));
    const mats = [];
    for (const [i, col] of [[0, PAL.brown], [1, PAL.earth], [2, PAL.blue]]) {
      const a = Math.PI / 2 + (i * Math.PI * 2) / 3, cx = x + Math.cos(a) * 0.4, cy = Math.sin(a) * 0.4;
      solid(S, cyl(0.28, 5.02, 36).rotateX(Math.PI / 2), phys({ color: col, roughness: 0.4 }), { color: new THREE.Color(col).multiplyScalar(1.25) }, planeSpec, V(cx, cy, 0));
      const cu = solid(S, cyl(cuR, 5.04, 28).rotateX(Math.PI / 2), metal(PAL.copper, 0.3, { emissive: PAL.hot, emissiveIntensity: 0 }), { color: PAL.copperCut, metalness: 1, roughness: 0.3, emissive: PAL.hot, emissiveIntensity: 0 }, planeSpec, V(cx, cy, 0));
      mats.push(cu.userData.mat, cu.userData.capMat);
    }
    specCu[name] = mats;
  }

  // ---------- sweep sheets: the orange plane that "slices" ----------
  function sheet(root, w, h, x, y) {
    const g = new THREE.Group(); root.add(g);
    const fill = new THREE.Mesh(new THREE.PlaneGeometry(w, h), hot(PAL.accent, 1.0)); g.add(fill);
    const edge = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.PlaneGeometry(w, h)), new THREE.LineBasicMaterial({ color: new THREE.Color(PAL.accent).multiplyScalar(2.4), transparent: true, toneMapped: false })); g.add(edge);
    g.userData = { fill, edge, x, y }; return g;
  }
  const sheetBar = sheet(L, 2.9, 8.9, 0, 3.95), sheetLead = sheet(L, 4.9, 5.4, 1.85, -1.05), sheetSpec = sheet(S, 5.0, 2.5, 0, 0);
  function showSheet(s, k, c) { s.visible = k > 0.01; s.userData.fill.material.opacity = 0.18 * k; s.userData.edge.material.opacity = k; s.position.set(s.userData.x, s.userData.y, c + 0.012); }

  // ---------- effects: current dots, sparks, smoke, flame ----------
  const addMat = (c, m, o) => { const k = hot(c, m); k.blending = THREE.AdditiveBlending; k.opacity = o; return k; };
  // current: from the plug up each core, through the fan, up each strip
  const paths = ["L", "E", "N"].map((k) => { const pts = []; for (let i = 40; i >= 0; i--) pts.push(coreC[k].getPointAt(i / 40)); pts.push(V(BX[k], 0.62, BZ + 0.05)); for (let y = 1; y <= 6.9; y += 0.5) pts.push(V(BX[k], y, BZ + 0.05)); return new THREE.CatmullRomCurve3(pts); });
  const FLOW = 120, flow = new THREE.InstancedMesh(new THREE.SphereGeometry(0.06, 8, 6), hot(0xffb060, 2.4), FLOW); flow.frustumCulled = false; L.add(flow);
  const SPARKS = 60, sparkSeed = []; for (let i = 0; i < SPARKS; i++) sparkSeed.push([rnd(), rnd(), rnd(), rnd()]);
  const sparks = new THREE.InstancedMesh(new THREE.SphereGeometry(0.03, 6, 4), hot(0xffd98a, 3.4), SPARKS); sparks.frustumCulled = false; L.add(sparks);
  const SPARK_AT = V(BX.L + 0.7, SOCK[0] - 0.45, FZ + 0.2);
  const BURSTS = [[T.hookHeat[0] + 1.2, 0.25, 0.45], [T.spark, 0.5, 0.55], [T.flame[0], 0.9, 0.5]];
  const smokeTex = (() => { const c = document.createElement("canvas"); c.width = c.height = 64; const g = c.getContext("2d"); const rg = g.createRadialGradient(32, 32, 0, 32, 32, 32); rg.addColorStop(0, "rgba(255,255,255,0.9)"); rg.addColorStop(0.5, "rgba(255,255,255,0.35)"); rg.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = rg; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
  const SMOKE = 70, smokeSeed = []; for (let i = 0; i < SMOKE; i++) smokeSeed.push([rnd(), rnd(), rnd(), rnd()]);
  const smokeGeo = new THREE.BufferGeometry(); smokeGeo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(SMOKE * 3), 3));
  const smokeMat = new THREE.PointsMaterial({ map: smokeTex, color: 0x9a9690, size: 1.6, transparent: true, opacity: 0, depthWrite: false });
  const smoke = new THREE.Points(smokeGeo, smokeMat); smoke.frustumCulled = false; L.add(smoke);
  const flame = new THREE.Group(); L.add(flame); flame.position.set(BX.L + 0.75, SOCK[0] - 0.55, FZ + 0.25);
  const drop = (w, h) => new THREE.LatheGeometry([0, 0.04, 0.12, 0.22, 0.36, 0.5, 0.64, 0.78, 0.9, 1].map((u) => new THREE.Vector2(w * Math.sin(Math.PI * Math.pow(u, 0.62)) * (1 - 0.25 * u) + 0.001, u * h)), 24);
  flame.add(new THREE.Mesh(drop(0.34, 1.5), addMat(0xff6a14, 1.2, 0.55)), new THREE.Mesh(drop(0.2, 1.0), addMat(0xffd27a, 2.0, 0.9)));
  const flameLight = new THREE.PointLight(0xff8a3a, 0, 14, 1.5); flameLight.position.set(0, 0.6, 0.5); flame.add(flameLight);
  const heatLight = new THREE.PointLight(0xff4a1a, 0, 9, 1.6); heatLight.position.set(2.6, -2.2, 1.6); L.add(heatLight);

  // ---------- post ----------
  const rt = new THREE.WebGLRenderTarget(RW, RH, { type: THREE.HalfFloatType, stencilBuffer: true, samples: opts.msaa ?? (scale < 1 ? 0 : 4) });
  const composer = new EffectComposer(renderer, rt); composer.setPixelRatio(1); composer.setSize(RW, RH);
  composer.addPass(new RenderPass(scene, camera));
  if (opts.bloom ?? true) composer.addPass(new UnrealBloomPass(new THREE.Vector2(RW, RH), 0.3, 0.5, 1.6));
  composer.addPass(new OutputPass());
  Math.random = realRandom;

  // ---------- story curves (see beats.js) ----------
  const up = (a, d, t) => ss(a, a + d, t);
  const gone = (t) => 1 - ss(T.unplug[0], T.unplug[1], t);
  const cutBar = (t) => ss(T.cut[0], T.cut[1], t) * (1 - ss(T.uncut[0], T.uncut[1], t));
  const cutLead = (t) => Math.max(cutBar(t), ss(T.cutLead[0], T.cutLead[1], t) * (1 - ss(T.uncutLead[0], T.uncutLead[1], t)));
  const cutSpec = (t) => ss(T.cutSpec[0], T.cutSpec[1], t);
  const heat = (t) => clamp(0.6 * win(T.hookHeat[0], T.hookHeat[1], t, 0.6) + (0.12 * up(T.kettle, 0.6, t) + 0.3 * up(T.iron, 0.6, t)) * (1 - up(T.toSpec[0], 0.5, t))
    + up(T.toHeat[0], 1.4, t) * gone(t));
  const insK = (t) => ss(T.kettle - 0.45, T.kettle + 0.2, t) * gone(t), insI = (t) => ss(T.iron - 0.45, T.iron + 0.2, t) * gone(t);
  const daisyK = (t) => ss(T.daisy[0], T.daisy[1], t) * gone(t);
  const specK = (t) => ss(T.toSpec[0], T.toSpec[1], t) * (1 - ss(T.toHeat[0], T.toHeat[1], t));

  // ---------- camera: eased moves between keys, plus a slow drift so it never sits still ----------
  // [time, camera position, look-at, view offset (fraction of H the subject is lifted above centre)]
  // fr(t, centre, units of height to show, fraction of frame height they fill, screen y of the centre (0 top), view dir)
  const fr = (t, c, h, frac, yc, dir = [0.15, 0.12, 1]) => { const d = h / frac / (2 * Math.tan((15 * Math.PI) / 180)), v = V(...dir).normalize();
    return [t, [c[0] + v.x * d, c[1] + v.y * d, c[2] + v.z * d], c, 0.5 - yc]; };
  const WHOLE = [1.4, 2.4, 0], BAR = [0.3, 3.9, 0], SPEC = [SPX, 0.2, 0], HOT = [1.6, -0.1, 0.3];
  const KEYS = [
    fr(0, WHOLE, 11.8, 0.5, 0.34), fr(6.5, WHOLE, 11.8, 0.55, 0.34),
    fr(T.toBars[0], WHOLE, 11.8, 0.55, 0.34), fr(T.toBars[1], BAR, 8.6, 0.55, 0.35, [0.1, 0.1, 1]),
    fr(11.6, BAR, 8.6, 0.58, 0.36, [0.06, 0.1, 1]), fr(12.8, WHOLE, 11.8, 0.55, 0.33),
    fr(T.toFront[0], WHOLE, 11.8, 0.56, 0.33), fr(T.toFront[1], [0.5, 3.6, 0], 8.6, 0.38, 0.42, [0.1, 0.1, 1]),
    fr(T.toSpec[0], [0.5, 3.6, 0], 8.6, 0.4, 0.42, [0.1, 0.1, 1]), fr(T.toSpec[1], SPEC, 9.8, 1, 0.34, [0.35, 0.3, 1]),
    fr(T.toHeat[0], SPEC, 9.8, 0.95, 0.34, [0.3, 0.28, 1]), fr(T.toHeat[1], HOT, 8.2, 0.5, 0.34, [0.1, 0.12, 1]),
    fr(41.2, HOT, 8.2, 0.53, 0.34, [0.06, 0.12, 1]), fr(42.8, [-1.3, 2.6, 0], 12, 0.5, 0.35, [-0.05, 0.12, 1]),
    fr(T.toTips[0], [-1.3, 2.6, 0], 12, 0.5, 0.35, [-0.08, 0.12, 1]), fr(T.toTips[1], [0.4, 3.7, 0], 8.6, 0.33, 0.44),
    fr(T.toEnd[0], [0.4, 3.7, 0], 8.6, 0.34, 0.44), fr(T.toEnd[1], WHOLE, 11.8, 0.39, 0.41),
    fr(DURATION, WHOLE, 11.8, 0.41, 0.41, [0.2, 0.12, 1]),
  ];
  let camO = 0.2; const camP = V(0, 0, 0), camL = V(0, 0, 0), a3 = V(0, 0, 0), b3 = V(0, 0, 0);
  function cam(t) {
    let i = 0; while (i < KEYS.length - 2 && t >= KEYS[i + 1][0]) i++;
    const k0 = KEYS[i], k1 = KEYS[i + 1], u = ss(k0[0], k1[0], t);
    camP.lerpVectors(a3.fromArray(k0[1]), b3.fromArray(k1[1]), u); camL.lerpVectors(a3.fromArray(k0[2]), b3.fromArray(k1[2]), u); camO = lerp(k0[3], k1[3], u);
    const d = camP.distanceTo(camL); camP.x += Math.sin(t * 0.33) * 0.05 * d; camP.y += Math.sin(t * 0.27 + 1) * 0.02 * d;
  }

  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), zhat = V(0, 0, 1), tmp = V(0, 0, 0), vel = V(0, 0, 0), xAxis = V(1, 0, 0), s3 = V(1, 1, 1), wq = new THREE.Quaternion(), wp = V(0, 0, 0);
  const put = (mesh, i, p, s) => { m4.compose(p, q.identity(), s3.setScalar(Math.max(1e-4, s))); mesh.setMatrixAt(i, m4); };
  // c = null: the plane is off (nothing cut)
  function setPlane(plane, c) {
    const root = plane.userData.root; plane.userData.c = c ?? 99;
    root.getWorldQuaternion(wq); root.getWorldPosition(wp); zhat.set(0, 0, 1).applyQuaternion(wq);
    plane.normal.copy(zhat).negate(); plane.constant = (c ?? 99) + zhat.dot(wp); plane.userData.capRoot.position.z = c ?? 99;
  }
  const glow = (mats, k) => { for (const m of mats) m.emissiveIntensity = k; };

  function render(t) {
    const cb = cutBar(t), cl = cutLead(t), cs = cutSpec(t), h = heat(t);
    // pose: slow turn while whole; when cut it stays angled so the cut face keeps its depth
    L.rotation.y = lerp(-0.42 + 0.2 * Math.sin(t * 0.45), -0.36 + 0.05 * Math.sin(t * 0.4), Math.max(cb, cl));
    L.position.y = 0.1 * Math.sin(t * 0.9);
    S.rotation.y = -0.38 + 0.06 * Math.sin(t * 0.5); S.position.y = 0.2 + 0.08 * Math.sin(t * 0.8);
    L.updateMatrixWorld(true); S.updateMatrixWorld(true);
    setPlane(planeBar, cb > 0.01 ? lerp(1.0, 0.12, cb) : null);
    setPlane(planeLead, cl > 0.01 ? lerp(0.45, LZ, cl) : null);
    setPlane(planeSpec, cs > 0.01 ? lerp(2.8, 0.9, cs) : null);
    for (const [sb, sf, cap, plane] of stencilMeshes) sb.visible = sf.visible = cap.visible = plane.userData.c < 50;
    const sw = (a, b) => win(a - 0.3, b + 0.35, t, 0.25);
    showSheet(sheetBar, Math.max(sw(...T.cut), sw(...T.uncut)), planeBar.userData.c < 50 ? planeBar.userData.c : 1.0);
    showSheet(sheetLead, Math.max(sw(...T.cut), sw(...T.uncut), sw(...T.cutLead), sw(...T.uncutLead)), planeLead.userData.c < 50 ? planeLead.userData.c : 0.45);
    showSheet(sheetSpec, sw(...T.cutSpec), planeSpec.userData.c < 50 ? planeSpec.userData.c : 2.8);
    // plugs slide in from the camera side
    const ik = insK(t), ii = insI(t), dk = daisyK(t);
    kettle.visible = ik > 0.001; kettle.position.set(0.5 * (1 - ik), SOCK[0] - 0.4 * (1 - ik), FZ + 0.45 + 4 * (1 - ik));
    iron.visible = ii > 0.001; iron.position.set(-0.5 * (1 - ii), SOCK[1] - 0.4 * (1 - ii), FZ + 0.45 + 4 * (1 - ii));
    bar2.visible = dk > 0.001; bar2.position.set(-9 * (1 - dk), 0, 2 * (1 - dk));
    // heat: the lead, plug and copper glow; smoke rises
    const flick = 0.85 + 0.15 * Math.sin(t * 13) * Math.sin(t * 7.3);
    sheathMat.emissiveIntensity = sheath.userData.capMat.emissiveIntensity = 0.75 * h * h * flick;
    plugMat.emissiveIntensity = mainPlug.userData.capMat.emissiveIntensity = 0.5 * h * h * flick;
    fuse.userData.mat.emissiveIntensity = fuse.userData.capMat.emissiveIntensity = 1.2 * h * h * flick;
    glow(copperMats, 1.6 * h * flick);
    heatLight.intensity = 10 * h * h;
    const sh = up(T.specHeat[0], 1.6, t) * (1 - up(T.toHeat[1], 0.4, t));
    glow(specCu.murah, 2.2 * sh * (0.9 + 0.1 * Math.sin(t * 11))); glow(specCu.ori, 0.15 * sh);
    // current dots
    const fk = win(T.flow[0], T.flow[1], t, 0.4);
    for (let i = 0; i < FLOW; i++) { const u = (t * 0.22 + i / FLOW * 3) % 1; put(flow, i, paths[i % 3].getPointAt(u), fk); }
    flow.instanceMatrix.needsUpdate = true;
    // sparks out of the socket under the kettle plug
    for (let i = 0; i < SPARKS; i++) {
      let shown = false;
      for (const [t0, w, life] of BURSTS) {
        const [r0, r1, r2, r3] = sparkSeed[i], age = t - (t0 + r0 * w); if (age < 0 || age > life) continue;
        const ang = (r1 - 0.5) * 2.6, v = 2.2 + r2 * 2.8, vz = 1.5 + r3 * 2;
        tmp.set(SPARK_AT.x + Math.sin(ang) * v * age, SPARK_AT.y + Math.cos(ang) * v * age * 0.6 - 4 * age * age, SPARK_AT.z + vz * age);
        vel.set(Math.sin(ang) * v, Math.cos(ang) * v * 0.6 - 8 * age, vz).normalize(); q.setFromUnitVectors(xAxis, vel);
        const k = 1 - age / life; m4.compose(tmp, q, s3.set(3.2 * k + 0.6, 0.9 * k + 0.25, 0.9 * k + 0.25)); sparks.setMatrixAt(i, m4); shown = true; break;
      }
      if (!shown) put(sparks, i, tmp.set(0, -99, 0), 0);
    }
    sparks.instanceMatrix.needsUpdate = true;
    // smoke: off the hot lead and plug
    const sk = 0.5 * win(T.hookHeat[0] + 0.6, T.hookHeat[1] + 0.8, t, 0.6) + win(T.toHeat[0] + 0.6, T.unplug[0], t, 0.8);
    smokeMat.opacity = 0.32 * sk; smoke.visible = sk > 0.01;
    const pa = smokeGeo.attributes.position;
    for (let i = 0; i < SMOKE; i++) {
      const [r0, r1, r2, r3] = smokeSeed[i], age = (t * (0.25 + r1 * 0.15) + r0) % 1;
      const src = r3 < 0.35 ? tmp.set(PX + (r2 - 0.5) * 0.9, PY + 0.7, LZ) : leadC.getPointAt(0.45 + r2 * 0.5);
      pa.setXYZ(i, src.x + Math.sin(age * 5 + r0 * 9) * 0.4 * age, src.y + age * 3.2, src.z + (r2 - 0.5) * 0.3 + age * 0.6);
    }
    pa.needsUpdate = true; smokeMat.size = 1.6;
    const fl = win(T.flame[0], T.flame[1], t, 0.2); flame.visible = fl > 0.01;
    flame.scale.set(fl * (1 + 0.06 * Math.sin(t * 31)), fl * (1 + 0.1 * Math.sin(t * 23)), fl); flameLight.intensity = 14 * fl;
    // floor dressing follows the subject
    const sx = SPX * specK(t);
    ring.position.x = sx; blob.position.x = 1.6 + sx; blob.position.z = -1.0;
    ring.rotation.z = t * 0.08; dots.rotation.z = -t * 0.2; ringLine.scale.setScalar(1 + 0.03 * Math.sin(t * 1.6));
    const pa3 = dustGeo.attributes.position; for (let i = 0; i < dustN; i++) { const d = dustSeed[i]; pa3.setXYZ(i, d[0] + sx + Math.sin(t * d[4] + d[3]) * 0.8, d[1] + ((t * d[4] * 0.4) % 2), d[2] + Math.cos(t * d[4] * 0.7 + d[3]) * 0.6); } pa3.needsUpdate = true;
    // camera
    cam(t); camera.position.copy(camP); camera.lookAt(camL);
    camera.setViewOffset(W, H, 0, H * camO, W, H); camera.updateProjectionMatrix();
    composer.render();
  }

  // label anchors: [group that carries it, local point]
  const ANCH = {
    barL: [L, V(BX.L, 5.4, BZ + 0.05)], barN: [L, V(BX.N, 5.4, BZ + 0.05)], barE: [L, V(0, 6.85, BZ + 0.05)],
    plug: [L, V(PX + 0.62, PY + 0.2, LZ + 0.4)], kettle: [kettle, V(-0.62, 0, 0.3)], iron: [iron, V(-0.62, 0, 0.3)],
    ori: [S, V(-1.25, 0.95, 0.9)], murah: [S, V(1.25, 0.95, 0.9)], oriCu: [S, V(-1.25 - 0.35, -0.2, 0.9)], murahCu: [S, V(1.25 + 0.35, -0.2, 0.9)],
    fuse: [L, V(PX + 0.3, PY + 0.32, LZ)], hot: [L, leadC.getPointAt(0.62)], bar2: [bar2, V(B2.x, B2.y + 7.0, B2.z + 0.7)], lead: [L, leadC.getPointAt(0.35)],
  };
  function project(name) { const [g, pt] = ANCH[name]; tmp.copy(pt); g.localToWorld(tmp); tmp.project(camera); return { x: (tmp.x * 0.5 + 0.5) * W, y: (-tmp.y * 0.5 + 0.5) * H }; }
  function debug(t) { render(t); return Object.fromEntries(Object.keys(ANCH).map((k) => [k, project(k)])); }
  return { render, project, debug, scene, composer };
}
