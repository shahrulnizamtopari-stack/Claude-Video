// Voice time -> film time. The voice is never stretched; a few pauses are added at sentence breaks.
export const FPS = 30, DUR = 85, LEAD = 0.3;
export const PAUSES = [[5.2, 1.2], [22.6, 0.3], [31.6, 0.5], [49.45, 0.9], [61.9, 0.7]]; // [voice second, added silence]
export const w = (o) => LEAD + o + PAUSES.reduce((s, [t, d]) => s + (o > t ? d : 0), 0);
// subtitles in standard Malay: [voice start, voice end, text]
export const SUBS = [
  [0, 2.25, "Jambatan ni boleh terbelah dua."],
  [5.65, 8.3, "Nak tahu, kita undur balik 12 tahun."], [8.7, 9.75, "2014."], [10.0, 11.55, "Sini belum ada jambatan lagi."],
  [11.85, 13.5, "Nak ke Seberang Takir, naik bot."], [13.8, 16.1, "Kalau tak, pusing jauh ikut jambatan lama."],
  [16.75, 18.7, "Bulan lapan, kerja bermula."], [19.1, 22.4, "Kosnya RM248 juta."], [22.95, 24.65, "Mula-mula, buat tapak dulu."], [24.95, 27.15, "Dua pulau konkrit, di tengah air."],
  [27.6, 28.8, "Lepas tu, menara naik."], [29.15, 30.0, "Bukan satu."], [30.1, 30.85, "Bukan dua."], [31.15, 31.9, "Empat!"],
  [31.95, 33.8, "Satu menara, 15 tingkat."], [34.2, 36.35, "Tingginya hampir 90 meter."], [36.8, 38.95, "Di atas tu, ada jambatan kaca,"], [39.05, 40.6, "sambung menara ke menara."],
  [41.1, 42.95, "Lepas tu, bahagian paling hebat."], [43.3, 45.6, "Dua daun jalan yang boleh terangkat."], [46.1, 49.2, "Bila tutup, dia sambung bukaan 50 meter."],
  [49.85, 52.95, "Ikut janji, siap bulan tiga, 2017."], [53.2, 54.75, "Tapi, tak siap juga."], [55.0, 55.95, "Setahun lepas."], [56.15, 57.2, "Dua tahun lepas."],
  [57.55, 60.0, "1 Ogos 2019."], [60.2, 61.7, "Akhirnya, buka!"], [62.2, 64.8, "Panjangnya 638 meter."], [65.25, 67.85, "Bila kapal besar nak lalu, kereta berhenti,"], [68.0, 69.1, "jalan terangkat."],
  [69.6, 71.4, "Dulu, sini ada bot saja."], [71.65, 74.0, "Sekarang, orang datang dari jauh nak tengok."], [74.3, 76.35, "Inilah jambatan angkat, Ganu kita."],
].map(([a, b, t]) => [w(a), w(b), t]);
