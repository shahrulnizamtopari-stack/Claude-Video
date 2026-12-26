// 3D props for the Globe Merah look: virus, low-poly plane, globe shockwave rings, hex shield dome, 3D bars.
import * as THREE from "./lib/three.module.min.js";
import { ll } from "./globe.js";

// seeded random
export function rng(seed = 7) { let s = seed; return () => ((s = (s * 16807) % 2147483647) / 2147483647); }

// Virus: bumpy grey body, red spike proteins (instanced), small yellow dots. Radius ~1.3 incl. spikes.
export function makeVirus({ spikes = 110, seed = 7 } = {}) {
  const rnd = rng(seed), grp = new THREE.Group();
  const g = new THREE.IcosahedronGeometry(1, 40), p = g.attributes.position, v = new THREE.Vector3();
  const bumps = Array.from({ length: 220 }, () => new THREE.Vector3(rnd() * 2 - 1, rnd() * 2 - 1, rnd() * 2 - 1).normalize());
  for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).normalize(); let h = 0;
    for (const b of bumps) { const d = v.distanceTo(b); if (d < 0.13) h += (0.13 - d) * 0.35; } v.multiplyScalar(1 + h); p.setXYZ(i, v.x, v.y, v.z); }
  g.computeVertexNormals();
  grp.add(new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: 0xaaa29f, roughness: 0.9 })));
  const spM = new THREE.MeshStandardMaterial({ color: 0xb3201a, roughness: 0.5, emissive: 0x2a0402 });
  const stalkG = new THREE.CylinderGeometry(0.022, 0.035, 0.24, 8); stalkG.translate(0, 0.12, 0);
  const crownG = new THREE.SphereGeometry(0.06, 10, 10);
  const stalks = new THREE.InstancedMesh(stalkG, spM, spikes), crowns = new THREE.InstancedMesh(crownG, spM, spikes * 3);
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), one = new THREE.Vector3(1, 1, 1);
  for (let i = 0; i < spikes; i++) {
    const y = 1 - (i + 0.5) * 2 / spikes, rr = Math.sqrt(1 - y * y), th = i * 2.399963;
    const d = new THREE.Vector3(Math.cos(th) * rr, y, Math.sin(th) * rr); q.setFromUnitVectors(up, d);
    m.compose(d.clone().multiplyScalar(0.98), q, one); stalks.setMatrixAt(i, m);
    for (let j = 0; j < 3; j++) { const o = new THREE.Vector3(Math.cos(j * 2.09) * 0.04, 0.27, Math.sin(j * 2.09) * 0.04).applyQuaternion(q);
      m.compose(d.clone().multiplyScalar(0.98).add(o), q, one); crowns.setMatrixAt(i * 3 + j, m); }
  }
  grp.add(stalks, crowns);
  const dotM = new THREE.MeshStandardMaterial({ color: 0xe0a63a, roughness: 0.6 });
  const dots = new THREE.InstancedMesh(new THREE.SphereGeometry(0.035, 8, 8), dotM, 60);
  for (let i = 0; i < 60; i++) { const d = new THREE.Vector3(rnd() * 2 - 1, rnd() * 2 - 1, rnd() * 2 - 1).normalize(); m.compose(d.multiplyScalar(1.02), q.identity(), one); dots.setMatrixAt(i, m); }
  grp.add(dots);
  return grp;
}

