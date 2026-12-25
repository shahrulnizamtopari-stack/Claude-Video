// All materials and their procedural textures (nothing here comes from a photo).
import { THREE, canvas, speckle, blotch, rng } from "./util.js";
const S = (o) => new THREE.MeshStandardMaterial(o);

function star(g, x, y, r, n, inner, rot) { g.beginPath(); for (let i = 0; i < n * 2; i++) { const a = rot + (i * Math.PI) / n, q = i % 2 ? r * inner : r; g[i ? "lineTo" : "moveTo"](x + Math.cos(a) * q, y + Math.sin(a) * q); } g.closePath(); }
// The towers' Islamic star lattice: a round eight-sided heart ringed by five-pointed stars.
function latticeTile(g, w) {
  const r = rng(5); g.fillStyle = "#d9d6cd"; g.fillRect(0, 0, w, w); speckle(g, w, w, 6000, 0.08, r);
  const b = w * 0.085; g.strokeStyle = "#29342f"; g.lineJoin = "miter"; const lw = w * 0.031; g.lineWidth = lw;
  const c = w / 2, R = (w - 2 * b) / 2;
  star(g, c, c, R * 0.46, 8, 0.87, Math.PI / 8); g.stroke();
  for (let i = 0; i < 8; i++) {
    const a = (i * Math.PI) / 4 + Math.PI / 8, x = c + Math.cos(a) * R * 0.71, y = c + Math.sin(a) * R * 0.71; star(g, x, y, R * 0.3, 5, 0.46, a + Math.PI); g.stroke();
    const a2 = a + Math.PI / 8, k = i % 2 ? 1.36 : 0.98; g.beginPath(); g.moveTo(c + Math.cos(a2) * R * 0.44, c + Math.sin(a2) * R * 0.44); g.lineTo(c + Math.cos(a2) * R * 0.66, c + Math.sin(a2) * R * 0.66); g.stroke();
    g.beginPath(); g.moveTo(c + Math.cos(a2) * R * 0.86, c + Math.sin(a2) * R * 0.86); g.lineTo(c + Math.cos(a2) * R * k, c + Math.sin(a2) * R * k); g.stroke();
  }
  for (const [x, y] of [[b, b], [w - b, b], [b, w - b], [w - b, w - b]]) { star(g, x, y, R * 0.3, 8, 0.7, 0); g.stroke(); }
  g.fillStyle = "#29342f"; g.fillRect(0, 0, b, w); g.fillRect(w - b, 0, b, w); g.fillRect(0, 0, w, lw * 0.6); g.fillRect(0, w - lw * 0.6, w, lw * 0.6);
  g.strokeStyle = "rgba(170,184,172,0.7)"; g.lineWidth = w * 0.007; for (const x of [b / 2, w - b / 2]) { g.beginPath(); for (let i = 0; i <= 60; i++) g[i ? "lineTo" : "moveTo"](x + Math.sin((i / 60) * Math.PI * 6) * b * 0.26, (i / 60) * w); g.stroke(); }
}
function panels(base, line, pw, ph, vary) { return (g, w, h) => { const r = rng(9); g.fillStyle = base; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += ph) for (let x = 0; x < w; x += pw) { const v = r() < 0.5 ? 0 : 255; g.fillStyle = `rgba(${v},${v},${v},${r() * vary})`; g.fillRect(x, y, pw, ph); } speckle(g, w, h, 9000, 0.06, r); for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(96,88,70,${0.03 + r() * 0.06})`; g.fillRect(r() * w, r() * h, 1 + r() * 4, h * (0.1 + 0.4 * r())); } g.strokeStyle = line; g.lineWidth = 1.5; for (let y = 0; y <= h; y += ph) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); } for (let x = 0; x <= w; x += pw) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); } }; }
function concrete(g, w, h) { const r = rng(3); g.fillStyle = "#99958c"; g.fillRect(0, 0, w, h); blotch(g, w, h, 60, ["70,68,62", "190,186,176"], r, 20, 110, 0.16); speckle(g, w, h, 16000, 0.12, r); g.strokeStyle = "rgba(50,48,44,.55)"; g.lineWidth = 2; for (let y = 0; y <= h; y += h / 2) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); } g.strokeStyle = "rgba(60,58,52,.28)"; g.lineWidth = 1; for (let x = 0; x <= w; x += w / 5) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); } g.fillStyle = "rgba(35,33,30,.6)"; for (let y = h / 8; y < h; y += h / 4) for (let x = w / 10; x < w; x += w / 5) { g.beginPath(); g.arc(x, y, 2.2, 0, 7); g.fill(); } for (let i = 0; i < 26; i++) { g.fillStyle = `rgba(60,56,48,${0.05 + r() * 0.08})`; g.fillRect(r() * w, r() * h, 2 + r() * 5, h * 0.3 * r()); } }
function slab(g, w, h) { const r = rng(4); g.fillStyle = "#b3aa99"; g.fillRect(0, 0, w, h); blotch(g, w, h, 70, ["92,84,70", "205,196,178", "120,92,62"], r, 20, 120, 0.17); speckle(g, w, h, 20000, 0.12, r); g.strokeStyle = "rgba(70,64,54,.4)"; g.lineWidth = 2; g.strokeRect(0, 0, w, h); }
function net(g, w, h) { const r = rng(6); g.fillStyle = "#1f6b44"; g.fillRect(0, 0, w, h); blotch(g, w, h, 40, ["16,66,42", "50,130,84"], r, 30, 110, 0.2); g.strokeStyle = "rgba(8,40,24,.55)"; g.lineWidth = 2; for (let x = 0; x <= w; x += w / 4) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); } for (let y = 0; y <= h; y += h / 2) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); } speckle(g, w, h, 14000, 0.1, r, 1, 1); }
function louvre(g, w, h) { const r = rng(7); g.fillStyle = "#4a2a1c"; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 8) { g.fillStyle = "#7a4a30"; g.fillRect(0, y, w, 4); g.fillStyle = "rgba(20,8,4,.6)"; g.fillRect(0, y + 6, w, 2); } g.fillStyle = "#2f1a12"; for (let x = 0; x <= w; x += w / 4) g.fillRect(x - 3, 0, 6, h); for (let y = 0; y <= h; y += h / 2) g.fillRect(0, y - 3, w, 6); speckle(g, w, h, 4000, 0.12, r); }
function road(g, w, h) { // 24 m wide: footpath, two lanes, median, two lanes, footpath
  const r = rng(8), m = w / 24; g.fillStyle = "#56575a"; g.fillRect(0, 0, w, h); blotch(g, w, h, 60, ["40,40,42", "120,118,114"], r, 20, 90, 0.12); speckle(g, w, h, 26000, 0.13, r);
  g.fillStyle = "rgba(30,30,32,.12)"; for (const x of [4.3, 6.3, 7.8, 9.8, 14.2, 16.2, 17.7, 19.7]) g.fillRect(x * m - m * 0.3, 0, m * 0.6, h);
  g.fillStyle = "#bdb7a9"; g.fillRect(0, 0, 2.6 * m, h); g.fillRect(21.4 * m, 0, 2.6 * m, h); g.fillStyle = "#d8d5cc"; g.fillRect(11.2 * m, 0, 1.6 * m, h); g.fillStyle = "#8c8a80"; g.fillRect(11.55 * m, 0, 0.9 * m, h);
  g.fillStyle = "#e9e7e0"; g.fillRect(3.1 * m, 0, 0.14 * m, h); g.fillRect(20.8 * m, 0, 0.14 * m, h); g.fillRect(10.8 * m, 0, 0.12 * m, h); g.fillRect(13.1 * m, 0, 0.12 * m, h);
  for (let y = 0; y < h; y += h / 2) { g.fillRect(7 * m, y, 0.14 * m, h * 0.18); g.fillRect(16.9 * m, y, 0.14 * m, h * 0.18); }
}
function facade(base, glass, cols, rows, ww, wh, band) { return (g, w, h) => { const r = rng(cols * 31 + rows); g.fillStyle = base; g.fillRect(0, 0, w, h); speckle(g, w, h, 5000, 0.07, r); const cw = w / cols, ch = h / rows; for (let y = 0; y < rows; y++) { if (band) { g.fillStyle = band; g.fillRect(0, (y + 0.84) * ch, w, ch * 0.16); } for (let x = 0; x < cols; x++) { g.fillStyle = glass; const k = 0.75 + r() * 0.5; g.globalAlpha = Math.min(1, k); g.fillRect((x + (1 - ww) / 2) * cw, (y + 0.16) * ch, cw * ww, ch * wh); g.globalAlpha = 1; g.fillStyle = "rgba(255,255,255,.10)"; g.fillRect((x + (1 - ww) / 2) * cw, (y + 0.16) * ch, cw * ww, ch * 0.05); if (r() < 0.13) { g.fillStyle = "rgba(235,225,200,.35)"; g.fillRect((x + (1 - ww) / 2) * cw, (y + 0.16) * ch, cw * ww * 0.5, ch * wh); } } } }; }
function curtain(g, w, h) { const r = rng(12); g.fillStyle = "#3f6f77"; g.fillRect(0, 0, w, h); for (let y = 0; y < 4; y++) for (let x = 0; x < 8; x++) { g.fillStyle = r() < 0.5 ? `rgba(15,42,50,${r() * 0.5})` : `rgba(160,205,205,${r() * 0.28})`; g.fillRect((x * w) / 8, (y * h) / 4, w / 8, h / 4); } g.fillStyle = "#dfe3df"; for (let x = 0; x <= 8; x++) g.fillRect((x * w) / 8 - 2, 0, 4, h); for (let y = 0; y <= 4; y++) g.fillRect(0, (y * h) / 4 - 2, w, 4); }
function plate(g, w, h) { const r = rng(14); g.fillStyle = "#8d959a"; g.fillRect(0, 0, w, h); blotch(g, w, h, 30, ["70,76,80", "180,186,190"], r, 20, 80, 0.15); speckle(g, w, h, 6000, 0.08, r); }

export function makeMats() {
  const tileT = canvas(512, 512, panels("#e4e1d8", "rgba(96,92,82,.7)", 128, 64, 0.06), { tile: [4.8, 4.8] });
  const conT = canvas(512, 512, concrete, { tile: [6, 6] });
  const M = {
    tile: S({ map: tileT, roughness: 0.62 }), white: S({ color: 0xe8e6de, roughness: 0.6 }), whiteD: S({ color: 0xcfccc2, roughness: 0.7 }),
    lattice: S({ map: canvas(1024, 1024, latticeTile, { tile: [3.8, 3.8] }), roughness: 0.55 }),
    concrete: S({ map: conT, roughness: 0.92 }), slab: S({ map: canvas(512, 512, slab, { tile: [9, 9] }), roughness: 0.95 }),
    net: S({ map: canvas(256, 256, net, { tile: [4, 6] }), roughness: 0.95, side: THREE.DoubleSide }),
    roof: S({ map: canvas(256, 256, louvre, { tile: [3, 3] }), roughness: 0.55, metalness: 0.25 }),
    road: S({ map: canvas(1024, 1024, road, { tile: [24, 24] }), roughness: 0.95 }),
    glass: S({ map: canvas(512, 256, curtain, { tile: [11, 7.2] }), roughness: 0.12, metalness: 0.35, envMapIntensity: 1.5 }),
    darkGlass: S({ color: 0x2b5a55, roughness: 0.1, metalness: 0.4, envMapIntensity: 1.4 }),
    dark: S({ color: 0x1d2021, roughness: 0.8 }), rubber: S({ color: 0x17181a, roughness: 0.9 }),
    steel: S({ map: canvas(256, 256, plate, { tile: [6, 6] }), roughness: 0.55, metalness: 0.35 }), rail: S({ color: 0xd4d8d6, roughness: 0.5, metalness: 0.3 }),
    rebar: S({ color: 0x5b4636, roughness: 0.9 }), scaf: S({ color: 0x8b8f90, roughness: 0.6, metalness: 0.4 }), plank: S({ color: 0x9a7b52, roughness: 0.95 }), form: S({ color: 0x9a6b35, roughness: 0.9 }), formBlue: S({ color: 0x2f5872, roughness: 0.7 }),
    craneR: S({ color: 0xb8322a, roughness: 0.55 }), craneW: S({ color: 0xe6e2d8, roughness: 0.6 }), yellow: S({ color: 0xd99a1c, roughness: 0.55 }), rust: S({ color: 0x7a4a30, roughness: 0.95 }), hullB: S({ color: 0x27424f, roughness: 0.6 }), wood: S({ color: 0x8a5a34, roughness: 0.85 }),
    vc: S({ vertexColors: true, roughness: 0.75 }), vcFlat: S({ vertexColors: true, roughness: 0.9, flatShading: true }),
    ball: S({ color: 0xc9c6bd, roughness: 0.25, metalness: 0.8 }),
  };
  M.leaf = S({ vertexColors: true, roughness: 0.95, map: canvas(256, 256, (g, w, h) => { const r = rng(44); g.fillStyle = "#8f8f8f"; g.fillRect(0, 0, w, h); for (let i = 0; i < 5200; i++) { const v = (40 + r() * 215) | 0; g.fillStyle = `rgba(${v},${v},${v * 0.86 | 0},.75)`; g.beginPath(); g.ellipse(r() * w, r() * h, 1.5 + r() * 3.4, 1 + r() * 1.8, r() * 6, 0, 7); g.fill(); } }) });
  M.flatRoof = S({ roughness: 0.95, map: canvas(512, 512, (g, w, h) => { const r = rng(45); g.fillStyle = "#a9a69c"; g.fillRect(0, 0, w, h); blotch(g, w, h, 50, ["86,84,78", "206,202,190"], r, 20, 90, 0.2); for (let y = 0; y < h; y += 64) for (let x = 0; x < w; x += 64) { g.fillStyle = `rgba(${r() < 0.5 ? "0,0,0" : "255,255,255"},${r() * 0.12})`; g.fillRect(x, y, 64, 64); } g.strokeStyle = "rgba(70,68,62,.5)"; g.lineWidth = 2; for (let x = 0; x <= w; x += 64) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.moveTo(0, x); g.lineTo(w, x); g.stroke(); } speckle(g, w, h, 9000, 0.15, r); }, { tile: [32, 32] }) });
  M.fac = [
    S({ map: canvas(512, 512, facade("#d8d2c4", "#33464c", 8, 6, 0.6, 0.55, "#c2bba9"), { tile: [24, 20] }), roughness: 0.8 }),
    S({ map: canvas(512, 512, facade("#bfc4c4", "#2d4a56", 10, 6, 0.78, 0.6, "#a9afb0"), { tile: [28, 20] }), roughness: 0.6 }),
    S({ map: canvas(512, 512, facade("#c9b9a0", "#3b403c", 6, 6, 0.45, 0.5, "#ddd2bd"), { tile: [21, 20] }), roughness: 0.85 }),
    S({ map: canvas(512, 512, facade("#4d6f78", "#23424c", 12, 7, 0.9, 0.76), { tile: [24, 24] }), roughness: 0.16, metalness: 0.4 }),
  ];
  return M;
}
