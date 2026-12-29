// Raw voice time -> film time. The voice is never stretched: a few pauses got more air (tools/trim_voice.py).
export const FPS = 30, LEAD = 0.3;
export const PAUSES = []; // already inside assets/voiceover.wav
export const GAPS = [[14.01, 0.98], [15.46, 0.16], [24.71, -0.1], [27.29, 0.15], [32.16, 0.83], [34.71, 0.2], [36.76, 0.07], [38.33, 0.18], [61.13, 0.13], [69.92, 0.07], [74.77, 0.09]];
export const w = (o) => LEAD + o + GAPS.reduce((s, [t, d]) => s + (o > t ? d : 0), 0);
export const END = 85.97, DUR = Math.round((w(END) + 4.0) * 10) / 10;
export const SUBS = [ // subtitles in standard Malay: [raw voice start, end, text]
  [0.0, 1.75, "Nama tempat ni Ampang Pecah."], [2.31, 4.8, "Ampang tu maksudnya empangan."], [4.98, 5.45, "Dan ya,"], [5.68, 8.7, "empangan dia memang betul-betul pecah."], [9.22, 11.7, "Dulu, kat sini ada satu pekan."], [12.04, 13.85, "Jadi, kenapa pekan ni hilang?"], [14.3, 15.1, "Jom undur masa."],
  [15.94, 18.1, "Tahun 1883."], [18.62, 19.85, "Ini Kuala Kubu,"], [20.06, 21.75, "pekan lombong bijih timah."], [22.0, 24.6, "Dekat hulu, ada empangan kayu dan tanah."], [24.97, 27.15, "Umurnya dah lebih seratus tahun."],
  [27.54, 28.8, "29 Oktober,"], [29.04, 30.7, "lepas hujan berhari-hari,"], [30.9, 32.15, "empangan tu pecah."], [32.37, 34.6, "Air naik sampai 10 kaki."], [34.94, 36.7, "38 rumah musnah."], [36.98, 38.2, "Ramai yang terkorban."],
  [38.67, 41.75, "Lagenda kata, sebab ada orang bunuh buaya putih."], [42.1, 44.28, "Tapi, empangan tu memang dah tua."], [44.44, 46.4, "Kayunya pun dikatakan dah reput."], [46.73, 47.78, "Orang tak mengalah."], [47.94, 49.15, "Pekan dibina balik."], [49.52, 50.58, "Dua tahun lepas tu,"], [50.73, 51.7, "banjir lagi."],
  [51.99, 53.05, "Kereta api sampai,"], [53.27, 54.3, "pekan makin maju."], [54.58, 56.0, "Tapi air tetap datang."], [56.23, 57.62, "1913."], [57.78, 59.08, "1917."], [59.27, 61.0, "Sampai pejabat daerah pun pindah."],
  [61.45, 65.0, "Disember 1926, banjir besar melanda Malaya."], [65.34, 66.6, "Pekan ni kena lagi."], [66.95, 68.95, "Kali ni, kerajaan buat keputusan:"], [69.2, 69.95, "Pindah."], [70.22, 72.42, "Pekan baru dibina di tanah yang lebih tinggi."], [72.6, 74.6, "Namanya, Kuala Kubu Bharu."],
  [75.1, 78.6, "Dari pekan lama, yang tinggal sebuah masjid dan sebuah tokong."], [78.9, 81.2, "Sekarang, orang dah tinggal balik di situ."], [81.47, 82.75, "Air pun dah lama surut."], [83.05, 86.3, "Tapi nama tempat tu masih ingat apa yang jadi."],
].map(([a, b, t]) => [w(a), w(b), t]);
export const track = (k) => (t) => { if (t <= k[0][0]) return k[0][1]; for (let i = 0; i < k.length - 1; i++) if (t < k[i + 1][0]) return k[i][1] + (k[i + 1][1] - k[i][1]) * (t - k[i][0]) / (k[i + 1][0] - k[i][0]); return k[k.length - 1][1]; };
export const REW = [w(14.32), w(15.96) - 0.05]; // time runs backwards between these
