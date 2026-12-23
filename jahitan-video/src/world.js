// "Macam mana jahitan luka berfungsi": a block of living skin, cut open. Everything is a pure function of t.
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { FullScreenQuad } from 'three/examples/jsm/postprocessing/Pass.js';

// ---------- helpers
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const ss = (a, b, x) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); };
const s5 = (a, b, x) => { const k = clamp((x - a) / (b - a)); return k * k * k * (k * (6 * k - 15) + 10); };
const outBack = k => 1 + 2.2 * Math.pow(k - 1, 3) + 1.2 * Math.pow(k - 1, 2);
let seed = 7; const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
const rr = (a, b) => a + (b - a) * rnd();
const lin = h => new THREE.Color(h);
const V = (x, y, z) => new THREE.Vector3(x, y, z);

// ---------- block dimensions (rest space: wound closed, seam on x = 0, skin at y = 0, cut face at z = 0)
const X = 2.75, H = 5.6, Z = 7.5, WD = 2.15, ENTRY = 1.43, RING_Y = 0.05, RING_R = 1.75;
export const T = { // beats, seconds
  dur: 15, reveal: [1.9, 4.0], needleIn: 5.0, needleOut: 7.3, needleTop: 8.15, tight: [8.75, 10.3],
  heal: [11.3, 13.6], pull: [13.0, 15],
};

// ---------- deformation, once in GLSL and once in JS (for anchors and the thread)
const DEFORM = /* glsl */`
uniform float uGap, uClose, uTime;
float openAt(float z){
  float lens = smoothstep(-6.0,-1.2,z);
  float c = smoothstep(0.,1.,(uClose*8.2+z)/2.2);
  return uGap*lens*(1.-c);
}
vec3 D(vec3 p){
  float s = p.x>=0.?1.:-1., ax = abs(p.x), y0=min(p.y,0.);
  float o = openAt(p.z);
  float prof = pow(clamp(1.+y0/${WD.toFixed(2)},0.,1.),.72);
  float wob = 1.+(.075*sin(p.z*3.1+y0*2.3+s*1.3)+.045*sin(p.z*7.3-y0*5.+s*2.))*exp(-ax*2.5);
  vec3 q=p;
  q.x += s*o*prof*exp(-ax/1.6)*wob;
  q.x += .13*sin(p.z*1.5)*exp(-ax*.8)*smoothstep(0.,-1.2,p.z);
  q.y += o*.20*exp(-ax/.45)*exp(y0*1.6);
  q.y += (.05*sin(p.x*1.3+p.z*.9)+.03*sin(p.z*2.1-p.x))*exp(y0*.8);
  q.y -= .045*exp(-ax*ax*120.)*exp(y0*8.)*(1.-o/max(uGap,.001));
  return q;
}
vec3 DN(vec3 p, vec3 n){
  float e=.012, s=p.x>=0.?1.:-1.; vec3 o=D(p);
  vec3 a=(D(p+vec3(s*e,0,0))-o)*s, b=o-D(p-vec3(0,e,0)), c=o-D(p-vec3(0,0,e));
  return normalize(n.x*cross(b,c)+n.y*cross(c,a)+n.z*cross(a,b));
}`;
const U = {
  uGap: { value: .8 }, uClose: { value: 0 }, uTime: { value: 0 }, uHeal: { value: 0 },
  uHead: { value: -1 }, uRingX: { value: RING_R }, uScar: { value: 0 },
};
const openJ = z => {
  const lens = ss(-6, -1.2, z), c = ss(0, 1, (U.uClose.value * 8.2 + z) / 2.2);
  return U.uGap.value * lens * (1 - c);
};
export function DJ(x, y, z) {
  const s = x >= 0 ? 1 : -1, ax = Math.abs(x), y0 = Math.min(y, 0), o = openJ(z);
  const prof = Math.pow(clamp(1 + y0 / WD), .72);
  const wob = 1 + (.075 * Math.sin(z * 3.1 + y0 * 2.3 + s * 1.3) + .045 * Math.sin(z * 7.3 - y0 * 5 + s * 2)) * Math.exp(-ax * 2.5);
  return V(
    x + s * o * prof * Math.exp(-ax / 1.6) * wob + .13 * Math.sin(z * 1.5) * Math.exp(-ax * .8) * ss(0, -1.2, z) * 1,
    y + o * .2 * Math.exp(-ax / .45) * Math.exp(y0 * 1.6) + (.05 * Math.sin(x * 1.3 + z * .9) + .03 * Math.sin(z * 2.1 - x)) * Math.exp(y0 * .8),
    z);
}

const NOISE = /* glsl */`
float h31(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
vec2 h22(vec2 p){vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));q+=dot(q,q.yzx+33.33);return fract((q.xx+q.yz)*q.zy);}
float vn(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),
            mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm(vec3 p){return .5*vn(p)+.27*vn(p*2.03+3.1)+.15*vn(p*4.1+7.7)+.08*vn(p*8.3);}
vec2 voro(vec2 p){vec2 n=floor(p),f=fract(p);float a=9.,b=9.;
 for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){vec2 g=vec2(i,j);vec2 r=g+.15+.7*h22(n+g)-f;float d=dot(r,r);if(d<a){b=a;a=d;}else if(d<b)b=d;}
 return vec2(sqrt(a),sqrt(b));}
`;

