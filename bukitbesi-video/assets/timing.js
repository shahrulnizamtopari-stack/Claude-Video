// Voice time -> film time. The voice is never stretched; a few pauses are added at sentence breaks.
export const FPS = 30, LEAD = 0.35;
export const PAUSES = [[6.7, 1.35], [9.85, 0.2], [14.85, 1.0], [18.7, 0.25], [24.95, 0.75], [28.1, 0.4], [33.3, 0.6], [39.2, 1.2], [43.5, 0.3], [47.75, 0.9], [50.35, 0.8], [52.3, 0.9], [56.25, 0.35]]; // [voice second, added silence]
export const w = (o) => LEAD + o + PAUSES.reduce((s, [t, d]) => s + (o > t ? d : 0), 0);
export const DUR = Math.round((w(59.96) + 3.3) * 10) / 10;
export const SUBS = [ // subtitles in standard Malay: [voice start, voice end, text]
  [0.1, 2.2, "Terengganu dulu ada kereta api."], [2.45, 4.05, "Naik pun tak payah bayar!"],
  [6.9, 9.7, "Nak tahu, kita undur balik hampir 100 tahun."], [10.05, 11.42, "1927."], [11.96, 14.65, "Orang Jepun mula melombong besi dalam hutan Dungun."],
  [15.1, 16.8, "Mula-mula, besi tu dihantar ikut sungai."], [16.95, 18.5, "Tapi sungai cetek, lambat."], [18.92, 20.27, "Jadi, mereka buat landasan."], [20.58, 22.6, "Tebuk bukit, redah hutan,"], [22.7, 24.72, "33 kilometer sampai ke laut."],
  [25.2, 26.52, "Tahun 1939, siap."], [26.8, 27.85, "13 stesen."], [28.3, 30.5, "Kereta api ni angkut besi, angkut orang sekali."], [30.93, 33.12, "Orang kampung nak pergi Dungun, naik percuma."],
  [33.48, 34.8, "Bukit Besi jadi bandar."], [35.05, 36.0, "Ada elektrik,"], [36.17, 37.27, "ada hospital,"], [37.45, 38.92, "lapangan terbang pun ada!"],
  [39.43, 41.08, "Tapi besi makin kurang."], [41.25, 43.27, "Australia pula buka lombong baru."], [43.7, 45.57, "Tahun 1971, lombong tutup."], [46.02, 47.62, "3,000 orang hilang kerja."],
  [47.9, 48.93, "Landasan dicabut."], [49.1, 50.13, "Hutan telan balik."], [50.6, 52.1, "Terowong dia ada lagi dalam hutan."], [52.53, 56.06, "Lepas 55 tahun, kereta api kembali ke Dungun."],
  [56.46, 58.08, "Tapi jangan lupa yang lama."], [58.36, 59.1, "Bukit Besi,"], [59.33, 59.96, "Ganu kita."],
].map(([a, b, t]) => [w(a), w(b), t]);
export const track = (k) => (t) => { if (t <= k[0][0]) return k[0][1]; for (let i = 0; i < k.length - 1; i++) if (t < k[i + 1][0]) return k[i][1] + (k[i + 1][1] - k[i][1]) * (t - k[i][0]) / (k[i + 1][0] - k[i][0]); return k[k.length - 1][1]; };
export const REW = [w(6.7) + 1.2, w(9.7) + 0.05]; // time runs backwards between these
export const year = track([[0, 1955.5], [REW[0], 1955.5], [REW[1], 1927.2], [w(18.6), 1928.6], [w(20.3), 1930.2], [w(20.6), 1935.2], [w(21.5), 1936.6], [w(24.7), 1938.7], [w(25.2), 1939.3], [w(28.2), 1939.9], [w(28.5), 1950.2], [w(33.3), 1952.5], [w(33.5), 1955.2], [w(38.9), 1962.5], [w(39.5), 1967.2], [w(43.3), 1970.8], [w(43.7), 1971.2], [w(47.7), 1971.9], [w(48.0), 1972.2], [w(50.4) + 0.4, 2025.9], [w(50.7), 2026.5]]);
