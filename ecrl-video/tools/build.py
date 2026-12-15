#!/usr/bin/env python3
"""Build index.html + compositions/*.html for ecrl-video ("RM50 Bilion, Pintu Tak Buka"), MERAH BIRU look
+ ECRL route map + a 2D character scene. Builder pattern from siasatan-video/tools/build.py.
Beat times come from the transcript with T("phrase").
"""
import json, os, re, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO_LEN = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                               os.path.join(ROOT, "assets", "voiceover.mp3")], capture_output=True, text=True).stdout)
TOTAL = round(VO_LEN + 2.4, 2)

# ------------------------------------------------------------------ transcript + word lookup
words = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
words = words.get("words", words) if isinstance(words, dict) else words
RAW0 = [dict(text=w["text"].strip(), start=w["start"], end=w["end"]) for w in words if w["text"].strip()]
MERGE = {("di", "siasat"): "disiasat", ("kota", "baru"): "Kota Bharu"}
FIX = {"Isnain": "Isnin", "Tengganu": "Terengganu", "bag": "beg", "coach": "koc", "jadikan": "jadi kat",
       "MRL,": "MRL?", "Punca,": "Punca?", "9.54": "9.54", "12.20,": "12.20,"}
RAW, i = [], 0
while i < len(RAW0):
    w = RAW0[i]; nx = RAW0[i + 1] if i + 1 < len(RAW0) else None
    key = (w["text"].lower().strip(",.?"), re.sub(r"[,.?!]", "", nx["text"].lower())) if nx else None
    if key in MERGE:
        tail = re.sub(r"^[^,.?!]*", "", nx["text"])
        RAW.append(dict(text=MERGE[key] + tail, start=w["start"], end=nx["end"])); i += 2; continue
    t = w["text"]
    t = FIX.get(t, t)
    for a, b in FIX.items():
        if a[-1] not in ",.?": t = re.sub(rf"\b{re.escape(a)}\b", b, t)
    RAW.append(dict(text=t, start=w["start"], end=w["end"])); i += 1
RAW[0]["text"] = RAW[0]["text"].capitalize()
for k, w in enumerate(RAW):
    if w["text"] == "bilion" and k + 1 < len(RAW) and RAW[k + 1]["text"] == "dan": w["text"] = "bilion…"
    if w["text"] == "asas": w["text"] = "asas,"
    if w["text"] == "pintu" and k > 0 and RAW[k - 1]["text"] == "buka": w["text"] = "pintu,"
    if k > 0 and re.search(r"[.?!]$", RAW[k - 1]["text"]): w["text"] = w["text"][:1].upper() + w["text"][1:]
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
TOK = [norm(w["text"]) for w in RAW]
def T(phrase, after=0.0, end=False):
    ps = [norm(p) for p in phrase.split()]
    for i in range(len(TOK) - len(ps) + 1):
        if RAW[i]["start"] + 1e-6 < after: continue
        if all(TOK[i + k].startswith(p) for k, p in enumerate(ps)):
            return RAW[i + len(ps) - 1]["end"] if end else RAW[i]["start"]
    raise SystemExit(f"phrase not found: {phrase!r} after {after}")

C_PINTU = T("tapi baru") - 0.1
C_PETA = T("isnin") - 0.1
C_WATAK = T("bayangkan") - 0.1
C_JAUH = T("lebih sejam") - 0.1
C_TIKET = T("stesen yang") - 0.1
C_MRL = T("jawapan") - 0.1
C_BALIK = T("lepas tu") - 0.1
C_PUNCA = T("punca") - 0.1
C_GAGAL = T("lima", after=C_PUNCA) - 0.1
C_PILIH = T("kalau") - 0.1
CUTS = [0.0, C_PINTU, C_PETA, C_WATAK, C_JAUH, C_TIKET, C_MRL, C_BALIK, C_PUNCA, C_GAGAL, C_PILIH, TOTAL]
IDS = ["hook", "pintu", "peta", "watak", "jauh", "tiket", "mrl", "balik", "punca", "gagal", "pilih"]
SCENES = [(i, round(CUTS[k], 3), round(CUTS[k + 1] - CUTS[k], 3)) for k, i in enumerate(IDS)]
ST = {sid: st for sid, st, _ in SCENES}
def L(sid, t): return round(max(0.02, t - ST[sid]), 3)

BLUE, BLUE2, RED, INK, DIM, DIM2 = "#2f6bff", "#5b8cff", "#e5484d", "#eef0ff", "#8a93ad", "#5b6582"
NAVY, SKIN = "#1d2948", "#e6cdb6"
MAP = json.load(open(os.path.join(ROOT, "assets", "geo", "map.json")))
STN = {s["id"]: s for s in MAP["stations"]}
AT = {s["id"]: MAP["route_at"][i] for i, s in enumerate(MAP["stations"])}

BASE_CSS = r"""
#root { position:absolute; inset:0; color:#eef0ff; font-family:"Inter",sans-serif; }
#root .cam { position:absolute; inset:0; }
#root .kick { position:absolute; left:0; right:0; top:318px; text-align:center; font:900 28px "Inter"; line-height:1; letter-spacing:9px; color:#8a93ad; }
#root .c { position:absolute; left:0; right:0; text-align:center; }
#root .pill { display:inline-block; font:900 30px "Inter"; line-height:1; letter-spacing:2px; color:#fff; padding:20px 38px; border-radius:60px; white-space:nowrap; }
#root .pb { background:#2f6bff; box-shadow:0 0 48px rgba(47,107,255,.55); }
#root .pr { background:#e5484d; box-shadow:0 0 48px rgba(229,72,77,.5); }
#root .pw { background:#fff; color:#0a0f1f; box-shadow:0 0 40px rgba(255,255,255,.36); }
#root .glass { position:absolute; background:rgba(14,18,32,.82); border:2px solid rgba(255,255,255,.09); border-radius:32px; box-shadow:0 24px 70px rgba(0,0,0,.45); }
#root .big { font:900 200px "Inter"; line-height:1; letter-spacing:-6px; }
#root .mlab { position:absolute; font:900 30px "Inter"; line-height:1; letter-spacing:4px; white-space:nowrap; text-shadow:0 2px 12px rgba(0,0,0,.9); }
#root .lbl { font:900 28px "Inter"; line-height:1; letter-spacing:6px; color:#8a93ad; }
"""

def count_js(sel, a, b, t, d, fmt, ease="power2.out"):
    return (f'{{const el=document.querySelector("{sel}");const o={{v:{a}}};'
            f'tl.fromTo(o,{{v:{a}}},{{v:{b},duration:{d},ease:"{ease}",onUpdate:()=>{{const v=o.v;el.textContent={fmt};}}}},{t});}}\n')
def pop(sel, t, s=1.35, d=.32):
    return f'tl.fromTo("{sel}",{{opacity:0,scale:{s}}},{{opacity:1,scale:1,duration:{d},ease:"back.out(2.2)"}},{t});\n'
def rise(sel, t, y=60, d=.45):
    return f'tl.fromTo("{sel}",{{opacity:0,y:{y}}},{{opacity:1,y:0,duration:{d},ease:"power3.out"}},{t});\n'
def stamp(sel, t, rot=-8):
    return f'tl.fromTo("{sel}",{{opacity:0,scale:2.2,rotation:{rot - 6}}},{{opacity:1,scale:1,rotation:{rot},duration:.22,ease:"power4.in"}},{t});\n'
def hide(sel): return f'tl.set("{sel}",{{opacity:0}},0);'
def train_js(pid, did, a, b, t, d, ease="power1.inOut"):
    return (f'{{const p=document.querySelector("#{pid}");const d=document.querySelector("#{did}");const o={{v:{a}}};'
            f'tl.fromTo(o,{{v:{a}}},{{v:{b},duration:{d},ease:"{ease}",onUpdate:()=>{{const q=p.getPointAtLength(o.v);'
            f'd.setAttribute("transform","translate("+q.x.toFixed(1)+","+q.y.toFixed(1)+")");}}}},{t});}}\n')
def route_draw_js(sel, a, b, t, d, ease="power1.inOut"):
    L_ = MAP["route_len"]
    return f'tl.fromTo("{sel}",{{strokeDashoffset:{L_ - a:.1f}}},{{strokeDashoffset:{L_ - b:.1f},duration:{d},ease:"{ease}"}},{t});\n'

