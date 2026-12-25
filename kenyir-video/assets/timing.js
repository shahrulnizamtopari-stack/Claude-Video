// Voice time -> film time. The voice is never stretched; a few pauses are added at sentence breaks.
export const FPS = 30, DUR = 79.5, LEAD = 0.3;
export const PAUSES = [[5.6, 1.5], [32.35, 1.0], [41.95, 0.4], [44.5, 0.5], [51.4, 1.0], [59.2, 0.6], [61.7, 0.5]]; // [voice second, added silence]
export const w = (o) => LEAD + o + PAUSES.reduce((s, [t, d]) => s + (o > t ? d : 0), 0);
// subtitles in standard Malay: [voice start, voice end, text]
export const SUBS = [
  [0.1, 1.3, "Bawah tasik ni,"], [1.42, 2.6, "dulu hutan."],
  [6.05, 6.85, "Nak tahu,"], [7.0, 9.75, "kita undur balik 48 tahun."], [9.95, 12.0, "1978."], [12.12, 13.9, "Sini belum ada tasik,"], [14.0, 16.0, "cuma sungai dan hutan tebal."],
  [16.5, 18.6, "Orang nak buat elektrik guna air,"], [18.7, 20.4, "jadi sungai ni kena ditahan."], [20.75, 22.65, "Mula-mula, buat terowong dulu,"], [22.75, 24.1, "bagi sungai lalu tepi."],
  [24.4, 26.1, "Lepas tu, timbun batu."], [26.25, 27.6, "Lori demi lori."], [27.85, 29.7, "15 juta meter padu."], [29.95, 32.3, "Tingginya 150 meter."],
  [32.7, 34.7, "Tapi hujung tahun 1983,"], [34.76, 36.3, "hujan monsun turun."], [36.5, 37.95, "Empangan belum siap,"], [38.03, 38.9, "air dah naik."],
  [39.38, 41.9, "Ada sekawan gajah terkepung atas pulau."], [42.2, 44.4, "Pulau tu makin lama makin kecil."], [44.8, 46.55, "Askar datang, buat rakit,"], [46.62, 48.25, "angkut gajah seekor demi seekor."],
  [48.5, 49.3, "Dua bulan."], [49.52, 50.5, "13 ekor."], [50.66, 51.38, "Selamat!"], [51.8, 54.0, "Tahun 1985, empangan siap."], [54.3, 55.4, "Lembah jadi tasik,"], [55.46, 57.2, "puncak bukit jadi pulau."], [57.42, 59.15, "340 pulau!"],
  [59.52, 61.6, "Luasnya separuh Singapura."], [62.12, 64.6, "Dulu, orang masuk sini naik sampan kecil."], [64.8, 66.5, "Sekarang, orang datang bercuti."], [66.75, 67.5, "Inilah"], [67.55, 68.7, "Tasik Kenyir,"], [68.78, 69.9, "Ganu kita."],
].map(([a, b, t]) => [w(a), w(b), t]);
const tk = (k) => (t) => { if (t <= k[0][0]) return k[0][1]; for (let i = 0; i < k.length - 1; i++) if (t < k[i + 1][0]) return k[i][1] + (k[i + 1][1] - k[i][1]) * (t - k[i][0]) / (k[i + 1][0] - k[i][0]); return k[k.length - 1][1]; };
export const track = tk, REW = [7.35, 11.3];
export const year = tk([[0, 2026.9], [REW[0], 2026.9], [REW[1], 1978.1], [17.6, 1978.4], [22.4, 1979.1], [26, 1980], [33.8, 1983.3], [35.4, 1983.85], [42, 1983.98], [44.5, 1984.02], [55.8, 1984.6], [56.5, 1985.1], [66.7, 1985.95], [66.9, 2026.9]]);
