// Shared helpers: seeded random, a quad-based mesh builder with UVs in metres, and canvas textures.
import * as THREE from "three";
import { mergeGeometries } from "./lib/jsm/utils/BufferGeometryUtils.js";
export { THREE, mergeGeometries };
export const V = (x, y, z) => new THREE.Vector3(x, y, z);
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, t) => a + (b - a) * t;
export const ss = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const lin = (a, b, x) => clamp((x - a) / (b - a));
export function rng(seed) { let s = seed >>> 0; return () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

// Quad builder. UVs are in metres so textures keep real-world scale.
export class Quads {
  constructor() { this.p = []; this.n = []; this.u = []; }
  quad(a, b, c, d, uv) { // counter-clockwise seen from outside: a bottom-left, b bottom-right, c top-right, d top-left
    const n = b.clone().sub(a).cross(d.clone().sub(a)); if (n.lengthSq() < 1e-9) n.copy(c).sub(b).cross(a.clone().sub(b)); n.normalize();
    const w = a.distanceTo(b), h = a.distanceTo(d); uv = uv || [[0, 0], [w, 0], [w, h], [0, h]];
    for (const i of [0, 1, 2, 0, 2, 3]) { const q = [a, b, c, d][i]; this.p.push(q.x, q.y, q.z); this.n.push(n.x, n.y, n.z); this.u.push(uv[i][0], uv[i][1]); }
    return this;
  }
  // frustum between two rectangles given as [x0,x1,z0,z1] at heights y0,y1
  frustum(r0, y0, r1, y1, cap = true) {
    const B = [V(r0[0], y0, r0[3]), V(r0[1], y0, r0[3]), V(r0[1], y0, r0[2]), V(r0[0], y0, r0[2])];
    const T = [V(r1[0], y1, r1[3]), V(r1[1], y1, r1[3]), V(r1[1], y1, r1[2]), V(r1[0], y1, r1[2])];
    for (let i = 0; i < 4; i++) { const j = (i + 1) % 4, w = B[i].distanceTo(B[j]); this.quad(B[i], B[j], T[j], T[i], [[-w / 2, y0], [w / 2, y0], [w / 2, y1], [-w / 2, y1]]); }
    if (cap) { this.quad(T[0], T[1], T[2], T[3]); this.quad(B[3], B[2], B[1], B[0]); }
    return this;
  }
  box(x0, x1, y0, y1, z0, z1) { return this.frustum([x0, x1, z0, z1], y0, [x0, x1, z0, z1], y1); }
  geo() {
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(this.n, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(this.u, 2));
    return g;
  }
}
// straight bar of square section between two points
export function bar(a, b, w = 0.1, h = w) {
  const d = b.clone().sub(a), L = d.length(); const g = new THREE.BoxGeometry(w, h, L).toNonIndexed();
  const m = new THREE.Matrix4().lookAt(b, a, Math.abs(d.y / L) > 0.98 ? V(1, 0, 0) : V(0, 1, 0)); m.setPosition(a.clone().add(b).multiplyScalar(0.5));
  return g.applyMatrix4(m);
}
// four-chord lattice mast or jib between two points
export function lattice(a, b, s, step = s * 1.2, t = 0.09) {
  const d = b.clone().sub(a), L = d.length(), n = Math.max(1, Math.round(L / step)); d.normalize();
  const up = Math.abs(d.y) > 0.9 ? V(1, 0, 0) : V(0, 1, 0), r = d.clone().cross(up).normalize(), u = r.clone().cross(d).normalize();
  const c = (i, k) => a.clone().addScaledVector(d, (L * k) / n).addScaledVector(r, (i === 0 || i === 3 ? -s : s) / 2).addScaledVector(u, (i < 2 ? -s : s) / 2);
  const out = []; for (let i = 0; i < 4; i++) { out.push(bar(c(i, 0), c(i, n), t * 1.5)); for (let k = 0; k < n; k++) { const j = (i + 1) % 4; out.push(bar(c(i, k), c(j, k + 1), t)); out.push(bar(c(i, k), c(j, k), t)); } }
  return mergeGeometries(out);
}
export function tint(g, hex) { const c = new THREE.Color(hex), n = g.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) { a[i * 3] = c.r; a[i * 3 + 1] = c.g; a[i * 3 + 2] = c.b; } g.setAttribute("color", new THREE.BufferAttribute(a, 3)); return g; }
export const flat = (g) => (g.index ? g.toNonIndexed() : g);
export const join = (list) => { const l = list.map(flat); if (l.some((g) => !g.attributes.uv)) l.forEach((g) => { if (!g.attributes.uv) g.setAttribute("uv", new THREE.BufferAttribute(new Float32Array(g.attributes.position.count * 2), 2)); }); return mergeGeometries(l); };

export function canvas(w, h, draw, { srgb = true, tile = null, clampEdge = false } = {}) {
  const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  if (!clampEdge) t.wrapS = t.wrapT = THREE.RepeatWrapping; if (tile) t.repeat.set(1 / tile[0], 1 / tile[1]);
  return t;
}
export function speckle(g, w, h, n, a, r, seed = 1, s = 2) { for (let i = 0; i < n; i++) { const v = r() < 0.5 ? 0 : 255; g.fillStyle = `rgba(${v},${v},${v},${a * r()})`; const q = 1 + r() * s; g.fillRect(r() * w, r() * h, q, q); } }
export function blotch(g, w, h, n, cols, r, smin, smax, a) { for (let i = 0; i < n; i++) { const x = r() * w, y = r() * h, s = lerp(smin, smax, r()), c = cols[(r() * cols.length) | 0]; for (const ox of [0, -w, w]) for (const oy of [0, -h, h]) { if (x + ox < -s || x + ox > w + s || y + oy < -s || y + oy > h + s) continue; const gr = g.createRadialGradient(x + ox, y + oy, 0, x + ox, y + oy, s); gr.addColorStop(0, `rgba(${c},${a})`); gr.addColorStop(1, `rgba(${c},0)`); g.fillStyle = gr; g.fillRect(x + ox - s, y + oy - s, 2 * s, 2 * s); } } }
