// Kuala Terengganu Drawbridge, in metres. x = east (sea), z = south (city), y = up, origin = middle of the channel at water level.
// Sizes come from published figures (89.1 m towers, 24 m deck, 638 m long) and from measuring photos and a satellite view.
import { THREE, V, Quads, bar, join, tint, clamp, lerp, ss, lin, rng } from "./util.js";
export const PZ = 39.2, ISL = 2.8, DECK = 15.5, PIV = 28, HALF = 319;
const TX = 22;                       // tower centre line from the road centre
const BODY = 58, BAND = 62, APEX = 74.6, TIP = 90;

// road centre line, traced from above: [x, z]
const S_PTS = [[0, 28], [0, 60], [1, 87], [7, 147], [28, 212], [70, 263], [124, 313], [189, 390], [262, 480], [350, 600]];
const N_PTS = [[0, -28], [-0.5, -60], [-3.5, -91], [-19, -138], [-49, -210], [-84, -305], [-120, -376], [-168, -483], [-233, -614], [-300, -745]];
export const roadCurve = { s: new THREE.CatmullRomCurve3(S_PTS.map(([x, z]) => V(x, 0, z)), false, "centripetal"), n: new THREE.CatmullRomCurve3(N_PTS.map(([x, z]) => V(x, 0, z)), false, "centripetal") };
export const deckY = (s) => { const d = Math.abs(s); return d < 62 ? DECK : lerp(DECK, 2.45, ss(62, HALF, d) * 0.35 + lin(62, HALF, d) * 0.65); };
export function roadAt(side, s) { // s = metres from mid channel
  const c = roadCurve[side], L = c.getLength(), u = clamp((s - 28) / L); const p = c.getPointAt(u), t = c.getTangentAt(u); p.y = deckY(s); return { p, t, r: V(-t.z, 0, t.x) };
}
export function stadium(hx, hz, n = 20) { const pts = [], r = hz, k = hx - hz; for (let i = 0; i <= n; i++) { const a = -Math.PI / 2 + (i / n) * Math.PI; pts.push([k + Math.cos(a) * r * 1.0, Math.sin(a) * r]); } for (let i = 0; i <= n; i++) { const a = Math.PI / 2 + (i / n) * Math.PI; pts.push([-k + Math.cos(a) * r, Math.sin(a) * r]); } return pts; }
export function prism(pts, y0, y1, k = 1, cap = true) {
  const q = new Quads(); const n = pts.length; let u = 0;
  for (let i = 0; i < n; i++) { const a = pts[i], b = pts[(i + 1) % n], w = Math.hypot(a[0] - b[0], a[1] - b[1]); if (w < 1e-4) continue; q.quad(V(b[0], y0, b[1]), V(a[0], y0, a[1]), V(a[0] * k, y1, a[1] * k), V(b[0] * k, y1, b[1] * k), [[u, y0], [u + w, y0], [u + w, y1], [u, y1]]); u += w; }
  const g = q.geo(); if (!cap) return g;
  const c = []; const nn = [], uu = []; for (let i = 0; i < n; i++) { const a = pts[i], b = pts[(i + 1) % n]; for (const p of [[0, 0], b, a]) { c.push(p[0] * k, y1, p[1] * k); nn.push(0, 1, 0); uu.push(p[0], p[1]); } }
  const t = new THREE.BufferGeometry(); t.setAttribute("position", new THREE.Float32BufferAttribute(c, 3)); t.setAttribute("normal", new THREE.Float32BufferAttribute(nn, 3)); t.setAttribute("uv", new THREE.Float32BufferAttribute(uu, 2));
  return join([g, t]);
}

