// DRON 3D engine: a detailed miniature world filmed by one drone that never cuts.
// A story imports from 'dron', builds objects, gives camera shots, and sets every object's state from t (seconds).
// Every frame is a pure function of t: never use Math.random() or Date.now() in a story, use random(seed).
import * as THREE from 'three';
import { W, H, CAPTURE, scene, camera, sky, sun, sunDir, fill, mood, develop, pit } from './look.js';
import { water, groundAt, cullPlants } from './land.js';
import { COLOR } from './kit.js';
import { clamp, mix, ramp } from './maths.js';
import { drawCaptions, captionKey, loadCaptions } from './captions.js';
export { THREE, W, H, scene };
export { surface, pit, sea, mist, camera, sunAt, sunDir, sun, sky, hazeU, gl, mood } from './look.js';
export * from './maths.js';
export * from './land.js';
export * from './kit.js';
export * from './effects.js';
export * from './city.js';
export * from './foto.js';
export * from './laut.js';
export { gaya } from './captions.js';

const film = document.getElementById('film');
film.width = W; film.height = H;
export const pen = film.getContext('2d');

// ---------------------------------------------------------------- drone camera
// A shot says WHAT to see, not where to stand: { t, see: [[x,y,z], ...], turn, tilt, fill }.
//   see   points that must be inside the frame (box(...) gives the corners of a box)
//   turn  degrees around the subject (0 = from +z, 90 = from +x)     tilt  degrees above the horizon
//   min   closest the drone may come, 8 units unless a shot asks for less (a wheel, a bolt; set camera.near = 1.2 in the story first)
//   fov   angle of the lens, 30 unless a shot asks for a wide one (55 = standing at the foot of something huge and looking up)
//   fill  how much of the free width/height the subject takes (0.9 = tight)     lens  background blur (1 = normal, 0 = none)
// The distance is worked out from `see`, so nothing is cut off, and turn / tilt / distance are blended (a real orbit).
const FREE = { width: 0.93, top: 0.085, bottom: 0.655 };      // subject band; the caption sits under it
const band = (top, bottom) => { FREE.top = top; FREE.bottom = bottom; camera.setViewOffset(W, H, 0, H * (0.5 - (top + bottom) / 2), W, H); };
band(FREE.top, FREE.bottom);
export const box3 = (x0, x1, y0, y1, z0, z1) => [x0, x1].flatMap((x) => [y0, y1].flatMap((y) => [z0, z1].map((z) => [x, y, z])));
let shots = [];
function aim(turn, tilt) {
  const a = turn * Math.PI / 180, b = tilt * Math.PI / 180;
  const back = new THREE.Vector3(Math.sin(a) * Math.cos(b), Math.sin(b), Math.cos(a) * Math.cos(b));
  const right = new THREE.Vector3(Math.cos(a), 0, -Math.sin(a));
  return { back, right, up: back.clone().cross(right) };
}
function solve({ t, see, turn = 30, tilt = 15, fill: tight = 0.9, lens = 1, min = 8, fov = 30 }) {
  const { back, right, up } = aim(turn, tilt), pts = see.map((p) => new THREE.Vector3(...p));
  const tanV = Math.tan(fov * Math.PI / 360), ky = tanV * (FREE.bottom - FREE.top) * tight, kx = tanV * (W / H) * FREE.width * tight;
  const mid = pts.reduce((s, p) => s.add(p), new THREE.Vector3()).divideScalar(pts.length);
  let dist = 10;
  for (let pass = 0; pass < 12; pass++) {
    const rel = pts.map((p) => { const d = p.clone().sub(mid); return [d.dot(right), d.dot(up), d.dot(back)]; });
    dist = Math.max(...rel.map(([x, y, z]) => z + Math.max(Math.abs(x) / kx, Math.abs(y) / ky)), min);
    const sx = rel.map(([x, , z]) => x / (dist - z)), sy = rel.map(([, y, z]) => y / (dist - z));
    mid.addScaledVector(right, (Math.max(...sx) + Math.min(...sx)) / 2 * dist * 0.8).addScaledVector(up, (Math.max(...sy) + Math.min(...sy)) / 2 * dist * 0.8);
  }
  return { t, see, v: [turn, tilt, Math.log(dist), mid.x, mid.y, mid.z, lens] };
}
/** The whole film's camera, in time order. First and last shots alike make the film loop. */
/** ride(t) -> { x, y, z, turn }: shots with on: true are given relative to a moving thing (a car): x, y, z of `see` count from it and turn from its heading. The drone slides on and off by itself. */
let rideAt = null;
export function drone(list, { ride = null, frame = null } = {}) {   // frame: [top, bottom] of the subject band, 0..1 (captions that lie over the picture can use more of it)
  if (frame) band(...frame);
  rideAt = ride; shots = list.map(solve); shots.forEach((s, i) => { s.on = !!list[i].on; s.v.push(s.on ? 1 : 0, list[i].fov ?? 30); });
  // monotone slopes: the drone never swings past a shot and comes back
  shots.forEach((s, i) => {
    s.m = s.v.map((_, c) => {
      if (i === 0 || i === shots.length - 1) return 0;
      const a = shots[i - 1], b = shots[i + 1], d0 = (s.v[c] - a.v[c]) / (s.t - a.t), d1 = (b.v[c] - s.v[c]) / (b.t - s.t);
      return d0 * d1 <= 0 ? 0 : 2 * d0 * d1 / (d0 + d1);
    });
  });
}
let focus = 100, lensNow = 1, shadowFollow = false;
/** Let the sun's sharp shadows travel with the drone (for worlds bigger than one square). */
export const followShadows = () => { shadowFollow = true; };
const floorAt = ({ x, z }) => (x > pit.min.value.x && x < pit.max.value.x && z > pit.min.value.z && z < pit.max.value.z && pit.max.value.y < 900 ? Math.min(pit.floor, groundAt(x, z)) : groundAt(x, z));   // the drone may fly down into an open pit
function fly(t) {
  let i = 0; while (i < shots.length - 2 && t >= shots[i + 1].t) i++;
  const a = shots[i], b = shots[i + 1] ?? a, h = b.t - a.t || 1, k = clamp((t - a.t) / h), k2 = k * k, k3 = k2 * k;
  const v = a.v.map((p, c) => (2 * k3 - 3 * k2 + 1) * p + (k3 - 2 * k2 + k) * h * a.m[c] + (3 * k2 - 2 * k3) * b.v[c] + (k3 - k2) * h * b.m[c]);
  const mid = new THREE.Vector3(v[3], v[4], v[5]); if (rideAt && v[7] > 0) { const r = rideAt(t); mid.add(new THREE.Vector3(r.x, r.y, r.z).multiplyScalar(v[7])); v[0] += (r.turn ?? 0) * v[7]; }
  const { back } = aim(v[0], v[1]);
  if (Math.abs(camera.fov - v[8]) > 1e-4) { camera.fov = v[8]; camera.updateProjectionMatrix(); }
  focus = Math.exp(v[2]); lensNow = v[6];
  camera.position.copy(mid).addScaledVector(back, focus);
  const floor = floorAt(camera.position) + 2;
  if (camera.position.y < floor) camera.position.y = floor;
  camera.lookAt(mid); camera.updateMatrixWorld();
  sky.position.copy(camera.position);
  if (shadowFollow) {   // sharp shadows wherever the drone looks; moved in whole shadow pixels so they never shimmer
    const step = 2 * sun.shadow.camera.right / sun.shadow.mapSize.x * 8, c = mid.clone().addScaledVector(back, Math.min(focus * 0.25, 40));
    const side = new THREE.Vector3(0, 1, 0).cross(sunDir).normalize(), rise = sunDir.clone().cross(side), a = Math.round(c.dot(side) / step) * step, b = Math.round(c.dot(rise) / step) * step;
    sun.target.position.copy(side).multiplyScalar(a).addScaledVector(rise, b); sun.position.copy(sun.target.position).addScaledVector(sunDir, 300); sun.target.updateMatrixWorld();
  }
  fill.position.copy(camera.position).setY(camera.position.y + 30); fill.target.position.copy(mid);
  const against = -back.clone().setY(0).normalize().dot(sunDir.clone().setY(0).normalize());
  fill.intensity = 0.25 + 1.3 * ramp(against, -0.2, 0.9);
}

