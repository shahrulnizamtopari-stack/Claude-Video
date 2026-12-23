// Cover scene for "Harga Mengundi": a black ballot box torn in two, blue half against red half, light bursting out of the crack.
import { THREE, createEngine, loadFont3D, textGeo, canvasTex, lerp, hash, COL } from "./engine.js";
const qs = new URLSearchParams(location.search), scale = +qs.get("scale") || 1;
await Promise.all(["700 50px Inter", "900 50px Inter"].map((f) => document.fonts.load(f))); await loadFont3D("assets/font3d.json");
const E = await createEngine(document.getElementById("gl"), { W: 1080, H: 1920, scale }), { root, camera, post, bgU, flU, scene } = E;
const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: .3, metalness: .6, ...o }), glow = (c, k) => new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), fog: false });
const mesh = (g, m, p = [0, 0, 0], par = root) => { const o = new THREE.Mesh(g, m); o.position.set(...p); par.add(o); return o; };
const BL = 0x1f56ff, RD = 0xff1f2b;
// ---------- box halves ----------
const W = 3.5, H = 2.75, D = 2.3, CR = [[.02, 0], [-.22, .34], [.2, .72], [-.12, 1.08], [.3, 1.46], [-.06, 1.86], [.24, 2.22], [.04, H]];
const half = (s) => { const sh = new THREE.Shape(); sh.moveTo(s * W / 2, 0); sh.lineTo(CR[0][0], 0); for (const [x, y] of CR) sh.lineTo(x, y); sh.lineTo(s * W / 2, H); sh.closePath(); const g = new THREE.ExtrudeGeometry(sh, { depth: D, bevelEnabled: true, bevelSize: .025, bevelThickness: .025, bevelSegments: 2 }); g.translate(0, 0, -D / 2); return g; };
const lid = (s) => { const sh = new THREE.Shape(), a = W / 2 + .14; sh.moveTo(s * a, 0); sh.lineTo(.04, 0); sh.lineTo(-.1, .12); sh.lineTo(.08, .24); sh.lineTo(s * a, .24); sh.closePath(); const g = new THREE.ExtrudeGeometry(sh, { depth: D + .28, bevelEnabled: true, bevelSize: .03, bevelThickness: .03, bevelSegments: 2 }); g.translate(0, 0, -(D + .28) / 2); return g; };
const mk = (s, c, k, word) => { const g = new THREE.Group(); root.add(g); const body = std(0x07090f, { roughness: .22, metalness: .75, envMapIntensity: .9 }), gl = glow(c, k);
  mesh(half(s), body, [0, 0, 0], g); mesh(lid(s), std(s < 0 ? 0x0c2a8c : 0x8c0d16, { roughness: .25, metalness: .5, emissive: c, emissiveIntensity: .16 }), [0, H + .03, 0], g);
  // neon seams + glowing torn edge on the front
  const z = D / 2 + .035; for (const y of [.16, H - .16]) mesh(new THREE.BoxGeometry(W / 2 - .42, .035, .02), gl, [s * (W / 4 + .13), y, z], g); mesh(new THREE.BoxGeometry(.035, H - .32, .02), gl, [s * (W / 2 - .14), H / 2, z], g);
  for (let i = 0; i < CR.length - 1; i++) { const [x0, y0] = CR[i], [x1, y1] = CR[i + 1], L = Math.hypot(x1 - x0, y1 - y0); const e = mesh(new THREE.BoxGeometry(.05, L + .03, .05), glow(c, k * 1.5), [(x0 + x1) / 2, (y0 + y1) / 2, z], g); e.rotation.z = Math.atan2(y1 - y0, x1 - x0) - Math.PI / 2; }
  const tx = mesh(textGeo(word, { height: .45, depth: .12, bevel: .02 }), glow(s < 0 ? 0x5c8cff : 0xff4048, 1.5), [0, 0, 0], g); tx.position.set(s * (W / 4 + .1), H / 2 - .24, z + .05);
  g.position.set(s * .34, .02, 0); g.rotation.set(0, s * -.2, s * -.115); return g; };
mk(-1, BL, 3.6, "PRU"); mk(1, RD, 3.2, "16");
// white-hot core in the gap

// ---------- light rays + smoke behind ----------
const shader = (f, w, h, p, u = {}) => { const o = mesh(new THREE.PlaneGeometry(w, h), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: u, vertexShader: "varying vec2 v; void main(){ v=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }", fragmentShader: `varying vec2 v;
  float h(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); } float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
  float fb(vec2 p){ float a=0.,k=.5; for(int i=0;i<5;i++){ a+=k*n(p); p=p*2.03+7.1; k*=.5; } return a; }
  const vec3 B=vec3(.02,.12,1.), R=vec3(1.,.02,.035); ${f}` }), p); return o; };
