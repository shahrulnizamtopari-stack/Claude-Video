// Voice time -> film time. The voice is never stretched; a few pauses are added at sentence breaks.
export const FPS = 30, LEAD = 0.35;
export const PAUSES = [[8.4, 1.75], [16.7, 0.15], [19.7, 0.25], [25.95, 0.35], [28.85, 0.35], [32.4, 1.55], [34.85, 0.2], [39.0, 0.35], [52.6, 0.15], [58.95, 0.3], [64.8, 0.45], [71.9, 0.25], [75.5, 0.2]]; // [voice second, added silence]
export const w = (o) => LEAD + o + PAUSES.reduce((s, [t, d]) => s + (o > t ? d : 0), 0);
export const DUR = Math.round((w(80.84) + 3.2) * 10) / 10;
export const SUBS = [ // subtitles in standard Malay: [voice start, voice end, text]
  [0.05, 2.3, "Stadium ni baru setahun dibuka."], [2.4, 4.4, "Satu pagi, bumbung dia runtuh."], [4.72, 6.8, "Macam mana stadium hampir RM300 juta"], [6.98, 8.15, "boleh jadi macam ni?"],
  [8.6, 9.5, "Kita undur balik."], [9.8, 10.9, "2008."], [11.2, 12.9, "Terengganu jadi tuan rumah Sukma."], [13.15, 14.95, "Stadium besar siap di Gong Badak,"], [15.1, 16.65, "muat 50,000 orang."],
  [16.9, 19.6, "10 Mei, Agong sendiri rasmikan."], [19.95, 21.0, "Bumbung dia ada dua."], [21.25, 22.9, "Satu rendah, satu tinggi."], [23.25, 25.8, "Yang tinggi tu, bawah dia tempat duduk diraja."],
  [26.2, 28.8, "Lepas tu, 2 Jun 2009."], [29.05, 32.3, "Waktu pagi, bumbung tinggi tu melipat, terus jatuh."], [32.5, 34.7, "Lebih kurang 60 peratus bumbung runtuh."], [35.05, 36.6, "Sebuah Kancil kena hempap."], [36.85, 38.85, "Syukur, tak ada siapa cedera."],
  [39.3, 40.1, "Kenapa runtuh?"], [40.5, 43.5, "Sepuluh orang siasat, dan jawapan dia bukan satu."], [43.85, 45.4, "Reka bentuk tak memadai."], [45.75, 48.35, "Bahan dan mutu kerja tak ikut spesifikasi."], [48.7, 50.4, "Kawalan kualiti di tapak tak dibuat."], [50.65, 52.4, "Kerja pula tergesa-gesa."],
  [52.8, 53.5, "Salah siapa?"], [53.9, 57.55, "Menteri Besar masa tu kata, tak ada satu pihak yang salah sepenuhnya."], [57.7, 58.8, "Semua menyumbang."],
  [59.2, 59.9, "Ingat dah habis?"], [60.2, 61.45, "2013."], [61.75, 64.7, "Masa rangka lama nak dibuka, runtuh sekali lagi."], [64.95, 66.95, "Kali ni, lima pekerja cedera."],
  [67.4, 70.3, "2018, bumbung baru pula kena tangguh,"], [70.45, 71.8, "sebab negeri tak cukup duit."], [72.25, 73.6, "Tapi stadium tu masih hidup."], [73.75, 75.35, "Sampai sekarang, Terengganu main di situ."],
  [75.8, 78.4, "Bangunan besar jarang runtuh sebab satu silap."], [78.7, 80.84, "Dia runtuh bila banyak silap bertemu."],
].map(([a, b, t]) => [w(a), w(b), t]);
export const track = (k) => (t) => { if (t <= k[0][0]) return k[0][1]; for (let i = 0; i < k.length - 1; i++) if (t < k[i + 1][0]) return k[i][1] + (k[i + 1][1] - k[i][1]) * (t - k[i][0]) / (k[i + 1][0] - k[i][0]); return k[k.length - 1][1]; };
export const REW = [w(8.4) + 1.2, w(9.75)]; // time runs backwards between these
export const FALL1 = w(2.75), FALL2 = w(29.4), FALL3 = w(62.3); // the moments the roof lets go: opening, 2 June 2009, 20 February 2013
export const year = track([[0, 2009.4], [REW[0], 2009.4], [REW[1], 2008.1], [w(26.0), 2008.6], [w(26.9), 2009.3], [w(58.95), 2009.9], [w(60.1), 2013.1], [w(67.0), 2013.3], [w(67.4), 2018.2], [w(72.0), 2018.8], [w(72.9), 2026.4]]);
