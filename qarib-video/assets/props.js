// Paper props for "Qarib": question cards stamped "qul", the 2:186 card whose stamp never lands, three answer cards.
import { CARDS } from "./beats.js";
const INK = "#1b2430", TERRA = "#a84a35", GOLD = "#f2b544", KRAFT = "#c9a77a", SAGE = "#5f8a6a", PAPER = "#efe4cc";
const sm = (x) => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x));

function cardFace(top, label, chip, icon, { labelSize = 78 } = {}) {
  return (g, W, H) => {
    g.textAlign = "center"; g.fillStyle = TERRA; g.font = "800 26px Jakarta"; g.letterSpacing = "8px"; g.fillText(top, W / 2, 86);
    g.letterSpacing = "0px"; g.strokeStyle = "rgba(168,74,53,.45)"; g.setLineDash([8, 7]); g.lineWidth = 2; g.beginPath(); g.moveTo(40, 110); g.lineTo(W - 40, 110); g.stroke(); g.setLineDash([]);
    g.save(); g.translate(W / 2, 265); icon(g); g.restore();
    g.fillStyle = INK; g.font = `800 ${labelSize}px Jakarta`;
    String(label).split("\n").forEach((l, i, a) => g.fillText(l, W / 2, 470 - (a.length - 1) * 40 + i * (labelSize + 6)));
    if (chip) { g.font = "600 28px Literata"; const tw = g.measureText(chip).width + 34; g.strokeStyle = GOLD; g.lineWidth = 2.5;
      g.strokeRect(W / 2 - tw / 2, 548, tw, 48); g.fillStyle = "#7a5a1e"; g.fillText(chip, W / 2, 582); }
  };
}
const line = (g) => { g.strokeStyle = INK; g.lineWidth = 9; g.lineJoin = g.lineCap = "round"; };
const ICON = {
  moon: (g) => { g.fillStyle = GOLD; g.beginPath(); g.arc(0, 0, 95, 0, 7); g.fill(); g.globalCompositeOperation = "destination-out"; g.beginPath(); g.arc(42, -26, 86, 0, 7); g.fill(); g.globalCompositeOperation = "source-over";
    line(g); g.beginPath(); g.arc(0, 0, 95, 1.0, 5.2); g.stroke(); },
  cup: (g) => { line(g); g.fillStyle = "#8c2f3a"; g.beginPath(); g.moveTo(-70, -90); g.lineTo(70, -90); g.quadraticCurveTo(70, 10, 0, 20); g.quadraticCurveTo(-70, 10, -70, -90); g.fill(); g.stroke();
    g.beginPath(); g.moveTo(0, 20); g.lineTo(0, 90); g.moveTo(-50, 95); g.lineTo(50, 95); g.stroke(); },
  wisp: (g) => { line(g); g.strokeStyle = "#4d6f8a"; g.lineWidth = 11; for (const [dy, s] of [[-50, 1], [10, 0.8], [65, 0.6]]) { g.beginPath(); g.moveTo(-90 * s, dy);
    g.bezierCurveTo(-40 * s, dy - 50, 0, dy + 40, 40 * s, dy - 10); g.bezierCurveTo(70 * s, dy - 40, 95 * s, dy - 10, 80 * s, dy + 12); g.stroke(); } },
  arch: (g) => { g.fillStyle = "#26404f"; g.beginPath(); g.moveTo(-75, 100); g.lineTo(-75, -10); g.quadraticCurveTo(-75, -80, 0, -110); g.quadraticCurveTo(75, -80, 75, -10); g.lineTo(75, 100); g.fill();
    g.fillStyle = GOLD; g.beginPath(); g.moveTo(0, -30); g.bezierCurveTo(-28, 10, -22, 50, 0, 62); g.bezierCurveTo(22, 50, 28, 10, 0, -30); g.fill(); },
  gift: (g) => { line(g); g.fillStyle = TERRA; g.fillRect(-85, -40, 170, 130); g.strokeRect(-85, -40, 170, 130); g.fillStyle = "#c25a43"; g.fillRect(-98, -80, 196, 44); g.strokeRect(-98, -80, 196, 44);
    g.fillStyle = GOLD; g.fillRect(-14, -80, 28, 170); g.beginPath(); g.ellipse(-34, -98, 34, 20, -0.4, 0, 7); g.ellipse(34, -98, 34, 20, 0.4, 0, 7); g.fill(); g.stroke(); },
  lock: (g) => { line(g); g.fillStyle = "#26404f"; g.fillRect(-95, -45, 190, 135); g.strokeRect(-95, -45, 190, 135); g.fillStyle = KRAFT; g.fillRect(-95, -45, 190, 24);
    g.beginPath(); g.arc(0, -45, 0, 0, 0); g.fillStyle = GOLD; g.fillRect(-32, 0, 64, 58); g.strokeRect(-32, 0, 64, 58);
    g.beginPath(); g.arc(0, 0, 26, Math.PI, 0); g.stroke(); g.fillStyle = INK; g.beginPath(); g.arc(0, 26, 8, 0, 7); g.fill(); },
  umbrella: (g) => { line(g); g.fillStyle = SAGE; g.beginPath(); g.moveTo(-110, -10); g.quadraticCurveTo(0, -150, 110, -10);
    for (let i = 0; i < 4; i++) g.quadraticCurveTo(110 - 55 * i - 27, -35, 110 - 55 * (i + 1), -10); g.fill(); g.stroke();
    g.beginPath(); g.moveTo(0, -80); g.lineTo(0, 80); g.quadraticCurveTo(0, 105, -25, 100); g.stroke();
    g.strokeStyle = "#4d6f8a"; g.lineWidth = 6; for (const [x, y] of [[-120, -120], [-60, -150], [60, -150], [120, -120], [-150, -40], [150, -40]]) { g.beginPath(); g.moveTo(x, y); g.lineTo(x + (x > 0 ? 14 : -14), y + 28); g.stroke(); } },
};
function stamp(dashed = false) {
  return (g, W, H) => {
    g.translate(W / 2, H / 2); g.rotate(-0.12); g.strokeStyle = TERRA; g.fillStyle = TERRA; g.globalAlpha = dashed ? 0.9 : 0.92;
    if (dashed) g.setLineDash([16, 12]); g.lineWidth = 12; g.beginPath(); g.arc(0, 0, W * 0.42, 0, 7); g.stroke(); g.lineWidth = 4; g.beginPath(); g.arc(0, 0, W * 0.36, 0, 7); g.stroke(); g.setLineDash([]);
    g.textAlign = "center"; g.font = `700 ${W * 0.36}px Amiri`; g.fillText("قُلْ", 0, W * 0.09); g.font = "800 30px Jakarta"; g.letterSpacing = "6px"; g.fillText("KATAKANLAH", 0, W * 0.25);
    if (!dashed) { g.globalCompositeOperation = "destination-out"; let s = 5; for (let i = 0; i < 900; i++) { s = (s * 1664525 + 1013904223) >>> 0; const a = (s / 4294967296) * 6.283;
      s = (s * 1664525 + 1013904223) >>> 0; const r = (s / 4294967296) * W * 0.46; g.globalAlpha = 0.5; g.beginPath(); g.arc(Math.cos(a) * r, Math.sin(a) * r, 1.5 + (i % 4), 0, 7); g.fill(); } }
  };
}

