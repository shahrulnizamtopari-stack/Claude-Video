// Splashes, dust and moving lines.
import * as THREE from 'three';
import { scene, surface } from './look.js';
import { random, clamp } from './maths.js';
/** Burst of droplets. bursts: [{ t, x, z, y, n, spread, up }] */
export function burst(bursts, { hex = '#ffffff', dot = 0.3, seed = 5 } = {}) {
  const r = random(seed), parts = [];
  for (const b of bursts) for (let i = 0; i < (b.n ?? 200); i++) {
    const a = r() * Math.PI * 2, v = (b.spread ?? 6) * (0.3 + r());
    parts.push({ b, x: b.x + (r() - 0.5) * 3, z: b.z + (r() - 0.5) * 3, vx: Math.cos(a) * v, vz: Math.sin(a) * v, vy: (b.up ?? 14) * (0.4 + r() * 0.8), s: dot * (0.4 + r()) });
  }
  const m = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), surface(hex, { rough: 0.6 }), parts.length), M = new THREE.Matrix4();
  m.frustumCulled = false; scene.add(m);
  m.set = (t) => {
    parts.forEach((p, i) => { const k = t - p.b.t, y = (p.b.y ?? 0) + p.vy * k - 11 * k * k, s = k > 0 && y > (p.b.y ?? 0) - 0.5 ? p.s : 0; m.setMatrixAt(i, M.makeScale(s, s, s).setPosition(p.x + p.vx * k, y, p.z + p.vz * k)); });
    m.instanceMatrix.needsUpdate = true;
  };
  m.set(-1); return m;
}
/** Soft dust or smoke clouds. puffs: [{ t, x, y, z, n, spread, rise, life }] */
export function dust(puffs, { hex = '#c9b592', seed = 6, dot = 2.4, opacity = 0.3 } = {}) {
  const r = random(seed), c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d');
  for (let i = 0; i < 26; i++) { const x = 64 + (r() - 0.5) * 50, y = 64 + (r() - 0.5) * 50, R = 12 + r() * 22, f = g.createRadialGradient(x, y, 0, x, y, R); f.addColorStop(0, 'rgba(255,255,255,.16)'); f.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = f; g.fillRect(0, 0, 128, 128); }
  const map = new THREE.CanvasTexture(c), all = [], root = new THREE.Group(); scene.add(root);
  for (const p of puffs) for (let i = 0; i < (p.n ?? 16); i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map, color: hex, transparent: true, depthWrite: false, rotation: r() * 6 })); s.layers.set(1); root.add(s); all.push({ s, p, a: r() * 6.28, d: 0.4 + r(), h: r(), big: 0.6 + r() * 0.8 }); }
  root.set = (t) => { for (const { s, p, a, d, h, big } of all) { const life = p.life ?? 2, k = (t - p.t) / life; s.visible = k > 0 && k < 1; if (!s.visible) continue; const e = 1 - (1 - k) ** 2.5; s.position.set(p.x + Math.cos(a) * d * (p.spread ?? 6) * e, (p.y ?? 0) + 0.5 + h * (p.rise ?? 3) * e, p.z + Math.sin(a) * d * (p.spread ?? 6) * e); s.scale.setScalar(dot * big * (0.5 + 1.6 * e)); s.material.opacity = opacity * Math.min(1, k * 8) * (1 - k); } };
  root.set(-1); return root;
}
/** Wind or current lines. set(t, amount, path) with path(u 0..1, line, out): line = {a, b, c} random 0..1 values. */
export function streaks(n = 40, { hex = '#ffffff', width = 0.09, length = 0.16, seed = 9 } = {}) {
  const r = random(seed), SEG = 14, A = new THREE.Vector3(), B = new THREE.Vector3(), lines = Array.from({ length: n }, () => ({ a: r(), b: r(), c: r(), speed: 0.25 + r() * 0.15, shift: r() }));
  const g = new THREE.BufferGeometry(), pos = new Float32Array(n * SEG * 18); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const mat = new THREE.MeshBasicMaterial({ color: hex, transparent: true, side: THREE.DoubleSide, depthWrite: false }), m = new THREE.Mesh(g, mat); m.frustumCulled = false; m.layers.set(1); scene.add(m);
  m.set = (t, amount, path) => {
    m.visible = amount > 0.01; if (!m.visible) return;
    mat.opacity = 0.7 * amount; let o = 0;
    for (const l of lines) {
      const head = ((t * l.speed + l.shift) % 1) * (1 + length);
      for (let s = 0; s < SEG; s++) {
        path(clamp(head - length * (s / SEG)), l, A); path(clamp(head - length * ((s + 1) / SEG)), l, B);
        const w0 = width * Math.sin(Math.PI * s / SEG), w1 = width * Math.sin(Math.PI * (s + 1) / SEG);
        for (const [p, w] of [[A, w0], [A, -w0], [B, w1], [B, w1], [A, -w0], [B, -w1]]) { pos[o++] = p.x; pos[o++] = p.y + w; pos[o++] = p.z; }
      }
    }
    g.attributes.position.needsUpdate = true;
  };
  return m;
}
