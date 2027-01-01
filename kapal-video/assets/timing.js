// Raw voice time -> film time. The voice is never stretched: a few pauses got more air. Hard limit from the user: the whole film stays under 90 s.
export const FPS = 30, LEAD = 0.3;
export const PAUSES = [];
export const GAPS = [[8.95, 0.25], [11.5, 0.95], [13.4, 0.55], [41.6, 0.5], [74.5, 0.25]];
export const w = (o) => LEAD + o + GAPS.reduce((s, [t, d]) => s + (o > t ? d : 0), 0);
export const END = 79.84, DUR = Math.round((w(END) + 3.9) * 10) / 10;
export const SUBS = [ // subtitles in standard Malay: [raw voice start, end, text]
  [0.0, 3.05, "Kapal perang ni karam di luar pantai Kuantan."], [3.12, 5.35, "Panjangnya lebih dua ratus meter."], [5.47, 7.7, "Tapi sekarang, ia hampir hilang."], [7.74, 8.6, "Dari dasar laut."], [9.33, 11.1, "Jadi, mana pergi kapal perang ni?"], [11.87, 13.15, "Jom undur masa."],
  [13.69, 15.7, "Disember 1941."], [16.12, 18.05, "Jepun mendarat di Kota Bharu."], [18.24, 20.5, "British hantar dua kapal perang besar."], [20.84, 22.9, "Prince of Wales, dan Repulse."], [23.08, 26.0, "Tapi, tak ada pesawat yang lindung dari atas."],
  [26.68, 30.4, "10 Disember, lebih lapan puluh pesawat Jepun datang."], [30.64, 32.2, "Mula-mula bom."], [32.3, 33.2, "Lepas tu, torpedo."], [34.03, 35.4, "Repulse karam dulu."], [35.56, 38.7, "Kurang sejam lepas tu, Prince of Wales pula terbalik."], [38.95, 41.2, "Lapan ratus empat puluh orang tak pernah balik."],
  [42.11, 44.2, "Bangkai kapal tu jadi kubur perang."], [44.48, 48.0, "Puluhan tahun, penyelam datang tukar bendera, tanda hormat."], [48.28, 50.1, "Sampailah sekitar 2013."], [50.88, 52.45, "Kipas kapal dah tak ada."], [52.56, 54.0, "Lepas tu, badan kapal pula."],
  [54.67, 56.0, "Kajian British kata,"], [56.12, 57.75, "bangkai ni diletupkan,"], [57.84, 59.9, "lepas tu besinya dicengkam dari atas."], [60.94, 64.4, "Tahun 2023, Malaysia tahan sebuah kapal korek."], [64.64, 67.5, "Atasnya, ada besi buruk dan peluru lama."], [67.76, 69.6, "Disyaki, dari dua kapal ni."],
  [70.52, 71.95, "Sekarang, kata penyelam,"], [72.04, 74.0, "Prince of Wales dah hampir tak ada apa."], [75.09, 77.2, "Perang tenggelamkan kapal ni sekali."], [77.36, 79.9, "Manusia hilangkan dia, sekali lagi."],
].map(([a, b, t]) => [w(a), w(b), t]);
export const REW = [w(11.87) + 0.1, w(13.69) + 0.25]; // time runs backwards between these
// every shot: name, place (the map is its own page), start in raw voice seconds
export const CUT = [["hook", "sea", 0], ["tajuk", "sea", 9.0], ["undur", "sea", 11.55], ["kb", "map", 15.95], ["layar", "sea", 19.55], ["repulse", "sea", 21.95], ["langit", "sea", 23.05], ["pesawat", "sea", 26.45], ["bom", "sea", 30.5], ["torpedo", "sea", 32.25], ["kena", "sea", 33.25], ["karam1", "sea", 33.98], ["karam2", "sea", 35.5], ["sunyi", "sea", 38.85], ["kubur", "sea", 42.0], ["bendera", "sea", 44.4], ["2013", "sea", 48.2], ["badan", "sea", 52.5], ["letup", "sea", 54.55], ["cengkam", "sea", 57.78], ["korek", "sea", 60.8], ["geladak", "sea", 64.58], ["disyaki", "sea", 67.7], ["kini", "sea", 70.3], ["akhir", "sea", 74.95]].map(([n, s, a]) => [n, s, a ? Math.round(w(a) * FPS) / FPS : 0]);
export const siteAt = (t) => { let s = CUT[0][1]; for (const c of CUT) if (t >= c[2] - 1e-6) s = c[1]; return s; };