// Low-poly airliner, forward = +Z, up = +Y, length ~1.
export function makePlane() {
  const grp = new THREE.Group();
  const white = new THREE.MeshStandardMaterial({ color: 0xf2efee, roughness: 0.45, emissive: 0x6a6462 }), red = new THREE.MeshStandardMaterial({ color: 0xe4221b, roughness: 0.5, emissive: 0x300504 });
  const body = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.05, 0.8, 12), white); body.rotation.x = Math.PI / 2; grp.add(body);
  const nose = new THREE.Mesh(new THREE.SphereGeometry(0.06, 12, 10), white); nose.scale.set(1, 1, 1.8); nose.position.z = 0.4; grp.add(nose);
  const tailc = new THREE.Mesh(new THREE.ConeGeometry(0.05, 0.18, 12), white); tailc.rotation.x = -Math.PI / 2; tailc.position.z = -0.49; grp.add(tailc);
  const wingG = new THREE.BoxGeometry(0.95, 0.018, 0.2); const wing = new THREE.Mesh(wingG, white); wing.position.set(0, -0.02, 0.02); grp.add(wing);
  const hst = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.014, 0.1), white); hst.position.set(0, 0.0, -0.46); grp.add(hst);
  const fin = new THREE.Mesh(new THREE.BoxGeometry(0.014, 0.16, 0.13), red); fin.position.set(0, 0.1, -0.47); grp.add(fin);
  for (const s of [-1, 1]) { const eng = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.12, 10), red); eng.rotation.x = Math.PI / 2; eng.position.set(0.2 * s, -0.06, 0.08); grp.add(eng); }
  return grp;
}

// Shockwave rings on the globe surface. setWave(i, {lat, lon, ang, width, op})
export function makeWaves(scene, n = 6) {
  const list = [];
  for (let i = 0; i < n; i++) {
    const mat = new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
      uniforms: { c: { value: new THREE.Vector3(1, 0, 0) }, ang: { value: 0 }, w: { value: 0.02 }, op: { value: 0 }, col: { value: new THREE.Color(0xe4221b) } },
      vertexShader: "varying vec3 n; void main(){ n=normalize(position); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }",
      fragmentShader: "uniform vec3 c; uniform float ang,w,op; uniform vec3 col; varying vec3 n; void main(){ float a=acos(clamp(dot(normalize(n),c),-1.,1.)); float d=(a-ang)/w; float ring=exp(-d*d)*1.0; float inner=step(a,ang)*0.10*(1.-a/max(ang,1e-4)); gl_FragColor=vec4(col*(ring+inner)*op,1.); }",
    });
    const m = new THREE.Mesh(new THREE.SphereGeometry(1.0022, 160, 160), mat); m.renderOrder = 40; m.visible = false; scene.add(m);
    list.push({ m, u: mat.uniforms });
  }
  return {
    reset() { for (const w of list) w.m.visible = false; },
    set(i, { lat, lon, ang, width = 0.015, op = 1 }) { const w = list[i]; if (!w) return; w.m.visible = op > 0.001; w.u.c.value.copy(ll(lat, lon)); w.u.ang.value = ang; w.u.w.value = width; w.u.op.value = op; },
  };
}

// Hex shield dome over a point on the globe. prog 0..1 = share of cells built.
export function makeShield(scene, lat, lon, radius = 0.17) {
  const mat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
    uniforms: { prog: { value: 0 }, op: { value: 0 }, t: { value: 0 } },
    vertexShader: "varying vec2 vUv; varying vec3 vn; varying vec3 vv; void main(){ vUv=uv; vn=normalize(normalMatrix*normal); vec4 mv=modelViewMatrix*vec4(position,1.); vv=normalize(-mv.xyz); gl_Position=projectionMatrix*mv; }",
    fragmentShader: `uniform float prog, op, t; varying vec2 vUv; varying vec3 vn; varying vec3 vv;
      vec2 hexId(vec2 p){ vec2 r=vec2(1.,1.732); vec2 h=r*.5; vec2 a=mod(p,r)-h; vec2 b=mod(p-h,r)-h; vec2 g = dot(a,a)<dot(b,b)? a : b; return p-g; }
      float hexEdge(vec2 p){ vec2 r=vec2(1.,1.732); vec2 h=r*.5; vec2 a=mod(p,r)-h; vec2 b=mod(p-h,r)-h; vec2 g = dot(a,a)<dot(b,b)? a : b; g=abs(g); return max(dot(g,normalize(vec2(1.,1.732))),g.x); }
      float hash(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
      void main(){ vec2 p=vec2(vUv.x*44., vUv.y*14.); vec2 id=hexId(p); float on=step(hash(id), prog);
        float e=smoothstep(.40,.48,hexEdge(p)); float fres=pow(1.-abs(dot(vn,vv)),2.);
        float fresh=on*smoothstep(prog-.12, prog, hash(id));
        vec3 col=mix(vec3(.89,.13,.11), vec3(1.), .35+fresh*.65);
        float a=on*(0.04+e*0.6+fres*0.25+fresh*0.45) + (1.-on)*e*0.06;
        gl_FragColor=vec4(col*a*op,1.); }`,
  });
  const g = new THREE.SphereGeometry(1, 64, 32, 0, Math.PI * 2, 0, Math.PI / 2);
  const m = new THREE.Mesh(g, mat); m.renderOrder = 50;
  const n = ll(lat, lon); m.position.copy(n); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), n); m.scale.set(radius, radius * 0.62, radius);
  scene.add(m);
  return { m, u: mat.uniforms };
}

