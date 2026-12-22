// Pure helpers shared by the engine and the stories.
export const clamp = (x, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, x));
export const mix = (a, b, k) => a + (b - a) * k;
/** 0 before a, 1 after b, smooth in between. */
export const ramp = (t, a, b) => { const k = clamp((t - a) / (b - a)); return k * k * (3 - 2 * k); };
/** 0 -> 1 with a small overshoot: things that are built. */
export const grow = (t, at, dur = 0.6) => {
  const k = clamp((t - at) / dur);
  return k === 0 ? 0 : 1 - Math.exp(-6 * k) * Math.cos(4.4 * k) * (1 - k);
};
/** 1 -> 0: things that go away. */
export const shrink = (t, at, dur = 0.4) => 1 - ramp(t, at, at + dur);
/** Damped shake after an impact. */
export const shake = (t, at, amp = 1, hz = 7, fade = 4) => t < at ? 0 : amp * Math.exp(-fade * (t - at)) * Math.sin((t - at) * hz * Math.PI * 2);
export function random(seed = 1) {
  let s = (seed * 2654435761) >>> 0 || 1;
  return () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; };
}
const lattice = (x, z) => { const s = Math.sin(x * 127.1 + z * 311.7) * 43758.5453; return s - Math.floor(s); };
export function noise(x, z) {
  const xi = Math.floor(x), zi = Math.floor(z), u = ramp(x - xi, 0, 1), v = ramp(z - zi, 0, 1);
  return mix(mix(lattice(xi, zi), lattice(xi + 1, zi), u), mix(lattice(xi, zi + 1), lattice(xi + 1, zi + 1), u), v);
}
export const layered = (x, z) => noise(x, z) * 0.55 + noise(x * 2.1 + 7, z * 2.1) * 0.29 + noise(x * 4.3, z * 4.3 + 3) * 0.16;
