// Voice time -> film time. The voice is never stretched; short pauses are added at sentence breaks so the action can land.
export const FPS = 30, LEAD = 0.25, DUR = 78.6;
export const PAUSES = [[6.9, 0.3], [13.35, 0.35], [18.6, 0.4], [22.05, 0.2], [24.7, 0.6], [28.7, 0.4], [39.3, 0.8], [42.8, 0.4], [46.6, 0.4], [50.45, 0.35], [52.8, 0.5], [60.8, 0.4], [64.0, 0.45], [65.95, 1.1], [66.6, 0.55]]; // [voice second, added silence]; a negative value removes that much silence instead (see tools/trim_gaps.py)
export const w = (o) => LEAD + o + PAUSES.reduce((s, [t, d]) => s + (d < 0 ? Math.max(d, Math.min(0, t - o)) : o > t ? d : 0), 0);
// a cut sits just before the first word of its line: [shot id, voice second]
export const CUTS = [["1", -LEAD], ["2", 2.98], ["3a", 7.0], ["3b", 9.38], ["4", 10.45], ["5a", 13.45], ["5b", 17.1], ["6", 18.78], ["7", 22.18], ["8", 24.78], ["9a", 28.82], ["9b", 30.34], ["10a", 34.42], ["10b", 36.56], ["11", 39.55], ["12", 43.0], ["13", 46.85], ["14", 50.56], ["15a", 53.08], ["15b", 55.42], ["15c", 58.5], ["16", 61.02], ["17", 64.22], ["18", 66.1], ["19", 66.68]].map(([n, t]) => [n, t < 0 ? 0 : Math.round(w(t) * FPS) / FPS]);
// subtitles in standard Malay (the voice is in Terengganu dialect): [voice start, voice end, text]
export const SUBS = [
  [0, 2.8, "Kau nak bina menara paling tinggi dalam dunia."], [3.07, 4.62, "Tapi makin tinggi,"], [4.68, 6.8, "makin kuat dia bergoyang bila kena angin."],
  [7.09, 9.12, "Jadi kau guna konkrit yang super kuat."], [9.45, 10.35, "Goyang kurang."], [10.55, 13.25, "Tapi sekarang, berat dia dua kali ganda."],
  [13.53, 14.5, "Dan tanah bawah tu?"], [14.75, 15.8, "Sebelah batu lembut,"], [15.86, 17.0, "sebelah lagi batu reput."], [17.22, 18.5, "Macam berdiri tepi tebing."],
  [18.87, 20.65, "Jadi kau alih satu tapak."], [20.9, 21.95, "Enam puluh meter."], [22.27, 24.6, "Tapi batu keras jauh sangat lagi ke bawah."], [24.88, 26.88, "Jadi kau tanam tiang konkrit,"], [27.0, 28.62, "lebih 100 meter dalam tanah."],
  [28.92, 30.0, "Okey, dah kukuh."], [30.42, 32.25, "Tapi masa kau cuma enam tahun,"], [32.38, 34.2, "dan kau kena siapkan dua menara."], [34.5, 36.45, "Jadi kau upah dua pasukan."], [36.62, 38.17, "Satu pasukan, satu menara."], [38.24, 39.25, "Lumba!"],
  [39.62, 41.48, "Tapi kalau satu menara terbakar,"], [41.6, 42.65, "orang nak lari ke mana?"], [43.08, 45.1, "Jadi kau pasang jambatan di tengah."], [45.3, 46.5, "Tingkat 41."],
  [46.93, 48.68, "Tapi menara kiri goyang ke sana,"], [48.8, 50.38, "menara kanan goyang ke sini."], [50.65, 52.7, "Habis tu, kenapa jambatan tu tak patah?"],
  [53.17, 55.2, "Sebab kau tak ikat dia mati."], [55.5, 56.62, "Bila menara bergerak,"], [56.76, 58.5, "hujung jambatan menggelongsor."], [58.66, 59.78, "Keluar, masuk."], [59.88, 60.7, "Macam laci."],
  [61.1, 62.58, "Kaki dia pun boleh berpusing."], [62.72, 63.9, "Macam sendi lutut kau."], [64.3, 65.94, "Kau baru je bina KLCC."], [66.15, 66.59, "Tak."], [66.72, 68.4, "Beribu pekerja yang bina."],
].map(([a, b, t]) => [w(a), w(b), t]);