// 3D bar standing on the globe (base at the surface, grows along the normal)
export function makeBar(scene, lat, lon, { w = 0.04, color = 0xe4221b } = {}) {
  const g = new THREE.BoxGeometry(1, 1, 1); g.translate(0, 0.5, 0);
  const mat = new THREE.MeshStandardMaterial({ color, roughness: 0.4, emissive: 0x4a0905 });
  const m = new THREE.Mesh(g, mat); const n = ll(lat, lon);
  m.position.copy(n.clone().multiplyScalar(1.001)); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), n); m.scale.set(w, 0.0001, w); m.renderOrder = 60;
  scene.add(m);
  return { m, n, set(h) { m.visible = h > 0.0005; m.scale.y = Math.max(h, 0.0001); }, top() { return n.clone().multiplyScalar(1.001 + m.scale.y); } };
}

// Padlock: red bevelled body, silver shackle, dark keyhole. Centred on the body, height ~2.4 (body 1.4 + shackle).
export function makeLock() {
  const grp = new THREE.Group();
  const s = new THREE.Shape(), w = 0.8, h = 0.66, r = 0.16;
  s.moveTo(-w + r, -h); s.lineTo(w - r, -h); s.quadraticCurveTo(w, -h, w, -h + r); s.lineTo(w, h - r); s.quadraticCurveTo(w, h, w - r, h);
  s.lineTo(-w + r, h); s.quadraticCurveTo(-w, h, -w, h - r); s.lineTo(-w, -h + r); s.quadraticCurveTo(-w, -h, -w + r, -h);
  const bg = new THREE.ExtrudeGeometry(s, { depth: 0.5, bevelEnabled: true, bevelThickness: 0.08, bevelSize: 0.08, bevelSegments: 4, curveSegments: 10 });
  bg.translate(0, 0, -0.25);
  const red = new THREE.MeshStandardMaterial({ color: 0xe4221b, roughness: 0.32, metalness: 0.25, emissive: 0x3a0503 });
  grp.add(new THREE.Mesh(bg, red));
  const silver = new THREE.MeshStandardMaterial({ color: 0xe8e2e0, roughness: 0.25, metalness: 0.55, emissive: 0x242020 });
  const arc = new THREE.Mesh(new THREE.TorusGeometry(0.5, 0.11, 18, 48, Math.PI), silver); arc.position.y = 1.02; grp.add(arc);
  for (const x of [-0.5, 0.5]) { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.5, 18), silver); c.position.set(x, 0.78, 0); grp.add(c); }
  const dark = new THREE.MeshStandardMaterial({ color: 0x140403, roughness: 0.8 });
  const kh = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.13, 0.1, 24), dark); kh.rotation.x = Math.PI / 2; kh.position.set(0, 0.04, 0.33); grp.add(kh);
  const ks = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.3, 0.1), dark); ks.position.set(0, -0.14, 0.33); grp.add(ks);
  return grp;
}

