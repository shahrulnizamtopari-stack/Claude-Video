// Hand-written beat data for "Satu Kata #01 - Qarib" (times = voiceover seconds, see tools/transcript.json)
export const DURATION = 50.4;            // VO ends 46.9 + end card hold
export const HANDLE = "@lentera.kata";
// warmth: 0 cold moonlight (lalai / sedih), 1 lantern gold (rahmah)
export const WARMTH = [[0, 0], [16.45, 0], [17.9, 1], [26.9, 1], [28.1, 0.5], [35.3, 0.55], [40.7, 1], [60, 1]];
export const CAM = {
  ly: [[0, 0], [8.3, 0], [9.2, 0.55], [15.9, 0.55], [16.9, 0.15], [34.8, 0.15], [35.6, 0.55], [41.4, 0.55], [42, 0.3]],
  dz: [[0, 0], [8.2, 0], [9.0, -2.0], [15.9, -2.0], [16.9, 0], [25.2, 0], [25.9, -2.4], [26.9, -2.4], [27.9, 0], [34.9, 0], [35.6, -2.0], [41.0, -2.0], [41.9, 0], [60, 0]],   // zoom punch on "Dia dah dekat. Sekarang."
};
// source chip: [from, to, html]
export const SRC = [
  [12.7, 28.85, "<b>AL-BAQARAH</b> 2:186 <i>AL-QURAN</i>"],
  [28.95, 41.9, "<b>MUSNAD AHMAD</b> 11133 <i>HASAN SAHIH</i>"],
];
// hanging paper cards: drop time, out time
export const CARDS = {
  q1: { in: 8.75, out: 12.2, stamp: 11.3 },
  q2: { in: 10.05, out: 12.3, stamp: 11.48 },
  q3: { in: 10.5, out: 12.4, stamp: 11.66 },
  q4: { in: 12.55, out: 15.95, ghost: 14.35 },
  r1: { in: 35.4, out: 40.75 },
  r2: { in: 36.5, out: 40.85 },
  r3: { in: 38.2, out: 40.95 },
};
