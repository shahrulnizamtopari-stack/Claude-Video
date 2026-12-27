// Globe engine for the "GLOBE MERAH" look: flat dark vector globe (no satellite), painted from Natural Earth,
// canvas overlay layers (red country fills with glowing edge, close-up borders), ribbons (routes) and
// screen projection for HTML pins. Based on the map-animation engine (antimeridian fix kept).
import * as THREE from "./lib/three.module.min.js";
const topojson = window.topojson; // loaded by a classic <script> tag

const D = Math.PI / 180;
export const COL = { space: "#0D0807", ocean: "#120D0C", land: "#1E1719", border: "#3B3436", fill: "#6A1C19", edge: "#E4221B" };

export function ll(lat, lon, r = 1) {
  const phi = (lon + 180) * D, th = (90 - lat) * D;
  return new THREE.Vector3(-Math.cos(phi) * Math.sin(th) * r, Math.cos(th) * r, Math.sin(phi) * Math.sin(th) * r);
}
function patchGeo(r, lon0, lon1, lat0, lat1, seg = 160) {
  return new THREE.SphereGeometry(r, seg, seg, (lon0 + 180) * D, (lon1 - lon0) * D, (90 - lat1) * D, (lat1 - lat0) * D);
}

// draw a GeoJSON geometry as a path in a lon/lat window (breaks rings at the antimeridian)
function pathOn(ctx, geom, ox, oy) {
  const polys = geom.type === "Polygon" ? [geom.coordinates] : geom.type === "MultiPolygon" ? geom.coordinates : [];
  ctx.beginPath();
  for (const poly of polys) for (const ring of poly) {
    const jump = ring.some(([lo], i) => i && Math.abs(lo - ring[i - 1][0]) > 180);
    if (jump) { for (let i = 0; i < ring.length; i++) { const [lo, la] = ring[i]; (i && Math.abs(lo - ring[i - 1][0]) < 180) ? ctx.lineTo(ox(lo), oy(la)) : ctx.moveTo(ox(lo), oy(la)); } }
    else { ring.forEach(([lo, la], i) => (i ? ctx.lineTo(ox(lo), oy(la)) : ctx.moveTo(ox(lo), oy(la)))); ctx.closePath(); }
  }
}

export async function loadWorld(base = "assets/") {
  const [w50, w10] = await Promise.all(["countries-50m", "countries-10m"].map((n) => fetch(base + "geo/" + n + ".json").then((r) => r.json())));
  const f50 = topojson.feature(w50, w50.objects.countries).features;
  const f10 = topojson.feature(w10, w10.objects.countries).features;
  return { f50, f10, by: (feats, id) => feats.find((f) => +f.id === +id) };
}