def map_svg(pfx, x, y, w, view=None, route_lit=0.0, train_at=None, glow=True):
    """Peninsula map. route lit length = route_lit (animate #pfx-lit strokeDashoffset). Train dot #pfx-train."""
    vb = view or (0, 0, MAP["w"], MAP["h"]); h = w * vb[3] / vb[2]; sc = vb[2] / w
    st = "".join(f'<path d="{s["d"]}" fill="#141c33" stroke="rgba(255,255,255,.14)" stroke-width="{2*sc:.2f}"/>' for s in MAP["states"].values())
    L_ = MAP["route_len"]
    r = (f'<path d="{MAP["route"]}" fill="none" stroke="rgba(91,140,255,.22)" stroke-width="{6*sc:.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
         f'<path id="{pfx}-lit" d="{MAP["route"]}" fill="none" stroke="{BLUE2}" stroke-width="{7*sc:.2f}" stroke-linecap="round" stroke-linejoin="round" '
         f'stroke-dasharray="{L_:.1f} {L_ + 10:.1f}" stroke-dashoffset="{L_ - route_lit:.1f}" style="filter:drop-shadow(0 0 {10*sc:.1f}px {BLUE})"/>')
    dots = ""
    for s in MAP["stations"]:
        big = s["id"] in ("gombak", "kotasas", "kt", "kb")
        dots += (f'<circle id="{pfx}-s-{s["id"]}" cx="{s["x"]}" cy="{s["y"]}" r="{(12 if big else 7)*sc:.1f}" fill="#fff" '
                 f'stroke="{BLUE}" stroke-width="{3*sc:.1f}" style="transform-box:fill-box;transform-origin:center"/>')
    rings = "".join(f'<circle id="{pfx}-ring{k}" cx="0" cy="0" r="{20*sc:.1f}" fill="none" stroke="#fff" stroke-width="{3*sc:.1f}" '
                    f'style="transform-box:fill-box;transform-origin:center" opacity="0"/>' for k in range(3))
    tx, ty = train_at or (STN["gombak"]["x"], STN["gombak"]["y"])
    train = (f'<g id="{pfx}-train" transform="translate({tx},{ty})"><circle r="{24*sc:.1f}" fill="{RED}" opacity=".35"/>'
             f'<circle r="{15*sc:.1f}" fill="{RED}" style="filter:drop-shadow(0 0 {12*sc:.1f}px {RED})"/><circle r="{6*sc:.1f}" fill="#fff"/></g>')
    path_hidden = f'<path id="{pfx}-path" d="{MAP["route"]}" fill="none" stroke="none"/>'
    svg = (f'<svg id="{pfx}-svg" style="position:absolute;left:{x}px;top:{y}px;overflow:hidden;border-radius:30px" width="{w}" height="{h:.0f}" '
           f'viewBox="{" ".join(map(str, vb))}">{st}{r}{path_hidden}{dots}<g id="{pfx}-rings">{rings}</g>{train}</svg>')
    def at(sid):
        s = STN[sid]; return x + (s["x"] - vb[0]) / sc, y + (s["y"] - vb[1]) / sc
    return svg, at, sc

def label(lid, text, px, py, side="right", col=INK, size=30):
    pos = f"left:{px + 30:.0f}px" if side == "right" else f"right:{1080 - px + 30:.0f}px"
    return f'<div class="mlab" id="{lid}" style="{pos};top:{py - size/2:.0f}px;color:{col};font-size:{size}px">{text}</div>'

S = {}

# ------------------------------------------------------------------ 01 HOOK: RM50 bilion (frame 0 = thumbnail)
t_bil = T("bilion"); t_kos = T("kos"); t_ecrl = T("ecrl")
hm, hat, _ = map_svg("hk", 190, 380, 700, route_lit=MAP["route_len"])
S["hook"] = dict(css=r"""
#hk-map { position:absolute; inset:0; opacity:.42; }
#hk-rm { top:640px; font:900 250px "Inter"; line-height:1; letter-spacing:-10px; text-shadow:0 0 90px rgba(47,107,255,.55); }
#hk-rm small { font-size:120px; letter-spacing:-4px; vertical-align:84px; margin-right:10px; color:#5b8cff; }
#hk-bil { top:900px; font:900 92px "Inter"; line-height:1; letter-spacing:14px; color:#eef0ff; }
#hk-p { top:1060px; }
#hk-train { position:absolute; left:0; top:1240px; width:1080px; height:6px; }
""", html=f'<div class="kick">ECRL · GOMBAK → KOTA BHARU</div><div id="hk-map">{hm}</div>'
    '<div class="c" id="hk-rm"><small>RM</small><span id="hk-n">50</span></div>'
    '<div class="c" id="hk-bil">BILION</div>'
    '<div class="c" id="hk-p"><span class="pill pb" style="font-size:40px;padding:24px 48px">KOS BINA ECRL</span></div>',
js='tl.fromTo("#hk-rm",{scale:1},{scale:1.07,duration:.14,yoyo:true,repeat:1},0.15);\n'
   + f'tl.fromTo("#hk-bil",{{scale:1}},{{scale:1.1,duration:.14,yoyo:true,repeat:1}},{t_bil:.2f});\n'
   + hide("#hk-p") + pop("#hk-p", L("hook", t_kos), 1.6, .3)
   + f'tl.to("#hk-map",{{opacity:.7,duration:.6}},{L("hook", t_ecrl)});\n'
   + f'tl.to("#hk-map",{{scale:1.06,duration:3.4,ease:"none",transformOrigin:"50% 50%"}},0);\n')

# ------------------------------------------------------------------ 02 PINTU: baru 2 hari, pintu tak boleh buka
t_dua = T("dua hari"); t_pintu1 = T("pintu tren"); t_tak1 = T("tak boleh"); t_buka1 = T("buka", after=t_tak1)
def door_html(pfx, x, y, w, h, glass_alpha=.16):
    pw_ = w / 2
    pan = lambda side: (f'<div id="{pfx}-{side}" style="position:absolute;{"left" if side=="l" else "right"}:0;top:0;width:{pw_:.0f}px;height:{h}px;'
                        f'border:12px solid {NAVY};border-{"right" if side=="l" else "left"}-width:6px;background:linear-gradient(160deg,rgba(170,195,255,{glass_alpha+.08}) 0,rgba(120,150,255,{glass_alpha}) 30%,rgba(90,120,220,{glass_alpha*.6}) 31%,rgba(120,150,255,{glass_alpha}) 60%);'
                        f'border-radius:{"16px 0 0 16px" if side=="l" else "0 16px 16px 0"}"></div>')
    return (f'<div id="{pfx}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px">'
            f'<div style="position:absolute;inset:0;background:#0a0f1e;border-radius:16px"></div>'
            f'<div id="{pfx}-in" style="position:absolute;inset:0;border-radius:16px;background:radial-gradient(ellipse at 50% 30%,rgba(140,175,255,.85),rgba(47,107,255,.25) 70%);opacity:0"></div>'
            f'<div id="{pfx}-who" style="position:absolute;inset:0"></div>'
            + pan("l") + pan("r") + '</div>')
S["pintu"] = dict(css=r"""
#pt-tag { top:410px; }
#pt-x { position:absolute; left:380px; top:560px; overflow:visible; }
#pt-p { top:1180px; }
""", html='<div class="kick">ECRL · BEROPERASI 12 DIS 2026</div>'
    '<div class="c" id="pt-tag"><span class="pill pw" style="font-size:34px;padding:20px 40px">BARU 2 HARI BEROPERASI</span></div>'
    + door_html("pt-d", 330, 500, 420, 600)
    + f'<svg id="pt-x" width="320" height="320" viewBox="0 0 100 100"><path id="pt-x1" d="M18 18L82 82" stroke="{RED}" stroke-width="11" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1" style="filter:drop-shadow(0 0 10px {RED})"/>'
    f'<path id="pt-x2" d="M82 18L18 82" stroke="{RED}" stroke-width="11" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1" style="filter:drop-shadow(0 0 10px {RED})"/></svg>'
    '<div class="c" id="pt-p"><span class="pill pr" style="font-size:40px;padding:24px 48px">PINTU TAK BUKA</span></div>',
js=hide("#pt-tag") + pop("#pt-tag", L("pintu", t_dua), 1.5, .3)
   + rise("#pt-d", 0.05, 80, .45)
   + f'tl.to("#pt-d-l",{{x:-16,duration:.09,yoyo:true,repeat:5,ease:"power1.inOut"}},{L("pintu", t_pintu1) + .2});\n'
   + f'tl.to("#pt-d-r",{{x:16,duration:.09,yoyo:true,repeat:5,ease:"power1.inOut"}},{L("pintu", t_pintu1) + .2});\n'
   + hide("#pt-x1") + hide("#pt-x2") + f'tl.set("#pt-x1",{{opacity:1}},{L("pintu", t_tak1)});\n' + f'tl.set("#pt-x2",{{opacity:1}},{L("pintu", t_tak1) + .2});\n'
   + f'tl.to("#pt-x1",{{strokeDashoffset:0,duration:.18,ease:"power2.out"}},{L("pintu", t_tak1)});\n'
   + f'tl.to("#pt-x2",{{strokeDashoffset:0,duration:.18,ease:"power2.out"}},{L("pintu", t_tak1) + .2});\n'
   + f'tl.to("#pt-d",{{boxShadow:"0 0 80px rgba(229,72,77,.6)",duration:.2}},{L("pintu", t_tak1)});\n'
   + hide("#pt-p") + stamp("#pt-p", L("pintu", t_buka1), -4))