// ---------- the tissue shader: colour, relief, wetness and scatter from the rest position
const TISSUE = /* glsl */`
uniform float uHeal,uHead,uRingX,uScar,uTime,uGap;
varying vec3 vRest,vNR,vW;
struct Tis{vec3 c;float h;float r;float s;};
Tis tissue(vec3 p, vec3 n){
  Tis o; float ax=abs(p.x);
  if(n.y>.5){
    vec2 q=p.xz; vec2 w=q+.10*vec2(vn(p*2.2),vn(p*2.2+9.));
    vec2 v1=voro(w*vec2(13.,10.5)), v2=voro(w*vec2(31.,26.)+4.);
    float crease=smoothstep(0.,.20,v1.y-v1.x), fine=smoothstep(0.,.3,v2.y-v2.x);
    float big=fbm(p*1.3);
    o.h=.017*crease+.006*fine+.03*big;
    o.c=mix(vec3(.42,.165,.095),vec3(.64,.295,.185),big*1.1);
    o.c*=mix(.74,1.,crease)*mix(.90,1.,fine);
    float red=exp(-ax/.38)*smoothstep(-6.4,-4.8,p.z)*(1.-.88*uHeal);
    o.c=mix(o.c,vec3(.62,.10,.075),red*.72);
    float scar=exp(-ax*ax*420.)*smoothstep(-6.2,-5.,p.z)*uScar;
    o.c=mix(o.c,mix(vec3(.22,.03,.025),vec3(.80,.47,.36),uHeal),scar*.85);
    for(int i=0;i<5;i++){ float zz=i==0?0.:-1.35-float(i-1)*1.22; float dd=length(vec2(ax-1.43,p.z-zz)); o.c=mix(o.c,vec3(.30,.03,.03),uScar*(.75*smoothstep(.10,.04,dd)+.35*exp(-dd*7.)*(1.-.6*uHeal))); }
    o.r=.60-.10*crease+.1*big; o.s=.35; return o;
  }
  vec2 q=n.z>.5?p.xy:vec2(p.z+17.,p.y);
  float d=-p.y, w0=vn(vec3(q*1.3,1.)), w1=vn(vec3(q*3.4,4.));
  float peg=.5+.5*sin(q.x*10.+3.*w0+2.*w1);
  float eb=.20+.17*peg*peg*(.6+.6*w0);
  float db=2.02+.30*(w0-.5)+.10*sin(q.x*2.1);
  float mb=4.35+.22*(w0-.5)+.08*sin(q.x*1.4+1.);
  // epidermis
  vec2 ve=voro(q*vec2(17.,21.)); float cell=smoothstep(.0,.22,ve.y-ve.x);
  float corn=1.-smoothstep(.055,.075,d+.02*(w1-.5));
  vec3 ce=mix(vec3(.62,.27,.20),vec3(.36,.10,.115),smoothstep(-.17,0.,d-eb));
  ce*=mix(.72,1.08,cell); ce=mix(ce,vec3(.80,.52,.33)*(.8+.3*sin(d*260.+w1*6.)),corn);
  // dermis: woven collagen
  vec2 a=q+.35*vec2(vn(vec3(q*1.1,8.)),vn(vec3(q*1.1,2.)));
  float f1=vn(vec3(a.x*2.6+a.y*3.,a.y*22.-a.x*5.,3.)), f2=vn(vec3(a.x*3.-a.y*4.,a.y*17.+a.x*9.,6.));
  float fib=pow(max(1.-abs(2.*f1-1.),1.-abs(2.*f2-1.)),2.5);
  vec3 cd=mix(vec3(.42,.075,.075),vec3(.86,.36,.29),fib*.75+.2*w1);
  cd=mix(cd,vec3(.80,.24,.20),.25*(1.-smoothstep(.3,1.2,d)));
  // fat lobules
  vec2 vf=voro(q*2.35+.2*w1); float lob=smoothstep(.02,.34,vf.y-vf.x);
  vec3 cf=mix(vec3(.50,.10,.045),mix(vec3(.90,.47,.10),vec3(1.,.66,.24),1.-vf.x),lob);
  // muscle
  float st=vn(vec3(q.x*1.6,q.y*15.+2.*w0,1.)); float cr=.5+.5*sin(q.x*70.+w1*4.);
  vec3 cm=mix(vec3(.23,.018,.022),vec3(.60,.085,.07),st)*(.86+.14*cr);
  float kd=smoothstep(-.02,.02,d-eb), kf=smoothstep(-.05,.05,d-db), km=smoothstep(-.04,.04,d-mb);
  o.c=mix(mix(mix(ce,cd,kd),cf,kf),cm,km);
  o.h=mix(mix(mix(.014*cell+.02,.045*fib,kd),.13*lob*(1.-vf.x*.7),kf),.055*st,km);
  o.r=mix(mix(mix(.5,.34,kd),.24,kf),.30,km);
  o.s=mix(mix(mix(.55,.38,kd),.6,kf),.22,km);
  if(abs(n.x)>.5&&ax<.1){o.r=max(o.r,.62);o.h*=.6;}
  // wound wall and seam: fresh, darker; heals to gold then to normal
  float wall=abs(n.x)>.5&&ax<.1?1.:0.;
  float seam=(n.z>.5)?exp(-ax*22.)*smoothstep(2.2,1.95,d):0.;
  o.c=mix(o.c,o.c*vec3(.95,.42,.40),max(wall*.55,seam*.75*(1.-uHeal)));
  o.c=mix(o.c,vec3(1.,.50,.20),seam*uHeal*.35);
  return o;
}`;
const extras = [];
function patch(mat, tissue) {
  mat.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, U);
    sh.vertexShader = DEFORM + 'varying vec3 vRest,vNR,vW;\n' + sh.vertexShader
      .replace('#include <beginnormal_vertex>', 'vec3 objectNormal=DN(position,normal);')
      .replace('#include <begin_vertex>', 'vec3 transformed=D(position);vRest=position;vNR=normal;vW=transformed;');
    if (tissue) {
      sh.fragmentShader = NOISE + TISSUE + '\n' + sh.fragmentShader
        .replace('#include <color_fragment>', `
          Tis ts=tissue(vRest,vNR); diffuseColor.rgb=ts.c;
          float occ=1.;
          if(abs(vNR.x)>.5&&abs(vRest.x)<.1){ occ=mix(.16,1.,exp(vRest.y*.95))*mix(.75,1.,smoothstep(-3.,0.,vRest.z)); }
          if(vNR.z>.5&&uHead>0.){ // contact shadow of needle and thread on the cut face
            vec2 e=vec2(vW.x/uRingX,(vW.y-${RING_Y.toFixed(2)})/${RING_R.toFixed(2)});
            float ph=atan(-e.y,-e.x); if(ph<-.6)ph+=6.2832;
            float g=exp(-pow(abs(length(e)-1.)*${RING_R.toFixed(2)}/.115,2.))*smoothstep(0.,.12,uHead-ph);
            occ*=1.-.62*g;
          }
          diffuseColor.rgb*=occ;`)
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=ts.r;')
        .replace('#include <normal_fragment_maps>', `
          { vec3 sp=-vViewPosition; vec3 sx=dFdx(sp),sy=dFdy(sp); vec3 r1=cross(sy,normal),r2=cross(normal,sx);
            float det=dot(sx,r1); vec2 dh=vec2(tissue(vRest+dFdx(vRest),vNR).h-ts.h,tissue(vRest+dFdy(vRest),vNR).h-ts.h)*1.15*clamp(.022/length(fwidth(vRest)),0.,1.);
            normal=normalize(abs(det)*normal-sign(det)*(dh.x*r1+dh.y*r2)); }`)
        .replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\nif(vNR.y>.5)material.clearcoat*=.12; if(abs(vNR.x)>.5&&abs(vRest.x)<.1)material.clearcoat*=.18;')
        .replace('#include <opaque_fragment>', 'if(abs(vNR.x)>.5&&abs(vRest.x)<.1){outgoingLight*=mix(.35,1.,occ);outgoingLight=mix(outgoingLight,dot(outgoingLight,vec3(.33))*vec3(1.5,.42,.36),.6);}\n#include <opaque_fragment>')
        .replace('#include <emissivemap_fragment>', `
          { float nv=clamp(dot(normal,normalize(vViewPosition)),0.,1.);
            float thin=exp(-abs(vRest.y)*2.2)*step(vNR.y,.5);
            totalEmissiveRadiance+=ts.c*vec3(1.,.42,.26)*ts.s*occ*(.16+.75*pow(1.-nv,2.5)+.38*thin); }`);
    }
  };
  mat.customProgramCacheKey = () => (tissue ? 'tis' : 'def');
  return mat;
}
function deformDepth() {
  const m = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking });
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, U);
    sh.vertexShader = DEFORM + '\n' + sh.vertexShader.replace('#include <begin_vertex>', 'vec3 transformed=D(position);');
  };
  return m;
}