export async function createGlobe(canvas, { W, H, scale = 1, world, texW = 8192 } = {}) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(scale); renderer.setSize(W, H, false);
  renderer.setClearColor(new THREE.Color(COL.space), 1);
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(30, W / H, 0.001, 50);

  // base texture: ocean, land, borders (equirectangular)
  const bc = document.createElement("canvas"); bc.width = texW; bc.height = texW / 2;
  const bx = bc.getContext("2d"), ppd = texW / 360;
  const ox = (lo) => (lo + 180) * ppd, oy = (la) => (90 - la) * ppd;
  bx.fillStyle = COL.ocean; bx.fillRect(0, 0, bc.width, bc.height);
  bx.fillStyle = COL.land; for (const f of world.f50) { pathOn(bx, f.geometry, ox, oy); bx.fill(); }
  bx.strokeStyle = COL.border; bx.lineWidth = texW / 4096; bx.lineJoin = "round";
  for (const f of world.f50) { pathOn(bx, f.geometry, ox, oy); bx.stroke(); }
  const baseTex = new THREE.CanvasTexture(bc); baseTex.colorSpace = THREE.SRGBColorSpace; baseTex.anisotropy = 8;
  // limb darkening so the sphere reads as a ball
  const globeMat = new THREE.ShaderMaterial({
    uniforms: { map: { value: baseTex } },
    vertexShader: "varying vec2 vUv; varying vec3 n; varying vec3 v; void main(){ vUv=uv; n=normalize(normalMatrix*normal); vec4 mv=modelViewMatrix*vec4(position,1.); v=normalize(-mv.xyz); gl_Position=projectionMatrix*mv; }",
    fragmentShader: "uniform sampler2D map; varying vec2 vUv; varying vec3 n; varying vec3 v; void main(){ vec4 c=texture2D(map,vUv); float f=clamp(dot(n,v),0.,1.); c.rgb*=0.45+0.62*pow(f,0.55); float rim=pow(1.-f,6.)*0.10; gl_FragColor=vec4(c.rgb+vec3(rim*0.9,rim*0.75,rim*0.75),1.);\n#include <colorspace_fragment>\n}",
  });
  scene.add(new THREE.Mesh(new THREE.SphereGeometry(1, 192, 192), globeMat));

  // overlay layers (red fills, close-up borders); each has its own lon/lat window and pixels-per-degree
  const layers = {};
  function layer(name, z, R) {
    const OW = Math.round((R.lon1 - R.lon0) * R.ppd), OH = Math.round((R.lat1 - R.lat0) * R.ppd);
    const lox = (lon) => (lon - R.lon0) * R.ppd, loy = (lat) => (R.lat1 - lat) * R.ppd;
    const c = document.createElement("canvas"); c.width = OW; c.height = OH;
    const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
    const mat = new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, opacity: 1 });
    const m = new THREE.Mesh(patchGeo(1.0006 + z * 0.0002, R.lon0, R.lon1, R.lat0, R.lat1, 200), mat);
    m.renderOrder = 10 + z; scene.add(m);
    const ctx = c.getContext("2d");
    const L = { c, ctx, tex, mesh: m, mat, ox: lox, oy: loy, R, ppd: R.ppd, path: (g) => pathOn(ctx, g, lox, loy) };
    // close-up detail: land + borders at this layer's resolution (keeps lines crisp when zoomed in)
    L.detail = (feats, { land = COL.land, border = COL.border, lw = 2 } = {}) => {
      ctx.fillStyle = COL.ocean; ctx.fillRect(0, 0, OW, OH);
      ctx.fillStyle = land; for (const f of feats) { L.path(f.geometry); ctx.fill(); }
      ctx.strokeStyle = border; ctx.lineWidth = lw; ctx.lineJoin = "round"; for (const f of feats) { L.path(f.geometry); ctx.stroke(); }
      tex.needsUpdate = true;
    };
    // red country: dark red fill, bright red glowing edge
    L.red = (geom, { fill = COL.fill, edge = COL.edge, lw = 3, glow = 14, alpha = 1 } = {}) => {
      ctx.save(); ctx.globalAlpha = alpha;
      L.path(geom); ctx.fillStyle = fill; ctx.fill();
      ctx.save(); L.path(geom); ctx.clip(); ctx.shadowColor = edge; ctx.shadowBlur = glow; ctx.strokeStyle = edge; ctx.lineWidth = lw * 2.2; L.path(geom); ctx.stroke(); ctx.restore();
      ctx.strokeStyle = edge; ctx.lineWidth = lw * 0.6; L.path(geom); ctx.stroke();
      ctx.restore(); tex.needsUpdate = true;
    };
    L.clear = () => { ctx.clearRect(0, 0, OW, OH); tex.needsUpdate = true; };
    return (layers[name] = L);
  }

  const ribbons = [];
  function ribbon(pts, { color = 0xe4221b, width = 1, dash = 0, glow = 0, r = 1.0016, seg = 24, order = 30, lift = 0 } = {}) {
    const P = [];
    for (let i = 0; i < pts.length - 1; i++) {
      const a = ll(pts[i][1], pts[i][0]), b = ll(pts[i + 1][1], pts[i + 1][0]);
      for (let k = 0; k < seg; k++) { const t = k / seg; P.push(a.clone().lerp(b, t).normalize().multiplyScalar(1 + lift * Math.sin(Math.PI * t))); }
    }
    P.push(ll(pts[pts.length - 1][1], pts[pts.length - 1][0]));
    const len = [0]; for (let i = 1; i < P.length; i++) len.push(len[i - 1] + P[i].distanceTo(P[i - 1]));
    const Lt = len[len.length - 1];
    const pos = [], side = [], uv = [], idx = [];
    P.forEach((p, i) => {
      const t = (P[Math.min(i + 1, P.length - 1)].clone().sub(P[Math.max(i - 1, 0)])).normalize();
      const sd = p.clone().normalize().cross(t).normalize();
      for (const s of [-1, 1]) { pos.push(p.x * r, p.y * r, p.z * r); side.push(sd.x * s, sd.y * s, sd.z * s); uv.push(len[i] / Lt, s * 0.5 + 0.5); }
      if (i) { const q = i * 2; idx.push(q - 2, q - 1, q, q - 1, q + 1, q); }
    });
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute("side", new THREE.Float32BufferAttribute(side, 3));
    g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
    g.setIndex(idx);
    const mat = new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, depthTest: true, side: THREE.DoubleSide,
      uniforms: { col: { value: new THREE.Color(color) }, w: { value: 0.003 * width }, op: { value: 1 }, prog: { value: 1 }, dash: { value: dash }, off: { value: 0 }, glow: { value: glow } },
      vertexShader: "attribute vec3 side; uniform float w; varying vec2 vUv; void main(){ vUv=uv; vec3 p=position+side*w; gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.); }",
      fragmentShader: `uniform vec3 col; uniform float op, prog, dash, off, glow; varying vec2 vUv;
        void main(){ if(vUv.x>prog) discard; float a=op; float e=1.-abs(vUv.y*2.-1.);
          a*= glow>0. ? pow(e,1.6)*glow : smoothstep(0.,0.3,e);
          if(dash>0.){ float f=fract(vUv.x*dash-off); a*=step(f,0.5); }
          gl_FragColor=vec4(col,a);
          #include <colorspace_fragment>
        }`,
    });
    const m = new THREE.Mesh(g, mat); m.renderOrder = order; m.frustumCulled = false; scene.add(m);
    const Rb = { mesh: m, u: mat.uniforms, width, P, len, L: Lt, at: (t) => { const d = t * Lt; let i = 1; while (i < len.length - 1 && len[i] < d) i++; const k = (d - len[i - 1]) / Math.max(1e-9, len[i] - len[i - 1]); return P[i - 1].clone().lerp(P[i], k); } };
    ribbons.push(Rb); return Rb;
  }

  const camState = { lat: 10, lon: 112, dist: 3, tilt: 0, yShift: 0, roll: 0 };
  function setView(s) {
    Object.assign(camState, s);
    const { lat, lon, dist, tilt, yShift } = camState;
    const n = ll(lat, lon);
    const east = new THREE.Vector3(0, 1, 0).cross(n).normalize();
    const north = n.clone().cross(east).normalize();
    const t = tilt * D;
    const pos = n.clone().add(n.clone().multiplyScalar(Math.cos(t) * dist).addScaledVector(north, -Math.sin(t) * dist));
    camera.position.copy(pos); camera.up.copy(north); camera.lookAt(n);
    camera.setViewOffset(W, H, 0, yShift * H, W, H);
    camera.updateProjectionMatrix(); camera.updateMatrixWorld(true);
    for (const r of ribbons) r.u.w.value = 0.0011 * r.width * dist;
  }
  function projectV(p) {
    const v = p.clone().project(camera);
    const facing = p.clone().normalize().dot(camera.position.clone().sub(p).normalize()) > 0;
    return { x: (v.x * 0.5 + 0.5) * W, y: (-v.y * 0.5 + 0.5) * H, visible: facing };
  }
  const project = (lat, lon) => projectV(ll(lat, lon, 1.001));
  // globe silhouette on screen (centre + radius in px) for rim/fades
  function disc() { const c = projectV(new THREE.Vector3(0, 0, 0)); const d = camera.position.length(); const ang = Math.asin(1 / d); const fy = 1 / Math.tan(camera.fov * D / 2); return { x: c.x, y: c.y, r: Math.tan(ang) * fy * H / 2 }; }

  return { THREE, renderer, scene, camera, setView, project, projectV, layer, layers, ribbon, camState, disc, render: () => renderer.render(scene, camera) };
}
