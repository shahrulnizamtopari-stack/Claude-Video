// Shot starts (s, voiceover time), headlines, captions. One source of truth for index.html, film.js, room.js and make_audio.py.
window.STORY = {
  DUR: 55.4,
  S: [0, 3.94, 6.38, 11.16, 13.48, 16.66, 19.14, 22.0, 24.26, 27.58, 30.02, 33.3, 35.26, 39.42, 41.3, 44.16, 47.58, 52.46],
  WIPES: [3.94, 11.16, 19.14, 27.58, 39.42, 44.16, 52.46],
  K: { tegur: 1.62, hadi: 3.16, kritik: 5.7, jawatan: 6.82, dakwa: 7.92, kekal: 9.48, kuasa: 10.24, tulis: 11.58, bangkit: 12.92, tolak: 14.94, tawar: 15.6, juang: 18.2, analogi: 19.82, reaksi: 21.28, keras: 21.64, ingat: 23.3, sirah: 25.7, pilih: 27.06, sehari: 28.98, bersuara: 31.34, zul: 32.36, semua: 34.06, jangan: 35.3, sesuai: 37.32, beza: 38.3, nama: 40.0, sebut: 40.72, waktu: 41.36, soal: 43.54, banding: 45.54, tepat: 47.16, lampau: 48.62, batas: 49.22, sejarah: 50.5, politik: 51.98, end: 53.42 },
  // room = 3D set in room.js; otherwise bg = [file, position, zoom from, zoom to, drift x, 0 bright | 1 dim | 2 lift]
  SHOTS: [
    { bg: ["parlimen.jpg", "50% 50%", 1.1, 1.2, 0, 1], tag: "ULASAN POLITIK / 31 DISEMBER", h: ["HADI AWANG", "KENA TEGUR?"], cr: "3ammarar · CC0  |  Aremerare · CC BY 4.0  |  CEphoto, Uwe Aranas · CC BY-SA 3.0" },
    { bg: ["parlimen.jpg", "50% 40%", 1.12, 1.22, 0, 1], tag: "PRESIDEN PAS", h: ["SEMUANYA", "BERMULA DI SINI"], cr: "Aremerare · CC BY 4.0 · 2026  |  CEphoto, Uwe Aranas · CC BY-SA 3.0" },
    { room: "umpan", tag: "DAKWAAN HADI", h: ["TAWAR JAWATAN", "KEKALKAN KUASA?"], cr: "!" },
    { room: "tulis", tag: "RUANGAN / MINDA PRESIDEN PAS", h: ["TULISAN", "HADI AWANG"], cr: "!" },
    { room: "makkah", tag: "KISAH SIRAH", h: ["TAWARAN QURAISY", "DITOLAK"], cr: "*" },
    { room: "fajar", tag: "KISAH SIRAH", h: ["DEMI PERJUANGAN", "ISLAM"], cr: "*" },
    { room: "sama", tag: "ANALOGI HADI", h: ["ANALOGI ITU", "CETUS REAKSI"], cr: "!" },
    { bg: ["pputra3.jpg", "50% 50%", 1.1, 1.2, 0, 1], tag: "KETUA SETIAUSAHA PH / 29 DISEMBER", h: ["SAIFUDDIN", "INGATKAN HADI"], cr: "Kedutaan AS Kuala Lumpur · domain awam · 2023  |  Ishan @seefromthesky · Unsplash" },
    { room: "rak", tag: "KENYATAAN SAIFUDDIN", h: ["JANGAN PETIK", "SECARA TERPILIH"], cr: "!" },
    { bg: ["istana.jpg", "skyline", 1.05, 1.14, 0, 2], tag: "30 DISEMBER 2026", h: ["SEHARI", "KEMUDIAN"], cr: "Kuala Lumpur · Azreey · CC BY-SA 4.0" },
    { bg: ["pputra3.jpg", "50% 60%", 1.2, 1.1, 0, 1], tag: "MENTERI DI JPM / HAL EHWAL AGAMA", h: ["DR. ZULKIFLI", "BERSUARA"], cr: "3ammarar · CC0 · 2024  |  Ishan @seefromthesky · Unsplash" },
    { room: "mic", tag: "IPOH / 30 DISEMBER", h: ["NASIHAT UNTUK", "SEMUA PIHAK"], cr: "!" },
    { bg: ["pputra3.jpg", "50% 40%", 1.25, 1.12, 0, 1], tag: "APA KATA MENTERI", h: ["ELAK ANALOGI", "TAK SESUAI"], cr: "Laporan RTM dan Malay Mail, 30 Dis 2026  |  Ishan @seefromthesky · Unsplash" },
    { bg: ["parlimen.jpg", "50% 30%", 1.1, 1.2, 0, 1], tag: "PERLU JELAS", h: ["NAMA HADI", "TAK DISEBUT"], cr: "Aremerare · CC BY 4.0 · 2026  |  CEphoto, Uwe Aranas · CC BY-SA 3.0" },
    { bg: ["istana.jpg", "skyline", 1.2, 1.1, 0, 2], tag: "PERSOALANNYA", h: ["KENAPA", "WAKTU INI?"], cr: "Kedutaan AS KL · domain awam  |  3ammarar · CC0  |  Azreey · CC BY-SA 4.0" },
    { room: "neraca", tag: "PILIHAN / A", h: ["PERBANDINGAN", "ITU TEPAT?"], cr: "!" },
    { room: "garis", tag: "PILIHAN / B", h: ["ATAU MELAMPAUI", "BATAS?"], cr: "!" },
    { bg: ["istana.jpg", "skyline", 1.1, 1.2, 0, 2], tag: "UNDI DALAM KOMEN", h: ["PADA KORANG,", "A ATAU B?"], cr: "Kuala Lumpur · Azreey · CC BY-SA 4.0" },
  ],
  // caption lines = [first word, last word] in assets/words.js
  CAPS: [[0,2],[3,5],[6,9],[10,11],[12,14],[15,17],[18,20],[21,24],[25,26],[27,29],[30,32],[33,36],[37,38],[39,40],[41,43],[44,46],[47,48],[49,51],[52,55],[56,58],[59,62],[63,64],[65,68],[69,71],[72,74],[75,78],[79,81],[82,84],[85,87],[88,89],[90,93],[94,95],[96,97],[98,99],[100,104],[105,107],[108,109],[110,113],[114,116],[117,119]],
  HOT: [1,2,5,8,9,11,14,16,17,19,22,23,26,29,33,35,36,39,40,42,45,46,47,48,50,54,55,57,58,63,64,68,70,71,73,74,78,80,81,83,84,87,88,89,90,95,99,104,108,109,112,113,116,117],
};