// ---------- geometry builders
function grid(nu, nv, fn, n) {
  const pos = [], nor = [], idx = [];
  for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { pos.push(...fn(i / nu, j / nv)); nor.push(...n); }
  const W = nu + 1, P = k => V(pos[3 * k], pos[3 * k + 1], pos[3 * k + 2]);
  const m = Math.floor(nv / 2) * W + Math.floor(nu / 2);
  const flip = P(m + 1).sub(P(m)).cross(P(m + W).sub(P(m))).dot(V(...n)) < 0;
  for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) {
    const a = j * W + i, b = a + 1, c = a + W, d = c + 1;
    flip ? idx.push(a, c, b, b, c, d) : idx.push(a, b, c, b, d, c);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  g.setIndex(idx); return g;
}
// tube along points with a radius function; col = THREE.Color or fn(u)
function tube(pts, rad, nr = 8, col = null, out = null) {
  const n = pts.length, vc = n * (nr + 1);
  const pos = out ? out.pos : new Float32Array(vc * 3), nor = out ? out.nor : new Float32Array(vc * 3);
  const uv = new Float32Array(vc * 2), cc = col ? new Float32Array(vc * 3) : null;
  const t = V(), N = V(0, 0, 1), B = V(), tmp = V(); let k = 0, len = 0;
  for (let i = 0; i < n; i++) {
    t.subVectors(pts[Math.min(i + 1, n - 1)], pts[Math.max(i - 1, 0)]).normalize();
    if (i === 0 && Math.abs(t.z) > .8) N.set(1, 0, 0);
    N.addScaledVector(t, -N.dot(t)); if (N.lengthSq() < 1e-6) N.set(.3, .5, .8).addScaledVector(t, -t.dot(V(.3, .5, .8)));
    N.normalize(); B.crossVectors(t, N);
    if (i) len += pts[i].distanceTo(pts[i - 1]);
    const r = typeof rad === 'function' ? rad(i / (n - 1)) : rad;
    const c = col ? (typeof col === 'function' ? col(i / (n - 1)) : col) : null;
    for (let j = 0; j <= nr; j++) {
      const a = j / nr * Math.PI * 2;
      tmp.copy(N).multiplyScalar(Math.cos(a)).addScaledVector(B, Math.sin(a));
      pos[3 * k] = pts[i].x + tmp.x * r; pos[3 * k + 1] = pts[i].y + tmp.y * r; pos[3 * k + 2] = pts[i].z + tmp.z * r;
      nor[3 * k] = tmp.x; nor[3 * k + 1] = tmp.y; nor[3 * k + 2] = tmp.z;
      uv[2 * k] = len; uv[2 * k + 1] = j / nr;
      if (cc) { cc[3 * k] = c.r; cc[3 * k + 1] = c.g; cc[3 * k + 2] = c.b; }
      k++;
    }
  }
  if (out) { out.uv.set(uv); return null; }
  const idx = [];
  for (let i = 0; i < n - 1; i++) for (let j = 0; j < nr; j++) {
    const a = i * (nr + 1) + j, b = a + 1, c = a + nr + 1, d = c + 1; idx.push(a, b, c, b, d, c);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); if (cc) g.setAttribute('color', new THREE.BufferAttribute(cc, 3));
  g.setIndex(idx); return g;
}
const curve = (arr, n) => new THREE.CatmullRomCurve3(arr.map(a => V(...a))).getPoints(n);
function tint(g, c) {
  const n = g.attributes.position.count, a = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) { a[3 * i] = c.r; a[3 * i + 1] = c.g; a[3 * i + 2] = c.b; }
  g.setAttribute('color', new THREE.BufferAttribute(a, 3)); return g;
}
function ball(x, y, z, r, c, det = 3, sx = 1, sy = 1, sz = 1) {
  const g = new THREE.SphereGeometry(r, 8 * det, 6 * det); g.scale(sx, sy, sz); g.translate(x, y, z); return tint(g, c);
}

