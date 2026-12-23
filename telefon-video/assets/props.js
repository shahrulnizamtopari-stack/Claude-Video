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
      fragmentShader: "uniform vec3 c; uniform float ang,w,op; uniform vec3 col; varying vec3 n; void main(){ float a=acos(clamp(dot(n,c),-1.,1.)); float d=(a-ang)/w; float ring=exp(-d*d)*1.0; float inner=step(a,ang)*0.10*(1.-a/max(ang,1e-4)); gl_FragColor=vec4(col*(ring+inner)*op,1.); }",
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

// ---- siapa-kekal-video: minister's chair + envelope ----
const rbox = (w, h, d, r) => { const s = new THREE.Shape(), x = w / 2 - r, y = h / 2 - r, R = r * .999;
  s.moveTo(-x, -y - R); s.lineTo(x, -y - R); s.absarc(x, -y, R, -Math.PI / 2, 0); s.lineTo(x + R, y); s.absarc(x, y, R, 0, Math.PI / 2); s.lineTo(-x, y + R); s.absarc(-x, y, R, Math.PI / 2, Math.PI); s.lineTo(-x - R, -y); s.absarc(-x, -y, R, Math.PI, Math.PI * 1.5);
  const b = Math.min(d * .35, .09), g = new THREE.ExtrudeGeometry(s, { depth: d - 2 * b, bevelEnabled: true, bevelSize: b * .6, bevelThickness: b, bevelSegments: 5, curveSegments: 10 }); g.translate(0, 0, -(d - 2 * b) / 2); return g; };
// Executive chair, floor at y=0, ~3 tall, facing +Z. Materials are per chair (chair.leather) so each can light up or go dark.
export function makeChair({ color = 0xa51a15, wood = 0x2a1512 } = {}) {
  const grp = new THREE.Group();
  const leather = new THREE.MeshStandardMaterial({ color, roughness: .42, metalness: .05 }), dark = new THREE.MeshStandardMaterial({ color: wood, roughness: .4 });
  const metal = new THREE.MeshStandardMaterial({ color: 0xcaa25a, roughness: .3, metalness: .75 }), gold = metal;
  const add = (g, m, x, y, z, rx = 0, ry = 0, rz = 0) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.rotation.set(rx, ry, rz); grp.add(o); return o; };
  add(rbox(1.36, 1.2, .3, .16), leather, 0, 1.12, .05, Math.PI / 2);                       // seat
  const back = new THREE.Group(); back.position.set(0, 1.2, -.52); back.rotation.x = -.12; grp.add(back);
  const bk = (g, m, x, y, z) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); back.add(o); };
  bk(rbox(1.44, 1.86, .2, .24), dark, 0, .92, -.1);
  for (let i = 0; i < 3; i++) bk(rbox(1.24, .5, .24, .14), leather, 0, .36 + i * .54, .06);  // three padded rolls
  const bt = new THREE.SphereGeometry(.035, 12, 10); for (let i = 0; i < 2; i++) for (const x of [-.34, 0, .34]) bk(bt, gold, x, .63 + i * .54, .15);
  for (const s of [-1, 1]) { add(rbox(.2, .95, .16, .08), leather, s * .78, 1.72, .08, Math.PI / 2); add(rbox(.1, .5, .1, .04), dark, s * .78, 1.4, .38); add(rbox(.1, .5, .1, .04), dark, s * .78, 1.4, -.25); }
  add(new THREE.CylinderGeometry(.09, .09, .62, 20), metal, 0, .66, 0);
  for (let i = 0; i < 5; i++) { const a = i * Math.PI * .4 + .3, l = new THREE.Group(); l.rotation.y = a; const m = new THREE.Mesh(rbox(.72, .09, .13, .04), dark); m.position.set(.38, .27, 0); m.rotation.z = -.14; l.add(m); const w = new THREE.Mesh(new THREE.SphereGeometry(.085, 16, 12), dark); w.position.set(.72, .1, 0); l.add(w); grp.add(l); }
  grp.leather = leather; grp.mats = [leather, dark, metal]; return grp;
}
// Envelope, 2 wide x 1.3 tall, facing +Z. env.flap.rotation.x = 0 closed .. -2.6 open.
export function makeEnvelope() {
  const grp = new THREE.Group(), paper = new THREE.MeshStandardMaterial({ color: 0xe9e2dc, roughness: .85 }), fl = new THREE.MeshStandardMaterial({ color: 0xf7f2ed, roughness: .8, side: THREE.DoubleSide }), red = new THREE.MeshStandardMaterial({ color: 0xc41d17, roughness: .35 });
  grp.add(new THREE.Mesh(rbox(2, 1.3, .1, .05), paper));
  const line = (x1, y1, x2, y2) => { const L = Math.hypot(x2 - x1, y2 - y1), m = new THREE.Mesh(new THREE.BoxGeometry(L, .014, .01), new THREE.MeshStandardMaterial({ color: 0xb5aaa2 })); m.position.set((x1 + x2) / 2, (y1 + y2) / 2, .056); m.rotation.z = Math.atan2(y2 - y1, x2 - x1); grp.add(m); };
  line(-1, -.63, -.1, .02); line(1, -.63, .1, .02);
  const s = new THREE.Shape(); s.moveTo(-1.02, 0); s.lineTo(1.02, 0); s.lineTo(.08, -.78); s.quadraticCurveTo(0, -.84, -.08, -.78); s.closePath();
  const flap = new THREE.Group(); flap.position.set(0, .66, .062); flap.add(new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth: .02, bevelEnabled: false }), fl)); grp.add(flap);
  const seal = new THREE.Mesh(new THREE.CylinderGeometry(.17, .19, .06, 28), red); seal.rotation.x = Math.PI / 2; seal.position.set(0, -.74, .05); flap.add(seal);
  grp.flap = flap; return grp;
}
// Transparent canvas with its own perspective camera and red-rim studio lights: stays sharp over the blurred map.
export function makeStage(canvas, W, H, scale = 1) {
  const r = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true }); r.setPixelRatio(scale); r.setSize(W, H, false); r.setClearColor(0, 0);
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(28, W / H, .1, 200);
  scene.add(new THREE.HemisphereLight(0xffe9e0, 0x1a0806, 1.1)); const key = new THREE.DirectionalLight(0xfff1e6, 2.6); key.position.set(-4, 7, 7); scene.add(key);
  const rim = new THREE.DirectionalLight(0xff3a2c, 5); rim.position.set(5, 4, -6); scene.add(rim); const fill = new THREE.DirectionalLight(0xff8a70, .7); fill.position.set(6, 1, 5); scene.add(fill);
  return { r, scene, cam, render: () => r.render(scene, cam) };
}

