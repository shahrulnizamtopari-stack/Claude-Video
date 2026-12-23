// The traffic of this film: one list of cars, sent to both junctions at the same moments. Used by story.js and by the test.
import { junction, simulate } from '/dron/trafik.js';
export function plan({ mula, puncak, tukar }) {
  const A = junction({ kind: 'bulatan', at: [0, 0], R: 14, line: 19.2, arms: [{}, {}, { bend: { at: 36, r: 16, side: -1 } }, {}] });
  const arms = [{ bend: { at: 34, r: 16, side: -1 } }, {}, {}, {}], B = junction({ kind: 'lampu', at: [0, -105], line: 14.5, arms }), B2 = junction({ kind: 'bulatan', at: [0, -105], R: 9.4, line: 14.5, arms });
  let seed = 5; const r = () => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 4294967296; };
  const arrivals = [], add = (arm, a, b, gap, outs) => { for (let t = a + r() * gap; t < b; t += gap * (0.55 + 0.9 * r())) { const k = r(); arrivals.push({ t, arm, out: (arm + outs[Math.floor(r() * outs.length)]) % 4, kind: k < 0.11 ? 'motor' : k < 0.17 ? 'lori' : k < 0.21 ? 'bas' : 'kereta', id: arrivals.length }); } };
  const P = puncak + 0.2, Q = tukar - 3;
  add(0, -16, 7, 2.5, [1, 2, 2, 3]); add(0, 7, P - 1.2, 2.5, [1, 2, 2]); add(1, -16, P, 2.8, [1, 2, 2]); add(2, -16, 8.2, 4.5, [1, 2, 3]); add(2, 14.6, P, 4, [1, 2, 2]); add(3, -16, P - 3, 2.5, [1, 2, 2]);
  add(0, P - 1.2, Q, 0.95, [1, 2, 2]); add(1, P, Q, 3.6, [1, 2, 2]); add(2, P, Q, 7, [2, 2, 1]); add(3, P - 3, Q - 1, 0.4, [2, 2, 2, 2, 2, 1]);
  add(0, Q, 38, 3, [1, 2, 3]); add(1, Q, 38, 3, [1, 2, 3]); add(2, Q, 38, 3, [1, 2, 3]); add(3, Q, 38, 3, [1, 2, 3]);
  // the light: who has green, from when
  const plan = [[-16, [0]], [-13.6, [1, 3]], [-11, [2]], [-9, [0]], [-6.6, [1, 3]], [-4, [2]], [-2.2, [0]], [0.2, [1, 3]], [2.8, [2]], [4.4, [0]], [6.4, [1, 3]], [9.3, [2]], [mula + 8.3, [0]], [16, [1, 3]], [19, [0, 2]], [20.6, [1, 3]], [22.7, [0, 2]], [26.2, [1, 3]], [tukar - 1.5, []]];
  const green = (t) => { let i = plan.length - 1; while (i > 0 && t < plan[i][0]) i--; const end = plan[i + 1]?.[0] ?? 99; return t > end - 0.75 ? [] : plan[i][1]; };
  const amber = (t) => { let i = plan.length - 1; while (i > 0 && t < plan[i][0]) i--; const end = plan[i + 1]?.[0] ?? 99; return t > end - 0.75 && t < end - 0.25 ? plan[i][1] : []; };
  const span = { from: -16, to: 37.5, rate: 2.4, arrivals };
  return { A, B, B2, arrivals, green, amber, simA: simulate({ ...span, junction: A }), simB: simulate({ ...span, junction: B, green, swap: { t: tukar - 0.1, wait: 1.1, junction: B2 } }) };
}
