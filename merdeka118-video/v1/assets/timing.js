// Voice time -> film time. The voice is never stretched; long gaps are shortened (tools/trim_gaps.py), none are added.
export const FPS = 30, LEAD = 0.12, DUR = 53.4;
export const PAUSES = [[2.970, -0.320], [5.280, -0.300], [8.060, -0.400], [10.505, -0.360], [13.225, -0.420], [15.745, -0.355], [18.635, -0.330], [19.630, -0.135], [20.630, -0.175], [21.940, -0.440], [24.665, -0.295], [26.670, -0.360], [29.145, -0.355], [31.065, -0.495], [32.725, -0.095], [33.855, -0.450], [36.505, -0.205], [37.850, -0.480], [40.555, -0.435], [43.210, -0.350], [45.450, -0.395], [47.015, -0.260], [48.590, -0.180], [50.245, -0.465], [51.750, -0.455], [53.240, -0.225], [54.525, -0.100], [55.408, -0.365], [58.343, -0.135]]; // [voice second, removed seconds]
export const w = (o) => LEAD + o + PAUSES.reduce((s, [t, d]) => s + (d < 0 ? Math.max(d, Math.min(0, t - o)) : o > t ? d : 0), 0);
// a cut sits just before the first word of its line: [shot id, voice second]
export const CUTS = [["1", -LEAD], ["2a", 3.32], ["2b", 5.51], ["3a", 8.49], ["3b", 10.9], ["4", 13.68], ["5a", 16.13], ["5b", 19.0], ["6a", 22.41], ["6b", 24.99], ["7a", 27.06], ["7b", 29.53], ["8", 31.59], ["9a", 34.34], ["9b", 38.36], ["10a", 41.02], ["10b", 43.59], ["11", 45.88], ["12", 50.74], ["13a", 52.24], ["13b", 53.5], ["14", 55.87], ["15", 58.62], ["16", 59.41]].map(([n, t]) => [n, t < 0 ? 0 : Math.round(w(t) * FPS) / FPS]);
// subtitles in standard Malay (the voice is in Terengganu dialect): [voice start, voice end, text]
export const SUBS = [
  [0, 2.86, "Kau nak bina menara kedua tertinggi di dunia."], [3.38, 5.17, "Tapi tapak dia sebelah stadium."], [5.57, 6.63, "Korek dalam sikit,"], [6.87, 7.96, "tanah tepi boleh runtuh."],
  [8.55, 10.39, "Jadi kau bina dinding bulat."], [10.96, 11.8, "Makin tanah tolak,"], [12.05, 13.11, "makin rapat dia mengunci."], [13.74, 15.63, "Tapi menara ni berat gila."],
  [16.19, 18.52, "Jadi kau tanam 137 tiang."], [19.06, 20.52, "Atas tu, kau tuang konkrit."], [20.9, 21.86, "Lapan kolam Olimpik."], [22.47, 24.56, "Tapi konkrit kena naik 500 meter."], [25.05, 25.69, "Lambat sikit,"], [25.92, 26.56, "keras dalam paip."],
  [27.12, 29.04, "Jadi kau buat resepi konkrit sendiri."], [29.59, 30.13, "Sekali pam,"], [30.36, 30.96, "terus sampai atas."], [31.65, 32.61, "Tapi makin tinggi,"], [32.91, 33.74, "makin kuat angin tolak."],
  [34.4, 36.4, "Jadi kau pasang lapan tiang gergasi,"], [36.8, 37.74, "ikat dengan teras tengah."], [38.42, 40.45, "Macam kau buka kaki bila berdiri dalam LRT."], [41.08, 43.14, "Tapi atas sana, kilat pun dekat."], [43.65, 45.34, "Siren bunyi, semua turun."],
  [45.94, 46.92, "Sekarang tinggal mercu."], [47.36, 48.48, "160 meter."], [48.86, 50.14, "900 tan lebih."], [50.8, 51.64, "Kren mana nak angkat?"], [52.3, 53.13, "Tak payah angkat."], [53.56, 54.42, "Kau tolak dia naik,"], [54.72, 55.21, "dari bawah."],
  [55.93, 58.1, "Kau baru je bina Merdeka 118."], [58.68, 59.07, "Tak."], [59.47, 61.1, "Lebih 3,000 pekerja yang bina."],
].map(([a, b, t]) => [w(a), w(b), t]);
