// "Harga Mengundi": MERAH BIRU in real 3D. Every frame is a pure function of time: renderAt(t).
import { THREE, createEngine, loadFont3D, textGeo, merge, rbox, canvasTex, clamp, seg, lerp, eio, eout, eexp, ein, eback, hash, COL } from "./engine.js";
import { CAPS } from "./caps.js";
export const DURATION = 58.8;
const qs = new URLSearchParams(location.search), vars = window.__hyperframes?.getVariables?.() || {};
const scale = Number(qs.get("scale")) || Number(vars.previewScale) || 1, layer = qs.get("layer") || "all"; // all | plate | caps
if (layer === "caps") document.documentElement.style.background = document.body.style.background = "transparent";
await Promise.all(["700 50px Inter", "900 50px Inter"].map((f) => document.fonts.load(f)));
await loadFont3D("assets/font3d.json");
const E3 = await createEngine(document.getElementById("gl"), { W: 1080, H: 1920, scale }), { scene, root, camera, post, bgU, flU } = E3;
const V = (...a) => new THREE.Vector3(...a), M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), EU = new THREE.Euler();
// ---------- materials ----------
const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: .28, metalness: .35, ...o });
const mW = std(0xd6dcf2, { roughness: .3, metalness: .1, envMapIntensity: .6 }), mB = std(COL.blue, { emissive: 0x0b2a9a, emissiveIntensity: .9 }), mR = std(COL.red, { emissive: 0x7a1216, emissiveIntensity: .8 });
const mN = std(0x18223f, { roughness: .3, metalness: .6 }), mD = std(0x0c1222, { roughness: .35, metalness: .7 }), mV = std(0x8c94ad, { vertexColors: true, roughness: .4, metalness: .15 });
const glow = (c, k = 3) => new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), fog: false });
const gB = glow(COL.blue, 4), gR = glow(COL.red, 3.2), gW = glow(0xffffff, 2.2);
const mesh = (g, m, p, par) => { const o = new THREE.Mesh(g, m); if (p) o.position.set(...p); (par || root).add(o); return o; };
const G = () => { const g = new THREE.Group(); root.add(g); g.visible = false; return g; };
const T3 = (s, m, o, par, p) => mesh(textGeo(s, o), m, p, par);
const inst = (g, m, n, par, col) => { const o = new THREE.InstancedMesh(g, m, n); o.frustumCulled = false; if (col) for (let i = 0; i < n; i++) o.setColorAt(i, new THREE.Color(0xffffff)); par.add(o); return o; };
const put = (im, i, x, y, z, rx = 0, ry = 0, rz = 0, s = 1) => { Q.setFromEuler(EU.set(rx, ry, rz)); M4.compose(V(x, y, z), Q, typeof s === "number" ? V(s, s, s) : V(...s)); im.setMatrixAt(i, M4); };
const done = (im) => { im.instanceMatrix.needsUpdate = true; if (im.instanceColor) im.instanceColor.needsUpdate = true; };
const ringG = new THREE.TorusGeometry(1, .018, 10, 120); ringG.rotateX(Math.PI / 2);
const wave = (par, m) => { const r = mesh(ringG, m.clone(), [0, .04, 0], par); r.material.transparent = true; return (t, a, R = 9, d = .8) => { const k = seg(t, a, a + d); r.visible = k > 0 && k < 1; r.scale.setScalar(.2 + R * eout(k)); r.material.opacity = 1 - k; }; };
// burst of glowing sparks
function sparks(par, n, m, seed = 1) { const im = inst(new THREE.BoxGeometry(.05, .05, .34), m, n, par);
  return (t, a, o, sp = 9, d = 1.1) => { const q = t - a; im.visible = q > 0 && q < d; if (!im.visible) return; for (let i = 0; i < n; i++) { const th = hash(i + seed) * 6.283, ph = (hash(i * 3 + seed) - .35) * 2.4, v = sp * (.35 + hash(i * 7 + seed));
      const vx = Math.cos(th) * Math.cos(ph) * v, vy = Math.sin(ph) * v, vz = Math.sin(th) * Math.cos(ph) * v, e = (1 - Math.exp(-q * 3)) / 3, x = o[0] + vx * e, y = Math.max(.05, o[1] + vy * e - 3 * q * q), z = o[2] + vz * e;
      put(im, i, x, y, z, -ph, Math.atan2(vx, vz), 0, 1 - q / d); } done(im); }; }
// floating dust, always on
const dust = inst(new THREE.OctahedronGeometry(.022), glow(COL.blue2, 1.6), 160, root);
function runDust(t, c) { for (let i = 0; i < 160; i++) { const x = (hash(i) - .5) * 16, z = (hash(i + 500) - .5) * 18, y = (hash(i + 900) * 9 + t * (.15 + hash(i + 40) * .3)) % 9; put(dust, i, c.x + x + Math.sin(t * .6 + i) * .3, y, c.z + z, 0, 0, 0, .5 + hash(i + 77) * 1.3); } done(dust); }
// ballot paper + box
const paperT = canvasTex(256, 340, (c, w, h) => { c.fillStyle = "#eef0ff"; c.fillRect(0, 0, w, h); c.fillStyle = "#b9c3e6"; for (let i = 0; i < 3; i++) { c.fillRect(24, 34 + i * 100, 120, 16); c.fillRect(24, 62 + i * 100, 80, 10); c.strokeStyle = "#5b6582"; c.lineWidth = 5; c.strokeRect(168, 28 + i * 100, 62, 62); } c.strokeStyle = "#2f6bff"; c.lineWidth = 13; c.lineCap = "round"; c.beginPath(); c.moveTo(180, 140); c.lineTo(218, 178); c.moveTo(218, 140); c.lineTo(180, 178); c.stroke(); });
const paperM = new THREE.MeshStandardMaterial({ map: paperT, side: 2, roughness: .7, emissive: 0xffffff, emissiveMap: paperT, color: 0x9aa3c0, emissiveIntensity: .1 });
const paperG = new THREE.PlaneGeometry(.6, .8, 1, 6); { const p = paperG.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, .05 * Math.cos(p.getY(i) * 3.5)); paperG.computeVertexNormals(); }
function ballotBox(par, main, gl, label, lw) { const g = new THREE.Group(); par.add(g); const w = 2.5, h = 1.9, d = 1.7, e = .035;
  mesh(rbox(w, h, d, .14, .05), main, [0, h / 2, 0], g); mesh(rbox(w + .18, .16, d + .18, .07, .03), mW, [0, h + .03, 0], g); mesh(new THREE.BoxGeometry(1.15, .03, .2), gl, [0, h + .115, 0], g); mesh(new THREE.BoxGeometry(1.02, .04, .1), new THREE.MeshBasicMaterial({ color: 0 }), [0, h + .12, 0], g);
  for (const y of [.12, h - .14]) mesh(new THREE.BoxGeometry(w - .2, e, .02), gl, [0, y, d / 2 + .01], g);
  g.lab = T3(label, mW, { width: lw, depth: .1, bevel: .015 }, g, [0, 0, d / 2 + .06]); g.lab.position.y = h / 2 - g.lab.geometry.userData.h / 2; g.h = h; return g; }
// ballots flying into a slot: im slots i0..i0+n
function feed(im, i0, n, t, a, every, o, seed = 0, spread = 3) { for (let i = 0; i < n; i++) { const st = a + i * every, per = n * every, k0 = (t - st) / 1.15, q = t < st ? -1 : ((t - st) % per) / 1.15; if (q < 0 || q > 1) { put(im, i0 + i, 0, -50, 0); continue; }
    const n0 = Math.floor((t - st) / per) + i * 13 + seed, sx = (hash(n0) - .5) * 2 * spread, sy = 5 + hash(n0 + 5) * 2.5, sz = 2 + hash(n0 + 9) * 2.5, k = seg(q, 0, .8), e = eio(k), dn = seg(q, .8, 1);
    put(im, i0 + i, o[0] + sx * (1 - e), o[1] + .55 + (sy) * (1 - e) + Math.sin(e * 3.14) * .6 - dn * 1.0, o[2] + sz * (1 - e), (1 - e) * (3 + hash(n0) * 4), (1 - e) * 5 * (hash(n0 + 2) - .5), (1 - e) * 2 * (hash(n0 + 3) - .5)); } }