// ---------- scene
export function createWorld(canvas, W, HH) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(1); renderer.setSize(W, HH, false);
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.toneMapping = THREE.NoToneMapping; renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
  const scene = new THREE.Scene(); const cam = new THREE.PerspectiveCamera(42, W / HH, .05, 80);

  // softbox studio for reflections
  { const es = new THREE.Scene();
    es.add(new THREE.Mesh(new THREE.SphereGeometry(20, 16, 12), new THREE.MeshBasicMaterial({ color: lin('#0b1a19'), side: THREE.BackSide })));
    const box = (c, i, x, y, z, w, h) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: lin(c).multiplyScalar(i), side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); es.add(m); };
    box('#fff1e0', 9, -6, 8, 7, 5, 5); box('#bff5ea', 7, 9, 4, -4, 3, 9); box('#ffd9bd', 3, 8, -2, 7, 2, 8); box('#e6fff8', 5, 0, 11, -3, 9, 2); box('#ff9a78', 1.4, -9, -5, 3, 6, 4);
    const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(es, .03).texture; scene.environmentIntensity = .5; }

  const key = new THREE.DirectionalLight('#ffeedd', 3.1); key.position.set(-4.5, 7.5, 6.5); key.target.position.set(0, -1, -2);
  key.castShadow = true; key.shadow.mapSize.set(2048, 2048);
  Object.assign(key.shadow.camera, { left: -6, right: 6, top: 6, bottom: -6, near: 1, far: 26 }); key.shadow.bias = -.0006; key.shadow.normalBias = .03; key.shadow.radius = 3;
  const rim = new THREE.DirectionalLight('#7ff0dc', 3.0); rim.position.set(6, 5, -9);
  const fill = new THREE.DirectionalLight('#ff9d80', .55); fill.position.set(5, -3, 7);
  scene.add(key, key.target, rim, fill);
  const healLight = new THREE.PointLight('#ffb24a', 0, 5, 1.6); scene.add(healLight);

  // backdrop: surgical-drape green falling to near black
  const bg = new THREE.Mesh(new THREE.SphereGeometry(40, 32, 20), new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, uniforms: { uTime: U.uTime },
    vertexShader: 'varying vec3 d;void main(){d=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: `varying vec3 d;void main(){float g=exp(-pow(length(d.xy-vec2(.12,.06))/.55,2.));vec3 c=mix(vec3(.0025,.0065,.0065),vec3(.018,.085,.075),g);c+=vec3(.05,.016,.008)*exp(-pow(length(d.xy-vec2(-.35,-.35))/.4,2.));gl_FragColor=vec4(c,1.);}` }));
  scene.add(bg);

  // ----- tissue block
  const eps = .0006, geos = [];
  for (const s of [-1, 1]) {
    const xf = u => s * (eps + (X - eps) * Math.pow(u, 1.7));
    geos.push(grid(80, 150, (u, v) => [xf(u), -H * Math.pow(v, 1.35), 0], [0, 0, 1]));
    geos.push(grid(80, 150, (u, v) => [xf(u), 0, -Z * v], [0, 1, 0]));
    geos.push(grid(60, 150, (u, v) => [s * eps, -WD * Math.pow(u, 1.3), -6.3 * v], [-s, 0, 0]));
    geos.push(grid(60, 60, (u, v) => [s * X, -H * Math.pow(u, 1.35), -Z * v], [s, 0, 0]));
  }
  const depthM = deformDepth();
  const addDef = (g, m, sh = true) => { const o = new THREE.Mesh(g, patch(m, false)); o.frustumCulled = false; o.castShadow = sh; o.receiveShadow = true; o.customDepthMaterial = depthM; scene.add(o); return o; };
  const tis = new THREE.Mesh(mergeGeometries(geos), patch(new THREE.MeshPhysicalMaterial({ clearcoat: .36, clearcoatRoughness: .3, envMapIntensity: .65 }), true));
  tis.castShadow = tis.receiveShadow = true; tis.frustumCulled = false; tis.customDepthMaterial = depthM; scene.add(tis);

  // ----- fat globules bulging from the cut face
  { const g = [], pts = [];
    for (let k = 0; k < 9000 && pts.length < 230; k++) {
      const x = rr(-X + .16, X - .16), y = rr(-4.22, -2.22), r = lerp(.13, .30, rnd() ** 1.4) * (pts.length < 60 ? 1.15 : .8);
      if (y + r > -2.08 - .1 * Math.sin(x * 2.1) || y - r < -4.32) continue;
      if (pts.some(p => Math.hypot(p[0] - x, p[1] - y) < (p[2] + r) * .88)) continue; pts.push([x, y, r]);
    }
    for (const [x, y, r] of pts) {
      const c = lin('#f2a63a').lerp(lin(rnd() < .5 ? '#ffd27a' : '#e0802c'), rnd() * .7);
      g.push(ball(x, y, -r * .35, r, c, r > .2 ? 3 : 2, rr(.95, 1.12), rr(.88, 1.02), .9));
    }
    addDef(mergeGeometries(g), new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: .26, clearcoat: 1, clearcoatRoughness: .12, emissive: '#c2560c', emissiveIntensity: .22, envMapIntensity: 1 })); }

  // ----- vessels, nerve, sweat gland, follicles, hair
  const red = lin('#c3182a'), blue = lin('#3a3f9e'), soft = [];
  const mainV = (y, a, ph) => Array.from({ length: 61 }, (_, i) => { const x = lerp(-X, X, i / 60); return V(x, y + a * Math.sin(x * 1.5 + ph), .10 + .03 * Math.sin(x * 3)); });
  const veinPts = mainV(-2.72, .13, 2.1), artPts = mainV(-2.42, .10, .4);
  soft.push(tube(veinPts, .085, 12, blue));
  for (const x0 of [-2.35, -1.75, -1.05, -.62, .55, 1.05, 1.85, 2.4]) { // capillary loops rising into the papillae
    for (const [dx, c, y0] of [[0, red, -2.4], [.10, blue, -2.7]]) {
      const top = -.42 - rnd() * .05; const j = rr(-.18, .18);
      soft.push(tube(curve([[x0 + dx + j, y0, .06], [x0 + dx * 1.3 - j, -1.75, .03], [x0 + dx + j * .6, -1.1, .035], [x0 + dx * .8, -.7, .03], [x0 + .05, top, .03]], 40), u => lerp(.034, .015, u), 7, c));
    }
    for (let b = 0; b < 3; b++) { const y = rr(-1.6, -.75), s = rnd() < .5 ? -1 : 1; soft.push(tube(curve([[x0, y, .03], [x0 + s * .14, y + .1, .03], [x0 + s * .26, y + rr(.14, .34), .02]], 14), u => lerp(.017, .006, u), 6, rnd() < .5 ? red : blue)); }
  }
  for (const [x0, len] of [[-1.42, 1.0], [2.12, .9]]) { // sweat gland: coil and duct
    const p = []; for (let i = 0; i <= 150; i++) { const u = i / 150, a = u * 26; p.push(V(x0 + (.13 + .05 * Math.sin(u * 9)) * Math.cos(a) , -1.82 + .13 * Math.sin(a * .77) + .05 * Math.cos(a * 1.7), .05 + .05 * Math.sin(a))); }
    soft.push(tube(p, .032, 7, lin('#e8a596')));
    const q = []; for (let i = 0; i <= 90; i++) { const u = i / 90; q.push(V(x0 + .035 * Math.sin(u * 30) * ss(.55, .9, u), lerp(-1.75, 0, u), .02)); } soft.push(tube(q, .022, 7, lin('#e8a596')));
  }
  soft.push(tube(curve([[-X, -3.2, .16], [-1.6, -3.05, .2], [-.3, -3.3, .2], [1.1, -3.08, .2], [X, -3.25, .16]], 60), .045, 9, lin('#f6e3a0')));
  soft.push(tube(curve([[1.1, -3.08, .2], [1.25, -2.4, .12], [1.18, -1.5, .05], [1.3, -.62, .03]], 40), u => lerp(.03, .01, u), 7, lin('#f6e3a0')));
  const hair = lin('#1a0d09');
  const lean = (x, z, L, a) => { const p = []; for (let i = 0; i <= 12; i++) { const u = i / 12; p.push(V(x + Math.cos(a) * L * .75 * u * u, L * u * (1 - .22 * u), z + Math.sin(a) * L * .75 * u * u)); } return p; };
  const hairs = [];
  for (const [x, L] of [[-2.05, 1.25], [.82, 1.05], [-.98, 1.0], [2.42, 1.15]]) { // sliced follicles on the cut face
    soft.push(tube(curve([[x - .24, -1.62, .02], [x - .18, -1.1, .02], [x - .07, -.4, .02], [x, .02, .01]], 34), u => lerp(.105, .055, u), 12, u => lin('#a9483f').lerp(lin('#d99a7d'), u)));
    soft.push(ball(x - .255, -1.70, .03, .15, lin('#8d2f35'), 3, 1, 1.15, .8), ball(x - .25, -1.74, .13, .06, lin('#e2656a'), 2));
    hairs.push(tube(curve([[x - .245, -1.62, .10], [x - .185, -1.1, .115], [x - .07, -.4, .08], [x, .04, .05], [x + .16, L * .5, .05], [x + .48, L * .92, .02]], 50), u => lerp(.034, .005, u ** 2), 8, hair));
  }
  for (let k = 0; k < 190; k++) {
    const x = rr(-X + .1, X - .1), z = rr(-Z + .1, -.12); if (Math.abs(x) < .16) continue;
    const an = rr(-.9, .5);
    hairs.push(tube(lean(x, z, rr(.35, .95), x < 0 && x > -1 ? Math.PI - an : an), u => lerp(.015, .002, u), 5, hair));
  }
  addDef(mergeGeometries(soft), new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: .32, clearcoat: .9, clearcoatRoughness: .15, emissive: '#5a0d10', emissiveIntensity: .25 }));
  addDef(mergeGeometries(hairs), new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: .38, sheen: .6, sheenColor: '#c98555', side: THREE.DoubleSide }));
  // glassy artery with red cells running through it
  const art = addDef(tube(artPts, .135, 16), new THREE.MeshPhysicalMaterial({ color: '#ff3b3f', transparent: true, opacity: .34, roughness: .08, clearcoat: 1, depthWrite: false, emissive: '#7a0a10', emissiveIntensity: .5 }), false); art.renderOrder = 3;
  const discG = new THREE.SphereGeometry(.062, 16, 10); { const p = discG.attributes.position; for (let i = 0; i < p.count; i++) { const r = Math.hypot(p.getX(i), p.getZ(i)) / .062; p.setY(i, p.getY(i) * (.22 + .28 * r * r)); } discG.computeVertexNormals(); }
  const NR = 64, rbc = new THREE.InstancedMesh(discG, new THREE.MeshPhysicalMaterial({ color: '#d3101c', roughness: .3, clearcoat: .8, emissive: '#a00810', emissiveIntensity: .7 }), NR);
  rbc.frustumCulled = false; scene.add(rbc); const artC = new THREE.CatmullRomCurve3(artPts);
  const rb = Array.from({ length: NR }, () => [rnd(), rr(0, 6.28), rr(0, .062), rr(.7, 1.3), rr(-2, 2)]);

  // ----- needle: a real 3/8-ish swaged curved needle, built around the ring centre with its tip at angle 0
  const steel = new THREE.MeshPhysicalMaterial({ color: '#dfe7e8', metalness: 1, roughness: .13, envMapIntensity: 2.6 });
  const NL = 2.15, needle = new THREE.Group();
  { const p = []; for (let i = 0; i <= 90; i++) { const a = -NL * (1 - i / 90); p.push(V(-RING_R * Math.cos(a), -RING_R * Math.sin(a), 0)); }
    const m = new THREE.Mesh(tube(p, u => .072 * (u > .72 ? Math.pow(1 - (u - .72) / .28, .75) : 1) * (u < .05 ? .9 : 1) + .001, 20), steel); m.castShadow = true; needle.add(m); }
  scene.add(needle);

  // ----- threads
  const SEG = 260, NRAD = 10;
  const threadM = new THREE.MeshPhysicalMaterial({ color: '#1c6dff', roughness: .3, clearcoat: .7, sheen: 1, sheenColor: '#8fc6ff', emissive: '#0a46ff', emissiveIntensity: .55 });
  threadM.onBeforeCompile = sh => {
    sh.vertexShader = 'varying vec2 vT;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvT=uv;');
    sh.fragmentShader = 'varying vec2 vT;\n' + sh.fragmentShader.replace('#include <color_fragment>', `
      float br=sin(vT.x*46.+vT.y*12.566)*.5+.5; float br2=sin(vT.x*46.-vT.y*12.566)*.5+.5; float bd=max(br,br2);
      diffuseColor.rgb*=mix(.35,1.25,smoothstep(.3,1.,bd));`);
  };
  const mkThread = () => { const dummy = Array.from({ length: SEG + 1 }, (_, i) => V(i * .01, 0, 0)); const g = tube(dummy, .05, NRAD); const m = new THREE.Mesh(g, threadM); m.frustumCulled = false; m.castShadow = m.receiveShadow = true; scene.add(m); return m; };
  const setThread = (m, pts, r) => { const a = m.geometry.attributes; tube(pts, r, NRAD, null, { pos: a.position.array, nor: a.normal.array, uv: a.uv.array }); a.position.needsUpdate = a.normal.needsUpdate = a.uv.needsUpdate = true; };
  // ring point: phi 0 = left entry, pi/2 = deepest, pi = right exit, 3pi/2 = top
  const ringPt = (phi, z, k, zUnder) => {
    const rx = Math.abs(DJ(ENTRY, 0, z).x - DJ(-ENTRY, 0, z).x) / 2, cx = (DJ(ENTRY, 0, z).x + DJ(-ENTRY, 0, z).x) / 2;
    const c = Math.cos(phi), s = Math.sin(phi);
    if (s >= 0) return V(cx - rx * c, RING_Y - RING_R * s * lerp(1, .93, k), zUnder);
    const xx = cx - rx * c, flat = DJ(-c * ENTRY, 0, z).y + .035 + .06 * Math.pow(-s, .5);
    return V(xx, lerp(RING_Y - RING_R * s, flat, k), zUnder);
  };
  const threads = [0, -1.35, -2.57, -3.79, -5.01].map((z, i) => ({ z, zu: i ? z : .055, m: mkThread(), knot: null, i }));
  for (const th of threads) { // square knot: two interlocked small loops and cut tails
    const g = []; const L = (rx, ry, ph, tilt) => tube(Array.from({ length: 41 }, (_, i) => { const a = i / 40 * 6.2832; return V(rx * Math.cos(a), ry * Math.sin(a) * Math.cos(tilt) + .02, ry * Math.sin(a) * Math.sin(tilt) + .03 * Math.sin(2 * a + ph)); }), .046, 9);
    g.push(L(.11, .085, 0, .5), L(.085, .11, 1.6, 2.1), L(.10, .07, .6, 1.2));
    for (const s of [-1, 1]) g.push(tube(curve([[0, .05, 0], [-.12, .16, s * .08], [-.25, .33, s * .2], [-.30, .52, s * .27]], 20), .042, 9));
    th.knot = new THREE.Mesh(mergeGeometries(g), threadM); th.knot.castShadow = true; scene.add(th.knot);
  }

  // ----- healing: collagen strands bridge the seam, laid by fibroblasts
  const healG = [], NS = 260;
  for (let k = 0; k < NS; k++) {
    const y = -.12 - 1.98 * ((k + rnd()) / NS), w = lerp(.22, .95, rnd() ** 1.6), dy = rr(-.42, .42), s = rnd() < .5 ? -1 : 1, z = rr(.03, .17), wv = rr(3, 8), am = rr(.02, .07), ph = rr(0, 6);
    const p = []; for (let i = 0; i <= 26; i++) { const u = i / 26, x = s * lerp(-w, w, u); p.push(V(x, y + dy * (u - .5) + am * Math.sin(u * wv + ph), .01 + z * Math.sin(Math.PI * u))); }
    const R0 = rr(.0075, .0095) * (k % 6 ? 1 : 1.8), rad = u => R0 * (.25 + .75 * Math.sin(Math.PI * u));
    const g = tube(p, rad, 6), n = g.attributes.position.count, a = new Float32Array(n * 3);
    const st = clamp(.05 + .62 * rnd() * .6 + .3 * Math.abs(y + 1.9) / 2);
    for (let i = 0; i < n; i++) { const u = Math.floor(i / 7) / 26; a[3 * i] = u; a[3 * i + 1] = st; a[3 * i + 2] = rad(u); } g.setAttribute('aG', new THREE.BufferAttribute(a, 3)); healG.push(g);
  }
  const healM = new THREE.MeshPhysicalMaterial({ color: '#e88a35', roughness: .35, clearcoat: .6, emissive: '#ff8a1e', emissiveIntensity: 1 });
  const uGlow = { value: 1 };
  healM.onBeforeCompile = sh => {
    sh.uniforms.uHeal = U.uHeal; sh.uniforms.uGlow = uGlow;
    sh.vertexShader = 'attribute vec3 aG;varying vec2 vG;uniform float uHeal;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvG=aG.xy;transformed-=normal*aG.z*(1.-sqrt(clamp(((uHeal-aG.y)/.30-aG.x)/.16,0.,1.)));');
    sh.fragmentShader = 'uniform float uHeal,uGlow;varying vec2 vG;\n' + sh.fragmentShader.replace('#include <emissivemap_fragment>', `
      float head=(uHeal-vG.y)/.30; if(vG.x>head) discard;
      totalEmissiveRadiance*=uGlow*(.10+1.7*exp(-(head-vG.x)*8.));`);
  };
  const heal = new THREE.Mesh(mergeGeometries(healG), healM); heal.frustumCulled = false; scene.add(heal);
  // fibroblasts: spindle cells with fine arms
  const cellM = new THREE.MeshPhysicalMaterial({ color: '#58d9c1', transparent: true, opacity: .5, roughness: .12, clearcoat: 1, emissive: '#1fae96', emissiveIntensity: .24, depthWrite: false });
  cellM.onBeforeCompile = sh => { sh.fragmentShader = sh.fragmentShader.replace('#include <emissivemap_fragment>', 'float fr=pow(1.-abs(dot(normal,normalize(vViewPosition))),2.);totalEmissiveRadiance*=.5+5.*fr;diffuseColor.a=mix(.30,.95,fr);'); };
  const cells = Array.from({ length: 9 }, (_, k) => {
    const g = new THREE.IcosahedronGeometry(1, 24), p = g.attributes.position, d = V();
    const sp = [V(1, .1, .1), V(-1, .05, .1), V(.75, .6, .2), V(-.7, -.6, .15), V(.5, -.75, .3), V(-.45, .8, .2)].map(v => v.add(V(rr(-.2, .2), rr(-.2, .2), rr(-.1, .1))).normalize());
    for (let i = 0; i < p.count; i++) { d.fromBufferAttribute(p, i).normalize(); let r = .5; sp.forEach((q, j) => { const c = Math.max(0, d.dot(q)); r += (j < 2 ? 1.0 * Math.pow(c, 12) + .5 * Math.pow(c, 70) : .32 * Math.pow(c, 26)); }); p.setXYZ(i, d.x * r * 1.25, d.y * r * .72, d.z * r * .5); }
    g.computeVertexNormals();
    const grp = new THREE.Group(), body = new THREE.Mesh(g, cellM); body.renderOrder = 5;
    const nuc = new THREE.Mesh(new THREE.SphereGeometry(.27, 20, 14), new THREE.MeshPhysicalMaterial({ color: '#0d8f7d', roughness: .4, emissive: '#1fe0bd', emissiveIntensity: .45 })); nuc.scale.set(1.3, .8, .6);
    grp.add(nuc, body); scene.add(grp);
    return { grp, s: k % 2 ? 1 : -1, y: -.25 - 1.7 * (k + .5) / 9 + rr(-.05, .05), sc: rr(.085, .125), ph: rr(0, 6), d: rr(0, .18) };
  });

  // ----- dust
  const NP = 420, dg = new THREE.BufferGeometry(), dp = new Float32Array(NP * 3), dsd = new Float32Array(NP);
  for (let i = 0; i < NP; i++) { dp[3 * i] = rr(-7, 7); dp[3 * i + 1] = rr(-6, 6); dp[3 * i + 2] = rr(-10, 7); dsd[i] = rnd(); }
  dg.setAttribute('position', new THREE.BufferAttribute(dp, 3)); dg.setAttribute('aS', new THREE.BufferAttribute(dsd, 1));
  const uPx = { value: HH / 1920 };
  const dust = new THREE.Points(dg, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uTime: U.uTime, uPx },
    vertexShader: 'attribute float aS;uniform float uTime,uPx;varying float a;void main(){vec3 p=position;p.y+=.25*sin(uTime*.4+aS*40.);p.x+=.3*sin(uTime*.3+aS*90.);vec4 m=modelViewMatrix*vec4(p,1.);gl_Position=projectionMatrix*m;gl_PointSize=uPx*(18.+30.*aS)/max(-m.z,.6);a=(.25+.75*aS)*smoothstep(.8,2.5,-m.z);}',
    fragmentShader: 'varying float a;void main(){float r=length(gl_PointCoord-.5);gl_FragColor=vec4(vec3(1.,.86,.7)*a*.5*smoothstep(.5,.05,r),1.);}' }));
  dust.frustumCulled = false; scene.add(dust);

  // ---------- post: MSAA HDR -> depth of field -> bloom -> grade
  const rt = new THREE.WebGLRenderTarget(W, HH, { type: THREE.HalfFloatType, samples: 4, depthTexture: new THREE.DepthTexture(W, HH, THREE.UnsignedIntType) });
  const rt2 = new THREE.WebGLRenderTarget(W, HH, { type: THREE.HalfFloatType, depthBuffer: false });
  const vs = 'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}';
  const dof = new FullScreenQuad(new THREE.ShaderMaterial({ vertexShader: vs, uniforms: { t: { value: rt.texture }, d: { value: rt.depthTexture }, foc: { value: 5 }, ap: { value: 1 }, res: { value: new THREE.Vector2(W, HH) }, nf: { value: new THREE.Vector2(.05, 80) } },
    fragmentShader: `varying vec2 vUv;uniform sampler2D t,d;uniform float foc,ap;uniform vec2 res,nf;
    float lz(vec2 u){float z=texture2D(d,u).x*2.-1.;return 2.*nf.x*nf.y/(nf.y+nf.x-z*(nf.y-nf.x));}
    float coc(float z){return clamp(abs(z-foc)/z*ap,0.,1.)*res.y*.016;}
    void main(){float z=lz(vUv),c=coc(z);vec3 a=texture2D(t,vUv).rgb;float w=1.;float mx=res.y*.016;
      float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.2832;
      for(int i=1;i<40;i++){float r=sqrt(float(i)/40.);float th=float(i)*2.39996+j*.35;vec2 o=vec2(cos(th),sin(th))*r*mx;vec2 u=vUv+o/res;
        float zs=lz(u),cs=coc(zs);if(zs>z)cs=min(cs,c*1.0);float k=smoothstep(r*mx-1.5,r*mx+1.5,max(cs,0.));vec3 s=min(texture2D(t,u).rgb,vec3(9.));a+=s*k;w+=k;}
      gl_FragColor=vec4(a/w,1.);}` }));
  const bloom = new UnrealBloomPass(new THREE.Vector2(W, HH), .34, .72, .95);
  const grade = new FullScreenQuad(new THREE.ShaderMaterial({ vertexShader: vs, uniforms: { t: { value: rt2.texture }, uTime: U.uTime, res: { value: new THREE.Vector2(W, HH) }, ex: { value: 1 }, fade: { value: 1 }, flash: { value: 0 } },
    fragmentShader: `varying vec2 vUv;uniform sampler2D t;uniform float uTime,ex,fade,flash;uniform vec2 res;
    vec3 aces(vec3 x){const mat3 a=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777);const mat3 b=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602);x=a*x;x=(x*(x+.0245786)-.000090537)/(x*(.983729*x+.432951)+.238081);return clamp(b*x,0.,1.);}
    void main(){vec2 c=vUv-.5;float r2=dot(c,c);vec2 o=c*r2*.010;
      vec3 x=vec3(texture2D(t,vUv-o).r,texture2D(t,vUv).g,texture2D(t,vUv+o).b);
      x*=ex*(1.+flash);x*=mix(1.,.30,smoothstep(.12,.52,r2));x=aces(x*1.35);
      x=pow(x,vec3(1./2.2));x=mix(x,x*x*(3.-2.*x),.30);
      float l=dot(x,vec3(.3,.6,.1));x=mix(vec3(l),x,1.08);x+=vec3(-.006,.006,.006)*(1.-l);
      float g=fract(sin(dot(gl_FragCoord.xy+fract(uTime)*317.,vec2(12.9898,78.233)))*43758.5453)-.5;x+=g*.030*(1.-l*.6);
      gl_FragColor=vec4(x*fade,1.);}` }));

  // ---------- camera: one take
  const KEYS = [ // t, pos, target, fov, focus distance offset from target, aperture
    [0.0, [1.5, 4.3, 3.0], [.05, -.35, -1.75], 47, -.2, .5],
    [1.7, [.75, 1.55, 3.3], [0, -.60, -1.1], 46, -.3, .6],
    [3.2, [1.5, .35, 9.3], [0, -1.65, 0], 44, 0, .35],
    [4.6, [.5, -.15, 9.6], [0, -1.6, 0], 43, 0, .32],
    [5.5, [-2.3, .75, 7.3], [-.30, -.62, 0], 44, 0, .5],
    [7.0, [.9, -.35, 7.0], [.22, -.75, 0], 44, 0, .5],
    [8.2, [2.6, 1.7, 8.4], [0, .05, 0], 46, 0, .45],
    [9.3, [2.3, 3.6, 7.6], [0, -.35, -.9], 46, 0, .45],
    [10.4, [1.2, 3.7, 6.9], [0, -.5, -1.3], 47, 0, .45],
    [11.5, [.55, -.55, 3.6], [0, -.95, 0], 40, -.05, .5],
    [12.8, [-.35, -1.0, 3.0], [0, -1.0, 0], 40, -.05, .5],
    [14.7, [-2.9, 3.7, 9.6], [0, -1.1, -1.2], 43, -.4, .4],
    [16.3, [1.0, 4.3, 5.9], [0, -.35, -1.75], 46, -.2, .45],
    [18.6, [1.25, 3.7, 4.7], [0, -.2, -1.75], 45, -.2, .5],
    [22.0, [-.55, 3.25, 4.1], [0, -.15, -1.9], 44, -.2, .55],
  ];
  const spl = (() => { // monotone-ish cubic hermite over uneven keys
    const f = KEYS.map(k => [...k[1], ...k[2], k[3], k[4], k[5]]), t = KEYS.map(k => k[0]), n = t.length, m = f.map((_, i) => f[0].map((__, c) => {
      if (i === 0 || i === n - 1) return 0; const a = (f[i][c] - f[i - 1][c]) / (t[i] - t[i - 1]), b = (f[i + 1][c] - f[i][c]) / (t[i + 1] - t[i]); return a * b <= 0 ? 0 : 2 * a * b / (a + b); }));
    for (let c = 0; c < 9; c++) m[0][c] = (f[1][c] - f[0][c]) / (t[1] - t[0]);
    return x => { let i = 0; while (i < n - 2 && x > t[i + 1]) i++; const h = t[i + 1] - t[i], s = clamp((x - t[i]) / h), s2 = s * s, s3 = s2 * s;
      return f[0].map((_, c) => f[i][c] * (2 * s3 - 3 * s2 + 1) + m[i][c] * h * (s3 - 2 * s2 + s) + f[i + 1][c] * (3 * s2 - 2 * s3) + m[i + 1][c] * h * (s3 - s2)); };
  })();

  const M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), Sc = V(1, 1, 1), eu = new THREE.Euler();
  function update(t) {
    U.uTime.value = t;
    const pulse = .015 * Math.sin(t * 7.2);
    U.uGap.value = .80 + pulse * (1 - ss(8, 9, t));
    U.uClose.value = lerp(0, 1, s5(T.tight[0], T.tight[1], t));
    U.uHeal.value = clamp((t - T.heal[0]) / (T.heal[1] - T.heal[0])) * 1.0;
    U.uScar.value = ss(10, 10.5, t);

    // needle head angle
    const head = t < T.needleOut ? lerp(-1.15, Math.PI + .12, s5(T.needleIn - .55, T.needleOut, t)) : lerp(Math.PI + .12, Math.PI * 1.5 + .25, ss(T.needleOut, T.needleTop, t));
    const fly = clamp((t - T.needleTop) / .32), fly2 = fly * fly;
    needle.visible = t > 4.3 && fly < 1;
    const inn = 1 - s5(4.3, 5.1, t); // glides in
    needle.rotation.z = head; needle.position.set(-1.5 * inn - 7.5 * fly2, RING_Y + 1.6 * inn + 3.2 * fly2, .055 + 1.0 * inn + 2.0 * fly2);
    U.uHead.value = t < 4.6 ? -1 : (t < T.needleTop ? head : 6.6);
    U.uRingX.value = Math.abs(DJ(ENTRY, 0, 0).x);

    for (const th of threads) {
      const { z, zu, i } = th; const main = i === 0; const r1 = s5(15.0 + .16 * i, 15.6 + .16 * i, t), r2 = clamp((t - 15.45 - .16 * i) / .5);
      const t0 = main ? T.tight[0] : T.tight[0] + .05 + .26 * i, k = main ? s5(t0, t0 + .75, t) : s5(t0, t0 + .5, t);
      const draw = main ? 1 : ss(t0 - .55, t0 + .05, t);
      const vis = (main ? t > 4.3 : draw > .001) && r1 < .97; th.m.visible = vis;
      const kn = clamp((t - (t0 + (main ? .55 : .38))) / .32); th.knot.visible = kn > 0 && r2 < 1;
      if (kn > 0) { const p = ringPt(0, z, 1, zu), q = ringPt(Math.PI * 2 - .22, z, 1, zu); th.knot.position.copy(q).add(V(-.02, .035, main ? .02 : 0)); th.knot.scale.setScalar(Math.max(.001, outBack(kn))); th.knot.rotation.y = i * .7 + (1 - kn) * 2 + r2 * 3; th.knot.position.y += 4.5 * r2 * r2; th.knot.position.x += .8 * r2 * r2; }
      if (!vis) continue;
      const pts = [];
      if (main) {
        // from the needle's tail back through the tissue to the entry, then a long free tail
        const close = ss(T.needleTop + .2, T.tight[0] + .1, t);
        const tipPhi = lerp(head - NL * 1.0, Math.PI * 2, close), LT = lerp(6.5, .02, ss(T.needleTop + .2, T.tight[0] + .25, t));
        const nI = Math.round(SEG * .72);
        const st = Math.max(tipPhi, -1.2), e0 = lerp(Math.min(0, st), st, r1);
        const off = V(needle.position.x, needle.position.y - RING_Y, needle.position.z - .055).multiplyScalar(t < T.needleTop - .12 ? 1 : 0);
        for (let j = 0; j <= nI; j++) { const phi = lerp(st, e0, j / nI); const p = ringPt(phi, z, k, zu); if (phi < 0) p.y = RING_Y - RING_R * Math.sin(phi); p.addScaledVector(off, 1); pts.push(p); }
        const a = pts[nI].clone(), ang = Math.max(0, -e0);
        const dir = V(-Math.sin(-ang) * 0 - .1 - Math.sin(ang) * -.75, 1, .05).normalize();
        for (let j = 1; j <= SEG - nI; j++) { const u = j / (SEG - nI) * LT; pts.push(V(a.x + dir.x * u - .16 * u * u * .55 + .10 * Math.sin(u * 1.7 - t * 2.4) * Math.min(1, u * .8), a.y + dir.y * u - .035 * u * u, a.z + .12 * u + .12 * Math.sin(u * 1.3 + t * 1.7) * Math.min(1, u * .8))); }
      } else for (let j = 0; j <= SEG; j++) pts.push(ringPt(lerp(Math.PI * (.8 + 1.0 * r1), Math.PI * .8 + (Math.PI * 1.4) * draw, j / SEG), z, k, zu));
      setThread(th.m, pts, .05);
    }

    for (let i = 0; i < NR; i++) { const [o, a, r, sp, sp2] = rb[i], beat = t + .06 * Math.sin(t * 7.2), u = (o + beat * .075 * sp) % 1, p = artC.getPointAt(u); eu.set(a + t * sp2, a * 2, a + t * sp2 * .7); M4.compose(V(p.x, p.y + Math.sin(a) * r, p.z + Math.cos(a) * r), Q.setFromEuler(eu), Sc); rbc.setMatrixAt(i, M4); } rbc.instanceMatrix.needsUpdate = true;

    heal.visible = t > T.heal[0]; heal.position.z = -.15 * ss(13.1, 14.5, t); const glow = lerp(1, .16, ss(13.3, 14.6, t)); uGlow.value = glow;
    healLight.position.set(0, lerp(-1.9, -.5, U.uHeal.value), .9); healLight.intensity = 1.5 * ss(T.heal[0], T.heal[0] + .5, t) * lerp(1, .12, ss(13.2, 14.4, t));
    for (const c of cells) {
      const k = ss(T.heal[0] - .55 + c.d, T.heal[0] + 1.5 + c.d, t), v = ss(T.heal[0] - .6, T.heal[0] - .1, t) * (1 - ss(13.3, 13.9, t)); c.grp.visible = v > .001;
      c.grp.position.set(c.s * lerp(1.25, .05 + .22 * (c.ph / 6), k), c.y + .06 * Math.sin(t * 1.6 + c.ph), .26 + .05 * Math.sin(t * 1.3 + c.ph));
      const sq = 1 + .13 * Math.sin(t * 4.2 + c.ph); c.grp.scale.set(c.sc * sq * v, c.sc / sq * v, c.sc * v); c.grp.rotation.z = .3 * Math.sin(t * .9 + c.ph) + c.ph * .2;
    }

    const c = spl(t); const dr = .012;
    cam.position.set(c[0] + dr * Math.sin(t * 1.9), c[1] + dr * Math.sin(t * 2.6 + 1), c[2]); cam.fov = c[6];
    const tg = V(c[3], c[4], c[5]); cam.up.set(.03 * Math.sin(t * .7), 1, 0); cam.lookAt(tg);
    cam.setViewOffset(W, HH, 0, HH * .085, W, HH); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    dof.material.uniforms.foc.value = cam.position.distanceTo(tg) + c[7]; dof.material.uniforms.ap.value = c[8];
    grade.material.uniforms.ex.value = lerp(1.25, 1, ss(0, .6, t));
    grade.material.uniforms.flash.value = .28 * Math.exp(-Math.pow((t - (T.tight[0] + .72)) / .09, 2)) + .22 * Math.exp(-Math.pow((t - T.needleTop - .03) / .045, 2));
    grade.material.uniforms.fade.value = 1;
  }
  const _v = V();
  return {
    render(t) {
      update(t);
      renderer.setRenderTarget(rt); renderer.clear(); renderer.render(scene, cam);
      renderer.setRenderTarget(rt2); dof.render(renderer);
      bloom.render(renderer, null, rt2, 0, false);
      renderer.setRenderTarget(null); grade.render(renderer);
      const gl = renderer.getContext(); gl.finish();
    },
    project(x, y, z) { _v.copy(DJ(x, y, z)); _v.project(cam); return [(_v.x * .5 + .5) * W, (-_v.y * .5 + .5) * HH]; },
  };
}
