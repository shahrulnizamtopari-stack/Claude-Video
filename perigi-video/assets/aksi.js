// What the person does in each shot (orang-v2). Helpers as in hutan-video/assets/aksi.js.
import { THREE, V, lerp, ss } from "./util.js"; import { gy } from "./world.js";
export function actions(M) { const AN = M.R.foot_L.y, X = V(1, 0, 0), Y = V(0, 1, 0), Z = V(0, 0, 1), sg = (s) => (s === "L" ? 1 : -1);
  const dir = (x, y, z) => V(x, y, z).applyQuaternion(M.root.quaternion).toArray(), at = (x, y, z) => M.root.localToWorld(V(x, y, z));
  // p world point; d fingers, n palm, pole elbow: in the body's directions, x outward for either hand
  const hold = (s, p, d, n, curl = 0.1, pole = [0.7, -1, -0.3], th = curl, grip = 0) => { const k = sg(s); M.hand(s, p.toArray ? p.toArray() : p, dir(d[0] * k, d[1], d[2]), dir(n[0] * k, n[1], n[2]), dir(pole[0] * k, pole[1], pole[2]), grip); M.fist(s, curl, th); };
  const feet = (L, R) => { for (const [s, f] of [["L", L], ["R", R]]) M.foot(s, at(f[0], AN + (f[3] ? 0.09 * Math.sin(f[3]) : 0), f[1]).toArray(), f[2] || 0, f[3] || 0, (f[3] || 0) * 0.9); };
  const body = (drop, fwd, lean, back, twist = 0, side = 0) => { M.drop(-0.012 - drop, side, fwd); M.turn("root", X, lean); M.turn("root", Z, -side * 0.8); M.back(back, twist, side); };
  const squat = (p, yaw, t, k = 0) => { M.put(p, yaw); body(0.52, -0.13 + 0.06 * k, 0.48 + 0.1 * k, 0.5 + 0.12 * k); M.breathe(t, 1.3); M.blink(t, [0.7, 2.1]); feet([0.18, 0.1, 0.4, 0.15], [-0.17, -0.12, -0.35, 0.55]); };
  const io = (x) => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
  // both hands on a round bar whose direction has angle f in the body's forward / up plane
  const grip = (s, o, f, k) => { const c = Math.cos(f), n = Math.sin(f); hold(s, at(0.0, o[1] + n * k, o[0] + c * k), [-0.75, 0.3 * n, 0.3 * c], [0, -c, n], 0.74, [1, -0.5, -0.3], 0.5, 1); };
  return { M, at, dir, hold, feet, body, squat, io,
    walk(d, x, z, yaw = Math.PI) { M.put([x, 0, z], yaw); M.walk(d, { from: [x, 0, z], L: 1.12, g: () => 0 }); M.head(0.1, 0.2 * Math.sin(d * 1.1), 0); },
    // hoe swing; k 1 = raised, 0 = blade in the ground. Returns [handle start, direction, edge] for well.tool
    dig(p, yaw, t, k, reach = 1) { M.put(p, yaw); body(0.16 + 0.1 * (1 - k), -0.12, lerp(0.42, 0.06, k), lerp(0.5, 0.05, k)); M.head(lerp(0.05, 0.22, k), 0.05, 0); M.breathe(t, 2.4); M.blink(t, [1.1]); feet([0.2, 0.16, 0.25], [-0.2, -0.14, -0.35, 0.3]); const f = lerp(-0.86, 1.95, k), o = [lerp(0.3, 0.3, k) * reach + 0.12 * Math.sin(k * 3.14), lerp(0.72, 1.2, k) + 0.1 * Math.sin(k * 3.14)], e = f - Math.PI / 2; grip("L", o, f, 0.08); grip("R", o, f, 0.44); return [at(0, o[1], o[0]), V(...dir(0, Math.sin(f), Math.cos(f))), V(...dir(0, Math.sin(e), Math.cos(e)))]; },
    // two hands on a rope, one after the other. a -> b is the stroke in the world; returns the rope length moved
    rope(t, per, a, b, d, n) { const L = a.distanceTo(b); for (const [s, o] of [["L", 0], ["R", 0.5]]) { const h = (((t / per + o) % 1) + 1) % 1, g = h < 0.5, q = g ? h * 2 : 1 - io((h - 0.5) * 2), p = a.clone().lerp(b, q); if (!g) p.add(V(...dir((s === "L" ? 1 : -1) * 0.09 * Math.sin((h - 0.5) * 6.283), 0.02, -0.04))); hold(s, p, d, n, g ? 0.78 : 0.45, [1, -0.5, -0.35], 0.6, 1); } return (t / per) * 2 * L; },
    // seated, feet on the ground; y = seat height
    sit(p, yaw, y, back = 0.2) { M.put(p, yaw); M.drop(-(M.R.root.y - y - 0.12), 0, 0); M.turn("root", X, -0.05); M.back(back, 0, 0); feet([0.15, 0.44, 0.15], [-0.15, 0.36, -0.2]); } }; }