// ========== S1 hook: RM1.08 BILION + notes, ballot box ==========
const s1 = G(), numT = T3("RM1.08", mW, { width: 4.7, depth: .75, bevel: .05 }, s1), bilT = T3("BILION", mB, { width: 3.6, depth: .6, bevel: .045 }, s1);
const noteT = canvasTex(256, 128, (c) => { c.fillStyle = "#dfe6ff"; c.fillRect(0, 0, 256, 128); c.strokeStyle = "#2f6bff"; c.lineWidth = 8; c.strokeRect(10, 10, 236, 108); c.beginPath(); c.arc(128, 64, 34, 0, 7); c.stroke(); c.fillStyle = "#2f6bff"; c.font = "900 34px Inter"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("RM", 128, 66); });
const noteM = new THREE.MeshStandardMaterial({ map: noteT, side: 2, roughness: .6, emissive: 0xffffff, emissiveMap: noteT, color: 0x8f9abf, emissiveIntensity: .06 }), noteG = new THREE.PlaneGeometry(.8, .4, 6, 1); { const p = noteG.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, .05 * Math.sin(p.getX(i) * 7)); noteG.computeVertexNormals(); }
const notes = inst(noteG, noteM, 150, s1), box1 = ballotBox(s1, mN, gB, "PRU16", 1.75), pap1 = inst(paperG, paperM, 9, s1), wv1 = wave(s1, gB), sp1 = sparks(s1, 60, gB, 3), wv1b = wave(s1, glow(0xffffff, 1.1));
function rainNotes(im, n, t, t0, boom) { for (let i = 0; i < n; i++) { const a = hash(i) * 6.283, r = 2.6 + hash(i + 31) * 6, b = boom ? eexp(seg(t, t0 - .1, t0 + .9)) : 1, y = ((hash(i + 61) * 11 - (t - t0) * (.7 + hash(i + 8) * .9)) % 11 + 11) % 11;
    const x = Math.cos(a) * r * lerp(.25, 1, b), z0 = Math.sin(a) * r * .8 * lerp(.3, 1, b) - 1.5, z = Math.abs(x) < 3.2 && boom ? Math.min(z0, -1.9 - hash(i) * 2) : z0; put(im, i, x + Math.sin(t * 1.4 + i) * .3, y, z, t * (1 + hash(i + 3) * 2) + i, t * 1.2 + i * 2, Math.sin(t + i), 1); } done(im); }
function set1(t) { const k = eio(seg(t, 2.55, 3.25)); numT.position.set(0, lerp(2.15, 4.05, k), lerp(0, -.6, k)); numT.scale.setScalar(lerp(1, .8, k)); bilT.position.set(0, lerp(.75, 2.98, k), lerp(.15, -.4, k)); bilT.scale.setScalar(lerp(1, .62, k)); bilT.rotation.y = .1 * Math.sin(t * 1.3); numT.rotation.y = -.07 * Math.cos(t * 1.2);
  const p = seg(t, 1.12, 1.3); if (t < 2.4) { bilT.scale.setScalar(t < 1.12 ? .001 : lerp(2.4, 1, ein(p))); }
  rainNotes(notes, 150, t, 0, true); const r = seg(t, 2.7, 3.3); box1.visible = r > 0; box1.position.y = -2.4 * (1 - eback(r)); box1.scale.set(1, 1 + .07 * Math.sin(seg(t, 4.79, 5.1) * 9) * (1 - seg(t, 4.79, 5.1)), 1);
  feed(pap1, 0, 9, t, 2.75, .2, [0, box1.h, 0], 2); done(pap1); wv1(t, 1.28); wv1b(t, 4.79, 10); sp1(t, 1.28, [0, 1.3, .5]); }

// ========== S2a seats of the Dewan Rakyat: 218 filled, 30 BN lift off ==========
const s2 = G(), seatG = merge([[rbox(.36, .12, .36, .05, .02), 0xffffff].map((x, i) => (i ? x : (x.rotateX(Math.PI / 2), x))), [rbox(.36, .42, .09, .06, .02).translate(0, .22, .16), 0xffffff]]);
const seatM = std(0xffffff, { roughness: .45, metalness: .1, emissive: 0x05103a, emissiveIntensity: .4 }), seats = inst(seatG, seatM, 218, s2, true), SP = [];
{ const rows = [18, 22, 26, 31, 36, 40, 45]; rows.forEach((n, r) => { for (let i = 0; i < n; i++) { const a = Math.PI * (i / (n - 1)), R = 2.0 + r * .56; SP.push({ a, r, x: -Math.cos(a) * R, z: -Math.sin(a) * R, y: .3 + r * .27 }); } });
  [...SP].sort((p, q) => Math.abs(p.a - 1.95) - Math.abs(q.a - 1.95)).forEach((p, i) => (p.bn = i < 30 ? i : -1)); rows.forEach((n, r) => { const g = new THREE.RingGeometry(1.75 + r * .56, 2.31 + r * .56, 90, 1, 0, Math.PI); g.rotateX(-Math.PI / 2); mesh(g, mD, [0, .16 + r * .27, 0], s2); const e = new THREE.CylinderGeometry(1.75 + r * .56, 1.75 + r * .56, .27, 90, 1, true, Math.PI / 2, Math.PI); mesh(e, new THREE.MeshStandardMaterial({ color: 0x0c1222, side: 2, roughness: .5 }), [0, .03 + r * .27, 0], s2); }); }
const dais = T3("PARLIMEN", mW, { width: 2.7, depth: .25, bevel: .03 }, s2, [0, .02, .3]), cW = new THREE.Color(0x737c98), cR = new THREE.Color(0xff4a50), cT = new THREE.Color();
function set2(t) { SP.forEach((p, i) => { const ap = eback(seg(t, 5.3 + p.a * .12 + p.r * .03, 5.55 + p.a * .12 + p.r * .03)); let x = p.x, y = p.y, z = p.z, rx = 0, ry = Math.atan2(-p.x, -p.z) + Math.PI, rz = 0; cT.copy(cW);
    if (p.bn >= 0) { cT.lerp(cR, seg(t, 5.8, 6.0)); const a = 6.45 + p.bn * .022, q = Math.max(0, t - a), u = seg(t, a, a + 1.5); y += .35 * eout(seg(t, 6.0, 6.35)) + 3.2 * q + 4 * q * q * .5; x += (hash(i) - .5) * 5 * ein(u); z += 8 * ein(u); rx = q * 5 * (hash(i + 1) - .2); rz = q * 5 * (hash(i + 2) - .5); }
    put(seats, i, x, y, z, rx, ry, rz, Math.max(.001, ap)); seats.setColorAt(i, cT); }); done(seats); }

// ========== S2b BUBAR? vs TIDAK? ==========
const s3 = G(), tBu = T3("BUBAR?", mR, { width: 4.7, depth: .8, bevel: .05 }, s3), tTi = T3("TIDAK?", mB, { width: 4.7, depth: .8, bevel: .05 }, s3), sp3 = sparks(s3, 110, gW, 9), sp3r = sparks(s3, 60, gR, 19), wv3 = wave(s3, glow(0xffffff, 1.1));
const hitS = 9.24; function set3(t) { const k = ein(seg(t, 8.45, hitS)), o = eout(seg(t, hitS, hitS + .45)), hB = tBu.geometry.userData.h;
  const en = eexp(seg(t, 8.4, 8.8)), wd = Math.sin(Math.PI / 2 * seg(t, 8.75, 9.02)), k2 = ein(seg(t, 9.02, hitS)), yb = t < hitS ? lerp(3.7 + .7 * wd, 2.35, k2) : lerp(2.35, 2.95, o), yt = t < hitS ? lerp(.75 - .6 * wd, 2.25 - hB, k2) : lerp(2.25 - hB, .95, o), xi = 9 * (1 - en); const pB = Math.sin(Math.PI * seg(t, 10.38, 10.75)), pT = Math.sin(Math.PI * seg(t, 11.6, 11.95));
  const jit = t > hitS && t < 10.3 ? .05 * Math.sin(t * 70) * (1 - seg(t, hitS, 10.3)) : 0; tBu.position.set(jit - xi, yb, pB * 1.3); tTi.position.set(-jit + xi, yt, pT * 1.3); tBu.scale.setScalar(1 + .06 * pB); tTi.scale.setScalar(1 + .06 * pT); tBu.rotation.set(-.12 * Math.sin(t * 2), .13 * Math.sin(t * 1.7), .02 * Math.sin(t * 3)); tTi.rotation.set(.1 * Math.sin(t * 2.1), -.13 * Math.sin(t * 1.6), -.02 * Math.sin(t * 3));
  mB.emissiveIntensity = .9 + 1.2 * pT; mR.emissiveIntensity = .8 + 1.4 * pB; sp3(t, hitS, [0, 2.3, .5], 13); sp3r(t, hitS, [0, 2.3, .5], 9, 1.4); wv3(t, hitS, 12); }

