// MAT TAHU: the cast. Every character is built here in code, so they look the same in every episode.
// Characters stand at y = 0 and face +z. makeMat / makeTok / makeAdik take a pose and return a THREE.Group.
import * as THREE from "three";

export const COL = {
  mat: { skin: 0xdb9a68, hair: 0x17110f, shirt: 0xe0332b, shorts: 0x2f4f8f, slip: 0x2a9df4 },
  tok: { skin: 0xca8a5b, hair: 0xf2efe8, shirt: 0x2fa08c, cap: 0xfaf6ec, slip: 0x6b4226 },
  adik: { skin: 0xe8ae80, hair: 0x19110f, shirt: 0xffc21f, shorts: 0x6a4bc4, slip: 0xff5f8f },
};
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const ss = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const lerp = (a, b, t) => a + (b - a) * t;

// ---------- materials ----------
const skinMat = (c) => new THREE.MeshPhysicalMaterial({ color: c, roughness: 0.52, sheen: 0.55, sheenRoughness: 0.5, sheenColor: new THREE.Color(0xff8a5c) });
const cloth = (c, o = {}) => new THREE.MeshPhysicalMaterial({ color: c, roughness: 0.85, sheen: 0.5, sheenRoughness: 0.7, sheenColor: new THREE.Color(c).lerp(new THREE.Color(0xffffff), 0.35), ...o });
const gloss = (c, r = 0.35) => new THREE.MeshPhysicalMaterial({ color: c, roughness: r, clearcoat: 0.3, clearcoatRoughness: 0.4 });
const hairMat = (c) => new THREE.MeshPhysicalMaterial({ color: c, roughness: 0.5, clearcoat: 0.15, clearcoatRoughness: 0.5 });
const canvasTex = (w, h, draw) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
const mesh = (g, m, x = 0, y = 0, z = 0) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; return o; };

// ---------- shapes ----------
// Tube through points with its own radius at each point and rounded ends.
export function limb(pts, radii, { seg = 40, rad = 24, cap0 = true, cap1 = true, flat = 1 } = {}) {
  const c = new THREE.CatmullRomCurve3(pts, false, "centripetal"), L = c.getLength(), g = new THREE.TubeGeometry(c, seg, 1, rad, false), p = g.attributes.position, n = radii.length - 1, q = V();
  for (let i = 0; i <= seg; i++) {
    // pack rings closer to the ends so the caps are round
    const u = i / seg, k = clamp(u * n, 0, n - 1e-6), a = Math.floor(k); let r = lerp(radii[a], radii[a + 1], ss(0, 1, k - a));
    const d0 = u * L, d1 = (1 - u) * L;
    if (cap0 && d0 < r) r *= Math.sqrt(Math.max(0, 1 - (1 - d0 / r) ** 2)); if (cap1 && d1 < r) r *= Math.sqrt(Math.max(0, 1 - (1 - d1 / r) ** 2));
    c.getPointAt(u, q);
    for (let j = 0; j <= rad; j++) { const o = i * (rad + 1) + j; p.setXYZ(o, q.x + (p.getX(o) - q.x) * r, q.y + (p.getY(o) - q.y) * r, q.z + (p.getZ(o) - q.z) * r * flat); }
  }
  return weld(g, rad);
}
function weld(g, rad) { g.computeVertexNormals(); const N = g.attributes.normal, rings = N.count / (rad + 1); for (let i = 0; i < rings; i++) { const a = i * (rad + 1), b = a + rad, v = V(N.getX(a) + N.getX(b), N.getY(a) + N.getY(b), N.getZ(a) + N.getZ(b)).normalize(); N.setXYZ(a, v.x, v.y, v.z); N.setXYZ(b, v.x, v.y, v.z); } return g; }
// Lathe body from a smooth profile [[radius, y], ...], flattened front to back, with an optional belly.
function body(profile, { flat = 0.8, belly = 0, by = 0, bw = 0.15, seg = 72, folds = 0, hem = 0 } = {}) {
  const sp = new THREE.SplineCurve(profile.map(([r, y]) => new THREE.Vector2(r, y))), g = new THREE.LatheGeometry(sp.getPoints(60), seg), p = g.attributes.position;
  const y0 = profile[0][1], y1 = profile.at(-1)[1];
  for (let i = 0; i < p.count; i++) { let x = p.getX(i), y = p.getY(i), z = p.getZ(i); const a = Math.atan2(x, z), low = 1 - (y - y0) / (y1 - y0); const f = 1 + folds * Math.pow(clamp(low), 1.5) * (Math.sin(a * 6 + 0.6) * 0.6 + Math.sin(a * 11) * 0.4);
    x *= f; z *= f * flat; if (z > 0) z += belly * Math.exp(-(((y - by) / bw) ** 2)) * Math.cos(a) ** 2; p.setXYZ(i, x, y + hem * Math.cos(a * 2) * Math.pow(clamp(low), 4), z); }
  g.computeVertexNormals(); const N = g.attributes.normal, n = 61; for (let j = 0; j < n; j++) { const a = j, b = seg * n + j, v = V(N.getX(a) + N.getX(b), N.getY(a) + N.getY(b), N.getZ(a) + N.getZ(b)).normalize(); N.setXYZ(a, v.x, v.y, v.z); N.setXYZ(b, v.x, v.y, v.z); }
  return g;
}

