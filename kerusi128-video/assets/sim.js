// 3D worlds in the MERAH BIRU palette: Dewan Rakyat (222 seats), Cabinet room, press lectern, letters on a desk, ballot box.
// Every frame is a pure function of time (seek-safe): shots.js sets the state, nothing is carried between frames.
import * as T from "./lib/three.module.min.js";
export const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
export const ease = (x) => { x = clamp(x); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
export const eout = (x) => 1 - Math.pow(1 - clamp(x), 3);
const back = (x) => { x = clamp(x); return 1 + 2.4 * Math.pow(x - 1, 3) + 1.4 * Math.pow(x - 1, 2); };
const seed = (s) => () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646;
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

const glowTex = () => canvasTex(128, 128, (c) => { const g = c.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, "rgba(255,255,255,1)"); g.addColorStop(0.18, "rgba(210,226,255,.75)"); g.addColorStop(0.5, "rgba(110,155,255,.18)"); g.addColorStop(1, "rgba(60,110,255,0)"); c.fillStyle = g; c.fillRect(0, 0, 128, 128); });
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


// ---------------- worlds
export const SEATS = 222, LIT = 128;
export function createSim(canvas, { W, H, scale = 1 }) {
  const R = new T.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true }); R.setPixelRatio(scale); R.setSize(W, H, false); R.shadowMap.enabled = true; R.shadowMap.type = T.PCFShadowMap; R.toneMapping = T.ACESFilmicToneMapping; R.toneMappingExposure = 1.3; R.setClearColor(0, 0);
  const cam = new T.PerspectiveCamera(50, W / H, 0.1, 400), glow = glowTex(), v = new T.Vector3();
  const vc = new T.MeshLambertMaterial({ vertexColors: true }), vp = new T.MeshPhongMaterial({ vertexColors: true, shininess: 40 }), vb = new T.MeshBasicMaterial({ vertexColors: true, toneMapped: false });
  function world(r, dir, fog, hemi = 1.15, sunI = 2.1) { // scene + sun whose shadow covers radius r
    const S = new T.Scene(); S.fog = new T.Fog(0x0b1328, ...fog); S.background = new T.Color(0x0b1328); S.add(new T.HemisphereLight(0xb9ccf5, 0x121a33, hemi));
    const s = new T.DirectionalLight(0xf4f7ff, sunI); s.position.set(...dir); s.castShadow = true; s.shadow.mapSize.set(1536, 1536); s.shadow.bias = -0.0006; s.shadow.normalBias = 0.04; Object.assign(s.shadow.camera, { left: -r, right: r, top: r, bottom: -r, near: 1, far: 120 }); S.add(s);
    const mesh = (list, mat = vp, sh = 1) => { const m = new T.Mesh(merge(list), mat); m.castShadow = m.receiveShadow = !!sh; S.add(m); return m; };
    const flare = (x, y, z, k, o = 0.8) => { const q = new T.Sprite(new T.SpriteMaterial({ map: glow, blending: T.AdditiveBlending, depthWrite: false, transparent: true, opacity: o })); q.scale.setScalar(k); q.position.set(x, y, z); S.add(q); return q; };
    return { S, mesh, flare, sun: s };
  }
  const cyl = (a, b, h, n = 16) => new T.CylinderGeometry(a, b, h, n);

  // ---- 1. DEWAN: 222 seats in 8 rising arcs, all facing the Speaker at the origin. Order = from the left end to the right end.
  const hall = (() => {
    const w = world(34, [14, 44, 26], [110, 260], 1.5, 2.0), rows = 8, r0 = 9, dr = 2.15, A0 = -0.09, A1 = Math.PI + 0.09, rad = Array.from({ length: rows }, (_, i) => r0 + i * dr), sum = rad.reduce((a, b) => a + b);
    let n = rad.map((r) => Math.round((r / sum) * SEATS)); n[rows - 1] += SEATS - n.reduce((a, b) => a + b);
    const seats = []; rad.forEach((r, i) => { for (let k = 0; k < n[i]; k++) { const a = A1 - ((k + 0.5) / n[i]) * (A1 - A0); seats.push({ a, r, y: 0.42 + i * 0.62, i }); } });
    seats.sort((p, q) => q.a - p.a || p.r - q.r);
    const tiers = rad.map((r, i) => { const s = new T.Shape(), o = r + dr * 0.62, q = r - dr * 0.38; s.absarc(0, 0, o, A0 - 0.03, A1 + 0.03, false); s.absarc(0, 0, q, A1 + 0.03, A0 - 0.03, true); const h = 0.42 + i * 0.62, g = new T.ExtrudeGeometry(s, { depth: h, bevelEnabled: false, curveSegments: 70 }); g.rotateX(-Math.PI / 2); return [g, i % 2 ? 0x4a5a86 : 0x3f4e78]; });
    w.mesh([...tiers, [cyl(60, 60, 0.1, 64), 0x2a355a, M4(0, -0.05, 0)]], vc);
    { const s = new T.Shape(); s.absarc(0, 0, 28.2, A0, A1, false); s.absarc(0, 0, 27.2, A1, A0, true); const g = new T.ExtrudeGeometry(s, { depth: 12, bevelEnabled: false, curveSegments: 80 }); g.rotateX(-Math.PI / 2); w.mesh([[g, 0x4b5b89]], vc); }
    const pan = [], ribs = []; for (let k = 0; k < 34; k++) { const a = A0 + ((k + 0.5) / 34) * (A1 - A0), x = Math.cos(a) * 27.05, z = -Math.sin(a) * 27.05, ry = a - Math.PI / 2; (k % 2 ? pan : ribs).push([box(k % 2 ? 0.5 : 1.7, k % 2 ? 6.4 : 11.6, 0.2), k % 2 ? 0x8fb4ff : 0x5c6d9e, M4(x, k % 2 ? 7.6 : 5.9, z, 0, ry, 0)]); } w.mesh(ribs, vc, 0); w.mesh(pan, vb, 0);
    // Speaker: dais, canopy, high chair; clerks' table with the mace
    w.mesh([[box(7, 0.5, 4), 0x31457f, M4(0, 0.25, 2.6)], [box(4.4, 1.0, 2.4), 0x3c5296, M4(0, 0.9, 3.0)], [box(3.0, 1.15, 0.5), 0xe8efff, M4(0, 1.95, 1.9)], [box(1.5, 2.9, 0.3), 0x2f6bff, M4(0, 2.9, 3.7)], [box(4.0, 0.3, 2.0), 0xe8efff, M4(0, 5.6, 3.5)], ...[-1.8, 1.8].map((x) => [cyl(0.1, 0.1, 4.4), 0xe8efff, M4(x, 3.4, 4.2)]), [box(3.6, 0.9, 1.5), 0x55699f, M4(0, 0.45, -3.4)], [box(3.8, 0.08, 1.7), 0xe8efff, M4(0, 0.94, -3.4)], [cyl(0.07, 0.07, 2.6), 0xffffff, M4(0, 1.12, -3.4, 0, 0, Math.PI / 2)], [new T.SphereGeometry(0.2, 14, 10), 0xffffff, M4(1.3, 1.12, -3.4)]]);
    const M = seats.map((s) => M4(Math.cos(s.a) * s.r, s.y, -Math.sin(s.a) * s.r, 0, s.a - Math.PI / 2 + Math.PI * 0, 0));
    const inst = (list, mat) => { const m = new T.InstancedMesh(merge(list), mat, SEATS); M.forEach((q, i) => m.setMatrixAt(i, q)); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; w.S.add(m); return m; };
    // local +z looks at the Speaker
    inst([[box(1.15, 1.25, 0.16), 0x4d64a6, M4(0, 0.95, -0.42)], [box(1.1, 0.14, 0.8), 0x4d64a6, M4(0, 0.5, -0.05)], [box(1.5, 0.85, 0.12), 0x5c74b8, M4(0, 0.45, 0.78)], [box(1.5, 0.08, 0.5), 0xdfe8ff, M4(0, 0.9, 0.62)]], vc);
    inst([[new T.SphereGeometry(0.235, 14, 10), 0xd9a583, M4(0, 1.78, 0, 0, 0, 0, [0.95, 1.12, 1])], [new T.SphereGeometry(0.255, 14, 8, 0, 6.29, 0, 1.55), 0x0d1022, M4(0, 1.82, -0.03, -0.35)]], vc);
    const body = inst([[new T.CapsuleGeometry(0.33, 0.42, 4, 12), 0xffffff, M4(0, 1.12, 0, 0, 0, 0, [1.1, 1, 0.78])]], new T.MeshLambertMaterial({ vertexColors: true }));
    const bar = inst([[box(1.42, 0.42, 0.04), 0xffffff, M4(0, 0.48, 0.86)], [box(1.42, 0.03, 0.3), 0xffffff, M4(0, 0.955, 0.66)]], new T.MeshBasicMaterial({ vertexColors: true, toneMapped: false })); bar.castShadow = false;
    const off = new T.Color(0x3a4877), on = new T.Color(0x3f78ff), red = new T.Color(0xe5484d), bOff = new T.Color(0x1b2750), bOn = new T.Color(0x2f6bff), hot = new T.Color(0xd8e5ff), c = new T.Color();
    // lit: how many seats are on (float); rest: 0..1 red tint of the others; pulse(i) adds a white flash
    function paint(lit, rest = 0, pulse = () => 0) { for (let i = 0; i < SEATS; i++) { const k = clamp(lit - i), d = clamp((lit - i) / 9), p = pulse(i, i < LIT) + (k > 0 && lit < LIT - 0.01 ? 1 - d : 0); c.copy(off).lerp(red, i >= LIT ? rest * 0.9 : 0).lerp(on, k).lerp(hot, clamp(p) * 0.7); body.setColorAt(i, c); c.copy(bOff).lerp(red, i >= LIT ? rest : 0).lerp(bOn, k).lerp(hot, clamp(p) * 0.8); bar.setColorAt(i, c); } body.instanceColor.needsUpdate = bar.instanceColor.needsUpdate = true; }
    paint(LIT);
    // 112 = simple majority: a white blade between seat 112 and 113
    const am = (seats[111].a + seats[112].a) / 2, blade = new T.Mesh(new T.PlaneGeometry(19.5, 5), new T.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.45, side: T.DoubleSide, depthWrite: false, toneMapped: false })); blade.position.set(Math.cos(am) * 17.2, 4.4, -Math.sin(am) * 17.2); blade.rotation.y = am; w.S.add(blade);
    const lines = new T.Mesh(box(20, 0.5, 0.5), new T.MeshBasicMaterial({ color: 0xffffff, toneMapped: false })); lines.position.set(blade.position.x, 6.95, blade.position.z); lines.rotation.y = am; w.S.add(lines); const at = (r, y) => [Math.cos(am) * r, y, -Math.sin(am) * r];
    return { ...w, paint, blade, lines, at };
  })();

  // ---- 2. KABINET: long table running away from the camera, ten seats a side; seat Z (deputy PM) sits next to the head
  const cab = (() => {
    const w = world(15, [5, 17, 9], [30, 70], 1.35, 1.9), N = 10, dz = 1.75, z0 = -8;
    const wood = canvasTex(512, 512, (c) => { c.fillStyle = "#16224a"; c.fillRect(0, 0, 512, 512); for (let i = 0; i < 16; i++) { c.fillStyle = i % 2 ? "#1a2857" : "#142045"; c.fillRect(i * 32, 0, 31, 512); } }, [6, 10]);
    const fl = new T.Mesh(new T.PlaneGeometry(40, 60), new T.MeshPhongMaterial({ map: wood, shininess: 50 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; w.S.add(fl);
    w.mesh([[box(3.1, 0.14, N * dz + 2.2), 0xe3eaff, M4(0, 1.06, z0 + (N * dz) / 2 - 0.6)], [box(2.3, 0.95, N * dz + 1.0), 0x3a5096, M4(0, 0.5, z0 + (N * dz) / 2 - 0.6)], [box(0.9, 0.02, N * dz), 0x2f6bff, M4(0, 1.14, z0 + (N * dz) / 2 - 0.6)],
      [box(22, 8, 0.3), 0x44547f, M4(0, 4, z0 - 4.4)], ...[-7.5, 7.5].map((x) => [box(0.3, 8, 40), 0x3b4a74, M4(x, 4, 6)]), ...[-1, 1].flatMap((s) => Array.from({ length: 8 }, (_, i) => [box(0.35, 8, 0.9), 0x55669a, M4(s * 7.2, 4, -9 + i * 3.4)]))], vc);
    w.mesh([...[-4.2, -2.1, 0, 2.1, 4.2].map((x, i) => [box(1.25, 5.2, 0.1), i === 2 ? 0x2f6bff : 0x7fa4f5, M4(x, 4, z0 - 4.2)]), ...[-1, 1].flatMap((s) => Array.from({ length: 7 }, (_, i) => [box(0.1, 4.6, 1.6), 0x9dbcff, M4(s * 7.2, 4.3, -7.3 + i * 3.4)])), ...Array.from({ length: 6 }, (_, i) => [box(2.4, 0.08, 0.5), 0xffffff, M4(0, 7.7, -8 + i * 3.6)])], vb, 0);
    const chairG = merge([[box(0.86, 1.15, 0.14), 0x5a72b9, M4(0, 1.12, -0.36)], [box(0.82, 0.14, 0.78), 0x4a61a6, M4(0, 0.6, 0)], [cyl(0.06, 0.06, 0.55), 0xc4d2f7, M4(0, 0.3, 0)], [box(0.7, 0.06, 0.7), 0xc4d2f7, M4(0, 0.05, 0)]]);
    const shirts = [0x2f6bff, 0xeef2ff, 0x23356f, 0x5b8cff, 0xffffff, 0x1b2a5c], seats = [];
    const put = (x, z, ry, i, o = {}) => { const ch = new T.Group(); const c0 = new T.Mesh(chairG, vp); c0.castShadow = true; ch.add(c0); ch.position.set(x, 0, z); ch.rotation.y = ry; w.S.add(ch); const p = person(shirts[i % 6], { bag: 0, scarf: [3, 8, 14].includes(i) ? [0xeef2ff, 0x2f6bff, 0x23356f][i % 3] : 0, ...o }); p.position.set(0, -0.36, 0.06); p.userData.legs.forEach((l) => (l.visible = false)); p.userData.arms.forEach(([a, f]) => { a.rotation.x = -0.75; f.rotation.x = -0.75; }); ch.add(p);
      const m = new T.Mesh(box(0.8, 0.05, 0.16), new T.MeshBasicMaterial({ color: 0x6d7fae, toneMapped: false })), k = 1.18; m.position.set(x - Math.sin(-ry) * -1 * 0, 1.17, z); const fwd = [Math.sin(ry), Math.cos(ry)]; m.position.x = x + fwd[0] * k; m.position.z = z + fwd[1] * k; m.rotation.y = ry; w.S.add(m); const s = { ch, p, m, x, z, ry, i }; seats.push(s); return s; };
    const head = put(0, z0 - 1.55, 0, 2); for (let i = 0; i < N; i++) for (const s of [1, -1]) put(s * 2.15, z0 + i * dz, s > 0 ? -Math.PI / 2 : Math.PI / 2, seats.length);
    const Z = seats[1], zM = new T.MeshPhongMaterial({ color: 0x5a72b9, shininess: 40 }); Z.ch.children[0].material = zM; const spot = new T.SpotLight(0xff3038, 0, 14, 0.36, 0.5, 1.2); spot.position.set(1.4, 7.4, Z.z + 0.6); spot.target.position.set(Z.x, 1, Z.z); w.S.add(spot, spot.target); const rg = w.flare(Z.x - 0.1, 1.5, Z.z, 4.2, 0); rg.material.color.setHex(0xff5a60);
    const env = envelope(1); env.scale.setScalar(0.46); w.S.add(env);
    return { ...w, seats, head, Z, zM, spot, rg, env, z0 };
  })();

  // ---- envelopes (shared by the Cabinet table and the desk)
  function envelope(label) {
    const face = canvasTex(512, 340, (c) => { c.fillStyle = "#f4f7ff"; c.fillRect(0, 0, 512, 340); c.strokeStyle = "#a9b8e2"; c.lineWidth = 6; c.beginPath(); c.moveTo(0, 4); c.lineTo(256, 180); c.lineTo(512, 4); c.stroke(); c.strokeStyle = "#cdd8f5"; c.strokeRect(3, 3, 506, 334); if (label) { c.fillStyle = "#1a2550"; c.textAlign = "center"; c.font = "900 40px Inter"; c.fillText("LETAK JAWATAN", 256, 268); } });
    const g = new T.Group(), side = new T.MeshLambertMaterial({ color: 0xdfe6fb }), top = new T.MeshLambertMaterial({ map: face, emissive: 0x334066 }), m = new T.Mesh(box(2.3, 0.09, 1.53), [side, side, top, side, side, side]); m.castShadow = m.receiveShadow = true; g.add(m); return g;
  }
  const stampT = () => canvasTex(256, 256, (c) => { c.fillStyle = "#e5484d"; c.beginPath(); c.arc(128, 128, 118, 0, 7); c.fill(); c.strokeStyle = "#fff"; c.lineWidth = 9; c.beginPath(); c.arc(128, 128, 100, 0, 7); c.stroke(); c.fillStyle = "#fff"; c.font = "900 56px Inter"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("RASMI", 128, 133); });
  // ---- 3. MEJA: twelve letters land, then get stamped
  const desk = (() => {
    const w = world(9, [-5, 14, 6], [30, 70], 1.4, 2.1); const top = canvasTex(1024, 1024, (c) => { c.fillStyle = "#2a3659"; c.fillRect(0, 0, 1024, 1024); c.strokeStyle = "rgba(140,170,240,.2)"; c.lineWidth = 3; for (let i = 0; i <= 16; i++) { c.beginPath(); c.moveTo(i * 64, 0); c.lineTo(i * 64, 1024); c.moveTo(0, i * 64); c.lineTo(1024, i * 64); c.stroke(); } });
    const fl = new T.Mesh(new T.PlaneGeometry(40, 40), new T.MeshPhongMaterial({ map: top, shininess: 30 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; w.S.add(fl); const st = stampT(), r = seed(9);
    const letters = Array.from({ length: 12 }, (_, i) => { const g = envelope(1); const x = ((i % 3) - 1) * 2.62, z = (Math.floor(i / 3) - 1.5) * 1.86; w.S.add(g); const s = new T.Mesh(new T.CircleGeometry(0.46, 40), new T.MeshBasicMaterial({ map: st, toneMapped: false })); s.rotation.x = -Math.PI / 2; s.rotation.z = 0.25; s.position.set(0.68, 0.062, -0.3); g.add(s); return { g, s, x, z, a: (r() - 0.5) * 0.14, sp: (r() - 0.5) * 3 }; });
    return { ...w, letters };
  })();

  // ---- 4. MEDIA: lectern with microphones, reporters from behind
  const press = (() => {
    const w = world(8, [4, 10, 8], [18, 44], 1.4, 2.0);
    w.mesh([[box(30, 0.1, 30), 0x333f63, M4(0, -0.05, 0)], [box(26, 9, 0.3), 0x44547f, M4(0, 4.5, -3.4)], ...Array.from({ length: 11 }, (_, i) => [box(0.22, 9, 0.3), 0x5a6b9d, M4(-10 + i * 2, 4.5, -3.15)])], vc);
    w.mesh([[box(1.25, 1.05, 0.62), 0x2f6bff, M4(0, 0.55, 0)], [box(1.4, 0.1, 0.8), 0xf0f4ff, M4(0, 1.12, 0, 0.22)], [box(1.3, 0.1, 0.7), 0xf0f4ff, M4(0, 0.06, 0)], ...[-0.5, -0.26, 0, 0.25, 0.5].flatMap((x, i) => { const c = [0xe5484d, 0xffffff, 0x5b8cff, 0xffffff, 0xe5484d][i]; return [[cyl(0.018, 0.018, 0.46), 0xb9c6ea, M4(x * 0.85, 1.32, 0.16, 0.45, 0, x * 0.5)], [new T.CapsuleGeometry(0.062, 0.11, 4, 12), c, M4(x * 0.85 - x * 0.2, 1.53, 0.27, 0.6)], [box(0.13, 0.13, 0.13), c, M4(x * 0.85 - x * 0.1, 1.42, 0.22, 0.5)]]; })]);
    w.mesh([-1, 1].map((s) => [box(0.12, 6.4, 0.1), 0x8fb4ff, M4(s * 3, 4.2, -3.0)]), vb, 0);
    const P = [[-1.0, 2.9, 0.3, 0x2f6bff, 0xf3f6ff], [1.15, 3.1, -0.3, 0xeef2ff, 0], [-1.75, 1.7, 0.7, 0xeef2ff, 0], [1.75, 1.6, -0.75, 0xc93c45, 0], [-2.3, 3.4, 0.5, 0x23356f, 0], [2.35, 3.3, -0.6, 0x5b8cff, 0x2f6bff]].map(([x, z, a, s, h], i) => { const p = person(s, { bag: 0, scarf: h }); p.position.set(x, 0, z); p.rotation.y = Math.PI + a; const [A, f] = p.userData.arms[i % 2]; A.rotation.x = -1.75; f.rotation.x = -0.35; const m = new T.Group(); const b = new T.Mesh(cyl(0.022, 0.022, 0.2), new T.MeshPhongMaterial({ color: 0x101a38 })), q = new T.Mesh(new T.CapsuleGeometry(0.055, 0.08, 4, 12), new T.MeshPhongMaterial({ color: [0xe5484d, 0xffffff, 0x5b8cff][i % 3] })); q.position.y = -0.17; m.add(b, q); m.position.set(0, -0.32, 0); f.add(m); w.S.add(p); return p; });
    const fl = [[-2.9, 2.2, 1.6], [2.8, 2.4, 1.4], [-1.2, 2.3, 2.6], [1.3, 2.2, 2.4]].map((q) => w.flare(...q, 3.4, 0)); return { ...w, P, fl };
  })();

  // ---- 5. PETI UNDI: ballot box, flying ballots, a queue of voters
  const vote = (() => {
    const w = world(11, [6, 13, 9], [30, 70], 1.4, 2.1);
    w.mesh([[box(60, 0.1, 60), 0x333f63, M4(0, -0.05, 0)], [box(30, 9, 0.3), 0x44547f, M4(0, 4.5, -5.5)], ...Array.from({ length: 13 }, (_, i) => [box(0.22, 9, 0.3), 0x5a6b9d, M4(-12 + i * 2, 4.5, -5.2)]), [box(2.6, 0.75, 1.9), 0x3a5096, M4(0, 0.37, 0)], [box(2.8, 0.08, 2.1), 0xe3eaff, M4(0, 0.78, 0)]], vc);
    const front = canvasTex(512, 420, (c) => { c.fillStyle = "#f4f7ff"; c.fillRect(0, 0, 512, 420); c.fillStyle = "#2f6bff"; c.fillRect(0, 0, 512, 96); c.fillStyle = "#fff"; c.font = "900 60px Inter"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("PETI UNDI", 256, 52); c.strokeStyle = "#e5484d"; c.lineWidth = 34; c.lineCap = "round"; c.beginPath(); c.moveTo(186, 190); c.lineTo(326, 330); c.moveTo(326, 190); c.lineTo(186, 330); c.stroke(); c.strokeStyle = "#1a2550"; c.lineWidth = 12; c.strokeRect(142, 146, 228, 228); });
    const sd = new T.MeshPhongMaterial({ color: 0xe3eaff, shininess: 30 }), ft = new T.MeshPhongMaterial({ map: front, shininess: 30 }), bx = new T.Mesh(box(1.7, 1.4, 1.2), [sd, sd, sd, sd, ft, sd]); bx.position.set(0, 1.52, 0); bx.castShadow = true; w.S.add(bx); w.mesh([[box(1.8, 0.1, 1.3), 0x2f6bff, M4(0, 2.25, 0)], [box(0.95, 0.03, 0.14), 0x050816, M4(0, 2.305, 0)]]);
    const pt = canvasTex(256, 340, (c) => { c.fillStyle = "#fff"; c.fillRect(0, 0, 256, 340); c.strokeStyle = "#b9c6ea"; c.lineWidth = 6; c.strokeRect(4, 4, 248, 332); for (let i = 0; i < 4; i++) { c.fillStyle = "#c4d0ee"; c.fillRect(26, 40 + i * 74, 130, 18); c.strokeStyle = "#1a2550"; c.strokeRect(186, 26 + i * 74, 44, 44); } c.strokeStyle = "#e5484d"; c.lineWidth = 12; c.beginPath(); c.moveTo(192, 106); c.lineTo(224, 138); c.moveTo(224, 106); c.lineTo(192, 138); c.stroke(); });
    const pm = new T.MeshLambertMaterial({ map: pt, side: T.DoubleSide, emissive: 0x3a4468 }), ballots = Array.from({ length: 7 }, () => { const m = new T.Mesh(new T.PlaneGeometry(0.72, 0.95), pm); m.castShadow = true; w.S.add(m); return m; });
    const qs = [0x2f6bff, 0xeef2ff, 0xc93c45, 0x5b8cff, 0xffffff, 0x23356f, 0x2f6bff], queue = qs.map((s, i) => { const p = person(s, { bag: 0, scarf: i % 3 === 1 ? 0x2f6bff : i % 3 === 2 && i > 3 ? 0xeef2ff : 0 }); p.position.set(2.3 + i * 0.95, 0, 0.5 + i * 0.5); p.rotation.y = -1.2; w.S.add(p); return p; });
    return { ...w, bx, ballots, queue };
  })();

  function view(keys, t) { let i = 0; while (i < keys.length - 2 && t > keys[i + 1][0]) i++; const A = keys[i], B = keys[i + 1], q = clamp((t - A[0]) / (B[0] - A[0])), u = B[8] === "l" ? q : ease(q), L = (k) => A[k] + (B[k] - A[k]) * u; cam.position.set(L(1), L(2), L(3)); v.set(L(4), L(5), L(6)); cam.fov = L(7); cam.lookAt(v); }
  const full = (yShift = 0) => { cam.aspect = W / H; R.setScissorTest(false); R.setViewport(0, 0, W, H); yShift ? cam.setViewOffset(W, H, 0, yShift * H, W, H) : cam.clearViewOffset(); cam.updateProjectionMatrix(); };
  const draw = (w) => { cam.updateProjectionMatrix(); R.render(w.S, cam); };
  const project = (x, y, z) => { v.set(x, y, z).project(cam); return { x: (v.x + 1) * W / 2, y: (1 - v.y) * H / 2 }; };
  return { T, R, cam, view, full, draw, project, walk, back, W, H, hall, cab, desk, press, vote,
    pair(rects, each) { R.setScissorTest(true); rects.forEach(([x, y, w, h], i) => { R.setViewport(x, H - y - h, w, h); R.setScissor(x, H - y - h, w, h); cam.clearViewOffset(); cam.aspect = w / h; draw(each(i)); }); R.setScissorTest(false); } };
}
