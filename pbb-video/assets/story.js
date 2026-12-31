// Shot starts (s, voiceover time), headlines, captions. One source of truth for index.html, film.js, room.js and make_audio.py.
window.STORY = {
  DUR: 62.8,
  S: [0, 4.2, 6.76, 10.02, 14.8, 18.14, 20.72, 24.28, 25.96, 28.44, 32.62, 34.62, 39.16, 42.92, 45.64, 50.72, 52.88, 54.42, 56.7, 58.14, 60.3],
  WIPES: [4.2, 10.02, 14.8, 20.72, 25.96, 34.62, 42.92, 52.88, 60.3],
  K: { terakhir: 0.84, guterres: 1.7, esok: 4.6, tak1: 5.7, bos: 6.06, kenapa: 6.78, kuasa: 8.14, tak3: 9.04, s1: 10.08, s2: 12.54, tak4: 13.66, calon: 14.84, rebeca: 16.06, lap1: 18.16, amerika: 19.56, rusia: 20.16, lana: 22.38, lap2: 24.3, britain: 25.72, lantik: 27.12, semen: 27.78, pollard: 28.46, wanita: 30.5, pertama: 31.14, dua: 33.58, bulan: 33.84, kali: 34.65, y61: 37.75, nahas: 41.92, pergi: 43.96, sepuluh: 44.78, kuasa2: 46.66, jarang: 47.26, gencat: 49.14, israel: 50.76, haram: 51.78, perang: 53.3, siapa: 55.94, gagal: 56.24, a: 56.72, gut2: 57.62, b: 58.58, besar3: 59.26, veto: 59.92, end: 60.36 },
  // room = 3D set in room.js; otherwise bg = [file, position, zoom from, zoom to, drift x, 0 bright | 1 dim | 2 lift]
  SHOTS: [
    { bg: ["pbb.jpg", "8% 50%", 1.12, 1.22, 0, 1], tag: "PBB / 31 DISEMBER 2026", h: ["HARI TERAKHIR", "BOS PBB"], cr: "Jabatan Negara AS, Chuck Kennedy · domain awam  |  Joe Mabel · CC BY-SA 4.0 · 2026" },
    { room: "kerusi", tag: "MULAI 1 JANUARI 2027", h: ["PBB TAK ADA", "BOS TETAP"], cr: "!" },
    { room: "lima", tag: "KENAPA?", h: ["KUASA BESAR", "TAK SEPAKAT"], cr: "!" },
    { room: "undi", tag: "MAJLIS KESELAMATAN / UNDIAN TINJAUAN", h: ["11 KALI UNDI", "TIADA PEMENANG"], cr: "!" },
    { bg: ["pbb2.jpg", "4% 50%", 1.12, 1.2, 0, 1], tag: "CALON PALING DEPAN", h: ["REBECA", "GRYNSPAN"], cr: "UNCTAD, Henrique Pacini · CC BY-SA 2.0 · 2025  |  Joe Mabel · CC BY-SA 4.0 · 2026" },
    { room: "halang", tag: "DILAPORKAN / UNDIAN SULIT", h: ["DIHALANG", "AMERIKA & RUSIA"], cr: "!" },
    { bg: ["nusseibeh.jpg", "50% 0%", 1.0, 1.05, 0, 0], tag: "SEORANG LAGI CALON UTAMA", h: ["LANA", "NUSSEIBEH"], cr: "Jennifer Jacquemart, © European Union, 2024 · CC BY 4.0" },
    { room: "halang", tag: "DILAPORKAN / UNDIAN SULIT", h: ["DIHALANG", "BRITAIN"], cr: "!" },
    { room: "sementara", tag: "PENYELESAIAN PBB", h: ["LANTIK PENJAGA", "SEMENTARA"], cr: "!" },
    { bg: ["pbb.jpg", "8% 50%", 1.2, 1.12, 0, 1], tag: "WANITA PERTAMA PIMPIN PBB", h: ["CATHERINE", "POLLARD"], cr: "Dean Calma, IAEA · CC BY 4.0 · 2025  |  Joe Mabel · CC BY-SA 4.0 · 2026" },
    { room: "bulan", tag: "1 JANUARI / 28 FEBRUARI 2027", h: ["HANYA UNTUK", "DUA BULAN"], cr: "!" },
    { room: "masa", tag: "KALI TERAKHIR PERLU PEMANGKU", h: ["65 TAHUN LALU", "TAHUN 1961"], cr: "!" },
    { bg: ["pbb2.jpg", "4% 50%", 1.1, 1.2, 0, 1], tag: "SEPTEMBER 1961", h: ["DAG", "HAMMARSKJÖLD"], cr: "“En minnesbok”, Malmö 1961 · domain awam  |  Joe Mabel · CC BY-SA 4.0 · 2026" },
    { bg: ["pbb.jpg", "8% 50%", 1.1, 1.2, 0, 1], tag: "2017 / 2026", h: ["GUTERRES PERGI", "SELEPAS 10 TAHUN"], cr: "Jabatan Negara AS, Chuck Kennedy · domain awam  |  Joe Mabel · CC BY-SA 4.0 · 2026" },
    { room: "a99", tag: "GAZA / DISEMBER 2023", h: ["KUASA PALING", "JARANG DIPAKAI"], cr: "!" },
    { bg: ["pbb.jpg", "8% 50%", 1.2, 1.1, 0, 1], tag: "OKTOBER 2024 / ISU SERANGAN IRAN", h: ["ISRAEL HARAMKAN", "DIA MASUK"], cr: "Jabatan Negara AS, Chuck Kennedy · domain awam" },
    { room: "glob", tag: "DUNIA / HARI INI", h: ["TAPI PERANG", "MASIH BERLAKU"], cr: "!" },
    { bg: ["pbb.jpg", "8% 50%", 1.1, 1.18, 0, 1], tag: "PADA KAU", h: ["SIAPA YANG", "GAGAL?"], cr: "Jabatan Negara AS, Chuck Kennedy · domain awam  |  Joe Mabel · CC BY-SA 4.0 · 2026" },
    { bg: ["pbb2.jpg", "4% 50%", 1.1, 1.18, 0, 1], tag: "PILIHAN / A", h: ["ANTÓNIO", "GUTERRES?"], cr: "Jabatan Negara AS, Chuck Kennedy · domain awam  |  Joe Mabel · CC BY-SA 4.0 · 2026" },
    { room: "lima", tag: "PILIHAN / B", h: ["KUASA BESAR", "ADA VETO?"], cr: "!" },
    { bg: ["pbb.jpg", "8% 50%", 1.1, 1.2, 0, 1], tag: "UNDI DALAM KOMEN", h: ["PADA KAU,", "A ATAU B?"], cr: "Joe Mabel · CC BY-SA 4.0 · 2026" },
  ],
  // caption lines = [first word, last word] in assets/words.js
  CAPS: [[0,3],[4,5],[6,9],[10,11],[12,16],[17,17],[18,21],[22,24],[25,29],[30,34],[35,37],[38,39],[40,42],[43,44],[45,47],[48,51],[52,53],[54,55],[56,58],[59,61],[62,63],[64,65],[66,67],[68,71],[72,76],[77,78],[79,81],[82,83],[84,86],[87,90],[91,93],[94,96],[97,100],[101,103],[104,105],[106,109],[110,111],[112,114],[115,118],[119,121],[122,124],[125,126],[127,128],[129,130],[131,133]],
  HOT: [2,3,4,5,8,9,11,13,14,15,16,19,20,22,23,24,25,26,30,31,32,33,34,36,37,38,39,41,42,44,45,47,50,51,52,53,55,57,58,62,63,64,65,67,68,69,75,76,81,82,83,87,90,91,95,96,100,102,103,106,107,109,110,112,116,117,122,124,125,126,128,129,130,133],
};
