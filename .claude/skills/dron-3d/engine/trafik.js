// Junction traffic: a small car-following simulation (drive on the left). No drawing, no three.js, so it can be tested in node.
//   const j = junction({ kind: 'bulatan' | 'lampu', at: [x, z], R, line, arms: [{ bend }, ...] })   arms: 0 = +z (near), 1 = -x, 2 = -z, 3 = +x
//   const sim = simulate({ from, to, rate, arrivals: [{ t, arm, out, kind }], junction: j, green: (t) => [arms], swap: { t, junction } })
//   sim.cars(t) -> [{ id, kind, x, z, turn, brake }]     sim.passed(a, b)     sim.queue(arm, t)
const LEN = { kereta: 4.2, motor: 2.1, bas: 10.6, lori: 7.6 }, HALF = Math.PI / 2;
export const LANE = 2.4;
const DIR = [[0, 1], [-1, 0], [0, -1], [1, 0]];

/** Middle of arm k at distance r from the centre: [x, z, outward x, outward z]. bend: { at, r, side } turns the road a quarter circle. */
export function armAt(j, k, r) {
  const [dx, dz] = DIR[k], b = j.arms[k]?.bend, [cx, cz] = j.at;
  if (!b || r <= b.at) return [cx + dx * r, cz + dz * r, dx, dz];
  const sx = -dz * b.side, sz = dx * b.side, a = Math.min((r - b.at) / b.r, HALF), rest = r - b.at - a * b.r, s = Math.sin(a), c = Math.cos(a);
  const ox = dx * c + sx * s, oz = dz * c + sz * s;
  return [cx + dx * (b.at + b.r * s) + sx * b.r * (1 - c) + ox * rest, cz + dz * (b.at + b.r * s) + sz * b.r * (1 - c) + oz * rest, ox, oz];
}
/** Point in a lane of arm k: side +1 = towards the junction, -1 = away from it. */
export function laneAt(j, k, r, side, off = LANE) { const [x, z, ox, oz] = armAt(j, k, r); return [x - oz * off * side, z + ox * off * side]; }

export function junction({ kind, at = [0, 0], R = 14, line = 19, arms = [{}, {}, {}, {}], reach = 190 }) { return { kind, at, R, line, arms, reach, paths: new Map() }; }
const ringAt = (j, phi) => [j.at[0] - Math.sin(phi) * j.R, j.at[1] + Math.cos(phi) * j.R];
function hermite(a, ta, b, tb, out) {
  const d = Math.hypot(b[0] - a[0], b[1] - a[1]) * 1.05;
  for (let i = 1; i <= 24; i++) { const s = i / 24, s2 = s * s, s3 = s2 * s, h0 = 2 * s3 - 3 * s2 + 1, h1 = s3 - 2 * s2 + s, h2 = 3 * s2 - 2 * s3, h3 = s3 - s2; out.push([0, 1].map((c) => h0 * a[c] + h1 * d * ta[c] + h2 * b[c] + h3 * d * tb[c])); }
}
/** Route from arm k to arm o, as points every half metre with speed limits. */
export function route(j, k, o) {
  const key = k * 4 + o; if (j.paths.has(key)) return j.paths.get(key);
  const pts = [], marks = [], q = ((o - k + 4) % 4) || 4, start = j.line + (j.kind === 'bulatan' ? 5 : 0);
  for (let r = j.reach; r > start; r -= 1) pts.push(laneAt(j, k, r, 1));
  const [, , ix, iz] = armAt(j, k, start), [, , ux, uz] = armAt(j, o, start), a = laneAt(j, k, start, 1), b = laneAt(j, o, start, -1); pts.push(a);
  if (j.kind === 'bulatan') {
    const open = Math.asin(Math.min(0.95, (LANE + j.R * 0.33) / j.R)), p0 = k * HALF + open, p1 = k * HALF + q * HALF - open, tan = (p) => [-Math.cos(p), -Math.sin(p)];
    hermite(a, [-ix, -iz], ringAt(j, p0), tan(p0), pts);
    const n = Math.max(1, Math.ceil(Math.abs(p1 - p0) * j.R)); for (let i = 1; i <= n; i++) { const p = p0 + (p1 - p0) * i / n; pts.push(ringAt(j, p)); marks.push([pts.length - 1, p]); }
    hermite(ringAt(j, p1), tan(p1), b, [ux, uz], pts);
  } else hermite(a, [-ix, -iz], b, [ux, uz], pts);
  for (let r = start + 1; r <= j.reach; r += 1) pts.push(laneAt(j, o, r, -1));
  // equal steps of half a metre
  const cum = [0]; for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  const N = Math.floor(cum.at(-1) / 0.5), P = []; for (let i = 0, m = 0; i <= N; i++) { const s = i * 0.5; while (m < cum.length - 2 && cum[m + 1] < s) m++; const f = (s - cum[m]) / (cum[m + 1] - cum[m] || 1); P.push([pts[m][0] + (pts[m + 1][0] - pts[m][0]) * f, pts[m][1] + (pts[m + 1][1] - pts[m][1]) * f]); }
  const limit = P.map((_, i) => { const w = 5, p = P[Math.max(0, i - w)], c = P[i], n = P[Math.min(N, i + w)], ang = Math.atan2(n[0] - c[0], n[1] - c[1]) - Math.atan2(c[0] - p[0], c[1] - p[1]), bend = Math.abs(Math.atan2(Math.sin(ang), Math.cos(ang))) / (w * 0.5); return Math.min(12, Math.sqrt(4.2 / Math.max(bend, 1e-3))); });
  for (let i = N - 1; i >= 0; i--) limit[i] = Math.min(limit[i], Math.sqrt(limit[i + 1] ** 2 + 2 * 2.6 * 0.5));
  const line = j.reach - j.line, merge = {};      // where this route passes the mouth of every other arm
  for (let m = 1; m < q; m++) { const target = (k + m) * HALF + 0.35, hit = marks.find(([, p]) => p >= target); if (hit) merge[(k + m) % 4] = cum[hit[0]]; }
  const path = { P, limit, line, merge, out: o, outS: cum.at(-1) - (j.reach - start), len: cum.at(-1), k };
  j.paths.set(key, path); return path;
}
export function pointOn(path, s) {
  const g = (u) => { const f = Math.max(0, Math.min(path.P.length - 1.001, u / 0.5)), i = Math.floor(f), a = path.P[i], b = path.P[i + 1]; return [a[0] + (b[0] - a[0]) * (f - i), a[1] + (b[1] - a[1]) * (f - i)]; };
  const n = g(s + 1.3), b = g(s - 1.3); return [(n[0] + b[0]) / 2, (n[1] + b[1]) / 2, Math.atan2(-(n[0] - b[0]), -(n[1] - b[1]))];
}

