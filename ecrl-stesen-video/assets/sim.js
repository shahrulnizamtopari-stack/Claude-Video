// 3D ECRL simulation in the MERAH BIRU palette: blue-white train, viaduct, wave-roof station, kampung, town, passengers.
// Metres; the line runs along +x, station centred at x = 0. Every frame is a pure function of time (seek-safe).
import * as T from "./lib/three.module.min.js";
export const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
export const ease = (x) => { x = clamp(x); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
export const eout = (x) => 1 - Math.pow(1 - clamp(x), 3);
const back = (x) => { x = clamp(x); return 1 + 2.4 * Math.pow(x - 1, 3) + 1.4 * Math.pow(x - 1, 2); };
const seed = (s) => () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646;
const RAIL = 10, PLAT = 11.12, TZ = 2.3, CAR = 25, GAP = 25.5, NC = 6, STOP = 30.9;

function canvasTex(w, h, fn, rep) {
  const c = document.createElement("canvas"); c.width = w; c.height = h; fn(c.getContext("2d"), w, h);
  const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; if (rep) { t.wrapS = t.wrapT = T.RepeatWrapping; t.repeat.set(...rep); } return t;
}
// merge [geometry, colour, matrix] into one vertex-coloured geometry
function merge(list) {
  const P = [], N = [], C = [];
  for (const [g0, col, m] of list) { let g = g0.index ? g0.toNonIndexed() : g0.clone(); if (m) g.applyMatrix4(m); if (!g.attributes.normal) g.computeVertexNormals();
    P.push(...g.attributes.position.array); N.push(...g.attributes.normal.array); const c = new T.Color(col); for (let i = 0; i < g.attributes.position.count; i++) C.push(c.r, c.g, c.b); }
  const g = new T.BufferGeometry(); g.setAttribute("position", new T.Float32BufferAttribute(P, 3)); g.setAttribute("normal", new T.Float32BufferAttribute(N, 3)); g.setAttribute("color", new T.Float32BufferAttribute(C, 3)); return g;
}
const M4 = (x, y, z, rx = 0, ry = 0, rz = 0, s = 1) => new T.Matrix4().compose(new T.Vector3(x, y, z), new T.Quaternion().setFromEuler(new T.Euler(rx, ry, rz)), typeof s === "number" ? new T.Vector3(s, s, s) : new T.Vector3(...s));
const box = (w, h, d) => new T.BoxGeometry(w, h, d);

// ---------------- train
const YB = 0.45, YT = 4.15; // body bottom / roof above rail
function livery(kind) { // side elevation, u = 0 at the tail end, 1 at the nose end
  const W = 2048, H = 512, px = (m) => (m / CAR) * W, py = (y) => H - ((y - YB) / (YT - YB)) * H;
  const wins = []; const nose = kind === "nose";
  for (let x = 1.3; x < (nose ? 16.5 : 23); x += 2.3) if (!(Math.abs(x + 0.8 - 5.5) < 1.75 || Math.abs(x + 0.8 - 19.5) < 1.75)) wins.push(x);
  const doors = nose ? [5.5] : [5.5, 19.5];
  const col = canvasTex(W, H, (c) => {
    const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, "#c9d6f5"); g.addColorStop(0.16, "#ffffff"); g.addColorStop(1, "#dfe7fb"); c.fillStyle = g; c.fillRect(0, 0, W, H);
    c.fillStyle = "#2f6bff"; c.beginPath(); c.moveTo(0, H); c.lineTo(0, py(1.32)); // ocean wave along the skirt
    for (let i = 0; i <= 80; i++) { const u = i / 80; const y = 1.3 + 0.16 * Math.sin(u * Math.PI * 2) + (nose ? 0.62 * Math.pow(clamp((u - 0.55) / 0.45), 2) : 0); c.lineTo(u * W, py(y)); } c.lineTo(W, H); c.fill();
    c.fillStyle = "#123a9e"; c.beginPath(); c.moveTo(0, H); c.lineTo(0, py(0.95)); for (let i = 0; i <= 80; i++) c.lineTo((i / 80) * W, py(0.92 + 0.1 * Math.sin((i / 80) * Math.PI * 2 + 0.6))); c.lineTo(W, H); c.fill();
    c.strokeStyle = "rgba(255,255,255,.5)"; c.lineWidth = 3; for (let x = 20; x < W; x += 64) { c.beginPath(); c.arc(x, py(0.83), 14, 0, 7); c.moveTo(x + 32, py(0.83) - 14); c.lineTo(x + 46, py(0.83)); c.lineTo(x + 32, py(0.83) + 14); c.lineTo(x + 18, py(0.83)); c.closePath(); c.stroke(); } // batik band
    c.fillStyle = "#0a1230"; c.fillRect(0, py(3.12), nose ? px(17.6) : W, py(1.98) - py(3.12));
    if (nose) { c.beginPath(); c.moveTo(px(17), py(3.12)); c.lineTo(px(18.6), py(3.75)); c.lineTo(W, py(3.75)); c.lineTo(W, py(1.98)); c.lineTo(px(21.6), py(1.98)); c.lineTo(px(17), py(1.98)); c.fill();
      c.fillStyle = "#1f56e6"; c.font = "italic 900 84px Inter"; c.fillText("ECRL", px(8.6), py(1.5)); }
    for (const d of doors) { c.fillStyle = "#eef3ff"; c.fillRect(px(d - 0.8), py(3.3), px(1.6), py(0.72) - py(3.3)); c.strokeStyle = "#5570b8"; c.lineWidth = 4; c.strokeRect(px(d - 0.8), py(3.3), px(1.6), py(0.72) - py(3.3)); c.beginPath(); c.moveTo(px(d), py(3.3)); c.lineTo(px(d), py(0.72)); c.stroke(); }
    c.fillStyle = "#9fc0ff"; for (const x of wins) c.fillRect(px(x), py(2.96), px(1.62), py(2.1) - py(2.96)); for (const d of doors) for (const s of [-0.62, 0.12]) c.fillRect(px(d + s), py(2.96), px(0.5), py(1.9) - py(2.96));
  });
  const emi = canvasTex(W, H, (c) => { c.fillStyle = "#000"; c.fillRect(0, 0, W, H);
    for (const x of wins) { const g = c.createLinearGradient(0, py(2.96), 0, py(2.1)); g.addColorStop(0, "#f4f8ff"); g.addColorStop(1, "#7fa6f5"); c.fillStyle = g; c.fillRect(px(x), py(2.96), px(1.62), py(2.1) - py(2.96));
      c.fillStyle = "#1b2f66"; for (const k of [0.3, 1.0]) { c.beginPath(); c.arc(px(x + k), py(2.42), 17, 0, 7); c.fill(); c.fillRect(px(x + k) - 24, py(2.33), 48, 40); } }
    c.fillStyle = "#cfe0ff"; for (const d of doors) for (const s of [-0.62, 0.12]) c.fillRect(px(d + s), py(2.96), px(0.5), py(1.9) - py(2.96)); });
  return new T.MeshPhongMaterial({ map: col, emissiveMap: emi, emissive: 0xffffff, emissiveIntensity: 0.95, specular: 0x8896b8, shininess: 60 });
}
function loft(nose) {
  const NS = nose ? 46 : 2, NP = 44, pos = [], uv = [], idx = [], xs = [];
  if (!nose) xs.push(0, CAR); else { xs.push(0, 15.5); for (let i = 1; i <= NS - 2; i++) xs.push(15.5 + 9.5 * (1 - Math.pow(1 - i / (NS - 2), 1.6))); }
  const e = 7;
  xs.forEach((x) => { const k = clamp((x - 16.6) / 8.4), top = nose ? T.MathUtils.lerp(YT, 1.55, Math.pow(k, 2.05)) : YT, w = 1.65 * (nose ? 1 - 0.5 * Math.pow(k, 2.6) - 0.22 * Math.pow(k, 9) : 1), bot = YB + (nose ? 0.18 * Math.pow(k, 3) : 0);
    for (let j = 0; j <= NP; j++) { const a = (j / NP) * Math.PI * 2 - Math.PI / 2, ca = Math.cos(a), sa = Math.sin(a), p = 2 / (e - 4 * k * (nose ? 1 : 0));
      const z = w * Math.sign(ca) * Math.pow(Math.abs(ca), p), y = (top + bot) / 2 + ((top - bot) / 2) * Math.sign(sa) * Math.pow(Math.abs(sa), p); pos.push(x - CAR / 2, y, z); uv.push(x / CAR, (y - YB) / (YT - YB)); } });
  const R = NP + 1; for (let i = 0; i < xs.length - 1; i++) for (let j = 0; j < NP; j++) { const a = i * R + j; idx.push(a, a + R, a + 1, a + 1, a + R, a + R + 1); }
  for (const [i0, flip] of [[0, 1], [xs.length - 1, 0]]) { const c0 = pos.length / 3, x = xs[i0]; let cy = 0; for (let j = 0; j < NP; j++) cy += pos[(i0 * R + j) * 3 + 1] / NP; pos.push(x - CAR / 2, cy, 0); uv.push(x / CAR, (cy - YB) / (YT - YB)); for (let j = 0; j < NP; j++) { const a = i0 * R + j; flip ? idx.push(c0, a, a + 1) : idx.push(c0, a + 1, a); } }
  const g = new T.BufferGeometry(); g.setAttribute("position", new T.Float32BufferAttribute(pos, 3)); g.setAttribute("uv", new T.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals(); return g;
}
const glowTex = () => canvasTex(128, 128, (c) => { const g = c.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, "rgba(255,255,255,1)"); g.addColorStop(0.18, "rgba(210,226,255,.75)"); g.addColorStop(0.5, "rgba(110,155,255,.18)"); g.addColorStop(1, "rgba(60,110,255,0)"); c.fillStyle = g; c.fillRect(0, 0, 128, 128); });
function makeTrain(glow) {
  const g = new T.Group(), mid = loft(false), nose = loft(true), mN = livery("nose"), mM = livery("mid"), dark = new T.MeshPhongMaterial({ vertexColors: true, shininess: 20 });
  const under = merge([-8.3, 8.3].flatMap((x) => [[box(4.2, 0.5, 2.3), 0x1a2342, M4(x, 0.55, 0)], ...[-1.25, 1.25].flatMap((d) => [-0.85, 0.85].map((z) => [new T.CylinderGeometry(0.44, 0.44, 0.14, 18), 0x6f7ea8, M4(x + d, 0.44, z, Math.PI / 2)]))]).concat([[box(6, 0.55, 2.4), 0x16203f, M4(0, 0.6, 0)], [box(9, 0.32, 1.9), 0xb9c6e8, M4(0, 4.22, 0)], [box(0.6, 2.7, 2.5), 0x0b1126, M4(-CAR / 2 - 0.1, 2.3, 0)]]));
  const panto = merge([[box(1.9, 0.07, 0.07), 0x9aa9d6, M4(-0.55, 0.45, 0, 0, 0, 0.62)], [box(1.7, 0.07, 0.07), 0x9aa9d6, M4(-0.55, 1.3, 0, 0, 0, -0.62)], [box(0.12, 0.06, 1.7), 0xffffff, M4(0.15, 1.78, 0)]]);
  for (let i = 0; i < NC; i++) { const c = new T.Group(), end = i === 0 || i === NC - 1; const b = new T.Mesh(end ? nose : mid, end ? mN : mM); b.castShadow = true; c.add(b); const u = new T.Mesh(under, dark); u.castShadow = true; c.add(u);
    if (i === 1 || i === 4) { const p = new T.Mesh(panto, dark); p.position.set(3, 4.3, 0); c.add(p); }
    if (i === NC - 1) c.rotation.y = Math.PI; c.position.x = -CAR / 2 - i * GAP; g.add(c); }
  const head = new T.Group(); for (const z of [-0.62, 0.62]) { const l = new T.Mesh(new T.SphereGeometry(0.15, 14, 10), new T.MeshBasicMaterial({ color: 0xffffff })); l.scale.set(1.2, 0.7, 1.5); l.position.set(-1.1, 1.62, z * 1.05); head.add(l);
    const s = new T.Sprite(new T.SpriteMaterial({ map: glow, blending: T.AdditiveBlending, depthWrite: false, transparent: true, opacity: 0.8 })); s.scale.setScalar(2.3); s.position.set(-0.7, 1.62, z * 1.05); head.add(s); } g.add(head);
  // hero door on car 2 (+z side, car x = +7): lit doorway + two sliding leaves
  const hero = g.children[1], inside = canvasTex(256, 512, (c, W, H) => { const q = c.createLinearGradient(0, 0, 0, H); q.addColorStop(0, "#ffffff"); q.addColorStop(0.55, "#b8cffc"); q.addColorStop(1, "#5e80cf"); c.fillStyle = q; c.fillRect(0, 0, W, H); c.fillStyle = "#2a4fae"; c.fillRect(0, 300, 70, 130); c.fillRect(0, 210, 26, 130); c.fillRect(190, 300, 70, 130); c.fillRect(232, 210, 26, 130); c.fillStyle = "#fff"; c.fillRect(124, 0, 7, H); c.fillStyle = "#26428c"; c.fillRect(0, 440, W, 72); });
  const way = new T.Mesh(new T.PlaneGeometry(1.6, 2.5), new T.MeshBasicMaterial({ map: inside })); way.position.set(7, 2.35, 1.665); hero.add(way);
  const leafT = canvasTex(128, 400, (c) => { c.fillStyle = "#f3f6ff"; c.fillRect(0, 0, 128, 400); c.fillStyle = "#2f6bff"; c.fillRect(0, 330, 128, 70); c.fillStyle = "#0d1738"; c.fillRect(18, 40, 92, 190); c.fillStyle = "#7da2ef"; c.fillRect(26, 48, 76, 174); });
  const leaves = [-1, 1].map((s) => { const m = new T.Mesh(box(0.79, 2.5, 0.05), new T.MeshPhongMaterial({ map: leafT, shininess: 60 })); m.position.set(7 + s * 0.4, 2.35, 1.71); hero.add(m); return [m, s]; });
  g.userData.door = (k) => leaves.forEach(([m, s]) => (m.position.x = 7 + s * (0.4 + 0.76 * k)));
  g.position.set(0, RAIL, TZ); return g;
}

