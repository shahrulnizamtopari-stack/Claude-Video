// What the person does in each shot (orang-v2). Helpers as in rumah-tiang-video/assets/aksi.js.
import { THREE, V, lerp, ss } from "./util.js"; import { gy } from "./world.js"; import { TOP } from "./pondok.js";
export function actions(M) { const AN = M.R.foot_L.y, X = V(1, 0, 0), Y = V(0, 1, 0), Z = V(0, 0, 1), sg = (s) => (s === "L" ? 1 : -1);
  const dir = (x, y, z) => V(x, y, z).applyQuaternion(M.root.quaternion).toArray(), at = (x, y, z) => M.root.localToWorld(V(x, y, z));
  // p world point; d fingers, n palm, pole elbow: in the body's directions, x outward for either hand
  const hold = (s, p, d, n, curl = 0.1, pole = [0.7, -1, -0.3], th = curl, grip = 0) => { const k = sg(s); M.hand(s, p.toArray ? p.toArray() : p, dir(d[0] * k, d[1], d[2]), dir(n[0] * k, n[1], n[2]), dir(pole[0] * k, pole[1], pole[2]), grip); M.fist(s, curl, th); };
  const feet = (L, R) => { for (const [s, f] of [["L", L], ["R", R]]) M.foot(s, at(f[0], AN + (f[3] ? 0.09 * Math.sin(f[3]) : 0), f[1]).toArray(), f[2] || 0, f[3] || 0, (f[3] || 0) * 0.9); };
  const body = (drop, fwd, lean, back, twist = 0, side = 0) => { M.drop(-0.012 - drop, side, fwd); M.turn("root", X, lean); M.turn("root", Z, -side * 0.8); M.back(back, twist, side); };
  const squat = (p, yaw, t, k = 0) => { M.put(p, yaw); body(0.52, -0.13 + 0.06 * k, 0.48 + 0.1 * k, 0.5 + 0.12 * k); M.breathe(t, 1.3); M.blink(t, [0.7, 2.1]); feet([0.18, 0.1, 0.4, 0.15], [-0.17, -0.12, -0.35, 0.55]); };
  const lie = (y, br) => { M.put([0.68, y + 0.15, -0.5], Math.PI / 2, -Math.PI / 2); M.turn("spine01", X, -0.02 * br); M.turn("spine02", X, -0.014 * br); for (const s of "LR") { M.turn("upperleg01_" + s, X, 0.065); M.turn("foot_" + s, X, 0.5); M.turn("foot_" + s, Y, 0.4 * sg(s)); } M.turn("upperleg01_L", Z, -0.03); M.turn("upperleg01_R", Z, 0.05); M.root.updateMatrixWorld(true); };
  // seated on the platform edge, feet on the ground
  const edge = (x, z, yaw, back = 0.25) => { M.put([x, 0, z], yaw); M.drop(-(M.R.root.y - TOP - 0.12), 0, 0); M.turn("root", X, -0.06); M.back(back, 0, 0); feet([0.15, 0.42, 0.15], [-0.14, 0.34, -0.2]); };
  return { M, at, dir, hold, feet, body, squat, lie, edge,
    walk(d, x, z) { M.put([x, 0, z], Math.PI); M.walk(d, { from: [x, 0, z], L: 1.05, g: (q) => gy(x, z - q) }); M.back(0.08, 0, 0); M.head(0.12, 0.3 * Math.sin(d * 1.3), 0); },
    sleep(y, br, eyes = 1) { lie(y, br); M.head(0.16, 0.15, 0); hold("R", at(-0.03, 1.03, 0.155 + 0.006 * br), [-1, 0.1, -0.05], [0, 0, -1], 0.2, [1, -0.2, -0.5]); hold("L", at(0.05, 1.12, 0.165 + 0.006 * br), [-1, 0.1, -0.05], [0, 0, -1], 0.2, [1, -0.2, -0.5]); M.eyes(eyes); },
    // holds a pole that runs along world x, palms down, standing behind it and bending
    pole(t, p, y, z) { M.put(p, Math.PI); body(0.2, -0.16, 0.42, 0.42); M.head(0.02, 0.1, 0); M.breathe(t, 1.3); M.blink(t, [0.8]); feet([0.2, 0.06, 0.25, 0.1], [-0.2, -0.06, -0.25, 0.3]); hold("L", V(p[0] - 0.3, y, z), [0, -0.35, 1], [0, -1, -0.35], 0.62, [1, -0.4, -0.4], 0.5, 1); hold("R", V(p[0] + 0.3, y, z), [0, -0.35, 1], [0, -1, -0.35], 0.62, [1, -0.4, -0.4], 0.5, 1); } }; }
