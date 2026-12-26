// KLCC world. 1 unit = 10 m. Pure function of (shot, p): render(shot index, local progress 0..1).
import * as THREE from "three";
import { EffectComposer } from "./lib/jsm/postprocessing/EffectComposer.js";
import { RenderPass } from "./lib/jsm/postprocessing/RenderPass.js";
import { ShaderPass } from "./lib/jsm/postprocessing/ShaderPass.js";
import { UnrealBloomPass } from "./lib/jsm/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "./lib/jsm/postprocessing/OutputPass.js";
import { SHOTS } from "./shots.js";

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const TAU = Math.PI * 2;
let seed = 7; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const mix = (a, b, k) => a + (b - a) * k;
const ease = (k) => { k = clamp(k); return k * k * (3 - 2 * k); };

// ---- tower profile ----
export const N = 88, FH = 0.425, R = 2.3, DX = 5;          // floors, floor height, radius, half spacing
const radAt = (f) => f < 60 ? 1 : f < 72 ? 0.89 : f < 82 ? 0.77 : f < 85 ? 0.6 : 0.42;
const HT = 45.2;
function starRadius(a) {                                    // 8-point star with small round lobes between the points
  const sq = (o) => { let d = ((a + o) % (TAU / 4) + TAU / 4) % (TAU / 4) - TAU / 8; return Math.cos(TAU / 8) / Math.cos(d); };
  let r = Math.max(sq(0), sq(TAU / 8));
  const dl = ((a % (TAU / 8)) + TAU / 8) % (TAU / 8) - TAU / 16; const d0 = 0.765, rc = 0.15;
  const s = rc * rc - d0 * d0 * Math.sin(dl) ** 2; if (s > 0) r = Math.max(r, d0 * Math.cos(dl) + Math.sqrt(s));
  return r;
}
function starGeo(h, seg = 96) {
  const s = new THREE.Shape(); for (let i = 0; i < seg; i++) { const a = i / seg * TAU, r = starRadius(a) * R; i ? s.lineTo(Math.cos(a) * r, Math.sin(a) * r) : s.moveTo(Math.cos(a) * r, Math.sin(a) * r); }
  const g = new THREE.ExtrudeGeometry(s, { depth: h, bevelEnabled: false }); g.rotateX(-Math.PI / 2); return g;
}
function canvasTex(w, h, fn, rep) { const c = document.createElement("canvas"); c.width = w; c.height = h; fn(c.getContext("2d"), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; if (rep) t.repeat.set(...rep); t.anisotropy = 8; return t; }
const NOISE = `float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm(vec3 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*n3(p);p=p*2.03+7.1;a*=.5;}return s;}`;

export function createWorld(canvas, W, H, opt = {}) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(W, H, false);
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.92;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  const scene = new THREE.Scene(); const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 900);
  const pm = new THREE.PMREMGenerator(renderer); scene.environmentIntensity = 0.6;
  scene.fog = new THREE.Fog(0xbfd3e6, 60, 420);
  const sunDir = V(-0.55, 0.62, 0.56).normalize();
  const sun = new THREE.DirectionalLight(0xffe6c2, 3.1); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.03; scene.add(sun, sun.target);
  const hemi = new THREE.HemisphereLight(0xbcd8ff, 0x8a7a5c, 0.95); scene.add(hemi);

  // ---- sky ----
  const skyU = { sun: { value: sunDir }, mood: { value: 0 }, time: { value: 0 } };
  const sky = new THREE.Mesh(new THREE.SphereGeometry(700, 48, 32), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: skyU,
    vertexShader: `varying vec3 d;void main(){d=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader: `varying vec3 d;uniform vec3 sun;uniform float mood,time;${NOISE}
    void main(){vec3 v=normalize(d);float y=max(v.y,0.);
      vec3 c=mix(vec3(.60,.76,.93),vec3(.10,.30,.70),pow(y,.55));c=mix(c,mix(vec3(.42,.47,.54),vec3(.13,.17,.24),pow(y,.6)),mood);
      vec2 q=v.xz/(v.y+.16);float f=fbm(vec3(q*1.35+vec2(time*.02,0.),2.));float cl=smoothstep(.47-.1*mood,.68,f)*smoothstep(.015,.16,v.y);
      float sh=fbm(vec3(q*1.35+.10+vec2(time*.02,0.),2.));vec3 cc=mix(vec3(.62,.69,.80),vec3(1.12,1.08,1.02),clamp((f-sh)*4.+.62,0.,1.));cc=mix(cc,cc*.45,mood);
      c=mix(c,cc,cl*.94);c+=vec3(1.,.8,.5)*pow(max(dot(v,sun),0.),260.)*1.4*(1.-mood)+vec3(1.,.75,.45)*pow(max(dot(v,sun),0.),9.)*.12*(1.-mood);
      gl_FragColor=vec4(c,1.);}` })); sky.renderOrder = -1; scene.add(sky);
  { const es = new THREE.Scene(); es.add(new THREE.Mesh(sky.geometry, sky.material)); const gd = new THREE.Mesh(new THREE.CircleGeometry(650, 40).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0x8b9078, side: THREE.DoubleSide })); gd.position.y = -3; es.add(gd); scene.environment = pm.fromScene(es, 0, 0.1, 900).texture; }

  // ---- surface ----
  const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.85, ...o });
  const grassT = canvasTex(512, 512, (x, w, h) => { x.fillStyle = "#7f9a58"; x.fillRect(0, 0, w, h); for (let i = 0; i < 9000; i++) { x.fillStyle = `hsla(${80 + rnd() * 30},${30 + rnd() * 18}%,${32 + rnd() * 20}%,.5)`; const s = 1 + rnd() * 5; x.fillRect(rnd() * w, rnd() * h, s, s); } }, [70, 70]);
  const dirtT = canvasTex(1024, 1024, (x, w, h) => { x.fillStyle = "#a87a52"; x.fillRect(0, 0, w, h); for (let i = 0; i < 26000; i++) { x.fillStyle = `hsla(${22 + rnd() * 12},${28 + rnd() * 20}%,${34 + rnd() * 26}%,.35)`; const s = 1 + rnd() * 7; x.fillRect(rnd() * w, rnd() * h, s, s); } x.strokeStyle = "rgba(80,50,30,.35)"; x.lineWidth = 5; for (let i = 0; i < 26; i++) { x.beginPath(); const a = rnd() * w, b = rnd() * h; x.moveTo(a, b); x.bezierCurveTo(rnd() * w, b, a, rnd() * h, rnd() * w, rnd() * h); x.stroke(); } }, [1, 1]);
  const surf = new THREE.Group(); scene.add(surf);
  const grassM = std(0xffffff, { map: grassT }), dirtM = std(0xffffff, { map: dirtT, roughness: 1 }), plazaM = std(0xd9d2c4, { roughness: 0.7 });
  const mkPlane = (w, d, m, x, y, z) => { const g = new THREE.PlaneGeometry(w, d); g.rotateX(-Math.PI / 2); const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.receiveShadow = true; return o; };
  const back = mkPlane(900, 450, grassM, 0, 0, -225), front = mkPlane(900, 200, grassM, 0, 0, 100); surf.add(back, front);
  const dirtB = mkPlane(44, 15, dirtM, 0, 0.012, -7.5), dirtF = mkPlane(44, 34, dirtM, 0, 0.012, 17); surf.add(dirtB, dirtF);
  const plaza = mkPlane(44, 60, plazaM, 0, 0.02, 4); surf.add(plaza);

  // ---- city + hills + trees ----
  const winT = (hue) => canvasTex(128, 256, (x, w, h) => { x.fillStyle = `hsl(${hue},14%,70%)`; x.fillRect(0, 0, w, h); for (let r = 0; r < 16; r++) for (let c = 0; c < 8; c++) { x.fillStyle = `hsl(212,${20 + rnd() * 18}%,${26 + rnd() * 26}%)`; x.fillRect(c * 16 + 3, r * 16 + 4, 11, 9); } });
  const city = new THREE.Group(); scene.add(city); const mt = new THREE.Matrix4(), q0 = new THREE.Quaternion(), qy = new THREE.Quaternion();
  for (let k = 0; k < 5; k++) { const g = new THREE.BoxGeometry(1, 1, 1); g.translate(0, 0.5, 0); const im = new THREE.InstancedMesh(g, std(0xffffff, { map: winT([30, 210, 45, 200, 20][k]) }), 90); im.castShadow = false; im.receiveShadow = true;
    for (let i = 0; i < 90; i++) { const a = rnd() * Math.PI * 1.25 + Math.PI * 0.875, r = 42 + rnd() * 170; const x = Math.cos(a) * r * 1.15, z = Math.sin(a) * r - 4; const h = (1.5 + rnd() * rnd() * 10) * (r > 90 ? 1.25 : 1); mt.compose(V(x, 0, z), qy.setFromAxisAngle(V(0, 1, 0), rnd() * 0.5), V(2 + rnd() * 3.5, h, 2 + rnd() * 3)); im.setMatrixAt(i, mt); im.setColorAt(i, new THREE.Color().setHSL(rnd(), 0.08, 0.72 + rnd() * 0.25)); } city.add(im); }
  const hillG = new THREE.PlaneGeometry(900, 60, 160, 6); { const p = hillG.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), k = (p.getY(i) + 30) / 60; p.setY(i, k * (16 + 9 * Math.sin(x * 0.021) + 6 * Math.sin(x * 0.053 + 2) + 3 * Math.sin(x * 0.13))); } hillG.computeVertexNormals(); }
  for (const [z, c, s] of [[-250, 0x7f9bb0, 1], [-330, 0x9ab3c8, 1.9]]) { const m = new THREE.Mesh(hillG, new THREE.MeshBasicMaterial({ color: c, side: THREE.DoubleSide })); m.position.set(z * 0.3, 0, z); m.scale.y = s; city.add(m); }
  const TR = 420, treeM = std(0xffffff, { roughness: 1, flatShading: true }); const treeI = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), treeM, TR * 3); treeI.castShadow = treeI.receiveShadow = true; { let n = 0; for (let i = 0; i < TR; i++) { let x, z; do { x = (rnd() - 0.5) * 190; z = -14 - rnd() * 60; } while (Math.abs(x) < 22 && z > -13); const s = 0.45 + rnd() * 0.5; for (let j = 0; j < 3; j++) { mt.compose(V(x + (rnd() - 0.5) * s * 1.4, s * (0.7 + rnd() * 0.7), z + (rnd() - 0.5) * s), q0, V(s * (0.6 + rnd() * 0.4), s * (0.5 + rnd() * 0.4), s * (0.6 + rnd() * 0.4))); treeI.setMatrixAt(n, mt); treeI.setColorAt(n++, new THREE.Color().setHSL(0.25 + rnd() * 0.07, 0.42, 0.15 + rnd() * 0.10)); } } } city.add(treeI);

  const park = new THREE.Group(); scene.add(park); { const pool = new THREE.Mesh(new THREE.CircleGeometry(1, 64).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0x2f6f8f, metalness: 0.75, roughness: 0.08, envMapIntensity: 1.6 })); pool.scale.set(9, 1, 4.4); pool.position.set(0, 0.05, 15); park.add(pool); const rim = new THREE.Mesh(new THREE.RingGeometry(1, 1.07, 64).rotateX(-Math.PI / 2), std(0xf1ece0)); rim.scale.set(9, 1, 4.4); rim.position.set(0, 0.06, 15); rim.receiveShadow = true; park.add(rim);
    const pod = new THREE.Mesh(new THREE.BoxGeometry(17.5, 1.5, 6.4), std(0xe4ddd0, { roughness: 0.5 })); pod.position.set(0, 0.75, -1.4); pod.castShadow = pod.receiveShadow = true; park.add(pod); const gl = new THREE.Mesh(new THREE.BoxGeometry(17.0, 0.8, 0.1), std(0x35506a, { metalness: 0.7, roughness: 0.15 })); gl.position.set(0, 0.62, 1.81); park.add(gl);
    const n = 130, T = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), treeM, n * 3); T.castShadow = T.receiveShadow = true; let j = 0; for (let i = 0; i < n; i++) { let x, z; do { x = (rnd() - 0.5) * 42; z = 4.5 + rnd() * 24; } while ((x / 10.6) ** 2 + ((z - 15) / 6) ** 2 < 1 || (Math.abs(x) < 3.2 && z > 15)); const s = 0.5 + rnd() * 0.45; for (let q = 0; q < 3; q++) { mt.compose(V(x + (rnd() - 0.5) * s * 1.4, s * (0.7 + rnd() * 0.7), z + (rnd() - 0.5) * s), q0, V(s * 0.8, s * 0.65, s * 0.8)); T.setMatrixAt(j, mt); T.setColorAt(j++, new THREE.Color().setHSL(0.25 + rnd() * 0.07, 0.42, 0.15 + rnd() * 0.1)); } } T.userData.trees = 1; park.add(T); }

  // ---- underground cut face ----
  const ugU = { cliffX: { value: 0 }, bed: { value: -15 }, crack: { value: 0 }, cx: { value: 0 } };
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(160, 44).translate(0, -22, 0), new THREE.ShaderMaterial({ uniforms: ugU, side: THREE.DoubleSide,
    vertexShader: `varying vec3 w;void main(){w=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}`,
    fragmentShader: `varying vec3 w;uniform float cliffX,bed,crack,cx;${NOISE}
    void main(){vec3 p=vec3(w.xy,0.);float n=fbm(p*.9),f=fbm(p*3.6+4.);
      float band=fbm(vec3(p.x*.22,p.y*1.5,3.));vec3 soft=mix(vec3(.40,.22,.115),vec3(.60,.37,.20),band);soft*=.72+.5*f;
      float hole=smoothstep(.565,.60,fbm(p*.62+vec3(11.,3.,5.)))*smoothstep(-.4,-1.2,w.y);vec3 lime=mix(vec3(.56,.54,.47),vec3(.80,.77,.67),n);lime*=.7+.5*f;float cr=smoothstep(.035,.0,abs(fbm(p*1.4+9.)-.47));lime*=1.-.55*cr;
      float rim=smoothstep(.52,.575,fbm(p*.62+vec3(11.,3.,5.)))*smoothstep(-.4,-1.2,w.y);lime*=1.-.35*rim;lime=mix(lime,vec3(.075,.055,.045),hole);
      float edge=cliffX+(-w.y)*.16+(n-.5)*1.5;float k=smoothstep(-.05,.05,w.x-edge);vec3 c=mix(soft,lime,k);c*=1.-.65*smoothstep(.16,.0,abs(w.x-edge));
      float by=bed+(fbm(vec3(p.x*.35,0.,8.))-.5)*2.6;float b=smoothstep(.06,-.06,w.y-by);vec3 hard=mix(vec3(.10,.115,.145),vec3(.23,.26,.31),fbm(p*1.6+20.));hard*=.75+.5*f;hard+=.10*smoothstep(.02,.0,abs(fbm(p*.9+30.)-.5));c=mix(c,hard,b);c*=1.-.5*smoothstep(.16,.0,abs(w.y-by));
      float top=smoothstep(-.42-.2*n,-.36-.2*n,w.y);c=mix(c,vec3(.21,.13,.075)*(.7+.6*f),top);
      float zz=abs(w.x-cx-.55*sin(w.y*2.3)-.35*(fbm(p*2.+40.)-.5)*3.);float zz2=abs(w.x-cx+1.1+.4*sin(w.y*1.7+1.));c*=1.-crack*.95*(smoothstep(.13,.03,zz)*smoothstep(-5.,-1.5,w.y)+smoothstep(.09,.02,zz2)*smoothstep(-3.6,-1.,w.y));
      c*=mix(1.,.5,smoothstep(0.,-34.,w.y));gl_FragColor=vec4(c*1.15,1.);
      #include <tonemapping_fragment>
      }` })); scene.add(wall);

  // ---- towers: every floor is an instance so the tower can bend ----
  const concT = canvasTex(256, 256, (x, w, h) => { x.fillStyle = "#c4bfb6"; x.fillRect(0, 0, w, h); for (let i = 0; i < 5000; i++) { x.fillStyle = `rgba(${rnd() < 0.5 ? "90,86,80" : "255,252,245"},.10)`; const s = 1 + rnd() * 6; x.fillRect(rnd() * w, rnd() * h, s, s); } });
  const concM = std(0xffffff, { map: concT, roughness: 0.92 }), colM = std(0xb9b3a8, { roughness: 0.9 }), coreM = std(0x8f8a82, { roughness: 0.95 });
  const glassM = new THREE.MeshStandardMaterial({ color: 0x38536b, metalness: 0.85, roughness: 0.16, envMapIntensity: 1.7 }), steelM = new THREE.MeshStandardMaterial({ color: 0xe3e8ee, metalness: 0.72, roughness: 0.27, envMapIntensity: 1.6 });
  const slabM = std(0xc9c3b8, { roughness: 0.92 });
  const slabG = starGeo(0.07), glassG = starGeo(FH), bandG = starGeo(0.11), thinG = starGeo(0.04);
  const colG = new THREE.CylinderGeometry(0.12, 0.12, FH, 10).translate(0, FH / 2, 0), coreG = new THREE.BoxGeometry(2, FH, 2).translate(0, FH / 2, 0);
  const NC = 16, HID = new THREE.Matrix4().makeScale(0, 0, 0);
  function makeTower(s) {
    const g = new THREE.Group(); scene.add(g);
    const I = (geo, m, n) => { const o = new THREE.InstancedMesh(geo, m, n); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; g.add(o); return o; };
    const slab = I(slabG, slabM, N + 1), core = I(coreG, coreM, N), col = I(colG, colM, N * NC), glass = I(glassG, glassM, N), band = I(bandG, steelM, N + 1), thin = I(thinG, steelM, N);
    // annex ("bustle"), 44 floors
    const bus = new THREE.Group(); g.add(bus); const BR = 1.25, BN = 44, bx = s * 2.1, bz = -2.0;
    const bGlass = new THREE.Mesh(new THREE.CylinderGeometry(BR * 0.95, BR * 0.95, BN * FH, 40), glassM); bGlass.position.set(bx, BN * FH / 2, bz); bGlass.castShadow = true; bus.add(bGlass);
    const bBand = new THREE.InstancedMesh(new THREE.CylinderGeometry(BR, BR, 0.1, 40), steelM, BN + 1); for (let i = 0; i <= BN; i++) bBand.setMatrixAt(i, mt.makeTranslation(bx, i * FH, bz)); bus.add(bBand);
    // pinnacle
    const pin = new THREE.Group(); g.add(pin); const P = (geo, y, m = steelM) => { const o = new THREE.Mesh(geo, m); o.position.y = y; o.castShadow = true; pin.add(o); return o; };
    P(new THREE.CylinderGeometry(0.62, 0.9, 0.9, 16), 0.45); P(new THREE.CylinderGeometry(0.34, 0.6, 0.9, 16), 1.3); for (let i = 0; i < 6; i++) P(new THREE.CylinderGeometry(0.86 - i * 0.09, 0.92 - i * 0.09, 0.05, 24), 0.2 + i * 0.3);
    P(new THREE.CylinderGeometry(0.14, 0.32, 2.2, 16), 2.8); for (let i = 0; i < 14; i++) P(new THREE.TorusGeometry(0.3 - i * 0.012, 0.03, 8, 24).rotateX(Math.PI / 2), 2.0 + i * 0.15); P(new THREE.SphereGeometry(0.3, 24, 16), 4.35); P(new THREE.CylinderGeometry(0.025, 0.07, 3.4, 10), 6.1);
    // crane
    const cr = new THREE.Group(); g.add(cr); const yM = std(0xf2b21a, { roughness: 0.5 }), box = (w, h, d, x, y, z, m = yM) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y, z); o.castShadow = true; cr.add(o); return o; };
    const lattice = (len, w, vert, x0, y0) => { for (const [a, b] of [[-1, -1], [-1, 1], [1, -1], [1, 1]]) vert ? box(0.035, len, 0.035, a * w, y0 + len / 2, b * w) : box(len, 0.035, 0.035, x0 + len / 2, y0 + a * w, b * w); const n = Math.round(len / (w * 2.2)); for (let i = 0; i <= n; i++) { const t = i / n * len; if (vert) { const d = box(w * 2.4, 0.022, 0.022, 0, y0 + t, w); d.rotation.z = i % 2 ? 0.75 : -0.75; } else { const d = box(0.022, w * 2.4, 0.022, x0 + t, y0, w); d.rotation.z = i % 2 ? 0.6 : -0.6; } } };
    lattice(3.4, 0.17, true, 0, 0); lattice(5.4, 0.14, false, 0, 3.5); lattice(1.9, 0.12, false, -1.9, 3.5); box(0.7, 0.5, 0.5, -1.7, 3.2, 0, std(0x6d6a66)); box(0.42, 0.42, 0.42, 0.25, 3.15, 0.3, std(0xffffff)); box(0.05, 1.1, 0.05, 0, 4.2, 0); const cable = box(0.02, 1, 0.02, 4.2, 2.9, 0, std(0x222222)); const load = box(0.9, 0.22, 0.4, 4.2, 2.3, 0, std(0xc65a2e));
    const helm = std(s < 0 ? 0xd8322a : 0x2b62d9, { roughness: 0.4 });
    const crew = new THREE.InstancedMesh(new THREE.SphereGeometry(0.075, 12, 8), helm, 40), crewB = new THREE.InstancedMesh(new THREE.CapsuleGeometry(0.055, 0.12, 4, 8), std(0xe8882a), 40); crew.frustumCulled = crewB.frustumCulled = false; g.add(crew, crewB); const crewP = []; for (let i = 0; i < 40; i++) { const a = rnd() * TAU, r = (0.72 + rnd() * 0.22); crewP.push([a, r]); }
    const qz = new THREE.Quaternion(), pV = V(0, 0, 0), sV = V(1, 1, 1);
    return { g, set(o) {   // o: x, z, floors, skin (floors clad), sway, tilt, crane, pin, gap (hide columns at the bridge door)
      const { floors = N, skin = 0, sway = 0, tilt = 0, crane = 1, colK = 1, open = false, tint = 0, crewOn = 0, dy = 0 } = o; g.visible = o.on !== false; g.position.set(o.x, dy, o.z || 0); g.rotation.z = tilt;
      const bx_ = (y) => sway * Math.pow(y / 37, 1.7), sl = (y) => sway * 1.7 * Math.pow(Math.max(y, 0.01) / 37, 0.7) / 37;
      const top = Math.min(N, Math.floor(floors));
      for (let i = 0; i <= N; i++) { const y = i * FH, r = radAt(Math.min(i, N - 1)); qz.setFromAxisAngle(V(0, 0, 1), -sl(y)); const clad = i < skin;
        slab.setMatrixAt(i, i <= top && !(clad && i < skin - 1) ? mt.compose(pV.set(bx_(y), y, 0), qz, sV.set(r * 0.97, 1, r * 0.97)) : HID);
        band.setMatrixAt(i, clad ? mt.compose(pV.set(bx_(y), y - 0.02, 0), qz, sV.set(r * 1.035, 1, r * 1.035)) : HID);
        if (i < N) { const w = i < top; const hole = open && s < 0 ? null : null;
          core.setMatrixAt(i, w && !clad ? mt.compose(pV.set(bx_(y), y, 0), qz, sV.set(r, 1, r)) : HID);
          glass.setMatrixAt(i, clad ? mt.compose(pV, qz, sV.set(r * 0.975, 1, r * 0.975)) : HID);
          thin.setMatrixAt(i, clad ? mt.compose(pV.set(bx_(y + FH * .5), y + FH * 0.5, 0), qz, sV.set(r * 1.02, 1, r * 1.02)) : HID);
          for (let c = 0; c < NC; c++) { const a = (c + 0.5) / NC * TAU, rr = R * 0.80 * r; const door = open && (i === 41 || i === 42 || i === 29) && Math.cos(a) * -s > 0.9; pV.set(bx_(y) + Math.cos(a) * rr, y, Math.sin(a) * rr); col.setMatrixAt(i * NC + c, w && !clad && !door ? mt.compose(pV, qz, sV.set(colK * (i < 60 ? 1 : 0.8), 1, colK * (i < 60 ? 1 : 0.8))) : HID); pV.set(bx_(y), y, 0); } } }
      for (const m of [slab, core, col, glass, band, thin]) m.instanceMatrix.needsUpdate = true;
      bus.visible = skin >= 44; pin.visible = !!o.pin; pin.position.set(bx_(N * FH), N * FH, 0); pin.rotation.z = -sl(N * FH);
      cr.visible = !!crane; const yT = top * FH; cr.position.set(bx_(yT), yT, 0); cr.rotation.y = o.craneA || 0; cr.scale.setScalar(o.craneS || 1);
      crew.visible = crewB.visible = !!crewOn; if (crewOn) { for (let i = 0; i < 40; i++) { const [a, r] = crewP[i], k = starRadius(a) * R * r * radAt(Math.min(top, N - 1)); mt.makeTranslation(bx_(yT) + Math.cos(a) * k, yT + 0.36, Math.sin(a) * k); crew.setMatrixAt(i, mt); mt.makeTranslation(bx_(yT) + Math.cos(a) * k, yT + 0.2, Math.sin(a) * k); crewB.setMatrixAt(i, mt); } crew.instanceMatrix.needsUpdate = crewB.instanceMatrix.needsUpdate = true; }
      if (s < 0) colM.color.set(0xb9b3a8); if (tint) colM.color.lerp(new THREE.Color(0xffc51f), tint); return { at: (y) => o.x + bx_(y) }; } };
  }
  const TA = makeTower(-1), TB = makeTower(1);

  // ---- raft + piles ----
  const pileM = std(0xd8d2c6, { map: concT, roughness: 0.85 }), piles = new THREE.InstancedMesh(new THREE.BoxGeometry(0.26, 1, 0.26).translate(0, -0.5, 0), pileM, 26); piles.frustumCulled = false; piles.castShadow = true; scene.add(piles);
  const pileP = []; for (let i = 0; i < 13; i++) pileP.push([(i - 6) * 0.42, 0.25, 7.5 + 4 * Math.abs(Math.sin(i * 2.4 + 1))]); for (let i = 0; i < 13; i++) pileP.push([(i - 6) * 0.42 + 0.2, 0.75, 7 + 4.4 * Math.abs(Math.sin(i * 1.7 + 0.4))]); pileP[6][2] = 11.4; pileP[3][2] = 10.6; pileP[22][2] = 11.2;
  const raft = new THREE.Mesh(new THREE.CylinderGeometry(3.1, 3.1, 0.46, 48).translate(0, -0.23, 0), pileM); raft.castShadow = raft.receiveShadow = true; scene.add(raft);

  // ---- bridge ----
  const B = new THREE.Group(); scene.add(B); const BY = 41 * FH, bl = 6.3, bw = 0.52, bh = 0.86;
  const railM = std(0xffb000, { roughness: 0.4 }), wM = new THREE.MeshStandardMaterial({ color: 0xeef1f4, metalness: 0.45, roughness: 0.32 }), darkM = std(0x3a4048, { metalness: 0.6, roughness: 0.4 }), glsM = new THREE.MeshPhysicalMaterial({ color: 0x9fc6dd, transparent: true, opacity: 0.32, roughness: 0.08, metalness: 0.1 }), padM = std(0x1fae8e, { roughness: 0.35 }), chromeM = new THREE.MeshStandardMaterial({ color: 0xf4f7fa, metalness: 1, roughness: 0.14, envMapIntensity: 1.8 });
  const bb = (w, h, d, x, y, z, m = wM, p = B) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o; };
  for (const y of [0, bh / 2, bh]) bb(bl, 0.07, bw * 2, 0, y, 0); for (const z of [-bw, bw]) { bb(bl, bh, 0.012, 0, bh / 2, z * 0.97, glsM).castShadow = false; for (let i = 0; i <= 16; i++) bb(0.045, bh, 0.045, -bl / 2 + i * bl / 16, bh / 2, z); bb(bl, 0.16, 0.09, 0, -0.1, z * 0.75); }
  const skinTop = bb(bl, 0.05, bw * 2.1, 0, bh + 0.07, 0, wM);
  const cabs = [[-2.2, -0.4], [-2.2, 0.4], [2.2, -0.4], [2.2, 0.4]].map(([x, z]) => bb(0.03, 16, 0.03, x, bh + 8, z, darkM));
  const legs = new THREE.Group(); scene.add(legs); const LY = 29.6 * FH, legM = [], balls = [], cups = []; const tube = new THREE.CylinderGeometry(0.115, 0.115, 1, 20).translate(0, 0.5, 0);
  for (const s of [-1, 1]) for (const z of [-0.3, 0.3]) { const o = new THREE.Mesh(tube, wM); o.castShadow = o.receiveShadow = true; legs.add(o); legM.push([o, s, z]); const b = new THREE.Mesh(new THREE.SphereGeometry(0.2, 40, 28), chromeM); b.castShadow = true; legs.add(b); balls.push([b, s, z]);
    const c = new THREE.Group(); legs.add(c); const cup = new THREE.Mesh(new THREE.SphereGeometry(0.255, 40, 20, 0, TAU, Math.PI * 0.52, Math.PI * 0.48), new THREE.MeshStandardMaterial({ color: 0x39424d, metalness: 0.8, roughness: 0.35, side: THREE.DoubleSide })); c.add(cup); const ring = new THREE.Mesh(new THREE.TorusGeometry(0.255, 0.03, 12, 48).rotateX(Math.PI / 2), padM); ring.position.y = -0.015; c.add(ring); bb(0.62, 0.12, 0.5, 0, -0.29, 0, darkM, c); cups.push([c, s, z]); }
  // sliding bearings, one set per tower door
  const doors = [-1, 1].map((s) => { const d = new THREE.Group(); scene.add(d); for (const z of [-0.36, 0.36]) { bb(1.5, 0.05, 0.22, 0, -0.27, z, chromeM, d); bb(1.5, 0.1, 0.3, 0, -0.345, z, railM, d); } return d; });
  const pads = [-1, 1].map((s) => { const d = new THREE.Group(); scene.add(d); for (const z of [-0.36, 0.36]) bb(0.42, 0.07, 0.2, 0, -0.21, z, padM, d); return d; });

  // ---- glowing arrows ----
  const arrow = (c) => { const g = new THREE.Group(); const m = new THREE.MeshBasicMaterial({ color: c, toneMapped: false }); const s = new THREE.Mesh(new THREE.BoxGeometry(1, 0.13, 0.06).translate(0.5, 0, 0), m), sh = new THREE.Shape(); sh.moveTo(0, 0.24); sh.lineTo(0.38, 0); sh.lineTo(0, -0.24); const h = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 0.06, bevelEnabled: false }).translate(0, 0, -0.03), m); g.add(s, h); scene.add(g); return { g, set(p, dir, len, k = 1) { g.visible = len > 0; g.position.copy(p); g.rotation.set(0, 0, Math.atan2(dir.y, dir.x)); g.scale.setScalar(k); s.scale.x = len / k; h.position.x = len / k; } }; };
  const arrows = [arrow(0xffd11a), arrow(0xffd11a), arrow(0xff3b30), arrow(0xff3b30)];
  // wind streaks
  const WN = 130, wind = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 0.035, 0.035), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.62, fog: false }), WN); wind.frustumCulled = false; scene.add(wind); const windP = []; for (let i = 0; i < WN; i++) windP.push([rnd(), 4 + rnd() * 42, (rnd() - 0.5) * 16, 1.5 + rnd() * 5]);
  // ground dust
  const softT = canvasTex(128, 128, (x) => { const g = x.createRadialGradient(64, 64, 4, 64, 64, 62); g.addColorStop(0, "rgba(255,255,255,.8)"); g.addColorStop(1, "rgba(255,255,255,0)"); x.fillStyle = g; x.fillRect(0, 0, 128, 128); });
  const dust = []; for (let i = 0; i < 44; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: softT, color: 0xcfa983, transparent: true, depthWrite: false, opacity: 0.5 })); scene.add(s); dust.push([s, i / 44 * TAU + rnd() * 0.2, rnd()]); }
  // ghost footprint (old site)
  const ghost = new THREE.Group(); scene.add(ghost); { const pts = []; for (let i = 0; i <= 160; i++) { const a = i / 160 * TAU; pts.push(V(Math.cos(a) * starRadius(a) * R * 1.12, 0.06, Math.sin(a) * starRadius(a) * R * 1.12)); } for (let i = 0; i < 160; i += 4) { const c = new THREE.CatmullRomCurve3([pts[i], pts[i + 1], pts[i + 2]]); ghost.add(new THREE.Mesh(new THREE.TubeGeometry(c, 4, 0.07, 6), new THREE.MeshBasicMaterial({ color: 0xff3b30, toneMapped: false }))); } }
  // alarm lights + evacuees
  const alarmM = new THREE.MeshBasicMaterial({ color: 0xff2a1f, toneMapped: false }), alarm = new THREE.InstancedMesh(new THREE.SphereGeometry(0.035, 12, 8), alarmM, 36); alarm.frustumCulled = false; scene.add(alarm); const alarmL = new THREE.PointLight(0xff3020, 0, 9, 1.6); scene.add(alarmL);

  // ---- people ----
  function people(n) { const parts = [[new THREE.CapsuleGeometry(0.028, 0.055, 4, 10).translate(0, 0.105, 0), "vest"], [new THREE.BoxGeometry(0.018, 0.075, 0.022).translate(-0.014, 0.0375, 0), "leg"], [new THREE.BoxGeometry(0.018, 0.075, 0.022).translate(0.014, 0.0375, 0), "leg"], [new THREE.CapsuleGeometry(0.0085, 0.05, 3, 8).rotateZ(-0.2).translate(-0.036, 0.105, 0), "arm"], [new THREE.CapsuleGeometry(0.0085, 0.05, 3, 8).rotateZ(0.2).translate(0.036, 0.105, 0), "arm"], [new THREE.SphereGeometry(0.0175, 16, 12).translate(0, 0.17, 0), "skin"], [new THREE.SphereGeometry(0.0215, 18, 10, 0, TAU, 0, Math.PI * 0.52).translate(0, 0.174, 0), "hat"], [new THREE.CylinderGeometry(0.027, 0.027, 0.0035, 18).translate(0, 0.174, 0.003), "hat"], [new THREE.CylinderGeometry(0.0305, 0.0305, 0.008, 16).translate(0, 0.105, 0), "tape"], [new THREE.CylinderGeometry(0.0305, 0.0305, 0.008, 16).translate(0, 0.082, 0), "tape"]];
    const ms = parts.map(([g, k]) => { const m = new THREE.InstancedMesh(g, std(0xffffff, { roughness: k === "hat" ? 0.35 : 0.85 }), n); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; m.userData.k = k; scene.add(m); return m; });
    const C = (h) => new THREE.Color(h), hats = [0xf6c51c, 0xf6c51c, 0xd8322a, 0x2b62d9, 0xffffff], vests = [0xff7a1a, 0xff7a1a, 0xc8e02a], legsC = [0x2d3b52, 0x4a4238, 0x39424d], skins = [0x8a5a3a, 0xa9744c, 0x6d452c, 0xc08a5e];
    return { ms, place(list, office) { for (const m of ms) { m.visible = !!list; if (!list) continue; let s2 = 0; list.forEach((p, i) => { const j = Math.floor(p[4] * 997); mt.compose(V(p[0], p[1], p[2]), qy.setFromAxisAngle(V(0, 1, 0), p[3]), V(1, 1, 1).multiplyScalar((p[5] || 1) * (0.93 + 0.14 * p[4]))); m.setMatrixAt(i, office && (m.userData.k === "hat" || m.userData.k === "tape") ? HID : mt); const k = m.userData.k; m.setColorAt(i, C(k === "hat" ? hats[j % 5] : k === "tape" ? 0xf4f6d8 : k === "vest" ? (office ? [0x3b5b8c, 0xd8d4cc, 0x7b3f4a, 0x2f6f63][j % 4] : vests[j % 3]) : k === "leg" ? legsC[j % 3] : k === "arm" ? (office ? skins[j % 4] : [0x3b5b8c, 0x6b6f78, 0x8c4a3b][j % 3]) : skins[j % 4])); }); m.count = list.length; m.instanceMatrix.needsUpdate = true; m.instanceColor.needsUpdate = true; } } }; }
  const crowd = people(1500), CROWD = []; { let tries = 0; while (CROWD.length < 1500 && tries++ < 9000) { const u = rnd(), z = 29.6 - 17 * Math.pow(u, 0.72), hw = 0.35 + (30.6 - z) * 0.42, x = (rnd() * 2 - 1) * hw; if (z > 28.9 && Math.abs(x) < 0.09) continue; let ok = true; for (const c of CROWD) if ((c[0] - x) ** 2 + (c[2] - z) ** 2 < 0.0062) { ok = false; break; } if (ok) CROWD.push([x, 0.02, z, Math.PI + (rnd() - 0.5) * 0.7, rnd()]); } }
  const folk = people(90);

  // ---- post ----
  const rt = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: opt.msaa ?? 4 }); const comp = new EffectComposer(renderer, rt); comp.setPixelRatio(1); comp.setSize(W, H);
  comp.addPass(new RenderPass(scene, camera)); comp.addPass(new UnrealBloomPass(new THREE.Vector2(W, H), 0.22, 0.5, 1.0));
  const fin = new ShaderPass({ uniforms: { tDiffuse: { value: null }, bw: { value: 0 } }, vertexShader: `varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader: `uniform sampler2D tDiffuse;uniform float bw;varying vec2 u;void main(){vec3 c=texture2D(tDiffuse,u).rgb;float l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,1.12*(1.-bw));c=pow(max(c,0.),vec3(1.05,1.03,1.))*vec3(1.05,1.02,.98);float v=smoothstep(1.05,.35,length((u-.5)*vec2(.95,1.05)));c*=mix(.62,1.,v)*mix(1.,.42,bw);gl_FragColor=vec4(c,1.);}` });
  comp.addPass(fin); comp.addPass(new OutputPass());

  function render(i, p) {
    const S = SHOTS[i], s = S.state(p, { ease, mix, clamp }); const e = ease(p);
    const cp = S.cam(p, { ease, mix }); camera.position.set(...cp.pos); camera.fov = cp.fov || 40; camera.up.set(cp.roll || 0, 1, 0); camera.lookAt(...cp.look); camera.setViewOffset(W, H, 0, H * (cp.off ?? 0.06), W, H); camera.updateProjectionMatrix();
    skyU.mood.value = s.mood || 0; skyU.time.value = i + p; sun.intensity = 3.1 * (1 - 0.72 * (s.mood || 0)); hemi.intensity = 0.95 - 0.25 * (s.mood || 0); scene.fog.color.set(0xbfd3e6).lerp(new THREE.Color(0x6f7a88), s.mood || 0);
    const f = V(...(s.focus || cp.look)); const sr = s.shadow || 30; sun.target.position.copy(f); sun.position.copy(f).addScaledVector(sunDir, 90); Object.assign(sun.shadow.camera, { left: -sr, right: sr, top: sr, bottom: -sr, near: 1, far: 220 }); sun.shadow.camera.updateProjectionMatrix();
    const A = TA.set({ x: -DX, on: !!s.A, ...s.A }), Bt = TB.set({ x: DX, on: !!s.B, ...s.B });
    const cut = s.cut !== undefined; wall.visible = cut; front.visible = !cut; if (cut) { wall.position.set(cp.look[0], 0, s.cut); back.position.z = s.cut - 225; dirtB.position.z = s.cut - 7.5; } else { back.position.z = -225; dirtB.position.z = -7.5; }
    dirtB.visible = !s.park; dirtF.visible = !s.park && !cut; plaza.visible = !!s.crowd; park.visible = !!s.park; park.children.forEach((c, j) => c.visible = !s.crowd || j === 2 || j === 3); ugU.cliffX.value = s.cliffX ?? 0; ugU.bed.value = s.bed ?? -15; ugU.crack.value = s.crack || 0; ugU.cx.value = s.A ? s.A.x : 0;
    raft.visible = !!s.raft; raft.position.set(s.A ? s.A.x : 0, 0.02, s.raftZ || 0); piles.visible = !!s.piles; if (s.piles) { pileP.forEach(([x, z, d], j) => { const k = clamp(s.piles * 1.5 - (j % 13) * 0.035); mt.compose(V(raft.position.x + x, -0.4, (s.cut || 0) + z), q0, V(1, Math.max(0.01, d * ease(k)), 1)); piles.setMatrixAt(j, mt); }); piles.instanceMatrix.needsUpdate = true; }
    // bridge
    B.visible = !!s.bridge; const on = B.visible && s.bridge.placed; legs.visible = !!on; doors.forEach((d) => d.visible = !!on); pads.forEach((d) => d.visible = !!on);
    if (B.visible) { const ax = A.at(BY) + DX, bxx = Bt.at(BY) - DX, m = (ax + bxx) / 2; B.position.set(on ? m : 0, on ? BY + 0.06 : s.bridge.y, 0); B.rotation.z = s.bridge.rot || 0;
      if (on) { doors[0].position.set(-DX + ax + 1.95, BY + 0.06, 0); doors[1].position.set(DX + bxx - 1.95, BY + 0.06, 0); pads[0].position.set(m - bl / 2 + 0.3, BY + 0.06, 0); pads[1].position.set(m + bl / 2 - 0.3, BY + 0.06, 0);
        for (const [o, sd, z] of legM) { const foot = V((sd < 0 ? A.at(LY) : Bt.at(LY)) - sd * 2.2, LY, z), top = V(m + sd * 0.12, BY - 0.12, z), dd = top.clone().sub(foot); o.position.copy(foot); o.scale.set(1, dd.length(), 1); o.quaternion.setFromUnitVectors(V(0, 1, 0), dd.normalize()); }
        for (const L of [balls, cups]) for (const [o, sd, z] of L) o.position.set((sd < 0 ? A.at(LY) : Bt.at(LY)) - sd * 2.2, LY, z); } }
    cabs.forEach((c) => c.visible = !on);
    arrows.forEach((a, j) => { const o = (s.arrows || [])[j]; if (o) a.set(V(...o.p), V(...o.d, 0), o.len, o.k); else a.g.visible = false; });
    wind.visible = !!s.wind; if (s.wind) { windP.forEach(([u, y, z, l], j) => { const x = ((u + p * 0.9) % 1) * 90 - 45; mt.compose(V(x, y, z), q0, V(l, 1, 1)); wind.setMatrixAt(j, mt); }); wind.instanceMatrix.needsUpdate = true; wind.material.opacity = 0.62 * s.wind; }
    dust.forEach(([sp, a, r]) => { sp.visible = !!s.dust; if (s.dust) { const k = s.dust, rr = 2.6 + k * (1.8 + r * 3); sp.position.set((s.A ? s.A.x : 0) + Math.cos(a) * rr, 0.25 + r * 1.1 * k, Math.sin(a) * rr); sp.scale.setScalar(0.9 + 2.3 * k * (0.5 + r)); sp.material.opacity = 0.5 * (1 - k * 0.6); } });
    ghost.visible = !!s.ghost; if (s.ghost) ghost.position.set(s.ghost.x, 0, 0);
    alarm.visible = !!s.alarm; alarmL.intensity = 0; if (s.alarm) { const { x, y, k } = s.alarm; for (let j = 0; j < 36; j++) { const a = (j % 12) / 12 * TAU, f = Math.floor(j / 12); mt.makeTranslation(x + Math.cos(a) * R * 0.86, y + f * FH + 0.35, Math.sin(a) * R * 0.86); alarm.setMatrixAt(j, mt); } alarm.instanceMatrix.needsUpdate = true; alarmL.position.set(x + 1.2, y + 0.6, 1.6); alarmL.intensity = 5 * k; }
    crowd.place(s.crowd ? CROWD : null); folk.place(s.folk ? s.folk.list : null, s.folk && s.folk.office);
    fin.uniforms.bw.value = s.bw || 0;
    comp.render();
    const proj = (v) => { const q = V(...v).project(camera); return [(q.x + 1) / 2, (1 - q.y) / 2]; };
    return { labels: (s.labels || []).map((l) => ({ ...l, xy: l.at ? proj(l.at) : l.xy })) };
  }
  return { render, camera, renderer };
}
