// Two WebGL layers under the MERAH BIRU cards: the satellite map (globe.js) and the 3D ECRL simulation (sim.js + shots.js).
// Every frame is a pure function of time (seek-safe). Each layer only renders inside its own windows.
import { createGlobe } from "./globe.js";
import { createSim, clamp, ease, eout } from "./sim.js";
import { makeShots, SIM, CARD } from "./shots.js";
const W = 1080, H = 1920, $ = (i) => document.getElementById(i);
const win = (t, a, b, fi = 0.3, fo = 0.25) => clamp((t - a) / fi) * (1 - clamp((t - b + fo) / fo));
const vars = (window.__hyperframes && window.__hyperframes.getVariables && window.__hyperframes.getVariables()) || {}, scale = Number(vars.previewScale) || 1;
await Promise.all(["900 40px Inter", "italic 900 40px Inter"].map((f) => document.fonts.load(f)));
const g = await createGlobe($("gl"), { W, H, base: "assets/", scale, patches: [
  { url: "tex/tganu.jpg", lon0: 102.2, lon1: 103.8, lat0: 3.9, lat1: 6.1, feather: 0.24 }, { url: "tex/kt.jpg", lon0: 102.86, lon1: 103.34, lat0: 4.95, lat1: 5.5, feather: 0.12 }] });
const sim = createSim($("sim"), { W, H, scale }), simAt = makeShots(sim);

// state outline (wide shot only)
const ST = (await (await fetch("assets/geo/my-states.json")).json()).features;
const out = g.layer("tganu", 2, { lon0: 101.4, lon1: 104, lat0: 3.4, lat1: 6.4, ppd: 620 });
{ const c = out.ctx, own = ST.find((f) => f.properties.name === "Terengganu"); c.lineJoin = "round"; for (const f of ST) { out.path(f.geometry); c.strokeStyle = "rgba(255,255,255,.35)"; c.lineWidth = 3; c.stroke(); }
  out.path(own.geometry); c.fillStyle = "rgba(47,107,255,.16)"; c.fill("evenodd"); c.shadowColor = "#5b8cff"; c.shadowBlur = 30; c.strokeStyle = "#c4d5ff"; c.lineWidth = 6; c.stroke(); c.shadowBlur = 0; out.tex.needsUpdate = true; }

// places [lat, lon]: city centre (Pasar Payang), the station (ms.wikipedia coordinates), Kuala Berang (Hulu Terengganu)
const KT = [5.3363, 103.136], DG = [5.1733, 103.0977], HT = [5.073, 103.013];
const K = [ // [t, lat, lon, dist, tilt, yShift]
  [5.0, 4.7, 103.0, 0.17, 0, 0.06], [6.35, 5.318, 103.135, 0.0165, 14, 0.06], [7.5, 5.318, 103.135, 0.0158, 14, 0.06], [8.7, 5.249, 103.118, 0.0212, 12, 0.055], [13.1, 5.249, 103.118, 0.0196, 12, 0.055],
  [18.6, 5.0, 103.02, 0.138, 0, 0.0], [22.5, 5.0, 103.02, 0.131, 0, 0.0],
  [32.7, 5.176, 103.095, 0.0135, 8, 0.02], [34.3, 5.2, 103.114, 0.0275, 6, 0.0], [37.4, 5.2, 103.114, 0.0265, 6, 0.0]];
const ZP = [[10.9, -0.07, 0.35], [21.0, -0.06, 0.5], [33.4, -0.06, 0.4]];
function cam(t) { let i = 0; while (i < K.length - 2 && t > K[i + 1][0]) i++; const A = K[i], B = K[i + 1], u = ease((t - A[0]) / (B[0] - A[0])), L = (k) => A[k] + (B[k] - A[k]) * u;
  let m = 0; for (const [a, amt, hold] of ZP) { const x = t - a + 0.06; if (x < 0 || x > hold + 1.2) continue; m += amt * ease(x / 0.24) * (1 - ease((x - 0.24 - hold) / 0.96)); }
  return { lat: L(1), lon: L(2), dist: Math.exp(Math.log(A[3]) + (Math.log(B[3]) - Math.log(A[3])) * u) * (1 + m), tilt: L(4), yShift: L(5) }; }

