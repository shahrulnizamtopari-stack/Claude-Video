// Two WebGL layers under the MERAH BIRU cards: the satellite map (globe.js) and the 3D worlds (sim.js + shots.js).
// Every frame is a pure function of time (seek-safe). Each layer only renders inside its own windows.
import { createGlobe } from "./globe.js";
import { createSim, clamp, ease, eout } from "./sim.js";
import { makeShots, SIM, CARD } from "./shots.js";
const W = 1080, H = 1920, $ = (i) => document.getElementById(i);
const win = (t, a, b, fi = 0.3, fo = 0.25) => clamp((t - a) / fi) * (1 - clamp((t - b + fo) / fo));
const vars = (window.__hyperframes && window.__hyperframes.getVariables && window.__hyperframes.getVariables()) || {}, scale = Number(vars.previewScale) || 1;
await Promise.all(["900 40px Inter", "italic 900 40px Inter"].map((f) => document.fonts.load(f)));
const g = await createGlobe($("gl"), { W, H, base: "assets/", scale, patches: [
  { url: "tex/utara.jpg", lon0: 98.9, lon1: 102.1, lat0: 3.6, lat1: 7.2, feather: 0.3 }, { url: "tex/lgk.jpg", lon0: 99.55, lon1: 100.05, lat0: 6.12, lat1: 6.52, feather: 0.06 }] });
const sim = createSim($("sim"), { W, H, scale }), simAt = makeShots(sim);

// state outline (wide shot only)
const ST = (await (await fetch("assets/geo/my-states.json")).json()).features;
const out = g.layer("states", 2, { lon0: 99.3, lon1: 104.6, lat0: 1.0, lat1: 7.0, ppd: 420 });
{ const c = out.ctx, own = ST.find((f) => f.properties.name === "Kedah"); c.lineJoin = "round"; for (const f of ST) { out.path(f.geometry); c.strokeStyle = "rgba(255,255,255,.35)"; c.lineWidth = 3; c.stroke(); }
  out.path(own.geometry); c.fillStyle = "rgba(47,107,255,.16)"; c.fill("evenodd"); c.shadowColor = "#5b8cff"; c.shadowBlur = 30; c.strokeStyle = "#c4d5ff"; c.lineWidth = 6; c.stroke(); c.shadowBlur = 0; out.tex.needsUpdate = true; }

// place [lat, lon]: Masjid A'ishah area, Padang Matsirat, Langkawi (approximate)
const LGK = [6.352, 99.728];
const K = [[5.7, 4.6, 101.2, 0.16, 0, 0.04], [7.05, 6.33, 99.82, 0.0062 * 5, 10, 0.03], [9.6, 6.335, 99.815, 0.0285, 12, 0.03]]; // [t, lat, lon, dist, tilt, yShift]
const ZP = [[7.95, -0.07, 0.4]];
function cam(t) { let i = 0; while (i < K.length - 2 && t > K[i + 1][0]) i++; const A = K[i], B = K[i + 1], u = ease((t - A[0]) / (B[0] - A[0])), L = (k) => A[k] + (B[k] - A[k]) * u;
  let m = 0; for (const [a, amt, hold] of ZP) { const x = t - a + 0.06; if (x < 0 || x > hold + 1.2) continue; m += amt * ease(x / 0.24) * (1 - ease((x - 0.24 - hold) / 0.96)); }
  return { lat: L(1), lon: L(2), dist: Math.exp(Math.log(A[3]) + (Math.log(B[3]) - Math.log(A[3])) * u) * (1 + m), tilt: L(4), yShift: L(5) }; }

// lines are drawn in SVG from projected points: crisp at any zoom
const NS = "http://www.w3.org/2000/svg", svg = document.createElementNS(NS, "svg"); svg.setAttribute("width", W); svg.setAttribute("height", H); svg.style.cssText = "position:absolute;left:0;top:0"; const wrap = $("pins"); wrap.appendChild(svg);
const smooth = (P) => { const o = []; for (let i = 0; i < P.length - 1; i++) { const a = P[Math.max(0, i - 1)], b = P[i], c = P[i + 1], d = P[Math.min(P.length - 1, i + 2)]; for (let k = 0; k < 12; k++) { const u = k / 12, f = (j) => 0.5 * (2 * b[j] + (c[j] - a[j]) * u + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * u * u + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * u * u * u); o.push([f(0), f(1)]); } } o.push(P[P.length - 1]); return o; };
const LINES = [
].map((l) => { const e = document.createElementNS(NS, "path"); e.setAttribute("fill", "none"); e.setAttribute("stroke", l.col); e.setAttribute("stroke-width", l.w); e.setAttribute("stroke-linecap", "round"); e.setAttribute("stroke-linejoin", "round"); if (l.dash) e.setAttribute("stroke-dasharray", l.dash); if (l.glow) e.style.filter = `drop-shadow(0 0 14px ${l.col})`; svg.appendChild(e); return { ...l, e }; });

const PINS = [
  { at: () => LGK, txt: "LANGKAWI", a: 6.62, b: 9.4 },
].map((p) => { const el = document.createElement("div"); el.className = "mpin" + (p.red ? " red" : "") + (p.below ? " below" : ""); el.innerHTML = (p.nodot ? "" : `<i class="ring"></i><i class="ring"></i><i class="dot"></i>`) + (p.txt ? `<b>${p.txt}</b>` : ""); wrap.appendChild(el); return { ...p, el, rings: el.querySelectorAll(".ring") }; });

const WIN = [[5.84, 9.5, 0.16, 0.18]];
const wGl = $("gl"), wSim = $("sim"), shade = $("shade"), RR = ([x, y, w, h], r = 34) => `M${x + r} ${y}h${w - 2 * r}a${r} ${r} 0 0 1 ${r} ${r}v${h - 2 * r}a${r} ${r} 0 0 1 ${-r} ${r}h${-(w - 2 * r)}a${r} ${r} 0 0 1 ${-r} ${-r}v${-(h - 2 * r)}a${r} ${r} 0 0 1 ${r} ${-r}z`;
const LAST = SIM[SIM.length - 1][0];
function renderAt(t) {
  const so = simAt(t); wSim.style.opacity = so; wSim.style.visibility = so > 0 ? "visible" : "hidden"; wSim.style.clipPath = t >= LAST ? `path("${RR(CARD.a)}${RR(CARD.b)}")` : "none";
  let vis = 0; for (const [a, b, fi, fo] of WIN) vis = Math.max(vis, win(t, a, b, fi, fo));
  wGl.style.opacity = vis; wGl.style.visibility = vis > 0 ? "visible" : "hidden"; wrap.style.display = vis > 0 ? "block" : "none"; wrap.style.opacity = vis; shade.style.opacity = t >= LAST - 0.05 ? 0 : Math.max(so, vis);
  if (vis <= 0) return;
  g.setView(cam(t)); out.mesh.material.opacity = 1 - clamp((t - 6.35) / 0.5); out.mesh.visible = out.mesh.material.opacity > 0.01; g.render();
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