// ========== S3a / S4a camps: portrait on a lit podium, verdict word slams ==========
const texL = new THREE.TextureLoader(), img = async (u) => { const t = await texL.loadAsync(u); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
const [tzZ, tzA] = await Promise.all([img("assets/photos/zahid-bw.png"), img("assets/photos/anwar-bw.png")]);
function camp(tex, m, gl, word, dk) { const g = G(), mk = std(dk, { roughness: .5, metalness: .2, envMapIntensity: .35 }), a = tex.image.width / tex.image.height, h = 4.3; const P = mesh(new THREE.PlaneGeometry(h * a, h), new THREE.MeshBasicMaterial({ map: tex, transparent: true, fog: false, color: 0xdfe3f2, alphaTest: .02 }), [0, .3 + h / 2, 0], g);
  mesh(new THREE.CylinderGeometry(2.3, 2.5, .3, 80), mD, [0, .15, 0], g); const r1 = mesh(ringG, gl, [0, .31, 0], g); r1.scale.setScalar(2.28); const halo = mesh(new THREE.TorusGeometry(2.25, .045, 12, 140), gl, [0, 2.9, -.9], g), halo2 = mesh(new THREE.TorusGeometry(2.6, .012, 8, 140), gl, [0, 2.9, -1.2], g);
  const back = [0, 1, 2, 3].map((i) => T3(word, mk, { width: 7.5, depth: .3 }, g, [0, .2 + i * 2.05, -5])); const w = T3(word, m, { width: 4.5, depth: .7, bevel: .05 }, g, [0, .35, 1.6]), sp = sparks(g, 60, gl, 5), wv = wave(g, gl);
  return { g, run(t, a, z) { const k = eback(seg(t, a, a + .5)); P.position.x = lerp(-3, 0, eout(seg(t, a - .1, a + .45))); P.scale.setScalar(1 + .012 * (t - a)); halo.scale.setScalar(Math.max(.01, k)); halo.rotation.z = t; halo2.scale.setScalar(Math.max(.01, k) * (1 + .04 * Math.sin(t * 5))); back.forEach((b, i) => { b.position.x = (i % 2 ? 1 : -1) * ((t - a) * .9 - 1.2); }); const q = seg(t, z, z + .16); w.visible = q > 0; w.scale.setScalar(lerp(3, 1, ein(q))); w.position.z = lerp(5, 1.6, ein(q)); w.rotation.x = -.12; sp(t, z + .15, [0, .4, 2.2], 6); if (t > a + 1.5) w.visible = false; wv(t, z + .15, 9); } }; }
const cZ = camp(tzZ, mR, gR, "BUBAR", 0x4a1015), cA = camp(tzA, mB, gB, "TIDAK", 0x0c2470);

// ========== S3c crowd raising ballots ==========
const s5 = G(), pawnG = merge([[new THREE.CapsuleGeometry(.2, .42, 4, 10).translate(0, .42, 0), 0xffffff], [new THREE.SphereGeometry(.17, 14, 10).translate(0, 1.02, 0), 0xffffff]]), NP = 340, pawns = inst(pawnG, std(0xffffff, { roughness: .5, metalness: .05 }), NP, s5, true), pp = inst(new THREE.PlaneGeometry(.34, .44), paperM, NP, s5);
const PC = [new THREE.Color(0x24366e), new THREE.Color(0x2f55c8), new THREE.Color(0x8d99c8), new THREE.Color(0x8e2c33)]; for (let i = 0; i < NP; i++) pawns.setColorAt(i, PC[Math.floor(hash(i * 5) * 4)]);
function set5(t, a) { for (let i = 0; i < NP; i++) { const c = i % 17, r = Math.floor(i / 17), x = (c - 8) * .72 + (r % 2) * .36 + (hash(i) - .5) * .2, z = 3 - r * .8, hop = Math.abs(Math.sin(t * 5 + hash(i) * 6)) * .14, up = eback(seg(t, a + .1 + r * .035 + hash(i) * .25, a + .4 + r * .035 + hash(i) * .25)); put(pawns, i, x, hop, z, 0, 0, Math.sin(t * 4 + i) * .06); put(pp, i, x + .26, hop + .75 + .75 * up, z + .08, 0, .3 * Math.sin(t * 5 + i), .18 * Math.sin(t * 6 + i * 2), Math.max(.001, up)); } done(pawns); done(pp); }

// ========== S4b five pillars ==========
const s6 = G(), pil = [0, 1, 2, 3, 4].map((i) => { const g = new THREE.Group(); s6.add(g); const h = 1.9 + i * .62, x = (i - 2) * 1.02; g.position.set(x, 0, 0); const m = mN.clone(), b = mesh(rbox(.86, h, .86, .1, .04), m, [0, h / 2, 0], g), c = mesh(rbox(.9, .07, .9, .05, .02).rotateX(0), gB.clone(), [0, h + .04, 0], g), n = T3(String(i + 1), mW, { height: .62, depth: .12, bevel: .015 }, g, [0, h - .95, .5]); return { g, m, c, h, i }; }), wv6 = wave(s6, gB), sp6 = sparks(s6, 60, gB, 21);
const P5 = [19.24, 19.45, 19.66, 19.88, 20.1]; function set6(t) { pil.forEach((p) => { const k = eback(seg(t, 18.6 + p.i * .07, 19.0 + p.i * .07)), l = seg(t, P5[p.i], P5[p.i] + .15); p.g.scale.set(1, Math.max(.001, k), 1); p.m.emissive.setHex(COL.blue); p.m.emissiveIntensity = .75 * l + .7 * Math.sin(Math.PI * seg(t, P5[p.i], P5[p.i] + .4)); p.c.visible = l > 0; p.g.position.y = .18 * Math.sin(Math.PI * seg(t, P5[p.i], P5[p.i] + .25)); }); wv6(t, 20.1, 9); sp6(t, 20.1, [2, 4.5, .5], 7); }
// ========== S4c GPS + GRS ==========
const s7 = G(), tGP = T3("GPS", mW, { width: 3.7, depth: .9, bevel: .06 }, s7), tGR = T3("GRS", mB, { width: 3.7, depth: .9, bevel: .06 }, s7), wv7 = wave(s7, glow(0xffffff, 1.1)), wv7b = wave(s7, gB), sp7 = sparks(s7, 60, gW, 31);
function set7(t) { const a = ein(seg(t, 20.72, 20.95)), b = ein(seg(t, 21.2, 21.45)), h = tGR.geometry.userData.h; const sq = (z) => Math.sin(Math.PI * seg(t, z, z + .3)) * .1; tGP.position.set(0, lerp(10, .05, a), .1); tGP.scale.set(1 + sq(20.95), 1 - sq(20.95) - sq(21.45), 1); tGR.position.set(0, lerp(11, h + .12, b), 0); tGR.scale.set(1 + sq(21.45), 1 - sq(21.45), 1); tGR.visible = t > 21.15; tGP.rotation.y = .1; tGR.rotation.y = -.12 + .03 * Math.sin(t * 2); wv7(t, 20.95); wv7b(t, 21.45, 11); sp7(t, 21.45, [0, h, .6]); }

// ========== S5a/b towers of cash ==========
const s8 = G(), bunG = merge([[new THREE.BoxGeometry(.94, .2, .46), 0xe6ebff], [new THREE.BoxGeometry(.2, .21, .47), 0x2f6bff]]), NB = 720, bun = inst(bunG, mV, NB, s8), notes8 = inst(noteG, noteM, 70, s8), TW = []; for (let c = 0; c < 24; c++) { const r = Math.floor(c / 6), i = c % 6; TW.push([(i - 2.5) * 1.12 + (r % 2) * .3, -r * .95 - .3, 12 + Math.floor(hash(c + 3) * 19)]); }
function set8(t) { let n = 0; TW.forEach(([x, z, h], c) => { for (let j = 0; j < 30; j++) { const a = 23.95 + j * .045 + hash(c) * .25, k = seg(t, a, a + .22); if (j >= h || n >= NB) { put(bun, n++, 0, -50, 0); continue; } put(bun, n++, x + (hash(c * 40 + j) - .5) * .05, .1 + j * .205 + 3.5 * (1 - eout(k)), z, 0, (hash(c * 40 + j) - .5) * .12, 0, k > 0 ? 1 : .001); } }); done(bun); rainNotes(notes8, 70, t, 24, false); }
// ========== S5c 200 schools ==========
const s9 = G(), roof = (() => { const s = new THREE.Shape(); s.moveTo(-.46, 0); s.lineTo(0, .3); s.lineTo(.46, 0); const g = new THREE.ExtrudeGeometry(s, { depth: .5, bevelEnabled: false }); g.translate(0, .42, -.25); return g; })();
const schG = merge([[new THREE.BoxGeometry(.8, .42, .42).translate(0, .21, 0), 0xe6ebff], [roof, 0x2f6bff], [new THREE.BoxGeometry(.14, .24, .03).translate(0, .12, .215), 0x0c1222], ...[-.27, .27].map((x) => [new THREE.BoxGeometry(.16, .13, .03).translate(x, .23, .215), 0x5b8cff]), [new THREE.BoxGeometry(.02, .5, .02).translate(.46, .25, .2), 0xeef0ff], [new THREE.BoxGeometry(.15, .1, .012).translate(.53, .46, .2), 0xe5484d]]);
const sch = inst(schG, mV, 200, s9); const schAt = (i) => { const c = i % 10, r = Math.floor(i / 10); return [(c - 4.5) * 1.12, 4 - r * .98]; }, schT = (i) => { const r = Math.floor(i / 10), c = i % 10; return 27.95 + r * .082 + Math.abs(c - 4.5) * .022; };
function set9(t) { for (let i = 0; i < 200; i++) { const [x, z] = schAt(i), a = schT(i), k = seg(t, a, a + .32), b = Math.sin(Math.PI * seg(t, 29.9 + (4 - z) * .02, 30.15 + (4 - z) * .02)) * .25; put(sch, i, x, b, z, 0, 0, 0, [Math.max(.001, eback(k)), Math.max(.001, eback(k) * (1 + .5 * Math.sin(Math.PI * k))), Math.max(.001, eback(k))]); } done(sch); }

// ========== S6 the budget book ==========
const s10 = G(), BW = 3.5, BH = 4.7, book = new THREE.Group(); s10.add(book); book.position.set(0, .5, 0);
const page = (hot) => canvasTex(1050, 1410, (c, w, h) => { c.fillStyle = "#eef0ff"; c.fillRect(0, 0, w, h); c.fillStyle = "#0a0f1f"; c.font = "900 92px Inter"; c.fillText("BELANJAWAN", 70, 150); c.fillStyle = "#2f6bff"; c.fillText("2027", 70, 245); c.fillStyle = "#5b6582"; c.font = "900 38px Inter"; c.fillText("SURUHANJAYA PILIHAN RAYA", 70, 325); c.fillStyle = "#c3cbe6"; for (let i = 0; i < 13; i++) if (i < 3 || i > 6) { const y = 400 + i * 74; c.fillRect(70, y, 380 + hash(i) * 170, 22); c.fillRect(w - 250, y, 180, 22); }
    c.fillStyle = hot ? "#e5484d" : "#dbe2f8"; c.fillRect(40, 625, w - 80, 280); c.fillStyle = hot ? "#fff" : "#0a0f1f"; c.font = "900 58px Inter"; c.fillText("Pilihan Raya Umum Ke-16", 75, 722); c.font = "900 98px Inter"; c.fillText("RM1,077,930,000", 74, 848); });
const pgM = (t) => new THREE.MeshBasicMaterial({ map: t, color: 0xd2d6e6, fog: false }); mesh(rbox(BW + .16, BH + .16, .12, .06, .03), mB, [0, BH / 2, -.34], book); mesh(new THREE.BoxGeometry(BW, BH, .5), std(0xcfd6ee, { roughness: .8, metalness: 0 }), [0, BH / 2, -.05], book);
mesh(new THREE.PlaneGeometry(BW, BH), pgM(page(false)), [0, BH / 2, .205], book); const hotT = page(true), hotG = new THREE.PlaneGeometry(1, BH), hot = mesh(hotG, pgM(hotT), [0, BH / 2, .21], book);
const cover = new THREE.Group(); book.add(cover); cover.position.set(-BW / 2 - .06, 0, .24); mesh(rbox(BW + .16, BH + .16, .1, .06, .03), mN, [BW / 2 + .06, BH / 2, .02], cover); const c1 = T3("BELANJAWAN", mW, { width: 2.9, depth: .08, bevel: .01 }, cover, [BW / 2 + .06, 3.35, .1]), c2 = T3("2027", mB, { width: 2.9, depth: .16, bevel: .02 }, cover, [BW / 2 + .06, 1.95, .13]); mesh(new THREE.BoxGeometry(2.9, .05, .04), gB, [BW / 2 + .06, 1.6, .1], cover);
const flipT = canvasTex(525, 705, (c, w, h) => { c.fillStyle = "#dfe5f8"; c.fillRect(0, 0, w, h); c.fillStyle = "#aab4d4"; for (let i = 0; i < 16; i++) { c.fillRect(36, 60 + i * 38, 180 + hash(i + 4) * 130, 13); c.fillRect(w - 130, 60 + i * 38, 90, 13); } });
const flips = [0, 1, 2, 3, 4].map((i) => { const g = new THREE.Group(); book.add(g); g.position.set(-BW / 2, 0, .215 + i * .003); mesh(new THREE.PlaneGeometry(BW, BH), new THREE.MeshStandardMaterial({ map: flipT, color: 0x9aa2bb, side: 2, roughness: .8, envMapIntensity: .5 }), [BW / 2, BH / 2, 0], g); return g; });
const stamp = new THREE.Group(); s10.add(stamp); mesh(rbox(2.5, .95, .3, .1, .04), mB, [0, 0, .15], stamp); mesh(new THREE.CylinderGeometry(.2, .3, 1.1, 30).rotateX(Math.PI / 2), mN, [0, 0, .85], stamp); mesh(new THREE.SphereGeometry(.42, 30, 20), mN, [0, 0, 1.6], stamp);
const inkT = canvasTex(900, 330, (c, w, h) => { c.strokeStyle = c.fillStyle = "#1d55f0"; c.lineWidth = 20; c.strokeRect(20, 20, w - 40, h - 40); c.font = "900 128px Inter"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("DAH LULUS", w / 2, h / 2 + 8); }), ink = mesh(new THREE.PlaneGeometry(2.7, .99), new THREE.MeshBasicMaterial({ map: inkT, transparent: true, fog: false }), [.25, 1.0, .23], book); ink.rotation.z = .1; const sp10 = sparks(s10, 70, gB, 41);
function set10(t) { book.position.y = .45 + .06 * Math.sin(t * 2) + lerp(-5.5, 0, eout(seg(t, 30.35, 31.0))); book.rotation.set(-.1, lerp(-1.5, -.22, eout(seg(t, 30.4, 31.8))) + .22 * eio(seg(t, 32.2, 33.2)) + .03 * Math.sin(t), 0); const o = eio(seg(t, 32.3, 33.0)); cover.rotation.y = -2.75 * o; flips.forEach((f, i) => { const k = eio(seg(t, 32.75 + i * .13, 33.25 + i * .13)); f.rotation.y = -2.7 * k; f.visible = o > .05 && k < .995; });
  const k = eio(seg(t, 34.05, 34.7)); hot.visible = k > 0; if (k > 0) { hot.scale.x = BW * k; hot.position.x = -BW / 2 + BW * k / 2; hotT.repeat.x = k; }
  const z = 37.28, dn = ein(seg(t, 36.95, z)), up = eout(seg(t, z + .14, z + .6)); stamp.visible = t > 36.9 && up < 1; stamp.position.set(.25, 1.48, lerp(7, .28, dn) + up * 5); stamp.position.y += up * 7; stamp.position.x += up * 2; stamp.rotation.set(0, 0, .1); ink.visible = t > z; sp10(t, z, [.25, 1.48, .5], 7); }

// ========== S7 dominoes -> Parliament ==========
const s11 = G(), MN = ["DIS 26", "JAN", "FEB", "MAC", "APR", "MEI", "JUN", "JUL", "OGO", "SEP", "OKT", "NOV", "DIS 27"], DZ = (i) => 9 - i * 1.62, DT = (i) => 39.3 + i * .148, DX = (z) => Math.sin(z * .2) * 1.0;
const dom = MN.map((m, i) => { const L = i === 12, w = L ? 2.7 : 1.7, h = L ? 4.3 : 2.7, g = new THREE.Group(); s11.add(g); const z = DZ(i) - (L ? .6 : 0); g.position.set(DX(z), 0, z - .17); g.rotation.order = "YXZ"; const b = new THREE.Group(); g.add(b); b.position.z = .17; mesh(rbox(w, h, .34, .12, .04), L ? mR : (i % 2 ? mN : mB), [0, h / 2, 0], b); const tx = T3(m, mW, { width: w * .72, depth: .08, bevel: .012 }, b, [0, h * .56, .2]); return { g, h, L }; });
const letters = [..."PARLIMEN"].map((c, i) => { const m = T3(c, mW, { height: .95, depth: .5, bevel: .035 }, s11); return m; }), LZ = -14.7, LY = 2.2; { let x = 0; const ws = letters.map((l) => l.geometry.userData.w + .14), tot = ws.reduce((a, b) => a + b); letters.forEach((l, i) => { l.userData.x = x + ws[i] / 2 - tot / 2; x += ws[i]; }); }
{ const z = LZ, x = DX(LZ); mesh(rbox(6.6, LY, 1.7, .1, .05), mD, [x, LY / 2, z], s11); mesh(new THREE.BoxGeometry(6.3, .05, .03), gB, [x, LY - .15, z + .87], s11); }
const bitsN = 260, bits = inst(new THREE.BoxGeometry(.16, .16, .16), std(0xffffff, { emissive: 0x24304f }), bitsN, s11, true); for (let i = 0; i < bitsN; i++) bits.setColorAt(i, new THREE.Color(i % 3 ? COL.white : COL.red)); const sp11 = sparks(s11, 120, gR, 51), wv11 = wave(s11, gR), hitD = 41.6; wv11(0, 1);
const s11w = s11.children[s11.children.length - 1]; s11w.position.set(DX(LZ), .05, LZ);
function set11(t) { dom.forEach((d, i) => { const a = i === 12 ? 41.12 : DT(i), D = i === 12 ? hitD - a : .4, k = seg(t, a, a + D); d.g.rotation.x = -(d.L ? .94 : 1.02) * Math.pow(k, 2.2) - (d.L ? .05 * Math.sin(seg(t, hitD, hitD + .4) * 9) * (1 - seg(t, hitD, hitD + .4)) : 0); });
  const q = Math.max(0, t - hitD); letters.forEach((l, i) => { const s = hash(i + 4) - .5, x = DX(LZ) + l.userData.x; l.position.set(x + (l.userData.x * 2.2 + s * 2) * q * 1.3, Math.max(.1, LY + (6 + hash(i) * 4) * q - 6.5 * q * q), LZ - (hash(i + 9) * 5 - 5) * q); l.rotation.set(q * 5 * s, q * 4 * (hash(i + 2) - .5), q * 6 * (hash(i + 7) - .5)); });
  bits.visible = q > 0; if (q > 0) { for (let i = 0; i < bitsN; i++) { const th = hash(i) * 6.283, v = 2 + hash(i + 50) * 7, vy = 3 + hash(i + 90) * 9; put(bits, i, DX(LZ) + (hash(i + 7) - .5) * 5 + Math.cos(th) * v * q, Math.max(.08, LY + .5 + vy * q - 6 * q * q), LZ + Math.sin(th) * v * q + 2 * q, q * 8 * hash(i), q * 7 * hash(i + 1), 0, .5 + hash(i + 2)); } done(bits); } sp11(t, hitD, [DX(LZ), LY + .5, LZ + .6], 13, 1.4); wv11(t, hitD, 14, 1); }
// ========== S7c date ==========
const s12 = G(), t19 = T3("19 DIS", mW, { width: 4.7, depth: .8, bevel: .05 }, s12), t27 = T3("2027", mR, { width: 4.7, depth: .8, bevel: .05 }, s12), wv12 = wave(s12, gR), sp12 = sparks(s12, 90, gR, 61), bits12 = inst(new THREE.BoxGeometry(.13, .13, .13), std(0xffffff, { emissive: 0x24304f }), 120, s12);
const land = (o, t, a, y) => { const k = ein(seg(t, a, a + .17)); o.visible = t > a; o.scale.setScalar(lerp(2.6, 1, k)); o.position.set(0, lerp(y + 2.5, y, k), lerp(6, 0, k)); };
function set12(t) { const h = t27.geometry.userData.h; land(t27, t, 43.72, .06); land(t19, t, 42.66, h + .35); if (t < 43.72) t19.position.y -= (h * .5) * 1; else t19.position.y = lerp(h * .5 + .35, h + .35, eback(seg(t, 43.72, 44.0))); t19.rotation.y = .1 * Math.sin(t * 1.5); t27.rotation.y = -.1 * Math.sin(t * 1.5); wv12(t, 43.88, 12); sp12(t, 43.88, [0, 1, .6], 11); for (let i = 0; i < 120; i++) put(bits12, i, (hash(i) - .5) * 11, ((hash(i + 5) * 9 - (t - 42.6) * 2.4) % 9 + 9) % 9, (hash(i + 9) - .5) * 9 - 2, t * 3 + i, t * 2 + i, 0, .4 + hash(i + 3)); done(bits12); }
// ========== S7d ring of 12 months ==========
const s13 = G(), ring12 = [...Array(12)].map((_, i) => { const m = mB.clone(), g = new THREE.Group(); s13.add(g); mesh(rbox(.62, .95, .4, .12, .04), m, [0, 2.15, 0], g); g.position.set(0, 2.75, 0); g.rotation.z = -i * Math.PI / 6; return m; }), tLt = T3("<1", mW, { width: 1.75, depth: .5, bevel: .04 }, s13, [0, 2.65, .1]), tTh = T3("TAHUN", mR, { width: 2.05, depth: .4, bevel: .03 }, s13, [0, 1.95, .1]);
function set13(t) { ring12.forEach((m, i) => { const a = 45.35 + i * .085, k = seg(t, a, a + .12); m.emissiveIntensity = lerp(1.5, 0, k) + 3 * Math.sin(Math.PI * k); m.color.setHex(k > .5 ? 0x18223f : COL.blue); m.parent; }); s13.rotation.y = .25 * Math.sin((t - 45) * 1.6); const p = Math.sin(Math.PI * seg(t, 45.85, 46.15)); tLt.scale.setScalar(1 + .18 * p); }

// ========== S8a cost stays, slider moves ==========
const s14 = G(), n14 = T3("RM1.08", mW, { width: 4.5, depth: .7, bevel: .05 }, s14, [0, 3.0, 0]), b14 = T3("BILION", mB, { width: 3.2, depth: .5, bevel: .04 }, s14, [0, 1.95, .1]), rail = mesh(rbox(4.4, .16, .16, .08, .03), mN, [0, .95, .6], s14), knob = mesh(new THREE.SphereGeometry(.34, 40, 30), mR.clone(), [0, .95, .7], s14), ends = [-2.2, 2.2].map((x) => mesh(new THREE.SphereGeometry(.13, 20, 16), gW, [x, .95, .6], s14)), n14w = wave(s14, gW);
const kx = (t) => { const P = [[46.8, 0], [47.55, -1], [48.2, 1], [48.75, -1], [49.3, 1], [50.0, 0]]; for (let i = 0; i < P.length - 1; i++) if (t < P[i + 1][0]) return lerp(P[i][1], P[i + 1][1], eio(seg(t, P[i][0], P[i + 1][0]))); return 0; };
function set14(t) { const x = kx(t); knob.position.x = x * 2.0; knob.material.color.setHex(COL.red).lerp(new THREE.Color(COL.blue), (x + 1) / 2); knob.material.emissive.copy(knob.material.color).multiplyScalar(.6); const p = Math.sin(Math.PI * seg(t, 48.25, 48.6)) + Math.sin(Math.PI * seg(t, 49.02, 49.35)); n14.scale.setScalar(1 + .07 * p); n14.rotation.y = .06 * Math.sin(t * 2); b14.rotation.y = -.06 * Math.sin(t * 2); n14w(t, 49.02, 10); }
// ========== S8b BILA? ==========
const s15 = G(), qm = [-1.75, 0, 1.75].map((x, i) => T3("?", i === 1 ? mW : (i ? mB : mR), { height: 2.4, depth: .6, bevel: .05 }, s15, [x, 1.3, 0])), tBL = T3("BILA?", mW, { width: 4.6, depth: 1.1, bevel: .06 }, s15, [0, 1.75, 0]), wv15 = wave(s15, gB), sp15 = sparks(s15, 120, gB, 71), hitB = 51.38;
function set15(t) { qm.forEach((q, i) => { const a = 49.85 + i * .22, k = eback(seg(t, a, a + .3)), o = ein(seg(t, 51.0, 51.3)); q.visible = k > 0 && o < 1; q.scale.setScalar(Math.max(.001, k * (1 - o))); q.rotation.y = (t - a) * 2.4 * (i - 1 || 1.3); }); const k = ein(seg(t, 51.12, hitB)); tBL.visible = t > 51.12; tBL.scale.setScalar(lerp(2.2, 1, k)); tBL.position.z = lerp(5, 0, k); tBL.rotation.y = .06 * Math.sin((t - hitB) * 3); wv15(t, hitB, 14); sp15(t, hitB, [0, 2.3, .6], 14); }
// ========== S9 two boxes ==========
const s16 = G(), bxA = ballotBox(s16, mR, gR, "A", .85), bxB = ballotBox(s16, mB, gB, "B", .8), pap16 = inst(paperG, paperM, 28, s16), wv16 = wave(s16, gR), wv16b = wave(s16, gB); bxA.position.x = -1.5; bxB.position.x = 1.5; bxA.rotation.y = .16; bxB.rotation.y = -.16; s16.children.filter((c) => c.geometry === ringG).forEach((c, i) => (c.position.x = i ? 1.5 : -1.5));
function set16(t) { const a = eback(seg(t, 52.0, 52.4)), b = eback(seg(t, 54.0, 54.4)); bxA.position.y = -2.6 * (1 - a); bxB.position.y = -2.6 * (1 - b); bxA.scale.setScalar(1 + .06 * Math.sin(Math.PI * seg(t, 52.8, 53.1))); bxB.scale.setScalar(1 + .06 * Math.sin(Math.PI * seg(t, 54.38, 54.68))); feed(pap16, 0, 14, t, 52.7, .16, [-1.5, 1.95, 0], 5, 2.2); feed(pap16, 14, 14, t, 54.3, .16, [1.5, 1.95, 0], 5, 2.2); done(pap16); wv16(t, 52.8, 8); wv16b(t, 54.38, 8); }

// ---------- shots: [start, set group, run, camera(t,u), blue, red, transition] ----------
const o3 = (r, a, y) => [Math.sin(a) * r, y, Math.cos(a) * r];
const SH = [
  [0, s1, set1, (t, u) => ({ p: [lerp(1.2, -.5, eexp(seg(t, 0, .9))), lerp(1.2, 2.6, eexp(seg(t, 0, .8))), lerp(12.3, 15.2, eexp(seg(t, 0, .7))) - 1.3 * u], l: [0, 2.25, 0], roll: .05 * (1 - eexp(seg(t, 0, .8))) }), 1, .1],
  [2.6, s1, set1, (t, u) => ({ p: [lerp(-.5, 2.6, eio(u)), lerp(5.6, 3.6, eout(u)), lerp(15, 13.6, u)], l: [0, lerp(2.4, 2.65, u), 0] }), 1, .35],
  [5.45, s2, set2, (t, u) => ({ p: [lerp(-6.5, 1.5, eio(u)), lerp(6.5, 11, eio(u)), lerp(14, 20, eio(u))], l: [0, lerp(.6, 1.1, u), -2], roll: lerp(-.05, .02, u) }), .8, .5],
  [8.45, s3, set3, (t, u) => ({ p: [2.6 * Math.sin(u * 3.4 - .6), 2.5 + .6 * Math.sin(u * 3), 15.4 - 1.2 * seg(t, 10.38, 12.2)], l: [0, 2.5, 0], roll: .03 * Math.sin(u * 5) }), .85, .85],
  [12.3, cZ.g, (t) => cZ.run(t, 12.35, 12.88), (t, u) => ({ p: o3(lerp(15.4, 13.6, u), lerp(.42, .1, eout(u)), lerp(1.6, 3, u)), l: [0, 2.55, 0] }), .1, 1.1],
  [13.9, cZ.g, (t) => cZ.run(t, 12.35, 12.88), (t, u) => ({ p: o3(lerp(16.2, 15.2, u), lerp(-.42, -.2, eout(u)), lerp(4.4, 3.2, u)), l: [0, 2.3, 0] }), .1, 1.1],
  [15.15, s5, (t) => set5(t, 15.7), (t, u) => ({ p: [lerp(-2.4, 1.6, u), lerp(2.2, 5.2, eio(u)), lerp(8.4, 11.5, u)], l: [0, lerp(1.2, .9, u), lerp(-1, -4, u)] }), .5, .6],
  [17.42, cA.g, (t) => cA.run(t, 17.47, 18.17), (t, u) => ({ p: o3(lerp(15.4, 13.6, u), lerp(-.42, -.1, eout(u)), lerp(1.6, 3, u)), l: [0, 2.55, 0] }), 1.2, 0],
  [18.62, s6, set6, (t, u) => ({ p: [lerp(-5, 3.2, eio(u)), lerp(1.4, 4.4, eio(u)), lerp(11, 14.6, u)], l: [0, 2.2, 0] }), 1.2, 0],
  [20.72, s7, set7, (t, u) => ({ p: [lerp(3.4, -2.2, eio(u)), lerp(1.3, 3.4, u), lerp(16.5, 14.6, u)], l: [0, 1.55, 0] }), 1.2, .1],
  [24.05, s8, set8, (t, u) => ({ p: [lerp(-2.4, 1.4, u), lerp(1, 5.2, eio(u)), lerp(8, 12.8, eio(u))], l: [0, lerp(1.2, 3.1, eio(u)), -1.5] }), .9, .3],
  [25.85, s8, set8, (t, u) => ({ p: o3(lerp(12.8, 11, u), lerp(.9, .2, u), lerp(6.5, 7.6, u)), l: [0, 3.3, -1.5] }), .5, .1],
  [27.95, s9, set9, (t, u) => ({ p: [lerp(-3.5, .8, eio(u)), lerp(3.2, 11.5, eio(u)), lerp(8.5, 11.8, eio(u))], l: [0, 0, lerp(1, -4.2, eio(u))], roll: lerp(.06, 0, u) }), 1, .1],
  [30.45, s10, set10, (t, u) => ({ p: [lerp(3.4, .5, eio(u)), lerp(1.2, 3, u), lerp(12.5, 14.5, u)], l: [0, 2.75, 0] }), .5, .25],
  [32.3, s10, set10, (t, u) => ({ p: [lerp(-1.2, .5, eio(u)), lerp(3.6, 2.9, u), lerp(15.2, 11.9, eio(seg(t, 33.3, 35.4)))], l: [lerp(-.35, 0, eio(seg(t, 32.3, 33.8))), 2.8, 0] }), .7, .5],
  [36.9, s10, set10, (t, u) => ({ p: [lerp(3.6, 1.6, u), lerp(1.2, 2, u), lerp(11.5, 12.6, u)], l: [.1, 2.45, 0], roll: -.04 }), 1.1, .1],
  [38.2, s11, set11, (t, u) => { const f = eio(seg(t, 39.3, 41.35)), z = lerp(9, -14.2, f), q = seg(t, hitD, 42.6); return { p: [DX(z) + lerp(3.6, 1.3, f) + 1.2 * (1 - seg(t, 38.2, 39.4)), lerp(4.2, 10, f), z + lerp(9.5, 16.5, f) + q * 2], l: [lerp(DX(z - 2) + .2, DX(LZ), f), lerp(1.3, 1.9, f), z - lerp(1.5, .4, f)], roll: lerp(.05, -.02, f) }; }, .8, .5],
  [42.62, s12, set12, (t, u) => ({ p: [lerp(-2.6, 1.6, eio(u)), lerp(1.2, 3.2, u), lerp(16.4, 15.4, u)], l: [0, 1.65, 0] }), .4, 1],
  [45.3, s13, set13, (t, u) => ({ p: [lerp(1.6, -1, u), lerp(4, 2.8, u), lerp(18.5, 16.2, eout(u))], l: [0, 2.75, 0], roll: lerp(.08, 0, eout(u)) }), 1, .5],
  [46.9, s14, set14, (t, u) => ({ p: [2.4 * Math.sin(kx(t) * .8), lerp(3.6, 2.6, u), lerp(16, 15, u)], l: [0, 2.6, 0] }), .9, .5],
  [49.85, s15, set15, (t, u) => ({ p: [lerp(-3, 1.4, eio(u)), lerp(1.4, 3, u), t < 51.1 ? lerp(13.4, 14.6, u) : lerp(15, 16, eout(seg(t, 51.1, 51.8)))], l: [0, 2.4, 0] }), 1.2, .3],
  [51.82, s16, set16, (t, u) => ({ p: [lerp(-3.6, -1.9, eout(u)), lerp(4.6, 3.4, u), lerp(11.6, 10.8, u)], l: [-1.5, 1.45, 0] }), .2, 1.1],
  [54.05, s16, set16, (t, u) => ({ p: [lerp(3.6, 1.9, eout(u)), lerp(4.6, 3.4, u), lerp(11.6, 10.8, u)], l: [1.5, 1.45, 0] }), 1.2, .1],
  [55.7, s16, set16, (t, u) => ({ p: [lerp(2, -1.2, eio(u)), lerp(5.4, 3.9, eout(u)), lerp(19.6, 17.6, eout(u))], l: [0, 1.15, 0] }), .8, .8],
];
const HITS = [[1.28, .9], [4.79, .6], [6.45, .5], [hitS, 1.3], [10.4, .35], [11.62, .35], [13.03, .9], [18.32, .9], [20.1, .4], [20.95, .8], [21.45, .9], [25.05, .3], [29.9, .4], [34.1, .4], [37.28, 1.4], [hitD, 1.6], [42.83, .9], [43.88, 1.2], [49.02, .5], [hitB, 1.6], [52.8, .5], [54.38, .5]];
window.__SHOTS = SH.map((s) => s[0]); window.__HITS = HITS;

// ---------- overlay ----------
const ov = document.getElementById("ov"), el = (h) => { ov.insertAdjacentHTML("beforeend", h); return ov.lastElementChild; };
function show(e, t, a, b, kind = "rise") { const on = t >= a && t < b; e.style.display = on ? "" : "none"; if (!on) return; const k = seg(t, a, a + .3), o = seg(t, b - .14, b); let f = "";
  if (kind === "rise") f = `translateY(${50 * (1 - eout(k))}px)`; if (kind === "pop") f = `scale(${lerp(.4, 1, eback(k))})`; if (kind === "slam") f = `scale(${lerp(2.6, 1, ein(seg(t, a, a + .15)))})`; if (kind === "L" || kind === "R") f = `perspective(1400px) translateX(${(kind === "L" ? -1 : 1) * 500 * (1 - eexp(seg(t, a, a + .5)))}px) rotateY(${(kind === "L" ? 40 : -40) * (1 - eout(k))}deg)`;
  e.style.transform = f; e.style.opacity = Math.min(1, k * 2.4) * (1 - o); }
const D = [], add = (h, a, b, k) => { const e = el(h); D.push([e, a, b, k]); return e; };
const kick = (x, a, b) => add(`<div class="kick">${x}</div>`, a, b, "rise"), pill = (x, c, y, a, b, k = "pop") => add(`<div class="c" style="top:${y}px"><span class="pill ${c}">${x}</span></div>`, a, b, k), src = (x, a, b, y = 1262) => add(`<div class="c src" style="top:${y}px">${x}</div>`, a, b, "rise");
const row = (c, l, r, y, a, b, k) => add(`<div class="row ${c}" style="top:${y}px"><b>${l}</b><span class="pill ${c === "r" ? "pr" : "pb"}">${r}</span></div>`, a, b, k);
const topb = el(`<div class="top"><i></i>PRU16 · ISU SEMASA</div>`), clk = el(`<div class="clock">● BUBAR?</div>`);
kick("HARGA UNTUK MENGUNDI", 2.8, 5.35); src("Peruntukan PRU16, Belanjawan 2027", .5, 2.5, 1262); src("Peruntukan PRU16, Belanjawan 2027", 3.0, 5.35, 1262);
kick("DEWAN RAKYAT", 5.6, 8.35); pill("BN KELUAR KERAJAAN", "pr", 392, 6.0, 8.35); const m30 = add(`<div class="c big red" style="top:1035px">−30</div>`, 6.45, 8.35, "pop"); add(`<div class="c lab" style="top:1226px">KERUSI BN · 21 DIS 2026</div>`, 7.2, 8.35, "rise"); src("Setiap kerusi = 1 ahli Parlimen (218)", 7.3, 8.35, 1296);
kick("SATU SOALAN", 9.5, 12.2); pill("PARLIMEN NI…", "pw", 392, 9.6, 12.2);
kick("YANG NAK BUBAR", 12.5, 15.1); add(`<div class="c lab" style="top:1318px">ZAHID HAMIDI · PRESIDEN UMNO</div>`, 12.6, 13.84, "rise"); row("r", "UMNO / BN", "BUBAR SEGERA", 1046, 13.92, 15.1, "L"); row("r", "PERIKATAN (PN)", "BUBAR JUGA", 1172, 14.1, 15.1, "R"); src("Malaysiakini, FMT · 21 Dis 2026", 14.0, 15.1, 1304);
kick("HUJAH MEREKA", 15.3, 17.3); add(`<div class="c h1" style="top:400px">PILIH<br><em>SEMULA</em></div>`, 16.55, 17.3, "slam");
kick("YANG TAK NAK BUBAR", 17.6, 23.95); add(`<div class="c lab" style="top:1318px">ANWAR IBRAHIM · PERDANA MENTERI</div>`, 17.7, 18.56, "rise"); pill("PENUH 5 TAHUN", "pb", 1120, 19.6, 20.65); src("Anwar Ibrahim, 22 Dis 2026 · FMT", 18.9, 20.65);
pill("SOKONG SAMPAI HABIS PENGGAL", "pw", 1160, 22.2, 23.95); src("FMT, Bernama · 21 Dis 2026", 21.6, 23.95);
kick("SOALAN RAMAI ORANG", 24.2, 25.75); add(`<div class="c h1" style="top:390px">MAHAL<em class="r">?</em></div>`, 24.25, 25.75, "slam");
kick("KIRAAN PAKAR EKONOMI", 25.95, 27.85); add(`<div class="glass" style="left:90px;top:640px;width:900px;height:330px"><div class="nm">Dr Aimi Zulhazmi</div><div class="ro">PAKAR EKONOMI · UniKL</div><div class="eq" id="eq"></div></div>`, 26.0, 27.85, "R"); const eq = document.getElementById("eq");
kick("DUIT TU BOLEH BINA…", 28.05, 30.35); const n200 = add(`<div class="c big" style="top:380px">0</div>`, 28.1, 30.35, "pop"); add(`<div class="c lab b" style="top:572px;font-size:52px">SEKOLAH</div>`, 29.3, 30.35, "rise"); src("Anggaran, guna kos RM1.3 bilion · Utusan, Jun 2026", 28.3, 30.35, 1290);
const gl1 = add(`<div class="c h1" style="top:1010px">RAMAI TAK<br><em class="r">PERASAN</em></div>`, 31.15, 32.25, "slam"); src("Anggaran Perbelanjaan Persekutuan 2027 · ilustrasi", 34.3, 38.1, 1316); pill("DEWAN RAKYAT + DEWAN NEGARA", "pw", 1190, 37.4, 38.1);
kick("KALAU TAK ADA SIAPA BUBAR", 38.5, 41.4); add(`<div class="c h1" style="top:392px">TERBUBAR<br><em class="r">SENDIRI</em></div>`, 41.62, 42.5, "slam"); kick("TARIKH AUTOMATIK", 42.8, 45.2); pill("PRU PALING LEWAT FEB 2028", "pw", 1180, 44.15, 45.2); src("Berita Harian, FMT", 44.2, 45.2, 1290);
kick("TAK SAMPAI SETAHUN", 45.45, 46.8); kick("BILA-BILA PUN", 47.05, 49.75); add(`<div class="end" style="left:70px"><b>SEKARANG</b></div>`, 47.2, 49.75, "rise"); add(`<div class="end" style="right:70px;text-align:right"><b>DIS 2027</b></div>`, 47.35, 49.75, "rise"); pill("KOS TETAP KENA BAYAR", "pw", 400, 48.25, 49.75);
kick("YANG JADI SOAL…", 50.0, 51.0); pill("PADA KAU?", "pw", 392, 51.95, 52.65); add(`<div class="c h1" style="top:1120px;font-size:104px">BUBAR<br><em class="r">SEKARANG?</em></div>`, 53.2, 53.95, "slam"); add(`<div class="c h1" style="top:1120px;font-size:104px">HABISKAN<br><em>PENGGAL?</em></div>`, 54.8, 55.62, "slam");
kick("KAU PILIH MANA?", 55.85, 99); add(`<div class="half" style="left:40px"><b>BUBAR<br>SEKARANG</b></div>`, 55.85, 99, "pop"); add(`<div class="half" style="right:40px"><b>HABISKAN<br>PENGGAL</b></div>`, 55.95, 99, "pop"); const kom = add(`<div class="c" style="top:1240px"><span class="pill pw" style="font-size:42px;padding:28px 54px">A ATAU B? KOMEN ↓</span></div>`, 56.0, 99, "pop");
const gli = [0, 1, 2, 3].map(() => el(`<div class="gli"></div>`)), GL = [6.0, 9.24, 13.03, 31.2, 31.74, 41.6, 51.38];
// captions
const cp = document.getElementById("caps"), CG = CAPS.map((g, i) => { const d = document.createElement("div"); d.className = "cap"; d.innerHTML = g.map((w) => `<span>${w[0]}</span>`).join(" "); cp.append(d); return { d, s: [...d.children], g, a: i ? Math.max(g[0][1] - .06, 0) : 0, b: i < CAPS.length - 1 ? CAPS[i + 1][0][1] - .06 : DURATION - .9 }; }), KC = { "": "#fff", b: "#7ea4ff", r: "#ff6a6f" };
function caps(t) { for (const c of CG) { const on = t >= c.a && t < c.b; c.d.style.display = on ? "" : "none"; if (!on) continue; c.s.forEach((s, i) => { const k = seg(t, c.g[i][1] - .04, c.g[i][1] + .1); s.style.color = k > 0 ? KC[c.g[i][2]] : "rgba(255,255,255,.4)"; s.style.transform = `translateY(${-7 * Math.sin(Math.PI * k)}px) scale(${1 + .1 * Math.sin(Math.PI * k)})`; }); } }

// ---------- frame ----------
const lookV = V(); let D0 = document.getElementById("fade");
export function renderAt(t) {
  t = clamp(t, 0, DURATION); if (layer !== "plate") caps(t); if (layer === "caps") return;
  let I = 0; while (I < SH.length - 1 && t >= SH[I + 1][0]) I++; const [a, g, run, cam, b, r] = SH[I], e = I < SH.length - 1 ? SH[I + 1][0] : DURATION, u = seg(t, a, e);
  for (const s of SH) s[1].visible = false; g.visible = true; mB.emissiveIntensity = .9; mR.emissiveIntensity = .8; run(t);
  const c = cam(t, u); camera.position.set(...c.p); lookV.set(...c.l);
  // cut energy: rush out of the old shot, land in the new one
  const pre = I < SH.length - 1 ? ein(seg(t, e - .15, e)) : 0, pos = I ? Math.pow(1 - seg(t, a, a + .3), 3) : 0, am = Math.max(pre, pos), ty = (pre > pos ? I + 1 : I) % 3, sg = (pre > pos ? I + 1 : I) % 2 ? 1 : -1;
  let hs = 0; for (const [h, k] of HITS) { const q = t - h; if (q >= 0 && q < .6) hs += k * Math.exp(-q * 8); }
  const sh = hs * .16, nx = Math.sin(t * 83) * sh, ny = Math.sin(t * 97 + 1) * sh; camera.position.x += nx + (ty === 0 ? sg * (pos * 3 - pre * 3) : 0); camera.position.y += ny + (ty === 1 ? pos * 2 : 0); lookV.x += nx * .7 + (ty === 0 ? sg * (pos * 2.4 - pre * 2.4) : 0); lookV.y += ny * .7; if (ty === 2) camera.position.z += pos * 5 - pre * 3.5;
  camera.position.y = Math.max(.35, camera.position.y); camera.lookAt(lookV); camera.rotateZ((c.roll || 0) + Math.sin(t * 71) * sh * .05 + (ty === 2 ? .08 * pos * sg : 0)); camera.updateMatrixWorld();
  post.dir.value.set(ty === 0 ? am * .16 : 0, ty === 1 ? am * .16 : 0); post.zoom.value = (ty === 2 ? am * .4 : 0) + Math.min(.12, hs * .09); post.ca.value = .0025 + Math.min(.022, hs * .015) + am * .008; post.flash.value = .05 * pos * pos + Math.min(.12, hs * .07) * (hs > .5 ? 1 : 0); post.t.value = t; post.dark.value = seg(t, DURATION - .35, DURATION - .02);
  bgU.b.value = b; bgU.r.value = r; bgU.t.value = t; flU.c.value.copy(lookV); flU.tint.value.setHex(r > b ? COL.red : COL.blue); E3.lb.intensity = 120 + 160 * b; E3.lr.intensity = 60 + 190 * r;
  for (const [L, s] of [[E3.lb, -6], [E3.lr, 6], [E3.key, 3]]) L.position.set(lookV.x + s, L === E3.key ? 9 : 5, lookV.z + (L === E3.key ? 9 : 5)); E3.key.target.position.set(lookV.x, 1, lookV.z);
  runDust(t, lookV); E3.render();
  for (const [x, p, q, k] of D) show(x, t, p, q, k);
  m30.textContent = "−" + Math.round(30 * eout(seg(t, 6.45, 7.2))); { let n = 0; for (let i = 0; i < 200; i++) if (t > schT(i) + .1) n++; n200.textContent = n; }
  { const s = "RM1.3 BILION = ? SEKOLAH"; eq.textContent = s.slice(0, Math.floor(seg(t, 26.4, 27.3) * s.length)) + (Math.floor(t * 6) % 2 ? "▍" : ""); }
  if (t > 56.4) kom.firstElementChild.style.transform = `translateY(${-14 * Math.abs(Math.sin((t - 56.4) * 4.2))}px)`; const cb = Math.sin(Math.PI * seg(t % 1.2, 0, .3)); clk.style.boxShadow = `0 0 ${10 + 30 * cb}px rgba(229,72,77,.6)`;
  gli.forEach((x, i) => { const f = Math.floor(t * 24), on = GL.some((z) => t > z && t < z + .22) && hash(f + i * 7) > .35; x.style.display = on ? "" : "none"; x.style.top = 300 + hash(f * 3 + i) * 1100 + "px"; x.style.height = 5 + hash(f + i) * 30 + "px"; x.style.background = i % 2 ? "rgba(47,107,255,.55)" : "rgba(229,72,77,.55)"; });
}
if (layer === "caps") for (const id of ["world", "ov", "shade"]) document.getElementById(id).style.display = "none";
if (layer === "plate") cp.style.display = "none";