// ---------- siber-dunia props (all centred near the origin, height about 2-2.6 units) ----------
const std = (color, roughness = 0.45, metalness = 0.1, emissive = 0x000000) => new THREE.MeshStandardMaterial({ color, roughness, metalness, emissive });
function rbox(w, h, d, r = 0.08, mat) {
  const s = new THREE.Shape(), x = w / 2 - 0.02, y = h / 2 - 0.02;
  s.moveTo(-x + r, -y); s.lineTo(x - r, -y); s.quadraticCurveTo(x, -y, x, -y + r); s.lineTo(x, y - r); s.quadraticCurveTo(x, y, x - r, y);
  s.lineTo(-x + r, y); s.quadraticCurveTo(-x, y, -x, y - r); s.lineTo(-x, -y + r); s.quadraticCurveTo(-x, -y, -x + r, -y);
  const g = new THREE.ExtrudeGeometry(s, { depth: d - 0.04, bevelEnabled: true, bevelThickness: 0.02, bevelSize: 0.02, bevelSegments: 3, curveSegments: 8 }); g.translate(0, 0, -(d - 0.04) / 2);
  return new THREE.Mesh(g, mat);
}
const at = (m, x, y, z) => { m.position.set(x, y, z); return m; };
// screen drawn on a canvas; redraws only when the key changes
function screen(w, h, px, draw) {
  const c = document.createElement("canvas"); c.width = Math.round(w * px); c.height = Math.round(h * px); const x = c.getContext("2d");
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: tex })); let key = null;
  return { m, set(k) { if (k === key) return; key = k; x.clearRect(0, 0, c.width, c.height); draw(x, c.width, c.height, k); tex.needsUpdate = true; } };
}
const mid = (x, s, cx, y, font, col) => { x.font = font; x.fillStyle = col; x.textAlign = "center"; x.fillText(s, cx, y); };

// Phone: lock screen "clock", bank app "load:<n>", then "fail"
export function makePhone() {
  const g = new THREE.Group();
  g.add(rbox(1.3, 2.6, 0.16, 0.2, std(0x2a2424, 0.3, 0.6)));
  const s = screen(1.16, 2.44, 460, (x, w, h, k) => {
    x.save(); x.beginPath(); x.roundRect(0, 0, w, h, 74); x.clip();
    if (k === "clock") {
      const gr = x.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#5a1512"); gr.addColorStop(1, "#140807"); x.fillStyle = gr; x.fillRect(0, 0, w, h);
      mid(x, "ESOK PAGI", w / 2, h * 0.2, "700 30px Mono", "#e9c9c5"); mid(x, "7:00", w / 2, h * 0.36, "900 190px Inter", "#fff");
      x.fillStyle = "rgba(255,255,255,.14)"; x.beginPath(); x.roundRect(40, h * 0.62, w - 80, 120, 28); x.fill(); mid(x, "Penggera", w / 2, h * 0.62 + 74, "800 40px Inter", "#fff");
    } else {
      const bad = k === "fail"; x.fillStyle = bad ? "#1a0706" : "#f4f1ee"; x.fillRect(0, 0, w, h);
      x.fillStyle = bad ? "#E4221B" : "#1b1414"; x.fillRect(0, 0, w, 170); mid(x, "BANK ANDA", w / 2, 118, "900 44px Inter", "#fff");
      if (!bad) { const n = +k.split(":")[1]; for (let i = 0; i < 12; i++) { const a = i / 12 * 6.283; x.fillStyle = `rgba(228,34,27,${0.12 + 0.88 * (((i - n) % 12 + 12) % 12) / 11})`; x.beginPath(); x.arc(w / 2 + 80 * Math.cos(a), h * 0.46 + 80 * Math.sin(a), 14, 0, 7); x.fill(); }
        mid(x, "Menyambung…", w / 2, h * 0.64, "700 38px Inter", "#5a504e"); }
      else { x.strokeStyle = "#E4221B"; x.lineWidth = 30; x.lineCap = "round"; x.beginPath(); x.moveTo(w / 2 - 75, h * 0.4 - 75); x.lineTo(w / 2 + 75, h * 0.4 + 75); x.moveTo(w / 2 + 75, h * 0.4 - 75); x.lineTo(w / 2 - 75, h * 0.4 + 75); x.stroke();
        mid(x, "Tak dapat", w / 2, h * 0.6, "900 66px Inter", "#fff"); mid(x, "dibuka", w / 2, h * 0.66, "900 66px Inter", "#fff"); mid(x, "RALAT SAMBUNGAN", w / 2, h * 0.73, "700 28px Mono", "#c99"); }
    }
    x.restore();
  });
  s.m.material.transparent = true; g.add(at(s.m, 0, 0, 0.09)); g.userData.set = s.set; return g;
}