// ---- carnarvon-video: quiet crime-story props (no people, no violence) ----
const M = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: .6, ...o });
const mesh = (p, g, m, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.rotation.set(rx, ry, rz); p.add(o); return o; };
const bx = (w, h, d) => new THREE.BoxGeometry(w, h, d), cyl = (a, b, h, n = 28) => new THREE.CylinderGeometry(a, b, h, n);
// Plain wooden armchair with cushions, floor y=0, ~2.6 tall
export function makeHomeChair() { const g = new THREE.Group(), w = M(0x5a3622, { roughness: .5 }), c = M(0x8d2a22, { roughness: .85 });
  for (const s of [-1, 1]) { mesh(g, rbox(.16, 1.45, .16, .04), w, s * .92, .72, .75); mesh(g, rbox(.16, 2.5, .16, .04), w, s * .92, 1.22, -.72, -.1); mesh(g, rbox(.24, 1.75, .12, .05), w, s * .92, 1.5, .05, Math.PI / 2); mesh(g, rbox(.12, 1.5, .1, .03), w, s * .92, .5, 0, Math.PI / 2); }
  mesh(g, rbox(1.9, .14, .14, .04), w, 0, .7, .75); mesh(g, rbox(1.9, .14, .14, .04), w, 0, 2.35, -.84);
  mesh(g, rbox(1.68, 1.45, .3, .12), c, 0, .92, .02, Math.PI / 2); mesh(g, rbox(1.62, 1.3, .24, .12), c, 0, 1.72, -.62, -.1); return g; }
