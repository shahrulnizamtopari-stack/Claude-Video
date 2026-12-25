// Map animation under the MERAH BIRU cards: graded satellite globe, one continuous camera, state fills, pins.
// Every frame is a pure function of time (seek-safe). The globe only renders inside the map windows.
import { createGlobe } from "./globe.js";

const W = 1080, H = 1920;
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const ease = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const eout = (x) => 1 - Math.pow(1 - clamp(x), 3);
const win = (t, a, b, fi = 0.3, fo = 0.25) => clamp((t - a) / fi) * (1 - clamp((t - b + fo) / fo));

const vars = (window.__hyperframes && window.__hyperframes.getVariables && window.__hyperframes.getVariables()) || {};
const g = await createGlobe(document.getElementById("gl"), { W, H, base: "assets/", scale: Number(vars.previewScale) || 1 });
const topo = await (await fetch("assets/geo/countries-10m.json")).json();
const countries = topojson.feature(topo, topo.objects.countries).features;
const ST = (await (await fetch("assets/geo/my-states.json")).json()).features;
const by = (n) => ST.find((f) => f.properties.name === n);

// ---- layers
const borders = g.layer("borders", 0, { lon0: 92, lon1: 140, lat0: -6, lat1: 34, ppd: 80 });
{ const c = borders.ctx; c.strokeStyle = "rgba(255,255,255,.4)"; c.lineWidth = 1.1; c.lineJoin = "round";
  for (const f of countries) { borders.path(f.geometry); c.stroke(); } borders.tex.needsUpdate = true; }

const states = g.layer("states", 1, { lon0: 99, lon1: 120, lat0: 0.5, lat1: 7.8, ppd: 150 });
// close-up windows: crisp land + state lines where the camera goes low
function closeup(name, z, R, own, colour, soft) {
  const L = g.layer(name, z, R), c = L.ctx; c.lineJoin = "round";
  for (const f of ST) { L.path(f.geometry); c.strokeStyle = "rgba(255,255,255,.5)"; c.lineWidth = 4; c.stroke(); }
  for (const n of own) { const f = by(n);
    L.path(f.geometry); c.fillStyle = soft; c.fill("evenodd");
    c.shadowColor = colour; c.shadowBlur = 50; c.strokeStyle = colour === "#e5484d" ? "#ff8a8d" : colour === "#ffffff" ? "#fff" : "#a9c2ff"; c.lineWidth = 9; L.path(f.geometry); c.stroke(); c.stroke(); c.shadowBlur = 0; }
  L.tex.needsUpdate = true; return L;
}
const RP = { lon0: 98.6, lon1: 102.4, lat0: 4.2, lat1: 7.4, ppd: 560 }, RK = { lon0: 100.2, lon1: 103.4, lat0: 1.6, lat1: 4.6, ppd: 620 };
const perR = closeup("perR", 2, RP, ["Perlis"], "#e5484d", "rgba(229,72,77,.92)");
const perW = closeup("perW", 3, RP, ["Perlis"], "#ffffff", "rgba(47,107,255,.95)");
const wp = closeup("wp", 4, RK, ["Kuala Lumpur", "Putrajaya"], "#2f6bff", "rgba(47,107,255,.95)");

// 12 muftis reported in support (MalaysiaGazette, 12 Jul 2024), lit north to south then Borneo
const SUPPORT = [["Kedah"], ["Pulau Pinang"], ["Perak"], ["Kelantan"], ["Terengganu"], ["Pahang"], ["Selangor"], ["Kuala Lumpur", "Putrajaya", "Labuan"], ["Negeri Sembilan"], ["Melaka"], ["Johor"], ["Sabah"]];
const F0 = 18.95, FS = 0.2; // first fill, step (build.py uses the same numbers for the counter and the ticks)
const ROYAL = ["Perlis", "Kedah", "Perak", "Selangor", "Negeri Sembilan", "Johor", "Pahang", "Terengganu", "Kelantan"];
const R0 = 35.45, RS = 0.12;
let lastKey = "";
function paintStates(t) {
  const lv = {}; let mode = "plain";
  if (t < 9.5) { mode = "plain"; const k = clamp((t - 7.3) / 0.3); for (const n of ["Kuala Lumpur", "Putrajaya", "Labuan"]) lv[n] = ["47,107,255", k]; }
  else if (t < 27) { mode = "sup"; SUPPORT.forEach((ns, i) => { const k = clamp((t - F0 - i * FS) / 0.22); for (const n of ns) lv[n] = ["47,107,255", k * 0.92]; });
    lv.Perlis = ["229,72,77", clamp((t - 23.8) / 0.25)]; }
  else { mode = "royal"; ROYAL.forEach((n, i) => (lv[n] = ["238,240,255", clamp((t - R0 - i * RS) / 0.25) * 0.88])); }
  const key = mode + Object.entries(lv).map(([n, v]) => n + v[1].toFixed(2)).join();
  if (key === lastKey) return; lastKey = key;
  const L = states, c = L.ctx; c.clearRect(0, 0, L.OW, L.OH); c.lineJoin = "round";
  for (const f of ST) { L.path(f.geometry); c.fillStyle = "rgba(20,30,66,.55)"; c.fill("evenodd");
    const v = lv[f.properties.name]; if (v && v[1] > 0) { c.fillStyle = `rgba(${v[0]},${v[1]})`; c.fill("evenodd"); }
    c.strokeStyle = "rgba(255,255,255,.6)"; c.lineWidth = 1.8; c.stroke(); }
  L.tex.needsUpdate = true;
}

