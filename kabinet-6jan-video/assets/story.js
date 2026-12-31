// Shot starts (s, voiceover time), headlines, captions. One source of truth for index.html, film.js, room.js and make_audio.py.
window.STORY = {
  DUR: 57.6,
  S: [0, 2.98, 6.0, 8.22, 10.26, 13.02, 17.5, 19.46, 20.86, 22.08, 23.32, 24.5, 27.8, 31.12, 34.06, 37.1, 41.34, 45.04, 46.98, 50.75, 54.5],
  WIPES: [2.98, 8.22, 19.46, 27.8, 31.12, 41.34, 46.98, 54.5],
  K: { tunggu: 1.66, jan9: 2.12, empat: 4.32, sahkan: 5.68, masuk: 6.04, jan6: 7.18, rasmi: 9.24, ksn: 10.3, sah2: 13.06, empat2: 13.52, hadir: 14.84, y27: 16.3, anwar: 18.82, siapa: 19.5, khaled: 21.2, johari: 22.1, noraini: 23.34, azalina: 26.6, arthur: 28.86, disah: 30.1, tarik: 31.48, senarai: 32.4, itu: 33.64, tokmat: 36.04, zahid: 38.2, tidak: 39.82, setakat: 40.66, masuk2: 42.38, tiga: 43.72, awal: 44.64, pau: 45.54, jan9b: 45.96, a: 47.8, pilih: 49.28, kekal: 49.58, kerajaan: 50.12, b: 51.18, tugas: 52.66, sementara: 52.96, tunggu2: 53.38, end: 55.5 },
  // room = 3D set in room.js; otherwise bg = [file, position, zoom from, zoom to, drift x, 0 bright | 1 dim | 2 lift]
  SHOTS: [
    { bg: ["parlimen.jpg", "50% 50%", 1.1, 1.2, 0, 1], tag: "KABINET / 31 DISEMBER", h: ["MKT KATA", "TUNGGU 9 JAN"], cr: "USAF · EU/Abdul Razak Latif · Jib reels · Kedutaan AS KL. Kredit penuh: kapsyen" },
    { bg: ["parlimen.jpg", "50% 50%", 1.2, 1.12, 0, 1], tag: "PETANG TADI", h: ["TAPI 4 MENTERI", "DAH SAHKAN"], cr: "USAF · EU/Abdul Razak Latif · Jib reels · Kedutaan AS KL. Kredit penuh: kapsyen" },
    { room: "palang", tag: "MESYUARAT KABINET", h: ["MASUK", "6 JANUARI"], cr: "!" },
    { room: "surat", tag: "31 DISEMBER / PETANG", h: ["KENYATAAN", "RASMI KSN"], cr: "!" },
    { bg: ["pputra3.jpg", "50% 50%", 1.1, 1.2, 0, 1], tag: "31 DISEMBER / KENYATAAN KSN", h: ["SHAMSUL AZRI", "SAHKAN"], cr: "Beta Eridani · CC BY 4.0 · 2025  |  Ishan @seefromthesky · Unsplash" },
    { room: "meja", tag: "MESYUARAT PERTAMA / 2027", h: ["EMPAT MENTERI", "AKAN HADIR"], cr: "!" },
    { bg: ["pputra3.jpg", "50% 40%", 1.2, 1.1, 0, 1], tag: "RABU / 6 JANUARI 2027", h: ["DIPENGERUSIKAN", "PM ANWAR"], cr: "Pejabat Kabinet Jepun · CC BY 4.0 · 2026  |  Ishan @seefromthesky · Unsplash" },
    { bg: ["parlimen.jpg", "50% 40%", 1.1, 1.2, 0, 1], tag: "SENARAI NAMA", h: ["SIAPA", "MEREKA?"], cr: "USAF · EU/Abdul Razak Latif · Jib reels · Kedutaan AS KL" },
    { bg: ["parlimen.jpg", "50% 50%", 1.1, 1.18, 0, 1], tag: "MENTERI UMNO / 1 DARIPADA 4", h: ["KHALED", "NORDIN"], cr: "Jabatan Perang AS, MSgt B. Guerrero · domain awam  |  Uwe Aranas · CC BY-SA 3.0" },
    { bg: ["istana.jpg", "skyline", 1.1, 1.18, 0, 1], tag: "MENTERI UMNO / 2 DARIPADA 4", h: ["JOHARI", "GHANI"], cr: "© European Union, 2026 · EU/Abdul Razak Latif · CC BY 4.0  |  Azreey · CC BY-SA 4.0" },
    { bg: ["parlimen.jpg", "50% 30%", 1.2, 1.1, 0, 1], tag: "MENTERI UMNO / 3 DARIPADA 4", h: ["NORAINI", "AHMAD"], cr: "Jib reels · CC0 · 2025  |  CEphoto, Uwe Aranas · CC BY-SA 3.0" },
    { bg: ["pputra3.jpg", "50% 60%", 1.1, 1.2, 0, 1], tag: "MENTERI UMNO / 4 DARIPADA 4", h: ["AZALINA", "OTHMAN SAID"], cr: "Kedutaan AS Kuala Lumpur · domain awam · 2023  |  Ishan @seefromthesky · Unsplash" },
    { bg: ["istana.jpg", "skyline", 1.2, 1.1, 0, 1], tag: "MENTERI BN / PRESIDEN PBRS", h: ["ARTHUR KURUP", "TURUT HADIR"], cr: "Kedutaan Jepun di Malaysia · CC BY 4.0 · 2024  |  Azreey · CC BY-SA 4.0" },
    { room: "senarai", tag: "SENARAI KSN / SETAKAT INI", h: ["SIAPA YANG", "TIADA?"], cr: "!" },
    { bg: ["parlimen.jpg", "50% 50%", 1.1, 1.2, 0, 1], tag: "TIADA DALAM SENARAI / SETAKAT INI", h: ["MOHAMAD", "HASAN"], cr: "Kedutaan AS Kuala Lumpur · domain awam · 2023  |  CEphoto, Uwe Aranas · CC BY-SA 3.0" },
    { bg: ["parlimen.jpg", "50% 30%", 1.2, 1.12, 0, 1], tag: "SETAKAT KENYATAAN 31 DIS", h: ["DUA NAMA INI", "TAK TERSENARAI"], cr: "Kedutaan AS KL · domain awam · 2023  |  Taufik (Tofeiku) · CC0 · 2026" },
    { room: "hari", tag: "KIRA TARIKH", h: ["3 HARI", "LEBIH AWAL"], cr: "!" },
    { room: "hari", tag: "PERHIMPUNAN AGUNG KHAS", h: ["SEBELUM", "PAU KHAS"], cr: "!" },
    { room: "bolt", tag: "PILIHAN / A", h: ["DAH PILIH", "KEKAL?"], cr: "!" },
    { room: "jam", tag: "PILIHAN / B", h: ["TUGAS SEMENTARA", "TUNGGU 9 JAN?"], cr: "!" },
    { bg: ["istana.jpg", "skyline", 1.1, 1.2, 0, 2], tag: "UNDI DALAM KOMEN", h: ["PADA KAU,", "A ATAU B?"], cr: "Kuala Lumpur · Azreey · CC BY-SA 4.0" },
  ],
  // caption lines = [first word, last word] in assets/words.js
  CAPS: [[0,3],[4,7],[8,10],[11,13],[14,15],[16,18],[19,21],[22,24],[25,26],[27,30],[31,33],[34,37],[38,40],[41,43],[44,45],[46,47],[48,51],[52,54],[55,57],[58,59],[60,63],[64,64],[65,67],[68,69],[70,72],[73,75],[76,77],[78,82],[83,86],[87,88],[89,91],[92,94],[95,98],[99,101],[102,104],[105,108],[109,112],[113,117],[118,122],[123,125],[126,128],[129,131],[132,134]],
  HOT: [2,3,6,7,11,12,13,15,18,19,20,24,27,28,29,30,31,32,33,35,36,37,42,43,46,47,49,50,52,53,54,55,56,57,58,59,61,62,63,65,66,67,68,69,70,71,72,74,77,79,81,84,85,86,87,88,90,91,92,93,94,95,96,97,98,103,104,105,106,107,108,110,111,112,115,116,117,119,120,122,124,127,128,130,131,132],
};
