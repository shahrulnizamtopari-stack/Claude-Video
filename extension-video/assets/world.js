// BAHAYA DALAM RUMAH #1: extension wire. Dark studio teardown look (see the bongkar-style skill), plus a night
// living-room set that builds up round the extension, a 3D hand, the three-deep chain, melting, fire and a rewind.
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
  const L = new THREE.Group(); scene.add(L);                                   // extension(s), lead, plugs, hand, room
  const S = new THREE.Group(); S.position.set(SPX, 0.2, 0); scene.add(S);      // the two cable samples
  const mkPlane = (root) => { const p = new THREE.Plane(V(0, 0, -1), 99); p.userData = { root, capRoot: new THREE.Group(), c: 99 }; root.add(p.userData.capRoot); return p; };
  const planeBar = mkPlane(L), planeLead = mkPlane(L), planeSpec = mkPlane(S);
  const capGeo = new THREE.PlaneGeometry(1, 1), stencilMeshes = [];
  let order = 1;
  const phys = (o) => new THREE.MeshPhysicalMaterial({ roughness: 0.4, metalness: 0, ...o });
  const metal = (c, r = 0.28, o = {}) => phys({ color: c, metalness: 1, roughness: r, ...o });

  // ---------- burn shader: char spreads from an origin, with a glowing ember edge ----------
  const NOISE = `float bh(vec3 p){ return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }
    float bn(vec3 p){ vec3 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f);
      return mix(mix(mix(bh(i), bh(i+vec3(1,0,0)), f.x), mix(bh(i+vec3(0,1,0)), bh(i+vec3(1,1,0)), f.x), f.y),
                 mix(mix(bh(i+vec3(0,0,1)), bh(i+vec3(1,0,1)), f.x), mix(bh(i+vec3(0,1,1)), bh(i+vec3(1,1,1)), f.x), f.y), f.z); }`;
  const mkBurn = (scaleN) => ({ uBurn: { value: 0 }, uOrigin: { value: V(0, 0, 0) }, uLInv: { value: new THREE.Matrix4() }, uN: { value: scaleN }, uT: { value: 0 } });
  const burnBar = mkBurn(1.6), burnCurtain = mkBurn(0.12);
  function burnify(mat, U) {
    mat.onBeforeCompile = (sh) => {
      Object.assign(sh.uniforms, U);
      sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vBP;\nuniform mat4 uLInv;")
        .replace("#include <project_vertex>", "#include <project_vertex>\nvBP = (uLInv * modelMatrix * vec4(transformed, 1.0)).xyz;");
      sh.fragmentShader = sh.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vBP;\nuniform float uBurn, uN, uT;\nuniform vec3 uOrigin;\n" + NOISE)
        .replace("#include <color_fragment>", `#include <color_fragment>
          float bnz = bn(vBP * uN * 1.7) * 0.65 + bn(vBP * uN * 5.0) * 0.35;
          float bd = length(vBP - uOrigin) / max(uBurn, 1e-3) + (bnz - 0.5) * 0.55;
          float charK = 1.0 - smoothstep(0.78, 1.0, bd);
          float edgeK = smoothstep(0.82, 0.98, bd) * (1.0 - smoothstep(0.98, 1.12, bd));
          if (uBurn < 1e-3) { charK = 0.0; edgeK = 0.0; }
          diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.045, 0.032, 0.026), charK);`)
        .replace("#include <roughnessmap_fragment>", "#include <roughnessmap_fragment>\nroughnessFactor = mix(roughnessFactor, 0.95, charK);")
        .replace("#include <emissivemap_fragment>", `#include <emissivemap_fragment>
          vec3 eq = vBP * uN * 4.0; eq = vec3(eq.x * 0.8 + eq.y * 0.6, eq.y * 0.8 - eq.x * 0.6, eq.z); float ember = pow(bn(eq + vec3(0.0, uT * 0.8, 0.0)) * 0.6 + bn(eq * 2.3 - vec3(uT * 0.5)) * 0.4, 4.0) * 1.6;
          totalEmissiveRadiance += vec3(1.0, 0.32, 0.06) * (edgeK * 3.2 + charK * ember * 1.4 * smoothstep(0.0, 0.6, 1.0 - bd));`);
    };
    mat.customProgramCacheKey = () => "burn" + U.uN.value;
    return mat;
  }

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
    g.userData.mat = mat; g.userData.capMat = cap.material; g.userData.mesh = m;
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
  const shellMat = burnify(phys({ color: PAL.shell, roughness: 0.38, clearcoat: 0.5, clearcoatRoughness: 0.3 }), burnBar);
  const shellGeo = hollowBox(2.3, 8.2, 1.4, 0.3, 0.12), shellRest = shellGeo.attributes.position.array.slice();
  solid(bar, shellGeo, shellMat, { color: PAL.shellCut, roughness: 0.5 }, planeBar, V(0, 3.95, 0));
  const plateMat = burnify(phys({ color: PAL.plate, roughness: 0.3, clearcoat: 0.6 }), burnBar), slotMat = phys({ color: PAL.slot, roughness: 0.6 });
  const plainPlate = phys({ color: PAL.plate, roughness: 0.3, clearcoat: 0.6 });
  const melters = [];   // face parts of socket 1 that sag with the melt
  function face(parent, plane, x0 = 0, y0 = 0, z0 = 0, burn = false) {
    for (const sy of SOCK) {
      const ms = [deco(parent, rb(1.8, 1.55, 0.06, 0.12), burn ? plateMat : plainPlate, plane, V(x0, y0 + sy, z0 + FZ + 0.02)),
        deco(parent, box(0.13, 0.36, 0.05), slotMat, plane, V(x0, y0 + sy + 0.35, z0 + FZ + 0.05))];
      for (const x of [BX.L, BX.N]) ms.push(deco(parent, box(0.34, 0.13, 0.05), slotMat, plane, V(x0 + x, y0 + sy - 0.25, z0 + FZ + 0.05)));
      if (burn && sy === SOCK[0]) for (const m of ms) { m.userData.rest = m.position.clone(); melters.push(m); }
    }
    deco(parent, rb(1.0, 0.5, 0.1, 0.05), slotMat, plane, V(x0, y0 + 7.45, z0 + FZ + 0.03));
    return deco(parent, rb(0.82, 0.38, 0.16, 0.06), phys({ color: PAL.switchRed, roughness: 0.3, clearcoat: 0.8, emissive: 0xff2a10, emissiveIntensity: 0.35 }), plane, V(x0, y0 + 7.45, z0 + FZ + 0.1));
  }
  face(bar, planeBar, 0, 0, 0, true);
  // ST-SIRIM style sticker on the right side (generic, for "look for the label")
  { const c = document.createElement("canvas"); c.width = 256; c.height = 160; const g = c.getContext("2d");
    const lg = g.createLinearGradient(0, 0, 256, 160); lg.addColorStop(0, "#d9dde4"); lg.addColorStop(0.5, "#f7f9fb"); lg.addColorStop(1, "#b8c0cc");
    g.fillStyle = lg; g.fillRect(0, 0, 256, 160); g.strokeStyle = "#2a4a8a"; g.lineWidth = 6; g.strokeRect(6, 6, 244, 148);
    g.fillStyle = "#1f3f86"; g.font = "bold 52px sans-serif"; g.textAlign = "center"; g.fillText("ST-SIRIM", 128, 78);
    g.font = "bold 26px monospace"; g.fillStyle = "#33415c"; g.fillText("No. XXXXXXX", 128, 124);
    const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
    const st = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 0.62), phys({ map: tex, roughness: 0.25, metalness: 0.3, clearcoat: 1 })); st.rotation.y = Math.PI / 2; st.position.set(1.152, 5.2, 0); bar.add(st); }
  // inside: three brass strips with a contact clip at every socket
  const brass = () => metal(PAL.brass, 0.25), brassCap = { color: PAL.brassCut, metalness: 1, roughness: 0.35 };
  for (const k of ["L", "N", "E"]) solid(bar, box(0.16, 6.3, 0.06), brass(), brassCap, planeBar, V(BX[k], 3.75, BZ));
  for (const sy of SOCK) {
    for (const k of ["L", "N"]) solid(bar, box(0.36, 0.24, 0.6), brass(), brassCap, planeBar, V(BX[k], sy - 0.25, BZ + 0.3));
    solid(bar, box(0.26, 0.38, 0.6), brass(), brassCap, planeBar, V(0, sy + 0.35, BZ + 0.3));
  }
  // the lead: sheath + three cores (brown live, green earth, blue neutral), into a 13A plug
  const lead = part("lead");
  const leadC = curve([[0, 0.45], [0, -0.2], [0.1, -1.6], [0.9, -2.9], [2.3, -3.25], [3.4, -2.5], [3.6, -1.4], [3.6, -0.35]], LZ);
  const sheathMat = burnify(phys({ color: PAL.sheath, roughness: 0.45, clearcoat: 0.3, emissive: PAL.hot, emissiveIntensity: 0 }), burnBar);
  const sheath = solid(lead, hollowTube(leadC, 0.21, 0.165), sheathMat, { color: PAL.sheathCut, emissive: PAL.hot, emissiveIntensity: 0 }, planeLead);
  const copperMats = [];
  const CORES = [["L", -0.085, PAL.brown], ["E", 0, PAL.earth], ["N", 0.085, PAL.blue]];
  const coreC = {};
  for (const [k, d, col] of CORES) {
    const c = offCurve(leadC, d, LZ); coreC[k] = c;
    solid(lead, hollowTube(c, 0.07, 0.046), phys({ color: col, roughness: 0.4 }), { color: new THREE.Color(col).multiplyScalar(1.25) }, planeLead);
    const cu = solid(lead, new THREE.TubeGeometry(c, 160, 0.046, 10), metal(PAL.copper, 0.3, { emissive: PAL.hot, emissiveIntensity: 0 }), { color: PAL.copperCut, metalness: 1, roughness: 0.35, emissive: PAL.hot, emissiveIntensity: 0 }, planeLead);
    copperMats.push(cu.userData.mat, cu.userData.capMat);
    const s = c.getPointAt(0), fan = curve([[s.x, s.y, LZ], [s.x, 0.5, LZ], [BX[k], 0.62, BZ]]);
    deco(bar, new THREE.TubeGeometry(fan, 16, 0.05, 8), phys({ color: col, roughness: 0.4 }), planeBar);
  }
  const plugMat = phys({ color: PAL.plugBlack, roughness: 0.35, clearcoat: 0.6, emissive: PAL.hot, emissiveIntensity: 0 });
  const mainPlug = solid(lead, hollowBox(1.25, 1.5, 0.8, 0.16, 0.1), plugMat, { color: 0x3a3c42, emissive: PAL.hot, emissiveIntensity: 0 }, planeLead, V(PX, PY, LZ));
  const fuse = solid(lead, cyl(0.13, 0.62).rotateZ(Math.PI / 2), phys({ color: 0xf1ede4, roughness: 0.5, emissive: PAL.hot, emissiveIntensity: 0 }), { color: 0xffffff, emissive: PAL.hot, emissiveIntensity: 0 }, planeLead, V(PX, PY + 0.32, LZ));
  for (const s of [-1, 1]) solid(lead, cyl(0.14, 0.09).rotateZ(Math.PI / 2), metal(0xc9cdd3, 0.3), { color: 0xaab0b8, metalness: 1 }, planeLead, V(PX + s * 0.33, PY + 0.32, LZ));
  solid(lead, box(0.16, 0.66, 0.32), brass(), brassCap, planeLead, V(PX, PY + 1.05, LZ - 0.2));
  for (const s of [-1, 1]) solid(lead, box(0.3, 0.6, 0.14), brass(), brassCap, planeLead, V(PX + s * 0.42, PY + 1.05, LZ + 0.05));

  // appliance / chain plugs (whole, never cut): pins point -z into a socket. Built where they sit when plugged in.
  const plugBody = rb(1.25, 1.5, 0.8, 0.16, 4);
  function plugGroup(parent, color, cablePts, pos) {
    const g = new THREE.Group(); g.position.copy(pos); g.userData.rest = pos.clone(); parent.add(g);
    deco(g, plugBody, phys({ color, roughness: 0.35, clearcoat: 0.6 }), null, V(0, -0.05, 0));
    deco(g, box(0.16, 0.32, 0.7), metal(PAL.brass, 0.25), null, V(0, 0.35, -0.7));
    for (const x of [BX.L, BX.N]) deco(g, box(0.3, 0.13, 0.6), metal(PAL.brass, 0.25), null, V(x, -0.25, -0.68));
    deco(g, new THREE.TubeGeometry(curve(cablePts), 60, 0.16, 10), phys({ color, roughness: 0.45 }), null);
    return g;
  }
  const WHITE = 0xf0eee9;
  const kettle = plugGroup(L, WHITE, [[0, -0.7], [0, -1.4, 0.2], [-1.0, -2.6, 0.8], [-2.4, -5.5, 1.8], [-3.0, -9, 2.6]], V(0, SOCK[0], FZ + 0.45));
  const iron = plugGroup(L, PAL.plugBlack, [[0, -0.7], [0.1, -1.5, 0.3], [-1.2, -2.6, 1.2], [-2.6, -5.5, 2.4], [-3.4, -9, 3.4]], V(0, SOCK[1], FZ + 0.45));
  // extension 2 (its plug in socket 3) and extension 3 (its plug in extension 2's socket 3), plus their loads
  const B2 = V(-5.6, 1.2, -0.6), B3 = V(-5.8, -0.8, -0.9); // B3 is relative to extension 2's group
  function plainBar(parent, at) { deco(parent, rb(2.3, 8.2, 1.4, 0.3, 4), phys({ color: PAL.shell, roughness: 0.38, clearcoat: 0.5, clearcoatRoughness: 0.3 }), null, V(at.x, at.y + 3.95, at.z)); face(parent, null, at.x, at.y, at.z); }
  const bar2 = new THREE.Group(); L.add(bar2); plainBar(bar2, B2);
  const p2 = plugGroup(bar2, PAL.plugBlack, [[0, -0.7], [-0.2, -1.8, 0.2], [-1.8, -3.8, 0], [-4.2, -4.8, -1.0], [-5.6, -4.3, -1.75], [-5.6, -3.75, -1.75]], V(0, SOCK[2], FZ + 0.45));
  const bar3 = new THREE.Group(); bar2.add(bar3); const B3a = B3.clone().add(B2); plainBar(bar3, B3a);
  const p3o = V(B2.x, B2.y + SOCK[2], B2.z + FZ + 0.45), d3 = B3a.clone().sub(p3o);
  const p3 = plugGroup(bar3, WHITE, [[0, -0.7], [-0.2, -1.8, 0.2], [d3.x * 0.4, d3.y - 1.6, d3.z * 0.5], [d3.x, d3.y - 0.6, d3.z], [d3.x, d3.y - 0.25, d3.z]], p3o);
  const loads = [
    plugGroup(bar2, WHITE, [[0, -0.7], [0, -1.6, 0.2], [-0.6, -3.2, 1.0], [-1.6, -6.5, 2.4], [-2.2, -9, 3.2]], V(B2.x, B2.y + SOCK[0], B2.z + FZ + 0.45)),
    plugGroup(bar3, PAL.plugBlack, [[0, -0.7], [0, -1.6, 0.2], [-0.6, -3.2, 1.0], [-1.6, -6.5, 2.4], [-2.2, -9, 3.2]], V(B3a.x, B3a.y + SOCK[0], B3a.z + FZ + 0.45)),
    plugGroup(bar3, WHITE, [[0, -0.7], [0.1, -1.5, 0.3], [-1.2, -2.6, 1.2], [-2.6, -5.5, 2.4], [-3.4, -9, 3.4]], V(B3a.x, B3a.y + SOCK[1], B3a.z + FZ + 0.45)),
  ];

  // ---------- the hand: palm on the plug's back, fingers wrap its left side, thumb under it ----------
  const skin = phys({ color: 0xc58b66, roughness: 0.55, sheen: 0.7, sheenColor: 0xffc4a0, sheenRoughness: 0.5, clearcoat: 0.08 });
  const nailMat = phys({ color: 0xe9c3b0, roughness: 0.25, clearcoat: 0.6 });
  const hand = new THREE.Group(); hand.scale.x = -1; L.add(hand);
  const palm = new THREE.Group(); hand.add(palm);
  deco(palm, rb(2.1, 2.05, 0.62, 0.28, 4), skin, null, V(0, 0, 0));
  const capsX = (r, len) => { const g = new THREE.CapsuleGeometry(r, len, 6, 14); g.rotateZ(Math.PI / 2); g.translate(-len / 2 - r * 0.6, 0, 0); return g; }; // along -x from the joint
  const fingers = [];
  for (const [y, s] of [[0.74, 1.0], [0.25, 1.06], [-0.24, 1.0], [-0.7, 0.82]]) {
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
  wrist.rotation.set(0, -0.55, -0.32);
  function poseHand(curl) {
    for (const j of fingers) { j[0].rotation.y = -1.25 * curl - 0.1; j[1].rotation.y = -0.5 * curl - 0.05; j[2].rotation.y = -0.3 * curl; }
    thumb.rotation.set(0.0, -0.7 * curl, -1.05); thumbJ[1].rotation.y = -0.4 * curl;
  }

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

  // ---------- the room (night living room; builds up from the floor and folds back down) ----------
  // 1 unit ≈ 4 cm. Wall behind the extensions, sofa in front, curtain to the right, floor lamp on the left.
  const RF = -3.6, WZ = -2.6;                        // room floor top, wall front face
  const room = new THREE.Group(); L.add(room);
  const pieces = [];
  const piece = (geo, mat, pos, delay, axis = "y") => { const pv = new THREE.Group(); pv.position.set(pos.x, RF, pos.z); room.add(pv);
    const m = deco(pv, geo, mat, null, V(0, pos.y - RF, 0)); pv.userData = { delay, axis }; pieces.push(pv); return m; };
  const plank = (() => { const c = document.createElement("canvas"); c.width = 512; c.height = 512; const g = c.getContext("2d"); const r2 = mulberry32(9);
    for (let i = 0; i < 8; i++) { const v = 70 + r2() * 30; g.fillStyle = `rgb(${v + 40},${v + 12},${v - 18})`; g.fillRect(0, i * 64, 512, 64); g.fillStyle = "rgba(0,0,0,0.35)"; g.fillRect(0, i * 64, 512, 2); g.fillRect(((i * 197) % 512), i * 64, 2, 64);
      for (let k = 0; k < 40; k++) { g.fillStyle = `rgba(40,20,10,${0.05 + r2() * 0.06})`; g.fillRect(r2() * 512, i * 64 + r2() * 64, 60 + r2() * 160, 1.5); } }
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(4, 3); return t; })();
  const floorM = piece(box(120, 0.6, 80), new THREE.MeshStandardMaterial({ map: plank, roughness: 0.6 }), V(-8, RF - 0.3, WZ + 38), 0, "xz");
  const wallMat = new THREE.MeshStandardMaterial({ color: 0x8c7f6c, roughness: 0.92 });
  piece(box(120, 70, 1), wallMat, V(-8, RF + 35, WZ - 0.5), 0.05);
  piece(box(1, 70, 80), wallMat, V(-52, RF + 35, WZ + 38), 0.1);
  piece(box(120, 3, 0.8), new THREE.MeshStandardMaterial({ color: 0xe8e2d6, roughness: 0.6 }), V(-8, RF + 1.5, WZ + 0.4), 0.12);
  // sofa
  const fabric = new THREE.MeshPhysicalMaterial({ color: 0x3b4b58, roughness: 0.92, sheen: 0.6, sheenColor: 0x8aa0b4 });
  piece(rb(40, 9, 20, 1.2), fabric, V(-12, RF + 5.0, 21), 0.2);
  piece(rb(40, 15, 5.5, 1.6), fabric, V(-12, RF + 12.5, 12), 0.26);
  for (const x of [-34.5, 10.5]) piece(rb(5, 13, 22, 1.6), fabric, V(x, RF + 6.5, 20.5), 0.3);
  for (const x of [-22, -2]) piece(rb(19.5, 3.4, 16, 1.5), fabric, V(x, RF + 10.9, 22.5), 0.34);
  for (const x of [-22, -2]) piece(rb(18, 9, 3.6, 1.6), fabric, V(x, RF + 15.5, 16.4), 0.38);
  // floor lamp + side picture frame
  piece(cyl(0.35, 50, 12), metal(0x2a2a2e, 0.4), V(-44, RF + 25, 6), 0.42);
  const shade = piece(new THREE.CylinderGeometry(3.2, 5.2, 7, 28, 1, true), new THREE.MeshStandardMaterial({ color: 0xf3e2c2, emissive: 0xffc27a, emissiveIntensity: 0.9, side: THREE.DoubleSide, roughness: 0.8 }), V(-44, RF + 51, 6), 0.48);
  piece(rb(18, 12, 0.8, 0.2), new THREE.MeshStandardMaterial({ color: 0x3a2a20, roughness: 0.5 }), V(-12, RF + 38, WZ + 0.3), 0.5);
  piece(box(16, 10, 0.2), new THREE.MeshStandardMaterial({ color: 0x6f8aa0, roughness: 0.7 }), V(-12, RF + 38, WZ + 0.75), 0.52);
  // curtain: folded cloth hanging right of the plug, its own burn front climbing from its lower left
  const CX0 = 5.2, CX1 = 34, CY0 = RF + 0.6, CY1 = RF + 66, CZ = -1.5;
  const cg = new THREE.PlaneGeometry(CX1 - CX0, CY1 - CY0, 90, 40); { const p = cg.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, Math.sin((p.getX(i) + 20) * 0.75) * 0.6); cg.computeVertexNormals(); }
  const curtainMat = burnify(new THREE.MeshPhysicalMaterial({ color: 0xa8673f, roughness: 0.9, sheen: 0.5, sheenColor: 0xffd0a0, side: THREE.DoubleSide }), burnCurtain);
  const curtain = piece(cg, curtainMat, V((CX0 + CX1) / 2, (CY0 + CY1) / 2, CZ), 0.56);
  piece(cyl(0.4, 34, 10).rotateZ(Math.PI / 2), metal(0xb8a070, 0.35), V(19.6, CY1 + 0.6, CZ + 0.4), 0.6);
  const lampLight = new THREE.PointLight(0xffb468, 0, 160, 1.2); lampLight.position.set(-44, RF + 48, 8); L.add(lampLight);
  const moon = new THREE.DirectionalLight(0x8fb0ff, 0); moon.position.set(30, 40, 30); L.add(moon);
  room.visible = false;

  // ---------- sweep sheets: the orange plane that "slices" ----------
  function sheet(root, w, h, x, y) {
    const g = new THREE.Group(); root.add(g);
    const fill = new THREE.Mesh(new THREE.PlaneGeometry(w, h), hot(PAL.accent, 1.0)); g.add(fill);
    const edge = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.PlaneGeometry(w, h)), new THREE.LineBasicMaterial({ color: new THREE.Color(PAL.accent).multiplyScalar(2.4), transparent: true, toneMapped: false })); g.add(edge);
    g.userData = { fill, edge, x, y }; return g;
  }
  const sheetBar = sheet(L, 2.9, 8.9, 0, 3.95), sheetLead = sheet(L, 4.9, 5.4, 1.85, -1.05), sheetSpec = sheet(S, 5.0, 2.5, 0, 0);
  function showSheet(s, k, c) { s.visible = k > 0.01; s.userData.fill.material.opacity = 0.18 * k; s.userData.edge.material.opacity = k; s.position.set(s.userData.x, s.userData.y, c + 0.012); }

  // ---------- effects: current dots, sparks, fire, smoke ----------
  const paths = ["L", "E", "N"].map((k) => { const pts = []; for (let i = 40; i >= 0; i--) pts.push(coreC[k].getPointAt(i / 40)); pts.push(V(BX[k], 0.62, BZ + 0.05)); for (let y = 1; y <= 6.9; y += 0.5) pts.push(V(BX[k], y, BZ + 0.05)); return new THREE.CatmullRomCurve3(pts); });
  const FLOW = 120, flow = new THREE.InstancedMesh(new THREE.SphereGeometry(0.06, 8, 6), hot(0xffb060, 2.4), FLOW); flow.frustumCulled = false; L.add(flow);
  const SPARKS = 70, sparkSeed = []; for (let i = 0; i < SPARKS; i++) sparkSeed.push([rnd(), rnd(), rnd(), rnd()]);
  const sparks = new THREE.InstancedMesh(new THREE.SphereGeometry(0.03, 6, 4), hot(0xffd98a, 3.4), SPARKS); sparks.frustumCulled = false; L.add(sparks);
  const SPARK_AT = V(BX.L + 0.7, SOCK[0] - 0.45, FZ + 0.2);
  const BURSTS = [[T.hookHeat[0] + 1.6, 0.25, 0.45], [T.spark, 0.5, 0.55], [T.spark + 0.9, 0.4, 0.5], [T.fire - 0.1, 0.6, 0.6]];
  // particles: one shader for fire (additive) and smoke (normal); per-particle size, colour, alpha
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
  const FIRE = 420, fire = particles(FIRE, true), SMK = 160, smk = particles(SMK, false);
  fire.renderOrder = 20; smk.renderOrder = 19;
  const hsh = (a, b) => { const x = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return x - Math.floor(x); };
  const drop = (w, h) => new THREE.LatheGeometry([0, 0.04, 0.12, 0.22, 0.36, 0.5, 0.64, 0.78, 0.9, 1].map((u) => new THREE.Vector2(w * Math.sin(Math.PI * Math.pow(u, 0.62)) * (1 - 0.25 * u) + 0.001, u * h)), 24);
  const addMat = (c, m, o) => { const k = hot(c, m); k.blending = THREE.AdditiveBlending; k.opacity = o; return k; };
  const tongues = [[0.5, 0.5, 1.0, 1.0], [-0.1, 0.9, 0.75, 0.8], [1.0, 0.8, 0.7, 0.75], [0.3, 1.6, 0.55, 0.6], [0.8, 2.3, 0.5, 0.55]].map(([x, y, s, w], i) => {
    const g = new THREE.Group(); g.position.set(x, y, FZ + 0.35); L.add(g); g.userData = { x, y, s, w, i };
    g.add(new THREE.Mesh(drop(0.42 * w, 2.2), addMat(0xff5a10, 1.1, 0.5)), new THREE.Mesh(drop(0.26 * w, 1.5), addMat(0xffc060, 1.6, 0.75)));
    return g; });
  const cTongues = []; for (let i = 0; i < 9; i++) { const g = new THREE.Group(); L.add(g);
    g.add(new THREE.Mesh(drop(2.6, 13), addMat(0xff4a0a, 1.0, 0.42)), new THREE.Mesh(drop(1.5, 8.5), addMat(0xffb040, 1.4, 0.6))); g.userData.a = (i + 0.5) / 9; cTongues.push(g); }
  const fireLight = new THREE.PointLight(0xff7a2a, 0, 40, 1.4); L.add(fireLight);
  const fireLight2 = new THREE.PointLight(0xff6a1a, 0, 140, 1.2); fireLight2.position.set(16, 25, 10); L.add(fireLight2);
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
  const rw = (t) => ss(T.rewind[0], T.rewind[1], t);                     // 1 once everything has run back
  const back = (t) => 1 - rw(t);
  const cutBar = (t) => ss(T.cut[0], T.cut[1], t) * (1 - ss(T.uncut[0], T.uncut[1], t));
  const cutLead = (t) => Math.max(cutBar(t), ss(T.cutLead[0], T.cutLead[1], t) * (1 - ss(T.uncutLead[0], T.uncutLead[1], t)));
  const cutSpec = (t) => ss(T.cutSpec[0], T.cutSpec[1], t);
  const roomK = (t) => (1 - ss(T.roomOut[0], T.roomOut[1], t)) + ss(T.roomIn[0], T.roomIn[1], t) * back(t);
  const burnK = (t) => (0.35 * ss(T.melt[0], T.fire, t) + 0.65 * ss(T.fire, T.curtain[1], t)) * back(t);         // char front on the bar
  const curtK = (t) => ss(T.curtain[0], T.curtain[1] + 0.6, t) * back(t);
  const meltK = (t) => ss(T.melt[0], T.melt[1] + 2, t) * back(t);
  const fireK = (t) => ss(T.fire - 0.1, T.fire + 0.5, t) * back(t);
  const heat = (t) => clamp(0.6 * win(T.hookHeat[0], T.hookHeat[1] + 0.6, t, 0.6) + (0.12 * up(T.kettle, 0.6, t) + 0.3 * up(T.iron, 0.6, t)) * (1 - up(T.toSpec[0], 0.5, t))
    + (0.45 * up(T.daisy2, 0.8, t) + 0.55 * up(T.loads[2], 1.2, t)) * back(t));
  // plugs: "in" carried by the hand from the camera side, "out" pulled away by it
  const plugIn = (t, t0) => ss(t0 - 1.0, t0 + 0.12, t), plugOut = (t, t0) => 1 - ss(t0 - 0.05, t0 + 0.75, t);
  const kettleK = (t) => plugIn(t, T.kettle) * plugOut(t, T.unKettle), ironK = (t) => plugIn(t, T.iron) * plugOut(t, T.unIron);
  const d2K = (t) => plugIn(t, T.daisy2) * back(t), d3K = (t) => plugIn(t, T.daisy3) * back(t);
  const HAND = [["in", kettle, T.kettle], ["in", iron, T.iron], ["in", p2, T.daisy2], ["in", p3, T.daisy3], ["out", kettle, T.unKettle], ["out", iron, T.unIron]];
  const specK = (t) => ss(T.toSpec[0], T.toSpec[1], t) * (1 - ss(T.toDaisy[0], T.toDaisy[1], t));

  // ---------- camera: eased moves between keys, plus a slow drift so it never sits still ----------
  // fr(t, centre, units of height to show, fraction of frame height they fill, screen y of the centre (0 top), view dir)
  const fr = (t, c, h, frac, yc, dir = [0.15, 0.12, 1]) => { const d = h / frac / (2 * Math.tan((15 * Math.PI) / 180)), v = V(...dir).normalize();
    return [t, [c[0] + v.x * d, c[1] + v.y * d, c[2] + v.z * d], c, 0.5 - yc]; };
  const WHOLE = [1.4, 2.4, 0], BAR = [0.3, 3.9, 0], SPEC = [SPX, 0.2, 0], HOT = [1.6, -0.1, 0.3], CHAIN = [-4.6, 2.2, -0.6], ROOM = [-4, 15, 8], ROOMF = [6, 15, 4];
  const KEYS = [
    fr(0, ROOM, 64, 0.7, 0.44, [0.6, 0.42, 1]), fr(1.9, [1, 5, 0], 30, 0.55, 0.4, [0.35, 1.2, 1]), fr(3.4, [1.2, 3.0, 0], 16, 0.55, 0.38, [0.1, 1.6, 1]),
    fr(6.6, [1.3, 2.8, 0], 13, 0.54, 0.37, [0.12, 1.3, 1]), fr(8.4, WHOLE, 11.8, 0.55, 0.34),
    fr(T.toBars[0], WHOLE, 11.8, 0.55, 0.34), fr(T.toBars[1], BAR, 8.6, 0.55, 0.35, [0.1, 0.1, 1]),
    fr(11.8, BAR, 8.6, 0.58, 0.36, [0.06, 0.1, 1]), fr(13.0, WHOLE, 11.8, 0.55, 0.33),
    fr(T.toFront[0], WHOLE, 11.8, 0.56, 0.33), fr(T.toFront[1], [0.5, 3.6, 0], 8.6, 0.38, 0.42, [0.1, 0.1, 1]),
    fr(T.toSpec[0], [0.5, 3.6, 0], 8.6, 0.4, 0.42, [0.1, 0.1, 1]), fr(T.toSpec[1], SPEC, 9.8, 1, 0.34, [0.35, 0.3, 1]),
    fr(T.toDaisy[0], SPEC, 9.8, 0.95, 0.34, [0.3, 0.28, 1]), fr(T.toDaisy[1], CHAIN, 13, 0.36, 0.47, [0.05, 0.14, 1]),
    fr(42.4, CHAIN, 13, 0.38, 0.47, [0.1, 0.14, 1]), fr(44.6, HOT, 8.2, 0.5, 0.34, [0.1, 0.12, 1]),
    fr(T.roomIn[0], HOT, 8.2, 0.53, 0.34, [0.06, 0.12, 1]), fr(T.roomIn[1] + 0.4, ROOMF, 64, 0.95, 0.42, [0.55, 0.35, 1]),
    fr(T.rewind[0], ROOMF, 64, 1.0, 0.42, [0.48, 0.35, 1]), fr(T.toTips[1], [0.4, 3.7, 0], 8.6, 0.33, 0.44),
    fr(T.toEnd[0], [0.4, 3.7, 0], 8.6, 0.34, 0.44), fr(T.toEnd[1], WHOLE, 11.8, 0.39, 0.41),
    fr(DURATION, WHOLE, 11.8, 0.41, 0.41, [0.2, 0.12, 1]),
  ];
  let camO = 0.2; const camP = V(0, 0, 0), camL = V(0, 0, 0), a3 = V(0, 0, 0), b3 = V(0, 0, 0);
  function cam(t) {
    let i = 0; while (i < KEYS.length - 2 && t >= KEYS[i + 1][0]) i++;
    const k0 = KEYS[i], k1 = KEYS[i + 1], u = ss(k0[0], k1[0], t);
    camP.lerpVectors(a3.fromArray(k0[1]), b3.fromArray(k1[1]), u); camL.lerpVectors(a3.fromArray(k0[2]), b3.fromArray(k1[2]), u); camO = lerp(k0[3], k1[3], u);
    const d = camP.distanceTo(camL); camP.x += Math.sin(t * 0.33) * 0.03 * d; camP.y += Math.sin(t * 0.27 + 1) * 0.012 * d;
  }

  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), zhat = V(0, 0, 1), tmp = V(0, 0, 0), vel = V(0, 0, 0), xAxis = V(1, 0, 0), s3 = V(1, 1, 1), wq = new THREE.Quaternion(), wp = V(0, 0, 0), tmp2 = V(0, 0, 0);
  const put = (mesh, i, p, s) => { m4.compose(p, q.identity(), s3.setScalar(Math.max(1e-4, s))); mesh.setMatrixAt(i, m4); };
  function setPlane(plane, c) {
    const root = plane.userData.root; plane.userData.c = c ?? 99;
    root.getWorldQuaternion(wq); root.getWorldPosition(wp); zhat.set(0, 0, 1).applyQuaternion(wq);
    plane.normal.copy(zhat).negate(); plane.constant = (c ?? 99) + zhat.dot(wp); plane.userData.capRoot.position.z = c ?? 99;
  }
  const glow = (mats, k) => { for (const m of mats) m.emissiveIntensity = k; };
  function placePlug(g, k, from) { g.visible = k > 0.001; g.position.copy(g.userData.rest).addScaledVector(from, 1 - k); }
  const FROM = V(0.9, -0.3, 5.5);
  // melt: the shell sags round socket 1 (vertices pulled down and in, with a lumpy falloff)
  const MO = V(0.2, 1.1 - 3.95, 0.7); let lastMelt = -1;
  function melt(k) {
    if (Math.abs(k - lastMelt) < 1e-4) return; lastMelt = k;
    const p = shellGeo.attributes.position, a = p.array;
    for (let i = 0; i < a.length; i += 3) {
      const x = shellRest[i], y = shellRest[i + 1], z = shellRest[i + 2];
      const d = Math.hypot(x - MO.x, (y - MO.y) * 0.8, (z - MO.z) * 1.4), f = k * Math.max(0, 1 - d / 2.4) ** 1.6;
      const lump = 0.7 + 0.3 * Math.sin(x * 9.1 + y * 5.3) * Math.sin(z * 7.7 + x * 3.1);
      a[i] = x * (1 - 0.12 * f); a[i + 1] = y - 0.9 * f * lump; a[i + 2] = z - 0.35 * f * lump;
    }
    p.needsUpdate = true; shellGeo.computeVertexNormals(); shellGeo.computeBoundingSphere();
  }

  function render(t) {
    const cb = cutBar(t), cl = cutLead(t), cs = cutSpec(t), h = heat(t), rk = roomK(t);
    // pose: slow turn while whole, angled when cut, square to the wall when the room is up, turned to show the label
    const sirim = win(T.sirim[0], T.sirim[1], t, 0.5);
    L.rotation.y = lerp(lerp(lerp(-0.42 + 0.2 * Math.sin(t * 0.45), -0.36 + 0.05 * Math.sin(t * 0.4), Math.max(cb, cl)), -0.12, clamp(rk * 1.5)), -1.25, sirim);
    L.position.y = 0.1 * Math.sin(t * 0.9) * (1 - clamp(rk * 1.5));
    S.visible = t > T.toSpec[0] - 0.3 && t < T.toDaisy[1] + 0.3;
    S.rotation.y = -0.38 + 0.06 * Math.sin(t * 0.5); S.position.y = 0.2 + 0.08 * Math.sin(t * 0.8);
    L.updateMatrixWorld(true); S.updateMatrixWorld(true);
    burnBar.uLInv.value.copy(L.matrixWorld).invert(); burnCurtain.uLInv.value.copy(L.matrixWorld).invert(); burnBar.uT.value = burnCurtain.uT.value = t;
    setPlane(planeBar, cb > 0.01 ? lerp(1.0, 0.12, cb) : null);
    setPlane(planeLead, cl > 0.01 ? lerp(0.45, LZ, cl) : null);
    setPlane(planeSpec, cs > 0.01 ? lerp(2.8, 0.9, cs) : null);
    for (const [sb, sf, cap, plane] of stencilMeshes) sb.visible = sf.visible = cap.visible = plane.userData.c < 50;
    const sw = (a, b) => win(a - 0.3, b + 0.35, t, 0.25);
    showSheet(sheetBar, Math.max(sw(...T.cut), sw(...T.uncut)), planeBar.userData.c < 50 ? planeBar.userData.c : 1.0);
    showSheet(sheetLead, Math.max(sw(...T.cut), sw(...T.uncut), sw(...T.cutLead), sw(...T.uncutLead)), planeLead.userData.c < 50 ? planeLead.userData.c : 0.45);
    showSheet(sheetSpec, sw(...T.cutSpec), planeSpec.userData.c < 50 ? planeSpec.userData.c : 2.8);
    // room: pieces grow up out of the floor in turn (and fold back down)
    room.visible = rk > 0.001;
    for (const pv of pieces) { const k = ss(pv.userData.delay, pv.userData.delay + 0.45, rk); if (pv.userData.axis === "xz") pv.scale.set(Math.max(1e-3, k), 1, Math.max(1e-3, k)); else pv.scale.set(1, Math.max(1e-3, k), 1); pv.visible = k > 0.002; }
    lampLight.intensity = 260 * rk; moon.intensity = 0.5 * rk; key.intensity = 1.9 * (1 - 0.6 * rk); fill.intensity = 0.7 * (1 - 0.5 * rk); scene.environmentIntensity = 0.6 * (1 - 0.7 * rk);
    // plugs and the chain
    placePlug(kettle, kettleK(t), FROM); placePlug(iron, ironK(t), FROM);
    const k2 = d2K(t), k3 = d3K(t);
    bar2.visible = k2 > 0.001; bar2.position.copy(FROM).multiplyScalar(1 - k2);
    bar3.visible = k3 > 0.001; bar3.position.copy(FROM).multiplyScalar(1 - k3);
    loads.forEach((g, i) => { const k = ss(T.loads[i] - 0.35, T.loads[i], t) * back(t); placePlug(g, k, V(0, 0, 2.2)); });
    // the hand follows whichever plug it is moving
    hand.visible = false;
    for (const [kind, g, t0] of HAND) {
      const a = t0 - 1.15, b = t0 + 1.2; if (t < a || t > b) continue;
      const grip = kind === "in" ? 1 - ss(t0 + 0.12, t0 + 0.45, t) : ss(t0 - 0.45, t0 - 0.15, t);
      const away = kind === "in" ? ss(t0 + 0.3, t0 + 1.15, t) : 1 - ss(t0 - 1.1, t0 - 0.3, t) + ss(t0 + 0.75, t0 + 1.2, t);
      g.parent.updateMatrixWorld(true); tmp.set(0, 0, 0); g.localToWorld(tmp); L.worldToLocal(tmp);
      hand.visible = true; hand.position.set(tmp.x - 0.43 - 2.5 * away, tmp.y + 0.1 - 0.8 * away, tmp.z + 0.72 + 4.5 * away);
      poseHand(0.25 + 0.75 * grip); break;
    }
    // heat: the lead, plug and copper glow
    const flick = 0.85 + 0.15 * Math.sin(t * 13) * Math.sin(t * 7.3);
    sheathMat.emissiveIntensity = sheath.userData.capMat.emissiveIntensity = 0.75 * h * h * flick;
    plugMat.emissiveIntensity = mainPlug.userData.capMat.emissiveIntensity = 0.5 * h * h * flick;
    fuse.userData.mat.emissiveIntensity = fuse.userData.capMat.emissiveIntensity = 1.2 * h * h * flick;
    glow(copperMats, 1.6 * h * flick); heatLight.intensity = 10 * h * h;
    const sh = up(T.specHeat[0], 1.6, t) * (1 - up(T.toDaisy[1], 0.4, t));
    glow(specCu.murah, 2.2 * sh * (0.9 + 0.1 * Math.sin(t * 11))); glow(specCu.ori, 0.15 * sh);
    // burn + melt
    const bk = burnK(t), ck = curtK(t), fk = fireK(t), mk = meltK(t);
    burnBar.uBurn.value = 4.2 * bk; burnBar.uOrigin.value.set(0.5, 0.9, 0.8);
    burnCurtain.uBurn.value = 70 * ck; burnCurtain.uOrigin.value.set(CX0 + 1, CY0, CZ);
    melt(mk);
    for (const m of melters) { m.position.copy(m.userData.rest); m.position.y -= 0.55 * mk; m.position.z -= 0.18 * mk; m.rotation.x = 0.35 * mk; }
    kettle.rotation.x = 0.3 * mk; kettle.position.y -= 0.5 * mk;
    // current dots
    const fl = win(T.flow[0], T.flow[1], t, 0.4);
    for (let i = 0; i < FLOW; i++) { const u = (t * 0.22 + (i / FLOW) * 3) % 1; put(flow, i, paths[i % 3].getPointAt(u), fl); }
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
    // fire: particles born on the burning bar (and later the curtain's burn front), rising and cooling
    const scaleU = RH * 0.5 * camera.projectionMatrix.elements[5];
    fire.material.uniforms.uScale.value = smk.material.uniforms.uScale.value = scaleU;
    { const fp = fire.geometry.attributes.position, fs = fire.geometry.attributes.aSize, fc = fire.geometry.attributes.aCol;
      const barR = 0.6 + 2.6 * bk, curR = 70 * ck;
      for (let i = 0; i < FIRE; i++) {
        const onCurtain = i % 2 === 0, life = onCurtain ? 1.4 : 0.75 + hsh(i, 1) * 0.4, ph = hsh(i, 2), cyc = Math.floor(t / life + ph), age = (t / life + ph) % 1;
        const r1 = hsh(i, cyc), r2 = hsh(i + 7, cyc), r3 = hsh(i + 13, cyc);
        let k = fk;
        if (onCurtain) {
          k = ck > 0.01 ? 1 : 0; const ang = r1 * Math.PI * 0.5, rr = curR * (0.75 + 0.3 * r2);
          tmp.set(CX0 + 1 + Math.cos(ang) * rr, CY0 + Math.sin(ang) * rr, CZ + 0.8);
          if (tmp.x > CX1 - 1 || tmp.y > CY1 - 2) k = 0;
          tmp.y += age * 14; tmp.x += Math.sin(age * 6 + r3 * 9) * 1.8;
          fs.setX(i, (4 + 11 * age) * k * (0.7 + 0.6 * r3));
        } else {
          const ang = r1 * Math.PI * 2, rr = barR * Math.sqrt(r2);
          tmp.set(0.5 + Math.cos(ang) * rr * 0.6, 0.9 + Math.sin(ang) * rr, FZ + 0.25 + r3 * 0.3);
          tmp.y += age * (2.4 + 1.6 * r3) * (0.8 + bk); tmp.x += Math.sin(age * 7 + r3 * 9) * 0.25;
          fs.setX(i, (0.45 + 0.9 * age) * k * (0.8 + 0.5 * r3) * (1 + 1.0 * bk));
        }
        fp.setXYZ(i, tmp.x, tmp.y, tmp.z);
        const c1 = age < 0.3 ? [1, 0.85 - age, 0.45 - age] : [1, Math.max(0.12, 0.55 - (age - 0.3) * 0.8), 0.05];
        if (onCurtain) fc.setXYZW(i, 1, 0.42 - 0.3 * age, 0.08, k * (1 - age) * 0.32); else fc.setXYZW(i, c1[0], c1[1], c1[2], k * (1 - age) * 0.45);
      }
      fp.needsUpdate = fs.needsUpdate = fc.needsUpdate = true; fire.visible = fk > 0.01 || ck > 0.01; }
    // smoke: the hook wisp, the hot lead, then thick smoke from the fire
    { const sp = smk.geometry.attributes.position, ssz = smk.geometry.attributes.aSize, sc = smk.geometry.attributes.aCol;
      const wisp = 0.5 * win(T.hookHeat[0] + 0.6, T.hookHeat[1] + 0.8, t, 0.6) + win(T.daisy3, T.roomIn[0], t, 0.8) * back(t), big = Math.max(fk, ck);
      for (let i = 0; i < SMK; i++) {
        const life = 2.4 + hsh(i, 3), ph = hsh(i, 4), cyc = Math.floor(t / life + ph), age = (t / life + ph) % 1, r1 = hsh(i, cyc + 50), r2 = hsh(i + 3, cyc + 50);
        const fromCurtain = i % 2 === 0 && ck > 0.05;
        if (fromCurtain) { const rr = 70 * ck * (0.6 + 0.4 * r2), ang = r1 * Math.PI * 0.5; tmp.set(CX0 + 1 + Math.cos(ang) * rr, CY0 + Math.sin(ang) * rr + age * 22, CZ + 2 + age * 4); }
        else if (big > 0.05) tmp.set(0.5 + (r1 - 0.5) * (2 + 8 * age), 1.5 + age * (6 + 30 * ck), FZ + 0.4 + age * 3);
        else { const src = leadC.getPointAt(0.45 + r1 * 0.5); tmp.set(src.x + Math.sin(age * 5 + r2 * 9) * 0.4 * age, src.y + age * 3.2, src.z + age * 0.6); }
        sp.setXYZ(i, tmp.x, tmp.y, tmp.z);
        const size = fromCurtain ? 10 + 26 * age : big > 0.05 ? 1.2 + 4 * age * (1 + 3 * ck) : 0.6 + 1.1 * age;
        ssz.setX(i, size); const g = fromCurtain ? 0.14 : big > 0.05 ? 0.24 : 0.42;
        sc.setXYZW(i, g, g * 0.97, g * 0.94, (fromCurtain ? 0.28 : big > 0.05 ? 0.3 * big : 0.22 * wisp) * Math.sin(Math.PI * age));
      }
      sp.needsUpdate = ssz.needsUpdate = sc.needsUpdate = true; smk.visible = wisp > 0.01 || big > 0.01; }
    for (const g of tongues) { const { x, y, s: sz, i } = g.userData, k = fk * sz * (1 + 0.9 * bk + 2.4 * ck) * (0.85 + 0.15 * Math.sin(t * (19 + i * 3) + i));
      g.visible = k > 0.01; g.scale.set(k * (1 + 0.08 * Math.sin(t * 27 + i)), k * (1 + 0.14 * Math.sin(t * 23 + i * 2)), k); g.rotation.z = 0.08 * Math.sin(t * 11 + i);
      g.position.set(x * (1 + 0.6 * bk), y - 0.5 * mk, FZ + 0.35); }
    for (const g of cTongues) { const a = g.userData.a, i = a * 9, rr = 70 * ck * (0.85 + 0.1 * Math.sin(t * 2 + i));
      const x = CX0 + 1 + Math.cos(a * Math.PI * 0.5) * rr, y = CY0 + Math.sin(a * Math.PI * 0.5) * rr - 3;
      const k = ck > 0.01 && x < CX1 - 2 && y < CY1 - 6 ? clamp(ck * 4) * (0.8 + 0.25 * Math.sin(t * (9 + i) + i * 1.7)) : 0;
      g.visible = k > 0.01; g.position.set(Math.min(x, CX1 - 3), Math.max(y, CY0), CZ + 1.2); g.scale.set(k, k * (1 + 0.15 * Math.sin(t * 13 + i)), k); g.rotation.z = 0.1 * Math.sin(t * 5 + i); }
    fireLight.position.set(0.8, 2.2, 2.2); fireLight.intensity = 22 * fk * (0.8 + 0.2 * Math.sin(t * 17) * Math.sin(t * 9.3));
    fireLight2.intensity = 1600 * ck * (0.8 + 0.2 * Math.sin(t * 13));
    // floor dressing follows the subject
    const sx = SPX * specK(t);
    ring.position.x = sx; blob.position.x = 1.6 + sx; blob.position.z = -1.0; ring.visible = dots.visible = rk < 0.5;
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
    lapis1: [L, V(0, 8.15, 0.7)], lapis2: [bar2, V(B2.x, B2.y + 8.15, B2.z + 0.7)], lapis3: [bar3, V(B3a.x, B3a.y + 8.15, B3a.z + 0.7)],
    hot: [L, leadC.getPointAt(0.62)], lead: [L, leadC.getPointAt(0.35)], curtain: [L, V(CX0 + 8, RF + 30, CZ)], sirim: [L, V(1.16, 5.2, 0)],
  };
  function project(name) { const [g, pt] = ANCH[name]; tmp.copy(pt); g.localToWorld(tmp); tmp.project(camera); return { x: (tmp.x * 0.5 + 0.5) * W, y: (-tmp.y * 0.5 + 0.5) * H }; }
  function debug(t) { render(t); return Object.fromEntries(Object.keys(ANCH).map((k) => [k, project(k)])); }
  return { render, project, debug, scene, composer };
}