// lines are drawn in SVG from projected points: crisp at any zoom
const NS = "http://www.w3.org/2000/svg", svg = document.createElementNS(NS, "svg"); svg.setAttribute("width", W); svg.setAttribute("height", H); svg.style.cssText = "position:absolute;left:0;top:0"; const wrap = $("pins"); wrap.appendChild(svg);
// schematic routes [lat, lon] (labelled "lakaran" on screen): the earlier idea along the coast, and the inland one
const COAST = [[5.76, 102.5], [5.66, 102.7], [5.53, 102.88], [5.41, 103.03], [5.31, 103.115], [5.15, 103.2], [4.98, 103.29], [4.78, 103.385], [4.58, 103.42], [4.4, 103.44], [4.24, 103.4]];
const INLAND = [[5.7, 102.44], [5.56, 102.6], [5.44, 102.74], [5.33, 102.91], [5.25, 103.02], [5.1733, 103.0977], [5.05, 103.155], [4.88, 103.205], [4.68, 103.25], [4.46, 103.29], [4.24, 103.33]];
const smooth = (P) => { const o = []; for (let i = 0; i < P.length - 1; i++) { const a = P[Math.max(0, i - 1)], b = P[i], c = P[i + 1], d = P[Math.min(P.length - 1, i + 2)]; for (let k = 0; k < 12; k++) { const u = k / 12, f = (j) => 0.5 * (2 * b[j] + (c[j] - a[j]) * u + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * u * u + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * u * u * u); o.push([f(0), f(1)]); } } o.push(P[P.length - 1]); return o; };
const cs = smooth(COAST), is = smooth(INLAND);
const LINES = [
  { p: () => smooth([KT, [5.262, 103.128], DG]), col: "#ffffff", w: 9, dash: "4 20", a: 7.55, b: 12.9, d0: 7.62, d: 0.75 },
  { p: () => cs, col: "#e5484d", w: 11, dash: "22 18", a: 19.1, b: 22.5, d0: 19.15, d: 1.0, fade: [21.0, 0.6] },
  { p: (t) => { const u = ease((t - 20.95) / 0.7); return cs.map((q, i) => [q[0] + (is[i][0] - q[0]) * u, q[1] + (is[i][1] - q[1]) * u]); }, col: "#5b8cff", w: 15, a: 20.93, b: 22.5, d0: 0, d: 0.01, glow: 1 },
  { p: () => [DG, KT], col: "#8fb0ff", w: 10, a: 34.85, b: 37.5, d0: 34.9, d: 0.4, glow: 1 }, { p: () => [DG, HT], col: "#8fb0ff", w: 10, a: 35.9, b: 37.5, d0: 35.95, d: 0.4, glow: 1 },
].map((l) => { const e = document.createElementNS(NS, "path"); e.setAttribute("fill", "none"); e.setAttribute("stroke", l.col); e.setAttribute("stroke-width", l.w); e.setAttribute("stroke-linecap", "round"); e.setAttribute("stroke-linejoin", "round"); if (l.dash) e.setAttribute("stroke-dasharray", l.dash); if (l.glow) e.style.filter = `drop-shadow(0 0 14px ${l.col})`; svg.appendChild(e); return { ...l, e }; });

const move = (t) => { const u = ease((t - 7.62) / 0.8); return [KT[0] + (DG[0] - KT[0]) * u, KT[1] + (DG[1] - KT[1]) * u + 0.012 * Math.sin(u * Math.PI)]; };
const PINS = [
  { at: () => KT, txt: "KUALA TERENGGANU", a: 6.07, b: 12.8 }, { at: move, txt: "", a: 7.55, b: 12.8, red: 1 }, { at: () => DG, txt: "KG DURIAN GULING", a: 8.42, b: 12.8, red: 1, nodot: 1, below: 1 },
  { at: () => [5.35, 103.137], txt: "KT", a: 19.0, b: 22.4 },
  { at: () => DG, txt: "DURIAN GULING", a: 32.95, b: 37.3, red: 1 }, { at: () => KT, txt: "KUALA TERENGGANU", a: 34.95, b: 37.3 }, { at: () => HT, txt: "HULU TERENGGANU", a: 36.05, b: 37.3, below: 1 },
].map((p) => { const el = document.createElement("div"); el.className = "mpin" + (p.red ? " red" : "") + (p.below ? " below" : ""); el.innerHTML = (p.nodot ? "" : `<i class="ring"></i><i class="ring"></i><i class="dot"></i>`) + (p.txt ? `<b>${p.txt}</b>` : ""); wrap.appendChild(el); return { ...p, el, rings: el.querySelectorAll(".ring") }; });