# ------------------------------------------------------------------ 03 PETA: Isnin 9.54, ME32 to KT
t_isnin = T("isnin"); t_pukul = T("pukul", after=C_PETA); t_954 = T("954"); t_me32 = T("me32"); t_henti = T("berhenti"); t_kt1 = T("kuala", after=t_henti)
pm, pat, psc = map_svg("pm", 90, 400, 900)
gx, gy = pat("gombak"); kx, ky = pat("kt"); bx, by = pat("kb"); sx_, sy_ = pat("kotasas")
S["peta"] = dict(css=r"""
#pm-clock { position:absolute; left:80px; top:880px; font:900 150px "Inter"; line-height:1; letter-spacing:-5px; text-shadow:0 0 40px rgba(3,4,7,.9); }
#pm-pg { position:absolute; left:86px; top:1040px; }
""", html='<div class="kick">ISNIN · 14 DIS 2026</div>' + pm
    + label("pm-lg", "GOMBAK", gx, gy, "right", INK, 28) + label("pm-lk", "KUALA TERENGGANU", kx, ky, "left", INK, 30)
    + label("pm-lb", "KOTA BHARU", bx, by, "left", DIM, 28) + label("pm-ls", "KOTA SAS", sx_, sy_, "right", DIM, 28)
    + '<div id="pm-clock">9:00</div><div id="pm-pg"><span class="pill pb">TREN ME32</span></div>',
js=rise("#pm-svg", 0.0, 50, .45)
   + route_draw_js("#pm-lit", 0, AT["kt"], L("peta", t_pukul) - .3, max(.6, t_henti - t_pukul + .2))
   + train_js("pm-path", "pm-train", 0, AT["kt"], L("peta", t_pukul) - .3, max(.6, t_henti - t_pukul + .2))
   + hide("#pm-train") + 'tl.fromTo("#pm-train",{opacity:0},{opacity:1,duration:.2},' + str(L("peta", t_pukul) - .35) + ');\n'
   + "".join(hide(f"#pm-s-{s}") + pop(f"#pm-s-{s}", L("peta", t_pukul) - .3 + max(.6, t_henti - t_pukul + .2) * AT[s] / AT["kt"], 2, .25)
             for s in ("gombak", "bentong", "mentakab", "maran", "kotasas", "kemaman", "dungun", "kt"))
   + hide("#pm-s-jerteh") + hide("#pm-s-pasirputeh") + hide("#pm-s-kb")
   + 'tl.fromTo("#pm-s-jerteh,#pm-s-pasirputeh,#pm-s-kb",{opacity:0},{opacity:.35,duration:.3},.4);\n'
   + hide("#pm-lg") + rise("#pm-lg", L("peta", t_pukul) - .2, 14, .3)
   + hide("#pm-ls") + rise("#pm-ls", L("peta", t_954), 14, .3)
   + 'tl.fromTo("#pm-lb",{opacity:0},{opacity:.6,duration:.3},.5);\n'
   + hide("#pm-lk") + pop("#pm-lk", L("peta", t_kt1) - .1, 1.4, .3)
   + f'tl.set("#pm-ring0,#pm-ring1,#pm-ring2",{{attr:{{cx:{STN["kt"]["x"]},cy:{STN["kt"]["y"]}}}}},0);\n'
   + "".join(f'tl.fromTo("#pm-ring{k}",{{scale:.4,opacity:1}},{{scale:3.2,opacity:0,duration:1.1,ease:"power2.out",repeat:1}},{L("peta", t_henti) + .3 + k * .35:.2f});\n' for k in range(3))
   + hide("#pm-clock") + 'tl.fromTo("#pm-clock",{opacity:0,y:30},{opacity:1,y:0,duration:.3},' + str(L("peta", t_pukul)) + ');\n'
   + count_js("#pm-clock", 0, 54, L("peta", t_pukul) + .1, max(.5, t_954 - t_pukul + .6), '"9:"+String(Math.round(v)).padStart(2,"0")')
   + hide("#pm-pg") + pop("#pm-pg", L("peta", t_me32), 1.5, .3))

# ------------------------------------------------------------------ 04 WATAK: 2D character waits at door 2, door does not open, train leaves
t_bay = T("bayangkan"); t_beg = T("beg"); t_diri = T("berdiri"); t_pintu2 = T("pintu", after=t_diri)
t_nom = T("pintu nombor"); t_koc = T("koc"); t_takt = T("tak terbuka"); t_lain = T("pintu lain"); t_elok = T("elok")
t_tren = T("tren jalan"); t_jalan = T("jalan", after=t_tren); t_15 = T("15"); t_tbw = T("terbawa")
TRAIN_Y, DOOR_Y, DOOR_H = 470, 560, 600
D = {1: (-90, 260), 2: (350, 380), 3: (960, 260)}       # door x, width
CHAR = r"""
<g transform="translate(%(cx)s,%(cy)s)"><g id="wk-char">
 <g id="wk-bob">
  <g id="wk-bag">
   <rect x="-178" y="-160" width="92" height="150" rx="16" fill="#e5484d"/>
   <rect x="-178" y="-160" width="92" height="150" rx="16" fill="none" stroke="#9e2a31" stroke-width="5"/>
   <line x1="-158" y1="-140" x2="-158" y2="-30" stroke="#9e2a31" stroke-width="5"/><line x1="-106" y1="-140" x2="-106" y2="-30" stroke="#9e2a31" stroke-width="5"/>
   <circle cx="-160" cy="-4" r="9" fill="#0a0f1e"/><circle cx="-104" cy="-4" r="9" fill="#0a0f1e"/>
   <g id="wk-handle"><rect x="-146" y="-222" width="7" height="64" fill="#5b6582"/><rect x="-125" y="-222" width="7" height="64" fill="#5b6582"/>
   <rect x="-152" y="-230" width="40" height="13" rx="6" fill="#0a0f1e"/></g>
  </g>
  <rect x="-40" y="-178" width="32" height="168" rx="14" fill="#1d2948"/><rect x="8" y="-178" width="32" height="168" rx="14" fill="#1d2948"/>
  <ellipse cx="-26" cy="-8" rx="28" ry="11" fill="#eef0ff"/><ellipse cx="26" cy="-8" rx="28" ry="11" fill="#eef0ff"/>
  <rect x="-64" y="-340" width="128" height="180" rx="38" fill="#2f6bff"/>
  <path d="M-22 -338 L0 -300 L22 -338" fill="#eef0ff"/>
  <rect x="-14" y="-362" width="28" height="30" fill="%(skin)s"/>
  <path d="M-62 -318 L-84 -268" stroke="#2f6bff" stroke-width="32" stroke-linecap="round"/>
  <path d="M-84 -268 L-128 -214" stroke="%(skin)s" stroke-width="22" stroke-linecap="round"/>
  <circle cx="-131" cy="-210" r="15" fill="%(skin)s"/>
  <g id="wk-head">
   <circle cx="0" cy="-410" r="54" fill="%(skin)s"/>
   <circle cx="-54" cy="-406" r="10" fill="%(skin)s"/><circle cx="54" cy="-406" r="10" fill="%(skin)s"/>
   <path d="M-57 -412 C-62 -482 62 -482 57 -412 C46 -446 -10 -456 -57 -412 Z" fill="#0a0f1e"/>
   <g id="wk-eyes"><ellipse cx="-19" cy="-404" rx="6.5" ry="9" fill="#0a0f1e"/><ellipse cx="19" cy="-404" rx="6.5" ry="9" fill="#0a0f1e"/></g>
   <line id="wk-brl" x1="-30" y1="-424" x2="-10" y2="-427" stroke="#0a0f1e" stroke-width="5" stroke-linecap="round"/>
   <line id="wk-brr" x1="10" y1="-427" x2="30" y2="-424" stroke="#0a0f1e" stroke-width="5" stroke-linecap="round"/>
   <path id="wk-smile" d="M-16 -380 Q0 -366 16 -380" fill="none" stroke="#0a0f1e" stroke-width="5" stroke-linecap="round"/>
   <path id="wk-sad" d="M-16 -372 Q0 -386 16 -372" fill="none" stroke="#0a0f1e" stroke-width="5" stroke-linecap="round" opacity="0"/>
   <path id="wk-sweat" d="M44 -452 C36 -436 40 -428 46 -428 C52 -428 56 -436 44 -452 Z" fill="#8fb3ff" opacity="0"/>
  </g>
  <g id="wk-ra">
   <path d="M62 -318 L74 -262" stroke="#2f6bff" stroke-width="32" stroke-linecap="round"/>
   <path d="M74 -262 L78 -200" stroke="%(skin)s" stroke-width="22" stroke-linecap="round"/>
   <circle id="wk-hand" cx="78" cy="-194" r="16" fill="%(skin)s"/>
  </g>
 </g>
</g></g>""" % dict(cx=D[2][0] + 275, cy=DOOR_Y + DOOR_H - 22, skin=SKIN)
d2x, d2w = D[2]
win = "".join(f'<rect x="{x}" y="600" width="{w}" height="230" rx="18" fill="#0a0f1e" stroke="{NAVY}" stroke-width="8"/>'
              f'<rect x="{x+14}" y="612" width="{w*.35:.0f}" height="206" rx="10" fill="rgba(140,170,255,.08)"/>' for x, w in ((200, 120), (760, 170)))
