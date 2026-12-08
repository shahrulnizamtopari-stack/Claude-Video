// Story beats (seconds). PLACEHOLDER timing for the storyboard: retime from the real voiceover word times later.
export const DURATION = 58;
export const HANDLE = "animoro studio";
export const T = {
  hookHeat: [3.2, 6.4],         // "boleh bakar rumah kau": the lead and plug glow, a puff of smoke
  cut: [6.9, 8.0],              // "bongkar": the sheet slices the bar and its lead
  toBars: [7.9, 9.3],
  flow: [12.0, 15.4],           // "semua soket kongsi satu wayar": current runs up the lead into the three strips
  uncut: [15.5, 16.4],
  toFront: [15.8, 17.4],
  kettle: 19.6,                 // "cerek": plug slides into socket 1
  iron: 23.4,                   // "seterika": plug slides into socket 2, meter goes red
  toSpec: [26.3, 27.8],         // pan to the two cable samples
  cutSpec: [27.5, 28.6],        // "belah wayar"
  specHeat: [33.4, 36.8],       // "cepat panas": the thin copper glows
  toHeat: [36.9, 38.3],
  cutLead: [37.4, 38.3],        // the lead is sliced again: glowing cores, smoke
  spark: 38.6,                  // "percikan"
  flame: [39.6, 41.0],          // "api"
  uncutLead: [41.0, 41.8],
  daisy: [41.4, 42.8],          // a second extension plugs into socket 3
  toTips: [45.0, 46.6],
  unplug: [50.4, 51.8],         // every plug leaves, the bar is clean for the end
  toEnd: [50.6, 52.6],
  fadeOut: 57.3,
};
// Watt meter card (top). Windows when it shows, and the loads that add to it.
export const METER = { limit: 3000, max: 5000, show: [[16.6, 26.3]],
  loads: [[19.75, 2200, "cerek"], [23.55, 1500, "seterika"]] };
// Tip chips (top), shown in turn during [45.4, 50.5].
export const TIPS = [[45.6, "Watt tinggi: terus ke dinding"], [47.3, "Cari label ST-SIRIM"], [49.0, "Plug panas? Cabut!"]];
export const TIPS_WIN = [45.4, 50.5];
// End card (no voice): top title + bottom line.
export const END_TITLE = [55.0, 57.4, "BAHAYA DALAM RUMAH *#1*"];
export const END_LINE = [55.6, 57.4, "*Follow* untuk episod seterusnya!"];
// Labels: [anchor in world.js, text, show, hide, text offset px from anchor (1080x1920), highlight window or null]
export const LABELS = [
  ["barL", "live", 9.2, 15.4, [230, -60], [9.9, 10.5]],
  ["barN", "neutral", 9.6, 15.4, [-250, -60], [10.5, 11.1]],
  ["barE", "earth", 10.0, 15.4, [150, -90], [11.1, 11.8]],
  ["plug", "plug 13A", 16.8, 19.3, [40, -200], [16.8, 18.0]],
  ["kettle", "cerek 2,200W", 20.0, 26.2, [-190, 100], [20.0, 21.0]],
  ["iron", "seterika 1,500W", 23.8, 26.2, [-200, -70], [23.8, 24.8]],
  ["ori", "ORI", 29.0, 36.8, [0, -260], null],
  ["murah", "MURAH", 29.0, 36.8, [0, -260], [30.8, 33.2]],
  ["oriCu", "tembaga tebal", 29.6, 33.2, [-40, 230], null],
  ["murahCu", "tembaga nipis", 31.4, 36.8, [60, 230], [31.4, 33.2]],
  ["fuse", "fius", 38.4, 40.9, [190, -170], null],
  ["hot", "panas!", 37.6, 40.9, [-230, -60], [37.6, 41.0]],
  ["bar2", "extension kedua", 42.6, 45.0, [210, -60], [42.6, 43.6]],
  ["lead", "semua arus lalu sini", 43.3, 45.0, [-260, -60], [43.3, 45.0]],
];
