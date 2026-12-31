// Shot starts (s, voiceover time), headlines, captions. One source of truth for index.html, film.js, room.js and make_audio.py.
window.STORY = {
  DUR: 44.2,
  S: [0, 4.26, 6.32, 8.2, 10.56, 12.7, 15.04, 16.66, 18.5, 20.02, 22.7, 24.96, 26.28, 28.62, 30.66, 33.72, 34.68, 37.32, 40.96],
  WIPES: [6.32, 10.56, 16.66, 20.02, 22.7, 26.28, 28.62, 33.72, 40.96],
  CONT: [30.66], // no cut accent: the camera keeps moving through this change of headline
  K: { flip: 1.14, anwar: 2.3, mulut: 3.66, ayat: 4.3, diam: 5.8, masjid: 7.02, akhir: 8.5, t31: 8.8, nama: 11.34, sah: 12.06, semua: 12.72, tugas: 14.5, biasa: 15.94, tanya: 17.78, zahid: 19.18, jawab: 20.06, pendek: 21.08, berat: 22.04, dia: 23.66, bukan: 23.98, menteri: 24.22, saya: 25.0, kata: 25.78, malam: 26.32, drama: 28.12, terus: 29.6, presiden: 30.8, luar: 33.0, pada: 33.76, wajar: 35.46, stabil: 36.2, sukar: 37.76, sokong: 38.78, a: 34.7, b: 37.34, end: 41.0 },
  // room = 3D set in room.js; otherwise bg = [file, position, zoom from, zoom to, drift x, 0 bright | 1 dim | 2 lift]
  SHOTS: [
    { bg: ["masjid2.jpg", "50% 100%", 1.04, 1.12, 0, 1], tag: "MALAM TAHUN BAHARU", h: ["ANWAR AKHIRNYA", "BUKA MULUT"], cr: "Kabinet Jepun · CC BY 4.0  |  Santaria Fi · CC BY 4.0" },
    { room: "mik", tag: "DEPAN WARTAWAN", h: ["AYAT YANG BUAT", "RAMAI TERDIAM"], cr: "!" },
    { bg: ["masjid.jpg", "50% 50%", 1.04, 1.2, 0, 0], tag: "PUTRAJAYA / GEMA SYUKUR 2027", h: ["DITEMUI DI", "MASJID PUTRA"], cr: "Azul Adnan, 2016 · CC BY-SA 4.0" },
    { room: "tamat", tag: "JAWAPAN UMNO KEPADA KABINET", h: ["TARIKH AKHIR", "31 DISEMBER"], cr: "!" },
    { bg: ["pputra3.jpg", "50% 40%", 1.12, 1.22, 0, 1], tag: "PERDANA MENTERI", h: ["ANWAR", "SAHKAN SENDIRI"], cr: "Kabinet Jepun · CC BY 4.0  |  @seefromthesky, Unsplash" },
    { bg: ["pputra3.jpg", "50% 40%", 1.1, 1.15, 0, 1], tag: "SETAKAT INI, SEMUA", h: ["MENTERI UMNO", "TERUS BERTUGAS"], cr: "USAF B. Guerrero  |  © EU 2026, A. R. Latif, CC BY 4.0  |  Jib reels, CC0  |  Kedutaan AS KL" },
    { room: "meja", tag: "MESYUARAT PERTAMA / 6 JANUARI", h: ["DALAM KABINET", "SEPERTI BIASA"], cr: "!" },
    { room: "mik", tag: "TAPI...", h: ["WARTAWAN TANYA", "SATU NAMA"], cr: "!" },
    { bg: ["pputra3.jpg", "50% 40%", 1.12, 1.2, 0, 1], tag: "PRESIDEN UMNO / BEKAS TIMBALAN PM", h: ["AHMAD ZAHID", "HAMIDI?"], cr: "Taufik (Tofeiku) · CC0  |  @seefromthesky, Unsplash" },
    { room: "berat", tag: "JAWAPAN ANWAR", h: ["PENDEK, TAPI", "CUKUP BERAT"], cr: "!" },
    { bg: ["masjid2.jpg", "50% 100%", 1.12, 1.04, 0, 1], tag: "KATA ANWAR", h: ["\u201CDIA BUKAN", "MENTERI DAH\u201D"], cr: "Kabinet Jepun · CC BY 4.0  |  Santaria Fi · CC BY 4.0  |  Petikan: FMT, RTM, 31 Dis" },
    { room: "kata", tag: "KATA ANWAR", h: ["\u201CSAYA KATA", "MENTERI\u201D"], cr: "!" },
    { room: "malam", tag: "TAHUN BAHARU 2027", h: ["MALAM YANG", "PENUH DRAMA"], cr: "!" },
    { room: "pintu", tag: "MENTERI UMNO", h: ["TERUS BERTUGAS", "DI DALAM"], cr: "!" },
    { room: "pintu", tag: "PRESIDEN PARTI", h: ["TAPI PRESIDEN", "DI LUAR"], cr: "!" },
    { bg: ["pputra3.jpg", "50% 40%", 1.1, 1.16, 0, 1], tag: "PADA KAU", h: ["LANGKAH NI", "WAJAR TAK?"], cr: "Kabinet Jepun · CC BY 4.0  |  Taufik (Tofeiku) · CC0  |  @seefromthesky, Unsplash" },
    { room: "imbang", tag: "PILIHAN / A", h: ["WAJAR, DEMI", "KESTABILAN?"], cr: "!" },
    { room: "imbang", tag: "PILIHAN / B", h: ["SUKAR DITERIMA", "PENYOKONG?"], cr: "!" },
    { bg: ["istana.jpg", "50% 40%", 1.1, 1.2, 0, 1], tag: "UNDI DALAM KOMEN", h: ["PADA KAU,", "A ATAU B?"], cr: "Azreey · CC BY-SA 4.0" },
  ],
  // caption lines = [first word, last word] in assets/words.js
  CAPS: [[0,3],[4,5],[6,8],[9,10],[11,13],[14,16],[17,20],[21,23],[24,26],[27,30],[31,34],[35,37],[38,41],[42,45],[46,48],[49,51],[52,54],[55,57],[58,59],[60,63],[64,66],[67,69],[70,72],[73,76],[77,80],[81,84],[85,86],[87,89],[90,92],[93,95],[96,97],[98,100],[101,102],[103,105]],
  HOT: [2,3,7,9,10,12,15,16,19,20,22,23,24,25,29,30,31,33,34,36,37,39,45,49,50,51,54,57,61,62,63,66,68,69,72,74,75,76,78,79,83,84,89,91,92,94,95,96,97,99,101,102,103],
};
