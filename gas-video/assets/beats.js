// Story beats (seconds). PLACEHOLDER timing for the storyboard: retime from the real voiceover word times later.
export const DURATION = 77;
export const HANDLE = "animoro studio";
export const T = {
  reach: [3.6, 6.4],            // "Tekan suis lampu": a hand reaches for the switch and stops just short
  roomOut: [7.3, 8.5],          // "Jom bongkar": the kitchen folds down into the floor
  toWhole: [7.4, 9.0],
  cutTank: [12.6, 13.6],        // "Dalam tong": the sheet slices the tank
  flow: [16.6, 20.4],           // "jadi gas, lalu hos, terus ke dapur"
  burner: [18.6, 20.6],         // blue flames on the burners
  uncutTank: [20.2, 21.0],
  toSpec: [22.4, 23.6],         // "belah hos lama dengan hos baru"
  cutSpec: [23.5, 24.4],
  crack: [27.6, 30.6],          // "retak dari dalam": the cracks light up
  seep: [30.8, 33.6],           // "Gas mula bocor": gas comes out through the cracks
  toLeak: [33.4, 35.0],
  leak: 33.8,                   // gas starts pouring from the hose clamp
  spread: [37.8, 40.4],         // "merayap kat lantai"
  meter: [43.4, 48.4],          // gas % card
  roomIn: [47.6, 49.4],         // "Bocor lama, gas penuhkan dapur dari bawah": the kitchen builds back, gas rises
  rise: [47.8, 50.6],
  toSwitch: [50.2, 51.8],       // "Lepas tu kau tekan suis"
  press: 51.6,                  // the hand presses the switch
  cutSwitch: [52.4, 53.2],      // "Dalam suis ada percikan kecil": the switch is sliced side-on
  arc: 53.9,                    // contacts open and close: the spark
  ignite: 55.1,                 // "Itu je dah cukup": flash fire through the gas
  rewind: [56.6, 58.0],         // "Jangan sampai jadi macam ni"
  toTips: [57.6, 58.8],
  tipSwitch: 58.4,              // hand pulls back from the switch
  tipReg: 60.8,                 // hand turns the regulator off
  door: 62.8,                   // the door opens, the gas flows out
  soap: [65.2, 67.8],           // soap bubbles on the clamp
  newHose: 68.2,
  roomOut2: [70.2, 71.6],
  toEnd: [70.4, 72.6],
  fadeOut: 76.3,
};
// Gas meter card (top): % of gas in the air, explosive zone 1.8–9.5 %.
export const METER = { title: "GAS DALAM UDARA", max: 10, zone: [1.8, 9.5], show: [[43.4, 48.6]], keys: [[43.6, 0], [44.4, 0.4], [46.2, 2.1]] };
// Tip chips (top), one at a time: [show at, text]
export const TIPS = [[58.4, "Jangan sentuh suis / plug"], [60.6, "Tutup regulator"], [62.6, "Buka pintu, keluar dulu"], [65.0, "Air sabun: berbuih = bocor"], [68.0, "Tukar hos 2 tahun sekali"]];
// Fact chips (top, same look as tips, "!" badge): [show, hide, text]
export const FACTS = [[35.0, 40.1, "LPG 1.5–2× lebih berat dari udara"], [40.3, 43.3, "Bau busuk: sengaja ditambah"]];
export const TIPS_WIN = [58.2, 70.4];
export const REWIND = [56.5, 58.1];
// End card (no voice): top title + bottom line.
export const END_TITLE = [73.8, 76.4, "BAHAYA DALAM RUMAH *#2*"];
export const END_LINE = [74.3, 76.4, "*Follow* untuk episod seterusnya!"];
// Labels: [anchor in world.js, text, show, hide, text offset px from anchor (1080x1920), highlight window or null]
export const LABELS = [
  ["tank", "tong gas 14kg", 9.6, 12.4, [250, 40], [9.6, 10.4]],
  ["reg", "regulator", 10.6, 12.4, [-230, -120], [10.6, 11.4]],
  ["hose", "hos getah", 11.6, 12.4, [220, -20], [11.6, 12.4]],
  ["liquid", "cecair LPG", 14.6, 20.0, [-160, 170], [14.6, 15.6]],
  ["vapour", "wap gas", 15.4, 20.0, [-150, -170], null],
  ["baru", "BARU", 24.6, 33.4, [0, -250], null],
  ["lama", "LAMA", 24.6, 33.4, [0, -250], [27.0, 30.6]],
  ["crack", "retak dari dalam", 28.2, 33.4, [80, 240], [28.2, 30.6]],
  ["leak", "bocor", 34.4, 37.4, [230, -80], [34.4, 35.4]],
  ["switch", "suis", 50.8, 52.4, [200, -60], [50.8, 51.6]],
  ["arc", "percikan", 53.9, 55.0, [210, 90], [53.9, 55.0]],
];