export function buildBridge(scene, M) {
  const root = new THREE.Group(); scene.add(root);
  const add = (g, m, par = root) => { const o = new THREE.Mesh(g, m); o.castShadow = o.receiveShadow = true; par.add(o); return o; };
  const clipped = (m, planes) => { const c = m.clone(); c.clippingPlanes = planes; c.clipShadows = true; c.side = THREE.DoubleSide; return c; };

  // ---- islands ----
  const isl = [], pts = stadium(39, 14.6), inner = stadium(37.4, 13);
  for (const sg of [-1, 1]) {
    const g = new THREE.Group(); g.position.set(2, 0, sg * PZ); root.add(g);
    const wall = add(prism(pts, -3, ISL, 1, false), M.concrete, g), wallIn = add(prism(inner.slice().reverse(), -1, ISL, 1, false), M.concrete, g);
    const rim = (() => { const q = new Quads(); for (let i = 0; i < pts.length; i++) { const j = (i + 1) % pts.length; q.quad(V(pts[j][0], ISL, pts[j][1]), V(pts[i][0], ISL, pts[i][1]), V(inner[i][0], ISL, inner[i][1]), V(inner[j][0], ISL, inner[j][1])); } return add(q.geo(), M.slab, g); })();
    const fill = add(prism(inner, -0.5, 0, 1), M.slab, g);
    const fend = [], piles = []; let acc = 0;
    for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length], w = Math.hypot(a[0] - b[0], a[1] - b[1]); for (let d = 0; d < w; d += 0.4) { acc += 0.4; if (acc > 3.1) { acc = 0; const f = d / w, x = lerp(a[0], b[0], f), z = lerp(a[1], b[1], f), ang = Math.atan2(b[1] - a[1], b[0] - a[0]); const bx = new THREE.BoxGeometry(2.1, 1.9, 0.7); bx.rotateY(-ang); bx.translate(x * 1.008, 1.2, z * 1.012); fend.push(bx); const cy = new THREE.CylinderGeometry(0.4, 0.4, 5, 8); cy.translate(x * 0.985, -2, z * 0.97); piles.push(cy); } } }
    const fender = add(join(fend), M.rubber, g);
    // steel tube piles that show before the island exists
    const tubes = []; for (let x = -34; x <= 34; x += 5.6) for (let z = -10; z <= 10; z += 5) { if (Math.hypot(Math.max(0, Math.abs(x) - 26), z) > 12.6) continue; const cy = new THREE.CylinderGeometry(0.75, 0.75, 9, 14); cy.translate(x, -1.5, z); tubes.push(cy); }
    const tube = add(join(tubes), M.rust, g);
    const mesh = []; for (let x = -36.5; x <= 36.5; x += 0.9) { const h = Math.abs(x) < 24.4 ? 12.8 : Math.sqrt(Math.max(0, 169 - (Math.abs(x) - 24.4) ** 2)); if (h > 0.4) for (const y of [0.9, 1.7]) mesh.push(bar(V(x, y, -h), V(x, y, h), 0.09)); } for (let z = -12.6; z <= 12.6; z += 0.9) { const h = 24.4 + Math.sqrt(Math.max(0, 169 - z * z)); for (const y of [1, 1.8]) mesh.push(bar(V(-h, y, z), V(h, y, z), 0.09)); }
    const mat = add(join(mesh), M.rebar, g);
    isl.push({ g, wall, wallIn, rim, fill, fender, tube, mat });
  }

  // ---- pier house between the towers, control rooms at road level ----
  const pierHouse = [];
  for (const sg of [-1, 1]) {
    const g = new THREE.Group(); g.position.set(0, 0, sg * PZ); g.scale.z = -sg; root.add(g); // local +z points to the channel
    const plane = new THREE.Plane(V(0, -1, 0), 100), P = [plane];
    const w = new Quads(); w.box(-14.6, 14.6, ISL, DECK - 2.6, -7.5, 9.4); for (const s of [-1, 1]) { w.box(s > 0 ? 11 : -15.2, s > 0 ? 15.2 : -11, ISL, DECK + 0.6, 1.5, 9.9); }
    add(w.geo(), clipped(M.tile, P), g);
    const open = new Quads(); for (const x of [-7.8, 0, 7.8]) open.box(x - 0.8, x + 0.8, DECK - 5.6, DECK - 2.5, 9.2, 9.46); for (const s of [-1, 1]) for (const y of [4.5, 8, 11]) open.box(s * 13 - 0.7, s * 13 + 0.7, y, y + 1.2, 9.7, 9.96); add(open.geo(), clipped(M.dark, P), g);
    // control rooms
    const box = new Quads(), gl = new Quads(), slab = new Quads();
    for (const s of [-1, 1]) { const x0 = s > 0 ? 13.2 : -20.2, x1 = x0 + 7; box.box(x0, x1, DECK - 0.8, DECK + 1.6, 4.2, 12.6); box.box(x0 + 0.25, x1 - 0.25, DECK + 1.6, DECK + 4.2, 4.5, 12.3); slab.box(x0 - 0.35, x1 + 0.35, DECK + 4.2, DECK + 5.4, 3.9, 13); gl.box(x0 + 0.6, x1 - 0.6, DECK + 1.7, DECK + 4.1, 12.2, 12.42); gl.box(x0 + 0.1, x1 - 0.1, DECK + 1.7, DECK + 4.1, 5.4, 11.6); }
    // lobby on the land side
    for (const s of [-1, 1]) { const x0 = s > 0 ? 13 : -21, x1 = x0 + 8; box.box(x0, x1, DECK - 1, DECK + 1, -22, -4); slab.box(x0 - 0.3, x1 + 0.3, DECK + 4.4, DECK + 5.2, -22.3, -3.7); gl.box(x0 + 0.25, x1 - 0.25, DECK + 1, DECK + 4.4, -21.7, -4); for (let z = -21.8; z < -4; z += 2.9) box.box(x0 + 0.1, x1 - 0.1, DECK + 1, DECK + 4.4, z, z + 0.25); }
    const cab = new THREE.Group(); g.add(cab); add(box.geo(), M.white, cab); add(gl.geo(), M.darkGlass, cab); add(slab.geo(), M.white, cab);
    const br = []; for (const s of [-1, 1]) for (const z of [-20, -12]) br.push(bar(V(s * 14.5, 6.5, -7), V(s * 17, DECK - 1, z), 1.1)); add(join(br), M.white, cab);
    pierHouse.push({ g, plane, cab });
  }

  // ---- towers ----
  const towers = [];
  const outer = (y) => lerp(8.2, 4.1, lin(ISL, BODY, y)); // outer face leans in towards the top
  const D = 3.9;
  for (const sg of [-1, 1]) for (const sx of [-1, 1]) {
    const g = new THREE.Group(); g.position.set(sx * TX, 0, sg * PZ); if (sx < 0) g.rotation.y = Math.PI; root.add(g); // local +x points away from the road
    const pS = new THREE.Plane(V(0, -1, 0), 0), pC = new THREE.Plane(V(0, -1, 0), 0), pLow = new THREE.Plane(V(0, 1, 0), 0);
    const cS = [pS], cC = [pC];
    // raw structure, a little smaller than the finished skin
    const raw = new Quads(); raw.frustum([-3.8, outer(ISL) - 0.2, -D + 0.2, D - 0.2], ISL, [-3.8, outer(BODY) - 0.2, -D + 0.2, D - 0.2], BODY); raw.box(-6.8, -3.8, ISL, 42, -2.5, 2.5); add(raw.geo(), clipped(M.concrete, cS), g);
    // openings in the raw wall
    const holes = new Quads(); for (let y = ISL + 1.6; y < BODY - 3; y += 3.6) for (const z of [-1, 1]) holes.box(-1.1, 0.9, y, y + 2, z > 0 ? D - 0.3 : -D + 0.15, z > 0 ? D - 0.15 : -D + 0.3); add(holes.geo(), clipped(M.dark, cS), g);
    // skin
    const skin = new Quads(); skin.frustum([-4, outer(ISL), -D, D], ISL, [-4, outer(BODY), -D, D], BODY, false); skin.box(-7, -4, ISL, 41.6, -2.7, 2.7); add(skin.geo(), clipped(M.tile, cC), g);
    const wn = new Quads(); for (const y of [13.5, 17, 23.5, 26.8, 33, 36.2, 42, 45.4]) for (const z of [-1, 1]) wn.box(-1.9, -0.8, y, y + 1.1, z > 0 ? D - 0.1 : -D - 0.04, z > 0 ? D + 0.04 : -D + 0.1); add(wn.geo(), clipped(M.dark, cC), g);
    // star lattice on the leaning outer face
    const lat = new Quads(), W = 1.9; const at = (y, z, e = 0.07) => V(outer(y) + e, y, z);
    const strip = (y0, y1) => lat.quad(at(y0, W), at(y0, -W), at(y1, -W), at(y1, W), [[0, y0], [3.8, y0], [3.8, y1], [0, y1]]); strip(ISL + 0.3, 46.4); strip(54, 57.7); add(lat.geo(), clipped(M.lattice, cC), g);
    // balcony room
    const bal = new THREE.Group(); g.add(bal); const bq = new Quads(), bg = new Quads(); bq.box(1, 7.7, 47.4, 49.3, -4.7, 4.7); bq.box(1, 7.7, 52.2, 53.6, -4.7, 4.7); bq.box(1, 6.4, 46.5, 47.4, -3.9, 3.9); bg.box(1, 7.1, 49.3, 52.2, -4.15, 4.15); for (const z of [-4.2, -1.45, 1.3, 4.05]) bq.box(6.95, 7.25, 49.3, 52.2, z, z + 0.2); add(bq.geo(), M.white, bal); add(bg.geo(), M.darkGlass, bal);
    // crown
    const crown = new THREE.Group(); g.add(crown); const rb = new Quads(); rb.box(-4.15, 4.25, BODY, BAND, -4.05, 4.05); rb.frustum([-3.5, 3.6, -3.45, 3.45], BAND + 0.7, [-0.18, 0.28, -0.22, 0.22], APEX); add(rb.geo(), M.roof, crown);
    const cor = new Quads(); cor.box(-4.45, 4.55, BAND, BAND + 0.7, -4.35, 4.35); cor.box(-4.25, 4.35, BODY - 0.25, BODY + 0.05, -4.15, 4.15); add(cor.geo(), M.white, crown);
    const rib = []; for (const [x, z] of [[-3.5, -3.45], [3.6, -3.45], [3.6, 3.45], [-3.5, 3.45]]) rib.push(bar(V(x, BAND + 0.7, z), V(0.05, APEX, 0), 0.24)); add(join(rib), M.dark, crown);
    const nd = new THREE.CylinderGeometry(0.09, 0.2, TIP - APEX + 0.4, 8); nd.translate(0.05, (TIP + APEX) / 2 - 0.2, 0); add(nd, M.rail, crown); const bl = new THREE.SphereGeometry(0.85, 20, 14); bl.translate(0.05, APEX + 2.6, 0); add(bl, M.ball, crown);

    // ---- while building: scaffold, green net, climbing formwork ----
    const site = new THREE.Group(); g.add(site); const sc = [], pk = [], O = 1.25;
    for (let y = ISL; y < BODY + 3; y += 2) { const xo = outer(Math.min(y, BODY)) + O, xi = -8.2, z = D + O; for (const zz of [-z, z]) sc.push(bar(V(xi, y, zz), V(xo, y, zz), 0.07)); for (const xx of [xi, xo]) sc.push(bar(V(xx, y, -z), V(xx, y, z), 0.07)); if (Math.round((y - ISL) / 2) % 2 === 0) { const q = new Quads(); q.box(xi, xo, y - 0.05, y + 0.03, D + 0.35, z); q.box(xi, xo, y - 0.05, y + 0.03, -z, -D - 0.35); q.box(xo - 0.85, xo, y - 0.05, y + 0.03, -z, z); pk.push(q.geo()); }
      const y2 = y + 2, xo2 = outer(Math.min(y2, BODY)) + O; for (let k = 0; k <= 5; k++) for (const zz of [-z, z]) sc.push(bar(V(lerp(xi, xo, k / 5), y, zz), V(lerp(xi, xo2, k / 5), y2, zz), 0.07)); for (let k = 1; k < 4; k++) for (const [a, b] of [[xi, xi], [xo, xo2]]) sc.push(bar(V(a, y, lerp(-z, z, k / 4)), V(b, y2, lerp(-z, z, k / 4)), 0.07)); }
    const cSc = [pS, pLow]; const scaf = add(join(sc), clipped(M.scaf, cSc), site), plank = add(join(pk), clipped(M.plank, cSc), site);
    const nets = []; const r = rng(sg * 7 + sx * 3 + 40); const netAt = (y) => [-8.4, outer(Math.min(y, BODY)) + O + 0.15, -(D + O + 0.15), D + O + 0.15];
    const cloth = new THREE.PlaneGeometry(1, 1, 40, 12); // four sides of rippled cloth, moved with the climb
    const netG = new THREE.Group(); site.add(netG); const netMat = M.net.clone(); netMat.side = THREE.DoubleSide;
    for (let f = 0; f < 4; f++) { const m = add(cloth.clone(), netMat, netG); m.userData.f = f; m.frustumCulled = false; m.userData.seed = r() * 50; nets.push(m); }
    const top = new THREE.Group(); site.add(top);
    { const q = new Quads(), b = new Quads(), rl = [], rb2 = []; const X0 = -8.4, X1 = 7, Z = 5.4; q.box(X0, X1, -0.25, 0, -Z, Z); add(q.geo(), M.plank, top); b.box(-4.3, 5, 0, 3.4, -4.3, -4.05); b.box(-4.3, 5, 0, 3.4, 4.05, 4.3); b.box(-4.5, -4.25, 0, 3.4, -4.3, 4.3); b.box(4.75, 5, 0, 3.4, -4.3, 4.3); add(b.geo(), M.formBlue, top);
      for (let x = -4; x <= 4.6; x += 0.62) for (const z of [-3.7, 3.7]) rb2.push(bar(V(x, 0, z), V(x, 5.2 + r() * 0.7, z), 0.07)); for (let z = -3.7; z <= 3.7; z += 0.62) for (const x of [-4, 4.6]) rb2.push(bar(V(x, 0, z), V(x, 5.2 + r() * 0.7, z), 0.07)); add(join(rb2), M.rebar, top);
      for (const h of [0.55, 1.1]) { for (const z of [-Z, Z]) rl.push(bar(V(X0, h, z), V(X1, h, z), 0.07)); for (const x of [X0, X1]) rl.push(bar(V(x, h, -Z), V(x, h, Z), 0.07)); } for (let x = X0; x <= X1; x += 1.9) for (const z of [-Z, Z]) rl.push(bar(V(x, 0, z), V(x, 1.1, z), 0.07)); add(join(rl), M.craneR, top); }
    towers.push({ g, pS, pC, pLow, bal, crown, site, nets, netAt, netG, top, sg, sx });
  }
  function setTower(t, hs, hc, crown) { // hs structure height, hc skin height (metres above the island)
    const ys = ISL + hs, yc = ISL + hc, full = BODY - ISL; t.pS.constant = Math.min(ys, BODY + 0.01); t.pC.constant = yc >= BODY - 0.05 ? 999 : yc; t.pLow.constant = -(yc - 3); if (hs <= 0.02) t.pS.constant = -50; if (hc <= 0.02) t.pC.constant = -50;
    t.g.visible = hs > 0.02; t.bal.visible = yc > 54; t.crown.visible = crown > 0; t.crown.position.y = 0;
    const busy = hs > 0.02 && hc < full - 0.05; t.site.visible = busy; t.top.visible = hs < full - 0.05; t.top.position.y = ys; t.netG.visible = busy;
    if (busy) { const y1 = Math.min(ys, BODY) + 1.4, y0 = Math.max(ISL + 0.5, y1 - 15); const a = t.netAt(y0), b = t.netAt(y1);
      for (const m of t.nets) { const f = m.userData.f, P = m.geometry.attributes.position, U = m.geometry.attributes.uv; const cx = [[0, 1, 3, 3], [1, 1, 3, 2], [1, 0, 2, 2], [0, 0, 2, 3]][f]; const W = f % 2 ? 11 : 17;
        for (let i = 0; i < P.count; i++) { const u = (i % 41) / 40, v = 1 - Math.floor(i / 41) / 12; const k = v; const xa = lerp(a[cx[0]], b[cx[0]], k), xb = lerp(a[cx[1]], b[cx[1]], k), za = lerp(a[cx[2]], b[cx[2]], k), zb = lerp(a[cx[3]], b[cx[3]], k); const rip = (Math.sin(u * 38 + m.userData.seed) * 0.09 + Math.sin(u * 15 + v * 5 + m.userData.seed * 2) * 0.16) * Math.sin(Math.PI * clamp(u, 0.03, 0.97)); const nx = [0, 1, 0, -1][f], nz = [1, 0, -1, 0][f]; P.setXYZ(i, lerp(xa, xb, u) + nx * rip, lerp(y0, y1, v) - Math.sin(u * 22 + m.userData.seed) * 0.14 * (1 - v), lerp(za, zb, u) + nz * rip); U.setXY(i, u * W, v * (y1 - y0)); }
        P.needsUpdate = U.needsUpdate = true; m.geometry.computeVertexNormals(); } }
  }

  // ---- sky bridges (glass, white belly that curves up in the middle) ----
  const sky = [];
  for (const sg of [-1, 1]) {
    const g = new THREE.Group(); g.position.set(0, 0, sg * PZ); root.add(g); const X = 18.2, N = 28, Z = 3.5; const w = new Quads(), gl = new Quads();
    const belly = (x) => 42.6 - 2.3 * Math.pow(Math.abs(x) / X, 2.2); const prof = (x) => [[Z, 44], [Z + 0.35, 43.4], [Z - 0.1, belly(x) + 0.7], [Z - 1.1, belly(x)], [-Z + 1.1, belly(x)], [-Z + 0.1, belly(x) + 0.7], [-Z - 0.35, 43.4], [-Z, 44]]; const roof = [[-Z, 51], [-Z - 0.35, 51.5], [-Z + 0.5, 52.6], [-1.2, 53.1], [1.2, 53.1], [Z - 0.5, 52.6], [Z + 0.35, 51.5], [Z, 51]];
    for (let i = 0; i < N; i++) { const a = lerp(-X, X, i / N), b = lerp(-X, X, (i + 1) / N); for (const pr of [prof, () => roof]) { const A = pr(a), B = pr(b); for (let k = 0; k < A.length - 1; k++) w.quad(V(b, B[k][1], B[k][0]), V(a, A[k][1], A[k][0]), V(a, A[k + 1][1], A[k + 1][0]), V(b, B[k + 1][1], B[k + 1][0])); } }
    gl.quad(V(-X, 44, Z), V(X, 44, Z), V(X, 51, Z), V(-X, 51, Z)); gl.quad(V(X, 44, -Z), V(-X, 44, -Z), V(-X, 51, -Z), V(X, 51, -Z));
    const wm = M.white.clone(); wm.side = THREE.DoubleSide; add(w.geo(), wm, g); const glass = add(gl.geo(), M.glass, g); const fr = []; for (let x = -X; x <= X + 0.1; x += 4.55) for (const z of [-Z + 0.3, Z - 0.3]) { fr.push(bar(V(x, 44, z), V(x, 51, z), 0.32)); if (x < X - 1) fr.push(bar(V(x, 44, z), V(x + 4.55, 51, z), 0.24)); } add(join(fr), M.steel, g); sky.push({ g, glass });
  }

  // ---- fixed deck, swept along the road ----
  const deck = {}; const vehicles = [];
  const depth = (s) => { const a = Math.abs(s); if (a < 52) return 2.6; const p = [52, 98, 142, 184, 226, 268, 310]; let d = 1e9; for (const q of p) d = Math.min(d, Math.abs(a - q)); const span = a < 98 ? 23 : 21; return 1.7 + 3.4 * Math.pow(clamp(1 - d / span), 2) * (a < 160 ? 1 : 0.5); };
  for (const side of ["s", "n"]) {
    const top = new Quads(), body = new Quads(), rail = [], S0 = 28.2, S1 = HALF, ds = 3; const st = []; for (let s = S0; s <= S1 + 0.1; s += ds) st.push(s);
    const ring = (s) => { const { p, r } = roadAt(side, s), d = depth(s), W = Math.abs(s) < 62 ? 12 : 11.8; const q = (o, y) => p.clone().addScaledVector(r, o).setY(p.y + y); return { a: q(-W, 0), b: q(W, 0), P: [q(W, 1.05), q(W + 0.3, 1.05), q(W + 0.3, -0.75), q(7.6, -1.3), q(6.6, -d), q(-6.6, -d), q(-7.6, -1.3), q(-W - 0.3, -0.75), q(-W - 0.3, 1.05), q(-W, 1.05), q(-W, 0)], p, r }; };
    let prev = ring(st[0]), count = []; for (let i = 1; i < st.length; i++) { const cur = ring(st[i]), v0 = st[i - 1], v1 = st[i]; top.quad(prev.b, prev.a, cur.a, cur.b, [[24, v0], [0, v0], [0, v1], [24, v1]]); const P0 = [prev.b, ...prev.P], P1 = [cur.b, ...cur.P]; for (let k = 0; k < P0.length - 1; k++) body.quad(P0[k], P1[k], P1[k + 1], P0[k + 1]); prev = cur; }
    // flip winding check is done by DoubleSide materials
    const rm = M.road.clone(); rm.side = THREE.DoubleSide; const bm = M.whiteD.clone(); bm.side = THREE.DoubleSide; const mt = add(top.geo(), rm), mb = add(body.geo(), bm); const nseg = st.length - 1;
    // rails and lamps, one group per 12 m so they appear with the deck
    const furn = []; for (let s = 52; s < S1 - 6; s += 12) { const L = [], a = ring(s), b = ring(Math.min(S1, s + 12)); for (const o of [-11.95, 11.95]) { const A = a.p.clone().addScaledVector(a.r, o), B = b.p.clone().addScaledVector(b.r, o); for (const h of [1.35, 1.65]) L.push(bar(A.clone().setY(A.y + h), B.clone().setY(B.y + h), 0.07)); for (let k = 0; k < 6; k++) { const q = A.clone().lerp(B, k / 6); L.push(bar(q.clone().setY(q.y + 1), q.clone().setY(q.y + 1.7), 0.07)); } } if (Math.round((s - 52) / 12) % 2 === 1) { const c = a.p.clone(); L.push(bar(c.clone().setY(c.y), c.clone().setY(c.y + 9.5), 0.17)); for (const o of [-2.6, 2.6]) { const e = c.clone().addScaledVector(a.r, o); L.push(bar(c.clone().setY(c.y + 9.3), e.clone().setY(c.y + 9.8), 0.12)); L.push(bar(e.clone().setY(c.y + 9.8), e.clone().addScaledVector(a.r, Math.sign(o) * 0.9).setY(c.y + 9.8), 0.34, 0.12)); } } const o = add(join(L), M.rail); o.userData.s = s; furn.push(o); }
    // piers of the approach
    const piers = []; for (const s of [98, 142, 184, 226, 268, 310]) { const { p, t } = roadAt(side, s), d = depth(s), wet = side === "s" ? s < 108 : s < 130; const g = new THREE.Group(); g.position.set(p.x, 0, p.z); g.rotation.y = Math.atan2(-t.x, -t.z); const q = new Quads(); const h = p.y - d; q.frustum([-4.2, 4.2, -1.5, 1.5], wet ? 1.6 : 0.5, [-7.4, 7.4, -1.9, 1.9], Math.max(2.3, h)); add(q.geo(), M.concrete, g); if (wet) { const f = new Quads(); f.box(-10.5, 10.5, -2, 1.7, -5, 5); add(f.geo(), M.concrete, g); } root.add(g); piers.push({ g, s }); }
    deck[side] = { mt, mb, nseg, furn, piers, S0, S1, top: 6, body: 6 * 11 };
  }
  function setDeck(side, s) { const d = deck[side], n = Math.round(clamp((s - d.S0) / (d.S1 - d.S0)) * d.nseg); d.mt.visible = d.mb.visible = n > 0; d.mt.geometry.setDrawRange(0, n * d.top); d.mb.geometry.setDrawRange(0, n * d.body); for (const f of d.furn) f.visible = s > f.userData.s + 14; }

  // ---- the two lifting leaves ----
  const leaves = [];
  for (const sg of [-1, 1]) {
    const piv = new THREE.Group(); piv.position.set(0, DECK - 1.7, sg * PIV); root.add(piv); const g = new THREE.Group(); piv.add(g); if (sg < 0) g.rotation.y = Math.PI; // local -z runs to mid channel
    const L = PIV - 0.12, Y = 1.7; const dp = (z) => lerp(4.3, 1.5, Math.pow(clamp(-z / L), 0.75)); const steel = [], fas = new Quads(), plate = new Quads();
    for (const x of [-10.9, -3.7, 3.7, 10.9]) { const N = 14, q = new Quads(); for (let i = 0; i < N; i++) { const z0 = (-L * i) / N, z1 = (-L * (i + 1)) / N, w = Math.abs(x) > 5 ? 0.34 : 0.2; const A = [V(x - w, Y - dp(z0), z0), V(x + w, Y - dp(z0), z0), V(x + w, Y - 0.35, z0), V(x - w, Y - 0.35, z0)], B = [V(x - w, Y - dp(z1), z1), V(x + w, Y - dp(z1), z1), V(x + w, Y - 0.35, z1), V(x - w, Y - 0.35, z1)]; q.quad(A[1], B[1], B[2], A[2]); q.quad(B[0], A[0], A[3], B[3]); q.quad(A[0], B[0], B[1], A[1]); if (i === N - 1) q.quad(B[1], B[0], B[3], B[2]); } steel.push(q.geo()); }
    for (let i = 0; i <= 7; i++) { const z = -0.4 - (L - 0.8) * (i / 7), d = dp(z); for (const y of [Y - 0.6, Y - d + 0.35]) steel.push(bar(V(-10.9, y, z), V(10.9, y, z), 0.3)); if (i < 7) { const z2 = -0.4 - (L - 0.8) * ((i + 1) / 7), d2 = dp(z2); for (const [a, b] of [[-10.9, -3.7], [3.7, 10.9]]) { const f = i % 2 ? [a, b] : [b, a]; steel.push(bar(V(f[0], Y - d + 0.3, z), V(f[1], Y - d2 + 0.3, z2), 0.24)); } } for (const [a, b] of [[-10.9, -3.7], [-3.7, 3.7], [3.7, 10.9]]) { steel.push(bar(V(a, Y - d + 0.35, z), V((a + b) / 2, Y - 0.5, z), 0.14)); steel.push(bar(V(b, Y - d + 0.35, z), V((a + b) / 2, Y - 0.5, z), 0.14)); } }
    for (let x = -9.6; x <= 9.7; x += 1.2) steel.push(bar(V(x, Y - 0.5, -0.2), V(x, Y - 0.5, -L), 0.12, 0.28));
    add(join(steel), M.steel, g);
    for (const x of [-1, 1]) { const X = x * 11.7, N = 14; for (let i = 0; i < N; i++) { const z0 = (-L * i) / N, z1 = (-L * (i + 1)) / N, a = [V(X, Y - dp(z0) + 0.25, z0), V(X, Y - dp(z1) + 0.25, z1), V(X, Y + 1.0, z1), V(X, Y + 1.0, z0)]; fas.quad(...(x > 0 ? a : [a[1], a[0], a[3], a[2]])); const X2 = X - x * 0.45, b = [V(X2, Y, z1), V(X2, Y, z0), V(X2, Y + 1, z0), V(X2, Y + 1, z1)]; fas.quad(...(x > 0 ? b : [b[1], b[0], b[3], b[2]])); const c = [V(X, Y + 1, z0), V(X, Y + 1, z1), V(X2, Y + 1, z1), V(X2, Y + 1, z0)]; fas.quad(...(x > 0 ? c : [c[3], c[2], c[1], c[0]])); } }
    fas.box(-11.6, 11.6, Y - 1.3, Y - 0.02, -L, -L + 0.3); const fm = M.white.clone(); fm.side = THREE.DoubleSide; const fascia = add(fas.geo(), fm, g);
    plate.quad(V(-11.6, Y, 0), V(11.6, Y, 0), V(11.6, Y, -L), V(-11.6, Y, -L), [[0.4, 0], [23.6, 0], [23.6, L], [0.4, L]]); plate.quad(V(11.6, Y - 0.34, 0), V(-11.6, Y - 0.34, 0), V(-11.6, Y - 0.34, -L), V(11.6, Y - 0.34, -L), [[0.4, 0], [0.5, 0], [0.5, 1], [0.4, 1]]); const road = add(plate.geo(), M.road, g);
    const rl = []; for (const x of [-11.45, 11.45]) { for (const h of [1.35, 1.7, 2]) rl.push(bar(V(x, Y + h, -0.4), V(x, Y + h, -L + 0.2), 0.07)); for (let z = -0.4; z > -L; z -= 1.5) rl.push(bar(V(x, Y + 0.9, z), V(x, Y + 2, z), 0.08)); } const rails = add(join(rl), M.rail, g);
    const cw = new Quads(); cw.box(-10, 10, Y - 5.4, Y - 1.2, 0.2, 5.2); add(cw.geo(), M.steel, g);
    leaves.push({ piv, g, road, fascia, rails, sg });
  }
  const setLeaf = (deg, stage) => { for (const l of leaves) { l.piv.rotation.x = l.sg * -1 * THREE.MathUtils.degToRad(deg) * -1; l.piv.visible = stage > 0; l.road.visible = stage > 1; l.fascia.visible = stage > 1; l.rails.visible = stage > 2; } };
  return { root, isl, pierHouse, towers, setTower, sky, deck, setDeck, leaves, setLeaf, BODY, FULL: BODY - ISL };
}
