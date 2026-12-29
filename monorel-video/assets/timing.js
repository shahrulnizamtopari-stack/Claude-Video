// Raw voice time -> film time. The voice is never stretched: long silences were shortened (tools/trim_voice.py) and one breath added after the question.
export const FPS = 30, LEAD = 0.3;
export const PAUSES = []; // already inside assets/voiceover.wav
export const GAPS = [[6.43, -0.32], [9.18, 1.13], [10.54, 0.32], [16.33, -0.06], [18.7, -0.15], [20.15, -0.1], [26.61, -0.22], [30.52, -0.24], [33.43, -0.2], [34.97, -0.27], [36.97, -0.09], [45.24, -0.23], [48.16, -0.04], [51.05, -0.19], [52.48, -0.13], [58.67, -0.12], [61.76, -0.27], [65.75, -0.25], [70.39, -0.1]];
export const w = (o) => LEAD + o + GAPS.reduce((s, [t, d]) => s + (o > t ? d : 0), 0);
export const END = 71.9, DUR = Math.round((w(END) + 3.9) * 10) / 10;
export const SUBS = [ // subtitles in standard Malay: [raw voice start, end, text]
  [0.0, 0.98, "Nampak jambatan ni?"], [1.2, 3.35, "Dia dibina untuk monorel."], [3.52, 6.2, "Tapi tak ada satu pun monorel pernah lalu atas dia."], [6.82, 9.0, "Jadi, kenapa jambatan ni terbiar?"], [9.4, 10.3, "Jom undur masa."],
  [10.93, 13.55, "Dulu, Putrajaya dirancang ada monorel sendiri."], [13.73, 16.25, "Dua laluan, lebih kurang 20 kilometer."], [16.52, 18.5, "Anggaran kos, 400 juta ringgit."], [18.98, 20.0, "Jambatan pun naik."], [20.38, 22.4, "Kabel ditarik, dek digantung."], [22.53, 24.4, "Rentang tengah dia, 240 meter,"], [24.45, 26.35, "tanpa satu tiang pun kat tengah."],
  [26.95, 28.65, "Bawah tanah pula, ada terowong."], [28.85, 30.25, "Tinggal tunggu monorel je."], [30.92, 32.15, "Tapi tahun 2004,"], [32.28, 33.2, "bajet tersekat."], [33.76, 34.7, "Kerja berhenti."], [35.36, 36.85, "Monorel tak sampai-sampai."], [37.2, 38.3, "Bandar makin besar."], [38.45, 39.6, "Pokok makin tinggi."], [39.74, 41.45, "Jambatan ni tetap kosong."], [41.68, 42.5, "Setahun."], [42.67, 43.55, "Sepuluh tahun."], [43.72, 44.95, "Dua puluh tahun."],
  [45.61, 48.05, "Julai 2026, jawapan rasmi keluar."], [48.36, 50.8, "Projek monorel ni dah tak berdaya maju."], [51.4, 52.3, "Habis cerita?"], [52.78, 53.75, "Belum."], [53.89, 56.3, "20 juta ringgit dibelanjakan untuk jambatan ni."], [56.46, 57.5, "Bukan untuk monorel."], [57.74, 58.5, "Untuk orang."], [58.96, 61.55, "17 Disember 2026, dia dibuka."], [62.1, 63.2, "Boleh jalan kaki."], [63.38, 64.5, "Boleh naik basikal."], [64.79, 65.5, "Percuma."],
  [66.15, 68.25, "Dulu, jambatan ni tunggu monorel."], [68.47, 70.15, "22 tahun, tak sampai."], [70.75, 72.6, "Sekarang, dia tunggu kau."],
].map(([a, b, t]) => [w(a), w(b), t]);
export const track = (k) => (t) => { if (t <= k[0][0]) return k[0][1]; for (let i = 0; i < k.length - 1; i++) if (t < k[i + 1][0]) return k[i][1] + (k[i + 1][1] - k[i][1]) * (t - k[i][0]) / (k[i + 1][0] - k[i][0]); return k[k.length - 1][1]; };
export const REW = [w(9.42), w(10.95) - 0.05]; // time runs backwards between these
export const TL = [w(35.2), w(41.4)]; // the years pass while the camera stands still
export const year = track([[TL[0], 2004], [TL[1], 2024]]);