// ---------- head ----------
function headShape(R, { cheek = 0.1, jaw = 0.12, tall = 1.0, wide = 1.06 } = {}) {
  const def = (v) => { const y = v.y, rh = Math.sqrt(Math.max(1e-5, 1 - y * y)), q = y < 0 ? lerp(1, Math.pow(Math.max(1e-6, 1 - Math.pow(-y, 2.7)), 1 / 2.7) / rh, 0.8) : 1, w = q * (1 + cheek * Math.exp(-(((y + 0.36) / 0.32) ** 2))) * (1 - jaw * ss(-0.45, -1, y)); v.x *= w * wide; v.z *= (v.z > 0 ? 0.93 : 0.98) * lerp(q, w, 0.6); v.y *= tall * (y < 0 ? 0.94 : 1); return v.multiplyScalar(R); };
  const at = (az, el, out = 0) => { const d = V(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el)); const e = 0.01, p = def(d.clone()); if (!out) return p; const px = def(V(Math.sin(az + e) * Math.cos(el), Math.sin(el), Math.cos(az + e) * Math.cos(el))), py = def(V(Math.sin(az) * Math.cos(el + e), Math.sin(el + e), Math.cos(az) * Math.cos(el + e))); return p.add(px.sub(p).cross(py.sub(p)).normalize().multiplyScalar(out)); };
  const geo = (g, k = 1, fn) => { const p = g.attributes.position, v = V(); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).normalize(); const u = v.clone(); def(v).multiplyScalar(fn ? fn(u) : k); p.setXYZ(i, v.x, v.y, v.z); } g.computeVertexNormals(); return g; };
  return { at, geo, R };
}
// Mouth, blush, freckles and wrinkles are painted on a thin patch over the face. Units: 1 = head radius.
function facePatch(H, draw) {
  const g = H.geo(new THREE.SphereGeometry(1, 64, 64, Math.PI / 2 - 1.15, 2.3, 0.3 * Math.PI, 0.66 * Math.PI), 1.004), p = g.attributes.position, uv = g.attributes.uv;
  for (let i = 0; i < p.count; i++) uv.setXY(i, 0.5 + p.getX(i) / H.R / 2.4, 0.5 + p.getY(i) / H.R / 2.4);
  const S = 1400, t = canvasTex(S, S, (c) => { c.translate(S / 2, S / 2); c.scale(S / 2.4, -S / 2.4); c.lineCap = c.lineJoin = "round"; draw(c); });
  const m = mesh(g, new THREE.MeshPhysicalMaterial({ map: t, transparent: true, roughness: 0.5, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })); m.castShadow = false; return m;
}
const blush = (c, x, y, r, a = 0.42, col = "235,80,60") => { const g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, `rgba(${col},${a})`); g.addColorStop(1, `rgba(${col},0)`); c.fillStyle = g; c.fillRect(x - r, y - r, 2 * r, 2 * r); };
// m: { x, y, w, top, bot, tilt, teeth, tongue, gap } . top / bot = how far the middle of each lip sits from the corners (+ up).
function mouth(c, m) {
  const { x = 0, y = -0.42, w = 0.26, top = -0.04, bot = -0.2, tilt = 0, teeth = 0.07, lower = 0, tongue = 1, gap = 0, line } = m; c.save(); c.translate(x, y); c.rotate(tilt);
  if (line) { c.lineWidth = 0.032; c.strokeStyle = "#4a1712"; c.beginPath(); c.moveTo(-w, 0); if (line === "wavy") { for (let i = 0; i <= 40; i++) { const u = i / 40; c.lineTo(-w + 2 * w * u, Math.sin(u * Math.PI * 4) * 0.028 + top * 4 * u * (1 - u)); } } else c.quadraticCurveTo(0, top * 2, w, 0); c.stroke(); c.restore(); return; }
  const path = () => { c.beginPath(); c.moveTo(-w, 0); c.bezierCurveTo(-w * 0.62, top * 1.33, w * 0.62, top * 1.33, w, 0); c.bezierCurveTo(w * 0.95, bot * 1.33, -w * 0.95, bot * 1.33, -w, 0); c.closePath(); };
  path(); c.fillStyle = "#4b0f14"; c.fill(); c.save(); path(); c.clip();
  if (tongue) { c.fillStyle = "#e2585c"; c.beginPath(); c.ellipse(0, bot * 1.02, w * 0.62, Math.abs(bot - top) * 0.42, 0, 0, 7); c.fill(); c.fillStyle = "rgba(160,30,45,.35)"; c.fillRect(-0.006, bot, 0.012, Math.abs(bot - top) * 0.3); }
  if (teeth) { c.fillStyle = "#fffaf0"; c.beginPath(); c.moveTo(-w, 0.1); c.lineTo(-w, 0); c.bezierCurveTo(-w * 0.62, top * 1.33 - teeth, w * 0.62, top * 1.33 - teeth, w, 0); c.lineTo(w, 0.1); c.closePath(); c.fill(); if (gap) { c.fillStyle = "#4b0f14"; c.fillRect(-0.015, top - teeth - 0.03, 0.075, teeth + 0.05); } }
  if (lower) { c.fillStyle = "#fffaf0"; c.fillRect(-w, bot - 0.02, 2 * w, lower + 0.02); }
  c.restore(); path(); c.lineWidth = 0.02; c.strokeStyle = "#5c1a17"; c.stroke(); c.restore();
}

