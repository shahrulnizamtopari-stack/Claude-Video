// Voice time -> film time. The voice is never stretched; long gaps are shortened (tools/trim_gaps.py), none are added.
export const FPS = 30, LEAD = 0.12, DUR = 47.9;
export const PAUSES = [[2.670, -0.270], [4.785, -0.335], [7.365, -0.260], [9.010, -0.660], [12.735, -0.210], [14.620, -0.490], [16.510, -0.315], [17.955, -0.290], [19.125, -0.545], [22.840, -0.425], [24.375, -0.310], [25.410, -0.595], [27.730, -0.205], [29.705, -0.490], [32.035, -0.780], [33.935, -0.260], [35.775, -0.295], [37.725, -0.510], [39.570, -0.435], [43.420, -0.460], [45.730, -0.280], [47.550, -0.370], [49.838, -0.655], [52.508, -0.050], [54.725, -0.130]]; // [voice second, removed seconds]
export const w = (o) => LEAD + o + PAUSES.reduce((s, [t, d]) => s + (d < 0 ? Math.max(d, Math.min(0, t - o)) : o > t ? d : 0), 0);
// a cut sits just before the first word of its line: [shot id, voice second]
export const CUTS = [["1", -LEAD], ["2", 2.97], ["3", 5.07], ["4", 7.55], ["5", 9.70], ["6", 12.98], ["7", 15.14], ["8", 16.86], ["9", 19.70], ["10", 23.29], ["11", 26.04], ["12", 30.22], ["13", 32.80], ["14", 36.10], ["15", 38.27], ["16", 40.04], ["17", 42.00], ["18", 43.91], ["19", 46.04], ["20", 47.95], ["21", 50.60], ["22", 52.71], ["23", 53.42]].map(([n, t]) => [n, t < 0 ? 0 : Math.round(w(t) * FPS) / FPS]);
// subtitles in standard Malay (the voice is in Terengganu dialect): [voice start, voice end, text]
export const SUBS = [
  [0.1, 2.58, "Kau nak bina pelantar minyak tengah laut Terengganu."], [3.03, 4.74, "200 kilometer dari pantai."], [5.13, 7.28, "Tapi air dia 64 meter dalam."], [7.61, 8.93, "Tak ada tempat nak pijak."],
  [9.76, 11.92, "Jadi kau bina kaki dia di darat dulu."], [12.11, 12.67, "Baring."], [13.04, 14.55, "5,500 tan."], [15.20, 16.44, "Kau hantar dia naik tongkang."], [16.91, 17.90, "Tapi sampai sana,"], [18.34, 19.06, "dia baring lagi."],
  [19.76, 21.78, "Jadi kau masukkan air dalam kaki dia,"], [21.93, 22.82, "sikit-sikit."], [23.35, 24.33, "Satu hujung tenggelam,"], [24.77, 25.55, "dia pun tegak."], [26.10, 27.68, "Tapi nanti tengkujuh datang."], [27.97, 29.73, "Ombak boleh tolak dia tumbang."],
  [30.28, 32.08, "Jadi kau paku dia ke dasar laut."], [32.86, 33.90, "Tinggal bahagian atas."], [34.28, 35.71, "18,000 tan."], [36.16, 37.68, "Tiga kali ganda berat kaki dia."], [38.33, 39.52, "Kren biasa tak larat."],
  [40.10, 41.98, "Jadi kau bawa dia atas kapal,"], [42.06, 43.36, "masuk celah kaki tu."], [43.97, 45.67, "Lepas tu kau tak angkat apa-apa."], [46.10, 47.49, "Kau tenggelamkan kapal tu sikit."], [48.01, 49.73, "Pelantar pun duduk atas kaki dia."],
  [50.66, 52.30, "Kau baru je bina Tapis R."], [52.76, 53.15, "Tak."], [53.48, 54.66, "Pekerja yang bina."], [54.94, 56.19, "24 juta jam."],
].map(([a, b, t]) => [w(a), w(b), t]);
