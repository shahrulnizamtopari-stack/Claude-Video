// Cartoon "big head" runner for the Jho Low film. Caricature only: no photo likeness.
// makeRunner() -> { group, pose(phase, opts) }. Height ~2.0 units (head ~1.0 of it), feet at y=0, faces +X (runs right).
import * as THREE from "./lib/three.module.min.js";

const M = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.55, ...o });

export function makeRunner({ disguise = false } = {}) {
  const skin = M(0xf0c39c, { roughness: 0.6, emissive: 0x3a1c10 });
  const suit = M(0x1f2433, { roughness: 0.7, emissive: 0x05060a });
  const black = M(0x111012, { roughness: 0.4 });
  const white = M(0xf4f1ee, { roughness: 0.6, emissive: 0x333030 });
  const red = M(0xe4221b, { roughness: 0.45, emissive: 0x3a0504 });
  const hairM = M(0x161214, { roughness: 0.35 });
  const grp = new THREE.Group(), body = new THREE.Group(); grp.add(body);

  // ---- head (big) ----
  const head = new THREE.Group(); head.position.set(0, 1.42, 0); body.add(head);
  const skull = new THREE.Mesh(new THREE.SphereGeometry(0.5, 48, 40), skin); skull.scale.set(1.0, 0.94, 1.0); head.add(skull);
  for (const s of [-1, 1]) { // chubby cheeks + ears
    const ch = new THREE.Mesh(new THREE.SphereGeometry(0.16, 24, 20), skin); ch.position.set(0.28, -0.14, 0.24 * s); head.add(ch);
    const ear = new THREE.Mesh(new THREE.SphereGeometry(0.1, 16, 12), skin); ear.scale.set(0.6, 1, 0.5); ear.position.set(-0.02, -0.02, 0.49 * s); head.add(ear);
  }
  const chin = new THREE.Mesh(new THREE.SphereGeometry(0.28, 24, 20), skin); chin.position.set(0.1, -0.27, 0); chin.scale.set(1, 0.65, 1.15); head.add(chin);
  // hair: cap, side parting
  const cap = new THREE.Mesh(new THREE.SphereGeometry(0.515, 48, 24, 0, Math.PI * 2, 0, Math.PI * 0.42), hairM);
  cap.rotation.z = 0.32; cap.position.set(-0.03, 0.03, 0); head.add(cap);
  const fringe = new THREE.Mesh(new THREE.SphereGeometry(0.2, 20, 14), hairM); fringe.scale.set(0.75, 0.32, 1.45); fringe.position.set(0.24, 0.36, -0.1); fringe.rotation.z = -0.5; head.add(fringe);
  // eyes behind round glasses
  const eyes = [];
  for (const s of [-1, 1]) {
    const e = new THREE.Mesh(new THREE.SphereGeometry(0.055, 16, 12), black); e.position.set(0.455, 0.04, 0.16 * s); head.add(e); eyes.push(e);
    const hl = new THREE.Mesh(new THREE.SphereGeometry(0.018, 8, 6), white); hl.position.set(0.5, 0.065, 0.16 * s + 0.02); head.add(hl);
    const brow = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.03, 0.15), hairM); brow.position.set(0.46, 0.19, 0.16 * s); brow.rotation.x = 0.25 * s; head.add(brow);
    const rim = new THREE.Mesh(new THREE.TorusGeometry(0.12, 0.018, 10, 32), black); rim.position.set(0.5, 0.04, 0.165 * s); rim.rotation.y = Math.PI / 2; head.add(rim);
    const lens = new THREE.Mesh(new THREE.CircleGeometry(0.115, 28), new THREE.MeshStandardMaterial({ color: disguise ? 0x050505 : 0xbfd8ff, transparent: true, opacity: disguise ? 0.95 : 0.18, roughness: 0.1 }));
    lens.position.set(0.505, 0.04, 0.165 * s); lens.rotation.y = Math.PI / 2; head.add(lens);
    const arm = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.42, 6), black); arm.rotation.x = Math.PI / 2; arm.rotation.z = Math.PI / 2;
    arm.position.set(0.28, 0.06, 0.29 * s); head.add(arm);
  }
  const bridge = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.09, 6), black); bridge.rotation.x = Math.PI / 2; bridge.position.set(0.53, 0.05, 0); head.add(bridge);
  const nose = new THREE.Mesh(new THREE.SphereGeometry(0.06, 16, 12), skin); nose.position.set(0.52, -0.06, 0); head.add(nose);
  // mouth: open worried "o" (running) – swapped to grin with opts.grin
  const mouthO = new THREE.Mesh(new THREE.SphereGeometry(0.05, 16, 12), M(0x4a1512)); mouthO.scale.set(0.4, 1, 1.3); mouthO.position.set(0.47, -0.2, 0); head.add(mouthO);
  const grin = new THREE.Mesh(new THREE.TorusGeometry(0.09, 0.016, 8, 24, Math.PI), M(0x4a1512)); grin.rotation.set(0, Math.PI / 2, Math.PI); grin.position.set(0.47, -0.15, 0); head.add(grin);
  let stache = null;
  if (disguise) { stache = new THREE.Mesh(new THREE.CapsuleGeometry(0.035, 0.16, 6, 12), hairM); stache.rotation.x = Math.PI / 2; stache.position.set(0.5, -0.12, 0); head.add(stache); }
  // sweat drops
  const sweat = [];
  for (let i = 0; i < 3; i++) { const d = new THREE.Mesh(new THREE.SphereGeometry(0.04, 12, 10), M(0x9fd6ff, { emissive: 0x204060, transparent: true, opacity: 0.9 })); d.scale.set(0.8, 1.3, 0.8); head.add(d); sweat.push(d); }

  // ---- torso (short, round) ----
  const torso = new THREE.Mesh(new THREE.CapsuleGeometry(0.27, 0.32, 8, 24), suit); torso.position.set(0, 0.78, 0); torso.scale.set(1, 1, 1.05); body.add(torso);
  const shirt = new THREE.Mesh(new THREE.ConeGeometry(0.12, 0.34, 3), white); shirt.rotation.z = Math.PI; shirt.rotation.y = Math.PI / 6; shirt.position.set(0.24, 0.98, 0); shirt.scale.set(0.5, 1, 1); body.add(shirt);
  const tie = new THREE.Mesh(new THREE.ConeGeometry(0.045, 0.34, 4), red); tie.rotation.z = Math.PI; tie.position.set(0.275, 0.9, 0); body.add(tie);
  const knot = new THREE.Mesh(new THREE.SphereGeometry(0.04, 10, 8), red); knot.position.set(0.27, 1.06, 0); body.add(knot);

  // ---- limbs: pivot groups ----
  const limb = (len, r, mat, endR, endMat, px, py, pz) => {
    const pv = new THREE.Group(); pv.position.set(px, py, pz);
    const seg = new THREE.Mesh(new THREE.CapsuleGeometry(r, len, 6, 14), mat); seg.position.y = -len / 2; pv.add(seg);
    const end = new THREE.Mesh(new THREE.SphereGeometry(endR, 14, 12), endMat); end.position.y = -len - r * 0.6; pv.add(end);
    return { pv, end };
  };
  const arms = [-1, 1].map((s) => { const a = limb(0.34, 0.075, suit, 0.085, skin, 0, 1.0, 0.33 * s); body.add(a.pv); return a; });
  const legs = [-1, 1].map((s) => { const l = limb(0.26, 0.085, suit, 0.01, black, 0, 0.5, 0.13 * s); body.add(l.pv);
    const shoe = new THREE.Mesh(new THREE.CapsuleGeometry(0.075, 0.14, 6, 12), black); shoe.rotation.z = Math.PI / 2; shoe.position.set(0.06, -0.38, 0); l.pv.add(shoe); return l; });
  // money bag in the front hand
  const bag = new THREE.Group();
  const sack = new THREE.Mesh(new THREE.SphereGeometry(0.2, 24, 20), M(0xb98a4a, { emissive: 0x2a1a08 })); sack.scale.set(1, 0.9, 0.9); bag.add(sack);
  const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.09, 0.1, 12), M(0x8a6232)); neck.position.y = 0.2; bag.add(neck);
  const cv = document.createElement("canvas"); cv.width = 128; cv.height = 128; const cx = cv.getContext("2d");
  cx.fillStyle = "#e4221b"; cx.font = "900 70px Inter, Arial"; cx.textAlign = "center"; cx.textBaseline = "middle"; cx.fillText("$", 64, 68);
  const lbl = new THREE.Mesh(new THREE.PlaneGeometry(0.22, 0.22), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(cv), transparent: true }));
  lbl.position.set(0, 0, 0.185); bag.add(lbl);
  bag.position.set(0, -0.55, 0.05); arms[1].pv.add(bag);

  grp.scale.setScalar(1);
  // phase: run cycle in turns (0..1 = one stride). opts: run(0..1 amount), lean, grin, bag, look (head yaw), jump (0..1), scared
  function pose(phase = 0, o = {}) {
    const run = o.run ?? 1, a = Math.sin(phase * Math.PI * 2), b = Math.cos(phase * Math.PI * 2);
    legs[0].pv.rotation.z = a * 0.95 * run; legs[1].pv.rotation.z = -a * 0.95 * run;
    arms[0].pv.rotation.z = -a * 1.1 * run; arms[1].pv.rotation.z = a * 1.1 * run - (o.bag === false ? 0 : 0.15);
    arms[0].pv.rotation.x = -0.25; arms[1].pv.rotation.x = 0.25;
    if (o.armsUp) { arms[0].pv.rotation.set(-0.5, 0, 2.6); arms[1].pv.rotation.set(0.5, 0, 2.6); }
    body.position.y = Math.abs(b) * 0.12 * run + (o.jump || 0) * 0.6;
    body.rotation.z = -(o.lean ?? 0.22 * run);
    head.rotation.z = 0.12 * run + Math.sin(phase * Math.PI * 4) * 0.04 * run; head.rotation.y = o.look || 0;
    head.scale.setScalar(o.headPop || 1);
    bag.visible = o.bag !== false && !o.armsUp;
    mouthO.visible = !o.grin; grin.visible = !!o.grin;
    sweat.forEach((d, i) => { const t = (phase * 2 + i / 3) % 1; d.visible = run > 0.3 && !o.grin;
      d.position.set(-0.2 - t * 0.5, 0.35 + Math.sin(t * Math.PI) * 0.3, (i - 1) * 0.3); d.material.opacity = 0.9 * (1 - t); });
  }
  pose(0);
  return { group: grp, pose, head, bag };
}

// Paper banknotes (instanced quads) for the trail behind him.
export function makeBills(n = 24) {
  const cv = document.createElement("canvas"); cv.width = 128; cv.height = 64; const c = cv.getContext("2d");
  c.fillStyle = "#3f8f5a"; c.fillRect(0, 0, 128, 64); c.strokeStyle = "#cfe8c9"; c.lineWidth = 4; c.strokeRect(6, 6, 116, 52);
  c.fillStyle = "#cfe8c9"; c.beginPath(); c.arc(64, 32, 16, 0, 7); c.fill(); c.fillStyle = "#3f8f5a"; c.font = "900 24px Arial"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("$", 64, 33);
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
  const mesh = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.36, 0.18), new THREE.MeshBasicMaterial({ map: tex, side: THREE.DoubleSide }), n);
  return mesh;
}
