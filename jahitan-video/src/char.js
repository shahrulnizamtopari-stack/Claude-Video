// Pak Mat and his durian stall. The body is one signed-distance field, meshed for each pose, so joints stay smooth.
import * as THREE from 'three';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { FullScreenQuad } from 'three/examples/jsm/postprocessing/Pass.js';
const V = (x, y, z) => new THREE.Vector3(x, y, z), clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k, C = h => new THREE.Color(h);
let seed = 11; const rnd = () => (seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296, rr = (a, b) => a + (b - a) * rnd();
// ---------- distance primitives
const smin = (a, b, k) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * .25; };
const smax = (a, b, k) => -smin(-a, -b, k);
const ell = (cx, cy, cz, rx, ry, rz) => (x, y, z) => { const a = (x - cx) / rx, b = (y - cy) / ry, c = (z - cz) / rz, k0 = Math.hypot(a, b, c), k1 = Math.hypot(a / rx, b / ry, c / rz); return k1 < 1e-6 ? -Math.min(rx, ry, rz) : k0 * (k0 - 1) / k1; };
const cap = (a, b, r1, r2) => { const dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z, L = dx * dx + dy * dy + dz * dz; return (x, y, z) => { const px = x - a.x, py = y - a.y, pz = z - a.z, h = clamp((px * dx + py * dy + pz * dz) / L); return Math.hypot(px - dx * h, py - dy * h, pz - dz * h) - lerp(r1, r2, h); }; };
const blend = list => (x, y, z) => { let d = 1e3; for (let i = 0; i < list.length; i++) d = smin(d, list[i][0](x, y, z), list[i][1]); return d; };
// naive surface nets
function mesh(f, lo, hi, h, colour) {
  const n = [0, 1, 2].map(i => Math.ceil((hi[i] - lo[i]) / h) + 1), [nx, ny, nz] = n, g = new Float32Array(nx * ny * nz), id = new Int32Array(nx * ny * nz).fill(-1);
  const S = 3; // skip far cells: sample coarse, refine near the surface
  for (let k = 0; k < nz; k += S) for (let j = 0; j < ny; j += S) for (let i = 0; i < nx; i += S) {
    const c = f(lo[0] + (i + 1) * h, lo[1] + (j + 1) * h, lo[2] + (k + 1) * h), far = Math.abs(c) > h * 5.5;
    for (let c3 = k; c3 < Math.min(k + S, nz); c3++) for (let b = j; b < Math.min(j + S, ny); b++) for (let a = i; a < Math.min(i + S, nx); a++) g[a + nx * (b + ny * c3)] = far ? c : f(lo[0] + a * h, lo[1] + b * h, lo[2] + c3 * h);
  }
  const pos = [], idx = [], off = []; for (let c = 0; c < 8; c++) off.push((c & 1) + nx * ((c >> 1 & 1) + ny * (c >> 2)));
  for (let k = 0; k < nz - 1; k++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) {
    const o = i + nx * (j + ny * k); let m = 0; for (let c = 0; c < 8; c++) if (g[o + off[c]] < 0) m |= 1 << c; if (m === 0 || m === 255) continue;
    let sx = 0, sy = 0, sz = 0, q = 0;
    for (let a = 0; a < 8; a++) for (let ax = 0; ax < 3; ax++) { const b = a | 1 << ax; if (b === a || (m >> a & 1) === (m >> b & 1)) continue; const va = g[o + off[a]], t = va / (va - g[o + off[b]]); sx += (a & 1) + (ax === 0 ? t : 0); sy += (a >> 1 & 1) + (ax === 1 ? t : 0); sz += (a >> 2) + (ax === 2 ? t : 0); q++; }
    id[o] = pos.length / 3; pos.push(lo[0] + (i + sx / q) * h, lo[1] + (j + sy / q) * h, lo[2] + (k + sz / q) * h);
  }
  const quad = (a, b, c, d, fl) => { if (a < 0 || b < 0 || c < 0 || d < 0) return; fl ? idx.push(a, b, c, a, c, d) : idx.push(a, c, b, a, d, c); }, Y = nx, Zs = nx * ny;
  for (let k = 1; k < nz - 1; k++) for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) {
    const o = i + nx * (j + ny * k), s = g[o] < 0;
    if (s !== g[o + 1] < 0) quad(id[o - Y - Zs], id[o - Zs], id[o], id[o - Y], s);
    if (s !== g[o + Y] < 0) quad(id[o - 1 - Zs], id[o - 1], id[o], id[o - Zs], s);
    if (s !== g[o + Zs] < 0) quad(id[o - 1 - Y], id[o - Y], id[o], id[o - 1], s);
  }
  const N = pos.length / 3, nor = new Float32Array(N * 3), col = new Float32Array(N * 3), e = h * .6, cc = new THREE.Color();
  for (let i = 0; i < N; i++) { const x = pos[3 * i], y = pos[3 * i + 1], z = pos[3 * i + 2], a = f(x + e, y, z) - f(x - e, y, z), b = f(x, y + e, z) - f(x, y - e, z), c = f(x, y, z + e) - f(x, y, z - e), l = Math.hypot(a, b, c) || 1; nor.set([a / l, b / l, c / l], 3 * i); colour(cc, x, y, z); col.set([cc.r, cc.g, cc.b], 3 * i); }
  const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); G.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); G.setAttribute('color', new THREE.BufferAttribute(col, 3)); G.setIndex(idx); return G;
}
// ---------- hand: wrist w, finger direction d, palm normal n (points where the fingers curl)
function hand(w, d, n, sideSign, curl, spread, S = 1) {
  d = d.clone().normalize(); n = n.clone().addScaledVector(d, -n.dot(d)).normalize(); const s = V().crossVectors(d, n).multiplyScalar(sideSign); // s points to the thumb side
  const P = (a, b, c) => w.clone().addScaledVector(d, a * S).addScaledVector(s, b * S).addScaledVector(n, c * S), L = [];
  for (let i = 0; i < 4; i++) L.push([cap(P(.05, .10 - .07 * i, 0), P(.44 - .02 * Math.abs(i - 1), .21 - .14 * i, 0), .115 * S, .105 * S), .10]);
  for (let i = 0; i < 4; i++) { let p = P(.44 - .02 * Math.abs(i - 1), .21 - .14 * i, 0), a = 0; const len = [.22, .25, .23, .18][i];
    for (let j = 0; j < 3; j++) { a += curl[j] * (1 + .05 * i); const q = p.clone().addScaledVector(d, Math.cos(a) * len * S * (1 - .18 * j)).addScaledVector(n, Math.sin(a) * len * S * (1 - .18 * j)).addScaledVector(s, spread * (1.5 - i) * .06 * S); L.push([cap(p, q, (.083 - .008 * j) * S, (.077 - .009 * j) * S), j ? .03 : .06]); p = q; } }
  const t0 = P(.10, .16, .02), t1 = P(.30, .34, .10 + .10 * curl[0]), t2 = P(.46, .33, .18 + .16 * curl[0]), t3 = P(.60, .24, .22 + .16 * curl[0]);
  L.push([cap(t0, t1, .11 * S, .095 * S), .10], [cap(t1, t2, .092 * S, .082 * S), .04], [cap(t2, t3, .082 * S, .068 * S), .03]);
  return { prims: L, grip: P(.44, 0, .15), axis: s, d, n };
}
export function createStall(canvas, W, HH) {
  const R = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true }); R.setSize(W, HH, false); R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap; R.outputColorSpace = THREE.LinearSRGBColorSpace;
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(34, W / HH, .1, 80);
  { const es = new THREE.Scene(); es.add(new THREE.Mesh(new THREE.SphereGeometry(20, 16, 12), new THREE.MeshBasicMaterial({ color: '#14110d', side: THREE.BackSide })));
    const box = (c, i, x, y, z, w, h) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: C(c).multiplyScalar(i), side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); es.add(m); };
    box('#ffd9a6', 9, -5, 8, 7, 5, 4); box('#a8ffe6', 5, 9, 3, -5, 3, 8); box('#ffb070', 3, 7, 1, 7, 3, 5); box('#ffe9cc', 4, 0, 11, 0, 8, 3);
    scene.environment = new THREE.PMREMGenerator(R).fromScene(es, .04).texture; scene.environmentIntensity = .55; }
  const key = new THREE.DirectionalLight('#ffe9d2', 2.9); key.position.set(-4, 6, 7); key.target.position.set(0, -1.5, .5); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); Object.assign(key.shadow.camera, { left: -5, right: 5, top: 5, bottom: -5, near: 1, far: 24 }); key.shadow.normalBias = .035; key.shadow.radius = 4;
  const rim = new THREE.DirectionalLight('#6ff0d2', 3.6); rim.position.set(5, 4, -6); const rim2 = new THREE.DirectionalLight('#ff9a4d', 2.0); rim2.position.set(-6, 2, -5); const fill = new THREE.DirectionalLight('#ffb48a', .5); fill.position.set(4, -1, 6); scene.add(key, key.target, rim, rim2, fill);
  // materials
  const skinM = new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: .47, clearcoat: .22, clearcoatRoughness: .4, sheen: .5, sheenColor: '#ff9c78', sheenRoughness: .5 });
  skinM.onBeforeCompile = sh => {
    sh.vertexShader = 'varying vec3 vP;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvP=position;');
    sh.fragmentShader = `varying vec3 vP;float hh(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
      float vn(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(hh(i),hh(i+vec3(1,0,0)),f.x),mix(hh(i+vec3(0,1,0)),hh(i+vec3(1,1,0)),f.x),f.y),mix(mix(hh(i+vec3(0,0,1)),hh(i+vec3(1,0,1)),f.x),mix(hh(i+vec3(0,1,1)),hh(i+vec3(1,1,1)),f.x),f.y),f.z);}
      float bh(vec3 p){return .0011*vn(p*46.)+.0007*vn(p*105.);}\n` + sh.fragmentShader
      .replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb*=.90+.2*vn(vP*5.);')
      .replace('#include <normal_fragment_maps>', '{vec3 sp=-vViewPosition,sx=dFdx(sp),sy=dFdy(sp),r1=cross(sy,normal),r2=cross(normal,sx);float dt=dot(sx,r1),b0=bh(vP);normal=normalize(abs(dt)*normal-sign(dt)*((bh(vP+dFdx(vP))-b0)*r1+(bh(vP+dFdy(vP))-b0)*r2));}')
      .replace('#include <emissivemap_fragment>', 'float nv=clamp(dot(normal,normalize(vViewPosition)),0.,1.);totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.40,.25)*(.05+.30*pow(1.-nv,2.4));');
  };
  const std = (color, roughness, o = {}) => new THREE.MeshPhysicalMaterial({ color, roughness, ...o });
  const add = (g, m, p = scene) => { const o = new THREE.Mesh(g, m); o.castShadow = o.receiveShadow = true; p.add(o); return o; };
  // set: night durian stall
  const bg = new THREE.Mesh(new THREE.SphereGeometry(40, 32, 20), new THREE.ShaderMaterial({ side: THREE.BackSide, vertexShader: 'varying vec3 d;void main(){d=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec3 d;void main(){float g=exp(-pow(length(d.xy-vec2(0.,.02))/.42,2.));gl_FragColor=vec4(mix(vec3(.003,.007,.007),vec3(.024,.10,.085),g)+vec3(.10,.035,.008)*exp(-pow((d.y+.12)/.10,2.)),1.);}' })); scene.add(bg);
  for (let s = 0; s < 3; s++) for (let i = 0; i < 15; i++) { const u = i / 14, x = lerp(-8, 8, u), b = new THREE.Mesh(new THREE.SphereGeometry(.10, 12, 8), new THREE.MeshBasicMaterial({ color: C(['#ffb04a', '#ffc878', '#ff8a3a'][s]).multiplyScalar(16) })); b.position.set(x + rr(-.2, .2), 3.3 + s * .75 - 1.5 * Math.sin(Math.PI * ((u * 2) % 1)) * .6, -5 - s * 2.6); scene.add(b); }
  const TY = -3.62;
  { const g = new THREE.BoxGeometry(11, .22, 1.02, 60, 1, 6); for (let i = 0; i < 5; i++) { const m = add(g, std(C(['#7a4420', '#6b3a1a', '#85502a', '#70401e', '#7d4825'][i]), .55, { clearcoat: .25 })); m.position.set(0, TY - .11, -.6 + i * 1.05); } }
  const durian = (x, y, z, r, rot, sq = 1.12) => {
    const G = new THREE.Group(); G.position.set(x, y, z); G.rotation.set(...rot); add(new THREE.SphereGeometry(r * .93, 40, 28), std('#5d6420', .7), G).scale.set(1, sq, 1);
    const n = 520, c = new THREE.ConeGeometry(.115 * r * 1.05, .27 * r, 5, 1); c.translate(0, .10 * r, 0); const I = new THREE.InstancedMesh(c, std('#ffffff', .52, { clearcoat: .25, flatShading: true }), n), M = new THREE.Matrix4(), q = new THREE.Quaternion(), up = V(0, 1, 0);
    for (let i = 0; i < n; i++) { const yy = 1 - 2 * (i + .5) / n, a = i * 2.39996, k = Math.sqrt(1 - yy * yy), d = V(k * Math.cos(a), yy, k * Math.sin(a)); q.setFromUnitVectors(up, d.clone().add(V(rr(-.08, .08), rr(-.08, .08), rr(-.08, .08))).normalize()); M.compose(d.clone().multiply(V(r, r * sq, r)).multiplyScalar(.93), q, V(1, 1, 1).multiplyScalar(rr(.85, 1.15))); I.setMatrixAt(i, M); I.setColorAt(i, C('#8c9430').lerp(C(rnd() < .4 ? '#b9a13c' : '#59661f'), rnd() * .8)); }
    I.castShadow = I.receiveShadow = true; G.add(I); add(new THREE.CylinderGeometry(.09 * r, .13 * r, .42 * r, 10), std('#5b4522', .8), G).position.y = r * sq * 1.05; scene.add(G); return G;
  };
  const main = durian(.42, TY + .80, 1.55, .78, [.95, .3, .5]); durian(2.75, TY + .74, .55, .76, [.3, 0, .5]); durian(-2.85, TY + .80, .75, .8, [.2, 1, -.4]); durian(3.3, TY + .7, -1.2, .74, [.9, 1, -.4]); durian(-3.4, TY + .75, -1.1, .78, [.9, 1, -.4]);
  // eyes
  const eyeG = new THREE.SphereGeometry(.235, 48, 32); eyeG.rotateX(Math.PI / 2);
  const eyeM = std('#ffffff', .12, { clearcoat: 1, clearcoatRoughness: .03 }); eyeM.onBeforeCompile = sh => { sh.vertexShader = 'varying vec3 vP;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvP=normalize(position);'); sh.fragmentShader = 'varying vec3 vP;\n' + sh.fragmentShader.replace('#include <color_fragment>', 'float r=length(vP.xy)/step(0.,vP.z);float an=atan(vP.y,vP.x);vec3 ir=mix(vec3(.16,.065,.02),vec3(.035,.012,.006),smoothstep(.2,.46,r)+.12*sin(an*34.));vec3 wc=vec3(.80,.77,.72)*(1.-.25*smoothstep(.6,1.,r));diffuseColor.rgb=mix(mix(vec3(.003),ir,smoothstep(.185,.215,r)),wc,smoothstep(.44,.48,r));'); };
  const root = new THREE.Group(); scene.add(root);
  const SK = C('#ab7551'), RED = C('#bb5a44'), LIP = C('#93453a'), tmp = new THREE.Color();

  function pose(o) { // o: {shock 0..1, tilt, knifeHand, ...}
    root.children.slice().forEach(c => root.remove(c)); const sh = o.shock || 0; main.position.x = o.durX ?? .42; main.position.z = o.durZ ?? 1.55;
    const head = new THREE.Group(); head.position.set(o.headX || 0, -.14, .25); head.rotation.set(o.nod || 0, o.turn || 0, o.tilt || 0); root.add(head);
    const mo = o.mouth; // {w, h, y, curve}
    const base = blend([[ell(0, .28, -.10, .93, .96, .98), .01], [ell(0, -.40, .16, .70, .62, .66), .40], [ell(0, -.78, .42, .30, .20, .26), .25], [ell(.44, -.26, .50, .27, .25, .26), .22], [ell(-.44, -.26, .50, .27, .25, .26), .22],
      [cap(V(0, .22, .84), V(0, -.08, .98), .06, .10), .16], [ell(0, -.14, 1.02, .175, .145, .16), .10], [ell(.135, -.17, .94, .095, .085, .11), .06], [ell(-.135, -.17, .94, .095, .085, .11), .06],
      [ell(0, .36, .78, .52, .10, .12), .18], [ell(.95, .02, -.05, .11, .25, .18), .07], [ell(-.95, .02, -.05, .11, .25, .18), .07], [cap(V(0, -.55, -.15), V(0, -.72, -.18), .42, .40), .2]]);
    const my = -.47, curve = mo.curve, face = (x, y, z) => { // carve sockets, ears, nostrils, mouth
      let d = base(x, y, z); const ax = Math.abs(x);
      d = smax(d, -(Math.hypot(ax - .34, (y - .10) * 1.15, z - .92) - .235), .12); d = smax(d, -(Math.hypot((ax - 1.03) * 1.1, (y - .03) * .62, z + .0) - .085), .06); d = smax(d, -(Math.hypot(ax - .085, (y + .255) * 1.2, z - 1.02) - .04), .04);
      const yy = y - my - curve * x * x, a = Math.hypot(x / mo.w, yy / mo.h); const lipR = Math.abs(a - 1) * Math.min(mo.h, .16);
      if (z > .3) { d = smin(d, Math.hypot(lipR * .9, Math.max(0, d - .01)) - .036, .05); d = smax(d, -Math.max((a - 1) * mo.h, .45 - z), .035); }
      return d; };
    const gh = mesh(face, [-1.15, -1.7, -1.2], [1.15, 1.32, 1.28], .028, (c, x, y, z) => { c.copy(SK); const ax = Math.abs(x); const b = Math.exp(-((ax - .5) ** 2 + (y + .22) ** 2) * 9) * (z > .2 ? .42 : 0) + Math.exp(-(x * x + (y + .14) ** 2 + (z - 1.05) ** 2) * 16) * .55 + (ax > .92 ? .45 : 0); c.lerp(RED, clamp(b));
      const yy = y - my - curve * x * x, a = Math.hypot(x / mo.w, yy / mo.h); if (z > .5) { c.lerp(LIP, clamp(1.35 - Math.abs(a - 1) * mo.h * 17) * .85); if (z < base(x, y, z) && a < .9) c.set('#2a0a0a'); } if (y < -.35 && z > .1) c.lerp(tmp.set('#6b4a3a'), .22 * clamp((-.35 - y) * 5) * clamp((ax + .3) * 2)); });
    add(gh, skinM, head);
    // mouth interior: dark cavity, teeth, tongue
    const inn = add(new THREE.SphereGeometry(1, 28, 18), std('#2b0507', .5), head); inn.scale.set(mo.w * 1.10, mo.h * 1.5, .235); inn.position.set(0, my + curve * .02, .50);
    if (mo.teeth) { const te = ell(0, my, .50, mo.w * 1.02, .5, .285), tf2 = (x, y, z) => smax(te(x, y, z) + .008 * Math.pow(Math.abs(Math.cos(x * 30)), 14), Math.abs(y - (my + mo.h * .52 + curve * x * x)) - .075, .03); add(mesh(tf2, [-.42, my - .15, .45], [.42, my + .3, .85], .011, c => c.set('#efe6d4')), std('#ffffff', .2, { vertexColors: true, clearcoat: 1 }), head); }
    if (mo.h > .15) { const tn = add(new THREE.SphereGeometry(.17, 20, 14), std('#c04a50', .3, { clearcoat: .8 }), head); tn.scale.set(1.1, .55, .8); tn.position.set(0, my - mo.h * .72, .66); }
    // eyes, lids, brows
    for (const s of [-1, 1]) { const e = new THREE.Group(); e.position.set(s * .335, .11, .67); head.add(e); const b = add(eyeG, eyeM, e); b.castShadow = false; b.rotation.set(o.look[1], o.look[0], 0); const sc = 1 + .10 * sh; e.scale.setScalar(sc);
      const lid = (open, up) => { const g = new THREE.SphereGeometry(.262, 36, 18, 0, Math.PI * 2, 0, Math.PI / 2), n = g.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) a.set([SK.r * .86, SK.g * .80, SK.b * .78], 3 * i); g.setAttribute('color', new THREE.BufferAttribute(a, 3)); const m = add(g, skinM, e); m.material.side = THREE.DoubleSide; m.rotation.x = up ? -open : Math.PI + open; m.rotation.z = up ? -s * (o.browTilt || 0) * .35 : 0; };
      lid(o.lidUp, true); lid(o.lidLo, false);
      const br = []; for (let i = 0; i <= 16; i++) { const u = i / 16; const x = s * lerp(.12, .62, u); br.push([x, .40 + .10 * Math.sin(u * 2.4) - .05 * u + o.brow + (o.browTilt || 0) * (.5 - u) * -.35, .93 - Math.pow(Math.abs(x), 2.2) * .62]); }
      const bm = br.slice(0, -1).map((p, i) => [cap(V(...p), V(...br[i + 1]), .062 * Math.sin(.45 + 2.3 * i / 16), .062 * Math.sin(.45 + 2.3 * (i + 1) / 16)), .03]), bf = blend(bm);
      add(mesh((x, y, z) => bf(x, y, z) + .010 * Math.sin((x * s * 1.0 + y * .9) * 95), [Math.min(s * .02, s * .75), .10, .45], [Math.max(s * .02, s * .75), .95, 1.12], .018, c => c.set('#120a07')), std('#ffffff', .6, { vertexColors: true }), head);
    }
    // moustache
    { const m = []; for (const s of [-1, 1]) m.push([cap(V(s * .02, -.305, 1.0), V(s * .20, -.335, .93), .052, .046), .04], [cap(V(s * .20, -.335, .93), V(s * .37, -.40 + sh * -.02, .80), .046, .012), .03]); const f = blend(m); add(mesh((x, y, z) => f(x, y, z) + .009 * Math.sin(x * 120 + y * 40), [-.45, -.5, .7], [.45, -.2, 1.1], .016, c => c.set('#140b08')), std('#ffffff', .55, { vertexColors: true }), head); }
    // hair: a combed volume with real grooves
    { const v = blend([[ell(0, .42, -.16, .985, .93, 1.0), .01], [ell(-.10, 1.02, .24, .72, .30, .58), .30], [ell(.42, 1.02, .30, .42, .26, .46), .2], [ell(-.62, .92, .22, .34, .30, .42), .2]]);
      const hf = (x, y, z) => { const line = .50 + .13 * Math.cos(x * 3.1) - (z < .25 ? (0.25 - z) * 1.25 : 0) - (Math.abs(x) > .72 ? (Math.abs(x) - .72) * 1.9 : 0); const flow = x * 1.0 + .55 * Math.sin(z * 2.2 + 1) - .5 * y; return smax(v(x, y, z) + .011 * Math.sin(flow * 41) * clamp(y) + .009 * Math.sin(flow * 88 + z * 9) + .014 * Math.sin(z * 40 + x * 5) * clamp(.8 - y), line - y, .09); };
      add(mesh(hf, [-1.15, -.75, -1.3], [1.15, 1.6, 1.12], .019, c => c.set('#17100d')), std('#ffffff', .36, { vertexColors: true, sheen: 1, sheenColor: '#a86b45', sheenRoughness: .35 }), head); }
    // ---------- torso, arms, hands in one field
    const hx = (o.headX || 0), [rS, rE, rW] = o.R, [lS, lE, lW] = o.L, RH = hand(rW, o.Rd, o.Rn, o.Rs, o.Rc, .3, 1.12), LH = hand(lW, o.Ld, o.Ln, o.Ls, o.Lc, 1.1, 1.12);
    const torso = [[ell(0, -2.35, -.28, 1.12, .92, .66), .01], [ell(0, -3.35, -.12, 1.12, 1.0, .86), .5], [cap(V(-.98, -1.86, -.28), V(.98, -1.86, -.28), .40, .40), .40], [cap(V(hx * .3, -1.6, -.24), V(hx, -.7, .02), .50, .43), .34]], tf = blend(torso);
    const arm = (S, E, Wr) => { const m1 = S.clone().lerp(E, .45), m2 = E.clone().lerp(Wr, .32); return [[cap(S, m1, .40, .345), .30], [cap(m1, E, .345, .27), .1], [cap(E, m2, .27, .275), .14], [cap(m2, Wr, .275, .165), .1]]; };
    const parts = blend([...torso, ...arm(rS, rE, rW), ...arm(lS, lE, lW)]), hands = blend([...RH.prims, ...LH.prims]);
    const body = (x, y, z) => smin(parts(x, y, z), hands(x, y, z), .07);
    add(mesh(body, [-3.0, -3.9, -1.15], [3.0, .75, 3.1], .042, (c, x, y, z) => { c.copy(SK); const h = hands(x, y, z); if (h < .06) c.lerp(RED, .16); }), skinM, root);
    // white singlet, a shell with a real edge
    const sing = (x, y, z) => { const ax = Math.abs(x), neck = -1.92 + 1.5 * Math.pow(Math.max(0, ax - .10), 1.5) - (z < 0 ? -.35 : 0) + (ax < .1 ? 0 : 0), t = tf(x, y, z) - .055 - .012 * Math.sin(x * 9 + y * 3) * Math.sin(y * 4.6) - .010 * Math.sin(x * 62); let d = t; d = smax(d, y - Math.min(neck, 9), .04); d = smax(d, ax - (.80 + .16 * Math.pow(clamp((-1.9 - y) / .75), 1.6) * 3.0), .04); return d; };
    add(mesh(sing, [-1.5, -3.9, -1.2], [1.5, -1.1, 1.05], .034, c => c.set('#e9e4d8')), std('#ffffff', .82, { vertexColors: true, sheen: .6, sheenColor: '#fff', side: THREE.DoubleSide }), root);
    if (o.glove) { const cuff = lW.clone().lerp(lE, .22), gf = blend([...LH.prims, [cap(lW, cuff, .19, .225), .1]]); add(mesh((x, y, z) => smax(gf(x, y, z) - .045 - .002 * Math.sin(x * 60) * Math.sin(z * 60), -((cuff.x - x) * (lW.x - cuff.x) + (cuff.y - y) * (lW.y - cuff.y) + (cuff.z - z) * (lW.z - cuff.z)) * -4 - .0, .02), [lW.x - 1.6, lW.y - 1.1, lW.z - 1.1], [lW.x + .9, lW.y + .8, lW.z + 1.1], .028, c => c.set('#e2571f')), std('#ffffff', .7, { vertexColors: true, sheen: 1, sheenColor: '#ffb08a' }), root); }
    if (o.cut) { const [, e, wr] = o.L, c = e.clone().lerp(wr, .55), ax = wr.clone().sub(e).normalize(), f = o.cutN.clone().addScaledVector(ax, -o.cutN.dot(ax)).normalize(), across = V().crossVectors(ax, f), dir = across.clone().addScaledVector(ax, .45).normalize();
      const sc = (r, col, dz, rough) => { const m = add(new THREE.SphereGeometry(1, 32, 16), std(col, rough, { clearcoat: .8 }), root); m.castShadow = false; m.position.copy(c).addScaledVector(f, .205 + dz); m.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(dir, V().crossVectors(f, dir), f)); m.scale.set(...r).multiplyScalar(1.25); }; sc([.215, .062, .040], '#b8473a', 0, .4); sc([.19, .036, .040], '#4a0a0c', .010, .3); }
    // knife in the right hand
    const K = new THREE.Group(); K.position.copy(RH.grip); { const y = RH.axis.clone().multiplyScalar(o.kFlip || 1).normalize(), xA = RH.d.clone().addScaledVector(y, -RH.d.dot(y)).normalize(), zA = V().crossVectors(xA, y); K.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(xA, y, zA)); }
    add(new THREE.CapsuleGeometry(.088, .82, 8, 18), std('#4a2412', .4, { clearcoat: .7 }), K); for (const y of [-.25, 0, .25]) { const r = add(new THREE.CylinderGeometry(.03, .03, .185, 12), std('#d8c59a', .25, { metalness: 1 }), K); r.rotation.x = Math.PI / 2; r.position.y = y; }
    { const s = new THREE.Shape(); s.moveTo(-.10, .48); s.lineTo(-.12, 1.95); s.quadraticCurveTo(-.08, 2.32, .10, 2.42); s.quadraticCurveTo(.42, 2.15, .36, 1.3); s.quadraticCurveTo(.31, .8, .12, .60); s.lineTo(.08, .48); const g = new THREE.ExtrudeGeometry(s, { depth: .014, bevelEnabled: true, bevelThickness: .02, bevelSize: .03, bevelSegments: 3, curveSegments: 24 }); g.translate(0, 0, -.007); add(g, std('#c3cccb', .26, { metalness: 1, envMapIntensity: .75 }), K); }
    root.add(K);
  }
  // ---------- post
  const rt = new THREE.WebGLRenderTarget(W, HH, { type: THREE.HalfFloatType, samples: 4, depthTexture: new THREE.DepthTexture(W, HH, THREE.UnsignedIntType) }), rt2 = new THREE.WebGLRenderTarget(W, HH, { type: THREE.HalfFloatType, depthBuffer: false }), vs = 'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}';
  const dof = new FullScreenQuad(new THREE.ShaderMaterial({ vertexShader: vs, uniforms: { t: { value: rt.texture }, d: { value: rt.depthTexture }, foc: { value: 9 }, ap: { value: 1.6 }, res: { value: new THREE.Vector2(W, HH) } }, fragmentShader: `varying vec2 vUv;uniform sampler2D t,d;uniform float foc,ap;uniform vec2 res;float lz(vec2 u){float z=texture2D(d,u).x*2.-1.;return 16./(80.1-z*79.9);}
    float coc(float z){return clamp((abs(z-foc)-.9)/z*ap,0.,1.)*res.y*.020;}void main(){float z=lz(vUv),c=coc(z),mx=res.y*.020,w=1.;vec3 a=texture2D(t,vUv).rgb;for(int i=1;i<90;i++){float r=sqrt(float(i)/90.),th=float(i)*2.39996;vec2 o=vec2(cos(th),sin(th))*r*mx,u=vUv+o/res;float zs=lz(u),cs=coc(zs);if(zs>z)cs=min(cs,c);float k=smoothstep(r*mx-1.5,r*mx+1.5,cs);a+=min(texture2D(t,u).rgb,vec3(14.))*k;w+=k;}gl_FragColor=vec4(a/w,1.);}` }));
  const bloom = new UnrealBloomPass(new THREE.Vector2(W, HH), .32, .75, 1.0);
  const grade = new FullScreenQuad(new THREE.ShaderMaterial({ vertexShader: vs, uniforms: { t: { value: rt2.texture } }, fragmentShader: `varying vec2 vUv;uniform sampler2D t;vec3 aces(vec3 x){const mat3 a=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777);const mat3 b=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602);x=a*x;x=(x*(x+.0245786)-.000090537)/(x*(.983729*x+.432951)+.238081);return clamp(b*x,0.,1.);}void main(){vec2 c=vUv-.5;float r2=dot(c,c);vec3 x=texture2D(t,vUv).rgb*mix(1.,.4,smoothstep(.12,.52,r2));x=pow(aces(x*1.3),vec3(1./2.2));x=mix(x,x*x*(3.-2.*x),.25);x+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5)*.025;gl_FragColor=vec4(x,1.);}` }));
  return { pose, shot(p, t, fov, foc, ap = 1.6) { cam.fov = fov; cam.position.set(...p); cam.lookAt(...t); cam.updateProjectionMatrix(); dof.material.uniforms.foc.value = foc; dof.material.uniforms.ap.value = ap; R.setRenderTarget(rt); R.clear(); R.render(scene, cam); R.setRenderTarget(rt2); dof.render(R); bloom.render(R, null, rt2, 0, false); R.setRenderTarget(null); grade.render(R); R.getContext().finish(); } };
}