// ---------------------------------------------------------------- 2D overlay
export const onScreen = (p) => { const v = new THREE.Vector3(...p).project(camera); return [(v.x + 1) / 2 * W, (1 - v.y) / 2 * H]; };
/** Red arrow moving along from -> to (3D points) between t0 and t1. */
export function arrow(t, from, to, t0, t1, hex = COLOR.merah) {
  if (t < t0 || t > t1) return;
  const a = onScreen(from), b = onScreen(to), k = ramp(t, t0, t0 + (t1 - t0) * 0.7), u = W / 1080;
  pen.save();
  pen.globalAlpha = ramp(t, t0, t0 + 0.15) * (1 - ramp(t, t1 - 0.25, t1));
  pen.translate(mix(a[0], b[0], k), mix(a[1], b[1], k)); pen.rotate(Math.atan2(b[1] - a[1], b[0] - a[0])); pen.scale(u * 1.7, u * 1.7);
  pen.beginPath(); [[0, 0], [-34, -30], [-34, -12], [-96, -12], [-96, 12], [-34, 12], [-34, 30]].forEach(([x, y], i) => pen[i ? 'lineTo' : 'moveTo'](x, y)); pen.closePath();
  pen.shadowColor = 'rgba(0,0,0,.3)'; pen.shadowBlur = 14 * u; pen.lineJoin = 'round';
  pen.strokeStyle = '#fff'; pen.lineWidth = 9; pen.stroke(); pen.shadowBlur = 0; pen.fillStyle = hex; pen.fill();
  pen.restore();
}
/** Callout: a small ring on a 3D point, a thin line, and a short name. dir: [x, y] offset of the text in 1080-wide pixels. */
export function label(t, at, text, t0, t1, dir = [170, -120]) {
  if (t < t0 || t > t1) return;
  const [x, y] = onScreen(at), u = W / 1080, k = ramp(t, t0, t0 + 0.45), out = 1 - ramp(t, t1 - 0.3, t1), show = ramp(t, t0 + 0.25, t0 + 0.6), s = Math.sign(dir[0]) || 1;
  pen.save(); pen.font = '600 36px Inter, sans-serif'; const wide = pen.measureText(text).width + 60; pen.restore();   // keep the name inside the frame
  dir = [s > 0 ? Math.min(dir[0], 1040 - wide - x / u) : Math.max(dir[0], 40 + wide - x / u), dir[1]];
  pen.save(); pen.translate(x, y); pen.scale(u, u); pen.globalAlpha = out;
  pen.strokeStyle = '#fff'; pen.lineWidth = 3; pen.shadowColor = 'rgba(0,0,0,.45)'; pen.shadowBlur = 10 * u;
  pen.beginPath(); pen.arc(0, 0, 11 * k, 0, 7); pen.stroke(); pen.fillStyle = '#fff'; pen.beginPath(); pen.arc(0, 0, 4 * k, 0, 7); pen.fill();
  const L = Math.hypot(...dir), a = 13 / L; pen.beginPath(); pen.moveTo(dir[0] * a, dir[1] * a); pen.lineTo(dir[0] * mix(a, 1, k), dir[1] * mix(a, 1, k)); pen.stroke();
  pen.font = '600 36px Inter, sans-serif'; pen.letterSpacing = '0.4px'; pen.textBaseline = 'middle';
  const w = pen.measureText(text).width + 44, x0 = s > 0 ? dir[0] : dir[0] - w;
  pen.globalAlpha = out * show; pen.shadowColor = 'rgba(0,0,0,.3)'; pen.shadowBlur = 24 * u; pen.shadowOffsetY = 6 * u;
  pen.fillStyle = 'rgba(18,22,28,.86)'; pen.beginPath(); pen.roundRect(x0, dir[1] - 34, w, 68, 14); pen.fill();
  pen.shadowColor = 'transparent'; pen.fillStyle = '#fff'; pen.fillText(text, x0 + 22, dir[1] + 2); pen.restore();
}
/** Red cross drawn over a 3D point: "not this". r in 1080-wide pixels. */
export function cross(t, at, r, t0, t1, hex = COLOR.merah) {
  if (t < t0 || t > t1) return;
  const [x, y] = onScreen(at), u = W / 1080, a = ramp(t, t0, t0 + 0.14), b = ramp(t, t0 + 0.12, t0 + 0.26); pen.save(); pen.translate(x, y); pen.scale(u, u); pen.globalAlpha = 1 - ramp(t, t1 - 0.2, t1); pen.lineCap = 'round'; pen.lineWidth = r * 0.2; pen.strokeStyle = hex; pen.shadowColor = 'rgba(0,0,0,.35)'; pen.shadowBlur = 16;
  for (const [k, s] of [[a, 1], [b, -1]]) if (k > 0) { pen.beginPath(); pen.moveTo(-r * s, -r); pen.lineTo(mix(-r * s, r * s, k), mix(-r, r, k)); pen.stroke(); }
  pen.restore();
}
/** Score board: a name, one big number, one small line. at: 3D point, [dx, dy]: offset in 1080-wide pixels. */
export function board(t, at, [dx, dy], name, value, unit, t0, t1, { hot = false, zoom = 1 } = {}) {
  if (t < t0 || t > t1) return;
  const [x, y] = onScreen(at), u = W / 1080, k = ramp(t, t0, t0 + 0.3) * (1 - ramp(t, t1 - 0.25, t1));
  pen.save(); pen.scale(u, u); pen.font = '700 78px Inter, sans-serif'; const big = pen.measureText(value).width; pen.font = '600 30px Inter, sans-serif'; const w = Math.max(big, pen.measureText(name).width, pen.measureText(unit).width) + 56, h = 178;
  const X = clamp(x / u + dx, 36, 1044 - w * zoom), Y = clamp(y / u + dy, 40, 1290 - h * zoom); pen.translate(X, Y); pen.scale(zoom, zoom); pen.globalAlpha = k; pen.shadowColor = 'rgba(0,0,0,.3)'; pen.shadowBlur = 24; pen.shadowOffsetY = 6; pen.fillStyle = 'rgba(18,22,28,.84)'; pen.beginPath(); pen.roundRect(0, 0, w, h, 20); pen.fill(); pen.shadowColor = 'transparent';
  pen.textBaseline = 'alphabetic'; pen.textAlign = 'left'; pen.fillStyle = 'rgba(246,240,228,.8)'; pen.fillText(name, 28, 46); pen.font = '700 78px Inter, sans-serif'; pen.fillStyle = hot ? '#ffb45e' : '#fff'; pen.fillText(value, 27, 118); pen.font = '600 26px Inter, sans-serif'; pen.fillStyle = 'rgba(246,240,228,.66)'; pen.fillText(unit, 28, 154); pen.restore();
}
/** Short white blink, for a rewind or an impact. */
export function blink(t, at, dur = 0.35, peak = 0.65) {
  const k = (t - at) / dur; if (k <= 0 || k >= 1) return;
  pen.fillStyle = `rgba(255,255,255,${peak * (1 - Math.abs(2 * k - 1))})`; pen.fillRect(0, 0, W, H);
}

