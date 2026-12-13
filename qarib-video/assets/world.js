// LENTERA - papercut diorama lit by lanterns. Every frame is a pure function of (t, warmth).
import * as THREE from "./three.module.min.js";

export const PAL = {
  night: 0x0f1a24, wallBack: 0x1a2c3a, wallMid: 0x223a4a, wallFront: 0x2b4757,
  paper: 0xefe4cc, kraft: 0xc9a77a, gold: 0xf2b544, ember: 0xffcf7a,
  terracotta: 0xa84a35, sage: 0x5f8a6a, ink: 0x1b2430,
};

// ---------- procedural paper texture (fibres + tooth), deterministic ----------
function rng(seed) { let s = seed >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }
function paperTexture(seed = 7, size = 512) {
  const c = document.createElement("canvas"); c.width = c.height = size; const g = c.getContext("2d");
  const r = rng(seed); g.fillStyle = "#808080"; g.fillRect(0, 0, size, size);
  const img = g.getImageData(0, 0, size, size), d = img.data;
  for (let i = 0; i < d.length; i += 4) { const v = 128 + (r() - 0.5) * 34; d[i] = d[i + 1] = d[i + 2] = v; }
  g.putImageData(img, 0, 0);
  for (let i = 0; i < 900; i++) { // fibres
    g.strokeStyle = `rgba(${r() > 0.5 ? 255 : 0},${r() > 0.5 ? 255 : 0},${r() > 0.5 ? 255 : 0},0)`;
    const v = r() > 0.5 ? 170 : 95; g.strokeStyle = `rgba(${v},${v},${v},${0.10 + r() * 0.12})`;
    g.lineWidth = 0.6 + r(); g.beginPath(); const x = r() * size, y = r() * size, a = r() * 6.28, l = 6 + r() * 22;
    g.moveTo(x, y); g.quadraticCurveTo(x + Math.cos(a + 0.4) * l * 0.5, y + Math.sin(a + 0.4) * l * 0.5, x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke();
  }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}

// radial glow sprite texture
function glowTexture(inner = "rgba(255,214,140,1)") {
  const c = document.createElement("canvas"); c.width = c.height = 256; const g = c.getContext("2d");
  const gr = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  gr.addColorStop(0, inner); gr.addColorStop(0.25, "rgba(255,190,100,0.45)"); gr.addColorStop(1, "rgba(255,170,80,0)");
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256); return new THREE.CanvasTexture(c);
}

