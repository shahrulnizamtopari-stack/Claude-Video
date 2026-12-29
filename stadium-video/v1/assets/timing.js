// Voice time -> film time. The voice is never stretched; long gaps are shortened (tools/trim_gaps.py), none are added.
// The words "tiga puluh lapan pasang" (24.10-25.58 s of the recording) were cut out: the roof has 36 cable lines, counted on the map and on photographs.
export const FPS = 30, LEAD = 0.12, DUR = 51.4;
export const PAUSES = [[3.165, -0.250], [6.885, -0.820], [10.320, -0.435], [13.555, -0.380], [16.950, -0.385], [19.305, -0.440], [20.825, -0.200], [22.405, -0.325], [25.080, -0.330], [27.090, -0.250], [28.845, -0.235], [31.585, -0.485], [33.735, -0.230], [35.280, -0.375], [38.925, -0.545], [40.440, -0.270], [41.145, -0.105], [41.850, -0.140], [42.345, -0.185], [43.190, -0.435], [46.480, -0.310], [50.605, -0.365], [52.380, -0.350], [53.810, -0.160], [55.240, -0.535], [57.610, -0.475], [58.490, -0.255]]; // [voice second, removed seconds]
export const w = (o) => LEAD + o + PAUSES.reduce((s, [t, d]) => s + (d < 0 ? Math.max(d, Math.min(0, t - o)) : o > t ? d : 0), 0);
// a cut sits just before the first word of its line: [shot id, voice second]
export const CUTS = [["1", 0.00], ["2", 1.90], ["3", 3.46], ["4", 5.59], ["5", 7.75], ["6", 10.81], ["7", 13.99], ["8", 15.30], ["9", 17.39], ["10", 19.80], ["11", 21.07], ["12", 22.78], ["13", 25.46], ["14", 27.39], ["15", 29.13], ["16", 32.12], ["17", 34.01], ["18", 35.70], ["19", 37.78], ["20", 39.52], ["21", 40.76], ["22", 42.30], ["23", 43.68], ["24", 45.34], ["25", 46.84], ["26", 48.91], ["27", 51.02], ["28", 52.78], ["29", 54.02], ["30", 55.83], ["31", 58.13], ["32", 58.80]].map(([n, t]) => [n, t === 0 ? 0 : Math.round(w(t) * FPS) / FPS]);
// subtitles in standard Malay (the voice is in Terengganu dialect): [voice start, voice end, text]
export const SUBS = [
  [0.05, 3.15, "Kau nak tutup kepala 87,000 orang."],
  [3.50, 5.50, "Tapi kalau kau letak tiang,"],
  [5.60, 6.85, "ada yang tak nampak padang."],
  [7.79, 10.30, "Jadi kau buang semua tiang depan penonton."],
  [10.85, 13.53, "Tapi bumbung ni kena menganjur 66 meter."],
  [14.03, 15.25, "Kalau guna rasuk besi,"],
  [15.34, 16.92, "berat dia sendiri tarik dia ke bawah."],
  [17.43, 19.28, "Jadi kau guna kabel."],
  [19.84, 20.80, "Tapi kabel lembik."],
  [21.11, 22.38, "Dia cuma kuat bila ditarik."],
  [22.82, 25.05, "Jadi kau tarik, keliling stadium."],
  [25.50, 27.06, "Tapi bila semua tarik ke tengah,"],
  [27.43, 28.82, "yang luar nak masuk ke dalam."],
  [29.17, 31.56, "Jadi kau pasang gelang besi kat luar, tahan semua."],
  [32.16, 33.70, "Tapi kat tengah tu padang."],
  [34.05, 35.25, "Kabel nak ikat kat mana?"],
  [35.74, 37.72, "Jadi kau ikat kat dua lagi gelang,"],
  [37.82, 38.90, "tergantung atas udara."],
  [39.56, 40.42, "Cuba tengok basikal kau."],
  [40.80, 42.32, "Rim, jejari, hab."],
  [42.62, 43.16, "Sama je."],
  [43.72, 45.21, "Tapi bumbung ni ringan,"],
  [45.38, 46.45, "angin boleh angkat dia."],
  [46.88, 48.80, "Jadi satu kabel tahan dia dari jatuh,"],
  [48.95, 50.57, "satu lagi tahan dia dari terbang."],
  [51.06, 52.35, "Lepas tu kau hampar kain."],
  [52.82, 53.78, "Ya, kain."],
  [54.06, 55.22, "Lebih lima padang bola."],
  [55.87, 57.58, "Kau baru je bina Stadium Bukit Jalil."],
  [58.17, 58.47, "Tak."],
  [58.84, 59.75, "Pekerja yang bina."],
].map(([a, b, t]) => [w(a), w(b), t]);
