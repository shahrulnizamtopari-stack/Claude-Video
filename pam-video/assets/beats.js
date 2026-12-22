// Silent preview: beat times in seconds, hand-set. Retime from the voiceover when there is one.
export const DURATION = 18;
export const HANDLE = "animoro studio";
export const T = {
  explode: [2.7, 3.7], join: [4.7, 5.5],
  cut: [5.6, 6.6], uncut: [15.1, 15.9],
  slowUp: [7.0, 8.7], slowDown: [9.2, 11.7],
  toLow: [9.0, 10.0], toWide: [11.6, 12.8],
  wheelIn: [11.7, 12.6], land: [11.7, 12.6], connect: [12.2, 12.9],
};
// handle height over time: [time, 0 = down .. 1 = up]
export const STROKE = [[0, 0], [0.35, 0], [1.05, 1], [1.2, 1], [1.6, 0], [7.0, 0], [8.7, 1], [9.2, 1], [11.7, 0], [12.9, 0], [13.25, 1], [13.6, 0], [13.95, 1], [14.3, 0], [14.65, 1], [15.0, 0], [18, 0]];
export const OPEN_AT = 0.42; // the check valve opens when the handle is this far from the bottom
export const END_TITLE = [15.8, 17.4, "Nak aku *bongkar* apa lepas ni?"];
export const END_LINE = [16.3, 17.4, "Tulis kat *komen!*"];
export const LABELS = [
  ["rod", "batang", 3.5, 4.8, [250, -40], null],
  ["piston", "omboh", 3.6, 4.8, [-250, 0], null],
  ["ball", "injap", 3.7, 4.8, [-60, -190], null],
  ["barrel", "silinder", 6.4, 7.5, [-240, -60], null],
  ["piston", "omboh", 7.7, 9.1, [-250, -30], [7.7, 8.5]],
  ["air", "angin termampat", 9.9, 11.5, [320, -200], [9.9, 11.5]],
  ["ball", "injap bebola", 10.3, 11.6, [170, -290], [10.6, 11.6]],
  ["gauge", "tekanan", 13.0, 15.0, [10, -190], null],
];
