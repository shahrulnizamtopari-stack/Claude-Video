// House captions: short phrases on a white pill, the spoken word in a blue select-box.
// Reads /captions.json: [{ in, out, words: [{ text, start }] }], written by captions.py.
const TOP = 1330, SIZE = 60, BLUE = '#2f5bff', PAD = 24, GAP = 26;
export async function loadCaptions() {
  const r = await fetch('/captions.json');
  return r.ok ? r.json() : [];
}
const current = (caps, t) => caps.findIndex((c) => t >= c.in && t < c.out);
const spoken = (c, t) => c.words.reduce((n, w, i) => (t >= w.start ? i : n), 0);
/** Frames with the same key look the same, so the renderer can reuse them. */
export function captionKey(caps, t) {
  const i = current(caps, t); if (i < 0) return 'none';
  const age = t - caps[i].in;
  return `${i}/${spoken(caps[i], t)}/${age < 0.18 ? age.toFixed(3) : 'still'}`;
}
export function drawCaptions(pen, caps, t, W) {
  const i = current(caps, t); if (i < 0) return;
  const c = caps[i], on = spoken(c, t), k = 1 - (1 - Math.min(1, (t - c.in) / 0.18)) ** 2, u = W / 1080;
  pen.save(); pen.scale(u, u);
  pen.font = `700 ${SIZE}px Inter, sans-serif`; pen.letterSpacing = '-1.2px'; pen.textBaseline = 'middle';
  const widths = c.words.map((w) => pen.measureText(w.text).width);
  const full = widths.reduce((a, b) => a + b, 0) + GAP * (widths.length - 1) + PAD * 2, h = 98;
  const s = Math.min(1, 960 / full) * (0.96 + 0.04 * k);
  pen.translate(540, TOP + h / 2 + 14 * (1 - k)); pen.scale(s, s); pen.globalAlpha = k;
  pen.shadowColor = 'rgba(30,40,80,.22)'; pen.shadowBlur = 34 * u; pen.shadowOffsetY = 10 * u;
  pen.fillStyle = 'rgba(255,255,255,.93)'; pen.beginPath(); pen.roundRect(-full / 2, -h / 2, full, h, 22); pen.fill();
  pen.shadowColor = 'transparent';
  let x = -full / 2 + PAD;
  c.words.forEach((w, j) => {
    if (j === on) {
      const l = x - 11, r = x + widths[j] + 11, y = 38;
      pen.fillStyle = BLUE; pen.beginPath(); pen.roundRect(l, -y, r - l, y * 2, 8); pen.fill();
      pen.fillStyle = '#fff'; pen.strokeStyle = BLUE; pen.lineWidth = 3.5;
      for (const [a, b] of [[l, -y], [r, y]]) { pen.beginPath(); pen.arc(a, b, 7, 0, 7); pen.fill(); pen.stroke(); }
    }
    pen.fillStyle = j === on ? '#fff' : j < on ? '#14161c' : '#8b92a3';
    pen.fillText(w.text, x, 3); x += widths[j] + GAP;
  });
  pen.restore();
}
