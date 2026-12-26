// Voice time -> film time. The voice is never stretched; long gaps are shortened (tools/trim_gaps.py), none are added.
export const FPS = 30, LEAD = 0.12, DUR = 48.4;
export const PAUSES = [[2.014, -0.300], [4.044, -0.245], [6.714, -0.505], [8.414, -0.225], [10.259, -0.590], [12.839, -0.370], [15.034, -0.565], [16.669, -0.225], [18.464, -0.715], [22.244, -0.280], [23.684, -0.795], [25.944, -0.100], [27.354, -0.200], [28.554, -0.335], [30.259, -0.390], [33.314, -0.615], [35.304, -0.390], [37.444, -0.450], [38.984, -0.260], [40.109, -0.110], [40.944, -0.565], [44.524, -0.570], [45.984, -0.195], [47.364, -0.745], [49.779, -0.295], [50.819, -0.160], [51.875, -0.450], [54.531, -0.325], [55.461, -0.300]]; // [voice second, removed seconds]
export const w = (o) => LEAD + o + PAUSES.reduce((s, [t, d]) => s + (d < 0 ? Math.max(d, Math.min(0, t - o)) : o > t ? d : 0), 0);
// a cut sits just before the first word of its line: [shot id, voice second]
export const CUTS = [["1", -LEAD], ["2a", 2.36], ["2b", 4.33], ["3", 7.24], ["4a", 10.87], ["4b", 13.23], ["5", 15.62], ["6a", 19.2], ["6b", 22.54], ["7a", 24.5], ["7b", 27.52], ["8a", 28.9], ["8b", 30.67], ["8c", 32.3], ["9", 33.95], ["10", 37.92], ["11", 41.53], ["12", 45.12], ["13a", 48.13], ["13b", 50.1], ["14", 52.4], ["15", 55.02], ["16", 55.9]].map(([n, t]) => [n, t < 0 ? 0 : Math.round(w(t) * FPS) / FPS]);
// subtitles in standard Malay (the voice is in Terengganu dialect): [voice start, voice end, text]
export const SUBS = [
  [0, 1.95, "Kau nak bina tren merentas KL."], [2.42, 4.0, "Tapi atas tanah dah penuh."], [4.39, 6.68, "Jalan, bangunan, semua dah ada."],
  [7.32, 8.38, "Jadi kau turun bawah tanah."], [8.74, 10.22, "Sembilan setengah kilometer."], [10.95, 12.8, "Tapi bawah KL tu batu kapur."], [13.31, 15.0, "Penuh gua, penuh air."],
  [15.7, 16.65, "Mesin biasa masuk,"], [17.0, 18.44, "lumpur dia hilang ke dalam gua."], [19.28, 22.2, "Jadi kau guna mesin yang direka khas untuk tanah KL."], [22.62, 23.65, "Lumpur dia lagi pekat."],
  [24.58, 25.7, "Tapi sampai Bukit Bintang,"], [25.7, 27.32, "lumpur tu tertolak naik."], [27.66, 28.52, "Jalan berlubang."], [28.99, 30.22, "Jadi kau tampal dengan simen."],
  [30.75, 32.15, "Lepas tu kau pantau bangunan,"], [32.38, 33.28, "setiap empat jam."], [34.03, 35.28, "Tapi Bukit Bintang sempit."], [35.8, 37.4, "Mana nak letak dua landasan?"],
  [38.0, 38.94, "Jadi kau susun."], [39.35, 40.08, "Satu atas,"], [40.3, 40.9, "satu bawah."], [41.61, 42.44, "Sampai TRX,"], [42.7, 44.48, "kau dah 44 meter bawah tanah."],
  [45.2, 45.95, "Lepas Maluri,"], [46.28, 47.32, "tren keluar balik ke atas."], [48.21, 49.74, "Hari ni, atas sana jem."], [50.18, 51.77, "Bawah ni, tren jalan terus."], [52.48, 54.36, "Kau baru je bina MRT bawah KL."], [55.05, 55.42, "Tak."], [55.97, 57.25, "Pekerja bawah tanah yang bina."],
].map(([a, b, t]) => [w(a), w(b), t]);