shader(`void main(){ vec2 p=(v-vec2(.5,.36))*vec2(1.,1.35); float r=length(p), a=atan(p.y,p.x); float s=pow(n(vec2(a*7.,3.)),2.2)*1.3+pow(n(vec2(a*23.,9.)),4.)*1.7; s*=smoothstep(.62,.03,r); float m=smoothstep(-.05,.05,p.x); vec3 c=mix(B,R,m)*pow(s,1.45)*1.25; c+=vec3(1.,.9,.95)*exp(-abs(p.x)*110.)*smoothstep(.45,.0,abs(p.y))*1.; gl_FragColor=vec4(c,1.); }`, 15, 15, [0, 3.4, -2.6]);
shader(`void main(){ vec2 p=v-.5; float f=fb(v*vec2(5.,6.)+fb(v*4.)*1.6); f=smoothstep(.5,1.,f); float m=smoothstep(-.09,.09,p.x+.05*(f-.5)); gl_FragColor=vec4(mix(B,R,m)*f*.75*smoothstep(.5,.12,length(p)),1.); }`, 20, 18, [0, 4, -5]);
const fog = shader(`void main(){ vec2 p=v-.5; float f=smoothstep(.38,.95,fb(v*vec2(9.,3.)+2.)); float m=smoothstep(-.06,.06,p.x); gl_FragColor=vec4(mix(B,R,m)*f*.4*smoothstep(.5,.0,abs(p.y))*smoothstep(.5,.2,abs(p.x)),1.); }`, 12, 1.7, [0, .55, 2.0]);
shader(`float jag(float y){ float k=y*11.; float i=floor(k),f=fract(k); return mix(h(vec2(i,3.)),h(vec2(i+1.,3.)),f)-.5; }
  void main(){ float y=v.y; float w=smoothstep(0.,.05,y)*smoothstep(1.,.45,y); float x=(v.x-.5)+jag(y)*.05; float a=abs(x); vec3 c=vec3(1.,.93,.95)*(smoothstep(.013*w+.003,.0,a)*5.+exp(-a*60.)*1.)*w; c+=mix(B,R,smoothstep(-.02,.02,x))*exp(-a*15.)*1.5*w; gl_FragColor=vec4(c,1.); }`, 4.2, 6.2, [0, 3.1, -.5]);
// ---------- floor cracks ----------
const crack = canvasTex(1024, 1024, (c, w) => { c.clearRect(0, 0, w, w); c.lineCap = "round"; const go = (x, y, a, l, lw, d, sd) => { let i = 0; while (l > 0) { const q = 20 + hash(sd + i) * 34, b = a + (hash(sd + i * 3 + 1) - .5) * 1.1, X = x + Math.cos(b) * q, Y = y + Math.sin(b) * q; c.strokeStyle = (X + x) / 2 < w / 2 ? "#2a62ff" : "#ff2430"; c.lineWidth = lw * Math.min(1, l / 160 + .15); c.beginPath(); c.moveTo(x, y); c.lineTo(X, Y); c.stroke(); if (d && hash(sd + i * 7) > .62) go(X, Y, b + (hash(sd + i) > .5 ? .8 : -.8), l * .45, lw * .6, d - 1, sd + i * 31 + 5); x = X; y = Y; l -= q; i++; } };
  for (let i = 0; i < 13; i++) go(w / 2, w / 2, i / 13 * 6.283 + hash(i) * .3, 330 + hash(i + 3) * 170, 9, 2, i * 97 + 3); });