S["watak"] = dict(css=r"""
#wk-sign { position:absolute; left:190px; top:690px; width:700px; height:140px; border-radius:22px; background:#2f6bff; box-shadow:0 0 70px rgba(47,107,255,.5);
  font:900 54px "Inter"; line-height:140px; text-align:center; letter-spacing:4px; color:#fff; }
#wk-pole1, #wk-pole2 { position:absolute; top:380px; width:12px; height:310px; background:#2a3352; }
#wk-n { top:880px; color:#e5484d; text-shadow:0 0 80px rgba(229,72,77,.5); }
#wk-np { top:1100px; }
#wk-train { position:absolute; left:0; top:0; width:1080px; height:1920px; }
#wk-floor { position:absolute; left:0; top:1200px; width:1080px; height:220px; background:linear-gradient(#141c33,#070a14); border-top:3px solid rgba(255,255,255,.1); }
#wk-line { position:absolute; left:0; top:1238px; width:1080px; height:0; border-top:8px dashed rgba(255,255,255,.55); }
#wk-tag { top:390px; }
#wk-bub { position:absolute; left:700px; top:560px; padding:18px 30px; border-radius:30px; background:#fff; color:#0a0f1f; font:900 38px "Inter"; line-height:1; white-space:nowrap; box-shadow:0 10px 40px rgba(0,0,0,.5); }
#wk-bub:after { content:""; position:absolute; left:26px; bottom:-18px; border:12px solid transparent; border-top:14px solid #fff; border-left:14px solid #fff; }
#wk-bub2 { position:absolute; left:700px; top:560px; padding:18px 30px; border-radius:30px; background:#fff; color:#0a0f1f; font:900 46px "Inter"; line-height:1; }
#wk-bub2:after { content:""; position:absolute; left:26px; bottom:-18px; border:12px solid transparent; border-top:14px solid #fff; border-left:14px solid #fff; }
#wk-bub3 { position:absolute; left:700px; top:560px; padding:18px 30px; border-radius:30px; background:#e5484d; color:#fff; font:900 42px "Inter"; line-height:1; white-space:nowrap; box-shadow:0 0 40px rgba(229,72,77,.6); }
#wk-bub3:after { content:""; position:absolute; left:26px; bottom:-18px; border:12px solid transparent; border-top:14px solid #e5484d; border-left:14px solid #e5484d; }
#root .ind { position:absolute; top:518px; height:18px; width:90px; margin-left:-45px; border-radius:9px; background:#2a3352; }
#root .mk { position:absolute; top:470px; width:64px; height:64px; margin-left:-32px; border-radius:50%; font:900 38px "Inter"; line-height:64px; text-align:center; color:#fff; }
#wk-streaks { position:absolute; left:0; top:0; width:1080px; height:1920px; opacity:0; }
"""
, html='<div class="kick">STESEN KUALA TERENGGANU · 9.54 PG</div>'
    '<div id="wk-pole1" style="left:300px"></div><div id="wk-pole2" style="left:768px"></div><div id="wk-sign" data-layout-allow-occlusion>KUALA TERENGGANU</div>'
    '<div class="c big" id="wk-n">15</div><div class="c" id="wk-np"><span class="pill pr">PENUMPANG TERBAWA</span></div>'
    '<div id="wk-floor"></div><div id="wk-line"></div>'
    '<div id="wk-train">'
    f'<div style="position:absolute;left:-300px;top:{TRAIN_Y}px;width:1700px;height:740px;border-radius:40px;background:linear-gradient(#f1f4fb,#c9d2e6);box-shadow:0 30px 80px rgba(0,0,0,.6)"></div>'
    f'<div style="position:absolute;left:-300px;top:{TRAIN_Y}px;width:1700px;height:34px;border-radius:40px 40px 0 0;background:#2a3352"></div>'
    f'<div style="position:absolute;left:-300px;top:1150px;width:1700px;height:26px;background:{BLUE}"></div>'
    f'<svg style="position:absolute;left:0;top:0" width="1080" height="1920">{win}</svg>'
    + door_html("wk-d1", D[1][0], DOOR_Y, D[1][1], DOOR_H) + door_html("wk-d3", D[3][0], DOOR_Y, D[3][1], DOOR_H)
    + f'<div id="wk-d2" style="position:absolute;left:{d2x}px;top:{DOOR_Y}px;width:{d2w}px;height:{DOOR_H}px">'
    f'<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 25%,#1b2647,#0a0f1e 75%);border-radius:16px"></div></div>'
    + f'<svg id="wk-chsvg" style="position:absolute;left:0;top:0;overflow:visible" width="1080" height="1920"><defs><clipPath id="wk-clip"><rect x="{d2x+6}" y="{DOOR_Y+6}" width="{d2w-12}" height="{DOOR_H-12}" rx="12"/></clipPath></defs>'
    f'<g clip-path="url(#wk-clip)">{CHAR}</g></svg>'
    + f'<div id="wk-d2g" style="position:absolute;left:{d2x}px;top:{DOOR_Y}px;width:{d2w}px;height:{DOOR_H}px">'
    + door_html("wk-d2p", 0, 0, d2w, DOOR_H, .10).replace('background:#0a0f1e;border-radius:16px"></div>', 'background:transparent"></div>', 1) + '</div>'
    + f'<div class="ind" id="wk-i1" style="left:{D[1][0]+D[1][1]/2:.0f}px"></div><div class="ind" id="wk-i2" style="left:{d2x+d2w/2:.0f}px"></div><div class="ind" id="wk-i3" style="left:{D[3][0]+D[3][1]/2:.0f}px"></div>'
    + f'<div class="mk" id="wk-m1" style="left:{D[1][0]+D[1][1]/2+30:.0f}px;background:{BLUE};box-shadow:0 0 30px {BLUE}">✓</div>'
    + f'<div class="mk" id="wk-m3" style="left:{D[3][0]+D[3][1]/2-30:.0f}px;background:{BLUE};box-shadow:0 0 30px {BLUE}">✓</div>'
    + f'<div class="mk" id="wk-m2" style="left:{d2x+d2w/2:.0f}px;background:{RED};box-shadow:0 0 30px {RED}">✕</div>'
    + '<div id="wk-bub">DAH SAMPAI!</div><div id="wk-bub2">?!</div><div id="wk-bub3">BUKA LA!!</div>'
    + '</div>'
    + '<svg id="wk-streaks" width="1080" height="1920">' + "".join(f'<line x1="{x}" y1="{y}" x2="{x+380}" y2="{y}" stroke="rgba(255,255,255,.35)" stroke-width="5" stroke-linecap="round"/>'
                                                              for x, y in ((80, 560), (520, 700), (260, 880), (640, 1010), (120, 1120))) + '</svg>'
    + '<div class="c" id="wk-tag"><span class="pill pw">PINTU 2 · KOC 1</span></div>',
js=(
    # start: train already at platform, character idles + blinks
    'tl.fromTo("#wk-char",{y:30,opacity:0},{y:0,opacity:1,duration:.4,ease:"back.out(1.6)"},0.1);\n'
    + 'tl.fromTo("#wk-bob",{y:0},{y:-5,duration:.55,yoyo:true,repeat:15,ease:"sine.inOut"},0.5);\n'
    + "".join(f'tl.fromTo("#wk-eyes",{{scaleY:1}},{{scaleY:.1,duration:.07,yoyo:true,repeat:1,transformOrigin:"50% 50%"}},{tb:.2f});\n' for tb in (1.3, 3.6, 5.9, 7.1))
    + f'tl.fromTo("#wk-handle",{{y:40}},{{y:0,duration:.25,ease:"back.out(2)"}},{L("watak", t_beg):.2f});\n'
    + f'tl.fromTo("#wk-bag",{{y:0}},{{y:-14,duration:.12,yoyo:true,repeat:1}},{L("watak", t_beg) + .2:.2f});\n'
    + f'tl.to("#wk-char",{{scale:1.06,y:8,duration:.4,ease:"power2.out",transformOrigin:"50% 100%"}},{L("watak", t_diri):.2f});\n'
    + hide("#wk-bub") + pop("#wk-bub", L("watak", t_diri) + .2, 1.5, .3)
    + "".join(f'tl.to("#wk-i{k}",{{background:"{BLUE2}",boxShadow:"0 0 24px {BLUE}",duration:.15}},{L("watak", t_pintu2):.2f});\n' for k in (1, 2, 3))
    + hide("#wk-tag") + pop("#wk-tag", L("watak", t_nom), 1.5, .3)
    + f'tl.to("#wk-bub",{{opacity:0,duration:.15}},{L("watak", t_nom) + .3:.2f});\n'
    # door 2 tries and fails
    + f'tl.to("#wk-d2p-l",{{x:-12,duration:.08,yoyo:true,repeat:5}},{L("watak", t_takt):.2f});\n'
    + f'tl.to("#wk-d2p-r",{{x:12,duration:.08,yoyo:true,repeat:5}},{L("watak", t_takt):.2f});\n'
    + f'tl.to("#wk-i2",{{background:"{RED}",boxShadow:"0 0 30px {RED}",duration:.1,yoyo:true,repeat:7}},{L("watak", t_takt):.2f});\n'
    + f'tl.set("#wk-i2",{{background:"{RED}"}},{L("watak", t_takt) + .85:.2f});\n'
    + hide("#wk-m2") + pop("#wk-m2", L("watak", t_takt) + .1, 1.8, .3)
    + f'tl.to("#wk-smile",{{opacity:0,duration:.1}},{L("watak", t_takt):.2f});\n'
    + f'tl.to("#wk-sad",{{opacity:1,duration:.1}},{L("watak", t_takt):.2f});\n'
    + f'tl.to("#wk-brl",{{rotation:-14,y:-4,transformOrigin:"100% 50%",duration:.15}},{L("watak", t_takt):.2f});\n'
    + f'tl.to("#wk-brr",{{rotation:14,y:-4,transformOrigin:"0% 50%",duration:.15}},{L("watak", t_takt):.2f});\n'
    + hide("#wk-bub2") + pop("#wk-bub2", L("watak", t_takt) + .15, 1.6, .3)
    + f'tl.to("#wk-sweat",{{opacity:1,duration:.15}},{L("watak", t_takt) + .3:.2f});\n'
    + f'tl.fromTo("#wk-sweat",{{y:0}},{{y:22,duration:.8,ease:"power1.in"}},{L("watak", t_takt) + .3:.2f});\n'
    # other doors open fine
    + "".join(f'tl.to("#wk-d{k}-l",{{x:-{D[k][1]/2-14:.0f},duration:.45,ease:"power2.inOut"}},{L("watak", t_lain) + (k-1)*.05:.2f});\n'
              f'tl.to("#wk-d{k}-r",{{x:{D[k][1]/2-14:.0f},duration:.45,ease:"power2.inOut"}},{L("watak", t_lain) + (k-1)*.05:.2f});\n'
              f'tl.to("#wk-d{k}-in",{{opacity:1,duration:.4}},{L("watak", t_lain) + .1:.2f});\n' for k in (1, 3))
    + hide("#wk-m1") + pop("#wk-m1", L("watak", t_lain) + .3, 1.8, .3) + hide("#wk-m3") + pop("#wk-m3", L("watak", t_lain) + .45, 1.8, .3)
    + f'tl.to("#wk-head",{{x:16,rotation:8,transformOrigin:"50% 90%",duration:.25}},{L("watak", t_lain):.2f});\n'
    + f'tl.to("#wk-head",{{x:0,rotation:0,duration:.25}},{L("watak", t_elok) + .1:.2f});\n'
    + f'tl.to("#wk-bub2",{{opacity:0,duration:.12}},{L("watak", t_elok):.2f});\n'
    + f'tl.to("#wk-ra",{{rotation:-128,transformOrigin:"33% 10%",duration:.25,ease:"back.out(1.6)"}},{L("watak", t_elok):.2f});\n'
    + f'tl.fromTo("#wk-ra",{{rotation:-128}},{{rotation:-112,duration:.09,yoyo:true,repeat:5,transformOrigin:"33% 10%",immediateRender:false}},{L("watak", t_elok) + .28:.2f});\n'
    + hide("#wk-bub3") + pop("#wk-bub3", L("watak", t_elok) + .1, 1.6, .25)
    # train leaves (other doors shut first)
    + "".join(f'tl.to("#wk-d{k}-l,#wk-d{k}-r",{{x:0,duration:.3,ease:"power2.in"}},{L("watak", t_tren) - .35:.2f});\n'
              f'tl.to("#wk-d{k}-in",{{opacity:0,duration:.3}},{L("watak", t_tren) - .35:.2f});\n' for k in (1, 3))
    + f'tl.to("#wk-m1,#wk-m3",{{opacity:0,duration:.15}},{L("watak", t_tren) - .35:.2f});\n'
    + f'tl.fromTo("#wk-train",{{x:0}},{{x:12,duration:.07,yoyo:true,repeat:3}},{L("watak", t_tren):.2f});\n'
    + f'tl.to("#wk-train",{{x:-1700,duration:1.15,ease:"power2.in",immediateRender:false}},{L("watak", t_jalan) - .05:.2f});\n'
    + f'tl.to("#wk-tag",{{opacity:0,duration:.2}},{L("watak", t_jalan):.2f});\n'
    + f'tl.to("#wk-streaks",{{opacity:1,duration:.2}},{L("watak", t_jalan) + .3:.2f});\n'
    + f'tl.fromTo("#wk-streaks",{{x:300}},{{x:-500,duration:1.1,ease:"none"}},{L("watak", t_jalan) + .3:.2f});\n'
    + f'tl.to("#wk-streaks",{{opacity:0,duration:.3}},{L("watak", t_jalan) + 1.1:.2f});\n'
    + hide("#wk-n") + pop("#wk-n", L("watak", t_15), 1.8, .32)
    + hide("#wk-np") + rise("#wk-np", L("watak", t_15) + .15, 30, .3)
))