// Eye: egg-shaped ball with painted iris, upper and lower lids, lash line. open 0..1.3, look [-1..1, -1..1]
function eye(H, s, { az = 0.36, el = 0.06, r = 0.235, open = 1, low = 0, look = [0, 0], iris = 0.56, col = "#5a2f17", tilt = 0, skin, lash = true, lashes = 0, happy = false }) {
  const g = new THREE.Group(), R = H.R * r, P = H.at(s * az, el, -R * 0.47); g.position.copy(P); g.rotation.set(-el * 0.4, s * az * 0.62, 0, "YXZ"); g.scale.set(R * 0.93, R * 1.16, R * 0.72);
  const t = canvasTex(768, 768, (c, S) => { c.fillStyle = "#fffdf8"; c.fillRect(0, 0, S, S); const k = S / 2, x = k + look[0] * k * 0.42, y = k - look[1] * k * 0.42, ri = iris * k; let q = c.createLinearGradient(0, 0, 0, S * 0.5); q.addColorStop(0, "rgba(120,110,150,.55)"); q.addColorStop(1, "rgba(120,110,150,0)"); c.fillStyle = q; c.fillRect(0, 0, S, S);
    c.save(); c.translate(x, y); c.scale(1.16 / 0.93 * 0.9, 0.98); q = c.createRadialGradient(0, ri * 0.4, ri * 0.1, 0, 0, ri); q.addColorStop(0, "#b8743c"); q.addColorStop(0.6, col); q.addColorStop(1, "#1f0d06"); c.fillStyle = q; c.beginPath(); c.arc(0, 0, ri, 0, 7); c.fill(); c.fillStyle = "#080404"; c.beginPath(); c.arc(0, 0, ri * 0.56, 0, 7); c.fill(); c.fillStyle = "#fff"; c.beginPath(); c.arc(ri * 0.34, -ri * 0.38, ri * 0.25, 0, 7); c.fill(); c.globalAlpha = 0.75; c.beginPath(); c.arc(-ri * 0.36, ri * 0.4, ri * 0.12, 0, 7); c.fill(); c.restore(); });
  const b = new THREE.SphereGeometry(1, 48, 36), p = b.attributes.position; for (let i = 0; i < p.count; i++) b.attributes.uv.setXY(i, 0.5 + p.getX(i) / 2, 0.5 + p.getY(i) / 2);
  const ball = mesh(b, new THREE.MeshPhysicalMaterial({ map: t, roughness: 0.25, clearcoat: 0.6, clearcoatRoughness: 0.15 })); ball.castShadow = false; g.add(ball);
  const lid = (up, a) => { const L = new THREE.Group(), d = mesh(new THREE.SphereGeometry(1.075, 48, 20, 0, Math.PI * 2, 0, Math.PI / 2), skin); d.material = skin; L.add(d); if ((up && lash) || happy) { const k = new THREE.Mesh(new THREE.TorusGeometry(1.075, 0.055, 12, 64), gloss(0x1a0d0a, 0.6)); k.rotation.x = Math.PI / 2; L.add(k); for (let i = 0; i < lashes; i++) { const q = s * (0.55 + i * 0.28), e = V(Math.sin(q), 0, Math.cos(q)); L.add(mesh(limb([e.clone().multiplyScalar(1.03), e.clone().multiplyScalar(1.2).setY(0.1), e.clone().multiplyScalar(1.34).setY(0.28)], [0.06, 0.045, 0.01], { seg: 10, rad: 8 }), gloss(0x1a0d0a, 0.6))); } } if (!up) L.scale.y = -1; L.rotation.set(up ? a : -a, 0, s * tilt, "ZXY"); if (happy && !up) L.rotation.x = -a; return L; };
  if (happy) { g.add(lid(true, -0.42), lid(false, 0.44)); return g; } g.add(lid(true, lerp(0.95, -0.95, clamp(open, 0, 1.35) / 1.15))); if (low > 0) g.add(lid(false, lerp(-0.95, 0.35, low)));
  return g;
}
function brow(H, s, mat, { y = 0.42, az = 0.37, len = 0.24, up = 0, tilt = 0, arch = 0.05, r = 0.055 }) { // tilt > 0: inner end goes down (cross)
  const P = [], n = 6; for (let i = 0; i <= n; i++) { const u = i / n * 2 - 1; P.push(H.at(s * (az + u * len), y + up + tilt * u + arch * (1 - u * u), H.R * 0.03)); }
  return mesh(limb(P, [r * 0.75, r * 1.15, r, r * 0.45].map((x) => x * H.R), { seg: 30, rad: 16 }), mat);
}
// Hair shell: the head again, a bit larger, tucked inside below the hairline. line(az) = lowest elevation that has hair.
function hairShell(H, mat, line, k = 1.075) {
  const A = 160, B = 48, v = [], id = []; for (let i = 0; i <= A; i++) { const az = (i / A * 2 - 1) * Math.PI, l = line(az); for (let j = 0; j <= B; j++) { const f = (j / B) ** 1.7, e = lerp(l, Math.PI / 2 - 0.002, f), t = clamp((e - l) / 0.13), q = lerp(0.965, k, Math.sqrt(1 - (1 - t) ** 2)), p = H.at(az, e).multiplyScalar(q); v.push(p.x, p.y, p.z); if (i && j) { const c = i * (B + 1) + j, d = c - B - 1; id.push(d - 1, c - 1, d, d, c - 1, c); } } }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(v, 3)); g.setIndex(id); g.computeVertexNormals(); return mesh(g, mat);
}
function ears(H, mat, el = -0.06, k = 1) { const g = new THREE.Group(), inner = mat.clone(); inner.color.multiplyScalar(0.78); for (const s of [-1, 1]) { const e = new THREE.Group(), a = mesh(new THREE.SphereGeometry(1, 32, 24), mat), b = mesh(new THREE.SphereGeometry(0.66, 24, 18), inner, s * 0.08, 0, 0.42); a.scale.set(0.75, 1.15, 0.5); b.scale.set(0.75, 1.15, 0.4); e.add(a, b); e.scale.setScalar(H.R * 0.19 * k); e.position.copy(H.at(s * (Math.PI / 2 - 0.08), el, H.R * 0.07)); e.rotation.y = s * 0.5; g.add(e); } return g; }

