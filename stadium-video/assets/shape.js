// The stadium's shape as plain maths (no three.js), shared by the film and by tools/sim.mjs. Metres; x east, z south, y up, pitch centre at 0,0.
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t, ss = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const D = Math.PI / 180;
export const PIT = [34, 52.5]; // half pitch
const cap = (th, d) => { const c = Math.abs(Math.cos(th)), s = Math.abs(Math.sin(th)), L = 42.2; let lo = 0, hi = 400; for (let i = 0; i < 30; i++) { const r = (lo + hi) / 2, z = Math.max(0, r * s - L); Math.hypot(r * c, z) < d ? lo = r : hi = r; } return lo; }; // offset curve round the running track
const TAB = []; for (let i = 0; i <= 720; i++) TAB.push(cap(i / 720 * Math.PI * 2, 51));
export const rIn = (th) => { const u = ((th / (Math.PI * 2)) % 1 + 1) % 1 * 720, i = Math.floor(u); return lerp(TAB[i], TAB[Math.min(720, i + 1)], u - i); };
export const ell = (th, a, b) => 1 / Math.sqrt((Math.cos(th) / a) ** 2 + (Math.sin(th) / b) ** 2);
export const rTop = (th) => ell(th, 106, 137), rFin = (th) => rTop(th) + 4.5; // top row of seats; foot of the outside columns
export const HT = 23, MIDF = 0.44; // stand height, share of the depth where the walkway runs
export const standY = (f) => f < 0 ? 0 : f < MIDF ? 1.6 + f / MIDF * 7.6 : f < MIDF + 0.05 ? 9.2 : lerp(10.6, HT, (f - MIDF - 0.05) / (0.95 - MIDF));
export const standF = (x, z) => { const th = Math.atan2(z, x), r = Math.hypot(x, z), a = rIn(th); return (r - a) / (rTop(th) - a); };
export const floorY = (x, z) => { const th = Math.atan2(z, x), r = Math.hypot(x, z), a = rIn(th), b = rTop(th); if (r < a) return 0; if (r <= b) return standY((r - a) / (b - a)); if (r <= b + 3.5) return HT; return 0; };
// the two crescents: u runs tip to tip, v runs from the outer edge (0) to the inner edge (1)
export const BIG = { th0: -101 * D, th1: 124 * D, w: 70, nu: 121, nv: 21, a: 121, b: 150 }, SMALL = { th0: 137 * D, th1: 252 * D, w: 43, nu: 61, nv: 13, a: 118, b: 146 };
export function roofP(R, u, v) { const big = R === BIG, th = lerp(R.th0, R.th1, u), s = Math.sin(Math.PI * clamp(u)), ro = ell(th, R.a, R.b), W = Math.max(big ? 5 : 1.5, R.w * Math.pow(s, big ? 1.12 : 1.05)), r = ro - W * v; const e = Math.min(u, 1 - u);
  let y; if (big) { const foot = ss(0, 0.115, e), yo = lerp(1.2, 25 + 6 * s, foot), yi = lerp(6, 29 + 17 * s, ss(0, 0.13, e)); y = lerp(yo, yi, Math.sin(v * Math.PI / 2)) + 4.5 * s * Math.sin(Math.PI * Math.min(1, v * 1.05)) * foot; }
  else y = lerp(26 + 1.5 * s, 27.5 + 6.5 * s, Math.sin(v * Math.PI / 2)) + 1.8 * s * Math.sin(Math.PI * v);
  return [Math.cos(th) * r, y, Math.sin(th) * r]; }
export const hash = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