# ------------------------------------------------------------------ 05 JAUH: carried on KT -> KB (zoomed map)
t_sejam = T("sejam"); t_sampai = T("sampai", after=C_JAUH); t_kbv = T("kotabharu")
VIEW = (380, 90, 460, 400)
jm, jat, jsc = map_svg("jm", 90, 430, 900, view=VIEW, route_lit=AT["kb"], train_at=(STN["kt"]["x"], STN["kt"]["y"]))
jkx, jky = jat("kt"); jbx, jby = jat("kb")
S["jauh"] = dict(css=r"""
#jm-15 { position:absolute; left:640px; top:470px; width:360px; text-align:center; font:900 170px "Inter"; line-height:1; letter-spacing:-5px; color:#e5484d; text-shadow:0 0 60px rgba(229,72,77,.45); }
#jm-15l { position:absolute; left:640px; top:650px; width:360px; text-align:center; }
#jm-jam { position:absolute; left:120px; top:1110px; }
""", html='<div class="kick">KUALA TERENGGANU → KOTA BHARU</div>' + jm
    + label("jm-lk", "KUALA TERENGGANU", jkx, jky, "left", RED, 32) + label("jm-lb", "KOTA BHARU", jbx, jby, "left", INK, 34)
    + f'<div id="jm-tl" style="position:absolute;left:{jkx-110:.0f}px;top:{jky+40:.0f}px"><span class="pill pr" style="font-size:28px;padding:14px 24px">TERLEPAS</span></div>'
    + '<div id="jm-15">15</div><div id="jm-15l"><span class="lbl" style="color:#eef0ff">PENUMPANG</span></div>'
    + '<div id="jm-jam"><span class="pill pw" style="font-size:38px;padding:22px 44px">+ LEBIH 1 JAM</span></div>',
js=rise("#jm-svg", 0.0, 40, .4)
   + f'tl.to("#jm-s-kt",{{attr:{{fill:"{RED}"}},duration:.2}},.3);\n'
   + hide("#jm-tl") + pop("#jm-tl", .35, 1.6, .3)
   + train_js("jm-path", "jm-train", AT["kt"], AT["kb"], .3, max(1.0, t_kbv - C_JAUH - .2), "power1.inOut")
   + hide("#jm-jam") + pop("#jm-jam", L("jauh", t_sejam), 1.5, .3)
   + hide("#jm-15") + pop("#jm-15", .15, 1.5, .3) + hide("#jm-15l") + 'tl.fromTo("#jm-15l",{opacity:0},{opacity:1,duration:.3},.35);\n'
   + hide("#jm-lb") + pop("#jm-lb", L("jauh", t_kbv) - .05, 1.4, .3)
   + f'tl.set("#jm-ring0,#jm-ring1,#jm-ring2",{{attr:{{cx:{STN["kb"]["x"]},cy:{STN["kb"]["y"]}}}}},0);\n'
   + "".join(f'tl.fromTo("#jm-ring{k}",{{scale:.4,opacity:1}},{{scale:3,opacity:0,duration:1,ease:"power2.out"}},{L("jauh", t_kbv) + k * .3:.2f});\n' for k in range(3))
   + 'tl.set("#jm-ring0,#jm-ring1,#jm-ring2",{opacity:0},0);\n')

# ------------------------------------------------------------------ 06 TIKET: bought a ticket, station right there, cannot get off
t_beli = T("beli tiket"); t_mata = T("depan mata"); t_takd = T("tak dapat")
S["tiket"] = dict(css=r"""
#tk-card { left:90px; top:470px; width:900px; height:560px; border-color:rgba(91,140,255,.55); box-shadow:0 0 70px rgba(47,107,255,.25); }
#tk-cut { position:absolute; left:90px; top:850px; width:900px; height:0; border-top:4px dashed rgba(255,255,255,.18); }
#tk-l1 { position:absolute; left:150px; top:530px; }
#tk-ke { position:absolute; left:150px; top:600px; font:700 34px "Inter"; color:#8a93ad; }
#tk-dst { position:absolute; left:146px; top:650px; font:900 84px "Inter"; line-height:1.02; letter-spacing:-2px; color:#fff; }
#tk-row { position:absolute; left:150px; top:890px; display:flex; gap:70px; }
#tk-row div b { display:block; font:900 44px "Inter"; line-height:1; color:#fff; margin-top:12px; letter-spacing:0; }
#tk-st { position:absolute; left:170px; top:640px; padding:24px 34px; border:9px solid #e5484d; border-radius:22px; font:900 78px "Inter"; line-height:1; letter-spacing:2px; color:#e5484d; background:rgba(14,18,32,.55); box-shadow:0 0 50px rgba(229,72,77,.45), inset 0 0 40px rgba(229,72,77,.2); white-space:nowrap; }
#tk-eye { top:1140px; }
""", html='<div class="kick">MEREKA DAH BAYAR</div><div class="glass" id="tk-card"></div><div id="tk-cut"></div>'
    '<div id="tk-l1" class="lbl">TIKET ECRL · 14 DIS 2026</div><div id="tk-ke">destinasi</div>'
    '<div id="tk-dst"><span style="color:#5b8cff">KUALA</span><br>TERENGGANU</div>'
    '<div id="tk-row"><div class="lbl">TREN<b>ME32</b></div><div class="lbl">TIBA<b>9:54 PG</b></div><div class="lbl">PINTU<b style="color:#e5484d">2 · KOC 1</b></div></div>'
    '<div id="tk-st">TAK DAPAT TURUN</div>'
    '<div class="c" id="tk-eye"><span class="pill pw">STESEN DEPAN MATA</span></div>',
js=rise("#tk-card", 0.0, 80, .45) + hide("#tk-l1") + rise("#tk-l1", .2, 20, .3) + hide("#tk-ke") + rise("#tk-ke", .3, 20, .3)
   + hide("#tk-dst") + rise("#tk-dst", .35, 30, .4) + hide("#tk-row") + rise("#tk-row", L("tiket", t_beli), 20, .35)
   + f'tl.fromTo("#tk-card",{{scale:1}},{{scale:1.03,duration:.15,yoyo:true,repeat:1}},{L("tiket", t_beli):.2f});\n'
   + hide("#tk-eye") + pop("#tk-eye", L("tiket", t_mata), 1.5, .3)
   + hide("#tk-st") + stamp("#tk-st", L("tiket", t_takd), -9)
   + f'tl.to("#tk-dst",{{opacity:.4,duration:.2}},{L("tiket", t_takd) + .2:.2f});\n')

