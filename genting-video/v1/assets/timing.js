// Voice time -> film time. The voice is never stretched; long gaps are shortened (tools/trim_gaps.py), none are added.
export const FPS = 30, LEAD = 0.12, DUR = 54.6;
export const PAUSES = [[4.625, -0.135], [6.795, -0.230], [8.655, -0.125], [12.950, -0.290], [15.145, -0.100], [18.555, -0.260], [20.555, -0.160], [23.465, -0.205], [26.300, -0.405], [29.770, -0.220], [31.305, -0.300], [33.865, -0.175], [36.145, -0.100], [38.425, -0.120], [39.940, -0.490], [41.815, -0.115], [43.630, -0.195], [48.625, -0.455], [53.290, -0.425], [55.995, -0.450], [56.935, -0.135]]; // [voice second, removed seconds]
export const w = (o) => LEAD + o + PAUSES.reduce((s, [t, d]) => s + (d < 0 ? Math.max(d, Math.min(0, t - o)) : o > t ? d : 0), 0);
// a cut sits just before the first word of its line: [shot id, voice second]
export const CUTS = [["1", 0.00], ["2", 2.14], ["3", 4.81], ["4", 7.08], ["5", 8.83], ["6", 10.75], ["7", 12.06], ["8", 13.29], ["9", 15.30], ["10", 17.19], ["11", 18.93], ["12", 20.77], ["13", 22.33], ["14", 23.69], ["15", 26.76], ["16", 28.53], ["17", 30.04], ["18", 31.62], ["19", 34.07], ["20", 36.30], ["21", 37.33], ["22", 38.60], ["23", 40.43], ["24", 41.98], ["25", 43.88], ["26", 45.77], ["27", 47.02], ["28", 49.13], ["29", 51.26], ["30", 53.76], ["31", 56.50], ["32", 57.12]].map(([n, t]) => [n, t === 0 ? 0 : Math.round(w(t) * FPS) / FPS]);
// subtitles in standard Malay (the voice is in Terengganu dialect): [voice start, voice end, text]
export const SUBS = [
  [0.02, 2.10, "Kau nak hantar orang naik Genting."],
  [2.18, 4.60, "Tapi gunung dia curam, hutan tebal."],
  [4.85, 6.80, "Jadi kau buat jalan di udara."],
  [7.12, 8.62, "Kau pacak dua puluh dua tiang."],
  [8.87, 10.62, "Tapi kau tak nak tebang banyak pokok."],
  [10.79, 12.04, "Jadi kau terbangkan barang"],
  [12.08, 12.98, "naik helikopter."],
  [13.33, 15.12, "Tapi tiang di lereng boleh bergerak."],
  [15.34, 17.15, "Jadi kau bagi dia empat kaki konkrit,"],
  [17.22, 18.56, "tembus sampai batu gunung."],
  [18.97, 20.56, "Lepas itu kau gantung kabel."],
  [20.81, 22.31, "Sambung hujung dengan hujung,"],
  [22.36, 23.48, "jadi satu gelung."],
  [23.73, 26.32, "Satu kabel ini yang angkat, dia juga yang tarik."],
  [26.80, 28.42, "Tapi gelung ini tak berhenti."],
  [28.57, 29.80, "Enam meter sesaat."],
  [30.08, 31.34, "Macam mana orang nak naik?"],
  [31.66, 33.90, "Jadi kau bagi setiap gondola satu tangan."],
  [34.11, 36.14, "Sampai stesen, tangan itu lepaskan kabel."],
  [36.34, 37.25, "Kabel terus lari."],
  [37.37, 38.44, "Gondola perlahan."],
  [38.64, 39.96, "Orang masuk, pintu tutup."],
  [40.46, 41.80, "Tapi kabel tengah laju."],
  [42.02, 43.66, "Kalau genggam terus, tersentap."],
  [43.92, 45.74, "Jadi kau pecut gondola dulu,"],
  [45.80, 46.95, "sampai sama laju."],
  [47.06, 48.66, "Baru tangan itu genggam balik."],
  [49.17, 51.16, "Atas gaung, spring yang pegang dia."],
  [51.30, 53.32, "Elektrik putus pun, dia tak lepas."],
  [53.80, 56.02, "Kau baru saja bina Genting SkyWay."],
  [56.54, 56.98, "Tak."],
  [57.16, 58.70, "Pekerja yang bina."],
].map(([a, b, x]) => [w(a), w(b), x]);
