// Voice time -> film time. The voice is never stretched; long gaps are shortened (tools/trim_gaps.py), none are added.
export const FPS = 30, LEAD = 0.12, DUR = 49.0;
export const PAUSES = [[2.245, -0.260], [4.285, -0.255], [6.355, -0.330], [8.980, -0.130], [11.565, -0.485], [17.405, -0.395], [19.360, -0.380], [21.700, -0.520], [24.480, -0.095], [26.160, -0.135], [27.640, -0.395], [28.890, -0.100], [29.770, -0.630], [32.380, -0.540], [37.675, -0.615], [39.380, -0.130], [40.975, -0.110], [41.730, -0.405], [45.025, -0.335], [47.565, -0.220], [50.270, -0.490], [53.125, -0.330]]; // [voice second, removed seconds]
export const w = (o) => LEAD + o + PAUSES.reduce((s, [t, d]) => s + (d < 0 ? Math.max(d, Math.min(0, t - o)) : o > t ? d : 0), 0);
// a cut sits just before the first word of its line: [shot id, voice second]
export const CUTS = [["1", 0.00], ["2", 2.54], ["3", 4.56], ["4", 6.70], ["5", 9.14], ["6", 10.38], ["7", 12.08], ["8", 15.28], ["9", 17.83], ["10", 19.78], ["11", 22.25], ["12", 24.61], ["13", 26.33], ["14", 28.06], ["15", 30.43], ["16", 32.95], ["17", 35.42], ["18", 38.32], ["19", 40.27], ["20", 41.12], ["21", 42.17], ["22", 43.60], ["23", 45.39], ["24", 47.82], ["25", 50.79], ["26", 53.49], ["27", 54.12]].map(([n, t]) => [n, t === 0 ? 0 : Math.round(w(t) * FPS) / FPS]);
// subtitles in standard Malay (the voice is in Terengganu dialect): [voice start, voice end, text]
export const SUBS = [
  [0.02, 2.15, "Kau nak bina masjid yang nampak terapung."],
  [2.59, 4.18, "Tapi masjid ni konkrit."],
  [4.62, 6.27, "Letak atas air, tenggelam."],
  [6.77, 8.90, "Jadi kau pacak tiang dalam tasik,"],
  [9.19, 10.26, "ikat dengan rasuk,"],
  [10.41, 11.50, "letak lantai atas dia."],
  [12.13, 15.10, "Tapi kalau tiang nampak, orang tahu dia tak terapung."],
  [15.33, 17.32, "Jadi kau buat lantai tu rapat dengan air."],
  [17.88, 19.28, "Dari jauh, tiang hilang."],
  [19.83, 21.62, "1,000 orang boleh sembahyang atas dia."],
  [22.30, 24.23, "Tapi tasik ni dekat dengan laut."],
  [24.65, 26.07, "Air masin boleh masuk dalam konkrit,"],
  [26.38, 27.56, "makan besi kat dalam."],
  [28.11, 28.80, "Besi kembang,"],
  [29.07, 29.69, "konkrit pecah."],
  [30.48, 32.29, "Dari atas, kau tak nampak apa-apa."],
  [33.00, 35.34, "Jadi lepas 32 tahun,"],
  [35.44, 37.60, "buat kali pertama, kau keringkan tasik dia."],
  [38.37, 39.24, "Baru nampak."],
  [39.58, 40.14, "Tiang,"],
  [40.30, 40.90, "rasuk,"],
  [41.16, 41.65, "teritip."],
  [42.22, 43.50, "Ikan dalam tu pun dijual,"],
  [43.64, 44.74, "duit masuk tabung masjid."],
  [45.44, 47.48, "Sekarang tiang dengan rasuk tu tengah dibaiki."],
  [47.87, 50.19, "Nanti air masuk balik, dan dia terapung semula."],
  [50.84, 53.05, "Kau baru je bina Masjid Terapung Kuala Ibai."],
  [53.54, 53.92, "Tak."],
  [54.16, 55.13, "Pekerja yang bina."],
].map(([a, b, t]) => [w(a), w(b), t]);
