// 3D props drawn on a transparent canvas above the globe: flying banknotes, note stack -> coin,
// rattan cane, judge's gavel, mule figures. Every frame is a pure function of the state passed to render().
import * as THREE from "./lib/three.module.min.js";

const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const eout = (x) => 1 - Math.pow(1 - clamp(x), 3);
const ein = (x) => Math.pow(clamp(x), 3);
const rnd = (i, k = 0) => { const s = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return s - Math.floor(s); };

function noteTex() {
  const c = document.createElement("canvas"); c.width = 512; c.height = 246; const x = c.getContext("2d");
  const g = x.createLinearGradient(0, 0, 512, 246); g.addColorStop(0, "#5b3a8c"); g.addColorStop(0.55, "#3c5f9c"); g.addColorStop(1, "#6a3f86");
  x.fillStyle = g; x.fillRect(0, 0, 512, 246);
  x.strokeStyle = "rgba(255,255,255,.55)"; x.lineWidth = 6; x.strokeRect(10, 10, 492, 226);
  x.strokeStyle = "rgba(255,255,255,.18)"; x.lineWidth = 2; for (let r = 20; r < 110; r += 12) { x.beginPath(); x.arc(390, 123, r, 0, 7); x.stroke(); }
  x.fillStyle = "#fff"; x.font = "italic 800 92px Inter, sans-serif"; x.fillText("RM100", 34, 150);
  x.font = "700 22px Mono, monospace"; x.fillStyle = "rgba(255,255,255,.7)"; x.fillText("SERATUS RINGGIT", 38, 196);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
function coinTex() {
  const c = document.createElement("canvas"); c.width = c.height = 512; const x = c.getContext("2d");
  const g = x.createRadialGradient(200, 180, 20, 256, 256, 256); g.addColorStop(0, "#fff1b8"); g.addColorStop(0.6, "#e0b44a"); g.addColorStop(1, "#9c7420");
  x.fillStyle = g; x.beginPath(); x.arc(256, 256, 256, 0, 7); x.fill();
  x.strokeStyle = "rgba(90,60,10,.55)"; x.lineWidth = 10; x.beginPath(); x.arc(256, 256, 226, 0, 7); x.stroke();
  x.fillStyle = "#5a3d0a"; x.textAlign = "center"; x.font = "800 210px Inter, sans-serif"; x.fillText("23", 256, 300);
  x.font = "800 70px Inter, sans-serif"; x.fillText("SEN", 256, 390);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.center.set(0.5, 0.5); t.rotation = Math.PI / 2; return t;
}

export function createProps(canvas, { W = 1080, H = 1920, scale = 1 } = {}) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(scale); renderer.setSize(W, H, false); renderer.setClearColor(0x000000, 0);
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(30, W / H, 0.1, 100); camera.position.set(0, 0, 10); camera.lookAt(0, 0, 0);
  const U = (10 * Math.tan(15 * Math.PI / 180) * 2) / H; // world units per pixel at z=0
  const sy = (py) => (H / 2 - py) * U, sx = (px) => (px - W / 2) * U;
  scene.add(new THREE.HemisphereLight(0xe8f0ff, 0x1a1a28, 1.6));
  const key = new THREE.DirectionalLight(0xffffff, 2.2); key.position.set(-3, 5, 6); scene.add(key);
  const rim = new THREE.DirectionalLight(0xff4060, 1.2); rim.position.set(4, -2, -3); scene.add(rim);

  // ---------- banknotes (hook burst + stack) ----------
  const nTex = noteTex();
  const noteGeo = new THREE.PlaneGeometry(1.0, 0.48);
  const noteMat = new THREE.MeshStandardMaterial({ map: nTex, side: THREE.DoubleSide, roughness: 0.6, metalness: 0.05, transparent: true });
  const NOTES = Array.from({ length: 44 }, (_, i) => { const m = new THREE.Mesh(noteGeo, noteMat.clone()); m.visible = false; scene.add(m); return m; });

  // ---------- coin ----------
  const cTex = coinTex();
  const gold = new THREE.MeshStandardMaterial({ color: 0xd9ad45, metalness: 0.85, roughness: 0.3 });
  const coin = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.62, 0.09, 64), [gold, new THREE.MeshStandardMaterial({ map: cTex, metalness: 0.6, roughness: 0.35 }), new THREE.MeshStandardMaterial({ map: cTex, metalness: 0.6, roughness: 0.35 })]);
  const coinG = new THREE.Group(); coinG.add(coin); coin.rotation.x = Math.PI / 2; scene.add(coinG); coinG.visible = false;

  // ---------- rattan cane (pivot at the handle) ----------
  const cane = new THREE.Group(); scene.add(cane); cane.visible = false;
  const caneMat = new THREE.MeshStandardMaterial({ color: 0xc9a066, roughness: 0.55, transparent: true });
  const rod = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.06, 3.4, 20), caneMat); rod.rotation.z = Math.PI / 2; rod.position.x = -1.7; cane.add(rod);
  for (let i = 1; i < 6; i++) { const n = new THREE.Mesh(new THREE.TorusGeometry(0.055, 0.018, 8, 20), new THREE.MeshStandardMaterial({ color: 0x8a6232, roughness: 0.6 })); n.rotation.y = Math.PI / 2; n.position.x = -i * 0.58; cane.add(n); }
  const grip = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 0.5, 20), new THREE.MeshStandardMaterial({ color: 0x3a2a1a, roughness: 0.7 })); grip.rotation.z = Math.PI / 2; grip.position.x = 0.15; cane.add(grip);
  const ghosts = [0.45, 0.25, 0.12].map((o) => { const g2 = cane.clone(); g2.traverse((m) => { if (m.material) { m.material = m.material.clone(); m.material.transparent = true; m.material.opacity = o; } }); g2.visible = false; scene.add(g2); return g2; });
  const flash = new THREE.Mesh(new THREE.CircleGeometry(1, 48), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
  scene.add(flash); flash.visible = false;

  // ---------- gavel ----------
  const gavel = new THREE.Group(); scene.add(gavel); gavel.visible = false;
  const wood = new THREE.MeshStandardMaterial({ color: 0x5a2f18, roughness: 0.45, metalness: 0.05 });
  const brass = new THREE.MeshStandardMaterial({ color: 0xd4a84a, roughness: 0.3, metalness: 0.9 });
  const head = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.3, 1.1, 32), wood); head.rotation.z = Math.PI / 2; head.position.set(-1.9, 0, 0); gavel.add(head);
  for (const s of [-0.38, 0.38]) { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.315, 0.315, 0.08, 32), brass); b.rotation.z = Math.PI / 2; b.position.set(-1.9 + s, 0, 0); gavel.add(b); }
  const handle = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.09, 1.9, 20), wood); handle.position.set(-0.95, 0, 0); handle.rotation.z = Math.PI / 2; gavel.add(handle);
  const block = new THREE.Mesh(new THREE.CylinderGeometry(0.75, 0.82, 0.24, 48), wood); scene.add(block); block.visible = false;
  const ring = new THREE.Mesh(new THREE.TorusGeometry(1, 0.03, 8, 80), new THREE.MeshBasicMaterial({ color: 0xff4060, transparent: true, depthWrite: false })); ring.rotation.x = Math.PI / 2; scene.add(ring); ring.visible = false;

  // ---------- mule figures ----------
  const people = new THREE.Group(); scene.add(people); people.visible = false;
  const grey = () => new THREE.MeshStandardMaterial({ color: 0x5b6573, roughness: 0.6, emissive: 0xff2d46, emissiveIntensity: 0 });
  const body = new THREE.CapsuleGeometry(0.11, 0.22, 6, 12), hd = new THREE.SphereGeometry(0.095, 16, 12);
  const FIG = [];
  for (let r = 0; r < 4; r++) for (let c = 0; c < 10; c++) {
    const m = grey(), f = new THREE.Group(); const b = new THREE.Mesh(body, m), h = new THREE.Mesh(hd, m); b.position.y = 0.22; h.position.y = 0.52; f.add(b, h);
    f.position.set((c - 4.5) * 0.36, 0, (r - 1.5) * 0.42); people.add(f); FIG.push({ f, m });
  }
  people.rotation.x = 0.5;

  const all = () => { for (const n of NOTES) n.visible = false; coinG.visible = cane.visible = gavel.visible = block.visible = ring.visible = flash.visible = people.visible = false; ghosts.forEach((g2) => (g2.visible = false)); };

  // state: { burst:{t,k,x,y}, stack:{t,k,x,y,blow}, cane:{t,k,x,y,hits:[...]}, gavel:{t,k,x,y,slam}, mules:{t,k,x,y,red:[times]} }
  function render(S) {
    all();
    if (S.burst && S.burst.k > 0) { const { t, k, x, y } = S.burst; const ox = sx(x), oy = sy(y);
      NOTES.forEach((n, i) => { const d = t - rnd(i) * 1.2; if (d < 0) return; n.visible = true;
        const a = (rnd(i, 1) - 0.5) * 2.6, sp = 0.9 + rnd(i, 2) * 1.1;
        n.position.set(ox + Math.sin(a) * sp * d * 1.1 + 0.25 * Math.sin(d * 3 + i), oy + 0.2 + sp * d * 0.9 + 0.35 * d * d, rnd(i, 3) * 1.4);
        n.rotation.set(d * (1.5 + rnd(i, 4) * 3), d * (1 + rnd(i, 5) * 2.5), d * (rnd(i, 6) - 0.5) * 4);
        n.scale.setScalar(0.5 + rnd(i, 7) * 0.35); n.material.opacity = k * clamp(d / 0.15) * (1 - clamp((d - 2.6) / 0.5)); }); }
    if (S.flow && S.flow.k > 0) { const { t, k, arcs } = S.flow;
      NOTES.forEach((n, i) => { if (i >= 36) return; const A = arcs[i % arcs.length]; const u = ((t * 0.42 + rnd(i, 9)) % 1 + 1) % 1; const d = t - rnd(i, 8) * 0.8; if (d < 0) return;
        const q = (a, c, b) => (1 - u) * (1 - u) * a + 2 * (1 - u) * u * c + u * u * b;
        n.visible = true; n.position.set(sx(q(A[0], A[2], A[4])), sy(q(A[1], A[3], A[5])), 0.3 + rnd(i, 3) * 0.6);
        n.rotation.set(t * (2 + rnd(i, 4) * 2) + i, t * (1.5 + rnd(i, 5)) + i, i); n.scale.setScalar(0.4 + rnd(i, 7) * 0.14);
        n.material.opacity = k * Math.sin(Math.PI * u) * clamp(d / 0.2); }); }
    if (S.stack && S.stack.k > 0) { const { t, k, x, y, blow } = S.stack; const ox = sx(x), oy = sy(y);
      NOTES.slice(0, 40).forEach((n, i) => { n.visible = true; const d = t - blow - i * 0.018;
        const base = new THREE.Vector3(ox, oy - 0.7 + i * 0.035, 0); n.rotation.set(-Math.PI / 2 + 0.75, 0.15, 0.05);
        if (d > 0) { base.x += 2.6 * d * d + 1.2 * d; base.y += 2.2 * d * d + rnd(i) * d; base.z += rnd(i, 1) * 2 * d; n.rotation.x += d * (3 + rnd(i) * 4); n.rotation.z += d * 3 * (rnd(i, 2) - 0.5); }
        n.position.copy(base); n.scale.setScalar(1.25); n.material.opacity = k * (1 - clamp((d - 1.2) / 0.5)); });
      const cd = t - blow - 0.5; if (cd > 0) { coinG.visible = true; const drop = cd < 0.5 ? (1 - eout(cd / 0.5)) * 2.5 : 0.12 * Math.exp(-6 * (cd - 0.5)) * Math.abs(Math.sin(12 * (cd - 0.5)));
        coinG.position.set(ox, oy - 0.2 + drop, 0.5); coinG.rotation.set(0.12, t * 2.4, 0); coinG.scale.setScalar(k); } }
    if (S.cane && S.cane.k > 0) { const { t, k, x, y, hits = [] } = S.cane; cane.visible = true; cane.position.set(sx(x), sy(y), 0.5);
      const ang = (tt) => { let a = -1.05; for (const h of hits) { const d = tt - h; if (d > -0.14 && d < 0) a = -1.05 + 1.25 * ein((d + 0.14) / 0.14); else if (d >= 0 && d < 0.45) a = 0.2 - 1.25 * eout(d / 0.45); } return a; };
      cane.rotation.set(0.15, 0.25, -ang(t)); cane.scale.setScalar(k);
      ghosts.forEach((g2, j) => { const tt = t - 0.025 * (j + 1); g2.visible = true; g2.position.copy(cane.position); g2.rotation.set(0.15, 0.25, -ang(tt)); g2.scale.setScalar(k); });
      let fl = 0; for (const h of hits) fl = Math.max(fl, clamp(1 - (t - h) / 0.18) * (t >= h ? 1 : 0));
      if (fl > 0) { flash.visible = true; flash.position.set(sx(x) - 3.0, sy(y) - 0.9, 0.6); flash.scale.setScalar(0.15 + 0.45 * (1 - fl)); flash.material.opacity = fl * 0.6; } }
    if (S.gavel && S.gavel.k > 0) { const { t, k, x, y, slam } = S.gavel; const ox = sx(x), oy = sy(y);
      gavel.visible = block.visible = true; block.position.set(ox - 1.9, oy - 0.62, 0); block.rotation.set(0.35, 0, 0); block.scale.setScalar(0.75 * k);
      const d = t - slam; let a = d < -0.25 ? -0.75 - 0.1 * Math.sin(t * 3) : d < 0 ? -0.75 + 0.75 * ein((d + 0.25) / 0.25) : 0.12 * Math.exp(-7 * d) * Math.abs(Math.sin(14 * d)) * -1;
      gavel.position.set(ox, oy, 0.2); gavel.rotation.set(0.35, -0.25, -a); gavel.scale.setScalar(k);
      if (d > 0 && d < 0.8) { ring.visible = true; ring.position.set(ox - 1.9, oy - 0.5, 0.1); ring.rotation.set(Math.PI / 2 - 0.35, 0, 0); ring.scale.setScalar(0.6 + 2.6 * eout(d / 0.8)); ring.material.opacity = (1 - d / 0.8) * k; } }
    if (S.mules && S.mules.k > 0) { const { t, k, x, y, red = [] } = S.mules; people.visible = true; people.position.set(sx(x), sy(y), 0); people.scale.setScalar(0.72 * k);
      people.rotation.y = 0.15 * Math.sin(t * 0.6);
      FIG.forEach(({ f, m }, i) => { const on = i < red.length ? clamp((t - red[i]) / 0.15) : 0; m.color.setHex(on > 0.5 ? 0xff2d46 : 0x5b6573); m.emissiveIntensity = on * 0.8;
        f.position.y = on > 0 ? 0.12 * Math.exp(-5 * (t - red[i])) * Math.abs(Math.sin(10 * (t - red[i]))) : 0; }); }
    renderer.render(scene, camera);
  }
  return { render, renderer };
}
