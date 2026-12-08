// Story beats (seconds). PLACEHOLDER timing for the storyboard: retime from the real voiceover word times later.
export const DURATION = 71;
export const HANDLE = "animoro studio";
export const T = {
  hookHeat: [3.4, 6.9],         // room at night: the extension behind the sofa glows, smoke
  roomOut: [6.8, 8.2],          // "bongkar": the room folds down into the floor
  cut: [7.6, 8.6],              // the sheet slices the bar and its lead
  toBars: [8.4, 9.7],
  flow: [12.2, 15.6],           // "semua soket kongsi satu wayar"
  uncut: [15.7, 16.6],
  toFront: [16.0, 17.6],
  kettle: 20.0,                 // a hand pushes the kettle plug into socket 1
  iron: 23.6,                   // ... the iron plug into socket 2: meter red
  toSpec: [26.4, 27.8],         // pan to the two cable samples
  cutSpec: [27.6, 28.6],
  specHeat: [33.4, 36.8],
  toDaisy: [36.7, 38.2],
  daisy2: 38.5,                 // a hand plugs extension 2 into socket 3
  daisy3: 40.0,                 // ... extension 3 into extension 2
  loads: [40.7, 41.2, 41.7],    // more plugs pop in
  cutLead: [44.8, 45.6],        // lead sliced: cores glow
  spark: 46.0,                  // "percikan"
  melt: [45.2, 49.4],           // the shell sags and chars round socket 1
  fire: 47.8,                   // "api"
  uncutLead: [48.8, 49.6],
  roomIn: [49.3, 51.2],         // "tersorok bawah langsir": the room builds up round the fire
  curtain: [51.6, 55.4],        // the fire climbs the curtain
  rewind: [55.4, 56.8],         // "jangan sampai jadi macam ni": everything runs back
  toTips: [56.2, 57.6],
  unKettle: 58.1,               // tip 1: the hand pulls the kettle plug
  sirim: [59.3, 61.2],          // tip 2: the bar turns to show its ST-SIRIM label
  unIron: 61.9,                 // tip 3: the hand pulls the iron plug
  toEnd: [63.0, 64.9],
  fadeOut: 70.3,
};
// Watt meter card (top). Windows when it shows, and the loads that add to it.
export const METER = { limit: 3000, max: 7500, show: [[16.6, 26.3], [39.7, 44.6]],
  loads: [[20.1, 2200, "cerek"], [23.7, 1500, "seterika"], [40.75, 1200, "microwave"], [41.25, 700, "periuk nasi"], [41.75, 1500, "air fryer"]] };
// Tip chips (top), shown in turn.
export const TIPS = [[57.6, "Watt tinggi: terus ke dinding"], [59.4, "Cari label ST-SIRIM"], [61.2, "Plug panas? Cabut!"]];
export const TIPS_WIN = [57.3, 63.0];
export const REWIND = [55.3, 56.9];
// End card (no voice): top title + bottom line.
export const END_TITLE = [67.6, 70.4, "BAHAYA DALAM RUMAH *#1*"];
export const END_LINE = [68.2, 70.4, "*Follow* untuk episod seterusnya!"];
// Labels: [anchor in world.js, text, show, hide, text offset px from anchor (1080x1920), highlight window or null]
export const LABELS = [
  ["barL", "live", 9.6, 15.6, [230, -60], [10.3, 10.9]],
  ["barN", "neutral", 10.0, 15.6, [-250, -60], [10.9, 11.5]],
  ["barE", "earth", 10.4, 15.6, [150, -90], [11.5, 12.2]],
  ["plug", "plug 13A", 16.8, 19.3, [40, -200], [16.8, 18.0]],
  ["kettle", "cerek 2,200W", 20.3, 26.2, [-190, 100], [20.3, 21.3]],
  ["iron", "seterika 1,500W", 23.9, 26.2, [-200, -70], [23.9, 24.9]],
  ["ori", "ORI", 28.8, 36.6, [0, -260], null],
  ["murah", "MURAH", 28.8, 36.6, [0, -260], [30.6, 33.2]],
  ["oriCu", "tembaga tebal", 29.4, 33.2, [-40, 230], null],
  ["murahCu", "tembaga nipis", 31.2, 36.6, [60, 230], [31.2, 33.2]],
  ["lapis1", "lapis 1", 38.2, 44.4, [0, -110], null],
  ["lapis2", "lapis 2", 38.9, 44.4, [0, -110], [38.9, 39.6]],
  ["lapis3", "lapis 3", 40.4, 44.4, [0, -110], [40.4, 41.1]],
  ["lead", "semua arus lalu sini", 42.5, 44.6, [-60, 190], [42.5, 44.6]],
  ["hot", "panas!", 45.6, 48.8, [-230, -60], [45.6, 48.8]],
  ["curtain", "langsir", 51.0, 53.4, [160, -120], [51.0, 52.0]],
  ["sirim", "label ST-SIRIM", 59.8, 61.3, [220, -160], [59.8, 61.3]],
];