// ---------------- people
function person(shirt, { bag = 0xe5484d, scarf = 0, skin = 0xd9a583, pants = 0x1a2550, phone = 0 } = {}) {
  const m = (c, e = 0) => new T.MeshPhongMaterial({ color: c, shininess: 12, emissive: e }), g = new T.Group(), up = new T.Group(); g.add(up);
  const add = (p, geo, mat, x, y, z) => { const o = new T.Mesh(geo, mat); o.position.set(x, y, z); o.castShadow = true; p.add(o); return o; };
  const legs = [-0.11, 0.11].map((x) => { const L = new T.Group(); L.position.set(x, 0.84, 0); add(L, new T.CapsuleGeometry(0.095, 0.6, 4, 12), m(pants), 0, -0.4, 0); const s = add(L, new T.CapsuleGeometry(0.075, 0.14, 4, 10), m(0xf2f5ff), 0, -0.79, 0.06); s.rotation.x = Math.PI / 2; g.add(L); return L; });
  const torso = add(up, new T.CapsuleGeometry(0.21, 0.36, 6, 18), m(shirt), 0, 1.13, 0); torso.scale.set(1.08, 1, 0.74);
  const arms = [-1, 1].map((s) => { const A = new T.Group(); A.position.set(0.27 * s, 1.36, 0); A.rotation.z = 0.1 * s; add(A, new T.CapsuleGeometry(0.062, 0.2, 4, 10), m(shirt), 0, -0.13, 0); const f = new T.Group(); f.position.y = -0.27; add(f, new T.CapsuleGeometry(0.05, 0.22, 4, 10), m(skin), 0, -0.13, 0); A.add(f); up.add(A); return [A, f]; });
  const head = new T.Group(); head.position.y = 1.66; head.scale.setScalar(1.28); up.add(head); add(up, new T.CylinderGeometry(0.065, 0.075, 0.12, 12), m(skin), 0, 1.47, 0);
  const sk = add(head, new T.SphereGeometry(0.158, 24, 18), m(skin), 0, 0.03, 0); sk.scale.set(0.95, 1.13, 0.98);
  if (scarf) { const h = add(head, new T.SphereGeometry(0.188, 24, 18), m(scarf), 0, 0.035, -0.055); h.scale.set(1.0, 1.16, 0.96); const s = add(up, new T.ConeGeometry(0.29, 0.36, 22), m(scarf), 0, 1.38, 0); s.scale.z = 0.85; }
  else { const h = add(head, new T.SphereGeometry(0.172, 24, 14, 0, Math.PI * 2, 0, Math.PI * 0.52), m(0x0d1022), 0, 0.055, -0.018); h.scale.set(1, 1.12, 1.03); h.rotation.x = -0.36; const fr = add(head, new T.SphereGeometry(0.1, 16, 10), m(0x0d1022), -0.045, 0.15, 0.075); fr.scale.set(1.25, 0.5, 0.75); }
  for (const s of [-1, 1]) add(head, new T.SphereGeometry(0.019, 8, 8), new T.MeshBasicMaterial({ color: 0x0a0f1f }), s * 0.057, 0.035, 0.148);
  let sc = null; if (bag) { sc = new T.Group(); add(sc, box(0.36, 0.56, 0.24), m(bag), 0, 0.36, 0); add(sc, box(0.38, 0.05, 0.26), m(0xffffff), 0, 0.36, 0); for (const x of [-0.1, 0.1]) add(sc, box(0.02, 0.36, 0.02), m(0xc6d2f2), x, 0.8, -0.08); add(sc, box(0.22, 0.03, 0.03), m(0xffffff), 0, 0.98, -0.08); sc.position.set(0.46, 0, 0.02); g.add(sc); }
  if (phone) { arms[0][0].rotation.x = -0.5; arms[0][1].rotation.x = -1.35; const p = add(arms[0][1], box(0.09, 0.02, 0.17), new T.MeshBasicMaterial({ color: 0xbcd4ff }), 0, -0.3, 0.03); p.castShadow = false; head.rotation.x = 0.32; }
  g.userData = { legs, arms, head, sc, up }; return g;
}
function walk(p, ph, amp) { const u = p.userData, s = Math.sin(ph); u.legs[0].rotation.x = s * 0.55 * amp; u.legs[1].rotation.x = -s * 0.55 * amp; u.arms[0][0].rotation.x = -s * 0.5 * amp; u.arms[0][1].rotation.x = -0.25 * amp; u.up.position.y = Math.abs(Math.cos(ph)) * 0.035 * amp; }