const cm = new THREE.MeshBasicMaterial({ map: crack, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false }); cm.color.setScalar(3.2); const fc = mesh(new THREE.PlaneGeometry(13, 13), cm, [0, .012, .6]); fc.rotation.x = -Math.PI / 2; fc.renderOrder = 5;
// ---------- debris, ballots, sparks ----------
const Q = new THREE.Quaternion(), EU = new THREE.Euler(), M = new THREE.Matrix4(), V = (...a) => new THREE.Vector3(...a);
const inst = (g, m, n, f) => { const o = new THREE.InstancedMesh(g, m, n); o.frustumCulled = false; for (let i = 0; i < n; i++) { const [p, r, s] = f(i); Q.setFromEuler(EU.set(...r)); M.compose(V(...p), Q, V(...s)); o.setMatrixAt(i, M); } root.add(o); return o; };
const ang = (i, k) => { const a = lerp(-.15, Math.PI + .15, hash(i * 3 + k)), r = 1.7 + Math.pow(hash(i * 5 + k), .8) * 4.4; return [Math.cos(a) * r, 1.6 + Math.sin(a) * r, a, r]; };
inst(new THREE.TetrahedronGeometry(.2), std(0x0a0d16, { roughness: .25, metalness: .8, flatShading: true }), 130, (i) => { const [x, y] = ang(i, 1), s = .25 + Math.pow(hash(i + 60), 3) * 1.7; return [[x, Math.max(.1, y), lerp(-2.2, 3, hash(i + 9))], [hash(i) * 6, hash(i + 1) * 6, 0], [s, s * (.5 + hash(i + 4)), s * .7]]; });
const paperT = canvasTex(256, 340, (c, w, h) => { c.fillStyle = "#eef0ff"; c.fillRect(0, 0, w, h); c.fillStyle = "#8f9cc8"; for (let i = 0; i < 3; i++) { c.fillRect(24, 34 + i * 100, 120, 16); c.fillRect(24, 62 + i * 100, 80, 10); c.strokeStyle = "#3b4563"; c.lineWidth = 6; c.strokeRect(168, 28 + i * 100, 62, 62); } c.strokeStyle = "#0a0f1f"; c.lineWidth = 14; c.lineCap = "round"; c.beginPath(); c.moveTo(180, 140); c.lineTo(218, 178); c.moveTo(218, 140); c.lineTo(180, 178); c.stroke(); });
const pg = new THREE.PlaneGeometry(.6, .8, 1, 8); { const p = pg.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, .09 * Math.cos(p.getY(i) * 4)); pg.computeVertexNormals(); }
for (const s of [-1, 1]) inst(pg, new THREE.MeshBasicMaterial({ map: paperT, side: 2, color: new THREE.Color(s < 0 ? 0x2a5cff : 0xff2832).multiplyScalar(1.5) }), 15, (i) => { const j = i + (s > 0 ? 50 : 0), a = lerp(.12, 1.45, (i + hash(j)) / 15), r = 2.5 + hash(j * 5) * 2.6, k = .55 + hash(j + 8) * .55; return [[s * Math.cos(a) * r, 2.1 + Math.sin(a) * r, lerp(-1.4, 1.6, hash(j + 2))], [(hash(j) - .5) * 2, (hash(j + 1) - .5) * 1.8, -s * (1.57 - a) + (hash(j + 5) - .5)], [k, k, k]]; });
for (const s of [-1, 1]) inst(new THREE.BoxGeometry(.016, .016, 1), glow(s < 0 ? 0x4a7dff : 0xff4a50, 4), 90, (i) => { const j = i + (s > 0 ? 300 : 0), a = lerp(-.1, 1.57, hash(j)), b = (hash(j + 3) - .4) * 1.1, r = 1.4 + Math.pow(hash(j * 7), 1.3) * 5.5, d = V(s * Math.cos(a) * Math.cos(b), Math.sin(a) * Math.cos(b), Math.sin(b)); const e = EU.setFromQuaternion(new THREE.Quaternion().setFromUnitVectors(V(0, 0, 1), d)), p = d.multiplyScalar(r); return [[p.x, 1.5 + p.y, p.z], [e.x, e.y, e.z], [1, 1, .06 + hash(j + 9) * .5]]; });
// ---------- lights, camera ----------
const pl = (c, k, x, y, z, d = 16) => { const l = new THREE.PointLight(c, k, d, 1.8); l.position.set(x, y, z); root.add(l); return l; };
pl(0xffffff, 26, 0, 1.6, .3, 6); pl(BL, 420, -5, 3.4, 1.5); pl(RD, 420, 5, 3.4, 1.5); pl(BL, 160, -3, .7, 4.2); pl(RD, 160, 3, .7, 4.2);
E.lb.intensity = E.lr.intensity = 0; E.key.intensity = +qs.get("key") || .25; bgU.b.value = .12; bgU.r.value = .12; flU.tint.value.setHex(0x223);
camera.fov = 44; camera.setViewOffset(1080, 1920, 0, +qs.get("off") || 40, 1080, 1920); camera.updateProjectionMatrix(); camera.position.set(0, 1.0, 14.2); camera.lookAt(0, 2.2, 0); camera.rotateZ(+qs.get("roll") || 0); camera.updateMatrixWorld();
post.ca.value = .006; post.bl.value = .75; post.zoom.value = 0; post.t.value = .37; E.render(); document.body.dataset.ready = 1;
