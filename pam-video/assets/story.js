// hand-timed captions for the silent preview: [start, end, text], * marks a key word
const RAW = [
  [0.15, 2.5, "Pam ni boleh tekan angin lebih kuat dari *tayar* *kereta.*"],
  [2.65, 4.6, "Jom *bongkar* apa ada kat dalam."],
  [5.4, 6.9, "Sekarang kita *belah* dua."],
  [7.0, 9.0, "*Tarik* ke atas, angin masuk."],
  [9.15, 10.55, "*Tolak* ke bawah, angin kena *himpit.*"],
  [10.65, 12.0, "Injap terbuka, angin *keluar!*"],
  [12.6, 15.0, "Ulang laju-laju, tayar pun *keras.*"],
];
export const LINES = RAW.map(([a, b, s]) => ({ a, b, words: s.split(" ").map((w, i) => ({ t: w.replace(/\*/g, ""), k: w.startsWith("*"), at: a + i * 0.17 })) }));
