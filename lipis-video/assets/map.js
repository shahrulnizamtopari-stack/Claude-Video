// Night satellite map around Benta, one flat km space from the whole peninsula down to single trees.
import * as THREE from "./lib/three.module.min.js";
const V = (x, y, z) => new THREE.Vector3(x, y, z), D = Math.PI / 180;
const tex = (u) => new Promise((r, j) => new THREE.TextureLoader().load(u, (t) => { t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; r(t); }, undefined, j));
export async function createMap(renderer, { W, H }) {
  const M = await (await fetch("assets/geo/map.json")).json(), ST = await (await fetch("assets/geo/states.json")).json();
  const [w9, w12, sat] = await Promise.all(["w9", "w12", "sat"].map((n) => tex(`assets/tex/${n}.jpg`)));
  const scene = new THREE.Scene(); scene.background = new THREE.Color(0x03060b);
  const cam = new THREE.PerspectiveCamera(30, W / H, 0.01, 100);
  const { nx, ny, h } = M.dem, bd = M.B.dem;
  const hat = (x, z) => { const i = Math.min(Math.max((x - bd[0]) / (bd[2] - bd[0]) * nx - 0.5, 0), nx - 1.001), j = Math.min(Math.max((z - bd[1]) / (bd[3] - bd[1]) * ny - 0.5, 0), ny - 1.001), a = i | 0, b = j | 0, u = i - a, v = j - b;
    return ((h[b * nx + a] * (1 - u) + h[b * nx + a + 1] * u) * (1 - v) + (h[(b + 1) * nx + a] * (1 - u) + h[(b + 1) * nx + a + 1] * u) * v) / 1000; };
  const G = { night: { value: 0 } };
  const NO = `float h2(vec2 p){ p=fract(p*vec2(.1031,.1030)); p+=dot(p,p.yx+33.33); return fract((p.x+p.y)*p.x);} float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
    vec3 crown(vec2 p){ vec2 i=floor(p),f=fract(p); float m=9.; vec2 q=vec2(0.); float id=0.; for(int a=-1;a<=1;a++) for(int b=-1;b<=1;b++){ vec2 g=vec2(float(a),float(b)); float r=h2(i+g); vec2 o=g+.15+.7*vec2(r,h2(i+g+17.3))-f; float d=dot(o,o)/(.55+.75*fract(r*7.7)); if(d<m){m=d;q=o;id=r;} } return vec3(clamp(1.-m*1.35,0.,1.)*(.8+dot(normalize(q+1e-4),vec2(.7,.6))*sqrt(m)*.95),id,m); }`;
  const ground = (t, b, sx, sy, f, det, order) => { const g = new THREE.PlaneGeometry(b[2] - b[0], b[3] - b[1], sx, sy); g.rotateX(-Math.PI / 2); g.translate((b[0] + b[2]) / 2, 0, (b[1] + b[3]) / 2);
    if (det) { const p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, hat(p.getX(i), p.getZ(i))); g.computeVertexNormals(); }
    const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: !!det, depthTest: !!det, uniforms: { map: { value: t }, f: { value: f }, det: { value: det }, night: G.night },
      vertexShader: "varying vec2 vUv; varying vec3 vN, vP; void main(){ vUv=uv; vN=normal; vP=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }",
      fragmentShader: `uniform sampler2D map; uniform float f, det, night; varying vec2 vUv; varying vec3 vN, vP; ${NO}
      void main(){ vec2 e=min(vUv,1.-vUv); float a=smoothstep(0.,f,e.x)*smoothstep(0.,f,e.y); vec3 c=texture2D(map,vUv).rgb; float l=dot(c,vec3(.3,.6,.1));
        float sea=smoothstep(.0,.05,c.b-max(c.r*1.25,c.g*.98)); c=mix(c,vec3(.012,.03,.062),sea);
        vec3 g=mix(vec3(l),c,.8); vec3 day=mix(g*vec3(.78,.86,.86)*1.25,c,sea);
        vec3 nt=mix(vec3(l),c,.62)*vec3(.62,.78,.86); nt=pow(nt,vec3(1.22))*1.75;
        if(det>.5){ float s=clamp(dot(normalize(vN),normalize(vec3(-.6,.65,-.5))),0.,1.); float green=smoothstep(.0,.03,c.g-c.r)*smoothstep(.16,.07,l);
          float px=length(fwidth(vP.xz)); vec3 k1=crown(vP.xz*72.), k2=crown(vP.xz*31.+4.); float f1=smoothstep(.009,.0022,px), f2=smoothstep(.022,.006,px);
          float tr=mix(1.,.48+.8*k1.x*(.55+.9*k1.y),f1*green)*mix(1.,.6+.75*k2.x,f2*green);
          float n=vn(vP.xz*46.)*.5+vn(vP.xz*160.)*.3+vn(vP.xz*420.)*.2; nt*=(.3+1.25*s*s)*tr*mix(1.,.62+.76*n,1.-green*.7); day*=(.5+.8*s); }
        gl_FragColor=vec4(mix(day,nt,night),a);
        #include <colorspace_fragment>
      }` })); m.renderOrder = order; m.frustumCulled = false; scene.add(m); return m; };
  ground(w9, M.B.w9, 1, 1, 0.16, 0, 0); const G12 = ground(w12, M.B.w12, 1, 1, 0.15, 0, 1); const GS = ground(sat, M.B.sat, 300, 224, 0.12, 1, 2);
  // ---------- ribbons ----------
  const ribs = [];
  function ribbon(pts, { color, width, glow = 0, km = 0, order = 30, up = 0.004, close = false, light = 0 }) { let P = []; for (let i = 0; i < pts.length - 1; i++) { const a = pts[i], b = pts[i + 1], n = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / (km ? 0.05 : 1e9))); for (let k = 0; k < n; k++) P.push([a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n]); } P.push(pts.at(-1));
    const len = [0]; for (let i = 1; i < P.length; i++) len.push(len[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])); const L = len.at(-1) || 1e-6;
    const pos = [], sd = [], uv = [], idx = []; P.forEach((p, i) => { const a = P[Math.max(0, i - 1)], b = P[Math.min(P.length - 1, i + 1)], q = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, x = -(b[1] - a[1]) / q, z = (b[0] - a[0]) / q, y = (km ? hat(p[0], p[1]) : 0) + up; for (const s of [-1, 1]) { pos.push(p[0], y, p[1]); sd.push(x * s, 0, z * s); uv.push(len[i] / L, s * 0.5 + 0.5); } if (i) { const k = i * 2; idx.push(k - 2, k - 1, k, k - 1, k + 1, k); } });
    return { pos, sd, uv, idx, L, color, width, glow, km, order, light }; }
  function addRib(R) { const list = Array.isArray(R) ? R : [R], r0 = list[0], pos = [], sd = [], uv = [], idx = []; for (const r of list) { const o = pos.length / 3; pos.push(...r.pos); sd.push(...r.sd); uv.push(...r.uv); for (const i of r.idx) idx.push(i + o); }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("side", new THREE.Float32BufferAttribute(sd, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx);
    const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, depthTest: false, side: THREE.DoubleSide, uniforms: { col: { value: new THREE.Color(r0.color) }, w: { value: 0.01 }, op: { value: 1 }, prog: { value: 1 }, glow: { value: r0.glow }, dash: { value: 0 } },
      vertexShader: "attribute vec3 side; uniform float w; varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position+side*w,1.); }",
      fragmentShader: `uniform vec3 col; uniform float op,prog,glow,dash; varying vec2 vUv; void main(){ if(vUv.x>prog) discard; float e=1.-abs(vUv.y*2.-1.); float a=op*(glow>0.?pow(e,2.)*glow:smoothstep(0.,.35,e)); if(dash>0.) a*=smoothstep(.42,.5,abs(fract(vUv.x*dash)-.5)+.2); gl_FragColor=vec4(col,a);
        #include <colorspace_fragment>
      }` })); m.renderOrder = r0.order; m.frustumCulled = false; scene.add(m); const o = { m, u: m.material.uniforms, width: r0.width, min: r0.min || 0, L: r0.L }; ribs.push(o); return o; }
  // state borders + Pahang fill
  const bord = []; for (const [n, ps] of Object.entries(ST)) for (const p of ps) bord.push(ribbon(p, { color: 0xffffff, width: 1.1, order: 5, up: 0.02 }));
  const Rb = addRib(bord), pah = ST.Pahang, Rp = addRib(pah.map((p) => ribbon(p, { color: 0xff5a6e, width: 2.6, order: 8, up: 0.03 }))), Rpg = addRib(pah.map((p) => ribbon(p, { color: 0xff2d46, width: 16, glow: 0.75, order: 7, up: 0.03 })));
  const sh = pah.map((p) => new THREE.Shape(p.map(([x, z]) => new THREE.Vector2(x, z)))); const fg = new THREE.ShapeGeometry(sh); fg.rotateX(Math.PI / 2); const fill = new THREE.Mesh(fg, new THREE.MeshBasicMaterial({ color: 0xd3122c, transparent: true, opacity: 0, side: THREE.DoubleSide, depthTest: false, depthWrite: false })); fill.renderOrder = 6; fill.frustumCulled = false; scene.add(fill);
  // roads
  const cls = (k) => M.roads.filter((r) => r[0] === k).map((r) => ribbon(r[1], { color: k === 3 ? 0xf0d9a8 : k === 2 ? 0xc9c2ae : 0x9aa7ad, width: [0, 0.9, 1.4, 2.2][k], km: 1, order: 9 + k, up: 0.003 }));
  const Rr = [1, 2, 3].map((k) => addRib(cls(k)));
  // route
  const rt = M.route, Rg = addRib(ribbon(rt, { color: 0xff2038, width: 15, glow: 0.7, km: 1, order: 20, up: 0.006 })), Rc = addRib(ribbon(rt, { color: 0xff3a4e, width: 3.6, km: 1, order: 22, up: 0.006 })), Rd = addRib(ribbon(rt, { color: 0xffffff, width: 1.6, km: 1, order: 19, up: 0.006 })); Rd.u.dash.value = 90;
  const len = [0]; for (let i = 1; i < rt.length; i++) len.push(len[i - 1] + Math.hypot(rt[i][0] - rt[i - 1][0], rt[i][1] - rt[i - 1][1])); const LEN = len.at(-1), uRb = len[M.na - 1] / LEN;
  const at = (u) => { const d = Math.min(1, Math.max(0, u)) * LEN; let i = 1; while (i < len.length - 1 && len[i] < d) i++; const f = (d - len[i - 1]) / (len[i] - len[i - 1] || 1); return [rt[i - 1][0] + (rt[i][0] - rt[i - 1][0]) * f, rt[i - 1][1] + (rt[i][1] - rt[i - 1][1]) * f]; };
  // buildings
  const moon = new THREE.DirectionalLight(0x9fc4ff, 1.5); moon.position.set(-6, 7, -5); scene.add(moon, new THREE.AmbientLight(0x5a7da0, 0.9));
  const bm = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1).translate(0, 0.5, 0), new THREE.MeshLambertMaterial({ color: 0x8b979f }), M.buildings.length), q = new THREE.Quaternion(), mt = new THREE.Matrix4(); M.buildings.forEach((b, i) => { q.setFromAxisAngle(V(0, 1, 0), -b[4]); bm.setMatrixAt(i, mt.compose(V(b[0], hat(b[0], b[1]) - 0.002, b[1]), q, V(b[2], 0.008 + (i % 5) * 0.0012, b[3]))); }); bm.renderOrder = 14; scene.add(bm);
  // lamps and lit windows
  const LP = [], LC = []; M.buildings.forEach((b, i) => { if (i % 3) return; const x = b[0] + b[2] * 0.4, z = b[1] + b[3] * 0.7; LP.push(x, hat(x, z) + 0.006, z); LC.push(1, 0.72 + (i % 7) * 0.03, 0.42, 0.55 + (i % 4) * 0.15); });
  for (let d = 0; d < LEN; d += 0.045) { const u = d / LEN, p = at(u), town = Math.min(1, Math.max(0, 1 - Math.hypot(p[0] + 0.75, p[1] + 0.1) / 0.9)); if (town <= 0.05) continue; LP.push(p[0] + 0.008, hat(p[0], p[1]) + 0.01, p[1] + 0.005); LC.push(1, 0.78, 0.5, 0.95); }
  const PM = (dep) => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, depthTest: dep, blending: THREE.AdditiveBlending, uniforms: { k: { value: 1 }, op: { value: 1 }, px: { value: 1 } }, vertexShader: "attribute vec4 lc; uniform float k, px; varying vec4 vC; void main(){ vC=lc; vec4 mv=modelViewMatrix*vec4(position,1.); gl_Position=projectionMatrix*mv; gl_PointSize=clamp(k*lc.a/-mv.z, 2., 260.)*px; }", fragmentShader: "uniform float op; varying vec4 vC; void main(){ float d=length(gl_PointCoord-.5)*2.; float a=pow(max(0.,1.-d),2.4)+smoothstep(.22,.05,d); gl_FragColor=vec4(vC.rgb,min(a,1.)*op); }" });
  const pg = new THREE.BufferGeometry(); pg.setAttribute("position", new THREE.Float32BufferAttribute(LP, 3)); pg.setAttribute("lc", new THREE.Float32BufferAttribute(LC, 4)); const lamps = new THREE.Points(pg, PM(true)); lamps.frustumCulled = false; lamps.renderOrder = 15; scene.add(lamps);
  // moving heads: Pajero (red) and police (blue/white)
  const hg = new THREE.BufferGeometry(); hg.setAttribute("position", new THREE.Float32BufferAttribute(new Float32Array(6), 3)); hg.setAttribute("lc", new THREE.Float32BufferAttribute([1, 0.25, 0.25, 1, 0.35, 0.6, 1, 0.9], 4)); const heads = new THREE.Points(hg, PM(false)); heads.frustumCulled = false; heads.renderOrder = 40; scene.add(heads);
  let S = {};
  // state: x,z target km; d distance km; tilt deg from straight down; az heading deg; y screen shift
  function view(s) { S = s; const t = s.tilt * D, a = s.az * D, y = s.d < 40 ? hat(s.x, s.z) : 0, T = V(s.x, y, s.z), n = V(Math.sin(a), 0, -Math.cos(a)); cam.position.copy(T).addScaledVector(V(0, 1, 0), Math.cos(t) * s.d).addScaledVector(n, -Math.sin(t) * s.d); cam.up.copy(n).multiplyScalar(Math.cos(t)).add(V(0, Math.sin(t), 0)); cam.lookAt(T); if (s.shake) { cam.position.x += s.shake[0] * s.d; cam.position.z += s.shake[1] * s.d; }
    cam.near = s.d * 0.08; cam.far = s.d * 12; cam.setViewOffset(W, H, 0, (s.y || 0) * H, W, H); cam.updateProjectionMatrix(); cam.updateMatrixWorld(true); for (const r of ribs) r.u.w.value = 0.00028 * r.width * s.d; }
  const proj = (x, z, up = 0.006) => { const v = V(x, (S.d < 40 ? hat(x, z) : 0) + up, z).project(cam); return { x: (v.x * 0.5 + 0.5) * W, y: (0.5 - v.y * 0.5) * H }; };
  const cl = (x) => Math.min(1, Math.max(0, x));
  function draw(o) { const d = S.d, close = cl((60 - d) / 40), vclose = cl((22 - d) / 12);
    G.night.value = cl((400 - d) / 360); fill.material.opacity = 0.5 * o.pahang * cl((d - 30) / 200); Rp.u.op.value = o.pahang * cl((d - 20) / 60); Rpg.u.op.value = o.pahang * cl((d - 20) / 60); Rb.u.op.value = 0.42 * cl((d - 40) / 200);
    Rr.forEach((r, i) => { r.u.op.value = [0.34, 0.5, 0.62][i] * (i === 0 ? vclose : close); r.m.visible = r.u.op.value > 0; r.u.w.value = Math.max(r.u.w.value * 0.8, [0.0022, 0.003, 0.004][i]); });
    bm.visible = d < 30; lamps.visible = close > 0; lamps.material.uniforms.op.value = 0.8 * vclose; lamps.material.uniforms.k.value = 60; lamps.material.uniforms.px.value = renderer.getPixelRatio(); GS.visible = d < 300; G12.visible = d < 1200;
    const rp = o.route; for (const r of [Rg, Rc, Rd]) r.m.visible = rp !== undefined && d < 60; if (rp !== undefined) { Rg.u.prog.value = Rc.u.prog.value = rp; Rg.u.op.value = o.rop ?? 1; Rc.u.op.value = o.rop ?? 1; Rd.u.op.value = 0.5 * (o.rop ?? 1); }
    heads.visible = !!o.heads; if (o.heads) { const p = hg.attributes.position; o.heads.forEach((u, i) => { const [x, z] = at(u); p.setXYZ(i, x, hat(x, z) + 0.01, z); }); p.needsUpdate = true; heads.material.uniforms.k.value = 130 * d * (1 + 0.12 * Math.sin(o.t * 16)); heads.material.uniforms.px.value = renderer.getPixelRatio(); }
    renderer.render(scene, cam); }
  return { view, draw, proj, at, uRb, LEN, scene, cam, pmu: rt[0], rb: at(uRb), end: rt.at(-1) };
}