// ---------------------------------------------------------------- film
/** Beat times straight from the voice: const say = await voice(); say('condong', 2) = when that word is spoken the 2nd time. */
export async function voice() {
  const words = (await loadCaptions()).flatMap((c) => c.words);
  return (word, nth = 1) => {
    const hit = words.filter((w) => w.say.includes(word.toLowerCase()))[nth - 1];
    if (!hit) throw new Error(`"${word}" (number ${nth}) is not in captions.json`);
    return hit.start;
  };
}
/** film3d({ duration, update(t), overlay(t), sfx: [...] }) starts everything. Must be the last call in story.js. */
export async function film3d({ duration, update, overlay = () => {}, sfx = [], light = () => {}, shutter = 0 }) {   // light(t): moves the sun, before the camera and shadows are set. shutter 0..1: motion blur on fast moves (part of a 1/30 s frame that the shutter is open); such frames are drawn several times
  await document.fonts.load('700 60px Inter'); await document.fonts.load('600 36px Inter');
  const caps = await loadCaptions(true);
  const paintFrame = (t, layer = 'full') => {
    if (layer === 'captions') { pen.clearRect(0, 0, W, H); drawCaptions(pen, caps, t, W); return; }
    const one = (s) => { light(s); update(s); fly(s); update(s); if (water) water.material.uniforms.time.value = s; cullPlants(camera); };   // the camera needs this frame's pit, and a story may use the camera's position
    const n = shutter ? smear(t) : 1; for (let i = 0; i < n; i++) { const s = n > 1 ? clamp(t + ((i + 0.5) / n - 0.5) * shutter / 30, 0, duration) : t; one(s); pen.globalAlpha = 1 / (i + 1); pen.drawImage(develop(s, focus, lensNow), 0, 0); }
    pen.globalAlpha = 1; if (n > 1) one(t); overlay(t);
    if (layer === 'full') drawCaptions(pen, caps, t, W);
  };
  /** How many times to draw a frame: from how far the middle and the edges of the picture travel while the shutter is open. */
  const smear = (t) => {
    const at = (s) => { update(s); fly(s); const c = camera.clone(); c.updateMatrixWorld(); return c; }, a = at(clamp(t - shutter / 60, 0, duration)), b = at(clamp(t + shutter / 60, 0, duration)); let far = 0;
    for (const [x, y] of [[0, 0], [-0.7, 0.5], [0.7, -0.5]]) { const p = new THREE.Vector3(x, y, 0.5).unproject(a).sub(a.position).normalize().multiplyScalar(focus).add(a.position).project(b); far = Math.max(far, Math.hypot((p.x - x) * W / 2, (p.y - y) * H / 2) * 1080 / W); }
    return far < 14 ? 1 : Math.min(9, 3 + Math.floor(far / 26));
  };
  const problems = () => {
    const out = [];
    for (const s of shots) {
      if (s.on) continue; update(s.t); fly(s.t);
      const cut = s.see.filter((p) => { const [x, y] = onScreen(p); return x < 0 || x > W || y < 0 || y > H; });
      if (cut.length) out.push(`${s.t}s: ${cut.length} of ${s.see.length} subject points are outside the frame`);
    }
    let p1, p2, last = -1; for (let i = 0; i <= duration * 30; i++) {   // one smooth take: no sudden change of speed between frames
      update(i / 30); fly(i / 30); const p = camera.position.clone();
      if (p2 && p.clone().add(p2).addScaledVector(p1, -2).length() > 0.05 * focus && i / 30 - last > 0.5) { last = i / 30; out.push(`${last.toFixed(2)}s: the camera jumps`); } p2 = p1; p1 = p;
    }
    const solids = scene.children.filter((o) => o !== sky && o !== water && !o.isInstancedMesh && !o.isSprite && !o.userData.skip), plants = [], M = new THREE.Matrix4();
    for (const o of scene.children) if (o.isInstancedMesh && !o.userData.traffic && o.instanceColor && o.layers.mask & 1) for (let i = 0; i < o.count; i++) { o.getMatrixAt(i, M); plants.push(new THREE.Vector3().setFromMatrixPosition(M).add(new THREE.Vector3(0, 4, 0))); }
    for (let t = 0; t <= duration; t += 0.25) {
      update(t); scene.updateMatrixWorld(); fly(t); const p = camera.position;
      if (p.y < floorAt(p) + 2.05) out.push(`${t}s: the ground is pushing the camera up`);
      const ray = new THREE.Raycaster(p, camera.getWorldDirection(new THREE.Vector3()), 0, Math.min(8, focus * 0.7)), near = Math.min(100, focus * focus * 0.5);   // a planned close-up (min) may come nearer
      if (ray.intersectObjects(solids.filter((o) => o.visible), true).some(({ point: q }) => floorAt(q) >= groundAt(q.x, q.z) || q.y > pit.max.value.y) || plants.some((q) => q.distanceToSquared(p) < near)) out.push(`${t}s: something is right in front of the camera`);
    }
    if (shots[0]?.t !== 0 || shots.at(-1)?.t !== duration) out.push(`shots must start at 0 and end at ${duration}`);
    if (caps.length && caps.at(-1).out > duration + 0.05) out.push(`captions run to ${caps.at(-1).out}s, past the end`);
    return out;
  };
  window.DRON = { duration, sfx, problems, captionKey: (t) => captionKey(caps, t), captionCount: caps.length,
      frame: (t, layer) => { paintFrame(t, layer); return film.toDataURL(layer === 'captions' ? 'image/png' : 'image/jpeg', 0.95); } };
  if (CAPTURE) return;
  paintFrame(0);
  const voice = new Audio('/assets/voiceover.mp3'); let from = null;
  film.onclick = () => { from = performance.now(); voice.currentTime = 0; voice.play().catch(() => {}); };
  const tick = () => { if (from !== null) paintFrame(Math.min(duration, voice.paused ? (performance.now() - from) / 1000 : voice.currentTime)); requestAnimationFrame(tick); };
  tick();
}
