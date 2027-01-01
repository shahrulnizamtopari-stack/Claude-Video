// Shot starts (s, voiceover time), headlines, captions. One source of truth for film.js and make_audio.py.
window.STORY = {
  DUR: 71.2,
  S: [0, 3.36, 5.96, 8.04, 10.32, 12.7, 14.8, 18.78, 22.96, 25.16, 29.4, 33.04, 36.22, 40.24, 45.06, 49.98, 53.98, 56.52, 59.92, 63.72, 66.92],
  WIPES: [3.36, 10.32, 12.7, 18.78, 25.16, 29.4, 36.22, 45.06, 49.98, 59.92, 63.72],
  K: { tiga: 6.04, negatif: 9.72, siapa: 11.08, telefon: 11.82, tujuh: 13.82, enam: 14.86, buang: 15.8, lima: 16.74, ponteng: 21.32, ugut: 22.12, ceroboh: 23.2, ubah: 24.36, nafi: 26.82, rayuan: 28.66, malam9: 33.76, polis: 34.74, liga: 36.26, anjur: 39.16, tiada: 41.24, susulan: 42.52, ketua: 45.4, hubungi: 47.18, bantuan: 48.4, betul: 50.96, lapor: 52.34, belum: 55.54, dendam: 57.9, terbukti: 58.76, ujian: 59.94, soalan: 61.26, asas: 62.62, a: 64.62, b: 66.92, end: 69.02 },
  SHOTS: [
    { tag: "UTeM / 31 DISEMBER 2026", h: ["SIANG BERHIMPUN", "MALAM POLIS DATANG"], cr: "", vid: ["kampus", 112] },
    { tag: "MALAM YANG SAMA", h: ["POLIS MASUK", "ASRAMA"], cr: "", vid: ["malam", 92] },
    { tag: "UJIAN AIR KENCING", h: ["3 PELAJAR", "DIUJI"], src: "Ketua Polis Melaka, Bernama, 1 Jan 2027", vid: ["pintu", 145], dim: 1 },
    { tag: "UJIAN AIR KENCING", h: ["KETIGA-TIGA", "NEGATIF"], src: "Ketua Polis Melaka, Bernama, 1 Jan 2027", vid: ["pintu", 145, 62], dim: 1 },
    { tag: "PERSOALANNYA", h: ["SIAPA HUBUNGI", "POLIS?"], cr: "", vid: ["malam2", 90], dim: 1 },
    { tag: "UNDUR SIKIT", h: ["BERMULA", "17 DISEMBER"], src: "Pengerusi Lembaga Pengarah UTeM, Dis 2026", vid: ["kampus2", 1], dim: 1 },
    { tag: "TINDAKAN TATATERTIB", h: ["6 STAF", "DIBUANG KERJA"], src: "Pengerusi Lembaga Pengarah UTeM, Dis 2026", vid: ["dewan", 130], dim: 2 },
    { tag: "VERSI UNIVERSITI", h: ["APA", "KESALAHANNYA?"], src: "Pengerusi Lembaga Pengarah UTeM, Dis 2026", vid: ["dewan", 1, 60], dim: 1 },
    { tag: "VERSI UNIVERSITI", h: ["CEROBOH SISTEM", "UBAH MARKAH"], src: "Pengerusi Lembaga Pengarah UTeM, Dis 2026", vid: ["dewan", 1, 100], dim: 1 },
    { tag: "5 STAF AKADEMIK", h: ["MEREKA NAFI", "FAIL RAYUAN"], src: "Sinar Harian, Malaysia Tribune, Dis 2026", vid: ["dewan", 130, 20], dim: 1 },
    { tag: "31 DISEMBER / SIANG", h: ["MENUNTUT", "KETELUSAN"], cr: "", vid: ["kampus2", 118] },
    { tag: "31 DISEMBER / MALAM", h: ["JAM 9 MALAM", "POLIS NARKOTIK"], src: "Bernama, 1 Jan 2027", vid: ["koridor", 112] },
    { tag: "VERSI 1 / PELAJAR", h: ["KATA LIGA", "MAHASISWA"], src: "Malaysiakini, 1 Jan 2027", vid: ["kampus2", 118, 1], dim: 1 },
    { tag: "VERSI 2 / UTeM", h: ["KATA UTeM", "TIADA KAITAN"], src: "Bernama, 1 Jan 2027", vid: ["kampus", 112, 1], dim: 1 },
    { tag: "VERSI 3 / KETUA POLIS MELAKA", h: ["YANG HUBUNGI:", "POLIS BANTUAN"], src: "Newswav, 1 Jan 2027", vid: ["malam2", 90, 1], dim: 1 },
    { tag: "HATI-HATI", h: ["DUA-DUA BOLEH", "JADI BETUL"], note: "Aliran ini kemungkinan, belum disahkan", vid: ["malam", 92, 1], dim: 1 },
    { tag: "SETAKAT 1 JANUARI 2027", h: ["BELUM", "DIJELASKAN"], note: "Aliran ini kemungkinan, belum disahkan", vid: ["malam", 92, 92], dim: 1 },
    { tag: "DAKWAAN", h: ["BALAS DENDAM?", "BELUM TERBUKTI"], note: "UTeM menafikan. Sumber: Bernama, 1 Jan 2027", vid: ["koridor", 1, 1], dim: 1 },
    { tag: "SOALAN BELUM SELESAI", h: ["APA ASAS", "MAKLUMAT ITU?"], cr: "", vid: ["pintu", 145, 1] },
    { tag: "PILIHAN ANDA / A", h: ["PENJELASAN", "DAH CUKUP?"], cr: "", vid: ["malam2", 1, 40], dim: 1 },
    { tag: "PILIHAN ANDA / B", h: ["SIASATAN", "BEBAS?"], cr: "", vid: ["malam2", 1, 40], dim: 1 },
  ],
  CONT: [3, 16, 20], // shots that carry on the picture before them: no cut effect
  // caption lines = [first word, last word] in assets/transcript.json
  CAPS: [[0,1],[2,5],[6,6],[7,9],[10,13],[14,16],[17,18],[19,22],[23,27],[28,29],[30,31],[32,35],[36,39],[40,41],[42,43],[44,46],[47,48],[49,51],[52,56],[57,58],[59,61],[62,63],[64,67],[68,71],[72,74],[75,78],[79,81],[82,83],[84,87],[88,90],[91,94],[95,99],[100,102],[103,106],[107,111],[112,114],[115,118],[119,121],[122,124],[125,128],[129,131],[132,133],[134,136],[137,138],[139,142],[143,144],[145,145],[146,149],[150,150],[151,153],[154,154]],
  HOT: [6,11,13,14,18,22,24,27,30,31,32,34,35,36,39,44,45,47,48,50,51,57,60,61,66,67,70,71,73,77,76,82,83,86,87,90,94,101,104,105,111,112,117,123,124,129,130,132,133,136,138,140,141,145,149,150,152,153,154],
};