// ATM: cabinet, hooded screen, keypad, card slot, cash slot
export function makeATM() {
  const g = new THREE.Group(), body = std(0x3b3232, 0.5, 0.3), dark = std(0x151010, 0.6), red = std(0xe4221b, 0.4, 0.1, 0x3a0503), met = std(0xcfc8c5, 0.3, 0.6);
  g.add(at(rbox(1.5, 2.6, 0.7, 0.06, body), 0, 0, 0)); g.add(at(rbox(1.5, 0.36, 0.78, 0.05, red), 0, 1.14, 0.02));
  const sg = screen(0.7, 0.24, 500, (x, w, h) => mid(x, "ATM", w / 2, h * 0.8, "900 100px Inter", "#fff")); sg.set(1); sg.m.material.transparent = true; g.add(at(sg.m, 0, 1.14, 0.425));
  g.add(at(rbox(1.2, 0.9, 0.12, 0.05, dark), 0, 0.42, 0.34));
  const s = screen(1.06, 0.76, 620, (x, w, h, k) => { const bad = k === "bad"; x.fillStyle = bad ? "#E4221B" : "#efe9e6"; x.fillRect(0, 0, w, h);
    if (bad) { mid(x, "TIDAK", w / 2, h * 0.45, "900 130px Inter", "#fff"); mid(x, "BERFUNGSI", w / 2, h * 0.74, "900 104px Inter", "#fff"); } else { mid(x, "Selamat datang", w / 2, h * 0.42, "800 66px Inter", "#1b1414"); mid(x, "MASUKKAN KAD", w / 2, h * 0.66, "700 42px Mono", "#8A8380"); } });
  g.add(at(s.m, 0, 0.42, 0.42));
  const pad = at(rbox(1.2, 0.12, 0.5, 0.04, dark), 0, -0.2, 0.5); g.add(pad);
  const kg = new THREE.BoxGeometry(0.11, 0.05, 0.09); for (let r = 0; r < 4; r++) for (let c = 0; c < 3; c++) g.add(at(new THREE.Mesh(kg, met), -0.36 + c * 0.14, -0.12, 0.36 + r * 0.115));
  g.add(at(rbox(0.36, 0.1, 0.1, 0.03, met), 0.32, -0.08, 0.42)); g.add(at(rbox(0.9, 0.2, 0.1, 0.04, dark), 0, -0.62, 0.36)); g.add(at(rbox(0.78, 0.05, 0.12, 0.02, met), 0, -0.62, 0.38));
  g.userData.set = s.set; return g;
}

// Hospital: main block + wings, window grid (instanced colours), red H sign
export function makeHospital() {
  const g = new THREE.Group(), wall = std(0xb9b0ad, 0.75), roof = std(0x4a4040, 0.7), wins = [];
  g.add(at(new THREE.Mesh(new THREE.BoxGeometry(1.3, 2.2, 0.8), wall), 0, 0.1, 0)); g.add(at(new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.08, 0.9), roof), 0, 1.24, 0));
  for (const s of [-1, 1]) { g.add(at(new THREE.Mesh(new THREE.BoxGeometry(1.0, 1.3, 0.7), wall), 1.15 * s, -0.35, -0.02)); g.add(at(new THREE.Mesh(new THREE.BoxGeometry(1.06, 0.07, 0.78), roof), 1.17 * s, 0.33, -0.02)); }
  for (let r = 0; r < 5; r++) for (let c = 0; c < 4; c++) if (!(r === 4 && (c === 1 || c === 2))) wins.push([-0.45 + c * 0.3, 0.42 - r * 0.32, 0.405]);
  for (const s of [-1, 1]) for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) wins.push([s * (0.86 + c * 0.29), 0.08 - r * 0.36, 0.335]);
  const im = new THREE.InstancedMesh(new THREE.BoxGeometry(0.17, 0.2, 0.02), new THREE.MeshBasicMaterial({ color: 0xffffff }), wins.length), m4 = new THREE.Matrix4(), col = new THREE.Color();
  wins.forEach((w, i) => { m4.makeTranslation(...w); im.setMatrixAt(i, m4); im.setColorAt(i, col.set(0xffe9c9)); }); g.add(im);
  const red = new THREE.MeshBasicMaterial({ color: 0xe4221b }); const sign = new THREE.Group(); sign.add(new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.62, 0.06), std(0xffffff, 0.5, 0, 0x555050)));
  sign.add(at(new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.1, 0.05), red), 0, 0, 0.04)); for (const q of [-0.15, 0.15]) sign.add(at(new THREE.Mesh(new THREE.BoxGeometry(0.11, 0.44, 0.05), red), q, 0, 0.041)); g.add(at(sign, 0, 0.87, 0.43));
  g.add(at(new THREE.Mesh(new THREE.BoxGeometry(0.56, 0.36, 0.05), std(0x2a2020, 0.3, 0.2, 0x140605)), 0, -0.82, 0.4)); g.add(at(new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.06, 0.4), new THREE.MeshStandardMaterial({ color: 0xe4221b })), 0, -0.6, 0.56));
  g.add(at(new THREE.Mesh(new THREE.BoxGeometry(3.7, 0.08, 1.6), std(0x241c1b, 0.9)), 0, -1.04, 0.2));
  const ord = wins.map((_, i) => (i * 17) % wins.length);
  g.userData.lit = (k) => { const n = k * wins.length; ord.forEach((o, i) => { const d = Math.min(1, Math.max(0, n - i)); im.setColorAt(o, col.set(d <= 0 ? 0x241614 : d < 1 ? 0xE4221B : 0xffe9c9)); }); im.instanceColor.needsUpdate = true; };
  return g;
}

