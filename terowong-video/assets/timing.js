// Voice time -> film time. The voice is never stretched; a few pauses are added at sentence breaks.
export const FPS = 30, LEAD = 0.35;
export const PAUSES = [[4.1, 0.15], [15.2, 1.65], [21.2, 0.2], [26.3, 0.25], [34.6, 0.15], [45.7, 0.2], [50.1, 0.15], [54.9, 0.55], [64.4, 0.1], [70.9, 0.3], [75.0, 0.95], [78.1, 0.15], [82.2, 0.25], [86.7, 0.3], [91.9, 0.3]]; // [voice second, added silence]
export const w = (o) => LEAD + o + PAUSES.reduce((s, [t, d]) => s + (o > t ? d : 0), 0);
export const DUR = Math.round((w(98.0) + 2.9) * 10) / 10;
export const SUBS = [ // subtitles in standard Malay: [voice start, voice end, text]
  [0.05, 1.7, "Air paip di Lembah Klang ni,"], [1.87, 4.0, "ada yang datang dari sebalik gunung."], [4.4, 5.6, "Bukan ikut tepi."], [5.82, 6.85, "Bukan ikut atas."], [6.98, 10.2, "Dia tembus terus bawah Banjaran Titiwangsa,"], [10.4, 12.7, "44.6 kilometer."], [13.5, 14.95, "Macam mana gunung ni ditebuk?"],
  [15.45, 16.3, "Kita undur balik."], [16.55, 17.75, "2009."], [18.1, 19.3, "Orang makin ramai,"], [19.48, 21.0, "air dijangka tak cukup."], [21.45, 23.65, "Pahang ada Sungai Semantan."], [23.8, 26.1, "Masalahnya, tengah-tengah tu ada gunung."],
  [26.6, 29.25, "Jadi, tiga mesin gergasi dibawa masuk."], [29.6, 32.28, "Satu mesin, panjang 205 meter,"], [32.42, 34.5, "berat 420 tan."], [34.82, 36.6, "Tapi gunung melawan."], [36.75, 38.1, "Air menerjah masuk,"], [38.24, 39.85, "sampai 15 tan seminit."],
  [40.14, 42.0, "Makin dalam, makin panas."], [42.34, 43.85, "Batu 55 darjah."], [43.98, 45.55, "Air 56 darjah."], [45.98, 47.35, "Atas kepala pekerja,"], [47.46, 50.0, "1,246 meter gunung."], [50.28, 51.45, "Tekanan kuat sangat,"], [51.5, 54.7, "sampai batu dinding pecah, terpelanting sendiri."],
  [55.23, 56.7, "April 2013,"], [56.86, 59.15, "dua mesin rosak hampir serentak,"], [59.3, 61.0, "jauh dalam perut gunung."], [61.3, 64.3, "Paling lama, dua bulan setengah baru boleh jalan balik."], [64.77, 66.35, "Tapi mereka tak mengalah."], [66.63, 68.5, "Satu mesin korek dari sebelah Pahang."], [68.68, 70.75, "Satu lagi, dari sebelah Selangor."],
  [71.22, 73.2, "19 Februari 2014,"], [73.32, 74.98, "dinding terakhir pecah."], [75.3, 78.0, "Dua mesin tu bertemu, dalam perut gunung."], [78.34, 80.72, "Terowong terpanjang di Asia Tenggara masa tu,"], [80.85, 82.1, "akhirnya tembus."], [82.5, 83.85, "Ogos 2015,"], [84.0, 86.6, "air Pahang sampai ke Selangor buat kali pertama."],
  [87.02, 91.75, "Hari ni, lebih 790 ribu akaun di Lembah Klang dapat manfaatnya."], [92.13, 94.85, "Jadi lepas ni, bila kau buka paip, ingat."], [95.08, 98.0, "Mungkin air tu baru lepas menyeberang bawah gunung."],
].map(([a, b, t]) => [w(a), w(b), t]);
export const track = (k) => (t) => { if (t <= k[0][0]) return k[0][1]; for (let i = 0; i < k.length - 1; i++) if (t < k[i + 1][0]) return k[i][1] + (k[i + 1][1] - k[i][1]) * (t - k[i][0]) / (k[i + 1][0] - k[i][0]); return k[k.length - 1][1]; };
export const REW = [w(15.1) + 0.85, w(16.5)]; // time runs backwards between these
export const POP = w(52.55), JAM = w(58.0), BREAK = w(74.25), OPEN = w(93.75); // rock bursts, bearing seizes, last wall falls, tap opens
export const year = track([[0, 2026.5], [REW[0], 2026.5], [REW[1], 2009.3], [w(26.4), 2009.6], [w(26.7), 2010.8], [w(55.0), 2013.3], [w(71.0), 2013.9], [w(71.3), 2014.2], [w(82.3), 2014.3], [w(82.55), 2015.6], [w(86.8), 2015.7], [w(87.3), 2026.4]]);