// ---------- hands, arms, legs ----------
const HAND = { open: [0.05, 0.05, 0.05, -0.1], relax: [0.55, 0.65, 0.75, 0.35], fist: [1.75, 1.75, 1.75, 1.0], point: [0, 1.8, 1.8, 1.0], thumb: [1.75, 1.75, 1.75, -0.75], grip: [1.45, 1.45, 1.45, 0.9] };
function hand(mat, kind, s, size) { // local frame: +y to the fingertips, palm faces +z, thumb on the side s
  const g = new THREE.Group(), c = HAND[kind], palm = mesh(new THREE.SphereGeometry(1, 32, 24), mat, 0, 0.55, 0); palm.scale.set(0.62, 0.68, 0.42); g.add(palm);
  for (let i = 0; i < 3; i++) { const x = s * (0.4 - i * 0.4), a = c[i], sp = kind === "open" ? -x * 0.5 : 0, L = [0.42, 0.4, 0.3], P = [V(x * 0.9, 0.85, 0)]; let t = 0, q = P[0].clone(); for (let j = 0; j < 3; j++) { t += a * [0.55, 0.65, 0.5][j]; q = q.clone().add(V(-sp * L[j], Math.cos(t) * L[j] * (i === 1 ? 1.06 : 0.95), Math.sin(t) * L[j])); P.push(q); } g.add(mesh(limb([V(x * 0.8, 0.5, 0), ...P], [0.2, 0.235, 0.22, 0.21, 0.19], { seg: 24, rad: 16 }), mat)); }
  const a = c[3]; g.add(mesh(limb([V(s * 0.3, 0.3, 0.05), V(s * 0.68, 0.55, 0.16 + Math.max(0, a) * 0.2), V(s * (a < -0.5 ? 0.8 : lerp(0.92, 0.55, clamp(a + 0.1))), a < -0.5 ? 0.98 : 0.95, 0.18 + Math.max(0, a) * 0.42), V(s * (a < -0.5 ? 0.86 : lerp(1.05, 0.22, clamp(a + 0.1))), a < -0.5 ? 1.45 : 1.1, 0.2 + Math.max(0, a) * 0.5)], [0.2, 0.24, 0.22, 0.19], { seg: 24, rad: 16 }), mat)); g.scale.setScalar(size); return g;
}
function arm(o) { // {sh, el, wr, r, skin, sleeve, slen, sr, hand, palm (direction the palm faces), s, hsize, fdir}
  const g = new THREE.Group(), { sh, el, wr, r, skin, sleeve, slen = 0.5, s } = o; g.add(mesh(limb([sh, sh.clone().lerp(el, 0.55), el, el.clone().lerp(wr, 0.55), wr.clone().addScaledVector(wr.clone().sub(el).normalize(), r * 0.9)], [r * 1.12, r * 1.05, r, r * 0.92, r * 0.82]), skin));
  const d = (o.fdir || wr.clone().sub(el)).clone().normalize(), z = o.palm.clone().addScaledVector(d, -o.palm.dot(d)).normalize(), x = d.clone().cross(z), h = hand(skin, o.hand, o.thumb ?? s, o.hsize || r * 1.55); h.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, d, z)); h.position.copy(wr).addScaledVector(d, -r * 0.35); g.add(h);
  const full = new THREE.CatmullRomCurve3([sh, sh.clone().lerp(el, 0.55), el, el.clone().lerp(wr, 0.55), wr], false, "centripetal"), P = [0, 0.33, 0.66, 1].map((u) => full.getPointAt(u * slen)); const sr = o.sr || r * 1.5; g.add(mesh(limb(P, [sr * 1.02, sr * 1.02, sr * 1.04, sr * 1.1], { cap1: false }), sleeve)); // the cuff closes with a dark disc
  const e = P[3], dir = full.getTangentAt(slen), cuff = mesh(new THREE.TorusGeometry(sr * 1.05, sr * 0.1, 14, 40), sleeve); cuff.position.copy(e); cuff.quaternion.setFromUnitVectors(V(0, 0, 1), dir); g.add(cuff); const disc = mesh(new THREE.CircleGeometry(sr * 1.05, 32), new THREE.MeshStandardMaterial({ color: new THREE.Color(sleeve.color).multiplyScalar(0.35), side: 2 })); disc.position.copy(e).addScaledVector(dir, -0.006); disc.quaternion.copy(cuff.quaternion); g.add(disc); return g;
}
function foot(skin, slip, s, k) { // flip-flop, toes toward +z
  const g = new THREE.Group(), f = mesh(new THREE.SphereGeometry(1, 32, 24), skin, 0, 0.5, 0.28); f.scale.set(0.62, 0.42, 1.02); g.add(f); for (let i = 0; i < 4; i++) { const t = mesh(new THREE.SphereGeometry([0.22, 0.16, 0.15, 0.14][i], 20, 16), skin, -s * (0.34 - i * 0.24 - (i ? 0.03 : 0)), 0.42, 1.2 - i * 0.07 - (i ? 0 : 0.02)); g.add(t); }
  const sh = new THREE.Shape(); sh.absellipse(0, 0, 0.74, 1.35, 0, Math.PI * 2); const so = mesh(new THREE.ExtrudeGeometry(sh, { depth: 0.16, bevelEnabled: true, bevelSize: 0.05, bevelThickness: 0.05, bevelSegments: 5, curveSegments: 48 }), new THREE.MeshStandardMaterial({ color: 0xf7f3ea, roughness: 0.8 })); so.rotation.x = Math.PI / 2; so.position.set(0, 0.24, 0.3); g.add(so); const b = gloss(slip, 0.5); const s2 = mesh(so.geometry, b, 0, 0.1, 0.3); s2.rotation.x = Math.PI / 2; s2.scale.set(1.01, 1.01, 0.5); g.add(s2);
  for (const q of [-1, 1]) g.add(mesh(limb([V(-s * 0.2, 0.45, 1.22), V(q * 0.3 - s * 0.06, 0.9, 0.8), V(q * 0.58, 0.74, 0.3), V(q * 0.68, 0.3, 0)], [0.09, 0.11, 0.11, 0.09], { seg: 24, rad: 12 }), b)); g.scale.setScalar(k); return g;
}
function legs(g, { hip, top, r, skin, short, shortLen, slip, fk = 0.1, sr, feet = [0.16, 0.16], turn = 0.25, lean = [0, 0] }) { for (const [i, s] of [-1, 1].entries()) { const A = V(s * hip, top, 0), B = V(s * feet[i], fk * 0.42, 0), K = A.clone().lerp(B, 0.5).add(V(s * 0.01, 0, 0.02)); g.add(mesh(limb([A, K, B], [r * 1.15, r, r * 0.78]), skin)); const e = A.clone().lerp(B, shortLen), m = A.clone().lerp(e, 0.5); g.add(mesh(limb([A.clone().setY(top + 0.05), m, e], [sr, sr * 1.02, sr * 1.08], { cap1: false }), short)); const c = mesh(new THREE.TorusGeometry(sr * 1.04, sr * 0.09, 12, 40), short); c.position.copy(e); c.quaternion.setFromUnitVectors(V(0, 0, 1), B.clone().sub(A).normalize()); g.add(c); const f = foot(skin, slip, s, fk); f.position.set(s * feet[i], 0, lean[i]); f.rotation.y = s * turn; g.add(f); } }
// Print on the front of a shirt: a slightly larger copy of the front half with flat UVs.
function print(geo, w, cx, cy, draw) { const g = geo.clone(), p = g.attributes.position, n = g.attributes.normal, uv = g.attributes.uv, I = []; for (let i = 0; i < p.count; i++) { uv.setXY(i, 0.5 + (p.getX(i) - cx) / w, 0.5 + (p.getY(i) - cy) / w); } const id = g.index.array; for (let i = 0; i < id.length; i += 3) { if ([0, 1, 2].every((k) => p.getZ(id[i + k]) > 0.02 && Math.abs(uv.getX(id[i + k]) - 0.5) < 0.5 && Math.abs(uv.getY(id[i + k]) - 0.5) < 0.5)) I.push(id[i], id[i + 1], id[i + 2]); } for (let i = 0; i < p.count; i++) p.setXYZ(i, p.getX(i) + n.getX(i) * 0.002, p.getY(i) + n.getY(i) * 0.002, p.getZ(i) + n.getZ(i) * 0.002); g.setIndex(I); const m = mesh(g, new THREE.MeshStandardMaterial({ map: canvasTex(768, 768, draw), transparent: true, roughness: 0.8, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })); m.castShadow = false; return m; }