// Bullet, pointing +X, length 2.4
export function makeBullet() {
  const g = new THREE.Group(), pts = [[0, 1.2], [0.05, 1.17], [0.14, 1.05], [0.25, 0.8], [0.32, 0.5], [0.345, 0.2], [0.35, 0]].map(([x, y]) => new THREE.Vector2(x, y));
  const tip = new THREE.Mesh(new THREE.LatheGeometry(pts, 48), std(0xc9927a, 0.22, 0.75, 0x1c0a06));
  const cas = new THREE.Mesh(new THREE.CylinderGeometry(0.37, 0.4, 1.05, 48), std(0xd8d0cc, 0.22, 0.75, 0x1a1615)); cas.position.y = -0.52;
  const gro = new THREE.Mesh(new THREE.CylinderGeometry(0.33, 0.33, 0.08, 48), std(0x5a4a46, 0.5, 0.5)); gro.position.y = -1.08; const rim = new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.4, 0.08, 48), std(0xd8d0cc, 0.25, 0.7)); rim.position.y = -1.16;
  const inn = new THREE.Group(); inn.add(tip, cas, gro, rim); inn.rotation.z = -Math.PI / 2; g.add(inn); return g;
}

// Euro coin, facing +Z, radius 1
let coinTex = null;
export function makeCoin() {
  if (!coinTex) { const c = document.createElement("canvas"); c.width = c.height = 256; const x = c.getContext("2d"); x.fillStyle = "#e4221b"; x.fillRect(0, 0, 256, 256); x.strokeStyle = "#ffd9d4"; x.lineWidth = 10; x.beginPath(); x.arc(128, 128, 106, 0, 7); x.stroke(); mid(x, "€", 128, 188, "900 170px Inter", "#fff"); coinTex = new THREE.CanvasTexture(c); coinTex.colorSpace = THREE.SRGBColorSpace; }
  const e = std(0xf0e6e3, 0.3, 0.5), f = new THREE.MeshStandardMaterial({ map: coinTex, roughness: 0.4, emissive: 0x2a0503 });
  const m = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 0.18, 48), [e, f, f]); m.geometry.rotateY(Math.PI / 2); m.rotation.x = Math.PI / 2; const g = new THREE.Group(); g.add(m); return g;
}