const WIN = [[5.02, 12.86, 0.16, 0.12], [18.7, 22.4, 0.2, 0.16], [32.72, 37.32, 0.2, 0.12]];
const wGl = $("gl"), wSim = $("sim"), shade = $("shade"), RR = ([x, y, w, h], r = 34) => `M${x + r} ${y}h${w - 2 * r}a${r} ${r} 0 0 1 ${r} ${r}v${h - 2 * r}a${r} ${r} 0 0 1 ${-r} ${r}h${-(w - 2 * r)}a${r} ${r} 0 0 1 ${-r} ${-r}v${-(h - 2 * r)}a${r} ${r} 0 0 1 ${r} ${-r}z`;
const LAST = SIM[SIM.length - 1][0];
function renderAt(t) {
  const so = simAt(t); wSim.style.opacity = so; wSim.style.visibility = so > 0 ? "visible" : "hidden"; wSim.style.clipPath = t >= LAST ? `path("${RR(CARD.a)}${RR(CARD.b)}")` : "none";
  let vis = 0; for (const [a, b, fi, fo] of WIN) vis = Math.max(vis, win(t, a, b, fi, fo));
  wGl.style.opacity = vis; wGl.style.visibility = vis > 0 ? "visible" : "hidden"; wrap.style.display = vis > 0 ? "block" : "none"; wrap.style.opacity = vis; shade.style.opacity = t >= LAST - 0.05 ? 0 : Math.max(so, vis);
  if (vis <= 0) return;
  g.setView(cam(t)); out.mesh.material.opacity = win(t, 18.5, 22.8, 0.1, 0.1) + 0.7 * (1 - clamp((t - 5.1) / 0.8)) * (t < 7 ? 1 : 0); out.mesh.visible = out.mesh.material.opacity > 0.01; g.render();
  for (const l of LINES) { const k = win(t, l.a, l.b, 0.1, 0.15) * (l.fade ? 1 - 0.62 * clamp((t - l.fade[0]) / l.fade[1]) : 1); l.e.style.display = k > 0 ? "block" : "none"; if (k <= 0) continue;
    const P = l.p(t), n = ease((t - l.d0) / l.d) * (P.length - 1), pts = P.slice(0, Math.floor(n) + 1); if (n < P.length - 1) { const f = n % 1, a = P[Math.floor(n)], b = P[Math.floor(n) + 1]; pts.push([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]); }
    l.e.setAttribute("d", pts.map((q, i) => { const s = g.project(q[0], q[1]); return (i ? "L" : "M") + s.x.toFixed(1) + " " + s.y.toFixed(1); }).join("")); l.e.style.opacity = k; if (l.dash) l.e.setAttribute("stroke-dashoffset", (-t * 26).toFixed(1)); }
  for (const p of PINS) { const k = win(t, p.a, p.b, 0.14, 0.14); if (k <= 0) { p.el.style.display = "none"; continue; }
    const s = g.project(...p.at(t)); p.el.style.display = "block"; p.el.style.opacity = k; p.el.style.left = s.x + "px"; p.el.style.top = s.y + "px"; p.el.style.transform = `scale(${0.6 + 0.4 * sim.back((t - p.a) / 0.3)})`;
    p.rings.forEach((r, i) => { const u = ((t - p.a) / 1.3 + i * 0.5) % 1; r.style.transform = `scale(${0.6 + u * 4.2})`; r.style.opacity = 0.85 * (1 - u); }); }
}
window.__renderAt = renderAt;
window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
renderAt(0);
window.__resolveWorld();