// ---------- MAT TAHU ----------
export const MAT_FACE = {
  yakin: { open: [0.84, 0.72], low: 0.12, look: [0.1, 0.05], brows: [{ up: 0.1, tilt: -0.04, arch: 0.1 }, { up: -0.03, tilt: 0.09, arch: 0.02 }], mouth: { x: 0.05, y: -0.4, w: 0.3, top: -0.05, bot: -0.24, tilt: 0.12, teeth: 0.085 } },
  terkejut: { open: [1.3, 1.3], look: [0, 0], iris: 0.34, brows: [{ up: 0.13, arch: 0.11 }, { up: 0.13, arch: 0.11 }], mouth: { y: -0.44, w: 0.17, top: 0.13, bot: -0.3, teeth: 0.07 } },
  menyesal: { open: [0.78, 0.78], look: [-0.25, -0.4], iris: 0.6, brows: [{ up: 0.02, tilt: -0.14, arch: 0.03 }, { up: 0.02, tilt: -0.14, arch: 0.03 }], mouth: { y: -0.52, w: 0.17, top: 0.05, line: "wavy" } },
  gelak: { open: [0.5, 0.5], happy: true, brows: [{ up: 0.07, arch: 0.12 }, { up: 0.07, arch: 0.12 }], mouth: { y: -0.34, w: 0.36, top: -0.02, bot: -0.42, teeth: 0.1 } },
};
const face = (g, H, f, skin, browMat, eyeO, browO) => { for (const [i, s] of [-1, 1].entries()) { g.add(eye(H, s, { ...eyeO, open: f.open[i], low: f.low || 0, look: f.look || [0, 0], iris: f.iris || eyeO.iris || 0.56, happy: f.happy, skin })); g.add(brow(H, s, browMat, { ...browO, ...f.brows[i] })); } };
export function makeMat({ face: fk = "yakin", arms = "bangga", head = [0, 0, 0] } = {}) {
  const C = COL.mat, g = new THREE.Group(), skin = skinMat(C.skin), red = cloth(C.shirt), hair = hairMat(C.hair), f = MAT_FACE[fk];
  legs(g, { hip: 0.105, top: 0.5, r: 0.072, skin, short: cloth(C.shorts), shortLen: 0.55, sr: 0.118, slip: C.slip, fk: 0.1, feet: [0.15, 0.17] });
  const hips = mesh(body([[0.02, 0.4], [0.16, 0.41], [0.212, 0.46], [0.215, 0.54]], { flat: 0.85 }), cloth(C.shorts)); g.add(hips);
  const tg = body([[0.2, 0.47], [0.238, 0.475], [0.243, 0.52], [0.243, 0.62], [0.225, 0.74], [0.19, 0.85], [0.125, 0.915], [0.07, 0.935]], { flat: 0.84, belly: 0.045, by: 0.62, bw: 0.13, folds: 0.012 }); g.add(mesh(tg, red));
  // the joke on his shirt: "tahu" also means tofu
  g.add(print(tg, 0.3, 0, 0.69, (c, S) => { c.scale(S / 100, S / 100); c.lineJoin = "round"; const poly = (P, q) => { c.beginPath(); P.forEach(([x, y], i) => c[i ? "lineTo" : "moveTo"](x, y)); c.closePath(); c.fillStyle = q; c.fill(); c.strokeStyle = q; c.lineWidth = 5; c.stroke(); }; poly([[24, 42], [40, 27], [80, 27], [66, 42]], "#fffdf3"); poly([[24, 42], [66, 42], [66, 78], [24, 78]], "#fbeecb"); poly([[66, 42], [80, 27], [80, 62], [66, 78]], "#e5cf9c"); c.fillStyle = "#3a2018"; for (const x of [36, 54]) { c.beginPath(); c.ellipse(x, 56, 3, 4.2, 0, 0, 7); c.fill(); } c.strokeStyle = "#3a2018"; c.lineWidth = 2.6; c.lineCap = "round"; c.beginPath(); c.arc(45, 61, 6, 0.3, Math.PI - 0.3); c.stroke(); c.fillStyle = "rgba(240,110,90,.55)"; for (const x of [30, 60]) { c.beginPath(); c.arc(x, 63, 3.4, 0, 7); c.fill(); } }));
  const collar = mesh(new THREE.TorusGeometry(0.083, 0.017, 14, 48), red, 0, 0.925, 0.0); collar.rotation.x = Math.PI / 2 + 0.12; collar.scale.y = 0.92; g.add(collar); g.add(mesh(new THREE.CylinderGeometry(0.066, 0.075, 0.12, 32), skin, 0, 0.94, 0));
  const A = { r: 0.056, skin, sleeve: red, slen: 0.42, sr: 0.087 }, L = V(-0.185, 0.815, 0), R = V(0.185, 0.815, 0);
  const P = { bangga: [{ el: V(-0.41, 0.66, 0.0), wr: V(-0.235, 0.53, 0.13), hand: "fist", palm: V(0, 1, -0.3) }, { el: V(0.37, 0.62, 0.12), wr: V(0.215, 0.74, 0.3), hand: "thumb", palm: V(-0.2, 0, -1), fdir: V(-0.9, 0.1, 0.05), thumb: -1 }],
    terkejut: [{ el: V(-0.42, 0.72, 0.12), wr: V(-0.47, 0.98, 0.22), hand: "open", palm: V(0.2, 0, 1) }, { el: V(0.42, 0.72, 0.12), wr: V(0.47, 0.98, 0.22), hand: "open", palm: V(-0.2, 0, 1) }],
    menyesal: [{ el: V(-0.3, 0.6, 0.02), wr: V(-0.24, 0.42, 0.14), hand: "relax", palm: V(1, 0, 0) }, { el: V(0.3, 0.6, 0.02), wr: V(0.24, 0.42, 0.14), hand: "relax", palm: V(-1, 0, 0) }],
    gelak: [{ el: V(-0.39, 0.6, 0.08), wr: V(-0.2, 0.53, 0.25), hand: "relax", palm: V(0.2, 0.1, -1) }, { el: V(0.42, 0.7, 0.1), wr: V(0.44, 0.96, 0.2), hand: "open", palm: V(-0.3, 0, 1) }] }[arms];
  g.add(arm({ ...A, sh: L, s: 1, ...P[0] }), arm({ ...A, sh: R, s: -1, ...P[1] }));
  const h = new THREE.Group(), H = headShape(0.4, { cheek: 0.035, jaw: 0.1 }); h.position.set(0, 1.315, 0.015); h.rotation.set(...head); h.add(mesh(H.geo(new THREE.SphereGeometry(1, 96, 72)), skin), ears(H, skin));
  face(h, H, f, skin, hair, { az: 0.37, el: 0.08, r: 0.245 }, { y: 0.45, len: 0.19, r: 0.058 });
  const no = mesh(new THREE.SphereGeometry(0.056, 32, 24), skin); no.scale.set(1.25, 0.95, 0.95); no.position.copy(H.at(0, -0.17, 0.016)); h.add(no);
  h.add(facePatch(H, (c) => { blush(c, -0.62, -0.28, 0.26); blush(c, 0.62, -0.28, 0.26); mouth(c, f.mouth); if (fk === "menyesal") { c.fillStyle = "rgba(160,215,255,.9)"; } }));
  h.add(hairShell(H, hair, (az) => { const a = Math.abs(az); return a < 1.15 ? 0.93 - 0.2 * ss(0.5, 1.1, a) : a < 1.5 ? lerp(0.73, 0.0, ss(1.15, 1.4, a)) : lerp(0.0, -0.42, ss(1.6, 2.3, a)); }));
  // jambul: thick swept tufts
  const tufts = [[0, 0.99, 0, 0.3, 0.13, 0.125], [-0.3, 1.0, -0.1, 0.26, 0.1, 0.115], [0.33, 1.0, 0.13, 0.27, 0.13, 0.11], [0.68, 1.02, 0.2, 0.2, 0.07, 0.09], [-0.66, 1.03, -0.17, 0.18, 0.04, 0.09], [0.1, 1.15, 0.1, 0.26, 0.02, 0.12], [-0.3, 1.2, -0.05, 0.22, -0.02, 0.11]];
  for (const [az, el, dx, dy, dz, r] of tufts) { const b = H.at(az, el, -0.03), up = V(dx * 0.35, dy * 0.62, dz * 0.8); h.add(mesh(limb([b.clone().add(V(0, -0.02, -0.05)), b.clone().add(V(0, 0.05, 0.03)), b.clone().add(up), b.clone().add(V(dx * 1.05 + 0.06, dy, dz * 0.45))], [r * 0.95, r, r * 0.72, 0.012], { seg: 40, rad: 24 }), hair)); }
  g.add(h); g.userData.head = h; return g;
}

