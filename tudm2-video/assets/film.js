import { createGlobe } from "./globe.js";
import { DURATION, T, CAPS } from "./story.js";
const vars = (window.__hyperframes && window.__hyperframes.getVariables && window.__hyperframes.getVariables()) || {};
const LAYER = Number(vars.layer) || 0;
if (LAYER === 1) document.documentElement.classList.add("clean");
await Promise.all(["400 40px Inter", "700 40px Inter", "800 40px Inter", "700 20px Mono", "400 40px Serif", "italic 700 40px Serif", "700 40px Serif"].map((f) => document.fonts.load(f)));
const W = 1080, H = 1920, $ = (i) => document.getElementById(i);
const g = await createGlobe($("gl"), { W, H, base: "assets/", scale: Number(vars.previewScale) || 1, patches: [
  { url: "tex/s2-pen.png", lon0: 99, lon1: 106, lat0: -1, lat1: 7, feather: 0.1 }, { url: "tex/s2-borneo.png", lon0: 108.6, lon1: 119.6, lat0: -4.4, lat1: 7.6, feather: 0.03 },
  { url: "tex/s2-kv.png", lon0: 101.2, lon1: 102.1, lat0: 2.6, lat1: 3.5, feather: 0.14 }] });
const topo = await (await fetch("assets/geo/countries-10m.json")).json();
const countries = topojson.feature(topo, topo.objects.countries).features, byId = (n) => countries.find((c) => +c.id === n);
const ST = (await (await fetch("assets/geo/my-states.json")).json()).features;
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), lerp = (a, b, u) => a + (b - a) * u;
const ease = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2), eout = (x) => 1 - Math.pow(1 - clamp(x), 3);
const back = (x) => { x = clamp(x); const c = 1.9; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
const win = (t, a, b, fi = 0.35, fo = 0.35) => clamp((t - a) / fi) * (1 - clamp((t - b) / fo));

// ---------------- map layers ----------------
{ const L = g.layer("borders", 0, { lon0: 92, lon1: 140, lat0: -6, lat1: 34, ppd: 80 }), c = L.ctx; c.strokeStyle = "rgba(255,255,255,.35)"; c.lineWidth = 1; for (const f of countries) { L.path(f.geometry); c.stroke(); } L.tex.needsUpdate = true; }
{ const L = g.layer("states", 1, { lon0: 99, lon1: 120, lat0: 0.5, lat1: 7.5, ppd: 190 }), c = L.ctx; c.lineJoin = "round"; c.strokeStyle = "rgba(255,255,255,.45)"; c.lineWidth = 1.4; for (const f of ST) { L.path(f.geometry); c.stroke(); } L.tex.needsUpdate = true; }
// Malaysia outlined in red glow; Indonesia in its flag colours for the Tarakan beat
const myG = g.layer("my", 2, { lon0: 99, lon1: 120, lat0: 0.5, lat1: 7.5, ppd: 120 });
{ const L = myG, c = L.ctx; L.path(byId(458).geometry); c.fillStyle = "rgba(255,45,70,.13)"; c.fill("evenodd"); c.shadowColor = "#ff2d46"; c.shadowBlur = 16; c.strokeStyle = "#ff5a6e"; c.lineWidth = 2.5; c.stroke(); L.tex.needsUpdate = true; }
const idG = g.layer("id", 3, { lon0: 108, lon1: 120, lat0: -5, lat1: 5, ppd: 130 });
{ const L = idG, c = L.ctx; c.save(); L.path(byId(360).geometry); c.clip("evenodd"); c.fillStyle = "rgba(206,17,38,.42)"; c.fillRect(0, 0, L.OW, L.oy(2.6)); c.fillStyle = "rgba(255,255,255,.22)"; c.fillRect(0, L.oy(2.6), L.OW, L.OH); c.restore(); c.strokeStyle = "#fff"; c.lineWidth = 3; L.path(byId(360).geometry); c.stroke(); L.tex.needsUpdate = true; }

// ---------------- camera ----------------
const SUBANG = [3.13, 101.55], LABUAN = [5.28, 115.24], TAWAU = [4.24, 117.89], TARAKAN = [3.30, 117.63], SA = [3.07, 101.52], PJ = [2.93, 101.69];
const K = [[0, 3.13, 101.6, 0.10, 24, 0.02], [T.rupanya - 0.2, 3.13, 101.6, 0.15, 20, 0.02], [T.hujung, 3.4, 105, 0.9, 10, 0.1], [T.sejak, 3.5, 109.4, 1.3, 8, 0.13], [T.n14 - 0.5, 3.5, 109.6, 1.22, 8, 0.14],
  [T.labuan - 0.2, 5.0, 116.2, 0.5, 14, 0.15], [T.jumlah - 0.1, 4.75, 116.9, 0.42, 16, 0.15], [T.tan, 3.6, 110, 1.35, 8, 0.1], [T.peg - 0.5, 3.6, 109, 1.3, 8, 0.1], [T.peg + 0.7, 3.07, 101.56, 0.13, 22, 0.2], [T.seorang - 0.2, 3.07, 101.56, 0.11, 24, 0.2],
  [T.sabah, 5.1, 116.8, 0.45, 14, 0.14], [T.tangkap - 0.3, 4.7, 117.2, 0.4, 14, 0.14], [T.indo, 3.35, 117.5, 0.26, 20, 0.17], [T.pulang - 0.3, 3.35, 117.5, 0.25, 20, 0.17], [T.tapi + 0.3, 3.5, 110.2, 1.25, 8, 0.14], [T.dan - 0.2, 3.5, 110.6, 1.12, 8, 0.14],
  [T.sprm, 2.93, 101.69, 0.13, 22, 0.2], [T.yang - 0.2, 2.93, 101.69, 0.105, 26, 0.2], [T.kejut + 0.5, 5.28, 115.3, 0.28, 16, 0.15], [T.siasatan - 0.2, 5.28, 115.35, 0.2, 20, 0.15], [T.belum, 3.6, 109.5, 1.3, 8, 0.02], [DURATION, 3.6, 110, 1.05, 10, 0.02]];
const ZP = [[T.k96, -0.16, 0.5], [T.subang, -0.1, 0.4], [T.ogos, -0.08, 0.5], [T.n21, -0.12, 0.5], [T.n14, -0.08, 0.3], [T.n7, -0.1, 0.5], [T.tan, -0.12, 0.5], [T.rm, -0.1, 0.5], [T.didakwa, -0.15, 0.6], [T.tangkap, -0.12, 0.5], [T.diburu, -0.14, 0.6],
  [T.tiga, -0.12, 0.5], [T.mejar, -0.07, 0.4], [T.rasuah, -0.13, 0.6], [T.y2020, -0.14, 0.8], [T.awal, -0.1, 0.5], [T.sabit, -0.1, 0.5], [T.lepas, -0.14, 0.6]];
function cam(t) {
  let m = 0; for (const [a, amt, hold] of ZP) { const x = t - a + 0.08; if (x > 0 && x < hold + 1.6) m += amt * ease(clamp(x / 0.3)) * (1 - ease(clamp((x - 0.3 - hold) / 1.3))); }
  let i = 0; while (i < K.length - 2 && t > K[i + 1][0]) i++;
  const A = K[i], B = K[i + 1], u = ease(clamp((t - A[0]) / (B[0] - A[0]))), L = (k) => lerp(A[k], B[k], u);
  const far = Math.hypot(B[1] - A[1], B[2] - A[2]), hop = Math.sin(Math.PI * u) * Math.min(0.55, far * 0.045) * (Math.max(A[3], B[3]) < 1 ? 1 : 0.2);
  return { lat: L(1), lon: L(2), dist: (Math.exp(lerp(Math.log(A[3]), Math.log(B[3]), u)) + hop) * (1 + m) * (1 - 0.03 * Math.sin(t * 0.9)), tilt: L(4), yShift: L(5) };
}

// ---------------- elements ----------------
const mk = (p, cls, h, id) => { const e = document.createElement("div"); e.className = "el " + cls; if (id) e.id = id; e.innerHTML = h; p.appendChild(e); return e; }, pinW = $("pins"), cw = $("cards");
const stripes = Array.from({ length: 14 }, (_, i) => `<rect y="${i}" width="28" height="1" fill="${i % 2 ? "#fff" : "#cc0001"}"/>`).join("");
const star = Array.from({ length: 28 }, (_, i) => { const r = i % 2 ? 0.8 : 1.6, a = (i * Math.PI) / 14; return `${(10.3 + r * Math.cos(a)).toFixed(2)},${(4 + r * Math.sin(a)).toFixed(2)}`; }).join(" ");
const FL = { MY: `<svg viewBox="0 0 28 14" preserveAspectRatio="none">${stripes}<rect width="14" height="8" fill="#010066"/><circle cx="5.3" cy="4" r="2.9" fill="#fc0"/><circle cx="6.2" cy="4" r="2.5" fill="#010066"/><polygon points="${star}" fill="#fc0"/></svg>`, ID: '<svg viewBox="0 0 3 2" preserveAspectRatio="none"><rect width="3" height="1" fill="#ce1126"/><rect y="1" width="3" height="1" fill="#fff"/></svg>' };
const P = [[SUBANG, "PANGKALAN UDARA SUBANG", "17 NOV 2026", 1, 0.7, T.rupanya + 0.3], [SUBANG, "SUBANG", "", 1, T.sejak - 0.7, T.n14, "MY"], [LABUAN, "LABUAN", "", 1, T.sejak + 0.6, T.n14, "MY", 1], [TAWAU, "TAWAU", "", 1, T.sejak + 0.9, T.n14, "MY", 1],
  [LABUAN, "LABUAN", "", 1, T.labuan - 0.3, T.jumlah, "MY"], [TAWAU, "TAWAU", "", 1, T.tawau - 0.3, T.jumlah, "MY"], [SA, "MAHKAMAH SHAH ALAM", "27 NOV 2026", 1, T.peg + 0.4, T.seorang - 0.2],
  [[5.3, 116.9], "SABAH", "", 0, T.sabah, T.tangkap, "MY"], [TARAKAN, "TARAKAN", "DITANGKAP 9 DIS", 1, T.tangkap + 0.2, T.pulang, "ID"],
  [PJ, "SPRM, PUTRAJAYA", "REMAN HINGGA 5 JAN", 1, T.sprm, T.yang], [LABUAN, "PANGKALAN UDARA LABUAN", "PERNAH BERTUGAS DI SINI", 1, T.kejut + 0.7, T.y2020 - 0.15]]
  .map(([p, a, b, red, t0, t1, fl, flip]) => ({ flip, p, red, t0, t1, el: mk(pinW, "pin lpin", `<div class="dot ${red ? "red" : ""}"><div class="ring"></div></div>${fl ? `<div class="flag">${FL[fl]}</div>` : ""}<div style="display:flex;flex-direction:column;align-items:flex-start;gap:6px"><div class="lab">${a}</div>${b ? `<div class="sub ${red ? "red" : ""}">${b}</div>` : ""}</div>`) }));
for (const p of P) p.ring = p.el.querySelector(".ring");

const bagSvg = `<svg width="130" height="154" viewBox="0 0 110 130"><rect x="38" y="4" width="34" height="18" rx="6" fill="none" stroke="#c9d0d8" stroke-width="5"/><rect x="6" y="20" width="98" height="104" rx="12" fill="#1b2029" stroke="#697280" stroke-width="3"/><g class="pk"><rect x="22" y="42" width="66" height="32" rx="4" fill="#ff9a3c"/><rect x="22" y="80" width="66" height="32" rx="4" fill="#ffb86b"/></g></svg>`;
const bags = mk(cw, "pan", `<div class="k">RAMPASAN ASAL · IMBASAN</div><div class="ic" style="gap:18px;margin-top:24px">${Array(5).fill(`<div class="bg">${bagSvg}</div>`).join("")}</div><div id="scan" style="position:absolute;top:80px;width:10px;height:170px;background:#7fdcff;box-shadow:0 0 30px 12px rgba(127,220,255,.7)"></div>`); bags.style.cssText += "left:110px;width:860px;padding:30px 20px 28px;overflow:hidden";
const bagE = [...bags.querySelectorAll(".bg")], pkE = [...bags.querySelectorAll(".pk")], scan = $("scan");

// iceberg: the small red tip is the 96 kg, the mass under the water is the question
const ice = mk(cw, "", `<svg width="1080" height="860" viewBox="0 0 1080 860"><defs><linearGradient id="ib" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3b6f92"/><stop offset="1" stop-color="#0b1b2b"/></linearGradient><linearGradient id="wa" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0c3350" stop-opacity=".82"/><stop offset=".8" stop-color="#051019" stop-opacity=".92"/><stop offset="1" stop-color="#05070b" stop-opacity="0"/></linearGradient><linearGradient id="it" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ff6b7c"/><stop offset="1" stop-color="#c5132b"/></linearGradient></defs>
<rect x="0" y="190" width="1080" height="670" fill="url(#wa)"/><g id="iceB"><path d="M300 190 L190 330 L245 520 L400 690 L545 790 L700 700 L860 500 L900 320 L770 190Z" fill="url(#ib)"/><path d="M300 190 L190 330 L245 520 L430 420 L470 190Z" fill="#6fa9cc" opacity=".38"/><path d="M470 190 L430 420 L560 560 L690 380 L640 190Z" fill="#a6d8f2" opacity=".2"/><path d="M430 420 L400 690 L545 790 L560 560Z" fill="#071320" opacity=".35"/><path d="M690 380 L900 320 L860 500 L700 700Z" fill="#04101b" opacity=".35"/><text x="545" y="590" text-anchor="middle" font-family="Inter" font-weight="800" font-size="330" fill="#fff" id="iceQ">?</text></g>
<g id="iceT"><path d="M390 190 L470 70 L530 105 L580 20 L690 190Z" fill="url(#it)"/><path d="M470 70 L530 105 L500 190 L390 190Z" fill="#ff98a4" opacity=".6"/><path d="M580 20 L560 190 L690 190Z" fill="#7d0817" opacity=".4"/><text x="540" y="172" text-anchor="middle" font-family="Inter" font-weight="800" font-size="50" fill="#fff">96 KG</text></g><path id="iceW" fill="none" stroke="#a5ddf7" stroke-width="5"/></svg>`, "ice");

const cal = mk(cw, "pan", `<div class="m"></div><div class="y"></div><div class="src" style="padding-bottom:24px">MENTERI DALAM NEGERI · 26 NOV 2026</div>`, "cal"), calM = cal.children[0], calY = cal.children[1];
const s21 = mk(cw, "pan", `<div class="k">DIPERCAYAI · SEJAK OGOS 2024</div><div class="big">0</div><div style="font:800 46px Inter">KALI GUNA KEMUDAHAN TUDM</div><div class="src" style="margin-top:16px">Kata Menteri Dalam Negeri · belum diuji di mahkamah</div>`); s21.style.cssText += "left:110px;width:860px;padding:34px 20px 28px";
const two = mk(cw, "", `<div class="pan"><div class="k">LABUAN</div><div class="x">0×</div><div class="d">1.2 TAN<br>RM63 JUTA</div></div><div class="pan"><div class="k">TAWAU</div><div class="x">0×</div><div class="d">1.8 TAN<br>RM93 JUTA</div></div>`, "two");
// 3 tonnes as 31 blocks beside one 96 kg block
const cube = (x, y, c, s = 1) => `<g class="cb" data-x="${x}" data-y="${y}"><path d="M0 -${26 * s} L${44 * s} -${48 * s} L${88 * s} -${26 * s} L${44 * s} -${4 * s}Z" fill="${c[0]}"/><path d="M0 -${26 * s} L${44 * s} -${4 * s} L${44 * s} ${46 * s} L0 ${24 * s}Z" fill="${c[1]}"/><path d="M${88 * s} -${26 * s} L${44 * s} -${4 * s} L${44 * s} ${46 * s} L${88 * s} ${24 * s}Z" fill="${c[2]}"/></g>`;
const cells = []; { let n = 31; for (let lv = 0; n > 0; lv++) for (let r = 0; r < 3 && n > 0; r++) for (let q = 0; q < 4 && n > 0; q++) { cells.push([lv, r, q]); n--; } }
const big = cells.map(([lv, r, q]) => cube(470 + (q - r) * 44, 185 + (q + r) * 22 - lv * 50, ["#eaf6ff", "#9fc4dd", "#6c93ad"])).join("");
const ton = mk(cw, "pan", `<div class="k">JUMLAH ANGGARAN · SYABU</div><div class="big" style="font-size:180px;margin-top:6px"><span>0</span> TAN</div><svg width="832" height="400" viewBox="0 0 832 400">${cube(110, 300, ["#ff8a98", "#ff2d46", "#a80f24"])}${big}<text x="154" y="388" text-anchor="middle" font-family="Inter" font-weight="800" font-size="34" fill="#fff">96 KG</text><text x="560" y="388" text-anchor="middle" font-family="Inter" font-weight="800" font-size="34" fill="#fff" id="tonL">≈ 31 KALI GANDA</text></svg><div class="u" style="margin-top:14px">BERNILAI <span style="color:#ff2d46">RM0 JUTA</span></div>`, "ton");
const cbs = [...ton.querySelectorAll(".cb")], tonN = ton.querySelector(".big span"), tonR = ton.querySelector(".u span");
const person = (c, s = 1) => `<svg class="pp" width="${66 * s}" height="${87 * s}" viewBox="0 0 44 58"><circle cx="22" cy="14" r="11" fill="${c}"/><path d="M2 58 Q2 30 22 30 Q42 30 42 58Z" fill="${c}"/></svg>`;
const grp = (n, c, l) => `<div><div class="ic">${Array(n).fill(person(c)).join("")}</div><div class="gl" style="color:${c}">${l}</div></div>`;
const court = mk(cw, "pan", `<div class="k">KES RAMPASAN SUBANG · 96.2 KG</div><div class="row">${grp(3, "#ff4a60", "3 PEGAWAI TUDM")}${grp(3, "#b6bfc8", "3 ORANG AWAM")}</div><div class="src">Tiada pengakuan direkod · sebutan semula 23 Feb 2027</div>`, "court");
const gavel = mk(cw, "", `<svg width="460" height="330" viewBox="0 0 460 330"><defs><linearGradient id="wd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c98a52"/><stop offset=".5" stop-color="#8a4f27"/><stop offset="1" stop-color="#4f2a12"/></linearGradient></defs><rect x="60" y="282" width="210" height="34" rx="10" fill="url(#wd)"/><rect x="82" y="262" width="166" height="24" rx="8" fill="url(#wd)"/><g id="gv"><rect x="200" y="186" width="250" height="24" rx="12" fill="url(#wd)"/><rect x="105" y="138" width="120" height="120" rx="12" fill="url(#wd)"/><rect x="95" y="132" width="140" height="20" rx="8" fill="#e0a86c"/><rect x="95" y="242" width="140" height="20" rx="8" fill="#e0a86c"/></g></svg>`), gv = $("gv");
const didakwa = mk(cw, "stamp", "DIDAKWA"); didakwa.style.fontSize = "84px";
const sil = (c, q) => `<svg width="170" height="190" viewBox="0 0 44 50"><circle cx="22" cy="14" r="11" fill="${c}"/><path d="M2 50 Q2 29 22 29 Q42 29 42 50Z" fill="${c}"/>${q ? '<text x="22" y="19" text-anchor="middle" font-family="Inter" font-weight="800" font-size="15" fill="#ff2d46">?</text>' : ""}</svg>`;
const sus = mk(cw, "", `<div class="pan">${sil("#b6bfc8")}<div class="t">SUSPEK UTAMA</div><div class="s">ahli perniagaan, Sabah</div><div class="v">…</div></div><div class="pan" style="position:relative;overflow:hidden"><svg style="position:absolute;left:0;top:0" width="438" height="250" viewBox="0 0 438 250"><g id="cross" fill="none" stroke="#ff2d46" stroke-width="5"><circle r="66"/><path d="M-92 0H-40M40 0H92M0 -92V-40M0 40V92"/></g></svg>${sil("#39414d", 1)}<div class="t">KETUA SINDIKET</div><div class="s">menurut polis</div><div class="v">…</div></div>`, "sus");
const [su1, su2] = sus.children, sv1 = su1.querySelector(".v"), sv2 = su2.querySelector(".v");
const sprm = mk(cw, "pan", `<div class="k">DITAHAN SPRM · UNTUK SIASATAN</div><div class="row">${grp(2, "#ffce00", "2 LEFTENAN KOLONEL")}${grp(1, "#ff4a60", "1 MEJAR")}</div><div class="src">Belum didakwa · Seksyen 17 Akta SPRM 2009</div>`, "sprm");
const bribe = mk(cw, "pan", `<div class="k">DISYAKI TERIMA RASUAH</div><svg width="820" height="250" viewBox="0 0 820 250"><g transform="translate(60,40)">${sil("#39414d")}</g><g transform="translate(590,40)">${sil("#ffce00")}</g><path d="M240 150H580" stroke="#4a525d" stroke-width="5" stroke-dasharray="14 12"/><g id="env"><rect x="-75" y="-46" width="150" height="92" rx="8" fill="#e9dcc0"/><rect x="-60" y="-66" width="120" height="40" fill="#63b27a"/><rect x="-52" y="-58" width="104" height="30" fill="none" stroke="#2c6e42" stroke-width="3"/><path d="M-75 -46 L0 14 L75 -46 V46 H-75Z" fill="#f4ead3" stroke="#c9b88f" stroke-width="3"/></g></svg><div class="ic" style="justify-content:space-between;padding:0 30px;font:800 30px Inter"><span>SINDIKET</span><span style="color:#ffce00">PEGAWAI</span></div>`); bribe.style.cssText += "left:110px;width:860px;padding:28px 20px 26px"; const env = $("env");
const X = (y) => ((y - 2020) / 7) * 100;
const tl = mk(cw, "pan", `<div class="k">DUA TEMPOH YANG DISIASAT</div><div class="ax"><div class="bar" style="left:${X(2024.6)}%;width:${X(2026.9) - X(2024.6)}%;top:130px;background:#ffce00;color:#111"><span>21 KALI</span></div><div class="bar" style="left:0;width:${X(2023)}%;top:10px;background:#ff2d46"><span>SEORANG PEGAWAI</span></div><svg style="position:absolute;inset:0;overflow:visible" width="860" height="330"><g id="gap" stroke="#fff" stroke-width="5" fill="none"><path d="M${8.6 * X(2024.6)} 178 H${8.6 * X(2020) + 24}"/><path d="M${8.6 * X(2020) + 46} 156 l-26 22 l26 22"/></g></svg>${[2020, 2021, 2022, 2023, 2024, 2025, 2026].map((y) => `<div class="yr" style="left:${X(y + 0.5)}%">${y}</div>`).join("")}</div><div class="src" style="margin-top:22px">Bar merah: siasatan rasuah SPRM · Bar kuning: dakwaan polis</div>`, "tl");
const [bY, bR] = tl.querySelectorAll(".bar"), yrs = [...tl.querySelectorAll(".yr")], gap = $("gap"), roll = mk(cw, "", "2026", "roll");
const lebih = mk(cw, "stamp", "LEBIH AWAL"); lebih.style.cssText += "font-size:64px;color:#fff;border-color:#fff;background:#ff2d46";
const scales = mk(cw, "", `<svg width="620" height="480" viewBox="0 0 620 480"><g fill="none" stroke="#e7c27a" stroke-width="12" stroke-linecap="round"><path d="M310 60V420M220 430H400"/><g id="beam"><path d="M110 90H510"/><g class="ps"><path d="M110 90L50 260M110 90L170 260" stroke-width="5"/><path d="M36 260A74 60 0 0 0 184 260Z" fill="#b98d3e"/></g><g class="ps"><path d="M510 90L450 260M510 90L570 260" stroke-width="5"/><path d="M436 260A74 60 0 0 0 584 260Z" fill="#b98d3e"/></g></g></g><circle cx="310" cy="58" r="20" fill="#ffe2a6"/></svg>`), beam = $("beam"), pans = [...scales.querySelectorAll(".ps")];
const belum = mk(cw, "stamp", "BELUM ADA YANG<br>DISABITKAN BERSALAH"); belum.style.cssText += "font-size:64px;text-align:center";
const q = mk(cw, "", `<div>MACAM MANA</div><b>BOLEH<br>TERLEPAS?</b>`, "q");
const bubs = [["Ada orang dalam?", 90, 830], ["Saringan tak cukup ketat?", 380, 950], ["Korang rasa macam mana?", 130, 1070]].map(([s, x, y]) => { const e = mk(cw, "bub", `<i>contoh komen</i>${s}`); e.style.left = x + "px"; e.style.top = y + "px"; return e; });
const kom = mk(cw, "", "KOMEN ↓", "kom");
const card = (o, d, h, f) => mk(cw, "card", `<div class="hd"><b>${o}</b><i>${d}</i></div><div class="bd">${h}<div class="ft">${f}</div></div>`);
const c1 = card("UTUSANMELAYUPLUS", "26 NOV 2026", `<mark>3 tan syabu RM156 juta</mark> diseludup melalui kemudahan TUDM di Sabah - Saifuddin`, "Tajuk asal · utusanmelayuplus.com");
const c2 = card("SINAR HARIAN", "31 DIS 2026", `Seludup dadah guna aset tentera: <mark>Leftenan Kolonel TUDM direman</mark> enam hari`, "Tajuk asal · sinarharian.com.my");

// ---------------- helpers ----------------
function show(el, t, a, b, top, disp = "block", fi = 0.3, fo = 0.22) {
  const k = win(t, a, b, fi, fo); if (k <= 0) { el.style.display = "none"; return 0; }
  el.style.display = disp; el.style.opacity = k; const e = back((t - a) / 0.42); el.style.top = top + 70 * (1 - e) + "px"; el.style.transform = `scale(${0.94 + 0.06 * e})`; return k;
}
const slam = (el, t, a, b, top, rot = -6) => { const k = win(t, a, b, 0.05, 0.22); el.style.display = k > 0 ? "block" : "none"; if (k <= 0) return; el.style.opacity = k; el.style.top = top + "px"; el.style.transform = `rotate(${rot}deg) scale(${1.9 - 0.9 * eout((t - a) / 0.2)})`; };
const pop = (els, t, a, st) => els.forEach((e, i) => { const u = clamp((t - a - i * st) / 0.25); e.style.opacity = u > 0 ? 1 : 0; e.style.transform = `scale(${Math.max(0, back(u))})`; });
const centre = (el) => { el.style.left = "0"; el.style.right = "0"; el.style.width = "fit-content"; el.style.margin = "0 auto"; };
[didakwa, lebih, belum].forEach(centre); kom.style.left = "330px";

const fx = $("fx").getContext("2d");
let seed = 5; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647; const DUST = Array.from({ length: 46 }, () => [rnd() * W, rnd() * H, 1 + rnd() * 2.6, 8 + rnd() * 20, rnd() * 6.28]);
// 21 launches; 14 to Labuan, 7 to Tawau, last one lands on the spoken "21"
const FLY = Array.from({ length: 21 }, (_, i) => ({ t0: T.kemudahan + 0.1 + i * ((T.n21 - T.kemudahan - 1.15) / 20), to: i % 3 === 2 ? TAWAU : LABUAN, d: 1.05 }));
function arcPts(a, b, lift) { const A = g.project(...a), B = g.project(...b), d = Math.hypot(B.x - A.x, B.y - A.y), C = { x: (A.x + B.x) / 2, y: (A.y + B.y) / 2 - d * lift }; return (u) => ({ x: (1 - u) ** 2 * A.x + 2 * (1 - u) * u * C.x + u * u * B.x, y: (1 - u) ** 2 * A.y + 2 * (1 - u) * u * C.y + u * u * B.y }); }
function trail(f, u0, u1, al, col = "255,106,42", w = 9) { const n = 36; fx.lineCap = "round"; for (const [lw, a, c] of [[w * 1.9, 0.22, col], [w * 0.45, 1, "255,226,180"]]) { fx.lineWidth = lw; for (let i = 0; i < n; i++) { const p = f(lerp(u0, u1, i / n)), r = f(lerp(u0, u1, (i + 1) / n)); fx.strokeStyle = `rgba(${c},${a * al * (0.25 + (0.75 * i) / n)})`; fx.beginPath(); fx.moveTo(p.x, p.y); fx.lineTo(r.x, r.y); fx.stroke(); } } }
function plane(f, u, s, al = 1) { const p = f(u), r = f(Math.min(1, u + 0.02)), l = f(Math.max(0, u - 0.02)); fx.save(); fx.globalAlpha = al; fx.translate(p.x, p.y); fx.rotate(Math.atan2(r.y - l.y, r.x - l.x)); fx.scale(s, s); fx.shadowColor = "#ffb060"; fx.shadowBlur = 18; fx.fillStyle = "#fff"; fx.beginPath(); fx.moveTo(24, 0); fx.quadraticCurveTo(20, -5, 10, -5); fx.lineTo(4, -5); fx.lineTo(-3, -27); fx.lineTo(-9, -27); fx.lineTo(-6, -5); fx.lineTo(-18, -4); fx.lineTo(-23, -12); fx.lineTo(-27, -12); fx.lineTo(-25, 0); fx.lineTo(-27, 12); fx.lineTo(-23, 12); fx.lineTo(-18, 4); fx.lineTo(-6, 5); fx.lineTo(-9, 27); fx.lineTo(-3, 27); fx.lineTo(4, 5); fx.lineTo(10, 5); fx.quadraticCurveTo(20, 5, 24, 0); fx.fill(); fx.restore(); }
function shock(x, y, t, a, R = 520, col = "255,45,70") { const u = (t - a) / 0.7; if (u < 0 || u > 1) return; fx.strokeStyle = `rgba(${col},${0.8 * (1 - u)})`; fx.lineWidth = 14 * (1 - u) + 1; fx.beginPath(); fx.arc(x, y, R * eout(u), 0, 7); fx.stroke(); }
const capEl = $("cap"), spans = CAPS.map((c) => c.w.map((w, i) => { const s = document.createElement("span"); s.textContent = w.t + (i < c.w.length - 1 ? " " : ""); return s; }));
const MON = ["JAN", "FEB", "MAC", "APR", "MEI", "JUN", "JUL", "OGOS", "SEP", "OKT", "NOV", "DIS"], tint = $("tint"), hook = $("hook"), root = $("root");
const anno = mk(pinW, "ztag", "LALUAN & PESAWAT: ILUSTRASI"); anno.style.fontSize = "23px"; anno.style.padding = "8px 12px";

function renderAt(t) {
  g.setView(cam(t));
  myG.mesh.material.opacity = Math.max(win(t, T.hujung - 0.3, T.labuan, 0.6, 0.4), win(t, T.tapi, T.dan, 0.5, 0.4), win(t, T.siasatan, DURATION, 0.6)) * (0.8 + 0.2 * Math.sin(t * 3));
  idG.mesh.material.opacity = win(t, T.tangkap, T.tapi, 0.5, 0.5);
  g.render();
  // shake
  let sh = 0; for (const a of [T.k96, T.hujung, T.didakwa, T.diburu, T.y2020, T.sabit, T.lepas]) { const x = t - a; if (x > 0 && x < 0.4) sh = Math.max(sh, 1 - x / 0.4); }
  $("world").style.transform = sh ? `translate(${Math.sin(t * 91) * 12 * sh}px,${Math.cos(t * 77) * 12 * sh}px) scale(1.02)` : "none";
  $("dim").style.opacity = Math.max(0.42 * win(t, T.jumlah, T.peg - 0.3), 0.3 * win(t, T.kejut + 1.6, T.siasatan), 0.5 * win(t, T.siasatan, T.end_vo), 0.3 * win(t, T.sejak - 0.4, T.kemudahan - 0.2));

  // ---- fx canvas ----
  fx.clearRect(0, 0, W, H);
  for (const [x, y, r, v, ph] of DUST) { const yy = (((y - t * v) % H) + H) % H; fx.fillStyle = `rgba(255,190,150,${0.13 + 0.1 * Math.sin(t * 2 + ph)})`; fx.beginPath(); fx.arc(x + 16 * Math.sin(t * 0.6 + ph), yy, r, 0, 7); fx.fill(); }
  const aL = arcPts(SUBANG, LABUAN, 0.34), aT = arcPts(SUBANG, TAWAU, 0.5), arcA = win(t, T.kemudahan - 0.3, T.labuan - 0.9, 0.4, 0.4);
  if (arcA > 0) {
    for (const f of [aL, aT]) { fx.setLineDash([4, 14]); fx.lineDashOffset = -t * 40; fx.strokeStyle = `rgba(255,255,255,${0.35 * arcA})`; fx.lineWidth = 3; fx.beginPath(); for (let i = 0; i <= 40; i++) { const p = f(i / 40); i ? fx.lineTo(p.x, p.y) : fx.moveTo(p.x, p.y); } fx.stroke(); fx.setLineDash([]); }
    for (const F of FLY) { const u = (t - F.t0) / F.d; if (u < 0) continue; const f = F.to === LABUAN ? aL : aT; if (u <= 1) { trail(f, Math.max(0, u - 0.4), u, arcA); plane(f, u, 1.15, arcA); } else { const B = f(1), r = (u - 1) * F.d; if (r < 0.5) { fx.strokeStyle = `rgba(255,120,60,${(1 - r / 0.5) * arcA})`; fx.lineWidth = 5; fx.beginPath(); fx.arc(B.x, B.y, 12 + 70 * eout(r / 0.5), 0, 7); fx.stroke(); } } }
  }
  const home = (t - T.pulang - 0.1) / 1.5; if (home > 0 && t < T.diburu) { const f = arcPts(TARAKAN, SUBANG, 0.3), u = ease(clamp(home)), al = 1 - clamp((t - T.ketua) / 0.5); trail(f, Math.max(0, u - 0.6), u, al, "90,190,255"); if (home < 1.25) plane(f, Math.min(u, 0.999), 1.6, al); }
  // radar sweep while the head of the syndicate is still hunted
  const ra = win(t, T.ketua, T.dan - 0.1, 0.3, 0.3); if (ra > 0) { const cx = 540, cy = 560, an = t * 2.6; for (const r of [130, 250, 370]) { fx.strokeStyle = `rgba(255,60,80,${0.35 * ra})`; fx.lineWidth = 3; fx.beginPath(); fx.arc(cx, cy, r, 0, 7); fx.stroke(); } const gr = fx.createConicGradient(an, cx, cy); gr.addColorStop(0, "rgba(255,45,70,0)"); gr.addColorStop(0.8, "rgba(255,45,70,0)"); gr.addColorStop(1, `rgba(255,45,70,${0.55 * ra})`); fx.fillStyle = gr; fx.beginPath(); fx.arc(cx, cy, 370, 0, 7); fx.fill(); }
  shock(540, 430, t, T.k96 + 0.1, 760); shock(540, 1300, t, T.tan, 900); shock(540, 560, t, T.didakwa, 760); shock(540, 560, t, T.diburu, 760); shock(540, 420, t, T.y2022 - 0.4, 800); shock(540, 560, t, T.lepas, 900);

  // ---- pins ----
  for (const p of P) { const k = win(t, p.t0, p.t1, 0.2, 0.2), s = k > 0 && g.project(...p.p); if (!s || !s.visible) { p.el.style.display = "none"; continue; }
    p.el.style.display = "flex"; p.el.style.opacity = k; p.el.style.transform = "none"; const flip = !!p.flip;
    p.el.style.flexDirection = flip ? "row-reverse" : "row"; p.el.style.left = s.x + "px"; p.el.style.top = s.y + "px"; const z = 0.6 + 0.4 * back((t - p.t0) / 0.3);
    p.el.style.transformOrigin = flip ? "calc(100% - 14px) 50%" : "14px 50%"; p.el.style.transform = `translate(${flip ? "calc(-100% + 14px)" : "-14px"},-50%) scale(${z})`; const u = (t * 0.9) % 1; p.ring.style.transform = `scale(${1 + 2.6 * u})`; p.ring.style.opacity = p.red ? 1 - u : 0; }
  if (arcA > 0) { const s = aT(0.5); anno.style.display = "block"; anno.style.opacity = arcA; anno.style.left = "540px"; anno.style.top = s.y - 70 + "px"; } else anno.style.display = "none";

  // ---- hook + iceberg ----
  const hk = win(t, -1, T.sejak - 0.95, 0.15, 0.3); hook.style.display = hk > 0 ? "block" : "none"; hook.style.opacity = hk; const [hp, hb, hc] = hook.children;
  hp.style.transform = `translateY(${-50 * (1 - back((t + 0.1) / 0.3))}px)`; hb.style.opacity = clamp((t - T.k96 + 0.05) / 0.08); hb.style.transform = `scale(${2 - eout((t - T.k96 + 0.05) / 0.24)})`; hc.style.opacity = clamp((t - T.cuma) / 0.08); hc.style.transform = `scale(${1.5 - 0.5 * eout((t - T.cuma) / 0.25)})`;
  if (show(bags, t, 1.15, T.rupanya, 1050) > 0) { pop(bagE, t, 1.2, 0.08); const su = clamp((t - 1.9) / 1.0); scan.style.display = su > 0 && su < 1 ? "block" : "none"; scan.style.left = su * 850 + "px"; pkE.forEach((e, i) => (e.style.opacity = su * 860 > 130 + i * 148 ? 0.88 + 0.12 * Math.sin(t * 9 + i) : 0)); }
  const ik = win(t, T.rupanya + 0.1, T.sejak - 0.95, 0.35, 0.3); ice.style.display = ik > 0 ? "block" : "none";
  if (ik > 0) { ice.style.opacity = ik; const bob = Math.sin(t * 2) * 7, rv = ease(clamp((t - T.cuma + 0.35) / 0.9)); $("iceT").setAttribute("transform", `translate(0,${bob + 140 * (1 - back((t - T.rupanya - 0.1) / 0.5))})`); $("iceB").setAttribute("transform", `translate(545,${190 + bob}) scale(${0.35 + 0.65 * rv}) translate(-545,-190)`); $("iceB").setAttribute("opacity", rv); $("iceQ").setAttribute("opacity", clamp((t - T.hujung) / 0.2) * (0.8 + 0.2 * Math.sin(t * 8)));
    let d = "M0 190"; for (let x = 0; x <= 1080; x += 30) d += ` L${x} ${190 + 6 * Math.sin(x / 60 + t * 3)}`; $("iceW").setAttribute("d", d); }

  // ---- calendar rewinds Nov 2026 -> Ogos 2024 ----
  if (show(cal, t, T.sejak - 0.75, T.kemudahan - 0.27, 860) > 0) { const m = Math.round(lerp(2026 * 12 + 10, 2024 * 12 + 7, ease(clamp((t - T.sejak + 0.5) / (T.ogos - T.sejak + 0.75))))); calM.textContent = MON[m % 12]; calY.textContent = Math.floor(m / 12); const done = clamp((t - T.ogos - 0.25) / 0.2); calY.style.transform = `scale(${1 + 0.12 * Math.sin(Math.PI * done)})`; }
  if (show(s21, t, T.kemudahan - 0.05, T.n14 - 0.05, 930) > 0) { const n = FLY.filter((f) => t >= f.t0 + f.d).length, e = s21.children[1]; e.textContent = n; const hit = eout((t - T.n21) / 0.3); e.style.transform = `scale(${t > T.n21 ? 1.35 - 0.25 * hit : 1})`; }
  if (show(two, t, T.n14 - 0.05, T.jumlah, 960, "flex") > 0) for (const [i, a, n] of [[0, T.n14, 14], [1, T.n7, 7]]) { const e = two.children[i], u = clamp((t - a) / 0.25); e.style.opacity = u; e.style.transform = `translateY(${80 * (1 - back((t - a) / 0.4))}px)`; e.children[1].textContent = Math.round(n * eout((t - a) / 0.6)) + "×"; }

  // ---- 3 tonnes ----
  if (show(ton, t, T.jumlah, T.peg - 0.15, 290) > 0) { cbs.forEach((c, i) => { const a = i ? T.kira - 0.1 + (i - 1) * 0.045 : T.jumlah + 0.25, u = clamp((t - a) / 0.3), y = +c.dataset.y - 260 * (1 - u * u); c.setAttribute("transform", `translate(${c.dataset.x},${y})`); c.setAttribute("opacity", u > 0 ? 1 : 0); });
    tonN.textContent = t < T.kira ? "?" : (3 * eout((t - T.kira) / (T.tan - T.kira))).toFixed(t >= T.tan ? 0 : 1); $("tonL").setAttribute("opacity", clamp((t - T.tan - 0.4) / 0.3)); const u = eout((t - T.nilai - 0.1) / 1.1); tonR.textContent = `RM${Math.round(156 * u)} JUTA`; tonR.parentNode.style.opacity = clamp((t - T.nilai) / 0.2); }
  show(c1, t, T.nilai - 0.1, T.peg - 0.15, 1135);

  // ---- court ----
  if (show(court, t, T.peg, T.seorang - 0.1, 1030) > 0) { const pp = [...court.querySelectorAll(".pp")], gl = court.querySelectorAll(".gl"); pop(pp.slice(0, 3), t, T.peg + 0.1, 0.12); pop(pp.slice(3), t, T.awam - 0.55, 0.12); gl[0].style.opacity = clamp((t - T.peg - 0.2) / 0.2); gl[1].style.opacity = clamp((t - T.awam + 0.4) / 0.2); }
  if (show(gavel, t, T.awam - 0.1, T.seorang - 0.1, 660) > 0) { gavel.style.left = "330px"; const x = t - T.didakwa, a = x < -0.12 ? lerp(0, 42, ease(clamp((x + 0.7) / 0.5))) : x < 0 ? lerp(42, 0, (x + 0.12) / 0.12) : 9 * Math.exp(-x * 7) * Math.abs(Math.sin(x * 14)); gv.setAttribute("transform", `rotate(${a} 440 200)`); }
  slam(didakwa, t, T.didakwa, T.seorang - 0.1, 320);

  // ---- suspects ----
  if (show(sus, t, T.seorang + 0.2, T.dan - 0.05, 905, "flex") > 0) { const got = t >= T.tangkap, home2 = t >= T.pulang; sv1.textContent = home2 ? "DIBAWA PULANG" : got ? "DITANGKAP" : "DISYAKI"; sv1.style.background = got ? (home2 ? "#1d6fd1" : "#ff2d46") : "#2a2f38"; const p1 = t - (home2 ? T.pulang : T.tangkap); sv1.style.transform = `scale(${p1 > 0 && p1 < 0.3 ? 1.25 - 0.25 * eout(p1 / 0.3) : 1})`; su1.style.opacity = t > T.ketua ? 0.5 : 1;
    const u = clamp((t - T.tapi) / 0.3); su2.style.opacity = u; su2.style.transform = `translateX(${120 * (1 - back((t - T.tapi) / 0.4))}px)`; const h = t >= T.diburu; sv2.textContent = h ? "MASIH DIBURU" : "…"; sv2.style.background = h && Math.sin((t - T.diburu) * 11) > -0.4 ? "#ff2d46" : "#3a1118"; su2.style.borderColor = h ? "#ff2d46" : "rgba(255,255,255,.09)"; $("cross").setAttribute("transform", `translate(${219 + 90 * Math.sin(t * 2.3) * (h ? 0.1 : 1)},${100 + 40 * Math.cos(t * 1.9) * (h ? 0.1 : 1)}) rotate(${t * 40})`); }

  // ---- SPRM ----
  if (show(sprm, t, T.tiga - 0.15, T.terima - 0.1, 760) > 0) { const pp = [...sprm.querySelectorAll(".pp")], gl = sprm.querySelectorAll(".gl"); pop(pp, t, T.tiga, 0.15); gl[0].style.opacity = clamp((t - T.dua) / 0.2); gl[1].style.opacity = clamp((t - T.mejar + 0.4) / 0.2); pp.forEach((e, i) => { const a = i < 2 ? T.dua : T.mejar; const x = t - a; if (x > 0 && x < 0.4) e.style.transform = `translateY(${-20 * Math.sin((Math.PI * x) / 0.4)}px)`; }); }
  show(c2, t, T.tiga + 0.5, T.yang - 0.1, 1140);
  for (const m of c2.querySelectorAll("mark")) m.style.backgroundSize = `${100 * clamp((t - T.dua) / 0.8)}% 100%`; for (const m of c1.querySelectorAll("mark")) m.style.backgroundSize = `${100 * clamp((t - T.rm + 0.2) / 0.8)}% 100%`;
  if (show(bribe, t, T.terima - 0.1, T.yang - 0.1, 740) > 0) { const u = ease(clamp((t - T.terima) / 0.9)); env.setAttribute("transform", `translate(${lerp(250, 570, u)},${140 - 46 * Math.sin(Math.PI * u)}) rotate(${-9 * Math.sin(Math.PI * u)})`); }

  // ---- twist ----
  const rk = win(t, T.kejut + 0.2, T.siasatan - 0.1, 0.25, 0.25); roll.style.display = rk > 0 ? "block" : "none";
  if (rk > 0) { roll.style.opacity = rk; const v = t < T.y2022 - 0.5 ? Math.round(lerp(2026, 2020, ease(clamp((t - T.kejut - 0.5) / (T.y2020 - T.kejut - 0.4))))) : null; roll.textContent = v ?? "2020–22"; roll.style.fontSize = v ? "300px" : "220px"; roll.style.color = v === 2020 || !v ? "#ff2d46" : "#fff"; const x = t - T.y2020; roll.style.transform = `scale(${x > 0 && x < 0.35 ? 1.3 - 0.3 * eout(x / 0.35) : 1})`; }
  if (show(tl, t, T.kejut + 0.1, T.siasatan - 0.1, 830) > 0) { bY.style.width = (X(2026.9) - X(2024.6)) * eout((t - T.kejut - 0.3) / 0.5) + "%"; bR.style.width = X(2023) * clamp((t - T.y2020) / (T.y2022 - T.y2020)) + "%"; bR.firstChild.style.opacity = clamp((t - T.y2022 + 0.35) / 0.25); bR.firstChild.style.flex = "none"; gap.setAttribute("opacity", win(t, T.itu, T.siasatan, 0.25)); bY.style.transform = `scale(${1 + 0.08 * Math.max(0, Math.sin((t - T.n21b) * 9)) * win(t, T.n21b, T.siasatan - 0.3, 0.1)})`; yrs.forEach((e, i) => { const on = i < 3 && t >= T.y2020 + ((T.y2022 - T.y2020) * i) / 3; e.style.color = on ? "#ff2d46" : i >= 4 ? "#ffce00" : "#9aa3ad"; }); }
  slam(lebih, t, T.awal, T.siasatan - 0.1, 650, -5);

  // ---- close ----
  if (show(scales, t, T.siasatan, T.tapi2 - 0.05, 330) > 0) { scales.style.left = "230px"; const a = 9 * Math.sin((t - T.siasatan) * 2.4); beam.setAttribute("transform", `rotate(${a} 310 90)`); pans[0].setAttribute("transform", `rotate(${-a} 110 90)`); pans[1].setAttribute("transform", `rotate(${-a} 510 90)`); }
  slam(belum, t, T.belum, T.tapi2 - 0.05, 940, -4);
  const qk = win(t, T.tapi2, T.end_vo + 0.3, 0.2, 0.3); q.style.display = qk > 0 ? "block" : "none"; if (qk > 0) { q.style.opacity = qk; q.children[0].style.opacity = clamp((t - T.macam + 0.05) / 0.1); q.children[0].style.transform = `scale(${1.5 - 0.5 * eout((t - T.macam + 0.05) / 0.25)})`; q.children[1].style.opacity = clamp((t - T.lepas + 0.3) / 0.1); q.children[1].style.transform = `scale(${1.6 - 0.6 * eout((t - T.lepas + 0.3) / 0.25)})`; }
  bubs.forEach((e, i) => { const a = T.tapi2 + 0.3 + i * 0.55, k = win(t, a, T.end_vo + 0.3, 0.15, 0.3); e.style.display = k > 0 ? "block" : "none"; e.style.opacity = k; e.style.transform = `translateY(${Math.sin(t * 2 + i) * 6}px) scale(${back((t - a) / 0.35)})`; });
  { const k = win(t, T.komen - 0.1, T.end_vo + 0.3, 0.15, 0.3); kom.style.display = k > 0 ? "block" : "none"; kom.style.opacity = k; kom.style.transform = `scale(${back((t - T.komen + 0.1) / 0.35) * (1 + 0.05 * Math.sin(t * 9))})`; }

  // ---- captions ----
  let ci = -1; for (let i = 0; i < CAPS.length; i++) if (t >= CAPS[i].a && t < CAPS[i].b) ci = i;
  capEl.style.display = ci < 0 || t > T.end_vo + 0.35 ? "none" : "block";
  if (ci >= 0) { if (capEl.dataset.i != ci) { capEl.replaceChildren(...spans[ci]); capEl.dataset.i = ci; } CAPS[ci].w.forEach((w, j) => (spans[ci][j].style.color = t >= w.at - 0.03 ? (w.k ? "#ff4257" : "#fff") : "rgba(255,255,255,.4)")); }
  tint.style.opacity = Math.max(...[[T.k96, 0.7], [T.hujung, 0.5], [T.n21, 0.45], [T.tan, 0.4], [T.didakwa, 0.6], [T.rasuah, 0.5], [T.sabit, 0.4], [T.lepas, 0.6]].map(([a, v]) => v * win(t, a, a + 0.3, 0.05, 0.6)), 0.5 * win(t, T.diburu, T.dan, 0.1, 0.3) * (0.7 + 0.3 * Math.sin(t * 11)), 0.6 * win(t, T.y2020, T.itu, 0.1, 0.5));
  $("flash").style.opacity = Math.max(0, ...[[T.k96, 0.35], [T.sprm - 0.1, 0.3], [T.y2020, 0.3]].map(([a, v]) => (t >= a && t < a + 0.25 ? v * (1 - (t - a) / 0.25) : 0)));
  const ot = T.end_vo + 0.35, ok = win(t, ot, DURATION + 1, 0.3, 0.1), o = $("outro"); o.style.display = ok > 0 ? "block" : "none"; o.style.opacity = ok; o.firstElementChild.style.transform = `translateY(${40 * (1 - eout((t - ot) / 0.5))}px)`;
  for (const [id, a, s] of [["fbtn", 1.1, ["Follow", "Following"]], ["sbtn", 1.6, ["Subscribe", "Subscribed"]]]) { const on = t > ot + a; $(id).textContent = s[+on]; $(id).style.background = on ? "#2a2f38" : "#ff2d46"; }
  $("fade").style.opacity = clamp((t - (DURATION - 0.4)) / 0.35);
}
window.__renderAt = renderAt; window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
window.__timelines = window.__timelines || {}; const gt = gsap.timeline({ paused: true }); gt.to({}, { duration: DURATION }, 0); window.__timelines["main"] = gt;
renderAt(0); window.__resolveWorld ? window.__resolveWorld() : resolveWorld();
