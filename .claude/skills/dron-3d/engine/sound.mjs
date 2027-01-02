// Sound effects made from scratch (no samples, nothing to license), then mixed under the voice.
import { spawnSync } from 'node:child_process';
import { writeFileSync, existsSync } from 'node:fs';
const RATE = 48000, TAU = Math.PI * 2;
const noise = (seed) => { let s = seed * 7919 + 1; return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 2147483648 - 1; }; };
const fade = (t, d, a, b) => Math.min(1, t / a, Math.max(0, (d - t) / b));
/** One-pole low-pass on noise; hz can change over time. */
const soft = (seed) => { const n = noise(seed); let y = 0; return (hz) => (y += (1 - Math.exp(-TAU * hz / RATE)) * (n() - y)); };

// each maker: (length in s, seed) -> (t) => sample.   beds use from/to, hits use at
const BEDS = {
  angin: (d, s) => { const a = soft(s), b = soft(s + 1); return (t) => (a(700 + 300 * Math.sin(t * 1.7)) - b(180)) * 1.1 * fade(t, d, 0.6, 0.7); },
  air: (d, s) => { const a = soft(s), b = soft(s + 1); return (t) => (a(1500) - b(500)) * (0.45 + 0.2 * Math.sin(t * 2.3)) * fade(t, d, 0.6, 0.7); },
  derit: (d) => (t) => 0.35 * Math.sin(TAU * 74 * t + 4 * Math.sin(TAU * 0.6 * t)) * (0.6 + 0.4 * Math.sin(TAU * 9 * t)) * fade(t, d, 0.5, 0.3),
  ketuk: (d, s) => { const n = noise(s); return (t) => { const k = t % 0.16; return (0.4 * Math.sin(TAU * 620 * k) + 0.2 * n()) * Math.exp(-45 * k) * fade(t, d, 0.05, 0.1); }; },
  enjin: (d, s) => { const a = soft(s), b = soft(s + 1); return (t) => (a(190) * 3.2 + (0.5 + 0.5 * Math.sin(TAU * 0.31 * t)) * (b(900) - a(190)) * 0.35 + 0.05 * Math.sin(TAU * 58 * t + 2 * Math.sin(TAU * 0.4 * t))) * fade(t, d, 0.4, 0.5); },
  bara: (d, s) => { const a = soft(s), n = noise(s + 1), r = noise(s + 2); let e = 0; return (t) => { if (r() > 0.9994) e = 0.3 + 0.7 * Math.abs(r()); e *= 0.9935; return (a(260) * 2.6 + n() * e * 0.8) * fade(t, d, 0.25, 0.3); }; },   // a fire: roar and crackle
  loceng: (d) => (t) => { const k = t % 0.075; return (Math.sin(TAU * 1180 * t) + 0.6 * Math.sin(TAU * 2990 * t) + 0.3 * Math.sin(TAU * 4410 * t)) * 0.16 * (0.35 + 0.65 * Math.exp(-38 * k)) * fade(t, d, 0.06, 0.25); },   // fire alarm bell
  jengkerik: (d) => (t) => { const a = t % 0.92, k = (t % 0.046) / 0.046, b = (t + 0.4) % 1.31; return (Math.sin(TAU * 4350 * t) * (a < 0.33 ? Math.sin(Math.PI * k) ** 2 : 0) * 0.13 + Math.sin(TAU * 3720 * t) * (b < 0.5 ? Math.sin(Math.PI * k) ** 2 : 0) * 0.07) * fade(t, d, 0.4, 0.5); },   // crickets at night
  seram: (d, s) => { const a = soft(s); return (t) => (0.34 * Math.sin(TAU * 55 * t) + 0.24 * Math.sin(TAU * 58.3 * t) + 0.10 * Math.sin(TAU * 116.5 * t + 2 * Math.sin(TAU * 0.3 * t)) + a(240) * 0.9) * (0.7 + 0.3 * Math.sin(TAU * 0.45 * t)) * fade(t, d, 0.5, 0.35); },   // uneasy low hum
  rel: (d, s) => { const a = soft(s); return (t) => { const k = t % 0.62; return (a(420) * 1.6 + 0.35 * Math.sin(TAU * 95 * k) * Math.exp(-30 * k) + 0.25 * Math.sin(TAU * 110 * Math.max(0, k - 0.12)) * Math.exp(-30 * Math.max(0, k - 0.12))) * fade(t, d, 0.6, 0.8); }; },
  gesek: (d, s) => { const a = soft(s), n = noise(s + 1); return (t) => { const w = 1 + 0.035 * Math.sin(TAU * 5.3 * t) + 0.02 * Math.sin(TAU * 23 * t); return (0.30 * Math.sin(TAU * 1830 * w * t) + 0.22 * Math.sin(TAU * 2710 * w * t + 1.3 * Math.sin(TAU * 37 * t)) + 0.12 * Math.sin(TAU * 4020 * w * t) + 0.30 * n() * (0.5 + 0.5 * Math.sin(TAU * 31 * t)) + a(300) * 2.2) * 0.62 * fade(t, d, 0.05, 0.18); }; },   // steel jaws on a steel rail
};
const HITS = {
  gemuruh: [2, (d, s) => { const a = soft(s); return (t) => a(110) * 5 * fade(t, d, 0.15, 1.2); }],
  retak: [0.4, (d, s) => { const n = noise(s); return (t) => n() * (Math.exp(-28 * t) + 0.6 * Math.exp(-40 * Math.abs(t - 0.09))) * 0.7; }],
  hentak: [0.9, () => (t) => Math.sin(TAU * (46 * t + 5 * (1 - Math.exp(-18 * t)))) * Math.exp(-5.5 * t)],
  percik: [1.8, (d, s) => { const a = soft(s); return (t) => a(2600 * Math.exp(-1.3 * t) + 300) * 1.8 * Math.min(1, t / 0.03) * Math.exp(-2.6 * t); }],
  desir: [0.7, (d, s) => { const a = soft(s), b = soft(s + 1); return (t) => (a(400 + 5200 * t / d) - b(300)) * 0.9 * Math.sin(Math.PI * t / d) ** 2; }],
  ting: [0.9, () => (t) => (Math.sin(TAU * 1046 * t) + 0.4 * Math.sin(TAU * 2637 * t)) * 0.28 * Math.exp(-7 * t)],
  hon: [0.42, (d) => (t) => (Math.sign(Math.sin(TAU * 415 * t)) * 0.5 + Math.sin(TAU * 523 * t) * 0.6 + 0.3 * Math.sin(TAU * 1046 * t)) * 0.22 * fade(t, d, 0.015, 0.06)],
  guli: [0.30, (d, s) => { const n = noise(s), f = 1 + 0.03 * Math.sin(s * 2.7); return (t) => 0.55 * (Math.sin(TAU * 2310 * f * t) * Math.exp(-62 * t) + 0.55 * Math.sin(TAU * 4870 * f * t) * Math.exp(-95 * t) + 0.3 * Math.sin(TAU * 7630 * f * t) * Math.exp(-150 * t) + 0.75 * Math.sin(TAU * 205 * t) * Math.exp(-34 * t) + 0.35 * n() * Math.exp(-420 * t)); }],   // a glass marble on a hard floor
  tok: [0.25, (d, s) => { const n = noise(s); return (t) => (0.9 * Math.sin(TAU * 148 * t) * Math.exp(-26 * t) + 0.4 * Math.sin(TAU * 390 * t) * Math.exp(-48 * t) + 0.3 * n() * Math.exp(-200 * t)); }],   // knuckles on a door
  dentum: [0.5, (d, s) => { const n = noise(s); return (t) => 0.6 * (Math.sin(TAU * 523 * t) * Math.exp(-16 * t) + 0.6 * Math.sin(TAU * 1317 * t) * Math.exp(-24 * t) + 0.35 * Math.sin(TAU * 2890 * t) * Math.exp(-40 * t) + 0.8 * Math.sin(TAU * 120 * t) * Math.exp(-20 * t) + 0.3 * n() * Math.exp(-180 * t)); }],   // a metal pipe knocking on its hook
  tang: [1.1, (d, s) => { const n = noise(s), f = 1 + 0.06 * Math.sin(s * 3.1); return (t) => { const k = 1 - 0.18 * Math.min(1, t * 3); return 0.62 * (Math.sin(TAU * 196 * f * k * t) * Math.exp(-4.5 * t) + 0.7 * Math.sin(TAU * 517 * f * k * t) * Math.exp(-6 * t) + 0.5 * Math.sin(TAU * 1240 * f * k * t) * Math.exp(-10 * t) + 0.3 * Math.sin(TAU * 2870 * f * t) * Math.exp(-18 * t)) + 0.9 * n() * Math.exp(-60 * t); }; }],   // a steel rope that snaps
  pop: [0.16, () => (t) => Math.sin(TAU * (320 * t + 1500 * t * t)) * 0.5 * Math.exp(-22 * t)],
};
export const SOUNDS = { beds: Object.keys(BEDS), hits: Object.keys(HITS) };