export function buildProps(world) {
  const P = {};
  const mk = (key, w, h, face, x, y, z = -1.0) => { const g = world.hangCard(w, h, face, { z }); P[key] = { g, x, y, w, h, ...CARDS[key] }; return g; };
  mk("q1", 1.5, 1.95, cardFace("MEREKA TANYA", "Anak\nbulan?", "AL-BAQARAH 2:189", ICON.moon, { labelSize: 64 }), -1.78, 2.65);
  mk("q2", 1.5, 1.95, cardFace("MEREKA TANYA", "Arak?", "AL-BAQARAH 2:219", ICON.cup), 0, 2.8);
  mk("q3", 1.5, 1.95, cardFace("MEREKA TANYA", "Roh?", "AL-ISRA' 17:85", ICON.wisp), 1.78, 2.65);
  mk("q4", 2.1, 2.6, cardFace("HAMBA-KU TANYA", "Tentang\nAku?", "AL-BAQARAH 2:186", ICON.arch, { labelSize: 74 }), 0, 2.4);
  mk("r1", 1.5, 1.95, cardFace("DIA BAGI", "Sekarang", null, ICON.gift, { labelSize: 62 }), -1.78, 2.65);
  mk("r2", 1.5, 1.95, cardFace("DIA SIMPAN", "Akhirat", null, ICON.lock, { labelSize: 62 }), 0, 2.8);
  mk("r3", 1.5, 1.95, cardFace("DIA TOLAK", "Musibah", null, ICON.umbrella, { labelSize: 62 }), 1.78, 2.65);
  for (const k of ["q1", "q2", "q3"]) { const d = world.decal(P[k].g, 0.85, 0.85, stamp()); d.position.set(0.3, -0.42, 0.07); P[k].stamp_m = d; }
  P.q4.ghost_m = world.decal(P.q4.g, 1.0, 1.0, stamp(true)); P.q4.ghost_m.position.set(0, 1.2, 0.5);
  return P;
}

// hang + swing in, pull up out
export function animateProps(P, t) {
  for (const k in P) {
    const p = P[k], g = p.g;
    const a = t - p.in, b = t - p.out;
    g.visible = a > 0 && b < 0.8;
    if (!g.visible) continue;
    const drop = 1 - sm(a / 0.55);                 // falls 4 units
    const lift = sm(b / 0.7);                      // pulled up 6 units
    const settle = a > 0.45 ? Math.exp(-(a - 0.45) * 3) * Math.sin((a - 0.45) * 9) * 0.06 : 0;
    g.position.set(p.x, p.y + drop * 4.2 + lift * 6.5 + settle * 0.6, g.position.z);
    g.rotation.z = settle * 0.7 + Math.sin(t * 0.9 + p.x) * 0.012;
    if (p.stamp_m) { const s = t - p.stamp; const on = s > 0; p.stamp_m.material.opacity = on ? Math.min(1, s / 0.06) : 0;
      const sc = on ? 1 + 0.55 * Math.max(0, 1 - s / 0.12) : 1; p.stamp_m.scale.set(sc, sc, 1); }
    if (p.ghost_m) { // descends toward the card... and stops, then fades: no "qul" for this one
      const s = t - p.ghost; const come = sm(s / 0.7), fade = sm((s - 1.05) / 0.5);
      p.ghost_m.material.opacity = s > 0 ? 0.9 * Math.min(1, s / 0.2) * (1 - fade) : 0;
      p.ghost_m.position.y = 1.2 + (1 - come) * 1.4 + Math.sin(Math.max(0, s - 0.7) * 22) * 0.015 * (1 - fade);
      const sc = 1.1 - 0.1 * come; p.ghost_m.scale.set(sc, sc, 1);
    }
  }
}