export function makeRod(L = 4.4, r = .085) { const g = new THREE.Group(), m = M(0x9a9490, { metalness: .55, roughness: .38 }); mesh(g, cyl(r, r, L), m); for (const s of [-1, 1]) mesh(g, cyl(r * .78, r * .78, .01), M(0x1a1413), 0, s * (L / 2 + .003)); for (let i = -3; i <= 3; i++) mesh(g, new THREE.TorusGeometry(r, .008, 8, 24), M(0x5a4a42), 0, i * L / 8, 0, Math.PI / 2); g.mat = m; return g; }
// Cell bars: two leaves that slide apart. gate.open(k)
export function makeGate() { const g = new THREE.Group(), m = M(0x4a4443, { metalness: .6, roughness: .4 }), L = [-1, 1].map((s) => { const p = new THREE.Group(); g.add(p); for (let i = 0; i < 4; i++) mesh(p, cyl(.09, .09, 11, 18), m, s * (.42 + i * .84), 0, 0); for (const y of [-2.6, 0, 2.6]) mesh(p, rbox(3.4, .2, .16, .03), m, s * 1.7, y, .02); return p; });
  g.lock = mesh(L[1], rbox(.42, .56, .3, .06), m, 0, 0, .1); g.open = (k) => { L[0].position.x = -3.3 * k; L[1].position.x = 3.3 * k; }; return g; }
// Handcuffs. cuffs.close(k) 0 open, 1 shut
export function makeCuffs() { const g = new THREE.Group(), m = M(0xb9b4b1, { metalness: .6, roughness: .28 }), arms = [];
  for (const s of [-1, 1]) { const c = new THREE.Group(); c.position.x = s * 1.12; c.rotation.z = s * -.18; g.add(c); mesh(c, new THREE.TorusGeometry(.72, .085, 16, 60, Math.PI), m, 0, 0, 0, 0, 0, s > 0 ? -Math.PI / 2 - Math.PI : -Math.PI / 2); const h = new THREE.Group(); h.position.y = .72; c.add(h); mesh(h, new THREE.TorusGeometry(.72, .06, 14, 60, Math.PI), m, 0, -.72, 0, 0, 0, s > 0 ? -Math.PI / 2 : Math.PI / 2); arms.push([h, s]); mesh(c, rbox(.42, .5, .24, .08), m, -s * .66, -.05, 0); mesh(c, cyl(.09, .09, .2), m, 0, .72, 0, Math.PI / 2); }
  for (let i = -1; i <= 1; i++) mesh(g, new THREE.TorusGeometry(.12, .035, 10, 24), m, i * .15, -.05, 0, i ? 0 : Math.PI / 2, i ? 0 : .3); g.close = (k) => arms.forEach(([h, s]) => (h.rotation.z = s * 1.15 * (1 - k))); return g; }
// Judge's gavel. gavel.swing(k) 0 raised, 1 on the block
export function makeGavel() { const g = new THREE.Group(), w = M(0x6b2f1c, { roughness: .32 }), b = M(0xcaa25a, { metalness: .7, roughness: .3 }), a = new THREE.Group(); a.position.set(2.7, .95, 0); g.add(a);
  mesh(g, cyl(1.15, 1.25, .26, 48), w, -.35, -.13, 0); mesh(g, cyl(.95, .95, .06, 48), M(0x8a4128, { roughness: .3 }), -.35, .02, 0);
  mesh(a, cyl(.1, .14, 3), w, -1.5, 0, 0, 0, 0, Math.PI / 2); const h = new THREE.Group(); h.position.set(-3.05, 0, 0); a.add(h); mesh(h, cyl(.52, .52, 1.35, 40), w); for (const y of [-.72, .72]) mesh(h, cyl(.6, .6, .22, 40), w, 0, y); for (const y of [-.42, .42]) mesh(h, cyl(.545, .545, .1, 40), b, 0, y);
  g.swing = (k) => (a.rotation.z = -.78 * (1 - k)); return g; }
