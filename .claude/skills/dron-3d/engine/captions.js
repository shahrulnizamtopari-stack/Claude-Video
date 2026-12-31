// Captions: small, calm phrases in warm white on a see-through dark pill; the spoken word turns soft sand.
// (The user found the large white pill with the blue box too big and too loud for this natural-coloured look.)
// Reads /captions.json: [{ in, out, words: [{ text, start }] }], written by captions.py.
const MID = 1379, SIZE = 46, PAD = 26, GAP = 15, INK = '#f6f0e4', NOW = '#f0c987', LATER = 'rgba(246,240,228,.68)';
/** gaya.mode = 'tebal' (set in the story before film3d): no pill, bold white words with a dark edge, two to four at a time. gaya.mid: height on a 1920 frame. */
export const gaya = { mode: 'pil', mid: 1300, size: 62, chars: 19 };
const chunks = (c) => { if (c.chunks) return c.chunks; const L = [[]]; let n = 0; c.words.forEach((w, i) => { if (n && n + w.text.length > gaya.chars) { L.push([]); n = 0; } L.at(-1).push(i); n += w.text.length + 1; if (/[.?!,]$/.test(w.text) && n > 8 && i < c.words.length - 1) { L.push([]); n = 0; } }); return (c.chunks = L.filter((x) => x.length)); };
const chunkAt = (c, t) => chunks(c).reduce((n, L, i) => (t >= c.words[L[0]].start - 0.04 ? i : n), 0);
/** other = the captions of a second voice (?voice=name), if one is being rendered. The story's beats always come from captions.json. */
export async function loadCaptions(other = false) {
  const name = other && new URLSearchParams(location.search).get('voice'), r = await fetch(name ? `/captions-${name}.json` : '/captions.json');
  return r.ok ? r.json() : [];
}
const current = (caps, t) => caps.findIndex((c) => t >= c.in && t < c.out);
const spoken = (c, t) => c.words.reduce((n, w, i) => (t >= w.start ? i : n), 0);
/** Frames with the same key look the same, so the renderer can reuse them. */
export function captionKey(caps, t) {
  const i = current(caps, t); if (i < 0) return 'none';
  if (gaya.mode === 'tebal') return `${i}/${chunkAt(caps[i], t)}`;
  const age = t - caps[i].in;
  return `${i}/${spoken(caps[i], t)}/${age < 0.18 ? age.toFixed(3) : 'still'}`;
}
export function drawCaptions(pen, caps, t, W) {
  const i = current(caps, t); if (i < 0) return;
  if (gaya.mode === 'tebal') { const c = caps[i], text = chunks(c)[chunkAt(c, t)].map((j) => c.words[j].text).join(' '), u = W / 1080; pen.save(); pen.scale(u, u); pen.font = `700 ${gaya.size}px Inter, sans-serif`; pen.letterSpacing = '-0.6px'; pen.textAlign = 'center'; pen.textBaseline = 'middle'; pen.lineJoin = 'round'; pen.shadowColor = 'rgba(0,0,0,.45)'; pen.shadowBlur = 14 * u; pen.shadowOffsetY = 3 * u; pen.strokeStyle = 'rgba(12,16,20,.92)'; pen.lineWidth = 11; pen.strokeText(text, 540, gaya.mid); pen.shadowColor = 'transparent'; pen.fillStyle = '#fff'; pen.fillText(text, 540, gaya.mid); pen.restore(); return; }
  const c = caps[i], on = spoken(c, t), k = 1 - (1 - Math.min(1, (t - c.in) / 0.18)) ** 2, u = W / 1080;
  pen.save(); pen.scale(u, u);
  pen.font = `600 ${SIZE}px Inter, sans-serif`; pen.letterSpacing = '-0.4px'; pen.textBaseline = 'middle';
  const widths = c.words.map((w) => pen.measureText(w.text).width);
  const full = widths.reduce((a, b) => a + b, 0) + GAP * (widths.length - 1) + PAD * 2, h = 76, s = Math.min(1, 900 / full);
  pen.translate(540, MID + 8 * (1 - k)); pen.scale(s, s); pen.globalAlpha = k;
  pen.shadowColor = 'rgba(20,16,10,.22)'; pen.shadowBlur = 22 * u; pen.shadowOffsetY = 5 * u;
  pen.fillStyle = 'rgba(38,34,28,.74)'; pen.beginPath(); pen.roundRect(-full / 2, -h / 2, full, h, 20); pen.fill();
  pen.shadowColor = 'transparent';
  let x = -full / 2 + PAD;
  c.words.forEach((w, j) => { pen.fillStyle = j === on ? NOW : j < on ? INK : LATER; pen.fillText(w.text, x, 2); x += widths[j] + GAP; });
  pen.restore();
}