// High-speed train, forward = +Z, length ~3.4 (locomotive + 2 coaches)
export function makeTrain() {
  const g = new THREE.Group(), w = std(0xf2efee, 0.35, 0.1, 0x5a5452), r = std(0xe4221b, 0.4, 0.1, 0x400604), d = std(0x120c0b, 0.3);
  for (let i = 0; i < 3; i++) { const z = 0.9 - i * 1.12; g.add(at(rbox(0.42, 0.42, 1.06, 0.12, w), 0, 0, z)); for (const s of [-1, 1]) { g.add(at(new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.11, 0.94), d), 0.212 * s, 0.07, z)); g.add(at(new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.05, 1.0), r), 0.213 * s, -0.08, z)); } g.add(at(new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.012, 0.98), r), 0, 0.212, z)); }
  const n = new THREE.Mesh(new THREE.SphereGeometry(0.21, 24, 16), w); n.scale.set(1, 1, 2.6); n.position.z = 1.42; g.add(n); const gl = new THREE.Mesh(new THREE.SphereGeometry(0.15, 20, 14), d); gl.scale.set(1.05, 0.7, 1.7); gl.position.set(0, 0.1, 1.5); g.add(gl);
  return g;
}

// Hospital bed with a sleeping patient (mother in a soft headscarf), drip stand, monitor and a surgical lamp above
export function makeWard() {
  const g = new THREE.Group(), white = std(0xe9e2df, 0.8), frame = std(0xa49b98, 0.35, 0.6), blanket = std(0x9a2a24, 0.9), skin = std(0xc58e70, 0.75), scarf = std(0xe8cfc8, 0.9), dark = std(0x1c1514, 0.5);
  g.add(at(rbox(3.0, 0.16, 1.1, 0.05, frame), 0, -0.5, 0)); g.add(at(rbox(2.9, 0.22, 1.02, 0.08, white), 0, -0.32, 0));
  for (const x of [-1.3, 1.3]) for (const z of [-0.45, 0.45]) { g.add(at(new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.6, 10), frame), x, -0.85, z)); const wh = new THREE.Mesh(new THREE.TorusGeometry(0.07, 0.03, 8, 18), dark); g.add(at(wh, x, -1.17, z)); }
  g.add(at(rbox(0.08, 0.95, 1.08, 0.03, frame), -1.52, -0.15, 0)); g.add(at(rbox(0.08, 0.6, 1.08, 0.03, frame), 1.52, -0.3, 0));
  const pil = new THREE.Mesh(new THREE.SphereGeometry(0.4, 28, 18), white); pil.scale.set(0.85, 0.3, 1.05); g.add(at(pil, -1.12, -0.14, 0));
  // figure on her back: head left, body under the blanket
  const sc = new THREE.Mesh(new THREE.SphereGeometry(0.255, 32, 24), scarf); sc.scale.set(1.06, 1, 0.98); g.add(at(sc, -1.05, 0.12, 0));
  const fc = new THREE.Mesh(new THREE.SphereGeometry(0.2, 32, 24), skin); fc.scale.set(0.98, 0.95, 0.86); g.add(at(fc, -1.02, 0.2, 0.035));
  const nose = new THREE.Mesh(new THREE.SphereGeometry(0.032, 12, 10), skin); g.add(at(nose, -1.0, 0.395, 0.045));
  for (const z of [-0.045, 0.125]) { const e = new THREE.Mesh(new THREE.TorusGeometry(0.036, 0.008, 6, 14, Math.PI), dark); e.rotation.set(-Math.PI / 2, 0, Math.PI / 2 * -1); g.add(at(e, -1.05, 0.352, z)); }
  const nk = new THREE.Mesh(new THREE.SphereGeometry(0.3, 24, 18), scarf); nk.scale.set(0.9, 0.55, 1.05); g.add(at(nk, -0.78, 0.0, 0));
  const body = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 32), blanket); body.scale.set(0.82, 0.32, 0.47); g.add(at(body, -0.05, -0.12, 0)); const legs = new THREE.Mesh(new THREE.SphereGeometry(1, 40, 28), blanket); legs.scale.set(0.95, 0.23, 0.42); g.add(at(legs, 0.55, -0.16, 0)); const feet = new THREE.Mesh(new THREE.SphereGeometry(0.2, 24, 18), blanket); feet.scale.set(0.8, 1.15, 1.6); g.add(at(feet, 1.25, -0.08, 0));
  g.add(at(rbox(2.2, 0.1, 1.08, 0.05, blanket), 0.3, -0.22, 0)); g.add(at(rbox(0.26, 0.05, 0.96, 0.02, white), -0.72, -0.155, 0));
  // arm resting on the blanket
  const arm = new THREE.Mesh(new THREE.CapsuleGeometry(0.065, 0.62, 8, 16), white); arm.rotation.z = Math.PI / 2 - 0.05; g.add(at(arm, -0.38, 0.1, 0.4)); const hand = new THREE.Mesh(new THREE.SphereGeometry(0.075, 18, 14), skin); hand.scale.set(1.35, 0.6, 0.9); g.add(at(hand, 0.03, 0.12, 0.4));
  // drip
  g.add(at(new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 2.5, 10), frame), -1.75, 0.05, -0.5)); g.add(at(new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.4, 8).rotateZ(Math.PI / 2), frame), -1.62, 1.28, -0.5)); g.add(at(rbox(0.2, 0.34, 0.07, 0.04, new THREE.MeshStandardMaterial({ color: 0xffffff, transparent: true, opacity: 0.75, emissive: 0x554848 })), -1.45, 1.07, -0.5));
  // monitor
  g.add(at(new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 1.7, 10), frame), 1.75, -0.35, -0.5)); g.add(at(rbox(0.98, 0.7, 0.12, 0.05, dark), 1.55, 0.82, -0.45));
  const s = screen(0.88, 0.6, 560, (x, w, h, k) => { const [st, ph] = k.split(":"); x.fillStyle = st === "bad" ? "#E4221B" : "#0c0908"; x.fillRect(0, 0, w, h);
    if (st === "bad") { mid(x, "SISTEM", w / 2, h * 0.46, "900 100px Inter", "#fff"); mid(x, "LUMPUH", w / 2, h * 0.78, "900 100px Inter", "#fff"); return; }
    x.strokeStyle = "#ff6b60"; x.lineWidth = 7; x.lineJoin = "round"; x.beginPath(); for (let i = 0; i <= w; i += 3) { const u = ((i / w * 2.2 + +ph / 60) % 1 + 1) % 1; const y = u > 0.4 && u < 0.46 ? -20 : u >= 0.46 && u < 0.5 ? 110 * (1 - Math.abs(u - 0.48) / 0.02) : u >= 0.5 && u < 0.54 ? -40 : 0; const Y = h * 0.55 - y; i ? x.lineTo(i, Y) : x.moveTo(i, Y); } x.stroke(); mid(x, "72", w * 0.86, h * 0.26, "900 70px Inter", "#fff"); });
  g.add(at(s.m, 1.55, 0.82, -0.38));
  // lamp
  const lamp = new THREE.Group(); lamp.add(at(new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.3, 12), frame), 0, 0.22, 0)); const dish = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.62, 0.2, 40), std(0xd8d0cd, 0.35, 0.4)); lamp.add(dish);
  const bulbM = new THREE.MeshBasicMaterial({ color: 0xfff1df }); for (let i = 0; i < 7; i++) { const a = i / 6 * 6.283, r = i === 6 ? 0 : 0.36; const b = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 0.03, 20), bulbM); lamp.add(at(b, r * Math.cos(a), -0.11, r * Math.sin(a))); } lamp.rotation.x = 0.28; g.add(at(lamp, -0.1, 1.72, 0));
  const coneM = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { op: { value: 1 } }, vertexShader: "varying float y; void main(){ y=uv.y; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }", fragmentShader: "uniform float op; varying float y; void main(){ gl_FragColor=vec4(vec3(1.,.88,.78)*pow(y,1.6)*.16*op,1.); }" });
  const cone = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 1.5, 2.1, 48, 1, true), coneM); g.add(at(cone, -0.1, 0.78, 0));
  const pl = new THREE.PointLight(0xffe6d0, 1, 0, 0); g.add(at(pl, -0.1, 1.6, 0.5));
  g.userData.set = (k, lit) => { s.set(k); coneM.uniforms.op.value = lit; bulbM.color.setRGB(0.12 + 0.88 * lit, 0.08 + 0.87 * lit, 0.07 + 0.8 * lit); pl.intensity = 1.5 * lit; };
  return g;
}