// Balance scales. scales.tilt(a)
export function makeScales() { const g = new THREE.Group(), m = M(0xc99a4e, { metalness: .65, roughness: .3 }), d = M(0x3a211a, { roughness: .4 }); mesh(g, cyl(1.05, 1.2, .24, 48), d, 0, .12); mesh(g, cyl(.5, .8, .22, 40), m, 0, .34); mesh(g, cyl(.07, .1, 3.9), m, 0, 2.3); mesh(g, new THREE.SphereGeometry(.17, 24, 18), m, 0, 4.35);
  const b = new THREE.Group(); b.position.y = 4.05; g.add(b); mesh(b, cyl(.06, .06, 3.6), m, 0, 0, 0, 0, 0, Math.PI / 2); const P = [-1, 1].map((s) => { const p = new THREE.Group(); p.position.x = s * 1.78; b.add(p); for (let i = 0; i < 3; i++) { const a = i * 2.094 + .5, x = Math.cos(a) * .72, z = Math.sin(a) * .72, v = new THREE.Vector3(x, -1.75, z), l = mesh(p, cyl(.014, .014, v.length(), 6), m, x / 2, -.875, z / 2); l.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), v.normalize()); } const pan = mesh(p, new THREE.SphereGeometry(.8, 40, 12, 0, Math.PI * 2, Math.PI * .68, Math.PI * .32), m, 0, -1.28); pan.scale.y = .72; pan.material = pan.material.clone(); pan.material.side = THREE.DoubleSide; pan.position.y = -1.42; return p; });
  g.tilt = (a) => { b.rotation.z = a; P.forEach((p) => (p.rotation.z = -a)); }; return g; }
// Row house with the roof off: front room, middle room, store at the back. Street at +Z. Nobody inside.
export function makeHouse() { const g = new THREE.Group(), wall = M(0x4a3b37, { roughness: .9 }), top = M(0x8b766e, { roughness: .8 }), fl = M(0x2b201d, { roughness: .95 }), wood = M(0x5a3622), dk = M(0x1d1615, { roughness: 1 }), H = 1.9;
  mesh(g, bx(6.2, .2, 10.2), fl, 0, -.1, 0); const W = (w, d, x, z) => { mesh(g, bx(w, H, d), wall, x, H / 2, z); mesh(g, bx(w + .02, .05, d + .02), top, x, H + .02, z); };
  W(.16, 10.2, -3.05, 0); W(.16, 10.2, 3.05, 0); W(6.2, .16, 0, -5.05); W(3.3, .16, -1.4, 5.05); W(1.5, .16, 2.3, 5.05); W(3.8, .16, -1.1, 1.2); W(1, .16, 2.5, 1.2); W(2.2, .16, -1.9, -2.2); W(2.6, .16, 1.7, -2.2);
  const door = new THREE.Group(); door.position.set(.27, 0, 5.05); g.add(door); mesh(door, bx(1.24, 1.8, .09), M(0x8a4a2c), .62, .9, 0); g.door = door;
  for (let i = 0; i < 9; i++) mesh(g, bx(6, .012, .025), dk, 0, .01, -4.4 + i * 1.1);
  g.chair = makeHomeChair(); g.chair.scale.setScalar(.55); g.chair.position.set(-1.7, 0, 3.1); g.chair.rotation.y = .7; g.add(g.chair);
  mesh(g, bx(1.1, .45, .7), wood, -.5, .22, 3.6); mesh(g, bx(.5, 1, 1.8), wood, -2.6, .5, -.6); mesh(g, bx(1.6, .7, .9), wood, 1.4, .35, -.6); for (const z of [-3, -4.2]) { mesh(g, bx(.5, 1.5, .9), wood, 2.6, .75, z); } mesh(g, bx(1.1, .6, .7), M(0x6b5a50), -2.2, .3, -4.4); mesh(g, bx(.7, .4, .6), M(0x7a6a5e), -2.3, .8, -4.4);
  for (const s of [-1, 1]) { const n = new THREE.Group(); n.position.x = s * 6.35; g.add(n); mesh(n, bx(6.2, 2.6, 10.2), M(0x241b19, { roughness: 1 }), 0, 1.3, 0); mesh(n, bx(6.3, .12, 10.3), M(0x3a2c28, { roughness: 1 }), 0, 2.66, 0); for (const x of [-1.6, 1.4]) mesh(n, bx(1.1, .9, .06), new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xffb26b, emissiveIntensity: s > 0 ? 1 : .35 }), x, 1.5, 5.12); mesh(n, bx(1, 1.7, .06), M(0x4a2a1c), -.1, .85, 5.12); }
  mesh(g, bx(19, .1, 4.4), M(0x191312, { roughness: 1 }), 0, -.16, 7.4); for (let i = -4; i <= 4; i++) mesh(g, bx(1.1, .02, .1), M(0x6b5f5a), i * 2.1, -.1, 7.9);
  const L = (c, i, d, x, y, z) => { const l = new THREE.PointLight(c, i, d, 1.6); l.position.set(x, y, z); g.add(l); return l; }; g.lamp = L(0xffc48a, 14, 9, -.6, 2.4, 3); g.mid = L(0xffa870, 6, 7, 0, 2.2, -.5); g.store = L(0xff2a1c, 0, 8, -.4, 1.6, -3.6); g.street = L(0xffd2a0, 10, 10, 2.5, 3.6, 7); return g; }

