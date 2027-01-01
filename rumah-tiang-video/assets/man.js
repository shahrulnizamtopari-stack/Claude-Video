// The rigged man. M.pose(name or fn, [x,y,z], yaw) ; hands / feet are sent to WORLD targets.
import { THREE, V } from "./util.js"; import { GLTFLoader } from "./lib/jsm/loaders/GLTFLoader.js";
const wp = (o) => o.getWorldPosition(V(0, 0, 0));
function turn(b, from, to) { const q = new THREE.Quaternion().setFromUnitVectors(from.clone().normalize(), to.clone().normalize()), w = b.getWorldQuaternion(new THREE.Quaternion()), p = b.parent.getWorldQuaternion(new THREE.Quaternion()); b.quaternion.copy(p.invert().multiply(q.multiply(w))); b.updateWorldMatrix(false, true); }
function two(a, b, c, t, pole) { const A = wp(a), E = wp(b), C = wp(c), l1 = A.distanceTo(E), l2 = E.distanceTo(C), d = t.clone().sub(A), L = Math.min(d.length(), (l1 + l2) * 0.997); d.normalize(); const x = (l1 * l1 - l2 * l2 + L * L) / (2 * L), y = Math.sqrt(Math.max(0, l1 * l1 - x * x)), o = pole.clone().addScaledVector(d, -pole.dot(d)).normalize(), el = A.clone().addScaledVector(d, x).addScaledVector(o, y); turn(a, E.sub(A), el.clone().sub(A)); turn(b, wp(c).sub(wp(b)), A.clone().addScaledVector(d, L).sub(wp(b))); }
export async function loadMan(scene) {
  const g = await new GLTFLoader().loadAsync("assets/orang.glb"), root = new THREE.Group(), B = {}, rest = {}, tex = []; for (const n of ["orang_buka", "orang_pejam"]) { const t = await new THREE.TextureLoader().loadAsync(`assets/${n}.jpg`); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; tex.push(t); } let skin; root.add(g.scene); scene.add(root);
  g.scene.traverse((o) => { if (o.isBone) { B[o.name] = o; rest[o.name] = o.position.clone(); } if (o.isMesh) { o.castShadow = o.receiveShadow = true; o.frustumCulled = false; o.material.map = tex[0]; skin = o.material; o.material.envMapIntensity = 0.7; } });
  const M = { root, B, eyes(shut) { skin.map = tex[shut ? 1 : 0]; },
    bend(n, x = 0, y = 0, z = 0) { B[n].quaternion.premultiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(x, y, z))); root.updateMatrixWorld(true); },
    dir(x, y, z) { return V(x, y, z).applyQuaternion(root.quaternion); }, at(x, y, z) { return root.localToWorld(V(x, y, z)); },
    hand(s, t, pole) { const k = s === "R" ? -1 : 1, h = B["hand" + s]; two(B["arm" + s], B["fore" + s], h, t, pole || M.dir(k, -0.7, -0.2)); },
    leg(s, t, pole) { const k = s === "R" ? -1 : 1, f = B["foot" + s], q = f.getWorldQuaternion(new THREE.Quaternion()); two(B["thigh" + s], B["shin" + s], f, t, pole || M.dir(k * 0.35, 0, 1)); const p = f.parent.getWorldQuaternion(new THREE.Quaternion()); f.quaternion.copy(p.invert().multiply(root.quaternion)); f.updateWorldMatrix(false, true); },
    ank(s) { const k = s === "R" ? -1 : 1; return V(k * 0.10, rest.hips.y + rest["thigh" + s].y + rest["shin" + s].y + rest["foot" + s].y, 0); },
    put(p, yaw = 0, rx = 0) { root.visible = true; M.eyes(rx < 0); for (const n in B) { B[n].quaternion.identity(); B[n].position.copy(rest[n]); } root.position.set(...p); root.rotation.set(rx, yaw, 0, "YXZ"); root.updateMatrixWorld(true); },
    // squat: drop = how far the hips go down; lean forward in radians
    squat(drop, lean = 0.5) { B.hips.position.y -= drop; B.hips.position.z -= drop * 0.35; root.updateMatrixWorld(true); M.bend("hips", lean * 0.45); M.bend("spine", lean * 0.35); M.bend("chest", lean * 0.2); for (const s of ["L", "R"]) { const k = s === "R" ? -1 : 1, a = M.ank(s); M.leg(s, M.at(a.x + k * 0.07, a.y, s === "R" ? 0.12 : -0.06)); } },
    step(z = 0.18) { B.hips.position.y -= 0.05; root.updateMatrixWorld(true); for (const s of ["L", "R"]) { const a = M.ank(s); M.leg(s, M.at(a.x * 1.15, a.y, s === "R" ? z : -z)); } },
    hang() { for (const s of ["L", "R"]) { const k = s === "R" ? -1 : 1; M.hand(s, M.at(k * 0.27, 0.86, 0.06)); } },
    lie(p, yaw) { M.put(p, yaw, -Math.PI / 2); M.hand("R", M.at(-0.33, 0.8, 0.05)); M.hand("L", M.at(0.33, 0.8, 0.05)); } };
  root.visible = false; return M; }
