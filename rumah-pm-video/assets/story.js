// Shot starts (s, voiceover time), headlines, captions. One source of truth for index.html, film.js and make_audio.py.
window.STORY = {
  DUR: 63.1,
  S: [0, 3.42, 5.3, 8.2, 13.02, 18.94, 25.14, 28.34, 30.84, 36.04, 39.38, 43.1, 45.78, 48.74, 54.6, 56.86],
  WIPES: [5.3, 13.02, 25.14, 36.04, 45.78, 56.86],
  K: { minggu: 1.78, keluar: 7.46, dis10: 8.5, eisen: 9.3, sumpah: 10.66, netan: 11.8, ganti: 12.3, scaf: 16.48, sejak: 17.56, apt: 20.42, sini: 23.82, setuju: 26.04, jan10: 26.95, tunggu: 30.52, jauh: 34.84, nafi: 37.0, arahan: 40.18, shin: 40.66, agensi: 41.32, iran: 45.32, kali: 46.58, tahun: 47.76, bennett: 49.36, konvoi: 50.76, minggu4: 51.98, balfour: 54.0, jan10b: 55.98, a: 58.84, b: 60.94, end: 61.3 },
  // map = scene in map.js; vid = [clip, frames, first frame, zoom from, zoom to, mode]; otherwise bg = [file, position, zoom from, zoom to, drift x, 0 bright | 1 dim | 2 lift]
  SHOTS: [
    { bg: ["eisen.jpg", "50% 0%", 1.0, 1.1, 0, 0], tag: "ISRAEL / KEDIAMAN PERDANA MENTERI", h: ["PM BAHARU,", "DUDUK HOTEL"], cr: "Gadi Eisenkot · Yahav Trudler · CC BY-SA 3.0" },
    { map: "hotel", tag: "GADI EISENKOT / PERDANA MENTERI", h: ["MASIH TINGGAL", "DI HOTEL"], cr: "Ilustrasi 3D, bukan hotel sebenar" },
    { vid: ["lirik", 172, 78, 1.0, 1.1, 0], tag: "SEBABNYA", h: ["PM LAMA", "BELUM KELUAR"], cr: "Rakaman: IDF Spokesperson's Unit · CC BY-SA 3.0 · 2019" },
    { vid: ["pentas", 71, 1, 1.05, 1.15, 1], tag: "10 DISEMBER 2026 / KNESSET", h: ["EISENKOT GANTI", "NETANYAHU"], cr: "Foto: Yahav Trudler · CC BY-SA 3.0  |  Pejabat PM India · GODL-India" },
    { map: "terjun", tag: "JALAN BALFOUR / BAITULMAQDIS", h: ["RUMAH RASMI", "DIUBAH SUAI"], cr: "Peta: NASA · Sentinel-2 cloudless, EOX · © OpenStreetMap contributors" },
    { map: "apartmen", tag: "KEDIAMAN SEMENTARA", h: ["NETANYAHU", "MASIH DI SINI"], cr: "Bangunan: © OpenStreetMap contributors · Lokasi apartmen anggaran" },
    { vid: ["salam", 61, 1, 1.0, 1.14, 0], tag: "DUA PIHAK / SETUJU", h: ["JANJI KELUAR", "10 JANUARI"], cr: "Rakaman: IDF Spokesperson's Unit · CC BY-SA 3.0 · 2019" },
    { vid: ["pentas", 71, 1, 1.0, 1.12, 0], tag: "TAPI SEKARANG", h: ["NETANYAHU", "NAK TUNGGU"], cr: "Rakaman: IDF Spokesperson's Unit · CC BY-SA 3.0 · 2019" },
    { map: "rumah", tag: "RUMAH PERIBADI / KERJA KESELAMATAN", h: ["JAUH KE", "RUMAH TU?"], cr: "Bangunan: © OpenStreetMap contributors · Kedudukan anggaran" },
    { bg: ["bandar.jpg", "50% 50%", 1.1, 1.2, 0, 1], tag: "PIHAK NETANYAHU", h: ["\u201cBUKAN", "ENGGAN KELUAR\u201d"], cr: "Foto: Pejabat Perdana Menteri India · GODL-India · Feb 2026" },
    { bg: ["bandar.jpg", "50% 50%", 1.2, 1.1, 0, 1], tag: "KENYATAAN PEJABAT NETANYAHU", h: ["KATA MEREKA,", "ARAHAN SHIN BET"], cr: "Dipetik i24NEWS dan The National, Dis 2026 · Terjemahan" },
    { map: "iran", tag: "KATA NETANYAHU", h: ["NYAWANYA", "DIANCAM IRAN"], cr: "Peta: NASA · Sentinel-2 cloudless, EOX · Natural Earth" },
    { map: "undur", tag: "UNDUR KE 2021", h: ["BUKAN KALI", "PERTAMA"], cr: "Bangunan: © OpenStreetMap contributors" },
    { bg: ["balfour1.jpg", "50% 0%", 1.0, 1.06, 0, 0], tag: "BALFOUR / 2021", h: ["4 MINGGU", "BARU KELUAR"], cr: "Foto: Amir Fraenkel · CC BY-SA 4.0  |  Avi Ohayon, GPO Israel · CC BY-SA 3.0" },
    { bg: ["bandar.jpg", "50% 50%", 1.1, 1.24, 0, 1], tag: "TARIKH AKHIR", h: ["TUNGGU", "10 JANUARI"], cr: "Bangunan: © OpenStreetMap contributors" },
    { vid: ["lirik", 172, 1, 1.0, 1.1, 0], tag: "UNDI DALAM KOMEN", h: ["PADA KAU,", "A ATAU B?"], cr: "Rakaman: IDF Spokesperson's Unit · CC BY-SA 3.0 · 2019" },
  ],
  // caption lines = [first word, last word] in assets/words.js
  CAPS: [[0,3],[4,6],[7,8],[9,11],[12,14],[15,15],[16,18],[19,21],[22,23],[24,25],[26,27],[28,30],[31,32],[33,35],[36,36],[37,39],[40,41],[42,44],[45,47],[48,50],[51,52],[53,55],[56,59],[60,63],[64,65],[66,68],[69,70],[71,74],[75,78],[79,82],[83,85],[86,88],[89,90],[91,94],[95,97],[98,100],[101,103],[104,106],[107,108],[109,109],[110,112],[113,114],[115,117],[118,118],[119,122],[123,124],[125,126],[127,130],[131,132],[133,136],[137,138],[139,141]],
  HOT: [5,6,14,19,20,22,23,25,30,35,38,39,41,46,50,55,59,60,61,68,70,74,80,81,82,85,93,94,103,106,108,109,112,118,125,126,132,138,139],
};