// ---- kalau-khaled-video: "what if" props ----
// Palace-style double doors. doors.open(k)
export function makeDoors() { const g = new THREE.Group(), w = M(0x5b1d17, { roughness: .45 }), d = M(0x3a120e, { roughness: .5 }), au = M(0xcaa25a, { metalness: .7, roughness: .3 }), L = [-1, 1].map((s) => { const p = new THREE.Group(); p.position.x = s * 3.1; g.add(p); mesh(p, rbox(3.06, 10.6, .3, .04), w, -s * 1.53, 0, 0); for (const y of [-3.45, 0, 3.45]) { mesh(p, rbox(2.3, 2.9, .1, .04), au, -s * 1.53, y, .14); mesh(p, rbox(2.16, 2.76, .12, .04), d, -s * 1.53, y, .15); mesh(p, rbox(1.3, 1.8, .1, .3), w, -s * 1.53, y, .2); } mesh(p, new THREE.TorusGeometry(.24, .05, 14, 40), au, -s * 2.72, -.2, .3); mesh(p, new THREE.SphereGeometry(.1, 20, 14), au, -s * 2.72, .05, .26); return p; });
  g.open = (k) => { L[0].rotation.y = 1.75 * k; L[1].rotation.y = -1.75 * k; }; return g; }
// Oath lectern with a microphone
export function makeLectern() { const g = new THREE.Group(), w = M(0x5b1d17, { roughness: .4 }), d = M(0x35110d, { roughness: .5 }), au = M(0xcaa25a, { metalness: .7, roughness: .3 }), k = M(0x1b1716, { roughness: .4, metalness: .4 });
  mesh(g, rbox(2.5, .24, 1.6, .06), d, 0, .12, 0); mesh(g, rbox(1.7, 2.5, 1.05, .06), w, 0, 1.45, 0); mesh(g, rbox(1.4, 2.1, .06, .04), au, 0, 1.45, .53); mesh(g, rbox(1.32, 2.02, .08, .04), d, 0, 1.45, .535); mesh(g, new THREE.TorusGeometry(.34, .045, 14, 48), au, 0, 1.55, .59); mesh(g, new THREE.SphereGeometry(.12, 20, 14), au, 0, 1.55, .58);
  mesh(g, rbox(2.4, .16, 1.5, .05), w, 0, 2.82, .05, .22); mesh(g, rbox(1.3, .03, .9, .02), M(0xefe7e0, { roughness: .9 }), 0, 2.93, .1, .22); for (const s of [-1, 1]) { mesh(g, cyl(.025, .025, 1.15, 10), k, s * .82, 3.35, -.1, .35 * 0 + .3, 0, s * .28); mesh(g, new THREE.SphereGeometry(.13, 24, 18), k, s * .66, 3.92, .08); } return g; }
// Fork in the road: left grey (what happened), right red (what if)
export function makeFork() { const g = new THREE.Group(), gr = M(0x231e1d, { roughness: .95 }), rd = new THREE.MeshStandardMaterial({ color: 0xc41d17, emissive: 0xe4221b, emissiveIntensity: .35, roughness: .6 }), ln = M(0xd9d2cf); mesh(g, bx(2, .1, 8), gr, 0, 0, 5);
  const B = [-1, 1].map((s) => { const p = new THREE.Group(); p.position.set(s * .45, .01 * (s + 2), 1.2); p.rotation.y = -s * .42; g.add(p); mesh(p, bx(1.7, .1, 13), s > 0 ? rd : gr, 0, 0, -6.2); for (let i = 0; i < 7; i++) mesh(p, bx(.1, .02, .9), ln, 0, .07, -1.4 - i * 1.8); return p; }); for (let i = 0; i < 4; i++) mesh(g, bx(.1, .02, .9), ln, 0, .07, 2.6 + i * 1.8); g.red = rd; g.grey = gr; return g; }