export function createWorld(canvas, W, H) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(W, H, false);
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0;
  renderer.outputColorSpace = THREE.SRGBColorSpace;

  const scene = new THREE.Scene(); scene.background = new THREE.Color(PAL.night);
  const camera = new THREE.PerspectiveCamera(30, W / H, 0.1, 100);

  const tex = paperTexture(11); tex.repeat.set(2, 2);
  const mats = [];
  const paper = (color, { emissive = 0x000000, rough = 0.95 } = {}) => {
    const m = new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: 0, map: tex, bumpMap: tex, bumpScale: 0.6, emissive });
    mats.push(m); return m;
  };
  const DEPTH = 0.05;
  const cut = (shape, mat, z, { depth = DEPTH, cast = true, recv = true } = {}) => {
    const geo = new THREE.ExtrudeGeometry(shape, { depth, bevelEnabled: true, bevelThickness: 0.01, bevelSize: 0.012, bevelSegments: 2, curveSegments: 48 });
    const uv = geo.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * 0.25, uv.getY(i) * 0.25);
    const m = new THREE.Mesh(geo, mat); m.position.z = z; m.castShadow = cast; m.receiveShadow = recv; scene.add(m); return m;
  };
  const rect = (x0, y0, x1, y1) => { const s = new THREE.Shape(); s.moveTo(x0, y0); s.lineTo(x1, y0); s.lineTo(x1, y1); s.lineTo(x0, y1); s.closePath(); return s; };
  // pointed (Islamic) arch path, base centre (cx, y0), half width hw, spring height h, apex extra a
  const archPath = (p, cx, y0, hw, h, a, hole = false) => {
    const pts = [[cx - hw, y0], [cx - hw, y0 + h]];
    const k = hole ? p : p; k.moveTo(cx - hw, y0); k.lineTo(cx - hw, y0 + h);
    k.quadraticCurveTo(cx - hw, y0 + h + a * 0.85, cx, y0 + h + a);
    k.quadraticCurveTo(cx + hw, y0 + h + a * 0.85, cx + hw, y0 + h);
    k.lineTo(cx + hw, y0); k.closePath(); return pts;
  };

  // --- back sky with crescent + punched stars ---
  const sky = cut(rect(-9, -6, 9, 12), paper(0x13212e), -7, { cast: false });
  const moonS = new THREE.Shape(); moonS.absarc(0, 0, 0.55, 0, Math.PI * 2, false);
  const moonHole = new THREE.Path(); moonHole.absarc(0.22, 0.12, 0.48, 0, Math.PI * 2, true); moonS.holes.push(moonHole);
  const moon = cut(moonS, paper(0xf3e6c4, { emissive: 0x6b5a33 }), -6.6); moon.position.set(2.6, 6.2, -6.6);
  const starMat = new THREE.MeshBasicMaterial({ color: 0xfff1cc });
  const sr = rng(3);
  for (let i = 0; i < 26; i++) {
    const st = new THREE.Mesh(new THREE.CircleGeometry(0.02 + sr() * 0.03, 8), starMat);
    st.position.set(-5 + sr() * 10, 3.6 + sr() * 5, -6.9); scene.add(st);
  }

  // --- far wall: arcade of arched windows (holes) ---
  const far = rect(-9, -3, 9, 4.6);
  const winGlow = [];
  for (let i = -4; i <= 4; i++) {
    const h = new THREE.Path(); archPath(h, i * 1.25, 0.2, 0.36, 1.5, 0.55, true); far.holes.push(h);
    winGlow.push(i * 1.25);
  }
  const farWall = cut(far, paper(PAL.wallBack), -5);
  // warm light behind windows (a plane between sky and far wall)
  const behind = new THREE.Mesh(new THREE.PlaneGeometry(18, 3.2), new THREE.MeshBasicMaterial({ color: 0xffb860, transparent: true, opacity: 0 }));
  behind.position.set(0, 1.4, -5.6); scene.add(behind);

  // --- mid wall with the big mihrab arch opening ---
  const mid = rect(-9, -3, 9, 9);
  const mih = new THREE.Path(); archPath(mih, 0, -0.6, 1.55, 3.0, 1.35, true); mid.holes.push(mih);
  const midWall = cut(mid, paper(PAL.wallMid), -3.2);
  // decorative inner rim of mihrab (kraft ring = outer arch minus inner arch)
  const rimS = new THREE.Shape(); archPath(rimS, 0, -0.6, 1.72, 3.0, 1.5);
  const rimH = new THREE.Path(); archPath(rimH, 0, -0.6, 1.55, 3.0, 1.35, true); rimS.holes.push(rimH);
  const rim = cut(rimS, paper(PAL.kraft), -3.1);
  // mihrab niche glow
  const glowTex = glowTexture();
  const mihGlow = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, opacity: 0 }));
  mihGlow.scale.set(6.5, 7, 1); mihGlow.position.set(0, 1.7, -4.2); scene.add(mihGlow);

  // --- front pillars (frame the stage, sell the depth) ---
  const pil = rect(-9, -3, 9, 9.5);
  const ph = new THREE.Path(); archPath(ph, 0, -3, 2.75, 7.1, 1.6, true); pil.holes.push(ph);
  const front = cut(pil, paper(PAL.wallFront), -0.8);
  // kraft inner rim on the front arch
  const frS = new THREE.Shape(); archPath(frS, 0, -3, 2.9, 7.1, 1.7);
  const frH = new THREE.Path(); archPath(frH, 0, -3, 2.6, 7.1, 1.5, true); frS.holes.push(frH);
  cut(frS, paper(PAL.kraft), -0.95);

  // --- floor (tilted paper) + prayer mat ---
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(14, 10), paper(0x3a3a3e));
  floor.rotation.x = -Math.PI / 2; floor.position.set(0, -1.6, -3); floor.receiveShadow = true; scene.add(floor);
  const matG = new THREE.Group(); scene.add(matG);
  const matBase = cut(rect(-0.9, -1.4, 0.9, 1.4), paper(PAL.terracotta), 0, { depth: 0.03 }); matG.add(matBase);
  const inner = rect(-0.72, -1.22, 0.72, 1.22); const innerH = new THREE.Path(); archPath(innerH, 0, -1.05, 0.55, 1.4, 0.55, true); inner.holes.push(innerH);
  const matIn = cut(inner, paper(PAL.sage), 0.035, { depth: 0.02 }); matG.add(matIn);
  const matArch = new THREE.Shape(); archPath(matArch, 0, -1.05, 0.55, 1.4, 0.55);
  const matA = cut(matArch, paper(0x7a3427), 0.035, { depth: 0.02 }); matG.add(matA);
  matG.scale.setScalar(0.85); matG.rotation.x = -Math.PI / 2; matG.position.set(0, -1.57, -1.9);

  // --- faceless figure, seen from behind, hands raised in doa ---
  const fig = new THREE.Group(); scene.add(fig);
  const robe = new THREE.Shape(); robe.moveTo(-0.62, -1.55); robe.quadraticCurveTo(-0.66, 0.1, -0.42, 0.55);
  robe.quadraticCurveTo(0, 0.78, 0.42, 0.55); robe.quadraticCurveTo(0.66, 0.1, 0.62, -1.55); robe.closePath();
  const robeM = cut(robe, paper(PAL.paper), 0, { depth: 0.08 }); fig.add(robeM);
  const fold = new THREE.Shape(); fold.moveTo(-0.05, -1.5); fold.quadraticCurveTo(0.02, -0.4, -0.02, 0.5); fold.lineTo(0.03, 0.5); fold.quadraticCurveTo(0.07, -0.4, 0.02, -1.5); fold.closePath();
  const foldM = cut(fold, paper(0xd8ccb2), 0.09, { depth: 0.01 }); fig.add(foldM);
  const head = new THREE.Shape(); head.absarc(0, 0, 0.27, 0, Math.PI * 2);
  const headM = cut(head, paper(0x8a6a4e), 0.02, { depth: 0.07 }); headM.position.set(0, 0.92, 0.02); fig.add(headM);
  const cap = new THREE.Shape(); cap.moveTo(-0.27, 0); cap.quadraticCurveTo(-0.27, 0.27, 0, 0.29); cap.quadraticCurveTo(0.27, 0.27, 0.27, 0); cap.closePath();
  const capM = cut(cap, paper(0xfbf5e6), 0.1, { depth: 0.02 }); capM.position.set(0, 0.95, 0.1); fig.add(capM);
  const hands = [];
  for (const s of [-1, 1]) {
    const arm = new THREE.Shape(); arm.moveTo(0, 0); arm.quadraticCurveTo(s * 0.32, 0.12, s * 0.38, 0.52); arm.lineTo(s * 0.26, 0.56); arm.quadraticCurveTo(s * 0.2, 0.2, 0, 0.12); arm.closePath();
    const a = cut(arm, paper(0xe6d9bd), 0.06, { depth: 0.05 }); a.position.set(s * 0.42, 0.28, 0.06); fig.add(a);
    const hand = new THREE.Shape(); hand.absellipse(0, 0, 0.1, 0.13, 0, Math.PI * 2);
    const hm = cut(hand, paper(0x8a6a4e), 0.1, { depth: 0.04 }); hm.position.set(s * 0.74, 0.9, 0.1); fig.add(hm); hands.push(hm);
  }
  fig.scale.setScalar(0.8); fig.position.set(0, -0.33, -1.7);

  // --- hanging lanterns (cut paper, glowing cores) ---
  const lanterns = [];
  const lanternShape = () => { const s = new THREE.Shape(); s.moveTo(-0.16, -0.32); s.lineTo(0.16, -0.32); s.quadraticCurveTo(0.28, -0.05, 0.16, 0.22); s.lineTo(0.08, 0.36); s.lineTo(-0.08, 0.36); s.lineTo(-0.16, 0.22); s.quadraticCurveTo(-0.28, -0.05, -0.16, -0.32); return s; };
  const coreShape = () => { const s = new THREE.Shape(); s.moveTo(-0.08, -0.2); s.lineTo(0.08, -0.2); s.quadraticCurveTo(0.15, 0, 0.08, 0.18); s.lineTo(-0.08, 0.18); s.quadraticCurveTo(-0.15, 0, -0.08, -0.2); return s; };
  const lanternSpots = [[-2.05, 4.1, -2.0, 2.6], [2.05, 3.8, -2.0, 2.9], [-1.0, 4.9, -4.2, 1.8], [1.1, 5.1, -4.2, 1.6]];
  const stringMat = new THREE.MeshBasicMaterial({ color: 0x0b131b });
  for (const [x, y, z, len] of lanternSpots) {
    const ls = lanternShape();
    for (const hx of [-0.075, 0.075]) { const w = new THREE.Path(); archPath(w, hx, -0.2, 0.045, 0.2, 0.08, true); ls.holes.push(w); }
    const body = cut(ls, paper(0x2a211a), 0, { depth: 0.04 }); body.position.set(x, y, z);
    const capS = new THREE.Shape(); capS.moveTo(-0.1, 0); capS.lineTo(0.1, 0); capS.lineTo(0, 0.16); capS.closePath();
    const capm = cut(capS, paper(PAL.kraft), 0, { depth: 0.03 }); capm.position.set(x, y + 0.36, z + 0.01);
    const coreMat = new THREE.MeshBasicMaterial({ color: 0xffd58a }); const core = new THREE.Mesh(new THREE.ShapeGeometry(coreShape()), coreMat);
    core.position.set(x, y, z - 0.03); core.scale.set(1.5, 1.4, 1); scene.add(core);
    const str = new THREE.Mesh(new THREE.PlaneGeometry(0.012, len), stringMat); str.position.set(x, y + 0.36 + len / 2, z); scene.add(str);
    const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }));
    halo.scale.set(1.6, 1.6, 1); halo.position.set(x, y - 0.05, z + 0.12); scene.add(halo);
    lanterns.push({ core, coreMat, halo, x, y, z });
  }

  // --- lights ---
  const hemi = new THREE.HemisphereLight(0x9cc0e8, 0x1a1410, 0.9); scene.add(hemi);
  const moonKey = new THREE.DirectionalLight(0xb9d2ff, 1.1); moonKey.position.set(-3, 6, 6); moonKey.castShadow = true;
  moonKey.shadow.mapSize.set(2048, 2048); Object.assign(moonKey.shadow.camera, { left: -6, right: 6, top: 8, bottom: -4, near: 0.5, far: 25 });
  moonKey.shadow.radius = 6; moonKey.shadow.bias = -0.0005; scene.add(moonKey);
  const warm = new THREE.PointLight(0xffb45e, 0, 14, 1.6); warm.position.set(0, 2.6, -2.4); warm.castShadow = true;
  warm.shadow.mapSize.set(1024, 1024); warm.shadow.radius = 8; warm.shadow.bias = -0.002; scene.add(warm);
  const lampL = new THREE.PointLight(0xffb45e, 0, 6, 1.8); lampL.position.set(-1.95, 4.4, -1.9); scene.add(lampL);
  const lampR = new THREE.PointLight(0xffb45e, 0, 6, 1.8); lampR.position.set(1.95, 4.1, -1.9); scene.add(lampR);

  // dust motes in the light
  const dust = []; const dr = rng(21);
  for (let i = 0; i < 40; i++) {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, opacity: 0 }));
    const b = { x: -1.6 + dr() * 3.2, y: -1 + dr() * 4.5, z: -3 + dr() * 2.2, sp: 0.1 + dr() * 0.25, ph: dr() * 6.28, sz: 0.04 + dr() * 0.06 };
    s.scale.set(b.sz, b.sz, 1); scene.add(s); dust.push({ s, b });
  }

  const lerp = (a, b, k) => a + (b - a) * k;
  const cA = new THREE.Color(), cB = new THREE.Color();

  // warmth: 0 = cold, lonely (moonlight only); 1 = rahmah (lanterns + mihrab glow)
  function render(t, warmth, cam = {}) {
    const w = Math.max(0, Math.min(1, warmth));
    const flick = 1 + 0.04 * Math.sin(t * 9.1) + 0.03 * Math.sin(t * 13.7 + 1.3);
    hemi.intensity = lerp(0.95, 0.4, w);
    moonKey.intensity = lerp(1.7, 0.6, w);
    warm.intensity = lerp(0, 16, w) * flick;
    lampL.intensity = lampR.intensity = lerp(0.4, 5, w) * flick;
    behind.material.opacity = lerp(0.35, 0.85, w); cA.set(0x3d6a96); cB.set(0xffb860); behind.material.color.copy(cA.lerp(cB, w));
    mihGlow.material.opacity = lerp(0.0, 0.9, w) * flick;
    for (const L of lanterns) {
      cA.set(0x4a4a44); cB.set(0xffd58a); L.coreMat.color.copy(cA.lerp(cB, Math.min(1, 0.1 + w)));
      L.halo.material.opacity = lerp(0.0, 0.95, w) * flick; const sc = lerp(0.9, 1.8, w); L.halo.scale.set(sc, sc, 1);
    }
    cA.set(0x0f1a24); cB.set(0x1a1712); scene.background.copy(cA.lerp(cB, w * 0.6));
    renderer.toneMappingExposure = lerp(0.95, 1.08, w);
    // hands rise a touch while praying
    const lift = 0.04 * Math.sin(t * 1.3);
    hands.forEach((h) => (h.position.y = 0.9 + lift));
    for (const { s, b } of dust) {
      s.position.set(b.x + Math.sin(t * b.sp + b.ph) * 0.2, b.y + ((t * b.sp * 0.6 + b.ph) % 4.5) - 1, b.z);
      s.material.opacity = w * 0.7 * (0.5 + 0.5 * Math.sin(t * 2 + b.ph));
    }
    // camera: slow push + drift (parallax sells the paper layers)
    const push = cam.push ?? 0, sway = Math.sin(t * 0.35) * 0.25;
    camera.position.set(sway + (cam.x ?? 0), 2.2 + (cam.y ?? 0), lerp(19.5, 16.5, push) + (cam.dz ?? 0));
    camera.lookAt(sway * 0.3, 0.55 + (cam.ly ?? 0), -2.5);
    renderer.render(scene, camera);
  }
  // ---------- hanging paper card: string + extruded card + drawn face (canvas texture) ----------
  // draw(ctx, W, H) paints the face; returns a group whose .position is the card centre.
  function hangCard(w, h, draw, { color = PAL.paper, z = -1.0 } = {}) {
    const g = new THREE.Group(); g.position.z = z; scene.add(g);
    const r = 0.06, s = new THREE.Shape();
    s.moveTo(-w / 2 + r, -h / 2); s.lineTo(w / 2 - r, -h / 2); s.quadraticCurveTo(w / 2, -h / 2, w / 2, -h / 2 + r);
    s.lineTo(w / 2, h / 2 - r); s.quadraticCurveTo(w / 2, h / 2, w / 2 - r, h / 2); s.lineTo(-w / 2 + r, h / 2);
    s.quadraticCurveTo(-w / 2, h / 2, -w / 2, h / 2 - r); s.lineTo(-w / 2, -h / 2 + r); s.quadraticCurveTo(-w / 2, -h / 2, -w / 2 + r, -h / 2);
    const geo = new THREE.ExtrudeGeometry(s, { depth: 0.04, bevelEnabled: true, bevelThickness: 0.008, bevelSize: 0.01, bevelSegments: 2 });
    const uv = geo.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * 0.25, uv.getY(i) * 0.25);
    const bm = paper(color); bm.emissive = new THREE.Color(0x4a4236); const body = new THREE.Mesh(geo, bm); body.castShadow = body.receiveShadow = true; g.add(body);
    const c = document.createElement("canvas"); c.width = Math.round(512 * w / h * 1.25); c.height = 640;
    const ctx = c.getContext("2d"); draw(ctx, c.width, c.height);
    const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 4;
    const face = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: tx, transparent: true, roughness: 0.95, emissive: 0xffffff, emissiveMap: tx, emissiveIntensity: 0.38 }));
    face.position.z = 0.055; face.receiveShadow = true; g.add(face);
    const str = new THREE.Mesh(new THREE.PlaneGeometry(0.012, 9), stringMat); str.position.set(0, h / 2 + 4.5, -0.02); g.add(str);
    const pin = new THREE.Mesh(new THREE.CircleGeometry(0.035, 12), new THREE.MeshStandardMaterial({ color: PAL.kraft })); pin.position.set(0, h / 2 - 0.08, 0.06); g.add(pin);
    g.visible = false; return g;
  }
  // flat decal on a card (stamp); draw(ctx,W,H)
  function decal(parent, w, h, draw, z = 0.06) {
    const c = document.createElement("canvas"); c.width = 512; c.height = Math.round(512 * h / w);
    draw(c.getContext("2d"), c.width, c.height);
    const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace;
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: tx, transparent: true, roughness: 0.9, opacity: 0, depthWrite: false }));
    m.renderOrder = 5; m.position.z = z; parent.add(m); return m;
  }
  return { render, renderer, scene, camera, hangCard, decal, THREE };
}
