// Raw voice time -> film time. The voice is never stretched: long silences were shortened (tools/trim_voice.py) and one breath added after the question.
export const FPS = 30, LEAD = 0.3;
export const PAUSES = []; // already inside assets/voiceover.wav
export const GAPS = [[2.65, -0.2], [9.31, -0.33], [10.34, -0.33], [12.54, 1.17], [20.94, -0.25], [23.11, -0.29], [27.69, -0.27], [30.34, -0.32], [36.64, -0.24], [39.03, -0.32], [41.3, -0.4], [43.78, -0.37], [45.78, -0.5], [50.09, -0.25], [54.26, -0.25], [56.02, -0.23], [59.82, -0.36], [65.16, -0.19], [69.09, -0.57], [72.14, -0.3], [74.53, -0.35], [78.73, -0.45], [83.03, -0.32]]; // [raw voice second, change in seconds]
export const w = (o) => LEAD + o + GAPS.reduce((s, [t, d]) => s + (o > t ? d : 0), 0);
export const DUR = Math.round((w(90.03) + 3.1) * 10) / 10;
export const SUBS = [ // subtitles in standard Malay: [raw voice start, end, text]
  [0.02, 2.4, "Kereta api ni tak ada enjin."], [2.93, 5.28, "Tapi dia panjat bukit setinggi"], [5.3, 6.95, "691 meter,"], [7.2, 9.0, "secepat lima minit je."], [9.68, 12.15, "Jadi, macam mana kereta api ni panjat bukit?"],
  [12.98, 15.45, "Dulu, nak naik Bukit Bendera,"], [15.62, 16.55, "orang jalan kaki,"], [16.88, 17.75, "naik kuda,"], [17.9, 19.6, "atau kalau kaya, duduk atas kerusi,"], [19.62, 20.8, "orang lain yang pikul."], [21.22, 22.95, "Kadang-kadang sampai enam jam."],
  [23.46, 25.4, "Awal 1900-an,"], [25.56, 27.5, "ada orang cuba bina kereta api ke atas."], [27.98, 28.75, "Gagal."], [29.0, 30.2, "Masalah teknikal."], [30.7, 32.25, "Tahun 1920,"], [32.5, 34.1, "kerja bermula sekali lagi."], [34.24, 36.45, "Kali ni ikut idea dari Switzerland."],
  [36.92, 38.85, "Dua gerabak, satu kabel besi."], [39.36, 41.15, "Satu turun, satu naik."], [41.7, 43.6, "Berat yang turun, tolong tarik yang naik."], [44.14, 45.6, "Motor elektrik buat selebihnya."], [46.22, 47.98, "Kat tengah, landasan bercabang dua,"], [48.0, 49.9, "supaya dua gerabak boleh berselisih."],
  [50.4, 51.45, "Nampak mudah."], [51.64, 54.1, "Tapi laluan dia hutan dan lereng curam."], [54.55, 55.9, "Sebelas jejambat dibina."], [56.3, 57.6, "Satu terowong ditebuk,"], [57.78, 59.6, "antara yang paling curam di dunia."],
  [60.21, 62.75, "21 Oktober 1923,"], [62.98, 65.05, "kereta api ni akhirnya bawa orang naik."], [65.43, 66.9, "Setengah jam ke puncak,"], [67.07, 68.9, "dan kena tukar gerabak kat tengah jalan."], [69.58, 72.0, "Tahun 2010, sistem lama ditutup."], [72.46, 74.4, "Landasan baru, gerabak baru."],
  [74.88, 77.2, "Sekarang, satu gerabak muat seratus orang,"], [77.3, 78.5, "terus sampai puncak."], [79.17, 82.85, "Dalam seratus tahun, lebih 48 juta penumpang dah naik."], [83.42, 86.45, "Jadi lepas ni, bila kau naik Bukit Bendera,"], [86.74, 88.25, "tengok gerabak yang turun tu."], [88.5, 90.5, "Dia yang tengah tolong tarik kau naik."],
].map(([a, b, t]) => [w(a), w(b), t]);
export const track = (k) => (t) => { if (t <= k[0][0]) return k[0][1]; for (let i = 0; i < k.length - 1; i++) if (t < k[i + 1][0]) return k[i][1] + (k[i + 1][1] - k[i][1]) * (t - k[i][0]) / (k[i + 1][0] - k[i][0]); return k[k.length - 1][1]; };
export const REW = [w(12.07) + 0.95, w(13.0) - 0.05]; // time runs backwards between these
export const year = track([[0, 2026.5], [REW[0], 2026.5], [REW[1], 1890.4], [w(23.4), 1890.8], [w(23.9), 1903.2], [w(30.6), 1905.8], [w(31.0), 1920.2], [w(46.2), 1920.8], [w(50.4), 1921.2], [w(59.5), 1923.4], [w(60.3), 1923.8], [w(69.4), 1923.9], [w(69.8), 2010.1], [w(72.2), 2010.3], [w(73.4), 2011.3], [w(74.8), 2011.4], [w(75.2), 2026.4]]);
