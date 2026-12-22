import { createWorld, T } from './world.js';
// ---------- captions: [start, end, [word, start, tone]...]; tone b = thread (blue), g = healing (gold)
const C = [
  [0, 2.55, 'Luka|-.3 sedalam|-.1 ni|.4 susah|.75:h nak|1.1 tutup|1.35:h sendiri.|1.65:h'],
  [2.75, 4.95, 'Sebab|2.75 semua|3.05 lapisan|3.35:h kulit|3.75 dah|4.05 terbelah.|4.25:h'],
  [5.15, 8.5, 'Jarum|5.15:b melengkung|5.5:b lalu|6.05 bawah|6.3 luka,|6.6 bawa|7.1 benang.|7.35:b'],
  [8.7, 10.75, 'Bila|8.7 ditarik,|8.92:b dua|9.4 tepi|9.62 tu|9.84 bertemu.|10.0:b'],
  [11.0, 12.95, 'Tapi|11.0 jahitan|11.25:b cuma|11.7 tolong|11.95 pegang.|12.25'],
  [13.1, 15.1, 'Yang|13.1 sembuhkan,|13.3:g badan|13.8:g kau|14.05:g sendiri.|14.25:g'],
];
const LABELS = [ // text, anchor (rest space), side, start, end
  ['Epidermis', [2.0, -.12, 0], 3.2, 4.75], ['Dermis', [2.0, -1.2, 0], 3.4, 4.8], ['Lemak', [2.0, -2.75, .1], 3.6, 4.85],
];
const $ = s => document.querySelector(s), clamp = x => Math.min(1, Math.max(0, x)), eo = x => 1 - Math.pow(1 - clamp(x), 3);
const q = new URLSearchParams(location.search), W = +(q.get('w') || 1080), H = Math.round(W * 16 / 9);
const cv = $('#gl'); cv.width = W; cv.height = H;
const world = createWorld(cv, W, H), k = 1080 / W;
const cap = $('#cap'), els = C.map(([a, b, s]) => { const d = document.createElement('div'); d.className = 'line'; const ws = s.split(' ').map(w => { const [x, r] = w.split('|'), [tm, tone] = r.split(':'); const e = document.createElement('span'); e.textContent = x; if (tone) e.className = tone; d.append(e, ' '); return [e, +tm]; }); cap.append(d); return { a, b, d, ws }; });
const svg = $('#lines'), labs = LABELS.map(([tx, p, a, b]) => { const e = document.createElement('div'); e.className = 'lab'; e.textContent = tx; $('#labs').append(e); const l = document.createElementNS('http://www.w3.org/2000/svg', 'path'), c = document.createElementNS('http://www.w3.org/2000/svg', 'circle'); c.setAttribute('r', 8); svg.append(l, c); return { e, l, c, p, a, b }; });
const day = $('#day'), dayN = $('#dayn');
function draw(t) {
  world.render(t);
  for (const { a, b, d, ws } of els) { const on = t >= a - .05 && t < b; d.style.display = on ? '' : 'none'; if (!on) continue; const out = b > 15 ? 1 : 1 - eo((t - b + .16) / .16); d.style.opacity = out;
    for (const [e, tm] of ws) { const u = eo((t - tm + .04) / .2); e.style.opacity = u; e.style.transform = `translateY(${(1 - u) * 26}px)`; } }
  for (const L of labs) { const u = eo((t - L.a) / .35) * (1 - eo((t - L.b) / .2)); const [x, y] = world.project(...L.p).map(v => v * k); const x2 = 1010, w = L.e.offsetWidth, xe = x2 - w - 16;
    L.e.style.opacity = u; L.e.style.left = (x2 - w) + 'px'; L.e.style.top = (y - 26) + 'px'; const xs = Math.min(x, xe - 60) ; L.l.setAttribute('d', `M${xs + 8} ${y} L${xs + (xe - xs) * u} ${y}`); L.l.style.opacity = u; L.c.setAttribute('cx', xs); L.c.setAttribute('cy', y); L.c.style.opacity = u; }
  const du = eo((t - 11.35) / .3) * (1 - eo((t - 13.2) / .25)); day.style.opacity = du; dayN.textContent = 1 + Math.round(13 * clamp((t - T.heal[0]) / 1.75));
}
window.renderAt = t => draw(t); window.addEventListener('hf-seek', e => draw(e.detail.time));
document.fonts.load('800 60px Archivo').then(() => { draw(+(q.get('t') || 0)); window.ready = true; if (q.has('play')) { const s = performance.now(); (function f() { draw(((performance.now() - s) / 1000) % 15); requestAnimationFrame(f); })(); } });
