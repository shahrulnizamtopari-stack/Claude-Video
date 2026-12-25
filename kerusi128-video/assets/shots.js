// Timeline of the 3D shots (absolute VO seconds). simAt(t) draws one frame and returns the layer opacity (0 = not a 3D moment).
import { clamp, ease, eout, LIT } from "./sim.js";
const win = (t, a, b, fi, fo) => clamp((t - a) / (fi || 1e-3)) * (1 - clamp((t - b + fo) / (fo || 1e-3)));
//            hook                 press                 cabinet stay + Zahid     (istana card)   the empty chair           letters                 ballot               hall split              A/B
export const SIM = [[-1, 5.98, 0, 0.16], [9.3, 16.2, 0.2, 0.16], [16.16, 27.0, 0.2, 0.2], [33.5, 37.52, 0.2, 0.14], [37.44, 44.1, 0.2, 0], [44.1, 46.98, 0, 0.14], [46.92, 51.42, 0.18, 0.16], [51.4, 70, 0.2, 0]];
export const CARD = { a: [50, 520, 480, 720], b: [550, 520, 480, 720] }; // the two dioramas (same numbers in tools/build.py)
export function makeShots(S) {
  const { hall, cab, desk, press, vote, back } = S;
  function hook(t) { // seats switch on up to 128, camera sweeps over the chamber, then settles on the whole hall
    const lit = t < 1.15 ? 70 + 58 * eout(t / 1.15) : LIT, rip = (i) => Math.max(0, 1 - Math.abs((t - 2.7) * 260 - i) / 16) * (t > 2.7 ? 1 : 0); hall.paint(lit, 0, rip);
    hall.blade.visible = hall.lines.visible = false; S.full(-0.055 * ease((t - 1.4) / 2.2));
    S.view([[0, -15, 10.5, 15, 0, 3, -12, 52], [1.6, -13, 17, 27, 0, 2, -10, 52], [4.2, 4, 56, 78, 0, 0, -8, 50], [6.1, 7, 60, 82, 0, 0, -8, 50]], t); S.draw(hall);
  }
  function media(t) { // reporters push microphones forward, flashes go off
    press.P.forEach((p, i) => { p.position.y = 0.02 * Math.sin(t * 2.1 + i * 1.7); p.rotation.z = 0.015 * Math.sin(t * 1.6 + i); p.userData.arms[i % 2][0].rotation.x = -1.75 + 0.07 * Math.sin(t * 2.6 + i * 2); });
    [12.2, 12.75, 13.3, 13.95, 14.4, 15.0, 15.5].forEach((a, i) => { if (!i) press.fl.forEach((f) => (f.material.opacity = 0)); const x = t - a; if (x >= 0 && x < 0.28) press.fl[i % 4].material.opacity = 1 - x / 0.28; });
    S.full(0.02); S.view([[9.2, -1.3, 2.7, 10.4, 0, 1.75, 0, 44], [12.0, -0.4, 2.6, 9.6, 0, 1.75, 0, 44], [16.3, 0.7, 2.5, 8.6, 0, 1.75, 0, 44]], t); S.draw(press);
  }
  const RED = new S.T.Color(0xe5484d), plate = (s, hex) => s.m.material.color.setHex(hex);
  function kabinet(t) { // everyone stays (blue plates light up one by one), then the red spot falls on the deputy PM's seat
    const late = t > 33; cab.seats.forEach((s) => { const on = clamp((t - 19.75 - (20 - s.i) * 0.1) / 0.1); plate(s, s === cab.Z && t > 24.7 ? 0xe5484d : on > 0.5 || late ? 0x2f6bff : 0x6d7fae); s.m.scale.setScalar(1 + 0.6 * Math.sin(clamp((t - 19.75 - (20 - s.i) * 0.1) / 0.3) * Math.PI));
      s.p.visible = !(late && s === cab.Z); s.p.userData.head.rotation.y = 0.28 * Math.sin(t * 0.9 + s.i * 1.7) + (t > 24.9 && s !== cab.Z ? (s.x > 0 ? 0.6 : -0.6) * ease((t - 24.9) / 0.5) * (s.i ? 1 : -1) : 0); s.p.userData.up.position.y = 0.01 * Math.sin(t * 2.1 + s.i); s.ch.rotation.y = s.ry; s.ch.position.x = s.x; });
    const r = late ? 1 : ease((t - 24.6) / 0.35); cab.spot.intensity = 70 * r; cab.rg.material.opacity = 0; cab.zM.color.setHex(0x5a72b9).lerp(RED, r); cab.zM.emissive.setHex(0x5a0c12).multiplyScalar(r);
    if (late) { const q = ease((t - 33.6) / 0.9); cab.Z.ch.rotation.y = cab.Z.ry + 1.15 * q; cab.Z.ch.position.x = cab.Z.x + 0.55 * q; }
    const e = ease((t - 34.45) / 0.75); cab.env.visible = late; cab.env.position.set(1.15 - 0.75 * e, 1.2, cab.Z.z + 0.75 + 0.25 * e); cab.env.rotation.y = 1.2 - 0.95 * e; cab.env.scale.setScalar(0.5); S.full(0.0);
    if (late) S.view([[33.4, -1.7, 4.4, cab.z0 + 6.6, 1.1, 1.0, cab.z0 + 0.1, 46], [37.6, -0.9, 3.7, cab.z0 + 5.6, 1.15, 1.0, cab.z0 + 0.2, 46]], t);
    else S.view([[16.1, 0.5, 6.4, 16.8, 0, 1.0, -2, 46], [19.6, 0, 5.3, 13.6, 0, 1.0, -4, 46], [24.3, -0.7, 4.7, 8.8, 0, 1.0, -6, 46], [25.4, -1.5, 3.6, cab.z0 + 6.4, 1.35, 1.35, cab.z0 - 0.2, 44], [27.1, -1.2, 3.3, cab.z0 + 5.6, 1.45, 1.35, cab.z0 - 0.1, 44]], t); S.draw(cab);
  }
  function letters(t) { // twelve letters land between "tegas" and "12", stamped on "rasmi"
    desk.letters.forEach((l, i) => { const a = 40.62 + i * 0.115, f = clamp((t - a) / 0.3), y = 7 * (1 - f) * (1 - f); l.g.visible = t > a; l.g.position.set(l.x, 0.05 + y + 0.12 * Math.sin(clamp((t - a - 0.3) / 0.16) * Math.PI), l.z); l.g.rotation.set(l.sp * 0.25 * (1 - f), l.a + l.sp * (1 - f), 0);
      const k = clamp((t - 43.42 - i * 0.028) / 0.14); l.s.visible = k > 0; l.s.scale.setScalar(2.4 - 1.4 * ease(k)); });
    S.full(-0.045); S.view([[37.4, 1.8, 18.4, 10.5, 0, 0, 0.7, 44], [40.6, 0.9, 18.4, 9.6, 0, 0, 0.7, 44], [44.2, -0.6, 18.0, 9.2, 0, 0, 0.7, 44]], t); S.draw(desk);
  }
  function ballots(t, t0, gap) { vote.ballots.forEach((b, i) => { const a = t0 + i * gap, f = clamp((t - a) / 0.72); b.visible = t > a && f < 1; const s = i % 2 ? 1 : -1, u = ease(f); b.position.set(s * (2.2 + 0.3 * i) * (1 - u), 2.35 + 1.5 * Math.sin((1 - f) * 2.2) - 0.75 * clamp((f - 0.82) / 0.18), 1.6 * (1 - u)); b.rotation.set(-0.1 * (1 - u), s * 1.6 * (1 - u) , s * 0.9 * (1 - u)); }); }
  function undi(t) { vote.queue.forEach((p) => (p.visible = false)); ballots(t, 44.2, 0.34); S.full(0.0); S.view([[44.0, -2.4, 3.3, 7.6, 0, 1.9, 0, 44], [47.0, -1.1, 2.9, 6.4, 0, 1.85, 0, 44]], t); S.draw(vote); }
  function split(t) { // blue side pulses on "kukuh", the rest turns red on "pembangkang"
    const r = ease((t - 48.95) / 0.35), p1 = Math.max(0, 1 - Math.abs(t - 48.2) / 0.3), p2 = Math.max(0, 1 - Math.abs(t - 50.95) / 0.35); hall.paint(LIT, r, (i, b) => (b ? p1 * 0.45 : p2 * 0.6)); hall.blade.visible = hall.lines.visible = t < 49.6; const o = clamp((t - 47.1) / 0.25) * (1 - clamp((t - 48.9) / 0.4)); hall.blade.material.opacity = 0.45 * o; hall.lines.material.transparent = true; hall.lines.material.opacity = o;
    S.full(0.0); S.view([[46.9, -14, 58, 78, 0, 0, -8, 50], [51.5, 12, 54, 78, 0, 0, -8, 50]], t); S.draw(hall);
  }
  function choose(t) { // A: the chamber carries on; B: people queue at the ballot box
    const a = (t - 51.4) * 0.035; S.R.setScissorTest(false); S.R.setViewport(0, 0, S.W, S.H); S.R.clear(); hall.blade.visible = hall.lines.visible = false; hall.paint(LIT, 0, (i) => Math.max(0, 1 - Math.abs(((t - 52.7) * 150) % 420 - i) / 14) * (t > 52.7 ? 0.8 : 0));
    vote.queue.forEach((p, i) => { p.visible = true; const st = Math.max(0, t - 55.2) * 0.35; S.walk(p, t * 7 + i, t > 55.2 ? 0.55 : 0); p.position.set(2.25 + i * 0.95 - Math.min(0.5, st * 0.3), p.position.y, 0.6 + i * 0.5); }); ballots(t, 55.3, 0.5);
    S.pair([CARD.a, CARD.b], (i) => { if (i) { S.cam.fov = 42; S.cam.position.set(1.4 - 5 * Math.sin(0.5 - a), 3.9, 8.8); S.cam.lookAt(1.25, 0.65, 0); return vote; } S.cam.fov = 54; S.cam.position.set(30 * Math.sin(-0.55 + a), 21, 30 * Math.cos(-0.55 + a)); S.cam.lookAt(-1, -2.5, -11); return hall; });
  }
  return function simAt(t) {
    const i = SIM.findIndex(([a, b]) => t >= a && t < b); if (i < 0) return 0; let k = i; if (i + 1 < SIM.length && t >= SIM[i + 1][0]) k = i + 1; const o = win(t, ...SIM[k]); if (o <= 0) return 0;
    [hook, media, kabinet, kabinet, letters, undi, split, choose][k](t); return o;
  };
}