export function simulate({ from, to, rate = 1.7, arrivals, junction: j0, green = () => [], swap = null, dt = 0.05 }) {
  const step = dt / rate, frames = [], live = [], gone = [], waiting = [[], [], [], []]; let j = j0;
  arrivals.slice().sort((a, b) => a.t - b.t).forEach((a, i) => waiting[a.arm].push({ id: a.id ?? i, kind: a.kind ?? 'kereta', L: LEN[a.kind ?? 'kereta'], arm: a.arm, out: a.out, due: a.t - (j0.reach - j0.line) / (11.5 * rate) }));
  const A = 4.4, B = 3.4, HEAD = 0.55, SPACE = 1.6;
  for (let n = 0, t = from; t <= to + step; n++, t = from + n * step) {
    if (swap && j !== swap.junction && t >= swap.t) { j = swap.junction; for (const c of live) if (c.s + c.L / 2 < c.path.line + 0.4) { const p = route(j, c.arm, c.out); c.s += p.line - c.path.line; c.path = p; } }
    for (const w of waiting) while (w.length && w[0].due <= t) { const c = w[0], path = route(j, c.arm, c.out), last = live.filter((o) => o.arm === c.arm && !o.in).reduce((m, o) => Math.min(m, o.s - o.L / 2), 1e9); if (last < c.L / 2 + 6) break; w.shift(); live.push(Object.assign(c, { path, s: 0, v: Math.min(11.5, Math.max(0, (last - 4) * 0.8)), acc: 0, in: false })); }
    const go = green(t), inside = live.filter((c) => c.in), pos = new Map(inside.map((c) => { const h = c.L / 2 - 0.8, n = Math.max(1, Math.round(h / 0.9)); return [c, Array.from({ length: 2 * n + 1 }, (_, i) => pointOn(c.path, c.s + (i - n) / n * h))]; }));
    const lanes = [0, 1, 2, 3].map((k) => live.filter((c) => c.arm === k && !c.in).sort((a, b) => b.s - a.s));
    const sees = (c, o, reach) => {            // metres of free road until car c would touch car o
      if (o.path.out === c.path.out && o.s > o.path.outS && c.s > c.path.outS) { const d = (o.s - o.path.outS) - (c.s - c.path.outS); return d > 0 ? d - (o.L + c.L) / 2 : 1e9; }
      const body = pos.get(o), [x, z] = body[body.length >> 1], me = c.path.P[Math.min(c.path.P.length - 1, Math.round(c.s / 0.5))]; if (Math.hypot(me[0] - x, me[1] - z) > reach + 8) return 1e9;
      const side = 1.9 + (o.L > 6 ? 0.45 : 0) + (c.L > 6 ? 0.45 : 0);
      for (let d = 1; d < reach + o.L / 2; d += 1) { const q = c.path.P[Math.round((c.s + d) / 0.5)]; if (!q) break; if (body.some(([bx, bz]) => Math.hypot(q[0] - bx, q[1] - bz) < side)) return d - c.L / 2 - 0.85; }
      return 1e9;
    };
    const scan = (c) => {                      // first car standing on the road ahead; when two cars block each other, the one that came in first goes
      let gap = 1e9, v = 0;
      for (const o of inside) { if (o === c) continue; const g = sees(c, o, 26); if (g < gap && !(c.in && c.v < 0.8 && o.v < 0.8 && c.at < o.at && c.path.k !== o.path.k && sees(o, c, 26) < 1e8)) { gap = g; v = o.v; } }
      return [gap, v];
    };
    const plan = live.map((c) => {
      let gap = 1e9, lead = 0;
      if (c.in) [gap, lead] = scan(c);
      else {
        const row = lanes[c.arm], i = row.indexOf(c), ahead = row[i - 1];
        if (ahead) { gap = ahead.s - c.s - (ahead.L + c.L) / 2; lead = ahead.v; }
        const dist = c.path.line - c.s - c.L / 2; let ok = !ahead;
        if (ok && j.kind === 'lampu') ok = (go.includes(c.arm) || (c.v > 5 && dist < c.v * c.v / 13)) && !inside.some((o) => !go.includes(o.arm) && o.arm !== c.arm && o.s - o.L / 2 < o.path.outS - 9);
        if (ok && j.kind === 'bulatan' && dist < 14) ok = !(swap && j === swap.junction && t < swap.t + (swap.wait ?? 0)) && !inside.some((o) => { const m = o.path.merge[c.arm]; if (m === undefined) return false; const d = m - o.s; return d > -o.L / 2 - 1.5 && d < Math.max(o.v, 3) * 1.75 + o.L / 2 + c.L / 4 + 2; });
        if (!ahead && !ok && dist < gap) { gap = Math.max(0.05, dist + SPACE - 0.4); lead = 0; }
        if (!ahead) { const [g, v] = scan(c); if (g < gap) { gap = g; lead = v; } }
      }
      const top = Math.min(11.5, c.path.limit[Math.min(c.path.limit.length - 1, Math.round(c.s / 0.5))]) * (c.kind === 'bas' || c.kind === 'lori' ? 0.9 : 1);
      const want = SPACE + Math.max(0, c.v * HEAD + c.v * (c.v - lead) / (2 * Math.sqrt(A * B)));
      return Math.max(-9, A * (c.kind === 'bas' || c.kind === 'lori' ? 0.75 : 1) * (1 - (c.v / top) ** 4 - (gap < 1e8 ? (want / Math.max(gap, 0.1)) ** 2 : 0)));
    });
    live.forEach((c, i) => { c.acc = plan[i]; const v = Math.max(0, c.v + c.acc * dt); c.s += (v + c.v) / 2 * dt; c.v = v; if (!c.in && c.s + c.L / 2 > c.path.line + 0.4) { c.in = true; c.at = t; gone.push([t, c.arm]); } });
    frames.push(live.map((c) => ({ id: c.id, kind: c.kind, path: c.path, s: c.s, v: c.v, acc: c.acc, in: c.in, arm: c.arm, L: c.L })));
    for (let i = live.length - 1; i >= 0; i--) if (live[i].s > live[i].path.len - 2) live.splice(i, 1);
  }
  const at = (t) => { const f = Math.max(0, Math.min(frames.length - 1.001, (t - from) / step)), i = Math.floor(f); return [frames[i], frames[i + 1], f - i]; };
  return {
    frames, step,
    cars(t) {
      const [a, b, f] = at(t), next = new Map(b.map((c) => [c.id, c]));
      return a.map((c) => { const n = next.get(c.id), s = n && n.path === c.path ? c.s + (n.s - c.s) * f : c.s, [x, z, turn] = pointOn(c.path, s); return { id: c.id, kind: c.kind, x, z, turn, arm: c.arm, in: c.in, v: c.v * rate, brake: Math.max(c.v < 0.6 ? 0.9 : 0, Math.min(1, -c.acc / 2.2)) }; });
    },
    passed: (t0, t1) => gone.filter(([t]) => t > t0 && t <= t1).length,
    queue: (arm, t) => at(t)[0].filter((c) => c.arm === arm && !c.in && c.v < 2.5 && c.path.line - c.s < 110).length,
  };
}