// ---- KL -> Perlis: the objection travels north
const line = g.ribbon([[101.69, 3.14], [100.9, 4.9], [100.24, 6.45]], { color: 0xff6f74, width: 2.6, dash: 22, seg: 20 });

// ---- camera [t, lat, lon, dist, tilt, yShift]
const PL = [6.5, 99.86, 0.125, 6, 0.16]; // Perlis sits right of centre, portraits on the left
const K = [
  [4.4, 12, 84, 6.6, 0, -0.04], [5.3, 9, 98, 5.8, 0, -0.04], [7.3, 4.2, 109.4, 1.42, 4, 0.14], [7.7, 4.1, 109.0, 1.36, 4, 0.14],
  [8.75, 3.04, 101.72, 0.115, 8, 0.12], [9.4, 3.04, 101.72, 0.105, 8, 0.12],
  [17.9, 4.2, 103.5, 1.5, 0, 0.13], [18.85, 4.15, 102.3, 0.86, 0, 0.13], [20.65, 4.15, 102.4, 0.8, 0, 0.13], [21.4, 4.3, 109.35, 1.34, 0, 0.15], [23.65, 4.3, 109.35, 1.27, 0, 0.15],
  [24.75, ...PL], [27.2, PL[0], PL[1], 0.112, 6, 0.16],
  [31.4, PL[0], PL[1], 0.15, 6, 0.16], [32.2, ...PL], [34.75, PL[0], PL[1], 0.115, 6, 0.16],
  [36.0, 4.05, 102.0, 0.68, 0, 0.13], [39.5, 4.05, 102.0, 0.64, 0, 0.13],
];
const ZP = [[5.14, -0.1, 0.3], [26.23, -0.14, 0.4], [32.34, -0.08, 0.3], [36.7, -0.06, 0.4]];
function cam(t) {
  let i = 0; while (i < K.length - 2 && t > K[i + 1][0]) i++;
  const A = K[i], B = K[i + 1], u = ease(clamp((t - A[0]) / (B[0] - A[0]))), L = (k) => A[k] + (B[k] - A[k]) * u;
  let m = 0; for (const [a, amt, hold] of ZP) { const x = t - a + 0.06; if (x < 0 || x > hold + 1.2) continue; m += amt * ease(clamp(x / 0.24)) * (1 - ease(clamp((x - 0.24 - hold) / 0.96))); }
  return { lat: L(1), lon: L(2), dist: Math.exp(Math.log(A[3]) + (Math.log(B[3]) - Math.log(A[3])) * u) * (1 + m), tilt: L(4), yShift: L(5) };
}

// ---- pins
const wrap = document.getElementById("pins");
const PINS = [
  { at: [5.28, 115.22], txt: "LABUAN", a: 7.35, b: 8.05, up: 1 }, { at: [3.139, 101.687], txt: "KUALA LUMPUR", a: 8.3, b: 9.3 }, { at: [2.93, 101.69], txt: "PUTRAJAYA", a: 8.45, b: 9.3 },
  { at: [6.5, 100.25], txt: "PERLIS", a: 24.5, b: 26.85, red: 1, below: 1 }, { at: [6.5, 100.25], txt: "PERLIS", a: 31.85, b: 34.9, below: 1 },
].map((p) => { const el = document.createElement("div"); el.className = "mpin" + (p.red ? " red" : "") + (p.below ? " below" : "") + (p.up ? " up" : "");
  el.innerHTML = `<i class="ring"></i><i class="ring"></i><i class="dot"></i><b>${p.txt}</b>`; wrap.appendChild(el); return { ...p, el, rings: el.querySelectorAll(".ring") }; });

// ---- windows in which the globe is visible [start, end, fadeIn, fadeOut]
const WIN = [[4.62, 9.36, 0.22, 0.2], [18.0, 26.95, 0.22, 0.2], [31.55, 39.38, 0.22, 0.2]];
const world = document.getElementById("world-in");
function renderAt(t) {
  let vis = 0; for (const [a, b, fi, fo] of WIN) vis = Math.max(vis, win(t, a, b, fi, fo));
  world.style.opacity = vis; wrap.style.display = vis > 0 ? "block" : "none";
  if (vis <= 0) return;
  paintStates(t); g.setView(cam(t));
  const near = (a, b) => win(t, a, b, 0.35, 0.35);
  perR.mesh.material.opacity = near(24.1, 27.3); perR.mesh.visible = perR.mesh.material.opacity > 0;
  perW.mesh.material.opacity = near(31.2, 35.5); perW.mesh.visible = perW.mesh.material.opacity > 0;
  wp.mesh.material.opacity = near(8.1, 9.9); wp.mesh.visible = wp.mesh.material.opacity > 0;
  line.u.op.value = near(23.7, 25.6); line.u.prog.value = ease(clamp((t - 23.75) / 0.95)); line.u.off.value = -t * 0.6; line.mesh.visible = line.u.op.value > 0;
  g.render();
  for (const p of PINS) {
    const k = win(t, p.a, p.b, 0.18, 0.18); if (k <= 0) { p.el.style.display = "none"; continue; }
    const s = g.project(p.at[0], p.at[1]); p.el.style.display = "block"; p.el.style.opacity = k;
    p.el.style.left = s.x + "px"; p.el.style.top = s.y + "px"; p.el.style.transform = `scale(${0.6 + 0.4 * eout((t - p.a) / 0.22)})`;
    p.rings.forEach((r, i) => { const u = ((t - p.a) / 1.3 + i * 0.5) % 1; r.style.transform = `scale(${0.6 + u * 4.2})`; r.style.opacity = 0.85 * (1 - u); });
  }
}
window.__renderAt = renderAt;
window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
renderAt(0);
window.__resolveWorld();
