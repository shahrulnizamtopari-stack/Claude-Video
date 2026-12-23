// middle of the full film (inside the skin), t = film time. Labels and numbers here; captions are a separate layer (caps.html).
import { createWorld } from './world.js';
const MAP = [[7.8, .1], [9.05, 1.75], [10.0, 3.1], [11.5, 4.25], [12.6, 4.75], [13.6, 5.0], [14.5, 5.45], [15.4, 5.95], [16.3, 6.45], [17.0, 6.9], [17.6, 7.35], [18.25, 8.15], [18.85, 8.7], [20.5, 10.35], [22.6, 11.2], [25.1, 13.3], [26.3, 14.9], [27.3, 16.2], [32.8, 21.7]];
const slope = MAP.map((k, i) => { if (!i || i === MAP.length - 1) { const [a, b] = i ? [MAP[i - 1], k] : [k, MAP[1]]; return (b[1] - a[1]) / (b[0] - a[0]); } const a = (k[1] - MAP[i - 1][1]) / (k[0] - MAP[i - 1][0]), b = (MAP[i + 1][1] - k[1]) / (MAP[i + 1][0] - k[0]); return 2 * a * b / (a + b); });
const W_ = t => { let i = 0; while (i < MAP.length - 2 && t > MAP[i + 1][0]) i++; const [a, b] = [MAP[i], MAP[i + 1]], h = b[0] - a[0], s = Math.min(1, Math.max(0, (t - a[0]) / h)), s2 = s * s, s3 = s2 * s; return a[1] * (2 * s3 - 3 * s2 + 1) + slope[i] * h * (s3 - 2 * s2 + s) + b[1] * (3 * s2 - 2 * s3) + slope[i + 1] * h * (s3 - s2); };
const LABELS = [['Epidermis', [2.0, -.12, 0], 9.75, 11.75], ['Dermis', [2.0, -1.2, 0], 10.05, 11.75], ['Lemak', [2.0, -2.75, .1], 10.85, 11.75]];
const $ = s => document.querySelector(s), clamp = x => Math.min(1, Math.max(0, x)), eo = x => 1 - Math.pow(1 - clamp(x), 3), io = x => { x = clamp(x); return x * x * (3 - 2 * x); };
const q = new URLSearchParams(location.search), W = +(q.get('w') || 1080), H = Math.round(W * 16 / 9);
const cv = $('#gl'); cv.width = W; cv.height = H; const world = createWorld(cv, W, H), k = 1080 / W;
const NS = 'http://www.w3.org/2000/svg', svg = $('#lines'), labs = LABELS.map(([tx, p, a, b]) => { const e = document.createElement('div'); e.className = 'lab'; e.textContent = tx; $('#labs').append(e); const l = document.createElementNS(NS, 'path'), c = document.createElementNS(NS, 'circle'); c.setAttribute('r', 8); svg.append(l, c); return { e, l, c, p, a, b }; });
const fx = $('#fx'), st = $('#st');
function draw(t) {
  world.render(W_(t));
  for (const L of labs) { const u = eo((t - L.a) / .35) * (1 - eo((t - L.b) / .2)); const [x, y] = world.project(...L.p).map(v => v * k); const x2 = 1000, w = L.e.offsetWidth, xe = x2 - w - 16, xs = Math.min(x, xe - 60);
    L.e.style.opacity = u; L.e.style.left = (x2 - w) + 'px'; L.e.style.top = (y - 28) + 'px'; L.l.setAttribute('d', `M${xs + 8} ${y} L${xs + (xe - xs) * u} ${y}`); L.l.style.opacity = u; L.c.setAttribute('cx', xs); L.c.setAttribute('cy', y); L.c.style.opacity = u; }
  const du = eo((t - 22.9) / .3) * (1 - eo((t - 27.15) / .25)); $('#day').style.opacity = du; $('#dayn').textContent = 1 + Math.round(8 * io((t - 23.1) / 2.75));
  const su = eo((t - 28.15) / .35); st.style.opacity = su; $('#b0').style.width = 100 * io((t - 28.25) / .6) + '%'; const v = 80 * io((t - 29.6) / 1.75); $('#b1').style.width = v + '%'; $('#row1').style.opacity = eo((t - 29.45) / .3); $('#pn').textContent = Math.round(v) + '%'; const pop = 1 + .07 * Math.exp(-Math.pow((t - 31.4) / .12, 2)); $('#pn').style.transform = `scale(${pop})`;
  // dark red in (from the dive), out to the last scene
  const f = 1 - io((t - 7.8) / .45); fx.style.background = '#2a0505'; fx.style.opacity = f;
}
window.renderAt = draw;
document.fonts.load('800 60px Archivo').then(() => { draw(+(q.get('t') || 7.8)); window.ready = true; });