// Steel jaw trap with a chair as bait. trap.snap(k) 0 open, 1 shut
export function makeTrap() { const g = new THREE.Group(), m = M(0x8f8884, { metalness: .6, roughness: .35 }), d = M(0x3f3937, { metalness: .5, roughness: .5 }), R = 2; mesh(g, new THREE.TorusGeometry(R + .16, .1, 14, 90), d, 0, .06, 0, Math.PI / 2); mesh(g, bx(5.6, .12, .4), d, 0, .06, 0); mesh(g, cyl(1.05, 1.1, .12, 48), d, 0, .12, 0);
  for (const s of [-1, 1]) { mesh(g, cyl(.2, .2, .5, 24), m, s * (R + .3), .22, 0, Math.PI / 2); mesh(g, new THREE.TorusGeometry(.3, .07, 12, 30), m, s * (R + .75), .2, 0, Math.PI / 2); }
  const J = [-1, 1].map((s) => { const j = new THREE.Group(); j.position.y = .2; g.add(j); mesh(j, new THREE.TorusGeometry(R, .1, 14, 80, Math.PI), m); for (let i = 1; i < 14; i++) { const a = Math.PI * i / 14 + (s > 0 ? .11 : 0); if (a > 3) continue; mesh(j, new THREE.ConeGeometry(.12, .5, 12), m, Math.cos(a) * R, Math.sin(a) * R, -s * .26, s > 0 ? -Math.PI / 2 : Math.PI / 2); } return j; });
  g.snap = (k) => { J[0].rotation.x = -1.42 * (1 - k) - .1; J[1].rotation.x = 1.42 * (1 - k) + .1; }; return g; }
// Pile of RM10-red banknote bricks, laid one by one. cash.fill(k)
export function makeCash() { const g = new THREE.Group(), r = M(0xb5342b, { roughness: .75 }), e = M(0xe6d6cf, { roughness: .85 }), b = M(0xf2ece8, { roughness: .8 }), P = []; const lay = [[5, 4], [5, 4], [5, 4], [4, 3], [4, 3], [3, 2], [2, 1]]; lay.forEach(([nx, nz], y) => { for (let z = 0; z < nz; z++) for (let x = 0; x < nx; x++) { const p = new THREE.Group(), j = (Math.sin(x * 12.9 + z * 78.2 + y * 37.7) * 43758.5) % 1; mesh(p, bx(1.02, .4, .56), e); mesh(p, bx(1.03, .03, .57), r, 0, .2, 0); mesh(p, bx(.24, .42, .58), b); p.u = [(x - (nx - 1) / 2) * 1.08, y * .43 + .2, (z - (nz - 1) / 2) * .62, j * .12]; g.add(p); P.push(p); } });
  g.fill = (k) => P.forEach((p, i) => { const q = Math.max(0, Math.min(1, k * (P.length + 8) - i) / 1), f = Math.max(0, Math.min(1, (k * (P.length + 8) - i) / 8)); p.visible = q > 0; p.position.set(p.u[0], p.u[1] + 5 * (1 - f) * (1 - f), p.u[2]); p.rotation.y = p.u[3] + (1 - f) * .8; }); return g; }
// Dominoes running into a big block. dom.run(t) seconds since the first push
export function makeDominoes(n = 6, big = "ZAHID") { const g = new THREE.Group(), H = 2.3, T = .3, SPC = .98; const tx = (s, c, f, w, h, sz) => { const k = document.createElement("canvas"); k.width = w; k.height = h; const x = k.getContext("2d"); x.fillStyle = c; x.fillRect(0, 0, w, h); x.fillStyle = f; x.font = `900 ${sz}px Inter`; x.textAlign = "center"; x.textBaseline = "middle"; x.fillText(s, w / 2, h / 2); const q = new THREE.CanvasTexture(k); q.colorSpace = THREE.SRGBColorSpace; q.anisotropy = 8; return new THREE.MeshStandardMaterial({ map: q, roughness: .5 }); };
  const P = []; for (let i = 0; i < n; i++) { const p = new THREE.Group(); p.position.set((i - n / 2) * SPC + T / 2 - 1, 0, 0); g.add(p); const red = i === 0, side = M(red ? 0xb01a14 : 0x8f8580, { roughness: .5 }), f = tx(red ? "1" : "?", red ? "#E4221B" : "#d9d2cf", red ? "#fff" : "#2a2020", 256, 420, 260); mesh(p, bx(T, H, 1.4), [side, f, side, side, side, side], -T / 2, H / 2, 0); P.push(p); }
  const b = new THREE.Group(), bw = M(0x3a120e, { roughness: .5 }), xb = P[n - 1].position.x + H * Math.sin(1.25); b.position.set(xb + .9, 0, 0); g.add(b); mesh(b, bx(.9, 4, 2.6), [bw, tx(big, "#5b1d17", "#fff", 520, 800, 150), bw, bw, bw, bw], -.45, 2, 0); mesh(g, bx(16, .1, 5), M(0x1c1413, { roughness: 1 }), 0, -.06, 0);
  g.run = (t) => { P.forEach((p, i) => { const q = Math.max(0, Math.min(1, (t - i * .13) / .42)); p.rotation.z = -1.25 * q * q; }); const h = t - (n - 1) * .13 - .42; b.rotation.z = h > 0 ? -.13 * Math.abs(Math.sin(h * 6)) * Math.exp(-h * 1.4) : 0; }; g.block = b; return g; }