// ---------- TOK ----------
const pelikat = () => { const t = canvasTex(512, 512, (c, S) => { c.fillStyle = "#3b2a5c"; c.fillRect(0, 0, S, S); const line = (o, w, q) => { c.fillStyle = q; c.fillRect(o, 0, w, S); c.fillRect(0, o, S, w); }; c.globalAlpha = 0.75; line(40, 120, "#7c3b62"); line(300, 70, "#2b6f78"); c.globalAlpha = 0.95; line(200, 12, "#f3e3c0"); line(232, 6, "#f3e3c0"); line(420, 10, "#f0b64a"); line(470, 5, "#f3e3c0"); }); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(6, 2.2); return t; };
export function makeTok({ head = [0, 0, 0], eyes } = {}) {
  const C = COL.tok, g = new THREE.Group(), skin = skinMat(C.skin), white = new THREE.MeshPhysicalMaterial({ color: C.hair, roughness: 0.75, sheen: 0.5, sheenColor: new THREE.Color(0xffffff) }), teal = cloth(C.shirt);
  for (const s of [-1, 1]) { g.add(mesh(limb([V(s * 0.09, 0.3, 0), V(s * 0.1, 0.18, 0.005), V(s * 0.108, 0.035, 0)], [0.07, 0.06, 0.052]), skin)); const f = foot(skin, C.slip, s, 0.095); f.position.set(s * 0.11, 0, 0); f.rotation.y = s * 0.25; g.add(f); }
  g.add(mesh(body([[0.02, 0.135], [0.2, 0.13], [0.212, 0.15], [0.214, 0.28], [0.225, 0.42], [0.222, 0.56]], { flat: 0.82, folds: 0.045 }), new THREE.MeshPhysicalMaterial({ map: pelikat(), roughness: 0.85, sheen: 0.3, side: 2 })));
  const tg = body([[0.205, 0.44], [0.246, 0.445], [0.25, 0.49], [0.246, 0.6], [0.222, 0.72], [0.185, 0.81], [0.12, 0.87], [0.066, 0.89]], { flat: 0.86, belly: 0.06, by: 0.58, bw: 0.13, folds: 0.016 }); g.add(mesh(tg, teal));
  g.add(print(tg, 0.34, 0, 0.72, (c, S) => { c.scale(S / 100, S / 100); c.fillStyle = "rgba(10,70,60,.55)"; c.fillRect(44, 0, 12, 74); c.fillStyle = "#f6d77a"; for (const y of [22, 38, 54]) { c.beginPath(); c.arc(50, y, 2.8, 0, 7); c.fill(); } }));
  const col = mesh(new THREE.TorusGeometry(0.08, 0.02, 14, 48), teal, 0, 0.885, 0.008); col.rotation.x = Math.PI / 2 + 0.2; g.add(col, mesh(new THREE.CylinderGeometry(0.062, 0.072, 0.12, 32), skin, 0, 0.9, 0.01));
  const A = { r: 0.054, skin, sleeve: teal, slen: 0.84, sr: 0.075 }, stickTop = V(0.33, 0.56, 0.27);
  g.add(arm({ ...A, sh: V(-0.185, 0.775, 0), el: V(-0.37, 0.61, -0.09), wr: V(-0.2, 0.52, -0.2), hand: "relax", palm: V(0, 0, -1), s: 1 }), arm({ ...A, sh: V(0.185, 0.775, 0), el: V(0.335, 0.6, 0.06), wr: stickTop.clone().add(V(0, 0.045, -0.055)), hand: "grip", palm: V(0, -1, 0.1), fdir: V(0, 0.05, 1), s: -1 }));
  const wood = gloss(0x7a4a26, 0.45); g.add(mesh(limb([V(0.34, 0.012, 0.3), V(0.345, 0.3, 0.29), stickTop.clone(), stickTop.clone().add(V(0, 0.045, 0.02)), stickTop.clone().add(V(0, 0.05, 0.1)), stickTop.clone().add(V(0, 0.0, 0.14))], [0.019, 0.021, 0.023, 0.024, 0.024, 0.02], { seg: 80 }), wood));
  const h = new THREE.Group(), H = headShape(0.38, { cheek: 0.02, jaw: 0.12, tall: 1.02 }); h.position.set(0, 1.235, 0.05); h.rotation.set(...head); h.add(mesh(H.geo(new THREE.SphereGeometry(1, 96, 72)), skin), ears(H, skin, -0.08, 1.15));
  face(h, H, { open: eyes || [0.88, 0.88], low: 0.1, look: [-0.22, 0.05], brows: [{ up: 0.02, tilt: -0.1, arch: 0.05 }, { up: 0.02, tilt: -0.1, arch: 0.05 }] }, skin, white, { az: 0.35, el: 0.05, r: 0.205 }, { y: 0.4, len: 0.21, r: 0.085 });
  const no = mesh(new THREE.SphereGeometry(0.066, 32, 24), skin); no.scale.set(1.3, 1.0, 1.0); no.position.copy(H.at(0, -0.17, 0.022)); h.add(no);
  h.add(facePatch(H, (c) => { blush(c, -0.6, -0.26, 0.24, 0.32); blush(c, 0.6, -0.26, 0.24, 0.32); c.strokeStyle = "rgba(95,45,22,.5)"; c.lineWidth = 0.016; for (const s of [-1, 1]) { for (const [a, b] of [[0.06, 0.1], [0.0, 0.0], [-0.06, -0.1]]) { c.beginPath(); c.moveTo(s * 0.66, 0.04 + a); c.lineTo(s * 0.77, 0.04 + b + a * 0.3); c.stroke(); } } mouth(c, { y: -0.47, w: 0.2, top: -0.05, bot: -0.14, teeth: 0.05 }); }));
  // moustache and beard
  for (const s of [-1, 1]) h.add(mesh(limb([H.at(s * 0.02, -0.36, 0.012), H.at(s * 0.2, -0.36, 0.03), H.at(s * 0.4, -0.46, 0.022), H.at(s * 0.5, -0.6, 0.014)], [0.03, 0.042, 0.03, 0.008]), white));
  for (const [az, L, r] of [[0, 0.2, 0.1], [-0.3, 0.13, 0.085], [0.3, 0.13, 0.085], [-0.66, 0.06, 0.055], [0.66, 0.06, 0.055]]) { const b = H.at(az, -0.86, 0.0); h.add(mesh(limb([b.clone().add(V(0, 0.05, -0.05)), b.clone().add(V(-b.x * 0.15, -L * 0.35, -0.02)), b.clone().add(V(-b.x * 0.6, -L, 0.015))], [r * 0.9, r, 0.01], { seg: 28 }), white)); }
  h.add(hairShell(H, white, (az) => { const a = Math.abs(az); return a < 1.25 ? 0.9 : a < 1.5 ? lerp(0.9, 0.05, ss(1.25, 1.45, a)) : lerp(0.05, -0.4, ss(1.6, 2.3, a)); }, 1.05));
  const ck = 0.38, cap = mesh(body([[0.985, 0.43], [1.0, 0.45], [0.99, 0.55], [0.94, 0.76], [0.86, 0.91], [0.7, 1.01], [0.4, 1.06], [0.001, 1.07]].map(([r, y]) => [r * ck * 0.985, y * ck]), { flat: 0.97 }), new THREE.MeshPhysicalMaterial({ color: C.cap, roughness: 0.85, sheen: 0.4 })); cap.rotation.x = -0.1; cap.position.y = 0.012; const band = mesh(new THREE.TorusGeometry(ck * 0.982, 0.009, 12, 96), new THREE.MeshStandardMaterial({ color: 0xd9b45a, roughness: 0.6 })); band.rotation.x = Math.PI / 2 - 0.1; band.scale.y = 0.975; band.position.set(0, ck * 0.53 + 0.012, -0.016); h.add(cap, band);
  // round glasses, low on the nose
  const gm = gloss(0x2a2320, 0.3); for (const s of [-1, 1]) { const q = H.at(s * 0.35, -0.02, 0.062), r = mesh(new THREE.TorusGeometry(0.098, 0.0085, 14, 64), gm); r.position.copy(q); r.rotation.y = s * 0.2; h.add(r); h.add(mesh(limb([q.clone().add(V(s * 0.095, 0.01, -0.02)), q.clone().add(V(s * 0.17, 0.02, -0.12)), H.at(s * 1.42, 0.0, 0.02)], [0.0075, 0.0075, 0.0075], { rad: 10 }), gm)); } const bq = H.at(0, -0.02, 0.05); h.add(mesh(limb([V(-0.045, bq.y + 0.005, bq.z + 0.012), V(0, bq.y + 0.022, bq.z + 0.018), V(0.045, bq.y + 0.005, bq.z + 0.012)], [0.0075, 0.0075, 0.0075], { rad: 10 }), gm));
  g.add(h); g.userData.head = h; return g;
}

