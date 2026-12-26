// test shots
import { V } from "./util.js";
import { rng, lerp } from "./util.js";
export function makeFilm(wd) {
  const at = wd.city.at, r = rng(77), folk = []; for (let i = 0; i < 20000 && folk.length < 170; i++) { const x = lerp(-90, 110, r()), z = lerp(120, 262, r()), m = at(x, z); if (m[1] > 0.95 && at(x + 1.5, z)[1] > 0.95 && at(x, z + 1.5)[1] > 0.95 && !inLake(x, z)) folk.push([x, z, r() * 6.28]); }
  function inLake(x, z) { const P = wd.city.lake; let k = false; for (let i = 0, j = P.length - 2; i < P.length; j = i, i += 2) { if ((P[i + 1] > z) !== (P[j + 1] > z) && x < (P[j] - P[i]) * (z - P[i + 1]) / (P[j + 1] - P[i + 1]) + P[i]) k = !k; if (Math.hypot(P[i] - x, P[i + 1] - z) < 1.5) return true; } return k; }
  window.SHOT = {
    a: { pos: V(-168, 214, 132), look: V(-44, 176, 0), fov: 46, st: { clad: [36, 27], str: [46, 38], core: [49, 41] }, br: { on: false }, ct: { late: 0, site: 1 }, haze: 0.75, sun: V(-0.8, 0.62, 0.35), shC: V(-10, 150, 0), shR: 190, foc: 190, dof: 0.12, cars: 0 },
    b: { pos: V(34, 128, 118), look: V(-1, 147, 0), fov: 40, haze: 0.8, shC: V(0, 150, 0), shR: 110, foc: 120, dof: 0.1, lod: 170 },
    c: { pos: V(46, 9, 338), look: V(6, 128, 60), fov: 66, haze: 0.7, sun: V(0.62, 0.75, 0.55), skyRot: 0.1, shC: V(10, 120, 120), shR: 330, foc: 380, dof: 0, lake: 1, lod: 60, cars: 0 },
    e: { folk, pos: V(14, 6, 262), look: V(3, 128, 40), fov: 76, haze: 0.7, sun: V(0.62, 0.75, 0.55), skyRot: 0.1, shC: V(10, 120, 120), shR: 330, foc: 300, dof: 0, lake: 1, lod: 60, cars: 0 },
    d: { pos: V(-24, 4, -178), look: V(0, 205, 0), fov: 78, night: 1, haze: 0.6, skyRot: 0.35, shC: V(0, 150, 60), shR: 420, foc: 300, dof: 0, lod: 150, sat: 1 },
    top: { pos: V(20, 900, 200), look: V(20, 0, 199), fov: 38, haze: 0.2, shC: V(0, 0, 150), shR: 420, foc: 900, dof: 0 },
  }; return {}; }
