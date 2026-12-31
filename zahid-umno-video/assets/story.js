// Shot starts (s, voiceover time), headlines, captions. One source of truth for index.html, film.js, room.js and make_audio.py.
window.STORY = {
  DUR: 44.2,
  S: [0, 3.72, 5.02, 6.98, 8.8, 11.42, 13.1, 15.95, 17.5, 20.2, 21.9, 25.74, 28.0, 29.9, 32.3, 34.58, 37.46, 41.6],
  WIPES: [3.72, 8.8, 15.95, 21.9, 29.9, 41.6],
  K: { hilang: 1.72, umno: 3.02, hari9: 4.2, sebulat: 5.88, tarik: 7.02, anwar: 8.46, malam: 9.34, beza: 10.78, awani: 12.32, gagal: 14.24, sepakat: 15.58, kabinet: 16.94, serah: 18.9, wakil: 19.64, jan9: 20.52, ubah: 23.56, tempoh: 24.3, hilangj: 26.2, tpm: 27.14, lemah: 28.04, jelas: 30.36, fasal: 32.66, demo: 36.82, petanda: 38.0, makin: 38.68, hilangc: 39.1, cengkam: 39.68, sendiri: 41.26, end: 42.0 },
  // room = 3D set in room.js; otherwise bg = [file, position, zoom from, zoom to, drift x, 0 bright | 1 dim | 2 lift]
  SHOTS: [
    { bg: ["parlimen.jpg", "50% 50%", 1.1, 1.22, 0, 1], tag: "ULASAN POLITIK / UMNO", h: ["ZAHID HILANG", "KAWALAN?"], cr: "Taufik · CC0 · 2026  |  CEphoto, Uwe Aranas · CC BY-SA 3.0" },
    { bg: ["istana.jpg", "skyline", 1.05, 1.14, 0, 2], tag: "21 DISEMBER 2026", h: ["SEMBILAN", "HARI LALU"], cr: "Kuala Lumpur · Azreey · CC BY-SA 4.0" },
    { room: "sebulat", tag: "MKT UMNO / 21 DISEMBER", h: ["SEBULAT", "SUARA"], cr: "!" },
    { bg: ["pputra3.jpg", "50% 60%", 1.12, 1.24, 0, 1], tag: "KETETAPAN MKT / 21 DISEMBER", h: ["TARIK SOKONGAN", "DARI ANWAR"], cr: "Cabinet PR Office Jepun · CC BY 4.0  |  Ishan @seefromthesky · Unsplash" },
    { room: "malam", tag: "30 DISEMBER / MALAM TADI", h: ["SITUASINYA", "BERBEZA"], cr: "!" },
    { room: "skrin", tag: "SUMBER LAPORAN", h: ["LAPORAN", "ASTRO AWANI"], cr: "!" },
    { room: "retak", tag: "LAPORAN ASTRO AWANI", h: ["GAGAL CAPAI", "KATA SEPAKAT"], cr: "!" },
    { bg: ["pputra3.jpg", "50% 50%", 1.25, 1.12, 0, 1], tag: "ISU YANG DIBINCANG", h: ["ROMBAKAN", "KABINET"], cr: "Perdana Putra · Ishan @seefromthesky · Unsplash" },
    { room: "suara", tag: "KEPUTUSAN MUKTAMAD", h: ["PERWAKILAN", "YANG TENTUKAN"], cr: "!" },
    { bg: ["istana.jpg", "skyline", 1.24, 1.14, 0, 2], tag: "PERHIMPUNAN AGUNG KHAS", h: ["9 JANUARI", "2027"], cr: "Kuala Lumpur · Azreey · CC BY-SA 4.0" },
    { bg: ["parlimen.jpg", "50% 40%", 1.2, 1.1, 0, 1], tag: "PERSOALANNYA", h: ["APA BERUBAH", "DALAM 9 HARI?"], cr: "Parlimen Malaysia · CEphoto, Uwe Aranas · CC BY-SA 3.0" },
    { bg: ["pputra3.jpg", "50% 50%", 1.1, 1.2, 0, 1], tag: "AHMAD ZAHID HAMIDI", h: ["HILANG", "JAWATAN TPM"], cr: "Taufik · CC0 · 2026  |  Ishan @seefromthesky · Unsplash" },
    { room: "pengaruh", tag: "KESAN DALAM PARTI", h: ["PENGARUH", "MAKIN LEMAH?"], cr: "!" },
    { bg: ["parlimen.jpg", "50% 30%", 1.1, 1.2, 0, 1], hard: 1, tag: "KENYATAAN MEDIA / 30 DISEMBER", h: ["PENJELASAN", "UMNO"], cr: "Kenyataan media UMNO, 30 Dis 2026" },
    { bg: ["parlimen.jpg", "50% 30%", 1.2, 1.3, 0, 1], hard: 1, tag: "KENYATAAN MEDIA / PERKARA 5", h: ["IKUT FASAL 8", "PERLEMBAGAAN"], cr: "Kenyataan media UMNO, 30 Dis 2026" },
    { room: "undi", tag: "PILIHAN / A", h: ["HORMATI", "DEMOKRASI?"], cr: "!" },
    { room: "tali", tag: "PILIHAN / B", h: ["HILANG", "CENGKAMAN?"], cr: "!" },
    { bg: ["istana.jpg", "skyline", 1.1, 1.2, 0, 2], tag: "UNDI DALAM KOMEN", h: ["PADA KAU,", "A ATAU B?"], cr: "Kuala Lumpur · Azreey · CC BY-SA 4.0" },
  ],
  // caption lines = [first word, last word] in assets/words.js
  CAPS: [[0,2],[3,6],[7,9],[10,12],[13,16],[17,18],[19,21],[22,24],[25,26],[27,30],[31,34],[35,36],[37,39],[40,42],[43,45],[46,49],[50,50],[51,54],[55,59],[60,63],[64,66],[67,69],[70,72],[73,75],[76,79],[80,82],[83,85],[86,89],[90,91],[92,94]],
  HOT: [1,2,5,6,10,11,15,16,17,18,21,26,29,30,33,35,36,38,39,41,45,47,48,54,57,58,61,63,65,66,76,77,84,85,88,90,91,93],
};
