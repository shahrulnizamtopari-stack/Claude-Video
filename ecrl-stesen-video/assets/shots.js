// Timeline of the 3D shots (absolute VO seconds). simAt(t) draws one frame and returns the layer opacity (0 = not a 3D moment).
import { clamp, ease, eout } from "./sim.js";
const win = (t, a, b, fi, fo) => clamp((t - a) / (fi || 1e-3)) * (1 - clamp((t - b + fo) / (fo || 1e-3)));
export const SIM = [[-1, 5.18, 0, 0.16], [12.78, 18.86, 0.2, 0.18], [22.3, 28.02, 0.2, 0.18], [28.06, 32.88, 0.25, 0.2], [37.26, 42.04, 0.2, 0], [42.04, 46.62, 0, 0.16], [46.7, 60, 0.2, 0]];
export const CARD = { a: [50, 520, 480, 720], b: [550, 520, 480, 720] }; // the two dioramas (same numbers in tools/build.py)
export function makeShots(S) {
  const { STOP, PLAT, RAIL } = S, run = (x, door = 0) => { S.train.position.x = x; S.train.userData.door(door); };
  const near = (a, b) => { S.fog.near = a; S.fog.far = b; };
  S.stops.forEach((s) => (s.x0 = s.g.position.x));
  function hook(t) { // train pulls in, a passenger steps out, the sign turns over
    S.show({ hero: 1, homes: 1 }); near(40, 420); run(STOP - 56 * Math.pow(1 - clamp(t / 2.3), 2.1), ease((t - 2.42) / 0.5));
    const h = S.hero, w = clamp((t - 2.88) / 1.0), z = 3.6 + 2.35 * (w * (2 - w) * 0.35 + w * 0.65), amp = w > 0 && w < 1 ? 1 : 0; h.visible = t > 2.4; h.position.set(0.05, PLAT + 0.02, z); S.walk(h, w * 13, amp);
    const turn = ease((t - 4.0) / 0.45); h.rotation.y = -0.12 - turn * 2.35; h.userData.head.rotation.x = -0.42 * turn; h.userData.up.position.y += 0.05 * Math.sin(clamp((t - 4.72) / 0.3) * Math.PI);
    S.flip.rotation.x = Math.PI * S.back((t - 4.58) / 0.36);
    S.full(0.02 + 0.045 * ease((t - 1.2) / 1.6));
    S.view([[0, -4.6, PLAT + 1.9, 7.6, -24, PLAT + 1.75, 2.6, 52], [0.4, -4.3, PLAT + 1.9, 8.0, -22, PLAT + 1.75, 2.6, 52], [2.3, 0.5, PLAT + 1.95, 13.6, 0.1, PLAT + 2.0, 4, 50], [3.9, 0.35, PLAT + 1.9, 13.8, 0.02, PLAT + 2.0, 5, 50], [5.4, 0.15, PLAT + 1.85, 13.2, 0, PLAT + 2.0, 5, 49.5]], t);
    S.light(0, PLAT, 4, 26, [0.35, 0.75, 0.9]); S.draw();
  }
  function running(t) { // flying beside the train on the viaduct
    const x = -940 + (t - 12.7) * 62, k = ease((t - 12.8) / 6.2); S.show({}); near(90, 760); run(x);
    S.full(-0.06); S.cam.fov = 46; S.cam.position.set(x + 21 - 30 * k, RAIL + 2.6 + 15 * k, 17 + 17 * k); S.cam.lookAt(x - 9 - 20 * k, RAIL + 1.4 - 1.5 * k, 0); S.cam.updateProjectionMatrix(); S.light(x - 30, 8, 5, 70); S.draw();
  }
  function table(t) { // eight stops light up, two drop off
    S.stops.forEach((s, i) => { const on = eout((t - 22.5 - i * 0.29) / 0.32), g = s.g, dead = s.cut >= 0; g.visible = on > 0; g.scale.setScalar(Math.max(0.001, on * (1 + 0.16 * Math.sin(clamp((t - 24.8 - i * 0.02) / 0.35) * Math.PI)))); g.position.y = 2.2 * (1 - on);
      const c = dead ? clamp((t - 26.22 - s.cut * 0.16) / 0.12) : 0; s.sp2.material.map = (dead ? c > 0.4 : t > 27.44 + i * 0.03) ? s.tB : s.tA;
      if (dead) { const r = c > 0.4; s.wall.color.setHex(r ? 0xe5484d : 0xdfe8ff); s.rf.color.setHex(r ? 0xe5484d : 0xffffff); s.wall.emissive.setHex(r ? 0x5c1218 : 0x1a3272); s.rf.emissive.setHex(r ? 0x5c1218 : 0x21418f); s.w.visible = !r;
        const f = clamp((t - 26.56 - s.cut * 0.16) / 0.75); g.position.y += f > 0 ? 1.7 * Math.sin(Math.min(1, f * 2) * Math.PI / 2) - 16 * f * f * f : 0; g.position.x = s.x0 + (s.cut ? 1 : -1) * 3 * f; g.rotation.z = (s.cut ? -1 : 1) * 1.9 * f * f; s.sp2.material.opacity = 1 - clamp((f - 0.6) / 0.3); if (f >= 1) g.visible = false; } });
    S.mini.forEach((m, i) => { const u = clamp(0.03 + (t - 22.4) * 0.155 - i * 0.026, 0.001, 0.999), p = S.cv.getPointAt(u), d = S.cv.getTangentAt(u); m.position.set(p.x, 0.56, p.z); m.rotation.y = Math.atan2(-d.z, d.x); m.visible = u > 0.002 && u < 0.998; });
    S.full(0.045); S.view([[22.3, 5.5, 22, 21, 0, 0, 1.2, 53], [25.2, 1.6, 26, 18, 0, 0, 0.6, 53], [28.1, -3.2, 26.5, 16.5, 0, 0, 0.4, 53]], t); S.cam.updateProjectionMatrix(); S.draw(S.TB);
  }
  function aerial(t) { // station from the air; plan blocks rise on "naik membangun", then the first train arrives
    const later = t > 40.4, quote = t < 33; S.show({ plan: t > 37.3 && !later }); near(200, 900);
    run(quote ? -300 + (t - 28) * 46 : later ? -44 - 62 * Math.pow(1 - clamp((t - 40.35) / 1.8), 1.5) : -500);
    if (!quote && !later) S.bs.forEach((b) => { const k = S.back((t - 38.15 - b.r * 0.0068) / 0.5); b.q.scale.set(1, Math.max(0.001, k), 1); b.q.visible = k > 0.002; });
    S.full(-0.02);
    if (later) { S.view([[40.3, -128, 17.5, 25, -66, 12.5, 1, 50], [42.1, -116, 19.5, 31, -60, 13.5, 1, 48]], t); S.light(-60, 6, 10, 90); }
    else if (quote) { S.view([[28, 95, 58, 120, 0, 8, 0, 44], [33, 40, 66, 128, 0, 8, 0, 44]], t); S.light(0, 6, 10, 150); }
    else { S.view([[37.2, -96, 62, 128, 0, 6, 4, 46], [38.0, -90, 74, 142, 0, 6, 4, 46], [40.5, -40, 128, 196, 0, 6, 0, 46]], t); S.light(0, 6, 10, 170); }
    S.cam.updateProjectionMatrix(); S.draw();
  }
  function crowd(t) { // passengers waiting on an empty road
    S.show({ crowd: 1 }); near(45, 380); run(STOP); S.crowd.forEach((p, i) => { const u = p.userData; p.rotation.z = 0.012 * Math.sin(t * 1.7 + i * 1.9); u.head.rotation.y = 0.55 * Math.sin(t * 1.15 + i * 2.1) * (i % 3 ? 1 : 0.25); u.up.position.y = 0.012 * Math.sin(t * 2.3 + i); });
    S.full(0.07); S.view([[42.04, -8.6, 2.5, 38.6, 1.5, 1.75, 30.4, 47], [46.8, -7.4, 2.1, 37.2, 1.7, 1.7, 30.4, 47]], t); S.light(0, 3, 30, 30, [0.4, 0.8, 1]); S.draw();
  }
  function choose(t) { // same station twice: beside a town, beside a kampung
    const a = (t - 46.7) * 0.045; near(170, 700); S.R.setScissorTest(false); S.R.setViewport(0, 0, S.W, S.H); S.R.clear();
    S.pair([CARD.a, CARD.b], (i) => { S.show(i ? { homes: 1 } : { homes: 0, town: 1, palms: false }); run(STOP + 14 - 70 * Math.pow(1 - clamp((t - 46.8 - i * 2.2) / 2.4), 2)); const an = 0.62 + (i ? -1 : 1) * a; S.cam.fov = 40; S.cam.position.set(Math.sin(an) * 205, i ? 98 : 104, Math.cos(an) * 205); S.cam.lookAt(0, i ? -20 : -8, 0); S.light(0, 6, 10, 150); });
  }
  return function simAt(t) {
    const i = SIM.findIndex(([a, b]) => t >= a && t < b); if (i < 0) return 0; const o = win(t, ...SIM[i]); if (o <= 0) return 0;
    [hook, running, table, aerial, aerial, crowd, choose][i](t); return o;
  };
}