# ------------------------------------------------------------------ 07 MRL: mohon maaf + lunch + VIP lounge
t_mrl = T("mrl"); t_maaf = T("mohon maaf"); t_makan = T("makan"); t_vip = T("vip")
tile = lambda tid, x, ic, txt: (f'<div id="{tid}" style="position:absolute;left:{x}px;top:900px;width:430px;height:260px">'
                                f'<div class="glass" style="inset:0;width:430px;height:260px"></div>'
                                f'<div style="position:absolute;left:175px;top:36px;width:80px;height:80px;border-radius:50%;background:{BLUE};box-shadow:0 0 0 5px #fff,0 0 30px {BLUE};text-align:center;font:900 46px Inter;line-height:80px">✓</div>'
                                f'<div style="position:absolute;left:0;right:0;top:140px;text-align:center;font:900 34px Inter;line-height:1.15;letter-spacing:1px">{txt}</div></div>')
S["mrl"] = dict(css=r"""
#mr-q { left:90px; top:470px; width:900px; height:330px; }
#mr-qm { position:absolute; left:130px; top:490px; font:900 150px "Inter"; color:#2f6bff; line-height:1; }
#mr-txt { top:570px; font:900 104px "Inter"; line-height:1.02; letter-spacing:-3px; }
#mr-who { top:720px; }
""", html='<div class="kick">JAWAPAN MRL?</div><div class="glass" id="mr-q"></div><div id="mr-qm">“</div>'
    '<div class="c" id="mr-txt">mohon <span style="color:#5b8cff">maaf.</span></div>'
    '<div class="c" id="mr-who"><span class="lbl">MALAYSIA RAIL LINK</span></div>'
    + tile("mr-t1", 90, "", "MAKAN TENGAH<br>HARI PERCUMA") + tile("mr-t2", 560, "", "RUANG<br>MENUNGGU VIP"),
js=rise("#mr-q", .05, 60, .4) + hide("#mr-qm") + pop("#mr-qm", .2, 1.4, .3) + hide("#mr-txt") + rise("#mr-txt", L("mrl", t_maaf) - .05, 30, .35)
   + hide("#mr-who") + 'tl.fromTo("#mr-who",{opacity:0},{opacity:1,duration:.3},' + str(L("mrl", t_mrl)) + ');\n'
   + hide("#mr-t1") + rise("#mr-t1", L("mrl", t_makan) - .1, 60, .4) + hide("#mr-t2") + rise("#mr-t2", L("mrl", T("duduk")) - .15, 60, .4))

# ------------------------------------------------------------------ 08 BALIK: M33 12:20 back to KT, 3+ hours lost
t_tung = T("tunggu"); t_1220 = T("1220"); t_patah = T("patah"); t_lebih3 = T("lebih tiga"); t_hil = T("hilang")
S["balik"] = dict(css=r"""
#bl-card { left:90px; top:420px; width:900px; height:300px; }
#bl-l1 { position:absolute; left:140px; top:470px; } #bl-l2 { position:absolute; right:140px; top:470px; }
#bl-m33 { position:absolute; left:136px; top:515px; font:900 96px "Inter"; line-height:1; letter-spacing:-2px; }
#bl-t { position:absolute; right:136px; top:515px; font:900 96px "Inter"; line-height:1; letter-spacing:-2px; color:#5b8cff; }
#bl-rt { position:absolute; left:140px; top:640px; font:900 34px "Inter"; line-height:1; letter-spacing:1px; }
#bl-bar { position:absolute; left:140px; top:820px; width:800px; height:26px; border-radius:13px; background:#1d2948; }
#bl-fill { position:absolute; left:140px; top:820px; width:800px; height:26px; border-radius:13px; background:#e5484d; box-shadow:0 0 40px rgba(229,72,77,.6); transform-origin:0 50%; }
#bl-a { position:absolute; left:140px; top:870px; } #bl-b { position:absolute; right:140px; top:870px; text-align:right; }
#bl-n { top:950px; color:#e5484d; text-shadow:0 0 80px rgba(229,72,77,.5); font-size:230px; }
#bl-np { top:1190px; }
""", html='<div class="kick">PERJALANAN BALIK</div><div class="glass" id="bl-card"></div>'
    '<div id="bl-l1" class="lbl">TREN</div><div id="bl-l2" class="lbl">BERTOLAK</div>'
    '<div id="bl-m33">M33</div><div id="bl-t">12:20</div>'
    '<div id="bl-rt">KOTA BHARU <span style="color:#5b8cff">→ KUALA TERENGGANU</span></div>'
    '<div id="bl-bar"></div><div id="bl-fill"></div>'
    '<div id="bl-a" class="lbl">9:54 PG<br><span style="color:#5b6582;font-size:28px;letter-spacing:3px">PATUT TURUN</span></div>'
    '<div id="bl-b" class="lbl">±1:20 PTG<br><span style="color:#5b6582;font-size:28px;letter-spacing:3px">SAMPAI SEMULA</span></div>'
    '<div class="c big" id="bl-n">3+</div><div class="c" id="bl-np"><span class="pill pr" style="font-size:38px;padding:22px 44px">JAM HILANG</span></div>',
js=rise("#bl-card", 0.0, 60, .4) + hide("#bl-m33") + pop("#bl-m33", L("balik", t_tung) + .1, 1.4, .3)
   + hide("#bl-t") + 'tl.fromTo("#bl-t",{opacity:0},{opacity:1,duration:.1},' + str(L("balik", t_1220) - .1) + ');\n'
   + count_js("#bl-t", 0, 20, L("balik", t_1220) - .1, .5, '"12:"+String(Math.round(v)).padStart(2,"0")')
   + hide("#bl-rt") + rise("#bl-rt", L("balik", t_patah), 20, .3)
   + hide("#bl-bar") + hide("#bl-a") + hide("#bl-b")
   + f'tl.fromTo("#bl-bar,#bl-a,#bl-b",{{opacity:0}},{{opacity:1,duration:.3}},{L("balik", t_patah) + .4:.2f});\n'
   + f'tl.fromTo("#bl-fill",{{scaleX:0}},{{scaleX:1,duration:{max(.6, t_hil - t_lebih3):.2f},ease:"power1.inOut"}},{L("balik", t_lebih3) - .2:.2f});\n'
   + hide("#bl-n") + 'tl.fromTo("#bl-n",{opacity:0,scale:1.4},{opacity:1,scale:1,duration:.3,ease:"back.out(2)"},' + str(L("balik", t_lebih3) + .1) + ');\n'
   + count_js("#bl-n", 0, 3, L("balik", t_lebih3) + .1, .45, 'Math.round(v)+"+"')
   + hide("#bl-np") + stamp("#bl-np", L("balik", t_hil), -3))

# ------------------------------------------------------------------ 09 PUNCA: still under investigation
t_masih = T("masih")
S["punca"] = dict(css=r"""
#pc-ring { position:absolute; left:340px; top:470px; overflow:visible; }
#pc-q { position:absolute; left:340px; top:470px; width:400px; height:400px; text-align:center; font:900 230px "Inter"; line-height:400px; }
#pc-p { top:960px; }
""", html='<div class="kick">PUNCA SEBENAR?</div>'
    f'<svg id="pc-ring" width="400" height="400" viewBox="0 0 400 400"><circle cx="200" cy="200" r="180" fill="none" stroke="{NAVY}" stroke-width="20"/>'
    f'<circle id="pc-arc" cx="200" cy="200" r="180" fill="none" stroke="{BLUE}" stroke-width="20" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1" transform="rotate(-90 200 200)" style="filter:drop-shadow(0 0 16px {BLUE})"/></svg>'
    '<div id="pc-q">?</div><div class="c" id="pc-p"><span class="pill pb" style="font-size:40px;padding:24px 48px">MASIH DISIASAT</span></div>',
js='tl.to("#pc-arc",{strokeDashoffset:.12,duration:1.4,ease:"power2.out"},0.05);\n'
   + hide("#pc-q") + pop("#pc-q", .15, 1.8, .35) + hide("#pc-p") + pop("#pc-p", L("punca", t_masih), 1.5, .3))

