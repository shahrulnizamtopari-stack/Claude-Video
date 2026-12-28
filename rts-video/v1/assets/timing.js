// Voice time -> film time. The voice is never stretched; long gaps are shortened (tools/trim_gaps.py), none are added.
export const FPS = 30, LEAD = 0.12, DUR = 47.8;
export const PAUSES = [[2.075, -0.135], [3.825, -0.270], [6.835, -0.155], [8.595, -0.575], [11.835, -0.160], [13.235, -0.130], [15.745, -0.330], [16.880, -0.250], [18.520, -0.600], [22.260, -0.105], [24.105, -0.375], [26.985, -0.530], [30.880, -0.610], [34.130, -0.135], [36.085, -0.405], [38.315, -0.315], [41.655, -0.615], [44.145, -0.335], [45.705, -0.270], [47.900, -0.310], [49.662, -0.275], [51.524, -0.145], [52.243, -0.090]]; // [voice second, removed seconds]
export const w = (o) => LEAD + o + PAUSES.reduce((s, [t, d]) => s + (d < 0 ? Math.max(d, Math.min(0, t - o)) : o > t ? d : 0), 0);
// a cut sits just before the first word of its line: [shot id, voice second]
export const CUTS = [["1", 0.00], ["2", 4.10], ["3", 5.36], ["4", 7.03], ["5", 9.20], ["6", 12.03], ["7", 13.40], ["8", 16.11], ["9", 17.15], ["10", 19.15], ["11", 22.39], ["12", 24.51], ["13", 27.55], ["14", 28.53], ["15", 31.52], ["16", 34.30], ["17", 36.52], ["18", 38.66], ["19", 42.28], ["20", 44.50], ["21", 46.00], ["22", 50.03], ["23", 51.78], ["24", 52.43]].map(([n, t]) => [n, t === 0 ? 0 : Math.round(w(t) * FPS) / FPS]);
// subtitles in standard Malay (the voice is in Terengganu dialect): [voice start, voice end, text]
export const SUBS = [
  [0.06, 1.96, "Kau nak bina landasan kereta api atas laut,"],
  [2.30, 3.72, "dari JB ke Singapura."],
  [4.18, 5.15, "Kau mula dari sini,"],
  [5.40, 6.72, "Singapura mula dari sana."],
  [7.08, 8.50, "Kena jumpa tepat kat tengah."],
  [9.26, 11.75, "Tapi tiang tak boleh letak atas dasar laut macam tu je."],
  [12.08, 13.13, "Jadi kau korek lubang,"],
  [13.45, 14.45, "2 meter lebar,"],
  [14.55, 15.64, "30 meter dalam."],
  [16.16, 16.78, "Isi konkrit."],
  [17.21, 18.42, "Baru tiang boleh berdiri."],
  [19.21, 20.98, "Tapi landasan dia berat sangat,"],
  [21.20, 22.16, "tak boleh angkat sekali."],
  [22.45, 24.00, "Jadi kau buat sekeping-sekeping."],
  [24.57, 26.88, "Belah Johor je, 919 keping."],
  [27.60, 28.38, "Kau gantung,"],
  [28.58, 29.67, "cucuk kabel keluli,"],
  [29.94, 30.78, "tarik sampai ketat."],
  [31.58, 34.02, "Tapi kat Tambak Johor, kereta tak berhenti lalu."],
  [34.35, 35.98, "Tak boleh letak penyangga tengah jalan."],
  [36.58, 38.21, "Jadi kau bina dari satu tiang."],
  [38.72, 39.49, "Kiri sekeping,"],
  [39.71, 40.42, "kanan sekeping,"],
  [40.68, 41.55, "macam penimbang."],
  [42.34, 44.06, "Akhirnya dua negara dah nak jumpa."],
  [44.56, 45.60, "Tinggal 17 meter."],
  [46.06, 47.79, "Jadi kau tuang keping yang terakhir."],
  [48.30, 49.48, "340 tan."],
  [50.08, 51.33, "Kau baru je bina RTS."],
  [51.84, 52.05, "Tak."],
  [52.49, 54.42, "Pekerja dari dua belah laut yang bina."],
].map(([a, b, t]) => [w(a), w(b), t]);
