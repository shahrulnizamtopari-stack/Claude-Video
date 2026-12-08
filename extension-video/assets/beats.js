// Story beats (seconds). PLACEHOLDER timing for the storyboard: retime from the real voiceover word times later.
export const DURATION = 64;
export const HANDLE = "animoro studio";
export const T = {
  hookHeat: [4.3, 5.9],         // "tak perasan dia panas": the extension behind the sofa glows, smoke
  roomOut: [5.7, 6.9],          // "Jom kita bongkar": the room folds down into the floor
  cut: [6.2, 7.1],              // the sheet slices the bar and its lead
  toBars: [7.0, 8.3],
  flow: [11.0, 13.9],           // "Semua soket kongsi satu wayar"
  uncut: [13.9, 14.7],
  toFront: [14.1, 15.5],
  kettle: 17.95,                // "cerek": a hand pushes the kettle plug into socket 1
  iron: 20.85,                  // "seterika": the iron plug into socket 2; meter red on "3,700"
  toSpec: [24.4, 25.6],         // "Sekarang belah wayar dia"
  cutSpec: [25.2, 26.1],
  specHeat: [31.0, 34.3],       // "cepat panas"
  toDaisy: [34.3, 35.6],        // "Lagi teruk kalau kau sambung"
  daisy2: 36.35,                // "dalam extension": a hand plugs extension 2 into socket 3
  daisy3: 37.8,                 // "Tiga lapis": extension 3 into extension 2
  loads: [38.5, 38.85, 39.2],   // "semua soket penuh"
  cutLead: [42.2, 42.9],        // "Plastik mula cair": lead sliced, cores glow
  spark: 44.1,                  // "percikan"
  melt: [42.6, 45.8],
  fire: 45.75,                  // "api"
  uncutLead: [46.0, 46.7],
  roomIn: [46.5, 48.1],         // "Kalau dia tersorok bawah langsir": the room builds up round the fire
  curtain: [48.2, 49.85],       // "api merebak laju sangat"
  rewind: [49.85, 51.15],       // "Jangan sampai jadi macam ni"
  toTips: [50.8, 51.9],
  unKettle: 52.6,               // "cucuk terus kat dinding": the hand pulls the kettle plug
  sirim: [53.8, 55.5],          // "Cari label ST-SIRIM": the bar turns to show the label
  unIron: 56.6,                 // "Cabut!"
  toEnd: [57.2, 59.2],
  fadeOut: 63.3,
};
// Watt meter card (top). Windows when it shows, and the loads that add to it.
export const METER = { limit: 3000, max: 7500, show: [[14.8, 24.4], [37.0, 40.6]],
  loads: [[18.0, 2200, "cerek"], [20.95, 1500, "seterika"], [38.55, 1200, "microwave"], [38.9, 700, "periuk nasi"], [39.25, 1500, "air fryer"]] };
// Tip chips (top), shown in turn.
export const TIPS = [[51.3, "Watt tinggi: terus ke dinding"], [54.0, "Cari label ST-SIRIM"], [55.5, "Plug panas? Cabut!"]];
export const TIPS_WIN = [51.1, 57.1];
export const REWIND = [49.8, 51.2];
// End card (no voice): top title + bottom line.
export const END_TITLE = [60.6, 63.4, "BAHAYA DALAM RUMAH *#1*"];
export const END_LINE = [61.1, 63.4, "*Follow* untuk episod seterusnya!"];
// Labels: [anchor in world.js, text, show, hide, text offset px from anchor (1080x1920), highlight window or null]
export const LABELS = [
  ["barL", "live", 8.85, 13.9, [230, -60], [8.85, 9.6]],
  ["barN", "neutral", 9.6, 13.9, [-250, -60], [9.6, 10.4]],
  ["barE", "earth", 10.45, 13.9, [150, -90], [10.45, 11.1]],
  ["plug", "plug 13A", 14.2, 17.2, [40, -200], [14.2, 15.4]],
  ["kettle", "cerek 2,200W", 18.2, 24.3, [-190, 100], [18.2, 19.2]],
  ["iron", "seterika 1,500W", 21.1, 24.3, [-200, -70], [21.1, 22.1]],
  ["ori", "ORI", 26.2, 34.2, [0, -260], null],
  ["murah", "MURAH", 26.2, 34.2, [0, -260], [28.3, 30.4]],
  ["oriCu", "tembaga tebal", 26.8, 30.4, [-40, 230], null],
  ["murahCu", "tembaga nipis", 28.9, 34.2, [60, 230], [28.9, 30.4]],
  ["lapis1", "lapis 1", 35.8, 41.9, [0, -110], null],
  ["lapis2", "lapis 2", 36.6, 41.9, [0, -110], [36.6, 37.3]],
  ["lapis3", "lapis 3", 37.9, 41.9, [0, -110], [37.9, 38.6]],
  ["lead", "semua arus lalu sini", 40.0, 42.1, [-60, 190], [40.0, 42.1]],
  ["hot", "panas!", 42.9, 46.0, [-230, -60], [42.9, 46.0]],
  ["curtain", "langsir", 47.6, 49.6, [160, -120], [47.6, 48.4]],
  ["sirim", "label ST-SIRIM", 54.3, 55.5, [220, -160], [54.3, 55.5]],
];
