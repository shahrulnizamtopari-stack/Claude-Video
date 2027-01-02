// Soft "toy studio" render: each picture is the average of many quick passes. Every pass moves the lights and the pixel grid a
// little, which gives soft area shadows, contact shading and smooth edges. More passes = cleaner (stills 48+, film about 8-12).
import * as THREE from "three";
const halton = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; };
export function createStage(W, H) {
  const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true }); renderer.setSize(W, H); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; renderer.toneMapping = THREE.NoToneMapping;
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(24, W / H, 0.1, 60);
  // environment for soft reflections: a warm big window, a cool side, blue floor
  { const s = new THREE.Scene(), box = (c, k, x, y, z, a, b) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(a, b), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), side: 2 })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); }; s.background = new THREE.Color(0x5a67b8).multiplyScalar(0.45); box(0xfff0dc, 5, -4, 4, 5, 4, 4); box(0xbfd4ff, 2.2, 6, 2, 1, 3, 5); box(0xffffff, 1.6, 0, 7, 0, 6, 6); box(0xffb37a, 2.2, 4, 3, -6, 4, 3); const p = new THREE.PMREMGenerator(renderer); scene.environment = p.fromScene(s, 0.03).texture; scene.environmentIntensity = 0.5; }
  const light = (c, i, size, ext) => { const l = new THREE.DirectionalLight(c, i); l.castShadow = true; l.shadow.mapSize.set(size, size); Object.assign(l.shadow.camera, { left: -ext, right: ext, top: ext, bottom: -ext, near: 0.5, far: 30 }); l.shadow.bias = -0.0004; l.shadow.normalBias = 0.012; scene.add(l, l.target); return l; };
  const key = light(0xfff0dc, 2.7, 2048, 2.6), sky = light(0xdfe6ff, 1.5, 1024, 2.6), rim = new THREE.DirectionalLight(0xffd9b8, 1.0); rim.position.set(3, 3.5, -4); scene.add(rim, new THREE.HemisphereLight(0xdfe6ff, 0xffb98c, 1.0));
  const rt = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 0 }), acc = new THREE.WebGLRenderTarget(W, H, { type: THREE.FloatType, depthBuffer: false });
  const qs = new THREE.Scene(), qc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); quad.frustumCulled = false; qs.add(quad); const vs = "varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }";
  const add = new THREE.ShaderMaterial({ uniforms: { t: { value: rt.texture }, k: { value: 1 } }, vertexShader: vs, fragmentShader: "uniform sampler2D t; uniform float k; varying vec2 v; void main(){ gl_FragColor=vec4(min(texture2D(t,v).rgb,vec3(12.))*k,1.); }", blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, depthTest: false, depthWrite: false });
  const out = new THREE.ShaderMaterial({ uniforms: { t: { value: acc.texture }, asp: { value: W / H } }, vertexShader: vs, depthTest: false, fragmentShader: `uniform sampler2D t; uniform float asp; varying vec2 v;
    vec3 neutral(vec3 c){ float s=.76,d=.15; float x=min(c.r,min(c.g,c.b)); float o=x<.08?x-6.25*x*x:.04; c-=o; float p=max(c.r,max(c.g,c.b)); if(p<s) return c; float q=1.-s; float n=1.-q*q/(p+q-s); c*=n/p; float g=1.-1./(d*(p-n)+1.); return mix(c,vec3(n),g); }
    void main(){ vec3 c=texture2D(t,v).rgb; vec2 q=(v-.5)*vec2(min(asp,1.6),1.); c*=1.-.28*smoothstep(.35,1.05,length(q)); c=neutral(c*1.02); c=mix(vec3(dot(c,vec3(.2126,.7152,.0722))),c,1.06); gl_FragColor=vec4(pow(c,vec3(1./2.2)),1.); }` });
  const kd = new THREE.Vector3(-3.2, 5.2, 5), a = new THREE.Vector3(), b = new THREE.Vector3();
  function render(n = 48, center = new THREE.Vector3(0, 0.8, 0), soft = 0.11) {
    renderer.autoClear = true; renderer.setRenderTarget(acc); renderer.setClearColor(0, 1); renderer.clear();
    for (let i = 0; i < n; i++) { const u = halton(i + 1, 2), v = halton(i + 1, 3), w = halton(i + 1, 5), x = halton(i + 1, 7);
      const d = kd.clone().normalize(); a.set(1, 0, 0).cross(d).normalize(); b.crossVectors(d, a); const r = Math.sqrt(u) * soft * 1.6, q = v * 6.2832; key.position.copy(center).addScaledVector(d.addScaledVector(a, r * Math.cos(q)).addScaledVector(b, r * Math.sin(q)).normalize(), 10); key.target.position.copy(center);
      const cz = Math.sqrt(1 - w * 0.94), sr = Math.sqrt(1 - cz * cz), p = x * 6.2832; sky.position.copy(center).add(new THREE.Vector3(sr * Math.cos(p), cz, sr * Math.sin(p) * 0.9 + 0.25).multiplyScalar(10)); sky.target.position.copy(center);
      cam.setViewOffset(W, H, halton(i + 1, 2) - 0.5, halton(i + 1, 3) - 0.5, W, H); cam.updateProjectionMatrix(); renderer.setRenderTarget(rt); renderer.setClearColor(0x2a3488, 1); renderer.clear(); renderer.render(scene, cam);
      renderer.autoClear = false; add.uniforms.k.value = 1 / n; quad.material = add; renderer.setRenderTarget(acc); renderer.render(qs, qc); renderer.autoClear = true; }
    quad.material = out; renderer.setRenderTarget(null); renderer.render(qs, qc); cam.clearViewOffset();
  }
  return { THREE, renderer, scene, cam, render, key, sky, rim };
}
// seamless coloured backdrop
export function backdrop(c = 0x3d4db5) { const sh = []; for (let i = 0; i <= 40; i++) { const t = i / 40; if (t < 0.5) sh.push([0, 8 - t * 2 * 11]); else { const a = (t - 0.5) * 2 * Math.PI / 2; sh.push([3 * (1 - Math.cos(a)), -3 - 3 * Math.sin(a) + 3]); } } const P = [[0, -3], [0, 9]], N = 24, pts = [new THREE.Vector2(9, 0)]; for (let i = 0; i <= N; i++) { const a = i / N * Math.PI / 2; pts.push(new THREE.Vector2(-2 - 2 * Math.sin(a), 2 - 2 * Math.cos(a))); } pts.push(new THREE.Vector2(-4, 12)); const g = new THREE.BufferGeometry(), v = [], id = []; pts.forEach((p, i) => { v.push(-25, p.y, p.x, 25, p.y, p.x); if (i) { const k = i * 2; id.push(k - 2, k - 1, k, k, k - 1, k + 1); } }); g.setAttribute("position", new THREE.Float32BufferAttribute(v, 3)); g.setIndex(id); g.computeVertexNormals(); const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: c, roughness: 0.95, side: 2 })); m.receiveShadow = true; return m; }
