// "Apa ada dalam pam basikal?" — dark studio teardown look.
// Everything on screen is a pure function of canonical time t .
import * as THREE from "three";
import { EffectComposer } from "./lib/jsm/postprocessing/EffectComposer.js";
import { RenderPass } from "./lib/jsm/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "./lib/jsm/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "./lib/jsm/postprocessing/OutputPass.js";
import { RoundedBoxGeometry } from "./lib/jsm/geometries/RoundedBoxGeometry.js";
import { RoomEnvironment } from "./lib/jsm/environments/RoomEnvironment.js";
import { mergeGeometries } from "./lib/jsm/utils/BufferGeometryUtils.js";
import { T, DURATION, STROKE, OPEN_AT } from "./beats.js";

// ---------- helpers ----------
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const lerp = (a, b, u) => a + (b - a) * u;
const ss = (e0, e1, x) => { const u = clamp((x - e0) / (e1 - e0)); return u * u * (3 - 2 * u); };
const win = (a, b, x, f = 0.3) => ss(a, a + f, x) * (1 - ss(b - f, b, x)); // 0→1→0 window
function mulberry32(a) { return function () { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const V = (x, y, z) => new THREE.Vector3(x, y, z);

export const PAL = { accent: 0xff7a1a, paint: 0x0c6f74, paintCut: 0x9fb4b8, cast: 0x24272e, castCut: 0x5a616e, steel: 0xd9dde3, steelCut: 0x9aa3b0, brass: 0xe3b24a, brassCut: 0xf2d27c, rubber: 0x15161a, wood: 0x9a5a2c };
const FLOOR = -3.8;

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

  // ---------- the pump: base centre at the origin, +Y up, cut plane is local z = c ----------
  const L = new THREE.Group(); scene.add(L);
  const plane = new THREE.Plane(V(0, 0, -1), 99), capRoot = new THREE.Group(); L.add(capRoot);
  const capGeo = new THREE.PlaneGeometry(1, 1), stencilMeshes = []; let order = 1;
  const phys = (o) => new THREE.MeshPhysicalMaterial({ roughness: 0.4, metalness: 0, ...o });
  const metal = (c, r = 0.28, o = {}) => phys({ color: c, metalness: 1, roughness: r, ...o });
  function solid(parent, geo, mat, capOpts, plane, pos) {
    const g = new THREE.Group(); if (pos) g.position.copy(pos); parent.add(g);
    for (const x of [mat].flat()) x.clippingPlanes = [plane];
    const m = new THREE.Mesh(geo, mat); m.castShadow = !mat.transparent; m.receiveShadow = !mat.transparent; g.add(m);
    const sBase = { depthWrite: false, depthTest: false, colorWrite: false, stencilWrite: true, stencilFunc: THREE.AlwaysStencilFunc, clippingPlanes: [plane] };
    const inc = THREE.IncrementWrapStencilOp, dcr = THREE.DecrementWrapStencilOp;
    const sb = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ ...sBase, side: THREE.BackSide, stencilFail: inc, stencilZFail: inc, stencilZPass: inc }));
    const sf = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ ...sBase, side: THREE.FrontSide, stencilFail: dcr, stencilZFail: dcr, stencilZPass: dcr }));
    sb.renderOrder = sf.renderOrder = order; g.add(sb, sf);
    const rep = THREE.ReplaceStencilOp;
    const cap = new THREE.Mesh(capGeo, phys({ roughness: 0.55, ...capOpts, polygonOffset: true, polygonOffsetFactor: 0, polygonOffsetUnits: -4 * order, stencilWrite: true, stencilRef: 0, stencilFunc: THREE.NotEqualStencilFunc, stencilFail: rep, stencilZFail: rep, stencilZPass: rep }));
    cap.renderOrder = order + 0.5; cap.receiveShadow = true;
    // the cap quad only covers this solid (it also resets the stencil it used), so cutting stays cheap
    geo.computeBoundingSphere(); L.updateMatrixWorld(true); const c = g.localToWorld(geo.boundingSphere.center.clone()); L.worldToLocal(c);
    cap.position.set(c.x, c.y, 0); cap.scale.setScalar(geo.boundingSphere.radius * 2.3);
    capRoot.add(cap); cap.userData.y0 = c.y; g.userData.cap = cap;
    stencilMeshes.push([sb, sf, cap]); order += 1;
    return g;
  }
  const flip = (geo) => { const g = geo.index ? geo.toNonIndexed() : geo; for (const k of ["position", "normal", "uv"]) { const a = g.attributes[k]; if (!a) continue; const n = a.itemSize, arr = a.array;
      for (let i = 0; i < arr.length; i += 3 * n) for (let j = 0; j < n; j++) { const x = arr[i + n + j]; arr[i + n + j] = arr[i + 2 * n + j]; arr[i + 2 * n + j] = x; }
      if (k === "normal") for (let i = 0; i < arr.length; i++) arr[i] = -arr[i]; } return g; };
  const lathe = (pts, seg = 64) => new THREE.LatheGeometry(pts.map(([r, y]) => new THREE.Vector2(r, y)), seg);
  const P = {}; // exploding groups
  const part = (name, off) => { const g = new THREE.Group(); g.userData.off = off; L.add(g); P[name] = g; return g; };
  const whole = (parent, geo, mat, pos) => { const m = new THREE.Mesh(geo, mat); if (pos) m.position.copy(pos); m.castShadow = m.receiveShadow = true; parent.add(m); return m; };
  const FLOOR_Y = 1.05, CH = 0.6, P_LO = 1.42, P_HI = 5.2, SEAT = 0.62, BALL_R = 0.2; // barrel floor, channel height, piston travel, valve seat x

  // base: cast foot with a real air channel inside (barrel floor -> valve chamber -> outlet on the right)
  const base = part("base", V(0, -1.0, 0));
  const castMat = () => phys({ color: PAL.cast, roughness: 0.42, metalness: 0.35, clearcoat: 0.5, clearcoatRoughness: 0.35 });
  { const s = new THREE.Shape(); const w = 0.09, r = 0.27;
    [[-0.12, 1.04], [-0.12, CH - w], [SEAT, CH - w], [SEAT + 0.12, CH - r], [1.5, CH - r], [1.5, CH - w], [1.93, CH - w], [1.93, CH + w], [1.5, CH + w], [1.5, CH + r], [SEAT + 0.12, CH + r], [SEAT, CH + w], [0.12, CH + w], [0.12, 1.04]].forEach(([x, y], i) => (i ? s.lineTo(x, y) : s.moveTo(x, y)));
    const cav = new THREE.ExtrudeGeometry(s, { depth: 0.5, bevelEnabled: false }); cav.translate(0, 0, -0.25);
    const outer = new RoundedBoxGeometry(3.9, 0.95, 1.7, 6, 0.24).toNonIndexed(); outer.translate(0, 0.575, 0);
    for (const g of [cav, outer]) for (const k of Object.keys(g.attributes)) if (!["position", "normal", "uv"].includes(k)) g.deleteAttribute(k);
    const cm = [castMat(), new THREE.MeshLambertMaterial({ color: 0x14161b })]; cm.transparent = false; const inner = flip(cav); inner.clearGroups(); outer.clearGroups();
    solid(base, mergeGeometries([outer, inner], true), cm, { color: PAL.castCut, metalness: 0.5, roughness: 0.5 }, plane); }
  solid(base, new RoundedBoxGeometry(5.0, 0.2, 2.3, 5, 0.09), castMat(), { color: PAL.castCut, metalness: 0.5, roughness: 0.5 }, plane, V(0, 0.06, 0));
  for (const sx of [-1, 1]) for (let i = 0; i < 3; i++) whole(base, new RoundedBoxGeometry(0.1, 0.06, 1.7, 2, 0.02), phys({ color: PAL.rubber, roughness: 0.9 }), V(sx * (2.08 + i * 0.15), 0.18, 0));
  const outlet = lathe([[0.1, 0], [0.24, 0], [0.24, 0.12], [0.19, 0.16], [0.19, 0.42], [0.1, 0.42], [0.1, 0]], 32); outlet.rotateZ(-Math.PI / 2);
  whole(base, outlet, metal(PAL.brass, 0.25), V(1.93, CH, 0));
  // pressure gauge on a stalk at the front left
  const gauge = new THREE.Group(); gauge.position.set(-1.45, 1.85, 0.25); gauge.rotation.set(-0.12, 0.25, 0); base.add(gauge);
  whole(base, new THREE.CylinderGeometry(0.11, 0.14, 0.4, 20), metal(PAL.brass, 0.3), V(-1.45, 1.15, 0.25));
  { const rimG = lathe([[0.001, -0.14], [0.66, -0.14], [0.7, -0.08], [0.7, 0.14], [0.62, 0.17], [0.6, 0.1], [0.001, 0.1]], 48); rimG.rotateX(Math.PI / 2); whole(gauge, rimG, metal(PAL.steel, 0.22));
    const c = document.createElement("canvas"); c.width = c.height = 512; const g = c.getContext("2d"); g.fillStyle = "#e4e2da"; g.fillRect(0, 0, 512, 512); g.translate(256, 256);
    g.lineWidth = 22; g.strokeStyle = "#ff7a1a"; g.beginPath(); g.arc(0, 0, 214, -0.35, Math.PI * 0.25); g.stroke();
    g.fillStyle = "#1a1c22"; g.textAlign = "center"; g.textBaseline = "middle"; g.font = "700 50px Lexend";
    for (let i = 0; i <= 24; i++) { const a = Math.PI * 0.75 + (i / 24) * Math.PI * 1.5, big = i % 4 === 0; g.lineWidth = big ? 9 : 4; g.strokeStyle = "#1a1c22"; g.beginPath(); g.moveTo(Math.cos(a) * 225, Math.sin(a) * 225); g.lineTo(Math.cos(a) * (big ? 185 : 203), Math.sin(a) * (big ? 185 : 203)); g.stroke(); if (big) g.fillText(String(i * 5), Math.cos(a) * 142, Math.sin(a) * 142); }
    g.font = "600 40px Lexend"; g.fillText("PSI", 0, 120);
    const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8;
    const face = new THREE.Mesh(new THREE.CircleGeometry(0.61, 48), phys({ map: tx, color: 0xcccccc, roughness: 0.5, clearcoat: 1, clearcoatRoughness: 0.05 })); face.position.z = 0.115; face.receiveShadow = true; gauge.add(face); }
  const needle = new THREE.Group(); needle.position.z = 0.14; gauge.add(needle);
  { const n = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.035, 0.015), phys({ color: 0xc8321c })); n.position.x = 0.17; needle.add(n); const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.04, 20), metal(0x33363d)); hub.rotation.x = Math.PI / 2; needle.add(hub); }

  // barrel: painted steel tube with real wall thickness
  const barrel = part("barrel", V(0, 0.5, 0));
  const TH = [[0.64, FLOOR_Y], [0.76, FLOOR_Y], [0.76, 6.0], [0.64, 6.0], [0.64, FLOOR_Y]];
  solid(barrel, lathe(TH, 72), phys({ color: PAL.paint, roughness: 0.28, metalness: 0.45, clearcoat: 1, clearcoatRoughness: 0.08, side: THREE.FrontSide }), { color: PAL.paintCut, metalness: 0.9, roughness: 0.35 }, plane);
  for (const y of [1.75, 5.2, 5.36]) solid(barrel, lathe([[0.755, y], [0.775, y], [0.775, y + 0.09], [0.755, y + 0.09], [0.755, y]], 72), metal(PAL.steel, 0.25), { color: PAL.steelCut, metalness: 1 }, plane);
  solid(barrel, lathe([[0.77, FLOOR_Y - 0.02], [0.98, FLOOR_Y - 0.02], [0.98, 1.2], [0.86, 1.36], [0.77, 1.36], [0.77, FLOOR_Y - 0.02]], 64), castMat(), { color: PAL.castCut, metalness: 0.5 }, plane);
  // screw cap with a guide hole for the rod
  const cap = part("cap", V(0, 3.0, 0));
  { const g = lathe([[0.14, 5.8], [0.62, 5.8], [0.62, 6.02], [0.88, 6.02], [0.9, 6.08], [0.9, 6.4], [0.82, 6.5], [0.34, 6.56], [0.3, 6.74], [0.14, 6.74], [0.14, 5.8]], 64); solid(cap, g, castMat(), { color: PAL.castCut, metalness: 0.5 }, plane); }
  for (let i = 0; i < 28; i++) { const a = (i / 28) * Math.PI * 2; const r = solidRib(a); if (r) cap.add(r); }
  function solidRib(a) { const m = new THREE.Mesh(new RoundedBoxGeometry(0.06, 0.28, 0.05, 1, 0.02), phys({ color: 0x2d3038, roughness: 0.5, clippingPlanes: [plane] })); m.position.set(Math.cos(a) * 0.905, 6.23, Math.sin(a) * 0.905); m.rotation.y = -a; m.castShadow = true; return m; }

  // plunger: piston with a cup seal, steel rod, wooden handle (local y = 0 is the piston centre)
  const plunger = part("plunger", V(0, 5.6, 0)), slide = new THREE.Group(); plunger.add(slide);
  const moving = [];
  const mv = (geo, mat, o) => moving.push(solid(slide, geo, mat, o, plane).userData.cap);
  mv(lathe([[0.12, -0.16], [0.5, -0.16], [0.5, 0.16], [0.12, 0.16], [0.12, -0.16]], 48), metal(PAL.brass, 0.3), { color: PAL.brassCut, metalness: 1, roughness: 0.35 });
  mv(lathe([[0.5, 0.02], [0.56, 0.02], [0.6, -0.26], [0.635, -0.27], [0.625, 0.12], [0.5, 0.14], [0.5, 0.02]], 64), phys({ color: 0x7d2f1c, roughness: 0.75 }), { color: 0xb4482b, roughness: 0.8 });
  whole(slide, new THREE.CylinderGeometry(0.25, 0.25, 0.14, 6), metal(PAL.steel, 0.3), V(0, -0.2, 0)); whole(slide, new THREE.CylinderGeometry(0.25, 0.25, 0.14, 6), metal(PAL.steel, 0.3), V(0, 0.24, 0));
  whole(slide, new THREE.CylinderGeometry(0.115, 0.115, 5.7, 28), metal(0xe3e7ec, 0.14), V(0, 2.75, 0));
  const HY = 5.72;
  { const c = document.createElement("canvas"); c.width = 512; c.height = 256; const g = c.getContext("2d"); g.fillStyle = "#9c5e30"; g.fillRect(0, 0, 512, 256);
    for (let i = 0; i < 150; i++) { const y = rnd() * 256, a = 2 + rnd() * 5; g.strokeStyle = rnd() < 0.6 ? `rgba(70,34,12,${0.08 + rnd() * 0.25})` : `rgba(222,160,100,${0.06 + rnd() * 0.15})`; g.lineWidth = 0.6 + rnd() * 2; g.beginPath(); for (let x = 0; x <= 512; x += 16) g.lineTo(x, y + Math.sin(x * 0.012 + i) * a); g.stroke(); }
    const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; tx.wrapS = tx.wrapT = THREE.RepeatWrapping; tx.rotation = Math.PI / 2; tx.anisotropy = 8;
    const wood = phys({ map: tx, roughness: 0.5, clearcoat: 0.7, clearcoatRoughness: 0.25 });
    for (const s of [-1, 1]) { const g2 = lathe([[0.001, 0.3], [0.2, 0.3], [0.21, 0.5], [0.27, 0.9], [0.285, 1.25], [0.25, 1.6], [0.23, 1.75], [0.27, 1.92], [0.26, 2.05], [0.17, 2.14], [0.001, 2.16]], 40); g2.rotateZ(-s * Math.PI / 2); whole(slide, g2, wood, V(0, HY, 0)); }
    const col = lathe([[0.001, -0.42], [0.24, -0.42], [0.27, -0.36], [0.27, 0.36], [0.24, 0.42], [0.001, 0.42]], 40); col.rotateZ(Math.PI / 2); whole(slide, col, castMat(), V(0, HY, 0));
    whole(slide, lathe([[0.12, -0.55], [0.2, -0.55], [0.26, -0.1], [0.12, -0.1]], 32), castMat(), V(0, HY, 0)); }

  // check valve: steel ball held on its seat by a spring; drawn whole inside the cut channel
  const valve = part("valve", V(-2.9, 2.6, 1.0));
  const ball = whole(valve, new THREE.SphereGeometry(BALL_R, 32, 20), metal(0xe8ebef, 0.12)); ball.position.set(SEAT + 0.24, CH, 0);
  class Helix extends THREE.Curve { getPoint(u, o = new THREE.Vector3()) { const a = u * Math.PI * 2 * 6; return o.set(u, Math.cos(a) * 0.15, Math.sin(a) * 0.15); } }
  const spring = whole(valve, new THREE.TubeGeometry(new Helix(), 200, 0.026, 8), metal(0xdde2e8, 0.25));

  // hose: rebuilt every frame; air pulses travel along it as a bulge with an orange glow
  const HN = 110, HR = 14, hosePos = new Float32Array((HN + 1) * (HR + 1) * 3), hoseNor = new Float32Array(hosePos.length), hoseCol = new Float32Array(hosePos.length), hIdx = [];
  for (let i = 0; i < HN; i++) for (let j = 0; j < HR; j++) { const a = i * (HR + 1) + j, b = a + HR + 1; hIdx.push(a, a + 1, b, b, a + 1, b + 1); }
  const hoseGeo = new THREE.BufferGeometry(); hoseGeo.setIndex(hIdx);
  for (const [k, a] of [["position", hosePos], ["normal", hoseNor], ["color", hoseCol]]) hoseGeo.setAttribute(k, new THREE.BufferAttribute(a, 3));
  const hose = new THREE.Mesh(hoseGeo, phys({ color: 0xffffff, vertexColors: true, roughness: 0.62 })); hose.castShadow = true; hose.frustumCulled = false; base.add(hose);
  const chuck = new THREE.Group(); base.add(chuck);
  whole(chuck, lathe([[0.001, 0], [0.2, 0], [0.23, 0.1], [0.23, 0.45], [0.16, 0.55], [0.16, 0.75], [0.001, 0.75]], 28), metal(PAL.brass, 0.25), V(0, -0.1, 0));
  const STOW = [[2.3, 0.6, 0], [3.1, 0.7, 0.1], [3.35, 1.9, 0.1], [2.9, 3.4, 0.1], [2.0, 4.5, 0.1], [1.25, 4.3, 0.1], [1.15, 3.5, 0.1]].map((a) => V(...a));
  const hp = STOW.map((v) => v.clone()), hoseCurve = new THREE.CatmullRomCurve3(hp);
  function buildHose(k, end, phase, flow) {
    const wOut = [null, V(2.9, 0.45, 0.4), V(3.7, 0.4, 0.5), V(4.1, 0.6, -0.2), end.clone().add(V(0.6, 1.2, 0.9)), end.clone().add(V(0.15, 1.45, 0.35)), end];
    for (let i = 1; i < hp.length; i++) hp[i].lerpVectors(STOW[i], wOut[i], k);
    const fr = hoseCurve.computeFrenetFrames(HN, false), c = V(0, 0, 0);
    for (let i = 0; i <= HN; i++) { const u = i / HN; hoseCurve.getPointAt(u, c); const N = fr.normals[i], B = fr.binormals[i];
      let d = Math.abs(((u - phase * 2) % 0.34 + 0.34) % 0.34 - 0.17); const g = flow * Math.exp(-(d * d) / 0.0016), r = 0.14 + 0.05 * g;
      for (let j = 0; j <= HR; j++) { const a = (j / HR) * Math.PI * 2, x = Math.cos(a), y = Math.sin(a), o = (i * (HR + 1) + j) * 3; const nx = N.x * x + B.x * y, ny = N.y * x + B.y * y, nz = N.z * x + B.z * y;
        hosePos[o] = c.x + nx * r; hosePos[o + 1] = c.y + ny * r; hosePos[o + 2] = c.z + nz * r; hoseNor[o] = nx; hoseNor[o + 1] = ny; hoseNor[o + 2] = nz;
        hoseCol[o] = 0.018 + 1.5 * g; hoseCol[o + 1] = 0.019 + 0.36 * g; hoseCol[o + 2] = 0.023 + 0.03 * g; } }
    for (const n of ["position", "normal", "color"]) hoseGeo.attributes[n].needsUpdate = true;
    chuck.position.copy(hp[hp.length - 1]); chuck.quaternion.setFromUnitVectors(V(0, 1, 0), fr.tangents[HN].clone().negate());
  }

  // ---------- the wheel it fills: tyre deforms on the floor while flat ----------
  const RIM = 3.0, TR = 0.46, wheel = new THREE.Group(); scene.add(wheel);
  const tyreGeo = new THREE.TorusGeometry(RIM + 0.32, TR, 24, 180), tyre0 = tyreGeo.attributes.position.array.slice();
  const tyre = whole(wheel, tyreGeo, phys({ color: 0x17181c, roughness: 0.78 })); tyre.frustumCulled = false;
  { const rg = lathe([[RIM - 0.2, -0.16], [RIM + 0.02, -0.26], [RIM + 0.1, -0.26], [RIM + 0.05, 0], [RIM + 0.1, 0.26], [RIM + 0.02, 0.26], [RIM - 0.2, 0.16], [RIM - 0.2, -0.16]], 128); rg.rotateX(Math.PI / 2); whole(wheel, rg, metal(PAL.steel, 0.22));
    const hub = lathe([[0.001, -0.5], [0.12, -0.5], [0.12, -0.42], [0.36, -0.38], [0.36, -0.3], [0.17, -0.24], [0.17, 0.24], [0.36, 0.3], [0.36, 0.38], [0.12, 0.42], [0.12, 0.5], [0.001, 0.5]], 32); hub.rotateX(Math.PI / 2); whole(wheel, hub, metal(PAL.steel, 0.25));
    const sm = metal(0xd5dae0, 0.25), y = V(0, 1, 0);
    for (let i = 0; i < 32; i++) { const a = (i / 32) * Math.PI * 2, b = a + (i % 4 < 2 ? 1 : -1) * 1.15, z = i % 2 ? 0.34 : -0.34; const p0 = V(Math.cos(b) * 0.31, Math.sin(b) * 0.31, z), p1 = V(Math.cos(a) * (RIM - 0.18), Math.sin(a) * (RIM - 0.18), z * 0.2), d = p1.clone().sub(p0);
      const s = whole(wheel, new THREE.CylinderGeometry(0.018, 0.018, d.length(), 6), sm, p0.clone().addScaledVector(d, 0.5)); s.quaternion.setFromUnitVectors(y, d.normalize()); } }
  const VA = -0.75, valveIn = V(Math.cos(VA) * (RIM - 0.62), Math.sin(VA) * (RIM - 0.62), 0); // tyre valve, lower right inside the rim
  { const s = whole(wheel, new THREE.CylinderGeometry(0.06, 0.06, 0.5, 14), metal(PAL.brass, 0.25), V(Math.cos(VA) * (RIM - 0.4), Math.sin(VA) * (RIM - 0.4), 0)); s.rotation.z = VA + Math.PI / 2; }
  let lastInfl = -1;
  function setTyre(f) { // f 0 flat .. 1 hard; returns the hub height above the floor
    const hubY = lerp(RIM + 0.16, RIM + 0.32 + TR - 0.03, f); if (Math.abs(f - lastInfl) < 1e-4) return hubY; lastInfl = f;
    const a = tyreGeo.attributes.position.array, sag = lerp(0.86, 1, f);
    for (let i = 0; i < a.length; i += 3) { const x0 = tyre0[i], y0 = tyre0[i + 1], r = Math.hypot(x0, y0), rr = RIM + 0.12 + (r - RIM - 0.12) * sag; let x = (x0 / r) * rr, y = (y0 / r) * rr, z = tyre0[i + 2] * sag;
      const under = -hubY - y; if (under > 0) { y = -hubY; z *= 1 + under * 1.1; } a[i] = x; a[i + 1] = y; a[i + 2] = z; }
    tyreGeo.attributes.position.needsUpdate = true; tyreGeo.computeVertexNormals(); return hubY;
  }

  // ---------- sweep sheet, air, arrows ----------
  const sweep = new THREE.Group(); L.add(sweep);
  const sweepFill = new THREE.Mesh(new THREE.PlaneGeometry(5.8, 8.4), hot(PAL.accent, 1.0)); sweep.add(sweepFill);
  const sweepEdge = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.PlaneGeometry(5.8, 8.4)), new THREE.LineBasicMaterial({ color: new THREE.Color(PAL.accent).multiplyScalar(2.4), transparent: true, toneMapped: false })); sweep.add(sweepEdge);
  const AIR = 150, airSeed = []; for (let i = 0; i < AIR; i++) airSeed.push([rnd() * 6.283, Math.sqrt(rnd()), (i + rnd()) / AIR, rnd(), rnd()]);
  for (let i = AIR - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); const s = airSeed[i][2]; airSeed[i][2] = airSeed[j][2]; airSeed[j][2] = s; }
  const dotMat = () => phys({ color: 0xffffff, roughness: 0.25, clearcoat: 0.6 });
  const inst = (n, r) => { const m = new THREE.InstancedMesh(new THREE.SphereGeometry(r, 10, 8), dotMat(), n); m.frustumCulled = false; L.add(m); for (let i = 0; i < n; i++) m.setColorAt(i, new THREE.Color(1, 1, 1)); return m; };
  const air = inst(AIR, 0.048), inN = 30, airIn = inst(inN, 0.045), outN = 34, airOut = inst(outN, 0.05);
  const COOL = new THREE.Color(0.16, 0.52, 0.95), HOT = new THREE.Color(1.5, 0.3, 0.02), colr = new THREE.Color();
  const outPath = new THREE.CatmullRomCurve3([[0, 1.25, 0.05], [0, 0.85, 0.05], [0.08, 0.62, 0.05], [0.5, 0.6, 0.05], [0.74, 0.76, 0.12], [1.0, 0.82, 0.16], [1.4, 0.76, 0.12], [1.6, 0.6, 0.05], [2.0, 0.6, 0.03]].map((a) => V(...a)), false, "centripetal");
  const arrowMat = hot(PAL.accent, 2.0), arrow = new THREE.Group(); L.add(arrow); // points up, tip away from the origin
  { const st = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.055, 1.0, 12), arrowMat); arrow.add(st); const tip = new THREE.Mesh(new THREE.ConeGeometry(0.19, 0.42, 20), arrowMat); tip.position.y = 0.7; arrow.add(tip); }

  // ---------- post ----------
  const rt = new THREE.WebGLRenderTarget(RW, RH, { type: THREE.HalfFloatType, stencilBuffer: true, samples: opts.msaa ?? 4 });
  const composer = new EffectComposer(renderer, rt); composer.setPixelRatio(1); composer.setSize(RW, RH);
  composer.addPass(new RenderPass(scene, camera));
  if (opts.bloom ?? true) composer.addPass(new UnrealBloomPass(new THREE.Vector2(RW, RH), 0.3, 0.5, 1.6));
  composer.addPass(new OutputPass());
  Math.random = realRandom;

  // ---------- story curves ----------
  const tw = (k, t) => ss(T[k][0], T[k][1], t);
  function stroke(t) { // handle height, direction, air pushed out so far (in strokes), valve opening
    let i = 0, done = 0; const step = (j) => STROKE[j + 1][1] - STROKE[j][1];
    while (i < STROKE.length - 2 && t >= STROKE[i + 1][0]) { if (step(i) < 0) done++; i++; }
    const [t0, a] = STROKE[i], [t1, b] = STROKE[i + 1], s = lerp(a, b, ss(t0, t1, t)), dir = Math.sign(b - a);
    const prog = dir < 0 ? clamp((OPEN_AT - s) / OPEN_AT) : 0, open = dir < 0 ? ss(OPEN_AT + 0.03, OPEN_AT - 0.05, s) * 1 : 0;
    return { s, dir, out: done + prog, open: dir < 0 ? clamp((OPEN_AT + 0.03 - s) / 0.08) * (1 - ss(t1 - 0.12, t1, t)) : open };
  }
  const KEYS = [
    [0, [7, 7.5, 43], [0, 5.3, 0], 0.17], [T.explode[0], [6, 7, 36], [0, 5.0, 0], 0.17],
    [T.explode[1], [6, 9.5, 50], [0, 6.5, 0], 0.17], [T.join[0], [5, 9.3, 49], [0, 6.5, 0], 0.17],
    [T.join[1] + 0.2, [5, 6.5, 32], [0, 4.2, 0], 0.17], [T.slowUp[0], [4, 6.6, 31], [0, 4.6, 0], 0.17],
    [T.slowUp[1] - 0.3, [3.6, 7.2, 41], [0, 5.3, 0], 0.17], [T.toLow[0], [3.6, 7.0, 40], [0, 5.3, 0], 0.17],
    [T.toLow[1], [2.4, 4.4, 14.5], [0.15, 1.95, 0], 0.17], [T.toWide[0], [1.8, 3.6, 12], [0.35, 1.5, 0], 0.17],
    [T.toWide[1], [6, 5.5, 42], [0.9, 1.1, -1], 0.14], [T.uncut[0], [5, 5.2, 40], [0.9, 1.1, -1], 0.14],
    [T.uncut[1] + 0.4, [8, 5.5, 45], [0.8, 1.3, -1], 0.12], [DURATION, [9.5, 5.5, 47], [0.8, 1.3, -1], 0.12],
  ];
  let camO = 0.2; const camP = V(0, 0, 0), camL = V(0, 0, 0), a3 = V(0, 0, 0), b3 = V(0, 0, 0);
  function cam(t) {
    let i = 0; while (i < KEYS.length - 2 && t >= KEYS[i + 1][0]) i++;
    const k0 = KEYS[i], k1 = KEYS[i + 1], u = ss(k0[0], k1[0], t);
    camP.lerpVectors(a3.fromArray(k0[1]), b3.fromArray(k1[1]), u); camL.lerpVectors(a3.fromArray(k0[2]), b3.fromArray(k1[2]), u); camO = lerp(k0[3], k1[3], u);
    const d = camP.distanceTo(camL); camP.x += Math.sin(t * 0.33) * 0.05 * d; camP.y += Math.sin(t * 0.27 + 1) * 0.02 * d;
  }
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), zhat = V(0, 0, 1), tmp = V(0, 0, 0), s3 = V(1, 1, 1);
  const put = (mesh, i, p, s) => { m4.compose(p, q.identity(), s3.setScalar(Math.max(1e-4, s))); mesh.setMatrixAt(i, m4); };

  function render(t) {
    const e = tw("explode", t) * (1 - tw("join", t)), ct = tw("cut", t) * (1 - tw("uncut", t)), k = stroke(t), land = tw("land", t), w = tw("wheelIn", t), con = tw("connect", t);
    L.rotation.y = lerp(-0.5 + 0.22 * Math.sin(t * 0.6), -0.34 + 0.06 * Math.sin(t * 0.5), Math.max(ct, land));
    L.position.y = lerp(0.1 * Math.sin(t * 0.9), FLOOR + 0.05, land); L.position.x = -1.5 * land; L.position.z = 1.4 * land;
    for (const n in P) P[n].position.copy(P[n].userData.off).multiplyScalar(e);
    const pistonY = lerp(P_LO, P_HI, k.s); slide.position.y = pistonY; for (const c of moving) c.position.y = pistonY;
    L.updateMatrixWorld(true);
    // cut plane
    const c = lerp(1.35, 0, ct), on = c < 1.33;
    zhat.set(0, 0, 1).applyQuaternion(L.quaternion); plane.normal.copy(zhat).negate(); plane.constant = on ? c + zhat.dot(L.position) : 99;
    capRoot.position.z = c; for (const [sb, sf, cp] of stencilMeshes) sb.visible = sf.visible = cp.visible = on;
    const sw = Math.max(win(T.cut[0] - 0.3, T.cut[1] + 0.35, t, 0.25), win(T.uncut[0] - 0.3, T.uncut[1] + 0.35, t, 0.25));
    sweep.visible = sw > 0.01; sweepFill.material.opacity = 0.18 * sw; sweepEdge.material.opacity = sw; sweep.position.set(0, 3.4, c + 0.012);
    // valve
    const open = k.open, bx = SEAT + 0.24 + 0.22 * open; ball.position.x = bx; spring.position.set(bx + BALL_R * 0.7, CH, 0); spring.scale.x = 1.48 - bx - BALL_R * 0.7;
    // wheel: drops in behind the pump, then fills with each stroke
    const pumped = clamp((k.out - 2) / 3), infl = ss(0, 1, pumped); // two strokes happen before the wheel is there
    const hubY = setTyre(infl); wheel.visible = w > 0.001;
    const drop = 1 - w; wheel.position.set(1.9, FLOOR + hubY + 16 * drop * drop + 0.05 * Math.sin(k.out * Math.PI * 2) * open, -2.4); wheel.rotation.set(0, -0.3, 0);
    wheel.updateMatrixWorld(true);
    const end = wheel.localToWorld(valveIn.clone()); base.updateMatrixWorld(true); base.worldToLocal(end); buildHose(con, end, k.out, open * (t > 9 ? 1 : 0.6));
    // needle: jumps with each push, holds what the tyre keeps
    const psi = clamp(t < T.wheelIn[0] ? (k.dir < 0 ? clamp((1 - k.s) / (1 - OPEN_AT)) * 0.5 : 0) * (1 - ss(11.5, 11.8, t)) : 0.72 * pumped + 0.09 * open);
    needle.rotation.z = -(Math.PI * 0.75 + psi * Math.PI * 1.5) + 0.015 * Math.sin(t * 40) * open;
    // air under the piston: spreads as the handle rises, packs and heats up as it falls, then leaves
    const show = ss(0.6, 1, ct), hBot = FLOOR_Y + 0.06, hTop = pistonY - 0.34, dens = k.dir < 0 ? clamp((1 - k.s) / (1 - OPEN_AT)) : 0, frac = k.dir < 0 ? clamp(k.s / OPEN_AT) : k.s;
    colr.copy(COOL).lerp(HOT, dens * dens);
    for (let i = 0; i < AIR; i++) { const [a, r, u, r3, r4] = airSeed[i], j = 0.03 + 0.03 * dens, rad = r * 0.56;
      tmp.set(Math.cos(a) * rad + Math.sin(t * (3 + 5 * r3) + i) * j, lerp(hBot, Math.max(hBot, hTop), u) + Math.sin(t * (3 + 5 * r4) + i * 2) * j, -Math.abs(Math.sin(a)) * rad * 0.9 + 0.05);
      put(air, i, tmp, show * clamp((frac * AIR - i) / 4) * ss(0, 0.12, hTop - hBot)); air.setColorAt(i, colr); }
    // fresh air slipping past the cup seal on the way up
    const inK = show * (k.dir > 0 ? ss(0, 0.1, k.s) * (1 - ss(0.9, 1, k.s)) : 0);
    for (let i = 0; i < inN; i++) { const u = (t * 0.9 + i / inN) % 1, sd = i % 2 ? 1 : -1; tmp.set(sd * (0.56 + 0.03 * Math.sin(i * 3)) , pistonY + lerp(0.95, -0.75, u), 0.06); put(airIn, i, tmp, inK * Math.sin(u * Math.PI)); airIn.setColorAt(i, COOL); }
    for (let i = 0; i < outN; i++) { const u = (k.out * 2.2 + i / outN) % 1; outPath.getPoint(u, tmp); tmp.y += 0.035 * Math.sin(i * 5); put(airOut, i, tmp, show * open); airOut.setColorAt(i, HOT); }
    for (const m of [air, airIn, airOut]) { m.instanceMatrix.needsUpdate = true; m.instanceColor.needsUpdate = true; }
    // hint arrow beside the rod
    const up = win(T.slowUp[0] - 0.1, T.slowUp[1], t), dn = win(T.slowDown[0] - 0.1, T.slowDown[0] + 1.0, t), ak = Math.max(up, dn); arrow.visible = ak > 0.01;
    if (arrow.visible) { arrow.scale.setScalar(ak); arrow.rotation.z = dn > up ? Math.PI : 0; arrow.position.set(1.15, pistonY + HY - 1.3 + 0.12 * Math.sin(t * 7), 0.2); }
    // floor dressing
    ring.rotation.z = t * 0.08; dots.rotation.z = -t * 0.2; ringLine.scale.setScalar(1 + 0.03 * Math.sin(t * 1.6)); blob.material.uniforms.k.value = 1 - 0.4 * e;
    const pa = dustGeo.attributes.position; for (let i = 0; i < dustN; i++) { const d = dustSeed[i]; pa.setXYZ(i, d[0] + Math.sin(t * d[4] + d[3]) * 0.8, d[1] + ((t * d[4] * 0.4) % 2), d[2] + Math.cos(t * d[4] * 0.7 + d[3]) * 0.6); } pa.needsUpdate = true;
    cam(t); camera.position.copy(camP); camera.lookAt(camL); camera.setViewOffset(W, H, 0, H * camO, W, H); camera.updateProjectionMatrix(); camera.updateMatrixWorld();
    composer.render();
  }
  const ANCH = { rod: [slide, V(0.1, 3.6, 0.05)], piston: [slide, V(0.45, 0, 0.1)], ball: [ball, V(0, 0.1, 0.18)], barrel: [barrel, V(-0.7, 4.3, 0.05)], air: [L, V(0.35, 1.45, 0.15)], gauge: [gauge, V(0, 0.6, 0.15)] };
  function project(name) { const [g, pt] = ANCH[name]; tmp.copy(pt); g.localToWorld(tmp); tmp.project(camera); return { x: (tmp.x * 0.5 + 0.5) * W, y: (-tmp.y * 0.5 + 0.5) * H }; }
  return { render, project, scene, composer };
}