# ------------------------------------------------------------------ 10 GAGAL: RM50 bilion vs opening a door
t_bil2 = T("bilion", after=C_GAGAL); t_asas = T("paling asas"); t_bp = T("buka pintu"); t_gagal = T("gagal")
S["gagal"] = dict(css=r"""
#gg-rm { top:420px; font:900 190px "Inter"; line-height:1; letter-spacing:-7px; }
#gg-rm small { font-size:90px; color:#5b8cff; vertical-align:70px; margin-right:6px; letter-spacing:-2px; }
#gg-bil { top:620px; }
#gg-vs { top:740px; font:900 34px "Inter"; color:#5b6582; letter-spacing:8px; }
#gg-card { left:90px; top:820px; width:900px; height:330px; border-color:rgba(229,72,77,.6); box-shadow:0 0 70px rgba(229,72,77,.25); }
#gg-door { position:absolute; left:150px; top:870px; }
#gg-t { position:absolute; left:340px; top:885px; font:900 80px "Inter"; line-height:1; letter-spacing:-1px; }
#gg-tl { position:absolute; left:344px; top:982px; }
#gg-st { position:absolute; left:500px; top:1040px; padding:16px 28px; border:7px solid #e5484d; border-radius:18px; font:900 64px "Inter"; line-height:1; letter-spacing:4px; color:#e5484d; background:rgba(14,18,32,.7); box-shadow:0 0 50px rgba(229,72,77,.5); }
""", html='<div class="kick">LIMA PULUH BILION…</div>'
    '<div class="c" id="gg-rm"><small>RM</small><span id="gg-n">0</span></div>'
    '<div class="c" id="gg-bil"><span class="pill pb" style="font-size:36px">BILION · KOS BINA</span></div>'
    '<div class="c" id="gg-vs">TAPI</div><div class="glass" id="gg-card"></div>'
    + f'<svg id="gg-door" width="150" height="230" viewBox="0 0 150 230"><rect x="6" y="6" width="138" height="218" rx="14" fill="#0a0f1e" stroke="{RED}" stroke-width="8"/>'
      f'<line x1="75" y1="14" x2="75" y2="216" stroke="{RED}" stroke-width="5"/><rect x="18" y="26" width="46" height="90" rx="6" fill="rgba(120,150,255,.18)"/><rect x="86" y="26" width="46" height="90" rx="6" fill="rgba(120,150,255,.18)"/></svg>'
    '<div id="gg-t">BUKA PINTU</div><div id="gg-tl" class="lbl">BENDA PALING ASAS</div>'
    '<div id="gg-st">GAGAL</div>',
js=hide("#gg-rm") + 'tl.fromTo("#gg-rm",{opacity:0,scale:1.3},{opacity:1,scale:1,duration:.3,ease:"back.out(2)"},.05);\n'
   + count_js("#gg-n", 0, 50, .05, max(.6, t_bil2 - C_GAGAL), "Math.round(v)")
   + hide("#gg-bil") + pop("#gg-bil", L("gagal", t_bil2), 1.5, .3)
   + hide("#gg-vs") + 'tl.fromTo("#gg-vs",{opacity:0},{opacity:1,duration:.3},' + str(L("gagal", t_bil2) + .5) + ');\n'
   + hide("#gg-card") + rise("#gg-card", L("gagal", t_asas) - .5, 60, .4) + hide("#gg-door") + pop("#gg-door", L("gagal", t_asas) - .3, 1.4, .3)
   + hide("#gg-tl") + rise("#gg-tl", L("gagal", t_asas), 20, .3) + hide("#gg-t") + rise("#gg-t", L("gagal", t_bp) - .1, 20, .3)
   + hide("#gg-st") + stamp("#gg-st", L("gagal", t_gagal), -8)
   + f'tl.to("#gg-rm",{{opacity:.45,duration:.3}},{L("gagal", t_gagal) + .1:.2f});\n')

# ------------------------------------------------------------------ 11 PILIH (ending)
t_kau = T("kau"); t_cukup = T("cukup"); t_maafE = T("maaf", after=t_cukup)
S["pilih"] = dict(css=r"""
#pl-a .glass { border-color:rgba(91,140,255,.7); box-shadow:0 0 70px rgba(47,107,255,.3); }
#pl-b .glass { border-color:rgba(229,72,77,.7); box-shadow:0 0 70px rgba(229,72,77,.3); }
#root .ab { position:absolute; left:110px; width:110px; height:110px; border-radius:50%; box-shadow:0 0 0 5px #fff; font:900 60px "Inter"; line-height:110px; text-align:center; }
#root .at { position:absolute; left:260px; font:900 62px "Inter"; line-height:1.05; letter-spacing:-1px; }
#pl-tag { top:400px; }
#pl-end { top:1240px; }
""", html='<div class="kick">KALAU JADI KAT KAU…</div>'
    '<div class="c" id="pl-tag"><span class="pill pw" style="font-size:28px;padding:16px 30px">15 PENUMPANG · 3+ JAM</span></div>'
    f'<div id="pl-a" style="position:absolute;inset:0"><div class="glass" style="left:60px;top:500px;width:960px;height:320px"></div>'
    f'<div class="ab" style="top:605px;background:{BLUE}">A</div><div class="at" style="top:595px">CUKUP<br>MOHON MAAF?</div></div>'
    f'<div id="pl-b" style="position:absolute;inset:0"><div class="glass" style="left:60px;top:860px;width:960px;height:320px"></div>'
    f'<div class="ab" style="top:965px;background:{RED}">B</div><div class="at" style="top:958px;font-size:52px">MESTI ADA YANG<br>BERTANGGUNGJAWAB?</div></div>'
    '<div class="c" id="pl-end"><span class="pill pw">KAU PILIH A ATAU B? KOMEN ↓</span></div>',
js=hide("#pl-tag") + pop("#pl-tag", 0.15, 1.5, .3)
   + hide("#pl-a") + rise("#pl-a", L("pilih", t_cukup) - .25, 60, .4)
   + hide("#pl-b") + rise("#pl-b", L("pilih", t_maafE) + .3, 60, .4)
   + hide("#pl-end") + pop("#pl-end", L("pilih", VO_LEN) + .2, 1.5, .35)
   + f'tl.fromTo("#pl-end",{{scale:1}},{{scale:1.06,duration:.45,yoyo:true,repeat:1,ease:"sine.inOut"}},{L("pilih", VO_LEN) + .7:.2f});\n')

# ------------------------------------------------------------------ scene wrapper
def scene_file(sid, dur, d):
    last = sid == SCENES[-1][0]; first = sid == SCENES[0][0]
    cam = ('' if first else f'tl.fromTo("#{sid}-cam",{{opacity:0,y:40,scale:.985}},{{opacity:1,y:0,scale:1,duration:.28,ease:"power2.out"}},0);\n') + \
          f'tl.to("#{sid}-cam",{{scale:1.035,duration:{dur-0.3:.2f},ease:"none"}},0.28);\n'
    if not last:
        cam += f'tl.to("#{sid}-cam",{{opacity:0,duration:.16}},{dur-0.17:.3f});\n'
    return f"""<template>
<style>{BASE_CSS}{d['css']}</style>
<div id="root" data-composition-id="{sid}" data-width="1080" data-height="1920" data-start="0" data-duration="{dur:.2f}">
<div class="cam" id="{sid}-cam" data-layout-allow-overlap>
{d['html']}
</div>
</div>
<script>
(function(){{
const tl = gsap.timeline({{ paused: true }});
{cam}{d['js']}
window.__timelines["{sid}"] = tl;
}})();
</script>
</template>
"""

# ------------------------------------------------------------------ CAPTIONS (one centred line)
W_ = RAW
KEY_RED = {"bilion", "ringgit,", "bilion…", "tak", "boleh", "buka.", "terbuka.", "15", "terbawa", "turun.", "tiga", "jam", "hilang", "gagal."}
KEY_BLUE = {"ECRL,", "9.54", "ME32", "Kuala", "Terengganu.", "Kota Bharu.", "MRL?", "percuma,", "VIP.", "12.20,", "beg", "asas,", "elok", "je.", "tiket,"}
def color(w):
    t = w["text"]
    if t == "maaf.": return BLUE2 if w["start"] < 40 else RED
    if t == "je." and w["start"] > 30: return None
    if t in ("Lima", "puluh"): return RED
    return RED if t in KEY_RED else BLUE2 if t in KEY_BLUE else None
MAXC = 30
def ln(ws): return len(" ".join(x["text"] for x in ws))
NOBREAK = {("tengah", "hari"), ("Kuala", "Terengganu."), ("mohon", "maaf."), ("tak", "terbuka."), ("tak", "boleh"), ("boleh", "buka."), ("tak", "dapat"), ("dapat", "turun.")}
def split_bal(ws):
    if ln(ws) <= MAXC or len(ws) == 1: return [ws]
    best = min(range(1, len(ws)), key=lambda k: max(ln(ws[:k]), ln(ws[k:])) + (40 if (ws[k-1]["text"], ws[k]["text"]) in NOBREAK else 0) + (12 if ws[k]["text"].lower().strip(",.") in ("ini", "pun", "lagi", "je") else 0) + (8 if ws[k-1]["text"].lower() in ("di", "ke", "dan", "yang", "kat", "untuk", "daripada", "kepada", "pada", "ini") else 0))
    return split_bal(ws[:best]) + split_bal(ws[best:])
