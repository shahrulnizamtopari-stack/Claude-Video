// MERAH BIRU 3D engine: three.js world with mirror floor, bloom, whip blur. Everything is driven by film.js as f(t).
import * as THREE from "./lib/three.module.min.js";
export { THREE };
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const seg = (t, a, b) => clamp((t - a) / (b - a));
export const lerp = (a, b, k) => a + (b - a) * k;
export const eio = (x) => (x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
export const eout = (x) => 1 - Math.pow(1 - x, 3);
export const eexp = (x) => (x >= 1 ? 1 : 1 - Math.pow(2, -10 * x));
export const ein = (x) => x * x * x;
export const eback = (x) => { const c = 1.9; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
export const hash = (n) => { const s = Math.sin(n * 127.1 + 11.7) * 43758.5453; return s - Math.floor(s); };
export const COL = { blue: 0x2f6bff, blue2: 0x5b8cff, red: 0xe5484d, white: 0xeef0ff, navy: 0x141c33 };

export async function createEngine(canvas, { W, H, scale }) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: "high-performance" });
  renderer.setPixelRatio(scale); renderer.setSize(W, H, false); renderer.autoClear = false;
  const w = Math.round(W * scale), h = Math.round(H * scale);
  const scene = new THREE.Scene(), root = new THREE.Group(); scene.add(root);
  scene.fog = new THREE.Fog(0x04060d, 16, 46);
  const camera = new THREE.PerspectiveCamera(40, W / H, .1, 200); camera.setViewOffset(W, H, 0, 170, W, H);
  // studio environment: soft boxes (blue left, red right, white top)
  { const es = new THREE.Scene(); es.background = new THREE.Color(0x05070f);
    const panel = (c, k, x, y, z, sx, sy) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(sx, sy), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), side: 2 })); m.position.set(x, y, z); m.lookAt(0, 0, 0); es.add(m); };
    panel(0xffffff, 5, 0, 9, 3, 8, 3); panel(0x2f6bff, 7, -9, 2, 2, 4, 9); panel(0xe5484d, 5, 9, 2, 2, 3, 9); panel(0xffffff, 3, 3, 3, 10, 2.5, 5); panel(0x2f6bff, 2, 0, 3, -10, 12, 3);
    const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(es, .03).texture; scene.environmentIntensity = .75; }
  const key = new THREE.DirectionalLight(0xffffff, 2.1); key.position.set(3, 9, 9); root.add(key, key.target);
  const lb = new THREE.PointLight(COL.blue, 260, 40, 1.8); lb.position.set(-6, 5, 5); root.add(lb);
  const lr = new THREE.PointLight(COL.red, 200, 40, 1.8); lr.position.set(6, 4, 4); root.add(lr);
  // backdrop
  const bgU = { b: { value: 1 }, r: { value: 0 }, t: { value: 0 }, asp: { value: W / H } };
  const bg = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: bgU,
    vertexShader: "varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,1.,1.); }",
    fragmentShader: `varying vec2 v; uniform float b,r,t,asp; void main(){ vec2 p=vec2((v.x-.5)*asp,v.y);
      vec3 c=vec3(.0012,.0018,.0045); c+=vec3(.004,.011,.045)*smoothstep(.55,1.05,v.y);
      vec2 a=vec2(-.12+.06*sin(t*.5),.66+.03*cos(t*.4)); c+=vec3(.012,.055,.32)*b*exp(-dot(p-a,p-a)*11.);
      vec2 d=vec2(.12+.06*cos(t*.43),.55+.04*sin(t*.6)); c+=vec3(.30,.022,.028)*r*exp(-dot(p-d,p-d)*11.);
      gl_FragColor=vec4(c,1.); }` }));
  bg.frustumCulled = false; bg.renderOrder = -1000; scene.add(bg);
  // mirror floor
  const mir = new THREE.WebGLRenderTarget(w >> 1, h >> 1, { type: THREE.HalfFloatType });
  const flU = { m: { value: mir.texture }, res: { value: new THREE.Vector2(w, h) }, c: { value: new THREE.Vector3() }, op: { value: 1 }, tint: { value: new THREE.Color(COL.blue) } };
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(160, 160), new THREE.ShaderMaterial({ transparent: true, uniforms: flU,
    vertexShader: "varying vec3 p; void main(){ vec4 q=modelMatrix*vec4(position,1.); p=q.xyz; gl_Position=projectionMatrix*viewMatrix*q; }",
    fragmentShader: `varying vec3 p; uniform sampler2D m; uniform vec2 res; uniform vec3 c, tint; uniform float op;
      void main(){ vec2 u=gl_FragCoord.xy/res; float d=distance(p.xz,c.xz); vec3 s=vec3(0.); float w=0.;
        for(int i=-2;i<=2;i++) for(int j=-1;j<=1;j++){ float k=exp(-float(i*i)*.25-float(j*j)*.4); s+=min(texture2D(m,u+vec2(float(j)*.0022,float(i)*.0030)).rgb,vec3(3.))*k; w+=k; }
        s/=w; vec2 g=abs(fract(p.xz*.5)-.5); vec2 f=fwidth(p.xz*.5)*1.2; float ln=max(smoothstep(f.x,0.,.5-g.x),smoothstep(f.y,0.,.5-g.y));
        float fade=exp(-d*d*.0045); gl_FragColor=vec4(vec3(.0025,.0035,.008)+s*.34+tint*ln*.07*fade, op*exp(-d*d*.0025)); }` }));
  floor.rotation.x = -Math.PI / 2; floor.renderOrder = -10; scene.add(floor);
  // post
  const rt = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples: 4 });
  const small = (k) => new THREE.WebGLRenderTarget(Math.round(w / k), Math.round(h / k), { type: THREE.HalfFloatType });
  const b1 = small(4), b2 = small(4), c1 = small(12), c2 = small(12);
  const fs = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); fs.frustumCulled = false; const fsS = new THREE.Scene(); fsS.add(fs); const fsC = new THREE.Camera();
  const vs = "varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }";
  const sm = (u, f) => new THREE.ShaderMaterial({ uniforms: u, vertexShader: vs, fragmentShader: "varying vec2 v;" + f, depthTest: false, depthWrite: false });
  const thr = sm({ s: { value: null }, px: { value: new THREE.Vector2(1 / w, 1 / h) } }, "uniform sampler2D s; uniform vec2 px; void main(){ vec3 c=vec3(0.); for(int i=0;i<2;i++) for(int j=0;j<2;j++) c+=min(texture2D(s,v+(vec2(float(i),float(j))-.5)*2.*px).rgb,vec3(6.)); c*=.25; float l=max(c.r,max(c.g,c.b)); gl_FragColor=vec4(c*smoothstep(.75,1.6,l),1.); }");
  const blur = sm({ s: { value: null }, d: { value: new THREE.Vector2() } }, "uniform sampler2D s; uniform vec2 d; void main(){ vec3 c=vec3(0.); float w=0.; for(int i=-6;i<=6;i++){ float k=exp(-float(i*i)*.07); c+=texture2D(s,v+d*float(i)).rgb*k; w+=k; } gl_FragColor=vec4(c/w,1.); }");
  const comp = sm({ s: { value: null }, a: { value: b1.texture }, b: { value: c1.texture }, dir: { value: new THREE.Vector2() }, zoom: { value: 0 }, ca: { value: 0 }, flash: { value: 0 }, dark: { value: 0 }, t: { value: 0 }, bl: { value: .8 } },
    `uniform sampler2D s,a,b; uniform vec2 dir; uniform float zoom,ca,flash,dark,t,bl;
     vec3 S(vec2 u){ u=clamp(u,.001,.999); if(ca>.0002){ vec2 e=(u-.5)*ca; return vec3(texture2D(s,u+e).r,texture2D(s,u).g,texture2D(s,u-e).b);} return texture2D(s,u).rgb; }
     float h(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
     void main(){ vec3 c; float amt=length(dir)+abs(zoom);
       if(amt>.002){ c=vec3(0.); float j=h(v*917.+t)-.5; for(int i=0;i<14;i++){ float k=(float(i)+j)/13.-.5; c+=min(S(v+dir*k+(v-vec2(.5,.58))*zoom*k),vec3(4.)); } c/=14.; } else c=S(v);
       c+=texture2D(a,v).rgb*.55*bl+texture2D(b,v).rgb*.6*bl; vec2 q=v-vec2(.5,.56); c*=1.-dot(q,q)*.95; c*=1.-dark; c+=flash*vec3(.8,.88,1.);
       c=1.-exp(-c*1.55); c=pow(max(c,0.),vec3(1./2.2)); c=mix(c,c*c*(3.-2.*c),.28); c+=(h(v*vec2(1080.,1920.)+fract(t)*91.)-.5)*.016; gl_FragColor=vec4(c,1.); }`);
  comp.uniforms.s.value = rt.texture;
  const pass = (m, target) => { fs.material = m; renderer.setRenderTarget(target); renderer.render(fsS, fsC); };
  function render({ mirror = true } = {}) {
    flU.op.value = mirror ? 1 : 0; floor.visible = false; bg.visible = false;
    if (mirror) { root.scale.y = -1; root.updateMatrixWorld(true); renderer.setRenderTarget(mir); renderer.setClearColor(0, 0); renderer.clear(); renderer.render(scene, camera); root.scale.y = 1; root.updateMatrixWorld(true); }
    floor.visible = mirror; bg.visible = true; renderer.setRenderTarget(rt); renderer.setClearColor(0x030407, 1); renderer.clear(); renderer.render(scene, camera);
    thr.uniforms.s.value = rt.texture; pass(thr, b1);
    const B = (src, dst, x, y) => { blur.uniforms.s.value = src.texture; blur.uniforms.d.value.set(x, y); pass(blur, dst); };
    B(b1, b2, 1 / b1.width, 0); B(b2, b1, 0, 1 / b1.height); B(b1, c2, 1.3 / c1.width, 0); B(c2, c1, 0, 1.3 / c1.height); pass(comp, null);
  }
  return { renderer, scene, root, camera, lb, lr, key, bgU, flU, post: comp.uniforms, render };
}

