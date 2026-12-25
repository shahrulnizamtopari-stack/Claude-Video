// The whole film as a function of time: one camera move, and every part of the bridge with its own build time.
import { THREE, V, clamp, lerp, ss, lin, rng } from "./util.js";
import { DUR } from "./timing.js"; import { roadAt } from "./bridge.js";
const eo = (x) => 1 - Math.pow(1 - clamp(x), 3), eio = (x) => { x = clamp(x); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const track = (k) => (t) => { if (t <= k[0][0]) return k[0][1]; for (let i = 0; i < k.length - 1; i++) if (t < k[i + 1][0]) return lerp(k[i][1], k[i + 1][1], (t - k[i][0]) / (k[i + 1][0] - k[i][0])); return k[k.length - 1][1]; };
const strack = (k) => (t) => { if (t <= k[0][0]) return k[0][1]; for (let i = 0; i < k.length - 1; i++) if (t < k[i + 1][0]) return lerp(k[i][1], k[i + 1][1], ss(k[i][0], k[i + 1][0], t)); return k[k.length - 1][1]; };
export const REW = [6.55, 10.2]; // the rewind
export const year = track([[0, 2026.9], [REW[0], 2026.9], [REW[1], 2014.1], [18.2, 2014.6], [24.6, 2014.98], [24.8, 2015], [29.2, 2015.9], [33.3, 2016.1], [43, 2016.95], [52.6, 2017.05], [56.4, 2017.3], [60.7, 2019.55], [73, 2019.7], [80.4, 2026.9]]);

// camera: [time, x, y, z, look x, y, z, fov]
export const CAM = [
  [0, 214, 52, -112, 0, 41, 2, 43], [3.4, 192, 46, -98, 0, 42, 2, 43], [6.5, 172, 41, -88, 0, 42, 2, 43.5], [8.6, 290, 140, -170, -30, 10, 24, 46], [10.8, 400, 236, -262, -60, 0, 60, 48], [12.4, 300, 150, -180, -50, 0, 40, 48],
  [14.4, 80, 7.5, -58, 42, 5, -26, 50], [16.0, 66, 6, -33, 31, 6, -4, 50], [17.6, 90, 44, -70, -260, 0, 60, 54], [19.8, 132, 60, -128, -14, 0, -6, 52], [23.4, 104, 40, -124, 0, 0, -20, 52], [25.8, 74, 21, -92, 4, 3, -36, 52], [28.6, 84, 25, -100, 4, 6, -30, 52],
  [31.0, 128, 21, -108, 4, 17, -10, 53], [33.6, 168, 29, -108, 0, 24, 0, 53], [35.6, 104, 27, -98, 16, 24, -30, 54], [38.4, 72, 58, -92, 20, 47, -36, 54], [40.8, 76, 60, -112, 2, 42, -22, 55], [42.8, 62, 40, -4, 2, 42, -36, 55],
  [44.7, 48, 5.5, 2, -3, 23, -17, 60], [46.3, 78, 7, -10, 0, 25, 0, 62], [47.7, 90, 8, -24, 0, 26, 4, 61], [49.4, 106, 14, -38, 0, 27, 6, 58], [52.0, 128, 24, -56, 0, 27, 4, 54], [54.8, 192, 72, -116, 0, 28, 4, 48], [58.6, 226, 88, -104, 0, 32, 4, 46],
  [61.0, 130, 70, -176, 2, 28, -30, 50], [62.8, 24, 46, -190, 0, 28, -40, 54], [64.6, -6, 33, -116, 0, 29, 0, 58], [66.2, 20, 92, -190, 0, 8, -10, 55], [68.4, 92, 206, -262, 0, 0, 40, 54], [70.4, 150, 56, -76, 0, 31, 2, 50], [72.0, 124, 9, -46, 0, 34, 2, 56], [74.0, 142, 20, -58, 0, 36, 2, 53],
  [77.0, 262, 104, -160, -20, 24, 20, 48], [85.0, 416, 200, -268, -50, -4, 56, 47],
];
function cam(t) { const K = CAM; let i = 0; while (i < K.length - 2 && t >= K[i + 1][0]) i++; const a = K[i], b = K[i + 1], h = b[0] - a[0], u = clamp((t - a[0]) / h); const out = []; for (let c = 1; c < 8; c++) { const sl = (p, q) => (q[c] - p[c]) / (q[0] - p[0]); const tan = (j) => { if (j <= 0 || j >= K.length - 1) return 0; const s0 = sl(K[j - 1], K[j]), s1 = sl(K[j], K[j + 1]), h0 = K[j][0] - K[j - 1][0], h1 = K[j + 1][0] - K[j][0]; const m = (s0 * h1 + s1 * h0) / (h0 + h1); const lim = 2.4 * Math.min(Math.abs(s0), Math.abs(s1)) + 0.25 * Math.abs(m); return Math.sign(m) * Math.min(Math.abs(m), lim); }; const m0 = tan(i) * h, m1 = tan(i + 1) * h, u2 = u * u, u3 = u2 * u; out.push((2 * u3 - 3 * u2 + 1) * a[c] + (u3 - 2 * u2 + u) * m0 + (-2 * u3 + 3 * u2) * b[c] + (u3 - u2) * m1); } return out; }

// tower heights (structure, skin) on the build clock; 0 = north-east, 1 = north-west, 2 = south-east, 3 = south-west
const F = 55.2; const HS = [track([[29.4, 0], [30.8, 9], [33, 13], [35, 24], [38.6, 52], [39.4, F]]), track([[31.9, 0], [32.5, 9], [35, 19], [38.4, 44], [40, F]]), track([[33, 0], [33.6, 11], [36, 21], [39, 45], [40.6, F]]), track([[33.1, 0], [33.75, 9], [36, 18], [39, 41], [41, F]])];
const HC = [track([[31.5, 0], [35, 11], [38.6, 36], [41.5, 46], [44, F]]), track([[34, 0], [38.4, 27], [41.5, 42], [45, F]]), track([[34.5, 0], [39, 28], [42, 43], [46, F]]), track([[35, 0], [39, 25], [42.5, 41], [47, 48], [56.5, 49], [58.6, F]])];
const CROWN = [56.9, 57.7, 58.5, 59.3];

export function makeFilm(wd) {
  const { bridge: B, site: S, land: L } = wd; const ord = [[-1, 1], [-1, -1], [1, 1], [1, -1]].map(([sg, sx]) => B.towers.find((t) => t.sg === sg && t.sx === sx));
  // reveal the leaves upwards with one shared cutting plane
  const lp = new THREE.Plane(V(0, -1, 0), 999), lp2 = new THREE.Plane(V(0, -1, 0), 999); for (const l of B.leaves) l.g.traverse((o) => { if (!o.isMesh) return; const m = o.material.clone(); m.onBeforeCompile = o.material.onBeforeCompile; m.clippingPlanes = [o === l.road || o === l.fascia || o === l.rails ? lp2 : lp]; m.clipShadows = true; o.material = m; });
  function build(b, t) { // b = build clock, t = film time (for motion)
    // islands
    for (const o of B.isl) { const w = ss(22.4, 25.2, b), k = ss(26.4, 28.8, b); o.tube.visible = b > 18.6 && b < 29; o.tube.position.y = lerp(-7, 0, eo((b - 18.6) / 4)); for (const q of [o.wall, o.wallIn, o.rim]) { q.visible = w > 0.001; q.position.y = lerp(-3.4, 0, w); } o.mat.visible = b > 24.2 && b < 29; o.mat.position.y = lerp(-1.6, 0, ss(24.2, 25.4, b)); o.fill.visible = b > 25.6; o.fill.position.y = lerp(0.5, 2.79, k); o.fender.visible = b > 29.4; }
    for (const p of B.pierHouse) { p.plane.constant = b < 29.8 ? -50 : b > 39 ? 999 : lerp(2.8, 16.4, lin(29.8, 38.5, b)); p.cab.visible = b > 41.6; }
    ord.forEach((o, i) => { B.setTower(o, HS[i](b), HC[i](b), b > CROWN[i] ? 1 : 0); const k = eo((b - CROWN[i]) / 0.7); o.crown.position.y = (1 - k) * 26; });
    B.sky.forEach((s, i) => { const k = eio((b - 39.5 - i * 0.35) / 2.3); s.g.visible = b > 39.4 + i * 0.35; s.g.position.y = lerp(-38, 0, k); });
    for (const side of ["s", "n"]) { B.setDeck(side, track([[33.6, 28], [47, 150], [56.4, 214], [60.3, 319]])(b)); for (const p of B.deck[side].piers) { const k = eo((b - 27 - p.s / 26) / 2.6); p.g.visible = k > 0; p.g.position.y = (1 - k) * -22; } }
    // leaves
    const deg = b < 48.6 ? 62 : 62 * (1 - eio((b - 48.6) / 2.5)); const st = b < 43.2 ? 0 : 3; lp.constant = b > 48 ? 999 : lerp(12, 44, ss(43.2, 45.6, b)); lp2.constant = b > 48.4 ? 999 : lerp(12, 44, ss(45.7, 48.1, b)); return { deg, st };
  }
  const spin = rng(8);
  function state(t) {
    const rew = t > REW[0] && t < REW[1], u = lin(REW[0], REW[1], t); const b = t <= REW[0] ? 80 : rew ? lerp(66, 17.5, Math.pow(eio(u) * 0.45 + u * 0.55, 0.92)) : t; const T = year(t);
    let { deg, st } = build(b, t); if (t < REW[0]) { deg = 62; st = 3; } else if (rew && b > 48.6) deg = Math.max(deg, 62 * (1 - lin(66, 58, b))); if (!rew && t > 60) deg = 62 * eio((t - 68.7) / 2.6) * (1 - eio((t - 76.5) / 3)); B.setLeaf(deg, st);
    L.setYear(T);
    // rafts and tug: arrive, work, leave
    const inn = eo((b - 17.9) / 2.2), outk = ss(50.5, 54.5, b), base = [[-64, -14, -0.35], [78, 34, -2.9], [-20, -78, 0.5]]; S.rafts.forEach((r, i) => { r.visible = b > 17.9 && b < 54.5; const [x, z, a] = base[i], off = (1 - inn) * (i === 1 ? 300 : -260) + outk * (i === 1 ? 420 : -420); r.position.set(x + off, Math.sin(t * 1.1 + i) * 0.12, z); r.rotation.y = a + Math.sin(t * 0.5 + i * 2) * 0.012; r.updateMatrixWorld(true); r.userData.crane.rotation.y = Math.sin(t * 0.55 + i * 2.1) * 0.45 + (i === 0 ? -0.1 : 0.2); });
    S.tug.visible = b > 17.9 && b < 54; S.tug.position.set(lerp(330, 112, inn) + outk * 260, 0, 58); S.tug.rotation.y = Math.PI + (outk > 0 ? Math.PI : 0);
    // tower cranes, two per island
    S.cranes.forEach((c, i) => { const on = c.sg < 0 && c.k === 0 ? b > 29.6 && b < 41.6 : b > 30.4 && b < 57.4; c.g.visible = on; if (on) { const h = Math.max(...[0, 1, 2, 3].filter((q) => (q < 2 ? -1 : 1) === c.sg).map((q) => HS[q](b))); const H = clamp(Math.ceil((h + 16 + c.k * 7) / 4) * 4, 20, 76); S.setCrane(i, H, (c.k ? 2.6 : 0.4) + Math.sin(t * 0.5 + i * 1.9) * 0.9, 46 + (i % 2) * 12); } });
    // workers on the islands, on the formwork and on the rafts
    const pe = []; if (b > 18.4 && b < 60 && !rew) { const r = rng(17); const add = (x, y, z, i) => { const s = t * 0.8 + i; pe.push([x + Math.sin(s * 0.7) * 1.4, y, z + Math.cos(s * 0.5) * 1.1, Math.atan2(Math.cos(s * 0.7), -Math.sin(s * 0.5))]); };
      if (b > 24.6) for (let i = 0; i < 46; i++) { const sg = i % 2 ? 1 : -1, x = lerp(-33, 33, r()), z = lerp(-10, 10, r()); const inT = b > 29 && Math.abs(Math.abs(x) - 22) < 11 && Math.abs(z) < 7; const mid = b > 29 && Math.abs(x) < 15; if (!inT && !mid) add(x + 2, b < 26 ? 2.0 : lerp(2.0, 2.8, ss(26.4, 28.8, b)), z + sg * 39.2, i); }
      S.rafts.forEach((g) => { for (let i = 0; i < 7; i++) { const p = V(lerp(-22, 22, r()), 1.9, (r() < 0.5 ? -1 : 1) * lerp(6, 8.4, r())).applyMatrix4(g.matrixWorld); if (g.visible) pe.push([p.x, p.y, p.z, r() * 6]); } });
      ord.forEach((o, k) => { const h = HS[k](b); if (h > 1 && h < F - 0.05) for (let i = 0; i < 8; i++) { const x = lerp(-7.6, 6.2, r()), z = (r() < 0.5 ? -1 : 1) * 4.85; pe.push([o.g.position.x + (o.sx > 0 ? x : -x), 2.8 + h, o.g.position.z + z, r() * 6]); } }); }
    const crowd = t > 61.4 || t < REW[0], fk = []; if (crowd) { const r = rng(5); for (let i = 0; i < 130; i++) { const side = i % 2 ? "s" : "n", s = 64 + r() * 190, d = r() < 0.5 ? 1 : -1, q = roadAt(side, s + (t < 10 ? t : t - 61) * 1.3 * d); const o = (r() < 0.5 ? -1 : 1) * 10.7; fk.push([q.p.x + q.r.x * o, q.p.y + 0.02, q.p.z + q.r.z * o, Math.atan2(q.t.x * d, q.t.z * d)]); } } S.setFolk(fk); S.setPeople(pe.slice(0, 260));
    // traffic: flows when the road is down, waits when it is up
    const open = t < REW[0] || t > 61.2; if (open) { const stop = t < REW[0] || (t > 68 && t < 80); const run = t < REW[0] ? 0 : (Math.min(t, 68.4) - 61.2) * 17 + Math.max(0, t - 80) * 14; S.setCars(t < REW[0] ? 44 : Math.round(lerp(4, 64, lin(61.2, 64, t))), run, stop && 0); } else S.setCars(0, 0);
    // boats
    const bt = S.boats, tb = t; const place = (o, x, z, a, vis = true) => { o.visible = vis; o.position.set(x, Math.sin(tb * 1.7 + x) * 0.07, z); o.rotation.set(Math.sin(tb * 1.3 + z) * 0.025, a, Math.sin(tb * 1.9 + x) * 0.018); };
    const bk = (t - 12.2) / 6.4, bx = lerp(58, 14, bk), bz = lerp(-58, 34, bk), ba = Math.atan2(-92, -44); const heroBoat = t > 10 && t < 21; place(bt[0], heroBoat ? bx : -210, heroBoat ? bz : 60 - ((t * 4) % 90), heroBoat ? ba : Math.PI / 2, true); place(bt[1], heroBoat ? lerp(-60, -90, bk) : -330 + t, heroBoat ? lerp(-50, 40, bk) : -30, heroBoat ? 2 : 0); place(bt[2], heroBoat ? 170 - t * 2 : 250 + t * 1.2, heroBoat ? 20 : 82, heroBoat ? Math.PI : 0); place(bt[3], -420 + t * 2.2, 25, 0);
    if (t > 71.5) place(bt[0], 104 - (t - 71.5) * 4.6, -26 + Math.sin(t * 0.3) * 1.5, Math.PI);
    let wake2 = t > 71.5 ? [bt[0].position.x, bt[0].position.z, Math.PI, 1] : heroBoat ? [bx, bz, -ba, 1] : [bt[3].position.x, 25, 0, 0.8];
    // the tall ship: outbound through the open leaves
    let wake = [9999, 0, 0, 0]; const sx = t < REW[0] ? 34 + t * 9.5 : t > 66 ? -190 + (t - 66) * 34 - Math.max(0, t - 74) * 12 : null; S.ship.visible = sx !== null; if (sx !== null) { const zz = 2 + 0.03 * Math.max(0, sx); S.ship.position.set(sx, Math.sin(t * 0.9) * 0.12, zz); S.ship.rotation.set(Math.sin(t * 0.8) * 0.012, 0, Math.sin(t * 1.1) * 0.006); wake = [sx, zz, 0, 1]; }
    // light: the sun creeps, and races during the rewind and the late years
    const day = strack([[0, 0], [6.5, 0.05], [10.2, -0.35], [29, -0.1], [43, 0.12], [52.6, 0.05], [54, 0.05], [60.6, 0.42], [66, 0.2], [84, 0.05]])(t); const az = -0.36 + day * 0.9, el = 0.66; const sun = V(Math.cos(az) * Math.cos(el), Math.sin(el), Math.sin(az) * Math.cos(el));
    const cloud = t * 0.012 + (rew ? -u * 2.4 : t >= REW[1] ? -2.4 : 0) + ss(53, 61, t) * 2.6; const c = cam(t); const pos = V(c[0], c[1], c[2]), look = V(c[3], c[4], c[5]);
    const hand = 0.0016 * pos.distanceTo(look); pos.y += Math.sin(t * 0.9) * hand; look.x += Math.sin(t * 0.7 + 1) * hand; look.y += Math.sin(t * 1.13) * hand; const hit = Math.exp(-Math.max(0, t - 51.0) * 5) * (t > 51.0 ? 1 : 0); look.y += Math.sin(t * 60) * hit * 0.35;
    const d = pos.distanceTo(look); return { pos, look, fov: c[6], sun, cloud, cover: strack([[0, 0.5], [52.6, 0.5], [56.5, 0.36], [60.2, 0.4], [61.4, 0.52]])(t), time: t - (rew ? 9 * u * (1 - u) : 0), wake, wake2, isl: ss(23.4, 25, b), haze: strack([[0, 0.72], [6.5, 0.72], [10, 0.8], [18, 0.9], [44, 0.85], [52, 0.75], [57, 1.2], [61, 0.7], [84, 0.62]])(t), shC: V(look.x * 0.6, 20, look.z * 0.6), shR: clamp(d * 0.85, 95, 520), foc: d, dof: clamp(0.42 - d / 700, 0, 0.3), seed: t * 30, sat: strack([[0, 0.92], [56, 0.8], [61, 0.95]])(t) };
  }
  return { state, draw(t) { const s = state(t); wd.render(s); return s; }, DUR, year, HS };
}