// ---------- ADIK ----------
export function makeAdik({ head = [0, 0, 0] } = {}) {
  const C = COL.adik, g = new THREE.Group(), skin = skinMat(C.skin), yel = cloth(C.shirt), hair = hairMat(C.hair), pink = gloss(C.slip, 0.4);
  legs(g, { hip: 0.08, top: 0.34, r: 0.058, skin, short: cloth(C.shorts), shortLen: 0.55, sr: 0.093, slip: C.slip, fk: 0.082, feet: [0.11, 0.11] });
  g.add(mesh(body([[0.02, 0.27], [0.12, 0.275], [0.168, 0.32], [0.17, 0.38]], { flat: 0.86 }), cloth(C.shorts)));
  const tg = body([[0.17, 0.315], [0.203, 0.32], [0.205, 0.36], [0.19, 0.46], [0.165, 0.55], [0.14, 0.61], [0.095, 0.65], [0.055, 0.665]], { flat: 0.86, belly: 0.022, by: 0.42, bw: 0.1, folds: 0.025 }); g.add(mesh(tg, yel));
  g.add(print(tg, 0.22, 0, 0.49, (c, S) => { c.scale(S / 100, S / 100); c.fillStyle = "#fff8e6"; for (let i = 0; i < 6; i++) { const a = i / 6 * 6.283; c.beginPath(); c.arc(50 + Math.cos(a) * 17, 50 + Math.sin(a) * 17, 12, 0, 7); c.fill(); } c.fillStyle = "#ff7a3d"; c.beginPath(); c.arc(50, 50, 11, 0, 7); c.fill(); }));
  const col = mesh(new THREE.TorusGeometry(0.066, 0.014, 14, 48), yel, 0, 0.66, 0); col.rotation.x = Math.PI / 2 + 0.12; g.add(col, mesh(new THREE.CylinderGeometry(0.05, 0.058, 0.1, 32), skin, 0, 0.67, 0));
  const A = { r: 0.045, skin, sleeve: yel, slen: 0.4, sr: 0.07 };
  g.add(arm({ ...A, sh: V(-0.135, 0.575, 0), el: V(-0.285, 0.5, 0.04), wr: V(-0.37, 0.67, 0.1), hand: "open", palm: V(0, 0, 1), s: 1 }), arm({ ...A, sh: V(0.135, 0.575, 0), el: V(0.235, 0.43, 0.0), wr: V(0.235, 0.29, 0.08), hand: "relax", palm: V(-1, 0, 0), s: -1 }));
  const h = new THREE.Group(), H = headShape(0.345, { cheek: 0.06, jaw: 0.08, tall: 0.98 }); h.position.set(0, 0.985, 0.01); h.rotation.set(...head); h.add(mesh(H.geo(new THREE.SphereGeometry(1, 96, 72)), skin), ears(H, skin, -0.1, 0.95));
  face(h, H, { open: [1.12, 1.12], low: 0, look: [-0.2, 0.18], brows: [{ up: 0.06, arch: 0.09 }, { up: 0.06, arch: 0.09 }] }, skin, hair, { az: 0.38, el: 0.02, r: 0.262, iris: 0.66, lashes: 3 }, { y: 0.37, len: 0.14, r: 0.036 });
  const no = mesh(new THREE.SphereGeometry(0.036, 32, 24), skin); no.scale.set(1.25, 0.95, 0.9); no.position.copy(H.at(0, -0.22, 0.008)); h.add(no);
  h.add(facePatch(H, (c) => { blush(c, -0.64, -0.3, 0.27, 0.5); blush(c, 0.64, -0.3, 0.27, 0.5); mouth(c, { y: -0.42, w: 0.25, top: -0.03, bot: -0.27, teeth: 0.085, gap: 1 }); }));
  h.add(hairShell(H, hair, (az) => { const a = Math.abs(az); return a < 1.2 ? 0.74 + 0.05 * Math.cos(az * 2) : a < 1.5 ? lerp(0.7, 0.0, ss(1.15, 1.42, a)) : lerp(0.0, -0.4, ss(1.6, 2.3, a)); }, 1.07));
  for (const [az, w, r] of [[-0.52, -0.1, 0.085], [-0.18, -0.05, 0.088], [0.16, 0.03, 0.088], [0.5, 0.09, 0.085]]) { const a = H.at(az * 0.8, 0.98, 0.0), b = H.at(az, 0.84, 0.026), c = H.at(az + w, 0.66, 0.014); h.add(mesh(limb([a, b, c], [r * 0.8, r * 0.75, 0.012], { seg: 30, flat: 0.55 }), hair)); }
  for (const s of [-1, 1]) { const b = H.at(s * 1.32, 0.62, 0.03), t = mesh(new THREE.TorusGeometry(0.043, 0.02, 14, 32), pink); t.position.copy(b).add(V(s * 0.02, 0.012, 0)); t.quaternion.setFromUnitVectors(V(0, 0, 1), V(s * 0.85, 0.55, 0).normalize()); h.add(t); for (const [k, q, L] of [[0, 0, 1], [0.035, 0.035, 0.85], [-0.035, 0.02, 0.9]]) h.add(mesh(limb([b.clone(), b.clone().add(V(s * 0.09, 0.07, k)), b.clone().add(V(s * 0.19, 0.03 - q, k * 1.3)), b.clone().add(V(s * (0.235 + q), -0.14 * L - 0.02, k))], [0.035, 0.07, 0.066, 0.01], { seg: 36 }), hair)); }
  g.add(h); g.userData.head = h; return g;
}
