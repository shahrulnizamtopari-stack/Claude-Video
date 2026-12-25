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