// ---------- real 3D text ----------
let FONT; export async function loadFont3D(u) { FONT = await fetch(u).then((r) => r.json()); }
export function textGeo(str, { width, height = 1, depth = .3, bevel = .03, track = -.02 } = {}) {
  const sp = new THREE.ShapePath(); let x = 0;
  for (const ch of str) { const g = FONT.g[ch]; for (const [o, ...p] of g.c) { const q = p.map((v, i) => (i % 2 ? v : v + x));
      if (o === "moveTo") sp.moveTo(q[0], q[1]); else if (o === "lineTo") sp.lineTo(q[0], q[1]); else if (o === "curveTo") sp.bezierCurveTo(...q); else if (o === "qCurveTo") sp.quadraticCurveTo(...q); } x += g.a + track * FONT.u; }
  const s0 = 1 / (.727 * FONT.u); // cap height = 1
  const g = new THREE.ExtrudeGeometry(sp.toShapes(true), { depth: 1, bevelEnabled: true, bevelThickness: bevel / s0 / height, bevelSize: bevel * .6 / s0 / height, bevelSegments: 2, curveSegments: 8 });
  g.computeBoundingBox(); let b = g.boundingBox; let k = s0 * height; if (width) k = width / (b.max.x - b.min.x);
  const bz = b.max.z - b.min.z; g.translate(-(b.max.x + b.min.x) / 2, 0, -(b.max.z + b.min.z) / 2);
  // keep the body depth in world units
  const pos = g.attributes.position; for (let i = 0; i < pos.count; i++) pos.setXYZ(i, pos.getX(i) * k, pos.getY(i) * k, Math.sign(pos.getZ(i)) * (depth / 2 + (Math.abs(pos.getZ(i)) - .5) * k));
  g.computeVertexNormals(); g.computeBoundingBox(); g.userData = { w: g.boundingBox.max.x - g.boundingBox.min.x, h: g.boundingBox.max.y }; return g;
}
export function merge(parts) { // [geometry, colour] -> one non-indexed geometry with vertex colours
  const P = [], N = [], C = []; for (const [g0, c] of parts) { const g = g0.index ? g0.toNonIndexed() : g0, k = new THREE.Color(c); P.push(...g.attributes.position.array); N.push(...g.attributes.normal.array); for (let i = 0; i < g.attributes.position.count; i++) C.push(k.r, k.g, k.b); }
  const o = new THREE.BufferGeometry(); o.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); o.setAttribute("normal", new THREE.Float32BufferAttribute(N, 3)); o.setAttribute("color", new THREE.Float32BufferAttribute(C, 3)); return o;
}
export function rbox(w, h, d, r = .08, bev = .03) { // rounded slab, centred
  const s = new THREE.Shape(), x = w / 2 - bev, y = h / 2 - bev; r = Math.min(r, x, y);
  s.moveTo(-x + r, -y); s.lineTo(x - r, -y); s.quadraticCurveTo(x, -y, x, -y + r); s.lineTo(x, y - r); s.quadraticCurveTo(x, y, x - r, y); s.lineTo(-x + r, y); s.quadraticCurveTo(-x, y, -x, y - r); s.lineTo(-x, -y + r); s.quadraticCurveTo(-x, -y, -x + r, -y);
  const g = new THREE.ExtrudeGeometry(s, { depth: d - 2 * bev, bevelEnabled: true, bevelThickness: bev, bevelSize: bev, bevelSegments: 2, curveSegments: 5 }); g.translate(0, 0, -d / 2 + bev); return g;
}
export function canvasTex(w, h, draw) { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
