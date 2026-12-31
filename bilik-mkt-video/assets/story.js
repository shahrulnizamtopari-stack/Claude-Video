// Shot starts (s, voiceover time), headlines, captions. One source of truth for index.html, film.js and make_audio.py.
window.STORY = {
  DUR: 55.2,
  S: [0, 3.5, 8.08, 11.02, 14.05, 17.48, 21.25, 24.24, 29.18, 30.48, 34.24, 36.48, 38.54, 40.04, 41.74, 43.58, 46.52, 49.26, 52.12],
  WIPES: [8.08, 17.48, 21.25, 36.48, 43.58, 52.12],
  K: { buka: 4.16, mic: 5.06, kunci: 6.18, mulut: 6.56, sidang: 7.36, johari: 11.08, khaled: 12.14, asyraf: 13.28, menara: 16.6, awani: 18.14, hibrid: 20.88, tular: 22.34, angin: 23.12, tiga: 24.8, keluar: 26.68, hati: 29.9, tidak: 32.88, dakwaan: 34.28, hadir: 36.0, tunggu: 38.58, jan9: 39.18, sahkan: 41.3, ditangguh: 42.36, khas: 43.06, bilik: 45.82, a: 46.66, tegang: 47.88, pecah: 48.36, b: 49.28, suara: 51.36, komen: 52.18, end: 53.1 },
  // room = 3D set in room.js; otherwise bg = [file, position, zoom from, zoom to, drift x, 0 bright | 1 dim | 2 lift]
  SHOTS: [
    { room: "luar", tag: "MESYUARAT KHAS / MKT UMNO", h: ["HAMPIR 4 JAM", "PINTU TERTUTUP"], cr: "!" },
    { room: "buka", tag: "SELEPAS MESYUARAT", h: ["SEMUA PEMIMPIN", "KUNCI MULUT"], cr: "!" },
    { bg: ["istana.jpg", "skyline", 1.05, 1.16, 0, 2], tag: "LAPORAN FMT", h: ["SIAPA YANG", "TAK HADIR?"], cr: "Kuala Lumpur · Azreey · CC BY-SA 4.0" },
    { bg: ["parlimen.jpg", "50% 50%", 1.2, 1.1, 0, 1], tag: "NAMA DALAM LAPORAN FMT", h: ["TIGA PEMIMPIN", "KANAN"], cr: "Kedutaan Jepun · CC BY 4.0  |  Tentera Udara AS · Domain awam  |  Aeshah Karim · CC0" },
    { room: "kerusi", tag: "DIFAHAMKAN / LAPORAN FMT", h: ["TAK HADIR", "SECARA FIZIKAL"], cr: "!" },
    { room: "hibrid", tag: "ASTRO AWANI", h: ["MESYUARAT", "HIBRID"], cr: "!" },
    { bg: ["istana.jpg", "skyline", 1.02, 1.12, -30, 1], tag: "MEDIA SOSIAL", h: ["TULAR", "KHABAR ANGIN"], cr: "Kuala Lumpur · Azreey · CC BY-SA 4.0" },
    { room: "keluar", tag: "DAKWAAN / BELUM DISAHKAN", h: ["3 AHLI MKT", "KELUAR AWAL?"], cr: "!" },
    { bg: ["parlimen.jpg", "50% 50%", 1.3, 1.15, 0, 1], tag: "SEMAK DULU", h: ["TAPI", "HATI-HATI"], cr: "Parlimen Malaysia · CEphoto, Uwe Aranas · CC BY-SA 3.0" },
    { bg: ["pputra3.jpg", "50% 40%", 1.1, 1.22, 0, 1], tag: "LAPORAN FMT / DI LOKASI", h: ["WARTAWAN TAK", "DAPAT SAHKAN"], cr: "Perdana Putra · Ishan @seefromthesky · Unsplash" },
    { bg: ["istana.jpg", "skyline", 1.2, 1.12, 0, 1], tag: "SETAKAT 31 DISEMBER", h: ["DAKWAAN ITU", "BELUM DISAHKAN"], cr: "Kuala Lumpur · Azreey · CC BY-SA 4.0" },
    { bg: ["istana.jpg", "skyline", 1.2, 1.3, 0, 2], tag: "AHLI MKT UMNO", h: ["LOKMAN", "ADAM"], cr: "Thegreatrebellion · CC BY-SA 4.0  |  Azreey · CC BY-SA 4.0" },
    { bg: ["istana.jpg", "skyline", 1.34, 1.26, 0, 2], tag: "JAWAPAN RINGKAS LOKMAN", h: ["\u201cTUNGGU", "9 JANUARI\u201d"], cr: "Thegreatrebellion · CC BY-SA 4.0  |  Azreey · CC BY-SA 4.0" },
    { bg: ["azalina.jpg", "50% 0%", 1.03, 1.13, -14, 0], tag: "KETUA PENERANGAN UMNO", h: ["AZALINA", "SAHKAN"], cr: "Kedutaan AS Kuala Lumpur · Domain awam · 2023" },
    { bg: ["parlimen.jpg", "50% 30%", 1.1, 1.2, 0, 1], hard: 1, tag: "KENYATAAN MEDIA / PERKARA 5", h: ["DITANGGUH KE", "PAU KHAS"], cr: "Kenyataan media UMNO, 30 Dis 2026" },
    { room: "soal", tag: "PADA KAU", h: ["APA JADI", "DALAM BILIK?"], cr: "!" },
    { room: "tegang", tag: "PILIHAN / A", h: ["TEGANG DAN", "BERPECAH?"], cr: "!" },
    { room: "suara", tag: "PILIHAN / B", h: ["TUNGGU SUARA", "PERWAKILAN?"], cr: "!" },
    { bg: ["istana.jpg", "skyline", 1.1, 1.2, 0, 2], tag: "UNDI DALAM KOMEN", h: ["PADA KAU,", "A ATAU B?"], cr: "Kuala Lumpur · Azreey · CC BY-SA 4.0" },
  ],
  // caption lines = [first word, last word] in assets/words.js
  CAPS: [[0,4],[5,8],[9,12],[13,16],[17,20],[21,23],[24,27],[28,29],[30,32],[33,34],[35,37],[38,39],[40,43],[44,47],[48,49],[50,51],[52,54],[55,57],[58,60],[61,64],[65,67],[68,69],[70,73],[74,75],[76,77],[78,80],[81,83],[84,85],[86,89],[90,91],[92,94],[95,97],[98,100],[101,102],[103,104],[105,106],[107,109],[110,112],[113,113],[114,115],[116,117],[118,119],[120,121],[122,124],[125,127]],
  HOT: [6,7,8,15,16,28,29,30,31,33,34,36,37,51,56,57,62,66,68,69,75,81,82,96,97,102,104,113,115,117,119,121,123,124,125],
};