export function synth(cues, duration, file) {
  const mixdown = new Float32Array(Math.ceil(duration * RATE));
  cues.forEach((c, i) => {
    const bed = BEDS[c.type], hit = HITS[c.type];
    if (!bed && !hit) throw new Error(`unknown sound "${c.type}". Beds: ${SOUNDS.beds}. Hits: ${SOUNDS.hits}`);
    const start = bed ? c.from : c.at, len = bed ? c.to - c.from : (c.dur ?? hit[0]);
    if (!(len > 0) || !(start >= 0)) throw new Error(`sound ${i} (${c.type}) needs ${bed ? 'from and to' : 'at'}`);
    const make = (bed ?? hit[1])(len, i + 1), at = Math.round(start * RATE), gain = c.gain ?? 1;
    for (let k = 0; k < len * RATE && at + k < mixdown.length; k++) mixdown[at + k] += make(k / RATE) * gain;
  });
  const pcm = Buffer.alloc(44 + mixdown.length * 2);
  pcm.write('RIFF', 0); pcm.writeUInt32LE(36 + mixdown.length * 2, 4); pcm.write('WAVEfmt ', 8);
  pcm.writeUInt32LE(16, 16); pcm.writeUInt16LE(1, 20); pcm.writeUInt16LE(1, 22); pcm.writeUInt32LE(RATE, 24);
  pcm.writeUInt32LE(RATE * 2, 28); pcm.writeUInt16LE(2, 32); pcm.writeUInt16LE(16, 34); pcm.write('data', 36); pcm.writeUInt32LE(mixdown.length * 2, 40);
  mixdown.forEach((v, i) => pcm.writeInt16LE(Math.round(Math.max(-1, Math.min(1, v * 0.5)) * 32767), 44 + i * 2));
  writeFileSync(file, pcm);
}
function ff(args) {
  const r = spawnSync('ffmpeg', ['-hide_banner', '-y', ...args], { encoding: 'utf8', maxBuffer: 1 << 26 });
  if (r.status !== 0) throw new Error('ffmpeg: ' + r.stderr.slice(-800));
  return r.stderr;
}
export function loudness(file) {
  const log = ff(['-nostats', '-i', file, '-af', 'ebur128=peak=true', '-f', 'null', '-']);
  const last = (re) => +([...log.matchAll(re)].at(-1)?.[1] ?? NaN);
  return { lufs: last(/I:\s+(-?[\d.]+) LUFS/g), peak: last(/Peak:\s+(-?[\d.]+) dBFS/g) };
}
/** Voice at -14 LUFS with effects about 16 dB under it. Without a voice, effects alone at -17 LUFS. */
export function mixAudio({ voice, cues, duration, dir }) {
  const sfx = `${dir}/sfx.wav`, out = `${dir}/audio.wav`;
  synth(cues, duration, sfx);
  const hasVoice = existsSync(voice), sfxLevel = loudness(sfx).lufs, audible = sfxLevel > -69;
  const gain = (target, now) => (target - now).toFixed(2);
  const finish = `apad=whole_dur=${duration},atrim=0:${duration},alimiter=limit=0.84:level=false`;
  if (hasVoice) {
    const v = gain(-14, loudness(voice).lufs), s = audible ? gain(-30, sfxLevel) : 0;
    ff(['-i', voice, '-i', sfx, '-filter_complex', `[0]aresample=48000,aformat=channel_layouts=stereo,volume=${v}dB[a];[1]aformat=channel_layouts=stereo,volume=${s}dB[b];[a][b]amix=2:duration=longest:normalize=0,${finish}`, out]);
  } else ff(['-i', sfx, '-af', `aformat=channel_layouts=stereo,volume=${audible ? gain(-17, sfxLevel) : 0}dB,${finish}`, out]);
  return { file: out, hasVoice, ...loudness(out) };
}