// ---------------- world
export function createSim(canvas, { W, H, scale = 1 }) {
  const R = new T.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true }); R.setPixelRatio(scale); R.setSize(W, H, false); R.shadowMap.enabled = true; R.shadowMap.type = T.PCFShadowMap; R.toneMapping = T.ACESFilmicToneMapping; R.toneMappingExposure = 1.18; R.setClearColor(0, 0);
  const cam = new T.PerspectiveCamera(50, W / H, 0.2, 2600), glow = glowTex(), rnd = seed(11);
  const sky = canvasTex(8, 512, (c) => { const g = c.createLinearGradient(0, 0, 0, 512); g.addColorStop(0, "#04060f"); g.addColorStop(0.3, "#0a1022"); g.addColorStop(0.44, "#1a2a52"); g.addColorStop(0.5, "#5673b4"); g.addColorStop(0.53, "#1c2b52"); g.addColorStop(1, "#0a1022"); c.fillStyle = g; c.fillRect(0, 0, 8, 512); });
  const S = new T.Scene(); S.fog = new T.Fog(0x1a2747, 60, 620);
  const dome = new T.Mesh(new T.SphereGeometry(1500, 32, 24), new T.MeshBasicMaterial({ map: sky, side: T.BackSide, fog: false, depthWrite: false })); S.add(dome);
  S.add(new T.HemisphereLight(0xc3d2f2, 0x1b2238, 1.35)); const sun = new T.DirectionalLight(0xf4f7ff, 2.5); sun.castShadow = true; sun.shadow.mapSize.set(1536, 1536); sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.05; S.add(sun, sun.target);
  const vc = new T.MeshLambertMaterial({ vertexColors: true }), vp = new T.MeshPhongMaterial({ vertexColors: true, shininess: 40 });
  const mesh = (list, mat = vc, sh = 1) => { const m = new T.Mesh(merge(list), mat); m.castShadow = m.receiveShadow = !!sh; S.add(m); return m; };
  const inst = (list, spots, mat = vc) => { const m = new T.InstancedMesh(merge(list), mat, spots.length); spots.forEach((s, i) => m.setMatrixAt(i, s)); m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false; S.add(m); return m; };
  const gT = canvasTex(1024, 1024, (c) => { c.fillStyle = "#222c46"; c.fillRect(0, 0, 1024, 1024); const r = seed(5); for (let i = 0; i < 150; i++) { c.fillStyle = ["#2b3857", "#1b243c", "#33436899", "#182036"][i % 4]; c.save(); c.translate(r() * 1024, r() * 1024); c.rotate(0.25); c.fillRect(-60, -30, 50 + r() * 130, 30 + r() * 70); c.restore(); } for (let i = 0; i < 5000; i++) { c.fillStyle = `rgba(${r() < 0.5 ? "90,130,220" : "6,12,34"},.14)`; c.fillRect(r() * 1024, r() * 1024, 3, 3); } }, [16, 16]);
  const ground = new T.Mesh(new T.PlaneGeometry(4200, 4200), new T.MeshLambertMaterial({ map: gT })); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; S.add(ground);
  // viaduct
  const X0 = -1300, X1 = 700, LEN = X1 - X0, XC = (X0 + X1) / 2;
  mesh([[box(LEN, 1.1, 10.4), 0x99a3bd, M4(XC, 9.05, 0)], [box(LEN, 0.9, 0.25), 0xc4ccdf, M4(XC, 10.0, 5.1)], [box(LEN, 0.9, 0.25), 0xc4ccdf, M4(XC, 10.0, -5.1)], [box(LEN, 0.25, 3), 0x353d55, M4(XC, 9.68, TZ)], [box(LEN, 0.25, 3), 0x353d55, M4(XC, 9.68, -TZ)],
    ...[-1, 1].flatMap((s) => [-0.72, 0.72].map((d) => [box(LEN, 0.16, 0.09), 0xdfe8ff, M4(XC, RAIL - 0.08, s * TZ + d)]))], vp);
  const sp = []; for (let x = X0; x < X1; x += 32) sp.push(M4(x, 0, 0)); inst([[box(3, 8.6, 3.4), 0x858fab, M4(0, 4.2, 0)], [box(3.4, 1.2, 8.4), 0x949eb9, M4(0, 8.1, 0)]], sp);
  const sl = []; for (let x = -420; x < 160; x += 1.3) sl.push(M4(x, 9.84, TZ)); inst([[box(0.3, 0.12, 2.5), 0x7f8db6]], sl).castShadow = false;
  const ma = []; for (let x = X0 + 8; x < X1; x += 48) if (Math.abs(x) > 82) ma.push(M4(x, 0, 0)); inst([-1, 1].flatMap((s) => [[box(0.28, 8, 0.28), 0x91a1cf, M4(0, 13.4, s * 4.75)], [box(0.12, 0.12, 2.9), 0x91a1cf, M4(0, 16.4, s * 3.4)], [box(0.1, 0.1, 2.3), 0x91a1cf, M4(0, 15.8, s * 3.6, 0.28 * s)]]), ma);
  mesh([-1, 1].flatMap((s) => [[box(LEN, 0.035, 0.035), 0x9db0e6, M4(XC, 16.1, s * TZ)], [box(LEN, 0.03, 0.03), 0x7f93cc, M4(XC, 17.1, s * TZ)]]), vc, 0);
  // hills
  const hl = []; for (let i = 0; i < 46; i++) { const s = i % 2 ? 1 : -1; hl.push(M4(X0 + rnd() * (LEN + 500), -8, s * (430 + rnd() * 380), 0, rnd() * 3, 0, [130 + rnd() * 170, 34 + rnd() * 62, 90 + rnd() * 110])); } const hills = inst([[new T.IcosahedronGeometry(1, 4), 0x27355a]], hl); hills.castShadow = false;
  // ---- station
  const st = new T.Group(); S.add(st);
  const add = (list, mat = vp, sh = 1) => { const m = new T.Mesh(merge(list), mat); m.castShadow = m.receiveShadow = !!sh; st.add(m); return m; };
  const PL = 176; add([-1, 1].flatMap((s) => [[box(PL, 1.6, 6.6), 0xb9c2d8, M4(0, PLAT - 0.8, s * 7.4)], [box(PL, 0.03, 0.22), 0xffffff, M4(0, PLAT + 0.02, s * 4.7)], [box(PL, 0.03, 0.4), 0x2f6bff, M4(0, PLAT + 0.02, s * 5.3)]]));
  const WR = 21, SEG = 64, RL = 132, ry = (z, x) => 19.6 + 2.6 * Math.cos((z / WR) * Math.PI * 1.55) + 2.2 * Math.pow(Math.abs(x) / (RL / 2), 2.4) - 0.7 * Math.abs(z / WR); // wave across, boat prow along
  { const p = [], ix = [], n = 40; for (let i = 0; i <= n; i++) for (let j = 0; j <= SEG; j++) { const x = (i / n - 0.5) * RL, z = (j / SEG - 0.5) * 2 * WR; p.push(x, ry(z, x), z); } for (let i = 0; i < n; i++) for (let j = 0; j < SEG; j++) { const a = i * (SEG + 1) + j; ix.push(a, a + 1, a + SEG + 1, a + 1, a + SEG + 2, a + SEG + 1); }
    const g = new T.BufferGeometry(); g.setAttribute("position", new T.Float32BufferAttribute(p, 3)); g.setIndex(ix); g.computeVertexNormals(); const m = new T.Mesh(g, new T.MeshPhongMaterial({ color: 0xe8efff, side: T.DoubleSide, shininess: 4, specular: 0x222222, emissive: 0x39435c })); m.castShadow = true; st.add(m);
    const edge = []; for (const s of [-1, 1]) for (let i = 0; i < n; i++) { const xa = (i / n - 0.5) * RL, xb = ((i + 1) / n - 0.5) * RL, ya = ry(WR, xa), yb = ry(WR, xb); edge.push([box(Math.hypot(xb - xa, yb - ya) + 0.05, 0.5, 0.5), 0x5b8cff, M4((xa + xb) / 2, (ya + yb) / 2, s * WR, 0, 0, Math.atan2(yb - ya, xb - xa))]); }
    for (const s of [-1, 1]) for (let j = 0; j < SEG; j++) { const za = (j / SEG - 0.5) * 2 * WR, zb = ((j + 1) / SEG - 0.5) * 2 * WR, x = (s * RL) / 2, ya = ry(za, x), yb = ry(zb, x); edge.push([box(0.5, 0.5, Math.hypot(zb - za, yb - ya) + 0.05), 0x5b8cff, M4(x, (ya + yb) / 2, (za + zb) / 2, -Math.atan2(yb - ya, zb - za))]); }
    st.add(new T.Mesh(merge(edge), new T.MeshBasicMaterial({ vertexColors: true, toneMapped: false }))); }
  const cl = []; for (let x = -60; x <= 60; x += 15) if (Math.abs(x) > 4) for (const s of [-1, 1]) { cl.push([new T.CylinderGeometry(0.28, 0.28, 7.0, 14), 0xdfe8ff, M4(x, 14.4, s * 9.6)]); cl.push([box(0.3, 2.6, 0.3), 0xdfe8ff, M4(x, 17.1, s * 10.4, 0.7 * s)]); } add(cl);
  const strips = []; for (let x = -57; x <= 57; x += 6) for (const s of [-1, 1]) strips.push([box(3.6, 0.1, 0.24), 0xffffff, M4(x, 16.9, s * 7.2)]); st.add(new T.Mesh(merge(strips), new T.MeshBasicMaterial({ vertexColors: true })));
  // concourse with glass front
  add([[box(110, 8.4, 30), 0x909bb8, M4(0, 4.2, 0)], [box(118, 0.7, 37), 0xdfe8ff, M4(0, 8.9, 0)], [box(40, 0.6, 10), 0xe8efff, M4(0, 6.4, 21)], ...[-17, -6, 6, 17].map((x) => [new T.CylinderGeometry(0.35, 0.35, 6.2, 14), 0xffffff, M4(x, 3.1, 25)]), [box(130, 0.25, 16), 0x6f7892, M4(0, 0.12, 23)]]);
  const fac = canvasTex(1024, 128, (c) => { c.fillStyle = "#0f1f52"; c.fillRect(0, 0, 1024, 128); for (let i = 0; i < 44; i++) { const g = c.createLinearGradient(0, 0, 0, 128); g.addColorStop(0, "#f1f6ff"); g.addColorStop(1, "#6f98ee"); c.fillStyle = g; c.fillRect(i * 23.27 + 2, 10, 19, 108); } });
  for (const s of [-1, 1]) { const f = new T.Mesh(new T.PlaneGeometry(104, 6.6), new T.MeshBasicMaterial({ map: fac, color: 0xb9ccff })); f.position.set(0, 3.9, s * 15.06); if (s < 0) f.rotation.y = Math.PI; st.add(f); }
  const sign = (w, h, W2, H2, bg, fg, lines, bd) => new T.MeshBasicMaterial({ toneMapped: false, map: canvasTex(W2, H2, (c) => { c.fillStyle = bg; c.fillRect(0, 0, W2, H2); c.strokeStyle = bd; c.lineWidth = 14; c.strokeRect(14, 14, W2 - 28, H2 - 28); c.fillStyle = fg; c.textAlign = "center"; c.textBaseline = "middle"; for (const [t, y, f, sp] of lines) { c.font = `900 ${f}px Inter`; c.letterSpacing = (sp || 0) + "px"; c.fillText(t, W2 / 2, y); } }) });
  const big = new T.Mesh(new T.PlaneGeometry(36, 3.4), sign(36, 3.4, 2048, 193, "#0b1a4a", "#fff", [["STESEN KUALA TERENGGANU", 100, 118, 6]], "#5b8cff")); big.position.set(0, 8.6, 26.1); st.add(big);
  const flip = new T.Group(); flip.scale.setScalar(0.8); flip.position.set(0, PLAT + 3.35, 5.7); const fm = [sign(4, 1.3, 1024, 340, "#1d56ea", "#fff", [["STESEN", 86, 54, 18], ["KUALA TERENGGANU", 204, 86, -2]], "#fff"), sign(4, 1.3, 1024, 340, "#e5484d", "#fff", [["SEBENARNYA DI", 82, 54, 14], ["MARANG", 212, 158, 4]], "#fff")];
  fm.forEach((m, i) => { const p = new T.Mesh(new T.PlaneGeometry(4.0, 1.33), m); p.position.z = i ? -0.05 : 0.05; if (i) p.rotation.x = Math.PI; flip.add(p); }); flip.add(new T.Mesh(box(4.06, 1.39, 0.08), new T.MeshPhongMaterial({ color: 0xffffff }))); st.add(flip);
  const posts = add([-1, 1].map((s) => [box(0.08, 4.0, 0.08), 0xe8efff, M4(s * 1.74, PLAT + 2.0, 5.7)]).concat([[box(3.56, 0.08, 0.08), 0xe8efff, M4(0, PLAT + 4.0, 5.7)]]));
  // road and lamps in front
  mesh([[box(900, 0.1, 9), 0x141825, M4(0, 0.06, 40)], ...Array.from({ length: 60 }, (_, i) => [box(4, 0.03, 0.2), 0xc8d6ff, M4(-300 + i * 10, 0.13, 40)]), [box(900, 0.22, 0.5), 0x8b9bca, M4(0, 0.1, 35.3)]], vc);
  const lampX = [-40, -20, 20, 40]; mesh(lampX.flatMap((x) => [[new T.CylinderGeometry(0.1, 0.13, 7, 10), 0x9fb0dc, M4(x, 3.5, 34.4)], [box(0.12, 0.12, 2.2), 0x9fb0dc, M4(x, 7, 35.4)]])); lampX.forEach((x) => { const s = new T.Sprite(new T.SpriteMaterial({ map: glow, blending: T.AdditiveBlending, depthWrite: false, opacity: 0.9 })); s.scale.setScalar(4); s.position.set(x, 6.9, 36.3); S.add(s); });
  // ---- palms, houses, town
  const leaf = (a) => { const g = new T.PlaneGeometry(3.6, 0.75, 6, 1), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i) + 1.8; p.setXYZ(i, x, 0.55 * Math.sin(x * 0.8) - 0.16 * x * x * 0.8, p.getY(i) * (1 - x / 4.2)); } g.computeVertexNormals(); return [g, a % 2 ? 0x4a68b0 : 0x34508f, M4(0, 7, 0, 0, (a / 9) * Math.PI * 2, 0)]; };
  const palm = [[new T.CylinderGeometry(0.13, 0.24, 7, 7), 0x56607c, M4(0, 3.5, 0)], ...Array.from({ length: 9 }, (_, a) => leaf(a))];
  const pMat = new T.MeshLambertMaterial({ vertexColors: true, side: T.DoubleSide }), pm = [], clear = (x, z) => Math.abs(z) < 13 || (Math.abs(x) < 84 && Math.abs(z) < 34) || Math.abs(z - 40) < 7;
  while (pm.length < 1150) { const x = -1040 + rnd() * 1430, z = (rnd() < 0.5 ? -1 : 1) * (14 + Math.pow(rnd(), 1.5) * 240); if (!clear(x, z)) pm.push(M4(x, 0, z, (rnd() - 0.5) * 0.2, rnd() * 6, (rnd() - 0.5) * 0.2, 0.75 + rnd() * 0.75)); }
  const palms = inst(palm, pm, pMat);
  const roof = (w, h, d) => { const s = new T.Shape([new T.Vector2(-w / 2, 0), new T.Vector2(w / 2, 0), new T.Vector2(0, h)]), g = new T.ExtrudeGeometry(s, { depth: d, bevelEnabled: false }); g.translate(0, 0, -d / 2); return g; };
  const house = [[box(6.4, 2.8, 8), 0xd3dbee, M4(0, 3, 0)], [roof(8.4, 2.9, 9.6), 0x3056b8, M4(0, 4.4, 0)], ...[-2.8, 2.8].flatMap((x) => [-3.4, 3.4].map((z) => [box(0.35, 1.7, 0.35), 0x8b9bca, M4(x, 0.85, z)])), [box(1.6, 1.6, 0.4), 0x8b9bca, M4(0, 0.8, 4.4)]], lit = [-1.7, 1.7].flatMap((x) => [-1, 1].map((s) => [box(1.3, 1.2, 0.06), 0xffffff, M4(x, 3.2, s * 4.02)])).concat([-2, 1.4].flatMap((z) => [-1, 1].map((s) => [box(0.06, 1.2, 1.3), 0xdbe7ff, M4(s * 3.22, 3.2, z)])));
  const hs = [], kr = seed(23); for (let i = 0; i < 400 && hs.length < 46; i++) { const x = -150 + kr() * 300, z = (kr() < 0.62 ? 1 : -1) * (30 + kr() * 115); if (clear(x, z) || hs.some((h) => Math.hypot(h[0] - x, h[1] - z) < 15)) continue; hs.push([x, z, kr() * 6.28]); }
  for (let i = 0; i < 500 && hs.length < 88; i++) { const x = -960 + kr() * 640, z = (kr() < 0.8 ? -1 : 1) * (22 + Math.pow(kr(), 1.3) * 150); if (z > 0 && z < 60) continue; if (hs.some((h) => Math.hypot(h[0] - x, h[1] - z) < 15)) continue; hs.push([x, z, kr() * 6.28]); }
  const hM = hs.map(([x, z, a]) => M4(x, 0, z, 0, a)), homes = inst(house, hM), homeL = inst(lit, hM, new T.MeshBasicMaterial({ vertexColors: true })); homeL.castShadow = homeL.receiveShadow = false;
  // town: towers + shop blocks, each grows from the ground (solid for "dekat bandar", glowing plan for "harapan")
  const wT = canvasTex(256, 512, (c) => { c.fillStyle = "#8f9cbd"; c.fillRect(0, 0, 256, 512); const r = seed(8); for (let y = 0; y < 16; y++) for (let x = 0; x < 8; x++) { c.fillStyle = r() < 0.7 ? "#1c2a55" : "#f4f8ff"; c.fillRect(x * 32 + 5, y * 32 + 7, 22, 19); } }), wE = canvasTex(256, 512, (c) => { c.fillStyle = "#000"; c.fillRect(0, 0, 256, 512); const r = seed(8); for (let y = 0; y < 16; y++) for (let x = 0; x < 8; x++) { c.fillStyle = r() < 0.7 ? "#000" : "#cfe0ff"; c.fillRect(x * 32 + 5, y * 32 + 7, 22, 19); } });
  const tMat = new T.MeshPhongMaterial({ map: wT, emissiveMap: wE, emissive: 0xffffff, emissiveIntensity: 0.9 }), town = new T.Group(), plan = new T.Group(); S.add(town, plan); const tr = seed(41), tw = [];
  for (let i = 0; i < 700 && tw.length < 64; i++) { const x = -150 + tr() * 300, z = (tr() < 0.62 ? 1 : -1) * (48 + tr() * 110), w = 11 + tr() * 9, d = 11 + tr() * 9; if (Math.abs(z - 40) < 9 + d / 2 || tw.some((b) => Math.hypot(b.x - x, b.z - z) < 21)) continue; const far = clamp((Math.abs(z) - 46) / 70); tw.push({ x, z, w, d, h: (z > 0 ? 8 + 5 * far : 18) + tr() * tr() * (z > 0 ? 10 : 62) }); }
  const pMatB = new T.MeshBasicMaterial({ color: 0x2f6bff, transparent: true, opacity: 0.42, depthWrite: false }), pMatE = new T.LineBasicMaterial({ color: 0xe6efff });
  const bs = tw.map((b) => { const g = box(b.w, b.h, b.d); g.translate(0, b.h / 2, 0); const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * Math.max(1, Math.round(b.w / 10)) * 0.5, uv.getY(i) * (b.h / 46)); const m = new T.Mesh(g, tMat); m.position.set(b.x, 0, b.z); m.castShadow = m.receiveShadow = true; town.add(m); const q = new T.Group(); q.position.copy(m.position); q.add(new T.Mesh(g, pMatB), new T.LineSegments(new T.EdgesGeometry(g), pMatE)); plan.add(q); return { m, q, r: Math.hypot(b.x, b.z) }; }); wT.wrapS = wT.wrapT = wE.wrapS = wE.wrapT = T.RepeatWrapping;
  // ---- actors
  const train = makeTrain(glow); S.add(train);
  const hero = person(0x2f6bff, { bag: 0xe5484d }); S.add(hero); const hl2 = new T.PointLight(0xdfe9ff, 26, 16, 1.8); hl2.position.set(1.5, PLAT + 4, 9); S.add(hl2);
  const crowd = new T.Group(); S.add(crowd); const CW = [[-2.5, 31.6, 0.35, 0x2f6bff, { bag: 0xe5484d, phone: 1 }], [-0.9, 30.4, -0.1, 0xf1f5ff, { bag: 0x2f6bff, scarf: 0x2f6bff }], [0.75, 31.9, -0.3, 0xc93c45, { bag: 0xffffff, phone: 1, pants: 0x0d1430 }], [2.25, 30.5, 0.1, 0xe8edff, { bag: 0x8a93ad, pants: 0x2a3b78 }], [-4.0, 29.8, 0.25, 0x5b6582, { bag: 0x2f6bff, scarf: 0xf3f6ff }], [3.75, 31.3, -0.5, 0x2f6bff, { bag: 0, phone: 1, skin: 0xc28d6a }], [5.2, 29.7, -0.2, 0xffffff, { bag: 0xe5484d, scarf: 0xc93c45 }]];
  const cp = CW.map(([x, z, a, s, o]) => { const p = person(s, o); p.position.set(x, 0.24, z); p.rotation.y = a; crowd.add(p); return p; });
  const cl2 = new T.PointLight(0xdfe9ff, 60, 26, 1.7); cl2.position.set(0, 6.5, 35); crowd.add(cl2);

  // ---- table model: eight stops, two removed
  const TB = new T.Scene(); TB.background = null; TB.add(new T.HemisphereLight(0xa9c2ff, 0x0b1330, 1.5)); const ts = new T.DirectionalLight(0xffffff, 2.4); ts.position.set(6, 16, 9); ts.castShadow = true; ts.shadow.mapSize.set(1024, 1024); Object.assign(ts.shadow.camera, { left: -12, right: 12, top: 16, bottom: -16 }); TB.add(ts);
  const cv = new T.CatmullRomCurve3([[-4.4, 12], [-3.0, 8.6], [2.6, 6.6], [3.0, 3.4], [-2.4, 1.2], [-3.0, -2.2], [2.0, -4.6], [3.2, -7.8], [-0.6, -11]].map(([x, z]) => new T.Vector3(x, 0, z)));
  { const tub = (r, y, c, o) => { const m = new T.Mesh(new T.TubeGeometry(cv, 220, r, 8), new T.MeshBasicMaterial({ color: c, color: c })); m.position.y = y; m.scale.y = 0.4; return m; }; TB.add(tub(0.42, 0.02, 0x16285c, 1), tub(0.13, 0.24, 0x5b8cff, 1)); const fl = new T.Mesh(new T.PlaneGeometry(60, 60), new T.ShadowMaterial({ opacity: 0.5 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; TB.add(fl); const gr = new T.GridHelper(60, 60, 0x2a4690, 0x16265a); gr.position.y = -0.02; TB.add(gr); }
  const num = (n, red) => canvasTex(160, 160, (c) => { c.fillStyle = red ? "#e5484d" : "#2f6bff"; c.beginPath(); c.arc(80, 80, 70, 0, 7); c.fill(); c.strokeStyle = "#fff"; c.lineWidth = 9; c.stroke(); c.fillStyle = "#fff"; c.font = "900 88px Inter"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(n, 80, 85); });
  const wave = (() => { const p = [], ix = []; for (let i = 0; i <= 8; i++) for (let j = 0; j <= 20; j++) { const x = (i / 8 - 0.5) * 2.7, z = (j / 20 - 0.5) * 2; p.push(x, 0.98 + 0.2 * Math.cos(z * 4.6) + 0.12 * x * x * 0.5, z); } for (let i = 0; i < 8; i++) for (let j = 0; j < 20; j++) { const a = i * 21 + j; ix.push(a, a + 1, a + 21, a + 1, a + 22, a + 21); } const g = new T.BufferGeometry(); g.setAttribute("position", new T.Float32BufferAttribute(p, 3)); g.setIndex(ix); g.computeVertexNormals(); return g; })();
  const CUTS = [2, 5], stops = Array.from({ length: 8 }, (_, i) => { const u = 0.1 + i * 0.108, p = cv.getPointAt(u), tn = cv.getTangentAt(u), g = new T.Group(); g.position.copy(p); g.rotation.y = Math.atan2(-tn.z, tn.x); const wall = new T.MeshPhongMaterial({ color: 0xdfe8ff, emissive: 0x1a3272 }), rf = new T.MeshPhongMaterial({ color: 0xffffff, side: T.DoubleSide, emissive: 0x21418f });
    const b = new T.Mesh(box(2.4, 0.7, 1.5), wall); b.position.y = 0.38; const r = new T.Mesh(wave, rf); for (const m of [b, r]) { m.castShadow = true; g.add(m); } const w = new T.Mesh(box(2.0, 0.34, 1.54), new T.MeshBasicMaterial({ color: 0x9fc0ff })); w.position.y = 0.4; g.add(w);
    const cut = CUTS.indexOf(i), nn = i - CUTS.filter((c) => c < i).length + 1, tA = num(i + 1), tB = cut >= 0 ? num("✕", 1) : num(nn), sp2 = new T.Sprite(new T.SpriteMaterial({ map: tA, depthTest: false })); sp2.renderOrder = 5; sp2.scale.setScalar(1.6); sp2.position.y = 2.35; g.add(sp2); TB.add(g); return { g, sp2, tA, tB, cut, wall, rf, w, y0: g.rotation.y, u }; });
  const mini = [0, 1, 2, 3, 4].map((i) => { const m = new T.Mesh(box(0.92, 0.42, 0.42), new T.MeshPhongMaterial({ color: i % 2 ? 0xffffff : 0xe8efff, emissive: 0x3a5fc0 })); m.castShadow = true; const s = new T.Mesh(box(0.93, 0.12, 0.43), new T.MeshBasicMaterial({ color: 0x2f6bff })); s.position.y = -0.12; m.add(s); TB.add(m); return m; });

  const v = new T.Vector3();
  function view(keys, t) { let i = 0; while (i < keys.length - 2 && t > keys[i + 1][0]) i++; const A = keys[i], B = keys[i + 1], q = clamp((t - A[0]) / (B[0] - A[0])), u = B[8] === "l" ? q : ease(q), L = (k) => A[k] + (B[k] - A[k]) * u;
    cam.position.set(L(1), L(2), L(3)); v.set(L(4), L(5), L(6)); cam.fov = L(7); cam.lookAt(v); return v; }
  function light(x, y, z, r, dir = [0.5, 1, 0.62]) { sun.target.position.set(x, y, z); sun.position.set(x + dir[0] * 160, y + dir[1] * 160, z + dir[2] * 160); const c = sun.shadow.camera; if (c.right !== r) { c.left = c.bottom = -r; c.right = c.top = r; c.near = 20; c.far = 420; c.updateProjectionMatrix(); } }
  function show(o) { train.visible = o.train !== false; hero.visible = !!o.hero; hl2.visible = !!o.hero; crowd.visible = !!o.crowd; homes.visible = homeL.visible = o.homes !== false; town.visible = !!o.town; plan.visible = !!o.plan; flip.visible = posts.visible = !!o.hero; palms.visible = o.palms !== false; }
  const full = (yShift = 0) => { cam.aspect = W / H; R.setScissorTest(false); R.setViewport(0, 0, W, H); yShift ? cam.setViewOffset(W, H, 0, yShift * H, W, H) : cam.clearViewOffset(); cam.updateProjectionMatrix(); };
  const draw = (sc = S) => R.render(sc, cam);
  return { T, R, S, cam, view, light, show, full, draw, train, hero, walk, flip, bs, crowd: cp, stops, mini, cv, TB, back, STOP, PLAT, RAIL, W, H, CUTS, dome, homes, fog: S.fog,
    pair(rects, each) { R.setScissorTest(true); rects.forEach(([x, y, w, h], i) => { R.setViewport(x, H - y - h, w, h); R.setScissor(x, H - y - h, w, h); cam.clearViewOffset(); cam.aspect = w / h; each(i); cam.updateProjectionMatrix(); draw(); }); R.setScissorTest(false); } };
}