// ---- telefon-video ----
// Smartphone with a lit "incoming call" screen (own artwork, no app or brand copied). phone.lit(k) 0..1
export function makePhone(img, name = "Anwar Ibrahim", sub = "PANGGILAN MASUK") { const g = new THREE.Group(); mesh(g, rbox(3.1, 6.3, .34, .42), M(0x2a2221, { metalness: .55, roughness: .32 })); mesh(g, rbox(2.98, 6.18, .3, .38), M(0x0b0807, { roughness: .2 }), 0, 0, .035);
  for (const [y, h] of [[1.5, .8], [.4, .5], [-.3, .5]]) mesh(g, bx(.06, h, .12), M(0x4a3d3a, { metalness: .6, roughness: .3 }), y > 1 ? 1.57 : -1.57, y, 0);
  const k = document.createElement("canvas"), W = 720, H = 1500; k.width = W; k.height = H; const x = k.getContext("2d"), rr = (a, b, w, h, r) => { x.beginPath(); x.roundRect(a, b, w, h, r); }; rr(0, 0, W, H, 86); x.clip();
  const gr = x.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, "#5a1613"); gr.addColorStop(.55, "#260c0a"); gr.addColorStop(1, "#0d0807"); x.fillStyle = gr; x.fillRect(0, 0, W, H);
  x.fillStyle = "#000"; rr(W / 2 - 90, 34, 180, 46, 23); x.fill(); x.textAlign = "center"; x.fillStyle = "#ffb3ae"; x.font = "700 34px Mono"; x.fillText(sub, W / 2, 200);
  x.fillStyle = "#fff"; x.font = "900 86px Inter"; x.fillText(name, W / 2, 310); x.save(); x.beginPath(); x.arc(W / 2, 700, 262, 0, 7); x.fillStyle = "#8d2a22"; x.fill(); x.clip(); const s = 640 / img.height * 1.02; x.drawImage(img, W / 2 - img.width * s / 2, 462, img.width * s, img.height * s); x.restore(); x.lineWidth = 12; x.strokeStyle = "#E4221B"; x.beginPath(); x.arc(W / 2, 700, 262, 0, 7); x.stroke();
  const btn = (cx, bg, fg, rot, t) => { x.fillStyle = bg; x.beginPath(); x.arc(cx, 1210, 86, 0, 7); x.fill(); x.save(); x.translate(cx, 1210); x.rotate(rot); x.strokeStyle = fg; x.lineWidth = 20; x.lineCap = "round"; x.beginPath(); x.arc(0, 26, 44, Math.PI * 1.16, Math.PI * 1.84); x.stroke(); x.lineWidth = 30; for (const q of [-1, 1]) { x.beginPath(); x.moveTo(q * 40, 8); x.lineTo(q * 38, 18); x.stroke(); } x.restore(); x.fillStyle = "#d9d2cf"; x.font = "700 30px Inter"; x.fillText(t, cx, 1356); }; btn(190, "#E4221B", "#fff", 0, "Tolak"); btn(530, "#fff", "#1b1414", -2.3, "Jawab");
  const tx = new THREE.CanvasTexture(k); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8; const sm = new THREE.MeshBasicMaterial({ map: tx, transparent: true, toneMapped: false }); const sc = mesh(g, new THREE.PlaneGeometry(2.86, 5.96), sm, 0, 0, .215); g.lit = (v) => sm.color.setScalar(v); g.scr = sc; return g; }