sents, cur = [], []
for j, w in enumerate(W_):
    cur.append(w); nxt = W_[j+1] if j + 1 < len(W_) else None
    if nxt is None or re.search(r"[.?!…]$", w["text"]) or (nxt["start"] - w["end"] > 0.35 and w["text"] != "buka"):
        sents.append(cur); cur = []
groups = []
for snt in sents:
    if ln(snt) <= MAXC: groups.append(snt); continue
    clauses, c = [], []
    for w in snt:
        c.append(w)
        if w["text"].endswith(","): clauses.append(c); c = []
    if c: clauses.append(c)
    pack = []
    for cl in clauses:
        if pack and ln(pack + cl) <= MAXC: pack = pack + cl
        else:
            if pack: groups.extend(split_bal(pack))
            pack = cl
    if pack: groups.extend(split_bal(pack))
gtxt = lambda g: " ".join(w["text"] for w in g)
cap_html, cap_js = [], []
for gi, g in enumerate(groups):
    g0 = max(0.05, g[0]["start"] - 0.06)
    nxt0 = groups[gi+1][0]["start"] - 0.06 if gi + 1 < len(groups) else TOTAL - 0.05
    g1 = min(g[-1]["end"] + 0.6, nxt0)
    spans = "".join(f'<span class="w" id="cap-{gi}-{wi}">{w["text"]}{" " if wi + 1 < len(g) else ""}</span>' for wi, w in enumerate(g))
    cap_html.append(f'<div class="grp" id="cap-{gi}">{spans}</div>')
    js = [f'tl.set("#cap-{gi}",{{opacity:0}},0);',
          f'tl.fromTo("#cap-{gi}",{{opacity:0,y:14}},{{opacity:1,y:0,duration:.14,ease:"power2.out"}},{g0:.3f});']
    for wi, w in enumerate(g):
        c = color(w) or "#ffffff"
        js.append(f'tl.fromTo("#cap-{gi}-{wi}",{{color:"rgba(255,255,255,.36)"}},{{color:"{c}",duration:.08}},{max(g0, w["start"] - 0.03):.3f});')
    js.append(f'tl.to("#cap-{gi}",{{opacity:0,duration:.1}},{g1 - 0.1:.3f});')
    cap_js.append("".join(js))
CAP = f"""<template>
<style>
#root {{ position:absolute; inset:0; }}
#root .grp {{ position:absolute; left:80px; right:80px; top:1452px; text-align:center; font:700 50px "Inter"; line-height:1.2; color:#fff; letter-spacing:-.3px; text-shadow:0 4px 24px rgba(0,0,0,.8); }}
#root .w {{ color:rgba(255,255,255,.36); white-space:pre; }}
</style>
<div id="root" data-composition-id="captions" data-width="1080" data-height="1920" data-start="0" data-duration="{TOTAL}">
{chr(10).join(cap_html)}
</div>
<script>
(function(){{
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(cap_js)}
window.__timelines["captions"] = tl;
}})();
</script>
</template>
"""

# ------------------------------------------------------------------ INDEX
hosts = "\n".join(
    f'  <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{st}" data-duration="{du:.2f}" '
    f'data-track-index="2" data-track-kind="graphics" data-width="1080" data-height="1920"></div>' for sid, st, du in SCENES)
RED_ON = [(t_tak1, .5), (C_PETA, 0), (t_takt, .7), (C_JAUH, .55), (C_MRL, 0), (t_hil, .7), (C_PUNCA, .2), (t_gagal, .85), (C_PILIH, .35)]
red_js = "".join(f'tl.to("#b-red",{{opacity:{a},duration:.4}},{t:.2f});\n' for t, a in RED_ON)
INDEX = f"""<!doctype html>
<html lang="ms">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="assets/lib/gsap.min.js"></script>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:1080px; height:1920px; overflow:hidden; background:#030407; }}
#root {{ position:relative; width:1080px; height:1920px; overflow:hidden; font-family:"Inter",sans-serif; }}
#bg {{ position:absolute; inset:0; background:radial-gradient(ellipse 120% 60% at 50% 0%,#0f1a3a 0,#070a14 50%,#030407 100%); }}
#grid {{ position:absolute; inset:0; background-image:linear-gradient(rgba(255,255,255,.03) 2px,transparent 2px),linear-gradient(90deg,rgba(255,255,255,.03) 2px,transparent 2px); background-size:54px 54px; }}
.blob {{ position:absolute; width:1100px; height:1100px; border-radius:50%; }}
#b-blue {{ left:-240px; top:200px; background:radial-gradient(circle,rgba(47,107,255,.38),transparent 62%); }}
#b-red {{ left:300px; top:700px; background:radial-gradient(circle,rgba(201,60,69,.42),transparent 62%); opacity:0; }}
#vig {{ position:absolute; inset:0; background:radial-gradient(ellipse 80% 62% at 50% 45%,transparent 55%,rgba(0,0,0,.6)); z-index:20; }}
#topbar {{ position:absolute; left:64px; top:236px; font:900 28px "Inter"; line-height:1; letter-spacing:5px; color:#8a93ad; z-index:12; }}
#topbar i {{ display:inline-block; width:14px; height:14px; border-radius:50%; background:#e5484d; margin-right:14px; vertical-align:2px; }}
.clk {{ position:absolute; right:56px; top:220px; font:900 28px "Inter"; line-height:1; letter-spacing:2px; color:#fff; padding:14px 22px; border-radius:60px; z-index:12; white-space:nowrap; }}
.clk i {{ display:inline-block; width:12px; height:12px; border-radius:50%; margin-right:10px; vertical-align:2px; }}
#clk-a, #clk-b {{ background:rgba(47,107,255,.16); border:2px solid rgba(91,140,255,.65); }} #clk-a i, #clk-b i {{ background:#5b8cff; }}
#clk-b {{ opacity:0; }}
#clk-c {{ background:rgba(229,72,77,.18); border:2px solid rgba(229,72,77,.75); opacity:0; }} #clk-c i {{ background:#e5484d; }}
#captions {{ z-index:15; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920" data-fps="30">
  <div id="bg" data-layout-ignore></div>
  <div id="grid" data-layout-ignore></div>
  <div class="blob" id="b-blue" data-layout-ignore></div>
  <div class="blob" id="b-red" data-layout-ignore></div>
  <div id="topbar"><i></i>ECRL 2026 · ISU SEMASA</div>
  <div class="clk" id="clk-a"><i></i>BARU 2 HARI</div>
  <div class="clk" id="clk-b"><i></i>ME32 · 9.54 PG</div>
  <div class="clk" id="clk-c"><i></i>15 TERLEPAS</div>
{hosts}
  <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{TOTAL}" data-track-index="3" data-track-kind="captions" data-width="1080" data-height="1920"></div>
  <div id="vig" data-layout-ignore></div>
  <audio id="vo" class="clip" src="assets/voiceover.mp3" data-start="0" data-duration="{VO_LEN:.2f}" data-track-index="4" data-volume="1"></audio>
  <audio id="sfx" class="clip" src="assets/sfx.wav" data-start="0" data-duration="{TOTAL}" data-track-index="5" data-volume="0.5"></audio>
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
tl.fromTo("#b-blue",{{x:0,y:0}},{{x:260,y:-120,duration:{TOTAL/4:.2f},yoyo:true,repeat:3,ease:"sine.inOut"}},0);
tl.fromTo("#b-red",{{x:0,y:0}},{{x:-220,y:160,duration:{TOTAL/4:.2f},yoyo:true,repeat:3,ease:"sine.inOut"}},0);
{red_js}tl.set("#clk-a",{{opacity:1,scale:1}},0);
tl.set("#clk-b",{{opacity:0,scale:1}},0);
tl.set("#clk-c",{{opacity:0,scale:1}},0);
tl.to("#clk-a",{{scale:1.2,duration:.16,yoyo:true,repeat:1}},{t_dua:.2f});
tl.to("#clk-a",{{opacity:0,duration:.1}},{t_isnin:.2f});
tl.fromTo("#clk-b",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:.3,ease:"back.out(2.2)"}},{t_isnin + .05:.2f});
tl.to("#clk-b",{{opacity:0,duration:.1}},{t_15:.2f});
tl.fromTo("#clk-c",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:.3,ease:"back.out(2.2)"}},{t_15 + .05:.2f});
tl.to("#clk-c",{{scale:1.2,duration:.16,yoyo:true,repeat:1}},{t_hil:.2f});
window.__timelines["main"] = tl;
</script>
</body>
</html>
"""

os.makedirs(os.path.join(ROOT, "compositions"), exist_ok=True)
for sid, st, du in SCENES:
    open(os.path.join(ROOT, "compositions", f"{sid}.html"), "w").write(scene_file(sid, du, S[sid]))
open(os.path.join(ROOT, "compositions", "captions.html"), "w").write(CAP)
open(os.path.join(ROOT, "index.html"), "w").write(INDEX)
json.dump({"scenes": SCENES, "beats": {k: v for k, v in globals().items() if k.startswith(("t_", "C_")) and isinstance(v, (int, float)) and not isinstance(v, bool)}, "total": TOTAL},
          open(os.path.join(ROOT, "assets", "beats.json"), "w"), indent=1)
print("TOTAL", TOTAL); print(SCENES); print("groups:", len(groups)); print(" | ".join(gtxt(g) for g in groups))
